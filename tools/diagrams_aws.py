#!/usr/bin/env python3
"""Create the draw.io diagrams used by interview-prep/aws/*.md.

Run once:  python3 tools/diagrams_aws.py
Existing .drawio.svg files are skipped (they may have been edited in draw.io);
pass --force to regenerate them from this script anyway.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from drawio_svg import Diagram  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "interview-prep" / "aws" / "diagrams"


def iam_big_picture():
    d = Diagram("iam-01-big-picture", 960, 600, "IAM in one picture: WHO (identities) gets WHAT (policies)")
    d.group("acct", 20, 44, 920, 540, "One AWS account · IAM is GLOBAL (no region to pick)", "gray", align="left")
    d.box("root", 40, 84, 270, 92,
          "Root user\nemail + password used to create the account\nall power, cannot be limited by IAM\n"
          "MFA on, NO access keys, lock it away", "red", size=11)
    d.box("why", 330, 84, 590, 92,
          "IAM = Identity and Access Management\nAuthentication: who are you? (password + MFA, or access keys)\n"
          "Authorization: what may you do? (policies; everything is DENIED by default)\n"
          "Free service · least privilege: give only the permissions a job needs", "white", size=11, align="left")
    d.text("h-id", 40, 192, 520, 24, "IDENTITIES (principals)", size=13, bold=True)
    d.group("g-dev", 40, 220, 250, 150, "Group: Developers", "green", dashed=True, size=12)
    d.box("u-alice", 60, 252, 100, 40, "User: alice", "white", size=11)
    d.box("u-bob", 172, 252, 100, 40, "User: bob", "white", size=11)
    d.text("g-note", 50, 300, 230, 64, "users only, no nested groups\na user can be in many groups\n(max 10)", size=10)
    d.group("g-ops", 310, 220, 250, 150, "Group: Operations", "green", dashed=True, size=12)
    d.box("u-bob2", 330, 252, 100, 40, "User: bob", "white", size=11)
    d.box("u-carl", 442, 252, 100, 40, "User: carl", "white", size=11)
    d.text("g-note2", 320, 300, 230, 64, "bob is in BOTH groups:\nhe gets the union of both\ngroups' permissions", size=10)
    d.box("u-dave", 40, 392, 250, 56, "User: dave (in no group)\nallowed, but not best practice", "white", size=11)
    d.box("role", 310, 392, 250, 56, "Role: ec2-s3-read\nassumed by EC2 / Lambda / another account", "purple", size=11)
    d.text("h-pol", 600, 192, 320, 24, "POLICIES (JSON permission documents)", size=13, bold=True)
    d.box("p-aws", 600, 222, 320, 52, "AWS managed policy\ne.g. AdministratorAccess, ReadOnlyAccess", "blue", size=11)
    d.box("p-cust", 600, 286, 320, 52, "Customer managed policy\nyou write it, reuse it on many identities", "blue", size=11)
    d.box("p-inline", 600, 350, 320, 52, "Inline policy\nembedded in ONE user/group/role, deleted with it", "yellow", size=11)
    d.box("p-res", 600, 414, 320, 52, "Resource-based policy (has \"Principal\")\non the resource: S3 bucket policy, role trust policy", "orange", size=11)
    d.edge("p-aws", "g-dev", "attach", points=[(580, 248), (580, 184), (165, 184)])
    d.edge("p-cust", "role", "attach", points=[(580, 312), (580, 420)])
    d.box("rule", 40, 474, 880, 94,
          "How permissions add up\nEffective permissions = user's own policies + every group's policies (union).\n"
          "No policy that allows it = implicit DENY.   Any policy that says \"Effect\": \"Deny\" = explicit DENY, and it ALWAYS wins.\n"
          "Best practice: attach policies to GROUPS (not users), give each person their own user, use ROLES for AWS services.",
          "yellow", size=11, align="left")
    return d


def policy_anatomy():
    d = Diagram("iam-02-policy-anatomy", 960, 640, "Anatomy of an IAM policy (JSON)")
    json_lines = [
        "{",
        "  \"Version\": \"2012-10-17\",",
        "  \"Id\": \"S3ReadOnlyPolicy\",",
        "  \"Statement\": [",
        "    {",
        "      \"Sid\": \"ReadReports\",",
        "      \"Effect\": \"Allow\",",
        "      \"Action\": [",
        "        \"s3:GetObject\",",
        "        \"s3:ListBucket\"",
        "      ],",
        "      \"Resource\": [",
        "        \"arn:aws:s3:::reports\",",
        "        \"arn:aws:s3:::reports/*\"",
        "      ],",
        "      \"Condition\": {",
        "        \"IpAddress\": {",
        "          \"aws:SourceIp\": \"203.0.113.0/24\"",
        "        }",
        "      }",
        "    }",
        "  ]",
        "}",
    ]
    # non-breaking spaces keep the indentation (SVG collapses normal spaces)
    body = "\n".join(line.replace("  ", "\u00a0\u00a0") for line in json_lines)
    d.box("json", 20, 50, 360, 520, body, "white", size=12, align="left", bold_first=False)
    rows = [
        ("Version", "policy language version · always \"2012-10-17\"\n(a fixed string, NOT today's date)", "gray"),
        ("Id (optional)", "a name for the whole policy", "gray"),
        ("Statement", "list of one or more statements (required)", "blue"),
        ("Sid (optional)", "a label for one statement", "gray"),
        ("Effect", "Allow or Deny", "green"),
        ("Principal", "WHO · only in resource-based policies (bucket\npolicy, trust policy); never in a policy attached\nto a user, group or role", "orange"),
        ("Action", "WHAT API calls: service:Operation\nwildcards are fine (s3:Get*, s3:*)", "blue"),
        ("Resource", "ON WHAT: ARNs · bucket ARN (reports) is not\nthe object ARN (reports/*)", "blue"),
        ("Condition", "WHEN (optional): source IP, region, MFA present,\ntags, time …", "purple"),
    ]
    y = 50
    for i, (k, v, c) in enumerate(rows):
        n = v.count("\n") + 1
        h = {1: 44, 2: 56, 3: 70}[n]
        d.box(f"k{i}", 400, y, 140, h, k, c, size=12, bold=True)
        d.box(f"v{i}", 546, y, 394, h, v, "white", size=11, align="left", bold_first=False)
        y += h + 6
    d.text("tip", 20, 586, 920, 40, "Memory hook: E-P-A-R-C = Effect, Principal, Action, Resource, Condition", size=14, bold=True)
    return d


def policy_evaluation():
    d = Diagram("iam-03-policy-evaluation", 960, 560, "Allowed or denied? How AWS decides every API call (one account)")
    d.box("req", 360, 46, 240, 50, "Request arrives\nprincipal + action + resource", "gray", size=11)
    d.box("start", 360, 120, 240, 44, "Start: DENY by default", "red", size=12, bold=True)
    d.box("q1", 340, 192, 280, 60, "Is there an explicit \"Deny\" in\nANY applicable policy?", "yellow", size=11)
    d.box("d1", 700, 192, 230, 60, "DENIED (explicit deny)\nnothing can override it", "red", size=11)
    d.box("q2", 340, 290, 280, 60, "Is there an \"Allow\" in an identity\nOR resource-based policy?", "yellow", size=11)
    d.box("d2", 30, 290, 230, 60, "DENIED (implicit deny)\nnobody said Allow", "red", size=11)
    d.box("q3", 340, 388, 280, 60, "SCP, permissions boundary, session\npolicy also allow it? (if any exist)", "yellow", size=11)
    d.box("d3", 700, 388, 230, 60, "DENIED\nthese only LIMIT, never grant", "red", size=11)
    d.box("ok", 380, 478, 200, 50, "ALLOWED", "green", size=14, bold=True)
    d.edge("req", "start")
    d.edge("start", "q1")
    d.edge("q1", "d1", "yes")
    d.edge("q1", "q2", "no")
    d.edge("q2", "d2", "no")
    d.edge("q2", "q3", "yes")
    d.edge("q3", "d3", "no")
    d.edge("q3", "ok", "yes")
    d.box("n1", 30, 388, 290, 140,
          "Exam one-liners\nExplicit DENY > explicit ALLOW > implicit deny.\n"
          "Root user ignores IAM policies\n(but not SCPs in an Organization).\n"
          "Cross-account: BOTH sides must allow\n(identity policy in your account AND\nresource policy in theirs).",
          "white", size=10, align="left")
    d.box("n2", 30, 60, 290, 110,
          "Example\nGroup Developers: Allow s3:*\nalice's inline policy: Deny s3:DeleteBucket\n"
          "→ alice can do everything in S3\n   EXCEPT delete buckets.", "white", size=10, align="left")
    return d


def access_methods():
    d = Diagram("iam-04-access-methods", 960, 520, "Three ways to talk to AWS, and which credentials each one uses")
    d.box("you", 20, 200, 150, 70, "You\n(IAM user)", "gray", shape="ellipse", size=12)
    d.box("console", 230, 60, 300, 100,
          "1. AWS Management Console\nbrowser · sign in with\naccount ID/alias + username + password\n+ MFA code", "blue", size=11)
    d.box("cli", 230, 186, 300, 100,
          "2. AWS CLI (terminal) / SDK (code)\nAccess key ID (AKIA…) + Secret access key\nset with: aws configure\nstored in ~/.aws/credentials", "green", size=11)
    d.box("shell", 230, 312, 300, 100,
          "3. AWS CloudShell\nterminal INSIDE the console (>_ icon)\nuses your console login, NO keys needed\nCLI v2 pre-installed, 1 GB $HOME per region", "purple", size=11)
    d.box("api", 620, 186, 140, 100, "AWS APIs\n(HTTPS)\nevery click and\nevery command\nis an API call", "orange", size=11)
    d.box("iam", 800, 186, 140, 100, "IAM checks\nwho? (authN)\nallowed? (authZ)", "red", size=11)
    d.edge("you", "console")
    d.edge("you", "cli")
    d.edge("you", "shell")
    d.edge("console", "api")
    d.edge("cli", "api")
    d.edge("shell", "api")
    d.edge("api", "iam")
    d.box("n", 20, 432, 920, 72,
          "Access keys = a password for the CLI. The secret is shown ONCE at creation; max 2 keys per user (so you can rotate).\n"
          "Never share them, never commit them to Git, never put them on EC2 (use a role). If leaked: deactivate → create new → delete old.\n"
          "CloudShell and EC2 roles give TEMPORARY credentials instead (key IDs start with ASIA, plus a session token).",
          "yellow", size=11, align="left", bold_first=False)
    return d


def role_assume():
    d = Diagram("iam-05-role-assume", 960, 620, "IAM role: temporary permissions for an AWS service (EC2 → S3 example)")
    d.box("ec2", 20, 90, 200, 90, "EC2 instance\napp runs: aws s3 ls\n(no keys on disk!)", "orange", size=11)
    d.box("prof", 20, 220, 200, 70, "Instance profile\ncontainer that attaches\nthe role to EC2", "gray", size=11)
    d.box("imds", 20, 330, 200, 80, "Instance metadata (IMDS)\n169.254.169.254\nSDK/CLI read creds here", "gray", size=10)
    d.group("rolebox", 290, 60, 360, 350, "Role: ec2-s3-read", "purple")
    d.box("trust", 310, 96, 320, 130,
          "Trust policy (WHO may assume)\n\"Effect\": \"Allow\",\n\"Principal\": {\"Service\": \"ec2.amazonaws.com\"},\n"
          "\"Action\": \"sts:AssumeRole\"\n\nresource-based policy on the role", "white", size=10, align="left")
    d.box("perm", 310, 244, 320, 150,
          "Permissions policy (WHAT it may do)\n\"Effect\": \"Allow\",\n\"Action\": [\"s3:GetObject\", \"s3:ListBucket\"],\n"
          "\"Resource\": \"arn:aws:s3:::reports*\"\n\ne.g. AmazonS3ReadOnlyAccess\n(identity-based, managed or inline)", "white", size=10, align="left")
    d.box("sts", 720, 90, 220, 110, "AWS STS\n(Security Token Service)\nsts:AssumeRole returns\ntemporary credentials", "blue", size=11)
    d.box("creds", 720, 230, 220, 120, "Temporary credentials\nAccessKeyId (ASIA…)\nSecretAccessKey\nSessionToken\nexpire (15 min – 12 h;\nEC2 rotates them for you)", "green", size=10)
    d.box("s3", 720, 380, 220, 60, "S3 bucket: reports\nrequest allowed", "orange", size=11)
    d.edge("ec2", "prof", "has")
    d.edge("prof", "rolebox", "points to")
    d.edge("rolebox", "sts", "AssumeRole")
    d.edge("sts", "creds")
    d.edge("creds", "imds", "delivered to the instance", points=[(690, 330), (690, 436), (120, 436)])
    d.edge("imds", "ec2", points=[(8, 370), (8, 135)])
    d.edge("creds", "s3", "sign request")
    d.box("n", 20, 470, 920, 130,
          "User vs role\nUser = one person, long-term credentials (password / access keys).   Role = no long-term credentials, anyone TRUSTED can wear it for a while.\n"
          "Common roles: EC2 instance role · Lambda execution role · ECS task role · cross-account access · federation / SSO (IAM Identity Center).\n"
          "To attach a role to EC2 you need iam:PassRole.  A role has TWO policies: trust (who) + permissions (what).\n"
          "Trap: a role does NOT need access keys, and you never store keys on an instance; you can swap the role on a running instance.",
          "yellow", size=11, align="left")
    return d


def mfa_password():
    d = Diagram("iam-06-mfa-password", 960, 470, "Protecting sign-in: password policy + MFA")
    d.box("pw", 20, 50, 440, 260,
          "Password policy (account settings, for IAM users)\n"
          "• minimum length (default 8, can set 6–128)\n"
          "• require uppercase / lowercase / numbers /\n   non-alphanumeric characters (! @ # …)\n"
          "• allow users to change their own password\n"
          "• password expiry (e.g. every 90 days)\n"
          "• prevent password re-use (remember last 1–24)\n"
          "• require admin reset after expiry\n"
          "Does NOT apply to the root user or to access keys", "blue", size=11, align="left")
    d.box("eq", 480, 50, 460, 70, "MFA = something you KNOW (password)\n+ something you HAVE (a device)", "green", size=13)
    d.box("m1", 480, 136, 148, 120, "Virtual MFA\nphone app:\nGoogle Authenticator,\nAuthy, Microsoft\nAuthenticator", "white", size=10)
    d.box("m2", 636, 136, 148, 120, "FIDO2 security key\n/ passkey\nYubiKey, Touch ID,\nWindows Hello\n(phishing-resistant)", "white", size=10)
    d.box("m3", 792, 136, 148, 120, "Hardware TOTP\ntoken\nkey-fob that shows\na 6-digit code\n(third-party, e.g. Thales)", "white", size=10)
    d.box("why", 480, 270, 460, 40, "Password stolen? Attacker still needs your device.", "yellow", size=11)
    d.box("n", 20, 330, 920, 120,
          "Remember for the exam\nTurn on MFA for the ROOT user first, then for every IAM user. Up to 8 MFA devices per user (any mix).\n"
          "MFA protects console sign-in. For the CLI, use sts get-session-token with --serial-number and --token-code, and require it in policies\n"
          "with the condition \"aws:MultiFactorAuthPresent\": \"true\".  S3 MFA Delete can be enabled only by the root user.\n"
          "Lost MFA device: an admin removes (deactivates) it from the user, then the user registers a new one.",
          "yellow", size=11, align="left")
    return d


def security_tools():
    d = Diagram("iam-07-security-tools", 960, 470, "IAM security tools: credential report vs access advisor")
    d.box("cr", 20, 50, 450, 270,
          "IAM Credential Report  (ACCOUNT level)\n"
          "One CSV listing EVERY user in the account and the\nstatus of their credentials:\n"
          "• password enabled? last used? last changed?\n"
          "• MFA active?\n"
          "• access key 1 / 2 active? last rotated? last used?\n"
          "Use it to find: users without MFA, old keys (>90 days),\nunused passwords / keys → audits, compliance\n"
          "Console: IAM → Credential report → Download\n"
          "New report at most every 4 hours", "blue", size=11, align="left")
    d.box("aa", 490, 50, 450, 270,
          "IAM Access Advisor  (USER level)\n"
          "Tab on a user, group, role or policy:\n"
          "• which SERVICES its policies allow\n"
          "• when each service was LAST ACCESSED\n"
          "Use it to find permissions that are never used,\nthen remove them → least privilege\n"
          "Console: IAM → Users → <user> → Last accessed\n"
          "(this tab is what the course calls Access Advisor)\n"
          "History shown for up to 400 days", "green", size=11, align="left")
    d.box("hook", 20, 336, 920, 50,
          "Hook: Credential report = Census of the whole Country (account).   Access Advisor = Audit of one person (user).",
          "yellow", size=12, bold=True)
    d.box("aan", 20, 400, 920, 52,
          "Don't confuse with IAM Access ANALYZER: finds resources shared OUTSIDE your account (public S3 bucket, cross-account role),\n"
          "unused access, and can validate or generate policies from CloudTrail activity.",
          "orange", size=11, align="left", bold_first=False)
    return d


def shared_responsibility():
    d = Diagram("iam-08-shared-responsibility", 960, 400, "Shared responsibility model, applied to IAM")
    d.box("aws", 20, 50, 450, 230,
          "AWS is responsible for (security OF the cloud)\n"
          "• the infrastructure: global network security\n"
          "• the IAM service itself running and secure\n"
          "• configuration and vulnerability analysis\n   of its own systems\n"
          "• compliance validation (audits, certifications)",
          "orange", size=12, align="left")
    d.box("you", 490, 50, 450, 230,
          "YOU are responsible for (security IN the cloud)\n"
          "• users, groups, roles, policies: create, manage, monitor\n"
          "• enable and enforce MFA on all accounts\n"
          "• rotate access keys often\n"
          "• use IAM tools to apply the right permissions\n"
          "• analyse access patterns and review permissions\n   (credential report, access advisor, CloudTrail)",
          "blue", size=12, align="left")
    d.box("n", 20, 296, 920, 84,
          "If your access key leaks on GitHub, or a user has AdministratorAccess they don't need, that is YOUR fault, not AWS's.\n"
          "Exam phrase: \"who is responsible for managing IAM users and MFA?\" → the customer.",
          "yellow", size=12, align="left", bold_first=False)
    return d


# ---------------------------------------------------------------- 02 global infrastructure
def global_infra():
    d = Diagram("infra-01-regions-azs-edge", 960, 560, "AWS global infrastructure: region → AZs → data centers, plus edge locations")
    d.group("reg", 20, 44, 600, 330, "Region: ap-south-1 (Mumbai) · a cluster of data centers in one geographic area", "blue", align="left", size=12, icon="region")
    for i, (az, x) in enumerate([("ap-south-1a", 40), ("ap-south-1b", 236), ("ap-south-1c", 432)]):
        d.group(f"az{i}", x, 80, 172, 200, f"AZ {az}", "green", dashed=True, size=12)
        d.box(f"dc{i}a", x + 16, 112, 140, 40, "data center", "white", size=11, icon="server", icon_size=24)
        d.box(f"dc{i}b", x + 16, 162, 140, 40, "data center", "white", size=11, icon="server", icon_size=24)
        d.text(f"azn{i}", x + 6, 210, 160, 64, "own power, network\nand cooling; separate\nfrom the other AZs", size=10)
    d.edge("az0", "az1", both=True)
    d.edge("az1", "az2", both=True)
    d.box("azrule", 40, 294, 560, 66,
          "AZ facts: usually 3 per region (min 3, max 6) · each AZ = one or more discrete data centers\n"
          "far enough apart to survive a disaster, close enough for fast links · HA = run in ≥ 2 AZs",
          "yellow", size=11, align="left", bold_first=False)
    d.group("edge", 640, 44, 300, 330, "Edge locations / points of presence", "orange", align="left", size=12, icon="edge-location")
    d.box("e1", 660, 84, 260, 110,
          "400+ points of presence\n(edge locations + regional caches)\nin 90+ cities, 40+ countries\n"
          "content reaches users with\nlower latency", "white", size=11)
    d.box("e2", 660, 210, 260, 150,
          "Used by\n• CloudFront (CDN cache)\n• Route 53 (DNS)\n• Global Accelerator\n• S3 Transfer Acceleration\n"
          "• WAF / Shield at the edge", "white", size=11, align="left")
    d.box("choose", 20, 390, 450, 154,
          "How to choose a region (4 factors)\n1. Compliance: data governance and legal rules\n    (data may have to stay in a country)\n"
          "2. Proximity to customers: lower latency\n3. Available services: not every service or\n    feature is in every region\n"
          "4. Pricing: varies region to region", "purple", size=11, align="left")
    d.box("scope", 490, 390, 450, 154,
          "Global vs regional services\nGLOBAL: IAM · Route 53 · CloudFront · WAF\n"
          "REGIONAL (most services): EC2, VPC, EBS, RDS,\n    Lambda, Elastic Beanstalk, Rekognition …\n"
          "The console's region menu says \"Global\" for global ones.\n"
          "Region names: code (ap-south-1) + name (Mumbai)", "gray", size=11, align="left")
    return d


# ---------------------------------------------------------------- 03 EC2 fundamentals
def ec2_instance_types():
    d = Diagram("ec2-01-instance-types", 960, 520, "EC2 instance types: read the name, pick the family")
    d.box("name", 20, 50, 920, 100,
          "How to read  m5.2xlarge\nm = instance class (family)  ·  5 = generation (higher is newer)  ·  2xlarge = size inside the class\n"
          "Size: nano < micro < small < medium < large < xlarge < 2xlarge … (more vCPU, RAM, network)\n"
          "Suffixes you will see: g = AWS Graviton (ARM), a = AMD, i = Intel, d = local NVMe instance store, n = more network",
          "white", size=12, align="left", icon="ec2", icon_size=48)
    fams = [
        ("General purpose\nT, M, Mac", "balance of compute,\nmemory, network\n\nweb servers,\ncode repositories\nt2/t3.micro =\nfree tier", "blue"),
        ("Compute optimized\nC", "many fast CPUs\n\nbatch processing,\nmedia transcoding,\nHPC, ML inference,\ngaming servers,\nscientific modelling", "green"),
        ("Memory optimized\nR, X, z", "lots of RAM\n\nin-memory DBs\n(Redis), relational\nDBs, real-time big\ndata, BI", "orange"),
        ("Storage optimized\nI, D, H", "fast local storage,\nhigh IOPS\n\nOLTP DBs, NoSQL,\nRedis cache, data\nwarehousing,\ndistributed FS", "purple"),
        ("Accelerated\nP, G, Inf, Trn", "GPUs / ML chips\n\nML training and\ninference, graphics,\nvideo rendering", "yellow"),
    ]
    for i, (head, body, col) in enumerate(fams):
        x = 20 + i * 186
        d.box(f"fh{i}", x, 170, 174, 56, head, col, size=12)
        d.box(f"fb{i}", x, 232, 174, 190, body, "white", size=11, bold_first=False)
    d.box("hint", 20, 438, 920, 66,
          "Exam hook: \"R\" = RAM (memory), \"C\" = compute, \"I\" = I/O (storage), \"G\"/\"P\" = graphics/GPU, \"T\" = turbo/burstable.\n"
          "There is also an HPC Optimized family (Hpc). Compare all types on instances.vantage.sh (community site, not AWS).",
          "yellow", size=11, align="left", bold_first=False)
    return d


def ec2_security_groups():
    d = Diagram("ec2-02-security-groups", 960, 600, "Security groups: a stateful firewall around each instance (allow rules only)")
    d.box("you", 20, 100, 150, 60, "Your laptop\n203.0.113.10", "white", size=11, icon="client")
    d.box("web", 20, 230, 150, 60, "Internet users\n0.0.0.0/0", "white", size=11, icon="users")
    d.group("sg", 260, 50, 340, 300, "Security group  sg-web (attached to the instance)", "red", align="left", size=12)
    d.box("in", 280, 84, 300, 110,
          "Inbound rules\nSSH   TCP 22    203.0.113.10/32\nHTTP  TCP 80    0.0.0.0/0\nHTTPS TCP 443   0.0.0.0/0\n"
          "default: ALL inbound blocked", "green", size=11, align="left")
    d.box("ec2", 330, 210, 200, 54, "EC2 instance", "orange", size=12, icon="ec2-instance")
    d.box("out", 280, 276, 300, 60, "Outbound rules\ndefault: ALL outbound allowed", "blue", size=11, align="left")
    d.edge("you", "in", "ssh :22")
    d.edge("web", "in", "http/https", points=[(220, 260), (220, 160)])
    d.box("app", 700, 84, 240, 110, "EC2 in sg-app\ninbound: TCP 8080\nsource = sg-web\n(a security group, not an IP)", "orange", size=11, icon="ec2-instance")
    d.edge("ec2", "app", "allowed because the\nsource is sg-web", points=[(610, 237), (610, 139)])
    d.box("facts", 620, 210, 320, 140,
          "Facts\n• only ALLOW rules (no deny)\n• stateful: reply traffic is allowed back\n• rules reference IP/CIDR or another SG\n"
          "• locked to one region + VPC\n• many instances ↔ many SGs", "white", size=11, align="left")
    d.box("dbg", 20, 370, 440, 110,
          "Debugging rule\nTimeout (hangs) → security group / NACL / route problem\n\"Connection refused\" → SG let you in; the app\n"
          "is down or not listening on that port", "yellow", size=11, align="left")
    d.box("ports", 480, 370, 460, 110,
          "Ports to know\n22 SSH (and SFTP) · 21 FTP · 80 HTTP · 443 HTTPS\n3389 RDP (Windows) · 3306 MySQL/MariaDB/Aurora MySQL\n"
          "5432 PostgreSQL · 1521 Oracle · 1433 SQL Server", "purple", size=11, align="left")
    d.box("tip", 20, 496, 920, 88,
          "Good practice: keep a separate SG just for SSH access. A SG lives outside the instance: if traffic is blocked,\n"
          "the instance never sees it. In a VPC a SG works at the instance (ENI) level; a NACL works at the subnet level and is stateless.",
          "gray", size=11, align="left", bold_first=False)
    return d


def ec2_purchase_options():
    d = Diagram("ec2-03-purchase-options", 960, 640, "EC2 purchasing options (think of a hotel)")
    rows = [
        ("On-Demand", "walk in, pay full price", "pay per second (Linux/Windows, after the 1st minute),\nper hour for others · no commitment · highest cost",
         "short, unpredictable workloads", "blue"),
        ("Reserved Instances\n(1 or 3 years)", "book a room long in advance", "up to ~72% off · fixed instance type, region, tenancy, OS\nAll/Partial/No upfront · Regional or Zonal scope\nConvertible RI: change type, ~66% off · resell on RI Marketplace",
         "steady-state apps, databases", "green"),
        ("Savings Plans\n(1 or 3 years)", "promise to spend $X per hour", "up to ~72% off · commit to $/hour of usage\nEC2 Instance SP: locked to family + region, flexible size/OS/tenancy\nusage above the commitment = On-Demand price",
         "long workloads that change size", "green"),
        ("Spot Instances", "last-minute empty room, can be\nkicked out", "up to ~90% off · AWS can take it back with a\n2-minute warning when your max price < spot price",
         "batch, data analysis, image processing,\nCI, any fault-tolerant job (NOT databases)", "orange"),
        ("Dedicated Host", "rent a whole building", "a physical server just for you; you see sockets/cores\nOn-Demand or Reserved · most expensive",
         "BYOL (per-socket/core licences),\nstrict compliance", "red"),
        ("Dedicated Instance", "rooms in a building only\nyour company uses", "hardware not shared with other AWS accounts;\nmay share with your own instances; no control of placement",
         "isolation without host control", "purple"),
        ("Capacity Reservation", "book a room, pay even if\nyou never come", "reserve capacity in one AZ for any duration\nNO discount by itself (combine with RI/SP) · billed running or not",
         "short events that MUST get capacity", "gray"),
    ]
    d.text("h1", 20, 44, 170, 22, "Option", size=12, bold=True)
    d.text("h2", 196, 44, 190, 22, "Hotel analogy", size=12, bold=True)
    d.text("h3", 392, 44, 340, 22, "Key facts", size=12, bold=True)
    d.text("h4", 738, 44, 202, 22, "Use it for", size=12, bold=True)
    for i, (opt, hotel, facts, use, col) in enumerate(rows):
        y = 70 + i * 80
        d.box(f"o{i}", 20, y, 170, 72, opt, col, size=12)
        d.box(f"ho{i}", 196, y, 190, 72, hotel, "white", size=11, bold_first=False)
        d.box(f"f{i}", 392, y, 340, 72, facts, "white", size=10, align="left", bold_first=False)
        d.box(f"u{i}", 738, y, 202, 72, use, "white", size=10, bold_first=False)
    return d


def ec2_spot():
    d = Diagram("ec2-04-spot", 960, 420, "Spot requests and Spot Fleets")
    d.box("req", 20, 50, 300, 150,
          "Spot request\nyou set: max price, number of instances,\nlaunch spec, type: one-time or persistent,\nvalid from / until\n"
          "if spot price > your max price: you get a\n2-minute notice, then stop or terminate", "orange", size=11, align="left")
    d.icon("spot-ic", 276, 54, "ec2-spot", 36)
    d.box("one", 360, 50, 260, 66, "One-time request\nfulfilled once, then the request closes", "white", size=11)
    d.box("per", 360, 134, 260, 66, "Persistent request\nrelaunches instances when they are stopped", "white", size=11)
    d.edge("req", "one")
    d.edge("req", "per")
    d.box("cancel", 650, 50, 290, 150,
          "Trap: to stop spot instances for good\n1. CANCEL the spot request first\n(only open, active or disabled\nrequests can be cancelled)\n"
          "2. then TERMINATE the instances\nIf you terminate first, a persistent\nrequest just launches new ones.", "red", size=11, align="left")
    d.box("fleet", 20, 220, 920, 180,
          "Spot Fleet = a set of Spot Instances + (optional) On-Demand Instances, from several launch pools\n"
          "(pools = instance type + OS + AZ). It tries to meet the target capacity within your price limit.\n"
          "Allocation strategies:\n"
          "• lowestPrice: cheapest pool (cost optimisation, short workloads)\n"
          "• diversified: spread across all pools (great for availability and long workloads)\n"
          "• capacityOptimized: pools with the most spare capacity (fewer interruptions)\n"
          "• priceCapacityOptimized (recommended): most capacity first, then the lowest price among those",
          "blue", size=11, align="left")
    d.icon("fleet-ic", 892, 228, "spot-fleet", 36)
    return d


# ---------------------------------------------------------------- 04 EC2 associate
def ec2_ips():
    d = Diagram("ec2-05-ip-addresses", 960, 520, "Private IP, public IP and Elastic IP on EC2")
    d.box("inet", 20, 60, 180, 60, "Internet", "white", size=12, icon="internet")
    d.group("vpc", 240, 44, 700, 300, "VPC 10.0.0.0/16 (private network)", "gray", align="left", size=12, icon="vpc")
    d.box("a", 270, 90, 300, 110,
          "Instance A\nprivate IP 10.0.1.15 (fixed for its life)\npublic IP 13.233.x.x\n(CHANGES after stop → start)", "orange", size=11, icon="ec2-instance")
    d.box("b", 610, 90, 300, 110,
          "Instance B\nprivate IP 10.0.2.20\nElastic IP 52.66.x.x\n(fixed until you release it)", "orange", size=11, icon="ec2-instance")
    d.box("c", 440, 240, 300, 80, "Instance C\nprivate IP only (no public IP)\nreachable only inside the VPC", "orange", size=11, icon="ec2-instance")
    d.edge("inet", "a", "public IP")
    d.edge("a", "c", "private IPs talk\ninside the VPC", points=[(420, 280)])
    d.box("t1", 20, 360, 300, 144,
          "Public IP\nunique on the whole internet\nreachable from anywhere\nassigned from AWS's pool\nlost on stop/start", "blue", size=11)
    d.box("t2", 330, 360, 300, 144,
          "Private IP\nunique only inside its network\ntwo networks can reuse the same\nranges; leaves via NAT / proxy\nkept on stop/start", "green", size=11)
    d.box("t3", 640, 360, 300, 144,
          "Elastic IP\nstatic public IPv4 you own until released\nattach to one instance at a time; remap\non failure · max 5 per account (soft limit)\n"
          "all public IPv4 is billed (since Feb 2024)\nAvoid: use DNS or a load balancer", "yellow", size=11, icon="ec2-eip", icon_size=28, valign="top")
    return d


def placement_groups():
    d = Diagram("ec2-06-placement-groups", 960, 520, "Placement groups: cluster, spread, partition")
    d.group("cl", 20, 44, 290, 300, "Cluster", "red", size=13)
    d.group("rack", 40, 80, 250, 120, "one rack, one AZ", "white", dashed=True, size=11)
    for i in range(4):
        d.icon(f"c{i}", 58 + i * 58, 112, "ec2-instance", 40)
    d.text("cn", 30, 206, 270, 134,
           "same hardware, same AZ\n+ lowest latency, 10 Gbps+\n  between instances (enhanced\n  networking)\n"
           "− rack fails = ALL fail\nUse: HPC, big data jobs that\nmust finish fast", size=11, align="left")
    d.group("sp", 335, 44, 290, 300, "Spread", "green", size=13)
    for i in range(3):
        d.box(f"r{i}", 350 + i * 92, 80, 80, 92, f"rack {i + 1}", "white", size=11, valign="top")
        d.icon(f"ri{i}", 370 + i * 92, 110, "ec2-instance", 40)
    d.text("sn", 345, 180, 270, 160,
           "each instance on different hardware\n+ can span AZs; one failure hits\n  only one instance\n"
           "− max 7 instances per AZ\n  per group\nUse: a few critical instances\nthat must not fail together", size=11, align="left")
    d.group("pt", 650, 44, 290, 300, "Partition", "blue", size=13)
    for i in range(3):
        d.group(f"p{i}", 662 + i * 92, 80, 84, 112, f"partition {i + 1}", "white", dashed=True, size=10)
        d.icon(f"pe{i}a", 688 + i * 92, 104, "ec2-instance", 34)
        d.icon(f"pe{i}b", 688 + i * 92, 148, "ec2-instance", 34)
    d.text("pn", 660, 196, 270, 144,
           "partitions = separate racks\n+ up to 7 partitions per AZ, many\n  AZs, 100s of instances\n"
           "+ failure stays in one partition;\n  instance metadata tells the app\nUse: HDFS, HBase, Cassandra, Kafka", size=11, align="left")
    d.box("hook", 20, 360, 920, 144,
          "Exam hooks\n• \"lowest latency / highest network throughput between instances\" → Cluster\n"
          "• \"maximise availability, small number of critical instances\" → Spread\n"
          "• \"big distributed, partition-aware system (Hadoop, Cassandra, Kafka)\" → Partition\n"
          "• \"high-precision time, PTP clock (distributed DBs, financial timestamps)\" → Precision time (new 4th type)",
          "yellow", size=11, align="left")
    return d


def eni_hibernate():
    d = Diagram("ec2-07-eni-hibernate", 960, 540, "Elastic Network Interfaces (ENI) and EC2 Hibernate")
    d.group("az", 20, 44, 460, 300, "One AZ (an ENI is bound to its AZ)", "green", dashed=True, align="left", size=12)
    d.box("i1", 40, 84, 180, 60, "EC2 #1 (primary)", "orange", size=12, icon="ec2-instance")
    d.box("i2", 280, 84, 180, 60, "EC2 #2 (standby)", "orange", size=12, icon="ec2-instance")
    d.box("eth0", 40, 180, 180, 60, "eth0 (primary ENI)\n10.0.0.10", "blue", size=11, icon="eni")
    d.box("eth1", 160, 264, 180, 66, "eth1 (secondary ENI)\n10.0.0.50", "blue", size=11, icon="eni")
    d.edge("eth0", "i1")
    d.edge("eth1", "i1", "attached now")
    d.edge("eth1", "i2", "move on failover", dashed=True)
    d.box("enif", 500, 44, 440, 300,
          "An ENI is a virtual network card. It can have:\n• one primary private IPv4, plus secondary ones\n"
          "• one Elastic IP per private IPv4\n• one public IPv4\n• one or more security groups\n• a MAC address\n\n"
          "You can create ENIs on their own and attach or move\nthem between instances (in the same AZ) for failover:\n"
          "the private IP moves with the ENI.", "white", size=11, align="left")
    d.box("hib", 20, 360, 460, 164,
          "Hibernate\nstop → the RAM is written to the root EBS volume\nstart → the RAM is loaded back: processes keep\n"
          "running, the OS does not reboot (fast start)\nUse: long-running processes, apps slow to warm up", "purple", size=11, align="left")
    d.box("hibr", 500, 360, 440, 164,
          "Hibernate rules\n• root volume must be EBS, ENCRYPTED, and big\n  enough to hold the RAM\n"
          "• RAM must be < 150 GB · not for bare metal\n• On-Demand, Reserved and Spot instances\n"
          "• an instance cannot stay hibernated > 60 days", "yellow", size=11, align="left")
    return d


# ---------------------------------------------------------------- 05 EC2 storage
def storage_compare():
    d = Diagram("storage-01-ebs-instance-store-efs", 960, 580, "EC2 storage: EBS vs instance store vs EFS")
    d.group("az1", 20, 44, 450, 330, "AZ a", "green", dashed=True, align="left", size=12)
    d.group("az2", 490, 44, 450, 330, "AZ b", "green", dashed=True, align="left", size=12)
    d.box("e1", 50, 84, 150, 54, "EC2 #1", "orange", size=12, icon="ec2-instance")
    d.box("e2", 280, 84, 150, 54, "EC2 #2", "orange", size=12, icon="ec2-instance")
    d.box("e3", 520, 84, 150, 54, "EC2 #3", "orange", size=12, icon="ec2-instance")
    d.box("ebs1", 40, 190, 170, 64, "EBS volume\nnetwork drive, this AZ", "blue", size=11, icon="ebs-volume")
    d.box("is", 270, 190, 170, 64, "Instance store\ndisk on the host", "red", size=11, icon="server")
    d.edge("ebs1", "e1", "network")
    d.edge("is", "e2", "physical")
    d.box("ebs2", 510, 190, 170, 64, "EBS snapshot → new\nvolume in AZ b", "blue", size=11, dashed=True)
    d.edge("ebs1", "ebs2", "snapshot to move\nacross AZs", dashed=True, points=[(125, 290), (595, 290)])
    d.box("efs", 700, 190, 220, 64, "EFS file system\n(NFS, multi-AZ)\nmounted by many EC2s", "purple", size=11, icon="efs-fs")
    d.edge("efs", "e3", "mount")
    d.text("note", 40, 310, 880, 56,
           "EBS: one instance at a time (except io1/io2 Multi-Attach) and locked to its AZ.  Instance store: fastest, but data is lost on stop/terminate.\n"
           "EFS: hundreds of instances in many AZs share one file system.", size=11, align="left")
    d.box("c1", 20, 390, 300, 174,
          "EBS\n• network drive: some latency\n• persists after the instance stops\n• provisioned size + IOPS, billed for it\n"
          "• root volume deleted on terminate by\n  default; extra volumes kept\n• snapshots for backup", "blue", size=11, align="left")
    d.box("c2", 330, 390, 300, 174,
          "Instance store\n• physical disk on the host: best I/O\n  (millions of IOPS)\n• ephemeral: gone on stop/terminate\n  or hardware failure\n"
          "• use for buffer, cache, scratch,\n  temp data; back up yourself", "red", size=11, align="left")
    d.box("c3", 640, 390, 300, 174,
          "EFS\n• managed NFS (v4.1), Linux only (POSIX)\n• grows automatically, pay per GB used\n• about 3× the price of gp2\n"
          "• access controlled by a security group\n• use: content management, web\n  serving, shared data, WordPress", "purple", size=11, align="left")
    return d


def ebs_snapshots_ami():
    d = Diagram("storage-02-snapshots-ami", 960, 560, "EBS snapshots and AMIs")
    d.box("vol", 20, 60, 170, 60, "EBS volume\n(AZ a)", "blue", size=12, icon="ebs-volume")
    d.box("snap", 250, 60, 190, 60, "Snapshot\n(point in time,\nstored by AWS)", "yellow", size=11, icon="ebs-snapshot")
    d.box("vol2", 500, 30, 190, 54, "new volume in AZ b", "blue", size=11, icon="ebs-volume", icon_size=28)
    d.box("snap2", 500, 100, 190, 54, "copy in another region", "yellow", size=11, icon="ebs-snapshot", icon_size=28)
    d.edge("vol", "snap", "create\n(detach not needed,\nbut recommended)")
    d.edge("snap", "vol2", "restore")
    d.edge("snap", "snap2", "copy")
    d.box("feat", 720, 30, 220, 240,
          "Snapshot features\n• Snapshot Archive: ~75%\n  cheaper; restore takes\n  24–72 hours\n"
          "• Recycle Bin: rules keep\n  deleted snapshots/AMIs\n  1 day – 1 year\n• Fast Snapshot Restore:\n"
          "  full speed from the first\n  read; costs a lot", "white", size=11, align="left")
    d.text("hami", 20, 186, 680, 24, "Building and using an AMI (Amazon Machine Image)", size=13, bold=True)
    steps = [("1. launch EC2\nfrom an AMI", "orange"), ("2. install and\ncustomise", "orange"),
             ("3. STOP it\n(data integrity)", "red"), ("4. create AMI\n(makes EBS snapshots)", "yellow"),
             ("5. launch new\ninstances from it", "green")]
    for i, (s, col) in enumerate(steps):
        d.box(f"s{i}", 20 + i * 140, 216, 124, 64, s, col, size=11, bold_first=False)
        if i:
            d.edge(f"s{i - 1}", f"s{i}")
    d.box("ami", 20, 300, 450, 244,
          "AMI facts\n• a customised image: OS, software, config,\n  monitoring agents → faster boot\n"
          "• built for ONE region; copy it to use in\n  another region\n• sources: public AMIs (AWS), your own AMIs,\n"
          "  AWS Marketplace AMIs (someone sells them)\n• behind an EBS-backed AMI are EBS snapshots", "blue", size=11, align="left")
    d.icon("ami-ic", 418, 308, "ec2-ami", 44)
    d.box("trap", 490, 300, 450, 244,
          "Exam traps\n• move a volume to another AZ → snapshot,\n  then restore in the new AZ\n"
          "• encrypt an unencrypted volume → snapshot →\n  copy the snapshot with encryption on → create\n  a volume from it → attach (or restore with\n  encryption on)\n"
          "• golden AMI = pre-installed software, faster\n  ASG scale-out", "red", size=11, align="left")
    return d


def ebs_volume_types():
    d = Diagram("storage-03-ebs-volume-types", 960, 520, "EBS volume types: SSD for IOPS, HDD for throughput")
    cols = [
        ("gp3 / gp2\nGeneral Purpose SSD", "boot volumes, dev/test,\nvirtual desktops, medium DBs\n\ngp3: 1 GiB – 64 TiB, baseline\n3,000 IOPS + 125 MiB/s, raise\nindependently up to 80,000\nIOPS and 2,000 MiB/s\ngp2: 1 GiB – 16 TiB, IOPS tied\nto size (3 per GiB, burst 3,000,\nmax 16,000 at 5,334 GiB)", "blue"),
        ("io2 Block Express / io1\nProvisioned IOPS SSD", "critical DBs, sustained IOPS,\nor more than 80,000 IOPS\n\nio1: 4 GiB – 16 TiB, 64,000\nIOPS (Nitro; 32,000 others),\n50 IOPS per GiB\nio2 Block Express: 4 GiB –\n64 TiB, 256,000 IOPS, sub-ms,\n1,000 IOPS per GiB\nMulti-Attach supported", "green"),
        ("st1\nThroughput Optimized HDD", "big data, data warehouse,\nlog processing\n(large sequential reads)\n\n125 GiB – 16 TiB\nmax 500 MiB/s, 500 IOPS\nCANNOT be a boot volume", "orange"),
        ("sc1\nCold HDD", "data accessed rarely,\nlowest cost\n\n125 GiB – 16 TiB\nmax 250 MiB/s, 250 IOPS\nCANNOT be a boot volume", "gray"),
    ]
    for i, (h, b, col) in enumerate(cols):
        x = 20 + i * 232
        d.box(f"h{i}", x, 50, 220, 60, h, col, size=12, icon="ebs-gp3" if i == 0 else "ebs-volume", icon_size=26)
        d.box(f"b{i}", x, 116, 220, 220, b, "white", size=11, bold_first=False)
    d.box("ma", 20, 352, 450, 152,
          "Multi-Attach (io1/io2 only)\n• one volume attached to up to 16 instances\n  in the SAME AZ, each with read + write\n"
          "• needs a cluster-aware file system\n  (not ext4 or XFS)\n• use: clustered Linux apps (e.g. Teradata)", "green", size=11, align="left")
    d.box("enc", 490, 352, 450, 152,
          "EBS encryption (KMS, AES-256)\n• encrypts: data at rest, data moving between\n  the instance and the volume, all snapshots,\n"
          "  all volumes made from those snapshots\n• handled transparently, tiny latency impact\n• can be on by default per region (account setting)", "purple", size=11, align="left")
    return d


def efs_classes():
    d = Diagram("storage-04-efs", 960, 480, "EFS: modes, storage classes and availability")
    d.box("perf", 20, 50, 300, 180,
          "Performance mode (set at creation)\n• General Purpose (default):\n  latency-sensitive (web server, CMS)\n"
          "• Max I/O: higher latency, more\n  throughput, highly parallel\n  (big data, media processing)", "blue", size=11, align="left")
    d.box("thr", 330, 50, 300, 180,
          "Throughput mode\n• Bursting: throughput grows with\n  the size of the file system\n"
          "• Provisioned: set throughput apart\n  from storage size\n• Elastic: scales up and down with\n  the workload (unpredictable load)", "green", size=11, align="left")
    d.box("tier", 640, 50, 300, 180,
          "Storage classes (lifecycle policy\nmoves files after N days)\n• Standard: frequently accessed\n"
          "• Infrequent Access (EFS-IA): cheaper\n  storage, fee per read\n• Archive: read a few times a year,\n  ~50% cheaper than IA", "orange", size=11, align="left")
    d.box("std", 20, 250, 450, 110,
          "Regional (Standard) availability\ndata stored across multiple AZs\nuse for production", "purple", size=11, icon="efs-standard", icon_size=48)
    d.box("one", 490, 250, 450, 110,
          "One Zone\none AZ, backup on by default, works with IA\n(EFS One Zone-IA) · use for dev/test, backups", "gray", size=11, icon="efs-onezone", icon_size=48)
    d.box("save", 20, 376, 920, 88,
          "Cost: use the right storage class + lifecycle policy for up to ~90% savings.  Encryption at rest with KMS.\n"
          "EFS vs EBS in one line: EBS = one instance, one AZ, block disk.  EFS = many instances, many AZs, shared NFS, Linux only.",
          "yellow", size=11, align="left", bold_first=False)
    return d


# ---------------------------------------------------------------- 06 ELB + ASG
def elb_types():
    d = Diagram("elb-01-types", 960, 520, "Elastic Load Balancer types")
    cols = [
        ("Application LB\n(ALB, 2016)", "Layer 7\nHTTP, HTTPS, WebSocket,\nHTTP/2, gRPC\n\nroutes by path, host,\nheader, query string\ntargets: EC2, ECS tasks,\nLambda, private IPs\nfixed DNS name\nclient IP in X-Forwarded-For", "blue"),
        ("Network LB\n(NLB, 2017)", "Layer 4\nTCP, TLS, UDP\n\nmillions of requests/sec,\nultra-low latency\nONE static IP per AZ\n(can use Elastic IPs)\ntargets: EC2, private IPs,\nan ALB\nkeeps the client IP", "green"),
        ("Gateway LB\n(GWLB, 2020)", "Layer 3 (IP packets)\nGENEVE, port 6081\n\nsends all traffic through\na fleet of 3rd-party\nappliances: firewalls,\nIDS/IPS, deep packet\ninspection, then back\ntargets: EC2, private IPs", "purple"),
        ("Classic LB\n(CLB, 2009)", "Layer 4 + 7 (old gen)\nHTTP, HTTPS, TCP, SSL\n\nlegacy: do not use for\nnew work\none SSL certificate only\nhealth check TCP or HTTP", "gray"),
    ]
    for i, (h, b, col) in enumerate(cols):
        x = 20 + i * 232
        d.box(f"h{i}", x, 50, 220, 56, h, col, size=12, icon=["alb", "nlb", "gwlb", "clb"][i], icon_size=36)
        d.box(f"b{i}", x, 112, 220, 230, b, "white", size=11, bold_first=False)
    d.box("why", 20, 358, 450, 146,
          "Why a load balancer\n• one DNS name for the app; spreads load\n• health checks, stops sending to bad targets\n"
          "• SSL/TLS termination · stickiness\n• HA across AZs · public front, private back\n• managed: AWS patches and scales it", "yellow", size=11, align="left")
    d.box("pick", 490, 358, 450, 146,
          "Exam picks\n• HTTP routing, microservices, containers → ALB\n• extreme performance, TCP/UDP, static IP → NLB\n"
          "• inspect all traffic with appliances → GWLB\n• \"internet-facing\" or \"internal\": all types\n• health check: protocol + port + path, 200 OK", "red", size=11, align="left")
    return d


def alb_flow():
    d = Diagram("elb-02-alb-flow", 960, 600, "ALB request flow: listener → rules → target groups")
    d.box("user", 20, 70, 140, 60, "Users\n0.0.0.0/0", "white", size=11, icon="users")
    d.group("lbsg", 200, 44, 250, 320, "ALB (SG: 80/443 from anywhere)", "blue", size=12, icon="alb")
    d.box("lis", 220, 80, 210, 54, "Listener HTTPS :443\ncert from ACM (SNI)", "white", size=11)
    d.box("rules", 220, 150, 210, 140,
          "Rules (in order)\npath /api/* → tg-api\nhost img.example.com\n   → tg-img\nquery ?Platform=Mobile\n   → tg-mobile\ndefault → tg-web", "white", size=10, align="left")
    d.edge("user", "lis", "https")
    d.edge("lis", "rules")
    d.group("az", 500, 44, 440, 320, "Targets (SG: app port from the ALB's SG only)", "orange", size=12)
    d.box("tg1", 520, 84, 190, 60, "tg-web\nEC2 in an ASG", "white", size=11, icon="ec2-instances", icon_size=28)
    d.box("tg2", 730, 84, 190, 60, "tg-api\nECS tasks (dynamic ports)", "white", size=11)
    d.box("tg3", 520, 170, 190, 60, "tg-img\nLambda (request\n→ JSON event)", "white", size=11, icon="lambda-fn", icon_size=28)
    d.box("tg4", 730, 170, 190, 60, "tg-mobile\nprivate IPs (on-prem)", "white", size=11, icon="corp-dc", icon_size=28)
    d.edge("rules", "tg1")
    d.edge("rules", "tg3")
    d.text("hc", 520, 244, 400, 110,
           "Health checks are set per target group.\nThe app sees the ALB's IP as the source; the real client\n"
           "is in the headers X-Forwarded-For (IP),\nX-Forwarded-Port and X-Forwarded-Proto.", size=11, align="left")
    d.box("st", 20, 380, 300, 204,
          "Sticky sessions (CLB, ALB, NLB)\nsame client → same target\n• duration-based cookie made by\n  the LB: AWSALB (ALB), AWSELB (CLB)\n"
          "• application-based: custom cookie\n  from the app, or AWSALBAPP\n• reserved names: AWSALB,\n  AWSALBAPP, AWSALBTG\n• can unbalance the load", "purple", size=11, align="left")
    d.box("cz", 330, 380, 300, 204,
          "Cross-zone load balancing\nspread evenly over ALL targets\nin all AZs, not per AZ\n"
          "• ALB: on by default (can turn off\n  per target group), no inter-AZ fee\n• NLB, GWLB: off by default;\n  inter-AZ data billed if on\n"
          "• CLB: off by default, free if on", "green", size=11, align="left")
    d.box("ssl", 640, 380, 300, 204,
          "SSL/TLS and draining\n• certs from ACM or uploaded\n• SNI: many certs on one listener,\n  one per hostname (ALB, NLB,\n  CloudFront only; CLB = 1 cert)\n"
          "• deregistration delay (CLB:\n  connection draining) lets requests\n  finish: 1–3,600 s, default 300 s,\n  0 = off", "yellow", size=11, align="left")
    return d


def asg():
    d = Diagram("elb-03-asg", 960, 600, "Auto Scaling Group: keep the right number of healthy instances")
    d.box("cw", 20, 60, 200, 80, "CloudWatch alarm\ne.g. average CPU > 70%\nfor 5 minutes", "red", size=11, icon="cw-alarm")
    d.box("pol", 20, 180, 200, 80, "Scaling policy\nscale out: +2 instances\nscale in: −1 instance", "purple", size=11)
    d.edge("cw", "pol", "triggers")
    d.group("asg", 260, 44, 480, 250, "ASG across 2 AZs · min 2 · desired 3 · max 6", "orange", size=12, icon="asg-group")
    for i in range(3):
        d.box(f"e{i}", 290 + i * 150, 90, 120, 50, "EC2", "white", size=12, icon="ec2-instance")
    for i in range(3):
        d.box(f"n{i}", 290 + i * 150, 160, 120, 50, "new EC2", "white", size=11, dashed=True)
    d.text("nn", 280, 222, 450, 64,
           "scale out adds instances (up to max), scale in removes them (down to min).\nUnhealthy instances are terminated and replaced.", size=11)
    d.edge("pol", "asg", "changes desired")
    d.box("elb", 780, 90, 160, 80, "ELB\nnew instances\nare registered\nautomatically", "blue", size=11, icon="elb", icon_size=28)
    d.edge("elb", "e2", "health checks", both=True)
    d.box("lt", 20, 310, 300, 270,
          "Launch template (what to launch)\n• AMI + instance type\n• EC2 user data\n• EBS volumes\n• security groups\n• SSH key pair\n• IAM role (instance profile)\n"
          "• network + subnets\n• load balancer info\n(launch configurations are the old,\nretired way)", "blue", size=11, align="left")
    d.box("pols", 330, 310, 330, 270,
          "Scaling policy types\n• Target tracking: keep average CPU\n  at 40% (easiest)\n• Simple / step: alarm → add or remove\n  N units\n"
          "• Scheduled: known pattern (+10 at\n  5 PM Friday)\n• Predictive: forecasts load from\n  history and scales ahead\nGood metrics: CPUUtilization,\nRequestCountPerTarget, network in/out,\ncustom CloudWatch metrics", "green", size=11, align="left")
    d.box("cool", 670, 310, 270, 270,
          "Cooldown and facts\n• after a scaling action, a cooldown\n  (default 300 s) stops new launches/\n  terminations while metrics settle\n"
          "• use a ready-made (golden) AMI so\n  new instances serve faster\n• ASG is free: you pay for EC2\n• health checks: EC2 status or ELB", "yellow", size=11, align="left")
    return d


# ---------------------------------------------------------------- 07 RDS / Aurora / ElastiCache
def rds_replicas_multiaz():
    d = Diagram("rds-01-read-replicas-vs-multi-az", 960, 600, "RDS read replicas (scale reads) vs Multi-AZ (survive failure)")
    d.group("rr", 20, 44, 450, 330, "Read replicas: for READ SCALING", "green", size=13)
    d.box("app1", 40, 80, 410, 44, "App: writes to main, reports read from replicas", "white", size=11)
    d.box("m1", 40, 160, 130, 60, "Main DB\nread + write", "blue", size=11, icon="rds")
    d.box("r1", 220, 140, 110, 50, "replica\nsame AZ", "green", size=11)
    d.box("r2", 220, 200, 110, 50, "replica\nother AZ", "green", size=11)
    d.box("r3", 340, 170, 110, 50, "replica\nother region", "green", size=11)
    d.edge("m1", "r1", "ASYNC")
    d.edge("m1", "r2", "ASYNC")
    d.text("rrn", 30, 262, 430, 108,
           "• up to 15 replicas; same AZ, cross-AZ or cross-region\n• async = eventually consistent; SELECT only\n"
           "• a replica can be PROMOTED to its own DB\n• app needs each replica's connection string\n"
           "• cross-AZ replication in one region: no data fee", size=11, align="left")
    d.group("ma", 490, 44, 450, 330, "Multi-AZ: for DISASTER RECOVERY", "red", size=13)
    d.box("app2", 510, 80, 410, 44, "App uses ONE DNS name: mydb.xxxx.rds.amazonaws.com", "white", size=11)
    d.box("m2", 520, 170, 150, 60, "Primary\nAZ a", "blue", size=11, icon="rds")
    d.box("sb", 770, 170, 150, 60, "Standby\nAZ b\n(no traffic)", "gray", size=11, icon="rds")
    d.edge("m2", "sb", "SYNC")
    d.text("man", 500, 250, 430, 120,
           "• standby is not readable, not for scaling\n• automatic failover (DNS moves) on AZ, network,\n  instance or storage failure; no app change\n"
           "• a read replica CAN be set up as Multi-AZ\n• single-AZ → Multi-AZ: no downtime (snapshot,\n  restore in the new AZ, then sync)", size=11, align="left")
    d.box("cmp", 20, 390, 920, 194,
          "One-line picks\n\"Reporting/analytics slows the production DB\" → read replica, point the reports at it.\n"
          "\"DB must survive an AZ outage automatically\" → Multi-AZ.\n\"Read traffic in another region, and DR there\" → cross-region read replica (data transfer is billed).\n"
          "RDS engines: PostgreSQL, MySQL, MariaDB, Oracle, SQL Server, IBM Db2, Aurora.  Managed: patching, backups, PITR, monitoring,\n"
          "scaling, maintenance windows; storage on EBS; NO SSH (except RDS Custom).",
          "yellow", size=11, align="left")
    return d


def aurora():
    d = Diagram("rds-02-aurora", 960, 620, "Aurora: one shared, self-healing storage volume across 3 AZs")
    d.box("app", 20, 50, 920, 40, "Application", "white", size=12)
    d.box("we", 120, 110, 260, 50, "Writer endpoint\n(always points to the primary)", "blue", size=11)
    d.box("re", 580, 110, 260, 50, "Reader endpoint\n(load balances across replicas)", "green", size=11)
    d.box("w", 120, 190, 200, 54, "Primary (writer)", "blue", size=12, icon="aurora-instance")
    d.box("ra", 460, 190, 140, 54, "Replica 1", "green", size=11, icon="aurora-instance")
    d.box("rb", 620, 190, 140, 54, "Replica 2", "green", size=11, icon="aurora-instance")
    d.box("rc", 780, 190, 140, 54, "… up to 15", "green", size=11, icon="aurora-instance")
    d.edge("we", "w")
    d.edge("re", "rb")
    d.group("vol", 20, 270, 920, 130, "Shared storage volume: auto-expands in 10 GB steps, up to 256 TB", "orange", size=12)
    for i, az in enumerate(["AZ a", "AZ b", "AZ c"]):
        d.group(f"az{i}", 40 + i * 300, 300, 280, 90, az, "white", dashed=True, size=11)
        d.box(f"c{i}a", 60 + i * 300, 326, 110, 50, "copy", "yellow", size=11)
        d.box(f"c{i}b", 190 + i * 300, 326, 110, 50, "copy", "yellow", size=11)
    d.box("f1", 20, 416, 450, 188,
          "Facts\n• MySQL- and PostgreSQL-compatible, AWS-built\n• ~5× MySQL / ~3× PostgreSQL on RDS speed\n"
          "• 6 copies in 3 AZs: 4 of 6 needed to write,\n  3 of 6 to read; self-healing\n• replica lag in milliseconds; failover < 30 s\n"
          "• costs ~20% more than RDS, but more efficient\n• custom endpoints: a subset of replicas", "blue", size=11, align="left")
    d.box("f2", 490, 416, 450, 188,
          "Flavours\n• Replica auto scaling: add replicas on load\n• Serverless: capacity scales with use, pay per\n  second; infrequent or unpredictable load\n"
          "• Global Database: 1 primary + up to 10 read-only\n  regions, lag < 1 s, promote (DR) RTO < 1 min\n• Aurora ML: call SageMaker / Comprehend in SQL\n"
          "• Babelfish (PostgreSQL): understands T-SQL", "purple", size=11, align="left")
    return d


def rds_backup_proxy():
    d = Diagram("rds-03-backups-security-proxy", 960, 560, "RDS / Aurora backups, security and RDS Proxy")
    d.box("bk", 20, 50, 300, 230,
          "Backups\n• automated: daily full backup in the\n  backup window + transaction logs\n  every 5 min → point-in-time restore\n"
          "  (oldest backup … 5 min ago)\n• retention 1–35 days (RDS: 0 = off;\n  Aurora: cannot turn off)\n• manual snapshots: kept until you\n  delete them", "blue", size=11, align="left")
    d.box("rs", 330, 50, 300, 230,
          "Restore and clone\n• any restore creates a NEW DB\n• RDS MySQL from S3: DB backup file\n  → S3 → new RDS instance\n"
          "• Aurora MySQL from S3: Percona\n  XtraBackup → S3 → new cluster\n• Aurora clone: copy-on-write, faster\n  than snapshot+restore (staging DB)\n"
          "• stopped DB still pays storage:\n  snapshot + delete to save", "green", size=11, align="left")
    d.box("sec", 640, 50, 300, 230,
          "Security\n• at rest: KMS, chosen at launch;\n  unencrypted primary → replicas\n  can't be encrypted\n"
          "• encrypt existing DB: snapshot →\n  copy encrypted → restore\n• in flight: TLS by default\n• IAM database authentication\n• security groups · audit logs →\n  CloudWatch Logs", "red", size=11, align="left")
    d.box("lam", 20, 310, 180, 160, "Many Lambda\nfunctions / apps\nopening and\nclosing\nconnections", "orange", size=11, icon="lambda-fn")
    d.box("px", 290, 330, 200, 120, "RDS Proxy\npools and shares\nconnections\n(VPC only,\nnever public)", "purple", size=11, icon="rds-proxy")
    d.box("db", 580, 350, 160, 80, "RDS / Aurora", "blue", size=12, icon="rds")
    d.edge("lam", "px", "100s of\nconnections")
    d.edge("px", "db", "few pooled\nconnections")
    d.box("pxf", 760, 310, 180, 234,
          "RDS Proxy facts\n• less CPU/RAM\n  stress on the DB\n• failover up to\n  66% faster\n• serverless, multi-AZ\n"
          "• no code change\n  (new endpoint)\n• enforces IAM auth;\n  creds in Secrets\n  Manager", "yellow", size=11, align="left")
    d.box("st", 20, 490, 720, 54,
          "Storage auto scaling: grows when free space < 10%, low for ≥ 5 min, and 6 h since the last change; set a max threshold.",
          "gray", size=11, align="left", bold_first=False)
    return d


def elasticache():
    d = Diagram("rds-04-elasticache", 960, 600, "ElastiCache: an in-memory cache in front of the database")
    d.box("app", 20, 120, 160, 70, "Application", "orange", size=12, icon="ec2-instance")
    d.box("cache", 330, 60, 200, 70, "ElastiCache\nRedis / Memcached\n/ Valkey", "red", size=11, icon="elasticache")
    d.box("db", 330, 200, 200, 70, "RDS database", "blue", size=12, icon="rds")
    d.edge("app", "cache", "1. read: hit?")
    d.edge("app", "db", "2. miss: read DB")
    d.edge("db", "cache", "3. write result\nto cache", dashed=True, points=[(600, 235), (600, 95)])
    d.box("pat", 640, 50, 300, 230,
          "Caching patterns\n• Lazy loading (cache-aside): fill\n  the cache on a miss; data can be\n  stale; only requested data cached\n"
          "• Write-through: update the cache\n  whenever the DB is written; never\n  stale; writes are slower\n• TTL on keys: limit staleness\n"
          "• Session store: user sessions in\n  the cache → app becomes stateless", "white", size=11, align="left")
    d.text("why", 20, 290, 600, 44,
           "Why: very low latency, takes read load off the DB, makes the app stateless. Cost: you must change app code.", size=11, align="left")
    d.box("redis", 20, 344, 450, 172,
          "Redis (and Valkey)\n• Multi-AZ with automatic failover\n• read replicas to scale reads, HA\n• durable: AOF persistence\n"
          "• backup and restore\n• data types: sets, sorted sets\n  (sorted set = gaming leaderboard)", "red", size=11, align="left", icon="redis", icon_size=40, valign="top")
    d.box("mem", 490, 344, 450, 172,
          "Memcached\n• multi-node partitioning (sharding)\n• NO replication, no high availability\n• not persistent (data lost on failure)\n"
          "• backup and restore only in serverless\n• multi-threaded\n• pick it for a simple, disposable cache", "gray", size=11, align="left", icon="memcached", icon_size=40, valign="top")
    d.box("sec", 20, 530, 920, 54,
          "Security: IAM policies for the AWS API · Redis AUTH (password/token) + TLS in flight · IAM auth for Redis · Memcached: SASL · security groups.",
          "yellow", size=11, align="left", bold_first=False)
    return d



# ---------------------------------------------------------------- Route 53 (course section 10)

def r53_dns_resolution():
    d = Diagram("r53-01-dns-resolution", 960, 600, "How a DNS query reaches Route 53 (the authoritative name server)")
    d.box("br", 20, 60, 170, 70, "Browser / client\nwants example.com", "white", size=11, icon="client")
    d.box("res", 260, 60, 220, 70, "DNS resolver (recursive)\nyour ISP or company,\ncaches answers for the TTL", "yellow", size=11)
    d.edge("br", "res", "1 example.com?")
    d.box("root", 560, 50, 380, 52, "Root name server (managed by IANA, part of ICANN)\nanswer: ask the .com servers", "gray", size=11)
    d.box("tld", 560, 116, 380, 52, "TLD name server (.com, run by the registry)\nanswer: NS records for example.com", "gray", size=11)
    d.box("r53", 560, 182, 380, 64, "Route 53 = AUTHORITATIVE name server\nfor example.com (your hosted zone)\nanswer: A 9.10.11.12, TTL 300", "orange", size=11, icon="route53", icon_size=36)
    d.edge("res", "root", "2", points=[(510, 95), (510, 76)])
    d.edge("res", "tld", "3", points=[(510, 95), (510, 142)])
    d.edge("res", "r53", "4", points=[(510, 95), (510, 214)])
    d.box("web", 260, 180, 220, 60, "Web server\n9.10.11.12", "white", size=11, icon="ec2-instance", icon_size=28)
    d.edge("br", "web", "5 HTTP to the IP", points=[(105, 210)])
    d.text("fq", 20, 262, 920, 26, "Anatomy of a name:  http :// api . www . example . com .", size=13, bold=True)
    d.box("f1", 20, 292, 180, 62, "Protocol\nhttp", "white", size=11)
    d.box("f2", 210, 292, 180, 62, "Subdomain\napi.www", "white", size=11)
    d.box("f3", 400, 292, 180, 62, "Second-level domain (SLD)\nexample", "white", size=11)
    d.box("f4", 590, 292, 170, 62, "Top-level domain (TLD)\n.com .us .in .gov .org", "white", size=10)
    d.box("f5", 770, 292, 170, 62, "Root\nthe final dot \".\"", "white", size=11)
    d.text("fqdn", 20, 358, 920, 22, "FQDN (fully qualified domain name) = api.www.example.com.  (every label up to the root)", size=11, italic=True)
    d.box("jobs", 20, 392, 460, 192,
          "Route 53 does three jobs (any combination)\n1. Domain registration (it is a registrar)\n2. DNS routing: authoritative DNS for your\n   hosted zones; you update the records\n"
          "3. Health checking of your resources\nGlobal service · name = DNS port 53\n100% availability SLA (course; see section 1)", "blue", size=11, align="left")
    d.box("terms", 500, 392, 440, 192,
          "Terms\n• Registrar: sells names (Route 53, GoDaddy, Cloudflare)\n• Registry: owns a TLD, keeps its database\n• Zone file / hosted zone: holds the DNS records\n"
          "• Name server: answers DNS queries; either\n  authoritative (Route 53) or recursive (resolver)\n• Records: A, AAAA, CNAME, NS, MX, TXT, ...", "white", size=11, align="left")
    return d


def r53_records_zones():
    d = Diagram("r53-02-records-hosted-zones", 960, 600, "Records, hosted zones and TTL")
    d.box("rec", 20, 50, 440, 170,
          "A record has 5 parts\n• Name: example.com or app.example.com\n• Type: A, AAAA, CNAME, NS, ...\n• Value: 12.34.56.78\n"
          "• Routing policy: how Route 53 answers queries\n• TTL (time to live): seconds a resolver may cache it", "white", size=11, align="left")
    d.box("types", 480, 50, 460, 170,
          "Record types to know\nA → IPv4 · AAAA → IPv6\nCNAME → another hostname (never at the zone apex)\nNS → name servers of the hosted zone\n"
          "Also: CAA DS HTTPS MX NAPTR PTR SOA SPF\nSRV SSHFP SVCB TLSA TXT (SPF: use TXT now)", "blue", size=11, align="left")
    d.group("pub", 20, 236, 440, 180, "Public hosted zone: answers the internet", "green", icon="r53-hosted-zone")
    d.box("pq", 40, 276, 180, 50, "Client on internet\napp.example.com?", "white", size=10, icon="users", icon_size=24)
    d.box("pa", 250, 276, 190, 50, "Public IP / ALB /\nCloudFront / S3", "white", size=10)
    d.edge("pq", "pa", "54.22.33.44")
    d.text("pn", 40, 336, 400, 74, "e.g. application1.mypublicdomain.com\nRoute 53 gives 4 name servers; put them at\nyour registrar (any registrar works)", size=10)
    d.group("pri", 480, 236, 460, 180, "Private hosted zone: answers only inside VPCs", "purple", icon="vpc")
    d.box("vq", 500, 276, 190, 50, "EC2 in the VPC\ndb.example.internal?", "white", size=10, icon="ec2-instance", icon_size=24)
    d.box("va", 720, 276, 200, 50, "Private IP\n10.0.0.35", "white", size=10)
    d.edge("vq", "va")
    d.text("vn", 500, 336, 420, 74, "e.g. application1.company.internal\none or more VPCs; VPC needs enableDnsHostnames\nand enableDnsSupport = true · $0.50/month per zone", size=10)
    d.box("hi", 20, 432, 300, 150, "High TTL (e.g. 24 h)\n• less traffic to Route 53 (cheaper)\n• records may be out of date longer", "yellow", size=11, align="left")
    d.box("lo", 330, 432, 300, 150, "Low TTL (e.g. 60 s)\n• more traffic to Route 53 ($$)\n• records out of date for less time\n• easy to change records", "orange", size=11, align="left")
    d.box("ttl", 640, 432, 300, 150, "TTL rules\n• mandatory on every non-alias\n  record (no default)\n• alias: you can't set it\n• lower it before a change, wait\n  the old TTL, then change", "red", size=11, align="left")
    return d


def r53_cname_alias():
    d = Diagram("r53-03-cname-vs-alias", 960, 600, "CNAME vs Alias: pointing a name at an AWS resource")
    d.box("cn", 20, 50, 450, 200,
          "CNAME (standard DNS)\n• hostname → ANY other hostname\n  app.mydomain.com → blabla.anything.com\n• NOT at the zone apex (root, mydomain.com)\n"
          "• no other record may share its name\n• target must resolve (A/AAAA) · you set the TTL\n• queries are charged", "white", size=11, align="left")
    d.box("al", 490, 50, 450, 200,
          "Alias (Route 53 extension to DNS)\n• hostname → AWS resource or a record\n  in the same hosted zone\n• works at the ROOT and on subdomains\n"
          "• type A/AAAA for AWS resources\n• follows the resource's IP changes itself\n• no TTL to set · free queries to AWS resources\n• health: Evaluate Target Health", "green", size=11, align="left")
    d.box("ex", 20, 266, 920, 54,
          "example.com   A   ALIAS → MyALB-123456789.us-east-1.elb.amazonaws.com   (AWS-managed; its IPs change, the alias keeps up)", "yellow", size=11)
    d.text("tg", 20, 330, 920, 24, "Alias targets (AWS docs list)", size=13, bold=True)
    targets = [("elb", "Elastic Load\nBalancer"), ("cloudfront", "CloudFront\ndistribution"), ("api-gateway", "API Gateway\nAPI"),
               ("beanstalk", "Beanstalk\nenvironment"), ("s3", "S3 static\nwebsite bucket"), ("vpc-endpoints", "VPC interface\nendpoint"),
               ("global-accelerator", "Global\nAccelerator"), ("route53", "Record in same\nhosted zone"), ("app-runner", "App Runner\nservice"),
               ("appsync", "AppSync\ndomain name"), ("opensearch", "OpenSearch\nService")]
    for i, (ic, lab) in enumerate(targets):
        x = 20 + (i % 6) * 154
        y = 360 + (i // 6) * 70
        d.box(f"t{i}", x, y, 146, 60, lab, "blue", size=10, bold_first=False, icon=ic, icon_size=30)
    d.box("no", 790, 430, 150, 60, "NOT an EC2\npublic DNS name", "red", size=11)
    d.box("rule", 20, 506, 920, 78,
          "Exam rule of thumb\nRoot domain (example.com) → AWS resource: Alias (CNAME is impossible at the apex).\n"
          "Subdomain → non-AWS hostname: CNAME.   Subdomain → AWS resource: Alias preferred (free, auto-updates).", "orange", size=11, align="left")
    return d


def r53_health_checks():
    d = Diagram("r53-04-health-checks", 960, 640, "Route 53 health checks: endpoint, calculated, CloudWatch alarm")
    d.group("ep", 20, 46, 450, 330, "1. Endpoint health check (public endpoints)", "green")
    for i, reg in enumerate(["us-east-1", "eu-west-1", "sa-east-1"]):
        d.box(f"hc{i}", 40 + i * 140, 84, 130, 44, f"Health checker\n{reg}", "white", size=10)
    d.box("alb", 150, 176, 190, 50, "Your endpoint\nALB / IP / domain", "white", size=11, icon="alb", icon_size=28)
    for i in range(3):
        d.edge(f"hc{i}", "alb")
    d.text("ept", 30, 230, 430, 144,
           "• checkers in many locations (course: about 15);\n  custom list = at least 3 Regions\n• interval 30 s, or 10 s (fast, extra cost)\n"
           "• failure threshold: 3 by default\n• HTTP, HTTPS, TCP · healthy = 2xx or 3xx\n• connect in 4 s, respond in 2 s after connect\n"
           "• optional string match in first 5,120 bytes\n• > 18% of checkers say healthy → HEALTHY", size=10, align="left")
    d.group("calc", 490, 46, 450, 200, "2. Calculated health check", "blue")
    d.box("par", 620, 80, 190, 40, "Parent health check", "white", size=11)
    for i in range(3):
        d.box(f"ch{i}", 510 + i * 145, 140, 130, 40, f"Child check {i + 1}", "white", size=10)
        d.edge("par", f"ch{i}")
    d.text("calct", 500, 186, 430, 58, "healthy if ALL (AND), ONE OR MORE (OR) or at least x of y\nchildren are healthy · up to 255/256 children\nuse: maintenance without failing every check", size=10, align="left")
    d.group("cw", 490, 262, 450, 200, "3. CloudWatch alarm health check", "purple")
    d.box("vpc", 510, 300, 170, 60, "Private resource\n(VPC / on-premises)", "white", size=10, icon="vpc", icon_size=28)
    d.box("alarm", 720, 300, 200, 60, "CloudWatch metric\n+ alarm", "white", size=10, icon="cw-alarm", icon_size=28)
    d.edge("vpc", "alarm", "metric")
    d.text("cwt", 500, 366, 430, 94, "Health check watches the alarm's data stream:\nOK = healthy, ALARM = unhealthy (insufficient\ndata: choose healthy / unhealthy / last known)\nUse for private resources: checkers are outside the VPC", size=10, align="left")
    d.box("fw", 20, 392, 450, 70, "Firewall: allow inbound from Route 53 health checker IPs\nip-ranges.json, service ROUTE53_HEALTHCHECKS\n(or prefix list com.amazonaws.<region>.route53-healthchecks)", "yellow", size=10, align="left")
    d.box("use", 20, 478, 920, 146,
          "How health checks drive DNS failover\n• Attach a health check to records (failover, weighted, latency, geolocation, geoproximity, multivalue...): unhealthy ones are left out.\n"
          "• A record with no health check is always treated as healthy. If every record in the group is unhealthy, Route 53 treats them all as healthy.\n"
          "• Alias records: set Evaluate Target Health = Yes so the alias follows the health of the ELB / records it points to.\n"
          "• HTTPS checks don't validate the TLS certificate. Health checks run on a schedule, not when a query arrives. They publish CloudWatch metrics.", "orange", size=11, align="left")
    return d


def r53_policies_overview():
    d = Diagram("r53-05-routing-policies", 960, 640, "Routing policies: how Route 53 chooses the answer (DNS answers, it does not route traffic)")
    pols = [
        ("Simple", "one record, one or many values\nall values in random order;\nclient picks one · values not\nhealth checked", "white"),
        ("Weighted", "share = weight / sum of weights\nweights 0-255 · 0 = stop\nall 0 = all equal · health checks\nA/B tests, region split", "blue"),
        ("Failover", "active-passive: primary +\nsecondary · primary needs a\nhealth check (or Evaluate\nTarget Health on an alias)", "red"),
        ("Latency", "lowest latency between user\nand AWS Region (measured, not\ndistance) · health checks", "green"),
        ("Geolocation", "user's continent / country /\nUS state · most specific wins\nadd a Default record or get\n\"no answer\" · health checks", "yellow"),
        ("Geoproximity", "distance user ↔ resource,\nshifted by bias -99..+99\nAWS Region / Local Zone or\nlat-long · Traffic Flow not\nneeded since Jan 2024", "orange"),
        ("IP-based", "client IP CIDR → location\n(CIDR collection) · ISP\nrouting, cut transit cost\nnot in private hosted zones", "purple"),
        ("Multivalue answer", "up to 8 healthy records,\nrandom · health checks\nnot a substitute for an ELB\nno alias multivalue", "gray"),
        ("AZ-affinity (newer)", "prefer resources in the same\nAZ / Zone Group / Region as\nthe caller (in the AWS docs,\nnot in the course)", "white"),
    ]
    for i, (h, b, col) in enumerate(pols):
        x = 20 + (i % 3) * 312
        y = 50 + (i // 3) * 150
        d.box(f"p{i}", x, y, 300, 138, f"{h}\n{b}", col, size=11)
    d.box("note", 20, 506, 920, 118,
          "Exam picks\n• Send 10% to the new version → Weighted · DR site only when primary fails → Failover · fastest Region → Latency\n"
          "• Show French site / respect distribution rights by country → Geolocation · move more users to one Region → Geoproximity bias\n"
          "• Users from a known ISP / IP range → IP-based · several healthy IPs, client-side → Multivalue · one server → Simple\n"
          "• Weighted, failover, latency, geolocation, geoproximity, multivalue: records share the same name and type", "yellow", size=11, align="left")
    return d


def r53_routing_examples_1():
    d = Diagram("r53-06-weighted-failover-latency", 960, 600, "Weighted, failover and latency routing in pictures")
    d.box("r1", 20, 60, 130, 60, "Route 53", "white", size=12, icon="route53", icon_size=30)
    for i, (w, pct) in enumerate([(70, "70%"), (20, "20%"), (10, "10%")]):
        d.box(f"w{i}", 260, 46 + i * 52, 180, 44, f"EC2 weight {w} → {pct}", "blue", size=11)
        d.edge("r1", f"w{i}")
    d.text("wt", 450, 46, 490, 150, "Weighted: traffic = 70 / (70+20+10).\nWeights need not add to 100. Max 100 weighted\nrecords with the same name and type.\nWeight 0 = no traffic (used only if every\nnonzero record is unhealthy); all 0 = equal.", size=11, align="left")
    d.box("r2", 20, 236, 130, 60, "Route 53", "white", size=12, icon="route53", icon_size=30)
    d.box("pri", 260, 220, 200, 44, "Primary (EC2)", "green", size=11, icon="ec2-instance", icon_size=26)
    d.box("sec", 260, 280, 200, 44, "Secondary (DR)", "gray", size=11, icon="ec2-instance", icon_size=26)
    d.edge("r2", "pri", "healthy?")
    d.edge("r2", "sec", "if primary\nunhealthy", dashed=True)
    d.text("ft", 480, 220, 460, 110, "Failover (active-passive): one primary and one\nsecondary record. Give the primary a health check\n(or Evaluate Target Health on an alias); without it\nRoute 53 assumes it is healthy and never fails over.\nWorks in private hosted zones too.", size=11, align="left")
    d.box("u1", 20, 400, 150, 50, "User in Germany", "white", size=11, icon="users", icon_size=24)
    d.box("u2", 20, 480, 150, 50, "User in India", "white", size=11, icon="users", icon_size=24)
    d.box("ra", 300, 390, 200, 50, "ALB us-east-1", "green", size=11, icon="alb", icon_size=26)
    d.box("rb", 300, 490, 200, 50, "ALB ap-southeast-1", "green", size=11, icon="alb", icon_size=26)
    d.edge("u1", "ra", "lowest latency")
    d.edge("u2", "rb")
    d.text("lt", 520, 380, 420, 180, "Latency: Route 53 picks the Region with the\nlowest measured latency between the user and AWS\nRegions, not the nearest one. A German user can\nget a US Region. Latency data changes over time.\nAdd health checks for failover.", size=11, align="left")
    return d


def r53_routing_examples_2():
    d = Diagram("r53-07-geo-ip-multivalue", 960, 620, "Geolocation, geoproximity, IP-based and multivalue routing")
    d.group("geo", 20, 46, 450, 270, "Geolocation (where the USER is)", "yellow")
    d.box("g1", 40, 84, 200, 44, "Country: Germany\nA 11.22.33.44", "white", size=10)
    d.box("g2", 250, 84, 200, 44, "Continent: Europe\nA 55.66.77.88", "white", size=10)
    d.box("g3", 40, 138, 200, 44, "US state: California\nA 22.33.44.55", "white", size=10)
    d.box("g4", 250, 138, 200, 44, "Default (*)\nA 99.11.22.33", "white", size=10)
    d.text("gt", 30, 190, 430, 124, "German user → Germany record (smallest region wins\nover Europe). No match and no Default → \"no answer\".\nDefault also catches IPs not mapped to a location.\nUse: localization, distribution rights, sticky\nper-location load balancing. Public + private zones.", size=10, align="left")
    d.group("gp", 490, 46, 450, 270, "Geoproximity (distance user ↔ RESOURCE)", "orange")
    d.box("gp1", 510, 84, 200, 50, "us-west-1\nbias 0", "white", size=10, icon="region", icon_size=26)
    d.box("gp2", 720, 84, 200, 50, "us-east-1\nbias +50 (bigger area)", "white", size=10, icon="region", icon_size=26)
    d.text("gpt", 500, 140, 430, 174, "Bias 1 to 99 expands a resource's area (more\ntraffic); -1 to -99 shrinks it (less traffic).\nbiased distance = distance × (1 - bias/100)\nAWS resource: Region or Local Zone Group.\nNon-AWS: latitude and longitude.\nSince Jan 2024: in the normal console/API;\nTraffic Flow needed only for the visual maps.", size=10, align="left")
    d.group("ip", 20, 332, 450, 270, "IP-based (the client's IP range)", "purple")
    d.box("cidr", 40, 370, 410, 70, "CIDR collection\nlocation-1: 203.0.113.0/24 → record 1.2.3.4\nlocation-2: 200.5.4.0/24 → record 5.6.7.8", "white", size=10, align="left")
    d.text("ipt", 30, 446, 430, 154, "User 203.0.113.56 → 1.2.3.4; user 200.5.4.100 → 5.6.7.8.\nIPv4 prefixes /1-/24, IPv6 /1-/48; \"*\" = default\nlocation (0.0.0.0/0, ::/0). Use: send an ISP's users\nto one endpoint, optimise performance, cut network\ntransit cost, override geolocation.\nNot allowed in private hosted zones.", size=10, align="left")
    d.group("mv", 490, 332, 450, 270, "Multivalue answer", "gray")
    d.box("mv0", 510, 370, 120, 50, "Route 53", "white", size=11, icon="route53", icon_size=26)
    for i in range(3):
        d.box(f"mv{i + 1}", 700, 364 + i * 40, 220, 34, f"A 10.0.0.{i + 1}  + health check", "white", size=10)
        d.edge("mv0", f"mv{i + 1}")
    d.text("mvt", 500, 486, 430, 114, "Returns up to 8 healthy records, picked at random;\nclient chooses one. No health check = always healthy.\nAll unhealthy → up to 8 unhealthy records returned.\nNot a substitute for an ELB · no alias records.", size=10, align="left")
    return d


ROUTE53 = [r53_dns_resolution, r53_records_zones, r53_cname_alias, r53_health_checks,
           r53_policies_overview, r53_routing_examples_1, r53_routing_examples_2]


# ---------------------------------------------------------------- S3 (09-s3.md)
def s3_big_picture():
    d = Diagram("s3-01-buckets-objects", 960, 600, "Amazon S3: buckets live in a Region, objects live in buckets")
    d.group("reg", 20, 46, 560, 330, "Region: eu-west-1 (a bucket is created in ONE Region)", "white", icon="region", align="left")
    d.box("b", 40, 92, 520, 52, "Bucket: my-bucket\nglobal-looking service, regional bucket", "green", size=11, icon="s3-bucket", icon_size=32)
    d.box("o1", 40, 160, 520, 44, "Key: my_file.txt   →   s3://my-bucket/my_file.txt", "white", size=11, icon="s3-object", icon_size=26)
    d.box("o2", 40, 214, 520, 62, "Key: my_folder/another_folder/my_file.txt\nprefix = my_folder/another_folder/  +  object name = my_file.txt\n(no real folders: the key is the FULL path)", "white", size=10, icon="s3-object", icon_size=26)
    d.text("ob", 40, 284, 520, 88, "Each object: value (body, max 50 TB since Dec 2025, was 5 TB) · metadata\n(system + user key/value) · tags (up to 10, Unicode) · version ID (if versioning on)\nSingle PUT up to 5 GB → bigger needs multipart upload (recommended > 100 MB)", size=10, align="left")
    d.group("nm", 600, 46, 340, 330, "Bucket names", "yellow")
    d.text("nmt", 610, 76, 320, 296, "Shared global namespace (default):\nunique across ALL accounts and Regions\n(in the partition)\n\nAccount regional namespace (Mar 2026):\nname ends -<accountId>-<region>-an,\nonly your account can create it, so the\nsame prefix can be \"reused\" per Region\n\n3-63 chars · lowercase, digits, . and -\nstart/end with letter or digit\nnot an IP · no uppercase, no underscore\nno prefix xn--, sthree-, amzn-s3-demo-\nno suffix -s3alias, --ol-s3, .mrap,\n--x-s3, --table-s3", size=10, align="left")
    d.text("uh", 20, 386, 920, 24, "Use cases", size=13, bold=True)
    uses = ["Backup and\nstorage", "Disaster\nrecovery", "Archive", "Hybrid cloud\nstorage", "Application\nhosting", "Media\nhosting",
            "Data lakes,\nanalytics", "Software\ndelivery", "Static\nwebsite"]
    for i, u in enumerate(uses):
        d.box(f"u{i}", 20 + i * 103, 414, 96, 52, u, "blue", size=10, bold_first=False)
    d.box("ex", 20, 482, 920, 100,
          "Exam reminders\n• \"One of the main building blocks of AWS\": object storage. Objects, not files or blocks (no mounting; you replace an object to change it).\n"
          "• Bucket names: lowercase, globally unique unless you choose the account regional namespace. The name cannot be changed later.\n"
          "• Max object 50 TB (older questions say 5 TB). Multipart: up to 10,000 parts, 5 MiB-5 GiB each (last part can be smaller).\n"
          "• Tags (10 per object, key 128 / value 256 Unicode chars) drive lifecycle rules and IAM conditions; metadata is set at upload.", "orange", size=11, align="left")
    return d


def s3_security():
    d = Diagram("s3-02-security", 960, 550, "S3 security: who can access an object?")
    d.group("ub", 20, 46, 300, 180, "User-based", "blue")
    d.box("iam", 40, 84, 260, 60, "IAM policies\nwhich API calls a user/role\nmay make", "white", size=10, icon="iam-permissions", icon_size=28)
    d.box("role", 40, 154, 260, 56, "EC2 instance → IAM role\n(the right way for AWS services)", "white", size=10, icon="iam-role", icon_size=28)
    d.group("rb", 340, 46, 600, 180, "Resource-based", "orange")
    d.box("bp", 360, 84, 270, 60, "Bucket policy (JSON)\nbucket-wide rules, allows\ncross-account and public", "white", size=10, icon="s3-bucket", icon_size=28)
    d.box("acl", 650, 84, 270, 60, "Object ACL / Bucket ACL\nfiner grain / less common\nDISABLED by default (Apr 2023)", "white", size=10)
    d.box("bpa", 360, 154, 560, 56, "Block Public Access: ON by default for new buckets (can be set at account level too).\nLeave it on unless the bucket must be public (e.g. static website).", "red", size=10, align="left")
    d.box("rule", 20, 240, 920, 76,
          "Decision rule (same account)\nAn IAM principal can access an object if (its IAM policy ALLOWS it  OR  the resource policy ALLOWS it)  AND  there is no explicit DENY.\n"
          "Cross-account: the bucket policy must allow the other account AND that account's IAM policy must allow its user.", "yellow", size=11, align="left")
    lines = ["{", "  \"Version\": \"2012-10-17\",", "  \"Statement\": [", "    {", "      \"Sid\": \"PublicRead\",",
             "      \"Effect\": \"Allow\",", "      \"Principal\": \"*\",", "      \"Action\": [\"s3:GetObject\"],",
             "      \"Resource\": [\"arn:aws:s3:::examplebucket/*\"]", "    }", "  ]", "}"]
    d.box("json", 20, 332, 460, 200, "\n".join(l.replace(" ", " ") for l in lines), "gray", size=11, align="left", bold_first=False)
    d.text("jt", 500, 332, 440, 200,
           "Bucket policy parts\n• Resource: bucket and/or objects (arn:aws:s3:::bucket/*)\n• Effect: Allow / Deny\n• Action: set of APIs to allow or deny\n"
           "• Principal: the account or user it applies to (\"*\" = anyone)\n\nUse a bucket policy to:\n• grant public access to the bucket\n• force objects to be encrypted at upload\n"
           "• grant access to another account (cross-account)\n\nYour notes had \"version\" and \"Principle\": the keys are\n\"Version\" and \"Principal\" (case and spelling matter).", size=11, align="left")
    return d


def s3_versioning_replication():
    d = Diagram("s3-03-versioning-replication", 960, 570, "Versioning and replication (CRR / SRR)")
    d.group("v", 20, 46, 420, 300, "Versioning (bucket level)", "green")
    for i, (lab, col) in enumerate([("version 1  (first upload)", "white"), ("version 2  (same key overwritten)", "white"), ("version 3  (latest)", "green")]):
        d.box(f"v{i}", 40, 84 + i * 48, 380, 40, f"my-file.docx  {lab}", col, size=10, icon="s3-object", icon_size=24)
    d.text("vt", 30, 232, 400, 112, "• Protects against unintended deletes (DELETE adds a\n  delete marker; old versions stay) · easy rollback\n• Objects from before versioning have version ID null\n• Suspending keeps old versions; you can never go back\n  to \"unversioned\" · best practice: turn it on", size=10, align="left")
    d.group("r", 460, 46, 480, 300, "Replication (asynchronous)", "blue")
    d.box("src", 480, 90, 170, 56, "Source bucket\neu-west-1", "white", size=10, icon="s3-bucket", icon_size=26)
    d.box("crr", 750, 82, 170, 56, "Target (CRR)\nus-east-2", "white", size=10, icon="s3-bucket", icon_size=26)
    d.box("srr", 750, 150, 170, 56, "Target (SRR)\neu-west-1", "white", size=10, icon="s3-bucket", icon_size=26)
    d.edge("src", "crr", "CRR")
    d.edge("src", "srr", "SRR")
    d.text("rt", 470, 214, 460, 130, "• Versioning ON in source AND destination · IAM role for S3\n• Buckets can be in different accounts\n• CRR: compliance, lower latency, cross-account copies\n• SRR: log aggregation, live prod → test replication\n• Only NEW objects after you enable it; existing and\n  failed ones → S3 Batch Replication", size=10, align="left")
    d.box("b1", 20, 366, 170, 50, "Bucket 1", "white", size=11, icon="s3-bucket", icon_size=26)
    d.box("b2", 260, 366, 170, 50, "Bucket 2", "white", size=11, icon="s3-bucket", icon_size=26)
    d.box("b3", 500, 366, 170, 50, "Bucket 3", "white", size=11, icon="s3-bucket", icon_size=26)
    d.edge("b1", "b2", "replicates")
    d.edge("b2", "b3", "replicates")
    d.text("ch", 680, 360, 260, 64, "No chaining: objects made in bucket 1\ndo NOT reach bucket 3 (replicas are\nnot replicated again by default)", size=10, align="left")
    d.box("del", 20, 436, 920, 116,
          "DELETE operations and replication\n• Delete markers: replicated only if you turn on the optional \"delete marker replication\" setting.\n"
          "• DELETE with a version ID (permanent delete of a version): never replicated, to avoid malicious deletes.\n"
          "• Types are CRR (different Regions) and SRR (same Region). \"Batch\" is not a third type: S3 Batch Replication is how you copy\n  objects that existed before the rule, objects that failed, or replicas (on demand, as a Batch Operations job).\n"
          "• SRR has no data transfer charge; CRR pays inter-Region transfer.", "orange", size=11, align="left")
    return d


def s3_storage_classes():
    d = Diagram("s3-04-storage-classes", 960, 600, "Storage classes: all 11 nines durable; they differ in availability, minimum days and retrieval")
    rows = [
        ("s3-bucket", "S3 Standard", "99.99%", "none", "ms", "frequent access · ≥3 AZs, survives an AZ loss", "green"),
        ("s3-intelligent-tiering", "Intelligent-Tiering", "99.9%", "none", "ms*", "unknown pattern · auto tiers · monitoring fee, no retrieval fee", "blue"),
        ("s3-standard-ia", "Standard-IA", "99.9%", "30 days", "ms", "infrequent but fast · DR, backups · retrieval fee", "blue"),
        ("s3-onezone-ia", "One Zone-IA", "99.5%", "30 days", "ms", "ONE AZ: data lost if the AZ is destroyed · re-creatable copies", "yellow"),
        ("s3-glacier-ir", "Glacier Instant Retrieval", "99.9%", "90 days", "ms", "archive read about once a quarter", "purple"),
        ("s3-glacier-fr", "Glacier Flexible Retrieval", "99.99%**", "90 days", "1 min-12 h", "Expedited 1-5 min · Standard 3-5 h · Bulk 5-12 h (free)", "purple"),
        ("s3-glacier-da", "Glacier Deep Archive", "99.99%**", "180 days", "12-48 h", "Standard within 12 h · Bulk within 48 h · cheapest, long-term", "gray"),
    ]
    hx = [20, 260, 360, 450, 550, 640]
    for x, h in zip(hx, ["Class", "Availability", "Min duration", "First byte", "Use / retrieval"]):
        d.text(f"h{x}", x, 46, 240 if x == 20 else (390 if x == 550 else 100), 24, h, size=12, bold=True, align="left")
    for i, (ic, name, av, mn, fb, use, col) in enumerate(rows):
        y = 74 + i * 56
        d.box(f"c{i}", 20, y, 230, 48, name, col, size=11, bold=True, icon=ic, icon_size=30)
        d.box(f"a{i}", 260, y, 90, 48, av, "white", size=11)
        d.box(f"m{i}", 360, y, 80, 48, mn, "white", size=11)
        d.box(f"f{i}", 450, y, 90, 48, fb, "white", size=11)
        d.box(f"u{i}", 550, y, 390, 48, use, "white", size=10, align="left")
    d.box("note", 20, 474, 920, 110,
          "Durability vs availability\n• Durability 99.999999999% (11 nines) for every class: store 10,000,000 objects → expect to lose one about every 10,000 years (course figure).\n"
          "• Availability = how readily the data can be read; it varies by class (table). * Intelligent-Tiering optional archive tiers take hours.\n"
          "• ** Glacier Flexible / Deep Archive: availability applies after you restore the object. Min billable size 128 KB (IA classes, Glacier IR).\n"
          "• Glacier classes = storage price + retrieval cost. Move between classes manually or with lifecycle rules.\n"
          "• Standard \"sustains 2 concurrent facility failures\" is the course wording; the docs say resilient to the loss of an entire AZ.", "orange", size=11, align="left")
    return d


def s3_lifecycle_it():
    d = Diagram("s3-05-lifecycle-tiering", 960, 490, "Lifecycle rules and S3 Intelligent-Tiering")
    d.text("lh", 20, 44, 920, 24, "Lifecycle rule example (filter by prefix, tags or object size)", size=13, bold=True, align="left")
    steps = [("s3-bucket", "Day 0\nS3 Standard", "green"), ("s3-standard-ia", "Day 60\nStandard-IA", "blue"),
             ("s3-glacier-fr", "Day 180\nGlacier Flexible", "purple"), ("s3-object", "Day 365\nexpire (delete)", "red")]
    for i, (ic, lab, col) in enumerate(steps):
        d.box(f"l{i}", 20 + i * 240, 74, 190, 56, lab, col, size=11, icon=ic, icon_size=30)
        if i:
            d.edge(f"l{i - 1}", f"l{i}", "transition" if i < 3 else "expiration")
    d.text("lt", 20, 136, 920, 80,
           "• Transition actions: move objects to another class (e.g. Standard-IA 60 days after creation, Glacier for archiving after 6 months).\n"
           "• Expiration actions: delete after a time (e.g. access log files after 365 days), plus old versions (noncurrent) and incomplete multipart uploads.\n"
           "• Rules can target a prefix, object tags, or object size. Since Jul 2026 objects can move to Standard-IA / One Zone-IA from day 0\n  (the old 30-day wait is gone). Objects under 128 KB don't transition by default.", size=11, align="left")
    d.group("it", 20, 226, 920, 250, "S3 Intelligent-Tiering: moves each object by its own access pattern", "blue", icon="s3-intelligent-tiering")
    tiers = [("Frequent Access", "default tier\n(automatic)", "green"), ("Infrequent Access", "not accessed\n30 days (auto)", "blue"),
             ("Archive Instant", "not accessed\n90 days (auto)", "purple"), ("Archive Access", "optional: 90 to\n730 days", "gray"),
             ("Deep Archive Access", "optional: 180 to\n730 days", "gray")]
    for i, (h, b, col) in enumerate(tiers):
        d.box(f"t{i}", 40 + i * 180, 266, 160, 70, f"{h}\n{b}", col, size=10)
        if i:
            d.edge(f"t{i - 1}", f"t{i}")
    d.text("itt", 40, 344, 880, 128,
           "• Small monthly monitoring and auto-tiering fee per object · NO retrieval charges · no minimum storage duration.\n"
           "• Accessing an object in an infrequent / archive-instant tier moves it back to Frequent Access automatically.\n"
           "• Archive Access (3-5 h) and Deep Archive Access (within 12 h) must be switched on (opt-in) and need a restore.\n"
           "• Your notes said \"700+ days\": the docs give a maximum of 730 days for both optional tiers.\n"
           "• Objects under 128 KB are not monitored and always stay in Frequent Access (no monitoring fee).", size=11, align="left")
    return d


def s3_events():
    d = Diagram("s3-06-event-notifications", 960, 510, "S3 event notifications: direct targets or EventBridge")
    d.box("s3", 20, 150, 170, 70, "S3 bucket\nevents: Created,\nRemoved, Restore,\nReplication...", "white", size=10, icon="s3", icon_size=30)
    tg = [("sns", "SNS topic", 60), ("sqs", "SQS queue\n(standard, not FIFO)", 130), ("lambda", "Lambda function", 200)]
    for ic, lab, y in tg:
        d.box(f"t-{ic}", 330, y, 210, 56, lab, "white", size=10, icon=ic, icon_size=30)
        d.edge("s3", f"t-{ic}")
    d.text("pol", 560, 60, 380, 200,
           "Permissions are RESOURCE policies on the target:\n• SNS resource (access) policy\n• SQS resource (access) policy\n• Lambda resource policy (permission to invoke)\n"
           "One policy per destination, allowing S3 to push.\nNot an IAM role on S3.\n\nFilter by name, e.g. suffix .jpg (prefix / suffix).\nAs many events as you want; typically delivered\nin seconds, sometimes a minute or longer.", size=10, align="left")
    d.box("eb", 330, 300, 210, 60, "Amazon EventBridge\nALL events → rules", "white", size=10, icon="eventbridge", icon_size=30)
    d.edge("s3", "eb", "all events")
    d.box("ebt", 640, 300, 300, 60, "Over 18 AWS services as targets\n(Step Functions, Kinesis Streams / Firehose...)", "purple", size=10)
    d.edge("eb", "ebt", "rules")
    d.box("ebx", 20, 390, 920, 100,
          "Why EventBridge\n• Advanced filtering with JSON rules (metadata, object size, name...).  • Multiple destinations per event.\n"
          "• EventBridge capabilities: archive, replay events, reliable delivery.\n"
          "• Turn it on once per bucket: every S3 event goes to EventBridge (you don't pick event types on the S3 side).\n"
          "• Direct S3 notifications: one destination type per notification configuration; SQS FIFO and SNS FIFO are NOT supported targets.", "yellow", size=11, align="left")
    return d


def s3_performance():
    d = Diagram("s3-07-performance-batch", 960, 640, "Performance, Batch Operations and Storage Lens")
    d.group("pf", 20, 46, 450, 310, "Baseline performance (per prefix)", "green")
    for i, p in enumerate(["bucket/folder1/sub1/file", "bucket/folder1/sub2/file", "bucket/1/file", "bucket/2/file"]):
        d.box(f"p{i}", 40, 84 + i * 42, 410, 34, p, "white", size=10, icon="s3-object", icon_size=22)
    d.text("pt", 30, 254, 430, 100, "Each prefix: at least 3,500 PUT/COPY/POST/DELETE and\n5,500 GET/HEAD per second (course) · docs now say\n11,000 GET/HEAD · latency ~100-200 ms · no limit on\nprefixes: 4 prefixes → 4 × the rate", size=10, align="left")
    d.group("up", 490, 46, 450, 310, "Faster uploads and downloads", "blue")
    d.box("mp", 510, 80, 410, 56, "Multipart upload\nrecommended > 100 MB, must > 5 GB · parallel parts", "white", size=10, icon="s3-bucket-objects", icon_size=28)
    d.box("ta", 510, 146, 410, 70, "Transfer Acceleration\nfile → nearby edge location → AWS private network\n→ bucket in the target Region · works with multipart", "white", size=10, icon="edge-location", icon_size=28)
    d.box("br", 510, 226, 410, 70, "Byte-range fetches\nparallel GETs of byte ranges · retry only a failed range\nspeed up downloads or read only part (file head)", "white", size=10, icon="s3-object", icon_size=28)
    d.group("bo", 20, 372, 450, 250, "S3 Batch Operations", "purple", icon="s3-batch-ops")
    d.box("inv", 40, 410, 120, 50, "S3 Inventory\n(object list)", "white", size=10)
    d.box("ath", 180, 410, 120, 50, "Athena\nquery, filter", "white", size=10, icon="athena", icon_size=24)
    d.box("job", 320, 410, 130, 50, "Batch job\n(one operation)", "white", size=10)
    d.edge("inv", "ath")
    d.edge("ath", "job")
    d.text("bot", 30, 466, 430, 154, "Job = list of objects (manifest) + action + optional params\nCopy · modify metadata/tags · replace ACLs · restore from\nGlacier · invoke Lambda per object · Object Lock settings\n(un-encrypted → encrypted: copy / update encryption)\nS3 manages retries, tracks progress, notifies, reports", size=10, align="left")
    d.group("sl", 490, 372, 450, 250, "S3 Storage Lens", "orange", icon="s3-storage-lens")
    d.text("slt", 500, 406, 430, 214, "Org-wide view: Organization, accounts, Regions,\nbuckets, prefixes · default or custom dashboards\ndaily export to a bucket (CSV / Parquet)\n\nFree: summary, cost-optimization, data-protection,\naccess-management, event, performance metrics,\nqueryable 14 days\nAdvanced (paid): + activity, detailed status codes,\nadvanced cost / protection, CloudWatch publishing,\nprefix aggregation, queryable 15 months", size=10, align="left")
    return d


def s3_encryption():
    d = Diagram("s3-08-encryption", 960, 610, "Object encryption: who holds the key, and which header")
    rows = [
        ("SSE-S3 (default)", "kms-data-key", "Key owned and managed by S3 · AES-256 (GCM)\nON by default for new objects since 5 Jan 2023", "x-amz-server-side-encryption: AES256", "green"),
        ("SSE-KMS", "kms", "Key in AWS KMS: you control it, CloudTrail audits use\nupload → GenerateDataKey, download → Decrypt (KMS quota!)", "x-amz-server-side-encryption: aws:kms", "blue"),
        ("DSSE-KMS", "kms", "Two layers: KMS data key, then a separate S3 AES-256 key\ncompliance needing multi-layer · more cost and latency", "x-amz-server-side-encryption: aws:kms:dsse", "purple"),
        ("SSE-C", "encrypted-data", "Customer key outside AWS · S3 never stores it\nkey sent in headers on EVERY request · HTTPS only", "x-amz-server-side-encryption-customer-*", "yellow"),
        ("Client-side", "user", "Client encrypts before upload, decrypts after download\nAmazon S3 Encryption Client · customer runs everything", "(none: S3 receives ciphertext)", "gray"),
    ]
    for i, (name, ic, desc, hdr, col) in enumerate(rows):
        y = 50 + i * 76
        d.box(f"n{i}", 20, y, 200, 66, name, col, size=12, bold=True, icon=ic, icon_size=30)
        d.box(f"d{i}", 230, y, 410, 66, desc, "white", size=10, align="left", bold_first=False)
        d.box(f"h{i}", 650, y, 290, 66, hdr, "white", size=10)
    d.box("tr", 20, 438, 450, 150,
          "In transit (SSL/TLS)\n• S3 has an HTTP endpoint (not encrypted) and an\n  HTTPS endpoint (encryption in flight)\n• HTTPS recommended; mandatory for SSE-C\n  (and for requests on SSE-KMS objects)\n"
          "• Force it: bucket policy Deny when\n  \"aws:SecureTransport\": \"false\"", "blue", size=11, align="left")
    d.box("pol", 490, 438, 450, 150,
          "Default encryption vs bucket policies\n• Default encryption (SSE-S3, or your choice of\n  SSE-KMS / DSSE-KMS) applies to new objects\n• A bucket policy can REFUSE any PutObject without\n  the right encryption header ('force encryption')\n"
          "• Bucket policies are evaluated before default encryption\n• SSE-C is disabled by default on new buckets (Apr 2026)", "orange", size=11, align="left")
    return d


def s3_protection():
    d = Diagram("s3-09-protect-share", 960, 600, "Protect and share: MFA Delete, access logs, pre-signed URLs, WORM locks")
    d.group("mfa", 20, 46, 450, 160, "MFA Delete", "red", icon="iam-mfa")
    d.text("mfat", 30, 74, 430, 130, "MFA code required to:\n• permanently delete an object version\n• change the versioning state (suspend versioning)\nNOT needed to: enable versioning, list deleted versions\n"
           "Versioning must be enabled · only the bucket owner\n(root account) can enable/disable it · CLI/API only,\nnot the console · can't be used with lifecycle rules", size=10, align="left")
    d.group("log", 490, 46, 450, 160, "S3 server access logs", "gray")
    d.box("mb", 510, 80, 170, 46, "Monitored bucket", "white", size=10, icon="s3-bucket", icon_size=26)
    d.box("lb", 750, 80, 170, 46, "Logging bucket", "white", size=10, icon="s3-bucket", icon_size=26)
    d.edge("mb", "lb", "every request")
    d.text("logt", 500, 130, 430, 74, "Any request, any account, allowed or denied · analyse with\nAthena etc. · logging bucket in the SAME Region (and account)\nbest-effort delivery\nNever log a bucket into itself: logging loop, grows forever", size=10, align="left")
    d.group("ps", 20, 222, 450, 176, "Pre-signed URLs", "blue")
    d.box("u", 40, 256, 120, 44, "Signed-in\nuser / app", "white", size=10, icon="user", icon_size=24)
    d.box("url", 190, 256, 120, 44, "pre-signed\nURL", "white", size=10)
    d.box("v", 340, 256, 110, 44, "any holder\nof the URL", "white", size=10, icon="users", icon_size=22)
    d.edge("u", "url")
    d.edge("url", "v")
    d.text("pst", 30, 304, 430, 90, "Console: 1 min to 720 min (12 h) · CLI --expires-in seconds\n(default 3600, max 604800 = 7 days) · never longer than the\nsigner's credentials · holder gets the SIGNER's rights for GET/PUT\ne.g. premium video download, ever-changing list of users", size=10, align="left")
    d.group("wl", 490, 222, 450, 360, "WORM: write once, read many", "purple")
    d.box("vl", 510, 256, 410, 66, "Glacier Vault Lock (legacy vaults)\nvault lock policy → lock it: can no longer be changed\nor deleted · compliance, retention", "white", size=10, icon="glacier-vault", icon_size=28)
    d.box("ol", 510, 332, 410, 236, "S3 Object Lock (versioning required)\nblocks deleting an object VERSION for a set time\n\nCompliance mode: nobody, not even root, can overwrite\nor delete; mode can't change, period can't be shortened\n\nGovernance mode: most users can't; users with\ns3:BypassGovernanceRetention can change or delete\n\nRetention period: fixed time, can be extended\nLegal hold: indefinite, independent of retention;\nplace/remove with s3:PutObjectLegalHold", "white", size=10, align="left", icon="s3-object-lock", icon_size=28, valign="top")
    d.box("rp", 20, 414, 450, 168,
          "Requester Pays\n• Normally the bucket owner pays storage + requests\n  + data transfer.\n• Requester Pays: the REQUESTER pays the request\n  and the download; the owner still pays storage.\n"
          "• Requester must be authenticated in AWS (no\n  anonymous access) and send x-amz-request-payer.", "yellow", size=11, align="left")
    return d


def s3_access_points():
    d = Diagram("s3-10-access-points-lambda", 960, 640, "Access points, Multi-Region Access Points and Object Lambda")
    d.group("ap", 20, 46, 450, 330, "S3 Access Points (one bucket, many doors)", "blue")
    d.box("bk", 40, 300, 410, 52, "Bucket: finance/ sales/ analytics/\nbucket policy delegates to access points", "white", size=10, icon="s3-bucket", icon_size=28)
    aps = [("Finance AP\nfinance/*", "s3-access-points"), ("Sales AP\nsales/*", "s3-access-points"), ("Analytics AP\nVPC origin", "s3-vpc-access-points")]
    for i, (lab, ic) in enumerate(aps):
        d.box(f"a{i}", 40 + i * 140, 200, 130, 60, lab, "white", size=10, icon=ic, icon_size=26)
        d.edge(f"a{i}", "bk")
    d.text("apt", 30, 80, 430, 116, "Each access point has its own DNS name (Internet or VPC\norigin) and its own access point policy (like a bucket\npolicy) → manage security at scale, per team / prefix.\nVPC origin: reachable only from that VPC, through a\nVPC endpoint (gateway or interface) whose endpoint\npolicy allows BOTH the access point and the bucket.", size=10, align="left")
    d.group("mr", 490, 46, 450, 330, "Multi-Region Access Point", "green", icon="s3-mrap")
    d.box("ge", 610, 86, 210, 44, "one global endpoint", "white", size=11)
    d.box("m1", 510, 200, 160, 52, "Bucket us-east-1", "white", size=10, icon="s3-bucket", icon_size=26)
    d.box("m2", 760, 200, 160, 52, "Bucket ap-south-1", "white", size=10, icon="s3-bucket", icon_size=26)
    d.edge("ge", "m1", "nearest")
    d.edge("ge", "m2")
    d.edge("m1", "m2", "two-way CRR", both=True)
    d.text("mrt", 500, 262, 430, 112, "Routes each request to the closest bucket (lowest latency)\nBi-directional replication rules keep data in sync\nFailover controls: shift traffic between Regions within\nminutes · active-active or active-passive", size=10, align="left")
    d.group("ol", 20, 392, 920, 228, "S3 Object Lambda (closed to new customers since 7 Nov 2025)", "orange", icon="s3-object-lambda")
    d.box("app", 40, 440, 150, 50, "Application", "white", size=10, icon="client", icon_size=24)
    d.box("olap", 240, 440, 200, 50, "Object Lambda\nAccess Point", "white", size=10, icon="s3-object-lambda-ap", icon_size=26)
    d.box("fn", 490, 440, 170, 50, "Lambda function\n(redact, convert)", "white", size=10, icon="lambda-fn", icon_size=26)
    d.box("sap", 710, 440, 210, 50, "S3 Access Point\n→ ONE bucket", "white", size=10, icon="s3-access-points", icon_size=26)
    d.edge("app", "olap", "GET")
    d.edge("olap", "fn")
    d.edge("fn", "sap", "original")
    d.text("olt", 30, 500, 900, 116, "Change the object before the caller gets it, without keeping a second copy. Use cases: redact PII for analytics / non-prod,\n"
           "convert XML → JSON, resize or watermark images per caller. Existing customers can keep using it; AWS adds no new features.\n"
           "For new designs you need another way (e.g. transform in your app or in a Lambda you call yourself).", size=10, align="left")
    return d


S3 = [s3_big_picture, s3_security, s3_versioning_replication, s3_storage_classes, s3_lifecycle_it, s3_events,
      s3_performance, s3_encryption, s3_protection, s3_access_points]


def cf_how_it_works():
    d = Diagram("cf-01-how-it-works", 960, 600, "Amazon CloudFront: a CDN that caches your content at the edge")
    d.box("u1", 20, 70, 150, 50, "User in Mumbai", "white", size=11, icon="users", icon_size=28)
    d.box("u2", 20, 150, 150, 50, "User in São Paulo", "white", size=10, icon="users", icon_size=28)
    d.box("e1", 240, 62, 210, 66, "Edge location (POP)\nMumbai · local cache\nHIT → answer at once", "blue", size=10, icon="edge-location", icon_size=30)
    d.box("e2", 240, 142, 210, 66, "Edge location (POP)\nSão Paulo · local cache\nMISS → ask the next layer", "blue", size=10, icon="edge-location", icon_size=30)
    d.box("rec", 520, 102, 190, 66, "Regional edge cache\n(15 RECs) bigger cache,\nbetween POPs and origin", "purple", size=10)
    d.box("org", 780, 92, 160, 86, "Origin\nS3, ALB, NLB,\nEC2, any HTTP\nserver", "green", size=10, icon="s3-bucket", icon_size=28)
    d.edge("u1", "e1", "GET /beach.jpg")
    d.edge("u2", "e2", "GET /beach.jpg")
    d.edge("e2", "rec", "miss")
    d.edge("rec", "org", "miss: fetch,\nthen cache")
    d.edge("e1", "rec", dashed=True)
    d.text("skip", 470, 190, 470, 44, "PUT, POST, PATCH, OPTIONS, DELETE and dynamic requests skip the REC\nand go from the POP straight to the origin (they are not cached).", size=10, align="left")
    d.box("ttl", 20, 246, 450, 120,
          "TTL: how long a file stays cached\nDefault 24 hours (86,400 s) · minimum 0 s · no maximum.\n"
          "After the TTL, the edge asks the origin again.\nCourse: \"cached for a TTL (maybe a day)\".\nIf you change the origin, CloudFront doesn't know until the TTL\nends → use an invalidation (diagram 5).", "yellow", size=10, align="left")
    d.box("num", 490, 246, 450, 120,
          "Size of the network (aws.amazon.com/cloudfront/features, Nov 2026)\n750+ POPs in 100+ cities, 50+ countries\n"
          "+ 1,140+ embedded POPs (inside ISP networks), 300+ cities\n15 regional edge caches\nCourse: \"hundreds of Points of Presence (edge locations, caches)\"", "white", size=10, align="left")
    d.box("shield", 20, 384, 300, 80, "AWS Shield Standard\nfree, automatic: layer 3/4 DDoS\nprotection on every distribution", "red", size=10, icon="shield", icon_size=30)
    d.box("waf", 340, 384, 300, 80, "AWS WAF (web ACL)\noptional: layer 7 rules\n(SQL injection, rate limits, geo)", "red", size=10, icon="waf", icon_size=30)
    d.box("cf", 660, 384, 280, 80, "Distribution\nxxxx.cloudfront.net or your\ndomain (Route 53 alias)", "blue", size=10, icon="cloudfront", icon_size=30)
    d.box("why", 20, 482, 920, 100,
          "Why use it\n• Improves READ performance: content is cached at the edge, close to users → better user experience, less load on the origin.\n"
          "• Works for static content (images, video, JS/CSS, downloads) AND dynamic content (APIs, whole sites, WebSocket) over HTTP/HTTPS.\n"
          "• DDoS protection because it is worldwide: attacks are absorbed at hundreds of edge locations, with Shield and WAF integration.", "orange", size=11, align="left")
    return d


def cf_origins():
    d = Diagram("cf-02-origins", 960, 620, "CloudFront origins: where the edge fetches content from")
    d.group("g1", 20, 46, 300, 330, "1. S3 bucket", "green")
    d.box("cf1", 40, 84, 260, 46, "CloudFront", "white", size=11, icon="cloudfront", icon_size=28)
    d.box("b1", 40, 190, 260, 50, "Private S3 bucket\n(Block Public Access ON)", "white", size=10, icon="s3-bucket", icon_size=28)
    d.edge("cf1", "b1", "OAC (signed\nrequests)")
    d.text("t1", 30, 246, 280, 126, "• Distribute files and cache them at the edge\n• Upload files to S3 THROUGH CloudFront\n  (PUT/DELETE, works with OAC)\n• Secured with Origin Access Control\n  + a bucket policy that allows\n  cloudfront.amazonaws.com for\n  this distribution ARN only", size=10, align="left")
    d.group("g2", 330, 46, 300, 330, "2. VPC origin (Nov 2024)", "purple")
    d.box("cf2", 350, 84, 260, 46, "CloudFront", "white", size=11, icon="cloudfront", icon_size=28)
    d.group("sub", 350, 160, 260, 110, "Private subnet", "white", icon="private-subnet", size=11)
    d.box("alb2", 360, 192, 76, 66, "ALB", "white", size=10, icon="alb", icon_size=26, valign="top")
    d.box("nlb2", 442, 192, 76, 66, "NLB", "white", size=10, icon="nlb", icon_size=26, valign="top")
    d.box("ec22", 524, 192, 76, 66, "EC2", "white", size=10, icon="ec2-instance", icon_size=26, valign="top")
    d.edge("cf2", "sub", "private path")
    d.text("t2", 340, 276, 280, 96, "• Apps in VPC private subnets: no need\n  to expose them on the internet\n• Private ALB / NLB / EC2 instances\n• No extra cost · cross-account (Nov 2025)\n• Dual-stack IPv6 (Oct 2026)", size=10, align="left")
    d.group("g3", 640, 46, 300, 330, "3. Custom origin (HTTP)", "orange")
    d.box("cf3", 660, 84, 260, 46, "CloudFront", "white", size=11, icon="cloudfront", icon_size=28)
    d.box("web", 660, 166, 125, 66, "S3 website\nendpoint", "white", size=10)
    d.box("pub", 795, 166, 125, 66, "Public ALB /\nEC2 / any\nHTTP server", "white", size=10)
    d.edge("cf3", "web")
    d.edge("cf3", "pub")
    d.text("t3", 650, 240, 280, 132, "• S3 website: first enable static\n  website hosting on the bucket;\n  it is a custom origin, so NO OAC\n  (bucket must be public)\n• Any public HTTP backend you want\n• Also: API Gateway, Lambda function\n  URL, MediaPackage, MediaStore", size=10, align="left")
    d.text("oh", 20, 386, 920, 24, "OAC vs OAI (how CloudFront proves itself to a private S3 bucket)", size=13, bold=True, align="left")
    rows = [("", "Origin Access Control (OAC)", "Origin Access Identity (OAI)"),
            ("Status", "recommended (current)", "legacy, not recommended"),
            ("SSE-KMS objects", "yes", "no"),
            ("All Regions (opt-in, after 2022)", "yes", "no"),
            ("Writes (PUT / DELETE)", "yes", "no"),
            ("Bucket policy Principal", "Service: cloudfront.amazonaws.com + AWS:SourceArn", "the OAI's IAM user ARN")]
    for i, (a, b, c) in enumerate(rows):
        y = 414 + i * 32
        hdr = i == 0
        d.box(f"oa{i}", 20, y, 260, 30, a, "gray", size=10, bold=True)
        d.box(f"ob{i}", 284, y, 380, 30, b, "green" if hdr else "white", size=10, bold=hdr)
        d.box(f"oc{i}", 668, y, 272, 30, c, "red" if hdr else "white", size=10, bold=hdr)
    return d


def cf_alb_ec2_origin():
    d = Diagram("cf-03-alb-ec2-origin", 960, 560, "ALB or EC2 as an origin: public network vs VPC origins")
    d.group("pub", 20, 46, 450, 380, "Old way: public network", "orange")
    d.box("u", 40, 86, 120, 46, "Users", "white", size=11, icon="users", icon_size=26)
    d.box("e", 190, 86, 260, 46, "Edge location (public IPs)", "white", size=10, icon="edge-location", icon_size=26)
    d.edge("u", "e")
    d.box("ec2p", 40, 180, 190, 70, "EC2 instance\nMUST be public\nSG: allow edge IPs", "white", size=10, icon="ec2-instance", icon_size=26)
    d.box("albp", 260, 180, 190, 70, "ALB\nMUST be public\nSG: allow edge IPs", "white", size=10, icon="alb", icon_size=26)
    d.edge("e", "ec2p", "internet")
    d.edge("e", "albp", "internet")
    d.box("ec2b", 260, 290, 190, 60, "EC2 behind ALB\ncan be private\nSG: allow ALB's SG", "white", size=10, icon="ec2-instance", icon_size=26)
    d.edge("albp", "ec2b")
    d.text("pt", 30, 356, 430, 66, "Edge IPs: AWS-managed prefix list\ncom.amazonaws.global.cloudfront.origin-facing (or ip-ranges.json).\nRisk: the origin still has a public address anyone can try.", size=10, align="left")
    d.group("vpc", 490, 46, 450, 380, "New way: VPC origins (recommended)", "purple")
    d.box("u2", 510, 86, 120, 46, "Users", "white", size=11, icon="users", icon_size=26)
    d.box("cf", 660, 86, 260, 46, "CloudFront + VPC origin", "white", size=10, icon="cloudfront", icon_size=26)
    d.edge("u2", "cf")
    d.group("ps", 510, 168, 410, 120, "VPC · private subnet only", "white", icon="private-subnet", size=11)
    d.box("a", 524, 204, 120, 64, "Private ALB", "white", size=10, icon="alb", icon_size=26)
    d.box("n", 652, 204, 120, 64, "Private NLB", "white", size=10, icon="nlb", icon_size=26)
    d.box("i", 780, 204, 128, 64, "Private EC2", "white", size=10, icon="ec2-instance", icon_size=26)
    d.edge("cf", "ps", "AWS private path")
    d.text("vt", 500, 296, 430, 126, "• No public IP on the origin: only CloudFront can reach it\n• CloudFront creates the security group\n  CloudFront-VPCOrigins-Service-SG (don't edit it)\n• The VPC still needs an internet gateway attached\n  (not used for this traffic)\n• Not supported: Gateway LB, NLB with TLS listener, gRPC", size=10, align="left")
    d.box("ex", 20, 440, 920, 100,
          "Exam pattern\n• \"Serve a private app in private subnets through CloudFront without exposing it\" → VPC origin.\n"
          "• Older questions (before VPC origins): public ALB/EC2 whose security group allows only CloudFront's IP ranges, or a custom header check.\n"
          "• S3 private content → OAC. Private ALB/NLB/EC2 → VPC origin. Public HTTP server → custom origin.", "yellow", size=11, align="left")
    return d


def cf_vs_crr():
    d = Diagram("cf-04-cloudfront-vs-crr", 960, 470, "CloudFront vs S3 Cross-Region Replication: both give low latency, in different ways")
    d.group("cf", 20, 46, 450, 300, "CloudFront (cache)", "blue", icon="cloudfront")
    d.box("o", 160, 86, 170, 46, "1 origin bucket", "white", size=11, icon="s3-bucket", icon_size=26)
    for i, c in enumerate(["Edge", "Edge", "Edge", "Edge"]):
        d.box(f"e{i}", 36 + i * 108, 176, 96, 44, f"{c} {i + 1}", "white", size=10, icon="edge-location", icon_size=22)
        d.edge("o", f"e{i}")
    d.text("ct", 30, 230, 430, 112, "• Global edge network (hundreds of locations)\n• Files are cached for a TTL (maybe a day):\n  users may see an old copy until it expires\n• Great for STATIC content that must be\n  available everywhere", size=11, align="left")
    d.group("cr", 490, 46, 450, 300, "S3 Cross-Region Replication (copy)", "green", icon="s3-replication")
    d.box("s", 520, 86, 170, 46, "Source bucket", "white", size=11, icon="s3-bucket", icon_size=26)
    d.box("t1", 740, 76, 180, 40, "Bucket eu-west-1", "white", size=10, icon="s3-bucket", icon_size=22)
    d.box("t2", 740, 126, 180, 40, "Bucket ap-south-1", "white", size=10, icon="s3-bucket", icon_size=22)
    d.edge("s", "t1")
    d.edge("s", "t2")
    d.text("rt", 500, 176, 430, 166, "• Must be set up for EACH Region you want\n• Files are updated in near real time\n  (asynchronous; with RTC 99.99% in 15 min)\n• Read only (replicas are for reading)\n• Great for DYNAMIC content that needs low\n  latency in a FEW Regions", size=11, align="left")
    d.box("rule", 20, 360, 920, 90,
          "How to choose\n• Everywhere + static + OK to be a bit stale → CloudFront.\n• A few Regions + must be fresh (near real time) → CRR (plus apps in those Regions).\n"
          "• They combine well: CloudFront in front of a bucket that is itself replicated (origin failover with an origin group).", "yellow", size=11, align="left")
    return d


def cf_geo_invalidation():
    d = Diagram("cf-05-geo-invalidation", 960, 600, "Geo restriction and cache invalidation")
    d.group("geo", 20, 46, 450, 330, "Geo restriction (country level)", "orange")
    d.box("al", 40, 84, 200, 70, "Allow list\nonly these countries\nmay access", "green", size=10)
    d.box("bl", 250, 84, 200, 70, "Block list\nthese countries are\nblocked", "red", size=10)
    d.box("v1", 40, 180, 200, 46, "Viewer in allowed country", "white", size=10)
    d.box("v2", 250, 180, 200, 46, "Viewer in blocked country", "white", size=10)
    d.box("ok", 40, 250, 200, 36, "200: content served", "green", size=10)
    d.box("no", 250, 250, 200, 36, "403 Forbidden", "red", size=10)
    d.edge("v1", "ok")
    d.edge("v2", "no")
    d.text("gt", 30, 292, 430, 80, "Country = third-party Geo-IP database (~99.8% accurate);\nunknown location → served. Use case: copyright /\nlicensing laws. Finer than country (city, ZIP)? Use a\nthird-party geolocation service or AWS WAF geo rules.", size=10, align="left")
    d.group("inv", 490, 46, 450, 330, "Cache invalidation", "blue")
    d.box("s3", 510, 84, 150, 50, "Origin: you\nupdate index.html", "white", size=10, icon="s3-bucket", icon_size=24)
    d.box("cf", 760, 84, 160, 50, "CloudFront", "white", size=10, icon="cloudfront", icon_size=24)
    d.edge("s3", "cf", "invalidate\n/index.html, /images/*")
    d.box("ed1", 510, 190, 190, 50, "Edge cache: old copy\nremoved", "white", size=10, icon="edge-location", icon_size=24)
    d.box("ed2", 730, 190, 190, 50, "Regional edge cache:\nold copy removed", "white", size=10)
    d.edge("cf", "ed1")
    d.edge("cf", "ed2")
    d.text("it", 500, 248, 430, 124, "Without it: new content only after the TTL ends.\nInvalidation = force a full or partial refresh,\nbypassing the TTL: all files /* or a path /images/*\n* must be the LAST character of the path\nNext request → edge fetches the fresh copy", size=10, align="left")
    d.box("cost", 20, 392, 920, 190,
          "Invalidation cost and limits (CloudFront docs)\n• First 1,000 invalidation PATHS per month are free (per AWS account, all distributions together); each path after that is charged.\n"
          "• A wildcard path (/images/* or /*) counts as ONE path, even if it removes thousands of files.\n"
          "• In progress at once: up to 3,000 files per distribution, or up to 15 wildcard paths.\n"
          "• Best practice for frequent updates: versioned file names (app.v2.js, logo_2026.png) + long TTL. New name = new cache key, no invalidation\n  needed, no charge, and users never get a mix of old and new files.\n"
          "• Exam: \"users still see the old file after a deploy\" → create an invalidation (or use versioned names).", "yellow", size=11, align="left")
    return d


def ga_anycast():
    d = Diagram("ga-01-anycast-flow", 960, 600, "AWS Global Accelerator: enter the AWS network at the nearest edge, via anycast IPs")
    d.group("old", 20, 46, 450, 250, "Without: public internet all the way", "red")
    d.box("c1", 40, 86, 120, 46, "User India", "white", size=10, icon="client", icon_size=24)
    d.box("h1", 190, 86, 80, 46, "hop", "white", size=10)
    d.box("h2", 280, 86, 80, 46, "hop", "white", size=10)
    d.box("alb1", 300, 150, 160, 60, "Public ALB\nus-east-1", "white", size=10, icon="alb", icon_size=26)
    d.edge("c1", "h1")
    d.edge("h1", "h2")
    d.edge("h2", "alb1", "many hops")
    d.text("ot", 30, 226, 430, 66, "Every ISP hop adds latency, jitter and packet loss.\nClient caches the DNS answer: after a failover it can\nkeep using a dead IP until the TTL ends.", size=10, align="left")
    d.group("ip", 490, 46, 450, 250, "Unicast vs anycast", "gray")
    d.box("uni", 510, 86, 410, 70, "Unicast IP\none server holds one IP address\n(12.34.56.78 → one machine)", "white", size=10)
    d.box("any", 510, 166, 410, 70, "Anycast IP\nALL servers hold the SAME IP address and the\nclient is routed to the NEAREST one", "green", size=10)
    d.text("ipt", 500, 244, 430, 48, "Global Accelerator announces its static IPs\nfrom many AWS edge locations at once.", size=10, align="left")
    d.group("new", 20, 310, 920, 270, "With Global Accelerator", "blue", icon="global-accelerator")
    d.box("c2", 40, 360, 140, 50, "User India", "white", size=10, icon="client", icon_size=24)
    d.box("ips", 220, 350, 200, 70, "2 static anycast IPv4\n(dual-stack: +2 IPv6 = 4)\nor your own IPs (BYOIP)", "yellow", size=10)
    d.box("edge", 480, 350, 170, 70, "Nearest edge\nlocation (Mumbai)\nTCP ends here", "white", size=10, icon="edge-location", icon_size=26)
    d.box("alb2", 720, 350, 200, 70, "ALB / NLB / EC2 / EIP\nus-east-1 (can be\ninternal / private)", "white", size=10, icon="alb", icon_size=26)
    d.edge("c2", "ips")
    d.edge("ips", "edge", "short hop")
    d.edge("edge", "alb2", "AWS private\nglobal network")
    d.text("nt", 40, 430, 880, 146,
           "• Uses the AWS internal network to reach your app: 2 anycast IPs are created → traffic goes to the nearest edge location → the edge sends it to your app.\n"
           "• The edge terminates the client's TCP connection and opens a new one to your endpoint almost at once (faster handshakes).\n"
           "• The IPs stay the same for the life of the accelerator (even if disabled); you lose them only when you delete it. DNS name: xxxx.awsglobalaccelerator.com.\n"
           "• The two IPv4 addresses come from two separate network zones (if one zone fails, the other IP still works).\n"
           "• AWS: up to 60% better performance for TCP and UDP traffic (FAQ). Pricing: fixed hourly fee per accelerator + Data Transfer-Premium per GB.", size=10, align="left")
    return d


def ga_components():
    d = Diagram("ga-02-components-failover", 960, 640, "Global Accelerator parts: listener → endpoint groups (one per Region) → endpoints")
    d.box("acc", 20, 50, 300, 70, "Accelerator (standard)\n2 static IPv4 (or 4 dual-stack)\nhealth checks + failover", "blue", size=10, icon="global-accelerator", icon_size=30)
    d.box("lis", 360, 50, 260, 70, "Listener\nTCP, UDP or both\nport or port range (e.g. 443, 80)", "yellow", size=10)
    d.box("aff", 660, 50, 280, 70, "Client affinity\nNone (default) or Source IP:\nsame user → same endpoint", "white", size=10)
    d.edge("acc", "lis")
    d.edge("lis", "aff", dashed=True)
    d.group("r1", 20, 150, 450, 250, "Endpoint group: us-east-1 · traffic dial 100%", "white", icon="region", align="left", size=11)
    d.box("a1", 40, 196, 200, 56, "ALB (internet-facing\nor internal) · weight 128", "white", size=10, icon="alb", icon_size=26)
    d.box("a2", 250, 196, 200, 56, "EC2 instance\nweight 128", "white", size=10, icon="ec2-instance", icon_size=26)
    d.box("hc1", 40, 266, 410, 50, "Healthy → gets new connections (closest Region, by weight)", "green", size=10)
    d.text("r1t", 40, 324, 410, 72, "Traffic dial 0-100%: share of this Region's traffic\n(e.g. 0% for maintenance, blue/green between Regions).\nWeight 0-255 (default 128): share inside the group.", size=10, align="left")
    d.group("r2", 490, 150, 450, 250, "Endpoint group: eu-west-1 · traffic dial 100%", "white", icon="region", align="left", size=11)
    d.box("b1", 510, 196, 200, 56, "NLB\nweight 128", "white", size=10, icon="nlb", icon_size=26)
    d.box("b2", 720, 196, 200, 56, "Elastic IP\nweight 128", "white", size=10, icon="ec2-eip", icon_size=26)
    d.box("hc2", 510, 266, 410, 50, "Unhealthy → new connections go to the next Region", "red", size=10)
    d.text("r2t", 510, 324, 410, 72, "Failover in under 1 minute (FAQ), no DNS change, so no\nclient DNS cache problem. Existing connections are\nnot moved. All unhealthy → it fails open (routes to all).", size=10, align="left")
    d.edge("lis", "r1")
    d.edge("lis", "r2")
    d.box("hc", 20, 414, 450, 106, "Health checks\nGA checks EC2 / Elastic IP endpoints itself (settings in GA).\nFor ALB / NLB it uses the load balancer's own health checks\n(set in the ELB console). Great for disaster recovery.", "white", size=10, align="left")
    d.box("ipp", 490, 414, 450, 106, "Client IP preservation\nSupported: ALB, EC2, NLB with security groups.\nNot supported: Elastic IP endpoints, NLB without SG.\nDual-stack accelerators need it on every endpoint.", "white", size=10, align="left")
    d.box("sec", 20, 534, 920, 86,
          "Security and types\n• Only 2 IPs for clients to allowlist (firewalls, corporate proxies) · AWS Shield DDoS protection · endpoints can stay internal.\n"
          "• Custom routing accelerator: maps each user to one specific EC2 instance + port in VPC subnets (game sessions); no health checks or failover.", "orange", size=11, align="left")
    return d


def cf_vs_ga():
    d = Diagram("cfga-01-comparison", 960, 640, "CloudFront vs Global Accelerator: same edge network, different jobs")
    d.box("both", 20, 46, 920, 64,
          "Both: use the AWS global network and its edge locations around the world · both integrate with AWS Shield for DDoS protection\n"
          "Both: help global users get low latency to an app in one or more AWS Regions", "gray", size=11, align="left", bold_first=False)
    d.box("hcf", 260, 124, 330, 50, "CloudFront", "blue", size=13, bold=True, icon="cloudfront", icon_size=32)
    d.box("hga", 610, 124, 330, 50, "Global Accelerator", "green", size=13, bold=True, icon="global-accelerator", icon_size=32)
    rows = [
        ("What it is", "CDN: caches content at the edge", "network-layer proxy: packets go over AWS backbone"),
        ("Protocols", "HTTP / HTTPS (and WebSocket)", "any TCP or UDP (HTTP too)"),
        ("Caching", "YES: content served FROM the edge", "NO caching: every request reaches your app"),
        ("Content", "cacheable (images, video) + dynamic (APIs, sites)", "non-HTTP: gaming (UDP), IoT (MQTT), VoIP"),
        ("Entry point", "DNS name (d123.cloudfront.net); IPs change", "2 static anycast IPs (4 dual-stack), BYOIP"),
        ("Failover", "origin groups (per request, origin failover)", "deterministic, fast Regional failover (<1 min)"),
        ("Origins / endpoints", "S3, VPC origins, ALB, NLB, EC2, any HTTP", "ALB, NLB, EC2, Elastic IP (can be internal)"),
        ("Extras", "WAF, geo restriction, OAC, signed URLs, invalid.", "traffic dials, endpoint weights, client affinity"),
        ("Pricing", "per GB out + per request (or flat-rate plan)", "fixed hourly fee + Data Transfer-Premium per GB"),
    ]
    for i, (k, a, b) in enumerate(rows):
        y = 182 + i * 38
        d.box(f"k{i}", 20, y, 230, 34, k, "gray", size=11, bold=True)
        d.box(f"a{i}", 260, y, 330, 34, a, "white", size=10)
        d.box(f"b{i}", 610, y, 330, 34, b, "white", size=10)
    d.box("pick", 20, 532, 920, 92,
          "Exam keyword → answer\n• \"cache\", \"static content\", \"images/videos worldwide\", \"S3 + edge\", \"geo-block\" → CloudFront.\n"
          "• \"static IP\", \"allowlist IPs\", \"UDP\", \"gaming\", \"IoT/MQTT\", \"VoIP\", \"fast Regional failover without DNS\" → Global Accelerator.\n"
          "• HTTP app that needs fixed IPs or deterministic failover → Global Accelerator (even though it is HTTP).", "yellow", size=11, align="left")
    return d


CLOUDFRONT = [cf_how_it_works, cf_origins, cf_alb_ec2_origin, cf_vs_crr, cf_geo_invalidation, ga_anycast, ga_components, cf_vs_ga]


def sx_comparison():
    d = Diagram("sx-01-storage-comparison", 960, 700, "AWS storage options: pick by data type and who mounts it")
    cols = [("Object", "green", 20), ("Block", "orange", 260), ("File", "blue", 500), ("Hybrid / move data", "purple", 740)]
    for name, col, x in cols:
        d.group(f"g{x}", x, 46, 200, 470, name, col)
    rows = {
        20: [("s3", "S3\nobject storage", "s3"), ("gl", "S3 Glacier classes\nobject archival", "glacier-service")],
        260: [("ebs", "EBS volume\nnetwork storage for ONE\nEC2 instance at a time\n(Multi-Attach: io1/io2)", "ebs"),
              ("is", "Instance store\nphysical disk on host\nhigh IOPS, lost on stop", "ec2-instance")],
        500: [("efs", "EFS\nNFS for Linux, POSIX\nmany instances", "efs"),
              ("fw", "FSx for Windows\nSMB / NTFS, Active Dir.", "fsx-windows"),
              ("fl", "FSx for Lustre\nHPC / ML Linux file\nsystem, S3 linked", "fsx-lustre"),
              ("fo", "FSx for NetApp ONTAP\nNFS+SMB+iSCSI: high\nOS compatibility", "fsx-ontap"),
              ("fz", "FSx for OpenZFS\nmanaged ZFS over NFS", "fsx-openzfs")],
        740: [("sg", "Storage Gateway\nS3 File, Volume\n(cached / stored), Tape\n(FSx File GW: closed\nto new customers)", "storage-gateway"),
              ("tf", "Transfer Family\nSFTP, FTPS, FTP, AS2 on\ntop of S3 or EFS", "transfer-family"),
              ("ds", "DataSync\nscheduled sync on-prem\n/ other cloud → AWS,\nor AWS → AWS", "datasync"),
              ("sn", "Snowball Edge\nphysical move\n(closed to new\ncustomers 7 Nov 2025)", "snowball-edge")],
    }
    for x, items in rows.items():
        h = 440 / len(items) - 10 if len(items) > 2 else 120
        for i, (bid, label, icon) in enumerate(items):
            d.box(bid, x + 8, 80 + i * (h + 10), 184, h, label, "white", size=10, icon=icon, icon_size=28)
    d.box("db", 20, 530, 920, 46, "Databases (RDS, Aurora, DynamoDB, ...): for specific workloads, usually with indexing and querying, not a place to keep files", "gray", size=11, bold_first=False)
    d.box("ex", 20, 590, 920, 94,
          "Exam keyword → answer\n• \"Windows / SMB / NTFS / Active Directory\" → FSx for Windows · \"HPC, ML, Lustre, read S3 as a file system\" → FSx for Lustre\n"
          "• \"NFS + SMB + iSCSI, move NetApp/NAS\" → FSx for ONTAP · \"move ZFS\" → FSx for OpenZFS · \"Linux NFS shared, POSIX\" → EFS\n"
          "• \"on-premises apps see S3 as files/volumes/tapes\" → Storage Gateway · \"partners send files over SFTP\" → Transfer Family · \"scheduled copy\" → DataSync", "yellow", size=10, align="left")
    return d


def sx_snowball():
    d = Diagram("sx-02-snowball", 960, 720, "AWS Snowball: move data physically, or compute at the edge")
    d.box("st", 20, 46, 920, 64,
          "Status (AWS docs, 2026): Snowball Edge closed to NEW customers on 7 Nov 2025 (existing customers keep using it).\n"
          "Snowcone discontinued 12 Nov 2024 · Snowmobile (100 PB truck) retired in 2024.\n"
          "Alternatives: DataSync (online), Data Transfer Terminal (bring your own disks), Outposts (edge compute).",
          "red", size=10, align="left")
    d.group("tt", 20, 124, 450, 220, "Time to transfer over the network (course)", "gray")
    rows = [("", "100 Mbps", "1 Gbps", "10 Gbps"), ("10 TB", "12 days", "30 hours", "3 hours"),
            ("100 TB", "124 days", "12 days", "30 hours"), ("1 PB", "3 years", "124 days", "12 days")]
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            d.box(f"t{i}{j}", 34 + j * 106, 158 + i * 34, 102, 30, c, "gray" if (i == 0 or j == 0) else "white", size=10, bold=(i == 0 or j == 0))
    d.text("tr", 30, 296, 430, 44, "Rule of thumb: more than a WEEK over the network\n→ use a Snowball device.", size=11, bold=True, align="left")
    d.group("ch", 490, 124, 450, 220, "Why offline? Network challenges", "gray")
    d.text("cht", 500, 158, 430, 180, "• Limited connectivity\n• Limited bandwidth\n• High network cost\n• Shared bandwidth (can't maximise the line)\n• Connection stability\n\nSnowball = highly secure, portable device to collect and\nprocess data at the edge and migrate data INTO and OUT of AWS\n(up to petabytes; 16-node cluster up to 2.6 PB).", size=10, align="left")
    d.group("fl", 20, 358, 920, 120, "Import flow", "green")
    d.box("c", 40, 396, 140, 60, "Data center\n(client)", "white", size=10, icon="corp-dc", icon_size=26)
    d.box("sb", 230, 396, 170, 60, "Snowball Edge\ncopy data locally", "white", size=10, icon="snowball-edge", icon_size=28)
    d.box("ship", 450, 396, 120, 60, "Ship to AWS", "white", size=10)
    d.box("imp", 620, 396, 120, 60, "AWS imports\ninto S3", "white", size=10)
    d.box("b", 790, 396, 130, 60, "S3 bucket", "white", size=10, icon="s3-bucket", icon_size=26)
    d.edge("c", "sb"); d.edge("sb", "ship"); d.edge("ship", "imp"); d.edge("imp", "b")
    d.group("gl", 20, 492, 450, 110, "Snowball into Glacier", "blue")
    d.box("g1", 34, 532, 110, 50, "Snowball", "white", size=10, icon="snowball", icon_size=24)
    d.box("g2", 184, 532, 110, 50, "S3", "white", size=10, icon="s3", icon_size=24)
    d.box("g3", 334, 532, 122, 50, "Glacier class", "white", size=10, icon="glacier-service", icon_size=24)
    d.edge("g1", "g2", "import"); d.edge("g2", "g3", "lifecycle")
    d.group("ed", 490, 492, 450, 110, "Edge computing", "orange")
    d.text("edt", 500, 520, 430, 80, "Process data where it is created: truck, ship, mine underground\n(limited internet, no compute). Run EC2 instances or Lambda\n(IoT Greengrass) on the device. Use: preprocess, ML, transcode.", size=10, align="left")
    rows2 = [("Device (current gen)", "vCPU", "Memory", "Storage"),
             ("Snowball Edge Storage Optimized", "104", "416 GB", "210 TB NVMe"),
             ("Snowball Edge Compute Optimized", "104", "416 GB", "28 TB NVMe")]
    for i, r in enumerate(rows2):
        for j, c in enumerate(r):
            w = 380 if j == 0 else 176
            x = 20 if j == 0 else 400 + (j - 1) * 180
            d.box(f"d{i}{j}", x, 616 + i * 32, w, 30, c, "gray" if i == 0 else "white", size=10, bold=(i == 0))
    return d


def sx_fsx_overview():
    d = Diagram("sx-03-fsx-overview", 960, 560, "Amazon FSx: fully managed third-party high-performance file systems")
    items = [
        ("w", 20, 46, "FSx for Windows File Server", "fsx-windows", "blue",
         "• SMB 2.0-3.1.1, native Windows (NTFS), ACLs, user quotas\n• Microsoft Active Directory integration\n• Linux EC2 can mount it too (cifs-utils)\n• DFS Namespaces: group many file systems\n• Up to 12 GB/s, 350,000 IOPS, 64 TB per FS;\n  hundreds of PB with DFS\n• SSD (latency sensitive: DBs, media, analytics)\n  or HDD (home dirs, CMS)\n• On-prem access over VPN / Direct Connect\n• Single-AZ or Multi-AZ (standby, ~30 s failover)\n• Automatic daily backups to S3 (7 days default)"),
        ("l", 490, 46, "FSx for Lustre", "fsx-lustre", "green",
         "• Parallel distributed FS (Linux + cluster)\n• ML, HPC, video, financial modelling, EDA\n• TB/s throughput, millions of IOPS, sub-ms\n• SSD (small random files) / HDD (large sequential,\n  Persistent 1 only) / Intelligent-Tiering (new)\n• Link S3 buckets: read S3 as files, write results\n  back (data repository associations)\n• On-prem over VPN / Direct Connect\n• Scratch vs Persistent: diagram 4"),
        ("o", 20, 300, "FSx for NetApp ONTAP", "fsx-ontap", "orange",
         "• NFS, SMB, iSCSI (+ NVMe/TCP): high OS compatibility\n• Move ONTAP or NAS workloads to AWS\n• Linux, Windows, macOS, VMware Cloud on AWS,\n  WorkSpaces, AppStream 2.0, EC2, ECS, EKS\n• SSD tier + capacity pool that grows/shrinks\n  automatically\n• Snapshots, SnapMirror replication, compression,\n  deduplication, instant point-in-time clones\n• Single-AZ or Multi-AZ"),
        ("z", 490, 300, "FSx for OpenZFS", "fsx-openzfs", "purple",
         "• Managed OpenZFS, NFS v3, v4.0, v4.1, v4.2 only\n• Move ZFS workloads to AWS\n• Same clients as ONTAP (Linux, Windows, macOS ...)\n• Course: up to 1,000,000 IOPS, < 0.5 ms latency\n  Docs now: up to 2M IOPS (cached), 21 GB/s,\n  hundreds of microseconds\n• Snapshots, compression (LZ4/Zstd), low cost,\n  instant point-in-time clones (test new workloads)\n• Single-AZ (non-HA / HA) or Multi-AZ"),
    ]
    for bid, x, y, title, icon, col, body in items:
        d.box(f"{bid}h", x, y, 450, 44, title, col, size=13, bold=True, icon=icon, icon_size=30)
        d.box(f"{bid}b", x, y + 48, 450, 196, body, "white", size=11, align="left", valign="top", bold_first=False)
    return d


def sx_lustre_deploy():
    d = Diagram("sx-04-fsx-lustre-deployment", 960, 520, "FSx for Lustre deployment options: Scratch vs Persistent")
    for gx, title, col, fs, notes in [
        (20, "Scratch file system", "orange", "FSx for Lustre\n(Scratch)",
         "• Temporary storage, short-term processing\n• Data is NOT replicated: if a file server fails,\n  data is lost (immediate I/O error)\n• High burst: up to 6x the 200 MB/s per TiB baseline\n• No backups · cheapest · Use: optimise costs"),
        (490, "Persistent file system", "green", "FSx for Lustre\n(Persistent 1 / 2)",
         "• Long-term storage and processing, sensitive data\n• SSD/HDD: data replicated within the SAME AZ\n  (Intelligent-Tiering: across AZs)\n• Failed file server replaced within minutes\n• Daily backups to S3 · Persistent 2 = latest gen"),
    ]:
        d.group(f"r{gx}", gx, 46, 450, 330, title, col, icon="region", size=12)
        d.box(f"az1{gx}", gx + 16, 86, 200, 64, "AZ 1: compute\ninstances", "white", size=10, icon="ec2-instances", icon_size=26)
        d.box(f"az2{gx}", gx + 234, 86, 200, 64, "AZ 2: compute\ninstances", "white", size=10, icon="ec2-instances", icon_size=26)
        d.box(f"fs{gx}", gx + 16, 186, 200, 64, fs, "white", size=10, icon="fsx-lustre", icon_size=28)
        d.box(f"s3{gx}", gx + 234, 186, 200, 64, "S3 bucket\n(optional data\nrepository)", "white", size=10, icon="s3-bucket", icon_size=26)
        d.edge(f"az1{gx}", f"fs{gx}", "ENI")
        d.edge(f"az2{gx}", f"fs{gx}")
        d.edge(f"fs{gx}", f"s3{gx}", both=True)
        d.text(f"n{gx}", gx + 10, 262, 430, 110, notes, size=10, align="left")
    d.box("s3i", 20, 390, 920, 110,
          "Seamless S3 integration (both types)\n• Link a bucket with a data repository association: objects appear as files; content is loaded from S3 the first time you open the file.\n"
          "• Write the output of computations back to S3 (automatic export or export tasks).\n"
          "• Throughput per TiB (docs): Scratch 200 · Persistent 2 SSD 125/250/500/1000 · Persistent 1 SSD 50/100/200 · Persistent 1 HDD 12/40 MB/s.\n"
          "• Exam: \"temporary, cheapest, short job\" → Scratch · \"long-running, must survive a server failure\" → Persistent.", "yellow", size=10, align="left")
    return d


def sx_storage_gateway():
    d = Diagram("sx-05-storage-gateway", 960, 700, "AWS Storage Gateway: bridge on-premises apps to cloud storage")
    d.box("why", 20, 46, 920, 60,
          "Hybrid cloud: part on-prem, part AWS (long migrations, security, compliance, IT strategy). S3 is proprietary (not NFS like EFS), so how do on-prem apps use it?\n"
          "Use cases: disaster recovery · backup & restore · tiered storage · on-premises cache & low-latency file access.", "gray", size=10, align="left", bold_first=False)
    d.group("on", 20, 120, 300, 470, "On-premises", "gray", icon=None)
    d.group("aws", 400, 120, 540, 470, "AWS Cloud (HTTPS, Internet or Direct Connect)", "white", icon="region", size=12)
    rows = [
        (150, "NFS / SMB\nfile shares", "S3 File Gateway\nlocal cache: most\nrecently used data", "s3-file-gateway",
         "S3 Standard, Standard-IA, One Zone-IA,\nIntelligent-Tiering (written directly)\n→ Glacier only via lifecycle policy\nIAM role per gateway · SMB + AD auth", "s3-bucket"),
        (290, "iSCSI\napp server", "Volume Gateway\ncached or\nstored volumes", "volume-gateway",
         "Block storage backed by S3, backups as EBS snapshots (restore on-prem or as EBS)\ncached: data in S3, most recent data cached locally (1 GiB-32 TiB, x32 = 1 PiB)\nstored: ALL data on-prem, scheduled backups to S3 (1 GiB-16 TiB, x32 = 512 TiB)", "ebs-snapshot"),
        (430, "iSCSI VTL\nbackup software", "Tape Gateway\n1 media changer\n+ 10 tape drives", "tape-gateway",
         "Virtual tapes (100 GiB-15 TiB) in S3\neject → archive to Glacier Flexible\nRetrieval or Glacier Deep Archive\nsame tape processes, leading backup apps", "vtl"),
    ]
    for i, (y, src, gw, gicon, aws, aicon) in enumerate(rows):
        d.box(f"s{i}", 34, y, 110, 110, src, "white", size=10)
        d.box(f"g{i}", 160, y, 150, 110, gw, "green", size=10, icon=gicon, icon_size=26, valign="top")
        d.box(f"a{i}", 414, y, 512, 110, aws, "white", size=10, icon=aicon, icon_size=30, align="left", bold_first=False)
        d.edge(f"s{i}", f"g{i}")
        d.edge(f"g{i}", f"a{i}", "HTTPS")
    d.box("ft", 20, 604, 455, 80, "FSx File Gateway: on-prem SMB cache in front of FSx for\nWindows. No longer available to NEW customers (AWS\nrecommends using FSx for Windows directly).", "red", size=10, align="left")
    d.box("dep", 485, 604, 455, 80, "Deploy as a VM (VMware ESXi, Hyper-V, Linux KVM,\nNutanix), an EC2 instance, VMware Cloud on AWS, or a\nhardware appliance. Data encrypted in transit (SSL/TLS).", "white", size=10, align="left", bold_first=False)
    return d


def sx_transfer_datasync():
    d = Diagram("sx-06-transfer-family-datasync", 960, 560, "AWS Transfer Family vs AWS DataSync")
    d.group("tf", 20, 46, 450, 370, "Transfer Family: managed file-transfer SERVER", "blue", icon=None)
    d.box("u", 34, 86, 120, 60, "Users\n(FTP client)", "white", size=10, icon="users", icon_size=24)
    d.box("ep", 184, 76, 156, 80, "Transfer Family\nSFTP, FTPS,\nFTP, AS2", "white", size=10, icon="transfer-family", icon_size=28)
    d.box("s3", 370, 76, 86, 36, "S3", "white", size=10, icon="s3", icon_size=22)
    d.box("efs", 370, 120, 86, 36, "EFS", "white", size=10, icon="efs", icon_size=22)
    d.edge("u", "ep")
    d.edge("ep", "s3")
    d.edge("ep", "efs")
    d.text("tft", 30, 166, 430, 246,
           "• Into and out of S3 or EFS, access via an IAM role\n• Endpoint: public or VPC hosted\n• Protocols: SFTP, FTPS, FTP, AS2 (+ browser web apps)\n• FTP is clear text: VPC (internal) endpoint only\n• Managed, scalable, reliable, highly available\n  (up to 3 AZs)\n• Pay per provisioned endpoint per hour + per GB\n• Users: stored in the service, or your existing\n  auth (Microsoft AD, LDAP, Okta, Cognito, custom)\n• Optional Route 53 name for the endpoint\n• Use: sharing files, public datasets, CRM, ERP", size=10, align="left")
    d.group("ds", 490, 46, 450, 370, "DataSync: scheduled COPY / sync job", "green", icon=None)
    d.box("src", 504, 86, 130, 80, "On-prem / other\ncloud: NFS, SMB,\nHDFS, object", "white", size=10)
    d.box("ag", 646, 86, 104, 80, "DataSync\nagent", "white", size=10, icon="datasync-agent", icon_size=24)
    d.box("dst", 776, 76, 150, 100, "S3 (all classes\nincl. Glacier)\nEFS · FSx (Win,\nLustre, ONTAP,\nOpenZFS)", "white", size=10)
    d.edge("src", "ag")
    d.edge("ag", "dst")
    d.text("dst2", 500, 176, 430, 236,
           "• Agent → AWS over TLS (encrypted in transit)\n• Needs an agent: on-prem storage, or EFS/FSx ↔ other clouds\n• No agent: AWS ↔ AWS (same or other account,\n  any Region), S3 ↔ other clouds' object storage\n• Schedule hourly, daily, weekly (or custom)\n• Preserves file permissions and metadata\n  (NFS POSIX, SMB ACLs, timestamps) + checksums\n• Per task: 10 Gbps with agent, 5 Gbps without;\n  set a bandwidth limit (throttle)\n• Basic vs Enhanced mode (Enhanced: virtually\n  unlimited files, faster)", size=10, align="left")
    d.box("pick", 20, 430, 920, 114,
          "How to choose (exam)\n• External partners PUSH or PULL files with an FTP/SFTP client → Transfer Family.\n"
          "• Copy or keep in sync large data sets on a schedule (migration, replication between AWS storage services) → DataSync.\n"
          "• Apps on-prem must keep using files / volumes / tapes with a local cache → Storage Gateway.\n"
          "• Too much data for the network (more than a week) → Snowball (existing customers) or Data Transfer Terminal / partner devices.\n"
          "• Hybrid pattern: DataSync for the initial migration, then Storage Gateway (S3 File Gateway) for ongoing on-prem access.", "yellow", size=10, align="left")
    return d


STORAGE_EXTRAS = [sx_comparison, sx_snowball, sx_fsx_overview, sx_lustre_deploy, sx_storage_gateway, sx_transfer_datasync]


def node(d, id, x, y, icon, label, size=44, w=150, lsize=10):
    """A draw.io AWS icon with its label centred below it (the EKS-diagram look). Edges attach to the icon."""
    d.icon(id, x, y, icon, size)
    if label:
        n = label.count("\n") + 1
        d.text(f"{id}-t", x + size / 2 - w / 2, y + size + 2, w, round(n * lsize * 1.3 + 4), label, size=lsize)
    return id


def row(d, id, x, y, w, icon, label, h=40, isize=30, size=10):
    """A borderless list row: icon on the left, label beside it."""
    return d.box(id, x, y, w, h, label, "none", size=size, align="left", icon=icon, icon_size=isize, bold_first=False)


def square(d, *ids):
    """Square corners (table cells, AWS-style panels)."""
    for i in ids:
        d._by_id[i]["square"] = True


def msg_decoupling():
    d = Diagram("msg-01-decoupling", 960, 530, "Application communication: synchronous vs asynchronous (decoupled)")
    d.group("sy", 20, 46, 450, 200, "1) Synchronous: application → application", "aws-security", aws=True, size=12)
    node(d, "b1", 80, 90, "generic-app", "Buying service")
    node(d, "s1", 346, 90, "generic-app", "Shipping service")
    d.edge("b1", "s1", "direct call")
    d.text("syt", 34, 168, 430, 70, "Problem: a sudden spike (1,000 videos to encode\ninstead of the usual 10) hits the receiver directly.\nIf it is slow or down, the caller fails too.", size=10, align="left")
    d.group("as", 490, 46, 450, 200, "2) Asynchronous / event based: app → queue → app", "aws-storage", aws=True, size=12)
    node(d, "b2", 530, 90, "generic-app", "Buying\nservice", w=100)
    node(d, "q2", 693, 90, "sqs-queue", "Queue", w=100)
    node(d, "s2", 856, 90, "generic-app", "Shipping\nservice", w=100)
    d.edge("b2", "q2"); d.edge("q2", "s2")
    d.text("ast", 504, 176, 430, 60, "The queue absorbs the spike. Each side scales\nindependently of the other: decoupled.", size=10, align="left")
    models = [("sqs", "SQS: queue model", "sqs", "aws-appint", "Consumers PULL messages.\nOne message → one consumer.\nDeleted after processing."),
              ("sns", "SNS: pub/sub model", "sns", "aws-appint", "Topic PUSHES to every\nsubscriber. One message →\nmany receivers."),
              ("kin", "Kinesis: real-time streaming", "kinesis-data-streams", "aws-analytics", "Ordered stream of records,\nkept for days, many readers,\nreplay possible."),
              ("mq", "Amazon MQ: managed broker", "mq", "aws-appint", "ActiveMQ / RabbitMQ with\nopen protocols (MQTT, AMQP,\nSTOMP, OpenWire, WSS).")]
    for i, (bid, title, icon, col, body) in enumerate(models):
        x = round(20 + i * 233.33)
        d.group(f"{bid}h", x, 262, 220, 110, title, col, aws=True, icon=icon, size=10)
        d.text(f"{bid}b", x + 10, 294, 200, 70, body, size=10, align="left")
    d.box("sc", 20, 386, 920, 50, "These services scale independently from your application. SQS, SNS and Kinesis are \"cloud-native\" (AWS APIs);\nAmazon MQ is for apps that already speak open protocols (added: your notes skipped MQ).", "aws-gen", size=10, bold_first=False)
    d.box("ex", 20, 450, 920, 64, "Exam keywords\n\"decouple tiers / buffer writes / absorb spikes\" → SQS · \"send one event to many\" → SNS (+ SQS fan-out)\n"
          "\"real-time big data, replay, ordering per key\" → Kinesis Data Streams · \"load stream into S3/Redshift\" → Data Firehose · \"lift-and-shift JMS/AMQP/MQTT\" → MQ", "exam", size=10, align="left")
    return d


def msg_sqs_basics():
    d = Diagram("msg-02-sqs-standard", 960, 730, "SQS Standard queue: producers send, consumers poll, process, delete")
    d.group("pg", 20, 46, 190, 304, "Producers", "aws-gen", aws=True, size=12)
    node(d, "p1", 93, 80, "generic-app", "Producer\n(SDK SendMessage)", size=40, w=170)
    node(d, "p2", 93, 170, "generic-app", "Producer", size=40)
    node(d, "p3", 93, 260, "generic-app", "Producer", size=40)
    d.group("q", 270, 120, 270, 150, "SQS Standard queue", "aws-appint", aws=True, icon="sqs", size=12)
    d.icon("qi", 286, 170, "sqs-queue", 52)
    d.text("qt", 346, 160, 190, 72, "message persisted until a\nconsumer DELETES it\nretention 4 days (1 min-14 d)", size=10, align="left")
    for p in ("p1", "p2", "p3"):
        d.edge(p, "q")
    d.group("cg", 610, 46, 190, 304, "Consumers", "aws-compute", aws=True, size=12)
    node(d, "c1", 685, 80, "ec2-instance", "Consumer (EC2)", size=40)
    node(d, "c2", 685, 170, "lambda-fn", "Consumer (Lambda)", size=40)
    node(d, "c3", 685, 260, "server", "Consumer (server)", size=40)
    for c in ("c1", "c2", "c3"):
        d.edge("q", c, "poll")
    node(d, "db", 856, 166, "rds", "RDS insert", size=48, w=100)
    d.edge("c2", "db")
    d.box("msg", 20, 366, 450, 136, "A message (example: an order to process)\n• order id, customer id, any attributes you want\n• max size 1 MiB (1,048,576 bytes); larger payloads: Extended\n  Client Library puts the body in S3 (up to 2 GB)\n• publish and receive latency < 10 ms (course)\n• unlimited throughput, unlimited messages in the queue", "card", size=10, align="left", icon="sqs-message", icon_size=30)
    d.box("con", 490, 366, 450, 136, "Consumer loop\n1. ReceiveMessage: up to 10 messages per call\n2. Process (example: insert into an RDS database)\n3. DeleteMessage (else the message comes back)\n• consumers work in parallel; scale them horizontally\n• at-least-once delivery, best-effort ordering", "card", size=10, align="left")
    d.group("asg", 20, 518, 920, 124, "SQS + Auto Scaling Group: scale consumers on queue length", "none", icon="asg-group", align="left", dashed=True, size=12)
    node(d, "aq", 95, 552, "sqs-queue", "SQS queue", size=40)
    node(d, "am", 335, 552, "cloudwatch", "CloudWatch metric (queue length)\nApproximateNumberOfMessages", size=40, w=230)
    node(d, "aa", 585, 552, "cw-alarm", "CloudWatch alarm\n(breach)", size=40)
    node(d, "ag", 815, 552, "ec2-autoscaling", "ASG adds / removes\nEC2 consumers", size=40)
    d.edge("aq", "am"); d.edge("am", "aa"); d.edge("aa", "ag", "scale")
    d.box("buf", 20, 656, 920, 60, "Patterns: SQS as a BUFFER to database writes (front end enqueues, workers dequeue and insert, so no transaction is lost under load)\n"
          "and SQS to DECOUPLE tiers (web tier SendMessage → queue → back-end processing tier ReceiveMessage, each tier in its own ASG).", "exam", size=10, align="left", bold_first=False)
    return d


def msg_sqs_visibility():
    d = Diagram("msg-03-sqs-visibility-polling-dlq", 960, 650, "SQS: visibility timeout, long polling, dead-letter queue")
    d.group("vt", 20, 46, 920, 236, "Message visibility timeout (default 30 s, 0 s-12 h)", "aws-appint", aws=True, icon="sqs", size=12)
    d.box("tl", 40, 154, 880, 6, "", "aws-gen")
    labels = [(40, "ReceiveMessage\nmessage returned"), (250, "ReceiveMessage\nNOT returned"), (460, "ReceiveMessage\nNOT returned"), (700, "ReceiveMessage\nreturned AGAIN")]
    for i, (x, lab) in enumerate(labels):
        d.box(f"r{i}", x, 88, 170, 48, lab, "aws-storage" if i in (0, 3) else "card", size=10, bold_first=False)
    d.box("win", 120, 164, 540, 30, "invisible to other consumers for the visibility timeout", "aws-compute", size=10)
    d.text("tm", 860, 164, 70, 30, "time →", size=10)
    d.text("vtt", 40, 200, 880, 76, "• Not deleted before the timeout ends → visible again → processed TWICE.   • Need more time? call ChangeMessageVisibility.\n"
           "• Timeout too HIGH (hours) and the consumer crashes → re-processing waits a long time.   • Too LOW (seconds) → duplicates.\n"
           "• The 12 h maximum counts from the first receive; extending does not reset it.", size=10, align="left")
    d.group("lp", 20, 296, 450, 250, "Long polling", "aws-storage", aws=True, icon="sqs", size=12)
    node(d, "lc", 76, 340, "generic-app", "Consumer", size=40)
    node(d, "lq", 354, 340, "sqs-queue", "SQS queue", size=40)
    d.edge("lc", "lq", "wait up to 20 s")
    d.text("lpt", 34, 404, 430, 110, "• Empty queue? The receive call WAITS for a message\n  instead of returning empty at once (short polling).\n• Fewer API calls, lower cost, lower latency.\n• Wait 1-20 s (20 s preferable). Queue level:\n  ReceiveMessageWaitTimeSeconds · API level: WaitTimeSeconds\n• Preferable to short polling.", size=10, align="left")
    d.group("dl", 490, 296, 450, 250, "Dead-letter queue (added from docs)", "aws-security", aws=True, icon="sqs", size=12)
    node(d, "sq", 559, 344, "sqs-queue", "Source queue", size=40)
    node(d, "dq", 829, 344, "sqs-queue", "DLQ", size=40)
    d.edge("sq", "dq", "after maxReceiveCount")
    d.edge("dq", "sq", "redrive", points=[(849, 330), (579, 330)])
    d.text("dlt", 504, 412, 430, 100, "• maxReceiveCount = receives allowed before the message\n  is moved to the DLQ (poison messages).\n• Same account, Region and TYPE (FIFO → FIFO DLQ).\n• Standard: expiry uses the ORIGINAL enqueue time, so\n  give the DLQ a longer retention. Redrive moves them back.", size=10, align="left")
    d.box("dly", 20, 560, 920, 78, "Also (docs): delay queues / message timers 0-15 min (default 0) · batches of up to 10 messages for send, receive, delete\n"
          "• Security: in flight HTTPS · at rest SSE-SQS (SQS-owned keys) or SSE-KMS · client-side encryption if the client encrypts/decrypts itself\n"
          "• Access: IAM policies for the SQS API · SQS access policies (like S3 bucket policies) for cross-account access and to let SNS, S3... write to the queue\n"
          "• About 120,000 in-flight (received, not deleted) messages per standard queue", "exam", size=10, align="left", bold_first=False)
    return d


def msg_fifo():
    d = Diagram("msg-04-standard-vs-fifo", 960, 474, "SQS Standard vs SQS FIFO")
    for gid, x, title, col, order, body in [
            ("st", 20, "Standard queue", "aws-appint", "4 1 3 2 2",
             "• Nearly unlimited API calls per second, per action\n• Unlimited number of messages\n• At-least-once delivery: duplicates can happen\n• Best-effort ordering: can arrive out of order\n• Any queue name\n• Use when throughput matters and the app\n  is idempotent (tolerates duplicates)"),
            ("ff", 490, "FIFO queue (name must end in .fifo)", "aws-storage", "4 3 2 1",
             "• First In First Out: processed in order\n• Ordering per Message Group ID (mandatory):\n  in order inside one group, groups in parallel\n• Exactly-once processing: duplicates removed by\n  Deduplication ID or content-based (SHA-256 of\n  body) within a 5-minute interval\n• 300 msg/s without batching, 3,000 msg/s with\n  batching (10 per call), per API action\n• High-throughput mode: tens of thousands TPS\n  (docs: up to 30,000; varies by Region)")]:
        d.group(gid, x, 46, 450, 318, title, col, aws=True, icon="sqs", size=12)
        node(d, f"{gid}p", x + 50, 86, "generic-app", "Producer", size=40, w=100)
        node(d, f"{gid}q", x + 199, 80, "sqs-queue", order, size=52, w=140, lsize=14)
        node(d, f"{gid}c", x + 360, 86, "generic-app", "Consumer", size=40, w=100)
        d.edge(f"{gid}p", f"{gid}q"); d.edge(f"{gid}q", f"{gid}c")
        d.text(f"{gid}t", x + 14, 166, 430, 190, body, size=11, align="left", valign="top")
    d.box("ex", 20, 378, 920, 84, "Exam\n• \"Order must be kept\" or \"no duplicates\" → FIFO. \"Highest throughput, order not important\" → Standard.\n"
          "• Order per customer/user but scale → FIFO with Message Group ID = customer id (one consumer per group at a time).\n"
          "• You cannot convert a Standard queue to FIFO: create a new .fifo queue.\n"
          "• S3 event notifications can't target a FIFO queue (Standard queues only).", "exam", size=10, align="left")
    return d


def msg_sns():
    d = Diagram("msg-05-sns-pubsub", 960, 676, "Amazon SNS: publish once to a topic, every subscriber gets it")
    d.group("pub", 20, 46, 230, 410, "Publishers (examples)", "aws-gen", aws=True, size=12)
    pubs = [("cw", "CloudWatch alarms", "cw-alarm"), ("asg", "ASG notifications", "ec2-autoscaling"), ("s3e", "S3 bucket events", "s3-bucket"),
            ("lam", "Lambda / your app", "lambda-fn"), ("ddb", "DynamoDB, RDS events", "dynamodb"), ("bud", "Budgets, CFN, DMS", "generic-app")]
    for i, (bid, lab, ic) in enumerate(pubs):
        row(d, bid, 32, 84 + i * 60, 196, ic, lab, h=44, isize=34)
    d.group("tg", 320, 186, 190, 130, "", "aws-appint", aws=True, icon="sns")
    node(d, "t", 383, 206, "sns-topic", "SNS topic\n(standard)", size=64, w=150, lsize=12)
    for i, (bid, *_) in enumerate(pubs):
        d.edge(bid, "t", points=[(285, 106 + i * 60), (300, 238)])
    d.group("sub", 580, 46, 360, 410, "Subscribers (each gets ALL messages)", "aws-storage", aws=True, size=12)
    subs = [("q", "SQS queue", "sqs-queue"), ("l", "Lambda", "lambda-fn"), ("f", "Data Firehose", "firehose"),
            ("h", "HTTP(S) endpoint", "http-notification"), ("e", "Email / email-JSON", "email-notification"), ("m", "SMS & mobile push", "mobile-client")]
    for i, (bid, lab, ic) in enumerate(subs):
        row(d, bid, 596, 84 + i * 60, 220, ic, lab, h=44, isize=34)
        d.edge("t", bid, points=[(540, 238), (565, 106 + i * 60)])
    d.box("lim", 20, 472, 455, 104, "Limits (docs)\n• 12,500,000 subscriptions per standard topic\n• 100,000 standard topics per account\n• Message 256 KiB default, up to 1 MiB (topic setting);\n  bigger via Extended Client Library (S3, 2 GB)", "card", size=10, align="left")
    d.box("how", 485, 472, 455, 104, "How to publish\n• Topic publish (SDK): create topic → create subscription(s)\n  → publish to the topic\n• Direct publish (mobile apps SDK): create platform application\n  → platform endpoint → publish. FCM (ex-GCM), APNs, ADM, Baidu, WNS", "card", size=10, align="left")
    d.box("sec", 20, 590, 920, 70, "Security (same as SQS): in flight HTTPS · at rest KMS keys · client-side encryption\n"
          "Access: IAM policies for the SNS API · SNS access policies (like S3 bucket policies) for cross-account access and to let other services (S3...) publish", "exam", size=10, align="left")
    return d


def msg_fanout():
    d = Diagram("msg-06-sns-sqs-fanout", 960, 740, "SNS + SQS fan-out, S3 events to many queues, SNS FIFO, filtering")
    d.group("fo", 20, 46, 450, 262, "Fan-out: push once to SNS, every SQS queue gets it", "aws-storage", aws=True, icon="sns", size=11)
    node(d, "bs", 56, 128, "generic-app", "Buying\nservice", size=40, w=90)
    node(d, "ft", 186, 124, "sns-topic", "SNS topic", size=48, w=90)
    row(d, "fq1", 318, 86, 146, "sqs-queue", "SQS → Fraud", isize=30)
    row(d, "fq2", 318, 186, 146, "sqs-queue", "SQS → Shipping", isize=30)
    d.edge("bs", "ft"); d.edge("ft", "fq1"); d.edge("ft", "fq2")
    d.text("fot", 34, 254, 430, 50, "Fully decoupled, no data loss; SQS adds persistence, delayed\nprocessing, retries; add queues any time; works cross-Region.", size=10, align="left")
    d.group("s3", 490, 46, 450, 262, "S3 event to multiple queues", "aws-appint", aws=True, icon="s3", size=11)
    node(d, "b", 530, 126, "s3-bucket", "S3: object\ncreated", size=44, w=90)
    node(d, "st", 668, 124, "sns-topic", "SNS topic", size=48, w=90)
    row(d, "sq1", 800, 80, 130, "sqs-queue", "SQS queue")
    row(d, "sq2", 800, 136, 130, "sqs-queue", "SQS queue")
    row(d, "sl", 800, 192, 130, "lambda-fn", "Lambda")
    d.edge("b", "st", "event"); d.edge("st", "sq1"); d.edge("st", "sq2"); d.edge("st", "sl")
    d.text("s3t", 504, 256, 430, 44, "One event type + prefix (e.g. object create, images/) = one\nS3 event rule. Many targets for the same event → fan-out.", size=10, align="left")
    d.group("kf", 20, 322, 450, 140, "SNS to S3 through Data Firehose", "aws-analytics", aws=True, icon="firehose", size=11)
    node(d, "k1", 56, 362, "generic-app", "Buying\nservice", size=38, w=90)
    node(d, "k2", 170, 362, "sns-topic", "SNS", size=38, w=90)
    node(d, "k3", 284, 362, "firehose", "Data\nFirehose", size=38, w=90)
    node(d, "k4", 398, 362, "s3-bucket", "S3 or any\nKDF target", size=38, w=90)
    d.edge("k1", "k2"); d.edge("k2", "k3"); d.edge("k3", "k4")
    d.group("ff", 490, 322, 450, 140, "SNS FIFO topic (+ SQS FIFO = fan-out with order)", "aws-appint", aws=True, icon="sns", size=11)
    d.text("fft", 504, 354, 430, 100, "• Ordering by Message Group ID; dedup by Deduplication ID\n  or content-based, 5-minute window\n• Subscribers: SQS FIFO AND SQS Standard queues only\n• 3,000 msg/s or 20 MB/s per topic (300/s per group);\n  high-throughput mode for more (docs)", size=10, align="left")
    d.group("fl", 20, 476, 920, 248, "SNS message filtering (subscription filter policy, JSON)", "aws-gen", aws=True, icon="sns", size=11)
    d.box("ms", 34, 540, 190, 90, "New transaction\nOrder: 1036\nProduct: Pencil · Qty: 4\nState: Placed", "card", size=10, icon="sqs-message", icon_size=26)
    node(d, "mt", 296, 552, "sns-topic", "SNS topic", size=48, w=90)
    d.edge("ms", "mt")
    rows = [("Filter State: Placed", "SQS (placed orders)", "aws-storage", "sqs-queue"), ("Filter State: Cancelled", "SQS (cancelled orders)", "card", "sqs-queue"),
            ("Filter State: Cancelled", "Email (cancelled orders)", "card", "email-notification"), ("Filter State: Declined", "SQS (declined orders)", "card", "sqs-queue"),
            ("No filter policy", "SQS (all) - gets EVERY message", "aws-storage", "sqs-queue")]
    for i, (f, s, col, ic) in enumerate(rows):
        d.box(f"fp{i}", 440, 508 + i * 40, 190, 32, f, "exam", size=10)
        d.box(f"sub{i}", 650, 508 + i * 40, 276, 32, s, col, size=10, icon=ic, icon_size=22)
        d.edge("mt", f"fp{i}", points=[(410, 576), (420, 524 + i * 40)]); d.edge(f"fp{i}", f"sub{i}")
    d.text("flt", 34, 660, 390, 50, "Scope: message attributes (default) or message body.\nYour notes said \"SQS - Message Filtering\": it is SNS.", size=10, align="left")
    return d


def msg_kinesis():
    d = Diagram("msg-07-kinesis-data-streams", 960, 576, "Kinesis Data Streams: collect and store streaming data in real time")
    d.group("pr", 20, 46, 210, 310, "Producers", "aws-gen", aws=True, size=12)
    for i, (bid, lab, ic) in enumerate([("a", "Applications", "generic-app"), ("c", "Click streams", "users"), ("i", "IoT devices", "sensor"), ("m", "Metrics & logs\n(Kinesis Agent, KPL)", "server")]):
        row(d, bid, 30, 84 + i * 66, 186, ic, lab, h=46, isize=34)
    d.group("ks", 260, 46, 430, 310, "Kinesis Data Stream", "aws-analytics", aws=True, icon="kinesis-data-streams", size=12)
    for i in range(3):
        d.box(f"sh{i}", 280, 88 + i * 58, 390, 46, f"Shard {i + 1}:  rec · rec · rec · rec  →", "card", size=11)
    d.text("kst", 274, 266, 410, 80, "record = partition key + data blob (up to 1 MiB, can raise\nto 10 MiB per stream since Oct 2025). Same partition key\n→ same shard → ORDERED. Retention 24 h - 365 days.", size=10, align="left")
    for bid in ("a", "c", "i", "m"):
        d.edge(bid, "ks")
    d.group("co", 720, 46, 220, 310, "Consumers", "aws-compute", aws=True, size=12)
    for i, (bid, lab, ic) in enumerate([("ca", "Apps (KCL)", "generic-app"), ("cl", "Lambda", "lambda-fn"), ("cf", "Data Firehose", "firehose"), ("cm", "Managed Service\nfor Apache Flink", "flink")]):
        row(d, bid, 732, 84 + i * 66, 200, ic, lab, h=46, isize=34)
        d.edge("ks", bid)
    d.box("pv", 20, 372, 455, 110, "Provisioned mode\n• You choose the number of shards; scale manually\n  (split / merge shards)\n• Per shard: IN 1 MB/s or 1,000 records/s\n• Per shard: OUT 2 MB/s shared by all consumers\n  (enhanced fan-out: 2 MB/s per shard PER consumer)\n• Pay per shard provisioned per hour", "aws-compute", size=10, align="left")
    d.box("od", 485, 372, 455, 110, "On-demand mode\n• No capacity to provision or manage\n• Default 4 MB/s or 4,000 records/s in\n• Scales automatically to 2x the peak write seen in\n  the last 30 days (up to 200 MB/s; 10 GB/s in\n  N. Virginia, Oregon, Ireland)\n• Pay per stream per hour + data in/out per GB", "aws-storage", size=10, align="left")
    d.box("fa", 20, 496, 920, 68, "Key facts\n• Consumers can REPROCESS (replay) data · data can't be deleted until it expires · at rest KMS, in flight HTTPS\n"
          "• KPL (Kinesis Producer Library) = optimized producer app · KCL (Kinesis Client Library) = optimized consumer app\n"
          "• Switch capacity mode at most twice per 24 h per stream", "exam", size=10, align="left")
    return d


def msg_firehose():
    d = Diagram("msg-08-firehose-vs-streams", 960, 740, "Amazon Data Firehose (ex Kinesis Data Firehose), and how it differs from Data Streams")
    d.group("src", 20, 46, 210, 334, "Sources", "aws-gen", aws=True, size=12)
    for i, (bid, lab, ic) in enumerate([("ap", "Apps / SDK\n(Direct PUT)", "generic-app"), ("kds", "Kinesis Data\nStreams", "kinesis-data-streams"), ("msk", "Amazon MSK", "msk"), ("cwl", "CloudWatch Logs,\nSNS, IoT, agent", "cloudwatch")]):
        row(d, bid, 30, 82 + i * 72, 190, ic, lab, h=52, isize=36)
    d.group("fh", 270, 130, 230, 140, "Data Firehose", "aws-analytics", aws=True, icon="firehose", size=12)
    d.icon("fhi", 284, 170, "firehose", 48)
    d.text("fht", 340, 162, 156, 70, "buffer by size (1-128 MB)\nor time (0-900 s)\nthen batch write", size=10, align="left")
    for bid in ("ap", "kds", "msk", "cwl"):
        d.edge(bid, "fh")
    row(d, "lt", 290, 300, 196, "lambda-fn", "Lambda: optional\ntransform (CSV→JSON)", h=50, isize=34)
    d.edge("fh", "lt", both=True)
    d.group("dst", 540, 46, 400, 334, "Destinations", "aws-storage", aws=True, size=12)
    for i, (bid, lab, ic) in enumerate([("s3", "Amazon S3 (+ S3 Tables / Iceberg)", "s3-bucket"), ("rs", "Amazon Redshift (via S3 COPY)", "redshift"), ("os", "Amazon OpenSearch Service", "opensearch"),
                                         ("tp", "3rd party: Splunk, Snowflake, Datadog,\nMongoDB, New Relic, Dynatrace...", "generic-app"), ("he", "Custom HTTP endpoint", "http-notification")]):
        row(d, bid, 552, 78 + i * 58, 376, ic, lab, h=46, isize=32)
        d.edge("fh", bid, points=[(520, 200), (535, 101 + i * 58)])
    d.box("bk", 552, 390, 376, 40, "S3 backup bucket: all data, or only failed data", "aws-compute", size=10, icon="s3-bucket", icon_size=26)
    d.edge("fh", "bk", dashed=True, points=[(520, 200), (520, 410)])
    d.box("ff", 20, 396, 500, 100, "Firehose facts\n• Fully managed, automatic scaling, pay for what you use\n• NEAR real-time (buffering; 0 s interval = within seconds)\n• Record up to 1,024 KB (Direct PUT / KDS); formats CSV, JSON,\n  Parquet, Avro, raw text, binary · JSON → Parquet/ORC · gzip/zip/snappy", "card", size=10, align="left")
    rows = [("", "Kinesis Data Streams", "Amazon Data Firehose"),
            ("Job", "streaming data COLLECTION", "LOAD streaming data into S3 / Redshift /\nOpenSearch / 3rd party / custom HTTP"),
            ("Code", "write producer & consumer code", "fully managed, no consumer code"),
            ("Speed", "real time", "near real time (buffered)"),
            ("Scaling", "provisioned or on-demand mode", "automatic"),
            ("Storage", "keeps data 24 h - 365 days", "no data storage"),
            ("Replay", "yes", "no")]
    y = 512
    for i, r in enumerate(rows):
        h = 30 if i == 0 else (40 if i == 1 else 26)
        for j, c in enumerate(r):
            w, x = [120, 360, 440][j], [20, 140, 500][j]
            icon = {(0, 1): "kinesis-data-streams", (0, 2): "firehose"}.get((i, j))
            col = "aws-analytics" if i == 0 and j else ("aws-gen" if j == 0 else "card")
            d.box(f"t{i}{j}", x, y, w, h, c, col, size=10, bold=(i == 0 or j == 0), bold_first=False,
                  icon=icon, icon_size=22)
            square(d, f"t{i}{j}")
        y += h + 2
    return d


def msg_mq():
    d = Diagram("msg-09-amazon-mq", 960, 560, "Amazon MQ: managed ActiveMQ / RabbitMQ broker for open protocols (added: not in your notes)")
    d.group("why", 20, 46, 920, 80, "Why it exists", "aws-gen", aws=True, icon="mq", size=11)
    d.text("wyt", 34, 74, 900, 48, "SQS and SNS are cloud-native, proprietary AWS APIs. Apps from on-premises often use open protocols: MQTT, AMQP, STOMP, OpenWire, WSS (+ JMS APIs).\n"
           "Migrating them? Instead of re-engineering to SQS/SNS, use Amazon MQ: change the endpoint, keep the messaging code.", size=10, align="left")
    d.group("ha", 20, 140, 560, 310, "ActiveMQ active/standby (high availability)", "white", icon="region", align="left", dashed=True, size=12)
    node(d, "cl", 64, 270, "client", "Client\n(failover URL)", size=44, w=110)
    d.group("az1", 190, 180, 220, 120, "AZ us-east-1a: ACTIVE", "az", dashed=True, size=11)
    node(d, "b1", 278, 208, "mq-broker", "MQ broker", size=44, w=100)
    d.group("az2", 190, 314, 220, 120, "AZ us-east-1b: STANDBY", "az", dashed=True, size=11)
    node(d, "b2", 278, 342, "mq-broker", "MQ broker", size=44, w=100)
    node(d, "efs", 478, 266, "efs", "Amazon EFS\n(shared storage)", size=48, w=110)
    d.edge("cl", "b1"); d.edge("cl", "b2", "failover", dashed=True)
    d.edge("b1", "efs"); d.edge("b2", "efs", dashed=True)
    d.group("eng", 600, 140, 340, 310, "Engines and protocols (docs)", "aws-appint", aws=True, icon="mq", size=11)
    d.text("engt", 614, 170, 320, 274, "• ActiveMQ: AMQP, MQTT, OpenWire, STOMP,\n  MQTT/STOMP over WebSocket (+ JMS)\n• RabbitMQ: AMQP 0-9-1\n\nDeployment\n• ActiveMQ: single-instance (1 AZ),\n  active/standby (2 AZs, EFS storage),\n  network of brokers (scale out)\n• RabbitMQ: single-instance or\n  3-node cluster across AZs\n• Storage: EFS (durable, multi-AZ) or\n  EBS (throughput, single-instance)", size=10, align="left", valign="top")
    d.box("fa", 20, 464, 920, 84, "Exam facts\n• Has QUEUE features (~SQS) and TOPIC features (~SNS) in one broker.\n"
          "• Runs on broker instances (e.g. mq.m5.large): pay per instance hour + storage; it does NOT scale like SQS/SNS (scale = bigger instance or network of brokers).\n"
          "• Multi-AZ with failover: active/standby; the standby takes over the shared EFS storage if the active broker or its AZ fails.\n"
          "• Keyword: \"migrate an on-prem app that uses MQTT / AMQP / STOMP / JMS without code changes\" → Amazon MQ. \"New cloud app\" → SQS/SNS.", "exam", size=10, align="left")
    return d


def msg_compare():
    d = Diagram("msg-10-sqs-sns-kinesis-mq", 960, 560, "Which one? SQS vs SNS vs Kinesis Data Streams vs Amazon MQ")
    rows = [("", "SQS", "SNS", "Kinesis Data Streams", "Amazon MQ"),
            ("Model", "queue: consumers PULL", "pub/sub: PUSH to\nmany subscribers", "stream: PULL (standard)\nor PUSH (enhanced fan-out)", "broker: queues +\ntopics"),
            ("After read", "deleted once\nconsumed", "not persisted: lost\nif not delivered", "kept until it expires\n(24 h - 365 days), replay", "kept until consumed\n(broker storage)"),
            ("Scale", "no provisioning,\nas many workers as\nyou want", "no provisioning,\n12.5M subs/topic,\n100k topics", "provisioned shards or\non-demand; 2 MB/s per\nshard (per consumer w/ EFO)", "instance size; does\nnot scale like\nSQS/SNS"),
            ("Ordering", "FIFO queues only", "FIFO topics\n(to SQS queues)", "per shard\n(partition key)", "per queue\n(engine-dependent)"),
            ("Extras", "per-message delay,\nDLQ, long polling", "fan-out with SQS,\nfilter policies", "real-time big data,\nanalytics, ETL", "open protocols:\nMQTT, AMQP, STOMP..."),
            ("Pick when", "decouple tiers,\nbuffer work", "notify many systems\nat once", "real-time analytics,\nreplay, ordered stream", "migrate existing\nbroker apps")]
    widths = [110, 196, 196, 226, 184]
    xs = [20, 132, 330, 528, 756]
    heads = [None, ("sqs", "aws-appint"), ("sns", "aws-appint"), ("kinesis-data-streams", "aws-analytics"), ("mq", "aws-appint")]
    y = 46
    for i, r in enumerate(rows):
        h = 48 if i == 0 else 72
        for j, c in enumerate(r):
            icon, col = None, ("aws-gen" if j == 0 else "card")
            if i == 0 and j > 0:
                icon, col = heads[j]
            d.box(f"c{i}{j}", xs[j], y, widths[j], h, c, col, size=11 if i == 0 else 10, bold=(i == 0 or j == 0),
                  bold_first=False, icon=icon, icon_size=32)
            square(d, f"c{i}{j}")
        y += h + 2
    return d


MESSAGING = [msg_decoupling, msg_sqs_basics, msg_sqs_visibility, msg_fifo, msg_sns, msg_fanout, msg_kinesis, msg_firehose, msg_mq, msg_compare]


# ---- EKS ------------------------------------------------------------------------------------------------
def eks_worker_nodes():
    d = Diagram("eks-01-worker-nodes", 1240, 940, "EKS Worker Nodes: one Auto Scaling Group across 3 Availability Zones")
    d.group("cloud", 20, 48, 1200, 830, "AWS Cloud", "white", align="left", icon="aws-cloud", size=14)
    d.group("region", 40, 88, 1160, 770, "Region (e.g. ap-south-1)", "white", align="left", icon="region", dashed=True)
    d.box("cp", 420, 122, 400, 60, "EKS control plane (managed by AWS)\nAPI server · etcd · scheduler · controllers",
          "white", icon="eks", icon_size=40, align="left", size=12)
    d.group("vpc", 60, 204, 1120, 636, "VPC 10.0.0.0/16", "white", align="left", icon="vpc")
    d.text("igw-t", 950, 210, 140, 20, "Internet gateway", size=11, align="right")
    d.icon("igw", 1098, 190, "igw", 30)
    for i in range(3):
        x, n = 80 + i * 370, i + 1
        d.group(f"az{n}", x, 248, 350, 578, f"Availability Zone {n}", "az", dashed=True, size=13)
        d.group(f"pub{n}", x + 15, 282, 320, 118, f"Public subnet {n}  ·  10.0.{n}.0/24", "aws-public",
                align="left", icon="public-subnet", size=12)
        d.icon(f"nat{n}", x + 275, 322, "nat-gateway", 44)
        d.text(f"nat{n}-t", x + 150, 334, 118, 20, "NAT gateway", size=11, align="right")
        d.group(f"priv{n}", x + 15, 418, 320, 392, f"Private subnet {n}  ·  10.0.{10 + n}.0/24", "aws-private",
                align="left", icon="private-subnet", size=12)
    d.group("asg", 100, 466, 1040, 318, "Auto Scaling Group", "outline", align="left", icon="asg-group",
            dashed=True, size=12)
    for i in range(3):
        x, n = 80 + i * 370, i + 1
        d.group(f"node{n}", x + 35, 516, 280, 248, f"EKS worker node {n} (EC2)", "white", align="left",
                icon="ec2-instance", size=12)
        for j in range(3):
            px = x + 35 + 32 + j * 86
            d.icon(f"pod{n}{j}", px, 574, "container", 46)
            d.text(f"pod{n}{j}-t", px - 12, 624, 70, 18, f"pod {j + 1}", size=11)
        d.text(f"node{n}-t", x + 45, 666, 260, 80, "kubelet · kube-proxy · VPC CNI\ncontainerd runtime\n"
               "each pod gets a VPC IP", size=11, italic=True)
        d.edge(f"node{n}", f"nat{n}", dashed=True, points=[(x + 297, 470)])
    d.text("caption", 20, 886, 1200, 52,
           "Worker nodes sit in PRIVATE subnets and reach the internet only outbound, through their AZ's NAT gateway (dashed arrows).\n"
           "EKS managed node group = one ASG spanning the 3 private subnets (e.g. min 3 · desired 3 · max 6), nodes spread evenly.\n"
           "If one AZ fails, 2 of 3 nodes keep running and the ASG launches the replacement in a healthy AZ.",
           size=12)
    return d


EKS = [eks_worker_nodes]


# ---- Containers (13-containers.md) -----------------------------------------------------------------------
def ctr_docker():
    d = Diagram("ctr-01-docker-basics", 960, 640, "Docker: package once, run anywhere; images live in a registry")
    d.group("why", 20, 46, 300, 262, "What is Docker?", "aws-compute", aws=True, icon="container", size=12)
    d.text("wt", 34, 78, 280, 224, "• Software development platform to deploy apps\n• Apps are packaged in CONTAINERS that\n  run on any OS\n• Apps run the same wherever they run:\n  any machine, no compatibility issues,\n  predictable behavior, less work,\n  easier to maintain and deploy,\n  any language / OS / technology\n• Use cases: microservices architecture,\n  lift-and-shift apps from on-premises\n  to the AWS cloud", size=10, align="left", valign="top")
    d.group("vm", 340, 46, 290, 262, "Virtual machines", "aws-gen", aws=True, icon="server", size=12)
    for i, lab in enumerate(["Apps", "Guest OS (VM)"]):
        for j in range(3):
            d.box(f"vm{i}{j}", 354 + j * 90, 80 + i * 40, 84, 34, lab if i == 0 else "Guest OS\n(VM)", "card" if i == 0 else "aws-gen", size=9, bold_first=False, auto_icon=False)
            square(d, f"vm{i}{j}")
    for k, lab in enumerate(["Hypervisor", "Host OS", "Infrastructure"]):
        d.box(f"vml{k}", 354, 164 + k * 40, 264, 34, lab, "aws-gen" if k else "aws-compute", size=10, bold_first=False, auto_icon=False)
        square(d, f"vml{k}")
    d.group("dk", 650, 46, 290, 262, "Docker containers", "aws-compute", aws=True, icon="container", size=12)
    for j in range(4):
        node(d, f"ct{j}", 668 + j * 68, 84, "container", "app", size=36, w=60)
    for k, lab in enumerate(["Docker daemon", "Host OS (EC2 instance)", "Infrastructure"]):
        d.box(f"dkl{k}", 664, 164 + k * 40, 264, 34, lab, "aws-compute" if k == 0 else "aws-gen", size=10, bold_first=False, auto_icon=False)
        square(d, f"dkl{k}")
    d.text("dkt", 664, 136, 264, 24, "no guest OS: resources shared with the host", size=9, italic=True)
    d.group("flow", 20, 324, 920, 170, "Getting started: build → push → pull → run", "white", aws=True, size=12)
    node(d, "df", 60, 380, "generic-app", "Dockerfile", size=44, w=110)
    node(d, "im", 250, 380, "container-image", "Image", size=44, w=110)
    node(d, "hub", 470, 362, "internet", "Docker Hub (public)", size=36, w=170)
    node(d, "ecr", 470, 428, "ecr", "Amazon ECR (private / public)", size=36, w=190)
    node(d, "run", 820, 380, "container", "Container\n(run)", size=44, w=110)
    d.edge("df", "im", "build"); d.edge("im", "hub", "push"); d.edge("im", "ecr", "push")
    d.edge("hub", "run", "pull"); d.edge("ecr", "run", "pull")
    d.box("reg", 20, 508, 455, 116, "Where are images stored? Docker repositories\n• Docker Hub (hub.docker.com): public repository; base\n  images for many technologies or OS (Ubuntu, MySQL...)\n• Amazon ECR: private repository + public repository\n  (Amazon ECR Public Gallery, gallery.ecr.aws)", "card", size=10, align="left", icon="ecr", icon_size=30)
    d.box("vs", 485, 508, 455, 116, "Docker vs virtual machines\n• Docker is \"sort of\" a virtualization technology, but not exactly\n• Resources are shared with the host → MANY containers\n  on one server\n• A VM carries a full guest OS; a container only the app\n  and its libraries (shares the host kernel)", "exam", size=10, align="left")
    return d


def ctr_services():
    d = Diagram("ctr-02-ecs-launch-types", 960, 690, "Containers on AWS: ECS, EKS, Fargate, ECR, and the ECS launch types")
    svcs = [("ecs", "Amazon ECS", "AWS's own container platform"), ("eks", "Amazon EKS", "managed Kubernetes\n(open source)"),
            ("fargate", "AWS Fargate", "serverless containers; works\nwith ECS and EKS"), ("ecr", "Amazon ECR", "stores container images")]
    for i, (ic, t, b) in enumerate(svcs):
        x = 20 + i * 232
        d.box(f"s{i}", x, 46, 222, 70, f"{t}\n{b}", "card", size=10, align="left", icon=ic, icon_size=40)
        square(d, f"s{i}")
    d.group("ec2", 20, 132, 450, 330, "EC2 launch type: YOU provision + maintain the EC2 instances", "aws-compute", aws=True, icon="ecs", size=11)
    d.group("ec2c", 36, 166, 418, 200, "ECS cluster", "white", aws=True, icon="ecs", size=11)
    for i in range(3):
        x = 52 + i * 134
        d.group(f"ei{i}", x, 198, 122, 152, "EC2 instance", "white", aws=True, icon="ec2-instance", size=10)
        node(d, f"et{i}", x + 18, 230, "ecs-task", "task", size=34, w=50)
        node(d, f"et{i}b", x + 70, 230, "ecs-task", "task", size=34, w=50)
        d.box(f"ea{i}", x + 10, 300, 102, 34, "ECS agent", "aws-compute", size=10, bold_first=False, auto_icon=False)
    d.text("ec2t", 34, 372, 430, 84, "• Launch Docker containers on AWS = launch ECS TASKS on ECS CLUSTERS\n• Each EC2 instance runs the ECS agent to register in the cluster\n• AWS takes care of starting / stopping containers\n• You patch, scale and pay for the instances", size=10, align="left", valign="top")
    d.group("fg", 490, 132, 450, 330, "Fargate launch type: NO EC2 instances to manage", "aws-compute", aws=True, icon="fargate", size=11)
    d.group("fgc", 506, 166, 418, 200, "AWS Fargate / ECS cluster", "white", aws=True, icon="fargate", size=11)
    for i in range(5):
        node(d, f"ft{i}", 530 + i * 78, 230, "ecs-task", "task", size=40, w=60)
    d.text("fgc2", 520, 300, 390, 50, "each task gets its own ENI (awsvpc) and isolation boundary", size=10, italic=True)
    d.text("fgt", 504, 372, 430, 84, "• It's all serverless: you just create TASK DEFINITIONS\n• AWS runs tasks for the CPU / RAM you ask for\n  (0.25-32 vCPU, 0.5-244 GB, docs)\n• To scale: just increase the number of tasks", size=10, align="left", valign="top")
    d.group("mi", 20, 478, 920, 110, "Newer than the course slides' text (docs, 2025-2026)", "aws-gen", aws=True, size=11)
    d.text("mit", 34, 508, 900, 106, "• ECS Managed Instances: EC2 instances that AWS provisions, patches and scales for you (\"Fargate simplicity, EC2 flexibility\":\n  choose instance types, GPUs). Listed by the docs as a launch type AND a capacity provider type.\n"
           "• EXTERNAL launch type = ECS Anywhere (your own servers / VMs).\n"
           "• Capacity providers (Fargate, Fargate Spot, Auto Scaling group, Managed Instances) are the recommended way to launch tasks.\n"
           "• ECS Express Mode: one image → a Fargate web service with load balancer (AWS App Runner is closed to new customers).", size=10, align="left", valign="top")
    d.box("ex", 20, 602, 920, 72, "Exam\n• \"Don't want to manage servers / serverless containers\" → Fargate. \"Need control of the instance (GPU, custom AMI, daemon)\" → EC2 launch type.\n"
          "• ECS = AWS API; EKS = Kubernetes API. Both can run on EC2 or Fargate. ECR is the registry for both.", "exam", size=10, align="left")
    return d


def ctr_iam():
    d = Diagram("ctr-03-ecs-iam-roles", 960, 646, "ECS IAM roles: instance profile (agent), task execution role, task role (app)")
    d.group("inst", 20, 46, 470, 350, "EC2 instance (EC2 launch type)", "white", aws=True, icon="ec2-instance", size=12)
    d.box("ag", 40, 90, 160, 50, "ECS agent", "aws-compute", size=11, bold_first=False, icon="ecs", icon_size=30)
    d.box("ip", 214, 90, 260, 50, "EC2 instance profile\n(container instance role)", "aws-security", size=10, icon="iam-role", icon_size=30)
    d.box("xr", 214, 180, 260, 50, "Task EXECUTION role (docs)\nused by the agent for each task", "aws-security", size=10, dashed=True, icon="iam-role", icon_size=30)
    d.box("ta", 40, 257, 160, 50, "Task A", "card", size=11, bold_first=False, icon="ecs-task", icon_size=30)
    d.box("tra", 214, 257, 260, 50, "ECS task A role\n(in task definition A)", "aws-security", size=10, icon="iam-role", icon_size=30)
    d.box("tb", 40, 327, 160, 50, "Task B", "card", size=11, bold_first=False, icon="ecs-task", icon_size=30)
    d.box("trb", 214, 327, 260, 50, "ECS task B role\n(in task definition B)", "aws-security", size=10, icon="iam-role", icon_size=30)
    d.edge("ag", "ip"); d.edge("ag", "xr", dashed=True, points=[(120, 205)])
    tg = [("ecsapi", "ECS API", "ecs", 60), ("ecrr", "ECR (pull image)", "ecr", 114), ("cwl", "CloudWatch Logs", "logs", 168),
          ("sec", "Secrets Manager /\nSSM Parameter Store", "secrets-manager", 222), ("s3", "S3", "s3", 260), ("ddb", "DynamoDB", "dynamodb", 330)]
    tg[4] = ("s3", "S3", "s3", 260)
    for bid, lab, ic, y in tg:
        row(d, bid, 730, y if bid != "s3" else 260, 210, ic, lab, h=44, isize=34)
    d.edge("ip", "ecsapi", points=[(580, 115), (580, 82)]); d.edge("ip", "ecrr", points=[(600, 115), (600, 136)])
    d.edge("ip", "cwl", points=[(620, 115), (620, 190)]); d.edge("ip", "sec", points=[(640, 115), (640, 244)])
    d.edge("xr", "ecrr", dashed=True, points=[(660, 205), (660, 136)]); d.edge("xr", "cwl", dashed=True, points=[(680, 205), (680, 190)])
    d.edge("xr", "sec", dashed=True, points=[(700, 205), (700, 244)])
    d.edge("tra", "s3"); d.edge("trb", "ddb")
    d.text("leg", 20, 400, 920, 30, "solid = course slide · dashed = docs: on Fargate there is no instance profile, so the task execution role does the image pulls, logs and secrets", size=9, italic=True)
    d.group("doc", 20, 436, 920, 196, "Docs: there are THREE roles, not two", "aws-security", aws=True, icon="iam", size=12)
    d.text("doct", 34, 466, 900, 162, "Course: the instance profile (EC2 launch type only) is used by the ECS agent to call the ECS API, send container logs to CloudWatch Logs, pull images\n"
           "from ECR and read secrets from Secrets Manager / SSM Parameter Store. The task role gives each task its own permissions.\n"
           "1. Container instance role (instance profile, ecsInstanceRole, AmazonEC2ContainerServiceforEC2Role): lets the ECS agent and Docker daemon call AWS APIs.\n"
           "   EC2 and external (Anywhere) instances only. Never Fargate.\n"
           "2. Task EXECUTION role (ecsTaskExecutionRole, AmazonECSTaskExecutionRolePolicy): used by the ECS / Fargate agent to PULL images from private ECR,\n"
           "   SEND logs to CloudWatch Logs (awslogs) and FETCH secrets (Secrets Manager / SSM Parameter Store) for the task. Containers can't use it.\n"
           "3. Task role (in the task definition; trust ecs-tasks.amazonaws.com): permissions for YOUR APP code (S3, DynamoDB...). Credentials from\n"
           "   169.254.170.2, rotated, valid 6 h by default. One role per task definition / service = least privilege.\n"
           "Exam: \"container can't read the S3 bucket\" → fix the TASK role. \"Task fails: can't pull image / can't fetch secret\" → fix the task EXECUTION role.", size=10, align="left", valign="top")
    return d


def ctr_lb_volumes():
    d = Diagram("ctr-04-ecs-lb-volumes", 960, 690, "ECS load balancer integration and data volumes (EFS, S3 Files)")
    d.group("lb", 20, 46, 920, 250, "Load balancer integration", "white", aws=True, icon="elb", size=12)
    node(d, "u", 50, 140, "users", "Users", size=44, w=80)
    node(d, "alb", 210, 140, "alb", "Application\nLoad Balancer", size=48, w=120)
    d.edge("u", "alb", "80/443")
    d.group("cl", 340, 80, 300, 200, "ECS cluster", "white", aws=True, icon="ecs", size=11)
    for i in range(2):
        d.group(f"i{i}", 356, 110 + i * 84, 268, 76, "EC2 instance", "white", aws=True, icon="ec2-instance", size=10)
        for j in range(2):
            d.box(f"t{i}{j}", 380 + j * 120, 138 + i * 84, 110, 34, "ECS task", "card", size=10, bold_first=False, icon="ecs-task", icon_size=22)
        d.edge("alb", f"i{i}")
    d.text("lbt", 654, 80, 280, 210, "• ALB: supported, works for most use\n  cases; dynamic host port mapping.\n  RECOMMENDED by the docs.\n• NLB: only for high throughput / high\n  performance, or to pair with\n  AWS PrivateLink.\n• GWLB: supported (virtual appliances, docs).\n• Classic LB: supported but NOT\n  recommended (no advanced features,\n  no Fargate). Docs now list only\n  ALB / NLB / GWLB.\n• Fargate: target type ip (awsvpc).", size=10, align="left", valign="top")
    d.group("efs", 20, 312, 450, 280, "Data volumes: Amazon EFS", "aws-storage", aws=True, icon="efs", size=12)
    d.group("ec", 36, 344, 418, 100, "ECS cluster", "white", aws=True, icon="ecs", size=10)
    node(d, "e1", 100, 368, "ec2-instance", "EC2 instance", size=40, w=110)
    node(d, "e2", 330, 368, "fargate", "Fargate", size=40, w=110)
    node(d, "efsfs", 215, 460, "efs-fs", "Amazon EFS file system", size=44, w=180)
    d.edge("e1", "efsfs", "mount"); d.edge("e2", "efsfs", "mount")
    d.text("efst", 34, 522, 430, 66, "• Mount EFS onto ECS tasks; EC2 AND Fargate launch types\n• Tasks in ANY AZ share the same data · Fargate + EFS = serverless\n• Use case: persistent multi-AZ shared storage for containers", size=10, align="left")
    d.group("s3f", 490, 312, 450, 280, "Data volumes: Amazon S3 Files (new)", "aws-storage", aws=True, icon="s3", size=12)
    d.group("sc", 506, 344, 418, 100, "ECS cluster", "white", aws=True, icon="ecs", size=10)
    node(d, "m1", 540, 368, "ec2-instance", "Managed\nInstances", size=40, w=100)
    node(d, "m2", 695, 368, "fargate", "Fargate", size=40, w=100)
    node(d, "m3", 850, 368, "ec2", "EC2 (docs: yes)", size=40, w=110)
    node(d, "s3fs", 690, 460, "s3-bucket", "S3 Files file system ↔ S3 bucket", size=44, w=220)
    d.edge("m1", "s3fs", "mount"); d.edge("m2", "s3fs", "mount"); d.edge("m3", "s3fs", "mount", dashed=True)
    d.text("s3t", 504, 522, 430, 66, "• S3 bucket exposed as a file system; changes sync to the bucket\n• Course: Fargate + Managed Instances, EC2 NOT supported.\n  Docs (GA): Fargate, Managed Instances AND EC2. Needs a task role.", size=10, align="left")
    d.box("ex", 20, 606, 920, 70, "Exam\n• \"Shared persistent storage across AZs for Fargate tasks\" → EFS. \"Containers need file access to data already in S3\" → S3 Files.\n"
          "• Fargate also has 20 GiB+ ephemeral storage and can attach EBS volumes (one task, one AZ) — not shared.", "exam", size=10, align="left")
    return d


def ctr_scaling():
    d = Diagram("ctr-05-ecs-auto-scaling", 960, 596, "ECS auto scaling: tasks (Application Auto Scaling) and instances (capacity provider + ASG)")
    d.group("svc", 20, 46, 920, 230, "ECS Service Auto Scaling (task level)", "aws-compute", aws=True, icon="ecs-service", size=12)
    node(d, "cw", 50, 96, "cloudwatch", "CloudWatch metric\n(ECS service CPU)", size=44, w=150)
    node(d, "al", 240, 96, "cw-alarm", "CloudWatch alarm", size=44, w=130)
    node(d, "aas", 430, 96, "app-autoscaling", "Application\nAuto Scaling", size=44, w=130)
    d.group("sa", 590, 76, 330, 110, "ECS service A", "white", aws=True, icon="ecs-service", size=11)
    for i, lab in enumerate(["Task 1", "Task 2", "Task 3 (new)"]):
        node(d, f"tk{i}", 616 + i * 106, 108, "ecs-task", lab, size=36, w=100)
    d.edge("cw", "al", "trigger"); d.edge("al", "aas"); d.edge("aas", "sa", "desired count +1")
    d.text("svt", 34, 196, 900, 76, "Metrics: ECS service average CPU · average memory (scale on RAM) · ALB request count per target (from the ALB)\n"
           "Policies: TARGET TRACKING (keep a metric at a target) · STEP SCALING (on a CloudWatch alarm) · SCHEDULED (date/time) · docs add PREDICTIVE\n"
           "and SQS backlog per task. Fargate auto scaling is much easier to set up (serverless: nothing below the tasks to scale).", size=10, align="left", valign="top")
    d.group("cap", 20, 292, 920, 206, "EC2 launch type: scale the instances under the tasks", "aws-compute", aws=True, icon="ec2-autoscaling", size=12)
    d.box("asgs", 36, 326, 430, 92, "Option 1: Auto Scaling Group scaling\n• scale the ASG on CPU utilization\n• adds EC2 instances over time (slower, not task-aware)", "card", size=10, align="left", icon="ec2-autoscaling", icon_size=30)
    d.box("cps", 494, 326, 430, 92, "Option 2: ECS cluster capacity provider (recommended)\n• automatically provisions and scales infrastructure for tasks\n• paired with an ASG; adds EC2 when CPU / RAM is missing", "aws-compute", size=10, align="left", icon="ecs", icon_size=30)
    d.text("cpt", 34, 426, 900, 112, "How a capacity provider scales (docs): \"managed scaling\" makes ECS create a target tracking policy on the ASG using the metric\n"
           "CapacityProviderReservation = instances needed / instances running × 100 (target capacity default 100%). Managed termination protection stops\n"
           "the ASG terminating instances that still run tasks. Strategy: base (minimum tasks on one provider) + weight (ratio), e.g. base 2 on FARGATE,\n"
           "weight 1 FARGATE : 3 FARGATE_SPOT. Fargate Spot: 2-minute warning (SIGTERM + EventBridge event), discounted, can be interrupted.", size=10, align="left", valign="top")
    d.box("ex", 20, 512, 920, 70, "Exam\n• ECS Service Auto Scaling (number of TASKS) ≠ EC2 Auto Scaling (number of INSTANCES).\n"
          "• \"Tasks stuck PROVISIONING / not enough CPU or memory on the cluster\" → capacity provider with managed scaling (or use Fargate).", "exam", size=10, align="left")
    return d


def ctr_patterns():
    d = Diagram("ctr-06-ecs-event-patterns", 960, 700, "ECS with EventBridge and SQS: four application patterns")
    d.group("p1", 20, 46, 920, 170, "1) ECS task invoked by EventBridge (S3 upload → process → DynamoDB)", "aws-appint", aws=True, icon="eventbridge", size=11)
    node(d, "c", 40, 86, "client", "Client", size=40, w=80)
    node(d, "b", 160, 86, "s3-bucket", "S3 bucket", size=40, w=90)
    node(d, "eb", 300, 86, "eventbridge", "EventBridge\nrule: run ECS task", size=40, w=140)
    d.group("f1", 460, 74, 270, 128, "Fargate (ECS cluster, VPC)", "white", aws=True, icon="fargate", size=10)
    node(d, "t1", 480, 108, "ecs-task", "Task (new)", size=40, w=90)
    d.box("r1", 580, 112, 140, 44, "Task role:\nS3 + DynamoDB", "aws-security", size=9, icon="iam-role", icon_size=22)
    node(d, "dd", 820, 86, "dynamodb", "DynamoDB\n(save result)", size=40, w=110)
    d.edge("c", "b", "upload"); d.edge("b", "eb", "event"); d.edge("eb", "t1", "run task")
    d.edge("t1", "b", "get object", dashed=True, points=[(500, 196), (180, 196)]); d.edge("f1", "dd", "save")
    d.group("p2", 20, 230, 450, 170, "2) Invoked by an EventBridge SCHEDULE", "aws-appint", aws=True, icon="eventbridge-scheduler", size=11)
    node(d, "s", 50, 276, "eventbridge-scheduler", "EventBridge\nevery 1 hour", size=40, w=110)
    node(d, "t2", 210, 276, "fargate", "Fargate task (new)\nbatch processing", size=40, w=140)
    node(d, "s3b", 380, 276, "s3", "Amazon S3", size=40, w=90)
    d.edge("s", "t2", "run task"); d.edge("t2", "s3b", "task role")
    d.text("p2t", 34, 352, 430, 44, "Cron-style batch jobs without a server waiting all day.", size=10, align="left")
    d.group("p3", 490, 230, 450, 170, "3) SQS queue example", "aws-appint", aws=True, icon="sqs", size=11)
    node(d, "m", 510, 276, "sqs-message", "Messages", size=36, w=80)
    node(d, "q", 610, 276, "sqs-queue", "SQS queue", size=40, w=90)
    d.group("sv", 720, 262, 210, 90, "Service A", "white", aws=True, icon="ecs-service", size=10)
    for i in range(3):
        d.icon(f"q{i}", 736 + i * 64, 294, "ecs-task", 34)
    d.edge("m", "q"); d.edge("sv", "q", "poll")
    d.text("p3t", 504, 352, 430, 44, "ECS Service Auto Scaling adds tasks as the queue grows\n(docs: scale on backlog per task).", size=10, align="left")
    d.group("p4", 20, 414, 920, 170, "4) Intercept STOPPED tasks with EventBridge", "aws-appint", aws=True, icon="eventbridge", size=11)
    node(d, "et", 60, 460, "ecs-task", "ECS task\n(containers exited)", size=40, w=140)
    node(d, "ep", 300, 460, "eventbridge-rule", "EventBridge\nevent pattern", size=40, w=120)
    node(d, "sn", 520, 460, "sns-topic", "SNS topic", size=40, w=100)
    node(d, "ad", 740, 460, "user", "Administrator\n(email)", size=40, w=110)
    d.edge("et", "ep", "event"); d.edge("ep", "sn", "trigger"); d.edge("sn", "ad", "email")
    d.text("p4t", 34, 536, 900, 44, "ECS sends task state change events to EventBridge; match lastStatus STOPPED (and stoppedReason / exit code) to alert.", size=10, align="left")
    d.box("ex", 20, 598, 920, 88, "Exam\n• \"Run a container when a file lands in S3\" → S3 event → EventBridge rule → ECS RunTask (Fargate), task role for S3/DynamoDB.\n"
          "• \"Run a container every hour / nightly\" → EventBridge schedule (Scheduler) → ECS task.   • \"Workers drain a queue\" → ECS service + SQS + service auto scaling.\n"
          "• \"Notify when a task stops / crashes\" → EventBridge event pattern → SNS.", "exam", size=10, align="left")
    return d


def ctr_ecr():
    d = Diagram("ctr-07-ecr", 960, 520, "Amazon ECR: private and public registry for container images")
    d.group("repo", 20, 46, 430, 330, "ECR repository", "aws-compute", aws=True, icon="ecr", size=12)
    node(d, "ia", 90, 84, "container-image", "Docker image A", size=44, w=120)
    node(d, "ib", 300, 84, "container-image", "Docker image B", size=44, w=120)
    d.group("cl", 60, 204, 350, 156, "ECS cluster", "white", aws=True, icon="ecs", size=11)
    d.group("in", 80, 236, 310, 108, "EC2 instance", "white", aws=True, icon="ec2-instance", size=10)
    d.box("ro", 150, 270, 170, 44, "IAM role", "aws-security", size=11, bold_first=False, icon="iam-role", icon_size=28)
    d.edge("ia", "ro", "pull"); d.edge("ib", "ro", "pull")
    d.group("ft", 470, 46, 470, 330, "Features", "card", aws=True, size=12)
    d.text("ftt", 484, 76, 450, 296, "Course\n• Store and manage Docker images on AWS\n• Private and public repositories (ECR Public Gallery)\n• Fully integrated with ECS, backed by Amazon S3\n• Access controlled through IAM (permission error → policy)\n• Image vulnerability scanning, versioning, tags, lifecycle\n\nDocs\n• Scanning: BASIC (OS CVEs, manual or on push) or\n  ENHANCED (Amazon Inspector: OS + language packages,\n  on push or continuous)\n• Lifecycle policies expire old / untagged images\n• Cross-Region and cross-account replication (registry setting)\n• Pull through cache for upstream registries (Docker Hub...)\n• Tag immutability, encryption, repository policies", size=10, align="left", valign="top")
    d.box("ex", 20, 390, 920, 116, "Exam\n• \"Private Docker registry on AWS, IAM controlled\" → ECR. \"Pull fails with AccessDenied\" → IAM policy (task execution role on Fargate,\n"
          "  instance role on EC2) or the repository policy for cross-account.\n"
          "• \"Find vulnerabilities in images\" → ECR scanning (enhanced = Amazon Inspector, continuous).\n"
          "• \"Too many old images / storage cost\" → lifecycle policy. \"Same image in another Region / account\" → replication.\n"
          "• \"Docker Hub rate limits\" → ECR pull through cache.", "exam", size=10, align="left")
    return d


def ctr_eks():
    d = Diagram("ctr-08-eks-nodes-storage", 960, 590, "Amazon EKS: node types and data volumes")
    types = [("Managed node groups", "ec2-autoscaling", "aws-compute", "• EKS creates and manages the nodes\n  (EC2 instances) for you\n• Nodes are part of an ASG\n  managed by EKS\n• On-Demand or Spot\n• Updates drain nodes,\n  respect PodDisruptionBudgets"),
             ("Self-managed nodes", "ec2-instance", "aws-gen", "• Nodes created by YOU, registered\n  to the cluster, in your own ASG\n• Prebuilt Amazon EKS optimized\n  AMI (now AL2023 / Bottlerocket;\n  AL2 AMIs stopped 26 Nov 2025)\n• On-Demand or Spot\n• Most manual maintenance"),
             ("AWS Fargate", "fargate", "aws-compute", "• No maintenance, no nodes\n• Fargate profile picks pods\n• Private subnets only, IP targets\n• No DaemonSets, privileged\n  pods, GPUs, EBS or Spot\n• EFS works (static only)")]
    for i, (t, ic, col, b) in enumerate(types):
        x = 20 + i * 232
        d.group(f"n{i}", x, 46, 222, 190, t, col, aws=True, icon=ic, size=11)
        d.text(f"n{i}t", x + 10, 78, 206, 152, b, size=10, align="left", valign="top")
    d.group("new", 716, 46, 224, 190, "Newer (docs)", "aws-gen", aws=True, icon="eks", size=11)
    d.text("newt", 726, 78, 208, 152, "• EKS Auto Mode: AWS runs\n  compute (Karpenter-based),\n  networking, LB, storage;\n  Bottlerocket nodes, max\n  21-day lifetime\n• Hybrid nodes: your on-prem\n  machines join an EKS cluster\n• Mix any of these in one\n  cluster", size=10, align="left", valign="top")
    d.group("st", 20, 252, 920, 230, "EKS data volumes: StorageClass + CSI driver", "aws-storage", aws=True, icon="ebs", size=12)
    node(d, "pod", 60, 320, "container", "Pod", size=44, w=80)
    d.box("pvc", 170, 310, 150, 60, "PVC\n(claim)", "card", size=10, auto_icon=False)
    d.box("sc", 350, 310, 170, 60, "StorageClass\n(manifest you specify)", "card", size=10, auto_icon=False)
    d.box("csi", 550, 310, 150, 60, "CSI driver\n(Container Storage\nInterface)", "aws-storage", size=10, auto_icon=False)
    d.edge("pod", "pvc"); d.edge("pvc", "sc"); d.edge("sc", "csi")
    for i, (ic, lab) in enumerate([("ebs", "Amazon EBS"), ("efs", "Amazon EFS (+ Fargate)"), ("fsx-lustre", "FSx for Lustre"), ("fsx-ontap", "FSx for NetApp ONTAP")]):
        row(d, f"sv{i}", 730, 270 + i * 46, 200, ic, lab, h=40, isize=30)
        d.edge("csi", f"sv{i}", points=[(715, 340), (715, 290 + i * 46)])
    d.text("stt", 34, 410, 900, 108, "Course list: EBS, EFS (works with Fargate), FSx for Lustre, FSx for NetApp ONTAP.\n"
           "Docs add: FSx for OpenZFS, Amazon File Cache, Mountpoint for Amazon S3, S3 Files (through the EFS CSI driver, not on Fargate), instance store.\n"
           "EBS = one AZ, one node (ReadWriteOnce) · EFS = many pods across AZs (ReadWriteMany) · Fargate pods: EFS only, no EBS.\n"
           "Also: one EKS cluster per Region for multi-Region; logs and metrics with CloudWatch Container Insights.", size=10, align="left", valign="top")
    d.box("ex", 20, 496, 920, 80, "Exam\n• \"Already use Kubernetes on-prem or in another cloud, move to AWS\" → EKS (Kubernetes is cloud-agnostic). Otherwise ECS is simpler.\n"
          "• \"Least node management on EKS\" → Fargate (or Auto Mode). \"Spot nodes managed for me\" → managed node group with Spot capacity type.\n"
          "• \"Shared storage for pods in several AZs\" → EFS CSI driver. \"Fast block storage for one pod\" → EBS CSI driver.", "exam", size=10, align="left")
    return d


def ctr_anywhere():
    d = Diagram("ctr-09-ecs-eks-anywhere", 960, 600, "ECS Anywhere vs EKS Anywhere: containers on your own infrastructure")
    d.group("ea", 20, 46, 450, 410, "ECS Anywhere", "aws-compute", aws=True, icon="ecs-anywhere", size=12)
    d.group("reg", 36, 78, 418, 96, "AWS Region", "white", aws=True, icon="region", size=10)
    d.box("cp", 56, 108, 380, 50, "Fully managed ECS control plane", "aws-compute", size=10, bold_first=False, icon="ecs", icon_size=30)
    d.group("dc", 36, 214, 418, 104, "Your data center / VMs", "white", aws=True, icon="corp-dc", size=10)
    d.box("srv", 56, 246, 380, 56, "Server: ECS container agent + SSM agent\ntasks run with launch type EXTERNAL", "card", size=10, icon="server", icon_size=30)
    d.edge("srv", "cp", "stable connection\nto the Region", both=True)
    d.text("eat", 34, 326, 430, 126, "• Run native ECS tasks on customer-managed infrastructure\n• MUST have a stable connection to the AWS Region\n• Use case: compliance, regulatory, latency requirements\n• Docs: no service load balancing, no service discovery, no\n  awsvpc, no capacity providers, no EFS; Linux only now\n  (Windows deprecated); SSM rotates credentials every 30 min", size=10, align="left", valign="top")
    d.group("ka", 490, 46, 450, 410, "EKS Anywhere", "aws-compute", aws=True, icon="eks-anywhere", size=12)
    d.group("dc2", 506, 78, 418, 120, "Your data center (vSphere, bare metal, Nutanix, CloudStack, Snow)", "white", aws=True, size=10)
    d.box("kc", 526, 110, 380, 72, "Kubernetes cluster: control plane AND\nworkers on YOUR infrastructure\nbuilt on Amazon EKS Distro", "card", size=10, icon="eks-distro", icon_size=30)
    node(d, "con", 690, 236, "eks", "EKS console\n(via EKS Connector, optional)", size=40, w=200)
    d.edge("kc", "con", "optional", dashed=True)
    d.text("kat", 504, 312, 430, 140, "• Create / operate Kubernetes clusters OUTSIDE AWS\n• EKS Distro = AWS's bundled Kubernetes release\n• Install with the EKS Anywhere installer (eksctl anywhere)\n• Fully connected / partially disconnected: connect via\n  EKS Connector, use the EKS console\n• Fully disconnected: EKS Distro + open-source tools\n• User-managed; free, optional paid Enterprise Subscription", size=10, align="left", valign="top")
    d.box("ex", 20, 470, 920, 116, "The difference that gets tested\n• ECS Anywhere: control plane stays IN AWS; your servers only run tasks → needs a stable link to the Region.\n"
          "• EKS Anywhere: the whole cluster (control plane too) runs on YOUR hardware → can run air-gapped / fully disconnected.\n"
          "• EKS Hybrid Nodes (docs): control plane in AWS (EKS), worker nodes on-prem — the Kubernetes version of the ECS Anywhere idea.\n"
          "• Keyword \"on-premises containers + compliance / data residency / low latency, managed from AWS\" → ECS Anywhere (or EKS Hybrid Nodes).", "exam", size=10, align="left")
    return d


CONTAINERS = [ctr_docker, ctr_services, ctr_iam, ctr_lb_volumes, ctr_scaling, ctr_patterns, ctr_ecr, ctr_eks, ctr_anywhere]


# ---- Serverless (course section 16) -------------------------------------------------------------
def sls_overview():
    d = Diagram("sls-01-serverless-overview", 960, 640, "Serverless on AWS: you deploy code, AWS runs (and hides) the servers")
    d.group("what", 20, 46, 450, 210, "What's serverless?", "aws-compute", aws=True, icon="lambda", size=12)
    d.text("wt", 34, 78, 430, 170, "• New paradigm: developers don't manage servers anymore\n• They just deploy code... they just deploy FUNCTIONS!\n• Initially: Serverless == FaaS (Function as a Service)\n• Pioneered by AWS Lambda; now also anything managed:\n  databases, messaging, storage, etc.\n• Serverless does NOT mean there are no servers:\n  you just don't manage / provision / see them", size=10, align="left", valign="top")
    d.group("svc", 490, 46, 450, 210, "Serverless in AWS (course list)", "aws-appint", aws=True, size=12)
    items = [("lambda", "AWS Lambda"), ("dynamodb", "DynamoDB"), ("cognito", "Amazon Cognito"), ("api-gateway", "API Gateway"), ("s3", "Amazon S3"),
             ("sns", "SNS & SQS"), ("firehose", "Data Firehose"), ("aurora", "Aurora Serverless"), ("step-functions", "Step Functions"), ("fargate", "Fargate")]
    for i, (ic, lab) in enumerate(items):
        node(d, f"s{i}", 520 + (i % 5) * 84, 80 + (i // 5) * 86, ic, lab, size=36, w=90, lsize=9)
    d.group("ec2", 20, 272, 450, 200, "Amazon EC2", "aws-gen", aws=True, icon="ec2", size=12)
    node(d, "ei", 50, 316, "ec2-instance", "Virtual server", size=48, w=110)
    d.text("et", 170, 306, 290, 150, "• Virtual SERVER in the cloud\n• Limited by RAM and CPU\n• Continuously running (you pay while it runs)\n• Scaling means intervention to\n  add / remove servers", size=10, align="left", valign="top")
    d.group("lam", 490, 272, 450, 200, "AWS Lambda", "aws-compute", aws=True, icon="lambda", size=12)
    node(d, "li", 520, 316, "lambda-fn", "Virtual function", size=48, w=110)
    d.text("lt", 640, 306, 290, 150, "• Virtual FUNCTIONS: no servers to manage!\n• Limited by time: SHORT executions\n  (course 15 min; docs now 30 min)\n• Runs ON-DEMAND (pay per request + duration)\n• Scaling is AUTOMATED", size=10, align="left", valign="top")
    d.box("ben", 20, 488, 450, 136, "Benefits of Lambda\n• Easy pricing: pay per request and compute time\n• Free tier: 1M requests + 400,000 GB-seconds per month\n• Integrated with the whole AWS suite and many languages\n• Easy monitoring through CloudWatch\n• Up to 10 GB (10,240 MB) of RAM per function\n• More RAM also gives more CPU and network", "card", size=10, align="left", icon="lambda", icon_size=30)
    d.box("lang", 490, 488, 450, 136, "Languages (docs, Nov 2026)\n• Managed: Node.js, Python, Java, .NET, Ruby (course adds PowerShell)\n• OS-only runtime provided.al2023 for Go, Rust, anything\n  (custom runtime / Runtime API; go1.x is deprecated)\n• Container image up to 10 GB, must implement the Lambda\n  Runtime API (AWS base images include it)\n• Arbitrary Docker images → ECS / Fargate is preferred", "exam", size=10, align="left")
    return d


def sls_examples():
    d = Diagram("sls-02-lambda-examples", 960, 560, "Lambda integrations and two classic examples: thumbnails and a serverless CRON job")
    d.group("int", 20, 46, 920, 130, "Main Lambda integrations (event sources and targets)", "aws-compute", aws=True, icon="lambda", size=12)
    items = [("api-gateway", "API Gateway"), ("kinesis-data-streams", "Kinesis"), ("dynamodb", "DynamoDB"), ("s3", "S3"), ("cloudfront", "CloudFront"),
             ("eventbridge", "EventBridge\n(CW Events)"), ("logs", "CloudWatch\nLogs"), ("sns", "SNS"), ("sqs", "SQS"), ("cognito", "Cognito")]
    for i, (ic, lab) in enumerate(items):
        node(d, f"i{i}", 50 + i * 90, 80, ic, lab, size=36, w=88, lsize=9)
    d.group("th", 20, 192, 920, 170, "Example: serverless thumbnail creation", "aws-storage", aws=True, icon="s3", size=12)
    node(d, "u", 40, 236, "users", "User", size=40, w=70)
    node(d, "b1", 170, 236, "s3-bucket", "S3 bucket\n(new image)", size=44, w=110)
    node(d, "fn", 400, 236, "lambda-fn", "Lambda function\ncreates a thumbnail", size=48, w=150)
    node(d, "b2", 680, 214, "s3-bucket", "S3: new thumbnail", size=40, w=150)
    node(d, "db", 680, 286, "dynamodb", "DynamoDB: metadata", size=36, w=150)
    d.edge("u", "b1", "upload"); d.edge("b1", "fn", "S3 event\n(trigger)"); d.edge("fn", "b2", "push"); d.edge("fn", "db", "push")
    d.text("tht", 760, 290, 170, 66, "image name, image\nsize, creation date,\netc.", size=10, align="left")
    d.group("cr", 20, 378, 920, 166, "Example: serverless CRON job", "aws-appint", aws=True, icon="eventbridge", size=12)
    node(d, "eb", 120, 420, "eventbridge-scheduler", "EventBridge (CloudWatch Events)\nrule / Scheduler: every 1 hour", size=48, w=230)
    node(d, "cf", 520, 420, "lambda-fn", "Lambda function\nperforms a task", size=48, w=150)
    d.edge("eb", "cf", "trigger")
    d.text("crt", 680, 410, 250, 120, "No EC2 instance waiting all day\nto run a cron script: pay only\nfor the runs. Docs: EventBridge\nScheduler (cron / rate, time zones,\none-time schedules) is the newer\nway; rules still work.", size=10, align="left", valign="top")
    return d


def sls_limits_pricing():
    d = Diagram("sls-03-lambda-limits-pricing", 960, 610, "Lambda limits (per Region) and pricing")
    d.group("ex", 20, 46, 450, 290, "Execution limits", "aws-compute", aws=True, icon="lambda", size=12)
    rows = [("Memory", "128 MB - 10,240 MB (1 MB steps)"), ("Max timeout", "course 900 s · docs 1,800 s (30 min)"), ("Environment variables", "4 KB total"),
            ("/tmp (ephemeral) disk", "512 MB - 10,240 MB"), ("Concurrent executions", "1,000 per Region (raise to 10,000s)"), ("Payload (docs)", "6 MB sync · 1 MB async")]
    for i, (k, v) in enumerate(rows):
        d.box(f"ek{i}", 34, 80 + i * 40, 170, 34, k, "aws-compute", size=10, bold_first=False, auto_icon=False)
        d.box(f"ev{i}", 208, 80 + i * 40, 248, 34, v, "card", size=10, bold_first=False, auto_icon=False)
        square(d, f"ek{i}", f"ev{i}")
    d.group("dp", 490, 46, 450, 290, "Deployment limits", "aws-compute", aws=True, icon="lambda", size=12)
    rows = [("Zipped package", "50 MB (direct upload)"), ("Unzipped code + layers", "250 MB"), ("Container image (docs)", "10 GB uncompressed"),
            ("Layers (docs)", "5 per function"), ("/tmp at startup", "load other files into /tmp"), ("Env variables", "4 KB")]
    for i, (k, v) in enumerate(rows):
        d.box(f"dk{i}", 504, 80 + i * 40, 170, 34, k, "aws-compute", size=10, bold_first=False, auto_icon=False)
        d.box(f"dv{i}", 678, 80 + i * 40, 248, 34, v, "card", size=10, bold_first=False, auto_icon=False)
        square(d, f"dk{i}", f"dv{i}")
    d.group("pr", 20, 352, 920, 160, "Pricing (x86, first tier)", "aws-gen", aws=True, size=12)
    d.box("pc", 34, 384, 440, 116, "Pay per CALLS\n• first 1,000,000 requests per month free\n• then $0.20 per 1 million requests\n  ($0.0000002 per request)", "card", size=10, align="left", icon="lambda-fn", icon_size=30)
    d.box("pd", 486, 384, 440, 116, "Pay per DURATION (1 ms increments) × memory\n• 400,000 GB-seconds per month free\n  = 400,000 s at 1 GB · 3,200,000 s at 128 MB\n• then $0.0000166667 per GB-second\n  → $1.00 buys ~60,000 GB-s (slide says 600,000: wrong)", "card", size=10, align="left")
    d.box("tip", 20, 526, 920, 68, "Exam\n• Job longer than 15 min (exam) / 30 min (docs), or > 10 GB RAM → not Lambda (ECS / Fargate / EC2 / Batch).  • Big dependencies → layers or a container image.\n"
          "• \"Very cheap, pay only when it runs\" → Lambda. Usually cheaper than an always-on EC2 for spiky or low traffic.", "exam", size=10, align="left")
    return d


def sls_concurrency():
    d = Diagram("sls-04-lambda-concurrency", 960, 700, "Lambda concurrency: limit, throttling, reserved vs provisioned")
    d.group("lim", 20, 46, 920, 186, "Account concurrency (default 1,000 per Region) shared by ALL functions", "aws-compute", aws=True, icon="lambda", size=12)
    node(d, "u1", 50, 90, "users", "Many users", size=40, w=90)
    node(d, "alb", 190, 90, "alb", "ALB", size=40, w=80)
    node(d, "fa", 330, 90, "lambda-fn", "Function A\nuses all 1,000", size=40, w=110)
    node(d, "u2", 50, 170, "user", "Few users", size=30, w=90)
    node(d, "api", 190, 166, "api-gateway", "API Gateway", size=34, w=90)
    node(d, "fb", 333, 166, "lambda-fn", "Function B\nTHROTTLE!", size=34, w=110)
    d.edge("u1", "alb"); d.edge("alb", "fa"); d.edge("u2", "api"); d.edge("api", "fb")
    d.text("limt", 470, 76, 460, 146, "Concurrency issue: if you don't reserve (= limit) concurrency,\none busy function can use ALL the account's concurrency and\nyour other applications (other functions, SDK / CLI calls) get\nthrottled. Fix: reserved concurrency on the busy function (caps\nit) and on critical functions (guarantees them a share).\nDocs: each function also scales by at most 1,000 environments\nevery 10 seconds; higher account limit → Service Quotas / support.", size=10, align="left", valign="top")
    d.group("thr", 20, 242, 450, 210, "Throttle behaviour (over the limit)", "aws-security", aws=True, size=12)
    d.box("sy", 34, 274, 422, 60, "SYNCHRONOUS (API Gateway, ALB, SDK RequestResponse)\n→ error 429 TooManyRequestsException (\"ThrottleError\")\n   the caller must retry", "card", size=10, align="left")
    d.box("as", 34, 342, 422, 100, "ASYNCHRONOUS (S3, SNS, EventBridge...)\n→ Lambda puts the event back in its internal queue and retries\n   for up to 6 hours, backoff 1 s → max 5 min (429 and 5xx)\n→ then DLQ (SQS/SNS) or an on-failure destination\n   (docs prefer destinations: SQS, SNS, Lambda, EventBridge, S3)", "card", size=10, align="left")
    d.group("rp", 490, 242, 450, 210, "Reserved vs provisioned concurrency", "aws-compute", aws=True, icon="lambda", size=12)
    d.box("rs", 504, 274, 422, 80, "RESERVED: max instances for ONE function (= limit AND\nguarantee). Taken from the pool, other functions can't\nuse it. No extra charge. 0 = function never runs.\nLambda keeps 100 unreserved for functions without one.", "card", size=10, align="left")
    d.box("pv", 504, 362, 422, 80, "PROVISIONED: environments INITIALIZED in advance\n(no cold starts). Counts against reserved / account\nconcurrency. Extra charge. Manage with Application\nAuto Scaling (schedule or target utilization).", "aws-compute", size=10, align="left")
    d.group("cs", 20, 468, 920, 140, "Cold start vs provisioned concurrency", "aws-gen", aws=True, size=12)
    d.box("c1", 34, 500, 290, 96, "Cold start\nnew environment → download code,\nstart runtime, run code OUTSIDE the\nhandler (INIT, max 10 s). Big init\n(code, deps, SDK) = slower 1st request", "card", size=10, align="left")
    d.box("c2", 334, 500, 290, 96, "Warm invoke\nenvironment reused: only the\nhandler runs. Docs: cold starts are\n< 1% of invocations, 100 ms to > 1 s.\nInit time is billed.", "card", size=10, align="left")
    d.box("c3", 634, 500, 292, 96, "Provisioned concurrency\nconcurrency allocated BEFORE the\nfunction is invoked → the cold start\nnever happens, low latency for all.\nVPC cold starts were cut in 2019.", "aws-compute", size=10, align="left")
    d.box("tip", 20, 622, 920, 64, "Exam\n• \"Limit a function so it can't starve others / protect a downstream DB\" → RESERVED concurrency.  • \"Remove cold starts, predictable low latency\" → PROVISIONED.\n"
          "• \"Java / Python / .NET slow start, no extra cost (Java)\" → SnapStart.  • Async event failed after retries → DLQ or on-failure destination.", "exam", size=10, align="left")
    return d


def sls_snapstart():
    d = Diagram("sls-05-lambda-snapstart", 960, 470, "Lambda SnapStart: start from a snapshot of an initialized function")
    for gid, x, title, col, steps in [("off", 20, "SnapStart disabled", "aws-gen", ["Invoke", "Init\n(every cold\nstart)", "Invoke\n(handler)", "Shutdown"]),
                                      ("on", 490, "SnapStart enabled", "aws-compute", ["Invoke", "Restore from\nsnapshot (pre-\ninitialized)", "Invoke\n(handler)", "Shutdown"])]:
        d.group(gid, x, 46, 450, 190, title, col, aws=True, icon="lambda", size=12)
        for i, s in enumerate(steps):
            d.box(f"{gid}{i}", x + 14 + i * 108, 100, 100, 70, s, "aws-compute" if (gid == "on" and i == 1) else "card", size=10, bold_first=False, auto_icon=False)
            if i:
                d.edge(f"{gid}{i-1}", f"{gid}{i}")
        d.text(f"{gid}t", x + 14, 180, 420, 50, "Lambda invocation lifecycle phases: Init → Invoke → Shutdown" if gid == "off" else "Init ran ONCE, when the version was published", size=10, italic=True)
    d.box("how", 20, 252, 450, 140, "How it works (when you publish a new version)\n1. Lambda initializes your function\n2. Takes a snapshot of the memory and disk state\n   of the initialized function (Firecracker microVM)\n3. Snapshot is cached (encrypted) for low-latency access\n4. Invokes RESUME from the snapshot: no init from scratch", "card", size=10, align="left")
    d.box("doc", 490, 252, 450, 140, "Docs (Nov 2026)\n• Runtimes: Java 11+, Python 3.12+, .NET 8+ (not Node, Ruby, OS-only)\n• Java: no extra cost. Python / .NET: pay for snapshot caching\n  (per version, min 3 h) and each restore\n• Published versions / aliases only, not $LATEST\n• Not with provisioned concurrency, EFS, S3 Files, /tmp > 512 MB", "exam", size=10, align="left")
    d.box("tip", 20, 406, 920, 48, "Course: \"up to 10x faster at no extra cost for Java, Python & .NET\". Docs: startup \"from several seconds to as low as sub-second\"; the no-cost part is Java only.\n"
          "Caveat: anything unique made during init (IDs, secrets, random seeds, network connections) is shared by every restored copy, so create it in the handler.", "aws-gen", size=10, align="left", bold_first=False)
    return d


def sls_edge():
    d = Diagram("sls-06-cloudfront-functions-lambda-edge", 960, 772, "Customization at the edge: CloudFront Functions vs Lambda@Edge")
    d.group("flow", 20, 46, 920, 190, "Where each one can run (the four CloudFront triggers)", "aws-gen", aws=True, icon="cloudfront", size=12)
    node(d, "cl", 50, 110, "client", "Client (viewer)", size=44, w=110)
    node(d, "cf", 410, 110, "cloudfront", "CloudFront\n(edge location)", size=48, w=140)
    node(d, "or", 800, 110, "server", "Origin\n(S3, ALB, HTTP)", size=44, w=130)
    d.edge("cl", "cf", "viewer request", points=[(250, 120)]); d.edge("cf", "cl", "viewer response", points=[(250, 150)])
    d.edge("cf", "or", "origin request", points=[(680, 120)]); d.edge("or", "cf", "origin response", points=[(680, 150)])
    d.text("ft", 34, 176, 900, 56, "CloudFront Functions: VIEWER request / response only.  Lambda@Edge: all FOUR (viewer + origin request / response).\n"
           "Viewer request = after CloudFront receives it · Origin request = before forwarding to the origin\nOrigin response = after the origin answers · Viewer response = before CloudFront replies to the viewer", size=10, align="left")
    hdr = ["", "CloudFront Functions", "Lambda@Edge"]
    rows = [("Runtime", "JavaScript (ECMAScript 5.1; runtime 2.0)", "Node.js, Python"),
            ("Scale", "millions of requests / second", "10,000 requests / second per Region"),
            ("Triggers", "viewer request / response", "viewer + origin request / response"),
            ("Max execution time", "sub-ms (compute utilization 0-100)", "docs: up to 30 s, all 4 events (slide: 5-10 s)"),
            ("Max memory", "2 MB", "viewer 128 MB · origin up to 10,240 MB"),
            ("Package size", "10 KB", "docs: 50 MB (slide: 1 MB - 50 MB)"),
            ("Network / file system", "1 call to own origin (docs) / no", "yes / yes"),
            ("Request body", "no", "yes (if \"include body\")"),
            ("Where you author it", "in CloudFront (native feature)", "Lambda in us-east-1, numbered version"),
            ("Pricing", "$0.10 / 1M; 2M free per month", "$0.60 / 1M + duration; no free tier")]
    for j, h in enumerate(hdr):
        d.box(f"h{j}", 20 + [0, 200, 570][j], 252, [196, 366, 350][j], 30, h, "aws-gen" if j else "none", size=11, bold=True, auto_icon=False)
        square(d, f"h{j}")
    for i, r in enumerate(rows):
        for j, t in enumerate(r):
            d.box(f"r{i}{j}", 20 + [0, 200, 570][j], 286 + i * 30, [196, 366, 350][j], 28, t, "aws-compute" if j == 0 else "card", size=10, bold_first=False, auto_icon=False)
            square(d, f"r{i}{j}")
    d.box("uc1", 20, 594, 450, 100, "CloudFront Functions use cases\n• Cache key normalization (headers, cookies, query strings, URL)\n• Header manipulation (insert / modify / delete)\n• URL rewrites or redirects\n• Request authN / authZ: create + validate tokens (JWT)", "card", size=10, align="left", icon="cloudfront-functions", icon_size=28)
    d.box("uc2", 490, 594, 450, 100, "Lambda@Edge use cases\n• Longer execution time (several ms) · adjustable CPU / memory\n• Code depends on 3rd-party libraries (e.g. AWS SDK)\n• Network access to external services for processing\n• File system access or access to the HTTP request BODY", "card", size=10, align="left", icon="lambda-fn", icon_size=28)
    d.box("tip", 20, 708, 920, 48, "Exam: \"rewrite URL / add header / validate JWT at huge scale, cheapest\" → CloudFront Functions.  \"Call another AWS service / read body / > 1 ms\" → Lambda@Edge.\n1/6 = request fee only ($0.10 vs $0.60 per 1M); Lambda@Edge also bills duration. Lambda@Edge: no VPC, env vars, layers, container images or arm64.", "exam", size=10, align="left", bold_first=False)
    return d


def sls_vpc_rds():
    d = Diagram("sls-07-lambda-vpc-rds-proxy", 960, 672, "Lambda networking: default (AWS-owned VPC), in your VPC, and with RDS Proxy")
    d.group("df", 20, 46, 450, 250, "Lambda by default", "aws-gen", aws=True, size=12)
    d.group("awsv", 34, 78, 180, 120, "AWS-owned VPC", "white", aws=True, size=10)
    node(d, "lf", 100, 110, "lambda-fn", "Lambda", size=40, w=80)
    node(d, "www", 340, 82, "internet", "Public www", size=34, w=100)
    node(d, "ddb", 340, 148, "dynamodb", "DynamoDB", size=34, w=100)
    d.group("myv", 254, 202, 200, 80, "Your VPC, private subnet", "white", aws=True, icon="vpc", size=10)
    node(d, "rds", 330, 226, "rds", "Private RDS", size=30, w=90)
    d.edge("lf", "www", "works"); d.edge("lf", "ddb", "works"); d.edge("lf", "rds", "NOT working", dashed=True)
    d.text("dft", 34, 206, 214, 84, "Launched OUTSIDE your VPC,\nso it can't reach RDS,\nElastiCache, internal ELB...\nIt does have internet.", size=10, align="left", valign="top")
    d.group("in", 490, 46, 450, 250, "Lambda in your VPC", "aws-compute", aws=True, icon="vpc", size=12)
    d.group("ps", 506, 80, 418, 120, "Private subnet", "white", aws=True, icon="private-subnet", size=10)
    d.box("sg1", 520, 112, 180, 74, "Lambda security group", "aws-security", size=9, valign="top", auto_icon=False)
    node(d, "lv", 584, 136, "lambda-fn", "", size=34)
    node(d, "eni", 730, 120, "eni", "ENI (Hyperplane)", size=34, w=110)
    d.box("sg2", 830, 112, 86, 74, "RDS SG", "aws-security", size=9, valign="top", auto_icon=False)
    node(d, "rd", 856, 136, "rds", "", size=34)
    d.edge("lv", "eni"); d.edge("eni", "rd")
    d.text("int", 504, 206, 430, 86, "• You define the VPC ID, subnets and security groups\n• Lambda creates an ENI in your subnets (when you configure\n  it; shared, reclaimed after 14 idle days) · role needs\n  AWSLambdaVPCAccessExecutionRole · internet → NAT gateway\n  (a public subnet gives NO public IP)", size=10, align="left", valign="top")
    d.group("px", 20, 312, 920, 240, "Lambda with RDS Proxy", "aws-security", aws=True, icon="rds-proxy", size=12)
    d.group("pv", 34, 344, 520, 196, "Your VPC, private subnets", "white", aws=True, icon="vpc", size=10)
    for i in range(3):
        node(d, f"f{i}", 60, 374 + i * 52, "lambda-fn", "", size=34)
    d.text("fs", 100, 420, 80, 40, "many\nfunctions", size=10)
    node(d, "prx", 250, 412, "rds-proxy", "RDS Proxy\n(connection pool)", size=48, w=140)
    node(d, "db", 450, 412, "rds", "RDS / Aurora\nDB instance", size=48, w=110)
    for i in range(3):
        d.edge(f"f{i}", "prx")
    d.edge("prx", "db", "few pooled\nconnections")
    d.text("pxt", 570, 344, 360, 196, "Problem: functions opening DB connections directly\nopen TOO MANY under high load.\n• Scalability: pools and shares DB connections\n• Availability: failover time cut by up to 66%\n  (course), connections preserved\n• Security: enforces IAM auth, stores credentials\n  in Secrets Manager\n• The function MUST be in your VPC: RDS Proxy is\n  never publicly accessible", size=10, align="left", valign="top")
    d.box("tip", 20, 566, 920, 92, "Exam\n• \"Lambda can't reach RDS / ElastiCache\" → put the function in the VPC (subnets + SG).\n"
          "• \"Lambda in VPC can't reach the internet / AWS API\" → NAT gateway or VPC endpoint.\n"
          "• \"Too many connections from Lambda\" / \"DB failover faster\" → RDS Proxy.", "exam", size=10, align="left")
    return d


def sls_rds_events():
    d = Diagram("sls-08-rds-invoke-lambda-events", 960, 520, "RDS and Lambda: invoke Lambda from the database vs RDS event notifications")
    d.group("inv", 20, 46, 450, 330, "Invoking Lambda from RDS & Aurora (DATA events)", "aws-compute", aws=True, icon="rds", size=12)
    node(d, "u", 50, 90, "user", "User registers", size=36, w=100)
    node(d, "db", 200, 86, "rds", "RDS DB instance\n(INSERT)", size=44, w=120)
    node(d, "fn", 360, 86, "lambda-fn", "Lambda\nfunction", size=44, w=100)
    node(d, "ses", 360, 186, "email-notification", "Amazon SES:\nsend email", size=36, w=110)
    d.edge("u", "db"); d.edge("db", "fn", "invoke"); d.edge("fn", "ses")
    d.text("it", 34, 246, 430, 124, "• Invoke Lambda from INSIDE the DB: process data events\n• Course: RDS for PostgreSQL and Aurora MySQL\n  (docs: Aurora PostgreSQL 11.9+ too)\n• DB needs OUTBOUND network to Lambda: public IP,\n  NAT gateway or VPC endpoint\n• Permissions: IAM role on the DB + Lambda resource policy", size=10, align="left", valign="top")
    d.group("ev", 490, 46, 450, 330, "RDS event notifications (about the INSTANCE)", "aws-appint", aws=True, icon="sns", size=12)
    node(d, "rd", 530, 86, "rds", "RDS DB instance", size=40, w=110)
    node(d, "sn", 680, 86, "sns", "SNS", size=40, w=70)
    node(d, "eb", 830, 86, "eventbridge", "EventBridge", size=40, w=100)
    d.edge("rd", "sn"); d.edge("rd", "eb", points=[(700, 74)])
    node(d, "q", 650, 180, "sqs-queue", "SQS", size=30, w=60)
    node(d, "l1", 720, 180, "lambda-fn", "Lambda", size=30, w=60)
    node(d, "l2", 850, 180, "lambda-fn", "Lambda ...", size=30, w=60)
    d.edge("sn", "q"); d.edge("sn", "l1"); d.edge("eb", "l2")
    d.text("et", 504, 246, 430, 124, "• Tells you about the DB instance itself (created, stopped,\n  started, ...): NO information about the data\n• Categories: DB instance, DB snapshot, parameter group,\n  security group, RDS Proxy, custom engine version (+ docs:\n  DB cluster, cluster snapshot, blue/green deployment)\n• Near real-time (up to 5 minutes) → SNS or EventBridge", size=10, align="left", valign="top")
    d.box("tip", 20, 392, 920, 112, "Exam\n• \"Run code when a ROW is inserted in RDS PostgreSQL / Aurora MySQL\" → invoke Lambda from the DB (native function / aws_lambda extension).\n"
          "• \"Be told when the DB fails over / a snapshot finishes / it is stopped\" → RDS event notifications (SNS or EventBridge).\n"
          "• Event notifications never contain your data. For row-level changes from DynamoDB use DynamoDB Streams; for RDS use CDC (e.g. DMS)\n"
          "  or the in-database Lambda call.", "exam", size=10, align="left")
    return d


def sls_dynamodb():
    d = Diagram("sls-09-dynamodb-basics-capacity", 960, 690, "Amazon DynamoDB: tables, items, primary key, capacity modes")
    d.group("ov", 20, 46, 450, 250, "Amazon DynamoDB", "aws-storage", aws=True, icon="dynamodb", size=12)
    d.text("ovt", 34, 78, 430, 214, "• Fully managed, highly available, replicated across multiple AZs\n• NoSQL (not relational) WITH transaction support\n• Scales to massive workloads, distributed database:\n  millions of requests/s, trillions of rows, 100s of TB\n• Fast and consistent: single-digit millisecond\n• IAM for security, authorization and administration\n• Low cost, auto-scaling; no maintenance or patching,\n  always available\n• Table classes: Standard (default) and Standard-IA\n  (when storage is the dominant cost)", size=10, align="left", valign="top")
    d.group("tb", 490, 46, 450, 250, "Basics: table → items (rows) → attributes", "aws-storage", aws=True, icon="dynamodb", size=12)
    hdr = [("User_ID", "aws-storage"), ("Game_ID", "aws-storage"), ("Score", "card"), ("Result", "card")]
    for j, (h, c) in enumerate(hdr):
        d.box(f"th{j}", 504 + j * 106, 108, 102, 30, h, c, size=10, bold=True, auto_icon=False)
        square(d, f"th{j}")
    d.text("pk", 504, 80, 208, 24, "Primary key: partition + sort key", size=9, italic=True)
    d.text("at", 716, 80, 208, 24, "Attributes (any, added over time)", size=9, italic=True)
    for i, r in enumerate([("7791a3d6-…", "4421", "92", "Win"), ("873e0634-…", "1894", "14", "Lose"), ("873e0634-…", "4521", "77", "Win")]):
        for j, t in enumerate(r):
            d.box(f"tc{i}{j}", 504 + j * 106, 140 + i * 30, 102, 28, t, "card", size=10, bold_first=False, auto_icon=False)
            square(d, f"tc{i}{j}")
    d.text("tbt", 504, 236, 430, 56, "• Primary key decided at creation · infinite items · item max 400 KB\n• Types: scalar (String, Number, Binary, Boolean, Null), document\n  (List, Map), set (String / Number / Binary Set) → evolve schemas fast", size=10, align="left", valign="top")
    d.group("pm", 20, 312, 450, 230, "Provisioned mode", "aws-gen", aws=True, icon="dynamodb", size=12)
    d.text("pmt", 34, 344, 430, 194, "• You specify reads / writes per second\n• Plan capacity beforehand\n• Pay for provisioned RCU & WCU (even if unused)\n• Optional auto scaling of RCU / WCU (target ~70%)\n• 1 RCU = 1 strongly consistent (or 2 eventually\n  consistent) reads/s of up to 4 KB\n• 1 WCU = 1 write/s of up to 1 KB\n• Course: the DEFAULT mode. Docs now: on-demand is", size=10, align="left", valign="top")
    d.text("pmt2", 34, 506, 430, 30, "  the default (console) and recommended mode", size=10, align="left", valign="top")
    d.group("od", 490, 312, 450, 230, "On-demand mode", "aws-storage", aws=True, icon="dynamodb", size=12)
    d.text("odt", 504, 344, 430, 194, "• Reads / writes scale up and down automatically\n• No capacity planning\n• Pay for what you use (per request): more expensive\n  per request if traffic is steady\n• Great for unpredictable workloads, steep sudden spikes\n• Docs: DEFAULT and RECOMMENDED for most workloads;\n  instantly handles up to 2x the previous peak; optional\n  maximum throughput cap per table\n• Switch provisioned → on-demand up to 4 times per 24 h", size=10, align="left", valign="top")
    d.box("tip", 20, 556, 920, 118, "Exam\n• \"Serverless NoSQL, key-value, single-digit ms, scales without servers\" → DynamoDB.  \"Joins / complex SQL\" → RDS / Aurora, not DynamoDB.\n"
          "• \"Unpredictable / spiky / new app, no planning\" → on-demand.  \"Steady, predictable traffic, lowest cost\" → provisioned + auto scaling.\n"
          "• \"Item bigger than 400 KB\" → store the object in S3, keep the S3 key in DynamoDB.\n"
          "• \"Schema changes often / sessions / gaming leaderboards / IoT\" → DynamoDB.  Storage-heavy, rarely read table → Standard-IA table class.", "exam", size=10, align="left")
    return d


def sls_dax():
    d = Diagram("sls-10-dax-vs-elasticache", 960, 520, "DynamoDB Accelerator (DAX) vs ElastiCache")
    d.group("dx", 20, 46, 450, 300, "DAX: in-memory cache in front of DynamoDB", "aws-storage", aws=True, icon="dynamodb", size=12)
    node(d, "app", 60, 90, "generic-app", "Application\n(DAX client)", size=40, w=110)
    d.group("cl", 190, 80, 260, 80, "DAX cluster (in your VPC)", "white", aws=True, size=10)
    for i in range(3):
        d.icon(f"n{i}", 210 + i * 76, 110, "dax", 34)
    node(d, "ddb", 290, 200, "dynamodb", "DynamoDB tables", size=40, w=120)
    d.edge("app", "cl"); d.edge("cl", "ddb")
    d.text("dxt", 34, 262, 430, 80, "• Fully managed, highly available, seamless cache for DynamoDB\n• Solves READ congestion · MICROSECOND latency for cached data\n• No app logic change: compatible with DynamoDB APIs\n• Item cache TTL 5 minutes by default", size=10, align="left", valign="top")
    d.group("ec", 490, 46, 450, 300, "DAX vs ElastiCache: use both", "aws-appint", aws=True, icon="elasticache", size=12)
    node(d, "app2", 530, 150, "generic-app", "Application", size=40, w=100)
    node(d, "dax2", 740, 90, "dax", "DAX: individual objects cache,\nquery & scan cache", size=40, w=210)
    node(d, "ec2", 740, 200, "elasticache", "ElastiCache: store aggregation\nresults (computed by the app)", size=40, w=210)
    d.edge("app2", "dax2"); d.edge("app2", "ec2")
    d.text("ect", 504, 262, 430, 80, "• DAX: DynamoDB-only, transparent (same API), caches items\n  and query/scan results\n• ElastiCache (Redis / Valkey / Memcached): any data, your code\n  decides what to cache (e.g. results of heavy computation)", size=10, align="left", valign="top")
    d.box("doc", 20, 360, 920, 144, "Docs (not in your notes)\n• DAX serves EVENTUALLY consistent reads from the cache; strongly consistent reads pass through to DynamoDB and are NOT cached.\n"
          "• Write-through: writes go to DynamoDB first, then DAX. • Up to 11 nodes per cluster (1 primary + 10 read replicas); production: at least 3 nodes across AZs.\n"
          "Exam\n• \"DynamoDB read-heavy, hot keys, ProvisionedThroughputExceeded on reads, need microseconds, no code change\" → DAX.\n"
          "• \"Cache computed / aggregated results, or data from many sources\" → ElastiCache.  • DAX does not help write-heavy tables.", "exam", size=10, align="left")
    return d


def sls_streams_global():
    d = Diagram("sls-11-dynamodb-streams-global-ttl", 960, 790, "DynamoDB Streams, Kinesis Data Streams, Global Tables and TTL")
    d.group("st", 20, 46, 920, 260, "Stream processing: ordered stream of item-level changes (create / update / delete)", "aws-storage", aws=True, icon="dynamodb", size=12)
    node(d, "app", 40, 120, "generic-app", "Application", size=40, w=90)
    node(d, "tb", 150, 120, "dynamodb", "DDB table", size=40, w=90)
    node(d, "ds", 300, 90, "dynamodb", "DynamoDB Streams\n(24 h)", size=36, w=130)
    node(d, "kd", 300, 190, "kinesis-data-streams", "Kinesis Data Streams\n(up to 1 year)", size=36, w=140)
    d.edge("app", "tb", "write"); d.edge("tb", "ds"); d.edge("tb", "kd")
    node(d, "lam", 490, 70, "lambda-fn", "Lambda", size=32, w=80)
    node(d, "kcl", 490, 140, "generic-app", "KCL adapter", size=32, w=80)
    node(d, "kdf", 490, 210, "firehose", "Data Firehose", size=32, w=90)
    d.edge("ds", "lam"); d.edge("ds", "kcl"); d.edge("kd", "kdf")
    for i, (ic, lab) in enumerate([("sns", "SNS: messaging,\nnotifications"), ("dynamodb", "derived table:\nfilter, transform"), ("redshift", "Redshift: analytics"), ("s3", "S3: archiving"), ("opensearch", "OpenSearch: indexing")]):
        row(d, f"o{i}", 620, 62 + i * 46, 160, ic, lab, h=42, isize=28, size=9)
    d.edge("lam", "o0"); d.edge("kcl", "o1"); d.edge("kdf", "o2"); d.edge("kdf", "o3"); d.edge("kdf", "o4")
    d.text("stt", 790, 62, 146, 236, "Use cases: react\nin real time\n(welcome email),\nreal-time usage\nanalytics, insert into\nderivative tables,\ncross-Region\nreplication, invoke\nLambda on changes", size=9, align="left", valign="top")
    d.box("c1", 20, 320, 450, 100, "DynamoDB Streams\n• 24 hours retention · ordered per item, each record once\n• Limited number of consumers (docs: ≤ 2 readers per shard)\n• Process with Lambda triggers or the DynamoDB Streams\n  Kinesis adapter (KCL)", "card", size=10, align="left", icon="dynamodb", icon_size=28)
    d.box("c2", 490, 320, 450, 100, "Kinesis Data Streams (newer)\n• Up to 1 year retention · high number of consumers\n• Process with Lambda, Managed Service for Apache Flink (ex\n  Kinesis Data Analytics), Data Firehose, Glue Streaming ETL\n• Docs: records may arrive out of order or twice", "card", size=10, align="left", icon="kinesis-data-streams", icon_size=28)
    d.group("gt", 20, 436, 450, 230, "Global Tables", "aws-storage", aws=True, icon="dynamodb", size=12)
    d.group("r1", 36, 470, 150, 90, "us-east-1", "white", aws=True, icon="region", size=10)
    node(d, "t1", 90, 494, "dynamodb", "Table", size=34, w=80)
    d.group("r2", 304, 470, 150, 90, "ap-southeast-2", "white", aws=True, icon="region", size=10)
    node(d, "t2", 358, 494, "dynamodb", "Table", size=34, w=80)
    d.edge("t1", "t2", "two-way\nreplication", both=True)
    d.text("gtt", 34, 566, 430, 96, "• Low latency in multiple Regions · ACTIVE-ACTIVE\n• Apps READ and WRITE in any Region\n• Course: must enable Streams first. Docs: Streams are on\n  automatically (MREC); last writer wins, ~1 s; or MRSC\n  (strong consistency, exactly 3 Regions)", size=10, align="left", valign="top")
    d.group("ttl", 490, 436, 450, 230, "Time To Live (TTL)", "aws-storage", aws=True, icon="dynamodb", size=12)
    for j, h in enumerate(["User_ID", "Session_ID", "ExpTime (TTL)"]):
        d.box(f"lh{j}", 504 + j * 142, 470, 138, 26, h, "aws-storage" if j == 2 else "card", size=10, bold=True, auto_icon=False)
        square(d, f"lh{j}")
    for i, r in enumerate([("7791a3d6-…", "74686572652", "1631188571 expired"), ("873e0634-…", "6e6f7468696", "1631274971 now")]):
        for j, t in enumerate(r):
            d.box(f"lc{i}{j}", 504 + j * 142, 498 + i * 26, 138, 24, t, "card", size=9, bold_first=False, auto_icon=False)
            square(d, f"lc{i}{j}")
    d.text("ttlt", 504, 556, 430, 106, "• Automatically deletes items after an expiry timestamp\n  (Number attribute, Unix epoch SECONDS)\n• Use: keep only current items, regulatory obligations, sessions\n• Docs: deleted within a FEW DAYS (still readable until then:\n  filter them out); no WCU used; shown in Streams as service deletes", size=10, align="left", valign="top")
    d.box("tip", 20, 680, 920, 94, "Exam\n• \"React to every insert/update in DynamoDB (send email, update another table)\" → DynamoDB Streams + Lambda.\n"
          "• \"Retention > 24 h, many consumers\" → Kinesis Data Streams.\n"
          "• \"Multi-Region, active-active, low-latency reads AND writes\" → Global Tables.  \"Expire sessions / old data automatically, free\" → TTL.", "exam", size=10, align="left")
    return d


def sls_backup_s3():
    d = Diagram("sls-12-dynamodb-backup-s3", 960, 590, "DynamoDB backups for disaster recovery and S3 integration")
    d.group("pi", 20, 46, 450, 210, "Continuous backups: point-in-time recovery (PITR)", "aws-storage", aws=True, icon="dynamodb", size=12)
    d.text("pit", 34, 78, 430, 174, "• Optional; covers the last 35 days\n• Restore to ANY time in the window (per-second granularity)\n• The recovery process creates a NEW table\n• Docs: recovery period now configurable 1-35 days\n  (default 35); cross-Region restore supported", size=10, align="left", valign="top")
    d.group("ob", 490, 46, 450, 210, "On-demand backups", "aws-storage", aws=True, icon="dynamodb", size=12)
    d.text("obt", 504, 78, 430, 174, "• Full backups kept for long-term retention, until you\n  explicitly delete them\n• Don't affect performance or latency\n• Can be configured and managed in AWS Backup\n  (enables cross-Region copy, course)\n• The recovery process creates a NEW table", size=10, align="left", valign="top")
    d.group("ex", 20, 272, 450, 200, "Export to S3 (PITR must be enabled)", "aws-storage", aws=True, icon="s3", size=12)
    node(d, "e1", 50, 304, "dynamodb", "DynamoDB", size=36, w=90)
    node(d, "e2", 200, 304, "s3-bucket", "S3", size=36, w=70)
    node(d, "e3", 340, 304, "athena", "Athena (query)", size=36, w=100)
    d.edge("e1", "e2", "export"); d.edge("e2", "e3", "query")
    d.text("ext", 34, 370, 430, 98, "• Any point in time in the last 35 days · full or incremental (docs)\n• Doesn't use read capacity (RCU) · analyse data on S3\n• Keep snapshots for auditing · ETL on S3 before importing back\n• Formats: DynamoDB JSON or Amazon Ion", size=10, align="left", valign="top")
    d.group("im", 490, 272, 450, 200, "Import from S3", "aws-storage", aws=True, icon="s3", size=12)
    node(d, "i1", 540, 304, "s3-bucket", "S3 (.csv, .json, .ion)", size=36, w=140)
    node(d, "i2", 820, 304, "dynamodb", "NEW table", size=36, w=100)
    d.edge("i1", "i2", "import")
    d.text("imt", 504, 370, 430, 98, "• CSV, DynamoDB JSON or Amazon Ion (docs: GZIP / ZSTD ok)\n• Doesn't consume write capacity · creates a NEW table\n• Import errors are logged in CloudWatch Logs\n  (docs: log group /aws-dynamodb/imports)", size=10, align="left", valign="top")
    d.box("tip", 20, 486, 920, 88, "Exam\n• \"Undo an accidental delete / bad write from 2 hours ago\" → PITR restore (new table).\n"
          "• \"Keep backups for years / copy to another Region or account\" → on-demand backups via AWS Backup.\n"
          "• \"Analyse DynamoDB data with SQL without hurting the table\" → export to S3 + Athena.  \"Load a big CSV into a new table without WCU\" → import from S3.", "exam", size=10, align="left")
    return d


def sls_api_gateway():
    d = Diagram("sls-13-api-gateway", 960, 760, "Amazon API Gateway: serverless REST / WebSocket front door")
    d.group("ex", 20, 46, 920, 120, "Example: building a serverless API", "aws-appint", aws=True, icon="api-gateway", size=12)
    node(d, "c", 80, 80, "client", "Client", size=40, w=90)
    node(d, "ag", 320, 80, "api-gateway", "API Gateway", size=40, w=110)
    node(d, "lf", 560, 80, "lambda-fn", "Lambda", size=40, w=90)
    node(d, "db", 800, 80, "dynamodb", "DynamoDB", size=40, w=90)
    d.edge("c", "ag", "REST API"); d.edge("ag", "lf", "proxy requests"); d.edge("lf", "db", "CRUD")
    d.box("ft", 20, 180, 450, 170, "Features\n• Lambda + API Gateway: no infrastructure to manage\n• WebSocket protocol support\n• API versioning (v1, v2...), environments (dev, test, prod)\n• Security: authentication and authorization\n• API keys, request throttling (docs: 10,000 rps, burst 5,000)\n• Swagger / OpenAPI import · transform + validate requests\n• Generate SDK and API specs · cache responses (300 s default)", "card", size=10, align="left", icon="api-gateway", icon_size=28)
    d.box("in", 490, 180, 450, 170, "Integrations (high level)\n• LAMBDA: invoke a function; easiest REST API backed by Lambda\n• HTTP: expose HTTP endpoints in the backend (on-premises API,\n  ALB...) to add rate limiting, caching, auth, API keys\n• AWS SERVICE: expose any AWS API (start a Step Functions\n  workflow, post to SQS) to add auth, public access, rate control\n• Example: client → API Gateway → Kinesis Data Streams\n  → Data Firehose → S3 (.json files)", "card", size=10, align="left")
    d.group("ep", 20, 366, 920, 170, "Endpoint types", "aws-appint", aws=True, icon="api-gateway", size=12)
    for i, (t, ic, b) in enumerate([("Edge-optimized (default, REST)", "cloudfront", "Global clients. Requests routed via\nCloudFront edge locations (better\nlatency). API still lives in ONE Region."),
                                    ("Regional", "region", "Clients in the same Region. You can\nadd your own CloudFront (more\ncontrol over caching). HTTP APIs:\nRegional only."),
                                    ("Private", "vpc-endpoints", "Only from your VPC through an\ninterface VPC endpoint (ENI).\nResource policy defines access.")]):
        d.box(f"e{i}", 34 + i * 302, 398, 290, 128, f"{t}\n{b}", "card", size=10, align="left", icon=ic, icon_size=28)
    d.group("sc", 20, 550, 920, 120, "Security", "aws-security", aws=True, icon="iam", size=12)
    d.text("sct", 34, 582, 900, 84, "• User authentication: IAM roles (internal apps) · Cognito user pools (external users, e.g. mobile) · custom (Lambda) authorizer (your own logic)\n"
           "• Custom domain name + HTTPS via ACM: edge-optimized → certificate in us-east-1; Regional → certificate in the API Gateway Region\n"
           "• Route 53: CNAME or A-alias record to the API's domain.  REST-only (docs): API keys + usage plans, caching, resource policies, WAF, private endpoints", size=10, align="left", valign="top")
    d.box("tip", 20, 684, 920, 60, "Exam\n• \"Serverless REST API\" → API Gateway + Lambda (+ DynamoDB).  \"Per-client throttling / API keys / caching / WAF\" → REST API, not HTTP API.\n"
          "• Edge-optimized custom domain → ACM cert in us-east-1.  \"API only reachable from inside the VPC\" → private endpoint + interface VPC endpoint.", "exam", size=10, align="left")
    return d


def sls_stepfn_cognito():
    d = Diagram("sls-14-step-functions-cognito", 960, 750, "AWS Step Functions and Amazon Cognito")
    d.group("sf", 20, 46, 920, 230, "AWS Step Functions: serverless visual workflows", "aws-appint", aws=True, icon="step-functions", size=12)
    steps = [("Start", "card"), ("Validate order\n(Lambda)", "aws-compute"), ("Choice:\nin stock?", "exam"), ("Charge card\n(Lambda)", "aws-compute"), ("Wait for human\napproval (token)", "aws-appint"), ("Ship\n(ECS / SQS)", "aws-compute")]
    for i, (s, c) in enumerate(steps):
        d.box(f"s{i}", 36 + i * 150, 84, 136, 52, s, c, size=10, bold_first=False, auto_icon=False)
        if i:
            d.edge(f"s{i-1}", f"s{i}")
    d.text("sft", 34, 146, 450, 126, "• Orchestrate Lambda functions in a visual workflow\n• Features: sequence, parallel, conditions, timeouts,\n  error handling (retry / catch)\n• Integrates with EC2, ECS, on-premises servers, API Gateway,\n  SQS... (docs: 200+ services via SDK integrations)\n• Human approval possible · use cases: order fulfilment,\n  data processing, web applications, any workflow", size=10, align="left", valign="top")
    d.text("sft2", 494, 146, 440, 126, "Docs (not in your notes)\n• STANDARD: up to 1 year, exactly-once, priced per state\n  transition (long-running, auditable)\n• EXPRESS: up to 5 minutes, at-least-once (async) / at-most-\n  once (sync), priced per execution + duration (high volume)\n• Patterns: request-response, run a job (.sync), wait for\n  callback with task token (human approval; Standard only)", size=10, align="left", valign="top")
    d.group("cg", 20, 292, 920, 340, "Amazon Cognito (in course section 16, NOT in your notes)", "aws-security", aws=True, icon="cognito", size=12)
    d.box("up", 36, 324, 436, 120, "Cognito USER POOLS (CUP): sign-in for app users\n• Serverless database of users for web & mobile apps\n• Username (or email) / password, password reset,\n  email & phone verification, MFA\n• Federated identities: Facebook, Google, SAML...\n• Issues JWTs; integrates with API Gateway and ALB", "card", size=10, align="left", icon="users", icon_size=28)
    d.box("ip", 488, 324, 436, 120, "Cognito IDENTITY POOLS (federated identities)\n• Give users TEMPORARY AWS credentials (STS)\n• Sources: user pools, 3rd-party logins, SAML... (+ guests)\n• Access AWS directly (S3, DynamoDB) or via API Gateway\n• IAM policies defined in Cognito, customizable per user_id\n  (e.g. DynamoDB row-level security); default auth/guest roles", "card", size=10, align="left", icon="iam-role", icon_size=28)
    node(d, "app", 60, 470, "mobile-client", "Web & mobile app", size=40, w=120)
    node(d, "cup", 260, 470, "cognito", "User pool:\nlogin, get token (JWT)", size=40, w=150)
    node(d, "api", 460, 470, "api-gateway", "API Gateway / ALB\nevaluates token", size=40, w=150)
    node(d, "idp", 660, 470, "iam-role", "Identity pool:\nexchange token →\ntemp AWS credentials", size=40, w=160)
    node(d, "tgt", 860, 470, "s3-bucket", "Private S3 /\nDynamoDB", size=40, w=110)
    d.edge("app", "cup"); d.edge("cup", "api", "pass token"); d.edge("app", "idp", "token", points=[(80, 560), (620, 560), (620, 490)]); d.edge("idp", "tgt", "direct access")
    d.text("cgt", 34, 580, 900, 48, "Cognito vs IAM: \"hundreds of users\", \"mobile users\", \"authenticate with SAML\" → Cognito. IAM users are for your staff and apps, not your customers.", size=10, align="left", valign="top")
    d.box("tip", 20, 646, 920, 88, "Exam\n• \"Orchestrate several Lambdas with retries, branches, waits, human approval\" → Step Functions.\n"
          "• \"Long-running (days) workflow\" → Standard.  \"High-volume, short\" → Express.\n"
          "• \"Users sign in to a mobile app\" → Cognito user pool.  \"App users upload straight to their own S3 prefix\" → Cognito identity pool (temporary credentials).", "exam", size=10, align="left")
    return d


SERVERLESS = [sls_overview, sls_examples, sls_limits_pricing, sls_concurrency, sls_snapstart, sls_edge, sls_vpc_rds, sls_rds_events,
              sls_dynamodb, sls_dax, sls_streams_global, sls_backup_s3, sls_api_gateway, sls_stepfn_cognito]


# ---------------------------------------------------------------------------------------------
# Databases in AWS (15-databases.md), course section "Databases in AWS"; facts checked 2 Dec 2026
# ---------------------------------------------------------------------------------------------
def db_types():
    d = Diagram("db-01-database-types", 960, 690, "Databases in AWS: pick the database by data model and access pattern")
    d.group("q", 20, 46, 920, 132, "Choosing the right database: the questions to ask (course)", "aws-gen", aws=True, icon="database", size=12)
    d.text("q1", 34, 76, 450, 100, "• Read-heavy, write-heavy or balanced? Throughput needs?\n  Will it change, scale or fluctuate during the day?\n• How much data, for how long? Will it grow?\n  Average object size? How is it accessed?\n• Data durability? Source of truth for the data?\n• Latency requirements? Concurrent users?", size=10, align="left", valign="top")
    d.text("q2", 490, 76, 440, 100, "• Data model? How will you query it? Joins?\n  Structured? Semi-structured?\n• Strong schema or more flexibility? Reporting? Search?\n  RDBMS or NoSQL?\n• License costs? Switch to a cloud-native DB such as Aurora?", size=10, align="left", valign="top")
    cats = [
        ("RDBMS (= SQL / OLTP)", "aws-storage", [("rds", "RDS"), ("aurora", "Aurora")], "great for JOINS, transactions"),
        ("NoSQL (no joins, no SQL)", "aws-storage", [("dynamodb", "DynamoDB\n(~JSON)"), ("elasticache", "ElastiCache\n(key/value)"), ("documentdb", "DocumentDB\n(MongoDB)"), ("keyspaces", "Keyspaces\n(Cassandra)")], "Neptune (graph) is NoSQL too"),
        ("Object store", "aws-gen", [("s3", "S3\n(big objects)"), ("glacier-service", "Glacier\n(backups, archive)")], "not a database, but a key/value store"),
        ("Data warehouse (= SQL analytics / BI)", "aws-analytics", [("redshift", "Redshift\n(OLAP)"), ("athena", "Athena"), ("emr", "EMR")], "analytics, NOT OLTP"),
        ("Search", "aws-analytics", [("opensearch", "OpenSearch\n(JSON)")], "free text, unstructured search"),
        ("Graph", "aws-storage", [("neptune", "Neptune")], "relationships between data"),
        ("Ledger", "aws-security", [("qldb", "QLDB")], "END OF SUPPORT 31 Jul 2025"),
        ("Time series", "aws-storage", [("timestream", "Timestream")], "LiveAnalytics closed to new\ncustomers 20 Jun 2025"),
    ]
    pos = [(20, 192, 300), (330, 192, 610), (20, 354, 300), (330, 354, 380), (720, 354, 220), (20, 516, 220), (250, 516, 220), (480, 516, 460)]
    for i, ((title, pal, items, note), (x, y, w)) in enumerate(zip(cats, pos)):
        d.group(f"c{i}", x, y, w, 150, title, pal, aws=True, size=11)
        step = min(130, (w - 20) / max(1, len(items)))
        for j, (ic, lab) in enumerate(items):
            node(d, f"c{i}n{j}", x + 10 + j * step + step / 2 - 20, y + 34, ic, lab, size=40, w=step, lsize=9)
        d.text(f"c{i}t", x + 8, y + 114, w - 16, 32, note, size=9, italic=True)
    return d


def db_replication():
    d = Diagram("db-02-replicas-and-az-copies", 960, 760, "How many copies and replicas? Replication and high availability per database")
    d.group("rds", 20, 46, 450, 220, "Amazon RDS: instance + EBS", "aws-storage", aws=True, icon="rds", size=12)
    node(d, "rp", 50, 86, "rds", "Primary\n(AZ A)", size=40, w=90, lsize=9)
    node(d, "rs", 50, 170, "rds-multiaz", "Multi-AZ standby\n(AZ B, SYNC,\nnot readable)", size=40, w=110, lsize=9)
    for i in range(3):
        node(d, f"rr{i}", 220 + i * 70, 86, "rds", f"Read\nreplica {i + 1 if i < 2 else 15}", size=34, w=70, lsize=9)
    d.edge("rp", "rr0", "ASYNC")
    d.text("rdt", 176, 150, 290, 112, "• Up to 15 read replicas per source (MySQL,\n  MariaDB, PostgreSQL, Oracle, SQL Server EE;\n  Oracle: AWS advises max 5)\n• Same AZ, cross-AZ or cross-Region\n• Multi-AZ DB cluster: 1 writer + 2 READABLE\n  standbys in 3 AZs", size=9, align="left", valign="top")
    d.group("aur", 490, 46, 450, 220, "Aurora / DocumentDB / Neptune: shared cluster volume", "aws-storage", aws=True, icon="aurora", size=12)
    node(d, "aw", 520, 86, "aurora-instance", "Writer", size=36, w=70, lsize=9)
    for i in range(3):
        node(d, f"ar{i}", 620 + i * 66, 86, "aurora-instance", "Replica" if i < 2 else "…15", size=36, w=66, lsize=9)
    for a in range(3):
        d.box(f"az{a}", 510 + a * 140, 160, 132, 44, f"AZ {'ABC'[a]}: 2 copies", "card", size=9, auto_icon=False)
        square(d, f"az{a}")
    d.text("aut", 504, 210, 430, 52, "ONE storage volume = 6 copies across 3 AZs (writes need 4/6,\nreads 3/6), self-healing · up to 15 replicas share it (no copy per\nreplica) · Aurora 256 TiB, DocumentDB 128/256 TiB, Neptune 128 TiB", size=9, align="left", valign="top")
    d.group("ddb", 20, 282, 300, 200, "DynamoDB", "aws-storage", aws=True, icon="dynamodb", size=12)
    node(d, "dt", 50, 318, "dynamodb", "Table", size=36, w=70, lsize=9)
    d.text("ddt", 130, 314, 186, 80, "Multi-AZ by default\n(replicated across 3 AZs\nin the Region, automatic)", size=9, align="left", valign="top")
    d.text("ddt2", 34, 396, 280, 82, "• No replicas to manage, serverless\n• Global Tables: active-ACTIVE in\n  many Regions\n• DAX cache: 1 primary + up to 10 replicas", size=9, align="left", valign="top")
    d.group("ks", 330, 282, 300, 200, "Keyspaces (Cassandra)", "aws-storage", aws=True, icon="keyspaces", size=12)
    for i in range(3):
        node(d, f"k{i}", 360 + i * 86, 318, "keyspaces", f"Copy {i + 1}\nAZ {'ABC'[i]}", size=34, w=80, lsize=9)
    d.text("kst", 344, 396, 280, 82, "• Data replicated 3 TIMES across\n  multiple AZs (automatic)\n• Serverless, no replicas to manage\n• Multi-Region replication available", size=9, align="left", valign="top")
    d.group("ec", 640, 282, 300, 200, "ElastiCache (Valkey / Redis OSS)", "aws-storage", aws=True, icon="elasticache", size=12)
    node(d, "ep", 670, 318, "elasticache", "Primary", size=34, w=70, lsize=9)
    node(d, "er", 770, 318, "elasticache", "Up to 5\nreplicas", size=34, w=80, lsize=9)
    d.edge("ep", "er")
    d.text("ect", 654, 396, 280, 82, "• Per shard: 1 primary + 0-5 replicas\n• Cluster mode enabled: up to 500 shards\n• Multi-AZ auto failover\n• Memcached: NO replication, no HA", size=9, align="left", valign="top")
    d.group("oth", 20, 498, 920, 120, "The others", "aws-analytics", aws=True, size=12)
    row(d, "o1", 34, 530, 300, "opensearch", "OpenSearch: Multi-AZ with Standby = 3 AZs,\n1 zone standby, 99.99% · 3 dedicated masters", h=40, size=9)
    row(d, "o2", 340, 530, 290, "redshift", "Redshift: Multi-AZ (RA3/RG) = 2 AZs, one\nendpoint · snapshots copy to another Region", h=40, size=9)
    row(d, "o3", 640, 530, 290, "s3", "S3: Standard stores in ≥ 3 AZs (One Zone-IA: 1)\n11 nines durability · CRR / SRR", h=40, size=9)
    row(d, "o4", 34, 574, 300, "timestream", "Timestream: memory store (recent) +\nmagnetic store (history), serverless", h=40, size=9)
    row(d, "o5", 340, 574, 290, "athena", "Athena: serverless, data lives in S3\n(S3 gives the durability)", h=40, size=9)
    row(d, "o6", 640, 574, 290, "emr", "EMR: Hadoop/Spark cluster on EC2\n(master, core, task nodes)", h=40, size=9)
    d.box("tip", 20, 632, 920, 112, "Exam numbers\n• 15 read replicas: RDS, Aurora, DocumentDB, Neptune.   • 6 copies / 3 AZs: Aurora, DocumentDB, Neptune (same storage design).\n"
          "• 3 copies / multi-AZ: Keyspaces; DynamoDB replicates across 3 AZs.   • 5 replicas per shard: ElastiCache Valkey / Redis OSS.\n"
          "• Aurora Global Database: up to 10 secondary Regions, up to 16 read replicas in each, lag < 1 s, RTO < 1 min.\n"
          "• Read replica = ASYNC, readable, scales reads.  Multi-AZ standby = SYNC, for failover (single-AZ-instance standby not readable).", "exam", size=10, align="left")
    return d


def db_decision():
    d = Diagram("db-03-which-database", 960, 740, "Which database? Follow the exam keywords")
    d.box("start", 360, 46, 240, 44, "What does the question say?", "gray", size=12, bold=True, auto_icon=False)
    picks = [
        ("joins, SQL, transactions, OLTP,\n\"lift and shift MySQL/Oracle\"", "rds", "RDS, or Aurora for\nHA / speed / less ops"),
        ("NoSQL key-value, serverless,\nms latency, any scale, sessions", "dynamodb", "DynamoDB\n(+ DAX for µs reads)"),
        ("in-memory cache, sub-ms,\nleaderboard, session store", "elasticache", "ElastiCache (Valkey,\nRedis OSS, Memcached)"),
        ("MongoDB, JSON documents", "documentdb", "DocumentDB"),
        ("Apache Cassandra, CQL", "keyspaces", "Keyspaces"),
        ("graph, social network, friends\nof friends, fraud rings", "neptune", "Neptune"),
        ("time series, IoT metrics,\ntelemetry over time", "timestream", "Timestream (new\ncustomers: InfluxDB)"),
        ("immutable ledger, crypto-\ngraphically verifiable history", "qldb", "QLDB (shut down 2025)\n→ Aurora PostgreSQL"),
        ("data warehouse, OLAP, BI,\ncomplex analytic SQL on PBs", "redshift", "Redshift"),
        ("serverless SQL on files in S3,\nad-hoc, logs (VPC/ELB/CloudTrail)", "athena", "Athena"),
        ("Hadoop, Spark, big data\nprocessing on a cluster", "emr", "EMR"),
        ("full-text search, partial match,\nsearch any field, log analytics", "opensearch", "OpenSearch"),
        ("big files / objects, static\ncontent, data lake, archive", "s3", "S3 / Glacier"),
    ]
    for i, (kw, ic, svc) in enumerate(picks):
        col, r = i % 2, i // 2
        x, y = 20 + col * 470, 106 + r * 76
        d.box(f"k{i}", x, y, 230, 64, kw, "card", size=9, bold_first=False, auto_icon=False)
        square(d, f"k{i}")
        node(d, f"s{i}", x + 256, y + 14, ic, None, size=36)
        d.text(f"t{i}", x + 300, y, 160, 64, svc, size=9, bold=True, align="left")
        d.edge(f"k{i}", f"s{i}")
    d.box("tip", 20, 640, 920, 86, "Traps\n• Redshift is OLAP (analytics), never the answer for OLTP transactions.   • DynamoDB has no joins; item max 400 KB (big objects → S3 + pointer).\n"
          "• Search on any field in DynamoDB data → DynamoDB Streams → Lambda → OpenSearch.   • \"Unpredictable, intermittent relational\" → Aurora Serverless v2.\n"
          "• \"No new customers\": QLDB (shut down 31 Jul 2025), Timestream for LiveAnalytics (closed 20 Jun 2025), S3 Select. Old exam questions may still use them.", "exam", size=10, align="left")
    return d


def db_neptune_streams():
    d = Diagram("db-04-neptune-graph-streams", 960, 560, "Amazon Neptune: graph database and Neptune Streams")
    d.group("g", 20, 46, 450, 330, "A graph dataset: a social network", "aws-storage", aws=True, icon="neptune", size=12)
    node(d, "u1", 60, 90, "user", "User A", size=36, w=70)
    node(d, "u2", 360, 90, "user", "User B", size=36, w=70)
    node(d, "p", 210, 170, "generic-app", "Post", size=36, w=70)
    node(d, "c", 210, 262, "sqs-message", "Comment", size=36, w=80)
    node(d, "u3", 60, 262, "user", "User C", size=36, w=70)
    d.edge("u1", "u2", "friends", both=True); d.edge("u1", "p", "posts"); d.edge("u2", "p", "likes / shares")
    d.edge("c", "p", "on"); d.edge("u3", "c", "likes")
    d.text("gt", 270, 300, 196, 70, "Users have friends, posts\nhave comments, comments\nhave likes from users…", size=9, align="left", valign="top")
    d.group("f", 490, 46, 450, 330, "Neptune facts", "aws-storage", aws=True, icon="neptune", size=12)
    d.text("ft", 504, 78, 430, 294, "• Fully managed GRAPH database\n• Highly connected datasets, optimized for complex,\n  hard queries; billions of relations, milliseconds latency\n• Highly available across 3 AZs, up to 15 read replicas\n  (docs: 6 copies across 3 AZs, quorum writes)\n• Storage up to 128 TiB\n• Query languages: Gremlin, openCypher, SPARQL\n• Neptune Serverless: 1 to 128 NCUs (1 NCU = 2 GiB RAM)\n• Point-in-time recovery, continuous backup to S3\n• Use cases: knowledge graphs (Wikipedia), fraud detection,\n  recommendation engines, social networking", size=10, align="left", valign="top")
    d.group("s", 20, 392, 920, 152, "Neptune Streams: ordered change log of the graph", "aws-appint", aws=True, size=12)
    node(d, "nc", 50, 430, "neptune", "Neptune cluster\n(writes)", size=36, w=110, lsize=9)
    node(d, "ns", 210, 430, "neptune", "Neptune Streams\n(HTTP REST API)", size=36, w=120, lsize=9)
    node(d, "rd", 380, 430, "lambda", "Streams reader app\n(HTTP GET)", size=36, w=120, lsize=9)
    for i, (ic, lab) in enumerate([("s3", "S3"), ("opensearch", "OpenSearch"), ("elasticache", "ElastiCache")]):
        node(d, f"t{i}", 540 + i * 70, 430, ic, lab, size=32, w=70, lsize=9)
    d.edge("nc", "ns"); d.edge("ns", "rd"); d.edge("rd", "t0")
    d.text("st", 760, 420, 176, 120, "• Real-time, ORDERED\n• Available right after write\n• No duplicates, strict order\n• Notify on changes, sync to\n  another store, replicate\n  across Regions", size=9, align="left", valign="top")
    return d


def db_timestream():
    d = Diagram("db-05-timestream-architecture", 960, 470, "Amazon Timestream: serverless time series database (architecture from the course)")
    d.group("in", 20, 46, 280, 280, "Write (ingest)", "aws-appint", aws=True, size=12)
    for i, (ic, lab) in enumerate([("iot-core", "AWS IoT"), ("lambda", "Lambda"), ("kinesis-data-streams", "Kinesis Data Streams"), ("prometheus", "Prometheus"), ("msk", "Amazon MSK"), ("flink", "Managed Flink")]):
        node(d, f"i{i}", 50 + (i % 2) * 130, 80 + (i // 2) * 80, ic, lab, size=34, w=120, lsize=9)
    d.group("ts", 340, 46, 280, 280, "Amazon Timestream", "aws-storage", aws=True, icon="timestream", size=12)
    node(d, "t", 455, 84, "timestream", "Time series DB", size=48, w=120)
    d.box("mem", 356, 160, 248, 46, "Memory store: recent data\nfast point-in-time queries", "card", size=9, auto_icon=False)
    d.box("mag", 356, 214, 248, 46, "Magnetic store: historical data\ncost-optimized, analytic queries", "card", size=9, auto_icon=False)
    square(d, "mem", "mag")
    d.text("tt", 356, 266, 248, 56, "retention policies move data\nmemory → magnetic automatically", size=9, italic=True)
    d.group("out", 660, 46, 280, 280, "Read (query, analyze)", "aws-analytics", aws=True, size=12)
    for i, (ic, lab) in enumerate([("quicksight", "QuickSight"), ("sagemaker", "SageMaker"), ("grafana", "Grafana"), ("database", "Any JDBC client")]):
        node(d, f"o{i}", 690 + (i % 2) * 130, 80 + (i // 2) * 100, ic, lab, size=34, w=120, lsize=9)
    d.edge("in", "ts"); d.edge("ts", "out")
    d.box("tip", 20, 340, 920, 116, "Facts and status\n• Fully managed, fast, scalable, serverless; auto scales; trillions of events per day; 1000s of times faster and 1/10th the cost of relational DBs (course).\n"
          "• Scheduled queries, multi-measure records, SQL compatibility, built-in time series functions, encryption in transit and at rest.\n"
          "• Docs: Timestream for LiveAnalytics (the engine above) is CLOSED to new customers since 20 Jun 2025; AWS recommends Timestream for InfluxDB\n"
          "  (managed InfluxDB, Multi-AZ, backups 1-365 days).  Exam: \"time series / IoT telemetry\" → Timestream.", "exam", size=10, align="left")
    return d


def db_backups():
    d = Diagram("db-06-backup-and-scaling", 960, 560, "Backups, point-in-time recovery and scaling, side by side")
    hdr = ["Database", "Automated backup / PITR", "Manual / on-demand", "Scaling / serverless"]
    widths = [170, 270, 220, 260]
    rows = [
        ("rds", "RDS", "0-35 days, PITR (restore = new DB)", "manual snapshot, kept until deleted", "storage auto scaling; resize instance"),
        ("aurora", "Aurora", "1-35 days, PITR, Backtrack (MySQL)", "snapshots; cloning (fast copy)", "15 replicas + auto scaling; Serverless v2"),
        ("dynamodb", "DynamoDB", "PITR 1-35 days (configurable)", "on-demand backups, kept until deleted", "on-demand (default) or provisioned"),
        ("elasticache", "ElastiCache", "Valkey / Redis OSS: automatic\nbackups (Memcached: serverless only)", "manual snapshot (.rdb)", "shards + replicas; Serverless"),
        ("documentdb", "DocumentDB", "up to 35 days, PITR", "manual cluster snapshots", "15 replicas; elastic clusters"),
        ("neptune", "Neptune", "PITR, continuous backup to S3", "manual cluster snapshots", "15 replicas; Serverless (NCU)"),
        ("keyspaces", "Keyspaces", "PITR fixed 35 days", "AWS Backup", "on-demand or provisioned + auto"),
        ("redshift", "Redshift", "auto every 8 h / 5 GB, 1-35 days", "manual, kept until deleted;\ncross-Region copy", "add nodes; Redshift Serverless"),
        ("opensearch", "OpenSearch", "automated snapshots", "manual snapshots to S3", "add nodes; OpenSearch Serverless"),
        ("s3", "S3", "versioning (not a backup per se)", "replication, AWS Backup", "infinite, serverless"),
    ]
    x0, y0 = 20, 50
    xs = [x0]
    for w in widths[:-1]:
        xs.append(xs[-1] + w)
    for j, h in enumerate(hdr):
        d.box(f"h{j}", xs[j], y0, widths[j], 30, h, "aws-storage", size=10, bold=True, auto_icon=False)
        square(d, f"h{j}")
    for i, (ic, name, a, m, s) in enumerate(rows):
        y = y0 + 30 + i * 36
        d.box(f"r{i}0", xs[0], y, widths[0], 36, name, "card", size=10, bold=True, icon=ic, icon_size=24)
        for j, t in enumerate([a, m, s], start=1):
            d.box(f"r{i}{j}", xs[j], y, widths[j], 36, t, "card", size=9, bold_first=False, auto_icon=False)
        square(d, *[f"r{i}{j}" for j in range(4)])
    d.box("tip", 20, 450, 920, 96, "Exam\n• \"Keep backups longer than 35 days\" → manual snapshots or AWS Backup (automated backups stop at 35 days).\n"
          "• Every PITR / snapshot RESTORE creates a NEW database (new endpoint): RDS, Aurora, DynamoDB (new table), DocumentDB, Keyspaces.\n"
          "• \"Copy of prod for testing, fast\" → Aurora cloning.  \"Undo a bad change in place, MySQL\" → Aurora Backtrack.", "exam", size=10, align="left")
    return d


DATABASES = [db_types, db_replication, db_decision, db_neptune_streams, db_timestream, db_backups]


# ---------------------------------------------------------------------------------------------
# Data & Analytics (16-data-analytics.md), course section "Data & Analytics"; facts checked 2 Dec 2026
# ---------------------------------------------------------------------------------------------
def an_landscape():
    d = Diagram("an-01-analytics-landscape", 960, 640, "Data & Analytics on AWS: ingest → store → catalog / transform → query → visualize")
    cols = [
        ("1) Ingest (streams)", "aws-appint", [("iot-core", "IoT Core"), ("kinesis-data-streams", "Kinesis Data\nStreams"), ("msk", "Amazon MSK\n(Kafka)"), ("firehose", "Data Firehose")]),
        ("2) Store (data lake)", "aws-storage", [("s3", "Amazon S3\n(data lake)"), ("lake-formation", "Lake Formation\n(govern, secure)")]),
        ("3) Catalog / transform", "aws-analytics", [("glue", "Glue ETL\n(serverless)"), ("glue-catalog", "Glue Data\nCatalog"), ("emr", "EMR (Hadoop,\nSpark cluster)"), ("flink", "Managed Flink\n(streams)")]),
        ("4) Query / search", "aws-analytics", [("athena", "Athena (SQL\non S3)"), ("redshift", "Redshift\n(warehouse)"), ("opensearch", "OpenSearch\n(search)")]),
        ("5) Visualize", "aws-gen", [("quicksight", "QuickSight\n(BI dashboards)"), ("opensearch-dashboards", "OpenSearch\nDashboards")]),
    ]
    w = 176
    for i, (title, pal, items) in enumerate(cols):
        x = 20 + i * (w + 10)
        d.group(f"g{i}", x, 46, w, 420, title, pal, aws=True, size=11)
        for j, (ic, lab) in enumerate(items):
            node(d, f"n{i}{j}", x + w / 2 - 22, 82 + j * 94, ic, lab, size=44, w=w - 10, lsize=9)
    for i in range(4):
        d.edge(f"g{i}", f"g{i + 1}")
    d.box("tip", 20, 480, 920, 146, "Which service when (exam keywords)\n"
          "• \"Serverless SQL on files in S3, ad-hoc, VPC Flow / ELB / CloudTrail logs\" → Athena.   • \"Data warehouse, OLAP, complex joins, BI on PBs\" → Redshift.\n"
          "• \"Query S3 from my existing Redshift cluster without loading\" → Redshift Spectrum.   • \"Search any field, partial match, log analytics\" → OpenSearch.\n"
          "• \"Hadoop / Spark / HBase / Presto cluster, big data processing\" → EMR.   • \"Serverless ETL, convert CSV to Parquet, data catalog\" → Glue.\n"
          "• \"Set up a data lake in days, row / column-level permissions\" → Lake Formation.   • \"BI dashboards, per-user / per-session pricing\" → QuickSight.\n"
          "• \"Real-time stream processing with Apache Flink (Java, Scala, SQL)\" → Managed Service for Apache Flink.   • \"Managed Apache Kafka\" → MSK.\n"
          "• \"Load a stream into S3 / Redshift / OpenSearch, near real time, no code\" → Data Firehose.", "exam", size=10, align="left")
    return d


def an_athena():
    d = Diagram("an-02-athena", 960, 700, "Amazon Athena: serverless SQL on S3, performance tips, federated query")
    d.group("f", 20, 46, 450, 250, "Athena: how it works", "aws-analytics", aws=True, icon="athena", size=12)
    node(d, "bk", 50, 90, "s3-bucket", "S3 bucket\n(CSV, JSON, ORC,\nAvro, Parquet)", size=44, w=120, lsize=9)
    node(d, "at", 210, 90, "athena", "Athena\n(standard SQL,\nbuilt on Presto/Trino)", size=44, w=130, lsize=9)
    node(d, "qs", 370, 90, "quicksight", "QuickSight\n(reports,\ndashboards)", size=44, w=110, lsize=9)
    d.edge("at", "bk", "query, no loading"); d.edge("at", "qs")
    d.text("ft", 34, 186, 430, 106, "• Serverless: no servers, no loading, pay per query\n• Price: $5 per TB of data scanned (course + pricing page example)\n• Use cases: BI, analytics, reporting; query VPC Flow Logs,\n  ELB logs, CloudTrail trails, S3 access logs\n• Exam: \"analyze data in S3 with serverless SQL\" → Athena", size=10, align="left", valign="top")
    d.group("p", 490, 46, 450, 250, "Performance = scan less data = pay less", "aws-analytics", aws=True, size=12)
    tips = [("Columnar formats", "Parquet or ORC (recommended); huge gain.\nConvert with Glue (CSV → Parquet)."),
            ("Compress", "bzip2, gzip, lz4, snappy, zlib, zstd…\nsmaller retrievals"),
            ("Partition", "s3://bucket/table/year=1991/month=1/day=1/\nvirtual columns → WHERE skips folders"),
            ("Bigger files", "> 128 MB each (course): less per-file\noverhead; avoid many small files")]
    for i, (h, t) in enumerate(tips):
        d.box(f"p{i}", 504, 78 + i * 52, 422, 46, f"{h}\n{t}", "card", size=9, align="left", auto_icon=False)
        square(d, f"p{i}")
    d.group("fq", 20, 312, 920, 250, "Athena Federated Query: SQL across many data sources, results back to S3", "aws-appint", aws=True, size=12)
    node(d, "a2", 60, 400, "athena", "Athena", size=48, w=90)
    node(d, "lc", 250, 400, "athena-connectors", "Data source connectors\n(run on AWS Lambda)", size=48, w=170)
    srcs = [("elasticache", "ElastiCache"), ("documentdb", "DocumentDB"), ("dynamodb", "DynamoDB"), ("redshift", "Redshift"),
            ("cloudwatch", "CloudWatch Logs"), ("rds", "RDS / Aurora"), ("emr", "HBase in EMR"), ("corp-dc", "On-premises DB")]
    for i, (ic, lab) in enumerate(srcs):
        node(d, f"s{i}", 470 + (i % 4) * 115, 352 + (i // 4) * 92, ic, lab, size=36, w=110, lsize=9)
    d.edge("a2", "lc"); d.edge("lc", "s1"); d.edge("lc", "s5")
    node(d, "r3", 80, 484, "s3-bucket", "Results stored\nin S3", size=36, w=110, lsize=9)
    d.edge("a2", "r3")
    d.text("fqt", 250, 486, 210, 70, "relational, non-relational,\nobject and custom sources,\nin AWS or on-premises", size=9, align="left", valign="top")
    d.box("tip", 20, 576, 920, 110, "Exam\n• Cheapest / fastest Athena: Parquet or ORC + compression + partitions + fewer, larger files.\n"
          "• \"Join S3 data with DynamoDB / RDS / on-prem data in one SQL query, serverless\" → Athena Federated Query (Lambda connectors).\n"
          "• Athena vs Redshift: Athena = serverless, ad-hoc, pay per TB scanned, data stays in S3. Redshift = loaded data, faster joins and aggregations,\n"
          "  repeated complex BI queries.  Glue Data Catalog stores the table definitions Athena uses.", "exam", size=10, align="left")
    return d


def an_redshift():
    d = Diagram("an-03-redshift", 960, 820, "Amazon Redshift: cluster, snapshots and DR, loading data, Redshift Spectrum")
    d.group("c", 20, 46, 450, 300, "Redshift cluster (OLAP, columnar, MPP)", "aws-analytics", aws=True, icon="redshift", size=12)
    node(d, "cl", 50, 86, "client", "SQL client / BI\n(JDBC / ODBC)", size=40, w=110, lsize=9)
    node(d, "ln", 215, 86, "redshift-ra3", None, size=40)
    d.text("lnt", 262, 84, 200, 44, "Leader node: plan the query,\naggregate the results", size=9, align="left")
    for i in range(3):
        node(d, f"cn{i}", 120 + i * 100, 200, "redshift", f"Compute node {i + 1}", size=36, w=96, lsize=9)
    d.edge("cl", "ln", "SELECT …"); d.edge("ln", "cn0"); d.edge("ln", "cn1"); d.edge("ln", "cn2")
    d.text("ct", 34, 262, 430, 80, "Compute nodes run the query, send results to the leader.\nYou pay only for compute nodes (docs). Based on PostgreSQL, NOT OLTP.\nProvisioned: choose node type, reserve nodes for savings.\nServerless: no cluster, pay RPU-hours per second (60 s minimum).", size=9, align="left", valign="top")
    d.group("s", 490, 46, 450, 300, "Snapshots and DR", "aws-analytics", aws=True, size=12)
    d.group("r1", 506, 76, 200, 150, "Region A (us-east-1)", "aws-gen", aws=True, icon="region", size=10)
    node(d, "o", 530, 110, "redshift", "Cluster\n(original)", size=36, w=80, lsize=9)
    node(d, "sn", 630, 110, "ebs-snapshot", "Snapshot\n(in S3)", size=36, w=80, lsize=9)
    d.group("r2", 724, 76, 200, 150, "Region B (eu-west-1)", "aws-gen", aws=True, icon="region", size=10)
    node(d, "cs", 748, 110, "ebs-snapshot", "Copied\nsnapshot", size=36, w=80, lsize=9)
    node(d, "nc", 848, 110, "redshift", "New cluster\n(restore)", size=36, w=80, lsize=9)
    d.edge("o", "sn", "take"); d.edge("sn", "cs", "auto copy"); d.edge("cs", "nc", "restore")
    d.text("st", 504, 232, 430, 110, "• Point-in-time, INCREMENTAL, stored internally in S3; restore = NEW cluster\n• Automated: every ~8 h or 5 GB per node of changes, or a schedule;\n  retention 1-35 days (default 1 day)\n• Manual: kept until you delete it (even after the cluster is deleted)\n• Multi-AZ (RA3 / RG): 2 AZs, 1 endpoint, RPO 0, SLA 99.99%\n• Serverless: recovery points every 30 min, kept 24 h", size=9, align="left", valign="top")
    d.group("l", 20, 362, 920, 190, "Loading data into Redshift: large inserts are MUCH better (batches, COPY)", "aws-appint", aws=True, size=12)
    node(d, "fh", 50, 400, "firehose", "Data Firehose", size=40, w=100, lsize=9)
    node(d, "b", 190, 400, "s3-bucket", "S3 bucket", size=40, w=90, lsize=9)
    node(d, "rs1", 320, 400, "redshift", "Redshift", size=40, w=90, lsize=9)
    d.edge("fh", "b"); d.edge("b", "rs1", "COPY")
    node(d, "s3b", 480, 400, "s3-bucket", "S3 bucket", size=40, w=90, lsize=9)
    node(d, "rs2", 620, 400, "redshift", "Redshift", size=40, w=90, lsize=9)
    d.edge("s3b", "rs2", "COPY + IAM role")
    node(d, "ec", 760, 400, "ec2-instance", "EC2 app\n(JDBC driver)", size=40, w=100, lsize=9)
    node(d, "rs3", 870, 400, "redshift", "Redshift", size=40, w=80, lsize=9)
    d.edge("ec", "rs3", "batches")
    d.text("lt", 34, 482, 900, 66, "1) Firehose → S3 → COPY (Firehose does it for you).  2) COPY from S3 with an IAM role: copy customer from 's3://mybucket/mydata' iam_role 'arn:…:role/MyRedshiftRole';\n"
           "   without Enhanced VPC Routing the COPY goes over the internet; WITH Enhanced VPC Routing it stays in your VPC.  3) App on EC2 with the JDBC driver: write in batches.", size=9, align="left", valign="top")
    d.group("sp", 20, 568, 920, 236, "Redshift Spectrum: query data already in S3 without loading it", "aws-analytics", aws=True, size=12)
    node(d, "q", 50, 610, "client", "SELECT COUNT(*)\nFROM S3.EXT_TABLE", size=40, w=130, lsize=9)
    node(d, "ld", 230, 610, "redshift-ra3", "Your Redshift cluster\n(leader + compute)", size=40, w=140, lsize=9)
    for i in range(4):
        node(d, f"sn{i}", 420 + i * 70, 610, "redshift", f"Spectrum\nnode {i + 1 if i < 3 else 'N'}", size=34, w=70, lsize=9)
    node(d, "s3s", 740, 610, "s3", "Amazon S3\n(same Region)", size=40, w=110, lsize=9)
    d.edge("q", "ld"); d.edge("ld", "sn0"); d.edge("sn3", "s3s")
    d.text("spt", 34, 694, 900, 106, "• MUST have a Redshift cluster (or Serverless workgroup) available to start the query; the query is pushed to thousands of Spectrum nodes\n"
           "  (docs: dedicated Redshift servers, independent of your cluster). S3 bucket must be in the same Region as the cluster.\n"
           "• Tables are defined in an external catalog (Glue Data Catalog) and can be joined with local Redshift tables.\n"
           "• Exam: \"already use Redshift, query/join S3 data without loading\" → Spectrum.  \"No Redshift, serverless SQL on S3\" → Athena.", size=9, align="left", valign="top")
    return d


def an_opensearch():
    d = Diagram("an-04-opensearch-patterns", 960, 660, "Amazon OpenSearch Service: search any field, and the three ingestion patterns")
    d.group("f", 20, 46, 920, 160, "OpenSearch: facts", "aws-analytics", aws=True, icon="opensearch", size=12)
    d.text("f1", 34, 76, 450, 126, "• Successor to Amazon Elasticsearch Service (renamed 2021)\n• DynamoDB: query only by primary key or indexes\n• OpenSearch: search ANY field, even partial matches\n• Common as a COMPLEMENT to another database\n• Two modes: managed cluster or Serverless", size=10, align="left", valign="top")
    d.text("f2", 490, 76, 440, 126, "• SQL: course says \"via a plugin\"; docs: SQL plugin on\n  OpenSearch / Elasticsearch 6.5+ domains\n• Ingestion: Data Firehose, AWS IoT, CloudWatch Logs\n• Security: Cognito, IAM, KMS encryption, TLS\n• OpenSearch Dashboards for visualization", size=10, align="left", valign="top")
    d.group("p1", 20, 220, 920, 120, "Pattern 1: DynamoDB (search items, then get them from DynamoDB)", "aws-storage", aws=True, size=12)
    for i, (ic, lab) in enumerate([("dynamodb", "DynamoDB table\n(CRUD)"), ("dynamodb", "DynamoDB Stream"), ("lambda", "Lambda"), ("opensearch", "OpenSearch")]):
        node(d, f"a{i}", 60 + i * 170, 252, ic, lab, size=36, w=120, lsize=9)
        if i:
            d.edge(f"a{i - 1}", f"a{i}")
    d.text("p1t", 720, 248, 210, 86, "App: API to SEARCH items\n(OpenSearch) and API to\nRETRIEVE items (DynamoDB)", size=9, align="left", valign="top")
    d.group("p2", 20, 354, 920, 150, "Pattern 2: CloudWatch Logs", "aws-gen", aws=True, size=12)
    node(d, "c0", 60, 400, "cloudwatch", "CloudWatch Logs", size=36, w=120, lsize=9)
    node(d, "c1", 230, 400, "logs", "Subscription filter", size=36, w=120, lsize=9)
    node(d, "c2", 420, 372, "lambda", "Lambda (managed by AWS)\nREAL TIME", size=34, w=170, lsize=9)
    node(d, "c3", 420, 446, "firehose", "Data Firehose\nNEAR REAL TIME", size=34, w=170, lsize=9)
    node(d, "c4", 640, 400, "opensearch", "OpenSearch", size=36, w=110, lsize=9)
    d.edge("c0", "c1"); d.edge("c1", "c2"); d.edge("c1", "c3"); d.edge("c2", "c4"); d.edge("c3", "c4")
    d.group("p3", 20, 518, 920, 128, "Pattern 3: Kinesis Data Streams and Data Firehose", "aws-appint", aws=True, size=12)
    node(d, "k0", 60, 552, "kinesis-data-streams", "Kinesis Data Streams", size=34, w=130, lsize=9)
    node(d, "k1", 230, 552, "firehose", "Data Firehose\n(near real time)", size=34, w=120, lsize=9)
    node(d, "k1l", 360, 552, "lambda", "Lambda\n(transform)", size=30, w=80, lsize=9)
    node(d, "k2", 480, 552, "opensearch", "OpenSearch", size=34, w=100, lsize=9)
    d.edge("k0", "k1"); d.edge("k1", "k2")
    node(d, "m0", 600, 552, "kinesis-data-streams", "Kinesis Data Streams", size=34, w=130, lsize=9)
    node(d, "m1", 720, 552, "lambda", "Lambda\n(real time)", size=34, w=90, lsize=9)
    node(d, "m2", 840, 552, "opensearch", "OpenSearch", size=34, w=100, lsize=9)
    d.edge("m0", "m1"); d.edge("m1", "m2")
    return d


def an_emr():
    d = Diagram("an-05-emr", 960, 560, "Amazon EMR: managed Hadoop / Spark clusters on EC2")
    d.group("f", 20, 46, 400, 300, "EMR = Elastic MapReduce", "aws-analytics", aws=True, icon="emr", size=12)
    d.text("ft", 34, 78, 380, 264, "• Creates Hadoop clusters (big data) to analyze and\n  process vast amounts of data\n• Clusters of HUNDREDS of EC2 instances\n• Bundled: Apache Spark, HBase, Presto (Trino),\n  Flink, Hive…\n• EMR does the provisioning and configuration\n• Auto scaling, integrated with Spot instances\n• Use cases: data processing, machine learning,\n  web indexing, big data\n• Long-running cluster or TRANSIENT (temporary):\n  auto-terminates after all steps complete\n• Also EMR Serverless and EMR on EKS", size=10, align="left", valign="top")
    d.group("cl", 440, 46, 500, 300, "EMR cluster: node types", "aws-compute", aws=True, size=12)
    node(d, "m", 640, 80, "ec2-instance", None, size=44)
    d.text("mt", 692, 76, 240, 54, "Primary node (course: Master)\nmanage cluster, coordinate,\nmanage health · long running", size=9, align="left")
    node(d, "c", 520, 212, "ec2-instances", "Core nodes\nrun tasks + STORE data\n(HDFS) · long running", size=44, w=170, lsize=9)
    node(d, "t", 770, 212, "ec2-spot", "Task nodes (optional)\nrun tasks only, no HDFS\n· usually SPOT", size=44, w=170, lsize=9)
    d.edge("m", "c"); d.edge("m", "t")
    d.group("pu", 20, 362, 920, 184, "Purchasing options", "aws-gen", aws=True, size=12)
    opts = [("ec2-instance", "On-Demand", "reliable, predictable,\nwon't be terminated\n→ primary, core"),
            ("ec2-instances", "Reserved (min 1 year)", "cost savings; EMR uses\nthem AUTOMATICALLY\nif available"),
            ("ec2-spot", "Spot Instances", "cheaper, can be terminated,\nless reliable\n→ task nodes")]
    for i, (ic, h, t) in enumerate(opts):
        x = 40 + i * 300
        node(d, f"o{i}", x, 396, ic, None, size=40)
        d.text(f"o{i}t", x + 50, 390, 230, 70, f"{h}\n{t}", size=10, align="left", valign="top")
    d.text("put", 34, 474, 900, 68, "Docs guidance: put the primary node on Spot only if sudden termination is acceptable; core on Spot only if partial HDFS data loss is OK;\n"
           "task nodes on Spot is the standard way to add cheap capacity. Instance fleets mix On-Demand + Spot and up to 5 instance types per fleet;\n"
           "uniform instance groups use one type and one purchase option per group.", size=9, align="left", valign="top")
    return d


def an_quicksight():
    d = Diagram("an-06-quicksight", 960, 600, "Amazon QuickSight (now AWS Quick Sight): serverless BI dashboards")
    d.group("ds", 20, 46, 450, 330, "Data sources", "aws-gen", aws=True, size=12)
    srcs = [("rds", "RDS"), ("aurora", "Aurora"), ("redshift", "Redshift"), ("athena", "Athena"), ("s3", "S3"), ("opensearch", "OpenSearch"),
            ("timestream", "Timestream"), ("corp-dc", "On-prem DBs\n(JDBC)"), ("generic-app", "SaaS\n(Salesforce…)"), ("s3-object", "Imports: Excel,\nCSV, JSON,\nELF & CLF logs")]
    for i, (ic, lab) in enumerate(srcs):
        node(d, f"s{i}", 46 + (i % 4) * 105, 82 + (i // 4) * 96, ic, lab, size=36, w=100, lsize=9)
    d.group("q", 490, 46, 450, 330, "QuickSight", "aws-analytics", aws=True, icon="quicksight", size=12)
    node(d, "qs", 540, 84, "quicksight", "Serverless,\nML-powered BI", size=44, w=120, lsize=9)
    d.text("qt", 680, 78, 250, 80, "fast, auto scaling, embeddable;\nper-session pricing (course);\ndocs: per-user monthly fee or\ncapacity (session) pricing", size=9, align="left", valign="top")
    d.box("sp", 506, 166, 418, 44, "SPICE in-memory engine\nused when data is IMPORTED into QuickSight", "card", size=9, align="left", auto_icon=False)
    d.box("cls", 506, 216, 418, 44, "Enterprise edition: Column-Level Security (CLS)\n(and row-level security)", "card", size=9, align="left", auto_icon=False)
    d.box("u", 506, 266, 418, 50, "Users (Standard edition) and Groups (Enterprise edition)\nexist only INSIDE QuickSight, NOT IAM!", "card", size=9, align="left", auto_icon=False)
    square(d, "sp", "cls", "u")
    d.text("uc", 506, 322, 418, 50, "Use cases: business analytics, building visualizations,\nad-hoc analysis, business insights from data", size=9, align="left", valign="top")
    d.edge("ds", "q")
    d.group("da", 20, 392, 920, 194, "Analysis → publish → Dashboard → share", "aws-appint", aws=True, size=12)
    node(d, "an", 60, 436, "quicksight", "Analysis\n(you build it)", size=40, w=110, lsize=9)
    node(d, "db", 300, 436, "quicksight", "Dashboard = read-only\nSNAPSHOT of an analysis", size=40, w=170, lsize=9)
    node(d, "us", 560, 436, "users", "Users or Groups", size=40, w=120, lsize=9)
    d.edge("an", "db", "1) publish"); d.edge("db", "us", "2) share")
    d.text("dat", 690, 424, 240, 100, "• Share the analysis OR the\n  dashboard with users / groups\n• To share a dashboard you must\n  first PUBLISH it\n• Viewers can also see the\n  underlying data", size=9, align="left", valign="top")
    d.text("dat2", 34, 524, 640, 56, "A dashboard keeps the analysis configuration: filtering, parameters, controls, sort.\n"
           "Name change: QuickSight → Amazon Quick Sight (Oct 2025, part of Quick Suite) → AWS Quick Sight (Nov 2026). Exam: \"QuickSight\".", size=9, align="left", valign="top")
    return d


def an_glue():
    d = Diagram("an-07-glue", 960, 760, "AWS Glue: serverless ETL, Parquet conversion, Data Catalog")
    d.group("e", 20, 46, 450, 180, "Glue ETL: extract, transform, load (fully serverless)", "aws-analytics", aws=True, icon="glue", size=12)
    node(d, "x1", 50, 86, "s3-bucket", "S3 bucket", size=36, w=90, lsize=9)
    node(d, "x2", 50, 160, "rds", "Amazon RDS", size=36, w=90, lsize=9)
    node(d, "g", 210, 120, "glue", "Glue ETL\n(transform)", size=44, w=110, lsize=9)
    node(d, "w", 380, 120, "redshift", "Redshift\n(warehouse)", size=40, w=100, lsize=9)
    d.edge("x1", "g", "extract"); d.edge("x2", "g"); d.edge("g", "w", "load")
    d.group("pq", 490, 46, 450, 180, "Convert data into Parquet (event driven)", "aws-analytics", aws=True, size=12)
    for i, (nid, ic, lab) in enumerate([("i", "s3-bucket", "Input bucket\n(CSV)"), ("lt", "lambda", "Lambda or\nEventBridge"),
                                         ("gj", "glue", "Glue ETL job"), ("o", "s3-bucket", "Output bucket\n(Parquet)"), ("a", "athena", "Athena")]):
        node(d, nid, 512 + i * 86, 90, ic, lab, size=36, w=84, lsize=9)
    d.edge("i", "lt"); d.edge("lt", "gj"); d.edge("gj", "o"); d.edge("o", "a")
    d.text("pqt", 504, 166, 430, 56, "1) S3 PUT of a CSV file → event notification to Lambda (EventBridge works\n   as an alternative)  2) Lambda triggers the Glue ETL job  3) job writes\n   Parquet to the output bucket  4) Athena analyzes it (less data scanned)", size=9, align="left", valign="top")
    d.group("dc", 20, 242, 920, 230, "Glue Data Catalog: catalog of datasets (central metadata store)", "aws-analytics", aws=True, size=12)
    for i, (ic, lab) in enumerate([("s3", "Amazon S3"), ("rds", "Amazon RDS"), ("dynamodb", "DynamoDB"), ("database", "JDBC")]):
        node(d, f"src{i}", 50, 276 + i * 48, ic, None, size=32)
        d.text(f"src{i}t", 88, 278 + i * 48, 100, 28, lab, size=9, align="left")
    node(d, "cr", 230, 320, "glue-crawler", "Glue Data Crawler\n(data discovery)", size=44, w=130, lsize=9)
    node(d, "cat", 430, 320, "glue-catalog", "Glue Data Catalog\ndatabases, tables\n(METADATA)", size=44, w=140, lsize=9)
    node(d, "jobs", 300, 420, "glue", None, size=30)
    d.text("jobst", 336, 420, 200, 30, "Glue jobs (ETL) read the catalog too", size=9, align="left")
    for i, (ic, lab) in enumerate([("athena", "Athena"), ("redshift", "Redshift Spectrum"), ("emr", "Amazon EMR")]):
        node(d, f"use{i}", 690, 280 + i * 62, ic, None, size=36)
        d.text(f"use{i}t", 732, 284 + i * 62, 180, 28, lab, size=9, align="left")
        d.edge("cat", f"use{i}")
    d.edge("src0", "cr"); d.edge("src3", "cr"); d.edge("cr", "cat", "writes metadata")
    d.group("k", 20, 488, 920, 160, "Glue: things to know at a high level", "aws-analytics", aws=True, size=12)
    items = [("glue", "Job Bookmarks: keep state, prevent RE-PROCESSING old data\n(JDBC + some S3 sources; Enable / Disable (default) / Pause)"),
             ("glue-databrew", "Glue DataBrew: clean and normalize data with pre-built\ntransformations (docs: 250+), visual, no code"),
             ("glue", "Glue Studio: GUI to create, run and monitor ETL jobs\n(visual canvas)"),
             ("kinesis-data-streams", "Glue Streaming ETL (Apache Spark Structured Streaming):\nKinesis Data Streams, Apache Kafka, Amazon MSK")]
    for i, (ic, t) in enumerate(items):
        row(d, f"k{i}", 34 + (i % 2) * 455, 520 + (i // 2) * 60, 445, ic, t, h=50, isize=32, size=9)
    d.box("tip", 20, 662, 920, 84, "Exam\n• \"Serverless ETL\", \"convert CSV/JSON to Parquet for Athena\", \"central metadata catalog\" → Glue.  • \"Avoid re-processing old data\" → Job Bookmarks.\n"
          "• Glue vs EMR: Glue = serverless Spark ETL, no cluster.  EMR = you choose the cluster (Hadoop, Spark, HBase, Presto, Flink), full control, Spot.\n"
          "• Glue Data Catalog is used by Athena, Redshift Spectrum and EMR; Lake Formation is built on top of it.", "exam", size=10, align="left")
    return d


def an_lake_formation():
    d = Diagram("an-08-lake-formation", 960, 640, "AWS Lake Formation: set up and secure a data lake (built on AWS Glue)")
    d.group("src", 20, 46, 170, 330, "Data sources", "aws-gen", aws=True, size=12)
    for i, (ic, lab) in enumerate([("s3", "Amazon S3"), ("aurora", "RDS / Aurora"), ("corp-dc", "On-premises DB\n(SQL & NoSQL)")]):
        node(d, f"s{i}", 83, 82 + i * 96, ic, lab, size=40, w=150, lsize=9)
    d.group("lf", 230, 46, 380, 330, "AWS Lake Formation", "aws-analytics", aws=True, icon="lake-formation", size=12)
    parts = [("glue-crawler", "Source crawlers"), ("glue", "ETL and data prep"), ("glue-catalog", "Data Catalog"),
             ("iam-permissions", "Security settings"), ("iam", "Access control (row,\ncolumn, cell level)")]
    for i, (ic, lab) in enumerate(parts):
        row(d, f"p{i}", 244, 80 + i * 50, 200, ic, lab, h=44, isize=30, size=10)
    node(d, "dl", 500, 140, "data-lake", "Data lake\n(stored in S3)", size=48, w=110, lsize=9)
    d.group("con", 650, 46, 290, 330, "Consumers (permissions enforced)", "aws-analytics", aws=True, size=12)
    for i, (ic, lab) in enumerate([("athena", "Athena"), ("redshift", "Redshift (Spectrum)"), ("emr", "EMR"), ("quicksight", "QuickSight")]):
        node(d, f"c{i}", 680 + (i % 2) * 130, 86 + (i // 2) * 120, ic, lab, size=40, w=120, lsize=9)
    node(d, "u", 760, 316, "users", None, size=32)
    d.text("ut", 798, 318, 120, 28, "Users", size=9, align="left")
    d.edge("src", "lf", "ingest"); d.edge("lf", "con")
    d.box("f", 20, 392, 920, 150, "What it does\n• Data lake = central place to have ALL your data for analytics purposes; Lake Formation = fully managed, sets up a data lake in DAYS.\n"
          "• Discover, cleanse, transform and ingest data; automates collecting, cleansing, moving, cataloging, and de-duplicates (ML Transforms, FindMatches).\n"
          "• Combine structured and unstructured data.   • Built on top of AWS Glue (uses the Glue Data Catalog).\n"
          "• Out-of-the-box blueprints (docs): database snapshot and incremental database (JDBC sources: RDS, on-prem), log files (CloudTrail, ELB, ALB logs).\n"
          "  Blueprints create workflows = Glue crawlers + jobs + triggers.\n"
          "• Fine-grained access control: column-level, row-level and CELL-level security (data filters), enforced in Athena, Redshift Spectrum, EMR…", "aws-analytics", size=10, align="left")
    d.box("tip", 20, 556, 920, 70, "Exam: centralized permissions\n• \"Many teams query the same S3 data lake through Athena / QuickSight, and each user may see only some columns or rows\" → Lake Formation\n"
          "  (one place for permissions, instead of S3 bucket policies + IAM per service).", "exam", size=10, align="left")
    return d


def an_flink_msk():
    d = Diagram("an-09-flink-msk", 960, 720, "Managed Service for Apache Flink and Amazon MSK (managed Kafka)")
    d.group("fl", 20, 46, 920, 190, "Amazon Managed Service for Apache Flink (renamed from Kinesis Data Analytics, 30 Aug 2023)", "aws-analytics", aws=True, icon="flink", size=12)
    node(d, "k", 50, 84, "kinesis-data-streams", "Kinesis Data Streams", size=40, w=130, lsize=9)
    node(d, "m", 50, 160, "msk", "Amazon MSK (Kafka)", size=40, w=130, lsize=9)
    node(d, "f", 250, 120, "flink", "Managed Flink app\n(Java, Scala, SQL)", size=48, w=140, lsize=9)
    d.edge("k", "f"); d.edge("m", "f")
    d.text("ft", 420, 76, 510, 156, "• Flink = framework for processing data streams\n• Run ANY Apache Flink application on a managed cluster on AWS\n• Provisioned compute, parallel computation, automatic scaling\n• Application backups: checkpoints and snapshots\n• Use any Apache Flink programming feature to transform data\n• IMPORTANT: Flink does NOT read from Amazon Data Firehose\n  (sources: Kinesis Data Streams, MSK; sinks incl. S3, OpenSearch…)", size=10, align="left", valign="top")
    d.group("ms", 20, 252, 920, 290, "Amazon MSK: fully managed Apache Kafka (alternative to Kinesis), in YOUR VPC", "aws-analytics", aws=True, icon="msk", size=12)
    for i, (ic, lab) in enumerate([("iot-core", "IoT"), ("rds", "RDS"), ("kinesis-data-streams", "Kinesis")]):
        node(d, f"p{i}", 50, 290 + i * 74, ic, lab, size=32, w=80, lsize=9)
    d.text("pt", 40, 506, 120, 30, "Producers\n(your code)", size=9, italic=True)
    d.group("cl", 200, 286, 300, 220, "MSK cluster (2 or 3 AZs)", "aws-gen", aws=True, size=11)
    for i in range(3):
        node(d, f"b{i}", 230 + i * 92, 330, "msk", f"Broker {i + 1}\nAZ {'ABC'[i]}", size=36, w=86, lsize=9)
    d.edge("b0", "b1", "replication"); d.edge("b1", "b2")
    d.text("clt", 212, 410, 280, 92, "MSK creates and manages broker nodes\nand ZooKeeper nodes (or KRaft\ncontrollers, Kafka 3.7+, no extra cost)\nAutomatic recovery from common\nKafka failures", size=9, align="left", valign="top")
    for i, (ic, lab) in enumerate([("emr", "EMR"), ("s3", "S3"), ("sagemaker", "SageMaker")]):
        node(d, f"c{i}", 570, 290 + i * 74, ic, lab, size=32, w=90, lsize=9)
    d.text("ct", 545, 506, 120, 30, "Consumers\n(your code)", size=9, italic=True)
    for i in range(3):
        d.edge(f"p{i}", "cl"); d.edge("cl", f"c{i}")
    d.text("mt", 680, 284, 252, 252, "• Create, update, delete clusters\n• Multi-AZ: 2 or 3 AZs (course: up to\n  3 for HA), min 1 broker per AZ\n• Data on EBS volumes for as long as\n  you want (retention -1 = infinite);\n  max 16 TiB per Standard broker;\n  tiered storage adds S3-backed storage\n• Express brokers: managed storage\n• MSK Serverless: no capacity to\n  manage, auto provisions and scales\n  compute and storage; max message\n  size 8 MiB", size=9, align="left", valign="top")
    d.group("co", 20, 558, 920, 148, "Amazon MSK consumers", "aws-compute", aws=True, size=12)
    node(d, "src", 60, 600, "msk", "Amazon MSK", size=44, w=110)
    cons = [("flink", "Managed Flink\n(was KDA for Flink)"), ("glue", "Glue Streaming ETL\n(Spark Streaming)"), ("lambda", "Lambda"), ("ec2", "Apps on EC2"), ("ecs", "Apps on ECS"), ("eks", "Apps on EKS")]
    for i, (ic, lab) in enumerate(cons):
        node(d, f"u{i}", 230 + i * 118, 596, ic, lab, size=36, w=116, lsize=9)
    d.edge("src", "u0")
    return d


def an_kinesis_vs_msk():
    d = Diagram("an-10-kinesis-vs-msk", 960, 470, "Kinesis Data Streams vs Amazon MSK")
    hdr = [("", None), ("Kinesis Data Streams", "kinesis-data-streams"), ("Amazon MSK", "msk")]
    widths = [200, 360, 360]
    xs = [20, 220, 580]
    for j, (h, ic) in enumerate(hdr):
        d.box(f"h{j}", xs[j], 50, widths[j], 40, h, "aws-analytics", size=11, bold=True, auto_icon=False, icon=ic, icon_size=28)
        square(d, f"h{j}")
    rows = [("Message size", "1 MB limit (course); docs: 1 MiB default,\nraise a stream to 10 MiB (since Oct 2025)", "1 MB default, configure higher (ex: 10 MB);\nMSK Serverless max 8 MiB"),
            ("Unit of scale", "Data Streams with SHARDS", "Kafka TOPICS with PARTITIONS"),
            ("Scaling", "Shard SPLITTING and MERGING", "Can only ADD partitions to a topic"),
            ("In-flight encryption", "TLS", "PLAINTEXT or TLS"),
            ("At-rest encryption", "KMS", "KMS"),
            ("Retention", "24 h default, up to 365 days", "as long as you want (EBS, tiered storage)"),
            ("API / where", "AWS API, serverless (provisioned or on-demand)", "open-source Kafka API, brokers in your VPC\n(or MSK Serverless)")]
    for i, r in enumerate(rows):
        y = 90 + i * 44
        for j, t in enumerate(r):
            d.box(f"r{i}{j}", xs[j], y, widths[j], 44, t, "card", size=9 if j else 10, bold=(j == 0), bold_first=False, auto_icon=False)
        square(d, *[f"r{i}{j}" for j in range(3)])
    d.box("tip", 20, 410, 920, 46, "Exam: \"existing Kafka workload, open-source Kafka API, messages larger than 1 MB\" → MSK.  \"AWS-native streaming, serverless, shards\" → Kinesis Data Streams.", "exam", size=10, align="left")
    return d


def an_pipeline():
    d = Diagram("an-11-big-data-ingestion-pipeline", 960, 640, "Big Data Ingestion Pipeline: fully serverless, real time → transform → SQL → reports → dashboards")
    d.box("req", 20, 46, 920, 64, "Requirements: fully SERVERLESS · collect data in REAL TIME · TRANSFORM the data · query the transformed data with SQL\n"
          "· reports created by the queries stored in S3 · load that data into a warehouse and create dashboards", "aws-gen", size=10, bold_first=False)
    d.group("rt", 20, 126, 400, 220, "Real-time ingestion", "aws-appint", aws=True, size=12)
    node(d, "iot", 40, 170, "iot-core", "IoT devices\n(IoT Core)", size=44, w=100, lsize=9)
    node(d, "kds", 160, 170, "kinesis-data-streams", "Kinesis Data\nStreams", size=44, w=100, lsize=9)
    node(d, "fh", 290, 170, "firehose", "Data Firehose\n(every 1 min, course)", size=44, w=120, lsize=9)
    node(d, "tl", 290, 266, "lambda", "Lambda\n(transform)", size=34, w=100, lsize=9)
    d.edge("iot", "kds"); d.edge("kds", "fh"); d.edge("fh", "tl", both=True)
    d.group("ib", 440, 126, 500, 220, "Ingestion bucket → trigger → query", "aws-storage", aws=True, size=12)
    node(d, "s1", 460, 170, "s3-bucket", "Ingestion\nbucket", size=44, w=90, lsize=9)
    node(d, "q", 580, 170, "sqs-queue", "SQS\n(optional)", size=44, w=90, lsize=9)
    node(d, "l", 700, 170, "lambda", "Lambda", size=44, w=90, lsize=9)
    node(d, "at", 830, 170, "athena", "Athena\n(SQL)", size=44, w=90, lsize=9)
    d.edge("fh", "s1"); d.edge("s1", "q", "event"); d.edge("q", "l"); d.edge("l", "at", "trigger"); d.edge("at", "s1", "pulls data", points=[(800, 300), (482, 300)])
    d.group("rp", 20, 362, 920, 150, "Reporting", "aws-analytics", aws=True, size=12)
    node(d, "s2", 830, 396, "s3-bucket", "Reporting bucket\n(analyzed data)", size=44, w=130, lsize=9)
    node(d, "qs", 600, 396, "quicksight", "QuickSight\n(dashboards)", size=44, w=110, lsize=9)
    node(d, "rs", 370, 396, "redshift", "Redshift (warehouse,\nServerless)", size=44, w=130, lsize=9)
    d.edge("at", "s2", "results"); d.edge("s2", "qs"); d.edge("s2", "rs", points=[(852, 490), (392, 490)])
    d.box("tip", 20, 526, 920, 100, "Why each piece\n• IoT Core harvests data from devices · Kinesis Data Streams = real-time collection · Firehose delivers to S3 in near real time (course: 1 min;\n"
          "  docs: buffer interval 0-900 s) · Lambda helps Firehose transform data · S3 can notify SQS · Lambda subscribes to SQS (S3 → Lambda directly also works)\n"
          "· Athena = serverless SQL, results stored in S3 · reporting bucket feeds QuickSight, Redshift, etc.", "exam", size=10, align="left")
    return d


def an_which():
    d = Diagram("an-12-which-analytics-service", 960, 606, "Athena vs Redshift vs Spectrum, Glue vs EMR, Kinesis vs MSK vs Firehose vs Flink")
    pairs = [
        ("SQL on S3", "aws-analytics", [("athena", "Athena", "serverless, ad-hoc, data stays in S3,\n$5/TB scanned, no cluster"),
                                         ("redshift", "Redshift", "load data, OLAP warehouse, fastest\ncomplex joins / aggregations, BI"),
                                         ("redshift-ra3", "Redshift Spectrum", "you HAVE Redshift; query S3 in\nplace, join with local tables")]),
        ("Transform / process", "aws-analytics", [("glue", "Glue", "serverless ETL (Spark), catalog,\nParquet conversion, bookmarks"),
                                                    ("emr", "EMR", "your Hadoop / Spark / HBase / Presto\ncluster, full control, Spot"),
                                                    ("lake-formation", "Lake Formation", "data lake in days + row / column\n/ cell permissions (on Glue)")]),
        ("Streaming", "aws-appint", [("kinesis-data-streams", "Kinesis Data Streams", "AWS-native real-time stream,\nshards, replay"),
                                      ("msk", "Amazon MSK", "managed Kafka, topics/partitions,\nbigger messages"),
                                      ("firehose", "Data Firehose", "load stream → S3 / Redshift /\nOpenSearch, near real time"),
                                      ("flink", "Managed Flink", "process / analyze streams\n(reads KDS, MSK; not Firehose)")]),
        ("Search / visualize", "aws-gen", [("opensearch", "OpenSearch", "search any field, partial\nmatch, logs"),
                                           ("quicksight", "QuickSight", "BI dashboards, SPICE,\nper-user / session pricing")]),
    ]
    y = 46
    for gi, (title, pal, items) in enumerate(pairs):
        h = 104
        d.group(f"g{gi}", 20, y, 920, h, title, pal, aws=True, size=12)
        step = 900 / len(items)
        for i, (ic, name, txt) in enumerate(items):
            x = 30 + i * step
            node(d, f"g{gi}i{i}", x, y + 40, ic, None, size=40)
            d.text(f"g{gi}t{i}", x + 46, y + 32, step - 52, 82, f"{name}\n{txt}", size=9, align="left", valign="top")
        y += h + 14
    d.box("tip", 20, y, 920, 74, "One-liners\nAthena = serverless SQL on S3.  Redshift = warehouse.  Spectrum = Redshift reading S3.  Glue = serverless ETL + catalog.  EMR = big data cluster.\n"
          "Lake Formation = governed data lake.  OpenSearch = search.  QuickSight = dashboards.\nKDS / MSK = streams in.  Firehose = stream → store.  Flink = stream processing.", "exam", size=10, align="left")
    return d


ANALYTICS = [an_landscape, an_athena, an_redshift, an_opensearch, an_emr, an_quicksight, an_glue, an_lake_formation,
             an_flink_msk, an_kinesis_vs_msk, an_pipeline, an_which]


# ---- 17 Machine Learning (17-machine-learning.md), checked against AWS docs 3 Dec 2026 ----

def ml_landscape():
    d = Diagram("ml-01-ml-landscape", 960, 600, "AWS Machine Learning services: pick by the INPUT you have and the OUTPUT you want")
    cols = [
        ("Images / video", "aws-ml", [("rekognition", "Rekognition\nobjects, faces, text,\nmoderation")]),
        ("Speech / audio", "aws-ml", [("transcribe", "Transcribe\nspeech → text"), ("polly", "Polly\ntext → speech")]),
        ("Text / language", "aws-ml", [("translate", "Translate\nlanguage A → B"), ("comprehend", "Comprehend\nNLP insights"),
                                        ("comprehend-medical", "Comprehend Medical\nclinical text, PHI")]),
        ("Documents / search", "aws-ml", [("textract", "Textract\nscans → text, forms,\ntables"), ("kendra", "Kendra *\nML document search")]),
        ("Conversations", "aws-ml", [("lex", "Lex\nchatbots (ASR + NLU)"), ("connect", "Connect\ncloud contact center")]),
        ("Recommend / build", "aws-ml", [("personalize", "Personalize *\nrecommendations"), ("sagemaker", "SageMaker AI\nbuild your own model")]),
    ]
    w = 146
    for i, (title, pal_, items) in enumerate(cols):
        x = 20 + i * (w + 8)
        d.group(f"g{i}", x, 46, w, 380, title, pal_, aws=True, size=11)
        for j, (ic, lab) in enumerate(items):
            node(d, f"n{i}{j}", x + w / 2 - 22, 82 + j * 120, ic, lab, size=44, w=w - 6, lsize=9)
    d.box("tip", 20, 440, 920, 146, "Exam keywords → service\n"
          "• \"detect faces / objects / celebrities / unsafe content in images or video\" → Rekognition   • \"call recordings to text, subtitles, remove PII\" → Transcribe\n"
          "• \"make the app talk, read text aloud, SSML, lexicon\" → Polly   • \"localize a website for international users\" → Translate\n"
          "• \"sentiment, key phrases, entities, language of text\" → Comprehend   • \"clinical notes, PHI\" → Comprehend Medical\n"
          "• \"extract text, forms, tables, handwriting from scanned documents / invoices / IDs\" → Textract   • \"chatbot, intent\" → Lex   • \"call center\" → Connect\n"
          "• \"build, train, deploy your OWN model\" → SageMaker AI   • \"natural-language search across documents\" → Kendra   • \"recommendations\" → Personalize\n"
          "* Kendra is NOT in the SAA-C03 in-scope list and Personalize is listed OUT of scope (exam guide, checked 3 Dec 2026); the course still teaches both.\n"
          "  Kendra: maintenance mode 30 Jun 2026, closed to new customers 30 Jul 2026 (replacement: Bedrock Knowledge Bases).", "exam", size=10, align="left")
    return d


def ml_rekognition():
    d = Diagram("ml-02-rekognition", 960, 530, "Amazon Rekognition: image + video analysis, moderation with a threshold and A2I review")
    d.group("u", 20, 46, 450, 330, "Rekognition: what it finds", "aws-ml", aws=True, icon="rekognition", size=12)
    node(d, "img", 50, 86, "rekognition-image", "Images\n(Rekognition Image)", size=44, w=130, lsize=9)
    node(d, "vid", 50, 196, "rekognition-video", "Stored video\n(Rekognition Video)", size=44, w=130, lsize=9)
    uses = ["Labeling (objects, scenes, concepts)", "Content moderation (unsafe content)", "Text detection",
            "Face detection and analysis\n(gender, age range, emotions…)", "Face search and verification\n(collections = \"familiar faces\")",
            "Celebrity recognition", "Pathing: DISCONTINUED 31 Oct 2025"]
    yy = 80
    for i, u in enumerate(uses):
        h = 40 if "\n" in u else 28
        d.box(f"u{i}", 200, yy, 256, h, u, "red" if "DISCONTINUED" in u else "card", size=9, align="left", auto_icon=False, bold_first=False)
        square(d, f"u{i}")
        yy += h + 4
    d.edge("img", "u0"); d.edge("vid", "u3")
    d.text("ut", 34, 300, 160, 70, "Also (docs): Custom Labels,\nPPE detection, Face Liveness,\nvideo segment detection", size=9, align="left", valign="top")
    d.group("m", 490, 46, 450, 330, "Content moderation flow", "aws-security", aws=True, size=12)
    node(d, "mi", 510, 90, "camera", "Image or video", size=40, w=90, lsize=9)
    node(d, "mr", 640, 90, "rekognition", "Rekognition\nDetectModerationLabels", size=40, w=140, lsize=9)
    node(d, "a2i", 800, 90, "augmented-ai", "Amazon A2I\n(optional manual\nreview)", size=40, w=120, lsize=9)
    d.edge("mi", "mr"); d.edge("mr", "a2i", "flagged", dashed=True)
    d.box("thr", 506, 196, 418, 70, "Minimum confidence threshold (MinConfidence)\nlabels below it are not returned / flagged.\nDocs: range 0-100, default 50 if you don't set it.", "yellow", size=9, align="left", auto_icon=False)
    d.text("mt", 506, 272, 420, 100, "• Inappropriate, unwanted or offensive content (images and videos)\n• Social media, broadcast media, advertising, e-commerce → safer experience\n"
           "• A2I: human review via HumanLoopConfig (docs: humans typically review 1-5%)\n• Custom moderation adapters: train on your own annotated images\n• Helps comply with regulations", size=9, align="left", valign="top")
    d.box("tip", 20, 390, 920, 126, "Exam + docs notes\n"
          "• \"Find objects, people, text, scenes in images and videos\" / \"facial analysis\" / \"people counting\" / \"celebrity\" → Rekognition.\n"
          "• \"Flag sensitive images for a human to check\" → Rekognition moderation + Amazon Augmented AI (A2I).  \"Tune how strict\" → minimum confidence threshold.\n"
          "• Face search: you index faces into a COLLECTION (\"an index of faces that you own and manage\"), then search an image against it.\n"
          "• Status changes (newer than the course): People Pathing discontinued 31 Oct 2025.\n"
          "  Streaming Video and Bulk Image Analysis closed to NEW customers from 30 Apr 2026 (existing users who used them in the last 12 months keep access).\n"
          "• Rekognition = pre-trained API, no ML skills needed.  Want your own model? → SageMaker AI (or Rekognition Custom Labels for your own labels).", "exam", size=10, align="left")
    return d


def ml_speech():
    d = Diagram("ml-03-transcribe-polly-translate", 960, 540, "Transcribe (speech → text), Polly (text → speech), Translate (text → other language)")
    d.group("t", 20, 46, 300, 350, "Amazon Transcribe", "aws-ml", aws=True, icon="transcribe", size=12)
    node(d, "ta", 50, 86, "alexa", "Audio / video\n(S3 batch or\nreal-time stream)", size=40, w=110, lsize=9)
    node(d, "tt", 200, 86, "transcribe", "Transcribe\n(ASR)", size=40, w=90, lsize=9)
    d.edge("ta", "tt")
    d.text("tx", 34, 170, 280, 280, "• Deep learning process: automatic speech\n  recognition (ASR), quick and accurate\n• PII REDACTION: remove names, card numbers…\n"
           "  (batch + streaming; streaming can also just\n  flag PII). Docs: NOT HIPAA de-identification\n• Automatic language identification for\n  multi-lingual audio\n"
           "• Also: custom vocabulary, speaker partitioning,\n  Call Analytics, Transcribe Medical (en-US)\nUse cases:\n• transcribe customer service calls\n"
           "• automate closed captioning and subtitling\n• metadata for media assets → searchable archive", size=9, align="left", valign="top")
    d.group("p", 330, 46, 300, 350, "Amazon Polly", "aws-ml", aws=True, icon="polly", size=12)
    node(d, "pt", 360, 86, "document", "Text or SSML", size=40, w=90, lsize=9)
    node(d, "pp", 510, 86, "polly", "Polly\nSynthesizeSpeech", size=40, w=110, lsize=9)
    d.edge("pt", "pp", "+ lexicon")
    d.text("px", 344, 170, 280, 280, "• Lifelike speech with deep learning → apps that talk\n• Engines (docs): standard, neural, long-form,\n  generative\n"
           "PRONUNCIATION LEXICONS (W3C PLS format)\n• stylized: 5ur@j → \"Suraj\"\n• acronym: AWS → \"Amazon Web Services\"\n• upload, then name them in SynthesizeSpeech\n"
           "SSML (Speech Synthesis Markup Language)\n• emphasize words, phonetic pronunciation\n• breathing sounds, whispering\n• Newscaster speaking style\n"
           "Docs: whisper / breaths / emphasis = standard\nvoices; Newscaster = some NEURAL voices", size=9, align="left", valign="top")
    d.group("tr", 640, 46, 300, 350, "Amazon Translate", "aws-ml", aws=True, icon="translate", size=12)
    node(d, "t1", 670, 86, "document", "Text in\nlanguage A", size=40, w=90, lsize=9)
    node(d, "t2", 830, 86, "translate", "Translate\n→ language B", size=40, w=100, lsize=9)
    d.edge("t1", "t2")
    d.text("trx", 654, 170, 280, 280, "• Natural and accurate language translation\n  (neural machine translation)\n• LOCALIZE content (websites, applications)\n  for international users\n"
           "• Translate LARGE volumes of text efficiently\n  (real time or batch jobs on S3 documents)\n• Docs: ~75 languages and variants\n• Custom terminology: keep brand names\n  and product terms translated your way", size=9, align="left", valign="top")
    d.box("tip", 20, 408, 920, 118, "Do not mix them up (exam)\n"
          "• Transcribe = AUDIO → TEXT (subtitles, call transcripts, PII redaction).   • Polly = TEXT → AUDIO (talking apps, SSML, lexicons).\n"
          "• Translate = TEXT → TEXT in another language.   • Lex = understands what the user WANTS (intent) and replies: a bot, not just transcription.\n"
          "• Pipeline idea: Transcribe (call audio → text) → Translate (→ English) → Comprehend (sentiment) → Polly (read the answer back).\n"
          "• \"Pronounce our product name correctly\" → Polly lexicon.  \"Whisper / pause / emphasize\" → SSML.\n• \"Remove credit card numbers from call transcripts\" → Transcribe PII redaction.", "exam", size=10, align="left")
    return d


def ml_lex_connect():
    d = Diagram("ml-04-lex-connect", 960, 430, "Amazon Lex + Amazon Connect: a phone call books an appointment with no human agent")
    d.group("f", 20, 46, 920, 150, "Example flow (course): schedule an appointment by phone", "aws-ml", aws=True, size=12)
    node(d, "ph", 50, 96, "user", "Customer\nphone call", size=48, w=110, lsize=9)
    node(d, "cn", 250, 96, "connect", "Amazon Connect\n(contact flow)", size=48, w=130, lsize=9)
    node(d, "lx", 450, 96, "lex", "Amazon Lex\nASR + NLU → intent", size=48, w=130, lsize=9)
    node(d, "lm", 650, 96, "lambda", "AWS Lambda\n(intent recognized)", size=48, w=130, lsize=9)
    node(d, "crm", 840, 96, "database", "CRM\n(schedule)", size=48, w=100, lsize=9)
    d.edge("ph", "cn", "call"); d.edge("cn", "lx", "call stream"); d.edge("lx", "lm", "invoke"); d.edge("lm", "crm", "schedule")
    d.group("l", 20, 210, 450, 130, "Amazon Lex", "aws-ml", aws=True, icon="lex", size=12)
    d.text("lt", 34, 240, 430, 124, "• Same conversational engine that powers Amazon Alexa (docs)\n• Automatic Speech Recognition (ASR): speech → text\n"
           "• Natural Language Understanding (NLU): recognize the INTENT\n  of text and callers\n• Builds chatbots and call center bots (voice + text)\n"
           "• Lex V1 end of support 15 Sep 2025 → use Lex V2", size=9, align="left", valign="top")
    d.group("c", 490, 210, 450, 130, "Amazon Connect", "aws-security", aws=True, icon="connect", size=12)
    d.text("ct", 504, 240, 430, 124, "• Receive calls, create contact flows (docs now: \"flows\")\n• Cloud-based VIRTUAL CONTACT CENTER\n"
           "• Integrates with other CRM systems or AWS\n• No upfront payments, pay for what you use;\n  course: \"80% cheaper\" than traditional contact centers (marketing claim)\n"
           "• Docs (newer): product now called Amazon Connect Customer", size=9, align="left", valign="top")
    d.box("tip", 20, 354, 920, 60, "Exam: \"cloud contact center / call center in days, pay as you go\" → Connect.  \"Chatbot / voice bot that understands intent\" → Lex.\n"
          "Lex calls Lambda (fulfillment) to do the real work: query a database, book in a CRM.  Lex + Connect together = IVR bot without agents.", "exam", size=10, align="left")
    return d


def ml_comprehend():
    d = Diagram("ml-05-comprehend", 960, 560, "Amazon Comprehend (NLP) and Comprehend Medical (clinical text, PHI)")
    d.group("c", 20, 46, 450, 380, "Amazon Comprehend: NLP, fully managed, serverless", "aws-ml", aws=True, icon="comprehend", size=12)
    node(d, "ci", 50, 90, "documents", "Text: emails, reviews,\nsupport tickets, articles", size=40, w=150, lsize=9)
    node(d, "cc", 290, 90, "comprehend", "Comprehend", size=40, w=100, lsize=9)
    d.edge("ci", "cc")
    feats = [("Language of the text", "DetectDominantLanguage"), ("Key phrases, places, people,\nbrands, events (entities)", "entities / key phrases"),
             ("Positive or negative?", "sentiment (+ targeted)"), ("Tokenization + parts of speech", "syntax"),
             ("Organize files by topic", "topic modeling *"), ("Find PII in text", "PII detection")]
    for i, (a, b) in enumerate(feats):
        d.box(f"cf{i}", 34, 168 + i * 40, 250, 36, a, "card", size=9, align="left", auto_icon=False, bold_first=False)
        d.box(f"cg{i}", 288, 168 + i * 40, 168, 36, b, "aws-ml", size=9, auto_icon=False, bold_first=False)
        square(d, f"cf{i}", f"cg{i}")
    d.text("cx", 34, 410, 430, 14, "* topic modeling + event detection: closed to NEW customers (docs)", size=9, align="left")
    d.group("m", 490, 46, 450, 380, "Amazon Comprehend Medical", "aws-ml", aws=True, icon="comprehend-medical", size=12)
    node(d, "s3", 510, 92, "s3", "Documents\nin S3", size=36, w=80, lsize=9)
    node(d, "fh", 510, 170, "firehose", "Real-time data\n(Data Firehose)", size=36, w=100, lsize=9)
    node(d, "tr", 510, 250, "transcribe", "Transcribe\n(patient narratives\n→ text)", size=36, w=110, lsize=9)
    node(d, "cm", 690, 170, "comprehend-medical", "Comprehend\nMedical", size=48, w=110, lsize=9)
    d.edge("s3", "cm"); d.edge("fh", "cm"); d.edge("tr", "cm")
    d.text("mt", 800, 84, 136, 230, "Unstructured\nclinical text:\n• physician's notes\n• discharge\n  summaries\n• test results\n• case notes\n\nDetectPHI API:\nProtected Health\nInformation", size=9, align="left", valign="top")
    d.text("mx", 504, 330, 430, 92, "Docs (newer than course): ontology linking to ICD-10-CM, RxNorm,\nSNOMED CT; HIPAA eligible; English (US) only; does not store your\ncontent. PII (Comprehend) = personal data; PHI (Medical) = health data.", size=9, align="left", valign="top")
    d.box("tip", 20, 440, 920, 106, "Exam\n"
          "• \"Analyze customer emails / reviews to find what leads to a positive or negative experience\" → Comprehend (sentiment).\n"
          "• \"Group articles by topics that the service discovers\" → Comprehend topic modeling (course; docs: closed to new customers, Bedrock suggested instead).\n"
          "• \"Extract conditions / medications / PHI from doctors' notes\" → Comprehend Medical.  \"Patient recordings\" → Transcribe, then Comprehend Medical.\n"
          "• Comprehend reads TEXT you give it.  Text inside scanned images / PDFs → Textract first.  Audio → Transcribe first.", "exam", size=10, align="left")
    return d


def ml_sagemaker():
    d = Diagram("ml-06-sagemaker-ai", 960, 520, "SageMaker AI: build, train, deploy YOUR OWN model (course example: predict your exam score)")
    d.group("p", 20, 46, 920, 222, "Machine learning process (simplified)", "aws-ml", aws=True, icon="sagemaker", size=12)
    node(d, "hd", 50, 96, "database", "Historical data\nyears in IT, years with AWS,\ntime on course → score\n(670, 890, 934 …)", size=44, w=170, lsize=9)
    node(d, "gt", 250, 96, "sagemaker-ground-truth", "Label data\n(the known\nscore)", size=44, w=110, lsize=9)
    node(d, "tr", 400, 96, "sagemaker-train", "Build, train\nand tune", size=44, w=110, lsize=9)
    node(d, "md", 550, 96, "sagemaker-model", "ML model", size=44, w=90, lsize=9)
    node(d, "nd", 700, 96, "user", "New data\n(your profile)", size=44, w=100, lsize=9)
    node(d, "pr", 850, 96, "sagemaker", "Prediction:\nPASS WITH 906", size=44, w=110, lsize=9)
    d.edge("hd", "gt"); d.edge("gt", "tr"); d.edge("tr", "md"); d.edge("md", "pr", "model", points=[(572, 78), (872, 78)]); d.edge("nd", "pr", "apply model")
    d.text("pt", 34, 214, 900, 76, "Why SageMaker AI: doing every step in one place AND provisioning the servers yourself is hard. SageMaker AI is fully managed for developers and data scientists:\n"
           "notebooks / Studio to build, managed training (and tuning) jobs, endpoints to deploy (inference), plus labeling (Ground Truth), no-code ML (Canvas),\n"
           "pre-built models (JumpStart), human review (A2I). You pay for what you use.", size=9, align="left", valign="top")
    d.group("n", 20, 282, 450, 116, "Name check (docs)", "aws-gen", aws=True, size=12)
    d.text("nt", 34, 310, 430, 106, "• 3 Dec 2024: Amazon SageMaker renamed Amazon SageMaker AI.\n  API namespace, CLI (aws sagemaker), policies and endpoints unchanged.\n"
           "• Same day: \"next generation of Amazon SageMaker\" = unified platform\n  for data, analytics and AI (Unified Studio, Lakehouse, Catalog);\n  SageMaker AI is one part of it.", size=9, align="left", valign="top")
    d.group("v", 490, 282, 450, 116, "Pre-trained API vs SageMaker AI", "aws-ml", aws=True, size=12)
    d.text("vt", 504, 310, 430, 106, "• Rekognition, Transcribe, Polly, Translate, Comprehend, Textract,\n  Lex, Kendra, Personalize: AWS already trained the model.\n  You call an API, no ML skills.\n"
           "• SageMaker AI: YOUR data, YOUR model, any algorithm.\n• Generative AI with foundation models → Amazon Bedrock (not in SAA-C03).", size=9, align="left", valign="top")
    d.box("tip", 20, 410, 920, 96, "Exam\n"
          "• \"Data scientists need to build, train and deploy custom ML models, fully managed\" → SageMaker AI.\n"
          "• \"Detect faces / transcribe / translate with no ML expertise\" → the matching pre-trained service, NOT SageMaker.\n"
          "• Data prep (labels) → train → model → apply to new data → prediction.  Training data usually lives in S3.\n"
          "• SAA-C03 in-scope list names \"Amazon SageMaker AI\" (exam guide, checked 3 Dec 2026).", "exam", size=10, align="left")
    return d


def ml_kendra():
    d = Diagram("ml-07-kendra", 960, 470, "Amazon Kendra: ML document search (natural-language questions, answers inside documents)")
    d.group("k", 20, 46, 920, 210, "How Kendra works (course example)", "aws-ml", aws=True, icon="kendra", size=12)
    src = [("s3", "Amazon S3"), ("rds", "Amazon RDS"), ("documents", "Google Drive"), ("documents", "MS SharePoint"),
           ("documents", "MS OneDrive"), ("server", "3rd party,\ncustom")]
    for i, (ic, lab) in enumerate(src):
        node(d, f"s{i}", 40 + (i % 3) * 100, 86 + (i // 3) * 92, ic, lab, size=36, w=96, lsize=9)
    node(d, "ix", 450, 120, "kendra", "Knowledge index\n(powered by ML)", size=56, w=130, lsize=9)
    node(d, "us", 760, 120, "user", "User asks:\n\"Where is the IT support desk?\"\nAnswer: \"1st floor\"", size=56, w=190, lsize=9)
    d.edge("s1", "ix", "indexing"); d.edge("us", "ix", "question", both=True)
    d.group("f", 20, 270, 920, 100, "Features", "aws-gen", aws=True, size=12)
    d.text("ft", 34, 298, 900, 70, "• Fully managed document search service powered by ML.  Extract ANSWERS from within a document (text, PDF, HTML, PowerPoint, MS Word, FAQs…)\n"
           "• Natural language search capabilities.  • Learns from user interactions / feedback to promote preferred results (INCREMENTAL LEARNING)\n"
           "• Manually fine-tune search results (importance of data, freshness, custom…) = relevance tuning\n"
           "• Docs: index editions GenAI Enterprise (best for RAG, use with Bedrock Knowledge Bases / Amazon Q Business), Enterprise, Developer (not for production)", size=9, align="left", valign="top")
    d.box("tip", 20, 384, 920, 70, "Status (docs, newer than course): maintenance mode from 30 Jun 2026 (no new features; still supported), closed to NEW customers from 30 Jul 2026.\n"
          "AWS points new users to Amazon Bedrock Knowledge Bases.  SAA-C03 in-scope list does not include Kendra; course still teaches it.\n"
          "Exam keyword if it appears: \"natural-language search across internal documents / intranet\" → Kendra.", "red", size=10, align="left", auto_icon=False)
    return d


def ml_personalize():
    d = Diagram("ml-08-personalize", 960, 440, "Amazon Personalize: real-time personalized recommendations (same technology as Amazon.com)")
    d.group("p", 20, 46, 920, 220, "How Personalize fits in (course example)", "aws-ml", aws=True, icon="personalize", size=12)
    node(d, "s3", 60, 90, "s3", "Amazon S3\n(read data:\nbulk history)", size=44, w=110, lsize=9)
    node(d, "rt", 60, 180, "generic-app", "Real-time data\nintegration (events)", size=36, w=130, lsize=9)
    node(d, "pz", 330, 120, "personalize", "Amazon Personalize\n(trains + hosts\nthe model)", size=56, w=140, lsize=9)
    node(d, "api", 530, 120, "api-gateway", "Customized\npersonalized API", size=48, w=120, lsize=9)
    outs = [("client", "Websites & apps"), ("mobile-app", "Mobile apps"), ("chat", "SMS"), ("email", "Emails")]
    for i, (ic, lab) in enumerate(outs):
        node(d, f"o{i}", 720 + (i % 2) * 110, 76 + (i // 2) * 92, ic, lab, size=36, w=100, lsize=9)
    d.edge("s3", "pz"); d.edge("rt", "pz"); d.edge("pz", "api"); d.edge("api", "o0"); d.edge("api", "o3")
    d.group("f", 20, 280, 920, 92, "Features", "aws-gen", aws=True, size=12)
    d.text("ft", 34, 306, 900, 64, "• Fully managed ML service: personalized product recommendations / re-ranking, customized direct marketing\n"
           "  (e.g. user bought gardening tools → recommend the next one to buy).  Integrates into websites, apps, SMS, email marketing systems…\n"
           "• Implement in DAYS, not months: you don't build, train and deploy ML yourself.  Use cases: retail stores, media and entertainment…\n"
           "• Docs: real-time recommendations API + batch recommendations / user segments; use-case optimized recommenders (pre-configured)", size=9, align="left", valign="top")
    d.box("tip", 20, 384, 920, 50, "Exam: \"recommend products / content based on user behaviour, no ML expertise\" → Personalize.  NOTE: the SAA-C03 exam guide lists\n"
          "Amazon Personalize as OUT OF SCOPE (checked 3 Dec 2026); the course still teaches it, so know the one-liner and move on.", "exam", size=10, align="left")
    return d


def ml_textract():
    d = Diagram("ml-09-textract", 960, 390, "Amazon Textract: extract text, handwriting and data (forms, tables) from scanned documents")
    d.group("t", 20, 46, 920, 160, "Textract flow (course example: an ID document)", "aws-ml", aws=True, icon="textract", size=12)
    node(d, "dc", 60, 96, "document", "Scanned document\n(PDF, TIFF, JPEG, PNG)", size=48, w=150, lsize=9)
    node(d, "tx", 330, 96, "textract", "Amazon Textract\n(analyze)", size=56, w=130, lsize=9)
    d.box("js", 560, 84, 360, 80, "Result (JSON)\n{ \"Document ID\": \"123456789-005\",\n  \"Name\": \"…\", \"SEX\": \"F\",\n  \"DOB\": \"23.05.1997\", … }", "card", size=10, align="left", auto_icon=False)
    d.edge("dc", "tx"); d.edge("tx", "js", "analyze result")
    d.group("a", 20, 220, 450, 156, "What it reads (docs)", "aws-gen", aws=True, size=12)
    d.text("at", 34, 248, 430, 124, "• Typed AND handwritten text\n• Forms (key-value pairs) and tables, signatures, layout\n  (AnalyzeDocument), Queries (ask for a field)\n"
           "• AnalyzeExpense: invoices, receipts\n• AnalyzeID: US driver's licenses, passports\n• Analyze Lending: mortgage packages\n"
           "• Sync = single page (10 MB); async = multi-page PDF / TIFF\n  (up to 3,000 pages, 500 MB)", size=9, align="left", valign="top")
    d.group("u", 490, 220, 450, 156, "Use cases (course)", "aws-ml", aws=True, size=12)
    d.text("ut", 504, 248, 430, 124, "• Financial services: invoices, financial reports\n• Healthcare: medical records, insurance claims\n"
           "• Public sector: tax forms, ID documents, passports\n\nExam: \"extract text / fields / tables from scanned forms\"\n→ Textract (NOT Rekognition: Rekognition text detection\nis for words in photos and video, not document forms).", size=9, align="left", valign="top")
    return d


def ml_summary():
    d = Diagram("ml-10-ml-summary", 960, 560, "AWS Machine Learning summary: one line per service (course summary + SAA-C03 scope)")
    rows = [("rekognition", "Rekognition", "face detection, labeling, celebrity recognition, moderation", "in scope"),
            ("transcribe", "Transcribe", "audio → text (ex: subtitles), PII redaction", "in scope"),
            ("polly", "Polly", "text → audio, lexicons, SSML", "in scope"),
            ("translate", "Translate", "translations, localize content", "in scope"),
            ("lex", "Lex", "build conversational bots: chatbots (ASR + NLU)", "in scope"),
            ("connect", "Connect", "cloud contact center", "not listed"),
            ("comprehend", "Comprehend", "natural language processing (+ Comprehend Medical)", "in scope"),
            ("sagemaker", "SageMaker AI", "machine learning for every developer and data scientist", "in scope"),
            ("kendra", "Kendra", "ML-powered search engine (maintenance mode)", "not listed"),
            ("personalize", "Personalize", "real-time personalized recommendations", "OUT of scope"),
            ("textract", "Textract", "detect text and data in documents", "in scope")]
    for i, (ic, name, what, scope) in enumerate(rows):
        y = 46 + i * 40
        row(d, f"r{i}", 20, y, 200, ic, name, h=38, isize=28, size=11)
        d.box(f"w{i}", 224, y, 560, 36, what, "card", size=10, align="left", auto_icon=False)
        d.box(f"s{i}", 788, y, 152, 36, scope, "green" if scope == "in scope" else ("red" if "OUT" in scope else "yellow"), size=10, auto_icon=False)
        square(d, f"w{i}", f"s{i}")
    d.box("tip", 20, 494, 920, 52, "SAA-C03 in-scope Machine Learning list (exam guide): Comprehend, Lex, Polly, Rekognition, SageMaker AI, Textract, Transcribe, Translate.\n"
          "Personalize is on the out-of-scope list. Kendra and Connect are on neither list. Bedrock and Amazon Q are not on the in-scope list.", "exam", size=10, align="left")
    return d


ML = [ml_landscape, ml_rekognition, ml_speech, ml_lex_connect, ml_comprehend, ml_sagemaker, ml_kendra,
      ml_personalize, ml_textract, ml_summary]


def mon_landscape():
    d = Diagram("mon-01-monitoring-landscape", 960, 392, "Monitoring and audit: CloudWatch (performance), CloudTrail (who did what), Config (compliance)")
    cols = [
        ("cloudwatch", "Amazon CloudWatch: is it healthy?", "aws-mgmt",
         "• Metrics (namespaces, dimensions, custom metrics)\n• Metric Streams → Data Firehose / partners\n• Logs: groups, streams, Logs Insights,\n  export to S3, subscriptions\n"
         "• Unified CloudWatch agent (RAM, disk, processes)\n• Alarms + composite alarms → SNS, EC2, ASG,\n  Lambda, Systems Manager\n• Network Synthetic Monitor (hybrid links)\n"
         "• Container / Lambda / Contributor /\n  Application Insights\n• Dashboards"),
        ("cloudtrail", "AWS CloudTrail: who did what?", "aws-mgmt",
         "• History of API calls: Console, SDK, CLI,\n  AWS services\n• ON by default: event history = 90 days of\n  management events, per Region\n"
         "• Trail → S3 (+ CloudWatch Logs, EventBridge)\n  for longer than 90 days; query with Athena\n• Management events (logged by default)\n• Data events (off by default, extra cost)\n"
         "• Network activity events (VPC endpoints)\n• Insights events (unusual API call / error rate)\n• \"Resource deleted?\" → check CloudTrail first"),
        ("config", "AWS Config: is it compliant?", "aws-mgmt",
         "• Records resource configurations and changes\n  over time (configuration items)\n• Per-Region service; aggregator for many\n  accounts and Regions\n"
         "• Config rules: AWS managed (hundreds) or\n  custom (Lambda or Guard policy)\n• Evaluate on change and / or periodically\n• Does NOT prevent actions (no deny)\n"
         "• Remediation: SSM Automation documents\n• Notifications: EventBridge or SNS\n• Timeline: config + compliance + CloudTrail calls"),
    ]
    for i, (ic, title, p, body) in enumerate(cols):
        x = 20 + i * 310
        d.group(f"g{i}", x, 46, 300, 200, title, p, aws=True, icon=ic, size=12)
        d.text(f"t{i}", x + 12, 80, 284, 162, body, size=10, align="left", valign="top")
    d.box("eb", 20, 258, 920, 44, "Amazon EventBridge ties them together: CloudTrail API call / Config compliance change / CloudWatch alarm state → rule → Lambda, SNS, SQS, Step Functions…",
          "aws-appint", size=10, align="left", icon="eventbridge", icon_size=28)
    d.box("tip", 20, 312, 920, 66, "Exam one-liners\n"
          "• \"CPU high, error rate, dashboard, alarm, logs\" → CloudWatch.   • \"Who deleted / changed it? audit API calls\" → CloudTrail.\n"
          "• \"Is the SG open to 0.0.0.0/0 on port 22? config history, compliance\" → Config.   • \"React to an event or run on a schedule\" → EventBridge.", "exam", size=10, align="left")
    return d


def mon_metrics():
    d = Diagram("mon-02-cloudwatch-metrics-streams", 960, 520, "CloudWatch Metrics: namespace → metric → dimensions → timestamped data points, and Metric Streams")
    d.group("m", 20, 46, 450, 330, "CloudWatch Metrics", "aws-mgmt", aws=True, icon="cloudwatch", size=12)
    rows = [("Namespace", "container for metrics: AWS/EC2, AWS/ELB, or your own"),
            ("Metric", "the variable to monitor: CPUUtilization, NetworkIn…"),
            ("Dimension", "attribute (InstanceId, environment…): up to 30"),
            ("Timestamp", "every data point has one"),
            ("Custom metric", "you publish it (PutMetricData / agent), e.g. RAM"),
            ("Resolution", "standard = 1 min; high resolution = stored per 1 s")]
    for i, (a, b) in enumerate(rows):
        y = 80 + i * 40
        d.box(f"a{i}", 34, y, 110, 36, a, "aws-mgmt", size=10, bold=True, auto_icon=False)
        d.box(f"b{i}", 148, y, 308, 36, b, "card", size=9, align="left", auto_icon=False, bold_first=False)
        square(d, f"a{i}", f"b{i}")
    d.text("mx", 34, 324, 430, 48, "Retention (docs): <60 s data → 3 h · 1 min → 15 days · 5 min → 63 days\n· 1 h → 455 days (15 months).  EC2: basic = 5 min, detailed = 1 min.\nEC2 has NO memory metric by default → agent / custom metric.", size=9, align="left", valign="top")
    d.group("s", 490, 46, 450, 330, "CloudWatch Metric Streams (near-real-time)", "aws-analytics", aws=True, size=12)
    node(d, "cw", 510, 120, "cloudwatch", "CloudWatch\nMetrics", size=44, w=90, lsize=9)
    node(d, "fh", 650, 120, "firehose", "Amazon Data Firehose\n(was Kinesis Data\nFirehose)", size=44, w=130, lsize=9)
    node(d, "s3", 830, 80, "s3", "S3", size=34, w=60, lsize=9)
    node(d, "rs", 830, 150, "redshift", "Redshift", size=34, w=70, lsize=9)
    node(d, "os", 830, 220, "opensearch", "OpenSearch", size=34, w=80, lsize=9)
    d.edge("cw", "fh", "stream"); d.edge("fh", "s3"); d.edge("fh", "rs"); d.edge("fh", "os")
    d.text("st", 504, 260, 430, 112, "• 3rd parties (quick setup): Datadog, Dynatrace, Elastic, New Relic,\n  Splunk Observability Cloud, Sumo Logic\n"
           "• Filter: up to 1000 include OR exclude filters (namespaces / metrics)\n• Output formats: JSON, OpenTelemetry 1.0.0 / 0.7.0\n"
           "• Monitoring account can stream metrics of linked source accounts", size=9, align="left", valign="top")
    d.box("tip", 20, 388, 920, 118, "Exam notes\n"
          "• \"Monitor memory / disk space used on EC2\" → not a default metric → install the unified CloudWatch agent (or push a custom metric).\n"
          "• Default EC2 metrics: CPU, network, disk (instance store), status checks.  1-minute data needs detailed monitoring (extra cost).\n"
          "• \"Send all metrics continuously to Datadog / Splunk / S3 with low latency\" → Metric Streams (not polling GetMetricData).\n"
          "• Dimensions separate one metric into series: same CPUUtilization metric, one series per InstanceId.\n"
          "• High-resolution custom metrics (1 s storage) allow alarms with 10 s or 30 s periods.\n"
          "• Dashboards: graphs of metrics (and Logs Insights queries), can include several Regions and accounts.", "exam", size=10, align="left")
    return d


def mon_logs():
    d = Diagram("mon-03-cloudwatch-logs", 960, 570, "CloudWatch Logs: sources → log groups / streams → Logs Insights, export, subscriptions")
    d.group("src", 20, 46, 220, 400, "Sources", "aws-gen", aws=True, size=12)
    srcs = [("cli", "SDK / unified agent\n(old Logs agent deprecated)"), ("beanstalk", "Elastic Beanstalk"), ("ecs", "ECS containers"),
            ("lambda", "Lambda function logs"), ("flow-logs", "VPC Flow Logs"), ("api-gateway", "API Gateway"),
            ("cloudtrail", "CloudTrail (trail option)"), ("route53", "Route 53 DNS query logs")]
    for i, (ic, lab) in enumerate(srcs):
        row(d, f"s{i}", 28, 78 + i * 45, 206, ic, lab, h=40, isize=28, size=9)
    d.group("cwl", 260, 46, 300, 400, "CloudWatch Logs", "aws-mgmt", aws=True, icon="cloudwatch", size=12)
    d.box("lg", 276, 82, 268, 64, "Log group\narbitrary name, usually one per application\nretention: never expire (default) or 1 day-10 yrs", "card", size=9, align="left", auto_icon=False)
    d.box("ls", 276, 152, 268, 48, "Log streams\ninstances / log files / containers", "card", size=9, align="left", auto_icon=False)
    d.box("enc", 276, 206, 268, 48, "Encrypted at rest and in transit by default\noptional: your own KMS key", "aws-security", size=9, align="left", auto_icon=False)
    d.box("cls", 276, 260, 268, 62, "Log classes: Standard (all features) or\nEssentials (was Infrequent Access): cheaper, no\nsubscription filters, metric filters, Live Tail", "yellow", size=9, align="left", auto_icon=False)
    d.box("mf", 276, 328, 268, 48, "Metric filter → CloudWatch metric → alarm\n(e.g. count \"ERROR\" lines)", "aws-mgmt", size=9, align="left", auto_icon=False)
    d.box("lt", 276, 382, 268, 48, "Live Tail: watch new events as they arrive\n(the real-time view)", "card", size=9, align="left", auto_icon=False)
    square(d, "lg", "ls", "enc", "cls", "mf", "lt")
    d.group("dst", 580, 46, 360, 400, "Where logs go", "aws-analytics", aws=True, size=12)
    node(d, "ins", 600, 82, "cw-metrics-insights", "Logs Insights\nquery engine (not real time)", size=36, w=160, lsize=9)
    node(d, "x3", 790, 82, "s3", "S3 export\nCreateExportTask, up to 12 h", size=36, w=160, lsize=9)
    d.text("subt", 596, 160, 340, 18, "Subscription filter (max 2 per log group) → real time:", size=9, bold=True, align="left")
    node(d, "kds", 600, 186, "kinesis-data-streams", "Kinesis Data\nStreams", size=36, w=90, lsize=9)
    node(d, "kdf", 700, 186, "firehose", "Data Firehose\n(near real time)", size=36, w=100, lsize=9)
    node(d, "lam", 810, 186, "lambda", "Lambda", size=36, w=70, lsize=9)
    node(d, "os", 880, 186, "opensearch", "OpenSearch\n(via Lambda)", size=36, w=80, lsize=9)
    d.text("dt", 596, 270, 340, 170, "Course list \"CloudWatch Logs can send logs to\":\nS3 (export), Kinesis Data Streams, Data Firehose,\nLambda, OpenSearch.\n\n"
           "Docs: Firehose can deliver on to S3, OpenSearch,\nRedshift, Splunk… Console's \"OpenSearch\" option\ncreates a Lambda subscription.\n"
           "Export: SSE-S3 or SSE-KMS buckets; tasks time out\nafter 24 h; AWS says don't use repeated export as a\ncontinuous archive → use subscriptions.", size=9, align="left", valign="top")
    d.edge("lg", "ins")
    d.box("tip", 20, 458, 920, 98, "Exam notes\n"
          "• \"Search / count ERROR lines, find an IP, top 10 by field\" → Logs Insights (QL, OpenSearch PPL or SQL; 60-min timeout; save + add to dashboards).\n"
          "• \"Logs to S3 in (near) real time\" → subscription filter → Data Firehose → S3.  \"Batch copy of old logs to S3\" → export task (not real time, up to 12 h).\n"
          "• \"Alarm when the word ERROR appears more than 10 times / min\" → metric filter + alarm (or a log alarm).\n"
          "• EC2 sends NO logs by default: install the CloudWatch agent + IAM role with CloudWatch Logs permissions (works on-premises too).\n"
          "• Lowest-cost log storage you only query with Logs Insights → Essentials (Infrequent Access) log class.", "exam", size=10, align="left")
    return d


def mon_logs_aggregation():
    d = Diagram("mon-04-logs-aggregation-cross-account", 960, 620, "CloudWatch Logs: multi-account / multi-Region aggregation and cross-account subscriptions")
    d.group("agg", 20, 46, 920, 200, "Aggregation (course pattern): every account / Region → one central stream → S3", "aws-mgmt", aws=True, size=12)
    for i, lab in enumerate(["Account A · Region 1", "Account B · Region 2", "Account B · Region 3"]):
        y = 82 + i * 52
        d.box(f"a{i}", 34, y, 180, 44, lab, "card", size=9, auto_icon=False)
        d.icon(f"l{i}", 230, y + 4, "cloudwatch-logs", 36)
        d.box(f"f{i}", 290, y + 6, 120, 32, "Subscription filter", "aws-mgmt", size=9, auto_icon=False)
        square(d, f"a{i}", f"f{i}")
        d.edge(f"l{i}", f"f{i}")
    node(d, "kds", 520, 120, "kinesis-data-streams", "Kinesis Data Streams\n(central account)", size=44, w=140, lsize=9)
    node(d, "kdf", 680, 120, "firehose", "Data Firehose\n(near real time)", size=44, w=120, lsize=9)
    node(d, "s3", 840, 120, "s3", "Amazon S3", size=44, w=90, lsize=9)
    for i in range(3):
        d.edge(f"f{i}", "kds")
    d.edge("kds", "kdf"); d.edge("kdf", "s3")
    d.group("xa", 20, 258, 920, 210, "Cross-account subscription (course + docs)", "aws-security", aws=True, size=12)
    d.box("snd", 34, 290, 300, 30, "Sender account (111111111111)", "card", size=10, bold=True, auto_icon=False)
    d.box("rcv", 360, 290, 566, 30, "Recipient account (999999999999)", "card", size=10, bold=True, auto_icon=False)
    square(d, "snd", "rcv")
    node(d, "xl", 50, 336, "cloudwatch-logs", "CloudWatch Logs", size=40, w=110, lsize=9)
    d.box("xf", 170, 340, 140, 36, "Subscription filter", "aws-mgmt", size=9, auto_icon=False)
    d.box("xd", 380, 334, 160, 48, "Subscription destination\n+ destination access policy\n(allows the sender account)", "yellow", size=9, auto_icon=False)
    node(d, "xr", 580, 336, "iam-role", "IAM role\n(cross-account,\nassumed by CW Logs)", size=40, w=120, lsize=9)
    node(d, "xk", 760, 336, "kinesis-data-streams", "Kinesis Data Streams\n(RecipientStream)\nrole allows PutRecord", size=40, w=150, lsize=9)
    square(d, "xf", "xd")
    d.edge("xl", "xf"); d.edge("xf", "xd", "logs"); d.edge("xd", "xr"); d.edge("xr", "xk", "PutRecord")
    d.text("xn", 34, 420, 900, 44, "Docs: cross-account destinations = Kinesis Data Streams, Data Firehose or Lambda.  The log group and the destination must be in the same Region,\n"
           "but the stream / function behind the destination can be in another Region.  Up to 2 subscription filters per log group (account-level filters also exist).", size=9, align="left", valign="top")
    d.box("new", 20, 480, 920, 56, "Newer (docs): Cross-account cross-Region log CENTRALIZATION.  With AWS Organizations (trusted access for CloudWatch), centralization rules copy NEW log data\n"
          "from member accounts into one central account; primary destination Region + optional backup Region; old (historical) logs are not copied.  No Kinesis to build.", "aws-mgmt", size=9, align="left", icon="organizations", icon_size=28)
    d.box("tip", 20, 546, 920, 60, "Exam: \"centralize logs from all accounts and Regions in near real time\" → subscription filters → Kinesis Data Streams → Data Firehose → S3 (course),\n"
          "or CloudWatch Logs centralization with Organizations (newer).  \"Query logs of many accounts in one place\" → cross-account observability + Logs Insights.", "exam", size=10, align="left")
    return d


def mon_agent():
    d = Diagram("mon-05-cloudwatch-agent", 960, 560, "CloudWatch Logs for EC2: the unified CloudWatch agent (old Logs agent is deprecated)")
    d.group("ec2", 20, 46, 160, 200, "Servers + agent", "aws-compute", aws=True, size=12)
    node(d, "ag", 78, 76, "ec2-instance", "EC2 instance\n+ CloudWatch agent", size=44, w=150, lsize=9)
    node(d, "on", 78, 160, "server", "On-premises server\n+ CloudWatch agent", size=44, w=150, lsize=9)
    node(d, "cwl", 420, 60, "cloudwatch-logs", "CloudWatch Logs\n(log files)", size=40, w=120, lsize=9)
    node(d, "cwm", 420, 150, "cw-metrics", "CloudWatch Metrics\n(CWAgent namespace)", size=40, w=140, lsize=9)
    node(d, "ps", 290, 178, "parameter-store", "SSM Parameter Store\n(central agent config)", size=36, w=150, lsize=9)
    d.edge("ag", "cwl"); d.edge("ag", "cwm"); d.edge("on", "cwl"); d.edge("on", "cwm")
    d.edge("ps", "on", "config", dashed=True)
    d.text("iam", 530, 56, 160, 190, "Needs: IAM role (EC2)\nor IAM credentials\n(on-prem) allowing\nCloudWatch + Logs\n(policy CloudWatch-\nAgentServerPolicy).\n\n"
           "By default NO logs\nleave EC2.\nThe agent runs on\non-premises servers too.", size=9, align="left", valign="top")
    d.group("old", 700, 46, 240, 200, "Agents compared", "aws-gen", aws=True, size=12)
    d.box("o1", 712, 80, 216, 70, "CloudWatch Logs agent (old)\nlogs only → CloudWatch Logs\nDocs: DEPRECATED, no longer\nsupported", "red", size=9, align="left", auto_icon=False)
    d.box("o2", 712, 156, 216, 80, "Unified CloudWatch agent\nlogs + system metrics (RAM,\nprocesses, swap…), Linux +\nWindows, config in SSM", "green", size=9, align="left", auto_icon=False)
    square(d, "o1", "o2")
    d.group("met", 20, 258, 920, 190, "Unified agent metrics (collected directly on the Linux server / EC2 instance)", "aws-mgmt", aws=True, size=12)
    mets = [("CPU", "active, guest, idle, system,\nuser, steal"), ("Disk", "free, used, total; Disk IO:\nwrites, reads, bytes, iops"),
            ("RAM", "free, inactive, used,\ntotal, cached"), ("Netstat", "number of TCP and UDP\nconnections, packets, bytes"),
            ("Processes", "total, dead, blocked, idle,\nrunning, sleep"), ("Swap space", "free, used, used %")]
    for i, (a, b) in enumerate(mets):
        x = 34 + (i % 3) * 300
        y = 292 + (i // 3) * 74
        d.box(f"ma{i}", x, y, 90, 66, a, "aws-mgmt", size=10, bold=True, auto_icon=False)
        d.box(f"mb{i}", x + 92, y, 196, 66, b, "card", size=9, align="left", auto_icon=False, bold_first=False)
        square(d, f"ma{i}", f"mb{i}")
    d.box("tip", 20, 460, 920, 86, "Exam notes\n"
          "• Out-of-the-box EC2 metrics are high level: CPU, network, disk (instance store), status checks.  RAM, disk space used, processes → unified agent.\n"
          "• \"Push application log files from EC2 / on-prem to CloudWatch\" → unified CloudWatch agent + IAM permissions.\n"
          "• \"Manage the agent config for 500 instances centrally\" → store the agent config in SSM Parameter Store.", "exam", size=10, align="left")
    return d


def mon_alarms():
    d = Diagram("mon-06-cloudwatch-alarms", 960, 620, "CloudWatch Alarms: states, targets, composite alarms, log-based alarms")
    d.group("st", 20, 46, 300, 240, "Alarm on ONE metric", "aws-mgmt", aws=True, icon="cloudwatch", size=12)
    for i, (s, c, t) in enumerate([("OK", "green", "metric within threshold"), ("ALARM", "red", "threshold breached"),
                                   ("INSUFFICIENT_DATA", "gray", "not enough data yet")]):
        d.box(f"s{i}", 34, 82 + i * 40, 140, 34, s, c, size=10, bold=True, auto_icon=False)
        d.text(f"st{i}", 180, 82 + i * 40, 136, 34, t, size=9, align="left")
        square(d, f"s{i}")
    d.text("per", 34, 206, 284, 76, "• Period = seconds to evaluate the metric\n  high-res: 10 s or 30 s, else multiples of 60 s\n• Evaluation periods + datapoints to alarm (M of N)\n"
           "• Statistic: average, max, min, sum, percentile, %…", size=9, align="left", valign="top")
    d.group("tg", 340, 46, 600, 240, "Alarm targets (actions)", "aws-compute", aws=True, size=12)
    tg = [("ec2-instance", "EC2: stop, terminate,\nreboot, recover"), ("ec2-autoscaling", "Auto Scaling\naction"),
          ("sns", "SNS notification\n(then almost anything)"), ("lambda", "Lambda (direct,\ndocs; newer)"),
          ("opscenter", "SSM OpsItem /\nIncident Manager")]
    for i, (ic, lab) in enumerate(tg):
        node(d, f"t{i}", 370 + i * 114, 92, ic, lab, size=44, w=112, lsize=9)
    d.text("tgn", 354, 190, 580, 90, "Course: EC2 actions, Auto Scaling (ASG or Application Auto Scaling), SNS.\nDocs also list Lambda, Systems Manager OpsItems and incidents, and CloudWatch\ninvestigations.  Alarm state changes also go to EventBridge.\n"
           "Missing data handling: missing (default), notBreaching, breaching, ignore.", size=9, align="left", valign="top")
    d.group("cp", 20, 298, 460, 200, "Composite alarm: watches the STATES of other alarms", "aws-mgmt", aws=True, size=12)
    node(d, "e1", 40, 340, "ec2-instance", "EC2 instance", size=40, w=90, lsize=9)
    d.box("aa", 150, 330, 110, 30, "Alarm A: CPU", "card", size=9, auto_icon=False)
    d.box("ab", 150, 380, 110, 30, "Alarm B: IOPS", "card", size=9, auto_icon=False)
    d.box("ca", 290, 350, 90, 40, "Composite\nA AND B", "red", size=9, auto_icon=False)
    node(d, "csn", 410, 350, "sns", "SNS", size=36, w=60, lsize=9)
    square(d, "aa", "ab", "ca")
    d.edge("e1", "aa", dashed=True); d.edge("e1", "ab", dashed=True); d.edge("aa", "ca"); d.edge("ab", "ca"); d.edge("ca", "csn")
    d.text("cpn", 34, 424, 440, 70, "• AND, OR (+ docs: NOT, AT_LEAST); up to 100 underlying alarms\n• Reduces \"alarm noise\": page only when CPU AND IOPS are high\n"
           "• Actions: SNS, Lambda, OpsItems, incidents. NOT EC2 or Auto Scaling", size=9, align="left", valign="top")
    d.group("lg", 500, 298, 440, 200, "Alarm from logs + testing", "aws-appint", aws=True, size=12)
    node(d, "l1", 520, 340, "cloudwatch-logs", "CW Logs", size=36, w=70, lsize=9)
    d.box("l2", 600, 340, 110, 36, "Metric filter", "aws-mgmt", size=9, auto_icon=False)
    node(d, "l3", 730, 340, "cw-alarm", "CW Alarm", size=36, w=70, lsize=9)
    node(d, "l4", 850, 340, "sns", "SNS", size=36, w=60, lsize=9)
    square(d, "l2")
    d.edge("l1", "l2"); d.edge("l2", "l3"); d.edge("l3", "l4", "alert")
    d.text("lgn", 514, 404, 420, 90, "Test the alarm + notification with the CLI:\naws cloudwatch set-alarm-state --alarm-name \"myalarm\"\n  --state-value ALARM --state-reason \"testing purposes\"\n"
           "Docs: lasts only until the next evaluation.  Newer: log alarms\nrun a scheduled Logs Insights query (no metric filter).", size=9, align="left", valign="top")
    d.box("tip", 20, 510, 920, 96, "Exam notes\n"
          "• \"Notify the team when CPU > 80% for 5 minutes\" → CloudWatch alarm → SNS.  \"Scale out on queue depth\" → alarm → Auto Scaling policy.\n"
          "• \"Too many alerts, page only when several conditions are true\" → composite alarm.\n"
          "• \"Alarm on a pattern in application logs\" → metric filter (or log alarm) + alarm.\n"
          "• \"Automatically recover an EC2 instance on hardware failure\" → alarm on StatusCheckFailed_System with the recover action (next diagram).\n"
          "• \"Test that the alarm pages us\" → set-alarm-state to ALARM.", "exam", size=10, align="left")
    return d


def mon_ec2_recovery():
    d = Diagram("mon-07-ec2-instance-recovery", 960, 470, "EC2 instance recovery: status checks → CloudWatch alarm → recover (same IPs, metadata, placement)")
    d.group("sc", 20, 46, 400, 220, "EC2 status checks", "aws-compute", aws=True, size=12)
    chk = [("Instance status", "checks the EC2 VM (OS / network config)\nStatusCheckFailed_Instance"),
           ("System status", "checks the underlying AWS hardware / host\nStatusCheckFailed_System"),
           ("Attached EBS", "checks attached EBS volumes are reachable\nStatusCheckFailed_AttachedEBS")]
    for i, (a, b) in enumerate(chk):
        d.box(f"ca{i}", 34, 82 + i * 60, 120, 54, a, "aws-compute", size=10, bold=True, auto_icon=False)
        d.box(f"cb{i}", 156, 82 + i * 60, 250, 54, b, "card", size=9, align="left", auto_icon=False, bold_first=False)
        square(d, f"ca{i}", f"cb{i}")
    d.group("fl", 440, 46, 500, 220, "Recovery flow (course)", "aws-mgmt", aws=True, size=12)
    node(d, "i", 460, 100, "ec2-instance", "EC2 instance", size=44, w=90, lsize=9)
    node(d, "a", 620, 100, "cw-alarm", "CloudWatch alarm\nStatusCheckFailed_System", size=44, w=150, lsize=9)
    node(d, "s", 840, 100, "sns-topic", "SNS topic\n(alert)", size=44, w=90, lsize=9)
    d.edge("i", "a", "monitor"); d.edge("a", "s", "alert"); d.edge("a", "i", "recover", dashed=True, points=[(642, 200), (482, 200)])
    d.box("kept", 20, 280, 460, 100, "Kept after recovery (docs)\n• same instance ID, private IP addresses, Elastic IP addresses,\n  all instance metadata, public IPv4 address\n"
          "• same placement group (course)", "green", size=10, align="left", auto_icon=False)
    d.box("lost", 490, 280, 450, 100, "Lost / limits (docs)\n• data in RAM and on instance store volumes is lost\n• recover action only with StatusCheckFailed_System\n"
          "• not for instances in an Auto Scaling group (ASG replaces them)\n  or on Dedicated Hosts; terminated instances can't be recovered", "red", size=10, align="left", auto_icon=False)
    d.box("tip", 20, 392, 920, 64, "Exam: \"keep the same IP / instance ID after a hardware failure\" → CloudWatch alarm on StatusCheckFailed_System + recover action.\n"
          "Many current instance types also have simplified automatic recovery turned on by default.  An instance in an ASG is replaced, not recovered.", "exam", size=10, align="left")
    return d


def mon_nsm():
    d = Diagram("mon-08-network-synthetic-monitor", 960, 460, "Network Synthetic Monitor: probe hybrid links (Direct Connect / VPN), no agent")
    d.group("aws", 20, 46, 440, 250, "AWS Cloud", "aws-gen", aws=True, icon="aws-cloud", size=12)
    d.group("sub", 40, 120, 200, 160, "Private subnet", "aws-private", aws=True, icon="private-subnet", size=11)
    node(d, "ec2", 100, 176, "ec2-instance", "EC2 instance\n(probe source)", size=44, w=110, lsize=9)
    node(d, "cwm", 300, 84, "cw-metrics", "CloudWatch Metrics\npacket loss, round-trip\ntime, health indicator", size=44, w=140, lsize=9)
    d.edge("ec2", "cwm", "publish")
    node(d, "dx", 520, 150, "direct-connect", "Direct Connect\nconnection", size=40, w=110, lsize=9)
    node(d, "vpn", 520, 214, "site-to-site-vpn", "Site-to-Site VPN\nconnection", size=40, w=110, lsize=9)
    d.group("dc", 680, 46, 260, 250, "Corporate data center", "aws-gen", aws=True, size=12)
    node(d, "srv", 780, 150, "server", "On-premises\ndestination\n(IPv4 or IPv6)", size=44, w=110, lsize=9)
    d.edge("ec2", "dx", "ICMP / TCP probes"); d.edge("ec2", "vpn"); d.edge("dx", "srv"); d.edge("vpn", "srv")
    d.box("f", 20, 310, 920, 76, "• Monitors and detects network issues between apps hosted on AWS and your on-premises data center: performance degradation\n"
          "  (packet loss, latency; course also says jitter).  • No agents to install on monitored resources.  • ICMP or TCP probes to IPv4 / IPv6 on-prem destinations\n"
          "  (docs: not both IPv4 and IPv6 in one monitor).  • Aggregation every 30 or 60 s.  • Network Health Indicator: 0 or 100, tells you if AWS's network is at fault.", "card", size=9, align="left", auto_icon=False)
    d.box("tip", 20, 398, 920, 48, "Exam: \"detect packet loss / latency on our Direct Connect or VPN link to the data center, without agents\" → CloudWatch Network Synthetic Monitor.\n"
          "(Internet-facing user experience = Internet Monitor / Synthetics canaries, different features.)", "exam", size=10, align="left")
    return d


def mon_eventbridge():
    d = Diagram("mon-09-eventbridge", 960, 660, "Amazon EventBridge (formerly CloudWatch Events): sources → event bus → rules → targets")
    d.group("src", 20, 46, 250, 330, "Example sources", "aws-gen", aws=True, size=12)
    srcs = [("ec2-instance", "EC2 instance (ex: start)"), ("codebuild" if False else "cli", "CodeBuild (ex: failed build)"),
            ("s3", "S3 event (ex: upload object)"), ("trusted-advisor", "Trusted Advisor (new finding)"),
            ("cloudtrail", "CloudTrail (any API call)"), ("event-time", "Schedule / cron (every 4 h)")]
    for i, (ic, lab) in enumerate(srcs):
        row(d, f"s{i}", 28, 80 + i * 48, 236, ic, lab, h=42, isize=30, size=9)
    d.group("bus", 290, 46, 330, 330, "Amazon EventBridge", "aws-appint", aws=True, icon="eventbridge", size=12)
    for i, (ic, lab) in enumerate([("event-bus", "Default event bus\nAWS services"), ("partner-event-bus", "Partner event bus\nSaaS partners"),
                                   ("custom-event-bus", "Custom event bus\nyour apps")]):
        node(d, f"b{i}", 316 + i * 100, 84, ic, lab, size=40, w=100, lsize=9)
    d.box("rule", 306, 166, 298, 78, "Rule = event pattern (filter) or schedule\nJSON event: {\"version\":\"0\", \"id\":…,\n\"detail-type\": \"EC2 Instance State-change\nNotification\", …}", "card", size=9, align="left", icon="eventbridge-rule", icon_size=28)
    d.text("bn", 306, 248, 306, 124, "• Up to 5 targets per rule (docs)\n• Archive events (all or a pattern), keep\n  indefinitely or N days → REPLAY them\n"
           "• Schema registry: infers the event schema,\n  generates code bindings; versioned\n• Resource-based policy: other accounts /\n  Regions can PutEvents to the bus", size=9, align="left", valign="top")
    square(d, "rule")
    d.group("tg", 640, 46, 300, 330, "Example destinations", "aws-compute", aws=True, size=12)
    tgs = [("lambda", "Compute: Lambda, AWS Batch, ECS task"), ("sqs", "Integration: SQS, SNS, Kinesis Data Streams"),
           ("step-functions", "Orchestration: Step Functions,\nCodePipeline, CodeBuild"), ("ssm", "Maintenance: SSM, EC2 actions"),
           ("event-bus", "Another event bus (other account\nor Region), API destinations")]
    for i, (ic, lab) in enumerate(tgs):
        row(d, f"t{i}", 648, 80 + i * 56, 286, ic, lab, h=50, isize=30, size=9)
    d.edge("b0", "rule"); d.edge("rule", "t1")
    d.group("ex", 20, 388, 920, 160, "Patterns from the course", "aws-security", aws=True, size=12)
    flows = [[("user", "IAM root user\nsign-in event"), ("eventbridge", "EventBridge\nrule"), ("sns", "SNS topic\n→ email")],
             [("dynamodb", "DynamoDB\nDeleteTable call"), ("cloudtrail", "CloudTrail\n(logs API call)"), ("eventbridge", "EventBridge\n(event)"), ("sns", "SNS (alert)")],
             [("event-time", "Every hour"), ("eventbridge", "EventBridge\nschedule"), ("lambda", "Lambda\n(script)")]]
    x0 = [34, 330, 690]
    for f, flow in enumerate(flows):
        for j, (ic, lab) in enumerate(flow):
            node(d, f"f{f}{j}", x0[f] + j * 78, 424, ic, lab, size=36, w=84, lsize=8)
            if j:
                d.edge(f"f{f}{j-1}", f"f{f}{j}")
    d.text("exn", 34, 500, 900, 44, "CloudTrail + EventBridge also catches AssumeRole (IAM) or AuthorizeSecurityGroupIngress (someone edits SG inbound rules) → SNS.\n"
           "Central account: resource-based policy lets every account in the Organization send events to one bus (aggregate all events in one account / Region).", size=9, align="left", valign="top")
    d.box("tip", 20, 560, 920, 86, "Docs (newer than the course)\n"
          "• \"Scheduled rules are a legacy feature\" → AWS recommends EventBridge Scheduler (one-time, rate, cron, time zones, flexible windows, retries).\n"
          "• EventBridge Pipes: point-to-point, one source → optional filter / enrich → one target.\n"
          "• Archive retention: indefinite or a number of days, filtered by an event pattern; replay sends archived events back to the bus.\n"
          "• Exam: \"react when X happens in AWS\" → EventBridge rule.  \"Run a Lambda every hour, serverless cron\" → EventBridge (Scheduler).", "exam", size=10, align="left")
    return d


def mon_insights():
    d = Diagram("mon-10-cloudwatch-insights", 960, 432, "CloudWatch Insights: Container, Lambda, Contributor and Application Insights")
    cards = [("ecs", "Container Insights", "aws-compute",
              "Metrics AND logs from containers:\n• ECS, EKS, Kubernetes on EC2,\n  Fargate (ECS and EKS)\n• EKS / Kubernetes: a containerized\n  CloudWatch agent discovers\n  containers (docs: CloudWatch\n  Observability EKS add-on or Helm)\n• Enhanced observability: detailed\n  metrics, per-observation pricing"),
             ("lambda", "Lambda Insights", "aws-compute",
              "Monitoring + troubleshooting for\nserverless apps on Lambda:\n• system-level metrics: CPU time,\n  memory, disk, network\n• diagnostics: cold starts, Lambda\n  worker shutdowns\n• provided as a Lambda LAYER\n  (CloudWatch Lambda extension)"),
             ("cw-metrics-insights", "Contributor Insights", "aws-mgmt",
              "Analyze log data → time series\nof contributors:\n• top-N contributors, number of\n  unique contributors, their usage\n• find top talkers, bad hosts,\n  heaviest network users, URLs\n  with most errors\n• any AWS-generated logs (VPC Flow\n  Logs, DNS…); sample + built-in rules"),
             ("sagemaker", "Application Insights", "aws-ml",
              "Automated dashboards that show\npotential problems:\n• apps on EC2 with select technologies\n  (Java, .NET, IIS, SQL Server, SAP…)\n• + EBS, RDS, ELB, ASG, Lambda, SQS,\n  DynamoDB, S3, ECS, EKS, SNS…\n• powered by SageMaker (ML)\n• findings → EventBridge + SSM OpsCenter")]
    for i, (ic, title, p, body) in enumerate(cards):
        x = 20 + i * 232
        d.group(f"g{i}", x, 46, 224, 220, title, p, aws=True, size=12)
        node(d, f"n{i}", x + 90, 80, ic, "", size=44)
        d.text(f"t{i}", x + 8, 132, 212, 210, body, size=9, align="left", valign="top")
    d.box("ex", 20, 278, 920, 44, "Contributor Insights example (course): VPC Flow Logs → CloudWatch Logs → Contributor Insights rule → \"Top-10 IP addresses\" sending traffic.",
          "card", size=10, align="left", icon="flow-logs", icon_size=28)
    d.box("tip", 20, 332, 920, 86, "Exam one-liners\n"
          "• \"Metrics and logs for ECS / EKS containers, pods, tasks\" → Container Insights.   • \"Cold starts, memory of Lambda functions\" → Lambda Insights.\n"
          "• \"Which IP / user / URL causes the most traffic or errors (top-N)\" → Contributor Insights.\n"
          "• \"Automatic dashboards to troubleshoot a .NET / SQL Server app and its AWS resources\" → Application Insights.\n"
          "• Docs list more Insights today: Database Insights, SageMaker AI Insights (not in the course).", "exam", size=10, align="left")
    return d


def mon_cloudtrail():
    d = Diagram("mon-11-cloudtrail", 960, 640, "AWS CloudTrail: governance, compliance and audit of every API call in your account")
    d.group("who", 20, 46, 200, 260, "Who calls the APIs", "aws-gen", aws=True, size=12)
    for i, (ic, lab) in enumerate([("users", "IAM users & roles"), ("client", "Console"), ("cli", "CLI"), ("generic-app", "SDK"), ("lambda", "AWS services")]):
        row(d, f"w{i}", 28, 80 + i * 44, 186, ic, lab, h=40, isize=28, size=10)
    d.group("ct", 240, 46, 330, 260, "AWS CloudTrail", "aws-mgmt", aws=True, icon="cloudtrail", size=12)
    d.box("eh", 256, 82, 298, 60, "Event history: ON by default, free\nlast 90 days of MANAGEMENT events, per Region\n(no data, Insights or network activity events)", "green", size=9, align="left", auto_icon=False)
    d.box("tr", 256, 150, 298, 74, "Trail: All Regions (console default) or one Region\n(single-Region only via CLI / API)\nOrganization trail: all accounts\nlog file integrity validation", "card", size=9, align="left", auto_icon=False)
    d.text("ctn", 256, 230, 300, 72, "• Logs delivered about 5 min after the call (avg)\n• Global service events (IAM, STS, CloudFront)\n  are recorded in us-east-1\n• Resource deleted? investigate CloudTrail first!", size=9, align="left", valign="top")
    square(d, "eh", "tr")
    d.group("dst", 590, 46, 350, 260, "Where a trail sends events", "aws-analytics", aws=True, size=12)
    node(d, "s3", 610, 86, "s3", "S3 bucket\nlong-term retention", size=40, w=110, lsize=9)
    node(d, "ath", 740, 86, "athena", "Athena\nanalyze in S3", size=40, w=90, lsize=9)
    node(d, "cwl", 850, 86, "cloudwatch-logs", "CloudWatch Logs\n(metric filters,\nalarms)", size=40, w=110, lsize=9)
    node(d, "eb", 640, 196, "eventbridge", "EventBridge\n(react to API calls)", size=40, w=120, lsize=9)
    node(d, "lake", 800, 196, "cloudtrail-lake", "CloudTrail Lake (SQL)\nclosed to new\ncustomers 31 May 2026", size=40, w=140, lsize=9)
    d.edge("s3", "ath", "analyze")
    d.edge("tr", "s3")
    d.group("ev", 20, 318, 920, 160, "CloudTrail event types", "aws-mgmt", aws=True, size=12)
    evs = [("Management events", "green", "operations on resources (control plane)\n• IAM AttachRolePolicy (configure security)\n• EC2 CreateSubnet (routing rules)\n• CloudTrail CreateTrail (set up logging)\n• logged by default; separate READ vs WRITE"),
           ("Data events", "yellow", "high-volume operations INSIDE resources\n• S3 object-level: GetObject, PutObject,\n  DeleteObject (read vs write)\n• Lambda Invoke; DynamoDB, SNS Publish…\n• NOT logged by default; extra charge"),
           ("Network activity events", "blue", "newer (docs, not in the course)\n• API calls made through YOUR VPC\n  endpoints from a private VPC\n• for VPC endpoint owners: see who uses\n  (or is denied on) the endpoint\n• not logged by default; extra charge"),
           ("Insights events", "purple", "detect UNUSUAL activity:\n• inaccurate resource provisioning, hitting\n  service limits, bursts of IAM actions,\n  gaps in periodic maintenance\n• baseline from normal management events\n• off by default; charged")]
    for i, (t, c, b) in enumerate(evs):
        x = 34 + i * 226
        d.box(f"et{i}", x, 352, 218, 30, t, c, size=10, bold=True, auto_icon=False)
        d.text(f"eb{i}", x + 2, 388, 218, 140, b, size=9, align="left", valign="top")
        square(d, f"et{i}")
    d.group("ins", 20, 490, 460, 136, "CloudTrail Insights flow", "aws-security", aws=True, size=12)
    d.box("me", 34, 530, 110, 40, "Management\nevents", "card", size=9, auto_icon=False)
    node(d, "ci", 170, 528, "cloudtrail", "CloudTrail Insights\ncontinuous analysis", size=40, w=120, lsize=9)
    d.box("ie", 300, 530, 80, 40, "Insights\nevents", "purple", size=9, auto_icon=False)
    d.text("io", 388, 522, 90, 70, "→ console\n→ S3 bucket\n→ EventBridge\n  event", size=9, align="left", valign="top")
    square(d, "me", "ie")
    d.edge("me", "ci"); d.edge("ci", "ie", "generate")
    d.text("ion", 34, 590, 440, 34, "Docs: two types, API call rate (write management APIs) and\nAPI error rate (read + write management APIs).", size=9, align="left", valign="top")
    d.box("tip", 490, 490, 450, 136, "Exam notes\n• \"Who terminated / deleted / changed X?\" → CloudTrail.\n• \"Keep API logs > 90 days and query them\" → trail\n  → S3 → Athena.\n"
          "• \"Alert when the root user signs in / SG is changed\"\n  → CloudTrail + EventBridge → SNS.\n• \"Audit S3 object reads\" → enable data events.\n• \"Unusual burst of API calls\" → CloudTrail Insights.", "exam", size=10, align="left")
    return d


def mon_config():
    d = Diagram("mon-12-aws-config", 960, 654, "AWS Config: record configurations, evaluate rules, remediate and notify")
    d.group("rec", 20, 46, 300, 300, "AWS Config: recording", "aws-mgmt", aws=True, icon="config", size=12)
    d.text("rt", 34, 82, 280, 260, "• Auditing and recording COMPLIANCE of\n  your AWS resources\n• Records configurations + changes over time\n"
           "• Questions it answers:\n  – unrestricted SSH in my security groups?\n  – any bucket with public access?\n  – how has my ALB config changed?\n"
           "• Alerts (SNS) for any change\n• Per-Region service; aggregate across\n  Regions and accounts (aggregator, read-only,\n  no extra cost, works with Organizations)\n"
           "• Configuration data → S3 (query with Athena)\n• Per resource: compliance over time,\n  configuration over time, CloudTrail API\n  calls over time", size=9, align="left", valign="top")
    d.group("rul", 340, 46, 600, 300, "Config rules", "aws-security", aws=True, size=12)
    d.box("r1", 356, 82, 280, 60, "AWS managed rules\ncourse: \"over 75\"; docs list today: several\nhundred (365+ counted)", "card", size=9, align="left", auto_icon=False)
    d.box("r2", 356, 148, 280, 76, "Custom rules\n• Custom Lambda rules (course: \"must be\n  defined in Lambda\")\n• Custom Policy rules in CloudFormation Guard", "card", size=9, align="left", auto_icon=False)
    d.box("r3", 356, 230, 280, 60, "Examples (custom)\n• is each EBS disk of type gp2?\n• is each EC2 instance t2.micro?", "card", size=9, align="left", auto_icon=False)
    d.box("r4", 646, 82, 280, 76, "Triggers\n• on each configuration change\n• and / or periodic: 1, 3, 6, 12 or 24 h\n• modes: detective, proactive (docs)", "card", size=9, align="left", auto_icon=False)
    d.box("r5", 646, 164, 280, 46, "Config rules do NOT prevent actions\n(no deny). Use SCPs / IAM to block.", "red", size=9, align="left", auto_icon=False)
    d.box("r6", 646, 216, 280, 120, "Pricing (no free tier)\n• $0.003 per configuration item recorded\n  (continuous recording) per Region\n• docs: $0.012 per periodic config item\n"
          "• $0.001 per rule evaluation (first 100,000;\n  lower tiers above)\n• conformance packs priced per evaluation", "yellow", size=9, align="left", auto_icon=False)
    d.text("rx", 356, 298, 280, 40, "Docs examples vary by Region; prices are us-east-1.", size=8, align="left", valign="top")
    square(d, "r1", "r2", "r3", "r4", "r5", "r6")
    d.group("rem", 20, 358, 460, 170, "Remediation (SSM Automation documents)", "aws-compute", aws=True, size=12)
    node(d, "k", 40, 400, "iam-permissions", "IAM access key\nexpired\n(NON_COMPLIANT)", size=40, w=110, lsize=9)
    node(d, "c", 180, 400, "config", "AWS Config\nmonitor", size=40, w=90, lsize=9)
    node(d, "a", 330, 400, "ssm-automation", "Auto-remediation action\nAWSConfigRemediation-\nRevokeUnusedIAMUserCredentials\nretries: 5", size=40, w=170, lsize=8)
    d.edge("k", "c"); d.edge("c", "a", "trigger"); d.edge("a", "k", "deactivate", dashed=True, points=[(350, 506), (30, 506), (30, 420)])
    d.group("not", 500, 358, 440, 170, "Notifications", "aws-appint", aws=True, size=12)
    node(d, "nc", 520, 400, "config", "AWS Config", size=36, w=80, lsize=9)
    node(d, "ne", 640, 400, "eventbridge", "EventBridge\nNON_COMPLIANT", size=36, w=100, lsize=9)
    node(d, "nl", 770, 384, "lambda", "", size=28)
    node(d, "ns", 820, 384, "sns", "", size=28)
    node(d, "nq", 870, 384, "sqs", "", size=28)
    node(d, "nn", 640, 470, "sns", "SNS: ALL events (config\nchanges + compliance)", size=30, w=150, lsize=8)
    d.edge("nc", "ne"); d.edge("ne", "ns"); d.edge("nc", "nn")
    d.text("nt", 760, 420, 176, 100, "EventBridge: filter on\nnon-compliant only.\nSNS gets everything →\nuse SNS filtering or\nfilter in the client.", size=9, align="left", valign="top")
    d.box("tip", 20, 540, 920, 100, "Exam notes\n"
          "• \"Track configuration changes / history of a resource, compliance over time\" → Config.  \"Who made the change\" → CloudTrail (Config shows the linked calls).\n"
          "• \"Automatically fix non-compliant resources\" → Config rule + remediation (SSM Automation document; custom documents can invoke Lambda; set retries).\n"
          "• \"Compliance view across all accounts and Regions\" → Config aggregator.  \"Block it from happening\" → not Config: SCP / IAM / permissions boundary.\n"
          "• \"Ensure every EBS volume is encrypted / SG has no 0.0.0.0/0:22\" → managed Config rule (encrypted-volumes, restricted-ssh).\n"
          "• Custom rule logic → Lambda (or Guard).  Evaluate on change and / or periodically.", "exam", size=10, align="left")
    return d


def mon_compare():
    d = Diagram("mon-13-cloudwatch-cloudtrail-config", 960, 460, "CloudWatch vs CloudTrail vs Config, and the Elastic Load Balancer example")
    hdr = [("cloudwatch", "CloudWatch"), ("cloudtrail", "CloudTrail"), ("config", "Config")]
    body = ["• Performance monitoring (metrics, CPU,\n  network…) & dashboards\n• Events & alerting\n• Log aggregation & analysis\n\nAnswers: \"how is it performing?\"",
            "• Records API calls made within your\n  account by everyone\n• Can define trails for specific resources\n• Course: \"global service\" (trails can cover\n  all Regions; event history is per Region)\nAnswers: \"who did what, when?\"",
            "• Records configuration changes\n• Evaluates resources against\n  compliance rules\n• Timeline of changes and compliance\n\nAnswers: \"what does it look like, is it OK?\""]
    elb = ["• Monitor incoming connections metric\n• Visualize error codes as % over time\n• Dashboard of load balancer performance",
           "• Track who made any changes to the\n  load balancer with API calls",
           "• Track security group rules for the LB\n• Track configuration changes of the LB\n• Ensure an SSL certificate is always\n  assigned to the LB (compliance)"]
    d.box("h0", 20, 46, 140, 40, "", "none", auto_icon=False)
    d.box("rl1", 20, 90, 140, 110, "What it does", "aws-gen", size=11, bold=True, auto_icon=False)
    d.box("rl2", 20, 204, 140, 90, "Example:\nElastic Load\nBalancer", "aws-gen", size=11, bold=True, icon="elb", icon_size=28)
    square(d, "rl1", "rl2")
    for i, (ic, name) in enumerate(hdr):
        x = 164 + i * 260
        d.box(f"h{i+1}", x, 46, 256, 40, name, "aws-mgmt", size=12, bold=True, icon=ic, icon_size=28)
        d.box(f"b{i}", x, 90, 256, 110, body[i], "card", size=9, align="left", auto_icon=False, bold_first=False)
        d.box(f"e{i}", x, 204, 256, 90, elb[i], "card", size=9, align="left", auto_icon=False, bold_first=False)
        square(d, f"h{i+1}", f"b{i}", f"e{i}")
    d.box("cor", 20, 306, 920, 44, "Correction: CloudTrail is not purely \"global\": event history is kept per Region, a trail can log all Regions (console default) or one Region (CLI / API),\n"
          "and global-service events (IAM, STS, CloudFront) are recorded in us-east-1.  Config and CloudWatch are Regional (with cross-account / cross-Region views).", "red", size=9, align="left", auto_icon=False)
    d.box("tip", 20, 360, 920, 86, "Exam keyword → service\n"
          "• metric, alarm, dashboard, logs, CPU, latency → CloudWatch   • API call, audit, who / when, deleted, root sign-in → CloudTrail\n"
          "• compliance, configuration history, \"is it encrypted / public / open\", remediation → Config   • react to events, schedule → EventBridge\n"
          "• Docs decision guide: CloudTrail = governance, compliance and operational auditing (API activity); CloudWatch = monitoring and observability.", "exam", size=10, align="left")
    return d


MONITORING = [mon_landscape, mon_metrics, mon_logs, mon_logs_aggregation, mon_agent, mon_alarms, mon_ec2_recovery, mon_nsm,
              mon_eventbridge, mon_insights, mon_cloudtrail, mon_config, mon_compare]


# ---------- Sheet 19: Advanced Identity (Organizations, SCP / RCP, tag policies, IAM conditions, boundaries, Identity Center, Directory Service, Control Tower)

def idn_landscape():
    d = Diagram("idn-01-advanced-identity-landscape", 960, 470, "Advanced identity in AWS: who can do what, across many accounts")
    cols = [
        ("organizations", "AWS Organizations: many accounts", "aws-mgmt",
         "• Management account + member accounts in OUs\n• One organization per account\n• Consolidated billing, shared RI / Savings Plans\n"
         "• SCP: max permissions of users / roles in\n  member accounts (never grants)\n• RCP (newer): max permissions on resources\n• Tag policies: standard tag keys / values"),
        ("iam", "IAM: one request, many policies", "aws-security",
         "• Conditions: aws:SourceIp, aws:RequestedRegion,\n  ec2:ResourceTag, aws:MultiFactorAuthPresent,\n  aws:PrincipalOrgID\n"
         "• Cross account: assume a role (give up own\n  permissions) or resource-based policy\n  (keep them)\n• Permissions boundary: max for one user / role\n"
         "• Evaluation: explicit Deny wins, then every\n  limit must allow; default = implicit deny"),
        ("identity-center", "Human sign-in and governance", "aws-security",
         "• IAM Identity Center (was AWS SSO): one login\n  for all accounts + SAML 2.0 apps\n• Permission sets → IAM roles in each account\n"
         "• Directory Service: AWS Managed Microsoft AD,\n  AD Connector (proxy), Simple AD\n• Control Tower: landing zone on Organizations,\n"
         "  controls (guardrails): preventive / detective /\n  proactive"),
    ]
    for i, (ic, title, p, body) in enumerate(cols):
        x = 20 + i * 310
        d.group(f"g{i}", x, 46, 300, 230, title, p, aws=True, icon=ic, size=12)
        d.text(f"t{i}", x + 12, 80, 284, 192, body, size=10, align="left", valign="top")
    d.box("q", 20, 290, 920, 74, "Which tool limits what?\n"
          "• Whole account / OU → SCP (identities) or RCP (resources).   • One user or role → permissions boundary.   • One session → session policy.\n"
          "• Only my organization may read this bucket → aws:PrincipalOrgID in the bucket policy.   • Grant access → identity-based or resource-based policy only.",
          "card", size=10, align="left", auto_icon=False)
    d.box("tip", 20, 376, 920, 80, "Exam one-liners\n"
          "• \"Central billing / volume discount / many accounts\" → Organizations.   • \"Stop every account using a Region or service\" → SCP.\n"
          "• \"Developers create roles but can't escalate\" → permissions boundary.   • \"One login for 50 accounts with Okta / AD\" → IAM Identity Center.\n"
          "• \"Set up a new multi-account environment with best practices fast\" → Control Tower.   • \"AD users in AWS with on-prem trust\" → AWS Managed Microsoft AD.",
          "exam", size=10, align="left")
    return d


def idn_organizations():
    d = Diagram("idn-02-organizations-structure", 960, 560, "AWS Organizations: root, management account, OUs, member accounts, consolidated billing")
    d.group("org", 20, 46, 560, 330, "AWS Organization (global service)", "aws-mgmt", aws=True, icon="organizations", size=12)
    node(d, "root", 255, 80, "org-ou", "Root (top OU)", size=40, w=120)
    node(d, "mgmt", 60, 80, "org-mgmt-account", "Management account\n(pays, runs the org)", size=40, w=150)
    for i, (x, lab) in enumerate([(120, "OU (Dev)"), (390, "OU (Prod)")]):
        node(d, f"ou{i}", x, 170, "org-ou", lab, size=40, w=110)
        d.edge("root", f"ou{i}")
    for i, (x, lab) in enumerate([(330, "OU (HR)"), (450, "OU (Finance)")]):
        node(d, f"sub{i}", x, 252, "org-ou", lab, size=36, w=100)
        d.edge("ou1", f"sub{i}")
    for i, x in enumerate([50, 130, 210]):
        node(d, f"acc{i}", x, 252, "org-account", "Member\naccount", size=36, w=80, lsize=9)
        d.edge("ou0", f"acc{i}")
    d.edge("mgmt", "root", dashed=True)
    d.text("mx", 40, 336, 530, 36, "Up to 5 levels of OUs below the root (docs).\nMember accounts can only be part of one organization at a time.", size=9, align="left")
    d.group("bill", 600, 46, 340, 330, "What you get", "aws-gen", aws=True, size=12)
    items = [("aws-backup" if False else "org-mgmt-account", "Consolidated billing: the management\naccount pays for all members"),
             ("cw-metrics", "Aggregated usage → volume discounts\n(EC2, S3…)"),
             ("ec2-instances", "Shared Reserved Instances and Savings\nPlans discounts (can be turned off\nper account)"),
             ("cli", "API to automate account creation\n(create member accounts from the\nmanagement account)"),
             ("iam-role", "Cross-account roles for admin;\ncentral CloudTrail / CloudWatch Logs")]
    for i, (ic, lab) in enumerate(items):
        row(d, f"b{i}", 608, 80 + i * 58, 326, ic, lab, h=54, isize=30, size=9)
    d.group("ex", 20, 388, 920, 100, "OU examples (course)", "aws-gen", aws=True, size=12)
    exs = [("Business unit", "Sales OU, Retail OU, Finance OU\n(each with its accounts)"),
           ("Environment lifecycle", "Prod OU, Dev OU, Test OU"),
           ("Project-based", "Project 1 OU, Project 2 OU,\nProject 3 OU")]
    for i, (t, b) in enumerate(exs):
        d.box(f"e{i}", 34 + i * 302, 420, 290, 58, f"{t}\n{b}", "card", size=9, auto_icon=False)
        square(d, f"e{i}")
    d.box("tip", 20, 498, 920, 48, "Why many accounts instead of one account with many VPCs: blast radius, separate limits and billing, clean security boundary.\n"
          "Advantages: tagging standards for billing, CloudTrail on all accounts → central S3 account, CloudWatch Logs → central logging account.", "exam", size=10, align="left")
    return d


def idn_scp():
    d = Diagram("idn-03-scp-hierarchy", 960, 640, "SCP hierarchy: an action must be allowed at every level, a Deny anywhere wins")
    d.group("tree", 20, 46, 600, 440, "Organization (course example)", "aws-mgmt", aws=True, icon="organizations", size=12)
    def acct(id, x, y, ic, lab, scp, w=150):
        node(d, id, x, y, ic, lab, size=36, w=w, lsize=9)
        if scp:
            d.text(f"{id}-s", x - 40, y + 60, 120, 28, scp, size=8, italic=True)
    acct("root", 280, 76, "org-ou", "OU (Root)", "")
    d.text("root-s", 330, 80, 150, 30, "FullAWSAccess", size=8, italic=True, align="left")
    acct("mgmt", 470, 140, "org-mgmt-account", "Management account", "")
    d.text("mgmt-s", 420, 200, 180, 30, "Deny Athena attached,\nbut no SCP applies here", size=8, italic=True)
    acct("sand", 140, 160, "org-ou", "OU (Sandbox)", "")
    d.text("sand-s", 40, 160, 100, 40, "FullAWSAccess\n+ Deny S3", size=8, italic=True, align="left")
    acct("work", 330, 220, "org-ou", "OU (Workloads)", "")
    d.text("work-s", 380, 240, 110, 20, "FullAWSAccess", size=8, italic=True, align="left")
    acct("a", 60, 270, "org-account", "Account A", "")
    d.text("a-s", 30, 330, 120, 30, "FullAWSAccess\n+ Deny EC2", size=8, italic=True)
    acct("b", 150, 270, "org-account", "Account B", "")
    acct("c", 230, 270, "org-account", "Account C", "")
    d.text("bc-s", 150, 330, 140, 20, "FullAWSAccess", size=8, italic=True)
    acct("test", 300, 310, "org-ou", "OU (Test)", "")
    d.text("test-s", 250, 370, 130, 20, "Allow EC2 (only)", size=8, italic=True)
    acct("prod", 470, 310, "org-ou", "OU (Prod)", "")
    d.text("prod-s", 420, 370, 130, 20, "FullAWSAccess", size=8, italic=True)
    acct("dd", 300, 400, "org-account", "Account D", "")
    acct("e", 440, 400, "org-account", "Account E", "")
    acct("f", 520, 400, "org-account", "Account F", "")
    for s, t in [("root", "sand"), ("root", "work"), ("root", "mgmt"), ("sand", "a"), ("sand", "b"), ("sand", "c"),
                 ("work", "test"), ("work", "prod"), ("test", "dd"), ("prod", "e"), ("prod", "f")]:
        d.edge(s, t)
    d.group("res", 640, 46, 300, 440, "Result", "aws-security", aws=True, size=12)
    res = [("green", "Management account: can do anything\n(no SCP applies)"),
           ("yellow", "Account A: anything EXCEPT S3 (explicit\nDeny from Sandbox OU) and EXCEPT EC2\n(explicit Deny)"),
           ("yellow", "Account B and C: anything EXCEPT S3\n(explicit Deny from Sandbox OU)"),
           ("yellow", "Account D: can access EC2 only\n(Test OU allows only EC2)"),
           ("green", "Prod OU, Account E and F: can do\nanything")]
    for i, (c, t) in enumerate(res):
        d.box(f"r{i}", 652, 82 + i * 78, 276, 70, t, c, size=9, align="left", auto_icon=False, bold_first=False)
    d.box("tip", 20, 498, 920, 128, "Rules (docs, checked 5 Dec 2026)\n"
          "• Allow: an explicit Allow at EVERY level from the root through each OU in the direct path to the account\n  (FullAWSAccess is attached to every root, OU and account by default).\n"
          "• Deny: an SCP Deny at any level applies to all OUs and accounts below it.   • SCPs never grant permissions: users / roles still need IAM policies.\n"
          "• Not affected: users and roles in the management account, service-linked roles.   • Affected: every user and role in member accounts, INCLUDING the root user.\n"
          "• Strategies: deny list (keep FullAWSAccess, add Deny SCPs) or allow list (remove FullAWSAccess, allow only listed services).\n• Max 10 SCPs per root / OU / account.",
          "exam", size=10, align="left")
    return d


def idn_tag_policies():
    d = Diagram("idn-04-tag-policies", 960, 434, "AWS Organizations tag policies: standard tag keys and values across accounts")
    d.group("pol", 20, 46, 300, 250, "Tag policy (root / OU / account)", "aws-mgmt", aws=True, icon="organizations", size=11)
    d.box("json", 34, 84, 272, 200, "{ \"tags\": {\n   \"costcenter\": {\n     \"tag_key\": {\"@@assign\": \"CostCenter\"},\n"
          "     \"tag_value\": {\"@@assign\": [\"100\", \"200\"]},\n     \"enforced_for\": {\"@@assign\":\n        [\"ec2:instance\"]}\n   }\n} }\n\nkey capitalisation + allowed values\n+ (optional) enforcement",
          "card", size=9, align="left", auto_icon=False, bold_first=False)
    square(d, "json")
    d.group("eff", 340, 46, 600, 250, "What it does", "aws-gen", aws=True, size=12)
    eff = [("finding", "Ensure consistent tags, audit tagged resources, keep proper resource categorization"),
           ("iam-policy", "enforced_for: prevent non-compliant tagging operations on the listed services / resources"),
           ("ec2-instance", "No effect on resources WITHOUT tags (creating an untagged resource is not blocked)"),
           ("document", "Compliance report of tagged / non-compliant resources (Resource Groups; org-wide from management account)"),
           ("eventbridge", "Course: use EventBridge to monitor non-compliant tags"),
           ("cw-metrics", "Helps cost allocation tags and attribute-based access control (ABAC)")]
    for i, (ic, lab) in enumerate(eff):
        row(d, f"e{i}", 348, 80 + i * 35, 586, ic, lab, h=33, isize=26, size=9)
    d.box("tip", 20, 308, 920, 112, "Docs newer than the course\n"
          "• Two modes: basic compliance rules (enforced_for) and \"required tag key\" reporting (report_required_tag_for),\n  enforced in IaC (CloudFormation, Terraform, Pulumi).\n"
          "• Wildcard * allowed once in a tag value (\"*@example.com\"); ALL_SUPPORTED for a service's resource types (ec2:ALL_SUPPORTED).\n"
          "• Need to BLOCK creation without a tag? Use an SCP with aws:RequestTag / aws:TagKeys conditions; tag policies alone can't.",
          "exam", size=10, align="left")
    return d


def idn_conditions():
    d = Diagram("idn-05-iam-conditions", 960, 470, "IAM condition keys the exam uses (policy JSON → Condition block)")
    keys = [("internet", "aws:SourceIp", "Restrict the client IP the API\ncalls come from. Public IPs only;\nnot set for calls through a VPC\nendpoint (use aws:VpcSourceIp)", "IpAddress / NotIpAddress"),
            ("region", "aws:RequestedRegion", "Restrict the Region the API calls\nare made to (e.g. deny everything\noutside eu-west-1 and us-east-1)", "StringEquals / StringNotEquals"),
            ("ec2-instance", "ec2:ResourceTag/<key>", "Restrict based on the tags of the\nEC2 resource (Project =\nDataAnalytics, Department = Data)", "StringEquals"),
            ("iam-mfa", "aws:MultiFactorAuthPresent", "Force MFA: was MFA used to\nvalidate the temporary credentials\nof the request?", "Bool / BoolIfExists"),
            ("organizations", "aws:PrincipalOrgID", "In resource policies: only\nprincipals from accounts in my\norganization (o-xxxxxxxxxx)\nmay access", "StringEquals")]
    for i, (ic, k, t, op) in enumerate(keys):
        x = 20 + i * 186
        d.group(f"g{i}", x, 46, 180, 250, k, "aws-security", aws=True, size=10)
        node(d, f"i{i}", x + 68, 82, ic if ic != "region" else "globe", "", size=44)
        d.text(f"t{i}", x + 6, 136, 168, 90, t, size=9, align="left", valign="top")
        d.box(f"o{i}", x + 8, 238, 164, 44, f"operator:\n{op}", "card", size=9, auto_icon=False, bold_first=False)
        square(d, f"o{i}")
    d.box("s3", 20, 308, 920, 64, "IAM for S3 (course): s3:ListBucket applies to arn:aws:s3:::test (bucket-level permission);\n"
          "s3:GetObject, s3:PutObject, s3:DeleteObject apply to arn:aws:s3:::test/* (object-level permission). Wrong ARN = AccessDenied.",
          "card", size=10, align="left", icon="s3", icon_size=30)
    d.box("tip", 20, 384, 920, 72, "Correction to your notes: the operator is NotIpAddress, not \"NoIpAddress\" (IAM has only IpAddress and NotIpAddress).\n"
          "Deny + NotIpAddress = \"deny everything unless the call comes from these ranges\". Careful: a Deny on aws:SourceIp can also block AWS services\n"
          "calling on your behalf (docs). Negative operator + Deny = double negative: read it slowly.", "exam", size=10, align="left")
    return d


def idn_roles_vs_rbp():
    d = Diagram("idn-06-roles-vs-resource-policies", 960, 576, "Cross account: assume a role (proxy) or use a resource-based policy")
    d.group("r", 20, 46, 450, 200, "Option 1: role as a proxy", "aws-security", aws=True, icon="iam-role", size=12)
    node(d, "u1", 50, 96, "user", "User\nAccount A", size=40, w=90)
    node(d, "role", 200, 96, "iam-role", "Role\nAccount B", size=40, w=90)
    node(d, "s31", 360, 96, "s3", "Amazon S3\nAccount B", size=40, w=90)
    d.edge("u1", "role", "sts:AssumeRole"); d.edge("role", "s31")
    d.text("r1", 34, 180, 430, 60, "When you assume a role (user, application or service), you GIVE UP your original\npermissions and take the permissions of the role. Can't read Account A's\nDynamoDB and write Account B's S3 in the same session.", size=9, align="left", valign="top")
    d.group("p", 490, 46, 450, 200, "Option 2: resource-based policy", "aws-storage", aws=True, icon="s3", size=12)
    node(d, "u2", 530, 96, "user", "User\nAccount A", size=40, w=90)
    node(d, "pol", 680, 96, "iam-policy", "S3 bucket policy\n(Principal = Account A)", size=40, w=140)
    node(d, "s32", 840, 96, "s3", "Amazon S3\nAccount B", size=40, w=90)
    d.edge("u2", "pol"); d.edge("pol", "s32")
    d.text("p1", 504, 180, 430, 60, "The principal does NOT give up its permissions: it keeps Account A access\n(scan DynamoDB in A) and writes into the bucket in B. Supported by S3 buckets,\nSNS topics, SQS queues, Lambda, KMS keys, etc.", size=9, align="left", valign="top")
    d.group("eb", 20, 258, 920, 200, "Amazon EventBridge: security (a rule needs permission on its target)", "aws-appint", aws=True, icon="eventbridge", size=12)
    node(d, "e1", 50, 296, "eventbridge-rule", "EventBridge\nrule", size=40, w=90)
    node(d, "l1", 220, 296, "lambda", "Lambda with resource-based\npolicy: allow EventBridge", size=40, w=170)
    d.edge("e1", "l1")
    node(d, "e2", 50, 380, "eventbridge-rule", "EventBridge\nrule", size=40, w=90)
    node(d, "r2", 170, 380, "iam-role", "IAM role", size=36, w=80)
    node(d, "a2", 290, 380, "ec2-autoscaling", "EC2 Auto Scaling", size=40, w=120)
    d.edge("e2", "r2"); d.edge("r2", "a2")
    d.text("ebt", 440, 290, 490, 160, "Course:\n• Resource-based policy: Lambda, SNS, SQS, S3 buckets, API Gateway…\n• IAM role: EC2 Auto Scaling, Systems Manager Run Command, ECS task…\n\n"
           "Docs (5 Dec 2026):\n• Resource-based policy only: CloudWatch Logs.\n• Either a role or a resource-based policy: Lambda, SNS, SQS, API Gateway\n  (resource policy needed only when no role is set on the target).\n"
           "• IAM role: Kinesis Data Streams, Step Functions, ECS tasks, SSM Run Command,\n  API destinations; event bus in another account = role + bus policy.", size=9, align="left", valign="top")
    d.box("tip", 20, 470, 920, 90, "Exam\n• \"User must keep access to account A while writing to account B\" → resource-based policy (bucket / topic / queue policy).\n"
          "• Service without resource policies (most) → cross-account role.\n• A cross-account request is allowed only if the identity policy in A AND the resource policy in B allow it.",
          "exam", size=10, align="left")
    return d


def idn_boundaries():
    d = Diagram("idn-07-permission-boundaries", 960, 500, "IAM permissions boundaries: the maximum a user or role can get")
    d.group("ex", 20, 46, 920, 150, "Course example: boundary + identity policy = intersection", "aws-security", aws=True, icon="iam", size=12)
    d.box("b", 40, 86, 260, 92, "IAM permissions boundary\n(managed policy)\nAllow s3:*, cloudwatch:*, ec2:*", "card", size=10, auto_icon=False, icon="iam-permissions", icon_size=28)
    d.text("plus", 300, 110, 40, 40, "+", size=22, bold=True)
    d.box("i", 340, 86, 260, 92, "IAM permissions through an\nIAM policy\nAllow iam:CreateUser", "card", size=10, auto_icon=False, icon="iam-policy", icon_size=28)
    d.text("eq", 600, 110, 40, 40, "=", size=22, bold=True)
    d.box("n", 640, 86, 280, 92, "No permissions\n(CreateUser is not inside the boundary;\nthe boundary alone grants nothing)", "red", size=10, auto_icon=False)
    square(d, "b", "i", "n")
    d.group("ven", 20, 208, 450, 200, "With Organizations SCP", "aws-mgmt", aws=True, icon="organizations", size=12)
    d.box("v1", 40, 246, 410, 40, "Organizations SCP (account / OU)", "aws-mgmt", size=10, auto_icon=False)
    d.box("v2", 40, 292, 410, 40, "Permissions boundary (user / role)", "aws-security", size=10, auto_icon=False)
    d.box("v3", 40, 338, 410, 40, "Identity-based policy (user / role)", "card", size=10, auto_icon=False)
    d.text("v4", 40, 380, 410, 24, "Effective = intersection of all three (an explicit Deny in any wins)", size=9, bold=True)
    square(d, "v1", "v2", "v3")
    d.group("uc", 490, 208, 450, 200, "Use cases", "aws-gen", aws=True, size=12)
    d.text("uct", 504, 242, 430, 160, "• Delegate to non-administrators within their boundaries,\n  for example let them create new IAM users\n"
           "• Developers self-assign policies and manage their own\n  permissions, but can't \"escalate\" (make themselves admin)\n"
           "• Restrict ONE specific user or role (instead of a whole\n  account with Organizations & SCP)\n• Supported for users and roles (NOT groups)", size=10, align="left", valign="top")
    d.box("tip", 20, 420, 920, 66, "Docs: boundary = AWS managed or customer managed policy. A resource-based policy that names the IAM USER ARN is not limited by the boundary;\n"
          "one that names the ROLE ARN is limited (a role session ARN is not). Exam: \"limit the maximum permissions a developer can give to roles they create\" →\n"
          "permissions boundary (require it with the iam:PermissionsBoundary condition on iam:CreateRole).", "exam", size=10, align="left")
    return d


def idn_evaluation():
    d = Diagram("idn-08-policy-evaluation", 960, 560, "IAM policy evaluation logic (single account) and the SQS example")
    steps = [("Explicit Deny in ANY policy?", "DENY"), ("RCP allows? (resource in member account)", "implicit deny"),
             ("SCP allows? (principal in member account)", "implicit deny"), ("Resource-based policy allows?", "ALLOW (*)"),
             ("Identity-based policy allows?", "implicit deny"), ("Permissions boundary allows?", "implicit deny"),
             ("Session policy allows?", "implicit deny")]
    d.group("flow", 20, 46, 470, 430, "Order in the docs (default = implicit deny)", "aws-security", aws=True, icon="iam", size=12)
    for i, (q, out) in enumerate(steps):
        y = 82 + i * 52
        d.box(f"q{i}", 34, y, 290, 40, q, "card", size=9, auto_icon=False, bold_first=False)
        d.box(f"a{i}", 360, y, 116, 40, ("yes → " if i in (0, 3) else "no → ") + out, "red" if i != 3 else "green", size=9, auto_icon=False, bold_first=False)
        square(d, f"q{i}", f"a{i}")
        d.edge(f"q{i}", f"a{i}")
        if i:
            d.edge(f"q{i-1}", f"q{i}")
    d.text("fn", 34, 448, 450, 26, "End of the chain with an Allow → ALLOW.  (*) same-account nuances in the docs.", size=8, italic=True, align="left")
    d.group("ex", 510, 46, 430, 430, "Course example policy", "aws-appint", aws=True, icon="sqs", size=12)
    d.box("json", 524, 82, 402, 170, "{ \"Version\": \"2012-10-17\",\n  \"Statement\": [\n    { \"Action\": \"sqs:*\", \"Effect\": \"Deny\", \"Resource\": \"*\" },\n"
          "    { \"Action\": [\"sqs:DeleteQueue\"], \"Effect\": \"Allow\",\n      \"Resource\": \"*\" }\n  ]\n}\n\nStatement 1 denies every SQS action; statement 2 allows one.",
          "card", size=10, align="left", auto_icon=False, bold_first=False)
    res = [("red", "sqs:CreateQueue → DENY\n(explicit Deny: sqs:* matches)"),
           ("red", "sqs:DeleteQueue → DENY\n(explicit Deny beats the Allow)"),
           ("yellow", "ec2:DescribeInstances → DENY, but IMPLICIT\n(nothing allows it; the Deny is only sqs:*)")]
    for i, (c, t) in enumerate(res):
        d.box(f"r{i}", 524, 264 + i * 68, 402, 60, t, c, size=10, align="left", auto_icon=False, bold_first=False)
    square(d, "json")
    d.box("tip", 20, 488, 920, 58, "Cross-account: the identity policy in account A AND the resource-based policy in account B must both allow.\n"
          "Explicit Deny always wins; SCP / RCP / boundary / session policies only limit, they never grant.  Full single-account flow: sheet 01 section 5.",
          "exam", size=10, align="left")
    return d


def idn_identity_center():
    d = Diagram("idn-09-iam-identity-center", 960, 640, "AWS IAM Identity Center (successor to AWS Single Sign-On): one login for all accounts and apps")
    d.group("src", 20, 46, 250, 250, "Identity source (one at a time)", "aws-gen", aws=True, size=11)
    for i, (ic, lab) in enumerate([("identity-center", "Built-in identity store\n(Identity Center directory)"),
                                   ("managed-ms-ad", "Active Directory: AWS Managed\nMicrosoft AD or self-managed\n(AD Connector / two-way trust)"),
                                   ("users", "External IdP over SAML 2.0\n(+ SCIM): Okta, OneLogin,\nMicrosoft Entra ID…")]):
        row(d, f"s{i}", 28, 82 + i * 70, 236, ic, lab, h=64, isize=30, size=9)
    d.group("ic", 290, 46, 300, 250, "AWS IAM Identity Center", "aws-security", aws=True, icon="identity-center", size=12)
    node(d, "br", 320, 88, "client", "Browser: user portal\n(login)", size=40, w=130)
    node(d, "ps", 470, 88, "iam-permissions", "Permission sets", size=40, w=110)
    d.text("ict", 302, 170, 280, 120, "Organization instance in the management\naccount (recommended); account instance\nis one account + one Region only.\n"
           "Permission set = template of one or more\nIAM policies; Identity Center creates a\nmatching IAM role in each assigned account.", size=9, align="left", valign="top")
    d.group("dst", 610, 46, 330, 250, "Single sign-on to", "aws-compute", aws=True, size=12)
    for i, (ic, lab) in enumerate([("organizations", "AWS accounts in AWS Organizations"),
                                   ("generic-app", "Business cloud apps (Salesforce, Box,\nMicrosoft 365…)"),
                                   ("document", "Custom SAML 2.0-enabled apps"),
                                   ("ec2-instance", "EC2 Windows instances (course)")]):
        row(d, f"d{i}", 618, 82 + i * 52, 316, ic, lab, h=46, isize=30, size=9)
    d.edge("s0", "br"); d.edge("ps", "d0")
    d.group("ma", 20, 308, 600, 190, "Multi-account permissions (course example)", "aws-mgmt", aws=True, icon="organizations", size=12)
    node(d, "dev", 50, 346, "org-ou", "OU (Development)\nDev A, Dev B", size=36, w=130)
    node(d, "prd", 200, 346, "org-ou", "OU (Production)\nProd A, Prod B", size=36, w=130)
    node(d, "grp", 360, 346, "users", "Group (Developers)\nBob, Alice", size=40, w=140)
    d.box("p1", 500, 336, 110, 40, "Permission set\nFullAccess", "card", size=9, auto_icon=False, bold_first=False)
    d.box("p2", 500, 386, 110, 40, "Permission set\nReadOnlyAccess", "card", size=9, auto_icon=False, bold_first=False)
    square(d, "p1", "p2")
    d.edge("grp", "p1"); d.edge("grp", "p2")
    d.text("mat", 34, 436, 580, 56, "Assign group + permission set + account: Developers get FullAccess in Dev accounts and ReadOnlyAccess\nin Prod accounts. Application assignments: SSO to SAML 2.0 business apps (provide the required URLs,\ncertificates and metadata).", size=9, align="left", valign="top")
    d.group("abac", 640, 308, 300, 190, "Attribute-based access control (ABAC)", "aws-security", aws=True, size=11)
    d.text("abt", 652, 340, 282, 150, "• Fine-grained permissions from user\n  attributes in the Identity Center store\n  (course: cost center, title, locale; docs:\n  department, team)\n"
           "• Sent as session tags → aws:PrincipalTag\n  in the permission set's policy\n• Define permissions once, change access\n  by changing the attributes", size=9, align="left", valign="top")
    d.box("tip", 20, 510, 920, 116, "Exam / docs\n"
          "• AWS Single Sign-On was renamed AWS IAM Identity Center on 26 July 2022.  AWS recommends Identity Center for human (workforce) access to many accounts.\n"
          "• \"Employees log in once with their corporate AD / Okta and get roles in 40 accounts\" → IAM Identity Center + permission sets.\n"
          "• Simple AD is NOT supported as an Identity Center identity source.  Changing the identity source can remove user / group assignments.\n"
          "• Organization instance can be replicated to more Regions (newer); IAM users per account are the legacy pattern.", "exam", size=10, align="left")
    return d


def idn_directory():
    d = Diagram("idn-10-directory-services", 960, 614, "Microsoft Active Directory and AWS Directory Service")
    d.group("ad", 20, 46, 300, 230, "What is Microsoft Active Directory (AD)?", "aws-gen", aws=True, size=11)
    node(d, "dc", 130, 80, "server", "Domain Controller", size=40, w=140)
    d.text("adt", 32, 140, 280, 132, "• Found on any Windows Server with AD\n  Domain Services\n• Database of objects: user accounts,\n  computers, printers, file shares,\n"
           "  security groups\n• Centralized security management: create\n  accounts, assign permissions\n• Objects in trees; a group of trees = forest", size=9, align="left", valign="top")
    cols = [("managed-ms-ad", "AWS Managed Microsoft AD", "• Your own (real Microsoft) AD\n  in AWS, manage users locally\n• Supports MFA\n• \"Trust\" connections with your\n  on-premises AD\n• Users can be in either AD", "green"),
            ("ad-connector", "AD Connector", "• Directory gateway (proxy) that\n  redirects to on-premises AD\n• Supports MFA (your RADIUS MFA)\n• Users are managed on the\n  on-premises AD; nothing cached\n  in the cloud", "blue"),
            ("simple-ad", "Simple AD", "• AD-compatible managed directory\n  on AWS (Samba 4)\n• Cannot be joined with\n  on-premises AD (no trusts), no MFA\n• Small ≤ 500 / Large ≤ 5,000\n  users\n• NO LONGER open to new customers", "red")]
    for i, (ic, t, b, c) in enumerate(cols):
        x = 340 + i * 202
        d.group(f"c{i}", x, 46, 196, 230, t, "aws-security", aws=True, size=10)
        node(d, f"ci{i}", x + 76, 78, ic, "", size=44)
        d.box(f"cb{i}", x + 6, 130, 184, 138, b, c, size=9, align="left", auto_icon=False, bold_first=False)
        square(d, f"cb{i}")
    d.group("setup", 20, 288, 920, 190, "IAM Identity Center: Active Directory setup", "aws-security", aws=True, icon="identity-center", size=12)
    node(d, "ic1", 50, 330, "identity-center", "IAM Identity\nCenter", size=40, w=100)
    node(d, "m1", 230, 330, "managed-ms-ad", "AWS Managed\nMicrosoft AD", size=40, w=110)
    d.edge("ic1", "m1", "connect")
    d.text("s1", 40, 400, 330, 70, "1. Connect to AWS Managed Microsoft AD\n   (Directory Service): integration is out of the box.", size=9, align="left", valign="top")
    node(d, "ic2", 420, 380, "identity-center", "IAM Identity\nCenter", size=40, w=100)
    node(d, "m2", 600, 330, "managed-ms-ad", "AWS Managed\nMicrosoft AD", size=40, w=110)
    node(d, "adc2", 600, 410, "ad-connector", "AD Connector", size=36, w=110)
    node(d, "op", 820, 370, "corp-dc", "Self-managed\n(on-prem) AD", size=40, w=110)
    d.edge("ic2", "m2", "connect"); d.edge("ic2", "adc2", "connect")
    d.edge("m2", "op", "two-way trust", both=True); d.edge("adc2", "op", "proxy")
    d.text("s2", 380, 300, 300, 26, "2. Connect to a self-managed directory:", size=9, bold=True, align="left")
    d.box("tip", 20, 490, 920, 110, "Exam keywords\n"
          "• \"Run AD-aware apps / EC2 domain join in AWS, trust with on-prem AD, MFA\" → AWS Managed Microsoft AD.\n"
          "• \"Use existing on-prem AD users, no directory data in the cloud\" → AD Connector.\n• \"Small, cheap, standalone AD-compatible, no on-prem\" → Simple AD (course answer).\n"
          "• Docs: Simple AD is no longer open to new customers → AWS points to AWS Managed Microsoft AD or AD Connector.", "exam", size=10, align="left")
    return d


def idn_control_tower():
    d = Diagram("idn-11-control-tower", 960, 572, "AWS Control Tower: landing zone + controls (formerly guardrails) on top of AWS Organizations")
    d.group("ct", 20, 46, 400, 230, "AWS Control Tower", "aws-mgmt", aws=True, icon="control-tower", size=12)
    d.text("ctt", 32, 80, 380, 192, "• Easy way to set up and govern a secure and compliant\n  multi-account AWS environment (landing zone), based\n  on best practices\n"
           "• Uses AWS Organizations to create accounts\n  (Account Factory = account template)\nBenefits:\n• Automate the set-up of your environment in a few clicks\n"
           "• Automate ongoing policy management using controls\n• Detect policy violations and remediate them\n• Monitor compliance through an interactive dashboard", size=9, align="left", valign="top")
    d.group("ctl", 440, 46, 500, 230, "Controls (\"guardrails\"): ongoing governance", "aws-security", aws=True, size=12)
    beh = [("organizations", "Preventive: SCPs (and RCPs) → stop the action\n(e.g. restrict Regions across all your accounts)"),
           ("config", "Detective: AWS Config rules → find non-compliance\n(e.g. identify untagged resources)"),
           ("cloudformation", "Proactive (newer): CloudFormation hooks → check\nresources BEFORE they are provisioned"),
           ("document", "Guidance: mandatory (always on, can't change),\nstrongly recommended, elective")]
    for i, (ic, lab) in enumerate(beh):
        row(d, f"b{i}", 448, 80 + i * 48, 486, ic, lab, h=44, isize=30, size=9)
    d.group("flow", 20, 288, 920, 172, "Detective control example (course)", "aws-gen", aws=True, size=12)
    nodes = [("org-account", "Member\naccounts"), ("config", "AWS Config: monitor\nuntagged resources"), ("control-tower", "Control Tower\ncontrol (detective)"),
             ("sns", "SNS"), ("user", "Admin"), ("lambda", "Lambda: remediate\n(add tags)")]
    pos = [(50, 350), (190, 350), (360, 350), (530, 350), (760, 316), (760, 392)]
    for i, ((ic, lab), (x, y)) in enumerate(zip(nodes, pos)):
        node(d, f"f{i}", x, y, ic, lab, size=40, w=130, lsize=9)
    d.edge("f0", "f1"); d.edge("f1", "f2", "trigger\n(NON_COMPLIANT)"); d.edge("f2", "f3", "notify"); d.edge("f3", "f4", "notify"); d.edge("f3", "f5", "invoke")
    d.box("tip", 20, 472, 920, 86, "Correction / docs (5 Dec 2026)\n"
          "• Control Tower is moving from \"guardrails\" to \"controls\" (same meaning); exam questions may use either word.\n"
          "• Three behaviours: preventive (SCPs + RCPs), detective (Config rules), proactive (CloudFormation hooks). Your notes had only two.\n"
          "• Exam: \"set up a new multi-account environment with best practices, account vending, guardrails\" → Control Tower (not Organizations alone).", "exam", size=10, align="left")
    return d


IDENTITY = [idn_landscape, idn_organizations, idn_scp, idn_tag_policies, idn_conditions, idn_roles_vs_rbp, idn_boundaries,
            idn_evaluation, idn_identity_center, idn_directory, idn_control_tower]


# ---- sheet 20: Security & Encryption ----------------------------------------------------------------------

def sec_landscape():
    d = Diagram("sec-01-encryption-landscape", 960, 560, "Security & Encryption: three places to encrypt, and which service does what")
    cols = [
        ("padlock", "1) Encryption in flight (TLS / SSL)", "aws-security",
         [("client", "Client encrypts before sending"), ("internet", "HTTPS over the network"), ("server", "Server decrypts after receiving")],
         "TLS certificates (ACM) give HTTPS.\nNo man-in-the-middle (MITM) can read\nor change the data."),
        ("kms", "2) Server-side encryption at rest", "aws-security",
         [("server", "Server receives the data"), ("kms-data-key", "Encrypts it with a data key"), ("s3-bucket", "Stores it encrypted")],
         "Decrypted before being sent back.\nThe keys must be managed somewhere\n(KMS) and the server needs access."),
        ("encrypted-data", "3) Client-side encryption", "aws-security",
         [("client", "Client encrypts the data"), ("s3-bucket", "Server stores it, can't decrypt"), ("users", "Receiving client decrypts")],
         "The server should not be able to decrypt.\nCould leverage envelope encryption\n(AWS Encryption SDK)."),
    ]
    for i, (ic, title, p, steps, foot) in enumerate(cols):
        x = 20 + i * 310
        d.group(f"g{i}", x, 46, 300, 250, title, p, aws=True, icon=ic, size=11)
        for j, (sic, lab) in enumerate(steps):
            row(d, f"s{i}{j}", x + 10, 80 + j * 46, 280, sic, lab, h=42, isize=30, size=10)
        d.text(f"f{i}", x + 12, 222, 280, 66, foot, size=9, align="left", valign="top")
    d.group("svc", 20, 308, 920, 150, "The services in this section", "aws-gen", aws=True, size=12)
    svcs = [("kms", "KMS\nkeys"), ("cloudhsm", "CloudHSM\nown HSM"), ("parameter-store", "SSM Parameter\nStore"), ("secrets-manager", "Secrets\nManager"),
            ("cert-manager", "ACM\nTLS certs"), ("waf", "WAF\nLayer 7"), ("shield", "Shield\nDDoS"), ("firewall-manager", "Firewall\nManager"),
            ("guardduty", "GuardDuty\nthreats"), ("inspector", "Inspector\nCVEs"), ("macie", "Macie\nPII in S3")]
    for i, (ic, lab) in enumerate(svcs):
        node(d, f"v{i}", 44 + i * 82, 346, ic, lab, size=40, w=84, lsize=9)
    d.box("tip", 20, 470, 920, 76, "Exam one-liners\n"
          "• \"Encryption\" → most likely KMS.   • \"Single-tenant HSM, you manage keys\" → CloudHSM.   • \"Rotate DB passwords\" → Secrets Manager.   • \"HTTPS on ALB\" → ACM.\n"
          "• \"SQL injection / XSS / rate limit\" → WAF.   • \"DDoS + response team\" → Shield Advanced.   • \"Same rules in every account\" → Firewall Manager.\n"
          "• \"Threat detection from logs\" → GuardDuty.   • \"CVE scan of EC2 / ECR / Lambda\" → Inspector.   • \"Find PII in S3\" → Macie.", "exam", size=10, align="left")
    return d


def sec_kms_keys():
    d = Diagram("sec-02-kms-key-types", 960, 600, "AWS KMS: key types, who manages them, price and rotation (docs, 7 Dec 2026)")
    d.group("sym", 20, 46, 455, 150, "Symmetric (AES-256)", "aws-security", aws=True, icon="kms", size=12)
    d.text("symt", 34, 80, 430, 110, "• ONE key encrypts and decrypts\n• AWS services integrated with KMS use symmetric keys\n"
           "• You never see the key unencrypted: call the KMS API to use it\n• Encrypt API takes up to 4 KB → bigger data: envelope\n  encryption (GenerateDataKey, encrypt locally)", size=10, align="left", valign="top")
    d.group("asym", 485, 46, 455, 150, "Asymmetric (RSA and ECC key pairs) + HMAC", "aws-security", aws=True, icon="kms-data-key", size=12)
    d.text("asymt", 499, 80, 430, 110, "• Public key (encrypt / verify) + private key (decrypt / sign)\n• Encrypt / decrypt OR sign / verify\n"
           "• Public key is downloadable; private key never leaves KMS\n• Use case: encryption outside AWS by users who can't call\n  the KMS API.  HMAC keys: generate / verify MACs", size=10, align="left", valign="top")
    hdr = ["Key type", "Example", "Monthly price", "Rotation"]
    rows = [("AWS owned key", "SSE-S3, SSE-SQS, SSE-DDB (default)", "free (you don't see it)", "managed by AWS"),
            ("AWS managed key", "aws/service-name: aws/rds, aws/ebs", "free storage; API calls charged", "automatic every year (can't change)"),
            ("Customer managed key", "created in KMS", "$1 / month (prorated hourly)\n+$1 for 1st and 2nd rotation, then capped", "OFF by default; enable: 90-2560 days\n(default 365) + on demand (max 10)"),
            ("Customer managed, imported", "your own key material (BYOK)", "$1 / month", "no automatic; on-demand rotation\n(newer) or manual via alias")]
    xs, ws = [20, 230, 470, 700], [210, 240, 230, 240]
    for c, (x, w) in enumerate(zip(xs, ws)):
        d.box(f"h{c}", x, 210, w, 30, hdr[c], "aws-security", size=10, bold=True, auto_icon=False, bold_first=False)
        square(d, f"h{c}")
    for r, cells in enumerate(rows):
        for c, (x, w) in enumerate(zip(xs, ws)):
            d.box(f"c{r}{c}", x, 240 + r * 50, w, 50, cells[c], "card", size=9, auto_icon=False, bold_first=False, bold=(c == 0))
            square(d, f"c{r}{c}")
    d.box("api", 20, 450, 920, 40, "+ API requests: $0.03 per 10,000 (symmetric); asymmetric costs more (example: $0.15 / 10,000 ECC sign).\n"
          "Free tier: 20,000 requests / month across all Regions (not asymmetric).", "yellow", size=10, align="left", auto_icon=False, bold_first=False)
    d.box("tip", 20, 502, 920, 84, "Remember\n"
          "• \"KMS Keys\" is the new name of \"KMS Customer Master Key (CMK)\".   • Fully integrated with IAM; every use is logged in CloudTrail.\n"
          "• Never store secrets in plaintext in code: encrypt them with the KMS API (SDK / CLI) and keep the ciphertext in code / env variables.\n"
          "• KMS keys are Regional. Automatic rotation is not possible for asymmetric, HMAC, imported or custom-key-store keys.", "exam", size=10, align="left")
    return d


def sec_kms_policies():
    d = Diagram("sec-03-kms-key-policies-snapshots", 960, 620, "KMS key policies and copying encrypted EBS snapshots (across Regions, across accounts)")
    d.group("pol", 20, 46, 400, 230, "KMS key policies", "aws-security", aws=True, icon="iam-policy", size=12)
    d.text("polt", 32, 80, 380, 192, "• Control access to KMS keys, \"similar\" to S3 bucket\n  policies.  Difference: without a key policy nobody\n  can use the key (every key has exactly one)\n"
           "Default key policy (if you give none):\n• Principal = account root (arn:...:root), kms:*\n  = the whole account; lets IAM policies grant access\n"
           "Custom key policy:\n• Define the users / roles that can use the key\n• Define who can administer the key\n• Useful for cross-account access", size=9, align="left", valign="top")
    d.group("reg", 440, 46, 500, 230, "Copy a snapshot across Regions", "aws-storage", aws=True, size=12)
    node(d, "v1", 470, 86, "ebs-volume", "EBS volume\nKMS key A", size=40, w=100)
    node(d, "s1", 610, 86, "ebs-snapshot", "Snapshot\nKMS key A", size=40, w=100)
    node(d, "s2", 760, 86, "ebs-snapshot", "Snapshot copy\nKMS key B", size=40, w=100)
    node(d, "v2", 880, 86, "ebs-volume", "Volume\nkey B", size=40, w=80)
    d.edge("v1", "s1"); d.edge("s1", "s2", "copy:\nKMS ReEncrypt\nwith key B"); d.edge("s2", "v2")
    d.text("regt", 452, 186, 480, 84, "Region eu-west-2 → Region ap-southeast-2.  KMS keys are\nRegional, so the copy must be re-encrypted with a key in the\n"
           "destination Region (key B: an AWS managed or customer\nmanaged key there).", size=9, align="left", valign="top")
    d.group("acc", 20, 288, 920, 200, "Copy a snapshot across accounts (course 5 steps)", "aws-security", aws=True, size=12)
    steps = [("ebs-snapshot", "1. Snapshot encrypted with\nYOUR customer managed key"), ("iam-policy", "2. Key policy allows the\ntarget account"),
             ("org-account", "3. Share the encrypted\nsnapshot"), ("kms", "4. Target: copy it, encrypt\nwith a key in ITS account"), ("ebs-volume", "5. Create a volume from\nthe copy")]
    for i, (ic, lab) in enumerate(steps):
        node(d, f"a{i}", 70 + i * 180, 324, ic, lab, size=40, w=160, lsize=9)
        if i:
            d.edge(f"a{i-1}", f"a{i}")
    d.text("acct", 34, 410, 900, 72, "Target role needs on the shared key (docs): kms:DescribeKey, kms:CreateGrant, kms:GenerateDataKey*, kms:ReEncrypt*, kms:Decrypt\n"
           "(+ GenerateDataKeyWithoutPlaintext).  Tip: limit CreateGrant with kms:GrantIsForAWSResource.\n"
           "AWS managed keys (aws/ebs) can't be used cross-account → you must share a snapshot encrypted with a CUSTOMER managed key.", size=9, align="left", valign="top")
    d.box("tip", 20, 500, 920, 106, "Exam\n"
          "• \"Share an encrypted AMI / snapshot with another account\" → re-encrypt with a customer managed key + key policy for the other account.\n"
          "• \"Cross-account access to a KMS key\" → key policy in the owner account AND an IAM policy in the other account.\n"
          "• Key policy missing the root statement → IAM policies alone can't give access to the key.\n"
          "• Unencrypted → encrypted: create a snapshot, copy it with encryption on, create a volume (course, sheet 05).", "exam", size=10, align="left")
    return d


def sec_mrk():
    d = Diagram("sec-04-kms-multi-region-keys", 960, 600, "KMS multi-Region keys: same key ID + key material in several Regions (primary + replicas)")
    d.group("pri", 20, 46, 300, 190, "us-east-1 (primary)", "aws-security", aws=True, icon="region", size=12)
    node(d, "p", 120, 86, "kms", "mrk-1234abcd...\nPRIMARY", size=48, w=150)
    regs = [("eu-west-2 (replica)", 340), ("ap-southeast-2 (replica)", 640)]
    for i, (r, x) in enumerate(regs):
        d.group(f"r{i}", x, 46, 290 if i == 0 else 300, 190, r, "aws-security", aws=True, icon="region", size=12)
        node(d, f"rk{i}", x + 100, 86, "kms", "mrk-1234abcd...\nREPLICA", size=48, w=150)
        d.edge("p" if i == 0 else "rk0", f"rk{i}", "replicate" if i == 0 else "")
    d.text("pt", 32, 170, 290, 60, "Encrypt in one Region, decrypt in another:\nno re-encrypt, no cross-Region API call.", size=9, align="left")
    d.box("same", 20, 250, 455, 136, "SAME in every Region\n• Key ID (mrk- prefix) and key material\n• Key spec / usage, origin\n"
          "• Automatic rotation: set on the PRIMARY, copied to replicas\n• Used interchangeably", "green", size=10, align="left", auto_icon=False)
    d.box("diff", 485, 250, 455, 136, "INDEPENDENT (managed separately)\n• Key policy, grants, aliases, tags\n• Enabled / disabled state\n"
          "• Not global: one primary + replicas you choose\n• Can't convert an existing single-Region key", "red", size=10, align="left", auto_icon=False)
    square(d, "same", "diff")
    d.group("uc", 20, 398, 920, 112, "Use cases", "aws-gen", aws=True, size=12)
    ucs = [("dynamodb", "Global client-side encryption on\nDynamoDB Global Tables"), ("aurora", "Global Aurora: encrypt fields\nclient-side (Encryption SDK)"),
           ("cloudformation", "Disaster recovery, active-active,\ndistributed signing (docs)")]
    for i, (ic, lab) in enumerate(ucs):
        row(d, f"u{i}", 30 + i * 305, 430, 295, ic, lab, h=54, isize=34, size=10)
    d.box("tip", 20, 520, 920, 66, "Docs: \"Multi-Region keys are not global\"; create one only when you plan to replicate it. For most needs a single-Region key is the best fit\n"
          "(data stays in one Region).  Exam: \"decrypt in another Region with low latency, same key\" → multi-Region key.", "exam", size=10, align="left")
    return d


def sec_client_side_global():
    d = Diagram("sec-05-client-side-global-tables-aurora", 960, 520, "Client-side encryption with multi-Region keys: DynamoDB Global Tables and Global Aurora")
    for i, (title, db, lib, extra) in enumerate([
            ("DynamoDB Global Tables", "dynamodb", "Amazon DynamoDB Encryption Client\n(now: AWS Database Encryption SDK)", "encrypt attribute (e.g. SSN)"),
            ("Global Aurora", "aurora", "AWS Encryption SDK", "encrypt column; even DB admins\ncan't read it")]):
        y = 46 + i * 220
        d.group(f"g{i}", 20, y, 920, 208, title, "aws-security", aws=True, size=12)
        node(d, f"c{i}", 50, y + 40, "client", "Client app\n(us-east-1)", size=40, w=110)
        node(d, f"k{i}", 210, y + 40, "kms", "MRK primary\n(us-east-1)", size=40, w=110)
        node(d, f"d{i}", 380, y + 40, db, "Table\n(us-east-1)", size=40, w=110)
        node(d, f"d2{i}", 560, y + 40, db, "Replica table\n(ap-southeast-2)", size=40, w=120)
        node(d, f"k2{i}", 730, y + 40, "kms", "MRK replica\n(ap-southeast-2)", size=40, w=120)
        node(d, f"c2{i}", 860, y + 40, "client", "Client app\n(ap-southeast-2)", size=40, w=110)
        d.edge(f"c{i}", f"k{i}", "1. encrypt"); d.edge(f"k{i}", f"d{i}", "2. put\nciphertext")
        d.edge(f"d{i}", f"d2{i}", "3. replication"); d.edge(f"k2{i}", f"d2{i}", "4. get"); d.edge(f"c2{i}", f"k2{i}", "5. decrypt\n(local)")
        d.text(f"t{i}", 34, y + 124, 890, 80, f"Library: {lib.replace(chr(10), ' ')} → {extra.replace(chr(10), ' ')} client-side.\n"
               "The client-side encrypted data is replicated as is to the other Region. Clients there call the LOCAL replica of the multi-Region key\n"
               "(low-latency API call) to decrypt client-side.  Specific fields are protected; only a client with access to the KMS key (course: \"API key\") can decrypt.", size=9, align="left", valign="top")
    d.box("tip", 20, 462, 920, 44, "Why multi-Region keys here: same key ID + material in both Regions → no cross-Region KMS call and no re-encryption when data is read in the other Region.",
          "exam", size=10, align="left", bold_first=False)
    return d


def sec_s3_replication():
    d = Diagram("sec-06-s3-replication-encryption", 960, 504, "S3 replication and encryption: what is replicated by default, what needs an opt-in")
    d.group("src", 20, 46, 300, 250, "Source bucket (Region A)", "aws-storage", aws=True, icon="s3", size=12)
    objs = [("green", "Unencrypted → replicated (default)"), ("green", "SSE-S3 → replicated (default)"),
            ("yellow", "SSE-C → replicated (new objects;\nexisting ones: Batch Replication)"), ("red", "SSE-KMS / DSSE-KMS → NOT\nreplicated until you opt in")]
    for i, (c, t) in enumerate(objs):
        d.box(f"o{i}", 32, 82 + i * 52, 276, 46, t, c, size=9, align="left", auto_icon=False, bold_first=False)
    d.group("cfg", 340, 46, 300, 250, "Opt-in for SSE-KMS", "aws-security", aws=True, icon="kms", size=12)
    d.text("cfgt", 352, 80, 282, 210, "1. Replication rule: SourceSelectionCriteria\n   → SseKmsEncryptedObjects = Enabled\n"
           "2. ReplicaKmsKeyID: the KMS key that encrypts\n   the replica (same Region as destination)\n3. Key policy of the target key allows the role\n"
           "4. IAM role: kms:Decrypt on the SOURCE key +\n   kms:Encrypt on the TARGET key\n\nKMS throttling (HTTP 503) when KMS requests\nexceed the quota → ask Service Quotas", size=9, align="left", valign="top")
    d.group("dst", 660, 46, 280, 250, "Destination bucket (Region B)", "aws-storage", aws=True, icon="s3", size=12)
    node(d, "role", 700, 90, "iam-role", "Replication role", size=40, w=110)
    node(d, "kb", 840, 90, "kms", "Target KMS key", size=40, w=100)
    node(d, "b2", 770, 190, "s3-bucket", "Replica objects", size=40, w=110)
    d.edge("role", "kb", "Encrypt"); d.edge("role", "b2")
    d.box("mrk", 20, 308, 920, 68, "Multi-Region KMS keys: S3 still treats them as independent keys (course): the object is decrypted and encrypted again.\n"
          "Docs: S3 encrypts each replica with the related multi-Region key in the destination Region (you still configure ReplicaKmsKeyID).", "yellow", size=10, align="left", auto_icon=False, bold_first=False)
    d.box("tip", 20, 388, 920, 100, "Exam and docs\n"
          "• Since 5 Jan 2023 every new upload is encrypted (SSE-S3 at least), so \"unencrypted\" objects are mostly older ones.\n"
          "• Unencrypted source objects take the destination bucket's default encryption; SSE-S3 / SSE-KMS / DSSE-KMS keep their own type.\n"
          "• AWS managed keys (aws/s3) can't be used cross-account → cross-account replication of SSE-KMS objects needs a customer managed key.\n"
          "• \"Replicated objects are SSE-KMS but don't show up\" → enable the SSE-KMS option + kms:Decrypt / kms:Encrypt on the role.\n"
          "• PutBucketReplication does not check that the KMS key is valid: a wrong key ARN fails later at replication time.", "exam", size=10, align="left")
    return d


def sec_ami_sharing():
    d = Diagram("sec-07-ami-sharing-kms", 960, 402, "Sharing an AMI encrypted with KMS with another account")
    d.group("a", 20, 46, 440, 230, "Source account (111111111111)", "aws-compute", aws=True, size=12)
    node(d, "ami", 60, 90, "ec2-ami", "AMI (snapshot encrypted\nwith KMS key A)", size=44, w=150)
    node(d, "ka", 300, 90, "kms", "KMS key A\n(customer managed)", size=44, w=140)
    d.text("at", 32, 176, 420, 96, "1. Modify the image attribute: add a LAUNCH PERMISSION\n   for the target AWS account\n"
           "2. Share KMS key A (key policy) with the target account /\n   IAM role used to launch", size=9, align="left", valign="top")
    d.group("b", 480, 46, 460, 230, "Target account (222222222222)", "aws-compute", aws=True, size=12)
    node(d, "role", 520, 90, "iam-role", "IAM role / user", size=44, w=130)
    node(d, "ec2", 680, 90, "ec2-instance", "EC2 instance", size=44, w=110)
    node(d, "kb", 830, 90, "kms", "KMS key B\n(optional)", size=44, w=110)
    d.edge("ami", "role", "launch permission", points=[(82, 78), (542, 78)]); d.edge("role", "ec2", "launch"); d.edge("ec2", "kb", "re-encrypt\nvolume", dashed=True)
    d.text("bt", 492, 176, 440, 96, "3. Role needs on key A: kms:DescribeKey, kms:ReEncrypt*,\n   kms:CreateGrant, kms:Decrypt (docs add GenerateDataKey*)\n"
           "4. When launching, optionally choose a NEW KMS key in its\n   own account to re-encrypt the volumes", size=9, align="left", valign="top")
    d.box("tip", 20, 288, 920, 100, "Exam and docs\n"
          "• An AMI encrypted with the AWS managed key (aws/ebs) can't be shared: copy it and re-encrypt with a customer managed key first.\n"
          "• Two permissions are needed: the AMI launch permission (EC2) AND KMS key access (key policy + IAM in the target).\n"
          "• Target can also COPY the shared AMI into its own account (and Region) with its own key, so it no longer depends on key A.\n"
          "• Same idea for EBS snapshots, RDS snapshots and DocumentDB / Neptune cluster snapshots: share the customer managed key with the snapshot.\n"
          "• Public AMIs can't be encrypted (an encrypted AMI can only be shared with specific accounts / organizations).", "exam", size=10, align="left")
    return d


def sec_ssm_secrets():
    d = Diagram("sec-08-parameter-store-secrets-manager", 960, 660, "SSM Parameter Store vs AWS Secrets Manager")
    d.group("ps", 20, 46, 455, 330, "SSM Parameter Store", "aws-mgmt", aws=True, icon="parameter-store", size=12)
    d.text("pst", 32, 80, 220, 200, "• Secure storage for config\n  and secrets\n• Optional encryption with\n  KMS (SecureString)\n• Serverless, scalable,\n  durable, easy SDK\n"
           "• Version tracking\n• Security through IAM\n• Notifications: EventBridge\n• CloudFormation integration", size=9, align="left", valign="top")
    d.box("tree", 262, 80, 200, 200, "/my-department/\n  /my-app/\n    /dev/\n      db-url\n      db-password\n    /prod/\n      db-url\n      db-password\n  /other-app/\n/other-department/",
          "card", size=9, align="left", auto_icon=False, bold_first=False)
    square(d, "tree")
    d.text("pst2", 32, 290, 436, 80, "GetParametersByPath reads a whole branch (e.g. /my-department/my-app/dev/).\n"
           "Policies (advanced only, max 10 / parameter): Expiration (deletes the parameter),\nExpirationNotification and NoChangeNotification (EventBridge events).", size=9, align="left", valign="top")
    d.group("sm", 485, 46, 455, 330, "AWS Secrets Manager", "aws-security", aws=True, icon="secrets-manager", size=12)
    d.text("smt", 497, 80, 436, 290, "• Newer service, meant for storing secrets\n• Force ROTATION every X (as often as every 4 hours,\n  up to 999 days; rate() or cron())\n"
           "• Managed rotation (no Lambda): RDS, Aurora,\n  DocumentDB master users, Redshift admin, Cognito\n  app client secrets…\n• Other secrets: a Lambda rotation function generates\n  the new secret\n"
           "• Secrets encrypted with KMS (aws/secretsmanager)\n• Mostly meant for RDS integration\n\nMulti-Region secrets:\n• Replicate a secret to other Regions; rotated value\n  propagates to the read replicas\n"
           "• Promote a replica to a standalone secret (DR)\n• Use: multi-Region apps, DR, multi-Region DBs", size=9, align="left", valign="top")
    hdr = ["", "Standard tier", "Advanced tier"]
    rows = [("Parameters (account / Region)", "10,000", "100,000"), ("Max value size", "4 KB", "8 KB"), ("Parameter policies", "No", "Yes"),
            ("Share with other accounts", "No", "Yes"), ("Storage price", "Free", "$0.05 / parameter / month"),
            ("API calls (standard throughput)", "Free", "$0.05 per 10,000")]
    xs, ws = [20, 260, 410], [240, 150, 200]
    for c, (x, w) in enumerate(zip(xs, ws)):
        d.box(f"h{c}", x, 388, w, 26, hdr[c], "aws-mgmt", size=9, bold=True, auto_icon=False, bold_first=False); square(d, f"h{c}")
    for r, cells in enumerate(rows):
        for c, (x, w) in enumerate(zip(xs, ws)):
            d.box(f"t{r}{c}", x, 414 + r * 26, w, 26, cells[c], "card", size=9, auto_icon=False, bold_first=False, bold=(c == 0)); square(d, f"t{r}{c}")
    d.box("tn", 20, 574, 590, 72, "Advanced can't go back to standard. Default tier can be Intelligent-Tiering.\nHigher throughput: $0.05 per 10,000 API calls for both tiers.\n"
          "Price: Secrets Manager ≈ $0.40 / secret / month + $0.05 / 10,000 calls (pricing example).", "yellow", size=9, align="left", auto_icon=False, bold_first=False)
    d.box("tip", 620, 388, 320, 258, "Which one?\n• Need automatic ROTATION of DB\n  passwords → Secrets Manager\n• Secret must be replicated to\n  other Regions → Secrets Manager\n"
          "• Plain config + a few secrets,\n  cheap / free → Parameter Store\n• Hierarchy, versions, TTL policy\n  on a parameter → Parameter Store\n  (advanced)\n"
          "• Docs: use Secrets Manager for\n  DB credentials, API keys, tokens", "exam", size=10, align="left")
    return d


def sec_acm():
    d = Diagram("sec-09-acm-certificates", 960, 640, "AWS Certificate Manager (ACM): TLS certificates for ELB, CloudFront and API Gateway")
    d.group("flow", 20, 46, 560, 200, "In-flight encryption with ACM", "aws-security", aws=True, icon="cert-manager", size=12)
    node(d, "u", 50, 96, "users", "Users\n(HTTPS)", size=40, w=90)
    node(d, "alb", 210, 96, "alb", "ALB / CloudFront /\nAPI Gateway", size=40, w=140)
    node(d, "acm", 215, 170, "cert-manager", "", size=30, w=60)
    node(d, "asg", 400, 96, "ec2-instances", "Targets (HTTP inside\nthe VPC)", size=40, w=140)
    d.edge("u", "alb", "HTTPS"); d.edge("alb", "asg", "HTTP")
    d.text("acmt", 260, 168, 310, 70, "ACM provisions + renews the cert and loads it\non the ELB (CLB, ALB, NLB), CloudFront, API\nGateway. Not on EC2 directly (can't export a free\npublic cert).", size=9, align="left", valign="top")
    d.group("pub", 600, 46, 340, 200, "Public vs private, request vs import", "aws-security", aws=True, size=11)
    d.text("pubt", 612, 80, 322, 160, "• Public TLS certs: FREE; private certs via\n  AWS Private CA\n• Automatic renewal of ACM-issued certs\n"
           "• Imported certs (made outside ACM): NO auto\n  renewal → import a new one before expiry\n• Daily \"ACM Certificate Approaching Expiration\"\n  EventBridge events: 45 days before (imported /\n  private), 30 days (public); configurable", size=9, align="left", valign="top")
    d.group("req", 20, 258, 455, 200, "Requesting a public certificate", "aws-security", aws=True, size=12)
    d.text("reqt", 32, 292, 436, 160, "1. List domain names: FQDN (corp.example.com) or\n   wildcard (*.example.com)\n2. Validation: DNS (CNAME record, preferred for\n   automation) or email (to WHOIS contacts)\n"
           "3. A few hours to get verified\n4. Enrolled for automatic renewal: 198-day certs renew\n   45 days before expiry (old 395-day certs: 60 days)\n   if in use and the CNAME is still in DNS", size=9, align="left", valign="top")
    d.group("api", 485, 258, 455, 200, "API Gateway endpoint types + ACM", "aws-appint", aws=True, icon="api-gateway", size=12)
    d.text("apit", 497, 292, 436, 160, "• Edge-optimized (default): global clients, via\n  CloudFront edge; API still in ONE Region\n  → cert in us-east-1 (where CloudFront is)\n"
           "• Regional: clients in the same Region; can add your\n  own CloudFront → cert in the SAME Region as the API\n• Private: only from your VPC through an interface\n  VPC endpoint (ENI); resource policy defines access\n"
           "Custom domain name → CNAME or (better) A-Alias in R53", size=9, align="left", valign="top")
    d.box("cfg", 20, 470, 920, 50, "AWS Config managed rule acm-certificate-expiration-check flags expiring certificates (your notes: \"acm-certification-check\").\n"
          "ALB integration: redirect HTTP → HTTPS with a listener rule; HTTPS listener uses the ACM certificate.", "yellow", size=10, align="left", auto_icon=False, bold_first=False)
    d.box("tip", 20, 532, 920, 94, "Exam\n"
          "• \"Free HTTPS certificate that renews itself on an ALB / CloudFront\" → ACM.   • \"Cert for CloudFront or edge-optimized API\" → request it in us-east-1.\n"
          "• \"Imported cert expires, how to be warned?\" → ACM expiration events in EventBridge (or the Config rule) → SNS / Lambda.\n"
          "• \"TLS on EC2 instances themselves\" → not a free ACM public cert (install your own, or put an ALB in front).", "exam", size=10, align="left")
    return d


def sec_cloudhsm():
    d = Diagram("sec-10-cloudhsm-vs-kms", 960, 680, "AWS CloudHSM: your own dedicated HSM, and how it compares with KMS")
    d.group("vpc", 20, 46, 455, 250, "Your VPC (CloudHSM cluster, multi-AZ)", "aws-security", aws=True, icon="vpc", size=12)
    node(d, "cl", 50, 110, "server", "App + CloudHSM\nClient (SSL)", size=40, w=120)
    node(d, "h1", 240, 86, "cloudhsm", "HSM 1 (AZ 1)", size=40, w=110)
    node(d, "h2", 240, 176, "cloudhsm", "HSM 2 (AZ 2)\nkeys synced in cluster", size=40, w=140)
    node(d, "k", 380, 130, "kms", "KMS custom\nkey store", size=40, w=100)
    d.edge("cl", "h1"); d.edge("cl", "h2"); d.edge("k", "h1", dashed=True)
    d.text("vt", 32, 252, 440, 40, "AWS manages the HARDWARE, you manage the KEYS and USERS.\nAt least 2 HSMs in 2 AZs for production (up to 28 / cluster).", size=9, align="left")
    d.group("who", 485, 46, 455, 250, "Who does what", "aws-security", aws=True, size=12)
    d.text("whot", 497, 80, 436, 210, "• IAM permissions: CRUD an HSM cluster\n• CloudHSM software (crypto officer / crypto user):\n  manage the keys and the users\n• AWS has NO access to your keys\n"
           "• Tamper resistant; hsm2m.medium = FIPS 140-3 Level 3\n  (old hsm1.medium = FIPS 140-2 Level 3, being retired)\n• Symmetric and ASYMMETRIC keys (SSL/TLS keys)\n"
           "• No free tier: pay per HSM hour (~$1.60 in us-east-1)\n• Must use the CloudHSM client software\n  (PKCS#11, JCE, OpenSSL, KSP/CNG)\n• Redshift: DB encryption + key management\n"
           "• Good option to use with SSE-C\n• AWS services: through a KMS custom key store\n  (EBS, S3, RDS… with keys in CloudHSM; CloudTrail logs)", size=9, align="left", valign="top")
    hdr = ["Feature", "AWS KMS", "AWS CloudHSM"]
    rows = [("Tenancy", "Multi-tenant (AWS managed HSMs, API endpoint)", "Single-tenant HSMs, ENI in your VPC"),
            ("Standard", "FIPS 140-3 Level 3 (course: 140-2 L3)", "FIPS 140-3 L3 on hsm2m (course: 140-2 L3)"),
            ("Keys", "AWS owned, AWS managed, customer managed", "Customer managed only"),
            ("Key types", "Symmetric, asymmetric, HMAC, signing", "Symmetric, asymmetric, signing & hashing"),
            ("Key access", "Regional (multi-Region keys can replicate)", "In your VPC; share across VPCs (peering)"),
            ("Crypto acceleration", "None", "SSL/TLS offload, Oracle TDE"),
            ("Access & auth", "AWS IAM + key policies", "You create HSM users + permissions"),
            ("High availability", "AWS managed service", "You add HSMs in different AZs"),
            ("Audit", "CloudTrail, CloudWatch", "CloudTrail, CloudWatch, MFA support"),
            ("Free tier / price", "Yes; $1 / key / month + requests", "No; per HSM hour")]
    xs, ws = [20, 220, 580], [200, 360, 360]
    for c, (x, w) in enumerate(zip(xs, ws)):
        d.box(f"th{c}", x, 308, w, 26, hdr[c], "aws-security", size=9, bold=True, auto_icon=False, bold_first=False); square(d, f"th{c}")
    for r, cells in enumerate(rows):
        for c, (x, w) in enumerate(zip(xs, ws)):
            d.box(f"t{r}{c}", x, 334 + r * 25, w, 25, cells[c], "card", size=9, auto_icon=False, bold_first=False, bold=(c == 0)); square(d, f"t{r}{c}")
    d.box("tip", 20, 594, 920, 72, "Exam: \"keys must be in a dedicated, single-tenant HSM that you control\", \"AWS must not manage the keys\", \"SSL offload\", \"Oracle TDE\",\n"
          "\"PKCS#11 / JCE\" → CloudHSM.   Everything else that says \"encryption\" → KMS (AWS blog, Jul 2026: \"Choose AWS KMS for most use cases\").\n"
          "Neither service lets AWS employees access your key material.", "exam", size=10, align="left")
    return d


def sec_waf():
    d = Diagram("sec-11-waf", 960, 600, "AWS WAF: Layer 7 (HTTP) web application firewall")
    d.group("where", 20, 46, 300, 300, "Deploy on (one web ACL per resource)", "aws-security", aws=True, icon="waf", size=11)
    res = [("alb", "Application Load Balancer"), ("api-gateway", "API Gateway (REST)"), ("cloudfront", "CloudFront (global ACL,\nus-east-1)"),
           ("appsync", "AppSync GraphQL API"), ("cognito", "Cognito user pool"), ("app-runner", "App Runner, Verified Access,\nAmplify (newer)")]
    for i, (ic, lab) in enumerate(res):
        row(d, f"r{i}", 28, 78 + i * 44, 286, ic, lab, h=42, isize=28, size=9)
    d.group("acl", 340, 46, 600, 300, "Web ACL (now: \"protection pack\") rules", "aws-security", aws=True, icon="waf-rule", size=12)
    rules = [("ec2-eip", "IP set: up to 10,000 IP addresses per set → use more rules for more IPs"),
             ("document", "Match HTTP headers, body, URI strings → block SQL injection and cross-site scripting (XSS)"),
             ("cw-alarm", "Rate-based rules (count requests per IP) → DDoS / brute-force protection"),
             ("globe", "Size constraints, geo match (block countries)"),
             ("waf-managed-rule", "Managed rule groups (AWS / Marketplace): IP reputation, anonymous IPs, bots"),
             ("waf-rule", "Rule group = a reusable set of rules you add to a web ACL")]
    for i, (ic, lab) in enumerate(rules):
        row(d, f"w{i}", 348, 78 + i * 44, 586, ic, lab, h=42, isize=28, size=9)
    d.group("fix", 20, 358, 920, 130, "Fixed IP + WAF with a load balancer", "aws-gen", aws=True, size=12)
    node(d, "u", 60, 394, "users", "Users", size=40, w=80)
    node(d, "ga", 230, 394, "global-accelerator", "Global Accelerator\n(2 fixed anycast IPs)", size=40, w=150)
    node(d, "alb2", 440, 394, "alb", "ALB", size=40, w=80)
    node(d, "waf2", 580, 394, "waf", "WAF web ACL\non the ALB", size=40, w=120)
    d.edge("u", "ga"); d.edge("ga", "alb2"); d.edge("waf2", "alb2", "protects", dashed=True)
    d.text("fixt", 700, 390, 230, 90, "WAF does NOT support the\nNetwork Load Balancer (Layer 4).\nNeed fixed IPs + WAF → Global\nAccelerator in front of an ALB.", size=9, align="left", valign="top")
    d.box("tip", 20, 500, 920, 86, "Exam and docs\n"
          "• Web ACLs are Regional, except for CloudFront (global, created in us-east-1).   • A resource can have only ONE web ACL; one web ACL can protect many resources.\n"
          "• \"Block SQL injection / XSS\", \"rate-limit by IP\", \"block a country at the app layer\" → WAF.   • \"Layer 3/4 flood\" → Shield, not WAF.\n"
          "• Not on NLB, EC2 directly or Route 53.", "exam", size=10, align="left")
    return d


def sec_shield_fms():
    d = Diagram("sec-12-shield-firewall-manager", 960, 680, "AWS Shield (DDoS), AWS Firewall Manager, and when to use WAF vs Firewall Manager vs Shield")
    d.group("std", 20, 46, 300, 230, "AWS Shield Standard", "aws-security", aws=True, icon="shield", size=12)
    d.text("stdt", 32, 80, 282, 190, "• DDoS = Distributed Denial of Service:\n  many requests at the same time\n• FREE, active for every AWS customer,\n  nothing to enable\n"
           "• Protects from SYN/UDP floods,\n  reflection attacks and other Layer 3 /\n  Layer 4 attacks", size=9, align="left", valign="top")
    d.group("adv", 340, 46, 600, 230, "AWS Shield Advanced", "aws-security", aws=True, icon="shield-advanced", size=12)
    d.text("advt", 352, 80, 290, 190, "• Optional: $3,000 / month per\n  organization (payer account), 1-year\n  commitment, + data transfer fees\n• More sophisticated attacks on:\n"
           "  EC2 (Elastic IPs), Elastic Load Balancing,\n  CloudFront, Global Accelerator,\n  Route 53", size=9, align="left", valign="top")
    d.text("advt2", 645, 80, 290, 190, "• 24/7 Shield Response Team (SRT;\n  course: \"DRP\")\n• DDoS cost protection: no higher fees\n  from usage spikes during an attack\n"
           "• Automatic application layer (L7) DDoS\n  mitigation: creates, evaluates and\n  deploys WAF rules\n• WAF standard fees included for\n  protected resources", size=9, align="left", valign="top")
    d.group("fms", 20, 288, 920, 190, "AWS Firewall Manager: rules in ALL accounts of an AWS Organization", "aws-security", aws=True, icon="firewall-manager", size=12)
    pols = [("waf", "WAF rules"), ("shield-advanced", "Shield Advanced"), ("firewall", "Security groups\n(EC2, ALB, ENI)"), ("nacl", "Network ACLs\n(newer)"),
            ("network-firewall", "AWS Network\nFirewall"), ("dns-firewall", "Route 53 Resolver\nDNS Firewall"), ("generic-app", "3rd party: Palo Alto\nCloud NGFW, Fortigate")]
    for i, (ic, lab) in enumerate(pols):
        node(d, f"p{i}", 50 + i * 128, 322, ic, lab, size=40, w=124, lsize=9)
    d.text("fmst", 34, 404, 900, 70, "Security policy = common set of security rules.  Policies are created per Region (CloudFront = global).  Prerequisites: AWS Organizations,\n"
           "a Firewall Manager administrator account, AWS Config enabled.  Rules are applied to NEW resources as they are created (good for compliance)\n"
           "and to new accounts that join the organization / OU.", size=9, align="left", valign="top")
    hdr = ["AWS WAF", "AWS Firewall Manager", "AWS Shield Advanced"]
    body = ["Define your web ACL rules here.\nFor granular protection of your\nresources, WAF alone is the right choice.",
            "Use WAF across accounts, speed up\nWAF configuration, protect NEW\nresources automatically → FMS + WAF.",
            "Adds SRT support, advanced reporting,\nauto L7 mitigation on top of WAF.\nFrequent DDoS attacks → buy it."]
    for i in range(3):
        d.box(f"vh{i}", 20 + i * 307, 490, 305, 26, hdr[i], "aws-security", size=10, bold=True, auto_icon=False, bold_first=False); square(d, f"vh{i}")
        d.box(f"vb{i}", 20 + i * 307, 516, 305, 64, body[i], "card", size=9, auto_icon=False, bold_first=False); square(d, f"vb{i}")
    d.box("tip", 20, 592, 920, 74, "WAF, Shield and Firewall Manager are used together.  DDoS best practices (course, AWS whitepaper): edge (CloudFront, Global Accelerator,\n"
          "Route 53), scale (ELB, Auto Scaling), filter L7 (WAF rate-based + managed rules, CloudFront geo block, Shield Advanced auto mitigation),\n"
          "reduce attack surface (hide backends behind CloudFront / API Gateway / ELB, security groups + NACLs, Elastic IPs protected by Shield Advanced,\n"
          "API Gateway edge-optimized or CloudFront + Regional, WAF + API Gateway burst limits, header filtering, API keys).", "exam", size=9, align="left", bold_first=False)
    return d


def sec_guardduty():
    d = Diagram("sec-13-guardduty", 960, 482, "Amazon GuardDuty: intelligent threat discovery from logs, one click, no agents")
    d.group("in", 20, 46, 330, 300, "Input data", "aws-security", aws=True, size=12)
    ins = [("cloudtrail", "CloudTrail management events: unusual\nAPI calls, unauthorized deployments"),
           ("flow-logs", "VPC Flow Logs: unusual internal traffic,\nunusual IP addresses"),
           ("route53", "DNS logs: compromised EC2 sending\nencoded data in DNS queries"),
           ("s3", "Protection plans (optional): S3 data\nevents, EKS, Runtime Monitoring, Malware\n(EC2 / S3 / Backup), RDS, Lambda, AI")]
    for i, (ic, lab) in enumerate(ins):
        row(d, f"i{i}", 28, 80 + i * 64, 316, ic, lab, h=60, isize=30, size=9)
    node(d, "gd", 420, 150, "guardduty", "GuardDuty\n(ML, anomaly detection,\nthreat intelligence)", size=56, w=170)
    node(d, "eb", 640, 100, "eventbridge", "EventBridge rule\n(findings)", size=44, w=130)
    node(d, "la", 820, 60, "lambda", "Lambda\n(remediate)", size=40, w=110)
    node(d, "sns", 820, 160, "sns", "SNS (notify)", size=40, w=110)
    node(d, "sh", 640, 230, "security-hub", "Security Hub", size=40, w=120)
    d.edge("i1", "gd"); d.edge("gd", "eb"); d.edge("eb", "la"); d.edge("eb", "sns"); d.edge("gd", "sh")
    d.box("note", 370, 300, 570, 46, "Foundational sources are read straight from AWS: you don't need to turn on flow logs or a trail yourself.", "green", size=9, align="left", auto_icon=False, bold_first=False)
    d.box("tip", 20, 358, 920, 110, "Remember\n"
          "• One click to enable, no software to install; 30-day free trial.  Regional: enable it in every Region you use.\n"
          "• Course groups \"CloudTrail S3 data events\" with the inputs; docs: S3 data events come from the S3 Protection plan.\n"
          "• Can protect against CryptoCurrency attacks: dedicated finding (e.g. CryptoCurrency:EC2/BitcoinTool.B).\n"
          "• Extended Threat Detection (newer) correlates findings into attack sequences, on by default at no extra cost.\n"
          "• Findings → EventBridge rule → Lambda / SNS; also to Security Hub.\n"
          "• Exam: \"detect compromised instances / unusual API calls / crypto mining, no agents\" → GuardDuty.  \"Scan for CVEs\" → Inspector, \"PII\" → Macie.", "exam", size=10, align="left")
    return d


def sec_inspector_macie():
    d = Diagram("sec-14-inspector-macie", 960, 514, "Amazon Inspector (vulnerabilities) and Amazon Macie (sensitive data in S3)")
    d.group("ins", 20, 46, 455, 340, "Amazon Inspector: automated security assessments", "aws-security", aws=True, icon="inspector", size=12)
    its = [("ec2-instance", "EC2: SSM agent + agentless EBS snapshot scan\n(hybrid, default); OS vulnerabilities +\nunintended network reachability"),
           ("ecr", "Container images in ECR: assessed as they are\npushed (and rescanned)"),
           ("lambda", "Lambda functions: software vulnerabilities in\ncode and package dependencies, when deployed")]
    for i, (ic, lab) in enumerate(its):
        row(d, f"n{i}", 28, 80 + i * 62, 440, ic, lab, h=58, isize=32, size=9)
    d.text("inst", 32, 270, 440, 112, "• ONLY EC2, ECR images, Lambda (+ optional Code Security)\n• Package vulnerabilities from a CVE database; network\n  reachability (EC2)\n"
           "• Continuous: rescans when a new CVE is published\n• Risk score (Inspector score = CVSS adjusted) for\n  prioritization\n• Findings → Security Hub and EventBridge", size=9, align="left", valign="top")
    d.group("mac", 485, 46, 455, 340, "Amazon Macie: find sensitive data", "aws-security", aws=True, icon="macie", size=12)
    node(d, "s3", 520, 92, "s3-bucket", "S3 buckets", size=40, w=100)
    node(d, "mc", 680, 92, "macie", "Macie\n(analyze)", size=40, w=100)
    node(d, "eb", 840, 92, "eventbridge", "EventBridge\n(notify)", size=40, w=100)
    d.edge("s3", "mc", "discover PII"); d.edge("mc", "eb", "findings")
    d.text("mact", 497, 176, 436, 206, "• Fully managed data security and data privacy\n  service; machine learning + pattern matching\n• Identifies and alerts on sensitive data such as PII,\n"
           "  financial data, credentials\n• Automated sensitive data discovery + discovery jobs\n• Managed data identifiers + custom ones (regex)\n"
           "• Policy findings: e.g. a bucket becomes public\n• Findings → EventBridge (kept 90 days), Security Hub\n• 30-day free trial (jobs not included)", size=9, align="left", valign="top")
    d.box("tip", 20, 398, 920, 100, "Which security service when?\n"
          "• GuardDuty: THREATS from logs (CloudTrail, VPC Flow Logs, DNS): compromised instance, unusual API calls, crypto mining.\n"
          "• Inspector: VULNERABILITIES (CVEs) and network exposure in EC2, ECR images and Lambda.\n"
          "• Macie: SENSITIVE DATA (PII) in S3.\n"
          "• Security Hub: one place for all these findings + security checks.   • Detective: investigate the root cause of a finding (not in this course section).\n"
          "• Trap: Inspector doesn't scan S3 or RDS; Macie doesn't scan EC2; GuardDuty doesn't patch anything (EventBridge → Lambda does).", "exam", size=10, align="left")
    return d


SECURITY = [sec_landscape, sec_kms_keys, sec_kms_policies, sec_mrk, sec_client_side_global, sec_s3_replication, sec_ami_sharing,
            sec_ssm_secrets, sec_acm, sec_cloudhsm, sec_waf, sec_shield_fms, sec_guardduty, sec_inspector_macie]


# ---- VPC & Networking (21-vpc-networking.md) --------------------------------------------------------------


def vpc_landscape():
    d = Diagram("vpc-01-vpc-landscape", 1100, 760, "Amazon VPC: the whole section on one page (course hands-on end state)")
    d.group("reg", 20, 46, 860, 560, "Region", "white", icon="region", dashed=True, size=12)
    d.group("vpc", 40, 84, 820, 500, "VPC 10.0.0.0/16 (private CIDR, max 5 CIDRs, /16 to /28)", "white", icon="vpc", size=12)
    d.group("az", 60, 122, 780, 300, "Availability Zone (subnets are tied to ONE AZ)", "az", dashed=True, size=11)
    d.group("pub", 80, 156, 340, 250, "Public subnet 10.0.0.0/24  (NACL)", "aws-public", icon="public-subnet", size=11)
    d.group("priv", 480, 156, 340, 250, "Private subnet 10.0.1.0/24  (NACL)", "aws-private", icon="private-subnet", size=11)
    node(d, "bast", 110, 200, "ec2-instance", "Bastion host /\npublic EC2 (SG)", size=40, w=120, lsize=9)
    node(d, "nat", 300, 200, "nat-gateway", "NAT gateway\n(or NAT instance)", size=40, w=120, lsize=9)
    node(d, "rtp", 110, 310, "route-table", "Route table\n0.0.0.0/0 → IGW", size=36, w=120, lsize=9)
    node(d, "app", 520, 200, "ec2-instance", "Private EC2 (SG)", size=40, w=120, lsize=9)
    node(d, "srv", 700, 200, "server", "Private server (SG)", size=40, w=120, lsize=9)
    node(d, "rtq", 520, 310, "route-table", "Route table\n0.0.0.0/0 → NAT GW", size=36, w=130, lsize=9)
    node(d, "fl", 700, 310, "flow-logs", "VPC Flow Logs\n(VPC / subnet / ENI)", size=36, w=130, lsize=9)
    node(d, "igw", 230, 440, "igw", "Internet gateway\n(1 per VPC)", size=40, w=130, lsize=9)
    node(d, "vpce", 470, 440, "vpc-endpoints", "VPC endpoints\n(gateway / interface)", size=40, w=140, lsize=9)
    node(d, "vgw", 700, 440, "vpn", "Virtual private\ngateway (VGW)", size=40, w=130, lsize=9)
    d.box("peer", 60, 520, 260, 50, "VPC peering → another VPC\n(non-transitive, no CIDR overlap)", "purple", size=9, align="left", icon="vpc", icon_size=26, bold_first=False)
    d.box("tgw", 340, 520, 260, 50, "Transit Gateway: hub for\nthousands of VPCs + on-prem", "purple", size=9, align="left", icon="transit-gateway", icon_size=26, bold_first=False)
    d.box("eigw", 620, 520, 220, 50, "Egress-only IGW:\noutbound-only IPv6", "purple", size=9, align="left", icon="igw", icon_size=26, bold_first=False)
    node(d, "www", 960, 90, "internet", "Internet", size=44, w=100)
    node(d, "s3", 960, 210, "s3", "S3 / DynamoDB\n(public AWS services)", size=40, w=130, lsize=9)
    node(d, "dc", 960, 360, "corp-dc", "Corporate\ndata center", size=44, w=110)
    node(d, "dx", 960, 500, "direct-connect", "Direct Connect\nlocation", size=40, w=110, lsize=9)
    d.edge("bast", "app", "SSH", dashed=True, points=[(130, 292), (540, 292)])
    d.edge("app", "nat", "outbound IPv4")
    d.edge("nat", "igw")
    d.edge("igw", "www", points=[(250, 620), (900, 620), (900, 112)])
    d.edge("vpce", "s3", None, dashed=True, points=[(490, 432), (915, 432), (915, 230)])
    d.edge("vgw", "dc", "Site-to-Site VPN\n(over internet)")
    d.edge("vgw", "dx", "DX (private line)", dashed=True)
    d.box("tip", 20, 640, 1060, 106, "How the pieces fit (VPC section summary)\n"
          "• CIDR = IP range · VPC = list of IPv4 / IPv6 CIDRs · subnet = a CIDR inside ONE AZ · route tables decide where traffic goes (IGW, NAT GW, peering, endpoints, VGW, TGW).\n"
          "• Internet gateway = internet in AND out (public subnets).  NAT gateway / NAT instance = OUTBOUND IPv4 only for private subnets.  Egress-only IGW = the same for IPv6.\n"
          "• Security group = stateful, instance (ENI) level, allow only.  NACL = stateless, subnet level, allow + deny, numbered rules, remember ephemeral ports.\n"
          "• Private access to AWS services = VPC endpoints.  To another VPC = peering or Transit Gateway.  To on-prem = Site-to-Site VPN (internet) or Direct Connect (private line).",
          "exam", size=10, align="left")
    return d


def vpc_cidr():
    d = Diagram("vpc-02-cidr-subnets", 960, 690, "CIDR, private ranges, VPC sizes and the 5 reserved IPs in every subnet")
    d.group("mask", 20, 46, 450, 410, "Subnet mask → how many IPs (base IP 192.168.0.0)", "purple", size=12)
    rows = [("/32", "1 (2^0)", "192.168.0.0"), ("/31", "2 (2^1)", "192.168.0.0 → .1"), ("/30", "4 (2^2)", "192.168.0.0 → .3"),
            ("/29", "8 (2^3)", "192.168.0.0 → .7"), ("/28", "16 (2^4)", "192.168.0.0 → .15"), ("/27", "32 (2^5)", "192.168.0.0 → .31"),
            ("/26", "64 (2^6)", "192.168.0.0 → .63"), ("/25", "128 (2^7)", "192.168.0.0 → .127"), ("/24", "256 (2^8)", "192.168.0.0 → .255"),
            ("/16", "65,536 (2^16)", "192.168.0.0 → 192.168.255.255"), ("/0", "all IPs", "0.0.0.0 → 255.255.255.255")]
    for c, (x, w, h) in enumerate(zip([30, 90, 210], [60, 120, 250], ["Mask", "IPs", "Range"])):
        d.box(f"mh{c}", x, 80, w, 24, h, "purple", size=10, bold=True, auto_icon=False, bold_first=False); square(d, f"mh{c}")
        for r, row_ in enumerate(rows):
            d.box(f"m{r}{c}", x, 104 + r * 26, w, 26, row_[c], "card", size=9, auto_icon=False, bold_first=False, bold=(c == 0)); square(d, f"m{r}{c}")
    d.text("mt", 30, 394, 430, 56, "Quick memo: /32 no octet can change · /24 last octet ·\n/16 last 2 octets · /8 last 3 octets · /0 all octets.\nIPs = 2^(32 − mask).  0.0.0.0/0 = all IPs, x.x.x.x/32 = one IP.", size=9, align="left", valign="top")
    d.group("priv", 490, 46, 450, 160, "Private IPv4 ranges (RFC 1918, IANA)", "aws-private", size=12)
    d.text("pt", 504, 80, 430, 120, "• 10.0.0.0 – 10.255.255.255 (10.0.0.0/8): big networks\n• 172.16.0.0 – 172.31.255.255 (172.16.0.0/12):\n  AWS default VPC = 172.31.0.0/16\n"
           "• 192.168.0.0 – 192.168.255.255 (192.168.0.0/16): home\n• Everything else on the internet is public", size=10, align="left", valign="top")
    d.group("lim", 490, 216, 450, 240, "VPC limits (docs, 8 Dec 2026)", "purple", icon="vpc", size=12)
    d.text("lt", 504, 250, 430, 200, "• VPCs per Region: 5 (adjustable)\n• IPv4 CIDR blocks per VPC: 5 (adjustable up to 50)\n• Each VPC CIDR: /28 (16 IPs) to /16 (65,536 IPs)\n"
           "• Subnet IPv4 size: also /28 to /16\n• IPv6: Amazon block /56 per VPC, subnets /44 – /64\n• A VPC must have an IPv4 CIDR; public (non-RFC 1918)\n  ranges are allowed but can't be reached directly\n"
           "• VPC CIDR must NOT overlap your other networks\n  (corporate, peered VPCs)", size=10, align="left", valign="top")
    d.group("res", 20, 468, 920, 110, "AWS reserves 5 IPs in EVERY subnet (first 4 + last 1).  Example 10.0.0.0/24:", "aws-security", size=12)
    res = [("10.0.0.0", "network address"), ("10.0.0.1", "VPC router"), ("10.0.0.2", "Amazon-provided DNS"), ("10.0.0.3", "future use"), ("10.0.0.255", "broadcast (not supported,\nso reserved)")]
    for i, (ip, what) in enumerate(res):
        d.box(f"r{i}", 34 + i * 180, 500, 172, 66, f"{ip}\n{what}", "card", size=10, auto_icon=False); square(d, f"r{i}")
    d.box("tip", 20, 590, 920, 86, "Exam tip: need 29 IPs for EC2 instances?\n"
          "• /27 = 32 IPs − 5 reserved = 27 usable < 29 → too small.      • /26 = 64 IPs − 5 = 59 usable ≥ 29 → choose /26.\n"
          "• Can't launch an instance in a dual-stack subnet → it ran out of IPv4 addresses (not IPv6): add an IPv4 CIDR and create a new subnet.", "exam", size=10, align="left")
    return d


def vpc_igw_bastion():
    d = Diagram("vpc-03-igw-route-tables-bastion", 960, 560, "Internet gateway + route tables make a subnet public; a bastion host reaches private instances")
    d.group("vpc", 20, 46, 600, 340, "VPC", "white", icon="vpc", size=12)
    d.group("pub", 40, 84, 270, 280, "Public subnet", "aws-public", icon="public-subnet", size=11)
    d.group("priv", 330, 84, 270, 280, "Private subnet", "aws-private", icon="private-subnet", size=11)
    node(d, "b", 140, 130, "ec2-instance", "Bastion host\nSG: port 22 from your\ncorporate public CIDR", size=44, w=170, lsize=9)
    node(d, "rt", 140, 260, "route-table", "Route table: 10.0.0.0/16 local,\n0.0.0.0/0 → igw-id", size=36, w=200, lsize=9)
    node(d, "p", 440, 130, "ec2-instance", "Private EC2\nSG: port 22 from the\nbastion's SG (or its private IP)", size=44, w=180, lsize=9)
    node(d, "igw", 640, 150, "igw", "Internet gateway", size=44, w=120)
    node(d, "u", 820, 150, "users", "You (SSH)", size=44, w=110)
    d.edge("u", "igw"); d.edge("igw", "b", "SSH :22", points=[(662, 70), (162, 70)]); d.edge("b", "p", "SSH :22")
    d.group("ig", 640, 230, 300, 156, "Internet gateway (IGW)", "purple", icon="igw", size=11)
    d.text("igt", 652, 262, 284, 120, "• Lets resources in a VPC reach the internet\n• Scales horizontally, highly available, redundant\n• Created separately from the VPC\n"
           "• 1 VPC ↔ 1 IGW (and vice versa)\n• On its own it does NOT give internet access:\n  edit the route tables too!", size=9, align="left", valign="top")
    d.box("pubdef", 20, 398, 920, 50, "A subnet is \"public\" only because its route table has 0.0.0.0/0 (and ::/0) → IGW, and its instances have a public IPv4 / Elastic IP.\n"
          "Default VPC: every default subnet already has this route and gives instances a public IPv4 + public and private DNS names.", "purple", size=10, align="left", auto_icon=False, bold_first=False)
    d.box("tip", 20, 460, 920, 86, "Bastion host (course) and newer options (docs)\n"
          "• Bastion = an EC2 instance in a PUBLIC subnet that you SSH into, then SSH from it to private instances. It does NOT give private instances internet access,\n"
          "  and it needs no source/destination-check change (that is the NAT instance).   • Lock its SG to your corporate CIDR, never 0.0.0.0/0.\n"
          "• Newer, no open port 22: SSM Session Manager or EC2 Instance Connect Endpoint (not in this course section).", "exam", size=10, align="left")
    return d


def vpc_nat():
    d = Diagram("vpc-04-nat-instance-vs-gateway", 960, 680, "NAT instance (old) vs NAT gateway (managed): outbound internet for private subnets")
    d.group("ni", 20, 46, 450, 220, "NAT instance (outdated, still on the exam)", "aws-compute", icon="ec2-instance", size=12)
    d.text("nit", 32, 80, 430, 182, "• NAT = Network Address Translation; lets private-subnet\n  EC2 instances reach the internet\n• Launch in a PUBLIC subnet, attach an Elastic IP\n"
           "• MUST disable the EC2 Source / destination check\n• Route private subnets' 0.0.0.0/0 → the NAT instance\n• Old NAT AMI (Amazon Linux 2018.03): standard support\n"
           "  ended 31 Dec 2020, maintenance ended 31 Dec 2023\n  → build your own from current Amazon Linux\n• Not HA: ASG multi-AZ + resilient user-data script\n"
           "• Bandwidth depends on the instance type\n• You manage its SG: in = HTTP/HTTPS from private\n  subnets + SSH from home; out = HTTP/HTTPS to internet", size=9, align="left", valign="top")
    d.group("ng", 490, 46, 450, 220, "NAT gateway (AWS managed)", "purple", icon="nat-gateway", size=12)
    d.text("ngt", 502, 80, 430, 182, "• Higher bandwidth, HA, no administration\n• Pay per hour + per GB processed\n• Created in ONE AZ (zonal), uses an Elastic IP\n"
           "• Can't be used by instances in its own subnet\n• Needs an IGW: private subnet → NAT GW → IGW\n• 5 Gbps, scales automatically to 100 Gbps;\n  1 M packets/s scaling to 10 M (docs)\n"
           "• No security groups (NACL of its subnet applies)\n• Up to 55,000 connections per IP per destination;\n  up to 8 IPs per NAT gateway\n• NAT64 with DNS64 for IPv6-only clients", size=9, align="left", valign="top")
    d.group("ha", 20, 278, 920, 170, "NAT gateway with high availability: one NAT gateway PER AZ", "white", icon="region", dashed=True, size=12)
    for i, az in enumerate(["AZ-A", "AZ-B"]):
        x = 40 + i * 300
        d.group(f"az{i}", x, 310, 280, 126, az, "az", dashed=True, size=10)
        node(d, f"n{i}", x + 30, 338, "nat-gateway", "NAT GW\n(public subnet)", size=36, w=110, lsize=9)
        node(d, f"e{i}", x + 200, 338, "ec2-instance", "EC2 (private)", size=36, w=90, lsize=9)
        d.edge(f"e{i}", f"n{i}")
    node(d, "igw", 660, 320, "igw", "IGW", size=40, w=60)
    d.edge("n0", "igw", points=[(88, 304), (680, 304)]); d.edge("n1", "igw", points=[(388, 412), (680, 412)])
    d.text("hat", 730, 310, 200, 128, "Resilient only inside its AZ.\nNo cross-AZ failover needed:\nif an AZ goes down, its\ninstances don't need NAT.\nEach private route table\npoints to ITS AZ's NAT GW.", size=9, align="left", valign="top")
    hdr = ["", "NAT gateway", "NAT instance"]
    rows = [("Availability", "HA inside the AZ (one per AZ)", "script to fail over between instances"),
            ("Bandwidth", "up to 100 Gbps", "depends on instance type"),
            ("Maintenance", "managed by AWS", "you (software, OS patches)"),
            ("Cost", "per hour + GB processed", "per hour, instance type/size + network"),
            ("Public / private IPv4", "yes / yes", "yes / yes"),
            ("Security groups", "no", "yes"),
            ("Use as bastion · port forwarding", "no · no", "yes · yes (manual)")]
    xs, ws = [20, 260, 600], [240, 340, 340]
    for c, (x, w) in enumerate(zip(xs, ws)):
        d.box(f"th{c}", x, 460, w, 24, hdr[c], "purple", size=10, bold=True, auto_icon=False, bold_first=False); square(d, f"th{c}")
        for r, cells in enumerate(rows):
            d.box(f"t{r}{c}", x, 484 + r * 26, w, 26, cells[c], "card", size=9, auto_icon=False, bold_first=False, bold=(c == 0)); square(d, f"t{r}{c}")
    d.text("cap", 20, 666, 920, 14, "Table: course slide + docs comparison page (vpc-nat-comparison).", size=8, italic=True)
    return d


def vpc_regional_nat():
    d = Diagram("vpc-05-regional-nat-gateway", 960, 560, "Regional NAT gateway (RNAT, launched 19 Nov 2025): one NAT gateway for every AZ of the VPC")
    d.group("vpc", 20, 46, 600, 330, "VPC 10.0.0.0/16", "white", icon="vpc", size=12)
    d.icon("igw", 282, 80, "igw", 40)
    d.text("igw-t", 40, 84, 232, 32, "Internet gateway (igw-1234)", size=10, align="right")
    d.icon("rn", 280, 170, "nat-gateway", 44)
    d.text("rn-t", 40, 166, 232, 52, "Regional NAT gateway (nat-1234)\nno public subnet needed", size=10, align="right")
    d.box("rnrt", 360, 158, 180, 68, "The RNAT gets its own\nroute table (created\nautomatically):\n0.0.0.0/0 → igw-1234", "card", size=9, auto_icon=False, bold_first=False)
    for i, az in enumerate(["AZ-A", "AZ-B"]):
        x = 40 + i * 290
        d.group(f"az{i}", x, 250, 270, 112, az, "az", dashed=True, size=10)
        d.group(f"ps{i}", x + 10, 276, 250, 76, f"Private subnet - {'AB'[i]}", "aws-private", icon="private-subnet", size=10)
        d.text(f"rt{i}", x + 20, 300, 230, 46, "10.0.0.0/16 → local\n0.0.0.0/0 → nat-1234 (one ID)", size=9, align="left", valign="top")
        d.edge(f"ps{i}", "rn")
    d.edge("rn", "igw")
    d.group("fact", 640, 46, 300, 330, "What changes (docs + launch blog)", "purple", icon="nat-gateway", size=11)
    d.text("ft", 652, 80, 284, 292, "• Highly available NAT gateway associated\n  with the VPC, not a subnet\n• Expands automatically to an AZ when a\n  workload ENI appears there (avg 15-20 min,\n"
           "  up to 60 min; meanwhile traffic uses an\n  existing AZ) and contracts when it's empty\n• Has its own route table → IGW\n• No public subnets needed to host it\n"
           "• One route entry / one ID for all AZs\n• Automatic mode (AWS manages EIPs, up to\n  32 IPs per AZ) or manual mode (your EIPs)\n• 5 Gbps per AZ scaling to 100 Gbps\n"
           "• PUBLIC only: no private NAT (use zonal)\n• Not in GovCloud / China at launch", size=9, align="left", valign="top")
    d.box("cmp", 20, 388, 920, 70, "Zonal NAT gateway (classic)  vs  Regional NAT gateway\n"
          "• Zonal: you create one per AZ in a PUBLIC subnet, each private route table points to its own AZ's NAT GW, private NAT supported.\n"
          "• Regional: one per VPC (up to 5), no public subnet, automatic multi-AZ, one route target, public NAT only.", "purple", size=10, align="left", auto_icon=False)
    d.box("tip", 20, 470, 920, 76, "Exam\n"
          "• The course added RNAT to the slides, but SAA-C03 questions written before Nov 2025 assume ZONAL NAT gateways: \"HA NAT\" = one NAT gateway per AZ.\n"
          "• If an answer mentions a Regional NAT gateway, it is the newer way to get the same HA without per-AZ NAT gateways and public subnets.", "exam", size=10, align="left")
    return d


def vpc_sg_nacl():
    d = Diagram("vpc-06-sg-nacl-ephemeral", 960, 730, "Security groups vs NACLs, and why NACLs need ephemeral ports")
    d.group("in", 20, 46, 455, 200, "Incoming request (to EC2)", "aws-security", size=12)
    d.box("i1", 34, 84, 130, 56, "1 NACL inbound\n(stateless)", "card", size=9, auto_icon=False)
    d.box("i2", 184, 84, 130, 56, "2 SG inbound\n(stateful)", "card", size=9, auto_icon=False)
    node(d, "ie", 360, 86, "ec2-instance", "EC2", size=40, w=80)
    d.box("i3", 184, 170, 280, 60, "3 Reply: SG outbound allowed automatically\n(stateful), but NACL OUTBOUND rules are\nchecked again (stateless)", "card", size=9, auto_icon=False, bold_first=False)
    d.edge("i1", "i2"); d.edge("i2", "ie"); d.edge("ie", "i3")
    d.group("out", 485, 46, 455, 200, "Outgoing request (from EC2)", "aws-security", size=12)
    node(d, "oe", 500, 86, "ec2-instance", "EC2", size=40, w=80)
    d.box("o1", 600, 84, 130, 56, "1 SG outbound\n(stateful)", "card", size=9, auto_icon=False)
    d.box("o2", 750, 84, 130, 56, "2 NACL outbound\n(stateless)", "card", size=9, auto_icon=False)
    d.box("o3", 600, 170, 330, 60, "3 Reply: SG inbound allowed automatically,\nNACL INBOUND rules checked again", "card", size=9, auto_icon=False, bold_first=False)
    d.edge("oe", "o1"); d.edge("o1", "o2"); d.edge("o2", "o3")
    hdr = ["", "Security group", "NACL"]
    rows = [("Level", "instance (ENI)", "subnet (one NACL per subnet)"),
            ("Rules", "allow only", "allow AND deny"),
            ("State", "stateful: return traffic auto-allowed", "stateless: return traffic must be allowed (ephemeral ports)"),
            ("Evaluation", "all rules evaluated", "in order, lowest number first, first match wins"),
            ("Applies to", "instances you attach it to", "every instance in the associated subnets"),
            ("Default", "custom SG: no inbound, all outbound", "default NACL: allow all · new custom NACL: deny all")]
    xs, ws = [20, 150, 470], [130, 320, 470]
    for c, (x, w) in enumerate(zip(xs, ws)):
        d.box(f"th{c}", x, 258, w, 24, hdr[c], "aws-security", size=10, bold=True, auto_icon=False, bold_first=False); square(d, f"th{c}")
        for r, cells in enumerate(rows):
            d.box(f"t{r}{c}", x, 282 + r * 26, w, 26, cells[c], "card", size=9, auto_icon=False, bold_first=False, bold=(c == 0)); square(d, f"t{r}{c}")
    d.group("eph", 20, 448, 920, 160, "NACL with ephemeral ports: web tier (public) talks to DB tier (private) on 3306", "purple", size=12)
    node(d, "web", 60, 490, "ec2-instance", "Web server\nephemeral port 50105", size=40, w=150, lsize=9)
    node(d, "db", 820, 490, "rds", "DB instance\nport 3306", size=40, w=120, lsize=9)
    d.box("wn", 200, 482, 260, 112, "Web-NACL\nOUT: TCP 3306 to DB subnet CIDR\nIN: TCP 1024-65535 from DB subnet\nCIDR (the reply on the ephemeral port)", "card", size=9, align="left", auto_icon=False)
    d.box("dn", 500, 482, 260, 112, "DB-NACL\nIN: TCP 3306 from web subnet CIDR\nOUT: TCP 1024-65535 to web subnet\nCIDR", "card", size=9, align="left", auto_icon=False)
    d.edge("web", "wn"); d.edge("wn", "dn", both=True); d.text("wdl", 440, 466, 80, 16, ":3306 ⇄ :50105", size=8); d.edge("dn", "db")
    d.box("tip", 20, 620, 920, 96, "Ephemeral ports and rules to remember\n"
          "• Client connects to a fixed port (443, 3306) and gets the reply on a random ephemeral port.  IANA & Windows 10 / Server 2008+: 49152-65535 · many Linux\n"
          "  kernels: 32768-60999 (docs list 32768-61000) · NAT gateway, ELB, Lambda: 1024-65535 → AWS: \"open 1024-65535\".  Create NACL rules for EACH target subnet CIDR.\n"
          "• NACL rule numbers 1-32766 (lower = higher precedence), last rule \"*\" denies, add rules in steps of 100.  #100 ALLOW 10.0.0.10/32 + #200 DENY same IP → allowed.\n"
          "• NACLs are the way to BLOCK one IP at the subnet level (SGs can't deny).  Don't modify the default NACL: create custom NACLs.", "exam", size=9, align="left")
    return d


def vpc_peering_endpoints():
    d = Diagram("vpc-07-peering-endpoints", 960, 720, "VPC peering (VPC ↔ VPC) and VPC endpoints (VPC → AWS services, privately)")
    d.group("pr", 20, 46, 380, 330, "VPC peering: NOT transitive", "purple", icon="vpc", size=12)
    node(d, "a", 180, 90, "vpc", "VPC-A", size=40, w=80)
    node(d, "b", 60, 230, "vpc", "VPC-B", size=40, w=80)
    node(d, "c", 300, 230, "vpc", "VPC-C", size=40, w=80)
    d.edge("a", "b", "A–B", both=True); d.edge("a", "c", "A–C", both=True); d.edge("b", "c", "B–C needed too", both=True, dashed=True)
    d.text("prt", 30, 300, 360, 72, "• Private connection over the AWS network, like one network\n• CIDRs must NOT overlap · update route tables in BOTH VPCs\n"
           "• Cross-account and cross-Region · reference a peer SG:\n  same Region only (cross-account OK)", size=9, align="left", valign="top")
    d.group("gw", 420, 46, 250, 330, "Gateway endpoint", "purple", icon="vpc-endpoints", size=12)
    node(d, "ge", 460, 90, "ec2-instance", "EC2 (private)", size=36, w=90, lsize=9)
    node(d, "gr", 590, 90, "route-table", "route: pl-id\n→ vpce-id", size=36, w=90, lsize=9)
    node(d, "gs", 520, 190, "s3", "S3 or DynamoDB", size=40, w=120, lsize=9)
    d.edge("ge", "gs"); d.edge("gr", "gs", dashed=True)
    d.text("gwt", 430, 262, 236, 110, "• A route-table TARGET (prefix list)\n• No security group\n• S3 and DynamoDB ONLY\n• FREE\n• Same Region; not from on-prem,\n  peered VPC or other Region", size=9, align="left", valign="top")
    d.group("if", 690, 46, 250, 330, "Interface endpoint (PrivateLink)", "purple", icon="privatelink", size=10)
    node(d, "ie", 730, 90, "ec2-instance", "EC2 (private)", size=36, w=90, lsize=9)
    node(d, "ieni", 860, 90, "eni", "ENI + SG\n(private IP)", size=36, w=90, lsize=9)
    node(d, "is", 790, 190, "sns", "Most AWS services\n(SNS, SQS, S3, DDB…)", size=40, w=140, lsize=9)
    d.edge("ie", "ieni"); d.edge("ieni", "is")
    d.text("ift", 700, 262, 236, 110, "• An ENI in your subnet: attach a SG\n• Private DNS name resolves to it\n• Most services (S3 and DynamoDB too)\n• $ per hour + $ per GB\n"
           "• Reachable from on-prem (VPN / DX),\n  other VPCs and other Regions", size=9, align="left", valign="top")
    d.group("why", 20, 388, 920, 150, "Why endpoints: every AWS service has a PUBLIC URL", "white", size=12)
    node(d, "l1", 50, 424, "lambda", "Lambda / EC2 in a\nprivate subnet", size=40, w=130, lsize=9)
    node(d, "n1", 260, 424, "nat-gateway", "Option 1: NAT GW\n+ IGW (public, $)", size=40, w=130, lsize=9)
    node(d, "v1", 470, 424, "vpc-endpoints", "Option 2: gateway\nendpoint (private, free)", size=40, w=140, lsize=9)
    node(d, "dd", 680, 424, "dynamodb", "DynamoDB", size=40, w=100, lsize=9)
    d.edge("l1", "n1", dashed=True); d.edge("n1", "dd", dashed=True, points=[(280, 410), (700, 410)]); d.edge("l1", "v1", points=[(70, 520), (490, 520)]); d.edge("v1", "dd")
    d.text("wt", 790, 420, 144, 110, "Endpoints are redundant,\nscale horizontally and\nremove the need for IGW /\nNAT GW to reach AWS\nservices.", size=9, align="left", valign="top")
    d.box("tip", 20, 550, 920, 156, "Exam\n"
          "• S3 or DynamoDB from inside the VPC → Gateway endpoint (preferred \"all the time\" at the exam, free).\n"
          "• S3 from on-premises (Site-to-Site VPN / Direct Connect), another VPC or another Region → Interface endpoint.\n"
          "• Endpoint not working? Check the VPC DNS settings (enableDnsSupport / enableDnsHostnames, private DNS) and the route tables.\n"
          "• Expose YOUR service privately to customer VPCs → AWS PrivateLink (endpoint service): Network Load Balancer on your side + interface endpoint (ENI) on theirs;\n"
          "  no peering, no internet, no NAT, no route tables.\n"
          "• Your notes' summary line \"VPC Peering: private access to S3, DynamoDB…\" describes VPC ENDPOINTS, not peering (see Corrections).", "exam", size=10, align="left")
    return d


def vpc_flow_logs():
    d = Diagram("vpc-08-flow-logs", 960, 700, "VPC Flow Logs: what they capture, the record format, and how to read ACCEPT / REJECT")
    d.group("lv", 20, 46, 300, 230, "Where and to where", "purple", icon="flow-logs", size=12)
    d.text("lvt", 32, 80, 284, 192, "• Levels: VPC, subnet, network interface (ENI)\n• Also AWS-managed ENIs: ELB, RDS,\n  ElastiCache, Redshift, WorkSpaces, NAT GW,\n  Transit Gateway, Cloud WAN\n"
           "• Destinations: S3, CloudWatch Logs,\n  Amazon Data Firehose\n• ACCEPT, REJECT or ALL traffic\n• Not logged: Amazon DNS, DHCP, 169.254.169.254\n  metadata, Time Sync, Windows activation", size=9, align="left", valign="top")
    d.group("fm", 340, 46, 600, 230, "Default format (version 2), in order", "purple", size=12)
    f = ["version", "account-id", "interface-id", "srcaddr", "dstaddr", "srcport", "dstport", "protocol", "packets", "bytes", "start", "end", "action", "log-status"]
    for i, name in enumerate(f):
        r, c = divmod(i, 5)
        d.box(f"f{i}", 352 + c * 116, 80 + r * 34, 112, 30, name, "card", size=9, auto_icon=False, bold_first=False, bold=name in ("srcaddr", "dstaddr", "srcport", "dstport", "action")); square(d, f"f{i}")
    d.text("fmt", 352, 186, 580, 86, "• srcaddr & dstaddr → find the problematic IP · srcport & dstport → the problematic port\n• action → ACCEPT / REJECT because of a security group or NACL\n"
           "• Analytics on usage patterns or malicious behaviour; query with Athena (S3) or\n  CloudWatch Logs Insights", size=9, align="left", valign="top")
    d.group("ts", 20, 288, 920, 120, "Troubleshoot SG vs NACL from the ACTION field (SG = stateful, NACL = stateless)", "aws-security", size=12)
    d.box("t1", 34, 320, 440, 76, "Incoming requests\n• Inbound REJECT → NACL or SG\n• Inbound ACCEPT, outbound REJECT → NACL", "card", size=10, align="left", auto_icon=False)
    d.box("t2", 488, 320, 440, 76, "Outgoing requests\n• Outbound REJECT → NACL or SG\n• Outbound ACCEPT, inbound REJECT → NACL", "card", size=10, align="left", auto_icon=False)
    d.group("ar", 20, 420, 920, 150, "Architectures", "white", size=12)
    node(d, "a1", 40, 456, "flow-logs", "Flow Logs", size=36, w=80, lsize=9)
    node(d, "a2", 170, 456, "cloudwatch-logs", "CloudWatch Logs", size=36, w=100, lsize=9)
    node(d, "a3", 300, 456, "cloudwatch", "Contributor Insights\n(top-10 IPs)", size=36, w=120, lsize=9)
    d.edge("a1", "a2"); d.edge("a2", "a3")
    node(d, "b2", 470, 456, "cloudwatch-logs", "Metric filter\n(SSH, RDP…)", size=36, w=100, lsize=9)
    node(d, "b3", 590, 456, "cw-alarm", "CW alarm", size=36, w=80, lsize=9)
    node(d, "b4", 690, 456, "sns", "SNS", size=36, w=60, lsize=9)
    d.edge("b2", "b3"); d.edge("b3", "b4")
    node(d, "c1", 790, 456, "s3-bucket", "S3 →", size=30, w=50, lsize=9)
    node(d, "c2", 840, 456, "athena", "Athena →", size=30, w=60, lsize=9)
    node(d, "c3", 895, 456, "quicksight", "QuickSight", size=30, w=70, lsize=9)
    d.text("art", 34, 524, 900, 40, "Flow Logs → CloudWatch Logs → Contributor Insights · → metric filter → alarm → SNS · → S3 → Athena → QuickSight", size=9, italic=True)
    d.box("tip", 20, 582, 920, 104, "Permissions to publish to CloudWatch Logs (docs)\n"
          "• IAM service role trusted by vpc-flow-logs.amazonaws.com with logs:CreateLogGroup, logs:CreateLogStream, logs:PutLogEvents,\n"
          "  logs:DescribeLogGroups, logs:DescribeLogStreams.   (Your notes: \"logs:CreateLogsGroup, logs:CreateStream, log:PutLogEvents\" → wrong names.)\n"
          "• Flow logs are metadata, not packet contents (packets → Traffic Mirroring).  Can't change a flow log after creation: delete and recreate.\n"
          "• Exam: \"which IP is hammering port 22?\" → flow logs + Contributor Insights / Athena.  GuardDuty reads flow logs for threats without you enabling them.", "exam", size=9, align="left")
    return d


def vpc_s2s_vpn():
    d = Diagram("vpc-09-site-to-site-vpn-cloudhub", 960, 600, "AWS Site-to-Site VPN (over the internet) and AWS VPN CloudHub")
    d.group("aws", 20, 46, 420, 300, "AWS: VPC", "white", icon="vpc", size=12)
    d.group("ps", 40, 84, 220, 150, "Private subnet", "aws-private", icon="private-subnet", size=11)
    node(d, "e", 110, 120, "ec2-instance", "EC2 (SG allows ICMP\nfrom on-prem to ping)", size=40, w=170, lsize=9)
    d.box("rt", 40, 250, 220, 80, "Route table\nRoute Propagation ENABLED\nfor the VGW (important step!)", "card", size=9, align="left", icon="route-table", icon_size=26, bold_first=True)
    node(d, "vgw", 330, 150, "vpn", "Virtual private\ngateway (VGW)\ncustom ASN possible", size=44, w=130, lsize=9)
    d.edge("e", "vgw")
    d.group("dc", 520, 46, 420, 300, "Corporate data center", "gray", icon="corp-dc", size=12)
    node(d, "cgw", 560, 150, "router", "Customer gateway\ndevice (public IP)", size=44, w=140, lsize=9)
    node(d, "nat", 720, 150, "router", "or behind a NAT-T\ndevice → use the NAT\ndevice's public IP", size=44, w=150, lsize=9)
    node(d, "srv", 870, 150, "server", "Servers", size=40, w=80, lsize=9)
    d.edge("vgw", "cgw", "VPN connection\n2 IPsec tunnels", both=True)
    d.text("dct", 532, 250, 400, 88, "• Customer gateway (CGW) = the AWS resource describing your\n  software app or physical device on the customer side\n• Use its public internet-routable IP; behind NAT with NAT\n"
           "  traversal (NAT-T) → the NAT device's public IP", size=9, align="left", valign="top")
    d.group("hub", 20, 358, 920, 130, "AWS VPN CloudHub: hub-and-spoke between your sites", "purple", icon="vpn", size=12)
    node(d, "hvgw", 420, 394, "vpn", "ONE VGW", size=40, w=80, lsize=9)
    for i, x in enumerate([90, 230, 640, 780]):
        node(d, f"s{i}", x, 394, "corp-dc", f"Customer\nnetwork {i + 1}", size=36, w=90, lsize=9)
        d.edge(f"s{i}", "hvgw", dashed=True)
    d.box("tip", 20, 500, 920, 86, "Remember\n"
          "• VPN = encrypted, over the PUBLIC internet, set up in minutes.  1.25 Gbps per tunnel (default); newer 5 Gbps \"Large Bandwidth Tunnels\" only on Transit Gateway / Cloud WAN.\n"
          "• CloudHub: several VPN connections on the SAME VGW + dynamic routing (BGP) + route tables → sites talk to each other; low-cost primary or backup link.\n"
          "• Newer (Nov 2025): Site-to-Site VPN Concentrator = one Transit Gateway attachment shared by many low-bandwidth sites.", "exam", size=9, align="left")
    return d


def vpc_direct_connect():
    d = Diagram("vpc-10-direct-connect", 960, 800, "AWS Direct Connect (DX): a dedicated private line from your data center to AWS")
    d.group("reg", 20, 46, 330, 250, "Region", "white", icon="region", dashed=True, size=12)
    d.group("vpc", 36, 82, 200, 140, "VPC (private subnet)", "white", icon="vpc", size=11)
    node(d, "e", 70, 120, "ec2-instance", "EC2", size=36, w=60, lsize=9)
    node(d, "vgw", 160, 120, "vpn", "VGW", size=36, w=60, lsize=9)
    node(d, "s3", 70, 236, "s3", "S3, Glacier\n(public)", size=30, w=90, lsize=9)
    d.group("loc", 380, 46, 260, 250, "AWS Direct Connect location", "gray", icon="direct-connect", size=11)
    node(d, "ep", 410, 120, "router", "AWS DX\nendpoint\n(AWS cage)", size=36, w=80, lsize=9)
    node(d, "pr", 540, 120, "router", "Customer or\npartner router\n(cage)", size=36, w=90, lsize=9)
    d.group("dc", 670, 46, 270, 250, "Corporate data center", "gray", icon="corp-dc", size=11)
    node(d, "cr", 760, 120, "firewall", "Customer router /\nfirewall", size=40, w=130, lsize=9)
    d.edge("vgw", "ep", "private VIF (VLAN 1)"); d.edge("s3", "ep", "public VIF (VLAN 2)", dashed=True)
    d.edge("ep", "pr", "cross connect"); d.edge("pr", "cr")
    d.text("dxt", 690, 190, 246, 100, "• Access public (S3) AND private\n  (EC2) on the same connection\n• IPv4 and IPv6\n• Use cases: more bandwidth,\n  consistent latency, hybrid", size=9, align="left", valign="top")
    hdr = ["Connection type", "Speeds (docs)", "How you get it"]
    rows = [("Dedicated", "1, 10, 100, 400 Gbps", "physical Ethernet port for one customer; request to AWS, completed by DX partners"),
            ("Hosted", "50, 100, 200, 300, 400, 500 Mbps,\n1, 2, 5, 10, 25 Gbps", "request via a DX partner; capacity added / removed on demand")]
    xs, ws = [20, 200, 440], [180, 240, 500]
    for c, (x, w) in enumerate(zip(xs, ws)):
        d.box(f"th{c}", x, 308, w, 24, hdr[c], "purple", size=10, bold=True, auto_icon=False, bold_first=False); square(d, f"th{c}")
        for r, cells in enumerate(rows):
            d.box(f"t{r}{c}", x, 332 + r * 40, w, 40, cells[c], "card", size=9, auto_icon=False, bold_first=False, bold=(c == 0)); square(d, f"t{r}{c}")
    d.text("lead", 20, 414, 920, 18, "Lead time is often longer than 1 month for a new connection → need it next week? Use Site-to-Site VPN.", size=10, bold=True)
    d.group("gw", 20, 440, 450, 140, "Direct Connect gateway", "purple", icon="direct-connect", size=11)
    d.text("gwt", 32, 472, 430, 104, "• One DX to one or more VPCs in MANY Regions\n  (course slide: same account)\n• Global resource: up to 20 VGWs, or 6 transit\n"
           "  gateways (transit VIF), per DX gateway\n• Example: us-east-1 10.0.0.0/16 + us-west-1\n  172.16.0.0/16 over one DX connection", size=9, align="left", valign="top")
    d.group("enc", 490, 440, 450, 140, "Encryption", "aws-security", icon="padlock", size=11)
    d.text("enct", 502, 472, 430, 104, "• Data in transit is NOT encrypted, but it is private\n• DX + VPN = IPsec-encrypted private connection\n  (extra security, slightly more complex)\n"
           "• Newer: MACsec (layer 2 encryption) on dedicated\n  10 / 100 / 400 Gbps at selected locations", size=9, align="left", valign="top")
    d.group("res", 20, 592, 920, 120, "Resiliency for critical workloads", "purple", size=11)
    d.text("rest", 32, 624, 900, 84, "• High resiliency (SLA 99.9%): one connection at EACH of two DX locations.\n"
           "• Maximum resiliency (SLA 99.99%): separate connections on separate devices in MORE THAN ONE location (2 per location × 2 locations).\n"
           "• Backup: a second DX (expensive) or a Site-to-Site VPN connection if the primary DX fails.  A LAG on one device is NOT an HA strategy.", size=9, align="left", valign="top")
    d.box("tip", 20, 724, 920, 62, "Exam\n"
          "• \"Dedicated, consistent, private, high bandwidth\" → DX.  \"Encrypted\" → DX + VPN.  \"Quick / cheap backup\" → Site-to-Site VPN.  \"Many Regions\" → DX gateway.\n"
          "• Egress from AWS over DX is cheaper than over the internet, cheapest when the DX location is in the same Region.", "exam", size=9, align="left")
    return d


def vpc_tgw():
    d = Diagram("vpc-11-transit-gateway", 960, 640, "Transit Gateway: transitive hub-and-spoke for VPCs, VPN and Direct Connect")
    d.group("hub", 20, 46, 500, 330, "Hub and spoke (star)", "purple", icon="transit-gateway", size=12)
    node(d, "tgw", 230, 180, "transit-gateway", "Transit Gateway", size=56, w=120)
    for i, (x, y) in enumerate([(60, 90), (400, 90), (60, 270), (400, 270)]):
        node(d, f"v{i}", x, y, "vpc", f"VPC {i + 1}", size=36, w=80, lsize=9)
        d.edge(f"v{i}", "tgw")
    node(d, "dx", 230, 80, "direct-connect", "DX gateway", size=36, w=100, lsize=9)
    node(d, "cg", 230, 300, "router", "Customer gateway\n(VPN connection)", size=36, w=130, lsize=9)
    d.edge("dx", "tgw"); d.edge("cg", "tgw")
    d.group("f", 540, 46, 400, 330, "Facts", "purple", size=12)
    d.text("ft", 552, 80, 380, 292, "• Transitive peering between thousands of VPCs and\n  on-premises (up to 5,000 attachments per TGW)\n• Regional resource, can work cross-Region:\n  peer Transit Gateways across Regions\n"
           "• Share cross-account with Resource Access\n  Manager (RAM)\n• TGW route tables: limit which VPC can talk to which\n• Works with Direct Connect gateway and VPN\n"
           "• Supports IP MULTICAST (no other AWS service does)\n• Up to 100 Gbps per VPC attachment per AZ (docs)\n• Pay per attachment hour + per GB processed\n"
           "• Share one Direct Connect between accounts:\n  DX → transit VIF → DX gateway → TGW (shared by RAM)", size=9, align="left", valign="top")
    d.group("ecmp", 20, 388, 920, 160, "Site-to-Site VPN ECMP (equal-cost multi-path): more VPN bandwidth", "purple", size=12)
    d.text("ec1", 32, 420, 420, 124, "• Routing strategy: forward a packet over several\n  equally good paths\n• Use case: several Site-to-Site VPN connections to\n  increase bandwidth to AWS\n"
           "• Needs dynamic routing (BGP); not with static routes", size=9, align="left", valign="top")
    hdr = ["VPN to virtual private gateway", "VPN to transit gateway (ECMP)"]
    body = ["1 VPN connection (2 tunnels) = 1.25 Gbps\n(only one tunnel used, no ECMP)\nOne VPC per VPN connection",
            "1x = 2.5 Gbps (2 tunnels used)\n2x = 5.0 Gbps · 3x = 7.5 Gbps\nmany VPCs\n+ per GB of TGW processed data"]
    for i in range(2):
        d.box(f"eh{i}", 470 + i * 230, 420, 228, 24, hdr[i], "purple", size=9, bold=True, auto_icon=False, bold_first=False); square(d, f"eh{i}")
        d.box(f"eb{i}", 470 + i * 230, 444, 228, 92, body[i], "card", size=9, auto_icon=False, bold_first=False); square(d, f"eb{i}")
    d.box("tip", 20, 560, 920, 66, "Exam\n"
          "• \"Many VPCs + on-prem, full mesh is too complex, transitive routing\" → Transit Gateway.  \"Two VPCs only, cheapest\" → VPC peering.\n"
          "• \"Increase Site-to-Site VPN bandwidth\" → TGW + several VPN connections with ECMP.  \"Multicast\" → Transit Gateway.", "exam", size=10, align="left")
    return d


def vpc_mirroring_ipv6():
    d = Diagram("vpc-12-mirroring-ipv6-egress-only", 960, 800, "Traffic Mirroring, IPv6 in a VPC, and the egress-only internet gateway")
    d.group("tm", 20, 46, 920, 190, "VPC Traffic Mirroring: copy packets to security appliances you manage", "purple", size=12)
    node(d, "sa", 50, 90, "eni", "Source A (ENI)", size=36, w=100, lsize=9)
    node(d, "sb", 50, 170, "eni", "Source B (ENI)", size=36, w=100, lsize=9)
    d.box("flt", 200, 120, 170, 60, "Traffic mirror filter\n(optional: only packets of\ninterest, truncate packets)", "card", size=9, auto_icon=False)
    node(d, "nlb", 440, 120, "nlb", "Target: ENI, NLB or\nGWLB endpoint (newer)", size=40, w=150, lsize=9)
    node(d, "asg", 620, 120, "ec2-instances", "ASG of EC2 with\nsecurity appliances", size=40, w=130, lsize=9)
    d.edge("sa", "flt", "in + out"); d.edge("sb", "flt"); d.edge("flt", "nlb", "VXLAN UDP 4789"); d.edge("nlb", "asg")
    d.text("tmt", 760, 80, 176, 150, "• Source and target in\n  the same VPC or other\n  VPCs (peering) and other\n  accounts\n• Use cases: content\n  inspection, threat\n  monitoring, troubleshooting", size=9, align="left", valign="top")
    d.group("v6", 20, 248, 450, 230, "IPv6", "purple", size=12)
    d.text("v6t", 32, 280, 430, 194, "• IPv4: ~4.3 billion addresses (exhausted soon); IPv6:\n  3.4 × 10^38 · 8 groups x:x:x:x:x:x:x:x (hex 0000-ffff)\n"
           "• :: all zero · 2001:db8:: last 6 zero · ::1234:5678 first 6\n  zero · 2001:db8::1234:5678 middle 4 zero\n• Every Amazon-provided IPv6 address is public and\n"
           "  internet-routable (newer: private IPv6 via IPAM)\n• A VPC can't drop IPv4: enable IPv6 = DUAL-STACK;\n  instances get a private IPv4 + a public IPv6\n"
           "  (newer: IPv6-only SUBNETS exist, VPC still has IPv4)\n• Can't launch an instance? No free IPv4 in the subnet\n  → add an IPv4 CIDR + new subnet", size=9, align="left", valign="top")
    d.group("eo", 490, 248, 450, 230, "Egress-only internet gateway (IPv6 only)", "purple", icon="igw", size=12)
    node(d, "pub6", 520, 290, "ec2-instance", "Public subnet\n2001:db8::b1c2", size=36, w=110, lsize=9)
    node(d, "priv6", 790, 290, "ec2-instance", "Private subnet\n2001:db8::e1c3", size=36, w=110, lsize=9)
    node(d, "ig6", 520, 380, "igw", "IGW: initiate\nboth ways", size=36, w=100, lsize=9)
    node(d, "eo6", 790, 380, "igw", "Egress-only IGW: internet\ncan't initiate", size=36, w=150, lsize=9)
    d.edge("pub6", "ig6", both=True, points=[(600, 308), (600, 398)]); d.edge("priv6", "eo6", points=[(880, 308), (880, 398)])
    d.text("eot", 640, 300, 140, 120, "Like a NAT gateway,\nbut for IPv6: outbound\nonly. IPv6 needs no\nNAT (public anyway).\nUpdate route tables.", size=9, align="left", valign="top")
    hdr = ["Route table", "Destination → target"]
    rows = [("Public subnet", "10.0.0.0/16 local · 2001:db8:1234:1a00::/56 local · 0.0.0.0/0 → igw-id · ::/0 → igw-id"),
            ("Private subnet", "10.0.0.0/16 local · 2001:db8:1234:1a00::/56 local · 0.0.0.0/0 → nat-gateway-id · ::/0 → eigw-id")]
    for c, (x, w) in enumerate(zip([20, 160], [140, 780])):
        d.box(f"rh{c}", x, 490, w, 24, hdr[c], "purple", size=10, bold=True, auto_icon=False, bold_first=False); square(d, f"rh{c}")
        for r, cells in enumerate(rows):
            d.box(f"rr{r}{c}", x, 514 + r * 30, w, 30, cells[c], "card", size=9, auto_icon=False, bold_first=False, bold=(c == 0)); square(d, f"rr{r}{c}")
    d.text("ipv", 20, 580, 920, 34, "Example VPC: IPv4 10.0.0.0/16 + IPv6 2001:db8:1234:1a00::/56 · public subnet 10.0.0.0/24 + …1a00::/64 (web server, EIP 198.51.100.1)\n"
           "· private subnet 10.0.1.0/24 + …1a02::/64.  Private IPv4 traffic leaves through the NAT gateway, private IPv6 traffic through the egress-only IGW.", size=9, align="left")
    d.box("tip", 20, 624, 920, 162, "Exam\n"
          "• \"IPv6 instances must reach the internet but not be reachable from it\" → egress-only internet gateway (NOT a NAT gateway).\n"
          "• \"Copy / inspect real packets\" → Traffic Mirroring.  \"Metadata about IP flows\" → VPC Flow Logs.\n"
          "• \"Subnet out of addresses\" → it's IPv4 (5 reserved per subnet), not IPv6.\n"
          "• Your summary line \"Egress-only IGW: link a NAT Gateway\" → it is LIKE a NAT gateway for IPv6; it is not linked to one.\n"
          "• Internet gateway gives both IPv4 and IPv6 internet access; NAT gateway is for IPv4 targets (plus NAT64 for IPv6-only clients reaching IPv4).",
          "exam", size=10, align="left")
    return d


def vpc_costs():
    d = Diagram("vpc-13-network-costs", 960, 790, "Networking costs per GB (course, simplified, us-east-1 examples)")
    d.group("reg", 20, 46, 620, 200, "Region", "white", icon="region", dashed=True, size=12)
    for i, x in enumerate([40, 250]):
        d.group(f"az{i}", x, 80, 190, 150, f"AZ {i + 1}", "az", dashed=True, size=10)
    node(d, "e1", 70, 110, "ec2-instance", "EC2", size=34, w=60, lsize=9)
    node(d, "e2", 160, 110, "ec2-instance", "EC2", size=34, w=60, lsize=9)
    node(d, "e3", 320, 110, "ec2-instance", "EC2", size=34, w=60, lsize=9)
    d.edge("e1", "e2"); d.text("l12", 44, 176, 180, 30, "same AZ: free (private IP)", size=9)
    d.edge("e2", "e3"); d.text("l23", 256, 168, 180, 44, "AZ1 → AZ2 (cross-AZ):\n$0.01 private IP,\n$0.02 public IP / Elastic IP", size=9)
    d.group("reg2", 460, 80, 170, 150, "Other Region", "white", icon="region", dashed=True, size=10)
    node(d, "e4", 530, 120, "ec2-instance", "EC2", size=34, w=60, lsize=9)
    d.edge("e3", "e4"); d.text("l34", 470, 180, 150, 20, "inter-Region: $0.02", size=9)
    d.text("r1", 660, 60, 280, 186, "• Use PRIVATE IPs instead of public IPs\n  for savings and better network\n  performance\n• Use the same AZ for maximum savings\n  (at the cost of high availability)\n"
           "• Traffic inside one AZ over private IP:\n  free", size=10, align="left", valign="top")
    d.group("eg", 20, 258, 920, 120, "Minimizing egress cost: egress (AWS → outside) costs, ingress (→ AWS) is typically free", "purple", size=11)
    d.text("egt", 32, 290, 900, 84, "• Bad: the 100 MB DB query result leaves AWS to an on-prem app → you pay egress on 100 MB.\n"
           "• Good: run the application in AWS, only the 50 KB result leaves → egress minimized.  Keep as much internet traffic inside AWS as possible.\n"
           "• Direct Connect locations co-located in the same AWS Region → lower egress cost.", size=10, align="left", valign="top")
    d.group("s3", 20, 390, 455, 220, "S3 data transfer pricing (course: analysis for USA)", "aws-storage", icon="s3", size=11)
    d.text("s3t", 32, 422, 436, 184, "• S3 ingress (from internet): free\n• S3 → internet: $0.09 / GB\n• S3 Transfer Acceleration: +$0.04 to $0.08 / GB on top,\n"
           "  50-500% faster transfers\n• S3 → CloudFront: $0.00 / GB\n• CloudFront → internet: $0.085 / GB (a bit cheaper than\n  S3), caching = lower latency, S3 request costs ~7x lower\n"
           "• S3 Cross-Region Replication: $0.02 / GB\n• Mumbai (ap-south-1) rates differ: check the S3 pricing page", size=9, align="left", valign="top")
    d.group("nat", 485, 390, 455, 220, "NAT gateway vs gateway VPC endpoint (us-east-1)", "purple", icon="vpc-endpoints", size=11)
    d.text("natt", 497, 422, 436, 184, "Private subnet 1 → NAT GW → IGW → S3\n• $0.045 per NAT gateway hour\n• $0.045 per GB processed by the NAT gateway\n"
           "• + $0.09 / GB data transfer out to S3 cross-Region\n  ($0.00 to S3 in the same Region)\n\nPrivate subnet 2 → gateway endpoint → S3\n"
           "• No cost for using the gateway endpoint\n• $0.01 / GB data transfer in/out (same Region, course)", size=9, align="left", valign="top")
    d.box("tip", 20, 622, 920, 154, "Exam\n"
          "• \"Cut the NAT gateway bill for S3 / DynamoDB traffic\" → gateway VPC endpoint (free, route table entry).\n"
          "• \"Cheapest cross-AZ design\" → same AZ + private IPs (but you lose HA).  \"Reduce egress to users\" → CloudFront in front of S3.\n"
          "• Prices are course examples (us-east-1); real prices depend on the Region and change.  For Mumbai, open the S3 / VPC pricing pages and pick\n"
          "  Asia Pacific (Mumbai).\n"
          "• Your note had the heading \"S3 Data Transfer Pricing – Analysis for mumbai\" with nothing under it; the slide is the USA analysis above.", "exam", size=9, align="left")
    return d


def vpc_network_firewall():
    d = Diagram("vpc-14-network-firewall", 960, 620, "Network protection on AWS and AWS Network Firewall (protect the whole VPC)")
    d.group("seen", 20, 46, 300, 250, "Already seen", "aws-security", size=12)
    items = [("nacl", "NACLs (subnet)"), ("firewall", "Security groups (ENI)"), ("waf", "AWS WAF (malicious\nHTTP requests)"),
             ("shield", "Shield / Shield Advanced\n(DDoS)"), ("firewall-manager", "Firewall Manager\n(across accounts)")]
    for i, (ic, lab) in enumerate(items):
        row(d, f"s{i}", 28, 78 + i * 42, 286, ic, lab, h=40, isize=28, size=9)
    d.group("nf", 340, 46, 600, 250, "AWS Network Firewall: the entire VPC, Layer 3 to Layer 7", "aws-security", icon="network-firewall", size=12)
    node(d, "nfi", 590, 84, "network-firewall", "Network Firewall\n(firewall endpoints)", size=44, w=150, lsize=9)
    paths = [("internet", "Inbound from /\noutbound to internet", 380), ("vpc", "VPC to VPC\n(peered VPC)", 520), ("direct-connect", "Direct Connect", 680), ("site-to-site-vpn", "Site-to-Site VPN\n(corporate DC)", 820)]
    for i, (ic, lab, x) in enumerate(paths):
        node(d, f"p{i}", x, 190, ic, lab, size=36, w=130, lsize=9)
        d.edge(f"p{i}", "nfi", both=True)
    d.text("nft", 354, 254, 580, 38, "Any direction can be inspected.  Course: built on Gateway Load Balancer.  Rules managed centrally\ncross-account by Firewall Manager for many VPCs.", size=9, align="left", valign="top")
    d.group("fg", 20, 308, 920, 200, "Fine-grained controls", "aws-security", size=12)
    d.text("fgt", 32, 340, 440, 164, "• Supports 1000s of rules\n• IP & port: e.g. filter 10,000s of IPs\n• Protocol: e.g. block SMB for outbound traffic\n"
           "• Stateful domain list rule groups: only allow\n  outbound to *.mycorp.com or a third-party repo\n• General pattern matching with regex", size=10, align="left", valign="top")
    d.text("fgt2", 482, 340, 450, 164, "• Traffic filtering: allow, drop or alert on matches\n• Active flow inspection: intrusion prevention (IPS),\n  like Gateway Load Balancer but all managed by AWS\n"
           "• Logs of rule matches → S3, CloudWatch Logs,\n  Data Firehose\n• Docs: Suricata-compatible stateful rules,\n  stateless + stateful engines", size=10, align="left", valign="top")
    d.box("tip", 20, 520, 920, 86, "Which tool?\n"
          "• Block one IP at the subnet → NACL.  Allow ports per instance → security group.  SQL injection / XSS on ALB, CloudFront, API Gateway → WAF.\n"
          "• Inspect / filter ALL traffic of a VPC (domains, protocols, IPS) → Network Firewall.  Same rules in every account → Firewall Manager.\n"
          "• Your own third-party appliances, transparently → Gateway Load Balancer (ELB sheet).", "exam", size=10, align="left")
    return d


VPC = [vpc_landscape, vpc_cidr, vpc_igw_bastion, vpc_nat, vpc_regional_nat, vpc_sg_nacl, vpc_peering_endpoints, vpc_flow_logs,
       vpc_s2s_vpn, vpc_direct_connect, vpc_tgw, vpc_mirroring_ipv6, vpc_costs, vpc_network_firewall]


# ---- sheet 22: Disaster Recovery & Migration ---------------------------------------------------------------

def _table(d, pfx, x0, y0, hdr, rows, ws, rh=34, hcolor="aws-migration", size=9, hh=24):
    xs = [x0]
    for w in ws[:-1]:
        xs.append(xs[-1] + w)
    for c, (x, w) in enumerate(zip(xs, ws)):
        d.box(f"{pfx}h{c}", x, y0, w, hh, hdr[c], hcolor, size=10, bold=True, auto_icon=False, bold_first=False); square(d, f"{pfx}h{c}")
        for r, cells in enumerate(rows):
            d.box(f"{pfx}{r}_{c}", x, y0 + hh + r * rh, w, rh, cells[c], "card", size=size, auto_icon=False,
                  bold_first=False, bold=(c == 0)); square(d, f"{pfx}{r}_{c}")
    return y0 + hh + len(rows) * rh


def dr_landscape():
    d = Diagram("dr-01-dr-migration-landscape", 1100, 650, "Disaster Recovery & Migration: the whole section on one page")
    d.group("dr", 20, 46, 520, 420, "Disaster recovery (DR)", "aws-storage", size=12)
    d.text("drk", 32, 76, 500, 56, "Three kinds: on-prem → on-prem (traditional, very expensive) ·\non-prem → AWS (hybrid recovery) · AWS Region A → AWS Region B.\nDefine RPO (how much data you may lose) and RTO (how long you may be down).", size=9, align="left", valign="top")
    node(d, "rpo", 60, 140, "rpo", "RPO", size=36, w=60, lsize=9)
    node(d, "rto", 150, 140, "rto", "RTO", size=36, w=60, lsize=9)
    d.text("strat", 220, 138, 310, 60, "4 strategies, cheapest/slowest → dearest/fastest:\nBackup & Restore → Pilot Light →\nWarm Standby → Multi-Site (active/active)", size=9, align="left", valign="top")
    row(d, "r1", 40, 210, 240, "aws-backup", "AWS Backup (central backups,\nVault Lock = WORM)")
    row(d, "r2", 290, 210, 240, "drs", "Elastic Disaster Recovery (DRS):\nblock-level replication, failback")
    row(d, "r3", 40, 260, 240, "route53", "Route 53 / ARC: move DNS\nRegion → Region")
    row(d, "r4", 290, 260, 240, "aurora", "Aurora Global Database,\nRDS cross-Region replicas")
    row(d, "r5", 40, 310, 240, "cloudformation", "CloudFormation / Beanstalk:\nre-create the environment")
    row(d, "r6", 290, 310, 240, "fis", "Chaos: Netflix Simian Army;\nAWS: Fault Injection Service")
    row(d, "r7", 40, 360, 240, "snowball", "From on-prem: Snowball /\nStorage Gateway")
    row(d, "r8", 290, 360, 240, "site-to-site-vpn", "Site-to-Site VPN as the\nbackup for Direct Connect")
    d.text("drn", 32, 414, 500, 44, "Exam: given an RPO / RTO and a budget → pick the cheapest strategy that meets it.", size=9, bold=True, align="left", valign="top")
    d.group("mg", 560, 46, 520, 420, "Migration", "aws-migration", size=12)
    row(d, "m1", 580, 80, 240, "app-discovery", "Application Discovery Service:\nplan (agentless / agent)")
    row(d, "m2", 830, 80, 240, "migration-hub", "Migration Hub: track\n(both closed to new: 7 Nov 2025)")
    row(d, "m3", 580, 140, 240, "mgn", "Application Migration Service\n(MGN): servers, lift-and-shift")
    row(d, "m4", 830, 140, 240, "dms", "DMS: databases, source stays\nonline, full load + CDC")
    row(d, "m5", 580, 200, 240, "schema", "SCT / DMS Schema Conversion:\nschema for a different engine")
    row(d, "m6", 830, 200, 240, "aurora", "RDS / external MySQL, PostgreSQL\n→ Aurora (snapshot, replica, S3)")
    row(d, "m7", 580, 260, 240, "ec2-ami", "VM Import/Export: VM ⇄ AMI,\nDR repository for VMs")
    row(d, "m8", 830, 260, 240, "vmware-cloud", "VMware Cloud on AWS (Broadcom)\n/ Amazon EVS (newer)")
    row(d, "m9", 580, 320, 240, "snowball", "Big one-time data: Snowball\n(~1 week end to end)")
    row(d, "m10", 830, 320, 240, "direct-connect", "Ongoing: VPN / DX + DMS\nor DataSync")
    d.text("mgn2", 572, 378, 500, 80, "Newer than the course: MGN is now called \"AWS Transform MGN\"; AWS Transform\nreplaces Migration Hub / Discovery for new customers; DMS Serverless; SCT is\n\"legacy\" (AWS recommends DMS Schema Conversion); Snowball Edge closed to\nnew customers (7 Nov 2025).", size=9, align="left", valign="top")
    d.box("tip", 20, 484, 1060, 150, "Which service when (one line each)\n"
          "• Back up many AWS services from one place, cross-Region / cross-account, nobody may delete → AWS Backup + Vault Lock (compliance mode).\n"
          "• Recover on-prem or EC2 servers into AWS within minutes, RPO seconds, low cost → AWS Elastic Disaster Recovery (DRS).\n"
          "• Move live servers to AWS with minimal downtime (rehost / lift-and-shift) → AWS Application Migration Service (MGN).\n"
          "• Move a database while it stays online, keep syncing changes → DMS (full load + CDC).  Different engine → also convert the schema (SCT / DMS Schema Conversion).\n"
          "• RDS MySQL / PostgreSQL → Aurora → snapshot restore, or an Aurora read replica promoted when lag = 0.  External MySQL → Percona XtraBackup in S3 (faster) or mysqldump.\n"
          "• Plan a migration: what servers, how busy, what talks to what → Application Discovery Service (data shown in Migration Hub).\n"
          "• Keep VMware tools, run in AWS → VMware Cloud on AWS.  Bring VM images in and out → VM Import/Export.\n"
          "• 200 TB over 100 Mbps = 185 days → Snowball (~1 week).  Lowest RTO + RPO, money no object → Multi-Site active/active.",
          "exam", size=9, align="left")
    return d


def dr_rpo_rto():
    d = Diagram("dr-02-rpo-rto-strategies", 1100, 640, "RPO and RTO, and the four DR strategies on one scale")
    d.box("past", 40, 60, 380, 40, "← data written before the disaster", "card", size=10, auto_icon=False)
    d.box("dis", 440, 52, 200, 56, "DISASTER", "red", size=14, bold=True, auto_icon=False)
    d.box("fut", 660, 60, 400, 40, "back up and running → ", "card", size=10, auto_icon=False)
    node(d, "rpo", 230, 120, "rpo", "RPO = data loss\n(time from the last good\nrecovery point to the disaster)", size=40, w=220, lsize=9)
    node(d, "rto", 830, 120, "rto", "RTO = downtime\n(time from the disaster to\nservice restored)", size=40, w=220, lsize=9)
    d.edge("rpo", "dis", "how far back?", dashed=True)
    d.edge("dis", "rto", "how long down?", dashed=True)
    d.text("def", 40, 230, 1020, 40, "Docs (Well-Architected): RTO = \"maximum acceptable delay between the interruption of service and restoration of service\".\n"
           "RPO = \"maximum acceptable time after the last data recovery point\".  Lower RPO / RTO = more money.", size=9, align="left", valign="top")
    hdr = ["Strategy", "What runs in the DR site", "RPO (docs)", "RTO (docs)", "Cost"]
    rows = [("Backup & Restore", "nothing; only backups (snapshots, S3, Glacier, AWS Backup)", "hours", "24 hours or less", "$"),
            ("Pilot Light", "data layer live + replicated; app servers switched off / not deployed", "minutes", "tens of minutes", "$$"),
            ("Warm Standby", "full system, scaled down but working; scale up on failover", "seconds", "minutes", "$$$"),
            ("Multi-Site / Hot Site\n(active/active)", "full production scale in both sites, both take traffic", "near zero", "potentially zero", "$$$$")]
    y = _table(d, "t", 40, 284, hdr, rows, [190, 450, 120, 160, 100], rh=33, hcolor="aws-storage")
    d.box("arrow", 40, y + 10, 1020, 30, "→  faster RTO / lower RPO, more cost and complexity  →", "blue", size=11, bold=True, auto_icon=False)
    d.box("tip", 40, y + 54, 1020, 92, "Exam\n"
          "• Hot standby (docs) = recovery Region at full capacity but serving no traffic until failover.  Elastic Disaster Recovery = RPO seconds / RTO minutes\n"
          "  at pilot-light cost.  Backup & Restore with PITR can get RPO down to ~5 minutes.\n"
          "• Course wording: Multi-Site = \"very low RTO (minutes or seconds), very expensive\".  The numbers in this table are from the Well-Architected Reliability pillar\n"
          "  (REL13-BP02); the DR whitepaper only says \"near zero\" for active/active.", "exam", size=9, align="left")
    return d


def dr_backup_pilot():
    d = Diagram("dr-03-backup-restore-pilot-light", 1100, 600, "Backup & Restore (high RPO) vs Pilot Light (small core always on)")
    d.group("br", 20, 46, 520, 460, "Backup & Restore", "aws-storage", size=12)
    d.group("dc1", 36, 84, 150, 300, "Corporate DC", "gray", icon="corp-dc", size=10)
    node(d, "sg", 80, 130, "storage-gateway", "Storage Gateway", size=36, w=110, lsize=9)
    node(d, "sb", 80, 240, "snowball", "Snowball", size=36, w=110, lsize=9)
    d.group("aws1", 210, 84, 316, 300, "AWS Cloud", "white", icon="aws-cloud", size=10)
    node(d, "s3", 250, 130, "s3", "Amazon S3", size=36, w=90, lsize=9)
    node(d, "gl", 410, 130, "glacier-service", "Glacier", size=36, w=90, lsize=9)
    node(d, "ebs", 250, 240, "ebs-snapshot", "EBS / Redshift / RDS\nscheduled snapshots", size=36, w=130, lsize=9)
    node(d, "ami", 410, 240, "ec2-ami", "AMI → EC2\n(restore)", size=36, w=90, lsize=9)
    d.edge("sg", "s3"); d.edge("sb", "s3", dashed=True); d.edge("s3", "gl", "lifecycle")
    d.text("brt", 32, 394, 500, 106, "• Nothing runs in the DR site; you restore from backups after the disaster.\n• Cheapest; RPO hours, RTO up to 24 h (docs).  RPO = time since the last backup.\n"
           "• Backups: EBS snapshots, RDS automated backups / snapshots, S3 / S3 IA /\n  Glacier with lifecycle, Cross-Region Replication, AWS Backup.\n• Re-create the infrastructure with CloudFormation / AMIs.", size=9, align="left", valign="top")
    d.group("pl", 560, 46, 520, 460, "Pilot Light", "aws-compute", size=12)
    d.group("dc2", 576, 84, 150, 300, "Corporate DC", "gray", icon="corp-dc", size=10)
    node(d, "app2", 620, 130, "server", "App servers", size=36, w=110, lsize=9)
    node(d, "db2", 620, 240, "database", "Primary DB", size=36, w=110, lsize=9)
    d.group("aws2", 750, 84, 316, 300, "AWS Cloud", "white", icon="aws-cloud", size=10)
    node(d, "r53", 890, 110, "route53", "Route 53", size=36, w=90, lsize=9)
    node(d, "ec2", 800, 290, "ec2-instance", "EC2 (NOT running)", size=36, w=120, lsize=9)
    node(d, "rds", 960, 200, "rds", "RDS (running)", size=36, w=100, lsize=9)
    d.edge("db2", "rds", "data replication")
    d.text("plt", 572, 394, 500, 106, "• A small version of the app is always running: the critical core (pilot light).\n• Data layer is live and replicated; app servers are switched off (or not deployed).\n"
           "• Very similar to Backup & Restore, but faster: critical systems already up.\n• Course: \"very similar to Backup and Restore\".  Docs: RPO minutes, RTO tens of min.\n• On failover: start / deploy the app tier, then switch Route 53.", size=9, align="left", valign="top")
    d.box("tip", 20, 520, 1060, 66, "Exam\n• \"Cheapest DR, hours of downtime OK\" → Backup & Restore.   \"Core database always replicated, app servers started only in a disaster\" → Pilot Light.\n"
          "• Pilot light can NOT serve traffic until you act; warm standby can (at reduced capacity).", "exam", size=9, align="left")
    return d


def dr_warm_multi():
    d = Diagram("dr-04-warm-standby-multi-site", 1100, 804, "Warm Standby vs Multi-Site / Hot Site, and all-AWS Multi-Region")
    def site(px, title, color, scale, note, active):
        d.group(f"{px}g", px_x[px], 46, 520, 380, title, color, size=12)
        x = px_x[px]
        d.group(f"{px}dc", x + 16, 84, 150, 250, "Corporate DC" + (" (active)" if active else ""), "gray", icon="corp-dc", size=10)
        node(d, f"{px}rp", x + 60, 130, "server", "Reverse proxy", size=32, w=100, lsize=9)
        node(d, f"{px}ap", x + 60, 200, "server", "App server", size=32, w=100, lsize=9)
        node(d, f"{px}db", x + 60, 270, "database", "Primary DB", size=32, w=100, lsize=9)
        d.group(f"{px}aws", x + 190, 84, 316, 250, "AWS Cloud" + (" (active)" if active else ""), "white", icon="aws-cloud", size=10)
        node(d, f"{px}r53", x + 330, 112, "route53", "Route 53 (failover)", size=32, w=120, lsize=9)
        node(d, f"{px}elb", x + 230, 190, "elb", "ELB", size=32, w=70, lsize=9)
        node(d, f"{px}asg", x + 330, 190, "ec2-autoscaling", f"EC2 Auto Scaling\n({scale})", size=32, w=120, lsize=9)
        node(d, f"{px}rds", x + 430, 266, "rds", "RDS secondary\n(running)", size=32, w=100, lsize=9)
        d.edge(f"{px}db", f"{px}rds", "data replication")
        d.edge(f"{px}elb", f"{px}asg")
        d.text(f"{px}t", x + 12, 342, 500, 80, note, size=9, align="left", valign="top")
    px_x = {"w": 20, "m": 560}
    site("w", "Warm Standby", "aws-compute", "minimum",
         "• Full system is up and running, but at minimum size.\n• On disaster: scale to production load, switch Route 53.\n• Docs: RPO seconds, RTO minutes.  Can take traffic at once (reduced capacity).", False)
    site("m", "Multi-Site / Hot Site", "aws-security", "production",
         "• Full production scale running on AWS AND on-premises (active/active).\n• Very low RTO (minutes or seconds), very expensive.\n• Docs: RPO near zero, RTO potentially zero.", True)
    d.group("mr", 20, 440, 1060, 250, "All-AWS Multi-Region (active / active)", "aws-gen", size=12)
    node(d, "r53", 520, 470, "route53", "Route 53 (failover / latency)", size=36, w=180, lsize=9)
    d.group("ra", 40, 470, 400, 210, "Region A (active)", "white", icon="region", dashed=True, size=10)
    node(d, "aelb", 70, 520, "elb", "ELB", size=32, w=70, lsize=9)
    node(d, "aasg", 180, 520, "ec2-autoscaling", "EC2 Auto Scaling\n(production)", size=32, w=120, lsize=9)
    node(d, "aaur", 300, 600, "aurora", "Aurora Global (primary)", size=32, w=150, lsize=9)
    d.group("rb", 660, 470, 400, 210, "Region B (active)", "white", icon="region", dashed=True, size=10)
    node(d, "belb", 690, 520, "elb", "ELB", size=32, w=70, lsize=9)
    node(d, "basg", 800, 520, "ec2-autoscaling", "EC2 Auto Scaling\n(production)", size=32, w=120, lsize=9)
    node(d, "baur", 700, 600, "aurora", "Aurora Global (secondary)", size=32, w=160, lsize=9)
    d.edge("aaur", "baur", "replication < 1 s typical")
    d.edge("r53", "aelb"); d.edge("r53", "belb")
    d.text("mrt", 460, 530, 190, 60, "Docs: secondary promoted\nin < 1 minute; up to 5\nsecondary Regions.", size=9, align="center")
    d.box("tip", 20, 704, 1060, 84, "Exam\n"
          "• \"Running at minimum capacity, scale up on failover\" → Warm Standby.   \"Both sites take production traffic, RTO seconds\" → Multi-Site (active/active).\n"
          "• Multi-Region with Aurora Global Database, DynamoDB global tables, S3 replication (bi-directional), CloudFormation StackSets.\n"
          "• Hot standby = DR Region at full capacity but serving no traffic.  Failover switch: Route 53 health checks, or Application Recovery Controller (ARC).\n"
          "• Your note said \"aFull Production scale\": it is \"Full production scale\".", "exam", size=9, align="left")
    return d


def dr_drs_mgn():
    d = Diagram("dr-05-drs-and-mgn", 1100, 690, "AWS Elastic Disaster Recovery (DRS) and Application Migration Service (MGN): same engine")
    def lane(px, y, title, color, icon, s_lbl, p_lbl, go, back):
        d.group(f"{px}g", 20, y, 1060, 240, title, color, icon=icon, size=12)
        d.group(f"{px}src", 40, y + 36, 220, 190, "Data center / any cloud", "gray", icon="corp-dc", size=10)
        d.text(f"{px}srct", 52, y + 70, 120, 70, "OS\nApps\nDB\nDisks", size=9, align="left", valign="top")
        node(d, f"{px}ag", 170, y + 90, "ssm-agent", "AWS Replication\nAgent", size=36, w=100, lsize=9)
        d.group(f"{px}aws", 300, y + 36, 760, 190, "AWS Cloud", "white", icon="aws-cloud", size=10)
        d.group(f"{px}stg", 320, y + 66, 300, 150, "Staging area subnet", "aws-private", icon="private-subnet", size=10)
        node(d, f"{px}rs", 350, y + 106, "ec2-instance", "Replication servers\n(low-cost EC2)", size=36, w=120, lsize=9)
        node(d, f"{px}ev", 500, y + 106, "ebs-volume", "EBS volumes\n(one per source disk)", size=36, w=130, lsize=9)
        d.group(f"{px}prd", 700, y + 66, 340, 150, "Production / target subnet", "aws-public", size=10)
        node(d, f"{px}tg", 740, y + 106, "ec2-instance", p_lbl, size=36, w=130, lsize=9)
        node(d, f"{px}tv", 900, y + 106, "ebs-volume", "Target EBS volumes", size=36, w=120, lsize=9)
        d.edge(f"{px}ag", f"{px}rs", s_lbl)
        d.edge(f"{px}ev", f"{px}tg", go)
        if back:
            d.edge(f"{px}tg", f"{px}ag", back, dashed=True, points=[(758, y + 200), (188, y + 200)])
    lane("d", 46, "Elastic Disaster Recovery (DRS), formerly CloudEndure Disaster Recovery", "aws-storage", "drs",
         "continuous block-level\nreplication (seconds)", "Recovery / drill\nEC2 instances", "recovery (minutes)", "failback")
    lane("m", 300, "Application Migration Service (MGN), now \"AWS Transform MGN\"; evolution of CloudEndure Migration", "aws-migration", "mgn",
         "continuous block-level\nreplication", "Test, then cutover\nEC2 instances", "conversion server →\ncutover", None)
    d.box("cmp", 20, 556, 520, 116, "DRS (disaster recovery)\n"
          "• Recover physical, virtual and cloud servers into AWS (any Region).\n"
          "• RPO sub-second / seconds, RTO typically 5-20 minutes (docs).\n"
          "• Point-in-time snapshots: every 10 min for 1 h, hourly for 24 h,\n  daily for 7 days (daily kept 1-365 days).\n"
          "• Use: critical DBs (Oracle, MySQL, SQL Server), SAP, ransomware.\n"
          "• Run drills; fail back to the source when it is fixed.", "aws-storage", size=9, align="left")
    d.box("cmp2", 560, 556, 520, 116, "MGN (migration)\n"
          "• Lift-and-shift (rehost): physical, virtual and cloud servers run\n  natively on AWS.  Replaced AWS Server Migration Service (SMS).\n"
          "• Minimal downtime (cutover windows of minutes), reduced cost.\n"
          "• Conversion server makes the disks boot on AWS; launch test\n  instances first, then cutover instances.\n"
          "• One-way move: no failback (that is DRS).", "aws-migration", size=9, align="left")
    return d


def dr_dms():
    d = Diagram("dr-06-dms-sct", 1100, 735, "DMS (Database Migration Service) and SCT / DMS Schema Conversion")
    d.group("dc", 20, 46, 220, 220, "Corporate data center", "gray", icon="corp-dc", size=10)
    node(d, "src", 90, 90, "database", "Oracle DB (source)\nstays available", size=40, w=150, lsize=9)
    node(d, "sct", 90, 180, "server", "Server with AWS SCT\ninstalled (schema)", size=36, w=150, lsize=9)
    d.group("reg", 260, 46, 820, 220, "Region", "white", icon="region", dashed=True, size=10)
    d.group("vpc", 280, 76, 780, 180, "VPC", "white", icon="vpc", size=10)
    d.group("aza", 300, 106, 260, 140, "AZ A", "az", dashed=True, size=10)
    node(d, "ri", 380, 140, "dms", "DMS replication instance\n(managed EC2: hosts tasks)", size=40, w=170, lsize=9)
    d.group("azb", 580, 106, 230, 140, "AZ B", "az", dashed=True, size=10)
    node(d, "sb", 670, 140, "dms", "Standby replica\n(Multi-AZ)", size=40, w=140, lsize=9)
    node(d, "tgt", 920, 140, "rds", "Amazon RDS for MySQL\n(target)", size=40, w=150, lsize=9)
    d.edge("src", "ri", "full load + CDC")
    d.edge("ri", "sb", "synchronous", dashed=True)
    d.edge("ri", "tgt", points=[(400, 128), (940, 128)])
    d.edge("sct", "tgt", "schema conversion", dashed=True, points=[(108, 262), (940, 262)])
    d.text("fl", 300, 280, 780, 20, "Task types: Full load (existing data) · Full load + CDC (existing + ongoing changes) · CDC only.", size=10, bold=True, align="left")
    hdr = ["Sources (docs)", "Targets (docs)"]
    rows = [("On-prem / EC2: Oracle, SQL Server, MySQL, MariaDB, PostgreSQL,\nMongoDB, SAP ASE, IBM Db2 (LUW, z/OS)", "On-prem / EC2: Oracle, SQL Server, MySQL, MariaDB, PostgreSQL,\nSAP ASE, IBM Db2 (incl. RDS for Db2)"),
            ("Azure SQL Database (+ Managed Instance, Azure PostgreSQL /\nMySQL flexible server), Google Cloud for MySQL / PostgreSQL", "Amazon RDS (all engines) and Aurora"),
            ("Amazon RDS: all, including Aurora", "Redshift, DynamoDB, S3"),
            ("Amazon S3", "OpenSearch Service, Kinesis Data Streams, Apache Kafka (MSK)"),
            ("Amazon DocumentDB", "DocumentDB, Neptune, Redis OSS, Babelfish, Timestream")]
    y = _table(d, "sr", 20, 310, hdr, rows, [530, 530], rh=33, hcolor="purple")
    d.box("dms1", 20, y + 14, 520, 150, "DMS facts\n"
          "• Migrate databases to AWS quickly and securely; resilient, self-healing.\n"
          "• Source stays available during the migration.\n"
          "• Homogeneous (Oracle → Oracle) and heterogeneous\n  (SQL Server → Aurora).  Continuous replication with CDC.\n"
          "• Course: \"create an EC2 instance\" = the DMS replication instance,\n  a managed EC2 instance DMS runs for you (not one you build).\n"
          "• Newer: DMS Serverless = no instance to size; DMS provisions\n  and scales capacity (DCU = 2 GB RAM) automatically.\n"
          "• On-prem ⇄ AWS, AWS → AWS, AWS → on-prem.", "card", size=9, align="left")
    d.box("dms2", 560, y + 14, 520, 150, "Multi-AZ and schema conversion\n"
          "• Multi-AZ: DMS keeps a synchronous standby replica of the\n  replication instance in another AZ; standby resumes tasks on failure.\n"
          "• Course: data redundancy, no I/O freezes, fewer latency spikes.\n"
          "  Docs add: some performance overhead; use it for ongoing (CDC).\n"
          "• SCT: convert the schema to a different engine.  OLTP: SQL Server /\n  Oracle → MySQL, PostgreSQL, Aurora.  OLAP: Teradata / Oracle →\n  Redshift.  Same engine (PostgreSQL → RDS PostgreSQL) = no SCT.\n"
          "• Newer: AWS recommends DMS Schema Conversion (in the DMS\n  console); docs call SCT \"legacy\".", "card", size=9, align="left")
    d.box("tip", 20, y + 178, 1060, 40, "Exam\n• \"Migrate with minimal downtime, keep source running\" → DMS full load + CDC.  \"Different engine\" → SCT (or DMS Schema Conversion) + DMS.  \"Same engine\" → DMS only.", "exam", size=9, align="left")
    return d


def dr_aurora_migrations():
    d = Diagram("dr-07-rds-aurora-migrations", 1100, 616, "RDS & Aurora migrations: MySQL and PostgreSQL")
    def col(px, x, eng, ext_lines, s3lbl):
        d.group(f"{px}g", x, 46, 520, 470, f"{eng} → Aurora {eng}", "aws-storage" if px == "my" else "aws-security", size=12)
        d.text(f"{px}h1", x + 12, 76, 496, 18, f"From RDS for {eng}", size=10, bold=True, align="left")
        node(d, f"{px}rds", x + 30, 110, "rds", f"RDS {eng}", size=36, w=90, lsize=9)
        node(d, f"{px}snap", x + 210, 100, "ebs-snapshot", "Option 1: DB snapshot\n→ restore as Aurora", size=32, w=140, lsize=9)
        node(d, f"{px}rep", x + 210, 180, "aurora-instance", "Option 2: Aurora read replica\n→ promote when lag = 0", size=32, w=170, lsize=9)
        node(d, f"{px}aur", x + 430, 140, "aurora", f"Aurora {eng}\ncluster", size=36, w=100, lsize=9)
        d.edge(f"{px}rds", f"{px}snap"); d.edge(f"{px}rds", f"{px}rep")
        d.edge(f"{px}snap", f"{px}aur"); d.edge(f"{px}rep", f"{px}aur")
        d.text(f"{px}h2", x + 12, 262, 496, 18, f"From external {eng} (on-prem / EC2)", size=10, bold=True, align="left")
        node(d, f"{px}ext", x + 30, 296, "database", f"External {eng}", size=36, w=110, lsize=9)
        node(d, f"{px}s3", x + 210, 296, "s3", s3lbl, size=36, w=170, lsize=9)
        node(d, f"{px}aur2", x + 430, 296, "aurora", f"Aurora {eng}", size=36, w=100, lsize=9)
        d.edge(f"{px}ext", f"{px}s3"); d.edge(f"{px}s3", f"{px}aur2")
        d.text(f"{px}t", x + 12, 370, 496, 140, ext_lines, size=9, align="left", valign="top")
    col("my", 20, "MySQL",
        "• Option 1: Percona XtraBackup → file backup in S3 → create Aurora MySQL from S3.\n"
        "  Docs: physical, \"considerably faster\" than mysqldump.\n"
        "• Option 2: create Aurora MySQL, then mysqldump into it (logical, slower).\n"
        "• Use DMS if both databases are up and running.\n"
        "• Read replica route: can take time and cost $; same Region and account.",
        "Percona XtraBackup files\nin S3 → import")
    col("pg", 560, "PostgreSQL",
        "• Create a backup, put it in S3, import with the aws_s3 Aurora extension\n"
        "  (aws_s3.table_import_from_s3 loads CSV / text / binary files into a table).\n"
        "• Use DMS if both databases are up and running.\n"
        "• Read replica route: promote when lag = 0; docs: \"several hours per\n  terabyte\", same Region and account; promotion may cause downtime.",
        "Backup files in S3\n→ aws_s3 extension")
    d.box("tip", 20, 530, 1060, 70, "Exam\n"
          "• \"RDS MySQL → Aurora, least effort\" → snapshot restore.  \"Minimal downtime\" → Aurora read replica, promote at lag 0.\n"
          "• \"On-prem MySQL, large, fast\" → Percona XtraBackup to S3.  \"Small / simple\" → mysqldump.  \"Both online, keep in sync\" → DMS.\n"
          "• On-prem PostgreSQL → backup to S3 + aws_s3 extension (or DMS).  Different engine (Oracle → Aurora) → DMS + schema conversion.", "exam", size=9, align="left")
    return d


def dr_on_prem():
    d = Diagram("dr-08-on-prem-strategy", 1100, 730, "On-premises strategy with AWS: plan, move servers, move databases, VMware")
    d.group("dc", 20, 46, 260, 560, "Corporate data center", "gray", icon="corp-dc", size=11)
    node(d, "vm", 110, 180, "server", "VMs (VMware, KVM,\nHyper-V, VirtualBox)", size=40, w=160, lsize=9)
    node(d, "phy", 110, 76, "server", "Physical / virtual\nservers", size=40, w=160, lsize=9)
    node(d, "db", 110, 310, "database", "Databases", size=40, w=160, lsize=9)
    node(d, "vc", 110, 420, "vmware-cloud", "vCenter / vSphere\nenvironment", size=40, w=160, lsize=9)
    node(d, "al", 110, 520, "ec2-ami", "Amazon Linux 2 / 2023\nas a VM image", size=36, w=160, lsize=9)
    d.group("aws", 320, 46, 760, 560, "AWS Cloud", "white", icon="aws-cloud", size=11)
    row(d, "plan", 340, 80, 360, "app-discovery", "Application Discovery Service: plan\n(agentless collector / discovery agent)")
    row(d, "hub", 710, 80, 360, "migration-hub", "Migration Hub: one place to track\neach application migration")
    row(d, "vmie", 340, 180, 360, "ec2-ami", "VM Import/Export: VM → AMI or instance,\nexport back; DR repository for VM images")
    row(d, "mgn", 710, 180, 360, "mgn", "Application Migration Service (MGN):\nincremental replication of live servers")
    row(d, "dms", 340, 290, 360, "dms", "DMS: on-prem → AWS, AWS → AWS,\nAWS → on-prem; many engines")
    row(d, "drs", 710, 290, 360, "drs", "Elastic Disaster Recovery: DR (not a\nmove) for the same servers")
    row(d, "vmc", 340, 400, 360, "vmware-cloud", "VMware Cloud on AWS: run vSphere on\nAWS hardware (sold by Broadcom)")
    row(d, "evs", 710, 400, 360, "evs", "Amazon EVS (newer): VMware Cloud\nFoundation on EC2 bare metal in your VPC")
    row(d, "tr", 340, 500, 360, "aws-transform", "AWS Transform (May 2025): next-gen\nreplacement for Migration Hub / Discovery")
    row(d, "evs2", 710, 500, 360, "s3", "VMC on AWS reaches S3, EC2, FSx, RDS,\nRedshift, Direct Connect")
    d.edge("vm", "vmie"); d.edge("phy", "mgn", points=[(300, 96), (300, 150), (890, 150)]); d.edge("db", "dms"); d.edge("vc", "vmc")
    d.box("tip", 20, 620, 1060, 96, "Status in Dec 2026 (newer than the course)\n"
          "• Application Discovery Service and Migration Hub: closed to new customers since 7 Nov 2025 (existing customers OK); AWS points new customers to AWS Transform.\n"
          "• Application Migration Service renamed \"AWS Transform MGN\".  VMware Cloud on AWS: AWS stopped reselling it on 30 Apr 2024; Broadcom sells it.\n"
          "• Amazon Linux 2 reached end of support on 30 Jun 2026; AL2023 VM images exist for KVM, VMware and Hyper-V (supported until June 2029).\n"
          "• Exam still uses the course names: \"plan\" → Discovery Service; \"track\" → Migration Hub; \"rehost servers\" → MGN; \"VM image\" → VM Import/Export.", "exam", size=9, align="left")
    return d


def dr_aws_backup():
    d = Diagram("dr-09-aws-backup-vault-lock", 1100, 760, "AWS Backup: backup plans, vaults, cross-Region / cross-account copies and Vault Lock")
    node(d, "plan", 40, 70, "backup-plan", "Backup plan\n(frequency, window,\ncold storage, retention)", size=44, w=160, lsize=9)
    d.group("res", 230, 46, 400, 200, "Assign resources (by tag or ID)", "card", size=10)
    icons = [("ec2-instance", "EC2"), ("ebs-volume", "EBS"), ("s3", "S3"), ("rds", "RDS"), ("aurora", "Aurora"), ("dynamodb", "DynamoDB"),
             ("documentdb", "DocumentDB"), ("neptune", "Neptune"), ("efs", "EFS"), ("fsx", "FSx"), ("storage-gateway", "Storage GW\n(volume)"), ("redshift", "Redshift")]
    for i, (ic, lb) in enumerate(icons):
        node(d, f"i{i}", 250 + (i % 6) * 62, 80 + (i // 6) * 80, ic, lb, size=30, w=62, lsize=8)
    node(d, "ab", 690, 110, "aws-backup", "AWS Backup", size=44, w=110)
    node(d, "v", 880, 70, "backup-vault", "Backup vault\n(this Region)", size=40, w=110, lsize=9)
    node(d, "v2", 880, 190, "backup-vault", "Copy to another Region /\nanother account", size=40, w=140, lsize=9)
    d.edge("plan", "res"); d.edge("res", "ab"); d.edge("ab", "v"); d.edge("v", "v2", None, dashed=True)
    hdr = ["Backup plan setting", "Options (course + docs)"]
    rows = [("Frequency", "every hour (docs), 12 hours, daily, weekly, monthly, cron expression (hourly at most); or continuous"),
            ("Backup window", "default start 12:30 AM local, start within 8 h, complete within 7 days (docs)"),
            ("Transition to cold storage", "Never, Days, Weeks, Months, Years; then ≥ 90 days in cold (docs); EBS, EFS, DynamoDB adv., Timestream, VMware…"),
            ("Retention period", "Always, Days, Weeks, Months, Years (docs: 1 day to 100 years); continuous backups 1-35 days")]
    y = _table(d, "bp", 20, 270, hdr, rows, [220, 840], rh=30, hcolor="aws-storage")
    d.group("vl", 20, y + 14, 520, 230, "AWS Backup Vault Lock (WORM)", "aws-security", icon="backup-vault-lock", size=11)
    d.text("vlt", 32, y + 46, 500, 196, "• Enforces WORM (write once, read many) on every backup in the vault.\n"
           "• Defends against inadvertent or malicious deletes, and updates that\n  shorten or alter retention periods.\n"
           "• Governance mode: users with the right IAM permissions can still\n  manage or remove the lock (test it first).\n"
           "• Compliance mode: grace time ≥ 3 days (72 h); after it the vault and\n  lock are immutable: no user, not root, not AWS can change or delete.\n"
           "• Course: \"even the root user cannot delete backups when enabled\" =\n  compliance mode after grace time (docs: root is denied in a locked vault).\n"
           "• Min / max retention 1 to 36,500 days; no extra charge.", size=9, align="left", valign="top")
    d.group("ft", 560, y + 14, 520, 230, "Features (course list + docs)", "aws-storage", icon="aws-backup", size=11)
    d.text("ftt", 572, y + 46, 500, 196, "• Fully managed; central, automated; no custom scripts.\n"
           "• Cross-Region and cross-account backups (Organizations).\n"
           "• PITR (continuous backup): S3, RDS DB instances, Aurora (and SAP HANA\n  on EC2); not EC2 / EBS.\n"
           "• On-demand and scheduled backups; tag-based backup policies.\n"
           "• Also (docs): Redshift, Timestream, CloudFormation stacks, EKS, VMware\n  VMs, on-prem servers via the backup gateway.\n"
           "• Newer: logically air-gapped vault = always compliance-locked,\n  share with other accounts through AWS RAM.", size=9, align="left", valign="top")
    d.box("tip", 20, y + 258, 1060, 52, "Exam\n• \"Central backup policy for EC2, RDS, EFS, DynamoDB across accounts / Regions\" → AWS Backup.  \"Nobody, even root, may delete backups for 7 years\" → Vault Lock, compliance mode.", "exam", size=9, align="left")
    return d


def dr_data_transfer():
    d = Diagram("dr-10-large-data-transfer", 1100, 520, "Transferring a large amount of data into AWS: 200 TB over a 100 Mbps line")
    node(d, "dc", 40, 90, "corp-dc", "Corporate data center\n200 TB", size=48, w=160)
    node(d, "inet", 330, 70, "site-to-site-vpn", "Internet / Site-to-Site VPN\n(100 Mbps)", size=36, w=200, lsize=9)
    node(d, "dx", 330, 170, "direct-connect", "Direct Connect\n(1 Gbps)", size=36, w=200, lsize=9)
    node(d, "sb", 330, 270, "snowball", "Snowball (device shipped)", size=36, w=200, lsize=9)
    node(d, "aws", 980, 170, "s3", "AWS (S3)", size=48, w=110)
    d.edge("dc", "inet"); d.edge("dc", "dx"); d.edge("dc", "sb")
    d.box("c1", 560, 66, 380, 56, "Setup: immediate\n200 TB × 1000 × 1000 × 8 Mb ÷ 100 Mbps = 16,000,000 s ≈ 185 days", "red", size=9, align="left", auto_icon=False)
    d.box("c2", 560, 166, 380, 56, "Setup: long one-time (over a month)\n200 TB × 1000 × 8 Gb ÷ 1 Gbps = 1,600,000 s ≈ 18.5 days", "yellow", size=9, align="left", auto_icon=False)
    d.box("c3", 560, 266, 380, 56, "About 1 week end to end\nCan be combined with DMS (load, then CDC)", "green", size=9, align="left", auto_icon=False)
    d.edge("inet", "c1"); d.edge("dx", "c2"); d.edge("sb", "c3")
    d.edge("c1", "aws"); d.edge("c2", "aws"); d.edge("c3", "aws")
    d.box("on", 40, 350, 1020, 50, "On-going replication / transfers: Site-to-Site VPN or DX with DMS or DataSync.", "blue", size=10, bold=True, auto_icon=False)
    d.box("tip", 40, 414, 1020, 90, "Exam and real life\n"
          "• Rule of thumb: if the network would take more than about a week, use Snowball.  Units: 1 byte = 8 bits; TB → GB → MB is × 1000 here (course math).\n"
          "• Newer than the course: Snowball Edge is closed to new customers since 7 Nov 2025 (existing customers keep it); Snowcone ended 12 Nov 2024, Snowmobile 2024.\n"
          "  Today AWS points to DataSync (online), AWS Data Transfer Terminal (bring your own disks to an AWS site) or partner devices.\n"
          "• The exam may still expect \"Snowball\" for a one-time, huge, slow-network transfer; say \"DataSync or Data Transfer Terminal\" in an interview.", "exam", size=9, align="left")
    return d


DR = [dr_landscape, dr_rpo_rto, dr_backup_pilot, dr_warm_multi, dr_drs_mgn, dr_dms, dr_aurora_migrations, dr_on_prem,
      dr_aws_backup, dr_data_transfer]


# ---------- sheet 24: Other Services ----------
def oth_landscape():
    d = Diagram("oth-01-other-services-landscape", 1100, 590, "Other Services: the whole section on one page")
    d.group("iac", 20, 46, 350, 230, "Infrastructure as code", "aws-mgmt", size=12)
    row(d, "i1", 36, 80, 320, "cloudformation", "CloudFormation: declarative template →\nstack, right order, free for AWS resources")
    row(d, "i2", 36, 130, 320, "iam-role", "Service role: CloudFormation creates the\nresources; user needs only iam:PassRole")
    row(d, "i3", 36, 180, 320, "infra-composer", "Infrastructure Composer: diagram of a\ntemplate (console ends 21 Dec 2026)")
    row(d, "i4", 36, 226, 320, "cfn-stack", "Instance Scheduler on AWS (solution, not a\nservice): stop / start EC2, ASG, RDS by tag")
    d.group("msg", 385, 46, 330, 230, "Messaging customers", "aws-engage", size=12)
    row(d, "m1", 401, 80, 300, "ses", "SES: send + receive email at scale,\nDKIM / SPF, API or SMTP")
    row(d, "m2", 401, 130, 300, "pinpoint", "Pinpoint: campaigns, segments, journeys\n(email, SMS, push, voice, in-app)")
    row(d, "m3", 401, 180, 300, "end-user-messaging", "Pinpoint support ENDED 30 Oct 2026 →\nEnd User Messaging, SES, Amazon Connect")
    d.group("ssm", 730, 46, 350, 230, "Systems Manager (SSM Agent on the node)", "aws-mgmt", size=12)
    row(d, "s1", 746, 80, 320, "session-manager", "Session Manager: shell, no SSH, no\nport 22, no bastion; logs → S3 / CW Logs")
    row(d, "s2", 746, 126, 320, "run-command", "Run Command: run a document / command\non many nodes, no SSH")
    row(d, "s3", 746, 172, 320, "patch-manager", "Patch Manager: OS / app / security patches,\ncompliance report")
    row(d, "s4", 746, 218, 160, "maintenance-windows", "Maintenance\nWindows: when")
    row(d, "s5", 910, 218, 160, "ssm-automation", "Automation:\nrunbooks")
    d.group("cost", 20, 290, 350, 136, "Cost management", "aws-storage", size=12)
    row(d, "c1", 36, 324, 320, "cost-explorer", "Cost Explorer: visualise, custom reports,\nSavings Plan advice, forecast 18 months")
    row(d, "c2", 36, 376, 320, "cost-management", "Cost Anomaly Detection: ML, no thresholds\nto define, root cause, SNS / email alerts")
    d.group("cmp", 385, 290, 330, 136, "Compute anywhere", "aws-compute", size=12)
    row(d, "o1", 401, 324, 300, "outposts", "Outposts: AWS racks / servers in YOUR\ndata center, same APIs (hybrid)")
    row(d, "o2", 401, 376, 300, "batch", "Batch: 100,000s of batch jobs, Docker\nimages, EC2 / Spot / Fargate, no time limit")
    d.group("app", 730, 290, 350, 136, "SaaS data and apps", "aws-appint", size=12)
    row(d, "a1", 746, 324, 320, "appflow", "AppFlow: SaaS (Salesforce, SAP, Zendesk,\nSlack, ServiceNow) ⇄ S3, Redshift, Snowflake")
    row(d, "a2", 746, 376, 320, "amplify", "Amplify: build + host full-stack web /\nmobile apps, Git-connected CI/CD")
    d.box("tip", 20, 440, 1060, 134, "Which service when (one line each)\n"
          "• Re-create the same infrastructure many times / in another Region, reviewed as code → CloudFormation.  User must not get s3:* etc. → CloudFormation service role + iam:PassRole.\n"
          "• Transactional / bulk / marketing EMAIL, deliverability (DKIM, SPF) → SES.   Targeted multi-channel CAMPAIGNS with segments and templates → Pinpoint (exam) / Amazon Connect (today).\n"
          "• Shell into EC2 or on-prem servers with no port 22, no keys, sessions logged → SSM Session Manager.   Same command on 500 instances → Run Command.\n"
          "• Patch fleets on a schedule + compliance report → Patch Manager inside a Maintenance Window.   Restart / create AMI / fix a Config rule automatically → SSM Automation.\n"
          "• Where is the money going, forecast, which Savings Plan → Cost Explorer.   Alert me on an unusual spike without setting a threshold → Cost Anomaly Detection.\n"
          "• AWS services on-premises: low latency to local systems, data residency → Outposts.   Long-running containerised batch jobs (> 30 min, big disk) → Batch, not Lambda.\n"
          "• Copy Salesforce / Zendesk data to S3 or Redshift without writing code → AppFlow.   Front-end team wants auth + API + hosting + CI/CD quickly → Amplify.",
          "exam", size=9, align="left")
    return d


def oth_cloudformation():
    d = Diagram("oth-02-cloudformation", 1100, 660, "CloudFormation: declare it once, CloudFormation builds it in the right order")
    d.group("tpl", 20, 46, 300, 330, "Template (YAML / JSON)", "aws-mgmt", size=12)
    node(d, "t", 145, 84, "cfn-template", "template", size=44, w=120, lsize=10)
    d.text("tt", 36, 150, 270, 220, "\"I want…\"\n• a security group\n• two EC2 instances using\n  this security group\n• an S3 bucket\n• a load balancer (ELB) in\n  front of these machines\n\nDeclarative: you say WHAT,\nnot the order or the API calls.", size=10, align="left", valign="top")
    node(d, "cf", 400, 160, "cloudformation", "CloudFormation\n(create / update / delete)", size=48, w=170, lsize=10)
    d.edge("t", "cf", "upload")
    d.group("stk", 560, 46, 520, 330, "Stack (all resources tagged with the stack id)", "white", icon="aws-cloud", size=12)
    node(d, "sg", 600, 100, "firewall", "1. security group", size=36, w=120, lsize=9)
    node(d, "e1", 740, 100, "ec2-instance", "2. EC2 instance", size=36, w=110, lsize=9)
    node(d, "e2", 860, 100, "ec2-instance", "2. EC2 instance", size=36, w=110, lsize=9)
    node(d, "lb", 800, 220, "elb", "3. load balancer", size=36, w=110, lsize=9)
    node(d, "b", 980, 100, "s3-bucket", "S3 bucket", size=36, w=90, lsize=9)
    d.edge("cf", "sg"); d.edge("sg", "e1"); d.edge("e1", "lb", dashed=True); d.edge("e2", "lb", dashed=True)
    d.text("stt", 576, 290, 500, 80, "CloudFormation works out the order from the references (Ref, GetAtt,\nDependsOn), creates everything, and rolls back if a resource fails.\nDelete the stack → every resource in it is deleted.", size=9, align="left", valign="top")
    hdr = ["Benefit (course)", "What it means"]
    rows = [("Infrastructure as code", "no resources created by hand (control); changes reviewed through code"),
            ("Cost", "stack tag shows what a stack costs; estimate cost from the template;\nDev: delete stacks at 5 PM, re-create at 8 AM, safely"),
            ("Productivity", "destroy and re-create on the fly; automatic diagram of the template;\ndeclarative (no ordering / orchestration to work out)"),
            ("Don't re-invent the wheel", "reuse templates from the web and the documentation"),
            ("Supports (almost) all resources", "everything in the course; \"custom resources\" (Lambda or SNS) for the rest")]
    y = _table(d, "bt", 20, 392, hdr, rows, [230, 830], rh=34, hcolor="aws-mgmt")
    d.box("tip", 20, y + 10, 1060, 44, "Exam: \"re-create the same environment in another Region / account\" → CloudFormation (StackSets for many accounts / Regions).  "
          "CloudFormation itself is free for AWS resources: you pay for what it creates.", "exam", size=9, align="left")
    return d


def oth_service_role():
    d = Diagram("oth-03-cfn-service-role", 1100, 470, "CloudFormation service role: least privilege for the person, permissions on the role")
    node(d, "u", 60, 90, "user", "User", size=44, w=120)
    d.box("up", 20, 160, 200, 70, "User permissions\n- cloudformation:*\n- iam:PassRole", "card", size=10, align="left", auto_icon=False)
    node(d, "t", 300, 90, "cfn-template", "Template", size=44, w=120)
    node(d, "cf", 520, 90, "cloudformation", "CloudFormation", size=48, w=140)
    node(d, "r", 520, 250, "iam-role", "Service role", size=44, w=140)
    d.box("rp", 640, 250, 200, 50, "Service role permissions\n- s3:*Bucket", "card", size=10, align="left", auto_icon=False)
    d.group("stk", 760, 60, 320, 220, "Stack", "white", icon="cfn-stack", size=12)
    node(d, "b", 890, 130, "s3-bucket", "S3 bucket", size=44, w=120)
    d.edge("u", "t", "create stack"); d.edge("t", "cf"); d.edge("cf", "r", "pass role", dashed=True); d.edge("cf", "b", "creates with the role's permissions")
    d.box("tip", 20, 390, 1060, 64, "• Without a service role, CloudFormation uses a temporary session from YOUR credentials (you need every permission).  With one, it always uses the role.\n"
          "• Once set, the role stays with the stack for every later operation and can't be removed; other users who may act on the stack can use it too (docs).\n"
          "• Exam: \"let developers deploy stacks without giving them S3 / EC2 permissions\" → service role + iam:PassRole.", "exam", size=9, align="left")
    return d


def oth_ses_pinpoint():
    d = Diagram("oth-04-ses-pinpoint", 1100, 700, "Amazon SES (email) vs Amazon Pinpoint (campaigns), and Pinpoint's end of support")
    d.group("ses", 20, 46, 520, 330, "Amazon SES: email at scale", "aws-engage", size=12)
    node(d, "app", 50, 120, "generic-app", "Application", size=40, w=100)
    node(d, "s", 230, 120, "ses", "Amazon SES", size=48, w=110)
    node(d, "us", 420, 120, "users", "Users\n(bulk emails)", size=40, w=100)
    d.edge("app", "s", "APIs or SMTP"); d.edge("s", "us")
    d.text("st", 32, 210, 500, 160, "• Fully managed: send email securely, globally, at scale; inbound + outbound.\n• Reputation dashboard, performance insights, anti-spam feedback.\n"
           "• Statistics: deliveries, bounces, feedback loop results, opens.\n• DKIM (DomainKeys Identified Mail) and SPF (Sender Policy Framework).\n"
           "• Flexible IP deployment: shared, dedicated, customer-owned IPs.\n• Send from the console, APIs or SMTP.\n• Use cases: transactional, marketing and bulk email.", size=9, align="left", valign="top")
    d.group("pp", 560, 46, 520, 330, "Amazon Pinpoint: 2-way marketing campaigns", "aws-engage", size=12)
    node(d, "p", 600, 110, "pinpoint", "Amazon Pinpoint", size=48, w=120)
    node(d, "cu", 820, 110, "users", "Customers", size=40, w=100)
    d.edge("p", "cu", "SMS / email / push", both=True)
    node(d, "sns", 600, 230, "sns", "SNS", size=32, w=60, lsize=9)
    node(d, "fh", 700, 230, "firehose", "Data Firehose", size=32, w=90, lsize=9)
    node(d, "cwl", 820, 230, "cloudwatch-logs", "CloudWatch Logs", size=32, w=100, lsize=9)
    d.text("pe", 900, 222, 170, 50, "stream events\n(TEXT_SUCCESS,\nTEXT_DELIVERED…)", size=9, align="left")
    d.text("ptx", 576, 290, 500, 80, "• Email, SMS, push, voice, in-app; segments + personalised content; replies.\n• Billions of messages / day.  Use: marketing, bulk, transactional SMS campaigns.\n"
           "• SNS / SES: YOU manage each message's audience, content, schedule.\n  Pinpoint: templates, delivery schedules, targeted segments, full campaigns.", size=9, align="left", valign="top")
    d.group("eos", 20, 390, 1060, 210, "Newer than the course: Amazon Pinpoint end of support (AWS docs)", "aws-security", size=12)
    hdr = ["Date", "What happened", "Where it went"]
    rows = [("Q3 2024", "SMS, voice, push, OTP, phone-number-validate APIs renamed", "AWS End User Messaging (same APIs)"),
            ("20 May 2025", "Pinpoint stopped accepting new customers", "-"),
            ("30 Oct 2026", "support ENDED: segments, campaigns, journeys, endpoints, analytics, console gone",
             "Amazon Connect outbound campaigns + Customer Profiles"),
            ("still works", "push, OTP, phone validation (all); SMS / voice / email sending (existing customers)", "email → SES; events → Kinesis")]
    _table(d, "e", 36, 424, hdr, rows, [110, 520, 398], rh=34, hcolor="aws-security")
    d.box("tip", 20, 612, 1060, 72, "Exam (the question bank still uses the course wording)\n"
          "• \"Send transactional / marketing / bulk email, need DKIM, bounce stats\" → SES.\n"
          "• \"Marketing campaigns to segments over SMS + email + push, with templates and schedules, receive replies\" → Pinpoint.\n"
          "• \"Just fan-out notifications to subscribers\" → SNS.   In real life (Dec 2026): campaigns → Amazon Connect; SMS / push → End User Messaging; email → SES.", "exam", size=9, align="left")
    return d


def oth_session_run():
    d = Diagram("oth-05-ssm-session-run-command", 1100, 520, "Systems Manager: Session Manager and Run Command (no SSH, no port 22)")
    d.group("sm", 20, 46, 520, 346, "Session Manager", "aws-mgmt", size=12)
    node(d, "u", 50, 110, "user", "User", size=40, w=80)
    node(d, "iam", 50, 220, "iam-permissions", "IAM permissions", size=36, w=110, lsize=9)
    node(d, "sess", 220, 110, "session-manager", "Session Manager", size=48, w=120)
    node(d, "ec2", 420, 110, "ec2-instance", "EC2 / on-prem server\n(SSM Agent)", size=44, w=130)
    d.edge("u", "sess"); d.edge("sess", "ec2", "execute commands"); d.edge("iam", "sess", dashed=True)
    node(d, "s3", 260, 220, "s3-bucket", "S3", size=32, w=60, lsize=9)
    node(d, "cw", 360, 220, "cloudwatch-logs", "CloudWatch Logs", size=32, w=100, lsize=9)
    d.edge("sess", "s3", "session logs", dashed=True); d.edge("sess", "cw", dashed=True)
    d.text("smt", 32, 300, 500, 160, "• Secure shell on EC2 and on-premises servers (browser or AWS CLI).\n• No SSH access, no bastion hosts, no SSH keys; no inbound port 22.\n"
           "• Linux, macOS, Windows.  Session logs → S3 or CloudWatch Logs (KMS optional).\n• API calls in CloudTrail; IAM decides who may open a session.\n"
           "• Docs: port forwarding too.  NOT logged: sessions over port forwarding or SSH.\n• Course: \"better security\" than opening port 22.", size=9, align="left", valign="top")
    d.group("rc", 560, 46, 520, 346, "Run Command", "aws-mgmt", size=12)
    node(d, "eb", 590, 100, "eventbridge", "EventBridge", size=36, w=90, lsize=9)
    node(d, "run", 740, 100, "run-command", "Run Command", size=48, w=110)
    node(d, "sns2", 900, 100, "sns", "SNS (status:\nIn progress, Success,\nFailed…)", size=36, w=130, lsize=9)
    d.edge("eb", "run", "trigger"); d.edge("run", "sns2", "notify", dashed=True)
    node(d, "doc", 600, 210, "ssm-documents", "document\n(= script)", size=36, w=90, lsize=9)
    node(d, "fl1", 730, 220, "ec2-instances", "EC2 instances\n(SSM Agent)", size=36, w=100, lsize=9)
    node(d, "fl2", 850, 220, "ec2-instances", "EC2 instances\n(SSM Agent)", size=36, w=100, lsize=9)
    node(d, "s3b", 980, 210, "s3-bucket", "S3 / CW Logs\n(output)", size=32, w=90, lsize=9)
    d.edge("doc", "run", dashed=True); d.edge("run", "fl1"); d.edge("run", "fl2"); d.edge("run", "s3b", dashed=True)
    d.text("rct", 572, 300, 500, 160, "• Execute a document (= script) or just run a command.\n• Across many instances: targets by tags, resource groups or IDs.\n"
           "• Rate control (docs): max concurrency (default 50), max errors (default 0).\n• No SSH.  Output: console, S3 bucket or CloudWatch Logs.\n"
           "• SNS notifications about command status.  Integrated with IAM + CloudTrail.\n• Invoked by EventBridge (also an event source).  No extra cost on EC2.", size=9, align="left", valign="top")
    d.box("tip", 20, 406, 1060, 98, "Exam\n"
          "• \"Remove the bastion host / close port 22 / audit every command typed\" → Session Manager (logs to S3 / CloudWatch Logs, calls in CloudTrail).\n"
          "• \"Run the same script on hundreds of instances without SSH, see output in S3\" → Run Command.\n"
          "• Both need: SSM Agent on the node + an instance profile (IAM role, e.g. AmazonSSMManagedInstanceCore) + a path to the SSM endpoints\n"
          "  (internet / NAT, or VPC interface endpoints ssm, ssmmessages, ec2messages for private subnets).\n"
          "• Session Manager's legacy console page is deprecated 31 Dec 2026 (moved into the unified Systems Manager console): the service itself continues.", "exam", size=9, align="left")
    return d


def oth_patch_auto():
    d = Diagram("oth-06-ssm-patch-maintenance-automation", 1100, 590, "Systems Manager: Patch Manager, Maintenance Windows, Automation")
    d.group("gpm", 20, 46, 350, 350, "Patch Manager", "aws-mgmt", size=12)
    node(d, "con", 40, 86, "client", "Console / SDK", size=32, w=80, lsize=9)
    node(d, "mw0", 150, 86, "maintenance-windows", "Maintenance\nWindows", size=32, w=90, lsize=9)
    node(d, "rc", 260, 86, "run-command", "Run Command", size=32, w=90, lsize=9)
    d.edge("con", "mw0", dashed=True); d.edge("mw0", "rc", "run")
    d.text("pmd", 36, 232, 320, 24, "document AWS-RunPatchBaseline (Scan | Install)", size=9, bold=True)
    node(d, "pf", 260, 166, "ec2-instances", "EC2 / on-prem (SSM Agent)", size=36, w=160, lsize=9)
    d.edge("rc", "pf")
    d.text("pmt", 32, 258, 330, 136, "• Automates patching of managed instances.\n• OS, application and security updates.\n• EC2 + on-premises; Linux, macOS, Windows.\n"
           "• On demand or on a schedule (Maintenance Windows).\n• Scan → patch compliance report (missing patches).\n• Patch baselines = which patches are approved.\n"
           "• Docs (recommended): a patch policy in Quick Setup\n  covers every account and Region of an organization.", size=9, align="left", valign="top")
    d.group("gmw", 385, 46, 330, 350, "Maintenance Windows", "aws-mgmt", size=12)
    node(d, "mw", 420, 100, "maintenance-windows", "Maintenance Window\n(trigger every 24 h)", size=40, w=140, lsize=9)
    node(d, "rc2", 600, 100, "run-command", "Run Command\n(update)", size=40, w=100, lsize=9)
    node(d, "i2", 520, 220, "ec2-instances", "EC2 instances (SSM Agent)", size=36, w=160, lsize=9)
    d.edge("mw", "rc2"); d.edge("rc2", "i2")
    d.text("mwt", 397, 280, 310, 112, "• A schedule for when to act on your instances:\n  OS patching, updating drivers, installing software…\n• Contains: schedule, duration,\n"
           "  set of registered instances (targets),\n  set of registered tasks.\n• Docs: also a cutoff; 4 task types: Run Command,\n  Automation, Lambda, Step Functions.", size=9, align="left", valign="top")
    d.group("gau", 730, 46, 350, 350, "Automation", "aws-mgmt", size=12)
    d.text("trg", 746, 78, 320, 20, "triggers", size=9, bold=True)
    row(d, "t1", 746, 98, 160, "client", "Console / CLI / SDK", h=30, isize=22, size=9)
    row(d, "t2", 910, 98, 160, "maintenance-windows", "Maintenance Windows", h=30, isize=22, size=9)
    row(d, "t3", 746, 132, 160, "eventbridge", "EventBridge", h=30, isize=22, size=9)
    row(d, "t4", 910, 132, 160, "config", "AWS Config remediation", h=30, isize=22, size=9)
    node(d, "rb", 760, 190, "ssm-documents", "Runbooks\n(automation documents)", size=36, w=130, lsize=9)
    node(d, "au", 950, 190, "ssm-automation", "SSM Automation\n(AWS-RestartEC2Instance)", size=36, w=150, lsize=9)
    d.edge("rb", "au", dashed=True)
    row(d, "x1", 746, 268, 80, "ec2-instance", "EC2", h=30, isize=22, size=9)
    row(d, "x2", 830, 268, 80, "ebs-volume", "EBS", h=30, isize=22, size=9)
    row(d, "x3", 914, 268, 80, "ec2-ami", "AMI", h=30, isize=22, size=9)
    row(d, "x4", 998, 268, 80, "rds", "RDS", h=30, isize=22, size=9)
    d.text("aut", 742, 308, 330, 86, "• Common maintenance + deployment tasks for EC2\n  and other AWS resources: restart instances,\n  create an AMI, EBS snapshot.\n"
           "• Runbook = SSM document (YAML / JSON) of actions,\n  pre-defined (AWS-…) or custom.\n• Docs: 100 automations at once per account.", size=9, align="left", valign="top")
    d.box("tip", 20, 408, 1060, 86, "Exam\n"
          "• \"Patch 500 servers every Sunday 2-4 AM and prove compliance\" → Patch Manager + Maintenance Window (+ patch baseline).\n"
          "• \"A Config rule finds non-compliant resources; fix them automatically\" → Config remediation with an SSM Automation runbook.\n"
          "• \"Restart / snapshot / create an AMI on an event\" → EventBridge rule → SSM Automation.\n"
          "• State Manager (docs) = keep nodes in a desired state continuously; Maintenance Windows = time-boxed, high-priority work (patching).\n"
          "• A maintenance window patches one Region in one account; Quick Setup patch policies cover an organization.", "exam", size=9, align="left")
    d.box("sum", 20, 506, 1060, 66, "How the four pieces fit\n"
          "Session Manager = a person gets a shell.   Run Command = a script runs on many nodes now.   Patch Manager = Run Command with AWS-RunPatchBaseline + baselines + compliance.\n"
          "Maintenance Window = WHEN (schedule, duration, cutoff, targets, tasks).   Automation = multi-step runbooks on EC2 and other AWS resources (not only inside the OS).\n"
          "All of them: SSM Agent + instance profile + IAM + CloudTrail.", "card", size=9, align="left", auto_icon=False)
    return d


def oth_cost():
    d = Diagram("oth-07-cost-explorer-anomaly-detection", 1100, 610, "Cost Explorer and Cost Anomaly Detection (+ Instance Scheduler)")
    d.group("ce", 20, 46, 520, 350, "Cost Explorer", "aws-storage", size=12)
    node(d, "cex", 60, 90, "cost-explorer", "Cost Explorer", size=48, w=110)
    d.text("cet", 180, 84, 350, 130, "• Visualise, understand, manage cost + usage over time.\n• Custom reports that analyse cost and usage data.\n"
           "• High level: total cost / usage across all accounts,\n  or monthly, hourly, resource-level granularity.\n• Choose an optimal Savings Plan (lower your bill).\n• Forecast usage up to 18 months from past usage.", size=9, align="left", valign="top")
    hdr = ["Docs detail", "Value"]
    rows = [("History", "up to 38 months with multi-year data (opt in, monthly)"),
            ("Hourly / daily resource-level", "past 14 days only, opt in (management account)"),
            ("Forecast", "+1M, +3M, +18M (18M: monthly granularity,\nsince 19 Nov 2025)"),
            ("Price", "console free; API $0.01 per request;\nhourly data $0.01 per 1,000 usage records")]
    _table(d, "ct", 36, 220, hdr, rows, [180, 308], rh=34, hcolor="aws-storage")
    d.group("ad", 560, 46, 520, 350, "AWS Cost Anomaly Detection", "aws-storage", size=12)
    node(d, "a1", 590, 100, "cost-management", "Create cost\nmonitor", size=40, w=100, lsize=9)
    node(d, "a2", 740, 100, "cw-metrics", "ML learns your\nspend pattern", size=40, w=110, lsize=9)
    node(d, "a3", 890, 100, "sns", "Get alerted\n(SNS / email)", size=40, w=100, lsize=9)
    node(d, "a4", 1010, 100, "finding", "Root cause", size=40, w=80, lsize=9)
    d.edge("a1", "a2"); d.edge("a2", "a3"); d.edge("a3", "a4")
    d.text("adt", 576, 190, 500, 190, "• Continuously monitors cost + usage with ML to detect unusual spend.\n• Learns your historic pattern: one-time spikes and/or continuous increases;\n"
           "  you don't need to define thresholds.\n• Monitor: AWS services, member (linked) accounts, cost allocation tags,\n  cost categories (all but services: management account only).\n"
           "• Anomaly report with root-cause analysis (service, account, Region,\n  usage type, ranked by $ impact).\n• Individual alerts (SNS → Slack / Chime too) or daily / weekly email summary.\n"
           "• Docs: runs ~3 times a day; new monitor needs ~24 h; new service 10 days.", size=9, align="left", valign="top")
    d.group("is", 20, 410, 1060, 96, "Instance Scheduler on AWS (course slide, not in your notes): an AWS Solution deployed with CloudFormation, NOT a service", "aws-gen", size=11)
    row(d, "is1", 36, 446, 330, "eventbridge", "EventBridge schedule → Lambda reads tags\nand stops / starts resources")
    row(d, "is2", 376, 446, 330, "dynamodb", "Schedules + periods kept in a DynamoDB\ntable; cross-account, cross-Region")
    row(d, "is3", 716, 446, 350, "ec2-instance", "EC2, EC2 Auto Scaling groups, RDS. Example:\nstop company EC2 outside business hours (up to 70%)")
    d.box("tip", 20, 518, 1060, 76, "Exam\n"
          "• \"Which service / account / tag drove last month's bill? forecast next quarter? which Savings Plan?\" → Cost Explorer.\n"
          "• \"Get alerted on unusual spend without setting thresholds\" → Cost Anomaly Detection.   \"Alert when spend passes $X\" (a fixed threshold) → AWS Budgets.\n"
          "• \"Stop dev EC2 / RDS at night automatically\" → Instance Scheduler on AWS (or the course's CloudFormation 5 PM delete / 8 AM re-create idea).\n"
          "• Up to 70% is the course's Instance Scheduler number; the AWS page only says \"significant cost savings\".", "exam", size=9, align="left")
    return d


def oth_outposts():
    d = Diagram("oth-08-outposts", 1100, 530, "AWS Outposts: AWS infrastructure in your own data center (hybrid cloud)")
    d.group("aws", 20, 46, 330, 250, "AWS Cloud (parent Region)", "white", icon="aws-cloud", size=12)
    node(d, "con", 60, 100, "cli", "AWS console, CLI, APIs", size=40, w=150)
    node(d, "reg", 220, 100, "ec2", "AWS services", size=40, w=100)
    d.text("awt", 36, 180, 300, 110, "One way of working for both places:\nsame console, CLI, APIs and tools.\n\nWithout Outposts a hybrid company\nhas two ways of dealing with IT:\none for AWS, one for on-premises.", size=9, align="left", valign="top")
    d.group("dc", 520, 46, 560, 250, "Corporate data center (your site: power, network, physical security)", "gray", icon="corp-dc", size=12)
    node(d, "srv", 560, 110, "server", "On-prem servers", size=40, w=110)
    node(d, "rk", 760, 100, "outposts-rack", "Outposts rack (42U)\ninstalled + managed by AWS", size=48, w=170)
    node(d, "sv", 960, 100, "outposts-server", "Outposts server (1U / 2U):\nsales DISCONTINUED", size=48, w=160)
    d.edge("srv", "rk", "low latency")
    d.text("dct", 536, 200, 540, 90, "• \"Server racks\" offering the same AWS infrastructure, services, APIs and tools\n  to build your own applications on-premises just as in the cloud.\n"
           "• AWS sets up and manages the Outposts racks; you can use AWS services on-premises.\n• YOU are responsible for the Outposts rack's physical security (and the site's power\n"
           "  and network: docs).  Docs: 1U / 2U Outposts servers no longer sold; 2nd-gen racks.", size=9, align="left", valign="top")
    d.edge("reg", "rk", "service link", both=True)
    hdr = ["Benefits (course)", "Services that work on Outposts (docs)"]
    rows = [("Low-latency access to on-premises systems", "Compute: EC2, ECS (racks + servers), EKS nodes (racks)"),
            ("Local data processing", "Storage: EBS volumes, S3 on Outposts (racks)"),
            ("Data residency", "Database / analytics: RDS, ElastiCache, EMR (racks)"),
            ("Easier migration from on-premises to the cloud", "Networking: ALB, Route 53 (racks), VPC subnets (both)"),
            ("Fully managed service", "Other: IoT Greengrass (both)")]
    y = _table(d, "ot", 20, 310, hdr, rows, [420, 640], rh=26, hcolor="aws-compute")
    d.box("tip", 20, y + 10, 1060, 50, "Exam\n• \"Run AWS services on-premises with the same APIs: low latency to factory systems / data must stay in the country\" → Outposts.\n"
          "• Not Outposts: Local Zones (AWS-run edge in a metro), Wavelength (inside 5G networks), EKS Anywhere / ECS Anywhere (YOUR hardware, no AWS rack).", "exam", size=9, align="left")
    return d


def oth_batch():
    d = Diagram("oth-09-batch-vs-lambda", 1100, 590, "AWS Batch: batch jobs at any scale, and Batch vs Lambda")
    d.group("ex", 20, 46, 1060, 220, "Simplified example (course): process images dropped in S3", "aws-compute", size=12)
    node(d, "s3a", 60, 110, "s3-bucket", "Amazon S3\n(new object)", size=44, w=110)
    node(d, "ev", 230, 110, "eventbridge", "Trigger\n(EventBridge / Lambda)", size=44, w=140)
    node(d, "b", 430, 100, "batch", "AWS Batch\n(job queue → compute env.)", size=56, w=180)
    d.group("ecs", 620, 80, 260, 170, "ECS (Docker image)", "white", size=10)
    node(d, "e1", 650, 120, "ec2-instance", "EC2 instance", size=36, w=90, lsize=9)
    node(d, "e2", 770, 120, "ec2-spot", "Spot instance", size=36, w=90, lsize=9)
    node(d, "s3b", 960, 110, "s3-bucket", "Amazon S3\n(processed object)", size=44, w=120)
    d.edge("s3a", "ev"); d.edge("ev", "b", "submit job"); d.edge("b", "e1"); d.edge("b", "e2"); d.edge("e2", "s3b", "insert")
    d.text("bt", 36, 276, 1040, 56, "• Fully managed batch processing at any scale: efficiently run 100,000s of computing batch jobs.   • A \"batch\" job has a start and an end (opposed to continuous).\n"
           "• Batch dynamically launches EC2 instances or Spot Instances and provisions the right amount of compute / memory.   • You submit or schedule jobs; Batch does the rest.\n"
           "• Jobs are Docker images running on ECS, EKS or Fargate.   • Helps cost optimisation; focus less on infrastructure.   • No extra charge: you pay for the EC2 / Fargate used.\n"
           "• Course (HPC section): multi-node parallel jobs = one job spanning several EC2 instances.", size=9, align="left", valign="top")
    hdr = ["", "Lambda", "Batch"]
    rows = [("Time limit", "yes: 15 min in the course; docs today 30 min (1,800 s)", "no time limit (optional job timeout you set)"),
            ("Runtime", "limited runtimes (+ custom / container image ≤ 10 GB)", "any runtime packaged as a Docker image"),
            ("Disk", "limited temporary disk: /tmp 512 MB-10 GB", "EBS / instance store for disk space"),
            ("Infrastructure", "serverless", "relies on EC2 (can be managed by AWS) or Fargate"),
            ("Pick it when", "short, event-driven functions", "long, heavy, containerised jobs, queued at scale")]
    y = _table(d, "bl", 20, 340, hdr, rows, [160, 450, 450], rh=30, hcolor="aws-compute")
    d.box("tip", 20, y + 10, 1060, 50, "Exam\n• \"Nightly job runs 2 hours / needs 100 GB scratch disk / custom binary\" → Batch (Lambda's time and disk limits rule it out).\n"
          "• \"Cheapest for fault-tolerant batch\" → Batch on Spot.   \"Tightly coupled HPC across instances\" → Batch multi-node parallel jobs (or ParallelCluster).", "exam", size=9, align="left")
    return d


def oth_appflow_amplify():
    d = Diagram("oth-10-appflow-amplify", 1100, 700, "Amazon AppFlow (SaaS ⇄ AWS data) and AWS Amplify (web and mobile apps)")
    d.group("gaf", 20, 46, 1060, 250, "Amazon AppFlow: no-code SaaS integration", "aws-appint", size=12)
    d.group("src", 36, 80, 260, 200, "Sources (SaaS)", "white", size=10)
    d.text("srct", 52, 110, 230, 160, "Salesforce\nSAP\nZendesk\nSlack\nServiceNow\n(+ Marketo, custom connectors)", size=10, align="left", valign="top")
    node(d, "afl", 470, 120, "appflow", "Amazon AppFlow", size=56, w=140)
    d.group("dst", 800, 80, 264, 200, "Destinations", "white", size=10)
    row(d, "d1", 816, 110, 230, "s3", "Amazon S3", h=34, isize=26)
    row(d, "d2", 816, 148, 230, "redshift", "Amazon Redshift", h=34, isize=26)
    row(d, "d3", 816, 186, 230, "eventbridge", "EventBridge (Salesforce events)", h=34, isize=26)
    d.text("d4", 816, 226, 240, 40, "non-AWS: Snowflake, Salesforce", size=10, align="left")
    d.edge("srct", "afl", "public internet (encrypted)\nor AWS PrivateLink"); d.edge("afl", "dst")
    d.text("aft", 316, 200, 470, 90, "• Frequency: on a schedule, in response to events, or on demand.\n• Transformations: filtering and validation (and field mapping).\n"
           "• Don't write the integration yourself: use the APIs immediately.", size=9, align="left", valign="top")
    d.group("am", 20, 310, 1060, 300, "AWS Amplify: build + deploy full-stack web and mobile apps", "aws-engage", size=12)
    node(d, "git", 60, 356, "git-repo", "GitHub / GitLab /\nBitbucket / CodeCommit\nor upload", size=40, w=150, lsize=9)
    node(d, "fe", 300, 356, "client", "Frontend", size=40, w=120, lsize=9)
    node(d, "con", 300, 460, "amplify", "Amplify Console", size=44, w=140, lsize=9)
    node(d, "cf", 520, 462, "cloudfront", "Amazon CloudFront", size=40, w=120, lsize=9)
    d.group("be", 730, 344, 334, 210, "Amplify backend (configured with the Amplify CLI)", "white", size=10)
    row(d, "b1", 746, 376, 150, "s3", "S3 (storage)", h=32, isize=24, size=9)
    row(d, "b2", 900, 376, 160, "cognito", "Cognito (auth)", h=32, isize=24, size=9)
    row(d, "b3", 746, 412, 150, "appsync", "AppSync (GraphQL)", h=32, isize=24, size=9)
    row(d, "b4", 900, 412, 160, "api-gateway", "API Gateway (REST)", h=32, isize=24, size=9)
    row(d, "b5", 746, 448, 150, "lambda", "Lambda", h=32, isize=24, size=9)
    row(d, "b6", 900, 448, 160, "dynamodb", "DynamoDB", h=32, isize=24, size=9)
    row(d, "b7", 746, 484, 150, "lex", "Lex (AI/ML)", h=32, isize=24, size=9)
    row(d, "b8", 900, 484, 160, "sagemaker", "SageMaker", h=32, isize=24, size=9)
    d.edge("git", "fe", "source code", dashed=True)
    d.edge("fe", "be", "connect frontend to backend\n(Amplify frontend libraries)")
    d.edge("fe", "con", "build & deploy"); d.edge("con", "cf")
    d.text("amt", 36, 530, 690, 76, "• Set of tools + services: authentication, storage, API (REST, GraphQL), CI/CD, PubSub, analytics, AI/ML predictions, monitoring…\n"
           "• Connect code from GitHub, CodeCommit, Bitbucket, GitLab, or upload directly.\n• Docs today: Amplify Gen 2 = TypeScript code-first; newest Amplify (\"Gen 3\") deploys from\n"
           "  GitHub or GitLab only (not Bitbucket) or from your machine with the CLI.", size=9, align="left", valign="top")
    d.box("tip", 20, 622, 1060, 64, "Exam\n• \"Move Salesforce / ServiceNow data into S3 or Redshift on a schedule, no custom code, optionally over PrivateLink\" → AppFlow.\n"
          "• \"Mobile / web developers need auth, storage, API and hosting with Git-based CI/CD quickly\" → Amplify (it wires Cognito, AppSync, S3… for you).\n"
          "• Amplify = \"Elastic Beanstalk for web and mobile apps\" (course comparison in the Developer section).  AppFlow ≠ DataSync (files) ≠ DMS (databases).", "exam", size=9, align="left")
    return d


OTHER = [oth_landscape, oth_cloudformation, oth_service_role, oth_ses_pinpoint, oth_session_run, oth_patch_auto, oth_cost,
         oth_outposts, oth_batch, oth_appflow_amplify]
def _fit_bottom(d, bid, gap=14):
    """Shrink a bottom text box to its lines and end the diagram just below it."""
    v = d._by_id[bid]
    v["h"] = round(len(v["lines"]) * v["size"] * 1.4 + 14)
    d.height = int(v["y"] + v["h"] + gap)


def sa_landscape():
    d = Diagram("sa-01-solution-architectures-landscape", 1100, 760, "More Solution Architectures: the whole section on one page")
    d.group("ev", 20, 46, 350, 300, "1) Event processing", "aws-appint", size=12)
    row(d, "ev1", 36, 80, 320, "sqs", "SQS + Lambda: poll, retry, DLQ on the queue")
    row(d, "ev2", 36, 122, 320, "sqs-queue", "SQS FIFO + Lambda: in order, a bad\nmessage blocks its group → DLQ")
    row(d, "ev3", 36, 172, 320, "sns", "SNS + Lambda: async, Lambda retries,\nDLQ / destination on the function")
    row(d, "ev4", 36, 222, 320, "sns-topic", "Fan-out: SNS → many SQS queues")
    row(d, "ev5", 36, 262, 320, "eventbridge", "S3 events → SNS / SQS / Lambda / EventBridge;\nCloudTrail API calls → EventBridge → SNS")
    row(d, "ev6", 36, 306, 320, "kinesis-data-streams", "API Gateway → Kinesis → Firehose → S3")
    d.group("ca", 380, 46, 340, 300, "2) Caching strategies", "aws-gen", size=12)
    row(d, "ca1", 396, 80, 310, "cloudfront", "CloudFront at the edge (TTL)")
    row(d, "ca2", 396, 122, 310, "api-gateway", "API Gateway cache (Regional)")
    row(d, "ca3", 396, 164, 310, "elasticache", "ElastiCache (Redis / Memcached) or\nDAX in front of the database")
    row(d, "ca4", 396, 214, 310, "s3", "Static content: S3 behind CloudFront")
    d.text("ca5", 392, 262, 320, 76, "Trade-offs at each layer: caching, TTL, network,\ncomputation, cost, latency. The closer to the user,\nthe faster and cheaper, but the staler the data.", size=9, align="left", valign="top")
    d.group("ip", 730, 46, 350, 300, "3) Blocking an IP address", "aws-security", size=12)
    row(d, "ip1", 746, 80, 320, "nacl", "NACL: deny rules (subnet, stateless)")
    row(d, "ip2", 746, 122, 320, "security-group", "Security group: allow rules only")
    row(d, "ip3", 746, 164, 320, "alb", "ALB: terminates the connection;\nEC2 sees the ALB's private IP")
    row(d, "ip4", 746, 214, 320, "nlb", "NLB: client IP kept → filter at the target")
    row(d, "ip5", 746, 256, 320, "waf", "WAF IP set on ALB or CloudFront;\nCloudFront geo restriction")
    d.text("ip6", 742, 306, 330, 32, "With CloudFront in front, the NACL only sees\nCloudFront IPs: block in WAF instead.", size=9, align="left", valign="top")
    d.group("hp", 20, 360, 700, 230, "4) High Performance Computing (HPC)", "aws-compute", size=12)
    row(d, "hp1", 36, 394, 330, "direct-connect", "Data in: Direct Connect, Snowball /\nSnowmobile (course), DataSync")
    row(d, "hp2", 376, 394, 330, "ec2-spot", "Compute: CPU / GPU optimised EC2,\nSpot / Spot Fleet + Auto Scaling")
    row(d, "hp3", 36, 444, 330, "ec2-instances", "Cluster placement group:\nsame AZ, low latency")
    row(d, "hp4", 376, 444, 330, "efa", "Network: ENA (enhanced networking),\nEFA (MPI, OS-bypass, Linux)")
    row(d, "hp5", 36, 494, 330, "fsx-lustre", "Storage: FSx for Lustre (S3-linked),\nEBS io2 Block Express, instance store")
    row(d, "hp6", 376, 494, 330, "parallel-cluster", "Orchestration: AWS Batch (multi-node\nparallel), ParallelCluster, PCS (newer)")
    d.text("hp7", 32, 546, 680, 36, "Use: genomics, computational chemistry, financial risk modelling, weather prediction, ML / deep learning,\nautonomous driving. Many resources in no time, more resources = faster results, pay only for what you use.", size=9, align="left", valign="top")
    d.group("ha", 730, 360, 350, 230, "5) Highly available EC2 instance", "aws-compute", size=12)
    row(d, "ha1", 746, 394, 320, "ec2-eip", "Standby EC2 + Elastic IP moved by a\nCloudWatch alarm / EventBridge + Lambda")
    row(d, "ha2", 746, 444, 320, "ec2-autoscaling", "ASG min 1 / max 1 / desired 1 in ≥ 2 AZs;\nuser data attaches the EIP (by tag)")
    row(d, "ha3", 746, 494, 320, "ebs-snapshot", "ASG + EBS: lifecycle hooks snapshot on\nterminate, restore + attach on launch")
    d.text("ha4", 742, 546, 330, 36, "EBS volumes live in one AZ: a snapshot\nis how the data crosses to the other AZ.", size=9, align="left", valign="top")
    d.box("ex", 20, 604, 1060, 140, "Extra worked examples in this sheet (beyond the course)\n"
          "• A. Serverless web app: CloudFront + S3 (static) → API Gateway → Lambda → DynamoDB (+ DAX), Cognito sign-in.\n"
          "• B. Event-driven image pipeline: S3 upload → EventBridge / SQS → Lambda → Rekognition → DynamoDB, SNS notify, DLQ for failures.\n"
          "• C. HPC cluster: ParallelCluster / PCS head node + compute fleet with EFA in a cluster placement group, FSx for Lustre linked to S3.\n"
          "• D. Global web app with caching + edge security: Route 53 → CloudFront + WAF + Shield → ALB → ASG → ElastiCache → Aurora.\n"
          "• E. Classic three-tier web app, Multi-AZ: ALB in public subnets, ASG in private app subnets, RDS Multi-AZ in DB subnets, NAT gateway per AZ.",
          "exam", size=9, align="left")
    _fit_bottom(d, "ex")
    return d


def sa_lambda_sns_sqs():
    d = Diagram("sa-02-lambda-sns-sqs-retries", 1100, 650, "Lambda, SNS & SQS: who retries, and where the failures go")
    lanes = [("q", "SQS + Lambda (poll)", "aws-appint", "sqs", "SQS standard", "Lambda polls (event source\nmapping)",
              "• Lambda polls the queue in batches. Failure → message becomes visible again after\n  the visibility timeout → retried (try, retry).\n"
              "• After maxReceiveCount the queue's redrive policy moves it to the DLQ (set on the SQS queue).\n"
              "• Partial batch response (ReportBatchItemFailures) retries only the failed messages."),
             ("f", "SQS FIFO + Lambda (poll, in order)", "aws-appint", "sqs-queue", "SQS FIFO", "Lambda processes each\nmessage group in order",
              "• Order is kept per message group ID. A failing message blocks its group (blocking):\n  later messages in that group wait until it succeeds or goes to the DLQ.\n"
              "• Other message groups keep flowing. DLQ is the FIFO queue's redrive target (a FIFO DLQ)."),
             ("s", "SNS + Lambda (push, asynchronous)", "aws-appint", "sns", "SNS topic", "Lambda invoked\nasynchronously",
              "• SNS hands the event to Lambda's internal queue and is done. Lambda retries a failed\n  async invocation twice by default (0-2 configurable), max event age up to 6 h.\n"
              "• Then the event goes to the function's DLQ (SQS / SNS) or an on-failure destination.")]
    y = 46
    for px, title, color, ic, src_lbl, fn_lbl, note in lanes:
        d.group(f"{px}g", 20, y, 1060, 136, title, color, size=12)
        node(d, f"{px}p", 50, y + 46, "users", "Producer", size=36, w=80, lsize=9)
        node(d, f"{px}src", 180, y + 46, ic, src_lbl, size=40, w=110, lsize=9)
        node(d, f"{px}fn", 340, y + 46, "lambda", fn_lbl, size=40, w=150, lsize=9)
        node(d, f"{px}dlq", 500, y + 46, "sqs-queue", "DLQ", size=36, w=80, lsize=9)
        d.edge(f"{px}p", f"{px}src", "send")
        d.edge(f"{px}src", f"{px}fn", "poll" if px != "s" else "push")
        d.edge(f"{px}fn", f"{px}dlq", "after N fails", dashed=True)
        d.text(f"{px}t", 590, y + 34, 482, 96, note, size=9, align="left", valign="top")
        y += 146
    d.box("tip", 20, y, 1060, 50, "Exam: \"Lambda must process messages in order\" → SQS FIFO + Lambda (expect blocking).  \"Failed SQS messages must be kept\" → DLQ on the queue.\n"
          "\"SNS-triggered Lambda failures must be kept\" → DLQ / on-failure destination on the FUNCTION (async invoke), not on SNS.", "exam", size=9, align="left")
    _fit_bottom(d, "tip")
    return d


def sa_fanout():
    d = Diagram("sa-03-fan-out-pattern", 1100, 560, "Fan-out pattern: deliver one message to many SQS queues")
    d.group("o1", 20, 46, 500, 300, "Option 1: the app sends to each queue itself", "aws-security", size=12)
    node(d, "app1", 50, 150, "generic-app", "App (SDK)", size=40, w=90, lsize=9)
    for i, yy in enumerate((80, 170, 260)):
        node(d, f"q1{i}", 340, yy, "sqs", f"SQS #{i + 1}", size=36, w=80, lsize=9)
        d.edge("app1", f"q1{i}", f"PUT #{i + 1}")
    d.text("o1t", 30, 312, 480, 30, "Problem: the app crashes after PUT #1 → queues 2, 3 never get it (not atomic).", size=9, align="left")
    d.group("o2", 540, 46, 540, 300, "Option 2: Fan-out with SNS (recommended)", "aws-storage", size=12)
    node(d, "app2", 570, 150, "generic-app", "App (SDK)", size=40, w=90, lsize=9)
    node(d, "sns", 720, 150, "sns", "SNS topic", size=40, w=90, lsize=9)
    d.edge("app2", "sns", "PUT once")
    for i, yy in enumerate((80, 170, 260)):
        node(d, f"q2{i}", 930, yy, "sqs", f"SQS #{i + 1}\n(subscriber)", size=36, w=100, lsize=9)
        d.edge("sns", f"q2{i}", "subscribe")
    d.text("o2t", 550, 312, 520, 30, "Push once to SNS, every subscribed SQS queue receives a copy.", size=9, align="left")
    d.box("tip", 20, 360, 1060, 186, "Fan-out facts (SNS + SQS)\n"
          "• Fully decoupled, no data loss: SQS adds persistence, delayed processing and retries of the work.  Add more SQS subscribers over time.\n"
          "• The SQS queue access policy must allow the SNS topic to write (sqs:SendMessage).\n"
          "• Cross-Region delivery works: SNS can send to SQS queues (and Lambda functions) in other Regions.\n"
          "• S3 can have only one event rule per event type + prefix combination: to send the same S3 event to many queues, fan out via SNS.\n"
          "• SNS FIFO topic → SQS FIFO queues (ordering + deduplication). SNS FIFO can also deliver to standard SQS queues.\n"
          "• Message filtering: a JSON filter policy on each subscription, so a queue only gets the messages it cares about.\n"
          "• SNS can also fan out to Kinesis Data Firehose (→ S3 or any Firehose destination).", "exam", size=9, align="left")
    _fit_bottom(d, "tip")
    return d


def sa_s3_eventbridge():
    d = Diagram("sa-04-s3-events-eventbridge-api", 1100, 760, "S3 event notifications, EventBridge (API calls) and API Gateway → Kinesis")
    d.group("s3n", 20, 46, 530, 300, "S3 event notifications", "aws-storage", size=12)
    node(d, "s3a", 60, 150, "s3-bucket", "Amazon S3 bucket", size=44, w=110, lsize=9)
    node(d, "sns", 300, 80, "sns", "SNS", size=36, w=60, lsize=9)
    node(d, "sqs", 300, 160, "sqs", "SQS", size=36, w=60, lsize=9)
    node(d, "lam", 300, 240, "lambda", "Lambda", size=36, w=70, lsize=9)
    for t in ("sns", "sqs", "lam"):
        d.edge("s3a", t, "events")
    d.text("s3t", 380, 80, 164, 260, "• S3:ObjectCreated,\n  ObjectRemoved,\n  ObjectRestore,\n  Replication…\n• Name filter (*.jpg)\n• Use: thumbnails of\n  uploaded images\n• As many S3 events\n  as you want\n• Delivered in seconds,\n  sometimes a minute\n  or longer", size=9, align="left", valign="top")
    d.group("s3e", 570, 46, 510, 300, "S3 event notifications with Amazon EventBridge", "aws-appint", size=12)
    node(d, "s3b", 600, 150, "s3-bucket", "S3 bucket", size=44, w=90, lsize=9)
    node(d, "eb", 760, 150, "eventbridge", "EventBridge\n(rules)", size=44, w=100, lsize=9)
    node(d, "tg", 960, 150, "step-functions", "Many AWS\nservices as targets", size=40, w=120, lsize=9)
    d.edge("s3b", "eb", "all events")
    d.edge("eb", "tg", "rules")
    d.text("s3et", 584, 240, 490, 100, "• Advanced filtering with JSON rules (metadata, object size, name…)\n• Multiple destinations: Step Functions, Kinesis Data Streams / Firehose…\n"
           "  (course: \"over 18 AWS services\"; EventBridge has 20+ target types today)\n• EventBridge capabilities: archive, replay events, reliable delivery", size=9, align="left", valign="top")
    d.group("api", 20, 360, 530, 230, "EventBridge: intercept API calls", "aws-mgmt", size=12)
    node(d, "usr", 40, 420, "user", "User", size=36, w=60, lsize=9)
    node(d, "ddb", 130, 420, "dynamodb", "DynamoDB\nDeleteTable", size=36, w=90, lsize=9)
    node(d, "ct", 240, 420, "cloudtrail", "CloudTrail\n(any API call)", size=36, w=90, lsize=9)
    node(d, "eb2", 350, 420, "eventbridge", "EventBridge", size=36, w=90, lsize=9)
    node(d, "sns2", 460, 420, "sns", "SNS alert", size=36, w=70, lsize=9)
    d.edge("usr", "ddb", "API call"); d.edge("ddb", "ct", "log"); d.edge("ct", "eb2", "event"); d.edge("eb2", "sns2", "alert")
    d.text("apit", 32, 500, 510, 84, "• Needs a CloudTrail trail with logging. API calls arrive in EventBridge as\n  detail-type \"AWS API Call via CloudTrail\": a rule matches and alerts.\n"
           "• Write events match by default; read-only events (Get / List / Describe)\n  need rule state ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS.", size=9, align="left", valign="top")
    d.group("kin", 570, 360, 510, 230, "API Gateway: AWS service integration (Kinesis example)", "aws-analytics", size=12)
    node(d, "cl", 590, 420, "client", "Client", size=36, w=60, lsize=9)
    node(d, "agw", 680, 420, "api-gateway", "API Gateway", size=36, w=90, lsize=9)
    node(d, "kds", 790, 420, "kinesis-data-streams", "Kinesis Data\nStreams", size=36, w=90, lsize=9)
    node(d, "fh", 900, 420, "firehose", "Firehose", size=36, w=80, lsize=9)
    node(d, "s3c", 1010, 420, "s3", "S3 (.json)", size=36, w=70, lsize=9)
    d.edge("cl", "agw", "requests"); d.edge("agw", "kds", "send"); d.edge("kds", "fh", "records"); d.edge("fh", "s3c", "store")
    d.text("kint", 582, 500, 490, 84, "• API Gateway calls Kinesis PutRecord directly (AWS service integration):\n  no Lambda in between. Clients never get AWS credentials.\n"
           "• Same idea works for SQS, SNS, Step Functions, DynamoDB…", size=9, align="left", valign="top")
    d.box("tip", 20, 604, 1060, 140, "Exam\n"
          "• \"Thumbnail every uploaded image\" → S3 event → Lambda (or S3 → SQS → Lambda to buffer).   \"Same S3 event to several consumers\" → S3 → SNS → SQS fan-out.\n"
          "• \"Filter on object size / metadata, archive and replay, many targets\" → S3 → EventBridge.\n"
          "• S3 notification destinations: SNS topic, SQS standard queue (FIFO queues are NOT supported as S3 notification targets), Lambda, EventBridge.\n"
          "• \"Alert when someone deletes a table / terminates an instance / logs in as root\" → CloudTrail → EventBridge rule → SNS.\n"
          "• \"Ingest JSON from clients into S3 without managing servers or credentials\" → API Gateway → Kinesis Data Streams → Firehose → S3.", "exam", size=9, align="left")
    _fit_bottom(d, "tip")
    return d


def sa_caching():
    d = Diagram("sa-05-caching-strategies", 1100, 640, "Caching strategies: where you can cache, and what each layer trades")
    d.group("edge", 20, 46, 1060, 280, "Request path (each layer can cache)", "aws-gen", size=12)
    node(d, "cl", 40, 120, "client", "Client", size=40, w=70, lsize=9)
    node(d, "cf", 180, 120, "cloudfront", "CloudFront (edge)\ncache + TTL", size=44, w=130, lsize=9)
    node(d, "agw", 360, 120, "api-gateway", "API Gateway\n(Regional cache)", size=44, w=120, lsize=9)
    node(d, "app", 540, 120, "lambda", "App logic\nEC2 / Lambda", size=44, w=110, lsize=9)
    node(d, "ec", 720, 60, "elasticache", "Redis / Memcached\n(ElastiCache)", size=40, w=140, lsize=9)
    node(d, "dax", 720, 180, "dax", "DAX\n(DynamoDB only)", size=40, w=120, lsize=9)
    node(d, "db", 920, 120, "database", "Database", size=44, w=90, lsize=9)
    node(d, "s3", 360, 240, "s3", "S3 (static)", size=36, w=90, lsize=9)
    d.edge("cl", "cf"); d.edge("cf", "agw", "dynamic"); d.edge("agw", "app"); d.edge("app", "ec", "cache"); d.edge("app", "dax")
    d.edge("ec", "db"); d.edge("dax", "db"); d.edge("cf", "s3", "static")
    d.text("lbl", 520, 240, 550, 76, "Closer to the client (left) = lower latency, lower cost, less load on the back end,\n"
           "but the data can be staler and invalidation is harder.  Closer to the database (right)\n= fresher, but each request travels further and costs more computation.", size=9, align="left", valign="top")
    hdr = ["Layer", "Caches what", "Control", "Watch out"]
    rows = [("CloudFront", "static files + dynamic responses at edge locations", "TTL, cache key, invalidation", "stale content until TTL / invalidation"),
            ("API Gateway", "REST API responses per stage (Regional)", "TTL (default 300 s, max 3600 s)", "per-stage cost; REST APIs only"),
            ("ElastiCache", "query results, sessions, computed objects", "app code: lazy loading / write-through, TTL", "app must handle misses + invalidation"),
            ("DAX", "DynamoDB item + query results (microseconds)", "transparent, item / query cache TTL", "DynamoDB only; not for strongly consistent reads"),
            ("Database", "its own buffer cache; read replicas", "engine settings", "the slowest + priciest place to serve reads")]
    y = _table(d, "t", 20, 340, hdr, rows, [140, 330, 290, 300], rh=30, hcolor="aws-gen")
    d.box("tip", 20, y + 10, 1060, 100, "Caching patterns (ElastiCache)\n"
          "• Lazy loading (cache-aside): read the cache; on a miss read the DB and write the result into the cache. Only requested data is cached; first read is slow; data can be stale.\n"
          "• Write-through: write to the cache every time you write to the DB. Cache always fresh, but you cache data nobody reads (add a TTL) and every write is slower.\n"
          "• TTL on every key: stale data expires by itself.  Exam: \"reduce DB read load, same queries again and again\" → ElastiCache; \"DynamoDB, microseconds\" → DAX.", "exam", size=9, align="left")
    _fit_bottom(d, "tip")
    return d


def sa_block_ip():
    d = Diagram("sa-06-blocking-ip-nacl-sg-alb-nlb", 1100, 820, "Blocking an IP address: EC2 alone, behind an ALB, behind an NLB")
    # 1) EC2 alone
    d.group("a", 20, 46, 1060, 200, "1) Public EC2 instance", "aws-security", size=12)
    node(d, "acl", 50, 110, "client", "Client\n(bad IP)", size=40, w=80, lsize=9)
    d.group("avpc", 170, 76, 600, 160, "VPC", "white", icon="vpc", size=10)
    d.group("asub", 330, 100, 420, 126, "Public subnet", "aws-public", icon="public-subnet", size=10)
    node(d, "anacl", 220, 120, "nacl", "NACL\ndeny + allow rules", size=36, w=110, lsize=9)
    node(d, "asg", 400, 120, "security-group", "Security group\n(allow rules only)", size=36, w=120, lsize=9)
    node(d, "aec2", 600, 120, "ec2-instance", "EC2: public IP +\nfirewall software\n(optional)", size=36, w=130, lsize=9)
    d.edge("acl", "anacl"); d.edge("anacl", "asg"); d.edge("asg", "aec2")
    d.text("at", 784, 80, 290, 160, "• NACL (subnet, stateless): add a DENY\n  rule for the bad IP. Rules are evaluated\n  in number order, first match wins.\n• Security group (stateful): ALLOW rules\n  only, so it cannot deny one IP; allow-list\n  the good IPs instead.\n• Firewall software on the instance: works,\n  but costs CPU and the traffic already hit you.", size=9, align="left", valign="top")
    # 2) ALB
    d.group("b", 20, 260, 1060, 230, "2) Behind an Application Load Balancer", "aws-security", size=12)
    node(d, "bcl", 50, 330, "client", "Client", size=40, w=70, lsize=9)
    d.group("bvpc", 150, 290, 700, 190, "VPC", "white", icon="vpc", size=10)
    node(d, "bnacl", 180, 340, "nacl", "NACL", size=36, w=70, lsize=9)
    d.group("bpub", 270, 314, 230, 156, "Public subnet", "aws-public", icon="public-subnet", size=10)
    node(d, "balb", 360, 350, "alb", "ALB + ALB security group\n(connection termination)", size=40, w=170, lsize=9)
    d.group("bpri", 520, 314, 320, 156, "Private subnet", "aws-private", icon="private-subnet", size=10)
    node(d, "bec2", 650, 350, "ec2-instance", "EC2 + EC2 security group\n(allows the ALB SG only)", size=40, w=180, lsize=9)
    d.edge("bcl", "bnacl"); d.edge("bnacl", "balb"); d.edge("balb", "bec2", "new connection\nfrom ALB private IP")
    d.text("bt", 862, 294, 212, 190, "• ALB ends the client's TCP\n  connection and opens a new one:\n  EC2 sees the ALB's private IP.\n• Client IP is in the\n  X-Forwarded-For header.\n• Block at the NACL, or with\n  AWS WAF on the ALB (next\n  diagram). EC2 firewall can't\n  see the client IP at L3.", size=9, align="left", valign="top")
    # 3) NLB
    d.group("c", 20, 504, 1060, 230, "3) Behind a Network Load Balancer", "aws-security", size=12)
    node(d, "ccl", 50, 574, "client", "Client", size=40, w=70, lsize=9)
    d.group("cvpc", 150, 534, 700, 190, "VPC", "white", icon="vpc", size=10)
    node(d, "cnacl", 180, 584, "nacl", "NACL", size=36, w=70, lsize=9)
    d.group("cpub", 270, 558, 230, 156, "Public subnet", "aws-public", icon="public-subnet", size=10)
    node(d, "cnlb", 360, 594, "nlb", "NLB + NLB security group\n(no WAF on an NLB)", size=40, w=170, lsize=9)
    d.group("cpri", 520, 558, 320, 156, "Private subnet", "aws-private", icon="private-subnet", size=10)
    node(d, "cec2", 650, 594, "ec2-instance", "EC2 + EC2 security group\n(sees the client IP)", size=40, w=180, lsize=9)
    d.edge("ccl", "cnacl"); d.edge("cnacl", "cnlb"); d.edge("cnlb", "cec2", "client IP\npreserved")
    d.text("ct", 862, 538, 212, 190, "• NLB passes traffic through\n  (layer 4): client IP preservation\n  is ON by default for instance\n  targets (OFF for IP targets,\n  TCP / TLS).\n• NLB security groups: only if\n  added when the NLB is created.\n• AWS WAF does not attach to\n  an NLB: use NACL / SG.", size=9, align="left", valign="top")
    d.box("tip", 20, 748, 1060, 60, "Exam: \"Block one malicious IP\" → NACL DENY rule (security groups can't deny).  \"Block an IP / range at layer 7, rate-limit, SQL injection\" → AWS WAF (IP set) on ALB / API Gateway / CloudFront.\n"
          "Behind an ALB the instance sees only the ALB's IP (read X-Forwarded-For).  Behind an NLB (instance targets) the instance sees the real client IP.", "exam", size=9, align="left")
    _fit_bottom(d, "tip")
    return d


def sa_block_ip_waf_cf():
    d = Diagram("sa-07-blocking-ip-waf-cloudfront", 1100, 640, "Blocking an IP address: ALB + WAF, and CloudFront + WAF in front")
    d.group("a", 20, 46, 1060, 220, "4) ALB + AWS WAF", "aws-security", size=12)
    node(d, "acl", 50, 116, "client", "Client", size=40, w=70, lsize=9)
    d.group("avpc", 150, 76, 700, 180, "VPC", "white", icon="vpc", size=10)
    node(d, "anacl", 180, 126, "nacl", "NACL", size=36, w=70, lsize=9)
    node(d, "awaf", 290, 86, "waf", "AWS WAF (IP address\nfiltering)", size=32, w=150, lsize=9)
    d.group("apub", 270, 170, 230, 80, "Public subnet", "aws-public", icon="public-subnet", size=10)
    node(d, "aalb", 360, 196, "alb", "ALB (+ SG)", size=36, w=100, lsize=9)
    d.group("apri", 520, 100, 320, 150, "Private subnet", "aws-private", icon="private-subnet", size=10)
    node(d, "aec2", 650, 140, "ec2-instance", "EC2 (private IP,\nSG allows ALB SG)", size=40, w=140, lsize=9)
    d.edge("acl", "anacl"); d.edge("anacl", "aalb"); d.edge("aalb", "aec2"); d.edge("awaf", "aalb", dashed=True)
    d.text("at", 862, 80, 212, 180, "• WAF web ACL on the ALB:\n  IP set match statement\n  (up to 10,000 IPs / ranges\n  per IP set), rate-based rules,\n  managed rules.\n• Can match the IP in a header\n  such as X-Forwarded-For\n  (forwarded IP config).", size=9, align="left", valign="top")
    d.group("b", 20, 280, 1060, 250, "5) CloudFront + WAF in front of the ALB", "aws-security", size=12)
    node(d, "bcl", 50, 360, "client", "Client", size=40, w=70, lsize=9)
    node(d, "bcf", 160, 360, "cloudfront", "CloudFront\n(geo restriction)", size=40, w=110, lsize=9)
    node(d, "bwaf", 160, 456, "waf", "AWS WAF\n(IP filtering)", size=36, w=110, lsize=9)
    d.group("bvpc", 290, 310, 560, 210, "VPC", "white", icon="vpc", size=10)
    node(d, "bnacl", 310, 360, "nacl", "NACL: NOT\nhelpful", size=36, w=80, lsize=9)
    d.group("bpub", 400, 334, 200, 176, "Public subnet", "aws-public", icon="public-subnet", size=10)
    node(d, "balb", 470, 370, "alb", "ALB (public)\nSG: CloudFront\nprefix list only", size=36, w=120, lsize=9)
    d.group("bpri", 620, 334, 220, 176, "Private subnet", "aws-private", icon="private-subnet", size=10)
    node(d, "bec2", 700, 380, "ec2-instance", "EC2 (private IP)", size=36, w=110, lsize=9)
    d.edge("bcl", "bcf"); d.edge("bcf", "bnacl", "CloudFront\npublic IPs"); d.edge("bnacl", "balb"); d.edge("balb", "bec2")
    d.edge("bwaf", "bcf", dashed=True)
    d.text("bt", 862, 314, 212, 210, "• The ALB only sees CloudFront\n  edge IPs, so a NACL deny for\n  the client IP does nothing.\n• Block at the edge: WAF on\n  CloudFront (IP set) and\n  CloudFront geo restriction\n  (allow / block countries).\n• Lock the ALB to CloudFront:\n  SG with the managed prefix list\n  + a secret custom header.", size=9, align="left", valign="top")
    d.box("tip", 20, 544, 1060, 82, "Exam + newer than the course\n"
          "• \"Users from one country must be blocked, CloudFront in front\" → CloudFront geo restriction (or a WAF geo match rule).  \"Block a bad IP, CloudFront in front\" → WAF on CloudFront, not a NACL.\n"
          "• ALB SG: allow only com.amazonaws.global.cloudfront.origin-facing (weight 55 of the 60-rule SG quota) + check a secret header.\n"
          "• CloudFront VPC origins (2024): the ALB / NLB / EC2 can sit in a PRIVATE subnet with no public IP at all; NACL inbound rules are not evaluated for that traffic.", "exam", size=9, align="left")
    _fit_bottom(d, "tip")
    return d


def sa_hpc_services():
    d = Diagram("sa-08-hpc-services", 1100, 780, "High Performance Computing (HPC) on AWS: the four building blocks")
    d.text("why", 20, 40, 1060, 36, "Why the cloud: create a very high number of resources in no time, speed up time to results by adding more, pay only for what you use.\n"
           "Use: genomics, computational chemistry, financial risk modelling, weather prediction, machine learning, deep learning, autonomous driving.", size=9, align="left", valign="top")
    d.group("dm", 20, 86, 520, 250, "Data management & transfer", "aws-migration", size=12)
    row(d, "dm1", 36, 120, 490, "direct-connect", "AWS Direct Connect: move GB/s of data to the cloud\nover a private, secure network")
    row(d, "dm2", 36, 172, 490, "snowball", "Snowball & Snowmobile (course): move PB of data.\nNow: Snow Family closed to new customers")
    row(d, "dm3", 36, 224, 490, "datasync", "AWS DataSync: large data between on-premises and\nS3, EFS, FSx (all FSx types today, not just Windows)")
    d.text("dm4", 32, 280, 500, 50, "Newer: for physical moves AWS now points new customers to\nAWS Data Transfer Terminals or partners; online = DataSync.", size=9, align="left", valign="top")
    d.group("cn", 560, 86, 520, 250, "Compute & networking", "aws-compute", size=12)
    row(d, "cn1", 576, 120, 490, "ec2-instances", "EC2: CPU optimised, GPU optimised (and HPC instances\nsuch as Hpc6a / Hpc7g)")
    row(d, "cn2", 576, 172, 490, "ec2-spot", "Spot Instances / Spot Fleet for cost savings + Auto Scaling")
    row(d, "cn3", 576, 214, 490, "ec2-instance", "Cluster placement group: same rack, same AZ, low latency;\nup to 10 Gbps single flow (5 Gbps outside)")
    row(d, "cn4", 576, 266, 490, "efa", "Enhanced networking (ENA, SR-IOV) and Elastic Fabric\nAdapter (EFA) for MPI: see the next diagram")
    d.group("st", 20, 350, 520, 290, "Storage", "aws-storage", size=12)
    d.text("st0", 32, 380, 300, 18, "Instance-attached storage", size=10, bold=True, align="left")
    row(d, "st1", 36, 400, 490, "ebs-volume", "EBS: up to 256,000 IOPS per volume with io2 Block Express\n(Nitro instances; 4,000 MiB/s, 64 TiB)")
    row(d, "st2", 36, 452, 490, "ec2-instance", "Instance store: millions of IOPS, linked to the instance,\nlow latency, lost when the instance stops")
    d.text("st3", 32, 500, 300, 18, "Network storage", size=10, bold=True, align="left")
    row(d, "st4", 36, 520, 240, "s3", "S3: large blobs, not\na file system")
    row(d, "st5", 286, 520, 240, "efs", "EFS: throughput by mode\n(Elastic / Provisioned)")
    row(d, "st6", 36, 576, 490, "fsx-lustre", "FSx for Lustre: HPC-optimised distributed file system, millions\nof IOPS, sub-ms latency, linked to S3 (lazy load + export)")
    d.group("ao", 560, 350, 520, 290, "Automation & orchestration", "aws-compute", size=12)
    row(d, "ao1", 576, 384, 490, "batch", "AWS Batch: multi-node parallel jobs run ONE job across\nmany EC2 instances (main node + child nodes)")
    row(d, "ao2", 576, 436, 490, "batch", "Batch schedules jobs and launches EC2 instances to match")
    row(d, "ao3", 576, 478, 490, "parallel-cluster", "AWS ParallelCluster: open-source cluster management tool;\nYAML config file, pcluster CLI, CloudFormation underneath")
    row(d, "ao4", 576, 530, 490, "parallel-cluster", "Creates the cluster (head node, queues, instance types),\nSlurm scheduler, EFA on with Efa: Enabled: true")
    row(d, "ao5", 576, 582, 490, "pcs", "AWS Parallel Computing Service (PCS): managed Slurm.\nNow AWS's recommendation for new HPC + AI clusters")
    d.box("tip", 20, 654, 1060, 112, "Exam + newer than the course\n"
          "• \"Tightly coupled, nodes talk constantly (MPI), lowest latency\" → EFA + cluster placement group (one AZ).  \"Loosely coupled / embarrassingly parallel\" → Spot + Batch across AZs.\n"
          "• \"Scratch file system for HPC reading S3 data, highest throughput\" → FSx for Lustre linked to S3.   \"Single job that spans many instances\" → Batch multi-node parallel jobs.\n"
          "• ParallelCluster 3.16.0+ no longer supports AWS Batch as a scheduler (Slurm only); its docs recommend AWS PCS for HPC and AI workloads.\n"
          "• \"Intel 82599 VF\" is the legacy (Xen-era) enhanced networking interface, up to 10 Gbps; ENA is the current one.", "exam", size=9, align="left")
    _fit_bottom(d, "tip")
    return d


def sa_ena_efa():
    d = Diagram("sa-09-enhanced-networking-ena-efa", 1100, 700, "EC2 Enhanced Networking (ENA, Intel 82599 VF) vs Elastic Fabric Adapter (EFA)")
    d.group("en", 20, 46, 520, 330, "Enhanced networking (SR-IOV)", "aws-compute", size=12)
    d.text("ent", 32, 76, 500, 36, "Higher bandwidth, higher PPS (packets per second), consistently lower latency.\nNo extra cost; the AMI needs the driver.", size=9, align="left", valign="top")
    node(d, "ena", 80, 130, "ena", "Option 1: Elastic Network\nAdapter (ENA)\nup to 100 Gbps", size=48, w=170, lsize=9)
    node(d, "intel", 330, 130, "eni", "Option 2: Intel 82599 VF\nup to 10 Gbps\nLEGACY (Xen: C3, C4, M4, R3…)", size=48, w=190, lsize=9)
    d.text("en2", 32, 240, 500, 130, "• Every current (Nitro) instance type uses ENA.\n• Single flow: 5 Gbps normally, up to 10 Gbps inside a cluster\n  placement group.  ENA Express (SRD) raises a single flow to\n  25 Gbps between instances in the same AZ.\n"
           "• Traffic still goes through the OS kernel's TCP/IP stack.", size=9, align="left", valign="top")
    d.group("ef", 560, 46, 520, 330, "Elastic Fabric Adapter (EFA)", "aws-compute", size=12)
    d.text("eft", 572, 76, 500, 36, "Improved ENA for HPC (and ML training): ENA + OS-bypass.\nGreat for inter-node communication, tightly coupled workloads.", size=9, align="left", valign="top")
    d.box("app", 600, 124, 160, 36, "MPI / NCCL app", "card", size=10, auto_icon=False)
    d.box("lf", 600, 172, 160, 36, "Libfabric", "card", size=10, auto_icon=False)
    d.box("k", 800, 172, 140, 36, "Linux kernel\nTCP/IP stack", "gray", size=9, auto_icon=False)
    node(d, "efa", 656, 236, "efa", "EFA device", size=44, w=110, lsize=9)
    d.edge("app", "lf"); d.edge("lf", "efa", "OS-bypass")
    d.edge("app", "k", "normal IP traffic", dashed=True); d.edge("k", "efa", dashed=True)
    d.text("ef2", 572, 300, 500, 70, "• Uses the Message Passing Interface (MPI) standard (Open MPI,\n  Intel MPI) and NCCL for GPUs, via Libfabric.\n• Bypasses the Linux kernel: low latency, reliable transport (SRD).", size=9, align="left", valign="top")
    hdr = ["", "ENA", "EFA"]
    rows = [("What", "enhanced networking NIC", "ENA + OS-bypass interface"),
            ("Best for", "general high-throughput networking", "tightly coupled HPC (MPI), distributed ML"),
            ("OS", "Linux and Windows", "Linux (Windows: only AWS CDI SDK apps, else acts as ENA)"),
            ("Scope", "any IP traffic, routable", "EFA traffic not routable: can't cross AZs or VPCs"),
            ("Pair with", "any placement", "cluster placement group, SG allowing itself")]
    y = _table(d, "t", 20, 390, hdr, rows, [160, 400, 500], rh=28, hcolor="aws-compute")
    d.box("tip", 20, y + 10, 1060, 120, "Exam\n"
          "• \"Higher bandwidth and PPS, lower latency, no extra cost\" → enhanced networking (ENA).   \"Tightly coupled HPC, MPI, inter-node latency\" → EFA (Linux).\n"
          "• \"10 Gbps, older instance\" → Intel 82599 VF (legacy).  New instances → ENA.\n"
          "• EFA alone is not enough: also launch in a cluster placement group, one AZ, same instance type, in one launch request.\n"
          "• Newer: EFA-only interfaces (just the EFA device, no IP) for extra fabric cards on GPU instances.", "exam", size=9, align="left")
    _fit_bottom(d, "tip")
    return d


def sa_ha_ec2():
    d = Diagram("sa-10-highly-available-ec2", 1100, 940, "Creating a highly available EC2 instance: three ways")
    d.group("a", 20, 46, 1060, 260, "1) Standby instance + Elastic IP moved by automation", "aws-compute", size=12)
    node(d, "acl", 50, 120, "users", "Users\n(\"What time is it?\")", size=40, w=120, lsize=9)
    node(d, "aeip", 240, 120, "ec2-eip", "Elastic IP", size=40, w=80, lsize=9)
    node(d, "apub", 420, 80, "ec2-instance", "Public EC2\n(\"5:30 pm!\")", size=40, w=100, lsize=9)
    node(d, "acw", 620, 80, "cw-alarm", "CloudWatch Event\n(or alarm on a metric)", size=40, w=150, lsize=9)
    node(d, "alam", 820, 80, "lambda", "Lambda: start the standby\n+ attach the Elastic IP", size=40, w=170, lsize=9)
    node(d, "astb", 420, 214, "ec2-instance", "Standby EC2", size=40, w=100, lsize=9)
    d.edge("acl", "aeip"); d.edge("aeip", "apub", "attachment"); d.edge("apub", "acw", "monitor"); d.edge("acw", "alam", "trigger")
    d.edge("alam", "astb", "start + move EIP", dashed=True)
    d.text("at", 560, 190, 510, 110, "• The Elastic IP is the fixed address clients use; moving it to the\n  standby instance is the failover.\n• Today you'd use an EventBridge rule (CloudWatch Events was renamed)\n  or a CloudWatch alarm action.\n• Cheapest, but you write and test the failover code yourself.", size=9, align="left", valign="top")
    d.group("b", 20, 320, 1060, 290, "2) Auto Scaling group (min 1 / max 1 / desired 1) across 2 AZs", "aws-compute", size=12)
    node(d, "bcl", 50, 410, "users", "Users", size=40, w=70, lsize=9)
    node(d, "beip", 170, 410, "ec2-eip", "Elastic IP", size=40, w=80, lsize=9)
    d.group("basg", 300, 350, 500, 250, "Auto Scaling group", "white", icon="asg-group", size=10)
    d.group("baz1", 320, 380, 220, 200, "Availability Zone 1", "white", dashed=True, size=10)
    node(d, "bec1", 400, 430, "ec2-instance", "Public EC2\n(terminated)", size=40, w=110, lsize=9)
    d.group("baz2", 560, 380, 220, 200, "Availability Zone 2", "white", dashed=True, size=10)
    node(d, "bec2", 640, 430, "ec2-instance", "Replacement EC2\n(user data attaches\nthe EIP by tag)", size=40, w=140, lsize=9)
    d.edge("bcl", "beip"); d.edge("beip", "bec1", dashed=True); d.edge("bec1", "bec2", "replacement")
    d.text("bt", 812, 352, 262, 250, "ASG settings\n• 1 min, 1 max, 1 desired\n• ≥ 2 AZs\n• EC2 user data attaches the\n  Elastic IP (found by tag)\n• EC2 instance role allows the\n  API call to attach the EIP\n  (ec2:AssociateAddress)\n\nASG replaces a failed instance\nin another AZ by itself: no\nstandby to pay for.", size=9, align="left", valign="top")
    d.group("c", 20, 624, 1060, 300, "3) ASG + EBS: keep the data with lifecycle hooks", "aws-compute", size=12)
    d.group("caz1", 40, 660, 320, 200, "Availability Zone 1", "white", dashed=True, size=10)
    node(d, "cec1", 70, 700, "ec2-instance", "Public EC2", size=40, w=90, lsize=9)
    node(d, "cvol1", 220, 700, "ebs-volume", "EBS volume", size=40, w=90, lsize=9)
    node(d, "csnap", 440, 700, "ebs-snapshot", "EBS snapshot\n+ tags", size=40, w=110, lsize=9)
    d.group("caz2", 600, 660, 320, 200, "Availability Zone 2", "white", dashed=True, size=10)
    node(d, "cvol2", 640, 700, "ebs-volume", "EBS volume\ncreated + attached", size=40, w=120, lsize=9)
    node(d, "cec2", 800, 700, "ec2-instance", "Replacement EC2", size=40, w=110, lsize=9)
    d.edge("cec1", "cvol1"); d.edge("cvol1", "csnap", "terminate hook:\nsnapshot")
    d.edge("csnap", "cvol2", "launch hook:\nrestore"); d.edge("cvol2", "cec2")
    d.text("ct", 40, 866, 1030, 54, "• On the ASG terminate lifecycle hook: take an EBS snapshot (+ tags).  On the launch lifecycle hook: create a volume from the snapshot in the new AZ and attach it.\n"
           "• Why: an EBS volume lives in ONE AZ; a snapshot (stored regionally) is how its data moves to another AZ.  The Elastic IP is attached by user data as in (2).\n"
           "• Lifecycle hooks hold the instance in a wait state: default heartbeat timeout 3,600 s (1 hour).", size=9, align="left", valign="top")
    return d


def sa_ex_serverless_web():
    d = Diagram("sa-11-example-serverless-web-app", 1100, 660, "Worked example A: serverless web app (static site + REST API + database)")
    node(d, "u", 40, 150, "users", "Users\n(browser / mobile)", size=44, w=120, lsize=9)
    node(d, "r53", 180, 150, "route53", "Route 53\n(alias → CloudFront)", size=40, w=130, lsize=9)
    node(d, "cf", 330, 150, "cloudfront", "CloudFront\n(+ WAF)", size=44, w=100, lsize=9)
    node(d, "s3", 330, 290, "s3-bucket", "S3: HTML / JS / CSS\n(private, OAC)", size=40, w=130, lsize=9)
    node(d, "cog", 180, 290, "cognito", "Cognito user pool\n(sign-up / sign-in, JWT)", size=40, w=150, lsize=9)
    d.group("reg", 470, 50, 610, 380, "Region", "white", icon="region", size=10)
    node(d, "agw", 510, 150, "api-gateway", "API Gateway\n(Cognito authorizer,\nthrottling, cache)", size=44, w=140, lsize=9)
    node(d, "lam", 690, 150, "lambda", "Lambda\n(business logic)", size=44, w=110, lsize=9)
    node(d, "dax", 850, 90, "dax", "DAX (optional:\nmicrosecond reads)", size=40, w=130, lsize=9)
    node(d, "ddb", 980, 150, "dynamodb", "DynamoDB\n(on-demand)", size=44, w=100, lsize=9)
    node(d, "sm", 690, 300, "secrets-manager", "Secrets Manager /\nParameter Store", size=36, w=130, lsize=9)
    node(d, "cw", 850, 300, "cloudwatch", "CloudWatch logs +\nmetrics, X-Ray", size=36, w=130, lsize=9)
    node(d, "ses", 980, 300, "sqs", "SQS: slow work\n(e-mails, reports)", size=36, w=120, lsize=9)
    d.edge("u", "r53"); d.edge("r53", "cf"); d.edge("cf", "s3", "static"); d.edge("cf", "agw", "/api/*")
    d.edge("u", "cog", "log in", dashed=True); d.edge("agw", "lam"); d.edge("lam", "dax"); d.edge("dax", "ddb"); d.edge("lam", "ddb")
    d.edge("lam", "sm", dashed=True); d.edge("lam", "ses", "async", dashed=True)
    d.box("flow", 20, 444, 1060, 200, "How a request flows, and why each piece\n"
          "1. Route 53 alias → CloudFront. Static files come from a private S3 bucket through Origin Access Control (OAC): users can't bypass CloudFront.\n"
          "2. The browser logs in with Cognito and gets a JWT; API calls to /api/* go through CloudFront to API Gateway, whose Cognito authorizer checks the token.\n"
          "3. API Gateway throttles, validates and (REST) caches; Lambda runs the logic; DynamoDB stores data (on-demand = no capacity planning). DAX if reads must be microseconds.\n"
          "4. Slow work (e-mails, PDFs) goes to SQS and another Lambda, so the API answers fast.  Secrets in Secrets Manager; logs, metrics and traces in CloudWatch / X-Ray.\n"
          "Why serverless: no servers to patch, scales to zero and to spikes, pay per request.  Watch: Lambda 15-min limit, cold starts, DynamoDB key design.\n"
          "Exam keywords: \"no servers to manage\", \"unpredictable traffic\", \"pay only when used\" → this pattern.  \"Users sign in\" → Cognito user pool.", "exam", size=9, align="left")
    _fit_bottom(d, "flow")
    return d


def sa_ex_event_pipeline():
    d = Diagram("sa-12-example-event-driven-image-pipeline", 1100, 680, "Worked example B: event-driven image processing pipeline")
    node(d, "u", 40, 140, "users", "Users upload\n(pre-signed URL)", size=44, w=120, lsize=9)
    node(d, "s3", 190, 140, "s3-bucket", "S3 uploads/\nbucket", size=44, w=100, lsize=9)
    node(d, "eb", 340, 140, "eventbridge", "EventBridge rule\n(suffix .jpg, size\n< 20 MB)", size=44, w=130, lsize=9)
    node(d, "q", 500, 140, "sqs", "SQS queue\n(buffer)", size=44, w=90, lsize=9)
    node(d, "dlq", 500, 290, "sqs-queue", "DLQ\n(after 5 tries)", size=40, w=100, lsize=9)
    node(d, "lam", 650, 140, "lambda", "Lambda: thumbnail\n+ call Rekognition", size=44, w=130, lsize=9)
    node(d, "rk", 650, 290, "rekognition", "Rekognition\n(labels, moderation)", size=40, w=130, lsize=9)
    node(d, "out", 820, 60, "s3-bucket", "S3 thumbnails/\n(another bucket)", size=40, w=120, lsize=9)
    node(d, "ddb", 820, 170, "dynamodb", "DynamoDB\n(metadata, labels)", size=40, w=120, lsize=9)
    node(d, "sns", 980, 170, "sns", "SNS: notify user /\nmoderation team", size=40, w=120, lsize=9)
    node(d, "alarm", 330, 290, "cw-alarm", "CloudWatch alarm on\nDLQ depth > 0", size=40, w=140, lsize=9)
    d.edge("u", "s3", "PUT"); d.edge("s3", "eb", "Object Created"); d.edge("eb", "q"); d.edge("q", "lam", "poll (batch)")
    d.edge("q", "dlq", "maxReceiveCount", dashed=True); d.edge("lam", "rk"); d.edge("lam", "out"); d.edge("lam", "ddb"); d.edge("ddb", "sns", "Streams → Lambda")
    d.edge("dlq", "alarm", dashed=True)
    d.box("flow", 20, 400, 1060, 264, "How it works, and the design choices\n"
          "1. The client uploads straight to S3 with a pre-signed URL (no web server in the data path).\n"
          "2. S3 sends Object Created events to EventBridge; a rule filters on suffix and size (S3 native notifications only filter on prefix / suffix).\n"
          "3. EventBridge → SQS buffers spikes: 10,000 uploads at once just make the queue longer. Lambda polls in batches; concurrency grows with the backlog.\n"
          "4. Lambda makes the thumbnail, writes it to a DIFFERENT bucket (writing back to the same prefix would re-trigger itself: an infinite loop), asks Rekognition for labels.\n"
          "5. Metadata goes to DynamoDB; DynamoDB Streams → Lambda → SNS tells the user or a moderation team.\n"
          "6. A message that fails 5 times goes to the DLQ (redrive policy on the queue); a CloudWatch alarm on DLQ depth pages someone; redrive later.\n"
          "Why: every step is decoupled and scales on its own; failures are kept, not lost; you pay per image.\n"
          "Variants: need order per user → SQS FIFO with MessageGroupId = user ID.  Several consumers of the same upload → S3 → SNS → many SQS (fan-out).\n"
          "Multi-step with waits / human approval → Step Functions instead of chaining Lambdas.  Video → MediaConvert / Rekognition Video (async, SNS on completion).", "exam", size=9, align="left")
    _fit_bottom(d, "flow")
    return d


def sa_ex_hpc_cluster():
    d = Diagram("sa-13-example-hpc-cluster", 1100, 760, "Worked example C: tightly coupled HPC cluster (weather / CFD simulation)")
    node(d, "dc", 30, 250, "corp-dc", "On-prem lab\n(input data)", size=44, w=110, lsize=9)
    node(d, "dx", 30, 370, "direct-connect", "Direct Connect /\nDataSync", size=40, w=110, lsize=9)
    node(d, "eng", 30, 110, "user", "Engineer\n(SSH / web portal)", size=40, w=120, lsize=9)
    d.group("reg", 170, 46, 910, 470, "Region", "white", icon="region", size=10)
    node(d, "s3", 200, 330, "s3-bucket", "S3: input data +\nresults (lifecycle →\nGlacier)", size=44, w=130, lsize=9)
    d.group("vpc", 360, 76, 700, 426, "VPC", "white", icon="vpc", size=10)
    d.group("az", 380, 106, 670, 386, "Availability Zone 1 (single AZ on purpose)", "white", dashed=True, size=10)
    node(d, "head", 410, 150, "parallel-cluster", "Head node\n(ParallelCluster or\nPCS managed Slurm)", size=44, w=140, lsize=9)
    node(d, "fsx", 410, 330, "fsx-lustre", "FSx for Lustre\n(scratch or persistent,\nlinked to S3)", size=44, w=150, lsize=9)
    d.group("pg", 580, 140, 450, 220, "Cluster placement group (same instance type)", "aws-compute", size=10)
    for i, (xx, yy) in enumerate(((610, 180), (720, 180), (830, 180), (940, 180), (610, 270), (720, 270), (830, 270), (940, 270))):
        node(d, f"n{i}", xx, yy, "hpc-instance", "EFA", size=36, w=50, lsize=8)
    d.text("pgt", 596, 326, 430, 30, "Compute nodes (Hpc7a / Hpc6a / C7i…), each with an EFA, MPI over Libfabric", size=9, align="left")
    node(d, "spot", 600, 400, "ec2-spot", "Spot queue for loosely\ncoupled pre/post jobs", size=36, w=150, lsize=9)
    node(d, "cw", 800, 400, "cloudwatch", "CloudWatch dashboard\n+ budget alarms", size=36, w=150, lsize=9)
    d.edge("dc", "dx"); d.edge("dx", "s3", "bulk data"); d.edge("eng", "head", "submit job")
    d.edge("s3", "fsx", "lazy load\n/ export", both=True); d.edge("head", "n0", "Slurm"); d.edge("fsx", "n4", "POSIX mount")
    d.box("flow", 20, 530, 1060, 216, "How it works, and the design choices\n"
          "1. Data arrives in S3 (Direct Connect / DataSync; physical transfer for PBs). FSx for Lustre is linked to the bucket: files load on first access, results export back to S3.\n"
          "2. The engineer submits a job to Slurm on the head node. ParallelCluster (open source, YAML config, CloudFormation underneath) or AWS PCS (managed Slurm) scales compute up for the job and down to zero after.\n"
          "3. Compute nodes sit in ONE cluster placement group in ONE AZ, same instance type, each with an EFA: MPI traffic bypasses the kernel for the lowest latency. EFA traffic can't cross AZs anyway.\n"
          "4. Loosely coupled steps (pre-processing, parameter sweeps) run on Spot in another queue, or as AWS Batch array / multi-node jobs.\n"
          "5. Results go back to S3, lifecycle to Glacier; delete the FSx scratch file system after the run to stop paying.\n"
          "Why: thousands of cores for hours instead of a cluster bought for years.  Trade-off: single AZ = an AZ outage stops the run (checkpoint to FSx / S3 often).\n"
          "Exam: \"tightly coupled, MPI, lowest inter-node latency\" → EFA + cluster placement group.  \"Fast shared file system over S3 data\" → FSx for Lustre.", "exam", size=9, align="left")
    _fit_bottom(d, "flow")
    return d


def sa_ex_global_cache():
    d = Diagram("sa-14-example-global-web-caching-edge", 1100, 700, "Worked example D: global web app with caching at every layer + edge security")
    node(d, "u", 30, 160, "users", "Users\nworldwide", size=44, w=90, lsize=9)
    node(d, "r53", 150, 160, "route53", "Route 53\n(alias)", size=40, w=90, lsize=9)
    d.group("edge", 260, 46, 250, 330, "Edge (global)", "aws-gen", size=10)
    node(d, "cf", 340, 170, "cloudfront", "CloudFront\n(cache static + some\ndynamic, TTL)", size=44, w=150, lsize=9)
    node(d, "waf", 280, 70, "waf", "WAF: IP sets, rate\nlimit, managed rules", size=36, w=130, lsize=9)
    node(d, "sh", 420, 70, "shield", "Shield (Std\nfree; Advanced)", size=36, w=100, lsize=9)
    d.group("reg", 530, 46, 550, 330, "Region (VPC, 2+ AZs)", "white", icon="region", size=10)
    node(d, "alb", 560, 150, "alb", "ALB (VPC origin\nor SG = CloudFront\nprefix list)", size=40, w=130, lsize=9)
    node(d, "asg", 720, 150, "ec2-autoscaling", "EC2 Auto Scaling\n(stateless app)", size=40, w=120, lsize=9)
    node(d, "ec", 880, 90, "elasticache", "ElastiCache Redis /\nValkey: sessions +\nhot queries", size=40, w=140, lsize=9)
    node(d, "aur", 880, 240, "aurora", "Aurora (writer +\nread replicas)", size=40, w=120, lsize=9)
    d.edge("u", "r53"); d.edge("r53", "cf"); d.edge("cf", "alb", "cache miss\n(dynamic)"); d.edge("alb", "asg"); d.edge("asg", "ec", "1. cache")
    d.edge("asg", "aur", "2. on miss"); d.edge("waf", "cf", dashed=True); d.edge("sh", "cf", dashed=True)
    d.text("hit", 560, 280, 510, 80, "Hit ratios multiply: if CloudFront serves 80 % and Redis 90 % of the rest,\nonly 2 % of requests reach Aurora.  Reads that still miss go to Aurora\nreplicas (reader endpoint); writes go to the writer.", size=9, align="left", valign="top")
    d.box("flow", 20, 390, 1060, 296, "How it works, and the design choices\n"
          "1. Route 53 alias → CloudFront. Static assets (and cacheable API GETs) are served from edge locations; TTLs and the cache key decide freshness. Invalidate on deploy.\n"
          "2. WAF on CloudFront blocks bad IPs, countries, bots and floods before they reach the Region; Shield Standard is on for free (Advanced for DDoS cost protection + response team).\n"
          "3. The ALB accepts traffic only from CloudFront: CloudFront VPC origin (ALB in private subnets), or SG with the CloudFront managed prefix list + a secret header.\n"
          "4. The app tier is stateless (sessions in ElastiCache), so the Auto Scaling group can add / remove instances in any AZ.\n"
          "5. App code uses lazy loading with a TTL for hot reads, write-through for data that must be fresh; Aurora replicas take the remaining reads.\n"
          "Why: lower latency for far-away users, far less load (and cost) on the database, attacks stopped at the edge.\n"
          "Going multi-Region: Aurora Global Database (secondary Region reads, < 1 min promotion) + Route 53 latency / failover routing, or Global Accelerator for TCP/UDP.\n"
          "Exam keywords: \"global users, static + dynamic, reduce latency\" → CloudFront.  \"Session state lost when instances scale in\" → ElastiCache / DynamoDB sessions.\n"
          "\"Read-heavy DB, same queries\" → ElastiCache.  \"Protect against SQL injection / bad IPs at the edge\" → WAF on CloudFront.", "exam", size=9, align="left")
    _fit_bottom(d, "flow")
    return d


def sa_ex_three_tier():
    d = Diagram("sa-15-example-three-tier-multi-az", 1100, 760, "Worked example E: classic three-tier web app, highly available across two AZs")
    node(d, "u", 30, 220, "users", "Users", size=44, w=70, lsize=9)
    node(d, "r53", 30, 340, "route53", "Route 53", size=40, w=80, lsize=9)
    d.group("reg", 130, 46, 950, 480, "Region", "white", icon="region", size=10)
    d.group("vpc", 150, 76, 910, 440, "VPC 10.0.0.0/16", "white", icon="vpc", size=10)
    node(d, "igw", 170, 210, "igw", "Internet\ngateway", size=36, w=80, lsize=9)
    for k, (x0, az) in enumerate(((270, "Availability Zone A"), (670, "Availability Zone B"))):
        d.group(f"az{k}", x0, 100, 380, 406, az, "white", dashed=True, size=10)
        d.group(f"pub{k}", x0 + 14, 128, 352, 100, "Public subnet (web tier entry)", "aws-public", icon="public-subnet", size=9)
        node(d, f"nat{k}", x0 + 260, 158, "nat-gateway", "NAT gateway", size=34, w=90, lsize=9)
        d.group(f"app{k}", x0 + 14, 240, 352, 120, "Private subnet (app tier)", "aws-private", icon="private-subnet", size=9)
        node(d, f"ec2{k}", x0 + 60, 276, "ec2-instance", "EC2 (ASG)", size=36, w=80, lsize=9)
        node(d, f"ec2b{k}", x0 + 170, 276, "ec2-instance", "EC2 (ASG)", size=36, w=80, lsize=9)
        d.group(f"db{k}", x0 + 14, 372, 352, 124, "Private subnet (data tier)", "aws-private", icon="private-subnet", size=9)
        node(d, f"rds{k}", x0 + (230 if k == 0 else 60), 410, "rds", "RDS primary" if k == 0 else "RDS standby\n(sync replica)", size=36, w=100, lsize=9)
        node(d, f"ec{k}", x0 + (60 if k == 0 else 230), 410, "elasticache", "ElastiCache\nnode", size=36, w=90, lsize=9)
    node(d, "alb", 640, 150, "alb", "ALB (spans both\npublic subnets)", size=44, w=110, lsize=9)
    d.edge("u", "r53"); d.edge("r53", "igw", "alias → ALB"); d.edge("igw", "alb")
    d.edge("alb", "ec2b0"); d.edge("alb", "ec21")
    d.edge("rds0", "rds1", "Multi-AZ\nsync")
    d.box("flow", 20, 540, 1060, 206, "How it works, and the design choices\n"
          "• Three subnet tiers per AZ: public (ALB, NAT gateway), private app (EC2 in one Auto Scaling group spanning both AZs), private data (RDS, ElastiCache).\n"
          "• Security groups chain by reference: ALB SG allows 443 from the internet → app SG allows the port only from the ALB SG → DB SG allows 3306/5432 only from the app SG.\n"
          "• One NAT gateway PER AZ so an AZ failure doesn't cut the other AZ's outbound internet (patches, APIs). S3 / DynamoDB through gateway endpoints (free, no NAT cost).\n"
          "• RDS Multi-AZ: synchronous standby in AZ B, automatic failover (same endpoint). Add read replicas for read scaling; ElastiCache for hot reads and sessions.\n"
          "• ALB health checks + ASG replace bad instances; target tracking on CPU / request count scales the tier.  Backups: RDS automated backups + snapshots, AMIs via launch template.\n"
          "Why: the textbook answer for \"highly available, scalable, secure\" when the app needs servers (legacy, long-running, OS access).\n"
          "Exam: ALB needs subnets in ≥ 2 AZs.  \"DB must survive an AZ failure\" → Multi-AZ (not a read replica).  \"Private instances need updates\" → NAT gateway in a public subnet.", "exam", size=9, align="left")
    _fit_bottom(d, "flow")
    return d


SOLUTIONS = [sa_landscape, sa_lambda_sns_sqs, sa_fanout, sa_s3_eventbridge, sa_caching, sa_block_ip, sa_block_ip_waf_cf,
             sa_hpc_services, sa_ena_efa, sa_ha_ec2, sa_ex_serverless_web, sa_ex_event_pipeline, sa_ex_hpc_cluster,
             sa_ex_global_cache, sa_ex_three_tier]


ALL = [iam_big_picture, policy_anatomy, policy_evaluation, access_methods, role_assume, mfa_password,
       security_tools, shared_responsibility,
       global_infra,
       ec2_instance_types, ec2_security_groups, ec2_purchase_options, ec2_spot,
       ec2_ips, placement_groups, eni_hibernate,
       storage_compare, ebs_snapshots_ami, ebs_volume_types, efs_classes,
       elb_types, alb_flow, asg,
       rds_replicas_multiaz, aurora, rds_backup_proxy, elasticache] + ROUTE53 + S3 + CLOUDFRONT + STORAGE_EXTRAS + MESSAGING + EKS + CONTAINERS + SERVERLESS + DATABASES + ANALYTICS + ML + MONITORING + IDENTITY + SECURITY + VPC + DR + OTHER
       rds_replicas_multiaz, aurora, rds_backup_proxy, elasticache] + ROUTE53 + S3 + CLOUDFRONT + STORAGE_EXTRAS + MESSAGING + EKS + CONTAINERS + SERVERLESS + DATABASES + ANALYTICS + ML + MONITORING + IDENTITY + SECURITY + VPC + DR + SOLUTIONS

if __name__ == "__main__":
    force = "--force" in sys.argv
    warnings = []
    for build in ALL:
        diagram = build()
        warnings += diagram.warnings
        path = diagram.save(OUT, force=force)
        print(f"{'wrote  ' if path else 'skipped'} {diagram.name}.drawio.svg"
              f"{'' if path else '  (exists; use --force to overwrite)'}")
    for w in warnings:
        print("WARN", w)
