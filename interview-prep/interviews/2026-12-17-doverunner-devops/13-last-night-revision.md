# 13 · Last-night revision sheet (Wednesday 16 Dec)

One page of facts you must not fumble. Read it once Wednesday evening and once Thursday morning. Nothing new after that.

## Your numbers (say each with the company)

| Number | Story |
|---|---|
| **10 → 2 min** deploy time | Koko: Jenkins deploys → Argo CD GitOps |
| **30%** EKS cost cut | One2N: gp3, Graviton, telemetry pods in one AZ |
| **20-30%** infra cost cut | Koko: Swarm → EKS migration with right-sizing |
| **30-40%** smaller images | Koko: multi-stage, slim bases, layer order, .dockerignore |
| **2 h → 20 min** env setup | Perfios: Ansible |
| **99.9%** uptime | Koko and Perfios |
| **3 clusters, 6-7 services each, ~100 pods** | Koko EKS (dev/stage/prod), HPA, RDS per service with read replica |
| **One ALB per cluster, from Ingress, host + path rules** | Koko: one hostname per service (a.<domain>, b.<domain>), path rules inside; AWS Load Balancer Controller, target-type ip, IngressGroup shares one ALB |
| **1 Auto Mode cluster per env (dev, staging + qa, prod); confirm 2 vs 3** | One2N Mixxi: 3 services (~15 workloads in prod), Kafka (MSK), pod subnets on secondary CIDR, GitHub Actions OIDC → ECR → Argo CD, Terragrunt |
| **6+ yrs total, 5.7 in DevOps/SRE** | Exact v2 resume wording |

## What they asked before (from your notes, 14 Dec) → your one-line answer

| Asked | Say |
|---|---|
| Past experience | "I" for what you built (Terraform clusters, Swarm → EKS, Argo CD, federated Prometheus, Blackbox); "we" for team diagnosis |
| Architecture of past company | Draw Koko: users → edge → 3 EKS (dev/stage/prod) → RDS per service + replica → Secrets Manager / Identity Center → Bitbucket → Jenkins → SonarCloud → Argo CD → Prometheus federation + Grafana + Blackbox. Only draw what you can defend |
| SNS vs SQS | SNS pushes one message to every subscriber; SQS holds it until one consumer deletes it. Fan-out = SNS → many SQS queues |
| SQS + Lambda | Visibility timeout ≥ 6× function timeout; DLQ after maxReceiveCount; return `batchItemFailures` so only failed messages retry |
| Lambda limits | 128 MB-10,240 MB; 1,000 concurrent per Region default; timeout "15 min classic, docs now say up to 30" |
| GuardDuty | Reads CloudTrail, VPC Flow Logs, DNS logs (+ S3/EKS/Runtime/RDS/Lambda/Malware plans); only reports. Act via EventBridge (severity ≥ 7) → SNS / Lambda isolate. "I haven't run it in production" |
| Terraform | Remote state in S3 with `use_lockfile`; for_each over count; plan in CI, apply after approval |
| Python | Dict counting, sort by value, split/strip, file reading; talk while typing, test with one small input |

## DoveRunner in 4 lines
1. INKA Entworks + AppSealing + PallyCon → DoveRunner, 17 Mar 2025. CEO James Ahn.
2. Mobile App Security (anti-tamper, RASP, no-code) + Content Security (Multi-DRM, watermarking).
3. License service on AWS, multi-region, claims 99.95%; SPEKE with MediaConvert/MediaPackage.
4. Android sealing CLI `sealing.jar` uploads the APK/AAB to regional endpoints (Tokyo, **India**, Jakarta) and returns it sealed; must be re-signed.

## Ten definitions in one line each
1. **CI** = every merge built + tested; **CD (delivery)** = always deployable, approved to prod; **continuous deployment** = auto to prod.
2. **GitOps** = desired state in Git, in-cluster agent pulls and reconciles; rollback = git revert.
3. **Counter / gauge / histogram / summary**: up only (use `rate`) / up-down / buckets (aggregatable, p99) / client quantiles (not aggregatable).
4. **p99** = 99% of requests are faster than this.
5. **Readiness** fail → out of endpoints; **liveness** fail → restart; **startup** protects slow starters.
6. **Requests** = scheduling + HPA base; **limits** = memory OOM-kill, CPU throttle.
7. **ALB 503** = no registered targets; all unhealthy = fail open (→ 502/504); **502** = bad response; **504** = timeout.
8. **Private subnet internet** = route `0.0.0.0/0 → NAT GW` in a public subnet with IGW route.
9. **Terraform state** = code ↔ real IDs, remote in S3 with `use_lockfile` (1.10+), secrets inside, so lock it down.
10. **SLO 99.95%** = 21.6 min/month budget.

## Commands with the flag you forgot before
- `grep -E '5[0-9]{2}'` (extended regex) · `grep -v` invert · `grep -c` count
- `sed -i 's/a/b/g' file` (in place; without `-i` only prints)
- `find /var/log -name '*.log' -mtime +7 -delete` (older than 7 days; `-print` first)
- `awk '{print $1}' log | sort | uniq -c | sort -rn | head` (sort before uniq!)
- `kubectl logs pod --previous` · `kubectl describe pod` (Events) · `kubectl get events --sort-by=.lastTimestamp`
- `terraform plan -out=tfplan && terraform apply tfplan`
- `curl -s -o /dev/null -w '%{http_code}' --max-time 5 URL`
- `openssl s_client -connect host:443 -servername host | openssl x509 -noout -enddate`

## Gap lines (exact words)
- **GitHub Actions:** "Not in production; GitLab CI and Jenkins yes; same model, I can write the workflow now."
- **Go:** "I read Go; I script in Bash and Python. I know why infra uses it: static binaries, goroutines, the whole cloud-native ecosystem."
- **GCP/Azure:** "AWS hands-on; here's the mapping." (GKE/AKS, GCS/Blob, Workload Identity/Managed Identity)
- **Trivy/Snyk/Vault:** "SonarCloud and Secrets Manager in production; image scanning is the next gate I'd add." (+ "practised Trivy in a lab" only if you did)
- **ELK:** "At my traineeship; Prometheus/Grafana in production."

## Your two questions for them
1. Is the India sealing endpoint run from an AWS region here, and does the India team own that stack?
2. What would you want this role to improve first in the pipeline?

## Logistics
Seoul = India + 3 h 30 min. Expected 18 LPA, immediate, ready to relocate to Navi Mumbai, open to Seoul travel (passport via Tatkaal).
