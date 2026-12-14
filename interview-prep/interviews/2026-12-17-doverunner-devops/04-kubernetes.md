# 04 · Kubernetes in production (EKS)

![What happens between kubectl apply and a pod receiving traffic](diagrams/dv-04-k8s-pod-startup.drawio.svg)

**Your evidence:** Koko: 3 EKS clusters (dev, stage, prod), 6-7 services each, ~100 pods total, HPA on each service, Swarm → EKS migration, EKS upgrades, federated Prometheus. One2N/Mixxi: one EKS **Auto Mode** cluster per environment (dev, staging, prod; confirm whether it is 2 or 3), 3 services (~15 workloads in prod), pod subnets on a secondary VPC CIDR, Argo CD, HPA, NodeClass fix.

**Your past misses, all covered here:** pod startup sequence, probes, "ReplicaSet recreates the pod", PVC expansion, Cluster Autoscaler vs Karpenter, HPA details. Read §2, §4 and §7 twice.

---

## 1. Architecture (say it in 45 seconds)

**Control plane** (managed by AWS on EKS, across 3 AZs):

| Component | Job |
|---|---|
| **kube-apiserver** | The only front door. Authenticates, authorises (RBAC), runs admission controllers, validates, writes to etcd. Everything (kubectl, kubelet, controllers) talks to it. |
| **etcd** | Distributed key-value store (Raft consensus): the cluster's entire state. Lose it without backup = lose the cluster. |
| **kube-scheduler** | Picks a node for each unscheduled pod: **filter** (enough CPU/memory requests, taints/tolerations, node selectors/affinity, volume zone) then **score** (spread, least allocated). Writes `nodeName`. |
| **kube-controller-manager** | Runs control loops: Deployment → ReplicaSet → Pods, Node lifecycle, Job, EndpointSlice… Each loop: observe actual state, compare to desired, act. |
| **cloud-controller-manager** | Cloud integration (nodes, load balancers). |

**Worker node:**

| Component | Job |
|---|---|
| **kubelet** | Agent on each node: watches the API for pods assigned to its node, tells the runtime to start them, runs probes, reports status. |
| **container runtime** | containerd (via CRI). |
| **kube-proxy** | Programs iptables/IPVS rules so Service virtual IPs reach pod IPs. |
| **CNI plugin** | Gives pods IPs. On EKS the **VPC CNI** gives pods **real VPC IPs** from the subnet (that's why pod IP exhaustion happens and why you used a **secondary CIDR** for pod subnets on Mixxi). |

---

## 2. Pod startup, step by step (you missed this at NiCE; learn it as a story)

`kubectl apply -f deploy.yaml` for a Deployment with 3 replicas:

1. **kubectl** sends the manifest to the **API server** (HTTPS, your kubeconfig credentials; on EKS, IAM auth via access entries / aws-auth).
2. API server: **authentication** → **authorisation (RBAC)** → **mutating admission** (e.g. inject defaults, sidecars) → **schema validation** → **validating admission** (e.g. Pod Security, Kyverno/OPA policies) → **writes to etcd**.
3. **Deployment controller** sees the new Deployment → creates a **ReplicaSet**.
4. **ReplicaSet controller** sees desired 3, actual 0 → creates **3 Pod objects** (no node yet: status `Pending`).
5. **Scheduler** sees pods with no `nodeName` → filters and scores nodes → binds each pod to a node. If no node fits: pod stays `Pending` with event `FailedScheduling` (e.g. "0/3 nodes available: insufficient cpu") → **Cluster Autoscaler / Karpenter / Auto Mode** adds a node.
6. **kubelet** on that node sees a pod assigned to it.
7. kubelet asks the **CNI** to create the network namespace and assign an IP (VPC CNI: an IP from the subnet/ENI).
8. kubelet mounts **volumes** (ConfigMaps, Secrets, PVCs: EBS volume attach in the right AZ).
9. Runtime **pulls the image** (`ImagePullBackOff` if wrong name/tag or no registry auth; ECR needs the node role / pull permission).
10. **Init containers** run one by one, each must exit 0.
11. **App containers** start. `postStart` hook runs.
12. **startupProbe** (if any) runs until it succeeds; liveness/readiness wait for it.
13. **readinessProbe** passes → pod condition `Ready=True` → the **EndpointSlice** controller adds the pod IP to the Service's endpoints → kube-proxy updates rules → **traffic arrives**.
14. **livenessProbe** keeps checking for the pod's lifetime; failure → kubelet restarts the container.

One-sentence version: "API server validates and stores it, controllers create the ReplicaSet and pods, the scheduler picks nodes, the kubelet sets up network, volumes and image, runs init containers, starts the app, and once the readiness probe passes the pod's IP joins the Service endpoints."

### Pod termination (the other half, asked less, impresses more)

1. Pod gets `deletionTimestamp`; it's removed from endpoints (traffic stops, in parallel).
2. `preStop` hook runs (e.g. `sleep 5` so load balancers catch up).
3. **SIGTERM** to PID 1 of each container.
4. Wait `terminationGracePeriodSeconds` (default **30 s**).
5. **SIGKILL** if still running.

---

## 3. Workload objects

| Object | Use | Key point |
|---|---|---|
| **Pod** | One or more containers sharing network (same IP, localhost) and volumes | Ephemeral; never create bare pods in prod |
| **ReplicaSet** | Keeps N identical pods running | **Delete a pod → the ReplicaSet creates a new one** (desired 3, actual 2). You don't manage RS directly. |
| **Deployment** | Manages ReplicaSets for rolling updates and rollback | A new ReplicaSet per pod-template change; old RS scaled to 0 and kept for `rollout undo` (`revisionHistoryLimit`, default 10) |
| **StatefulSet** | Stable names (`db-0`, `db-1`), stable per-pod PVCs, ordered start/stop | Databases, Kafka, Elasticsearch; needs a **headless Service** |
| **DaemonSet** | One pod per node | Log shippers (Fluent Bit), node-exporter, CNI |
| **Job / CronJob** | Run to completion / on a schedule | `backoffLimit`, `concurrencyPolicy: Forbid`, `successfulJobsHistoryLimit` |

---

## 4. Probes (you missed these; know all three)

| Probe | Question it answers | On failure | Typical endpoint |
|---|---|---|---|
| **startupProbe** | "Has the app finished starting?" | Kill + restart after `failureThreshold × periodSeconds` | `/healthz`; protects slow-starting apps (JVM) from liveness kills |
| **readinessProbe** | "Can it take traffic **now**?" | **Removed from Service endpoints**, *not* restarted | `/ready`: checks it can serve (dependencies warm, not overloaded) |
| **livenessProbe** | "Is it stuck/deadlocked?" | **Container restarted** | `/healthz`: a cheap check of the process itself |

Mechanisms: `httpGet` (2xx/3xx = success), `tcpSocket`, `exec` (exit 0), `grpc`.

**Classic mistakes:**
- **Liveness checking the database**: DB blips → every pod restarts at once → outage gets worse. Liveness should check only the process; put dependency checks in readiness (carefully).
- No readiness probe → traffic hits pods during startup → errors on every deploy.
- `initialDelaySeconds` too short on a slow app → CrashLoopBackOff from liveness kills. Use a **startupProbe** instead.

---

## 5. A complete production manifest (write this from memory)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: sealing-api
  namespace: sealing
  labels: { app: sealing-api }
spec:
  replicas: 3
  revisionHistoryLimit: 5
  strategy:
    type: RollingUpdate
    rollingUpdate: { maxSurge: 25%, maxUnavailable: 0 }
  selector:
    matchLabels: { app: sealing-api }
  template:
    metadata:
      labels: { app: sealing-api }
    spec:
      serviceAccountName: sealing-api        # bound to an IAM role (IRSA / Pod Identity)
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        seccompProfile: { type: RuntimeDefault }
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: topology.kubernetes.io/zone
          whenUnsatisfiable: ScheduleAnyway
          labelSelector: { matchLabels: { app: sealing-api } }
      containers:
        - name: api
          image: 123456789012.dkr.ecr.ap-south-1.amazonaws.com/sealing-api:3f9c2ab
          ports: [{ containerPort: 8080, name: http }]
          envFrom:
            - configMapRef: { name: sealing-api-config }
          env:
            - name: DB_PASSWORD
              valueFrom: { secretKeyRef: { name: sealing-api-db, key: password } }
          resources:
            requests: { cpu: 250m, memory: 256Mi }
            limits:   { memory: 512Mi }
          startupProbe:
            httpGet: { path: /healthz, port: http }
            periodSeconds: 5
            failureThreshold: 24             # up to 120 s to start
          readinessProbe:
            httpGet: { path: /ready, port: http }
            periodSeconds: 5
            failureThreshold: 3
          livenessProbe:
            httpGet: { path: /healthz, port: http }
            periodSeconds: 10
            failureThreshold: 3
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities: { drop: [ALL] }
          lifecycle:
            preStop: { exec: { command: ["sleep", "5"] } }
---
apiVersion: v1
kind: Service
metadata: { name: sealing-api, namespace: sealing }
spec:
  selector: { app: sealing-api }
  ports: [{ port: 80, targetPort: http }]
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: { name: sealing-api, namespace: sealing }
spec:
  scaleTargetRef: { apiVersion: apps/v1, kind: Deployment, name: sealing-api }
  minReplicas: 3
  maxReplicas: 20
  metrics:
    - type: Resource
      resource: { name: cpu, target: { type: Utilization, averageUtilization: 70 } }
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: { name: sealing-api, namespace: sealing }
spec:
  minAvailable: 2
  selector: { matchLabels: { app: sealing-api } }
```

| Field | Why it's there |
|---|---|
| `selector.matchLabels` = template labels | How the Deployment/RS find their pods. Immutable after creation. Mismatch = API rejects it. |
| `maxUnavailable: 0` | Never drop below 3 ready pods during a rollout. |
| `serviceAccountName` | Pod identity → IAM role for AWS API access (S3, Secrets Manager) without node-wide permissions. |
| `runAsNonRoot`, `seccompProfile`, `capabilities: drop: ALL`, `readOnlyRootFilesystem` | Hardening; matches the **restricted** Pod Security Standard. |
| `topologySpreadConstraints` on zone | Spread replicas across AZs so one AZ failure doesn't take all pods. |
| `requests` | What the **scheduler** reserves and what HPA utilisation is measured against. **No requests = HPA CPU utilisation can't work** ("missing request for cpu"). |
| `limits.memory` only, no CPU limit | Memory over limit = OOM kill (memory isn't compressible). CPU over limit = **throttling**; many teams set CPU requests but no CPU limit to avoid needless throttling. Say it as a trade-off. |
| QoS class | requests = limits for all resources → **Guaranteed**; some requests → **Burstable**; none → **BestEffort** (evicted first under node pressure). |
| `preStop: sleep 5` | Gives the load balancer time to deregister the pod before SIGTERM, avoiding 502s during deploys. |
| HPA `autoscaling/v2` | Scales 3-20 on average CPU 70% of *requests*. Needs **metrics-server**. Formula: `desired = ceil(current × currentMetric / target)`. Default scale-down stabilisation window 300 s (prevents flapping). Custom metrics (RPS, queue depth) via Prometheus Adapter or **KEDA**. |
| PDB `minAvailable: 2` | Voluntary disruptions (node drain during upgrades, Karpenter consolidation) can't take it below 2. Without it an EKS node upgrade can evict all replicas at once. |

---

## 6. Services, Ingress, networking

| Service type | What it does |
|---|---|
| **ClusterIP** (default) | Virtual IP inside the cluster; DNS `svc.namespace.svc.cluster.local` |
| **NodePort** | Opens a port (30000-32767) on every node |
| **LoadBalancer** | Cloud load balancer. On EKS with the **AWS Load Balancer Controller**: an **NLB** (L4) |
| **Headless** (`clusterIP: None`) | DNS returns pod IPs directly (StatefulSets) |
| **ExternalName** | DNS CNAME to an outside name |

- **Ingress** (L7, HTTP routing by host/path) → with the AWS Load Balancer Controller = an **ALB**; `target-type: ip` sends traffic straight to pod IPs (VPC CNI makes that possible). Newer standard: **Gateway API**.
- **DNS**: CoreDNS. Pod can't resolve names → check CoreDNS pods, `kubectl exec … -- nslookup kubernetes.default`.
- **NetworkPolicy**: default all pods can talk to all pods. A policy selecting a pod makes it deny-by-default for that direction. Needs a CNI that enforces it (VPC CNI supports NetworkPolicy since 2023 when enabled; Calico/Cilium too).

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: { name: api-allow-from-ingress, namespace: sealing }
spec:
  podSelector: { matchLabels: { app: sealing-api } }
  policyTypes: [Ingress]
  ingress:
    - from:
        - namespaceSelector: { matchLabels: { kubernetes.io/metadata.name: ingress } }
      ports: [{ port: 8080 }]
```

---

## 7. Scaling nodes: Cluster Autoscaler vs Karpenter vs EKS Auto Mode

| | Cluster Autoscaler | Karpenter | EKS Auto Mode |
|---|---|---|---|
| Trigger | Pending pods | Pending pods | Pending pods |
| How it adds capacity | Increases the **desired count of an Auto Scaling group** (node group). Instance types fixed per group. | Calls **EC2 Fleet directly**, picks the cheapest instance type that fits the pending pods, from a NodePool's allowed list | AWS runs Karpenter-based scaling **for you** (plus managed node OS, core add-ons) |
| Speed | Slower (ASG round trip) | Faster | Same as Karpenter |
| Scale-down | Removes under-used nodes | **Consolidation**: replaces nodes with cheaper/fewer | Managed |
| Config | ASG/node groups | `NodePool` + `EC2NodeClass` CRDs | `NodePool` + `NodeClass` (`eks.amazonaws.com/v1`) |

Your Mixxi story (§6 of [02](02-cicd-pipelines.md#6-argo-cd--gitops-in-depth)) is an Auto Mode NodeClass story. Say "**I built** the clusters and implemented the fix; **we** diagnosed the collision."

**Pod subnets / secondary CIDR (Mixxi):** "VPC CNI gives every pod a VPC IP, so a /24 node subnet runs out fast. We added a **secondary CIDR** to the VPC (100.64.0.0/16 range is typical) and put **pods in separate subnets** from nodes, via the NodeClass pod-subnet settings in Auto Mode (custom networking / ENIConfig on standard EKS)." [Certain the concept; exact CIDR you used: say only what you remember]

---

## 8. Storage

- **PV** = a piece of storage (EBS volume). **PVC** = a request for storage. **StorageClass** = how to provision it dynamically (EBS CSI driver, `gp3`).
- `volumeBindingMode: WaitForFirstConsumer` → the EBS volume is created **in the AZ where the pod is scheduled**. (EBS is AZ-bound: a pod moved to another AZ can't attach it.)
- **Access modes:** RWO (one node; EBS), RWX (many nodes; **EFS**), ROX, RWOP.
- **PVC expansion (you missed it):** StorageClass must have `allowVolumeExpansion: true`. Then edit the PVC `spec.resources.requests.storage` to a bigger size → EBS CSI driver resizes the EBS volume → the filesystem is grown (online for ext4/xfs with the CSI driver). **You can only grow, never shrink.** Check with `kubectl get pvc` (capacity) and events (`FileSystemResizePending` if a pod restart is needed on older setups).
- **reclaimPolicy:** `Delete` (default for dynamic: volume deleted with PVC) vs `Retain` (keep data). Use Retain for anything precious.

---

## 9. Config and secrets

- **ConfigMap**: non-secret config, as env vars or mounted files. Mounted files update automatically (eventually); env vars **don't** until the pod restarts.
- **Secret**: base64-**encoded**, not encrypted. Protect with: **EKS envelope encryption with KMS** (on by default for new EKS clusters since 2025 [Likely]), RBAC to restrict `get secrets`, and better: keep the source of truth in **AWS Secrets Manager** and sync it (Secrets Store CSI driver + AWS provider, or External Secrets Operator). That's your resume line.
- **IRSA / EKS Pod Identity**: map a Kubernetes ServiceAccount to an IAM role so a pod gets temporary AWS credentials for just its permissions. IRSA uses the cluster's OIDC provider + role trust policy; Pod Identity (2023) uses an agent and an association, simpler across clusters.

---

## 10. RBAC

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: { name: pod-reader, namespace: sealing }
rules:
  - apiGroups: [""]
    resources: [pods, pods/log]
    verbs: [get, list, watch]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata: { name: devs-read-pods, namespace: sealing }
subjects:
  - kind: Group
    name: sealing-devs
    apiGroup: rbac.authorization.k8s.io
roleRef: { kind: Role, name: pod-reader, apiGroup: rbac.authorization.k8s.io }
```

Role/RoleBinding = one namespace; ClusterRole/ClusterRoleBinding = cluster-wide. Test with `kubectl auth can-i delete pods -n sealing --as=jane`. On EKS, IAM principals map to Kubernetes groups via **access entries** (newer) or the `aws-auth` ConfigMap (legacy). You managed IAM Identity Center: "developers log in with SSO, assume a role, and that role maps to a read-only Kubernetes group."

---

## 11. Troubleshooting by status (the most likely live question)

```bash
kubectl get pods -n sealing -o wide          # status, restarts, node, IP
kubectl describe pod <pod> -n sealing        # Events at the bottom: the "why"
kubectl logs <pod> -n sealing -c api --previous   # logs of the crashed (previous) container
kubectl get events -n sealing --sort-by=.lastTimestamp
kubectl top pod -n sealing                   # needs metrics-server
```

| Flag | Meaning |
|---|---|
| `-o wide` | Adds node name and pod IP (spot "all failing pods on one node"). Other outputs: `-o yaml`, `-o json`, `-o jsonpath='{.status.phase}'`. |
| `-n` | Namespace. `-A` = all namespaces. Without `-n` you look at `default` and see "No resources found". |
| `--previous` (`-p`) | Logs of the **last terminated** container. For CrashLoopBackOff the current container may have no logs yet; the crash reason is in the previous one. |
| `-c api` | Container name in multi-container pods. |
| `--sort-by=.lastTimestamp` | Events in time order (default order is not chronological). |

| Status | Meaning | First checks |
|---|---|---|
| **Pending** | Not scheduled | `describe` → FailedScheduling: insufficient CPU/memory (requests too high / no nodes), taints, node selector/affinity no match, PVC unbound / AZ mismatch, pod IP exhaustion. Autoscaler logs. |
| **ContainerCreating** stuck | Node can't set it up | Events: volume attach (EBS in another AZ, still attached to old node), CNI no IPs ("failed to assign an IP address"), Secret/ConfigMap missing |
| **ImagePullBackOff / ErrImagePull** | Can't pull image | Typo in name/tag, tag doesn't exist, private registry auth (node role ECR permissions / imagePullSecrets), Docker Hub rate limit, no NAT for private nodes |
| **CrashLoopBackOff** | Starts, exits, restarts with backoff (10 s → 5 min) | `logs --previous`; exit code in `describe` (Last State); missing env/config, can't reach DB, wrong command, **liveness probe killing a slow starter** |
| **OOMKilled** (exit 137) | Exceeded memory limit | Raise limit / fix leak / JVM heap settings; `kubectl top` |
| **Running but 0/1 Ready** | Readiness failing | Probe path/port, dependency down, app slow |
| **Evicted** | Node pressure (disk/memory) | `describe node` conditions; BestEffort pods go first; clean disk/images; set requests |
| **Terminating** stuck | Finalizers or node gone | Check finalizers; node NotReady; last resort `--grace-period=0 --force` (understand the risk for StatefulSets) |
| Node **NotReady** | kubelet not reporting | kubelet/containerd status on the node, disk full, network to control plane, instance health |

**Service not reachable:** `kubectl get endpointslices -l kubernetes.io/service-name=sealing-api` → empty means the **selector doesn't match pod labels** or pods aren't Ready. Then `kubectl port-forward svc/sealing-api 8080:80` to bypass ingress, then check Ingress/ALB target health.

---

## 12. EKS upgrades (on your resume: "Directed EKS upgrades")

1. Read the release notes/deprecated APIs for the target version (one minor version at a time; control plane can only go up one minor at a time).
2. Find deprecated API usage: `kubectl` deprecation warnings, tools like `pluto`/`kubent`, EKS **upgrade insights** in the console.
3. Upgrade in dev → stage → prod.
4. **Control plane** first (managed, ~minutes, API stays available).
5. **Add-ons**: VPC CNI, CoreDNS, kube-proxy, EBS CSI to compatible versions.
6. **Nodes**: managed node groups rolling update (respects **PDBs**), or new node group + cordon/drain old; Karpenter drift replaces nodes; Auto Mode handles node updates.
7. Verify: workloads healthy, dashboards, smoke tests.
8. Why it matters: EKS **standard support** for each version is ~14 months, then extended support costs extra per cluster-hour. [Certain concept; check current pricing]

---

## 13. Likely questions with model answers

**Q1. What happens when you run kubectl apply?** → §2 one-sentence version, then details if they want.

**Q2. You delete a pod of a Deployment. What happens?** → The ReplicaSet controller sees 2 of 3 and creates a new pod (new name, likely new IP, maybe new node). To actually remove it, scale the Deployment or delete the Deployment.

**Q3. Liveness vs readiness?** → §4 table + the "liveness must not check the DB" mistake.

**Q4. HPA isn't scaling.** → `kubectl describe hpa`: "missing request for cpu" (no requests), metrics-server not installed/failing (`kubectl top` fails), already at maxReplicas, target utilisation not reached, scale-down stabilisation delay. Pods scaled but Pending → node capacity issue (autoscaler).

**Q5. How do you do zero-downtime deployments?** → Rolling update with maxUnavailable 0, readiness probes, preStop sleep + graceful SIGTERM handling, PDB, multiple replicas across AZs, backward-compatible DB changes.

**Q6. Requests vs limits?** → §5 table: scheduler uses requests; limits enforced at runtime; memory over = OOM kill, CPU over = throttle; QoS classes.

**Q7. A pod can't reach another service.** → DNS (`nslookup svc.ns`), Service selector/endpoints, NetworkPolicy, target port vs container port, the app listening on 127.0.0.1 instead of 0.0.0.0, security groups for pods.

**Q8. Pods Pending with "too many pods" / IP exhaustion on EKS.** → VPC CNI IP per pod; max pods per node limited by ENIs × IPs. Fixes: **prefix delegation** (assigns /28 prefixes to ENIs, many more IPs), secondary CIDR with pod subnets (your Mixxi setup), bigger subnets.

**Q9. How would you run the same app in Seoul and Mumbai clusters?** → Same Helm chart, per-region values (Kustomize overlays), Argo CD ApplicationSet with a cluster generator, ECR replication, region-specific secrets in each region's Secrets Manager, Route 53 latency routing in front.

**Q10. StatefulSet vs Deployment?** → Stable identity and storage, ordered rollout; for DBs/queues. Most stateless APIs use Deployments; on AWS, prefer managed data stores (RDS) over running DBs in K8s, which is what Koko did (separate RDS per service with a read replica).

**Q11. How did you migrate from Swarm to EKS without downtime?** → Built EKS with Terraform, converted compose services to Kubernetes manifests/Helm per environment, ran both in parallel, moved traffic service by service at the DNS/load balancer level, verified with monitoring, then decommissioned Swarm. (Say only the steps you remember doing.)

**Q12. A node is NotReady. Impact and fix?** → After the node is unreachable for a while, pods on it are marked for eviction (taint-based eviction, default toleration 300 s) and recreated elsewhere by their controllers. Check the instance (EC2 status checks), kubelet logs (`journalctl -u kubelet`), disk pressure, then replace the node.
