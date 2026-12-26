// Arabic script: moves that only exist because of how Arabic is written.
(() => {
  const TM = globalThis.TM, {add, E, st, rnd, seg, clamp, mix} = TM, {sin, cos, PI, exp, floor, max, min, abs, hypot} = Math;
  const K = (...x) => add('arabic', ...x);
  /** draw a line opened by d pixels of real kashida at its joining stroke; Latin lines stretch instead */
  function kashida(c, a, li, d, p = {}) {
    const k = a.kashida()[li], u = a.units('line')[li]; d = max(0, d); if (d < .5) return a.put(c, u, p);
    if (!k) return a.put(c, u, {...p, sx: 1 + d / max(u.w, 1)});
    c.save(); c.globalAlpha *= p.a ?? 1; c.translate(p.x || 0, u.y + (p.y || 0)); if (p.s) c.scale(p.s, p.s);
    const h = u.ih, y0 = u.oy;
    for (const img of [a.look.under && u.under(), u.img()]) { if (!img) continue; const w = u.iw, cut = k.px / a.ss, x0 = u.x + u.ox;
      c.drawImage(img, 0, 0, k.px, img.height, x0 - d / 2, y0, cut, h); c.drawImage(img, k.px, 0, 1, img.height, x0 + cut - d / 2 - .5, y0, d + 1, h); c.drawImage(img, k.px, 0, img.width - k.px, img.height, x0 + cut + d / 2, y0, w - cut, h); }
    c.restore();
  }
  const room = (a, u) => max(a.s * .8, a.W * .93 - u.w);
  const nuqta = (c, x, y, r, col) => { c.save(); c.translate(x, y); c.rotate(PI / 4); c.fillStyle = col; c.fillRect(-r, -r, 2 * r, 2 * r); c.restore(); };

  K('kashida-stretch', 'كشيدة مطاطية', 'Kashida stretch', 1.5, (c, t, a) => a.lines.forEach((l, i) => {
    const q = st(t, i, a.lines.length, .28), u = a.units('line')[i], d = room(a, u), out = E.glide(seg(q, .08, .5)), back = E.spring(seg(q, .5, 1), 3, 5.5);
    kashida(c, a, i, d * out * (1 - back), {a: E.io(q * 6)}); }));
  K('kashida-snap', 'كشيدة خاطفة', 'Kashida snap', 1.2, (c, t, a) => a.lines.forEach((l, i) => {
    const q = st(t, i, a.lines.length, .3), p = E.spring(q, 2.6, 6.2); kashida(c, a, i, (1 - p) * a.W * 1.5, {a: q > 0 ? 1 : 0}); }));
  K('dots-drop', 'تساقط النقاط', 'Dots drop', 1.7, (c, t, a) => { const D = a.dots(), n = D.length; let k = 0; const total = D.reduce((m, d) => m + d.dots.length, 0);
    D.forEach((w, i) => { const p = E.out(st(seg(t, 0, .5), i, n, .4)), u = w.u; if (a.look.under) a.put(c, u, {a: E.io(seg(t, .7, 1))}, 'under'); c.save(); c.globalAlpha *= E.io(p * 1.4); c.drawImage(w.body, u.x + u.ox, u.y + u.oy + (1 - p) * a.s * .6, u.iw, u.ih); c.restore(); });
    D.forEach(w => w.dots.forEach(d => { const q = st(seg(t, .3, 1), k++, total, .5), p = E.bounce(q), sq = exp(-(((q - .364) / .05) ** 2)) * .35; if (q <= 0) return; c.save(); c.translate(d.x, d.y - (1 - p) * a.s * 3.4); c.scale(1 + sq, 1 - sq); c.drawImage(d.img, -d.w / 2, -d.h / 2, d.w, d.h); c.restore(); })); });
  K('dots-orbit', 'مدار النقاط', 'Dots orbit', 1.8, (c, t, a) => { const D = a.dots(); let k = 0; const total = D.reduce((m, d) => m + d.dots.length, 0), R = hypot(a.w, a.h) * .5 + a.s * .5;
    D.forEach((w, i) => { const u = w.u, p = E.out3(st(seg(t, .05, .6), i, D.length, .3)); if (a.look.under) a.put(c, u, {a: E.io(seg(t, .75, 1))}, 'under'); c.save(); c.globalAlpha *= E.io(p); c.filter = p < 1 ? `blur(${(1 - p) * a.s * .16}px)` : 'none'; c.drawImage(w.body, u.x + u.ox, u.y + u.oy, u.iw, u.ih); c.restore(); });
    D.forEach(w => w.dots.forEach(d => { const i = k++, p = E.glide(st(seg(t, .1, 1), i, total, .3)), g = i / total * PI * 2 + (1 - p) * PI * 2.6, ox = cos(g) * R, oy = sin(g) * R * (a.h / a.w * .8 + .35), z = 1 + (1 - p) * .9; c.save(); c.globalAlpha *= E.io(t * 6); c.translate(mix(ox, d.x, p), mix(oy, d.y, p)); c.rotate((1 - p) * 4); c.scale(z, z); c.drawImage(d.img, -d.w / 2, -d.h / 2, d.w, d.h); c.restore(); })); });
  K('pen-write', 'كتابة بالقلم', 'Pen writing', 2.2, (c, t, a) => { const L = a.lines, tot = L.reduce((n, l) => n + l.w, 0); let acc = 0;
    L.forEach((l, i) => { const q = seg(t * 1.02, acc / tot, (acc + l.w) / tot); acc += l.w; if (q <= 0) return; const m = a.s * .25, w = l.w + 2 * m, d = -a.dir, k = a.s * .3, f = a.s * .22, x = -d * (q * (w + f + k) - w / 2);
      a.wipe(c, a.units('line')[i], x, f, k);
      if (q < 1) { const y = l.base - a.s * .16 + sin(q * w / a.s * 7) * a.s * .16; c.save(); c.translate(x, y); c.rotate(-.62 * d); c.fillStyle = a.accent; c.shadowColor = a.accent; c.shadowBlur = a.s * .14; c.beginPath(); c.moveTo(-a.s * .035, 0); c.lineTo(a.s * .035, 0); c.lineTo(a.s * .065, -a.s * .3); c.lineTo(a.s * .05, -a.s * 1.7); c.lineTo(-a.s * .05, -a.s * 1.7); c.lineTo(-a.s * .065, -a.s * .3); c.closePath(); c.fill(); c.restore(); } }); });
  K('grow-baseline', 'نمو من السطر', 'Grow from line', 1.4, (c, t, a) => { for (const l of a.lines) { const li = l.li, q = st(t, li, a.lines.length, .25), w = E.glide(seg(q, 0, .45)) * l.w, z = E.glide(seg(q, .6, 1)); c.save(); c.globalAlpha *= 1 - z; c.fillStyle = a.accent; c.fillRect(-w / 2, l.base - a.s * .1, w, a.s * .1); c.restore();
      const us = a.letters().filter(u => u.li === li); a.each(c, 'letter', (u) => { const p = E.spring(st(seg(q, .25, 1), us.indexOf(u), us.length, .4), 2.4, 6), b = l.base - u.y; return {sy: max(0, p), y: b * (1 - p), a: p > 0.01 ? 1 : 0}; }, li); } });
  K('join-letters', 'اتصال الحروف', 'Letters join', 1.8, (c, t, a) => { const p = E.glide(seg(t, .34, .82)), j = E.io(seg(t, .5, .7)), us = a.letters();
    const iso = u => a.glyph([...u.raw].filter(ch => ch !== '\u200d').join(''));
    // the apart state is laid out like real text, so separate letters never sit on each other
    const apart = a.joinLay ??= (() => { const m = new Map(); a.lines.forEach(l => { const L = us.filter(u => u.li === l.li), gap = a.s * .13, step = (u, i) => iso(u).w + (i && L[i - 1].wi !== u.wi ? gap * 2.6 : i ? gap : 0), tot = L.reduce((n, u, i) => n + step(u, i), 0), z = min(1, a.W * .9 / tot); let x = -tot / 2; L.forEach((u, i) => { x += step(u, i); m.set(u, {x: (x - iso(u).w / 2) * z * a.dir, z}); }); }); return m; })();
    us.forEach((u, i) => { const n = us.length, e = E.back(st(seg(t, 0, .42), i, n, .5), 1.6), o = apart.get(u), x = mix(o.x, u.x, p), y = u.y + (a.lines[u.li].base - u.y) - (a.lines[0].base - a.lines[0].y);
      a.put(c, iso(u), {x, y, s: max(0, e) * mix(o.z, 1, p), color: u.wi % 2 ? a.accent : a.ink, a: (1 - j) * E.io(e * 3)}); if (j > 0) a.put(c, u, {x: x - u.x, a: j}); }); });
  K('harakat', 'رقصة الحركات', 'Harakat dance', 1.7, (c, t, a) => { const M = ['َ', 'ُ', 'ِ', 'ّ', 'ْ', 'ً', 'ٌ', 'ٰ'], n = 16;
    a.each(c, 'word', (u, i, k) => { const p = E.out(st(seg(t, .12, 1), i, k, .35)); return {y: (1 - p) * a.s * .8, a: E.io(p * 1.6)}; });
    for (let i = 0; i < n; i++) { const q = clamp((t - rnd(i, 1) * .35) / .65), g = i / n * PI * 2 + rnd(i, 2), r = E.out3(q), x = cos(g) * (a.w * .5 * r + a.s * .6 * r), y = sin(g) * (a.h * .5 * r + a.s * .8 * r) - sin(q * PI) * a.s * .5; if (q <= 0 || q >= 1) continue; a.put(c, a.glyph('ـ' + M[i % M.length]), {x, y, s: .9 + .8 * rnd(i, 4), r: (rnd(i, 5) - .5) * 2 * q * 3, color: i % 3 ? a.accent : a.ink, a: E.bell(q) ** .6}); } });
  K('manuscript', 'مخطوطة', 'Manuscript', 1.9, (c, t, a) => { const y = a.h / 2 + a.s * .55, w = E.glide(seg(t, 0, .5)) * a.w * .5, z = 1 - E.io(seg(t, .84, 1)), r = a.s * .085;
    c.save(); c.globalAlpha *= z; for (const s of [-1, 1]) { c.fillStyle = a.accent; c.fillRect(-w, s * y - a.s * .012, 2 * w, a.s * .024); [0, 1, -1].forEach((k, i) => { const p = E.back(seg(t, .12 + i * .06, .5 + i * .06), 2); nuqta(c, k * a.s * .34, s * y, r * p * (k ? .7 : 1), a.accent); }); for (const e of [-1, 1]) nuqta(c, e * w, s * y, r * .6 * E.io(t * 5), a.accent); } c.restore();
    for (let i = 0; i < a.lines.length; i++) { const l = a.lines[i], q = E.out3(st(seg(t, .2, 1), i, a.lines.length, .35)), f = a.s * 1.6, W = l.w / 2 + a.s * .3; if (q > 0) a.wipe(c, a.units('line')[i], a.dir * mix(-W, W + f, q), f); } });
  K('star-pattern', 'نجمة ثمانية', 'Eight-point star', 1.4, (c, t, a) => { const R = hypot(a.w, a.h) * .5 + a.s, r = E.glide(t) * R * 1.35, rot = (1 - E.out3(t)) * PI * .75, star = (r, g0) => { const p = new Path2D(); for (let k = 0; k < 2; k++) { const q = new Path2D(); for (let i = 0; i < 4; i++) { const g = g0 + k * PI / 4 + i * PI / 2; q[i ? 'lineTo' : 'moveTo'](cos(g) * r, sin(g) * r); } q.closePath(); p.addPath(q); } return p; };
    c.save(); c.clip(star(r, rot)); a.draw(c, {s: 1 + (1 - E.out3(t)) * .35}); c.restore(); c.save(); c.strokeStyle = a.accent; c.lineJoin = 'round'; for (let i = 0; i < 3; i++) { c.globalAlpha = E.bell(t) * (1 - i * .28); c.lineWidth = a.s * .04 * (1 - i * .25); c.stroke(star(r * (1 + i * .13) + i * a.s * .1, rot * (1 + i * .35))); } c.restore(); });
})();
