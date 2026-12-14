# 14 · What DoveRunner asked before (from your notes): the priority chapter

![Koko Networks: the architecture you draw and explain when they say "draw your last company's setup"](diagrams/dv-13-koko-architecture.drawio.svg)

**Source:** your handwritten notes from people who interviewed there (shared 14 Dec). They list:

1. **Past experience, in first person ("I")**
2. **Architecture diagram of your past company**
3. **Fundamentals:** CI/CD, Terraform, **SNS, SQS, Lambda**
4. **Scenario-based questions**
5. **GuardDuty**
6. **Resume-based questions**
7. **Coding:** the note shows "C" crossed out and **Python** below it. Treat Python as the coding language. If they let you choose, choose Python.

CI/CD ([02](02-cicd-pipelines.md)), Terraform ([06](06-terraform.md)) and scenarios ([12](12-scenarios-and-behavioural.md)) are already covered. This chapter adds what was missing: **the architecture walkthrough, SNS/SQS/Lambda, GuardDuty, Python problems and resume questions**. Read it first, every day until Thursday.

---

## 1. "Past experience in first person" means: say "I", then what you did

They want to hear **your** part. Teams do things; interviewers hire individuals.

| Weak (what you did at NiCE/Kentik) | Strong (what they want) |
|---|---|
| "We had Jenkins and then we moved to Argo CD." | "**I** moved our deployments from Jenkins to Argo CD. **I** set up the GitOps repo and changed the Jenkins pipeline to only build and bump the tag. Deploy time went from 10 minutes to 2." |
| "There was monitoring with Prometheus." | "**I** designed the federated Prometheus setup across our three EKS clusters and **I** built the Grafana dashboards." |
| "The team migrated to EKS." | "**I** migrated our services from Docker Swarm to EKS, provisioning the clusters with Terraform." |

Rule you already use: **"I" for what you built, "we" for team diagnosis.** Every resume bullet that says "Migrated", "Designed", "Built", "Integrated" is an "I" sentence. Don't downgrade it to "we" out of modesty.

---

## 2. Architecture diagram of your past company (Koko): draw it, then talk for 2 minutes

**Practise on paper or a whiteboard three times before Thursday.** Start drawing from the user and move inward. Say each box as you draw it. The diagram above is the target.

**What's on it, from your resume and what you told me on 27 Nov:**

| Layer | Fact | Source |
|---|---|---|
| Clusters | **3 EKS clusters, one per environment (dev, stage, prod)**; resume also names the environments Dev, UAT, Prod-Int, Production during the migration | your 27 Nov facts + resume |
| Services | **6-7 microservices per cluster, ~100 pods total**, **HPA** on each service | 27 Nov |
| Data | **Separate RDS per service, each with a read replica** | 27 Nov |
| IaC | EKS clusters provisioned with **Terraform** | resume |
| CI | Bitbucket merge → **Jenkins**: image build, lint and tests, **SonarCloud** quality gate | 27 Nov + resume |
| CD | **Argo CD** (GitOps): Jenkins pushes the image and bumps the tag; deploy **10 → 2 min** | resume |
| Secrets / access | **AWS Secrets Manager** integrated with Kubernetes; **IAM + IAM Identity Center** for role-based access; port hardening | resume |
| Monitoring | **Federated Prometheus** across clusters, **Grafana**, **Blackbox Exporter** probing **M-Pesa** and **Africa's Talking** | resume |
| Ops | EKS upgrades, SSL renewals, RDS backup automation with Jenkins, incident response / RCA, 99.9% uptime | resume |
| History | Migrated from **Docker Swarm**; images 30-40% smaller | resume |

**Entry is confirmed (you, 14 Dec): an ALB created from Kubernetes Ingress, one hostname per service, plus path-based rules.** **Dashed boxes = standard EKS pieces I filled in** (NAT gateway, ECR); also check whether DNS was Route 53. Before Thursday, check each one against what Koko actually used. If you don't remember, say "I believe it was…" or leave it out. **Don't draw what you can't defend.**

### The 2-minute walkthrough (say it while drawing)

> "Koko is a clean-cooking-fuel company in Kenya; customers pay through mobile money, so payments were the critical path.
>
> We ran on AWS with **three EKS clusters, one each for dev, stage and prod**, which **I** provisioned with **Terraform**. Each cluster ran six or seven microservices, about a hundred pods in total, each with an **HPA**. Every service had its **own RDS database with a read replica**, so one service's load couldn't hurt another's.
>
> Traffic came in through **one Application Load Balancer per cluster**, which Kubernetes created from our **Ingress** objects. Each service had its **own hostname**, like a.<domain> and b.<domain>, so the ALB routed by **host**, and inside a service we also routed by **path**. The ALB sent requests to the pods in private subnets. Secrets came from **AWS Secrets Manager** into the pods, never from Git, and people got access through **IAM Identity Center** roles.
>
> For delivery, a merge in Bitbucket triggered **Jenkins**: build the image, lint and test, **SonarCloud** quality gate, push the image. **I** moved the deploy part to **Argo CD**: Jenkins just bumps the image tag in the GitOps repo and Argo CD syncs it, which took deploys from **10 minutes to 2**.
>
> For observability, **I** designed **federated Prometheus**: a Prometheus in each cluster and a central one pulling the key series, with **Grafana** on top. **I** also added **Blackbox Exporter** probes on **M-Pesa and Africa's Talking**, the payment and SMS providers we depended on, so we knew within minutes when the problem was theirs and not ours.
>
> All of this replaced an older **Docker Swarm** setup that **I** migrated, which also cut infra cost by 20 to 30%."

### How traffic got in at Koko: ALB Ingress with host and path routing

**What you told me (14 Dec):** one ALB per cluster, routing through Kubernetes Ingress. Each service has its own DNS name (a.<domain>, b.<domain>), and there's path-based routing too. **Confirm one more thing:** was the controller the **AWS Load Balancer Controller**? It's the standard way an Ingress becomes an ALB on EKS. Was DNS in Route 53?

**The request path, step by step:**

1. The user calls `https://b.<domain>/orders/42`.
2. **DNS:** `b.<domain>` points at the ALB's DNS name. In Route 53 that's an **alias record**; with any other DNS provider it's a CNAME. ExternalDNS can create these records from the Ingress automatically.
3. **TLS:** the ALB's HTTPS:443 listener ends TLS with an **ACM certificate**. One wildcard `*.<domain>` covers every service. HTTP:80 just redirects to 443.
4. **Listener rules:** the ALB checks each rule's conditions. **Host header** = which service (`b.<domain>`). **Path** = which part of it (`/orders`, `/payments`). A match forwards the request to that rule's **target group**.
5. **Target group:** with `target-type: ip` it holds the **pod IPs** directly, which works because the VPC CNI gives pods real VPC IPs. With `instance` it holds the nodes, and traffic goes through a NodePort and kube-proxy (an extra hop).
6. **Health:** the ALB health-checks each target. Pods that are failing their readiness probe drop out of the Service endpoints, so the controller removes them from the target group.
7. If nothing matches, the **default action** answers (usually a fixed 404).

**Who builds the ALB:** the **AWS Load Balancer Controller** runs in the cluster and watches Ingress objects with `ingressClassName: alb`. It creates the ALB, its listeners, rules and target groups, and keeps the target groups in step with the pods. You never click the ALB together in the console.

**One ALB for many services:** by default every Ingress gets its **own ALB**. That costs more and gives you more DNS names to manage. The annotation `alb.ingress.kubernetes.io/group.name` puts several Ingresses into one **IngressGroup**, which shares **one ALB**. Each service keeps its own Ingress file and its own host rule. **Koko had one ALB per cluster (you, 14 Dec)**: all 6-7 services in a cluster shared it. That only happens in one of two ways: every service's Ingress carried the same `group.name`, or one Ingress listed all the hosts. Find out which, because it's the natural next question.

**Example (one service, host + path rules):**

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: orders
  namespace: prod
  annotations:
    alb.ingress.kubernetes.io/scheme: internet-facing        # internal = private ALB
    alb.ingress.kubernetes.io/target-type: ip                # targets are pod IPs
    alb.ingress.kubernetes.io/group.name: prod-public        # share one ALB with other services
    alb.ingress.kubernetes.io/listen-ports: '[{"HTTP":80},{"HTTPS":443}]'
    alb.ingress.kubernetes.io/ssl-redirect: "443"            # 80 -> 443
    alb.ingress.kubernetes.io/certificate-arn: arn:aws:acm:...:certificate/...   # *.<domain>
    alb.ingress.kubernetes.io/healthcheck-path: /health
spec:
  ingressClassName: alb
  rules:
    - host: b.<domain>                  # host-based: this service's own hostname
      http:
        paths:
          - path: /orders               # path-based inside the host
            pathType: Prefix
            backend:
              service: {name: orders-api, port: {number: 80}}
          - path: /payments
            pathType: Prefix
            backend:
              service: {name: payments-api, port: {number: 80}}
```

What each piece does, and what breaks without it:

| Piece | Does | Without it |
|---|---|---|
| `ingressClassName: alb` | Tells the AWS Load Balancer Controller to own this Ingress | No controller picks it up: no ALB, no address on the Ingress |
| `scheme` | internet-facing (public subnets) or internal | The default is internal, so a public site is unreachable from the internet |
| `target-type: ip` | Sends traffic straight to pod IPs | The default `instance` needs a NodePort Service and adds a hop through kube-proxy |
| `group.name` | Shares one ALB across Ingresses | One ALB per Ingress: more cost, more DNS names |
| `certificate-arn` + `ssl-redirect` | HTTPS with ACM, HTTP redirected | Only plain HTTP, or HTTPS with no certificate |
| `healthcheck-path` | ALB checks `/health` | Checks `/`, which may return 404, so targets are marked unhealthy (if all are unhealthy the ALB fails open and sends traffic anyway) |
| `host` | Picks the service by hostname | The rule matches any host |
| `path` + `pathType: Prefix` | Picks the backend by URL path | Everything goes to one backend |

**Host-based or path-based: when to use which.** Host-based gives each service its own hostname, its own cookies/CORS scope, and is easy to move later. Path-based keeps one hostname, which suits one public API made of several services (`/orders`, `/payments`). Koko used both: host per service, path inside it.

**Follow-ups they'll ask on this:**

| Question | Answer |
|---|---|
| ALB or NLB, why ALB? | Layer 7: host/path rules, HTTPS ending with ACM, HTTP health checks, WAF support. An NLB is layer 4 (TCP/UDP), for very high throughput, static IPs or non-HTTP traffic. |
| One ALB for the whole cluster: why, and any downside? | Why: one load balancer to pay for and watch per environment, one wildcard certificate, one place for access logs and WAF. Downsides: it's a shared blast radius (a bad rule or a misconfigured Ingress in the group affects every service), and quotas apply per ALB (100 rules by default, adjustable), so a big cluster may need to split into two groups. |
| How did a new service get exposed? | Add an Ingress (in the Helm chart) with its host and paths. The controller adds the rule and target group to the shared ALB, and the DNS record points the new hostname at it. Argo CD applied it like everything else. |
| Users get 503 on b.<domain>. Where do you look? | The target group of that rule has **no registered targets**. With `target-type: ip`, pods that aren't Ready get deregistered, so a service with no Ready pods gives 503. Check pods Ready (`kubectl get pods`, `describe` for readiness failures), Service selector vs pod labels (`kubectl get endpoints`), and the health-check path. 502 = the target sent a bad response or reset the connection. 504 = the target didn't answer in time. |
| How do you avoid errors during deploys? | Readiness probes, a `preStop` sleep so the ALB deregisters the pod before it stops, deregistration delay a bit shorter than the shutdown grace period, and PDBs. |
| Security? | ALB in public subnets, pods in private. The ALB's security group allows 443 from the internet, and the pod/node SG allows traffic only from the ALB SG. TLS 1.2+ policy; WAF on the ALB if there's abuse. |

### Follow-ups they will ask on the diagram (with answers)

| Question | Answer |
|---|---|
| Why a separate cluster per environment? | Isolation: a dev mistake or a noisy test can't touch prod; different access rights per cluster; prod upgrades tested on dev first. The cost is more control planes to pay for and upgrade. |
| Why a database per service? | Microservice ownership: each service owns its schema, failures and load stay contained, migrations don't collide. The cost is more instances; cross-service data goes through APIs, not joins. |
| What did the read replicas do? | Took read-heavy queries (reports, dashboards) off the primary. Asynchronous, so a tiny lag; writes always go to the primary. They are not the HA mechanism: that's Multi-AZ. |
| How did pods get DB passwords? | From Secrets Manager via the Kubernetes integration, scoped per service by IAM. |
| What happens when a node dies? | Pods on it are rescheduled by their ReplicaSets onto other nodes; HPA and multiple replicas keep the service up; the node group/ASG replaces the instance. |
| How did you upgrade EKS? | Dev → stage → prod; control plane first, then add-ons (VPC CNI, CoreDNS, kube-proxy), then nodes with rolling replacement respecting PDBs; checked deprecated APIs first ([04 §12](04-kubernetes.md#12-eks-upgrades-on-your-resume-directed-eks-upgrades)). |
| Single point of failure? | Be honest: name one (e.g. a single NAT gateway, if that was the case, or a third-party payment provider) and what you'd do (NAT per AZ; Blackbox alerting + retries/queueing for the provider). Interviewers like this answer. |
| What would you change now? | Canary deploys with Argo Rollouts; image scanning in Jenkins; Karpenter for node scaling; remote_write to a long-term metrics store. |

### 2b. Your current project: One2N / Mixxi (the stronger diagram for DoveRunner)

![Mixxi on AWS: CloudFront and ALB in front of EKS Auto Mode, Kafka (MSK) between the API and the GenAI video pipeline, GitHub Actions to Argo CD, Terragrunt for the estate](diagrams/dv-15-mixxi-architecture.drawio.svg)

**Why this one matters more than you think:** Mixxi uses **GitHub Actions with OIDC, Trivy and gitleaks in CI, Kafka, Lambda, Secrets Manager with External Secrets, Pod Identity, and per-account environments**. Those are the exact things the DoveRunner JD and their past questions point at. Koko is your older, simpler story. Mixxi is current and closer to what they run.

**The uncomfortable part:** the project *had* GitHub Actions and Trivy. That doesn't mean *you* built them. Before Thursday, write down which of these you touched yourself (built, changed, debugged, or only saw). Say "I" only for that list. If you only saw it, say "the project used GitHub Actions with OIDC; I worked with the deploy side through Argo CD". Your resume still says you haven't used Trivy, so don't flip that in the interview unless you actually ran it there.

**Facts (from the project's own diagrams and repos on your laptop, read 14 Dec):**

| Layer | What Mixxi runs |
|---|---|
| Product | A GenAI music/video platform: a mobile app and creator tools, plus a live competition show with voting and leaderboards |
| Environments | dev, staging and qa (qa is a namespace on the staging cluster) in a non-prod account in us-west-1; **production in its own account in ap-south-1 (Mumbai)**. One VPC and one **EKS Auto Mode** cluster per environment |
| Network (prod) | 3 AZs; public, private and **separate pod subnets on a secondary CIDR** (VPC CNI custom networking); a NAT gateway per AZ in prod, one shared NAT in dev and staging; S3 gateway endpoint and ECR interface endpoints so image pulls and S3 traffic skip NAT |
| Edge | Route 53 + ACM; **CloudFront** serves the web apps from S3 and media via **signed URLs**; one public **ALB** (AWS Load Balancer Controller) with host-based routing; **Cognito** user pools for app users and staff; API Gateway with a VPC link to an internal NLB for one tracker API |
| Services | ~15 workloads in prod: the core platform API (Python, HPA 3-15) with background workers, the live-show API with WebSockets, and the GenAI video pipeline (Celery workers on Redis, HPA 4-20) that calls hosted AI model APIs |
| Event bus | **Amazon MSK (Kafka) with IAM auth**; Avro schemas in the Glue Schema Registry; the API publishes through an **outbox** so a request is never lost between the database write and Kafka |
| Data | RDS MariaDB **Multi-AZ** (daily backups, 7-day point-in-time restore, deletion protection), OpenSearch across 3 AZs, Neptune, S3 with versioning |
| Secrets / access | **Secrets Manager → External Secrets Operator** → Kubernetes Secrets; DB credentials **rotated by a Lambda**; **EKS Pod Identity** for AWS access; EKS API endpoint private, people come in through **SSO roles** |
| IaC | **Terragrunt + OpenTofu**: modules in a catalog, one stack per env/region, S3 remote state with `use_lockfile` |
| CI/CD | **GitHub Actions** builds, assumes an AWS role over **OIDC** (no keys), pushes to **ECR**, commits the new **image digest** to the GitOps repo; **Argo CD ApplicationSet** renders every service through one shared **Helm chart** (`mixxi-service`: Deployment, Service, HPA, ExternalSecret, Ingress) with a values file per service and env |
| Observability | Grafana Cloud through **Alloy** (OTLP metrics, logs, profiles); dashboards and alerts as code with grafana-operator |
| Cost | OptScale in dev for cost reporting; your EKS cost −30% story |

**2-minute walkthrough (say it while drawing):**

> "Mixxi is a GenAI music and video platform: users create videos in a mobile app, and there's a live competition show on top.
>
> We run one EKS Auto Mode cluster per environment. Dev and staging are in a non-prod account in us-west-1, and production has its own account in Mumbai, across three AZs with a NAT gateway in each. Pods get IPs from separate pod subnets on a secondary CIDR, which **I** implemented to stop IP exhaustion.
>
> Users come in through Route 53. Web apps and media come from CloudFront, media through signed URLs. API calls hit one public ALB that routes by host name to two APIs. Cognito handles sign-in.
>
> The interesting part is video generation. It's slow and expensive, so it's asynchronous. The API writes the request and publishes it to Kafka on MSK through an outbox. The pipeline picks it up, queues it on Celery workers that call the AI model providers, and sends status back over Kafka. The API never waits on a render.
>
> Data is RDS MariaDB Multi-AZ, OpenSearch and S3. Secrets live in Secrets Manager and External Secrets syncs them into the cluster. A Lambda rotates the database password, and pods use Pod Identity, not keys.
>
> For delivery, GitHub Actions builds the image, assumes an AWS role over OIDC, pushes to ECR and commits the digest to the GitOps repo. Argo CD rolls it out through one shared Helm chart. All the AWS infrastructure is Terragrunt and OpenTofu. Monitoring goes to Grafana through Alloy."

**Follow-ups on this diagram:**

| Question | Answer |
|---|---|
| Why Kafka and not SQS? | Several consumers read the same events (status, notifications, show events), and ordering per key matters. SQS gives one consumer per message; for plain work queues it would be simpler. (Ties straight into chapter 3.) |
| What's the outbox pattern? | Write the event into a table in the same DB transaction as the business change. A dispatcher then publishes it to Kafka. Without it, a crash between "saved" and "published" loses the request. |
| Why commit the image digest, not a tag? | A digest is immutable. A tag like `latest` can be moved, so what runs could differ from what was tested. |
| Why OIDC in GitHub Actions? | No long-lived AWS keys in GitHub. The workflow gets a short-lived token, and the role's trust policy limits which repo and branch can assume it. |
| Why separate pod subnets? | With the VPC CNI every pod takes a VPC IP. A secondary CIDR gives pods their own large range and keeps node subnets small. Then tell the NodeClass `default` story. |
| Why a separate prod account? | Blast radius and access: a mistake in non-prod can't touch prod, and IAM/billing stay separate. |
| Single point of failure? | Answer generally: "a single-pod Redis used as the Celery broker; I'd move it to ElastiCache with Multi-AZ." Don't list a client's security gaps in an interview. |
| What would you improve? | WAF in front of the ALB and CloudFront, network policies in every environment, cross-Region backup copies. |

**Check before Thursday:** you told me on 27 Nov "2 EKS clusters". The project diagrams show three VPCs: dev, staging (qa runs inside it) and prod. If dev and staging each have their own cluster, the real count is **three**, not two. Settle the number before Thursday and use it every time, because they'll compare it with your resume.

---

## 3. SNS, SQS and Lambda: fundamentals they asked

![SNS fan-out to SQS queues, Lambda consuming with a DLQ, and GuardDuty findings routed through EventBridge](diagrams/dv-14-sns-sqs-lambda-guardduty.drawio.svg)

All facts below match your SAA sheets ([12 Integration & Messaging](../../aws/12-integration-messaging.md), [14 Serverless](../../aws/14-serverless.md)), which were checked against the AWS docs.

### 3.1 SQS (queue: one message, one consumer)

| Fact | Value |
|---|---|
| Model | **Pull**: consumers poll; a message is processed by **one** consumer, then **deleted** by it |
| Standard queue | Nearly unlimited throughput, **at-least-once** delivery (duplicates possible), **best-effort ordering** |
| FIFO queue | Strict order **within a message group**, exactly-once processing (5-minute deduplication window), name ends in `.fifo`; **300 msg/s** per API action, **3,000 with batching**; high-throughput mode is much higher |
| Message size | **1 MiB max** now (old limit was 256 KB); bigger → Extended Client Library stores the body in S3 |
| Retention | **4 days default, 1 minute to 14 days** |
| Visibility timeout | **30 s default (0 s to 12 h)**: after a consumer receives a message, it's hidden for that long. Not deleted in time → it reappears → **processed twice**. Set it longer than the processing time; extend with `ChangeMessageVisibility` |
| Long polling | `WaitTimeSeconds` **1-20 s**: wait for messages instead of returning empty → fewer API calls, lower cost and latency |
| Dead-letter queue | After **`maxReceiveCount`** failed receives, the message moves to the DLQ, so a "poison" message stops blocking; same account, Region and type; alarm on DLQ depth; **redrive** back after fixing |
| Delay queue | Delay delivery 0-15 min |
| Scaling consumers | Scale workers on **queue depth** (`ApproximateNumberOfMessagesVisible`) or age of oldest message: ASG target tracking on backlog per instance, or **KEDA** on Kubernetes |
| Security | HTTPS in flight, SSE (SQS-managed or KMS) at rest, IAM + queue access policy (e.g. allow an SNS topic or S3 to send) |

**Why use a queue at all?** Decoupling: the producer doesn't wait for or depend on the consumer. A spike (1,000 sealing jobs instead of 10) waits in the queue instead of overloading the workers; if workers are down, nothing is lost; each side scales on its own.

### 3.2 SNS (topic: one message, many subscribers)

| Fact | Value |
|---|---|
| Model | **Push / pub-sub**: publish once to a topic, **every subscriber** gets a copy |
| Subscribers | SQS, Lambda, HTTP(S) endpoints, email, SMS, mobile push, Data Firehose |
| Scale | Up to 12,500,000 subscriptions per standard topic; 100,000 standard topics per account |
| **Message filtering** | A **filter policy on a subscription** (JSON on message attributes or body) so a subscriber only receives what it wants. Filtering is an **SNS** feature, not SQS |
| FIFO topics | Ordering + deduplication; can deliver to SQS FIFO queues |
| No persistence | SNS doesn't store messages for later; if a subscriber is down, delivery is retried, then lost unless a DLQ is set on the subscription. That's why **SNS + SQS** fan-out is common |

### 3.3 Fan-out: SNS + SQS (the classic question)

"Order placed" must reach billing, shipping and analytics independently → **publish once to SNS, subscribe three SQS queues**. Each queue buffers for its own consumer; adding a fourth consumer = add a queue, no producer change; one slow consumer doesn't affect the others. Needed: each queue's **access policy** must allow the topic to send. Also how you send **one S3 event to many consumers** (S3 allows one destination per event type/prefix combination; SNS fans it out).

| | SQS | SNS | EventBridge |
|---|---|---|---|
| Pattern | Queue, pull | Pub/sub, push | Event bus with rules |
| Consumers per message | One | All subscribers | All matching rules' targets |
| Stores messages | Yes, up to 14 days | No | No (archive/replay optional) |
| Routing | None | Filter policies | Rich content-based rules, schedules, SaaS sources |
| Typical use | Work queue, buffer | Notifications, fan-out | AWS service events (GuardDuty findings!), app events |

### 3.4 Lambda

| Fact | Value |
|---|---|
| What | Run a function on an event, no servers; pay per request + GB-second (1 ms billing) |
| Memory | **128 MB to 10,240 MB**; CPU scales with memory |
| Timeout | **15 minutes is the classic answer**; the docs now allow **30 minutes**. Say "15 classically, AWS raised it to 30". Longer jobs → ECS/Fargate, Batch, Step Functions |
| /tmp | 512 MB to 10 GB |
| Concurrency | **1,000 per Region by default** (shared by all functions; raisable). **Reserved concurrency** = cap and guarantee for one function. **Provisioned concurrency** = pre-warmed instances, no cold start |
| Cold start | New execution environment: download code, start runtime, run init code. Fixes: provisioned concurrency, smaller packages, init outside the handler, SnapStart (Java free) |
| Invocation types | **Synchronous** (API Gateway, ALB, SDK): caller waits; throttled → 429. **Asynchronous** (S3, SNS, EventBridge): Lambda queues it, **retries function errors 2 times**, keeps trying throttles up to 6 h, then **DLQ or on-failure destination**. **Event source mapping / polling** (SQS, Kinesis, DynamoDB Streams): Lambda polls the source and calls the function with a **batch** |
| SQS → Lambda | Lambda deletes the batch only if the function succeeds. One bad message would make the whole batch retry → turn on **ReportBatchItemFailures** and return only the failed message IDs (see code below). Visibility timeout on the queue should be ≥ 6× the function timeout (AWS guidance) [Likely] |
| In a VPC | Needed to reach RDS/private resources; uses ENIs in your subnets; internet via NAT. Many concurrent Lambdas → many DB connections → **RDS Proxy** |
| IAM | **Execution role** = what the function may call; **resource policy** = who may invoke it |

### 3.5 Code: SQS-triggered Lambda with partial batch failures (tested)

[labs/python/sqs_lambda_handler.py](labs/python/sqs_lambda_handler.py), test passes (`pytest -q`):

```python
def handler(event, context):
    failures = []
    for record in event["Records"]:                    # one record per SQS message
        try:
            job = json.loads(record["body"])
            log.info(process(job))
        except Exception as err:                       # one bad message must not fail the whole batch
            log.error("message %s failed: %s", record["messageId"], err)
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}             # empty list = every message succeeded
```

| Line | Meaning | Without it |
|---|---|---|
| `event["Records"]` | Lambda passes up to `BatchSize` SQS messages in one call | |
| `json.loads(record["body"])` | The message body is a string; parse it | |
| `try / except` per record | Isolates failures | One exception fails the whole batch: **all** messages return to the queue and are reprocessed (duplicates), and a poison message blocks the batch until the DLQ |
| `batchItemFailures` | Tells Lambda which message IDs failed; the rest are deleted | With ReportBatchItemFailures off, this return value is ignored |
| `log.error(...)` | Goes to CloudWatch Logs | Silent failures |

Test result: messages m2 (missing field) and m3 (not JSON) are reported; m1 succeeds.

### 3.6 Likely SNS/SQS/Lambda questions

- **SQS vs SNS?** Queue (pull, one consumer, stored) vs topic (push, all subscribers, not stored). Combine for fan-out.
- **How do you avoid processing a message twice?** Visibility timeout longer than processing time; delete after success; **make consumers idempotent** (standard queues are at-least-once anyway); FIFO for exactly-once processing within the dedup window.
- **Messages are piling up in the queue.** Consumers too slow or failing: check consumer errors/logs, DLQ, scale consumers on queue depth, batch size, downstream bottleneck (DB).
- **Lambda is throttled.** Account concurrency used up by another function → reserved concurrency for the critical one, raise the limit, SQS in front to buffer.
- **Lambda timing out talking to RDS.** In the VPC? SG allows it? Too many connections → RDS Proxy; timeout too short.
- **When not Lambda?** Long-running (> 15/30 min), heavy CPU/GPU, steady high traffic (containers cheaper), needs local state.

---

## 4. GuardDuty (they asked it specifically)

| Topic | Answer |
|---|---|
| What | **Managed threat detection.** Watches your accounts for malicious or unusual activity using **machine learning, anomaly detection and threat-intelligence feeds** (known bad IPs/domains). Produces **findings** with a severity |
| Setup | **One click per Region**, 30-day free trial, **no agents and no logs to enable yourself**: it reads its own copy of the sources |
| Foundational sources | **CloudTrail management events** (unusual API calls, e.g. disabling logging, calls from a Tor exit node), **VPC Flow Logs** (unusual internal traffic, talking to known-bad IPs, port scans), **DNS logs** (e.g. data exfiltration encoded in DNS queries, mining-pool domains) |
| Protection plans (optional) | **S3 Protection** (S3 data events), **EKS Protection** (EKS audit logs), **Runtime Monitoring** (agent on EC2/EKS/ECS: process, file, network events), **Malware Protection** for EC2 / S3 / AWS Backup, **RDS Protection** (login anomalies), **Lambda Protection** (network activity), AI Protection |
| Example findings | `CryptoCurrency:EC2/BitcoinTool.B` (instance talks to mining pools), `UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration` (instance-role credentials used from outside AWS), `Recon:EC2/PortProbeUnprotectedPort`, `Trojan:EC2/DNSDataExfiltration` [Likely: names from the GuardDuty finding-type list; know the first one for sure] |
| Extended Threat Detection | Correlates several findings into one **attack sequence**; on by default at no extra cost |
| Multi-account | Delegated administrator account in AWS Organizations sees all member accounts' findings; auto-enable for new accounts |
| What it does **not** do | It **detects, it doesn't block**. Remediation is yours: **EventBridge rule on findings → SNS (alert on-call) / Lambda (auto-remediate)**. Also send findings to **Security Hub** |
| vs Inspector vs Macie | **GuardDuty** = threats/behaviour from logs. **Inspector** = vulnerabilities (CVEs) in EC2, ECR images, Lambda. **Macie** = sensitive data (PII) in S3 |

### Scenario: "GuardDuty reports crypto mining on an EC2 instance (or an EKS node). What do you do?"

1. **Contain, don't destroy:** swap the instance's security group to an **isolation SG** (no inbound/outbound), or cordon/drain and isolate the node; for EKS, also look at which pod caused it.
2. **Preserve evidence:** **snapshot the EBS volume**, capture memory if you can, keep the instance (don't terminate yet).
3. **Rotate credentials** the instance/role could reach (`UnauthorizedAccess…CredentialExfiltration` = the role's temporary keys were stolen: revoke sessions on the role).
4. **Find the entry point:** CloudTrail (who launched it, what API calls the role made), Inspector (unpatched CVE?), open security group (SSH to 0.0.0.0/0?), a compromised container image.
5. **Recover:** rebuild from a clean AMI/image, patch, close the hole.
6. **Automate next time:** EventBridge rule on that finding type → Lambda that applies the isolation SG and snapshots the volume, → SNS to page the on-call.

EventBridge rule pattern for high-severity findings:
```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": { "severity": [{ "numeric": [">=", 7] }] }
}
```
- `source` / `detail-type`: match GuardDuty findings only.
- `"numeric": [">=", 7]`: GuardDuty severity is a number; 7.0-8.9 is High (9.0+ Critical in newer versions) [Likely]. Without the filter, every low-severity finding would page someone.

**How to talk about it honestly:** GuardDuty isn't on your resume. Say: "I haven't run GuardDuty in production; I know how it works and how I'd wire it: enable it org-wide with a delegated admin account, route high-severity findings through EventBridge to SNS and a remediation Lambda, and send everything to Security Hub."

---

## 5. Python coding (the language your note points to)

Your resume says Python (basic). The safe strategy: **say the approach first, write simple correct code, test it with one example out loud.** 12 classic problems are solved and tested in [labs/python/interview_problems.py](labs/python/interview_problems.py) (`pytest -q` → passed).

| Problem | Core idea | One line to remember |
|---|---|---|
| Reverse a string | slicing | `s[::-1]` |
| Palindrome (ignore case/punctuation) | clean then compare | `c = [x.lower() for x in s if x.isalnum()]; c == c[::-1]` |
| Reverse the words | split + join | `" ".join(s.split()[::-1])` |
| Character frequency | Counter | `Counter(s).most_common()` |
| Find duplicates | Counter, O(n) | items with count > 1 (not `list.count` in a loop: O(n²)) |
| Two sum | dict value → index | `if target - n in seen: return seen[target-n], i` |
| Anagrams | compare Counters | `Counter(a) == Counter(b)` |
| FizzBuzz | check 15 first | `i % 15 == 0` before `% 3` and `% 5` |
| Flatten a nested list | recursion | `if isinstance(x, list): flat.extend(flatten(x))` |
| Second largest | set + sort | `sorted(set(nums))[-2]` |
| Group log lines by status | defaultdict(list) | `groups[parts[8]].append(parts[6])` |
| Merge config dicts | unpacking | `{**defaults, **overrides}` |

**DevOps-flavoured ones** (already in [08](08-python-and-go.md)): parse a log and count status codes, boto3 with a paginator, retry with backoff, health check with timeout and exit code; plus the SQS Lambda handler above.

**How to behave in live coding:**
1. Repeat the problem and ask one clarifying question (input format? empty input?).
2. Say the approach and its complexity ("one pass with a dictionary, O(n)").
3. Write it. Name variables clearly.
4. Walk through one example by hand. Mention an edge case (empty list, duplicates).
5. If stuck: say what you're trying. Silence is the worst signal.

---

## 6. Resume-based questions: every bullet will be poked

For each bullet, the question they'll ask and where the answer is.

| Resume bullet | Likely question | Answer in |
|---|---|---|
| EKS Auto Mode with pod subnets on a secondary CIDR | Why a secondary CIDR? What is Auto Mode vs managed node groups? | §2 backup, [04 §7](04-kubernetes.md#7-scaling-nodes-cluster-autoscaler-vs-karpenter-vs-eks-auto-mode) |
| NodeClass conflict fix | What was the symptom, root cause, fix? | [02 §6](02-cicd-pipelines.md#6-argo-cd--gitops-in-depth) |
| Prometheus + Grafana stack (One2N) | What did you monitor, which alerts? | [09](09-observability.md) |
| QuickSight + CUR dashboards | How does CUR get to QuickSight? | "CUR delivered to S3 → (Athena/Glue) → QuickSight dataset → dashboards by service/tag" |
| EKS cost −30% (gp3, Graviton, AZ co-location) | Why is gp3 cheaper? What broke with Graviton? Why does AZ matter? | [05 §7](05-aws-cloud.md#7-cost-you-have-strong-numbers-here-use-them) |
| Swarm → EKS migration | Why migrate? How without downtime? | [03 §6](03-docker.md#6-docker-swarm--kubernetes-your-migration-be-ready-for-why), [04 Q11](04-kubernetes.md#13-likely-questions-with-model-answers) |
| Multi-environment deployments, 20-30% saving | How did you right-size? | Requests/limits from real usage (metrics), fewer over-provisioned nodes |
| EKS with Terraform | Show me the module structure; state; how upgrades go through Terraform | [06](06-terraform.md) |
| Images 30-40% smaller | How? | [03 §3](03-docker.md#3-how-you-cut-image-size-by-30-40-your-story-with-the-technique-list) |
| Jenkins → Argo CD, 10 → 2 min | Why faster? Rollback? Secrets? | [02 §3.3](02-cicd-pipelines.md#33-your-koko-story-told-properly-memorise-the-structure) |
| RDS backups via Jenkins | What exactly did the job do? How do you test restore? | [05 §6](05-aws-cloud.md#6-high-availability-and-dr-multi-region-thinking) |
| Federated Prometheus | How does federation work? Limits? | [09 §2](09-observability.md#2-prometheus-architecture) |
| Blackbox on M-Pesa / Africa's Talking | What did you probe, how did alerts work? | [09 §7](09-observability.md#7-blackbox-exporter-your-best-story-tell-it-with-detail) |
| MTTD reduced | What is MTTD, how did you measure it? | [09 §6](09-observability.md#6-sli-slo-error-budget-connect-to-their-9995-claim) |
| Secrets Manager + K8s, port hardening, IAM Identity Center | How do pods get secrets? What did hardening mean? | [10 §3](10-devsecops-and-security.md#3-secrets-management), [10 Q7](10-devsecops-and-security.md#8-likely-questions-with-model-answers) |
| SonarCloud | Where in the pipeline, what's a quality gate? | [02 §3.2](02-cicd-pipelines.md#32-a-jenkinsfile-you-can-write-from-memory) |
| EKS upgrades, SSL renewals | Upgrade steps? An SSL incident? | [04 §12](04-kubernetes.md#12-eks-upgrades-on-your-resume-directed-eks-upgrades), [12 B1](12-scenarios-and-behavioural.md#part-b-behavioural-questions-star-with-your-real-stories) |
| Incident response, RCA, 99.9% uptime | Tell me about an incident; what's in an RCA? | [12](12-scenarios-and-behavioural.md) |
| Terraform at Perfios (EC2, RDS, R53, ELB, ASG, VPC) | Write a VPC; count vs for_each; state locking | [06](06-terraform.md) |
| Ansible 2 h → 20 min | What did the playbook do? Idempotency? | "Playbook installed Java/Nginx, applied hardening, configured users; idempotent modules (apt, template, service) so re-runs are safe; ran against an inventory of new EC2s" (say only steps you did) |
| GitLab CI at Perfios | Stages? cache vs artifacts? | [02 §4](02-cicd-pipelines.md#4-gitlab-ci-you-used-it-at-perfios) |
| Nagios + Prometheus at Perfios | Why both? | Nagios for host/service checks (up/down), Prometheus for metrics and trends |
| Python (basic), MTA Python certificate | Live coding | §5 above |
| SAA (in preparation) | When is the exam? | Have one honest sentence ready |

**Rule:** if a bullet says a number, know how you measured it. If you can't explain a bullet for 2 minutes, practise it today.
