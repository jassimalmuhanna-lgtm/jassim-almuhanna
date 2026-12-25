// node render.mjs [preview t1,t2,...]  -> frames to out/frames (30fps) or preview jpgs
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
const HERE = __dirname;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
await p.goto('file://' + HERE + '/index.html'); await p.evaluate(() => document.fonts.ready);
await p.waitForFunction(() => [...document.images].every(i => i.complete));
const out = path.join(HERE, 'out'); fs.mkdirSync(out + '/frames', { recursive: true });
if (process.argv[2] === 'preview') {
  for (const t of process.argv[3].split(',').map(Number)) { await p.evaluate(t => render(t), t); await p.screenshot({ path: `${out}/pv_${t}.jpg`, type: 'jpeg', quality: 80 }); }
} else {
  const dur = await p.evaluate(() => DUR), n = Math.round(dur * 30);
  for (let i = 0; i < n; i++) { await p.evaluate(t => render(t), i / 30); await p.screenshot({ path: `${out}/frames/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92 }); }
  console.log('frames', n);
}
await b.close();
})();
