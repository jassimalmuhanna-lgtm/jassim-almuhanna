const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const D = '/home/user/jassim-almuhanna/jassim/jlab/logo/flat/';
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' }).catch(() => chromium.launch());
  const p = await b.newPage({ viewport: { width: 1080, height: 1080 } });
  const svgs = ['v1', 'v2', 'v3'].map(v => fs.readFileSync(D + `jlab-flat-${v}.svg`, 'utf8'));
  for (let i = 0; i < 3; i++) {
    await p.setContent(`<html><body style="margin:0;background:transparent">${svgs[i]}</body></html>`);
    await p.screenshot({ path: D + `jlab-flat-v${i + 1}.png`, omitBackground: true, clip: { x: 0, y: 0, width: 1080, height: 1080 } });
  }
  const uri = s => 'data:image/svg+xml;base64,' + Buffer.from(s).toString('base64');
  const big = svgs.map(s => `<div class="c"><img src="${uri(s)}" width="560" height="560"></div>`).join('');
  const sm = svgs.map(s => `<div class="c"><img src="${uri(s)}" width="100" height="100"><img src="${uri(s)}" width="80" height="80" style="margin-left:24px"><img src="${uri(s)}" width="40" height="40" style="margin-left:24px"></div>`).join('');
  const lab = ['V1', 'V2', 'V3'].map(t => `<div class="c l">${t}</div>`).join('');
  await p.setViewportSize({ width: 1920, height: 820 });
  await p.setContent(`<html><body style="margin:0;background:#E9E6E1;font-family:sans-serif">
  <style>.r{display:flex;justify-content:space-around;align-items:center;padding:20px 40px}.c{width:600px;display:flex;justify-content:center;align-items:center}.l{font:700 34px sans-serif;color:#0A1633}</style>
  <div class="r">${lab}</div><div class="r">${big}</div><div class="r" style="background:#fff">${sm}</div></body></html>`);
  await p.screenshot({ path: D + 'compare.png', fullPage: true });
  await b.close();
  console.log('done');
})();
