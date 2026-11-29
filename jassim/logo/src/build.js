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
  <filter id="ringGlow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="9"/></filter>`;

function fullLogo() {
  const R_IN = 584, R_OUT = 912, R_TXT = 750;
  const top = arc(TOP, R_TXT, 112, 270, 1.8, true);
  const bot = arc(BOTTOM, R_TXT, 152, 90, 1.56, false);
  // النجوم في نص الفراغ بين القوسين
  const sx = (a) => C + R_TXT * Math.cos(rad(a)), sy = (a) => C + R_TXT * Math.sin(rad(a));
  const rightGap = 360, leftGap = 180;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048">
  <defs>${COMMON_DEFS}</defs>
  <circle cx="${C}" cy="${C}" r="1012" fill="url(#bg)"/>
  <circle cx="${C}" cy="${C}" r="${(R_IN + R_OUT) / 2}" fill="none" stroke="${NAVY}" stroke-width="${R_OUT - R_IN}"/>
  <circle cx="${C}" cy="${C}" r="${R_OUT}" fill="none" stroke="url(#cuG)" stroke-width="7"/>
  <circle cx="${C}" cy="${C}" r="${R_IN}" fill="none" stroke="url(#cuG)" stroke-width="7"/>
  <circle cx="${C}" cy="${C}" r="${R_OUT + 18}" fill="none" stroke="#B87333" stroke-opacity=".35" stroke-width="2"/>
  <circle cx="${C}" cy="${C}" r="${R_IN - 18}" fill="none" stroke="#B87333" stroke-opacity=".35" stroke-width="2"/>
  <!-- رينق لايت -->
  <circle cx="${C}" cy="${C}" r="992" fill="none" stroke="#FFD7AE" stroke-width="16" opacity=".55" filter="url(#ringGlow)"/>
  <circle cx="${C}" cy="${C}" r="992" fill="none" stroke="#FFF3E4" stroke-width="5"/>
  ${lens(C, C, 430, { id: 'F' })}
  <g filter="url(#metal)">
    ${top.svg}
    ${bot.svg}
  </g>
  <g filter="url(#metal)">
    ${sparkle(sx(rightGap), sy(rightGap), 1.35)}
    ${sparkle(sx(leftGap), sy(leftGap), 1.35)}
  </g>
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
  const s = 2.4, gap = 26, wordGap = 150, padX = 60, H = 140 * s + 120;
  let x = padX; const parts = [];
  const place = (k) => { const w = G[k].w * s; parts.push(glyph(k, x + w / 2, H / 2, 0, s)); x += w + gap; };
  TOP.forEach(place);
  x += wordGap - gap;
  const starX = x - wordGap / 2;
  BOTTOM.forEach(place);
  const W = Math.round(x - gap + padX);
  return { W, H, svg: `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs>${COMMON_DEFS}</defs>
  <g filter="url(#metal)">${parts.join('')}${sparkle(starX, H / 2, 1.1)}</g>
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
