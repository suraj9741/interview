# 08 · Python and Go for DevOps automation

![Where scripts fit: input → parse/call API → decide → exit code → cron, CI or alerting](diagrams/dv-08-automation-script-flow.drawio.svg)

**Honest position (say it this way):** "Bash is my daily driver; I use Python for anything with data structures or AWS APIs; Go I can read, and I understand why infra teams use it." Your resume says **Python (Basic)**: if they live-code Python, think out loud, write simple correct code, and test it. Clarity beats cleverness.

**Tested code:** [labs/python/](labs/python/) (`log_report.py`, `stale_snapshots.py` + a unit test that passes) and [labs/go/](labs/go/) (a concurrent health checker; `go vet` clean, run against a local server, Go 1.24, 12 Dec 2026).

---

## Part A: Python

### A1. The 15 things to have at your fingertips

| Need | Python |
|---|---|
| Read a file line by line | `with open(path, encoding="utf-8") as fh: for line in fh:` (streams; `with` closes the file even on exceptions) |
| Split / strip | `line.strip().split()` (whitespace) / `line.split(",")` |
| Count things | `from collections import Counter; c = Counter(); c[ip] += 1; c.most_common(5)` |
| Group things | `from collections import defaultdict; d = defaultdict(list); d[key].append(v)` |
| Regex | `import re; m = re.search(r"(\d{3})", s); m.group(1)`; precompile with `re.compile` in loops |
| JSON | `json.load(fh)`, `json.loads(s)`, `json.dumps(obj, indent=2)` |
| YAML | `import yaml; yaml.safe_load(fh)` (never `yaml.load` on untrusted input) |
| CLI args | `argparse` (see `log_report.py`) |
| Env vars | `os.environ.get("REGION", "ap-south-1")` / `os.environ["TOKEN"]` (KeyError if missing: good for required secrets) |
| Run a command | `subprocess.run(["kubectl", "get", "pods"], capture_output=True, text=True, check=True)` (list form, no `shell=True`: avoids shell injection) |
| HTTP | `requests.get(url, timeout=5)` (always a timeout) or stdlib `urllib.request` |
| Exit code | `sys.exit(1)` / `sys.exit("message")` (prints to stderr, exits 1) |
| Exceptions | `try: … except FileNotFoundError: … except ClientError as e: …` (catch specific ones) |
| Dates | `datetime.now(timezone.utc)`, `timedelta(days=30)` (always timezone-aware for comparisons with AWS timestamps) |
| Comprehensions | `[s["id"] for s in snaps if s["size"] > 100]`, `{k: v for k, v in pairs}` |

### A2. `log_report.py` (same task as the Bash version, why Python)

Real output:
```text
$ python3 log_report.py ../bash/sample-access.log --top 3
Total requests : 8 (unparsed lines: 0)
5xx responses  : 3 (37.5%)
p95 / p99 (s)  : 2.501 / 2.501

Top 3 clients:
     4  10.0.1.5
     3  10.0.1.7
     1  10.0.1.9

Status codes:
  200: 4
  404: 1
  500: 1
  502: 1
  503: 1
$ echo $?
1          # the script exits 1 because the 5xx rate (37.5%) is above 5%
```

**Why Python over Bash here:** percentiles need sorting and maths on floats; a regex with **named groups** survives spaces in the user-agent field, where awk's `$9` would shift; unparsed lines are counted, not silently misread; easy to unit-test.

Key lines (see [the script](labs/python/log_report.py)):

| Line | Meaning |
|---|---|
| `LINE = re.compile(r'(?P<ip>\S+) … (?P<status>\d{3}) … (?P<rt>[\d.]+)')` | Compile once. `(?P<name>…)` = named group, read with `m["status"]`. `\S+` = non-space run; `\d{3}` = three digits; `[^"]*` = anything up to a quote. `r'…'` raw string so `\d` isn't a Python escape. |
| `for line in fh:` | Reads one line at a time: memory stays flat on a 10 GB log. `fh.read()` would load it all. |
| `m = LINE.match(line); if not m: bad += 1; continue` | Count lines that don't match instead of crashing. |
| `Counter()` + `ips.most_common(n)` | Counting without `if key in dict` boilerplate. |
| `math.ceil(p / 100 * len(ordered))` | **Nearest-rank percentile**: p99 of 8 values = the 8th (largest). With few samples p95 = p99 = max; that's expected. |
| `return 1 if … > 0.05 else 0` + `sys.exit(main())` | Exit code usable by cron/CI. |
| `if __name__ == "__main__":` | Run `main()` only when executed, not when imported (by the test). |

**p99 in one sentence (you missed this before):** "p99 latency is the value that 99% of requests are faster than; it shows the slow tail that averages hide. If p50 is 100 ms and p99 is 2.5 s, one request in a hundred is terrible, and at 1,000 requests per second that's 10 users every second."

### A3. `stale_snapshots.py` (boto3: the AWS automation question)

The classic interview ask: "Write a script to find unused/old resources and clean them up safely."

```python
ec2 = boto3.client("ec2", region_name=args.region)
paginator = ec2.get_paginator("describe_snapshots")
for page in paginator.paginate(OwnerIds=["self"]):
    for snap in page["Snapshots"]:
        if snap["StartTime"] < cutoff and snap["SnapshotId"] not in used:
            yield snap
```

| Point | Why it matters |
|---|---|
| `boto3.client("ec2", region_name=…)` | Low-level client. Credentials come from the **default chain**: env vars → shared config/profile → container/pod role (IRSA/Pod Identity) → EC2 instance profile. No keys in code. |
| **Paginator** | AWS list APIs return results in pages (`NextToken`). Without a paginator you only see the first page (e.g. 1,000 snapshots) and silently miss the rest. The unit test feeds two pages to prove both are read. |
| `OwnerIds=["self"]` | Only your snapshots. Without it you'd page through **every public snapshot in the region**. |
| `snapshots_used_by_amis` | A snapshot backing an AMI can't (and shouldn't) be deleted: check dependencies before deleting. |
| Timezone-aware `cutoff` | AWS returns UTC-aware datetimes; comparing with a naive `datetime.now()` raises `TypeError`. |
| `yield` | Generator: produces results one at a time; the caller can stop early. |
| Dry run by default, `--delete` to act | Safe automation: report first, act on explicit flag. Same principle as `cleanup_old_logs.sh`. |
| `except ClientError as err: err.response['Error']['Code']` | One failure (e.g. `InvalidSnapshot.InUse`) is reported; the loop continues. |
| Required IAM | `ec2:DescribeSnapshots`, `ec2:DescribeImages`, `ec2:DeleteSnapshot` (scope with conditions/tags). |

The test ([test_stale_snapshots.py](labs/python/test_stale_snapshots.py)) uses a tiny fake EC2 client: old + unused → stale; new → kept; old but backing an AMI → kept. `pytest -q` → `1 passed`.

**Other boto3 one-liners they might ask:**
```python
# EC2 instances without an 'owner' tag
ec2 = boto3.client("ec2")
for page in ec2.get_paginator("describe_instances").paginate():
    for res in page["Reservations"]:
        for inst in res["Instances"]:
            tags = {t["Key"]: t["Value"] for t in inst.get("Tags", [])}
            if "owner" not in tags:
                print(inst["InstanceId"], inst["State"]["Name"])

# Public S3 buckets check: Block Public Access status
s3 = boto3.client("s3")
for b in s3.list_buckets()["Buckets"]:
    try:
        cfg = s3.get_public_access_block(Bucket=b["Name"])["PublicAccessBlockConfiguration"]
        ok = all(cfg.values())
    except s3.exceptions.ClientError:
        ok = False          # no configuration = not blocked
    print(("OK   " if ok else "OPEN ") + b["Name"])
```

### A4. Python questions with short answers

- **List vs tuple vs set vs dict?** List: ordered, mutable. Tuple: ordered, immutable (hashable → dict keys). Set: unique, unordered, fast membership. Dict: key → value, insertion-ordered (3.7+).
- **What is a virtual environment?** Isolated site-packages per project: `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`. Pin versions (`requests==2.32.3`) for reproducible builds.
- **`is` vs `==`?** Identity vs equality.
- **Why `with open(...)`?** Context manager closes the file even if an exception happens.
- **How do you make a script robust?** Arguments with argparse, logging module instead of prints, timeouts on network calls, retries with backoff for throttling (`botocore` has built-in retries; configure `Config(retries={"mode": "standard"})`), specific exception handling, exit codes, dry-run mode, tests.
- **GIL?** In CPython only one thread runs Python bytecode at a time; threads still help for I/O-bound work (HTTP calls), use `multiprocessing` for CPU-bound. `concurrent.futures.ThreadPoolExecutor` is the easy way to check 50 URLs in parallel.

### A5. Live-coding drills (Python)

1. Read a log and print the count of each HTTP status code, sorted by count.
2. Given a list of dicts `{"name": ..., "cpu": ...}`, print the names of pods using more than 80% CPU.
3. Reverse a string / check if a string is a palindrome / find duplicates in a list.
4. Parse a JSON file of EC2 instances and print instances per AZ.
5. Retry a function up to 3 times with exponential backoff.

```python
# 1
from collections import Counter
with open("access.log") as fh:
    c = Counter(line.split()[8] for line in fh if len(line.split()) > 8)
for code, n in c.most_common():
    print(code, n)

# 2
pods = [{"name": "api-1", "cpu": 91}, {"name": "api-2", "cpu": 40}]
print([p["name"] for p in pods if p["cpu"] > 80])

# 3
s = "level"; print(s[::-1], s == s[::-1])
items = [1, 2, 2, 3, 3, 3]; print({x for x in items if items.count(x) > 1})   # O(n^2); Counter is O(n)

# 4
import json
from collections import Counter
data = json.load(open("instances.json"))
print(Counter(i["Placement"]["AvailabilityZone"] for i in data))

# 5
import time
def retry(fn, attempts=3, base=1.0):
    for i in range(attempts):
        try:
            return fn()
        except Exception as e:          # in real code catch the specific error
            if i == attempts - 1:
                raise
            time.sleep(base * 2 ** i)   # 1 s, 2 s, 4 s
```

---

## Part B: Go (JD lists it; you're honest that it's a gap)

### B1. Why infra teams use Go (say this)

- Compiles to **one static binary**: copy it anywhere, tiny `distroless`/`scratch` images ([03 §3](03-docker.md#go-example-relevant-to-the-jds-go-line-from-800-mb-to-10-mb)).
- **Goroutines and channels** make concurrent work (checking 500 endpoints, watching Kubernetes) simple and cheap.
- Fast, typed, simple language; strong standard library (`net/http`, `encoding/json`).
- **Kubernetes, Docker, containerd, Terraform, Prometheus, Argo CD, Helm** are written in Go: operators, controllers, exporters and Terraform providers are Go.

### B2. The health checker in [labs/go/main.go](labs/go/main.go)

Real run (one healthy, one 404, one refused):
```text
$ go run . http://127.0.0.1:8098/healthz http://127.0.0.1:8098/missing http://127.0.0.1:1/down
FAIL  http://127.0.0.1:1/down                  error: Get "http://127.0.0.1:1/down": dial tcp 127.0.0.1:1: connect: connection refused
FAIL  http://127.0.0.1:8098/missing            HTTP 404 (6ms)
OK    http://127.0.0.1:8098/healthz            HTTP 200 (6ms)
exit status 1
```
Order differs from the arguments because the checks run **concurrently** and finish in any order.

| Go concept | In the code | Python/Bash equivalent |
|---|---|---|
| `package main` + `func main()` | Entry point of an executable | `if __name__ == "__main__"` |
| `import ( "net/http" … )` | Standard library only; unused imports are a **compile error** | `import` |
| `type result struct { … }` | A typed record | dict / dataclass |
| `func check(…) result` | Function with typed params and return | `def` |
| `if err != nil { return … }` | **Errors are values**, checked explicitly; no exceptions | `try/except`, `$?` |
| `defer resp.Body.Close()` | Runs when the function returns; here it frees the HTTP connection | `with` |
| `&http.Client{Timeout: 5 * time.Second}` | A client with a timeout (the default client has **none**: a classic bug) | `requests.get(timeout=5)` |
| `context.WithTimeout(…, 10*time.Second)` | Deadline for the whole run; cancels requests still running | |
| `go func(u string) { … }(u)` | Start a **goroutine** (lightweight thread) per URL | `&` in bash, threads in Python |
| `make(chan result, len(urls))` | A **buffered channel**: goroutines send results without blocking | queue |
| `sync.WaitGroup`: `Add`, `Done`, `Wait` | Wait until all goroutines finish, then `close(results)` | `wait` in bash |
| `for r := range results` | Read until the channel is closed | `for x in queue` |
| `os.Exit(1)` | Exit code for CI/cron | `sys.exit(1)`, `exit 1` |
| `gofmt`, `go vet` | Official formatter and static checker | black/flake8, shellcheck |

Commands: `go mod init example.com/healthcheck` (creates `go.mod`), `go run .` (compile + run), `go build -o healthcheck .` (binary), `go test ./...`, `GOOS=linux GOARCH=arm64 go build` (cross-compile for Graviton from a laptop).

### B3. Go answers to keep short

- **Goroutine vs thread?** Goroutines are managed by the Go runtime, start with a few KB of stack, thousands are cheap; the runtime multiplexes them onto OS threads.
- **What's a channel?** A typed pipe between goroutines; sending/receiving synchronises them. Buffered channels hold N values before blocking.
- **How does Go handle errors?** Functions return `(value, error)`; you check `if err != nil`. `panic` is for truly unrecoverable bugs.
- **Would you write this in Go or Python?** "For a one-off script, Python or Bash. For a tool that many teams run, ships as a container, or needs high concurrency, like an exporter or a controller, Go."
