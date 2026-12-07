# Security & Encryption cheat sheet: encryption in flight / at rest / client-side, AWS KMS (key types, pricing, rotation, key policies, multi-Region keys), S3 replication encryption, encrypted AMI sharing, SSM Parameter Store, AWS Secrets Manager, ACM, CloudHSM, WAF, Shield, Firewall Manager, GuardDuty, Inspector, Macie (course section "AWS Security & Encryption")

![Security & Encryption: encryption in flight, server-side at rest and client-side, and the eleven services of this section with one exam keyword each](diagrams/sec-01-encryption-landscape.drawio.svg)

**What you learned (course section "AWS Security & Encryption: KMS, SSM Parameter Store, CloudHSM, Shield, WAF"):** encryption in flight (TLS), server-side encryption at rest, client-side encryption, AWS KMS (symmetric and asymmetric keys, AWS owned / AWS managed / customer managed keys, pricing, rotation), KMS key policies and copying encrypted snapshots across Regions and accounts, KMS multi-Region keys with DynamoDB Global Tables and Global Aurora client-side encryption, S3 replication encryption, sharing an encrypted AMI, SSM Parameter Store (hierarchy, tiers, parameter policies), AWS Secrets Manager (rotation, multi-Region secrets), AWS Certificate Manager (public and imported certificates, ALB and API Gateway integration), CloudHSM, AWS WAF, AWS Shield, AWS Firewall Manager, DDoS best practices, Amazon GuardDuty, Amazon Inspector and Amazon Macie.

**Related sheets:** S3 encryption (SSE-S3, SSE-KMS, DSSE-KMS, SSE-C, bucket policies) is in [sheet 09 S3](09-s3.md); API Gateway endpoint types and Cognito in [sheet 14 Serverless](14-serverless.md); CloudTrail, Config and EventBridge in [sheet 18 Monitoring](18-monitoring-audit.md); key policies vs IAM in [sheet 19 Advanced Identity](19-advanced-identity.md). This page builds on them and does not repeat them.

> **How to use this page.** This page is built from **your own notes**. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation** and the course slides (v49); the "Source" line under each heading links the AWS pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box in that section, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Your notes had **empty headings** ("CloudHSM vs KMS" and "WAF vs. Firewall Manager vs. Shield") and **Macie was cut off** after one line; they are filled in from the slides and the docs. Start with [which service when](#1-which-service-when-exam-keywords), then do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 7 Dec 2026). `[Likely]` = in the course (slides v49), but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam, learn the course wording too: the question bank may still use it.

> **The uncomfortable part first.** This whole section is exam material: KMS, CloudHSM, ACM, Secrets Manager, WAF, Shield, Firewall Manager, GuardDuty, Inspector, Macie and Systems Manager are all on the SAA-C03 **in-scope list**. `[Certain]` (exam guide). Seven things in your notes are wrong, stale or missing:
> 1. **"Customer managed key: automatic & on-demand" hides the numbers the exam asks for.** Automatic rotation is **off by default**; when on, the period is **90 to 2,560 days (default 365)**; on-demand rotation is limited to **10 per key**. Each of the first two rotations adds **$1/month**, then the price is capped. `[Certain]`
> 2. **"Imported key: only manual rotation using alias" is out of date.** KMS now supports **on-demand rotation for keys with imported key material**; automatic rotation is still not possible for them. `[Certain]`
> 3. **"AWS managed key: free" is only half true.** Creating and storing it is free, but **API requests to AWS managed keys are charged** (beyond the 20,000-request free tier). `[Certain]`
> 4. **"FIPS 140-2 Level 3" is the old standard.** The current CloudHSM type **hsm2m.medium is FIPS 140-3 Level 3**; the old hsm1.medium (140-2) is being retired, and KMS HSMs are also **FIPS 140-3 Level 3**. `[Certain]`
> 5. **"Copying snapshots across regions with default key"** is misleading: KMS keys are **Regional**, so the copy is **re-encrypted with a key in the destination Region**. `[Certain]`
> 6. **GuardDuty "unusual internet traffic"** → the slide says **unusual internal traffic**, and **S3 data events are a protection plan (S3 Protection), not a foundational source**. `[Certain]`
> 7. **WAF now protects more than five resource types** (App Runner, Verified Access, Amplify…), and a web ACL is now called a **"protection pack"** in the console. Still **not NLB**. `[Certain]`

## Contents

1. [Which service when (exam keywords)](#1-which-service-when-exam-keywords)
2. [Comparison tables](#2-comparison-tables)
3. [Encryption 101: in flight, at rest, client-side](#3-encryption-101-in-flight-at-rest-client-side)
4. [AWS KMS: key types, pricing and rotation](#4-aws-kms-key-types-pricing-and-rotation)
5. [KMS key policies and copying snapshots](#5-kms-key-policies-and-copying-snapshots)
6. [KMS multi-Region keys and client-side encryption](#6-kms-multi-region-keys-and-client-side-encryption)
7. [S3 replication encryption considerations](#7-s3-replication-encryption-considerations)
8. [Sharing an AMI encrypted with KMS](#8-sharing-an-ami-encrypted-with-kms)
9. [SSM Parameter Store](#9-ssm-parameter-store)
10. [AWS Secrets Manager](#10-aws-secrets-manager)
11. [AWS Certificate Manager (ACM)](#11-aws-certificate-manager-acm)
12. [AWS CloudHSM](#12-aws-cloudhsm)
13. [AWS WAF](#13-aws-waf)
14. [AWS Shield and DDoS best practices](#14-aws-shield-and-ddos-best-practices)
15. [AWS Firewall Manager, and WAF vs Firewall Manager vs Shield](#15-aws-firewall-manager-and-waf-vs-firewall-manager-vs-shield)
16. [Amazon GuardDuty](#16-amazon-guardduty)
17. [Amazon Inspector](#17-amazon-inspector)
18. [Amazon Macie](#18-amazon-macie)
19. [SAA exam traps](#19-saa-exam-traps)
20. [Corrections to your notes (all in one place)](#corrections-to-your-notes-all-in-one-place)
21. [Interview questions](#interview-questions)
22. [From-memory drill](#from-memory-drill)
23. [30-second spoken answer](#30-second-spoken-answer)

---

## 1. Which service when (exam keywords)

Source: the sections below · [SAA-C03 in-scope services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-in-scope-services.html)

| The question says… | Answer |
|---|---|
| "Encrypt data at rest in an AWS service, AWS manages the keys, audit key use" | [KMS](#4-aws-kms-key-types-pricing-and-rotation) (CloudTrail logs every use) |
| "Encrypt more than 4 KB with KMS" | [Envelope encryption](#4-aws-kms-key-types-pricing-and-rotation): `GenerateDataKey`, encrypt locally (Encryption SDK) |
| "Users outside AWS must encrypt without calling the KMS API" | [Asymmetric KMS key](#kms-key-types) (download the public key) |
| "Rotate the KMS key every 90 days automatically" | [Customer managed key, rotation period 90 days](#automatic-key-rotation) |
| "Another account must use our KMS key / copy our encrypted snapshot" | [Key policy allows the other account](#5-kms-key-policies-and-copying-snapshots) + customer managed key |
| "Copy an encrypted EBS snapshot to another Region" | [Copy and re-encrypt with a key in the target Region](#5-kms-key-policies-and-copying-snapshots) |
| "Encrypt in one Region, decrypt in another with the same key, low latency" | [Multi-Region key](#6-kms-multi-region-keys-and-client-side-encryption) |
| "Protect specific fields so even DB admins can't read them, data in many Regions" | [Client-side encryption + multi-Region key](#6-kms-multi-region-keys-and-client-side-encryption) |
| "S3 replication doesn't copy SSE-KMS objects" | [Enable SSE-KMS replication + kms:Decrypt / kms:Encrypt on the role](#7-s3-replication-encryption-considerations) |
| "Share an encrypted AMI with another account" | [Launch permission + share the customer managed key](#8-sharing-an-ami-encrypted-with-kms) |
| "Store config and secrets in a hierarchy, cheap, versioned" | [SSM Parameter Store](#9-ssm-parameter-store) |
| "Parameter must expire / notify if not changed" | [Parameter policies (advanced tier)](#parameter-policies) |
| "Rotate RDS / Aurora passwords automatically every 30 days" | [Secrets Manager](#10-aws-secrets-manager) |
| "Same secret in several Regions for DR" | [Secrets Manager multi-Region secrets](#multi-region-secrets) |
| "Free HTTPS certificate that renews itself on ALB / CloudFront / API Gateway" | [ACM](#11-aws-certificate-manager-acm) |
| "Get warned before an imported certificate expires" | [ACM expiration events in EventBridge / Config rule](#acm-importing-public-certificates) |
| "Custom domain on an edge-optimized API" | [ACM certificate in us-east-1](#acm-integration-with-api-gateway) |
| "Dedicated, single-tenant HSM, we manage the keys, FIPS 140-3 Level 3" | [CloudHSM](#12-aws-cloudhsm) |
| "SSL/TLS offload, Oracle TDE, PKCS#11 / JCE" | [CloudHSM](#12-aws-cloudhsm) |
| "Block SQL injection / XSS / requests from a country at Layer 7" | [WAF](#13-aws-waf) |
| "Rate-limit requests per IP" | [WAF rate-based rule](#13-aws-waf) |
| "Fixed IP addresses + WAF" | [Global Accelerator in front of an ALB with WAF](#waf-fixed-ip-while-using-waf-with-a-load-balancer) |
| "Protect against DDoS, 24/7 response team, refund of scaling costs" | [Shield Advanced](#14-aws-shield-and-ddos-best-practices) |
| "Same WAF / security group rules in every account, also for new resources" | [Firewall Manager](#15-aws-firewall-manager-and-waf-vs-firewall-manager-vs-shield) |
| "Detect compromised instances, unusual API calls, crypto mining, no agents" | [GuardDuty](#16-amazon-guardduty) |
| "Scan EC2, ECR images and Lambda for CVEs" | [Inspector](#17-amazon-inspector) |
| "Find PII / credit card numbers in S3" | [Macie](#18-amazon-macie) |

## 2. Comparison tables

Source: the sections below. Facts are `[Certain]` from the AWS pages in those sections unless the cell says "course".

### 2a. KMS key types

| | AWS owned key | AWS managed key | Customer managed key | Customer managed, imported material |
|---|---|---|---|---|
| Example | SSE-S3, SSE-SQS, SSE-DDB (default) | `aws/rds`, `aws/ebs`, `aws/s3` | created in KMS | your own key material (BYOK) |
| Visible in your account | no | yes | yes | yes |
| Monthly price | free | free (creation + storage) | **$1** (prorated hourly) + $1 for each of the first two rotations | **$1** |
| API requests charged | no | **yes** | yes | yes |
| Key policy you control | no | no (view only) | **yes** | **yes** |
| Cross-account use | no | **no** | **yes** | yes |
| Rotation | AWS decides | automatic **every year**, can't change | **off by default**; automatic 90–2,560 days (default 365) + on demand (10 per key) | **no automatic**; on demand (newer) or manual via alias |

### 2b. Where secrets and keys go

| Need | Parameter Store | Secrets Manager | KMS | CloudHSM |
|---|---|---|---|---|
| Stores | config values + secrets (SecureString) | secrets (passwords, API keys) | keys only | keys only, in your HSM |
| Automatic rotation | no (policies only notify / expire) | **yes** (managed or Lambda) | key rotation | you manage |
| Multi-Region | no | **replica secrets** | multi-Region keys | cluster per Region |
| Price | standard free; advanced $0.05 / parameter / month | ≈ $0.40 / secret / month + $0.05 / 10,000 calls (pricing example) | $1 / key / month + $0.03 / 10,000 requests | per HSM hour (~$1.60 in us-east-1) |

### 2c. Security services: what each looks at

| Service | Looks at | Finds / does | Agents? |
|---|---|---|---|
| WAF | HTTP requests (Layer 7) | blocks SQLi, XSS, bad IPs, rate limits | no |
| Shield Standard / Advanced | network traffic (L3/L4; Advanced also L7 via WAF) | DDoS mitigation | no |
| Firewall Manager | your organization's accounts | applies WAF / Shield / SG / Network Firewall / DNS Firewall policies | no |
| GuardDuty | CloudTrail, VPC Flow Logs, DNS logs (+ protection plans) | threats: compromised instances, unusual API calls, crypto mining | no (Runtime Monitoring uses an agent) |
| Inspector | EC2, ECR images, Lambda | CVEs, network reachability | SSM agent or agentless (EBS snapshot) |
| Macie | S3 objects and bucket settings | sensitive data (PII), public buckets | no |

### 2d. Status changes newer than the course

| Item | Change | Source |
|---|---|---|
| KMS rotation | custom period **90–2,560 days** and **on-demand** rotation (April 2024); imported keys get **on-demand** rotation | [Enable automatic key rotation](https://docs.aws.amazon.com/kms/latest/developerguide/rotating-keys-enable.html) · [What's new](https://aws.amazon.com/about-aws/whats-new/2024/04/aws-kms-automatic-key-rotation/) · [KMS FAQ](https://aws.amazon.com/kms/faqs/?amp=&ep=sec&sec=spec_security) |
| KMS pricing | first and second rotation **each add $1/month**, then capped | [KMS pricing](https://aws.amazon.com/kms/pricing/) |
| FIPS | KMS HSMs and CloudHSM **hsm2m.medium: FIPS 140-3 Level 3**; hsm1.medium (140-2) certificate moved to the historical list 4 Jan 2026 | [CloudHSM compliance validation](https://docs.aws.amazon.com/cloudhsm/latest/userguide/fips-validation.html) |
| ACM | public certificates now valid **198 days**; renewal starts **45 days** before expiry (old 395-day certificates: 60 days) | [DNS renewal](https://docs.aws.amazon.com/acm/latest/userguide/dns-renewal-validation.html) |
| S3 | every new object encrypted by default (**5 Jan 2023**); **SSE-C replication** supported; **DSSE-KMS** | [Replicating encrypted objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-config-for-kms-objects.html) |
| WAF | web ACL renamed **protection pack**; also App Runner, Verified Access, Amplify, Bedrock AgentCore Gateway | [Associating protection](https://docs.aws.amazon.com/waf/latest/developerguide/web-acl-associating-aws-resource.html) |
| GuardDuty | many protection plans (S3, EKS, Runtime Monitoring, Malware Protection for EC2 / S3 / AWS Backup, RDS, Lambda, AI) + **Extended Threat Detection** | [Protection plans](https://docs.aws.amazon.com/guardduty/latest/ug/protection-plans-overview.html) |
| Inspector | EC2 **hybrid** scanning (SSM agent + agentless EBS snapshots), Lambda code scanning, Code Security | [Scan types](https://docs.aws.amazon.com/inspector/latest/user/scanning-resources.html) |

---

## 3. Encryption 101: in flight, at rest, client-side

Source: course slides (v49) · [S3 protecting data with encryption](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html)

`[Likely]` (course; general concepts)

### Encryption in flight (TLS / SSL)

- Data is **encrypted before sending** and **decrypted after receiving**.
- **TLS certificates** help with encryption (HTTPS).
- Encryption in flight ensures **no MITM (man-in-the-middle attack)** can happen.

### Server-side encryption at rest

- Data is encrypted **after being received** by the server.
- Data is **decrypted before being sent**.
- It is stored in an encrypted form thanks to a key (usually a **data key**).
- The encryption / decryption keys must be **managed somewhere**, and the server must have access to them (on AWS: KMS).

### Client-side encryption

- Data is **encrypted by the client** and **never decrypted by the server**.
- Data will be **decrypted by a receiving client**.
- The server **should not be able to decrypt** the data.
- Could leverage **envelope encryption**.

**Envelope encryption in one line** `[Certain]` ([KMS FAQ](https://aws.amazon.com/kms/faqs/?amp=&ep=sec&sec=spec_security)): KMS encrypts up to **4 KB** directly; for anything bigger you ask KMS for a **data key** (`GenerateDataKey`), encrypt the data locally with the plaintext data key, store the **encrypted** data key next to the data and throw the plaintext key away. "Data keys are not retained or managed by AWS KMS." The AWS Encryption SDK does all this for you.

> **Corrections to your notes (section 3)**
> - Added: envelope encryption explained (your notes only named it) and the 4 KB direct-encrypt limit.
> - Typos: recived → received; envryption → encryption; encreption → encryption; decrepted / reciving → decrypted / receiving; "being send" → **being sent**.

## 4. AWS KMS: key types, pricing and rotation

Source: [Enable automatic key rotation](https://docs.aws.amazon.com/kms/latest/developerguide/rotating-keys-enable.html) · [KMS pricing](https://aws.amazon.com/kms/pricing/) · [KMS FAQ](https://aws.amazon.com/kms/faqs/?amp=&ep=sec&sec=spec_security) · [Multi-Region keys](https://docs.aws.amazon.com/kms/latest/developerguide/multi-region-keys-overview.html) · course slides (v49)

![KMS: symmetric vs asymmetric keys, and the four key types with example, monthly price and rotation](diagrams/sec-02-kms-key-types.drawio.svg)

### AWS KMS (Key Management Service)

- Anytime you hear **"encryption"** for an AWS service, it's most likely **KMS**. `[Likely]` (course)
- AWS manages the encryption keys for us.
- Fully integrated with **IAM** for authorization (plus [key policies](#5-kms-key-policies-and-copying-snapshots)).
- Easy way to control access to your data.
- Able to **audit KMS key usage using CloudTrail**.
- Seamlessly integrated into most AWS services (EBS, S3, RDS, SSM…).
- **Never ever store your secrets in plaintext, especially in your code!**
  - KMS key encryption is also available through **API calls** (SDK, CLI).
  - Encrypted secrets can be stored in the code / environment variables.
- KMS keys are **Regional** (a key can't be used outside its Region, except [multi-Region keys](#6-kms-multi-region-keys-and-client-side-encryption)). `[Certain]`
- KMS HSMs are validated under **FIPS 140-3 Security Level 3**: "All AWS KMS keys… are automatically protected using HSMs that have been validated under FIPS 140-3 Security Level 3." `[Certain]`

### KMS key types

- **KMS Keys is the new name of KMS Customer Master Key (CMK).** `[Likely]` (course; the docs now say "KMS key")
- **Symmetric (AES-256 keys)**
  - Single encryption key that is used to **encrypt and decrypt**.
  - AWS services that are integrated with KMS use **symmetric** KMS keys.
  - You **never get access to the KMS key unencrypted** (you must call the KMS API to use it).
- **Asymmetric (RSA & ECC key pairs)**
  - **Public (encrypt) and private key (decrypt)** pair.
  - Used for **encrypt / decrypt**, or **sign / verify** operations.
  - The **public key is downloadable**, but you can't access the private key unencrypted.
  - Use case: encryption **outside of AWS** by users who **can't call the KMS API**.
  - Key specs `[Certain]` (FAQ): RSA 2048 / 3072 / 4096, ECC NIST P-256 / P-384 / P-521, ECC SECG P-256k1.
- **HMAC keys** (not in your notes) generate and verify message authentication codes. `[Certain]`

### Types of KMS keys and pricing

- **AWS owned keys (free):** SSE-S3, SSE-SQS, SSE-DDB… (the default key). `[Likely]` (course)
- **AWS managed key: free** (`aws/service-name`, example: `aws/rds` or `aws/ebs`). `[Certain]` with a catch: "You are not charged for… creation and storage of AWS managed or AWS owned KMS keys", **but** "you will be charged on any API request made to AWS-managed keys."
- **Customer managed keys created in KMS: $1 / month** (prorated hourly). `[Certain]`
- **Customer managed keys imported: $1 / month.** `[Likely]` (course; same per-key price)
- **+ pay for API calls to KMS ($0.03 / 10,000 calls)** for symmetric requests. `[Certain]` Asymmetric requests cost more (pricing example: **$0.15 per 10,000** ECC signing requests). **Free tier: 20,000 requests / month** across all Regions (not asymmetric or `GenerateDataKeyPair`). `[Certain]`
- **Rotation adds cost** `[Certain]`: "the first and second rotation of the key adds $1/month (prorated hourly)… capped at the second rotation, and any subsequent rotations will not be billed." So a rotated key costs at most **$3 / month**.

### Automatic key rotation

| Key type | Your note | Docs (7 Dec 2026) |
|---|---|---|
| AWS managed key | automatic every 1 year | **automatic every year**; "You cannot enable or disable rotation of AWS managed keys." `[Certain]` |
| Customer managed key | (must be enabled) automatic & on-demand | **disabled by default**; enable it with a period of **90–2,560 days, default 365**; plus **on-demand** rotation (`RotateKeyOnDemand`, lifetime limit of **10** per key). `[Certain]` |
| Imported key material | only manual rotation possible using alias | **no automatic** rotation; KMS "also supports rotation for imported keys using **on-demand rotation**"; manual rotation (new key + move the alias) still works. `[Certain]` |

Not automatically rotatable `[Certain]`: "asymmetric KMS keys, HMAC KMS keys, KMS keys with imported key material, or KMS keys in custom key stores. However, you can rotate them manually." Rotation keeps the **same key ID and ARN**; old key material is kept so old ciphertext still decrypts. `[Likely]`

### Copying snapshots across Regions

Your note said **"Copying snapshots across regions with default key"**. The slide shows: EBS volume and snapshot encrypted with **KMS key A** in eu-west-2 → copy to ap-southeast-2 → **KMS ReEncrypt with KMS key B** → snapshot and volume encrypted with key B. Because KMS keys are Regional, the copy **must** be encrypted with a key in the destination Region (that can be the default `aws/ebs` key **of the destination Region**, or a customer managed key there). See [sec-03](#5-kms-key-policies-and-copying-snapshots). `[Certain]` (keys are Regional) / `[Likely]` (diagram)

> **Corrections to your notes (section 4)**
> - Rotation details added: off by default, **90–2,560 days (default 365)**, on demand **max 10** per key; imported keys now support **on-demand** rotation.
> - "AWS managed key: free" → storage is free, **API requests are charged**.
> - Pricing added: +$1/month for each of the first two rotations, asymmetric request price, 20,000 free requests.
> - "with default key" → the copy is **re-encrypted with a key in the destination Region** (KMS keys are Regional).
> - Typos: here → **hear**; Managment → Management; Symmetrics → Symmetric; envryption → encryption; Decrept → Decrypt; "Coping" → **Copying**; "KMS unencrypted" → **KMS key unencrypted**.

## 5. KMS key policies and copying snapshots

Source: [Default key policy](https://docs.aws.amazon.com/kms/latest/developerguide/key-policy-default.html) · [Share the KMS key used to encrypt a shared EBS snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/share-kms-key.html) · course slides (v49)

![KMS key policies (default vs custom), copying a snapshot across Regions with ReEncrypt, and the five steps to copy an encrypted snapshot across accounts](diagrams/sec-03-kms-key-policies-snapshots.drawio.svg)

### KMS key policies

- Control access to KMS keys, **"similar" to S3 bucket policies**.
- **Difference: you cannot control access without them.** Every KMS key has a key policy, and "an AWS KMS key policy does not automatically give permission to the account or any of its identities." `[Certain]`
- **Default KMS key policy:**
  - Created if you don't provide a specific KMS key policy.
  - Complete access to the key to the **root user = entire AWS account**. In the docs this is the **"Enable IAM User Permissions"** statement: principal `arn:aws:iam::111122223333:root`, `"Action": "kms:*"`. It gives "the AWS account that owns the KMS key permission to use **IAM policies**" to allow access; without it, IAM policies alone can't give anyone access. `[Certain]`
- **Custom KMS key policy:**
  - Define **users, roles** that can access the KMS key.
  - Define **who can administer** the key.
  - Useful for **cross-account access** of your KMS key.

### Copying snapshots across accounts

1. Create a snapshot, **encrypted with your own KMS key (customer managed key)**.
2. **Attach a KMS key policy to authorize cross-account access.**
3. Share the encrypted snapshot.
4. (In target) Create a copy of the snapshot, encrypt it with a **CMK in your account**.
5. Create a volume from the snapshot.

What the target needs on the shared key `[Certain]` (EBS docs): `kms:DescribeKey`, `kms:CreateGrant`, `kms:GenerateDataKey`, `kms:GenerateDataKeyWithoutPlaintext`, `kms:ReEncrypt`, `kms:Decrypt` (key policy example uses `kms:ReEncrypt*` and `kms:GenerateDataKey*`). Tip: "do not allow full access to `kms:CreateGrant`", use the `kms:GrantIsForAWSResource` condition. **Why a customer managed key:** AWS managed keys "don't allow cross-account use" (S3 docs), so a snapshot encrypted with `aws/ebs` can't be used by another account. `[Certain]`

> **Corrections to your notes (section 5)**
> - Added: the default policy is the "Enable IAM User Permissions" statement; it is what lets IAM policies work for the key.
> - Added: the exact KMS permissions the target account needs, and why `aws/ebs` can't be shared.
> - Typos: Diffrence → Difference; "root use" → **root user**; Custome → Custom; USeful → Useful.

## 6. KMS multi-Region keys and client-side encryption

Source: [Multi-Region keys in AWS KMS](https://docs.aws.amazon.com/kms/latest/developerguide/multi-region-keys-overview.html) · [How multi-Region keys work](https://docs.aws.amazon.com/kms/latest/developerguide/mrk-how-it-works.html) · course slides (v49)

![Multi-Region keys: a primary in us-east-1 replicated to eu-west-2 and ap-southeast-2; what is the same and what is independent; use cases](diagrams/sec-04-kms-multi-region-keys.drawio.svg)

### KMS multi-Region keys

- A multi-Region key is **replicated to the Regions you choose** (your note said "all regions": not all, only where you create replicas). `[Certain]`
- **Identical KMS keys in different AWS Regions** that can be **used interchangeably**.
- Multi-Region keys have the **same key ID, key material, automatic rotation…** `[Certain]`: "Each set of related multi-Region keys has the same key material and key ID." Rotation is enabled on the **primary** only and "copies that setting to all of its replica keys."
- **Encrypt in one Region and decrypt in other Regions.**
- **No need to re-encrypt** or make cross-Region API calls.
- KMS multi-Region keys are **not global (primary + replicas)**. `[Certain]`: "Multi-Region keys are not global."
- Each multi-Region key is **managed independently**. `[Certain]`: the **key policy, grants, aliases, tags** and enabled state are independent properties.
- You **can't convert** an existing single-Region key into a multi-Region key. `[Certain]`
- Use cases: **global client-side encryption**, encryption on **Global DynamoDB**, **Global Aurora**. Docs add: disaster recovery, global data management, distributed signing, active-active applications. `[Certain]`
- AWS's advice `[Certain]`: "For most data security needs… standard AWS KMS single-Region keys" are the best fit; create a multi-Region key "only when you plan to replicate it."

![Client-side encryption with a multi-Region key: client encrypts with the primary key, data replicates as ciphertext, the client in the other Region decrypts with the local replica key](diagrams/sec-05-client-side-global-tables-aurora.drawio.svg)

### DynamoDB Global Tables and KMS multi-Region keys: client-side encryption

`[Likely]` (course)

- We can encrypt **specific attributes** client-side in our DynamoDB table using the **Amazon DynamoDB Encryption Client** (renamed **AWS Database Encryption SDK** for DynamoDB). `[Likely]`
- Combined with **Global Tables**, the client-side encrypted data is replicated to other Regions.
- If we use a **multi-Region key**, replicated in the same Region as the DynamoDB Global Table, then clients in these Regions can use **low-latency API calls to KMS in their Region** to decrypt the data client-side.
- Using client-side encryption we can **protect specific fields** and guarantee decryption only if the client has access to the KMS key (the course says "API key").

### Global Aurora and KMS multi-Region keys: client-side encryption

`[Likely]` (course)

- We can encrypt specific attributes client-side in our Aurora table using the **AWS Encryption SDK**.
- Combined with **Aurora Global Database** (your notes: "Aurora Global tables"), the client-side encrypted data is replicated to other Regions.
- If we are using a multi-Region key, replicated in the same Region as the Global Aurora DB, then clients in these Regions can use low-latency API calls to KMS in their Region to decrypt the data client-side.
- Using client-side encryption we can protect specific fields and guarantee decryption only if the client has access to the KMS key, **we can protect specific fields even from database admins**.

> **Corrections to your notes (section 6)**
> - "replicate to all region" → replicated **only to the Regions where you create replicas**.
> - Added: key policy / grants / aliases / tags are independent; rotation set on the primary; can't convert a single-Region key; AWS recommends single-Region keys unless you need replication.
> - Your Aurora line was missing words ("then client in these region to decrypt") → "clients in these Regions **can use low-latency API calls to KMS in their Region** to decrypt".
> - "Aurora Global tables" → **Aurora Global Database**.
> - Typos: diffrent → different; Multi-Reagion → Multi-Region; nedd → need; DynomoDB → DynamoDB; Amzon → Amazon; garantee → guarantee; encryptiuon → encryption; Enryption → Encryption; ecrypted → encrypted; Gloabl → Global.

## 7. S3 replication encryption considerations

Source: [Replicating encrypted objects](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-config-for-kms-objects.html) · [What does Amazon S3 replicate?](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication-what-is-isnot-replicated.html) · course slides (v49)

![S3 replication and encryption: unencrypted and SSE-S3 replicated by default, SSE-C replicated, SSE-KMS needs an opt-in with ReplicaKmsKeyID and kms:Decrypt / kms:Encrypt](diagrams/sec-06-s3-replication-encryption.drawio.svg)

- **Unencrypted objects and objects encrypted with SSE-S3 are replicated by default.** `[Certain]`
- Objects encrypted with **SSE-C (customer-provided key) can be replicated**. `[Certain]`: "S3 Replication supports objects that are encrypted with SSE-C"; new eligible objects automatically, existing ones with **Batch Replication**.
- For objects encrypted with **SSE-KMS**, you need to **enable the option** `[Certain]` (also **DSSE-KMS**): "By default, Amazon S3 doesn't replicate objects that are encrypted with SSE-KMS or DSSE-KMS."
  - Specify **which KMS key to encrypt the objects within the target bucket** (`ReplicaKmsKeyID`, a key in the **same Region as the destination bucket**). In the rule: `SourceSelectionCriteria` → `SseKmsEncryptedObjects` = `Enabled`. `[Certain]`
  - **Adapt the KMS key policy** for the target key.
  - An **IAM role with `kms:Decrypt` for the source KMS key and `kms:Encrypt` for the target KMS key**. `[Certain]` (+ `kms:GenerateDataKey` when plaintext objects go to an SSE-KMS default-encrypted bucket.)
  - You might get **KMS throttling errors** (HTTP 503: KMS requests per second exceed the quota), in which case you can ask for a **Service Quotas increase**. `[Certain]`
- **You can use multi-Region AWS KMS keys, but they are currently treated as independent keys by Amazon S3 (the object will still be decrypted and then encrypted).** `[Likely]` (course). The docs only say "Amazon S3 encrypts each replica with the related multi-Region key in the destination Region"; you still configure the replica key.
- Since **5 January 2023**, all new uploads are encrypted (at least SSE-S3). Unencrypted source objects take the destination bucket's default encryption. `[Certain]`
- **AWS managed keys can't be used cross-account**, so cross-account replication of SSE-KMS objects needs a customer managed key. `[Certain]`

> **Corrections to your notes (section 7)**
> - Added: DSSE-KMS needs the same opt-in; SSE-C existing objects need Batch Replication; the replica key must be in the destination Region; AWS managed keys can't do cross-account replication.
> - Multi-Region keys: course wording kept; the docs describe it as "encrypted with the related multi-Region key in the destination Region".
> - Typos: "vy default" → **by default**; gte → get; currenty → currently; amazon S3 → Amazon S3; missing closing `**` fixed.

## 8. Sharing an AMI encrypted with KMS

Source: [Share the KMS key used to encrypt a shared EBS snapshot](https://docs.aws.amazon.com/ebs/latest/userguide/share-kms-key.html) · course slides (v49)

![Sharing an encrypted AMI: launch permission for the target account, share KMS key A, target role needs DescribeKey / ReEncrypt / CreateGrant / Decrypt, optional re-encryption with key B](diagrams/sec-07-ami-sharing-kms.drawio.svg)

- The AMI in the source account is **encrypted with a KMS key from the source account**.
- Must **modify the image attribute** to add a **Launch Permission** which corresponds to the specified target AWS account.
- Must **share the KMS keys used to encrypt the snapshots** the AMI references with the target account / IAM role.
- The IAM role / user in the target account must have the permissions **`DescribeKey`, `ReEncrypt*`, `CreateGrant`, `Decrypt`**. `[Certain]`; the EBS docs also list `kms:GenerateDataKey*` / `GenerateDataKeyWithoutPlaintext`.
- When launching an EC2 instance from the AMI, **optionally the target account can specify a new KMS key in its own account to re-encrypt the volumes**.
- Exam extras: an AMI encrypted with **`aws/ebs` can't be shared** (AWS managed keys don't allow cross-account use) → copy it and re-encrypt with a customer managed key first. `[Certain]` An **encrypted AMI can't be made public**. `[Likely]`

> **Corrections to your notes (section 8)**
> - Added: `GenerateDataKey*` in the target permissions; `aws/ebs` can't be shared; encrypted AMIs can't be public.
> - Typos: refernces → references; optinally → optionally; encrypted → encrypt ("used to encrypted").

## 9. SSM Parameter Store

Source: [Parameter tiers](https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-advanced-parameters.html) · [Parameter policies](https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-store-policies.html) · [Parameter Store overview](https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html) · [Systems Manager pricing](https://aws.amazon.com/systems-manager/pricing/) · course slides (v49)

![SSM Parameter Store (hierarchy, policies, standard vs advanced tiers) vs AWS Secrets Manager (rotation, managed rotation, multi-Region secrets) and which one to pick](diagrams/sec-08-parameter-store-secrets-manager.drawio.svg)

- **Secure storage for configuration and secrets.**
- **Optional seamless encryption using KMS** (`SecureString` parameters). `[Certain]`
- Serverless, scalable, durable, easy SDK.
- **Version tracking** of configurations / secrets.
- Security through **IAM**.
- Notifications with **Amazon EventBridge**.
- Integration with **CloudFormation**.
- AWS publishes **public parameters**, for example the latest AMI IDs. `[Certain]`

### SSM Parameter Store hierarchy

```
/my-department/
    /my-app/
        /dev/
            /db-url/
            /db-password/
        /prod/
            /db-url/
            /db-password/
    /other-app/
/other-department/
```

`GetParametersByPath` reads a whole branch, so an app reads all of `/my-department/my-app/dev/` in one call and IAM can allow a path prefix. `[Likely]`

### Standard and advanced parameter tiers

| | Standard | Advanced |
|---|---|---|
| Total number of parameters allowed (per account and Region) | **10,000** | **100,000** |
| Maximum size of a parameter value | **4 KB** | **8 KB** |
| Parameter policies available | No | **Yes** |
| Share with other accounts | No | **Yes** `[Certain]` |
| Cost | no additional charge | charges apply |
| Storage pricing | free | **$0.05 per advanced parameter per month** (prorated hourly) `[Certain]` |
| API interactions, standard throughput | free | **$0.05 per 10,000** `[Certain]` |
| API interactions, higher throughput | $0.05 per 10,000 | $0.05 per 10,000 `[Certain]` |

`[Certain]` You **can't change an advanced parameter back to standard**. The default tier can be Standard, Advanced or **Intelligent-Tiering** (upgrades to advanced only when needed). "Tiers control parameter storage attributes, whereas throughput controls request rate."

### Parameter policies

- Allow to assign a **TTL** to a parameter (**expiration date**) to force updating or deleting sensitive data such as passwords.
- Can assign **multiple policies at a time** (maximum **10** per parameter). `[Certain]`
- **Advanced tier only.** `[Certain]`
- The three types `[Certain]`:
  - **Expiration**: "This policy **deletes** the parameter" at the timestamp.
  - **ExpirationNotification**: EventBridge event a number of days / hours **before** expiry.
  - **NoChangeNotification**: EventBridge event if the parameter has **not** been modified for a period.
- Enforced by "asynchronous, periodic scans". `[Certain]`

> **Corrections to your notes (section 9)**
> - Added: advanced parameters can be shared; can't go back to standard; Intelligent-Tiering; API interaction prices; the three policy types and the 10-policy limit (your notes only said "multiple").
> - Typos: Optinal → Optional; Severless → Serverless; "size if a" → **size of a**; Standerd → Standard; Advance → Advanced; multipal → multiple.

## 10. AWS Secrets Manager

Source: [Rotation schedules](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_schedule.html) · [Managed rotation](https://docs.aws.amazon.com/secretsmanager/latest/userguide/rotate-secrets_managed.html) · [Replicate secrets across Regions](https://docs.aws.amazon.com/secretsmanager/latest/userguide/replicate-secrets.html) · [Secrets Manager pricing](https://aws.amazon.com/secrets-manager/pricing/) · course slides (v49)

- **Newer service, meant for storing secrets.**
- Capability to **force rotation of secrets every X days**. `[Certain]`: "You can rotate a secret as often as every **four hours**"; maximum **999 days**; schedule with `rate()` or `cron()` (UTC), rotation windows start on the hour.
- **Automate generation of secrets on rotation (uses Lambda).** `[Certain]` for "all other types of secrets". For **managed rotation** "you don't use an AWS Lambda function": **RDS, Aurora, DocumentDB** master users, **Redshift** admin passwords, **Cognito** app client secrets, ECS Service Connect certificates, managed external secrets.
- Integration with **Amazon RDS** (MySQL, PostgreSQL, Aurora).
- Secrets are **encrypted using KMS** (default `aws/secretsmanager`). `[Certain]`
- **Mostly meant for RDS integration.** `[Likely]` (course)
- Price (pricing example): **$0.40 per secret per month + $0.05 per 10,000 API calls**; new versions from rotation are free. `[Certain]` (example figures on the pricing page)

### Multi-Region secrets

- **Replicate secrets across multiple AWS Regions.**
- Secrets Manager keeps **read replicas in sync with the primary secret** `[Certain]`: when the primary rotates, "the new secret value propagates to all of the associated replica secrets."
- Ability to **promote a read replica secret to a standalone secret**. `[Certain]` (not in your notes)
- Replica encryption key must be **in the replica Region**. `[Certain]`
- Use cases: **multi-Region apps, disaster recovery strategies, multi-Region DB**…

> **Corrections to your notes (section 10)**
> - Added: rotation every **4 hours to 999 days**; managed rotation needs no Lambda (RDS, Aurora, DocumentDB, Redshift, Cognito…); replica promotion; price.
> - Typos: Secret Manager → **Secrets Manager**; Capbility → Capability; PostgresSQL → PostgreSQL; multipal → multiple; Manger → Manager.

## 11. AWS Certificate Manager (ACM)

Source: [ACM EventBridge events](https://docs.aws.amazon.com/acm/latest/userguide/supported-events.html) · [Renewal for DNS-validated domains](https://docs.aws.amazon.com/acm/latest/userguide/dns-renewal-validation.html) · [API Gateway: certificates in ACM](https://docs.aws.amazon.com/apigateway/latest/developerguide/how-to-specify-certificate-for-custom-domain-name.html) · course slides (v49)

![ACM: HTTPS from users to ALB / CloudFront / API Gateway, public vs imported certificates, requesting a certificate, API Gateway endpoint types and where the certificate must live](diagrams/sec-09-acm-certificates.drawio.svg)

- Easily provision, manage, and deploy **TLS certificates**.
- Provide **in-flight encryption** for websites (HTTPS).
- Supports both **public and private** TLS certificates (private via AWS Private CA).
- **Free of charge for public TLS certificates.** `[Likely]` (course)
- **Automatic TLS certificate renewal.**
- Integration with (load TLS certificates on):
  - **Elastic Load Balancers** (CLB, ALB, NLB)
  - **CloudFront distributions**
  - **APIs on API Gateway**
- You can't install a free ACM public certificate directly on EC2 (it isn't exported). `[Likely]`

### ACM: requesting public certificates

1. List **domain names** to be included in the certificate:
   - Fully Qualified Domain Name (FQDN): `corp.example.com`
   - Wildcard domain: `*.example.com`
2. Select **validation method: DNS validation or email validation**.
   - **DNS validation is preferred** for automation purposes.
   - Email validation will send emails to contact addresses in the **WHOIS** database.
   - DNS validation will leverage a **CNAME record** in the DNS config (e.g. Route 53).
3. It will take a **few hours** to get verified.
4. The public certificate will be **enrolled for automatic renewal**.
   - Your note: "ACM automatically renews ACM-generated certificates **60 days** before expiry." **Docs now:** public certificates are valid **198 days** and ACM starts renewal **45 days** before expiry; only "previously issued certificates with a 395-day validity period renew 60 days before expiration". Renewal happens if the certificate is **in use** and the **CNAME is still in DNS**. `[Certain]`

### ACM: importing public certificates

- Option to **generate the certificate outside of ACM** and then **import** it.
- **No automatic renewal**; you must **import a new certificate before expiry**. `[Certain]`
- **ACM sends daily expiration events** starting **45 days** prior to expiration `[Certain]`: 45 days for **private / imported**, **30 days for public** certificates.
  - The number of days can be **configured** (`PutAccountConfiguration`). `[Certain]`
  - Events appear in **EventBridge** (detail-type "ACM Certificate Approaching Expiration"). `[Certain]`
- **AWS Config** has a managed rule named **`acm-certificate-expiration-check`** to check for expiring certificates (configurable number of days). `[Likely]` (rule name from the AWS Config managed rules list; your notes said "acm-certification-check")

### ACM: integration with ALB

The ALB has an **HTTPS listener** that uses the ACM certificate, and an HTTP listener rule that **redirects HTTP → HTTPS**; traffic to targets inside the VPC can stay HTTP. `[Likely]` (course diagram)

### API Gateway: endpoint types

- **Edge-optimized (default):** for global clients.
  - Requests are routed through the **CloudFront edge locations** (improves latency).
  - The API Gateway still lives in **only one Region**.
- **Regional:**
  - For clients within the **same Region**.
  - Could manually combine with **CloudFront** (more control over the caching strategies and the distribution).
- **Private:**
  - Can only be accessed from your **VPC** using an **interface VPC endpoint (ENI)**.
  - Use a **resource policy** to define access.

### ACM: integration with API Gateway

- Create a **Custom Domain Name** in API Gateway.
- **Edge-optimized (default):** for global clients.
  - Requests are routed through the CloudFront edge locations (improves latency).
  - The API Gateway still lives in only one Region.
  - **The TLS certificate must be in the same Region as CloudFront, in us-east-1.** `[Certain]`: "you must request or import the certificate in the US East (N. Virginia) – us-east-1 Region."
  - Then set up a **CNAME or (better) A-Alias** record in Route 53.
- **Regional:**
  - For clients within the same Region.
  - **The TLS certificate must be imported on API Gateway, in the same Region as the API stage.** `[Certain]`: "in the same Region as your API."
  - Then set up a CNAME or (better) A-Alias record in Route 53.

> **Corrections to your notes (section 11)**
> - Renewal: **60 days → 45 days** for today's 198-day certificates (60 days only for old 395-day ones).
> - Expiration events: **30 days** for public certificates, 45 days for private / imported.
> - Config rule name: `acm-certification-check` → **`acm-certificate-expiration-check`**.
> - "Integration with ALB" heading was empty: filled from the slide.
> - Typos: cetificates → certificates; Disctributions → Distributions; certifiacate → certificate; appering → appearing; Gatway → Gateway; Reginal → Regional; Cloud manually → **Could** manually; poilicy → policy; Custome → Custom; Reuest → Request; steup → set up; Certification → Certificate.

## 12. AWS CloudHSM

Source: [CloudHSM compliance validation](https://docs.aws.amazon.com/cloudhsm/latest/userguide/fips-validation.html) · [HSM types](https://docs.aws.amazon.com/cloudhsm/latest/userguide/hsm-types.html) · [CloudHSM FAQ](https://aws.amazon.com/cloudhsm/faqs/) · [AWS KMS or AWS CloudHSM (AWS blog)](https://aws.amazon.com/blogs/security/aws-kms-or-aws-cloudhsm-choose-the-right-key-management-solution/) · course slides (v49)

![CloudHSM cluster in your VPC across two AZs, who manages what, KMS custom key store, and the full KMS vs CloudHSM comparison table](diagrams/sec-10-cloudhsm-vs-kms.drawio.svg)

- **KMS** → AWS manages the **software** for encryption.
- **CloudHSM** → AWS provisions encryption **hardware**.
- **Dedicated hardware** (HSM = Hardware Security Module); single-tenant access. `[Certain]`
- You manage your own encryption keys **entirely** (not AWS). `[Certain]`: "AWS has no access to any keys or data inside your CloudHSM Cluster."
- HSM device is **tamper resistant**, **FIPS 140-2 Level 3** compliance (course). **Docs now:** **hsm2m.medium is FIPS 140-3 Level 3** (certificate #4703); the old hsm1.medium was FIPS 140-2 Level 3 and its certificate moved to the historical list on **4 Jan 2026** (migrate to hsm2m.medium). hsm2m clusters can also run in non-FIPS mode. `[Certain]`
- Supports both **symmetric** and **asymmetric** encryption (SSL/TLS keys).
- **No free tier** available; you pay per HSM per hour (~$1.60 in us-east-1, AWS blog). `[Certain]`
- Must use the **CloudHSM client software** (PKCS#11, JCE, OpenSSL, Microsoft KSP / CNG). `[Certain]`
- **Redshift** supports CloudHSM for database encryption and key management. `[Likely]` (course)
- **Good option to use with SSE-C encryption.** `[Likely]` (course)
- **IAM permissions:**
  - **CRUD an HSM cluster.**
- **CloudHSM software:**
  - **Manage the keys.**
  - **Manage the users** (crypto officer and crypto user roles). `[Certain]`
- CloudHSM clusters are spread across **Multi-AZ (HA)**. `[Certain]`: "at least two HSMs in two different Availability Zones for any production workload" (up to 28 HSMs per cluster).
- Great for **availability and durability**.

### Integration with AWS services

- Through **integration with AWS KMS**.
- Configure a **KMS custom key store with CloudHSM**: AWS services (EBS, S3, RDS…) use KMS as usual, but the key material lives in your CloudHSM cluster; key usage is logged in **CloudTrail**. `[Certain]`

### CloudHSM vs KMS

(Your heading was empty: filled from the slide table, updated with the docs.)

| Feature | AWS KMS | AWS CloudHSM |
|---|---|---|
| Tenancy | **Multi-tenant** (AWS managed HSMs, API endpoints) | **Single-tenant** (your HSMs, ENI in your VPC) `[Certain]` |
| Standard | FIPS 140-2 Level 3 (course) → **FIPS 140-3 Level 3** (docs) | FIPS 140-2 Level 3 (course) → **FIPS 140-3 Level 3** on hsm2m.medium (docs) |
| Master keys | AWS owned, AWS managed, customer managed KMS keys | customer managed only |
| Key types | symmetric, asymmetric, digital signing (+ HMAC) | symmetric, asymmetric, digital signing & hashing |
| Key accessibility | accessible in multiple AWS Regions (can't access keys outside the Region they're created in; multi-Region keys replicate) | deployed and managed in a VPC; can be shared across VPCs (VPC peering) |
| Cryptographic acceleration | none | SSL/TLS acceleration, Oracle TDE acceleration |
| Access & authentication | AWS IAM (+ key policies) | you create users and manage their permissions |
| High availability | AWS managed service | add multiple HSMs over different AZs |
| Audit capability | CloudTrail, CloudWatch | CloudTrail, CloudWatch, MFA support |
| Free tier | yes | no |
| Price | $1 / key / month + $0.03 / 10,000 requests | per HSM hour |

AWS blog (Jul 2026) `[Certain]`: "Choose AWS KMS for most use cases"; choose CloudHSM when you need PKCS#11 / JCE / OpenSSL / KSP integrations, legacy algorithms (3DES, AES-CTR…), or full control of the HSM. "Neither service allows AWS employees to access your key material."

> **Corrections to your notes (section 12)**
> - **FIPS 140-2 → FIPS 140-3 Level 3** for the current hsm2m.medium (and for KMS HSMs); hsm1.medium is being retired.
> - Empty "CloudHSM vs KMS" heading filled.
> - Added: 2 HSMs in 2 AZs recommended; crypto officer / user roles; per-hour price.
> - Typos: resisteance → resistant; tire → tier; GooD → Good; CURD → **CRUD**; Custome → Custom.

## 13. AWS WAF

Source: [Associating protection with an AWS resource](https://docs.aws.amazon.com/waf/latest/developerguide/web-acl-associating-aws-resource.html) · course slides (v49)

![AWS WAF: resources it can protect, web ACL rule types (IP sets, SQLi / XSS, rate-based, geo, managed rule groups), and fixed IPs with Global Accelerator in front of an ALB](diagrams/sec-11-waf.drawio.svg)

- Protects your web applications from **common web exploits (Layer 7)**.
- **Layer 7 is HTTP** (vs Layer 4 is TCP/UDP).
- Deploy on `[Certain]`:
  - **Application Load Balancer**
  - **API Gateway** (REST APIs)
  - **CloudFront**
  - **AppSync GraphQL API**
  - **Cognito user pool**
  - Newer (not in the course): **App Runner**, **AWS Verified Access**, **AWS Amplify**, **Amazon Bedrock AgentCore Gateway**.
- Define **Web ACL (Web Access Control List) rules** (console name now **"protection pack (web ACL)"**):
  - **IP set: up to 10,000 IP addresses**: use multiple rules for more IPs. `[Likely]` (course)
  - **HTTP headers, HTTP body, or URI strings**: protects from common attacks, **SQL injection** and **cross-site scripting (XSS)**.
  - **Size constraints, geo-match** (block countries).
  - **Rate-based rules** (to count occurrences of events), for **DDoS protection**.
- **Web ACLs are Regional, except for CloudFront** (global, in us-east-1). `[Certain]`
- A **rule group** is a **reusable set of rules** that you can add to a web ACL.
- `[Certain]` "You can associate each AWS resource with **only one** protection pack (web ACL)"; one web ACL can protect many resources.

### WAF: fixed IP while using WAF with a load balancer

- **WAF does not support the Network Load Balancer** (Layer 4). `[Certain]` (NLB is not in the list.)
- We can use **Global Accelerator for fixed IPs** and **WAF on the ALB**.

> **Corrections to your notes (section 13)**
> - Added: newer protected resources; one web ACL per resource; "protection pack" name; managed rule groups.
> - Typos: exploites → exploits; Gatway → Gateway; multipal → multiple; Protectes → Protects; attck → attack; containts → constraints; gro-match → **geo-match**; Reginol → Regional.

## 14. AWS Shield and DDoS best practices

Source: [Shield pricing](https://aws.amazon.com/shield/pricing/) · [Deciding whether to subscribe to Shield Advanced](https://docs.aws.amazon.com/waf/latest/developerguide/ddos-advanced-summary-deciding.html) · course slides (v49)

![AWS Shield Standard vs Advanced, AWS Firewall Manager policy types, WAF vs Firewall Manager vs Shield, and the DDoS best practices](diagrams/sec-12-shield-firewall-manager.drawio.svg)

### AWS Shield: protect from DDoS attacks

- **DDoS:** Distributed Denial of Service, many requests at the same time.
- **AWS Shield Standard:**
  - **Free** service that is **active for every AWS customer** ("No need to enable"). `[Certain]`
  - Provides protection from attacks such as **SYN/UDP floods, reflection attacks** and other **Layer 3 / Layer 4** attacks.
- **AWS Shield Advanced:**
  - Optional DDoS mitigation service (**$3,000 per month per organization**). `[Certain]`: "starting at $3,000/month with a **one-year commitment**", billed per payer account, "one subscription price covers all subscribed accounts" in the organization, **plus data transfer usage fees**.
  - Protects against **more sophisticated attacks** on:
    - **Amazon EC2** (Elastic IPs)
    - **Elastic Load Balancing**
    - **Amazon CloudFront**
    - **AWS Global Accelerator**
    - **Route 53**
  - **24/7 access to the AWS Shield Response Team (SRT)** (your notes: "DDoS response team (DRP)"; the older name was DRT). `[Certain]`
  - Protects against **higher fees during usage spikes due to DDoS** (DDoS cost protection). `[Certain]`
  - Shield Advanced **automatic application layer DDoS mitigation** automatically creates, evaluates and deploys **AWS WAF rules** to mitigate **Layer 7** attacks. `[Certain]`
  - WAF standard fees are **included** for Shield Advanced protected resources. `[Certain]`

### AWS best practices for DDoS resiliency

`[Likely]` (course, from the AWS DDoS best-practices whitepaper)

- **Edge location mitigation (BP1, BP3):** **CloudFront** (web delivery at the edge, protects from SYN floods, UDP reflection…), **Global Accelerator** (access your app from the edge, integrated with Shield, helpful if your backend isn't compatible with CloudFront), **Route 53** (DNS at the edge, DDoS protection).
- **Infrastructure layer defense (BP1, BP3, BP6):** protect EC2 against high traffic with Global Accelerator, Route 53, CloudFront, ELB; **EC2 Auto Scaling (BP7)** for flash crowds or DDoS; **ELB (BP6)** scales and spreads traffic.
- **Application layer defense (BP1, BP2):** CloudFront caches static content; **WAF** on CloudFront and ALB filters requests by signature; **WAF rate-based rules** block bad IPs automatically; **managed rules** block by IP reputation / anonymous IPs; CloudFront **geo blocking**; **Shield Advanced** automatic L7 mitigation.
- **Attack surface reduction (BP1, BP4, BP5, BP6):** hide backends (Lambda, EC2) behind CloudFront, API Gateway, ELB; **security groups and NACLs (BP5)** filter by IP at subnet / ENI level; **Elastic IPs are protected by Shield Advanced**; protect API endpoints (BP4): edge-optimized mode, or CloudFront + Regional mode (more DDoS control), **WAF + API Gateway** burst limits, header filtering, API keys.

> **Corrections to your notes (section 14)**
> - Added: 1-year commitment and data transfer fees; WAF included; DDoS best practices (not in your notes).
> - "DDoS response team (DRP)" → **Shield Response Team (SRT)**.
> - Typos: Shild → Shield; evry → every; Pritec → Protects; attck → attacks; Acceleartor → Accelerator.

## 15. AWS Firewall Manager, and WAF vs Firewall Manager vs Shield

Source: [Firewall Manager prerequisites](https://docs.aws.amazon.com/waf/latest/developerguide/fms-prereq.html) · [Creating a Firewall Manager policy](https://docs.aws.amazon.com/waf/latest/developerguide/create-policy.html) · course slides (v49)

### AWS Firewall Manager

- **Manage rules in all accounts of an AWS Organization.**
- **Security policy:** common set of security rules:
  - **WAF rules** (Application Load Balancer, API Gateway, CloudFront)
  - **AWS Shield Advanced** (ALB, CLB, NLB, Elastic IP, CloudFront)
  - **Security groups** for EC2, Application Load Balancer and ENI resources in a VPC (common, content audit and usage audit policies) `[Certain]`
  - **AWS Network Firewall** (VPC level)
  - **Amazon Route 53 Resolver DNS Firewall**
  - Newer: **network ACL** policies and **third-party firewalls** (Palo Alto Networks Cloud NGFW, Fortigate CNF). `[Certain]`
  - Policies are created at the **Region level** ("you must create separate Firewall Manager policies for each Region"; CloudFront = global). `[Certain]`
- **Rules are applied to new resources as they are created (good for compliance) across all and future accounts in your Organization.** `[Likely]` (course); docs: "Firewall Manager automatically evaluates any new accounts against your settings."
- **Prerequisites** `[Certain]`: AWS Organizations, a Firewall Manager **administrator account**, **AWS Config** enabled.

### WAF vs. Firewall Manager vs. Shield

(Your heading was empty: filled from the slide.) `[Likely]` (course)

- **WAF, Shield and Firewall Manager are used together** for comprehensive protection.
- **Define your web ACL rules in WAF.**
- For **granular protection** of your resources, **WAF alone** is the correct choice.
- If you want to **use AWS WAF across accounts**, accelerate WAF configuration, **automate the protection of new resources**, use **Firewall Manager with AWS WAF**.
- **Shield Advanced** adds additional features on top of AWS WAF, such as **dedicated support from the Shield Response Team (SRT)** and **advanced reporting**.
- If you're **prone to frequent DDoS attacks**, consider purchasing **Shield Advanced**.

| | AWS WAF | AWS Firewall Manager | AWS Shield Advanced |
|---|---|---|---|
| Job | Layer 7 rules on one resource | same rules in every account / Region | DDoS protection + SRT |
| Scope | one web ACL per resource | AWS Organization | protected resources |
| Pick it when | granular protection | many accounts, new resources protected automatically | frequent DDoS, need cost protection |

> **Corrections to your notes (section 15)**
> - Empty "WAF vs. Firewall Manager vs. Shield" heading filled.
> - Added: prerequisites; newer policy types (NACL, third-party); audit security group policies.
> - Typos: "Shield Advance" → **Shield Advanced**; "Network firewall" → **Network Firewall**; "Rule are" → **Rules are**.

## 16. Amazon GuardDuty

Source: [What is GuardDuty](https://docs.aws.amazon.com/guardduty/latest/ug/what-is-guardduty.html) · [Protection plans](https://docs.aws.amazon.com/guardduty/latest/ug/protection-plans-overview.html) · [Finding types](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_finding-types-active.html) · course slides (v49)

![GuardDuty: CloudTrail management events, VPC Flow Logs, DNS logs and protection plans in; findings out to EventBridge (Lambda, SNS) and Security Hub](diagrams/sec-13-guardduty.drawio.svg)

- **Intelligent threat discovery** to protect your AWS account.
- Uses **machine learning** algorithms, **anomaly detection**, **3rd-party data** (threat intelligence feeds: malicious IPs, domains, file hashes). `[Certain]`
- **One click to enable** (30-day free trial), **no need to install software**. `[Certain]`: "You don't need to enable anything else" (no flow logs or trail of your own needed).
- Input data includes:
  - **CloudTrail event logs**: unusual API calls, unauthorized deployments.
    - **CloudTrail management events**: create VPC subnet, create trail…
    - **CloudTrail S3 data events**: get object, list objects, delete object… (docs: part of the **S3 Protection** plan, not a foundational source). `[Certain]`
  - **VPC Flow Logs**: unusual **internal** traffic, unusual IP addresses.
  - **DNS logs**: compromised EC2 instances sending **encoded data within DNS queries**.
  - **Optional features (protection plans):** EKS audit logs, RDS & Aurora login activity, EBS volumes (malware), Lambda network activity, S3 data events… Docs list: **S3 Protection, EKS Protection, Runtime Monitoring, Malware Protection for EC2 / S3 / AWS Backup, RDS Protection, Lambda Protection, AI Protection**. `[Certain]`
- Can set up **EventBridge rules** to be notified in case of findings.
- EventBridge rules can target **AWS Lambda or SNS**.
- Findings also go to **Security Hub**. `[Certain]`
- Can protect against **cryptocurrency attacks** (has a dedicated "finding" for it, e.g. `CryptoCurrency:EC2/BitcoinTool.B`). `[Certain]`
- **Extended Threat Detection** (newer) correlates findings into attack sequences, on automatically at no extra cost. `[Certain]`
- Enable it **per Region** (findings are Regional). `[Likely]`

> **Corrections to your notes (section 16)**
> - "unusual internet traffic" → **unusual internal traffic** (slide wording).
> - S3 data events belong to the **S3 Protection** plan; full list of protection plans added; Security Hub, Extended Threat Detection, 30-day trial added.
> - Typos: GardDuty → **GuardDuty**; algorithums → algorithms; CloudTrial → CloudTrail; ununsual → unusual; Managment → Management; Farure → **Features**; "finding: → "finding".

## 17. Amazon Inspector

Source: [What is Amazon Inspector](https://docs.aws.amazon.com/inspector/latest/user/what-is-inspector.html) · [Scan types](https://docs.aws.amazon.com/inspector/latest/user/scanning-resources.html) · course slides (v49)

![Amazon Inspector (EC2, ECR images, Lambda; CVEs, network reachability, risk score) and Amazon Macie (S3 sensitive data → EventBridge), with which security service when](diagrams/sec-14-inspector-macie.drawio.svg)

- **Automated security assessments.**
- **For EC2 instances**
  - Leveraging the **AWS Systems Manager (SSM) agent**. Docs: EC2 scanning uses "the SSM agent installed on your instance **or** through Amazon **EBS snapshots**" (**hybrid** mode, both by default, so instances without the agent are still scanned). `[Certain]`
  - Analyze against **unintended network accessibility**.
  - Analyze the **running OS** against **known vulnerabilities**.
- **For container images pushed to Amazon ECR**
  - Assessment of container images **as they are pushed**.
- **For Lambda functions**
  - Identifies software vulnerabilities in **function code and package dependencies**.
  - Assessment of functions **as they are deployed**.
- **Reporting & integration with AWS Security Hub.**
- Send findings to **Amazon EventBridge**.

### What does Amazon Inspector evaluate?

- Remember: **only for EC2 instances, container images & Lambda functions** (plus the optional **Code Security** for repositories and IaC, newer). `[Certain]`
- **Continuous scanning** of the infrastructure, only when needed: rescans "when a new common vulnerabilities and exposures (CVE) that impacts the resource is published". `[Certain]`
- **Package vulnerabilities** (EC2, ECR & Lambda): database of **CVE**.
- **Network reachability** (EC2).
- A **risk score** is associated with all vulnerabilities for prioritization (the **Inspector score**: the NVD CVSS base score adjusted to your environment). `[Certain]`

> **Corrections to your notes (section 17)**
> - Added: agentless EBS-snapshot scanning (hybrid mode); rescans on new CVEs; Inspector score explained; Code Security.
> - Typos: "Container Images push" → **pushed**; Continuos → Continuous; "Event Bridge" → EventBridge.

## 18. Amazon Macie

Source: [What is Amazon Macie](https://docs.aws.amazon.com/macie/latest/user/what-is-macie.html) · [Macie findings in EventBridge](https://docs.aws.amazon.com/macie/latest/user/findings-monitor-events-eventbridge.html) · course slides (v49)

(Your notes stopped after "such as personally identifiable information (PII)" and ran into the next word; completed from the slide and the docs.)

- Amazon Macie is a **fully managed data security and data privacy service** that uses **machine learning and pattern matching** to discover and protect your **sensitive data in AWS**. `[Certain]`
- Macie helps **identify and alert you to sensitive data**, such as **personally identifiable information (PII)**; docs add **financial information and credentials**. `[Certain]`
- Flow (slide): **S3 buckets** → analyze → **Macie** (discover sensitive data, PII) → notify → **Amazon EventBridge** → integrations. `[Likely]`
- Works on **S3** (general purpose buckets): **automated sensitive data discovery** and **sensitive data discovery jobs**. `[Certain]`
- **Managed data identifiers** (built in) and **custom data identifiers** (a regex, optional keywords / proximity). `[Certain]`
- **Policy findings** too, for example "a bucket that becomes publicly accessible". `[Certain]`
- Findings go to **EventBridge** (kept **90 days** in Macie) and optionally **Security Hub**. `[Certain]`
- **30-day free trial** (does not include discovery jobs). `[Certain]`

> **Corrections to your notes (section 18)**
> - Section was cut off: completed (what it finds, S3 only, identifiers, policy findings, EventBridge / Security Hub, trial).
> - "AWS Macie" → **Amazon Macie**; typos: maching → matching; sencitive → sensitive.

## 19. SAA exam traps

1. **"Encryption" → KMS** unless the question says dedicated / single-tenant / you manage the HSM → **CloudHSM**.
2. **KMS keys are Regional.** Cross-Region copy of an encrypted snapshot / AMI = re-encrypt with a key in the target Region. Same key in many Regions = **multi-Region key** (not global; policies independent).
3. **AWS managed keys can't be shared cross-account.** Sharing snapshots, AMIs, cross-account S3 replication → **customer managed key** + key policy.
4. **Key policy is mandatory**; the default one lets IAM policies work. Cross-account = key policy **and** IAM policy.
5. **Customer managed key rotation is off by default** (90–2,560 days when on); AWS managed keys rotate yearly; imported keys never automatically.
6. **Encrypt > 4 KB** → envelope encryption (`GenerateDataKey`), not the Encrypt API.
7. **S3 replication:** SSE-KMS objects need the opt-in + `kms:Decrypt` (source) + `kms:Encrypt` (target); KMS throttling → quota increase.
8. **Rotation of DB passwords** → Secrets Manager (not Parameter Store). Parameter Store **policies** only expire / notify, and only on **advanced** parameters.
9. **ACM:** certificate for **CloudFront and edge-optimized API Gateway = us-east-1**; Regional API = same Region; imported certs don't renew.
10. **ACM can't put a free public cert on EC2**; use ALB / CloudFront in front.
11. **WAF is Layer 7** on ALB / API Gateway / CloudFront / AppSync / Cognito (not NLB). Need fixed IPs → Global Accelerator + ALB + WAF.
12. **Shield Standard is free and automatic**; Shield Advanced = $3,000/month/org, 1-year, SRT, cost protection, L7 auto mitigation.
13. **Firewall Manager needs Organizations + AWS Config** and applies to new accounts and resources.
14. **GuardDuty reads logs (no agents, no flow logs to enable)**; **Inspector scans for CVEs**; **Macie finds PII in S3**. They detect; remediation is EventBridge → Lambda.
15. **FIPS 140-3 Level 3** is the current answer for both CloudHSM (hsm2m) and KMS; older questions may still say 140-2.

## Corrections to your notes (all in one place)

1. **KMS rotation:** customer managed rotation **off by default**, **90–2,560 days (default 365)**, on demand **max 10**; imported keys now **on-demand** rotation; AWS managed yearly.
2. **KMS pricing:** AWS managed keys' API requests are charged; +$1/month for each of the first two rotations; asymmetric requests cost more; 20,000 free requests.
3. **Cross-Region snapshot copy:** re-encrypted with a key in the **destination** Region, not "the default key" of the source.
4. **Key policies:** default policy = "Enable IAM User Permissions"; AWS managed keys can't be used cross-account.
5. **Multi-Region keys:** replicated only where you choose (not "all regions"); policies independent; can't convert; AWS recommends single-Region by default; Aurora line was missing words.
6. **S3 replication:** DSSE-KMS same opt-in; SSE-C existing objects via Batch Replication; replica key in destination Region; missing `**` fixed.
7. **AMI sharing:** add `GenerateDataKey*`; `aws/ebs` AMIs can't be shared; encrypted AMIs can't be public.
8. **Parameter Store:** policy types (Expiration deletes; two notifications), max 10, advanced only; advanced can be shared, can't downgrade; API prices.
9. **Secrets Manager:** rotation every 4 hours to 999 days; managed rotation without Lambda; replica promotion; price.
10. **ACM:** renewal **45 days** before expiry for 198-day certs (60 only for old 395-day); public cert events start 30 days before; Config rule is `acm-certificate-expiration-check`; empty ALB heading filled.
11. **CloudHSM:** **FIPS 140-3 Level 3** (hsm2m.medium); hsm1 retiring; empty "CloudHSM vs KMS" filled; 2 HSMs in 2 AZs.
12. **WAF:** newer resource types; one web ACL per resource; "protection pack".
13. **Shield:** 1-year commitment + data transfer fees; SRT (not "DRP"); WAF included; DDoS best practices added.
14. **Firewall Manager:** prerequisites; NACL and third-party policies; empty "WAF vs Firewall Manager vs Shield" filled.
15. **GuardDuty:** "internet" → **internal** traffic; S3 data events = S3 Protection plan; protection plan list; Security Hub; Extended Threat Detection.
16. **Inspector:** agentless EBS snapshot scanning; Inspector score; Code Security.
17. **Macie:** completed (was cut off).
18. **Spelling (the rest):** recived → received; envryption → encryption; encreption → encryption; decrepted → decrypted; reciving → receiving; here → hear; Managment → Management; Symmetrics → Symmetric; Decrept → Decrypt; Coping → Copying; Diffrence → Difference; Custome → Custom; USeful → Useful; diffrent → different; Reagion → Region; nedd → need; DynomoDB → DynamoDB; Amzon → Amazon; garantee → guarantee; encryptiuon → encryption; Enryption → Encryption; ecrypted → encrypted; Gloabl → Global; vy → by; gte → get; currenty → currently; refernces → references; optinally → optionally; Optinal → Optional; Severless → Serverless; Standerd → Standard; Advance → Advanced; multipal → multiple; Secret Manager → Secrets Manager; Capbility → Capability; PostgresSQL → PostgreSQL; Manger → Manager; cetificates → certificates; Disctributions → Distributions; certifiacate → certificate; appering → appearing; Gatway → Gateway; Reginal / Reginol → Regional; poilicy → policy; Reuest → Request; steup → set up; resisteance → resistant; tire → tier; CURD → CRUD; exploites → exploits; Protectes → Protects; attck → attack; containts → constraints; gro-match → geo-match; Shild → Shield; evry → every; Pritec → Protects; Acceleartor → Accelerator; GardDuty → GuardDuty; algorithums → algorithms; CloudTrial → CloudTrail; ununsual → unusual; Farure → Features; Continuos → Continuous; maching → matching; sencitive → sensitive.

## Interview questions

**1. How do you keep database passwords out of your application code on AWS?**
<details><summary>Answer</summary>

I store them in **AWS Secrets Manager**, encrypted with a KMS key, and give the app's IAM role (EC2 instance profile, ECS task role or EKS pod identity) `secretsmanager:GetSecretValue` on that one secret only. For RDS / Aurora I turn on **managed rotation** (for example every 30 days), so nobody knows the password and there is no Lambda to maintain. Plain config like URLs and feature flags goes into **SSM Parameter Store** under a path such as `/team/app/prod/`. Nothing is in Git, env files or AMIs; CloudTrail shows who read the secret.
</details>

**2. A teammate needs to share an encrypted EBS snapshot with the DR account. It fails. Why, and how do you fix it?**
<details><summary>Answer</summary>

Most likely the snapshot is encrypted with the **AWS managed key `aws/ebs`**, which can't be used by another account. I copy the snapshot and re-encrypt it with a **customer managed key**, add the DR account to that key's **key policy** (`kms:Decrypt`, `kms:DescribeKey`, `kms:CreateGrant`, `kms:ReEncrypt*`, `kms:GenerateDataKey*`), and share the snapshot. In the DR account, the admin copies it again and encrypts it with their own key, so they no longer depend on ours. If the DR account is in another Region, the copy is re-encrypted with a key in that Region anyway, because KMS keys are Regional.
</details>

**3. KMS or CloudHSM: how do you choose?**
<details><summary>Answer</summary>

KMS by default: fully managed, multi-tenant but FIPS 140-3 Level 3 HSMs, integrated with almost every AWS service, IAM + key policies, CloudTrail, $1 per key per month. CloudHSM only when there's a hard requirement: a **single-tenant HSM that we control**, PKCS#11 / JCE / OpenSSL integration, SSL/TLS offload, Oracle TDE, or algorithms KMS doesn't offer. Then I run at least two HSMs in two AZs and manage the crypto users myself. If AWS services must use those keys, I connect the cluster as a **KMS custom key store**.
</details>

**4. Your public website on an ALB is getting a flood of requests and SQL injection attempts. What do you put in front?**
<details><summary>Answer</summary>

**CloudFront** in front of the ALB to absorb traffic at the edge and cache static content, with **AWS WAF** on the distribution (and/or the ALB): the AWS managed core rule set and SQL database rule group for SQLi / XSS, the IP reputation list, and a **rate-based rule** that blocks an IP above, say, 2,000 requests per 5 minutes. **Shield Standard** already covers L3/L4 floods for free. If attacks are frequent or the business needs cost protection and the Shield Response Team, I'd subscribe to **Shield Advanced** and turn on automatic L7 mitigation. With many accounts, **Firewall Manager** pushes the same WAF policy everywhere.
</details>

**5. How would you detect a compromised EC2 instance mining crypto?**
<details><summary>Answer</summary>

**GuardDuty**: it reads VPC Flow Logs, DNS logs and CloudTrail without agents and raises findings like `CryptoCurrency:EC2/BitcoinTool.B` when an instance talks to mining pools. An **EventBridge rule** on GuardDuty findings sends them to SNS for the on-call and to a Lambda that isolates the instance (swap its security group, snapshot the volume for forensics). Separately, **Inspector** keeps scanning for the CVEs that let attackers in, and Security Hub aggregates both.
</details>

**6. Your ACM certificate on CloudFront doesn't show up when you try to attach it. Why?**
<details><summary>Answer</summary>

CloudFront (and edge-optimized API Gateway) only use ACM certificates from **us-east-1**. The certificate was probably requested in the app's Region. I request (or import) it again in us-east-1 with DNS validation, then attach it and point Route 53 at the distribution with an alias record. For a Regional API or an ALB, the certificate must be in the same Region as the resource.
</details>

**7. You replicate an S3 bucket to another Region, but some objects never arrive. What do you check?**
<details><summary>Answer</summary>

Whether those objects are **SSE-KMS (or DSSE-KMS)**: they aren't replicated unless the rule enables `SseKmsEncryptedObjects` and sets a `ReplicaKmsKeyID` in the destination Region. The replication role then needs `kms:Decrypt` on the source key and `kms:Encrypt` on the destination key, and the destination key policy must allow the role. If it worked but slowed down, it's KMS throttling (503s): raise the KMS request quota. Also remember existing objects need Batch Replication.
</details>

## From-memory drill

Say or type the answer before you open it.

**1. Three places to encrypt and one line each.**
<details><summary>Answer</summary>

In flight: TLS, encrypted before sending, decrypted after receiving, stops MITM. At rest (server-side): server encrypts after receiving with a key it can access (KMS), decrypts before sending. Client-side: client encrypts, server never decrypts, receiving client decrypts (envelope encryption).
</details>

**2. Four KMS key types with price and rotation.**
<details><summary>Answer</summary>

AWS owned (SSE-S3, SSE-SQS, SSE-DDB): free, AWS rotates. AWS managed (aws/rds, aws/ebs): free storage, API calls charged, rotates every year. Customer managed: $1/month (+$1 for each of the first two rotations), rotation off by default, 90–2,560 days (default 365) + 10 on-demand. Imported: $1/month, no automatic rotation, on-demand or manual via alias. Requests $0.03 / 10,000.
</details>

**3. Symmetric vs asymmetric KMS keys: who uses which?**
<details><summary>Answer</summary>

Symmetric AES-256: one key, used by AWS services, never leaves KMS. Asymmetric RSA / ECC: public key downloadable for encrypt / verify outside AWS, private key stays in KMS; for users who can't call the KMS API, and for signing.
</details>

**4. What does the default key policy do?**
<details><summary>Answer</summary>

Gives the account root principal `kms:*`, which means IAM policies in the account can grant access to the key. Without a key policy (or without that statement) nobody can use the key, whatever IAM says.
</details>

**5. Five steps to copy an encrypted snapshot to another account.**
<details><summary>Answer</summary>

Snapshot with a customer managed key → key policy allows the target account → share the snapshot → target copies it and encrypts with its own key → create a volume.
</details>

**6. Multi-Region keys: what is the same, what is independent?**
<details><summary>Answer</summary>

Same: key ID, key material, rotation (set on primary). Independent: key policy, grants, aliases, tags, enabled state. Not global: primary + replicas. Can't convert a single-Region key. Use: client-side encryption with DynamoDB Global Tables / Global Aurora, DR.
</details>

**7. S3 replication: what replicates by default, and what does SSE-KMS need?**
<details><summary>Answer</summary>

Default: unencrypted, SSE-S3; SSE-C also supported. SSE-KMS / DSSE-KMS: enable the option, choose the target key (destination Region), adapt its key policy, role with kms:Decrypt (source) + kms:Encrypt (target); watch KMS throttling.
</details>

**8. Sharing an encrypted AMI: the four things.**
<details><summary>Answer</summary>

Launch permission for the target account; share the KMS key; target role needs DescribeKey, ReEncrypt*, CreateGrant, Decrypt; optionally re-encrypt the volumes with the target's own key at launch.
</details>

**9. Parameter Store standard vs advanced (5 rows) and the three policy types.**
<details><summary>Answer</summary>

10,000 vs 100,000 parameters; 4 KB vs 8 KB; policies no vs yes; free vs $0.05 / parameter / month; not shareable vs shareable. Policies: Expiration (deletes), ExpirationNotification, NoChangeNotification (EventBridge); max 10, advanced only.
</details>

**10. Secrets Manager: rotation limits, how rotation runs, multi-Region.**
<details><summary>Answer</summary>

Every 4 hours to 999 days. Managed rotation (no Lambda) for RDS, Aurora, DocumentDB, Redshift, Cognito; Lambda rotation for others. KMS-encrypted. Replicas in other Regions stay in sync and can be promoted to standalone.
</details>

**11. ACM: renewal timing, imported certs, API Gateway Region rules.**
<details><summary>Answer</summary>

ACM-issued public certs (198 days) renew from 45 days before expiry (old 395-day: 60). Imported: no renewal, daily EventBridge events from 45 days (public: 30), configurable; Config rule acm-certificate-expiration-check. Edge-optimized API / CloudFront → us-east-1; Regional API → same Region.
</details>

**12. CloudHSM in six facts.**
<details><summary>Answer</summary>

Dedicated single-tenant HSM; you manage keys and users (AWS can't see them); FIPS 140-3 Level 3 (hsm2m; course 140-2); symmetric + asymmetric; client software required, no free tier; multi-AZ cluster, KMS custom key store for AWS services.
</details>

**13. WAF: where it deploys, rule types, fixed-IP pattern.**
<details><summary>Answer</summary>

ALB, API Gateway, CloudFront, AppSync, Cognito (+ App Runner, Verified Access, Amplify). IP sets (10,000 IPs), headers / body / URI (SQLi, XSS), size, geo, rate-based, managed rule groups, rule groups. Not NLB → Global Accelerator + ALB + WAF. Regional except CloudFront.
</details>

**14. Shield Standard vs Advanced.**
<details><summary>Answer</summary>

Standard: free, automatic, L3/L4 (SYN/UDP floods, reflection). Advanced: $3,000/month per organization, 1-year; EC2 EIPs, ELB, CloudFront, Global Accelerator, Route 53; 24/7 SRT; cost protection; automatic L7 mitigation via WAF rules; WAF fees included.
</details>

**15. Firewall Manager: what policies, what prerequisites; WAF vs FMS vs Shield in one line each.**
<details><summary>Answer</summary>

WAF, Shield Advanced, security groups, Network Firewall, Route 53 Resolver DNS Firewall, NACLs, third-party firewalls; per Region; needs Organizations + admin account + AWS Config; applies to new resources / accounts. WAF = granular rules; FMS = across accounts + automatic for new resources; Shield Advanced = frequent DDoS + SRT.
</details>

**16. GuardDuty, Inspector, Macie: input, output, one keyword each.**
<details><summary>Answer</summary>

GuardDuty: CloudTrail management events, VPC Flow Logs, DNS logs (+ protection plans) → threat findings → EventBridge / Security Hub; "compromised / crypto mining". Inspector: EC2 (SSM agent or EBS snapshot), ECR images, Lambda → CVEs + network reachability with risk score; "vulnerabilities". Macie: S3 → PII findings → EventBridge; "sensitive data".
</details>

## 30-second spoken answer

"On AWS I encrypt in flight with TLS certificates from ACM on the load balancer or CloudFront, and at rest with KMS, which almost every service uses. I use customer managed keys when I need control: my own key policy, cross-account sharing of snapshots or AMIs, and automatic rotation, which is off by default and can be set from 90 days to about seven years. KMS keys are Regional, so cross-Region copies are re-encrypted, and multi-Region keys exist for client-side encryption on global tables. Secrets go to Secrets Manager with managed rotation for RDS, plain config to Parameter Store. If a dedicated HSM is mandatory, CloudHSM. At the edge, WAF filters Layer 7 attacks, Shield handles DDoS, and Firewall Manager pushes the rules to every account. For detection, GuardDuty finds threats from logs, Inspector finds CVEs on EC2, containers and Lambda, and Macie finds PII in S3, all feeding EventBridge and Security Hub."
