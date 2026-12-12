# 09 · Monitoring and observability: Prometheus, Grafana, ELK

![Metrics path (exporters → Prometheus → federation → Grafana/Alertmanager) and logs path (Fluent Bit → Elasticsearch/OpenSearch → Kibana)](diagrams/dv-09-observability-stack.drawio.svg)

**Your evidence (strong; lead with it):**
- Koko: **federated Prometheus** across multiple EKS clusters for centralised metrics; Grafana dashboards; **Blackbox Exporter probes with alerting on M-Pesa and Africa's Talking payment APIs**; reduced **MTTD**.
- One2N: implemented Prometheus + Grafana stack for visibility, alerting, incident detection.
- Perfios: Nagios + Prometheus + Grafana for EC2 health and service availability.
- BridgeLabz (trainee): ELK for log visibility.

**Your past misses:** Prometheus metric types, p99, forgetting to mention federation. Fix: §2, §4, §6.

---

## 1. Monitoring vs observability, and the three pillars

- **Monitoring** = watching known failure modes with predefined metrics and alerts ("is CPU > 90%?").
- **Observability** = being able to answer **new** questions about the system from its outputs ("why are sealing jobs from one customer slow?").
- **Pillars:** **metrics** (numbers over time: cheap, aggregatable, alerting), **logs** (events with detail: debugging), **traces** (one request across services: latency breakdown). OpenTelemetry is the vendor-neutral standard for producing all three.

**Golden signals (Google SRE):** **latency, traffic, errors, saturation.**
**RED** (for services): **R**ate, **E**rrors, **D**uration.
**USE** (for resources): **U**tilisation, **S**aturation, **E**rrors.

---

## 2. Prometheus architecture

| Part | Role |
|---|---|
| **Prometheus server** | **Pulls (scrapes)** `/metrics` over HTTP from targets every scrape interval (e.g. 15-30 s), stores samples in its local **TSDB**, evaluates rules. |
| **Exporters** | Expose metrics for things that don't speak Prometheus: **node_exporter** (host CPU/mem/disk), **kube-state-metrics** (Kubernetes object state: desired vs available replicas, pod phase), **cAdvisor** (container usage; built into kubelet), **blackbox_exporter** (probes from outside: HTTP, TCP, ICMP, DNS, TLS expiry), mysqld/postgres exporters. |
| **Service discovery** | Finds targets automatically: `kubernetes_sd_configs` (pods, endpoints, nodes), EC2 SD, file SD. With **Prometheus Operator**: `ServiceMonitor` / `PodMonitor` CRDs. |
| **Rules** | **Recording rules** (precompute expensive queries into new series) and **alerting rules**. |
| **Alertmanager** | Receives alerts from Prometheus; **groups, deduplicates, routes** (team, severity), **silences**, **inhibits** (suppress child alerts when a parent fires), sends to Slack/PagerDuty/email. |
| **Pushgateway** | For short-lived batch jobs that end before a scrape. Not for services. |
| **Grafana** | Dashboards on Prometheus (and Loki, Elasticsearch, CloudWatch…). Variables, alerting too. |

**Pull vs push:** pull means Prometheus knows when a target is down (`up == 0`), controls load, and targets don't need to know where Prometheus is. Push is better for short jobs and for crossing firewalls.

### Scaling Prometheus: federation (your story) and the alternatives

> "At Koko we had three EKS clusters. Each cluster ran its **own Prometheus** scraping its local targets, and a **central Prometheus federated** from them: it scraped each cluster's `/federate` endpoint with a `match[]` selector, pulling only the aggregated, important series (recording-rule outputs and key service metrics), not every raw series. Grafana pointed at the central one, so we had one place to see all environments, and alerts were evaluated close to the data. That cut the time to notice problems (MTTD) because people stopped checking three places."

Say only the configuration details you actually remember (for example whether you federated recording rules or selected raw series). The mechanism below is the standard one, so you can explain it either way.

```yaml
# central prometheus.yml (federation job)
scrape_configs:
  - job_name: federate-prod
    honor_labels: true                # keep the original job/instance labels from the source
    metrics_path: /federate
    params:
      'match[]':
        - '{__name__=~"job:.*"}'      # only recording-rule outputs (pre-aggregated)
        - 'up'
    static_configs:
      - targets: ['prometheus.prod.internal:9090']
        labels: { cluster: prod }
```

| Option | When |
|---|---|
| **Federation** (hierarchical) | A few clusters; pull a subset centrally. Simple. Limits: central server becomes a bottleneck if you federate everything. |
| **remote_write** to a long-term store | **Thanos**, **Cortex/Mimir**, VictoriaMetrics, **Amazon Managed Service for Prometheus** (AMP): global view, long retention (S3), HA dedup. |
| Thanos sidecar | Uploads each Prometheus's blocks to S3, Thanos Query gives a global view. |

"If I designed it today for Seoul + India + Jakarta clusters, I'd keep a Prometheus per cluster for local alerting and remote-write to a central store (AMP or Thanos/Mimir) for the global view and long retention."

---

## 3. Data model and metric types (you missed these)

A time series = **metric name + labels**, e.g. `http_requests_total{service="sealing-api", method="POST", status="502"}`. Each unique label combination is a separate series: **high-cardinality labels** (user ID, request ID, full URL) explode memory. Keep labels bounded.

| Type | Behaviour | Example | Query with |
|---|---|---|---|
| **Counter** | Only goes **up** (resets to 0 on restart) | `http_requests_total`, `sealing_jobs_failed_total` | `rate()` / `increase()`, **never the raw value** |
| **Gauge** | Goes up and down | `memory_usage_bytes`, `queue_depth`, `temperature` | raw value, `avg_over_time()`, `max()` |
| **Histogram** | Counts observations into **buckets** (`_bucket{le="0.5"}`), plus `_sum` and `_count` | `http_request_duration_seconds` | `histogram_quantile()` for p95/p99; aggregatable across pods |
| **Summary** | Client computes quantiles itself | `rpc_duration_seconds{quantile="0.99"}` | Read directly; **can't be aggregated** across instances (averaging p99s is meaningless) |

"Prefer histograms over summaries for latency because you can aggregate them across pods and compute any percentile afterwards."

---

## 4. PromQL you should write without thinking

```promql
# 1. Request rate per service (req/s over the last 5 minutes)
sum by (service) (rate(http_requests_total[5m]))

# 2. Error ratio (5xx / all) per service
sum by (service) (rate(http_requests_total{status=~"5.."}[5m]))
  /
sum by (service) (rate(http_requests_total[5m]))

# 3. p99 latency per service from a histogram
histogram_quantile(0.99,
  sum by (service, le) (rate(http_request_duration_seconds_bucket[5m])))

# 4. Pods restarting
increase(kube_pod_container_status_restarts_total[1h]) > 3

# 5. Deployment not at desired replicas
kube_deployment_spec_replicas != kube_deployment_status_replicas_available

# 6. Container memory close to its limit
max by (namespace, pod, container) (container_memory_working_set_bytes{container!=""})
  / on (namespace, pod, container)
max by (namespace, pod, container) (kube_pod_container_resource_limits{resource="memory"}) > 0.9

# 7. Disk will fill in 4 hours (linear prediction)
predict_linear(node_filesystem_avail_bytes{mountpoint="/"}[6h], 4 * 3600) < 0

# 8. Target down
up == 0

# 9. TLS certificate expiring in < 14 days (blackbox exporter)
(probe_ssl_earliest_cert_expiry - time()) / 86400 < 14

# 10. External API probe failing (your M-Pesa / Africa's Talking story)
probe_success{job="blackbox-payment-apis"} == 0
```

| Piece | Meaning |
|---|---|
| `rate(x[5m])` | Per-second average increase of a counter over 5 minutes; handles counter resets. Use a window ≥ 4× the scrape interval. |
| `irate()` | Uses only the last two samples: spiky; for fast-moving graphs, not alerts. |
| `increase(x[1h])` | Total increase over 1 h (= `rate × 3600`). |
| `sum by (service)` | Aggregate, keeping only the `service` label. `without (pod)` = keep everything except `pod`. |
| `{status=~"5.."}` | Regex label match (`=~`); `!=` and `!~` negate. |
| `histogram_quantile(0.99, sum by (le, …) (rate(…_bucket[5m])))` | **Must keep `le`** in the `by` clause; the function needs the bucket boundaries. Forgetting `le` is the classic mistake. |
| `on (…)` | Match series on these labels when dividing two vectors. |
| `predict_linear(v[6h], 14400)` | Linear regression over 6 h, projected 4 h ahead. |

---

## 5. Alerting rules and good alerting practice

```yaml
groups:
  - name: sealing-api
    rules:
      - alert: SealingApiHighErrorRate
        expr: |
          sum(rate(http_requests_total{service="sealing-api", status=~"5.."}[5m]))
            / sum(rate(http_requests_total{service="sealing-api"}[5m])) > 0.05
        for: 10m
        labels:
          severity: page
          team: platform
        annotations:
          summary: "sealing-api 5xx above 5% for 10 minutes"
          description: "Current error ratio {{ $value | humanizePercentage }}"
          runbook_url: https://wiki.example.com/runbooks/sealing-api-5xx
```

| Field | Why |
|---|---|
| `expr` | Alert on **symptoms users feel** (error rate, latency, availability), not on every cause (CPU 80%). |
| `for: 10m` | Must be true for 10 minutes before firing: kills flapping on brief spikes. The alert is **pending** during that time. |
| `labels.severity` | Alertmanager routes `page` to PagerDuty/on-call, `ticket`/`warning` to Slack. |
| `annotations.runbook_url` | Every page links to what to do. |

**Alertmanager config essentials:** `route` tree (match on `team`/`severity`), `group_by: [alertname, cluster]` (one notification for 50 pods, not 50), `group_wait`, `repeat_interval`, `inhibit_rules` (if `ClusterDown` fires, suppress all pod alerts in that cluster), **silences** during maintenance.

**Alert fatigue:** "If an alert doesn't need a human to act, it shouldn't page. Every page gets reviewed: was it actionable? If not, tune or delete it."

---

## 6. SLI, SLO, error budget (connect to their 99.95% claim)

| Term | Meaning | Example for the license/sealing API |
|---|---|---|
| **SLI** | A measurement of service health from the user's view | % of requests that return non-5xx within 1 s |
| **SLO** | Target for the SLI over a window | 99.95% over 30 days |
| **Error budget** | 100% − SLO | 0.05% of requests ≈ **21.6 min** of full outage per 30 days |
| **SLA** | Contract with customers, with penalties; looser than the SLO | 99.9% with service credits |

**Burn-rate alerting:** alert when the budget is being spent too fast, e.g. fast burn (14.4× over 1 h = 2% of a 30-day budget gone in an hour → page), slow burn (lower rate over 6 h → ticket). Better than static thresholds because it's tied to what users experience.

Your resume says you improved **MTTD** (mean time to detect). Also know **MTTR** (mean time to restore/recover), **MTBF** (between failures). Blackbox probes reduce MTTD for **third-party** failures: "When a payment provider degraded, the probe alert told us it was the provider, not our services, so we didn't waste time debugging our own stack." (If you remember a specific incident, use its real details; don't add ones you don't remember.)

---

## 7. Blackbox Exporter (your best story: tell it with detail)

```yaml
# blackbox.yml: the probe module
modules:
  http_2xx_json:
    prober: http
    timeout: 5s
    http:
      method: GET
      valid_status_codes: [200]
      fail_if_body_not_matches_regexp: ['"status":\s*"ok"']
      preferred_ip_protocol: ip4
```

```yaml
# prometheus.yml: probe each URL through the exporter
- job_name: blackbox-payment-apis
  metrics_path: /probe
  params: { module: [http_2xx_json] }
  static_configs:
    - targets:
        - https://api.payment-provider-1.example/health
        - https://api.sms-provider.example/health
  relabel_configs:
    - source_labels: [__address__]
      target_label: __param_target        # the URL becomes ?target=… on the probe request
    - source_labels: [__param_target]
      target_label: instance              # keep the URL as the instance label in the graphs
    - target_label: __address__
      replacement: blackbox-exporter:9115 # actually scrape the exporter, not the URL
```

**The relabel trick, explained:** Prometheus normally scrapes `__address__`. Here we move the URL into the `target` query parameter, keep it as `instance` for readability, and point `__address__` at the blackbox exporter. The exporter makes the HTTP call and returns metrics like `probe_success`, `probe_duration_seconds`, `probe_http_status_code`, `probe_ssl_earliest_cert_expiry`.

**Story (STAR):** "**Situation:** our payment flow depended on M-Pesa and Africa's Talking; when they degraded, customers saw failures and we spent time checking our own services first. **Task:** detect third-party failures before customers did. **Action:** I set up Blackbox Exporter probes against their endpoints with alert rules on `probe_success` and probe latency, routed to our alert channel, and added Grafana panels. **Result:** we knew within minutes when a provider was the cause, which cut detection time and stopped wasted debugging."

---

## 8. Logs: ELK / EFK / Loki (gap: you know it as a trainee)

| Stack | Pieces | Note |
|---|---|---|
| **ELK** | **E**lasticsearch (store + full-text index), **L**ogstash (parse/transform pipeline), **K**ibana (UI) | Classic; Logstash is heavy (JVM) |
| **EFK** | Elasticsearch, **Fluentd/Fluent Bit**, Kibana | Common on Kubernetes: Fluent Bit **DaemonSet** tails `/var/log/containers/*.log` on every node |
| **OpenSearch** | AWS-backed fork of Elasticsearch/Kibana (OpenSearch Dashboards) | Amazon OpenSearch Service |
| **Loki** | Grafana's log store: indexes only **labels**, not full text | Cheap, pairs with Grafana; LogQL |
| **CloudWatch Logs** | AWS native | Fluent Bit can ship to it |

Pipeline: **app logs to stdout** (structured JSON: timestamp, level, service, trace_id) → container runtime writes files on the node → **Fluent Bit** (tail, parse, add Kubernetes metadata like pod/namespace) → buffer → Elasticsearch/OpenSearch (index per day, **ILM** policies roll hot → warm → delete) → Kibana searches and dashboards.

Concepts to say correctly: **index** (like a table), **shards** (split index for scale) and **replicas** (copies for HA), **mapping** (field types), **ILM** (index lifecycle), cluster health green/yellow (replicas unassigned)/red (primary shard missing).

"In production I've used Prometheus and Grafana for metrics and the ELK stack during my traineeship for logs. On Kubernetes I'd run Fluent Bit as a DaemonSet shipping JSON logs to OpenSearch or Loki, with index lifecycle policies so storage cost doesn't grow forever."

---

## 9. Tracing (one paragraph is enough)

A **trace** follows one request across services; each hop is a **span** with timing. Context propagates in headers (W3C `traceparent`). Tools: OpenTelemetry SDK + Collector → Jaeger/Tempo/X-Ray. Use: "the sealing request took 8 s; the trace shows 7 s in the signing service waiting on the HSM."

---

## 10. Likely questions with model answers

**Q1. How would you monitor a Kubernetes cluster?** → kube-prometheus-stack (Prometheus Operator, node-exporter, kube-state-metrics, Alertmanager, Grafana). Node: CPU/mem/disk/network. Cluster: nodes Ready, pods pending/crashlooping, deployments at desired replicas, PVC usage. Apps: RED metrics via `/metrics` and ServiceMonitors. Logs: Fluent Bit. External: blackbox probes. Alerts on symptoms + SLOs.

**Q2. Prometheus metric types?** → §3 table, one example each.

**Q3. What is p99 and how do you compute it?** → §A2 of [08](08-python-and-go.md) sentence + `histogram_quantile(0.99, sum by (le) (rate(..._bucket[5m])))`.

**Q4. How do you scale Prometheus across clusters?** → Your federation story, then remote_write/Thanos/AMP for long-term + HA.

**Q5. Prometheus is using too much memory.** → Cardinality: find top series (`topk(10, count by (__name__)({__name__=~".+"}))`, TSDB status page), drop high-cardinality labels with `metric_relabel_configs`, reduce scrape targets/interval, shorter retention, shard.

**Q6. How do you avoid alert fatigue?** → Symptom-based alerts, `for:` durations, grouping/inhibition, severity routing, runbooks, review every page.

**Q7. Difference between monitoring and observability?** → §1.

**Q8. A dashboard shows a latency spike at 3 AM. How do you investigate?** → Narrow scope (which service/endpoint/region, p50 vs p99), correlate with deploys (annotations in Grafana), traffic change, saturation (CPU throttling, DB connections, GC), dependency latency, logs/traces for slow requests in that window.

**Q9. How would you monitor the sealing pipeline end to end?** → Queue depth and age of oldest message (SQS `ApproximateAgeOfOldestMessage`), job success/failure counters, duration histogram per app size, worker saturation, S3 errors; a synthetic job (seal a test APK every 10 minutes through the public API with blackbox/synthetic check) per region; SLO = % jobs completed successfully within N minutes.
