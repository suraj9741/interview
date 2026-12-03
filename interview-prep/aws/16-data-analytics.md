# Data & Analytics cheat sheet: Athena, Redshift, OpenSearch, EMR, QuickSight, Glue, Lake Formation, Managed Flink, MSK, big data ingestion pipeline (course section "Data & Analytics")

![Data & Analytics on AWS: ingest (IoT Core, Kinesis Data Streams, MSK, Data Firehose) → store (S3, Lake Formation) → catalog / transform (Glue, Data Catalog, EMR, Managed Flink) → query (Athena, Redshift, OpenSearch) → visualize (QuickSight, OpenSearch Dashboards)](diagrams/an-01-analytics-landscape.drawio.svg)

**What you learned (course section "Data & Analytics"):** Amazon Athena (and how to make it faster and cheaper, Federated Query), Amazon Redshift (cluster, snapshots and DR, loading data, Redshift Spectrum), Amazon OpenSearch Service (and its three ingestion patterns), Amazon EMR (node types and purchasing), Amazon QuickSight (integrations, dashboards and analyses), AWS Glue (ETL, Parquet conversion, Data Catalog, bookmarks, DataBrew, Studio, Streaming ETL), AWS Lake Formation, Amazon Managed Service for Apache Flink, Amazon MSK (Kinesis Data Streams vs MSK, MSK consumers) and the Big Data Ingestion Pipeline.

> **How to use this page.** This page is built from **your own notes**. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation** and the course slides (v49); the "Source" line under each heading links the AWS pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box in that section, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Your notes name four diagrams without content ("QuickSight Integration", "Lake Formation Centralized Permissions Example", "MSK Architecture high level", "MSK Consumers"), so they are filled in from the slides. Start with the two big tables: [which service when](#1-which-service-when-exam-keywords) and [comparison tables](#2-comparison-tables). Then redraw the [ingestion pipeline](#12-big-data-ingestion-pipeline) from memory and do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 2 Dec 2026). `[Likely]` = in the course (slides v49), but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam, learn the course number too: the question bank may still use it.

> **The big news first.** Six things you should know before the exam:
> 1. **Redshift has a real Multi-AZ mode now.** The course says "Multi-AZ for some clusters". Docs: provisioned **RA3 and RG** clusters can be Multi-AZ: compute in **2 AZs**, **one endpoint**, **RPO 0**, SLA **99.99%**.
> 2. **Kinesis Data Streams records are no longer capped at 1 MB.** Default is still **1 MiB**, but since Oct 2025 you can raise a stream to **10 MiB** (see [sheet 12](12-integration-messaging.md)). The "1 MB vs 10 MB" line in the Kinesis vs MSK table is out of date; learn both.
> 3. **Kinesis Data Firehose is now Amazon Data Firehose** (same service). Its buffer interval is **0-900 s** (default 300 s), so "every 1 minute" is the course example, not a limit.
> 4. **QuickSight has been renamed twice:** Amazon Quick Sight (Oct 2025, part of Amazon Quick Suite), then **AWS Quick Sight** (AWS What's New, 9 Nov 2026). Exam questions will still say QuickSight.
> 5. **MSK no longer needs ZooKeeper.** Kafka **3.7+** clusters can use **KRaft** mode; the controllers are managed by MSK at no extra cost. **MSK Serverless max message size is 8 MiB.**
> 6. **EMR "Master node" is now called the "primary node"** in the AWS docs. Same role.

## Contents

1. [Which service when (exam keywords)](#1-which-service-when-exam-keywords)
2. [Comparison tables](#2-comparison-tables)
3. [Amazon Athena](#3-amazon-athena)
4. [Amazon Redshift](#4-amazon-redshift)
5. [Amazon OpenSearch Service](#5-amazon-opensearch-service)
6. [Amazon EMR](#6-amazon-emr)
7. [Amazon QuickSight](#7-amazon-quicksight)
8. [AWS Glue](#8-aws-glue)
9. [AWS Lake Formation](#9-aws-lake-formation)
10. [Amazon Managed Service for Apache Flink](#10-amazon-managed-service-for-apache-flink)
11. [Amazon MSK (Managed Streaming for Apache Kafka)](#11-amazon-msk-managed-streaming-for-apache-kafka)
12. [Big Data Ingestion Pipeline](#12-big-data-ingestion-pipeline)
13. [SAA exam traps](#13-saa-exam-traps)
14. [Corrections to your notes (all in one place)](#corrections-to-your-notes-all-in-one-place)
15. [Interview questions](#interview-questions)
16. [From-memory drill](#from-memory-drill)
17. [30-second spoken answer](#30-second-spoken-answer)

---

## 1. Which service when (exam keywords)

Source: the service sections below (each row links to its section).

![Athena vs Redshift vs Spectrum, Glue vs EMR vs Lake Formation, Kinesis Data Streams vs MSK vs Firehose vs Flink, OpenSearch vs QuickSight](diagrams/an-12-which-analytics-service.drawio.svg)

| The question says… | Answer |
|---|---|
| "Analyze data in S3 using serverless SQL", "ad-hoc queries on VPC Flow Logs / ELB logs / CloudTrail" | [Athena](#3-amazon-athena) |
| "Run SQL across S3 + DynamoDB + RDS + on-premises in one query, serverless" | [Athena Federated Query](#athena-federated-query) |
| "Make Athena faster / cheaper" | Parquet or ORC + compression + partitions + larger files ([3](#athena-performance-improvement)) |
| "Data warehouse", "OLAP", "complex joins and aggregations", "BI on petabytes" | [Redshift](#4-amazon-redshift) |
| "Already have Redshift, query S3 data without loading it" | [Redshift Spectrum](#redshift-spectrum) |
| "Copy Redshift backups to another Region for DR" | Cross-Region snapshot copy ([4](#redshift-snapshots-and-dr)) |
| "Search any field, partial match", "full-text search", "log analytics with dashboards" | [OpenSearch](#5-amazon-opensearch-service) |
| "Search DynamoDB items by any attribute" | DynamoDB Streams → Lambda → OpenSearch ([5](#opensearch-patterns)) |
| "Hadoop", "Spark / HBase / Presto / Flink cluster", "big data processing, web indexing" | [EMR](#6-amazon-emr) |
| "Cheapest EMR capacity that can be interrupted" | Task nodes on Spot ([6](#emr-node-types-and-purchasing)) |
| "BI dashboards", "per-session pricing", "embed dashboards", "column-level security in BI" | [QuickSight](#7-amazon-quicksight) |
| "Serverless ETL", "convert CSV/JSON to Parquet", "central metadata catalog" | [Glue](#8-aws-glue) (Data Catalog) |
| "Don't re-process old data in ETL" | Glue Job Bookmarks |
| "Clean / normalize data visually without code" | Glue DataBrew |
| "Set up a data lake in days", "row- and column-level permissions on the data lake" | [Lake Formation](#9-aws-lake-formation) |
| "Real-time stream processing with Apache Flink (Java, Scala, SQL)" | [Managed Service for Apache Flink](#10-amazon-managed-service-for-apache-flink) |
| "Managed Apache Kafka", "existing Kafka app", "messages larger than 1 MB" | [Amazon MSK](#11-amazon-msk-managed-streaming-for-apache-kafka) |
| "Load streaming data into S3 / Redshift / OpenSearch, near real time, no code" | Amazon Data Firehose ([sheet 12](12-integration-messaging.md)) |
| "Serverless pipeline: IoT → real time → transform → SQL → reports → dashboards" | [the ingestion pipeline](#12-big-data-ingestion-pipeline) |

## 2. Comparison tables

Source: the service sections below. Numbers are `[Certain]` from the AWS pages in those sections unless the cell says "course".

### 2a. Athena vs Redshift vs Redshift Spectrum

| | **Athena** | **Redshift** | **Redshift Spectrum** |
|---|---|---|---|
| What | serverless SQL query engine on S3 (built on Presto) | data warehouse, **OLAP**, columnar, MPP (based on PostgreSQL) | Redshift feature: query S3 from Redshift |
| Where the data lives | stays in **S3** | **loaded** into Redshift (COPY) | stays in **S3** |
| Servers | none | provisioned cluster (leader + compute nodes) or **Redshift Serverless** | needs a Redshift cluster (or Serverless) to **start** the query; runs on thousands of Spectrum nodes |
| Speed | good for ad-hoc | **fastest** for repeated complex joins / aggregations (course: "thanks to indexes") | between: S3 scan, but joins with local Redshift tables |
| Pricing | **$5 per TB scanned** (course; pricing-page example) | per node-hour (reserved nodes cheaper) or RPU-hours (Serverless) | per TB scanned on top of the cluster (`[Likely]`, not on the pages read) |
| Catalog | Glue Data Catalog | internal | external catalog (Glue Data Catalog) |
| Pick it when | "serverless, ad-hoc SQL on S3, logs" | "data warehouse, BI, complex queries" | "already use Redshift, don't want to load S3 data" |

### 2b. Glue vs EMR (vs Lake Formation)

| | **Glue** | **EMR** | **Lake Formation** |
|---|---|---|---|
| What | managed **ETL**, fully **serverless** (Apache Spark) | managed **Hadoop cluster** on EC2 (Spark, HBase, Presto, Flink, Hive…) | managed **data lake** setup and governance, **built on Glue** |
| You manage | nothing (jobs only) | node types, instance types, Spot / On-Demand / Reserved, scaling | permissions, blueprints, sources |
| Extras | Data Catalog, crawlers, Job Bookmarks, DataBrew, Studio, Streaming ETL | long-running or transient clusters, auto scaling, Spot integration | row / column / cell-level security, centralized permissions, ML Transforms de-dup |
| Pick it when | "serverless ETL, convert to Parquet, catalog" | "Hadoop / Spark cluster, full control, big data processing" | "data lake in days, fine-grained access for many users" |

### 2c. Kinesis Data Streams vs Amazon MSK (vs Firehose vs Managed Flink)

![Kinesis Data Streams vs Amazon MSK: message size, shards vs partitions, scaling, encryption, retention, API](diagrams/an-10-kinesis-vs-msk.drawio.svg)

| | **Kinesis Data Streams** | **Amazon MSK** |
|---|---|---|
| Message size | **1 MB limit** (course). Docs: 1 MiB default, **raise to 10 MiB** per stream (since Oct 2025) `[Certain]` | **1 MB default, configure higher (ex: 10 MB)** (course). Docs: `message.max.bytes` is configurable; **MSK Serverless max 8 MiB** `[Certain]` |
| Unit | Data Streams with **shards** | Kafka **topics** with **partitions** |
| Scaling | **shard splitting and merging** | **can only add partitions** to a topic |
| In-flight encryption | **TLS** | **PLAINTEXT or TLS** |
| At-rest encryption | **KMS** | **KMS** |
| Retention | 24 h default, up to 365 days ([sheet 12](12-integration-messaging.md)) | **as long as you want** (EBS; `retention.ms = -1` = infinite; tiered storage) |
| Ops model | AWS API, serverless (provisioned or on-demand) | open-source Kafka API, brokers in **your VPC** (or MSK Serverless) |

| Streaming service | Job | Reads from |
|---|---|---|
| Kinesis Data Streams | real-time stream in, replay | producers (SDK, KPL, agents) |
| Amazon MSK | managed Kafka stream in | Kafka producers |
| Amazon Data Firehose | **load** a stream into S3 / Redshift / OpenSearch / 3rd party, near real time, optional Lambda transform | Direct PUT, Kinesis Data Streams, MSK |
| Managed Service for Apache Flink | **process / analyze** a stream in real time with Flink | Kinesis Data Streams, MSK (**not Firehose**) |

### 2d. All Data & Analytics services at a glance

| Service | One line | Serverless? | Exam keyword |
|---|---|---|---|
| Athena | SQL on S3 | yes | "serverless SQL on S3" |
| Redshift | data warehouse (OLAP) | provisioned or Serverless | "warehouse, BI, joins" |
| Redshift Spectrum | Redshift querying S3 | needs Redshift | "query S3 without loading, from Redshift" |
| OpenSearch | search + log analytics | managed cluster or Serverless | "search any field" |
| EMR | Hadoop / Spark cluster | EC2 cluster (also EMR Serverless) | "Hadoop, Spark, big data" |
| QuickSight | BI dashboards | yes | "dashboards, SPICE" |
| Glue | ETL + Data Catalog | yes | "serverless ETL, Parquet, catalog" |
| Lake Formation | governed data lake | yes (on Glue) | "data lake in days, fine-grained access" |
| Managed Flink | stream processing | managed | "Apache Flink, real-time analytics" |
| MSK | managed Kafka | provisioned or Serverless | "Kafka" |

---

## 3. Amazon Athena

Source: [Athena pricing](https://aws.amazon.com/cn/athena/pricing/) · [What is Amazon Athena](https://docs.aws.amazon.com/athena/latest/ug/what-is.html) · [Athena: optimize data](https://docs.aws.amazon.com/athena/latest/ug/performance-tuning-data-optimization-techniques.html) · [Athena Query Federation SDK](https://docs.aws.amazon.com/athena/latest/ug/connect-data-source-federation-sdk.html) · course slides (v49)

![Amazon Athena: S3 → Athena → QuickSight, the four performance tips, and Federated Query through Lambda data source connectors](diagrams/an-02-athena.drawio.svg)

- **Serverless query service to analyze data stored in Amazon S3.** You "pay only for the queries you run". `[Certain]`
- **Uses standard SQL language to query the files** (course: built on Presto). `[Likely]`
- **Supports CSV, JSON, ORC, Avro and Parquet.** `[Likely]` (the docs page read names Parquet / ORC as columnar and JSON / CSV as text formats)
- **Pricing: $5 per TB of data scanned.** `[Certain]` from the pricing page's worked example ("3 × 5 USD/TB"). Federated queries are billed per TB scanned too, **minimum 10 MB per query**. `[Certain]`
- **Commonly used with Amazon QuickSight for reporting / dashboards.** `[Likely]`
- **Use cases: business intelligence / analytics / reporting; analyze and query VPC Flow Logs, ELB logs, CloudTrail trails, etc.** `[Likely]`
- **Exam tip: analyze data in S3 using serverless SQL → Athena.**

### Athena performance improvement

The idea: **you pay per TB scanned, so scanning less = faster and cheaper.**

| Tip | Details from your notes | Docs check |
|---|---|---|
| **Use columnar data** for cost savings (less scan) | **Apache Parquet or ORC** recommended; **huge performance improvement**; **use Glue to convert** your data to Parquet or ORC | "Columnar file formats like Parquet and ORC are designed for distributed analytics workloads." `[Certain]` |
| **Compress data** for smaller retrievals | bzip2, gzip, lz4, snappy, **zlib**, zstd… | gzip and zstd named on the docs page `[Certain]`; full list `[Likely]` |
| **Partition** datasets in S3 for easy querying on **virtual columns** | `s3://yourBucket/pathToTable/<PARTITION_COLUMN_NAME>=<VALUE>/<PARTITION_COLUMN_NAME>=<VALUE>/<PARTITION_COLUMN_NAME>=<VALUE>/…` Example: `s3://athena-examples/flight/parquet/year=1991/month=1/day=1/` | Partitions are virtual columns; a `WHERE year=1991` skips the other folders. **Partition projection** keeps partition info as rules in table properties (good for very many partitions). `[Certain]` |
| **Use larger files** (> 128 MB) to minimize overhead | many small files = per-file overhead | Docs say avoid many small files; the "128 MB" number is the course's `[Likely]` (docs: Parquet row groups default to 128 MB) |

### Athena Federated Query

- **Allows you to run SQL queries across data stored in relational, non-relational, object and custom data sources (AWS or on-premises).** `[Likely]`
- **Uses Data Source Connectors that run on AWS Lambda to run Federated Queries** (e.g. CloudWatch Logs, DynamoDB, RDS, …). `[Certain]`: federated queries "invoke AWS Lambda functions in your account" (pricing page); connector configuration "is done through Lambda" (SDK page).
- Slide examples of sources: **ElastiCache, DocumentDB, DynamoDB, Redshift, CloudWatch Logs, RDS / Aurora, HBase in EMR, on-premises databases.** `[Likely]`
- **Store the results back in Amazon S3.** `[Likely]`

> **Corrections to your notes (section 3)**
> - "CloudTrial trials" → **CloudTrail trails**. "Quickesight" → **QuickSight**. "dashbords" → **dashboards**. "DynomoDB" → **DynamoDB**.
> - "zlip" → **zlib** (the slide has the same typo). "yo minimize" → **to** minimize. "improvment" → improvement, "retrivals" → retrievals.
> - **Price is correct** ($5 per TB scanned). Add: federated queries have a **10 MB minimum per query**.

## 4. Amazon Redshift

Source: [Redshift system architecture](https://docs.aws.amazon.com/redshift/latest/dg/c_high_level_system_architecture.html) · [Provisioned clusters](https://docs.aws.amazon.com/redshift/latest/mgmt/working-with-clusters.html) · [Serverless vs provisioned](https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-console-comparison.html) · [Snapshots and backups](https://docs.aws.amazon.com/redshift/latest/mgmt/working-with-snapshots.html) · [Serverless snapshots and recovery points](https://docs.aws.amazon.com/redshift/latest/mgmt/serverless-snapshots-recovery-points.html) · [Multi-AZ deployment](https://docs.aws.amazon.com/redshift/latest/mgmt/managing-cluster-multi-az.html) · [Redshift Spectrum overview](https://docs.aws.amazon.com/redshift/latest/dg/c-spectrum-overview.html) · [Columnar storage](https://docs.aws.amazon.com/redshift/latest/dg/c_columnar_storage_disk_mem_mgmnt.html)

![Amazon Redshift: leader node and compute nodes, snapshots copied to another Region, three ways to load data, and Redshift Spectrum querying S3](diagrams/an-03-redshift.drawio.svg)

### Redshift overview

- **Redshift is based on PostgreSQL** ("based on open standard PostgreSQL") `[Certain]`, **but it's not used for OLTP**.
- **It's OLAP: online analytical processing (analytics and data warehousing).** `[Certain]` (columnar storage is for analytic queries; row storage is "optimal for OLTP")
- **10x better performance than other data warehouses, scales to PBs of data.** `[Likely]` (marketing claim from the course)
- **Columnar storage of data (instead of row based) and parallel query engine** (MPP). `[Certain]`
- **Two modes: provisioned cluster or Serverless.** Serverless: you pay "in RPU-hours on a per-second basis, with a 60-second minimum charge". `[Certain]`
- **Has a SQL interface for performing the queries** (JDBC / ODBC). `[Likely]`
- **BI tools such as Amazon QuickSight or Tableau integrate with it.** `[Likely]`
- **vs Athena: faster queries / joins / aggregations thanks to indexes.** `[Likely]` (course wording; Redshift actually uses sort keys, distribution and zone maps rather than classic indexes, but the exam point stands: Redshift is faster for heavy repeated analytics)

### Redshift cluster

| Node | Job | Docs |
|---|---|---|
| **Leader node** | **query planning, results aggregation** | "manages communications with client programs and all communication with compute nodes. It parses and develops execution plans" `[Certain]` |
| **Compute node** | **performs the queries, sends results to the leader** | "run the compiled code and send intermediate results back to the leader node for final aggregation"; each node is split into **slices** `[Certain]` |

- **You only pay for compute nodes** (the leader node is free). `[Certain]`
- **Provisioned mode: choose instance (node) type in advance; can reserve instances for cost savings** ("Reserved nodes … offer significant discounts over on-demand nodes"). `[Certain]`

### Redshift snapshots and DR

| Fact (your notes) | Check |
|---|---|
| **Redshift has "Multi-AZ" mode for some clusters** | **Docs: provisioned RA3 or RG clusters**; compute in **2 AZs**, accessed through **one endpoint**; if an AZ fails the other AZ keeps processing; **RPO 0**; SLA **99.99%** (vs 99.9% single-AZ). `[Certain]` |
| **Snapshots are point-in-time backups of a cluster, stored internally in S3** | `[Likely]` |
| **Snapshots are incremental (only what has changed is saved)** | `[Certain]` |
| **You can restore a snapshot into a new cluster** | "When you restore from a snapshot, Amazon Redshift creates a new cluster." `[Certain]` |
| **Automated: every 8 hours, every 5 GB, or on a schedule. Retention 1 to 35 days** | Docs: "about every eight hours or following every 5 GB **per node** of data changes, or whichever comes first"; custom schedule minimum 1 h apart; **default retention 1 day**, RA3 / RG **1-35 days**. `[Certain]` |
| **Manual: snapshot is retained until you delete it** | "retained indefinitely, even after you delete your cluster." `[Certain]` |
| **You can configure Redshift to automatically copy snapshots (automated or manual) of a cluster to another AWS Region** | `[Likely]` (cross-Region copy is the standard DR answer; not on the pages read) |
| Redshift **Serverless** (added) | **recovery points every 30 minutes** (or 5 GB per node of changes), **kept 24 hours**; manual snapshots for longer. `[Certain]` |

### Loading data into Redshift

**Large inserts are MUCH better** (write data in batches). Three ways from the slide: `[Likely]`

| Way | How |
|---|---|
| **Amazon Data Firehose** | Firehose → S3 bucket → **COPY** into Redshift (Firehose issues the COPY for you) |
| **S3 using the COPY command** | `copy customer from 's3://mybucket/mydata' iam_role 'arn:aws:iam::0123456789012:role/MyRedshiftRole';` Without **Enhanced VPC Routing** the load goes through the internet; **with Enhanced VPC Routing** it goes through your VPC |
| **EC2 instance with the JDBC driver** | your app inserts rows; **better to write data in batches** |

### Redshift Spectrum

- **Query data that is already in S3 without loading it.** Tables are defined "in an external data catalog" and you can "query and join the tables just as you do any other Amazon Redshift table". `[Certain]`
- **Must have a Redshift cluster available to start the query.** `[Likely]` (course; the docs describe Spectrum as part of your cluster / Serverless)
- **The query is then submitted to thousands of Redshift Spectrum nodes.** Docs: Spectrum "resides on dedicated Amazon Redshift servers that are independent of your cluster" and "can potentially use thousands of instances". `[Certain]`
- **The S3 bucket must be in the same Region as the cluster.** `[Certain]`

> **Corrections to your notes (section 4)**
> - "PostgresSQL" → **PostgreSQL**. "Probisioned" → **Provisioned**. "anather" → another. "shedule" → schedule. "large insart are Much batter" → **large inserts are MUCH better**.
> - **Multi-AZ is no longer "some clusters" in one Region**: it is a documented option for **RA3 and RG** provisioned clusters (2 AZs, one endpoint, RPO 0, 99.99%).
> - **5 GB is per node** of changed data, and the **default automated retention is 1 day** (range 1-35).
> - **Spectrum** is a separate fleet "independent of your cluster", but you still need Redshift to run the query; the S3 bucket must be in the **same Region**.
> - "faster thanks to indexes" is the course's simplification: Redshift uses columnar storage, sort keys and MPP.

## 5. Amazon OpenSearch Service

Source: [SQL support in OpenSearch Service](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/sql-support.html) · [Plugins by engine version](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/supported-plugins.html) · course slides (v49)

![OpenSearch facts and three ingestion patterns: DynamoDB Streams + Lambda; CloudWatch Logs subscription filter to Lambda (real time) or Firehose (near real time); Kinesis Data Streams to Firehose or Lambda](diagrams/an-04-opensearch-patterns.drawio.svg)

- **Amazon OpenSearch is the successor to Amazon Elasticsearch Service.** `[Likely]` (renamed in 2021; the docs still say "for legacy Elasticsearch domains…")
- **In DynamoDB, queries only exist by primary key or indexes…** `[Likely]`
- **With OpenSearch, you can search any field, even partial matches.** `[Likely]`
- **It's common to use OpenSearch as a complement to another database.** `[Likely]`
- **Two modes: managed cluster or serverless cluster** (OpenSearch Serverless). `[Likely]`
- **Does not natively support SQL (can be enabled via a plugin).** Docs: SQL support (the **OpenSearch SQL plugin**) "is available on domains running OpenSearch or Elasticsearch 6.5 or higher". `[Certain]` Exam answer: still "SQL via plugin".
- **Ingestion from Kinesis Data Firehose (now Amazon Data Firehose), AWS IoT and CloudWatch Logs.** `[Likely]`
- **Security through Cognito and IAM, KMS encryption, TLS.** `[Likely]`
- **Comes with OpenSearch Dashboards (visualization).** `[Likely]`

### OpenSearch patterns

| Pattern | Flow | Note |
|---|---|---|
| **DynamoDB** | DynamoDB table (CRUD) → **DynamoDB Stream** → **Lambda** → OpenSearch | app has an API to **search** items (OpenSearch) and an API to **retrieve** items (DynamoDB) |
| **CloudWatch Logs, real time** | CloudWatch Logs → **subscription filter** → **Lambda (managed by AWS)** → OpenSearch | real time |
| **CloudWatch Logs, near real time** | CloudWatch Logs → subscription filter → **Data Firehose** → OpenSearch | near real time |
| **Kinesis Data Firehose** | Kinesis Data Streams → **Data Firehose** (optional **Lambda** data transformation) → OpenSearch | near real time |
| **Kinesis Data Streams** | Kinesis Data Streams → **Lambda** → OpenSearch | real time |

> **Corrections to your notes (section 5)**
> - "DynomoDB" → DynamoDB, "anather" → another, "supprot" → support, "Dashbords" → Dashboards, "encryptions" → encryption.
> - **SQL:** the SQL plugin is part of OpenSearch Service on OpenSearch / Elasticsearch 6.5+ domains. For the exam, "not native SQL, plugin" is still the answer.
> - Kinesis Data Firehose is now **Amazon Data Firehose**.

## 6. Amazon EMR

Source: [Instance types and Spot best practices](https://docs.aws.amazon.com/emr/latest/ManagementGuide/emr-plan-instances-guidelines.html) · [Instance purchasing options](https://docs.aws.amazon.com/emr/latest/ManagementGuide/emr-instance-purchasing-options.html) · [Benefits of EMR](https://docs.aws.amazon.com/emr/latest/ManagementGuide/emr-overview-benefits.html)

![Amazon EMR: facts, primary / core / task nodes, and On-Demand, Reserved and Spot purchasing](diagrams/an-05-emr.drawio.svg)

- **EMR stands for "Elastic MapReduce".** `[Likely]`
- **EMR helps create Hadoop clusters (big data) to analyze and process vast amounts of data.** `[Certain]` (install "Hadoop", "Hive, Pig, or Spark")
- **The cluster can be made of hundreds of EC2 instances.** `[Likely]`
- **EMR comes bundled with Apache Spark, HBase, Presto, Flink…** `[Likely]` (Presto is also offered as Trino today)
- **EMR takes care of all the provisioning and configuration.** `[Likely]`
- **Auto scaling and integrated with Spot instances.** `[Certain]`
- **Use cases: data processing, machine learning, web indexing, big data…** `[Likely]`

### EMR node types and purchasing

| Node (your notes) | Job | Lifetime | Docs check |
|---|---|---|---|
| **Master node** (docs: **primary node**) | **manage the cluster, coordinate, manage health** | long running | launch on Spot "only if … sudden termination is acceptable" `[Certain]` |
| **Core node** | **run tasks and store data** (HDFS) | long running | Spot "only … when partial HDFS data loss is tolerable" `[Certain]` |
| **Task node (optional)** | **just run tasks** (no HDFS data) | **usually Spot** | "a strategic way to expand the capacity of your cluster while minimizing costs" `[Certain]` |

| Purchasing option | Your notes | Docs check |
|---|---|---|
| **On-Demand** | reliable, predictable, won't be terminated | `[Certain]` |
| **Reserved (min 1 year)** | cost savings; **EMR will automatically use them if available** | EMR uses the RI when a matching On-Demand instance launches in its scope and RI capacity is left `[Certain]` |
| **Spot instances** | cheaper, can be terminated, less reliable | `[Certain]` |

- **Can have a long-running cluster, or a transient (temporary) cluster.** Transient = "automatically terminated … after all the steps complete". `[Certain]`
- Added: **instance fleets** mix On-Demand and Spot with **up to 5 instance types** to hit a target capacity; **uniform instance groups** use one type and one purchase option per group. `[Certain]`

> **Corrections to your notes (section 6)**
> - "APache" → Apache, "amanage" → manage, "optinal" → optional, "Pusrchasing" → Purchasing, "log-running" → **long-running**.
> - AWS now calls the master node the **primary node**. Exam questions may use either.

## 7. Amazon QuickSight

Source: [Quick Sight FAQs](https://aws.amazon.com/quick/quicksight/faqs/) · [Quick User Guide document history](https://docs.aws.amazon.com/quick/latest/userguide/doc-history.html) · [Amazon Quick is now AWS Quick (What's New, 9 Nov 2026)](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-quick-aws-quick/) · [QuickSight evolves to AWS Quick (blog)](https://aws.amazon.com/blogs/business-intelligence/reimagine-business-intelligence-amazon-quicksight-evolves-to-amazon-quick-suite/) · course slides (v49)

![Amazon QuickSight: data sources, SPICE, Enterprise edition column-level security, users and groups inside QuickSight, analysis → publish → dashboard → share](diagrams/an-06-quicksight.drawio.svg)

- **Serverless, machine learning-powered business intelligence service to create interactive dashboards.** `[Likely]`
- **Fast, automatically scalable, embeddable, with per-session pricing.** Docs: a monthly fee **per user**, plus **capacity pricing** where "each session … is 30 minutes long". `[Certain]`
- **Use cases: business analytics, building visualizations, performing ad-hoc analysis, getting business insights using data.** `[Likely]`
- **Integrated with RDS, Aurora, Athena, Redshift, S3…** `[Certain]`
- **In-memory computation using the SPICE engine if data is imported into QuickSight** (SPICE = "Super-fast, Parallel, In-memory Calculation Engine"). `[Certain]`
- **Enterprise edition: possibility to set up Column-Level Security (CLS).** `[Likely]` (Row-level security is also an Enterprise feature `[Certain]`)
- **Name (added):** QuickSight → **Amazon Quick Sight** (9 Oct 2025, inside Amazon Quick Suite) → **AWS Quick Sight** (9 Nov 2026). `[Certain]` Same BI service.

### QuickSight integrations

Filled in from the slide (your notes had only the heading). `[Likely]` (the FAQ confirms RDS, Aurora, Redshift, Athena, S3, file uploads, on-premises SQL Server / MySQL / PostgreSQL and SaaS such as Salesforce `[Certain]`)

| Data source group | Examples |
|---|---|
| AWS services | RDS, Aurora, Redshift, Athena, S3, OpenSearch, Timestream |
| SaaS | e.g. Salesforce |
| Imports | Excel, CSV, JSON, TSV, ELF & CLF (log formats) |
| On-premises databases | via JDBC |

### QuickSight: dashboard and analysis

- **Define Users (Standard edition) and Groups (Enterprise edition).** **These users and groups exist only within QuickSight, not IAM!** `[Likely]`
- **A dashboard is a read-only snapshot of an analysis that you can share**, and **preserves the configuration of the analysis (filtering, parameters, controls, sort).** `[Likely]`
- **You can share the analysis or the dashboard with users or groups.** "You can share an analysis, dashboard, or story." `[Certain]`
- **To share a dashboard, you must first publish it.** `[Likely]` (the FAQ says you "publish the dashboard to an audience")
- **Users who see the dashboard can also see the underlying data.** `[Likely]`

> **Corrections to your notes (section 7)**
> - "pre-session pricing" → **per-session** pricing. "powerd" → powered, "intractive dashbords" → interactive dashboards, "underlysing" → underlying, "QuickeSight" → QuickSight.
> - **Renamed:** AWS Quick Sight (Nov 2026). The exam still says QuickSight.

## 8. AWS Glue

Source: [AWS Glue components](https://docs.aws.amazon.com/glue/latest/dg/components-overview.html) · [Job bookmarks](https://docs.aws.amazon.com/glue/latest/dg/monitor-continuations.html) · [Streaming ETL jobs](https://docs.aws.amazon.com/glue/latest/dg/add-job-streaming.html) · [AWS Glue Streaming](https://docs.aws.amazon.com/glue/latest/dg/streaming-chapter.html) · [Glue DataBrew (Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/serverless-etl-aws-glue/databrew.html) · [AWS Glue (whitepaper)](https://docs.aws.amazon.com/whitepapers/latest/big-data-analytics-options/aws-glue.html)

![AWS Glue: ETL from S3 / RDS to Redshift, event-driven CSV to Parquet conversion for Athena, the Data Catalog with crawlers and its consumers, and bookmarks / DataBrew / Studio / Streaming ETL](diagrams/an-07-glue.drawio.svg)

- **Managed extract, transform and load (ETL) service.** `[Certain]` ("a serverless data integration service")
- **Useful to prepare and transform data for analytics.** `[Likely]`
- **Fully serverless service.** `[Certain]`
- Slide example: **S3 bucket + Amazon RDS → Glue ETL (extract, transform) → load into Redshift (data warehouse).** `[Likely]`

### Convert data into Parquet format

Slide flow (your notes had only the heading): **S3 PUT of a CSV file → S3 event notification → Lambda (EventBridge works as an alternative) → triggers a Glue ETL job → writes Parquet to an output bucket → analyze with Athena.** `[Likely]` (Glue job bookmarks support Parquet and ORC on Glue 1.0+ `[Certain]`)

### Glue Data Catalog

- **Glue Data Catalog: catalog of datasets.** "a central repository to store structural and operational metadata". `[Certain]`
- **Glue Data Crawlers** discover data in **S3, RDS, DynamoDB and JDBC** sources and **write the metadata** (databases, tables) into the catalog automatically. `[Certain]`
- **Used by Athena, Redshift Spectrum and EMR** (and by Glue ETL jobs). `[Certain]`

### Glue: things to know at a high level

| Feature | Your notes | Docs check |
|---|---|---|
| **Glue Job Bookmarks** | prevent re-processing old data | "help AWS Glue maintain state information and prevent the reprocessing of old data"; JDBC sources + some S3 sources; options Enable / **Disable (default)** / Pause `[Certain]` |
| **Glue DataBrew** | clean and normalize data using pre-built transformations | "more than **250** built-in transformations, with a visual point-and-click interface" `[Certain]` |
| **Glue Studio** | new GUI to create, run and monitor ETL jobs | create ETL jobs "through a visual canvas" `[Certain]` |
| **Glue Streaming ETL** | built on Apache Spark Structured Streaming; compatible with Kinesis Data Streams, Kafka, MSK (managed Kafka) | "built on the Apache Spark Structured Streaming engine"; sources Kinesis Data Streams, Apache Kafka, Amazon MSK `[Certain]`; job bookmarks are **not** supported for streaming jobs `[Certain]` |

> **Corrections to your notes (section 8)**
> - "conver data into Paruet format" → **convert data into Parquet format**.
> - "Kinesis Data Streaming" → **Kinesis Data Streams**.
> - "Build on apache Spark" → **built on Apache Spark** Structured Streaming.

## 9. AWS Lake Formation

Source: [Data filtering and cell-level security](https://docs.aws.amazon.com/lake-formation/latest/dg/data-filtering.html) · [Blueprints and workflows](https://docs.aws.amazon.com/lake-formation/latest/dg/workflows-about.html) · [Lake Formation Developer Guide (PDF)](https://docs.aws.amazon.com/pdfs/lake-formation/latest/dg/lake-formation-dg.pdf) · course slides (v49)

![AWS Lake Formation: sources (S3, RDS/Aurora, on-premises SQL and NoSQL) → crawlers, ETL, Data Catalog, security, access control → data lake in S3 → Athena, Redshift, EMR, QuickSight with centralized permissions](diagrams/an-08-lake-formation.drawio.svg)

- **Data lake = central place to have all your data for analytics purposes.** `[Likely]`
- **Fully managed service that makes it easy to set up a data lake in days.** `[Likely]` (docs: "centrally govern, secure, and globally share data for analytics and machine learning" `[Certain]`)
- **Discover, cleanse, transform and ingest data into your data lake.** `[Likely]`
- **It automates many complex manual steps (collecting, cleansing, moving, cataloging data…) and de-duplicates (using ML Transforms).** `[Likely]` (the de-dup ML transform is Glue's **FindMatches**)
- **Combine structured and unstructured data in the data lake.** `[Likely]`
- **Out-of-the-box source blueprints: S3, RDS, relational and NoSQL DBs…** Docs: blueprints **database snapshot** and **incremental database** (from a **JDBC** source) and **log file** (**CloudTrail, ELB and ALB logs**); a blueprint creates a workflow of "AWS Glue crawlers, jobs, and triggers". `[Certain]`
- **Fine-grained access control for your applications (row and column level).** Docs: "column-level security, row-level security, and **cell-level** security" through data filters, enforced by "Amazon Athena, Amazon EMR, and Amazon Redshift Spectrum". `[Certain]`
- **Built on top of AWS Glue** (uses the Glue Data Catalog). `[Certain]`

**What Lake Formation contains** (slide): **source crawlers, ETL and data prep, Data Catalog, security settings, access control.** Data sources: **S3, RDS, Aurora, on-premises databases (SQL and NoSQL)**; data lake **stored in S3**; consumers: **Athena, Redshift, EMR** (and users through QuickSight). `[Likely]`

**Centralized permissions example** (your notes had only the heading): data from S3 and RDS / Aurora is ingested into the Lake Formation data lake; **access control** (e.g. **column-level security**) is set once in Lake Formation, and users querying through **Athena** or **QuickSight** only see what they are allowed to see. No need to repeat S3 bucket policies and per-service IAM rules. `[Likely]`

> **Corrections to your notes (section 9)**
> - "purpuses" → purposes.
> - Add **cell-level** security (docs) to row and column level.
> - Blueprint sources per docs: **JDBC databases** (snapshot or incremental) and **log files** (CloudTrail, ELB, ALB).

## 10. Amazon Managed Service for Apache Flink

Source: [Amazon Managed Service for Apache Flink docs](https://docs.aws.amazon.com/managed-flink/) · [Add streaming data sources](https://docs.aws.amazon.com/managed-flink/latest/java/how-sources.html) · [Renamed from Kinesis Data Analytics (What's New, 30 Aug 2023)](https://aws.amazon.com/about-aws/whats-new/2023/08/amazon-managed-service-apache-flink/) · [Renaming announcement (blog)](https://aws.amazon.com/blogs/aws/announcing-amazon-managed-service-for-apache-flink-renamed-from-amazon-kinesis-data-analytics/)

![Managed Service for Apache Flink reading from Kinesis Data Streams and MSK; MSK cluster with brokers in 2-3 AZs, producers and consumers; MSK consumers: Flink, Glue Streaming ETL, Lambda, apps on EC2 / ECS / EKS](diagrams/an-09-flink-msk.drawio.svg)

- **Previously named: Kinesis Data Analytics for Apache Flink.** Renamed **30 Aug 2023**, "There are no other changes, including to service endpoints, APIs". `[Certain]`
- **Flink (Java, Scala or SQL) is a framework for processing data streams.** "you can use Java, Scala, or SQL" `[Certain]` (Python is also available, `[Likely]`)
- **Run any Apache Flink application on a managed cluster on AWS:** `[Likely]`
  - **provisioned compute resources, parallel computation, automatic scaling**
  - **application backups (implemented as checkpoints and snapshots)**
  - **use any Apache Flink programming feature to transform data**
- **Sources:** Kinesis Data Streams and Amazon MSK are the documented sources. `[Certain]`
- **Important: Flink does not read from Amazon Data Firehose.** `[Likely]` (the docs list only Kinesis Data Streams and MSK as sources)

> **Corrections to your notes (section 10)**
> - "Manged" → Managed, "Analystics" → Analytics, "prallel" → parallel, "impliment" → implemented.

## 11. Amazon MSK (Managed Streaming for Apache Kafka)

Source: [What is Amazon MSK](https://docs.aws.amazon.com/msk/latest/developerguide/what-is-msk.html) · [Metadata management (ZooKeeper / KRaft)](https://docs.aws.amazon.com/msk/latest/developerguide/metadata-management.html) · [Create an MSK Provisioned cluster](https://docs.aws.amazon.com/msk/latest/developerguide/create-cluster-console.html) · [Amazon MSK quota](https://docs.aws.amazon.com/msk/latest/developerguide/limits.html) · [Default configuration](https://docs.aws.amazon.com/msk/latest/developerguide/msk-default-configuration.html) · [Custom configurations](https://docs.aws.amazon.com/msk/latest/developerguide/msk-configuration-properties.html) · [MSK Serverless configuration](https://docs.aws.amazon.com/msk/latest/developerguide/serverless-config.html) · [Kinesis Data Streams quotas](https://docs.aws.amazon.com/streams/latest/dev/service-sizes-and-limits.html)

Diagram: [section 10](#10-amazon-managed-service-for-apache-flink) (MSK cluster and consumers) and [section 2c](#2c-kinesis-data-streams-vs-amazon-msk-vs-firehose-vs-managed-flink) (Kinesis vs MSK).

- **Alternative to Amazon Kinesis.** `[Likely]`
- **Fully managed Apache Kafka on AWS:**
  - **Allows you to create, update, delete clusters.** `[Likely]`
  - **MSK creates and manages Kafka broker nodes and ZooKeeper nodes for you.** `[Certain]` Docs: MSK supports **ZooKeeper or KRaft** metadata modes; **KRaft from Kafka 3.7.x**; "KRaft controllers are included at no additional cost". `[Certain]`
  - **Deploy the MSK cluster in your VPC, multi-AZ (up to 3 for HA).** Docs: **2 or 3** subnets / AZs (Express brokers need 3); minimum **1 broker per AZ**; max **30 brokers** per cluster (ZooKeeper) or **60** (KRaft). `[Certain]`
  - **Automatic recovery from common Apache Kafka failures.** `[Certain]`
  - **Data is stored on EBS volumes for as long as you want.** `[Certain]`: `retention.ms = -1` means infinite retention; max **16 TiB per Standard broker**; storage can't be decreased; **tiered storage** adds low-cost S3-backed storage; **Express brokers** have managed, unlimited storage.
- **MSK Serverless:** `[Likely]`
  - **Run Apache Kafka on MSK without managing the capacity.**
  - **MSK automatically provisions resources and scales compute and storage.**
  - Max message size **8 MiB**; 2,400 partitions (non-compacted) per cluster. `[Certain]`

### Apache Kafka at a high level (MSK architecture)

Filled in from the slide (your notes had only the heading). `[Likely]`

| Part | Examples |
|---|---|
| **Producers** (your code) **write to a topic** | IoT, RDS, Kinesis, etc. |
| **MSK cluster** | brokers (Broker 1, 2, 3) in different AZs, with **replication** between them |
| **Consumers** (your code) **poll from a topic** | EMR, S3, SageMaker, Kinesis, RDS, etc. |

### Amazon MSK consumers

Filled in from the slide. `[Likely]`

| Consumer | Note |
|---|---|
| **Managed Service for Apache Flink** (slide: Kinesis Data Analytics for Apache Flink) | stream processing |
| **AWS Glue Streaming ETL jobs** | powered by Apache Spark Streaming |
| **Lambda** | event source mapping |
| **Applications running on EC2, ECS, EKS** | your own Kafka consumers |

> **Corrections to your notes (section 11)**
> - "kafka brocker" → Kafka **broker**. "PLAINTEST" → **PLAINTEXT**. "Kinesis Data Stream Vs," → Kinesis Data Streams vs.
> - **Kinesis message size:** 1 MiB is now only the **default**; streams can be raised to **10 MiB** (Oct 2025).
> - **MSK message size:** the course "1 MB default, ex: 10 MB" works for provisioned (configurable `message.max.bytes`); **MSK Serverless max is 8 MiB**.
> - **ZooKeeper is optional now:** KRaft mode on Kafka 3.7+. "Multi-AZ up to 3" = **2 or 3 AZs**.

## 12. Big Data Ingestion Pipeline

Source: course slides (v49) · [Amazon Data Firehose buffering hints](https://docs.aws.amazon.com/firehose/latest/APIReference/API_BufferingHints.html) · details of each service in [sheet 12](12-integration-messaging.md), [sheet 14](14-serverless.md) and [sheet 09](09-s3.md)

![Big Data Ingestion Pipeline: IoT Core → Kinesis Data Streams → Data Firehose (+ Lambda transform) → ingestion bucket → SQS (optional) → Lambda → Athena → reporting bucket → QuickSight and Redshift](diagrams/an-11-big-data-ingestion-pipeline.drawio.svg)

**Requirements** (your notes):

1. We want the ingestion pipeline to be **fully serverless**.
2. We want to **collect data in real time**.
3. We want to **transform** the data.
4. We want to **query the transformed data using SQL**.
5. The **reports** created using the queries should be **in S3**.
6. We want to **load that data into a warehouse and create dashboards**.

**The pipeline** (slide): IoT devices → **Kinesis Data Streams** (real-time ingestion) → **Kinesis Data Firehose** (every 1 minute, with optional **Lambda** transformation) → **ingestion bucket (S3)** → **SQS** (optional) → **Lambda** → triggers **Athena**, which pulls data from the ingestion bucket → results in the **reporting bucket (S3)** → **QuickSight** dashboards and **Redshift** (serverless warehouse).

**Data ingestion pipeline discussion** (why each piece):

| Piece | Why |
|---|---|
| **IoT Core** | allows you to **harvest data from IoT devices** |
| **Kinesis (Data Streams)** | great for **real-time data collection** |
| **Firehose** | helps with **data delivery to S3 in near real time** (course: 1 minute; docs: buffer interval **0-900 s**, default 300 s `[Certain]`) |
| **Lambda** | can help **Firehose with data transformations** |
| **Amazon S3** | can **trigger notifications to SQS** |
| **Lambda** | can **subscribe to SQS** (we could also have connected S3 to Lambda directly) |
| **Athena** | **serverless SQL service; results are stored in S3** |
| **Reporting bucket** | contains **analyzed data** and can be used by reporting tools such as **QuickSight, Redshift**, etc. |

> **Corrections to your notes (section 12)**
> - "Ingetion" → Ingestion, "IOT" → IoT, "dashbords" → dashboards.
> - Kinesis Data Firehose → **Amazon Data Firehose**. "1 minute" is a buffer setting, not a limit (0-900 s).

## 13. SAA exam traps

1. **Athena = serverless SQL on S3, pay per TB scanned.** Cheaper and faster with **Parquet / ORC + compression + partitions + big files**. Glue converts to Parquet.
2. **Redshift = OLAP warehouse, not OLTP.** Transactions → RDS / Aurora.
3. **Spectrum needs Redshift.** "No cluster, serverless SQL on S3" → Athena, not Spectrum.
4. **Redshift restore = new cluster.** Automated snapshots 1-35 days (default 1), manual kept until deleted, **cross-Region copy** for DR. Multi-AZ = RA3 / RG, 2 AZs.
5. **Bulk load Redshift with COPY from S3** (or Firehose), not row-by-row inserts. Enhanced VPC Routing keeps COPY traffic in the VPC.
6. **OpenSearch = search any field / partial match.** DynamoDB → Streams → Lambda → OpenSearch. CloudWatch Logs → subscription filter → Lambda (real time) or Firehose (near real time).
7. **EMR: task nodes on Spot; primary and core on On-Demand (or Reserved).** Transient cluster = terminates after the steps.
8. **QuickSight users and groups live in QuickSight, not IAM.** Groups and column-level security = Enterprise edition. Publish a dashboard before you share it.
9. **Glue = serverless ETL + Data Catalog.** Job Bookmarks = no re-processing. DataBrew = visual cleaning. Crawlers fill the catalog for Athena, Spectrum, EMR.
10. **Lake Formation = data lake in days + row / column / cell-level permissions** in one place, built on Glue.
11. **Managed Flink reads Kinesis Data Streams and MSK, NOT Firehose.**
12. **Kafka → MSK.** MSK keeps data as long as you want (EBS), **add partitions only**. Kinesis: split / merge shards.
13. **Message size:** Kinesis 1 MiB default (10 MiB if raised); MSK provisioned configurable (course: 10 MB); MSK Serverless 8 MiB.
14. **Renamed services the exam may use either way:** Kinesis Data Firehose = Amazon Data Firehose; Kinesis Data Analytics for Apache Flink = Managed Service for Apache Flink; Elasticsearch Service = OpenSearch Service; QuickSight = AWS Quick Sight.

## Corrections to your notes (all in one place)

1. **Redshift Multi-AZ:** documented for **RA3 and RG** provisioned clusters: 2 AZs, one endpoint, RPO 0, 99.99% SLA (course: "some clusters").
2. **Redshift automated snapshots:** every ~8 h or **5 GB per node** of changes; **default retention 1 day** (1-35). Serverless: recovery points every 30 min, kept 24 h.
3. **Kinesis Data Streams record size:** 1 MiB default, **up to 10 MiB if you raise it** (Oct 2025).
4. **MSK:** **Serverless max message 8 MiB**; **KRaft** (no ZooKeeper) from Kafka 3.7; **2 or 3 AZs**; 16 TiB max per Standard broker.
5. **Kinesis Data Firehose → Amazon Data Firehose**; buffer interval 0-900 s ("1 minute" is an example).
6. **QuickSight → AWS Quick Sight** (Nov 2026); pricing per user or per 30-minute session; "pre-session" → **per-session**.
7. **EMR master node → primary node** (docs name).
8. **OpenSearch SQL:** SQL plugin on OpenSearch / Elasticsearch 6.5+ domains (exam: "via plugin").
9. **Lake Formation:** adds **cell-level** security; blueprints = JDBC snapshot / incremental + log files (CloudTrail, ELB, ALB).
10. **Glue:** "Paruet" → **Parquet**; Streaming ETL is built on Apache Spark **Structured Streaming**; job bookmarks don't apply to streaming jobs.
11. **Athena:** price correct ($5 / TB); federated query minimum 10 MB per query; "zlip" → zlib.
12. **Diagrams you named without content** are now filled in from the slides: QuickSight integrations, Lake Formation centralized permissions, Kafka/MSK architecture, MSK consumers, Parquet conversion.
13. **Spelling:** CloudTrial trials → CloudTrail trails, Quickesight / QuickeSight → QuickSight, dashbords → dashboards, PostgresSQL → PostgreSQL, Probisioned → Provisioned, shedule → schedule, insart / batter → insert / better, DynomoDB → DynamoDB, anather → another, supprot → support, APache → Apache, amanage → manage, optinal → optional, Pusrchasing → Purchasing, log-running → long-running, powerd → powered, intractive → interactive, underlysing → underlying, conver → convert, purpuses → purposes, Manged → Managed, Analystics → Analytics, prallel → parallel, impliment → implemented, brocker → broker, PLAINTEST → PLAINTEXT, Ingetion → Ingestion, improvment → improvement, retrivals → retrievals, yo → to.

## Interview questions

**Q1. Athena or Redshift for log analysis?**
For ad-hoc questions on logs already in S3 (VPC Flow Logs, ALB logs, CloudTrail), Athena: no servers, pay per TB scanned, data stays in S3. I would store them as partitioned Parquet (by date) so queries scan less. If the same heavy dashboards run all day over large joined datasets, load the data into Redshift (or use Spectrum from an existing cluster).

**Q2. How do you make Athena queries cheaper?**
Scan less: convert to Parquet or ORC with Glue, compress, partition by the columns you filter on (year/month/day), avoid many small files, and select only the columns you need.

**Q3. How do you back up Redshift and recover in another Region?**
Automated incremental snapshots (every ~8 h or 5 GB per node, retention 1-35 days) plus manual snapshots for long retention. Enable cross-Region snapshot copy; in a disaster, restore the copied snapshot into a new cluster in the DR Region. For AZ failure, Multi-AZ on RA3 gives a second AZ behind the same endpoint.

**Q4. A team wants to search DynamoDB data by any attribute. What do you build?**
DynamoDB Streams → Lambda → OpenSearch. The app searches in OpenSearch to get item keys and reads the full items from DynamoDB.

**Q5. Glue or EMR?**
Glue when I want serverless ETL with no cluster to run: Spark jobs, Data Catalog, bookmarks. EMR when I need control of the cluster or the wider Hadoop ecosystem (HBase, Presto, Flink), custom tuning, or cheap Spot task nodes for big batch jobs.

**Q6. Kinesis Data Streams or MSK?**
MSK if the team already uses Kafka (same API, tools, connectors) or needs bigger messages and very long retention. Kinesis Data Streams if I want an AWS-native, serverless stream with simple shards and tight Lambda / Firehose integration.

**Q7. Design a serverless pipeline from IoT devices to dashboards.**
IoT Core → Kinesis Data Streams → Data Firehose (Lambda transform) → S3 ingestion bucket → S3 event → SQS → Lambda → Athena query → results in a reporting bucket → QuickSight dashboards, and load into Redshift Serverless for the warehouse.

**Q8. What monitoring / analytics did you use in your projects?** (your own story)
Tie it back to what you ran: Prometheus, Grafana and federated Prometheus at Koko, the blackbox exporter on the M-Pesa / Africa's Talking payment APIs, and ELK as a trainee. Then say where AWS analytics would fit: logs to S3 + Athena for ad-hoc queries, OpenSearch for log search.

## From-memory drill

Cover the page. Answer out loud or type the answer, then open it.

**1. Four ways to make Athena faster and cheaper.**
<details><summary>Answer</summary>

Columnar formats (Parquet / ORC, convert with Glue); compression (gzip, snappy, zstd…); partitions in S3 (`year=1991/month=1/day=1/`, virtual columns); larger files (> 128 MB, course). Price: $5 per TB scanned.
</details>

**2. Athena vs Redshift vs Redshift Spectrum: one line each.**
<details><summary>Answer</summary>

Athena: serverless SQL on S3, pay per TB scanned. Redshift: OLAP data warehouse, loaded data, fastest complex joins. Spectrum: from an existing Redshift cluster, query S3 data in place on thousands of Spectrum nodes (same Region).
</details>

**3. Redshift snapshot facts.**
<details><summary>Answer</summary>

Incremental, stored in S3; automated every ~8 h or 5 GB per node or on a schedule, retention 1-35 days (default 1); manual kept until deleted; restore = new cluster; automatic cross-Region copy for DR. Multi-AZ: RA3 / RG, 2 AZs, one endpoint, RPO 0. Serverless recovery points every 30 min, kept 24 h.
</details>

**4. Three ways to load data into Redshift.**
<details><summary>Answer</summary>

Firehose → S3 → COPY; COPY from S3 with an IAM role (Enhanced VPC Routing keeps it in the VPC); EC2 app with JDBC, writing in batches. Large inserts are much better.
</details>

**5. OpenSearch: the three ingestion patterns.**
<details><summary>Answer</summary>

DynamoDB → DynamoDB Stream → Lambda → OpenSearch. CloudWatch Logs → subscription filter → Lambda (real time) or Firehose (near real time) → OpenSearch. Kinesis Data Streams → Firehose (+ Lambda transform) or → Lambda → OpenSearch.
</details>

**6. EMR node types and the right purchase option for each.**
<details><summary>Answer</summary>

Primary (master): manages the cluster, long running → On-Demand / Reserved. Core: runs tasks + stores HDFS data, long running → On-Demand / Reserved. Task (optional): runs tasks only → Spot. EMR uses Reserved Instances automatically if available.
</details>

**7. Four Glue features and what each does.**
<details><summary>Answer</summary>

Job Bookmarks: don't re-process old data. DataBrew: clean / normalize with 250+ pre-built transformations. Studio: GUI for ETL jobs. Streaming ETL: Spark Structured Streaming on Kinesis Data Streams, Kafka, MSK. Plus the Data Catalog (crawlers) used by Athena, Spectrum, EMR.
</details>

**8. Kinesis Data Streams vs MSK: five rows.**
<details><summary>Answer</summary>

Message size: 1 MiB default (raise to 10 MiB) vs 1 MB default, configurable (Serverless 8 MiB). Shards vs topics with partitions. Split / merge shards vs add partitions only. TLS vs PLAINTEXT or TLS in flight. KMS at rest for both.
</details>

**9. Draw the big data ingestion pipeline.**
<details><summary>Answer</summary>

IoT Core → Kinesis Data Streams → Data Firehose (Lambda transform, ~1 min) → S3 ingestion bucket → SQS (optional) → Lambda → Athena → S3 reporting bucket → QuickSight + Redshift.
</details>

**10. What does Managed Flink NOT read from? What are its sources?**
<details><summary>Answer</summary>

Not Amazon Data Firehose. Sources: Kinesis Data Streams and Amazon MSK. Renamed from Kinesis Data Analytics for Apache Flink on 30 Aug 2023.
</details>

## 30-second spoken answer

"For analytics on AWS I keep raw data in S3 as the data lake, catalog it with Glue crawlers, and convert it to partitioned Parquet with serverless Glue ETL. Ad-hoc SQL on S3 is Athena, paid per terabyte scanned. Heavy repeated BI goes into Redshift, the OLAP warehouse, and Spectrum lets Redshift query S3 without loading. Search and log analytics is OpenSearch. Big Spark or Hadoop jobs run on EMR with Spot task nodes. Lake Formation adds row and column permissions, and QuickSight builds the dashboards. Streams come in through Kinesis or MSK, Firehose loads them into S3, and Managed Flink processes them in real time."
