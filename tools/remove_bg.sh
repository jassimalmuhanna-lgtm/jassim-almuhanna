#!/usr/bin/env bash
# يشيل خلفية صورة أو مجلد صور بأداة rembg (مجانية، على الجهاز، بدون مفتاح).
# الاستخدام:
#   tools/remove_bg.sh input.jpg output.png
#   tools/remove_bg.sh input_folder/ output_folder/
# الموديل: isnet-general-use (مو bria، لأن bria يبي ترخيص مدفوع للتجاري).
# rembg ينثبت أول مرة في ~/.cache/rembg-venv (مو داخل المشروع).
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "الاستخدام: $0 <صورة أو مجلد> <ملف أو مجلد الطلع>" >&2
  exit 1
fi

IN="$1"
OUT="$2"
MODEL="${REMBG_MODEL:-isnet-general-use}"
VENV="${HOME}/.cache/rembg-venv"

if [ ! -x "${VENV}/bin/rembg" ]; then
  echo "أول مرة: أثبّت rembg في ${VENV} ..." >&2
  python3 -m venv "${VENV}"
  "${VENV}/bin/pip" install --quiet --upgrade pip
  "${VENV}/bin/pip" install --quiet "rembg[cpu,cli]"
fi

if [ -d "${IN}" ]; then
  mkdir -p "${OUT}"
  "${VENV}/bin/rembg" p -m "${MODEL}" "${IN}" "${OUT}"
else
  mkdir -p "$(dirname "${OUT}")"
  "${VENV}/bin/rembg" i -m "${MODEL}" "${IN}" "${OUT}"
fi

echo "خلصت: ${OUT}" >&2
