// حروف لوقو جاسم المهنا (النسخة الثانية): الأداة هي الحرف.
// كل حرف رسمة أداة نحاسية ثري دي، والسلويت حقها يطلع الحرف. الإحداثيات المحلية: ارتفاع 140.
const NAVY = '#0A1633';
const DK = '#4a2810', D2 = '#5c3216', BASE = '#B87333', MID = '#C98245', LT = '#E8A66B', HI = '#FBE3C4';
const f = (n) => +n.toFixed(2);

// أنبوب معدني ثري دي على أي مسار (إضاءة من فوق يسار)
const pipe = (d, w, o = {}) => {
  const k = o.dark ? 0.72 : 1;
  const cap = o.cap || 'round';
  const a = `fill="none" stroke-linecap="${cap}" stroke-linejoin="round"`;
  return `<g opacity="${o.op || 1}">
  <path d="${d}" ${a} stroke="${D2}" stroke-width="${w}"/>
  <path d="${d}" ${a} stroke="${k < 1 ? '#8a4f22' : BASE}" stroke-width="${f(w * 0.74)}"/>
  <path d="${d}" ${a} stroke="${k < 1 ? '#A8652C' : MID}" stroke-width="${f(w * 0.42)}" transform="translate(${f(-w * 0.1)},${f(-w * 0.1)})"/>
  <path d="${d}" ${a} stroke="${HI}" stroke-opacity="${k < 1 ? 0.45 : 0.85}" stroke-width="${f(Math.max(w * 0.13, 0.8))}" transform="translate(${f(-w * 0.19)},${f(-w * 0.19)})"/>
</g>`;
};
// لوح معدني بسماكة (بروز) وحافة لامعة
const plate = (d, o = {}) => `<g>
  <path d="${d}" fill="${DK}" transform="translate(${o.dx ?? 2.4},${o.dy ?? 3.2})"/>
  <path d="${d}" fill="url(#${o.fill || 'plate'})"/>
  <path d="${d}" fill="none" stroke="${HI}" stroke-opacity=".55" stroke-width="1.1" stroke-linejoin="round"/>
</g>`;
// برغي
const screw = (x, y, r, a = 35) => `<g>
  <circle cx="${x}" cy="${y}" r="${r}" fill="url(#dome)" stroke="${DK}" stroke-width="${f(r * 0.18)}"/>
  <line x1="${f(x - r * 0.62 * Math.cos(a * Math.PI / 180))}" y1="${f(y - r * 0.62 * Math.sin(a * Math.PI / 180))}" x2="${f(x + r * 0.62 * Math.cos(a * Math.PI / 180))}" y2="${f(y + r * 0.62 * Math.sin(a * Math.PI / 180))}" stroke="${DK}" stroke-width="${f(r * 0.28)}" stroke-linecap="round"/>
</g>`;
// قبة / مفصل دائري
const knob = (x, y, r, o = {}) => `<g>
  <circle cx="${x + r * 0.12}" cy="${y + r * 0.18}" r="${r}" fill="${DK}"/>
  <circle cx="${x}" cy="${y}" r="${r}" fill="url(#dome)"/>
  ${o.ring ? `<circle cx="${x}" cy="${y}" r="${f(r * 0.62)}" fill="none" stroke="${DK}" stroke-width="${f(r * 0.12)}" stroke-opacity=".7"/>` : ''}
  ${o.hole ? `<circle cx="${x}" cy="${y}" r="${f(r * 0.34)}" fill="${NAVY}" stroke="${DK}" stroke-width="${f(r * 0.08)}"/>` : ''}
  <ellipse cx="${f(x - r * 0.35)}" cy="${f(y - r * 0.4)}" rx="${f(r * 0.32)}" ry="${f(r * 0.2)}" fill="#fff" opacity=".55" transform="rotate(-35 ${f(x - r * 0.35)} ${f(y - r * 0.4)})"/>
</g>`;
// أسطوانة واقفة (مستطيل بتدرج أفقي)
const cylV = (x, y, w, h, rx = 2, fill = 'cylH') => `<rect x="${x + 1.5}" y="${y + 2}" width="${w}" height="${h}" rx="${rx}" fill="${DK}"/><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="url(#${fill})"/>`;
// أسطوانة نايمة
const cylHz = (x, y, w, h, rx = 2, fill = 'cylVg') => `<rect x="${x + 1.5}" y="${y + 2}" width="${w}" height="${h}" rx="${rx}" fill="${DK}"/><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="url(#${fill})"/>`;
// قضيب بين نقطتين بإطار دوار (للأشياء المخططة والمستطيلة)
const bar = (x1, y1, x2, y2, w, inner) => {
  const L = Math.hypot(x2 - x1, y2 - y1), ang = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI;
  return `<g transform="translate(${f(x1)},${f(y1)}) rotate(${f(ang)})">${inner(f(L), w)}</g>`;
};
// شبك
const mesh = (id, clip, x0, y0, x1, y1, step, sw, col = DK) => `<clipPath id="${id}">${clip}</clipPath>
  <g clip-path="url(#${id})" stroke="${col}" stroke-width="${sw}" opacity=".85">
  ${(() => { let s = ''; for (let t = -(y1 - y0); t < x1 - x0 + (y1 - y0); t += step) { s += `<line x1="${f(x0 + t)}" y1="${y0}" x2="${f(x0 + t + (y1 - y0))}" y2="${y1}"/><line x1="${f(x0 + t)}" y1="${y1}" x2="${f(x0 + t + (y1 - y0))}" y2="${y0}"/>`; } return s; })()}
  </g>`;
// فرو المايك المنفوش (dead cat)
const fur = (cx, cy, rx, ry, rot, seed = 3) => {
  let s = seed; const rnd = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  const N = 70; let d = '';
  for (let i = 0; i <= N; i++) {
    const t = (i / N) * Math.PI * 2; const sp = i % 2 ? 1 + 0.16 + rnd() * 0.12 : 1 - 0.02;
    const x = Math.cos(t) * rx * sp, y = Math.sin(t) * ry * sp;
    d += `${i ? 'L' : 'M'}${f(x)},${f(y)} `;
  }
  let hairs = '';
  for (let i = 0; i < 46; i++) {
    const t = rnd() * Math.PI * 2, r = 0.25 + rnd() * 0.65;
    const x = Math.cos(t) * rx * r, y = Math.sin(t) * ry * r;
    const a = t + (rnd() - 0.5) * 0.8, l = 3 + rnd() * 4;
    hairs += `<line x1="${f(x)}" y1="${f(y)}" x2="${f(x + Math.cos(a) * l)}" y2="${f(y + Math.sin(a) * l)}" stroke="${rnd() > 0.45 ? LT : D2}" stroke-width="1" stroke-linecap="round" opacity=".8"/>`;
  }
  return `<g transform="translate(${cx},${cy}) rotate(${rot})">
    <path d="${d}Z" fill="${DK}" transform="translate(1.6,2.4)"/>
    <path d="${d}Z" fill="url(#furG)"/>${hairs}
  </g>`;
};
// شريط LED
const led = (x1, y1, x2, y2, w) => bar(x1, y1, x2, y2, w, (L, w) => `
  <rect x="2" y="${-w / 2 - 5}" width="${L - 4}" height="${w + 10}" rx="${w / 2 + 5}" fill="#FFC27A" opacity=".55" filter="url(#ledGlow)"/>
  <rect x="0" y="${-w / 2 + 1.5}" width="${L}" height="${w}" rx="${w / 2}" fill="${DK}"/>
  <rect x="0" y="${-w / 2}" width="${L}" height="${w}" rx="${w / 2}" fill="url(#ledBody)"/>
  <rect x="9" y="${-w * 0.18}" width="${L - 18}" height="${w * 0.36}" rx="${w * 0.18}" fill="#fff" opacity=".95"/>
  <rect x="-1" y="${-w / 2 - 1}" width="11" height="${w + 2}" rx="4" fill="url(#cylVg)" stroke="${DK}" stroke-width=".8"/>
  <rect x="${L - 10}" y="${-w / 2 - 1}" width="11" height="${w + 2}" rx="4" fill="url(#cylVg)" stroke="${DK}" stroke-width=".8"/>
  <circle cx="${L - 4.5}" cy="0" r="1.6" fill="${NAVY}"/><circle cx="4.5" cy="0" r="1.6" fill="#FF7A1A"/>
`);
// عصا كلاكيت مخططة
const clapStick = (x1, y1, x2, y2, w) => bar(x1, y1, x2, y2, w, (L, w) => `
  <rect x="1" y="${-w / 2 + 2.4}" width="${L}" height="${w}" rx="2.5" fill="${DK}"/>
  <rect x="0" y="${-w / 2}" width="${L}" height="${w}" rx="2.5" fill="url(#clapStripe)"/>
  <rect x="0" y="${-w / 2}" width="${L}" height="${w}" rx="2.5" fill="url(#shineV)"/>
  <rect x="0" y="${-w / 2}" width="${L}" height="${w}" rx="2.5" fill="none" stroke="${D2}" stroke-width="1.2"/>
`);

const G = {};

// J: مايك بوم كامل: مسكة، عصا تلسكوبية، خطاف، ومايك بفرو منفوش
G.J_boom = { w: 96, svg: `
  ${pipe('M64,58 V94 Q64,124 40,126 Q30,127 26,122', 11)}
  ${pipe('M64,20 V60', 15)}
  ${cylV(54, 54, 20, 10, 3)}${screw(78, 59, 3.4)}
  ${cylV(53, 0, 22, 26, 5, 'rubber')}
  <g stroke="#2a1608" stroke-width="1.4">${[5, 10, 15, 20].map((y) => `<line x1="55" y1="${y}" x2="73" y2="${y}"/>`).join('')}</g>
  ${cylV(52, 24, 24, 6, 2)}
  <path d="M75,12 C88,14 90,30 84,44" fill="none" stroke="${D2}" stroke-width="3" stroke-linecap="round"/>
  <ellipse cx="29" cy="117" rx="10" ry="5" fill="none" stroke="${LT}" stroke-width="2.6" transform="rotate(-25 29 117)"/>
  ${fur(20, 92, 15, 29, 14, 7)}
  <ellipse cx="22" cy="119" rx="7" ry="4" fill="none" stroke="${HI}" stroke-width="1.8" opacity=".8" transform="rotate(-25 22 119)"/>
`};

// A: ترايبود ثلاث أرجل وفوقه كاميرا
G.A_tripod = { w: 116, svg: `
  ${pipe('M58,50 V120', 8, { dark: true })}
  ${pipe('M53,50 L32,96', 12)}${pipe('M32,96 L15,132', 8.5)}
  ${pipe('M63,50 L84,96', 12)}${pipe('M84,96 L101,132', 8.5)}
  ${pipe('M34,92 H82', 5.5)}
  ${knob(58, 92, 5.5)}
  <g transform="translate(32,96) rotate(-65)"><rect x="-6" y="-8" width="12" height="16" rx="2.5" fill="url(#rubber)" stroke="#20100a" stroke-width=".8"/></g>
  <g transform="translate(84,96) rotate(65)"><rect x="-6" y="-8" width="12" height="16" rx="2.5" fill="url(#rubber)" stroke="#20100a" stroke-width=".8"/></g>
  <ellipse cx="14" cy="135" rx="9" ry="4.5" fill="url(#rubber)"/><ellipse cx="102" cy="135" rx="9" ry="4.5" fill="url(#rubber)"/>
  <ellipse cx="58" cy="122" rx="6" ry="3.2" fill="url(#rubber)" opacity=".85"/>
  ${cylV(47, 36, 22, 14, 3)}
  ${pipe('M68,44 L100,58', 5)}
  <g transform="translate(96,56) rotate(24)"><rect x="0" y="-4" width="14" height="8" rx="4" fill="url(#rubber)"/></g>
  ${plate('M28,8 H88 Q92,8 92,12 V34 Q92,38 88,38 H28 Q24,38 24,34 V12 Q24,8 28,8 Z')}
  ${plate('M38,8 L42,1 H58 L62,8 Z', { dx: 1, dy: 1.5 })}
  ${cylHz(70, 3, 12, 5, 2)}
  <circle cx="58" cy="23" r="12.5" fill="${DK}"/>
  <circle cx="58" cy="23" r="11.5" fill="url(#dome)"/>
  <circle cx="58" cy="23" r="8" fill="url(#glassG)"/>
  <circle cx="55" cy="20" r="2.2" fill="#fff" opacity=".9"/>
  <circle cx="30" cy="14" r="2.4" fill="#FF7A1A"/>
  ${screw(84, 30, 2.6)}
`};

// S: شريط فلم ملفوف على بكرة
const FILM = 'M92,26 C86,10 70,5 52,5 C30,5 19,21 19,38 C19,56 34,66 52,70 C70,74 85,84 85,102 C85,121 71,135 52,135 C34,135 20,129 12,117';
G.S_film = { w: 106, svg: `
  <circle cx="51" cy="38" r="17" fill="${DK}" transform="translate(1.5,2.5)"/>
  <circle cx="51" cy="38" r="17" fill="url(#plate)"/>
  ${[0, 72, 144, 216, 288].map((a) => `<circle cx="${f(51 + 9.5 * Math.cos((a - 90) * Math.PI / 180))}" cy="${f(38 + 9.5 * Math.sin((a - 90) * Math.PI / 180))}" r="4.2" fill="${NAVY}" stroke="${DK}" stroke-width=".8"/>`).join('')}
  <circle cx="51" cy="38" r="17" fill="none" stroke="${HI}" stroke-opacity=".6" stroke-width="1.2"/>
  ${knob(51, 38, 4.2)}
  <path d="${FILM}" fill="none" stroke="${D2}" stroke-width="25" transform="translate(1.5,2.5)"/>
  <path d="${FILM}" fill="none" stroke="url(#filmEdge)" stroke-width="24"/>
  <path d="${FILM}" fill="none" stroke="${NAVY}" stroke-width="18" stroke-dasharray="3.4 4"/>
  <path d="${FILM}" fill="none" stroke="#F3C08A" stroke-width="10.5"/>
  <path d="${FILM}" fill="none" stroke="${D2}" stroke-width="10.5" stroke-dasharray="1.6 13"/>
  <path d="${FILM}" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2.4" stroke-dasharray="6 9.2" stroke-dashoffset="-3"/>
`};

// S: كيبل مايك بقابس XLR في كل طرف
const CAB = 'M70,22 H54 C28,22 19,32 19,46 C19,62 34,68 54,72 C76,76 88,86 88,102 C88,119 76,124 54,124 H38';
G.S_cable = { w: 112, svg: `
  ${pipe(CAB, 13)}
  <path d="M68,15 L80,13 V31 L68,29 Z" fill="url(#rubber)"/>
  ${cylHz(78, 10, 26, 24, 4)}
  <g stroke="${D2}" stroke-width="1.2">${[84, 88, 92].map((x) => `<line x1="${x}" y1="12" x2="${x}" y2="32"/>`).join('')}</g>
  ${cylHz(102, 13, 5, 18, 1.5)}
  <g stroke="${LT}" stroke-width="2" stroke-linecap="round"><line x1="107" y1="17" x2="112" y2="17"/><line x1="107" y1="22" x2="112" y2="22"/><line x1="107" y1="27" x2="112" y2="27"/></g>
  <path d="M40,117 L28,115 V133 L40,131 Z" fill="url(#rubber)"/>
  ${cylHz(1, 112, 28, 24, 4)}
  <g stroke="${D2}" stroke-width="1.2">${[16, 20, 24].map((x) => `<line x1="${x}" y1="114" x2="${x}" y2="134"/>`).join('')}</g>
  <rect x="5" y="110" width="8" height="4" rx="1.5" fill="${LT}" stroke="${DK}" stroke-width=".7"/>
  <rect x="-1" y="116" width="4" height="16" rx="1" fill="${DK}"/>
`};

// I: مايك يد (رأس شبك كروي ومسكة)
G.I_mic = { w: 60, svg: `
  <path d="M9,60 H51 L41,128 H19 Z" fill="${DK}" transform="translate(1.6,2.4)"/>
  <path d="M9,60 H51 L41,128 H19 Z" fill="url(#cylH)"/>
  <path d="M15,62 L22,126" stroke="${HI}" stroke-opacity=".55" stroke-width="2.4" stroke-linecap="round"/>
  <rect x="24" y="78" width="12" height="16" rx="2" fill="url(#plate)" stroke="${DK}" stroke-width=".8"/>
  <rect x="27" y="82" width="6" height="8" rx="1" fill="${NAVY}"/>
  ${cylV(17, 126, 26, 10, 3)}
  <g stroke="${D2}" stroke-width="1"><line x1="19" y1="130" x2="41" y2="130"/><line x1="19" y1="133" x2="41" y2="133"/></g>
  ${cylV(8, 52, 44, 10, 3)}
  <circle cx="31.5" cy="30" r="26" fill="${DK}"/>
  <circle cx="30" cy="28" r="26" fill="url(#dome)"/>
  ${mesh('micMesh', '<circle cx="30" cy="28" r="25"/>', 0, 0, 60, 56, 5, 1.3)}
  <circle cx="30" cy="28" r="26" fill="url(#sphereShade)"/>
  <path d="M5,30 H55" stroke="${MID}" stroke-width="3"/>
  <path d="M5,30 H55" stroke="${HI}" stroke-width="1" opacity=".7" transform="translate(0,-1)"/>
  <ellipse cx="20" cy="15" rx="8" ry="4.5" fill="#fff" opacity=".55" transform="rotate(-35 20 15)"/>
`};

// M: كلاكيت (عصي مخططة ومفاصل)
G.M_clap = { w: 128, svg: `
  ${clapStick(15, 136, 15, 6, 22)}
  ${clapStick(113, 136, 113, 6, 22)}
  ${clapStick(17, 12, 64, 86, 19)}
  ${clapStick(64, 86, 111, 12, 19)}
  ${screw(15, 12, 6.5, 20)}${screw(113, 12, 6.5, 160)}${screw(64, 84, 6.5, 80)}
  ${cylV(5, 126, 20, 10, 2)}${cylV(103, 126, 20, 10, 2)}
`};

// A: فرجار
G.A_compass = { w: 116, svg: `
  <path d="M50,24 L61,28 L22,122 L14,119 Z" fill="${DK}" transform="translate(1.6,2.4)"/>
  <path d="M50,24 L61,28 L22,122 L14,119 Z" fill="url(#cylH)"/>
  <path d="M66,24 L55,28 L92,114 L101,111 Z" fill="${DK}" transform="translate(1.6,2.4)"/>
  <path d="M66,24 L55,28 L92,114 L101,111 Z" fill="url(#cylH)"/>
  <path d="M17,121 L12,139" stroke="#e9d7c2" stroke-width="2.4" stroke-linecap="round"/>
  <path d="M17,121 L13,134" stroke="#fff" stroke-width=".8" opacity=".7"/>
  <g transform="translate(97,112) rotate(-23)">
    <rect x="-7" y="-6" width="14" height="12" rx="2" fill="url(#cylH)" stroke="${DK}" stroke-width=".8"/>
    ${screw(9, 0, 3, 60)}
    <path d="M-4.5,6 H4.5 L3,18 H-3 Z" fill="#D9A877"/>
    <path d="M-3,18 H3 L0,26 Z" fill="#3a2a20"/>
  </g>
  ${pipe('M28,94 Q58,112 88,94', 6)}
  <g transform="translate(58,103)">
    <rect x="-7" y="-6" width="14" height="12" rx="3" fill="url(#cylH)" stroke="${DK}" stroke-width=".8"/>
    <g stroke="${D2}" stroke-width=".9">${[-4, -1.5, 1, 3.5].map((x) => `<line x1="${x}" y1="-5" x2="${x}" y2="5"/>`).join('')}</g>
  </g>
  ${cylV(51, -4, 14, 16, 4)}
  <g stroke="${D2}" stroke-width=".9">${[52.5, 55, 57.5, 60, 62.5].map((x) => `<line x1="${x}" y1="-2" x2="${x}" y2="10"/>`).join('')}</g>
  ${knob(58, 22, 13, { ring: true })}
  ${screw(58, 22, 4.6, 45)}
`};

// L: زاوية نجارة: مسطرة بشرطات ومسكة ببراشيم
G.L_ruler = { w: 92, svg: `
  ${plate('M8,2 H30 V114 H8 Z', { fill: 'plateLight' })}
  <g stroke="${DK}" stroke-linecap="round">
    ${[...Array(21)].map((_, i) => { const y = 6 + i * 5.2; const l = i % 5 === 0 ? 12 : i % 1 === 0 && i % 5 === 2 ? 6 : 6; return `<line x1="30" y1="${f(y)}" x2="${30 - (i % 5 === 0 ? 11 : 5.5)}" y2="${f(y)}" stroke-width="${i % 5 === 0 ? 1.4 : 0.9}"/>`; }).join('')}
  </g>
  <g fill="${D2}" font-family="Arial, sans-serif" font-size="5.5" font-weight="700">${[1, 2, 3, 4].map((n, i) => `<text x="11" y="${f(6 + (i + 1) * 26 - 7 + 2)}">${n}</text>`).join('')}</g>
  ${plate('M6,104 H88 Q92,104 92,108 V134 Q92,138 88,138 H6 Q2,138 2,134 V108 Q2,104 6,104 Z', { fill: 'wood' })}
  <path d="M6,108 H88" stroke="${HI}" stroke-opacity=".5" stroke-width="1.2"/>
  ${screw(20, 121, 4.2, 30)}${screw(47, 121, 4.2, 70)}${screw(74, 121, 4.2, 120)}
  <circle cx="19" cy="14" r="3.2" fill="${NAVY}" stroke="${DK}" stroke-width=".8"/>
`};

// M: شريحة AI: بكج نحاسي بأرجل، ومسارات كهربا، وفي النص شريحة مكتوب عليها AI
const MCHIP = 'M10,136 V6 H36 L64,50 L92,6 H118 V136 H94 V60 L72,100 H56 L34,60 V136 Z';
G.M_chip = { w: 128, svg: `
  ${[16, 34, 52, 70, 88, 106, 124].map((y) => `<rect x="1" y="${y - 3}" width="10" height="6" rx="1" fill="url(#cylVg)" stroke="${DK}" stroke-width=".7"/><rect x="117" y="${y - 3}" width="10" height="6" rx="1" fill="url(#cylVg)" stroke="${DK}" stroke-width=".7"/>`).join('')}
  ${plate(MCHIP)}
  <g fill="none" stroke="${D2}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
    <path d="M18,128 V24 H26 L46,56"/><path d="M26,128 V74 L40,74"/><path d="M110,128 V24 H102 L82,56"/><path d="M102,128 V74 L88,74"/>
    <path d="M64,58 V64"/><path d="M44,76 L54,76"/><path d="M84,76 L74,76"/>
  </g>
  ${[[18, 128], [26, 128], [110, 128], [102, 128], [26, 24], [102, 24], [40, 74], [88, 74], [46, 56], [82, 56]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="2.6" fill="${HI}" stroke="${D2}" stroke-width="1"/>`).join('')}
  <rect x="51.5" y="65.5" width="25" height="25" rx="3" fill="${DK}"/>
  <rect x="50" y="64" width="25" height="25" rx="3" fill="url(#dieG)" stroke="${LT}" stroke-width="1.2"/>
  <text x="62.5" y="82" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="12" fill="${LT}">AI</text>
  <path d="M71,67 l.8,2.2 2.2,.8 -2.2,.8 -.8,2.2 -.8,-2.2 -2.2,-.8 2.2,-.8 Z" fill="${HI}"/>
`};

// U: جيمبل: ذراع U وموتور فوق كل طرف ومسكة
G.U_gimbal = { w: 118, svg: `
  ${cylV(50, 124, 18, 16, 4, 'rubber')}
  <circle cx="59" cy="131" r="2.2" fill="#FF7A1A"/>
  ${pipe('M22,46 V92 A37,37 0 0 0 96,92 V46', 15)}
  ${pipe('M22,50 V92 A37,37 0 0 0 96,92 V50', 3, { op: 0.6, dark: true })}
  ${[22, 96].map((x) => `
    <circle cx="${x + 2}" cy="${27}" r="19" fill="${DK}"/>
    <circle cx="${x}" cy="24" r="19" fill="url(#plate)"/>
    <circle cx="${x}" cy="24" r="19" fill="none" stroke="${HI}" stroke-opacity=".6" stroke-width="1.2"/>
    <circle cx="${x}" cy="24" r="13" fill="none" stroke="${D2}" stroke-width="1.6"/>
    ${[0, 60, 120, 180, 240, 300].map((a) => `<circle cx="${f(x + 15.8 * Math.cos(a * Math.PI / 180))}" cy="${f(24 + 15.8 * Math.sin(a * Math.PI / 180))}" r="1.5" fill="${DK}"/>`).join('')}
    ${knob(x, 24, 7.5, { ring: true })}
  `).join('')}
`};

// H: سلايدر كاميرا: لوحين بأرجل، سكتين، وعربة عليها راس كاميرا
G.H_slider = { w: 120, svg: `
  ${pipe('M19,108 L13,132', 6)}${pipe('M101,108 L107,132', 6)}
  <ellipse cx="12" cy="135" rx="8" ry="4" fill="url(#rubber)"/><ellipse cx="108" cy="135" rx="8" ry="4" fill="url(#rubber)"/>
  ${pipe('M30,62 H90', 7)}${pipe('M30,82 H90', 7)}
  ${plate('M8,22 H30 V112 H8 Z')}${plate('M90,22 H112 V112 H90 Z')}
  ${screw(19, 34, 3.6)}${screw(19, 100, 3.6, 120)}${screw(101, 34, 3.6, 80)}${screw(101, 100, 3.6)}
  <circle cx="19" cy="72" r="4.4" fill="${NAVY}" stroke="${DK}"/><circle cx="101" cy="72" r="4.4" fill="${NAVY}" stroke="${DK}"/>
  ${cylV(14, 8, 10, 14, 2)}${knob(19, 8, 7, { ring: true })}
  ${cylV(96, 8, 10, 14, 2)}${knob(101, 8, 7, { ring: true })}
  ${plate('M44,54 H76 V90 H44 Z')}
  ${screw(49, 59, 2.4)}${screw(71, 59, 2.4, 100)}${screw(49, 85, 2.4, 70)}${screw(71, 85, 2.4)}
  ${cylV(55, 40, 10, 14, 2)}
  ${knob(60, 40, 8)}
  ${cylHz(48, 26, 24, 7, 2)}
`};

// A: سن قلم حبر (نصين بشق، فتحة نفس، ونقش)
const NIB = 'M58,0 C62,14 70,30 80,50 C92,74 102,104 108,138 H82 L75,112 H41 L34,138 H8 C14,104 24,74 36,50 C46,30 54,14 58,0 Z';
G.A_nib = { w: 116, svg: `
  <path d="${NIB}" fill="${DK}" transform="translate(2,3)"/>
  <clipPath id="nibL"><rect x="0" y="0" width="58" height="140"/></clipPath>
  <clipPath id="nibR"><rect x="58" y="0" width="60" height="140"/></clipPath>
  <path d="${NIB}" fill="url(#plateLight)" clip-path="url(#nibL)"/>
  <path d="${NIB}" fill="url(#plateDark)" clip-path="url(#nibR)"/>
  <path d="${NIB}" fill="none" stroke="${HI}" stroke-opacity=".55" stroke-width="1.2"/>
  <path d="M58,6 V58" stroke="${NAVY}" stroke-width="1.8"/>
  <path d="M58,58 c-7,-9 -12,0 0,12 c12,-12 7,-21 0,-12 Z" fill="${NAVY}" stroke="${LT}" stroke-width="1"/>
  <g fill="none" stroke="${D2}" stroke-width="1.1" stroke-linecap="round">
    <path d="M44,90 c-6,-4 -4,-12 3,-10 c5,2 3,8 -1,7"/><path d="M72,90 c6,-4 4,-12 -3,-10 c-5,2 -3,8 1,7"/>
    <path d="M38,96 Q58,84 78,96"/>
  </g>
  <path d="M36,100 H80 L82,112 H34 Z" fill="url(#cylVg)" stroke="${DK}" stroke-width=".8"/>
  <path d="M38,103 H78" stroke="${HI}" stroke-width="1" opacity=".8"/>
  <circle cx="58" cy="3" r="3" fill="url(#dome)"/>
`};

// N: أداة القلم: مسار، مربعات زوايا، مقابض بيزييه، ومؤشر القلم
G.N_pen = { w: 126, svg: `
  ${pipe('M18,128 V14 C36,50 74,92 100,126 V14', 11)}
  ${pipe('M36,58 L82,84', 2.6)}
  ${knob(36, 58, 5)}${knob(82, 84, 5)}
  <g transform="translate(59,71) rotate(30)"><rect x="-6" y="-6" width="12" height="12" fill="url(#plate)" stroke="${DK}" stroke-width="1.2"/></g>
  ${[[18, 128], [18, 14], [100, 126], [100, 14]].map(([x, y]) => `
    <rect x="${x - 10}" y="${y - 9}" width="20" height="20" rx="2" fill="${DK}"/>
    <rect x="${x - 11}" y="${y - 11}" width="20" height="20" rx="2" fill="url(#plate)"/>
    <rect x="${x - 6}" y="${y - 6}" width="10" height="10" rx="1" fill="${NAVY}" stroke="${D2}" stroke-width="1"/>
    <path d="M${x - 10},${y - 10} H${x + 8}" stroke="${HI}" stroke-width="1.1" opacity=".7"/>`).join('')}
  <g transform="translate(110,2) rotate(45)">
    <path d="M0,0 C4,6 9,12 9,20 L5,26 H-5 L-9,20 C-9,12 -4,6 0,0 Z" fill="${DK}" transform="translate(1.2,1.8)"/>
    <path d="M0,0 C4,6 9,12 9,20 L5,26 H-5 L-9,20 C-9,12 -4,6 0,0 Z" fill="url(#plateLight)" stroke="${D2}" stroke-width=".8"/>
    <path d="M0,2 V13" stroke="${NAVY}" stroke-width="1"/><circle cx="0" cy="14" r="2.2" fill="${NAVY}"/>
    <rect x="-6" y="26" width="12" height="5" rx="1" fill="url(#cylH)"/>
  </g>
`};

// N: ثلاث أنابيب إضاءة LED
G.N_led = { w: 120, svg: `
  ${led(18, 6, 18, 134, 17)}
  ${led(102, 6, 102, 134, 17)}
  ${led(30, 18, 90, 122, 15)}
`};

// A: ذراع مايك بودكاست: ذراعين مزدوجة، سبرنق، مفاصل، ملقط، ومايك
G.A_arm = { w: 120, svg: `
  ${pipe('M12,124 L54,24', 4.5)}${pipe('M21,126 L62,26', 4.5)}
  ${pipe('M58,22 L94,104', 4.5)}${pipe('M66,22 L102,102', 4.5)}
  <g fill="none" stroke-linecap="round">
    ${[...Array(11)].map((_, i) => { const x = 33 + i * 5; return `<ellipse cx="${x}" cy="92" rx="2.6" ry="6.5" stroke="${D2}" stroke-width="2.6"/><ellipse cx="${x}" cy="92" rx="2.6" ry="6.5" stroke="${LT}" stroke-width="1.2" stroke-dasharray="9 30" stroke-dashoffset="2"/>`; }).join('')}
  </g>
  ${pipe('M26,92 H32 M84,92 H90', 2.4)}
  ${plate('M2,122 H32 V140 H2 Z')}
  ${screw(17, 131, 4, 30)}
  ${knob(16, 124, 6.5, { ring: true })}
  ${knob(60, 22, 13, { ring: true })}
  ${screw(60, 22, 4.4, 60)}
  ${knob(98, 104, 6, { ring: true })}
  <ellipse cx="102" cy="112" rx="14" ry="5" fill="none" stroke="${LT}" stroke-width="2.4"/>
  ${cylV(92, 106, 20, 34, 9)}
  ${mesh('armMesh', '<rect x="93" y="107" width="18" height="18" rx="8"/>', 92, 106, 112, 126, 3.4, 0.9)}
  <rect x="92" y="124" width="20" height="4" fill="${D2}"/>
  <path d="M96,110 V136" stroke="${HI}" stroke-opacity=".6" stroke-width="1.4" stroke-linecap="round"/>
  <ellipse cx="102" cy="112" rx="14" ry="5" fill="none" stroke="${HI}" stroke-width="1.6" stroke-dasharray="14 40" stroke-dashoffset="-22"/>
`};

G.J_bold = G.J_boom;
G.A_bold = G.A_tripod;

const DEFS = `
  <linearGradient id="cu" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="#E8A66B"/><stop offset=".5" stop-color="#B87333"/><stop offset="1" stop-color="#7A4520"/></linearGradient>
  <linearGradient id="plate" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#F3C08A"/><stop offset=".25" stop-color="#E8A66B"/><stop offset=".55" stop-color="#B87333"/><stop offset=".85" stop-color="#8f5426"/><stop offset="1" stop-color="#7A4520"/>
  </linearGradient>
  <linearGradient id="plateLight" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#FBD9B2"/><stop offset=".35" stop-color="#E8A66B"/><stop offset="1" stop-color="#A8652C"/>
  </linearGradient>
  <linearGradient id="plateDark" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#C98245"/><stop offset=".5" stop-color="#A2622B"/><stop offset="1" stop-color="#6e3d17"/>
  </linearGradient>
  <linearGradient id="wood" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#C98245"/><stop offset=".5" stop-color="#9C5C27"/><stop offset="1" stop-color="#6e3d17"/>
  </linearGradient>
  <linearGradient id="cylH" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#6e3d17"/><stop offset=".18" stop-color="#B87333"/><stop offset=".36" stop-color="#FBE3C4"/><stop offset=".5" stop-color="#E8A66B"/><stop offset=".8" stop-color="#9C5C27"/><stop offset="1" stop-color="#5c3216"/>
  </linearGradient>
  <linearGradient id="cylVg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#6e3d17"/><stop offset=".18" stop-color="#B87333"/><stop offset=".34" stop-color="#FBE3C4"/><stop offset=".5" stop-color="#E8A66B"/><stop offset=".8" stop-color="#9C5C27"/><stop offset="1" stop-color="#5c3216"/>
  </linearGradient>
  <linearGradient id="shineV" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".05"/><stop offset=".28" stop-color="#fff" stop-opacity=".38"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/>
  </linearGradient>
  <linearGradient id="rubber" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#2a160a"/><stop offset=".35" stop-color="#6e4428"/><stop offset=".6" stop-color="#3d2212"/><stop offset="1" stop-color="#1c0e06"/>
  </linearGradient>
  <radialGradient id="dome" cx=".36" cy=".32" r=".75">
    <stop offset="0" stop-color="#FFF0DC"/><stop offset=".25" stop-color="#E8A66B"/><stop offset=".65" stop-color="#B87333"/><stop offset="1" stop-color="#6e3d17"/>
  </radialGradient>
  <radialGradient id="sphereShade" cx=".4" cy=".35" r=".7">
    <stop offset="0" stop-color="#fff" stop-opacity=".25"/><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#2a1206" stop-opacity=".65"/>
  </radialGradient>
  <radialGradient id="glassG" cx=".4" cy=".35" r=".7">
    <stop offset="0" stop-color="#4b62a8"/><stop offset=".45" stop-color="#1a2552"/><stop offset="1" stop-color="#03050e"/>
  </radialGradient>
  <radialGradient id="furG" cx=".42" cy=".35" r=".75">
    <stop offset="0" stop-color="#E8A66B"/><stop offset=".5" stop-color="#B87333"/><stop offset="1" stop-color="#6e3d17"/>
  </radialGradient>
  <linearGradient id="dieG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1c2a55"/><stop offset="1" stop-color="#050a1a"/></linearGradient>
  <linearGradient id="filmEdge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E8A66B"/><stop offset=".6" stop-color="#B87333"/><stop offset="1" stop-color="#8a4f22"/></linearGradient>
  <linearGradient id="ledBody" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#FFD8A8"/><stop offset=".3" stop-color="#FFF6EA"/><stop offset=".7" stop-color="#FFE7C7"/><stop offset="1" stop-color="#E8A66B"/>
  </linearGradient>
  <pattern id="clapStripe" patternUnits="userSpaceOnUse" width="16" height="16" patternTransform="rotate(45)">
    <rect width="16" height="16" fill="#D08C50"/><rect width="8" height="16" fill="${NAVY}"/>
  </pattern>
  <filter id="ledGlow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="metal" x="-10%" y="-10%" width="120%" height="125%">
    <feMorphology in="SourceAlpha" operator="dilate" radius="1.2" result="d"/>
    <feFlood flood-color="#160a02"/><feComposite in2="d" operator="in" result="outline"/>
    <feOffset in="d" dx="0" dy="5" result="o"/><feGaussianBlur in="o" stdDeviation="4" result="b"/>
    <feFlood flood-color="#000" flood-opacity=".7"/><feComposite in2="b" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="outline"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
`;

const TOP = ['J_boom', 'A_tripod', 'S_film', 'S_cable', 'I_mic', 'M_clap'];
const BOTTOM = ['A_compass', 'L_ruler', 'M_chip', 'U_gimbal', 'H_slider', 'A_nib', 'N_pen', 'N_led', 'A_arm'];
const NAMES = {
  J_boom: 'J · مايك بوم', A_tripod: 'A · ترايبود', S_film: 'S · شريط فلم وبكرة', S_cable: 'S · كيبل مايك', I_mic: 'I · مايك يد',
  M_clap: 'M · كلاكيت', A_compass: 'A · فرجار', L_ruler: 'L · زاوية قياس', M_chip: 'M · شريحة AI', U_gimbal: 'U · جيمبل',
  H_slider: 'H · سلايدر', A_nib: 'A · سن قلم حبر', N_pen: 'N · أداة القلم', N_led: 'N · أنابيب LED', A_arm: 'A · ذراع مايك بودكاست',
};

module.exports = { G, DEFS, TOP, BOTTOM, NAVY, NAMES };
