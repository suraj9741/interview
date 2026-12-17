# 15 · Round 1 review (17 Dec 2026): rating, your answers, model answers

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

## 2. Every question: rating, your answer, and the model answer

**How to read this section.** For each question you get three things:

- **Rating:** how well your answer would score with an interviewer, out of 10.
- **Your answer:** what you said, cleaned up from the machine transcript. I removed fillers ("like", "miss like", "means like") and fixed mis-heard words, but kept your content.
- **Model answer:** what a strong answer sounds like. Say it out loud.

| Rating | Questions |
|---|---|
| 8-9 | Q4 NodeClass, Q16 Swarm to EKS, Q26 GitOps |
| 6-7 | Q1, Q2, Q3, Q5, Q6, Q11, Q12, Q14, Q15, Q19, Q21, Q22, Q28, Q30 |
| 4-5 | Q7, Q8, Q9, Q17, Q18, Q24, Q25, Q27 |
| 1-3 | Q10, Q13, Q20, Q23, Q29, Q31 |

**Average across all 31: about 5.5 out of 10.**

---

### Q1. Introduce yourself.

**Rating: 6/10.** The content was right, but it was hard to follow and had no numbers.

**Your answer:** "I have about 6 years of experience in DevOps and SRE. I mainly worked on AWS, EKS and Terraform. Currently I'm an SRE II at One2N. There I deployed EKS Auto Mode in multiple clusters, created the VPCs and subnets, created a separate CIDR range for pods, and handled deployments with Argo CD. Before that I was at Koko Networks, where I mainly worked on self-managed Kubernetes. At the start of my career I was at Perfios, where I provisioned EC2 instances with Terraform and hardened them with Ansible, which reduced the time to prepare instances."

**Model answer (60 seconds):** "I'm a DevOps and Site Reliability Engineer with about six years of experience, mostly on AWS, Kubernetes and Terraform. At One2N I built EKS Auto Mode clusters for a GenAI video platform, including the VPC, a separate pod CIDR, and Argo CD for deployments. Before that, at Koko Networks, I ran production EKS, moved our deployments from Jenkins to Argo CD, which cut deploy time from 10 minutes to 2, and set up federated Prometheus with Blackbox probes on our payment providers. I started at Perfios, where I automated EC2 setup with Ansible and Terraform. I'm looking for a product company where I can own reliability end to end, and I can join immediately."

**Note:** you said "self-managed Kubernetes" for Koko. Your notes say EKS. Use one word every time.

---

### Q2. Why are you leaving One2N? (with notice period and clients)

**Rating: 6/10.** Honest, but it sounded negative about the company.

**Your answer:** "I have already resigned and can join immediately; my last working day was 13 November. At One2N my clients were Mixxi, a GenAI video and image platform that generates videos for Instagram from prompts, and DQ Pro, which checks databases and creates data-quality reports for customers. The team was two or three people; at Koko it was five or six. One2N is a consultancy, there are not many incoming projects and growth is slow, so I'm looking for a product-based company. Koko was also a product startup."

**Model answer:** "One2N is a consultancy, and my last project ended, so there's no long-term product to own. I want to work on one product for a long time and own its reliability, like I did at Koko. DoveRunner is a product company with a security-critical platform, which is exactly that. I'm available to join immediately."

Avoid "there are no projects" or "growth is slow". Say what you **want**, not what is wrong with them.

---

### Q3. Which AWS services do you use day to day?

**Rating: 6/10.** Right list, but short and mixed with tools.

**Your answer:** "Managed Kafka, Helm charts, Argo CD for deployments, and Grafana and Prometheus for monitoring."

**Model answer:** "EKS, EC2, VPC, ALB, Route 53, RDS, S3, IAM and IAM Identity Center, Secrets Manager, CloudWatch, and MSK for Kafka on Mixxi. Around them I use Helm, Argo CD, Terraform, Prometheus and Grafana."

---

### Q4. The NodeClass conflict: what was it?

**Rating: 8/10.** Your best answer. Clear cause, clear fix.

**Your answer:** "When we deployed pods, we exhausted the IPs in the subnet, so pods stayed Pending with an IP-exhausted error. We created a new subnet CIDR for pods and a NodeClass for it, but we used the name `default`. EKS Auto Mode already creates a NodeClass called `default`. Argo CD kept updating it with our code from Git, and Auto Mode kept reverting it, so it became an endless loop. We created a NodeClass with a different name, pointed the NodePool at it, and then pods ran in the separate pod subnet."

**Follow-up: "What if you had just renamed it?"** You repeated the cause. The correct short answer is: "Renaming *is* the fix. Once the names are different, Auto Mode owns `default` and Argo CD owns ours, so nothing fights."

**Model answer:** "Pods were stuck Pending because the node subnet ran out of IPs. We added a secondary CIDR for pods and created a NodeClass that points to the pod subnets. But we named it `default`, which is the NodeClass that EKS Auto Mode creates and manages itself. So Auto Mode kept resetting it, and Argo CD self-heal kept putting our version back. It was an endless loop. I renamed it to an environment-specific NodeClass and pointed the NodePools at it. The lesson: never let two controllers own the same object."

---

### Q5. Deploy time from 10 minutes to 2. What was slow before?

**Rating: 6/10.** The reason was right (sequential deploys, few Jenkins executors), but the story was long and the numbers were new.

**Your answer:** "After merging to main, lint and tests ran, then the build, then the image was pushed to Docker Hub. Then we had to deploy manually to about 10 environments, because around 15 services were there and each team had its own environment, as 10 namespaces in the cluster. Jenkins had only 4 to 6 executors, so environments waited for each other. With Argo CD we only push the image and commit the new tag to Git, and Argo CD syncs all environments in parallel. Stage and prod get the same image by committing the tag."

**Model answer:** "Before, Jenkins did everything in one long pipeline: lint, tests, build, push, and then a deploy stage for each environment, one after another, because we had only a few executors and each deploy used kubectl from Jenkins. After the change, Jenkins only builds and pushes the image and commits the new tag to the GitOps repo. Argo CD notices the change and syncs each environment in parallel inside the cluster. Deploy time went from about 10 minutes to 2, Jenkins no longer needed cluster admin credentials, and rollback became a git revert."

**Note:** "10 environments, 15 services, Docker Hub" are new numbers. Your notes say "3 clusters, 6-7 services each". Decide which is true and use only that.

---

### Q6. You cut infrastructure cost by 20-30% during the migration. What was the bill before and after?

**Rating: 7/10.** Good content with real levers, but you didn't answer "what was the bill".

**Your answer:** "Each dev environment got its own EC2 instance, from 2xlarge up to bigger sizes, and they were used only 30 to 50 percent. When we moved them to EKS, about 10 EC2 instances came down to 4 or 5 nodes, because everything ran as namespaces and the autoscaler added nodes only when needed. Each environment also had its own RDS of about 500 GB; we created a smaller test database, took a snapshot, and teams created RDS from that snapshot. We added S3 lifecycle policies. And instead of one ALB per environment, we used one ALB with host-based routing and a different hostname per environment."

**Model answer:** "I don't remember the exact bill, but the saving was about 20 to 30 percent, and it came from four things. First, each dev environment had its own EC2 instance running at 30 to 50 percent usage. We moved them into namespaces on one EKS cluster, so about ten instances became four or five nodes, with the autoscaler adding nodes only when needed. Second, every environment had a full-size RDS copy. We gave them a smaller database restored from a trimmed snapshot. Third, S3 lifecycle rules. Fourth, one ALB with host-based routing instead of one load balancer per environment."

---

### Q7. Perfios: you used Ansible to prepare instances. Why not user data or a golden AMI?

**Rating: 5/10.** The reason (every team was different) is valid, but you didn't show you understood the trade-off.

**Your answer:** "Before, we launched instances by hand, logged in, updated the instance, and installed Java, SQL packages and so on, then gave them to developers. That took a long time, so we created Ansible playbooks to harden and set up the instance. User data would work, and we also thought about a golden AMI, but each team, like the medical team, came with different requirements, so one image didn't fit."

**Model answer:** "We considered both. User data runs once at boot and is hard to re-run or test, and a single golden AMI didn't fit because every team needed different packages. So we used Ansible: one common role for the base and hardening, and a role per team on top. The better design today would be both: Packer and Ansible build a hardened golden AMI with the common part, and user data or Ansible adds only the team-specific part. That gives fast launches and still allows differences."

---

### Q8. Who manages and patches those EC2 instances?

**Rating: 4/10.** You said another team did it, and gave no method.

**Your answer:** "At Perfios we managed EC2, but a senior team handled patching and decided which AMI to use and how to harden it. At Koko we worked directly on Docker and Kubernetes, so I didn't get much chance to work on EC2."

**Model answer:** "At Perfios a central team owned patching. The way I'd do it is AWS Systems Manager Patch Manager with patch baselines and maintenance windows, or rebuilding the AMI regularly and replacing instances. On Kubernetes we patch by replacing nodes, not by logging in to them."

---

### Q9. How do you extend a filesystem on EC2?

**Rating: 5/10.** Right idea, but no exact commands, and "the resize command" is not a command name.

**Your answer:** "I have worked on that. When the EBS volume is full, we increase the volume size. Then inside the instance we find the partition with `lsblk`, and use the resize command to increase the partition size. Nothing else is needed after that."

**Model answer:**

1. Modify the EBS volume to the bigger size in the console or with `aws ec2 modify-volume`. There is no downtime.
2. On the instance, run `lsblk` to see the disk and the partition.
3. Grow the partition: `sudo growpart /dev/nvme0n1 1`.
4. Grow the filesystem: `sudo resize2fs /dev/nvme0n1p1` for ext4, or `sudo xfs_growfs -d /` for xfs. Check the type first with `df -hT`.
5. Confirm with `df -h`.

Extra points: an EBS volume can only grow, never shrink, and you must wait about 6 hours before modifying the same volume again. [Certain]

---

### Q10. How do you do a rolling update without downtime?

**Rating: 2/10.** You asked whether they meant Kubernetes or Ansible, and then no answer came through in the transcript. [Guessing: they meant EC2.]

**Your answer:** "How do we do a rolling update, in EC2 with Ansible, or on Kubernetes? Are you asking about EC2?" (No answer followed.)

**Model answer:** "On EC2 with an Auto Scaling group behind an ALB, I create a new launch template version with the new AMI and start an **instance refresh**, with minimum healthy percentage at, say, 90 percent. The ASG replaces a few instances at a time. New instances must pass the ALB health check before old ones are removed, and the ALB's deregistration delay lets old instances finish their requests. With Ansible, I'd use `serial` so it updates a few hosts at a time, and take each host out of the load balancer before updating it. On Kubernetes, it's a RollingUpdate with maxUnavailable 0, readiness probes and a PodDisruptionBudget."

**Tip:** asking which platform is good. But then answer for **both** quickly instead of waiting.

---

### Q11. Security groups vs NACLs.

**Rating: 7/10.** Mostly right. One mistake: security groups have outbound rules too.

**Your answer:** "A security group is stateful and a NACL is stateless. In a security group we can only allow traffic, inbound. In a NACL we can also deny traffic from a particular IP or CIDR range, and for outgoing traffic we must add rules too. A NACL is attached at the subnet level and a security group at the instance level. A security group can reference another security group, but a NACL allows only IPs."

**Model answer:** "A security group is attached to an instance or network interface. It is stateful, so return traffic is allowed automatically. It has only allow rules, for both inbound and outbound, and it can reference other security groups. A NACL is attached to a subnet. It is stateless, so you must allow return traffic on the ephemeral ports 1024 to 65535. It has allow and deny rules, checked in number order, and works only with IP ranges. I use NACLs for things like blocking a bad IP range for a whole subnet."

---

### Q12. Why did you use /20 instead of /24?

**Rating: 7/10.** Right reason. "2550056 IPs" came out garbled; say the numbers cleanly.

**Your answer:** "When we provisioned the VPC subnets we used /24, which gives a small range, and when we added nodes and pods the IPs were exhausted. So we used /20, which gives many more IPs than the 256 of a /24. Because pods get IPs, we can also add pod IPs directly as load balancer targets."

**Model answer:** "A /24 has 256 addresses, and AWS reserves 5, so 251 usable. With the VPC CNI every pod uses a VPC IP, so a /24 fills up quickly and pods go Pending. A /20 gives 4,096 addresses. We also put pods on a separate secondary CIDR so nodes and pods don't compete for the same addresses. Because pods have real VPC IPs, the ALB can send traffic straight to pod IPs with target type `ip`."

---

### Q13. Your resume says you automated RDS backups with Jenkins. Why not just use RDS automated backups?

**Rating: 3/10.** Your answer made the work sound unnecessary.

**Your answer:** "We are taking a snapshot of the current RDS. That's the only thing we're doing. We are not doing anything extra there."

**Model answer:** "We used both. Automated backups give point-in-time restore, but retention is at most 35 days and they are tied to the instance. The Jenkins job took **manual snapshots** before every release and on a schedule. Manual snapshots are kept until you delete them, survive if the instance is deleted, and can be copied to another region or account for DR. The job also tagged them and cleaned up old ones. Today I'd do the same with AWS Backup plans, and I'd regularly test a restore, because a backup you never restored is not proven."
[Certain about the 35-day limit and how manual snapshots behave. Only claim the cross-region copy if you did it.]

---

### Q14. A private EC2 instance can't reach the internet. How do you check it, and in what order?

**Rating: 6/10.** All the right checks. Your "it depends whether it worked before" reasoning was good, but you started with ping and the security group instead of the route table.

**Your answer:** "First I log in to the instance and ping to see if it reaches the internet. Then I check the security group outbound rules, because that's the easiest. Then the NACL outbound rules. Then the private route table: for internet access we need a NAT gateway, so I check if the route to the NAT gateway is there. If not, I add a NAT gateway in the public subnet and a `0.0.0.0/0` route to it in the private subnet's route table. **When pushed on order:** if the private subnet worked before and stopped, I go security group, NACL, then NAT, because something changed at the top. If it's a new subnet, I go NAT first, then NACL, then security group, because someone probably forgot the route."

**Model answer:** "I follow the path of the packet. First the route table of the private subnet: is there `0.0.0.0/0` pointing to a NAT gateway? Then the NAT gateway: is it in a **public** subnet, is it available, and does that public subnet route to the internet gateway? Then the security group outbound rules, then the NACLs in both directions including ephemeral ports, then DNS. To prove it, I use VPC Reachability Analyzer and VPC Flow Logs. If it worked yesterday and stopped today, I start with CloudTrail to see what changed."

**Note:** ping uses ICMP, which is often blocked even when HTTPS works. Use `curl -I https://aws.amazon.com` instead.

---

### Q15. What is EKS Auto Mode?

**Rating: 6/10.** Right idea, but you said "AWS manages everything", which is too broad.

**Your answer:** "In Auto Mode, AWS manages everything for you: the EKS control plane and all the nodes. You just deploy your pods and applications, and AWS handles the upgrades."

**Model answer:** "In normal EKS, AWS runs the control plane and you run the nodes and the core add-ons. In Auto Mode, AWS also manages the nodes, using Karpenter-based scaling, plus the VPC CNI, the load balancer controller, the storage driver and node OS patching. You still decide the NodePools and NodeClasses, and you still trigger the cluster version upgrade, but AWS launches, patches and replaces the nodes."

---

### Q16. How did you migrate from Docker Swarm to EKS?

**Rating: 8/10.** A clear method. Only the result was missing.

**Your answer:** "We had 10 to 15 microservices deployed on one EC2 instance with Docker stack and compose files. First we checked how the traffic flowed and the CPU and memory limits of each container, and made a list. Then we created Helm charts and decided for each service whether it needed a Deployment, StatefulSet or DaemonSet, a PVC, and internal communication. We made a roadmap and moved services one by one. During the move both Docker and EKS were running, and we used Route 53 weighted records to shift traffic."

**Model answer:** "We listed every service with its ports, limits, volumes and how traffic flowed. We wrote a Helm chart for each and tested it in dev. Then we moved services one at a time, with both platforms running, and used Route 53 weighted records to shift traffic slowly, for example 10, then 50, then 100 percent, with rollback by changing the weight back. When all traffic was on EKS and stable, we shut Swarm down. During the move we also right-sized resources, which is where the 20 to 30 percent cost saving came from."

---

### Q17. How do you upgrade EKS?

**Rating: 4/10.** The order was right, but one fact was wrong.

**Your answer:** "First we upgrade only the control plane, then the plugins that are required, then the worker nodes, two or three nodes at a time. AWS allows you to upgrade three minor versions only; if we only upgrade the control plane and not the workers, it's not an issue, because we can drain the nodes and create new nodes with the new version."

**The wrong fact:** [Certain]

- The **control plane** upgrades **one minor version at a time** (for example 1.30 to 1.31, then 1.31 to 1.32).
- **Nodes can lag** behind the control plane by up to **3 minor versions** (the Kubernetes version skew policy, from 1.28). That is the "three" you remembered.

**Model answer:** "First I check for deprecated APIs and read the release notes. Then, in dev first: upgrade the control plane by one minor version, upgrade the add-ons (VPC CNI, CoreDNS, kube-proxy, EBS CSI), then roll the nodes, draining a few at a time with PodDisruptionBudgets in place. Then stage, then prod. Nodes can run up to three minor versions behind the control plane, but I don't leave them behind for long."

---

### Q18. How do pods get AWS permissions?

**Rating: 5/10.** Right idea, but you didn't say IRSA, Pod Identity or IAM role.

**Your answer:** "We use a service account. We created policies for that service account for particular services, and when we create a pod we attach that service account, so the pod gets the permissions it needs."

**Model answer:** "With IRSA or EKS Pod Identity. I create an IAM role with a least-privilege policy and link it to the pod's Kubernetes service account. The AWS SDK in the pod picks up temporary credentials automatically. No access keys, and each service only gets its own permissions. On Mixxi we used Pod Identity."

---

### Q19. How did you integrate Secrets Manager with Kubernetes?

**Rating: 6/10.** Right tool, but you forgot how pods restart.

**Your answer:** "We used External Secrets Operator. It checks AWS Secrets Manager every 5 minutes for new secrets, pulls them, and creates a Secret in EKS. Then we need to restart the pods to get the new secrets; we added a trigger for the restart, but I don't remember exactly how."

**Model answer:** "We used External Secrets Operator. An `ExternalSecret` resource points to the secret in Secrets Manager with a refresh interval, and the operator creates and updates a normal Kubernetes Secret. The operator reads Secrets Manager through IRSA or Pod Identity. Environment variables don't change in a running pod, so to pick up a rotated secret we restart the pods, usually with a tool like **Stakater Reloader**, which watches the Secret and does a rolling restart."
Only call Reloader yours if you used it. Otherwise say "a tool like Reloader".

---

### Q20. How do you make a Docker image smaller?

**Rating: 3/10.** The interviewer said "that is not the answer". You never said the three keywords.

**Your answer:** "Before, we copied the whole repository into the Docker image. Docker works in layers, so in the first layer we install the required packages, and then we copy only the source code, not the whole repository. That reduced the image by about 100 to 200 MB."

**Model answer:** "Three main things. First, **multi-stage builds**: build in a big image with compilers, then copy only the result into a small runtime image. Second, a **small base image**, like python-slim or distroless instead of the full image. Third, a **.dockerignore**, so .git, tests and local files never get into the build. Also: install dependencies before copying the source code so the layer cache works, combine RUN commands and delete package caches in the same layer, and don't install dev dependencies. At Koko that cut image size by 30 to 40 percent." (Chapter 03 §2-3.)

---

### Q21. What is the Terraform state file?

**Rating: 6/10.** Right concept, but no locking and no "never edit by hand".

**Your answer:** "When we apply changes, the list of all resources created with Terraform is kept in one file, for tracking and for checking drift. We keep it in an S3 bucket, encrypted, because everything in the state is plain text."

**Model answer:** "The state file is Terraform's record of which real resources belong to which resources in the code, with their IDs and attributes. Terraform compares the code, the state and the real cloud to make a plan. It can contain secrets in plain text, so it goes in a remote backend: an S3 bucket with encryption, versioning and tight access, plus locking, which is `use_lockfile` from Terraform 1.10 or a DynamoDB table in older setups. Nobody edits it by hand. For changes we use `terraform state mv`, `rm` or `import`."

---

### Q22. What is a module, and how was your Terraform structured?

**Rating: 6/10 for "what is a module", 3/10 for the structure.** The admission hurt.

**Your answer:** "A module is code we reuse, for example to create several instances or three or four subnets; we call the module instead of repeating code. At Perfios we only created EC2 instances. At Koko the EKS environment with VPC and subnets was in Terraform. **When asked if you provisioned EKS with Terraform:** I personally didn't, but our organisation used Terraform to provision it."

**Model answer:** "A module is a reusable folder of Terraform code with input variables and outputs, for example a VPC module that takes a CIDR and the number of AZs and outputs the subnet IDs. Our layout had a `modules/` folder for vpc, eks and rds, and an `envs/` folder with dev, stage and prod, each calling the modules with its own values and its own state file. Modules are versioned, so prod can stay on a tested version."

If asked directly what you did, say what is **true** and positive, for example: "I worked on the VPC, subnets and node configuration in our Terraform, and reviewed plans for the EKS module." Don't volunteer what you didn't do.

---

### Q23. How do you keep secrets out of Terraform code and state?

**Rating: 3/10.** `random_password` still puts the secret in state, and tfvars in GitHub is a red flag.

**Your answer:** "We don't provision many secrets. For RDS we use `random_password`, so we don't add the password ourselves; it creates the password and stores it in the state file, and the state is encrypted in the S3 bucket. The tfvars files are kept in GitHub."

**Model answer:** "In the code, I never hard-code secrets or commit tfvars files that contain secrets. Sensitive inputs come from the pipeline's secret store or environment variables, and are marked `sensitive = true`. For RDS, I use `manage_master_user_password = true`, so RDS creates the password in Secrets Manager and it never enters the Terraform state. For other secrets, I create only the empty secret in Terraform and set the value outside it. Newer Terraform versions also have ephemeral values and write-only arguments that are never saved in state. And the state itself is encrypted in S3 with access limited to the pipeline role." [Certain about `manage_master_user_password`. Ephemeral resources came in Terraform 1.10 and write-only arguments in 1.11.]

---

### Q24. How do you run Terraform in a pipeline: auto-approve or manual?

**Rating: 5/10.** You knew the right process, then said your team didn't follow it.

**Your answer:** "When code is merged in Bitbucket, CI checks run: fmt, then `terraform plan` with an out file, which shows what will be updated, replaced or deleted. Then we apply that same plan file. That's the correct process. But in our organisation we ran the plan manually on our local machines and Jenkins auto-applied, which is not a safe process."

**Model answer:** "On every pull request, CI runs `fmt`, `validate`, a security scan and `terraform plan -out=tfplan`, and posts the plan in the PR. After review and merge, the pipeline applies **that saved plan**, with a manual approval for prod. Dev can auto-apply. Credentials come from OIDC, not stored keys. At Koko part of this was manual, and it's the first thing I'd improve."

---

### Q25. Bitbucket Pipelines: where is the config, and where are secrets stored?

**Rating: 4/10.** You never named the config file.

**Your answer:** "At Koko we used Bitbucket, but we ran pipelines from Jenkins, not Bitbucket. A pipeline runs on runners with an image, and we write the commands in a YAML file. Secrets and environment variables go in the repository settings, where there is an option to add environments and secrets."

**Model answer:** "The pipeline is defined in `bitbucket-pipelines.yml` in the repository root. Each step runs in a Docker image that you choose. Secrets go in **Repository variables** or **Deployment variables** (per environment) in the repository settings, marked **Secured** so they are hidden in logs. At Koko the code was on Bitbucket, but Jenkins ran the pipelines, triggered by a webhook."

---

### Q26. What is a GitOps tool, and how does Argo CD work?

**Rating: 8/10.** Correct and clear.

**Your answer:** "Argo CD is attached to Git and keeps checking for any difference between our real infrastructure and the code. We enabled auto-sync. If someone manually changes something, like deleting a pod or a deployment, it syncs it back, because Git is the source of truth. It doesn't allow drift."

**Model answer:** "In GitOps, Git is the source of truth for what runs in the cluster. Argo CD runs inside the cluster, compares the manifests in Git with the live state, and syncs any difference. With auto-sync, prune and self-heal, a manual change with kubectl is reverted, and deleting something in Git deletes it in the cluster. Deploying means changing Git, so every change has a review and a history."

---

### Q27. How does rollback work in Argo CD?

**Rating: 5/10.** Git revert is right; the rest was vague.

**Your answer:** "We just revert the code to the last image tag. Argo CD also has a rollback, but I haven't used it personally. In Git we revert to the previous tag and it rolls back automatically."

**Model answer:** "The normal way is `git revert` of the commit that changed the image tag. Argo CD syncs back to the old version, and Git history shows the rollback. Argo CD also has a rollback button and `argocd app rollback`, but it only works when auto-sync is off, because otherwise Argo CD would sync forward again. For automatic rollback on bad metrics, I'd use Argo Rollouts with analysis."

---

### Q28. You migrated the deployment pipeline from Jenkins to Argo CD. How was the "one-click deployment" done?

**Rating: 7/10.** Clear once you got to it.

**Your answer:** "We moved only the deployment part to Argo CD; CI stayed in Jenkins. Each environment's Helm values are in Git. On merge, lint and tests run in Jenkins, then the build, then the image is pushed to Docker Hub with a tag. Updating the tag in Git was manual, so we made a downstream Jenkins job: we run it, it commits the image tag to the right environment in the Git repo, and Argo CD syncs. That's our one-click deployment."

**Model answer:** "CI stayed in Jenkins: lint, tests, build, push the image. Then a downstream Jenkins job, triggered with one click for each environment, updated the image tag in that environment's values file in the GitOps repo and committed it. Argo CD saw the commit and deployed it. Promotion to stage and prod used the **same image**, just a new tag commit in the next environment."

---

### Q29. "If the controller disk dies, how do you recover it and prevent it?"

**Rating: 1/10.** You answered a different question (SNS alerts). [Guessing: they asked about the **Jenkins controller** disk.]

**Your answer:** "I used SNS topics: when an alarm triggers, it pushes to the SNS topic, and we added an email subscription, so it sends mail."

**Model answer:** "To recover, I launch a new controller and restore `JENKINS_HOME` from the latest EBS snapshot or backup. To prevent it: put `JENKINS_HOME` on its own EBS volume with daily snapshots through AWS Backup or Data Lifecycle Manager, keep all pipelines as Jenkinsfiles in Git, keep the Jenkins configuration as code with JCasC and a plugin list, and run builds on agents, not on the controller. Then a lost controller is rebuilt in minutes, not days."

**Tip:** if you don't understand a question, ask once: "Do you mean the Jenkins controller?"

---

### Q30. SNS and SQS.

**Rating: 6/10.** The basics were right, but you missed DLQ and fan-out, which are the parts they care about.

**Your answer:** "I've used SNS: alarms push to an SNS topic with an email subscription. I haven't added SQS there, but I know the concept: a producer sends messages to the queue and a consumer pulls them. SQS has options like visibility timeout, delay time, and polling time, meaning how often to poll."

**Model answer:** "SNS is publish and subscribe: one message goes to every subscriber at once, like email, Lambda or SQS queues. SQS is a queue: producers send messages and consumers pull them, and each message is processed by one consumer. The important SQS settings are the **visibility timeout** (how long a message is hidden while a consumer works on it, 30 seconds by default), **long polling** (wait up to 20 seconds for messages, which is cheaper), **delay queues**, retention (4 days by default, up to 14), and a **dead-letter queue** for messages that fail too many times. A common pattern is **fan-out**: SNS sends one event to several SQS queues so different services process it independently." (Chapter 14 §3.)

---

### Q31. Do you have any questions for us? Did you research the company?

**Rating: 3/10.** Asking for feedback isn't a question about the job, and the company summary was unclear.

**Your answer:** "Not much, you can give the feedback, or HR will tell me. I researched on the internet: it's an app security and content security company with a multi-DRM tool. I read the blog: it uses AWS Elemental, and DoveRunner provides secure content delivery for OTT platforms and TV channels, as a bridge between them and users, encrypting the content."

**Model answer:** ask about the job, not your result. For example: "What does the DevOps team own today, and what's the biggest infrastructure problem you want this person to solve in the first six months?" and "How is the Korea team split from the India team: the same platform, or different products?" Then, if they ask what you know: "DoveRunner protects mobile apps with app sealing, and protects video with a multi-DRM license service that integrates with AWS Elemental media services. Because the license service is in the path of every video play, its availability and latency matter a lot."

---

## 3. What to practise before the next round

1. **One fixed version of each story.** Write down, once, the numbers for Koko (clusters, services, environments, registry) and say only those.
2. **Docker image size** answer, out loud, 5 times, starting with "multi-stage".
3. **Terraform**: state, modules, layout, secrets, pipeline. Practise saying what you *did* without volunteering what you didn't.
4. **Keyword first, then explanation** for every answer.
5. When a question is unclear, **ask one clarifying question** instead of guessing.
