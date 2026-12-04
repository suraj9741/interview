# Monitoring, Audit and Performance cheat sheet: CloudWatch (Metrics, Logs, agent, Alarms, Insights, Network Synthetic Monitor), EventBridge, CloudTrail, Config (course section "AWS Monitoring, Audit and Performance")

![CloudWatch answers "is it healthy?", CloudTrail answers "who did what?", Config answers "is it compliant?", and EventBridge ties them together](diagrams/mon-01-monitoring-landscape.drawio.svg)

**What you learned (course section "AWS Monitoring, Audit and Performance"):** CloudWatch Metrics and Metric Streams, CloudWatch Logs (sources, Logs Insights, S3 export, subscriptions, multi-account aggregation), the CloudWatch agents, CloudWatch Alarms (composite alarms, EC2 instance recovery), CloudWatch Network Synthetic Monitor, Amazon EventBridge (event buses, archive and replay, schema registry, resource-based policy), CloudWatch Container / Lambda / Contributor / Application Insights, AWS CloudTrail (management, data and Insights events, retention), AWS Config (rules, remediation, notifications), and CloudWatch vs CloudTrail vs Config.

> **How to use this page.** This page is built from **your own notes**. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation** and the course slides (v49); the "Source" line under each heading links the AWS pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box in that section, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Your notes had an **empty section** ("CloudWatch Logs Aggregation Multi-Account & Multi Region") and an empty "EventBridge Rules" diagram; both are filled in from the slides and the docs. Start with [which service when](#1-which-service-when-exam-keywords), then do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 4 Dec 2026). `[Likely]` = in the course (slides v49), but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam, learn the course wording too: the question bank may still use it.

> **The uncomfortable part first.** This section is worth real marks: CloudWatch, CloudTrail and AWS Config are all on the SAA-C03 **in-scope list** (Management and Governance), and EventBridge is in scope under Application Integration. `[Certain]` (exam guide, checked 4 Dec 2026). Five things in your notes are stale or wrong:
> 1. **The old CloudWatch Logs agent is deprecated and no longer supported.** Your notes call it "old version"; the docs say: "The older logs-only agent is deprecated and is no longer supported." Use the **unified CloudWatch agent**. `[Certain]`
> 2. **"Over 75" managed Config rules is years out of date.** The AWS managed rules list in the docs now has **several hundred** rules (I counted more than 365 on the list page). Custom rules can be written in **Lambda or in CloudFormation Guard** ("Custom Policy rules"), not only Lambda. `[Certain]`
> 3. **Config pricing has a second price now:** $0.003 per configuration item is for **continuous** recording; **periodic** recording costs **$0.012** per configuration item. Rule evaluations are $0.001 for the **first 100,000** (cheaper tiers above). `[Certain]` (AWS Config pricing page)
> 4. **EventBridge scheduled rules are now "a legacy feature".** AWS recommends **EventBridge Scheduler** for cron / rate / one-time schedules. `[Certain]`
> 5. **CloudTrail is not simply a "global service".** Event history is kept **per Region**; a trail can log all Regions (every trail made in the console is multi-Region) or one Region (CLI / API only). `[Certain]` And **CloudTrail Lake is closed to new customers since 31 May 2026**. `[Certain]`

## Contents

1. [Which service when (exam keywords)](#1-which-service-when-exam-keywords)
2. [Comparison tables](#2-comparison-tables)
3. [Amazon CloudWatch Metrics and Metric Streams](#3-amazon-cloudwatch-metrics-and-metric-streams)
4. [CloudWatch Logs](#4-cloudwatch-logs)
5. [CloudWatch Logs for EC2: the CloudWatch agents](#5-cloudwatch-logs-for-ec2-the-cloudwatch-agents)
6. [CloudWatch Alarms](#6-cloudwatch-alarms)
7. [CloudWatch Network Synthetic Monitor](#7-cloudwatch-network-synthetic-monitor)
8. [Amazon EventBridge](#8-amazon-eventbridge)
9. [CloudWatch Insights](#9-cloudwatch-insights)
10. [AWS CloudTrail](#10-aws-cloudtrail)
11. [AWS Config](#11-aws-config)
12. [CloudWatch vs CloudTrail vs Config](#12-cloudwatch-vs-cloudtrail-vs-config)
13. [SAA exam traps](#13-saa-exam-traps)
14. [Corrections to your notes (all in one place)](#corrections-to-your-notes-all-in-one-place)
15. [Interview questions](#interview-questions)
16. [From-memory drill](#from-memory-drill)
17. [30-second spoken answer](#30-second-spoken-answer)

---

## 1. Which service when (exam keywords)

Source: the service sections below · [SAA-C03 in-scope services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-in-scope-services.html) · [AWS decision guide: CloudTrail or CloudWatch?](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/cloudtrail-or-cloudwatch.html)

![CloudWatch vs CloudTrail vs Config table with the Elastic Load Balancer example](diagrams/mon-13-cloudwatch-cloudtrail-config.drawio.svg)

| The question says… | Answer |
|---|---|
| "CPU / latency / error rate of a resource", "dashboard", "notify when a threshold is crossed" | [CloudWatch metrics + alarm → SNS](#6-cloudwatch-alarms) |
| "Monitor **memory** / disk space used / processes on EC2" | [Unified CloudWatch agent](#5-cloudwatch-logs-for-ec2-the-cloudwatch-agents) (not a default metric) |
| "Stream all metrics continuously to Datadog / Splunk / S3 in near real time" | [CloudWatch Metric Streams](#3-amazon-cloudwatch-metrics-and-metric-streams) (→ Data Firehose or partner) |
| "Send application log files from EC2 / on-premises to CloudWatch" | [Unified CloudWatch agent + IAM role](#5-cloudwatch-logs-for-ec2-the-cloudwatch-agents) |
| "Search logs, count ERROR lines, find an IP, top 10 by field" | [CloudWatch Logs Insights](#cloudwatch-logs-insights) |
| "Copy logs to S3 in (near) real time" | [Subscription filter → Data Firehose → S3](#cloudwatch-logs-subscriptions) |
| "Batch copy old logs to S3, not urgent" | [S3 export (CreateExportTask)](#cloudwatch-logs-s3-export), up to 12 h |
| "Centralize logs from many accounts and Regions" | [Subscriptions → Kinesis Data Streams → Firehose → S3](#cloudwatch-logs-aggregation-multi-account-and-multi-region), or Logs **centralization** with Organizations (newer) |
| "Alarm when a word appears in the logs" | [Metric filter + alarm](#cloudwatch-alarm-good-to-know) (or a log alarm) |
| "Page only when several alarms are in ALARM together", "reduce alarm noise" | [Composite alarm](#cloudwatch-alarms-composite-alarms) |
| "Recover an EC2 instance with the same IP after hardware failure" | [Alarm on StatusCheckFailed_System + recover action](#ec2-instance-recovery) |
| "Packet loss / latency on our Direct Connect or VPN link to the data center, no agent" | [Network Synthetic Monitor](#7-cloudwatch-network-synthetic-monitor) |
| "React when something happens in AWS", "serverless cron" | [EventBridge rule](#8-amazon-eventbridge) (cron → EventBridge Scheduler) |
| "Send events from all accounts of the Organization to one account" | [EventBridge resource-based policy](#amazon-eventbridge-resource-based-policy) on a central bus |
| "Re-process events from last week" | [EventBridge archive + replay](#event-buses-archive-and-replay) |
| "Metrics and logs of ECS / EKS containers" | [Container Insights](#cloudwatch-container-insights) |
| "Lambda cold starts, memory, CPU time" | [Lambda Insights](#cloudwatch-lambda-insights) (a Lambda layer) |
| "Top-N IPs / URLs / users causing traffic or errors" | [Contributor Insights](#cloudwatch-contributor-insights) |
| "Automatic dashboards for a .NET / SQL Server app and its AWS resources" | [Application Insights](#cloudwatch-application-insights) |
| "Who deleted / changed / terminated X?", "audit API calls" | [CloudTrail](#10-aws-cloudtrail) |
| "Keep API history longer than 90 days and query it" | [Trail → S3 → Athena](#cloudtrail-event-retention) |
| "Audit S3 object reads (GetObject)" | [CloudTrail data events](#cloudtrail-events) (off by default) |
| "Detect an unusual burst of API calls" | [CloudTrail Insights](#cloudtrail-insights-events) |
| "Alert when the root user signs in / a security group is changed" | [CloudTrail + EventBridge → SNS](#eventbridge-and-cloudtrail-intercept-api-calls) |
| "Configuration history of a resource", "is the SG open on port 22?", "compliance over time" | [AWS Config](#11-aws-config) |
| "Auto-fix non-compliant resources" | [Config rule + remediation (SSM Automation)](#config-rules-remediations) |
| "Compliance view across all accounts and Regions" | [Config aggregator](#11-aws-config) |
| "**Prevent** the change from happening" | **Not Config** (no deny): use IAM / SCP ([sheet 01](01-iam-cheat-sheet.md)) |

## 2. Comparison tables

Source: the service sections below. Facts are `[Certain]` from the AWS pages in those sections unless the cell says "course".

### 2a. CloudWatch vs CloudTrail vs Config (the one table to know)

| | CloudWatch | CloudTrail | Config |
|---|---|---|---|
| Question it answers | How is it performing? | Who did what, when? | What does it look like, is it compliant? |
| Records | metrics, logs, alarms, events | API calls (management, data, network activity, Insights events) | configuration items (resource config over time) + rule compliance |
| On by default? | AWS service metrics yes (EC2 basic = 5 min); logs need setup | **yes**: event history, 90 days of management events | **no**: you turn on the recorder per Region |
| Scope | Regional (cross-account / cross-Region dashboards and observability) | event history per Region; trail = all Regions or one; organization trail | Regional; **aggregator** for many accounts + Regions |
| Long-term storage | Logs: retention 1 day-10 years or never expire; metrics up to 15 months | trail → S3 (+ CloudWatch Logs, EventBridge); Athena | S3 delivery channel; Athena |
| Acts on its own? | alarms → SNS, EC2, Auto Scaling, Lambda, Systems Manager | no (send to EventBridge / CloudWatch Logs) | remediation with SSM Automation; notifications via EventBridge / SNS |
| Exam keyword | metric, alarm, dashboard, logs | audit, API call, who, deleted | compliance, configuration history, remediation |

### 2b. Where CloudWatch Logs can go

| Destination | How | Speed | Use when |
|---|---|---|---|
| Amazon S3 | export task (`CreateExportTask`) | batch; data can take **up to 12 h** to be exportable | one-off / occasional archive |
| Kinesis Data Streams | subscription filter | real time | custom consumers, central log account |
| Amazon Data Firehose | subscription filter | near real time (buffers) | land in S3 / OpenSearch / Redshift / Splunk |
| Lambda | subscription filter | real time | custom processing, push to OpenSearch |
| OpenSearch | console option (creates a **Lambda** subscription), or via Firehose | near real time | log search dashboards |
| Logs Insights | query in place | interactive (not real time) | investigate, count, top-N |
| Live Tail | console / API | real time view | watch new events as they arrive |

### 2c. The four CloudWatch Insights features

| Feature | Data | For | How it is delivered |
|---|---|---|---|
| Container Insights | metrics **and** logs | ECS, EKS, Kubernetes on EC2, Fargate | ECS setting; EKS: CloudWatch Observability add-on / Helm (containerized CloudWatch agent) |
| Lambda Insights | system metrics + cold starts, worker shutdowns | Lambda functions | **Lambda layer** (CloudWatch Lambda extension) |
| Contributor Insights | top-N contributors from logs | VPC Flow Logs, DNS logs, any log | rules (yours, sample or built-in) |
| Application Insights | automated dashboards, detected problems | apps on EC2 (.NET, IIS, SQL Server, SAP…) + related AWS resources | powered by SageMaker; findings → EventBridge + SSM OpsCenter |

### 2d. Status changes newer than the course

| Service / feature | Change | Date | Source |
|---|---|---|---|
| CloudWatch Logs agent (old, logs only) | **deprecated, no longer supported** → unified agent | (current docs) | [Previous CloudWatch Logs agent](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/UsePreviousCloudWatchLogsAgent.html) |
| EventBridge scheduled rules | **legacy**; use EventBridge Scheduler | (current docs) | [Scheduled rule (legacy)](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-rule-schedule.html) |
| CloudTrail Lake | closed to new customers | 31 May 2026 | [CloudTrail Lake](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-lake.html) |
| CloudTrail S3 data events | S3 Lifecycle and S3 authentication-failure data events start being delivered (billed as data events) | 21 Dec 2026 | [What is CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html) |
| CloudWatch Logs Infrequent Access class | renamed **Essentials**; APIs return `ESSENTIALS` | Dec 2026 | [Log classes](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CloudWatch_Logs_Log_Classes.html) |
| CloudWatch Logs centralization | new: cross-account cross-Region copy with Organizations | (current docs) | [Log centralization](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CloudWatchLogs_Centralization.html) |
| AWS Config pricing | periodic recording $0.012 per item (continuous $0.003) | (current pricing) | [Config pricing](https://aws.amazon.com/config/pricing/) |
| Kinesis Data Firehose → **Amazon Data Firehose** | renamed | (see [sheet 12](12-integration-messaging.md)) | |

---

## 3. Amazon CloudWatch Metrics and Metric Streams

Source: [Metrics concepts](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html) · [Publish custom metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/publishingMetrics.html) · [Metric streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Metric-Streams.html) · [EC2 metrics](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/viewing_metrics_with_cloudwatch.html) · course slides (v49)

![CloudWatch Metrics concepts (namespace, metric, dimension, timestamp, custom metric, resolution, retention) and Metric Streams to Data Firehose and partners](diagrams/mon-02-cloudwatch-metrics-streams.drawio.svg)

### Amazon CloudWatch Metrics

- CloudWatch provides metrics for every service in AWS. `[Likely]` (course wording; the docs say "many AWS services")
- A **metric** is a variable to monitor (`CPUUtilization`, `NetworkIn`, …). `[Certain]`
- Metrics belong to **namespaces**. `[Certain]`: "A namespace is a container for CloudWatch metrics" (AWS ones look like `AWS/EC2`).
- A **dimension** is an attribute of a metric (instance id, environment, etc.). `[Certain]`
- Up to **30 dimensions per metric**. `[Certain]`: "You can assign up to 30 dimensions to a metric."
- Metrics have **timestamps**. `[Certain]`
- Can create CloudWatch **dashboards** of metrics. `[Certain]`
- Can create **CloudWatch custom metrics** (for the RAM, for example). `[Certain]` (`PutMetricData`, or the agent)
- **Also in the docs (not in your notes):** `[Certain]`

| Fact | Value |
|---|---|
| Standard resolution | 1 minute |
| High-resolution custom metric | stored with **1-second** resolution; read with periods of 1, 5, 10, 30 s or multiples of 60 s |
| Retention | period < 60 s → **3 hours**; 1 min → **15 days**; 5 min → **63 days**; 1 h → **455 days (15 months)** |
| Metric with no new data | expires after 15 months |
| EC2 basic vs detailed monitoring | basic = 5-minute data points (free); detailed = 1-minute (extra cost) |
| EC2 memory | **not** a default EC2 metric → agent / custom metric |

### CloudWatch Metric Streams

- Continually stream CloudWatch metrics to a destination of your choice, with **near-real-time delivery** and low latency: `[Certain]`
  - **Amazon Kinesis Data Firehose** (and then its destinations: S3, Redshift, OpenSearch…). `[Certain]` (now named **Amazon Data Firehose**)
  - **3rd-party service provider:** Datadog, Dynatrace, New Relic, Splunk, Sumo Logic… `[Certain]`: the docs' partner quick setup lists Datadog, Dynatrace, Elastic, New Relic, Splunk Observability Cloud and Sumo Logic. Quick setup can also write straight to **S3**.
- Option to **filter metrics** to only stream a subset of them. `[Certain]`: up to **1000** filters that **either include or exclude** namespaces or specific metrics (not both in one stream).
- **Also in the docs:** output formats **JSON, OpenTelemetry 1.0.0, OpenTelemetry 0.7.0**; a monitoring account can include metrics from its linked source accounts. `[Certain]`

> **Corrections to your notes (section 3)**
> - Typos: "Networkln" → **NetworkIn** (capital I, not lower-case L); "dashbords" → **dashboards**; "Metrics Streams" → **Metric Streams**.
> - "Metrics is a variable" → **a metric is** a variable.
> - Kinesis Data Firehose is now **Amazon Data Firehose** (same service).
> - Added: retention periods, high resolution (1 s), EC2 basic (5 min) vs detailed (1 min), and "memory is not a default EC2 metric".

## 4. CloudWatch Logs

Source: [What is CloudWatch Logs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/WhatIsCloudWatchLogs.html) · [Log classes](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CloudWatch_Logs_Log_Classes.html) · [Logs Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AnalyzingLogData.html) · [Export to S3](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/S3Export.html) · [CreateExportTask](https://docs.aws.amazon.com/AmazonCloudWatchLogs/latest/APIReference/API_CreateExportTask.html) · [Subscription filter (CloudFormation)](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-logs-subscriptionfilter.html) · [Cross-account cross-Region subscriptions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CrossAccountSubscriptions.html) · [Log centralization](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CloudWatchLogs_Centralization.html) · course slides (v49)

![CloudWatch Logs: sources, log groups and streams, encryption, log classes, metric filters, Live Tail, and destinations (Logs Insights, S3 export, subscription filters to Kinesis Data Streams, Firehose, Lambda, OpenSearch)](diagrams/mon-03-cloudwatch-logs.drawio.svg)

### CloudWatch Logs basics

- **Log groups:** arbitrary name, usually representing an application. `[Certain]`
- **Log stream:** instances within application / log files / containers. `[Certain]` (docs: "a sequence of log events that share the same source")
- Can define log **expiration policies** (never expire, 1 day to 10 years…). `[Certain]`: "By default, logs are kept indefinitely and never expire"; you can choose "a retention period between 10 years and one day".
- **CloudWatch Logs can send logs to:** `[Certain]` (see [table 2b](#2b-where-cloudwatch-logs-can-go))
  - Amazon S3 (export)
  - Kinesis Data Streams
  - Kinesis Data Firehose (now Amazon Data Firehose)
  - AWS Lambda
  - OpenSearch (docs: the console's OpenSearch option creates a Lambda subscription; Firehose can also deliver to OpenSearch)
- Logs are **encrypted by default**. `[Certain]`: "Log data is encrypted while in transit and while it is at rest."
- Can set up **KMS-based encryption with your own keys**. `[Certain]`
- **Also in the docs:** two **log classes**. **Standard** has every feature. **Essentials** (renamed from **Infrequent Access**) is cheaper but has **no** subscription filters, metric filters, Live Tail, anomaly detection, field indexing, `GetLogEvents` / `FilterLogEvents`, Container / Lambda Insights ingestion or embedded metric format. The class can't be changed after you create the log group. `[Certain]`
- **Also in the docs:** **Live Tail** shows "a streaming list of new log events as they are ingested" (the real-time view). `[Certain]`

### CloudWatch Logs: sources

- SDK, CloudWatch Logs Agent, CloudWatch Unified Agent. `[Certain]` (the old Logs agent is **deprecated**, see [section 5](#5-cloudwatch-logs-for-ec2-the-cloudwatch-agents))
- **Elastic Beanstalk:** collection of logs from the application. `[Likely]`
- **ECS:** collection from containers. `[Likely]`
- **AWS Lambda:** collection from function logs. `[Likely]`
- **VPC Flow Logs:** VPC-specific logs. `[Likely]`
- **API Gateway.** `[Likely]`
- **CloudTrail** based on filter. `[Likely]` (a trail can send its events to a CloudWatch Logs log group, see [section 10](#10-aws-cloudtrail))
- **Route 53:** log DNS queries. `[Likely]`

### CloudWatch Logs Insights

- Search and analyze log data stored in CloudWatch Logs. `[Certain]`
- Example: find a specific IP inside a log, count occurrences of "ERROR" in your logs. `[Likely]`
- Provides a **purpose-built query language**. `[Certain]`: the docs now list **three** languages: **Logs Insights QL**, **OpenSearch PPL** and **OpenSearch SQL**.
  - Automatically discovers fields from AWS services and JSON log events. `[Certain]`
  - Fetch desired event fields, filter based on conditions, calculate aggregate statistics, sort events, limit number of events… `[Certain]`
  - Can **save queries** and add them to **CloudWatch Dashboards**. `[Certain]`
- Can query **multiple log groups in different AWS accounts**. `[Certain]`: with **CloudWatch cross-account observability** (a monitoring account linked to source accounts).
- It's a **query engine, not a real-time engine**. `[Likely]` (for real time: Live Tail or subscriptions)
- **Also in the docs:** queries time out after **60 minutes**; results are kept for 7 days; 100 concurrent Logs Insights QL queries per account; the console lets you pick up to 50 log groups by name. `[Certain]`

Example query (find the 10 IPs with the most ERROR lines):

```
fields @timestamp, @message
| filter @message like /ERROR/
| parse @message "client=* " as ip
| stats count(*) as errors by ip
| sort errors desc
| limit 10
```

| Line | What it does | Without it |
|---|---|---|
| `fields` | picks the fields to show | all default fields shown |
| `filter … like /ERROR/` | keeps only lines matching the regex | counts every line, not only errors |
| `parse … as ip` | extracts the text after `client=` into a new field `ip` | no `ip` field to group by (JSON logs get fields automatically, so `parse` is only for plain text) |
| `stats count(*) by ip` | one row per IP with its count | one row per log line |
| `sort errors desc` | biggest first | random order |
| `limit 10` | top 10 only | every matching IP is returned (up to the query result limit) |

### CloudWatch Logs: S3 export

- Log data can take **up to 12 hours** to become available for export. `[Certain]`
- The API call is **`CreateExportTask`**. `[Certain]`
- Not near-real time or real-time… use **Logs Subscriptions** instead. `[Certain]`: the docs: "We recommend that you don't regularly export to Amazon S3 as a way to continuously archive your logs" (use subscriptions).
- **Also in the docs:** the bucket can use SSE-S3 (AES-256) or SSE-KMS (not DSSE-KMS); export tasks time out after 24 hours. `[Certain]`

### CloudWatch Logs subscriptions

- Get a **real-time** log event feed from CloudWatch Logs for processing and analysis. `[Certain]`
- Send to **Kinesis Data Streams, Kinesis Data Firehose, or Lambda**. `[Certain]`
- **Subscription filter:** filter which log events are delivered to your destination. `[Certain]`
- **Cross-account subscription:** send log events to resources in a different AWS account (KDS, KDF). `[Certain]`: the docs cover Kinesis Data Streams, Firehose **and Lambda** as cross-account destinations.
- **Also in the docs:** up to **2 subscription filters per log group**; account-level subscription filters also exist. The log group and the destination must be in the same Region, but the stream / function behind the destination can be in another Region. `[Certain]`

### CloudWatch Logs aggregation (multi-account and multi-Region)

*Your notes had this heading with nothing under it. Filled in from the slides and the docs.*

![Multi-account multi-Region log aggregation with subscription filters into one Kinesis Data Stream, then Firehose to S3; cross-account subscription with destination, access policy and IAM role; newer log centralization with Organizations](diagrams/mon-04-logs-aggregation-cross-account.drawio.svg)

- **Course pattern:** each account and Region has a **subscription filter** on its log groups → all send to **one Kinesis Data Stream** in a central account → **Kinesis Data Firehose** (near real time) → **Amazon S3**. `[Likely]` (slide diagram)
- **How cross-account works (course diagram):** sender account (111111111111) has CloudWatch Logs + subscription filter → recipient account (999999999999) has a **subscription destination** with a **destination access policy** (allows the sender account) and an **IAM role** that CloudWatch Logs can assume, allowed to `PutRecord` on the Kinesis Data Stream (`RecipientStream`). `[Certain]` (docs: the destination is the logical target for cross-account delivery)
- **Newer (docs):** **cross-account cross-Region log centralization.** With **AWS Organizations** (trusted access for CloudWatch), centralization rules copy **new** log data from member accounts into one central account, with a primary destination Region and an optional backup Region. Historical logs are not copied. `[Certain]`
- **To query (not copy) many accounts:** CloudWatch **cross-account observability** + Logs Insights. `[Certain]`

> **Corrections to your notes (section 4)**
> - **Empty section filled:** "CloudWatch Logs Aggregation Multi-Account & Multi Region" now has the course pattern + the cross-account parts + the newer centralization feature.
> - **Logs Insights languages:** not just one "purpose-built query language" any more: Logs Insights QL, OpenSearch PPL, OpenSearch SQL.
> - **Cross-account subscriptions** also support **Lambda**, not only KDS and KDF (docs).
> - **OpenSearch** is not a direct subscription target: the console option builds a Lambda subscription (or use Firehose).
> - **Log classes** (Standard vs Essentials, was Infrequent Access) and **Live Tail** added.
> - Typos: "continers" → **containers**; "1 days" → **1 day**; "CloudTrial" → **CloudTrail**; "Log Insights" → **Logs Insights**; "Dashbords" → **Dashboards**; "log Groups" → **log groups**; "It's query engine" → **It's a query engine**; "Subcriptions" / "Subcription" → **Subscriptions** / **Subscription**; "a real-time log event" → **real-time log events**; "which logs are events delivered" → **which log events are delivered**; "diffrent" → **different**; "sort event, limit number of event" → **sort events, limit the number of events**.

## 5. CloudWatch Logs for EC2: the CloudWatch agents

Source: [Previous CloudWatch Logs agent (deprecated)](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/UsePreviousCloudWatchLogsAgent.html) · [CloudWatch Logs agent reference](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/AgentReference.html) · [What is CloudWatch Logs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/WhatIsCloudWatchLogs.html) · course slides (v49)

![EC2 and on-premises servers run the unified CloudWatch agent (config in SSM Parameter Store) and send logs to CloudWatch Logs and metrics to CloudWatch Metrics; old Logs agent deprecated; list of agent metrics](diagrams/mon-05-cloudwatch-agent.drawio.svg)

### CloudWatch Logs for EC2

- By default, **no logs from your EC2 machine will go to CloudWatch**. `[Certain]`
- You need to run a **CloudWatch agent** on EC2 to push the log files you want. `[Certain]`
- Make sure **IAM permissions** are correct. `[Certain]` (an instance role with CloudWatch / CloudWatch Logs permissions, e.g. the AWS managed policy `CloudWatchAgentServerPolicy`)
- The CloudWatch log agent can be set up **on-premises** too. `[Certain]`

### CloudWatch Logs agent and unified agent

- For virtual servers (EC2 instances, on-premises servers…). `[Certain]`
- **CloudWatch Logs agent**
  - Old version of the agent. `[Certain]`: **the docs now say "The older logs-only agent is deprecated and is no longer supported."** It needs Python 2.7, 3.0 or 3.3 and doesn't support Amazon Linux 2.
  - Can only send to CloudWatch Logs. `[Certain]`
- **CloudWatch unified agent**
  - Collects additional **system-level metrics** such as RAM, processes, etc. `[Certain]`
  - Collects logs to send to CloudWatch Logs. `[Certain]`
  - **Centralized configuration using SSM Parameter Store.** `[Certain]`
- **CloudWatch unified agent: metrics** (collected directly on your Linux server / EC2 instance) `[Certain]`

| Group | Metrics |
|---|---|
| **CPU** | active, guest, idle, system, user, steal |
| **Disk metrics** | free, used, total; **Disk IO**: writes, reads, bytes, iops |
| **RAM** | free, inactive, used, total, cached |
| **Netstat** | number of TCP and UDP connections, net packets, bytes |
| **Processes** | total, dead, blocked, idle, running, sleep |
| **Swap space** | free, used, used % |

- Reminder: **out-of-the-box metrics for EC2**: disk, CPU, network (high level). `[Certain]` (no memory, no disk space used)

> **Corrections to your notes (section 5)**
> - **The old CloudWatch Logs agent is deprecated and no longer supported** (docs). Learn "use the unified CloudWatch agent".
> - Typos: "Cloud Watch" → **CloudWatch**; "virtual server" → **virtual servers**; "ideal" → **idle** (CPU idle); "bloqued" → **blocked** (the slide has the same typo); "out-of-the boc" → **out-of-the-box**.

## 6. CloudWatch Alarms

Source: [Using CloudWatch alarms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Alarms.html) · [Alarm evaluation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-evaluation.html) · [Missing data](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarms-and-missing-data.html) · [Alarm actions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-actions.html) · [Composite alarms](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/alarm-combining.html) · [Alarming on logs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Alarm-On-Logs.html) · [EC2 recovery](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/cloudwatch-recovery.html) · [Alarms that stop, terminate, reboot or recover](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/UsingAlarmActions.html) · course slides (v49)

![CloudWatch alarm states, period, targets (EC2, Auto Scaling, SNS, Lambda, Systems Manager), composite alarm A AND B, metric filter alarm and set-alarm-state test](diagrams/mon-06-cloudwatch-alarms.drawio.svg)

### CloudWatch Alarms basics

- Alarms are used to trigger notifications for any metric. `[Certain]`
- Various options (sampling, %, max, min, etc.). `[Certain]` (statistics: average, sum, min, max, sample count, percentiles)
- **Alarm states:** `[Certain]`
  - **OK**
  - **INSUFFICIENT_DATA**
  - **ALARM**
- **Period:** `[Certain]`
  - Length of time in seconds to evaluate the metric.
  - High-resolution custom metrics: **10 sec, 30 sec** or multiples of 60 sec. `[Certain]` (the concepts page says 10 or 30 s; the alarm-evaluation page also allows 20 s)
- **Also in the docs:** an alarm uses **Period**, **Evaluation Periods** (how many recent periods) and **Datapoints to Alarm** (M out of N). Missing data can be treated as `missing` (default), `notBreaching`, `breaching` or `ignore`. `[Certain]`

### CloudWatch alarm targets

- **Stop, Terminate, Reboot, or Recover an EC2 instance.** `[Certain]`
- Trigger an **Auto Scaling** action. `[Certain]` (an Auto Scaling group or an Application Auto Scaling target)
- Send notifications to **SNS** (from which you can do pretty much anything). `[Certain]`
- **Also in the docs (newer than the course):** **invoke a Lambda function** directly; create **OpsItems** in Systems Manager OpsCenter or **incidents** in Incident Manager; start a CloudWatch **investigation**. Alarm state changes are also sent to **EventBridge**. `[Certain]`

### CloudWatch Alarms: composite alarms

- CloudWatch alarms are on a **single metric**. `[Certain]`
- **Composite alarms are monitoring the states of multiple other alarms.** `[Certain]`
- **AND** and **OR** conditions. `[Certain]`: the docs also have **NOT** and the function **AT_LEAST**; one composite alarm can watch up to **100** alarms.
- Helpful to reduce **"alarm noise"** by creating complex composite alarms. `[Certain]`
- **Also in the docs:** composite alarm actions = SNS, Lambda, OpsItems, incidents, investigations. **They can't perform EC2 actions or Auto Scaling actions.** `[Certain]`

### EC2 instance recovery

![EC2 status checks (instance, system, attached EBS) and recovery flow: CloudWatch alarm on StatusCheckFailed_System recovers the instance and alerts SNS; what is kept and what is lost](diagrams/mon-07-ec2-instance-recovery.drawio.svg)

- **Status checks:**
  - **Instance status** = check the EC2 VM. `[Certain]` (`StatusCheckFailed_Instance`)
  - **System status** = check the underlying hardware. `[Certain]` (`StatusCheckFailed_System`)
  - **Attached EBS status** = check attached EBS volumes. `[Likely]` (`StatusCheckFailed_AttachedEBS`; not on the recovery pages I read)
- **Recovery:** same private, public, Elastic IP, metadata, placement group. `[Certain]` for "instance ID, private IP addresses, Elastic IP addresses, and all instance metadata" and the public IPv4 address; placement group `[Likely]` (course).
- **Also in the docs:** the recover action works **only with `StatusCheckFailed_System`**; data in RAM and on **instance store** volumes is lost; not for instances in an **Auto Scaling group** (the ASG replaces them) or on **Dedicated Hosts**; terminated instances can't be recovered. `[Certain]` Many current instance types also get **simplified automatic recovery** by default. `[Likely]`

### CloudWatch alarm: good to know

- Alarms can be created based on **CloudWatch Logs metric filters**. `[Certain]` (CW Logs → metric filter → CloudWatch metric → alarm → SNS)
- **Also in the docs:** **log alarms** run a scheduled Logs Insights query and alarm on the result, "without creating metric filters". `[Certain]`
- To test alarms and notifications, set the alarm state to ALARM using the CLI: `[Certain]`

```bash
aws cloudwatch set-alarm-state --alarm-name "myalarm" --state-value ALARM --state-reason "testing purposes"
```

| Part | Meaning |
|---|---|
| `aws cloudwatch` | the CloudWatch (metrics + alarms) part of the AWS CLI; logs are `aws logs` |
| `set-alarm-state` | force an alarm into a state, to test its actions; related: `describe-alarms`, `put-metric-alarm`, `describe-alarm-history` |
| `--alarm-name` | which alarm (exact name, in the current Region) |
| `--state-value` | `OK`, `ALARM` or `INSUFFICIENT_DATA` |
| `--state-reason` | free text, shown in the alarm history (required) |

The docs: this temporary state "lasts only until the next alarm comparison occurs", so the alarm goes back to its real state at the next evaluation. Without `--state-reason` the command fails (it is required). `[Certain]`

> **Corrections to your notes (section 6)**
> - **New alarm actions (docs):** Lambda (direct), Systems Manager OpsItems / incidents, investigations; composite alarms also support **NOT** and can't do EC2 / Auto Scaling actions.
> - **Recovery:** only `StatusCheckFailed_System` can trigger the recover action; instance store and RAM data are lost.
> - The CLI flag is **`--state-reason`** (your notes: "--state-reson"); the command fails with the typo.
> - Typos: "Ok" → **OK**; "Lenth" → **Length**; "Alaram" → **Alarm**; "sigle" → **single**; "ststus" → **status**; "Attched" → **Attached**.

## 7. CloudWatch Network Synthetic Monitor

Source: [Using Network Synthetic Monitor](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/what-is-network-monitor.html) · [How it works](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/nw-monitor-how-it-works.html) · course slides (v49)

![Network Synthetic Monitor: probes from an EC2 subnet over Direct Connect or Site-to-Site VPN to an on-premises destination; metrics to CloudWatch](diagrams/mon-08-network-synthetic-monitor.drawio.svg)

- Monitors and detects **network issues between your apps hosted on AWS and your on-premises data center**. `[Certain]` (docs: "packet loss and latency of your hybrid network connections")
- Identifies any **network performance degradation** (course: packet loss, latency, jitter…). `[Certain]` for packet loss and round-trip time; jitter `[Likely]` (course).
- **No agent required** to be installed. `[Certain]`: "doesn't require separate agents on monitored resources."
- Tests **ICMP or TCP** traffic to **IPv4 / IPv6** on-premises destinations through **Direct Connect** or **Site-to-Site VPN** connections. `[Certain]` (docs: one monitor can't mix IPv4 and IPv6 destinations)
- Publishes data to **CloudWatch Metrics**. `[Certain]`
- **Also in the docs:** aggregation every **30 or 60 seconds**; a **Network Health Indicator** (0 or 100) shows whether the AWS network is the cause. `[Certain]`

> **Corrections to your notes (section 7)**
> - Typos: "Piblished" → **Publishes**; "IPV4/IPV6" → **IPv4/IPv6**; "Monitor and detects" → **Monitors and detects**.
> - The slide itself says "IPv4/IPv4"; the docs say IPv4 **and** IPv6 are supported (your notes are right).

## 8. Amazon EventBridge

Source: [What is EventBridge](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-what-is.html) · [Event bus concepts](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-what-is-how-it-works-concepts.html) · [Rules](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-rules.html) · [Scheduled rules (legacy)](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-rule-schedule.html) · [EventBridge Scheduler](https://docs.aws.amazon.com/eventbridge/latest/userguide/using-eventbridge-scheduler.html) · [Archive](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-archive-event.html) · [Schemas](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-schema.html) · [Cross-account](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-cross-account.html) · [Cross-Region](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-cross-region.html) · [Custom event bus](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-custom-bus-what-is.html) · course slides (v49)

![EventBridge: example sources (EC2, CodeBuild, S3, Trusted Advisor, CloudTrail, schedule) → default, partner and custom event buses → rule → example destinations; course patterns (root sign-in alert, DeleteTable alert, hourly Lambda)](diagrams/mon-09-eventbridge.drawio.svg)

### EventBridge basics

- Formerly **CloudWatch Events**. `[Likely]` (course slide; the docs pages I read don't say it, but the old `aws events` API name remains)
- **Schedule:** cron jobs (scheduled scripts). Example: every hour → trigger a script on a Lambda function. `[Certain]` but see the correction: **scheduled rules are "a legacy feature"**; AWS recommends **EventBridge Scheduler**.
- **Event pattern:** event rules to react to a service doing something. Example: IAM root user sign-in event → SNS topic with email notification. `[Certain]`
- Trigger Lambda functions, send SQS / SNS messages… `[Certain]`

### Amazon EventBridge rules

*Your notes had only "Source → EventBridge → Destination". Filled in from the slide.*

- **Example sources:** EC2 instance (ex: start instance), CodeBuild (ex: failed build), S3 event (ex: upload object), Trusted Advisor (ex: new finding), CloudTrail (any API call), schedule or cron (ex: every 4 hours). `[Likely]`
- The event is **JSON**, e.g. `{"version": "0", "id": "6a7e8feb-b491", "detail-type": "EC2 Instance State-change Notification", …}`; the rule can **filter events** (optional). `[Certain]`
- **Example destinations:** `[Certain]`

| Group | Targets |
|---|---|
| Compute | Lambda, AWS Batch, ECS task |
| Integration | SQS, SNS, Kinesis Data Streams |
| Orchestration | Step Functions, CodePipeline, CodeBuild |
| Maintenance | SSM, EC2 actions |
| Also (docs) | another event bus (other account or Region), API destinations (HTTPS endpoints) |

- **Also in the docs:** "A single rule can send an event to up to **five** targets." `[Certain]`

### Event buses, archive and replay

- **Default event bus:** AWS services. `[Certain]` ("automatically receives events from AWS services")
- **Partner event bus:** AWS SaaS partners (events from SaaS apps). `[Certain]`
- **Custom event bus:** your custom apps. `[Certain]`
- Event buses can be accessed by **other AWS accounts** using **resource-based policies**. `[Certain]` (the newer "Custom Event Bus" type is shared with **AWS RAM** instead)
- You can **archive events** (all / filtered) sent to an event bus (**indefinitely or for a set period**). `[Certain]`: choose "Indefinite" or a number of days; filter with an event pattern.
- Ability to **replay archived events**. `[Certain]`

### Amazon EventBridge: schema registry

- EventBridge can analyze the events in your bus and **infer the schema**. `[Certain]` (schema discovery)
- The **schema registry** allows you to **generate code** for your application, that will know in advance how data is structured in the event bus. `[Certain]` (code bindings; schemas in OpenAPI 3 or JSONSchema Draft4)
- Schemas can be **versioned**. `[Likely]`

### Amazon EventBridge: resource-based policy

- Manage permissions for a specific event bus. `[Certain]`
- Example: allow / deny events from another AWS account or AWS Region. `[Certain]`
- Use case: **aggregate all events from your AWS Organization in a single AWS account or AWS Region**. `[Certain]`
- Course example: account 111122223333 calls `PutEvents` on the bus `central-event-bus` in account 123456789012, which triggers a Lambda function there. `[Likely]`

### EventBridge and CloudTrail: intercept API calls

- **Any API call** logged by CloudTrail can become an EventBridge event. Course examples: `[Likely]`
  - User calls **DynamoDB DeleteTable** → CloudTrail logs the API call → EventBridge event → **SNS** alert.
  - **AssumeRole** on an IAM role → CloudTrail → EventBridge → SNS.
  - **AuthorizeSecurityGroupIngress** (someone edits SG inbound rules) → CloudTrail → EventBridge → SNS.

### Newer EventBridge features (not in your notes)

| Feature | What it is | Source |
|---|---|---|
| **EventBridge Scheduler** | recommended way to run targets on a schedule: one-time, rate, cron, time zones, flexible time windows, up to 185 retries | [Scheduler](https://docs.aws.amazon.com/eventbridge/latest/userguide/using-eventbridge-scheduler.html) `[Certain]` |
| Scheduled rules (legacy) | UTC only, 1-minute minimum precision, default bus only | [Scheduled rules](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-rule-schedule.html) `[Certain]` |
| **EventBridge Pipes** | point-to-point: one source → (filter, enrich) → one target | [What is EventBridge](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-what-is.html) `[Certain]` |
| Cross-Region | a rule can target an event bus in another Region | [Cross-Region](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-cross-region.html) `[Certain]` |

> **Corrections to your notes (section 8)**
> - **Scheduled rules are legacy** (docs): use **EventBridge Scheduler** for cron jobs. The exam may still say "EventBridge rule with a schedule".
> - **Empty "EventBridge Rules" section filled** with the slide's sources, JSON event and destinations.
> - Max **5 targets per rule** (docs).
> - Typos: "Shedule" → **Schedule**; "Schema Registory" → **Schema Registry**; "adavance" → **advance**; "send to an event bus" → **sent to an event bus**; "replay archive events" → **replay archived events**; "the event in your bus" → **the events in your bus**; "AWS accounts" → **AWS account** (in "another AWS account").

## 9. CloudWatch Insights

Source: [CloudWatch Insights (infrastructure monitoring)](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-Insights-Sections.html) · [Container Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/ContainerInsights.html) · [Container Insights on ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/cloudwatch-container-insights.html) · [Lambda Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Lambda-Insights.html) · [Contributor Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/ContributorInsights.html) · [Application Insights](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch-application-insights.html) · course slides (v49)

![Container Insights, Lambda Insights, Contributor Insights and Application Insights side by side, with the VPC Flow Logs top-10 IP example](diagrams/mon-10-cloudwatch-insights.drawio.svg)

### CloudWatch Container Insights

- Collect, aggregate, summarize **metrics and logs** from containers. `[Certain]`
- Available for containers on… `[Certain]`
  - Amazon Elastic Container Service (Amazon ECS)
  - Amazon Elastic Kubernetes Service (Amazon EKS)
  - Kubernetes platforms on EC2
  - Fargate (both for ECS and EKS)
- **In Amazon EKS and Kubernetes, Container Insights uses a containerized version of the CloudWatch agent to discover containers.** `[Certain]`: the docs install it with the **Amazon CloudWatch Observability EKS add-on** (or its Helm chart): a CloudWatch agent on every node, a cluster-level agent and the agent operator.
- **Also in the docs:** **Container Insights with enhanced observability** (more detailed metrics, charged per observation). The EKS docs also list Red Hat OpenShift on AWS (ROSA). `[Certain]`

### CloudWatch Lambda Insights

- Monitoring and troubleshooting solution for **serverless applications running on AWS Lambda**. `[Certain]`
- Collects, aggregates and summarizes **system-level metrics** including CPU time, memory, disk, and network. `[Certain]`
- Collects, aggregates and summarizes **diagnostic information** such as **cold starts** and **Lambda worker shutdowns**. `[Certain]`
- Lambda Insights is provided as a **Lambda layer**. `[Certain]`: "a new CloudWatch Lambda extension, which is provided as a Lambda layer"; only on Amazon Linux 2 / Amazon Linux 2023 runtimes.

### CloudWatch Contributor Insights

- Analyze log data and create **time series** that display contributor data. `[Certain]`
  - See metrics about the **top-N contributors**.
  - The total number of **unique contributors**, and their usage.
- This helps you find **top talkers** and understand who or what is impacting system performance. `[Certain]`
- Works for any **AWS-generated logs** (VPC, DNS, etc.). `[Likely]`
- For example, you can find bad hosts, **identify the heaviest network users**, or find the URLs that generate the most errors. `[Certain]`
- You can build your rules from scratch, or you can also use **sample rules** that AWS has created; it **leverages your CloudWatch Logs**. `[Certain]`
- CloudWatch also provides **built-in rules** that you can use to analyze metrics from other AWS services. `[Certain]`
- Course example: VPC Flow Logs → CloudWatch Logs → Contributor Insights → **top-10 IP addresses**. `[Likely]`
- **Also in the docs:** billed for each log event that matches a rule. `[Certain]`

### CloudWatch Application Insights

- **Provides automated dashboards that show potential problems with monitored applications, to help isolate ongoing issues.** `[Certain]`
- Your applications run on **Amazon EC2 instances with select technologies only** (course: Java, .NET, Microsoft IIS web server, databases…). `[Certain]` for IIS, SQL Server, .NET and SAP (docs); Java `[Likely]` (course).
- And you can use other AWS resources such as Amazon EBS, RDS, ELB, ASG, Lambda, SQS, DynamoDB, S3, ECS, EKS, SNS, API Gateway… `[Likely]`
- **Powered by SageMaker.** `[Certain]`: "powered by SageMaker and other AWS technologies".
- Enhanced visibility into your application health to **reduce the time it will take you to troubleshoot and repair** your applications. `[Certain]`
- **Findings and alerts are sent to Amazon EventBridge and SSM OpsCenter.** `[Certain]` for OpsCenter ("built-in integration with AWS SSM OpsCenter"); EventBridge `[Likely]` (course).

### CloudWatch Insights and operational visibility (summary)

| Feature | One line |
|---|---|
| **CloudWatch Container Insights** | ECS, EKS, Kubernetes on EC2, Fargate; needs an agent for Kubernetes; metrics and logs |
| **CloudWatch Lambda Insights** | detailed metrics to troubleshoot serverless applications |
| **CloudWatch Contributor Insights** | find "top-N" contributors through CloudWatch Logs |
| **CloudWatch Application Insights** | automatic dashboard to troubleshoot your application and related AWS services |

The docs' Insights page now also lists **Database Insights** and **SageMaker AI Insights** (not in the course). `[Certain]`

> **Corrections to your notes (section 9)**
> - "CloudWatch Insights is using…" → **Container Insights** is using a containerized CloudWatch agent (today: the CloudWatch Observability EKS add-on).
> - Typos: "Farget" → **Fargate**; "conatiners" → **containers**; "Monitorinbg and throubleshooting solution serverless" → **Monitoring and troubleshooting solution for serverless**; "summerizes" → **summarizes**; "Collectm" → **Collects,**; "dignostic" → **diagnostic**; "create time that display" → **create time series that display**; "undarstand" → **understand**; "Worker for any" → **Works for any**; "idetify" → **identify**; "buit-in" → **built-in**; "dashbords" → **dashboards**; "Your application run" → **Your applications run**; "DynomoDB" → **DynamoDB**; "Powerd" → **Powered**; "vsibility" → **visibility**; "Finding" → **Findings**; "Ingights" → **Insights**; "troubleshoots" → **troubleshoot**.

## 10. AWS CloudTrail

Source: [What is CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html) · [How CloudTrail works](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/how-cloudtrail-works.html) · [Concepts](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-concepts.html) · [Event history](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) · [Multi-Region trails](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-multi-region-trails.html) · [CloudTrail Lake](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-lake.html) · course slides (v49)

![CloudTrail: IAM users and roles calling APIs through console, CLI, SDK and AWS services; event history (90 days) and trails to S3, Athena, CloudWatch Logs, EventBridge; management, data, network activity and Insights events; Insights flow](diagrams/mon-11-cloudtrail.drawio.svg)

### CloudTrail basics

- **Provides governance, compliance and audit for your AWS account.** `[Certain]`
- **CloudTrail is enabled by default!** `[Certain]`: "CloudTrail is enabled by default for your AWS account and you automatically have access to the CloudTrail event history."
- Get **a history of events / API calls made within your AWS account** by: `[Certain]`
  - Console
  - SDK
  - CLI
  - AWS services
- Can put logs from CloudTrail into **CloudWatch Logs or S3**. `[Certain]` (a trail delivers to S3, "with optional delivery to CloudWatch Logs and Amazon EventBridge")
- **A trail can be applied to All Regions (default) or a single Region.** `[Certain]`: "All trails created using the CloudTrail console are multi-Region trails"; "You can only create a single-Region trail using the AWS CLI or `CreateTrail` API operation."
- If a resource is deleted in AWS, **investigate CloudTrail first!** `[Likely]`
- **Also in the docs:** **organization trails** log every account in the Organization; **log file integrity validation** proves files weren't changed; logs arrive on average about **5 minutes** after the API call (not guaranteed); global service events (IAM, STS, CloudFront) are recorded in **us-east-1**. `[Certain]`

### CloudTrail events

- **Management events** `[Certain]`
  - Operations that are performed on resources in your AWS account.
  - Examples:
    - Configuring security (IAM **`AttachRolePolicy`**)
    - Configuring rules for routing data (Amazon EC2 **`CreateSubnet`**)
    - Setting up logging (AWS CloudTrail **`CreateTrail`**) (from the slide)
  - **By default, trails are configured to log management events.**
  - Can separate **read events** (that don't modify resources) from **write events** (that may modify resources).
- **Data events** `[Certain]`
  - By default, **data events are not logged (because high-volume operations)**. The docs add: "Additional charges apply for logging data events."
    - Amazon S3 **object-level** activity (`GetObject`, `DeleteObject`, `PutObject`): can separate read and write events.
    - AWS Lambda function execution activity (the `Invoke` API).
    - Docs: many more types, e.g. DynamoDB item activity, SNS `Publish`.
- **Network activity events** (docs, not in the course): record API calls made **through your VPC endpoints** from a private VPC to an AWS service; not logged by default; extra charge. `[Certain]`
- **CloudTrail Insights events** (below).

### CloudTrail Insights events

- Enable **CloudTrail Insights to detect unusual activity** in your account: `[Certain]`
  - inaccurate resource provisioning
  - hitting service limits
  - bursts of AWS IAM actions
  - gaps in periodic maintenance activity
- CloudTrail Insights analyzes normal management events to create a **baseline**. `[Certain]`
- And then **continuously analyzes write events to detect unusual patterns**. `[Certain]` for API **call rate** (write management APIs); the docs add a second type, API **error rate**, which looks at read **and** write management APIs.
  - Anomalies appear in the CloudTrail console. `[Certain]`
  - Event is sent to Amazon S3. `[Certain]` (a separate prefix in the trail's bucket)
  - An EventBridge event is generated (for automation needs). `[Likely]`
- Insights events are **off by default** and charged. `[Certain]`

### CloudTrail event retention

- Events are stored for **90 days** in CloudTrail. `[Certain]`: the event history shows "the past 90 days of management events in an AWS Region". It does **not** show data events, Insights events or network activity events.
- To keep events **beyond this period**, log them to **S3** and use **Athena**. `[Certain]` (management, data and Insights events → trail → S3 bucket = long-term retention → Athena to analyze)
- **CloudTrail Lake** (SQL queries on events, up to 3,653 days ≈ 10 years) is **closed to new customers since 31 May 2026**; existing customers keep it. `[Certain]`

> **Corrections to your notes (section 10)**
> - **"Global service" (in your comparison section) is too simple:** event history is per Region, trails are multi-Region (console) or single-Region (CLI / API), and global-service events land in us-east-1.
> - **The event history (90 days) has management events only** (no data / Insights / network activity events).
> - **Insights:** two types, API call rate (write) and API error rate (read + write).
> - **New event type:** network activity events (VPC endpoints). **CloudTrail Lake** closed to new customers 31 May 2026.
> - Typos: "CloudTrial" / "Cloudtrial" → **CloudTrail**; "is enable" → **is enabled**; "an history if event" → **a history of events**; "AttchedRolePolicy" → **AttachRolePolicy** (that is the real API name); "Configure security / rules" → **Configuring**; "trail are configured" → **trails are configured**; "seprate" → **separate**; "wrire Event" → **write events**; "Management Event / Data Event" → **events**; "continously" → **continuously**; "genrated" → **generated**; "Event are stored" → **Events are stored**.

## 11. AWS Config

Source: [What is AWS Config](https://docs.aws.amazon.com/config/latest/developerguide/WhatIsConfig.html) · [Evaluating resources with Config rules](https://docs.aws.amazon.com/config/latest/developerguide/evaluate-config.html) · [Managed rules by trigger type](https://docs.aws.amazon.com/config/latest/developerguide/managed-rules-by-trigger-type.html) · [Custom rules](https://docs.aws.amazon.com/config/latest/developerguide/evaluate-config_develop-rules.html) · [Remediation](https://docs.aws.amazon.com/config/latest/developerguide/remediation.html) · [Aggregators](https://docs.aws.amazon.com/config/latest/developerguide/aggregate-data.html) · [Config pricing](https://aws.amazon.com/config/pricing/) · [Config FAQ](https://aws.amazon.com/config/faq/) · course slides (v49)

![AWS Config: recording, rules (managed, custom Lambda / Guard, triggers, no deny, pricing), auto-remediation of an expired IAM access key with an SSM document, notifications via EventBridge and SNS](diagrams/mon-12-aws-config.drawio.svg)

### AWS Config basics

- Helps with auditing and recording **compliance** of your AWS resources. `[Certain]`
- Helps record **configurations and changes over time**. `[Certain]`
- Questions that can be solved by AWS Config: `[Likely]`
  - Is there unrestricted SSH access to my security groups?
  - Do my buckets have any public access?
  - How has my ALB configuration changed over time?
- You can receive alerts (**SNS notifications**) for any changes. `[Certain]`
- AWS Config is a **per-Region** service. `[Certain]`: "You turn on AWS Config on a per-Region basis for your account."
- Can be **aggregated across Regions and accounts**. `[Certain]`: an **aggregator** collects configuration and compliance data from many accounts and Regions (or a whole AWS Organization); it is a **read-only** view and costs nothing extra.
- Possibility of storing the configuration data into **S3** (analyzed by Athena). `[Certain]` (delivery channel)

### Config rules

- Can use **AWS managed Config rules** (course: "over 75"). `[Certain]` that managed rules exist; **the docs list now has several hundred** (365+ counted on the list page).
- Can make **custom Config rules** (course: "must be defined in AWS Lambda"). `[Certain]`: the docs have two kinds: **Custom Lambda rules** and **Custom Policy rules** written in **AWS CloudFormation Guard** (policy-as-code).
  - Ex: evaluate if each EBS disk is of type gp2.
  - Ex: evaluate if each EC2 instance is t2.micro.
- Rules can be evaluated / triggered: `[Certain]`
  - for each config change
  - and / or at regular time intervals (docs: **1, 3, 6, 12 or 24 hours**)
- **Also in the docs:** evaluation modes **detective** (existing resources) and **proactive** (check before deployment). `[Certain]`
- **AWS Config rules do not prevent actions from happening** (no deny). `[Certain]`: "AWS Config rules do not prevent the user from making changes that could be non-compliant."
- **Pricing** (no free tier): `[Certain]` for the numbers below, us-east-1 examples on the pricing page

| Item | Price |
|---|---|
| Configuration item, **continuous** recording | **$0.003** per item recorded, per Region (your notes) |
| Configuration item, **periodic** recording | **$0.012** per item (newer) |
| Config rule evaluation | **$0.001** per evaluation for the **first 100,000** per Region, cheaper tiers above |
| Conformance pack evaluation | $0.001 for the first 100,000 |

### AWS Config resource view

- View **compliance** of a resource over time. `[Certain]`
- View **configuration** of a resource over time. `[Certain]`
- View **CloudTrail API calls** of a resource over time. `[Certain]`

### Config rules: remediations

- Automate remediation of non-compliant resources using **SSM Automation documents**. `[Certain]`
- Use **AWS-managed Automation documents** or create **custom Automation documents**. `[Certain]`
  - Tip (slide): you can create custom Automation documents that **invoke a Lambda function**. `[Likely]`
- You can set **remediation retries** if the resource is still non-compliant after auto-remediation. `[Likely]`
- Course example: IAM access key **expired** (NON_COMPLIANT) → AWS Config monitors → triggers auto-remediation action (SSM document `AWSConfigRemediation-RevokeUnusedIAMUserCredentials`, **retries: 5**) → **deactivates** the key. `[Likely]`

### Config rules: notifications

- Use **EventBridge** to trigger notifications when AWS resources are **non-compliant** (→ Lambda, SNS, SQS…). `[Likely]`
- Ability to send **configuration changes and compliance state notifications to SNS** (all events: use SNS filtering or filter at client side). `[Certain]` (SNS configuration stream)

> **Corrections to your notes (section 11)**
> - **"Over 75" managed rules is stale:** several hundred today.
> - **Custom rules:** Lambda **or** CloudFormation Guard (Custom Policy rules), not only Lambda.
> - **Pricing:** your $0.003 is the **continuous** recording price; periodic recording is $0.012; $0.001 per rule evaluation is for the first 100,000 per Region.
> - **Periodic frequencies:** 1, 3, 6, 12 or 24 hours; **proactive vs detective** modes added.
> - Typos: "recoding" → **recording**; "Quetion" → **Questions**; "my security group" → **my security groups**; "recive" → **receive**; "amanged" → **managed**; "custome" → **custom**; "evaluate id each" → **evaluate if each**; "remediations of" → **remediation of**; "resource are" → **resources are**; "Config Resource" → **AWS Config resource**.

## 12. CloudWatch vs CloudTrail vs Config

Source: [AWS decision guide: CloudTrail or CloudWatch?](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/cloudtrail-or-cloudwatch.html) · [Choosing an AWS monitoring service](https://docs.aws.amazon.com/decision-guides/latest/decision-guides/monitoring-on-aws-how-to-choose.html) · course slides (v49)

*(Diagram: [mon-13, at the top of section 1](#1-which-service-when-exam-keywords).)*

- **CloudWatch** `[Certain]`
  - Performance monitoring (metrics, CPU, network, etc.) & dashboards
  - Events & alerting
  - Log aggregation & analysis
- **CloudTrail** `[Certain]`
  - Record API calls made within your account by everyone
  - Can define trails for specific resources
  - Global service (course). **Docs:** trails can cover all Regions, but event history is per Region (see [section 10](#10-aws-cloudtrail)).
- **Config** `[Certain]`
  - Record configuration changes
  - Evaluate resources against compliance rules
  - Get timeline of changes and compliance
- The AWS decision guide in one line: CloudTrail is "primarily focused on governance, compliance, and operational auditing" (API activity); CloudWatch is "a monitoring and observability service". `[Certain]`

### Example: an Elastic Load Balancer

| Service | What it does for the ELB |
|---|---|
| **CloudWatch** | monitor the **incoming connections** metric; visualize **error codes as %** over time; make a **dashboard** to get an idea of your load balancer performance |
| **Config** | track **security group rules** for the load balancer; track **configuration changes** for the load balancer; ensure an **SSL certificate is always assigned** to the load balancer (compliance) |
| **CloudTrail** | track **who made any changes** to the load balancer with API calls |

`[Likely]` (course example; each capability is `[Certain]` from the sections above)

> **Corrections to your notes (section 12)**
> - CloudTrail "global service": see section 10.
> - Typos: "CloudTrial" → **CloudTrail**; "Perform monitoring" → **Performance monitoring**; "dashbords" → **dashboards**; "chages" → **changes**; "Ensur" → **Ensure**; "callsinterview" → **calls** (stray word at the end of your file).

## 13. SAA exam traps

1. **Memory / disk space used on EC2 is not a default metric** → unified CloudWatch agent (or a custom metric). Default: CPU, network, disk I/O, status checks.
2. **EC2 sends no logs by default** → CloudWatch agent **+ IAM role**. Forgetting the role is the classic "agent installed but no logs" answer.
3. **S3 export is not real time** (up to 12 h). Real time / near real time → **subscription filter** → Kinesis Data Streams / Firehose / Lambda.
4. **Logs Insights is a query engine**, not a streaming engine.
5. **Composite alarms** reduce noise; they can't do EC2 or Auto Scaling actions.
6. **EC2 recovery** keeps instance ID, private IP, Elastic IP, metadata; **only** with `StatusCheckFailed_System`; instance store data is lost.
7. **High-resolution alarms**: 10 s or 30 s periods need a high-resolution custom metric.
8. **CloudTrail is on by default** but only gives **90 days** of **management** events. Longer → trail → **S3 + Athena**.
9. **S3 GetObject / Lambda Invoke auditing** needs **data events** (off by default, extra cost).
10. **"Who deleted it?" = CloudTrail. "What did it look like / is it compliant?" = Config. "How is it performing?" = CloudWatch.**
11. **Config does not prevent** non-compliant changes. Prevent = IAM / SCP. Fix after the fact = Config remediation (SSM Automation).
12. **Config is per Region**; many accounts / Regions = **aggregator**.
13. **EventBridge + CloudTrail** = alert on any API call (root sign-in, SG change, DeleteTable).
14. **Cross-account event aggregation** = EventBridge **resource-based policy** on a central bus.
15. **Hybrid link monitoring without agents** = Network Synthetic Monitor (Direct Connect / VPN).
16. **Top-N talkers** = Contributor Insights; **Lambda cold starts** = Lambda Insights (layer); **containers** = Container Insights; **auto dashboards for .NET / SQL Server apps** = Application Insights.
17. **Old names the exam may use:** CloudWatch Events = EventBridge; Kinesis Data Firehose = Amazon Data Firehose.

## Corrections to your notes (all in one place)

1. **Metrics:** NetworkIn (not "Networkln"); Kinesis Data Firehose → Amazon Data Firehose; added retention, high resolution, EC2 basic vs detailed, no memory metric.
2. **Logs:** empty "Logs Aggregation Multi-Account & Multi Region" section filled; Logs Insights has 3 languages; cross-account subscriptions also support Lambda; OpenSearch only via Lambda / Firehose; log classes (Standard vs Essentials) and Live Tail added; export: SSE-S3 / SSE-KMS, 24 h timeout, don't use as a continuous archive.
3. **Agents:** the old CloudWatch Logs agent is **deprecated and no longer supported**; CPU "idle" (not "ideal"); "blocked" (not "bloqued").
4. **Alarms:** new actions (Lambda, Systems Manager OpsItems / incidents, investigations); composite alarms also have NOT / AT_LEAST, up to 100 alarms, no EC2 / ASG actions; recovery only with StatusCheckFailed_System, instance store lost; **`--state-reason`** (not "--state-reson").
5. **Network Synthetic Monitor:** "Publishes" (not "Piblished"); IPv4 / IPv6 (not both in one monitor); 30 / 60 s aggregation; Network Health Indicator.
6. **EventBridge:** scheduled rules are legacy → EventBridge Scheduler; empty "EventBridge Rules" section filled; up to 5 targets per rule; Pipes; Schema Registry (not "Registory").
7. **Insights:** Container Insights (not "CloudWatch Insights") uses the containerized agent / CloudWatch Observability add-on; Fargate (not "Farget"); Database Insights and SageMaker AI Insights exist.
8. **CloudTrail:** not purely global (per-Region history; multi-Region trails; us-east-1 for global services); event history = management events only; Insights has call-rate and error-rate types; network activity events; CloudTrail Lake closed to new customers 31 May 2026; `AttachRolePolicy` (not "AttchedRolePolicy").
9. **Config:** several hundred managed rules (not "over 75"); custom rules in Lambda **or** Guard; periodic 1/3/6/12/24 h; detective / proactive modes; pricing $0.003 continuous vs $0.012 periodic, $0.001 per evaluation for the first 100,000.
10. **Spelling (the rest):** every "CloudTrial" → CloudTrail; dashbords → dashboards; continers / conatiners → containers; Subcription → Subscription; diffrent → different; Lenth → Length; Alaram → Alarm; sigle → single; ststus → status; Attched → Attached; Shedule → Schedule; adavance → advance; Monitorinbg → Monitoring; throubleshooting → troubleshooting; summerizes → summarizes; dignostic → diagnostic; undarstand → understand; idetify → identify; buit-in → built-in; DynomoDB → DynamoDB; Powerd → Powered; vsibility → visibility; Ingights → Insights; enable → enabled; seprate → separate; wrire → write; continously → continuously; genrated → generated; recoding → recording; Quetion → Questions; recive → receive; amanged → managed; custome → custom; chages → changes; Ensur → Ensure; out-of-the boc → out-of-the-box.

## Interview questions

**1. An EC2 app is slow and you suspect memory. CloudWatch shows no memory graph. Why, and what do you do?**
<details><summary>Answer</summary>

EC2's default metrics come from the hypervisor: CPU, network, disk I/O, status checks. The hypervisor can't see memory inside the OS, so there is no memory metric. I install the **unified CloudWatch agent** (config stored in **SSM Parameter Store** so every instance gets the same file), give the instance role `CloudWatchAgentServerPolicy`, and collect `mem_used_percent`, disk used and swap. Then I alarm on it and graph it next to CPU. The same agent ships the app log files to CloudWatch Logs.
</details>

**2. Someone deleted a production security group rule at 2 AM. How do you find out who, and how do you stop it next time?**
<details><summary>Answer</summary>

**Who:** CloudTrail event history (90 days, management events) → filter on `RevokeSecurityGroupIngress` → it shows the IAM user / role, source IP, time and request. **What it looked like before:** AWS Config resource timeline for that security group. **Next time:** EventBridge rule on that CloudTrail API call → SNS / Slack, plus a Config rule (e.g. restricted-ssh or a custom rule) with **auto-remediation** (SSM Automation) to put it back. To actually **prevent** it: tighten IAM, or an SCP that denies SG changes outside the pipeline. Config alone doesn't block anything.
</details>

**3. You have 30 accounts. Security wants all application logs in one account, in near real time, and in S3 for a year.**
<details><summary>Answer</summary>

Course pattern: a **subscription filter** on each log group in each account → a **cross-account destination** in the logging account → **Kinesis Data Streams** → **Data Firehose** → **S3** (lifecycle to cheaper classes, 1-year expiry). The destination access policy allows the source accounts; an IAM role lets CloudWatch Logs write to the stream. Newer option: **CloudWatch Logs centralization** with AWS Organizations copies new logs from member accounts into the central account without building Kinesis. For API activity, an **organization trail** in CloudTrail into the same logging bucket.
</details>

**4. Our on-call gets 50 pages a night from CPU alarms that fix themselves. What would you change?**
<details><summary>Answer</summary>

First, **M out of N** datapoints (e.g. 3 of 5 minutes) instead of one breach, and the right statistic (p95 latency, not average CPU). Then a **composite alarm**: page only when high CPU **AND** high latency / 5xx are both in ALARM, and send the single-metric alarms to a low-priority channel. Alarm on symptoms users feel (ALB 5xx, p99 latency) rather than causes. If you have used Prometheus Alertmanager grouping / inhibition, say so: it is the same idea as a composite alarm.
</details>

**5. How would you get alerted if the root user signs in?**
<details><summary>Answer</summary>

CloudTrail records the `ConsoleLogin` event for root (management event, on by default). An **EventBridge rule** with an event pattern on `userIdentity.type = Root` and `eventName = ConsoleLogin` → **SNS topic** → email / Slack. Check which Region the sign-in event arrives in (global-service events are recorded in us-east-1) and create the rule there. Also turn on MFA for root and keep no root access keys.
</details>

**6. Explain the difference between CloudWatch, CloudTrail and Config with one load balancer.**
<details><summary>Answer</summary>

CloudWatch: request count, healthy host count, 5xx %, target response time, dashboard and alarms. CloudTrail: who changed the listener or deleted the target group, and when. Config: the listener and security group configuration over time, and a rule that checks an SSL certificate is always attached. Performance, actor, configuration.
</details>

## From-memory drill

Say or type the answer before you open it.

**1. Name the four parts of a CloudWatch metric, and the max number of dimensions.**
<details><summary>Answer</summary>

Namespace, metric name, dimensions, timestamp (plus value / unit). Up to 30 dimensions per metric.
</details>

**2. Metric retention for 1-minute, 5-minute and 1-hour data.**
<details><summary>Answer</summary>

1 min → 15 days, 5 min → 63 days, 1 h → 455 days (15 months). Under 60 s → 3 hours.
</details>

**3. Metric Streams: where can they go, and can you filter?**
<details><summary>Answer</summary>

Amazon Data Firehose (then S3, Redshift, OpenSearch…), quick setup to S3, partners (Datadog, Dynatrace, Elastic, New Relic, Splunk, Sumo Logic). Yes: include OR exclude filters, up to 1000.
</details>

**4. Log group vs log stream, retention options, encryption.**
<details><summary>Answer</summary>

Group = per application (arbitrary name); stream = per instance / file / container. Retention never expire (default) or 1 day-10 years. Encrypted by default at rest and in transit; optional own KMS key.
</details>

**5. Five places CloudWatch Logs can send logs, and which are real time.**
<details><summary>Answer</summary>

S3 (export, up to 12 h, `CreateExportTask`), Kinesis Data Streams, Data Firehose, Lambda, OpenSearch. Subscriptions (KDS, Lambda real time; Firehose near real time). Max 2 subscription filters per log group.
</details>

**6. Draw the multi-account log aggregation pattern.**
<details><summary>Answer</summary>

Account A / B, Regions 1-3: CloudWatch Logs → subscription filter → one Kinesis Data Stream (central) → Data Firehose → S3. Cross-account: subscription destination + destination access policy + IAM role allowed to PutRecord.
</details>

**7. Old Logs agent vs unified agent. Six metric groups of the unified agent.**
<details><summary>Answer</summary>

Old: logs only, deprecated. Unified: logs + system metrics, config in SSM Parameter Store, EC2 + on-prem. CPU, disk (+ disk IO), RAM, netstat, processes, swap.
</details>

**8. Alarm states, high-res periods, and four alarm targets.**
<details><summary>Answer</summary>

OK, INSUFFICIENT_DATA, ALARM. 10 s, 30 s or multiples of 60 s. EC2 stop / terminate / reboot / recover, Auto Scaling, SNS, (docs) Lambda, Systems Manager OpsItem / incident.
</details>

**9. EC2 recovery: which metric, what is kept, what is lost?**
<details><summary>Answer</summary>

StatusCheckFailed_System. Kept: instance ID, private IP, public IP, Elastic IP, metadata, placement group. Lost: RAM and instance store data.
</details>

**10. Network Synthetic Monitor in one breath.**
<details><summary>Answer</summary>

AWS ↔ on-prem over Direct Connect or Site-to-Site VPN, ICMP or TCP, IPv4 / IPv6, no agent, packet loss + latency → CloudWatch Metrics.
</details>

**11. Three EventBridge bus types, and what archive / replay / schema registry / resource policy do.**
<details><summary>Answer</summary>

Default (AWS services), partner (SaaS), custom (your apps). Archive all or filtered events, indefinitely or N days; replay them. Schema registry infers schemas and generates code, versioned. Resource-based policy lets other accounts / Regions send to the bus (aggregate the Organization's events).
</details>

**12. Four CloudWatch Insights in one line each.**
<details><summary>Answer</summary>

Container (ECS / EKS / K8s on EC2 / Fargate metrics + logs, agent for K8s), Lambda (system metrics + cold starts, as a layer), Contributor (top-N from logs), Application (auto dashboards for EC2 apps, SageMaker, findings to EventBridge + OpsCenter).
</details>

**13. CloudTrail: four event types, which are on by default, and retention.**
<details><summary>Answer</summary>

Management (on), data (off, high volume: S3 object-level, Lambda Invoke), network activity (off, VPC endpoints), Insights (off, unusual call / error rate). Event history 90 days of management events; longer → trail → S3 + Athena.
</details>

**14. Config: rules (types, triggers), does it block, remediation, notifications, price.**
<details><summary>Answer</summary>

Managed (hundreds) or custom (Lambda / Guard); on change and / or periodic (1-24 h). Doesn't block. Remediation = SSM Automation documents with retries. EventBridge for non-compliant, SNS for everything. $0.003 per continuous config item, $0.012 periodic, $0.001 per rule evaluation (first 100k).
</details>

**15. The ELB example for each of the three services.**
<details><summary>Answer</summary>

CloudWatch: incoming connections metric, error codes %, dashboard. Config: SG rules, config changes, SSL certificate always assigned. CloudTrail: who changed the load balancer.
</details>

## 30-second spoken answer

"On AWS I split observability into three questions. CloudWatch tells me how things are performing: metrics with namespaces and dimensions, logs in log groups that I query with Logs Insights or stream out with subscription filters, the unified agent for memory and log files on EC2, and alarms that notify SNS, scale, or recover an instance, with composite alarms to cut noise. CloudTrail tells me who did what: it's on by default with 90 days of management events, and I keep a trail in S3 with Athena for longer, adding data events when I need S3 object audits. AWS Config tells me what my resources look like and whether they're compliant, with rules, history and automatic remediation through Systems Manager. EventBridge connects them, so a CloudTrail API call or a Config change can trigger an alert or a fix."
