#!/usr/bin/env bash
# يضبط علو صوت الفيديو أو الصوت على -14 LUFS (مقياس انستا وتيك توك) والذروة -1 dBTP، بمرحلتين عشان يطلع مضبوط.
# ffmpeg بس (فلتر loudnorm)، مجاني وبلا تثبيت. الفيديو ينسخ كما هو بدون إعادة ترميز.
# نستخدمه لما qa_check.py يقول "الصوت واطي" أو "عالي".
# الاستخدام:
#   tools/loudnorm.sh فيديو.mp4 طلع.mp4          (الافتراضي -14)
#   tools/loudnorm.sh فويس.wav طلع.wav -16        (رقم ثاني إذا تبي)
set -euo pipefail
IN="${1:?اكتب اسم الملف}"; OUT="${2:?اكتب اسم الطالع}"; I="${3:--14}"
TP=-1.0; LRA=11
J=$(ffmpeg -hide_banner -nostats -i "$IN" -vn -af "loudnorm=I=$I:TP=$TP:LRA=$LRA:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
get(){ echo "$J" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
MI=$(get input_i); MTP=$(get input_tp); MLRA=$(get input_lra); MTH=$(get input_thresh); OFF=$(get target_offset)
[ -n "$MI" ] || { echo "ما قدرت أقيس الصوت (الملف فيه صوت؟)"; exit 1; }
echo "قبل: $MI LUFS، الذروة $MTP dBTP"
AF="loudnorm=I=$I:TP=$TP:LRA=$LRA:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTH:offset=$OFF:linear=true"
case "${OUT,,}" in
  *.wav) ffmpeg -v error -y -i "$IN" -af "$AF" -ar 48000 "$OUT" ;;
  *.mp3) ffmpeg -v error -y -i "$IN" -af "$AF" -ar 48000 -b:a 192k "$OUT" ;;
  *)     ffmpeg -v error -y -i "$IN" -map 0:v? -map 0:a -c:v copy -af "$AF" -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$OUT" ;;
esac
A=$(ffmpeg -hide_banner -nostats -i "$OUT" -vn -af "loudnorm=I=$I:print_format=json" -f null - 2>&1 | grep '"input_i"' | sed 's/.*: "\(.*\)".*/\1/')
echo "بعد: $A LUFS ← $OUT"
