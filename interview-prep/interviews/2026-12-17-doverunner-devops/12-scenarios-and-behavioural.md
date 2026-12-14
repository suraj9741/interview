# 12 · Scenario questions and behavioural answers

![Incident flow: detect → triage → mitigate → resolve → RCA, with what you say at each step](diagrams/dv-12-incident-flow.drawio.svg)

**Why this chapter matters most for you:** at NiCE, AWS Admin and Kentik you knew the facts, but your answers stayed **generic** until the interviewer pushed you. Scenario questions reward a method that the interviewer can **see**. Use the same 5 steps every time:

1. **Clarify the scope.** Ask: since when? All users or some? One region or all? Was there any recent change?
2. **Check the impact and mitigate first.** For example, roll back, scale up, or fail over.
3. **Diagnose with evidence.** Look at metrics, then logs, then traces, then config.
4. **Fix** the cause.
5. **Prevent it next time** with an alert, a test, automation, and an RCA.

Say the steps out loud as you go. Silence while you think sounds like "doesn't know". Talking through the steps sounds methodical.

---

## Part A: Technical scenarios (12)

### S1. "After a deployment, the sealing API error rate jumped to 20%."

1. **Scope.** Did it start exactly at the deploy? Is it all endpoints and regions, or just one? Look for the deploy marker on the Grafana error panel.
2. **Mitigate first.** Roll back. With GitOps, `git revert` the tag change and Argo CD syncs it, or run `kubectl rollout undo`. Stopping customer impact comes before finding the root cause.
3. **Diagnose** after recovery, using the bad version in staging or its logs. Run `kubectl logs --previous` and read the errors. Find which dependency fails: a missing new environment variable, a database migration that was not applied, or a new secret that was not synced. Compare the config between the two versions.
4. **Fix** it forward, with a test that reproduces the problem.
5. **Prevent** it. Use canary deploys that roll back automatically when the error rate rises (Argo Rollouts analysis). Use readiness probes that really check dependencies. Validate config in CI.

### S2. "Pods are in CrashLoopBackOff in production."

Run `kubectl describe pod` to see the exit code, the last state and the events. Then run `kubectl logs --previous`. Then sort the cause into one of these groups:

- Exit code 137 means an OOM kill. Look at the limits or a memory leak.
- Exit code 1 with "connection refused" means a dependency or config problem.
- "exec format error" means the wrong CPU architecture, for example an amd64 image on a Graviton node.
- A liveness probe killing an app that starts slowly means you should add a startupProbe.

Fix it, then add an alert on restarts: `increase(kube_pod_container_status_restarts_total[15m]) > 3`. The full list of statuses is in [04 §11](04-kubernetes.md#11-troubleshooting-by-status-the-most-likely-live-question).

### S3. "The site is slow for users in India but fine in Korea."

The problem is specific to one region, so check these:

- Compare the latency panels for each region (p50 and p99).
- Check Route 53 routing. Is India traffic going to Seoul because the India health check failed and failover started?
- Check the CDN and the edge.
- Check whether the India stack is saturated: HPA at its maximum, high database CPU, or cross-region calls added by a recent change.
- Check third-party dependencies in that region.

Useful tools are synthetic probes from both regions, and `curl -w` timing breakdowns from a host in India.

### S4. "A node ran out of disk and pods are being evicted."

- **Mitigate.** Cordon the node so pods move elsewhere. Clean up images with `crictl rmi --prune`. Find the cause by running `du` on `/var/lib/containerd` and `/var/log`. Common causes are container logs without rotation and `emptyDir` volumes that keep growing.
- **Prevent.** Set the kubelet's image garbage-collection thresholds and log rotation. Set ephemeral-storage requests and limits. Add a disk alert at 80% using `predict_linear`. Use bigger root volumes (gp3).

### S5. "Jenkins or GitLab builds are queuing for 30 minutes."

There are not enough agents. Check how busy the executors are. Move to ephemeral agents that autoscale: Kubernetes plugin pods in Jenkins, or GitLab runner autoscaling. Find the long jobs and run their steps in parallel. Cache dependencies. Cancel pipelines that are no longer needed (`interruptible`). Measure the lead time before and after the change.

### S6. "Terraform apply failed halfway."

The state file shows what was already created. Read the error: is it permissions, a quota, or a dependency? Fix it and run plan again, and Terraform continues from where it stopped.

- If the lock is stuck, first confirm that nothing else is running, then use `force-unlock`.
- If a resource exists in AWS but not in the state (an "already exists" error), use `import`.
- Never edit the state file by hand without a backup. S3 versioning gives you that backup.

### S7. "RDS CPU is at 100% and the app times out."

- **Mitigate.** Find the top queries with Performance Insights, or with `pg_stat_activity` (PostgreSQL) or `SHOW PROCESSLIST` (MySQL). Kill a runaway query. Scale up the instance class; with Multi-AZ, the failover makes this only a short blip. Move read traffic to the read replica.
- **Diagnose.** Common causes are an index missing after a release, N+1 queries, and a storm of new connections after a deploy. Connection pooling or RDS Proxy fixes the last one.
- **Prevent.** Add slow-query alerts, review queries in CI, and run load tests.

### S8. "Your Prometheus alert for an API didn't fire during an outage."

Check the whole alert path from start to end:

1. Was the metric scraped? Check `up`.
2. Did the expression work? Graph it for that time window.
3. Was the `for:` duration too long?
4. Did an Alertmanager route, silence or inhibition swallow it?
5. Was the receiver broken, for example the Slack webhook?

Then add a **dead man's switch**: a `Watchdog` alert that is always firing. If it stops arriving, you know the alerting pipeline itself is broken. Also add a blackbox probe from outside the cluster.

### S9. "A secret was committed to the repo."

Follow [10 Q3](10-devsecops-and-security.md#8-likely-questions-with-model-answers). Revoke or rotate it immediately, check CloudTrail for any use, remove it, add secret scanning and push protection, and move the workload to IAM roles.

### S10. "Customers in one region can't reach the API. DNS resolves, but connections time out."

A timeout means something is dropping the packets. Check these:

- The load balancer's security group. Does it allow 443 from 0.0.0.0/0?
- A change to a NACL.
- The route table of the load balancer's subnets. Did it lose the route to the internet gateway?
- A WAF rule that blocks the traffic.
- A recent Terraform change. Check CloudTrail and the last apply.

Use Reachability Analyzer starting from the load balancer's network interface. To mitigate, fail over to the healthy region with Route 53, if the health checks have not already done it.

### S11. "Cost went up 40% this month."

Open Cost Explorer and group by service, tag and usage type. The usual causes are:

- NAT gateway data processing, for example a new service pulling images or large data through NAT. Add VPC endpoints.
- Traffic between AZs.
- Forgotten dev resources.
- Unattached EBS volumes and old snapshots. Your `stale_snapshots.py` finds these.
- Log ingestion into CloudWatch Logs.
- On-demand capacity that should be on Savings Plans or Spot.

Set up AWS Budgets and Cost Anomaly Detection alerts. Your 30% EKS cost story proves you have done this before.

### S12. "Design CI/CD for a new service that must deploy to Seoul and Mumbai."

See [02 Q12](02-cicd-pipelines.md#10-likely-questions-with-model-answers). Build the image once, scan it and sign it. Push it to ECR with cross-region replication. Keep a GitOps repo with an overlay for each region, and deploy with an ApplicationSet. Roll out to one region first, and only roll out to the second when the metrics look good. Roll back by reverting the commit.

---

## Part B: Behavioural questions (STAR, with your real stories)

**STAR** stands for:

- **Situation:** two sentences of background.
- **Task:** what you were responsible for.
- **Action:** what *you* did. Say "I".
- **Result:** a number if possible.

Say "we" for the team's diagnosis and "I" for what you built. This is the same rule as in your Mixxi story.

### B1. "Tell me about a production incident you handled."

Use your **SSL certificate expiry** incident, or a payment-provider incident. Both stories are in the [AWS Admin L2 pack](../2026-11-13-aws-admin/aws-admin-l2-prep.md). Shape it like this:

- **Situation:** "A certificate expired on [service] and clients started failing TLS."
- **Task:** "I was on call / I owned SSL renewals."
- **Action:** "I confirmed with `openssl s_client` that the served certificate had expired, then renewed and deployed it, and checked it from outside. Then I automated it: expiry alerts at 30, 14 and 7 days using Blackbox `probe_ssl_earliest_cert_expiry`, and I moved certificates to auto-renewing ACM or cert-manager where possible."
- **Result:** "The service was restored in [N] minutes, and there was no expiry incident after the alerts went in."

Use only the details you remember. The notes in that pack were written from what you told us earlier.

### B2. "Tell me about an improvement you proposed and drove."

The JD literally asks for someone who "consistently proposes improvements". Use **Jenkins to Argo CD, 10 minutes to 2 minutes** ([02 §3.3](02-cicd-pipelines.md#33-your-koko-story-told-properly-memorise-the-structure)). Add *how you convinced people*: "I showed the deploy timeline and the risk of Jenkins holding cluster credentials, ran it on dev first, and moved services one by one."

### B3. "Tell me about saving cost."

- At One2N you cut EKS cost by 30% with gp3 volumes, Graviton instances, and keeping telemetry in the same AZ. You also built QuickSight and CUR dashboards for product managers ([05 §7](05-aws-cloud.md#7-cost-you-have-strong-numbers-here-use-them)).
- At Koko, right-sizing during the Swarm to EKS move cut cost by 20 to 30%.

### B4. "Tell me about a difficult technical problem."

Use the **EKS Auto Mode NodeClass conflict** on Mixxi:

- **Symptom:** resources kept flipping back, and Argo CD stayed OutOfSync forever.
- **Investigation:** we found two controllers owning one object. Our NodeClass was named `default`, which is the same name as Auto Mode's built-in NodeClass.
- **Fix:** I renamed ours to NodeClasses named for each environment, and pointed the NodePools at them.
- **Lesson:** each resource should have one owner, and you should read the platform's reserved names.

### B5. "Tell me about a time you disagreed with a teammate or lead."

Pick a real example. Shape it like this: the disagreement was technical, you brought data, you listened, and you agreed on a test or a trial. Then give the outcome. Never tell it as "I was right and they were wrong". End with what you learned.

### B6. "How do you handle working independently?"

The JD says "work independently, communicate findings clearly". **What to say:** "I break the problem down, write down what I've checked and found as I go, and share a short written update: what I found, what I think the cause is, what I propose, and what I need. I ask for help after I've done the first hour of homework, not before and not after a day of being stuck."

### B7. "How do you explain a technical issue to a non-technical person?"

Start with the impact ("payments failed for 12 minutes for 5% of users"). Give the cause in one plain sentence ("a security certificate expired"). Say what you did, and what will prevent it next time. Use no jargon.

### B8. "Why should we hire you over someone with 8+ years?"

**What to say:** "I've owned production Kubernetes end to end: migration, upgrades, observability, cost and incidents, in two very different companies. I bring hands-on depth on exactly your stack (AWS, EKS, Jenkins/GitLab, Prometheus), I ramp up fast, and I'm available immediately."

### B9. "What are you learning now?"

**What to say:** "I'm preparing for the AWS Solutions Architect Associate, and I've worked through networking, security, DR and migration in depth. I've also been practising Go basics, because so much of the cloud-native tooling is written in it." Only mention Go if you actually open `labs/go` before Thursday.

### B10. "Where do you see yourself in 3 years?"

**What to say:** "Owning the platform side of a product: the reliability, delivery and security of the infrastructure, mentoring others, and being the person teams trust for production decisions."

---

## Part C: Phrases that help (and ones that hurt)

| Say this | Instead of |
|---|---|
| "Let me think about the order I'd check this in." | Silence |
| "First I'd confirm the impact and mitigate, then find the root cause." | Jumping straight into a random command |
| "I haven't used X in production. I've used Y, which does the same job, and here's how it maps." | "No, I don't know X", or pretending |
| "In my last project, …" plus a number | "Generally, one would…" |
| "I'm not certain. My understanding is …, and I'd verify it by …" | Guessing with confidence |
| "Could you tell me more about how you run X here?" (when you are missing context) | Assuming |

**Avoid these:** do not put yourself down ("I'm not very good at…"), do not say "basically", and do not apologise for gaps. Do not talk for more than 2 minutes without checking in: ask "Should I go deeper on any part?"
