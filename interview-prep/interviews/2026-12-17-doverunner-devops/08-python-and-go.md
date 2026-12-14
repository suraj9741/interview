# 08 · Python and Go for DevOps automation

![Where scripts fit: input → parse/call API → decide → exit code → cron, CI or alerting](diagrams/dv-08-automation-script-flow.drawio.svg)

**Your honest position, and how to say it:** "Bash is my daily driver. I use Python for anything with data structures or AWS APIs. I can read Go, and I understand why infrastructure teams use it." Your resume says **Python (Basic)**. If they ask you to write Python live, think out loud, write simple code that is correct, and test it. Clear code beats clever code.

**Tested code:**

- [labs/python/](labs/python/) has `log_report.py` and `stale_snapshots.py`, plus a unit test that passes.
- [labs/go/](labs/go/) has a concurrent health checker. It passes `go vet` and was run against a local server with Go 1.24 on 12 Dec 2026.

---

## Part A: Python

### A1. The 15 things to have at your fingertips

| What you need | How to do it in Python |
|---|---|
| Read a file line by line | `with open(path, encoding="utf-8") as fh: for line in fh:` reads one line at a time. `with` closes the file even if an exception happens. |
| Split and strip text | `line.strip().split()` splits on spaces. `line.split(",")` splits on commas. |
| Count things | `from collections import Counter; c = Counter(); c[ip] += 1; c.most_common(5)` |
| Group things | `from collections import defaultdict; d = defaultdict(list); d[key].append(v)` |
| Regex | `import re; m = re.search(r"(\d{3})", s); m.group(1)`. Inside loops, compile the pattern once with `re.compile`. |
| JSON | `json.load(fh)`, `json.loads(s)`, `json.dumps(obj, indent=2)` |
| YAML | `import yaml; yaml.safe_load(fh)`. Never use `yaml.load` on input you do not trust. |
| Command-line arguments | `argparse` (see `log_report.py`) |
| Environment variables | `os.environ.get("REGION", "ap-south-1")` gives a default. `os.environ["TOKEN"]` raises KeyError if it is missing, which is good for required secrets. |
| Run a command | `subprocess.run(["kubectl", "get", "pods"], capture_output=True, text=True, check=True)`. Use the list form, not `shell=True`, to avoid shell injection. |
| HTTP | `requests.get(url, timeout=5)`. Always set a timeout. The standard library also has `urllib.request`. |
| Exit code | `sys.exit(1)`. `sys.exit("message")` prints the message to stderr and exits with 1. |
| Exceptions | `try: … except FileNotFoundError: … except ClientError as e: …`. Catch specific errors, not everything. |
| Dates | `datetime.now(timezone.utc)` and `timedelta(days=30)`. Always use timezone-aware dates when you compare with AWS timestamps. |
| Comprehensions | `[s["id"] for s in snaps if s["size"] > 100]` builds a list. `{k: v for k, v in pairs}` builds a dict. |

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

**Why Python is better than Bash for this task:**

- Percentiles need sorting and maths with decimals.
- A regex with **named groups** still works when the user-agent field contains spaces. In awk, those spaces would shift the fields, so `$9` would no longer be the status code.
- Lines that do not parse are counted, instead of being misread without any warning.
- It is easy to unit-test.

The key lines (see [the script](labs/python/log_report.py)):

- **`LINE = re.compile(r'(?P<ip>\S+) … (?P<status>\d{3}) … (?P<rt>[\d.]+)')`** compiles the pattern once.
  - `(?P<name>…)` is a named group, which you read with `m["status"]`.
  - `\S+` means a run of non-space characters, `\d{3}` means three digits, and `[^"]*` means anything up to a quote.
  - `r'…'` is a raw string, so Python does not treat `\d` as an escape.
- **`for line in fh:`** reads one line at a time, so memory use stays flat even on a 10 GB log. `fh.read()` would load the whole file at once.
- **`m = LINE.match(line); if not m: bad += 1; continue`** counts the lines that do not match, instead of crashing on them.
- **`Counter()` and `ips.most_common(n)`** count things without writing `if key in dict` checks by hand.
- **`math.ceil(p / 100 * len(ordered))`** calculates a **nearest-rank percentile**. The p99 of 8 values is the 8th value, which is the largest. With so few samples, p95 and p99 both equal the maximum, and that is expected.
- **`return 1 if … > 0.05 else 0`** with **`sys.exit(main())`** gives an exit code that cron and CI can use.
- **`if __name__ == "__main__":`** runs `main()` only when you run the file directly, not when the test imports it.

**p99 in one sentence (you missed this before):** "p99 latency is the value that 99% of requests are faster than. It shows the slow tail that averages hide. If p50 is 100 ms and p99 is 2.5 s, one request in a hundred is terrible, and at 1,000 requests per second that is 10 users every second."

### A3. `stale_snapshots.py` (boto3: the AWS automation question)

This is the classic interview task: "Write a script to find unused or old resources and clean them up safely."

```python
ec2 = boto3.client("ec2", region_name=args.region)
paginator = ec2.get_paginator("describe_snapshots")
for page in paginator.paginate(OwnerIds=["self"]):
    for snap in page["Snapshots"]:
        if snap["StartTime"] < cutoff and snap["SnapshotId"] not in used:
            yield snap
```

**The points that matter, and why:**

- **`boto3.client("ec2", region_name=…)`** creates a low-level client. It finds credentials through the **default chain**, in this order: environment variables, then the shared config file or profile, then the container or pod role (IRSA or Pod Identity), then the EC2 instance profile. There are no keys in the code.
- **The paginator.** AWS list APIs return results in pages, linked by a `NextToken`. Without a paginator you only see the first page (for example, 1,000 snapshots) and silently miss the rest. The unit test feeds in two pages to prove that both are read.
- **`OwnerIds=["self"]`** returns only your own snapshots. Without it, you would page through **every public snapshot in the region**.
- **`snapshots_used_by_amis`.** A snapshot that backs an AMI cannot be deleted, and should not be. Always check dependencies before you delete.
- **A timezone-aware `cutoff`.** AWS returns datetimes in UTC with the timezone attached. Comparing them with a plain `datetime.now()` (no timezone) raises a `TypeError`.
- **`yield`** makes the function a generator. It hands back results one at a time, and the caller can stop early.
- **A dry run by default, and `--delete` to act.** This is safe automation: report first, and act only when the flag is given. It is the same idea as `cleanup_old_logs.sh`.
- **`except ClientError as err: err.response['Error']['Code']`** reports a single failure, such as `InvalidSnapshot.InUse`, and lets the loop continue.
- **IAM permissions needed:** `ec2:DescribeSnapshots`, `ec2:DescribeImages` and `ec2:DeleteSnapshot`. Limit them with conditions or tags.

The test ([test_stale_snapshots.py](labs/python/test_stale_snapshots.py)) uses a tiny fake EC2 client with three snapshots. The old and unused one is reported as stale. The new one is kept. The old one that backs an AMI is kept. Running `pytest -q` gives `1 passed`.

**Other boto3 snippets they might ask for:**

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

**What is the difference between a list, a tuple, a set and a dict?**
A list is ordered and can be changed. A tuple is ordered and cannot be changed, so it is hashable and can be a dict key. A set holds unique values in no order, and checking membership is fast. A dict maps keys to values and keeps insertion order (since Python 3.7).

**What is a virtual environment?**
It gives each project its own separate set of installed packages: `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`. Pin the versions (for example `requests==2.32.3`) so builds are reproducible.

**What is the difference between `is` and `==`?**
`is` checks whether two names point to the same object (identity). `==` checks whether the values are equal.

**Why use `with open(...)`?**
It is a context manager, so it closes the file even if an exception happens.

**How do you make a script robust?**
Parse arguments with argparse, and use the logging module instead of print. Put timeouts on network calls. Retry with backoff when AWS throttles you; `botocore` has built-in retries, which you configure with `Config(retries={"mode": "standard"})`. Catch specific exceptions, return proper exit codes, offer a dry-run mode, and write tests.

**What is the GIL?**
In CPython, only one thread runs Python bytecode at a time. Threads still help for work that waits on I/O, such as HTTP calls. For CPU-heavy work, use `multiprocessing`. `concurrent.futures.ThreadPoolExecutor` is the easy way to check 50 URLs in parallel.

### A5. Live-coding drills (Python)

1. Read a log and print how many times each HTTP status code appears, sorted by count.
2. Given a list of dicts like `{"name": ..., "cpu": ...}`, print the names of pods using more than 80% CPU.
3. Reverse a string, check whether a string is a palindrome, and find the duplicates in a list.
4. Read a JSON file of EC2 instances and print how many instances are in each AZ.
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

## Part B: Go (the JD lists it; you are honest that it is a gap)

### B1. Why infra teams use Go (say this)

- Go compiles to **one static binary**. You can copy it anywhere and ship it in a tiny `distroless` or `scratch` image ([03 §3](03-docker.md#go-example-relevant-to-the-jds-go-line-from-800-mb-to-10-mb)).
- **Goroutines and channels** make concurrent work simple and cheap, for example checking 500 endpoints or watching Kubernetes.
- The language is fast, typed and simple, and it has a strong standard library (`net/http`, `encoding/json`).
- **Kubernetes, Docker, containerd, Terraform, Prometheus, Argo CD and Helm** are all written in Go. So operators, controllers, exporters and Terraform providers are written in Go too.

### B2. The health checker in [labs/go/main.go](labs/go/main.go)

Real run with one healthy URL, one 404, and one refused connection:

```text
$ go run . http://127.0.0.1:8098/healthz http://127.0.0.1:8098/missing http://127.0.0.1:1/down
FAIL  http://127.0.0.1:1/down                  error: Get "http://127.0.0.1:1/down": dial tcp 127.0.0.1:1: connect: connection refused
FAIL  http://127.0.0.1:8098/missing            HTTP 404 (6ms)
OK    http://127.0.0.1:8098/healthz            HTTP 200 (6ms)
exit status 1
```

The results are in a different order from the arguments because the checks run **at the same time** (concurrently) and finish in any order.

**The Go ideas in the code, with the Python or Bash equivalent:**

| Go concept | What it does in the code | Python / Bash equivalent |
|---|---|---|
| `package main` + `func main()` | The entry point of a program | `if __name__ == "__main__"` |
| `import ( "net/http" … )` | Uses only the standard library. An unused import is a **compile error**. | `import` |
| `type result struct { … }` | A record with typed fields | dict / dataclass |
| `func check(…) result` | A function with typed parameters and a typed return value | `def` |
| `if err != nil { return … }` | **Errors are normal values** that you check yourself. Go has no exceptions. | `try/except`, `$?` |
| `defer resp.Body.Close()` | Runs when the function returns. Here it frees the HTTP connection. | `with` |
| `&http.Client{Timeout: 5 * time.Second}` | A client with a timeout. The default client has **no timeout**, which is a classic bug. | `requests.get(timeout=5)` |
| `context.WithTimeout(…, 10*time.Second)` | A deadline for the whole run. It cancels requests that are still running. | (none) |
| `go func(u string) { … }(u)` | Starts a **goroutine** (a lightweight thread) for each URL | `&` in bash, threads in Python |
| `make(chan result, len(urls))` | A **buffered channel**, so goroutines can send results without waiting | a queue |
| `sync.WaitGroup`: `Add`, `Done`, `Wait` | Waits until all goroutines finish, then `close(results)` | `wait` in bash |
| `for r := range results` | Reads results until the channel is closed | `for x in queue` |
| `os.Exit(1)` | Sets the exit code for CI or cron | `sys.exit(1)`, `exit 1` |
| `gofmt`, `go vet` | The official formatter and static checker | black/flake8, shellcheck |

**Commands:**

- `go mod init example.com/healthcheck` creates `go.mod`.
- `go run .` compiles and runs the program.
- `go build -o healthcheck .` builds a binary.
- `go test ./...` runs all tests.
- `GOOS=linux GOARCH=arm64 go build` cross-compiles for Graviton (ARM) from a laptop.

### B3. Go answers to keep short

**What is the difference between a goroutine and a thread?**
The Go runtime manages goroutines. Each one starts with a stack of only a few KB, so thousands of them are cheap. The runtime spreads them across a small number of OS threads.

**What is a channel?**
A typed pipe between goroutines. Sending and receiving on it keeps the goroutines in step. A buffered channel can hold N values before a sender has to wait.

**How does Go handle errors?**
Functions return `(value, error)`, and you check `if err != nil`. `panic` is only for bugs that truly cannot be recovered from.

**Would you write this in Go or Python?**
"For a one-off script, Python or Bash. For a tool that many teams run, that ships as a container, or that needs a lot of concurrency, like an exporter or a controller, Go."
