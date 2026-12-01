#!/usr/bin/env bash
# JLab logo motion: frames (Playwright + Three.js) + synthesized audio -> MP4 (1080x1080, 30fps, -14 LUFS)
# usage: bash build.sh [frames_dir_root]
set -euo pipefail
cd "$(dirname "$0")"
FR=${1:-/tmp/jlab_frames}
OUT=..
for V in short long; do
  NAME=$([ $V = short ] && echo jlab-logo-anim-3s || echo jlab-logo-anim-6s)
  [ -d "$FR/fr_$V" ] && [ "$(ls "$FR/fr_$V" | wc -l)" -gt 0 ] || node render_frames.js $V "$FR/fr_$V" 30
  python3 gen_audio.py $V audio/sfx_$V.wav
  # two-pass loudnorm to -14 LUFS / -1 dBTP
  J=$(ffmpeg -hide_banner -nostats -i audio/sfx_$V.wav -af loudnorm=I=-14:TP=-2.2:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
  g() { echo "$J" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
  ffmpeg -y -v error -i audio/sfx_$V.wav -af "loudnorm=I=-14:TP=-2.2:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" audio/mix_$V.wav
  ffmpeg -y -v error -framerate 30 -i "$FR/fr_$V/f%04d.png" -i audio/mix_$V.wav \
    -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k -shortest "$OUT/$NAME.mp4"
  echo "$OUT/$NAME.mp4"
done
