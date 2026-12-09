# Other Services cheat sheet: CloudFormation (and its service role, Infrastructure Composer), SES, Pinpoint, Systems Manager (Session Manager, Run Command, Patch Manager, Maintenance Windows, Automation), Cost Explorer, Cost Anomaly Detection, Outposts, Batch (vs Lambda), AppFlow, Amplify, Instance Scheduler on AWS (course section "Other Services")

![Other Services on one page: infrastructure as code, messaging customers, Systems Manager, cost management, compute anywhere, SaaS data and apps, and one line per exam keyword](diagrams/oth-01-other-services-landscape.drawio.svg)

**What you learned (course section "Other Services", "overview of services that might come up in a few questions"):** what CloudFormation is and its benefits, CloudFormation + Infrastructure Composer, the CloudFormation service role, Amazon SES, Amazon Pinpoint (vs SNS and SES), Systems Manager Session Manager, Run Command, Patch Manager, Maintenance Windows and Automation, Cost Explorer, AWS Cost Anomaly Detection, AWS Outposts, AWS Batch and Batch vs Lambda, Amazon AppFlow, AWS Amplify, and Instance Scheduler on AWS.

**Related sheets:** IAM roles and `iam:PassRole` in [sheet 01 IAM](01-iam-cheat-sheet.md); Spot Instances and Savings Plans in [sheet 03 EC2 Fundamentals](03-ec2-fundamentals.md); SNS in [sheet 12 Integration & Messaging](12-integration-messaging.md); ECS, EKS and Fargate in [sheet 13 Containers](13-containers.md); Lambda limits, Cognito, AppSync and API Gateway in [sheet 14 Serverless](14-serverless.md); CloudWatch Logs, EventBridge and AWS Config in [sheet 18 Monitoring](18-monitoring-audit.md); SSM Parameter Store in [sheet 20 Security & Encryption](20-security-encryption.md); VPC interface endpoints and PrivateLink in [sheet 21 VPC & Networking](21-vpc-networking.md); CloudFormation for DR in [sheet 22 Disaster Recovery & Migration](22-disaster-recovery-migration.md). This page builds on them and does not repeat them.

> **How to use this page.** This page is built from **your own notes**. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation** and the course slides (v49); the "Source" line under each heading links the AWS pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box in that section, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Your notes had **one gap**: the last slide of the section, **Instance Scheduler on AWS**, was missing. It is added from the slide. Start with [which service when](#1-which-service-when-exam-keywords), then do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 9 Dec 2026). `[Likely]` = in the course (slides v49), but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam, learn the course wording too: the question bank may still use it.

> **The uncomfortable part first.** Two services in this section **no longer exist in the form you learned**, and one of your Lambda-vs-Batch lines has a stale number. Eight things in your notes are wrong, stale or missing:
> 1. **Amazon Pinpoint support ENDED on 30 Oct 2026** (closed to new customers since 20 May 2025). Segments, campaigns, journeys, endpoints, analytics and the console are gone. Its SMS / voice / push / OTP APIs were renamed **AWS End User Messaging** (Q3 2024); campaigns moved to **Amazon Connect** outbound campaigns; email goes to **SES**. The exam may still say "Pinpoint". `[Certain]`
> 2. **Infrastructure Composer (the "automatic diagram" of a template) is ending**: closed to new customers 29 Oct 2026, **standalone console end of support 21 Dec 2026**. Replacement: the AWS Toolkit for VS Code; the CloudFormation console now has **template studio** (text editor with a diagram beside it). It was called **Application Composer** until 4 Oct 2024. `[Certain]`
> 3. **"Lambda: time limit"** → the course number is 15 minutes; **AWS docs today say 30 minutes (1,800 s)**. Batch still wins for anything longer, and a Batch job has **no timeout unless you set one** (Fargate jobs: up to 14 days). `[Certain]`
> 4. **Outposts "server racks"**: AWS has **discontinued sales of the 1U and 2U Outposts servers**; racks are now **second generation**. You are responsible for the site's **power and network too**, not only physical security. `[Certain]`
> 5. **"Support all AWS resources"** → the slide says **(almost) all**; "custom resources" (Lambda or SNS backed) cover the rest. `[Certain]`
> 6. **Cost Explorer "forecast up to 18 months"**: true, but only **since 19 Nov 2025** (it was 12 months), and hourly / resource-level data covers only the **last 14 days**. `[Certain]`
> 7. **SES, Pinpoint and Cost Anomaly Detection are not in the SAA-C03 in-scope services list** (CloudFormation, Systems Manager, Cost Explorer, Outposts, Batch, AppFlow and Amplify are). Know them for "which service" questions, but don't over-study them. `[Certain]`
> 8. **Amplify has a new generation**: the docs now describe "the new AWS Amplify (Gen 3)" that deploys from **GitHub or GitLab only, not Bitbucket**; Bitbucket and CodeCommit still appear in the Amplify Hosting guide (Gen 2 / Gen 1). `[Certain]`

## Contents

1. [Which service when (exam keywords)](#1-which-service-when-exam-keywords)
2. [Comparison tables](#2-comparison-tables)
3. [CloudFormation](#3-cloudformation)
4. [CloudFormation service role](#4-cloudformation-service-role)
5. [Amazon SES and Amazon Pinpoint](#5-amazon-ses-and-amazon-pinpoint)
6. [Systems Manager: Session Manager and Run Command](#6-systems-manager-session-manager-and-run-command)
7. [Systems Manager: Patch Manager, Maintenance Windows, Automation](#7-systems-manager-patch-manager-maintenance-windows-automation)
8. [Cost Explorer, Cost Anomaly Detection, Instance Scheduler](#8-cost-explorer-cost-anomaly-detection-instance-scheduler)
9. [AWS Outposts](#9-aws-outposts)
10. [AWS Batch and Batch vs Lambda](#10-aws-batch-and-batch-vs-lambda)
11. [Amazon AppFlow and AWS Amplify](#11-amazon-appflow-and-aws-amplify)
12. [SAA exam traps](#12-saa-exam-traps)
13. [Corrections to your notes (all in one place)](#corrections-to-your-notes-all-in-one-place)
14. [Interview questions](#interview-questions)
15. [From-memory drill](#from-memory-drill)
16. [30-second spoken answer](#30-second-spoken-answer)

---

## 1. Which service when (exam keywords)

Source: the sections below · [SAA-C03 in-scope services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-in-scope-services.html)

| The question says… | Answer |
|---|---|
| "Re-create the same infrastructure, reviewed as code, in the right order" | [CloudFormation](#3-cloudformation) |
| "Same stack in many accounts / Regions" | [CloudFormation StackSets](#3-cloudformation) |
| "Resource type CloudFormation doesn't support" | [Custom resource (Lambda or SNS)](#3-cloudformation) |
| "Developers create stacks but must not get S3 / EC2 permissions themselves" | [Service role + `iam:PassRole`](#4-cloudformation-service-role) |
| "See a diagram of a template's resources and their relations" | [Infrastructure Composer (ending) / template studio](#3-cloudformation) |
| "Send transactional / marketing / bulk email, DKIM, SPF, bounce statistics" | [Amazon SES](#5-amazon-ses-and-amazon-pinpoint) |
| "Receive inbound email into S3 / Lambda" | [Amazon SES](#5-amazon-ses-and-amazon-pinpoint) |
| "Multi-channel marketing campaigns, segments, templates, schedules, replies" | [Amazon Pinpoint (exam) / Amazon Connect (today)](#5-amazon-ses-and-amazon-pinpoint) |
| "Fan out notifications to subscribers" | SNS ([sheet 12](12-integration-messaging.md)) |
| "Shell into EC2 / on-prem servers, no SSH keys, no port 22, no bastion, log sessions" | [SSM Session Manager](#6-systems-manager-session-manager-and-run-command) |
| "Run a script on hundreds of instances, output to S3, no SSH" | [SSM Run Command](#6-systems-manager-session-manager-and-run-command) |
| "Patch EC2 + on-prem fleets, compliance report of missing patches" | [SSM Patch Manager](#7-systems-manager-patch-manager-maintenance-windows-automation) |
| "Do it every Sunday 2-4 AM" | [Maintenance Windows](#7-systems-manager-patch-manager-maintenance-windows-automation) |
| "Restart an instance / create an AMI / snapshot automatically; fix a Config rule" | [SSM Automation runbook](#7-systems-manager-patch-manager-maintenance-windows-automation) |
| "What did we spend, per service / account / tag; forecast; which Savings Plan" | [Cost Explorer](#8-cost-explorer-cost-anomaly-detection-instance-scheduler) |
| "Alert on unusual spend without defining thresholds" | [Cost Anomaly Detection](#8-cost-explorer-cost-anomaly-detection-instance-scheduler) |
| "Alert when spend passes $X" | AWS Budgets (fixed threshold) |
| "Stop dev EC2 / RDS outside business hours" | [Instance Scheduler on AWS](#8-cost-explorer-cost-anomaly-detection-instance-scheduler) |
| "AWS services on-premises, same APIs, low latency to local systems, data residency" | [AWS Outposts](#9-aws-outposts) |
| "Job runs 2 hours / needs 100 GB disk / any language, run 100,000s of them" | [AWS Batch](#10-aws-batch-and-batch-vs-lambda) |
| "Short event-driven function" | Lambda ([sheet 14](14-serverless.md)) |
| "Copy Salesforce / SAP / Zendesk / ServiceNow data to S3 or Redshift, no code" | [Amazon AppFlow](#11-amazon-appflow-and-aws-amplify) |
| "…privately, not over the internet" | [AppFlow + PrivateLink](#11-amazon-appflow-and-aws-amplify) |
| "Front-end team needs auth, storage, API, hosting and CI/CD fast" | [AWS Amplify](#11-amazon-appflow-and-aws-amplify) |

## 2. Comparison tables

Source: the sections below. Facts are `[Certain]` from the AWS pages in those sections unless the cell says "course".

### 2a. SNS vs SES vs Pinpoint

| | SNS | SES | Pinpoint |
|---|---|---|---|
| Built for | pub/sub notifications | **email** (send + receive) | **marketing campaigns** across channels |
| Channels | SQS, Lambda, HTTP, email, SMS, push… | email only | email, SMS, push, voice, in-app |
| Who manages audience, content, schedule | **you**, per message (course) | **you**, per message (course) | Pinpoint: templates, schedules, segments, campaigns (course) |
| Two-way | no | inbound email | replies (course) |
| Status Dec 2026 | current | current | **support ended 30 Oct 2026** |
| SAA-C03 in-scope list | yes | no | no |

### 2b. The Systems Manager pieces in this section

| Capability | Answers the question | Key facts |
|---|---|---|
| Session Manager | "How does a person get a shell?" | no SSH / port 22 / bastion / keys; logs to S3 or CloudWatch Logs |
| Run Command | "Run this script on many nodes now" | documents; targets by tags / resource groups / IDs; rate control; output S3 / CW Logs; SNS status |
| Patch Manager | "Patch and prove compliance" | `AWS-RunPatchBaseline` (Scan or Install), patch baselines, compliance report |
| Maintenance Windows | "When?" | schedule, duration, targets, tasks (Run Command, Automation, Lambda, Step Functions) |
| Automation | "Multi-step fix on EC2 and other AWS resources" | runbooks (YAML / JSON); console, CLI, EventBridge, maintenance windows, Config remediation |
| (State Manager) | "Keep nodes in a desired state" | not in the course; docs compare it with maintenance windows |

All need the **SSM Agent** on the node, an **IAM role** (instance profile) and a network path to the Systems Manager endpoints. `[Likely]` (course diagrams show the agent; endpoint detail from experience, see section 6)

### 2c. Cost tools

| Tool | Does | Status / numbers (docs) |
|---|---|---|
| Cost Explorer | visualise, report, forecast, Savings Plan recommendations | history up to 38 months (opt in); hourly / resource-level last 14 days; forecast up to 18 months |
| Cost Anomaly Detection | ML finds unusual spend, root cause, alerts | runs ~3×/day; alerts via SNS or daily / weekly email |
| AWS Budgets | alert / act when a **threshold** is crossed | not in this course section (in scope) |
| Instance Scheduler on AWS | stop / start resources on a schedule | an **AWS Solution** (CloudFormation), not a service |

---

## 3. CloudFormation

Source: [What is CloudFormation?](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/Welcome.html) · [Custom resources](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/template-custom-resources.html) · [CloudFormation pricing](https://aws.amazon.com/cloudformation/pricing/) · [Template studio](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/template-studio.html) · [Infrastructure Composer end of support](https://docs.aws.amazon.com/infrastructure-composer/latest/dg/infrastructure-composer-end-of-support.html) · [Application Composer is now Infrastructure Composer](https://aws.amazon.com/about-aws/whats-new/2024/10/aws-application-composer-infrastructure-composer/)

![A template declares a security group, two EC2 instances, an S3 bucket and a load balancer; CloudFormation creates the stack in the right order; the five benefits](diagrams/oth-02-cloudformation.drawio.svg)

### What is CloudFormation

- CloudFormation is a **declarative** way of outlining your AWS infrastructure, for any resources (**most of them are supported**). `[Certain]` (docs: a template "describes all your resources")
- For example, within a CloudFormation **template**, you say: `[Likely]` (slide)
  - I want a **security group**
  - I want **two EC2 instances** using this security group
  - I want an **S3 bucket**
  - I want a **load balancer** (ELB) in front of these machines
- Then CloudFormation **creates those for you, in the right order**, with the exact configuration that you specify. `[Certain]`
- Template = text file (YAML or JSON); **stack** = the resources created from one template, managed as one unit; you can use it from the console, API, CLI and SDKs. `[Certain]` template + stack + access, `[Likely]` YAML / JSON (not on the page I read)

### Benefits of AWS CloudFormation

- **Infrastructure as code** `[Likely]`
  - **No resources are manually created**, which is excellent for **control**.
  - **Changes** to the infrastructure are **reviewed through code**.
- **Cost** `[Likely]`
  - Each resource within the stack is **tagged with an identifier**, so you can easily see **how much a stack costs** you.
  - You can **estimate the costs** of your resources using the CloudFormation template.
  - **Savings strategy:** in Dev, you could automate deletion of the stacks at **5 PM** and re-create them at **8 AM**, safely.
- **Productivity** `[Likely]`
  - Ability to **destroy and re-create** an infrastructure on the cloud **on the fly**.
  - **Automated generation of a diagram** for your templates!
  - **Declarative programming** (no need to figure out ordering and orchestration).
- **Don't re-invent the wheel** `[Likely]`
  - Leverage **existing templates** on the web!
  - Leverage the **documentation**.
- **Supports (almost) all AWS resources:** `[Certain]`
  - Everything we'll see in this course is supported.
  - You can use **"custom resources"** for resources that are not supported. Docs: a custom resource has a **service token** that points to a **Lambda function or an SNS topic** in the same Region; default timeout 1 hour.
- **Price:** no additional charge for `AWS::*` (and `Alexa::*`) resources: you pay for what the stack creates. Third-party / private resource types and custom hooks are charged per handler operation. `[Certain]`

### CloudFormation + Infrastructure Composer

- Example: **WordPress CloudFormation stack** opened in **CloudFormation Infrastructure Composer**. `[Likely]` (slide)
  - We can see **all the resources**.
  - We can see the **relations between the components**.
- Newer than the course: `[Certain]`
  - **Application Composer was renamed Infrastructure Composer on 4 Oct 2024** (support for any CloudFormation resource).
  - **Infrastructure Composer end of support:** closed to new customers **29 Oct 2026**; the standalone console stops on **21 Dec 2026**. Templates and existing stacks are not affected. Replacement: the visual editor in the **AWS Toolkit for VS Code**; the CloudFormation console's embedded version is "being replaced with an improved visual editor component".
  - The CloudFormation console now has **template studio**: a text editor with a diagram beside it (connections from `Ref`, `Fn::GetAtt`, `Fn::Sub`, `DependsOn`). The text is the source of truth: you can't add resources by editing the diagram.

> **Corrections to your notes (section 3)**
> - "What **us** CloudFormation" → **is**. "a declarative way outline" → a declarative way **of outlining**.
> - "for any resources" / "Support all AWS resources" → **most** / **(almost) all**; custom resources fill the gaps.
> - Your Benefits list had no first heading: the slide's first benefit is **Infrastructure as code** (your "No resources are manually created" and "Change**s** to the infrastructure are reviewed through code" belong under it).
> - "automation deletion of **templates** at 5PM" (slide wording) → you delete and re-create the **stacks**; the template stays.
> - Infrastructure Composer: renamed from Application Composer (Oct 2024) and its standalone console ends **21 Dec 2026**.

## 4. CloudFormation service role

Source: [CloudFormation service role](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/using-iam-servicerole.html)

![The user has only cloudformation:* and iam:PassRole; CloudFormation passes the service role (s3:*Bucket) and creates the S3 bucket in the stack](diagrams/oth-03-cfn-service-role.drawio.svg)

- An **IAM role** that allows CloudFormation to **create / update / delete stack resources on your behalf**. `[Certain]`
- Gives users the ability to create / update / delete the stack resources **even if they don't have permissions** to work with the resources in the stack. `[Likely]` (slide wording; follows from the docs)
- **Use case:** `[Likely]`
  - You want to achieve the **least privilege** principle.
  - But you don't want to give the user all the required permissions to create the stack resources.
- The user must have **`iam:PassRole`** permissions. `[Certain]`
- Slide example: user has `cloudformation:*` + `iam:PassRole`; the service role has `s3:*Bucket`; CloudFormation creates the S3 bucket. `[Likely]`
- Docs details: `[Certain]`
  - **Without** a service role, CloudFormation uses a **temporary session generated from your user credentials**.
  - **With** one, CloudFormation **always uses that role for all operations on that stack**, and the role **can't be removed** after the stack is created.
  - Other users who may operate on the stack **can use the role even without `iam:PassRole`**, so guard who can update the stack.

> **Corrections to your notes (section 4)**
> - Right. Added the two docs warnings (the role sticks to the stack; other stack users can use it).

## 5. Amazon SES and Amazon Pinpoint

Source: [What is Amazon SES?](https://docs.aws.amazon.com/ses/latest/dg/Welcome.html) · [SES sandbox / production access](https://docs.aws.amazon.com/ses/latest/dg/request-production-access.html) · [SES dedicated IPs](https://docs.aws.amazon.com/ses/latest/dg/dedicated-ip.html) · [What is Amazon Pinpoint?](https://docs.aws.amazon.com/pinpoint/latest/userguide/welcome.html) · [Amazon Pinpoint end of support](https://docs.aws.amazon.com/pinpoint/latest/userguide/migrate.html)

![SES: application → APIs or SMTP → SES → users; Pinpoint: SMS / email / push to customers with stream events to SNS, Data Firehose, CloudWatch Logs; Pinpoint end-of-support timeline](diagrams/oth-04-ses-pinpoint.drawio.svg)

### Amazon Simple Email Service (Amazon SES)

- **Fully managed** service to **send emails** securely, globally and **at scale**. `[Certain]`
- Allows **inbound / outbound** emails. Docs: received mail can go to **S3**, trigger **Lambda**, or be published to **SNS**. `[Certain]`
- **Reputation dashboard, performance insights, anti-spam feedback.** `[Likely]` (docs today: Virtual Deliverability Manager)
- Provides **statistics** such as email **deliveries, bounces, feedback loop results, email opens**. `[Likely]` Docs: sending events can be published to **CloudWatch** or **Data Firehose**; bounces / complaints / deliveries to **SNS**. `[Certain]`
- Supports **DomainKeys Identified Mail (DKIM)** and **Sender Policy Framework (SPF)**. `[Certain]` DKIM (Easy DKIM on the docs page), `[Likely]` SPF
- **Flexible IP deployment: shared, dedicated, and customer-owned IPs.** `[Likely]` Docs: new accounts use **shared** IPs; **dedicated (standard)** = static IPs you request and warm up; **dedicated (managed)** = SES sets them up and scales them (not static). AWS recommends shared IPs unless you send large, regular, predictable volumes. `[Certain]`
- **Send emails** from your application using the **AWS Console, APIs, or SMTP**. `[Certain]`
- **Use cases:** **transactional, marketing and bulk** email communications. `[Likely]`
- **Sandbox** (docs, not in the course): new accounts can send only to **verified** addresses / domains, **200 messages per 24 h**, **1 message per second**, per Region, until you request production access (answer within 96 hours). `[Certain]`

### Amazon Pinpoint

- **Scalable 2-way (outbound / inbound) marketing communications** service. `[Likely]`
- Supports **email, SMS, push, voice, and in-app** messaging. `[Certain]`
- Ability to **segment and personalize** messages with the right content to customers. `[Certain]`
- Possibility to **receive replies**. `[Likely]`
- **Scales to billions of messages per day.** `[Likely]`
- **Use cases:** run **campaigns** by sending **marketing, bulk, transactional SMS** messages. `[Likely]`
- Slide: events such as `TEXT_SUCCESS`, `TEXT_DELIVERED` are streamed to **SNS, Kinesis Data Firehose, CloudWatch Logs**. `[Likely]`
- **Versus Amazon SNS or Amazon SES:** `[Likely]`
  - In **SNS & SES** you **manage each message's audience, content, and delivery schedule**.
  - In **Amazon Pinpoint**, you create **message templates, delivery schedules, highly-targeted segments, and full campaigns**.
- **Status (newer than the course):** `[Certain]`
  - **Q3 2024:** the SMS, voice, mobile push, OTP and phone-number-validate APIs were renamed **AWS End User Messaging** (APIs unchanged).
  - **20 May 2025:** Pinpoint stopped accepting new customers.
  - **30 Oct 2026:** **support ended**. Engagement features (endpoints, segments, campaigns, journeys, analytics) and the console are no longer accessible.
  - Still works: push, OTP and phone-number validation (all accounts); SMS, voice and email **sending** (existing customers); templates; `SendMessages`.
  - Where things went: campaigns + journeys → **Amazon Connect outbound campaigns** (+ Customer Profiles); SMS / voice → **AWS End User Messaging**; email → **SES** (deliverability dashboard → Virtual Deliverability Manager); event collection → **Kinesis**.

> **Corrections to your notes (section 5)**
> - "to **cutomer**" → **customer**. "In SNS & SES you **manged**" → **managed**.
> - Pinpoint: **support ended 30 Oct 2026**; know it for the exam, but in an interview say Amazon Connect / End User Messaging / SES.
> - SES: added the **sandbox** limits and the shared vs dedicated IP options from the docs.

## 6. Systems Manager: Session Manager and Run Command

Source: [Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html) · [Session logging](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging.html) · [Run Command](https://docs.aws.amazon.com/systems-manager/latest/userguide/run-command.html) · [Running commands at scale](https://docs.aws.amazon.com/systems-manager/latest/userguide/send-commands-multiple.html)

![Session Manager: user + IAM → Session Manager → EC2 / on-prem with SSM Agent, logs to S3 / CloudWatch Logs; Run Command: EventBridge trigger, documents, many instances, output to S3 / CloudWatch Logs, SNS status](diagrams/oth-05-ssm-session-run-command.drawio.svg)

### Systems Manager: SSM Session Manager

- Allows you to start a **secure shell** on your **EC2 and on-premises servers** (docs: also edge devices and VMs, browser or AWS CLI). `[Certain]`
- **No SSH access, bastion hosts, or SSH keys** needed. `[Certain]`
- **No port 22** needed (better security). Docs: "without the need to open inbound ports". `[Certain]`
- Supports **Linux, macOS, and Windows**. `[Certain]`
- Send **session log data to S3 or CloudWatch Logs** (optionally encrypted with your KMS key). `[Certain]`
- Docs extras: `[Certain]`
  - **IAM** decides who can start a session; **CloudTrail** records the API calls; EventBridge / SNS can notify on session start and end.
  - **Port forwarding** (redirect a port on the node to your laptop).
  - **Not logged:** sessions that connect through **port forwarding or SSH**.
  - Traffic uses TLS 1.2; a KMS key can add encryption on top.
  - "The Session Manager **legacy page** will be deprecated on **31 Dec 2026**": the console moved into the unified Systems Manager console. The capability continues.
- What the node needs: the **SSM Agent**, an **instance profile** with Systems Manager permissions (e.g. `AmazonSSMManagedInstanceCore`), and outbound HTTPS to the Systems Manager endpoints: through a NAT gateway / internet, or **VPC interface endpoints** (`ssm`, `ssmmessages`, `ec2messages`) in a private subnet. `[Likely]` (from the Systems Manager setup pages and practice; not on the pages above)

### Systems Manager: Run Command

- **Execute a document (= script)** or just **run a command**. `[Likely]`
- Run a command **across multiple instances** (using **resource groups**). Docs: target by **tags**, **resource groups** or **instance IDs**. `[Certain]`
- **No need for SSH.** `[Certain]`
- **Command output** can be shown in the **AWS Console**, sent to an **S3 bucket** or **CloudWatch Logs**. `[Likely]`
- Send **notifications to SNS** about command status (In progress, Success, Failed, …). `[Likely]`
- Integrated with **IAM & CloudTrail**. `[Certain]`
- Can be **invoked using EventBridge**. Docs: Run Command is both an EventBridge **event** type and a **target**. `[Certain]`
- Docs extras: **rate control**: `max-concurrency` (number or %, default **50**) and `max-errors` (default **0** = stop after the first error); command history kept **30 days**; **no additional cost on EC2**; use SecureString parameters, not plaintext secrets, in commands. `[Certain]`

> **Corrections to your notes (section 6)**
> - "Integrated with IAM & **CloudTrial**" → **CloudTrail**. "System Manager - run Command" → **Systems Manager – Run Command**.
> - Run Command across multiple instances: the slide adds **"(using resource groups)"**; docs: also tags and instance IDs.
> - Session Manager: added port forwarding, "SSH / port-forwarding sessions are not logged", and what a private instance needs (agent + role + endpoints).

## 7. Systems Manager: Patch Manager, Maintenance Windows, Automation

Source: [Patch Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/patch-manager.html) · [AWS-RunPatchBaseline](https://docs.aws.amazon.com/systems-manager/latest/userguide/patch-manager-aws-runpatchbaseline.html) · [Maintenance Windows](https://docs.aws.amazon.com/systems-manager/latest/userguide/maintenance-windows.html) · [State Manager vs Maintenance Windows](https://docs.aws.amazon.com/systems-manager/latest/userguide/state-manager-vs-maintenance-windows.html) · [Automation](https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-automation.html) · [Config remediation](https://docs.aws.amazon.com/config/latest/developerguide/remediation.html)

![Patch Manager via Maintenance Windows and Run Command (AWS-RunPatchBaseline); a maintenance window triggering Run Command every 24 h; Automation runbooks triggered by console, EventBridge, maintenance windows and Config remediation acting on EC2, EBS, AMI, RDS](diagrams/oth-06-ssm-patch-maintenance-automation.drawio.svg)

### Systems Manager: Patch Manager

- **Automates the process of patching managed instances.** `[Certain]`
- **OS updates, application updates, security updates.** `[Likely]`
- Supports **EC2 instances and on-premises servers**. `[Certain]`
- Supports **Linux, macOS, and Windows**. `[Certain]`
- Patch **on-demand** or **on a schedule** using **Maintenance Windows**. `[Certain]` (docs: also "Patch now" and Quick Setup)
- **Scan** instances and generate a **patch compliance report** (missing patches). `[Certain]`
- Docs extras: `[Certain]`
  - Runs the **`AWS-RunPatchBaseline`** document (Linux, macOS, Windows) with **Operation = Scan** (report only, no install, no reboot) or **Install** (install approved missing patches; reboots by default, `RebootOption = RebootIfNeeded`).
  - **Patch baselines** = rules for which patches are auto-approved (e.g. N days after release) plus approved / rejected lists. AWS recommends custom baselines.
  - **(Recommended) patch policy in Quick Setup**: one policy for every account and Region of an organization (or chosen OUs / accounts / Regions). A maintenance window covers **one Region in one account**.
  - Compliance reports can be exported as CSV to S3.

### Systems Manager: Maintenance Windows

- **Defines a schedule** for when to perform actions on your instances. `[Certain]`
- Example: **OS patching, updating drivers, installing software**, … `[Likely]`
- A Maintenance Window contains: `[Certain]`
  - **Schedule**
  - **Duration**
  - **Set of registered instances** (targets)
  - **Set of registered tasks**
- Slide: maintenance window → **trigger every 24 hours** → Run Command → update EC2 instances (SSM Agent). `[Likely]`
- Docs extras: **four task types**: Run Command, Automation, Lambda, Step Functions (standard workflows only); tasks have priorities; windows have a **cutoff** and don't start tasks outside the window. **State Manager** is the choice to keep nodes in a consistent state continuously; maintenance windows for **time-sensitive, high-priority work like patching**. `[Certain]`

### Systems Manager: Automation

- **Simplifies common maintenance and deployment tasks** of EC2 instances and other AWS resources (docs: also remediation, for EC2, RDS, Redshift, S3…). `[Certain]`
- Examples: **restart instances, create an AMI, EBS snapshot**. `[Certain]` restart + AMI, `[Likely]` snapshot
- **Automation runbook** = **SSM documents** (type Automation, YAML or JSON) that define actions performed on your EC2 instances or AWS resources (**pre-defined or custom**, e.g. `AWS-RestartEC2Instance`, `AWS-UpdateLinuxAmi`). `[Certain]`
- Can be triggered: `[Certain]`
  - **Manually** using the AWS Console, AWS CLI or SDK
  - **Amazon EventBridge** (Automation is an EventBridge target)
  - **On a schedule** using **Maintenance Windows**
  - By **AWS Config** for rules **remediation** (docs: "AWS Config applies remediation using AWS Systems Manager Automation documents")
- Docs: **100 automations** can run at the same time per account (queue 5,000). `[Certain]`

> **Corrections to your notes (section 7)**
> - Patch Manager: "patching **manged** instances" → **managed**.
> - Maintenance Windows: "updating **drives**" → **drivers**.
> - Automation runbooks: the slide adds "**(pre-defined or custom)**".
> - Your Patch Manager slide diagram shows the document name; the correct name is **`AWS-RunPatchBaseline`** (the PDF text shows it as "AWS-RunBatchBaseline").
> - Added from the docs: Scan vs Install, patch baselines, Quick Setup patch policies, the four maintenance-window task types, State Manager vs maintenance windows.

## 8. Cost Explorer, Cost Anomaly Detection, Instance Scheduler

Source: [Cost Explorer: multi-year and granular data](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-configuring-data.html) · [Cost Explorer: modifying your chart (forecast)](https://docs.aws.amazon.com/cost-management/latest/userguide/ce-modify.html) · [18-month forecasting (AWS blog, 19 Nov 2025)](https://aws.amazon.com/blogs/aws-cloud-financial-management/introducing-18-month-forecasting-and-explainable-ai-insights-in-aws-cost-explorer/) · [Cost Explorer pricing](https://aws.amazon.com/aws-cost-management/aws-cost-explorer/pricing/) · [Cost Anomaly Detection: getting started](https://docs.aws.amazon.com/cost-management/latest/userguide/getting-started-ad.html) · [Managing Cost Anomaly Detection](https://docs.aws.amazon.com/cost-management/latest/userguide/manage-ad.html) · [Instance Scheduler on AWS](https://aws.amazon.com/solutions/implementations/instance-scheduler-on-aws/)

![Cost Explorer with its docs numbers; Cost Anomaly Detection flow: create monitor, ML learns spend, alert, root cause; Instance Scheduler on AWS: EventBridge + Lambda + DynamoDB stop / start EC2, ASG, RDS](diagrams/oth-07-cost-explorer-anomaly-detection.drawio.svg)

### Cost Explorer

- **Visualize, understand, and manage** your AWS **costs and usage over time**. `[Likely]`
- Create **custom reports** that analyze cost and usage data. `[Likely]`
- Analyze your data **at a high level**: total costs and usage **across all accounts**. `[Likely]`
- Or **monthly, hourly, resource-level** granularity. `[Certain]` Docs: **hourly** data and **daily resource-level** data cover only the **past 14 days** and must be enabled (management account); hourly resource-level only for **EC2 instances**; changes take up to 48 h. `[Certain]`
- Choose an optimal **Savings Plan** (to lower prices on your bill); slide: Savings Plans are the **alternative to Reserved Instances**. `[Likely]`
- **Forecast usage up to 18 months** based on previous usage. `[Certain]` Docs: forecast options **+1M** (daily), **+3M**, **+18M** (monthly granularity); no forecast for grouped charts. 18 months arrived **19 Nov 2025** (before: 12), trained on up to **38 months** of history if you opt in to multi-year data.
- Docs extras: **multi-year data up to 38 months** at monthly granularity (opt in). Price: console free; **API $0.01 per request**; hourly granularity **$0.01 per 1,000 usage records** per month. `[Certain]`

### AWS Cost Anomaly Detection

- **Continuously monitor** your cost and usage using **ML** to detect **unusual spends**. `[Certain]`
- It **learns your unique, historic spend patterns** to detect **one-time cost spikes and/or continuous cost increases** (**you don't need to define thresholds**). `[Likely]` (docs: alert thresholds exist for notifications, absolute or %, optional)
- **Monitor** AWS **services, member accounts, cost allocation tags, or cost categories**. `[Certain]` Docs: linked-account, tag and cost-category monitors only in the **management account**; AWS-managed monitors track the top 5,000 values.
- Sends you the anomaly detection report with **root-cause analysis**. `[Certain]` Docs: ranked by dollar impact across **service, account, Region, usage type**.
- Get notified with **individual alerts** or a **daily / weekly summary** (using **SNS**). `[Certain]` Docs: individual alerts need an SNS topic (can reach Slack / Chime); daily summary = top 10 by email at 00:00 UTC; weekly summary email.
- Docs timing: runs **about 3 times a day**; Cost Explorer data can be up to 24 h behind; a new monitor needs ~**24 h**; a new service needs **10 days** of history. `[Certain]`

### Instance Scheduler on AWS (course slide, missing from your notes)

- **AWS Solution** deployed through **CloudFormation** (**not a service**). `[Certain]`
- **Automatically start / stop** your AWS services to **reduce costs** (course: **up to 70%**; the AWS page only says "significant cost savings"). `[Likely]` percentage
- Example: **stop the company's EC2 instances outside business hours**. `[Likely]`
- Supports **EC2 instances, EC2 Auto Scaling groups, and RDS instances**. `[Certain]`
- **Schedules are managed in a DynamoDB table**. `[Certain]`
- Uses **resources' tags and Lambda** to stop / start instances (EventBridge rules trigger it). `[Certain]`
- Supports **cross-account and cross-Region** resources (also AWS Organizations mode). `[Certain]`

> **Corrections to your notes (section 8)**
> - Cost Explorer "forecast up to 18 months": correct **since 19 Nov 2025**; hourly / resource-level data covers only **14 days**.
> - Cost Anomaly Detection "Monitor AWS services. **member account cost allocation tags**" → AWS services, **member accounts, cost allocation tags, or cost categories** (four separate monitor types).
> - Added the slide's "**(you don't need to define thresholds)**" and "**(using SNS)**".
> - Instance Scheduler on AWS slide was missing: added.

## 9. AWS Outposts

Source: [What is AWS Outposts? (first-generation racks)](https://docs.aws.amazon.com/outposts/latest/userguide/what-is-outposts.html) · [Second-generation Outposts racks](https://docs.aws.amazon.com/outposts/latest/network-userguide/what-is-outposts.html)

![AWS Cloud (parent Region) linked by the service link to Outposts racks in the corporate data center; benefits and the services that run on Outposts](diagrams/oth-08-outposts.drawio.svg)

- **Hybrid cloud:** businesses that keep an **on-premises infrastructure alongside a cloud infrastructure**. `[Likely]`
- Therefore, **two ways** of dealing with IT systems: `[Likely]`
  - One for the **AWS cloud** (using the AWS console, CLI, and AWS APIs).
  - One for their **on-premises infrastructure**.
- **AWS Outposts are "server racks"** that offer the **same AWS infrastructure, services, APIs & tools** to build your own applications **on-premises just as in the cloud**. `[Certain]`
- **AWS will set up and manage "Outposts racks"** within your on-premises infrastructure, and you can start leveraging AWS services on-premises. `[Certain]` (docs: AWS "operates, monitors, and manages this capacity"; rack price includes delivery, installation, maintenance)
- **You are responsible for the Outposts rack physical security.** `[Likely]` Docs: your site must meet the **facility, networking and power** requirements. `[Certain]`
- **Benefits:** `[Likely]`
  - **Low-latency** access to on-premises systems
  - **Local data processing**
  - **Data residency**
  - **Easier migration** from on-premises to the cloud
  - **Fully managed** service
- **Some services that work on Outposts** (slide): EC2, EBS, S3, EKS, ECS, RDS, EMR. Docs (racks): EC2, ECS, EKS nodes, EBS, **S3 on Outposts**, RDS, ElastiCache, EMR, ALB, Route 53, VPC subnets, IoT Greengrass. `[Certain]`
- Docs extras: `[Certain]`
  - Form factors: **42U rack**; 1U / 2U **Outposts servers** (**sales discontinued**; customers moved to racks).
  - **Service link** = the network route between the Outpost and its **parent Region** (it is managed from the Region).
  - **Second-generation racks**: faster processing, more memory and bandwidth; single-rack (no scale-out, no S3) or multi-rack configurations; newer instance types (M7i / C7i / R7i and later).

> **Corrections to your notes (section 9)**
> - "two **wats**" → **ways**. "migration **form** on-premises" → **from**.
> - Added the slide's **services that work on Outposts** list (missing from your notes).
> - Physical security is yours, and so are the site's **power and network** (docs).
> - Newer than the course: Outposts **servers no longer sold**; second-generation racks.

## 10. AWS Batch and Batch vs Lambda

Source: [What is AWS Batch?](https://docs.aws.amazon.com/batch/latest/userguide/what-is-batch.html) · [Batch components](https://docs.aws.amazon.com/batch/latest/userguide/batch_components.html) · [Job timeouts](https://docs.aws.amazon.com/batch/latest/userguide/job_timeouts.html) · [Multi-node parallel jobs](https://docs.aws.amazon.com/batch/latest/userguide/multi-node-parallel-jobs.html) · [Batch pricing](https://aws.amazon.com/batch/pricing/) · [Lambda quotas](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html)

![S3 new object triggers a Batch job running a Docker image on EC2 / Spot in ECS, writing the processed object to S3; the Batch vs Lambda table](diagrams/oth-09-batch-vs-lambda.drawio.svg)

### AWS Batch

- **Fully managed batch processing at any scale.** `[Certain]`
- Efficiently run **100,000s of computing batch jobs** on AWS. `[Likely]`
- A **"batch" job** is a job with a **start and an end** (opposed to continuous). `[Likely]`
- Batch will **dynamically launch EC2 instances or Spot Instances**. `[Certain]`
- AWS Batch **provisions the right amount of compute / memory**. `[Certain]`
- You **submit or schedule** batch jobs and AWS Batch does the rest! `[Likely]`
- Batch jobs are **defined as Docker images** and run on **ECS, EKS, Fargate**. `[Certain]`
- Helpful for **cost optimizations** and focusing less on the infrastructure. `[Likely]` Docs: **no additional charge** for AWS Batch: you pay for the EC2 / Fargate used (Spot, RIs, Savings Plans apply). `[Certain]`
- Slide example: new object in **S3** → **trigger** → **AWS Batch** runs the job in **ECS** on an **EC2 / Spot instance** → **insert** the processed object into **S3**. `[Likely]`
- Docs building blocks: **compute environment** (managed: EC2, Spot, Fargate, ECS Managed Instances; or unmanaged), **job queue** (with priority, mapped to compute environments), **job definition** (blueprint: image, vCPU / memory, IAM role). `[Certain]`
- **Multi-node parallel jobs**: one job spans **several EC2 instances** (MPI, distributed GPU training); course: HPC section. `[Certain]`

### Batch vs Lambda

| | Lambda | Batch |
|---|---|---|
| Time | **time limit** (course 15 min; **docs 30 min**) | **no time limit** (no timeout unless you set one, minimum 60 s; Fargate jobs ≤ 14 days) |
| Runtime | **limited runtimes** (plus customer-managed runtimes / container images ≤ 10 GB) | **any runtime** as long as it's packaged as a **Docker image** |
| Disk | **limited temporary disk space** (`/tmp` 512 MB to 10,240 MB) | relies on **EBS / instance store** for disk space |
| Infrastructure | **serverless** | relies on **EC2** (can be managed by AWS), or Fargate |

`[Certain]` docs numbers; `[Likely]` the course wording.

> **Corrections to your notes (section 10)**
> - "Batch jobs are **define** as Docker images" → **defined**. "Rel**y** on EBS" → relies.
> - Lambda time limit: the course's 15 minutes is out of date: **30 minutes (1,800 s)** today (see [sheet 14](14-serverless.md)).
> - "No time limit" for Batch: right; precise docs wording: no job timeout by default, and no maximum if you set one (Fargate jobs run at most 14 days).
> - Added: no extra charge for Batch, compute environment / job queue / job definition, multi-node parallel jobs.

## 11. Amazon AppFlow and AWS Amplify

Source: [What is Amazon AppFlow?](https://docs.aws.amazon.com/appflow/latest/userguide/what-is-appflow.html) · [AWS Amplify (new, "Gen 3")](https://docs.aws.amazon.com/amplify/latest/userguide/welcome.html) · [Amplify Hosting](https://docs.aws.amazon.com/amplify/hosting/userguide/welcome.html)

![AppFlow: SaaS sources (Salesforce, SAP, Zendesk, Slack, ServiceNow) through AppFlow over the internet or PrivateLink to S3, Redshift, EventBridge, Snowflake, Salesforce; Amplify: Git → frontend → Amplify Console → CloudFront, frontend connected to an Amplify backend of S3, Cognito, AppSync, API Gateway, Lambda, DynamoDB, Lex, SageMaker](diagrams/oth-10-appflow-amplify.drawio.svg)

### Amazon AppFlow

- **Fully managed integration service** that enables you to **securely transfer data between Software-as-a-Service (SaaS) applications and AWS**. `[Certain]`
- **Sources:** **Salesforce, SAP, Zendesk, Slack, and ServiceNow**. `[Certain]` Salesforce, Zendesk, Slack, ServiceNow (also Marketo) on the docs page; `[Likely]` SAP
- **Destinations:** AWS services like **Amazon S3, Amazon Redshift**, or non-AWS such as **Snowflake and Salesforce**. `[Certain]` Docs also: **EventBridge** (receives Salesforce events).
- **Frequency:** **on a schedule, in response to events, or on demand**. `[Certain]` (docs: on demand / schedule, and flows triggered by new Salesforce records)
- **Data transformation** capabilities like **filtering and validation**. `[Likely]`
- **Encrypted** over the **public internet** or **privately over AWS PrivateLink**. `[Certain]`
- **Don't spend time writing the integrations** and leverage APIs immediately. `[Likely]`
- Docs: **custom connectors** via the Custom Connector SDK (Python, Java). `[Certain]`

### AWS Amplify: web and mobile applications

- A **set of tools and services** that helps you **develop and deploy scalable full-stack web and mobile applications**. `[Certain]`
- **Authentication, Storage, API (REST, GraphQL), CI/CD, PubSub, Analytics, AI/ML Predictions, Monitoring**, … `[Likely]`
- Connect your source code from **GitHub, AWS CodeCommit, Bitbucket, GitLab**, or **upload directly**. `[Certain]` (Amplify Hosting guide)
- Slide diagram: **Frontend** → connect frontend to backend using **Amplify Frontend Libraries**; configure the backend using the **Amplify CLI** (S3, Cognito, AppSync, API Gateway, Lambda, DynamoDB, Lex, SageMaker…); build & deploy using the **Amplify Console** → **CloudFront**. `[Likely]`
- Newer than the course: `[Certain]`
  - **Amplify Gen 2** = TypeScript, code-first; Gen 1 = Amplify CLI + Amplify Studio.
  - The docs now open with "**the new AWS Amplify (Gen 3)**": builds, hosts and scales your web app, with a managed Postgres database, sign-in and a Data API; Git deploys from **GitHub or GitLab only** ("You can't connect other Git hosts, such as Bitbucket"), otherwise deploy from your machine with the CLI. SSR / ISR, custom domains.

> **Corrections to your notes (section 11)**
> - AppFlow: "non AWS **such** Snowflake" → **such as** Snowflake.
> - Amplify: "A set of tools services" → tools **and** services; "AI/ML **predications**" → **predictions**; API = **REST and GraphQL** (slide).
> - Amplify: the new generation connects **GitHub or GitLab only**; your Bitbucket / CodeCommit line is still true for Amplify Hosting.

## 12. SAA exam traps

1. **CloudFormation service role**: the user needs **`iam:PassRole`** (and `cloudformation:*`), not the resource permissions. The role, not the user, creates the resources.
2. **Custom resources** = Lambda or SNS behind a service token, for things CloudFormation doesn't support. Not "write a CLI script".
3. **SES vs SNS vs Pinpoint**: email → SES; pub/sub fan-out → SNS; campaigns with segments, templates and schedules → Pinpoint.
4. **Session Manager** removes the **bastion host, SSH keys and port 22**. If the instance is in a private subnet with no NAT, it still needs **VPC interface endpoints** for SSM.
5. **Run Command vs Automation**: Run Command runs a script **inside the OS** of many nodes; Automation runs **multi-step runbooks** that can also call AWS APIs (create AMI, snapshot, restart).
6. **Patch Manager needs a schedule** → Maintenance Window. **Compliance report** = Patch Manager scan.
7. **Config non-compliant → fix automatically** = Config remediation with an **SSM Automation** document.
8. **Cost Anomaly Detection** (ML, no thresholds) vs **Budgets** (fixed threshold) vs **Cost Explorer** (analysis, forecast, Savings Plan advice).
9. **Cost Explorer** hourly / resource-level data = **last 14 days only**; forecast up to **18 months** (monthly).
10. **Outposts** = AWS hardware **in your data center**, managed by AWS, physical security yours. **Local Zones** = AWS-run edge in a city. **EKS / ECS Anywhere** = your own hardware.
11. **Batch vs Lambda**: anything longer than Lambda's limit, needing big disk or any runtime → **Batch**. Cheapest batch → **Batch on Spot**.
12. **AppFlow** = SaaS ⇄ AWS data. Not DataSync (files / NFS / SMB), not DMS (databases), not Glue (ETL inside AWS).
13. **Amplify** = full-stack web / mobile with Git CI/CD and hosting. Static site only, no backend → S3 + CloudFront also works.
14. **Instance Scheduler on AWS** is a **solution** (CloudFormation template), not a service you enable in the console.

## Corrections to your notes (all in one place)

| # | Your note | Correct | Section |
|---|---|---|---|
| 1 | "What us CloudFormation", "a declarative way outline" | What **is** CloudFormation; a declarative way **of outlining** | [3](#3-cloudformation) |
| 2 | "for any resources", "Support all AWS resources" | **most** / **(almost) all**; custom resources (Lambda / SNS) for the rest | [3](#3-cloudformation) |
| 3 | Benefits list without its first heading; "Change to the infrastructure" | first benefit = **Infrastructure as code**; **Changes** | [3](#3-cloudformation) |
| 4 | "automation deletion of templates at 5PM" | delete / re-create the **stacks** (the template stays) | [3](#3-cloudformation) |
| 5 | CloudFormation + Infrastructure Composer | renamed from Application Composer (4 Oct 2024); standalone console **ends 21 Dec 2026**; CloudFormation console → template studio | [3](#3-cloudformation) |
| 6 | Service role (no warnings) | role used for **all** later stack operations, can't be removed; other stack users can use it | [4](#4-cloudformation-service-role) |
| 7 | SES (no sandbox) | sandbox: verified recipients only, 200 / 24 h, 1 / s; shared vs dedicated (standard / managed) IPs | [5](#5-amazon-ses-and-amazon-pinpoint) |
| 8 | "cutomer", "you manged" | customer; managed | [5](#5-amazon-ses-and-amazon-pinpoint) |
| 9 | Amazon Pinpoint (no status) | **support ended 30 Oct 2026**; closed to new 20 May 2025; → End User Messaging, Amazon Connect, SES | [5](#5-amazon-ses-and-amazon-pinpoint) |
| 10 | "System Manager -run Command", "CloudTrial" | Systems Manager – Run Command; **CloudTrail** | [6](#6-systems-manager-session-manager-and-run-command) |
| 11 | "Run command across multiple instances" | + "(using resource groups)"; docs: tags, resource groups, IDs; rate control | [6](#6-systems-manager-session-manager-and-run-command) |
| 12 | Session Manager logs | sessions over **port forwarding or SSH are not logged** | [6](#6-systems-manager-session-manager-and-run-command) |
| 13 | "patching manged instances" | managed; `AWS-RunPatchBaseline` Scan / Install, baselines, Quick Setup patch policies | [7](#7-systems-manager-patch-manager-maintenance-windows-automation) |
| 14 | "updating drives" | updating **drivers** | [7](#7-systems-manager-patch-manager-maintenance-windows-automation) |
| 15 | Automation runbook | + "(pre-defined or custom)"; YAML / JSON; 100 concurrent | [7](#7-systems-manager-patch-manager-maintenance-windows-automation) |
| 16 | Cost Explorer "forecast up to 18 months" | since **19 Nov 2025** (was 12); hourly / resource-level only **14 days** | [8](#8-cost-explorer-cost-anomaly-detection-instance-scheduler) |
| 17 | "Monitor AWS services. member account cost allocation tags, or cost categories" | services, **member accounts**, **cost allocation tags**, cost categories; + "(no thresholds)", "(using SNS)" | [8](#8-cost-explorer-cost-anomaly-detection-instance-scheduler) |
| 18 | (Instance Scheduler on AWS missing) | added: Solution via CloudFormation, EC2 / ASG / RDS, DynamoDB schedules, tags + Lambda, cross-account / Region | [8](#8-cost-explorer-cost-anomaly-detection-instance-scheduler) |
| 19 | "two wats", "migration form on-premises" | ways; from | [9](#9-aws-outposts) |
| 20 | Outposts: physical security; no services list | + site **power and network** (docs); services list added; **Outposts servers sales discontinued**; 2nd-gen racks | [9](#9-aws-outposts) |
| 21 | "Batch jobs are define as Docker images", "rely on EBS" | defined; relies | [10](#10-aws-batch-and-batch-vs-lambda) |
| 22 | Lambda "time limit" (course: 15 min) | **30 min (1,800 s)** in the docs; `/tmp` up to 10 GB | [10](#10-aws-batch-and-batch-vs-lambda) |
| 23 | AppFlow "non AWS such Snowflake" | such as Snowflake | [11](#11-amazon-appflow-and-aws-amplify) |
| 24 | Amplify "tools services", "predications", "API" | tools **and** services; **predictions**; API (REST, GraphQL) | [11](#11-amazon-appflow-and-aws-amplify) |
| 25 | Amplify Git providers | new Amplify ("Gen 3"): **GitHub / GitLab only**; Bitbucket + CodeCommit still in Amplify Hosting | [11](#11-amazon-appflow-and-aws-amplify) |

## Interview questions

**1. You use Terraform. Why might a team pick CloudFormation instead, and how does a CloudFormation service role help?**
<details><summary>Answer</summary>

CloudFormation is AWS-native: no state file to store or lock (AWS keeps the stack state), automatic rollback when a resource fails, StackSets to roll the same stack out to many accounts and Regions, drift detection, and it's free for AWS resources. Terraform wins for multi-cloud and has a bigger module ecosystem. The service role is a least-privilege trick: developers get `cloudformation:*` and `iam:PassRole` on one role; the role holds the real permissions (say, S3 and EC2), so people can deploy approved stacks without being able to create resources by hand. Caveat: once a stack has a role, anyone who can update that stack uses it.
</details>

**2. How would you get rid of the bastion host for a private EC2 fleet?**
<details><summary>Answer</summary>

Use SSM Session Manager. Each instance runs the SSM Agent and has an instance profile with `AmazonSSMManagedInstanceCore`. In private subnets without a NAT, add VPC interface endpoints for `ssm`, `ssmmessages` and `ec2messages`. Then close port 22 in the security groups, delete the bastion and the SSH keys. Access is controlled with IAM (who can start a session on which instances, by tag), API calls go to CloudTrail, and session output goes to S3 or CloudWatch Logs. If someone needs a database tunnel, use Session Manager port forwarding instead of SSH (remember those sessions aren't logged).
</details>

**3. How do you patch 300 Linux and Windows servers, some on-prem, and prove compliance?**
<details><summary>Answer</summary>

Patch Manager. Register the on-prem servers as hybrid managed nodes, define patch baselines per OS (e.g. security patches auto-approved after 7 days), group servers with tags (patch groups), and run `AWS-RunPatchBaseline` with Install in a maintenance window, say Sunday 2-4 AM with a cutoff, rolling by tag with a concurrency and error limit. A daily Scan keeps the compliance view current, and I export the compliance report to S3 for audit. For a whole organization, a Quick Setup patch policy covers all accounts and Regions in one place.
</details>

**4. Cost Explorer, Budgets, Cost Anomaly Detection: when do you use each?**
<details><summary>Answer</summary>

Cost Explorer to investigate: cost by service, account, tag, usage type, monthly or daily (hourly / resource-level for the last 14 days if enabled), forecasts up to 18 months, and Savings Plan / RI recommendations. Budgets for known limits: "alert or act when this account passes $5,000 or the forecast passes 80%". Cost Anomaly Detection for the surprises you didn't predict: ML learns normal spend per service / account / tag and alerts with a root cause (say a NAT gateway data-transfer spike in one Region). I use all three: Budgets as guardrails, Anomaly Detection as an early warning, Cost Explorer to find the cause and right-size.
</details>

**5. A nightly job processes 50 GB of files and runs 3 hours. Lambda or Batch?**
<details><summary>Answer</summary>

Batch. Lambda stops at 30 minutes and has at most 10 GB of `/tmp`. With Batch I package the job as a Docker image, create a managed compute environment (Spot for cost, On-Demand as a fallback queue), a job queue and a job definition, and trigger it from EventBridge Scheduler or from S3 events. Batch scales the instances up for the run and down to zero after, and there's no extra charge beyond the EC2 or Fargate used. If the work can be split, array jobs run the files in parallel.
</details>

**6. The business wants to send order emails and marketing SMS. What do you use today?**
<details><summary>Answer</summary>

Order emails: SES, with a verified domain, DKIM and SPF set up, production access requested (new accounts are in the sandbox), and bounce / complaint events sent to SNS so we suppress bad addresses. Marketing SMS: the exam answer is Pinpoint, but Pinpoint support ended on 30 Oct 2026, so I'd use AWS End User Messaging for SMS and Amazon Connect outbound campaigns if they need segments, journeys and campaigns. SNS is fine for simple SMS alerts, not for marketing.
</details>

**7. When would you choose Outposts over just running in an AWS Region?**
<details><summary>Answer</summary>

When something must stay on-premises: single-digit-millisecond latency to factory or hospital systems, data that legally can't leave the country or the building, or local processing of large data before sending results to the cloud. Outposts gives the same EC2, EBS, ECS / EKS, RDS and S3 APIs on AWS-managed racks in our data center, managed from the parent Region over the service link. We still own the floor space, power, network and physical security, and it's a multi-year commitment, so if a nearby Local Zone meets the latency need, that's simpler.
</details>

**8. How would you move Salesforce data into your data lake every hour without writing code?**
<details><summary>Answer</summary>

Amazon AppFlow: a flow with Salesforce as the source and S3 as the destination, on an hourly schedule (or event-driven on new records), with field mapping and filters, data encrypted at rest and in transit, and PrivateLink if Salesforce traffic must not cross the internet. Partition the output in S3 and register it in the Glue Data Catalog so Athena or Redshift can query it.
</details>

## From-memory drill

Say or type the answer before you open it.

**1. What is CloudFormation? Five benefits from the course.**
<details><summary>Answer</summary>

A declarative way of outlining AWS infrastructure in a template; CloudFormation creates the stack in the right order with the exact configuration. Benefits: infrastructure as code (no manual resources, changes reviewed as code); cost (stack tags, estimate from the template, delete Dev stacks at 5 PM / re-create at 8 AM); productivity (destroy / re-create on the fly, automatic diagrams, declarative); don't re-invent the wheel (existing templates, docs); supports (almost) all resources (+ custom resources).
</details>

**2. Service role: what it is, why, what the user needs, two docs warnings.**
<details><summary>Answer</summary>

IAM role CloudFormation uses to create / update / delete stack resources on your behalf → least privilege: users deploy stacks without the resource permissions. User needs `iam:PassRole` (+ `cloudformation:*`). Warnings: the role is used for all later stack operations and can't be removed; other users who can act on the stack can use it.
</details>

**3. Infrastructure Composer: old name, end-of-support date, replacement.**
<details><summary>Answer</summary>

Application Composer (renamed 4 Oct 2024). Closed to new customers 29 Oct 2026; standalone console ends 21 Dec 2026. Replacement: AWS Toolkit for VS Code visual editor; CloudFormation console template studio.
</details>

**4. SES: six features. Sandbox limits.**
<details><summary>Answer</summary>

Send + receive email at scale; reputation dashboard / performance insights / anti-spam feedback; stats (deliveries, bounces, feedback loop, opens); DKIM + SPF; shared, dedicated, customer-owned IPs; console / API / SMTP; transactional, marketing, bulk. Sandbox: verified recipients only, 200 messages / 24 h, 1 / s, per Region.
</details>

**5. Pinpoint vs SNS / SES. What happened to Pinpoint and where did each part go?**
<details><summary>Answer</summary>

SNS / SES: you manage each message's audience, content, schedule. Pinpoint: templates, delivery schedules, targeted segments, full campaigns; email, SMS, push, voice, in-app; replies. Closed to new 20 May 2025; support ended 30 Oct 2026. SMS / voice / push → AWS End User Messaging; campaigns / journeys → Amazon Connect outbound campaigns; email → SES; events → Kinesis.
</details>

**6. Session Manager: five facts. What does a private instance need? What isn't logged?**
<details><summary>Answer</summary>

Secure shell on EC2 + on-prem; no SSH / bastion / keys; no port 22; Linux, macOS, Windows; logs → S3 / CloudWatch Logs. Needs SSM Agent, instance profile (AmazonSSMManagedInstanceCore), and NAT or interface endpoints ssm / ssmmessages / ec2messages. Port-forwarding and SSH sessions are not logged.
</details>

**7. Run Command: seven facts from the course + rate control defaults.**
<details><summary>Answer</summary>

Execute a document (= script) or a command; across multiple instances (resource groups; also tags, IDs); no SSH; output to console, S3, CloudWatch Logs; SNS status notifications; IAM + CloudTrail; invoked by EventBridge. Max concurrency default 50, max errors default 0.
</details>

**8. Patch Manager: what it patches, where, how, and the document name with its two operations.**
<details><summary>Answer</summary>

OS, application, security updates; EC2 + on-prem; Linux, macOS, Windows; on demand or via Maintenance Windows; scan → compliance report. `AWS-RunPatchBaseline`: Scan (report only) or Install (installs approved patches, reboots if needed).
</details>

**9. Maintenance Window: the four contents. The four task types.**
<details><summary>Answer</summary>

Schedule, duration, registered instances (targets), registered tasks (+ cutoff). Run Command, Automation, Lambda, Step Functions.
</details>

**10. SSM Automation: examples, what a runbook is, four triggers.**
<details><summary>Answer</summary>

Restart instances, create an AMI, EBS snapshot. Runbook = SSM Automation document (YAML / JSON), pre-defined or custom. Triggers: console / CLI / SDK; EventBridge; Maintenance Windows; AWS Config remediation.
</details>

**11. Cost Explorer: six facts with the docs numbers.**
<details><summary>Answer</summary>

Visualise / manage cost + usage over time; custom reports; high level across all accounts; monthly, hourly, resource-level (hourly / resource-level last 14 days, opt in); Savings Plan recommendations (alternative to RIs); forecast up to 18 months (since 19 Nov 2025, monthly). History up to 38 months with multi-year opt-in. API $0.01 per request.
</details>

**12. Cost Anomaly Detection: how it detects, four monitor types, how you get alerts.**
<details><summary>Answer</summary>

ML learns historic spend; one-time spikes and continuous increases; no thresholds needed. Monitors: AWS services, member accounts, cost allocation tags, cost categories. Root-cause analysis. Individual alerts via SNS, or daily / weekly summary emails.
</details>

**13. Instance Scheduler on AWS: what kind of thing it is, what it stops, how.**
<details><summary>Answer</summary>

An AWS Solution deployed with CloudFormation (not a service). Stops / starts EC2, EC2 Auto Scaling groups, RDS (course: up to 70% savings). Schedules in DynamoDB; tags + Lambda (EventBridge); cross-account, cross-Region.
</details>

**14. Outposts: what, who manages, who secures, five benefits, status change.**
<details><summary>Answer</summary>

AWS server racks in your data center with the same infrastructure, services, APIs, tools. AWS sets up and manages them; you handle physical security (+ site power, network). Benefits: low latency to on-prem systems, local data processing, data residency, easier migration, fully managed. 1U / 2U Outposts servers no longer sold; second-generation racks.
</details>

**15. Batch: eight facts. Batch vs Lambda in four rows.**
<details><summary>Answer</summary>

Fully managed batch at any scale; 100,000s of jobs; job = start and end; launches EC2 / Spot; right compute / memory; submit or schedule; Docker images on ECS / EKS / Fargate; cost optimisation, no extra charge. Lambda: time limit (30 min docs), limited runtimes, limited /tmp (≤ 10 GB), serverless. Batch: no time limit, any runtime in Docker, EBS / instance store, EC2 (managed) or Fargate.
</details>

**16. AppFlow: sources, destinations, frequency, transformation, network.**
<details><summary>Answer</summary>

Sources: Salesforce, SAP, Zendesk, Slack, ServiceNow. Destinations: S3, Redshift, Snowflake, Salesforce (+ EventBridge). On a schedule, on events, on demand. Filtering, validation. Encrypted over the internet or privately over PrivateLink.
</details>

**17. Amplify: what it is, features, Git sources, and the new-generation change.**
<details><summary>Answer</summary>

Tools + services to develop and deploy full-stack web and mobile apps. Auth, storage, API (REST, GraphQL), CI/CD, PubSub, analytics, AI/ML predictions, monitoring. GitHub, CodeCommit, Bitbucket, GitLab, or upload. New Amplify ("Gen 3"): GitHub / GitLab only, or CLI deploy; Gen 2 = TypeScript code-first.
</details>

## 30-second spoken answer

"This section is the 'one question each' services. CloudFormation is declarative infrastructure as code: a template becomes a stack built in the right order, and a service role plus iam:PassRole lets people deploy without holding the resource permissions. For email I use SES; Pinpoint was the campaign tool but its support ended in October 2026, so campaigns now go to Amazon Connect and SMS to End User Messaging. Systems Manager replaces SSH and bastions: Session Manager for shells, Run Command for fleet scripts, Patch Manager in maintenance windows for patching and compliance, and Automation runbooks for fixes, including Config remediation. For cost, Cost Explorer analyses and forecasts, Anomaly Detection alerts on surprises with ML. Outposts puts AWS racks on-premises, Batch runs long containerised jobs that Lambda can't, AppFlow moves SaaS data like Salesforce into S3 or Redshift without code, and Amplify gives front-end teams auth, APIs, hosting and CI/CD."
