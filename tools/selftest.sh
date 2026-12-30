#!/usr/bin/env bash
# selftest.sh: فحص سريع إن أدوات الفريق كلها شغالة (بعينات صغيرة مولدة بالكود)، قبل لا نوعد زبون بشي.
# مجاني وعلى الجهاز، بلا نت ولا مفتاح. يطلع ✓ أو ✗ لكل أداة والوقت، وسجل الغلط في مجلد الفحص.
# ~دقيقة. يوفر رصيد Claude: بدل ما نكتشف الخراب وسط شغل زبون ونصلحه هناك.
#
# الاستخدام: tools/selftest.sh [مجلد]      (الافتراضي مجلد مؤقت ينمسح إذا كل شي نجح)
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
W="${1:-$(mktemp -d)}"; mkdir -p "$W"; W="$(cd "$W" && pwd)"
cd "$W"
PASS=0; FAIL=0; FAILED=()
QPY="$HOME/.cache/qr-venv/bin/python"; [[ -x "$QPY" ]] || QPY=python3

t() {  # t "الاسم" أمر...
  local name="$1"; shift; local s=$SECONDS
  if "$@" > "$W/log_${name}.txt" 2>&1; then
    printf '  ✓ %-22s %3ss\n' "$name" $((SECONDS-s)); PASS=$((PASS+1))
  else
    printf '  ✗ %-22s %3ss  (السجل: %s)\n' "$name" $((SECONDS-s)) "$W/log_${name}.txt"; FAIL=$((FAIL+1)); FAILED+=("$name")
  fi
}
need() { for f in "$@"; do [[ -s "$f" ]] || { echo "ناقص: $f"; return 1; }; done; }

echo "تجهيز العينات..."
python3 - <<'E'
from PIL import Image, ImageDraw
cols = ['#c8813b', '#2E6FD8', '#9b4a2f', '#5bbf8a']
for i, c in enumerate(cols):
    im = Image.new('RGB', (900, 1200) if i % 2 else (1400, 900), '#fff9f2')
    d = ImageDraw.Draw(im); d.ellipse((150, 150, im.width - 150, im.height - 150), fill=c); im.save(f'img{i}.jpg')
Image.new('RGB', (3000, 900), '#BFE3E0').save('wide.jpg')
lg = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); ImageDraw.Draw(lg).ellipse((20, 20, 380, 380), fill='#0A1633'); lg.save('logo.png')
E
printf 'name,class,school,teacher,date\nمريم أحمد,الثالث أ,مدرسة تجربة,أ. فاطمة,يناير ٢٠٢٧\n' > cert.csv
printf 'name,price,photo,desc\nكيكة,3.500 د.ب,img0.jpg,تجربة\nمعمول,2,img1.jpg,\n' > menu.csv
ffmpeg -v error -y -f lavfi -i "testsrc2=s=1080x1920:d=1.5:r=30" -f lavfi -i "sine=f=440:d=1.5" -shortest -c:v libx264 -pix_fmt yuv420p -c:a aac a.mp4
ffmpeg -v error -y -f lavfi -i "smptebars=s=1080x1920:d=1.5:r=30" -f lavfi -i "sine=f=660:d=1.5" -shortest -c:v libx264 -pix_fmt yuv420p -c:a aac b.mp4

echo "الفحص:"
t sfx_gen        bash -c "python3 '$HERE/sfx_gen.py' --all sfx && ls sfx/*.wav >/dev/null"
t transitions    bash -c "python3 '$HERE/transitions.py' a.mp4 b.mp4 -o tr.mp4 --type whip --sfx && test -s tr.mp4"
t loudnorm       bash -c "'$HERE/loudnorm.sh' tr.mp4 tr_ln.mp4 && test -s tr_ln.mp4"
t qa_check       python3 "$HERE/qa_check.py" tr.mp4
t qr_brand       "$QPY" "$HERE/qr_brand.py" --wa 97300000000 --msg "هلا، أبي أطلب" qr.png --logo logo.png --dots
t print_ready    bash -c "python3 '$HERE/print_ready.py' img0.jpg --size a6 -o pr.pdf && test -s pr.pdf"
t carousel_split bash -c "python3 '$HERE/carousel_split.py' wide.jpg -o car && ls car | grep -q ."
t web_images     bash -c "python3 '$HERE/web_images.py' img0.jpg -o web && ls web | grep -q webp"
t batch_cards    bash -c "node '$HERE/batch_cards.mjs' '$HERE/cards_templates/certificate_term_end.html' cert.csv -o cards --pdf && ls cards/*.pdf >/dev/null"
t price_list     bash -c "node '$HERE/price_list.mjs' menu.csv -o menu --name تجربة && test -s menu/menu_post.png"
t imsakiya       bash -c "node '$HERE/imsakiya.mjs' -o ims --name تجربة && ls ims | grep -q png"
t expo_kit       bash -c "'$HERE/expo_kit.sh' menu.csv -o expo --name تجربة --wa 97300000000 && test -s expo/visit_story.png"
t greeting_video bash -c "node '$HERE/greeting_video.mjs' '$HERE/cards_templates/teacher_thanks_video.html' --one 'name=أ. فاطمة' 'from=مريم' -o greet && ls greet/*.mp4 >/dev/null"
t sfx_kit        bash -c "python3 '$HERE/sfx_kit.py' install && python3 '$HERE/sfx_kit.py' add a.mp4 -o kit.mp4 --at 0.3=بوب --at 1=ووش && test -s kit.mp4"
t slideshow      bash -c "python3 '$HERE/slideshow.py' img0.jpg img1.jpg -o ss.mp4 --per 1.5 --title تجربة && test -s ss.mp4"

echo "النتيجة: $PASS نجحت، $FAIL خربت."
if (( FAIL )); then echo "الخربانة: ${FAILED[*]} ← شوفوا السجل في $W"; exit 1; fi
[[ -z "${1:-}" ]] && rm -rf "$W"
exit 0
