/* UI-cards motion engine: time-driven (seek(t)) so every frame is deterministic.
   Scenes come from scenes.js (window.VIDEO). Renders a 1080x1920 stage. */
(function () {
  const V = window.VIDEO;
  const TH = {
    jlab: { bg1: '#16245a', bg2: '#070f2b', accent: '#FF7A1A', text: '#ffffff', card: '#0f1a45', cardLine: 'rgba(255,255,255,.10)', chat: '#101820', green: '#25D366' },
    ref:  { bg1: '#2a2f8a', bg2: '#0b0e33', accent: '#F7C948', text: '#ffffff', card: '#1a1f5e', cardLine: 'rgba(255,255,255,.12)', chat: '#101820', green: '#25D366' },
    roza: { bg1: '#137079', bg2: '#06363b', accent: '#F2A9A0', text: '#FFF9F2', card: '#0c4d53', cardLine: 'rgba(255,249,242,.14)', chat: '#0a3337', green: '#25D366' },
  }[V.theme || 'jlab'];
  const root = document.documentElement.style;
  for (const k in TH) root.setProperty('--' + k, TH[k]);

  const stage = document.getElementById('stage');
  const SFX = [];               // [{t, type}] collected once for the sound track
  const sfx = (t, type, g) => SFX.push({ t: +t.toFixed(3), type, gain: g || 1 });

  // ---------- helpers
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const p = (t, t0, d) => clamp((t - t0) / d);
  const eOut = x => 1 - Math.pow(1 - x, 3);
  const eBack = (x, k = 1.7) => { x -= 1; return 1 + (k + 1) * x * x * x + k * x * x; };
  const eIO = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const el = (tag, cls, html, parent) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; (parent || stage).appendChild(e); return e; };
  const set = (e, o) => { for (const k in o) e.style[k] = o[k]; };
  const rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(42);

  // ---------- background: gradient + drifting particles
  const parts = [];
  for (let i = 0; i < 70; i++) {
    const d = el('div', 'dot'); const s = 2 + rnd() * 3;
    parts.push({ d, x: rnd() * 1080, y: rnd() * 1920, s, v: 6 + rnd() * 18, ph: rnd() * 6.28 });
    set(d, { width: s + 'px', height: s + 'px' });
  }

  // ---------- timeline build
  let T = 0; const scenes = [];
  for (const sc of V.scenes) { scenes.push({ ...sc, t0: T }); T += sc.dur; }
  const TOTAL = T;

  const header = el('div', 'header');
  const stepPill = el('div', 'step', '', header);
  const kicker = el('div', 'kicker', '', header);
  const title = el('div', 'title', '', header);
  const bracket = el('div', 'bracket');

  // ---------- cards
  var CARDS = {
    none: () => ({ seek() {} }),

    // big number / headline moment ("٣ خطوات بس")
    big(sc, r) {
      const c = sc.card; const w = el('div', 'big', '', r);
      const n = el('div', 'bignum', c.text, w);
      const echo = []; for (let i = 1; i <= 3; i++) { const e = el('div', 'bignum echo', c.text, w); echo.push(e); }
      const sub = el('div', 'bigsub', c.sub || '', w);
      sfx(sc.t0 + .15, 'boom', .8);
      return { seek(t) {
        const a = eBack(p(t, sc.t0 + .1, .5), 2.2);
        set(n, { transform: `scale(${.4 + .6 * a})`, opacity: clamp(a * 2) });
        echo.forEach((e, i) => set(e, { transform: `translateY(${(i + 1) * 26 * a}px) scale(${.4 + .6 * a})`, opacity: .35 / (i + 1) * clamp(a * 2) }));
        const s = eOut(p(t, sc.t0 + .45, .4)); set(sub, { opacity: s, transform: `translateY(${30 * (1 - s)}px)` });
      } };
    },

    // stat card with counter
    stat(sc, r) {
      const c = sc.card; const w = el('div', 'card stat', '', r);
      el('div', 'icon', c.icon || '★', w);
      const num = el('div', 'num', '0', w);
      el('div', 'label', c.label || '', w);
      const bar = el('div', 'bar', '<i></i>', w);
      return { seek(t) {
        const k = eIO(p(t, sc.t0 + .5, c.countDur || 1.3));
        num.textContent = Math.round((c.from || 0) + ((c.value || 100) - (c.from || 0)) * k).toLocaleString('en');
        bar.firstChild.style.width = (k * 100) + '%';
      } };
    },

    // chat (WhatsApp-like) with typing dots
    chat(sc, r) {
      const c = sc.card; const w = el('div', 'card chat', '', r);
      el('div', 'chathead', `<span class="av">${c.avatar || 'J'}</span><b>${c.name || 'JLab'}</b><small>متصل الآن</small><span class="wa"></span>`, w);
      const body = el('div', 'chatbody', '', w);
      el('div', 'chatinput', 'اكتب رسالة', w);
      let tt = sc.t0 + .7; const items = [];
      for (const m of c.messages) {
        const typing = m.me ? null : el('div', 'bubble them typing', '<i></i><i></i><i></i>', body);
        const b = el('div', 'bubble ' + (m.me ? 'me' : 'them'), m.text + '<small>✓✓</small>', body);
        const tType = m.me ? null : tt; if (!m.me) tt += .6;
        items.push({ b, typing, at: tt, tType }); sfx(tt, m.me ? 'send' : 'recv', .5); tt += m.gap || .7;
      }
      return { seek(t) {
        for (const it of items) {
          const shown = t >= it.at;
          if (it.typing) set(it.typing, { display: t >= it.tType && !shown ? 'flex' : 'none' });
          const a = eBack(p(t, it.at, .35));
          set(it.b, { display: shown ? 'block' : 'none', transform: `scale(${.6 + .4 * a})`, opacity: clamp(a * 1.5) });
        }
      } };
    },

    // lock screen + notifications
    notify(sc, r) {
      const c = sc.card; const w = el('div', 'card lock', '', r);
      el('div', 'clock', c.time || '١١:٥٨', w); el('div', 'date', c.date || 'الأحد ٨ نوفمبر', w);
      const ns = (c.items || []).map((n, i) => { const e = el('div', 'notif', `<span class="nic">${n.icon || ''}</span><div><b>${n.from || ''}</b><p>${n.text}</p></div><small>الحين</small>`, w); const at = sc.t0 + .9 + i * (c.gap || 1); sfx(at, 'ding', .35); return { e, at }; });
      return { seek(t) { ns.forEach(n => { const a = eBack(p(t, n.at, .45)); set(n.e, { opacity: clamp(a * 2), transform: `translateY(${-60 * (1 - a)}px) scale(${.9 + .1 * a})` }); }); } };
    },

    // signup/connect form with cursor click
    form(sc, r) {
      const c = sc.card; const w = el('div', 'card form', '', r);
      el('div', 'formtop', `<b>${c.brand || 'JLab'}</b><span class="pill">${c.pill || 'Start'}</span>`, w);
      el('h3', '', c.heading || '', w);
      (c.fields || []).forEach(f => el('div', 'field', f, w));
      const btn = el('div', 'btn', c.button || 'Start', w);
      const ok = c.done ? el('div', 'okline', '✓ ' + c.done, w) : null;
      const cur = el('div', 'cursor', '', r);
      const clickAt = sc.t0 + (c.clickAt || 1.4);
      sfx(clickAt, 'click', .7); if (ok) sfx(clickAt + .35, 'ding', .4);
      return { seek(t) {
        const m = eIO(p(t, clickAt - .9, .8));
        set(cur, { left: (900 - 380 * m) + 'px', top: (1500 - 340 * m) + 'px', transform: `scale(${t > clickAt && t < clickAt + .15 ? .8 : 1})`, opacity: p(t, sc.t0 + .3, .3) });
        const on = t >= clickAt; btn.classList.toggle('on', on);
        set(btn, { transform: `scale(${on ? 1 + .06 * Math.sin(p(t, clickAt, .25) * Math.PI) : 1})` });
        if (ok) set(ok, { opacity: eOut(p(t, clickAt + .35, .3)) });
      } };
    },

    // terminal / prompt typing then result
    prompt(sc, r) {
      const c = sc.card; const bar = el('div', 'promptbar', '<span class="send">↑</span><span class="ptxt"></span><span class="star">✳</span>', r);
      const txt = bar.querySelector('.ptxt');
      const res = el('div', 'card result', `<span class="av">✳</span><div><b>${c.result || ''}</b><p>${c.resultSub || ''}</p></div><small class="live">• شغّال</small>`, r);
      const chips = (c.chips || []).map((s, i) => el('div', 'chip', s, r));
      const tStart = sc.t0 + .6, cps = c.cps || 16, tEnd = tStart + c.text.length / cps;
      for (let x = tStart; x < tEnd; x += .09) sfx(x, 'key', .12);
      sfx(tEnd + .25, 'whoosh', .4);
      chips.forEach((ch, i) => sfx(tEnd + .7 + i * .25, 'pop', .35));
      return { seek(t) {
        const n = Math.floor(clamp((t - tStart) * cps, 0, c.text.length));
        txt.textContent = c.text.slice(0, n) + (t < tEnd + .4 && Math.floor(t * 3) % 2 ? '|' : '');
        const a = eBack(p(t, tEnd + .25, .45)); set(res, { opacity: clamp(a * 2), transform: `translateY(${50 * (1 - a)}px) scale(${.9 + .1 * a})` });
        chips.forEach((ch, i) => { const b = eBack(p(t, tEnd + .7 + i * .25, .35), 2.4); set(ch, { opacity: clamp(b * 2), transform: `scale(${b})` }); });
      } };
    },

    // grid of service tiles popping one by one (good for "خدماتنا")
    tiles(sc, r) {
      const c = sc.card; const w = el('div', 'tiles', '', r);
      const ts = c.items.map((it, i) => { const e = el('div', 'tile', `<span>${it.icon || ''}</span><b>${it.name}</b>${it.sub ? `<p>${it.sub}</p>` : ''}`, w); const at = sc.t0 + .5 + i * (c.gap || .35); sfx(at, 'pop', .45); return { e, at }; });
      return { seek(t) { ts.forEach(x => { const a = eBack(p(t, x.at, .4), 2); set(x.e, { opacity: clamp(a * 2), transform: `translateY(${40 * (1 - a)}px) scale(${.7 + .3 * a})` }); x.e.classList.toggle('hot', t > x.at && t < x.at + .5); }); } };
    },

    // "no code": lines get crossed by a glowing accent line
    strike(sc, r) {
      const c = sc.card; const w = el('div', 'card code', (c.lines || []).map((l, i) => `<div><i>${i + 1}</i>${l}</div>`).join(''), r);
      const line = el('div', 'slash', '', w);
      const at = sc.t0 + (c.at || 1);
      sfx(at, 'swish', .6);
      return { seek(t) { const a = eIO(p(t, at, .35)); set(line, { width: (a * 104) + '%' }); w.classList.toggle('dim', t > at + .3); } };
    },

    // profile card + follow/send/save buttons clicked in turn
    profile(sc, r) {
      const c = sc.card; const w = el('div', 'card profile', `<div class="ptop"><span class="av avlg">${c.avatar || 'J'}</span><div><b>${c.name}</b><p>${c.handle}</p></div></div>`, r);
      const row = el('div', 'btnrow', '', w);
      const bs = (c.buttons || ['تابع', 'أرسل', 'احفظ']).map((s, i) => el('div', 'pbtn', s, row));
      const cur = el('div', 'cursor', '', r);
      const order = c.clickOrder || [0]; const t1 = sc.t0 + (c.clickAt || 1.2);
      order.forEach((bi, k) => sfx(t1 + k * .8, 'click', .7));
      return { seek(t) {
        // cursor travels to each button in order
        const k = clamp(Math.floor((t - t1 + .8) / .8), 0, order.length - 1);
        const target = bs[order[k]].getBoundingClientRect(), st = stage.getBoundingClientRect(), sx = 1080 / st.width;
        const tx = (target.left - st.left + target.width / 2) * sx, ty = (target.top - st.top + target.height / 2) * sx;
        const m = eIO(p(t, t1 + k * .8 - .7, .6));
        set(cur, { left: (k === 0 ? 860 + (tx - 860) * m : tx) + 'px', top: (k === 0 ? 1550 + (ty - 1550) * m : ty) + 'px', opacity: p(t, sc.t0 + .3, .3) });
        order.forEach((bi, j) => bs[bi].classList.toggle('on', t >= t1 + j * .8));
      } };
    },
  };

  // Build every scene's DOM up front (hidden), animate in seek()
  for (const sc of scenes) {
    sc.root = el('div', 'scene');
    sc.words = [];
    const build = CARDS[sc.card && sc.card.type] || CARDS.none;
    sc.api = build(sc, sc.root);
    // sound: whoosh on card entry, soft ticks on words
    if (sc.card && sc.card.type !== 'none') sfx(sc.t0 + .2, 'whoosh', .55);
    (sc.title || '').split(' ').forEach((w, i) => sfx(sc.t0 + .1 + i * (sc.wordGap || .2), 'tick', .12));
    if (sc.sticker) sfx(sc.t0 + (sc.sticker.at || 1.2), 'pop', .6);
  }

  // ---------- seek: draw frame at time t
  function seek(t) {
    // background
    for (const q of parts) set(q.d, { transform: `translate(${q.x + Math.sin(t * .6 + q.ph) * 14}px, ${(q.y - t * q.v + 1920 * 4) % 1920}px)`, opacity: .25 + .35 * (.5 + .5 * Math.sin(t * 1.7 + q.ph)) });
    const sc = scenes.find(s => t >= s.t0 && t < s.t0 + s.dur) || scenes[scenes.length - 1];
    for (const s of scenes) s.root.style.display = s === sc ? 'block' : 'none';
    const lt = t - sc.t0;
    // scene in/out
    const inA = eOut(p(t, sc.t0, .45)), outA = p(t, sc.t0 + sc.dur - .28, .28);
    set(sc.root, { opacity: inA * (1 - outA), transform: `perspective(1400px) translateY(${(1 - inA) * 120}px) rotateX(${(1 - inA) * 16}deg) scale(${(.93 + .07 * inA) * (1 - .04 * outA)})`, filter: `blur(${(1 - inA) * 10 + outA * 8}px)` });
    sc.api.seek(t);
    // header: step pill, kicker, words one by one
    stepPill.style.display = sc.step ? 'flex' : 'none';
    bracket.style.display = sc.step ? 'block' : 'none';
    if (sc.step) { const [a, b] = sc.step.split('/'); stepPill.innerHTML = `<b>${a}</b>/${b} ` + Array.from({ length: +b }, (_, i) => `<i class="${i < +a ? 'on' : ''}"></i>`).join(''); }
    kicker.textContent = sc.kicker || '';
    if (title.dataset.k !== String(scenes.indexOf(sc))) {
      title.dataset.k = scenes.indexOf(sc); title.innerHTML = '';
      sc.wspans = (sc.title || '').split(' ').map((w, i) => { const s = el('span', (sc.hl || []).includes(i) ? 'w hl' : 'w', w + ' ', title); return s; });
    }
    sc.wspans.forEach((s, i) => { const a = eOut(p(lt, .1 + i * (sc.wordGap || .2), .3)); set(s, { opacity: a, transform: `translateY(${18 * (1 - a)}px)`, filter: `blur(${6 * (1 - a)}px)` }); });
    set(header, { opacity: 1 - outA });
    // sticker
    if (sc.sticker && !sc.stEl) sc.stEl = el('div', 'sticker', sc.sticker.text, sc.root);
    if (sc.stEl) { const a = eBack(p(lt, sc.sticker.at || 1.2, .4), 2.6); set(sc.stEl, { opacity: clamp(a * 2), transform: `rotate(-7deg) scale(${a})` }); }
  }

  window.VIDEO_TOTAL = TOTAL;
  window.VIDEO_SFX = SFX;
  window.seek = seek;
  seek(0);
})();
