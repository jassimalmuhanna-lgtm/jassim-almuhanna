// Letters: each Arabic letter moves in its joined shape, so the word closes without a seam.
(() => {
  const TM = globalThis.TM, {add, E, st, rnd, seg, clamp, mix} = TM, {sin, cos, PI, exp, floor, max, min, abs} = Math;
  const K = (...x) => add('letters', ...x);
  const lineClip = (c, a, l, m = .14) => { c.beginPath(); c.rect(-a.W, l.top - a.s * m, a.W * 2, l.h + a.s * m * 2); c.clip(); };
  const AB = [...'ابتجدرسصطعفقكلمنهوي'], LB = [...'ABCDEFGHKLMNPRSTXYZ0123456789#%&'];
  const pool = u => u.word.rtl ? AB : LB;

  K('letter-rise', 'صعود الحروف', 'Letter rise', 1.1, (c, t, a) => {
    for (const l of a.lines) { c.save(); lineClip(c, a, l); a.each(c, 'letter', (u, i, n) => { const p = E.out(st(t, i, n, .55)); return {y: (1 - p) * (l.h + a.s * .4)}; }, l.li); c.restore(); }
  });
  K('letter-cascade', 'شلال الحروف', 'Cascade', 1.35, (c, t, a) => a.each(c, 'letter', (u, i, n) => {
    const q = st(t, i, n, .55), p = E.back(q, 1.9); return {y: -(1 - p) * a.s * 1.9, r: (1 - E.out3(q)) * -.9 * a.dir, a: E.io(q * 4)}; }));
  K('typewriter', 'آلة كاتبة', 'Typewriter', 1.7, (c, t, a) => {
    const us = a.letters(), n = us.length, k = floor(seg(t, .04, .94) * n + .001);
    a.each(c, 'letter', (u, i) => i < k ? {} : null);
    const u = us[min(n - 1, max(0, k - 1))], x = k ? u.x + a.dir * (u.w / 2 + a.s * .09) : us[0].x - a.dir * us[0].w / 2;
    c.save(); c.globalAlpha *= t > .94 ? 1 - seg(t, .94, 1) : 1; c.fillStyle = a.accent; c.fillRect(x - a.s * .035, u.y - u.h * .56, a.s * .07, u.h * 1.12); c.restore();
  });
  K('letter-wave', 'موجة الحروف', 'Wave in', 1.4, (c, t, a) => a.each(c, 'letter', (u, i, n) => {
    const q = st(t, i, n, .5), k = (1 - q) ** 1.3; return {y: sin(q * PI * 3) * a.s * .75 * k, r: cos(q * PI * 3) * .3 * k, s: .6 + .4 * E.out(q), a: E.io(q * 4)}; }));
  K('letter-pop', 'فرقعة الحروف', 'Letter pop', 1.2, (c, t, a) => a.each(c, 'letter', (u, i, n) => {
    const q = clamp((t - rnd(i, 4) * .55) / .45); return {s: max(0, E.spring(q, 2.6, 6)), a: E.io(q * 10)}; }));
  K('letter-spin', 'دوران الحروف', 'Letter spin', 1.3, (c, t, a) => a.each(c, 'letter', (u, i, n) => {
    const q = st(t, i, n, .5), p = E.back(q, 1.2); return {r: (1 - p) * PI * 1.5 * a.dir, s: max(0, p), a: E.io(q * 3)}; }));
  K('scatter-gather', 'تجمّع من الشتات', 'Gather', 1.6, (c, t, a) => a.each(c, 'letter', (u, i, n) => {
    const p = E.glide(clamp((t - rnd(i, 5) * .22) / .78)), x = (rnd(i, 1) - .5) * a.W * 1.05 - u.x, y = (rnd(i, 2) - .5) * a.H * .95 - u.y, arc = E.bell(p) * a.s * (rnd(i, 7) - .5) * 3;
    return {x: x * (1 - p) + arc, y: y * (1 - p), r: (1 - p) * (rnd(i, 3) - .5) * 7, s: mix(.5 + rnd(i, 6) * 1.1, 1, p), a: E.io(t * 5) * (.25 + .75 * p)}; }));
  K('tracking-in', 'انضمام الحروف', 'Tracking in', 1.3, (c, t, a) => { const p = E.out3(t), k = 1 - p;
    a.each(c, 'letter', u => ({x: u.x * k * 1.15, a: E.io(p * 1.25), blur: k * k * a.s * .22})); });
  K('letter-focus', 'تركيز الحروف', 'Letter focus', 1.3, (c, t, a) => a.each(c, 'letter', (u, i, n) => {
    const p = E.out3(clamp((t - rnd(i, 9) * .5) / .5)); return {a: E.io(p * 1.2), blur: (1 - p) * a.s * .35, s: 1 + (1 - p) * .5}; }));
  K('decode', 'فك الشفرة', 'Decode', 1.5, (c, t, a) => {
    const step = floor(t * 34); a.each(c, 'letter', (u, i, n) => { const q = st(t, i, n, .55); return q >= .62 ? {y: 0, color: q < .74 ? a.accent : undefined} : null; });
    a.letters().forEach((u, i, us) => { const q = st(t, i, us.length, .55); if (q <= .02 || q >= .62) return; const set = pool(u), g = a.glyph(set[floor(rnd(i * 7 + step, 3) * set.length)]);
      a.put(c, g, {x: u.x, y: u.y, s: min(1, u.w / g.w * 1.25), color: rnd(i + step, 8) > .6 ? a.accent : a.ink, a: .35 + .65 * rnd(i + step, 5)}); });
  });
  K('slot-machine', 'ماكينة الحظ', 'Slot machine', 1.7, (c, t, a) => {
    a.letters().forEach((u, i, us) => { const p = E.back(E.out3(st(t, i, us.length, .4)), .55), n = 6 + (i % 4), set = pool(u), h = u.h + a.s * .42, off = (1 - p) * n * h;
      c.save(); c.beginPath(); c.rect(u.x - u.w / 2 - a.s * .22, u.y - h / 2, u.w + a.s * .44, h); c.clip();
      for (let k = 0; k <= n; k++) { const y = off - k * h; if (abs(y) > h * 1.05) continue; if (k === 0) a.put(c, u, {y}); else { const g = a.glyph(set[floor(rnd(i * 5 + k, 2) * set.length)]); a.put(c, g, {x: u.x, y: u.y + y, s: min(1, u.w / g.w * 1.3), color: a.ink, a: .8}); } }
      c.restore(); });
  });
  K('domino', 'دومينو', 'Domino', 1.35, (c, t, a) => a.each(c, 'letter', (u, i, n) => {
    const q = st(t, i, n, .6), p = E.bounce(q); return {r: (1 - p) * -PI * .42 * a.dir, px: -a.dir, py: 1, sx: .7 + .3 * p, a: E.io(q * 3.2)}; }));
  K('spring-line', 'حبل زنبركي', 'Spring line', 1.4, (c, t, a) => a.each(c, 'letter', (u, i, n) => {
    const q = st(t, i, n, .35), k = 1 - E.spring(q, 4, 5); return {y: k * a.s * 1.25 * (i % 2 ? 1 : -1), sy: 1 + abs(k) * .35, a: E.io(q * 5)}; }));
  K('letter-rain', 'مطر الحروف', 'Letter rain', 1.5, (c, t, a) => {
    a.letters().forEach((u, i) => { const q = clamp((t - rnd(i, 3) * .42) / .58), p = E.out3(q), y = -(1 - p) * (a.H * .55 + a.h);
      for (let k = 5; k >= 0; k--) a.put(c, u, {y: y * (1 + k * .06) - k * (1 - p) * a.s * .25, a: q <= 0 ? 0 : k ? .13 * (1 - p) * (6 - k) / 3 : 1}); });
  });
  K('snake', 'مسار متعرّج', 'Snake', 1.6, (c, t, a) => a.each(c, 'letter', (u, i, n) => {
    const p = E.glide(st(t, i, n, .42)), k = 1 - p, d = k * a.W * 1.05; return {x: a.dir * -1 * -d, y: sin(k * PI * 2.6) * a.s * 1.9 * min(1, k * 1.6), r: cos(k * PI * 2.6) * .7 * min(1, k * 1.6), a: p > 0 ? 1 : 0}; }));
})();
