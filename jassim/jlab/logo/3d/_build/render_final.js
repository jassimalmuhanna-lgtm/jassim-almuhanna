// renders every config in configs_final.json to ../<name>.png, then builds ../compare-final.png
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs'), path = require('path');
const OUT = path.join(__dirname, '..') + '/';
(async () => {
  const cfgs = JSON.parse(fs.readFileSync(path.join(__dirname, 'configs_final.json'), 'utf8'));
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1080 } });
  for (const [name, cfg] of Object.entries(cfgs)) {
    await p.goto('file://' + path.join(__dirname, 'scene_final.html') + '?v=' + name + '#' + encodeURIComponent(JSON.stringify(cfg)));
    await p.waitForFunction('window.DONE === true', null, { timeout: 120000 });
    await p.screenshot({ path: OUT + name + '.png', omitBackground: true, clip: { x: 0, y: 0, width: 1080, height: 1080 } });
  }
  const names = Object.keys(cfgs);
  const uri = n => 'data:image/png;base64,' + fs.readFileSync(OUT + n + '.png').toString('base64');
  const big = names.map(n => `<div class="c"><img src="${uri(n)}" width="620" height="620"></div>`).join('');
  const sm = names.map(n => `<div class="c">${[100, 80, 40].map(z => `<img src="${uri(n)}" width="${z}" height="${z}" style="margin:0 14px">`).join('')}</div>`).join('');
  const lab = names.map(n => `<div class="c l">${n.replace('jlab-3d-', '')}</div>`).join('');
  await p.setViewportSize({ width: 1400, height: 880 });
  await p.setContent(`<html><body style="margin:0;background:#E9E6E1">
  <style>.r{display:flex;justify-content:space-around;align-items:center;padding:20px 40px}.c{width:640px;display:flex;justify-content:center;align-items:center}.l{font:700 34px sans-serif;color:#0A1633}</style>
  <div class="r">${lab}</div><div class="r">${big}</div><div class="r" style="background:#fff">${sm}</div></body></html>`);
  await p.waitForTimeout(300);
  await p.screenshot({ path: OUT + 'compare-final.png', fullPage: true });
  await b.close(); console.log('done');
})();
