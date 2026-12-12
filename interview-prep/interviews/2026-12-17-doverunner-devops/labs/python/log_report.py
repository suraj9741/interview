#!/usr/bin/env python3
"""Summarise an Nginx-style access log: totals, 5xx rate, top clients, p95/p99 latency.

Usage: python3 log_report.py ../bash/sample-access.log --top 3
"""
import argparse
import math
import re
import sys
from collections import Counter

# One regex with named groups instead of splitting on spaces: robust to spaces in the user agent.
LINE = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) [^"]*" '
    r'(?P<status>\d{3}) (?P<bytes>\d+|-) "[^"]*" "[^"]*" (?P<rt>[\d.]+)'
)


def percentile(values, p):
    """Nearest-rank percentile: the smallest value with at least p% of values <= it."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = min(len(ordered), max(1, math.ceil(p / 100 * len(ordered))))
    return ordered[rank - 1]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("logfile")
    parser.add_argument("--top", type=int, default=3, help="how many top clients to show")
    args = parser.parse_args()

    ips, statuses, times = Counter(), Counter(), []
    bad = 0
    try:
        with open(args.logfile, encoding="utf-8") as fh:   # 'with' closes the file even on errors
            for line in fh:                                 # streams line by line: works on 10 GB logs
                m = LINE.match(line)
                if not m:
                    bad += 1
                    continue
                ips[m["ip"]] += 1
                statuses[m["status"]] += 1
                times.append(float(m["rt"]))
    except FileNotFoundError:
        sys.exit(f"no such file: {args.logfile}")

    total = sum(statuses.values())
    errors = sum(n for code, n in statuses.items() if code.startswith("5"))
    print(f"Total requests : {total} (unparsed lines: {bad})")
    print(f"5xx responses  : {errors} ({errors / total * 100 if total else 0:.1f}%)")
    print(f"p95 / p99 (s)  : {percentile(times, 95):.3f} / {percentile(times, 99):.3f}")
    print(f"\nTop {args.top} clients:")
    for ip, n in ips.most_common(args.top):
        print(f"  {n:>4}  {ip}")
    print("\nStatus codes:")
    for code, n in sorted(statuses.items()):
        print(f"  {code}: {n}")
    return 1 if total and errors / total > 0.05 else 0       # non-zero exit when 5xx rate > 5%


if __name__ == "__main__":
    sys.exit(main())
