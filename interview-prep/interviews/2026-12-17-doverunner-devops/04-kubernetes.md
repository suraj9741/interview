# 04 · Kubernetes in production (EKS)

![What happens between kubectl apply and a pod receiving traffic](diagrams/dv-04-k8s-pod-startup.drawio.svg)

**What you can show from your own work:**

- At Koko you ran 3 EKS clusters, one each for dev, stage and prod. Each cluster had 6 to 7 services, about 100 pods in total, and every service used HPA. You also moved Koko from Docker Swarm to EKS, upgraded the EKS clusters, and set up federated Prometheus.
- At One2N, on the Mixxi project, you ran **3 EKS Auto Mode clusters** (dev, staging and prod). There were 3 services, about 15 workloads in prod. Pods ran in their own subnets on a secondary VPC CIDR. You used Argo CD and HPA, and you implemented the NodeClass fix.

**Topics you missed in past interviews, all covered here:** the pod startup sequence, probes, "the ReplicaSet recreates the pod", PVC expansion, Cluster Autoscaler vs Karpenter, and HPA details. Read §2, §4 and §7 twice.

---

## 1. Architecture (say it in 45 seconds)

A Kubernetes cluster has two parts. The **control plane** makes decisions and stores the state. The **worker nodes** run your containers. On EKS, AWS runs the control plane for you across 3 Availability Zones.

**Control plane parts:**

| Component | What it does |
|---|---|
| **kube-apiserver** | The only front door to the cluster. It checks who you are (authentication), checks what you may do (RBAC), runs admission controllers, validates the object and writes it to etcd. Everything talks to it: kubectl, the kubelet and all controllers. |
| **etcd** | A distributed key-value store that holds the whole state of the cluster. Its copies agree with each other using the Raft consensus method. If you lose etcd and have no backup, you lose the cluster. |
| **kube-scheduler** | Chooses a node for each pod that has no node yet. First it **filters** out nodes that cannot run the pod (not enough CPU or memory for the requests, taints and tolerations, node selectors or affinity, the volume's zone). Then it **scores** the rest (spreading pods out, choosing the least used node). Finally it writes the chosen node into the pod's `nodeName` field. |
| **kube-controller-manager** | Runs many control loops, for example Deployment to ReplicaSet to Pods, node lifecycle, Jobs and EndpointSlices. Each loop does the same three things: look at the actual state, compare it with the desired state, and act to close the gap. |
| **cloud-controller-manager** | Connects Kubernetes to the cloud, for example for nodes and load balancers. |

**Worker node parts:**

| Component | What it does |
|---|---|
| **kubelet** | The agent on every node. It watches the API server for pods assigned to its node, tells the container runtime to start them, runs their probes and reports their status. |
| **container runtime** | The program that actually runs containers. On EKS this is containerd, which the kubelet talks to through CRI (the Container Runtime Interface). |
| **kube-proxy** | Writes iptables or IPVS rules on the node so that traffic sent to a Service's virtual IP reaches a real pod IP. |
| **CNI plugin** | Gives each pod its IP address. On EKS the **VPC CNI** gives each pod a **real IP address from the VPC subnet**. This is why pods can run out of IP addresses, and it is why you used a **secondary CIDR** for pod subnets on Mixxi. |

---

## 2. Pod startup, step by step (you missed this at NiCE; learn it as a story)

Suppose you run `kubectl apply -f deploy.yaml` for a Deployment with 3 replicas. This is what happens, in order.

1. **kubectl** sends the manifest to the **API server** over HTTPS, using the credentials in your kubeconfig. On EKS, your IAM identity is checked through access entries or the older aws-auth ConfigMap.
2. The API server processes the request in this order: **authentication** (who are you), **authorisation with RBAC** (are you allowed), **mutating admission** (for example, add default values or inject a sidecar), **schema validation** (is the YAML valid), and **validating admission** (for example, Pod Security or Kyverno and OPA policies). Then it **writes the object to etcd**.
3. The **Deployment controller** sees the new Deployment and creates a **ReplicaSet**.
4. The **ReplicaSet controller** sees that 3 pods are wanted and 0 exist. It creates **3 Pod objects**. They have no node yet, so their status is `Pending`.
5. The **scheduler** sees pods with no `nodeName`. It filters and scores the nodes and binds each pod to a node. If no node fits, the pod stays `Pending` with a `FailedScheduling` event, for example "0/3 nodes available: insufficient cpu". **Cluster Autoscaler, Karpenter or Auto Mode** then adds a node.
6. The **kubelet** on the chosen node sees that a pod has been assigned to it.
7. The kubelet asks the **CNI plugin** to create the pod's network namespace and give it an IP. With the VPC CNI, the IP comes from the subnet through the node's network interface (ENI).
8. The kubelet mounts the **volumes**: ConfigMaps, Secrets and PVCs. For an EBS-backed PVC, the EBS volume is attached in the correct AZ.
9. The container runtime **pulls the image**. If the name or tag is wrong, or there is no permission to the registry, you get `ImagePullBackOff`. For ECR, the node role needs permission to pull.
10. **Init containers** run one after another. Each one must exit with code 0 before the next starts.
11. The **app containers** start, and the `postStart` hook runs.
12. If there is a **startupProbe**, it runs until it succeeds. The liveness and readiness probes wait for it.
13. When the **readinessProbe** passes, the pod condition becomes `Ready=True`. The **EndpointSlice** controller adds the pod's IP to the Service's endpoints, kube-proxy updates its rules, and **traffic starts to arrive**.
14. The **livenessProbe** keeps checking for the whole life of the pod. If it fails, the kubelet restarts the container.

**What to say in one sentence:** "The API server validates and stores it, the controllers create the ReplicaSet and the pods, the scheduler picks nodes, the kubelet sets up the network, volumes and image, runs the init containers and starts the app, and once the readiness probe passes, the pod's IP joins the Service endpoints."

### Pod termination (asked less often, but it impresses more)

1. The pod gets a `deletionTimestamp`. At the same time, it is removed from the Service endpoints, so new traffic stops.
2. The `preStop` hook runs. A common example is `sleep 5`, which gives the load balancers time to catch up.
3. Kubernetes sends **SIGTERM** to process 1 (PID 1) in each container, asking it to stop cleanly.
4. It waits for `terminationGracePeriodSeconds`. The default is **30 seconds**.
5. If the container is still running after that, it sends **SIGKILL**, which stops it by force.

---

## 3. Workload objects

| Object | What it is for | Key point |
|---|---|---|
| **Pod** | One or more containers that share a network (same IP, can talk over localhost) and volumes | Pods are temporary. Never create bare pods in production. |
| **ReplicaSet** | Keeps N identical pods running | **If you delete a pod, the ReplicaSet creates a new one**, because it wants 3 and now sees 2. You do not manage ReplicaSets directly. |
| **Deployment** | Manages ReplicaSets so you get rolling updates and rollback | Every change to the pod template creates a new ReplicaSet. The old one is scaled to 0 and kept so that `rollout undo` works. How many are kept is set by `revisionHistoryLimit` (default 10). |
| **StatefulSet** | Gives each pod a stable name (`db-0`, `db-1`), its own stable PVC, and ordered start and stop | Used for databases, Kafka and Elasticsearch. It needs a **headless Service**. |
| **DaemonSet** | Runs one pod on every node | Used for log shippers (Fluent Bit), node-exporter and the CNI. |
| **Job / CronJob** | A Job runs until it completes. A CronJob runs a Job on a schedule. | Useful settings: `backoffLimit`, `concurrencyPolicy: Forbid` and `successfulJobsHistoryLimit`. |

---

## 4. Probes (you missed these; know all three)

A probe is a regular health check that the kubelet runs against a container.

| Probe | The question it answers | What happens when it fails | Typical endpoint |
|---|---|---|---|
| **startupProbe** | "Has the app finished starting?" | The container is killed and restarted after `failureThreshold × periodSeconds`. | `/healthz`. It protects slow-starting apps, such as JVM apps, from being killed by the liveness probe. |
| **readinessProbe** | "Can it take traffic **right now**?" | The pod is **removed from the Service endpoints**. It is *not* restarted. | `/ready`. It checks that the app can serve: dependencies are warmed up and it is not overloaded. |
| **livenessProbe** | "Is it stuck or deadlocked?" | The **container is restarted**. | `/healthz`. A cheap check of the process itself. |

A probe can check in four ways:

- `httpGet` succeeds when the response code is 2xx or 3xx.
- `tcpSocket` succeeds when the port accepts a connection.
- `exec` runs a command and succeeds when it exits with 0.
- `grpc` uses the gRPC health check.

**Common mistakes:**

- **A liveness probe that checks the database.** If the database has a short problem, every pod fails liveness and restarts at the same time, which makes the outage worse. Liveness should check only the process itself. Put dependency checks in readiness, and do it carefully.
- **No readiness probe.** Traffic reaches pods while they are still starting, so every deploy causes errors.
- **`initialDelaySeconds` too short on a slow app.** The liveness probe kills the app before it is ready, and the pod goes into CrashLoopBackOff. Use a **startupProbe** instead.

---

## 5. A complete production manifest (write this from memory)

This file has four objects: a Deployment, a Service, an HPA and a PodDisruptionBudget.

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

**Why each important field is there:**

- **`selector.matchLabels` must equal the template labels.** This is how the Deployment and its ReplicaSet find their pods. The selector cannot be changed after creation. If it does not match the template labels, the API server rejects the Deployment.
- **`maxUnavailable: 0`** means the rollout never lets the number of ready pods drop below 3.
- **`serviceAccountName`** gives the pod its own identity. That identity is linked to an IAM role, so the pod can call AWS APIs such as S3 or Secrets Manager without giving permissions to the whole node.
- **`runAsNonRoot`, `seccompProfile`, `capabilities: drop: ALL` and `readOnlyRootFilesystem`** harden the container. Together they match the **restricted** Pod Security Standard.
- **`topologySpreadConstraints` on zone** spreads the replicas across AZs, so one AZ failure does not take down all the pods.
- **`requests`** is what the **scheduler** reserves on a node, and it is what HPA measures utilisation against. **If there are no requests, HPA cannot work on CPU utilisation.** It shows the error "missing request for cpu".
- **Only a memory limit, no CPU limit.** If a container uses more memory than its limit, it is OOM-killed, because memory cannot be squeezed. If it uses more CPU than its limit, it is **throttled** (slowed down). Many teams set CPU requests but no CPU limit, to avoid needless throttling. Present this as a trade-off, not a rule.
- **QoS class.** Kubernetes puts each pod in a Quality of Service class. If requests equal limits for every resource, the pod is **Guaranteed**. If it has some requests, it is **Burstable**. If it has none, it is **BestEffort**, and BestEffort pods are evicted first when the node is under pressure.
- **`preStop: sleep 5`** gives the load balancer time to stop sending traffic to the pod before SIGTERM arrives. This avoids 502 errors during deploys.
- **HPA (`autoscaling/v2`)** scales between 3 and 20 pods to keep average CPU at 70% of the *requests*. It needs **metrics-server**. The formula is `desired = ceil(current × currentMetric / target)`. By default it waits 300 seconds before scaling down (the stabilisation window), which stops it from flapping up and down. To scale on custom metrics, such as requests per second or queue depth, use the Prometheus Adapter or **KEDA**.
- **PDB `minAvailable: 2`.** A voluntary disruption, such as a node drain during an upgrade or Karpenter consolidation, cannot take the app below 2 pods. Without a PDB, an EKS node upgrade can evict all replicas at once.

---

## 6. Services, Ingress, networking

A Service gives a stable name and IP to a changing group of pods.

| Service type | What it does |
|---|---|
| **ClusterIP** (the default) | A virtual IP that works only inside the cluster. Its DNS name is `svc.namespace.svc.cluster.local`. |
| **NodePort** | Opens the same port (in the range 30000-32767) on every node. |
| **LoadBalancer** | Creates a cloud load balancer. On EKS with the **AWS Load Balancer Controller**, this is an **NLB** (layer 4). |
| **Headless** (`clusterIP: None`) | DNS returns the pod IPs directly. Used by StatefulSets. |
| **ExternalName** | A DNS CNAME that points to a name outside the cluster. |

- **Ingress** does layer 7 HTTP routing by host name and path. With the AWS Load Balancer Controller, an Ingress becomes an **ALB**. The setting `target-type: ip` sends traffic straight to pod IPs, which works because the VPC CNI gives pods real VPC IPs. The newer standard that will replace Ingress is the **Gateway API**.
- **DNS** inside the cluster is served by CoreDNS. If a pod cannot resolve names, check the CoreDNS pods and run `kubectl exec … -- nslookup kubernetes.default`.
- **NetworkPolicy.** By default every pod can talk to every other pod. Once a policy selects a pod, that pod denies all traffic in that direction except what the policy allows. The CNI must enforce policies. The VPC CNI supports NetworkPolicy since 2023 when you turn it on, and Calico and Cilium also support it.

This policy lets only the `ingress` namespace reach the API pods on port 8080:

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

HPA adds pods. When there is no room for the new pods, something must add nodes. There are three options on EKS, and all three start when pods are stuck in Pending.

- **Cluster Autoscaler** raises the **desired count of an Auto Scaling group** (a node group). The instance types are fixed for each group. It is slower, because it goes through the Auto Scaling group. To scale down, it removes nodes that are under-used. You configure it through Auto Scaling groups and node groups.
- **Karpenter** calls **EC2 Fleet directly**. It chooses the cheapest instance type that fits the pending pods, from the list a NodePool allows. It is faster. To scale down, it uses **consolidation**: it replaces nodes with fewer or cheaper ones. You configure it with two custom resources, `NodePool` and `EC2NodeClass`.
- **EKS Auto Mode** is Karpenter-based scaling that **AWS runs for you**. AWS also manages the node operating system and the core add-ons. It is as fast as Karpenter, and scale-down is managed. You configure it with `NodePool` and `NodeClass` (API group `eks.amazonaws.com/v1`).

Your Mixxi story (§6 of [02](02-cicd-pipelines.md#6-argo-cd--gitops-in-depth)) is an Auto Mode NodeClass story. Say "**I built** the clusters and implemented the fix; **we** diagnosed the collision."

**Pod subnets and the secondary CIDR (Mixxi).** What to say: "The VPC CNI gives every pod a VPC IP address, so a /24 node subnet runs out of addresses quickly. We added a **secondary CIDR** to the VPC (the 100.64.0.0/16 range is typical) and put **the pods in separate subnets** from the nodes. In Auto Mode we did this with the NodeClass pod-subnet settings. On standard EKS you would use custom networking with ENIConfig." [Certain about the concept. For the exact CIDR you used, say only what you remember.]

---

## 8. Storage

- A **PV** (PersistentVolume) is a piece of storage, such as an EBS volume. A **PVC** (PersistentVolumeClaim) is a pod's request for storage. A **StorageClass** says how to create storage automatically, for example with the EBS CSI driver and the `gp3` volume type.
- With `volumeBindingMode: WaitForFirstConsumer`, the EBS volume is created **in the same AZ as the pod** that uses it. This matters because an EBS volume lives in one AZ. If the pod moves to another AZ, it cannot attach the volume.
- **Access modes:** RWO means one node can mount it read-write (EBS). RWX means many nodes can mount it read-write (**EFS**). ROX means many nodes read-only. RWOP means a single pod read-write.
- **PVC expansion (you missed this).** These are the steps:
  1. The StorageClass must have `allowVolumeExpansion: true`.
  2. Edit the PVC and set `spec.resources.requests.storage` to a bigger size.
  3. The EBS CSI driver resizes the EBS volume.
  4. The filesystem is then grown. With the CSI driver, this happens online for ext4 and xfs.

  **You can only grow a volume, never shrink it.** Check the new size with `kubectl get pvc`. Check the events too: on older setups you may see `FileSystemResizePending`, which means the pod must restart to finish.
- **reclaimPolicy** decides what happens to the volume when the PVC is deleted. `Delete` (the default for dynamically created volumes) deletes the volume. `Retain` keeps the data. Use Retain for anything valuable.

---

## 9. Config and secrets

- A **ConfigMap** holds config that is not secret. A pod can read it as environment variables or as mounted files. Mounted files update automatically after a short delay. Environment variables **do not** change until the pod restarts.
- A **Secret** is only base64-**encoded**, not encrypted. Protect secrets in three ways:
  - Turn on **EKS envelope encryption with KMS**. It is on by default for new EKS clusters since 2025 [Likely].
  - Use RBAC so few people can run `get secrets`.
  - Better still, keep the real secret in **AWS Secrets Manager** and sync it into the cluster, using either the Secrets Store CSI driver with the AWS provider or the External Secrets Operator. This is the line on your resume.
- **IRSA and EKS Pod Identity** both link a Kubernetes ServiceAccount to an IAM role. The pod then gets temporary AWS credentials with only its own permissions.
  - **IRSA** uses the cluster's OIDC provider and a trust policy on the IAM role.
  - **Pod Identity** (2023) uses an agent on the node and an "association". It is simpler to use across many clusters.

---

## 10. RBAC

RBAC (Role-Based Access Control) decides who can do what in the cluster. This example lets the `sealing-devs` group read pods and their logs in the `sealing` namespace:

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

- A **Role** and **RoleBinding** work in one namespace. A **ClusterRole** and **ClusterRoleBinding** work across the whole cluster.
- To test a permission, run `kubectl auth can-i delete pods -n sealing --as=jane`.
- On EKS, IAM users and roles are mapped to Kubernetes groups through **access entries** (the newer way) or the `aws-auth` ConfigMap (the older way).
- You managed IAM Identity Center, so you can say: "Developers log in with SSO and assume a role, and that role maps to a read-only Kubernetes group."

---

## 11. Troubleshooting by status (the most likely live question)

Run these commands first:

```bash
kubectl get pods -n sealing -o wide          # status, restarts, node, IP
kubectl describe pod <pod> -n sealing        # Events at the bottom: the "why"
kubectl logs <pod> -n sealing -c api --previous   # logs of the crashed (previous) container
kubectl get events -n sealing --sort-by=.lastTimestamp
kubectl top pod -n sealing                   # needs metrics-server
```

**What the flags mean:**

- **`-o wide`** adds the node name and the pod IP. This helps you notice when all the failing pods are on one node. Other output formats are `-o yaml`, `-o json` and `-o jsonpath='{.status.phase}'`.
- **`-n`** sets the namespace, and **`-A`** means all namespaces. Without `-n`, kubectl looks in `default`, and you will see "No resources found".
- **`--previous` (or `-p`)** shows the logs of the **last container that stopped**. In CrashLoopBackOff the current container may have no logs yet, so the reason for the crash is in the previous one.
- **`-c api`** picks the container by name when a pod has more than one container.
- **`--sort-by=.lastTimestamp`** puts events in time order. The default order is not by time.

**What each status means and what to check first:**

- **Pending** means the pod is not scheduled. Run `describe` and look for FailedScheduling. Common causes are: not enough CPU or memory (requests too high, or no nodes), taints, a node selector or affinity that matches no node, a PVC that is not bound or is in the wrong AZ, and pod IP exhaustion. Also check the autoscaler logs.
- **ContainerCreating for a long time** means the node cannot set the pod up. Look at the events for these causes: the volume cannot attach (the EBS volume is in another AZ, or is still attached to the old node), the CNI has no free IPs ("failed to assign an IP address"), or a Secret or ConfigMap is missing.
- **ImagePullBackOff or ErrImagePull** means the image cannot be pulled. Common causes are a typo in the name or tag, a tag that does not exist, no permission to the private registry (ECR permissions on the node role, or imagePullSecrets), the Docker Hub rate limit, and private nodes with no NAT gateway.
- **CrashLoopBackOff** means the container starts, exits, and is restarted with a growing delay (10 seconds up to 5 minutes). Run `logs --previous`, and find the exit code under "Last State" in `describe`. Common causes are missing env or config, no connection to the database, a wrong command, and a **liveness probe killing an app that starts slowly**.
- **OOMKilled (exit code 137)** means the container used more memory than its limit. Raise the limit, fix the memory leak, or fix the JVM heap settings. Use `kubectl top` to see usage.
- **Running but 0/1 Ready** means the readiness probe is failing. Check the probe path and port, whether a dependency is down, and whether the app is slow.
- **Evicted** means the node was under pressure (disk or memory). Run `describe node` and look at its conditions. BestEffort pods are evicted first. Clean up disk and old images, and set requests.
- **Terminating for a long time** is caused by finalizers or by a node that is gone. Check the finalizers and whether the node is NotReady. As a last resort, use `--grace-period=0 --force`, but understand the risk for StatefulSets.
- **Node NotReady** means the kubelet has stopped reporting. Check kubelet and containerd on the node, whether the disk is full, the network path to the control plane, and the instance health.

**When a Service is not reachable:**

1. Run `kubectl get endpointslices -l kubernetes.io/service-name=sealing-api`. If it is empty, either **the Service selector does not match the pod labels**, or the pods are not Ready.
2. Run `kubectl port-forward svc/sealing-api 8080:80` to test the Service directly, without the Ingress.
3. If that works, check the Ingress and the ALB target health.

---

## 12. EKS upgrades (on your resume: "Directed EKS upgrades")

1. Read the release notes and the list of deprecated APIs for the target version. Upgrade one minor version at a time, because the control plane can only move up one minor version per upgrade.
2. Find any use of deprecated APIs. Look at kubectl's deprecation warnings, use tools such as `pluto` or `kubent`, and check EKS **upgrade insights** in the console.
3. Upgrade dev first, then stage, then prod.
4. Upgrade the **control plane** first. AWS manages it, it takes minutes, and the API stays available.
5. Upgrade the **add-ons** to compatible versions: VPC CNI, CoreDNS, kube-proxy and the EBS CSI driver.
6. Upgrade the **nodes**. Managed node groups do a rolling update that respects **PDBs**. Or create a new node group, then cordon and drain the old one. With Karpenter, drift detection replaces the nodes. With Auto Mode, AWS handles node updates.
7. Verify: workloads are healthy, dashboards look normal and smoke tests pass.
8. Why this matters: EKS gives **standard support** for each version for about 14 months. After that, extended support costs extra per cluster per hour. [Certain about the concept; check the current pricing.]

---

## 13. Likely questions with model answers

**Q1. What happens when you run kubectl apply?**
Start with the one-sentence version from §2. Give the details if they ask for more.

**Q2. You delete a pod of a Deployment. What happens?**
The ReplicaSet controller sees 2 pods where it wants 3, so it creates a new pod. The new pod has a new name, probably a new IP, and maybe a new node. To really remove a pod, scale the Deployment down or delete the Deployment.

**Q3. What is the difference between liveness and readiness?**
Use the table in §4. Then add the warning that a liveness probe must not check the database.

**Q4. HPA is not scaling. What do you check?**
Run `kubectl describe hpa`. The usual causes are:

- "missing request for cpu", because the pods have no requests;
- metrics-server is not installed or is failing (`kubectl top` also fails);
- HPA is already at maxReplicas;
- the target utilisation has not been reached;
- the scale-down stabilisation delay is still running.

If HPA did add pods but they are Pending, the problem is node capacity, so look at the autoscaler.

**Q5. How do you do zero-downtime deployments?**
Use a rolling update with maxUnavailable 0 and readiness probes. Add a preStop sleep, and make the app handle SIGTERM gracefully. Add a PDB, and run several replicas spread across AZs. Keep database changes backward-compatible.

**Q6. What is the difference between requests and limits?**
Use §5. The scheduler uses requests. Limits are enforced while the container runs. Going over the memory limit causes an OOM kill, and going over the CPU limit causes throttling. Then explain the QoS classes.

**Q7. A pod cannot reach another service. How do you debug it?**
Check these in order:

- DNS, with `nslookup svc.ns`;
- the Service selector and its endpoints;
- any NetworkPolicy;
- that the Service's target port matches the container port;
- that the app listens on 0.0.0.0 and not only on 127.0.0.1;
- the security groups for pods.

**Q8. Pods are Pending with "too many pods", or IPs run out on EKS. What do you do?**
The VPC CNI uses one VPC IP per pod, so the number of pods per node is limited by the number of ENIs times the IPs per ENI. The fixes are:

- **prefix delegation**, which assigns /28 prefixes to the ENIs and gives many more IPs;
- a secondary CIDR with separate pod subnets, which is your Mixxi setup;
- bigger subnets.

**Q9. How would you run the same app in Seoul and Mumbai clusters?**
Use the same Helm chart with values for each region, or Kustomize overlays. Use an Argo CD ApplicationSet with a cluster generator to deploy to both. Turn on ECR replication. Keep each region's secrets in that region's Secrets Manager. Put Route 53 latency-based routing in front.

**Q10. StatefulSet or Deployment?**
A StatefulSet gives each pod a stable identity and its own storage, and rolls out in order, so it suits databases and queues. Most stateless APIs use Deployments. On AWS, prefer managed data stores like RDS over running databases in Kubernetes. That is what Koko did: a separate RDS database per service, each with a read replica.

**Q11. How did you migrate from Swarm to EKS without downtime?**
"I built EKS with Terraform and converted the compose services into Kubernetes manifests and Helm charts for each environment. We ran both platforms in parallel and moved traffic one service at a time at the DNS and load balancer level. We checked each move with monitoring, and then shut down Swarm." Say only the steps you remember doing.

**Q12. A node is NotReady. What is the impact and how do you fix it?**
When a node has been unreachable for a while, the pods on it are marked for eviction. This is taint-based eviction, and the default toleration is 300 seconds. Their controllers then recreate them on other nodes. To fix it, check the instance (EC2 status checks), the kubelet logs (`journalctl -u kubelet`) and disk pressure. Then replace the node.
