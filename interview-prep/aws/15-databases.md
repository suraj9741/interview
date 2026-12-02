# Databases in AWS cheat sheet: choosing the right database, comparison tables, RDS, Aurora, ElastiCache, DynamoDB, S3, DocumentDB, Neptune, Keyspaces, Timestream, QLDB (course section 18)

![Databases in AWS: the questions to ask, and the database types (RDBMS, NoSQL, object store, data warehouse, search, graph, ledger, time series) with their AWS services](diagrams/db-01-database-types.drawio.svg)

**What you learned (course section "Databases in AWS"):** how to choose the right database, the database types, and summaries of RDS, Aurora, ElastiCache, DynamoDB, S3, DocumentDB, Neptune (+ Neptune Streams), Keyspaces and Timestream. Redshift, Athena, EMR and OpenSearch are only named in this section (the course covers them in the next one, "Data & Analytics"), but they are in the comparison tables here because exam questions compare them with the databases.

> **How to use this page.** This page is built from **your own notes**. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation** and the course slides (v49); the "Source" line under each heading links the AWS pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box in that section, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Your notes skip the **ElastiCache summary** slide, so it is added in [section 7](#7-amazon-elasticache-summary-added-not-in-your-notes). Start with the two big tables: [comparison](#3-the-big-comparison-table) and [which database when](#4-which-database-when-exam-keywords). Then redraw the [replicas diagram](#3-the-big-comparison-table) from memory and do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 2 Dec 2026). `[Likely]` = in the course (slides v49), but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam, learn the course number too: the question bank may still use it.

> **The big news first.** Five things you should know before the exam:
> 1. **Redshift is OLAP, not OLTP.** Your notes say "Redshift (OTLP)". The slide says OLAP: analytics and data warehousing. OLTP (transactions) = RDS / Aurora.
> 2. **Amazon QLDB is shut down.** AWS lists it under "Services in Full Shutdown" with **31 July 2025**; AWS points customers to **Aurora PostgreSQL**. Exam questions written before 2025 may still answer "ledger, immutable, cryptographically verifiable → QLDB".
> 3. **Timestream for LiveAnalytics is closed to new customers since 20 June 2025.** Existing customers keep it; AWS recommends **Timestream for InfluxDB** for new work. "Time series → Timestream" is still the exam answer.
> 4. **S3 Select is no longer available to new customers** (existing customers can keep using it). Your notes list it under S3 performance.
> 5. **DynamoDB PITR is now configurable from 1 to 35 days** (course: 35 days), and **on-demand is now the default capacity mode** (see [sheet 14](14-serverless.md)).

## Contents

1. [Choosing the right database](#1-choosing-the-right-database)
2. [Database types](#2-database-types)
3. [The big comparison table](#3-the-big-comparison-table)
4. [Which database when (exam keywords)](#4-which-database-when-exam-keywords)
5. [Amazon RDS: summary](#5-amazon-rds-summary)
6. [Amazon Aurora: summary](#6-amazon-aurora-summary)
7. [Amazon ElastiCache: summary (added, not in your notes)](#7-amazon-elasticache-summary-added-not-in-your-notes)
8. [Amazon DynamoDB: summary](#8-amazon-dynamodb-summary)
9. [Amazon S3: summary](#9-amazon-s3-summary)
10. [Amazon DocumentDB (MongoDB)](#10-amazon-documentdb-mongodb)
11. [Amazon Neptune and Neptune Streams](#11-amazon-neptune-and-neptune-streams)
12. [Amazon Keyspaces (for Apache Cassandra)](#12-amazon-keyspaces-for-apache-cassandra)
13. [Amazon Timestream](#13-amazon-timestream)
14. [Amazon QLDB (ledger)](#14-amazon-qldb-ledger)
15. [Backups, PITR and scaling side by side](#15-backups-pitr-and-scaling-side-by-side)
16. [SAA exam traps](#16-saa-exam-traps)
17. [Corrections to your notes (all in one place)](#corrections-to-your-notes-all-in-one-place)
18. [Interview questions](#interview-questions)
19. [From-memory drill](#from-memory-drill)
20. [30-second spoken answer](#30-second-spoken-answer)

---

## 1. Choosing the right database

Source: course slides (v49), "Choosing the Right Database". Concepts, so `[Likely]`.

Diagram: the [top of this page](#databases-in-aws-cheat-sheet-choosing-the-right-database-comparison-tables-rds-aurora-elasticache-dynamodb-s3-documentdb-neptune-keyspaces-timestream-qldb-course-section-18) (top band).

- **We have a lot of managed databases on AWS to choose from.**
- **Questions to choose the right database based on your architecture:**

| Question | What it decides | Example answer |
|---|---|---|
| **Read-heavy, write-heavy, or balanced workload? Throughput needs? Will it change, does it need to scale or fluctuate during the day?** | replicas / cache / capacity mode | read-heavy → read replicas or a cache; spiky → DynamoDB on-demand or Aurora Serverless |
| **How much data to store and for how long? Will it grow? Average object size? How are they accessed?** | database vs object store | big objects → S3; DynamoDB item max 400 KB |
| **Data durability? Source of truth for the data?** | primary DB vs cache | a cache (ElastiCache) is never the source of truth |
| **Latency requirements? Concurrent users?** | in-memory vs disk | sub-ms → ElastiCache; µs reads on DynamoDB → DAX |
| **Data model? How will you query the data? Joins? Structured? Semi-structured?** | SQL vs NoSQL | joins → RDS / Aurora; JSON documents → DynamoDB / DocumentDB |
| **Strong schema? More flexibility? Reporting? Search? RDBMS / NoSQL?** | engine type | reporting → Redshift; search → OpenSearch |
| **License costs? Switch to a cloud-native DB such as Aurora?** | engine choice | Oracle / SQL Server licences → move to Aurora |

> **Corrections to your notes (section 1)**
> - Your second bullet is a garbled copy: "How much data to store and for fluctuate during the day?" is not on the slide. The real bullet is the next one ("How much data to store and for how long? …"), kept in the table.
> - Spelling: Quetions → Questions, beeds → needs, objet → object, Strucured → Structured.

## 2. Database types

Source: course slides (v49), "Database Types" · [Amazon Redshift columnar storage](https://docs.aws.amazon.com/redshift/latest/dg/c_columnar_storage_disk_mem_mgmnt.html) · [Services in Full Shutdown (QLDB)](https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.html) · [Timestream for LiveAnalytics availability change](https://docs.aws.amazon.com/timestream/latest/developerguide/AmazonTimestreamForLiveAnalytics-availability-change.html)

| Type | Services | Note |
|---|---|---|
| **RDBMS (= SQL / OLTP)** | **RDS, Aurora** | **great for joins** `[Likely]` |
| **NoSQL database: no joins, no SQL** | **DynamoDB (~JSON), ElastiCache (key / value pairs), Neptune (graphs), DocumentDB (for MongoDB), Keyspaces (for Apache Cassandra)** | `[Likely]` |
| **Object store** | **S3 (for big objects) / Glacier (for backups / archives)** | `[Likely]` |
| **Data warehouse (= SQL analytics / BI)** | **Redshift (OLAP), Athena, EMR** | Docs: row storage is "optimal for OLTP databases"; Redshift's columnar storage is for analytic queries `[Certain]` |
| **Search** | **OpenSearch (JSON): free text, unstructured searches** | `[Likely]` |
| **Graphs** | **Amazon Neptune: displays relationships between data** | `[Likely]` |
| **Ledger** | **Amazon Quantum Ledger Database (QLDB)** | **Shut down 31 Jul 2025** `[Certain]` |
| **Time series** | **Amazon Timestream** | **LiveAnalytics closed to new customers 20 Jun 2025** `[Certain]` |

**OLTP vs OLAP in one line:** OLTP = many small transactions that read/write whole rows (orders, payments) → row storage → RDS / Aurora. OLAP = few big queries that read a few columns over millions of rows (reports, BI) → columnar storage → Redshift. Docs example: a query on 5 of 100 columns reads "only … about five percent of the data" in columnar storage. `[Certain]`

> **Corrections to your notes (section 2)**
> - **"Redshift (OTLP)" → Redshift (OLAP).** This is the most important fix on the page.
> - "RDMS (SQL / OTLP)" → **RDBMS (SQL / OLTP)**. OLTP = online transaction processing.
> - "free test" → **free text** searches. ElasticCache → **ElastiCache**.
> - QLDB and Timestream status: see the boxes above and [section 14](#14-amazon-qldb-ledger).

## 3. The big comparison table

Source: every service section below (each row links back to its section). Numbers are `[Certain]` from the AWS pages in that section unless the cell says "course".

![How many copies and replicas: RDS primary + 15 read replicas + Multi-AZ standby, Aurora/DocumentDB/Neptune shared volume with 6 copies across 3 AZs, DynamoDB and Keyspaces automatic 3-AZ replication, ElastiCache 5 replicas per shard, and the others](diagrams/db-02-replicas-and-az-copies.drawio.svg)

### 3a. What it is, data model, query language

| Service | Type | Data model | Query | Managed / serverless | Latency | Max size |
|---|---|---|---|---|---|---|
| [RDS](#5-amazon-rds-summary) | relational, OLTP | tables, rows, strong schema | SQL (joins, transactions) | managed; you pick instance + EBS | ms | up to 64 TiB per instance for most engines (`[Likely]`, not on the pages read); storage auto scaling |
| [Aurora](#6-amazon-aurora-summary) | relational, OLTP, cloud-native | MySQL / PostgreSQL compatible | SQL | managed; **Aurora Serverless v2** | ms | **256 TiB** cluster volume (docs, May 2026; was 128) |
| [ElastiCache](#7-amazon-elasticache-summary-added-not-in-your-notes) | in-memory key/value cache | key / value (Valkey, Redis OSS, Memcached) | commands, **no SQL** | managed nodes or **Serverless** | **sub-millisecond** | RAM of the nodes |
| [DynamoDB](#8-amazon-dynamodb-summary) | NoSQL key/value + document | items (~JSON), partition + sort key | API / PartiQL, **no joins** | **serverless** | single-digit **ms** (µs with DAX) | unlimited table, **item 400 KB** |
| [S3](#9-amazon-s3-summary) | object store (key / value for objects) | objects in buckets | GET / PUT (query with Athena) | **serverless** | 10s-100s of ms | unlimited, **object 50 TB** |
| [DocumentDB](#10-amazon-documentdb-mongodb) | NoSQL document | JSON documents | MongoDB API (3.6, 4.0, 5.0, 8.0) | managed (Aurora-like); elastic clusters | ms | **128 TiB** (256 TiB on engine 8.0+), grows in 10 GB steps |
| [Neptune](#11-amazon-neptune-and-neptune-streams) | graph | nodes + edges (relationships) | Gremlin, openCypher, SPARQL | managed (Aurora-like); **Neptune Serverless** | ms | **128 TiB** |
| [Keyspaces](#12-amazon-keyspaces-for-apache-cassandra) | NoSQL wide-column | Cassandra tables | **CQL** | **serverless** | single-digit ms | unlimited |
| [Timestream](#13-amazon-timestream) | time series | time-stamped measures | SQL + time series functions | **serverless** | fast (memory store) | trillions of events per day |
| [QLDB](#14-amazon-qldb-ledger) | ledger | immutable journal | PartiQL | serverless | – | **shut down 31 Jul 2025** |
| Redshift | data warehouse, **OLAP** | columnar tables | SQL (PostgreSQL based) | provisioned cluster or **Redshift Serverless** | seconds (big queries) | petabytes |
| Athena | serverless query engine | files in S3 (CSV, JSON, ORC, Avro, Parquet) | SQL (built on Presto) | **serverless**, $5 per TB scanned (course) | seconds | whatever is in S3 |
| EMR | big data cluster | Hadoop / Spark / HBase / Presto / Flink | Spark, Hive, Presto… | managed EC2 cluster (also EMR Serverless) | minutes (batch) | 100s of EC2 instances |
| OpenSearch | search + log analytics | JSON documents, indexed on every field | search DSL (SQL via plugin) | managed cluster or **OpenSearch Serverless** | ms | cluster size |

### 3b. Copies, replicas, Multi-AZ, Multi-Region

| Service | Copies of the data | Max read replicas | Multi-AZ / failover | Multi-Region |
|---|---|---|---|---|
| **RDS** | one EBS volume per instance | **15 per source** (MySQL, MariaDB, PostgreSQL, Oracle, SQL Server EE). Oracle: AWS recommends max 5; SQL Server: lag possible above 5 | Multi-AZ instance: **1 sync standby, not readable**. Multi-AZ DB cluster: **1 writer + 2 readable standbys in 3 AZs** | cross-Region read replicas |
| **Aurora** | **6 copies across 3 AZs** (one shared cluster volume; writes need 4/6, reads 3/6) | **15 Aurora replicas** (auto scaling) | automatic failover to a replica (< 30 s, [sheet 07](07-rds-aurora-elasticache.md)) | **Aurora Global Database: up to 10 secondary Regions, up to 16 read replicas each, lag < 1 s, RTO < 1 min** |
| **DocumentDB** | **6 copies across 3 AZs** (same design as Aurora) | **15 replicas** (cluster = 0-16 instances); replica lag usually < 100 ms | automatic failover to a replica | global clusters |
| **Neptune** | **6 copies across 3 AZs** (quorum writes) | **15 read replicas** | automatic failover to a replica | Neptune Global Database; Streams can replicate across Regions |
| **DynamoDB** | replicated across **3 AZs** in the Region, automatic | none to manage (DAX cache: 1 primary + up to 10 replicas) | built in | **Global Tables: active-ACTIVE** |
| **Keyspaces** | **3 copies across multiple AZs**, automatic | none to manage | built in | multi-Region replication |
| **ElastiCache** (Valkey / Redis OSS) | in RAM on each node | **5 replicas per shard**; cluster mode enabled **up to 500 shards** | Multi-AZ with automatic failover | Global Datastore |
| **ElastiCache** (Memcached) | in RAM, sharded | **no replication** | no HA (lose a node, lose its data) | – |
| **S3** | ≥ 3 AZs (One Zone classes: 1 AZ), 11 nines durability | – | built in | CRR / SRR |
| **Redshift** | cluster + snapshots in S3 | – | Multi-AZ (RA3 / RG): **2 AZs, one endpoint, RPO 0, 99.99%** | cross-Region snapshot copy |
| **OpenSearch** | primary + replica shards | – | **Multi-AZ with Standby: 3 AZs, one zone standby, 99.99%**; 3 dedicated master nodes | cross-cluster replication |
| **Timestream** | memory store + magnetic store | – | built in (serverless) | – |

### 3c. Scaling, backups, security, pricing model

| Service | Scaling | Backup / PITR | Auth / security | You pay for |
|---|---|---|---|---|
| RDS | vertical (instance size), storage auto scaling, read replicas | automated **0-35 days** + PITR; manual snapshots kept until deleted | IAM auth, SGs, KMS, SSL, Secrets Manager | instance hours + storage |
| Aurora | 15 replicas + auto scaling, Serverless v2 (ACUs), storage auto | **1-35 days** + PITR, Backtrack (MySQL), **cloning** | same as RDS | instances (or ACUs) + storage + I/O |
| ElastiCache | add shards / replicas, Serverless | Valkey / Redis OSS snapshots (Memcached: serverless only) | IAM, SGs, KMS, Redis AUTH | nodes (or serverless usage) |
| DynamoDB | on-demand (default) or provisioned + auto scaling | **PITR 1-35 days** (restore = new table), on-demand backups | **IAM only** | requests (on-demand) or RCU/WCU + storage |
| S3 | infinite | versioning, replication, AWS Backup | IAM, bucket policies, ACL, Object Lock | storage + requests + transfer |
| DocumentDB | 15 replicas, elastic clusters | **up to 35 days** + PITR (to any second, up to last 5 min) | IAM, SGs, KMS | instances + storage + I/O |
| Neptune | 15 replicas, Serverless (1-128 NCUs, 1 NCU = 2 GiB) | PITR, continuous backup to S3 | IAM, SGs, KMS | instances (or NCUs) + storage + I/O |
| Keyspaces | on-demand or provisioned + auto scaling | **PITR 35 days (fixed)** | IAM, KMS | requests or capacity + storage |
| Timestream | automatic | – (data tiering, retention policies) | IAM, KMS | writes + queries + storage |
| Redshift | add nodes, Serverless (RPUs) | automated every 8 h or 5 GB, **1-35 days**; manual kept until deleted | IAM, VPC, KMS | nodes (or RPU-hours) |
| Athena | automatic | – (data in S3) | IAM, Lake Formation | **$5 per TB scanned** (course) |

## 4. Which database when (exam keywords)

Source: course slides (v49), every summary slide's "Use case" line; status facts from [Services in Full Shutdown](https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.html) and [Timestream availability change](https://docs.aws.amazon.com/timestream/latest/developerguide/AmazonTimestreamForLiveAnalytics-availability-change.html).

![Which database: exam keywords on the left, the AWS service on the right, plus the traps](diagrams/db-03-which-database.drawio.svg)

| If the question says… | Pick | Why not the others |
|---|---|---|
| **joins, SQL queries, transactions, relational, OLTP**, "lift and shift MySQL / PostgreSQL / Oracle / SQL Server / Db2" | **RDS** | DynamoDB has no joins; Redshift is OLAP |
| same as RDS but **less maintenance, more performance, HA across 3 AZs, more read replicas, auto-growing storage** | **Aurora** | RDS storage is one EBS volume per instance |
| **unpredictable / intermittent / spiky relational workload, no capacity planning** | **Aurora Serverless v2** | provisioned Aurora pays for idle capacity |
| **global relational app, reads in many Regions, < 1 s lag, DR RTO < 1 min** | **Aurora Global Database** | cross-Region RDS replicas are slower to promote |
| **fast test copy of production** | **Aurora cloning** | restoring a snapshot is slower |
| **must access the OS / customize the instance (Oracle, SQL Server)** | **RDS Custom** | plain RDS has no OS access |
| **Oracle licences too expensive** | migrate to **Aurora PostgreSQL** (cloud-native) | |
| **in-memory, sub-millisecond, cache DB query results, session store, leaderboard** (sorted sets) | **ElastiCache** (Valkey / Redis OSS) | needs app code changes; not the source of truth |
| **simple cache, multi-threaded, no persistence / HA needed** | **ElastiCache Memcached** | Redis OSS / Valkey if you need replicas, backups, sorted sets |
| **serverless NoSQL, key-value, single-digit ms at any scale, schema evolves fast, small documents (100s of KB)** | **DynamoDB** | RDS needs servers and schema |
| **DynamoDB read-heavy, need microseconds, no code change** | **DAX** | ElastiCache needs code changes |
| **distributed serverless cache / session data with expiry** | **DynamoDB + TTL** (or ElastiCache) | |
| **multi-Region active-active NoSQL** | **DynamoDB Global Tables** | Aurora Global has one writer Region |
| **react to every item change (Lambda, Kinesis)** | **DynamoDB Streams** | |
| **big files, static content, website, data lake, item > 400 KB** | **S3** | DynamoDB item limit 400 KB |
| **backups / archive, rarely read** | **S3 Glacier** classes | |
| **MongoDB, JSON documents, migrate a MongoDB app** | **DocumentDB** | DynamoDB is not MongoDB compatible |
| **graph, social network, friends of friends, knowledge graph (Wikipedia), fraud detection, recommendation engine** | **Neptune** | relational joins get slow on deep relationships |
| **every graph change in order, sync graph to OpenSearch / S3 / ElastiCache** | **Neptune Streams** | |
| **Apache Cassandra, CQL, IoT device info, time-series data at scale** | **Keyspaces** | DynamoDB uses its own API, not CQL |
| **time series, IoT telemetry, operational metrics, real-time analytics, trillions of events/day** | **Timestream** (new customers: Timestream for InfluxDB) | RDS is 1000s of times slower and 10x pricier for this (course) |
| **immutable, cryptographically verifiable ledger, financial history, central authority** | old answer **QLDB**; today **Aurora PostgreSQL** with audit tables | QLDB shut down 31 Jul 2025 |
| **data warehouse, OLAP, BI dashboards, complex analytic SQL over PBs, aggregations / joins** | **Redshift** | Athena is slower for heavy repeated joins |
| **serverless SQL on files in S3, ad-hoc, analyze VPC Flow Logs / ELB logs / CloudTrail** | **Athena** | Redshift needs data loaded (or Spectrum + cluster) |
| **Hadoop, Spark, big data processing, hundreds of EC2 instances, Spot task nodes** | **EMR** | |
| **full-text search, search any field, partial match, log analytics with dashboards** | **OpenSearch** | DynamoDB queries only by key / index |
| **search DynamoDB data** | DynamoDB → **Streams → Lambda → OpenSearch** | |
| **BI dashboards** | **QuickSight** (on Athena / Redshift / RDS) | |

## 5. Amazon RDS: summary

Source: [RDS quotas and constraints](https://docs.aws.amazon.com/ea_us/AmazonRDS/latest/UserGuide/CHAP_Limits.md) · [MySQL read replicas](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_MySQL.Replication.ReadReplicas.html) · [SQL Server read replicas](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/SQLServer.ReadReplicas.html) · full detail in [sheet 07](07-rds-aurora-elasticache.md)

- **Managed PostgreSQL / MySQL / Oracle / SQL Server / Db2 / MariaDB / Custom.** `[Likely]` (engines also listed in sheet 07)
- **Provisioned RDS instance size and EBS volume type & size.** `[Likely]`
- **Auto-scaling capability for storage.** `[Likely]`
- **Support for read replicas and Multi-AZ.** `[Certain]` **Up to 15 read replicas per source DB instance** ("Read replicas per primary" = 15 per Region). Oracle: up to 15 but AWS recommends 5; SQL Server: Enterprise Edition only, lag possible above 5, no replicas of replicas. MySQL supports **cascading** read replicas.
- **Security through IAM, Security Groups, KMS, SSL in transit.** `[Likely]`
- **Automated backup with point-in-time restore feature (up to 35 days).** `[Likely]` (sheet 07)
- **Manual DB snapshot for longer-term recovery.** `[Certain]` Quota: 100 manual snapshots per Region (adjustable); AWS Backup snapshots don't count.
- **Managed and scheduled maintenance (with downtime).** `[Likely]`
- **Support for IAM authentication, integration with Secrets Manager.** `[Likely]`
- **RDS Custom for access to and customize the underlying instance (Oracle & SQL Server).** `[Likely]`
- **Use case: store relational datasets (RDBMS / OLTP), perform SQL queries, transactions.** `[Likely]`

> **Corrections to your notes (section 5)**
> - "Automated Backup with point in time feature" → point-in-time **restore** (restores to a **new** DB instance).
> - "RDS Custome for access to add customize" → RDS **Custom** for access **to and** customize.
> - Spelling: Mananged → Managed, MYSQL → MySQL, Oracal → Oracle, capbility → capability, Snapsot → Snapshot, Sheduled → Scheduled.

## 6. Amazon Aurora: summary

Source: [Aurora document history (256 TiB, Serverless v2 ACUs)](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/WhatsNew.html) · full detail in [sheet 07](07-rds-aurora-elasticache.md)

- **Compatible API for PostgreSQL / MySQL, separation of storage and compute.** `[Likely]`
- **Storage: data is stored in 6 replicas, across 3 AZs: highly available, self-healing, auto-scaling.** `[Likely]` (sheet 07; the same design is confirmed in the DocumentDB and Neptune docs). **Max cluster volume 256 TiB** (docs entry 18 May 2026: "increased from 128 TiB to 256 TiB"). `[Certain]`
- **Compute: cluster of DB instances across multiple AZs, auto-scaling of read replicas.** `[Likely]` Up to 15 Aurora replicas.
- **Cluster: custom endpoints for writer and reader DB instances.** `[Likely]` (writer endpoint, reader endpoint, custom endpoints: sheet 07)
- **Same security / monitoring / maintenance features as RDS.** `[Likely]`
- **Know the backup & restore options for Aurora.** Automated backups 1-35 days + PITR, manual snapshots, **Backtrack** (Aurora MySQL, rewind in place), restore from S3 (Percona XtraBackup), cloning. See [section 15](#15-backups-pitr-and-scaling-side-by-side).
- **Aurora Serverless: for unpredictable / intermittent workloads, no capacity planning.** `[Certain]` Docs (2024-2026): Serverless v2 can **scale down to 0 ACUs** and up to 256 ACUs (384 for Aurora PostgreSQL, Oct 2026).
- **Aurora Global: up to 16 DB read instances in each Region, < 1 second storage replication.** `[Likely]` Plus: up to **10 secondary Regions** (sheet 07).
- **Aurora Machine Learning: perform ML using SageMaker & Comprehend on Aurora.** `[Likely]`
- **Aurora Database Cloning: new cluster from an existing one, faster than restoring a snapshot.** `[Likely]` (copy-on-write)
- **Use case: same as RDS, but with less maintenance / more flexibility / more performance / more features.** `[Likely]`

> **Corrections to your notes (section 6)**
> - "Compatibility API" → **compatible** API. "Custome endpoint" → **custom** endpoints. Seperation → separation, feature → features.
> - Add the docs numbers: **256 TiB** storage, **10** secondary Regions for Global Database, Serverless v2 scales to **0 ACUs**.

## 7. Amazon ElastiCache: summary (added, not in your notes)

Source: [Valkey and Redis OSS replication](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/Replication.Redis.Groups.html) · [Cluster mode disabled vs enabled](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/Replication.Redis-RedisCluster.html) · [ElastiCache components](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/WhatIs.Components.html) · full detail in [sheet 07](07-rds-aurora-elasticache.md)

- **Managed Redis / Memcached (similar offering as RDS, but for caches).** `[Likely]` Docs now: **Valkey, Redis OSS and Memcached**. `[Certain]`
- **In-memory data store, sub-millisecond latency.** `[Likely]`
- **Select an ElastiCache instance type (e.g. cache.m6g.large).** `[Likely]` (or ElastiCache Serverless)
- **Support for clustering (Redis) and Multi-AZ, read replicas (sharding).** `[Certain]`
  - Cluster mode disabled: **one shard, up to 5 read replicas**.
  - Cluster mode enabled: **up to 500 shards, 0-5 replicas per shard** (default 90 nodes per cluster, up to 500 on Valkey 7.2+ / Redis OSS 5.0.6+).
  - **Replication is only for Valkey and Redis OSS, not Memcached.** Memcached: 1-60 nodes per cluster.
- **Security through IAM, Security Groups, KMS, Redis AUTH.** `[Likely]`
- **Backup / snapshot / point-in-time restore feature.** `[Certain]` for Valkey / Redis OSS (.rdb snapshots, one per shard in cluster mode); Memcached backups only for **serverless** caches.
- **Managed and scheduled maintenance.** `[Likely]`
- **Requires some application code changes to be leveraged.** `[Likely]`
- **Use case: key/value store, frequent reads, less writes, cache results for DB queries, store session data for websites, cannot use SQL.** `[Likely]`

## 8. Amazon DynamoDB: summary

Source: [DynamoDB point-in-time recovery](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/PointInTimeRecovery_Howitworks.html) · [Backup and restore for DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Backup-and-Restore.html) · full detail in [sheet 14](14-serverless.md)

- **AWS proprietary technology, managed serverless NoSQL database, millisecond latency.** `[Likely]`
- **Capacity modes: provisioned capacity with optional auto-scaling, or on-demand capacity.** `[Likely]` Docs: on-demand is now the **default and recommended** mode (sheet 14).
- **Can replace ElastiCache as a key/value store (storing session data for example, using the TTL feature).** `[Likely]`
- **Highly available, Multi-AZ by default, reads and writes are decoupled, transaction capability.** `[Likely]`
- **DAX cluster for read cache, microsecond read latency.** `[Likely]`
- **Security, authentication and authorization is done through IAM.** `[Likely]`
- **Event processing: DynamoDB Streams to integrate with AWS Lambda, or Kinesis Data Streams.** `[Likely]`
- **Global Table feature: active-active setup.** `[Likely]`
- **Automated backups up to 35 days with PITR (restore to a new table), or on-demand backups.** `[Certain]` Docs: the PITR recovery period is **configurable, "any number between 1 and 35 days"**, and PITR "always restores to a new table". A deleted PITR table keeps a system backup for 35 days.
- **Export to S3 without using RCU within the PITR window, import from S3 without using WCU.** `[Likely]` (sheet 14)
- **Great to rapidly evolve schemas.** `[Likely]`
- **Use case: serverless application development (small documents, 100s of KB), distributed serverless cache.** `[Likely]` Item max **400 KB** (sheet 14).

> **Corrections to your notes (section 8)**
> - **"import from S3 with using WCU" → import from S3 *without* using WCU.** Import doesn't consume table write capacity.
> - "storing data for example" → storing **session** data for example.
> - Add "**restore to a new table**" to the PITR line, and PITR is now **1-35 days** (configurable).
> - Spelling: DynomoDB → DynamoDB, thechnology → technology, Capcity → Capacity, Provisionde → Provisioned, ElasticCache → ElastiCache, Proccessing → Processing, Kinessis → Kinesis.

## 9. Amazon S3: summary

Source: [S3 Select (no longer available to new customers)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/selecting-content-from-objects.html) · [S3 quick facts](https://docs.aws.amazon.com/AmazonS3/latest/userguide/qfacts.html) · full detail in [sheet 09](09-s3.md)

- **S3 is a… key / value store for objects.** `[Likely]`
- **Great for bigger objects, not so great for many small objects.** `[Likely]`
- **Serverless, scales infinitely, max object size is 50 TB, versioning capability.** `[Certain]` 50 TB since 2 Dec 2025 (was 5 TB; sheet 09).
- **Tiers: S3 Standard, S3 Infrequent Access, S3 Intelligent-Tiering, S3 Glacier + lifecycle policy.** `[Likely]`
- **Features: versioning, encryption, replication, MFA-Delete, access logs…** `[Likely]`
- **Security: IAM, bucket policies, ACL, Access Points, Object Lambda, CORS, Object / Vault Lock.** `[Likely]`
- **Encryption: SSE-S3, SSE-KMS, SSE-C, client-side, TLS in transit, default encryption.** `[Likely]` (plus DSSE-KMS, sheet 09)
- **Batch operations on objects using S3 Batch, listing files using S3 Inventory.** `[Likely]`
- **Performance: multi-part upload, S3 Transfer Acceleration, S3 Select.** `[Certain]` for the S3 Select status: "**no longer available to new customers**"; existing customers can keep using it. For new work, query S3 with **Athena**.
- **Automation: S3 Event Notifications (SNS, SQS, Lambda, EventBridge).** `[Likely]`
- **Use cases: static files, key value store for big files, website hosting.** `[Likely]`

> **Corrections to your notes (section 9)**
> - "max object size is 50TB" is **correct** (raised from 5 TB on 2 Dec 2025). Old questions say 5 TB.
> - **S3 Select:** closed to new customers; use Athena.
> - Spelling: Tires → **Tiers**, Standerd → Standard, "S3 Intelligent" → **S3 Intelligent-Tiering**, Loack → Lock, enryption → encryption.

## 10. Amazon DocumentDB (MongoDB)

Source: [DocumentDB: how it works](https://docs.aws.amazon.com/documentdb/latest/devguide/how-it-works.html) · [What is DocumentDB](https://docs.aws.amazon.com/documentdb/latest/devguide/what-is.html) · [High availability and replication](https://docs.aws.amazon.com/documentdb/latest/devguide/replication.html)

- **Aurora is an "AWS implementation" of PostgreSQL / MySQL…** `[Likely]`
- **DocumentDB is the same for MongoDB (which is a NoSQL database).** `[Likely]` Docs: compatible with **MongoDB 3.6, 4.0, 5.0 and 8.0**. `[Certain]`
- **MongoDB is used to store, query, and index JSON data.** `[Likely]`
- **Similar "deployment concepts" as Aurora.** `[Certain]` Cluster = **0-16 instances: 1 primary + up to 15 replicas**, sharing one cluster volume.
- **Fully managed, highly available with replication across 3 AZs.** `[Certain]` Docs: "replicates **six copies** of your data across **three** Availability Zones". Replica lag usually < 100 ms.
- **DocumentDB storage automatically grows in increments of 10 GB.** `[Certain]` Max **128 TiB** (**256 TiB** on engine 8.0+).
- **Automatically scales to workloads with millions of requests per second.** `[Likely]` (docs: **elastic clusters** for millions of reads/writes per second and petabytes) `[Certain]`
- **Backups (added):** automated backup retention up to **35 days**, PITR to any second in that period (up to the last 5 minutes). `[Certain]`

> **Corrections to your notes (section 10)**
> - Spelling: DucumentDB → DocumentDB, "AWS-implimentation" → implementation, ia → is, quer → query, DocumentSB → DocumentDB, incrementes → increments.
> - "Replication across 3 AZ" is right; the exact number is **6 copies in 3 AZs** (same as Aurora).

## 11. Amazon Neptune and Neptune Streams

Source: [Neptune DB clusters and instances](https://docs.aws.amazon.com/neptune/latest/userguide/feature-overview-db-clusters.html) · [Neptune storage](https://docs.aws.amazon.com/neptune/latest/userguide/feature-overview-storage.html) · [What is Neptune](https://docs.aws.amazon.com/neptune/latest/userguide/intro.html) · [Neptune Serverless capacity](https://docs.aws.amazon.com/neptune/latest/userguide/neptune-serverless-capacity-scaling.html)

![Neptune: a social-network graph (users, posts, comments, likes), Neptune facts, and Neptune Streams feeding a reader app that syncs to S3, OpenSearch and ElastiCache](diagrams/db-04-neptune-graph-streams.drawio.svg)

- **Fully managed graph database.** `[Certain]`
- **A popular graph dataset would be a social network:** `[Likely]`
  - **Users have friends**
  - **Posts have comments**
  - **Comments have likes from users**
  - **Users share and like posts…**
- **Highly available across 3 AZs, with up to 15 read replicas.** `[Certain]` Docs: "**up to 15** read-replica DB instances"; quorum writes make "**six copies** of your data across **three** Availability Zones".
- **Build and run applications working with highly connected datasets: optimized for these complex and hard queries.** `[Likely]`
- **Can store up to billions of relations and query the graph with milliseconds latency.** `[Likely]` Storage max **128 TiB**. `[Certain]`
- **Highly available with replication across multiple AZs.** `[Certain]`
- **Great for knowledge graphs (Wikipedia), fraud detection, recommendation engines, social networking.** `[Likely]`
- **Added from the docs:** query languages **Gremlin, openCypher, SPARQL**; **Neptune Serverless** 1-128 NCUs (1 NCU = 2 GiB RAM); point-in-time recovery and continuous backup to S3. `[Certain]`

### Neptune Streams

- **Real-time ordered sequence of every change to your graph data.** `[Likely]`
- **Changes are available immediately after writing.** `[Likely]`
- **No duplicates, strict order.** `[Likely]`
- **Streams data is accessible in an HTTP REST API.** `[Likely]`
- **Use cases:** `[Likely]`
  - **Send notifications when certain changes are made**
  - **Maintain your graph data synchronized in another data store** (e.g. S3, OpenSearch, ElastiCache)
  - **Replicate data across Regions in Neptune**

> **Corrections to your notes (section 11)**
> - "nillions" → **billions** of relations. "graph databaset" → graph **dataset**. "highly connected database" → highly connected **datasets**.
> - Spelling: refions → Regions, syncronized → synchronized, multipal → multiple.

## 12. Amazon Keyspaces (for Apache Cassandra)

Source: [Keyspaces resilience](https://docs.aws.amazon.com/keyspaces/latest/devguide/disaster-recovery-resiliency.html) · [How PITR works in Keyspaces](https://docs.aws.amazon.com/keyspaces/latest/devguide/PointInTimeRecovery_HowItWorks.html)

- **Apache Cassandra is an open-source NoSQL distributed database.** `[Likely]`
- **A managed Apache Cassandra-compatible database service.** `[Likely]`
- **Serverless, scalable, highly available, fully managed by AWS.** `[Likely]`
- **Automatically scale tables up/down based on the application's traffic.** `[Likely]`
- **Tables are replicated 3 times across multiple AZs.** `[Certain]` Docs: "replicates data automatically **three times** in multiple AWS Availability Zones within the same AWS Region". **Multi-Region replication** is also available.
- **Using the Cassandra Query Language (CQL).** `[Likely]`
- **Single-digit millisecond latency at any scale, 1000s of requests per second.** `[Likely]`
- **Capacity: on-demand mode or provisioned mode with auto-scaling.** `[Likely]`
- **Encryption, backup, Point-In-Time Recovery (PITR) up to 35 days.** `[Certain]` Docs: "The maximum backup window of 35 days **can't be modified**" (unlike DynamoDB's 1-35). A restore can take up to 20 minutes to start.
- **Use cases: store IoT devices info, time-series data, …** `[Likely]`

> **Corrections to your notes (section 12)**
> - Spelling: apache cassandra → Apache Cassandra, manged → managed, multipal → multiple, Enryption → Encryption.

## 13. Amazon Timestream

Source: [Timestream for LiveAnalytics availability change](https://docs.aws.amazon.com/timestream/latest/developerguide/AmazonTimestreamForLiveAnalytics-availability-change.html) · [Timestream availability update / migration](https://docs.aws.amazon.com/timestream/latest/developerguide/timestream-availability-update.html) · [Timestream features](https://aws.amazon.com/timestream/features/)

![Timestream architecture: AWS IoT, Lambda, Kinesis Data Streams, Prometheus, MSK and Managed Flink write into Timestream (memory store for recent data, magnetic store for history); QuickSight, SageMaker, Grafana and any JDBC client read from it](diagrams/db-05-timestream-architecture.drawio.svg)

- **Fully managed, fast, scalable, serverless time series database.** `[Likely]`
- **Automatically scales up/down to adjust capacity.** `[Likely]`
- **Store and analyze trillions of events per day.** `[Likely]`
- **1000s of times faster & 1/10th the cost of relational databases.** `[Likely]` (course claim)
- **Scheduled queries, multi-measure records, SQL compatibility.** `[Likely]`
- **Data storage tiering: recent data kept in memory and historical data kept in a cost-optimized storage.** `[Certain]` Memory store = "optimized for fast point-in-time queries"; magnetic store = "optimized for fast analytic queries"; retention policies move data between them.
- **Built-in time series analytics functions (helps you identify patterns in your data in near real-time).** `[Likely]`
- **Encryption in transit and at rest.** `[Likely]`
- **Use cases: IoT apps, operational applications, real-time analytics, …** `[Likely]`
- **Status (docs):** AWS closed new customer access to **Timestream for LiveAnalytics effective 20 Jun 2025**; existing payer accounts can keep adding users. AWS recommends **Timestream for InfluxDB** (managed InfluxDB; Multi-AZ, backups 1-365 days). `[Certain]`

### Timestream architecture (your heading was empty)

From the course slide, drawn above: **writers** = AWS IoT, Lambda, Kinesis Data Streams (via Managed Service for Apache Flink), Prometheus, Amazon MSK; **readers** = QuickSight, SageMaker, Grafana, any JDBC connection. `[Likely]`

> **Corrections to your notes (section 13)**
> - Spelling: milti-measure → multi-measure, Enryption → Encryption. The "Architecture" heading is filled from the slide.
> - "Kinesis Data Analytics for Apache Flink" on the slide is now **Amazon Managed Service for Apache Flink** (see sheet 12).

## 14. Amazon QLDB (ledger)

Source: [Services in Full Shutdown](https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.html) · [AWS blog (Japan): migration from Amazon QLDB](https://aws.amazon.com/jp/blogs/news/migration-from-amazon-qldb/)

Your notes and the v49 slides only name QLDB in the "Database Types" list. What it was and what happened:

- **Amazon Quantum Ledger Database:** a serverless **ledger** database with an immutable, append-only journal whose history can be **cryptographically verified**; used for financial transactions and audit trails with a central trusted authority. `[Likely]` (from older course versions)
- **Shut down: AWS lists QLDB in "Services in Full Shutdown" with the date 31 July 2025.** `[Certain]`
- **Migration target: Amazon Aurora PostgreSQL** (AWS published Aurora PostgreSQL migration guides; a partner option is ScalarDL). `[Certain]`
- **Exam:** if an old question says "immutable ledger, cryptographically verifiable, central authority", the expected answer is still **QLDB**. If it says "decentralized / blockchain", it was Amazon Managed Blockchain.

## 15. Backups, PITR and scaling side by side

Source: the sources of sections 5-13.

![Backups, point-in-time recovery and scaling for RDS, Aurora, DynamoDB, ElastiCache, DocumentDB, Neptune, Keyspaces, Redshift, OpenSearch and S3](diagrams/db-06-backup-and-scaling.drawio.svg)

| Service | Automated backup / PITR | Manual / on-demand | Restore goes to |
|---|---|---|---|
| RDS | 0-35 days (0 = off), PITR | manual snapshots, kept until you delete them | **new** DB instance |
| Aurora | 1-35 days, PITR; **Backtrack** (MySQL) rewinds in place | snapshots; **cloning** | new cluster (Backtrack: same cluster) |
| DynamoDB | PITR **1-35 days, configurable** | on-demand backups, kept until deleted; AWS Backup | **new table** |
| ElastiCache | Valkey / Redis OSS automatic backups | manual snapshots (.rdb) | new cluster |
| DocumentDB | up to 35 days, PITR (to the second, up to last 5 min) | manual cluster snapshots | new cluster |
| Neptune | PITR, continuous backup to S3 | manual cluster snapshots | new cluster |
| Keyspaces | PITR **35 days, fixed** | AWS Backup | new table |
| Redshift | every 8 h or 5 GB or on a schedule, 1-35 days (course) | manual, kept until deleted; copy to another Region | new cluster |

Exam rule: automated backups stop at **35 days** almost everywhere. "Keep for 7 years" → manual snapshots or **AWS Backup**.

## 16. SAA exam traps

1. **Redshift = OLAP**, not OLTP. "Transactions" → RDS / Aurora.
2. **15 read replicas:** RDS, Aurora, DocumentDB, Neptune. **5 per shard:** ElastiCache Valkey / Redis OSS. **Memcached:** none.
3. **6 copies across 3 AZs:** Aurora, DocumentDB, Neptune (one shared volume, replicas don't add copies). **3 copies:** Keyspaces. DynamoDB: 3 AZs, automatic.
4. **Read replica = async and readable; Multi-AZ standby = sync and (for single-standby RDS) not readable.**
5. **Aurora Global Database:** 10 secondary Regions, 16 replicas each, < 1 s lag, RTO < 1 min. **DynamoDB Global Tables:** active-active.
6. **DynamoDB:** no joins, item max 400 KB, IAM only, PITR 1-35 days → new table, export to S3 doesn't use RCU, import doesn't use WCU.
7. **ElastiCache needs app code changes; DAX doesn't** (same DynamoDB API).
8. **Search any field** → OpenSearch (often fed by DynamoDB Streams + Lambda).
9. **MongoDB → DocumentDB. Cassandra / CQL → Keyspaces. Graph → Neptune. Time series → Timestream.**
10. **Serverless SQL on S3 → Athena. Hadoop/Spark → EMR. Warehouse → Redshift.**
11. **Gone or closed:** QLDB (shut down 31 Jul 2025), Timestream for LiveAnalytics (closed to new customers 20 Jun 2025), S3 Select (closed to new customers). Old questions may still use them.
12. **Unpredictable relational load → Aurora Serverless v2; unpredictable NoSQL → DynamoDB on-demand.**
13. **Fast copy of prod → Aurora cloning; > 35 days retention → manual snapshots / AWS Backup.**

## Corrections to your notes (all in one place)

1. **Redshift (OTLP) → Redshift (OLAP).** RDMS (SQL / OTLP) → **RDBMS (SQL / OLTP)**.
2. **QLDB:** shut down 31 Jul 2025 (migrate to Aurora PostgreSQL).
3. **Timestream for LiveAnalytics:** closed to new customers since 20 Jun 2025 (use Timestream for InfluxDB).
4. **S3 Select:** no longer available to new customers (use Athena).
5. **DynamoDB import from S3 does *not* use WCU** ("with using WCU" → without). PITR restores to a **new table** and is now **1-35 days configurable**. "storing data" → storing **session** data.
6. **Choosing questions:** the line "How much data to store and for fluctuate during the day?" is a garbled duplicate.
7. **Neptune:** "nillions" → **billions**; dataset(s), not database.
8. **DocumentDB:** 6 copies in 3 AZs, up to 15 replicas, 128 TiB (256 TiB on 8.0+), MongoDB 3.6/4.0/5.0/8.0.
9. **Aurora:** "Compatibility API" → compatible API; storage now **256 TiB**; Global Database up to **10** secondary Regions; Serverless v2 scales to 0 ACUs.
10. **RDS:** point-in-time **restore**; RDS Custom "to access and customize"; read replicas max 15 (Oracle: 5 recommended).
11. **S3:** Tires → Tiers; S3 Intelligent → S3 Intelligent-Tiering; 50 TB max object is **correct**.
12. **ElastiCache summary** slide was missing from your notes: added in [section 7](#7-amazon-elasticache-summary-added-not-in-your-notes).
13. **Spelling:** ElasticCache → ElastiCache, DynomoDB → DynamoDB, DucumentDB → DocumentDB, Oracal → Oracle, Mananged → Managed, Custome → Custom, Kinessis → Kinesis, Enryption → Encryption, multipal → multiple, refions → Regions, plus the others in each section box.

## Interview questions

**Q1. How do you choose a database on AWS?**
Start from the access pattern, not the product: read/write ratio and throughput, data size and growth, latency, data model and query shape (joins or key lookups), durability and source of truth, and licence cost. Relational with joins and transactions → RDS or Aurora. Key-value at any scale, serverless → DynamoDB. Sub-millisecond cache → ElastiCache. Analytics → Redshift or Athena. Search → OpenSearch.

**Q2. RDS vs Aurora: when would you pay the ~20% more for Aurora?**
When you need higher availability and less storage management: Aurora keeps 6 copies across 3 AZs in a shared, self-healing volume that grows to 256 TiB, gives up to 15 low-lag replicas with fast failover, and adds Serverless v2, Global Database, cloning and Backtrack. For a small, steady app on one engine, RDS is cheaper.

**Q3. Read replica vs Multi-AZ?**
Read replicas are asynchronous, readable copies for scaling reads (up to 15). Multi-AZ is a synchronous standby for failover: one DNS name, automatic failover, not readable (Multi-AZ DB cluster has 2 readable standbys). You can combine them.

**Q4. DynamoDB vs ElastiCache for session storage?**
Both work. DynamoDB with TTL is serverless and durable, single-digit ms. ElastiCache is in-memory, sub-ms, but you run nodes and it is not the source of truth. If the app already uses DynamoDB and needs microseconds, add DAX.

**Q5. In my last project, which databases did we use and why?** (your own story)
At Koko each service had its own **RDS** instance with a **read replica**, across 3 EKS clusters (dev, stage, prod). Say why in your own words: relational data with joins and transactions, one database per service so services stay independent, and the replica takes read traffic off the primary.

**Q6. A team wants a ledger database. What do you suggest today?**
QLDB was the AWS answer, but it reached end of support on 31 Jul 2025. AWS recommends Aurora PostgreSQL with append-only audit tables (or a partner ledger product).

## From-memory drill

Cover the page. Answer out loud or type the answer, then open it.

**1. Name the 8 database types and an AWS service for each.**
<details><summary>Answer</summary>

RDBMS/OLTP: RDS, Aurora. NoSQL: DynamoDB, ElastiCache, Neptune, DocumentDB, Keyspaces. Object store: S3, Glacier. Data warehouse (OLAP): Redshift, Athena, EMR. Search: OpenSearch. Graph: Neptune. Ledger: QLDB (shut down 2025). Time series: Timestream.
</details>

**2. Max read replicas and copies of the data: RDS, Aurora, DocumentDB, Neptune, DynamoDB, Keyspaces, ElastiCache.**
<details><summary>Answer</summary>

RDS 15 (Oracle 5 recommended), EBS per instance. Aurora 15, 6 copies / 3 AZs. DocumentDB 15, 6 / 3. Neptune 15, 6 / 3. DynamoDB: no replicas, 3 AZs automatic. Keyspaces: 3 copies across AZs. ElastiCache Valkey/Redis OSS: 5 replicas per shard, up to 500 shards; Memcached none.
</details>

**3. Aurora Global Database numbers.**
<details><summary>Answer</summary>

1 primary Region + up to 10 secondary Regions, up to 16 read replicas per secondary Region, storage replication < 1 s, promotion RTO < 1 min.
</details>

**4. Backup windows: RDS, Aurora, DynamoDB, DocumentDB, Keyspaces, Redshift.**
<details><summary>Answer</summary>

RDS 0-35 days. Aurora 1-35 days (+ Backtrack). DynamoDB PITR 1-35 configurable, restore to new table. DocumentDB up to 35. Keyspaces 35 fixed. Redshift 1-35 days automated (every 8 h / 5 GB), manual kept until deleted. Longer → manual snapshots or AWS Backup.
</details>

**5. Keyword → service: MongoDB, Cassandra, graph, time series, ledger, full-text search, serverless SQL on S3, Hadoop, OLAP.**
<details><summary>Answer</summary>

DocumentDB, Keyspaces, Neptune, Timestream, QLDB (gone; Aurora PostgreSQL now), OpenSearch, Athena, EMR, Redshift.
</details>

**6. Three DynamoDB facts that kill wrong answers.**
<details><summary>Answer</summary>

No joins; item max 400 KB; security only through IAM. (Also: export to S3 uses no RCU, import uses no WCU.)
</details>

**7. What three services are closed or shut down, and what replaces each?**
<details><summary>Answer</summary>

QLDB (shut down 31 Jul 2025 → Aurora PostgreSQL), Timestream for LiveAnalytics (closed to new customers 20 Jun 2025 → Timestream for InfluxDB), S3 Select (closed to new customers → Athena).
</details>

**8. Neptune Streams: four properties and three use cases.**
<details><summary>Answer</summary>

Real-time ordered change log; available right after the write; no duplicates, strict order; read over an HTTP REST API. Use: notifications on changes, sync graph data to another store (S3, OpenSearch, ElastiCache), replicate across Regions.
</details>

## 30-second spoken answer

"I pick a database from the access pattern. Relational data with joins and transactions goes to RDS, or Aurora when I want 6 copies across 3 AZs, 15 fast replicas and less storage work. Key-value at any scale with no servers is DynamoDB, with DAX for microsecond reads and Global Tables for active-active. A sub-millisecond cache is ElastiCache. For special models: MongoDB is DocumentDB, Cassandra is Keyspaces, graphs are Neptune, time series is Timestream. Analytics is not OLTP: Redshift for the warehouse, Athena for SQL on S3, EMR for Spark, and OpenSearch for search."
