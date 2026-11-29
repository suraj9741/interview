# Serverless cheat sheet: Lambda, edge functions, DynamoDB, API Gateway, Step Functions, Cognito (course section 16)

![Serverless on AWS: what serverless means, the AWS serverless services, EC2 vs Lambda, Lambda benefits and languages](diagrams/sls-01-serverless-overview.drawio.svg)

**What you learned (course section 16, "Serverless Overviews from a Solution Architect Perspective"):** what serverless is, serverless services on AWS, Lambda vs EC2, Lambda benefits, languages and integrations, the thumbnail and CRON examples, pricing, limits, concurrency and throttling, cold starts, provisioned concurrency, SnapStart, CloudFront Functions vs Lambda@Edge, Lambda in a VPC, RDS Proxy, invoking Lambda from RDS and Aurora, RDS event notifications, DynamoDB (capacity modes, DAX, Streams, Global Tables, TTL, backups, S3 integration), API Gateway, Step Functions and Amazon Cognito.

> **How to use this page.** This page is built from **your own notes**. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation** and the course slides (v49); the "Source" line under each heading links the AWS pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box in that section, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Your four empty headings (thumbnail example, CRON job, reserved vs provisioned concurrency, DAX vs ElastiCache) are filled from the slides and docs. **Cognito** is in course section 16 but not in your notes, so it is added in [section 20](#20-amazon-cognito-added-not-in-your-notes). First redraw the [concurrency diagram](#6-lambda-concurrency-and-throttling) and the [edge table](#10-cloudfront-functions-vs-lambdaedge) from memory. Then do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 29 Nov 2026). `[Likely]` = in the course (slides v49), but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam on 2 Dec, learn the course number too: the question bank may still use it.

> **The big news first.** Six things you should know before the exam:
> 1. **Lambda's maximum timeout is now 30 minutes (1,800 s) in the docs.** The course (and the exam bank, most likely) says **15 minutes (900 s)**. In an exam question, "longer than 15 minutes → not Lambda" is still the safe answer; in an interview, say "15 minutes classically, AWS raised it to 30".
> 2. **"$1.00 for 600,000 GB-seconds" is wrong, on the slide too.** The price is **$0.0000166667 per GB-second** (x86), so **$1.00 buys about 60,000 GB-seconds**.
> 3. **SnapStart is free only for Java.** Python and .NET pay for snapshot caching and restores. It also can't be combined with provisioned concurrency, EFS, or /tmp above 512 MB.
> 4. **Lambda@Edge now allows up to 30 seconds and 50 MB for all four triggers** (slide: 5-10 s, 1-50 MB). Its "1/6th the price" claim is about the request fee only ($0.10 vs $0.60 per million).
> 5. **DynamoDB on-demand is now the default and recommended capacity mode** (course: provisioned is the default).
> 6. **Global Tables no longer need you to enable Streams yourself** (DynamoDB does it), and there is a new **multi-Region strong consistency** option.

## Contents

1. [What's serverless?](#1-whats-serverless)
2. [AWS Lambda: why, benefits, languages](#2-aws-lambda-why-benefits-languages)
3. [Lambda integrations and examples (thumbnails, CRON)](#3-lambda-integrations-and-examples)
4. [Lambda pricing](#4-lambda-pricing)
5. [Lambda limits](#5-lambda-limits-per-region)
6. [Lambda concurrency and throttling](#6-lambda-concurrency-and-throttling)
7. [Cold starts, provisioned and reserved concurrency](#7-cold-starts-provisioned-and-reserved-concurrency)
8. [Lambda SnapStart](#8-lambda-snapstart)
9. [Customization at the edge](#9-customization-at-the-edge)
10. [CloudFront Functions vs Lambda@Edge](#10-cloudfront-functions-vs-lambdaedge)
11. [Lambda networking: default, in a VPC, RDS Proxy](#11-lambda-networking-default-in-a-vpc-rds-proxy)
12. [Invoking Lambda from RDS & Aurora, RDS event notifications](#12-invoking-lambda-from-rds--aurora-and-rds-event-notifications)
13. [Amazon DynamoDB basics](#13-amazon-dynamodb-basics)
14. [DynamoDB capacity modes](#14-dynamodb-readwrite-capacity-modes)
15. [DynamoDB Accelerator (DAX) vs ElastiCache](#15-dynamodb-accelerator-dax-vs-elasticache)
16. [DynamoDB Streams, Global Tables, TTL](#16-dynamodb-streams-global-tables-ttl)
17. [DynamoDB backups and S3 integration](#17-dynamodb-backups-and-s3-integration)
18. [Amazon API Gateway](#18-amazon-api-gateway)
19. [AWS Step Functions](#19-aws-step-functions)
20. [Amazon Cognito (added: not in your notes)](#20-amazon-cognito-added-not-in-your-notes)
21. [SAA exam traps](#21-saa-exam-traps)
22. [Corrections to your notes (all in one place)](#corrections-to-your-notes-all-in-one-place)
23. [Interview questions](#interview-questions)
24. [From-memory drill](#from-memory-drill)
25. [30-second spoken answer](#30-second-spoken-answer)

---

## 1. What's serverless?

Source: course slides (v49), "What's serverless?", "Serverless in AWS". Concepts, so `[Likely]` unless marked.

Diagram: the [top of this page](#serverless-cheat-sheet-lambda-edge-functions-dynamodb-api-gateway-step-functions-cognito-course-section-16) (top half).

- **Serverless is a new paradigm in which developers don't have to manage servers anymore.** `[Likely]`
- **They just deploy code... they just deploy functions!** `[Likely]`
- **Initially: Serverless == FaaS (Function as a Service).** `[Likely]`
- **Serverless was pioneered by AWS Lambda, but now also includes anything that's managed: "databases, messaging, storage, etc."** `[Likely]`
- **Serverless does not mean there are no servers.** It means you just don't manage / provision / see them. `[Likely]`

### Serverless in AWS

| Service | What it is | Sheet |
|---|---|---|
| AWS Lambda | functions | this sheet |
| Amazon DynamoDB | NoSQL database | this sheet |
| Amazon Cognito | user identity | [section 20](#20-amazon-cognito-added-not-in-your-notes) |
| Amazon API Gateway | APIs | [section 18](#18-amazon-api-gateway) |
| Amazon S3 | object storage | [09](09-s3.md) |
| Amazon SNS & SQS | messaging | [12](12-integration-messaging.md) |
| Amazon Data Firehose (ex Kinesis Data Firehose) | stream delivery | [12](12-integration-messaging.md) |
| Aurora Serverless | relational DB that scales itself | [07](07-rds-aurora-elasticache.md) |
| AWS Step Functions | workflows | [section 19](#19-aws-step-functions) |
| AWS Fargate | serverless containers | [13](13-containers.md) |

All `[Likely]` (course list).

> **Corrections to your notes (section 1)**
> - Spelling: whcih → which, severs → servers, Thye → They, Functionas → Function as, Fargete → **Fargate**.
> - Name update: Kinesis Data Firehose is now **Amazon Data Firehose** (see sheet 12).

## 2. AWS Lambda: why, benefits, languages

Source: [What is Lambda?](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html) · [Lambda runtimes](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html) · [Container images](https://docs.aws.amazon.com/lambda/latest/dg/images-create.html) · [Lambda quotas](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html)

### Why AWS Lambda (EC2 vs Lambda)

| | Amazon EC2 | AWS Lambda |
|---|---|---|
| What | **virtual server** in the cloud | **virtual function**: no servers to manage! |
| Limited by | RAM and CPU | **time: short executions** (course 15 min; docs now 30 min, [section 5](#5-lambda-limits-per-region)) |
| Runs | **continuously** | **on demand** |
| Scaling | intervention to add / remove servers | **automated** |

All `[Likely]` (course slide), except the 30-minute docs value `[Certain]`.

### Benefits of AWS Lambda

- **Easy pricing:** pay per request and compute time. `[Certain]`
- **Free tier: 1,000,000 Lambda requests and 400,000 GB-seconds of compute time** per month. `[Certain]` ([pricing page](https://aws.amazon.com/lambda/pricing/))
- **Integrated with the whole AWS suite** of services. `[Likely]`
- **Integrated with many programming languages.** `[Certain]`
- **Easy monitoring through AWS CloudWatch.** `[Likely]`
- **Easy to get more resources per function: up to 10 GB of RAM** (docs: 10,240 MB). `[Certain]`
- **Increasing RAM also improves CPU and network!** `[Likely]` (course; well known, not re-read on the pages above)

### AWS Lambda language support

- **Node.js (JavaScript)** `[Certain]` (docs: nodejs22.x, nodejs24.x; nodejs26.x launching Nov 2026)
- **Python** `[Certain]` (python3.11 to 3.14; 3.15 launching Nov 2026)
- **Java** `[Certain]` (java8 to java25)
- **C# (.NET Core) / PowerShell** `[Likely]` for PowerShell (the docs runtime page lists **.NET** (dotnet10) but does not mention PowerShell)
- **Ruby** `[Certain]` (ruby3.3, 3.4, 4.0)
- **Custom Runtime API** (community supported, e.g. **Rust or Golang**). `[Certain]` Docs: for Go and Rust "use an OS-only runtime, such as `provided.al2023`". The old **go1.x runtime is deprecated** (Go itself still works on provided.al2023). Amazon Linux 2 reached end of life on 30 Jun 2026, so new functions should use AL2023 runtimes.
- **Lambda container image** `[Certain]`
  - The container image **must implement the Lambda Runtime API** (AWS base images already include the runtime interface client; other base images must add it).
  - Max **10 GB uncompressed**, Linux only, read-only file system, image stored in ECR in the same Region.
  - **ECS / Fargate is preferred for running arbitrary Docker images.** `[Likely]` (course advice)

> **Corrections to your notes (section 2)**
> - Spelling: Vertual → Virtual, Free tire → **free tier**, "400,000 GBs" → 400,000 **GB-seconds**, Custome → Custom, Conatiner → Container, impliment → implement, perferred → preferred.
> - **Lambda timeout:** the docs now allow 30 minutes ([section 5](#5-lambda-limits-per-region)).
> - **Runtimes:** PowerShell is not on the docs runtime list; Go runs on `provided.al2023` (go1.x deprecated).

## 3. Lambda integrations and examples

Source: course slides (v49), "AWS Lambda Integrations", "Example: Serverless Thumbnail creation", "Example: Serverless CRON Job" · [EventBridge Scheduler](https://docs.aws.amazon.com/scheduler/latest/UserGuide/what-is-scheduler.html)

![Lambda integrations, the serverless thumbnail example (S3 → Lambda → S3 + DynamoDB) and the serverless CRON job (EventBridge → Lambda)](diagrams/sls-02-lambda-examples.drawio.svg)

### AWS Lambda integrations: main ones

API Gateway · Kinesis · DynamoDB · S3 · CloudFront · CloudWatch Events / EventBridge · CloudWatch Logs · SNS · SQS · Cognito. `[Likely]` (course list)

### Example: serverless thumbnail creation (your heading was empty)

1. A user **uploads a new image to an S3 bucket**. `[Likely]`
2. The **S3 event triggers a Lambda function**. `[Likely]`
3. The function **creates a thumbnail** and **pushes the new thumbnail into S3** (a different bucket or prefix, so it doesn't re-trigger itself). `[Likely]`
4. It also **pushes metadata to DynamoDB**: image name, image size, creation date, etc. `[Likely]`

No servers wait for uploads: you pay only when an image arrives.

### Example: serverless CRON job (your heading was empty)

- **CloudWatch Events / EventBridge rule: trigger every 1 hour → Lambda function performs a task.** `[Likely]` (slide)
- Replaces an EC2 instance that only exists to run `cron`. `[Likely]`
- **Newer:** **EventBridge Scheduler** is the dedicated service for cron and rate schedules (time zones, one-time schedules, millions of schedules); EventBridge rules with a schedule still work. `[Likely]` (not re-read this session; see sheet 13's ECS schedule pattern)

> **Corrections to your notes (section 3)**
> - Spelling: ctreation → creation, DynomoDB → DynamoDB.
> - Filled the two empty example headings from the slides.

## 4. Lambda pricing

Source: [AWS Lambda pricing](https://aws.amazon.com/lambda/pricing/) · [Provisioned concurrency](https://docs.aws.amazon.com/lambda/latest/dg/provisioned-concurrency.html)

![Lambda execution and deployment limits, and the pricing per call and per duration](diagrams/sls-03-lambda-limits-pricing.drawio.svg)

| Pay per... | Free per month | Then | Tag |
|---|---|---|---|
| **Calls (requests)** | first **1,000,000 requests** | **$0.20 per 1 million** ($0.0000002 per request) | `[Certain]` |
| **Duration** (rounded up to **1 ms**) × memory | **400,000 GB-seconds** = 400,000 s at 1 GB = 3,200,000 s at 128 MB | **$0.0000166667 per GB-second** (x86) → **$1.00 ≈ 60,000 GB-seconds** | `[Certain]` |

- **It's usually very cheap to run AWS Lambda, so it's very popular.** `[Likely]`
- **Added from the docs:** `[Certain]`
  - **Init code is billed too:** "Duration charges apply to code that runs in the handler of a function as well as initialization code that is declared outside of the handler."
  - **Provisioned concurrency** is billed separately ($0.0000041667 per GB-s while enabled, plus a lower duration price), and the free tier doesn't apply to it.
  - An async event counts as 1 request per 256 KB.

**Worked example.** 3 million requests a month, 512 MB, 1 s each. Requests: 2M billable × $0.20 = $0.40. Duration: 3M × 0.5 GB × 1 s = 1,500,000 GB-s − 400,000 free = 1,100,000 × $0.0000166667 ≈ $18.33. Total ≈ $18.73.

> **Corrections to your notes (section 4)**
> - **"$1.00 for 600,000 DB-seconds" → about 60,000 GB-seconds.** "DB" is a typo for GB, and the 600,000 on the course slide is also off by 10x ($1 ÷ $0.0000166667 = 60,000).
> - Spelling: increment → increments, request → requests.

## 5. Lambda limits (per Region)

Source: [Lambda quotas](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html) · [Configure timeout](https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html)

Diagram: [section 4](#4-lambda-pricing).

### Execution

| Limit | Your notes / course | Docs (29 Nov 2026) | Tag |
|---|---|---|---|
| Memory allocation | 128 MB - 10 GB (1 MB increments) | 128 MB - 10,240 MB, 1 MB increments | `[Certain]` |
| **Maximum execution time** | **900 s (15 minutes)** | **1,800 s (30 minutes)**; 5,400 s (90 min) only for Lambda Managed Instances async / event source mapping invocations | `[Certain]` docs · `[Likely]` course |
| Environment variables | 4 KB | 4 KB total, all variables together | `[Certain]` |
| Disk in the "function container" (**/tmp**) | 512 MB - 10 GB | 512 MB - 10,240 MB | `[Certain]` |
| Concurrent executions | 1,000 (can be increased) | 1,000 per Region by default, "can be increased up to: tens of thousands"; **new accounts start lower** and AWS raises them with usage | `[Certain]` |
| Payload (added) | (not in your notes) | **6 MB** sync request and response · **1 MB** async | `[Certain]` |

### Deployment

| Limit | Value | Tag |
|---|---|---|
| Function deployment size (compressed .zip) | **50 MB** (direct upload; larger zips go through S3) | `[Certain]` |
| Uncompressed deployment (code + dependencies, incl. layers) | **250 MB** | `[Certain]` |
| Container image (added) | **10 GB** uncompressed | `[Certain]` |
| Layers (added) | **5** per function | `[Certain]` |
| /tmp | can be used to **load other files at startup** | `[Likely]` |
| Environment variables | **4 KB** | `[Certain]` |

> **Corrections to your notes (section 5)**
> - **/temp → /tmp.**
> - **Max execution time is 30 minutes in the docs now** (15 min in the course). For the exam, 15 minutes is probably still the expected answer.
> - Concurrency: 1,000 is the default **per Region per account**, new accounts may get less, and it can be raised to tens of thousands.
> - Added: 6 MB / 1 MB payloads, 10 GB container image, 5 layers.
> - Spelling: Maxixmum → Maximum.

## 6. Lambda concurrency and throttling

Source: [Lambda concurrency](https://docs.aws.amazon.com/lambda/latest/dg/lambda-concurrency.html) · [Reserved concurrency](https://docs.aws.amazon.com/lambda/latest/dg/configuration-concurrency.html) · [Async error handling](https://docs.aws.amazon.com/lambda/latest/dg/invocation-async-error-handling.html) · [Async invocation](https://docs.aws.amazon.com/lambda/latest/dg/invocation-async.html)

![Lambda concurrency: one function using all 1,000 throttles others; sync 429 vs async retries for 6 hours then DLQ; reserved vs provisioned; cold start vs warm vs provisioned](diagrams/sls-04-lambda-concurrency.drawio.svg)

### Concurrency and throttling

- **Concurrency limit: up to 1,000 concurrent executions** (default, per Region, shared by all functions in the account). `[Certain]`
- **You can set "reserved concurrency" at the function level (= limit).** `[Certain]` Docs: it "sets the maximum **and minimum**" for that function, so it is also a guarantee.
- **Each invocation over the concurrency limit triggers a "throttle".** `[Certain]`
- **Throttle behaviour:**
  - **Synchronous invocation → return ThrottleError - 429.** `[Likely]` (course; the API error is `TooManyRequestsException`, HTTP 429; not on the pages read)
  - **Asynchronous invocation → retry automatically and then go to the DLQ.** `[Certain]`
- **If you need a higher limit, open a support ticket** (today: a Service Quotas request). `[Certain]`
- **Added from the docs:** `[Certain]`
  - Scaling rate: each function can add **1,000 execution environments every 10 seconds**.
  - Requests per second are capped at **10 × your account concurrency**.

### Lambda concurrency issue

- **If you don't reserve (= limit) concurrency, one application can take all the capacity.** Example from the slide: many users → ALB → function A uses all 1,000 → your other functions (few users behind API Gateway, SDK / CLI calls) get **THROTTLED**: no Lambda executions are left to run them. `[Likely]`
- Fix: reserved concurrency on the noisy function (caps it) and on the critical one (guarantees it a share). `[Certain]`

### Concurrency and asynchronous invocations

- **If the function doesn't have enough concurrency available to process all events, additional requests are throttled.** `[Certain]`
- **For throttling errors (429) and system errors (500-series), Lambda returns the event to the queue and attempts to run the function again for up to 6 hours.** `[Certain]`
- **The retry interval increases exponentially from 1 second after the first attempt to a maximum of 5 minutes.** `[Certain]`
- **Added from the docs:** `[Certain]` unless marked
  - If the **function itself errors** on an async event, Lambda retries **2 more times** (1 minute, then 2 minutes apart).
  - Failed events go to a **dead-letter queue** (SQS or SNS) or an **on-failure destination**. Destinations take SQS, SNS, Lambda, EventBridge and S3 `[Likely]` (only SQS and EventBridge were named on the pages read).
  - Async events can be delivered **more than once**: make the function idempotent.

> **Corrections to your notes (section 6)**
> - Reserved concurrency is a **limit and a guarantee**, costs nothing, and Lambda always keeps **100** units unreserved for other functions.
> - Async: added the 2 retries for function errors and destinations.
> - Spelling: syncronous → synchronous, asyncronous → asynchronous, ahigher → a higher, becase → because, event → events.

## 7. Cold starts, provisioned and reserved concurrency

Source: [Execution environment lifecycle](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html) · [Provisioned concurrency](https://docs.aws.amazon.com/lambda/latest/dg/provisioned-concurrency.html) · [Reserved concurrency](https://docs.aws.amazon.com/lambda/latest/dg/configuration-concurrency.html)

Diagram: [section 6](#6-lambda-concurrency-and-throttling) (bottom row).

### Cold start

- **New instance → the code is loaded and the code outside the handler runs (init).** `[Certain]` Docs: the Init phase starts extensions, bootstraps the runtime and runs static code; **"The Init phase is limited to 10 seconds."**
- **If the init is large (code, dependencies, SDK...), this process can take some time.** `[Certain]`
- **The first request served by a new instance has higher latency than the rest.** `[Certain]` Docs: cold starts "typically occur in under 1% of invocations" and last "under 100 ms to over 1 second".
- Course note: **cold starts in a VPC were dramatically reduced in Oct-Nov 2019** (Hyperplane ENIs, [section 11](#11-lambda-networking-default-in-a-vpc-rds-proxy)). `[Likely]`

### Provisioned concurrency

- **Concurrency is allocated before the function is invoked (in advance).** `[Certain]` Docs: "pre-initialized execution environments".
- **So the cold start never happens and all invocations have low latency.** `[Certain]`
- **Application Auto Scaling can manage it (schedule or target utilization).** `[Certain]` Target tracking uses `LambdaProvisionedConcurrencyUtilization` (e.g. target 0.7).
- **Added:** it costs extra; it works only on a **published version or alias, not $LATEST**; it counts against your concurrency. `[Certain]`

### Reserved vs provisioned concurrency (your heading was empty)

| | Reserved concurrency | Provisioned concurrency |
|---|---|---|
| What | max (and min) instances for ONE function | instances **initialized in advance** |
| Fixes | one function starving others; protects a downstream DB | **cold starts** / latency |
| Cost | **no charge** | **extra charge** (per GB-s while enabled) |
| Limit | up to account concurrency − 100 | up to account concurrency − 100 |
| Version | function level | version or alias, not $LATEST |
| Set to 0 | function is throttled (switched off) | n/a |

All `[Certain]` ([reserved](https://docs.aws.amazon.com/lambda/latest/dg/configuration-concurrency.html), [provisioned](https://docs.aws.amazon.com/lambda/latest/dg/provisioned-concurrency.html)).

> **Corrections to your notes (section 7)**
> - Spelling: cide → code, "if the init" → If the init.
> - Filled the empty "Reserved and Provisioned Concurrency" heading (the slide only had a docs link).

## 8. Lambda SnapStart

Source: [Lambda SnapStart](https://docs.aws.amazon.com/lambda/latest/dg/snapstart.html) · [Execution environment lifecycle](https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtime-environment.html)

![SnapStart disabled (Init on every cold start) vs enabled (restore from a snapshot taken when the version was published), how it works, docs limits](diagrams/sls-05-lambda-snapstart.drawio.svg)

- **Improves your Lambda function's performance up to 10x at no extra cost for Java, Python & .NET.** `[Likely]` (course). Docs: startup goes "from several seconds to as low as sub-second"; **no extra cost only for Java**. Python and .NET pay for **caching** (per published version, minimum 3 hours) and each **restore**. `[Certain]`
- **When enabled, the function is invoked from a pre-initialized state (no function initialization from scratch).** `[Certain]`
- **When you publish a new version:** `[Certain]`
  - Lambda **initializes** your function.
  - Takes a **snapshot of the memory and disk state** of the initialized function.
  - The snapshot is **cached** for low-latency access.
- Lifecycle phases: **Init → Invoke → Shutdown**; with SnapStart, Init happens at publish time and invokes start with **Restore**. `[Certain]`
- **Added from the docs:** `[Certain]`
  - Runtimes: **Java 11+, Python 3.12+, .NET 8+**. Not Node.js, Ruby or OS-only runtimes.
  - Only on **published versions and aliases**, not `$LATEST`.
  - **Not compatible with provisioned concurrency, EFS, S3 Files, or /tmp larger than 512 MB.**
  - Uniqueness: anything unique created during init (IDs, secrets, random seeds) is shared by every restored copy; create it in the handler. Network connections from init may be dead after restore.

> **Corrections to your notes (section 8)**
> - **"No extra cost" is Java only.** Python and .NET pay caching + restore charges.
> - "Up to 10x" is the course's claim; the docs say "as low as sub-second".
> - Added runtime versions and the incompatibilities.

## 9. Customization at the edge

Source: [Choosing between CloudFront Functions and Lambda@Edge](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/edge-functions-choosing.html) · course slides (v49)

- **Many modern applications execute some form of logic at the edge.** `[Likely]`
- **Edge function:** `[Certain]`
  - code that you write and **attach to CloudFront distributions**
  - **runs close to your users** to minimize latency
- **CloudFront provides two types: CloudFront Functions and Lambda@Edge.** `[Certain]`
- **You don't have to manage any servers; deployed globally.** `[Certain]`
- **Use case: customize the CDN content.** `[Likely]`
- **Pay only for what you use. Fully serverless.** `[Certain]`

### CloudFront Functions & Lambda@Edge use cases

Website security and privacy · dynamic web application at the edge · search engine optimization (SEO) · intelligently route across origins and data centers · bot mitigation at the edge · real-time image transformation · A/B testing · user authentication and authorization · user prioritization · user tracking and analytics. `[Likely]` (course list)

> **Corrections to your notes (section 9)**
> - Spelling: CloudaFront → CloudFront, Roue → Route, Origin → Origins.

## 10. CloudFront Functions vs Lambda@Edge

Source: [Choosing between CloudFront Functions and Lambda@Edge](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/edge-functions-choosing.html) · [CloudFront Functions restrictions](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cloudfront-function-restrictions.html) · [Lambda@Edge restrictions](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/lambda-at-edge-function-restrictions.html) · [CloudFront quotas](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cloudfront-limits.html) · [CloudFront pricing](https://aws.amazon.com/cloudfront/pricing/)

![The four CloudFront triggers (viewer request/response, origin request/response), the CloudFront Functions vs Lambda@Edge table with docs values, and the use cases](diagrams/sls-06-cloudfront-functions-lambda-edge.drawio.svg)

### CloudFront Functions

- **Lightweight functions written in JavaScript.** `[Certain]` (docs: "ECMAScript 5.1 compliant"; runtime 2.0 adds newer features and is needed for KeyValueStore)
- **For high-scale, latency-sensitive CDN customizations.** `[Certain]`
- **Sub-ms startup times, millions of requests/second.** `[Certain]`
- **Used to change viewer requests and responses:** `[Certain]`
  - **Viewer request:** after CloudFront receives a request from a viewer
  - **Viewer response:** before CloudFront forwards the response to the viewer
- **Native feature of CloudFront** (manage the code entirely within CloudFront). `[Certain]`

### Lambda@Edge

- **Lambda functions written in Node.js or Python.** `[Certain]`
- **Scales to 1000s of requests/second.** `[Certain]` Docs: up to **10,000 requests per second per Region**.
- **Used to change CloudFront requests and responses:** `[Certain]`
  - **Viewer request:** after CloudFront receives a request from a viewer
  - **Origin request:** before CloudFront forwards the request to the origin
  - **Origin response:** after CloudFront receives the response from the origin
  - **Viewer response:** before CloudFront forwards the response to the viewer
- **Author your functions in one AWS Region (us-east-1), then CloudFront replicates them to its locations.** `[Certain]` Docs: must be a **numbered version** (not $LATEST or an alias).
- **Added (docs) — not supported on Lambda@Edge:** VPC access, environment variables, layers, container images, arm64, DLQs, X-Ray, provisioned concurrency, /tmp above 512 MB. `[Certain]`

### Comparison table

| | CloudFront Functions | Lambda@Edge |
|---|---|---|
| Runtime support | JavaScript `[Certain]` | Node.js, Python `[Certain]` |
| # of requests | millions of requests per second `[Certain]` | thousands per second; docs: 10,000 rps per Region `[Certain]` |
| CloudFront triggers | viewer request / response `[Certain]` (docs add a **connection request** event for mTLS: Connection Functions) | viewer request / response **and** origin request / response `[Certain]` |
| Max execution time | < 1 ms `[Likely]`; docs: "submillisecond", enforced as **compute utilization (0-100)** `[Certain]` | slide: 5-10 seconds `[Likely]`; **docs: up to 30 seconds for all four events** `[Certain]` |
| Max memory | 2 MB `[Certain]` | 128 MB (viewer) up to 10 GB / 10,240 MB (origin) `[Certain]` |
| Total package size | 10 KB `[Certain]` | slide: 1 MB - 50 MB `[Likely]`; **docs: 50 MB for viewer and origin** `[Certain]` |
| Network access | slide: no; **docs: one call per invocation to an origin on the same distribution** (`cf.fetch()`) `[Certain]` | yes, any destination `[Certain]` |
| File system access | no `[Certain]` | yes `[Certain]` |
| Access to the request body | no `[Certain]` | yes (with "include body": truncated at 40 KB viewer / 1 MB origin) `[Certain]` |
| Geolocation / device data (added) | yes | origin events only |
| KeyValueStore (added) | yes (runtime 2.0) | no |
| Pricing | free tier available (**2,000,000 invocations/month**), **$0.10 per 1M**; "1/6th price of @Edge" = request fee only `[Certain]` | no free tier, charged per request (**$0.60 per 1M**) & duration (**$0.00005001 per GB-s**) `[Certain]` |

### Use cases

| CloudFront Functions | Lambda@Edge |
|---|---|
| **Cache key normalization:** transform request attributes (headers, cookies, query strings, URL) to create an optimal cache key | **Longer execution time** (several ms) |
| **Header manipulation:** insert / modify / delete HTTP headers in the request or response | **Adjustable CPU or memory** |
| **URL rewrites or redirects** | Your code **depends on 3rd-party libraries** (e.g. AWS SDK to access other AWS services) |
| **Request authentication & authorization:** create and validate user-generated tokens (e.g. JWT) to allow/deny requests | **Network access** to use external services for processing |
| | **File system access or access to the body** of HTTP requests |

All `[Likely]` (course slide), consistent with the docs comparison page.

> **Corrections to your notes (section 10)**
> - **Lambda@Edge max execution time: docs say up to 30 s** for all four events (your note: 5-10 s, from the slide). **Package size: 50 MB** for viewer and origin (slide: 1 MB - 50 MB).
> - **CloudFront Functions network access is no longer a flat "no":** one `cf.fetch()` call to an origin of the same distribution.
> - **"1/6th the price"** compares request fees ($0.10 vs $0.60 per million); Lambda@Edge also charges duration.
> - Lambda@Edge scale: docs say 10,000 requests/s per Region.
> - Newer (docs): CloudFront **KeyValueStore** (data for CloudFront Functions) and **Connection Functions** (allow/deny during the mTLS handshake).
> - Spelling: Loghtweight → Lightweight, Responds → Response, forwords → forwards, responce/reponce → response, recives → receives, "Lambda#Edge" → Lambda@Edge, tire → tier, coockies → cookies, tocken → token, bocy → body, Pakage → Package, poer → per.

## 11. Lambda networking: default, in a VPC, RDS Proxy

Source: [Lambda in a VPC](https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc.html) · [Internet access for VPC functions](https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-internet.html) · [RDS Proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html)

![Lambda by default (AWS-owned VPC: internet and DynamoDB work, private RDS doesn't), Lambda in your VPC (ENI in your subnet, security groups), and Lambda with RDS Proxy](diagrams/sls-07-lambda-vpc-rds-proxy.drawio.svg)

### Lambda by default

- **By default, your Lambda function is launched outside your own VPC (in an AWS-owned VPC).** `[Certain]` (docs: Lambda's managed VPC is "not visible to customers")
- **Therefore, it cannot access resources in your VPC (RDS, ElastiCache, internal ELB...).** `[Certain]`
- It **can** reach the public internet and public AWS endpoints such as DynamoDB. `[Certain]` ("By default, Lambda functions have access to the public internet.")

### Lambda in VPC

- **You must define the VPC ID, the subnets and the security groups.** `[Certain]`
- **Lambda creates an ENI (Elastic Network Interface) in your subnets.** `[Certain]`
- **Added from the docs:** `[Certain]`
  - These are **Hyperplane ENIs**, created **when you configure the function** (one per subnet + security group combination, shared, up to 65,000 connections each), not per invocation. Idle ENIs are reclaimed after 14 days.
  - The execution role needs **`AWSLambdaVPCAccessExecutionRole`** (ec2:CreateNetworkInterface, DescribeNetworkInterfaces, DeleteNetworkInterface...).
  - Once in a VPC, the function **loses internet access** unless a **NAT gateway** (in a public subnet) routes it. "Connecting a function to a public subnet doesn't give it internet access or a public IP address."
  - For AWS services without internet: **VPC endpoints** (e.g. S3 gateway endpoint). `[Likely]`

### Lambda with RDS Proxy

- **If Lambda functions access your database directly, they may open too many connections under high load.** `[Certain]`
- **RDS Proxy:**
  - **Improves scalability by pooling and sharing DB connections.** `[Certain]`
  - **Improves availability by reducing failover time by up to 66% and preserving connections.** `[Likely]` (course; the 66% figure is not on the RDS Proxy page I read)
  - **Improves security by enforcing IAM authentication and storing credentials in Secrets Manager.** `[Certain]`
- **The Lambda function must be deployed in your VPC, because RDS Proxy is never publicly accessible.** `[Certain]` Docs: "The proxy can't be publicly accessible, although the database can be", and it must be in the same VPC as the database.

> **Corrections to your notes (section 11)**
> - Added: Hyperplane ENIs, the VPC execution role, and "VPC = no internet without NAT".
> - Spelling: Therefor → Therefore, to many → too many, hight → high, creadentials → credentials, "reducing by 66% the failover time" → reducing failover time by up to 66%.

## 12. Invoking Lambda from RDS & Aurora, and RDS event notifications

Source: [Invoking Lambda from RDS for PostgreSQL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL-Lambda.html) · [Aurora PostgreSQL](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/PostgreSQL-Lambda.html) · [Aurora MySQL](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraMySQL.Integrating.Lambda.html) · [RDS event notifications](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.overview.html) · [RDS event categories](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_Events.Messages.html)

![Invoke Lambda from inside the DB (INSERT → Lambda → SES email) vs RDS event notifications (instance events → SNS / EventBridge → SQS / Lambda)](diagrams/sls-08-rds-invoke-lambda-events.drawio.svg)

### Invoking Lambda from RDS & Aurora

- **Invoke Lambda functions from within your DB instance.** `[Certain]` (slide example: user registers → INSERT → Lambda → Amazon SES sends an email)
- **Allows you to process data events from within a database.** `[Certain]`
- **Supported from RDS for PostgreSQL and Aurora MySQL.** `[Certain]` Docs add **Aurora PostgreSQL** (11.9+). RDS for PostgreSQL 12.6+ and Aurora PostgreSQL use the **`aws_lambda` extension**; Aurora MySQL uses the native functions **`lambda_sync` / `lambda_async`**.
- **Must allow outbound traffic to your Lambda function from within your DB instance (public, NAT GW, VPC endpoint).** `[Certain]` (public instance: outbound TCP 443)
- **The DB instance must have the required permissions to invoke the Lambda function (Lambda resource-based policy & IAM policy).** `[Certain]` Docs: an IAM role trusted by `rds.amazonaws.com` with `lambda:InvokeFunction`, attached with `add-role-to-db-instance` (or `-db-cluster`) `--feature-name Lambda`.

### RDS event notifications

- **Notifications that tell information about the DB instance itself (created, stopped, started...).** `[Certain]`
- **You don't have any information about the data itself.** `[Certain]`
- **Subscribe to the following event categories: DB instance, DB snapshot, DB parameter group, DB security group, RDS Proxy, custom engine version.** `[Certain]` (these are the **source types**; the docs messages page also has DB cluster, DB cluster snapshot and blue/green deployment events). Categories inside them include availability, backup, configuration change, creation, deletion, failover, failure, low storage, maintenance, recovery, restoration.
- **Near real-time events (up to 5 minutes).** `[Certain]` ("might take up to five minutes"; order not guaranteed)
- **Send notifications to SNS or subscribe to events using EventBridge.** `[Certain]` for SNS; `[Likely]` for EventBridge (the docs show `aws.rds` events but the page I read only describes SNS subscriptions)

> **Corrections to your notes (section 12)**
> - **Aurora PostgreSQL also supports invoking Lambda** (not only RDS for PostgreSQL and Aurora MySQL).
> - Added "up to 5 minutes" and the cluster / blue-green event sources.
> - Spelling: Enpoint → Endpoint, infirmation → information, Subcribe → Subscribe, folloing → following.

## 13. Amazon DynamoDB basics

Source: [What is DynamoDB?](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html) · [Naming rules and data types](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.NamingRulesDataTypes.html) · [Table classes](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.TableClasses.html) · [Service quotas](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ServiceQuotas.html)

![DynamoDB overview, a table with partition key + sort key + attributes, provisioned vs on-demand capacity modes](diagrams/sls-09-dynamodb-basics-capacity.drawio.svg)

- **Fully managed, highly available, with replication across multiple AZs.** `[Certain]`
- **NoSQL database (not a relational database) with transaction support.** `[Certain]`
- **Scales to massive workloads; distributed database.** `[Certain]`
- **Millions of requests per second, trillions of rows, 100s of TB of storage.** `[Likely]`
- **Fast and consistent in performance (single-digit millisecond).** `[Certain]`
- **Integrated with IAM for security, authorization and administration.** `[Certain]`
- **Low cost and auto-scaling capabilities.** `[Certain]`
- **No maintenance or patching, always available.** `[Likely]`
- **Standard & Infrequent Access (IA) table classes.** `[Certain]` Docs: Standard is the default; **Standard-IA** is for tables where **storage is the dominant cost**. You can switch later.

### Basics

- **DynamoDB is made of tables.** `[Certain]`
- **Each table has a primary key** (decided at creation time: partition key, or partition key + sort key). `[Certain]`
- **Each table can have an infinite number of items (= rows).** `[Certain]`
- **Each item has attributes** (can be added over time, can be null). `[Certain]`
- **Maximum size of an item is 400 KB.** `[Certain]`
- **Data types supported:** `[Certain]`
  - **Scalar types:** String, Number, Binary, Boolean, Null
  - **Document types:** List, Map
  - **Set types:** String Set, Number Set, Binary Set
- **Therefore, in DynamoDB you can rapidly evolve schemas.** `[Certain]`

Slide example table: partition key `User_ID`, sort key `Game_ID`, attributes `Score`, `Result`.

> **Corrections to your notes (section 13)**
> - Spelling: DynomoDB → DynamoDB (everywhere), databas → database, sequerity → security, maintence → maintenance, "if an item" → of an item, Numbers → Number.
> - Added: the primary key is chosen at creation time.

## 14. DynamoDB read/write capacity modes

Source: [Capacity modes](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/capacity-mode.html) · [On-demand](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/on-demand-capacity-mode.html) · [Provisioned](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/provisioned-capacity-mode.html)

Diagram: [section 13](#13-amazon-dynamodb-basics) (bottom half).

- **Control how you manage your table's capacity (read/write throughput).** `[Certain]`

| | Provisioned mode | On-demand mode |
|---|---|---|
| Default? | course: **default** `[Likely]` · docs: no longer | docs: **"the default and recommended throughput option for most DynamoDB workloads"** `[Certain]` |
| How | you specify reads/writes per second; **plan capacity beforehand** `[Certain]` | reads/writes **scale up/down automatically** with your workload; no planning `[Certain]` |
| Pay for | provisioned **RCU & WCU** `[Certain]` | **what you use** (per request); more expensive per request for steady traffic `[Certain]` |
| Scaling | optional **auto scaling** of RCU & WCU (target ~70%) `[Certain]` | instantly up to **2x the previous peak**; optional **max throughput** cap `[Certain]` |
| Best for | steady, predictable traffic | **unpredictable workloads, steep sudden spikes** `[Certain]` |

- **Added from the docs:** `[Certain]`
  - **1 RCU** = 1 strongly consistent read/s (or 2 eventually consistent) of an item up to **4 KB**. **1 WCU** = 1 write/s of up to **1 KB**.
  - Switch provisioned → on-demand **up to 4 times in 24 hours**; on-demand → provisioned any time.

> **Corrections to your notes (section 14)**
> - **On-demand is now the default and recommended mode** (course and your note: provisioned is the default). Exam questions may still say provisioned is the default.
> - Added RCU/WCU sizes and the switching rule.

## 15. DynamoDB Accelerator (DAX) vs ElastiCache

Source: [DAX](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DAX.html) · [DAX concepts](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DAX.concepts.html) · [DAX cluster](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DAX.concepts.cluster.html)

![DAX cluster between the app and DynamoDB; DAX (individual objects, query & scan cache) vs ElastiCache (aggregation results)](diagrams/sls-10-dax-vs-elasticache.drawio.svg)

### DynamoDB Accelerator (DAX)

- **Fully managed, highly available, seamless in-memory cache for DynamoDB.** `[Certain]`
- **Helps solve read congestion by caching.** `[Certain]`
- **Microseconds latency for cached data.** `[Certain]`
- **Doesn't require application logic modification (compatible with existing DynamoDB APIs).** `[Certain]` (you switch to the DAX client)
- **5 minutes TTL for cache (default).** `[Certain]` (item cache)
- **Added from the docs:** `[Certain]`
  - Serves **eventually consistent** reads; **strongly consistent reads pass through** to DynamoDB and are not cached.
  - **Write-through**: writes go to DynamoDB, then DAX.
  - Runs in **your VPC**; up to **11 nodes** (1 primary + 10 read replicas); production: at least 3 nodes in different AZs.

### DAX vs ElastiCache (your heading was empty)

| | DAX | ElastiCache |
|---|---|---|
| Caches | **individual objects** (item cache) and **query & scan results** | anything your app decides, e.g. **aggregation results** |
| Works with | DynamoDB only | any data source |
| Code change | almost none (same DynamoDB API) | your code reads/writes the cache |
| Pick when | read-heavy DynamoDB, microseconds, no rewrite | cache computed results or data from many sources |

From the slide: the app talks to **DAX** for individual objects and query/scan caching, and stores **aggregation results** in **ElastiCache**: you can use both. `[Likely]`

> **Corrections to your notes (section 15)**
> - Filled the empty "DAX vs ElastiCache" heading.
> - Added: DAX caches eventually consistent reads only.

## 16. DynamoDB Streams, Global Tables, TTL

Source: [DynamoDB Streams](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Streams.html) · [Kinesis Data Streams for DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/kds.html) · [Global tables](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GlobalTables.html) · [How global tables work](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/V2globaltables_HowItWorks.html) · [TTL](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/TTL.html)

![DynamoDB Streams (24 h) and Kinesis Data Streams (up to 1 year) feeding Lambda, KCL and Firehose; Global Tables two-way replication; TTL with an epoch expiry attribute](diagrams/sls-11-dynamodb-streams-global-ttl.drawio.svg)

### Stream processing

- **Ordered stream of item-level modifications (create/update/delete) in a table.** `[Certain]` (ordered **per item**)
- **Use cases:** `[Likely]`
  - react to changes in real time (e.g. welcome email to new users)
  - real-time usage analytics
  - insert into derivative tables
  - implement cross-Region replication
  - invoke AWS Lambda on changes to your DynamoDB table

| | DynamoDB Streams | Kinesis Data Streams (newer) |
|---|---|---|
| Retention | **24 hours** `[Certain]` | **1 year** `[Likely]` (Kinesis max retention, see [sheet 12](12-integration-messaging.md)) |
| Consumers | **limited** (docs: no more than 2 readers per shard) `[Certain]` | **high number** `[Likely]` |
| Process with | **Lambda triggers** or the **DynamoDB Streams Kinesis adapter** (KCL) `[Certain]` | Lambda, Kinesis Data Analytics (now **Managed Service for Apache Flink**), Kinesis Data Firehose (now **Amazon Data Firehose**), Glue Streaming ETL... `[Likely]` |
| Order / duplicates (docs) | ordered per item, each record once `[Certain]` | records may be out of order or duplicated `[Certain]` |

**DynamoDB Streams diagram (slide):** app → table (create/update/delete) → DynamoDB Streams → Lambda (messaging, notifications → SNS) or KCL adapter (filtering, transforming → another DDB table); table → Kinesis Data Streams → Data Firehose → Redshift (analytics), S3 (archiving), OpenSearch (indexing). `[Likely]`

### DynamoDB Global Tables

- **Make a DynamoDB table accessible with low latency in multiple Regions.** `[Certain]`
- **Active-active replication.** `[Certain]`
- **Applications can READ and WRITE to the table in any Region.** `[Certain]`
- **Must enable DynamoDB Streams as a prerequisite.** `[Likely]` (course). Docs (current version 2019.11.21): Streams are **enabled automatically** on MREC replicas and can't be turned off. `[Certain]`
- **Added from the docs:** `[Certain]`
  - **MREC** (multi-Region eventual consistency, default): last writer wins, replication "typically within a second or less".
  - **MRSC** (multi-Region strong consistency): exactly **3 Regions**; the mode can't be changed after creation.

### DynamoDB Time to Live (TTL)

- **Automatically delete items after an expiry timestamp.** `[Certain]` (a **Number** attribute in **Unix epoch seconds**)
- **Use cases:** reduce stored data by keeping only current items, adhere to regulatory obligations, web session handling... `[Certain]`
- **Added from the docs:** `[Certain]`
  - Deleted **"within a few days"** of expiry, not instantly: expired items still show in reads until then, so filter them out.
  - **No WCU consumed** for TTL deletes (except replica deletes in global tables).
  - TTL deletes appear in Streams as **service deletions**.

> **Corrections to your notes (section 16)**
> - **Global Tables: you no longer enable Streams yourself** (current version does it); MRSC is new.
> - **TTL is not instant:** within a few days.
> - Names: Kinesis Data Analytics → Managed Service for Apache Flink; Kinesis Data Firehose → Amazon Data Firehose.
> - Spelling: numbers → number, Kineis → Kinesis, pre-reuisite → prerequisite, "current time" → current items.

## 17. DynamoDB backups and S3 integration

Source: [Point-in-time recovery](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Point-in-time-recovery.html) · [Export to S3](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/S3DataExport.HowItWorks.html) · [Import from S3](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/S3DataImport.HowItWorks.html) · [Import errors](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/S3DataImport.Validation.html)

![PITR (35 days, new table), on-demand backups (AWS Backup), export to S3 + Athena, import from S3 into a new table](diagrams/sls-12-dynamodb-backup-s3.drawio.svg)

### Backups for disaster recovery

- **Continuous backups using point-in-time recovery (PITR):**
  - **Optionally enabled for the last 35 days.** `[Certain]` Docs: the recovery period is now **configurable from 1 to 35 days** (default 35), per-second granularity.
  - **Point-in-time recovery to any time within the backup window.** `[Certain]`
  - **The recovery process creates a new table.** `[Certain]` (cross-Region restore supported)
- **On-demand backups:**
  - **Full backups for long-term retention, until explicitly deleted.** `[Likely]`
  - **Don't affect performance or latency.** `[Likely]`
  - **Can be configured and managed in AWS Backup** (enables cross-Region copy). `[Likely]`
  - **The recovery process creates a new table.** `[Likely]`

### Integration with Amazon S3

- **Export to S3** (**must enable PITR**): `[Certain]`
  - works for any point in time in the last 35 days
  - **doesn't affect the read capacity** of your table (no RCU)
  - perform data analysis on top of DynamoDB (e.g. query with **Athena**)
  - retain snapshots for auditing
  - ETL on top of S3 data before importing back into DynamoDB
  - export in **DynamoDB JSON or ION** format
  - docs add **incremental exports** (only changes in a time window)
- **Import from S3:** `[Certain]`
  - import **CSV, DynamoDB JSON or ION** (GZIP or ZSTD compressed allowed)
  - **doesn't consume any write capacity**
  - **creates a new table**
  - **import errors are logged in CloudWatch Logs** (log group `/aws-dynamodb/imports`)

> **Corrections to your notes (section 17)**
> - **Export to S3 requires PITR** (missing from your note).
> - PITR window is now configurable (1-35 days).
> - Spelling: proccess → process, explicitely → explicitly, configure → configured.

## 18. Amazon API Gateway

Source: [Endpoint types](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-endpoint-types.html) · [Quotas](https://docs.aws.amazon.com/apigateway/latest/developerguide/limits.html) · [REST vs HTTP APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html) · [Caching](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-caching.html) · [Throttling](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html) · [Custom domains](https://docs.aws.amazon.com/apigateway/latest/developerguide/how-to-custom-domains.html)

![Serverless API example (client → API Gateway → Lambda → DynamoDB), features, integrations, endpoint types and security](diagrams/sls-13-api-gateway.drawio.svg)

- **AWS Lambda + API Gateway: no infrastructure to manage.** `[Likely]`
- **Support for the WebSocket protocol.** `[Certain]`
- **Handle API versioning (v1, v2...).** `[Likely]`
- **Handle different environments (dev, test, prod...)** (stages). `[Likely]`
- **Handle security (authentication and authorization).** `[Certain]`
- **Create API keys, handle request throttling.** `[Certain]` Docs: account default **10,000 requests/s with a burst of 5,000** per Region (can be raised).
- **Swagger / OpenAPI import to quickly define APIs.** `[Likely]`
- **Transform and validate requests and responses.** `[Likely]`
- **Generate SDK and API specifications.** `[Likely]`
- **Cache API responses.** `[Certain]` Docs: TTL **300 s default, 3,600 s max**; only GET is cached by default; REST APIs only.

### API Gateway integrations (high level)

- **Lambda function** `[Likely]`
  - invoke a Lambda function
  - easy way to expose a REST API backed by AWS Lambda
- **HTTP** `[Likely]`
  - expose HTTP endpoints in the backend
  - example: internal HTTP API on premises, Application Load Balancer...
  - why? add rate limiting, caching, user authentication, API keys, etc.
- **AWS service** `[Likely]`
  - expose any AWS API through the API Gateway
  - example: start an AWS Step Functions workflow, post a message to SQS
  - why? add authentication, deploy publicly, rate control...
- **Example (AWS service integration):** client → API Gateway (send requests) → Kinesis Data Streams (records) → Data Firehose → Amazon S3 (store .json files). `[Likely]`

### Endpoint types

| Type | For | How | Tag |
|---|---|---|---|
| **Edge-optimized** (default for REST APIs) | global clients | requests routed through **CloudFront edge locations** (improves latency); the API still lives in **only one Region** | `[Certain]` |
| **Regional** | clients in the same Region | could manually combine with CloudFront (more control over caching and distribution); **HTTP APIs are Regional only** | `[Certain]` |
| **Private** | inside your VPC | only via an **interface VPC endpoint (ENI)**; a **resource policy** defines access | `[Certain]` endpoint · `[Likely]` resource policy |

### Security

- **User authentication through:** `[Likely]`
  - **IAM roles** (useful for internal applications)
  - **Cognito** (identity for external users, e.g. mobile users)
  - **Custom authorizer** (your own logic; a Lambda authorizer)
- **Custom domain name HTTPS through integration with AWS Certificate Manager (ACM):** `[Likely]` (well-known rule; the custom-domain page I read doesn't spell out the Region rule)
  - **edge-optimized endpoint → certificate must be in us-east-1**
  - **Regional endpoint → certificate must be in the API Gateway Region**
  - **must set up a CNAME or A-alias record in Route 53**
- **Added (docs): REST API vs HTTP API.** Only **REST APIs** have API keys + usage plans, per-client throttling, caching, request validation, resource policies, AWS WAF and private endpoints. HTTP APIs are simpler and cheaper. `[Certain]`

> **Corrections to your notes (section 18)**
> - Added: throttling and cache defaults, HTTP APIs Regional only, REST-only features.
> - Spelling: Autherization → Authorization, backed → backend, Opimized → Optimized, gloal → global, Cloud manully → Could manually, Enpoint → Endpoint.

## 19. AWS Step Functions

Source: [Choosing workflow type](https://docs.aws.amazon.com/step-functions/latest/dg/choosing-workflow-type.html) · [Service integration patterns](https://docs.aws.amazon.com/step-functions/latest/dg/connect-to-resource.html)

![Step Functions workflow example with choice and human approval, Standard vs Express, and Amazon Cognito user pools vs identity pools](diagrams/sls-14-step-functions-cognito.drawio.svg)

- **Build serverless visual workflows to orchestrate your Lambda functions.** `[Certain]`
- **Features: sequence, parallel, conditions, timeouts, error handling...** `[Certain]`
- **Can integrate with EC2, ECS, on-premises servers, API Gateway, SQS queues, etc.** `[Certain]` Docs: **over 200 services** through AWS SDK integrations.
- **Possibility of implementing a human approval feature.** `[Certain]` (wait for a callback with a **task token**)
- **Use cases: order fulfillment, data processing, web applications, any workflow.** `[Likely]`
- **Added from the docs:** `[Certain]`

| | Standard | Express |
|---|---|---|
| Max duration | **1 year** | **5 minutes** |
| Execution | exactly-once | at-least-once (async) / at-most-once (sync) |
| Priced by | state transitions | number of executions, duration, memory |
| Callback / .sync | yes | no |
| Use for | long-running, auditable workflows, human approval | high-volume event processing |

> **Corrections to your notes (section 19)**
> - Added Standard vs Express and the integration patterns.
> - Spelling: implimenting → implementing.

## 20. Amazon Cognito (added: not in your notes)

Source: [What is Amazon Cognito?](https://docs.aws.amazon.com/cognito/latest/developerguide/what-is-amazon-cognito.html) · course slides (v49), section 16

Diagram: [section 19](#19-aws-step-functions) (bottom half).

- **Give users an identity to interact with your web or mobile application.** `[Certain]`
- **Cognito User Pools (CUP):** `[Certain]`
  - sign-in functionality for app users; docs: "a user directory" that issues **JWTs** (OIDC)
  - integrate with **API Gateway & Application Load Balancer**
  - user features: serverless database of users, username (or email) / password, password reset, email & phone verification, **MFA**, federated identities (Facebook, Google, SAML...) `[Likely]`
  - flow: app authenticates with the user pool → gets a token → passes it to API Gateway / ALB, which evaluates it → backend `[Likely]`
- **Cognito Identity Pools (federated identity):** `[Certain]`
  - provide **temporary AWS credentials** to users so they can access AWS resources **directly** (or through API Gateway)
  - user sources: Cognito user pools, 3rd-party logins, etc.; also **guest** users
  - the IAM policies are defined in Cognito and can be customized per `user_id` for fine-grained control (e.g. **row-level security in DynamoDB**, own S3 prefix); default IAM roles for authenticated and guest users `[Likely]`
- **Cognito vs IAM:** "hundreds of users", "mobile users", "authenticate with SAML" → **Cognito**. `[Likely]`

## 21. SAA exam traps

1. **"Run code on an event without servers, short tasks" → Lambda.** Longer than **15 min** (exam) or needs > 10 GB RAM → ECS/Fargate, Batch or EC2.
2. **Big dependencies / > 250 MB unzipped → container image (10 GB) or layers.**
3. **One function starves the others / protect the DB from too many invocations → reserved concurrency.**
4. **Remove cold starts, steady low latency → provisioned concurrency** (Application Auto Scaling on a schedule for business hours).
5. **Java (or Python/.NET) slow start, cheapest fix → SnapStart.** Not with provisioned concurrency or EFS.
6. **Sync invoke over the limit → 429. Async → retries up to 6 h, then DLQ / on-failure destination.**
7. **Lambda can't reach RDS/ElastiCache → configure VPC, subnets, security groups. Lambda in VPC can't reach the internet → NAT gateway** (not a public subnet).
8. **"Too many DB connections from Lambda" / faster failover → RDS Proxy** (Lambda must be in the VPC).
9. **Run code when a row is inserted in RDS PostgreSQL / Aurora → invoke Lambda from the DB.** Notified about failover/snapshots → **RDS event notifications**.
10. **Header rewrite, URL redirect, JWT check, cache key, millions rps, cheapest → CloudFront Functions.** Needs network, body, SDK, more time → **Lambda@Edge** (created in **us-east-1**).
11. **Serverless NoSQL, key-value, single-digit ms → DynamoDB.** Item > 400 KB → store in S3, keep the key.
12. **Spiky / unknown traffic → on-demand. Steady → provisioned + auto scaling.**
13. **DynamoDB read-heavy, microseconds, no code change → DAX.** Cache aggregates → ElastiCache.
14. **React to DynamoDB changes → Streams + Lambda.** Retention > 24 h or many consumers → Kinesis Data Streams.
15. **Multi-Region active-active reads AND writes → Global Tables.** Expire data for free → **TTL**.
16. **Undo a bad write from an hour ago → PITR restore (new table).** Long-term / cross-account backups → AWS Backup.
17. **Analyse DynamoDB data without using RCU → export to S3 (PITR on) + Athena.**
18. **Serverless REST API → API Gateway + Lambda + DynamoDB.** API keys, usage plans, caching, WAF → REST API.
19. **Edge-optimized custom domain → ACM cert in us-east-1.** API only from the VPC → private endpoint.
20. **Orchestrate Lambdas with retries/branches/human approval → Step Functions.** Days-long → Standard; high-volume short → Express.
21. **App users sign in → Cognito user pool. App users need temporary AWS credentials to S3/DynamoDB → identity pool.**
22. **Scheduled task every hour, no server → EventBridge (Scheduler) → Lambda.**

## Corrections to your notes (all in one place)

1. **Lambda max timeout: docs now 1,800 s (30 min)**; course 900 s (15 min).
2. **"$1.00 for 600,000 DB-seconds" → ≈ 60,000 GB-seconds** ($0.0000166667 per GB-s; the slide is also wrong).
3. **"1000 concurrency"** is the default per Region; new accounts may get less; raise to tens of thousands; each function scales 1,000 environments per 10 s.
4. **Reserved concurrency is a limit AND a guarantee**, free; 100 units always stay unreserved.
5. **Async: function errors retried 2 times**; on-failure destinations added; duplicates possible.
6. **SnapStart: free only for Java**; Python 3.12+ / .NET 8+ pay caching + restore; not with provisioned concurrency, EFS, S3 Files, /tmp > 512 MB; "10x" is course wording.
7. **Runtimes:** PowerShell not on the docs list; Go/Rust on `provided.al2023`; go1.x deprecated; AL2 ended 30 Jun 2026.
8. **Lambda@Edge: up to 30 s and 50 MB** for all triggers (slide: 5-10 s, 1-50 MB); 10,000 rps per Region; no VPC/env vars/layers/images/arm64.
9. **CloudFront Functions: one network call** to an origin of the same distribution; ES 5.1 / runtime 2.0; KeyValueStore; Connection Functions (mTLS). "1/6th price" = request fee only.
10. **Lambda in VPC:** Hyperplane ENIs at configuration time; VPC role; no internet without NAT.
11. **RDS Proxy "66%"** is course-only (`[Likely]`).
12. **Invoking Lambda: Aurora PostgreSQL too.**
13. **RDS events: up to 5 minutes**; cluster and blue/green sources too.
14. **DynamoDB on-demand is now the default and recommended mode.**
15. **Global Tables: Streams enabled automatically**; MREC vs MRSC (3 Regions).
16. **TTL deletes within a few days**, no WCU.
17. **PITR 1-35 days configurable; export needs PITR**; incremental export.
18. **Names:** Kinesis Data Firehose → Amazon Data Firehose; Kinesis Data Analytics → Managed Service for Apache Flink.
19. **Fargete → Fargate; /temp → /tmp.**
20. **Empty headings filled:** thumbnail example, CRON job, reserved vs provisioned, DAX vs ElastiCache. **Cognito added** (section 16 of the course, not in your notes).
21. Added from the docs or course: payload limits, layers, container image size, RCU/WCU, DAX consistency, API Gateway throttling/caching/REST vs HTTP, Step Functions Standard vs Express.
22. Spelling (all sections): whcih, severs, Thye, Functionas, Fargete, Vertual, tire, Custome, Conatiner, impliment, perferred, DynomoDB, ctreation, Maxixmum, syncronous, asyncronous, ahigher, becase, cide, CloudaFront, Roue, Loghtweight, forwords, responce, reponce, recives, coockies, tocken, bocy, Pakage, poer, Therefor, hight, creadentials, Enpoint, infirmation, Subcribe, folloing, databas, sequerity, maintence, Kineis, pre-reuisite, proccess, explicitely, Autherization, Opimized, gloal, manully, implimenting.

## Interview questions

Practise these out loud. Only claim what you have done: your projects ran on EKS, so for Lambda say "I'd do" unless you used it.

**1. When would you NOT use Lambda?**
<details><summary>Model answer</summary>

When a job runs longer than the timeout (15 minutes classically, 30 now), needs more than 10 GB of memory or a GPU, holds long-lived connections (WebSockets to a server process, big connection pools), or runs at a steady high load all day, where containers on ECS/EKS or EC2 are cheaper per request. I'd also avoid it when cold starts break a latency SLO and provisioned concurrency would cost more than a small container service.
</details>

**2. Users complain the first request to an API is slow. It's API Gateway + a Java Lambda. What do you do?**
<details><summary>Model answer</summary>

That's a cold start. First, measure: CloudWatch `Init Duration` in the REPORT log line, or X-Ray. Then: shrink the init (fewer dependencies, lazy-load SDK clients), give it more memory (more CPU), and turn on SnapStart (free for Java, needs a published version/alias). If it must be consistently fast, use provisioned concurrency on the alias, scaled by Application Auto Scaling on a schedule for business hours. SnapStart and provisioned concurrency can't be combined.
</details>

**3. A Lambda function writing to RDS takes the database down during a traffic spike. Fix it.**
<details><summary>Model answer</summary>

Each concurrent Lambda opens its own DB connection, so 1,000 concurrent invocations means up to 1,000 connections. Fixes: put RDS Proxy in front (connection pooling, IAM auth, Secrets Manager; the function must be in the VPC), cap the function with reserved concurrency so it can't exceed what the DB can take, and for writes that can wait, put SQS in front and let Lambda drain the queue with a controlled batch size and concurrency.
</details>

**4. Design a serverless image-upload pipeline.**
<details><summary>Model answer</summary>

Client gets a pre-signed URL (API Gateway + Lambda, user authenticated by a Cognito user pool), uploads straight to S3. The S3 event triggers a Lambda that makes the thumbnail into another bucket/prefix (so it doesn't loop) and writes metadata to DynamoDB (on-demand). CloudFront serves the images. Failures go to an SQS DLQ/on-failure destination with an alarm. For fan-out (thumbnail + virus scan + indexing), S3 → SNS or EventBridge → several consumers.
</details>

**5. DynamoDB table throttles on reads during a sale. Options?**
<details><summary>Model answer</summary>

Check whether it's the table limit or a hot partition key (CloudWatch: ThrottledRequests, contributor insights). For capacity: switch to on-demand or raise provisioned RCU / auto scaling limits. For read-heavy hot items: DAX (microseconds, same API, eventually consistent). For a hot key: better key design (spread the writes, add a suffix). Use eventually consistent reads where possible: half the RCU.
</details>

**6. How do you run a job every night without a server?**
<details><summary>Model answer</summary>

EventBridge Scheduler (or an EventBridge cron rule) → Lambda if it finishes inside the timeout; → ECS Fargate task or Step Functions if it's longer or has several steps. Add a DLQ/failure destination and a CloudWatch alarm on errors so a silent failure gets noticed.
</details>

**7. Lambda@Edge or CloudFront Functions to add security headers to every response?**
<details><summary>Model answer</summary>

CloudFront Functions on the viewer response: it's a simple header change, runs in under a millisecond at millions of requests per second, and costs $0.10 per million vs $0.60 + duration. Lambda@Edge only if I needed the request body, an external call, more time or origin-side triggers.
</details>

## From-memory drill

Cover the page. Answer out loud or type the answer, then open it.

**1. What is serverless, and name eight AWS serverless services.**
<details><summary>Answer</summary>

Developers don't manage servers; they just deploy code/functions. Started as FaaS (Lambda), now anything managed. Servers exist, you just don't see them. Lambda, DynamoDB, Cognito, API Gateway, S3, SNS & SQS, Data Firehose, Aurora Serverless, Step Functions, Fargate.
</details>

**2. EC2 vs Lambda in four lines.**
<details><summary>Answer</summary>

EC2: virtual server, limited by RAM/CPU, runs continuously, scaling needs intervention. Lambda: virtual function, limited by time (short), runs on demand, scaling automated.
</details>

**3. Lambda pricing: free tier, request price, duration price, what $1 buys.**
<details><summary>Answer</summary>

1M requests + 400,000 GB-s free per month. $0.20 per 1M requests. $0.0000166667 per GB-s (x86), billed per 1 ms. $1 ≈ 60,000 GB-s (not 600,000). 400,000 GB-s = 400,000 s at 1 GB or 3,200,000 s at 128 MB.
</details>

**4. Lambda limits: memory, timeout (course and docs), env vars, /tmp, concurrency, zip, unzipped, image, payloads.**
<details><summary>Answer</summary>

128 MB-10,240 MB (1 MB steps); 900 s course / 1,800 s docs; 4 KB; /tmp 512 MB-10 GB; 1,000 per Region (raise); 50 MB zipped, 250 MB unzipped incl. layers; image 10 GB; 6 MB sync, 1 MB async; 5 layers.
</details>

**5. What happens when a sync and an async invocation are throttled?**
<details><summary>Answer</summary>

Sync: 429 (TooManyRequestsException / ThrottleError), caller retries. Async: event goes back to the queue, retried for up to 6 hours with backoff 1 s → 5 min, then DLQ or on-failure destination. Function errors on async: 2 retries.
</details>

**6. Reserved vs provisioned concurrency: what, cost, problem solved.**
<details><summary>Answer</summary>

Reserved: max + guaranteed instances for one function, free, stops one function starving others (keeps 100 unreserved). Provisioned: pre-initialized environments, extra cost, removes cold starts, managed by Application Auto Scaling, versions/aliases only.
</details>

**7. What is a cold start, and three ways to reduce it?**
<details><summary>Answer</summary>

New environment: download code, start runtime, run init code outside the handler (max 10 s); first request slower. Reduce: smaller init/dependencies, more memory, SnapStart (Java/Python/.NET), provisioned concurrency.
</details>

**8. SnapStart: how it works, runtimes, cost, three incompatibilities.**
<details><summary>Answer</summary>

On publishing a version, Lambda inits the function, snapshots memory + disk, caches it; invokes restore from it. Java 11+, Python 3.12+, .NET 8+. Free for Java; Python/.NET pay caching + restore. Not with provisioned concurrency, EFS/S3 Files, /tmp > 512 MB; not on $LATEST.
</details>

**9. Name the four CloudFront triggers and which product can use which.**
<details><summary>Answer</summary>

Viewer request, origin request, origin response, viewer response. CloudFront Functions: viewer only. Lambda@Edge: all four.
</details>

**10. CloudFront Functions vs Lambda@Edge: runtime, scale, time, memory, package, network, body, price.**
<details><summary>Answer</summary>

CFF: JavaScript, millions rps, sub-ms, 2 MB, 10 KB, one call to own origin only, no body, $0.10/1M with 2M free. L@E: Node.js/Python, 10,000 rps per Region, up to 30 s (slide 5-10 s), 128 MB viewer / 10 GB origin, 50 MB (slide 1-50 MB), network + FS, body yes, $0.60/1M + duration, no free tier, author in us-east-1.
</details>

**11. Why can't a default Lambda reach RDS, and how do you fix it? What breaks after the fix?**
<details><summary>Answer</summary>

Default Lambda runs in an AWS-owned VPC. Configure VPC ID, subnets, security groups: Lambda creates Hyperplane ENIs in your subnets (role AWSLambdaVPCAccessExecutionRole). After that it has no internet: add a NAT gateway (public subnet doesn't help) or VPC endpoints.
</details>

**12. Three benefits of RDS Proxy for Lambda and the one requirement.**
<details><summary>Answer</summary>

Scalability (pooling/sharing connections), availability (failover time cut up to 66%, connections preserved), security (IAM auth, Secrets Manager). Lambda must be in the VPC: the proxy is never public.
</details>

**13. Invoking Lambda from RDS vs RDS event notifications.**
<details><summary>Answer</summary>

Invoke from DB: data events, RDS for PostgreSQL, Aurora MySQL (+ Aurora PostgreSQL), needs outbound network (public/NAT/VPC endpoint) and IAM role + Lambda resource policy. Event notifications: about the instance (created, stopped, failover...), no data, categories DB instance/snapshot/parameter group/security group/RDS Proxy/CEV, up to 5 min, to SNS or EventBridge.
</details>

**14. DynamoDB in 8 facts.**
<details><summary>Answer</summary>

Fully managed, multi-AZ; NoSQL with transactions; millions rps, trillions of rows; single-digit ms; IAM; tables with a primary key (partition [+ sort]); item max 400 KB; scalar/document/set types; Standard and Standard-IA classes.
</details>

**15. Provisioned vs on-demand, and which is default today?**
<details><summary>Answer</summary>

Provisioned: plan RCU/WCU, pay for provisioned, optional auto scaling, steady traffic. On-demand: auto scales, pay per request, spiky/unknown traffic. Docs: on-demand is default and recommended (course says provisioned). 1 RCU = 4 KB strong read/s, 1 WCU = 1 KB write/s.
</details>

**16. DAX: what, latency, TTL, consistency. DAX vs ElastiCache.**
<details><summary>Answer</summary>

Managed in-memory cache for DynamoDB, microseconds, same API, item cache TTL 5 min, eventually consistent reads only (strong reads pass through), write-through. DAX: individual items + query/scan cache; ElastiCache: aggregation results / any data.
</details>

**17. DynamoDB Streams vs Kinesis Data Streams; Global Tables; TTL.**
<details><summary>Answer</summary>

Streams: 24 h, limited consumers, Lambda triggers/KCL adapter. KDS: up to 1 year, many consumers, Lambda/Flink/Firehose/Glue. Global Tables: multi-Region active-active reads and writes; Streams needed (course), auto-enabled now; MREC LWW ~1 s or MRSC 3 Regions. TTL: delete after epoch-seconds timestamp, within a few days, no WCU.
</details>

**18. DynamoDB backups and S3 integration.**
<details><summary>Answer</summary>

PITR: last 35 days (1-35 configurable), restore to new table. On-demand: full, kept until deleted, no performance impact, AWS Backup (cross-Region), new table on restore. Export (needs PITR): last 35 days, no RCU, DynamoDB JSON/ION, full or incremental. Import: CSV/DynamoDB JSON/ION, no WCU, new table, errors in CloudWatch Logs.
</details>

**19. API Gateway: features, three integration types, three endpoint types, auth options, ACM rule.**
<details><summary>Answer</summary>

WebSocket, versioning, stages, auth, API keys, throttling (10,000 rps / 5,000 burst), OpenAPI import, transform/validate, SDK generation, caching (300 s default). Integrations: Lambda, HTTP, AWS service. Endpoints: edge-optimized (default, CloudFront, one Region), Regional, private (interface VPC endpoint + resource policy). Auth: IAM, Cognito, custom (Lambda) authorizer. ACM: us-east-1 for edge-optimized, API Region for Regional; Route 53 CNAME/A-alias.
</details>

**20. Step Functions: what, features, Standard vs Express. Cognito: user pools vs identity pools.**
<details><summary>Answer</summary>

Visual serverless workflows orchestrating Lambda (and 200+ services): sequence, parallel, conditions, timeouts, error handling, human approval. Standard: 1 year, exactly-once, per transition. Express: 5 min, at-least-once, per execution/duration. User pools: sign-in, JWT, integrates with API Gateway/ALB. Identity pools: temporary AWS credentials for direct access (S3, DynamoDB), per-user policies, guest access.
</details>

## 30-second spoken answer

**"Tell me about serverless on AWS."**

"Serverless means I deploy code and AWS runs, scales and patches the servers. The core is Lambda: event-driven functions, billed per request and per millisecond of memory-time, up to 10 GB of RAM and 15 minutes per run (AWS has now raised that to 30). I watch concurrency: one function can starve others, so I use reserved concurrency to cap it, and provisioned concurrency or SnapStart against cold starts. In front I use API Gateway, behind it DynamoDB, which scales to millions of requests with single-digit millisecond latency, on-demand or provisioned capacity, with DAX for microsecond reads, Streams for change events and Global Tables for multi-Region. If Lambda must talk to RDS, it goes in the VPC behind RDS Proxy so it doesn't exhaust connections. Step Functions orchestrates multi-step workflows, and Cognito handles user sign-in."
