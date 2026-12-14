# 02 · CI/CD pipelines: Jenkins, GitLab CI, GitHub Actions, Argo CD

![One pipeline from commit to production: CI builds and gates, GitOps deploys](diagrams/dv-02-cicd-gitops-pipeline.drawio.svg)

**This is the core of the job.** The first responsibility in the job description is "automated build and deployment pipelines". Expect at least 15 minutes on this, including "write a pipeline". You have two real stories: GitLab CI at Perfios, and moving from Jenkins to Argo CD at Koko (deploy time from 10 minutes to 2). GitHub Actions is a gap. You will explain how it maps to GitLab CI, not claim you used it.

---

## 1. Words they expect you to use correctly

**Continuous Integration (CI).** Every merge is built and tested automatically, so problems show up within minutes. The result is a tested, versioned **artifact**, such as an image, a JAR or an APK. A common mistake is to say "CI is Jenkins". CI is the practice; Jenkins is one tool for it.

**Continuous Delivery.** Every artifact that passes CI is ready to deploy. Going to production is one approved click.

**Continuous Deployment.** Every change that passes goes to production automatically, with no person approving it. Don't mix these two up. Most regulated customers (banks and finance) use continuous delivery, not continuous deployment.

**Artifact.** The final build output. It never changes after it's built, and it's stored in a registry (ECR, Nexus, Artifactory or S3). The rule is "build once, promote the same artifact" through dev, stage and prod. If you rebuild for each environment, production runs something you never tested.

**Pipeline as code.** The pipeline definition lives in the repository (`Jenkinsfile`, `.gitlab-ci.yml`, or `.github/workflows/*.yml`) and is reviewed like code. The opposite is clicking jobs together in the Jenkins web page ("freestyle jobs").

**Runner or agent.** The machine or container that runs the pipeline's jobs.

**GitOps.** The desired state of the cluster is stored in Git. An agent running inside the cluster (Argo CD or Flux) pulls that state and applies it. Git is the source of truth and also the audit log. Running `kubectl apply` from Jenkins is *not* GitOps. That's called push-based deployment.

**Shift left.** Run tests and security checks as early in the pipeline as possible, because problems are cheapest to fix there.

**DORA metrics.** Four measures of delivery performance: how often you deploy, how long a change takes to reach production (lead time), what share of changes cause failures, and how long it takes to recover (MTTR). Your "10 minutes to 2" is an improvement in deploy time, which is part of lead time.

---

## 2. A good pipeline: the stages and why each one exists

When they ask "Design a CI/CD pipeline for a microservice", go through these steps in order:

1. **Trigger.** When a merge request or pull request opens, run the fast checks. When code is merged to `main`, run the full pipeline. A version tag like `v1.4.0` starts the release pipeline.
2. **Checkout and restore the cache.** Restore dependency caches (Maven `~/.m2`, Gradle, pip or npm). The cache key is based on the lock file, so the cache changes only when dependencies change.
3. **Lint and unit tests.** These should finish in under 5 minutes. Fast feedback is the whole point of CI.
4. **Static analysis (SAST) and a quality gate.** For example SonarCloud, which you set up at Koko. Fail the build on new critical issues or a drop in test coverage.
5. **Dependency scan (SCA).** Look for known vulnerabilities (CVEs) in the libraries you use.
6. **Build the artifact.** Build the Docker image and tag it with the git commit SHA, which never changes. Release builds also get a version tag.
7. **Scan the image.** Use Trivy, Grype or ECR scanning. Fail on HIGH or CRITICAL vulnerabilities that have a fix available.
8. **Push to the registry.** For example ECR, with tag immutability turned on so a tag can't be overwritten.
9. **Sign and add an SBOM (optional).** Sign the image with cosign and attach a list of its contents (SBOM). Then the cluster can check where the image came from.
10. **Deploy to dev.** With GitOps, CI commits the new image tag to the config repository, and Argo CD deploys it.
11. **Run integration and smoke tests** against dev.
12. **Promote to stage** using the same image, and run more tests.
13. **Manual approval, then production.** Use a protected environment so only certain people can approve. Roll out gradually (rolling or canary), and roll back automatically if health checks fail.
14. **Notify.** Post to Slack or Teams with the commit, the author and a link.

**The principle to say out loud:** "Build once and deploy the same thing everywhere. Run the cheap, fast checks first, like lint and unit tests, before the expensive image build. Never put secrets in the pipeline file. Every production change must be traceable to a commit and to the person who approved it."

---

## 3. Jenkins (you used it at Koko)

### 3.1 How Jenkins is built

**Controller** (it used to be called "master"). It runs the web interface, stores job settings and build history, schedules builds and hosts the plugins. It should not run builds itself, for security and stability. Set its number of executors to 0.

**Agents** (also called nodes). These run the builds. They can be fixed VMs, or temporary ("ephemeral") agents: the Kubernetes plugin starts a new pod for each build, and there are also EC2 and Docker agents. Agents connect over SSH or connect in to the controller (JNLP or WebSocket).

**Executors.** The number of builds an agent can run at the same time.

**Plugins.** Almost everything in Jenkins is a plugin: Git, Kubernetes, Credentials, Pipeline. Plugins are also the biggest risk, because outdated plugins are the most common security problem in Jenkins.

**Credentials store.** Holds secrets: passwords, SSH keys, tokens and files. Pipelines use them with `withCredentials` or `credentials()`, and Jenkins hides (masks) them in the build log.

**Shared libraries.** Reusable pipeline code (Groovy) kept in a separate repository and loaded with `@Library('my-lib') _`. That way, 50 repositories don't copy and paste the same Jenkinsfile.

**Declarative or scripted pipelines.** A declarative pipeline (`pipeline { agent … stages { … } }`) has a fixed structure, is checked before it runs, and is easier to read. A scripted pipeline (`node { … }`) is full Groovy code: more flexible, but harder to maintain. Use declarative, and use a `script { }` block only when you really need it.

### 3.2 A Jenkinsfile you can write from memory

```groovy
pipeline {
  agent {
    kubernetes {                       // ephemeral pod per build (Kubernetes plugin)
      yamlFile 'ci/agent-pod.yaml'      // pod spec: containers for build tools, kaniko/docker, awscli
    }
  }
  options {
    timeout(time: 30, unit: 'MINUTES')  // kill hung builds
    buildDiscarder(logRotator(numToKeepStr: '30'))
    disableConcurrentBuilds()           // one build of this branch at a time
  }
  environment {
    AWS_REGION = 'ap-south-1'
    ECR_REPO   = '123456789012.dkr.ecr.ap-south-1.amazonaws.com/sealing-api'
    IMAGE_TAG  = "${env.GIT_COMMIT.take(7)}"   // short commit SHA = immutable tag
  }
  stages {
    stage('Test') {
      steps {
        container('build') { sh 'make lint test' }
      }
    }
    stage('SonarCloud') {
      steps {
        container('build') {
          withCredentials([string(credentialsId: 'sonar-token', variable: 'SONAR_TOKEN')]) {
            sh 'sonar-scanner -Dsonar.qualitygate.wait=true'
          }
        }
      }
    }
    stage('Build & push image') {
      when { branch 'main' }
      steps {
        container('kaniko') {
          sh '''
            /kaniko/executor --context "$WORKSPACE" \
              --destination "$ECR_REPO:$IMAGE_TAG" --cache=true
          '''
        }
      }
    }
    stage('Deploy to prod') {
      when { branch 'main' }
      steps {
        input message: 'Deploy to production?', submitter: 'release-managers'
        container('build') {
          withCredentials([sshUserPrivateKey(credentialsId: 'gitops-deploy-key', keyFileVariable: 'KEY')]) {
            sh '''
              GIT_SSH_COMMAND="ssh -i $KEY -o StrictHostKeyChecking=accept-new" \
                git clone git@github.com:acme/gitops-config.git cfg
              cd cfg/apps/sealing-api/prod
              yq -i '.image.tag = strenv(IMAGE_TAG)' values.yaml
              git commit -am "sealing-api prod -> $IMAGE_TAG" && git push
            '''
          }
        }
      }
    }
  }
  post {
    failure { slackSend channel: '#deploys', message: "FAILED ${env.JOB_NAME} #${env.BUILD_NUMBER}" }
    always  { junit allowEmptyResults: true, testResults: 'reports/*.xml' }
  }
}
```

**How to explain it in the interview, block by block:**

- **`agent { kubernetes { … } }`** runs each build in a new pod. Every build gets a clean environment, the agents scale with the load, and there are no hand-built agents that differ from each other. Other options: `agent any` (any free agent), `agent { label 'linux' }`, `agent none` at the top with an agent per stage, or `agent { docker { image 'node:20' } }`.
- **`options { timeout … }`** stops a build after 30 minutes, so a stuck build doesn't hold an executor forever. Related options: `retry(2)`, `timestamps()` and `skipDefaultCheckout()`.
- **`buildDiscarder(logRotator(numToKeepStr: '30'))`** keeps only the last 30 builds. Without it, the controller's disk fills up. Related: `daysToKeepStr` and `artifactNumToKeepStr`.
- **`disableConcurrentBuilds()`** stops two quick pushes from racing each other's deployments. With `abortPrevious: true`, the older build is cancelled instead.
- **`environment { … }`** sets variables for every stage. `env.GIT_COMMIT.take(7)` takes the first 7 characters of the commit SHA (`take` is a Groovy method). You can also bind a secret here with `credentials('id')`.
- **`container('build')`** chooses which container in the agent pod runs the step.
- **`withCredentials([string(...)])`** makes the secret available as an environment variable, but only inside that block, and masks it in the log. Other types: `usernamePassword(...)`, `file(...)` and `sshUserPrivateKey(...)`.
- **`-Dsonar.qualitygate.wait=true`** makes the scanner wait for SonarCloud's result and fail the build if the quality gate fails. Without it, the scanner uploads the results and the build passes anyway.
- **`when { branch 'main' }`** runs the stage only on `main`. Merge requests are tested but nothing is published. Other conditions: `when { tag 'v*' }`, `when { changeRequest() }` and `when { expression { … } }`.
- **Kaniko with `--destination … --cache=true`** builds the image without a Docker daemon. That means you don't need privileged Docker-in-Docker on the cluster. It pushes to ECR and caches layers in the registry. Alternatives: BuildKit (`docker buildx`) and Buildah.
- **`input message:, submitter:`** pauses for a manual approval, and only the named group can approve. Ideally the pause happens outside an agent, so no executor is held while waiting. To do that, use a stage-level `input { }` directive.
- **The GitOps step.** CI never touches the cluster. It commits the new tag to the config repository, and Argo CD deploys it.
- **`yq -i '.image.tag = strenv(IMAGE_TAG)' values.yaml`.** `yq` is like `jq`, but for YAML. `-i` edits the file in place; without it, yq only prints the result and the file doesn't change. `strenv(X)` reads the environment variable X as text, so a SHA like `1234567` isn't turned into a number. You could use `sed -i "s/tag: .*/tag: $IMAGE_TAG/"`, but sed doesn't understand YAML structure and can break it. yq understands the keys.
- **`post { failure / always }`** runs after the stages. Here it sends a message when the build fails, and always publishes the test results. Other conditions: `success`, `unstable`, `cleanup` and `changed`.

### 3.3 Your Koko story, told properly (memorise the structure)

> **Before:** "At Koko, a merge in Bitbucket started a Jenkins pipeline. It built the image, ran lint and tests, then deployed to dev, stage and prod, with a manual approval at each stage. Jenkins ran the deploy commands against the cluster itself. A release took about 10 minutes of pipeline time plus waiting, and Jenkins had to hold credentials for the cluster."
>
> **What I changed:** "I moved deployment to Argo CD. Now Jenkins only builds, tests, pushes the image to ECR, and updates the image tag in the GitOps repository. Argo CD runs inside each EKS cluster. It sees the new commit and applies it. Promoting a release from one environment to the next is now a Git change, which is reviewed and recorded."
>
> **Result:** "Deploy time went from 10 minutes to about 2. Jenkins no longer needs admin credentials for the cluster, and rolling back is just a `git revert`. Argo CD also shows drift: if someone changes prod by hand with kubectl, Argo CD shows OutOfSync, and self-heal puts it back."

**Follow-up questions and answers:**

**"Why was it faster?"**
"The deployment no longer waits for a Jenkins executor and a chain of shell steps. Argo CD applies the manifests directly, and it only updates the resources that changed."

**"How did you handle secrets with GitOps?"**
"Secrets never went into Git. The app secrets stayed in AWS Secrets Manager and were pulled into the cluster, for example with the Secrets Store CSI driver or External Secrets. Git only held references to them."
Use the method you actually used. If you're not sure, say "I integrated Secrets Manager with Kubernetes", which is exactly what your resume says.

**"What if Argo CD goes down?"**
"The running applications aren't affected, because Argo CD only applies changes. New deployments wait until it's back. We ran it with several replicas for high availability."

---

## 4. GitLab CI (you used it at Perfios)

### 4.1 The main ideas

- **`.gitlab-ci.yml`** is the pipeline definition, in the root of the repository.
- **Stages** are the phases of the pipeline, in order. Jobs in the same stage run at the same time. The next stage starts when the previous one finishes, unless you use `needs:`.
- **Jobs** are the units of work. Each job runs a `script:` on a runner.
- **Runners** are the agents. They are either shared (on GitLab.com) or self-hosted (registered with a token). A runner uses an executor: `shell`, `docker`, `kubernetes` or `docker-autoscaler`.
- **`needs:`** lets a job start as soon as the jobs it depends on finish, without waiting for the whole stage. This turns the pipeline into a graph (a DAG) and makes it faster.
- **`rules:`** decides when a job runs: by branch, merge request, changed files or variables. It replaces the older `only` and `except`.
- **Cache and artifacts are different.** This is a classic interview question. A **cache** is only a speed-up: it's shared between pipelines and might be missing (for example, downloaded dependencies). An **artifact** is a job's output: it's passed to later jobs in the same pipeline, you can download it, and it's guaranteed to be there (for example, build output and test reports).
- **Variables** are set at project or group level. Mark them **masked**, so they're hidden in logs, and **protected**, so they're only available on protected branches and tags. That stops a feature branch from reading the production key.
- **Environments** (`environment: production`) record deployments and give you rollback buttons. A protected environment requires approval.
- **`include:` and `extends:`** let you reuse templates across repositories, like Jenkins shared libraries.

### 4.2 A `.gitlab-ci.yml` to write from memory

```yaml
stages: [test, build, deploy]

variables:
  IMAGE: $CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA

default:
  image: python:3.12-slim
  interruptible: true            # a newer pipeline on the same branch cancels this one

unit-tests:
  stage: test
  cache:
    key:
      files: [requirements.txt]  # cache changes only when the lock file changes
    paths: [.cache/pip]
  variables:
    PIP_CACHE_DIR: $CI_PROJECT_DIR/.cache/pip
  script:
    - pip install -r requirements.txt
    - pytest --junitxml=report.xml
  artifacts:
    when: always
    reports:
      junit: report.xml          # shows test results in the merge request

build-image:
  stage: build
  image: docker:27
  services: [docker:27-dind]     # Docker-in-Docker (needs a privileged runner)
  needs: [unit-tests]
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
  script:
    - echo "$CI_REGISTRY_PASSWORD" | docker login -u "$CI_REGISTRY_USER" --password-stdin "$CI_REGISTRY"
    - docker build -t "$IMAGE" .
    - docker push "$IMAGE"

deploy-prod:
  stage: deploy
  needs: [build-image]
  environment:
    name: production
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
      when: manual               # a person clicks "play"
  script:
    - ./ci/bump-gitops-tag.sh production "$CI_COMMIT_SHORT_SHA"
```

**What each line does, and what happens without it:**

- **`$CI_REGISTRY_IMAGE` and `$CI_COMMIT_SHORT_SHA`** are built-in variables: the project's registry path, and the first 8 characters of the commit SHA. Without them you'd hard-code paths and tags, and tags like `latest` get overwritten.
- **`interruptible: true`** lets GitLab cancel old pipelines automatically when a newer one starts (the project setting must be on). Without it, five quick pushes queue five full pipelines.
- **`cache: key: files:`** makes the cache key a hash of `requirements.txt`. With a fixed key, the cache goes stale. With no cache, every job downloads every package.
- **`artifacts: when: always` with `reports: junit`** keeps the test report even when tests fail, and shows the failures in the merge request. Without it, failed tests are only visible in the raw log.
- **`services: [docker:27-dind]`** starts a Docker daemon in a side container so `docker build` works. It needs a **privileged** runner, which is a security concern. Kaniko or rootless BuildKit avoid that. Without the service, `docker build` fails because there is no daemon.
- **`needs: [unit-tests]`** lets the build start as soon as the tests pass. Without it, jobs run strictly stage by stage.
- **`rules: - if: … == $CI_DEFAULT_BRANCH`** runs the job only on `main`. Without it, every branch pushes images and could deploy.
- **`docker login --password-stdin`** reads the password from standard input, so it doesn't appear in the process list or shell history. `-p "$PASS"` also works, but it prints a warning and exposes the secret in `ps`.
- **`when: manual`** makes the job wait until someone clicks it. Use it with a protected environment so only maintainers can click. Without it, every merge deploys straight to production.

### 4.3 Your Perfios story

> "At Perfios I built and maintained GitLab CI/CD pipelines for building, testing and deploying, and I coordinated releases across Dev, UAT and Prod. The infrastructure was in Terraform: EC2, RDS, Route 53, ELB, Auto Scaling and VPC. Servers were set up with Ansible, which cut environment setup from 2 hours to 20 minutes. The pipeline ran tests on every merge request, built on `main`, deployed to UAT automatically, and deployed to production through a manual job."

Don't add tools that weren't there.

---

## 5. GitHub Actions: concept transfer from GitLab CI

**Say this first:** "I haven't run GitHub Actions in production, but it maps one-to-one onto GitLab CI." Then show the mapping and write the workflow. (If you really worked on Mixxi's workflows, say what you did instead.)

| GitLab CI | GitHub Actions | Jenkins |
|---|---|---|
| `.gitlab-ci.yml` | `.github/workflows/<name>.yml` (you can have many) | `Jenkinsfile` |
| pipeline | workflow run | build |
| stage | No stages. Jobs run in parallel by default; you order them with `needs:` | stage |
| job | job (`jobs.<id>`) | stage and steps |
| a `script:` line | `steps: - run:` | `sh` |
| `include:` templates | reusable workflows (`workflow_call`) and actions (`uses: owner/repo@ref`) | shared library |
| runner (shared or self-hosted) | `runs-on: ubuntu-latest` (hosted by GitHub) or `self-hosted` labels. There are also hosted macOS runners, useful for iOS builds | agent label |
| CI/CD variables (masked, protected) | secrets (repository, organisation or environment) and variables | credentials |
| protected environment and manual job | environment with required reviewers | `input` |
| `rules:` | `on:` (push, pull_request, workflow_dispatch, schedule, tags) and `if:` | `when` |
| artifacts | `actions/upload-artifact` and `download-artifact` | `archiveArtifacts` |
| cache | `actions/cache`, or caching built into the setup actions | plugin or volume |
| `CI_JOB_TOKEN` | `GITHUB_TOKEN` (limited with `permissions:`) | |

### 5.1 A workflow: test, build, and push to ECR with OIDC (no stored AWS keys)

```yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read          # least privilege for GITHUB_TOKEN by default

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12', cache: pip }
      - run: pip install -r requirements.txt
      - run: pytest -q

  build-push:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: production          # required reviewers can gate this job
    permissions:
      contents: read
      id-token: write                # allows requesting an OIDC token for AWS
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::123456789012:role/gha-ecr-push
          aws-region: ap-south-1
      - uses: aws-actions/amazon-ecr-login@v2
        id: ecr
      - run: |
          IMAGE="${{ steps.ecr.outputs.registry }}/sealing-api:${GITHUB_SHA::7}"
          docker build -t "$IMAGE" .
          docker push "$IMAGE"
```

**What each part does:**

- **`on: push: branches: [main]` and `pull_request`.** The workflow runs on pull requests (tests only) and on `main` (tests and push).
- **The top-level `permissions: contents: read`.** `GITHUB_TOKEN` gets only read access unless a job asks for more. The default can be broader, so set this yourself.
- **`needs: test`.** `build-push` waits for `test`. Without it, both jobs start at the same time.
- **`if: github.ref == 'refs/heads/main'`.** Skip this job on pull requests.
- **`environment: production`.** The job uses that environment's secrets and protection rules: required reviewers, a wait timer and branch limits.
- **`id-token: write`.** Lets the job get a short-lived OIDC token from GitHub. AWS IAM trusts GitHub's OIDC provider. The IAM role's trust policy says which repository and branch can use it, for example `token.actions.githubusercontent.com:sub` = `repo:acme/sealing-api:ref:refs/heads/main`. No long-lived AWS access keys are stored anywhere.
- **`configure-aws-credentials`.** Swaps the OIDC token for temporary AWS credentials, using STS `AssumeRoleWithWebIdentity`.
- **`${GITHUB_SHA::7}`.** A Bash substring: the first 7 characters of the commit SHA. The general form is `${var:offset:length}`; here the offset is left out, so it starts at 0.

**GitLab has the same OIDC feature** (the `id_tokens:` keyword), and Jenkins has it through plugins. Say: "Whatever CI tool I use, I'd use OIDC to assume a narrowly scoped IAM role, instead of storing access keys."

### 5.2 A security point that will impress a security company: pin third-party actions

**The risk.** `uses: owner/action@v4` points to a **tag**, and tags can be moved to different code. In March 2026, attackers force-pushed 76 of the 77 tags of `aquasecurity/trivy-action`, and all tags of `setup-trivy`, to malicious code. That code read the runner's memory and stole CI secrets (CVE-2026-33634). [Certain] [GitHub advisory GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23). A year earlier, in March 2025, `tj-actions/changed-files` was compromised the same way. [Certain]

**The fix.**
- Pin each action to a full commit SHA, for example `uses: aquasecurity/trivy-action@<40-char-sha> # v0.35.0`.
- Let Dependabot or Renovate update those SHAs for you.
- Limit which actions are allowed, at the organisation level.
- Give `GITHUB_TOKEN` only the `permissions:` it needs.
- If a compromised action ran in your pipeline, rotate your secrets.

The same lesson applies to Jenkins plugins and to GitLab `include:` from remote URLs: pin versions and review updates.

> **What to say:** "Even a security scanner can be the way in. The Trivy action compromise this March is why I'd pin actions by SHA and use OIDC instead of stored keys. Then a stolen runner token is short-lived and limited."

---

## 6. Argo CD / GitOps in depth

**The main ideas:**

- **Application.** An Argo CD object (a CRD) that says: "Sync *this path* in *this repository* at *this version* to *this cluster and namespace*."
- **Sync status.** Either Synced, or **OutOfSync**, which means what's running differs from Git.
- **Health status.** Healthy, Progressing, Degraded or Missing. It's based on the state of the resources, for example whether a Deployment's rollout finished.
- **Auto-sync.** Argo CD applies Git changes automatically. With `prune: true`, it deletes resources that were removed from Git. With `selfHeal: true`, it undoes manual changes made in the cluster.
- **App of apps and ApplicationSet.** An "app of apps" is one Application that creates others. An ApplicationSet creates one Application per cluster or environment from a template. That would be useful for Seoul, India and Jakarta stacks.
- **Sync waves and hooks.** These control the order. For example, `argocd.argoproj.io/sync-wave: "-1"` runs a database migration Job before the Deployment. There are also PreSync and PostSync hooks.
- **Rollback.** The preferred way is `git revert` on the commit, so Git stays the source of truth. `argocd app rollback` also works, but auto-sync must be off, or Argo CD will put the Git version back.
- **Pull, not push.** Argo CD pulls from Git from inside the cluster. CI doesn't need cluster credentials, and it works for private clusters.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: sealing-api-prod
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/acme/gitops-config.git
    targetRevision: main
    path: apps/sealing-api/prod
  destination:
    server: https://kubernetes.default.svc
    namespace: sealing
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions: [CreateNamespace=true]
```

**Your Mixxi story fits here:**

> "On Mixxi, our custom NodeClass was named `default`, which is the same name as EKS Auto Mode's built-in NodeClass. Auto Mode kept resetting it, and Argo CD kept putting our version back, so they fought forever and the app kept showing OutOfSync. We traced it to the name clash. I implemented the fix: I renamed it to an environment-specific NodeClass and pointed the NodePools at it. The lesson: GitOps self-heal plus another controller that owns the same object creates an endless loop. Never let two controllers own the same resource."

---

## 7. Deployment strategies

**Recreate.** Stop all old pods, then start the new ones. It's simple, and two versions never run at once, but there is downtime. In Kubernetes: `strategy: Recreate`.

**Rolling update.** Replace pods a few at a time. There's no downtime, and it's the Kubernetes default. The downsides: two versions run at the same time during the rollout, and rolling back is slow. In Kubernetes: `RollingUpdate` with `maxSurge` and `maxUnavailable`.

**Blue/green.** Start a complete new copy (green) next to the old one (blue), then switch all traffic at once. Switching and rolling back are instant, but you need double the resources. In Kubernetes: two Deployments and switch the Service selector, or Argo Rollouts `blueGreen`.

**Canary.** Send a small share of traffic to the new version, for example 5%, then 25%, then 100%, while watching the metrics. It limits how many users a bad release can hurt, but you need traffic splitting and good metrics. In Kubernetes: Argo Rollouts or Flagger, with weights in the ingress or service mesh, and automatic analysis of the error rate in Prometheus.

**Feature flags.** Deploy the code switched off, then turn it on for chosen users. This separates "deploying" from "releasing". The downside is that old flags pile up and need cleaning.

**Settings to know.** `maxSurge: 25%, maxUnavailable: 0` means: always keep full capacity, and add up to 25% extra pods during the rollout. A safe rollout needs **readiness probes**. Without them, Kubernetes sends traffic to pods that aren't ready, and a broken version gets full traffic. `kubectl rollout undo deployment/x` goes back to the previous ReplicaSet. With GitOps, roll back in Git instead.

---

## 8. Mobile and SDK build pipelines (their world; show you've thought about it)

[Likely] This is what their own pipelines probably involve. Present it as "here's how I'd approach it", not as your experience.

**Android build.** Use Gradle with a cached `~/.gradle` folder. The cache key is a hash of the `*.gradle*` files and the wrapper properties. Run `./gradlew assembleRelease` for an APK or `bundleRelease` for an AAB. Pin the JDK version in the CI image.

**Android signing.** The keystore and its passwords are the most valuable secrets. If they leak, anyone can publish an update that looks like it's yours. Keep them in a secret store (Secrets Manager or a Jenkins credentials file), give them only to the signing job, and never put them in the repository. With Play App Signing, Google keeps the real app-signing key, and CI only has an upload key.

**Sealing step.** After the build, call `sealing.jar` with the auth key from the secret store. Use `-deploymode test` for QA builds and `release` for store builds. Then re-sign the app (or use `registered_key`). Check the signature with `apksigner verify --print-certs`.

**iOS.** Needs macOS runners, because Xcode only runs on macOS. Use hosted macOS runners, or your own Mac minis or EC2 Mac instances. You also need code-signing certificates and provisioning profiles, usually managed with `fastlane match`, which stores them encrypted in a private repository or S3.

**SDK releases.** Use version numbers (semver). Publish to a Maven repository, CocoaPods or Swift Package Manager. Keep a changelog. Make builds reproducible.

**Native code.** NDK and C++ builds for several CPU types (arm64-v8a, armeabi-v7a, x86_64). Use matrix builds to build them in parallel.

**Speed.** Use a build cache, run matrix builds in parallel, rebuild only the modules that changed, and use temporary agents that scale down to zero at night.

---

## 9. Making a slow pipeline fast (a common question)

1. **Measure first.** Find which stage takes the time (Jenkins stage view, or GitLab job durations).
2. **Cache dependencies,** with the cache key based on the lock files.
3. **Use Docker layer caching.** In the Dockerfile, install dependencies before `COPY . .`. Use the BuildKit cache (`--cache-from`, or a registry cache).
4. **Run things in parallel.** Split tests, use matrix builds, and use `needs:` to build a DAG.
5. **Run only what changed.** Use path rules (`rules: changes:`), or "affected targets" in a monorepo.
6. **Fail fast.** Run the cheap checks first.
7. **Use faster runners, or agents that autoscale,** so jobs don't wait in a queue.
8. **Move deployment out of CI and into GitOps.** That's your 10 minutes to 2.

---

## 10. Likely questions with model answers

**Q1. "Walk me through a CI/CD pipeline you built."**
Tell the Koko story from §3.3: before, what you changed, and the result. Keep it to 60-90 seconds, then stop.

**Q2. "What's the difference between continuous delivery and continuous deployment?"**
With continuous delivery, every build is ready to deploy, but production needs an approval. With continuous deployment, every change goes to production automatically. Add: "For banking customers I'd expect continuous delivery, with an approval gate."

**Q3. "How do you manage secrets in pipelines?"**
Never in the code or the pipeline file. Use the CI tool's secret store: Jenkins Credentials, GitLab masked and protected variables, or GitHub environment secrets. Limit each secret to the jobs and branches that need it. For cloud access, use OIDC to get short-lived role credentials. Keep application secrets in AWS Secrets Manager and read them at runtime. Rotate secrets, and audit access with CloudTrail.

**Q4. "A build passes on my laptop but fails in CI. How do you debug it?"**
Compare the two environments:
- Tool versions. Pin them in the CI image.
- Environment variables or secrets missing on that branch. Protected variables are a common cause.
- A clean checkout in CI versus untracked files on your laptop.
- Caches. Clear them and run again.
- Network access from the runners.
- Upper and lower case in file paths.
- Time zone and locale.

To reproduce it, run the CI image on your machine: `docker run -it <ci-image> bash`.

**Q5. "How do you roll back a bad deployment?"**
With GitOps, run `git revert` on the commit that changed the tag, and Argo CD deploys the old version. In plain Kubernetes, use `kubectl rollout undo`. The hard part is database migrations. They must be backward-compatible (the "expand and contract" approach), or the rollback breaks.

**Q6. "The Jenkins controller is slow, or its disk is full."**
Likely causes: builds running on the controller (set its executors to 0), no build discarder, huge workspaces, too many plugins, or the Java heap is too small. Fixes: log rotation, temporary agents, sizing the heap with `JAVA_OPTS`, removing unused plugins, and backing up `$JENKINS_HOME`.

**Q7. "What's the difference between cache and artifacts in GitLab?"**
A cache speeds up later pipelines, but it might be missing. Artifacts are guaranteed output, passed to later jobs in the same pipeline. You can download them, and they expire.

**Q8. "How do you stop a feature branch from deploying to production or reading production secrets?"**
Use protected branches together with protected variables and environments. Add branch rules to the jobs and require reviewers. In the OIDC trust policy, allow only `ref:refs/heads/main`.

**Q9. "How would you build CI for an Android SDK and a backend service in the same company?"**
Two pipeline templates, shared as a library or reusable workflow.
- Android: Gradle cache, unit tests, lint, build the AAR, sign it, and publish it to a Maven repository.
- Backend: tests, SAST, build the image, scan it, push it, and deploy with GitOps.
- Shared by both: secrets in a vault, actions pinned by SHA, versioned artifacts, and Slack notifications.

**Q10. "What is GitOps, and why use it?"**
The desired state is stored in Git, and an agent in the cluster applies it. The benefits: an audit trail, easy rollback, drift detection, no cluster credentials in CI, and the same process for every environment. Mention your 10 minutes to 2.

**Q11. "How do you version artifacts?"**
Every build gets an immutable tag: the commit SHA. Releases also get a version tag like `v1.4.0`, which points to the same image digest. Never deploy `latest`. Turn on tag immutability in ECR.

**Q12. "Your pipeline needs to deploy to Seoul and Mumbai."**
Build once. Push to ECR in one Region and use ECR cross-Region replication to copy it to the other (or push to both). The GitOps repository has a folder (overlay) for each Region. An ApplicationSet creates one Argo CD Application per cluster. Roll out one Region at a time: start with one as a canary, watch the metrics, then do the next.
