# Disaster Recovery & Migration cheat sheet: RPO and RTO, Backup & Restore, Pilot Light, Warm Standby, Multi-Site, DR tips, AWS Elastic Disaster Recovery, DMS, SCT, RDS / Aurora migrations, on-premises strategy, AWS Backup and Vault Lock, Application Discovery Service, Application Migration Service (MGN), VMware Cloud on AWS, transferring large amounts of data (course section "Disaster Recovery & Migrations")

![Disaster recovery and migration on one page: the four DR strategies, AWS Backup, Elastic Disaster Recovery, Route 53, Aurora Global Database, and the migration services: Discovery, Migration Hub, MGN, DMS, SCT, Aurora migrations, VM Import/Export, VMware Cloud on AWS, Snowball](diagrams/dr-01-dr-migration-landscape.drawio.svg)

**What you learned (course section "Disaster Recovery & Migrations"):** what a disaster is, the three kinds of DR, RPO and RTO, the four DR strategies (Backup and Restore, Pilot Light, Warm Standby, Multi-Site / Hot Site), DR tips (backup, high availability, replication, automation, chaos), AWS Elastic Disaster Recovery, DMS (sources, targets, Multi-AZ), the AWS Schema Conversion Tool, RDS and Aurora MySQL / PostgreSQL migrations, the on-premises strategy (Amazon Linux VM image, VM Import/Export, Discovery Service, DMS, MGN), AWS Backup and Vault Lock, AWS Application Discovery Service, AWS Application Migration Service, VMware Cloud on AWS, and transferring large amounts of data.

**Related sheets:** EBS snapshots and AMIs in [sheet 05 EC2 Instance Storage](05-ec2-instance-storage.md); RDS Multi-AZ, read replicas, Aurora and backups in [sheet 07 RDS, Aurora & ElastiCache](07-rds-aurora-elasticache.md); Route 53 failover routing and health checks in [sheet 08 Route 53](08-route-53.md); S3 replication, lifecycle and Object Lock in [sheet 09 S3](09-s3.md); Snowball, Storage Gateway and DataSync in [sheet 11 Storage Extras](11-storage-extras.md); DynamoDB global tables and PITR in [sheet 14 Serverless](14-serverless.md); Aurora Global Database in [sheet 15 Databases](15-databases.md); CloudWatch alarms and EC2 instance recovery in [sheet 18 Monitoring](18-monitoring-audit.md); Site-to-Site VPN and Direct Connect in [sheet 21 VPC & Networking](21-vpc-networking.md). This page builds on them and does not repeat them.

> **How to use this page.** This page is built from **your own notes**. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation** and the course slides (v49); the "Source" line under each heading links the AWS pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box in that section, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Your notes had **two gaps**: "Backup and Restore" had no bullets, and "Transferring large amount of data into AWS" was an empty heading. Both are filled from the slides. Start with [which service when](#1-which-service-when-exam-keywords), then do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 9 Dec 2026). `[Likely]` = in the course (slides v49), but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam, learn the course wording too: the question bank may still use it.

> **The uncomfortable part first.** Half of the migration services in this section have **changed status since the course was recorded**, and two of your lines would mislead you in an interview. Ten things in your notes are wrong, stale or missing:
> 1. **"DMS: you must create an EC2 instance to perform the replication task"** → you create a **DMS replication instance**: "simply a **managed** Amazon EC2 instance" that DMS runs for you. You don't build or patch an EC2 yourself. And **DMS Serverless** now exists: no instance to size at all. `[Certain]`
> 2. **"Pilot Light: very similar to Backup and Restore"** is the slide's wording, but the docs draw the line differently: in pilot light the **data layer is live and continuously replicated**; only the app servers are switched off. Backup & Restore has **nothing running**. `[Certain]`
> 3. **"Backup and Restore"** had no bullets: added (snapshots, S3 / Glacier with lifecycle, Storage Gateway, Snowball; RPO hours, RTO up to 24 h). `[Certain]`
> 4. **"Even the root user cannot delete backups when enabled" (Vault Lock)** → true for the vault's backups once locked, but there are **two modes**: **governance** (users with the right IAM permissions can still remove the lock) and **compliance** (after a grace time of **at least 3 days**, nobody, not root, not AWS, can change or delete it). `[Certain]`
> 5. **Application Discovery Service and Migration Hub are closed to new customers since 7 Nov 2025**; AWS points new customers to **AWS Transform** (launched May 2025). Existing customers keep using them. `[Certain]`
> 6. **AWS Application Migration Service has been renamed "AWS Transform MGN".** It replaced AWS Server Migration Service (SMS) and is the evolution of CloudEndure Migration (course). `[Certain]` rename, `[Likely]` history
> 7. **"VMware cSphere"** → **vSphere**. And **AWS no longer resells VMware Cloud on AWS (since 30 Apr 2024)**: Broadcom sells it. AWS's own newer option is **Amazon Elastic VMware Service (EVS)**. `[Certain]`
> 8. **SCT is now "legacy"**: AWS recommends **DMS Schema Conversion** (inside the DMS console) to convert schemas. `[Certain]`
> 9. **Amazon Linux 2 reached end of support on 30 Jun 2026.** Amazon Linux 2023 VM images exist for KVM, VMware and Hyper-V. `[Certain]`
> 10. **Snowball (the answer for "200 TB, slow line")**: Snowball Edge is **closed to new customers since 7 Nov 2025**; today AWS points to DataSync, AWS Data Transfer Terminal or partner devices. The exam may still say Snowball. `[Certain]` (see [sheet 11](11-storage-extras.md))

## Contents

1. [Which service when (exam keywords)](#1-which-service-when-exam-keywords)
2. [Comparison tables](#2-comparison-tables)
3. [Disaster recovery overview, RPO and RTO](#3-disaster-recovery-overview-rpo-and-rto)
4. [DR strategies: Backup and Restore, Pilot Light](#4-dr-strategies-backup-and-restore-pilot-light)
5. [DR strategies: Warm Standby, Multi-Site / Hot Site](#5-dr-strategies-warm-standby-multi-site--hot-site)
6. [Disaster recovery tips](#6-disaster-recovery-tips)
7. [AWS Elastic Disaster Recovery (DRS)](#7-aws-elastic-disaster-recovery-drs)
8. [DMS: Database Migration Service](#8-dms-database-migration-service)
9. [AWS Schema Conversion Tool (SCT)](#9-aws-schema-conversion-tool-sct)
10. [RDS & Aurora MySQL and PostgreSQL migrations](#10-rds--aurora-mysql-and-postgresql-migrations)
11. [On-premises strategy with AWS](#11-on-premises-strategy-with-aws)
12. [AWS Backup and Vault Lock](#12-aws-backup-and-vault-lock)
13. [AWS Application Discovery Service](#13-aws-application-discovery-service)
14. [AWS Application Migration Service (MGN)](#14-aws-application-migration-service-mgn)
15. [VMware Cloud on AWS](#15-vmware-cloud-on-aws)
16. [Transferring a large amount of data into AWS](#16-transferring-a-large-amount-of-data-into-aws)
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
| "Cheapest DR, RTO of a day is fine" | [Backup and Restore](#4-dr-strategies-backup-and-restore-pilot-light) |
| "Core database always replicated, app servers started only in a disaster" | [Pilot Light](#4-dr-strategies-backup-and-restore-pilot-light) |
| "Scaled-down copy always running, scale up on failover, RTO minutes" | [Warm Standby](#5-dr-strategies-warm-standby-multi-site--hot-site) |
| "RTO / RPO near zero, both sites serve traffic, cost no object" | [Multi-Site / active-active](#5-dr-strategies-warm-standby-multi-site--hot-site) |
| "Multi-Region database, failover < 1 minute" | [Aurora Global Database](#5-dr-strategies-warm-standby-multi-site--hot-site) |
| "Move DNS from the failed Region to the DR Region" | [Route 53 failover (or ARC)](#6-disaster-recovery-tips) |
| "Backup if Direct Connect fails" | [Site-to-Site VPN](#6-disaster-recovery-tips) |
| "Re-create the whole environment in another Region" | [CloudFormation / Elastic Beanstalk](#6-disaster-recovery-tips) |
| "Recover on-prem servers into AWS, RPO seconds, RTO minutes, low cost, failback" | [AWS Elastic Disaster Recovery](#7-aws-elastic-disaster-recovery-drs) |
| "Protect servers against ransomware, recover to a point in time" | [Elastic Disaster Recovery (PIT snapshots)](#7-aws-elastic-disaster-recovery-drs) |
| "Migrate a database, source must stay online" | [DMS full load + CDC](#8-dms-database-migration-service) |
| "Oracle / SQL Server → Aurora PostgreSQL" | [SCT or DMS Schema Conversion + DMS](#9-aws-schema-conversion-tool-sct) |
| "On-prem PostgreSQL → RDS PostgreSQL, convert schema?" | [No SCT: same engine](#9-aws-schema-conversion-tool-sct), DMS only |
| "DMS replication must survive an AZ failure" | [DMS Multi-AZ](#8-dms-database-migration-service) |
| "RDS MySQL → Aurora MySQL" | [Snapshot restore, or Aurora read replica promoted at lag 0](#10-rds--aurora-mysql-and-postgresql-migrations) |
| "On-prem MySQL, large, to Aurora, fastest" | [Percona XtraBackup → S3 → Aurora](#10-rds--aurora-mysql-and-postgresql-migrations) |
| "On-prem PostgreSQL → Aurora via S3" | [Backup to S3 + `aws_s3` extension](#10-rds--aurora-mysql-and-postgresql-migrations) |
| "Bring our VM images to EC2 and back; DR repository of VMs" | [VM Import/Export](#11-on-premises-strategy-with-aws) |
| "Run Amazon Linux on-prem in VMware / KVM / Hyper-V" | [Amazon Linux VM image](#11-on-premises-strategy-with-aws) |
| "Central backup policy for EC2, EBS, RDS, EFS, DynamoDB… cross-Region and cross-account" | [AWS Backup](#12-aws-backup-and-vault-lock) |
| "No one, even root, may delete backups (WORM)" | [AWS Backup Vault Lock, compliance mode](#12-aws-backup-and-vault-lock) |
| "Plan a migration: server utilisation and dependencies" | [Application Discovery Service](#13-aws-application-discovery-service) (agentless or agent) |
| "Processes and network connections between servers" | [Discovery **Agent**](#13-aws-application-discovery-service) |
| "Track all migrations in one place" | [Migration Hub](#13-aws-application-discovery-service) |
| "Lift-and-shift live servers, minimal downtime" | [Application Migration Service (MGN)](#14-aws-application-migration-service-mgn) |
| "Keep using VMware tools, extend the data center to AWS" | [VMware Cloud on AWS](#15-vmware-cloud-on-aws) |
| "200 TB, 100 Mbps line, one-time" | [Snowball (~1 week)](#16-transferring-a-large-amount-of-data-into-aws) |
| "Ongoing replication from on-prem" | [VPN / DX + DMS or DataSync](#16-transferring-a-large-amount-of-data-into-aws) |

## 2. Comparison tables

Source: the sections below. Facts are `[Certain]` from the AWS pages in those sections unless the cell says "course".

### 2a. The four DR strategies

| | Backup & Restore | Pilot Light | Warm Standby | Multi-Site / active-active |
|---|---|---|---|---|
| Runs in the DR site | nothing (backups only) | data layer live and replicated; app servers **switched off / not deployed** | full system at **reduced capacity** | full production, both sites serve traffic |
| RPO (Well-Architected) | hours (PITR: down to ~5 min) | minutes | seconds | near zero |
| RTO (Well-Architected) | 24 hours or less | tens of minutes | minutes | potentially zero |
| Serves traffic at once? | no | **no** (needs action) | **yes**, at reduced capacity | yes |
| Cost | $ | $$ | $$$ | $$$$ |
| Typical AWS pieces | snapshots, S3 / Glacier, AWS Backup, CloudFormation | RDS / Aurora replicas, DynamoDB global tables, Route 53 | + EC2 Auto Scaling (min size) | Aurora Global DB, DynamoDB global tables, Route 53 / ARC |

### 2b. Elastic Disaster Recovery vs Application Migration Service

| | Elastic Disaster Recovery (DRS) | Application Migration Service (MGN) |
|---|---|---|
| Purpose | **DR**: stay ready to recover | **Migration**: move once (rehost) |
| Former product | CloudEndure Disaster Recovery (course) | CloudEndure Migration; replaced AWS SMS (course) |
| Agent | AWS Replication Agent | AWS Replication Agent |
| Replication | continuous block-level into a staging area subnet (low-cost EC2 + EBS) | same |
| End state | recovery / drill instances; **failback** to source | test instances, then **cutover** instances |
| Numbers (docs) | RPO sub-second to seconds, RTO typically 5-20 min | cutover windows of minutes |
| Name today | Elastic Disaster Recovery | **AWS Transform MGN** |

### 2c. Migration services at a glance

| Service | Moves / does | Status (Dec 2026) |
|---|---|---|
| Application Discovery Service | discovers servers, utilisation, dependencies | closed to new customers 7 Nov 2025 |
| Migration Hub | tracks migrations in one place | closed to new customers 7 Nov 2025 |
| AWS Transform | next-generation migration service (May 2025) | the recommended path for new customers |
| Application Migration Service | servers (lift-and-shift) | renamed AWS Transform MGN |
| DMS | databases (+ CDC) | current; DMS Serverless added |
| SCT / DMS Schema Conversion | schemas between engines | SCT "legacy"; DMS Schema Conversion recommended |
| VM Import/Export | VM images ⇄ AMIs / instances | current, no extra fee |
| VMware Cloud on AWS | vSphere SDDC on AWS | sold by Broadcom only since 30 Apr 2024 |
| Amazon EVS | VMware Cloud Foundation in your VPC on EC2 bare metal | newer than the course |
| Snowball Edge | offline bulk transfer | closed to new customers 7 Nov 2025 |

---

## 3. Disaster recovery overview, RPO and RTO

Source: [REL13-BP01 Define recovery objectives](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_planning_for_recovery_objective_defined_recovery.html) · [REL13-BP02 Use defined recovery strategies](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_planning_for_recovery_disaster_recovery.html) · [DR options in the cloud (whitepaper)](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

![RPO = data loss before the disaster, RTO = downtime after it, and the four DR strategies with their RPO, RTO and cost](diagrams/dr-02-rpo-rto-strategies.drawio.svg)

- Any event that has a **negative impact on a company's business continuity or finances** is a disaster. `[Likely]` (course)
- **Disaster recovery (DR)** is about **preparing for and recovering from a disaster**. `[Likely]`
- What kind of disaster recovery? `[Likely]`
  - **On-premises => On-premises**: traditional DR, and **very expensive**.
  - **On-premises => AWS Cloud**: **hybrid recovery**.
  - **AWS Cloud Region A => AWS Cloud Region B**.
- Need to define two terms:
  - **RPO: Recovery Point Objective** = "the maximum acceptable time after the last data recovery point" → **how much data you can lose** (looking back from the disaster). `[Certain]`
  - **RTO: Recovery Time Objective** = "the maximum acceptable delay between the interruption of service and restoration of service" → **how long you can be down**. `[Certain]`
- **Disaster recovery strategies** (in increasing cost and complexity, decreasing RTO and RPO): `[Certain]`
  - **Backup and Restore**
  - **Pilot Light**
  - **Warm Standby**
  - **Hot Site / Multi-Site approach** (docs: "multi-site active/active")
- Docs numbers per strategy are in [table 2a](#2a-the-four-dr-strategies). They come from the **Well-Architected Reliability pillar (REL13-BP02)**; the DR whitepaper gives no numbers, only "near zero" for active/active. `[Certain]`

> **Corrections to your notes (section 3)**
> - "Diaster Recovery Overview" → Disaster. Otherwise right.
> - Added the docs definitions of RPO and RTO, and the docs RPO / RTO numbers per strategy.

## 4. DR strategies: Backup and Restore, Pilot Light

Source: [DR options in the cloud (whitepaper)](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [REL13-BP02](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_planning_for_recovery_disaster_recovery.html)

![Backup and Restore: Storage Gateway and Snowball into S3, lifecycle to Glacier, scheduled EBS / Redshift / RDS snapshots, AMIs; Pilot Light: RDS running and replicated, EC2 not running, Route 53](diagrams/dr-03-backup-restore-pilot-light.drawio.svg)

### Backup and Restore (high RPO)

(Your notes had this heading only; filled from the slide and the docs.)

- **Nothing runs in the DR site.** You back up data (and infrastructure as code) and **restore after the disaster**. `[Certain]`
- **Cheapest**, but **slowest**: RPO **hours**, RTO **24 hours or less** (Well-Architected); PITR "can lower RPO to as low as 5 minutes in some cases". `[Certain]`
- From the **corporate data center**: **AWS Storage Gateway** or **AWS Snowball** → **Amazon S3** → **lifecycle** policy → **Glacier**. `[Likely]` (slide)
- In **AWS**: **scheduled regular snapshots** of **EBS**, **Redshift** and **RDS**; **AMIs** to re-create EC2. `[Likely]` (slide)
- Docs list: EBS snapshots, DynamoDB backup, RDS / Aurora snapshots, EFS, Redshift, Neptune, DocumentDB, FSx, S3 Cross-Region Replication, S3 versioning, **AWS Backup**, CloudFormation, AMIs. `[Certain]`

### Pilot Light

- **A small version of the app is always running in the cloud.** `[Likely]` (course)
- Useful for the **critical core** (the "pilot light"). `[Likely]`
- **Very similar to Backup and Restore** (course wording; see the correction below). `[Likely]`
- **Faster than Backup and Restore** as **critical systems are already up**. `[Likely]`
- Slide: Route 53, **EC2 (not running)**, **RDS (running)** with **data replication** from the data center. `[Likely]`
- Docs: the **data layer is "always on"** with continuous replication ("the best approach for low RPO"); application servers are **"switched off"**, and the best practice is "to not deploy the resource" until failover. RPO **minutes**, RTO **tens of minutes**. `[Certain]`
- Docs: pilot light "**cannot process requests without additional action**" (start / deploy the app tier, then switch traffic). `[Certain]`

> **Corrections to your notes (section 4)**
> - "A small version of the app **os** always running" → **is**.
> - "Very similar to Backup and Restore" is the slide's wording. The docs difference matters: Backup and Restore keeps **only backups**; Pilot Light keeps the **database live and replicated**, so RPO drops from hours to minutes. What is "similar" is that compute is not running.
> - Backup and Restore had no bullets: added.

## 5. DR strategies: Warm Standby, Multi-Site / Hot Site

Source: [DR options in the cloud (whitepaper)](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · [REL13-BP02](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_planning_for_recovery_disaster_recovery.html)

![Warm Standby (EC2 Auto Scaling at minimum), Multi-Site (production scale in both, active/active), and all-AWS Multi-Region with Aurora Global Database and Route 53](diagrams/dr-04-warm-standby-multi-site.drawio.svg)

### Warm Standby

- **Full system is up and running, but at minimum size.** `[Likely]` (course) Docs: "scaled down, but fully functional copy". `[Certain]`
- **Upon disaster, we can scale to production load.** `[Likely]`
- Slide: Route 53 → ELB → EC2 Auto Scaling (**minimum**); RDS secondary (running) replicated from the primary DB. `[Likely]`
- Docs: warm standby "**can handle traffic (at reduced capacity levels) immediately**". RPO **seconds**, RTO **minutes**. `[Certain]`
- **Hot standby** (docs): the recovery Region deployed at **full capacity**, but serving traffic only from one Region; the other is used only for DR. `[Certain]`

### Multi-Site / Hot Site approach

- **Very low RTO (minutes or seconds)**, **very expensive**. `[Likely]` (course) Docs: RPO **near zero**, RTO **potentially zero**. `[Certain]`
- **Full production scale is running on AWS and on-premises** (active / active). `[Likely]`
- Slide: Route 53 → ELB → EC2 Auto Scaling (**production**) in AWS, reverse proxy + app server in the data center, RDS secondary replicated. `[Likely]`

### All-AWS Multi-Region (slide)

- Two AWS Regions, **both active**: Route 53 → ELB → EC2 Auto Scaling (production) in each; **Aurora Global (primary)** → **Aurora Global (secondary)** with data replication. `[Likely]`
- Docs: Aurora global database replication "typical latency of **under a second**", promotion "in **less than one minute**", up to **five secondary Regions**. Other multi-site pieces: **DynamoDB global tables**, bi-directional **S3 replication**, **CloudFormation StackSets**. `[Certain]`
- Traffic switch: **Route 53** (health checks, failover) or **Amazon Application Recovery Controller (ARC)**; also Global Accelerator, CloudFront origin failover. `[Certain]`

> **Corrections to your notes (section 5)**
> - "**aFull** Production scale is running AWS and On-Premise" → "**Full** production scale is running **on** AWS and on-premises".
> - Added the slide's all-AWS Multi-Region picture and hot standby.

## 6. Disaster recovery tips

Source: [DR options in the cloud (whitepaper)](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) · course slides (v49)

- **Backup** `[Likely]` (course)
  - **EBS snapshots**, **RDS automated backups / snapshots**, etc.
  - **Regular pushes to S3 / S3 IA / Glacier**, **lifecycle policy**, **Cross-Region Replication**.
  - **From on-premises: Snowball or Storage Gateway.**
- **High availability** `[Likely]`
  - Use **Route 53 to migrate DNS over from Region to Region**.
  - **RDS Multi-AZ, ElastiCache Multi-AZ, EFS, S3** (all multi-AZ).
  - **Site-to-Site VPN as a recovery from Direct Connect** (see [sheet 21](21-vpc-networking.md#15-aws-direct-connect-dx)).
- **Replication** `[Likely]`
  - **RDS replication (cross-Region)**, **Aurora + Global Databases**.
  - **Database replication from on-premises to RDS** (DMS).
  - **Storage Gateway**.
- **Automation** `[Likely]`
  - **CloudFormation / Elastic Beanstalk** to **re-create a whole new environment**.
  - **Recover / reboot EC2 instances with CloudWatch if alarms fail** (see [sheet 18](18-monitoring-audit.md)).
  - **AWS Lambda functions** for **customized automations**.
- **Chaos** `[Likely]`
  - **Netflix** has a **"simian-army"** randomly **terminating EC2** (test that you really recover).
  - AWS's own managed chaos service is **AWS Fault Injection Service (FIS)** (not in this course section). `[Likely]`

> **Corrections to your notes (section 6)**
> - "**ElasticCache**" → **ElastiCache**. "**Recovery** / Reboot EC2 instance with CloudWatch if alarm fail" → "**Recover** / reboot EC2 instances with CloudWatch if alarms fail".
> - "RDS Replication" → slide says **RDS Replication (Cross Region)**.

## 7. AWS Elastic Disaster Recovery (DRS)

Source: [Elastic Disaster Recovery concepts](https://docs.aws.amazon.com/drs/latest/userguide/CloudEndure-Concepts.html) · [Quick start](https://docs.aws.amazon.com/drs/latest/userguide/quick-start-guide-gs.html) · [REL13-BP02](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_planning_for_recovery_disaster_recovery.html)

![Elastic Disaster Recovery and Application Migration Service: AWS Replication Agent, staging area subnet with low-cost replication servers and EBS volumes, recovery or cutover EC2 instances, failback](diagrams/dr-05-drs-and-mgn.drawio.svg)

- **Used to be named "CloudEndure Disaster Recovery".** `[Likely]` (course; the docs pages I read don't say it)
- **Quickly and easily recover your physical, virtual and cloud-based servers into AWS.** `[Likely]` Docs: workloads "hosted on-premises or on another cloud provider", and EC2-hosted apps and databases (not RDS); target "Any Region". `[Certain]`
- Example: **protect your most critical databases** (including Oracle, MySQL and SQL Server), **enterprise apps (SAP)**, **protect your data from ransomware attacks**, … `[Likely]`
- **Continuous block-level replication for your servers.** `[Certain]`
- How it works: `[Certain]`
  - Install the **AWS Replication Agent** (Linux and Windows) on each source server.
  - Data goes to the **replication staging area subnet** in your AWS account: **lightweight EC2 replication servers**, one **identically sized EBS volume per source disk** (low cost), TCP port 1500.
  - **Recovery** (or **drill**) launches target EC2 instances + EBS volumes from the latest or a point-in-time state.
  - **Failback** to the original source server (or another server) when it is fixed.
- Numbers: RPO "typically in the **sub-second** range" / "RPO of seconds"; RTO "typically measured in **minutes**", "typically ranging between **5-20 minutes**". `[Certain]` Slide: replication in **seconds**, failover in **minutes**. `[Likely]`
- **Point-in-time snapshots** (default): one per 10 minutes for the last hour, one per hour for the last 24 hours, one per day for the last 7 days; only the daily retention is adjustable (1-365 days). `[Certain]`
- **Drills**: "a best practice to perform drills regularly". `[Certain]`
- Docs place it between strategies: "an RPO and RTO target **similar to warm standby**, but maintain the **low-cost approach of pilot light**". `[Certain]`

> **Corrections to your notes (section 7)**
> - "Continuos" → **Continuous**. Added the slide's "CloudEndure" history, how replication / recovery / failback work, and the docs numbers.

## 8. DMS: Database Migration Service

Source: [What is AWS DMS?](https://docs.aws.amazon.com/dms/latest/userguide/Welcome.html) · [Components of AWS DMS](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Introduction.Components.html) · [DMS Serverless components](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Serverless.Components.html) · [Best practices](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_BestPractices.html) · [Sources](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Source.html) · [Targets](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Target.html)

![DMS: on-prem Oracle source, DMS replication instance with a Multi-AZ standby, RDS for MySQL target, SCT server for schema conversion, task types, sources and targets](diagrams/dr-06-dms-sct.drawio.svg)

- **Quickly and securely migrate databases to AWS**, **resilient, self-healing**. `[Likely]` (course) Docs: migrates "relational databases, data warehouses, NoSQL databases, and other types of data stores". `[Certain]`
- **The source database remains available during the migration.** `[Likely]`
- Supports: `[Certain]`
  - **Homogeneous migrations**: ex **Oracle to Oracle**.
  - **Heterogeneous migrations**: ex **Microsoft SQL Server to Aurora**.
  - Docs: "designed for heterogeneous migrations, but it also supports homogeneous migrations".
- **Continuous data replication using CDC** (change data capture). `[Certain]` Task types: **Full load**, **Full load + CDC**, **CDC only**. Docs: CDC "does not provide real-time replication" and has no latency SLA. `[Certain]`
- **You must create a replication instance to perform the replication tasks.** Docs: "an AWS DMS replication instance is simply a **managed** Amazon EC2 instance that hosts one or more replication tasks", created in a VPC. `[Certain]`
- **DMS Serverless** (newer than the course): DMS "automatically provisions replication resources" and scales them between a min and max number of **DCUs** (1 DCU = 2 GB RAM). `[Certain]`
- Cost: "You only pay for your replication instances and any additional log storage." `[Certain]`

### DMS sources and targets

| Sources (your notes + docs) | Targets (your notes + docs) |
|---|---|
| On-premises and EC2 instance databases: **Oracle, MS SQL Server, MySQL, MariaDB, PostgreSQL, MongoDB, SAP** (docs: SAP ASE), **DB2** (docs: IBM Db2 LUW and z/OS) | On-premises and EC2 instance databases: **Oracle, MS SQL Server, MySQL, MariaDB, PostgreSQL, SAP** (SAP ASE); docs add **IBM Db2** (incl. Amazon RDS for Db2) |
| **Azure: Azure SQL Database**; docs add Azure SQL Managed Instance, Azure Database for PostgreSQL / MySQL flexible server, OCI MySQL HeatWave, **Google Cloud for MySQL / PostgreSQL** | **Amazon RDS** (all engines, and Aurora) |
| **Amazon RDS: all, including Aurora** | **Redshift, DynamoDB, S3** |
| **Amazon S3** | **OpenSearch Service** |
| **DocumentDB** | **Kinesis Data Streams** |
| | **Apache Kafka** (Serverless lists Amazon MSK) |
| | **DocumentDB & Amazon Neptune** |
| | **Redis** (docs: Redis OSS) **& Babelfish**; docs add **Amazon Timestream** |

- Docs: DMS **does not support migration across AWS Regions** for DynamoDB, OpenSearch Service and Kinesis Data Streams targets. `[Certain]`

### AWS DMS: Multi-AZ deployment

- **When Multi-AZ is enabled, DMS provisions and maintains a synchronous standby replica in a different AZ.** `[Certain]` Docs: "If the primary replication instance fails or becomes unresponsive, the standby resumes any running tasks with minimal interruption." `[Certain]`
- Advantages (course): `[Likely]`
  - Provides **data redundancy**.
  - **Eliminates I/O freezes**.
  - **Minimizes latency spikes**.
- Docs add: Multi-AZ "can protect your migration from storage failures"; set it **for ongoing replication (CDC)**; it "does incur some **performance overhead**"; a full load task is expected to **fail** on failover. `[Certain]`

> **Corrections to your notes (section 8)**
> - "**You must create an EC2 instance**" → you create a **DMS replication instance**, a managed EC2 instance DMS runs for you (the slide says "EC2 instance"; the docs call it a replication instance). Or use **DMS Serverless** and size nothing.
> - "Continuos" → **Continuous**; "Targets;" → "Targets:"; "MS SQL Servers" → Server; "PostgresSQL" → PostgreSQL.
> - "SAP" = **SAP ASE** and "DB2" = **IBM Db2** in the docs; the lists also grew (Google Cloud, more Azure, Timestream, Db2 as target).
> - "synchronously **stand** replica" → **standby** replica. The three advantages are course wording; the docs add the performance overhead.

## 9. AWS Schema Conversion Tool (SCT)

Source: [What is the AWS Schema Conversion Tool?](https://docs.aws.amazon.com/SchemaConversionTool/latest/userguide/CHAP_Welcome.html) · [Migrating your source schema using AWS SCT](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_GettingStarted.SCT.html) · [What is AWS DMS?](https://docs.aws.amazon.com/dms/latest/userguide/Welcome.html)

- **Convert your database's schema from one engine to another.** `[Certain]`
- Example **OLTP**: (**SQL Server or Oracle**) to **MySQL, PostgreSQL, Aurora**. `[Certain]` (docs: SQL Server and Oracle → Aurora MySQL / PostgreSQL, MySQL, PostgreSQL, MariaDB…)
- Example **OLAP**: (**Teradata or Oracle**) to **Amazon Redshift**. `[Certain]` (docs: also Netezza, Greenplum, Vertica, Snowflake, BigQuery, Azure Synapse → Redshift; Cassandra → DynamoDB)
- **Prefer compute-intensive instances to optimize data conversions.** `[Likely]` (course)
- Slide flow: **Source DB → DMS + SCT → Target DB (different engine)**. `[Likely]`
- **You do not need to use SCT if you are migrating the same DB engine.** `[Likely]`
  - Ex: **on-premises PostgreSQL => RDS PostgreSQL**.
  - The DB engine is still **PostgreSQL** (**RDS is the platform**).
- SCT is software you **download to your local PC**. `[Certain]`
- **Newer than the course:** AWS now **recommends DMS Schema Conversion** (in the DMS console) and calls SCT "the **legacy** AWS Schema Conversion Tool". `[Certain]`

> **Corrections to your notes (section 9)**
> - Your facts are right. "ex: On-premise **Postgres SQL** => RDS **Postgres SQL**" → PostgreSQL. Added "(RDS is the platform)" from the slide and DMS Schema Conversion.

## 10. RDS & Aurora MySQL and PostgreSQL migrations

Source: [Migrating data to an Aurora MySQL DB cluster](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraMySQL.Migrating.html) · [Migrating data to Aurora PostgreSQL](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.Migrating.html) · [Aurora read replica migration (PostgreSQL)](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.Migrating.RDSPostgreSQL.Replica.html) · [Importing from S3 into Aurora PostgreSQL](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/USER_PostgreSQL.S3Import.Overview.html)

![RDS & Aurora migrations: MySQL (snapshot, Aurora read replica, Percona XtraBackup in S3, mysqldump, DMS) and PostgreSQL (snapshot, Aurora read replica, backup in S3 with the aws_s3 extension, DMS)](diagrams/dr-07-rds-aurora-migrations.drawio.svg)

### RDS & Aurora MySQL migrations

- **RDS MySQL to Aurora MySQL**
  - **Option 1: DB snapshot from RDS MySQL, restored as a MySQL Aurora DB.** `[Certain]`
  - **Option 2: create an Aurora read replica from your RDS MySQL, and when the replication lag is 0, promote it as its own DB cluster** (can take time and cost $). `[Certain]` (docs: stop replication to make it a standalone cluster)
- **External MySQL to Aurora MySQL**
  - **Option 1:** `[Certain]`
    - Use **Percona XtraBackup** to create a **file backup in Amazon S3**.
    - **Create an Aurora MySQL DB from Amazon S3.**
    - Docs: this physical method "can be **considerably faster** than migrating data using mysqldump".
  - **Option 2:** `[Certain]`
    - **Create an Aurora MySQL DB.**
    - Use the **mysqldump utility** to migrate MySQL into Aurora (**slower than the S3 method**).
  - **Use DMS if both databases are up and running.** `[Likely]` (course)

### RDS & Aurora PostgreSQL migrations

- **RDS PostgreSQL to Aurora PostgreSQL**
  - **Option 1: DB snapshot from RDS PostgreSQL, restored as a PostgreSQL Aurora DB.** `[Certain]`
  - **Option 2: create an Aurora read replica from RDS PostgreSQL, and when the lag is 0, promote it as its own DB cluster** (can take time and cost $). `[Certain]` Docs: same Region and account only; "several hours per terabyte"; promotion "may take a few minutes and can cause downtime".
- **External PostgreSQL to Aurora PostgreSQL**
  - **Create a backup and put it in Amazon S3.** `[Likely]` (course)
  - **Import it using the `aws_s3` Aurora extension.** `[Certain]` Docs: `aws_s3.table_import_from_s3` loads file data (CSV, text, binary; gzip supported) **into a table**.
- **Use DMS if both databases are up and running.** `[Likely]`

> **Corrections to your notes (section 10)**
> - "Use Percona XtraBackup to create a file in Amazon S3" → a **file backup** in S3. "promote **it its** own DB cluster" → "promote it **as its** own DB cluster". "when **lah** is 0" → **lag**. "**AWS_S3** Aurora extension" → **`aws_s3`** (lower case, it's the extension name).
> - Added that the S3 method is faster than mysqldump (slide + docs), and that the docs PostgreSQL import is table-level.

## 11. On-premises strategy with AWS

Source: [Run AL2 as a virtual machine on premises](https://docs.aws.amazon.com/linux/al2/ug/amazon-linux-2-virtual-machine.html) · [Download AL2023 images for KVM, VMware, Hyper-V](https://docs.aws.amazon.com/linux/al2023/ug/outside-ec2-download.html) · [Amazon Linux 2 FAQs](https://aws.amazon.com/amazon-linux-2/faqs/) · [What is VM Import/Export?](https://docs.aws.amazon.com/vm-import/latest/userguide/what-is-vmimport.html) · [Export an EC2 instance as a VM](https://docs.aws.amazon.com/vm-import/latest/userguide/vmexport.html) · [What is AWS Migration Hub?](https://docs.aws.amazon.com/migrationhub/latest/ug/whatishub.html)

![On-premises strategy: VMs to VM Import/Export, servers to MGN, databases to DMS, vSphere to VMware Cloud on AWS / EVS; Discovery Service and Migration Hub to plan and track; AWS Transform](diagrams/dr-08-on-prem-strategy.drawio.svg)

- **Ability to download the Amazon Linux 2 AMI as a VM** (.iso format, per the slide) `[Likely]`
  - **VMware, KVM, VirtualBox (Oracle VM), Microsoft Hyper-V**. `[Certain]` (docs: VMware OVF image, KVM disk image, VirtualBox virtual hard disk, Hyper-V zip; a `seed.iso` for boot configuration)
  - **Newer:** **Amazon Linux 2 reached end of support on 30 Jun 2026**; **Amazon Linux 2023** images exist for **KVM, VMware and Hyper-V** and are supported until June 2029. `[Certain]`
- **VM Import / Export** `[Certain]`
  - **Migrate existing applications into EC2** (import a VM as an **AMI** or as an **EC2 instance**, or disks as EBS snapshots).
  - **Create a DR repository strategy for your on-premises VMs** (docs: "create a disaster recovery repository for VM images").
  - **Can export back the VMs from EC2 to on-premises** (docs: export to Citrix Xen, Microsoft Hyper-V or VMware vSphere).
  - No additional fee (you pay S3 / EBS). `[Certain]`
- **AWS Application Discovery Service** ([section 13](#13-aws-application-discovery-service))
  - **Gather information about your on-premises servers to plan a migration.**
  - **Server utilization and dependency mappings.**
  - **Track with AWS Migration Hub** ("a single place to discover your existing servers, plan migrations, and track the status of each application migration"). `[Certain]`
- **AWS Database Migration Service (DMS)** ([section 8](#8-dms-database-migration-service))
  - **Replicate on-premises => AWS, AWS => AWS, AWS => on-premises.** `[Likely]`
  - **Works with various database technologies** (Oracle, MySQL, DynamoDB, etc.). `[Likely]`
- **AWS Application Migration Service (MGN)** ([section 14](#14-aws-application-migration-service-mgn))
  - **Incremental replication of on-premises live servers to AWS.** `[Certain]`

> **Corrections to your notes (section 11)**
> - "Migrate existing application EC2" → "Migrate existing applications **into** EC2". "Microsoft **Hyper-v**" → Hyper-V.
> - Amazon Linux 2 is past end of support (30 Jun 2026); use AL2023 for new VMs.

## 12. AWS Backup and Vault Lock

Source: [What is AWS Backup?](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html) · [Feature availability](https://docs.aws.amazon.com/aws-backup/latest/devguide/backup-feature-availability.html) · [Backup plan options](https://docs.aws.amazon.com/aws-backup/latest/devguide/plan-options-and-configuration.html) · [AWS Backup Vault Lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html) · [Logically air-gapped vault](https://docs.aws.amazon.com/aws-backup/latest/devguide/logicallyairgappedvault.html)

![AWS Backup: backup plan assigned to EC2, EBS, S3, RDS, Aurora, DynamoDB, DocumentDB, Neptune, EFS, FSx, Storage Gateway, Redshift; vault and cross-Region / cross-account copy; plan options; Vault Lock governance and compliance modes](diagrams/dr-09-aws-backup-vault-lock.drawio.svg)

- **Fully managed service.** `[Certain]`
- **Centrally manage and automate backups across AWS services.** `[Certain]`
- **No need to create custom scripts and manual processes.** `[Likely]`
- **Supported services** `[Certain]`
  - **Amazon EC2 / Amazon EBS**
  - **Amazon S3**
  - **Amazon RDS (all DB engines) / Amazon Aurora / Amazon DynamoDB**
  - **Amazon DocumentDB / Amazon Neptune**
  - "So many more", from the slide and docs: **Amazon EFS**, **Amazon FSx** (Lustre, Windows File Server, ONTAP, OpenZFS), **AWS Storage Gateway (Volume Gateway)**, and (docs) Redshift and Redshift Serverless, Timestream, Aurora DSQL, CloudFormation stacks, SAP HANA on EC2, EKS clusters, VMware VMs (on-prem, VMware Cloud on AWS, Outposts), and on-premises servers / NAS / SQL Server / Oracle.
- **Supports cross-Region backups.** `[Certain]`
- **Supports cross-account backups.** `[Certain]`
- **Supports PITR for supported services** (continuous backup: **S3, RDS DB instances, Aurora**, SAP HANA on EC2; not EC2 / EBS). `[Certain]`
- **On-demand and scheduled backups.** `[Certain]`
- **Tag-based backup policies.** `[Certain]`
- You create backup policies known as **Backup Plans**:
  - **Backup frequency**: every 12 hours, daily, weekly, monthly, cron expression (slide); docs also **every hour** (cron at most hourly), or **continuous**. `[Certain]`
  - **Backup window**: docs default starts **12:30 AM** local, "start within" 8 hours, "complete within" 7 days. `[Certain]`
  - **Transition to cold storage**: Never, Days, Weeks, Months, Years. Docs: then **at least 90 days in cold storage**; only some types (EBS, EFS, DynamoDB with advanced features, Timestream, CloudFormation, SAP HANA, VMware, on-prem). `[Certain]`
  - **Retention period**: Always, Days, Weeks, Months, Years. Docs: 1 day to 100 years (or indefinitely); continuous backups 1-35 days. `[Certain]`
- Slide flow: **create backup plan** (frequency, retention policy) → **assign AWS resources** → **automatically backed up to Amazon S3** (AWS Backup's storage). `[Likely]`

### AWS Backup Vault Lock

- **Enforce a WORM (Write Once Read Many) state for all the backups that you store in your AWS Backup Vault.** `[Certain]`
- **Additional layer of defense to protect your backups against:** `[Certain]`
  - **Inadvertent or malicious delete operations.**
  - **Updates that shorten or alter retention periods.**
- **Even the root user cannot delete backups when enabled.** `[Certain]` Docs: "If any user (including the root user) attempts to delete a backup or change the lifecycle properties in a locked vault, AWS Backup will deny the operation."
- **Two modes** (not in your notes): `[Certain]`

| | Governance mode | Compliance mode |
|---|---|---|
| Who can change / remove the lock | users with the right IAM permissions | nobody after the grace time: "cannot be altered or deleted by any user or by AWS" |
| Grace time | none | at least **3 days (72 hours)** (API: 3 to 36,500 days); during it you can still remove the lock |
| Use | test the lock, internal policy | regulatory WORM ("7 years, nobody can delete") |

- Min / max retention in the lock: **1 to 36,500 days**; Vault Lock is **free** (you pay storage). `[Certain]`
- **Newer:** a **logically air-gapped vault** is **always** locked in compliance mode and can be **shared with other accounts through AWS RAM** for recovery. `[Certain]`

> **Corrections to your notes (section 12)**
> - "Centrally **managed** and automate backup" → "Centrally **manage** and automate backups". "**Support** Services" → Supported services. "policies **know** as backup Plans" → **known as Backup Plans**.
> - "Transition to **cloud** Storage" → **cold** storage.
> - "So many more" filled in (EFS, FSx, Storage Gateway from the slide; the rest from the docs).
> - Added governance vs compliance mode: "even root cannot delete" is guaranteed only in a **compliance** lock after its grace time; in governance mode a user with the right permissions can remove the lock first.

## 13. AWS Application Discovery Service

Source: [Application Discovery Service availability change](https://docs.aws.amazon.com/application-discovery/latest/userguide/application-discovery-service-availability-change.html) · [Migration Hub availability change](https://docs.aws.amazon.com/migrationhub/latest/ug/migrationhub-availability-change.html) · [What is AWS Migration Hub?](https://docs.aws.amazon.com/migrationhub/latest/ug/whatishub.html)

- **Plan migration projects by gathering information about on-premises data centers.** `[Likely]` (course)
- **Server utilization data and dependency mapping are important for migrations.** `[Likely]`
- **Agentless Discovery (AWS Agentless Discovery Connector)** `[Likely]`
  - **VM inventory, configuration, and performance history** such as **CPU, memory and disk usage**.
  - The current AWS name is the **Agentless Collector** (it is also the draw.io icon name). `[Likely]`
- **Agent-based Discovery (AWS Application Discovery Agent)** `[Likely]`
  - **System configuration, system performance, running processes, and details of the network connections between systems.**
- **Resulting data can be viewed within AWS Migration Hub.** `[Certain]`
- **Status (newer than the course):** Application Discovery Service "will stop accepting new customers starting **November 7, 2025**", and Migration Hub "has stopped accepting new customers as of November 7, 2025". Existing customers keep using them; AWS points to **AWS Transform**, "launched in May 2025". `[Certain]`

> **Corrections to your notes (section 13)**
> - "System configuration system performance running processes" → commas: system configuration, system performance, running processes. "Resulting data can viewed" → can **be** viewed.
> - Added the 7 Nov 2025 status change.

## 14. AWS Application Migration Service (MGN)

Source: [What is AWS Transform MGN?](https://docs.aws.amazon.com/mgn/latest/ug/what-is-mgn.html) · [General FAQ](https://docs.aws.amazon.com/mgn/latest/ug/General-Questions-FAQ.html) · [Launching a cutover instance](https://docs.aws.amazon.com/mgn/latest/ug/launch-cutover-gs.html)

(Diagram: [dr-05](diagrams/dr-05-drs-and-mgn.drawio.svg), bottom lane.)

- The **"AWS evolution" of CloudEndure Migration**, **replacing AWS Server Migration Service (SMS)**. `[Likely]` (course)
- **Lift-and-shift (rehost) solution which simplifies migrating applications to AWS.** `[Certain]`
- **Converts your physical, virtual and cloud-based servers to run natively on AWS.** `[Certain]` Docs: MGN "performs continuous block-level replication of your source servers and converts them for launch on AWS".
- **Supports a wide range of platforms, operating systems and databases.** `[Likely]`
- **Minimal downtime, reduced costs.** `[Certain]` Docs: "typically cutover windows of minutes".
- How it works: **AWS Replication Agent** on each source server → **replication servers** (lightweight EC2) in a **staging area subnet** → a **conversion server** makes the disks boot on AWS → launch **test instances**, then **cutover instances**. `[Certain]`
- **Renamed:** "AWS Application Migration Service has been renamed to **AWS Transform MGN**." `[Certain]`

> **Corrections to your notes (section 14)**
> - "simply migrating application" → simplify migrating applications; "Converts **you**" → **your**.
> - Added the slide's history (CloudEndure Migration, replaced SMS), how replication and cutover work, and the new name.

## 15. VMware Cloud on AWS

Source: [VMware Cloud on AWS (AWS page)](https://aws.amazon.com/vmware/vmwarecloudonaws/) · [TechTarget: VMware Cloud on AWS now sold exclusively by Broadcom (14 May 2024)](https://www.techtarget.com/news/VMware-Cloud-on-AWS-now-sold-exclusively-by-Broadcom/858971/) · [What is Amazon EVS?](https://docs.aws.amazon.com/evs/latest/userguide/what-is-evs.html)

- **Some customers use VMware Cloud to manage their on-premises data center.** `[Likely]` (course)
- **They want to extend the data center capacity to AWS, but keep using the VMware Cloud software.** `[Likely]`
- **…Enter VMware Cloud on AWS.** AWS: "a managed service that combines AWS secure global cloud infrastructure with VMware SDDC software". `[Certain]`
- **Use cases:** `[Likely]`
  - **Migrate your VMware vSphere-based workloads to AWS.**
  - **Run your production workloads across VMware vSphere-based private, public and hybrid cloud environments.**
  - **Have a disaster recovery strategy.**
- Slide: on-premises vCenter / vSphere-based environment ⇄ VMware Cloud on AWS (vSphere), which reaches AWS services: **EC2, S3, Direct Connect, FSx, RDS, Redshift**. `[Likely]`
- **Status (newer than the course):** "As of April 30, 2024 … VMware Cloud on AWS is no longer resold by AWS or its channel partners. The service will continue to be available through **Broadcom**." Existing customers keep it. `[Certain]`
- **Amazon Elastic VMware Service (EVS)** (newer): "deploy and run a **VMware Cloud Foundation (VCF)** environment directly on **EC2 bare metal instances** within Amazon VPC". `[Certain]`

> **Corrections to your notes (section 15)**
> - "VMware **cSphere**" (twice) → **vSphere**. "to **mange**" → manage. "**extent** the Data Center" → **extend**.
> - Added the Broadcom sales change and Amazon EVS.

## 16. Transferring a large amount of data into AWS

Source: course slides (v49) · [AWS Snowball Edge availability change](https://docs.aws.amazon.com/snowball/latest/developer-guide/snowball-edge-availability-change.html) · [What is AWS DataSync?](https://docs.aws.amazon.com/datasync/latest/userguide/what-is-datasync.html)

(Your notes stopped at this heading. Filled from the slide.)

![200 TB over a 100 Mbps line: internet / VPN 185 days, Direct Connect 1 Gbps 18.5 days, Snowball about 1 week; ongoing transfers with VPN / DX + DMS or DataSync](diagrams/dr-10-large-data-transfer.drawio.svg)

- **Example: transfer 200 TB of data to the cloud. We have a 100 Mbps internet connection.** `[Likely]` (course)
- **Over the internet / Site-to-Site VPN:**
  - **Immediate to set up.**
  - **Will take 200 (TB) × 1000 (GB) × 1000 (MB) × 8 (Mb) / 100 Mbps = 16,000,000 s = 185 days.** (arithmetic checked: 1.6 × 10⁷ s ÷ 86,400 = 185.2 days)
- **Over Direct Connect 1 Gbps:**
  - **Long for the one-time setup (over a month).** (lead time, see [sheet 21](21-vpc-networking.md#15-aws-direct-connect-dx))
  - **Will take 200 (TB) × 1000 (GB) × 8 (Gb) / 1 Gbps = 1,600,000 s = 18.5 days.**
- **Over Snowball:**
  - **Takes about 1 week for the end-to-end transfer.**
  - **Can be combined with DMS** (Snowball for the bulk load, then DMS CDC for the changes).
- **For on-going replication / transfers: Site-to-Site VPN or DX with DMS or DataSync.**
- **Newer than the course:** **Snowball Edge is closed to new customers since 7 Nov 2025** (existing customers keep it); Snowcone ended 12 Nov 2024, Snowmobile retired 2024. AWS points to **DataSync** (online), **AWS Data Transfer Terminal** (bring your own storage devices to an AWS location) or partner devices. `[Certain]` (details in [sheet 11](11-storage-extras.md))

> **Corrections to your notes (section 16)**
> - The heading was empty: the whole section is added from the slide.

## 17. SAA exam traps

1. **Pilot light vs warm standby:** pilot light = data replicated, **compute off**, can't take traffic until you act. Warm standby = everything running **small**, takes traffic at once.
2. **"RTO" vs "RPO" swap:** RPO looks **back** (data lost), RTO looks **forward** (downtime). "We can lose 15 minutes of data" is an **RPO**.
3. **Lowest cost that meets the RTO** is the answer, not the fastest. "RTO 24 h" → Backup & Restore, not Multi-Site.
4. **DMS needs a replication instance** (or Serverless), not "an EC2 you install DMS on". Multi-AZ for DMS protects the **replication instance**, not the source or target databases.
5. **SCT only for different engines.** Oracle → Oracle or PostgreSQL → RDS PostgreSQL: DMS alone.
6. **RDS MySQL → Aurora MySQL with minimal downtime** = Aurora read replica, promote when lag = 0. Snapshot = simpler, but downtime while you restore.
7. **External MySQL, large** = Percona XtraBackup → S3 (faster). mysqldump = slower, fine for small databases.
8. **DRS vs MGN:** DRS keeps servers **ready to recover** (and fails back). MGN **moves** them once (cutover). Same agent and staging area.
9. **AWS Backup Vault Lock "even root can't delete"** → **compliance mode**. Governance can be removed by privileged users.
10. **Discovery Agent vs agentless:** "running processes and network connections between systems" → **agent-based**. "VM inventory and performance (CPU, memory, disk)" → **agentless**.
11. **200 TB, 100 Mbps** → network takes ~185 days → **Snowball** (~1 week). Direct Connect takes **over a month** just to set up.
12. **Site-to-Site VPN** is the DR answer for **Direct Connect failing**, not a second DX (unless the question says "maximum resiliency").
13. **"Recover a failed EC2 automatically"** → CloudWatch alarm with the **recover** action (keeps instance ID, IPs, EBS).
14. **Aurora Global Database**: < 1 s replication, < 1 min promotion → the RPO/RTO-seconds database answer across Regions.

## Corrections to your notes (all in one place)

| # | Your note | Correct | Section |
|---|---|---|---|
| 1 | "Diaster Recovery Overview" | Disaster | [3](#3-disaster-recovery-overview-rpo-and-rto) |
| 2 | Backup and Restore: no bullets | filled: snapshots, S3 / Glacier lifecycle, Storage Gateway, Snowball; RPO hours, RTO ≤ 24 h | [4](#4-dr-strategies-backup-and-restore-pilot-light) |
| 3 | "A small version of the app os always running" | is | [4](#4-dr-strategies-backup-and-restore-pilot-light) |
| 4 | Pilot Light "very similar to Backup and Restore" | course wording; docs: pilot light keeps the **data layer live and replicated**, only compute is off | [4](#4-dr-strategies-backup-and-restore-pilot-light) |
| 5 | "aFull Production scale is running AWS and On-Premise" | Full production scale running **on** AWS and on-premises | [5](#5-dr-strategies-warm-standby-multi-site--hot-site) |
| 6 | "ElasticCache", "Recovery / Reboot EC2 … if alarm fail" | ElastiCache; Recover / reboot EC2 instances … if alarms fail | [6](#6-disaster-recovery-tips) |
| 7 | "RDS Replication" | RDS Replication (cross-Region) | [6](#6-disaster-recovery-tips) |
| 8 | Elastic Disaster Recovery (3 bullets) | added: formerly CloudEndure DR, agent, staging area, RPO seconds / RTO minutes, PIT snapshots, drills, failback | [7](#7-aws-elastic-disaster-recovery-drs) |
| 9 | "You must create an EC2 instance to perform the replication task" | a **DMS replication instance** (managed EC2), or **DMS Serverless** | [8](#8-dms-database-migration-service) |
| 10 | DMS sources / targets "SAP", "DB2", "Redis" | SAP ASE, IBM Db2 (LUW, z/OS), Redis OSS; lists grew (Google Cloud, Timestream, Db2 target) | [8](#8-dms-database-migration-service) |
| 11 | "synchronously stand replica" | synchronous **standby** replica; docs add performance overhead | [8](#8-dms-database-migration-service) |
| 12 | SCT (no status) | AWS recommends **DMS Schema Conversion**; SCT is "legacy" | [9](#9-aws-schema-conversion-tool-sct) |
| 13 | "file in Amazon S3", "promote it its own", "lah", "AWS_S3" | file **backup** in S3; promote it **as** its own; **lag**; **`aws_s3`** | [10](#10-rds--aurora-mysql-and-postgresql-migrations) |
| 14 | Amazon Linux 2 AMI as a VM | AL2 end of support **30 Jun 2026**; AL2023 images for KVM, VMware, Hyper-V | [11](#11-on-premises-strategy-with-aws) |
| 15 | "Transition to cloud Storage", "know as" | **cold** storage; known as | [12](#12-aws-backup-and-vault-lock) |
| 16 | AWS Backup "So many more" | EFS, FSx, Storage Gateway (slide) + Redshift, Timestream, EKS, VMware, on-prem… (docs) | [12](#12-aws-backup-and-vault-lock) |
| 17 | Vault Lock "even root cannot delete" | true in a locked vault; **governance** (removable by privileged users) vs **compliance** (immutable after ≥ 3-day grace time) | [12](#12-aws-backup-and-vault-lock) |
| 18 | Application Discovery Service, Migration Hub | **closed to new customers 7 Nov 2025**; AWS Transform instead | [13](#13-aws-application-discovery-service) |
| 19 | Agentless Discovery Connector | now called the **Agentless Collector** | [13](#13-aws-application-discovery-service) |
| 20 | Application Migration Service | renamed **AWS Transform MGN**; replaced SMS; evolution of CloudEndure Migration | [14](#14-aws-application-migration-service-mgn) |
| 21 | "VMware cSphere", "mange", "extent" | **vSphere**, manage, extend | [15](#15-vmware-cloud-on-aws) |
| 22 | VMware Cloud on AWS (no status) | AWS stopped reselling it **30 Apr 2024**: Broadcom sells it; newer AWS option **Amazon EVS** | [15](#15-vmware-cloud-on-aws) |
| 23 | "Transferring large amount of data into AWS": empty | filled: 185 days internet, 18.5 days DX, ~1 week Snowball, ongoing = VPN / DX + DMS or DataSync | [16](#16-transferring-a-large-amount-of-data-into-aws) |
| 24 | (Snowball as the answer) | Snowball Edge **closed to new customers 7 Nov 2025**; DataSync, Data Transfer Terminal, partners | [16](#16-transferring-a-large-amount-of-data-into-aws) |
| 25 | "Continuos" (×2) | Continuous | [7](#7-aws-elastic-disaster-recovery-drs), [8](#8-dms-database-migration-service) |

## Interview questions

**1. Your company wants DR for a 3-tier app on AWS. How do you choose the strategy?**
<details><summary>Answer</summary>

I start from the business: what RPO and RTO they can live with and what they'll pay. Backup & Restore if a day of downtime is OK (snapshots, AWS Backup with cross-Region copy, CloudFormation to rebuild). Pilot light if they need tens of minutes: database replicated to the DR Region (Aurora Global Database or a cross-Region read replica), app tier in templates, started on failover. Warm standby for minutes: a small Auto Scaling group already serving health checks, scaled up on failover. Active/active only when downtime costs more than running two full stacks. Then I test it: a DR plan that's never drilled doesn't work.
</details>

**2. Explain RPO and RTO with a real example.**
<details><summary>Answer</summary>

RPO is how much data you can lose, measured back from the disaster; RTO is how long you can be down, measured forward. Example: an RDS database with automated backups can be restored to a point in time a few minutes before the failure, so the RPO is minutes, but the RTO is the whole restore time (a new instance, plus pointing the app at it). If the business needs a lower RTO, you keep a read replica ready to promote, or move to pilot light / warm standby in another Region. Lower numbers always cost more.
</details>

**3. Pilot light vs warm standby: what's the difference in practice?**
<details><summary>Answer</summary>

Both keep the data replicated. Pilot light keeps compute off (or not deployed), so on failover you launch the app tier first; it can't take traffic until you do. Warm standby keeps a scaled-down but working copy that takes traffic immediately, and you scale it up. Warm standby costs more and recovers faster (minutes vs tens of minutes).
</details>

**4. How would you migrate a 2 TB on-prem MySQL to Aurora with minimal downtime?**
<details><summary>Answer</summary>

Bulk copy first, then sync changes. Percona XtraBackup to S3 and restore an Aurora MySQL cluster from it (much faster than mysqldump), then binlog replication or a DMS CDC task from the on-prem source to keep Aurora in sync. When lag is near zero, stop writes, let it catch up, switch the app's endpoint, done. If the source were RDS MySQL, I'd create an Aurora read replica and promote it at lag 0.
</details>

**5. What does DMS need, and what can go wrong?**
<details><summary>Answer</summary>

Source and target endpoints, network reachability from the replication instance (VPN / DX / peering, security groups), and a replication instance or DMS Serverless. For a different engine, convert the schema first with DMS Schema Conversion or SCT. Watch out for: CDC needs the source configured for it (binlog / archive logs), CDC is not real-time and has no latency SLA, LOB columns slow things down, and a failover during full load fails the task. I'd enable Multi-AZ for long CDC runs.
</details>

**6. Elastic Disaster Recovery vs Application Migration Service?**
<details><summary>Answer</summary>

Same engine: an agent does continuous block-level replication into a low-cost staging subnet. DRS keeps it going so you can recover in minutes with seconds of data loss, run drills, and fail back. MGN uses it once: test instances, then a cutover, and you decommission the source. DRS = insurance, MGN = moving house.
</details>

**7. How do you protect backups from ransomware or a rogue admin?**
<details><summary>Answer</summary>

AWS Backup with Vault Lock in compliance mode (after the grace time nobody, not even root or AWS, can delete or shorten retention), cross-account copies into a separate backup account (or a logically air-gapped vault shared via RAM), KMS keys the workload account can't delete, and SCPs that deny backup deletion. For S3 data, Object Lock compliance mode. And regular restore tests.
</details>

**8. You need to move 200 TB to AWS over a 100 Mbps line. What do you do?**
<details><summary>Answer</summary>

Do the math: 200 TB × 8 = 1.6 Pb ÷ 100 Mbps ≈ 16 million seconds ≈ 185 days. Too slow. Direct Connect 1 Gbps is 18.5 days but takes over a month to set up. The exam answer is Snowball (about a week end to end) plus DMS or DataSync for changes after. Today Snowball Edge is closed to new customers, so in practice I'd look at AWS Data Transfer Terminal (bring our own disks to an AWS site) or a partner device, then DataSync for the delta.
</details>

## From-memory drill

Say or type the answer before you open it.

**1. Define RPO and RTO. Which one is "how much data we lose"?**
<details><summary>Answer</summary>

RPO = maximum acceptable time after the last data recovery point (data loss). RTO = maximum acceptable delay between the interruption and restoration of service (downtime). "How much data we lose" = RPO.
</details>

**2. The four DR strategies in order, with docs RPO / RTO.**
<details><summary>Answer</summary>

Backup & Restore (RPO hours, RTO ≤ 24 h) → Pilot Light (minutes / tens of minutes) → Warm Standby (seconds / minutes) → Multi-Site active-active (near zero / potentially zero).
</details>

**3. What runs in the DR site for pilot light? For warm standby?**
<details><summary>Answer</summary>

Pilot light: the data layer (replicated, running); app servers switched off / not deployed; can't serve traffic without action. Warm standby: the full system at minimum size; serves traffic at once; scale up on failover.
</details>

**4. Five DR tip categories and one example each.**
<details><summary>Answer</summary>

Backup (EBS / RDS snapshots, S3 / Glacier lifecycle, CRR, Snowball / Storage Gateway). High availability (Route 53 DNS failover, RDS / ElastiCache Multi-AZ, EFS, S3, VPN as DX backup). Replication (RDS cross-Region, Aurora Global, on-prem → RDS, Storage Gateway). Automation (CloudFormation / Beanstalk, CloudWatch recover / reboot, Lambda). Chaos (Netflix Simian Army; AWS FIS).
</details>

**5. Elastic Disaster Recovery: former name, how it replicates, RPO / RTO, what "failback" means.**
<details><summary>Answer</summary>

CloudEndure Disaster Recovery. AWS Replication Agent → continuous block-level replication into a staging area subnet (low-cost EC2 + EBS). RPO seconds (sub-second typical), RTO minutes (5-20). Failback = return to the original source server once it's fixed.
</details>

**6. DMS: what do you create, the three task types, what Multi-AZ does.**
<details><summary>Answer</summary>

A replication instance (managed EC2) or DMS Serverless; endpoints; tasks. Full load, full load + CDC, CDC only. Multi-AZ = synchronous standby replication instance in another AZ that resumes tasks on failure (course: redundancy, no I/O freezes, fewer latency spikes; docs: some performance overhead).
</details>

**7. When do you NOT need SCT? What does AWS recommend instead of SCT now?**
<details><summary>Answer</summary>

Same engine (on-prem PostgreSQL → RDS PostgreSQL: RDS is the platform). AWS recommends DMS Schema Conversion; SCT is "legacy".
</details>

**8. Two ways RDS MySQL → Aurora MySQL; two ways external MySQL → Aurora MySQL; which is faster?**
<details><summary>Answer</summary>

RDS: snapshot restore, or Aurora read replica promoted at lag 0. External: Percona XtraBackup → S3 → Aurora (faster), or create Aurora + mysqldump (slower). DMS if both are running.
</details>

**9. External PostgreSQL → Aurora PostgreSQL?**
<details><summary>Answer</summary>

Backup to S3 and import with the `aws_s3` extension (`aws_s3.table_import_from_s3`), or DMS if both are running.
</details>

**10. AWS Backup plan: the four settings. Vault Lock: the two modes and the grace time.**
<details><summary>Answer</summary>

Frequency (hourly, 12 h, daily, weekly, monthly, cron; or continuous), backup window, transition to cold storage (then ≥ 90 days cold), retention period. Governance (privileged IAM users can remove) vs compliance (immutable after a grace time of at least 3 days / 72 h; not even root or AWS).
</details>

**11. Agentless vs agent-based discovery: what does each collect? Where do you see it? Status?**
<details><summary>Answer</summary>

Agentless (Agentless Discovery Connector / Collector): VM inventory, configuration, performance history (CPU, memory, disk). Agent: system config, performance, running processes, network connections between systems. Viewed in Migration Hub. Both Discovery Service and Migration Hub closed to new customers 7 Nov 2025 → AWS Transform.
</details>

**12. MGN: what it is, what it replaced, its new name.**
<details><summary>Answer</summary>

Lift-and-shift (rehost) of physical, virtual and cloud servers to run natively on AWS, minimal downtime. Evolution of CloudEndure Migration, replaced AWS SMS. Now "AWS Transform MGN".
</details>

**13. 200 TB over 100 Mbps: internet time, DX 1 Gbps time, Snowball time.**
<details><summary>Answer</summary>

185 days; 18.5 days (+ over a month to set up DX); about 1 week. Ongoing: VPN / DX + DMS or DataSync.
</details>

**14. VMware Cloud on AWS: three use cases and who sells it today.**
<details><summary>Answer</summary>

Migrate vSphere workloads to AWS; run production across vSphere-based private, public and hybrid clouds; DR. Sold by Broadcom only since 30 Apr 2024. AWS-native alternative: Amazon EVS.
</details>

## 30-second spoken answer

"Disaster recovery starts with two numbers: RPO, how much data we can lose, and RTO, how long we can be down. AWS gives four strategies that trade cost for speed: backup and restore, where nothing runs and you rebuild from snapshots (hours); pilot light, where the database is replicated but compute is off (tens of minutes); warm standby, a small working copy you scale up (minutes); and multi-site active-active (near zero). I use AWS Backup with Vault Lock and cross-account copies for the backups, Aurora Global Database or cross-Region replicas for data, Route 53 for failover, and Elastic Disaster Recovery when I need servers back in minutes at low cost. For migrations: Discovery to plan, MGN to rehost servers, DMS with full load plus CDC for databases, schema conversion when the engine changes, and Snowball-style offline transfer when the network math says months."
