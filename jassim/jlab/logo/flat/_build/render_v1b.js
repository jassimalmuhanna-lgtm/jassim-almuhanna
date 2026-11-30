const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const D = '/home/user/jassim-almuhanna/jassim/jlab/logo/flat/';
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' }).catch(() => chromium.launch());
  const p = await b.newPage({ viewport: { width: 1080, height: 1080 } });
  const names = ['jlab-flat-v1b', 'jlab-profile'];
  const svgs = names.map(n => fs.readFileSync(D + n + '.svg', 'utf8'));
  for (let i = 0; i < svgs.length; i++) {
    await p.setContent(`<html><body style="margin:0;background:transparent">${svgs[i]}</body></html>`);
    await p.screenshot({ path: D + names[i] + '.png', omitBackground: true, clip: { x: 0, y: 0, width: 1080, height: 1080 } });
  }
  const uri = s => 'data:image/svg+xml;base64,' + Buffer.from(s).toString('base64');
  const big = svgs.map(s => `<div class="c"><img src="${uri(s)}" width="600" height="600"></div>`).join('');
  const sm = svgs.map(s => `<div class="c">${[100, 80, 40].map(z => `<img src="${uri(s)}" width="${z}" height="${z}" style="margin:0 14px">`).join('')}</div>`).join('');
  const lab = ['V1b (كاملة)', 'بروفايل'].map(t => `<div class="c l">${t}</div>`).join('');
  await p.setViewportSize({ width: 1400, height: 860 });
  await p.setContent(`<html><body style="margin:0;background:#E9E6E1">
  <style>.r{display:flex;justify-content:space-around;align-items:center;padding:20px 40px}.c{width:640px;display:flex;justify-content:center;align-items:center}.l{font:700 34px sans-serif;color:#0A1633}</style>
  <div class="r">${lab}</div><div class="r">${big}</div><div class="r" style="background:#fff">${sm}</div></body></html>`);
  await p.screenshot({ path: D + 'compare-v1b.png', fullPage: true });
  await b.close();
  console.log('done');
})();
