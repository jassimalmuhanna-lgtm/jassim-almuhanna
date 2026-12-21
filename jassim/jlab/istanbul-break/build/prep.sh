#!/bin/bash
# Prepare every shot as 1080x1920 30fps graded clip (no audio)
set -e
U=/root/.claude/uploads/de6f46bf-42c8-5b3b-a894-6f86f5ba50b3
O=/tmp/claude-0/s/409152755040/scratchpad/ist/seg; mkdir -p $O
COLD="eq=saturation=0.82:contrast=1.06,colorbalance=bs=0.06:bm=0.03:rh=0.02"
WARM="eq=saturation=1.08:contrast=1.04,colorbalance=rs=-0.03:bs=0.07:rh=0.06:gh=0.02:bh=-0.05,vignette=PI/5"
FIT="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
enc="-an -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -r 30"
f(){ ls $U/$1*; }

# A tea timelapse: 24s -> 3s, frame blend for motion trails
ffmpeg -v error -y -ss 10 -t 24 -i $(f b9fc4db6) -vf "$FIT,tmix=frames=6,setpts=PTS/8,fps=30,$COLD" -t 3.0 $enc $O/A.mp4
# B modern tram: 2x
ffmpeg -v error -y -ss 0.8 -t 4.2 -i $(f 4e83da6c) -vf "$FIT,setpts=PTS/2,fps=30,$COLD" -t 2.0 $enc $O/B.mp4
# C football crowd, stabilised
ffmpeg -v error -y -ss 2 -t 2.2 -i $(f 6c43fc1c) -vf "deshake,$FIT,$COLD" -t 2.0 $enc $O/C.mp4
# D Istiklal night tram: 1.0s live then frozen 0.6s
ffmpeg -v error -y -ss 2.5 -t 1.0 -i $(f 0d87c73f) -vf "$FIT,$COLD,tpad=stop_mode=clone:stop_duration=0.7" -t 1.6 $enc $O/D.mp4
# E cat photo: slow push toward the face
ffmpeg -v error -y -loop 1 -i $U/8ac59231-image.jpg -vf "scale=2160:-2,crop=2160:3840:0:(ih-3840)/2,zoompan=z='1+0.0022*on':x='iw*0.53-iw/zoom/2':y='ih*0.30-ih/zoom/2':d=1:s=1080x1920:fps=30,$WARM" -frames:v 78 $enc $O/E.mp4 2>/dev/null || \
ffmpeg -v error -y -loop 1 -i $U/8ac59231-image.jpg -vf "scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+0.0022*on':x='iw*0.53-iw/zoom/2':y='ih*0.30-ih/zoom/2':d=1:s=1080x1920:fps=30,$WARM" -frames:v 78 $enc $O/E.mp4
# F cafe cup: gentle drift in
ffmpeg -v error -y -ss 1 -t 2.1 -i $(f 46e844c2) -vf "scale=2160:3840,zoompan=z='1.02+0.0012*on':x='iw/2-iw/zoom/2':y='ih*0.55-ih/zoom/2':d=1:s=1080x1920:fps=30,$WARM" -frames:v 60 $enc $O/F.mp4
# G chocolate cheesecake: punch-in on the drip
ffmpeg -v error -y -ss 1 -t 2.1 -i $(f d46fe46c) -vf "scale=2160:3840,zoompan=z='1.05+0.004*on':x='iw*0.45-iw/zoom/2':y='ih*0.62-ih/zoom/2':d=1:s=1080x1920:fps=30,$WARM" -frames:v 60 $enc $O/G.mp4
# H pistachio cake in hand
ffmpeg -v error -y -ss 1.2 -t 2.2 -i $(f e657d8c0) -vf "$FIT,$WARM" -t 2.2 $enc $O/H.mp4
# I walking with the red cup
ffmpeg -v error -y -ss 3.2 -t 2.0 -i $(f 4061d119) -vf "$FIT,$WARM" -t 2.0 $enc $O/I.mp4
# J reflection in tram window, 0.65x with motion interpolation
ffmpeg -v error -y -ss 12.3 -t 1.8 -i $(f 4e83da6c) -vf "$FIT,minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1,setpts=PTS/0.65,fps=30,$WARM" -t 2.6 $enc $O/J.mp4
# K mother & child wide (4K), 0.85x
ffmpeg -v error -y -ss 0 -t 2.3 -i $(f 19a57f62) -vf "scale=1080:1920,minterpolate=fps=60:mi_mode=blend,setpts=PTS/0.85,fps=30,$WARM" -t 2.6 $enc $O/K.mp4
# L hands close-up from the 4K source, 0.8x, slow push
ffmpeg -v error -y -ss 0.9 -t 2.3 -i $(f 19a57f62) -vf "crop=1350:2400:200:1440,scale=1080:1920,minterpolate=fps=60:mi_mode=blend,setpts=PTS/0.8,fps=30,zoompan=z='1+0.0016*on':x='iw*0.40-iw/zoom/2':y='ih*0.66-ih/zoom/2':d=1:s=1080x1920:fps=30,$WARM" -t 2.8 $enc $O/L.mp4
for s in A B C D E F G H I J K L; do echo "$s $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $O/$s.mp4)"; done
