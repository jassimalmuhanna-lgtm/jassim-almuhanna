// usage: node render.js out.png '{"triRY":0.5,...}'
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const path = require('path');
(async () => {
  const [out, cfg = '{}'] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1080 } });
  p.on('console', m => console.log('console:', m.text())); p.on('pageerror', e => console.log('err:', e.message));
  await p.goto('file://' + path.join(__dirname, 'scene.html') + '#' + encodeURIComponent(cfg));
  await p.waitForFunction('window.DONE === true', null, { timeout: 120000 });
  console.log('title', await p.title());
  await p.screenshot({ path: out, omitBackground: true, clip: { x: 0, y: 0, width: 1080, height: 1080 } });
  await b.close();
})();
