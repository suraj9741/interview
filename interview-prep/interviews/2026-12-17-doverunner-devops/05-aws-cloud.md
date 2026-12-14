# 05 · AWS cloud infrastructure (and the GCP/Azure map)

![Two-region active-active layout: Seoul and Mumbai behind Route 53, each with a 3-tier VPC](diagrams/dv-05-aws-multi-region.drawio.svg)

**What you can show from your own work:**

- At Perfios you provisioned EC2, RDS, Route 53, ELB, Auto Scaling and VPC with Terraform.
- At Koko you ran EKS, with a separate RDS database for each service and a read replica for each.
- At One2N you cut EKS cost by 30% with gp3, Graviton and keeping traffic in one AZ, and you built FinOps dashboards with QuickSight and the Cost and Usage Report (CUR).
- You managed IAM and IAM Identity Center, and you used Secrets Manager.
- You have also covered 23 SAA cheat sheets in [interview-prep/aws/](../../aws/). Use them for more depth.

**Topics you missed before:** a private EC2 instance has no internet (you need a NAT gateway and a route), an ALB needs 2 AZs, and the difference between ALB 503 and 502/504. All of these are in §2 and §3.

---

## 1. Regions relevant to DoveRunner

| Region | Code | Why it matters |
|---|---|---|
| Asia Pacific (Seoul) | `ap-northeast-2` | The Korean headquarters and customers |
| Asia Pacific (Mumbai) | `ap-south-1` | The India team and Indian customers. Their India sealing endpoint is `in-api.appsealing.com`. [Certain the endpoint exists; Guessing it is in this region] |
| Asia Pacific (Tokyo) | `ap-northeast-1` | Their docs label the global endpoint "Global/Tokyo". [Certain] |
| Asia Pacific (Jakarta) | `ap-southeast-3` | An Indonesia endpoint exists. [Certain] The region code is an AWS fact. [Certain] |

- **A Region is made of several Availability Zones (AZs).** AZs are physically separate data centres joined by fast, low-latency links.
- Always design for **an AZ failure**, by spreading across several AZs. Design for **a Region failure** (multi-region) when the business needs it, for example a license service that promises 99.95%.
- **Data residency.** Banking and finance (BFSI) customers in India or Korea may require their data to stay in their own country. So separate stacks in each region, instead of one global stack, are often a compliance decision and not just about latency.

---

## 2. VPC: the design you should be able to draw

**The standard 3-tier VPC in each region** (for example `10.20.0.0/16`), with one subnet of each tier in each of 3 AZs:

| Subnet tier | Size per AZ | Route table | What runs there |
|---|---|---|---|
| **Public** | /24 | `0.0.0.0/0 → Internet Gateway` | ALB or NLB, and the NAT gateways |
| **Private app** | /20 (large, because VPC CNI pods use VPC IPs) | `0.0.0.0/0 → NAT Gateway` (in the same AZ) | EKS nodes and pods, EC2 workers |
| **Private data** | /24 | No route to the internet | RDS and ElastiCache |

Add **VPC endpoints** too:

- **Gateway endpoints** for **S3** and DynamoDB are free. They keep S3 traffic away from the NAT gateway, which saves NAT data processing cost.
- **Interface endpoints** (PrivateLink) for ECR, STS, Secrets Manager and CloudWatch Logs. With these, nodes can work with no NAT at all.

### Why can't my private EC2 reach the internet? (you missed this)

Check these in order:

1. **The route table** of the instance's subnet. Is there a route `0.0.0.0/0 → nat-xxxx`? It must point to the NAT gateway, not the internet gateway. A private instance has no public IP, so a route to the internet gateway does not help it.
2. **The NAT gateway** exists and is in a **public** subnet, and that public subnet's route table has `0.0.0.0/0 → igw-xxxx`. A public NAT gateway has an Elastic IP.
3. **The security group's outbound rules** allow the traffic. The default security group allows all outbound traffic.
4. **The NACLs** on both subnets allow the outbound traffic **and the return traffic on the ephemeral ports 1024-65535**. NACLs are stateless, so return traffic is not allowed automatically.
5. **DNS.** Is `enableDnsSupport` turned on for the VPC? Can the instance resolve names?
6. **Collect evidence** with **VPC Flow Logs** (a REJECT means a security group or NACL blocked it) and **Reachability Analyzer**.

**Security group vs NACL:**

| Security group | NACL |
|---|---|
| Works at the instance or network interface (ENI) level | Works at the subnet level |
| **Stateful**: return traffic is allowed automatically | **Stateless**: you must allow return traffic yourself |
| Has allow rules only | Has allow **and deny** rules, checked in number order; the first match wins |
| Can refer to other security groups (for example "allow 5432 from the app security group") | Can use IP ranges only |

**A newer fact:** in November 2025 AWS launched a **Regional NAT Gateway** that covers all AZs automatically. It is an alternative to running one NAT gateway per AZ. [Certain, from your SAA sheet 21]

### Connecting VPCs and regions

| Option | When to use it |
|---|---|
| **VPC peering** | Joins exactly two VPCs. It is not transitive, it works across regions, and the CIDRs must not overlap. |
| **Transit Gateway** | A hub for many VPCs plus VPN or Direct Connect. Two Transit Gateways in different regions can be joined with **inter-region peering**. |
| **PrivateLink** | Shares one service privately with other VPCs or accounts. |
| Site-to-Site VPN / Direct Connect | Links to an on-premises site or office. |

Plan **CIDRs that do not overlap** across regions from day one (for example Seoul `10.10.0.0/16` and Mumbai `10.20.0.0/16`). Otherwise you cannot peer them later. Overlapping CIDRs was one of your deep dives at One2N.

---

## 3. Load balancing

**ALB vs NLB:**

| | ALB | NLB |
|---|---|---|
| Layer | 7 (HTTP, HTTPS, gRPC) | 4 (TCP, UDP, TLS) |
| Routing | Rules by host, path and header; redirects; fixed responses | By port only |
| IP address | A DNS name; the IPs behind it change | **A static IP in each AZ**, or an Elastic IP. Good for customers who allow-list IPs in their firewalls (common in BFSI). |
| Extras | WAF, and login with Cognito or OIDC | Very low latency, millions of requests per second, keeps the client's source IP |
| AZs | **Needs at least 2 AZs (2 subnets)** | Can run in 1 AZ |

**HTTP errors from an ALB (you mixed these up before):**

- **502 Bad Gateway** means the target sent a bad response or closed the connection. Usual causes: the app crashed during the request, the connection was reset, the app's keep-alive timeout is **shorter** than the ALB's idle timeout (60 seconds by default), or the response was malformed.
- **503 Service Unavailable** means the ALB has no targets to send to. The usual cause is **no registered targets** in the target group, for example because a deploy deregistered all of them or the listener points to the wrong target group. If targets are registered but **all of them are unhealthy**, the ALB **fails open** and still sends traffic to them. In that case you see 502 or 504, not 503.
- **504 Gateway Timeout** means the target did not answer in time. Usual causes: the app or the database is too slow, a security group blocks the ALB from reaching the target (the connection times out), or the idle timeout was exceeded.
- **460** means the client closed the connection before the ALB answered. This happens when the client's timeout is shorter than the backend's response time.
- **A 4xx from the target** is the app's own response, not an ALB problem.

**How to tell which side the error came from:**

- In the ALB **access logs**, compare `elb_status_code` with `target_status_code`.
- In CloudWatch, compare `HTTPCode_ELB_5XX_Count` (made by the ALB) with `HTTPCode_Target_5XX_Count` (made by the app).
- Look at `UnHealthyHostCount` and at the health-check reasons in the target group.

---

## 4. IAM (security company: expect depth)

- **Principals** are who can act. They are users, roles and services. Avoid IAM users for humans; use **IAM Identity Center** SSO instead, which you managed. Roles give temporary credentials through STS.
- **How a policy decision is made.** First, an explicit **Deny** always wins. Next, some identity policy or resource policy must give an Allow. If nothing allows it, the default is an **implicit deny**. Organizations **SCPs** and **permission boundaries** set the maximum allowed; they never grant anything themselves.
- **Least privilege in practice.** Start from the actions the app really calls; CloudTrail and IAM Access Analyzer policy generation show you these. Limit resources by ARN. Add conditions such as `aws:SourceVpce`, `aws:PrincipalOrgID` or tags.
- **Use roles everywhere.** EC2 uses instance profiles. Pods use IRSA or Pod Identity. CI uses OIDC federation, so there are no access keys. Third parties use cross-account `AssumeRole` with an external ID.
- **Multi-account with AWS Organizations.** Use separate accounts for prod, non-prod, security and logging. Add SCPs that deny things like using other regions or turning off CloudTrail.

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

**How to explain this policy:** it allows only reading and writing objects, only under `jobs/`, and only over TLS. There is no `s3:*` and no `Resource: "*"`.

---

## 5. Compute, data and the services a sealing/DRM platform would use

| What is needed | AWS service | Notes |
|---|---|---|
| Containers | **EKS** (your core skill), or ECS/Fargate | |
| Background jobs (sealing) | **S3** for uploads and downloads through **pre-signed URLs**. **SQS** as the job queue, with a DLQ for messages that keep failing. Workers on EKS that scale on queue depth with the **KEDA** SQS scaler. | [Likely] pattern |
| Relational database | **RDS or Aurora** with Multi-AZ. Read replicas to scale reads. **Aurora Global Database** for cross-region DR (replica lag usually under 1 second). | Koko: a separate RDS per service, each with a read replica |
| Cache and sessions | ElastiCache (Redis or Valkey) | Caching license tokens [Guessing] |
| Global entry point | **Route 53** (latency, geolocation and failover routing with health checks), **CloudFront**, and **Global Accelerator** (anycast static IPs and fast failover between regions) | |
| Keys | **KMS** (envelope encryption, keys per region, multi-Region keys) and **CloudHSM** (FIPS 140-3 Level 3, single tenant) for DRM-grade key custody | [Guessing they use HSMs] |
| Secrets | **Secrets Manager** (with rotation) and SSM Parameter Store | On your resume |
| Edge security | **WAF** (rate limits, managed rules, IP sets) and **Shield** (DDoS) | |
| Audit and detection | **CloudTrail** (who did what), **GuardDuty** (threat detection), **Config** (compliance rules) and Security Hub | |

**RDS Multi-AZ vs read replica (a classic question):**

- **Multi-AZ** keeps a **synchronous** standby copy in another AZ, for **availability**. If the primary fails, it fails over automatically in about 1 to 2 minutes, and the DNS endpoint switches to the standby. In the classic setup you cannot read from the standby.
- **A read replica** is an **asynchronous** copy for **scaling reads**. It can also be used for cross-region DR, where you promote it by hand.
- Koko had a read replica for each service.

---

## 6. High availability and DR (multi-region thinking)

| DR strategy | RTO / RPO | Cost | What runs in the DR region |
|---|---|---|---|
| Backup & restore | Hours / hours | $ | Only backups (snapshots copied to the other region, AWS Backup) |
| Pilot light | Tens of minutes | $$ | Data is replicated (a DB replica), but compute is off |
| Warm standby | Minutes | $$$ | A full stack runs, but scaled down |
| **Multi-site active-active** | About 0 / seconds | $$$$ | The full stack runs in both regions, and Route 53 latency routing splits the traffic |

- **RPO** (Recovery Point Objective) is how much data you can afford to lose, measured as the time since the last good copy.
- **RTO** (Recovery Time Objective) is how long it takes until you are running again.

A license service at 99.95% may be down for only about 22 minutes a month, or 4.4 hours a year. [Certain math: 0.05% × 30 days × 24 h × 60 = 21.6 min] It needs at least multi-AZ, and realistically multi-region with automatic failover.

**Your related experience:** your resume says you "automated **RDS backup** processes using **Jenkins** pipelines to enhance disaster recovery readiness" at Koko. Be ready for "What did the pipeline do?" **What to say:** "A scheduled job that took and verified RDS snapshots and copied them [say only what you did]. The important part is testing restores, not only taking backups."

---

## 7. Cost (you have strong numbers here; use them)

**What to say:**

> "At One2N I cut EKS cost by about **30%**: moved EBS volumes from gp2 to **gp3** (about 20% cheaper per GB with baseline 3,000 IOPS / 125 MB/s included), moved node groups to **Graviton** (ARM, better price-performance; needed multi-arch images), and **co-located telemetry pods in one AZ** because cross-AZ data transfer is charged per GB in each direction and our metrics/logs traffic was crossing AZs constantly. I also built **QuickSight dashboards on the Cost and Usage Report** in S3 so product managers could see cost per service."

**Other ways to save money:**

- Savings Plans or Reserved Instances for steady load.
- **Spot** instances for workers that can survive interruption. Sealing workers are a good fit if their jobs retry. [Likely]
- Right-sizing based on real usage. KubeCost is on your resume.
- S3 lifecycle policies.
- VPC endpoints to cut NAT data processing charges.
- Turning dev environments off at night.

**A multi-architecture image for Graviton** (a likely follow-up):

```bash
docker buildx build --platform linux/amd64,linux/arm64 -t $ECR/app:$TAG --push .
```

- `buildx` uses BuildKit.
- `--platform` with two values builds the image for both architectures and pushes a **manifest list**, so each node pulls the version that matches its CPU.
- Without it, an amd64-only image on a Graviton node fails with `exec format error`.

---

## 8. GCP and Azure: the concept map for the gap

**What to say:** "I've worked on AWS; here's how I'd translate." Never claim hands-on experience with GCP or Azure.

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

Terraform works with all three clouds (the `aws`, `google` and `azurerm` providers). That is your honest bridge. **What to say:** "My Terraform skills transfer; only the resource names change."

---

## 9. Likely questions with model answers

**Q1. Design a highly available web application on AWS.**
Describe it from the outside in:

1. Route 53 at the front, then CloudFront with WAF.
2. An ALB across 3 AZs, in the public subnets.
3. EKS or an Auto Scaling group in the private app subnets, spread across the AZs.
4. RDS Multi-AZ in the private data subnets, plus ElastiCache.
5. A NAT gateway in each AZ (or a Regional NAT Gateway), and S3 through a gateway endpoint.
6. Secrets Manager, monitoring with CloudWatch or Prometheus, and backups copied to another region.

Then add: "For multi-region, I would duplicate the stack, use Route 53 latency routing with health checks, and use Aurora Global Database for the data."

**Q2. A private instance can't reach the internet.**
Walk through the checklist in §2.

**Q3. The ALB returns 502, 503 or 504.**
Explain each code from §3, then explain how to tell which side made the error.

**Q4. How do you give a pod access to S3 without access keys?**
Use IRSA or Pod Identity. Link the pod's ServiceAccount to an IAM role that has a least-privilege policy. The AWS SDK picks up the temporary credentials automatically.

**Q5. Someone deleted a production resource. How do you find out who?**
Look in CloudTrail. The event history in the console covers 90 days; for longer, use a trail stored in S3, or CloudTrail Lake. Filter by the event name (for example `DeleteDBInstance`) and the resource. Then prevent it next time with SCPs, deletion protection, least-privilege IAM and Terraform `prevent_destroy`.

**Q6. How do you secure an S3 bucket that holds customer uploads?**
Turn on Block Public Access. Add a bucket policy that denies requests without TLS. Encrypt with SSE-KMS. Allow access only through pre-signed URLs that expire quickly. Add a lifecycle rule to delete uploads after they are processed. Turn on access logging, and use Macie if the data may be sensitive.

**Q7. What is the difference between Multi-AZ and read replicas?**
See §5.

**Q8. How would you reduce our AWS bill?**
Measure first, with the CUR and Cost Explorer grouped by tag and service. Then apply the levers from your 30% story, then buy commitments (Savings Plans). Tag everything with team, service and environment, so every cost belongs to someone.

**Q9. What is a VPC endpoint, and why use it?**
It gives private access to AWS services without going through the internet or a NAT gateway. There are two kinds:

- A **gateway endpoint** (for S3 and DynamoDB) is free and works through a route table entry.
- An **interface endpoint** (PrivateLink) creates a network interface in your subnet and costs an hourly fee plus a fee per GB.

The reasons to use one are security (the traffic stays on the AWS network, and a bucket policy can require `aws:SourceVpce`) and cost (you avoid NAT data processing charges).

**Q10. What does 99.95% availability mean for the design?**
It allows about 22 minutes of downtime a month. So there can be no dependency on a single AZ. You need health checks with automatic failover, and every deploy must have zero downtime. The license path probably needs multi-region. Measure it as an SLO from the user's side, with synthetic checks like your Blackbox probes.
