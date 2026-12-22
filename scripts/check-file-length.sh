#!/usr/bin/env bash
# Fails if a non-ignored text file has more than MAX lines. Generated files, docs and data are exempt.
set -euo pipefail

MAX=200
EXEMPT='(\.md$|\.csv$|^uv\.lock$|^web/pnpm-lock\.yaml$|^db/schema\.sql$)'

cd "$(git rev-parse --show-toplevel)"
status=0
while IFS= read -r -d '' file; do
  [[ -f $file ]] || continue
  grep -Iq . "$file" || continue
  lines=$(wc -l <"$file")
  if ((lines > MAX)); then
    echo "$file: $lines lines (max $MAX)"
    status=1
  fi
done < <(git ls-files -z --cached --others --exclude-standard | grep -zvE "$EXEMPT")
exit $status
