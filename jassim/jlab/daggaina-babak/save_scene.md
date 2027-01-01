إذا تغيّر المشهد (`engine.js`): `node render.js base --samples 10 --workers 4`، وبعدها نجمع الفريمات في `scene.mp4`:
`ffmpeg -framerate 30 -i base/%05d.jpg -c:v libx264rgb -crf 21 -preset slow scene.mp4`
ونجمع ملفات `base/*.json` في `scene.json` تحت `track` (عنصر لكل فريم، و null للفريم اللي ما فيه لوحة).
