// ٥. كاميرا الباركود: تمسح مباشرة داخل الجوال
let cam = null;
function closeScan() { cam?.stream?.getTracks().forEach(t => t.stop()); cam = null; $('#eye').srcObject = null; }
$('#scanBtn').onclick = async () => {
  const me = cam = {}; $('#scanMsg').textContent = 'أفتح الكاميرا…'; show('scan');
  try {
    if (!navigator.mediaDevices?.getUserMedia) throw Error('no camera');
    const s = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: { ideal: 'environment' }, width: { ideal: 1920 }, height: { ideal: 1080 } } });
    if (cam !== me) return s.getTracks().forEach(t => t.stop());
    me.stream = s; const v = $('#eye'); v.srcObject = s; await v.play(); await zxing(); if (cam !== me) return;
    $('#scanMsg').textContent = 'حط الخطوط السودا داخل المربع.';
    const c = canvas(1, 1), g = c.getContext('2d', { willReadFrequently: true }); let last = '', t0 = Date.now();
    while (cam === me) {
      if (v.videoWidth) {
        const k = Math.min(1, 1280 / Math.max(v.videoWidth, v.videoHeight)); c.width = v.videoWidth * k; c.height = v.videoHeight * k; g.drawImage(v, 0, 0, c.width, c.height);
        const r = (await ZXingWASM.readBarcodes(g.getImageData(0, 0, c.width, c.height), { formats: [...EAN, 'QRCode'], tryHarder: true, maxNumberOfSymbols: 1 }))[0];
        if (cam !== me) return;
        if (r?.text && r.text === last) { closeScan(); navigator.vibrate?.(80); return r.format.startsWith('QR') ? qr(r.text) : lookup(r.text); }  // نفس الرقم مرتين = أكيد
        last = r?.text || last; if (Date.now() - t0 > 12000) $('#scanMsg').textContent = 'قرّب أو بعّد الجوال شوي، وخل الضو قوي.';
      }
      await new Promise(r => setTimeout(r, 150));
    }
  } catch (e) {
    if (cam !== me) return; console.error(e); closeScan();
    fail(e.name === 'NotAllowedError' ? 'الكاميرا مقفلة. اسمح لها من إعدادات المتصفح، أو اختر صورة للباركود.' : 'الكاميرا ما اشتغلت. جرّب مرة ثانية، أو اختر صورة للباركود.', true);
  }
};
$('#scanStop').onclick = () => { closeScan(); show('home'); };
document.addEventListener('visibilitychange', () => { if (document.hidden && cam) { closeScan(); show('home'); } });
function qr(t) {
  let u = null; try { u = new URL(t); } catch {} const web = u && /^https?:$/.test(u.protocol), L = (t, lang = 'ar') => ({ lang, words: t.split(/\s+/).map(t => ({ t, sure: true })) });
  lang = 'ar'; lines = web ? [L('هذا رابط لموقع:'), L(u.hostname, 'en'), L('لا تفتحه إذا ما تعرف صاحبه.')] : [L('مكتوب في الكود:'), L(t.slice(0, 600), /[\u0600-\u06ff]/.test(t) ? 'ar' : 'en')];
  draw(0); $('#warn').textContent = web ? '⚠️ ما فتحت الرابط. انتبه من روابط النصب.' : ''; show('done');
}

// ٦. إضافة الموقع للجوال كتطبيق
let ask = null; const ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
const inApp = /Instagram|FBAN|FBAV|musical_ly|Bytedance|TikTok|Snapchat/i.test(ua);
if (matchMedia('(display-mode: standalone)').matches || navigator.standalone) $('#install').hidden = true;
addEventListener('beforeinstallprompt', e => { e.preventDefault(); ask = e; });
addEventListener('appinstalled', () => $('#install').hidden = true);
$('#install').onclick = async () => {
  if (ask) { ask.prompt(); await ask.userChoice; ask = null; return; }
  const steps = inApp ? ['اضغط النقاط ••• فوق.', ios ? 'اختر "فتح في المتصفح" أو Safari.' : 'اختر "فتح في المتصفح" أو Chrome.', 'اضغط زر "أضفه لجوالك" مرة ثانية.']
    : ios ? ['اضغط زر المشاركة (مربع فيه سهم لفوق). إذا ما تشوفه، اضغط ••• أول.', 'انزل تحت، واختر "إضافة إلى الشاشة الرئيسية".', 'اضغط "إضافة".']
    : ['اضغط النقاط الثلاث ⋮ فوق.', 'اختر "إضافة إلى الشاشة الرئيسية" أو "تثبيت التطبيق".', 'اضغط "إضافة".'];
  $('#steps').replaceChildren(...steps.map(t => { const l = document.createElement('li'); l.textContent = t; return l; })); show('how');
};
$('#howBack').onclick = () => show('home');
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});

// ٧. عداد الصلاة: حساب داخل الجوال لمدينة المنامة
const PRAY = [['fajr', 'الفجر'], ['dhuhr', 'الظهر'], ['asr', 'العصر'], ['maghrib', 'المغرب'], ['isha', 'العشاء']];
const store = { get: () => { try { return localStorage.getItem('pray'); } catch { return store.v; } }, set: v => { store.v = v; try { localStorage.setItem('pray', v); } catch {} } };
const bh = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Bahrain' }), clock = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Bahrain', hour: 'numeric', minute: '2-digit', hour12: true });
const hijri = new Intl.DateTimeFormat('en-u-ca-islamic-umalqura', { timeZone: 'Asia/Bahrain', month: 'numeric' });
function times(now, kind) {
  const [y, m, d] = bh.format(now).split('-').map(Number), day = new Date(y, m - 1, d); let p;
  if (kind === 'jafari') { p = new adhan.CalculationParameters('Other', 16, 14); p.maghribAngle = 4; }
  else { p = adhan.CalculationMethod.UmmAlQura(); if (parseInt(hijri.format(now)) === 9) p.ishaInterval = 120; }
  p.madhab = adhan.Madhab.Shafi; return new adhan.PrayerTimes(new adhan.Coordinates(26.2235, 50.5876), day, p);
}
function nextPrayer(now, kind) {
  const t = times(now, kind); for (const [k, n] of PRAY) if (t[k] > now) return { k, n, at: t[k] };
  return { k: 'fajr', n: 'الفجر', at: times(new Date(+now + 864e5), kind).fajr };
}
const oclock = d => clock.format(d).replace(/am/i, 'ص').replace(/pm/i, 'م');
let next = null;
function tick() {
  const kind = store.get(); if (kind !== 'sunni' && kind !== 'jafari') { $('#prayNow').textContent = '🕌 كم باقي على الصلاة؟'; return; }
  const now = new Date(); if (!next || next.kind !== kind || next.at <= now) { next = { ...nextPrayer(now, kind), kind }; list(now, kind); }
  const s = Math.max(0, Math.ceil((next.at - now) / 1000)), z = n => String(n).padStart(2, '0');
  const b = document.createElement('bdi'); b.dir = 'ltr'; b.textContent = `${z(s / 3600 | 0)}:${z((s / 60 | 0) % 60)}:${z(s % 60)}`; $('#prayNow').replaceChildren(`🕌 باقي على ${next.n} `, b);
}
function list(now, kind) {
  const t = times(now, kind); $('#prayList').replaceChildren(...PRAY.map(([k, n]) => { const r = document.createElement('div'); if (next?.k === k && next.at.getTime() === t[k].getTime()) r.className = 'on'; r.append(n, Object.assign(document.createElement('b'), { textContent: oclock(t[k]) })); return r; }));
  for (const b of document.querySelectorAll('[data-pray]')) b.setAttribute('aria-pressed', b.dataset.pray === kind);
}
$('#prayNow').onclick = () => { const o = $('#prayBox').hidden; $('#prayBox').hidden = !o; $('#prayNow').setAttribute('aria-expanded', o); if (o) $('#prayBox').scrollIntoView({ block: 'end', behavior: 'smooth' }); };
for (const b of document.querySelectorAll('[data-pray]')) b.onclick = () => { store.set(b.dataset.pray); next = null; tick(); };
tick(); setInterval(tick, 1000);
