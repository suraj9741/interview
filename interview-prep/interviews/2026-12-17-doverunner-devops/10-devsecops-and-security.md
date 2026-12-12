# 10 · DevSecOps and security (a security company will probe this)

![Security gates along the pipeline: code → build → registry → deploy → runtime](diagrams/dv-10-devsecops-gates.drawio.svg)

**Why this file exists although the JD doesn't list security tools:** DoveRunner sells protection to banks, fintechs and game studios. Their own pipeline signs and seals other companies' apps and their license service holds content keys. An interviewer there will judge you on whether security is a reflex in your answers. Your gaps file says don't claim Trivy/Snyk/Vault, so this note teaches the concepts and what you *did* do.

**Your evidence:** AWS **Secrets Manager integrated with Kubernetes**, **IAM + IAM Identity Center** role-based access, **API and network security through access control and port hardening**, **SonarCloud** static analysis (Koko); Ansible **system hardening** (Perfios).

---

## 1. Vocabulary (use the right words)

| Term | Meaning | Tools (✓ = on your resume) |
|---|---|---|
| **SAST** | Static analysis of **source code** for bugs/vulnerabilities (SQL injection patterns, hard-coded secrets) | **SonarCloud ✓**, Semgrep, CodeQL |
| **SCA** | Software composition analysis: known CVEs in **dependencies** | Dependabot, Snyk, OWASP Dependency-Check, Trivy (fs mode) |
| **Secret scanning** | Find keys/tokens committed to Git | gitleaks, trufflehog, GitHub push protection |
| **Container/image scanning** | CVEs in OS packages + libraries inside the image | Trivy, Grype, **Amazon ECR scanning** (basic, or enhanced via Inspector) |
| **IaC scanning** | Misconfigurations in Terraform/K8s YAML | checkov, tfsec/Trivy config, kube-linter |
| **DAST** | Testing the **running** app from outside | OWASP ZAP, Burp |
| **SBOM** | Software Bill of Materials: list of every component in an artifact | Syft, Trivy (`--format cyclonedx`) |
| **Signing / provenance** | Prove an artifact came from your pipeline and wasn't altered | Sigstore **cosign**, SLSA provenance |
| **Admission control** | Block non-compliant workloads at deploy time | Pod Security Admission, Kyverno, OPA Gatekeeper |
| **Runtime security** | Detect suspicious behaviour in running containers | Falco, GuardDuty EKS Runtime Monitoring |
| **RASP** | Runtime application self-protection inside the app itself | **This is DoveRunner's product** (anti-tamper, anti-debug, root/jailbreak detection inside mobile apps) |

---

## 2. Supply-chain security: the theme of 2025-2026

The attacks that matter to a DevOps engineer recently all came **through the pipeline**, not the app:

| Incident | What happened | Lesson |
|---|---|---|
| **tj-actions/changed-files** (Mar 2025) | A popular GitHub Action's tags were repointed to code that dumped CI secrets into logs | Pin actions to commit SHAs |
| **Trivy / trivy-action / setup-trivy** (19-20 Mar 2026, CVE-2026-33634) | Attackers force-pushed 76 of 77 `trivy-action` tags and published a malicious Trivy **v0.69.4** binary (also on Docker Hub/GHCR/ECR Public); the payload read runner memory and swept SSH/cloud/Kubernetes credentials, exfiltrating to a typo-squatted domain | Even **security tools** are attack vectors: pin by SHA/digest, verify checksums/signatures, least-privilege CI tokens, rotate secrets after exposure. Safe versions per advisory: Trivy v0.69.2-0.69.3, trivy-action v0.35.0, setup-trivy v0.2.6. [Certain: [GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)] |
| xz-utils backdoor (Mar 2024) | A maintainer account inserted a backdoor into a compression library used by sshd on some distros | Dependency trust; reproducible builds; SBOMs to answer "are we affected?" fast |

**What a hardened pipeline looks like (the diagram):**
1. **Code:** branch protection, required reviews, signed commits optional, secret scanning + push protection, SAST (SonarCloud) and SCA on every PR.
2. **Build:** ephemeral runners (no state leaking between builds), pinned base images by digest, pinned actions/plugins, OIDC to cloud (no static keys), minimal `GITHUB_TOKEN` permissions.
3. **Artifact:** image scan (fail on fixable HIGH/CRITICAL), SBOM generated and stored, image **signed** with cosign, pushed to ECR with tag immutability.
4. **Deploy:** admission policy verifies signature + registry allow-list + no `:latest` + non-root + resource limits; GitOps so only Git changes reach prod.
5. **Runtime:** least-privilege IAM per pod (IRSA/Pod Identity), NetworkPolicies, read-only root FS, GuardDuty/Falco, CloudTrail, patch cadence (rebuild images weekly for base-image fixes).

---

## 3. Secrets management

### What you did (say it precisely)

> "At Koko I integrated **AWS Secrets Manager with Kubernetes**, so application credentials lived in Secrets Manager and pods received them at runtime instead of from manifests or Git. Access was through IAM: each service's role could read only its own secrets."

### How it works (both common mechanisms; say which one you used if you remember)

| Mechanism | How | Note |
|---|---|---|
| **Secrets Store CSI Driver + AWS provider (ASCP)** | A `SecretProviderClass` lists the Secrets Manager secrets; the CSI driver mounts them as files in the pod; optional sync to a K8s Secret for env vars | Pod's IAM role (IRSA/Pod Identity) must allow `secretsmanager:GetSecretValue` on those ARNs |
| **External Secrets Operator** | `ExternalSecret` CRD → operator reads Secrets Manager → creates/refreshes a K8s Secret | GitOps-friendly: only the reference lives in Git |

### Vault (gap: concepts only)

"I haven't run HashiCorp Vault. I know its model: a central secrets service with auth methods (Kubernetes service account, AWS IAM, OIDC), policies per path, **dynamic secrets** (it creates a short-lived DB user per app and revokes it on expiry), leases and renewal, transit encryption-as-a-service, and an audit log. Secrets Manager covers the static-secret and rotation part on AWS; Vault adds dynamic secrets and works across clouds."

### Rules to say in any secrets answer

1. Never in Git, images, Dockerfiles (`ARG`/`ENV`), CI logs, or Terraform tfvars in the repo.
2. Least privilege: one secret per service, readable only by that service's role.
3. **Rotation** (Secrets Manager rotation Lambda for RDS) and apps that re-read secrets.
4. Audit: CloudTrail `GetSecretValue` events.
5. If leaked: **revoke/rotate first**, then remove from history (rewriting Git history doesn't un-leak it: forks and clones exist), then find how it happened.

---

## 4. Image scanning: Trivy concept and lab

**You have not used Trivy in a job.** If you want to say "I've practised it", run this before Thursday (on your Ubuntu playground `~/Documents/study/inter-view`, not the notes repo). Check the version first: avoid v0.69.4-0.69.6, which were the compromised builds.

```bash
# install from the official apt repo (see trivy.dev docs for the current repo line), then:
trivy --version
trivy image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 python:3.12-slim
trivy fs --scanners vuln,secret,misconfig .
trivy config ./k8s/                      # misconfigurations in YAML/Terraform
```

| Flag | Meaning | Without it |
|---|---|---|
| `image <ref>` | Scan an image's OS packages and language dependencies | |
| `--severity HIGH,CRITICAL` | Report only these levels | Hundreds of LOW/MEDIUM findings drown the real ones |
| `--ignore-unfixed` | Skip CVEs with no fixed version yet (nothing you can do now) | Builds fail on issues you can't fix |
| `--exit-code 1` | Exit 1 when findings remain: **this is what makes it a CI gate** | Exit 0 always; the scan is just a report and the pipeline continues |
| `fs .` | Scan a directory (lock files, secrets, IaC) | |
| `--format json` / `cyclonedx` | Machine output / SBOM | Table only |
| `.trivyignore` | Accept specific CVEs with a justification | |

**The answer to "how would you add image scanning to the pipeline?":** after build, before push (or scan in the registry), fail on fixable HIGH/CRITICAL, publish the report as an artifact, allow documented exceptions with expiry, and rescan images already in production nightly because new CVEs appear for old images. On AWS, **ECR enhanced scanning** (Amazon Inspector) rescans continuously.

---

## 5. Kubernetes security checklist

| Layer | Control |
|---|---|
| API access | EKS access entries / IAM Identity Center SSO → K8s groups; RBAC least privilege; no shared admin kubeconfigs; private API endpoint or restricted public CIDRs |
| Workload identity | IRSA / Pod Identity per service account; block pod access to the node's instance metadata (IMDSv2 with hop limit 1) so pods can't steal the node role |
| Pod hardening | Pod Security Admission **restricted** (non-root, no privilege escalation, drop ALL capabilities, seccomp RuntimeDefault, no hostPath/hostNetwork) |
| Network | NetworkPolicies default-deny per namespace; security groups for pods where needed |
| Images | Private registry allow-list, signature verification, no `:latest`, scanning |
| Secrets | KMS envelope encryption for etcd, external secrets store, RBAC on `secrets` |
| Nodes | Minimal OS (Bottlerocket / Auto Mode managed AMIs), patched via node replacement, SSM instead of SSH |
| Audit | EKS control-plane audit logs to CloudWatch, GuardDuty EKS protection |

---

## 6. AWS security services (one line each)

| Service | One line |
|---|---|
| IAM / Identity Center | Who can do what; SSO for humans |
| Organizations SCPs | Guardrails across accounts (deny disabling CloudTrail, deny unused regions) |
| KMS / CloudHSM | Managed keys / dedicated HSM (FIPS 140-3 L3) |
| Secrets Manager | Secrets with rotation |
| CloudTrail | API audit log |
| GuardDuty | Threat detection from CloudTrail, VPC Flow Logs, DNS logs, EKS audit/runtime |
| Inspector | Vulnerability scanning for EC2, ECR images, Lambda |
| Security Hub | Aggregates findings, CIS/AWS foundational benchmarks |
| Config | Resource configuration history + compliance rules |
| WAF / Shield | Layer 7 filtering, rate limiting / DDoS protection |
| Macie | Sensitive data discovery in S3 |

---

## 7. Mobile-app and DRM specifics (show you understand their domain)

| Topic | What to know |
|---|---|
| **Code signing** | Android APK/AAB signed with a keystore (apksigner, v2/v3 schemes); iOS with certificates + provisioning profiles. Sealing modifies the binary, so it must be **re-signed** after sealing (their CLI's `-app_signing` option). Signing keys are top-tier secrets: HSM or tightly controlled secret store, access audited, never on developer laptops. |
| Play App Signing | Google holds the app-signing key; developers upload with an upload key (rotatable if leaked). |
| Tamper / repackaging | Attackers decompile (apktool, jadx), modify, re-sign with their own key, redistribute. Protection: obfuscation, integrity checks (signature/hash), anti-debug, root/emulator detection: DoveRunner's product. |
| DRM | Content encrypted with keys (CENC/AES), license server issues keys to authorised devices after token checks. Widevine (Google), FairPlay (Apple), PlayReady (Microsoft). **SPEKE** = the API between packagers (AWS MediaPackage/MediaConvert) and the key provider. License service availability = video starts; it is customer-facing and latency-critical. |
| Key custody | Keys in KMS/HSM, envelope encryption, per-tenant isolation, rotation, audit. |

Don't lecture them on their product. One sentence that shows you get *why* their infrastructure must be secure is enough.

---

## 8. Likely questions with model answers

**Q1. How do you manage secrets in Kubernetes?** → §3: Secrets Manager + CSI/External Secrets, IRSA scoping, KMS encryption at rest, RBAC on secrets, rotation, nothing in Git.

**Q2. What security checks would you put in a CI/CD pipeline?** → Diagram/§2: secret scanning, SAST (SonarCloud), SCA, IaC scan, image scan with exit code gate, SBOM, signing, admission verification; plus pipeline hardening (OIDC, pinned actions, ephemeral runners).

**Q3. A developer committed an AWS access key to GitHub. What do you do?** → Immediately **deactivate and delete the key** in IAM (bots scan GitHub within minutes); check CloudTrail for activity by that key; rotate anything else exposed; remove from code; add secret scanning/push protection; move the workload to roles/OIDC so no long-lived key exists.

**Q4. How do you harden a Docker image?** → [03 Q4](03-docker.md#7-likely-questions-with-model-answers).

**Q5. Least privilege in practice?** → Start from zero, add the specific actions/resources the app needs (CloudTrail/Access Analyzer), conditions, separate roles per service and per environment, review periodically, SCP guardrails.

**Q6. What is a supply-chain attack and how do you defend?** → §2 with the Trivy example.

**Q7. How did you do "port hardening" at Koko?** → "Closed everything that wasn't needed: security groups allowed only the load balancer to reach services and only services to reach their databases, no SSH open to the internet, management access through controlled paths." (Say only what you actually changed.)

**Q8. How do you protect against DDoS on a public API?** → CloudFront/Global Accelerator in front (absorb at edge), AWS Shield (Standard automatically; Advanced for L3/4 + response team), WAF rate-based rules and managed rule groups, autoscaling with sane max, caching, per-customer API keys and throttling.
