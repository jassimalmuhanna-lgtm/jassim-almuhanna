#!/usr/bin/env bash
# فحص سرعة وSEO أي صفحة بأداة Lighthouse من جوجل (مجانية، مفتوحة المصدر Apache-2.0، على الجهاز بكروم، بدون مفتاح).
# يطلع ٤ درجات من ١٠٠ (السرعة، SEO، سهولة الاستخدام، أفضل الممارسات) + أهم المشاكل + تقرير HTML كامل.
# الاستخدام:
#   tools/site_check.sh https://rozahut.com [مجلد_الطلع] [--desktop]
# الافتراضي: فحص موبايل (أغلب الزباين من الآيفون). Lighthouse ينثبت أول مرة في ~/.cache/webtools.
set -euo pipefail

URL="${1:?الاستخدام: $0 <الرابط> [مجلد_الطلع] [--desktop]}"
OUT="${2:-./site-check}"
PRESET=()
for arg in "$@"; do [ "$arg" = "--desktop" ] && PRESET=(--preset=desktop); done
[ "${OUT}" = "--desktop" ] && OUT="./site-check"

W="${HOME}/.cache/webtools"
if [ ! -x "${W}/node_modules/.bin/lighthouse" ]; then
  echo "أول مرة: أثبّت Lighthouse في ${W} ..." >&2
  mkdir -p "${W}" && (cd "${W}" && npm init -y >/dev/null && npm install --silent lighthouse@13 liquidjs@10)
fi
CHROME="${CHROME_PATH:-$(command -v google-chrome || command -v chromium || command -v chromium-browser)}"
mkdir -p "${OUT}"
NAME="$(echo "${URL}" | sed -E 's#https?://##; s#[^A-Za-z0-9]+#-#g; s#-+$##')"

CHROME_PATH="${CHROME}" "${W}/node_modules/.bin/lighthouse" "${URL}" "${PRESET[@]}" \
  --chrome-flags="--headless=new --no-sandbox --disable-gpu" \
  --locale=ar --output=json --output=html --output-path="${OUT}/${NAME}" --quiet

python3 - "${OUT}/${NAME}.report.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
ar = {"performance": "السرعة", "seo": "SEO", "accessibility": "سهولة الاستخدام", "best-practices": "أفضل الممارسات"}
print("الدرجات (من ١٠٠):")
for k, n in ar.items():
    c = r["categories"].get(k)
    if c and c["score"] is not None:
        print(f"  {n}: {round(c['score'] * 100)}")
a = r["audits"]
for k, n in [("largest-contentful-paint", "أكبر عنصر يبين بعد"), ("total-blocking-time", "تعليق الصفحة"), ("cumulative-layout-shift", "نطنطة العناصر")]:
    if k in a:
        print(f"  {n}: {a[k].get('displayValue', '')}")
bad = [x for x in a.values() if x.get("score") is not None and x["score"] < 0.9
       and x.get("scoreDisplayMode") in ("binary", "numeric", "metricSavings")]
bad.sort(key=lambda x: x["score"])
print("أهم المشاكل:")
for x in bad[:10]:
    print(f"  - {x['title']} {x.get('displayValue', '')}".rstrip())
PY
echo "التقرير الكامل: ${OUT}/${NAME}.report.html" >&2
