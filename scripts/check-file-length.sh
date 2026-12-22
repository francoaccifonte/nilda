#!/usr/bin/env bash
# Fails if a non-ignored text file has more than MAX lines. Generated files, docs and data are exempt.
set -euo pipefail

MAX=200
EXEMPT='(\.md$|\.csv$|^uv\.lock$|^web/pnpm-lock\.yaml$|^db/schema\.sql$)'

cd "$(git rev-parse --show-toplevel)"
# One grep lists the text files and one wc counts them all, instead of a process per file.
long=$(git ls-files -z --cached --others --exclude-standard | grep -zvE "$EXEMPT" |
  xargs -0 grep -IlZ --no-messages . | xargs -0 --no-run-if-empty wc -l |
  awk -v max=$MAX '{ n = $1; sub(/^ *[0-9]+ /, "") } $0 != "total" && n > max { print $0 ": " n " lines (max " max ")" }')
[[ -z $long ]] || { echo "$long"; exit 1; }
