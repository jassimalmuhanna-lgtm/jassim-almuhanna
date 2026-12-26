// Reveal: masks, shutters and drawn shapes.
(() => {
  const TM = globalThis.TM, {add, E, st, rnd, seg, clamp, mix} = TM, {sin, cos, PI, exp, floor, max, min, abs, hypot, ceil} = Math;
  const K = (...x) => add('reveal', ...x);
  const clipDraw = (c, a, path, p) => { c.save(); c.clip(path); a.draw(c, p); c.restore(); };
  const rect = (x, y, w, h) => { const p = new Path2D(); p.rect(x, y, w, h); return p; };
  const M = a => a.s * .3;

  K('light-wipe', 'مسح ضوئي', 'Light wipe', 1.15, (c, t, a) => {
    const m = M(a), f = a.s * .6, w = a.w / 2 + m, x = a.dir * mix(-w, w + f, E.glide(t)), g = E.bell(t) ** .5;
    a.wipe(c, a.units('block')[0], x, f);
    c.save(); c.globalAlpha *= g; c.shadowColor = a.accent; c.shadowBlur = a.s * .5; c.fillStyle = a.accent; c.beginPath(); c.roundRect(x - a.s * .03, -a.h / 2 - m, a.s * .06, a.h + 2 * m, a.s * .03); c.fill(); c.fill(); c.restore();
  });
  K('iris', 'فتحة العين', 'Iris', 1.1, (c, t, a) => {
    const r = E.glide(t) * (hypot(a.w, a.h) / 2 + a.s * .4), p = new Path2D(); p.arc(0, 0, r, 0, 7); clipDraw(c, a, p, {s: 1.25 - .25 * E.out3(t)});
    c.save(); c.strokeStyle = a.accent; [1, .6].forEach((k, i) => { c.globalAlpha = E.bell(t) * k; c.lineWidth = a.s * .07 * (1 - t) * k; c.beginPath(); c.arc(0, 0, r + a.s * .16 * i, 0, 7); c.stroke(); }); c.restore();
  });
  K('split-doors', 'بابان', 'Split doors', 1.1, (c, t, a) => { const p = E.swift(t), g = 1 - E.out3(t), h = a.H;
    c.save(); c.globalAlpha *= E.bell(clamp(t * 1.15)); c.fillStyle = a.accent; c.fillRect(-a.w * .55 * E.out(t), -a.s * .02, a.w * 1.1 * E.out(t), a.s * .04); c.restore();
    clipDraw(c, a, rect(-a.W, -h, a.W * 2, h), {y: (1 - p) * a.h * .62}); clipDraw(c, a, rect(-a.W, 0, a.W * 2, h), {y: -(1 - p) * a.h * .62}); });
  K('liquid-fill', 'تعبئة سائلة', 'Liquid fill', 1.7, (c, t, a) => {
    const b = a.units('block')[0], m = M(a), lv = mix(a.h / 2 + m, -a.h / 2 - m, E.io(seg(t, .12, .95))), amp = a.s * .16 * E.bell(t) ** .6, w = a.w / 2 + a.pad, wave = ph => { const p = new Path2D(); p.moveTo(-w, a.H); for (let i = 0; i <= 60; i++) { const x = mix(-w, w, i / 60); p.lineTo(x, lv + sin(x / a.s * 2.3 + t * 11 + ph) * amp + sin(x / a.s * 4.1 - t * 8) * amp * .4); } p.lineTo(w, a.H); return p; };
    a.draw(c, {a: .16 * E.io(t * 5) * (1 - E.io(seg(t, .8, .97)))}); c.save(); c.globalAlpha *= .75 * (1 - E.io(seg(t, .85, .98))); c.clip(wave(1.6)); a.put(c, b, {color: a.accent}); c.restore(); clipDraw(c, a, wave(0));
  });
  K('blinds', 'مصاريع', 'Blinds', 1.15, (c, t, a) => { const n = 12, m = M(a), w = a.w + 2 * m, p = new Path2D(); for (let i = 0; i < n; i++) { const q = E.glide(st(t, a.dir > 0 ? i : n - 1 - i, n, .45)); p.rect(-w / 2 + i * w / n + (a.dir < 0 ? (1 - q) * w / n : 0), -a.H, w / n * q + .6, a.H * 2); } clipDraw(c, a, p, {x: a.dir * -(1 - E.out3(t)) * a.s * .5}); });
  K('block-wipe', 'كتلة ملوّنة', 'Block wipe', 1.25, (c, t, a) => a.lines.forEach((l, i) => {
    const q = st(t, i, a.lines.length, .3), A = E.swift(seg(q, 0, .52)), B = E.swift(seg(q, .42, 1)), m = a.s * .16, w = l.w + 2 * m, X = f => a.dir > 0 ? -w / 2 + f * w : w / 2 - f * w, x0 = min(X(A), X(B)), x1 = max(X(A), X(B));
    c.save(); c.clip(a.dir > 0 ? rect(-w / 2, l.top - m * 2, B * w, l.h + 4 * m) : rect(X(B), l.top - m * 2, B * w, l.h + 4 * m)); a.put(c, a.units('line')[i]); c.restore();
    c.fillStyle = i % 2 ? a.ink : a.accent; c.fillRect(x0, l.top - m, x1 - x0, l.h + 2 * m); }));
  K('diagonal-bars', 'شرائط مائلة', 'Diagonal bars', 1.2, (c, t, a) => { const n = 9, m = M(a), H = a.h + 2 * m, k = H * .45, w = (a.w + 2 * m + k) / n;
    for (let i = 0; i < n; i++) { const q = E.out(st(t, a.dir > 0 ? i : n - 1 - i, n, .45)), x = -a.w / 2 - m - k + i * w, p = new Path2D(); p.moveTo(x, H / 2); p.lineTo(x + w + 1, H / 2); p.lineTo(x + w + k + 1, -H / 2); p.lineTo(x + k, -H / 2);
      const d = (1 - q) * H * 1.1 * (i % 2 ? 1 : -1); c.save(); c.beginPath(); c.rect(-a.W, -H / 2, a.W * 2, H); c.clip(); c.translate(-d * k / H, d); clipDraw(c, a, p); c.restore(); } });
  K('ink-drops', 'قطرات', 'Drops', 1.3, (c, t, a) => { const p = new Path2D(), n = 11; for (let i = 0; i < n; i++) { const x = mix(-.5, .5, (i + .5) / n) * a.w, y = (rnd(i, 1) - .5) * a.h * .8, q = clamp((t - rnd(i, 2) * .4) / .6), r = E.glide(q) * (a.h * .75 + a.w / n + a.s * .5); if (q <= 0) continue; p.moveTo(x + r, y); p.arc(x, y, r, 0, 7);
      if (q < .5) { c.save(); c.globalAlpha *= 1 - q * 2; c.strokeStyle = a.accent; c.lineWidth = a.s * .04; c.beginPath(); c.arc(x, y, r + a.s * .12, 0, 7); c.stroke(); c.restore(); } } clipDraw(c, a, p); });
  K('brush', 'فرشاة', 'Brush', 1.35, (c, t, a) => a.lines.forEach((l, i) => {
    const q = st(t, i, a.lines.length, .35), m = a.s * .24, w = l.w + 2.6 * m, h = l.h + 1.7 * m, p = E.glide(seg(q, 0, .62)), off = E.glide(seg(q, .5, 1));
    const stroke = f => { const s = new Path2D(), n = 15; for (let k = 0; k < n; k++) { const j = rnd(k, i + 3), y = l.y - h / 2 + k * h / n, tip = f * w * (1 + .1 * j) - j * w * .1, x0 = -w / 2 + rnd(k, 9) * m * .8, len = clamp(tip, 0, w - rnd(k, 5) * m) - 0; if (len > 0) s.rect(a.dir > 0 ? x0 : -x0 - len, y, len, h / n + .8); } return s; };
    c.save(); c.clip(stroke(p)); if (off < 1) { c.save(); c.globalAlpha *= 1 - off; c.fillStyle = a.accent; c.fillRect(-w, l.y - h, 2 * w, 2 * h); c.restore(); a.put(c, a.units('line')[i], {color: a.bgc, a: 1 - off}); } a.put(c, a.units('line')[i], {a: off}); c.restore(); }));
  K('torn-paper', 'ورق ممزّق', 'Torn paper', 1.3, (c, t, a) => {
    const m = M(a), w = a.w + 2 * m, H = a.h + 2 * m, p = E.glide(t), edge = (off) => { const s = new Path2D(), x = a.dir > 0 ? -w / 2 + p * (w + a.s) - off : w / 2 - p * (w + a.s) + off; s.moveTo(a.dir > 0 ? -a.W : a.W, -H); for (let i = 0; i <= 46; i++) s.lineTo(x + (rnd(i, 1) - .5) * a.s * .22 + sin(i * .55) * a.s * .13, -H + i * 2 * H / 46); s.lineTo(a.dir > 0 ? -a.W : a.W, H); return s; };
    c.save(); c.clip(rect(-w / 2, -H / 2, w, H)); c.fillStyle = a.accent; c.globalAlpha *= .95 * (1 - E.io(seg(t, .82, 1))); c.save(); c.clip(edge(0)); const front = new Path2D(edge(0)); front.addPath(edge(a.s * .28)); c.fill(front, 'evenodd'); c.restore(); c.restore();
    clipDraw(c, a, edge(a.s * .28 * (1 - E.io(seg(t, .85, 1)))));
  });
  K('ruled-lines', 'أسطر مسطّرة', 'Ruled lines', 1.25, (c, t, a) => a.lines.forEach((l, i) => {
    const q = st(t, i, a.lines.length, .4), y = l.bot + a.s * .1, w = l.w + a.s * .3, A = E.glide(seg(q, 0, .5)), B = E.glide(seg(q, .55, 1)), p = E.out(seg(q, .22, .85));
    c.save(); c.beginPath(); c.rect(-a.W, y - l.h - a.s * .5, a.W * 2, l.h + a.s * .5); c.clip(); a.put(c, a.units('line')[i], {y: (1 - p) * (l.h + a.s * .3)}); c.restore();
    if (B < 1) { c.fillStyle = a.accent; const x0 = a.dir > 0 ? -w / 2 + B * w : w / 2 - A * w; c.fillRect(x0, y, (A - B) * w, a.s * .045); } }));
  K('scan-rows', 'مسح أفقي', 'Scan rows', 1.3, (c, t, a) => { const m = M(a), H = a.h + 2 * m, y = mix(-H / 2, H * .62, E.io(t)), n = 34;
    for (let i = 0; i < n; i++) { const ry = -H / 2 + i * H / n, d = y - ry; if (d < -H * .11) continue; const k = clamp(d / (H * .11) * .5 + .5); c.save(); c.globalAlpha *= k; c.translate((1 - k) * a.s * 1.6 * (i % 2 ? 1 : -1), 0); clipDraw(c, a, rect(-a.W, ry, a.W * 2, H / n + .5)); c.restore(); }
    c.save(); c.globalAlpha *= E.bell(t) ** .5; const g = c.createLinearGradient(0, y - a.s * .7, 0, y); g.addColorStop(0, a.accent + '00'); g.addColorStop(1, a.accent + '88'); c.fillStyle = g; c.fillRect(-a.w / 2 - m, y - a.s * .7, a.w + 2 * m, a.s * .7); c.fillStyle = a.accent; c.fillRect(-a.w / 2 - m, y, a.w + 2 * m, a.s * .035); c.restore(); });
  K('frame-draw', 'إطار يُرسم', 'Frame draw', 1.5, (c, t, a) => { const m = a.s * .42, w = a.w + 2 * m, h = a.h + 2 * m, q = E.glide(seg(t, 0, .62)), z = E.io(seg(t, .74, 1)), per = 2 * (w + h);
    c.save(); c.globalAlpha *= 1 - z; c.strokeStyle = a.accent; c.lineWidth = a.s * .055; c.lineJoin = 'round'; c.setLineDash([q * per / 2, per]); for (const k of [1, -1]) { c.save(); c.scale(k, k); c.beginPath(); c.moveTo(-w / 2, -h / 2); c.lineTo(w / 2, -h / 2); c.lineTo(w / 2, h / 2); c.lineTo(-w / 2, h / 2); c.closePath(); c.stroke(); c.restore(); } c.restore();
    const p = E.out(seg(t, .24, .9)); c.save(); c.beginPath(); c.rect(-w / 2, -h / 2, w, h); c.clip(); a.each(c, 'line', (u, i) => ({x: (1 - p) * w * (i % 2 ? 1 : -1)})); c.restore(); });
  K('checker', 'رقعة شطرنج', 'Checker', 1.2, (c, t, a) => { const m = M(a), w = a.w + 2 * m, h = a.h + 2 * m, cell = max(a.s * .42, w / 16), nx = ceil(w / cell), ny = ceil(h / cell), p = new Path2D();
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const d = ((a.dir > 0 ? i : nx - 1 - i) + j) / (nx + ny), q = E.glide(clamp((t - d * .5 - ((i + j) % 2) * .14) / .36)), z = q * (cell / 2 + .5); if (z > 0) p.rect(-w / 2 + (i + .5) * cell - z, -h / 2 + (j + .5) * cell - z, z * 2, z * 2); } clipDraw(c, a, p); });
  K('aperture', 'عدسة الكاميرا', 'Aperture', 1.2, (c, t, a) => { const R = hypot(a.w, a.h) / 2 + a.s * .8, r = E.glide(t) * R * 1.16, rot = (1 - E.out3(t)) * 2.2, n = 7, p = new Path2D(); for (let i = 0; i <= n; i++) { const g = rot + i / n * PI * 2; p[i ? 'lineTo' : 'moveTo'](cos(g) * r, sin(g) * r); }
    clipDraw(c, a, p, {r: rot * -.06, s: 1 + (1 - E.out3(t)) * .3}); c.save(); c.globalAlpha *= E.bell(t); c.strokeStyle = a.accent; c.lineWidth = a.s * .035; for (let i = 0; i < n; i++) { const g = rot + i / n * PI * 2, e = g + PI * .62; c.beginPath(); c.moveTo(cos(g) * r, sin(g) * r); c.lineTo(cos(g) * r + cos(e) * -a.s * 1.4, sin(g) * r + sin(e) * -a.s * 1.4); c.stroke(); } c.stroke(p); c.restore(); });
})();
