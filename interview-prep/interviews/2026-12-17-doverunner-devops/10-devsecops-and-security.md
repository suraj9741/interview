# 10 · DevSecOps and security (a security company will probe this)

![Security gates along the pipeline: code → build → registry → deploy → runtime](diagrams/dv-10-devsecops-gates.drawio.svg)

**Why this chapter exists, even though the JD lists no security tools:** DoveRunner sells protection to banks, fintechs and game studios. Their own pipeline signs and seals other companies' apps, and their license service holds content keys. An interviewer there will judge whether security comes naturally in your answers. Your gaps file says not to claim Trivy, Snyk or Vault, so this chapter teaches the concepts and what you actually *did*.

**What you can show from your own work:**

- At Koko you integrated **AWS Secrets Manager with Kubernetes**.
- You set up role-based access with **IAM and IAM Identity Center**.
- You did **API and network security through access control and port hardening**.
- You used **SonarCloud** for static analysis at Koko.
- At Perfios you did **system hardening** with Ansible.

---

## 1. Vocabulary (use the right words)

Tools marked ✓ are on your resume.

| Term | What it means | Example tools |
|---|---|---|
| **SAST** | Static analysis of **source code** to find bugs and vulnerabilities, such as SQL injection patterns or hard-coded secrets | **SonarCloud ✓**, Semgrep, CodeQL |
| **SCA** | Software composition analysis: finds known CVEs in your **dependencies** | Dependabot, Snyk, OWASP Dependency-Check, Trivy (fs mode) |
| **Secret scanning** | Finds keys and tokens committed to Git | gitleaks, trufflehog, GitHub push protection |
| **Container / image scanning** | Finds CVEs in the OS packages and libraries inside an image | Trivy, Grype, **Amazon ECR scanning** (basic, or enhanced through Inspector) |
| **IaC scanning** | Finds misconfigurations in Terraform or Kubernetes YAML | checkov, tfsec / Trivy config, kube-linter |
| **DAST** | Tests the **running** app from the outside | OWASP ZAP, Burp |
| **SBOM** | Software Bill of Materials: a list of every component inside an artifact | Syft, Trivy (`--format cyclonedx`) |
| **Signing / provenance** | Proves that an artifact came from your pipeline and was not changed | Sigstore **cosign**, SLSA provenance |
| **Admission control** | Blocks workloads that break the rules when they are deployed | Pod Security Admission, Kyverno, OPA Gatekeeper |
| **Runtime security** | Detects suspicious behaviour in running containers | Falco, GuardDuty EKS Runtime Monitoring |
| **RASP** | Runtime application self-protection, built inside the app itself | **This is DoveRunner's product**: anti-tamper, anti-debug, and root or jailbreak detection inside mobile apps |

---

## 2. Supply-chain security: the theme of 2025-2026

The attacks that mattered most to DevOps engineers recently all came in **through the pipeline**, not through the app.

**tj-actions/changed-files (March 2025).** The tags of a popular GitHub Action were moved to point at code that dumped CI secrets into the build logs. The lesson: pin actions to commit SHAs, not tags.

**Trivy, trivy-action and setup-trivy (19-20 March 2026, CVE-2026-33634).**

- Attackers force-pushed 76 of the 77 `trivy-action` tags, and published a malicious Trivy **v0.69.4** binary. It was also on Docker Hub, GHCR and ECR Public.
- The payload read the CI runner's memory and collected SSH, cloud and Kubernetes credentials. It sent them to a look-alike (typo-squatted) domain.
- The lesson: even **security tools** can be the way in. Pin by SHA or digest, verify checksums and signatures, give CI tokens the least privilege, and rotate secrets after any exposure.
- The safe versions in the advisory are Trivy v0.69.2-0.69.3, trivy-action v0.35.0 and setup-trivy v0.2.6. [Certain: [GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)]

**xz-utils backdoor (March 2024).** A maintainer account inserted a backdoor into a compression library that sshd used on some Linux distros. The lesson: think about how far you trust dependencies, use reproducible builds, and keep SBOMs so you can answer "are we affected?" quickly.

**What a hardened pipeline looks like (the diagram), stage by stage:**

1. **Code.** Use branch protection and required reviews. Signed commits are optional. Turn on secret scanning with push protection. Run SAST (SonarCloud) and SCA on every pull request.
2. **Build.** Use ephemeral runners, so no state leaks from one build to the next. Pin base images by digest, and pin actions and plugins. Use OIDC to get cloud access, so there are no static keys. Give `GITHUB_TOKEN` the minimum permissions.
3. **Artifact.** Scan the image and fail on HIGH or CRITICAL issues that have a fix. Generate and store an SBOM. **Sign** the image with cosign. Push it to ECR with tag immutability turned on.
4. **Deploy.** An admission policy checks the signature and an allow-list of registries, and rejects `:latest`, root containers and pods without resource limits. Use GitOps, so only changes made in Git reach production.
5. **Runtime.** Give each pod least-privilege IAM (IRSA or Pod Identity). Use NetworkPolicies and a read-only root filesystem. Run GuardDuty or Falco, and keep CloudTrail on. Patch on a schedule: rebuild images every week to pick up base-image fixes.

---

## 3. Secrets management

### What you did (say it precisely)

> "At Koko I integrated **AWS Secrets Manager with Kubernetes**, so application credentials lived in Secrets Manager and pods received them at runtime instead of from manifests or Git. Access was through IAM: each service's role could read only its own secrets."

### How it works (there are two common ways; say which one you used if you remember)

**Secrets Store CSI Driver with the AWS provider (ASCP).**

- A `SecretProviderClass` lists which Secrets Manager secrets the pod needs.
- The CSI driver mounts them as files inside the pod. It can also copy them into a Kubernetes Secret if the app needs environment variables.
- The pod's IAM role (IRSA or Pod Identity) must allow `secretsmanager:GetSecretValue` on those secret ARNs.

**External Secrets Operator.**

- You create an `ExternalSecret` custom resource.
- The operator reads the value from Secrets Manager, and creates and refreshes a Kubernetes Secret.
- It suits GitOps, because only the reference to the secret lives in Git.

### Vault (a gap: concepts only)

**What to say:** "I haven't run HashiCorp Vault. I know its model: a central secrets service with auth methods (Kubernetes service account, AWS IAM, OIDC), policies per path, **dynamic secrets** (it creates a short-lived DB user per app and revokes it on expiry), leases and renewal, transit encryption-as-a-service, and an audit log. Secrets Manager covers the static-secret and rotation part on AWS; Vault adds dynamic secrets and works across clouds."

### Rules to say in any secrets answer

1. Never put secrets in Git, in images, in Dockerfiles (`ARG` or `ENV`), in CI logs, or in Terraform tfvars files inside the repo.
2. Use least privilege: one secret per service, readable only by that service's role.
3. **Rotate secrets.** For RDS, Secrets Manager can rotate with a Lambda function. The apps must re-read the secret after rotation.
4. Audit access with CloudTrail `GetSecretValue` events.
5. If a secret leaks, **revoke or rotate it first**. Then remove it from history. Rewriting Git history does not undo the leak, because forks and clones already exist. Finally, find out how it happened.

---

## 4. Image scanning: Trivy concept and lab

**You have not used Trivy in a job.** If you want to say "I've practised it", run this before Thursday. Do it in your Ubuntu playground (`~/Documents/study/inter-view`), not in the notes repo. Check the version first, and avoid v0.69.4 to v0.69.6, which were the compromised builds.

```bash
# install from the official apt repo (see trivy.dev docs for the current repo line), then:
trivy --version
trivy image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 python:3.12-slim
trivy fs --scanners vuln,secret,misconfig .
trivy config ./k8s/                      # misconfigurations in YAML/Terraform
```

**What each part does, and what happens without it:**

- **`image <ref>`** scans an image's OS packages and language dependencies.
- **`--severity HIGH,CRITICAL`** reports only these two levels. Without it, hundreds of LOW and MEDIUM findings hide the important ones.
- **`--ignore-unfixed`** skips CVEs that have no fixed version yet, because there is nothing you can do about them now. Without it, builds fail on issues you cannot fix.
- **`--exit-code 1`** makes Trivy exit with 1 when findings remain. **This is what turns the scan into a CI gate.** Without it, Trivy always exits with 0, so the scan is only a report and the pipeline carries on.
- **`fs .`** scans a directory: lock files, secrets and IaC files.
- **`--format json`** gives machine-readable output, and **`--format cyclonedx`** produces an SBOM. Without a format, you only get a table.
- **`.trivyignore`** lists specific CVEs that you have accepted, each with a reason.

**The answer to "How would you add image scanning to the pipeline?":** Scan after the build and before the push, or scan in the registry. Fail the build on HIGH or CRITICAL issues that have a fix. Publish the report as a build artifact. Allow documented exceptions that expire. Rescan the images already running in production every night, because new CVEs are found in old images. On AWS, **ECR enhanced scanning** (Amazon Inspector) rescans continuously.

---

## 5. Kubernetes security checklist

| Layer | Controls |
|---|---|
| API access | EKS access entries, or IAM Identity Center SSO mapped to Kubernetes groups. RBAC with least privilege. No shared admin kubeconfigs. A private API endpoint, or a public one limited to known CIDRs. |
| Workload identity | IRSA or Pod Identity for each service account. Stop pods from reading the node's instance metadata (IMDSv2 with hop limit 1), so a pod cannot steal the node's role. |
| Pod hardening | Pod Security Admission at **restricted**: non-root, no privilege escalation, drop ALL capabilities, seccomp RuntimeDefault, no hostPath or hostNetwork. |
| Network | A default-deny NetworkPolicy in each namespace. Security groups for pods where needed. |
| Images | An allow-list of private registries, signature verification, no `:latest`, and scanning. |
| Secrets | KMS envelope encryption for etcd, an external secrets store, and RBAC on `secrets`. |
| Nodes | A minimal OS (Bottlerocket, or the managed AMIs in Auto Mode). Patch by replacing nodes. Use SSM instead of SSH. |
| Audit | Send EKS control-plane audit logs to CloudWatch, and turn on GuardDuty EKS protection. |

---

## 6. AWS security services (one line each)

| Service | What it does |
|---|---|
| IAM / Identity Center | Controls who can do what. Identity Center gives humans SSO. |
| Organizations SCPs | Guardrails across all accounts, for example "deny turning off CloudTrail" or "deny unused regions". |
| KMS / CloudHSM | KMS manages keys for you. CloudHSM gives you a dedicated HSM (FIPS 140-3 Level 3). |
| Secrets Manager | Stores secrets and rotates them. |
| CloudTrail | An audit log of API calls. |
| GuardDuty | Detects threats using CloudTrail, VPC Flow Logs, DNS logs, and EKS audit and runtime data. |
| Inspector | Scans EC2, ECR images and Lambda for vulnerabilities. |
| Security Hub | Collects findings in one place and checks CIS and AWS Foundational benchmarks. |
| Config | Keeps the configuration history of resources and checks them against compliance rules. |
| WAF / Shield | WAF filters layer 7 traffic and does rate limiting. Shield protects against DDoS. |
| Macie | Finds sensitive data in S3. |

---

## 7. Mobile-app and DRM specifics (show you understand their domain)

**Code signing.**

- Android APK and AAB files are signed with a keystore, using apksigner and the v2 or v3 signing schemes. iOS apps are signed with certificates and provisioning profiles.
- Sealing changes the binary, so the app must be **signed again** after sealing. Their CLI has the `-app_signing` option for this.
- Signing keys are top-level secrets. Keep them in an HSM or a tightly controlled secret store, audit every access, and never keep them on developer laptops.

**Play App Signing.** Google holds the app-signing key. Developers upload with a separate upload key, which can be replaced if it leaks.

**Tampering and repackaging.** Attackers decompile an app (with apktool or jadx), change it, sign it again with their own key, and redistribute it. The protections are obfuscation, integrity checks (of the signature or a hash), anti-debug, and root or emulator detection. This is exactly DoveRunner's product.

**DRM.**

- Content is encrypted with keys (CENC or AES). A license server gives the keys only to authorised devices, after checking a token.
- The main DRM systems are Widevine (Google), FairPlay (Apple) and PlayReady (Microsoft).
- **SPEKE** is the API between packagers (AWS MediaPackage or MediaConvert) and the key provider.
- If the license service is down, videos do not start. So it faces customers directly, and its latency is critical.

**Key custody.** Keep keys in KMS or an HSM. Use envelope encryption, isolate each tenant, rotate keys, and audit their use.

Do not lecture them about their own product. One sentence that shows you understand *why* their infrastructure must be secure is enough.

---

## 8. Likely questions with model answers

**Q1. How do you manage secrets in Kubernetes?**
Use §3. Keep secrets in Secrets Manager and deliver them with the CSI driver or External Secrets. Limit access with IRSA. Encrypt at rest with KMS, restrict `secrets` with RBAC, rotate them, and keep nothing in Git.

**Q2. What security checks would you put in a CI/CD pipeline?**
Use the diagram and §2: secret scanning, SAST (SonarCloud), SCA, IaC scanning, an image scan that fails the build through its exit code, an SBOM, image signing, and signature checks at admission. Also harden the pipeline itself with OIDC, pinned actions and ephemeral runners.

**Q3. A developer committed an AWS access key to GitHub. What do you do?**

1. Immediately **deactivate and delete the key** in IAM. Bots scan GitHub for keys within minutes.
2. Check CloudTrail for anything done with that key.
3. Rotate anything else that was exposed.
4. Remove the key from the code.
5. Turn on secret scanning and push protection.
6. Move the workload to IAM roles or OIDC, so no long-lived key exists at all.

**Q4. How do you harden a Docker image?**
See [03 Q4](03-docker.md#7-likely-questions-with-model-answers).

**Q5. What does least privilege look like in practice?**
Start with no permissions. Add only the specific actions and resources the app needs; CloudTrail and IAM Access Analyzer show you what it really uses. Add conditions. Use separate roles for each service and each environment. Review them regularly, and add SCP guardrails on top.

**Q6. What is a supply-chain attack, and how do you defend against it?**
Use §2, with the Trivy example.

**Q7. How did you do "port hardening" at Koko?**
"I closed everything that wasn't needed. Security groups allowed only the load balancer to reach the services, and only the services to reach their databases. There was no SSH open to the internet, and management access went through controlled paths." Say only what you actually changed.

**Q8. How do you protect a public API against DDoS?**
Put CloudFront or Global Accelerator in front, so attacks are absorbed at the edge. Use AWS Shield: Standard is automatic, and Advanced adds layer 3 and 4 protection plus a response team. Add WAF rate-based rules and managed rule groups. Use autoscaling with a sensible maximum, caching, and per-customer API keys with throttling.
