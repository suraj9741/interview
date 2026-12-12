# 02 · CI/CD pipelines: Jenkins, GitLab CI, GitHub Actions, Argo CD

![One pipeline from commit to production: CI builds and gates, GitOps deploys](diagrams/dv-02-cicd-gitops-pipeline.drawio.svg)

**This is the core of the job.** The JD's first responsibility is "automated build and deployment pipelines", so expect at least 15 minutes here, including "write a pipeline". Your two real stories are **GitLab CI at Perfios** and **Jenkins → Argo CD at Koko (deploy 10 → 2 min)**. GitHub Actions is a gap: you will map it from GitLab CI, not claim it.

---

## 1. Vocabulary they expect you to use precisely

| Term | Meaning | Common mistake |
|---|---|---|
| **Continuous Integration (CI)** | Every merge is built and tested automatically, so integration problems show up within minutes. Output: a tested, versioned **artifact** (image, JAR, APK). | Saying CI = "Jenkins". CI is the practice; Jenkins is a tool. |
| **Continuous Delivery** | Every artifact that passes CI is **deployable**; going to prod is one approved click. | Confusing it with the next row. |
| **Continuous Deployment** | Every passing change goes to prod **automatically**, no human gate. | Most regulated (BFSI) customers use delivery, not deployment. |
| **Artifact** | The immutable build output, stored in a registry (ECR, Nexus, Artifactory, S3). **Build once, promote the same artifact** through dev → stage → prod. | Rebuilding per environment: then prod runs something you never tested. |
| **Pipeline as code** | The pipeline lives in the repo (`Jenkinsfile`, `.gitlab-ci.yml`, `.github/workflows/*.yml`), reviewed like code. | Clicking jobs together in the Jenkins UI ("freestyle jobs"). |
| **Runner / agent** | The machine/container that executes jobs. | |
| **GitOps** | The desired state of the cluster lives in **Git**; an agent **in the cluster** (Argo CD, Flux) pulls and reconciles. Git is the source of truth and the audit log. | Calling "kubectl apply from Jenkins" GitOps. That's push-based CD. |
| **Shift left** | Run tests and security checks as early (left) in the pipeline as possible, where fixing is cheapest. | |
| **DORA metrics** | Deployment frequency, lead time for changes, change failure rate, time to restore (MTTR). Your 10 → 2 min is a *lead time / deploy time* improvement. | |

---

## 2. A good pipeline: stages and why each exists

Say this as a list when asked "design a CI/CD pipeline for a microservice":

1. **Trigger**: merge request / pull request opened → run fast checks; merge to `main` → full pipeline. Tags (`v1.4.0`) → release pipeline.
2. **Checkout + cache restore**: dependency caches (Maven `~/.m2`, Gradle, pip, npm) keyed on the lock file.
3. **Lint + unit tests**: fail in < 5 minutes. Fast feedback is the whole point of CI.
4. **Static analysis (SAST) + quality gate**: SonarCloud (you integrated this at Koko). Fail on new critical issues / coverage drop.
5. **Dependency scan (SCA)**: known CVEs in libraries.
6. **Build artifact**: Docker image tagged with the **git commit SHA** (immutable), plus semver on release tags.
7. **Image scan**: Trivy/Grype/ECR scanning; fail on HIGH/CRITICAL with a fix available.
8. **Push to registry**: ECR with **tag immutability** turned on.
9. **(Optional) sign + SBOM**: cosign signature, SBOM attached, so the cluster can verify where the image came from.
10. **Deploy to dev**: GitOps: CI commits the new tag to the config repo; Argo CD syncs.
11. **Integration / smoke tests** against dev.
12. **Promote to stage** (same image), more tests.
13. **Manual approval** (protected environment) → **prod**, with a progressive strategy (rolling/canary) and automatic rollback on failed health checks.
14. **Notify**: Slack/Teams with the commit, author, link.

**The principle to say out loud:** "Build once, deploy many. Fail fast and cheap first: lint and unit tests before the expensive image build. Secrets never in the pipeline file. Every prod change traceable to a commit and an approver."

---

## 3. Jenkins (you used it at Koko)

### 3.1 Architecture

| Part | What it does |
|---|---|
| **Controller** (formerly "master") | Web UI, job config, scheduling, plugin host, stores build history. **Should not run builds itself** (security + stability): set its executors to 0. |
| **Agents** (nodes) | Run the builds. Static VMs, or **ephemeral** agents: Kubernetes plugin (a pod per build), EC2 plugin, Docker agents. Connected over SSH or inbound (JNLP/WebSocket). |
| **Executors** | Parallel build slots on an agent. |
| **Plugins** | Everything (Git, Kubernetes, Credentials, Pipeline). Also the biggest risk: outdated plugins are Jenkins' most common security problem. |
| **Credentials store** | Secrets (passwords, SSH keys, tokens, files). Used with `withCredentials` or `credentials()` so they're **masked** in logs. |
| **Shared libraries** | Reusable Groovy pipeline code in a separate repo (`@Library('my-lib') _`), so 50 repos don't copy-paste the same Jenkinsfile. |

**Declarative vs scripted pipeline:** declarative (`pipeline { agent … stages { … } }`) is structured, validated, easier to read; scripted (`node { … }`) is full Groovy, more flexible, harder to maintain. Use declarative; drop into `script { }` blocks only when needed.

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

**Walk-through (how to explain it in the interview):**

| Block | Meaning | Related options you should know |
|---|---|---|
| `agent { kubernetes { … } }` | Run each build in a fresh pod: clean environment, scales with load, no snowflake agents. | `agent any` (any free agent), `agent { label 'linux' }`, `agent none` at top + per-stage agents, `agent { docker { image 'node:20' } }`. |
| `options { timeout … }` | Abort after 30 min instead of blocking an executor forever. | `retry(2)`, `timestamps()`, `skipDefaultCheckout()`. |
| `buildDiscarder(logRotator(numToKeepStr: '30'))` | Keep only the last 30 builds: the controller's disk fills up otherwise. | `daysToKeepStr`, `artifactNumToKeepStr`. |
| `disableConcurrentBuilds()` | Two pushes in a row don't race each other's deploy. | `abortPrevious: true` cancels the older build instead. |
| `environment { … }` | Variables for all stages. `env.GIT_COMMIT.take(7)` = first 7 chars of the commit SHA (Groovy `take`). | `credentials('id')` inside `environment` binds a secret directly. |
| `container('build')` | Which container of the agent pod runs this step. | |
| `withCredentials([string(...)])` | Injects the secret as an env var **only inside the block** and masks it in the console log. | `usernamePassword(...)`, `file(...)`, `sshUserPrivateKey(...)`. |
| `-Dsonar.qualitygate.wait=true` | Scanner waits for SonarCloud's verdict and **fails the build** if the quality gate fails. Without it, the scan uploads results and the build passes regardless. | |
| `when { branch 'main' }` | Only on main: MR builds test but don't publish. | `when { tag 'v*' }`, `when { changeRequest() }`, `when { expression { … } }`. |
| Kaniko `--destination … --cache=true` | Builds the image **without a Docker daemon** (no privileged Docker-in-Docker on the cluster), pushes to ECR, caches layers in the registry. | Alternatives: BuildKit (`docker buildx`), Buildah. |
| `input message:, submitter:` | Manual approval; only the named group may approve. Pauses the build (ideally **outside** an agent, so no executor is held: put `input` in a stage-level `input { }` directive). | |
| The GitOps step | CI doesn't touch the cluster. It **commits the new tag** to the config repo; Argo CD deploys it. | |
| `yq -i '.image.tag = strenv(IMAGE_TAG)' values.yaml` | `yq` = jq for YAML. `-i` = edit the file in place. `strenv(X)` = read env var X as a string (so a SHA like `1234567` isn't turned into a number). Without `-i` yq only prints the result to stdout and the file is unchanged. | `sed -i "s/tag: .*/tag: $IMAGE_TAG/"` works but breaks on YAML structure; yq understands keys. |
| `post { failure / always }` | Runs after stages: notify on failure, always publish test results. | `success`, `unstable`, `cleanup`, `changed`. |

### 3.3 Your Koko story, told properly (memorise the structure)

> **Before:** "At Koko, a merge to Bitbucket triggered a Jenkins pipeline that built the image, ran lint and tests, then deployed to dev, stage and prod with a manual approval at each stage, and Jenkins ran the deploy commands against the cluster. A release took about **10 minutes** of pipeline time plus waiting, and Jenkins held cluster credentials."
>
> **What I changed:** "We moved deployment to **Argo CD**. Jenkins now only builds, tests, pushes the image to ECR and **bumps the image tag in the GitOps repo**. Argo CD, running inside each EKS cluster, sees the commit and syncs. Promotion between environments is a Git change, reviewed and auditable."
>
> **Result:** "Deploy time went from **10 minutes to about 2**, Jenkins no longer needs cluster-admin credentials, and **rollback is a git revert**. Argo CD also shows drift: if someone kubectl-edits prod, it shows OutOfSync and self-heal puts it back."

Follow-ups they may ask, and answers:

- *"Why was it faster?"* "The deploy part no longer waits on a Jenkins executor and sequential shell steps; Argo CD applies the manifests directly, and only changed resources are synced."
- *"How did you handle secrets with GitOps?"* "Secrets never went into Git. App secrets stayed in **AWS Secrets Manager** and were pulled into the cluster (Secrets Store CSI driver / External Secrets pattern); Git held only references." [Use the mechanism you actually used; if unsure, say "integrated Secrets Manager with Kubernetes", exactly as your resume says.]
- *"What if Argo CD is down?"* "Running workloads aren't affected: Argo CD only reconciles. Deploys pause until it's back. It runs with HA replicas in the cluster."

---

## 4. GitLab CI (you used it at Perfios)

### 4.1 Concepts

| Concept | Meaning |
|---|---|
| `.gitlab-ci.yml` | Pipeline definition at the repo root. |
| **Stages** | Ordered phases. Jobs in the same stage run in parallel; next stage starts when the previous finishes (unless `needs:`). |
| **Jobs** | The unit of work: a `script:` run on a runner. |
| **Runners** | Agents. **Shared** (GitLab.com) or **self-hosted** (registered with a token). Executors: `shell`, `docker`, `kubernetes`, `docker-autoscaler`. |
| `needs:` | Builds a **DAG**: a job starts as soon as the jobs it needs finish, ignoring stage order. Speeds pipelines up. |
| `rules:` | When a job runs (branch, MR, changed files, variables). Replaces older `only/except`. |
| **cache vs artifacts** | **cache** = speed-up, best effort, shared between pipelines (dependencies). **artifacts** = job output passed to later jobs and downloadable (build output, test reports). Classic interview question. |
| **Variables** | Project/group CI/CD variables; mark **masked** (hidden in logs) and **protected** (only available on protected branches/tags, so a feature branch can't steal the prod key). |
| **Environments** | `environment: production` tracks deployments, enables rollback buttons, protected environments require approval. |
| `include:` / `extends:` | Reuse templates across repos (like Jenkins shared libraries). |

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

| Line | Meaning | Without it |
|---|---|---|
| `$CI_REGISTRY_IMAGE`, `$CI_COMMIT_SHORT_SHA` | Predefined variables: the project's registry path; the 8-char commit SHA. | You'd hard-code paths and tags, and tags like `latest` get overwritten. |
| `interruptible: true` | Lets GitLab auto-cancel redundant pipelines (with the project setting on). | Five quick pushes = five full pipelines queued. |
| `cache: key: files:` | Cache key = hash of `requirements.txt`. | Fixed key: stale caches; no cache: every job downloads all packages. |
| `artifacts: when: always` + `reports: junit` | Keep the report even when tests fail, and show failures in the MR UI. | Failed tests visible only in raw logs. |
| `services: [docker:27-dind]` | Starts a Docker daemon side container for `docker build`. Needs a **privileged** runner: a security concern; Kaniko/BuildKit rootless avoid it. | `docker build` fails: no daemon. |
| `needs: [unit-tests]` | DAG edge. | Runs strictly by stage order. |
| `rules: - if: … == $CI_DEFAULT_BRANCH` | Only on main. | Every branch pushes images and could deploy. |
| `docker login --password-stdin` | Reads the password from stdin, so it doesn't appear in the process list or shell history. | `-p "$PASS"` works but prints a warning and exposes the secret in `ps`. |
| `when: manual` | Job waits for a click. Combine with **protected environment** so only maintainers can click. | Auto-deploy to prod on every merge. |

### 4.3 Your Perfios story

> "At Perfios I built and maintained **GitLab CI/CD** pipelines for build, test and deploy, and coordinated releases across Dev, UAT and Prod. Infrastructure was **Terraform** (EC2, RDS, Route 53, ELB, Auto Scaling, VPC) and instance setup was **Ansible**, which took environment setup from **2 hours to 20 minutes**. The pipeline pattern was: test stage on every merge request, build on main, and deploy to UAT automatically and to prod with a manual job."

Don't add tools that weren't there.

---

## 5. GitHub Actions: concept transfer from GitLab CI

**Say first:** "I haven't run Actions in production, but it maps one-to-one onto GitLab CI." Then show the map and write the workflow.

| GitLab CI | GitHub Actions | Jenkins |
|---|---|---|
| `.gitlab-ci.yml` | `.github/workflows/<name>.yml` (many files allowed) | `Jenkinsfile` |
| pipeline | workflow run | build |
| stage | (no stages) jobs run **in parallel by default**; order with `needs:` | stage |
| job | job (`jobs.<id>`) | stage/steps |
| `script:` line | `steps: - run:` | `sh` |
| `include:` templates | **reusable workflows** (`workflow_call`) and **actions** (`uses: owner/repo@ref`) | shared library |
| runner (shared/self-hosted) | `runs-on: ubuntu-latest` (GitHub-hosted) or `self-hosted` labels; also `macos-*` hosted runners (relevant for iOS builds) | agent label |
| CI/CD variables (masked, protected) | **secrets** (repo/org/**environment**) and **variables** | credentials |
| protected environment + manual job | **environment** with required reviewers | `input` |
| `rules:` | `on:` (push, pull_request, workflow_dispatch, schedule, tags) + `if:` | `when` |
| artifacts | `actions/upload-artifact` / `download-artifact` | `archiveArtifacts` |
| cache | `actions/cache` or built-in caching in setup actions | plugin/volume |
| `CI_JOB_TOKEN` | `GITHUB_TOKEN` (scoped with `permissions:`) | |

### 5.1 A workflow: test → build → push to ECR with OIDC (no stored AWS keys)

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

| Piece | Meaning |
|---|---|
| `on: push: branches: [main]` + `pull_request` | Run on PRs (tests only) and on main (tests + push). |
| top-level `permissions: contents: read` | `GITHUB_TOKEN` gets only read access unless a job asks for more. Default permissions can be broader; set this explicitly. |
| `needs: test` | `build-push` waits for `test`. Without it both jobs start at once. |
| `if: github.ref == 'refs/heads/main'` | Skip on PRs. |
| `environment: production` | Uses that environment's secrets and protection rules (reviewers, wait timer, branch restriction). |
| `id-token: write` | Lets the job get a short-lived **OIDC token** from GitHub. AWS IAM trusts GitHub's OIDC provider; the role's trust policy limits which repo/branch can assume it (`token.actions.githubusercontent.com:sub` = `repo:acme/sealing-api:ref:refs/heads/main`). **No long-lived AWS access keys stored anywhere.** |
| `configure-aws-credentials` | Exchanges the OIDC token for temporary AWS credentials (STS `AssumeRoleWithWebIdentity`). |
| `${GITHUB_SHA::7}` | Bash substring: first 7 characters of the commit SHA. `${var:offset:length}` with offset omitted. |

**The same OIDC idea exists in GitLab** (`id_tokens:` keyword) and in Jenkins (via plugins). Say: "Whichever CI tool, I'd use OIDC federation to assume a scoped IAM role rather than storing access keys."

### 5.2 Security point that impresses a security company: pin third-party actions

- `uses: owner/action@v4` points to a **tag**, and tags can be **moved**. In **March 2026** attackers force-pushed **76 of 77 tags of `aquasecurity/trivy-action`** and all tags of `setup-trivy` to malicious code that dumped runner memory and stole CI secrets (CVE-2026-33634). [Certain] [GitHub advisory GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23). A year earlier (March 2025) `tj-actions/changed-files` was compromised the same way [Certain].
- **Fix:** pin to a full commit SHA: `uses: aquasecurity/trivy-action@<40-char-sha> # v0.35.0`, let Dependabot/Renovate bump the SHAs, restrict which actions are allowed at org level, give `GITHUB_TOKEN` minimal `permissions:`, and **rotate secrets** if a compromised action ran.
- The same lesson applies to Jenkins plugins and GitLab `include:` from remote URLs: pin versions, review updates.

> "Even a security scanner can be the attack vector: the Trivy action compromise this March is the reason I'd pin actions by SHA and use OIDC instead of stored keys, so a stolen runner token is short-lived and scoped."

---

## 6. Argo CD / GitOps in depth

| Concept | Meaning |
|---|---|
| **Application** | A CRD: "sync *this path* of *this repo* at *this revision* to *this cluster/namespace*". |
| **Sync status** | Synced / **OutOfSync** (live differs from Git). |
| **Health status** | Healthy / Progressing / Degraded / Missing (based on resource status, e.g. Deployment rollout). |
| **Auto-sync** | Apply Git changes automatically. **`prune: true`** deletes resources removed from Git. **`selfHeal: true`** reverts manual changes made in the cluster. |
| **App of apps / ApplicationSet** | One app that creates others; ApplicationSet generates apps per cluster/env from a template (useful for Seoul + India + Jakarta stacks). |
| **Sync waves / hooks** | Order resources (`argocd.argoproj.io/sync-wave: "-1"` for a DB migration Job before the Deployment). PreSync/PostSync hooks. |
| **Rollback** | Preferred: `git revert` the commit (Git stays the truth). `argocd app rollback` works but then auto-sync must be off or Git will win again. |
| **Pull vs push** | Argo CD pulls from Git inside the cluster: no cluster credentials in CI, works for private clusters. |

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

**Your Mixxi story connects here:** "On Mixxi, our custom NodeClass was named `default`, the same name as EKS Auto Mode's built-in NodeClass. Auto Mode kept resetting it and Argo CD kept re-applying ours, so they fought forever: the app flipped OutOfSync. We traced it to the name collision; I implemented the fix by renaming it to an environment-specific NodeClass and pointing the NodePools at it. Lesson: GitOps self-heal plus a controller that also owns the object = a loop. Never let two controllers own the same resource."

---

## 7. Deployment strategies

| Strategy | How | Pros | Cons | In Kubernetes |
|---|---|---|---|---|
| **Recreate** | Stop all old, start new | Simple, no two versions at once | Downtime | `strategy: Recreate` |
| **Rolling** | Replace pods gradually | No downtime, default | Two versions live during rollout; slow rollback | `RollingUpdate` with `maxSurge`, `maxUnavailable` |
| **Blue/green** | Full new stack, switch traffic at once | Instant switch and rollback | 2× resources | Two Deployments, switch Service selector; Argo Rollouts `blueGreen` |
| **Canary** | Send 5% → 25% → 100% to new version, watch metrics | Limits blast radius | Needs traffic splitting + metrics | Argo Rollouts / Flagger with ingress or mesh weights, analysis on Prometheus error rate |
| **Feature flags** | Deploy dark, enable per user | Decouples deploy from release | Flag debt | App-level |

`maxSurge: 25%, maxUnavailable: 0` = always keep full capacity, add up to 25% extra pods during rollout. Rollout safety needs **readiness probes**: without them, Kubernetes sends traffic to pods that aren't ready and a bad version takes full traffic. `kubectl rollout undo deployment/x` reverts to the previous ReplicaSet (but with GitOps, revert in Git).

---

## 8. Mobile / SDK build pipelines (their world; show you thought about it)

[Likely] what their own pipelines involve. Frame these as "here's how I'd approach it", not experience:

| Concern | Approach |
|---|---|
| Android build | Gradle with a cached `~/.gradle` (cache key = hash of `*.gradle*` + wrapper props), `./gradlew assembleRelease` / `bundleRelease` (AAB). JDK version pinned in the CI image. |
| Android signing | The **keystore** and its passwords are the crown jewels: if leaked, anyone can ship "your" app update. Store in a secret store (Secrets Manager / Jenkins credentials file), inject only in the signing job, never in the repo; Play App Signing keeps the real app-signing key at Google with only an upload key in CI. |
| Sealing step | After build: call `sealing.jar` with the auth key from secrets, `-deploymode test` for QA builds, `release` for store builds; then re-sign (or `registered_key`). Verify the signature with `apksigner verify --print-certs`. |
| iOS | Needs **macOS** runners (Xcode). Hosted macOS runners or self-hosted Mac minis/EC2 Mac instances. Code signing certificates + provisioning profiles, typically via **fastlane match** (encrypted in a private repo/S3). |
| SDK artifacts | Versioned (semver), published to Maven repository / CocoaPods / SPM; changelog; reproducible builds. |
| Native code | NDK/C++ builds for several ABIs (arm64-v8a, armeabi-v7a, x86_64): matrix builds. |
| Speed | Build cache, parallel matrix, only rebuild changed modules, ephemeral agents that scale to zero at night. |

---

## 9. Making a slow pipeline fast (common question)

1. **Measure first**: which stage takes the time? (Jenkins stage view / GitLab job durations.)
2. **Cache dependencies** keyed on lock files.
3. **Docker layer caching**: order the Dockerfile so dependency installs come before `COPY . .`; use BuildKit cache (`--cache-from`, registry cache).
4. **Parallelise**: split tests, matrix builds, `needs:` DAG.
5. **Run only what changed**: path rules (`rules: changes:`), monorepo affected-targets.
6. **Fail fast**: cheap checks first.
7. **Faster runners / autoscaling agents**; avoid queueing.
8. **Move deploy out of CI** to GitOps (your 10 → 2 min).

---

## 10. Likely questions with model answers

**Q1. Walk me through a CI/CD pipeline you built.** → Koko story (§3.3) in the before/what/result shape. 60-90 seconds, then stop.

**Q2. Difference between continuous delivery and continuous deployment?** → Delivery: always deployable, prod needs approval. Deployment: auto to prod. "For BFSI customers I'd expect delivery with an approval gate."

**Q3. How do you manage secrets in pipelines?** → Never in code or the pipeline file. CI secret store (Jenkins Credentials, GitLab masked+protected variables, GitHub environment secrets), scoped to the jobs/branches that need them; for cloud access, OIDC federation to short-lived role credentials; app secrets in AWS Secrets Manager, pulled at runtime. Rotate; audit with CloudTrail.

**Q4. A build passes locally but fails in CI. How do you debug?** → Compare environments: tool versions (pin them in the CI image), env vars/secrets missing on that branch (protected variables!), clean checkout vs local untracked files, caches (clear and rerun), network access from runners, file path case sensitivity, timezone/locale. Reproduce by running the CI image locally: `docker run -it <ci-image> bash`.

**Q5. How do you roll back a bad deployment?** → GitOps: `git revert` the tag bump → Argo CD syncs the old version. Kubernetes native: `kubectl rollout undo`. Database migrations must be backward compatible (expand/contract) or rollback breaks; that's the hard part.

**Q6. Jenkins controller is slow / disk full.** → Builds running on the controller (set executors to 0), no build discarder, huge workspaces, too many plugins, JVM heap. Fix with log rotation, ephemeral agents, `JAVA_OPTS` heap sizing, plugin cleanup, backup of `$JENKINS_HOME`.

**Q7. cache vs artifacts in GitLab?** → Cache: speed-up between pipelines, may be missing. Artifacts: guaranteed output passed to later jobs in the same pipeline, downloadable, expires.

**Q8. How do you prevent a feature branch from deploying to prod or reading prod secrets?** → Protected branches + protected variables/environments, rules on branch, required reviewers, OIDC trust policy restricted to `ref:refs/heads/main`.

**Q9. How would you build CI for an Android SDK + a backend service in one company?** → Two pipeline templates (shared library / reusable workflow), Android: Gradle cache, unit tests, lint, build AAR, sign, publish to Maven repo; backend: test, SAST, image build, scan, push, GitOps deploy. Common: secrets in a vault, SHA-pinned actions, artifact versioning, Slack notifications.

**Q10. What is GitOps and why use it?** → Desired state in Git, agent in cluster reconciles. Benefits: audit trail, easy rollback, drift detection, no cluster credentials in CI, same process for every env. Your 10 → 2 min.

**Q11. How do you version artifacts?** → Immutable tag = commit SHA for every build; semver tag (`v1.4.0`) for releases, mapped to the same digest. Never deploy `latest`. ECR tag immutability on.

**Q12. Your pipeline needs to deploy to Seoul and Mumbai regions.** → Build once, push to ECR in one region with **ECR cross-region replication** to the other (or push to both); GitOps repo has an overlay per region; ApplicationSet generates one Argo CD Application per cluster; roll out region by region (canary region first), watch metrics, then the next.
