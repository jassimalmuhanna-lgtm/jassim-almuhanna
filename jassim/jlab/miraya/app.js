// المراية السحرية: كل شي يصير داخل الجوال، ولا صورة تنرسل.
const $ = s => document.querySelector(s);
const WA = 'https://wa.me/97333422488?text=' + encodeURIComponent('هلا جي لاب، جربت المراية السحرية وأبي مراية لمحلي');
$('#wa').href = WA;

// w = عرض القطعة بالنسبة لعرض الوجه، ax/ay = نقطة التعليق داخل الصورة
const CH = {
  mrj:   { name: 'مستر جي', hint: 'ارفع حواجبك 💡', beret: { src: 'mrj-beret', w: 1.72, ax: 250, ay: 172 }, beard: true },
  msj:   { name: 'مس جي',   hint: 'ارفع حواجبك 💡', beret: { src: 'msj-beret', w: 1.74, ax: 245, ay: 158 } },
  abu:   { name: 'أبو خلف', hint: 'ابتسم له 😼',    beret: { src: 'abu-beret', w: 1.84, ax: 400, ay: 262 }, muzzle: 'abu-muzzle' },
  zatni: { name: 'الزتني',  hint: 'افتح حلجك 😮',   beret: { src: 'zatni-beret', w: 1.69, ax: 330, ay: 232 }, muzzle: 'zatni-muzzle' },
};
const IMG = {};
let who = 'mrj', lm = null, video = null, still = null, running = false, xray = false, faces = [], fx = [], shotBlob = null, shotUrl = null;

/* ---------- تحميل ---------- */
const load = n => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(n)); i.src = `img/${n}.webp`; });
// ظل خفيف مخبوز مع القطعة عشان تبين راكبة على الراس صج
function bake(img, blur, dy, alpha) {
  const p = blur * 2 + dy, c = document.createElement('canvas'); c.width = img.width + p * 2; c.height = img.height + p * 2;
  const g = c.getContext('2d'); g.shadowColor = `rgba(20,8,0,${alpha})`; g.shadowBlur = blur; g.shadowOffsetY = dy; g.drawImage(img, p, p); c.pad = p; c.sw = img.width; return c;
}
async function art() {
  const n = ['mrj-beret', 'msj-beret', 'abu-beret', 'zatni-beret', 'glasses', 'mrj-goatee', 'abu-muzzle', 'zatni-muzzle', 'logo'];
  const a = await Promise.all(n.map(load));
  n.forEach((k, i) => IMG[k] = /beret/.test(k) ? bake(a[i], 16, 12, .5) : k === 'glasses' ? bake(a[i], 7, 9, .45) : Object.assign(bake(a[i], 0, 0, 0)));
}
async function brain() {
  const { FaceLandmarker } = await import('./lib/vision_bundle.mjs');
  const files = { wasmLoaderPath: 'lib/vision_wasm_internal.js', wasmBinaryPath: 'lib/vision_wasm_internal.wasm' };
  const mk = delegate => FaceLandmarker.createFromOptions(files, { baseOptions: { modelAssetPath: 'lib/face_landmarker.task', delegate }, runningMode: 'VIDEO', numFaces: 2, outputFaceBlendshapes: true });
  try { lm = await mk('GPU'); } catch (e) { console.warn('GPU', e); lm = await mk('CPU'); }
  mesh = FaceLandmarker.FACE_LANDMARKS_TESSELATION;
}
let mesh = [];
const ready = Promise.all([art(), brain(), document.fonts?.load('800 40px Baloo', 'مياو')]);
ready.catch(e => { console.error(e); msg('المراية ما تحمّلت. تأكد من النت وحدّث الصفحة.'); });

/* ---------- صوت ---------- */
let ac; const SND = {};
function audio() {
  if (ac) return ac.resume();
  try {
    ac = new (window.AudioContext || window.webkitAudioContext)(); ac.resume();
    ['abu', 'zatni', 'pop', 'ding', 'click'].forEach(async n => { try { SND[n] = await ac.decodeAudioData(await (await fetch(`snd/${n}.mp3`)).arrayBuffer()); } catch (e) { console.warn(n, e); } });
  } catch (e) { console.warn(e); }
}
function play(n, v = .8) { if (!ac || !SND[n]) return; const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = SND[n]; g.gain.value = v; s.connect(g).connect(ac.destination); s.start(); }

/* ---------- واجهة ---------- */
const msg = t => { $('#msg').textContent = t || ''; };
const say = t => { $('#say span').textContent = t; $('#say span').hidden = !t; };
for (const k in CH) {
  const b = document.createElement('button'); b.dataset.k = k; b.setAttribute('aria-pressed', k === who);
  b.innerHTML = `<img src="img/t-${k}.webp" alt="">${CH[k].name}`; b.onclick = () => pick(k); $('#who').append(b);
}
function pick(k) {
  who = k; fx = []; faces.forEach(f => { f.born = still ? 0 : performance.now(); f.on = false; f.t = 0; });
  document.querySelectorAll('#who button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k)); play('pop');
  if (still) paintStill();
}
$('#eye').onclick = e => { xray = !xray; e.currentTarget.setAttribute('aria-pressed', xray); play('pop'); if (still) paintStill(); };

function busy(on) { $('#go').disabled = $('#up').disabled = on; $('#go').textContent = on ? 'لحظة…' : 'افتح المراية'; }
$('#go').onclick = async () => {
  audio(); msg(); busy(true);
  try {
    if (!navigator.mediaDevices?.getUserMedia) throw Object.assign(new Error('no camera api'), { name: 'NoApi' });
    const st = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 720 } } });
    video = document.createElement('video'); video.playsInline = true; video.muted = true; video.srcObject = st;
    await video.play(); await ready;
    still = null; faces = []; open_();
  } catch (e) {
    console.error(e); stopCam();
    msg(e.name === 'NotAllowedError' ? 'الكاميرا مقفولة. اسمح لها من إعدادات المتصفح، أو اختر صورة.'
      : e.name === 'NoApi' ? 'افتح الرابط من Safari أو Chrome، أو اختر صورة.'
      : 'الكاميرا ما اشتغلت. جرّب مرة ثانية، أو اختر صورة.');
  }
  busy(false);
};
function stopCam() { video?.srcObject?.getTracks().forEach(t => t.stop()); video = null; }
$('#up').onclick = () => { audio(); $('#file').click(); };
$('#file').onchange = async e => {
  const f = e.target.files[0]; e.target.value = ''; if (!f) return; msg(); busy(true);
  try {
    await ready; const url = URL.createObjectURL(f), i = new Image(); i.src = url; await i.decode(); URL.revokeObjectURL(url);
    const k = Math.min(1, 1600 / Math.max(i.naturalWidth, i.naturalHeight)), c = document.createElement('canvas');
    c.width = i.naturalWidth * k; c.height = i.naturalHeight * k; c.getContext('2d').drawImage(i, 0, 0, c.width, c.height);
    faces = []; stopCam(); for (let n = 0; n < 4; n++) detect(c); // الوضع الحي يحتاج كم لقطة يثبت
    if (!faces.length) { msg('ما لقيت وجه في الصورة. جرّب صورة أوضح.'); } else { faces.forEach(f => f.born = 0); still = c; open_(); }
  } catch (err) { console.error(err); msg('ما قدرت أفتح الصورة. جرّب وحدة ثانية.'); }
  busy(false);
};
function open_() {
  $('#start').hidden = true; $('#result').hidden = true; $('#live').hidden = false; say(''); play('ding', .5);
  if (still) return paintStill();
  if (!running) { running = true; requestAnimationFrame(loop); }
}

/* ---------- تتبع الوجه ---------- */
let lastTs = 0;
const SMILE = f => (f.b.mouthSmileLeft + f.b.mouthSmileRight) / 2;
function detect(src) {
  const ts = Math.max(performance.now(), lastTs + 1); lastTs = ts;
  const r = lm.detectForVideo(src, ts), used = new Set();
  faces = r.faceLandmarks.map((p, i) => {
    const b = {}; r.faceBlendshapes[i]?.categories.forEach(c => b[c.categoryName] = c.score);
    // نفس الوجه من اللقطة اللي قبل؟ نعّم الحركة
    const old = faces.find(o => !used.has(o) && Math.hypot(o.p[1].x - p[1].x, o.p[1].y - p[1].y) < .14);
    if (!old) return { p, b, born: ts, on: false, t: 0 };
    used.add(old);
    const mv = Math.hypot(old.p[1].x - p[1].x, old.p[1].y - p[1].y), k = Math.min(1, .45 + mv * 45);
    return { ...old, b, p: p.map((q, j) => ({ x: old.p[j].x + (q.x - old.p[j].x) * k, y: old.p[j].y + (q.y - old.p[j].y) * k, z: old.p[j].z + (q.z - old.p[j].z) * k })) };
  });
}
// ردة الفعل: حركة وجهك تصير زر
function react(f, now) {
  const v = who === 'abu' ? SMILE(f) : who === 'zatni' ? f.b.jawOpen : f.b.browInnerUp;
  const hi = who === 'abu' ? .5 : who === 'zatni' ? .4 : .45;
  if (!f.on && v > hi && now - f.t > 1300) {
    f.on = true; f.t = now; const cat = who === 'abu' || who === 'zatni';
    play(cat ? who : 'ding'); fx.push({ f: who, t: now, x: f.p[10].x, y: f.p[10].y, w: Math.abs(f.p[454].x - f.p[234].x), text: who === 'abu' ? 'ماااو!' : who === 'zatni' ? 'مياو!' : '💡 فكرة!' });
  } else if (f.on && v < hi * .6) f.on = false;
}

/* ---------- الرسم ---------- */
function paint(g, W, H, src, mirror, now, clean) {
  const sw = src.videoWidth || src.width, sh = src.videoHeight || src.height, cover = Math.max(W / sw, H / sh), k = mirror ? cover : Math.min(cover, Math.min(W / sw, H / sh) * 1.34), dw = sw * k, dh = sh * k, ox = (W - dw) / 2, oy = (H - dh) / 2;
  g.setTransform(1, 0, 0, 1, 0, 0); if (k < cover) backdrop(g, W, H, src, sw * cover, sh * cover); g.save(); if (mirror) { g.translate(W, 0); g.scale(-1, 1); } g.drawImage(src, ox, oy, dw, dh); g.restore();
  const at = q => ({ x: mirror ? W - (ox + q.x * dw) : ox + q.x * dw, y: oy + q.y * dh, z: q.z * dw });
  for (const f of faces) { const P = i => at(f.p[i]); if (xray && !clean) wires(g, f, at); wear(g, f, P, now); }
  g.setTransform(1, 0, 0, 1, 0, 0);
  for (const e of fx) {
    const a = (now - e.t) / 1100; if (a <= 0 || a > 1) continue; const q = at(e), s = W * .15 * (a < .15 ? a / .15 * 1.15 : a > .85 ? (1 - a) / .15 : 1.15 - Math.min(.15, a - .15));
    g.save(); g.font = `800 ${s}px Baloo, sans-serif`; g.textAlign = 'center'; g.direction = 'rtl'; g.lineJoin = 'round';
    const w = g.measureText(e.text).width / 2 + W * .03, x = Math.min(W - w, Math.max(w, q.x)), y = Math.max(H * .22, q.y - e.w * dw * 1.05) - a * H * .04;
    g.lineWidth = s * .2; g.strokeStyle = '#0A1633'; g.strokeText(e.text, x, y); g.fillStyle = '#FF7A1A'; g.fillText(e.text, x, y); g.restore();
  }
  fx = fx.filter(e => now - e.t < 1100);
}
// صورة بالعرض؟ نعبّي الفراغ بنسخة مغبّشة منها
function backdrop(g, W, H, src, w, h) {
  const t = document.createElement('canvas'); t.width = 18; t.height = Math.max(2, Math.round(18 * h / w)); t.getContext('2d').drawImage(src, 0, 0, t.width, t.height);
  g.imageSmoothingQuality = 'high'; g.drawImage(t, (W - w) / 2, (H - h) / 2, w, h); g.fillStyle = 'rgba(10,22,51,.55)'; g.fillRect(0, 0, W, H);
}
function axes(P) {
  let a = P(234), b = P(454); if (a.x > b.x) [a, b] = [b, a];
  const w = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z), r = { x: (b.x - a.x) / w, y: (b.y - a.y) / w }, t = P(10), c = P(152), h = Math.hypot(c.x - t.x, c.y - t.y, c.z - t.z);
  const d = { x: (c.x - t.x) / h, y: (c.y - t.y) / h }, l = Math.hypot(r.x, r.y) || 1; // d: لتحت على الوجه
  const flat = { x: -r.y / l, y: r.x / l };                                           // لتحت بدون ميلان الراس (للبيريه)
  return { w, h, r, d, flat, roll: Math.atan2(r.y, r.x) };
}
// يلصق صورة على الوجه: الميلان والدوران يجون من محاور الوجه نفسه
function put(g, img, w, ax, ay, o, r, d, sy) {
  const s = w / img.sw; sy = sy || s; g.setTransform(r.x * s, r.y * s, d.x * sy, d.y * sy, o.x, o.y); g.drawImage(img, -ax - img.pad, -ay - img.pad);
}
const mix = (a, b, t = .5) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
function wear(g, f, P, now) {
  const c = CH[who], A = axes(P), age = Math.min(1, (now - f.born) / 420), drop = 1 - (1 - (1 - age) ** 3); // البيريه ينزل على الراس
  if (c.beard) { const l = P(17), n = P(152), q = mix(l, n, .12), len = Math.hypot(n.x - l.x, n.y - l.y); put(g, IMG['mrj-goatee'], A.w * .56, 150, 22, q, A.r, A.d, len * 1.12 / 215); }
  if (c.muzzle) {
    const n = mix(P(1), P(2), .35), w = A.w * .5, wig = Math.sin(now / 90) * (f.on ? .09 : .015); whiskers(g, n, A, w, wig);
    put(g, IMG[c.muzzle], w, 157, 48, n, A.r, mix(A.d, A.flat, .4));
  }
  put(g, IMG.glasses, A.w * 1.04, 394, 146, mix(P(168), P(6), .55), A.r, mix(A.d, A.flat, .5));
  const t = P(10), up = A.w * (.07 + drop * 1.3), hop = f.on ? Math.abs(Math.sin((now - f.t) / 110)) * Math.max(0, 1 - (now - f.t) / 700) * .09 * A.w : 0;
  put(g, IMG[c.beret.src], A.w * c.beret.w, c.beret.ax, c.beret.ay, { x: t.x - A.flat.x * (up + hop), y: t.y - A.flat.y * (up + hop) }, A.r, A.flat);
}
function whiskers(g, n, A, w, wig) {
  g.setTransform(A.r.x * w, A.r.y * w, A.flat.x * w, A.flat.y * w, n.x, n.y); g.lineCap = 'round'; g.strokeStyle = '#fffdf8'; g.shadowColor = 'rgba(20,8,0,.45)'; g.shadowBlur = 4;
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) {
    const y = .12 + i * .055, e = -.08 + i * .15 + wig * s; g.lineWidth = .013 - i * .0012; g.beginPath(); g.moveTo(s * .3, y); g.quadraticCurveTo(s * .7, y - .07 + i * .02, s * (1.12 - Math.abs(i - 1.5) * .07), y + e); g.stroke();
  }
  g.shadowBlur = 0;
}
function wires(g, f, at) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.strokeStyle = 'rgba(255,160,80,.75)'; g.lineWidth = Math.max(1, g.canvas.width / 800); g.beginPath();
  for (const { start, end } of mesh) { const a = at(f.p[start]), b = at(f.p[end]); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); } g.stroke();
}

/* ---------- الحلقة الحية ---------- */
const V = $('#view'), G = V.getContext('2d', { alpha: false });
function size() { const r = Math.min(2, devicePixelRatio || 1), k = Math.min(1, 960 / (innerWidth * r)); const w = Math.round(innerWidth * r * k), h = Math.round(innerHeight * r * k); if (V.width !== w || V.height !== h) { V.width = w; V.height = h; } }
let lastFrame = -1;
function loop(now) {
  if (!video || $('#live').hidden) { running = false; return; }
  try {
    if (video.readyState >= 2 && video.currentTime !== lastFrame) { lastFrame = video.currentTime; detect(video); faces.forEach(f => react(f, now)); }
    size(); if (video.readyState >= 2) paint(G, V.width, V.height, video, true, now);
    say(!faces.length ? 'قرّب وجهك من المراية' : xray ? '٤٧٨ نقطة على وجهك' : CH[who].hint);
  } catch (e) { console.error(e); }
  requestAnimationFrame(loop);
}
function paintStill() { size(); fx = []; paint(G, V.width, V.height, still, false, performance.now()); say(xray ? '٤٧٨ نقطة على وجهك' : ''); }
addEventListener('resize', () => { if (still && !$('#live').hidden) paintStill(); });
document.addEventListener('visibilitychange', () => { if (!document.hidden) video?.play().catch(() => {}); });

/* ---------- الصورة: ستوري ١٠٨٠×١٩٢٠ ---------- */
$('#shot').onclick = () => {
  const src = still || video; if (!src) return; play('click', 1);
  $('#flash').classList.remove('go'); void $('#flash').offsetWidth; $('#flash').classList.add('go');
  const W = 1080, H = 1920, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  const keep = fx; paint(g, W, H, src, !still, performance.now(), true); fx = keep; g.setTransform(1, 0, 0, 1, 0, 0);
  const gr = g.createLinearGradient(0, H - 520, 0, H); gr.addColorStop(0, 'rgba(10,22,51,0)'); gr.addColorStop(.6, 'rgba(10,22,51,.86)'); gr.addColorStop(1, 'rgba(10,22,51,.96)'); g.fillStyle = gr; g.fillRect(0, H - 520, W, 520);
  g.drawImage(IMG.logo, W - 60 - 170, H - 330, 170, 170); g.textAlign = 'right'; g.direction = 'rtl'; g.fillStyle = '#FFF3E2'; g.font = '800 78px Baloo, sans-serif'; g.fillText('أنا ' + CH[who].name, W - 260, H - 252);
  g.fillStyle = '#FF9A4D'; g.font = '700 50px Baloo, sans-serif'; g.direction = 'ltr'; g.fillText('@jlab.bh', W - 260, H - 180);
  c.toBlob(b => { shotBlob = b; if (shotUrl) URL.revokeObjectURL(shotUrl); shotUrl = URL.createObjectURL(b); $('#pic').src = shotUrl; $('#result').hidden = false; $('#live').hidden = true; }, 'image/jpeg', .92);
};
$('#save').onclick = async () => {
  const f = new File([shotBlob], 'jlab-miraya.jpg', { type: 'image/jpeg' });
  if (navigator.canShare?.({ files: [f] })) { try { await navigator.share({ files: [f] }); return; } catch (e) { if (e.name === 'AbortError') return; console.warn(e); } }
  const a = document.createElement('a'); a.href = shotUrl; a.download = f.name; a.click();
};
$('#again').onclick = () => { if (still) { still = null; $('#result').hidden = true; $('#start').hidden = false; return; } open_(); };
