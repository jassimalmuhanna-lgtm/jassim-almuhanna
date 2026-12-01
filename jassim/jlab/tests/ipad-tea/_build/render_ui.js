// usage: node render_ui.js <outDir> <nFrames>  -> ui_####.png (1250x1000) for frames 0..n-1 (t = i/30)
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [out, n] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1250, height: 1000 } });
  await p.goto('file://' + path.join(__dirname, 'ui.html'));
  await p.waitForFunction('window.READY === true'); await p.waitForTimeout(400);
  for (let i = 0; i < +n; i++) {
    await p.evaluate(t => window.setT(t), i / 30);
    await p.screenshot({ path: path.join(out, `ui_${String(i).padStart(4, '0')}.png`) });
  }
  await b.close(); console.log('ui', n);
})();
