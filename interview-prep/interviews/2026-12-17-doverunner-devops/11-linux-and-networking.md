# 11 · Linux and networking fundamentals

![What happens when a client calls https://in-api.example.com: DNS, TCP, TLS, HTTP, and where each can fail](diagrams/dv-11-request-path.drawio.svg)

**Why:** "technically rigorous" in the JD usually means fundamentals questions between the tool questions: "what happens when you type a URL", "server is slow, what do you check", "TCP vs UDP". Your 15-day plan Day 1-2 covered Linux basics; this is the interview-shaped version.

---

## 1. "What happens when you curl https://in-api.example.com/v1/seal?" (the classic)

1. **DNS resolution:** the resolver checks `/etc/hosts` (per `/etc/nsswitch.conf`), then the configured DNS server (`/etc/resolv.conf`, systemd-resolved). Recursive resolver walks root → `.com` TLD → the domain's authoritative servers (e.g. Route 53) → gets an A/AAAA record (or a CNAME chain). TTL decides caching.
2. **TCP connection:** **3-way handshake** to port 443: SYN → SYN-ACK → ACK. Client uses a random **ephemeral port** (32768-60999 on Linux).
3. **TLS handshake** (TLS 1.3: 1 round trip): ClientHello (with **SNI** = hostname, supported ciphers) → ServerHello + certificate → client **verifies the certificate chain** against trusted CAs, the hostname, and expiry → key exchange (ECDHE) → encrypted session.
4. **HTTP request:** `POST /v1/seal HTTP/1.1` (or HTTP/2) with headers (Host, Authorization, Content-Type) and body.
5. **Server side:** load balancer (ALB) terminates TLS, picks a healthy target, forwards to the pod/instance; app processes; response with status code.
6. **Response**, connection reused (keep-alive) or closed (FIN/ACK).

**Where each fails and the tool to prove it:**

| Step | Failure symptom | Tool |
|---|---|---|
| DNS | `Could not resolve host` | `dig +short in-api.example.com`, `dig @8.8.8.8 …`, `nslookup` |
| TCP | `Connection refused` (nothing listening / RST) vs `Connection timed out` (firewall/SG/NACL drop, routing) | `nc -zv host 443`, `telnet`, `traceroute`/`mtr`, `ss -tlnp` on the server |
| TLS | `certificate has expired`, `hostname mismatch`, `unable to get local issuer certificate` | `openssl s_client -connect host:443 -servername host`, `curl -v` |
| HTTP | 4xx (client side: auth 401/403, 404 path), 5xx (server: 500 app, 502/503/504 proxy/LB) | `curl -v`, `-w '%{http_code} %{time_total}'`, LB logs |

`curl -v` shows all of it: resolved IP, connect, TLS version and cert, request headers, response headers. `curl -w 'dns:%{time_namelookup} connect:%{time_connect} tls:%{time_appconnect} ttfb:%{time_starttransfer} total:%{time_total}\n' -o /dev/null -s URL` breaks latency down by phase.

---

## 2. Networking facts to have exact

| Topic | Fact |
|---|---|
| OSI vs TCP/IP | L7 application (HTTP, DNS) · L4 transport (TCP, UDP) · L3 network (IP, routing) · L2 data link (Ethernet, MAC) · L1 physical. ALB = L7, NLB = L4. |
| TCP vs UDP | TCP: connection, ordered, reliable (retransmit), flow/congestion control: HTTP, SSH, DB. UDP: connectionless, no guarantees, low overhead: DNS queries, video, VoIP, QUIC (HTTP/3). |
| Ports | 22 SSH · 53 DNS (UDP + TCP for large/zone transfer) · 80 HTTP · 443 HTTPS · 3306 MySQL · 5432 PostgreSQL · 6379 Redis · 9090 Prometheus · 9100 node_exporter · 9115 blackbox · 3000 Grafana · 6443 Kubernetes API · 2379-2380 etcd · 10250 kubelet |
| CIDR | /16 = 65,536 addresses, /20 = 4,096, /24 = 256, /28 = 16. AWS reserves **5 per subnet** (network, VPC router, DNS, future, broadcast) → a /24 gives 251 usable. Private ranges: 10/8, 172.16/12, 192.168/16; 100.64/10 (CGNAT, used for EKS secondary CIDRs). |
| DNS records | A (IPv4), AAAA (IPv6), CNAME (alias to another name; not at zone apex), Route 53 **Alias** (apex allowed, free queries to AWS targets), MX, TXT (SPF, verification), NS, SOA, SRV, CAA (which CAs may issue certs) |
| TCP states | `LISTEN`, `ESTABLISHED`, `TIME_WAIT` (closer waits 2×MSL; many = lots of short connections → use keep-alive/pooling), `CLOSE_WAIT` (the app didn't close its socket: **app bug**, leak) |
| HTTP | 200 OK · 201 Created · 204 No Content · 301/302 redirect · 304 Not Modified · 400 Bad Request · 401 Unauthenticated · 403 Forbidden · 404 · 408 timeout · 429 Too Many Requests · 500 · 502 · 503 · 504 |
| Load balancing algorithms | Round robin, least outstanding requests (ALB option), hash (NLB flow hash) |
| NAT | Private IPs share a public IP outbound; SNAT. AWS NAT GW for private subnets. |
| TLS | Certificate = public key + identity signed by a CA. Chain: leaf → intermediate → root. mTLS = both sides present certs (service mesh, B2B APIs). |

---

## 3. Linux: the "server is slow" checklist (USE method)

```bash
uptime                      # load average 1/5/15 min vs number of CPUs (nproc)
top / htop                  # CPU %us (user) %sy (system) %wa (I/O wait) %st (steal: noisy neighbour on VMs)
free -h                     # memory; "available" matters, not "free" (cache is reclaimable)
vmstat 1 5                  # r (run queue), si/so (swap in/out: bad), wa
iostat -xz 1 3              # disk: %util near 100, await (latency ms)
df -h ; df -i               # disk space; inodes (millions of tiny files can exhaust inodes with space left)
ss -s ; ss -tanp | head     # socket summary; connections per state/process
dmesg -T | tail -50         # kernel: OOM killer, disk errors, NIC issues
journalctl -u myapp --since "30 min ago" -p err   # service logs, errors only
```

| Signal | Likely meaning |
|---|---|
| Load average ≫ CPU count, high `%us` | CPU-bound: find the process (`top`, `pidstat`) |
| High load, low CPU, high `%wa` | Waiting on disk I/O |
| `si/so` > 0, low available memory | Swapping: memory pressure; OOM soon |
| `dmesg`: "Out of memory: Killed process" | OOM killer chose a process (highest oom_score) |
| `%st` high | Hypervisor stealing CPU (burstable T-instance out of credits!) |
| Many `CLOSE_WAIT` | App not closing connections |
| Disk 100% but `du` doesn't add up | Deleted files still held open: `lsof +L1`, restart the process |

**Load average explained:** average number of processes **running or waiting** (for CPU, and on Linux also uninterruptible I/O) over 1, 5, 15 minutes. On a 4-CPU box, 4.0 = fully busy; 8.0 = processes queueing.

---

## 4. Processes, signals, systemd

| Topic | Fact |
|---|---|
| Process states | R running, S sleeping, D uninterruptible (I/O; can't be killed), Z zombie (exited, parent didn't `wait()`: fix the parent), T stopped |
| Signals | 1 SIGHUP (reload config for many daemons), 2 SIGINT (Ctrl-C), **9 SIGKILL** (can't be caught; no cleanup), **15 SIGTERM** (polite stop; default `kill`), 19 SIGSTOP |
| `kill -15 PID` then `kill -9` | Always try TERM first |
| `nohup cmd &` / `disown` | Keep running after logout (better: a systemd service) |
| `ps -ef --forest` | Process tree |
| `lsof -p PID` / `lsof -i :8080` | Open files / who uses a port |
| `strace -p PID` | System calls (what is it stuck on?) |

**systemd unit (write it if asked to "run a script as a service"):**
```ini
# /etc/systemd/system/healthcheck.service
[Unit]
Description=Endpoint health checker
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=monitor
ExecStart=/usr/local/bin/healthcheck https://in-api.example.com/healthz
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl daemon-reload          # re-read unit files after editing
sudo systemctl enable --now healthcheck   # start at boot + start now
systemctl status healthcheck          # state, PID, last log lines
journalctl -u healthcheck -f          # follow its logs
```
For "run every 5 minutes" use a **systemd timer** or cron: `*/5 * * * * /usr/local/bin/check.sh >> /var/log/check.log 2>&1` (fields: minute hour day-of-month month day-of-week).

---

## 5. Permissions and users

- `rwx` for user/group/others; numeric `chmod 640 file` = rw-r-----. `chmod 755` dirs/scripts; private keys `600` (ssh refuses keys readable by others).
- `chown app:app file`; `umask 022` default.
- setuid/setgid/sticky (`/tmp` has sticky bit: users can't delete others' files).
- `sudo -l` (what can I run), `/etc/sudoers` edited with `visudo`.
- SSH hardening (your Ansible "hardening"): key auth only (`PasswordAuthentication no`), `PermitRootLogin no`, non-default users, fail2ban, firewall (ufw/iptables/security groups), automatic security updates; on AWS prefer **SSM Session Manager** (no port 22 open at all).

---

## 6. Likely questions with model answers

**Q1. What happens when you type a URL?** → §1, in order, 60 seconds.

**Q2. Connection refused vs connection timed out?** → Refused: host reachable, nothing listening on that port (RST). Timed out: packets dropped (firewall/SG/NACL), wrong route, host down.

**Q3. Server is slow: what do you check?** → §3 in order: load vs CPUs, CPU breakdown, memory/swap, disk I/O, disk space/inodes, network/sockets, kernel log, app logs. "I check resources first, then the app, then dependencies."

**Q4. Difference between SIGTERM and SIGKILL?** → TERM can be caught for graceful shutdown; KILL can't. Kubernetes and Docker send TERM, wait the grace period, then KILL.

**Q5. DNS works from my laptop but not from the pod.** → Pod uses CoreDNS (`/etc/resolv.conf` in the pod: `nameserver 10.100.0.10`, search domains, `ndots:5`); check CoreDNS pods and logs, NetworkPolicy blocking UDP/TCP 53 to kube-system, VPC DNS resolver limits, private hosted zone associated with the VPC.

**Q6. How do you find which process is using port 8080?** → `ss -tlnp | grep :8080` or `lsof -i :8080`.

**Q7. Disk full, but you deleted the big log file and space didn't come back.** → A process still holds it open; `lsof +L1` shows deleted-but-open files; restart/reload that process (or truncate with `: > file` next time instead of deleting).
