// Kinetic: words and lines as bodies with weight.
(() => {
  const TM = globalThis.TM, {add, E, st, rnd, seg, clamp, mix} = TM, {sin, cos, PI, exp, abs, max, min} = Math;
  const K = (...x) => add('kinetic', ...x);
  const lineClip = (c, a, l, m = .14) => { c.beginPath(); c.rect(-a.W, l.top - a.s * m, a.W * 2, l.h + a.s * m * 2); c.clip(); };

  K('rise-words', 'صعود الكلمات', 'Rise', 1.0, (c, t, a) => {
    for (const l of a.lines) { c.save(); lineClip(c, a, l);
      a.each(c, 'word', (u, i, n) => { const p = E.out(st(t, i, n, .42)); return {y: (1 - p) * (l.h + a.s * .5), r: (1 - p) * .09 * -a.dir, px: a.dir, a: min(1, p * 4)}; }, l.li); c.restore(); }
  });
  K('spring-pop', 'نبضة زنبركية', 'Spring pop', 1.25, (c, t, a) => a.each(c, 'word', (u, i, n) => {
    const q = st(t, i, n, .4), p = E.spring(q, 3.2, 6.5); return {s: max(0, p), r: (1 - E.out(q)) * .35 * (i % 2 ? 1 : -1), a: min(1, q * 9)}; }));
  K('drop-bounce', 'سقوط وارتداد', 'Drop and bounce', 1.35, (c, t, a) => a.each(c, 'word', (u, i, n) => {
    const q = st(t, i, n, .4), p = E.bounce(q), hit = [.364, .727, .909].reduce((m, h, k) => m + exp(-(((q - h) / .035) ** 2)) * [.26, .12, .05][k], 0);
    return {y: -(1 - p) * (a.H * .5 + a.h / 2), sy: 1 - hit, sx: 1 + hit * .55, py: 1, a: q > 0 ? 1 : 0}; }));
  K('slide-brake', 'انزلاق وفرملة', 'Slide and brake', 1.1, (c, t, a) => a.each(c, 'line', (u, i, n) => {
    const q = st(t, i, n, .3), p = E.out(q), d = i % 2 ? a.dir : -a.dir, v = exp(-9 * q), rock = sin(q * PI * 3.2) * exp(-5 * q) * (1 - q);
    return {x: d * (1 - p) * a.W * 1.05 - d * rock * a.s * .28, kx: -d * v * .9 + d * rock * .42, py: 1, a: q > 0 ? 1 : 0}; }));
  K('pendulum', 'بندول', 'Pendulum', 1.6, (c, t, a) => a.each(c, 'line', (u, i, n) => {
    const q = st(t, i, n, .22), ang = cos(q * PI * 4.4) * exp(-3.6 * q) * (1 - E.io(seg(q, .7, 1))), L = a.s * 4;
    const r = ang * .85 * (i % 2 ? -1 : 1); return {r, x: -sin(r) * L, y: -(1 - cos(r)) * L, a: E.io(q * 7)}; }));
  K('stamp', 'ختم', 'Stamp', .95, (c, t, a) => {
    const hit = .34, q = seg(t, 0, hit), after = max(0, t - hit), z = mix(3.4, 1, E.in3(q)), sh = after > 0 ? exp(-9 * after) * (1 - t) : 0;
    if (after > 0) { const r = E.out3(after / (1 - hit)); c.save(); c.globalAlpha *= (1 - r) * .9; c.strokeStyle = a.accent; c.lineWidth = a.s * .075 * (1 - r) + 1; c.lineCap = 'round';
      for (let i = 0; i < 26; i++) { const g = i / 26 * PI * 2 + rnd(i) * .2, ex = a.w * .5 + a.s * .25, ey = a.h * .5 + a.s * .25, d = r * a.s * (.6 + rnd(i, 2)), x = cos(g) * ex, y = sin(g) * ey; c.beginPath(); c.moveTo(x + cos(g) * d, y + sin(g) * d); c.lineTo(x + cos(g) * (d + a.s * .55 * (1 - r)), y + sin(g) * (d + a.s * .55 * (1 - r))); c.stroke(); } c.restore(); }
    c.translate(sin(after * 95) * sh * a.s * .16, cos(after * 80) * sh * a.s * .1);
    a.draw(c, {s: z * (1 - .1 * E.bell(seg(t, hit, hit + .14))), r: (1 - q) * -.22 + sin(after * 60) * sh * .02, a: E.io(q * 2.2), blur: (1 - q) * a.s * .08});
  });
  K('rubber-stretch', 'مطاط', 'Rubber', 1.3, (c, t, a) => a.each(c, 'line', (u, i, n) => {
    const q = st(t, i, n, .28), p = E.spring(q, 4.2, 5.2); return {sx: max(.01, p), sy: clamp(1 + (1 - p) * .55, .3, 1.8), a: E.io(q * 8)}; }));
  K('whip-pan', 'سحبة خاطفة', 'Whip pan', .9, (c, t, a) => {
    const p = E.out(t), v = (1 - p), n = v > .004 ? 44 : 1;
    for (let i = n - 1; i >= 0; i--) a.draw(c, {x: a.dir * (v + i * v * .016) * a.W * 1.15, a: i ? .055 * (1 - i / n) : clamp(1.15 - v), kx: a.dir * v * .35});
  });
  K('orbit-in', 'مدار', 'Orbit in', 1.4, (c, t, a) => a.each(c, 'word', (u, i, n) => {
    const p = E.out3(st(t, i, n, .3)), g = (1 - p) * PI * 1.5 + i, r = (1 - p) ** 1.4 * a.W * .62; return {x: cos(g) * r, y: sin(g) * r * .8, s: .25 + .75 * p, r: (1 - p) * -1.1, a: E.io(p * 2.4)}; }));
  K('soft-focus', 'تركيز ناعم', 'Soft focus', 1.2, (c, t, a) => a.each(c, 'word', (u, i, n) => {
    const p = E.out3(st(t, i, n, .5)); return {y: (1 - p) * a.s * .45, s: 1 + (1 - p) * .12, a: E.io(p * 1.1), blur: (1 - p) ** 1.5 * a.s * .3}; }));
  K('jelly', 'جيلي', 'Jelly', 1.35, (c, t, a) => {
    const k = exp(-4.2 * t) * (1 - E.io(seg(t, .7, 1))), w = sin(t * PI * 7);
    a.each(c, 'word', (u, i, n) => ({s: E.back(seg(t, 0, .3), 2.4), sx: 1 + w * k * .32, sy: 1 - w * k * .3, kx: cos(t * PI * 7 + i * .7) * k * .5, py: 1, a: E.io(t * 9)}));
  });
  K('magnet', 'مغناطيس', 'Magnet', 1.15, (c, t, a) => {
    const hit = .52, q = seg(t, 0, hit), ring = seg(t, hit, 1);
    a.each(c, 'word', (u, i) => { const g = rnd(i, 1) * PI * 2, d = (1 - q ** 3.2) * a.W * (.28 + .22 * rnd(i, 2)), k = sin(ring * PI * 5) * exp(-5 * ring) * .06 * (1 - ring);
      return {x: cos(g) * d + u.x * -k, y: sin(g) * d * 1.1, r: (1 - q ** 2.4) * (rnd(i, 3) - .5) * 1.7, s: 1 + k, a: E.io(t * 6)}; });
    if (ring > 0 && ring < 1) { c.save(); c.globalAlpha *= (1 - ring) ** 2; c.strokeStyle = a.accent; c.lineWidth = a.s * .07 * (1 - ring); const g = a.s * (.2 + 1.3 * E.out3(ring)); c.beginPath(); c.roundRect(-a.w / 2 - g, -a.h / 2 - g, a.w + 2 * g, a.h + 2 * g, a.s * .3 + g * .5); c.stroke(); c.restore(); }
  });
  K('seesaw', 'أرجوحة', 'Seesaw', 1.35, (c, t, a) => {
    const g = cos(t * PI * 4.2) * exp(-4 * t) * (1 - E.io(seg(t, .72, 1))) * .4; c.rotate(g * -a.dir);
    a.each(c, 'line', (u, i, n) => ({y: (1 - E.out(st(t, i, n, .15))) * a.s * 1.4, a: E.io(t * 6)}));
  });
  K('zoom-steps', 'تقريب بضربات', 'Zoom punches', 1.2, (c, t, a) => {
    const k = [0, .22, .44].reduce((m, b, i) => t >= b ? {z: mix([.3, .52, .76][i], [.52, .76, 1][i], E.out(seg(t, b, b + .22))), e: exp(-16 * (t - b)), i} : m, {z: .3, e: 1, i: 0});
    a.draw(c, {s: k.z * (1 + .1 * k.e * E.io(seg(t, 0, .05))), r: (1 - E.io(seg(t, .44, .6))) * [.05, -.05, 0][k.i], a: E.io(t * 14)});
  });
  K('stack-build', 'بناء الأسطر', 'Stack build', 1.3, (c, t, a) => {
    const n = a.lines.length, step = (a.h) / max(1, n);
    a.each(c, 'line', (u, i) => { const own = E.out(st(t, i, n, .5)); let push = 0; for (let j = i + 1; j < n; j++) push += (1 - E.out(st(t, j, n, .5))) * step * .5;
      return {y: push + (1 - own) * a.s * 1.6, s: .55 + .45 * own, r: (1 - own) * .12 * (i % 2 ? 1 : -1), a: E.io(own * 1.5)}; });
  });
})();
