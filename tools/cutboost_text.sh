#!/usr/bin/env bash
# يشغّل مهارة cutboost-text (١٢٠ حركة نص) في الجلسة السحابية. ملفات المهارة نفسها ما تتعدل (شرط الرخصة).
# السبب: المهارة ما تلقى متصفح السحابة، والمتصفح ما يشتغل بحساب root إلا بـ --no-sandbox.
#   tools/cutboost_text.sh render --text "نص *مهم*" --move kashida-stretch --out DIR --name title
#   tools/cutboost_text.sh list كشيدة   |   tools/cutboost_text.sh doctor
set -euo pipefail
skill="$(cd "$(dirname "$0")/.." && pwd)/.claude/skills/cutboost-text"
cmd="${1:?render | list | doctor | sheet}"; shift
if [ -z "${CUTBOOST_TEXT_BROWSER:-}" ] && [ -x /opt/pw-browsers/chromium ]; then
  wrap="$(mktemp)"; trap 'rm -f "$wrap"' EXIT
  printf '#!/bin/sh\nexec /opt/pw-browsers/chromium --no-sandbox "$@"\n' > "$wrap"; chmod +x "$wrap"
  export CUTBOOST_TEXT_BROWSER="$wrap"
fi
node "$skill/scripts/$cmd.mjs" "$@"
