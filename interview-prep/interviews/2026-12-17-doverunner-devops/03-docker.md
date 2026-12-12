# 03 · Docker: images, Dockerfiles, security, debugging

![Multi-stage build: a fat builder stage, a small runtime stage, and the layer cache order](diagrams/dv-03-docker-multistage.drawio.svg)

**Your evidence:** "Engineered lightweight and secure Docker images through optimized layering and minimal base images, achieving **30-40% reduction in image size**" (Koko), and the **Docker Swarm → EKS** migration. Expect: "How did you reduce image size?", "write a Dockerfile", "container keeps restarting, debug it", "CMD vs ENTRYPOINT".

---

## 1. What a container really is (one-minute theory)

- A container is **a normal Linux process** with isolation, not a small VM.
- **Namespaces** isolate what it can **see**: PID (own process tree, it is PID 1), NET (own interfaces, IP, ports), MNT (own filesystem view), UTS (hostname), IPC, USER (UID mapping), cgroup.
- **cgroups** limit what it can **use**: CPU, memory, PIDs, I/O. When memory exceeds the cgroup limit, the kernel's OOM killer kills it → exit code **137** (128 + signal 9 SIGKILL), `OOMKilled: true`.
- **Union filesystem (overlay2)**: the image is read-only layers stacked; the container adds one thin **writable layer** on top. Delete the container → the writable layer is gone (use volumes for data).
- **Image vs container**: image = template (layers + config), container = a running instance of it.
- **Runtime chain**: `docker` CLI → `dockerd` → `containerd` → `runc` (creates namespaces/cgroups, starts the process). Kubernetes talks to **containerd** directly through CRI (dockershim removed in 1.24).

**VM vs container:** a VM virtualises hardware and runs its own kernel (strong isolation, GBs, boots in tens of seconds); containers share the host kernel (light, MBs, start in ms, weaker isolation: a kernel exploit escapes all containers on the host).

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

| Line | What it does | Why / without it |
|---|---|---|
| `# syntax=docker/dockerfile:1` | Use the latest stable Dockerfile frontend (BuildKit features like cache mounts). | Older parser features only. |
| `FROM python:3.12-slim AS builder` | Base image + names the stage `builder`. **Pin the version** (better: pin by digest `@sha256:…`). | `python:latest` changes under you; builds aren't reproducible. |
| `WORKDIR /app` | Sets and creates the working dir. | `RUN cd /app` doesn't persist between `RUN` lines (each RUN is a new shell). |
| `apt-get update && install … && rm -rf /var/lib/apt/lists/*` | In **one** `RUN`, so update and install are in the same layer, and the apt index is deleted in that same layer. | Separate `RUN apt-get update` gets cached and goes stale ("package not found" later). Deleting in a *later* RUN doesn't shrink the image: the files still exist in the earlier layer. |
| `--no-install-recommends` | Install only required packages, not "recommended" extras. | Often 2-3× more packages. |
| `build-essential` only in builder | Compilers needed to build wheels; **not copied** into runtime. | Shipping gcc in prod = bigger image, more CVEs, more attacker tools. |
| `COPY requirements.txt .` **before** `COPY src/` | Layer cache: dependencies only reinstall when requirements change. | Copying all source first = any code change reinstalls every dependency (slow builds). |
| `pip install --no-cache-dir --prefix=/install` | No pip cache in the layer; install into a separate prefix that's easy to copy. | pip cache adds tens of MB. |
| Second `FROM` | Starts a **clean** stage; only what you `COPY --from` survives. This is what makes multi-stage small. | |
| `ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1` | No `.pyc` files; logs flushed immediately to stdout (so `docker logs`/`kubectl logs` show them in real time). | Logs appear late or get lost on crash. |
| `useradd --system --uid 10001` + `USER 10001` | Run as **non-root** with a numeric UID (Kubernetes `runAsNonRoot` can verify numeric UIDs). | Root in container + a container escape = root on the node. |
| `COPY --chown=app:app` | Files owned by the app user. | Root-owned files; app can't write where it needs to. |
| `EXPOSE 8080` | **Documentation only**; doesn't publish the port. | Still need `-p 8080:8080` / a K8s Service. |
| `HEALTHCHECK` | Docker marks the container `unhealthy` when the command fails 3 times. **Kubernetes ignores it**; it uses its own probes. | |
| `ENTRYPOINT [...]` + `CMD [...]` | ENTRYPOINT = the executable; CMD = default arguments, overridable at `docker run image --port 9090`. **Exec (JSON) form** makes the app PID 1 and receive SIGTERM directly. | Shell form (`CMD python app.py`) runs `/bin/sh -c`, the shell is PID 1 and may not forward SIGTERM → app killed after the grace period (10 s Docker default, 30 s K8s) instead of shutting down cleanly. |

### CMD vs ENTRYPOINT vs RUN (asked constantly)

| | When it runs | Overridden by |
|---|---|---|
| `RUN` | At **build** time, creates a layer | n/a |
| `CMD` | At container start; default command/args | Anything after the image name in `docker run` |
| `ENTRYPOINT` | At container start; the fixed executable | `docker run --entrypoint` |
| Both | ENTRYPOINT + CMD as default args | |

### COPY vs ADD

`COPY` copies local files. `ADD` also extracts local tar archives and can fetch URLs. **Prefer COPY**: predictable; `ADD <url>` downloads without checksum by default and isn't cached well.

---

## 3. How you cut image size by 30-40% (your story, with the technique list)

> "At Koko our images were built on full base images with build tools left inside. I moved them to **multi-stage builds** and **slim/minimal base images**, ordered layers so dependencies are cached before source code, combined RUN steps and cleaned package caches in the same layer, and added a **.dockerignore** so `.git`, test data and local env files never entered the build context. That cut image size by **30 to 40%**, which made pulls faster on new nodes and deploys quicker, and reduced the CVE count because there was less software in the image."

Techniques, ranked by impact:

1. **Multi-stage builds** (biggest win for compiled languages: Go/Java build tools stay behind).
2. **Smaller base**: `python:3.12` (~1 GB) → `python:3.12-slim` (~150 MB) → distroless (~50 MB, no shell). Alpine uses **musl** libc: smaller, but Python wheels/glibc binaries may break or need compiling. [Likely: sizes approximate]
3. **.dockerignore** (`.git`, `node_modules`, `*.log`, `.env`, `tests/`): smaller context, no secrets leaked into layers.
4. **Fewer, cleaner layers**: clean up in the same RUN.
5. **No dev dependencies** in runtime (`npm ci --omit=dev`, `pip` only prod requirements).
6. Check with `docker history <image>` (size per layer) and `dive <image>` (explore wasted space).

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

- `CGO_ENABLED=0`: pure-Go static binary, no libc needed, so it runs on `distroless/static` (or even `scratch`). With cgo on, the binary links glibc dynamically and fails on scratch with "no such file or directory".
- `-ldflags="-s -w"`: strip the symbol table (`-s`) and DWARF debug info (`-w`): smaller binary.
- `:nonroot` tag: distroless runs as UID 65532.
- Go version above is an example; use the current one.

---

## 4. Commands you must know cold (with the flags)

```bash
docker build -t sealing-api:1.4.0 --target builder --build-arg PY=3.12 --no-cache .
```
- `-t name:tag` tag the image. `--target builder` stop at that stage (debug a stage). `--build-arg` passes `ARG` values (**never secrets**: they are visible in `docker history`). For secrets use BuildKit `--secret id=npmrc,src=$HOME/.npmrc` with `RUN --mount=type=secret,id=npmrc …`. `--no-cache` ignore the layer cache. `.` = build context (everything sent to the daemon, filtered by .dockerignore).

```bash
docker run -d --name api -p 8080:8080 -e LOG_LEVEL=debug \
  --memory 512m --cpus 1 --restart unless-stopped \
  -v api-data:/data --read-only --tmpfs /tmp sealing-api:1.4.0
```
- `-d` detached. `-p host:container` publish. `-e` env var. `--memory 512m` cgroup memory limit (exceed → OOM kill, exit 137). `--cpus 1` CPU quota. `--restart unless-stopped` restart on failure/reboot unless you stopped it (others: `no`, `on-failure[:N]`, `always`). `-v name:/path` named volume (data survives the container). `--read-only` root filesystem read-only (security); `--tmpfs /tmp` gives a writable in-memory /tmp.

| Debug command | What it shows |
|---|---|
| `docker ps -a` | All containers incl. exited, with exit status. Without `-a` only running ones, so a crashed container "disappears". |
| `docker logs -f --tail 100 api` | Last 100 lines and follow. App must log to stdout/stderr. |
| `docker inspect api --format '{{.State.ExitCode}} {{.State.OOMKilled}}'` | Exit code and whether the OOM killer did it. `--format` uses Go templates to pick fields out of the big JSON. |
| `docker exec -it api sh` | Shell inside a running container (`-i` keep stdin open, `-t` allocate a TTY). Distroless has no shell: use `docker debug` or an ephemeral debug container in K8s. |
| `docker stats` | Live CPU/mem per container. |
| `docker history --no-trunc img` | Layers, sizes, and the command that created each (shows leaked build args). |
| `docker system df` / `docker system prune -a --volumes` | Disk used by images/containers/volumes; clean up. `-a` removes all unused images, not only dangling; `--volumes` also removes unused volumes (**data loss risk**). |

### Exit codes (interviewers love these)

| Code | Meaning |
|---|---|
| 0 | Clean exit (for a long-running service that's still a problem: the main process ended) |
| 1 | App error |
| 125 / 126 / 127 | Docker run itself failed / command not executable / **command not found** (typo in CMD, missing binary in a slim image) |
| 137 | SIGKILL (128+9): **OOM kill** or killed after the stop grace period |
| 139 | SIGSEGV (128+11) segfault |
| 143 | SIGTERM (128+15): graceful stop request |

---

## 5. Networking and storage

| Network driver | Use |
|---|---|
| `bridge` (default) | Containers on one host; **user-defined bridges** give DNS by container name (default bridge doesn't). |
| `host` | Shares the host's network namespace: no isolation, no port mapping, max performance. |
| `none` | No network. |
| `overlay` | Multi-host (Swarm). Your Swarm background: overlay networks + routing mesh. |

| Storage | Use |
|---|---|
| Named volume (`-v data:/data`) | Managed by Docker, persists; best for DB data. |
| Bind mount (`-v /host/path:/path`) | Host directory; dev hot-reload, config files. |
| tmpfs | In memory, gone on stop; secrets/scratch. |

---

## 6. Docker Swarm → Kubernetes (your migration; be ready for "why?")

| Swarm | Kubernetes equivalent |
|---|---|
| service | Deployment + Service |
| stack (compose file) | Helm chart / Kustomize |
| overlay network + routing mesh | CNI (VPC CNI on EKS) + Service/Ingress (ALB) |
| `docker secret` | Secret (+ Secrets Manager integration) |
| replicas | ReplicaSet replicas + HPA |
| manager/worker nodes | control plane (managed by EKS) / worker nodes |

**Why migrate (what you can say):** "Swarm was simple but limited: no autoscaling like HPA, a smaller ecosystem, and weaker integration with AWS (load balancers, IAM for pods, managed control plane). EKS gave us a managed control plane, HPA, ALB integration, IAM roles for pods, and a standard toolset (Helm, Argo CD, Prometheus operator). We standardised deployments per environment and right-sized resources during the move, which cut infra cost 20-30%."

---

## 7. Likely questions with model answers

**Q1. How did you reduce image size?** → §3 story.

**Q2. Container starts and exits immediately.** → `docker ps -a` (exit code), `docker logs`. Code 0 = the main process finished (e.g. started a daemon in background, or CMD is a script that ends; the main process must stay in the foreground). 127 = binary missing. 1 = app error (missing env var/config). Override entrypoint to poke around: `docker run -it --entrypoint sh image`.

**Q3. Container is OOMKilled.** → Confirm with `inspect` (OOMKilled true, 137). Check real usage (`docker stats`), memory leaks, JVM heap bigger than the limit (set `-XX:MaxRAMPercentage`), then raise the limit or fix the app.

**Q4. How do you secure Docker images?** → Minimal base, non-root user, pinned versions/digests, no secrets in layers (BuildKit secrets), scan in CI (Trivy/ECR scanning), read-only root FS, drop Linux capabilities (`--cap-drop ALL`), sign images, rebuild regularly for base-image patches.

**Q5. Why is my build slow?** → Cache busting: `COPY . .` before dependency install, a changing `ARG` early, `.git` in context. Fix ordering, add .dockerignore, use BuildKit cache mounts (`RUN --mount=type=cache,target=/root/.cache/pip pip install …`) and registry cache in CI.

**Q6. Difference between a Docker image layer and a container layer?** → Image layers are read-only and shared between containers; each container gets its own thin writable layer (copy-on-write).

**Q7. What happens on `docker stop`?** → SIGTERM to PID 1, waits the grace period (default 10 s), then SIGKILL. The app should catch SIGTERM, finish in-flight requests, close connections.

**Q8. `docker run` vs `docker exec`?** → run = new container from an image; exec = run a command in an existing running container.
