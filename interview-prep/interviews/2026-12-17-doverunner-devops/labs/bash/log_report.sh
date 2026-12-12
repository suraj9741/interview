#!/usr/bin/env bash
# Summarise an Nginx-style access log: requests, 5xx count and rate, top clients, slowest requests.
# Usage: ./log_report.sh access.log [top_n]
set -euo pipefail

log="${1:?usage: $0 <access.log> [top_n]}"
top="${2:-3}"

[[ -r "$log" ]] || { echo "cannot read $log" >&2; exit 1; }

total=$(wc -l < "$log")
errors=$(awk '$9 ~ /^5[0-9][0-9]$/' "$log" | wc -l)

echo "Total requests : $total"
echo "5xx responses  : $errors"
# awk does the floating-point maths; bash only does integers.
awk -v e="$errors" -v t="$total" 'BEGIN { printf "5xx rate       : %.1f%%\n", (t ? e*100/t : 0) }'

echo
echo "Top $top client IPs:"
awk '{ print $1 }' "$log" | sort | uniq -c | sort -rn | head -n "$top"

echo
echo "5xx by status code:"
grep -E '" 5[0-9]{2} ' "$log" | awk '{ print $9 }' | sort | uniq -c | sort -rn

echo
echo "Slowest $top requests (seconds, method, path):"
awk '{ print $NF, $6, $7 }' "$log" | tr -d '"' | sort -rn | head -n "$top"
