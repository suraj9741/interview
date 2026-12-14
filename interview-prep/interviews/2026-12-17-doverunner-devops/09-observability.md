# 09 · Monitoring and observability: Prometheus, Grafana, ELK

![Metrics path (exporters → Prometheus → federation → Grafana/Alertmanager) and logs path (Fluent Bit → Elasticsearch/OpenSearch → Kibana)](diagrams/dv-09-observability-stack.drawio.svg)

**What you can show from your own work (this is strong, so lead with it):**

- At Koko you set up **federated Prometheus** across several EKS clusters for central metrics, built Grafana dashboards, and set up **Blackbox Exporter probes with alerts on the M-Pesa and Africa's Talking payment APIs**. This reduced **MTTD** (mean time to detect).
- At One2N you set up a Prometheus and Grafana stack for visibility, alerting and incident detection.
- At Perfios you used Nagios, Prometheus and Grafana for EC2 health and service availability.
- As a trainee at BridgeLabz you used ELK for log visibility.

**Topics you missed before:** Prometheus metric types, p99, and forgetting to mention federation. These are fixed in §2, §4 and §6.

---

## 1. Monitoring vs observability, and the three pillars

- **Monitoring** means watching for failures you already know about, with fixed metrics and alerts. For example: "Is CPU above 90%?"
- **Observability** means being able to answer **new** questions about the system from what it outputs. For example: "Why are sealing jobs from one customer slow?"
- **The three pillars:**
  - **Metrics** are numbers over time. They are cheap, easy to aggregate, and good for alerting.
  - **Logs** are events with detail. They are good for debugging.
  - **Traces** follow one request across services. They show where the time was spent.
  - OpenTelemetry is the vendor-neutral standard for producing all three.

**Three checklists of what to measure:**

- **The golden signals** (from Google SRE): **latency, traffic, errors and saturation.**
- **RED**, for services: **R**ate, **E**rrors and **D**uration.
- **USE**, for resources: **U**tilisation, **S**aturation and **E**rrors.

---

## 2. Prometheus architecture

**The parts and what each one does:**

- **Prometheus server.** It **pulls (scrapes)** the `/metrics` page over HTTP from each target at a fixed interval, for example every 15 to 30 seconds. It stores the samples in its local time-series database (**TSDB**), and it evaluates the rules.
- **Exporters** publish metrics for things that cannot speak Prometheus themselves:
  - **node_exporter** for host CPU, memory and disk;
  - **kube-state-metrics** for the state of Kubernetes objects, such as desired vs available replicas and pod phase;
  - **cAdvisor** for container usage (it is built into the kubelet);
  - **blackbox_exporter** for probes from the outside: HTTP, TCP, ICMP, DNS and TLS expiry;
  - the mysqld and postgres exporters for databases.
- **Service discovery** finds targets automatically, for example with `kubernetes_sd_configs` (pods, endpoints, nodes), EC2 discovery or file-based discovery. With the **Prometheus Operator**, you use the `ServiceMonitor` and `PodMonitor` custom resources.
- **Rules.** **Recording rules** run expensive queries ahead of time and save the results as new series. **Alerting rules** decide when to fire an alert.
- **Alertmanager** receives alerts from Prometheus. It **groups** and **de-duplicates** them, **routes** them (by team or severity), applies **silences**, and **inhibits** alerts (it hides child alerts while a parent alert is firing). Then it sends them to Slack, PagerDuty or email.
- **Pushgateway** is for short batch jobs that finish before Prometheus can scrape them. Do not use it for long-running services.
- **Grafana** draws dashboards from Prometheus, and also from Loki, Elasticsearch, CloudWatch and others. It supports variables, and it can alert too.

**Pull vs push.** With pull, Prometheus knows when a target is down (`up == 0`), it controls the load, and targets do not need to know where Prometheus is. Push is better for short jobs and for getting through firewalls.

### Scaling Prometheus: federation (your story) and the alternatives

**What to say:**

> "At Koko we had three EKS clusters. Each cluster ran its **own Prometheus** scraping its local targets, and a **central Prometheus federated** from them: it scraped each cluster's `/federate` endpoint with a `match[]` selector, pulling only the aggregated, important series (recording-rule outputs and key service metrics), not every raw series. Grafana pointed at the central one, so we had one place to see all environments, and alerts were evaluated close to the data. That cut the time to notice problems (MTTD) because people stopped checking three places."

Say only the configuration details you actually remember, for example whether you federated recording rules or picked raw series. The mechanism below is the standard one, so you can explain it either way.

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

**The three ways to scale:**

- **Federation (hierarchical).** Good for a few clusters, where you pull a subset of series to a central server. It is simple. Its limit is that the central server becomes a bottleneck if you federate everything.
- **remote_write to a long-term store**, such as **Thanos**, **Cortex or Mimir**, VictoriaMetrics, or **Amazon Managed Service for Prometheus** (AMP). This gives you a global view, long retention (in S3), and de-duplication for high availability.
- **The Thanos sidecar** uploads each Prometheus server's data blocks to S3, and Thanos Query gives a global view over all of them.

**What to say about a new design:** "If I designed it today for Seoul, India and Jakarta clusters, I'd keep a Prometheus per cluster for local alerting and remote-write to a central store (AMP or Thanos/Mimir) for the global view and long retention."

---

## 3. Data model and metric types (you missed these)

A time series is **a metric name plus a set of labels**, for example `http_requests_total{service="sealing-api", method="POST", status="502"}`. Every unique combination of label values is a separate series. So **high-cardinality labels**, such as a user ID, a request ID or a full URL, create huge numbers of series and use up memory. Keep the number of possible label values small.

**The four metric types:**

- **Counter.** It only goes **up**, and resets to 0 when the process restarts. Examples: `http_requests_total`, `sealing_jobs_failed_total`. Query it with `rate()` or `increase()`. **Never use the raw value.**
- **Gauge.** It goes up and down. Examples: `memory_usage_bytes`, `queue_depth`, `temperature`. Query the raw value, or use `avg_over_time()` or `max()`.
- **Histogram.** It counts observations into **buckets** (such as `_bucket{le="0.5"}`), and also records `_sum` and `_count`. Example: `http_request_duration_seconds`. Use `histogram_quantile()` to get p95 or p99. Histograms can be added up across pods.
- **Summary.** The client calculates the quantiles itself. Example: `rpc_duration_seconds{quantile="0.99"}`. You read the value directly, but you **cannot aggregate** summaries across instances, because averaging p99 values gives a meaningless number.

**What to say:** "Prefer histograms over summaries for latency because you can aggregate them across pods and compute any percentile afterwards."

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

**What each piece means:**

- **`rate(x[5m])`** gives the average increase per second of a counter over 5 minutes. It handles counter resets. Use a window at least 4 times the scrape interval.
- **`irate()`** uses only the last two samples, so it is spiky. Use it for fast-moving graphs, not for alerts.
- **`increase(x[1h])`** gives the total increase over 1 hour, which equals `rate × 3600`.
- **`sum by (service)`** adds series together and keeps only the `service` label. `without (pod)` keeps every label except `pod`.
- **`{status=~"5.."}`** matches a label with a regex (`=~`). `!=` and `!~` are the negative forms.
- **`histogram_quantile(0.99, sum by (le, …) (rate(…_bucket[5m])))`** — you **must keep `le`** in the `by` clause, because the function needs the bucket boundaries. Forgetting `le` is the classic mistake.
- **`on (…)`** tells PromQL which labels to match on when it divides one set of series by another.
- **`predict_linear(v[6h], 14400)`** fits a straight line to the last 6 hours and projects it 4 hours ahead.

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

**Why each field is there:**

- **`expr`** should alert on **symptoms that users feel**, such as error rate, latency and availability. Do not alert on every possible cause, such as CPU at 80%.
- **`for: 10m`** means the condition must stay true for 10 minutes before the alert fires. This stops alerts from flapping on short spikes. During those 10 minutes the alert is **pending**.
- **`labels.severity`** lets Alertmanager route it. `page` goes to PagerDuty and the on-call person. `ticket` or `warning` goes to Slack.
- **`annotations.runbook_url`** links every page to the steps for fixing it.

**The essentials of Alertmanager config:**

- A `route` tree that matches on `team` and `severity`.
- `group_by: [alertname, cluster]`, so 50 failing pods send one notification, not 50.
- `group_wait` and `repeat_interval`, which control how long to wait before sending and how often to repeat.
- `inhibit_rules`. For example, if `ClusterDown` is firing, hide all pod alerts in that cluster.
- **Silences** during maintenance.

**Alert fatigue. What to say:** "If an alert doesn't need a human to act, it shouldn't page. Every page gets reviewed: was it actionable? If not, tune or delete it."

---

## 6. SLI, SLO, error budget (connect to their 99.95% claim)

| Term | What it means | Example for the license or sealing API |
|---|---|---|
| **SLI** | A measurement of service health from the user's point of view | The % of requests that return a non-5xx response within 1 second |
| **SLO** | The target for the SLI over a time window | 99.95% over 30 days |
| **Error budget** | 100% minus the SLO | 0.05% of requests, which is about **21.6 minutes** of full outage per 30 days |
| **SLA** | A contract with customers, with penalties. It is looser than the SLO. | 99.9%, with service credits |

**Burn-rate alerting.** Alert when the error budget is being used up too fast.

- A **fast burn** is, for example, 14.4 times the normal rate over 1 hour. That uses 2% of a 30-day budget in one hour, so it pages someone.
- A **slow burn** is a lower rate over 6 hours, so it opens a ticket.
- This is better than fixed thresholds, because it is tied to what users actually experience.

**Related terms.** Your resume says you improved **MTTD** (mean time to detect). Also know **MTTR** (mean time to restore or recover) and **MTBF** (mean time between failures).

Blackbox probes reduce MTTD for failures in **third-party** services. **What to say:** "When a payment provider degraded, the probe alert told us it was the provider, not our services, so we didn't waste time debugging our own stack." If you remember a specific incident, use its real details, and do not add details you do not remember.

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

**The relabel trick, explained.** Normally Prometheus scrapes the address in `__address__`. Here, the three relabel rules do this:

1. Move the URL into the `target` query parameter.
2. Keep the URL as the `instance` label, so the graphs are easy to read.
3. Point `__address__` at the blackbox exporter.

So Prometheus scrapes the exporter, and the exporter makes the HTTP call to the URL. It returns metrics such as `probe_success`, `probe_duration_seconds`, `probe_http_status_code` and `probe_ssl_earliest_cert_expiry`.

**The story (STAR):**

- **Situation:** "Our payment flow depended on M-Pesa and Africa's Talking. When they degraded, customers saw failures, and we spent time checking our own services first."
- **Task:** "Detect third-party failures before customers did."
- **Action:** "I set up Blackbox Exporter probes against their endpoints, with alert rules on `probe_success` and probe latency, routed to our alert channel, and added Grafana panels."
- **Result:** "We knew within minutes when a provider was the cause, which cut detection time and stopped wasted debugging."

---

## 8. Logs: ELK / EFK / Loki (gap: you know it as a trainee)

**The common log stacks:**

- **ELK** is **E**lasticsearch (it stores logs and indexes the full text), **L**ogstash (a pipeline that parses and transforms logs) and **K**ibana (the user interface). It is the classic stack, but Logstash is heavy because it runs on the JVM.
- **EFK** is Elasticsearch, **Fluentd or Fluent Bit**, and Kibana. It is common on Kubernetes, where Fluent Bit runs as a **DaemonSet** and reads `/var/log/containers/*.log` on every node.
- **OpenSearch** is the AWS-backed fork of Elasticsearch and Kibana (Kibana's fork is called OpenSearch Dashboards). AWS offers it as Amazon OpenSearch Service.
- **Loki** is Grafana's log store. It indexes only the **labels**, not the full text, so it is cheap. It pairs with Grafana and uses the LogQL query language.
- **CloudWatch Logs** is the native AWS option. Fluent Bit can ship logs to it.

**How logs flow, step by step:**

1. The **app writes logs to stdout** as structured JSON, with fields such as timestamp, level, service and trace_id.
2. The container runtime writes them to files on the node.
3. **Fluent Bit** reads (tails) those files, parses them, and adds Kubernetes details such as the pod and namespace.
4. The logs are buffered and sent to Elasticsearch or OpenSearch. There is one index per day, and **ILM** (index lifecycle management) policies move old indexes from hot to warm storage and then delete them.
5. Kibana is used for searching and for dashboards.

**Words to use correctly:**

- An **index** is like a table.
- **Shards** split an index so it can scale, and **replicas** are copies for high availability.
- A **mapping** defines the field types.
- **ILM** is index lifecycle management.
- Cluster health is **green** (all good), **yellow** (some replicas are not assigned) or **red** (a primary shard is missing).

**What to say:** "In production I've used Prometheus and Grafana for metrics and the ELK stack during my traineeship for logs. On Kubernetes I'd run Fluent Bit as a DaemonSet shipping JSON logs to OpenSearch or Loki, with index lifecycle policies so storage cost doesn't grow forever."

---

## 9. Tracing (one paragraph is enough)

A **trace** follows one request across all the services it touches. Each step is a **span**, with its own timing. The trace context is passed between services in HTTP headers (the W3C `traceparent` header). The usual tools are the OpenTelemetry SDK and Collector, sending to Jaeger, Tempo or X-Ray. An example of its use: "The sealing request took 8 seconds, and the trace shows 7 of those seconds were spent in the signing service waiting for the HSM."

---

## 10. Likely questions with model answers

**Q1. How would you monitor a Kubernetes cluster?**
Install kube-prometheus-stack, which includes the Prometheus Operator, node-exporter, kube-state-metrics, Alertmanager and Grafana. Then cover each level:

- **Nodes:** CPU, memory, disk and network.
- **Cluster:** nodes Ready, pods Pending or in CrashLoopBackOff, deployments at their desired replicas, and PVC usage.
- **Apps:** RED metrics from each app's `/metrics` endpoint, collected through ServiceMonitors.
- **Logs:** Fluent Bit.
- **From outside:** blackbox probes.

Alert on symptoms and on SLOs.

**Q2. What are the Prometheus metric types?**
Use §3, with one example of each.

**Q3. What is p99, and how do you compute it?**
Use the one-sentence definition in §A2 of [08](08-python-and-go.md). Then show the query: `histogram_quantile(0.99, sum by (le) (rate(..._bucket[5m])))`.

**Q4. How do you scale Prometheus across clusters?**
Tell your federation story. Then add remote_write to Thanos or AMP for long-term storage and high availability.

**Q5. Prometheus is using too much memory. What do you do?**
The cause is usually cardinality. Find the biggest series with `topk(10, count by (__name__)({__name__=~".+"}))` or the TSDB status page. Drop high-cardinality labels with `metric_relabel_configs`. Reduce the number of scrape targets or scrape less often. Shorten the retention, or split the load across several Prometheus servers (sharding).

**Q6. How do you avoid alert fatigue?**
Alert on symptoms, use `for:` durations, group and inhibit alerts, route by severity, add runbooks, and review every page.

**Q7. What is the difference between monitoring and observability?**
See §1.

**Q8. A dashboard shows a latency spike at 3 AM. How do you investigate?**
First narrow it down: which service, endpoint or region, and is it p50 or only p99? Then check for a matching deploy (Grafana annotations) or a change in traffic. Look for saturation: CPU throttling, database connections or garbage collection. Check how slow the dependencies were. Finally, read the logs and traces of slow requests in that time window.

**Q9. How would you monitor the sealing pipeline end to end?**

- The queue depth and the age of the oldest message (SQS `ApproximateAgeOfOldestMessage`).
- Counters for job successes and failures.
- A histogram of job duration for each app size.
- Worker saturation and S3 errors.
- A synthetic job in each region: seal a test APK every 10 minutes through the public API, using a blackbox or synthetic check.
- An SLO such as "the % of jobs that complete successfully within N minutes".
