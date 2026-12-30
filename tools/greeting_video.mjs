#!/usr/bin/env node
// greeting_video.mjs: بطاقة تهنئة **متحركة** (فيديو MP4 قصير) لكل سطر في ملف CSV.
// مثال: «رمضان كريم» باسم كل زبون أو كل عائلة، تهنئة عيد من محل لزباينه، دعوة قرقاعون باسم الطفل.
//
// مجاني وعلى الجهاز: Playwright + كروم (موجودين) + ffmpeg. بلا نت ولا مفتاح.
// الفكرة: القالب HTML فيه حركة CSS عادية، والأداة توقف الحركة وتصور كل فريم بالضبط (ما في تقطيع
// حتى لو الجهاز بطيء)، وبعدين تحط مؤثرات صوت من sfx_gen.py أو موسيقى، وتضبط الصوت على -14 LUFS.
//
// الاستخدام:
//   node tools/greeting_video.mjs قالب.html أسماء.csv -o طلع/ [--music ملف.mp3] [--fps 30] [--sheet]
//   node tools/greeting_video.mjs قالب.html --one "name=عائلة بوعلي" "from=كوخ روزا" -o طلع/
// القالب: مثل قوالب batch_cards.mjs ({{اسم_العمود}} يتبدل، .fit يصغر الخط الطويل)، وفوقها:
//   <meta name="video" content="1080x1920,6">           المقاس والمدة بالثواني
//   <meta name="sfx" content="0.2:chime,1.4:sparkle">   مؤثرات صوت في أوقات معينة (أسماء sfx_gen.py، أو أي صوت من sfx_kit.py مثل writing-chalk-write أو طباشير)
// قالب جاهز: tools/cards_templates/ramadan_greeting_video.html (أعمدة: name, from, logo اختياري)

import fs from 'fs';
import os from 'os';
import path from 'path';
import { spawn, spawnSync } from 'child_process';
import { createRequire } from 'module';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
let chromium;
for (const p of ['/opt/node-tools/node_modules/playwright', 'playwright']) {
  try { ({ chromium } = require(p)); break; } catch (e) {}
}
if (!chromium) { console.error('playwright مو موجود (يدور في /opt/node-tools/node_modules)'); process.exit(1); }
const HERE = path.dirname(fileURLToPath(import.meta.url));

// ---------- الخيارات ----------
const args = process.argv.slice(2);
const flag = (n) => { const i = args.indexOf(n); if (i < 0) return false; args.splice(i, 1); return true; };
const opt = (n, d) => { const i = args.indexOf(n); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const wantSheet = flag('--sheet');
const music = opt('--music', '');
const fps = parseInt(opt('--fps', '30'));
const outDir = path.resolve(opt('-o', 'greetings_out'));
const oneIdx = args.indexOf('--one');
let oneRow = null;
if (oneIdx >= 0) {
  oneRow = Object.fromEntries(args.splice(oneIdx).slice(1).map((kv) => { const j = kv.indexOf('='); return [kv.slice(0, j), kv.slice(j + 1)]; }));
}
const [tplPath, csvPath] = args;
if (!tplPath || (!csvPath && !oneRow)) {
  console.error('الاستخدام: node tools/greeting_video.mjs قالب.html أسماء.csv -o طلع/ [--music ملف] [--sheet]\n' +
    '   أو: node tools/greeting_video.mjs قالب.html --one "name=الاسم" "from=المرسل" -o طلع/');
  process.exit(1);
}

// ---------- CSV ----------
function parseCSV(text) {
  text = text.replace(/^\uFEFF/, '');
  const rows = []; let row = [], cur = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"' && text[i + 1] === '"') { cur += '"'; i++; }
      else if (c === '"') q = false; else cur += c;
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
const safeName = (s) => String(s).replace(/[\\/:*?"<>|\s]+/g, '_').replace(/^_+|_+$/g, '') || 'card';

const tpl = fs.readFileSync(tplPath, 'utf8');
const { head, rows } = oneRow ? { head: Object.keys(oneRow), rows: [oneRow] } : parseCSV(fs.readFileSync(csvPath, 'utf8'));
const mv = tpl.match(/<meta\s+name=["']video["']\s+content=["'](\d+)x(\d+),([\d.]+)["']/i);
const W = mv ? +mv[1] : 1080, H = mv ? +mv[2] : 1920, DUR = mv ? +mv[3] : 6;
const ms = tpl.match(/<meta\s+name=["']sfx["']\s+content=["']([^"']+)["']/i);
const hits = ms ? ms[1].split(',').map((x) => { const [t, n] = x.trim().split(':'); return { t: +t, n }; }) : [];
const needed = [...new Set([...tpl.matchAll(/\{\{\s*([^}\s]+)\s*\}\}/g)].map((x) => x[1]))];
const missing = needed.filter((n) => !head.includes(n));
if (missing.length) console.warn('تنبيه: هالأعمدة في القالب بس مو في البيانات (بتطلع فاضية): ' + missing.join('، '));

fs.mkdirSync(outDir, { recursive: true });
const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'greet_'));

// ---------- الأصوات (مرة وحدة لكل الدفعة) ----------
const sfxFiles = [];
for (const [k, h] of hits.entries()) {
  const f = path.join(tmpDir, `s${k}.wav`);
  const r = spawnSync('python3', ['-c', `import sys; sys.path.insert(0, ${JSON.stringify(HERE)}); import sfx_gen; sfx_gen.save(sfx_gen.SOUNDS[${JSON.stringify(h.n)}](), ${JSON.stringify(f)})`]);
  if (r.status === 0) { sfxFiles.push({ f, t: h.t }); continue; }
  // مو من sfx_gen؟ نجرب مكتبة SFX Kit الحقيقية (CC0) عن طريق sfx_kit.py، ونبدي الصوت قبل اللحظة بنقطة تزامنه
  const k2 = spawnSync('python3', [path.join(HERE, 'sfx_kit.py'), 'path', h.n], { encoding: 'utf8' });
  if (k2.status === 0) { const [kf, sync] = k2.stdout.trim().split('\t'); sfxFiles.push({ f: kf, t: Math.max(0, h.t - (+sync || 0)) }); }
  else console.warn('مؤثر مو موجود: ' + h.n);
}

const fitJS = `
  for (const el of document.querySelectorAll('.fit')) {
    let fs = parseFloat(getComputedStyle(el).fontSize), n = 0;
    el.style.whiteSpace = el.style.whiteSpace || 'nowrap';
    while (el.scrollWidth > el.clientWidth + 1 && fs > 8 && n++ < 300) { fs -= 1; el.style.fontSize = fs + 'px'; }
  }`;

const browser = await chromium.launch({
  executablePath: ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find((f) => fs.existsSync(f)),
  args: ['--allow-file-access-from-files'],
});
const page = await browser.newPage({ viewport: { width: W, height: H } });
const tplDir = path.dirname(path.resolve(tplPath));
const used = new Set(), outs = [];
const N = Math.round(DUR * fps);
const t0 = Date.now();

for (let i = 0; i < rows.length; i++) {
  const r = rows[i];
  // اللوقو: مسار ملف يتحول لرابط file:// عشان القالب يقراه
  if (r.logo && !/^(file|https?|data):/.test(r.logo)) r.logo = 'file://' + path.resolve(r.logo);
  let html = tpl.replace(/\{\{\s*([^}\s]+)\s*\}\}/g, (_, k) => esc(r[k] ?? ''));
  const baseTag = `<base href="file://${tplDir}/">`;
  html = html.includes('<head>') ? html.replace('<head>', '<head>' + baseTag) : baseTag + html;
  const tmp = path.join(tmpDir, 'card.html');
  fs.writeFileSync(tmp, html);
  await page.goto('file://' + tmp, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(fitJS);
  // نوقف كل الحركات، وبعدين نحرّك الوقت بإيدنا فريم فريم
  await page.evaluate(() => document.getAnimations().forEach((a) => a.pause()));

  let name = String(i + 1).padStart(2, '0') + '_' + safeName(r[head[0]]);
  while (used.has(name)) name += '_';
  used.add(name);
  const silent = path.join(tmpDir, 'v.mp4');
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((res) => ff.on('close', res));
  for (let f = 0; f < N; f++) {
    const tms = (f / fps) * 1000;
    await page.evaluate((t) => document.getAnimations().forEach((a) => { a.currentTime = t; }), tms);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92, clip: { x: 0, y: 0, width: W, height: H } });
    if (!ff.stdin.write(buf)) await new Promise((res) => ff.stdin.once('drain', res));
  }
  ff.stdin.end();
  if (await done) { console.error('ffmpeg فشل'); process.exit(1); }

  // الصوت: مؤثرات في أوقاتها + موسيقى اختيارية، وبعدين -14 LUFS
  const ins = ['-i', silent, '-f', 'lavfi', '-t', String(DUR), '-i', 'anullsrc=r=48000:cl=stereo'];
  const fc = [];
  const mix = ['[1:a]'];
  sfxFiles.forEach((s, k) => {
    ins.push('-i', s.f);
    const d = Math.round(s.t * 1000);
    fc.push(`[${k + 2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.7,adelay=${d}|${d}[s${k}]`);
    mix.push(`[s${k}]`);
  });
  if (music) {
    ins.push('-stream_loop', '-1', '-i', music);
    const k = sfxFiles.length + 2;
    fc.push(`[${k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:${DUR},afade=t=in:d=0.4,afade=t=out:st=${Math.max(DUR - 1.2, 0)}:d=1.2,volume=0.45[m]`);
    mix.push('[m]');
  }
  fc.push(`${mix.join('')}amix=inputs=${mix.length}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]`);
  const out = path.join(outDir, name + '.mp4');
  const r2 = spawnSync('ffmpeg', ['-y', '-v', 'error', ...ins, '-filter_complex', fc.join(';'), '-map', '0:v', '-map', '[a]',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', String(DUR), '-movflags', '+faststart', out], { stdio: 'inherit' });
  if (r2.status) { console.error('ffmpeg فشل في الصوت'); process.exit(1); }
  outs.push(out);
  console.log(`  ${i + 1}/${rows.length} ✓ ${path.basename(out)}`);
}
await browser.close();

// صورة مراجعة: لقطة من نص كل فيديو وآخره
if (wantSheet && outs.length) {
  const shots = [];
  for (const [k, o] of outs.entries()) {
    const j = path.join(tmpDir, `sh${k}.jpg`);
    spawnSync('ffmpeg', ['-y', '-v', 'error', '-ss', String(DUR * 0.85), '-i', o, '-frames:v', '1', '-vf', 'scale=270:-2', j]);
    shots.push(j);
  }
  const cols = Math.min(shots.length, 5);
  const inp = shots.flatMap((s) => ['-i', s]);
  const lay = shots.map((_, k) => `${(k % cols) * 270}_${Math.floor(k / cols) * Math.round(270 * H / W)}`).join('|');
  spawnSync('ffmpeg', ['-y', '-v', 'error', ...inp, '-filter_complex',
    shots.length > 1 ? `xstack=inputs=${shots.length}:layout=${lay}:fill=white` : 'null',
    path.join(outDir, '_sheet.jpg')], { stdio: 'inherit' });
  console.log('صورة المراجعة: ' + path.join(outDir, '_sheet.jpg'));
}
fs.rmSync(tmpDir, { recursive: true, force: true });
console.log(`تم: ${outs.length} فيديو في ${outDir} (${((Date.now() - t0) / 1000).toFixed(0)} ثانية)`);
