#!/usr/bin/env python3
"""Create the draw.io diagrams used by interview-prep/interviews/2026-12-17-doverunner-devops/ (dv-*).

Run once:  python3 tools/diagrams_doverunner.py
Existing .drawio.svg files are skipped (they may have been edited in draw.io);
pass --force to regenerate them from this script anyway.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from drawio_svg import Diagram  # noqa: E402
from diagrams_aws import node, row, square  # noqa: E402

OUT = (Path(__file__).resolve().parents[1] / "interview-prep" / "interviews" / "2026-12-17-doverunner-devops"
       / "diagrams")


def company_and_role():
    d = Diagram("dv-01-company-and-role", 1180, 720, "DoveRunner: what it sells, and what its DevOps engineer keeps running")
    d.group("prod", 20, 48, 560, 300, "Products (doverunner.com, rebranded 17 Mar 2025)", "aws-security", aws=True, size=12)
    node(d, "mas", 70, 92, "mobile-app", "Mobile App Security\n(ex-AppSealing)", w=160)
    d.text("mas-d", 34, 168, 250, 170, "• Anti-tamper, anti-decompile,\n  anti-repackaging (RASP)\n• Root / jailbreak / emulator\n  and debugger detection\n• No-code: sealing.jar CLI uploads\n  the APK/AAB, gets it back sealed\n• Must be re-signed afterwards", size=10, align="left", valign="top")
    node(d, "cs", 350, 92, "kms", "Content Security\n(ex-PallyCon)", w=160)
    d.text("cs-d", 300, 168, 270, 170, "• Multi-DRM: Widevine, FairPlay,\n  PlayReady, WisePlay, NCG\n• License service on AWS,\n  multi-region, claims 99.95%\n• SPEKE with MediaConvert /\n  MediaPackage\n• Forensic watermarking", size=10, align="left", valign="top")
    d.group("infra", 600, 48, 560, 300, "What DevOps runs behind it ([Likely] inference)", "aws-compute", aws=True, size=12)
    node(d, "r53", 630, 96, "route53", "Regional endpoints\nTokyo · India · Jakarta", w=150)
    node(d, "s3", 790, 96, "s3", "Upload / download\n(S3 pre-signed URLs)", w=140)
    node(d, "sqs", 930, 96, "sqs", "Job queue", w=110)
    node(d, "eks", 1060, 96, "eks", "Sealing workers\n(autoscale on queue)", w=150)
    d.edge("r53", "s3"); d.edge("s3", "sqs"); d.edge("sqs", "eks")
    d.text("inf-t", 616, 200, 530, 140, "• Per-region stacks (data residency for BFSI customers)\n• CI/CD for backend services AND SDKs (Android, iOS on macOS runners)\n• Secrets: signing keys, CLI auth keys, DRM keys (KMS / HSM)\n• Monitoring: status page + SLOs for the license service\n• Security bar: least privilege, signed artifacts, audited access",
           size=10, align="left", valign="top")
    d.group("jd", 20, 368, 1140, 300, "JD requirement → your evidence (gaps in red: map them, never claim them)", "card", aws=True, size=12)
    rows = [
        ("CI/CD: Jenkins, GitHub Actions, GitLab CI", "GitLab CI (Perfios) · Jenkins → Argo CD, deploy 10 → 2 min (Koko)", "GitHub Actions"),
        ("Docker + Kubernetes in production", "Swarm → EKS · 3 clusters ~100 pods · EKS Auto Mode · images −30-40%", ""),
        ("AWS, GCP or Azure", "Terraform VPC/EC2/RDS/ELB/R53 · EKS cost −30% · SAA in preparation", "GCP / Azure"),
        ("Bash, Python or Go", "Shell in every role · Python basic · Ansible 2 h → 20 min", "Go"),
        ("Prometheus, Grafana or ELK", "Federated Prometheus · Grafana · Blackbox on M-Pesa / Africa's Talking", "ELK (trainee only)"),
        ("(implied) security mindset", "Secrets Manager + K8s · IAM Identity Center · SonarCloud · hardening", "Trivy / Snyk / Vault"),
    ]
    for i, (req, ev, gap) in enumerate(rows):
        y = 402 + i * 42
        d.box(f"rq{i}", 36, y, 300, 36, req, "aws-gen", size=10, bold_first=False, align="left", auto_icon=False)
        d.box(f"ev{i}", 342, y, 600, 36, ev, "green", size=10, bold_first=False, align="left", auto_icon=False)
        d.box(f"gp{i}", 948, y, 196, 36, gap or "no gap", "red" if gap else "card", size=10, bold_first=False, auto_icon=False)
        square(d, f"rq{i}", f"ev{i}", f"gp{i}")
    d.text("cap", 20, 676, 1140, 40, "Years: JD header 7-10, required quals 3+; you: 6+ total, 5.7 in DevOps/SRE. Round 1 is where depth beats years:\nanswer with your projects and numbers, and show a method on scenarios.", size=11)
    return d


def cicd_gitops():
    d = Diagram("dv-02-cicd-gitops-pipeline", 1200, 600, "CI builds, tests and gates once; GitOps promotes the same image to every environment")
    d.group("ci", 20, 48, 760, 250, "CI (Jenkins / GitLab CI / GitHub Actions)", "aws-appint", aws=True, size=12)
    node(d, "dev", 40, 92, "user", "Developer\nmerge to main", w=100)
    node(d, "git", 140, 92, "git-repo", "App repo", w=90)
    node(d, "test", 240, 92, "cli", "Lint + unit\ntests", w=90)
    node(d, "sast", 340, 92, "inspector", "SonarCloud\nquality gate", w=100)
    node(d, "build", 445, 92, "container-image", "Build image\ntag = git SHA", w=100)
    node(d, "scan", 550, 92, "finding", "Image scan\n(fail HIGH/CRIT)", w=110)
    node(d, "ecr", 665, 92, "ecr", "ECR (immutable\ntags, replicated)", w=110)
    for a, b in [("dev", "git"), ("git", "test"), ("test", "sast"), ("sast", "build"), ("build", "scan"), ("scan", "ecr")]:
        d.edge(a, b)
    d.text("ci-t", 36, 190, 730, 100, "Fail fast and cheap first (lint, tests) · secrets from the CI store, never in the file · OIDC to AWS, no access keys\n"
           "Third-party actions/plugins pinned by commit SHA (trivy-action tags were hijacked in Mar 2026)\n"
           "Build ONCE: the same image digest goes to dev, stage and prod",
           size=10, align="left", valign="top")
    d.group("gitops", 800, 48, 380, 250, "GitOps handoff", "aws-mgmt", aws=True, size=12)
    node(d, "cfg", 840, 92, "git-repo", "Config repo\n(Helm values / overlays)", w=150)
    node(d, "argo", 1050, 92, "eks", "Argo CD\n(in each cluster)", w=130)
    d.edge("ecr", "cfg", "CI commits\nnew tag")
    d.edge("cfg", "argo", "pull + sync")
    d.text("go-t", 816, 190, 350, 100, "Rollback = git revert · drift = OutOfSync\nselfHeal reverts kubectl edits · prune deletes\nNo cluster credentials in CI\nKoko: deploy time 10 min → 2 min", size=10, align="left", valign="top")
    d.group("envs", 20, 318, 1160, 210, "Promotion: same image, one Git change per environment", "aws-compute", aws=True, size=12)
    envs = [("dv", "Dev cluster", "auto-sync on every merge"), ("st", "Stage cluster", "integration + smoke tests"),
            ("pr", "Prod: Mumbai", "manual approval, canary/rolling"), ("pr2", "Prod: Seoul", "after Mumbai is healthy")]
    for i, (k, lab, sub) in enumerate(envs):
        x = 60 + i * 285
        node(d, k, x + 80, 360, "eks", lab, w=200)
        d.text(f"{k}-s", x, 428, 240, 20, sub, size=10, italic=True)
    d.edge("dv", "st", "promote"); d.edge("st", "pr", "approve"); d.edge("pr", "pr2", "metrics OK")
    d.edge("argo", "dv", dashed=True, points=[(1072, 312), (162, 312)])
    d.text("cap", 20, 538, 1160, 56, "Deployment safety in the cluster: readiness probes + maxUnavailable 0 + PDB + preStop sleep; Argo Rollouts canary with automatic\n"
           "rollback on the Prometheus error rate. Continuous DELIVERY (approval to prod) is the norm for BFSI customers, not continuous deployment.", size=11)
    return d


def docker_multistage():
    d = Diagram("dv-03-docker-multistage", 1100, 560, "Multi-stage build: build tools stay in the builder; only the app reaches the runtime image")
    d.group("b", 20, 48, 450, 380, "Stage 1: builder  (python:3.12-slim + build-essential)", "aws-gen", aws=True, size=12)
    layers = [("FROM python:3.12-slim AS builder", "card"), ("RUN apt-get update && install build-essential\n&& rm -rf /var/lib/apt/lists/*   (one layer)", "card"),
              ("COPY requirements.txt .   ← changes rarely", "green"), ("RUN pip install --no-cache-dir --prefix=/install", "green"),
              ("(source code not needed here)", "card")]
    for i, (lab, col) in enumerate(layers):
        d.box(f"bl{i}", 40, 84 + i * 64, 410, 52, lab, col, size=10, bold_first=False, align="left", auto_icon=False)
        square(d, f"bl{i}")
    d.group("r", 630, 48, 450, 380, "Stage 2: runtime  (python:3.12-slim, no compilers)", "aws-compute", aws=True, size=12)
    rlayers = [("FROM python:3.12-slim", "card"), ("RUN useradd --system --uid 10001 app", "card"),
               ("COPY --from=builder /install /usr/local", "green"), ("COPY --chown=app:app src/ ./src/   ← changes often: LAST", "yellow"),
               ("USER 10001 · EXPOSE 8080 · ENTRYPOINT [\"python\", ...] (exec form)", "card")]
    for i, (lab, col) in enumerate(rlayers):
        d.box(f"rl{i}", 650, 84 + i * 64, 410, 52, lab, col, size=10, bold_first=False, align="left", auto_icon=False)
        square(d, f"rl{i}")
    d.edge("bl3", "rl2", "only /install\nis copied")
    d.box("res", 20, 444, 1060, 100,
          "Result: smaller image (no gcc, no apt lists, no pip cache), fewer CVEs, faster pulls on new nodes. Koko: images 30-40% smaller.\n"
          "Cache rule: layers that change rarely go first. A code change rebuilds only the last COPY; a requirements change reinstalls dependencies.\n"
          "Exec-form ENTRYPOINT makes the app PID 1, so it receives SIGTERM and shuts down gracefully (shell form: /bin/sh is PID 1).",
          "white", size=11, align="left")
    return d


def k8s_pod_startup():
    d = Diagram("dv-04-k8s-pod-startup", 1200, 640, "kubectl apply → traffic: who does what, in order")
    node(d, "kc", 40, 70, "cli", "1. kubectl apply", w=120)
    d.group("cp", 180, 48, 620, 260, "Control plane (managed by EKS)", "aws-compute", aws=True, icon="eks", size=12)
    node(d, "api", 220, 92, "k8s-api", "2. API server\nauthn · RBAC · admission", w=170)
    node(d, "etcd", 220, 200, "k8s-etcd", "etcd (state)", w=120)
    node(d, "dc", 430, 92, "k8s-deploy", "3. Deployment\ncontroller → RS", w=140)
    node(d, "rs", 580, 92, "k8s-rs", "4. ReplicaSet controller\n→ 3 Pending pods", w=170)
    node(d, "sch", 500, 200, "k8s-sched", "5. Scheduler: filter + score\n→ nodeName", w=200)
    d.edge("kc", "api"); d.edge("api", "etcd", points=[(205, 114), (205, 222)]); d.edge("api", "dc", dashed=True)
    d.edge("dc", "rs"); d.edge("rs", "sch", dashed=True)
    d.group("nd", 180, 330, 620, 290, "Worker node (EC2 in a private subnet)", "white", aws=True, icon="ec2-instance", size=12)
    steps = [("k8s-kubelet", "6. kubelet sees\nthe pod"), ("eni", "7. CNI: pod IP\nfrom the VPC"), ("k8s-vol", "8. Mount volumes\n(Secrets, PVC)"),
             ("ecr", "9. Pull image\n(ECR)"), ("k8s-pod", "10. Init containers,\nthen app starts")]
    for i, (ic, lab) in enumerate(steps):
        node(d, f"n{i}", 210 + i * 118, 380, ic, lab, w=120)
        if i:
            d.edge(f"n{i-1}", f"n{i}")
    d.edge("sch", "n0", "bind", dashed=True)
    d.text("pr", 200, 470, 580, 140, "11. startupProbe passes (slow starters protected)\n12. readinessProbe passes → pod Ready → EndpointSlice adds its IP\n13. kube-proxy updates rules → Service traffic arrives\n14. livenessProbe runs for the pod's lifetime (failure = container restart)",
           size=11, align="left", valign="top")
    d.group("fail", 820, 48, 360, 572, "Where it gets stuck (kubectl describe → Events)", "red", aws=True, size=12)
    fails = [("Pending", "No node fits: requests too big, taints,\naffinity, PVC AZ, no pod IPs\n→ autoscaler adds a node"),
             ("ContainerCreating", "Volume attach (EBS in another AZ),\nCNI out of IPs, Secret missing"),
             ("ImagePullBackOff", "Wrong tag, no ECR permission,\nno NAT route, rate limit"),
             ("CrashLoopBackOff", "App exits: config/env, DB unreachable,\nliveness kills slow start,\nexec format error (arm vs amd)"),
             ("OOMKilled (137)", "Memory limit exceeded"),
             ("Running, 0/1 Ready", "Readiness failing: path/port,\ndependency down")]
    y = 84
    for i, (s, why) in enumerate(fails):
        h = 26 + 15 * why.count("\n") + 30
        d.box(f"f{i}", 836, y, 328, h, f"{s}\n{why}", "card", size=10, align="left", auto_icon=False)
        square(d, f"f{i}")
        y += h + 8
    return d


def aws_multi_region():
    d = Diagram("dv-05-aws-multi-region", 1240, 760, "Two regions, same design: Route 53 sends users to the nearest healthy region")
    node(d, "users", 560, 50, "users", "Users / sealing CLI / players", w=220)
    node(d, "r53", 580, 136, "route53", "Route 53: latency routing\n+ health checks → failover", w=220)
    d.edge("users", "r53")
    for k, (x, reg, code, cidr) in enumerate([(20, "Mumbai", "ap-south-1", "10.20.0.0/16"), (630, "Seoul", "ap-northeast-2", "10.10.0.0/16")]):
        d.group(f"reg{k}", x, 230, 590, 470, f"Region {reg} ({code})", "white", icon="region", dashed=True)
        d.group(f"vpc{k}", x + 16, 266, 558, 420, f"VPC {cidr}  (non-overlapping CIDRs)", "white", icon="vpc")
        d.group(f"pub{k}", x + 32, 302, 526, 92, "Public subnets × 3 AZs", "aws-public", icon="public-subnet", size=12)
        L = k == 0          # Mumbai: request path on the right; Seoul: on the left (keeps the cross-region arrow short)
        a, b = (x + 400, x + 90) if L else (x + 90, x + 380)
        node(d, f"alb{k}", a - 20, 326, "alb", "ALB (needs ≥ 2 AZs)", size=36, w=150)
        node(d, f"nat{k}", b - 20, 326, "nat-gateway", "NAT GW per AZ", size=36, w=150)
        d.group(f"app{k}", x + 32, 408, 526, 120, "Private app subnets × 3 AZs (/20: pods use VPC IPs)", "aws-private", icon="private-subnet", size=12)
        node(d, f"eks{k}", a - 20, 440, "eks", "EKS (pods spread\nacross AZs)", size=36, w=140)
        node(d, f"sqs{k}", x + 250, 440, "sqs", "SQS jobs", size=36, w=100)
        node(d, f"sm{k}", b - 20, 440, "secrets-manager", "Secrets Manager\n+ KMS", size=36, w=130)
        d.group(f"data{k}", x + 32, 542, 526, 128, "Private data subnets (no internet route)", "aws-private", icon="private-subnet", size=12)
        node(d, f"rds{k}", a - 20, 574, "aurora", "Aurora / RDS\nMulti-AZ", size=36, w=130)
        node(d, f"s3{k}", b - 20, 574, "s3", "S3 via gateway\nendpoint", size=36, w=130)
        d.edge(f"alb{k}", f"eks{k}"); d.edge(f"eks{k}", f"rds{k}")
        d.edge(f"eks{k}", f"nat{k}", "outbound", dashed=True)
        d.edge("r53", f"alb{k}")
    d.edge("rds0", "rds1", "Aurora Global DB /\ncross-region replica", dashed=True, both=True)
    d.text("cap", 20, 708, 1200, 48, "Design for AZ failure always (3 AZs, NAT per AZ, Multi-AZ DB); for Region failure when the SLO needs it (99.95% ≈ 21.6 min/month).\n"
           "Private instance has no internet? Check: route 0.0.0.0/0 → NAT, NAT in a public subnet with an IGW route, SG/NACL outbound + ephemeral return ports.", size=11)
    return d


def terraform_workflow():
    d = Diagram("dv-06-terraform-workflow", 1140, 560, "Terraform: code → init → plan → apply, state in S3 with a lock")
    node(d, "code", 40, 80, "document", ".tf code in Git\n(root + modules)", w=140)
    node(d, "init", 230, 80, "cli", "terraform init\nproviders, modules, backend", w=180)
    node(d, "plan", 450, 80, "cfn-change-set", "terraform plan -out=tfplan\n+ create · ~ update · -/+ replace", w=210)
    node(d, "apply", 700, 80, "cfn-stack", "terraform apply tfplan\nexactly what was reviewed", w=200)
    node(d, "aws", 960, 80, "aws-cloud", "AWS APIs\n(VPC, EKS, RDS…)", w=150)
    for a, b in [("code", "init"), ("init", "plan"), ("plan", "apply"), ("apply", "aws")]:
        d.edge(a, b)
    d.group("be", 300, 210, 540, 150, "Remote backend (shared by the team)", "aws-storage", aws=True, size=12)
    node(d, "state", 350, 246, "s3-bucket", "S3: terraform.tfstate\nversioned · encrypted · private", w=200)
    node(d, "lock", 600, 246, "padlock", ".tflock in S3 (use_lockfile)\nTerraform ≥ 1.10; DynamoDB = old", w=220)
    d.edge("plan", "state", "read", dashed=True)
    d.edge("apply", "lock", "lock + write", dashed=True)
    d.box("cmp", 20, 380, 540, 160, "Plan compares three things\n• your code (desired)\n• the state file (what Terraform created, real IDs)\n• the real world (refreshed from AWS APIs)\nDifference between state and reality = DRIFT\n(nightly plan -detailed-exitcode: exit 2 = changes)",
          "white", size=11, align="left", auto_icon=False)
    d.box("rules", 580, 380, 540, 160, "Rules that come up in interviews\n• for_each keyed by name, not count (index shift = recreate)\n• lifecycle prevent_destroy on databases; read -/+ lines!\n• state holds secrets → lock the bucket down\n• dir per env/region (live/prod/ap-south-1/network)\n• import {} blocks + moved {} blocks instead of state surgery",
          "yellow", size=11, align="left", auto_icon=False)
    return d


def bash_pipeline():
    d = Diagram("dv-07-bash-pipeline", 1180, 520, "awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -n 3")
    stages = [
        ("log", "access.log", "10.0.1.5 … \"GET …\" 200 …\n10.0.1.7 … \"POST …\" 502 …\n10.0.1.5 …\n(8 lines)", "document"),
        ("awk", "awk '{print $1}'", "10.0.1.5\n10.0.1.7\n10.0.1.5\n10.0.1.9 …", "cli"),
        ("s1", "sort", "10.0.1.5 ×4\n10.0.1.7 ×3\n10.0.1.9\n(grouped)", "cli"),
        ("uq", "uniq -c", "4 10.0.1.5\n3 10.0.1.7\n1 10.0.1.9", "cli"),
        ("s2", "sort -rn", "biggest count first\n-n numeric\n-r reverse", "cli"),
        ("hd", "head -n 3", "top 3 clients", "cli"),
    ]
    for i, (k, lab, out, ic) in enumerate(stages):
        x = 30 + i * 190
        node(d, k, x + 55, 60, ic, lab, w=170)
        d.box(f"{k}-o", x, 140, 170, 96, out, "card", size=10, bold_first=False, align="left", auto_icon=False)
        square(d, f"{k}-o")
        if i:
            d.edge(stages[i - 1][0], k)
    d.box("w1", 20, 260, 560, 120, "Without sort before uniq -c\nuniq only merges ADJACENT duplicates, so 10.0.1.5 shows up\nseveral times with count 1: wrong totals.\nWithout -n in the second sort: \"10\" sorts before \"9\" (text order).",
          "red", size=11, align="left", auto_icon=False)
    d.box("w2", 600, 260, 560, 120, "Why awk, not grep\ngrep finds LINES; awk understands COLUMNS ($1 IP, $9 status,\n$NF last field) and does float maths (averages, rates).\nPick the tool by the question: filter = grep, columns/maths = awk.",
          "green", size=11, align="left", auto_icon=False)
    d.box("w3", 20, 396, 1140, 100, "Flags you missed in past interviews\ngrep -E '5[0-9]{2}' = extended regex ({2} works without backslashes) · sed -i 's/a/b/g' = edit the file in place (without -i it only prints)\n"
          "find /var/log -name '*.log' -mtime +7 -delete = older than 7 days (run with -print first) · set -euo pipefail = stop on errors, unset vars, failed pipes",
          "yellow", size=11, align="left", auto_icon=False)
    return d


def automation_flow():
    d = Diagram("dv-08-automation-script-flow", 1160, 520, "Every ops script has the same shape; the exit code is its API")
    node(d, "in", 40, 70, "document", "Input\nargs · env vars · files", w=150)
    node(d, "work", 260, 70, "lambda-fn", "Parse / call APIs\nregex · boto3 paginator\nnet/http with timeout", w=170)
    node(d, "dec", 490, 70, "eventbridge-rule", "Decide\nthreshold · dry run first\n--delete only on a flag", w=170)
    node(d, "out", 720, 70, "cw-metrics", "Output\nstdout = results\nstderr = diagnostics", w=160)
    node(d, "rc", 950, 70, "cw-alarm", "Exit code\n0 healthy · 1 problem\n2 usage error", w=160)
    for a, b in [("in", "work"), ("work", "dec"), ("dec", "out"), ("out", "rc")]:
        d.edge(a, b)
    d.group("who", 20, 200, 1120, 130, "Who reads the exit code", "aws-mgmt", aws=True, size=12)
    for i, (ic, lab) in enumerate([("cli", "cron / systemd timer"), ("cfn-stack", "CI job (Jenkins, GitLab)"), ("k8s-cronjob", "Kubernetes CronJob"),
                                   ("prometheus", "Prometheus / Blackbox"), ("server", "Nagios check")]):
        row(d, f"w{i}", 40 + i * 220, 240, 210, ic, lab)
    d.box("bash", 20, 350, 360, 150, "Bash when\n• gluing commands (kubectl, aws, curl)\n• text filtering: grep/awk/sed\n• < ~50 lines, no data structures", "green", size=11, align="left", auto_icon=False)
    d.box("py", 400, 350, 360, 150, "Python when\n• AWS APIs (boto3), JSON/YAML\n• maths: percentiles, rates\n• needs tests, retries, argparse", "blue", size=11, align="left", auto_icon=False)
    d.box("go", 780, 350, 360, 150, "Go when\n• a tool many teams run / ship as a container\n• high concurrency (goroutines)\n• exporters, operators, CLIs (static binary)", "purple", size=11, align="left", auto_icon=False)
    return d


def observability_stack():
    d = Diagram("dv-09-observability-stack", 1220, 660, "Metrics and logs: per-cluster Prometheus, central view, alerts to people")
    for k, (x, name) in enumerate([(20, "EKS cluster: prod"), (300, "EKS cluster: stage"), (580, "EKS cluster: dev")]):
        d.group(f"c{k}", x, 48, 260, 250, name, "white", aws=True, icon="eks", size=12)
        row(d, f"ex{k}", x + 14, 84, 232, "server", "node-exporter · kube-state-metrics\ncAdvisor · app /metrics", h=44, size=9)
        node(d, f"p{k}", x + 108, 150, "prometheus", "Prometheus\n(scrape 15-30 s, local alerts)", w=200)
        d.edge(f"ex{k}", f"p{k}", "scrape")
    node(d, "bb", 900, 80, "cw-synthetics", "Blackbox Exporter\nprobes M-Pesa / Africa's Talking", w=220)
    node(d, "central", 400, 360, "prometheus", "Central Prometheus\n(/federate, match[] = key series)", w=240)
    for k in range(3):
        d.edge(f"p{k}", "central", "federate", dashed=True)
    d.edge("bb", "central", "probe_success")
    node(d, "graf", 150, 470, "grafana", "Grafana\none view of all envs", w=170)
    node(d, "am", 650, 470, "cw-alarm", "Alertmanager\ngroup · dedupe · route · silence", w=220)
    node(d, "pd", 920, 470, "chat", "Slack / PagerDuty\n(severity: page vs ticket)", w=200)
    d.edge("central", "graf"); d.edge("central", "am", "rules fire"); d.edge("am", "pd")
    d.group("logs", 870, 210, 330, 220, "Logs path (ELK / EFK)", "aws-analytics", aws=True, size=12)
    row(d, "fb", 886, 246, 300, "logs", "Fluent Bit DaemonSet\n(tails container logs)", h=44)
    row(d, "es", 886, 300, 300, "opensearch", "Elasticsearch / OpenSearch\n(index per day, ILM)", h=44)
    row(d, "kb", 886, 354, 300, "opensearch-dashboards", "Kibana / Dashboards", h=44)
    d.edge("fb", "es"); d.edge("es", "kb")
    d.text("cap", 20, 580, 1180, 70, "Metric types: counter (rate()), gauge, histogram (histogram_quantile, keep le), summary (not aggregatable).\n"
           "Golden signals: latency, traffic, errors, saturation. Alert on symptoms with for: durations; SLO 99.95% = 21.6 min/month budget.\n"
           "Today's alternative to federation: remote_write to Thanos / Mimir / Amazon Managed Prometheus for global view + long retention.", size=11)
    return d


def devsecops_gates():
    d = Diagram("dv-10-devsecops-gates", 1200, 560, "Security gates from commit to runtime (✓ = on your resume)")
    stages = [
        ("code", "1. Code", "git-repo", "Branch protection, reviews\nSecret scanning + push protection\nSAST: SonarCloud ✓\nSCA: dependency CVEs"),
        ("build", "2. Build", "cli", "Ephemeral runners\nOIDC to AWS, no keys\nPinned actions (commit SHA)\nBase image pinned by digest"),
        ("art", "3. Artifact", "ecr", "Image scan: fail fixable\nHIGH/CRITICAL (--exit-code 1)\nSBOM (CycloneDX)\nSign (cosign), ECR immutable"),
        ("dep", "4. Deploy", "k8s-api", "GitOps only (Argo CD)\nAdmission: signed, allowed\nregistry, non-root, limits\nPod Security restricted"),
        ("run", "5. Runtime", "guardduty", "IRSA / Pod Identity per pod ✓\nSecrets Manager + KMS ✓\nNetworkPolicy default-deny\nGuardDuty · CloudTrail · patching"),
    ]
    for i, (k, lab, ic, body) in enumerate(stages):
        x = 20 + i * 236
        d.group(f"g{k}", x, 48, 220, 260, lab, "aws-security", aws=True, size=12)
        node(d, k, x + 88, 84, ic, "", size=44)
        d.text(f"{k}-t", x + 8, 140, 204, 160, body, size=10, align="left", valign="top")
        if i:
            d.edge(stages[i - 1][0], k)
    d.box("inc", 20, 326, 1160, 104, "Why the pipeline itself is the target (2025-2026)\n"
          "tj-actions/changed-files (Mar 2025): tags repointed, CI secrets dumped · Trivy (19-20 Mar 2026, CVE-2026-33634): 76 of 77 trivy-action tags\n"
          "force-pushed + malicious Trivy v0.69.4 stole runner credentials · Fix: pin by SHA/digest, least-privilege tokens, rotate secrets after exposure",
          "red", size=11, align="left", auto_icon=False)
    d.box("dr", 20, 446, 1160, 96, "DoveRunner context: their CI signs and seals other companies' apps (sealing.jar auth key, re-signing keys) and the license service\n"
          "holds content keys. Signing keys = top-tier secrets: HSM / secret store, scoped access, audited, never on laptops. Leaked key → revoke/rotate FIRST.",
          "yellow", size=11, align="left", auto_icon=False)
    return d


def request_path():
    d = Diagram("dv-11-request-path", 1200, 520, "curl https://in-api.example.com/v1/seal: four steps, each with its own failure")
    steps = [
        ("dns", "1. DNS", "route53", "resolv.conf → resolver →\nroot → .com → Route 53\nA / AAAA / CNAME, TTL", "Could not resolve host\n→ dig +short, nslookup"),
        ("tcp", "2. TCP :443", "router", "SYN → SYN-ACK → ACK\nephemeral source port\n(32768-60999)", "refused = nothing listening\ntimeout = SG/NACL/route drop\n→ nc -zv host 443"),
        ("tls", "3. TLS", "cert-manager", "ClientHello + SNI\ncert chain + hostname +\nexpiry verified, ECDHE", "expired / hostname mismatch\n→ openssl s_client\n   -servername host"),
        ("http", "4. HTTP", "alb", "POST /v1/seal + headers\nALB → healthy target →\napp → status code", "401/403 auth · 404 path\n502 bad resp · 503 no targets\n504 timeout → curl -v, LB logs"),
    ]
    node(d, "cl", 30, 60, "client", "curl / CLI", w=100)
    prev = "cl"
    for i, (k, lab, ic, how, fail) in enumerate(steps):
        x = 160 + i * 260
        d.group(f"g{k}", x, 48, 240, 380, lab, "aws-gen", aws=True, size=12)
        node(d, k, x + 98, 84, ic, "", size=44)
        d.box(f"{k}-h", x + 12, 144, 216, 110, how, "card", size=10, bold_first=False, align="left", auto_icon=False)
        d.box(f"{k}-f", x + 12, 268, 216, 140, fail, "red", size=10, bold_first=False, align="left", auto_icon=False)
        square(d, f"{k}-h", f"{k}-f")
        d.edge(prev, k)
        prev = k
    d.text("cap", 20, 440, 1160, 70, "curl -w 'dns:%{time_namelookup} connect:%{time_connect} tls:%{time_appconnect} ttfb:%{time_starttransfer} total:%{time_total}\\n' -o /dev/null -s URL\n"
           "splits the latency by step. curl -v shows the resolved IP, TLS version, certificate and every header.", size=11)
    return d


def incident_flow():
    d = Diagram("dv-12-incident-flow", 1200, 520, "Scenario answers: say the method out loud, mitigate before root cause")
    steps = [
        ("det", "1. Detect", "cw-alarm", "Alert / customer report\nWhat changed? Since when?\nWho is affected (region,\nendpoint, customer)?"),
        ("tri", "2. Triage", "cw-metrics", "Impact + severity\nOpen the incident channel\nDeploy annotations,\nerror rate, p99, saturation"),
        ("mit", "3. Mitigate", "backup-restore", "Rollback (git revert)\nScale out / fail over region\nDisable the feature\nCustomers first"),
        ("res", "4. Resolve", "ssm-automation", "Root cause from evidence:\nmetrics → logs → traces\n→ config diff\nFix forward with a test"),
        ("rca", "5. Prevent", "document", "Blameless RCA\nAlert that would have\ncaught it earlier\nAutomate / test / runbook"),
    ]
    for i, (k, lab, ic, body) in enumerate(steps):
        x = 20 + i * 236
        d.group(f"g{k}", x, 48, 220, 250, lab, "aws-mgmt" if i != 2 else "green", aws=True, size=12)
        node(d, k, x + 88, 84, ic, "", size=44)
        d.text(f"{k}-t", x + 10, 140, 200, 150, body, size=10, align="left", valign="top")
        if i:
            d.edge(steps[i - 1][0], k)
    d.box("star", 20, 318, 580, 180, "Behavioural answers: STAR\nSituation (2 sentences) → Task (your job) →\nAction (\"I\" for what you built, \"we\" for team diagnosis) →\nResult (a number: 10 → 2 min, −30% cost, 2 h → 20 min)\nThen stop and ask: \"Should I go deeper on any part?\"",
          "white", size=11, align="left", auto_icon=False)
    d.box("say", 620, 318, 560, 180, "Phrases that help\n\"Let me think about the order I'd check this in.\"\n\"First I'd confirm impact and mitigate, then root cause.\"\n\"I haven't used X in production; I've used Y: here's the mapping.\"\n\"In my last project…\" + a number, not \"generally one would…\"",
          "yellow", size=11, align="left", auto_icon=False)
    return d


def koko_architecture():
    d = Diagram("dv-13-koko-architecture", 1260, 800, "Koko Networks (my last full-time SRE role): the setup I draw when asked for a past-company architecture")
    node(d, "usr", 40, 70, "users", "Customers + agents\n(pay with M-Pesa)", w=150)
    d.group("ing", 200, 40, 380, 130, "Entry (confirmed): Kubernetes Ingress → ALB", "aws-gen", aws=True, size=11)
    node(d, "r53", 216, 76, "route53", "DNS: one hostname per service\na.<domain>, b.<domain>", w=180)
    node(d, "alb", 400, 76, "alb", "One ALB per cluster:\nhost + path rules", w=170)
    d.group("std", 600, 40, 250, 130, "Filled in (dashed = confirm)", "white", dashed=True, size=11)
    node(d, "nat", 610, 76, "nat-gateway", "NAT gateway\n(egress to M-Pesa)", w=120)
    node(d, "ecr", 735, 76, "ecr", "ECR images", w=110)
    d.edge("usr", "r53"); d.edge("r53", "alb")
    d.group("aws", 20, 196, 830, 330, "AWS: everything provisioned with Terraform (I)", "aws-gen", aws=True, size=12)
    for k, (x, env) in enumerate([(36, "prod"), (310, "stage"), (584, "dev")]):
        d.group(f"c{k}", x, 232, 254, 276, f"EKS cluster: {env}", "white", aws=True, icon="eks", size=12)
        row(d, f"svc{k}", x + 12, 270, 230, "eks", "6-7 microservices\nHPA on each", h=46)
        row(d, f"db{k}", x + 12, 326, 230, "rds", "RDS per service\n+ read replica", h=46)
        row(d, f"pm{k}", x + 12, 382, 230, "prometheus", "Prometheus (local)", h=46)
        row(d, f"sec{k}", x + 12, 438, 230, "secrets-manager", "Secrets Manager → pods", h=46)
    d.edge("alb", "c0", "Ingress rules")
    d.text("pods", 36, 512, 800, 14, "~100 pods across the three clusters · migrated from Docker Swarm (I) · images 30-40% smaller", size=10)
    d.group("obs", 870, 40, 370, 300, "Observability (I designed)", "aws-mgmt", aws=True, size=12)
    row(d, "cen", 886, 78, 340, "prometheus", "Central Prometheus\n(/federate from each cluster)", h=46)
    row(d, "gra", 886, 134, 340, "grafana", "Grafana: one view, all envs", h=46)
    row(d, "bb", 886, 190, 340, "cw-synthetics", "Blackbox Exporter probes", h=46)
    row(d, "ext", 886, 246, 340, "client", "M-Pesa · Africa's Talking\n(payment + SMS providers)", h=46)
    d.edge("bb", "ext"); d.edge("cen", "gra")
    d.edge("c2", "cen", "federate\n(all 3)", dashed=True, points=[(860, 405), (860, 101)])
    d.group("acc", 870, 360, 370, 166, "Access + security", "aws-security", aws=True, size=12)
    row(d, "idc", 886, 396, 340, "identity-center", "IAM Identity Center\nrole-based access", h=46)
    row(d, "hard", 886, 452, 340, "iam-role", "IAM roles · port hardening\nSSL renewals", h=46)
    d.group("ci", 20, 546, 1220, 170, "CI/CD: Bitbucket → Jenkins → Argo CD (deploy 10 min → 2 min, I)", "aws-appint", aws=True, size=12)
    node(d, "bit", 50, 590, "git-repo", "Bitbucket\nmerge to main", w=130)
    node(d, "jen", 250, 590, "cli", "Jenkins: build image\nlint + unit tests", w=160)
    node(d, "son", 470, 590, "inspector", "SonarCloud\nquality gate", w=130)
    node(d, "push", 670, 590, "ecr", "Push image\n(tag = commit)", w=130)
    node(d, "ops", 870, 590, "git-repo", "GitOps repo\nJenkins bumps tag", w=140)
    node(d, "argo", 1080, 590, "k8s-api", "Argo CD\nsyncs clusters", w=130)
    for a, b in [("bit", "jen"), ("jen", "son"), ("son", "push"), ("push", "ops"), ("ops", "argo")]:
        d.edge(a, b)
    d.edge("argo", "c2", "sync", points=[(1102, 536), (711, 536)])
    d.text("cap", 20, 728, 1220, 66, "Say it in this order: users → edge → clusters → data → secrets/access → CI/CD → monitoring. Use \"I\" for what you built\n"
           "(Terraform clusters, Swarm → EKS, Argo CD, federated Prometheus, Blackbox) and \"we\" for team work. Before Thursday: replace every dashed\n"
           "box with what Koko really used (NAT, registry, DNS provider), or leave it out. Don't draw what you can't defend.", size=11)
    return d


def sns_sqs_lambda_guardduty():
    d = Diagram("dv-14-sns-sqs-lambda-guardduty", 1220, 700, "Two asked topics on one page: SNS fan-out to SQS + Lambda, and GuardDuty findings routed by EventBridge")
    d.group("fan", 20, 48, 1180, 300, "Fan-out: publish once, every queue gets its own copy", "aws-appint", aws=True, size=12)
    node(d, "app", 50, 150, "ec2", "Order service\npublishes once", w=130)
    node(d, "sns", 250, 150, "sns", "SNS topic\norder-placed\n(filter policies)", w=140)
    for i, (q, c, ic, lab) in enumerate([("q1", "l1", "lambda", "Lambda: billing\nbatch 10, partial failures"),
                                           ("q2", "l2", "eks", "Shipping workers\n(scale on queue depth)"),
                                           ("q3", "l3", "lambda", "Lambda: analytics")]):
        y = 84 + i * 84
        node(d, q, 500, y, "sqs", f"SQS queue {i + 1}\nvisibility > fn timeout", w=170)
        node(d, c, 760, y, ic, lab, w=190)
        d.edge("sns", q); d.edge(q, c, "poll")
    node(d, "dlq", 1040, 84, "sqs-queue", "DLQ\nmaxReceiveCount 3-5", w=150)
    d.edge("q1", "dlq", "after N receives", dashed=True, points=[(585, 70), (1115, 70)])
    d.group("gd", 20, 368, 1180, 230, "GuardDuty: detect → route → act (no agents to run; you enable it per account and Region)", "aws-security", aws=True, size=12)
    row(d, "src", 36, 404, 250, "cloudtrail", "CloudTrail mgmt events", h=40)
    row(d, "flw", 36, 450, 250, "vpc", "VPC Flow Logs", h=40)
    row(d, "dns", 36, 496, 250, "route53", "DNS query logs", h=40)
    row(d, "plans", 36, 542, 250, "eks", "+ plans: S3, EKS, Runtime,\nRDS, Lambda, Malware", h=46)
    node(d, "gdn", 370, 470, "guardduty", "GuardDuty\nfindings (severity)", w=150)
    for s in ["src", "flw", "dns", "plans"]:
        d.edge(s, "gdn")
    node(d, "eb", 600, 470, "eventbridge", "EventBridge rule\nseverity >= 7", w=150)
    d.edge("gdn", "eb")
    node(d, "t1", 830, 400, "sns", "SNS → on-call\n(Slack / email)", w=150)
    node(d, "t2", 830, 500, "lambda", "Lambda: isolate\n(swap SG, snapshot)", w=160)
    node(d, "t3", 1050, 450, "security-hub", "Security Hub\n(all findings)", w=140)
    d.edge("eb", "t1"); d.edge("eb", "t2"); d.edge("gdn", "t3", dashed=True, points=[(392, 585), (1072, 585)])
    d.text("cap", 20, 610, 1180, 80, "SQS: message ≤ 1 MiB · retention 4 days default, max 14 · visibility 30 s default (set ~6x the Lambda timeout) · long polling up to 20 s · FIFO 300 msg/s (3,000 batched).\n"
           "Lambda: 128 MB-10,240 MB · 1,000 concurrent per Region by default · return batchItemFailures so only failed messages retry.\n"
           "GuardDuty never blocks anything itself: it reports. Blocking/isolating is your EventBridge → Lambda/SSM response.", size=11)
    return d


def mixxi_architecture():
    d = Diagram("dv-15-mixxi-architecture", 1260, 860, "One2N / Mixxi (current project): GenAI video platform on EKS Auto Mode, Kafka between the API and the render pipeline")
    node(d, "usr", 30, 70, "mobile-app", "Mobile app ·\ncreator tools · show", w=150)
    d.group("edge", 200, 40, 820, 120, "Edge and identity", "aws-gen", aws=True, size=12)
    node(d, "r53", 230, 76, "route53", "Route 53 + ACM", w=120)
    node(d, "cf", 390, 76, "cloudfront", "CloudFront: web from S3,\nmedia via signed URLs", w=180)
    node(d, "alb", 610, 76, "alb", "Public ALB\n(host routing, LB Controller)", w=190)
    node(d, "cog", 840, 76, "cognito", "Cognito\napp + staff pools", w=150)
    d.edge("usr", "r53")
    node(d, "ai", 1080, 70, "client", "Hosted AI model APIs\n(called by render workers)", w=150)
    d.group("acct", 20, 180, 1220, 440, "Production account · ap-south-1 · 3 AZs, NAT gateway per AZ (dev, staging + qa: non-prod account, us-west-1)", "white", aws=True, icon="vpc", size=12)
    d.group("eks", 36, 216, 560, 300, "EKS Auto Mode cluster (prod) · pods on a secondary-CIDR pod subnet (I)", "aws-compute", aws=True, icon="eks", size=11)
    row(d, "api", 52, 254, 260, "eks", "Platform API (Python)\nHPA 3-15 + 6 workers", h=46)
    row(d, "out", 52, 310, 260, "eks", "Outbox dispatcher\n(DB write → Kafka)", h=46)
    row(d, "show", 52, 366, 260, "eks", "Live-show API\nWebSocket, HPA 3-10", h=46)
    row(d, "trk", 52, 422, 260, "eks", "Status tracker\n(webhook → Kafka)", h=46)
    row(d, "brg", 324, 254, 260, "eks", "Kafka bridge\n(request → Celery job)", h=46)
    row(d, "cel", 324, 310, 260, "eks", "Celery render workers\nHPA 4-20, prefetch 1", h=46)
    row(d, "red", 324, 366, 260, "redis", "Redis (StatefulSet)\nCelery broker", h=46)
    row(d, "eso", 324, 422, 260, "secrets-manager", "External Secrets ·\nPod Identity", h=46)
    d.text("eksn", 40, 478, 552, 30, "~15 workloads in the prod namespace · one shared Helm chart \n(Deployment, Service, HPA, ExternalSecret, Ingress)", size=9)
    d.edge("alb", "eks", points=[(632, 205), (560, 205)])
    node(d, "msk", 650, 300, "msk", "Amazon MSK (Kafka)\nIAM auth · Avro schemas\nin Glue Schema Registry", w=190)
    d.edge("eks", "msk", "requests /\nstatus", both=True)
    d.group("data", 880, 216, 344, 300, "Data", "aws-storage", aws=True, size=12)
    row(d, "rds", 896, 252, 312, "rds", "RDS MariaDB Multi-AZ\nPITR 7 days, deletion protection", h=46)
    row(d, "os", 896, 308, 312, "opensearch", "OpenSearch (3 AZs)", h=46)
    row(d, "s3", 896, 364, 312, "s3", "S3: uploads, renders,\nweb bundles (versioned)", h=46)
    row(d, "nep", 896, 420, 312, "neptune", "Neptune (graph)", h=46)
    row(d, "lam", 896, 466, 312, "lambda", "Lambda rotates DB password", h=40)
    d.group("sec", 36, 530, 1188, 76, "Access and availability", "aws-security", aws=True, size=11)
    d.text("sect", 52, 550, 540, 52, "Secrets Manager → External Secrets → K8s Secrets · Pod Identity (no keys)\nEKS API endpoint private, people come in through SSO roles\nData stores in private subnets, SGs allow only node + pod CIDRs", size=10, align="left")
    d.text("sect2", 640, 550, 570, 52, "S3 gateway + ECR interface endpoints: image pulls and S3 skip NAT\nRDS Multi-AZ · OpenSearch over 3 AZs · pods spread by zone, PDBs", size=10, align="left")
    d.group("ci", 20, 636, 1220, 150, "Delivery: GitHub Actions → ECR → GitOps repo (digest) → Argo CD · infrastructure: Terragrunt + OpenTofu", "aws-appint", aws=True, size=12)
    node(d, "gh", 50, 676, "git-repo", "Service repo\n(GitHub)", w=120)
    node(d, "gha", 220, 676, "cli", "GitHub Actions\nbuild · gitleaks · Trivy", w=170)
    node(d, "oidc", 420, 676, "iam-role", "OIDC → AWS role\n(no static keys)", w=150)
    node(d, "ecr", 600, 676, "ecr", "ECR\n(image by digest)", w=130)
    node(d, "ops", 770, 676, "git-repo", "GitOps repo\nvalues per env", w=130)
    node(d, "argo", 940, 676, "k8s-api", "Argo CD\nApplicationSet", w=130)
    node(d, "tg", 1110, 676, "cli", "Terragrunt +\nOpenTofu (S3 state)", w=130)
    for a, b in [("gh", "gha"), ("gha", "oidc"), ("oidc", "ecr"), ("ecr", "ops"), ("ops", "argo")]:
        d.edge(a, b)
    d.edge("argo", "eks", "sync", points=[(962, 622), (612, 622), (612, 500)])
    d.text("cap", 20, 796, 1220, 60, "Observability: Grafana Cloud through Alloy (OTLP metrics, logs, profiles), dashboards and alerts as code. Say \"I\" only for what you built:\n"
           "pod subnets + NodeClass fix, EKS cost −30%; check the rest. Never list a client's security gaps in an interview.", size=11)
    return d


ALL = [company_and_role, cicd_gitops, docker_multistage, k8s_pod_startup, aws_multi_region, terraform_workflow,
       bash_pipeline, automation_flow, observability_stack, devsecops_gates, request_path, incident_flow,
       koko_architecture, sns_sqs_lambda_guardduty, mixxi_architecture]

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
