# 14 · What DoveRunner asked before: read this chapter first

![Koko Networks: the architecture you draw and explain when they say "draw your last company's setup"](diagrams/dv-13-koko-architecture.drawio.svg)

You shared handwritten notes from people who had this interview (14 Dec). The notes list these topics:

1. Past experience, told in the first person ("I").
2. An architecture diagram of your past company.
3. Fundamentals: CI/CD, Terraform, SNS, SQS and Lambda.
4. Scenario-based questions.
5. GuardDuty.
6. Questions about your resume.
7. Coding. The note shows "C" crossed out and "Python" written below it. So expect Python. If they let you choose a language, choose Python.

Chapters 02 (CI/CD), 06 (Terraform) and 12 (scenarios) already cover some of this. This chapter adds the rest: the architecture walkthroughs, SNS, SQS, Lambda, GuardDuty, Python problems and resume questions. Read it first every day until Thursday.

---

## 1. Talk about your past work in the first person

The interviewer wants to know what **you** did. A team does the work, but the company hires one person. So when you did something yourself, say "I".

| Weak answer (what happened at NiCE and Kentik) | Strong answer |
|---|---|
| "We had Jenkins and then we moved to Argo CD." | "I moved our deployments from Jenkins to Argo CD. I set up the GitOps repository and changed the Jenkins pipeline so it only builds the image and updates the tag. Deploy time went from 10 minutes to 2." |
| "There was monitoring with Prometheus." | "I designed the federated Prometheus setup across our three EKS clusters, and I built the Grafana dashboards." |
| "The team migrated to EKS." | "I migrated our services from Docker Swarm to EKS, and I created the clusters with Terraform." |

Use the rule you already follow. Say "I" for things you built. Say "we" when the team found a problem together.

Your resume uses words like "Migrated", "Designed", "Built" and "Integrated". Each of those is an "I" sentence. Don't change it to "we" just to sound modest.

---

## 2. Your past company's architecture (Koko): draw it and explain it in 2 minutes

Practise drawing it on paper three times before Thursday. Start with the user on the left and move inwards. Say the name of each box while you draw it. The diagram at the top of this chapter is what you are aiming for.

### What is in the diagram

These facts come from your resume and from what you told me on 27 Nov and 14 Dec.

| Part | Fact |
|---|---|
| Clusters | 3 EKS clusters, one for each environment: dev, stage and prod. (During the migration your resume also names Dev, UAT, Prod-Int and Production.) |
| Services | 6 or 7 microservices in each cluster, about 100 pods in total. Each service scales with an HPA (Horizontal Pod Autoscaler). |
| Databases | Each service has its own RDS database, and each database has a read replica. |
| Infrastructure as code | The EKS clusters were created with Terraform. |
| CI | A merge in Bitbucket starts Jenkins. Jenkins builds the image, runs lint and tests, and runs the SonarCloud quality gate. |
| CD | Argo CD (GitOps). Jenkins pushes the image and updates the image tag. Deploy time went from 10 minutes to 2. |
| Secrets and access | AWS Secrets Manager is connected to Kubernetes. People get role-based access through IAM and IAM Identity Center. You also did port hardening. |
| Monitoring | Federated Prometheus across the clusters, Grafana, and Blackbox Exporter checking M-Pesa and Africa's Talking. |
| Operations | EKS upgrades, SSL certificate renewals, RDS backup jobs in Jenkins, incident response and RCAs, 99.9% uptime. |
| History | You migrated from Docker Swarm, and the images became 30-40% smaller. |
| Traffic entry | Confirmed by you on 14 Dec: one ALB per cluster, created from Kubernetes Ingress. Each service has its own hostname, and some services also route by path. |

**The dashed boxes in the diagram are guesses.** I added a NAT gateway and ECR because most EKS setups have them. Also check whether your DNS was in Route 53. Before Thursday, check each guess against what Koko really used. If you don't remember, say "I believe it was…", or leave it out. Don't draw anything you can't explain.

### The 2-minute walkthrough (say this while you draw)

> "Koko is a clean-cooking-fuel company in Kenya. Customers pay through mobile money, so payments were the most important path in the system.
>
> We ran on AWS with three EKS clusters, one each for dev, stage and prod. I created them with Terraform. Each cluster ran six or seven microservices, about a hundred pods in total, and each service had an HPA. Every service had its own RDS database with a read replica, so one service's load couldn't slow down another.
>
> Traffic came in through one Application Load Balancer per cluster. Kubernetes created it from our Ingress objects. Each service had its own hostname, like a.<domain> and b.<domain>, so the ALB routed by hostname. Inside a service we also routed by path. The ALB sent requests to the pods in private subnets.
>
> Secrets came from AWS Secrets Manager into the pods, never from Git. People got access through IAM Identity Center roles.
>
> For delivery, a merge in Bitbucket started Jenkins. Jenkins built the image, ran lint and tests, ran the SonarCloud quality gate, and pushed the image. I moved the deploy step to Argo CD. Now Jenkins only updates the image tag in the GitOps repository, and Argo CD applies the change. That cut deploy time from 10 minutes to 2.
>
> For monitoring, I designed federated Prometheus. There was a Prometheus in each cluster, and a central one collected the important metrics from all three. Grafana showed them in one place. I also added Blackbox Exporter checks on M-Pesa and Africa's Talking, our payment and SMS providers. So when they had a problem, we knew within minutes that it was on their side and not ours.
>
> All of this replaced an older Docker Swarm setup. I did that migration, and it also cut infrastructure cost by 20 to 30 percent."

### How traffic got in at Koko: one ALB, routing by hostname and by path

**What you told me (14 Dec):** there was one ALB per cluster, created through Kubernetes Ingress. Each service had its own DNS name, like a.<domain> and b.<domain>. Some services also used path-based routing.

**Please confirm two more things:** Was the controller the AWS Load Balancer Controller? That's the usual way an Ingress becomes an ALB on EKS. And was DNS in Route 53?

**What happens to one request, step by step:**

1. The user calls `https://b.<domain>/orders/42`.
2. **DNS.** The name `b.<domain>` points to the ALB's own DNS name. In Route 53 this is an alias record. With another DNS provider it is a CNAME record. A tool called ExternalDNS can create these records automatically from the Ingress.
3. **TLS.** The ALB listens for HTTPS on port 443. It decrypts the traffic using a certificate from ACM (AWS Certificate Manager). One wildcard certificate, `*.<domain>`, covers every service. Requests on plain HTTP port 80 are redirected to 443.
4. **Listener rules.** The ALB checks its rules one by one. The **host** condition decides which service the request is for (`b.<domain>`). The **path** condition decides which part of the service (`/orders` or `/payments`). When a rule matches, the ALB sends the request to that rule's **target group**.
5. **Target group.** A target group is the list of places the ALB can send traffic to. With `target-type: ip`, the list holds the pod IP addresses directly. This works on EKS because the VPC CNI gives every pod a real VPC IP address. With `target-type: instance`, the list holds the nodes instead, and traffic takes an extra hop through a NodePort and kube-proxy.
6. **Health checks.** The ALB keeps checking each target. When a pod fails its readiness probe, Kubernetes removes it from the Service, and the controller then removes it from the target group.
7. **No match.** If no rule matches, the ALB uses its default action. Usually that is a fixed 404 response.

**Who creates the ALB?** The AWS Load Balancer Controller. It runs inside the cluster and watches for Ingress objects that have `ingressClassName: alb`. When it finds one, it creates the ALB, its listeners, its rules and its target groups. It also keeps the target groups up to date as pods come and go. Nobody builds the ALB by hand in the AWS console.

**How many services can share one ALB?** By default, every Ingress gets its own ALB. That costs more, and you have more DNS names to manage. The annotation `alb.ingress.kubernetes.io/group.name` puts several Ingresses into one group, and the whole group shares one ALB. Each service still keeps its own Ingress file and its own host rule.

Koko had one ALB per cluster, so all 6-7 services in a cluster shared it. There are only two ways to do that. Either every service's Ingress had the same `group.name`, or one single Ingress listed every hostname. Find out which one Koko used, because it's the obvious next question.

**Example: one service with a host rule and two path rules**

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

What each line does, and what goes wrong if you leave it out:

| Line | What it does | What happens without it |
|---|---|---|
| `ingressClassName: alb` | Tells the AWS Load Balancer Controller that this Ingress is its job. | No controller picks it up. No ALB is created, and the Ingress never gets an address. |
| `scheme` | Makes the ALB public (`internet-facing`) or private (`internal`). | The default is `internal`, so a public website can't be reached from the internet. |
| `target-type: ip` | Sends traffic straight to the pod IPs. | The default is `instance`. It needs a NodePort Service and adds an extra hop through kube-proxy. |
| `group.name` | Lets several Ingresses share one ALB. | Every Ingress gets its own ALB. That means more cost and more DNS names. |
| `certificate-arn` and `ssl-redirect` | Turn on HTTPS with the ACM certificate, and redirect HTTP to HTTPS. | The site is plain HTTP only, or HTTPS has no certificate. |
| `healthcheck-path` | The ALB checks `/health` to see if a pod is healthy. | The ALB checks `/`. If that returns 404, the targets are marked unhealthy. If all targets are unhealthy, the ALB "fails open" and sends traffic to them anyway. |
| `host` | Chooses the service by hostname. | The rule matches every hostname. |
| `path` with `pathType: Prefix` | Chooses the backend by the start of the URL path. | All requests go to one backend. |

**When to route by host, and when by path.** Routing by host gives each service its own hostname. Each service then has its own cookies and CORS settings, and it's easy to move a service somewhere else later. Routing by path keeps one hostname for several services. That suits a single public API made of several services, like `/orders` and `/payments`. Koko used both: one hostname per service, and paths inside it.

**Follow-up questions about the ALB:**

**"Why an ALB and not an NLB?"**
An ALB works at layer 7, which means it understands HTTP. So it can route by hostname and path, handle HTTPS with an ACM certificate, run HTTP health checks, and use AWS WAF. An NLB works at layer 4 (TCP and UDP). You use an NLB for very high throughput, when you need fixed IP addresses, or for traffic that isn't HTTP.

**"Why one ALB for the whole cluster? Is there a downside?"**
The benefits: you pay for and monitor one load balancer per environment, you need one wildcard certificate, and access logs and WAF live in one place. The downsides: all services share the same risk, so one bad rule or broken Ingress in the group can affect every service. Also, AWS limits apply per ALB. The default is 100 rules per ALB (you can ask AWS to raise it), so a very large cluster may need two groups.

**"How did a new service get exposed to users?"**
We added an Ingress for it in the Helm chart, with its hostname and paths. The controller added a rule and a target group to the shared ALB. A DNS record pointed the new hostname at the ALB. Argo CD applied the Ingress, like every other change.

**"Users get a 503 error on b.<domain>. Where do you look?"**
A 503 from an ALB means the target group for that rule has no registered targets. With `target-type: ip`, pods that are not Ready are removed from the target group. So if no pod of that service is Ready, users get 503.
Check these things in order:
- Are the pods Ready? Run `kubectl get pods`, and use `kubectl describe pod` to see readiness probe failures.
- Does the Service's selector match the pod labels? Run `kubectl get endpoints`. An empty list means they don't match.
- Is the health-check path correct?

The other two errors: a **502** means the target sent a bad response or closed the connection. A **504** means the target didn't answer in time.

**"How do you avoid errors while deploying?"**
Use readiness probes, so a pod gets traffic only when it's ready. Add a short `preStop` sleep, so the ALB stops sending traffic to a pod before the pod shuts down. Set the ALB's deregistration delay a little shorter than the pod's shutdown grace period. Use PodDisruptionBudgets so not too many pods stop at once.

**"How is this secured?"**
The ALB sits in public subnets, and the pods sit in private subnets. The ALB's security group allows port 443 from the internet. The pods' and nodes' security group allows traffic only from the ALB's security group. Use a TLS policy of version 1.2 or higher. Add AWS WAF on the ALB if there's abuse.

### Other follow-up questions about the Koko diagram

**"Why a separate cluster for each environment?"**
For isolation. A mistake or a heavy test in dev can't affect prod. Each cluster can have different access rights. And you can test an upgrade on dev before you do prod. The cost is more control planes to pay for and to upgrade.

**"Why a database per service?"**
Each service owns its own data. Its failures and its load stay inside it, and its schema changes don't clash with other services. The cost is more database instances. If one service needs another service's data, it calls that service's API instead of joining tables.

**"What did the read replicas do?"**
They took read-heavy queries, like reports and dashboards, away from the main database. Replication is asynchronous, so a replica can be a little behind. All writes still go to the main database. Read replicas are not for high availability. Multi-AZ is the high-availability feature.

**"How did pods get their database passwords?"**
From AWS Secrets Manager, through the Kubernetes integration. IAM made sure each service could read only its own secrets.

**"What happens when a node dies?"**
Its pods are recreated on other nodes by their ReplicaSets. Because each service has several replicas and an HPA, it keeps running. The node group's Auto Scaling group then replaces the broken instance.

**"How did you upgrade EKS?"**
In order: dev, then stage, then prod. First I checked for deprecated APIs. Then I upgraded the control plane, then the add-ons (VPC CNI, CoreDNS, kube-proxy), and then the nodes, replacing them one by one while respecting the PodDisruptionBudgets. Details are in [04 §12](04-kubernetes.md#12-eks-upgrades-on-your-resume-directed-eks-upgrades).

**"Was there a single point of failure?"**
Be honest and name one. For example, a single NAT gateway (only if that was true), or a payment provider you depended on. Then say what you would do about it: one NAT gateway per AZ, or Blackbox alerts plus retries and a queue for the provider. Interviewers like this answer because it shows you think about failure.

**"What would you change today?"**
Canary deployments with Argo Rollouts. Image scanning in the Jenkins pipeline. Karpenter for node scaling. Sending metrics with remote_write to a long-term metrics store.

### 2b. Your current project: One2N / Mixxi (the better diagram for DoveRunner)

![Mixxi on AWS: CloudFront and ALB in front of EKS Auto Mode, Kafka (MSK) between the API and the GenAI video pipeline, GitHub Actions to Argo CD, Terragrunt for the estate](diagrams/dv-15-mixxi-architecture.drawio.svg)

**Why this diagram matters.** Mixxi uses GitHub Actions with OIDC, Trivy and gitleaks in CI, Kafka, Lambda, Secrets Manager with External Secrets, Pod Identity, and a separate AWS account for production. Those are exactly the topics in the DoveRunner job description and in their past questions. Koko is your older and simpler story. Mixxi is your current project, and it's closer to what DoveRunner runs.

**Be careful with one thing.** The project *used* GitHub Actions and Trivy. That doesn't mean *you* built them. Before Thursday, write down which parts you worked on yourself: built, changed, fixed, or only saw. Say "I" only for the parts on that list. If you only saw something, say: "The project used GitHub Actions with OIDC. I worked on the deployment side through Argo CD." Your resume says you haven't used Trivy, so don't change that in the interview unless you really ran it on this project.

**The facts.** These come from the project's own diagrams and repositories on your laptop (read on 14 Dec).

| Part | What Mixxi runs |
|---|---|
| Product | A GenAI music and video platform: a mobile app and creator tools, plus a live competition show with voting and leaderboards. |
| Clusters | Three EKS Auto Mode clusters, one each for dev, staging and prod. QA runs as a namespace inside the staging cluster. (You confirmed "three" on 14 Dec. Say three every time.) |
| Accounts and Regions | Dev and staging are in a non-production account in us-west-1. Production has its own account in ap-south-1 (Mumbai). Each environment has its own VPC. |
| Network (prod) | Three Availability Zones. Public subnets, private subnets, and separate pod subnets on a secondary CIDR. One NAT gateway per AZ in prod; dev and staging share one NAT gateway. An S3 gateway endpoint and ECR interface endpoints let image pulls and S3 traffic skip the NAT gateway. |
| Entry | Route 53 and ACM for DNS and certificates. CloudFront serves the web apps from S3, and serves media through signed URLs. One public ALB (from the AWS Load Balancer Controller) routes by hostname. Cognito handles sign-in, with one user pool for app users and one for staff. One tracker API goes through API Gateway and a VPC link to an internal NLB. |
| Services | About 15 workloads in prod. The main API (Python, HPA 3 to 15 pods) with background workers. The live-show API with WebSockets. The GenAI video pipeline: Celery workers on Redis (HPA 4 to 20 pods) that call hosted AI model APIs. |
| Messaging | Amazon MSK (managed Kafka) with IAM authentication. Message formats (Avro schemas) are stored in the Glue Schema Registry. The API uses an "outbox" so a request is never lost between saving to the database and sending to Kafka. |
| Data | RDS MariaDB with Multi-AZ, daily backups, 7-day point-in-time restore and deletion protection. OpenSearch across 3 AZs. Neptune. S3 with versioning. |
| Secrets and access | Secrets Manager, synced into Kubernetes Secrets by External Secrets Operator. A Lambda rotates the database password. Pods use EKS Pod Identity to call AWS. The EKS API endpoint is private, and people sign in through SSO roles. |
| Infrastructure as code | Terragrunt with OpenTofu. Modules live in a catalog, there is one stack per environment and Region, and state is in S3 with `use_lockfile`. |
| CI/CD | GitHub Actions builds the image, gets AWS access through OIDC (no stored keys), pushes to ECR, and writes the new image digest into the GitOps repository. An Argo CD ApplicationSet deploys every service through one shared Helm chart (`mixxi-service`, which creates the Deployment, Service, HPA, ExternalSecret and Ingress), with one values file per service and environment. |
| Monitoring | Grafana Cloud, fed by Grafana Alloy (OTLP metrics, logs and profiles). Dashboards and alerts are kept as code with grafana-operator. |
| Cost | OptScale in dev for cost reports, and your EKS cost reduction of 30%. |

**2-minute walkthrough (say this while you draw):**

> "Mixxi is a GenAI music and video platform. Users create videos in a mobile app, and there's also a live competition show.
>
> We run three EKS Auto Mode clusters, one for each environment. Dev and staging are in a non-production account in us-west-1. Production has its own account in Mumbai, across three Availability Zones with a NAT gateway in each. Pods get their IP addresses from separate pod subnets on a secondary CIDR. I implemented that to stop us running out of IP addresses.
>
> Users come in through Route 53. The web apps and media are served by CloudFront, and media uses signed URLs. API calls go to one public ALB, which routes by hostname to two APIs. Cognito handles sign-in.
>
> The interesting part is video generation. It's slow and expensive, so it runs in the background. The API saves the request and sends it to Kafka on MSK, using an outbox. The pipeline picks it up and puts it on a queue for Celery workers. The workers call the AI model providers and send the status back over Kafka. The API never waits for a video to finish.
>
> The data is in RDS MariaDB with Multi-AZ, OpenSearch and S3. Secrets are in Secrets Manager, and External Secrets copies them into the cluster. A Lambda rotates the database password, and pods use Pod Identity instead of keys.
>
> For delivery, GitHub Actions builds the image, gets an AWS role through OIDC, pushes to ECR, and writes the image digest into the GitOps repository. Argo CD then deploys it with one shared Helm chart. All the AWS infrastructure is written in Terragrunt and OpenTofu, and monitoring goes to Grafana through Alloy."

**Follow-up questions about Mixxi:**

**"Why Kafka and not SQS?"**
Several services read the same events, like status updates, notifications and show events. Also, the order of events for the same item matters. With SQS, each message goes to only one consumer. For a simple job queue, SQS would be simpler. (Section 3 below explains SQS.)

**"What is the outbox pattern?"**
The service saves the event into a database table in the same transaction as the business change. A separate process then reads that table and sends the event to Kafka. Without the outbox, a crash between "saved to the database" and "sent to Kafka" would lose the request.

**"Why write the image digest into Git, not a tag?"**
A digest can never change. A tag like `latest` can be moved to a different image, so the thing running in production might not be the thing you tested.

**"Why use OIDC in GitHub Actions?"**
So there are no long-lived AWS keys stored in GitHub. Each workflow run gets a short-lived token. The IAM role's trust policy decides which repository and branch are allowed to use it.

**"Why separate pod subnets?"**
With the VPC CNI, every pod uses a real VPC IP address, so normal subnets fill up quickly. A secondary CIDR gives pods their own large address range, and the node subnets can stay small. Then tell the NodeClass `default` story.

**"Why a separate account for production?"**
To limit the damage from mistakes and to control access. A mistake in the non-production account can't touch production. IAM permissions and billing also stay separate.

**"Is there a single point of failure?"**
Keep it general: "The Celery broker was a single Redis pod. I would move it to ElastiCache with Multi-AZ." Don't list a client's security gaps in an interview.

**"What would you improve?"**
AWS WAF in front of the ALB and CloudFront. Network policies in every environment, not just dev. Copies of backups in a second Region.

---

## 3. SNS, SQS and Lambda: the fundamentals they asked about

![SNS fan-out to SQS queues, Lambda consuming with a DLQ, and GuardDuty findings routed through EventBridge](diagrams/dv-14-sns-sqs-lambda-guardduty.drawio.svg)

All the facts below match your SAA sheets ([12 Integration & Messaging](../../aws/12-integration-messaging.md) and [14 Serverless](../../aws/14-serverless.md)). Those were checked against the AWS documentation.

### 3.1 SQS: a queue where each message goes to one worker

**How it works.** A producer puts messages into the queue. Workers (consumers) ask the queue for messages. This is called polling, or a "pull" model. One worker gets each message. When the worker finishes the job, it deletes the message.

**Standard and FIFO queues.**
A **standard queue** handles almost unlimited traffic. It delivers each message at least once, so a message can sometimes arrive twice. The order is not guaranteed.
A **FIFO queue** ("first in, first out") keeps strict order inside each message group. It also removes duplicates sent within 5 minutes, so each message is processed exactly once. Its name must end in `.fifo`.

**Visibility timeout.** When a worker takes a message, SQS doesn't delete it. It hides the message from other workers for a set time, called the visibility timeout. If the worker deletes the message in time, the job is done. If the worker is too slow or crashes, the message becomes visible again and another worker takes it. So the same message can be processed twice. Set the visibility timeout longer than the job takes. A worker can ask for more time with `ChangeMessageVisibility`.

**Long polling.** Normally, if the queue is empty, SQS answers "nothing" straight away, and the worker keeps asking. With long polling (`WaitTimeSeconds`), SQS waits up to 20 seconds for a message to arrive before it answers. That means fewer requests, lower cost and faster pickup.

**Dead-letter queue (DLQ).** Some messages fail every time, for example because the data is broken. These are called "poison" messages. After a message has been received a set number of times (`maxReceiveCount`), SQS moves it to a separate queue called the dead-letter queue. That stops it blocking the other work. The DLQ must be in the same account and Region, and be the same type (standard or FIFO). Put an alarm on the number of messages in the DLQ. After you fix the bug, you can move the messages back ("redrive").

**Delay queue.** You can make new messages wait before workers can see them, from 0 to 15 minutes.

**Scaling the workers.** Add workers when the queue gets long. Watch the number of waiting messages (`ApproximateNumberOfMessagesVisible`) or the age of the oldest message. On EC2, use Auto Scaling target tracking on "messages per instance". On Kubernetes, use KEDA.

**Security.** Messages travel over HTTPS. At rest they are encrypted with SSE, using an SQS-managed key or a KMS key. Access is controlled by IAM and by the queue's access policy. For example, the access policy must allow an SNS topic or an S3 bucket to send messages to the queue.

**The numbers to remember:**

| Setting | Value |
|---|---|
| Maximum message size | 1 MiB (the old limit was 256 KB). For bigger messages, the Extended Client Library stores the body in S3. |
| Retention | 4 days by default. You can set from 1 minute to 14 days. |
| Visibility timeout | 30 seconds by default. You can set from 0 seconds to 12 hours. |
| Long polling wait | 1 to 20 seconds. |
| Delay queue | 0 to 15 minutes. |
| FIFO throughput | 300 messages per second per API action, or 3,000 with batching. High-throughput mode allows much more. |

**Why use a queue at all?** It decouples the two sides: the producer doesn't wait for the worker, and doesn't need it to be running. If 1,000 sealing jobs arrive instead of 10, they wait in the queue instead of overloading the workers. If the workers are down, nothing is lost. And each side can scale on its own.

### 3.2 SNS: a topic where every subscriber gets a copy

**How it works.** You publish a message once to a topic. SNS then pushes a copy to every subscriber. This is called "publish/subscribe", or a "push" model.

**Who can subscribe.** SQS queues, Lambda functions, HTTP or HTTPS endpoints, email, SMS, mobile push notifications, and Data Firehose.

**Message filtering.** You can put a filter policy on a subscription. It's a small piece of JSON that checks the message's attributes or body. Then that subscriber only receives the messages it wants. Filtering is an SNS feature, not an SQS feature.

**FIFO topics.** These keep order and remove duplicates, and they can deliver to SQS FIFO queues.

**SNS does not store messages.** If a subscriber is down, SNS retries for a while. After that, the message is lost, unless you set a DLQ on the subscription. That's why people often put an SQS queue behind SNS.

**Limits:** up to 12,500,000 subscriptions per standard topic, and 100,000 standard topics per account.

### 3.3 Fan-out: SNS plus SQS (a very common question)

Say an "order placed" event must reach billing, shipping and analytics, and each must work on its own. You publish the event once to an SNS topic, and subscribe three SQS queues to it. Each queue holds the messages for its own consumer.

This has three benefits. To add a fourth consumer, you just add a fourth queue, and the producer doesn't change. A slow consumer doesn't slow down the others. And no messages are lost if a consumer is down, because the queue keeps them.

One setting is required: each queue's access policy must allow the SNS topic to send messages to it.

The same pattern sends one S3 event to several consumers. S3 can send a given event type and prefix to only one destination, so you send it to SNS and let SNS copy it.

**SQS, SNS and EventBridge compared:**

| | SQS | SNS | EventBridge |
|---|---|---|---|
| Pattern | Queue (workers pull) | Topic (SNS pushes) | Event bus with rules |
| Who gets each message | One consumer | Every subscriber | Every target of every matching rule |
| Keeps messages | Yes, up to 14 days | No | No (optional archive and replay) |
| Routing | None | Filter policies | Rich rules on the event content, schedules, events from SaaS apps |
| Typical use | Job queue, buffer | Notifications, fan-out | Events from AWS services (like GuardDuty findings) and from your apps |

### 3.4 Lambda

**What it is.** Lambda runs your function when an event happens, and you don't manage any servers. You pay per request and for the memory used over time (GB-seconds), billed per millisecond.

**Memory and CPU.** You choose memory from 128 MB to 10,240 MB. CPU power grows with the memory you choose.

**Timeout.** The classic answer is 15 minutes. The AWS documentation now allows up to 30 minutes. Say: "15 minutes classically; AWS has raised it to 30." For longer jobs, use ECS or Fargate, AWS Batch, or Step Functions.

**Temporary disk (`/tmp`).** 512 MB to 10 GB.

**Concurrency.** By default an account can run 1,000 function instances at the same time in each Region. All functions share this, and AWS can raise it. **Reserved concurrency** sets aside a number for one function, and also caps it. **Provisioned concurrency** keeps instances warm and ready, so there's no cold start.

**Cold start.** The first call to a new instance is slower. Lambda has to download the code, start the runtime and run your setup code. To reduce it: use provisioned concurrency, keep the package small, put setup code outside the handler, or use SnapStart (free for Java).

**Three ways Lambda gets called:**
- **Synchronous** (API Gateway, ALB, SDK calls). The caller waits for the answer. If Lambda is throttled, the caller gets a 429 error.
- **Asynchronous** (S3, SNS, EventBridge). Lambda puts the event in its own internal queue. If the function fails, Lambda retries 2 more times. If Lambda is throttled, it keeps retrying for up to 6 hours. After that, the event goes to a DLQ or an "on-failure" destination.
- **Polling, also called event source mapping** (SQS, Kinesis, DynamoDB Streams). Lambda reads from the source itself and calls your function with a batch of records.

**SQS with Lambda.** Lambda deletes the batch from the queue only if your function succeeds. So one bad message makes the whole batch come back and run again. To avoid that, turn on `ReportBatchItemFailures`, and return only the IDs of the messages that failed (see the code below). AWS also suggests setting the queue's visibility timeout to at least 6 times the function timeout. [Likely]

**Lambda inside a VPC.** You need this to reach RDS or other private resources. Lambda then uses network interfaces in your subnets, and it reaches the internet through a NAT gateway. Many Lambdas running at once can open too many database connections. RDS Proxy solves that.

**Permissions.** The **execution role** says what the function is allowed to call. The **resource policy** says who is allowed to call the function.

### 3.5 Code: a Lambda that reads from SQS and reports only the failed messages (tested)

File: [labs/python/sqs_lambda_handler.py](labs/python/sqs_lambda_handler.py). The test passes (`pytest -q`).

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

How it works, line by line:

- `event["Records"]`: Lambda passes a batch of SQS messages in one call. `BatchSize` sets the maximum.
- `json.loads(record["body"])`: the message body arrives as text, so we turn it into a Python dictionary.
- The `try` / `except` around each message keeps one failure from affecting the others. Without it, one exception fails the whole batch. Then every message goes back to the queue and is processed again, which creates duplicates. A poison message would also keep blocking the batch until it reaches the DLQ.
- `batchItemFailures` tells Lambda which message IDs failed. Lambda deletes all the other messages. This only works if `ReportBatchItemFailures` is turned on. If it's off, Lambda ignores what you return.
- `log.error(...)` writes to CloudWatch Logs. Without it, failures would be silent.

Test result: message m2 (a required field is missing) and message m3 (not valid JSON) are reported as failed. Message m1 succeeds.

### 3.6 Likely questions on SNS, SQS and Lambda

**"What's the difference between SQS and SNS?"**
SQS is a queue. Workers pull messages, each message goes to one worker, and messages are stored until processed. SNS is a topic. It pushes a copy to every subscriber and doesn't store messages. You often use them together for fan-out.

**"How do you avoid processing a message twice?"**
Set the visibility timeout longer than the job takes. Delete the message only after the job succeeds. Make the consumer idempotent, which means running it twice has the same result as running it once. You need that anyway, because standard queues can deliver twice. If you need exactly-once processing, use a FIFO queue.

**"Messages are piling up in the queue. What do you check?"**
The consumers are too slow or failing. Check their errors and logs, and check the DLQ. Scale the consumers on queue length. Check the batch size. Check whether something downstream, like the database, is the real bottleneck.

**"Lambda is being throttled. What do you do?"**
Another function may be using up the account's concurrency. Give the important function reserved concurrency, ask AWS to raise the limit, or put an SQS queue in front to absorb bursts.

**"Lambda times out when it talks to RDS."**
Is the function in the VPC? Does the security group allow the connection? Are there too many connections? If so, use RDS Proxy. Is the timeout too short?

**"When would you not use Lambda?"**
For jobs longer than 15 (now 30) minutes. For heavy CPU or GPU work. For steady high traffic, where containers are cheaper. And when the code needs to keep state on the machine.

---

## 4. GuardDuty (they asked about it directly)

**What it is.** GuardDuty is AWS's managed threat-detection service. It watches your accounts for attacks and unusual behaviour. It uses machine learning, anomaly detection, and lists of known bad IP addresses and domains. When it finds something, it creates a **finding** with a severity score.

**Setup.** You turn it on with one click in each Region, and there's a 30-day free trial. You don't install agents or turn on logs yourself. GuardDuty reads its own copy of the data.

**What it reads by default:**
- **CloudTrail management events.** For example, unusual API calls, someone turning off logging, or calls coming from a Tor exit node.
- **VPC Flow Logs.** For example, unusual traffic inside your network, traffic to known bad IP addresses, or port scans.
- **DNS logs.** For example, data being stolen by hiding it inside DNS queries, or lookups of crypto-mining domains.

**Extra protection plans you can turn on:** S3 Protection (S3 data events), EKS Protection (EKS audit logs), Runtime Monitoring (an agent on EC2, EKS or ECS that watches processes, files and network activity), Malware Protection (for EC2, S3 and AWS Backup), RDS Protection (unusual logins), Lambda Protection (network activity), and AI Protection.

**Example findings:**
- `CryptoCurrency:EC2/BitcoinTool.B`: an instance is talking to crypto-mining pools. Know this one for sure.
- `UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration`: an instance role's credentials are being used from outside AWS.
- `Recon:EC2/PortProbeUnprotectedPort`: someone is scanning an open port.
- `Trojan:EC2/DNSDataExfiltration`: data is leaving through DNS.

[Likely: these names come from the GuardDuty finding list.]

**Extended Threat Detection.** GuardDuty links several related findings into one "attack sequence". It's on by default at no extra cost.

**Many accounts.** In AWS Organizations, you choose one delegated administrator account. It sees the findings from all member accounts, and new accounts can be turned on automatically.

**What GuardDuty does NOT do.** It finds threats, but it doesn't block them. Stopping the attack is your job. The usual setup: an EventBridge rule picks up findings and sends them to SNS (to alert the on-call engineer) and to a Lambda function (to fix things automatically). Also send all findings to Security Hub.

**GuardDuty, Inspector and Macie are different:**
- **GuardDuty** finds threats and bad behaviour in logs.
- **Inspector** finds known vulnerabilities (CVEs) in EC2, ECR images and Lambda.
- **Macie** finds sensitive data, like personal information, in S3.

### Scenario: "GuardDuty reports crypto mining on an EC2 instance (or an EKS node). What do you do?"

1. **Contain it, but don't delete it.** Change the instance's security group to an "isolation" group that allows no traffic in or out. For an EKS node, cordon and drain it, isolate it, and find out which pod caused it.
2. **Keep the evidence.** Take a snapshot of the EBS volume. Capture the memory if you can. Don't terminate the instance yet.
3. **Rotate credentials.** Change any credentials the instance or its role could reach. If the finding is `InstanceCredentialExfiltration`, the role's temporary keys were stolen, so revoke the role's active sessions.
4. **Find how they got in.** Use CloudTrail to see who launched the instance and what the role did. Use Inspector to look for an unpatched vulnerability. Check for an open security group (for example SSH open to 0.0.0.0/0), or a compromised container image.
5. **Recover.** Rebuild from a clean AMI or image, patch it, and close the hole.
6. **Automate it for next time.** Create an EventBridge rule for that finding type. It triggers a Lambda that applies the isolation security group and takes the snapshot, and it alerts the on-call engineer through SNS.

The EventBridge rule pattern for high-severity findings:

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": { "severity": [{ "numeric": [">=", 7] }] }
}
```

- `source` and `detail-type` make the rule match only GuardDuty findings.
- `"numeric": [">=", 7]` keeps only serious findings. GuardDuty severity is a number: 7.0 to 8.9 is High, and newer versions use 9.0 and above for Critical. [Likely] Without this filter, every low-severity finding would wake someone up.

**How to talk about it honestly.** GuardDuty isn't on your resume. Say: "I haven't run GuardDuty in production. I know how it works and how I would set it up. I'd turn it on for the whole organisation with a delegated admin account. I'd send high-severity findings through EventBridge to SNS and to a remediation Lambda, and send all findings to Security Hub."

---

## 5. Python coding (the language from your notes)

Your resume says Python (basic). The safest way to handle live coding: first explain your approach, then write simple code that works, then test it out loud with one example.

I've solved and tested 12 common problems in [labs/python/interview_problems.py](labs/python/interview_problems.py). The tests pass (`pytest -q`).

| Problem | The idea | The key line |
|---|---|---|
| Reverse a string | Use slicing | `s[::-1]` |
| Palindrome (ignore case and punctuation) | Clean the text, then compare it with its reverse | `c = [x.lower() for x in s if x.isalnum()]; c == c[::-1]` |
| Reverse the words in a sentence | Split, reverse the list, join | `" ".join(s.split()[::-1])` |
| Count each character | Use `Counter` | `Counter(s).most_common()` |
| Find duplicates | Use `Counter` (one pass, O(n)) | Keep items with a count above 1. Don't call `list.count` inside a loop, because that's O(n²). |
| Two sum | A dictionary from value to index | `if target - n in seen: return seen[target-n], i` |
| Anagrams | Compare the letter counts | `Counter(a) == Counter(b)` |
| FizzBuzz | Check 15 first | Check `i % 15 == 0` before `% 3` and `% 5` |
| Flatten a nested list | Recursion | `if isinstance(x, list): flat.extend(flatten(x))` |
| Second largest number | Remove duplicates, then sort | `sorted(set(nums))[-2]` |
| Group log lines by status code | `defaultdict(list)` | `groups[parts[8]].append(parts[6])` |
| Merge two config dictionaries | Dictionary unpacking | `{**defaults, **overrides}` |

**DevOps-style problems** are in chapter [08](08-python-and-go.md): read a log file and count status codes, use boto3 with a paginator, retry with backoff, and a health check with a timeout and an exit code. The SQS Lambda handler above is another one.

**How to behave during live coding:**

1. Repeat the problem in your own words. Ask one question, such as "What does the input look like?" or "Can it be empty?"
2. Explain your approach and how fast it is, for example: "One pass with a dictionary, so O(n)."
3. Write the code. Use clear variable names.
4. Walk through one example by hand. Mention an edge case, like an empty list or duplicates.
5. If you get stuck, say what you're trying. Silence is the worst signal you can give.

---

## 6. Questions about your resume: they will ask about every line

For each line of your resume, here is the question they're likely to ask and where to find the answer.

| Resume line | Likely question | Where the answer is |
|---|---|---|
| EKS Auto Mode with pod subnets on a secondary CIDR | Why a secondary CIDR? How is Auto Mode different from managed node groups? | §2b above, and [04 §7](04-kubernetes.md#7-scaling-nodes-cluster-autoscaler-vs-karpenter-vs-eks-auto-mode) |
| Fixing the NodeClass conflict | What was the symptom, the cause and the fix? | [02 §6](02-cicd-pipelines.md#6-argo-cd--gitops-in-depth) |
| Prometheus and Grafana (One2N) | What did you monitor? Which alerts? | [09](09-observability.md) |
| QuickSight and CUR dashboards | How does the cost data get from CUR to QuickSight? | Say: "CUR is delivered to S3. Athena and Glue make it queryable. QuickSight uses it as a dataset, and the dashboards group cost by service and by tag." |
| EKS cost cut by 30% (gp3, Graviton, same-AZ placement) | Why is gp3 cheaper? What broke with Graviton? Why does the AZ matter? | [05 §7](05-aws-cloud.md#7-cost-you-have-strong-numbers-here-use-them) |
| Docker Swarm to EKS migration | Why did you migrate? How did you avoid downtime? | [03 §6](03-docker.md#6-docker-swarm--kubernetes-your-migration-be-ready-for-why) and [04 Q11](04-kubernetes.md#13-likely-questions-with-model-answers) |
| Multi-environment deployments, 20-30% saving | How did you right-size? | Say: "I set CPU and memory requests and limits from real usage in our metrics, so we needed fewer, less over-provisioned nodes." |
| EKS with Terraform | Show me the module structure. How do you handle state? How do upgrades go through Terraform? | [06](06-terraform.md) |
| Images 30-40% smaller | How? | [03 §3](03-docker.md#3-how-you-cut-image-size-by-30-40-your-story-with-the-technique-list) |
| Jenkins to Argo CD, 10 minutes to 2 | Why is it faster? How do you roll back? Where are the secrets? | [02 §3.3](02-cicd-pipelines.md#33-your-koko-story-told-properly-memorise-the-structure) |
| RDS backups with Jenkins | What exactly did the job do? How do you test a restore? | [05 §6](05-aws-cloud.md#6-high-availability-and-dr-multi-region-thinking) |
| Federated Prometheus | How does federation work? What are its limits? | [09 §2](09-observability.md#2-prometheus-architecture) |
| Blackbox Exporter on M-Pesa and Africa's Talking | What did you check, and how did the alerts work? | [09 §7](09-observability.md#7-blackbox-exporter-your-best-story-tell-it-with-detail) |
| Reduced MTTD | What is MTTD, and how did you measure it? | [09 §6](09-observability.md#6-sli-slo-error-budget-connect-to-their-9995-claim) |
| Secrets Manager with Kubernetes, port hardening, IAM Identity Center | How do pods get secrets? What did hardening involve? | [10 §3](10-devsecops-and-security.md#3-secrets-management) and [10 Q7](10-devsecops-and-security.md#8-likely-questions-with-model-answers) |
| SonarCloud | Where is it in the pipeline? What is a quality gate? | [02 §3.2](02-cicd-pipelines.md#32-a-jenkinsfile-you-can-write-from-memory) |
| EKS upgrades and SSL renewals | What are the upgrade steps? Tell me about an SSL incident. | [04 §12](04-kubernetes.md#12-eks-upgrades-on-your-resume-directed-eks-upgrades) and [12 B1](12-scenarios-and-behavioural.md#part-b-behavioural-questions-star-with-your-real-stories) |
| Incident response, RCA, 99.9% uptime | Tell me about an incident. What goes into an RCA? | [12](12-scenarios-and-behavioural.md) |
| Terraform at Perfios (EC2, RDS, Route 53, ELB, ASG, VPC) | Write a VPC. count or for_each? How does state locking work? | [06](06-terraform.md) |
| Ansible: 2 hours down to 20 minutes | What did the playbook do? Is it idempotent? | Say: "The playbook installed Java and Nginx, applied hardening and set up users. It used idempotent modules (apt, template, service), so running it again was safe. It ran against an inventory of new EC2 instances." Only mention the steps you really did. |
| GitLab CI at Perfios | What were the stages? What's the difference between cache and artifacts? | [02 §4](02-cicd-pipelines.md#4-gitlab-ci-you-used-it-at-perfios) |
| Nagios and Prometheus at Perfios | Why both? | Say: "Nagios did up/down checks on hosts and services. Prometheus collected metrics and showed trends." |
| Python (basic), MTA Python certificate | Live coding | §5 above |
| AWS SAA (in preparation) | When is your exam? | Have one honest sentence ready. |

**Rule:** if a line has a number, know how you measured it. If you can't talk about a line for 2 minutes, practise it today.
