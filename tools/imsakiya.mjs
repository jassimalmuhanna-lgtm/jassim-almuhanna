#!/usr/bin/env node
// imsakiya.mjs: إمساكية رمضان بهوية الزبون (لوقو + ألوان + اسم المحل) بأمر واحد.
// المحلات والمشاريع المنزلية والروضات توزعها في رمضان (ستوري + ورقة مطبوعة).
//
// مجاني وعلى الجهاز: التاريخ الهجري من Node نفسه (تقويم أم القرى)، والأوقات تنحسب
// بالمعادلات الفلكية (نفس طريقة PrayTimes)، والتصميم HTML يتصور بـPlaywright + كروم.
// بلا نت ولا مفتاح ولا تثبيت.
//
// الاستخدام:
//   node tools/imsakiya.mjs -o طلع/ --name "مخبز الوردة" --logo لوقو.png \
//        [--color "#0A1633"] [--accent "#FF7A1A"] [--bg "#FFF9F2"] [--year 1448] \
//        [--times رسمي.csv] [--adjust fajr=+1,maghrib=+2] [--digits latn] [--note "اطلبوا من الواتساب ..."]
//
// الطلع: imsakiya_story.png (1080x1920) و imsakiya_post.png (1080x1350) و imsakiya_a4.pdf + png للطباعة،
//        و imsakiya_times.csv (الجدول نفسه عشان نراجعه).
//
// ** مهم: الأوقات المحسوبة تقريبية (فرق دقيقة أو دقيقتين، والفجر يختلف حسب الطريقة). **
// ** قبل التسليم قارنوها بالإمساكية الرسمية للبحرين، أو حطوا الأوقات الرسمية بـ --times. **
// ملف --times: أعمدة date,imsak,fajr,sunrise,dhuhr,asr,maghrib,isha (التاريخ 2027-02-08 والوقت 04:58 بنظام ٢٤).
//
// الطريقة الافتراضية (أم القرى، المستخدمة في الخليج): الفجر ١٨٫٥ درجة، العشاء بعد المغرب بـ٩٠ دقيقة
// (وفي رمضان ١٢٠ دقيقة)، العصر شافعي، الإمساك قبل الفجر بـ١٠ دقايق. الموقع الافتراضي المنامة.

import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const HERE = path.dirname(fileURLToPath(import.meta.url));
const FONTS = path.resolve(HERE, '../jassim/jlab/fonts');

// ---------- الخيارات ----------
const args = process.argv.slice(2);
const opt = (n, d) => { const i = args.indexOf(n); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const outDir = path.resolve(opt('-o', 'imsakiya_out'));
const shop = opt('--name', 'اسم المحل');
const logo = opt('--logo', '');
const C1 = opt('--color', '#0A1633');
const C2 = opt('--accent', '#FF7A1A');
const BG = opt('--bg', '#FFF9F2');
const note = opt('--note', '');
const digits = opt('--digits', 'arab');
const lat = parseFloat(opt('--lat', '26.2235'));
const lng = parseFloat(opt('--lng', '50.5876'));
const tz = parseFloat(opt('--tz', '3'));
const city = opt('--city', 'المنامة');
const fajrAngle = parseFloat(opt('--fajr-angle', '18.5'));
const ishaMin = parseFloat(opt('--isha-min', '120')); // في رمضان (أم القرى)
const imsakMin = parseFloat(opt('--imsak-min', '10'));
const timesCsv = opt('--times', '');
const adjustArg = opt('--adjust', '');
let hYear = opt('--year', '');

// ---------- التاريخ الهجري (أم القرى، مدمج في Node) ----------
const hFmt = new Intl.DateTimeFormat('en-u-ca-islamic-umalqura-nu-latn', { day: 'numeric', month: 'numeric', year: 'numeric', timeZone: 'UTC' });
const hijri = (d) => { const p = Object.fromEntries(hFmt.formatToParts(d).map((x) => [x.type, x.value])); return { d: +p.day, m: +p.month, y: parseInt(p.year) }; };
const dayMs = 86400000;
let probe = new Date(Date.UTC(new Date().getUTCFullYear(), new Date().getUTCMonth(), new Date().getUTCDate(), 12));
if (!hYear) { const h = hijri(probe); hYear = h.m > 9 || (h.m === 9 && h.d > 29) ? h.y + 1 : h.y; } // رمضان الجاي
hYear = +hYear;
// دور أول يوم رمضان
let t = probe.getTime(), guard = 0;
while (guard++ < 2000) { const h = hijri(new Date(t)); if (h.y === hYear && h.m === 9 && h.d === 1) break; t += (h.y < hYear || (h.y === hYear && h.m < 9)) ? dayMs : -dayMs; }
const days = [];
for (let i = 0; i < 31; i++) { const d = new Date(t + i * dayMs); const h = hijri(d); if (h.m !== 9) break; days.push({ date: d, hd: h.d }); }

// ---------- حساب الأوقات ----------
const rad = (x) => x * Math.PI / 180, deg = (x) => x * 180 / Math.PI;
const fixH = (h) => ((h % 24) + 24) % 24, fixA = (a) => ((a % 360) + 360) % 360;
function sun(jd) {
  const D = jd - 2451545.0, g = fixA(357.529 + 0.98560028 * D), q = fixA(280.459 + 0.98564736 * D);
  const L = fixA(q + 1.915 * Math.sin(rad(g)) + 0.020 * Math.sin(rad(2 * g)));
  const e = 23.439 - 0.00000036 * D;
  const RA = deg(Math.atan2(Math.cos(rad(e)) * Math.sin(rad(L)), Math.cos(rad(L)))) / 15;
  return { decl: deg(Math.asin(Math.sin(rad(e)) * Math.sin(rad(L)))), eqt: q / 15 - fixH(RA) };
}
function times(date) {
  const jd = date.getTime() / dayMs + 2440587.5 - lng / 360; // ظهر محلي تقريباً
  const { decl, eqt } = sun(jd);
  const noon = 12 + tz - lng / 15 - eqt;
  const T = (a) => deg(Math.acos((-Math.sin(rad(a)) - Math.sin(rad(decl)) * Math.sin(rad(lat))) / (Math.cos(rad(decl)) * Math.cos(rad(lat))))) / 15;
  const asrA = -deg(Math.atan(1 / (1 + Math.tan(rad(Math.abs(lat - decl))))));
  const fajr = noon - T(fajrAngle), maghrib = noon + T(0.833);
  return { imsak: fajr - imsakMin / 60, fajr, sunrise: noon - T(0.833), dhuhr: noon + 2 / 60, asr: noon + T(asrA), maghrib, isha: maghrib + ishaMin / 60 };
}
const KEYS = ['imsak', 'fajr', 'sunrise', 'dhuhr', 'asr', 'maghrib', 'isha'];
const toMin = (h) => Math.round(h * 60); // دقايق من نص الليل
const adj = Object.fromEntries(adjustArg.split(',').filter(Boolean).map((s) => { const [k, v] = s.split('='); return [k.trim(), parseInt(v)]; }));

let official = null;
if (timesCsv) {
  const lines = fs.readFileSync(timesCsv, 'utf8').replace(/^﻿/, '').trim().split(/\r?\n/);
  const head = lines.shift().split(',').map((x) => x.trim());
  official = Object.fromEntries(lines.map((l) => { const c = l.split(',').map((x) => x.trim()); const r = Object.fromEntries(head.map((h, i) => [h, c[i]])); return [r.date, r]; }));
}
for (const d of days) {
  const iso = d.date.toISOString().slice(0, 10);
  const c = times(d.date);
  d.m = {};
  for (const k of KEYS) {
    let v = toMin(c[k]) + (adj[k] || 0);
    if (official?.[iso]?.[k]) { const [hh, mm] = official[iso][k].split(':').map(Number); v = hh * 60 + mm; }
    d.m[k] = v;
  }
  if (official?.[iso] && !official[iso].imsak && official[iso].fajr) d.m.imsak = d.m.fajr - imsakMin;
  d.iso = iso;
}
if (official) { const miss = days.filter((d) => !official[d.iso]).map((d) => d.iso); if (miss.length) console.warn('تنبيه: هالأيام مو في ملف الأوقات الرسمي، حسبتها: ' + miss.join('، ')); }

// ---------- تنسيق ----------
const AR = '٠١٢٣٤٥٦٧٨٩';
const dig = (s) => digits === 'latn' ? String(s) : String(s).replace(/\d/g, (x) => AR[x]);
const hm = (m, ampm = true) => { let h = Math.floor(m / 60), mm = m % 60; if (ampm) h = ((h + 11) % 12) + 1; return dig(`${h}:${String(mm).padStart(2, '0')}`); };
const wdays = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];
const months = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(path.join(outDir, 'imsakiya_times.csv'), ['day,date,' + KEYS.join(',')].concat(days.map((d) => `${d.hd},${d.iso},` + KEYS.map((k) => hm(d.m[k], false).replace(/[٠-٩]/g, (x) => AR.indexOf(x))).join(','))).join('\n'));

const COLS = [['imsak', 'الإمساك'], ['fajr', 'الفجر'], ['dhuhr', 'الظهر'], ['asr', 'العصر'], ['maghrib', 'المغرب'], ['isha', 'العشاء']];
const logoTag = logo ? `<img class="logo" src="file://${path.resolve(logo)}">` : '';
function html(W, H, mode) {
  const n = days.length, compact = mode === 'post';
  const rowH = mode === 'story' ? 43 : mode === 'post' ? 28 : 25;
  const fs1 = mode === 'story' ? 24 : mode === 'post' ? 18 : 15;
  const top = mode === 'story' ? 300 : mode === 'post' ? 150 : 130;
  const rows = days.map((d) => {
    const wd = d.date.getUTCDay();
    const g = `${dig(d.date.getUTCDate())} ${months[d.date.getUTCMonth()]}`;
    const tag = d.hd === 14 ? '<span class="tag">ليلة القرقاعون</span>' : d.hd === 27 ? '<span class="tag soft">ليلة ٢٧</span>' : '';
    return `<tr class="${wd === 5 ? 'fri' : ''} ${d.hd === 14 ? 'garg' : ''}"><td class="hd">${dig(d.hd)}</td><td class="wd">${wdays[wd]}${compact ? '' : ' ' + tag}</td><td class="gd">${g}</td>` +
      COLS.map(([k]) => `<td class="${k}">${hm(d.m[k])}</td>`).join('') + '</tr>';
  }).join('');
  return `<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
  @font-face{font-family:Reem;src:url("file://${FONTS}/reemkufi/ReemKufi[wght].ttf")}
  @font-face{font-family:Taj;src:url("file://${FONTS}/tajawal/Tajawal-Regular.ttf")}
  @font-face{font-family:Taj;font-weight:700;src:url("file://${FONTS}/tajawal/Tajawal-Bold.ttf")}
  *{box-sizing:border-box;margin:0}
  html,body{width:${W}px;height:${H}px;overflow:hidden}
  body{background:${BG};font-family:Taj,sans-serif;color:${C1};position:relative}
  .band{position:absolute;inset:0 0 auto 0;height:${top - 30}px;background:${C1};border-radius:0 0 48px 48px}
  .moon{position:absolute;left:${W * 0.07}px;top:${top * 0.16}px;width:${top * 0.42}px;height:${top * 0.42}px;border-radius:50%;box-shadow:-${top * 0.07}px ${top * 0.05}px 0 0 ${C2};transform:rotate(-20deg)}
  .stars{position:absolute;left:${W * 0.2}px;top:${top * 0.2}px;color:${C2};font-size:${top * 0.09}px;letter-spacing:${top * 0.05}px;opacity:.8}
  .head{position:absolute;right:${W * 0.06}px;top:${top * 0.12}px;color:#fff;text-align:right}
  .head h1{font:700 ${top * 0.27}px Reem;line-height:1.05}
  .head h1 span{color:${C2}}
  .head .sub{font:700 ${top * 0.1}px Taj;opacity:.85;margin-top:${top * 0.04}px}
  .logo{position:absolute;left:50%;transform:translateX(-50%);top:${top - 30 - top * 0.22}px;height:${top * 0.4}px;max-width:${W * 0.4}px;background:${BG};border-radius:24px;padding:10px 18px;box-shadow:0 6px 18px #0002;object-fit:contain}
  table{position:absolute;top:${top + (logo ? top * 0.18 : 0)}px;left:${W * 0.04}px;right:${W * 0.04}px;width:${W * 0.92}px;border-collapse:separate;border-spacing:0 3px;font-size:${fs1}px;text-align:center}
  th{font:700 ${fs1}px Taj;color:#fff;background:${C2};padding:${rowH * 0.22}px 4px}
  th:first-child{border-radius:0 12px 12px 0}th:last-child{border-radius:12px 0 0 12px}
  td{height:${rowH}px;background:#fff;font-weight:700}
  td:first-child{border-radius:0 10px 10px 0}td:last-child{border-radius:10px 0 0 10px}
  td.hd{font:700 ${fs1 * 1.1}px Reem;color:${C2};width:6%}
  td.wd,td.gd{font-weight:400;color:${C1}cc;font-size:${fs1 * 0.85}px}
  td.wd{text-align:right;padding-right:6px}
  td.imsak,td.maghrib{color:${C2};font-size:${fs1 * 1.08}px}
  tr.fri td{background:${C1}0f}
  tr.garg td{background:${C2}22}
  .tag{display:inline-block;background:${C2};color:#fff;border-radius:20px;padding:0 8px;font-size:${fs1 * 0.6}px;font-weight:700;vertical-align:middle}
  .tag.soft{background:${C1}}
  .foot{position:absolute;bottom:${H * 0.022}px;left:0;right:0;text-align:center;font:700 ${fs1 * 1.05}px Taj;color:${C1}}
  .foot small{display:block;font-weight:400;font-size:${fs1 * 0.62}px;opacity:.6;margin-top:4px}
  </style></head><body>
  <div class="band"></div><div class="moon"></div><div class="stars">✦ ✧ ✦</div>
  <div class="head"><h1>إمساكية <span>رمضان</span></h1><div class="sub">${dig(hYear)} هـ · ${esc(city)}</div></div>
  ${logoTag}
  <table><tr><th>رمضان</th><th>اليوم</th><th>التاريخ</th>${COLS.map(([, a]) => `<th>${a}</th>`).join('')}</tr>${rows}</table>
  <div class="foot">${esc(shop)}${note ? ' · ' + esc(note) : ''}<small>الأوقات تقريبية، يرجى مراجعة التقويم الرسمي</small></div>
  </body></html>`;
}

// ---------- التصوير ----------
let chromium;
for (const p of ['/opt/node-tools/node_modules/playwright', 'playwright']) { try { ({ chromium } = require(p)); break; } catch (e) {} }
if (!chromium) { console.error('playwright مو موجود'); process.exit(1); }
const browser = await chromium.launch({ executablePath: ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find((f) => fs.existsSync(f)), args: ['--allow-file-access-from-files'] });
const jobs = [['story', 1080, 1920, 1], ['post', 1080, 1350, 1], ['a4', 794, 1123, 3]];
for (const [mode, W, H, sc] of jobs) {
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: sc });
  const tmp = path.join(outDir, `.tmp_${mode}.html`);
  fs.writeFileSync(tmp, html(W, H, mode));
  await page.goto('file://' + tmp); await page.evaluate(() => document.fonts.ready);
  const over = await page.evaluate(() => { const t = document.querySelector('table').getBoundingClientRect(), f = document.querySelector('.foot').getBoundingClientRect(); return t.bottom > f.top - 4; });
  if (over) console.warn(`تنبيه: الجدول في ${mode} لاصق في السطر الأخير، شيكوا الصورة`);
  await page.screenshot({ path: path.join(outDir, `imsakiya_${mode}.png`) });
  if (mode === 'a4') await page.pdf({ path: path.join(outDir, 'imsakiya_a4.pdf'), format: 'A4', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await page.close(); fs.rmSync(tmp);
}
await browser.close();
const first = days[0], last = days[days.length - 1];
console.log(`رمضان ${hYear}: من ${first.iso} لين ${last.iso} (${days.length} يوم، تقويم أم القرى)`);
console.log(`ليلة القرقاعون (مسا ١٤ رمضان): ${days.find((d) => d.hd === 14)?.iso}`);
console.log(`أول يوم: الإمساك ${hm(first.m.imsak)} والمغرب ${hm(first.m.maghrib)}`);
console.log('الطلع في ' + outDir + (official ? ' (بالأوقات الرسمية)' : ' (أوقات محسوبة: راجعوها مع الرسمي قبل التسليم)'));
