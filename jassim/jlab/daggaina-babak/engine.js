// نفس محرك cinematic-3d (تجميع عينات: عزل + حركة + انعكاس)، بمشهد الفريج.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
const q = new URLSearchParams(location.search), W = 720, H = 1280, N = +(q.get('samples') || 16);
const out = document.getElementById('out'); out.width = 1080; out.height = 1920; const ctx = out.getContext('2d');
document.fonts.add(await new FontFace('Baloo', 'url(fonts/BalooBhaijaan2.ttf)', { weight: '400 800' }).load());
const { house, bag, candy, palm, rng, tex } = await import('./world.js');
const renderer = new THREE.WebGLRenderer({ preserveDrawingBuffer: true }); renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const AREAS = ['المحرق', 'المنامة', 'سترة', 'عالي', 'الرفاع', 'البديع', 'الحد', 'جدحفص', 'مدينة عيسى', 'مدينة حمد', 'عراد', 'الزلاق', 'كرزكان', 'توبلي'];
const WALLS = ['#e9d6b6', '#dcc19a', '#f0e2c8', '#d9b48c', '#e6cda6'], V = (...a) => new THREE.Vector3(...a);

// سما متدرجة بنجوم وهلال/بدر (الناصفة = بدر)
const skyTex = (top, mid, low, stars, moon) => tex(720, 1280, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, top); g.addColorStop(.62, mid); g.addColorStop(1, low); c.fillStyle = g; c.fillRect(0, 0, w, h);
  const r = rng(8); for (let i = 0; i < stars; i++) { c.fillStyle = `rgba(255,245,225,${r() * .8})`; const s = r() * 1.6 + .3; c.fillRect(r() * w, r() * h * .7, s, s); }
  if (moon) { const [x, y, R] = moon, gl = c.createRadialGradient(x, y, R * .9, x, y, R * 5); gl.addColorStop(0, 'rgba(255,232,190,.55)'); gl.addColorStop(1, 'rgba(255,232,190,0)'); c.fillStyle = gl; c.fillRect(0, 0, w, h); c.fillStyle = '#fff6df'; c.beginPath(); c.arc(x, y, R, 0, 7); c.fill(); c.fillStyle = 'rgba(205,180,140,.35)'; for (const [a, b, s] of [[-.3, -.2, .25], [.25, .1, .3], [-.1, .4, .18], [.35, -.4, .14]]) { c.beginPath(); c.arc(x + a * R, y + b * R, s * R, 0, 7); c.fill(); } } });
const pm = new THREE.PMREMGenerator(renderer);
const envOf = (bg, list) => { const s = new THREE.Scene(); s.background = new THREE.Color(bg); for (const [c, i, x, y, z, w, h] of list) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); } return pm.fromScene(s, .02).texture; };

// الأرض: رمل/حجر مع بلل وانعكاس
const mirror = new Reflector(new THREE.PlaneGeometry(1, 1), { textureWidth: W >> 1, textureHeight: H >> 1, clipBias: .002, multisample: 0 }); mirror.rotation.x = -Math.PI / 2; mirror.updateMatrixWorld();
const U = { uMirror: { value: mirror.getRenderTarget().texture }, uMat: { value: new THREE.Matrix4() }, uWet: { value: 0 }, uSea: { value: 0 }, uSeed: { value: 0 }, uHero: { value: new THREE.Vector4(0, 0, .5, 1) } };
const groundMat = (color, stone) => { const m = new THREE.MeshStandardMaterial({ color, roughness: .9 }); m.defines = { STONE: stone }; m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
   varying vec3 vW;uniform sampler2D uMirror;uniform mat4 uMat;uniform float uWet,uSea,uSeed;uniform vec4 uHero;
   float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
   float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
   float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+7.1;a*=.5;}return s;}
   float pud(){return STONE==2?uSea:smoothstep(.42,.62,fbm(vW.xz*vec2(.9,.6)+3.))*uWet;}`)
  .replace('#include <color_fragment>', `#include <color_fragment>
   float pd=pud(),gr=vn(vW.xz*60.)*.5+vn(vW.xz*140.)*.5; if(STONE<2){diffuseColor.rgb*=mix(.72,1.2,gr)*(.75+.5*fbm(vW.xz*1.3));}
   if(STONE==1){vec2 c=vW.xz*vec2(1.9,1.9);c.x+=.5*mod(floor(c.y),2.);vec2 f=abs(fract(c)-.5);float j=smoothstep(.5,.44,max(f.x,f.y)+.03*vn(vW.xz*12.));diffuseColor.rgb*=mix(.4,.85+.35*h21(floor(c)),j);}
   diffuseColor.rgb*=mix(1.,.5,STONE==2?0.:uWet*.5+pd*.4);`)
  .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(.92,.55,uWet),.1,pd);')
  .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
   if(STONE<2){reflectedLight.directSpecular*=mix(1.,.15,uWet);reflectedLight.indirectSpecular*=mix(1.,.1,uWet);
   float ao=mix(.18,1.,smoothstep(.55,1.45,length(vW.xz-uHero.xy)/uHero.z));ao=mix(1.,ao,uHero.w);reflectedLight.directDiffuse*=ao;reflectedLight.indirectDiffuse*=ao;}`)
  .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
   {float k=STONE==2?uSea:uWet;if(k>0.){vec4 m=uMat*vec4(vW,1.);vec2 uv=m.xy/m.w;vec3 Vd=normalize(cameraPosition-vW);float a=h21(gl_FragCoord.xy*.731+uSeed*17.3),b=h21(gl_FragCoord.yx*.517+uSeed*9.1+3.);
   float sp=mix(.05,.006,pd);uv+=vec2((a-.5)*sp*.4,(b-.5)*sp*2.2);if(STONE==2)uv+=(vec2(fbm(vW.xz*2.),fbm(vW.xz*2.+9.))-.5)*.05;
   float fr=.04+.96*pow(1.-max(Vd.y,0.),5.);totalEmissiveRadiance+=min(texture2D(uMirror,clamp(uv,.001,.999)).rgb,vec3(6.))*mix(.16,.8,pd)*mix(.5,1.,fr)*k;}}`); }; return m; };

const conv = { sun: null };
function base(L) { const s = new THREE.Scene(); s.background = L.sky; s.environment = L.env; s.environmentIntensity = L.envI; s.fog = new THREE.FogExp2(L.fog[0], L.fog[1]);
  s.add(new THREE.HemisphereLight(L.hemi[0], L.hemi[1], L.hemi[2])); const d = new THREE.DirectionalLight(L.sun[0], L.sun[1]); d.position.set(...L.sun[2]); d.castShadow = true; d.shadow.mapSize.set(2048, 2048); const k = L.sun[3]; Object.assign(d.shadow.camera, { left: -k, right: k, top: k, bottom: -k, near: 1, far: 90 }); d.shadow.bias = -.0005; d.shadow.normalBias = .04; s.add(d); return s; }
const spot = (s, c, i, p, t, a = .6) => { const l = new THREE.SpotLight(c, i, 60, a, .9, 1.5); l.position.set(...p); l.target.position.set(...t); s.add(l, l.target); return l; };
function strings(s, z0, n, half, y, colors, size = .05) { const g = new THREE.SphereGeometry(size, 10, 8), mats = colors.map(c => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 7 })), wire = new THREE.MeshStandardMaterial({ color: '#1a1410' });
  for (let j = 0; j < n; j++) { const z = z0 - j * 2.6, pts = []; for (let i = 0; i <= 14; i++) { const u = i / 7 - 1, v = V(u * half, y + .8 * u * u + (j % 2) * .25, z + u * .5 * (j % 2 ? 1 : -1)); pts.push(v); const b = new THREE.Mesh(g, mats[(i + j) % mats.length]); b.position.copy(v); b.position.y -= .07; s.add(b); } s.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, .009, 5), wire)); } }
function flags(s, z0, n, half, y) { const C = ['#e8432e', '#ffb02e', '#19b5a5', '#7b4dff', '#ff7a1a', '#fff4dc'].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: .8, side: 2 })), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-.15, 0, 0, .15, 0, 0, 0, -.36, .03], 3)); g.computeVertexNormals();
  for (let j = 0; j < n; j++) for (let i = 0; i < 15; i++) { const u = i / 7 - 1, f = new THREE.Mesh(g, C[(i + j * 2) % 6]); f.position.set(u * half, y + .7 * u * u + (j % 2) * .4, z0 - j * 2.3); f.rotation.set(.25 * Math.sin(i * 2 + j), .2 * Math.sin(i), 0); f.castShadow = true; s.add(f); } }
function scatter(s, n, R, x0, z0, seed = 2, k = 1) { const r = rng(seed); for (let i = 0; i < n; i++) { const c = candy(i), a = r() * 7, d = (.55 + Math.sqrt(r())) * R; c.scale.setScalar(k); c.position.set(x0 + Math.cos(a) * d, .05 * k, z0 + Math.sin(a) * d); c.rotation.set(0, r() * 6, r() * .4); s.add(c); } }
function alley(s, lit) { const r = rng(12), list = []; for (let i = 0; i < 7; i++) for (const side of [-1, 1]) { const h = [5.4, 4.2, 6, 4.9][(i * 3 + (side > 0 ? 1 : 0)) % 4], k = i * 2 + (side > 0 ? 1 : 0), o = house({ w: 4.9, h, d: 5, color: WALLS[k % 5], name: AREAS[k % AREAS.length], seed: k + 3, tower: k % 4 === 2, sign: side });
    o.position.set(side * 2.75, 0, 3.2 - i * 5 - (side > 0 ? 1.8 : 0)); o.rotation.y = -side * Math.PI / 2; o.userData.light(lit(k)); s.add(o); list.push(o); } return list; }

// ===== الفيلم: كل شي دالة من الوقت =====
const B = .52, C01 = x => Math.min(1, Math.max(0, x)), ss = (a, b, x) => { x = C01((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
const eOut = x => 1 - (1 - C01(x)) ** 3, back = x => { x = C01(x); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2; };
const L1 = { sky: skyTex('#050a1c', '#13204a', '#3b3560', 420, [360, 470, 46]), fog: ['#1a2140', .03], hemi: ['#5a78c8', '#2a1a10', .45], sun: ['#8fb0ff', 1.3, [-5, 14, 6], 12], envI: .55,
  env: envOf('#0a1024', [['#ffb25a', 16, 5, 3, 3, 1, 1.4], ['#ffb25a', 14, -5, 3, 1, 1, 1.4], ['#ffb25a', 10, 4, 3, -5, 1, 1], ['#4a68b8', 1.5, 0, 14, 0, 26, 26], ['#2a1a10', .6, 0, -8, 0, 40, 40]]) };
const L3 = { sky: skyTex('#3b2a7a', '#e0567e', '#ffc061', 60, [250, 330, 46]), fog: ['#f0876e', .016], hemi: ['#ffb7c8', '#8a5a3a', 1.1], sun: ['#ffb56a', 2.7, [6, 9, 12], 14], envI: .8,
  env: envOf('#b0588a', [['#ffc070', 9, 8, 5, 9, 8, 6], ['#ff8fb0', 3, 0, 14, 0, 26, 26], ['#7a4cc0', 2, -12, 4, -4, 10, 8], ['#8a5a3a', 1, 0, -8, 0, 40, 40]]) };
const CLOTH = [{ cloth: '#c8202f', trim: '#f2b632' }, { cloth: '#ff7a1a', trim: '#fff0c8' }, { cloth: '#6a35c9', trim: '#ffb02e' }, { cloth: '#ff6a10', trim: '#14275e' }];
const addBags = (s, ids) => { const o = {}; for (const i of ids) { o[i] = bag(CLOTH[i]); o[i].visible = false; s.add(o[i]); } return o; };
const pool = (s, n) => Array.from({ length: n }, (_, i) => { const c = candy(i); c.visible = false; s.add(c); return c; });
const floor = (s, color, stone, w, d, x, z) => { const g = new THREE.Mesh(new THREE.PlaneGeometry(w, d), groundMat(color, stone)); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; g.position.set(x, 0, z); s.add(g); return g; };
const NIGHT = { wet: .8, sea: 0, exp: 1.25, bloom: .2, warm: 1 }, FEST = { wet: 0, sea: 0, exp: .95, bloom: .12, warm: .6 };
function row(s, names, step = 5) { return names.map((n, i) => { const o = house({ w: 4.9, h: [5.2, 4.9, 5.7, 5][i % 4], d: 4, color: WALLS[i % 5], name: n, seed: i * 2 + 5, tower: i % 3 === 2, sign: 0 }); o.position.x = -i * step; s.add(o); o.userData.x = -i * step + o.userData.door; return o; }); }
const NAME = q.get('name') || ''; // فاضي = لوحة بدون اسم، والاسم يركبه personalize.py
const make = {
  alley() { const s = base(L1), g = floor(s, '#8d7a62', 1, 6, 60, 0, -20), hs = alley(s, () => .06), b = addBags(s, [3]); strings(s, 1.2, 8, 2.7, 4.1, ['#ffbe66']);
    return { ...NIGHT, s, g, hs, b, key: spot(s, '#ffca8a', 50, [2, 3.4, 5], [0, .6, 0], .45), rim: spot(s, '#6f95ff', 150, [-1.5, 4, -4], [0, .8, 0], .5) }; },
  door() { const s = base(L1), g = floor(s, '#8d7a62', 1, 60, 16, 0, 6), hs = [-1, 0, 1].map(i => { const o = house({ w: 4.9, h: [4.9, 5.4, 5.1][i + 1], d: 4, color: WALLS[i + 1], name: i ? undefined : NAME || ' ', seed: [9, 5, 13][i + 1], tower: i === 1, sign: 0 }); o.position.x = i * 5 - (i ? 0 : 0); s.add(o); return o; }), x = hs[1].userData.door;
    const pq = hs[1].children.find(c => c.userData.plaque); pq.scale.setScalar(1.72); pq.position.set(x, 3.72, .2); const pl = [0, 1].map(k => { const l = new THREE.PointLight('#ffab55', 0, 11, 1.7); l.position.set(x + (k ? -1.6 : .9), k ? 2.6 : 2, 1.9); s.add(l); return l; });
    return { ...NIGHT, s, g, hs, x, pq, pl, b: addBags(s, [3]), c: pool(s, 90), key: spot(s, '#ffd09a', 50, [x + 2, 4, 8], [0, 1, 0], .5), rim: spot(s, '#7fa0ff', 45, [x - 4, 5, 7], [0, 1, 0], .5) }; },
};
const cache = {}, get = k => cache[k] ??= make[k]();
// وضع الكيس: id اللون، مكان، حجم، نطة، ميلان، امتلاء
function put(S, id, { x = 0, z = 0, y = 0, k = 1, sq = 1, ry = .12, rx = 0, rz = 0, fill = 1 }) { for (const i in S.b) S.b[i].visible = +i === id; const b = S.b[id]; b.position.set(x, y, z); const w = 1 / Math.sqrt(sq); b.scale.set(k * w, k * sq, k * w); b.rotation.set(rx, ry, rz);
  const w2 = b.userData.sweets; w2.visible = fill > .02; w2.position.y = -.2 * (1 - fill); w2.scale.setScalar(.72 + .28 * fill); S.hero = [x, z, .46 * k * w, C01(1 - y / (.7 * k))];
  if (S.key) { S.key.target.position.set(x, .6 * k, z); } if (S.rim) S.rim.target.position.set(x, .7 * k, z); }
const hop = (u, H) => ({ y: 4 * H * u * (1 - u), sq: 1 - .26 * Math.exp(-u / .07) - .26 * Math.exp(-(1 - u) / .06) + .12 * Math.sin(Math.PI * u) });
const pop = (t, a = 9, f = 22) => t < 0 ? 0 : Math.exp(-t * a) * Math.sin(t * f);
const lamp = (t, t0) => t < t0 ? 0 : Math.min(1, ss(0, .1, t - t0) * (1 - .6 * Math.exp(-(((t - t0 - .13) / .03) ** 2))));

// ---- اللقطات ----
const DOOR = [[10 * B, 1.5 * B, 2 * B, 2.5 * B]]; // مدة، دقة١، دقة٢، نور
const shots = [
  { d: 4 * B, k: 'alley', f(S, t) { const T = t / B + .35, n = Math.floor(T), u = T - n, z = -2 + n * 1.15 + u * 1.15; S.rim.position.set(-1.5, 4, z - 4);
    put(S, 3, { z, x: .18 * Math.sin(T * 2.4), ...hop(u, .55), rz: .1 * Math.sin(T * Math.PI), rx: -.1 + .2 * u, fill: 1 }); return { pos: V(.25, .6 + .1 * t, 7.4 - .25 * t), look: V(0, 1.55, 0), mm: 52, f: .045, focus: V(0, .6, z) }; } },
  { d: 10 * B, k: 'door', f(S, t) { const [, k1, k2, on] = DOOR[0], x = S.x, lit = Math.max(.06, lamp(t, on)); S.lit = lit; S.hs.forEach((h, i) => h.userData.light(i === 1 ? lit : .06)); S.pl.forEach((l, i) => l.intensity = (i ? 7 : 15) * lit);
    const kn = [k1, k2].reduce((a, q) => a + Math.exp(-(((t - q) / .055) ** 2)), 0), arr = C01(t / B), tb = on + 1 * B, a = t - tb, h = arr < 1 ? hop(arr, .65) : { y: 0, sq: 1 }, puff = a < 0 ? ss(tb - .22, tb, t) : 0;
    const later = a > .8 ? Math.max(0, Math.sin((a - .8) / B * Math.PI)) ** 2 * .0 + .035 * Math.sin((a - .8) / B * Math.PI * 2) : 0;
    put(S, 3, { x: x + mix(1.7, 0, arr), z: 1.3 - .3 * kn, ...h, k: 1.2 * (1 + .12 * puff), rx: -.34 * kn, sq: h.sq * (1 - .2 * puff) * (1 + .3 * pop(a, 6, 19) + later), rz: .08 * pop(a, 4, 14), fill: 1 });
    S.c.forEach((c, i) => { c.visible = a > 0; if (a <= 0) return; const r1 = (i * .618) % 1, r2 = (i * .414 + .3) % 1, r3 = (i * .732 + .1) % 1, s = 1.25 + r3 * .5, fl = .05 * s, g = 7, t0 = a - r2 * .22, an = r1 * 6.283, vx = Math.cos(an) * (.5 + 1.0 * r2), vz = .25 + 1.5 * r3 + .5 * Math.sin(an), vy = 2.4 + 2 * ((i * .27) % 1); if (t0 <= 0) { c.visible = false; return; }
      const tl = (vy + Math.sqrt(vy * vy + 2 * g * (1.15 - fl))) / g, vb = (g * tl - vy) * .28, w = Math.min(Math.max(0, t0 - tl), 2 * vb / g), e = Math.min(t0, tl) + w * .5; c.position.set(x + vx * e, t0 < tl ? 1.15 + vy * t0 - g * t0 * t0 / 2 : fl + vb * w - g * w * w / 2, 1.3 + vz * e); c.rotation.set(t0 < tl ? i + t0 * 6 * (r1 - .3) : 0, i * 2 + e * 5, i * 3 + e * 4 * r2); c.scale.setScalar(s); });
    const e = ss(0, 10 * B, t); return { pos: V(x + mix(.9, -.35, e), mix(1.25, 1.55, e), mix(10.2, 9.3, e)), look: V(x, 2.85, .3), mm: 48, f: .03, focus: V(x, 2.2, .7) }; } },
];
let acct = 0; for (const s of shots) { s.t0 = acct; acct += s.d; } const TOTAL = acct;
// حركة القطع: كل قطع له اتجاه (يطلع بسرعة ويدخل من نفس الاتجاه)
const WH = [null, [-1, 0], null];
const W1 = '#ffffff', OR = '#ff8a2a', D0 = shots[1].t0; const TX = [
  [0, 4 * B, [['في أحد', 120, W1, 290], ['بيدق بابك…', 150, OR, 435]], -.5],
  [D0 + 2.6 * B, 2.4 * B, [['دقّينا بابك!', 155, OR, 270]]], [D0 + 5.1 * B, 2.2 * B, [['قبل لا تدق بابنا', 118, W1, 270]]], [D0 + 7.4 * B, 2.6 * B, [['ناصفة مباركة', 145, OR, 270]]] ];
function text(t) { for (const pass of [0, 1]) for (const [t0, d, lines, pre = 0] of TX) { const q = t - t0; if (q < 0 || q > d) continue; let n = 0; const fade = 1 - ss(d - .1, d, q); for (const [s, size, col, y] of lines) { ctx.font = `800 ${size}px Baloo`; ctx.textBaseline = 'middle'; ctx.textAlign = 'center'; ctx.direction = 'rtl'; ctx.lineJoin = 'round'; const ws = s.split(' '), sp = size * .26, w = ws.map(x => ctx.measureText(x).width), tot = w.reduce((a, b) => a + b, 0) + sp * (ws.length - 1), fit = Math.min(1, 900 / tot); let x = 540 + tot * fit / 2;
  ws.forEach((wd, i) => { const p = (q - pre - n++ * .11) / .2, cx = x - w[i] * fit / 2; x -= (w[i] + sp) * fit; if (p <= 0) return; const k = back(p) * fit; ctx.save(); ctx.globalAlpha = Math.min(1, p * 3) * fade; ctx.translate(cx, y + (1 - eOut(p)) * 40); ctx.scale(k, k); if (!pass) { ctx.shadowColor = 'rgba(5,10,28,.6)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 8; ctx.strokeStyle = '#0a1633'; ctx.lineWidth = size * .17; ctx.strokeText(wd, 0, 0); } else { ctx.fillStyle = col; ctx.fillText(wd, 0, 0); } ctx.restore(); }); } }
}

const cam = new THREE.PerspectiveCamera(40, W / H, .1, 300);
const one = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }), acc = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const addQ = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: one.texture }, k: { value: 1 } }, vertexShader: VS, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, transparent: true, fragmentShader: 'varying vec2 v;uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(t,v).rgb,vec3(30.))*k,k);}' }));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .2, .55, 1.2);
const grade = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: acc.texture }, E: { value: 1 }, K: { value: 1 } }, vertexShader: VS, depthTest: false, fragmentShader: `varying vec2 v;uniform sampler2D t;uniform float E,K;vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
  void main(){vec3 c=aces(texture2D(t,v).rgb*E*.8);float l=dot(c,vec3(.2126,.7152,.0722));c+=K*mix(vec3(-.01,.003,.028),vec3(.03,.008,-.026),smoothstep(.05,.6,l));c=mix(vec3(l),c,1.14);c=mix(c,c*c*(3.-2.*c),.3);vec2 d=v-.5;c*=1.-.65*dot(d,d);c=pow(max(c,0.),vec3(1./2.2));c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)*.022;gl_FragColor=vec4(c,1.);}` }));
const FPS = 30, SHUT = .5;
window.corners = []; window.seek = T => { window.corners = []; let i = shots.findIndex(s => T < s.t0 + s.d - 1e-6); if (i < 0) i = shots.length - 1; const sh = shots[i], S = get(sh.k); let C; U.uWet.value = S.wet; U.uSea.value = S.sea; renderer.setRenderTarget(acc); renderer.setClearColor(0, 0); renderer.clear();
  for (let n = 0; n < N; n++) { const t = Math.max(0, Math.min(sh.d - 1e-4, T - sh.t0 + (n + halton(n + 1, 11)) / N * SHUT / FPS)); C = sh.f(S, t); U.uHero.value.set(...S.hero); cam.fov = 2 * Math.atan(18 / C.mm) * 180 / Math.PI;
    cam.position.copy(C.pos); cam.lookAt(C.look); const wi = WH[i], wo = WH[i + 1], ki = wi ? (1 - C01(t / .14)) ** 2 : 0, ko = wo ? C01(1 - (sh.d - t) / .12) ** 2 : 0; cam.rotateY(-.42 * ((wo?.[0] ?? 0) * ko - (wi?.[0] ?? 0) * ki)); cam.rotateX(.5 * ((wo?.[1] ?? 0) * ko - (wi?.[1] ?? 0) * ki)); cam.updateMatrixWorld();
    const fd = -C.focus.clone().applyMatrix4(cam.matrixWorldInverse.copy(cam.matrixWorld).invert()).z;
    const R = V().setFromMatrixColumn(cam.matrixWorld, 0), Up = V().setFromMatrixColumn(cam.matrixWorld, 1), r = Math.sqrt(halton(n + 1, 2)) * C.f, a = halton(n + 1, 3) * Math.PI * 2, ox = Math.cos(a) * r, oy = Math.sin(a) * r;
    cam.position.addScaledVector(R, ox).addScaledVector(Up, oy); cam.updateProjectionMatrix(); const P = cam.projectionMatrix.elements, hh = Math.tan(cam.fov * Math.PI / 360) * fd;
    P[8] += -ox / (hh * W / H) + (halton(n + 1, 5) - .5) * 2 / W; P[9] += -oy / hh + (halton(n + 1, 7) - .5) * 2 / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld(); U.uSeed.value = n * 1.37;
    if (S.wet) { S.g.visible = false; const bg = S.s.background; S.s.background = S.s.fog.color; renderer.setRenderTarget(null); mirror.onBeforeRender(renderer, S.s, cam); S.s.background = bg; S.g.visible = true; U.uMat.value.copy(mirror.material.uniforms.textureMatrix.value).multiply(mirror.matrixWorld.clone().invert()); }
    if (S.pq) { S.pq.updateWorldMatrix(true, false); window.corners.push([[-.6, .3], [.6, .3], [.6, -.3], [-.6, -.3]].map(([x, y]) => { const v = V(x, y, .037).applyMatrix4(S.pq.matrixWorld).project(cam); return [(v.x + 1) * 540, (1 - v.y) * 960]; })); window.lit = S.lit; }
    renderer.setRenderTarget(one); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(S.s, cam); renderer.autoClear = false; renderer.setRenderTarget(acc); addQ.material.uniforms.k.value = 1 / N; addQ.render(renderer); renderer.autoClear = true; }
  bloom.strength = S.bloom; bloom.render(renderer, null, acc, 0, false); grade.material.uniforms.E.value = S.exp; grade.material.uniforms.K.value = S.warm; renderer.setRenderTarget(null); grade.render(renderer); ctx.imageSmoothingQuality = 'high'; ctx.drawImage(renderer.domElement, 0, 0, 1080, 1920);
  text(T); };
window.info = { total: TOTAL, fps: FPS, shots: shots.map(s => [s.t0, s.d]), beat: B, doors: DOOR }; window.ready = true;
