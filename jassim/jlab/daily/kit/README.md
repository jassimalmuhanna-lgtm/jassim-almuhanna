# عدة إنتاج حلقة «بثانية وحدة»
1. الصوت: عدل النص في `tts.py` (خل بدايته `Say excitedly and fast:` بسطر واحد) وشغل:
   `python3 tts.py gemini-3.8-flash-tts Puck vo.wav`
   تأكد بالتفريغ (Gemini Flash) إنه ما قرأ التعليمات الإنجليزية. إذا قرأها، قص أول جزء بـffmpeg.
   خذ أوقات الجمل من `ffmpeg -af silencedetect=n=-35dB:d=0.15`.
2. الفيديو: انسخ `reel-template.html` لـ`index.html` وعدل المشاهد والأوقات (١٠٨٠×١٩٢٠). الصور من `../../character/pose1-4.jpg`.
   شيك فريمات: `node render.js $PWD 30,200,400` → `frames/chk_*.jpg`.
   كامل: `N=<ثواني×30> node render.js $PWD`.
3. الدمج: ffmpeg فريمات + الصوت (تأخير 300ms) + `beat.wav` (sidechain) → `reel.mp4` (H.264, yuv420p).
4. الكاروسيل: `carousel-template.html?n=1..3` و`node shot.js $PWD` (١٠٨٠×١٣٥٠).
