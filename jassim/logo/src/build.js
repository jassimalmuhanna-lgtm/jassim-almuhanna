// يبني لوقو جاسم المهنا: SVG -> HTML -> PNG عن طريق Playwright
const fs = require('fs');
const path = require('path');
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const { G, DEFS, TOP, BOTTOM, NAVY, NAMES } = require('./glyphs');

const OUT = path.resolve(__dirname, '..');
const C = 1024;
const rad = (d) => (d * Math.PI) / 180;

const glyph = (key, x, y, rot, s) => {
  const g = G[key];
  return `<g transform="translate(${x.toFixed(2)},${y.toFixed(2)}) rotate(${rot.toFixed(3)}) scale(${s}) translate(${-g.w / 2},-70)">${g.svg}</g>`;
};

// يوزع الحروف على قوس حسب عرضها
function arc(keys, r, span, center, s, top) {
  const widths = keys.map((k) => G[k].w * s);
  const total = (span * Math.PI * r) / 180;
  const gap = (total - widths.reduce((a, b) => a + b, 0) + (widths[0] + widths[widths.length - 1]) / 2) / (keys.length - 1);
  // span = من وسط أول حرف لوسط آخر حرف
  const centersLen = (span * Math.PI * r) / 180;
  const inner = widths.slice(1, -1).reduce((a, b) => a + b, 0) + (widths[0] + widths[widths.length - 1]) / 2;
  const g2 = (centersLen - inner) / (keys.length - 1);
  let pos = 0; const out = []; let edges = [];
  keys.forEach((k, i) => {
    if (i > 0) pos += widths[i - 1] / 2 + g2 + widths[i] / 2;
    const deg = (pos / r) * (180 / Math.PI);
    const th = top ? center - span / 2 + deg : center + span / 2 - deg;
    const x = C + r * Math.cos(rad(th));
    const y = C + r * Math.sin(rad(th));
    out.push(glyph(k, x, y, top ? th + 90 : th - 90, s));
    edges.push(th);
  });
  return { svg: out.join(''), gap: g2, edges };
}

const sparkle = (x, y, s, rot = 0) => `<g transform="translate(${x},${y}) rotate(${rot}) scale(${s})">
  <path d="M0,-40 C4,-8 8,-4 40,0 C8,4 4,8 0,40 C-4,8 -8,4 -40,0 C-8,-4 -4,-8 0,-40 Z" fill="url(#cuG)"/>
  <path d="M34,-38 C35,-30 36,-29 44,-28 C36,-27 35,-26 34,-18 C33,-26 32,-27 24,-28 C32,-29 33,-30 34,-38 Z" fill="url(#cuG)"/>
</g>`;

// عدسة وشتر ٦ شفرات
function lens(cx, cy, R, opts = {}) {
  const rOpen = R * 0.37, rBl = R * 0.86;
  const V = [...Array(6)].map((_, k) => [cx + rOpen * Math.cos(rad(60 * k + 15)), cy + rOpen * Math.sin(rad(60 * k + 15))]);
  const L = R * 3;
  const unit = (a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy); return [dx / l, dy / l]; };
  const shades = ['#D9955A', '#B87333', '#9C5C27', '#C98245', '#A8672C', '#E0A066'];
  const id = opts.id || 'L';
  let blades = '';
  for (let k = 0; k < 6; k++) {
    const a = V[k], b = V[(k + 1) % 6], p = V[(k + 5) % 6];
    const uk = unit(a, b), up = unit(p, a);
    const pts = [a, b, [b[0] + uk[0] * L, b[1] + uk[1] * L], [a[0] + up[0] * L, a[1] + up[1] * L]];
    const ang = 60 * k + 15 + 120;
    blades += `<linearGradient id="bg${id}${k}" gradientUnits="userSpaceOnUse" x1="${cx}" y1="${cy}" x2="${(cx + rBl * Math.cos(rad(ang))).toFixed(1)}" y2="${(cy + rBl * Math.sin(rad(ang))).toFixed(1)}"><stop offset="0" stop-color="${shades[k]}"/><stop offset=".55" stop-color="${shades[(k + 3) % 6]}"/><stop offset="1" stop-color="#6e3d17"/></linearGradient>`;
    blades += `<polygon points="${pts.map((q) => q.map((v) => v.toFixed(1)).join(',')).join(' ')}" fill="url(#bg${id}${k})" stroke="#3a1d08" stroke-width="${R * 0.008}" stroke-linejoin="round"/>`;
  }
  const knurl = [...Array(96)].map((_, i) => {
    const t = rad(i * 3.75); const r1 = R * 1.06, r2 = R * 1.12;
    return `<line x1="${(cx + r1 * Math.cos(t)).toFixed(1)}" y1="${(cy + r1 * Math.sin(t)).toFixed(1)}" x2="${(cx + r2 * Math.cos(t)).toFixed(1)}" y2="${(cy + r2 * Math.sin(t)).toFixed(1)}"/>`;
  }).join('');
  return `
  <defs>
    <radialGradient id="glass${id}" cx="${cx}" cy="${cy}" r="${R}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#1b2a55"/><stop offset=".55" stop-color="#0b1330"/><stop offset="1" stop-color="#02040b"/>
    </radialGradient>
    <radialGradient id="hole${id}" cx="${cx - rOpen * .25}" cy="${cy - rOpen * .3}" r="${rOpen * 1.2}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#3b4f8f"/><stop offset=".45" stop-color="#1a2552"/><stop offset="1" stop-color="#03050e"/>
    </radialGradient>
    <clipPath id="bl${id}"><circle cx="${cx}" cy="${cy}" r="${rBl}"/></clipPath>
    <filter id="soft${id}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="${R * 0.02}"/></filter>
  </defs>
  <circle cx="${cx}" cy="${cy}" r="${R * 1.16}" fill="#05080f" stroke="url(#cuG)" stroke-width="${R * 0.02}"/>
  <g stroke="#7A4520" stroke-width="${R * 0.012}">${knurl}</g>
  <circle cx="${cx}" cy="${cy}" r="${R * 1.03}" fill="#070b16" stroke="url(#cuG)" stroke-width="${R * 0.014}"/>
  <circle cx="${cx}" cy="${cy}" r="${R * 0.95}" fill="none" stroke="#B87333" stroke-opacity=".5" stroke-width="${R * 0.006}" />
  <circle cx="${cx}" cy="${cy}" r="${R * 0.92}" fill="url(#glass${id})"/>
  <g clip-path="url(#bl${id})">${blades}
    <circle cx="${cx}" cy="${cy}" r="${rBl}" fill="none" stroke="#000" stroke-opacity=".55" stroke-width="${R * 0.12}" filter="url(#soft${id})"/>
  </g>
  <circle cx="${cx}" cy="${cy}" r="${rBl}" fill="none" stroke="#E8A66B" stroke-width="${R * 0.012}"/>
  <polygon points="${V.map((q) => q.map((v) => v.toFixed(1)).join(',')).join(' ')}" fill="url(#hole${id})"/>
  <path d="M${cx - R * 0.62},${cy - R * 0.28} A${R * 0.68},${R * 0.68} 0 0 1 ${cx - R * 0.2},${cy - R * 0.66}" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="${R * 0.035}" stroke-linecap="round"/>
  <circle cx="${cx - rOpen * 0.35}" cy="${cy - rOpen * 0.4}" r="${R * 0.05}" fill="#fff" opacity=".95" filter="url(#soft${id})"/>
  <circle cx="${cx - rOpen * 0.35}" cy="${cy - rOpen * 0.4}" r="${R * 0.022}" fill="#fff"/>
  <circle cx="${cx + R * 0.5}" cy="${cy + R * 0.42}" r="${R * 0.018}" fill="#fff" opacity=".5"/>`;
}

const COMMON_DEFS = `${DEFS}
  <linearGradient id="cuG" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="#E8A66B"/><stop offset=".5" stop-color="#B87333"/><stop offset="1" stop-color="#7A4520"/>
  </linearGradient>
  <radialGradient id="bg" cx="${C}" cy="${C}" r="1010" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#0d1a3d"/><stop offset=".45" stop-color="#060b1c"/><stop offset=".8" stop-color="#020308"/><stop offset="1" stop-color="#000"/>
  </radialGradient>
  <filter id="ringGlow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="9"/></filter>
  <filter id="padGlow" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="6"/></filter>`;

// توزيع الحروف على قوس بتداخل (overlap بالبكسل)
function placeArc(keys, r, center, s, top, overlap) {
  const widths = keys.map((k) => G[k].w * s);
  const len = widths.reduce((a, b) => a + b, 0) - (widths[0] + widths[widths.length - 1]) / 2 - overlap * (keys.length - 1);
  const span = (len / r) * (180 / Math.PI);
  let pos = 0; const out = [];
  keys.forEach((k, i) => {
    if (i > 0) pos += widths[i - 1] / 2 - overlap + widths[i] / 2;
    const deg = (pos / r) * (180 / Math.PI);
    const th = top ? center - span / 2 + deg : center + span / 2 - deg;
    const halfDeg = (widths[i] / 2 / r) * (180 / Math.PI);
    out.push({ k, th, halfDeg, x: C + r * Math.cos(rad(th)), y: C + r * Math.sin(rad(th)), rot: top ? th + 90 : th - 90 });
  });
  return { list: out, span };
}
const FRONT = new Set(['A_tripod', 'S_cable', 'M_clap', 'M_chip', 'H_slider', 'N_pen', 'A_arm']);
const P = (r, th) => [C + r * Math.cos(rad(th)), C + r * Math.sin(rad(th))];
const pt = (q) => `${q[0].toFixed(1)},${q[1].toFixed(1)}`;
const cablePipe = (d, w) => `<g fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path d="${d}" stroke="#1c0e04" stroke-width="${w + 3}" transform="translate(0,4)" opacity=".6"/>
  <path d="${d}" stroke="#5c3216" stroke-width="${w}"/>
  <path d="${d}" stroke="#B87333" stroke-width="${w * 0.72}"/>
  <path d="${d}" stroke="#E8A66B" stroke-width="${w * 0.36}" transform="translate(${-w * 0.08},${-w * 0.1})"/>
  <path d="${d}" stroke="#FBE3C4" stroke-width="${Math.max(w * 0.1, 1)}" stroke-opacity=".8" transform="translate(${-w * 0.14},${-w * 0.17})"/>
</g>`;
const pad = (q, r = 7, glow = false) => `${glow ? `<circle cx="${q[0].toFixed(1)}" cy="${q[1].toFixed(1)}" r="${r * 2.2}" fill="#FFC98F" opacity=".35" filter="url(#padGlow)"/>` : ''}<circle cx="${q[0].toFixed(1)}" cy="${q[1].toFixed(1)}" r="${r}" fill="#0A1633" stroke="#E8A66B" stroke-width="${r * 0.45}"/><circle cx="${q[0].toFixed(1)}" cy="${q[1].toFixed(1)}" r="${r * 0.3}" fill="${glow ? '#FFF3E4' : '#E8A66B'}"/>`;

function fullLogo() {
  const R_IN = 584, R_OUT = 912, R_TXT = 748, R_LENS = 430 * 1.16;
  const sT = 2.15, sB = 1.85, hT = 140 * sT, hB = 140 * sB;
  const top = placeArc(TOP, R_TXT, 270, sT, true, 4);
  const bot = placeArc(BOTTOM, R_TXT, 90, sB, false, -10);
  const tS = 270 - top.span / 2, tE = 270 + top.span / 2;
  const bS = 90 + bot.span / 2, bE = 90 - bot.span / 2; // bS يسار، bE يمين
  // ١. الكيبل اللي يربط الكل: يمشي على قاعدة الحروف، ويلف بين القوسين
  const rT = R_TXT - 0.36 * hT, rB = R_TXT + 0.36 * hB, mT = 4;
  const sm = (u) => u * u * (3 - 2 * u);
  const rAt = (th) => {
    th = ((th % 360) + 360) % 360;
    if (th >= tS - mT && th <= tE + mT) return rT;
    if (th <= bS + mT && th >= bE - mT) return rB;
    if (th > tE + mT || th < bE - mT) { // الفراغ اليمين
      const a = tE + mT, bb = 360 + bE - mT; const t = th < 90 ? th + 360 : th;
      return rT + (rB - rT) * sm((t - a) / (bb - a));
    }
    const a = bS + mT, bb = tS - mT; return rB + (rT - rB) * sm((th - a) / (bb - a)); // الفراغ اليسار
  };
  const cablePts = []; for (let t = 0; t <= 360; t += 1) cablePts.push(P(rAt(t), t));
  const cableD = 'M' + cablePts.map(pt).join(' L') + ' Z';
  // قطع قدام الحروف (تداخل الكيبل: مرة ورا ومرة قدام)
  const front = [];
  [...top.list, ...bot.list].forEach((L, i) => {
    if (FRONT.has(L.k)) {
      const pts = []; for (let t = L.th - L.halfDeg * 0.55; t <= L.th + L.halfDeg * 0.55; t += 0.5) pts.push(P(rAt(t), t));
      front.push(cablePipe('M' + pts.map(pt).join(' L'), 13));
    }
  });
  // ٢. شبكة الدوائر: من كل حرف للعدسة، وشريحة AI نقطة التقاء
  const traces = []; const pads = [];
  const all = [...top.list.map((l) => ({ ...l, h: hT })), ...bot.list.map((l) => ({ ...l, h: hB }))];
  all.forEach((L, i) => {
    const r0 = R_TXT - (top.list.includes(L) ? 0.42 : 0.3) * L.h;
    const sideways = (i % 2 ? 1 : -1) * 2.2;
    const legs = L.k === 'M_chip' ? [-5, -2.5, 0, 2.5, 5] : [0];
    legs.forEach((o) => {
      const th = L.th + o * 0.9;
      const a = P(r0, th), b = P(R_IN + 22, th), c = P(R_IN - 34, th + (L.k === 'M_chip' ? o * 0.6 : sideways)), d = P(R_LENS + 8, th + (L.k === 'M_chip' ? o * 0.6 : sideways));
      traces.push(`M${pt(a)} L${pt(b)} L${pt(c)} L${pt(d)}`);
      pads.push(pad(d, L.k === 'M_chip' ? 6 : 5.5, L.k === 'M_chip'));
      if (L.k !== 'M_chip') { pads.push(pad(b, 4.5)); pads.push(pad(a, 5)); }
    });
  });
  // خطوط من النجوم بعد
  const starR = (th) => rAt(th);
  const midR = (tE + 360 + bE) / 2, midL = (bS + tS) / 2;
  [midR, midL].forEach((th) => {
    const a = P(starR(th) - 40, th), d = P(R_LENS + 8, th);
    traces.push(`M${pt(a)} L${pt(d)}`); pads.push(pad(d, 6, true));
  });
  // حلقة دوائر حول العدسة
  const busR = R_LENS + 8;
  const draw = (list, s) => list.map((L, i) => `<g filter="url(#metal)">${glyph(L.k, L.x, L.y, L.rot, s)}</g>`);
  const topSvg = draw(top.list, sT), botSvg = draw(bot.list, sB);
  // ترتيب الرسم: الحروف بالترتيب، والقطع الأمامية للكيبل فوق الحروف الفردية
  let letterLayer = '';
  const seq = [...top.list.map((l, i) => ({ svg: topSvg[i] })), ...bot.list.map((l, i) => ({ svg: botSvg[i] }))];
  let fi = 0;
  const allL = [...top.list, ...bot.list];
  seq.forEach((o, i) => { letterLayer += o.svg; if (FRONT.has(allL[i].k)) letterLayer += front[fi++]; });
  const star = (th, sc) => { const q = P(rAt(th), th); return `<g filter="url(#metal)">${pad(q, 16, true)}${sparkle(q[0], q[1], sc)}</g>`; };
  return `<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048">
  <defs>${COMMON_DEFS}</defs>
  <circle cx="${C}" cy="${C}" r="1012" fill="url(#bg)"/>
  <circle cx="${C}" cy="${C}" r="${(R_IN + R_OUT) / 2}" fill="none" stroke="${NAVY}" stroke-width="${R_OUT - R_IN}"/>
  <circle cx="${C}" cy="${C}" r="${R_OUT}" fill="none" stroke="url(#cuG)" stroke-width="7"/>
  <circle cx="${C}" cy="${C}" r="${R_IN}" fill="none" stroke="url(#cuG)" stroke-width="7"/>
  <circle cx="${C}" cy="${C}" r="${R_OUT + 18}" fill="none" stroke="#B87333" stroke-opacity=".35" stroke-width="2"/>
  <circle cx="${C}" cy="${C}" r="992" fill="none" stroke="#FFD7AE" stroke-width="16" opacity=".55" filter="url(#ringGlow)"/>
  <circle cx="${C}" cy="${C}" r="992" fill="none" stroke="#FFF3E4" stroke-width="5"/>
  ${lens(C, C, 430, { id: 'F' })}
  <circle cx="${C}" cy="${C}" r="${busR}" fill="none" stroke="#E8A66B" stroke-width="3" stroke-dasharray="2 10" opacity=".8"/>
  <g fill="none" stroke="#1c0e04" stroke-width="7" stroke-linejoin="round" opacity=".7">${traces.map((d) => `<path d="${d}"/>`).join('')}</g>
  <g fill="none" stroke="#C98245" stroke-width="3.6" stroke-linejoin="round">${traces.map((d) => `<path d="${d}"/>`).join('')}</g>
  ${pads.join('')}
  ${cablePipe(cableD, 13)}
  ${letterLayer}
  ${star(midR, 1.15)}${star(midL, 1.15)}
</svg>`;
}

function profileLogo() {
  // 1024: JA كبار وعريضين، عدسة خفيفة جداً وراهم، وحلقات عريضة
  const s = 3.25, gapL = 22;
  const gJ = G.J_bold, gA = G.A_bold;
  const total = gJ.w * s + gA.w * s + gapL;
  const x0 = 512 - total / 2;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
  <defs>${COMMON_DEFS}
    <radialGradient id="bgp" cx="512" cy="512" r="512" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#13265a"/><stop offset=".7" stop-color="#0A1633"/><stop offset="1" stop-color="#050a18"/>
    </radialGradient>
    <filter id="ringGlowP" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="8"/></filter>
    <filter id="metalP" x="-10%" y="-10%" width="120%" height="125%">
      <feMorphology in="SourceAlpha" operator="dilate" radius="5" result="d"/>
      <feFlood flood-color="#120802"/><feComposite in2="d" operator="in" result="outline"/>
      <feOffset in="d" dx="0" dy="10" result="o"/><feGaussianBlur in="o" stdDeviation="8" result="b"/>
      <feFlood flood-color="#000" flood-opacity=".8"/><feComposite in2="b" operator="in" result="shadow"/>
      <feMerge><feMergeNode in="shadow"/><feMergeNode in="outline"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <circle cx="512" cy="512" r="510" fill="url(#bgp)"/>
  <g opacity=".16">${lens(512, 512, 330, { id: 'P' })}</g>
  <circle cx="512" cy="512" r="452" fill="none" stroke="url(#cuG)" stroke-width="26"/>
  <circle cx="512" cy="512" r="494" fill="none" stroke="#FFD7AE" stroke-width="20" opacity=".55" filter="url(#ringGlowP)"/>
  <circle cx="512" cy="512" r="494" fill="none" stroke="#FFF3E4" stroke-width="12"/>
  <g filter="url(#metalP)">
    ${glyph('J_bold', x0 + (gJ.w * s) / 2, 520, 0, s)}
    ${glyph('A_bold', x0 + gJ.w * s + gapL + (gA.w * s) / 2, 520, 0, s)}
  </g>
</svg>`;
}

function wideLogo() {
  const s = 2.4, ov = 16, wordGap = 130, padX = 70, h = 140 * s, top = 50, cy = top + 70 * s, H = Math.round(top + h + 110);
  let x = padX; const L = [];
  const place = (k) => { const w = G[k].w * s; L.push({ k, x: x + w / 2, w }); x += w - ov; };
  TOP.forEach(place);
  x += wordGap + ov;
  const starX = x - wordGap / 2 - ov / 2;
  BOTTOM.forEach(place);
  const W = Math.round(x + ov + padX);
  // الكيبل الموجي على قاعدة الحروف
  const base = cy + 0.36 * h, amp = 9;
  const yAt = (xx) => base + amp * Math.sin((xx - padX) / 95);
  const pts = []; for (let xx = padX - 30; xx <= W - padX + 30; xx += 4) pts.push([xx, yAt(xx)]);
  const cableD = 'M' + pts.map(pt).join(' L');
  const frontSeg = (Lt) => { const p = []; for (let xx = Lt.x - Lt.w * 0.28; xx <= Lt.x + Lt.w * 0.28; xx += 3) p.push([xx, yAt(xx)]); return cablePipe('M' + p.map(pt).join(' L'), 12); };
  // شبكة دوائر تحت الحروف تلتقي في شريحة AI
  const chip = L.find((l) => l.k === 'M_chip');
  const yb = cy + h / 2 + 34, yb2 = yb + 34;
  const traces = []; const pads = [];
  L.forEach((l, i) => {
    if (l === chip) return;
    const dir = l.x < chip.x ? 1 : -1;
    traces.push(`M${pt([l.x, cy + h / 2 - 20])} L${pt([l.x, yb])} L${pt([l.x + dir * 26, yb + 26])}`);
    pads.push(pad([l.x, yb], 5));
  });
  traces.push(`M${pt([L[0].x + 26, yb + 26])} L${pt([chip.x - 40, yb + 26])} L${pt([chip.x - 14, yb])} L${pt([chip.x - 14, cy + h / 2 - 16])}`);
  traces.push(`M${pt([L[L.length - 1].x - 26, yb + 26])} L${pt([chip.x + 40, yb + 26])} L${pt([chip.x + 14, yb])} L${pt([chip.x + 14, cy + h / 2 - 16])}`);
  traces.push(`M${pt([chip.x, cy + h / 2 - 16])} L${pt([chip.x, yb2 + 20])}`);
  pads.push(pad([chip.x, yb2 + 20], 9, true), pad([starX, yb + 26], 6, true));
  let layer = '';
  L.forEach((l, i) => { layer += `<g filter="url(#metal)">${glyph(l.k, l.x, cy, 0, s)}</g>`; if (FRONT.has(l.k)) layer += frontSeg(l); });
  return { W, H, svg: `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs>${COMMON_DEFS}</defs>
  <g fill="none" stroke="#1c0e04" stroke-width="7" stroke-linejoin="round" opacity=".6">${traces.map((d) => `<path d="${d}"/>`).join('')}</g>
  <g fill="none" stroke="#C98245" stroke-width="3.6" stroke-linejoin="round">${traces.map((d) => `<path d="${d}"/>`).join('')}</g>
  ${pads.join('')}
  ${cablePipe(cableD, 12)}
  ${pad([padX - 30, yAt(padX - 30)], 11, true)}${pad([W - padX + 30, yAt(W - padX + 30)], 11, true)}
  ${layer}
  <g filter="url(#metal)">${sparkle(starX, cy - 10, 1.2)}</g>
</svg>` };
}

function glyphSheet() {
  const keys = [...TOP, ...BOTTOM];
  const s = 1.6; let x = 30, y = 30; const parts = [];
  keys.forEach((k, i) => { const w = G[k].w * s; if (x + w > 1580) { x = 30; y += 260; } parts.push(glyph(k, x + w / 2, y + 112, 0, s)); x += w + 40; });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="${y + 260}" viewBox="0 0 1600 ${y + 260}"><defs>${COMMON_DEFS}</defs>
  <rect width="100%" height="100%" fill="${NAVY}"/><g filter="url(#metal)">${parts.join('')}</g></svg>`;
}

const page = (svg, bg = 'transparent') => `<!doctype html><html><head><style>html,body{margin:0;background:${bg}}svg{display:block}</style></head><body>${svg}</body></html>`;

async function shot(browser, html, file, w, h, transparent = true) {
  const p = await browser.newPage({ viewport: { width: w, height: h } });
  await p.setContent(html);
  await p.screenshot({ path: file, omitBackground: transparent, clip: { x: 0, y: 0, width: w, height: h } });
  await p.close();
}

(async () => {
  const b = await chromium.launch();
  const only = process.argv[2];
  const SRC = __dirname;
  if (!only || only === 'sheet') await shot(b, page(glyphSheet()), path.join(SRC, 'sheet.png'), 1600, 560, false);
  if (!only || only === 'full') {
    const svg = fullLogo();
    fs.writeFileSync(path.join(SRC, 'logo-full.svg'), svg);
    await shot(b, page(svg), path.join(OUT, 'logo-full.png'), 2048, 2048, true);
    await shot(b, page(svg, '#000'), path.join(OUT, 'logo-full-black.png'), 2048, 2048, false);
  }
  if (!only || only === 'profile') {
    const svg = profileLogo();
    fs.writeFileSync(path.join(SRC, 'logo-profile.svg'), svg);
    await shot(b, page(svg), path.join(OUT, 'logo-profile.png'), 1024, 1024, true);
  }
  if (!only || only === 'wide') {
    const { W, H, svg } = wideLogo();
    fs.writeFileSync(path.join(SRC, 'logo-wide.svg'), svg);
    await shot(b, page(svg), path.join(OUT, 'logo-wide.png'), W, H, true);
  }
  if (!only || only === 'letters') {
    const keys = [...TOP, ...BOTTOM];
    const cw = 480, ch = 560, s = 2.7;
    const cells = keys.map((k, i) => {
      const cx = (i % 5) * cw, cy = Math.floor(i / 5) * ch;
      return `<rect x="${cx + 14}" y="${cy + 14}" width="${cw - 28}" height="${ch - 28}" rx="28" fill="${NAVY}" stroke="#B87333" stroke-opacity=".5" stroke-width="2"/>
        <g filter="url(#metal)">${glyph(k, cx + cw / 2, cy + 250, 0, s)}</g>
        <text x="${cx + cw / 2}" y="${cy + ch - 46}" text-anchor="middle" font-family="B" font-size="34" font-weight="700" fill="#E8A66B">${NAMES[k]}</text>`;
    }).join('');
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="2400" height="1680" viewBox="0 0 2400 1680"><defs>${COMMON_DEFS}</defs>${cells}</svg>`;
    const html = `<!doctype html><html><head><style>@font-face{font-family:B;src:url(../../../kookh-roza-crayon-reel/fonts/BalooBhaijaan2.ttf)}html,body{margin:0;background:#03050c}svg{display:block}</style></head><body>${svg}</body></html>`;
    fs.writeFileSync(path.join(SRC, 'letters.html'), html);
    const p = await b.newPage({ viewport: { width: 2400, height: 1680 } });
    await p.goto('file://' + path.join(SRC, 'letters.html'));
    await p.waitForTimeout(400);
    await p.screenshot({ path: path.join(OUT, 'letters-sheet.jpg'), type: 'jpeg', quality: 92 });
    await p.close();
  }
  if (!only || only === 'preview') {
    const zoom = ['J_boom', 'S_film', 'M_clap', 'A_nib'];
    const s = 3; let x = 40; const parts = [];
    zoom.forEach((k) => { const w = G[k].w * s; parts.push(glyph(k, x + w / 2, 260, 0, s)); x += w + 80; });
    const zsvg = `<svg xmlns="http://www.w3.org/2000/svg" width="${x}" height="520" viewBox="0 0 ${x} 520"><defs>${COMMON_DEFS}</defs><rect width="100%" height="100%" rx="30" fill="${NAVY}"/><g filter="url(#metal)">${parts.join('')}</g></svg>`;
    const html = `<!doctype html><html><head><style>
      @font-face{font-family:B;src:url(../../../kookh-roza-crayon-reel/fonts/BalooBhaijaan2.ttf)}
      body{margin:0;width:2400px;height:1680px;background:radial-gradient(circle at 50% 30%,#111f45,#03050c 70%);font-family:B;color:#E8A66B;overflow:hidden}
      .row{display:flex;align-items:center;justify-content:center;gap:60px}
      .lab{font-size:30px;text-align:center;margin-top:6px;color:#c9a07a}
      .small{display:flex;flex-direction:column;gap:22px;align-items:center}
    </style></head><body>
      <div class="row" style="padding-top:40px">
        <div><img src="../logo-full.png" width="760"><div class="lab">logo-full</div></div>
        <div><img src="../logo-profile.png" width="560"><div class="lab">logo-profile</div></div>
        <div class="small"><img src="../logo-profile.png" width="64"><img src="../logo-profile.png" width="48"><img src="../logo-profile.png" width="40"><div class="lab">64 / 48 / 40</div></div>
        <div class="small"><img src="../logo-full.png" width="160"><img src="../logo-full.png" width="96"><div class="lab">160 / 96</div></div>
      </div>
      <div class="row" style="margin-top:20px"><div><img src="../logo-wide.png" width="2200"><div class="lab">logo-wide</div></div></div>
      <div class="row" style="margin-top:20px"><div>${zsvg.replace(/width="(\d+)" height="520"/, (m, w) => `width="${Math.round(w * 0.72)}" height="374"`)}<div class="lab">تكبير: J مايك بوم · S شريط فلم · M كلاكيت · A سن قلم</div></div></div>
    </body></html>`;
    fs.writeFileSync(path.join(SRC, 'preview.html'), html);
    const p = await b.newPage({ viewport: { width: 2400, height: 1680 } });
    await p.goto('file://' + path.join(SRC, 'preview.html'));
    await p.waitForTimeout(500);
    await p.screenshot({ path: path.join(OUT, 'preview.jpg'), type: 'jpeg', quality: 90 });
    await p.close();
  }
  await b.close();
})();
