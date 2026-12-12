# 01 · DoveRunner, the role, and your pitch

![What DoveRunner sells and what its DevOps engineer keeps running](diagrams/dv-01-company-and-role.drawio.svg)

**Read this first, because the first five minutes decide how the next fifty go.** A technical round 1 almost always opens with "tell me about yourself" and "what do you know about us". If you answer both with specifics, the interviewer starts asking you about *your* projects, which is ground you know. If you answer generically, they fall back to their question list, which is ground they know.

Confidence tags: **[Certain]** = from DoveRunner's own pages or docs, linked. **[Likely]** = strong inference. **[Guessing]** = filling a gap; say "I assume" if you use it in the interview.

---

## 1. Who DoveRunner is (what you can say in 60 seconds)

| Fact | Detail | Source |
|---|---|---|
| Rebrand | INKA Entworks, AppSealing and PallyCon became **DoveRunner** on **17 March 2025**. AppSealing = mobile app security; PallyCon = content security / Multi-DRM. | [Certain] [press release](https://doverunner.com/press-release/inka-entworks-appsealing-and-pallycon-announce-rebranding-and-name-change-to-doverunner/) |
| Leadership | Founder and CEO James Ahn. | [Certain] same |
| HQ | Press release datelined San Jose, California; the engineering roots and Korean site are Seoul (INKA Entworks is a Korean company). | [Certain] for San Jose, [Likely] for Seoul engineering |
| Business 1: Mobile App Security | Protects Android and iOS apps from **tampering, decompiling, repackaging, rooting/jailbreak, debugging, emulators and cheating tools**. RASP (runtime application self-protection). Low-code / no-code integration. | [Certain] [AWS blog](https://aws.amazon.com/blogs/media/how-doverunner-multi-drm-cloud-integrates-with-aws-media-services) |
| Business 2: Content Security | **Multi-DRM** (Widevine, FairPlay, PlayReady, Huawei WisePlay, NCG), license service, packaging, **forensic watermarking**, anti-piracy. | [Certain] press release, [license service page](https://doverunner.com/content-security/license-service) |
| Cloud | "The license service is a cloud service **built on Amazon Web Services**", "multi-region architecture", "more than **99.95% availability**". Sold on AWS Marketplace; integrates with AWS Elemental MediaConvert and MediaPackage through **SPEKE** (a REST key-exchange API). | [Certain] license service page + AWS blog (vendor claims) |
| Customers | BFSI, gaming, fintech, OTT. Logos include Coupang, DAZN, VIU, Vodafone, Sportradar; Indian names such as Chaupal and Prasar Bharati. | [Certain] (logos only) |
| Ops signals | A public **status page** (status.doverunner.com) and a **Trust Center** (trustcenter.doverunner.com). | [Certain] footer links |

### How app sealing works in CI (this is the most relevant thing for a DevOps candidate)

[Certain] from [DoveRunner's CI/CD docs](https://docs.doverunner.com/mobile-app-security/android/cicd/how-to-integrate-with-cicd-pipeline/) and the [Jenkins page](https://docs.doverunner.com/mobile-app-security/android/cicd/jenkins-integration.md):

- Android customers download a CLI, **`sealing.jar`** (in `SealingTool.zip`), from the console.
- The CLI **uploads the APK or AAB to DoveRunner's servers, which seal it and send the sealed file back**. No console login is needed; a per-account **CLI auth key** (`-authkey`) authenticates it.
- There are **regional API endpoints**: Global/Tokyo `api.appsealing.com`, **India `in-api.appsealing.com`**, Indonesia `jakarta-api.appsealing.com`.
- Example (from their Jenkins page):

```bash
java -jar ${AS_JAR_PATH} -url ${AS_URL} -authkey ${AS_AUTH_KEY} \
  -srcapk ${AS_SRC_APK} -sealedapk ${AS_SEALED_APK} \
  -deploymode ${AS_DEPLOY_MODE} -sealing_preset_name ${AS_PRESET_NAME} \
  -app_signing ${AS_APP_SIGNING}
```

| Flag | Meaning |
|---|---|
| `java -jar <file>` | Run a Java program packaged as a JAR. `-jar` tells the JVM to read the `Main-Class` from the JAR's manifest. Needs a Java runtime on the CI agent. |
| `-url` | Which regional sealing API to call (Tokyo/global, India, Jakarta). Data residency and latency depend on it. |
| `-authkey` | The CLI key. **A secret**: in Jenkins it belongs in a Credentials entry, in GitLab a masked + protected variable, in GitHub Actions a repository/environment secret. Never in the Jenkinsfile. |
| `-srcapk` / `-sealedapk` | Input APK/AAB path and where to write the sealed output. |
| `-deploymode test\|release` | `test` adds a DoveRunner watermark (for QA builds); `release` does not. |
| `-sealing_preset_name` | A protection profile saved in the console (which checks to enable). A `-config <file>` variant reads all options from a file instead. |
| `-app_signing none\|appsealing_key\|registered_key` | Sealing changes the binary, so the original signature breaks and the app must be **re-signed**. `none` = you sign it afterwards yourself; `appsealing_key` = a test key (AAB stays unsigned); `registered_key` = a signing key registered in the console. |
| Others | `-service_type NATIVE_AOS\|HYBRID_AOS` with `-framework REACT_NATIVE\|IONIC\|CORDOVA` for hybrid apps. |

- The overview lists **Jenkins (Android), Fastlane (Android + iOS) and Azure (iOS)** integrations. iOS uses an SDK built into the Xcode project rather than the CLI. [Certain] [CI/CD overview](https://docs.doverunner.com/mobile-app-security/cicd)

**Why this matters to you:** it tells you what their platform looks like from the inside.

### What their infrastructure probably looks like (say "I assume")

| Piece | Inference | Tag |
|---|---|---|
| Sealing API behind `*-api.appsealing.com` | A public API (ALB/API Gateway/CloudFront) in front of a **job system**: upload to object storage (S3), queue the job (SQS or similar), **worker fleet** unpacks, injects protection, repacks, re-signs, writes the result back, client downloads. Classic async-worker pattern: queue depth drives autoscaling. | [Likely] |
| Regions | Tokyo (global), India and Jakarta endpoints exist, so at least 3 regional stacks. The India region is probably AWS **ap-south-1 (Mumbai)**, which fits an India team in Navi Mumbai. Korea itself is **ap-northeast-2 (Seoul)**. | [Certain] endpoints exist; [Guessing] which AWS regions |
| Multi-DRM license service | Very high-traffic, latency-sensitive (a license is requested every time a video starts). Multi-region, 99.95% claimed. Token-based auth, callback gateway. Needs caching, autoscaling, global routing (Route 53 latency/failover or Global Accelerator), and keys in **KMS/HSM**. | [Certain] multi-region + 99.95% claim; [Likely] the rest |
| Build systems | They ship SDKs for Android, iOS, Windows, web, smart TVs. So their own CI builds **multiple artifact types**: JARs/AARs, iOS frameworks (needs **macOS runners**), native C/C++ libraries, Docker images for backend services. | [Likely] |
| Security bar | A security company is judged on its own security: least privilege, secrets management, signed artifacts, audited access, vulnerability scanning, a Trust Center for customers' security reviews. | [Likely] |

**Use it in the interview like this:** "I read that your sealing CLI uploads the APK to regional endpoints, Tokyo, India and Jakarta, and gets back a sealed build. So I'd expect the backend is an upload → queue → worker pipeline per region. Is that roughly right, and is the India stack run from here?" That one question shows research, architecture thinking and interest. Then **stop and let them talk**.

---

## 2. The JD, line by line, and your evidence

The JD (from Uplers, 9 Dec): design, implement and maintain **automated build and deployment pipelines, cloud infrastructure, and application monitoring**; "technically rigorous", "work independently", "**communicate findings clearly**", "**consistently propose improvements**".

| JD line | What they will test | Your strongest true evidence | File |
|---|---|---|---|
| 3+ yrs DevOps/SRE/infra (header says 7-10) | Depth: do you own things or follow tickets? | Perfios Mar 2021 → One2N now; Koko = 3 EKS clusters, ~100 pods, on-call | this file §4 |
| CI/CD with Jenkins, **GitHub Actions**, GitLab CI or comparable | Pipeline design, stages, secrets, caching, rollbacks, writing a pipeline file | GitLab CI at Perfios; Jenkins at Koko → **Argo CD GitOps, deploy 10 → 2 min**; Jenkins RDS backup automation; SonarCloud gate | [02](02-cicd-pipelines.md) |
| Docker + Kubernetes in production | Dockerfile, image size, pod lifecycle, probes, HPA, troubleshooting | **Docker Swarm → EKS migration**; image size −30-40%; EKS upgrades; **EKS Auto Mode + NodeClass fix** | [03](03-docker.md), [04](04-kubernetes.md) |
| AWS, GCP or Azure | VPC, IAM, EKS, RDS, load balancers, multi-region | Terraform for EC2/RDS/R53/ELB/ASG/VPC; EKS cost −30% (gp3, Graviton, AZ co-location); SAA in preparation | [05](05-aws-cloud.md), [06](06-terraform.md) |
| Bash, Python **or Go** | Live scripting | Shell scripting (all roles), basic Python, Ansible 2 h → 20 min | [07](07-bash-scripting.md), [08](08-python-and-go.md) |
| Prometheus, Grafana **or ELK** | PromQL, alert design, metric types, logs pipeline | **Federated Prometheus** across EKS clusters; Grafana; **Blackbox Exporter on M-Pesa / Africa's Talking**; Nagios; ELK as trainee | [09](09-observability.md) |
| English for docs + communication | Clear explanations | Every answer in this pack is structured: context → action → number | [12](12-scenarios-and-behavioural.md) |
| (Implied) security mindset | It is a security company | Secrets Manager + K8s, IAM Identity Center, port hardening, SonarCloud | [10](10-devsecops-and-security.md) |

### Gaps: the honest wording (never claim these)

| Gap | Say this | Why it works |
|---|---|---|
| **GitHub Actions** | "I haven't run GitHub Actions in production. I've built pipelines in GitLab CI and Jenkins, and Actions is the same model: workflow = pipeline, job = job, step = script line, runner = agent, secrets and OIDC the same idea. I can write one now if you want." Then write the YAML in [02 §5](02-cicd-pipelines.md#5-github-actions-concept-transfer-from-gitlab-ci). | You show the mapping, then prove it on the spot |
| **Go** | "My scripting is Bash first, Python for anything bigger. I've read Go, not written production Go. I know why infra teams like it: one static binary, fast, good concurrency, and most of the cloud-native tools (Kubernetes, Terraform, Prometheus, Docker) are written in it." | True + shows you know the ecosystem |
| **GCP / Azure** | "AWS is where I've worked. The concepts map directly": then the table in [05 §8](05-aws-cloud.md#8-gcp-and-azure-the-concept-map-for-the-gap). | Breadth without lying |
| **Trivy / Snyk / Vault** | "I've used SonarCloud for static analysis and AWS Secrets Manager for secrets in EKS. Image scanning is the gate I'd add next; I've practised Trivy in a lab." (Only say "lab" if you actually run it before Thursday: [10 §4](10-devsecops-and-security.md#4-image-scanning-trivy-concept-and-lab).) | |
| **ELK** | "ELK was at my traineeship, for log visibility. In production I've used Prometheus and Grafana for metrics. I know the log pipeline: shipper → Elasticsearch/OpenSearch → Kibana." | Matches the resume exactly |
| **7-10 years** | Don't raise it. If asked: "6+ years total, 5.7 in DevOps/SRE roles. In that time I've owned production EKS end to end: migration, upgrades, observability, cost, incidents. I'd rather you judge me on that depth." | Matches the v2 resume line |

---

## 3. "Tell me about yourself" (90 seconds, say it out loud 5 times)

> "I'm a DevOps and SRE engineer with a little over six years of experience, mostly on AWS and Kubernetes.
>
> Right now I'm at **One2N** as SRE II. On my last project I built **EKS Auto Mode** clusters with pod subnets on a secondary VPC CIDR, deployed through **Argo CD**, and fixed a NodeClass conflict where Argo CD and Auto Mode kept overwriting each other. I also built FinOps dashboards on QuickSight and the Cost and Usage Report, and cut EKS cost by about **30%** with gp3, Graviton and keeping telemetry pods in one AZ.
>
> Before that, at **Koko Networks** for over two years, I migrated services from **Docker Swarm to EKS** with Terraform, moved deployments from Jenkins to **Argo CD**, which took deploy time from **10 minutes to 2**, and built **federated Prometheus** across our clusters, including Blackbox probes on the payment APIs we depended on, M-Pesa and Africa's Talking.
>
> I started at **Perfios**, building AWS infrastructure in Terraform, GitLab CI pipelines and Ansible automation that cut environment setup from two hours to twenty minutes.
>
> What draws me to DoveRunner is that the product *is* security, and your pipeline ships protection to other companies' apps, so reliability and supply-chain security aren't nice-to-haves. That's the kind of platform I want to own."

Why this order: current → previous → first, each with **one number**. It ends on *them*, which invites "why us" or a deep-dive question on something you named. Every noun in it is something you can defend for 10 minutes.

**Don'ts** (from your past interviews): don't say "basically I just…", don't apologise for gaps, don't list tools without a result, don't mention the bench.

---

## 4. "Why DoveRunner?" / "Why leave One2N?" / logistics

**Why DoveRunner (30 s):** "Three reasons. It's a **product** company, so I'd own infrastructure long-term instead of moving between client projects. The product is **security**, which raises the bar on everything DevOps does: secrets, artifact integrity, access. And it's **multi-region** across Korea, India and other regions, with a 99.95% claim on the license service, which is the scale of reliability work I want."

**Why leave (20 s):** "I want hands-on ownership of infrastructure in a product company. At a services company you hand over when the project ends." (Never say bench.)

**Seoul / travel:** "Yes, I'm open to travel to Seoul. I don't have a passport yet; I'd apply under Tatkaal straight away if it's needed." [Certain: your situation per tracker]

**Navi Mumbai on-site:** "Yes, I'm ready to relocate." **CTC:** current 18 LPA, expected 18 LPA, notice immediate (your decision, 9 Dec).

---

## 5. Questions to ask them (pick two; never zero)

1. "Is the India sealing endpoint run from an AWS region here, and does the India team own that stack end to end or share it with Seoul?"
2. "What does the deployment pipeline look like today for the backend services: Jenkins, GitHub Actions, GitOps? What would you want the person in this role to improve first?"
3. "How do you build and sign the iOS SDK: self-hosted Mac runners or a hosted service?"
4. "How is on-call split between Seoul and India? Time zones are 3.5 hours apart."
5. "The license service claims 99.95%. Do you track that as an SLO with error budgets, or as uptime from the status page?"

Seoul is UTC+9 and India is UTC+5:30, so Seoul is **3 hours 30 minutes ahead** [Certain]. Their 9 AM is your 5:30 AM; their 6 PM is your 2:30 PM. Expect early-morning overlap meetings.
