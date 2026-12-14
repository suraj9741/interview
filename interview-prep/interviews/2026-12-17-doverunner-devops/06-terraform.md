# 06 · Terraform (Infrastructure as Code)

![Terraform workflow: code → init → plan → apply, with remote state and locking](diagrams/dv-06-terraform-workflow.drawio.svg)

**Your evidence.** At Perfios, your resume says you "designed and systematized AWS infrastructure provisioning using Terraform (EC2, RDS, Route 53, ELB, Auto Scaling, VPC), building modular IaC frameworks" for several environments. At Koko, you "provisioned and managed Amazon EKS clusters using Terraform." The job description doesn't name Terraform, but it asks you to design and maintain cloud infrastructure, and their past questions list Terraform. So expect questions.

**Tested code for this chapter:** [labs/terraform/](labs/terraform/). It's a reusable VPC module, used once for Mumbai and once for Seoul through a second provider alias. `terraform validate` and `terraform fmt -check` both pass (Terraform 1.14.3, AWS provider 6.75.0, tested 12 Dec 2026).

---

## 1. Core concepts

- **Provider.** A plugin that talks to an API, for example `hashicorp/aws`. Always pin the version. `version = "~> 6.0"` means "6.0 or newer, but below 7.0".
- **Resource.** Something Terraform creates and manages, for example `aws_vpc`.
- **Data source.** Something Terraform only **reads** and doesn't manage, for example `data "aws_ami"` or an existing VPC.
- **Variables, outputs and locals.** Variables are inputs. Outputs are values the code exports. Locals are helper values calculated inside the code.
- **Module.** A folder of `.tf` files with inputs and outputs. It lets you reuse code, for example one VPC module for many environments and Regions.
- **State.** The `terraform.tfstate` file. It maps your code to the real resource IDs and stores their attributes. To make a plan, Terraform compares three things: your code, the state, and what really exists.
- **Backend.** Where the state is stored. A local file is fine only for testing. Teams use a remote backend: S3, Terraform Cloud/HCP, GCS or Azure.
- **Lock.** Stops two people running `apply` at the same time and corrupting the state.
- **Plan.** The list of changes Terraform will make. `+` means create. `~` means update in place. `-/+` means **replace**, which deletes the resource and creates a new one; that's dangerous for databases. `-` means delete.

---

## 2. The workflow, and what each command and flag does

```bash
terraform init                      # download providers + modules, configure backend
terraform fmt -recursive            # format all .tf files
terraform validate                  # syntax + internal consistency (no API calls)
terraform plan -out=tfplan          # compute the diff, save it
terraform apply tfplan              # apply exactly that saved plan
```

**`init`** downloads the providers into `.terraform/`. It writes `.terraform.lock.hcl`, which records the providers' checksums; commit that file to Git. It also sets up the backend. Run it again after adding a provider or module, or changing the backend.
Related flags: `-upgrade` allows newer provider versions within your limits. `-backend=false` skips the backend, which is useful for `validate` in CI. Also `-reconfigure` and `-migrate-state`.

**`fmt -recursive`** formats every `.tf` file in all subfolders.
Related flags: `-check` returns an error if anything isn't formatted, so it works as a CI gate. `-diff` shows the changes.

**`validate`** checks syntax, references and types. You must run `init` first. It doesn't call AWS, so it can't tell you whether an AMI exists.

**`plan -out=tfplan`** saves the plan to a file, so `apply` does **exactly** what was reviewed. Without `-out`, `apply` makes a new plan, and things may have changed in between.
Related flags: `-target=module.x` plans only part of the code; use it in emergencies, not every day. `-var-file=prod.tfvars` loads a variables file. `-refresh-only` only detects drift. `-destroy` plans a full delete.

**`apply tfplan`** runs the saved plan, without asking for confirmation.
Related flags: `-auto-approve` skips the confirmation without a saved plan; only use it in controlled pipelines. `-replace=aws_instance.web` forces one resource to be recreated (this replaces the old `taint` command).

**`destroy`** deletes everything in this state. Protect production with `lifecycle { prevent_destroy = true }`.

**`state list`, `show`, `mv`, `rm`** let you look at the state and make careful changes. `mv` renames or moves a resource's address without recreating it. `rm` makes Terraform forget a resource, but doesn't delete it in AWS. Prefer `moved {}` and `removed {}` blocks in the code, because they're reviewed and repeatable.

**`import`** brings an existing resource under Terraform's control. The modern way is an `import { to = aws_s3_bucket.x  id = "bucket-name" }` block, then `plan -generate-config-out=gen.tf`.

**`output`** shows the outputs. Add `-json` when a script needs to read them.

**`workspace`** keeps several states for the same code, for example `terraform workspace new stage`. See §5 for when not to use it.

---

## 3. State, backend, locking (asked in almost every interview)

```hcl
terraform {
  backend "s3" {
    bucket       = "acme-terraform-state"
    key          = "network/prod/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

**Why remote state.** The whole team shares it, there's one source of truth, it isn't stuck on someone's laptop, and it's encrypted and versioned.

**Look after the S3 bucket.** Turn on versioning, so you can recover a corrupted state. Turn on encryption (SSE) and Block Public Access. Keep IAM access tight, because the state contains **secrets in plain text**, such as database passwords and private keys that Terraform generated.

**Locking.** `use_lockfile = true` makes Terraform write a `.tflock` file next to the state in S3, using S3 conditional writes. This came in **Terraform 1.10**, and the old DynamoDB lock table is now **deprecated**. [Certain: HashiCorp S3 backend docs] Many existing setups still use `dynamodb_table = "terraform-locks"`, probably including yours at Perfios. Say: "We used S3 with a DynamoDB lock table. Newer Terraform does the locking in S3 itself." (Mixxi's Terragrunt setup already uses `use_lockfile = true`.)

**A stuck lock** happens when a run crashed. First make sure nobody is applying, then run `terraform force-unlock <LOCK_ID>`.

**Separate state per environment and per component**, for example `network/prod`, `eks/prod` and `network/stage`. A mistake then affects less, plans run faster, and you can give different permissions to each.

---

## 4. Writing code: the patterns they test

### count vs for_each

```hcl
# count: indexed by position
resource "aws_subnet" "a" {
  count      = length(var.azs)
  cidr_block = cidrsubnet(var.cidr, 8, count.index)
  availability_zone = var.azs[count.index]
  vpc_id     = aws_vpc.this.id
}

# for_each: keyed by name (what the lab uses)
resource "aws_subnet" "b" {
  for_each          = { for i, az in var.azs : az => i }
  availability_zone = each.key
  cidr_block        = cidrsubnet(var.cidr, 8, each.value)
  vpc_id            = aws_vpc.this.id
}
```

**Why `for_each` is better.** With `count`, resources are numbered by their position in the list. If you remove the first AZ from the list, every number shifts, and Terraform wants to **delete and recreate** subnets 1 and 2. With `for_each`, each resource is named by its AZ. Removing one AZ deletes only that one subnet. Use `count` only to switch something on or off: `count = var.enabled ? 1 : 0`.

**How the two expressions work.**
`{ for i, az in var.azs : az => i }` is a "for expression" that builds a map, like `{"ap-south-1a" = 0, "ap-south-1b" = 1, …}`.
`cidrsubnet("10.20.0.0/16", 8, 1)` adds 8 bits to the prefix, so a /16 becomes a /24, and then picks network number 1. The result is `10.20.1.0/24`. With 4 extra bits instead, you'd get /20 blocks.

### lifecycle

```hcl
resource "aws_db_instance" "main" {
  # ...
  deletion_protection = true
  lifecycle {
    prevent_destroy       = true          # plan errors if anything would delete it
    ignore_changes        = [password]    # changed outside Terraform (rotation); don't fight it
    create_before_destroy = false
  }
}
```

- `prevent_destroy = true` makes the plan fail if anything would delete this resource.
- `ignore_changes = [password]` tells Terraform to ignore this field, because it's changed outside Terraform (for example, by password rotation). Otherwise Terraform would keep changing it back.
- `create_before_destroy = true` is for things like launch templates or certificates, where the new one must exist before the old one is removed.

### Other things you must know

- **`depends_on`** sets the order explicitly when Terraform can't work it out from references. For example, create the NAT gateway after the internet gateway.
- **`dynamic` blocks** generate repeated nested blocks, for example security group rules from a list.
- **`sensitive = true`** on a variable or output hides it in the plan output. It does **not** hide it in the state.
- **`default_tags`** in the provider adds tags to every resource. That helps with cost allocation, which links to your FinOps work.
- **Provider aliases** handle several Regions (the lab does this): `provider "aws" { alias = "seoul" region = "ap-northeast-2" }`. You pass it to a module with `providers = { aws = aws.seoul }`.
- **Variable files.** `terraform.tfvars` and `*.auto.tfvars` load automatically. Other files need `-var-file`. When the same variable is set in several places, this is the order from weakest to strongest: the default value, then the environment variable `TF_VAR_x`, then tfvars files, then `-var` flags.
- **Validation blocks** check variable values. The lab rejects a CIDR that isn't a /16, and fewer than 2 AZs, because an ALB needs 2 AZs.

---

## 5. Structuring for many environments and regions

**A folder per environment** (`envs/dev`, `envs/prod`). Each folder has its own backend key and calls the shared modules. This is the clearest approach, and each environment can even use a different module version. **This is the recommended default**, because prod and dev can differ safely.

**Workspaces.** The same code with a separate state per workspace, and `terraform.workspace` available in the code. Good for identical, short-lived copies, such as feature environments. Risky for prod, because it's easy to apply to the wrong workspace.

**Terragrunt.** A wrapper that removes repetition in backend and input settings. Useful with many accounts and Regions. Mixxi uses Terragrunt with OpenTofu: modules in a catalog and one stack per environment and Region. Only say you used it if you worked in that repository.

**For DoveRunner-style regional stacks,** use folders like `live/prod/ap-south-1/network` and `live/prod/ap-northeast-2/network`. Each is a small root module that calls the same `modules/vpc`.

---

## 6. Terraform in CI (how teams run it)

1. **On every merge request:** run `fmt -check`, then `init`, then `validate`. Then run static checks with **tflint** and **checkov** or **tfsec** (they catch things like "this S3 bucket isn't encrypted"). Then run `plan` and post the plan as a comment on the merge request.
2. **A reviewer reads the plan.** Look especially for `-/+` (replace) and `-` (delete).
3. **On merge to main:** `apply` the saved plan, with an approval step for production.
4. **Credentials:** use OIDC to assume an IAM role, with no stored keys. Use separate roles for plan (read-only) and apply.
5. **Scheduled drift detection:** run `terraform plan -detailed-exitcode` every night. Exit code **2** means there are changes, which means drift, so send an alert. Exit code 0 means no changes, and 1 means an error.

---

## 7. Drift and import

**Drift** means the real infrastructure no longer matches the code, for example because someone changed a security group in the console.
- **Find it** with `plan` or `plan -refresh-only`.
- **Fix it** in one of two ways. If the console change was wrong, apply, and the code wins. If the change was right, update the code to match.
- **Prevent it** with least-privilege console access, SCPs, and making every change go through the pipeline.

**Importing** an existing bucket:

```hcl
import {
  to = aws_s3_bucket.legacy
  id = "acme-legacy-uploads"
}
```

Then run `terraform plan -generate-config-out=generated.tf`. Terraform writes the resource block for you. Tidy it up, and run plan again until it shows **no changes**. Then apply.

---

## 8. Likely questions with model answers

**Q1. "What is Terraform state, and why does it matter?"**
It maps your code to the real resource IDs. Terraform needs it to plan updates and deletes. It contains secrets, so it must be remote, encrypted, access-controlled, versioned and locked.

**Q2. "Two engineers run apply at the same time. What happens?"**
Locking prevents it. The second person gets "Error acquiring the state lock". Without locking, the state could be corrupted, or resources could be created twice.

**Q3. "count or for_each?"**
See §4.

**Q4. "How do you manage multiple environments?"**
See §5. A folder per environment, using shared, versioned modules, with separate state, backends and IAM roles. Use workspaces only for identical throwaway copies.

**Q5. "The plan shows a database will be replaced. What do you do?"**
Stop. Find the attribute that forces the replacement; the plan marks it with `# forces replacement`. Common causes are a major engine version change, the identifier, the subnet group, or storage encryption. Undo that change, or do it as a controlled migration (snapshot, or blue/green). Protect databases with `prevent_destroy` and `deletion_protection`.

**Q6. "Someone changed a resource by hand. How do you find and fix it?"**
See §7 on drift.

**Q7. "How do you handle secrets in Terraform?"**
Don't put them in the code or in tfvars files in Git. Either generate them (`random_password`) and store them in Secrets Manager, or read them from Secrets Manager with a data source. Mark variables as `sensitive`. Remember the state still contains them, so lock down the state bucket. Newer Terraform also has **ephemeral** values and resources that are never written to the state. [Likely: ephemeral resources in Terraform 1.10+, write-only attributes in 1.11]

**Q8. "Terraform or Ansible?"**
Terraform creates infrastructure. It's declarative and keeps state: you describe the VPC, EC2 and RDS, and it makes them exist. Ansible configures servers. It runs tasks over SSH and keeps no state: install Java and Nginx, apply hardening. At Perfios you used **both**: Terraform to create EC2, RDS and ELB, and Ansible to configure the instances (2 hours down to 20 minutes).

**Q9. "Write a security group that allows 443 from anywhere, and 5432 only from the app's security group."**

```hcl
# aws_security_group.app and .alb are declared the same way as .db
resource "aws_security_group" "db" {
  name   = "db"
  vpc_id = module.vpc_mumbai.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "db_from_app" {
  security_group_id            = aws_security_group.db.id
  referenced_security_group_id = aws_security_group.app.id   # source = the app SG, not an IP range
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
}

resource "aws_vpc_security_group_ingress_rule" "alb_https" {
  security_group_id = aws_security_group.alb.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
}
```

Separate `aws_vpc_security_group_ingress_rule` resources are the current recommended style. Inline `ingress {}` blocks still work, but one rule per resource avoids conflicts.

**Q10. "How would you structure modules?"**
Keep modules small, each with one job (vpc, eks, rds). Give each clear inputs and outputs, with validation. Version them with Git tags or a registry, and give each a README and examples. Pin the provider versions. The root module for each environment only connects modules together.

---

## 9. The lab, file by file

- [versions.tf](labs/terraform/versions.tf): `required_version`, the provider pinned to `~> 6.0`, the S3 backend with `use_lockfile`, two provider settings (the default for Mumbai, and the alias `seoul`), and `default_tags`.
- [main.tf](labs/terraform/main.tf): the same module called twice, using `providers = { aws = aws.seoul }` for the second, with non-overlapping CIDRs 10.20.0.0/16 and 10.10.0.0/16.
- [modules/vpc/main.tf](labs/terraform/modules/vpc/main.tf): subnets created with `for_each` and named by AZ, `cidrsubnet`, a NAT gateway per AZ in the public subnets, private route tables pointing to the NAT gateway in the same AZ, EKS subnet tags, and an S3 gateway endpoint.
- [modules/vpc/variables.tf](labs/terraform/modules/vpc/variables.tf): the validation blocks.

**Practice:** delete `modules/vpc/main.tf`, write it again from memory, then run `terraform init -backend=false && terraform validate`.
