#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
SFX=../../../jlab/tools-scout/sfx
ffmpeg -v error -y -i ../voice/bukhalaf.wav -af atempo=1.4 bk.wav
d1=2.6; d2=5.4; d3=3.5; d4=3.3; d5=4.0
mk(){ # img dur overlay out zoomend
  fr=$(python3 -c "print(int($2*30))")
  ffmpeg -v error -y -loop 1 -i ../scenes/$1 -i $3 -filter_complex "[0]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+($5-1)*on/$fr':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=$fr:s=1080x1920:fps=30[v];[v][1]overlay=0:0,format=yuv420p" -frames:v $fr -r 30 $4
}
mk s1.jpg $d1 ov1.png c1.mp4 1.08
tk(){ ffmpeg -v error -y -i ../talk/$1 -i $2 -filter_complex "[0]scale=1080:1920,fps=30[v];[v][1]overlay=0:0,format=yuv420p" -an -r 30 $3; }
tk t2.mp4 ov2.png c2.mp4
tk t3.mp4 ov3.png c3.mp4
tk t4.mp4 ov4.png c4.mp4
tk t5.mp4 ov5.png c5.mp4
ffmpeg -v error -y -f lavfi -i color=c=0x0A1633:s=1080x1920:d=3 -i ../../../jlab/brand/jlab-intro-3s.mp4 -i ov6.png -filter_complex "[0][1]overlay=0:300[a];[a][2]overlay=0:0,format=yuv420p" -t 3 -r 30 c6.mp4
printf "file c%d.mp4\n" 1 2 3 4 5 6 > list.txt
ffmpeg -v error -y -f concat -i list.txt -c copy video.mp4
# الصوت
t2=$d1; t3=$(python3 -c "print($d1+$d2)"); t4=$(python3 -c "print($d1+$d2+$d3)"); t5=$(python3 -c "print($d1+$d2+$d3+$d4)"); t6=$(python3 -c "print($d1+$d2+$d3+$d4+$d5)")
ms(){ python3 -c "print(int(($1)*1000))"; }
ffmpeg -v error -y -i video.mp4 -i $SFX/pop.wav -i bk.wav -i ../voice/alzatni.wav -i ../voice/khokha.wav -i ../voice/ahmed.wav -i $SFX/whoosh-short.wav -i $SFX/whoosh-short.wav -i $SFX/whoosh-short.wav -i $SFX/impact.wav -i ../../../jlab/brand/jlab-intro-3s.mp4 -filter_complex "\
[1]adelay=300|300,volume=0.6[p];\
[2]adelay=$(ms $t2+0.15)|$(ms $t2+0.15),volume=1.3[a2];\
[3]adelay=$(ms $t3+0.15)|$(ms $t3+0.15)[a3];\
[4]adelay=$(ms $t4+0.15)|$(ms $t4+0.15)[a4];\
[5]adelay=$(ms $t5+0.15)|$(ms $t5+0.15)[a5];\
[6]adelay=$(ms $t2-0.1)|$(ms $t2-0.1),volume=0.5[w1];\
[7]adelay=$(ms $t3-0.1)|$(ms $t3-0.1),volume=0.5[w2];\
[8]adelay=$(ms $t4-0.1)|$(ms $t4-0.1),volume=0.5[w3];\
[9]adelay=$(ms $t5)|$(ms $t5),volume=0.6[im];\
[10:a]adelay=$(ms $t6)|$(ms $t6)[lg];\
[p][a2][a3][a4][a5][w1][w2][w3][im][lg]amix=inputs=10:normalize=0,alimiter=limit=0.95[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest ../team-breakfast.mp4
