#!/usr/bin/env bash
# يقص السكتات والوقفات من فيديو أو صوت أوتوماتيك (auto-editor، مفتوح المصدر ومجاني، على الجهاز).
# ينفع لمواد الزبون الخام (كلام قدام الكاميرا) والفويس أوفر قبل المونتاج.
#
# التثبيت أول مرة (نفس بيئة captions_local.py):
#   python3 -m venv ~/.cache/editkit-venv && ~/.cache/editkit-venv/bin/pip install faster-whisper auto-editor
#
# الاستخدام:
#   tools/auto_cut.sh خام.mp4 طلع.mp4            (يخلي ٠٫٢ ثانية قبل وبعد كل كلام)
#   tools/auto_cut.sh خام.mp4 طلع.mp4 0.3s        (هامش أوسع، قص أنعم)
#   tools/auto_cut.sh خام.mp4 طلع.xml premiere    (ما يقص: يطلع تايملاين لبريمير/ريزولف بدل)
set -euo pipefail
AE="$HOME/.cache/editkit-venv/bin/auto-editor"
[ -x "$AE" ] || { echo "auto-editor مو مثبت. شوف طريقة التثبيت في أول الملف."; exit 1; }
[ $# -ge 2 ] || { sed -n '2,12p' "$0"; exit 1; }
IN="$1"; OUT="$2"; MARGIN="${3:-0.2s}"
if [ "${3:-}" = "premiere" ] || [ "${3:-}" = "resolve" ] || [ "${3:-}" = "final-cut-pro" ]; then
  "$AE" "$IN" --margin 0.2s --export "$3" -o "$OUT" --no-open --progress none
  echo "التايملاين جاهز: $OUT"; exit 0
else
  "$AE" "$IN" --margin "$MARGIN" -o "$OUT" --no-open --progress none
fi
d() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1" 2>/dev/null || echo "?"; }
echo "قبل: $(d "$IN") ثانية  ← بعد: $(d "$OUT") ثانية"
