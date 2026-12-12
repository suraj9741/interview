# 07 · Bash scripting and Linux text tools

![How a log-analysis pipeline transforms data at each pipe](diagrams/dv-07-bash-pipeline.drawio.svg)

**Why this matters:** the JD says "Strong scripting and automation skills in Bash, Python, or Go", and the recruiter said "they can ask anything, code included". Bash is your strongest language: lead with it when they let you choose.

**Your past misses (NiCE, AWS Admin, Kentik):** `grep -E`, `sed -i`, `find -mtime`, awk fields. Every one is explained below with output **without vs with** the flag.

**Tested scripts:** [labs/bash/](labs/bash/): `log_report.sh`, `cleanup_old_logs.sh`, `health_check.sh`, `cert_expiry.sh`, plus `sample-access.log`. All run and pass `shellcheck` (12 Dec 2026). Outputs shown below are real.

---

## 1. The script header every answer should start with

```bash
#!/usr/bin/env bash
set -euo pipefail
```

| Part | Meaning | Without it |
|---|---|---|
| `#!/usr/bin/env bash` | Shebang: run with the first `bash` on `PATH` (portable across distros/macOS). `#!/bin/bash` hard-codes the path. | Script runs with whatever shell calls it, maybe `sh` (dash on Ubuntu), and bash features like `[[ ]]` break. |
| `set -e` | Exit as soon as a command fails (non-zero). | Script carries on after a failed `cd` and runs `rm -rf *` in the wrong directory. |
| `set -u` | Using an unset variable is an error. | `rm -rf "$DIR/"` with DIR unset becomes `rm -rf /`. |
| `set -o pipefail` | A pipeline fails if **any** command in it fails. | `false \| true` returns 0: a failed `curl` piped into `grep` looks like success. |
| Related | `set -x` prints each command before running (debug); `trap 'cleanup' EXIT` runs cleanup on any exit; `trap 'echo "failed at line $LINENO"' ERR`. | |

**When not to use `-e`:** loops that must continue past failures (see `health_check.sh`: it uses `set -uo pipefail` and checks exit codes itself).

---

## 2. Variables, quoting, tests: the 10 rules

1. **Always quote variables**: `"$file"`. Unquoted, a filename with a space becomes two arguments.
2. `${1:?usage: …}` = use `$1`, or print the message and exit if it's missing/empty.
3. `${2:-3}` = use `$2`, default `3`.
4. `$(command)` = command substitution (not backticks).
5. `$((a + b))` = integer arithmetic. **Bash has no floats**: use `awk` or `bc` for decimals.
6. `[[ … ]]` (bash) over `[ … ]` (POSIX): no word splitting, supports `&&`, `=~` regex, pattern match.
7. File tests: `-f` regular file, `-d` directory, `-r` readable, `-x` executable, `-s` non-empty, `-e` exists.
8. String/number tests: `==` `!=` for strings; `-eq -ne -lt -gt` for integers (or `(( a < b ))`).
9. `$?` = exit code of the last command; `$#` = number of args; `"$@"` = all args, each quoted separately; `$0` = script name.
10. Functions: `name() { local x="$1"; … ; return 0; }`: `local` keeps variables inside the function.

**Parameter expansion (used in `cert_expiry.sh`):**

| Expression | With `target=api.example.com:8443` |
|---|---|
| `${target%%:*}` | `api.example.com` (remove the **longest** match of `:*` from the **end**) |
| `${target##*:}` | `8443` (remove the longest match of `*:` from the **start**) |
| `${target%:*}` / `${target#*:}` | shortest-match versions |
| `${#target}` | length: 20 |
| `${target/example/acme}` | replace first match: `api.acme.com:8443` |
| `${target:0:3}` | substring: `api` |

---

## 3. grep (you missed `-E`)

```bash
grep -E '" 5[0-9]{2} ' sample-access.log
```

| Flag | Meaning |
|---|---|
| `-E` | **Extended regex**: `+ ? { } | ( )` work as operators without backslashes. Same as the old `egrep`. |
| `-i` | Ignore case |
| `-v` | Invert: lines that **don't** match |
| `-c` | Count matching lines |
| `-n` | Show line numbers |
| `-o` | Print only the matched part |
| `-r` / `-R` | Recursive through directories |
| `-l` | Only file names with a match |
| `-w` | Whole word |
| `-A 3` / `-B 3` / `-C 3` | 3 lines After / Before / around each match |
| `-F` | Fixed string (no regex): fast, safe for strings with dots/brackets |
| `-P` | Perl regex (`\d`, lookahead); GNU only |

**Without vs with `-E`:**

```text
$ grep '" 5[0-9]{2} ' sample-access.log        # basic regex: { } are literal characters
(no output)

$ grep -E '" 5[0-9]{2} ' sample-access.log     # extended: {2} means "exactly 2 times"
10.0.1.7 - - [17/Dec/2026:09:00:02 +0530] "POST /api/v1/seal HTTP/1.1" 502 0 ...
10.0.1.9 - - [17/Dec/2026:09:00:04 +0530] "POST /api/v1/seal HTTP/1.1" 500 0 ...
10.0.1.7 - - [17/Dec/2026:09:00:07 +0530] "POST /api/v1/seal HTTP/1.1" 503 0 ...
```
In basic regex you'd need `5[0-9]\{2\}`. The pattern `" 5[0-9]{2} ` anchors on the closing quote of the request and the spaces around the status, so a `500` inside a URL or byte count doesn't match.

More examples you should type once:
```bash
grep -Ei 'error|timeout' app.log            # either word, any case
grep -c ' 500 ' access.log                  # how many 500s
grep -v healthz access.log                  # drop probe noise
grep -rn 'password' --include='*.yaml' .    # find secrets committed in YAML
grep -oE '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' access.log | sort -u   # unique IPs
```

---

## 4. awk (fields and maths)

awk splits each line on whitespace into `$1, $2, … $NF` (`NF` = number of fields, `$NF` = last field, `$0` = whole line). For our log line:

```text
$1=10.0.1.7  $2=-  $3=-  $4=[17/Dec/2026:09:00:02  $5=+0530]  $6="POST  $7=/api/v1/seal
$8=HTTP/1.1"  $9=502  $10=0  $11="-"  $12="sealing-cli/3.3"  $13=2.501 (= $NF)
```

| Command | Does |
|---|---|
| `awk '{print $1}' f` | first field (client IP) |
| `awk '$9 ~ /^5[0-9][0-9]$/' f` | lines where field 9 matches the regex (pattern with no action = print the line) |
| `awk '$9 >= 500' f` | numeric comparison |
| `awk -F: '{print $1}' /etc/passwd` | `-F:` sets the field separator to `:` |
| `awk '{sum += $10} END {print sum}' f` | total bytes; `END` runs after the last line |
| `awk '{c[$9]++} END {for (k in c) print k, c[k]}' f` | count per status with an associative array (replaces `sort \| uniq -c`) |
| `awk -v t=5 '$NF > t' f` | `-v` passes a shell value in as an awk variable |
| `awk 'NR==1'` / `NR>1` | first line / skip header (`NR` = line number) |

**Why awk instead of grep here?** grep finds lines; awk understands **columns** and does **arithmetic**. "Status code is 5xx" is a statement about field 9, which grep can only approximate with a careful regex. "Average latency" needs maths, which grep and bash can't do with decimals.

**Without vs with a field condition:**
```text
$ awk '/5[0-9][0-9]/' sample-access.log | wc -l     # regex on the whole line
8                                                   # every line matches ("512", "+0530"...)
$ awk '$9 ~ /^5[0-9][0-9]$/' sample-access.log | wc -l   # regex on field 9 only, anchored
3
```

---

## 5. sed (you missed `-i`)

```bash
sed -i 's/LOG_LEVEL=info/LOG_LEVEL=debug/' app.env
```

| Part / flag | Meaning |
|---|---|
| `s/old/new/` | Substitute the first match on each line |
| `s/old/new/g` | **g** = every match on the line |
| `-i` | Edit the file **in place**. Without `-i`, sed prints the result to stdout and the file is unchanged. |
| `-i.bak` | In place, keep a backup `app.env.bak` (do this on servers) |
| `-n '5,10p'` | `-n` suppresses default printing; `p` prints lines 5-10 |
| `'/^#/d'` | delete comment lines |
| `-E` | extended regex (like grep -E) |
| `s|/old/path|/new/path|` | any delimiter works; useful when the text has `/` |

**Without vs with `-i`:**
```text
$ cat app.env
LOG_LEVEL=info
$ sed 's/info/debug/' app.env        # prints the changed text...
LOG_LEVEL=debug
$ cat app.env                        # ...but the file is untouched
LOG_LEVEL=info
$ sed -i 's/info/debug/' app.env     # no output; the file itself changed
$ cat app.env
LOG_LEVEL=debug
```
macOS/BSD sed needs `sed -i '' 's/…/…/'` (an explicit empty backup suffix). On Linux, `-i` alone works.

---

## 6. find (you missed `-mtime`)

```bash
find /var/log/myapp -type f -name '*.log' -mtime +7 -delete
```

| Part | Meaning |
|---|---|
| `/var/log/myapp` | Where to start (recursive by default) |
| `-type f` | Regular files only (`d` = directories, `l` = symlinks). Without it you might match a directory named `x.log`. |
| `-name '*.log'` | Name pattern; **quote it** so the shell doesn't expand `*` in the current directory first. `-iname` = case-insensitive. |
| `-mtime +7` | Modified **more than 7 days ago** (in 24-hour units, rounded down: `+7` really means ≥ 8 full days). `-mtime -7` = within the last 7 days; `-mtime 7` = exactly 7. |
| `-mmin -30` | Modified in the last 30 minutes |
| `-size +100M` | Bigger than 100 MB |
| `-maxdepth 1` | Don't descend |
| `-delete` | Delete matches. **Run with `-print` first** (dry run), which is what `cleanup_old_logs.sh` does. |
| `-exec gzip {} \;` / `-exec gzip {} +` | Run a command per file (`\;`) or with many files at once (`+`, faster) |

Real output of the lab (an old file dated 10 days ago, a new one today):
```text
$ ./cleanup_old_logs.sh /tmp/lt 7
Files under /tmp/lt older than 7 days:
/tmp/lt/old.log
Dry run. Re-run with --yes to delete.
```
**Without `-mtime +7`** the list would include `new.log` too, and `--yes` would delete today's log.

Disk full? The classic investigation:
```bash
df -h                                   # which filesystem is full (-h human sizes)
du -xh / --max-depth=1 2>/dev/null | sort -rh | head   # biggest top-level dirs on this filesystem
find / -xdev -type f -size +500M 2>/dev/null           # big files, same filesystem only
lsof +L1                                # deleted files still held open by a process (space not freed until it restarts)
```
`-x` / `-xdev` = stay on one filesystem (don't wander into `/proc` or mounted volumes). `sort -rh` = reverse, human-number-aware (`2G` > `900M`). `2>/dev/null` hides permission-denied noise.

---

## 7. The pipeline in the diagram: top client IPs

```bash
awk '{ print $1 }' sample-access.log | sort | uniq -c | sort -rn | head -n 3
```

| Step | Output (from the sample log) | Why this step |
|---|---|---|
| `awk '{print $1}'` | 8 lines, one IP each: `10.0.1.5`, `10.0.1.7`, `10.0.1.5`, … | Keep only the column we care about |
| `\| sort` | Same IPs grouped together | **`uniq` only collapses adjacent duplicates**: without sort, `uniq -c` gives wrong counts |
| `\| uniq -c` | `4 10.0.1.5`, `3 10.0.1.7`, `1 10.0.1.9` (in IP order) | `-c` prefixes each line with its count |
| `\| sort -rn` | Biggest count first | `-n` numeric (otherwise "10" sorts before "9"), `-r` reverse |
| `\| head -n 3` | Top 3 | |

**Without `sort` before `uniq -c`:**
```text
$ awk '{print $1}' sample-access.log | uniq -c
      1 10.0.1.5
      1 10.0.1.7
      1 10.0.1.5
      ...            # 10.0.1.5 appears several times with count 1
```
**Without `-n` in the second sort:** counts compare as text, so `10` would come before `9`.

---

## 8. `log_report.sh` (the full script, explained)

Real output:
```text
$ ./log_report.sh sample-access.log 3
Total requests : 8
5xx responses  : 3
5xx rate       : 37.5%

Top 3 client IPs:
      4 10.0.1.5
      3 10.0.1.7
      1 10.0.1.9

5xx by status code:
      1 503
      1 502
      1 500

Slowest 3 requests (seconds, method, path):
2.501 POST /api/v1/seal
1.802 POST /api/v1/seal
0.950 POST /api/v1/seal
```

Line by line (see [the script](labs/bash/log_report.sh)):

| Line | Explanation |
|---|---|
| `log="${1:?usage: …}"` | First argument required. |
| `top="${2:-3}"` | Second optional, default 3. |
| `[[ -r "$log" ]] \|\| { echo … >&2; exit 1; }` | Readable? If not, error to **stderr** (`>&2`) and exit 1. `{ …; }` groups commands (needs the `;` before `}`). |
| `total=$(wc -l < "$log")` | `wc -l < file` prints just the number. `wc -l file` would print `8 sample-access.log` and you'd have to cut the name off. |
| `errors=$(awk '$9 ~ /^5[0-9][0-9]$/' "$log" \| wc -l)` | Count 5xx by field 9. |
| `awk -v e=… -v t=… 'BEGIN { printf "%.1f%%" … }'` | Float maths in awk. `BEGIN` runs before reading input, so no input file needed. `%%` prints a literal `%`. `(t ? e*100/t : 0)` avoids division by zero on an empty log. |
| `grep -E '" 5[0-9]{2} ' … \| awk '{print $9}' \| sort \| uniq -c \| sort -rn` | 5xx lines → status → count per status. |
| `awk '{ print $NF, $6, $7 }' \| tr -d '"' \| sort -rn \| head` | Last field = response time; `$6` is `"POST` so `tr -d '"'` deletes quote characters; numeric reverse sort = slowest first. |

---

## 9. `health_check.sh` (loops, retries, exit codes)

```bash
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time "$timeout" "$url")
```

| curl flag | Meaning | Without it |
|---|---|---|
| `-s` | Silent: no progress bar | Progress meter garbage in the output |
| `-o /dev/null` | Throw the body away | The HTML/JSON body is printed and mixed into `$code` |
| `-w '%{http_code}'` | After the transfer, print just the status code | You'd have to parse headers |
| `--max-time 5` | Give up after 5 s total | A hung server blocks the script forever |
| Related | `-f` (exit non-zero on HTTP ≥ 400), `-I` (HEAD, headers only), `-L` (follow redirects), `-k` (ignore TLS errors: never in prod checks), `-v` (debug: shows DNS, TLS handshake, headers), `--retry 3`, `-w '%{time_total}'` (latency) | |

Real run against a local server:
```text
OK    http://127.0.0.1:8098/healthz
  http://127.0.0.1:8098/missing attempt 1/3 -> HTTP 404
  http://127.0.0.1:8098/missing attempt 2/3 -> HTTP 404
  http://127.0.0.1:8098/missing attempt 3/3 -> HTTP 404
FAIL  http://127.0.0.1:8098/missing
rc=1
```
- `for attempt in $(seq 1 "$retries")` → 1 2 3. `sleep $((attempt * 2))` → linear backoff 2, 4, 6 s.
- `ok=true` / `if $ok` → runs the command `true` or `false`; a common bash idiom for booleans.
- Diagnostics go to stderr (`>&2`), results to stdout: you can pipe results without the noise.
- `exit "$failed"` → **the exit code is the API**: cron, Jenkins, Kubernetes CronJob, Nagios all decide pass/fail from it. Your Blackbox Exporter work is the production version of this script.

---

## 10. `cert_expiry.sh` (you had an SSL-expiry incident: this is the fix)

```bash
end=$(echo | openssl s_client -servername "$host" -connect "$host:$port" 2>/dev/null \
      | openssl x509 -noout -enddate | cut -d= -f2)
days=$(( ( $(date -d "$end" +%s) - $(date +%s) ) / 86400 ))
```

| Piece | Meaning |
|---|---|
| `echo \|` | Sends an empty line so `s_client` closes the connection instead of waiting for input |
| `openssl s_client -connect host:port` | Opens a TLS connection and prints the server's certificate chain |
| `-servername "$host"` | Sends **SNI**; without it, a server hosting many sites (ALB, CloudFront, nginx) may return the **default** certificate, and you check the wrong cert |
| `2>/dev/null` | Hide handshake chatter |
| `openssl x509 -noout -enddate` | Parse the cert; `-noout` don't print the PEM; `-enddate` prints `notAfter=Jan  1 07:28:40 2027 GMT` |
| `cut -d= -f2` | Split on `=`, take field 2 → the date |
| `date -d "$end" +%s` | Convert to epoch seconds (GNU date; macOS uses `date -j -f`) |
| `/ 86400` | Seconds per day |

Real run (a 20-day test certificate):
```text
$ ./cert_expiry.sh 30 localhost:8443
WARN  localhost:8443 expires in 19 days (Jan  1 07:28:40 2027 GMT)      # rc=1
$ ./cert_expiry.sh 10 localhost:8443
OK    localhost:8443 expires in 19 days                                 # rc=0
```
In production the better answer is: ACM certificates renew automatically; for others, cert-manager in Kubernetes, and a Blackbox Exporter `probe_ssl_earliest_cert_expiry` alert at 30/14/7 days ([09](09-observability.md)).

---

## 11. Quick-fire one-liners they might ask

| Task | Command |
|---|---|
| Processes using most memory | `ps aux --sort=-%mem \| head` |
| Who listens on port 8080 | `ss -tlnp \| grep :8080` (`-t` TCP, `-l` listening, `-n` numeric, `-p` process) |
| Follow a log and filter | `tail -F app.log \| grep --line-buffered ERROR` (`-F` survives log rotation) |
| Count lines with ERROR per hour | `grep ERROR app.log \| awk '{print substr($2,1,2)}' \| sort \| uniq -c` |
| Replace in many files | `grep -rl 'old.example.com' . \| xargs sed -i 's/old\.example\.com/new.example.com/g'` |
| Run a command on every pod | `kubectl get pods -n x -o name \| xargs -I{} kubectl exec {} -n x -- date` |
| Check a port is open | `nc -zv host 5432` / `timeout 3 bash -c '</dev/tcp/host/5432'` |
| Last 10 failed SSH logins | `grep 'Failed password' /var/log/auth.log \| tail` / `journalctl -u ssh --since today` |
| Archive and compress a dir | `tar -czf backup-$(date +%F).tar.gz /etc/myapp` (`-c` create, `-z` gzip, `-f` file; `-x` extract, `-t` list) |
| Read a file line by line | `while IFS= read -r line; do …; done < file` (`IFS=` keeps leading spaces, `-r` keeps backslashes) |

---

## 12. Live-coding drills (do them from a blank file, out loud)

1. Print the 5 most frequent error messages in `app.log` (lines containing `ERROR`, message after the first `: `).
2. Write a script that takes a directory and prints the 3 largest files with sizes.
3. Write a script that checks if a service (`nginx`) is active and restarts it if not, logging to a file with a timestamp.
4. Parse the sample log: average response time of `POST /api/v1/seal` requests (answer for the sample: (2.501+0.950+1.802+0.002)/4 = 1.314).
5. Rename all `*.txt` files in a directory to `*.bak`.

Model answers:
```bash
# 1
grep 'ERROR' app.log | cut -d: -f2- | sort | uniq -c | sort -rn | head -5
# 2
find "$1" -type f -exec du -h {} + | sort -rh | head -3
# 3
systemctl is-active --quiet nginx || { systemctl restart nginx; echo "$(date '+%F %T') restarted nginx" >> /var/log/nginx-watch.log; }
# 4
awk '$6=="\"POST" && $7=="/api/v1/seal" {s+=$NF; n++} END {if (n) printf "%.3f\n", s/n}' sample-access.log
# 5
for f in *.txt; do [[ -e "$f" ]] || continue; mv -- "$f" "${f%.txt}.bak"; done
```
- (1) `cut -d: -f2-` = fields 2 to the end, split on `:`.
- (3) `systemctl is-active --quiet` returns 0 if active, prints nothing; `||` runs the block only on failure.
- (4) `$6=="\"POST"` compares to the literal `"POST` (escaped quote inside the awk string).
- (5) `[[ -e "$f" ]] || continue` handles the no-match case, where `*.txt` stays literal; `mv --` ends options so a file named `-x.txt` isn't read as a flag; `${f%.txt}` strips the suffix.
