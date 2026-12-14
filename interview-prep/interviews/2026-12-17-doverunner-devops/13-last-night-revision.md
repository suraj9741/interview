# 13 · Last-night revision sheet (Wednesday 16 Dec)

These are the facts you must not get wrong. Read this page once on Wednesday evening and once on Thursday morning. Don't learn anything new after that.

## Your numbers (always say which company)

| Number | What it means |
|---|---|
| **10 minutes to 2 minutes** deploy time | Koko: I moved deployments from Jenkins to Argo CD (GitOps). |
| **30%** lower EKS cost | One2N: gp3 volumes, Graviton instances, and telemetry pods kept in one AZ. |
| **20-30%** lower infrastructure cost | Koko: the Docker Swarm to EKS migration, with right-sizing. |
| **30-40%** smaller images | Koko: multi-stage builds, slim base images, better layer order, and a `.dockerignore` file. |
| **2 hours to 20 minutes** environment setup | Perfios: Ansible. |
| **99.9%** uptime | Koko and Perfios. |
| **3 clusters, 6-7 services each, about 100 pods** | Koko: one EKS cluster each for dev, stage and prod. Each service has an HPA, and its own RDS database with a read replica. |
| **One ALB per cluster** | Koko: Kubernetes Ingress created the ALB. Each service has its own hostname (a.<domain>, b.<domain>), and some route by path too. All services in a cluster share the ALB. |
| **3 EKS Auto Mode clusters** | One2N Mixxi: dev, staging (QA is a namespace inside it) and prod. Main services talk through Kafka (MSK). Pods use subnets on a secondary CIDR. GitHub Actions with OIDC pushes to ECR, and Argo CD deploys. The infrastructure is Terragrunt. |
| **6+ years in total, 5.7 in DevOps/SRE** | Use exactly the wording on your resume. |

## What they asked before, and your short answer

**Past experience:** say "I" for what you built (the Terraform clusters, Swarm to EKS, Argo CD, federated Prometheus, Blackbox). Say "we" when the team found a problem together.

**Your past company's architecture:** draw Koko in this order. Users, then DNS and the ALB, then the three EKS clusters, then an RDS database per service with a replica, then Secrets Manager and Identity Center, then the pipeline (Bitbucket, Jenkins, SonarCloud, Argo CD), and last the monitoring (federated Prometheus, Grafana, Blackbox). Only draw what you can explain. Have Mixxi ready as your second diagram.

**SNS or SQS:** SNS pushes a copy of each message to every subscriber. SQS keeps each message until one worker processes and deletes it. Fan-out means one SNS topic sending to several SQS queues.

**SQS with Lambda:** set the queue's visibility timeout to at least 6 times the function timeout. Use a DLQ after `maxReceiveCount` failures. Return `batchItemFailures` so that only the failed messages are retried.

**Lambda limits:** memory from 128 MB to 10,240 MB. 1,000 functions running at once per Region by default. Timeout: "15 minutes classically; AWS now allows up to 30."

**GuardDuty:** it reads CloudTrail, VPC Flow Logs and DNS logs, plus optional plans for S3, EKS, runtime, RDS, Lambda and malware. It only reports; it never blocks. You act on findings with an EventBridge rule (severity 7 or higher) that sends to SNS and to a Lambda that isolates the instance. Say honestly: "I haven't run it in production."

**Terraform:** remote state in S3 with `use_lockfile`. Prefer `for_each` over `count`. Run plan in CI, and apply only after approval.

**Python:** counting with a dictionary, sorting by value, `split` and `strip`, reading a file. Talk while you type, and test with one small input.

## DoveRunner in four sentences

1. INKA Entworks, AppSealing and PallyCon became DoveRunner on 17 March 2025. The CEO is James Ahn.
2. They sell Mobile App Security (anti-tamper and RASP, with no coding needed) and Content Security (Multi-DRM and watermarking).
3. Their license service runs on AWS in several Regions and claims 99.95% availability. It works with AWS MediaConvert and MediaPackage through SPEKE.
4. Their Android sealing tool, `sealing.jar`, uploads the APK or AAB to a regional server (Tokyo, India or Jakarta) and gets it back sealed. The app must then be signed again.

## Ten definitions, one sentence each

1. **CI** builds and tests every merge. **Continuous delivery** means the code is always ready to deploy, and someone approves the release to prod. **Continuous deployment** means every change goes to prod automatically.
2. **GitOps** means the desired state lives in Git, and an agent in the cluster pulls it and applies it. To roll back, you revert the Git commit.
3. **Prometheus metric types:** a counter only goes up (use `rate()`); a gauge goes up and down; a histogram has buckets and can be combined across pods (use it for p99); a summary calculates quantiles in the app and can't be combined.
4. **p99** is the time that 99% of requests are faster than.
5. **Probes:** if the readiness probe fails, the pod gets no traffic. If the liveness probe fails, the container is restarted. The startup probe gives slow apps time to start.
6. **Requests** are used for scheduling and as the HPA's base. **Limits** are the maximum: going over the memory limit kills the container (OOM), and going over the CPU limit slows it down (throttling).
7. **ALB errors:** 503 means no registered targets. If all targets are unhealthy, the ALB "fails open" and sends traffic anyway. 502 means the target sent a bad response. 504 means the target didn't answer in time.
8. **Internet from a private subnet:** the route table needs `0.0.0.0/0` pointing to a NAT gateway, and the NAT gateway must sit in a public subnet that has a route to the internet gateway.
9. **Terraform state** maps your code to the real resource IDs. Keep it remote in S3 with `use_lockfile` (Terraform 1.10 and later). It can contain secrets, so lock it down.
10. **An SLO of 99.95%** allows 21.6 minutes of downtime per month.

## Commands with the flag you forgot before

- `grep -E '5[0-9]{2}'` uses extended regex. `grep -v` shows lines that don't match. `grep -c` counts matching lines.
- `sed -i 's/a/b/g' file` changes the file in place. Without `-i`, it only prints the result.
- `find /var/log -name '*.log' -mtime +7 -delete` deletes logs older than 7 days. Run it with `-print` first to see what it would delete.
- `awk '{print $1}' log | sort | uniq -c | sort -rn | head` counts each IP. You must `sort` before `uniq`.
- `kubectl logs pod --previous` shows the logs of the last crashed container. `kubectl describe pod` shows the Events. `kubectl get events --sort-by=.lastTimestamp` shows recent events in order.
- `terraform plan -out=tfplan && terraform apply tfplan` applies exactly the plan you reviewed.
- `curl -s -o /dev/null -w '%{http_code}' --max-time 5 URL` prints only the HTTP status code.
- `openssl s_client -connect host:443 -servername host | openssl x509 -noout -enddate` shows when a certificate expires.

## What to say about your gaps (exact words)

- **GitHub Actions:** "I've used GitLab CI and Jenkins in production. GitHub Actions works the same way, and I can write a workflow now." If you really worked on Mixxi's GitHub Actions workflows, say what you did instead.
- **Go:** "I can read Go. I write scripts in Bash and Python. I know why infrastructure tools use Go: single static binaries, goroutines for concurrency, and the whole cloud-native ecosystem."
- **GCP and Azure:** "I'm hands-on with AWS, and here is how it maps." (GKE and AKS for EKS, GCS and Blob for S3, Workload Identity and Managed Identity for IAM roles.)
- **Trivy, Snyk, Vault:** "In production I used SonarCloud and Secrets Manager. Image scanning is the next gate I'd add." Add "I've practised Trivy in a lab" only if you did.
- **ELK:** "I used it during my traineeship. In production I used Prometheus and Grafana."

## Your two questions for them

1. Is the India sealing endpoint run from an AWS Region in India, and does the India team own that stack?
2. What would you want this role to improve first in the pipeline?

## Logistics

Seoul is 3 hours 30 minutes ahead of India. Expected salary 18 LPA. You can join immediately, you're ready to relocate to Navi Mumbai, and you're open to travelling to Seoul (passport through Tatkaal).
