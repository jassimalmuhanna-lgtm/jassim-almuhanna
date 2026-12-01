// usage: node render_frames.js <short|long> <outDir> <fps> [onlyTimesCSV]
// renders scene_anim.html frame by frame (time-driven, deterministic) to PNGs
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [tl, out, fpsS, only] = process.argv.slice(2); const fps = +fpsS || 30;
  const DUR = { short: 3.0, long: 6.0 }[tl];
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1080 } });
  const cfg = JSON.parse(fs.readFileSync(path.join(__dirname, '../../3d/_build/configs_final.json'), 'utf8'))['jlab-3d-final-b'];
  cfg.tl = tl;
  await p.goto('file://' + path.join(__dirname, 'scene_anim.html') + '#' + encodeURIComponent(JSON.stringify(cfg)));
  await p.waitForFunction('window.DONE === true', null, { timeout: 120000 });
  const title = await p.title(); if (title.startsWith('ERR')) { console.log(title); process.exit(1); }
  const times = only ? only.split(',').map(Number) : [...Array(Math.round(DUR * fps)).keys()].map(i => i / fps);
  let i = 0; const t0 = Date.now();
  for (const t of times) {
    await p.evaluate(tt => window.frame(tt), t);
    const name = only ? `t${t.toFixed(2)}.png` : `f${String(i).padStart(4, '0')}.png`;
    await p.screenshot({ path: path.join(out, name), clip: { x: 0, y: 0, width: 1080, height: 1080 } });
    if (++i % 30 === 0) console.log(i, 'frames', ((Date.now() - t0) / i / 1000).toFixed(2), 's/frame');
  }
  await b.close(); console.log('done', i);
})();
