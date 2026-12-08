# VPC & Networking cheat sheet: CIDR, default VPC, subnets, internet gateway, route tables, bastion hosts, NAT instance, NAT gateway, Regional NAT gateway, NACLs and security groups, ephemeral ports, VPC peering, VPC endpoints, VPC Flow Logs, Site-to-Site VPN, VPN CloudHub, Direct Connect, Transit Gateway, Traffic Mirroring, IPv6, egress-only internet gateway, networking costs, AWS Network Firewall (course section "Networking - VPC")

![Amazon VPC: the whole section on one page, with a Region, a VPC, public and private subnets, internet gateway, NAT gateway, route tables, endpoints, VPN, Direct Connect, peering and Transit Gateway](diagrams/vpc-01-vpc-landscape.drawio.svg)

**What you learned (course section "Networking - VPC"):** CIDR and subnet masks, public vs private IPv4, the default VPC, VPC sizes and limits, subnets and the 5 reserved IPs, internet gateways and route tables, bastion hosts, NAT instances, NAT gateways (zonal and the new Regional NAT gateway), NACLs, ephemeral ports, security groups vs NACLs, VPC peering, VPC endpoints (gateway and interface), VPC Flow Logs, AWS Site-to-Site VPN, AWS VPN CloudHub, Direct Connect and Direct Connect gateway, Transit Gateway and ECMP, Traffic Mirroring, IPv6, egress-only internet gateway, networking costs, and AWS Network Firewall.

**Related sheets:** security groups and Elastic IPs in [sheet 03 EC2 Fundamentals](03-ec2-fundamentals.md) and [sheet 04 EC2 Associate](04-ec2-associate.md); Gateway Load Balancer in [sheet 06 ELB & ASG](06-elb-asg.md); S3 pricing and Transfer Acceleration in [sheet 09 S3](09-s3.md); CloudFront in [sheet 10](10-cloudfront-global-accelerator.md); Lambda in a VPC in [sheet 14 Serverless](14-serverless.md); CloudWatch Logs and Contributor Insights in [sheet 18 Monitoring](18-monitoring-audit.md); WAF, Shield and Firewall Manager in [sheet 20 Security & Encryption](20-security-encryption.md). This page builds on them and does not repeat them.

> **How to use this page.** This page is built from **your own notes**. Every fact you wrote is still here, with typos fixed. Each section was checked against the **AWS documentation** and the course slides (v49); the "Source" line under each heading links the AWS pages. Where your notes were wrong, out of date or incomplete, look for the **"Corrections to your notes"** box in that section, and the [full list](#corrections-to-your-notes-all-in-one-place) near the end. Your notes had **one empty heading** ("S3 Data Transfer Pricing – Analysis for mumbai"); it is filled from the slide, which is the **USA** analysis. Start with [which service when](#1-which-service-when-exam-keywords), then do the [drill](#from-memory-drill).

**Confidence tags.** `[Certain]` = confirmed on the AWS page linked in that section (checked 8 Dec 2026). `[Likely]` = in the course (slides v49), but the AWS pages I read do not state it. **Where the course and the AWS docs disagree, the AWS docs win, and the note says so.** For the exam, learn the course wording too: the question bank may still use it.

> **The uncomfortable part first.** Networking is the section the exam leans on hardest, and three lines of your **VPC Section Summary are wrong in a way that would cost you exam points**, because they swap one service for another. Ten things in your notes are wrong, stale or missing:
> 1. **"Bastion Host: gives Internet access to EC2 instances in private subnets … disable Source / Destination check"** is the **NAT instance** line copied. A bastion is only an **SSH jump box** in a public subnet. It gives no internet access and needs no source/destination-check change. `[Likely]` (course summary slide)
> 2. **"VPC Peering: provide private access to AWS Services (S3, DynamoDB, CloudFormation…)"** describes **VPC Endpoints**. Peering = connect **two VPCs** with non-overlapping CIDRs, non-transitive. `[Certain]`
> 3. **"Egress-only Internet Gateway: link a NAT Gateway"** → it is **like** a NAT gateway, but for IPv6. It is not linked to one. `[Likely]` (course)
> 4. **"0.0.0.0/32 => all IPs"** → **0.0.0.0/0** is all IPs; a /32 is exactly one IP. `[Likely]` (course slide)
> 5. **"/33 -> 2^3"** → there is no /33 in IPv4 (32 bits). The slide line is **/29 → 2^3 = 8 IPs**. `[Likely]` (course slide)
> 6. **"Max. size is 16"** → **/16** (65,536 IPs). And the CIDR count **"max 5"** is now **5 by default, adjustable up to 50**. `[Certain]`
> 7. **The "Interface Endpoint" heading was missing**: the bullets "Provisions an ENI … must attach a Security Group … $ per hour + $ per GB" are the **Interface Endpoints**. `[Certain]`
> 8. **Flow log field names**: `srcadder` / `dstadder` / `scrport` / `scraddr` → **`srcaddr`, `dstaddr`, `srcport`**. `[Certain]`
> 9. **IAM permission names for flow logs to CloudWatch Logs** were wrong: **`logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents`** (the docs policy also has `logs:DescribeLogGroups`, `logs:DescribeLogStreams`). `[Certain]`
> 10. **Newer than the course:** the **Regional NAT gateway** (19 Nov 2025, the course already has a slide), **5 Gbps VPN tunnels** (Transit Gateway / Cloud WAN only), **Traffic Mirroring to a Gateway Load Balancer endpoint**, **private IPv6 and IPv6-only subnets**, **DynamoDB interface endpoints**, **NAT AMI maintenance ended 31 Dec 2023**. `[Certain]`

## Contents

1. [Which service when (exam keywords)](#1-which-service-when-exam-keywords)
2. [Comparison tables](#2-comparison-tables)
3. [Understanding CIDR (IPv4)](#3-understanding-cidr-ipv4)
4. [Default VPC and VPC in AWS (IPv4)](#4-default-vpc-and-vpc-in-aws-ipv4)
5. [Subnets (IPv4) and the 5 reserved IPs](#5-subnets-ipv4-and-the-5-reserved-ips)
6. [Internet gateway (IGW) and route tables](#6-internet-gateway-igw-and-route-tables)
7. [Bastion hosts](#7-bastion-hosts)
8. [NAT instance](#8-nat-instance)
9. [NAT gateway and Regional NAT gateway](#9-nat-gateway-and-regional-nat-gateway)
10. [Security groups, NACLs and ephemeral ports](#10-security-groups-nacls-and-ephemeral-ports)
11. [VPC peering](#11-vpc-peering)
12. [VPC endpoints (AWS PrivateLink)](#12-vpc-endpoints-aws-privatelink)
13. [VPC Flow Logs](#13-vpc-flow-logs)
14. [AWS Site-to-Site VPN and VPN CloudHub](#14-aws-site-to-site-vpn-and-vpn-cloudhub)
15. [AWS Direct Connect (DX)](#15-aws-direct-connect-dx)
16. [AWS Transit Gateway](#16-aws-transit-gateway)
17. [VPC Traffic Mirroring](#17-vpc-traffic-mirroring)
18. [IPv6 in a VPC and the egress-only internet gateway](#18-ipv6-in-a-vpc-and-the-egress-only-internet-gateway)
19. [VPC section summary (your list, corrected)](#19-vpc-section-summary-your-list-corrected)
20. [Networking costs in AWS](#20-networking-costs-in-aws)
21. [Network protection on AWS and AWS Network Firewall](#21-network-protection-on-aws-and-aws-network-firewall)
22. [SAA exam traps](#22-saa-exam-traps)
23. [Corrections to your notes (all in one place)](#corrections-to-your-notes-all-in-one-place)
24. [Interview questions](#interview-questions)
25. [From-memory drill](#from-memory-drill)
26. [30-second spoken answer](#30-second-spoken-answer)

---

## 1. Which service when (exam keywords)

Source: the sections below · [SAA-C03 in-scope services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-in-scope-services.html)

| The question says… | Answer |
|---|---|
| "Need 29 IPs for EC2 in one subnet, smallest size" | [/26](#5-subnets-ipv4-and-the-5-reserved-ips) (/27 = 32 − 5 = 27 < 29) |
| "Instances in a new VPC can't reach the internet" | [IGW attached **and** route 0.0.0.0/0 → IGW **and** public IP](#6-internet-gateway-igw-and-route-tables) |
| "SSH to private instances from the corporate network" | [Bastion host in a public subnet](#7-bastion-hosts) (SG: port 22 from corporate CIDR) |
| "Private instances must download patches, not be reachable from the internet (IPv4)" | [NAT gateway in a public subnet](#9-nat-gateway-and-regional-nat-gateway) |
| "NAT must survive an AZ failure" | [One NAT gateway per AZ](#9-nat-gateway-and-regional-nat-gateway) (or a Regional NAT gateway) |
| "Cheapest NAT, we manage it, also used as bastion / port forwarding" | [NAT instance](#8-nat-instance) (disable source/destination check) |
| "Block one malicious IP for a whole subnet" | [NACL deny rule](#10-security-groups-nacls-and-ephemeral-ports) (SGs can't deny) |
| "Inbound allowed but replies are dropped" | [NACL outbound rule for ephemeral ports 1024-65535](#10-security-groups-nacls-and-ephemeral-ports) |
| "Connect two VPCs privately, no overlap, cheapest" | [VPC peering](#11-vpc-peering) + routes in both VPCs |
| "Connect A–B, A–C; why can't B talk to C?" | [Peering is not transitive](#11-vpc-peering): add B–C (or use Transit Gateway) |
| "Private access to S3 / DynamoDB from the VPC, free" | [Gateway endpoint](#12-vpc-endpoints-aws-privatelink) |
| "Private access to S3 from on-premises / another Region" | [Interface endpoint](#12-vpc-endpoints-aws-privatelink) |
| "Expose our service privately to 1,000 customer VPCs" | [AWS PrivateLink endpoint service](#12-vpc-endpoints-aws-privatelink) (NLB + interface endpoints) |
| "Which IP is hitting port 22? Was it the SG or NACL?" | [VPC Flow Logs](#13-vpc-flow-logs) (srcaddr, dstport, action) |
| "Encrypted link to on-prem in hours, over the internet" | [Site-to-Site VPN](#14-aws-site-to-site-vpn-and-vpn-cloudhub) (VGW + customer gateway) |
| "Several branch offices talk to each other over VPN, cheaply" | [VPN CloudHub](#14-aws-site-to-site-vpn-and-vpn-cloudhub) |
| "Dedicated, private, consistent, high-bandwidth link" | [Direct Connect](#15-aws-direct-connect-dx) (lead time > 1 month) |
| "Direct Connect, but encrypted" | [DX + Site-to-Site VPN (IPsec)](#15-aws-direct-connect-dx) |
| "One DX to VPCs in several Regions" | [Direct Connect gateway](#15-aws-direct-connect-dx) |
| "Backup for Direct Connect, cheap" | [Site-to-Site VPN](#15-aws-direct-connect-dx) |
| "Hundreds of VPCs + on-prem, transitive, hub-and-spoke, multicast" | [Transit Gateway](#16-aws-transit-gateway) |
| "Increase VPN bandwidth beyond one tunnel" | [Transit Gateway + several VPN connections with ECMP](#16-aws-transit-gateway) |
| "Inspect copies of real packets with our IDS appliances" | [Traffic Mirroring](#17-vpc-traffic-mirroring) |
| "IPv6 instances: outbound only, no inbound from the internet" | [Egress-only internet gateway](#18-ipv6-in-a-vpc-and-the-egress-only-internet-gateway) |
| "Can't launch an instance in a dual-stack subnet" | [Out of IPv4 addresses](#18-ipv6-in-a-vpc-and-the-egress-only-internet-gateway) (not IPv6) |
| "Reduce NAT gateway cost for S3 traffic" | [Gateway endpoint](#20-networking-costs-in-aws) |
| "Filter all VPC traffic by domain / protocol, IPS" | [AWS Network Firewall](#21-network-protection-on-aws-and-aws-network-firewall) |

## 2. Comparison tables

Source: the sections below. Facts are `[Certain]` from the AWS pages in those sections unless the cell says "course".

### 2a. Security group vs NACL

| | Security group | NACL |
|---|---|---|
| Level | instance (network interface) | subnet |
| Rules | allow only | allow **and** deny |
| State | **stateful**: return traffic allowed automatically | **stateless**: return traffic must be allowed (ephemeral ports) |
| Evaluation | all rules evaluated | in order, lowest number first, **first match wins** |
| Applies to | instances you attach it to | every instance in the associated subnets |
| How many | up to 5 per network interface (adjustable to 16) | **one NACL per subnet**; one NACL can serve many subnets |
| Default | new SG: no inbound, all outbound (EC2 sheet; not on the pages checked here) | default NACL: allow all · new custom NACL: deny all `[Certain]` |

### 2b. NAT instance vs NAT gateway vs Regional NAT gateway

| | NAT instance | NAT gateway (zonal) | Regional NAT gateway (newer) |
|---|---|---|---|
| Managed by | you | AWS | AWS |
| Where | public subnet, Elastic IP | public subnet, one AZ, Elastic IP | the VPC, no public subnet |
| HA | script / ASG | inside its AZ → one per AZ | expands to every AZ with workloads |
| Bandwidth | instance type | 5 Gbps → 100 Gbps | 5 Gbps per AZ → 100 Gbps |
| Security group | yes | no | no |
| Source/dest check | **must disable** | n/a | n/a |
| Bastion / port forwarding | yes / yes (manual) | no / no | no / no |
| Private NAT | n/a | yes | **no** |
| Cost | instance hours + network | per hour + per GB processed | see VPC pricing |

### 2c. Gateway endpoint vs interface endpoint

| | Gateway endpoint | Interface endpoint (PrivateLink) |
|---|---|---|
| What it is | a **route table target** (prefix list) | an **ENI** with a private IP in your subnet |
| Security group | no | **yes** |
| Services | **S3 and DynamoDB only** | most AWS services (S3 and DynamoDB too) |
| Cost | **free** | $ per hour + $ per GB |
| From on-prem / other Region | no | **yes** (VPN, DX, peering, TGW) |
| Exam default | preferred for S3 / DynamoDB inside the VPC | on-prem, another VPC, another Region |

### 2d. Ways to connect networks

| | VPC peering | Transit Gateway | Site-to-Site VPN | Direct Connect | PrivateLink |
|---|---|---|---|---|---|
| Connects | 2 VPCs | thousands of VPCs + VPN + DX | on-prem ↔ VPC | on-prem ↔ AWS | one service → many consumer VPCs |
| Transitive | **no** | **yes** | via TGW | via DX gateway / TGW | n/a (one service) |
| Path | AWS network | AWS network | public internet, IPsec | private line | AWS network |
| Bandwidth | no limit stated | up to 100 Gbps per VPC attachment per AZ | 1.25 Gbps per tunnel (5 Gbps LBT on TGW) | 50 Mbps – 400 Gbps | — |
| Setup time | minutes | minutes | minutes | **> 1 month** often | minutes |
| CIDR overlap | not allowed | not allowed between routed VPCs | — | — | **allowed** |

### 2e. Limits (Amazon VPC quotas page, 8 Dec 2026)

| Quota | Default | Max / note |
|---|---|---|
| VPCs per Region | 5 | adjustable (course: "soft limit") |
| IPv4 CIDR blocks per VPC | 5 | adjustable up to **50** |
| IPv6 CIDR blocks per VPC | 5 | adjustable up to 50 |
| VPC / subnet IPv4 size | /16 to /28 | IPv6: VPC /56 (Amazon), subnets /44 to /64 |
| Subnets per VPC | 200 | adjustable |
| Internet gateways | 1 per VPC; 5 per Region | follows VPCs per Region |
| Egress-only IGWs | 1 per VPC; 5 per Region | adjustable |
| NAT gateways per AZ | 5 | adjustable |
| Elastic IPs per Region | 5 | adjustable |
| NACLs per VPC · rules per NACL | 200 · 20 | rules up to 40 in + 40 out |
| SGs per ENI · rules per SG | 5 · 60 in + 60 out | product ≤ 1,000 |
| Route tables per VPC · routes per table | 200 · 500 | 1,000 routes; 100 propagated (fixed) |
| Active peering connections per VPC | 50 | up to 125 |
| Gateway endpoints per Region | 20 | up to 255 per VPC |
| Interface + GWLB endpoints per VPC | 50 | adjustable |

### 2f. Status changes newer than the course

| Item | Change | Source |
|---|---|---|
| Regional NAT gateway | posted **19 Nov 2025**: one NAT gateway for all AZs, no public subnet, own route table, public only | [Regional NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [What's new](https://aws.amazon.com/about-aws/whats-new/2025/11/aws-nat-gateway-regional-availability/) |
| NAT AMI | standard support ended 31 Dec 2020, **maintenance ended 31 Dec 2023** | [NAT instances](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_NAT_Instance.html) |
| VPC CIDRs | 5 per VPC by default, **adjustable to 50** | [VPC quotas](https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html) |
| Site-to-Site VPN | **5 Gbps Large Bandwidth Tunnels** (posted 12 Nov 2025), Transit Gateway / Cloud WAN only, not VGW; **VPN Concentrator** (Nov 2025) | [Tunnel options](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNTunnels.html) |
| Traffic Mirroring | targets now include **Gateway Load Balancer endpoints** | [Mirror targets](https://docs.aws.amazon.com/vpc/latest/mirroring/traffic-mirroring-targets.html) |
| IPv6 | **private IPv6** (ULA / private GUA via IPAM); **IPv6-only subnets** | [IP addressing](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-ip-addressing.html) |
| DynamoDB | **interface endpoints** besides the gateway endpoint | [PrivateLink for DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/privatelink-interface-endpoints.html) |
| Flow logs | Kinesis Data Firehose renamed **Amazon Data Firehose**; Cloud WAN interfaces too | [Flow logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) |
| Direct Connect | **MACsec** on dedicated 10 / 100 / 400 Gbps at selected locations | [Hybrid Networking Lens: DX](https://docs.aws.amazon.com/wellarchitected/latest/hybrid-networking-lens/aws-direct-connect.html) |
| EC2-Classic / ClassicLink | EC2-Classic retirement **complete** (blog update 2023); ClassicLink line on the slide is history | [EC2-Classic is retiring](https://aws.amazon.com/blogs/aws/ec2-classic-is-retiring-heres-how-to-prepare/) |

---

## 3. Understanding CIDR (IPv4)

Source: course slides (v49) · [VPC CIDR blocks](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html)

![CIDR: subnet mask to number of IPs table, private IPv4 ranges, VPC limits, the 5 reserved IPs and the 29-IP exam tip](diagrams/vpc-02-cidr-subnets.drawio.svg)

- **Classless Inter-Domain Routing**: a method for allocating IP addresses.
- Used in **security group rules** and AWS networking in general.
- They help to define an IP address range:
  - We've seen **WW.XX.YY.ZZ/32 => one IP**.
  - We've seen **0.0.0.0/0 => all IPs**.
  - But we can define: **192.168.0.0/26 => 192.168.0.0 – 192.168.0.63 (64 IP addresses)**.

### A CIDR consists of two components

- **Base IP**
  - Represents an IP contained in the range (XX.XX.XX.XX).
  - Example: 10.0.0.0, 192.168.0.0, …
- **Subnet mask**
  - Defines **how many bits can change** in the IP.
  - Example: /0, /24, /32.
  - Can take two forms:
    - /8 ⇔ 255.0.0.0
    - /16 ⇔ 255.255.0.0
    - /24 ⇔ 255.255.255.0
    - /32 ⇔ 255.255.255.255

### Understanding CIDR: subnet mask

- The subnet mask basically allows part of the underlying IP to get **additional next values** from the base IP. **Number of IPs = 2^(32 − mask).**

| Mask | IPs | Range from 192.168.0.0 |
|---|---|---|
| /32 | 2^0 = 1 | 192.168.0.0 |
| /31 | 2^1 = 2 | 192.168.0.0 → 192.168.0.1 |
| /30 | 2^2 = 4 | → 192.168.0.3 |
| **/29** | **2^3 = 8** | → 192.168.0.7 |
| /28 | 2^4 = 16 | → 192.168.0.15 |
| /27 | 2^5 = 32 | → 192.168.0.31 |
| /26 | 2^6 = 64 | → 192.168.0.63 |
| /25 | 2^7 = 128 | → 192.168.0.127 |
| /24 | 2^8 = 256 | → 192.168.0.255 |
| /16 | 2^16 = 65,536 | → 192.168.255.255 |
| /0 | all | 0.0.0.0 → 255.255.255.255 |

- **Quick memo (octets):** /32 no octet can change · /24 last octet can change · /16 last 2 octets · /8 last 3 octets · /0 all octets.
- **Little exercise (course):** 192.168.0.0/24 = 192.168.0.0 – 192.168.0.255 (256 IPs) · 192.168.0.0/16 = 192.168.0.0 – 192.168.255.255 (65,536 IPs) · 134.56.78.123/32 = just 134.56.78.123 · 0.0.0.0/0 = all IPs. When in doubt: [ipaddressguide.com/cidr](https://www.ipaddressguide.com/cidr).

### Public vs private IP (IPv4)

- The **Internet Assigned Numbers Authority (IANA)** established certain blocks of IPv4 addresses for **private (LAN)** and **public (internet)** use.
- **Private IP** can only allow certain values:
  - **10.0.0.0 – 10.255.255.255 (10.0.0.0/8)** ← in big networks
  - **172.16.0.0 – 172.31.255.255 (172.16.0.0/12)** ← AWS default VPC is in that range (172.31.0.0/16) `[Certain]`
  - **192.168.0.0 – 192.168.255.255 (192.168.0.0/16)** ← e.g. home networks
- All the rest of the IP addresses on the internet are **public**.

> **Corrections to your notes (section 3)**
> - **"0.0.0.0/32 => all IPs" → 0.0.0.0/0.** A /32 is one single IP (no bit can change); /0 means all 32 bits can change.
> - **"/33 -> 2^3" → /29 → 2^3 = 8 IPs.** IPv4 has 32 bits, so masks go /0 to /32. Your list also skipped /30 to /16; the full table is above.
> - Typos: "Example\"" → Example:; "Define" → Defines; "Classless … allocating IP address" → addresses; "Internet Assigned Number Authority" → Numbers.

## 4. Default VPC and VPC in AWS (IPv4)

Source: [Default VPCs](https://docs.aws.amazon.com/vpc/latest/userguide/default-vpc.html) · [VPC CIDR blocks](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html) · [VPC quotas](https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html) · course slides (v49)

### Default VPC walkthrough

- All new AWS accounts have a **default VPC**.
- New EC2 instances are launched into the default VPC **if no subnet is specified**.
- Default VPC has **internet connectivity** and all EC2 instances inside it have **public IPv4 addresses**. `[Certain]` (docs: instances in a **default subnet** get a public and a private IPv4; nondefault subnets you add to it don't)
- We also get a **public and a private IPv4 DNS name**.
- What AWS creates `[Certain]`: a **/16 IPv4 CIDR 172.31.0.0/16**, a **/20 default subnet in each AZ**, an **internet gateway**, a main route table with **0.0.0.0/0 → IGW**, a default security group, a default NACL and the default DHCP options set. IPv6 is optional.

### VPC in AWS (IPv4)

- **VPC = Virtual Private Cloud.**
- You can have **multiple VPCs in an AWS Region** (**max 5 per Region**, soft limit). `[Certain]` docs: default 5, adjustable.
- **Max CIDRs per VPC is 5**; for each CIDR: `[Certain]` docs: 5 by default, **adjustable up to 50**.
  - **Min size is /28** (16 IP addresses).
  - **Max size is /16** (65,536 IP addresses).
- Because a VPC is private, only the **private IPv4 ranges** are allowed (course):
  - 10.0.0.0 – 10.255.255.255 (10.0.0.0/8)
  - 172.16.0.0 – 172.31.255.255 (172.16.0.0/12)
  - 192.168.0.0 – 192.168.255.255 (192.168.0.0/16)
- Your VPC CIDR should **NOT overlap** with your other networks (e.g. corporate).
- Docs details `[Certain]`:
  - "A VPC must have an associated IPv4 CIDR block."
  - You **can** use a publicly routable CIDR (not RFC 1918), but it is not reachable directly from the internet. Never allowed: 0.0.0.0/8, 127.0.0.0/8, 169.254.0.0/16, 224.0.0.0/4; avoid 172.17.0.0/16 (some AWS services use it).
  - Secondary CIDRs: can't overlap, can't resize an existing block, can't remove the primary CIDR, and can't mix RFC 1918 ranges (a 10.x VPC can't add 172.16.x or 192.168.x).

> **Corrections to your notes (section 4)**
> - **"Max. size is 16" → /16** (65,536 IPs).
> - **"max 5 CIDRs per VPC"** → still 5 by default, but **adjustable up to 50** today.
> - **"Only the private IPv4 ranges are allowed"** is the course simplification; the docs allow public (non-RFC 1918) ranges too. For the exam, pick RFC 1918 ranges.
> - Typos: "All new AWS account" → accounts; "if no subnets is specified" → if no subnet is specified; "a public and private IPv4 DNS names" → a public and a private IPv4 DNS name; "65536 IP address" → addresses.

## 5. Subnets (IPv4) and the 5 reserved IPs

Source: [Subnet CIDR blocks](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) · course slides (v49)

- **AWS reserves 5 IP addresses (first 4 and last 1) in each subnet.** `[Certain]`
- These 5 IP addresses are **not available for use** and can't be assigned to an EC2 instance.
- Example: if the CIDR block is **10.0.0.0/24**, the reserved IP addresses are:
  - **10.0.0.0**: network address
  - **10.0.0.1**: reserved by AWS for the **VPC router**
  - **10.0.0.2**: reserved by AWS for mapping to **Amazon-provided DNS** (docs: base of the VPC range plus two)
  - **10.0.0.3**: reserved by AWS for **future use**
  - **10.0.0.255**: network **broadcast** address. AWS does not support broadcast in a VPC, therefore the address is reserved.
- A subnet is tied to **one AZ**. Subnet IPv4 size: **/28 to /16**; IPv6 subnets **/44 to /64** in steps of /4 (also first 4 + last 1 reserved). `[Certain]`
- **Exam tip (course):** you need **29 IP addresses** for EC2 instances:
  - You **can't** choose /27 (32 IPs, 32 − 5 = **27 < 29**).
  - You need **/26** (64 IPs, 64 − 5 = **59 > 29**).

> **Corrections to your notes (section 5)**
> - Added: the course's 29-IP exam tip (it was on the slide, not in your notes), subnet sizes, one AZ per subnet.
> - Typos: "doest not" → does not; "5 IP address" → addresses.

## 6. Internet gateway (IGW) and route tables

Source: [VPC quotas](https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html) · [Default VPCs](https://docs.aws.amazon.com/vpc/latest/userguide/default-vpc.html) · course slides (v49)

![Internet gateway + route table make a subnet public; a bastion host in the public subnet reaches the private EC2 over SSH](diagrams/vpc-03-igw-route-tables-bastion.drawio.svg)

- Allows resources (e.g. EC2 instances) in a VPC to **connect to the internet**.
- It **scales horizontally** and is **highly available and redundant**.
- Must be **created separately** from a VPC.
- **One VPC can only be attached to one IGW and vice versa.** `[Certain]` ("You can attach only one internet gateway to a VPC at a time.")
- Internet gateways **on their own do not allow internet access**.
- **Route tables must also be edited!** Public subnet route table: `10.0.0.0/16 → local`, `0.0.0.0/0 → igw-id` (and `::/0 → igw-id` for IPv6). The instance also needs a public IPv4 or Elastic IP.
- The IGW gives **both IPv4 and IPv6** internet access (summary slide).

> **Corrections to your notes (section 6)**
> - Added: what a public route table looks like, and that the instance also needs a public IP.

## 7. Bastion hosts

Source: course slides (v49)

`[Likely]` (course)

- We can use a **bastion host to SSH into our private EC2 instances**.
- The bastion is in the **public subnet**, which is then connected to all other private subnets.
- **Bastion host security group** must allow **inbound from the internet on port 22 from a restricted CIDR**, for example the **public CIDR of your corporation**.
- **Security group of the EC2 instances** must allow the **security group of the bastion host**, or the **private IP of the bastion host**.
- A bastion does **not** give private instances internet access and does **not** need the source/destination check disabled (those are NAT instance facts).
- Newer ways without an open port 22 (not in this course section): **SSM Session Manager**, **EC2 Instance Connect Endpoint**.

> **Corrections to your notes (section 7)**
> - Your section here is right. The **summary line** later ("Bastion Host – gives Internet access to EC2 instances in private subnets. Old, must be setup in a public subnet, disable Source / Destination check flag") is the **NAT instance** line. The slide says: "Bastion Host – public EC2 instance to SSH into, that has SSH connectivity to EC2 instances in private subnets".

## 8. NAT instance

Source: [NAT instances](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_NAT_Instance.html) · [Compare NAT gateways and NAT instances](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-comparison.html) · course slides (v49)

![NAT instance vs NAT gateway: facts, one NAT gateway per AZ for high availability, and the comparison table](diagrams/vpc-04-nat-instance-vs-gateway.drawio.svg)

**NAT instance (outdated, but still on the exam)**

- **NAT = Network Address Translation.**
- Allows EC2 instances in **private subnets** to connect to the internet. (The slide example: private instance 10.0.0.20 → NAT instance with EIP 12.34.56.78 rewrites the source → server 50.60.4.10 replies to the EIP → NAT translates back to 10.0.0.20.)
- Must be launched in a **public subnet**. `[Certain]`
- Must **disable the EC2 setting: Source / destination check**. `[Likely]` (course; the docs NAT instance page I read does not restate it)
- Must have an **Elastic IP** attached to it. `[Certain]` (public or Elastic IP)
- **Route tables** must be configured to route traffic from private subnets to the NAT instance.

**NAT instance: comments**

- A **pre-configured Amazon Linux AMI** is available.
  - Reached the **end of standard support on December 31, 2020**. `[Certain]` Docs add: **end of maintenance support December 31, 2023**; build your own NAT AMI from a current Amazon Linux, and AWS recommends migrating to a NAT gateway.
- **Not highly available / resilient** out of the box.
  - You need to create an **ASG in multi-AZ + a resilient user-data script**.
- Internet traffic **bandwidth depends on the EC2 instance type**.
- You must manage **security groups & rules**:
  - Inbound:
    - Allow **HTTP / HTTPS** traffic coming from **private subnets**.
    - Allow **SSH from your home network** (access is provided through the internet gateway).
  - Outbound:
    - Allow **HTTP / HTTPS** traffic to the internet.

> **Corrections to your notes (section 8)**
> - Added: the NAT AMI's **maintenance support ended 31 Dec 2023**, and the docs advice to build your own AMI or move to a NAT gateway.
> - Typos: "te NAT Instance" → the NAT instance.

## 9. NAT gateway and Regional NAT gateway

Source: [NAT gateway basics](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html) · [Compare NAT gateways and NAT instances](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-comparison.html) · [Regional NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html) · [Introducing Regional NAT Gateway (blog)](https://aws.amazon.com/blogs/networking-and-content-delivery/introducing-amazon-vpc-regional-nat-gateway/) · course slides (v49)

### NAT gateway

- **AWS-managed NAT**, higher bandwidth, high availability, no administration.
- **Pay per hour** for usage and bandwidth.
- NATGW is created in a **specific Availability Zone**, uses an **Elastic IP**.
- **Can't be used by an EC2 instance in the same subnet** (only from other subnets). `[Likely]` (course)
- **Requires an IGW** (private subnet ⇒ NATGW ⇒ IGW). `[Likely]` (course; true for a public NAT gateway)
- **5 Gbps of bandwidth with automatic scaling up to 100 Gbps.** `[Certain]` Docs add: 1 million packets/s scaling to 10 million; up to 55,000 simultaneous connections per IP to each unique destination; up to 8 IPv4 addresses per NAT gateway (2 Elastic IPs by default); NAT64 with DNS64 for IPv6-only clients.
- **No security groups** to manage / required. `[Certain]` ("You can't associate a security group with a NAT gateway"; the subnet's NACL still applies.)

### NAT gateway with high availability

- **NAT gateway is resilient within a single Availability Zone.**
- Must create **multiple NAT gateways in multiple AZs** for fault-tolerance.
- There is **no cross-AZ failover needed**, because if an AZ goes down it doesn't need NAT.

### NAT gateway vs NAT instance

| | NAT gateway | NAT instance |
|---|---|---|
| Availability | highly available within AZ (create in another AZ) | use a script to manage failover between instances |
| Bandwidth | **up to 100 Gbps** | depends on EC2 instance type |
| Maintenance | managed by AWS | managed by you (software, OS patches…) |
| Cost | per hour & amount of data transferred | per hour, EC2 instance type and size, + network $ |
| Public IPv4 | yes | yes |
| Private IPv4 | yes | yes |
| Security groups | **no** | **yes** |
| Used as bastion host | **no** | **yes** |
| Port forwarding (docs) | not supported | manual configuration |
| Timeout (docs) | sends RST | sends FIN |

### Regional NAT gateway (RNAT)

![Regional NAT gateway: one NAT gateway with its own route table to the IGW, used by private subnets in every AZ, no public subnet](diagrams/vpc-05-regional-nat-gateway.drawio.svg)

- **Highly available NAT gateway associated with the VPC.** `[Certain]` Launched **19 Nov 2025** (What's New).
- **RNAT has its own route tables.** `[Certain]` AWS creates it automatically with a route to the internet gateway.
- **Eliminates the need for per-AZ deployments** (shared across AZs).
- **You don't need to create public subnets** in your VPC to host RNAT. `[Certain]`
- **Automatically detects resources in a new AZ and expands to this AZ.** `[Certain]` Docs: "up to 60 minutes" (blog: 15–20 minutes on average); meanwhile traffic from that AZ uses an existing AZ. It also contracts when an AZ has no workloads.
- Docs / blog extras `[Certain]`: automatic mode (AWS manages EIPs, up to 32 IPs per AZ) or manual mode (your EIPs); 5 Gbps per AZ scaling to 100 Gbps; up to 5 per VPC; **does not support private NAT** (use a zonal NAT gateway for that); not in GovCloud or China at launch.

> **Corrections to your notes (section 9)**
> - **"Up to 100GBps" → 100 Gbps** (gigabits, not gigabytes).
> - Added: packets per second, connection limits, NAT64, and the docs rows (port forwarding, timeout behaviour).
> - Regional NAT gateway: confirmed and dated; added the 60-minute expansion, public-only, automatic vs manual mode. **Exam:** older questions assume zonal NAT gateways, so "HA NAT" = one NAT gateway per AZ.
> - Typos: "Reginal NAT Gateway" → Regional; "rote tables" → route tables; "expands ro this AZ" → expands to this AZ; "Nat Gateway" → NAT gateway; "mange failover" → manage failover; "Eliminating the need for per-AZ deployment" → deployments.

## 10. Security groups, NACLs and ephemeral ports

Source: [Network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html) · [Default network ACL](https://docs.aws.amazon.com/vpc/latest/userguide/default-network-acl.html) · [Custom network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html) · course slides (v49)

![Security groups vs NACLs: request and reply flow, comparison table, and the web-tier / DB-tier NACL rules with ephemeral ports](diagrams/vpc-06-sg-nacl-ephemeral.drawio.svg)

### Network Access Control List (NACL)

- NACLs are like a **firewall which controls traffic from and to subnets**.
- **One NACL per subnet**; new subnets are assigned the **default NACL**. `[Certain]` ("a subnet can be associated with only one network ACL at a time"; one NACL can serve many subnets)
- You define **NACL rules**:
  - Rules have a number **(1-32766)**, **higher precedence with a lower number**. `[Certain]`
  - **First rule match will drive the decision.**
  - Example: if you define **#100 ALLOW 10.0.0.10/32** and **#200 DENY 10.0.0.10/32**, the IP address will be **allowed**, because 100 has a higher precedence than 200.
  - The **last rule is an asterisk (\*)** and **denies** a request in case of no rule match. `[Certain]` (you can't delete it)
  - AWS recommends adding rules by **increments of 100** (docs: 10 or 100).
- **Newly created NACLs will deny everything.** `[Certain]` (only the `*` deny rules until you add rules)
- NACLs are a great way of **blocking a specific IP address at the subnet level**.
- Docs `[Certain]`: NACLs don't filter traffic to the Amazon DNS server, DHCP, instance metadata (169.254.169.254), Time Sync, Windows license activation or the VPC router's reserved IPs.

### Default NACL

- **Accepts everything inbound/outbound** with the subnets it's associated with. `[Certain]` Rules: `100 ALLOW all IPv4 0.0.0.0/0`, `101 ALLOW all IPv6 ::/0` (when the VPC has IPv6), then `* DENY` (both directions).
- **Do NOT modify the default NACL**; instead create **custom NACLs**.

### Ephemeral ports

- For any two endpoints to establish a connection, they must use **ports**.
- Clients connect to a **defined port**, and expect a response on an **ephemeral port**. (Slide example: client 11.22.33.44 port 50105 → web server 55.66.77.88 port 443; the response goes back to port 50105.)
- Different operating systems use different port ranges, examples:
  - **IANA & MS Windows 10 → 49152 – 65535**
  - **Many Linux kernels → 32768 – 60999** (docs list **32768-61000**)
  - Docs also `[Certain]`: Windows Server 2008 and later 49152-65535 (Windows Server 2003 and older 1025-5000); **NAT gateway, Elastic Load Balancing, Lambda: 1024-65535**. AWS's practical advice: "you can open ephemeral ports **1024-65535**."

### NACL with ephemeral ports (course example)

| NACL | Direction | Rule |
|---|---|---|
| Web-NACL (public web subnet) | outbound | allow TCP **3306** to the **DB subnet CIDR** |
| Web-NACL | inbound | allow TCP **1024-65535** from the DB subnet CIDR (the reply) |
| DB-NACL (private DB subnet) | inbound | allow TCP **3306** from the **web subnet CIDR** |
| DB-NACL | outbound | allow TCP **1024-65535** to the web subnet CIDR |

- **Create NACL rules for each target subnet's CIDR** (web subnet A and B → DB subnet A and B).
- Docs caveat: a NACL deny on 0.0.0.0/0 or the subnet CIDR can **stop load balancer health checks**.

### Security group vs NACL

- **Security group**
  - Operates at the **instance level**.
  - Supports **allow rules only**.
  - **Stateful**: return traffic is automatically allowed, regardless of any rules.
  - **All rules are evaluated** before deciding whether to allow traffic.
  - Applies to an EC2 instance **when specified by someone**.
- **NACL**
  - Operates at the **subnet level**.
  - Supports **allow rules and deny rules**.
  - **Stateless**: return traffic must be explicitly allowed by rules (think of **ephemeral ports**).
  - Rules are evaluated **in order (lowest to highest)** when deciding whether to allow traffic; **first match wins**.
  - **Automatically applies to all EC2 instances in the subnet** that it's associated with.

> **Corrections to your notes (section 10)**
> - Added: the course NACL + ephemeral ports example (web tier ↔ DB tier, 1024-65535), the default NACL rule table, the docs ephemeral list, and what NACLs don't filter.
> - Linux ephemeral range: course **32768-60999**, docs **32768-61000**. Both appear in the wild; for rules, open **1024-65535**.
> - Your example "#100 ALLOW ip: and #200 DENY ip" lost the IP: the slide uses **10.0.0.10/32**.
> - Typos: "NACL are like a firewall which control" → NACLs are like a firewall which controls; "NACL are great way" → NACLs are a great way; "widows" → Windows; "si automatically" → is automatically; "Support allow rules" → Supports.

## 11. VPC peering

Source: [How VPC peering connections work](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-basics.html) · [Reference peer security groups](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-security-groups.html) · [Peering quotas](https://docs.aws.amazon.com/vpc/latest/peering/vpc-peering-connection-quotas.html) · course slides (v49)

![VPC peering (not transitive), gateway endpoint vs interface endpoint, and why endpoints beat a NAT gateway for AWS services](diagrams/vpc-07-peering-endpoints.drawio.svg)

- **Privately connect two VPCs** using AWS' network.
- Make them behave **as if they were in the same network**.
- **Must not have overlapping CIDRs.** `[Certain]` (IPv4 or IPv6)
- VPC peering connection is **NOT transitive** (must be established for each VPC that needs to communicate with one another). `[Certain]` Example: A–B and A–C don't let B talk to C; add B–C.
- You must **update route tables in each VPC's subnets** to ensure EC2 instances can communicate with each other.

### VPC peering: good to know

- You can create VPC peering connections between VPCs in **different AWS accounts / Regions**. `[Certain]`
- You can **reference a security group in a peered VPC** (works **cross-account, same Region**). `[Certain]` Inter-Region: "You can't reference the security group of a peer VPC that's in a different Region. Instead, use the CIDR block."
- Docs extras `[Certain]`: no **edge-to-edge routing** (you can't use the peer's IGW, NAT device, VPN, Direct Connect or S3 gateway endpoint); one peering connection per VPC pair; 50 active peerings per VPC by default (up to 125); unaccepted requests expire after 1 week.

> **Corrections to your notes (section 11)**
> - "between VPCs in different AWS accounts" → **accounts and Regions** (the slide has both).
> - "reference a security group in a peered VPC" → only **in the same Region** (cross-account OK).
> - **Your summary line "VPC Peering – provide private access to AWS Services (S3, DynamoDB, CloudFormation…)" is the VPC Endpoints line.** Slide: "VPC Peering – connect two VPCs with non overlapping CIDR, non-transitive".
> - Typos: "must be establish" → established; "need to communicate" → needs to communicate.

## 12. VPC endpoints (AWS PrivateLink)

Source: [Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html) · [AWS PrivateLink concepts](https://docs.aws.amazon.com/vpc/latest/privatelink/concepts.html) · [PrivateLink for DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/privatelink-interface-endpoints.html) · course slides (v49)

- **Every AWS service is publicly exposed** (public URL).
- **VPC endpoints (powered by AWS PrivateLink)** allow you to connect to AWS services using a **private network** instead of the public internet.
- They're **redundant and scale horizontally**.
- They **remove the need for an IGW, NATGW, …** to access AWS services.
- In case of issues:
  - Check the **DNS setting resolution** in your VPC.
  - Check **route tables**.

### Types of endpoints

- **Interface endpoints (powered by PrivateLink)** `[Certain]`
  - Provisions an **ENI (private IP address)** as an entry point (**must attach a security group**).
  - Supports **most AWS services**.
  - **$ per hour + $ per GB** of data processed.
- **Gateway endpoints** `[Certain]`
  - Provisions a **gateway** and must be used as a **target in a route table** (does **not** use security groups). The route's destination is the service's **prefix list** (`pl-id → vpce-id`).
  - Supports **both S3 and DynamoDB** (only these two).
  - **Free.** ("There is no additional charge for using gateway endpoints.")
- Docs also list newer types you won't need for SAA: Gateway Load Balancer, Resource, Service network endpoints.

### Gateway or interface endpoint for S3?

- **Gateway is most likely going to be preferred all the time at the exam.**
- Cost: **free for gateway**, **$ for interface endpoint**.
- **Interface endpoint is preferred when access is required from on-premises** (Site-to-Site VPN or Direct Connect), **a different VPC or a different Region**. `[Certain]` (DynamoDB docs table: gateway endpoints "do not allow access from on premises" or "from another AWS Region"; interface endpoints do.)
- **DynamoDB now has interface endpoints too** `[Certain]`; you can use both: gateway for in-VPC traffic, interface for on-prem.

### Lambda in a VPC accessing DynamoDB (course)

- DynamoDB is a **public service** from AWS.
- **Option 1:** access from the public internet → because Lambda is in a VPC, it needs a **NAT gateway in a public subnet and an internet gateway**.
- **Option 2 (better & free):** access from the private VPC network → deploy a **VPC gateway endpoint for DynamoDB** and **change the route tables**.

> **Corrections to your notes (section 12)**
> - **The "Interface Endpoints" heading was missing.** Your list went "Types of Endpoints → Provisions an ENI…": those three bullets are the **Interface Endpoints**.
> - "Interface Endpoint is preferred access is required from on-premises" → preferred **when** access is required.
> - Added: the prefix-list route, the Lambda → DynamoDB slide, DynamoDB interface endpoints.
> - Typos: "In case od issues" → of; "VPC Endpoint … allow you" → allows; "Supports both S3 and DynamoDB" kept.

## 13. VPC Flow Logs

Source: [Flow logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) · [Flow log basics](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-basics.html) · [Flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) · [Record examples](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-records-examples.html) · [IAM role for CloudWatch Logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-iam-role.html) · [Limitations](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html) · course slides (v49)

![VPC Flow Logs: levels and destinations, the 14 default fields, reading ACCEPT / REJECT for SG vs NACL, three architectures, and the IAM permissions](diagrams/vpc-08-flow-logs.drawio.svg)

- Capture information about **IP traffic going into your interfaces**: `[Certain]`
  - **VPC Flow Logs**
  - **Subnet Flow Logs**
  - **Elastic Network Interface (ENI) Flow Logs**
- Helps to **monitor & troubleshoot connectivity issues**.
- Flow logs data can go to **S3, CloudWatch Logs, and Amazon Data Firehose** (formerly Kinesis Data Firehose). `[Certain]`
- Captures network information from **AWS managed interfaces** too: **ELB, RDS, ElastiCache, Redshift, WorkSpaces, NATGW, Transit Gateway** (docs add Cloud WAN). `[Certain]`

### VPC Flow Logs syntax (default format, version 2)

`version account-id interface-id srcaddr dstaddr srcport dstport protocol packets bytes start end action log-status` `[Certain]`

- **srcaddr & dstaddr**: help identify the **problematic IP**.
- **srcport & dstport**: help identify **problematic ports**.
- **action**: success or failure of the request due to **security group / NACL** (ACCEPT or REJECT).
- Can be used for **analytics on usage patterns, or malicious behavior**.
- Query VPC flow logs using **Athena on S3** or **CloudWatch Logs Insights**.
- Docs extras `[Certain]`: aggregation interval 10 min (or 1 min); delivered in about 5 min (CloudWatch Logs) / 10 min (S3); you can't change a flow log after creation (delete and recreate). **Not logged:** traffic to the Amazon DNS server, Windows license activation, 169.254.169.254 (metadata), 169.254.169.123 (Time Sync), DHCP, the VPC router's reserved IP, ARP, mirrored source traffic.

### Troubleshoot SG & NACL issues: look at the ACTION field

- **Incoming requests**
  - **Inbound REJECT** ⇒ NACL or SG
  - **Inbound ACCEPT, outbound REJECT** ⇒ NACL
- **Outgoing requests**
  - **Outbound REJECT** ⇒ NACL or SG
  - **Outbound ACCEPT, inbound REJECT** ⇒ NACL
- Why: SGs are stateful (a reply to allowed traffic is always allowed), so a rejected reply must be the stateless NACL. `[Certain]` (docs ping example)

### VPC Flow Logs: architectures (course)

- Flow Logs → **CloudWatch Logs** → **CloudWatch Contributor Insights** → top-10 IP addresses.
- Flow Logs → CloudWatch Logs → **metric filter** (SSH, RDP…) → **CloudWatch alarm** → **Amazon SNS**.
- Flow Logs → **S3 bucket** → **Amazon Athena** → **Amazon QuickSight**.

### VPC Flow Logs: CloudWatch permissions

- The **IAM service role** associated with VPC Flow Logs must have the required permissions to publish logs to CloudWatch Logs:
  - **`logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents`** (docs policy also: `logs:DescribeLogGroups`, `logs:DescribeLogStreams`). `[Certain]`
  - Trust policy principal: **`vpc-flow-logs.amazonaws.com`** (`sts:AssumeRole`). `[Certain]`

> **Corrections to your notes (section 13)**
> - **Field names:** srcadder → **srcaddr**; dstadder → **dstaddr**; scrport → **srcport**; "scraddr & dstaddr" → **srcaddr & dstaddr**; "Version, Account-Id, Interface-Id" are lowercase in the record: **version, account-id, interface-id**.
> - **Permission names:** logs:CreateLogsGroup → **logs:CreateLogGroup**; logs:CreateStream → **logs:CreateLogStream**; log:PutLogEvents → **logs:PutLogEvents**.
> - "Kinesis Data Firehose" → now **Amazon Data Firehose**.
> - Added: the three architectures slide, what flow logs don't capture, the trust principal.
> - Typos: "ELS" → ELB; "ElasticCache" → ElastiCache; "Workspaces" → WorkSpaces; "help identity problematic IP" → identify.

## 14. AWS Site-to-Site VPN and VPN CloudHub

Source: [What is Site-to-Site VPN?](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPC_VPN.html) · [Tunnel options](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNTunnels.html) · [5 Gbps tunnels (What's new)](https://aws.amazon.com/about-aws/whats-new/2025/11/aws-site-to-site-vpn-5-gbps-bandwidth-tunnels/) · [VPN Concentrator (blog)](https://aws.amazon.com/blogs/networking-and-content-delivery/introducing-aws-site-to-site-vpn-concentrator-for-multi-site-connectivity/) · course slides (v49)

![Site-to-Site VPN: EC2 in a private subnet, route propagation, virtual private gateway, two IPsec tunnels to the customer gateway device; VPN CloudHub with four sites on one VGW](diagrams/vpc-09-site-to-site-vpn-cloudhub.drawio.svg)

### AWS Site-to-Site VPN

- **Virtual Private Gateway (VGW)**
  - **VPN concentrator on the AWS side** of the VPN connection.
  - VGW is **created and attached to the VPC** from which you want to create the Site-to-Site VPN connection.
  - Possibility to **customize the ASN** (Autonomous System Number).
- **Customer Gateway (CGW)**
  - **Software application or physical device** on the customer side of the VPN connection. (Docs: the customer gateway is the AWS **resource** that describes your **customer gateway device**.) `[Certain]`
- **Customer gateway device (on-premises): what IP address to use?**
  - **Public internet-routable IP address** for your customer gateway device.
  - If it's **behind a NAT device** that's enabled for **NAT traversal (NAT-T)**, use the **public IP address of the NAT device**. `[Certain]` (NAT-T is a listed feature)
- **Important step:** enable **Route Propagation** for the virtual private gateway in the **route table that is associated with your subnets**.
- If you need to **ping your EC2 instances from on-premises**, make sure you add the **ICMP protocol** on the **inbound of your security groups**.
- Docs extras `[Certain]`: each VPN connection has **two tunnels**; **up to 1.25 Gbps per tunnel** by default; newer **Large Bandwidth Tunnels up to 5 Gbps** (posted 12 Nov 2025) only for VPNs attached to **Transit Gateway or Cloud WAN**, "Not supported for Virtual Private Gateway attachments".

### AWS VPN CloudHub

`[Likely]` (course; the VPN overview page I read no longer describes CloudHub)

- Provides **secure communication between multiple sites**, if you have **multiple VPN connections**.
- **Low-cost hub-and-spoke model** for primary or secondary network connectivity between different locations (VPN only).
- It's a **VPN connection, so it goes over the public internet**.
- To set it up, **connect multiple VPN connections on the same VGW**, set up **dynamic routing** and **configure route tables**.
- Newer, similar idea on Transit Gateway: **Site-to-Site VPN Concentrator** (Nov 2025) = one Transit Gateway attachment shared by many low-bandwidth sites (5 Gbps aggregate, aimed at 25+ sites of 50-100 Mbps). `[Certain]` (AWS blog)

> **Corrections to your notes (section 14)**
> - Added: 2 tunnels, 1.25 Gbps per tunnel, the new 5 Gbps tunnels (not on a VGW), the VPN Concentrator.
> - Typos: "enable for NAT traversal" → enabled; "public address of NAT device" → public IP address; "hub-and-spock" (summary) → hub-and-spoke.

## 15. AWS Direct Connect (DX)

Source: [Dedicated connections](https://docs.aws.amazon.com/directconnect/latest/UserGuide/dedicated_connection.html) · [Connection options](https://docs.aws.amazon.com/directconnect/latest/UserGuide/connection_options.html) · [Hybrid Networking Lens: Direct Connect](https://docs.aws.amazon.com/wellarchitected/latest/hybrid-networking-lens/aws-direct-connect.html) · course slides (v49)

![Direct Connect: VPC with VGW, private and public virtual interfaces, DX location with AWS and customer cages, connection types and speeds, DX gateway, encryption, resiliency models](diagrams/vpc-10-direct-connect.drawio.svg)

- Provides a **dedicated private connection** from a remote network to your VPC.
- A dedicated connection must be set up between **your DC and AWS Direct Connect locations**.
- You need to set up a **Virtual Private Gateway on your VPC**.
- Access **public resources (S3)** and **private (EC2)** on the **same connection** (public virtual interface + private virtual interface). `[Certain]` (VIF types: public, private, transit)
- Use cases:
  - **Increase bandwidth throughput**: working with large data sets, lower cost.
  - **More consistent network experience**: applications using real-time data feeds.
  - **Hybrid environments** (on-prem + cloud).
- Supports **both IPv4 and IPv6**.

### Direct Connect gateway

- If you want to set up a Direct Connect to **one or more VPCs in many different Regions** (same account, course), you must use a **Direct Connect gateway**. `[Certain]` Docs: "a global resource" connecting to "the same or different AWS Regions"; up to 20 virtual private gateways, or 6 transit gateways (transit VIF), per DX gateway.

### Connection types

- **Dedicated connections:** **1, 10, 100 and 400 Gbps** `[Certain]`
  - **Physical Ethernet port** dedicated to a customer.
  - Request made to **AWS first**, then completed by **AWS Direct Connect Partners**.
- **Hosted connections:** **50, 100, 200, 300, 400, 500 Mbps, 1, 2, 5, 10, 25 Gbps** `[Certain]` ("Only certain partners provide higher capacity connections.")
  - Connection requests are made via **AWS Direct Connect Partners**.
  - Capacity can be **added or removed on demand**.
- **Lead times are often longer than 1 month** to establish a new connection. `[Likely]` (course)

### Encryption

- **Data in transit is not encrypted but is private.**
- **AWS Direct Connect + VPN** provides an **IPsec-encrypted private connection**.
- Good for an extra level of security, but slightly more complex to put in place.
- Newer `[Certain]`: **MACsec** (layer 2 encryption) on dedicated **10, 100 and 400 Gbps** connections at selected locations.

### Resiliency

- **High resiliency for critical workloads:** one connection at **multiple locations** (docs: SLA **99.9%**). `[Certain]`
- **Maximum resiliency for critical workloads:** achieved by **separate connections terminating on separate devices in more than one location** (docs: SLA **99.99%**). `[Certain]`
- A LAG (link aggregation group) lives on one AWS device: "A LAG is not recommended for a high-availability strategy." `[Certain]`

### Site-to-Site VPN connection as a backup

- In case Direct Connect fails, you can set up a **backup Direct Connect connection** (expensive), or a **Site-to-Site VPN connection**.

> **Corrections to your notes (section 15)**
> - **"Dedicated: from 1 Gbps to 400 Gbps"** → the docs list fixed port speeds **1, 10, 100, 400 Gbps** (nothing in between). **"Hosted: from 50 Mbps to 25 Gbps"** → fixed steps listed above.
> - Added: VIF types, DX gateway limits, MACsec, the SLA numbers, the LAG warning, and the resiliency descriptions under your two empty-looking bullets.
> - Typos: "IPsc" → IPsec; "Access public resource (S3)" → resources; "If you want setup" → want to set up.

## 16. AWS Transit Gateway

Source: [Transit Gateway quotas](https://docs.aws.amazon.com/vpc/latest/tgw/transit-gateway-quotas.html) · [Tunnel options](https://docs.aws.amazon.com/vpn/latest/s2svpn/VPNTunnels.html) · course slides (v49)

![Transit Gateway hub-and-spoke with VPCs, DX gateway and customer gateway; facts; ECMP throughput VGW vs TGW](diagrams/vpc-11-transit-gateway.drawio.svg)

- For having **transitive peering between thousands of VPCs and on-premises**, **hub-and-spoke (star)** connection. `[Certain]` (5,000 attachments per TGW by default)
- **Regional resource**, can work **cross-Region**.
- **Share cross-account** using **Resource Access Manager (RAM)**.
- You can **peer Transit Gateways across Regions**. `[Certain]` (50 peering attachments by default)
- **Route tables:** limit **which VPC can talk with other VPCs**.
- Works with **Direct Connect gateway and VPN connections**.
- Supports **IP multicast** (not supported by any other AWS service). `[Certain]` (TGW multicast is documented; "no other service" is the course claim)
- Docs `[Certain]`: up to **100 Gbps per VPC attachment per AZ** (each direction).

### Site-to-Site VPN ECMP

- **ECMP = Equal-cost multi-path routing.**
- Routing strategy to allow forwarding a packet over **multiple best paths**.
- Use case: create **multiple Site-to-Site VPN connections to increase the bandwidth** of your connection to AWS.
- ECMP needs **dynamic routing**: "ECMP is not supported on VPN connections that use static routing." `[Certain]`

### Throughput with ECMP (course)

| VPN to virtual private gateway | VPN to transit gateway |
|---|---|
| 1 VPN connection (2 tunnels) = **1.25 Gbps** (one VPC per connection) | 1x = **2.5 Gbps** (ECMP, 2 tunnels used) · 2x = **5.0 Gbps** · 3x = **7.5 Gbps** |
| | + per GB of TGW processed data |

### Transit Gateway: share Direct Connect between multiple accounts

- Direct Connect → **transit VIF** → **Direct Connect gateway** → **Transit Gateway**, shared with other accounts by **AWS RAM**.

> **Corrections to your notes (section 16)**
> - Added: the ECMP throughput table, dynamic-routing requirement, attachment / bandwidth numbers, and how DX sharing works (transit VIF + DX gateway).
> - Typos: "thousands ofVPC" → thousands of VPCs; "Route Tables: limit within VPC can talk with other VPC" → limit **which** VPC can talk with other VPCs; "Routing Strategy to allow to forward" → allow forwarding; "Transit Gateway shared Direct Connect" → share Direct Connect.

## 17. VPC Traffic Mirroring

Source: [Traffic mirror targets](https://docs.aws.amazon.com/vpc/latest/mirroring/traffic-mirroring-targets.html) · course slides (v49)

![Traffic Mirroring from two ENI sources through a filter to an NLB / GWLB endpoint and security appliances; IPv6 facts; egress-only IGW; dual-stack route tables](diagrams/vpc-12-mirroring-ipv6-egress-only.drawio.svg)

- Allows you to **capture and inspect network traffic** in your VPC.
- Route the traffic to **security appliances that you manage**.
- Capture the traffic:
  - **From (source): ENIs**
  - **To (targets): an ENI or a Network Load Balancer** (docs add **Gateway Load Balancer endpoints**). `[Certain]`
- Capture **all packets** or capture the **packets of your interest** (optionally, **truncate packets**).
- Source and target can be in the **same VPC or different VPCs (VPC peering)**; docs: the target can be **in a different account**. `[Certain]`
- Use cases: **content inspection, threat monitoring, troubleshooting**, …
- Docs `[Certain]`: mirrored traffic is VXLAN-encapsulated on **UDP 4789**; for HA use an **NLB or GWLB endpoint** target.

> **Corrections to your notes (section 17)**
> - Added: Gateway Load Balancer endpoint as a target, cross-account, VXLAN UDP 4789.
> - Typos: "security appliances that you mange" → manage; "Use Case;" → Use cases:.

## 18. IPv6 in a VPC and the egress-only internet gateway

Source: [IP addressing for your VPCs and subnets](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-ip-addressing.html) · [VPC CIDR blocks](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html) · [VPC quotas](https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html) · course slides (v49)

### What is IPv6?

- **IPv4** was designed to provide **4.3 billion addresses** (they'll be exhausted soon).
- **IPv6 is the successor of IPv4.**
- IPv6 is designed to provide **3.4 × 10^38 unique IP addresses**.
- **Every IPv6 address in AWS is public and internet-routable** (no private range). Docs: true for **Amazon-provided** IPv6; newer **private IPv6** exists (ULA under fd00::/8, or private GUA, only through **VPC IPAM**). `[Certain]`
- Format → **x:x:x:x:x:x:x:x** (x is hexadecimal, range from **0000 to ffff**).
- Examples: `2001:db8:3333:4444:5555:6666:7777:8888`, `2001:db8:3333:4444:cccc:dddd:eeee:ffff`; `::` → all 8 segments are zero; `2001:db8::` → the last 6 segments are zero; `::1234:5678` → the first 6 segments are zero; `2001:db8::1234:5678` → the middle 4 segments are zero.

### IPv6 in VPC

- **IPv4 cannot be disabled** for your VPC and subnets. `[Certain]` for the VPC ("A VPC must have an associated IPv4 CIDR block"); newer: **IPv6-only subnets** exist inside such a VPC.
- You can **enable IPv6** (they're public IP addresses) to operate in **dual-stack mode**.
- Your EC2 instances will get at least a **private internal IPv4** and a **public IPv6**.
- They can communicate using **either IPv4 or IPv6** to the internet through an **internet gateway**.
- Sizes `[Certain]`: Amazon gives a **/56** per VPC; subnets **/44 to /64**.

### IPv4 troubleshooting

- IPv4 cannot be disabled for your VPC and subnets.
- So, if you **cannot launch an EC2 instance** in your subnet:
  - It's **not because it cannot acquire an IPv6** (the space is very large).
  - It's because there are **no available IPv4** in your subnet.
- **Solution:** create a **new IPv4 CIDR** (add it to the VPC) and create a **new subnet** in it. You can't grow an existing subnet's IPv4 range.

### Egress-only internet gateway

- Used for **IPv6 only**.
- (Similar to a **NAT gateway**, but for IPv6.)
- Allows instances in your VPC **outbound connections over IPv6** while **preventing the internet from initiating an IPv6 connection** to your instances.
- You must **update the route tables**. `[Certain]` One per VPC, 5 per Region by default.

### IPv6 routing (course example)

VPC IPv4 10.0.0.0/16 + IPv6 2001:db8:1234:1a00::/56. Public subnet 10.0.0.0/24 + 2001:db8:1234:1a00::/64 (web server, private IPv4 10.0.0.5, EIP 198.51.100.1, IPv6 …1a00::123); private subnet 10.0.1.0/24 + 2001:db8:1234:1a02::/64 (server 10.0.1.5, IPv6 …1a02::456).

| Route table | Destination | Target |
|---|---|---|
| Public subnet | 10.0.0.0/16 · 2001:db8:1234:1a00::/56 | local |
| | 0.0.0.0/0 | igw-id |
| | ::/0 | igw-id |
| Private subnet | 10.0.0.0/16 · 2001:db8:1234:1a00::/56 | local |
| | 0.0.0.0/0 | nat-gateway-id |
| | ::/0 | **eigw-id** |

> **Corrections to your notes (section 18)**
> - **"Format -> x.x.x.x.x.x.x.x" → x:x:x:x:x:x:x:x** (colons, not dots; the slide uses dots, but real IPv6 uses colons).
> - **"Every IPv6 address in AWS is public"** → true for Amazon-provided IPv6; private IPv6 is now possible via IPAM.
> - **"Solution: create a new IPv4 CIDR in your subnet"** → add a new IPv4 CIDR **to the VPC** and create a **new subnet**.
> - Added: the shorthand examples and the IPv6 route tables slide.
> - Typos: "IPb6" → IPv6; "range can be form 0000" → from; "private internat IPv4" → private internal IPv4; "IPv4 cannot be disable" → disabled; "preventing the internet to initiate" → from initiating.

## 19. VPC section summary (your list, corrected)

Source: course slides (v49) "VPC Section Summary (1/3, 2/3, 3/3)"

- **CIDR**: IP range.
- **VPC**: Virtual Private Cloud ⇒ we define a list of IPv4 and IPv6 CIDRs.
- **Subnets**: tied to an AZ, we define a CIDR.
- **Internet gateway**: at the VPC level, provides IPv4 and IPv6 internet access.
- **Route tables**: must be edited to add routes from subnets to the IGW, VPC peering connections, VPC endpoints, …
- **Bastion host**: public EC2 instance to SSH into, that has SSH connectivity to EC2 instances in private subnets. ← **corrected** (your line was the NAT instance line)
- **NAT instance**: gives internet access to EC2 instances in private subnets. Old, must be set up in a public subnet, disable the Source / Destination check flag.
- **NAT gateway**: managed by AWS, provides scalable internet access to private EC2 instances, when the target is an IPv4 address.
- **NACL**: stateless, subnet rules for inbound and outbound, don't forget ephemeral ports.
- **Security groups**: stateful, operate at the EC2 instance level.
- **VPC peering**: connect two VPCs with non-overlapping CIDRs, non-transitive. ← **corrected** (your line described endpoints)
- **VPC endpoints**: provide private access to AWS services (S3, DynamoDB, CloudFormation, SSM) within a VPC. ← **added** (your line was under "VPC Peering")
- **VPC Flow Logs**: can be set up at the VPC / subnet / ENI level, for ACCEPT and REJECT traffic, help identify attacks, analyze using Athena or CloudWatch Logs Insights.
- **Site-to-Site VPN**: set up a customer gateway on the DC, a virtual private gateway on the VPC, and a site-to-site VPN over the public internet.
- **AWS VPN CloudHub**: hub-and-spoke VPN model to connect your sites.
- **Direct Connect**: set up a virtual private gateway on the VPC, and establish a direct private connection to an AWS Direct Connect location.
- **Direct Connect gateway**: set up a Direct Connect to many VPCs in different AWS Regions.
- **AWS PrivateLink / VPC endpoint services**:
  - Connect services privately from **your service VPC to customer VPCs**.
  - Doesn't need VPC peering, public internet, NAT gateway, route tables.
  - Must be used with a **Network Load Balancer & ENI**.
- **ClassicLink**: connect EC2-Classic instances privately to your VPC. ← on the slide, missing from your notes; **history now**: EC2-Classic retirement is complete.
- **Transit Gateway**: transitive peering connections for VPC, VPN & DX.
- **Traffic Mirroring**: copy network traffic from ENIs for further analysis.
- **Egress-only internet gateway**: like a NAT gateway, but for IPv6 targets. ← **corrected** ("link a NAT Gateway")

> **Corrections to your notes (section 19)**
> - Bastion, VPC peering and egress-only IGW lines corrected; VPC endpoints and ClassicLink lines added (see the arrows above).
> - Typos: "Sateless" → stateless; "hub-and-spock" → hub-and-spoke; "EMIs" → ENIs; "future analysis" → further analysis; "provided scalable" → provides scalable; "Internet Gateway … provide" → provides.

## 20. Networking costs in AWS

Source: course slides (v49) · [Amazon VPC pricing](https://aws.amazon.com/vpc/pricing/) · [Gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)

![Networking costs per GB: same AZ, cross-AZ and inter-Region; minimizing egress; S3 data transfer pricing (USA); NAT gateway vs gateway endpoint](diagrams/vpc-13-network-costs.drawio.svg)

All prices: `[Likely]` (course, us-east-1 examples). Real prices depend on the Region and change.

### Network cost in AWS per GB (simplified)

- Traffic **inside one AZ over private IP: free**. Cross-AZ: **$0.01 / GB using private IP**, **$0.02 / GB using public IP / Elastic IP**. Inter-Region: **$0.02 / GB**.
- Use **private instead of public IPs** for good savings and better network performance.
- Use the **same AZ** for maximum savings (at the cost of high availability).

### Minimizing egress traffic network cost

- **Egress traffic:** outbound traffic (from AWS to outside).
- **Ingress traffic:** inbound traffic, from outside to AWS (typically free).
- Try to keep as much internet traffic **within AWS** to minimize costs. (Slide: a 100 MB DB query result sent to an on-prem app = egress on 100 MB; run the app in AWS and only the 50 KB result leaves.)
- **Direct Connect locations that are co-located in the same AWS Region result in lower cost for egress network.**

### S3 data transfer pricing: analysis for USA (the slide)

Your heading said "Analysis for mumbai" with nothing under it. The slide is the **USA** analysis:

- **S3 ingress: free.**
- **S3 to internet: $0.09 per GB.**
- **S3 Transfer Acceleration:**
  - Faster transfer times (**50 to 500% better**).
  - Additional cost on top of data transfer pricing: **+$0.04 to $0.08 per GB**.
- **S3 to CloudFront: $0.00 per GB.**
- **CloudFront to internet: $0.085 per GB** (slightly cheaper than S3).
  - Caching capability (lower latency).
  - Reduces costs associated with S3 request pricing (**7x cheaper with CloudFront**).
- **S3 Cross-Region Replication: $0.02 per GB.**
- **Mumbai (ap-south-1):** I could not open the AWS pricing pages from here, so no Mumbai numbers are given; open the [S3 pricing page](https://aws.amazon.com/s3/pricing/), choose **Asia Pacific (Mumbai)**, and copy the "Data transfer out to internet" and "to CloudFront" rows into this list.

### NAT gateway vs gateway VPC endpoint (course, us-east-1)

- Private subnet 1 → **NAT gateway** → IGW → S3: **$0.045 per NAT gateway hour**, **$0.045 per GB** processed, + **$0.09 / GB** data transfer out to S3 **cross-Region** (**$0.00** same Region).
- Private subnet 2 → **gateway endpoint** → S3: **no cost for using the gateway endpoint** `[Certain]`, **$0.01 / GB** data transfer in/out (same Region, course).

> **Corrections to your notes (section 20)**
> - Filled the empty S3 pricing heading from the slide (USA, not Mumbai) and added the NAT gateway vs gateway endpoint slide and the per-GB numbers of the first slide.
> - Your heading "Network Cost in AWS per GB" had only the two tips; the three prices were on the slide picture.

## 21. Network protection on AWS and AWS Network Firewall

Source: [What is AWS Network Firewall?](https://docs.aws.amazon.com/network-firewall/latest/developerguide/what-is-aws-network-firewall.html) · course slides (v49)

![Network protection: NACLs, security groups, WAF, Shield, Firewall Manager; AWS Network Firewall inspecting internet, VPC-to-VPC, Direct Connect and VPN traffic; fine-grained controls](diagrams/vpc-14-network-firewall.drawio.svg)

### Network protection on AWS

- To protect networks on AWS, we've seen:
  - **Network Access Control Lists (NACLs)**
  - **Amazon VPC security groups**
  - **AWS WAF** (protect against malicious requests)
  - **AWS Shield & AWS Shield Advanced**
  - **AWS Firewall Manager** (to manage them across accounts)
- But what if we want to protect our **entire VPC** in a sophisticated way?

### AWS Network Firewall

- Protect your **entire Amazon VPC**.
- From **Layer 3 to Layer 7** protection.
- Any direction, you can inspect:
  - **VPC to VPC** traffic
  - **Outbound** to internet
  - **Inbound** from internet
  - **To / from Direct Connect & Site-to-Site VPN**
- Internally, AWS Network Firewall uses the **AWS Gateway Load Balancer**. `[Likely]` (course; the docs pages I read describe "firewall endpoints" and don't mention GWLB)
- Rules can be **centrally managed cross-account by AWS Firewall Manager** to apply to many VPCs. `[Certain]`
- Docs `[Certain]`: "a stateful, managed, network firewall and intrusion detection and prevention service"; uses **Suricata**-compatible stateful rules; domain-based filtering.

### Network Firewall: fine-grained controls

- Supports **1000s of rules**:
  - **IP & port**: example, 10,000s of IPs filtering.
  - **Protocol**: example, block the **SMB** protocol for outbound communications.
  - **Stateful domain list rule groups**: only allow outbound traffic to **\*.mycorp.com** or a third-party software repo.
  - **General pattern matching using regex.**
- **Traffic filtering:** allow, drop, or alert for the traffic that matches the rules.
- **Active flow inspection** to protect against network threats with **intrusion-prevention** capabilities (like Gateway Load Balancer, but all managed by AWS).
- Send **logs of rule matches** to **Amazon S3, CloudWatch Logs, Amazon Data Firehose**. `[Likely]` (course)

> **Corrections to your notes (section 21)**
> - "*.example.com" → the slide says **\*.mycorp.com** (same idea).
> - Typos: "Network Access Control Lost" → Lists; "AWS Shield Advance" → Advanced; "Generate pattern matching" → **General** pattern matching; "10,000 if IPs filtering" → 10,000s of IPs; "Rule can be centrally managed across-account" → Rules can be centrally managed cross-account; "Kinesis Data Firehose" → Amazon Data Firehose.

## 22. SAA exam traps

- **NAT gateway in a private subnet** = broken. It goes in a **public** subnet (zonal) and the **private** route table points to it.
- **One NAT gateway for three AZs** = not HA. One per AZ (or a Regional NAT gateway).
- **Security groups can't deny.** "Block this IP" → NACL (or WAF for HTTP).
- **NACL inbound fixed but replies fail** → outbound ephemeral ports 1024-65535.
- **Peering is not transitive** and doesn't share the peer's IGW / NAT / VPN / DX (no edge-to-edge routing).
- **Gateway endpoint** = S3 and DynamoDB only, same Region, not from on-prem. **Interface endpoint** for on-prem / other Region.
- **Inter-Region peering can't reference security groups** → use CIDRs.
- **Direct Connect is not encrypted** → DX + VPN (or MACsec).
- **DX takes > 1 month** → "next week" = VPN.
- **"Increase VPN bandwidth"** → Transit Gateway + ECMP, not a bigger VGW.
- **IPv6 outbound only** → egress-only IGW, not a NAT gateway.
- **"No IPs left"** → IPv4 (5 reserved per subnet), not IPv6.
- **Flow logs ≠ packet capture** → packets = Traffic Mirroring.
- **Bastion ≠ NAT**: bastion = SSH in; NAT = internet out.
- **CIDR overlap** blocks peering, TGW routing and DX gateway; **PrivateLink** works even with overlapping CIDRs.

## Corrections to your notes (all in one place)

1. **CIDR:** 0.0.0.0/32 → **0.0.0.0/0**; /33 → **/29** (2^3 = 8); full mask table added.
2. **VPC size:** "Max. size is 16" → **/16**; CIDRs per VPC 5 by default, **adjustable to 50**; public (non-RFC 1918) ranges allowed by docs.
3. **Subnets:** 29-IP exam tip added; /28 to /16 subnet size; IPv6 /44–/64.
4. **IGW:** public route table and public IP requirement added.
5. **Bastion summary line** was the NAT instance line → bastion = SSH jump box, no internet access, no source/dest check.
6. **NAT instance:** NAT AMI maintenance ended **31 Dec 2023**.
7. **NAT gateway:** "100GBps" → **100 Gbps**; pps, connections, NAT64 added; Regional NAT gateway confirmed (19 Nov 2025, up to 60 min to expand, public only).
8. **NACL:** example IP restored (10.0.0.10/32); default NACL rules; Linux ephemeral 32768-60999 (course) vs 32768-61000 (docs); open 1024-65535; what NACLs don't filter.
9. **VPC peering:** accounts **and Regions**; SG reference **same Region only**; summary line was the **VPC endpoints** line.
10. **VPC endpoints:** the **Interface Endpoints** heading was missing; "preferred access" → preferred **when** access; DynamoDB interface endpoints.
11. **Flow logs:** srcadder / dstadder / scrport / scraddr → **srcaddr, dstaddr, srcport**; permissions → **logs:CreateLogGroup, logs:CreateLogStream, logs:PutLogEvents**; Firehose renamed.
12. **Site-to-Site VPN:** 2 tunnels, 1.25 Gbps each; 5 Gbps tunnels only on TGW / Cloud WAN; VPN Concentrator.
13. **Direct Connect:** dedicated **1/10/100/400 Gbps**, hosted fixed steps 50 Mbps–25 Gbps; MACsec; SLA 99.9% / 99.99%.
14. **Transit Gateway:** ECMP table, dynamic routing needed, DX sharing via transit VIF.
15. **Traffic Mirroring:** GWLB endpoint target, cross-account.
16. **IPv6:** format uses **colons**; private IPv6 via IPAM; IPv6-only subnets; "new IPv4 CIDR in your subnet" → in the **VPC**, then a new subnet.
17. **Egress-only IGW summary:** "link a NAT Gateway" → **like** a NAT gateway for IPv6.
18. **Summary:** VPC endpoints and ClassicLink lines added (ClassicLink retired).
19. **Costs:** empty "S3 Data Transfer Pricing – Analysis for mumbai" filled from the slide (USA); Mumbai numbers not verified.
20. **Network Firewall:** *.mycorp.com; GWLB and log destinations are course-only (`[Likely]`).
21. **Spelling (the rest):** Example\" → Example:; Define → Defines; Number Authority → Numbers Authority; account → accounts; subnets is → subnet is; doest → does; te → the; Reginal → Regional; rote → route; ro → to; Nat → NAT; mange → manage; GBps → Gbps; si → is; widows → Windows; establish → established; od → of; srcadder → srcaddr; dstadder → dstaddr; scrport → srcport; scraddr → srcaddr; ELS → ELB; ElasticCache → ElastiCache; Workspaces → WorkSpaces; identity → identify; CreateLogsGroup → CreateLogGroup; CreateStream → CreateLogStream; log: → logs:; enable for → enabled for; IPsc → IPsec; ofVPC → of VPCs; limit within → limit which; Use Case; → Use cases:; IPb6 → IPv6; form → from; internat → internal; disable → disabled; Sateless → Stateless; hub-and-spock → hub-and-spoke; EMIs → ENIs; future analysis → further analysis; provided → provides; Lost → Lists; Advance → Advanced; Generate → General; 10,000 if IPs → 10,000s of IPs; across-account → cross-account.

## Interview questions

**1. Walk me through how a private EC2 instance downloads a package from the internet.**
<details><summary>Answer</summary>

The instance sends to 0.0.0.0/0; its private subnet's route table points that to the NAT gateway in a public subnet of the same AZ. The NAT gateway replaces the source with its Elastic IP and sends it to the internet gateway, because the public subnet's route table has 0.0.0.0/0 → IGW. The reply comes back to the EIP, the NAT gateway translates it back to the private IP. SG: outbound 443 allowed (stateful, reply allowed). NACLs: outbound 443 and inbound 1024-65535 on both subnets. For HA, one NAT gateway per AZ, each private route table to its own AZ's NAT gateway (or a Regional NAT gateway).
</details>

**2. Security group vs NACL: when do you use which, with a real example?**
<details><summary>Answer</summary>

Security groups are my main control: stateful, per ENI, allow only, and I reference other SGs (ALB SG → app SG → DB SG on 5432). NACLs are a coarse, stateless subnet guard: I use them to block a specific bad IP range for a whole subnet, or to enforce "the DB subnets only talk to the app subnets". Because they're stateless I must allow ephemeral ports 1024-65535 back, which is the classic cause of "inbound works, replies don't".
</details>

**3. A user says "I can't reach my instance". How do you debug the network?**
<details><summary>Answer</summary>

Outside-in: public IP / EIP present? Route table of the subnet has 0.0.0.0/0 → IGW (or the right NAT / VGW / TGW route)? NACL inbound and outbound (ephemeral ports)? SG inbound port and source? OS firewall and the service listening? Then VPC Flow Logs on the ENI: inbound REJECT = SG or NACL; inbound ACCEPT + outbound REJECT = NACL. Reachability Analyzer can do the path check for me.
</details>

**4. How would you connect 50 VPCs across 3 accounts plus the data center?**
<details><summary>Answer</summary>

Transit Gateway per Region, shared with the other accounts through RAM, VPC attachments with non-overlapping CIDRs, TGW route tables to separate prod / non-prod, Site-to-Site VPN or Direct Connect (transit VIF + DX gateway) for on-prem, TGW peering between Regions. Peering would need 1,225 connections for a full mesh and isn't transitive.
</details>

**5. Gateway endpoint vs interface endpoint for S3: what did you use and why?**
<details><summary>Answer</summary>

Inside the VPC: gateway endpoint, because it's free and just a route-table entry, and it takes S3 traffic off the NAT gateway (which charges per GB). From on-prem over VPN / DX or from another Region: interface endpoint, because it has a private IP that on-prem can route to; it costs per hour and per GB and needs a security group.
</details>

**6. Direct Connect vs Site-to-Site VPN: how do you decide, and how do you make it resilient?**
<details><summary>Answer</summary>

VPN: encrypted, over the internet, minutes to set up, 1.25 Gbps per tunnel, cheap. DX: private, consistent latency, up to 400 Gbps, weeks to set up, not encrypted (add VPN or MACsec). For critical workloads: DX at two locations (high, 99.9%) or two connections at each of two locations (maximum, 99.99%), and a Site-to-Site VPN as the cheap backup path.
</details>

**7. Your EKS pods ran out of IP addresses. What happened and what are your options?**
<details><summary>Answer</summary>

With the VPC CNI every pod takes a VPC IPv4 address, so small subnets (/24 = 251 usable) run out. Options: add a secondary CIDR to the VPC (e.g. 100.64.0.0/16) and put pods in separate pod subnets (custom networking / NodeClass pod subnets, what I did on Mixxi), use prefix delegation, or IPv6. Remember AWS reserves 5 IPs per subnet.
</details>

**8. What is a Regional NAT gateway and would you use it?**
<details><summary>Answer</summary>

A NAT gateway (Nov 2025) attached to the VPC instead of a subnet; it expands to every AZ where workloads appear (up to 60 minutes), needs no public subnet, has its own route table to the IGW, and gives one route target for all private subnets. I'd use it for new VPCs that only need public NAT; for private NAT (to overlapping on-prem networks) I'd still use zonal NAT gateways.
</details>

## From-memory drill

Say or type the answer before you open it.

**1. How many IPs in a /26, /27, /28, /16? Smallest subnet for 29 instances?**
<details><summary>Answer</summary>

64, 32, 16, 65,536. Usable = minus 5. /27 gives 27 usable (too few), so **/26** (59 usable).
</details>

**2. The three private IPv4 ranges and the default VPC CIDR.**
<details><summary>Answer</summary>

10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16. Default VPC = 172.31.0.0/16 with a /20 default subnet per AZ.
</details>

**3. VPC limits: VPCs per Region, CIDRs per VPC, CIDR size range.**
<details><summary>Answer</summary>

5 VPCs per Region (adjustable); 5 CIDRs per VPC (adjustable to 50); /16 to /28.
</details>

**4. The 5 reserved IPs in 10.0.0.0/24.**
<details><summary>Answer</summary>

.0 network, .1 VPC router, .2 Amazon DNS, .3 future use, .255 broadcast (not supported, reserved).
</details>

**5. Three things a subnet needs to be "public".**
<details><summary>Answer</summary>

An IGW attached to the VPC, a route 0.0.0.0/0 → IGW in the subnet's route table, and instances with a public IPv4 / Elastic IP.
</details>

**6. Bastion host: where, and the two SG rules.**
<details><summary>Answer</summary>

Public subnet. Bastion SG: inbound 22 from the corporate public CIDR. Private instance SG: inbound 22 from the bastion's SG (or its private IP).
</details>

**7. Five NAT instance facts.**
<details><summary>Answer</summary>

Public subnet, Elastic IP, disable source/destination check, route private subnets to it, you manage SG / HA / patching (bandwidth depends on instance type; NAT AMI out of support).
</details>

**8. NAT gateway: bandwidth, AZ, SG, HA rule.**
<details><summary>Answer</summary>

5 Gbps scaling to 100 Gbps; one AZ, public subnet, Elastic IP, needs an IGW; no security groups; one per AZ for HA (no cross-AZ failover needed). Regional NAT gateway: one for all AZs, no public subnet.
</details>

**9. NACL rule numbers, evaluation, default vs custom.**
<details><summary>Answer</summary>

1–32766, lowest number first, first match wins, `*` deny last. Default NACL allows all; new custom NACL denies all. Steps of 100.
</details>

**10. Ephemeral port ranges and the rule you actually open.**
<details><summary>Answer</summary>

Windows / IANA 49152–65535; Linux 32768–60999 (docs 61000); NAT GW / ELB / Lambda 1024–65535. Open 1024–65535.
</details>

**11. Peering: four rules.**
<details><summary>Answer</summary>

No overlapping CIDRs, not transitive, routes in both VPCs, works cross-account and cross-Region (SG reference only same Region).
</details>

**12. Gateway vs interface endpoint in five rows.**
<details><summary>Answer</summary>

Route target vs ENI; no SG vs SG; S3 + DynamoDB vs most services; free vs $/hour + $/GB; in-VPC only vs on-prem / other VPC / other Region.
</details>

**13. The 14 default flow log fields.**
<details><summary>Answer</summary>

version, account-id, interface-id, srcaddr, dstaddr, srcport, dstport, protocol, packets, bytes, start, end, action, log-status.
</details>

**14. Flow logs: inbound ACCEPT, outbound REJECT means?**
<details><summary>Answer</summary>

NACL (the SG is stateful, so the reply would be allowed). Inbound REJECT = NACL or SG.
</details>

**15. Flow logs → CloudWatch Logs: the three permissions.**
<details><summary>Answer</summary>

logs:CreateLogGroup, logs:CreateLogStream, logs:PutLogEvents (+ DescribeLogGroups / DescribeLogStreams), role trusted by vpc-flow-logs.amazonaws.com.
</details>

**16. Site-to-Site VPN: the two gateways, the important route step, and the ICMP tip.**
<details><summary>Answer</summary>

VGW on AWS (custom ASN), customer gateway for the on-prem device (public IP, or the NAT device's public IP with NAT-T). Enable route propagation on the subnet route tables. Allow ICMP inbound in the SG to ping from on-prem.
</details>

**17. DX connection types and speeds.**
<details><summary>Answer</summary>

Dedicated 1 / 10 / 100 / 400 Gbps (physical port, AWS then partner). Hosted 50 Mbps to 25 Gbps via partners, capacity on demand. Lead time often > 1 month. Not encrypted → DX + VPN.
</details>

**18. Transit Gateway: six facts.**
<details><summary>Answer</summary>

Transitive hub-and-spoke for thousands of VPCs + on-prem; Regional, peer across Regions; share with RAM; route tables limit who talks to whom; works with DX gateway and VPN; IP multicast. ECMP: 2.5 Gbps per VPN connection, add connections for more.
</details>

**19. Traffic Mirroring sources and targets.**
<details><summary>Answer</summary>

Source: ENIs. Targets: ENI, NLB, Gateway Load Balancer endpoint. Filters, truncation, same or peered VPC, cross-account.
</details>

**20. Egress-only IGW in one sentence, and the private subnet's IPv6 route.**
<details><summary>Answer</summary>

Outbound-only IPv6 internet access (like a NAT gateway, for IPv6). Route ::/0 → eigw-id.
</details>

**21. Course network prices.**
<details><summary>Answer</summary>

Same AZ private IP free; cross-AZ $0.01 private / $0.02 public; inter-Region $0.02. S3 → internet $0.09; Transfer Acceleration +$0.04–0.08; S3 → CloudFront $0; CloudFront → internet $0.085; CRR $0.02. NAT GW $0.045/h + $0.045/GB; gateway endpoint free.
</details>

**22. Network Firewall: what it inspects and three rule types.**
<details><summary>Answer</summary>

Whole VPC, L3–L7: internet in / out, VPC to VPC, DX and VPN. IP & port, protocol (block SMB), stateful domain lists (*.mycorp.com), regex; allow / drop / alert; IPS; managed by Firewall Manager across accounts.
</details>

## 30-second spoken answer

"A VPC is my private network in a Region, a /16 to /28 private CIDR split into subnets, each in one AZ, with five IPs reserved per subnet. Public subnets route 0.0.0.0/0 to the internet gateway; private subnets go out through a NAT gateway per AZ, or now a Regional NAT gateway. Security groups are my stateful allow-lists per ENI; NACLs are stateless subnet rules where I remember ephemeral ports. To reach AWS services privately I use endpoints, gateway for S3 and DynamoDB because it's free. VPCs connect with peering for a few, Transit Gateway for many; on-prem uses Site-to-Site VPN quickly or Direct Connect for a private, consistent line, with VPN as backup. When something can't connect, I read VPC Flow Logs: srcaddr, dstport and the action field tell me whether it was the security group or the NACL."
