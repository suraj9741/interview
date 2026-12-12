# 05 · AWS cloud infrastructure (and the GCP/Azure map)

![Two-region active-active layout: Seoul and Mumbai behind Route 53, each with a 3-tier VPC](diagrams/dv-05-aws-multi-region.drawio.svg)

**Your evidence:** Terraform-provisioned EC2, RDS, Route 53, ELB, Auto Scaling, VPC (Perfios); EKS + RDS per service with read replica (Koko); EKS cost −30% via gp3, Graviton, AZ co-location; QuickSight + CUR FinOps (One2N); IAM + IAM Identity Center; Secrets Manager. You've also covered 23 SAA sheets in [interview-prep/aws/](../../aws/): use them for depth.

**Your past misses here:** private EC2 has no internet (NAT + route table), ALB needs 2 AZs, ALB 503 vs 502/504. All in §2-§3.

---

## 1. Regions relevant to DoveRunner

| Region | Code | Why it matters |
|---|---|---|
| Asia Pacific (Seoul) | `ap-northeast-2` | Korean HQ / customers |
| Asia Pacific (Mumbai) | `ap-south-1` | India team + Indian customers; their India sealing endpoint `in-api.appsealing.com` [Certain the endpoint exists; Guessing it's this region] |
| Asia Pacific (Tokyo) | `ap-northeast-1` | Their docs label the global endpoint "Global/Tokyo" [Certain] |
| Asia Pacific (Jakarta) | `ap-southeast-3` | Indonesia endpoint exists [Certain]; region code [Certain AWS fact] |

**Region = several AZs** (physically separate data centres, low-latency links). Design for **AZ failure** (multi-AZ) always; **Region failure** (multi-region) when the business needs it, like a license service claiming 99.95%.

**Data residency:** BFSI customers in India/Korea may require data to stay in-country. Separate regional stacks (instead of one global one) are often a compliance decision, not just latency.

---

## 2. VPC: the design you should be able to draw

**Standard 3-tier VPC per region** (e.g. `10.20.0.0/16`):

| Subnet tier | Per AZ (×3) | Route table | Contains |
|---|---|---|---|
| **Public** | /24 | `0.0.0.0/0 → Internet Gateway` | ALB/NLB, NAT Gateways |
| **Private app** | /20 (big: VPC CNI pods use IPs) | `0.0.0.0/0 → NAT Gateway` (in same AZ) | EKS nodes/pods, EC2 workers |
| **Private data** | /24 | no internet route | RDS, ElastiCache |

Plus **VPC endpoints**: gateway endpoints for **S3** and DynamoDB (free, keep S3 traffic off the NAT: saves NAT data processing cost), interface endpoints (PrivateLink) for ECR, STS, Secrets Manager, CloudWatch Logs if you want nodes with no NAT at all.

### Why can't my private EC2 reach the internet? (you missed this)

Check in order:
1. **Route table** of the instance's subnet: is there `0.0.0.0/0 → nat-xxxx`? (Not to the IGW: a private instance has no public IP, so an IGW route doesn't help.)
2. **NAT Gateway** exists, is in a **public** subnet, and that public subnet's route table has `0.0.0.0/0 → igw-xxxx`. NAT GW has an Elastic IP (public NAT).
3. **Security group outbound** allows it (default SG allows all outbound).
4. **NACL** on both subnets allows outbound **and the return traffic on ephemeral ports 1024-65535** (NACLs are stateless).
5. DNS: VPC `enableDnsSupport` on; can it resolve?
6. Evidence: **VPC Flow Logs** (REJECT = SG/NACL), **Reachability Analyzer**.

| Security Group | NACL |
|---|---|
| Instance/ENI level | Subnet level |
| **Stateful**: return traffic automatically allowed | **Stateless**: must allow return traffic explicitly |
| Allow rules only | Allow **and deny** rules, evaluated in number order, first match wins |
| Can reference other SGs (e.g. "allow 5432 from the app SG") | IP ranges only |

**Newer fact:** AWS launched a **Regional NAT Gateway** (Nov 2025) that spans AZs automatically, as an option to one NAT GW per AZ. [Certain from your SAA sheet 21]

### Connecting VPCs / regions

| Option | Use |
|---|---|
| **VPC peering** | 1:1, non-transitive, works cross-region; CIDRs must not overlap |
| **Transit Gateway** | Hub for many VPCs + VPN/Direct Connect; **inter-region peering** between TGWs |
| **PrivateLink** | Expose one service privately to other VPCs/accounts |
| Site-to-Site VPN / Direct Connect | On-prem/office links |

Plan **non-overlapping CIDRs** across regions from day one (e.g. Seoul `10.10.0.0/16`, Mumbai `10.20.0.0/16`), or you can't peer them later. (Overlapping CIDRs was one of your One2N deep dives.)

---

## 3. Load balancing

| | ALB | NLB |
|---|---|---|
| Layer | 7 (HTTP/HTTPS/gRPC) | 4 (TCP/UDP/TLS) |
| Routing | Host/path/header rules, redirects, fixed responses | Ports only |
| IP | DNS name, IPs change | **Static IP per AZ** / Elastic IP; good for allow-listing (BFSI firewalls) |
| Extras | WAF, Cognito/OIDC auth | Ultra-low latency, millions of req/s, preserves source IP |
| AZs | **Needs at least 2 AZs (subnets)** | Can be 1 AZ |

**HTTP errors from an ALB (you mixed these up):**

| Code | Meaning | Usual cause |
|---|---|---|
| **502 Bad Gateway** | Target sent a bad/closed response | App crashed mid-request, connection reset, keep-alive timeout of the app **shorter** than the ALB idle timeout (60 s default), malformed response |
| **503 Service Unavailable** | No targets to send to | **No registered targets** in the target group (e.g. a deploy deregistered everything, wrong target group). If targets are registered but **all unhealthy**, the ALB **fails open** and still routes to them (so you then see 502/504, not 503). |
| **504 Gateway Timeout** | Target didn't answer in time | App too slow, DB slow, SG blocks ALB → target (connection timeout), idle timeout exceeded |
| **460** | Client closed connection before the ALB answered | Client timeout shorter than backend time |
| 4xx from the target | App's own response | Not an ALB problem |

Find which: ALB **access logs** (`elb_status_code` vs `target_status_code`), CloudWatch `HTTPCode_ELB_5XX_Count` vs `HTTPCode_Target_5XX_Count`, `UnHealthyHostCount`, target group health reasons.

---

## 4. IAM (security company: expect depth)

- **Principals**: users (avoid for humans: use **IAM Identity Center** SSO, which you managed), roles (temporary credentials via STS), services.
- **Policy evaluation**: explicit **Deny** wins → then an Allow is needed from identity or resource policy → default **implicit deny**. Organizations **SCPs** and **permission boundaries** set the maximum; they don't grant.
- **Least privilege** in practice: start from the actions the app actually calls (CloudTrail / IAM Access Analyzer policy generation), scope resources by ARN, add conditions (`aws:SourceVpce`, `aws:PrincipalOrgID`, tags).
- **Roles everywhere**: EC2 instance profiles, IRSA/Pod Identity for pods, OIDC federation for CI (no access keys), cross-account `AssumeRole` with external ID for third parties.
- **Multi-account** (AWS Organizations): separate accounts for prod / non-prod / security / logging; SCPs to deny leaving regions, disabling CloudTrail, etc.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["s3:GetObject", "s3:PutObject"],
    "Resource": "arn:aws:s3:::sealing-uploads-ap-south-1/jobs/*",
    "Condition": { "Bool": { "aws:SecureTransport": "true" } }
  }]
}
```
Explain: only read/write objects, only under `jobs/`, only over TLS. No `s3:*`, no `Resource: "*"`.

---

## 5. Compute, data and the services a sealing/DRM platform would use

| Need | Service | Note |
|---|---|---|
| Containers | **EKS** (your core), ECS/Fargate | |
| Async jobs (sealing) | **S3** (upload/download via **pre-signed URLs**), **SQS** (job queue, DLQ for poison messages), workers on EKS scaling on queue depth (**KEDA** SQS scaler) | [Likely] pattern |
| Relational DB | **RDS / Aurora** Multi-AZ; read replicas for read scaling; **Aurora Global Database** for cross-region DR (replica lag typically < 1 s) | Koko: separate RDS per service + read replica |
| Cache / sessions | ElastiCache (Redis/Valkey) | License token caching [Guessing] |
| Global entry | **Route 53** (latency / geolocation / failover routing + health checks), **CloudFront**, **Global Accelerator** (anycast static IPs, fast regional failover) | |
| Keys | **KMS** (envelope encryption, per-region keys, multi-Region keys), **CloudHSM** (FIPS 140-3 Level 3, single-tenant) for DRM-grade key custody [Guessing they use HSMs] | |
| Secrets | **Secrets Manager** (rotation), SSM Parameter Store | Your resume |
| Edge security | **WAF** (rate limits, managed rules, IP sets), **Shield** (DDoS) | |
| Audit / detect | **CloudTrail** (who did what), **GuardDuty** (threat detection), **Config** (compliance rules), Security Hub | |

**RDS Multi-AZ vs read replica (classic):** Multi-AZ = synchronous standby in another AZ for **availability** (automatic failover, ~1-2 min, DNS endpoint flips; standby not readable in the classic setup). Read replica = **asynchronous** copy for **read scaling** (or cross-region DR, promotable manually). Koko had read replicas per service.

---

## 6. High availability and DR (multi-region thinking)

| DR strategy | RTO / RPO | Cost | What runs in DR region |
|---|---|---|---|
| Backup & restore | Hours / hours | $ | Only backups (snapshots copied cross-region, AWS Backup) |
| Pilot light | 10s of minutes | $$ | Data replicated (DB replica), compute off |
| Warm standby | Minutes | $$$ | Scaled-down full stack running |
| **Multi-site active-active** | ~0 / seconds | $$$$ | Full stack in both, traffic split by Route 53 latency routing |

**RPO** = how much data you can lose (time since last good copy). **RTO** = how long until you're back.

A license service with 99.95% (≈ 22 min downtime/month, 4.4 h/year) [Certain math: 0.05% × 30 days × 24 h × 60 = 21.6 min] needs at least multi-AZ, realistically multi-region with automated failover.

Your related experience: "Automated **RDS backup** processes using **Jenkins** pipelines to enhance disaster recovery readiness" (Koko). Be ready: "What did the pipeline do?" → "Scheduled job that took/verified RDS snapshots and copied them [say only what you did]; the important part is testing restores, not only taking backups."

---

## 7. Cost (you have strong numbers here; use them)

> "At One2N I cut EKS cost by about **30%**: moved EBS volumes from gp2 to **gp3** (about 20% cheaper per GB with baseline 3,000 IOPS / 125 MB/s included), moved node groups to **Graviton** (ARM, better price-performance; needed multi-arch images), and **co-located telemetry pods in one AZ** because cross-AZ data transfer is charged per GB in each direction and our metrics/logs traffic was crossing AZs constantly. I also built **QuickSight dashboards on the Cost and Usage Report** in S3 so product managers could see cost per service."

Other levers: Savings Plans / Reserved Instances for steady load, **Spot** for fault-tolerant workers (sealing workers are a good fit if jobs retry) [Likely], right-sizing from actual usage (KubeCost: on your resume), S3 lifecycle policies, VPC endpoints to cut NAT processing charges, turning dev environments off at night.

**Multi-arch image for Graviton** (likely follow-up):
```bash
docker buildx build --platform linux/amd64,linux/arm64 -t $ECR/app:$TAG --push .
```
`buildx` uses BuildKit; `--platform` with two values builds both and pushes a **manifest list**, so each node pulls the right architecture. Without it, an amd64-only image on a Graviton node fails with `exec format error`.

---

## 8. GCP and Azure: the concept map for the gap

Say: "I've worked on AWS; here's how I'd translate." Never claim hands-on.

| Concept | AWS | GCP | Azure |
|---|---|---|---|
| Managed Kubernetes | EKS | GKE (Autopilot ≈ EKS Auto Mode) | AKS |
| VMs | EC2 | Compute Engine | Virtual Machines |
| Autoscaling group | ASG | Managed Instance Group | VM Scale Sets |
| Object storage | S3 | Cloud Storage (GCS) | Blob Storage |
| Private network | VPC (regional, subnets per AZ) | VPC (**global**, subnets regional) | VNet (regional) |
| Load balancer L7 | ALB | Cloud Load Balancing (global HTTP(S) LB) | Application Gateway / Front Door |
| Managed SQL | RDS / Aurora | Cloud SQL / AlloyDB | Azure SQL / Database for PostgreSQL |
| Identity / roles | IAM roles, policies | IAM, **service accounts** | Entra ID, **managed identities**, RBAC |
| Pod → cloud identity | IRSA / Pod Identity | Workload Identity | Workload Identity (Entra) |
| Secrets | Secrets Manager | Secret Manager | Key Vault |
| Keys | KMS | Cloud KMS | Key Vault keys / Managed HSM |
| Queue | SQS | Pub/Sub, Cloud Tasks | Service Bus, Storage Queues |
| Serverless | Lambda | Cloud Run / Cloud Functions | Functions / Container Apps |
| Monitoring | CloudWatch | Cloud Monitoring/Logging | Azure Monitor / Log Analytics |
| Container registry | ECR | Artifact Registry | ACR |
| IaC native | CloudFormation | Deployment Manager (Infrastructure Manager) | ARM / Bicep |
| CI/CD native | CodePipeline | Cloud Build | Azure DevOps Pipelines |

Terraform works with all three (providers `aws`, `google`, `azurerm`), which is the honest bridge: "My Terraform skills transfer; only the resource names change."

---

## 9. Likely questions with model answers

**Q1. Design a highly available web application on AWS.** → Route 53 → (CloudFront + WAF) → ALB across 3 AZs in public subnets → EKS/ASG in private app subnets spread across AZs → RDS Multi-AZ in private data subnets → ElastiCache; NAT per AZ (or Regional NAT GW); S3 via gateway endpoint; Secrets Manager; CloudWatch/Prometheus monitoring; backups cross-region. Then: "for multi-region, duplicate the stack and use latency routing with health checks, Aurora Global Database for data."

**Q2. Private instance can't reach the internet.** → §2 checklist.

**Q3. ALB returns 502/503/504.** → §3 table, then how to tell which side.

**Q4. How do you give a pod access to S3 without access keys?** → IRSA or Pod Identity: ServiceAccount → IAM role with a least-privilege policy; SDK picks up temporary credentials automatically.

**Q5. Someone deleted a production resource. How do you find out who?** → CloudTrail event history (90 days in console) / trail in S3 or CloudTrail Lake; filter by event name (`DeleteDBInstance`) and resource; then prevent: SCPs, deletion protection, IAM least privilege, Terraform `prevent_destroy`.

**Q6. How do you secure an S3 bucket with customer uploads?** → Block Public Access on, bucket policy deny non-TLS, SSE-KMS encryption, access only through pre-signed URLs with short expiry, lifecycle to delete processed uploads, access logging, Macie for sensitive data if relevant.

**Q7. What's the difference between Multi-AZ and read replicas?** → §5.

**Q8. How would you reduce our AWS bill?** → Measure first (CUR, Cost Explorer by tag/service), then your 30% levers, then commitments. Tag everything (team, service, env) so cost is attributable.

**Q9. What's a VPC endpoint and why use it?** → Private access to AWS services without the internet/NAT: gateway (S3, DynamoDB, free, route table entry) and interface (PrivateLink ENI, hourly + per GB). Security (traffic stays on AWS network, bucket policy can require `aws:SourceVpce`) and cost (avoid NAT data processing).

**Q10. 99.95% availability: what does that mean for design?** → ~22 min/month. No single AZ dependency; health checks + automatic failover; deploys must be zero-downtime; probably multi-region for the license path; measure it as an SLO from the user's side (synthetic checks, like your Blackbox probes).
