// usage: node render_coin.js <outDir> [frameIdxCSV]  -> coin_####.png (RGBA, 1080x1920) for frames that show the coin
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [out, only] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const F = JSON.parse(fs.readFileSync(path.join(__dirname, 'frames.json'), 'utf8')).frames;
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'coin.html'));
  await p.waitForFunction('window.READY === true', null, { timeout: 120000 });
  const title = await p.title(); if (title.startsWith('ERR')) { console.log(title); process.exit(1); }
  const set = only ? new Set(only.split(',').map(Number)) : null;
  let n = 0;
  for (const f of F) {
    if (!f.coin.length || (set && !set.has(f.i))) continue;
    await p.evaluate(s => window.renderCoin(s), f.coin);
    await p.locator('#acc').screenshot({ path: path.join(out, `coin_${String(f.i).padStart(4, '0')}.png`), omitBackground: true });
    if (++n % 30 === 0) console.log(n);
  }
  await b.close(); console.log('coins', n);
})();
