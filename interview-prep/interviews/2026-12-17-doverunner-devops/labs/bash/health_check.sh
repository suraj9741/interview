#!/usr/bin/env bash
# Check that every URL returns HTTP 200 within a timeout, retrying a few times.
# Exit code 0 = all healthy, 1 = at least one failed (so CI or cron can alert on it).
# Usage: ./health_check.sh https://a.example/healthz https://b.example/healthz
set -uo pipefail     # no -e: one failing URL must not stop the loop

retries=3
timeout=5
failed=0

for url in "$@"; do
  ok=false
  for attempt in $(seq 1 "$retries"); do
    code=$(curl -s -o /dev/null -w '%{http_code}' --max-time "$timeout" "$url")
    if [[ "$code" == "200" ]]; then
      ok=true
      break
    fi
    echo "  $url attempt $attempt/$retries -> HTTP $code" >&2
    sleep $((attempt * 2))   # back off: 2 s, 4 s, 6 s
  done
  if $ok; then
    echo "OK    $url"
  else
    echo "FAIL  $url"
    failed=1
  fi
done

exit "$failed"
