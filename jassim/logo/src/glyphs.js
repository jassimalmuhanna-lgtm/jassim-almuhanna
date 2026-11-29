// حروف لوقو جاسم المهنا: كل حرف مرسوم من أداة. الإحداثيات المحلية: ارتفاع 140، العرض يختلف.
const NAVY = '#0A1633';
const CU = 'url(#cu)';      // تدرج نحاسي
const CUL = '#E8A66B';      // لمعة
const CUD = '#7A4520';      // ظل

const cap = (extra) => (/stroke-linecap/.test(extra) ? '' : 'stroke-linecap="round"');
const st = (d, w, extra = '') =>
  `<path d="${d}" fill="none" stroke="${CU}" stroke-width="${w}" ${cap(extra)} stroke-linejoin="round" ${extra}/>`;
const nv = (d, w, extra = '') =>
  `<path d="${d}" fill="none" stroke="${NAVY}" stroke-width="${w}" ${cap(extra)} stroke-linejoin="round" ${extra}/>`;

const G = {};

// J: مايك بوم
G.J_boom = { w: 92, svg: `
  ${st('M36,10 H86', 16)}
  ${st('M64,10 V98 Q64,130 38,130 Q20,130 18,114', 22)}
  ${nv('M64,22 V96', 3, 'stroke-dasharray="7 5"')}
  <rect x="3" y="74" width="30" height="44" rx="15" fill="${CU}"/>
  ${nv('M9,84 H27 M8,92 H28 M8,100 H28 M9,108 H27', 2.4)}
  <circle cx="64" cy="10" r="5" fill="${NAVY}"/>
`};

// A: ترايبود ومربع كاميرا
G.A_tripod = { w: 112, svg: `
  ${st('M56,30 L14,134', 18)}
  ${st('M56,30 L98,134', 18)}
  ${st('M30,96 H82', 13)}
  ${st('M4,134 H22 M90,134 H108', 8)}
  <rect x="34" y="6" width="44" height="30" rx="6" fill="${CU}"/>
  <rect x="66" y="1" width="9" height="6" rx="2" fill="${CU}"/>
  <circle cx="56" cy="21" r="7" fill="${NAVY}"/>
  <circle cx="56" cy="21" r="2.8" fill="${CUL}"/>
`};

// S: شريط فلم
const S_PATH = 'M82,28 C72,6 20,4 17,36 C14,68 82,70 80,104 C78,138 22,138 12,112';
G.S_film = { w: 96, svg: `
  ${st(S_PATH, 32, 'stroke-linecap="butt"')}
  ${nv(S_PATH, 23, 'stroke-linecap="butt" stroke-dasharray="5 6"')}
  ${st(S_PATH, 13, 'stroke-linecap="butt"')}
`};

// S: كيبل مايك بقابس في كل طرف
const C_PATH = 'M70,20 H50 C14,20 12,64 50,70 C88,76 88,120 50,120 H30';
G.S_cable = { w: 100, svg: `
  ${st(C_PATH, 20)}
  <path d="${C_PATH}" fill="none" stroke="${CUL}" stroke-width="4" stroke-linecap="round" opacity=".75" transform="translate(-2,-3)"/>
  <rect x="66" y="7" width="26" height="26" rx="5" fill="${CU}"/>
  ${nv('M74,8 V32', 2.6)}
  ${st('M92,14 H101 M92,26 H101', 4.5)}
  <rect x="8" y="107" width="26" height="26" rx="5" fill="${CU}"/>
  ${nv('M26,108 V132', 2.6)}
  ${st('M8,113 H-1 M8,127 H-1', 4.5)}
`};

// I: مايك يد
G.I_mic = { w: 56, svg: `
  ${st('M28,64 L28,128', 22)}
  ${st('M12,134 H44', 10)}
  <rect x="12" y="54" width="32" height="12" rx="4" fill="${CU}"/>
  <clipPath id="micHead"><circle cx="28" cy="30" r="25"/></clipPath>
  <circle cx="28" cy="30" r="26" fill="${CU}"/>
  <g clip-path="url(#micHead)" stroke="${NAVY}" stroke-width="2.4">
    ${[...Array(8)].map((_, i) => `<line x1="${2 + i * 7.5}" y1="0" x2="${2 + i * 7.5}" y2="60"/>`).join('')}
    ${[...Array(8)].map((_, i) => `<line x1="0" y1="${4 + i * 7.5}" x2="60" y2="${4 + i * 7.5}"/>`).join('')}
  </g>
  <circle cx="28" cy="30" r="25" fill="none" stroke="${CU}" stroke-width="4"/>
  ${nv('M28,84 V96', 4)}
`};

// M: كلاكيت (خطوط مايلة)
G.M_clap = { w: 122, svg: `
  ${st('M14,134 V12', 24)}
  ${st('M108,134 V12', 24)}
  <path d="M14,14 L61,82 L108,14" fill="none" stroke="url(#clapStripe)" stroke-width="22" stroke-linejoin="round" stroke-linecap="round"/>
  <circle cx="14" cy="12" r="6" fill="${NAVY}"/>
  <circle cx="108" cy="12" r="6" fill="${NAVY}"/>
`};

// A: فرجار
G.A_compass = { w: 112, svg: `
  ${st('M56,30 L16,128', 17)}
  ${st('M56,30 L96,128', 17)}
  ${st('M16,128 L11,140', 5)}
  <path d="M89,124 L103,124 L98,140 Z" fill="${CUD}"/>
  ${st('M28,92 Q56,112 84,92', 10)}
  ${st('M56,-2 V10', 8)}
  <circle cx="56" cy="22" r="15" fill="${CU}"/>
  <circle cx="56" cy="22" r="6" fill="${NAVY}"/>
`};

// L: مسطرة زاوية بشرطات قياس
G.L_ruler = { w: 88, svg: `
  <path d="M6,6 Q6,2 10,2 H30 Q34,2 34,6 V108 H80 Q84,108 84,112 V134 Q84,138 80,138 H10 Q6,138 6,134 Z" fill="${CU}"/>
  <g stroke="${NAVY}" stroke-width="2.4" stroke-linecap="round">
    ${[...Array(10)].map((_, i) => { const y = 14 + i * 10; return `<line x1="6" y1="${y}" x2="${i % 5 === 0 ? 20 : 14}" y2="${y}"/>`; }).join('')}
    ${[...Array(6)].map((_, i) => { const x = 40 + i * 8; return `<line x1="${x}" y1="138" x2="${x}" y2="${i % 5 === 0 ? 124 : 130}"/>`; }).join('')}
  </g>
  <circle cx="20" cy="124" r="4.5" fill="${NAVY}"/>
`};

// M: شريحة AI
G.M_chip = { w: 122, svg: `
  ${st('M22,12 H8 M22,46 H8 M22,80 H8 M22,114 H8', 5)}
  ${st('M100,12 H114 M100,46 H114 M100,80 H114 M100,114 H114', 5)}
  ${st('M20,134 V12 L61,74 L102,12 V134', 24)}
  ${nv('M20,128 V30 M20,52 H28 M102,128 V30 M102,96 H94 M30,26 L61,70 L92,26', 2.4)}
  ${[[20, 128], [20, 30], [28, 52], [102, 128], [102, 30], [94, 96], [61, 70]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3.6" fill="${NAVY}"/>`).join('')}
`};

// U: جيمبل (موتور فوق كل طرف)
G.U_gimbal = { w: 112, svg: `
  ${st('M20,42 V94 A36,36 0 0 0 92,94 V42', 23)}
  ${nv('M20,50 V94 A36,36 0 0 0 92,94 V50', 3, 'stroke-dasharray="8 6"')}
  <circle cx="20" cy="24" r="19" fill="${CU}"/>
  <circle cx="20" cy="24" r="9" fill="${NAVY}"/>
  <circle cx="20" cy="24" r="3.5" fill="${CUL}"/>
  <circle cx="92" cy="24" r="19" fill="${CU}"/>
  <circle cx="92" cy="24" r="9" fill="${NAVY}"/>
  <circle cx="92" cy="24" r="3.5" fill="${CUL}"/>
`};

// H: سلايدر (عمودين وسكة عليها مربع)
G.H_slider = { w: 116, svg: `
  ${st('M20,10 V130', 22)}
  ${st('M96,10 V130', 22)}
  ${st('M6,134 H34 M82,134 H110', 9)}
  <rect x="24" y="64" width="68" height="16" fill="${CU}"/>
  ${nv('M26,72 H90', 2.6)}
  <rect x="42" y="50" width="32" height="44" rx="6" fill="${CU}"/>
  <rect x="47" y="55" width="22" height="34" rx="3" fill="none" stroke="${CUD}" stroke-width="2"/>
  <circle cx="58" cy="72" r="5" fill="${NAVY}"/>
`};

// A: سن قلم حبر
G.A_nib = { w: 112, svg: `
  <path d="M56,2 C66,30 92,80 106,136 H80 L74,114 H38 L32,136 H6 C20,80 46,30 56,2 Z" fill="${CU}"/>
  ${nv('M56,10 V58', 3.4)}
  <circle cx="56" cy="68" r="10" fill="${NAVY}"/>
  <path d="M36,104 H76" stroke="${CUD}" stroke-width="2.4"/>
`};

// N: أداة القلم (مسار ومربعات زوايا)
G.N_pen = { w: 112, svg: `
  ${st('M18,128 V14 L94,126 V12', 18)}
  ${st('M36,60 L76,80', 3)}
  <circle cx="36" cy="60" r="5" fill="${CUL}"/><circle cx="76" cy="80" r="5" fill="${CUL}"/>
  ${[[18, 128], [18, 14], [94, 126], [94, 12]].map(([x, y]) => `<rect x="${x - 10}" y="${y - 10}" width="20" height="20" fill="${NAVY}" stroke="${CU}" stroke-width="5"/>`).join('')}
  <rect x="50" y="64" width="12" height="12" fill="${CU}"/>
`};

// N: أنابيب إضاءة LED
G.N_led = { w: 112, svg: `
  ${st('M18,128 V12', 22)}
  ${st('M32,24 L80,116', 20)}
  ${st('M94,128 V12', 22)}
  <g filter="url(#ledGlow)">
    <path d="M18,120 V20 M35,32 L77,108 M94,120 V20" stroke="#FFF1DE" stroke-width="6" stroke-linecap="round" fill="none"/>
  </g>
  ${nv('M9,22 H27 M9,118 H27 M85,22 H103 M85,118 H103', 3)}
`};

// A: ذراع مايك بودكاست (الوسط سبرنق)
G.A_arm = { w: 116, svg: `
  ${st('M58,22 L16,130', 18)}
  ${st('M58,22 L100,130', 18)}
  ${nv('M55,32 L18,126 M61,32 L98,126', 2.6)}
  ${st('M30,94 l5,-8 l5,16 l5,-16 l5,16 l5,-16 l5,16 l5,-16 l5,16 l5,-8', 5)}
  <rect x="4" y="126" width="26" height="12" rx="3" fill="${CU}"/>
  <rect x="86" y="126" width="26" height="12" rx="3" fill="${CU}"/>
  <circle cx="58" cy="20" r="14" fill="${CU}"/>
  <circle cx="58" cy="20" r="5.5" fill="${NAVY}"/>
`};

// نسخ مبسطة وعريضة للبروفايل (تنقرا بحجم ٤٠ بكسل)
G.J_bold = { w: 96, svg: `
  ${st('M34,12 H90', 20)}
  ${st('M66,12 V96 Q66,128 40,128 Q24,128 22,112', 28)}
  <rect x="2" y="70" width="38" height="52" rx="19" fill="${CU}"/>
  ${nv('M10,86 H32 M10,100 H32', 5)}
`};
G.A_bold = { w: 116, svg: `
  ${st('M50,30 L16,132', 26)}
  ${st('M66,30 L100,132', 26)}
  ${st('M32,98 H84', 18)}
  <rect x="30" y="8" width="56" height="34" rx="8" fill="${CU}"/>
  <circle cx="58" cy="25" r="8" fill="${NAVY}"/><rect x="70" y="3" width="10" height="7" rx="2" fill="${CU}"/>
`};

const DEFS = `
  <linearGradient id="cu" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="30" y2="140">
    <stop offset="0" stop-color="#E8A66B"/>
    <stop offset=".22" stop-color="#F0B47D"/>
    <stop offset=".5" stop-color="#B87333"/>
    <stop offset=".8" stop-color="#9A5A28"/>
    <stop offset="1" stop-color="#7A4520"/>
  </linearGradient>
  <pattern id="clapStripe" patternUnits="userSpaceOnUse" width="14" height="14" patternTransform="rotate(0)">
    <rect width="14" height="14" fill="#C98245"/>
    <rect width="6" height="14" fill="${NAVY}"/>
  </pattern>
  <filter id="ledGlow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="1.6"/>
  </filter>
  <filter id="metal" x="-10%" y="-10%" width="120%" height="125%">
    <feMorphology in="SourceAlpha" operator="dilate" radius="1.4" result="d"/>
    <feFlood flood-color="#1c0e04"/><feComposite in2="d" operator="in" result="outline"/>
    <feOffset in="d" dx="0" dy="5" result="o"/><feGaussianBlur in="o" stdDeviation="4" result="b"/>
    <feFlood flood-color="#000" flood-opacity=".75"/><feComposite in2="b" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="outline"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
`;

const TOP = ['J_boom', 'A_tripod', 'S_film', 'S_cable', 'I_mic', 'M_clap'];
const BOTTOM = ['A_compass', 'L_ruler', 'M_chip', 'U_gimbal', 'H_slider', 'A_nib', 'N_pen', 'N_led', 'A_arm'];

module.exports = { G, DEFS, TOP, BOTTOM, NAVY };
