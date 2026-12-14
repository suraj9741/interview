# 07 · Bash scripting and Linux text tools

![How a log-analysis pipeline transforms data at each pipe](diagrams/dv-07-bash-pipeline.drawio.svg)

**Why this matters:** the JD asks for "Strong scripting and automation skills in Bash, Python, or Go", and the recruiter said "they can ask anything, code included". Bash is your strongest language, so choose it when they let you pick.

**Topics you missed before (NiCE, AWS Admin, Kentik):** `grep -E`, `sed -i`, `find -mtime` and awk fields. Each one is explained below, with the output **without** the flag and **with** it.

**Tested scripts:** the folder [labs/bash/](labs/bash/) has `log_report.sh`, `cleanup_old_logs.sh`, `health_check.sh` and `cert_expiry.sh`, plus `sample-access.log`. All of them run and pass `shellcheck` (checked 12 Dec 2026). The outputs shown below are real.

---

## 1. The script header every answer should start with

```bash
#!/usr/bin/env bash
set -euo pipefail
```

**What each part does, and what goes wrong without it:**

- **`#!/usr/bin/env bash`** is the shebang line. It runs the script with the first `bash` found on `PATH`, which works on every Linux distro and on macOS. `#!/bin/bash` would hard-code the path. Without a shebang, the script runs with whatever shell calls it. That may be `sh` (dash on Ubuntu), and then bash features such as `[[ ]]` break.
- **`set -e`** makes the script stop as soon as any command fails (returns non-zero). Without it, the script carries on after a failed `cd`, and could then run `rm -rf *` in the wrong directory.
- **`set -u`** makes it an error to use a variable that was never set. Without it, `rm -rf "$DIR/"` with `DIR` unset becomes `rm -rf /`.
- **`set -o pipefail`** makes a pipeline fail if **any** command in it fails. Without it, `false | true` returns 0, so a failed `curl` piped into `grep` looks like success.
- **Related options:**
  - `set -x` prints each command before it runs, which helps with debugging.
  - `trap 'cleanup' EXIT` runs a cleanup function whenever the script exits.
  - `trap 'echo "failed at line $LINENO"' ERR` tells you which line failed.

**When not to use `-e`:** in loops that must keep going after a failure. For example, `health_check.sh` uses `set -uo pipefail` (without `-e`) and checks the exit codes itself.

---

## 2. Variables, quoting, tests: the 10 rules

1. **Always quote variables**, for example `"$file"`. Without quotes, a filename with a space becomes two arguments.
2. `${1:?usage: …}` uses `$1`. If `$1` is missing or empty, it prints the message and exits.
3. `${2:-3}` uses `$2`, or `3` if `$2` is not given.
4. `$(command)` runs a command and puts its output in place (command substitution). Use it instead of backticks.
5. `$((a + b))` does integer arithmetic. **Bash has no decimal numbers**, so use `awk` or `bc` for decimals.
6. Prefer `[[ … ]]` (bash) over `[ … ]` (POSIX). `[[ ]]` does not split words, and it supports `&&`, `=~` regex and pattern matching.
7. File tests: `-f` is a regular file, `-d` a directory, `-r` readable, `-x` executable, `-s` not empty, and `-e` exists.
8. Compare strings with `==` and `!=`. Compare integers with `-eq -ne -lt -gt`, or with `(( a < b ))`.
9. Special variables: `$?` is the exit code of the last command, `$#` is the number of arguments, `"$@"` is all the arguments with each one quoted separately, and `$0` is the script's name.
10. Functions look like `name() { local x="$1"; … ; return 0; }`. The word `local` keeps a variable inside the function.

**Parameter expansion (used in `cert_expiry.sh`).** These cut parts out of a variable without calling another program. The examples use `target=api.example.com:8443`:

| Expression | Result and meaning |
|---|---|
| `${target%%:*}` | `api.example.com`: removes the **longest** match of `:*` from the **end** |
| `${target##*:}` | `8443`: removes the longest match of `*:` from the **start** |
| `${target%:*}` / `${target#*:}` | The same, but removing the **shortest** match |
| `${#target}` | `20`: the length |
| `${target/example/acme}` | `api.acme.com:8443`: replaces the first match |
| `${target:0:3}` | `api`: a substring (start at 0, take 3 characters) |

---

## 3. grep (you missed `-E`)

grep prints the lines that match a pattern.

```bash
grep -E '" 5[0-9]{2} ' sample-access.log
```

| Flag | Meaning |
|---|---|
| `-E` | **Extended regex**: `+ ? { } \| ( )` work as operators without backslashes. Same as the old `egrep`. |
| `-i` | Ignore upper and lower case |
| `-v` | Invert: print lines that do **not** match |
| `-c` | Count the matching lines |
| `-n` | Show line numbers |
| `-o` | Print only the part that matched |
| `-r` / `-R` | Search directories recursively |
| `-l` | Print only the names of files that match |
| `-w` | Match whole words only |
| `-A 3` / `-B 3` / `-C 3` | Also print 3 lines After, Before, or around each match |
| `-F` | Fixed string, not a regex. Fast, and safe for text with dots or brackets. |
| `-P` | Perl regex (`\d`, lookahead). GNU grep only. |

**Without `-E` and with `-E`:**

```text
$ grep '" 5[0-9]{2} ' sample-access.log        # basic regex: { } are literal characters
(no output)

$ grep -E '" 5[0-9]{2} ' sample-access.log     # extended: {2} means "exactly 2 times"
10.0.1.7 - - [17/Dec/2026:09:00:02 +0530] "POST /api/v1/seal HTTP/1.1" 502 0 ...
10.0.1.9 - - [17/Dec/2026:09:00:04 +0530] "POST /api/v1/seal HTTP/1.1" 500 0 ...
10.0.1.7 - - [17/Dec/2026:09:00:07 +0530] "POST /api/v1/seal HTTP/1.1" 503 0 ...
```

- In basic regex, `{2}` is read as the literal characters `{2}`, so nothing matches. You would have to write `5[0-9]\{2\}`.
- The pattern `" 5[0-9]{2} ` starts at the closing quote of the request and includes the spaces around the status code. This means a `500` inside a URL or a byte count does not match.

More examples to type once yourself:

```bash
grep -Ei 'error|timeout' app.log            # either word, any case
grep -c ' 500 ' access.log                  # how many 500s
grep -v healthz access.log                  # drop probe noise
grep -rn 'password' --include='*.yaml' .    # find secrets committed in YAML
grep -oE '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' access.log | sort -u   # unique IPs
```

---

## 4. awk (fields and maths)

awk splits each line into fields on spaces. The fields are `$1, $2, …`. `NF` is the number of fields, so `$NF` is the last field, and `$0` is the whole line. For our sample log line, the fields are:

```text
$1=10.0.1.7  $2=-  $3=-  $4=[17/Dec/2026:09:00:02  $5=+0530]  $6="POST  $7=/api/v1/seal
$8=HTTP/1.1"  $9=502  $10=0  $11="-"  $12="sealing-cli/3.3"  $13=2.501 (= $NF)
```

| Command | What it does |
|---|---|
| `awk '{print $1}' f` | Prints the first field (the client IP) |
| `awk '$9 ~ /^5[0-9][0-9]$/' f` | Prints lines where field 9 matches the regex. A pattern with no action prints the line. |
| `awk '$9 >= 500' f` | A numeric comparison on field 9 |
| `awk -F: '{print $1}' /etc/passwd` | `-F:` makes `:` the field separator |
| `awk '{sum += $10} END {print sum}' f` | Adds up the bytes. The `END` block runs after the last line. |
| `awk '{c[$9]++} END {for (k in c) print k, c[k]}' f` | Counts each status code with an associative array. It replaces `sort \| uniq -c`. |
| `awk -v t=5 '$NF > t' f` | `-v` passes a shell value into awk as a variable |
| `awk 'NR==1'` / `NR>1` | The first line only, or skip the header line. `NR` is the line number. |

**Why use awk instead of grep here?** grep finds lines, but awk understands **columns** and can do **arithmetic**. "The status code is 5xx" is a statement about field 9, and grep can only approximate it with a careful regex. "The average latency" needs maths with decimals, which grep and bash cannot do.

**Without a field condition and with one:**

```text
$ awk '/5[0-9][0-9]/' sample-access.log | wc -l     # regex on the whole line
8                                                   # every line matches ("512", "+0530"...)
$ awk '$9 ~ /^5[0-9][0-9]$/' sample-access.log | wc -l   # regex on field 9 only, anchored
3
```

The first command matches every line, because text such as "512" or "+0530" appears somewhere in each line. The second checks only field 9, from start (`^`) to end (`$`), so it finds the 3 real 5xx responses.

---

## 5. sed (you missed `-i`)

sed edits text line by line. The most common use is search and replace.

```bash
sed -i 's/LOG_LEVEL=info/LOG_LEVEL=debug/' app.env
```

- **`s/old/new/`** replaces the first match on each line.
- **`s/old/new/g`** replaces every match on the line. The `g` means global.
- **`-i`** edits the file **in place**. Without `-i`, sed prints the result to the screen and the file stays unchanged.
- **`-i.bak`** edits in place and keeps a backup called `app.env.bak`. Do this on servers.
- **`-n '5,10p'`** prints only lines 5 to 10. `-n` turns off the normal printing, and `p` prints the chosen lines.
- **`'/^#/d'`** deletes comment lines.
- **`-E`** turns on extended regex, the same as `grep -E`.
- **`s|/old/path|/new/path|`** shows that any character can be the delimiter. This is useful when the text contains `/`.

**Without `-i` and with `-i`:**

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

On macOS and BSD, sed needs `sed -i '' 's/…/…/'`, with an explicit empty backup suffix. On Linux, `-i` alone works.

---

## 6. find (you missed `-mtime`)

find searches for files by name, type, age and size.

```bash
find /var/log/myapp -type f -name '*.log' -mtime +7 -delete
```

- **`/var/log/myapp`** is where the search starts. find searches all subfolders by default.
- **`-type f`** keeps only regular files. `d` means directories and `l` means symlinks. Without it, you might match a directory called `x.log`.
- **`-name '*.log'`** matches the file name. **Quote the pattern**, so the shell does not expand `*` in the current directory first. `-iname` ignores case.
- **`-mtime +7`** means modified **more than 7 days ago**. find counts in whole 24-hour units and rounds down, so `+7` really means at least 8 full days. `-mtime -7` means within the last 7 days, and `-mtime 7` means exactly 7.
- **`-mmin -30`** means modified in the last 30 minutes.
- **`-size +100M`** means bigger than 100 MB.
- **`-maxdepth 1`** stops find from going into subfolders.
- **`-delete`** deletes what matched. **Run it with `-print` first** as a dry run. That is what `cleanup_old_logs.sh` does.
- **`-exec gzip {} \;`** runs the command once for each file. **`-exec gzip {} +`** runs it once with many files at a time, which is faster.

Real output of the lab, with one file dated 10 days ago and one from today:

```text
$ ./cleanup_old_logs.sh /tmp/lt 7
Files under /tmp/lt older than 7 days:
/tmp/lt/old.log
Dry run. Re-run with --yes to delete.
```

**Without `-mtime +7`**, the list would also include `new.log`, and running with `--yes` would delete today's log.

**The disk is full. The classic investigation:**

```bash
df -h                                   # which filesystem is full (-h human sizes)
du -xh / --max-depth=1 2>/dev/null | sort -rh | head   # biggest top-level dirs on this filesystem
find / -xdev -type f -size +500M 2>/dev/null           # big files, same filesystem only
lsof +L1                                # deleted files still held open by a process (space not freed until it restarts)
```

- `-x` (in du) and `-xdev` (in find) keep the search on one filesystem, so it does not wander into `/proc` or mounted volumes.
- `sort -rh` sorts in reverse and understands human sizes, so `2G` comes before `900M`.
- `2>/dev/null` hides the "permission denied" messages.

---

## 7. The pipeline in the diagram: top client IPs

```bash
awk '{ print $1 }' sample-access.log | sort | uniq -c | sort -rn | head -n 3
```

What each step does, with the output from the sample log:

1. **`awk '{print $1}'`** keeps only the column we care about. The output is 8 lines with one IP each: `10.0.1.5`, `10.0.1.7`, `10.0.1.5`, and so on.
2. **`| sort`** puts identical IPs next to each other. This is needed because **`uniq` only joins duplicates that are next to each other**. Without sort, `uniq -c` gives wrong counts.
3. **`| uniq -c`** joins the duplicates and puts the count in front of each line: `4 10.0.1.5`, `3 10.0.1.7`, `1 10.0.1.9` (still in IP order).
4. **`| sort -rn`** puts the biggest count first. `-n` sorts as numbers (otherwise "10" comes before "9"), and `-r` reverses the order.
5. **`| head -n 3`** keeps the top 3.

**Without `sort` before `uniq -c`:**

```text
$ awk '{print $1}' sample-access.log | uniq -c
      1 10.0.1.5
      1 10.0.1.7
      1 10.0.1.5
      ...            # 10.0.1.5 appears several times with count 1
```

**Without `-n` in the second sort**, the counts are compared as text, so `10` would come before `9`.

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

The important lines, one by one (see [the script](labs/bash/log_report.sh)):

- **`log="${1:?usage: …}"`** makes the first argument required.
- **`top="${2:-3}"`** makes the second argument optional, with 3 as the default.
- **`[[ -r "$log" ]] || { echo … >&2; exit 1; }`** checks that the file is readable. If it is not, it writes an error to **stderr** (`>&2`) and exits with 1. The braces `{ …; }` group commands, and they need the `;` before the closing `}`.
- **`total=$(wc -l < "$log")`** counts the lines. With `< file`, `wc -l` prints only the number. `wc -l file` would print `8 sample-access.log`, and you would have to cut off the name.
- **`errors=$(awk '$9 ~ /^5[0-9][0-9]$/' "$log" | wc -l)`** counts the 5xx responses using field 9.
- **`awk -v e=… -v t=… 'BEGIN { printf "%.1f%%" … }'`** does the decimal maths in awk.
  - The `BEGIN` block runs before awk reads any input, so no input file is needed.
  - `%%` prints a literal `%` sign.
  - `(t ? e*100/t : 0)` avoids dividing by zero when the log is empty.
- **`grep -E '" 5[0-9]{2} ' … | awk '{print $9}' | sort | uniq -c | sort -rn`** finds the 5xx lines, takes the status code, and counts each code.
- **`awk '{ print $NF, $6, $7 }' | tr -d '"' | sort -rn | head`** finds the slowest requests.
  - The last field (`$NF`) is the response time.
  - `$6` is `"POST`, so `tr -d '"'` deletes the quote characters.
  - Sorting numbers in reverse puts the slowest first.

---

## 9. `health_check.sh` (loops, retries, exit codes)

```bash
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time "$timeout" "$url")
```

**What each curl flag does, and what goes wrong without it:**

- **`-s`** (silent) hides the progress bar. Without it, the progress meter adds junk to the output.
- **`-o /dev/null`** throws the response body away. Without it, the HTML or JSON body is printed and mixed into `$code`.
- **`-w '%{http_code}'`** prints only the status code after the request finishes. Without it, you would have to parse the headers.
- **`--max-time 5`** gives up after 5 seconds in total. Without it, a server that hangs blocks the script forever.
- **Related flags:**
  - `-f` makes curl exit with non-zero when the HTTP status is 400 or higher.
  - `-I` sends a HEAD request and shows only the headers.
  - `-L` follows redirects.
  - `-k` ignores TLS errors. Never use it in production checks.
  - `-v` shows debug details: DNS, the TLS handshake and the headers.
  - `--retry 3` retries the request.
  - `-w '%{time_total}'` prints the latency.

Real run against a local server:

```text
OK    http://127.0.0.1:8098/healthz
  http://127.0.0.1:8098/missing attempt 1/3 -> HTTP 404
  http://127.0.0.1:8098/missing attempt 2/3 -> HTTP 404
  http://127.0.0.1:8098/missing attempt 3/3 -> HTTP 404
FAIL  http://127.0.0.1:8098/missing
rc=1
```

- `for attempt in $(seq 1 "$retries")` loops over 1, 2 and 3. `sleep $((attempt * 2))` waits 2, then 4, then 6 seconds, which is a linear backoff.
- `ok=true` and then `if $ok` actually runs the command `true` or `false`. This is a common bash idiom for true/false values.
- Diagnostic messages go to stderr (`>&2`) and results go to stdout. This lets you pipe the results without the noise.
- `exit "$failed"` sets the exit code, and **the exit code is how other tools read the result**. Cron, Jenkins, a Kubernetes CronJob and Nagios all decide pass or fail from it. Your Blackbox Exporter work is the production version of this script.

---

## 10. `cert_expiry.sh` (you had an SSL-expiry incident: this is the fix)

```bash
end=$(echo | openssl s_client -servername "$host" -connect "$host:$port" 2>/dev/null \
      | openssl x509 -noout -enddate | cut -d= -f2)
days=$(( ( $(date -d "$end" +%s) - $(date +%s) ) / 86400 ))
```

What each piece does:

- **`echo |`** sends an empty line, so `s_client` closes the connection instead of waiting for input.
- **`openssl s_client -connect host:port`** opens a TLS connection and prints the server's certificate chain.
- **`-servername "$host"`** sends **SNI** (the name of the site you want). Without it, a server that hosts many sites, such as an ALB, CloudFront or nginx, may return its **default** certificate, and you check the wrong one.
- **`2>/dev/null`** hides the handshake messages.
- **`openssl x509 -noout -enddate`** reads the certificate. `-noout` stops it from printing the certificate itself, and `-enddate` prints a line like `notAfter=Jan  1 07:28:40 2027 GMT`.
- **`cut -d= -f2`** splits that line on `=` and takes the second part, which is the date.
- **`date -d "$end" +%s`** converts the date to seconds since 1970 (epoch seconds). This is GNU date. On macOS, use `date -j -f`.
- **`/ 86400`** divides by the number of seconds in a day.

Real run with a test certificate that lasts 20 days:

```text
$ ./cert_expiry.sh 30 localhost:8443
WARN  localhost:8443 expires in 19 days (Jan  1 07:28:40 2027 GMT)      # rc=1
$ ./cert_expiry.sh 10 localhost:8443
OK    localhost:8443 expires in 19 days                                 # rc=0
```

**The better production answer:** ACM certificates renew automatically. For other certificates, use cert-manager in Kubernetes, and add a Blackbox Exporter alert on `probe_ssl_earliest_cert_expiry` at 30, 14 and 7 days ([09](09-observability.md)).

---

## 11. Quick-fire one-liners they might ask

| Task | Command |
|---|---|
| Processes using the most memory | `ps aux --sort=-%mem \| head` |
| Who is listening on port 8080 | `ss -tlnp \| grep :8080` (`-t` TCP, `-l` listening, `-n` numbers not names, `-p` show the process) |
| Follow a log and filter it | `tail -F app.log \| grep --line-buffered ERROR` (`-F` keeps following after log rotation) |
| Count ERROR lines per hour | `grep ERROR app.log \| awk '{print substr($2,1,2)}' \| sort \| uniq -c` |
| Replace text in many files | `grep -rl 'old.example.com' . \| xargs sed -i 's/old\.example\.com/new.example.com/g'` |
| Run a command in every pod | `kubectl get pods -n x -o name \| xargs -I{} kubectl exec {} -n x -- date` |
| Check that a port is open | `nc -zv host 5432` or `timeout 3 bash -c '</dev/tcp/host/5432'` |
| The last 10 failed SSH logins | `grep 'Failed password' /var/log/auth.log \| tail` or `journalctl -u ssh --since today` |
| Archive and compress a folder | `tar -czf backup-$(date +%F).tar.gz /etc/myapp` (`-c` create, `-z` gzip, `-f` file name; `-x` extract, `-t` list) |
| Read a file line by line | `while IFS= read -r line; do …; done < file` (`IFS=` keeps leading spaces, `-r` keeps backslashes) |

---

## 12. Live-coding drills (do them from a blank file, out loud)

1. Print the 5 most frequent error messages in `app.log`. These are lines that contain `ERROR`, and the message is the text after the first `: `.
2. Write a script that takes a directory and prints its 3 largest files with their sizes.
3. Write a script that checks whether a service (`nginx`) is active, restarts it if not, and writes a log line with a timestamp.
4. Using the sample log, find the average response time of `POST /api/v1/seal` requests. For the sample, the answer is (2.501 + 0.950 + 1.802 + 0.002) / 4 = 1.314.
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

- **Answer 1:** `cut -d: -f2-` splits each line on `:` and keeps field 2 through to the end.
- **Answer 3:** `systemctl is-active --quiet` returns 0 if the service is active and prints nothing. The `||` runs the block in braces only when the check fails.
- **Answer 4:** `$6=="\"POST"` compares field 6 with the literal text `"POST`. The `\"` is an escaped quote inside the awk string.
- **Answer 5:**
  - `[[ -e "$f" ]] || continue` handles the case where no file matches. In that case `*.txt` stays as the literal text `*.txt`, and the loop skips it.
  - `mv --` marks the end of options, so a file called `-x.txt` is not read as a flag.
  - `${f%.txt}` removes the `.txt` ending.
