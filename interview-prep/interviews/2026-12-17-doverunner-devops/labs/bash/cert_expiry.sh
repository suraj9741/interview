#!/usr/bin/env bash
# Print days until the TLS certificate of each host expires; exit 1 if any is under the threshold.
# Usage: ./cert_expiry.sh 30 example.com api.example.com:8443
set -euo pipefail

threshold="${1:?usage: $0 <days> host[:port]...}"
shift
rc=0

for target in "$@"; do
  host="${target%%:*}"          # text before the first ':'
  port="${target##*:}"          # text after the last ':'
  [[ "$port" == "$target" ]] && port=443

  end=$(echo | openssl s_client -servername "$host" -connect "$host:$port" 2>/dev/null \
        | openssl x509 -noout -enddate | cut -d= -f2)
  days=$(( ( $(date -d "$end" +%s) - $(date +%s) ) / 86400 ))

  if (( days < threshold )); then
    echo "WARN  $host:$port expires in $days days ($end)"
    rc=1
  else
    echo "OK    $host:$port expires in $days days"
  fi
done

exit "$rc"
