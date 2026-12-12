#!/usr/bin/env bash
# Delete *.log files older than N days under a directory, after showing what will go.
# Usage: ./cleanup_old_logs.sh /var/log/myapp 7 [--yes]
set -euo pipefail

dir="${1:?usage: $0 <dir> <days> [--yes]}"
days="${2:?usage: $0 <dir> <days> [--yes]}"
confirm="${3:-}"

[[ -d "$dir" ]] || { echo "no such directory: $dir" >&2; exit 1; }
[[ "$days" =~ ^[0-9]+$ ]] || { echo "days must be a number" >&2; exit 1; }

echo "Files under $dir older than $days days:"
find "$dir" -type f -name '*.log' -mtime +"$days" -print

if [[ "$confirm" == "--yes" ]]; then
  find "$dir" -type f -name '*.log' -mtime +"$days" -delete
  echo "Deleted."
else
  echo "Dry run. Re-run with --yes to delete."
fi
df -h "$dir" | tail -1
