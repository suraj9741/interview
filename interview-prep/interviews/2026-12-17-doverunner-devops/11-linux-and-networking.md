# 11 · Linux and networking fundamentals

![What happens when a client calls https://in-api.example.com: DNS, TCP, TLS, HTTP, and where each can fail](diagrams/dv-11-request-path.drawio.svg)

**Why this chapter matters:** when a JD says "technically rigorous", it usually means fundamentals questions mixed in with the tool questions. Examples: "What happens when you type a URL?", "A server is slow, what do you check?" and "TCP vs UDP?" Days 1 and 2 of your 15-day plan covered Linux basics. This chapter is the version shaped for interviews.

---

## 1. "What happens when you curl https://in-api.example.com/v1/seal?" (the classic)

1. **DNS resolution.** The resolver first checks `/etc/hosts` (the order is set in `/etc/nsswitch.conf`). Then it asks the configured DNS server (from `/etc/resolv.conf`, or systemd-resolved). A recursive resolver walks the tree: the root servers, then the `.com` servers, then the domain's authoritative servers (for example Route 53). It gets back an A or AAAA record, possibly after following a chain of CNAMEs. The TTL decides how long the answer is cached.
2. **TCP connection.** The client opens a connection to port 443 with the **3-way handshake**: SYN, then SYN-ACK, then ACK. The client uses a random **ephemeral port** (32768-60999 on Linux).
3. **TLS handshake.** TLS 1.3 needs only 1 round trip.
   - The client sends a ClientHello with **SNI** (the hostname) and the ciphers it supports.
   - The server replies with a ServerHello and its certificate.
   - The client **verifies the certificate chain** against trusted CAs, and checks the hostname and the expiry date.
   - They exchange keys (ECDHE), and the session is now encrypted.
4. **HTTP request.** The client sends `POST /v1/seal HTTP/1.1` (or HTTP/2) with headers (Host, Authorization, Content-Type) and a body.
5. **Server side.** The load balancer (an ALB) ends the TLS connection, picks a healthy target, and forwards the request to the pod or instance. The app processes it and sends back a response with a status code.
6. **Response.** The connection is either kept open for reuse (keep-alive) or closed (FIN/ACK).

**Where each step can fail, and the tool that proves it:**

- **DNS** fails with `Could not resolve host`. Check with `dig +short in-api.example.com`, `dig @8.8.8.8 …` or `nslookup`.
- **TCP** fails in two different ways:
  - `Connection refused` means nothing is listening on that port, so the server sent back a reset (RST).
  - `Connection timed out` means the packets were dropped, by a firewall, a security group or a NACL, or by a routing problem.
  - Check with `nc -zv host 443`, `telnet`, `traceroute` or `mtr`, and with `ss -tlnp` on the server.
- **TLS** fails with errors such as `certificate has expired`, `hostname mismatch` or `unable to get local issuer certificate`. Check with `openssl s_client -connect host:443 -servername host` or `curl -v`.
- **HTTP** fails with a 4xx or 5xx code. A 4xx is on the client side: 401 or 403 for auth, 404 for a wrong path. A 5xx is on the server side: 500 from the app, and 502, 503 or 504 from a proxy or load balancer. Check with `curl -v`, with `-w '%{http_code} %{time_total}'`, and with the load balancer logs.

`curl -v` shows everything: the resolved IP, the connection, the TLS version and certificate, the request headers and the response headers.

To break the latency down by phase, run:

`curl -w 'dns:%{time_namelookup} connect:%{time_connect} tls:%{time_appconnect} ttfb:%{time_starttransfer} total:%{time_total}\n' -o /dev/null -s URL`

---

## 2. Networking facts to have exact

**OSI vs TCP/IP layers.** Layer 7 is the application (HTTP, DNS). Layer 4 is transport (TCP, UDP). Layer 3 is the network (IP, routing). Layer 2 is data link (Ethernet, MAC addresses). Layer 1 is physical. An ALB works at layer 7, and an NLB works at layer 4.

**TCP vs UDP.**

- TCP is connection-based, ordered and reliable (it retransmits lost data), and it has flow and congestion control. It is used for HTTP, SSH and databases.
- UDP has no connection and no guarantees, but very little overhead. It is used for DNS queries, video, VoIP, and QUIC (HTTP/3).

**Common ports:**

| Port | Service |
|---|---|
| 22 | SSH |
| 53 | DNS (UDP, and TCP for large answers and zone transfers) |
| 80 / 443 | HTTP / HTTPS |
| 3306 / 5432 / 6379 | MySQL / PostgreSQL / Redis |
| 9090 / 9100 / 9115 / 3000 | Prometheus / node_exporter / blackbox exporter / Grafana |
| 6443 / 2379-2380 / 10250 | Kubernetes API / etcd / kubelet |

**CIDR sizes.**

- /16 = 65,536 addresses, /20 = 4,096, /24 = 256, and /28 = 16.
- AWS reserves **5 addresses in every subnet** (the network address, the VPC router, DNS, one for future use, and broadcast). So a /24 gives 251 usable addresses.
- The private ranges are 10/8, 172.16/12 and 192.168/16. The range 100.64/10 (meant for carrier-grade NAT) is used for EKS secondary CIDRs.

**DNS record types.**

- A is an IPv4 address and AAAA is an IPv6 address.
- CNAME is an alias to another name. It cannot be used at the zone apex (the bare domain).
- A Route 53 **Alias** record can be used at the apex, and queries to AWS targets are free.
- MX is for mail, TXT for text (SPF, domain verification), NS for name servers, SOA for zone details, SRV for services, and CAA for which CAs may issue certificates.

**TCP states.**

- `LISTEN` means waiting for connections, and `ESTABLISHED` means connected.
- `TIME_WAIT` means the side that closed the connection waits for 2×MSL. Many of them mean lots of short connections, so use keep-alive or connection pooling.
- `CLOSE_WAIT` means the app did not close its socket. That is an **app bug**, a connection leak.

**HTTP status codes.** 200 OK, 201 Created, 204 No Content, 301/302 redirect, 304 Not Modified, 400 Bad Request, 401 Unauthenticated, 403 Forbidden, 404 Not Found, 408 Request Timeout, 429 Too Many Requests, 500, 502, 503 and 504.

**Load balancing algorithms.** Round robin, least outstanding requests (an ALB option), and hashing (an NLB hashes each flow).

**NAT.** Many private IPs share one public IP for outbound traffic. This is source NAT (SNAT). On AWS, a NAT gateway does this for private subnets.

**TLS.** A certificate is a public key plus an identity, signed by a CA. The chain goes from the leaf certificate to an intermediate and then to the root. mTLS means both sides present certificates, as in a service mesh or B2B APIs.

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

**What the signals usually mean:**

- **Load average far above the CPU count, with high `%us`:** the server is CPU-bound. Find the process with `top` or `pidstat`.
- **High load, low CPU use, high `%wa`:** processes are waiting on disk I/O.
- **`si`/`so` above 0 and little available memory:** the server is swapping, which means memory pressure. An OOM kill may come soon.
- **`dmesg` shows "Out of memory: Killed process":** the OOM killer chose a process to kill (the one with the highest oom_score).
- **High `%st`:** the hypervisor is taking CPU away from the VM. On AWS this often means a burstable T instance has run out of CPU credits.
- **Many connections in `CLOSE_WAIT`:** the app is not closing its connections.
- **The disk is 100% full but `du` does not add up:** deleted files are still held open by a process. Find them with `lsof +L1`, and restart that process.

**Load average explained.** It is the average number of processes that are **running or waiting**, over the last 1, 5 and 15 minutes. "Waiting" means waiting for a CPU, and on Linux it also includes waiting on uninterruptible I/O. On a 4-CPU server, 4.0 means fully busy, and 8.0 means processes are queueing.

---

## 4. Processes, signals, systemd

**Process states.** R is running, S is sleeping, and D is uninterruptible sleep (waiting on I/O; it cannot be killed). Z is a zombie: the process has exited but its parent never called `wait()`, so fix the parent. T is stopped.

**Signals.**

- 1 SIGHUP makes many daemons reload their config.
- 2 SIGINT is what Ctrl-C sends.
- **9 SIGKILL** cannot be caught, so the process gets no chance to clean up.
- **15 SIGTERM** is a polite request to stop. It is what `kill` sends by default.
- 19 SIGSTOP pauses a process.

**Useful commands:**

- `kill -15 PID`, and only then `kill -9`. Always try TERM first.
- `nohup cmd &` or `disown` keeps a command running after you log out. A systemd service is the better way.
- `ps -ef --forest` shows the process tree.
- `lsof -p PID` lists a process's open files, and `lsof -i :8080` shows who is using a port.
- `strace -p PID` shows a process's system calls, which tells you what it is stuck on.

**A systemd unit** (write this if they ask you to "run a script as a service"):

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

To "run it every 5 minutes", use a **systemd timer** or cron. The cron line is `*/5 * * * * /usr/local/bin/check.sh >> /var/log/check.log 2>&1`. The five fields are minute, hour, day of month, month, and day of week.

---

## 5. Permissions and users

- Permissions are `rwx` (read, write, execute) for the user, the group and others. In numbers, `chmod 640 file` gives `rw-r-----`. Use `chmod 755` for directories and scripts. Private keys must be `600`, because ssh refuses keys that others can read.
- `chown app:app file` changes the owner. The default `umask` is `022`.
- There are also the special bits setuid, setgid and sticky. `/tmp` has the sticky bit, so users cannot delete each other's files there.
- `sudo -l` shows what you are allowed to run with sudo. Edit `/etc/sudoers` only with `visudo`.
- **SSH hardening** (your Ansible "hardening" work):
  - allow key authentication only (`PasswordAuthentication no`);
  - set `PermitRootLogin no`;
  - use non-default users;
  - run fail2ban;
  - use a firewall (ufw, iptables or security groups);
  - turn on automatic security updates.
  - On AWS, prefer **SSM Session Manager**, so port 22 does not need to be open at all.

---

## 6. Likely questions with model answers

**Q1. What happens when you type a URL?**
Walk through §1 in order, in about 60 seconds.

**Q2. What is the difference between "connection refused" and "connection timed out"?**
Refused means the host was reached, but nothing is listening on that port, so it sent back a reset (RST). Timed out means the packets were dropped, by a firewall, a security group or a NACL, or the route is wrong, or the host is down.

**Q3. A server is slow. What do you check?**
Follow §3 in order: load compared with the CPU count, the CPU breakdown, memory and swap, disk I/O, disk space and inodes, the network and sockets, the kernel log, and then the app logs. **What to say:** "I check resources first, then the app, then dependencies."

**Q4. What is the difference between SIGTERM and SIGKILL?**
A process can catch SIGTERM and shut down gracefully. It cannot catch SIGKILL. Kubernetes and Docker send SIGTERM, wait for the grace period, and then send SIGKILL.

**Q5. DNS works from my laptop but not from the pod. Why?**
The pod uses CoreDNS. Look at `/etc/resolv.conf` inside the pod: it shows `nameserver 10.100.0.10`, the search domains and `ndots:5`. Then check:

- the CoreDNS pods and their logs;
- whether a NetworkPolicy blocks UDP or TCP port 53 to kube-system;
- the limits of the VPC DNS resolver;
- whether the private hosted zone is associated with the VPC.

**Q6. How do you find which process is using port 8080?**
Run `ss -tlnp | grep :8080` or `lsof -i :8080`.

**Q7. The disk is full. You deleted the big log file, but the space did not come back. Why?**
A process still has the file open. `lsof +L1` shows files that are deleted but still open. Restart or reload that process. Next time, empty the file with `: > file` instead of deleting it.
