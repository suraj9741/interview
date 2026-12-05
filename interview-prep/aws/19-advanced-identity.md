# Advanced Identity cheat sheet: AWS Organizations, SCPs and RCPs, tag policies, IAM conditions, roles vs resource-based policies, permissions boundaries, policy evaluation, IAM Identity Center, Directory Service, Control Tower (course section "Advanced Identity in AWS")

![Advanced identity in AWS: Organizations for many accounts, IAM for one request, Identity Center / Directory Service / Control Tower for humans and governance](diagrams/idn-01-advanced-identity-landscape.drawio.svg)

**What you learned (course section "Advanced Identity in AWS"):** AWS Organizations (management and member accounts, OUs, consolidated billing), Service Control Policies (SCP) and the SCP hierarchy, tag policies, IAM conditions (`aws:SourceIp`, `aws:RequestedRegion`, `ec2:ResourceTag`, `aws:MultiFactorAuthPresent`, `aws:PrincipalOrgID`), IAM for S3, IAM roles vs resource-based policies (and EventBridge security), IAM permissions boundaries, IAM policy evaluation logic, AWS IAM Identity Center, Microsoft Active Directory and AWS Directory Service, and AWS Control Tower.

**Basics first:** users, groups, policy structure, roles, STS and the short policy evaluation flow are in [sheet 01 IAM](01-iam-cheat-sheet.md). This page builds on it and does not repeat it.

> **How to use this page.** This page is built from **your own notes**. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation** and the course slides (v49); the "Source" line under each heading links the AWS pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box in that section, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Your notes had **empty headings** ("Identity Center - Login Flow", "Identity Center", and "examples" under IAM Conditions); they are filled in from the slides and the docs. Start with [which service when](#1-which-service-when-exam-keywords), then do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 5 Dec 2026). `[Likely]` = in the course (slides v49), but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam, learn the course wording too: the question bank may still use it.

> **The uncomfortable part first.** Everything in this section is exam material: AWS Organizations, AWS Control Tower, AWS Directory Service, AWS IAM Identity Center, AWS RAM and IAM are all on the SAA-C03 **in-scope list**. `[Certain]` (exam guide, checked 5 Dec 2026). Six things in your notes are wrong or stale:
> 1. **`"NoIpAddress"` does not exist.** The operator is **`NotIpAddress`**. IAM has only `IpAddress` and `NotIpAddress`. As written, your policy would not do what you think. `[Certain]`
> 2. **Your policy evaluation answer for `ec2:DescribeInstances` is right ("Deny") for the wrong reason.** It is an **implicit** deny (nothing allows it), not the explicit `sqs:*` Deny, which only matches SQS actions. `[Certain]`
> 3. **SCPs are no longer the only Organizations "restrict" policy.** **Resource control policies (RCPs)** now cap what can be done **to resources** in member accounts, even by principals outside the organization. `[Certain]`
> 4. **SCPs affect the member account's root user, but not service-linked roles.** In an SCP **Allow** statement, `Resource` can only be `"*"` (specific ARNs only in Deny); `Condition` works in Allow and Deny. `[Certain]`
> 5. **Control Tower "guardrails" are now called "controls"**, and there are **three** behaviours, not two: preventive (SCPs **and RCPs**), detective (AWS Config rules) and **proactive** (CloudFormation hooks). `[Certain]`
> 6. **Simple AD is no longer open to new customers**, and IAM Identity Center does **not** support Simple AD as an identity source. `[Certain]`

## Contents

1. [Which service when (exam keywords)](#1-which-service-when-exam-keywords)
2. [Comparison tables](#2-comparison-tables)
3. [AWS Organizations](#3-aws-organizations)
4. [Service Control Policies (SCP) and resource control policies (RCP)](#4-service-control-policies-scp-and-resource-control-policies-rcp)
5. [AWS Organizations: tag policies](#5-aws-organizations-tag-policies)
6. [IAM conditions](#6-iam-conditions)
7. [IAM roles vs resource-based policies](#7-iam-roles-vs-resource-based-policies)
8. [IAM permissions boundaries](#8-iam-permissions-boundaries)
9. [IAM policy evaluation logic](#9-iam-policy-evaluation-logic)
10. [AWS IAM Identity Center](#10-aws-iam-identity-center)
11. [Microsoft Active Directory and AWS Directory Service](#11-microsoft-active-directory-and-aws-directory-service)
12. [AWS Control Tower](#12-aws-control-tower)
13. [SAA exam traps](#13-saa-exam-traps)
14. [Corrections to your notes (all in one place)](#corrections-to-your-notes-all-in-one-place)
15. [Interview questions](#interview-questions)
16. [From-memory drill](#from-memory-drill)
17. [30-second spoken answer](#30-second-spoken-answer)

---

## 1. Which service when (exam keywords)

Source: the sections below · [SAA-C03 in-scope services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-in-scope-services.html)

| The question says… | Answer |
|---|---|
| "Many accounts, one bill, volume discount, share Reserved Instances / Savings Plans" | [AWS Organizations, consolidated billing](#3-aws-organizations) |
| "Create accounts automatically from a script / pipeline" | [Organizations API (from the management account)](#3-aws-organizations) |
| "Stop every account in an OU from using a Region / service / leaving the org" | [SCP](#4-service-control-policies-scp-and-resource-control-policies-rcp) |
| "Nobody outside our organization may access our S3 / KMS / SQS, whatever the bucket policy says" | [RCP](#resource-control-policies-rcp-newer-than-the-course) (newer), or `aws:PrincipalOrgID` per resource policy |
| "Only accounts in our organization may read this bucket" | [Bucket policy + `aws:PrincipalOrgID`](#awsprincipalorgid) |
| "Standardize tag keys and values across accounts", "report non-compliant tags" | [Tag policy](#5-aws-organizations-tag-policies) |
| "Block creating a resource without a tag" | [SCP with `aws:RequestTag` / `aws:TagKeys`](#5-aws-organizations-tag-policies) (tag policies don't block untagged resources) |
| "Allow API calls only from the office IP range" | [`aws:SourceIp` + `NotIpAddress` Deny](#awssourceip) |
| "Deny everything outside eu-west-1" | [`aws:RequestedRegion`](#6-iam-conditions) |
| "Require MFA for this action" | [`aws:MultiFactorAuthPresent`](#6-iam-conditions) |
| "User in account A must read DynamoDB in A and write to S3 in B in one go" | [Resource-based policy (bucket policy)](#7-iam-roles-vs-resource-based-policies), not a role |
| "EventBridge rule can't invoke the target" | [Target permission: resource-based policy or IAM role](#amazon-eventbridge-security) |
| "Developers may create roles / users but must not escalate to admin" | [Permissions boundary](#8-iam-permissions-boundaries) |
| "Restrict one specific user, not the whole account" | [Permissions boundary](#8-iam-permissions-boundaries) (whole account = SCP) |
| "Is this action allowed?" (Deny + Allow in the same policy) | [Explicit Deny wins; no Allow = implicit deny](#9-iam-policy-evaluation-logic) |
| "Employees sign in once (AD / Okta) to many AWS accounts and SaaS apps" | [IAM Identity Center + permission sets](#10-aws-iam-identity-center) |
| "Access depends on the user's department / cost center attribute" | [Identity Center ABAC](#fine-grained-permissions-and-assignments) |
| "Microsoft AD in AWS, domain-join EC2, trust with on-prem AD, MFA" | [AWS Managed Microsoft AD](#11-microsoft-active-directory-and-aws-directory-service) |
| "Use the existing on-prem AD, store nothing in the cloud" | [AD Connector](#11-microsoft-active-directory-and-aws-directory-service) |
| "Cheap standalone AD-compatible directory, no on-prem" | [Simple AD](#11-microsoft-active-directory-and-aws-directory-service) (course answer; closed to new customers) |
| "Set up a secure multi-account environment with best practices in a few clicks" | [AWS Control Tower](#12-aws-control-tower) |
| "Ongoing governance: prevent / detect / check before provisioning" | [Control Tower controls](#aws-control-tower-controls-guardrails) |

## 2. Comparison tables

Source: the sections below. Facts are `[Certain]` from the AWS pages in those sections unless the cell says "course".

### 2a. Which policy grants, which only limits

| Policy type | Attached to | Grants? | Limits? | Applies to the management account? |
|---|---|---|---|---|
| Identity-based policy | user, group, role | **yes** | | yes |
| Resource-based policy | resource (S3 bucket, SQS queue, SNS topic, KMS key, Lambda…) | **yes** (also cross-account) | | yes |
| SCP | root / OU / account | no | max permissions of **users and roles** in member accounts | **no** |
| RCP | root / OU / account | no | max permissions on **resources** in member accounts | **no** |
| Permissions boundary | **one** user or role | no | max permissions of that entity | yes |
| Session policy | one role / federated session | no | that session | yes |
| Tag policy | root / OU / account | no | tag keys / values (only when `enforced_for`) | n/a (management policy, not authorization) |

### 2b. AWS Directory Service options

| | AWS Managed Microsoft AD | AD Connector | Simple AD |
|---|---|---|---|
| What it is | real Microsoft AD, managed by AWS | proxy / directory gateway to on-prem AD | Samba 4, AD-compatible |
| Users live in | AWS (and on-prem through trust) | on-premises AD | AWS |
| Trust with on-prem AD | **yes** | no (it forwards requests) | **no** |
| MFA | yes | yes (your RADIUS MFA) | **no** |
| Identity Center identity source | yes | yes | **no** |
| Status | available | available | **no longer open to new customers** |

### 2c. Status changes newer than the course

| Item | Change | Source |
|---|---|---|
| AWS Single Sign-On | renamed **AWS IAM Identity Center** on 26 July 2022 (course: "successor to AWS SSO") | [What is IAM Identity Center](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html) |
| Organizations policy types | **RCPs** added next to SCPs; many **declarative / management** policies (backup, tag, AI opt-out, EC2, S3, Security Hub, Inspector, Bedrock…) | [Managing policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies.html) |
| Control Tower | "guardrails" → **controls**; preventive now SCPs **and RCPs**; **proactive** controls (CloudFormation hooks) | [About controls](https://docs.aws.amazon.com/controltower/latest/controlreference/controls.html) |
| Tag policies | "required tag key" reporting mode (`report_required_tag_for`), wildcards, `ALL_SUPPORTED` | [Tag policy syntax](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_example-tag-policies.html) |
| Simple AD | **no longer open to new customers** | [Simple AD](https://docs.aws.amazon.com/directoryservice/latest/admin-guide/directory_simple_ad.html) |
| Identity Center | organization instance can be **replicated to more Regions** | [Identity Center instances](https://docs.aws.amazon.com/singlesignon/latest/userguide/identity-center-instances.html) |
| EventBridge targets | Lambda / SNS / SQS / API Gateway accept an **IAM role or** a resource-based policy | [IAM roles for targets](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-events-iam-roles.html) |

---

## 3. AWS Organizations

Source: [Terminology and concepts](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_getting-started_concepts.html) · [Consolidated billing](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/consolidated-billing.html) · [RI and Savings Plans discount sharing](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/ri-turn-off.html) · course slides (v49)

![Organization tree: root, management account, OUs (Dev, Prod with HR and Finance), member accounts; consolidated billing benefits; OU examples by business unit, environment and project](diagrams/idn-02-organizations-structure.drawio.svg)

### AWS Organizations basics

- Global service. `[Likely]` (course; the docs pages I read don't say "global")
- Allows you to manage multiple AWS accounts. `[Certain]`
- The main account is the **management account**. `[Certain]`
- Other accounts are **member accounts**. `[Certain]`
- A member account can only be part of **one** organization ("can belong to only one organization at a time"). `[Certain]`
- **Organizational units (OUs)** group accounts; the top of the tree is the **root**. Your hierarchy can be **five levels deep** below the root. `[Certain]` (not in your notes)
- **Consolidated billing** across all accounts: single payment method. `[Certain]`: the management account "pays the charges of all the member accounts". Detail: you get one bill per **seller of record** (SOR), so an organization with accounts under several sellers gets one bill per seller.
- Pricing benefits from **aggregated usage** (volume discount for EC2, S3…). `[Certain]`: "This shares the volume pricing discounts, Reserved Instance discounts, and Savings Plans."
- **Shared Reserved Instances and Savings Plans discounts across accounts.** `[Certain]` You can **turn off discount sharing** for individual member accounts. `[Certain]`
- An **API** is available to automate AWS account creation. `[Certain]`: member accounts are created from the management account (`CreateAccount` API; Control Tower's Account Factory builds on it).

### Organizational units: examples

`[Likely]` (course slide; OUs themselves are `[Certain]`)

| Strategy | Example OUs |
|---|---|
| **Business Unit** | Sales OU, Retail OU, Finance OU (each with its accounts) |
| **Environment Lifecycle** | Prod OU, Dev OU, Test OU |
| **Project-Based** | Project 1 OU, Project 2 OU, Project 3 OU |

### Advantages

`[Likely]` (course)

- **Multi Account vs One Account Multi VPC**: separate accounts give a hard security and billing boundary, separate service quotas and a smaller blast radius; many VPCs in one account share all of that.
- Use **tagging standards** for billing purposes.
- Enable **CloudTrail on all accounts**, send logs to a central S3 account (an organization trail does this; see [sheet 18](18-monitoring-audit.md#10-aws-cloudtrail)).
- Send **CloudWatch Logs** to a central logging account.
- Establish **cross-account roles** for admin purposes.

> **Corrections to your notes (section 3)**
> - Added: one bill per seller of record, discount sharing can be turned off per account, OUs up to five levels deep.
> - Typos: "mutipal" → **multiple**; "Other account are member accounts" → **Other accounts are member accounts**; "Member account can only" → **A member account can only**; "Savings plan" → **Savings Plans**.

## 4. Service Control Policies (SCP) and resource control policies (RCP)

Source: [SCPs](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) · [SCP evaluation](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_evaluation.html) · [SCP syntax](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_syntax.html) · [SCP examples](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_examples.html) · [RCPs](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps.html) · [Managing policies (quotas)](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies.html) · course slides (v49)

![SCP hierarchy example: root with FullAWSAccess, Sandbox OU denies S3, Account A also denies EC2, Test OU allows only EC2, management account unaffected](diagrams/idn-03-scp-hierarchy.drawio.svg)

### Security: Service Control Policies (SCP)

- IAM policies applied to **OUs or accounts** to restrict **users and roles**. `[Certain]` (they "use a similar syntax" to IAM permission policies)
- They **do not apply to the management account** (full admin power). `[Certain]`: "SCPs don't affect users or roles in the management account."
- Must have an **explicit allow** from the root through each OU in the direct path to the target account (does not allow anything by default, like IAM). `[Certain]`: "there must be an explicit Allow statement at every level from the root through each OU in the direct path" to the account.
- **A Deny at any level** applies to everything below it. `[Certain]`
- **SCPs never grant permissions.** Users and roles still need identity-based (or resource-based) policies; the SCP only sets the maximum. `[Certain]`
- **`FullAWSAccess`** (an AWS managed SCP that allows everything) is attached to **every root, OU and account when it is created**. That is why "nothing is allowed by default" doesn't bite: you remove `FullAWSAccess` only for an allow-list strategy. `[Certain]`
- **Member-account root user: affected.** "SCPs affect all users and roles in attached accounts, including the root user." `[Certain]`
- **Service-linked roles: not affected.** `[Certain]`
- **Two strategies** (course slide "Blocklist and Allowlist strategies"):
  - **Deny list (block list):** keep `FullAWSAccess`, add SCPs with `Deny` for what you forbid. Default, easy to maintain.
  - **Allow list:** remove `FullAWSAccess`, attach SCPs that `Allow` only the listed services. Stricter, more work.
- **Syntax limits** `[Certain]`: `Condition` is supported in Allow and Deny; in an **Allow** statement `Resource` can only be `"*"` (specific ARNs only in Deny); `Principal` / `NotPrincipal` are not supported (the SCP applies to every principal in the account).
- **Quotas** `[Certain]`: up to **10 SCPs** per root, OU or account; max size **10,240 characters**.

### SCP hierarchy (course example)

| Where | SCPs attached | Result |
|---|---|---|
| **Management Account** | Deny Athena (ignored) | **Can do anything** (no SCP applies) |
| **Account A** (Sandbox OU) | FullAWSAccess + Deny EC2; Sandbox OU: FullAWSAccess + Deny S3 | Can do anything **except S3** (explicit Deny from Sandbox OU) and **except EC2** (explicit Deny) |
| **Account B & C** (Sandbox OU) | FullAWSAccess | Can do anything **except S3** (explicitly denied from Sandbox OU) |
| **Account D** (Test OU in Workloads OU) | Test OU: Allow EC2 only | **Can access EC2** (and nothing else: no other Allow at the Test OU level) |
| **Prod OU & Account E & F** | FullAWSAccess | **Can do anything** |

### SCP example explained: deny leaving the organization and restrict Regions

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyLeaveOrg",
      "Effect": "Deny",
      "Action": "organizations:LeaveOrganization",
      "Resource": "*"
    },
    {
      "Sid": "DenyOutsideAllowedRegions",
      "Effect": "Deny",
      "NotAction": ["iam:*", "organizations:*", "sts:*", "cloudfront:*", "route53:*", "support:*"],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": { "aws:RequestedRegion": ["eu-west-1", "us-east-1"] }
      }
    }
  ]
}
```

How to read it, key by key `[Certain]` (pattern from the SCP examples page; the exact service list there is longer):

| Key | Meaning | Without it / with it |
|---|---|---|
| `Version` | Policy language version. `2012-10-17` is the current one (`2008-10-17` must not be used for new policies). | Without it, newer features such as policy variables are not available. |
| `Sid` | A label for the statement. | No effect on access; only helps you read logs and diffs. |
| `Effect: Deny` | This is a deny-list SCP. | With `Allow`, it would only set a ceiling, never block on its own. |
| `Action: organizations:LeaveOrganization` | The one API it blocks. | Without statement 1, a member account admin could take the account out of your organization (and out of every SCP). |
| `NotAction` | "Every action **except** these". Global services (IAM, STS, CloudFront, Route 53, Support) are excluded because their calls are served from `us-east-1` or have no Region. | With `Action: "*"` instead, the Region rule would also break IAM and STS calls → you lock yourself out. |
| `Resource: "*"` | All resources. In a Deny you could list ARNs; in an SCP Allow only `*` is allowed. | |
| `Condition` + `StringNotEquals` + `aws:RequestedRegion` | Matches when the API call targets a Region **not** in the list. | Without the condition, statement 2 would deny all non-global actions everywhere. |

Result: every user and role in the attached OU (including the member account's root user) can use only eu-west-1 and us-east-1, and can't leave the organization. The management account is untouched.

### Resource control policies (RCP) (newer than the course)

- RCPs set the **maximum permissions on resources** in member accounts, also for identities **outside** your organization. "No permissions are granted by an RCP." `[Certain]`
- RCPs **don't affect resources in the management account**; service-linked roles are exempt. `[Certain]`
- `RCPFullAWSAccess` is attached automatically to the root, every OU and every account when you enable RCPs, and you can't detach it. `[Certain]`
- Supported services include **S3, STS, KMS, SQS, Secrets Manager**, DynamoDB, ECR, EFS, CloudWatch Logs, Cognito and many more (the list keeps growing). `[Certain]`
- Quotas: up to **5 RCPs** per root, OU or account; max **5,120 characters**. `[Certain]`
- Typical use: a **data perimeter**, for example "no principal outside `o-xxxxxxxxxx` can read any S3 bucket in these accounts", without editing every bucket policy.

> **Corrections to your notes (section 4)**
> - Added: member-account root user **is** affected, service-linked roles are **not**; `FullAWSAccess` attached by default; deny list vs allow list; Allow statements only `Resource: "*"`; 10 SCPs / 10,240 characters per target; **RCPs** exist (5 per target).
> - Account D (from the slide) was missing: it can access EC2 only.
> - Typos: "Managment" → **Management**; "anaything" → **anything**; "Execept" → **Except**.

## 5. AWS Organizations: tag policies

Source: [Tag policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_tag-policies.html) · [Enforce tagging consistency](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_tag-policies-enforcement.html) · [Tag policy syntax and examples](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_example-tag-policies.html) · course slides (v49)

![Tag policy JSON with tag key capitalization, allowed values and enforced_for; what it does and doesn't do](diagrams/idn-04-tag-policies.drawio.svg)

- Helps you **standardize tags** across resources in an AWS Organization. `[Certain]`: "standardize the tags attached to the AWS resources in your organization's accounts."
- Ensure consistent tags, audit tagged resources, maintain proper resource categorization… `[Likely]` (course)
- You define **tag keys** (including their capitalization) and their **allowed values**. `[Certain]` If no value is listed for a key, any value (or none) is compliant. `[Certain]`
- Helps with AWS **Cost Allocation Tags** and **Attribute-based Access Control** (ABAC). `[Certain]`: "Tagging consistency is critical for both cost tracking accuracy and attribute-based access control (ABAC)."
- **Prevent any non-compliant tagging operations** on specified services and resources (**has no effect on resources without tags**). `[Certain]`: the `enforced_for` option "indicates whether to prevent any noncompliant tagging operations on specified services and resources", and "Basic compliance rules do not enforce tag compliance on resources that are created without tags."
- Generate a **report** that lists all tagged / non-compliant resources. `[Certain]` (Resource Groups; from the management account you see every account)
- Use **EventBridge** to monitor non-compliant tags. `[Likely]` (course; the tag-policy pages I read don't mention EventBridge)

### Tag policy example explained

```json
{
  "tags": {
    "costcenter": {
      "tag_key":   { "@@assign": "CostCenter" },
      "tag_value": { "@@assign": ["100", "200"] },
      "enforced_for": { "@@assign": ["ec2:instance"] }
    }
  }
}
```

| Key | Meaning | Without it / with it |
|---|---|---|
| `tags.costcenter` | The policy entry for one tag (lower-case name used to merge policies). | |
| `tag_key` + `@@assign` | The required **capitalization**: `CostCenter`. `@@assign` is an inheritance operator: this value overrides what a parent OU set. | Without it, the lower-case `costcenter` is the compliant spelling. |
| `tag_value` | Allowed values: only `100` or `200`. | Without it, any value (even empty) is compliant. |
| `enforced_for` | For EC2 instances, a `CreateTags` / `TagResource` call with a non-compliant value **fails**. | Without it, the policy only **reports** non-compliance; nothing is blocked. |

**What it can't do:** stop someone creating an instance with **no** `CostCenter` tag. For that, use an **SCP** with a `Null` / `aws:RequestTag/CostCenter` condition, or the newer "required tag key" reporting mode (`report_required_tag_for`) enforced in CloudFormation, Terraform or Pulumi. `[Certain]`

> **Corrections to your notes (section 5)**
> - "Has no effect on resources without tags" is right: enforcement doesn't stop missing tags (use an SCP or IaC checks).
> - EventBridge monitoring is course wording; I didn't find it in the tag-policy docs.
> - Typos: "genrate" → **generate**; "list" → **lists**.

## 6. IAM conditions

Source: [Condition operators](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_condition_operators.html) · [Global condition keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html) · [Example: deny access based on source IP](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_examples_aws_deny-ip.html) · course slides (v49)

![Five condition keys with their operators (aws:SourceIp, aws:RequestedRegion, ec2:ResourceTag, aws:MultiFactorAuthPresent, aws:PrincipalOrgID) and IAM for S3 bucket vs object ARNs](diagrams/idn-05-iam-conditions.drawio.svg)

The basic condition table is in [sheet 01 section 4.2](01-iam-cheat-sheet.md#42-useful-conditions-exam). Your "examples" heading was empty; the course slides show these four (plus `aws:PrincipalOrgID` below):

| Condition key | What it restricts | Operator used |
|---|---|---|
| `aws:SourceIp` | the **client IP** from which the API calls are made | `IpAddress` / `NotIpAddress` |
| `aws:RequestedRegion` | the **Region** the API calls are made to | `StringEquals` / `StringNotEquals` |
| `ec2:ResourceTag/<key>` | based on the **tags** of the EC2 resource | `StringEquals` |
| `aws:MultiFactorAuthPresent` | to **force MFA** | `Bool` (often `BoolIfExists`) |

### aws:SourceIp

**`aws:SourceIp` restricts the client IP from which the API calls are being made.** `[Certain]`: "Use this key to compare the requester's IP address with the IP address that you specify in the policy." It "can only be used for **public** IP address ranges", and it is not the client's IP when the request comes through a **VPC endpoint** (then use `aws:VpcSourceIp` / `aws:SourceVpce`). `[Certain]`

Your policy, corrected (`NoIpAddress` → `NotIpAddress`), as on the AWS example page:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Deny",
            "Action": "*",
            "Resource": "*",
            "Condition": {
                "NotIpAddress": {
                    "aws:SourceIp": ["192.0.2.0/24", "203.0.113.0/24"]
                }
            }
        }
    ]
}
```

Line by line:

| Key | Meaning | Without it / with it |
|---|---|---|
| `"Version": "2012-10-17"` | current policy language | |
| `"Effect": "Deny"` | this statement blocks; it grants nothing | The user still needs another policy that **allows** the actions. |
| `"Action": "*"`, `"Resource": "*"` | every action on every resource | |
| `"Condition"` | the Deny applies **only when** the condition is true | Without the condition: deny **everything, always** → user can do nothing. |
| `NotIpAddress` | true when the caller's IP is **not** in the list | With `IpAddress` instead: you would deny the office and allow the rest of the internet (the opposite). With the typo `NoIpAddress`: not a valid operator. |
| `"aws:SourceIp": [...]` | the two allowed CIDR ranges (OR between them) | |

Net effect: "deny every call unless it comes from 192.0.2.0/24 or 203.0.113.0/24". Careful `[Certain]`: a Deny on `aws:SourceIp` can **unintentionally block AWS service principals** acting for you (calls whose source isn't your IP); the docs note the example does not deny calls made through forward access sessions, because the original IP is preserved. In real policies, add a condition such as `"Bool": {"aws:ViaAWSService": "false"}` so services calling on your behalf aren't blocked. `[Likely]` (common practice; I didn't get the docs definition of `aws:ViaAWSService`)

### aws:PrincipalOrgID

- **`aws:PrincipalOrgID` can be used in any resource policy to restrict access to accounts that are members of an AWS Organization.** `[Certain]`: it compares "the identifier of the organization in AWS Organizations" and simplifies the `Principal` element of a resource-based policy (no need to list every account).

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": "*",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::2022-financial-data/*",
      "Condition": {
        "StringEquals": { "aws:PrincipalOrgID": ["o-yyyyyyyyyy"] }
      }
    }
  ]
}
```

| Key | Meaning | Without it / with it |
|---|---|---|
| `"Principal": "*"` | anyone | Without the condition this would make the bucket **public**. |
| `Action` | read and write objects | |
| `Resource` ends in `/*` | **object**-level actions need the object ARN | With `arn:aws:s3:::2022-financial-data` (no `/*`), `GetObject` would never match. |
| `StringEquals` + `aws:PrincipalOrgID` | only callers whose account is in organization `o-yyyyyyyyyy` | A user outside the organization gets AccessDenied, even with `s3:*` in their own account. |

Related keys `[Certain]`: `aws:PrincipalOrgPaths` (limit to an OU path) and `aws:ResourceOrgID` (the organization of the resource, used in data-perimeter policies).

### IAM for S3

`[Likely]` (course; matches S3 ARN rules in [sheet 09](09-s3.md))

- `s3:ListBucket` permission applies to `arn:aws:s3:::test` → **bucket-level** permission.
- `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject` apply to `arn:aws:s3:::test/*` → **object-level** permission.

> **Corrections to your notes (section 6)**
> - **`NoIpAddress` → `NotIpAddress`.** IAM has only `IpAddress` and `NotIpAddress`. `[Certain]`
> - `aws: SourceIp` → **`aws:SourceIp`** (no space). Public IPs only; not the client IP through a VPC endpoint.
> - Your "examples" heading was empty: filled with `aws:RequestedRegion`, `ec2:ResourceTag`, `aws:MultiFactorAuthPresent` and the IAM-for-S3 slide.
> - "AWS Organisation" → **AWS Organization**; "member of" → **members of**.

## 7. IAM roles vs resource-based policies

Source: [Cross-account resource access in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies-cross-account-resource-access.html) · [Cross-account policy evaluation](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html) · [EventBridge: IAM roles for targets](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-events-iam-roles.html) · [EventBridge: resource-based policies](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-use-resource-based.html) · course slides (v49)

![Option 1: user assumes a role in account B (gives up own permissions); option 2: S3 bucket policy in account B (keeps own permissions); EventBridge target permissions](diagrams/idn-06-roles-vs-resource-policies.drawio.svg)

- **Cross account** `[Certain]`:
  - attaching a **resource-based policy** to a resource (example: S3 bucket policy),
  - OR using a **role as a proxy**.
- **When you assume a role (user, application or service), you give up your original permissions and take the permissions assigned to the role.** `[Certain]`: "they give up their original permissions and take on the permissions assigned to the role they've assumed."
- When using a resource-based policy, the principal **doesn't have to give up its permissions**. `[Certain]`
- **Example:** a user in account A needs to scan a DynamoDB table in account A and dump it in an S3 bucket in account B. → **Resource-based policy** (bucket policy in B that allows the user from A): the user keeps its DynamoDB permissions in A and can write to B in the same session. With a role in B, the user would lose access to the table in A while acting as the role. `[Likely]` (course example; the principle is `[Certain]`)
- **Supported by:** Amazon S3 buckets, SNS topics, SQS queues, etc. `[Certain]` (also Lambda functions, KMS keys, ECR repositories, Secrets Manager secrets, and more)
- **Cross-account rule** `[Certain]`: the request is allowed only if the **identity policy in account A** allows it **and** the **resource-based policy in account B** allows it.

### Amazon EventBridge: security

- When a rule runs, it needs **permissions on the target**. `[Certain]`
- **Resource-based policy:** Lambda, SNS, SQS, S3 buckets, API Gateways… `[Likely]` (course list)
- **IAM role:** EC2 Auto Scaling, Systems Manager Run Commands (Run Command), ECS task… `[Likely]` (course list)

What the EventBridge docs say today `[Certain]`:

| Target | Permission model |
|---|---|
| CloudWatch Logs | **resource-based policy only** |
| Lambda, SNS, SQS, API Gateway | **either** an IAM execution role **or** a resource-based policy ("Resource-based policies are required only when no execution role is configured on the target") |
| Kinesis Data Streams, Step Functions, ECS tasks (+ `iam:PassRole`), SSM Run Command, API destinations | **IAM role** |
| Event bus in another account | role with `events:PutEvents` **and** the target bus's resource-based policy must allow the sender account |

> **Corrections to your notes (section 7)**
> - EventBridge: Lambda / SNS / SQS / API Gateway now accept an IAM role too; CloudWatch Logs is resource-policy only; the docs table doesn't list EC2 Auto Scaling or S3 (keep them as course answers).
> - Typos: "using a roles" → **using a role**; "DynomoDB" → **DynamoDB**; "Support bt" → **Supported by**; "his permissions" → **its permissions**.

## 8. IAM permissions boundaries

Source: [Permissions boundaries for IAM entities](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [Policy evaluation (deny / allow)](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html) · course slides (v49)

![Boundary (s3, cloudwatch, ec2) + identity policy (iam:CreateUser) = no permissions; SCP + boundary + identity policy intersection; use cases](diagrams/idn-07-permission-boundaries.drawio.svg)

- IAM permissions boundaries are supported for **users and roles** (**not groups**). `[Certain]`: "AWS supports permissions boundaries for IAM entities (users or roles)."
- Advanced feature to use a **managed policy** to set the **maximum permissions** an IAM entity can get. `[Certain]`: "You can use an AWS managed policy or a customer managed policy to set the boundary." (Not an inline policy.)
- A boundary **grants nothing by itself**. Effective permissions = **intersection** of the identity-based policy and the boundary. `[Certain]`
- Course example: boundary allows `s3:*`, `cloudwatch:*`, `ec2:*`; the IAM policy allows `iam:CreateUser` → **no permissions** (CreateUser is outside the boundary). `[Likely]` (course)
- Can be used in combination with **AWS Organizations SCP**: effective = intersection of SCP, boundary and identity-based policy; an explicit Deny in any of them wins. `[Certain]`
- **Resource-based policies** `[Certain]`: one that names the **IAM user ARN** is **not** limited by the boundary; one that names the **role ARN** **is** limited (one that names a role **session** ARN is not).
- **Use cases** `[Likely]` (course):
  - **Delegate responsibilities to non-administrators** within their permissions boundaries, for example to create new IAM users.
  - Allow developers to **self-assign policies** and manage their own permissions, while making sure they can't **escalate** their privileges (= make themselves admin).
  - Useful to **restrict one specific user** (instead of a whole account using Organizations & SCP).

### Boundary example explained: developers may create roles, but only inside a boundary

Identity policy for the developer (simplified):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["iam:CreateRole", "iam:AttachRolePolicy"],
      "Resource": "arn:aws:iam::111122223333:role/app-*",
      "Condition": {
        "StringEquals": {
          "iam:PermissionsBoundary": "arn:aws:iam::111122223333:policy/DevBoundary"
        }
      }
    }
  ]
}
```

| Key | Meaning | Without it / with it |
|---|---|---|
| `iam:CreateRole`, `iam:AttachRolePolicy` | the developer can create roles and attach policies | |
| `Resource: role/app-*` | only roles whose name starts with `app-` | Without it, they could also modify existing admin roles. |
| `iam:PermissionsBoundary` condition | the call succeeds **only if** the new role gets `DevBoundary` as its boundary | Without it, the developer creates a role, attaches `AdministratorAccess`, assumes it → **privilege escalation**. With it, any role they make is capped by `DevBoundary`, whatever they attach. |

(In practice you also deny `iam:DeleteRolePermissionsBoundary` and editing `DevBoundary` itself.)

> **Corrections to your notes (section 8)**
> - Added: **not groups**; AWS managed or customer managed policy (no inline); the role-ARN vs user-ARN rule for resource-based policies.
> - Typos: "Advance feature" → **Advanced feature**; "combinations of" → **combination with**; "slef-assign" → **self-assign**; "insted" → **instead**.

## 9. IAM policy evaluation logic

Source: [How AWS evaluates requests (deny / allow)](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html) · [Cross-account evaluation](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic-cross-account.html) · course slides (v49)

![Evaluation order in the docs (explicit deny, RCP, SCP, resource-based, identity-based, boundary, session policy) and the SQS example with explicit vs implicit deny](diagrams/idn-08-policy-evaluation.drawio.svg)

The short version is in [sheet 01 section 5](01-iam-cheat-sheet.md#5-how-aws-decides-explicit-deny-wins). The full order in the docs `[Certain]`:

1. **By default every request is implicitly denied** (except the account root user).
2. **Explicit Deny** in any policy → **DENY** (final).
3. **RCPs** (resource in a member account) must allow, else implicit deny.
4. **SCPs** (principal in a member account) must allow, else implicit deny.
5. **Resource-based policy** allows → can be enough on its own within the same account.
6. **Identity-based policy** must allow, else implicit deny.
7. **Permissions boundary** must allow, else implicit deny.
8. **Session policy** must allow, else implicit deny.
9. All passed → **ALLOW**.

### The course example

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Action": "sqs:*",
            "Effect": "Deny",
            "Resource": "*"
        },
        {
            "Action": [
                "sqs:DeleteQueue"
            ],
            "Effect": "Allow",
            "Resource": "*"
        }
    ]
}
```

| Question | Your answer | Why |
|---|---|---|
| Can you perform `sqs:CreateQueue`? | **Deny** ✅ | **Explicit** Deny: `sqs:*` matches `CreateQueue`. |
| Can you perform `sqs:DeleteQueue`? | **Deny** ✅ | **Explicit** Deny on `sqs:*` beats the explicit Allow on `sqs:DeleteQueue`. Order of statements doesn't matter. |
| Can you perform `ec2:DescribeInstances`? | **Deny** ✅ | **Implicit** deny: the Deny only covers `sqs:*`, and nothing allows EC2. If another attached policy allowed `ec2:DescribeInstances`, it **would be allowed**; an explicit Deny could never be overridden. |

Key by key: `Action: "sqs:*"` = every SQS API (wildcard); `Effect` = Allow or Deny; `Resource: "*"` = all resources; a statement with no `Condition` always applies. If you removed statement 1, `DeleteQueue` would be allowed and `CreateQueue` implicitly denied.

> **Corrections to your notes (section 9)**
> - `ec2:DescribeInstances` is an **implicit** deny (no Allow), not caused by the `sqs:*` Deny. Same answer, different reason, and the reason matters: another policy could allow it.
> - `ec2:DescribeInstance` → **`ec2:DescribeInstances`**; `sqs: CreateQueue` → **`sqs:CreateQueue`** (no space).
> - Added the full evaluation order from the docs, including RCPs and session policies.

## 10. AWS IAM Identity Center

Source: [What is IAM Identity Center](https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html) · [Identity sources](https://docs.aws.amazon.com/singlesignon/latest/userguide/confirm-identity-source.html) · [Getting started / instances](https://docs.aws.amazon.com/singlesignon/latest/userguide/getting-started.html) · [Permission sets](https://docs.aws.amazon.com/singlesignon/latest/userguide/permissionsetsconcept.html) · [ABAC](https://docs.aws.amazon.com/singlesignon/latest/userguide/abac.html) · [Attributes for access control](https://docs.aws.amazon.com/singlesignon/latest/userguide/attributesforaccesscontrol.html) · [IAM: identity providers and federation](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers.html) · course slides (v49)

![Identity sources → IAM Identity Center (portal, permission sets) → AWS accounts, business apps, SAML apps, EC2 Windows; multi-account permission set example; ABAC](diagrams/idn-09-iam-identity-center.drawio.svg)

- **AWS IAM Identity Center** (the course says "successor to AWS Single Sign-On"; the docs: "On July 26, 2022, AWS Single Sign-On was renamed to AWS IAM Identity Center"). `[Certain]`
- One login (**single sign-on**) for all your:
  - **AWS accounts in AWS Organizations** `[Certain]`
  - Business cloud applications (e.g. Salesforce, Box, Microsoft 365…) `[Likely]` (course; the IAM docs name Microsoft 365, SAP Concur and Salesforce)
  - SAML 2.0-enabled applications `[Certain]`
  - EC2 Windows instances `[Likely]` (course; not on the Identity Center pages I read)
- **Identity providers** (identity sources; you choose **one** at a time, and changing it can remove user and group assignments) `[Certain]`:
  - **Built-in identity store** in IAM Identity Center (Identity Center directory)
  - **Active Directory** (AWS Managed Microsoft AD, or self-managed AD) — see [section 11](#iam-identity-center-active-directory-setup)
  - **3rd party** external IdP over SAML 2.0 (+ SCIM provisioning): OneLogin, Okta, Microsoft Entra ID…
- AWS recommends Identity Center for human users: "For centralized access management of human users, we recommend that you use IAM Identity Center." `[Certain]`
- **Organization instance** (in the management account; the best practice, and the only kind that manages access to AWS accounts) vs **account instance** (one account and one Region, for apps only). `[Certain]`

### Identity Center: login flow

(Your heading was empty; from the slide.) `[Likely]`

1. The user opens the **browser interface** (AWS access portal) and logs in.
2. Identity Center **stores / retrieves user identities** from the identity source: Active Directory users and groups (on-premises or cloud) or the built-in identity store.
3. The portal shows what the user may open: **AWS accounts** in the organization (through **permission sets**), **business cloud apps**, **custom SAML 2.0-enabled apps**, **Windows EC2**.

### Identity Center: multi-account example

(Your heading was empty; from the slide.) `[Likely]`

- Identity Center runs **in the management account** of the organization, with OU (Development: Dev account A, B) and OU (Production: Prod account A, B).
- **Group (Developers)** with Bob and Alice.
- Assign permission set **FullAccess** for the Dev accounts and **ReadOnlyAccess** for the Prod accounts. Identity Center creates a matching IAM role in each account; the user picks account + role in the portal.

### Fine-grained permissions and assignments

- **Multi-Account Permissions** `[Certain]`
  - Manage access across AWS accounts in your AWS Organization.
  - **Permission Sets**: a collection of one or more IAM policies assigned to users and groups to define AWS access. Docs: "a template that you create and maintain that defines a collection of one or more IAM policies" (AWS managed, customer managed, inline, job-function policies, plus an optional permissions boundary). Identity Center "creates corresponding IAM Identity Center-controlled IAM roles in each account".
  - Course slide: the DB Admins permission set on the Dev and Prod accounts lets Database Admins **assume** an IAM role in each account to manage RDS Aurora.
- **Application Assignments** `[Likely]` (course; customer managed SAML 2.0 apps are `[Certain]`)
  - SSO access to many SAML 2.0 business applications (Salesforce, Box, Microsoft 365…).
  - Provide the required URLs, certificates and metadata.
- **Attribute-Based Access Control (ABAC)** `[Certain]`
  - Fine-grained permissions based on users' **attributes** stored in the IAM Identity Center identity store (docs: attributes "from any IAM Identity Center identity source").
  - Example: cost center, title, locale… (course; docs examples: department, team name).
  - The attributes are "sent as session tags" that you reference with the `aws:PrincipalTag/<key>` condition key.
  - Use case: **define permissions once**, then modify AWS access by **changing the attributes**.

ABAC policy example, key by key:

```json
{
  "Effect": "Allow",
  "Action": ["ec2:StartInstances", "ec2:StopInstances"],
  "Resource": "*",
  "Condition": {
    "StringEquals": { "ec2:ResourceTag/CostCenter": "${aws:PrincipalTag/CostCenter}" }
  }
}
```

| Key | Meaning | Without it / with it |
|---|---|---|
| `${aws:PrincipalTag/CostCenter}` | a **policy variable**: replaced at request time by the user's CostCenter attribute (session tag) | Without ABAC you'd write one policy per cost center. |
| `ec2:ResourceTag/CostCenter` | the tag on the instance | Instance tag `CostCenter=100` + user attribute `100` → allowed; user moves to `200` → access changes, policy unchanged. |

> **Corrections to your notes (section 10)**
> - Your "Identity Center - Login Flow" and "Identity Center" headings were empty: filled from the slides.
> - Added: renamed 26 July 2022; one identity source at a time; Simple AD is **not** a supported identity source; organization vs account instance; ABAC uses session tags (`aws:PrincipalTag`).
> - Typos: "sing-on" → **sign-on**; "Organixation" → **Organization**; "SAML2.0-enable" → **SAML 2.0-enabled**; "assinged" → **assigned**; "bussiness" → **business**; "Salesfource" → **Salesforce**; "Attribute0Based" → **Attribute-Based** (and the missing closing `**`).

## 11. Microsoft Active Directory and AWS Directory Service

Source: [What is AWS Directory Service](https://docs.aws.amazon.com/directoryservice/latest/admin-guide/what_is.html) · [AD Connector](https://docs.aws.amazon.com/directoryservice/latest/admin-guide/directory_ad_connector.html) · [Simple AD](https://docs.aws.amazon.com/directoryservice/latest/admin-guide/directory_simple_ad.html) · [Identity Center identity sources](https://docs.aws.amazon.com/singlesignon/latest/userguide/confirm-identity-source.html) · course slides (v49)

![What AD is; AWS Managed Microsoft AD vs AD Connector vs Simple AD; IAM Identity Center connected to Managed AD directly, or to a self-managed AD through a two-way trust or an AD Connector](diagrams/idn-10-directory-services.drawio.svg)

### What is Microsoft Active Directory (AD)?

`[Likely]` (course; general Microsoft knowledge, not an AWS page)

- Found on any **Windows Server with AD Domain Services**.
- **Database of objects:** user accounts, computers, printers, file shares, security groups.
- **Centralized security management:** create accounts, assign permissions.
- Objects are organized in **trees**.
- A group of trees is a **forest**.

### AWS Directory Service

- **AWS Managed Microsoft AD** `[Certain]`
  - Create your own AD in AWS ("powered by an actual Microsoft Windows Server Active Directory"), manage users locally, **supports MFA**.
  - Establish **"trust" connections** with your on-premises AD.
- **AD Connector** `[Certain]`
  - **Directory gateway (proxy)** to redirect directory requests to the on-premises AD, "without caching any information in the cloud"; **supports MFA** (with your existing RADIUS-based MFA).
  - Users are managed on the **on-premises AD**.
- **Simple AD** `[Certain]`
  - AD-compatible managed directory on AWS ("powered by Samba 4"); Small up to 500 users, Large up to 5,000 users.
  - **Cannot be joined with on-premises AD**: no trust relationships, and no MFA.
  - **"Simple AD is no longer open to new customers."** AWS points to AWS Managed Microsoft AD or AD Connector instead.

### IAM Identity Center: Active Directory setup

`[Likely]` (course slide; AD as an identity source is `[Certain]`)

- Connect to an **AWS Managed Microsoft AD** (Directory Service):
  - Integration is **out of the box**.
- Connect to a **self-managed directory** (on-premises):
  - Create a **two-way trust relationship** using AWS Managed Microsoft AD, **or**
  - Create an **AD Connector** (proxy to the on-prem AD).

> **Corrections to your notes (section 11)**
> - **Simple AD is no longer open to new customers**, has no MFA, and can't be an Identity Center identity source.
> - Typos: "cpnnections" → **connections**; "Database of Object" → **Database of objects**; "Directory Services" → the service is **AWS Directory Service**.

## 12. AWS Control Tower

Source: [What is AWS Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html) · [About controls](https://docs.aws.amazon.com/controltower/latest/controlreference/controls.html) · [How controls work](https://docs.aws.amazon.com/controltower/latest/userguide/how-controls-work.html) · course slides (v49)

![Control Tower landing zone, the three control behaviours (preventive, detective, proactive) with guidance levels, and the detective-control flow Config → Control Tower → SNS → admin / Lambda](diagrams/idn-11-control-tower.drawio.svg)

- Easy way to **set up and govern a secure and compliant multi-account AWS environment** based on best practices. `[Certain]`: "a straightforward way to set up and govern an AWS multi-account environment, following prescriptive best practices" (the environment is called a **landing zone**).
- AWS Control Tower uses **AWS Organizations** to create accounts. `[Certain]` (Control Tower orchestrates Organizations; **Account Factory** is the configurable account template that creates and enrolls accounts)
- **Benefits:** `[Likely]` (course; the dashboard is `[Certain]`)
  - Automate the set-up of your environment in a few clicks.
  - Automate ongoing policy management using guardrails (controls).
  - Detect policy violations and remediate them.
  - Monitor compliance through an **interactive dashboard** (docs: controls enabled for continuous detection, and non-compliant resources by account and OU).

### AWS Control Tower: controls (guardrails)

- Provides **ongoing governance** for your Control Tower environment (AWS accounts). `[Certain]`
- **"Guardrails" → "controls":** "We are transitioning our terminology… These terms are synonymous." `[Certain]`
- **Preventive control**: using **SCPs** (e.g. restrict Regions across all your accounts). Docs: "preventive controls are implemented with service control policies (SCPs) **and resource control policies (RCPs)**." `[Certain]`
- **Detective control**: using **AWS Config** rules (e.g. identify untagged resources). `[Certain]`
- **Proactive control** (not in your notes): implemented with **CloudFormation hooks**; checks resources **before** they are provisioned. `[Certain]`
- **Guidance:** mandatory (always applied, can't be changed), strongly recommended, elective. `[Certain]`
- Course example (detective): **AWS Config** monitors untagged resources in member accounts → the control is **NON_COMPLIANT** → trigger → **SNS** notifies the admin and invokes a **Lambda** that remediates (adds tags). `[Likely]` (course slide)

> **Corrections to your notes (section 12)**
> - "Guardrails" are now **controls** (same meaning); there are **three** behaviours: preventive (SCPs + RCPs), detective (Config), **proactive** (CloudFormation hooks).
> - Typos: "complaint" → **compliant**; "Benifits" → **Benefits**; "managment" → **management**; "dashbords" → **dashboard**; "Preverntive" → **Preventive**; "few clicks" → **a few clicks**.

## 13. SAA exam traps

1. **SCPs don't grant.** A user in a member account still needs an IAM policy. SCP = ceiling only.
2. **SCPs don't affect the management account** (and not service-linked roles), but **do** affect the member account's **root user**.
3. **Explicit Allow at every level** (root → OU → account). Remove `FullAWSAccess` at one OU and add nothing → that OU's accounts can do nothing.
4. **Deny anywhere wins**, at every policy layer.
5. **Tag policies don't block untagged resources.** Blocking creation without a tag = SCP with tag conditions.
6. **`aws:PrincipalOrgID` in a bucket policy** = "only accounts in my organization", no account list.
7. **Role vs resource-based policy:** need to keep your own permissions while acting cross-account → resource-based policy.
8. **Permissions boundary** = one user / role (not groups); **SCP** = whole account / OU.
9. **Boundary + identity policy** = intersection; a boundary alone grants nothing.
10. **Explicit vs implicit deny:** "no Allow" can be fixed by another policy, "explicit Deny" can't.
11. **IAM Identity Center** for workforce SSO to many accounts (not one IAM user per account per person). Permission sets become IAM roles in each account.
12. **AD Connector stores nothing in the cloud**; **AWS Managed Microsoft AD** is the only one with a **trust**; **Simple AD** can't join on-prem AD.
13. **Control Tower vs Organizations:** "set up a well-architected multi-account environment with guardrails / account vending" → Control Tower (it uses Organizations underneath).
14. **Preventive = SCP (and RCP), detective = Config, proactive = CloudFormation hooks.**
15. **Old names the exam may use:** AWS SSO = IAM Identity Center; guardrails = controls.

## Corrections to your notes (all in one place)

1. **IAM conditions:** `NoIpAddress` → **`NotIpAddress`**; `aws: SourceIp` → `aws:SourceIp` (public IPs only, not through VPC endpoints; a Deny can block AWS services acting for you); empty "examples" filled.
2. **Policy evaluation:** `ec2:DescribeInstances` is an **implicit** deny, not the `sqs:*` explicit Deny; `ec2:DescribeInstance` → `ec2:DescribeInstances`.
3. **SCPs:** member-account root user affected, service-linked roles not; `FullAWSAccess` on by default; Allow statements only `Resource: "*"`; 10 SCPs per target; deny list vs allow list; Account D (EC2 only) added.
4. **RCPs** (new, not in the course): limit resources, management account exempt, 5 per target.
5. **Organizations:** one bill per seller of record; RI / Savings Plans sharing can be turned off per account; OUs up to 5 levels.
6. **Tag policies:** EventBridge monitoring is course-only wording; newer "required tag key" reporting mode.
7. **EventBridge security:** Lambda / SNS / SQS / API Gateway accept a role or a resource policy; CloudWatch Logs resource policy only.
8. **Permissions boundaries:** not groups; managed policies only; resource policy naming a role ARN **is** limited, naming a user ARN is not.
9. **Identity Center:** renamed 26 July 2022; one identity source at a time; Simple AD not supported; empty login-flow headings filled; ABAC via session tags.
10. **Directory Service:** **Simple AD no longer open to new customers**; no MFA, no trusts.
11. **Control Tower:** guardrails → **controls**; three behaviours incl. **proactive**; preventive = SCPs **and RCPs**; mandatory / strongly recommended / elective.
12. **Spelling (the rest):** mutipal → multiple; Managment / managment → Management / management; anaything → anything; Execept → Except; genrate → generate; Organisation → Organization; DynomoDB → DynamoDB; bt → by; slef-assign → self-assign; insted → instead; Advance → Advanced; sing-on → sign-on; Organixation → Organization; assinged → assigned; bussiness → business; Salesfource → Salesforce; Attribute0Based → Attribute-Based; cpnnections → connections; complaint → compliant; Benifits → Benefits; dashbords → dashboard; Preverntive → Preventive; "Advance Identity" → **Advanced Identity**.

## Interview questions

**1. You have 25 AWS accounts. How do you stop anyone from using Regions outside India and Ireland, including account admins?**
<details><summary>Answer</summary>

Put the accounts in OUs under AWS Organizations and attach an **SCP** at the root or the workload OU: `Deny` with `NotAction` for global services (IAM, STS, CloudFront, Route 53, Support) and a `StringNotEquals` condition on `aws:RequestedRegion` for `ap-south-1` and `eu-west-1`. SCPs apply to every user and role in member accounts, including the root user, so even an admin can't bypass it. The management account isn't affected, so I keep no workloads there. If I use Control Tower, the **Region deny control** does the same thing as a preventive control.
</details>

**2. A developer needs to create IAM roles for their Lambda functions. How do you allow that without letting them become admin?**
<details><summary>Answer</summary>

A **permissions boundary**. I give the developer `iam:CreateRole` / `iam:AttachRolePolicy` on `role/app-*` only when the `iam:PermissionsBoundary` condition equals our `DevBoundary` policy, and deny deleting or editing that boundary. Any role they create is capped by the boundary, so even if they attach `AdministratorAccess`, the effective permissions are the intersection. An SCP wouldn't fit: it caps the whole account, not one person.
</details>

**3. A bucket in our logging account must accept writes from all our accounts, now and in the future, and nobody else.**
<details><summary>Answer</summary>

A bucket policy with `"Principal": "*"`, `s3:PutObject` on `arn:aws:s3:::bucket/*`, and a condition `StringEquals aws:PrincipalOrgID = o-xxxxxxxxxx`. New accounts are covered automatically when they join the organization. At org scale, a **resource control policy** can enforce the same perimeter across every bucket without editing each policy.
</details>

**4. Policy has `Deny sqs:*` and `Allow sqs:DeleteQueue`. What happens on DeleteQueue, and on ec2:DescribeInstances?**
<details><summary>Answer</summary>

DeleteQueue is denied: explicit Deny always wins over Allow, whatever the statement order. DescribeInstances is also denied, but **implicitly**: nothing allows it, and the Deny only covers SQS. If another policy on the user allowed `ec2:DescribeInstances`, it would work; nothing can override the explicit Deny on SQS.
</details>

**5. Your company uses Okta and has 40 AWS accounts. How should engineers log in?**
<details><summary>Answer</summary>

**IAM Identity Center** with Okta as the external identity provider over SAML 2.0, with SCIM to sync users and groups. I create **permission sets** (e.g. `ReadOnly`, `PowerUser`, `DBAdmin`) and assign Okta groups to accounts: developers get PowerUser in dev and ReadOnly in prod. Identity Center creates the IAM roles in each account; engineers get short-lived credentials through the portal or `aws configure sso`, so there are no IAM users or long-lived access keys. For finer control, ABAC with a department or cost-center attribute as a session tag.
</details>

**6. Which AWS Directory Service option, and why: (a) lift-and-shift Windows apps that need AD in AWS with a trust to on-prem; (b) let AWS apps authenticate against the existing on-prem AD without copying users?**
<details><summary>Answer</summary>

(a) **AWS Managed Microsoft AD**: a real Microsoft AD managed by AWS, supports MFA and a two-way trust with the on-prem forest. (b) **AD Connector**: a proxy that forwards authentication to the on-prem AD and caches nothing in the cloud; MFA through the existing RADIUS. Simple AD is out: no trusts, no MFA, and it's closed to new customers.
</details>

**7. What does Control Tower add on top of Organizations?**
<details><summary>Answer</summary>

Organizations gives accounts, OUs, SCPs and consolidated billing. Control Tower builds a **landing zone** with best practices on top: a log archive and audit account, Account Factory for new accounts, and **controls**: preventive (SCPs / RCPs, e.g. deny Regions), detective (AWS Config rules, e.g. untagged or public resources) and proactive (CloudFormation hooks that check before provisioning), plus a compliance dashboard. I'd say: Organizations is the engine, Control Tower is the opinionated setup and governance on it.
</details>

## From-memory drill

Say or type the answer before you open it.

**1. Management account vs member account; how many organizations per account; three billing benefits.**
<details><summary>Answer</summary>

Management account runs the org and pays; members are the rest. One organization at a time. Consolidated billing (one payment method), aggregated volume discounts, shared Reserved Instances / Savings Plans discounts (can be turned off per account).
</details>

**2. Three OU strategies from the course.**
<details><summary>Answer</summary>

Business unit (Sales, Retail, Finance), environment lifecycle (Prod, Dev, Test), project-based (Project 1, 2, 3).
</details>

**3. SCP rules: who is affected, who isn't, what an Allow needs, what a Deny does.**
<details><summary>Answer</summary>

Affected: all users and roles in member accounts, including root. Not affected: management account, service-linked roles. Allow: explicit Allow at every level root → OU → account (FullAWSAccess by default). Deny at any level applies below. Never grants.
</details>

**4. In the course SCP hierarchy, what can Account A, B, C, D and E do?**
<details><summary>Answer</summary>

A: everything except S3 (Sandbox OU Deny) and EC2 (own Deny). B, C: everything except S3. D: EC2 only. E, F (Prod OU): everything. Management: everything.
</details>

**5. SCP vs RCP in one line each.**
<details><summary>Answer</summary>

SCP caps what identities (users / roles) in member accounts can do. RCP caps what can be done to resources in member accounts, even by outsiders. Neither grants; neither applies to the management account.
</details>

**6. Tag policies: four things they do, one thing they don't.**
<details><summary>Answer</summary>

Standard keys (capitalization) and allowed values; prevent non-compliant tagging operations (enforced_for); compliance report; help cost allocation and ABAC (course: EventBridge for non-compliance). Don't: block resources created with no tags.
</details>

**7. Write the "deny unless from office IP" condition block.**
<details><summary>Answer</summary>

`"Effect": "Deny", "Action": "*", "Resource": "*", "Condition": {"NotIpAddress": {"aws:SourceIp": ["192.0.2.0/24", "203.0.113.0/24"]}}` — NotIpAddress, not NoIpAddress.
</details>

**8. Four condition keys from the slides plus the org one.**
<details><summary>Answer</summary>

aws:SourceIp, aws:RequestedRegion, ec2:ResourceTag, aws:MultiFactorAuthPresent; aws:PrincipalOrgID (resource policies).
</details>

**9. ListBucket vs GetObject: which ARN?**
<details><summary>Answer</summary>

ListBucket → arn:aws:s3:::test (bucket). GetObject / PutObject / DeleteObject → arn:aws:s3:::test/* (object).
</details>

**10. Role vs resource-based policy: what happens to your permissions, and the DynamoDB → S3 example.**
<details><summary>Answer</summary>

Role: give up your own, take the role's. Resource-based policy: keep yours. User in A scans DynamoDB in A and writes to S3 in B → bucket policy in B. Cross-account needs Allow on both sides.
</details>

**11. EventBridge target permissions (course lists and docs nuance).**
<details><summary>Answer</summary>

Course: resource-based → Lambda, SNS, SQS, S3, API Gateway; IAM role → EC2 Auto Scaling, SSM Run Command, ECS task. Docs: Lambda / SNS / SQS / API Gateway accept either; CloudWatch Logs resource policy only; Kinesis, Step Functions, ECS, SSM, API destinations → role.
</details>

**12. Permissions boundary: supported for, set with, effect, three use cases.**
<details><summary>Answer</summary>

Users and roles (not groups); AWS or customer managed policy; max permissions, effective = intersection (with SCP too). Delegate to non-admins (create users), developers self-manage without escalation, restrict one user.
</details>

**13. The full evaluation order from the docs.**
<details><summary>Answer</summary>

Default deny → explicit deny → RCP → SCP → resource-based → identity-based → permissions boundary → session policy → allow.
</details>

**14. Identity Center: four SSO targets, identity sources, permission set, ABAC.**
<details><summary>Answer</summary>

AWS accounts in the org, business cloud apps, SAML 2.0 apps, EC2 Windows (course). Built-in store, Active Directory, external IdP (Okta, OneLogin, Entra ID) — one at a time. Permission set = one or more IAM policies → IAM role in each assigned account. ABAC = user attributes as session tags (aws:PrincipalTag); change attributes, not policies.
</details>

**15. Managed Microsoft AD vs AD Connector vs Simple AD; two ways to connect Identity Center to a self-managed AD.**
<details><summary>Answer</summary>

Managed AD: real AD in AWS, MFA, trust. AD Connector: proxy to on-prem, MFA, users on-prem, nothing cached. Simple AD: Samba 4, no trust, no MFA, closed to new customers. Self-managed: two-way trust with AWS Managed Microsoft AD, or AD Connector.
</details>

**16. Control Tower: what it is, four benefits, three control behaviours and what implements each.**
<details><summary>Answer</summary>

Landing zone on Organizations with best practices. Set up in a few clicks, automate policy management, detect + remediate violations, compliance dashboard. Preventive = SCPs + RCPs, detective = AWS Config rules, proactive = CloudFormation hooks. Guardrails = controls.
</details>

## 30-second spoken answer

"For multi-account AWS I start with AWS Organizations: a management account that pays, member accounts grouped in OUs, consolidated billing with shared Reserved Instance and Savings Plans discounts. Service control policies put a ceiling on what users and roles in member accounts can do, for example deny Regions we don't use; they never grant, and they don't touch the management account. Resource control policies now do the same for resources. Inside an account, a permissions boundary caps a single user or role, and IAM conditions like aws:SourceIp, aws:RequestedRegion and aws:PrincipalOrgID narrow access further; explicit deny always wins. For cross-account access I choose between assuming a role and a resource-based policy, depending on whether the caller must keep its own permissions. People sign in through IAM Identity Center with our AD or Okta, using permission sets per account, and Control Tower sets up the landing zone with preventive, detective and proactive controls."
