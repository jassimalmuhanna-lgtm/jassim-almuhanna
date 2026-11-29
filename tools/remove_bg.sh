#!/usr/bin/env bash
# يشيل خلفية صورة أو مجلد صور بأداة rembg (مجانية، على الجهاز، بدون مفتاح).
# الاستخدام:
#   tools/remove_bg.sh input.jpg output.png [الموديل] [--clean]
#   tools/remove_bg.sh input_folder/ output_folder/ [الموديل] [--clean]
# الموديل الافتراضي: birefnet-hrsod (أنظف واحد في تجربتنا ٢٩ نوفمبر ٢٠٢٦، رخصة MIT).
# موديلات ثانية مجانية: birefnet-general (أسرع)، birefnet-massive، isnet-general-use (الأسرع بس أضعف).
# ممنوع bria-rmbg: يبي ترخيص مدفوع للتجاري.
# --clean: بعد التفريغ يشغل tools/clean_edges.py (يشيل لون الخلفية من الحافة وينعمها).
# rembg ينثبت أول مرة في ~/.cache/rembg-venv (مو داخل المشروع).
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "الاستخدام: $0 <صورة أو مجلد> <ملف أو مجلد الطلع> [الموديل] [--clean]" >&2
  exit 1
fi

IN="$1"
OUT="$2"
shift 2
MODEL="${REMBG_MODEL:-birefnet-hrsod}"
CLEAN=0
for arg in "$@"; do
  case "$arg" in
    --clean) CLEAN=1 ;;
    *) MODEL="$arg" ;;
  esac
done

if [ "${MODEL}" = "bria-rmbg" ]; then
  echo "bria-rmbg ممنوع (ترخيص تجاري مدفوع). استخدم birefnet-hrsod." >&2
  exit 1
fi

VENV="${HOME}/.cache/rembg-venv"
HERE="$(cd "$(dirname "$0")" && pwd)"

if [ ! -x "${VENV}/bin/rembg" ]; then
  echo "أول مرة: أثبّت rembg في ${VENV} ..." >&2
  python3 -m venv "${VENV}"
  "${VENV}/bin/pip" install --quiet --upgrade pip
  "${VENV}/bin/pip" install --quiet "rembg[cpu,cli]"
fi

one() {  # صورة وحدة: نفرغها وبعدين ننظفها إذا مطلوب
  "${VENV}/bin/rembg" i -m "${MODEL}" "$1" "$2"
  if [ "${CLEAN}" = 1 ]; then
    "${VENV}/bin/python" "${HERE}/clean_edges.py" "$2" "$2"
  fi
}

if [ -d "${IN}" ]; then
  mkdir -p "${OUT}"
  # صورة صورة (مو rembg p) لأن موديلات birefnet تاكل ذاكرة وتطيح لو مشت على مجلد كامل
  shopt -s nullglob nocaseglob
  for f in "${IN%/}"/*.{png,jpg,jpeg,webp}; do
    name="$(basename "${f%.*}")"
    one "$f" "${OUT%/}/${name}.png"
    echo "تم: ${name}" >&2
  done
else
  mkdir -p "$(dirname "${OUT}")"
  one "${IN}" "${OUT}"
fi

echo "خلصت (${MODEL}): ${OUT}" >&2
