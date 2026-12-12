# 12 · Scenario questions and behavioural answers

![Incident flow: detect → triage → mitigate → resolve → RCA, with what you say at each step](diagrams/dv-12-incident-flow.drawio.svg)

**Why this file matters most for you:** in NiCE, AWS Admin and Kentik you knew the facts but answered **generically** until pushed. Scenario questions reward a **visible method**. Use the same 5-step shape every time:

> **1. Clarify / scope** ("since when, all users or some, one region or all, any recent change?") → **2. Check impact + mitigate first** (rollback, scale, failover) → **3. Diagnose with evidence** (metrics → logs → traces → config) → **4. Fix** → **5. Prevent** (alert, test, automation, RCA).

Say the steps out loud as you go. Silence while thinking reads as "doesn't know"; narrating reads as "methodical".

---

## Part A: Technical scenarios (12)

### S1. "After a deployment, the sealing API error rate jumped to 20%."
1. **Scope:** started exactly at the deploy? All endpoints/regions or one? Check the deploy annotation on the Grafana error panel.
2. **Mitigate first:** roll back (GitOps: `git revert` the tag bump; Argo CD syncs; or `kubectl rollout undo`). Customer impact beats root-cause curiosity.
3. **Diagnose** (after recovery, on the bad version in staging or with logs): `kubectl logs --previous`, error messages, which dependency fails (new env var missing? DB migration not applied? new secret not synced?), compare config diff between versions.
4. **Fix** forward with a test that reproduces it.
5. **Prevent:** canary deploys with automatic rollback on error rate (Argo Rollouts analysis), readiness probes that actually exercise dependencies, config validated in CI.

### S2. "Pods are in CrashLoopBackOff in production."
`kubectl describe pod` (exit code, last state, events) → `kubectl logs --previous` → classify: exit 137 = OOM (limits/leak), exit 1 with "connection refused" = dependency/config, "exec format error" = wrong architecture (amd64 image on Graviton!), liveness probe killing a slow start = add startupProbe. Fix, then alert on restarts (`increase(kube_pod_container_status_restarts_total[15m]) > 3`). Full table: [04 §11](04-kubernetes.md#11-troubleshooting-by-status-the-most-likely-live-question).

### S3. "The site is slow for users in India but fine in Korea."
Region-specific: compare per-region latency panels (p50/p99), Route 53 routing (is India traffic going to Seoul because the India health check failed and failover kicked in?), CDN/edge, the India stack's saturation (HPA at max? DB CPU? cross-region calls added by a recent change?), third-party dependency in that region. Tools: synthetic probes from both regions, `curl -w` timing breakdown from an India host.

### S4. "A node ran out of disk and pods are being evicted."
Mitigate: cordon the node, let pods reschedule; clean images (`crictl rmi --prune`), find the culprit (`du` on `/var/lib/containerd`, `/var/log`), container logs without rotation, emptyDir growth. Prevent: kubelet image GC thresholds, log rotation, ephemeral-storage requests/limits, disk alert at 80% with `predict_linear`, bigger root volumes (gp3).

### S5. "Jenkins/GitLab builds are queuing for 30 minutes."
Not enough agents: check executor usage; move to autoscaling ephemeral agents (Kubernetes plugin pods / GitLab runner autoscaling); find long jobs and parallelise; cache dependencies; cancel redundant pipelines (`interruptible`). Measure lead time before/after.

### S6. "Terraform apply failed halfway."
State reflects what was created. Read the error (permissions? quota? dependency?), fix, re-run plan → it continues from where it was. If the lock is stuck, confirm nothing is running, `force-unlock`. If a resource exists in AWS but not in state ("already exists"), `import` it. Never edit the state file by hand without a backup (S3 versioning).

### S7. "RDS CPU is at 100% and the app times out."
Mitigate: identify top queries (Performance Insights, `pg_stat_activity`/`SHOW PROCESSLIST`), kill a runaway query, scale up instance class (Multi-AZ failover makes this a short blip), shift reads to the read replica. Diagnose: missing index after a release, N+1 queries, connection storm after a deploy (use pooling/RDS Proxy). Prevent: slow query alerts, query review in CI, load test.

### S8. "Your Prometheus alert for an API didn't fire during an outage."
Check the alert path end to end: was the metric scraped (`up`)? Did the expression evaluate (graph it for that window)? `for:` too long? Alertmanager route/silence/inhibition swallowed it? Receiver (Slack webhook) broken? Add a **dead man's switch** (an always-firing `Watchdog` alert; if it stops arriving, the alerting pipeline is broken) and a blackbox probe from outside the cluster.

### S9. "A secret was committed to the repo."
[10 Q3](10-devsecops-and-security.md#8-likely-questions-with-model-answers): revoke/rotate immediately, CloudTrail for usage, remove, add secret scanning + push protection, move to roles.

### S10. "Customers in one region can't reach the API: DNS resolves but connections time out."
Timeouts = something drops packets: LB security group (443 from 0.0.0.0/0?), NACL change, the LB's subnets' route table lost the IGW route, WAF block rule, a recent Terraform change (check CloudTrail and the last apply). Reachability Analyzer from the LB ENI. Mitigate with Route 53 failover to the healthy region if health checks didn't already.

### S11. "Cost went up 40% this month."
Cost Explorer by service/tag/usage type → typical culprits: NAT data processing (a new service pulling images/large data through NAT: add VPC endpoints), cross-AZ traffic, forgotten dev resources, unattached EBS/snapshots (your `stale_snapshots.py`), logs ingestion (CloudWatch Logs), on-demand capacity that should be Savings Plans/Spot. Set AWS Budgets + Cost Anomaly Detection alerts. Your 30% EKS story is the proof you've done this.

### S12. "Design CI/CD for a new service that must deploy to Seoul and Mumbai."
[02 Q12](02-cicd-pipelines.md#10-likely-questions-with-model-answers): build once, scan, sign, push to ECR + cross-region replication, GitOps repo with per-region overlays, ApplicationSet, roll out to one region first, gate the second on metrics, rollback by revert.

---

## Part B: Behavioural questions (STAR, with your real stories)

**STAR** = **S**ituation (2 sentences) → **T**ask (your responsibility) → **A**ction (what *you* did, "I") → **R**esult (number). Use "we" for team diagnosis, "I" for what you built (your rule from the Mixxi story).

### B1. "Tell me about a production incident you handled."
Use your **SSL certificate expiry** incident or a payment-provider incident (the stories in [AWS Admin L2 pack](../2026-11-13-aws-admin/aws-admin-l2-prep.md)). Shape:
- S: "A certificate expired on [service] and clients started failing TLS."
- T: "I was on call / owned SSL renewals."
- A: "Confirmed with `openssl s_client` that the served cert had expired, renewed and deployed it, verified from outside, then automated: expiry alerts at 30/14/7 days via Blackbox `probe_ssl_earliest_cert_expiry`, and moved certs to auto-renewing ACM/cert-manager where possible."
- R: "Service restored in [N] minutes; no expiry incident after the alerts went in."
Only use details you remember; the notes in that pack were written from what you told us earlier.

### B2. "Tell me about an improvement you proposed and drove." (The JD literally asks for someone who "consistently proposes improvements".)
**Jenkins → Argo CD, 10 → 2 min** ([02 §3.3](02-cicd-pipelines.md#33-your-koko-story-told-properly-memorise-the-structure)). Add *how you convinced people*: "I showed the deploy timeline and the risk of Jenkins holding cluster credentials, ran it on dev first, and moved services one by one."

### B3. "Tell me about saving cost."
EKS −30% at One2N (gp3, Graviton, AZ co-location of telemetry) + QuickSight/CUR dashboards for product managers ([05 §7](05-aws-cloud.md#7-cost-you-have-strong-numbers-here-use-them)). Swarm → EKS right-sizing −20-30% at Koko.

### B4. "Tell me about a difficult technical problem."
**EKS Auto Mode NodeClass conflict** (Mixxi): symptom (resources flipping, Argo CD OutOfSync forever), investigation (we found two controllers owning one object: our NodeClass named `default` = Auto Mode's built-in), fix (I renamed to env-specific NodeClasses and repointed NodePools), lesson (one owner per resource; read the platform's reserved names).

### B5. "Tell me about a time you disagreed with a teammate / lead."
Pick a real one. Shape: the disagreement was technical, you brought data, you listened, you agreed on a test/trial, outcome. Never "I was right and they were wrong"; end with what you learned.

### B6. "How do you handle working independently?" (JD: "work independently, communicate findings clearly")
"I break the problem down, write down what I've checked and found as I go, and share a short written update: what I found, what I think the cause is, what I propose, what I need. I ask for help after I've done the first hour of homework, not before and not after a day of being stuck."

### B7. "How do you explain a technical issue to a non-technical person?"
Impact first ("payments failed for 12 minutes for 5% of users"), cause in one plain sentence ("a security certificate expired"), what we did, what prevents it next time. No jargon.

### B8. "Why should we hire you over someone with 8+ years?"
"I've owned production Kubernetes end to end: migration, upgrades, observability, cost, incidents, in two very different companies. I bring hands-on depth on exactly your stack (AWS, EKS, Jenkins/GitLab, Prometheus), I ramp up fast, and I'm available immediately."

### B9. "What are you learning now?"
"I'm preparing for the AWS Solutions Architect Associate: I've worked through networking, security, DR and migration in depth. And I've been practising Go basics, because so much of the cloud-native tooling is written in it." (Only say Go if you actually open `labs/go` before Thursday.)

### B10. "Where do you see yourself in 3 years?"
"Owning the platform side of a product: reliability, delivery and security of the infrastructure, mentoring others, and being the person teams trust for production decisions."

---

## Part C: Phrases that help (and ones that hurt)

| Say | Instead of |
|---|---|
| "Let me think about the order I'd check this in." | Silence |
| "First I'd confirm the impact and mitigate, then find the root cause." | Jumping straight into a random command |
| "I haven't used X in production; I've used Y, which does the same job: here's how it maps." | "No, I don't know X." / pretending |
| "In my last project, …" + a number | "Generally, one would…" |
| "I'm not certain; my understanding is … and I'd verify by …" | Guessing confidently |
| "Could you tell me more about how you run X here?" (when stuck on context) | Assuming |

**Don't** self-deprecate ("I'm not very good at…"), don't say "basically", don't apologise for gaps, don't talk for more than 2 minutes without checking ("Should I go deeper on any part?").
