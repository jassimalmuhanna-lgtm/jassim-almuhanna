#!/usr/bin/env node
// price_list.mjs: قائمة منتجات وأسعار (منيو) بهوية الزبون من ملف CSV، للأسر المنتجة في المعارض
// (هوا المنامة، معرض الخريف، بازارات رمضان والقرقاعون). يطلع بوست وستوري وورقة A4 للطاولة.
//
// مجاني وعلى الجهاز: Playwright + كروم (موجودين). بلا نت ولا مفتاح.
//
// الاستخدام:
//   node tools/price_list.mjs منتجات.csv -o طلع/ --name "حلويات أم محمد" [--logo لوقو.png] [--qr باركود.png]
//        [--title "منيو المعرض"] [--color "#0A1633"] [--accent "#FF7A1A"] [--bg "#FFF9F2"]
//        [--currency "د.ب"] [--note "جناح ١٢ · اطلبوا من الواتساب 3xxxxxxx"]
//
// الـCSV: أعمدة name,price,photo,desc (desc والصورة اختيارية). الصورة مسار نسبي من مكان الـCSV.
//   ** الأسعار من الزبون نفسه، لا نخترع ولا سعر. **
// الطلع: menu_post.png (1080x1350) و menu_story.png (1080x1920) و menu_a4.png + menu_a4.pdf.
// الباركود: سووه قبل بـ tools/qr_brand.py (واتساب أو انستقرام الزبون) وعطوه --qr.
// عدد المنتجات المناسب: ٢ لين ١٢. أكثر من جذي يصغر وايد، فقسموهم على أكثر من قائمة.

import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const HERE = path.dirname(fileURLToPath(import.meta.url));
const FONTS = path.resolve(HERE, '../jassim/jlab/fonts');

const args = process.argv.slice(2);
const opt = (n, d) => { const i = args.indexOf(n); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const outDir = path.resolve(opt('-o', 'menu_out'));
const shop = opt('--name', 'اسم المشروع');
const title = opt('--title', 'قائمة المنتجات');
const logo = opt('--logo', ''), qr = opt('--qr', '');
const C1 = opt('--color', '#0A1633'), C2 = opt('--accent', '#FF7A1A'), BG = opt('--bg', '#FFF9F2');
const cur = opt('--currency', 'د.ب');
const note = opt('--note', '');
const csvPath = args[0];
if (!csvPath) { console.error('الاستخدام: node tools/price_list.mjs منتجات.csv -o طلع/ --name "اسم المشروع"'); process.exit(1); }

// CSV بسيط يدعم "..."
function parseCSV(text) {
  text = text.replace(/^﻿/, ''); const rows = []; let row = [], c = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (q) { if (ch === '"' && text[i + 1] === '"') { c += '"'; i++; } else if (ch === '"') q = false; else c += ch; }
    else if (ch === '"') q = true;
    else if (ch === ',' || ch === '\t' || ch === '؛') { row.push(c); c = ''; }
    else if (ch === '\n' || ch === '\r') { if (ch === '\r' && text[i + 1] === '\n') i++; row.push(c); c = ''; if (row.some((x) => x.trim())) rows.push(row); row = []; }
    else c += ch;
  }
  row.push(c); if (row.some((x) => x.trim())) rows.push(row);
  const head = rows.shift().map((h) => h.trim().toLowerCase());
  return rows.map((r) => Object.fromEntries(head.map((h, i) => [h, (r[i] ?? '').trim()])));
}
const items = parseCSV(fs.readFileSync(csvPath, 'utf8'));
const csvDir = path.dirname(path.resolve(csvPath));
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const noPrice = items.filter((x) => !x.price).map((x) => x.name);
if (noPrice.length) console.warn('تنبيه: منتجات بلا سعر (بتطلع بدون سعر، اسألوا الزبون): ' + noPrice.join('، '));
const missingImg = items.filter((x) => x.photo && !fs.existsSync(path.resolve(csvDir, x.photo))).map((x) => x.photo);
if (missingImg.length) console.warn('تنبيه: صور مو موجودة: ' + missingImg.join('، '));
if (items.length > 12) console.warn(`تنبيه: ${items.length} منتج وايد، الأحسن نقسمهم على قائمتين`);

function html(W, H) {
  const n = items.length, portrait = H / W;
  const cols = n <= 2 ? n : n <= 4 ? 2 : n <= 6 ? (portrait > 1.6 ? 2 : 3) : n <= 9 ? 3 : (portrait > 1.6 ? 3 : 4);
  const rows = Math.ceil(n / cols);
  const pad = W * 0.05, headH = H * (portrait > 1.6 ? 0.17 : 0.16), footH = H * (qr ? 0.13 : 0.08);
  const gap = W * 0.025;
  const cellW = (W - 2 * pad - (cols - 1) * gap) / cols;
  const cellH = (H - headH - footH - pad * 0.6 - (rows - 1) * gap) / rows;
  const imgH = Math.min(cellW * 0.8, cellH * 0.58);
  const fsName = Math.max(14, Math.min(cellW * 0.11, cellH * 0.09));
  const cards = items.map((x) => {
    const img = x.photo ? `<div class="ph" style="background-image:url('file://${path.resolve(csvDir, x.photo)}')"></div>` : `<div class="ph none">✦</div>`;
    // إذا الزبون كاتب العملة في السعر (3.500 د.ب أو BD)، نشيلها عشان ما تتكرر
    const pv = String(x.price || '').replace(/\s*(د\.?\s?ب\.?|دينار|bd|bhd)\s*/gi, ' ').trim();
    const price = pv ? `<div class="pr">${esc(pv)} <small>${esc(cur)}</small></div>` : '';
    return `<div class="card">${img}<div class="nm fit">${esc(x.name)}</div>${x.desc ? `<div class="ds">${esc(x.desc)}</div>` : ''}${price}</div>`;
  }).join('');
  return `<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
  @font-face{font-family:Reem;src:url("file://${FONTS}/reemkufi/ReemKufi[wght].ttf")}
  @font-face{font-family:Taj;src:url("file://${FONTS}/tajawal/Tajawal-Regular.ttf")}
  @font-face{font-family:Taj;font-weight:700;src:url("file://${FONTS}/tajawal/Tajawal-Bold.ttf")}
  *{box-sizing:border-box;margin:0}
  html,body{width:${W}px;height:${H}px;overflow:hidden}
  body{background:${BG};font-family:Taj,sans-serif;color:${C1};position:relative}
  .head{position:absolute;top:0;left:0;right:0;height:${headH}px;background:${C1};border-radius:0 0 ${W * 0.05}px ${W * 0.05}px;display:flex;align-items:center;justify-content:space-between;padding:0 ${pad}px;color:#fff}
  .head h1{font:700 ${headH * 0.3}px Reem;line-height:1.1}
  .head .sh{font:700 ${headH * 0.15}px Taj;color:${C2};margin-top:${headH * 0.04}px}
  .head img{height:${headH * 0.62}px;max-width:${W * 0.3}px;object-fit:contain;background:${BG};border-radius:${headH * 0.12}px;padding:${headH * 0.05}px}
  .grid{position:absolute;top:${headH + pad * 0.6}px;left:${pad}px;right:${pad}px;display:grid;grid-template-columns:repeat(${cols},${cellW}px);grid-auto-rows:${cellH}px;gap:${gap}px}
  .card{background:#fff;border-radius:${cellW * 0.08}px;box-shadow:0 4px 14px #0001;overflow:hidden;display:flex;flex-direction:column;align-items:center;text-align:center;padding-bottom:${cellH * 0.04}px}
  .ph{width:100%;height:${imgH}px;background:${C2}18 center/cover no-repeat;flex:none}
  .ph.none{display:flex;align-items:center;justify-content:center;color:${C2};font-size:${imgH * 0.3}px}
  .nm{font:700 ${fsName}px Taj;margin-top:${cellH * 0.03}px;width:92%;line-height:1.35;max-height:2.75em;overflow:hidden;flex:none}
  .ds{flex:none;font-size:${fsName * 0.68}px;opacity:.7;width:90%;line-height:1.3;max-height:2.6em;overflow:hidden}
  .pr{flex:none;margin-top:auto;background:${C2};color:#fff;font:700 ${fsName * 1.05}px Taj;border-radius:99px;padding:${fsName * 0.12}px ${fsName * 0.8}px}
  .pr small{font-size:.7em}
  .foot{position:absolute;bottom:0;left:0;right:0;height:${footH}px;display:flex;align-items:center;justify-content:center;gap:${W * 0.04}px;padding:0 ${pad}px;font:700 ${Math.min(footH * 0.24, W * 0.035)}px Taj}
  .foot img{height:${footH * 0.82}px;border-radius:8px;background:#fff}
  </style></head><body>
  <div class="head"><div><h1>${esc(title)}</h1><div class="sh">${esc(shop)}</div></div>${logo ? `<img src="file://${path.resolve(logo)}">` : ''}</div>
  <div class="grid">${cards}</div>
  <div class="foot">${qr ? `<img src="file://${path.resolve(qr)}">` : ''}<div>${esc(note || shop)}</div></div>
  </body></html>`;
}

let chromium;
for (const p of ['/opt/node-tools/node_modules/playwright', 'playwright']) { try { ({ chromium } = require(p)); break; } catch (e) {} }
if (!chromium) { console.error('playwright مو موجود'); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });
const browser = await chromium.launch({ executablePath: ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find((f) => fs.existsSync(f)), args: ['--allow-file-access-from-files'] });
const fitJS = `for (const el of document.querySelectorAll('.fit')) { let f = parseFloat(getComputedStyle(el).fontSize), n = 0;
  while (el.scrollHeight > el.clientHeight + 1 && f > 10 && n++ < 200) { f -= 1; el.style.fontSize = f + 'px'; } }
  for (const c of document.querySelectorAll('.card')) { const nm = c.querySelector('.nm'), ds = c.querySelector('.ds'); let n = 0;
    while (c.scrollHeight > c.clientHeight + 1 && n++ < 60) { for (const e of [nm, ds]) if (e) e.style.fontSize = (parseFloat(getComputedStyle(e).fontSize) * 0.95) + 'px'; } }`;
for (const [mode, W, H, sc] of [['post', 1080, 1350, 1], ['story', 1080, 1920, 1], ['a4', 794, 1123, 3]]) {
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: sc });
  const tmp = path.join(outDir, `.tmp_${mode}.html`);
  fs.writeFileSync(tmp, html(W, H));
  await page.goto('file://' + tmp); await page.evaluate(() => document.fonts.ready); await page.evaluate(fitJS);
  await page.screenshot({ path: path.join(outDir, `menu_${mode}.png`) });
  if (mode === 'a4') await page.pdf({ path: path.join(outDir, 'menu_a4.pdf'), format: 'A4', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await page.close(); fs.rmSync(tmp);
}
await browser.close();
console.log(`خلصت قائمة ${items.length} منتج: بوست وستوري وA4 (PNG + PDF) في ${outDir}`);
