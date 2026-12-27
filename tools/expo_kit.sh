#!/usr/bin/env bash
# expo_kit.sh: «عدة المعرض» للأسر المنتجة بأمر واحد: باركود واتساب + منيو (بوست وستوري وA4 للطاولة)
# + «لقونا في المعرض» (بوست وستوري) + صورة مراجعة وحدة لكل الباقة.
# مجاني وعلى الجهاز: يجمع qr_brand.py وprice_list.mjs وbatch_cards.mjs (قالب expo_visit.html). بلا نت ولا مفتاح.
#
# الاستخدام:
#   tools/expo_kit.sh منتجات.csv -o طلع/ --name "حلويات أم محمد" --wa 973XXXXXXXX \
#       [--event "معرض الأسر المنتجة"] [--booth "جناح ١٢"] [--dates "٢٢ يناير – ١٤ فبراير"] [--place "دراقون سيتي"] \
#       [--logo لوقو.png] [--color "#0A1633"] [--accent "#FF7A1A"] [--bg "#FFF9F2"] [--msg "هلا، أبي أطلب"]
# الـCSV مثل price_list.mjs: name,price,photo,desc. **الأسعار والتواريخ من الزبون بس، لا نخترع.**
# بدون --wa يطلع كل شي بلا باركود.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"

CSV=""; OUT="expo_kit_out"; NAME="اسم المشروع"; WA=""; MSG="هلا، أبي أطلب"
EVENT="المعرض"; BOOTH=""; DATES=""; PLACE=""; LOGO=""; C1="#0A1633"; C2="#FF7A1A"; BG="#FFF9F2"
while [[ $# -gt 0 ]]; do
  case "$1" in
    -o) OUT="$2"; shift 2;;        --name) NAME="$2"; shift 2;;   --wa) WA="$2"; shift 2;;
    --msg) MSG="$2"; shift 2;;     --event) EVENT="$2"; shift 2;; --booth) BOOTH="$2"; shift 2;;
    --dates) DATES="$2"; shift 2;; --place) PLACE="$2"; shift 2;; --logo) LOGO="$2"; shift 2;;
    --color) C1="$2"; shift 2;;    --accent) C2="$2"; shift 2;;   --bg) BG="$2"; shift 2;;
    -h|--help) sed -n 2,11p "$0"; exit 0;;
    *) CSV="$1"; shift;;
  esac
done
[[ -f "$CSV" ]] || { echo "الاستخدام: tools/expo_kit.sh منتجات.csv -o طلع/ --name \"اسم المشروع\" --wa 973XXXXXXXX"; exit 1; }
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
[[ -n "$LOGO" ]] && LOGO="$(cd "$(dirname "$LOGO")" && pwd)/$(basename "$LOGO")"
T0=$SECONDS

# ١. باركود الواتساب (بألوان الزبون، ويتأكد إنه ينقرا)
QR=""
if [[ -n "$WA" ]]; then
  PY="$HOME/.cache/qr-venv/bin/python"; [[ -x "$PY" ]] || PY=python3
  echo "١/٣ الباركود..."
  # الرسالة العربية الطويلة تخلي الباركود مزحوم وما ينقرا صغير، فنجرب بالترتيب لين ينقرا:
  # (رسالتكم + لوقو) ← (رسالة قصيرة + لوقو) ← (رسالة قصيرة بلا لوقو)
  QR="$OUT/qr_whatsapp.png"; ok=""
  for try in "$MSG|logo" "هلا، أبي أطلب|logo" "هلا، أبي أطلب|"; do
    m="${try%|*}"; QARGS=(--wa "$WA" --msg "$m" "$QR" --fg "$C1" --dots)
    [[ -n "$LOGO" && "${try#*|}" == logo ]] && QARGS+=(--logo "$LOGO")
    if "$PY" "$HERE/qr_brand.py" "${QARGS[@]}" > "$OUT/.qr.log" 2>&1; then ok=1; break; fi
    echo "  الباركود ما ينقرا صغير بالرسالة «$m»، أجرب أخف..."
  done
  rm -f "$OUT/.qr.log"
  [[ -n "$ok" ]] && echo "  الباركود ينقرا ✓ (الرسالة: «$m»)" || { echo "  الباركود ما زبط، بنكمل بلاه"; QR=""; }
fi

# ٢. المنيو (بوست + ستوري + A4)
echo "٢/٣ المنيو..."
NOTE="$EVENT"; [[ -n "$BOOTH" ]] && NOTE="$NOTE · $BOOTH"
MARGS=("$CSV" -o "$OUT/menu" --name "$NAME" --title "منيو المعرض" --color "$C1" --accent "$C2" --bg "$BG" --note "$NOTE")
[[ -n "$LOGO" ]] && MARGS+=(--logo "$LOGO")
[[ -n "$QR" ]] && MARGS+=(--qr "$QR")
node "$HERE/price_list.mjs" "${MARGS[@]}" | tail -2

# ٣. «لقونا في المعرض» بوست وستوري
echo "٣/٣ لقونا في المعرض..."
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
q() { local s="${1//\"/\"\"}"; printf '"%s"' "$s"; }
{ echo "shop,event,booth,dates,place,logo,qr,color,accent,bg"
  echo "$(q "$NAME"),$(q "$EVENT"),$(q "$BOOTH"),$(q "$DATES"),$(q "$PLACE"),$(q "${LOGO:+file://$LOGO}"),$(q "${QR:+file://$QR}"),$C1,$C2,$BG"
} > "$TMP/v.csv"
TPL="$HERE/cards_templates/expo_visit.html"
node "$HERE/batch_cards.mjs" "$TPL" "$TMP/v.csv" -o "$TMP/post" >/dev/null
node "$HERE/batch_cards.mjs" "$TPL" "$TMP/v.csv" -o "$TMP/story" --size 1080x1920 >/dev/null
mv "$TMP"/post/01_*.png "$OUT/visit_post.png"; mv "$TMP"/story/01_*.png "$OUT/visit_story.png"

# صورة مراجعة وحدة: كل القطع جنب بعض بنفس الطول
SH=()
for f in "$OUT/visit_post.png" "$OUT/visit_story.png" "$OUT"/menu/menu_post.png "$OUT"/menu/menu_story.png "$OUT"/menu/menu_a4.png; do
  [[ -f "$f" ]] && SH+=(-i "$f")
done
N=$(( ${#SH[@]} / 2 ))
FC=""; for ((i=0;i<N;i++)); do FC+="[$i:v]scale=-2:640,pad=iw+20:660:10:10:white[v$i];"; done
for ((i=0;i<N;i++)); do FC+="[v$i]"; done
ffmpeg -v error -y "${SH[@]}" -filter_complex "${FC}hstack=inputs=$N" "$OUT/_kit_sheet.jpg"

echo "تم في $((SECONDS-T0)) ثانية: $OUT"
ls -1 "$OUT" "$OUT/menu" | sed 's/^/  /'
