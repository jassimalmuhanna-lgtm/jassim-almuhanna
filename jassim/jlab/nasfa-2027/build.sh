#!/bin/bash
# bash build.sh مجلد_الفريمات الناتج.mp4   (بعد: node render.js مجلد_الفريمات --samples 10 --workers 4)
set -e; cd "$(dirname "$0")"; F=$1; O=$2; L=../brand/jlab-logo-anim-3s.mp4; D=$(python3 -c "import json;print(json.load(open('$F/info.json'))['total'])")
python3 sfx.py "$F/info.json" "$F/a.wav"
ffmpeg -v error -y -framerate 30 -i "$F/%05d.jpg" -i $L -i "$F/a.wav" -filter_complex "
[0:v]format=yuv420p,setsar=1,settb=1/30[a];[1:v]fps=30,pad=1080:1920:0:380:0x020203,drawtext=fontfile=fonts/BalooBhaijaan2.ttf:text='@jlab.bh':fontsize=76:fontcolor=0xFFF4DC:x=(w-text_w)/2:y=1500:alpha='min(1,max(0,(t-.9)*4))',format=yuv420p,setsar=1,settb=1/30[l];
[a][l]xfade=transition=circleclose:duration=0.3:offset=$(python3 -c "print(round(718/30-.3,3))")[v];
[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=$(python3 -c "print(int((718/30-.3)*1000))"):all=1[la];[2:a][la]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=192000,alimiter=limit=0.58:attack=2:release=60:level=0,aresample=48000[au]" \
 -map '[v]' -map '[au]' -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -movflags +faststart "$O"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$O"
