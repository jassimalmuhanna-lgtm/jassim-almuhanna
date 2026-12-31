cd "$(dirname "$0")"; mkdir -p seg; rm -f seg/*
for i in 0 1 2 3 4 5; do a=$((i*166)); node render.js seg $a $((a+166)) seg/$i.mp4 & done; python3 mix.py & wait
for i in 0 1 2 3 4 5; do echo "file $i.mp4"; done > seg/l.txt
ffmpeg -v error -y -f concat -i seg/l.txt -i mix.wav -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -movflags +faststart -shortest out.mp4
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv out.mp4; ls -la out.mp4
