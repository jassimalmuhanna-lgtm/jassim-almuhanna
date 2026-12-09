#!/usr/bin/env bash
# fonts_ar.sh: ينزل باقة خطوط عربية مجانية (رخصة OFL، تجاري مسموح) من Google Fonts
# ويطلع صورة معاينة فيها كل خط بجملة عربية، عشان نختار خط البطاقات والبوسترات بسرعة.
# بلا مفتاح ولا حساب. المصدر: raw.githubusercontent.com/google/fonts
# الاستخدام:
#   tools/fonts_ar.sh                 # ينزل الكل في jassim/jlab/fonts/ ويطلع _preview.png
#   tools/fonts_ar.sh مجلد/ "نص المعاينة"
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$ROOT/jassim/jlab/fonts}"
TEXT="${2:-حياكم الله في حفل تخرج روضة الأمل ١٤٤٨}"
BASE="https://raw.githubusercontent.com/google/fonts/main/ofl"
mkdir -p "$OUT"

# الاستخدام المقترح | المجلد | الملفات
FONTS=(
"عرس ودعوات رسمية|arefruqaa|ArefRuqaa-Regular.ttf ArefRuqaa-Bold.ttf"
"عرس بحبر ملون|arefruqaaink|ArefRuqaaInk-Regular.ttf"
"رسمي ونصوص طويلة|amiri|Amiri-Regular.ttf Amiri-Bold.ttf"
"خط ثلث فخم|qahiri|Qahiri-Regular.ttf"
"رمضان والعيد|reemkufi|ReemKufi[wght].ttf"
"عناوين عريضة|lalezar|Lalezar-Regular.ttf"
"عناوين يدوية|rakkas|Rakkas-Regular.ttf"
"زخرفي للمناسبات|vibes|Vibes-Regular.ttf"
"حبر ملون للمناسبات|blakaink|BlakaInk-Regular.ttf"
"أطفال وروضات|marhey|Marhey[wght].ttf"
"أطفال وروضات|lemonada|Lemonada[wght].ttf"
"أطفال ومدارس|playpensansarabic|PlaypenSansArabic[wght].ttf"
"عصري للمحلات|tajawal|Tajawal-Regular.ttf Tajawal-Bold.ttf"
"عصري للمحلات|cairo|Cairo[slnt,wght].ttf"
"عصري للمحلات|almarai|Almarai-Bold.ttf"
"أنيق للمطاعم|elmessiri|ElMessiri[wght].ttf"
"رياضة وحماس|changa|Changa[wght].ttf"
"كوفي حديث|kufam|Kufam[wght].ttf"
"نصوص المدرسة|readexpro|ReadexPro[HEXP,wght].ttf"
"نسخ واضح|notonaskharabic|NotoNaskhArabic[wght].ttf"
)

enc() { python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$1"; }
LIST="$OUT/_list.tsv"; : > "$LIST"
for row in "${FONTS[@]}"; do
  IFS='|' read -r use dir files <<<"$row"
  mkdir -p "$OUT/$dir"
  [ -s "$OUT/$dir/OFL.txt" ] || curl -sfL --max-time 60 "$BASE/$dir/OFL.txt" -o "$OUT/$dir/OFL.txt" || echo "ما نزلت رخصة $dir"
  for f in $files; do
    if [ ! -s "$OUT/$dir/$f" ]; then
      curl -sfL --max-time 120 "$BASE/$dir/$(enc "$f")" -o "$OUT/$dir/$f" || { echo "فشل: $dir/$f"; continue; }
    fi
    printf '%s\t%s\n' "$use" "$OUT/$dir/$f" >> "$LIST"
  done
done
echo "نزلت $(wc -l < "$LIST") ملف خط في $OUT"

python3 - "$LIST" "$OUT/_preview.png" "$TEXT" <<'PY'
import sys, os
from PIL import Image, ImageDraw, ImageFont, features
lst, out, text = sys.argv[1], sys.argv[2], sys.argv[3]
rows = [l.rstrip("\n").split("\t") for l in open(lst, encoding="utf-8") if l.strip()]
W, H = 1400, 110
img = Image.new("RGB", (W, H * len(rows) + 20), "#FFFFFF")
d = ImageDraw.Draw(img)
eng = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC
lab = ImageFont.truetype(rows[0][1], 22, layout_engine=eng)
for i, (use, path) in enumerate(rows):
    y = 10 + i * H
    if i % 2: d.rectangle([0, y, W, y + H], fill="#F4F6FA")
    f = ImageFont.truetype(path, 52, layout_engine=eng)
    d.text((W - 30, y + 50), text, font=f, fill="#0A1633", anchor="rm", direction="rtl")
    name = os.path.basename(path).rsplit(".", 1)[0]
    d.text((30, y + 30), name, font=ImageFont.truetype(rows[0][1], 20), fill="#FF7A1A")
    d.text((30, y + 70), use, font=lab, fill="#555", direction="rtl")
img.save(out)
print("المعاينة:", out)
PY
