// Render frames of index.html with Playwright/Chromium.
// node render.mjs frames <outdir> [fps] [workers]   |   node render.mjs snaps <outdir> t1 t2 ...
import { chromium } from '/opt/node-tools/node_modules/playwright/index.mjs';
import path from 'path'; import fs from 'fs'; import { fileURLToPath } from 'url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const [mode, out, ...rest] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
async function page() { const p = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(HERE, 'index.html')); await p.evaluate(() => document.fonts.ready);
  await p.waitForFunction(() => document.fonts.check('80px Baloo')); return p; }
if (mode === 'snaps') { const p = await page();
  for (const t of rest) { await p.evaluate(t => render(+t), t); await p.screenshot({ path: path.join(out, `t${(+t).toFixed(2)}.png`) }); }
} else { const fps = +(rest[0] || 30), W = +(rest[1] || 4), N = Math.round(11.5 * fps);
  await Promise.all([...Array(W)].map(async (_, w) => { const p = await page();
    for (let f = w; f < N; f += W) { await p.evaluate(t => render(t), f / fps);
      await p.screenshot({ path: path.join(out, `f${String(f).padStart(4, '0')}.png`) }); } }));
}
await browser.close();
