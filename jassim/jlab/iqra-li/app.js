const $ = s => document.querySelector(s);
const show = id => { for (const x of ['home', 'wait', 'done', 'about']) $('#' + x).hidden = x !== id; scrollTo(0, 0); };
const base = new URL('lib/', location.href).href;
let workers = {}, lines = [], lang = 'ar', at = -1, run = 0;

// ١. تنظيف الصورة: نشيل الظل ونعدّل الميلان
async function load(file) {
  const url = URL.createObjectURL(file), im = new Image(); im.src = url;
  try { await im.decode(); } finally { setTimeout(() => URL.revokeObjectURL(url), 5000); }
  const k = Math.min(2, 2200 / Math.max(im.naturalWidth, im.naturalHeight));
  const c = canvas(Math.round(im.naturalWidth * k), Math.round(im.naturalHeight * k)), g = c.getContext('2d', { willReadFrequently: true });
  g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, c.width, c.height); return c;
}
function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function clean(src) {
  const W = src.width, H = src.height, g = src.getContext('2d'), d = g.getImageData(0, 0, W, H), p = d.data, n = W * H, a = new Uint8Array(n);
  for (let i = 0; i < n; i++) a[i] = (p[i * 4] * 77 + p[i * 4 + 1] * 150 + p[i * 4 + 2] * 29) >> 8;
  // ضوء الورقة: أفتح نقطة في كل مربع، وبعدها تنعيم
  const B = 16, w = Math.ceil(W / B), h = Math.ceil(H / B); let m = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const hist = new Uint16Array(256); let c = 0;
    for (let j = y * B; j < Math.min(H, y * B + B); j++) for (let i = x * B; i < Math.min(W, x * B + B); i++) { hist[a[j * W + i]]++; c++; }
    let v = 255, s = 0; while (v > 0 && (s += hist[v]) < c * .1) v--; m[y * w + x] = v;
  }
  const pass = (r, f) => { const o = new Float32Array(w * h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let v = 0, c = 0; for (let j = Math.max(0, y - r); j <= Math.min(h - 1, y + r); j++) for (let i = Math.max(0, x - r); i <= Math.min(w - 1, x + r); i++) { v = f ? Math.max(v, m[j * w + i]) : v + m[j * w + i]; c++; } o[y * w + x] = f ? v : v / c; } m = o; };
  pass(2, true); pass(2, false);
  const b = new Uint8Array(n);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let s = 0, c = 0; for (let j = Math.max(0, y - 1); j <= Math.min(H - 1, y + 1); j++) for (let i = Math.max(0, x - 1); i <= Math.min(W - 1, x + 1); i++) { s += a[j * W + i]; c++; }
    const fx = Math.max(0, Math.min(w - 1, x / B - .5)), fy = Math.max(0, Math.min(h - 1, y / B - .5)), x0 = fx | 0, y0 = fy | 0, x1 = Math.min(w - 1, x0 + 1), y1 = Math.min(h - 1, y0 + 1), u = fx - x0, v = fy - y0;
    const l = (m[y0 * w + x0] * (1 - u) + m[y0 * w + x1] * u) * (1 - v) + (m[y1 * w + x0] * (1 - u) + m[y1 * w + x1] * u) * v;
    b[y * W + x] = Math.max(0, Math.min(255, (s / c / Math.max(30, l) - .25) / .6 * 255));
  }
  desk(b, W, H);
  for (let i = 0; i < n; i++) p[i * 4] = p[i * 4 + 1] = p[i * 4 + 2] = b[i];
  g.putImageData(d, 0, 0);
  const ang = tilt(src), o = canvas(W + 60, H + 60), q = o.getContext('2d');
  q.fillStyle = '#fff'; q.fillRect(0, 0, o.width, o.height); q.translate(o.width / 2, o.height / 2); q.rotate(ang); q.drawImage(src, -W / 2, -H / 2); return o;
}
// نمسح سواد الطاولة حول الورقة: كتلة كبيرة ومصمتة، مو كلام
function desk(b, W, H) {
  const B = 12, w = Math.ceil(W / B), h = Math.ceil(H / B), m = new Float32Array(w * h), seen = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let s = 0, c = 0; for (let j = y * B; j < Math.min(H, y * B + B); j += 2) for (let i = x * B; i < Math.min(W, x * B + B); i += 2) { s += b[j * W + i]; c++; } m[y * w + x] = s / c; }
  for (let k = 0; k < m.length; k++) {
    if (seen[k] || m[k] > 225) continue;
    const q = [k]; seen[k] = 1; let x0 = w, x1 = 0, y0 = h, y1 = 0, s = 0;
    for (let i = 0; i < q.length; i++) { const x = q[i] % w, y = q[i] / w | 0; s += m[q[i]]; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
      for (const [u, v] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) if (u >= 0 && v >= 0 && u < w && v < h && !seen[v * w + u] && m[v * w + u] <= 225) { seen[v * w + u] = 1; q.push(v * w + u); } }
    const rim = x0 < 4 || y0 < 4 || x1 > w - 5 || y1 > h - 5 || (x1 - x0 > w * .6 && y1 - y0 > h * .6);
    if (!rim || (x1 - x0 < w * .3 && y1 - y0 < h * .3) || s / q.length > 190) continue;
    for (const c of q) { const x = c % w, y = c / w | 0; for (let j = Math.max(0, (y - 1) * B); j < Math.min(H, (y + 2) * B); j++) b.fill(255, j * W + Math.max(0, (x - 1) * B), j * W + Math.min(W, (x + 2) * B)); }
  }
}
function tilt(src) {
  const k = 700 / Math.max(src.width, src.height), w = Math.round(src.width * k), h = Math.round(src.height * k), c = canvas(w, h), g = c.getContext('2d');
  g.drawImage(src, 0, 0, w, h); const p = g.getImageData(0, 0, w, h).data, pts = [];
  for (let y = h * .04 | 0; y < h * .96; y++) for (let x = w * .06 | 0; x < w * .94; x++) if (p[(y * w + x) * 4] < 130) pts.push(x - w / 2, y - h / 2);
  let best = -1, ang = 0;
  for (let a = -10; a <= 10; a += .25) {
    const r = a * Math.PI / 180, s = Math.sin(r), t = Math.cos(r), bins = new Float32Array(2 * (w + h)); let v = 0;
    for (let i = 0; i < pts.length; i += 2) bins[Math.round(pts[i] * s + pts[i + 1] * t + w + h)]++;
    for (let i = 1; i < bins.length; i++) v += (bins[i] - bins[i - 1]) ** 2;
    if (v > best) { best = v; ang = r; }
  }
  return ang;
}

// ٢. القراءة داخل الجوال: عربي وإنجليزي، والأوثق يفوز
async function worker(l) {
  return workers[l] ||= Tesseract.createWorker(l, 1, { workerPath: base + 'worker.min.js', corePath: base, langPath: base, workerBlobURL: false, logger: m => { if (m.status === 'recognizing text') $('#prog').value = (l === 'ara' ? 0 : .5) + m.progress / 2; } })
    .then(async w => { await w.setParameters({ tessedit_pageseg_mode: '3', preserve_interword_spaces: '0' }); return w; }).catch(e => { delete workers[l]; throw e; });
}
async function read(img, l) {
  const { data } = await (await worker(l)).recognize(img, {}, { blocks: true, text: false }), out = [];
  for (const b of data.blocks || []) for (const p of b.paragraphs) for (const n of p.lines) {
    const w = n.words.filter(w => w.text.trim() && /[\p{L}\p{N}]/u.test(w.text) && (w.confidence > 25 || /\p{N}/u.test(w.text) || w.text.length > 2));
    const letters = w.map(x => x.text).join('').match(/[\p{L}\p{N}]/gu)?.length || 0;
    if (letters > 1 && w.some(x => x.confidence > 50)) out.push({ y: n.bbox.y0, y1: n.bbox.y1, words: w.map(x => ({ t: x.text, c: x.confidence, sure: x.confidence >= 75 })), c: w.reduce((s, x) => s + x.confidence * x.text.length, 0), n: w.reduce((s, x) => s + x.text.length, 0) });
  }
  const n = out.reduce((s, x) => s + x.n, 0);
  return { lines: out, conf: n ? out.reduce((s, x) => s + x.c, 0) / n : 0, n };
}
// أسطر فاتت القارئ: ندوّر على حبر ما انقرا، ونقراه بروحه
async function missed(img, r, l) {
  const W = img.width, H = img.height, p = img.getContext('2d').getImageData(0, 0, W, H).data, bands = [], x0 = W * .1 | 0, x1 = W * .9 | 0;
  let s = -1, gap = 0;
  for (let y = 0; y <= H; y++) {
    let ink = 0; if (y < H) for (let x = x0; x < x1; x += 2) if (p[(y * W + x) * 4] < 110) ink++;
    if (ink > 2) { if (s < 0) s = y; gap = 0; } else if (s >= 0 && (++gap > 8 || y === H)) { bands.push([s, y - gap]); s = -1; gap = 0; }
  }
  const dark = (x, y) => p[(y * W + x) * 4] < 110;
  // الكلام حبره متقطع، وحافة الورقة خط واحد
  const wordy = (a, b) => { let top = 0; for (let y = a; y <= b; y += 2) { let c = 0; for (let x = x0 + 1; x < x1; x++) if (dark(x, y) && !dark(x - 1, y)) c++; top = Math.max(top, c); } return top >= 6; };
  const col = (x, a, b) => { for (let y = a; y <= b; y++) if (dark(x, y)) return true; return false; };
  const edge = (x, d, a, b) => { let last = x, e = x; while (e > W * .02 && e < W * .98 && Math.abs(e - last) < (b - a) * .9) { e += d; if (col(e, a, b)) last = e; } return last; };
  const lost = bands.filter(([a, b]) => b - a > 14 && b - a < 160 && a > H * .02 && b < H * .98 && !r.lines.some(l => Math.min(b, l.y1) - Math.max(a, l.y) > (b - a) * .3) && wordy(a, b)).slice(0, 12);
  let left = 0; const w = await worker(l); await w.setParameters({ tessedit_pageseg_mode: '7' });
  try {
    for (const [a, b] of lost) {
      const l0 = Math.max(0, edge(x0, -1, a, b) - 6), l1 = Math.min(W, edge(x1, 1, a, b) + 6); let q = { conf: 0 };
      for (const t of [44, 30, 64]) {
        const k = t / (b - a), c = canvas(Math.round((l1 - l0) * k) + 40, t + 40), g = c.getContext('2d');
        g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.imageSmoothingQuality = 'high'; g.drawImage(img, l0, a, l1 - l0, b - a, 20, 20, (l1 - l0) * k, t);
        const z = await read(c, l); if (z.conf > q.conf) q = z; if (q.conf > 80) break;
      }
      if (q.conf > 60) r.lines.push(...q.lines.map(l => ({ ...l, y: a, y1: b }))); else left++;
    }
  } finally { await w.setParameters({ tessedit_pageseg_mode: '3' }); }
  if (lost.length) r.lines.sort((a, b) => a.y - b.y); return left;
}
// الرقم ما ينقال إلا إذا القارئين الاثنين اتفقوا عليه
const digits = t => t.replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/٫/g, '.').match(/\d[\d.,:/-]*\d|\d/g) || [];
function check(win, ...both) {
  const all = both.map(r => new Set(r.lines.flatMap(l => l.words.flatMap(w => digits(w.t)))));
  both.forEach((r, i) => r.lines.forEach(l => l.words.forEach(w => { const d = digits(w.t); if (d.length) { w.sure = d.every(x => all[1 - i].has(x)) || (i === 1 && win === r && w.c >= 90); w.num = true; } })));
}
async function open(file) {
  if (!file) return; stop(); at = -1; $('#msg').hidden = true; $('#title').textContent = 'أقرا الورقة…'; $('#prog').value = 0; show('wait');
  try {
    let src; try { src = await load(file); } catch { return fail('ما قدرت أفتح الصورة. جرّب صورة ثانية.'); }
    const img = clean(src), ar = await read(img, 'ara'), en = await read(img, 'eng'), r = ar.conf >= en.conf ? ar : en;
    
    const left = r.n < 4 ? 0 : await missed(img, r, r === ar ? 'ara' : 'eng'); check(r, ar, en); window.last = { ar, en, left };
    if (r.n < 4 || r.conf < 60) return fail('الورقة مو واضحة. قرّب الجوال، وخل الضو قوي، وصوّر مرة ثانية.');
    lang = r === ar ? 'ar' : 'en'; lines = r.lines; draw(left); show('done');
  } catch (e) { console.error(e); fail('صار خلل. تأكد من النت وجرّب مرة ثانية.'); }
}
function fail(t) { $('#msg').textContent = t; $('#msg').hidden = false; show('home'); }

// ٣. العرض والصوت
function draw(left) {
  $('#src').hidden = true;
  const unsure = lines.some(l => l.words.some(w => !w.sure));
  $('#warn').textContent = left ? '⚠️ في سطر ما قدرت أقراه. شوف الورقة.' : unsure ? '⚠️ اللي تحته خط، مو متأكد منه. شوف الورقة.' : 'للمبالغ والأدوية، تأكد من الورقة.';
  $('#text').dir = lang === 'ar' ? 'rtl' : 'ltr'; $('#text').lang = lang;
  $('#text').replaceChildren(...lines.map((l, i) => {
    const b = document.createElement('button'); b.className = 'line'; if (l.lang) { b.lang = l.lang; b.dir = l.lang === 'en' ? 'ltr' : 'rtl'; }
    l.words.forEach((w, j) => { if (j) b.append(' '); if (w.sure) b.append(w.t); else { const u = document.createElement('u'); u.textContent = w.t; b.append(u); } });
    b.onclick = () => say(i); return b;
  }));
}
// الأرقام الطويلة تنقرا رقم رقم، عشان تنفهم
const spoken = t => t.replace(/(?<![\d.,٠-٩])[\d٠-٩]{6,}(?![\d.,٠-٩])/g, n => [...n].join(' '));
function voice(lang) {
  const v = speechSynthesis.getVoices().filter(v => v.lang.toLowerCase().startsWith(lang));
  return v.find(v => /premium|enhanced|natural/i.test(v.name + v.voiceURI)) || v.find(v => v.default) || v[0];
}
function say(i) {
  if (!('speechSynthesis' in window)) { $('#warn').textContent = 'جوالك ما يدعم الصوت.'; return; }
  const id = ++run; speechSynthesis.cancel(); at = i; $('#play').textContent = '⏸️ وقّف';
  const next = i => {
    if (id !== run) return; mark(i); if (i >= lines.length) return stop(); at = i;
    const u = window.utter = new SpeechSynthesisUtterance(spoken(lines[i].words.map(w => w.num && !w.sure ? (lang === 'ar' ? '، رقم مو واضح، ' : ', unclear number, ') : w.t).join(' '))), L = lines[i].lang || lang, v = voice(L);
    u.lang = L === 'ar' ? 'ar-SA' : 'en-US'; if (v) u.voice = v; u.rate = .8;
    u.onend = () => setTimeout(next, 250, i + 1);
    u.onerror = () => { if (id === run) { stop(); $('#warn').textContent = 'الصوت ما اشتغل. اضغط "اسمع" مرة ثانية.'; } };
    speechSynthesis.speak(u);
  };
  next(i);
}
function mark(i) { document.querySelectorAll('.line').forEach((l, j) => l.classList.toggle('on', i === j)); document.querySelectorAll('.line')[i]?.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
function stop() { run++; window.speechSynthesis?.cancel(); $('#play').textContent = '🔊 اسمع'; }
$('#play').onclick = () => { if ($('#play').textContent.includes('وقّف')) stop(); else say(at > 0 && at < lines.length - 1 && document.querySelector('.line.on') ? at : 0); };
let size = 0; $('#big').onclick = () => { size = (size + 1) % 3; document.documentElement.style.setProperty('--size', [30, 38, 48][size] + 'px'); $('#big').textContent = size === 2 ? 'صغّر الخط' : 'كبّر الخط'; };
$('#again').onclick = () => { stop(); at = -1; show('home'); };
// ٤. معلومات المنتج: نقرا الباركود داخل الجوال، ونرسل رقمه بس
const ALLERGY = { milk: 'حليب', nuts: 'مكسرات', peanuts: 'فول سوداني', gluten: 'جلوتين (قمح)', eggs: 'بيض', soybeans: 'صويا', fish: 'سمك', crustaceans: 'ربيان وقشريات', molluscs: 'محار ورخويات', 'sesame-seeds': 'سمسم', mustard: 'خردل', celery: 'كرفس', lupin: 'ترمس', 'sulphur-dioxide-and-sulphites': 'كبريتيت' };
let zx;
async function barcode(file) {
  zx ||= new Promise((ok, no) => { const s = document.createElement('script'); s.src = 'lib/zxing.js'; s.onload = ok; s.onerror = () => { zx = null; no(Error('zxing')); }; document.head.append(s); });
  await zx; ZXingWASM.prepareZXingModule({ overrides: { locateFile: f => base + f } });
  const c = await load(file), d = c.getContext('2d').getImageData(0, 0, c.width, c.height);
  return (await ZXingWASM.readBarcodes(d, { formats: ['EAN-13', 'EAN-8', 'UPC-A', 'UPC-E'], tryHarder: true, maxNumberOfSymbols: 1 }))[0]?.text;
}
async function product(file) {
  if (!file) return; stop(); at = -1; $('#msg').hidden = true; $('#title').textContent = 'أدوّر المنتج…'; $('#prog').removeAttribute('value'); show('wait');
  let code; try { code = await barcode(file); } catch (e) { console.error(e); return fail('ما قدرت أفتح الصورة. جرّب مرة ثانية.'); }
  if (!code) return fail('ما لقيت الباركود. قرّب الجوال من الخطوط السودا، وصوّر مرة ثانية.');
  let p; try {
    const r = await fetch(`https://world.openfoodfacts.org/api/v2/product/${code}.json?fields=product_name,product_name_ar,product_name_en,brands,quantity,ingredients_text_ar,ingredients_text_en,allergens_tags,traces_tags`, { signal: AbortSignal.timeout(15000), credentials: 'omit', referrerPolicy: 'no-referrer' });
    if (r.status !== 404 && !r.ok) throw Error(r.status); p = (await r.json()).product;
  } catch (e) { console.error(e); return fail('ما قدرت أوصل لمعلومات المنتج. تأكد من النت وجرّب مرة ثانية.'); }
  const name = p && (p.product_name_ar || p.product_name || p.product_name_en);
  if (!name) return fail('هالمنتج مو موجود عندنا. اضغط "صوّر الورقة" وصوّر ظهر العلبة، وأقراها لك.');
  const tags = t => [...new Set((t || []).map(x => ALLERGY[x.replace(/^..:/, '')] || x.replace(/^..:/, '').replace(/-/g, ' ')))].join('، ');
  const al = tags(p.allergens_tags), tr = tags(p.traces_tags), L = (t, lang = 'ar') => ({ lang, words: t.trim().split(/\s+/).map(t => ({ t, sure: true })) });
  const own = t => /[\u0600-\u06ff]/.test(t) ? 'ar' : 'en';
  lang = 'ar'; lines = [L('المنتج:'), L(name, own(name))];
  if (p.brands) lines.push(L('الشركة:'), L(p.brands, own(p.brands)));
  if (p.quantity) lines.push(L('الحجم: ' + p.quantity));
  lines.push(L(al ? 'فيه مسببات حساسية: ' + al : 'الحساسية: ما لقيت معلومة، وهذا ما يعني إنه خالي. اقرا العلبة.'));
  if (tr) lines.push(L('ممكن يكون فيه أثر من: ' + tr));
  const ing = p.ingredients_text_ar || p.ingredients_text_en; lines.push(L(ing ? 'المكونات:' : 'المكونات: ما لقيت معلومة.')); if (ing) lines.push(L(ing, p.ingredients_text_ar ? 'ar' : 'en'));
  draw(0); $('#warn').textContent = '⚠️ معلومات يكتبها الناس، وممكن تكون ناقصة أو قديمة. إذا عندك حساسية، اعتمد على العلبة.'; $('#src').hidden = false; show('done');
}
$('#prod').onchange = e => { const f = e.target.files[0]; e.target.value = ''; product(f); };
$('#info').onclick = () => show('about'); $('#back').onclick = () => show('home');
for (const s of ['#cam', '#pic']) $(s).onchange = e => { const f = e.target.files[0]; e.target.value = ''; open(f); };
addEventListener('pagehide', stop); window.speechSynthesis?.getVoices();
