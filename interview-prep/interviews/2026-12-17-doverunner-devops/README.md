# DoveRunner · DevOps Engineer (Seoul & India team, Navi Mumbai) · technical round 1, Thu 17 Dec 2026

![What DoveRunner sells and what its DevOps engineer keeps running](diagrams/dv-01-company-and-role.drawio.svg)

**The uncomfortable truth first:** the JD header says **7-10 years** and you have 6+ total (5.7 in DevOps/SRE). They shortlisted you anyway, so the resume passed; round 1 now decides whether your **depth** makes up for the years. Depth here means two things: you answer with **your own projects and numbers** instead of textbook lines, and you show a **method** on scenario questions. Your last three interviews went wrong on recall, not knowledge, so read each file **and then say the model answers out loud**. A mock interview comes later, when you ask for it.

Applied 9 Dec through Uplers (Ruhi Saiyed); company confirmed as **DoveRunner** (formerly INKA Entworks / AppSealing / PallyCon), https://doverunner.com/.

## The JD in one table

| JD requirement | Your evidence | Gap? | File |
|---|---|---|---|
| CI/CD (Jenkins, GitHub Actions, GitLab CI) | GitLab CI (Perfios), Jenkins → Argo CD 10 → 2 min (Koko) | GitHub Actions: map it, don't claim it | [02](02-cicd-pipelines.md) |
| Docker + Kubernetes in production | Swarm → EKS, 3 clusters ~100 pods, EKS Auto Mode, images −30-40% | none | [03](03-docker.md), [04](04-kubernetes.md) |
| AWS / GCP / Azure | AWS: Terraform VPC/EC2/RDS/ELB/R53, EKS cost −30% | GCP/Azure: concept map | [05](05-aws-cloud.md), [06](06-terraform.md) |
| Bash / Python / Go | Shell (all roles), Python basic, Ansible | Go: honest "read, not production" | [07](07-bash-scripting.md), [08](08-python-and-go.md) |
| Prometheus / Grafana / ELK | Federated Prometheus, Grafana, Blackbox on payment APIs | ELK only as trainee | [09](09-observability.md) |
| (Implied) security product company | Secrets Manager + K8s, IAM Identity Center, SonarCloud, hardening | Trivy/Snyk/Vault: concepts | [10](10-devsecops-and-security.md) |
| "Technically rigorous", "communicate findings", "propose improvements" | Method + STAR stories | | [11](11-linux-and-networking.md), [12](12-scenarios-and-behavioural.md) |

## Files (read in this order)

**Start with 14.** Suraj's notes from people who sat this round (14 Dec) say they asked: past experience in the first person, an architecture diagram of your past company, CI/CD, Terraform, SNS/SQS/Lambda, scenarios, GuardDuty, resume questions and Python coding. Chapter 14 covers those directly; the other chapters go deeper.

| # | File | What's inside | Time |
|---|---|---|---|
| 14 | [What they asked](14-what-they-asked.md) | Their past questions, "I" vs "we", **Koko and Mixxi architectures to draw + 2-minute walkthroughs**, SNS/SQS/Lambda (fan-out, DLQ, partial batch failures, tested handler), GuardDuty (sources, crypto-mining scenario, EventBridge routing), 12 Python problems (tested), resume bullet → question table | 1.5 h |
| 01 | [Company, role and pitch](01-company-role-and-pitch.md) | DoveRunner facts with sources, how their sealing CLI works, likely infra, JD map, gap wording, 90-second intro, why DoveRunner, questions to ask | 45 min |
| 02 | [CI/CD pipelines](02-cicd-pipelines.md) | Stages, Jenkins (architecture + Jenkinsfile), GitLab CI (+ cache vs artifacts), GitHub Actions mapping + OIDC workflow, pinning actions (Trivy 2026 compromise), Argo CD, deployment strategies, mobile/SDK pipelines, 12 Q&A | 2 h |
| 03 | [Docker](03-docker.md) | Namespaces/cgroups, a production Dockerfile line by line, CMD vs ENTRYPOINT, your 30-40% story, Go distroless build, commands + exit codes, Swarm → EKS, 8 Q&A | 1 h |
| 04 | [Kubernetes](04-kubernetes.md) | Architecture, **pod startup step by step**, probes, full manifest (Deployment/Service/HPA/PDB) explained, networking, CA vs Karpenter vs Auto Mode, PVC expansion, secrets, RBAC, troubleshooting by status, EKS upgrades, 12 Q&A | 2.5 h |
| 05 | [AWS](05-aws-cloud.md) | Their regions, VPC design, private-subnet internet checklist, ALB 502/503/504, IAM, services for a sealing/DRM platform, DR, cost, GCP/Azure map, 10 Q&A | 1.5 h |
| 06 | [Terraform](06-terraform.md) | Every command + flag, state/backend/locking (`use_lockfile`), count vs for_each, lifecycle, multi-env layout, CI, drift/import, 10 Q&A, tested lab | 1.5 h |
| 07 | [Bash](07-bash-scripting.md) | `set -euo pipefail`, quoting, parameter expansion, **grep -E, awk, sed -i, find -mtime** with without-vs-with output, 4 tested scripts, drills | 2 h |
| 08 | [Python and Go](08-python-and-go.md) | Python essentials, log report with p95/p99, boto3 paginator script + test, drills; Go: why infra uses it, a concurrent health checker explained | 1.5 h |
| 09 | [Observability](09-observability.md) | Prometheus architecture, **federation (your story)**, metric types, 10 PromQL queries, alert rules, SLO/error budget, Blackbox relabelling, ELK/EFK/Loki, 9 Q&A | 1.5 h |
| 10 | [DevSecOps and security](10-devsecops-and-security.md) | SAST/SCA/SBOM/signing, supply-chain incidents, secrets (Secrets Manager, Vault concepts), Trivy flags + lab, K8s and AWS security, mobile signing/DRM basics, 8 Q&A | 1 h |
| 11 | [Linux and networking](11-linux-and-networking.md) | What happens on `curl https://…`, refused vs timeout, ports/CIDR/DNS/TCP states, slow-server checklist, signals, systemd unit, 7 Q&A | 1 h |
| 12 | [Scenarios and behavioural](12-scenarios-and-behavioural.md) | The 5-step method, 12 technical scenarios, 10 STAR answers from your projects, phrases that help | 1.5 h |
| 13 | [Last-night revision](13-last-night-revision.md) | One page: your numbers, definitions, flags, gap lines | 15 min |

**Labs (all run and checked on 12 Dec 2026):** [labs/bash/](labs/bash/) (4 scripts + sample log; shellcheck clean), [labs/python/](labs/python/) (log report, boto3 snapshot cleaner, 12 interview problems, SQS Lambda handler; all unit tests pass, the last two added 14 Dec), [labs/go/](labs/go/) (concurrent health checker; `go vet` clean), [labs/terraform/](labs/terraform/) (two-region VPC module; `terraform validate` + `fmt -check` pass).

## Study plan: Monday evening to Thursday (redone 14 Dec)

Nothing was read before Monday, so the plan restarts Monday 6 PM, and chapter 14 (their past questions) leads every day. The interview time isn't known yet; adjust Thursday when you hear.

| Day | Main blocks | Say / draw out loud |
|---|---|---|
| **Mon 14, 6-10:30 PM** | 14 §1-2 Koko + §2b Mixxi architecture, 01 pitch, 02 CI/CD §1-3 and 6 | Draw Koko ×3 (4 by bedtime), intro ×5, Argo CD story ×3 |
| **Tue 15, 9 AM-9:30 PM** | 14 §3 SNS/SQS/Lambda (type the handler), 06 Terraform §1-4 and 8, 14 §5 + 08 Python (6 problems from blank), 04 K8s core, 02 rest + 03 Docker, 07 Bash | Fan-out + DLQ, Koko drawing |
| **Wed 16, 9 AM-10 PM** | 14 §4 GuardDuty + 10 Security, 12 Scenarios (answer before reading), 14 §6 resume questions, Python other 6, 05 AWS, 09 Observability stories | 13 revision sheet; final Koko drawing; sleep by 11 PM |
| **Thu 17** | 13 once, intro once, Koko once, two questions for them | Interview |

If you run late, skip in this order: Go part of 08, 11 Linux/networking, 03 beyond multi-stage, 10 §6-7. **Never skip chapter 14** or saying answers out loud.

## Diagrams

All 15 diagrams live in [diagrams/](diagrams/) (draw.io `.drawio.svg`, editable in draw.io, generated by `tools/diagrams_doverunner.py`).

## Sources

DoveRunner [rebrand press release](https://doverunner.com/press-release/inka-entworks-appsealing-and-pallycon-announce-rebranding-and-name-change-to-doverunner/), [license service](https://doverunner.com/content-security/license-service), [AWS Media blog on DoveRunner Multi-DRM](https://aws.amazon.com/blogs/media/how-doverunner-multi-drm-cloud-integrates-with-aws-media-services), [Android CI/CD integration](https://docs.doverunner.com/mobile-app-security/android/cicd/how-to-integrate-with-cicd-pipeline/), [Jenkins integration](https://docs.doverunner.com/mobile-app-security/android/cicd/jenkins-integration.md), [CI/CD overview](https://docs.doverunner.com/mobile-app-security/cicd), [Trivy advisory GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23). Read 12 Dec 2026. Company infrastructure beyond these pages is inference and is tagged [Likely]/[Guessing] in the notes.
