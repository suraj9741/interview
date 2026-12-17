# 15 · Round 1 review (17 Dec 2026): rating, every question, model answers

**How this was made:** from the automatic transcript of the call (a .docx Suraj shared). The transcript is machine-made and full of mis-heard words ("Argo City", "SMS topic", "ecase"), so I judge **what** you said, not your pronunciation. Where I could not tell what the interviewer asked, I say so and mark my reading as [Guessing].

---

## 1. The honest result

**Rating: about 5 out of 10.** My guess is that it is roughly a 50/50 chance of a next round. [Guessing: I can't see the interviewer's face or scoring sheet.]

**The uncomfortable part first.** Three answers will hurt you more than the rest helped:

1. **Terraform ownership.** You said "I personally did not provision EKS with Terraform" and "only EC2 at Perfios". You also said your team ran `terraform plan` on laptops and Jenkins auto-applied, and you called it "not a safe process". Your resume lists Terraform as a core skill, so this sounded like the resume was bigger than the experience.
2. **Docker image size.** The interviewer said "that is not the answer". You described copying only the source code. You did not say **multi-stage build**, **slim/distroless base image** or **.dockerignore**, which are exactly the three things chapter 03 §3 prepared.
3. **Stories with new numbers.** Your cost and Argo CD stories used numbers that are not in any notes: "10 dev environments", "15 services", "10 EC2 instances down to 4-5 nodes", "Docker Hub", "AKS". If these are true, good. But they don't match "3 EKS clusters, 6-7 services each" from earlier, and an interviewer who compares them with your resume will notice. Pick one version and use it every time.

**What went well:**

- The **NodeClass conflict** story was clear and correct: IP exhaustion, new pod subnet, NodeClass named `default` clashing with Auto Mode, Argo CD and Auto Mode fighting, fix by renaming. This was your best answer.
- **Swarm to EKS migration**: inventory of limits and traffic, Helm charts, one service at a time, both running together, **Route 53 weighted routing**. Good method.
- **Security group vs NACL** and **/24 vs /20** were mostly right.
- **External Secrets Operator** and **GitOps self-heal** were right in concept.
- You were honest when you didn't know something. Keep that.

**The pattern (same as NiCE, AWS Admin, Kentik):** you know the topics, but the answers come out long, with many fillers ("like, miss like, means like"), and the key words come late or not at all. The fix is the same as before: lead with the **keyword in the first sentence**, then explain. For example: "Multi-stage builds, a slim base image and a .dockerignore. Let me explain each."

---

## 2. Every question, what you said, and a model answer

### Q1. Introduce yourself.

**What you said:** the right content (6 years, AWS, EKS Auto Mode, VPC, pod CIDR, Argo CD, Koko, Perfios Ansible), but it was hard to follow.

**Model answer (60 seconds):** "I'm a DevOps and Site Reliability Engineer with about six years of experience, mostly on AWS, Kubernetes and Terraform. At One2N I built EKS Auto Mode clusters for a GenAI video platform, including the VPC, a separate pod CIDR, and Argo CD for deployments. Before that, at Koko Networks, I ran production EKS, moved our deployments from Jenkins to Argo CD, which cut deploy time from 10 minutes to 2, and set up federated Prometheus with Blackbox probes on our payment providers. I started at Perfios, where I automated EC2 setup with Ansible and Terraform. I'm looking for a product company where I can own reliability end to end, and I can join immediately."

### Q2. Why are you leaving One2N?

**What you said:** consultancy, not many incoming projects, slow growth, want a product company.

**Model answer:** "One2N is a consultancy, and my last project ended, so there's no long-term product to own. I want to work on one product for a long time and own its reliability, like I did at Koko. DoveRunner is a product company with a security-critical platform, which is exactly that."
Avoid saying the company has no projects. It sounds negative.

### Q3. What AWS services do you use day to day?

**Model answer:** "EKS, EC2, VPC, ALB, Route 53, RDS, S3, IAM and IAM Identity Center, Secrets Manager, CloudWatch, and MSK on Mixxi. On the tooling side, Helm, Argo CD, Terraform, Prometheus and Grafana."
Say the list in one breath. Don't explain each one.

### Q4. The NodeClass conflict: what was it?

**What you said:** good. Keep this story exactly.

**Model answer (shorter):** "Pods were stuck Pending because the node subnet ran out of IPs. We added a secondary CIDR for pods and created a NodeClass that points to the pod subnets. But we named it `default`, which is the name of the NodeClass that EKS Auto Mode creates and manages itself. So Auto Mode kept resetting it, and Argo CD self-heal kept putting our version back. It was an endless loop. I renamed it to an environment-specific NodeClass and pointed the NodePools at it. The lesson: never let two controllers own the same object."

**Follow-up they asked: "What if you had just renamed it?"** That *was* the fix. Say: "Renaming is the fix. Once the names are different, Auto Mode owns `default` and Argo CD owns ours, so nothing fights."

### Q5. Deploy time 10 minutes to 2. What was slow before?

**What you said:** after merge, lint, test, build, push, then manual deploy to many environments, and Jenkins had only 4-6 executors, so environments queued.

**Model answer:** "Before, Jenkins did everything in one long pipeline: lint, tests, build, push, and then a deploy stage for each environment, one after another, because we had only a few executors and each deploy used kubectl from Jenkins. After the change, Jenkins only builds and pushes the image and commits the new tag to the GitOps repo. Argo CD notices the change and syncs each environment in parallel inside the cluster. Deploy time went from about 10 minutes to 2, Jenkins no longer needed cluster admin credentials, and rollback became a git revert."
Pick one number for environments and services and always use it.

### Q6. Cost reduction of 20-30% during migration. What was the bill before and after?

**What you said:** each dev environment had its own EC2 instance (under-used, 30-50% CPU), moved to namespaces on EKS so 10 instances became 4-5 nodes; smaller RDS from a trimmed snapshot; S3 lifecycle; one ALB with host-based routing instead of one per environment.

**This was a good answer in content.** The interviewer asked for the bill. If you don't remember the dollar figure, say so and give the levers:

**Model answer:** "I don't remember the exact bill, but the saving was about 20 to 30 percent, and it came from four things. First, each dev environment had its own EC2 instance running at 30 to 50 percent usage. We moved them into namespaces on one EKS cluster, so about ten instances became four or five nodes, with the autoscaler adding nodes only when needed. Second, every environment had a full-size RDS copy. We gave them a smaller database restored from a trimmed snapshot. Third, S3 lifecycle rules. Fourth, one ALB with host-based routing instead of one load balancer per environment."

### Q7. Perfios: Ansible hardening. Why not user data or a golden AMI?

**What you said:** each team had different requirements, so one image didn't fit.

**Model answer:** "We considered both. User data runs once at boot and is hard to re-run or test, and a single golden AMI didn't fit because every team needed different packages. So we used Ansible: one common role for the base and hardening, and a role per team on top. The better design today would be both: Packer and Ansible build a hardened golden AMI with the common part, and user data or Ansible adds only the team-specific part. That gives fast launches and still allows differences."

### Q8. Who patches and updates those EC2 instances?

**What you said:** a senior team did it at Perfios; at Koko you worked on Docker and Kubernetes.

**Model answer:** "At Perfios a central team owned patching. The way I'd do it is AWS Systems Manager Patch Manager with maintenance windows and patch baselines, or rebuilding the AMI regularly and replacing instances. On Kubernetes we patch by replacing nodes, not by logging in."

### Q9. How do you extend a filesystem on EC2?

**What you said:** increase the EBS size, find the partition with lsblk, use a resize command. Mostly right, but missing the exact commands.

**Model answer:**

1. Modify the EBS volume to the bigger size in the console or with `aws ec2 modify-volume`. There is no downtime.
2. On the instance, run `lsblk` to see the disk and partition.
3. Grow the partition: `sudo growpart /dev/nvme0n1 1`.
4. Grow the filesystem: `sudo resize2fs /dev/nvme0n1p1` for ext4, or `sudo xfs_growfs -d /` for xfs. Check the type with `df -hT`.
5. Confirm with `df -h`.

Extra points: you can only grow an EBS volume, never shrink it, and you must wait about 6 hours before modifying the same volume again. [Certain]

### Q10. How do you do a rolling update without downtime? (on EC2)

**What happened:** you asked whether they meant Kubernetes or Ansible, and the answer was unclear. [Guessing: they meant EC2 with an Auto Scaling group.]

**Model answer:** "On EC2 with an Auto Scaling group behind an ALB, I create a new launch template version with the new AMI and start an **instance refresh**, with minimum healthy percentage at, say, 90 percent. The ASG replaces a few instances at a time. New instances must pass the ALB health check before old ones are removed, and the ALB's deregistration delay lets old instances finish their requests. With Ansible, you'd use `serial` so it updates a few hosts at a time, and remove each host from the load balancer before updating it. On Kubernetes, it's a RollingUpdate with maxUnavailable 0, readiness probes and a PodDisruptionBudget."

### Q11. Security groups vs NACLs.

**What you said:** mostly right. One mistake: you said security groups only allow inbound traffic. Security groups have **outbound rules too**. They just can't **deny**.

**Model answer:** "A security group is attached to an instance or network interface. It is stateful, so return traffic is allowed automatically. It only has allow rules, for both inbound and outbound, and it can reference other security groups. A NACL is attached to a subnet. It is stateless, so you must allow return traffic on the ephemeral ports 1024 to 65535. It has allow and deny rules, checked in number order, and works only with IP ranges. I use NACLs for things like blocking a bad IP range for a whole subnet."

### Q12. Why did you use /20 instead of /24?

**Model answer:** "A /24 has 256 addresses, and AWS reserves 5, so 251 usable. With the VPC CNI every pod uses a VPC IP, so a /24 fills up quickly and pods go Pending. A /20 gives 4,096 addresses. We also put pods on a separate secondary CIDR so nodes and pods don't compete for the same addresses. Because pods have real VPC IPs, the ALB can send traffic straight to pod IPs with target type `ip`."

### Q13. RDS backups with Jenkins: why not just RDS automated backups?

**What you said:** "We are just taking a snapshot, nothing extra." This sounded like the work wasn't needed.

**Model answer:** "We used both. Automated backups give point-in-time restore, but retention is at most 35 days and they are tied to the instance. The Jenkins job took **manual snapshots** before every release and on a schedule. Manual snapshots are kept until you delete them, survive if the instance is deleted, and can be copied to another region or account for DR. The job also tagged them and cleaned up old ones. Today I'd do the same with AWS Backup plans, and I'd regularly test a restore, because a backup you never restored is not proven."
[Certain about the 35-day limit and manual snapshot behaviour. Only claim region copy if you did it.]

### Q14. A private EC2 instance can't reach the internet. How do you check, and in what order?

**What you said:** security group, NACL, route table, NAT gateway. You then explained that the order depends on whether it worked before. That reasoning was actually good.

**Model answer:** "I follow the path of the packet. First the route table of the private subnet: is there `0.0.0.0/0` pointing to a NAT gateway? Then the NAT gateway: is it in a **public** subnet, is it available, and does that public subnet route to the internet gateway? Then the security group outbound rules, then the NACLs in both directions including ephemeral ports, then DNS. To prove it, I use VPC Reachability Analyzer and VPC Flow Logs. If it worked yesterday and stopped today, I start with CloudTrail to see what changed."
Lead with the route table and NAT, because that is the most common cause and the one interviewers expect first.

### Q15. What is EKS Auto Mode?

**Model answer:** "In normal EKS, AWS runs the control plane and you run the nodes and the core add-ons. In Auto Mode, AWS also manages the nodes, using Karpenter-based scaling, plus the VPC CNI, load balancer controller, storage driver and node OS patching. You still decide the NodePools and NodeClasses, but AWS launches, patches and replaces the nodes."

### Q16. How did you migrate from Docker Swarm to EKS?

**What you said:** good. Inventory, Helm charts, one service at a time, Route 53 weighted records.

**Model answer:** add the result at the end. "We listed every service with its ports, limits, volumes and how traffic flowed. We wrote a Helm chart for each and tested it in dev. Then we moved services one at a time, with both platforms running, and used Route 53 weighted records to shift traffic slowly, for example 10, 50, then 100 percent, with rollback by changing the weight back. When all traffic was on EKS and stable, we shut Swarm down."

### Q17. How do you upgrade EKS?

**What you said:** control plane, then add-ons, then nodes. But you said "AWS allows you to upgrade three minor versions". That is wrong.

**Correct facts:** [Certain]

- The **control plane** upgrades **one minor version at a time** (1.30 to 1.31, then 1.31 to 1.32).
- **Nodes can lag** behind the control plane by up to **3 minor versions** (Kubernetes version skew policy, from 1.28). That is the "three" you remembered.

**Model answer:** "First I check for deprecated APIs and read the release notes. Then, in dev first: upgrade the control plane one minor version, upgrade the add-ons (VPC CNI, CoreDNS, kube-proxy, EBS CSI), then roll the nodes, draining a few at a time with PodDisruptionBudgets in place. Then stage, then prod. Nodes can run up to three minor versions behind the control plane, but I don't leave them behind for long."

### Q18. How do pods get AWS permissions?

**What you said:** "service account policies attached to the pod." Close, but say the names.

**Model answer:** "With IRSA or EKS Pod Identity. I create an IAM role with a least-privilege policy and link it to the pod's Kubernetes service account. The AWS SDK in the pod picks up temporary credentials automatically. No access keys, and each service only gets its own permissions. On Mixxi we used Pod Identity."

### Q19. How did you integrate Secrets Manager with Kubernetes?

**What you said:** External Secrets Operator pulling every 5 minutes, then pods must restart; you didn't remember how the restart was triggered.

**Model answer:** "We used External Secrets Operator. An `ExternalSecret` resource points to the secret in Secrets Manager with a refresh interval, and the operator creates and updates a normal Kubernetes Secret. The operator uses IRSA or Pod Identity to read Secrets Manager. Environment variables don't change in a running pod, so to pick up a rotated secret we restart the pods, usually with a tool like **Stakater Reloader**, which watches the Secret and does a rolling restart."
Only name Reloader as yours if you used it. Otherwise say "a tool like Reloader".

### Q20. How do you make a Docker image smaller?

**This was the miss.** Say the keywords first.

**Model answer:** "Three main things. First, **multi-stage builds**: build in a big image with compilers, then copy only the result into a small runtime image. Second, a **small base image**, like python-slim or distroless instead of the full image. Third, a **.dockerignore**, so .git, tests and local files never get into the build. Also: put the dependency install before copying the source code so the layer cache works, combine RUN commands and delete package caches in the same layer, and don't install dev dependencies. At Koko that cut image size by 30 to 40 percent." (Chapter 03 §2-3.)

### Q21. What is the Terraform state file?

**What you said:** right in concept.

**Model answer:** "The state file is Terraform's record of which real resources belong to which resources in the code, with their IDs and attributes. Terraform compares code, state and the real cloud to make a plan. It can contain secrets in plain text, so it goes in a remote backend: an S3 bucket with encryption, versioning and tight access, plus locking, which is `use_lockfile` from Terraform 1.10 or a DynamoDB table in older setups. Nobody edits it by hand. For changes we use `terraform state mv`, `rm` or `import`."

### Q22. What is a module, and how was your Terraform structured?

**Model answer:** "A module is a reusable folder of Terraform code with input variables and outputs, for example a VPC module that takes a CIDR and the number of AZs and outputs the subnet IDs. Our layout had a `modules/` folder for vpc, eks and rds, and an `envs/` folder with dev, stage and prod, each calling the modules with its own values and its own state file. Modules are versioned, so prod can stay on a tested version."
Do **not** say "I personally didn't provision EKS with Terraform" unless asked directly. If asked directly, say what you **did** do: "I worked on the VPC, subnets and node configuration in our Terraform, and reviewed plans for the EKS module." Only say what is true.

### Q23. How do you keep secrets out of Terraform code and state?

**What you said:** random_password, state encrypted in S3, tfvars in GitHub. Putting tfvars with secrets in GitHub is a red flag.

**Model answer:** "In the code, I never hard-code secrets or commit tfvars files with secrets. Sensitive inputs come from the pipeline's secret store or environment variables, and are marked `sensitive = true`. For RDS, I use `manage_master_user_password = true`, so RDS creates the password in Secrets Manager and it never enters the Terraform state. For other secrets, I create only the empty secret in Terraform and set the value outside it. Newer Terraform versions also have ephemeral values and write-only arguments that are never saved in state. And the state itself is encrypted in S3 with access limited to the pipeline role." [Certain about manage_master_user_password. Ephemeral resources arrived in Terraform 1.10 and write-only arguments in 1.11.]

### Q24. How should Terraform run in a pipeline: auto-approve or manual?

**What you said:** the right process (plan with -out, then apply the same file), then said your team planned locally and Jenkins auto-applied, "not safe". Honest, but say what you would change.

**Model answer:** "On every pull request, CI runs `fmt`, `validate`, a security scan and `terraform plan -out=tfplan`, and posts the plan in the PR. After review and merge, the pipeline applies **that saved plan** with a manual approval for prod. Dev can auto-apply. Credentials come from OIDC, not stored keys. At Koko we did part of this by hand, and this is what I'd fix first."

### Q25. Bitbucket Pipelines: where is the config, and where are secrets stored?

**Model answer:** "The pipeline is defined in `bitbucket-pipelines.yml` in the repository root. Each step runs in a Docker image that you choose. Secrets go in **Repository variables** or **Deployment variables** (per environment) in the repository settings, marked **Secured** so they are hidden in logs. At Koko the repo was on Bitbucket, but Jenkins ran the pipelines, triggered by a webhook."

### Q26. What is GitOps, and how does Argo CD work?

**What you said:** right. Argo CD keeps the cluster matching Git, with auto-sync and self-heal.

**Model answer:** "In GitOps, Git is the source of truth for what runs in the cluster. Argo CD runs inside the cluster, compares the manifests in Git with the live state, and syncs any difference. With auto-sync, prune and self-heal, a manual change with kubectl is reverted, and deleting something in Git deletes it in the cluster. Deploying means changing Git, so every change has a review and a history."

### Q27. How does rollback work in Argo CD?

**Model answer:** "The normal way is `git revert` of the commit that changed the image tag. Argo CD syncs back to the old version, and Git history shows the rollback. Argo CD also has a rollback button and `argocd app rollback`, but it only works when auto-sync is off, because otherwise Argo CD would sync forward again. For automatic rollback on bad metrics, I'd use Argo Rollouts with analysis."

### Q28. Jenkins to Argo CD: how was the "one-click deployment" done?

**What you said:** Jenkins builds and pushes, then a downstream job you run by hand commits the new tag to the Git repo, and Argo CD syncs.

**Model answer:** "CI stayed in Jenkins: lint, tests, build, push the image. Then a downstream Jenkins job, triggered with one click for each environment, updated the image tag in that environment's values file in the GitOps repo and committed it. Argo CD saw the commit and deployed it. Promotion to stage and prod used the **same image**, just a new tag commit in the next environment."

### Q29. "If the controller disk dies, how do you recover it and prevent it?"

**What happened:** the question was unclear in the transcript, and you answered about SNS alerts. [Guessing: they asked about the **Jenkins controller** disk.]

**Model answer:** "To recover, I launch a new controller and restore `JENKINS_HOME` from the latest EBS snapshot or backup. To prevent it: put `JENKINS_HOME` on its own EBS volume with daily snapshots through AWS Backup or Data Lifecycle Manager, keep all pipelines as Jenkinsfiles in Git, keep the Jenkins configuration as code with JCasC and a plugin list, and run builds on agents, not on the controller. Then a lost controller is rebuilt in minutes, not days."
**If you don't understand a question, ask once:** "Do you mean the Jenkins controller?" That is better than answering a different question.

### Q30. SNS and SQS.

**What you said:** SNS topic with an email subscription for alarms; SQS producer and consumer, visibility timeout, delay, polling.

**Model answer:** "SNS is publish and subscribe: one message goes to every subscriber at once, like email, Lambda, or SQS queues. SQS is a queue: producers send messages and consumers pull them, and each message is processed by one consumer. The important SQS settings are the **visibility timeout** (how long a message is hidden while a consumer works on it, 30 seconds by default), **long polling** (wait up to 20 seconds for messages, which is cheaper), **delay queues**, retention (4 days by default, up to 14), and a **dead-letter queue** for messages that fail too many times. A common pattern is **fan-out**: SNS sends one event to several SQS queues so different services process it independently." (Chapter 14 §3.)

### Q31. Do you have questions for us?

**What you said:** you asked for feedback, then summarised your research on DoveRunner.

**Model answer:** ask about the job, not your result. For example: "What does the DevOps team own today, and what's the biggest infrastructure problem you want this person to solve in the first six months?" and "How is the Korea team split from the India team: same platform, or different products?" Then, if they ask what you know: "DoveRunner protects mobile apps with app sealing, and protects video with a multi-DRM license service that integrates with AWS Elemental media services. Because the license service is in the path of every video play, its availability and latency matter a lot."

---

## 3. What to practise before the next round

1. **One fixed version of each story.** Write down, once, the numbers for Koko (clusters, services, environments, registry) and say only those.
2. **Docker image size** answer, out loud, 5 times, starting with "multi-stage".
3. **Terraform**: state, modules, layout, secrets, pipeline. Practise saying what you *did* without volunteering what you didn't.
4. **Keyword first, then explanation** for every answer.
5. When a question is unclear, **ask one clarifying question** instead of guessing.
