# 01 · DoveRunner, the role, and your pitch

![What DoveRunner sells and what its DevOps engineer keeps running](diagrams/dv-01-company-and-role.drawio.svg)

**Why read this first:** the first five minutes decide how the rest of the interview goes. A first technical round almost always starts with "Tell me about yourself" and "What do you know about us?". If you answer both with specific details, the interviewer starts asking about *your* projects, and you know those well. If your answers are general, they go back to their list of questions, which they know better than you.

How sure each fact is:
- **[Certain]** means it comes from DoveRunner's own website or documentation, with a link.
- **[Likely]** means it's a strong guess based on the facts.
- **[Guessing]** means I'm filling a gap. If you use it in the interview, start with "I assume".

---

## 1. Who DoveRunner is (what you can say in 60 seconds)

**The rebrand.** INKA Entworks, AppSealing and PallyCon became **DoveRunner** on **17 March 2025**. AppSealing was the mobile app security product. PallyCon was the content security and Multi-DRM product. [Certain] [press release](https://doverunner.com/press-release/inka-entworks-appsealing-and-pallycon-announce-rebranding-and-name-change-to-doverunner/)

**Leadership.** The founder and CEO is James Ahn. [Certain] (same press release)

**Location.** The press release is dated from San Jose, California. The company's roots and engineering are in Seoul, because INKA Entworks is a Korean company. [Certain] for San Jose, [Likely] for Seoul engineering.

**Product 1: Mobile App Security.** It protects Android and iOS apps against tampering, decompiling, repackaging, rooting and jailbreaking, debugging, emulators and cheating tools. This kind of protection inside a running app is called RASP (runtime application self-protection). Customers can add it with little or no coding. [Certain] [AWS blog](https://aws.amazon.com/blogs/media/how-doverunner-multi-drm-cloud-integrates-with-aws-media-services)

**Product 2: Content Security.** Multi-DRM, which means it supports several DRM systems: Widevine, FairPlay, PlayReady, Huawei WisePlay and NCG. It also includes a license service, packaging, forensic watermarking and anti-piracy tools. [Certain] press release and [license service page](https://doverunner.com/content-security/license-service)

**Cloud.** Their website says the license service is "built on Amazon Web Services", uses a "multi-region architecture", and has "more than 99.95% availability". It's sold on AWS Marketplace. It works with AWS Elemental MediaConvert and MediaPackage through SPEKE, which is a REST API for exchanging encryption keys. [Certain] (these are the company's own claims)

**Customers.** Banking and finance, gaming, fintech and video streaming. Their logos include Coupang, DAZN, VIU, Vodafone and Sportradar, and Indian names such as Chaupal and Prasar Bharati. [Certain] (logos only)

**Signs of how they run operations.** They have a public status page (status.doverunner.com) and a Trust Center (trustcenter.doverunner.com). [Certain] (links in the website footer)

### How app sealing works in a CI pipeline (the most useful part for a DevOps candidate)

[Certain] This comes from [DoveRunner's CI/CD docs](https://docs.doverunner.com/mobile-app-security/android/cicd/how-to-integrate-with-cicd-pipeline/) and their [Jenkins page](https://docs.doverunner.com/mobile-app-security/android/cicd/jenkins-integration.md).

- Android customers download a command-line tool, `sealing.jar` (inside `SealingTool.zip`), from the DoveRunner console.
- The tool uploads the APK or AAB to DoveRunner's servers. The servers add the protection ("seal" it) and send the sealed file back. The tool doesn't need a console login. Instead, it uses a CLI auth key (`-authkey`) for each account.
- There are regional API servers: Global/Tokyo `api.appsealing.com`, **India `in-api.appsealing.com`**, and Indonesia `jakarta-api.appsealing.com`.
- This is the example from their Jenkins page:

```bash
java -jar ${AS_JAR_PATH} -url ${AS_URL} -authkey ${AS_AUTH_KEY} \
  -srcapk ${AS_SRC_APK} -sealedapk ${AS_SEALED_APK} \
  -deploymode ${AS_DEPLOY_MODE} -sealing_preset_name ${AS_PRESET_NAME} \
  -app_signing ${AS_APP_SIGNING}
```

What each part means:

- `java -jar <file>` runs a Java program packaged as a JAR file. The `-jar` option tells Java to find the starting class in the JAR's manifest. The CI agent needs Java installed.
- `-url` chooses which regional sealing server to call (Tokyo/global, India or Jakarta). This decides where the customer's app is processed (data residency) and how fast it is.
- `-authkey` is the CLI key, and it's a **secret**. In Jenkins it belongs in a Credentials entry. In GitLab it should be a masked and protected variable. In GitHub Actions it should be a repository or environment secret. Never write it in the Jenkinsfile.
- `-srcapk` is the input APK or AAB. `-sealedapk` is where to save the sealed output.
- `-deploymode test` adds a DoveRunner watermark, for QA builds. `-deploymode release` doesn't.
- `-sealing_preset_name` picks a protection profile saved in the console, which says which checks to turn on. There is also a `-config <file>` option that reads all settings from a file.
- `-app_signing` handles re-signing. Sealing changes the app file, so the original signature no longer matches and the app must be signed again. `none` means you sign it yourself afterwards. `appsealing_key` uses a test key (and an AAB stays unsigned). `registered_key` uses a signing key you registered in the console.
- For hybrid apps there are more options: `-service_type NATIVE_AOS|HYBRID_AOS` with `-framework REACT_NATIVE|IONIC|CORDOVA`.

Their overview page lists integrations for Jenkins (Android), Fastlane (Android and iOS) and Azure (iOS). For iOS, an SDK is built into the Xcode project instead of using the CLI. [Certain] [CI/CD overview](https://docs.doverunner.com/mobile-app-security/cicd)

**Why this matters to you:** it shows you what their platform probably looks like from the inside.

### What their infrastructure probably looks like (say "I assume")

**The sealing API.** [Likely] Behind `*-api.appsealing.com` there is probably a public API (an ALB, API Gateway or CloudFront) in front of a job system. It would work like this: the client uploads the app to object storage (S3). A job goes into a queue (SQS or similar). A group of workers takes jobs from the queue, unpacks the app, adds the protection, repacks it, re-signs it and saves the result. Then the client downloads it. This is the classic "queue and workers" pattern, where the number of waiting jobs decides how many workers to run.

**Regions.** There are endpoints in Tokyo (global), India and Jakarta, so they run at least three regional stacks. [Certain] that the endpoints exist. [Guessing] which AWS Regions they use: India is probably ap-south-1 (Mumbai), which fits an India team in Navi Mumbai. Korea's AWS Region is ap-northeast-2 (Seoul).

**The Multi-DRM license service.** [Likely] It gets very high traffic and must be fast, because a license is requested every time a video starts. It's multi-region with a claimed 99.95% availability. [Certain for those two facts.] It probably uses token-based authentication and a callback gateway. It needs caching, autoscaling, global routing (Route 53 latency or failover routing, or Global Accelerator), and keys stored in KMS or an HSM.

**Their own build systems.** [Likely] They ship SDKs for Android, iOS, Windows, web and smart TVs. So their own CI must build many kinds of output: JAR and AAR files, iOS frameworks (which need macOS runners), native C/C++ libraries, and Docker images for backend services.

**The security bar.** [Likely] A security company is judged by its own security. Expect strict least privilege, careful secrets management, signed build artifacts, audited access, vulnerability scanning, and a Trust Center for customers' security reviews.

**How to use this in the interview:** say "I read that your sealing CLI uploads the APK to regional servers in Tokyo, India and Jakarta, and gets back a sealed build. So I'd expect the backend to be an upload, queue and worker pipeline in each region. Is that roughly right, and is the India stack run from here?" That one question shows research, architecture thinking and real interest. Then stop and let them talk.

---

## 2. The JD, line by line, and your evidence

The job description (from Uplers, 9 Dec) says you will design, build and maintain **automated build and deployment pipelines, cloud infrastructure and application monitoring**. It also asks for someone who is "technically rigorous", can "work independently", can "communicate findings clearly" and will "consistently propose improvements".

**"3+ years in DevOps, SRE or infrastructure" (the header says 7-10).**
They'll test whether you own things or just follow tickets. Your evidence: from Perfios (March 2021) to One2N now. At Koko you ran 3 EKS clusters with about 100 pods, and you were on call. See §4 below.

**"CI/CD with Jenkins, GitHub Actions, GitLab CI or similar."**
They'll test pipeline design: stages, secrets, caching, rollbacks, and writing a pipeline file. Your evidence: GitLab CI at Perfios. Jenkins at Koko, then Argo CD GitOps, which cut deploy time from 10 minutes to 2. Jenkins jobs for RDS backups. A SonarCloud quality gate. See [02](02-cicd-pipelines.md).

**"Docker and Kubernetes in production."**
They'll test Dockerfiles, image size, the pod lifecycle, probes, HPA and troubleshooting. Your evidence: the Docker Swarm to EKS migration, images 30-40% smaller, EKS upgrades, and EKS Auto Mode with the NodeClass fix. See [03](03-docker.md) and [04](04-kubernetes.md).

**"AWS, GCP or Azure."**
They'll test VPCs, IAM, EKS, RDS, load balancers and multi-region design. Your evidence: Terraform for EC2, RDS, Route 53, ELB, Auto Scaling groups and VPCs; EKS cost cut by 30% (gp3, Graviton, keeping traffic in one AZ); AWS SAA in preparation. See [05](05-aws-cloud.md) and [06](06-terraform.md).

**"Bash, Python or Go."**
Expect live scripting. Your evidence: shell scripting in every job, basic Python, and Ansible that cut setup from 2 hours to 20 minutes. See [07](07-bash-scripting.md) and [08](08-python-and-go.md).

**"Prometheus, Grafana or ELK."**
They'll test PromQL, alert design, metric types and the log pipeline. Your evidence: federated Prometheus across EKS clusters, Grafana, Blackbox Exporter on M-Pesa and Africa's Talking, Nagios, and ELK during your traineeship. See [09](09-observability.md).

**"Good English for documentation and communication."**
They'll judge how clearly you explain. Every answer in this pack follows the same shape: the situation, what you did, and a number. See [12](12-scenarios-and-behavioural.md).

**A security mindset (not written, but obvious for a security company).**
Your evidence: Secrets Manager with Kubernetes, IAM Identity Center, port hardening and SonarCloud. See [10](10-devsecops-and-security.md).

### Your gaps: what to say honestly (never claim these)

**GitHub Actions.** Say: "I haven't run GitHub Actions in production. I've built pipelines in GitLab CI and Jenkins, and Actions works the same way. A workflow is a pipeline, a job is a job, a step is a script line, and a runner is an agent. Secrets and OIDC are the same idea. I can write one now if you'd like." Then write the YAML from [02 §5](02-cicd-pipelines.md#5-github-actions-concept-transfer-from-gitlab-ci). This works because you show the mapping and then prove it on the spot. (If you really worked on Mixxi's GitHub Actions workflows, describe that instead.)

**Go.** Say: "I script in Bash first, and Python for anything bigger. I've read Go, but I haven't written production Go. I know why infrastructure teams like it: it builds one static binary, it's fast, it handles concurrency well, and most cloud-native tools, like Kubernetes, Terraform, Prometheus and Docker, are written in it." This is true and shows you know the ecosystem.

**GCP and Azure.** Say: "I've worked on AWS. The concepts map directly." Then use the table in [05 §8](05-aws-cloud.md#8-gcp-and-azure-the-concept-map-for-the-gap). This shows breadth without lying.

**Trivy, Snyk and Vault.** Say: "I've used SonarCloud for static analysis and AWS Secrets Manager for secrets in EKS. Image scanning is the next gate I'd add, and I've practised Trivy in a lab." Only say "lab" if you actually run it before Thursday ([10 §4](10-devsecops-and-security.md#4-image-scanning-trivy-concept-and-lab)).

**ELK.** Say: "I used ELK during my traineeship, to see application logs. In production I've used Prometheus and Grafana for metrics. I know the log pipeline: a log shipper sends logs to Elasticsearch or OpenSearch, and you search them in Kibana." This matches your resume exactly.

**7-10 years.** Don't bring it up yourself. If they ask, say: "I have 6+ years in total, 5.7 of them in DevOps and SRE roles. In that time I've owned production EKS from end to end: migration, upgrades, monitoring, cost and incidents. I'd rather you judge me on that depth." This matches your resume.

---

## 3. "Tell me about yourself" (90 seconds; say it out loud 5 times)

This is your own draft from 15 Dec, shortened to about 90 seconds.

> "I'm a DevOps and Site Reliability Engineer with a little over six years of experience, mainly on AWS, Kubernetes, automation and platform reliability.
>
> I'm currently an SRE II at One2N. On my recent project I built EKS Auto Mode clusters, set up pod subnets on a secondary VPC CIDR, and managed deployments through Argo CD. One problem I solved was a NodeClass conflict, where Argo CD and EKS Auto Mode kept overwriting the same resource. I also built cost dashboards with the AWS Cost and Usage Report and QuickSight. By moving to gp3 volumes, using Graviton instances and keeping telemetry workloads in one Availability Zone, we cut EKS cost by about 30 percent.
>
> Before that, I spent over two years at Koko Networks as an SRE. I migrated our applications from Docker Swarm to Amazon EKS using Terraform, and I moved deployments from Jenkins to Argo CD, which cut deploy time from 10 minutes to 2. I also set up federated Prometheus across our clusters, with Blackbox Exporter checks on our payment providers, M-Pesa and Africa's Talking.
>
> I started my career at Perfios, with Terraform, GitLab CI and Ansible. My Ansible automation cut environment setup from two hours to twenty minutes.
>
> DoveRunner interests me because the product itself is security. Reliability and a secure delivery pipeline are central to what you sell, and that's the kind of platform I want to own."

**Why this order works.** It goes from your current job back to your first, and each job has one number. It ends with DoveRunner, which invites "Why us?" or a deeper question about something you mentioned. Every term in it is something you can talk about for 10 minutes.

**What changed from your draft:** "I was involved in migrating" became "I migrated", because your resume says you did it. Three closing paragraphs became one, to save about 40 seconds.

**Don't:** say "basically I just…", apologise for gaps, list tools without a result, or mention the bench.

---

## 4. "Why DoveRunner?", "Why leave One2N?" and practical questions

**Why DoveRunner (30 seconds):** "Three reasons. First, it's a product company, so I'd own the infrastructure long term instead of moving between client projects. Second, the product is security, which raises the bar for everything DevOps does: secrets, the integrity of what we ship, and access control. Third, it runs in several regions, Korea, India and others, and claims 99.95% for the license service. That's the kind of reliability work I want to do."

**Why leave (20 seconds):** "I want hands-on ownership of infrastructure in a product company. At a services company, you hand over when the project ends." (Never say "bench".)

**Travel to Seoul:** "Yes, I'm open to travelling to Seoul. I don't have a passport yet, but I'd apply through Tatkaal straight away if it's needed." [Certain: your situation, from the tracker]

**On-site in Navi Mumbai:** "Yes, I'm ready to relocate."

**Salary and notice:** current 18 LPA, expected 18 LPA, notice period immediate (your decision on 9 Dec).

---

## 5. Questions to ask them (pick two; never ask zero)

1. "Is the India sealing endpoint run from an AWS Region here, and does the India team own that stack fully or share it with Seoul?"
2. "What does the deployment pipeline look like today for the backend services: Jenkins, GitHub Actions or GitOps? What would you want the person in this role to improve first?"
3. "How do you build and sign the iOS SDK: on your own Mac runners, or with a hosted service?"
4. "How is on-call split between Seoul and India, given the 3.5-hour time difference?"
5. "The license service claims 99.95%. Do you track that as an SLO with an error budget, or as uptime on the status page?"

**Time zones:** Seoul is UTC+9 and India is UTC+5:30, so Seoul is 3 hours 30 minutes ahead. [Certain] Their 9 AM is your 5:30 AM, and their 6 PM is your 2:30 PM. Expect early-morning meetings.
