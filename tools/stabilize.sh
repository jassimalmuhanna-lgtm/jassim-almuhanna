#!/usr/bin/env bash
# stabilize.sh: يثبت فيديو الزبون المهزوز (تصوير جوال باليد) بمرحلتين بـ vidstab.
# ffmpeg بس، مجاني، بلا تثبيت ولا نت. الصوت ينسخ كما هو.
#
# الاستخدام: tools/stabilize.sh مهزوز.mp4 ثابت.mp4 [قوة]
#   القوة: خفيف | عادي (الافتراضي) | قوي
#   خفيف = يشيل الرجفة بس ويخلي حركة الكاميرا. قوي = شكل ترايبود تقريباً (يقص الأطراف أكثر).
# يطلع بعد: ثابت_compare.mp4 (قبل فوق وبعد تحت) عشان نشوف الفرق بسرعة. --no-compare يلغيه.
set -euo pipefail

in="${1:?الاستخدام: tools/stabilize.sh مهزوز.mp4 ثابت.mp4 [خفيف|عادي|قوي] [--no-compare]}"
out="${2:?ناقص اسم ملف الطلع}"
level="${3:-عادي}"
compare=1
for a in "$@"; do [[ "$a" == "--no-compare" ]] && compare=0; done
[[ "$level" == "--no-compare" ]] && level="عادي"

if ! grep -q vidstabdetect <<<"$(ffmpeg -hide_banner -filters 2>/dev/null)"; then
  echo "ffmpeg هذا ما فيه vidstab. استخدم فلتر deshake بداله." >&2
  exit 1
fi

case "$level" in
  خفيف|light)  shake=5; smooth=8;  zoom=0 ;;
  قوي|strong)  shake=10; smooth=45 ;;
  *)           shake=8; smooth=20 ;;
esac

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
trf="$tmp/t.trf"

echo "١/٢ يقيس الرجفة..."
ffmpeg -hide_banner -loglevel error -y -i "$in" \
  -vf "vidstabdetect=shakiness=${shake}:accuracy=15:result=${trf}" -f null -

echo "٢/٢ يثبت..."
# optzoom=1 يكبر شوي بس عشان ما تبين أطراف سودا، وunsharp يرجع الحدة بعد التكبير
ffmpeg -hide_banner -loglevel error -y -i "$in" \
  -vf "vidstabtransform=input=${trf}:smoothing=${smooth}:optzoom=1:zoomspeed=0.25:interpol=bicubic,unsharp=5:5:0.6:3:3:0.3" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart "$out"

echo "تمام: $out"

if [[ $compare == 1 ]]; then
  cmp="${out%.*}_compare.mp4"
  ffmpeg -hide_banner -loglevel error -y -i "$in" -i "$out" -filter_complex \
    "[0:v]scale=540:-2,drawtext=text='before':x=10:y=10:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.5[a];[1:v]scale=540:-2,drawtext=text='after':x=10:y=10:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.5[b];[a][b]vstack" \
    -an -c:v libx264 -preset veryfast -crf 26 "$cmp" 2>/dev/null \
  || ffmpeg -hide_banner -loglevel error -y -i "$in" -i "$out" -filter_complex \
    "[0:v]scale=540:-2[a];[1:v]scale=540:-2[b];[a][b]vstack" -an -c:v libx264 -preset veryfast -crf 26 "$cmp"
  echo "مقارنة: $cmp"
fi
