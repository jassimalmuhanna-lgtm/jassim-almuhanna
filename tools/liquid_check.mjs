#!/usr/bin/env node
// فحص سكشن Liquid قبل لا نرفعه على Zoho Commerce (save_page / custom section)، عشان ما نضيع محاولات ولا كريدت Claude.
// مجاني، على الجهاز، مكتبة liquidjs (MIT). تنثبت أول مرة مع site_check.sh في ~/.cache/webtools.
// يفحص: ١) أخطاء صياغة Liquid (وسم ناقص، if بلا endif...)  ٢) بلوك {% schema %} JSON سليم وفيه name
//       ٣) ids الإعدادات والبلوكات ما تتكرر  ٤) كل section.settings.X مستخدم موجود في السكيما
//       ٥) ألوان HEX برا هوية كوخ روزا (تحذير بس)
// واختياري: --render بيانات.json يطلع معاينة HTML (و --png يصورها بكروم موبايل 390px).
// الاستخدام:
//   node tools/liquid_check.mjs سكشن.liquid
//   node tools/liquid_check.mjs سكشن.liquid --render بيانات.json --png معاينة.png
// ملاحظة: Liquid حق Zoho فيه أوبجكتات وفلاتر خاصة فيه؛ الفلاتر اللي ما يعرفها liquidjs تمر بدون خطأ هني.
import { createRequire } from 'module';
import fs from 'fs';
import os from 'os';
import path from 'path';
import { execFileSync } from 'child_process';

const require = createRequire(path.join(os.homedir(), '.cache/webtools/package.json'));
let Liquid;
try { ({ Liquid } = require('liquidjs')); } catch {
  console.error('liquidjs مو مثبت. شغل: mkdir -p ~/.cache/webtools && cd ~/.cache/webtools && npm init -y && npm i liquidjs@10');
  process.exit(2);
}

const args = process.argv.slice(2);
const file = args[0];
if (!file) { console.error('الاستخدام: node tools/liquid_check.mjs سكشن.liquid [--render data.json] [--png out.png]'); process.exit(2); }
const opt = (k) => { const i = args.indexOf(k); return i > -1 ? args[i + 1] : null; };
const src = fs.readFileSync(file, 'utf8');
const BRAND = ['#0F5C63', '#F2A9A0', '#BFE3E0', '#A9D9D6', '#FFF9F2', '#FFFFFF', '#000000'];
let errors = 0, warns = 0;
const err = (m) => { errors++; console.log('خطأ: ' + m); };
const warn = (m) => { warns++; console.log('تنبيه: ' + m); };

// ١) السكيما
let schema = null;
const m = src.match(/\{%-?\s*schema\s*-?%\}([\s\S]*?)\{%-?\s*endschema\s*-?%\}/);
const body = m ? src.replace(m[0], '') : src;
if (!m) warn('ما في بلوك {% schema %}: السكشن ما بيطلع له إعدادات في محرر Zoho.');
else {
  try { schema = JSON.parse(m[1]); } catch (e) { err('السكيما مو JSON سليم: ' + e.message); }
}
if (schema) {
  if (!schema.name) err('السكيما ناقصها "name".');
  const ids = new Set();
  for (const s of schema.settings || []) {
    if (!s.id && !['header', 'paragraph'].includes(s.type)) err(`إعداد بدون id (النوع ${s.type}).`);
    if (s.id && ids.has(s.id)) err(`id مكرر في الإعدادات: ${s.id}`);
    if (s.id) ids.add(s.id);
    if (!s.type) err(`الإعداد ${s.id} ناقصه type.`);
  }
  const used = [...body.matchAll(/section\.settings\.([A-Za-z0-9_]+)/g)].map((x) => x[1]);
  for (const u of new Set(used)) if (!ids.has(u)) err(`section.settings.${u} مستخدم بس مو موجود في السكيما.`);
  const btypes = new Set();
  for (const b of schema.blocks || []) {
    if (btypes.has(b.type)) err(`نوع بلوك مكرر: ${b.type}`);
    btypes.add(b.type);
    const bids = new Set();
    for (const s of b.settings || []) { if (s.id && bids.has(s.id)) err(`id مكرر في البلوك ${b.type}: ${s.id}`); if (s.id) bids.add(s.id); }
  }
}

// ٢) صياغة Liquid
const engine = new Liquid({ strictFilters: false, strictVariables: false, lenientIf: true });
// وسوم Zoho/Shopify الخاصة: نسجلها عشان ما تطلع خطأ كاذب
for (const t of ['style', 'stylesheet', 'javascript', 'form', 'paginate']) {
  engine.registerTag(t, {
    parse(tok, rem) {
      this.tpls = [];
      const stream = this.liquid.parser.parseStream(rem);
      stream.on('tag:end' + t, () => stream.stop()).on('template', (x) => this.tpls.push(x))
        .on('end', () => { throw new Error(`{% ${t} %} بدون {% end${t} %}`); });
      stream.start();
    },
    * render(ctx, emitter) { yield this.liquid.renderer.renderTemplates(this.tpls, ctx, emitter); },
  });
}
let tpl = null;
try { tpl = engine.parse(body); } catch (e) { err('صياغة Liquid: ' + e.message.split('\n')[0]); }

// ٣) ألوان برا الهوية
const hexes = [...new Set((src.match(/#[0-9A-Fa-f]{6}\b/g) || []).map((h) => h.toUpperCase()))];
const off = hexes.filter((h) => !BRAND.includes(h));
if (off.length) warn('ألوان برا هوية كوخ روزا: ' + off.join(' '));
if (/<img(?![^>]*\balt=)/i.test(body)) warn('في <img> بدون alt (يضر SEO وسهولة الاستخدام).');
if (/<img(?![^>]*\bloading=)/i.test(body)) warn('في <img> بدون loading="lazy" (إلا صورة البنر الأولى).');

// ٤) معاينة اختيارية
const dataFile = opt('--render');
if (tpl && dataFile) {
  const data = JSON.parse(fs.readFileSync(dataFile, 'utf8'));
  if (schema && !data.section) data.section = { settings: Object.fromEntries((schema.settings || []).filter((s) => s.id).map((s) => [s.id, s.default ?? ''])) };
  const html = await engine.render(tpl, data);
  const out = file.replace(/\.liquid$/, '') + '.preview.html';
  fs.writeFileSync(out, `<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link href="https://fonts.googleapis.com/css2?family=Baloo+Bhaijaan+2:wght@400;600;800&display=swap" rel="stylesheet"><style>body{margin:0;font-family:'Baloo Bhaijaan 2',sans-serif;background:#FFF9F2}</style><body>${html}</body></html>`);
  console.log('المعاينة: ' + out);
  const png = opt('--png');
  if (png) {
    const chrome = process.env.CHROME_PATH || 'google-chrome';
    execFileSync(chrome, ['--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--window-size=390,1200', `--screenshot=${path.resolve(png)}`, 'file://' + path.resolve(out)], { stdio: 'ignore' });
    console.log('الصورة: ' + png);
  }
}
console.log(errors ? `النتيجة: ${errors} خطأ، ${warns} تنبيه. صلحها قبل الرفع.` : `النتيجة: سليم (${warns} تنبيه).`);
process.exit(errors ? 1 : 0);
