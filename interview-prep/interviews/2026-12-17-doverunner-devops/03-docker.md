# 03 · Docker: images, Dockerfiles, security, debugging

![Multi-stage build: a fat builder stage, a small runtime stage, and the layer cache order](diagrams/dv-03-docker-multistage.drawio.svg)

**What you can show from your own work:**

- Your resume says you "engineered lightweight and secure Docker images through optimized layering and minimal base images, achieving **30-40% reduction in image size**" at Koko.
- You moved Koko from **Docker Swarm to EKS**.

**Questions to expect:** "How did you reduce image size?", "Write a Dockerfile", "A container keeps restarting, how do you debug it?" and "What is the difference between CMD and ENTRYPOINT?"

---

## 1. What a container really is (one-minute theory)

- A container is **a normal Linux process** with some isolation around it. It is not a small virtual machine.
- **Namespaces** control what the process can **see**. There is one namespace for each kind of resource:
  - PID: it has its own process tree, and inside it, it is PID 1.
  - NET: it has its own network interfaces, IP address and ports.
  - MNT: it has its own view of the filesystem.
  - UTS: it has its own hostname.
  - IPC, USER (maps user IDs) and cgroup.
- **cgroups** (control groups) limit what the process can **use**: CPU, memory, number of processes, and disk I/O. If the process uses more memory than its cgroup limit, the kernel's OOM killer kills it. The exit code is **137** (128 plus signal 9, SIGKILL), and Docker shows `OOMKilled: true`.
- **Union filesystem (overlay2).** An image is a stack of read-only layers. A running container adds one thin **writable layer** on top. When you delete the container, its writable layer is deleted too, so keep data in volumes.
- **Image vs container.** An image is a template (layers plus config). A container is a running instance of that image.
- **Runtime chain.** The `docker` CLI talks to `dockerd`. `dockerd` talks to `containerd`. `containerd` calls `runc`, which creates the namespaces and cgroups and starts the process. Kubernetes talks to **containerd** directly through CRI, because dockershim was removed in Kubernetes 1.24.

**VM vs container.** A VM virtualises hardware and runs its own kernel. This gives strong isolation, but a VM is gigabytes in size and takes tens of seconds to boot. Containers share the host's kernel. They are light (megabytes) and start in milliseconds, but isolation is weaker: a kernel exploit can escape from every container on that host.

---

## 2. A production Dockerfile (Python API), every line explained

```dockerfile
# syntax=docker/dockerfile:1
# ---- stage 1: build dependencies ----
FROM python:3.12-slim AS builder
WORKDIR /app
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential \
 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---- stage 2: runtime ----
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --system --uid 10001 --no-create-home app
WORKDIR /app
COPY --from=builder /install /usr/local
COPY --chown=app:app src/ ./src/
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request,sys; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=2)" || exit 1
ENTRYPOINT ["python", "-m", "uvicorn", "src.main:app"]
CMD ["--host", "0.0.0.0", "--port", "8080"]
```

**What each line does, and what goes wrong without it:**

- **`# syntax=docker/dockerfile:1`** tells Docker to use the latest stable Dockerfile parser, so you get BuildKit features such as cache mounts. Without it, you only get the older parser's features.
- **`FROM python:3.12-slim AS builder`** picks the base image and names this stage `builder`. **Pin the version.** Pinning by digest (`@sha256:…`) is even better. If you use `python:latest`, the image can change without warning and builds are not reproducible.
- **`WORKDIR /app`** creates the working directory and moves into it. You cannot use `RUN cd /app` for this, because each `RUN` starts a new shell and the `cd` is lost.
- **`apt-get update && apt-get install … && rm -rf /var/lib/apt/lists/*`** is written as **one** `RUN`. This keeps the update and the install in the same layer, and deletes the apt package index in that same layer.
  - If `apt-get update` is a separate `RUN`, Docker caches it, the index goes stale, and later installs fail with "package not found".
  - If you delete files in a *later* `RUN`, the image does not get smaller, because the files still exist in the earlier layer.
- **`--no-install-recommends`** installs only the packages that are required, not the "recommended" extras. Without it you often get 2 to 3 times more packages.
- **`build-essential` only in the builder stage.** These compilers are needed to build Python wheels, but they are **not copied** into the runtime stage. Shipping gcc in production means a bigger image, more CVEs, and more tools for an attacker.
- **`COPY requirements.txt .` comes before `COPY src/`.** This uses the layer cache: dependencies are reinstalled only when `requirements.txt` changes. If you copy all the source code first, every code change reinstalls every dependency, and builds become slow.
- **`pip install --no-cache-dir --prefix=/install`** keeps pip's download cache out of the layer, which saves tens of MB. It installs into a separate folder that is easy to copy into the next stage.
- **The second `FROM`** starts a **clean** stage. Only what you copy with `COPY --from` makes it into the final image. This is what makes a multi-stage image small.
- **`ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1`** stops Python from writing `.pyc` files, and sends logs to stdout immediately. Then `docker logs` and `kubectl logs` show them in real time. Without it, logs appear late or are lost when the app crashes.
- **`useradd --system --uid 10001` and `USER 10001`** make the app run as a **non-root** user with a numeric UID. Kubernetes `runAsNonRoot` can only verify a numeric UID. If the app runs as root and an attacker escapes the container, they are root on the node.
- **`COPY --chown=app:app`** makes the app user own the files. Without it, the files are owned by root and the app may not be able to write where it needs to.
- **`EXPOSE 8080`** is **documentation only**. It does not publish the port. You still need `-p 8080:8080`, or a Service in Kubernetes.
- **`HEALTHCHECK`** makes Docker mark the container `unhealthy` after the command fails 3 times. **Kubernetes ignores HEALTHCHECK** and uses its own probes instead.
- **`ENTRYPOINT [...]` with `CMD [...]`.** ENTRYPOINT is the program to run. CMD gives its default arguments, which you can override, for example with `docker run image --port 9090`.
  - The **exec form** (JSON array) makes the app itself PID 1, so it receives SIGTERM directly.
  - The **shell form** (`CMD python app.py`) runs the app through `/bin/sh -c`. Then the shell is PID 1 and may not pass SIGTERM on to the app. The app is killed after the grace period (10 seconds by default in Docker, 30 seconds in Kubernetes) instead of shutting down cleanly.

### CMD vs ENTRYPOINT vs RUN (asked constantly)

- **`RUN`** runs at **build** time and creates a layer. It cannot be overridden at run time.
- **`CMD`** runs when the container starts. It is the default command or the default arguments. Anything you write after the image name in `docker run` replaces it.
- **`ENTRYPOINT`** runs when the container starts. It is the fixed program. You can only replace it with `docker run --entrypoint`.
- **When both are set**, ENTRYPOINT is the program and CMD supplies its default arguments.

### COPY vs ADD

`COPY` copies local files. `ADD` can also unpack local tar archives and download from URLs. **Prefer COPY**, because it is predictable. `ADD <url>` downloads without checking a checksum by default, and it does not cache well.

---

## 3. How you cut image size by 30-40% (your story, with the technique list)

**What to say:**

> "At Koko our images were built on full base images with build tools left inside. I moved them to **multi-stage builds** and **slim/minimal base images**, ordered layers so dependencies are cached before source code, combined RUN steps and cleaned package caches in the same layer, and added a **.dockerignore** so `.git`, test data and local env files never entered the build context. That cut image size by **30 to 40%**, which made pulls faster on new nodes and deploys quicker, and reduced the CVE count because there was less software in the image."

**The techniques, from the biggest effect to the smallest:**

1. **Multi-stage builds.** This is the biggest win for compiled languages, because the Go or Java build tools stay behind in the builder stage.
2. **A smaller base image.** `python:3.12` is about 1 GB. `python:3.12-slim` is about 150 MB. Distroless is about 50 MB and has no shell. Alpine is small too, but it uses the **musl** C library instead of glibc, so Python wheels and glibc binaries may break or need to be compiled. [Likely: the sizes are approximate.]
3. **A .dockerignore file** listing `.git`, `node_modules`, `*.log`, `.env` and `tests/`. This makes the build context smaller and stops secrets from leaking into layers.
4. **Fewer and cleaner layers.** Clean up inside the same `RUN` that created the files.
5. **No development dependencies in the runtime image.** Use `npm ci --omit=dev`, and install only the production requirements with pip.
6. **Measure it.** `docker history <image>` shows the size of each layer, and `dive <image>` lets you explore where space is wasted.

### Go example (relevant to the JD's Go line): from ~800 MB to ~10 MB

```dockerfile
FROM golang:1.23 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -ldflags="-s -w" -o /out/healthcheck .

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/healthcheck /healthcheck
ENTRYPOINT ["/healthcheck"]
```

- **`CGO_ENABLED=0`** builds a pure-Go static binary that needs no C library. That is why it can run on `distroless/static`, or even on `scratch`. If cgo is on, the binary links to glibc dynamically and fails on scratch with "no such file or directory".
- **`-ldflags="-s -w"`** removes the symbol table (`-s`) and the DWARF debug information (`-w`), which makes the binary smaller.
- **The `:nonroot` tag** makes the distroless image run as UID 65532.
- The Go version above is only an example. Use the current one.

---

## 4. Commands you must know cold (with the flags)

```bash
docker build -t sealing-api:1.4.0 --target builder --build-arg PY=3.12 --no-cache .
```

- **`-t name:tag`** gives the image a name and tag.
- **`--target builder`** stops the build at that stage, which is useful for debugging one stage.
- **`--build-arg`** passes values to `ARG` lines. **Never use it for secrets**, because build args are visible in `docker history`. For secrets, use BuildKit: `--secret id=npmrc,src=$HOME/.npmrc` together with `RUN --mount=type=secret,id=npmrc …`.
- **`--no-cache`** ignores the layer cache and rebuilds every step.
- **`.`** is the build context: everything in this folder is sent to the Docker daemon, except what .dockerignore excludes.

```bash
docker run -d --name api -p 8080:8080 -e LOG_LEVEL=debug \
  --memory 512m --cpus 1 --restart unless-stopped \
  -v api-data:/data --read-only --tmpfs /tmp sealing-api:1.4.0
```

- **`-d`** runs the container in the background (detached).
- **`-p host:container`** publishes a container port on the host.
- **`-e`** sets an environment variable.
- **`--memory 512m`** sets the cgroup memory limit. Going over it causes an OOM kill with exit code 137.
- **`--cpus 1`** sets the CPU quota.
- **`--restart unless-stopped`** restarts the container after a failure or a reboot, unless you stopped it yourself. The other options are `no`, `on-failure[:N]` and `always`.
- **`-v name:/path`** mounts a named volume, so the data survives when the container is removed.
- **`--read-only`** makes the root filesystem read-only, for security. **`--tmpfs /tmp`** then gives the app a writable `/tmp` in memory.

**Debug commands:**

- **`docker ps -a`** lists all containers, including stopped ones, with their exit status. Without `-a` it shows only running containers, so a crashed container seems to "disappear".
- **`docker logs -f --tail 100 api`** shows the last 100 log lines and keeps following new ones. The app must log to stdout or stderr for this to work.
- **`docker inspect api --format '{{.State.ExitCode}} {{.State.OOMKilled}}'`** shows the exit code and whether the OOM killer stopped it. `--format` uses a Go template to pick fields out of the large JSON output.
- **`docker exec -it api sh`** opens a shell inside a running container. `-i` keeps input open and `-t` gives you a terminal. Distroless images have no shell, so use `docker debug`, or an ephemeral debug container in Kubernetes.
- **`docker stats`** shows live CPU and memory use for each container.
- **`docker history --no-trunc img`** shows every layer, its size, and the command that created it. It also reveals build args that leaked.
- **`docker system df`** shows the disk used by images, containers and volumes. **`docker system prune -a --volumes`** cleans up. `-a` removes all unused images, not only the dangling (untagged) ones. `--volumes` also removes unused volumes, which **can delete data**.

### Exit codes (interviewers love these)

| Code | Meaning |
|---|---|
| 0 | A clean exit. For a long-running service this is still a problem, because it means the main process ended. |
| 1 | An application error. |
| 125 / 126 / 127 | 125: `docker run` itself failed. 126: the command is not executable. 127: **the command was not found** (a typo in CMD, or a binary missing from a slim image). |
| 137 | SIGKILL (128 + 9). Either an **OOM kill**, or the container was killed after the stop grace period. |
| 139 | SIGSEGV (128 + 11), a segmentation fault. |
| 143 | SIGTERM (128 + 15), a normal request to stop. |

---

## 5. Networking and storage

**Network drivers:**

- **`bridge`** (the default) connects containers on one host. A **user-defined bridge** also gives you DNS by container name. The default bridge does not.
- **`host`** shares the host's network namespace. There is no isolation and no port mapping, but performance is the best.
- **`none`** gives no network at all.
- **`overlay`** connects containers across several hosts, and is used by Swarm. From your Swarm work, you know overlay networks and the routing mesh.

**Storage types:**

- A **named volume** (`-v data:/data`) is managed by Docker and survives the container. It is the best choice for database data.
- A **bind mount** (`-v /host/path:/path`) mounts a folder from the host. It is used for hot-reload in development and for config files.
- **tmpfs** lives in memory and is gone when the container stops. It is used for secrets and scratch files.

---

## 6. Docker Swarm → Kubernetes (your migration; be ready for "why?")

How each Swarm idea maps to Kubernetes:

| Swarm | Kubernetes equivalent |
|---|---|
| service | Deployment + Service |
| stack (compose file) | Helm chart / Kustomize |
| overlay network + routing mesh | CNI (VPC CNI on EKS) + Service/Ingress (ALB) |
| `docker secret` | Secret (+ Secrets Manager integration) |
| replicas | ReplicaSet replicas + HPA |
| manager/worker nodes | control plane (managed by EKS) / worker nodes |

**Why you migrated (what to say):** "Swarm was simple but limited. It had no autoscaling like HPA, a smaller ecosystem, and weaker integration with AWS for load balancers, IAM for pods and a managed control plane. EKS gave us a managed control plane, HPA, ALB integration, IAM roles for pods, and a standard toolset: Helm, Argo CD and the Prometheus operator. We standardised deployments for each environment and right-sized resources during the move, which cut infrastructure cost by 20 to 30%."

---

## 7. Likely questions with model answers

**Q1. How did you reduce image size?**
Tell the story in §3.

**Q2. A container starts and exits immediately. What do you do?**
Run `docker ps -a` to see the exit code, then `docker logs`.

- Exit code 0 means the main process finished. For example, the app started a daemon in the background, or CMD is a script that ends. The main process must stay in the foreground.
- Exit code 127 means the binary is missing.
- Exit code 1 means an application error, such as a missing environment variable or config.

To look around inside, override the entrypoint: `docker run -it --entrypoint sh image`.

**Q3. A container is OOMKilled. What do you do?**
Confirm it with `inspect`: OOMKilled is true and the exit code is 137. Check the real memory use with `docker stats`. Look for memory leaks, and check whether the JVM heap is bigger than the limit (set `-XX:MaxRAMPercentage`). Then raise the limit or fix the app.

**Q4. How do you secure Docker images?**
Use a minimal base image and a non-root user. Pin versions or digests. Keep secrets out of layers by using BuildKit secrets. Scan images in CI with Trivy or ECR scanning. Make the root filesystem read-only and drop Linux capabilities (`--cap-drop ALL`). Sign images, and rebuild them regularly to pick up base-image patches.

**Q5. Why is my build slow?**
Usually the cache is being broken. Common causes are `COPY . .` before the dependency install, an `ARG` that changes early in the file, and `.git` inside the build context. Fix the order of the steps and add a .dockerignore. Use BuildKit cache mounts (`RUN --mount=type=cache,target=/root/.cache/pip pip install …`) and a registry cache in CI.

**Q6. What is the difference between an image layer and a container layer?**
Image layers are read-only and shared by all containers that use the image. Each container gets its own thin writable layer, which uses copy-on-write.

**Q7. What happens on `docker stop`?**
Docker sends SIGTERM to PID 1 and waits for the grace period (10 seconds by default). Then it sends SIGKILL. The app should catch SIGTERM, finish the requests it is handling, and close its connections.

**Q8. What is the difference between `docker run` and `docker exec`?**
`docker run` creates a new container from an image. `docker exec` runs a command inside a container that is already running.
