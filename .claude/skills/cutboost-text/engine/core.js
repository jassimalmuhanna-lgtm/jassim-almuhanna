// CutBoost Text: easing, Arabic-aware layout, and the text "art" every move draws with.
// Classic script (no modules) so studio.html also works from a double click.
(() => {
  'use strict';
  const TM = globalThis.TM = {version: '1.0.0', moves: [], byId: {}};
  TM.groups = [
    ['kinetic', 'حركة', 'Kinetic'], ['letters', 'حروف', 'Letters'], ['reveal', 'كشف', 'Reveal'],
    ['arabic', 'خط عربي', 'Arabic script'], ['light', 'ضوء ومؤثرات', 'Light and FX'], ['depth', 'ثلاثي الأبعاد', '3D depth'],
    ['mark', 'إبراز كلمة', 'Emphasis'], ['rhythm', 'إيقاع وتسلسل', 'Rhythm'], ['loop', 'حركة مستمرة', 'Loops'],
  ];
  /** kind: in (0→1 entrance, played backwards as an exit) · mark (on a word) · seq (owns the whole clip) · loop (periodic) */
  TM.add = (group, id, ar, en, d, fn, extra = {}) => {
    if (TM.byId[id]) throw Error('duplicate move ' + id);
    const kind = {mark: 'mark', rhythm: 'seq', loop: 'loop'}[group] || 'in';
    const m = {id, ar, en, group, kind, d, fn, n: TM.moves.length + 1, ...extra};
    TM.moves.push(m); TM.byId[id] = m;
  };

  /* ---------- maths ---------- */
  const {PI, sin, cos, exp, abs, min, max, floor, ceil, round, hypot} = Math;
  const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
  const mix = (a, b, t) => a + (b - a) * t;
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const io = x => (x = clamp(x), x * x * (3 - 2 * x));
  const bezier = (x1, y1, x2, y2) => x => {
    if (x <= 0) return 0; if (x >= 1) return 1;
    let lo = 0, hi = 1, u = x;
    for (let i = 0; i < 22; i++) {
      const v = 3 * u * (1 - u) ** 2 * x1 + 3 * u * u * (1 - u) * x2 + u ** 3;
      if (v < x) lo = u; else hi = u; u = (lo + hi) / 2;
    }
    return 3 * u * (1 - u) ** 2 * y1 + 3 * u * u * (1 - u) * y2 + u ** 3;
  };
  const E = {
    io, glide: bezier(.5, 0, .1, 1), swift: bezier(.7, 0, .15, 1),
    out: t => t >= 1 ? 1 : t <= 0 ? 0 : (1 - 2 ** (-10 * t)) / (1 - 2 ** -10),
    out3: t => 1 - (1 - clamp(t)) ** 3, in3: t => clamp(t) ** 3, in2: t => clamp(t) ** 2,
    // overshoot that always lands on exactly 1
    spring: (t, waves = 3, decay = 6) => t <= 0 ? 0 : t >= 1 ? 1 : 1 - exp(-decay * t) * cos(waves * PI * t) * (1 - io(seg(t, .7, 1))),
    back: (t, s = 1.7) => (t = clamp(t) - 1, t * t * ((s + 1) * t + s) + 1),
    bounce: t => (t = clamp(t), t < 1 / 2.75 ? 7.5625 * t * t : t < 2 / 2.75 ? 7.5625 * (t -= 1.5 / 2.75) * t + .75
      : t < 2.5 / 2.75 ? 7.5625 * (t -= 2.25 / 2.75) * t + .9375 : 7.5625 * (t -= 2.625 / 2.75) * t + .984375),
    bell: t => sin(PI * clamp(t)),
  };
  const st = (t, i, n, spread) => clamp((t - (n > 1 ? spread * i / (n - 1) : 0)) / (1 - spread));
  const rnd = (i, s = 0) => { const v = sin(i * 127.1 + s * 311.7 + 74.7) * 43758.5453; return v - floor(v); };
  Object.assign(TM, {clamp, mix, seg, E, st, rnd});

  const canvas = TM.canvas = (w, h) => { const c = document.createElement('canvas'); c.width = max(1, ceil(w)); c.height = max(1, ceil(h)); return c; };
  const hex = TM.hex = s => { s = s.replace('#', ''); if (s.length === 3) s = [...s].map(x => x + x).join(''); return [0, 2, 4].map(i => parseInt(s.slice(i, i + 2), 16)); };
  const blend = TM.blend = (a, b, t) => { const x = hex(a), y = hex(b); return `#${x.map((v, i) => round(mix(v, y[i], clamp(t))).toString(16).padStart(2, '0')).join('')}`; };
  const luma = TM.luma = s => { const [r, g, b] = hex(s); return (.2126 * r + .7152 * g + .0722 * b) / 255; };

  /* ---------- fonts and looks ---------- */
  TM.fonts = {
    plex: ['TM Plex', 700, 'IBM Plex Sans Arabic'], cairo: ['TM Cairo', 900, 'Cairo'],
    tajawal: ['TM Tajawal', 900, 'Tajawal'], readex: ['TM Readex', 700, 'Readex Pro'],
  };
  const family = f => TM.fonts[f] ? `"${TM.fonts[f][0]}"` : `"${String(f).replace(/["\\;]/g, '')}"`;
  const weight = f => TM.fonts[f] ? TM.fonts[f][1] : 700;
  TM.loadFont = async f => { await document.fonts.load(`${weight(f)} 80px ${family(f)}`, 'عربي Abc 123'); await document.fonts.ready; };

  const vertical = (stops) => (c, a) => { const g = c.createLinearGradient(0, -a.h / 2, 0, a.h / 2); stops(a).forEach(([p, col]) => g.addColorStop(p, col)); return g; };
  TM.looks = {
    solid: {ar: 'سادة', en: 'Solid'},
    gradient: {ar: 'تدرّج', en: 'Gradient', fill: vertical(a => [[0, a.ink], [.35, a.ink], [1, a.accent]])},
    metal: {ar: 'معدن', en: 'Metal', fill: vertical(() => [[0, '#ffffff'], [.38, '#c9ced8'], [.5, '#7c828f'], [.54, '#f4f6fa'], [.8, '#b4bac6'], [1, '#6d7380']])},
    gold: {ar: 'ذهب', en: 'Gold', fill: vertical(() => [[0, '#fff3c4'], [.36, '#f1c75b'], [.5, '#a86f16'], [.55, '#ffe9a3'], [.82, '#dda33a'], [1, '#8a5710']])},
    neon: {ar: 'نيون', en: 'Neon', fill: (c, a) => blend(a.accent, '#ffffff', .72),
      under: (c, a, text) => { for (const [b, al] of [[.42, .75], [.17, .8], [.06, 1]]) { c.save(); c.globalAlpha = al; c.shadowColor = a.accent; c.shadowBlur = a.s * b * a.ss; c.fillStyle = a.accent; text('fill'); c.restore(); } }},
    sticker: {ar: 'ملصق', en: 'Sticker', under: (c, a, text) => {
      const edge = luma(a.ink) > .5 ? '#0E0F13' : '#ffffff';
      c.lineJoin = 'round'; c.lineWidth = a.s * .2; c.strokeStyle = edge;
      c.save(); c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = a.s * .12 * a.ss; c.shadowOffsetY = a.s * .06 * a.ss; text('stroke'); c.restore();
    }},
    block: {ar: 'مجسّم', en: 'Block', under: (c, a, text) => {
      const n = ceil(a.s * .13 * a.ss);
      for (let i = n; i > 0; i--) { c.save(); c.translate(i / a.ss * .8, i / a.ss); c.fillStyle = blend(a.accent, '#000000', .18 + .4 * i / n); text('fill'); c.restore(); }
    }},
    outline: {ar: 'حدود', en: 'Outline', hollow: true},
  };

  /* ---------- text → words → letters, with Arabic joining kept ---------- */
  const AR = /[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff]/, ARL = /[\u0621-\u064a\u066e-\u06d3\u0750-\u077f]/, LAT = /[A-Za-z\u00c0-\u024f]/;
  const STOPS = new Set('اأإآٱدذرزژوؤةىء'), ZWJ = '\u200d';
  const graphemes = s => [...new Intl.Segmenter('ar', {granularity: 'grapheme'}).segment(s)].map(x => x.segment);

  function parse(text) {
    let on = false;
    return text.split(/\r?\n/).map(line => {
      const words = []; let w = null;
      for (const ch of line) {
        if (ch === '*') { on = !on; continue; }
        if (/\s/.test(ch)) { w = null; continue; }
        if (!w) words.push(w = {str: '', mark: false});
        w.str += ch; if (on) w.mark = true;
      }
      return words;
    }).filter(l => l.length);
  }
  TM.plain = text => parse(text).map(l => l.map(w => w.str).join(' ')).join('\n');

  /** o: text, W, H, font, ink, accent, accent2, look, scale, size, maxW, maxH, markInk */
  TM.art = o => {
    const a = {W: o.W, H: o.H, ink: o.ink, accent: o.accent, accent2: o.accent2 || '#49C6FF', bgc: o.bgc || '#0E0F13', o};
    const look = TM.looks[o.look] || TM.looks.solid;
    a.look = look;
    const pen = canvas(4, 4).getContext('2d');
    const setFont = (c, px) => { c.font = `${weight(o.font)} ${px}px ${family(o.font)}, "TM Plex", "Segoe UI", sans-serif`; c.textBaseline = 'alphabetic'; c.textAlign = 'left'; c.fontKerning = 'normal'; c.textRendering = 'geometricPrecision'; };
    const REF = 200;
    setFont(pen, REF);
    const measure = (s, rtl) => { pen.direction = rtl ? 'rtl' : 'ltr'; return pen.measureText(s); };
    const width = (s, rtl) => measure(s, rtl).width;

    let lines = parse(o.text || ' ');
    if (!lines.length) lines = [[{str: ' ', mark: false}]];
    const all = lines.flat();
    for (const w of all) { w.rtl = ARL.test(w.str) || (AR.test(w.str) && !LAT.test(w.str)); w.rw = width(w.str, w.rtl); }
    const rtl = a.rtl = ARL.test(o.text);
    const space = width(' ', rtl) * 1.02, LH = (o.leading || (rtl ? 1.36 : 1.1)) * REF;
    const maxW = (o.maxW || .84) * o.W, maxH = (o.maxH || .5) * o.H;
    const cap = o.size || .215 * min(o.W, o.H) * (o.scale || 1);
    const lw = l => l.reduce((n, w) => n + w.rw, 0) + space * (l.length - 1);
    const fit = ls => min(cap, maxW / max(...ls.map(lw)) * REF, maxH / (LH * (ls.length - .3)) * REF);
    // one typed line: break it where the letters end up biggest
    if (lines.length === 1 && !o.nowrap && all.length > 1) {
      let best = lines, size = fit(lines);
      for (let k = 2; k <= min(6, all.length); k++) {
        const memo = {};
        const cut = (i, k) => memo[i + '_' + k] ??= (() => {
          if (k === 1) return [lw(all.slice(i)), [all.slice(i)]];
          let b = [1e9, null];
          for (let j = i + 1; j <= all.length - k + 1; j++) { const r = cut(j, k - 1), m = max(lw(all.slice(i, j)), r[0]); if (m < b[0]) b = [m, [all.slice(i, j), ...r[1]]]; }
          return b;
        })();
        const ls = cut(0, k)[1], z = fit(ls);
        if (z > size * 1.07) { best = ls; size = z; }
      }
      lines = best;
    }
    const s = a.s = fit(lines), q = s / REF;
    const ss = a.ss = o.ss || (o.W * o.H <= 2.4e6 ? 2 : 1.25);

    let base = 0;
    a.lines = lines.map((ws, li) => {
      // visual order: opposite-direction runs keep their own order ("iPhone 17" inside an Arabic line)
      const runs = [];
      for (const w of ws) {
        const last = runs[runs.length - 1], neutral = !ARL.test(w.str) && !LAT.test(w.str);
        const d = neutral ? (last && !last.d ? false : rtl) : w.rtl;
        if (last && last.d === d) last.ws.push(w); else runs.push({d, ws: [w]});
      }
      const vis = runs.flatMap(r => r.d === rtl ? r.ws : [...r.ws].reverse());
      const W = lw(ws) * q; let x = rtl ? W / 2 : -W / 2, asc = 0, desc = 0;
      for (const w of vis) {
        w.w = w.rw * q; w.x = rtl ? x - w.w : x; x += (rtl ? -1 : 1) * (w.w + space * q);
        const m = measure(w.str, w.rtl); asc = max(asc, m.actualBoundingBoxAscent * q); desc = max(desc, m.actualBoundingBoxDescent * q);
      }
      asc = max(asc, s * .55); desc = max(desc, s * .04);
      const l = {li, words: ws, w: W, base, asc, desc}; base += LH * q; return l;
    });
    const L = a.lines, top = -L[0].asc, bot = L[L.length - 1].base + L[L.length - 1].desc, mid = (top + bot) / 2;
    a.w = max(...L.map(l => l.w)); a.h = bot - top;
    for (const l of L) { l.base -= mid; l.top = l.base - l.asc; l.bot = l.base + l.desc; l.y = (l.top + l.bot) / 2; l.h = l.bot - l.top; l.x0 = -l.w / 2; }
    a.dir = rtl ? -1 : 1;
    /** x at reading progress f (0 = where the eye starts) */
    a.rx = (f, w = a.w) => a.dir * (f - .5) * w;

    const markInk = o.markInk === false ? null : a.accent;
    function paint(c, parts, mode, color) {
      for (const p of parts) {
        c.direction = p.rtl ? 'rtl' : 'ltr';
        if (color) c.fillStyle = color;
        else if (mode === 'fill') c.fillStyle = p.mark && markInk ? (look.fill && o.look !== 'gradient' && o.look !== 'neon' ? look.fill(c, a) : markInk) : look.fill ? look.fill(c, a) : a.ink;
        if (mode === 'stroke') c.strokeText(p.str, p.x, p.base); else c.fillText(p.str, p.x, p.base);
      }
    }
    // canvases are GPU memory the browser is slow to notice, so they are handed back by hand
    const sheets = [], keep = cv => (sheets.push(cv), cv);
    a.release = () => { for (const cv of sheets) cv.width = cv.height = 0; sheets.length = 0; };
    const pad = a.pad = s * .62;
    function unit(parts, x, y, w, h, more) {
      // every sheet starts on the same half-pixel grid, so pieces rebuild the block exactly
      const left = floor((x - w / 2 - pad) * ss) / ss, up = floor((y - h / 2 - pad) * ss) / ss, cols = ceil((x + w / 2 + pad - left) * ss), rows = ceil((y + h / 2 + pad - up) * ss);
      const u = {x, y, w, h, parts, pad, ox: left - x, oy: up - y, iw: cols / ss, ih: rows / ss, ...more};
      const sheet = draw => {
        const cv = keep(canvas(cols, rows)), c = cv.getContext('2d');
        setFont(c, s); c.setTransform(ss, 0, 0, ss, -left * ss, -up * ss); draw(c); return cv;
      };
      const memo = {};
      u.img = () => memo.img ??= sheet(c => {
        if (!look.hollow) return paint(c, parts, 'fill');
        c.lineJoin = 'round'; c.lineWidth = s * .06;
        for (const p of parts) { c.strokeStyle = p.mark && markInk ? markInk : a.ink; paint(c, [p], 'stroke'); }
        c.globalCompositeOperation = 'destination-out'; paint(c, parts, 'fill', '#000');
      });
      u.under = () => look.under ? memo.under ??= sheet(c => look.under(c, {...a, ss}, mode => { if (mode === 'stroke') paint(c, parts, 'stroke'); else paint(c, parts, 'fill', c.fillStyle); })) : null;
      u.flat = color => memo[color] ??= sheet(c => paint(c, parts, 'fill', color));
      u.full = () => look.under ? memo.full ??= sheet(c => { c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(u.under(), 0, 0); c.drawImage(u.img(), 0, 0); }) : u.img();
      return u;
    }
    const part = w => ({str: w.str, x: w.x, base: w.base, rtl: w.rtl, mark: w.mark});
    for (const l of L) for (const w of l.words) w.base = l.base;

    function letters(w, l) {
      const str = w.str, W = (s2, r) => width(s2, r) * q;
      const one = [{str, x: w.x, w: w.w}];
      if (look.hollow && w.rtl) return one;
      let g = graphemes(str);
      if (!w.rtl) { return g.map((ch, i) => { const e = W(g.slice(0, i + 1).join(''), false), own = W(ch, false); return {str: ch, x: w.x + e - own, w: own}; }); }
      if (LAT.test(str) || /[0-9\u0660-\u0669]/.test(str)) return one;
      const joined = (x, y) => y && ARL.test(x[0]) && ARL.test(y[0]) && !STOPS.has(x[0]) && y[0] !== 'ء';
      // lam-alef and Allah are single drawn shapes
      for (let i = 0; i < g.length - 1; i++) {
        if (g[i] === 'ل' && g[i + 1] === 'ل' && g[i + 2]?.[0] === 'ه') g.splice(i, 3, g[i] + g[i + 1] + g[i + 2]);
        else if (g[i][0] === 'ل' && 'اأإآٱ'.includes(g[i + 1][0])) g.splice(i, 2, g[i] + g[i + 1]);
      }
      const last = x => { const k = [...x].filter(ch => ARL.test(ch)); return k[k.length - 1] || x[0]; };
      const J = i => joined(last(g[i]), g[i + 1]);
      const build = () => {
        let p = 0, txt = '';
        return g.map((ch, i) => {
          txt += ch; const jn = J(i), jp = i > 0 && J(i - 1), e = W(txt + (jn ? ZWJ : ''), true);
          const r = {str: (jp ? ZWJ : '') + ch + (jn ? ZWJ : ''), raw: ch, x: w.x + w.w - e, w: e - p, joinNext: jn, joinPrev: jp}; p = e; return r;
        });
      };
      let out = build();
      // a font ligature changes the width: keep those letters as one piece
      for (let guard = 0; guard < 12; guard++) {
        const k = out.findIndex((r, i) => i > 0 && abs(W(r.str, true) - r.w) > s * .03);
        if (k < 0) break; g.splice(k - 1, 2, g[k - 1] + g[k]); out = build();
      }
      return out;
    }
    const cache = {};
    a.units = kind => cache[kind] ??= (() => {
      if (kind === 'block') return [unit(L.flatMap(l => l.words.map(part)), 0, 0, a.w, a.h, {li: 0})];
      if (kind === 'line') return L.map(l => unit(l.words.map(part), 0, l.y, l.w, l.h, {li: l.li, line: l}));
      let wi = 0;
      if (kind === 'word') return L.flatMap(l => l.words.map(w => unit([part(w)], w.x + w.w / 2, l.y, w.w, l.h, {li: l.li, line: l, wi: wi++, mark: w.mark, word: w})));
      return L.flatMap(l => l.words.flatMap(w => { const k = wi++; return letters(w, l).map((r, j, z) => unit([{...part(w), str: r.str, x: r.x}], r.x + r.w / 2, l.y, max(r.w, 1), l.h, {li: l.li, line: l, wi: k, j, wn: z.length, mark: w.mark, word: w, raw: r.raw || r.str, joinNext: r.joinNext, joinPrev: r.joinPrev})); }));
    })();
    a.words = () => a.units('word'); a.letters = () => a.units('letter');
    /** a loose glyph at the block's size, centred on 0,0 */
    a.glyph = (str, color = a.ink) => cache['g' + str + color] ??= (() => {
      const r = ARL.test(str), m = measure(str, r), w = m.width * q, h = L[0].h;
      return Object.assign(unit([{str, x: -w / 2, base: L[0].base - L[0].y, rtl: r}], 0, 0, w, h, {}), {tone: color});
    })();

    /** draw one unit: x y offsets, s sx sy scale, r rotation, kx skew, a alpha, blur px, px py pivot (-1..1 of its box), color */
    a.put = (c, u, p = {}, layer = 'full') => {
      const al = p.a ?? 1; if (al <= .003) return;
      const img = p.color ? u.flat(p.color) : layer === 'img' ? u.img() : layer === 'under' ? u.under() : u.full();
      if (!img) return;
      const sx = (p.s ?? 1) * (p.sx ?? 1), sy = (p.s ?? 1) * (p.sy ?? 1); if (!sx || !sy) return;
      const pv = (p.px || 0) * u.w / 2, pw = (p.py || 0) * u.h / 2;
      c.save(); c.globalAlpha *= min(1, al); c.translate(u.x + (p.x || 0) + pv, u.y + (p.y || 0) + pw);
      if (p.r) c.rotate(p.r); if (p.kx || p.ky) c.transform(1, p.ky || 0, p.kx || 0, 1, 0, 0);
      c.scale(sx, sy); if (p.blur > .3) c.filter = `blur(${p.blur}px)`;
      c.drawImage(img, u.ox - pv, u.oy - pw, u.iw, u.ih); c.restore();
    };
    /** pose every unit of a kind; soft edges and glows always sit behind all the letters */
    a.each = (c, kind, fn, li = -1) => {
      const us = a.units(kind), n = us.length, ps = us.map((u, i) => li >= 0 && u.li !== li ? null : fn(u, i, n));
      if (look.under) us.forEach((u, i) => ps[i] && !ps[i].color && a.put(c, u, ps[i], 'under'));
      us.forEach((u, i) => ps[i] && a.put(c, u, ps[i], 'img'));
    };
    /** draw a unit wiped in with a feathered edge at block x; slant leans the edge. The text side is where the eye started. */
    let wet;
    a.wipe = (c, u, x, feather, slant = 0) => {
      const img = u.full(); wet ??= keep(canvas(1, 1)); if (wet.width < img.width) wet.width = img.width; if (wet.height < img.height) wet.height = img.height;
      const w = wet.getContext('2d'); w.setTransform(1, 0, 0, 1, 0, 0); w.globalCompositeOperation = 'copy'; w.drawImage(img, 0, 0); w.globalCompositeOperation = 'destination-in';
      const X = (x - u.x - u.ox) * ss, f = feather * ss * a.dir, k = slant * ss / 2, y = img.height / 2, n = hypot(1, k / y), g = w.createLinearGradient(X - f, y, X - f + f / n / n, y + f * (k / y) / n / n);
      g.addColorStop(0, '#000'); g.addColorStop(1, 'transparent'); w.fillStyle = g; w.fillRect(0, 0, wet.width, wet.height);
      c.drawImage(wet, 0, 0, img.width, img.height, u.x + u.ox, u.y + u.oy, u.iw, u.ih);
    };
    a.draw = (c, p) => a.put(c, a.units('block')[0], p);
    /** boxes around the *marked* words, one per line run; the longest word when nothing is marked */
    a.marks = () => cache.marks ??= (() => {
      const ws = a.words(); if (!ws.some(u => u.mark)) [...ws].sort((x, y) => y.w - x.w)[0].mark = true;
      const out = [];
      for (const u of ws) {
        if (!u.mark) continue; const b = out[out.length - 1];
        if (b && b.li === u.li && b.last === u.wi - 1) { const l = min(b.x - b.w / 2, u.x - u.w / 2), r = max(b.x + b.w / 2, u.x + u.w / 2); b.x = (l + r) / 2; b.w = r - l; b.us.push(u); b.last = u.wi; }
        else out.push({x: u.x, y: u.y, w: u.w, h: u.h, li: u.li, last: u.wi, us: [u]});
      }
      return out;
    })();
    a.rest = (c, p = {}) => a.each(c, 'word', u => u.mark ? null : p);

    /** Arabic dots: small islands of ink split from each word, so they can move on their own */
    a.dots = () => cache.dots ??= a.words().map(u => {
      const src = u.img(), W = src.width, H = src.height, body = keep(canvas(W, H)), bc = body.getContext('2d', {willReadFrequently: true});
      bc.drawImage(src, 0, 0); const im = bc.getImageData(0, 0, W, H), d = im.data, seen = new Uint8Array(W * H), stack = new Int32Array(W * H), dots = [];
      for (let k = 0; k < W * H; k++) {
        if (seen[k] || d[k * 4 + 3] < 6) continue;
        let n = 0, sp = 0, x0 = W, x1 = 0, y0 = H, y1 = 0; const list = []; stack[sp++] = k; seen[k] = 1;
        while (sp) {
          const j = stack[--sp], x = j % W, y = (j / W) | 0; list.push(j); n++;
          if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
          for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const X = x + dx, Y = y + dy, m = Y * W + X; if (X >= 0 && X < W && Y >= 0 && Y < H && !seen[m] && d[m * 4 + 3] >= 6) { seen[m] = 1; stack[sp++] = m; } }
        }
        const w = x1 - x0 + 1, h = y1 - y0 + 1;
        if (n < 12 || h > s * ss * .27 || w > s * ss * .46) continue;
        const cv = keep(canvas(w, h)), cc = cv.getContext('2d'), out = cc.createImageData(w, h);
        for (const j of list) { const t = ((((j / W) | 0) - y0) * w + (j % W) - x0) * 4; for (let e = 0; e < 4; e++) out.data[t + e] = d[j * 4 + e]; d[j * 4 + 3] = 0; }
        cc.putImageData(out, 0, 0);
        dots.push({img: cv, w: w / ss, h: h / ss, x: u.x + u.ox + (x0 + w / 2) / ss, y: u.y + u.oy + (y0 + h / 2) / ss, u});
      }
      bc.putImageData(im, 0, 0);
      return {u, body, dots};
    });
    /** where each line can take a kashida: a thin joining stroke, as an x in block space */
    a.kashida = () => cache.kash ??= a.units('line').map(u => {
      const mk = a.letters().filter(l => l.li === u.li && l.joinNext); if (!mk.length) return null;
      const img = u.img(), c = keep(canvas(img.width, img.height)).getContext('2d', {willReadFrequently: true}); c.drawImage(img, 0, 0);
      let best = null;
      for (const l of mk) {
        const edge = l.x - l.w / 2;
        for (let d = -.07; d <= .071; d += .01) {
          const px = round((edge + d * s - u.x - u.ox) * ss); if (px < 1 || px >= img.width - 1) continue;
          const look1 = X => { const col = c.getImageData(clamp(X, 0, img.width - 1), 0, 1, img.height).data; let ink = 0, runs = 0, was = 0, top = 0; for (let y = 0; y < img.height; y++) { const al = col[y * 4 + 3], on = al > 4; if (al > 100) ink++; if (on && !was) { runs++; top = y; } was = on; } return {ink, runs, top}; };
          const {ink, runs, top} = look1(px); if (runs !== 1 || ink > s * ss * .24) continue;
          // the stroke must be level here, or the kashida would meet it with a step
          const g = max(2, round(s * ss * .02)), A = look1(px - g), B = look1(px + g), step = (abs(A.top - top) + abs(B.top - top) + abs(A.ink - ink) + abs(B.ink - ink)) / (s * ss);
          const score = step * 4 + ink / (s * ss) + abs(d) * .3 + abs(edge) / a.w * .12 + ('سشصضكـ'.includes(l.raw[0]) ? -.05 : 0) + (l.mark ? -.2 : 0);
          if (!best || score < best.score) best = {score, px, x: u.x + u.ox + px / ss};
        }
      }
      return best && {...best, u};
    });
    return a;
  };
})();
