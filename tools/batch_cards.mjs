#!/usr/bin/env node
// batch_cards.mjs: يطلع شهادة أو بطاقة أو كرت اسم لكل سطر في ملف CSV (دمج أسماء).
// مثال: شهادات تكريم لكل عيال الروضة، بطاقات دعوة باسم كل ضيف، كروت أسماء لمبادرة مدرسة.
//
// مجاني وعلى الجهاز: Playwright (موجود في /opt/node-tools) + كروم. بلا نت ولا مفتاح.
//
// الاستخدام:
//   node tools/batch_cards.mjs قالب.html أسماء.csv -o طلع/ [--pdf] [--sheet] [--scale 3]
//
// القالب: ملف HTML عادي، وكل {{اسم_العمود}} يتبدل بقيمته من الـCSV.
//   - المقاس من <meta name="card-size" content="1123x794"> (بالبكسل، 1123x794 = A4 بالعرض).
//   - أي عنصر عليه class="fit" يصغر خطه أوتوماتيك لين يتسع (للأسماء الطويلة).
// الـCSV: أول سطر أسماء الأعمدة (مثل name,class). يقبل ملف Excel المحفوظ CSV UTF-8.
// الطلع: PNG لكل سطر (اسم الملف من أول عمود)، و--pdf يسوي PDF لكل وحد + ملف واحد فيه الكل
// للمطبعة، و--sheet صورة مراجعة فيها كل البطاقات مصغرة.
// --tile 3x4 يرص البطاقات الصغيرة (ستيكرات القرقاعون، كروت الأسماء) ٣ بالعرض × ٤ بالطول في كل ورقة A4
// ويطلع _tiles.pdf مع خط قص خفيف حول كل وحدة.
// --size 1080x1920 يغير مقاس القالب (للقوالب المرنة مثل expo_visit.html: نفس التصميم بوست وستوري).
// --scale 3 يعني دقة ٣ أضعاف (A4 تطلع تقريباً 300 DPI للطباعة). الافتراضي 2.

import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';

const require = createRequire(import.meta.url);
let chromium;
for (const p of ['/opt/node-tools/node_modules/playwright', 'playwright']) {
  try { ({ chromium } = require(p)); break; } catch (e) {}
}
if (!chromium) { console.error('playwright مو موجود (يدور في /opt/node-tools/node_modules)'); process.exit(1); }

// ---------- الخيارات ----------
const args = process.argv.slice(2);
const flag = (n) => { const i = args.indexOf(n); if (i < 0) return false; args.splice(i, 1); return true; };
const opt = (n, d) => { const i = args.indexOf(n); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const wantPdf = flag('--pdf');
const wantSheet = flag('--sheet');
const scale = parseFloat(opt('--scale', '2'));
const sizeOver = opt('--size', ''); // مثل 1080x1920: نفس القالب بمقاس ثاني (بوست ← ستوري) إذا القالب مرن
const tile = opt('--tile', ''); // مثل 3x4: يرص البطاقات في ورق A4 للطباعة (ستيكرات، كروت أسماء)
const outDir = path.resolve(opt('-o', 'cards_out'));
const [tplPath, csvPath] = args;
if (!tplPath || !csvPath) {
  console.error('الاستخدام: node tools/batch_cards.mjs قالب.html أسماء.csv -o طلع/ [--pdf] [--sheet] [--tile 3x4] [--scale 3]');
  process.exit(1);
}

// ---------- قراءة CSV (يدعم الفواصل داخل "...") ----------
function parseCSV(text) {
  text = text.replace(/^﻿/, '');
  const rows = []; let row = [], cur = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"' && text[i + 1] === '"') { cur += '"'; i++; }
      else if (c === '"') q = false;
      else cur += c;
    } else if (c === '"') q = true;
    else if (c === ',' || c === '\t' || c === '؛') { row.push(cur); cur = ''; }
    else if (c === '\n' || c === '\r') {
      if (c === '\r' && text[i + 1] === '\n') i++;
      row.push(cur); cur = '';
      if (row.some((x) => x.trim() !== '')) rows.push(row);
      row = [];
    } else cur += c;
  }
  row.push(cur);
  if (row.some((x) => x.trim() !== '')) rows.push(row);
  const head = rows.shift().map((h) => h.trim());
  return { head, rows: rows.map((r) => Object.fromEntries(head.map((h, i) => [h, (r[i] ?? '').trim()]))) };
}

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const safeName = (s, i) => (String(s).replace(/[\\/:*?"<>|\s]+/g, '_').replace(/^_+|_+$/g, '') || 'card') ;

const tpl = fs.readFileSync(tplPath, 'utf8');
const { head, rows } = parseCSV(fs.readFileSync(csvPath, 'utf8'));
const m = tpl.match(/<meta\s+name=["']card-size["']\s+content=["'](\d+)x(\d+)["']/i);
let W = m ? +m[1] : 1080, H = m ? +m[2] : 1350;
if (/^\d+x\d+$/.test(sizeOver)) [W, H] = sizeOver.split('x').map(Number);

// تنبيه إذا القالب يبي عمود مو موجود
const needed = [...new Set([...tpl.matchAll(/\{\{\s*([^}\s]+)\s*\}\}/g)].map((x) => x[1]))];
const missing = needed.filter((n) => !head.includes(n));
if (missing.length) console.warn('تنبيه: هالأعمدة في القالب بس مو في الـCSV (بتطلع فاضية): ' + missing.join('، '));

fs.mkdirSync(outDir, { recursive: true });
const tplDir = path.dirname(path.resolve(tplPath));
const baseTag = `<base href="file://${tplDir}/">`;

// سكربت التصغير: يصغر خط .fit لين النص يتسع في عرضه
const fitJS = `
  for (const el of document.querySelectorAll('.fit')) {
    let fs = parseFloat(getComputedStyle(el).fontSize), n = 0;
    el.style.whiteSpace = el.style.whiteSpace || 'nowrap';
    while (el.scrollWidth > el.clientWidth + 1 && fs > 8 && n++ < 200) {
      fs -= 1; el.style.fontSize = fs + 'px';
    }
  }`;

const browser = await chromium.launch({
  executablePath: ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find((f) => fs.existsSync(f)),
  args: ['--allow-file-access-from-files'],
});
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: scale });
const used = new Set(), pngs = [], shrunk = [];

for (let i = 0; i < rows.length; i++) {
  const r = rows[i];
  let html = tpl.replace(/\{\{\s*([^}\s]+)\s*\}\}/g, (_, k) => esc(r[k] ?? ''));
  html = html.includes('<head>') ? html.replace('<head>', '<head>' + baseTag) : baseTag + html;
  const tmp = path.join(outDir, '.tmp_card.html');
  fs.writeFileSync(tmp, html);
  await page.goto('file://' + tmp);
  await page.evaluate(() => document.fonts.ready);
  const before = await page.evaluate(() => [...document.querySelectorAll('.fit')].map((e) => getComputedStyle(e).fontSize));
  await page.evaluate(fitJS);
  const after = await page.evaluate(() => [...document.querySelectorAll('.fit')].map((e) => getComputedStyle(e).fontSize));
  if (before.join() !== after.join()) shrunk.push(r[head[0]]);

  let name = String(i + 1).padStart(2, '0') + '_' + safeName(r[head[0]]);
  while (used.has(name)) name += '_';
  used.add(name);
  const png = path.join(outDir, name + '.png');
  await page.screenshot({ path: png, clip: { x: 0, y: 0, width: W, height: H } });
  pngs.push(png);
  if (wantPdf) {
    await page.emulateMedia({ media: 'screen' });
    await page.pdf({ path: path.join(outDir, name + '.pdf'), width: W + 'px', height: H + 'px', printBackground: true,
      margin: { top: 0, right: 0, bottom: 0, left: 0 }, pageRanges: '1' });
  }
  fs.rmSync(tmp);
}

// ملف PDF واحد فيه الكل (للمطبعة)
if (wantPdf && pngs.length) {
  const all = `<html><head><style>@page{size:${W}px ${H}px;margin:0}body{margin:0}
    img{display:block;width:${W}px;height:${H}px;page-break-after:always}</style></head><body>` +
    pngs.map((p) => `<img src="file://${p}">`).join('') + '</body></html>';
  const tmp = path.join(outDir, '.tmp_all.html');
  fs.writeFileSync(tmp, all);
  const p2 = await browser.newPage();
  await p2.goto('file://' + tmp, { waitUntil: 'load' });
  await p2.pdf({ path: path.join(outDir, '_all.pdf'), width: W + 'px', height: H + 'px', printBackground: true,
    margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await p2.close(); fs.rmSync(tmp);
}

// رص البطاقات في ورق A4 (--tile 3x4)
if (tile && pngs.length) {
  const [tc, tr] = tile.split('x').map(Number);
  const per = tc * tr, mg = 8, gp = 4; // ملي
  const cw = Math.min((210 - 2 * mg - (tc - 1) * gp) / tc, ((297 - 2 * mg - (tr - 1) * gp) / tr) * W / H);
  const ch = cw * H / W;
  let body = '';
  for (let i = 0; i < pngs.length; i += per) {
    body += `<div class="pg">` + pngs.slice(i, i + per).map((p) => `<div class="c"><img src="file://${p}"></div>`).join('') + '</div>';
  }
  const all = `<html><head><style>@page{size:A4;margin:0}body{margin:0}
    .pg{width:210mm;height:297mm;padding:${mg}mm;display:grid;grid-template-columns:repeat(${tc},${cw}mm);grid-auto-rows:${ch}mm;
      gap:${gp}mm;justify-content:center;align-content:center;page-break-after:always;box-sizing:border-box}
    .c{outline:0.2mm dashed #bbb;outline-offset:1mm}.c img{width:100%;height:100%;display:block}</style></head><body>${body}</body></html>`;
  const tmp = path.join(outDir, '.tmp_tiles.html');
  fs.writeFileSync(tmp, all);
  const p4 = await browser.newPage();
  await p4.goto('file://' + tmp, { waitUntil: 'load' });
  await p4.pdf({ path: path.join(outDir, '_tiles.pdf'), format: 'A4', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await p4.close(); fs.rmSync(tmp);
  console.log(`_tiles.pdf: ${Math.ceil(pngs.length / per)} ورقة A4، كل وحدة تقريباً ${cw.toFixed(0)}×${ch.toFixed(0)} ملي`);
}

// صورة مراجعة: كل البطاقات مصغرة مع رقمها
if (wantSheet && pngs.length) {
  const cols = Math.min(4, pngs.length), tw = 360, th = Math.round(tw * H / W);
  const sheet = `<html><body style="margin:0;padding:16px;background:#eee;font:16px sans-serif;display:grid;
    grid-template-columns:repeat(${cols},${tw}px);gap:16px">` +
    pngs.map((p) => `<div><img src="file://${p}" style="width:${tw}px;height:${th}px;display:block;box-shadow:0 2px 6px #0003">
    <div style="direction:ltr;margin-top:4px">${esc(path.basename(p))}</div></div>`).join('') + '</body></html>';
  const tmp = path.join(outDir, '.tmp_sheet.html');
  fs.writeFileSync(tmp, sheet);
  const rowsN = Math.ceil(pngs.length / cols);
  const p3 = await browser.newPage({ viewport: { width: cols * (tw + 16) + 16, height: rowsN * (th + 44) + 16 } });
  await p3.goto('file://' + tmp, { waitUntil: 'load' });
  await p3.screenshot({ path: path.join(outDir, '_sheet.png'), fullPage: true });
  await p3.close(); fs.rmSync(tmp);
}

await browser.close();
console.log(`خلصت ${pngs.length} بطاقة (${W}x${H} × ${scale}) في ${outDir}`);
if (shrunk.length) console.log('صغرت الخط عشان يتسع: ' + shrunk.join('، '));
if (wantPdf) console.log('PDF لكل بطاقة + _all.pdf للمطبعة');
if (wantSheet) console.log('صورة المراجعة: ' + path.join(outDir, '_sheet.png'));
