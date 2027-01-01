// الفريج والكيس: كل شي مرسوم بالكود. الوحدة = متر.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export const rng = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const tex = (w, h, draw, srgb = true) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
const noise = tex(256, 256, (c, w, h) => { const r = rng(5); c.fillStyle = '#808080'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 5200; i++) { const s = r() * r() * 16 + 1, v = r() * 255 | 0; c.fillStyle = `rgba(${v},${v},${v},.13)`; c.beginPath(); c.ellipse(r() * w, r() * h, s, s * .6, r() * 3, 0, 7); c.fill(); } }, false);
const std = o => new THREE.MeshStandardMaterial(o), phy = o => new THREE.MeshPhysicalMaterial(o);
const mesh = (g, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; return o; };
const box = (w, h, d, r = .03) => new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.1, h / 2.1, d / 2.1));
const wood = tex(256, 256, (c, w, h) => { const r = rng(9); c.fillStyle = '#6b3f20'; c.fillRect(0, 0, w, h); for (let i = 0; i < 240; i++) { c.fillStyle = `rgba(${r() > .5 ? '25,10,2' : '190,120,62'},${r() * .22})`; c.fillRect(r() * w, 0, r() * 3 + .5, h); } });
const M = { wood: std({ map: wood, bumpMap: wood, bumpScale: 1, roughness: .62 }), dark: std({ color: '#2c1a0e', roughness: .7 }), brass: std({ color: '#e0a63c', metalness: 1, roughness: .25 }), teal: std({ color: '#1f7f86', roughness: .5 }) };

// شمسية الباب: زجاج ملون (من بيوت المحرق القديمة)
const fan = tex(512, 256, (c, w, h) => { const C = ['#ffb02e', '#e8432e', '#1f9fd6', '#35b26a', '#ffd76a', '#e8432e', '#1f9fd6', '#35b26a']; c.fillStyle = '#1a0d05'; c.fillRect(0, 0, w, h);
  for (let i = 0; i < 8; i++) { c.fillStyle = C[i]; c.beginPath(); c.moveTo(w / 2, h); c.arc(w / 2, h, h * .93, Math.PI * (1 + i / 8) + .025, Math.PI * (1 + (i + 1) / 8) - .025); c.fill(); }
  c.fillStyle = '#1a0d05'; c.beginPath(); c.arc(w / 2, h, h * .34, 0, 7); c.fill(); c.fillStyle = '#ffe2a0'; c.beginPath(); c.arc(w / 2, h, h * .27, 0, 7); c.fill(); });
const fanGeo = new THREE.CircleGeometry(.62, 32, 0, Math.PI); { const u = fanGeo.attributes.uv, p = fanGeo.attributes.position; for (let i = 0; i < u.count; i++) u.setXY(i, p.getX(i) / 1.24 + .5, p.getY(i) / .62); }
export const plaque = (s, bg = '#0d5c63', fg = '#fff3d6') => tex(512, 256, (c, w, h) => { c.fillStyle = bg; c.fillRect(0, 0, w, h); c.strokeStyle = '#f0b64a'; c.lineWidth = 12; c.strokeRect(16, 16, w - 32, h - 32); c.lineWidth = 3; c.strokeRect(32, 32, w - 64, h - 64);
  c.fillStyle = fg; c.direction = 'rtl'; c.textAlign = 'center'; c.textBaseline = 'middle'; let f = 130; do { c.font = `800 ${f -= 4}px Baloo`; } while (c.measureText(s).width > w * .8); c.fillText(s, w / 2, h * .54); });

// بيت: واجهته ناحية ‎+z، وعرضه على x. lit من ٠ إلى ١ ينوّر الباب والشبابيك
export function house({ w = 5, h = 5, d = 4, color = '#e7d3b1', name, seed = 1, tower = false, sign = 1 }) {
  const g = new THREE.Group(), r = rng(seed), wall = std({ color, roughness: .93, bumpMap: noise, bumpScale: 3 }), glow = [];
  const em = (m, v) => { glow.push([m, v]); return m; };
  const trim = std({ color: new THREE.Color(color).lerp(new THREE.Color('#fff'), .35), roughness: .9, bumpMap: noise, bumpScale: 2 });
  g.add(mesh(box(w, h, d, .09), wall, 0, h / 2, -d / 2));
  g.add(mesh(box(w + .1, .14, .16, .05), trim, 0, h - .55, .02));
  const n = Math.round(w / .5); for (let i = 0; i < n; i++) g.add(mesh(box(.3, .32, .2, .09), trim, (i - (n - 1) / 2) * w / n, h + .12, -.12)); // شرفات السطح
  for (let i = 0; i < w / .55; i++) g.add(mesh(new THREE.CylinderGeometry(.055, .055, .42, 10), M.dark, -w / 2 + .35 + i * .55, h - .95, .08, Math.PI / 2)); // أخشاب السقف
  // الباب
  const dx = (r() - .5) * (w - 3);
  g.add(mesh(box(1.72, 2.35, .16, .05), trim, dx, 1.17, .02)); g.add(mesh(new THREE.CylinderGeometry(.86, .86, .16, 40, 1, false, -Math.PI / 2, Math.PI), trim, dx, 2.3, .02, Math.PI / 2));
  const fm = em(std({ map: fan, emissiveMap: fan, emissive: '#fff', emissiveIntensity: 0, roughness: .2 }), 2.1); g.add(mesh(fanGeo, fm, dx, 2.3, .115));
  const seam = em(std({ color: '#2a1608', emissive: '#ffb04f', emissiveIntensity: 0 }), 3); g.add(mesh(box(1.3, 2.16, .03, .01), seam, dx, 1.12, .1));
  for (const s of [-1, 1]) { const x = dx + s * .325; g.add(mesh(box(.61, 2.12, .08, .02), M.wood, x, 1.11, .14));
    for (const y of [.42, 1.11, 1.8]) { g.add(mesh(box(.44, .5, .05, .02), M.dark, x, y, .165)); g.add(mesh(box(.37, .43, .06, .025), M.wood, x, y, .175)); for (const e of [-.25, .25]) g.add(mesh(new THREE.SphereGeometry(.022, 10, 8), M.brass, x + e, y + .33, .185)); }
    g.add(mesh(new THREE.TorusGeometry(.06, .013, 8, 24), M.brass, dx + s * .09, 1.12, .215)); }
  g.add(mesh(box(1.9, .14, .5, .04), trim, dx, .07, .25));
  // شبابيك
  const wy = h > 4.6 ? 3.55 : 1.7;
  for (const x of h > 4.6 ? [-w * .3, 0, w * .3] : [dx > 0 ? -w * .3 : w * .3]) { const wm = em(std({ color: '#3a2a1c', emissive: '#ffb55e', emissiveIntensity: 0, roughness: .3 }), 1.3);
    g.add(mesh(box(.78, 1.02, .08, .03), trim, x, wy, .02)); g.add(mesh(new THREE.PlaneGeometry(.6, .84), wm, x, wy, .065)); for (let k = -2; k <= 2; k++) g.add(mesh(box(.03, .84, .03, .008), M.wood, x + k * .12, wy, .08)); for (const k of [-.2, .06, .28]) g.add(mesh(box(.6, .03, .03, .008), M.wood, x, wy + k, .085)); }
  // فانوس جنب الباب
  const lm = em(std({ color: '#5a4630', emissive: '#ffb65c', emissiveIntensity: .25 }), 5), lx = dx + 1.12;
  g.add(mesh(box(.03, .03, .3, .01), M.brass, lx, 2.42, .14)); g.add(mesh(new THREE.CylinderGeometry(.075, .095, .24, 6), lm, lx, 2.2, .28)); g.add(mesh(new THREE.ConeGeometry(.13, .12, 6), M.brass, lx, 2.38, .28)); g.add(mesh(new THREE.CylinderGeometry(.11, .08, .05, 6), M.brass, lx, 2.06, .28));
  if (name) { const pm = em(std({ map: plaque(name), emissiveMap: plaque(name), emissive: '#fff', emissiveIntensity: .12, roughness: .35 }), .75), p = new THREE.Group();
    p.add(mesh(box(1.3, .68, .07, .03), M.wood)); const f = mesh(new THREE.PlaneGeometry(1.2, .6), pm, 0, 0, .037); p.add(f); const b = f.clone(); b.position.z = -.037; b.rotation.y = Math.PI; p.add(b); p.userData.plaque = true;
    if (sign) { p.position.set(dx - 1.35 * 0, 3.0, .85); p.rotation.y = Math.PI / 2 * sign; g.add(mesh(box(.04, .04, 1.5, .01), M.dark, dx, 3.38, .75)); } else p.position.set(dx, 3.28, .14); g.add(p); }
  if (tower) { const t = new THREE.Group(); t.add(mesh(box(1.5, 2.6, 1.5, .06), wall, 0, 1.3, 0)); for (const s of [-.45, 0, .45]) { t.add(mesh(box(.26, 1.5, 1.54, .08), M.dark, s, 1.55, 0)); t.add(mesh(box(1.54, 1.5, .26, .08), M.dark, 0, 1.55, s)); } t.add(mesh(box(1.7, .16, 1.7, .05), trim, 0, 2.65, 0)); t.position.set(-w * .22, h, -d * .55); g.add(t); } // بادگير
  const day = glow.map(([m]) => m.emissiveIntensity); let k = 0;
  g.userData = { door: dx, light: v => { k = v; glow.forEach(([m, x], i) => m.emissiveIntensity = THREE.MathUtils.lerp(day[i], x, v)); }, get lit() { return k; } };
  return g;
}

// حلاوة: ملفوفة بورق، ملبّس، وفول سوداني
const wrap = ['#ff3d6e', '#ffb800', '#19b5a5', '#7b4dff', '#ff7a1a', '#2f8fff'].map(color => phy({ color, roughness: .22, clearcoat: 1, metalness: .25 }));
const nut = std({ color: '#c68a4c', roughness: .85, bumpMap: noise, bumpScale: 4 });
export function candy(i) { const g = new THREE.Group(), m = wrap[i % 6];
  if (i % 5 === 4) { for (const s of [-.035, .035]) { const o = mesh(new THREE.SphereGeometry(.05, 16, 12), nut, s); o.scale.set(1, .85, .85); g.add(o); } return g; }
  if (i % 5 === 2) { const o = mesh(new THREE.SphereGeometry(.062, 20, 14), m); g.add(o); return g; }
  const o = mesh(new THREE.CapsuleGeometry(.05, .05, 8, 16), m, 0, 0, 0, 0, 0, Math.PI / 2); g.add(o); for (const s of [-1, 1]) { const c = mesh(new THREE.ConeGeometry(.055, .075, 9, 1, true), m, s * .115, 0, 0, 0, 0, s * Math.PI / 2); m.side = THREE.DoubleSide; g.add(c); } return g; }

// الكيس: قماش بثنيات، شريط مطرّز، حبل، وفتحة طالعة منها الحلاوة. طوله تقريباً ١ متر
export function bag({ cloth = '#c8202f', trim = '#f2b632', text = 'ناصفة' }) {
  const g = new THREE.Group(), P = [[.0, .0], [.3, .005], [.41, .05], [.465, .16], [.475, .3], [.44, .44], [.35, .57], [.22, .67], [.155, .715], [.16, .745], [.235, .81], [.32, .89], [.345, .93]];
  const curve = new THREE.SplineCurve(P.map(p => new THREE.Vector2(...p))), geo = new THREE.LatheGeometry(curve.getPoints(90), 160), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), neck = Math.exp(-((y - .72) ** 2) / .022), low = Math.exp(-((y - .3) ** 2) / .05);
    const k = 1 + neck * (.085 * Math.sin(a * 17) + .04 * Math.sin(a * 29 + 1)) + low * (.022 * Math.sin(a * 5 + y * 9) + .014 * Math.sin(a * 9 - y * 14)) + (y > .78 ? .05 * Math.sin(a * 11) : 0);
    p.setXYZ(i, x * k, y + (y > .85 ? .02 * Math.sin(a * 11) : 0), z * k); }
  geo.computeVertexNormals();
  const weave = tex(128, 128, (c) => { for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) { c.fillStyle = (x + y) % 2 ? '#9a9a9a' : '#565656'; c.fillRect(x * 4, y * 4, 4, 4); } }, false); weave.repeat.set(14, 9);
  const map = tex(2048, 1024, (c, w, h) => { c.fillStyle = cloth; c.fillRect(0, 0, w, h); const Y = v => h * (1 - v);
    // اللاث: v على طول المنحنى. الشريط المطرّز بالنص
    const y0 = Y(.5), y1 = Y(.3), bh = y1 - y0; c.fillStyle = '#fff4dc'; c.fillRect(0, y0, w, bh); c.fillStyle = trim; c.fillRect(0, y0, w, 12); c.fillRect(0, y1 - 12, w, 12);
    for (const Y0 of [y0 - 34, y1 + 34]) for (let i = 0; i < 64; i++) { c.fillStyle = i % 2 ? trim : '#fff4dc'; c.save(); c.translate(i * 32 + 16, Y0); c.rotate(Math.PI / 4); c.fillRect(-8, -8, 16, 16); c.restore(); }
    for (let i = 0; i < 4; i++) { const x = (i + .5) * w / 4; c.fillStyle = cloth; c.font = `800 ${bh * .74}px Baloo`; c.direction = 'rtl'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, x, y0 + bh * .55);
      for (const s of [0]) { const X = (i + s) * w / 4; for (const [q, f] of [[46, trim], [32, cloth], [16, '#fff4dc']]) { c.fillStyle = f; c.save(); c.translate(X, y0 + bh / 2); for (let e = 0; e < 2; e++) { c.rotate(Math.PI / 4); c.fillRect(-q, -q, q * 2, q * 2); } c.restore(); } if (!i) { c.save(); c.translate(w, 0); c.restore(); } } } });
  const m = phy({ map, bumpMap: weave, bumpScale: 1.4, roughness: .78, sheen: .35, sheenRoughness: .5, sheenColor: new THREE.Color(cloth).lerp(new THREE.Color('#fff'), .45), side: THREE.DoubleSide });
  const body = mesh(geo, m); body.rotation.y = -Math.PI / 4; g.add(body);
  const rope = phy({ color: trim, roughness: .5, sheen: 1 });
  for (const y of [.705, .735]) { const t = mesh(new THREE.TorusGeometry(.172, .017, 10, 64), rope, 0, y, 0, Math.PI / 2); g.add(t); }
  for (const s of [-1, 1]) { const c = new THREE.CatmullRomCurve3([[0, .72, .17], [s * .05, .71, .24], [s * .12, .665, .285], [s * .17, .61, .33]].map(v => new THREE.Vector3(...v))); g.add(mesh(new THREE.TubeGeometry(c, 20, .012, 8), rope)); g.add(mesh(new THREE.ConeGeometry(.03, .1, 12), rope, s * .178, .555, .365)); g.add(mesh(new THREE.SphereGeometry(.026, 14, 10), rope, s * .174, .605, .338)); }
  const sweets = new THREE.Group(), r = rng(3); for (let i = 0; i < 46; i++) { const c = candy(i), a = i * 2.4, q = Math.sqrt(r()) * .25; c.position.set(Math.cos(a) * q, .86 + (1 - q / .27) * .13 + r() * .03, Math.sin(a) * q); c.rotation.set(r() * 6, r() * 6, r() * 6); sweets.add(c); } g.add(sweets);
  g.userData.sweets = sweets; return g;
}
export function palm(h = 5, seed = 1) { const g = new THREE.Group(), r = rng(seed), tr = std({ color: '#7a5b3c', roughness: .95, bumpMap: noise, bumpScale: 5 }), lf = std({ color: '#3f7a3c', roughness: .65, side: THREE.DoubleSide });
  for (let i = 0; i < 12; i++) g.add(mesh(new THREE.CylinderGeometry(.17, .125, h / 12 + .03, 10), tr, Math.sin(i * .12) * .1, (i + .5) * h / 12, 0));
  const f = new THREE.PlaneGeometry(.55, 2.6, 6, 12), p = f.attributes.position; for (let i = 0; i < p.count; i++) { const k = (p.getY(i) + 1.3) / 2.6, e = Math.sin(Math.PI * Math.min(1, k * .9 + .1)); p.setXYZ(i, p.getX(i) * e, .6 * k - 1.7 * k * k - Math.abs(p.getX(i)) * .7 + (i % 2) * .05, k * 2.3); } f.computeVertexNormals();
  for (let i = 0; i < 18; i++) { const o = mesh(f, lf, .05, h, 0); o.rotation.y = i * 2.4; o.rotateX(-.6 + (i % 3) * .38); g.add(o); } return g; }
