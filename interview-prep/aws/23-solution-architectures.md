# Solution Architectures cheat sheet: event processing (Lambda, SNS, SQS, fan-out, S3 events, EventBridge, API Gateway → Kinesis), caching strategies, blocking an IP address, High Performance Computing (HPC: data transfer, compute, enhanced networking, EFA, storage, Batch, ParallelCluster), highly available EC2, plus five extra worked architectures (course section "More Solution Architectures")

![More Solution Architectures on one page: event processing, caching strategies, blocking an IP address, HPC, highly available EC2, and the five extra worked examples](diagrams/sa-01-solution-architectures-landscape.drawio.svg)

**What you learned (course section "More Solution Architectures"):** Lambda, SNS and SQS retry patterns, the fan-out pattern, S3 event notifications (direct and through EventBridge), intercepting API calls with EventBridge, API Gateway → Kinesis, caching strategies, five ways to block an IP address, High Performance Computing (data management and transfer, compute and networking, storage, automation and orchestration), and three ways to make a single EC2 instance highly available.

**Related sheets:** placement groups and ENIs in [sheet 04 EC2 Associate](04-ec2-associate.md); EBS, instance store and EFS in [sheet 05 EC2 Instance Storage](05-ec2-instance-storage.md); ALB, NLB and Auto Scaling in [sheet 06 ELB & ASG](06-elb-asg.md); ElastiCache in [sheet 07](07-rds-aurora-elasticache.md); S3 event notifications in [sheet 09 S3](09-s3.md); CloudFront in [sheet 10](10-cloudfront-global-accelerator.md); FSx, Snowball and DataSync in [sheet 11 Storage Extras](11-storage-extras.md); SQS, SNS and Kinesis in [sheet 12 Integration & Messaging](12-integration-messaging.md); Lambda, DynamoDB, DAX, API Gateway and Cognito in [sheet 14 Serverless](14-serverless.md); EventBridge and CloudTrail in [sheet 18 Monitoring](18-monitoring-audit.md); WAF and Shield in [sheet 20 Security](20-security-encryption.md); NACLs, security groups and NAT in [sheet 21 VPC](21-vpc-networking.md). This page puts those pieces together.

> **How to use this page.** Built from **your own notes** plus the course slides (v49) for this section. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation**; the "Source" line under each heading links the pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Sections 12-16 are **extra worked examples** you asked for, beyond the course, each with its own diagram. Start with [which service when](#1-which-service-when-exam-keywords), then do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 9 Dec 2026). `[Likely]` = in the course (slides v49) or standard practice, but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam, learn the course wording too.

> **The uncomfortable part first.** Your notes cover **one slide out of about 20** in this section (HPC "Compute and Networking": ENA and EFA). Everything else was a gap and is filled from the slides and the docs. That is the real risk: this section is where the exam **combines** services, and the questions read like the worked examples below, not like definitions. Seven things in your notes, or in the course, are wrong, stale or missing:
> 1. **Enhanced networking uses SR-IOV**: your notes left out how it works. It gives higher bandwidth, higher PPS and "consistently lower latency" at no extra cost. `[Certain]`
> 2. **Intel 82599 VF is legacy**: the docs describe it only "for Xen-based instances" (C3, C4, D2, I2, M4 except m4.16xlarge, R3). Every current Nitro instance uses **ENA**. `[Certain]`
> 3. **"EFA only works for Linux"** is close, but the docs add: Windows supports EFA **only for AWS CDI SDK-based applications**; otherwise on Windows it works as a plain ENA. And **EFA traffic is not routable: it can't cross AZs or VPCs.** `[Certain]` (docs page read partly as a summary; see section 7)
> 4. **AWS ParallelCluster 3.16.0+ no longer supports AWS Batch as a scheduler** (Slurm only), and its own docs now **recommend AWS Parallel Computing Service (PCS)**, a managed Slurm service, "for running HPC and AI workloads". The course doesn't mention PCS. `[Certain]`
> 5. **Snowball / Snowmobile for HPC data**: AWS "will no longer offer any AWS Snow Family devices for new customers"; alternatives are DataSync (online) and AWS Data Transfer Terminals (physical). `[Certain]`
> 6. **"EFS: scale IOPS based on total size, or use provisioned IOPS"** (slide) → EFS has **throughput** modes, not provisioned IOPS: **Elastic (default, recommended)**, Provisioned, Bursting (base 50 KiB/s per GiB stored). `[Certain]`
> 7. **NLB security groups and CloudFront VPC origins** (newer than the slides): an NLB can have security groups only if you add them **when you create it**; CloudFront can now reach an ALB / NLB / EC2 in a **private subnet** (VPC origins), and NACL inbound rules aren't evaluated for that traffic. `[Certain]`

## Contents

1. [Which service when (exam keywords)](#1-which-service-when-exam-keywords)
2. [Lambda, SNS & SQS: retries and DLQs](#2-lambda-sns--sqs-retries-and-dlqs)
3. [Fan-out pattern](#3-fan-out-pattern)
4. [S3 events, EventBridge (API calls), API Gateway → Kinesis](#4-s3-events-eventbridge-api-calls-api-gateway--kinesis)
5. [Caching strategies](#5-caching-strategies)
6. [Blocking an IP address](#6-blocking-an-ip-address)
7. [HPC: compute and networking (your notes: ENA, EFA)](#7-hpc-compute-and-networking-your-notes-ena-efa)
8. [HPC: data management and transfer](#8-hpc-data-management-and-transfer)
9. [HPC: storage](#9-hpc-storage)
10. [HPC: automation and orchestration](#10-hpc-automation-and-orchestration)
11. [Creating a highly available EC2 instance](#11-creating-a-highly-available-ec2-instance)
12. [Extra example A: serverless web app](#12-extra-example-a-serverless-web-app)
13. [Extra example B: event-driven image pipeline](#13-extra-example-b-event-driven-image-pipeline)
14. [Extra example C: HPC cluster](#14-extra-example-c-hpc-cluster)
15. [Extra example D: global web app with caching and edge security](#15-extra-example-d-global-web-app-with-caching-and-edge-security)
16. [Extra example E: three-tier web app, Multi-AZ](#16-extra-example-e-three-tier-web-app-multi-az)
17. [SAA exam traps](#17-saa-exam-traps)
18. [Corrections to your notes (all in one place)](#corrections-to-your-notes-all-in-one-place)
19. [Interview questions](#interview-questions)
20. [From-memory drill](#from-memory-drill)
21. [30-second spoken answer](#30-second-spoken-answer)

---

## 1. Which service when (exam keywords)

Source: the sections below · [SAA-C03 in-scope services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-in-scope-services.html)

| The question says… | Answer |
|---|---|
| "Lambda must process messages in order" | [SQS FIFO + Lambda](#2-lambda-sns--sqs-retries-and-dlqs) (a failing message holds up its group) |
| "Keep messages that Lambda failed to process from SQS" | [DLQ on the SQS queue (redrive policy)](#2-lambda-sns--sqs-retries-and-dlqs) |
| "Keep events that failed in an SNS-triggered Lambda" | [DLQ / on-failure destination on the function](#2-lambda-sns--sqs-retries-and-dlqs) |
| "Send one message to several services, reliably, add more later" | [SNS → SQS fan-out](#3-fan-out-pattern) |
| "Same S3 event to several consumers" | [S3 → SNS → many SQS](#3-fan-out-pattern) |
| "Thumbnail every uploaded image" | [S3 event → Lambda (or → SQS → Lambda)](#4-s3-events-eventbridge-api-calls-api-gateway--kinesis) |
| "Filter S3 events on size / metadata, archive and replay, many targets" | [S3 → EventBridge](#4-s3-events-eventbridge-api-calls-api-gateway--kinesis) |
| "S3 events into an SQS FIFO queue" | [Not supported directly: S3 → EventBridge → SQS FIFO](#4-s3-events-eventbridge-api-calls-api-gateway--kinesis) |
| "Alert when someone deletes a table / any API call" | [CloudTrail → EventBridge rule → SNS](#4-s3-events-eventbridge-api-calls-api-gateway--kinesis) |
| "Clients send JSON to S3, no servers, no AWS credentials on clients" | [API Gateway → Kinesis Data Streams → Firehose → S3](#4-s3-events-eventbridge-api-calls-api-gateway--kinesis) |
| "Global users, reduce latency for static content" | [CloudFront](#5-caching-strategies) |
| "Same DB queries again and again, reduce DB load" | [ElastiCache](#5-caching-strategies) |
| "DynamoDB reads in microseconds" | [DAX](#5-caching-strategies) |
| "Cache REST API responses" | [API Gateway cache (TTL 300 s default, max 3600 s)](#5-caching-strategies) |
| "Block one malicious IP" (no CloudFront) | [NACL DENY rule](#6-blocking-an-ip-address) |
| "Block IPs / rate-limit / SQL injection at layer 7" | [AWS WAF on ALB / API Gateway / CloudFront](#6-blocking-an-ip-address) |
| "Block an IP, CloudFront in front" | [WAF on CloudFront (NACL won't work)](#6-blocking-an-ip-address) |
| "Block a country" | [CloudFront geo restriction / WAF geo match](#6-blocking-an-ip-address) |
| "Instance must see the client IP behind a load balancer" | [NLB (instance targets) or X-Forwarded-For with ALB](#6-blocking-an-ip-address) |
| "Higher bandwidth + PPS, lower latency, no extra cost" | [Enhanced networking (ENA)](#7-hpc-compute-and-networking-your-notes-ena-efa) |
| "Tightly coupled HPC, MPI, lowest inter-node latency" | [EFA + cluster placement group](#7-hpc-compute-and-networking-your-notes-ena-efa) |
| "Fast shared file system for HPC over S3 data" | [FSx for Lustre linked to S3](#9-hpc-storage) |
| "Highest IOPS for one EBS volume" | [io2 Block Express (256,000 IOPS)](#9-hpc-storage) |
| "Millions of IOPS, temporary data" | [Instance store](#9-hpc-storage) |
| "One job across many EC2 instances" | [AWS Batch multi-node parallel jobs](#10-hpc-automation-and-orchestration) |
| "Deploy an HPC cluster from a config file, open source" | [AWS ParallelCluster](#10-hpc-automation-and-orchestration) (newer: AWS PCS, managed Slurm) |
| "Single instance, fixed IP, must recover in another AZ" | [ASG min/max/desired 1 + Elastic IP via user data](#11-creating-a-highly-available-ec2-instance) |
| "…and keep its EBS data" | [ASG lifecycle hooks: snapshot on terminate, restore on launch](#11-creating-a-highly-available-ec2-instance) |
| "No servers, unpredictable traffic, pay per request" | [Serverless web app (example A)](#12-extra-example-a-serverless-web-app) |
| "Highly available, scalable, needs servers" | [Three-tier Multi-AZ (example E)](#16-extra-example-e-three-tier-web-app-multi-az) |

## 2. Lambda, SNS & SQS: retries and DLQs

Source: [Using Lambda with SQS](https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html) · [Lambda retry behavior](https://docs.aws.amazon.com/lambda/latest/dg/invocation-retries.html) · [Async invocation error handling](https://docs.aws.amazon.com/lambda/latest/dg/invocation-async-configuring.html) · [SQS FIFO and Lambda](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/fifo-queue-lambda-behavior.html)

![Three lanes: SQS + Lambda (poll, retry, DLQ on the queue), SQS FIFO + Lambda (in order, blocking), SNS + Lambda (async, Lambda retries, DLQ on the function)](diagrams/sa-02-lambda-sns-sqs-retries.drawio.svg)

(Your notes had nothing for this slide; filled from the slides and the docs.)

| Pattern | Who retries | Where failures go | Order |
|---|---|---|---|
| **SQS + Lambda** (poll) | the message becomes visible again after the visibility timeout and is polled again ("try, retry") | **DLQ set on the SQS queue** (redrive policy, maxReceiveCount) | none (standard queue) |
| **SQS FIFO + Lambda** (poll) | same, but the group waits ("blocking") | **FIFO DLQ** set on the FIFO queue | per message group |
| **SNS + Lambda** (push, asynchronous) | **Lambda** retries the async invocation (default 2 times) | **DLQ (SQS / SNS) or on-failure destination on the Lambda function** | none |

- SQS + Lambda: if a batch fails, "all messages in that batch become visible in the queue again after the visibility timeout expires"; Lambda deletes messages only after the batch succeeds. `[Certain]`
- The DLQ for SQS-triggered Lambda is configured with "the visibility timeout and redrive policy on the **source queue**". `[Certain]`
- Partial batch response: implement it "to prevent successfully processed messages from being retried" (Lambda's `ReportBatchItemFailures`). `[Certain]` (function response type name `[Likely]`)
- SQS FIFO: "Only one Lambda instance processes messages for a particular message group ID at a time", and SQS "does not return more messages from a message group while earlier messages from that group are in flight" → a failing message **holds up its group** until it succeeds or moves to the DLQ. Other groups keep flowing. `[Certain]`
- SNS → Lambda is an **asynchronous** invocation: "By default, Lambda retries a failed asynchronous invocation up to two times" (configurable 0-2); maximum event age **up to 6 hours**. Then the event goes to the function's DLQ or on-failure destination. `[Certain]`

## 3. Fan-out pattern

Source: [SNS cross-Region delivery](https://docs.aws.amazon.com/sns/latest/dg/sns-cross-region-delivery.html) · [Subscribe a queue to an SNS topic](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-configure-subscribe-queue-sns-topic.html) · [SNS FIFO delivery](https://docs.aws.amazon.com/sns/latest/dg/fifo-message-delivery.html)

![Option 1: the app PUTs to three queues itself (not atomic); Option 2: one PUT to SNS, every subscribed SQS queue gets a copy](diagrams/sa-03-fan-out-pattern.drawio.svg)

- **Option 1** (course): the app sends PUT #1, #2, #3 to three SQS queues with the SDK. If it crashes after PUT #1, the other queues never get the message. `[Likely]`
- **Option 2: fan-out**: push **once** to SNS; every SQS queue **subscribed** to the topic receives a copy. Fully decoupled, no data loss; SQS adds persistence, delayed processing and retries; add more subscribers over time. `[Likely]` (course)
- The SQS queue **access policy** must allow the SNS topic to send (`sqs:SendMessage`). `[Certain]`
- **Cross-Region**: "Amazon SNS supports the cross-Region delivery of notifications to Amazon SQS queues and to AWS Lambda functions." `[Certain]`
- **SNS FIFO topics** "support delivery to both Amazon SQS standard and FIFO queues"; they can't deliver to customer-managed endpoints (email, HTTP…). `[Certain]`
- S3 limitation (course): one S3 event rule per event type + prefix combination, so to send the same S3 event to many queues, fan out through SNS. `[Likely]`
- SNS can also deliver to Kinesis Data Firehose, and subscriptions can have a **filter policy** (JSON) so each queue gets only what it needs (see [sheet 12](12-integration-messaging.md)). `[Likely]`

## 4. S3 events, EventBridge (API calls), API Gateway → Kinesis

Source: [S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html) · [Event types and destinations](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-how-to-event-types-and-destinations.html) · [EventBridge: events via CloudTrail](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail.html) · [Read-only management events](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-service-event-cloudtrail-management.html) · [API Gateway as a Kinesis proxy](https://docs.aws.amazon.com/apigateway/latest/developerguide/integrating-api-with-aws-services-kinesis.html)

![S3 event notifications to SNS / SQS / Lambda; S3 to EventBridge with rules; CloudTrail → EventBridge → SNS for API calls; API Gateway → Kinesis Data Streams → Firehose → S3](diagrams/sa-04-s3-events-eventbridge-api.drawio.svg)

### S3 event notifications

- Event types: `S3:ObjectCreated`, `S3:ObjectRemoved`, `S3:ObjectRestore`, `S3:Replication`… (docs also: lifecycle expiration / transition, Intelligent-Tiering, object tagging, ACL…). `[Certain]`
- Object name filtering possible (`*.jpg`: prefix / suffix filters). Use case: generate thumbnails of uploaded images. You can create as many "S3 events" as you want. `[Likely]` (course)
- Destinations: **SNS topic, SQS queue, Lambda function, EventBridge**. `[Certain]`
- "**SQS FIFO** queues aren't supported as an Amazon S3 event notification destination" (and SNS FIFO isn't either): use **EventBridge** to reach FIFO. `[Certain]`
- Timing: "Typically, event notifications are delivered in **seconds** but can sometimes take **a minute or longer**"; designed to be delivered **at least once**. `[Certain]`
- Avoid loops: if Lambda writes back to the same bucket, trigger only on a prefix used for incoming objects (or use another bucket). `[Certain]`

### S3 event notifications with Amazon EventBridge

- Turn it on per bucket: **all events** go to EventBridge; EventBridge **rules** route them. `[Certain]`
- Advanced filtering with JSON rules (metadata, object size, name…); multiple destinations (Step Functions, Kinesis Data Streams / Firehose…); EventBridge capabilities: archive, replay events, reliable delivery. Course: "over 18 AWS services as destinations". `[Likely]` (course; target count not on the pages I read)

### Amazon EventBridge: intercept API calls

- Example: a user calls DynamoDB `DeleteTable` → **CloudTrail** logs the API call → event in **EventBridge** → rule → **SNS** alert. `[Likely]` (slide)
- Docs: "To record events with one of the CloudTrail detail-type values, you must enable a **CloudTrail trail with logging**." Detail-type: `AWS API Call via CloudTrail`. `[Certain]`
- A rule in the default `ENABLED` state "does not match **read-only** management events"; to match them use the rule state `ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS`. `[Certain]`

### API Gateway: AWS service integration (Kinesis Data Streams example)

- Client → **API Gateway** (requests) → **Kinesis Data Streams** (send) → **Firehose** (records) → **S3** (store .json files). `[Likely]` (slide)
- API Gateway calls Kinesis `PutRecord` / `PutRecords` directly with an integration "of the `AWS` type": **no Lambda in between**, and clients never get AWS credentials. `[Certain]`

> **Corrections to your notes (sections 2-4)**
> - Your notes had no bullets for these slides: all filled from the slides and the docs.
> - Newer than the slides: S3 → SQS FIFO is not allowed (go through EventBridge); EventBridge needs a CloudTrail trail, and read-only events need an opt-in rule state.

## 5. Caching strategies

Source: [ElastiCache caching strategies (lazy loading, write-through, TTL)](https://docs.aws.amazon.com/whitepapers/latest/database-caching-strategies-using-redis/caching-patterns.html) · [API Gateway caching](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-caching.html)

![Client → CloudFront (edge cache, TTL) → API Gateway (Regional cache) → app logic → ElastiCache / DAX → database, with S3 static behind CloudFront, and a table of what each layer caches](diagrams/sa-05-caching-strategies.drawio.svg)

- The slide's path: **Client → CloudFront (edge) → API Gateway → app logic (EC2 / Lambda) → Redis / Memcached / DAX → database**; static content from **S3** through CloudFront. `[Likely]` (slide)
- Each layer trades: **caching, TTL, network, computation, cost, latency**. Closer to the user = faster and cheaper, but staler and harder to invalidate. `[Likely]`
- API Gateway: "The default TTL value for API caching is **300 seconds**"; "The maximum TTL value is **3600 seconds**"; only GET methods cache by default (REST APIs). `[Certain]`
- **Lazy loading** "loads data into the cache only when necessary" (cache-aside: miss → read DB → write cache). `[Certain]`
- **Write-through** "adds data or updates data in the cache whenever data is written to the database". `[Certain]`
- "By adding a **time to live (TTL)** value to each write, you can have the advantages of each strategy." `[Certain]`
- DAX = DynamoDB only (microsecond reads; see [sheet 14](14-serverless.md)). `[Likely]` here (docs in sheet 14)

## 6. Blocking an IP address

Source: [Network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [NLB security groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/load-balancer-security-groups.html) · [NLB client IP preservation](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html) · [ALB X-Forwarded-For](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html) · [WAF IP set match](https://docs.aws.amazon.com/waf/latest/developerguide/waf-rule-statement-type-ipset-match.html) · [Restrict access to ALBs (CloudFront)](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/restrict-access-to-load-balancer.html) · [CloudFront VPC origins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-vpc-origins.html) · [CloudFront prefix list](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/LocationsOfEdgeServers.html)

![Blocking an IP: public EC2 (NACL deny, SG allow-only, firewall software), behind an ALB (connection termination, X-Forwarded-For), behind an NLB (client IP preserved)](diagrams/sa-06-blocking-ip-nacl-sg-alb-nlb.drawio.svg)

![Blocking an IP: ALB + WAF (IP set), and CloudFront + WAF in front of the ALB (NACL not helpful, geo restriction, prefix list)](diagrams/sa-07-blocking-ip-waf-cloudfront.drawio.svg)

| Setup | Where to block | Why |
|---|---|---|
| 1. **Public EC2** | **NACL deny** rule (subnet); security group (allow rules only); optional firewall software on the instance | NACL "rule can either allow or deny"; NACLs are stateless, SGs stateful `[Certain]`; SG has no deny rules `[Likely]` (course, sheet 21) |
| 2. **Behind an ALB** | NACL; ALB SG; **WAF** on the ALB | the ALB **terminates** the connection: EC2 sees the ALB's private IP; client IP is in **X-Forwarded-For** `[Certain]` |
| 3. **Behind an NLB** | NACL; NLB SG; EC2 SG / firewall (sees client IP) | client IP preservation **on by default for instance targets** (off for IP targets, TCP / TLS) `[Certain]`; no WAF on NLB `[Likely]` |
| 4. **ALB + WAF** | WAF **IP set** (IP address filtering) | IP set "inspects the IP address of a web request against a set of IP addresses and address ranges", up to **10,000** per set; can use a header like X-Forwarded-For `[Certain]` |
| 5. **CloudFront + WAF + ALB** | **WAF on CloudFront**, CloudFront **geo restriction** | the ALB sees **CloudFront public IPs**, so a NACL is **not helpful** `[Likely]` (slide) |

- Lock the ALB to CloudFront: ALB security group allows only the managed prefix list `com.amazonaws.global.cloudfront.origin-facing` + listener rule requiring a **secret custom header** (others get 403). `[Certain]` The prefix list counts as **55** rules toward the SG quota. `[Certain]`
- NLB security groups: "If you create a Network Load Balancer without associating any security groups, you can't associate them … later on." `[Certain]`
- Newer than the slides: **CloudFront VPC origins**: "ALBs, NLBs, and EC2 instances in private subnets" as origins; NACL inbound rules "are not evaluated for traffic from CloudFront to your VPC origin". `[Certain]`

> **Corrections to your notes (sections 5-6)**
> - No notes for these slides: filled.
> - Slide 3 shows an "NLB Security Group": true today, but only if you attach it **at creation** (NLB SGs arrived after many of the course videos).

## 7. HPC: compute and networking (your notes: ENA, EFA)

Source: [Enhanced networking](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/enhanced-networking.html) · [Intel 82599 VF](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/sriov-networking.html) · [Elastic Fabric Adapter](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/efa.html) · [Placement strategies](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/placement-strategies.html) · [Instance network bandwidth](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-network-bandwidth.html) · [HPC Lens: network architecture](https://docs.aws.amazon.com/wellarchitected/latest/high-performance-computing-lens/network-architecture.html)

![HPC on AWS: data management and transfer, compute and networking, storage, automation and orchestration](diagrams/sa-08-hpc-services.drawio.svg)

![Enhanced networking (ENA up to 100 Gbps, Intel 82599 VF up to 10 Gbps legacy) vs EFA (Libfabric OS-bypass to the EFA device, MPI / NCCL), with a comparison table](diagrams/sa-09-enhanced-networking-ena-efa.drawio.svg)

**Compute (slide):**
- EC2 instances: **CPU optimised, GPU optimised**. **Spot Instances / Spot Fleets** for cost savings + Auto Scaling. `[Likely]`
- EC2 **placement groups: cluster** for good network performance (same rack, same AZ, low latency, "10 Gbps network"). `[Likely]`
- Docs: a cluster placement group is "a logical grouping of instances within a **single Availability Zone**"; instances in it "can use **up to 10 Gbps for single-flow** traffic", outside it **5 Gbps**. Launch all instances in **one request**, **same instance type**, to avoid insufficient-capacity errors. `[Certain]`

**Your notes, checked:**
- **EC2 Enhanced Networking** (SR-IOV): `[Certain]`
  - **Higher bandwidth, higher PPS** (packets per second), **lower latency** (docs: "consistently lower latency").
  - **Option 1: Elastic Network Adapter (ENA) up to 100 Gbps** ("for supported instance types").
  - **Option 2: Intel 82599 VF up to 10 Gbps**: **legacy** (course), docs: only for **Xen-based** instances (C3, C4, D2, I2, M4 except m4.16xlarge, R3).
- **Elastic Fabric Adapter (EFA)**:
  - **Improved ENA for HPC**, only works for **Linux** (docs: Windows only for AWS CDI SDK-based apps, else it behaves as ENA). `[Certain]`
  - Great for **inter-node communication**, **tightly coupled workloads**. `[Certain]` (HPC lens: "Use cluster placement groups and Elastic Fabric Adapter for tightly coupled applications")
  - Leverages the **Message Passing Interface (MPI)** standard (Open MPI 4.1+, Intel MPI 2019 U5+), and **NCCL** for GPU / ML training, through **Libfabric**. `[Certain]`
  - **Bypasses the underlying Linux OS** to provide low-latency, reliable transport: "The Libfabric API bypasses the operating system kernel and communicates directly with the EFA device". `[Certain]`
- Docs extras: "EFA traffic is not routable" and "can't cross Availability Zones or VPCs"; usually one EFA per instance (one per network card on multi-card types); **EFA-only interfaces** create "just the EFA device". `[Certain]` (EFA limits came from a summary of the long docs page)
- Newer: **ENA Express** raises a single flow to **25 Gbps** between eligible instances in the same AZ. If OS-bypass can't be used, the HPC lens says pick an ENA / ENA Express instance. `[Certain]`

> **Corrections to your notes (section 7)**
> - "EC2 Enhance Networking" → **Enhanced**; "Improve ENA" → **Improved**; "Option1" → Option 1.
> - Added **SR-IOV**: that's what enhanced networking is.
> - Intel 82599 VF: added **LEGACY** (Xen-based instances only).
> - EFA "only works for Linux": add "Windows only for AWS CDI SDK apps", and that EFA traffic can't leave the AZ / VPC.
> - The slide's other compute bullets (CPU / GPU instances, Spot, cluster placement group) were missing: added.

## 8. HPC: data management and transfer

Source: [Snowball Edge availability change](https://docs.aws.amazon.com/snowball/latest/developer-guide/snowball-edge-availability-change.html) · see [sheet 11](11-storage-extras.md) for DataSync and [sheet 21](21-vpc-networking.md) for Direct Connect

- **AWS Direct Connect**: move GB/s of data to the cloud over a private, secure network. `[Likely]`
- **Snowball & Snowmobile**: move PB of data to the cloud. `[Likely]` (course) → **Docs: "AWS Snowball Edge is no longer available to new customers"; AWS "will no longer offer any AWS Snow Family devices for new customers to order."** Existing customers keep using it. `[Certain]`
- **AWS DataSync**: move large amounts of data between on-premises and S3, EFS, FSx for Windows (course). Today DataSync covers all FSx types (Windows, Lustre, ONTAP, OpenZFS; see sheet 11). `[Likely]` here
- Alternatives AWS lists now: **DataSync** for online transfers, **AWS Data Transfer Terminals** for physical transfers, plus partners. `[Certain]`

## 9. HPC: storage

Source: [EBS volume types](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html) · [EFS performance](https://docs.aws.amazon.com/efs/latest/ug/performance.html) · [EFS throughput](https://docs.aws.amazon.com/efs/latest/ug/managing-throughput.html) · [What is FSx for Lustre](https://docs.aws.amazon.com/fsx/latest/LustreGuide/what-is.html) · [FSx for Lustre data repositories](https://docs.aws.amazon.com/fsx/latest/LustreGuide/fsx-data-repositories.html)

| Storage | Course | Docs (9 Dec 2026) |
|---|---|---|
| **EBS io2 Block Express** | up to 256,000 IOPS | **256,000 IOPS** (Nitro instances; others up to 64,000 / 32,000), **4,000 MiB/s**, **4 GiB-64 TiB**, average latency under 500 µs `[Certain]` |
| **Instance store** | millions of IOPS, linked to the EC2 instance, low latency | (not on the pages read) `[Likely]`; data lost when the instance stops |
| **Amazon S3** | large blob, not a file system | `[Likely]` |
| **Amazon EFS** | scale IOPS based on total size, or provisioned IOPS | **throughput modes**: Elastic (default, recommended), Provisioned, Bursting (base 50 KiB/s per GiB, burst 100 MiB/s per TiB). General Purpose mode recommended; Max I/O = previous generation `[Certain]` |
| **FSx for Lustre** | HPC-optimised distributed file system, millions of IOPS, backed by S3 | "sub-millisecond latencies, up to multiple TBps of throughput and up to millions of IOPS"; "When linked to an Amazon S3 bucket … transparently presents S3 objects as files"; **scratch** and **persistent** types; use cases ML, HPC, video processing, financial modelling `[Certain]` |

- FSx for Lustre linked to S3: no file-system backups on S3-linked file systems; Intelligent-Tiering file systems can't link to S3. `[Certain]`

> **Corrections to your notes (sections 8-9)**
> - Not in your notes: filled.
> - Slide "EFS … provisioned IOPS" → EFS provisions **throughput**, not IOPS.
> - Snow Family closed to new customers (docs).

## 10. HPC: automation and orchestration

Source: [Batch multi-node parallel jobs](https://docs.aws.amazon.com/batch/latest/userguide/multi-node-parallel-jobs.html) · [What is AWS ParallelCluster](https://docs.aws.amazon.com/parallelcluster/latest/ug/what-is-aws-parallelcluster.html) · [ParallelCluster services](https://docs.aws.amazon.com/parallelcluster/latest/ug/aws-services-v3.html) · [ParallelCluster best practices](https://docs.aws.amazon.com/parallelcluster/latest/ug/best-practices-v3.html) · [Scheduling section](https://docs.aws.amazon.com/parallelcluster/latest/ug/Scheduling-v3.html) · [AWS PCS](https://docs.aws.amazon.com/pcs/latest/APIReference/Welcome.html) · [Slurm in PCS](https://docs.aws.amazon.com/pcs/latest/userguide/slurm.html)

- **AWS Batch** supports **multi-node parallel jobs**: "run single jobs that span multiple Amazon EC2 instances". Each has a **main node** (launched first) and **child nodes**; the job finishes when the main node exits; nodes are single-tenant. `[Certain]`
- Batch easily schedules jobs and launches EC2 instances accordingly. `[Likely]`
- **AWS ParallelCluster**: "an AWS supported, **open source** cluster management tool that helps you to deploy and manage HPC clusters". `[Certain]`
  - Configure with text files (YAML config; `pcluster` CLI). `[Likely]` (examples are YAML)
  - Uses **CloudFormation** ("the main service used"; each cluster is a stack). `[Certain]`
  - Automates creation of VPC, subnet, cluster type and instance types (course). `[Likely]` (docs examples use existing subnets)
  - Ability to **enable EFA** on the cluster: per Slurm queue ComputeResource, `Efa: Enabled: true`; best practice: a **cluster placement group** per Slurm queue. `[Certain]`
  - **Newer:** "Starting with AWS ParallelCluster version 3.16.0, AWS Batch as a scheduler is no longer supported" (Slurm only). Docs: "For running HPC and AI workloads, we recommend **AWS Parallel Computing Service (AWS PCS)**". `[Certain]`
- **AWS PCS**: "a managed service that makes it easier for you to run and scale your HPC workloads"; supports the **Slurm** scheduler; compute nodes are EC2 instances. `[Certain]`

## 11. Creating a highly available EC2 instance

Source: [Auto Scaling lifecycle hooks](https://docs.aws.amazon.com/autoscaling/ec2/userguide/adding-lifecycle-hooks.html) · slides

![Three ways: standby EC2 + Elastic IP moved by CloudWatch / Lambda; ASG min 1 / max 1 / desired 1 across 2 AZs with user data attaching the EIP; ASG + EBS with lifecycle hooks snapshot / restore](diagrams/sa-10-highly-available-ec2.drawio.svg)

1. **Standby instance + Elastic IP** (slide): clients use the Elastic IP on the public EC2; a **CloudWatch Event (or alarm based on a metric)** watches it; on failure, automation (Lambda) **starts the standby instance and attaches the Elastic IP** to it. `[Likely]` (CloudWatch Events is now EventBridge)
2. **ASG** (slide): settings **1 min, 1 max, 1 desired, ≥ 2 AZs**; **EC2 user data** attaches the Elastic IP (found **by tag**); an **EC2 instance role** allows the API call to attach the Elastic IP. The ASG replaces a failed instance in the other AZ. `[Likely]`
3. **ASG + EBS** (slide): on the ASG **terminate lifecycle hook**, take an **EBS snapshot** (+ tags); on the **launch lifecycle hook**, create an EBS volume from it and attach it in the new AZ. Reason: an EBS volume is tied to one AZ. `[Likely]`
- Docs: lifecycle hooks run "custom actions … as the instances launch or before they terminate"; instances wait until you complete the action or the timeout ends; default heartbeat timeout **3600 s**. `[Certain]`

> **Corrections to your notes (sections 10-11)**
> - Not in your notes: filled.
> - ParallelCluster no longer offers AWS Batch as a scheduler (3.16.0+); AWS PCS is the new managed option.

---

## 12. Extra example A: serverless web app

Not in the course. Built from services in sheets 10, 14 and 20. `[Likely]` unless the linked sheet says otherwise.

![Serverless web app: Route 53 → CloudFront (+ WAF) → S3 static (OAC) and API Gateway (Cognito authorizer) → Lambda → DynamoDB (+ DAX), Secrets Manager, CloudWatch / X-Ray, SQS for slow work](diagrams/sa-11-example-serverless-web-app.drawio.svg)

**Requirement:** a web app with sign-in, unpredictable traffic, no servers to manage, pay only when used.

| Layer | Service | Why this one |
|---|---|---|
| DNS | Route 53 alias → CloudFront | free alias queries to AWS resources, works at the zone apex |
| Static site | S3 (private) + CloudFront with OAC | edge caching; nobody can bypass CloudFront |
| Sign-in | Cognito user pool | managed sign-up / sign-in, JWT tokens |
| API | API Gateway (REST) + Cognito authorizer | auth, throttling, caching, no servers |
| Logic | Lambda | scales per request, pay per ms; 15-min limit |
| Data | DynamoDB on-demand (+ DAX) | no capacity planning; microsecond reads with DAX |
| Slow work | SQS → Lambda | API answers fast; retries + DLQ for the background job |
| Ops | Secrets Manager, CloudWatch, X-Ray | secrets out of code; logs, metrics, traces |

**Trade-offs:** cold starts, Lambda's 15-minute limit, DynamoDB needs access patterns designed up front. If the team must run containers instead: ALB + ECS Fargate in place of API Gateway + Lambda.

## 13. Extra example B: event-driven image pipeline

![Event-driven pipeline: pre-signed upload to S3 → EventBridge rule → SQS → Lambda (thumbnail + Rekognition) → S3 thumbnails bucket and DynamoDB → Streams → SNS; DLQ with a CloudWatch alarm](diagrams/sa-12-example-event-driven-image-pipeline.drawio.svg)

**Requirement:** users upload photos; make thumbnails, tag them with labels, notify the user; survive spikes; never lose a job.

1. Upload straight to S3 with a **pre-signed URL** (no web server in the data path).
2. S3 → **EventBridge** rule filters on suffix and size (native S3 notifications only filter on prefix / suffix) → **SQS** (buffer).
3. **Lambda** polls in batches, writes thumbnails to a **different bucket** (avoids the recursive loop), calls **Rekognition**, stores metadata in **DynamoDB**.
4. **DynamoDB Streams → Lambda → SNS** notifies the user or a moderation team.
5. After 5 failed receives, the **redrive policy** sends the message to the **DLQ**; a **CloudWatch alarm** on DLQ depth > 0 pages someone; redrive when fixed.

**Variants:** per-user order → SQS FIFO with `MessageGroupId` = user ID (via EventBridge, since S3 can't target FIFO). Many consumers → S3 → SNS → SQS fan-out. Long multi-step workflows / human approval → **Step Functions**.

## 14. Extra example C: HPC cluster

![HPC cluster: data via Direct Connect / DataSync into S3, FSx for Lustre linked to S3, head node (ParallelCluster or PCS Slurm), 8 compute nodes with EFA in a cluster placement group in one AZ, Spot queue, CloudWatch](diagrams/sa-13-example-hpc-cluster.drawio.svg)

**Requirement:** a weather / CFD simulation that runs MPI across hundreds of cores for a few hours a week.

| Need | Choice | Why |
|---|---|---|
| Get input data in | Direct Connect / DataSync → S3 | GB/s private link or managed sync; S3 as the durable copy |
| Fast shared files | FSx for Lustre linked to S3 | sub-ms, TBps, millions of IOPS; lazy-loads S3 objects, exports results |
| Cluster + scheduler | ParallelCluster (open source, CloudFormation) or AWS PCS (managed Slurm) | Slurm queues; scales compute to zero after the job |
| Node-to-node MPI | EFA on every node, cluster placement group, one AZ, same type | OS-bypass, lowest latency; EFA can't cross AZs anyway |
| Cheap side jobs | Spot queue / AWS Batch | pre/post-processing is loosely coupled and can be interrupted |
| Keep results | S3 + lifecycle to Glacier; delete scratch FSx after | pay for compute and fast storage only while running |

**Trade-off:** one AZ means an AZ outage stops the run: checkpoint to FSx / S3 often. `[Certain]` for the EFA / placement / FSx facts (sections 7, 9, 10); the design is `[Likely]`.

## 15. Extra example D: global web app with caching and edge security

![Global web app: Route 53 → CloudFront with WAF and Shield → ALB (VPC origin or prefix-list SG) → EC2 Auto Scaling → ElastiCache (1. cache) → Aurora (2. on miss)](diagrams/sa-14-example-global-web-caching-edge.drawio.svg)

**Requirement:** users worldwide, mostly reads, must be fast, attacks must be stopped early.

- **Edge:** CloudFront caches static and cacheable dynamic content (TTL, cache key); **WAF** on CloudFront (IP sets, rate limits, managed rules, geo); **Shield Standard** free, Advanced for DDoS cost protection.
- **Origin lock-down:** CloudFront **VPC origin** (ALB in private subnets), or ALB SG = CloudFront prefix list + secret header (section 6).
- **App:** stateless EC2 Auto Scaling group; sessions in **ElastiCache**.
- **Data:** lazy loading + TTL for hot reads, write-through where freshness matters; **Aurora** replicas behind the reader endpoint.
- **Hit ratios multiply:** CloudFront 80 % × Redis 90 % of the rest → only 2 % of requests reach Aurora.
- **Multi-Region next step:** Aurora Global Database + Route 53 latency / failover routing (or Global Accelerator for non-HTTP).

## 16. Extra example E: three-tier web app, Multi-AZ

![Three-tier Multi-AZ: Route 53 → IGW → ALB across both public subnets, NAT gateway per AZ, EC2 Auto Scaling in private app subnets, RDS Multi-AZ primary / standby and ElastiCache in private data subnets](diagrams/sa-15-example-three-tier-multi-az.drawio.svg)

**Requirement:** a classic app that needs servers (legacy runtime, OS access), highly available and secure.

| Tier | Per AZ | Security group allows |
|---|---|---|
| Public | ALB node, NAT gateway | ALB SG: 443 from the internet |
| App (private) | EC2 in one ASG across both AZs | App SG: app port only from the ALB SG |
| Data (private) | RDS Multi-AZ (primary / standby), ElastiCache | DB SG: 3306 / 5432 only from the app SG |

- **One NAT gateway per AZ** so one AZ failing doesn't cut the other's outbound internet; S3 / DynamoDB via **gateway endpoints** (free).
- **RDS Multi-AZ** = synchronous standby, automatic failover, same endpoint (availability). **Read replicas** = read scaling (not the HA answer).
- ALB needs subnets in **≥ 2 AZs**; ASG health checks replace bad instances; target tracking scales.

---

## 17. SAA exam traps

1. **DLQ location:** SQS-triggered Lambda → DLQ on the **queue**. SNS-triggered (async) Lambda → DLQ / destination on the **function**.
2. **FIFO + Lambda blocks:** a poison message holds up its message group until it succeeds or reaches the DLQ.
3. **Fan-out beats "send to each queue":** one SNS publish is the reliable way; remember the SQS access policy.
4. **S3 → SQS FIFO is not supported**: use EventBridge.
5. **S3 event delivery is not instant**: seconds, sometimes a minute or more, at least once (handle duplicates).
6. **EventBridge API-call rules need a CloudTrail trail**; read-only calls need the opt-in rule state.
7. **Security groups can't deny.** "Block one IP" = NACL deny, or WAF.
8. **CloudFront in front → NACL can't see the client.** Block in WAF on CloudFront / geo restriction.
9. **ALB hides the client IP** (X-Forwarded-For); **NLB keeps it** (instance targets).
10. **WAF does not attach to an NLB.** It attaches to CloudFront, ALB, API Gateway, AppSync, Cognito (and more).
11. **ENA vs EFA:** "PPS / bandwidth" = ENA; "MPI / tightly coupled / OS-bypass" = EFA (Linux).
12. **Cluster placement group = one AZ**: great latency, no AZ resilience. Spread = resilience.
13. **FSx for Lustre, not EFS,** for "HPC, millions of IOPS, S3-linked". EFS for "shared Linux file system, scales automatically".
14. **Batch multi-node parallel** for "one job across many instances"; **array jobs** for many independent jobs.
15. **Single-instance HA:** ASG min = max = desired = 1 across ≥ 2 AZs (+ EIP by user data). EBS data crosses AZs only via **snapshots**.

## Corrections to your notes (all in one place)

| # | Your note | Correct | Section |
|---|---|---|---|
| 1 | "EC2 Enhance Networking" | Enhanced networking, which uses **SR-IOV** | [7](#7-hpc-compute-and-networking-your-notes-ena-efa) |
| 2 | "Option1: Elastic Network Adapter up to 100Gbps" | Option 1: ENA up to 100 Gbps (supported instance types) | [7](#7-hpc-compute-and-networking-your-notes-ena-efa) |
| 3 | "Option 2: Intel 82599 VF up to 10 Gbps" | correct, plus **LEGACY**: Xen-based instances only | [7](#7-hpc-compute-and-networking-your-notes-ena-efa) |
| 4 | "Improve ENA for HPC. only works for Linux" | **Improved** ENA; Linux (Windows only for AWS CDI SDK apps, else plain ENA); EFA traffic can't cross AZs / VPCs | [7](#7-hpc-compute-and-networking-your-notes-ena-efa) |
| 5 | MPI, bypasses Linux OS | correct; via **Libfabric**; also NCCL for GPUs | [7](#7-hpc-compute-and-networking-your-notes-ena-efa) |
| 6 | (missing) CPU / GPU instances, Spot, cluster placement group | added; single flow 10 Gbps inside, 5 Gbps outside | [7](#7-hpc-compute-and-networking-your-notes-ena-efa) |
| 7 | (missing) Lambda / SNS / SQS, fan-out, S3 events, EventBridge, API Gateway → Kinesis | added from slides + docs | [2](#2-lambda-sns--sqs-retries-and-dlqs)-[4](#4-s3-events-eventbridge-api-calls-api-gateway--kinesis) |
| 8 | (missing) caching strategies | added: layers, lazy loading, write-through, TTL, API Gateway TTLs | [5](#5-caching-strategies) |
| 9 | (missing) blocking an IP address | added 5 setups + NLB SG at creation + VPC origins | [6](#6-blocking-an-ip-address) |
| 10 | (missing) HPC data transfer | added; **Snow Family closed to new customers** | [8](#8-hpc-data-management-and-transfer) |
| 11 | (missing) HPC storage; slide "EFS provisioned IOPS" | EFS provisions **throughput** (Elastic default) | [9](#9-hpc-storage) |
| 12 | (missing) Batch, ParallelCluster | added; ParallelCluster 3.16.0+ dropped AWS Batch scheduler; **AWS PCS** recommended | [10](#10-hpc-automation-and-orchestration) |
| 13 | (missing) highly available EC2 | added 3 patterns + lifecycle hook timeout | [11](#11-creating-a-highly-available-ec2-instance) |

## Interview questions

**1. Your SQS-triggered Lambda keeps failing on one message. What happens and how do you fix it?**
<details><summary>Answer</summary>

The message goes back to the queue after the visibility timeout and is retried; with partial batch response only the failed ones come back. After maxReceiveCount the queue's redrive policy moves it to the DLQ, so it stops blocking or burning invocations. I alarm on DLQ depth, look at the message, fix the code, then redrive. With a FIFO queue it matters more: that message holds up its whole message group until it lands in the DLQ.
</details>

**2. One order event must reach billing, shipping and analytics. Design it.**
<details><summary>Answer</summary>

SNS topic with three SQS queue subscriptions (fan-out). The producer publishes once; each team's queue buffers and retries independently, and each has its own DLQ. Filter policies so analytics gets everything but shipping only physical orders. If order matters per customer, SNS FIFO → SQS FIFO with the customer ID as message group. EventBridge is the alternative when routing rules get complex or SaaS events are involved.
</details>

**3. How would you block an attacker's IP for a site behind CloudFront and an ALB?**
<details><summary>Answer</summary>

Not with a NACL: the VPC only sees CloudFront's IPs. I'd add the IP (or range) to a WAF IP set in the web ACL on the CloudFront distribution, plus a rate-based rule for floods; geo restriction if it's a whole country. Then lock the ALB down so nobody can skip CloudFront: CloudFront VPC origin with the ALB in private subnets, or an SG with the CloudFront managed prefix list and a secret header check.
</details>

**4. ENA vs EFA: when do you need EFA?**
<details><summary>Answer</summary>

ENA is enhanced networking for every modern instance: SR-IOV, high bandwidth and PPS, low latency, still through the kernel's TCP/IP stack. EFA adds OS-bypass through Libfabric for MPI or NCCL, which matters for tightly coupled jobs where nodes exchange data constantly: CFD, weather, distributed ML training. On Linux, with the nodes in one cluster placement group in one AZ, same instance type, security group allowing itself. For loosely coupled jobs EFA is wasted money; Spot across AZs is better.
</details>

**5. Design storage for an HPC job that reads 50 TB from S3.**
<details><summary>Answer</summary>

FSx for Lustre linked to the bucket: it presents S3 objects as files and loads them on first access, gives sub-millisecond latency and huge throughput, and exports results back. Scratch type if it's temporary (cheaper, no replication), persistent if it lives long. Instance store on each node for local scratch. Delete the file system after the run; S3 stays the source of truth.
</details>

**6. A legacy app runs on one EC2 instance and can't be clustered. How do you make it highly available?**
<details><summary>Answer</summary>

Auto Scaling group with min, max and desired all 1, across two AZs, from a launch template. User data attaches the Elastic IP (found by tag) using an instance role that allows AssociateAddress, so clients keep the same IP. If the instance has data on EBS, lifecycle hooks snapshot the volume on terminate and restore it in the new AZ on launch, because EBS is AZ-scoped. Better long-term: move the data to EFS or RDS so the instance is disposable.
</details>

**7. Walk me through a serverless web app you'd build.**
<details><summary>Answer</summary>

Route 53 → CloudFront; static files from a private S3 bucket with OAC; Cognito user pool for login; API Gateway with a Cognito authorizer → Lambda → DynamoDB on-demand. Slow work goes to SQS and another Lambda. Secrets Manager for credentials, CloudWatch and X-Ray for observability, WAF on CloudFront. It scales to zero and to spikes and I pay per request. The trade-offs are cold starts, the 15-minute Lambda limit and designing DynamoDB keys around access patterns.
</details>

**8. Your database is overloaded with reads. What do you do, in order?**
<details><summary>Answer</summary>

First see what's repeated. Cache at the edge what's cacheable (CloudFront, API Gateway cache). Then ElastiCache in front of the database with lazy loading and a TTL for hot queries, write-through for data that must be fresh. Then read replicas (Aurora reader endpoint) for what still hits the database. For DynamoDB, DAX. Measure the hit ratio: 80 % at the edge and 90 % in Redis means only 2 % reach the database.
</details>

## From-memory drill

Say or type the answer before you open it.

**1. SQS + Lambda, SQS FIFO + Lambda, SNS + Lambda: who retries and where is the DLQ?**
<details><summary>Answer</summary>

SQS: message reappears after the visibility timeout; DLQ on the queue (redrive policy). FIFO: same, but its message group waits (blocking); FIFO DLQ. SNS: Lambda retries async invocations (default 2, up to 6 h event age); DLQ / on-failure destination on the function.
</details>

**2. Why fan-out with SNS instead of sending to each queue? Two settings to remember.**
<details><summary>Answer</summary>

One publish, every subscribed queue gets a copy; no partial sends if the app crashes. SQS access policy must allow SNS to write; filter policies per subscription. Works cross-Region; SNS FIFO → SQS FIFO (or standard).
</details>

**3. S3 event notification destinations, delivery time, and what's not allowed.**
<details><summary>Answer</summary>

SNS, SQS, Lambda, EventBridge. Seconds, sometimes a minute or more, at least once. SQS FIFO and SNS FIFO are not allowed: use EventBridge.
</details>

**4. How do you get an alert when someone calls DeleteTable?**
<details><summary>Answer</summary>

CloudTrail trail with logging → EventBridge rule on detail-type "AWS API Call via CloudTrail" with eventName DeleteTable → SNS. Read-only calls would need ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS.
</details>

**5. The caching layers from client to database, and the two ElastiCache patterns.**
<details><summary>Answer</summary>

CloudFront (edge) → API Gateway cache (300 s default, 3600 s max) → app → ElastiCache (Redis / Memcached) or DAX → database. Lazy loading (load on miss) and write-through (write cache on every DB write); TTL on every key.
</details>

**6. Five ways to block an IP, one line each.**
<details><summary>Answer</summary>

Public EC2: NACL deny (SG can't deny), optional host firewall. ALB: NACL / WAF; EC2 sees ALB IP, client in X-Forwarded-For. NLB: client IP kept; NACL / SG (NLB SG only if added at creation); no WAF. ALB + WAF: IP set (10,000 per set). CloudFront in front: NACL useless; WAF on CloudFront + geo restriction.
</details>

**7. Enhanced networking: technology, two options with speeds, which is legacy.**
<details><summary>Answer</summary>

SR-IOV. ENA up to 100 Gbps; Intel 82599 VF up to 10 Gbps, legacy (Xen instances).
</details>

**8. EFA: five facts.**
<details><summary>Answer</summary>

Improved ENA for HPC; Linux (Windows only for CDI SDK apps); inter-node, tightly coupled; MPI (and NCCL) via Libfabric; bypasses the kernel for low-latency reliable transport; traffic can't cross AZs / VPCs.
</details>

**9. Cluster placement group: AZs, single-flow bandwidth, two launch tips.**
<details><summary>Answer</summary>

One AZ. Up to 10 Gbps single flow inside (5 Gbps outside). One launch request; same instance type.
</details>

**10. HPC storage options with one number or fact each.**
<details><summary>Answer</summary>

io2 Block Express 256,000 IOPS. Instance store millions of IOPS (ephemeral). S3 blobs, not a file system. EFS throughput modes (Elastic default). FSx for Lustre sub-ms, TBps, millions of IOPS, S3-linked, scratch / persistent.
</details>

**11. Batch vs ParallelCluster vs PCS.**
<details><summary>Answer</summary>

Batch: managed job scheduling; multi-node parallel jobs span instances (main + child nodes). ParallelCluster: open-source tool, config file, CloudFormation, Slurm, EFA setting; AWS Batch scheduler dropped in 3.16.0. PCS: managed Slurm service, AWS's recommendation for new HPC / AI clusters.
</details>

**12. Three ways to make one EC2 instance highly available.**
<details><summary>Answer</summary>

Standby + EIP moved by CloudWatch alarm / EventBridge + Lambda. ASG 1/1/1 across ≥ 2 AZs, user data attaches EIP by tag, instance role. ASG + EBS: terminate hook snapshots, launch hook restores the volume in the new AZ (default hook timeout 3600 s).
</details>

**13. Name the five extra worked examples and the one service that makes each one work.**
<details><summary>Answer</summary>

A serverless web app (API Gateway + Lambda + DynamoDB); B event-driven pipeline (SQS buffer + DLQ); C HPC cluster (EFA + cluster placement group + FSx for Lustre); D global caching (CloudFront + WAF + ElastiCache); E three-tier Multi-AZ (ALB + ASG + RDS Multi-AZ, NAT per AZ).
</details>

## 30-second spoken answer

"This section is about combining services. For events, I decouple with SQS, fan out with SNS to several queues, and route richer events with EventBridge; I know where retries and DLQs live: on the queue for SQS-triggered Lambda, on the function for SNS. For speed I cache in layers, CloudFront at the edge, API Gateway, ElastiCache or DAX, with lazy loading and TTLs. To block an IP I use a NACL deny, or WAF when there's an ALB or CloudFront in front, because then the VPC never sees the client IP. For HPC I put EFA-enabled instances in a cluster placement group, FSx for Lustre linked to S3 for storage, and ParallelCluster or the newer AWS PCS with Slurm to run it. And for a single instance that must survive an AZ, an Auto Scaling group of one with the Elastic IP attached at boot and lifecycle hooks to carry its EBS data across."
