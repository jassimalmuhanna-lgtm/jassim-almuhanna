#!/usr/bin/env bash
# JLab ipad-tea: plate -> coin renders -> composite -> audio -> MP4 (1080x1920, 30fps, -14 LUFS)
# usage: bash build.sh <tmp_dir>      (frames/coins/intro go to the tmp dir)
set -euo pipefail
cd "$(dirname "$0")"; TMP=${1:?tmp dir}
mkdir -p "$TMP/intro" "$TMP/coin" "$TMP/frames" "$TMP/ui"
python3 prep.py
python3 timeline.py
[ "$(ls "$TMP/intro" | wc -l)" -gt 0 ] || ffmpeg -v error -i ../../../brand/jlab-intro-3s.mp4 "$TMP/intro/i%03d.png"
node render_coin.js "$TMP/coin"
node render_ui.js "$TMP/ui" 196
python3 compose.py "$TMP/coin" "$TMP/intro" "$TMP/ui" "$TMP/frames"
[ -f audio/jlab_charon.wav ] || python3 tts_charon.py
python3 gen_audio.py audio/mix_raw.wav
J=$(ffmpeg -hide_banner -nostats -i audio/mix_raw.wav -af loudnorm=I=-14:TP=-3:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g() { echo "$J" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -v error -i audio/mix_raw.wav -af "loudnorm=I=-14:TP=-3:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" audio/mix.wav
ffmpeg -y -v error -framerate 30 -i "$TMP/frames/f%04d.png" -i audio/mix.wav -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
  -movflags +faststart -c:a aac -b:a 192k -shortest ../jlab-ipad-tea-v2.mp4
ls -la ../jlab-ipad-tea-v2.mp4
