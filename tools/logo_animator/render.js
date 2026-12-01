// usage: node render.js <jobs.json>
// jobs.json: [{style,w,h,dur,fps,color,theme,name,logo(dataURL),outDir,only?:[times]}]
// يرسم فريمات stage.html واحد واحد (حسب الوقت) ويحفظها JPG.
const path = require('path'), fs = require('fs');
let chromium;
for (const p of ['/opt/node-tools/node_modules/playwright', 'playwright']) { try { ({ chromium } = require(p)); break; } catch (e) {} }
if (!chromium) { console.error('playwright مو موجود'); process.exit(1); }
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const exe = ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find(f => fs.existsSync(f));
  const b = await chromium.launch({ executablePath: exe,
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files', '--ignore-gpu-blocklist'] });
  for (const j of jobs) {
    const p = await b.newPage({ viewport: { width: j.w, height: j.h } });
    p.on('pageerror', e => console.error('PAGE ERR', e.message));
    await p.goto('file://' + path.join(__dirname, 'stage.html'));
    await p.evaluate(cfg => window.setup(cfg), j);
    fs.mkdirSync(j.outDir, { recursive: true });
    const n = Math.round(j.dur * j.fps);
    const times = j.only || [...Array(n).keys()].map(i => i / j.fps);
    for (let i = 0; i < times.length; i++) {
      const url = await p.evaluate(t => { window.frame(t); return window.grab(0.93); }, times[i]);
      fs.writeFileSync(path.join(j.outDir, `f${String(i).padStart(4, '0')}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
    }
    await p.close();
    console.log('done', j.style, `${j.w}x${j.h}`, times.length);
  }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
