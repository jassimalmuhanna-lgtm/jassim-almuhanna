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
const CLOTH = [{ cloth: '#c8202f', trim: '#f2b632' }, { cloth: '#ff7a1a', trim: '#fff0c8' }, { cloth: '#6a35c9', trim: '#ffb02e' }];
const addBags = (s, ids) => { const o = {}; for (const i of ids) { o[i] = bag(CLOTH[i]); o[i].visible = false; s.add(o[i]); } return o; };
const pool = (s, n) => Array.from({ length: n }, (_, i) => { const c = candy(i); c.visible = false; s.add(c); return c; });
const floor = (s, color, stone, w, d, x, z) => { const g = new THREE.Mesh(new THREE.PlaneGeometry(w, d), groundMat(color, stone)); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; g.position.set(x, 0, z); s.add(g); return g; };
const NIGHT = { wet: .8, sea: 0, exp: 1.25, bloom: .2, warm: 1 }, FEST = { wet: 0, sea: 0, exp: .95, bloom: .12, warm: .6 };
function row(s, names, step = 5) { return names.map((n, i) => { const o = house({ w: 4.9, h: [5.2, 4.9, 5.7, 5][i % 4], d: 4, color: WALLS[i % 5], name: n, seed: i * 2 + 5, tower: i % 3 === 2, sign: 0 }); o.position.x = -i * step; s.add(o); o.userData.x = -i * step + o.userData.door; return o; }); }
const ROW = ['المحرق', 'المنامة', 'سترة', 'عالي', 'الرفاع', 'البديع', 'الحد', 'جدحفص', 'مدينة عيسى'];
const make = {
  alley() { const s = base(L1), g = floor(s, '#8d7a62', 1, 6, 60, 0, -20), hs = alley(s, () => 0), b = addBags(s, [0, 1, 2]);
    const rows = []; for (let j = 0; j < 9; j++) { const k = s.children.length; strings(s, 1.2 - j * 2.6, 1, 2.7, 4.1 + (j % 2) * .25, ['#ffbe66']); const m = s.children[k].material; rows.push([1.2 - j * 2.6, m]); }
    const pl = [[2, 1.2], [-2, -3], [2, -7], [-2, -11]].map(([x, z]) => { const l = new THREE.PointLight('#ffab55', 0, 11, 1.8); l.position.set(x, 2.3, z); s.add(l); return l; });
    return { ...NIGHT, s, g, hs, b, rows, pl, key: spot(s, '#ffca8a', 60, [2.2, 3.6, 4.2], [0, .6, 0], .45), rim: spot(s, '#6f95ff', 90, [-1.5, 4, -4], [0, .8, 0], .5) }; },
  doors() { const s = base(L1), g = floor(s, '#8d7a62', 1, 60, 16, -20, 6), hs = row(s, ROW), b = addBags(s, [0, 2]); const pl = [0, 1, 2].map(() => { const l = new THREE.PointLight('#ffab55', 0, 10, 1.7); s.add(l); return l; });
    return { ...NIGHT, s, g, hs, b, pl, c: pool(s, 20), key: spot(s, '#ffd09a', 55, [2, 4, 8], [0, 1, 0], .5), rim: spot(s, '#7fa0ff', 45, [-4, 5, 7], [0, 1, 0], .5) }; },
  fest() { const s = base(L3), g = floor(s, '#d9ab78', 0, 6, 60, 0, -20), hs = alley(s, () => .3); flags(s, 1.5, 9, 2.7, 4.3); return { ...FEST, s, g, hs, b: addBags(s, [2]), c: pool(s, 190), key: spot(s, '#fff0dc', 34, [-1.8, 4.6, 6.5], [0, 1.6, -2], .42) }; },
  ask() { const s = base(L3), g = floor(s, '#d9ab78', 0, 60, 16, 0, 6), hs = row(s, ['توبلي', 'منطقتك؟', 'عراد']); hs.forEach(h => h.position.x += 5); hs.forEach(h => h.userData.x += 5); flags(s, 2.6, 2, 3.4, 5); scatter(s, 70, 2.1, hs[1].userData.x, 2, 9, 1.35);
    return { ...FEST, s, g, hs, b: addBags(s, [2]), c: [], key: spot(s, '#fff0dc', 40, [3, 4, 8], [0, 1, 0], .5) }; },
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
const DOOR = [[3 * B, .5, .74, .9], [2 * B, .2, .4, .5], [2 * B, .2, .4, .5]]; // مدة، دقة١، دقة٢، نور
const shots = [
  { d: 5 * B, k: 'alley', f(S, t) { // ١ الخطّاف: كيس فاضي ينط بروحه في فريج مظلم
    S.hs.forEach((h, i) => h.userData.light(.06)); S.rows.forEach(r => r[1].emissiveIntensity = .15); S.pl.forEach(l => l.intensity = 0); S.key.intensity = 42; S.rim.intensity = 150; S.key.position.set(2, 3.4, 5);
    const T = t / B + .35, n = Math.floor(T), u = T - n, z0 = -2.6 + n * 1.0, last = n >= 5, z = z0 + u * 1.0, H = .55; const h = hop(u, H); S.rim.position.set(-1.5, 4, z - 4);
    put(S, 0, { z: z - .1, x: .18 * Math.sin(T * 2.4), ...h, rz: .1 * Math.sin(T * Math.PI), rx: -.1 + .2 * u, fill: 0, ry: .12 });
    return { pos: V(.25, .55 + .1 * t, 7.2 - .25 * t), look: V(0, 1.55, 0), mm: 52, f: .045, focus: V(0, .6, z) }; } },
  { d: 5 * B, k: 'alley', f(S, t) { // ٢ الوعد: يجري والفريج ينوّر وراه
    const T = t / B, n = Math.floor(T), u = T - n, z = 1.2 - T * 2.3; S.hs.forEach((h, i) => { const zz = h.position.z; h.userData.light(Math.max(.06, lamp(t, (1.9 - zz) / 7 + .2))); });
    S.rows.forEach(([rz, m]) => m.emissiveIntensity = .15 + 7 * lamp(t, (1.9 - rz) / 7 + .25)); S.pl.forEach(l => l.intensity = 15 * lamp(t, (1.9 - l.position.z) / 7 + .2)); S.key.intensity = 70; S.key.position.set(1.6, 3.2, z + 4.5); S.rim.intensity = 60; S.rim.position.set(-1.5, 4, z - 4);
    put(S, 0, { z, x: .35 * Math.sin(T * Math.PI * .5), ...hop(u, .6), rx: -.14, rz: -.1 * Math.cos(T * Math.PI * .5), fill: 0 });
    return { pos: V(-.5, 1.25, z + 6.6 + .25 * t), look: V(0, 2.05, z), mm: 44, f: .035, focus: V(0, .6, z) }; } },
  ...[0, 1, 2].map(i => ({ d: DOOR[i][0], k: 'doors', f(S, t) { // ٣ الدق على الأبواب
    const [, k1, k2, on] = DOOR[i], h = S.hs[i], x = h.userData.x, lit = Math.max(.06, lamp(t, on)); S.hs.forEach((o, j) => o.userData.light(j < i ? 1 : j === i ? lit : .06)); [i - 1, i, i + 1].forEach((j, n) => { S.pl[n].position.set((S.hs[j] ?? h).userData.x + .5, 2.2, 1.7); S.pl[n].intensity = j < 0 ? 0 : 16 * (j < i ? 1 : j === i ? lit : 0); });
    const kn = [k1, k2].reduce((a, q) => a + Math.exp(-(((t - q) / .055) ** 2)), 0), a = ss(0, k1 * .7, t), y = Math.sin(Math.PI * Math.min(1, t / (k1 * .62))) * .7 * (t < k1 * .62), jy = pop(t - on - .3, 6, 20); S.key.position.set(x + 2, 4, 8); S.rim.position.set(x - 4, 5, 7);
    const bz = mix(1.9, 1.05, a), by = Math.max(0, y); put(S, 0, { x: x + mix(1.3, .0, a), z: bz - .3 * kn, y: by, k: 1.05 + i * .06, rx: -.34 * kn, sq: 1 + .1 * jy, fill: i ? i / 3 + .33 * ss(on + .2, on + .5, t) : ss(on + .25, on + .6, t) * .33 });
    S.c.forEach((c, n) => { const q = (t - on - .04 - n * .02) / .36; c.visible = q > 0 && q < 1; if (c.visible) { const sx = ((n * 37) % 11 - 5) * .09; c.position.set(mix(h.userData.x + sx, x, q), mix(2.55, 1.05, q) + 1.9 * q * (1 - q), mix(.35, bz, q)); c.rotation.set(n + t * 9, n * 2 + t * 7, t * 5); c.scale.setScalar(1.35); } });
    const P = [[1.0, 1.35, 9.4, 2.55, 48], [-1.9, .5, 8.2, 2.75, 42], [1.7, 4.3, 9.2, 2.35, 47]][i]; return { pos: V(x + P[0], P[1], P[2] - .5 * t), look: V(x, P[3], .3), mm: P[4], f: .035, focus: V(x, 1.5, .8) }; } })),
  { d: 5 * B, k: 'alley', f(S, t) { // ٤ الكيس يكبر (كل نفخة لون)
    S.hs.forEach((h, i) => h.userData.light(1)); S.rows.forEach(r => r[1].emissiveIntensity = 7); S.pl.forEach(l => l.intensity = 14); S.key.position.set(2.2, 4.2, 6); S.key.intensity = 75; S.rim.position.set(-1.5, 5, -6); S.rim.intensity = 60;
    const G = [1.5, 2.5, 3.5].map(b => b * B), n = G.filter(g => t >= g).length, K = [1.1, 1.55, 2.1, 2.7], last = n ? t - G[n - 1] : 9, next = G[n] ?? 99, k = mix(K[Math.max(0, n - 1)], K[n], n ? back(last / .22) : 1), shake = Math.exp(-(next - t) / .1);
    put(S, Math.min(2, n), { k, sq: 1 + .2 * pop(last, 7, 24) - .13 * shake, x: .03 * shake * Math.sin(t * 90), z: -.4, rz: .05 * pop(last, 5, 18) });
    return { pos: V(.55 - .2 * t, .85, mix(7.4, 10.6, ss(.6, 2.4, t))), look: V(0, mix(1.5, 2.45, ss(.6, 2.4, t)), -.4), mm: 46, f: .04, focus: V(0, .8, .5) }; } },
  { d: 6 * B, k: 'doors', f(S, t) { // ٥ سباق المناطق: باب كل دقة
    const T = t / B, n = Math.min(5, Math.floor(T)), u = T - n, i = 3 + n, at = j => S.hs[Math.max(3, j)].userData.x; const m = n ? eOut(u / .42) : 1, x = mix(at(i - 1), at(i), m), lit = lamp(u, .36);
    S.hs.forEach((o, j) => o.userData.light(j < i ? 1 : j === i ? Math.max(.06, lit) : .06)); [i - 1, i, i + 1].forEach((j, q) => { S.pl[q].position.set((S.hs[j] ?? S.hs[i]).userData.x + .5, 2.5, 2.4); S.pl[q].intensity = 20 * (j < i ? 1 : j === i ? lit : 0); });
    const k = mix(1.15, 2.15, C01((T + .2) / 6)), ju = C01(u / .42), h = n ? hop(ju, .9) : { y: 0, sq: 1 }, kn = Math.exp(-(((u - .46) / .07) ** 2)); S.key.position.set(x + 2, 4.5, 9); S.rim.position.set(x - 4, 5, 8);
    put(S, 2, { x, z: 1.0 + .42 * k - .25 * kn, y: u < .42 ? h.y : 0, sq: (u < .42 ? h.sq : 1 + .16 * pop((u - .42) * B, 9, 26)), k, rx: -.16 * kn, rz: u < .42 && n ? .22 * Math.sin(Math.PI * ju) : 0 });
    S.c.forEach((c, q) => { const w = (u - .5 - q * .012) / .5; c.visible = w > 0 && w < 1; if (c.visible) { const a = q * 2.4; c.position.set(x + Math.cos(a) * 1.7 * w, .9 * k + 2.6 * w * (1 - w) * 1.3 - 1.2 * w * w, 1 + .42 * k + Math.sin(a) * 1.3 * w); c.rotation.set(q + w * 7, q * 2, w * 6); c.scale.setScalar(1.5); } });
    const cm = n ? ss(.02, .48, u) : 1, cx = mix(at(i - 1), at(i), cm); return { pos: V(cx + .5, 1.5, 10.6 + T * .12), look: V(cx, 2.75, .3), mm: 48, f: .03, focus: V(cx, 2, .9) }; } },
  { d: 5 * B, k: 'fest', f(S, t) { // ٦ وين بينفجر؟
    S.hs.forEach(h => h.userData.light(.25)); const e = t / (5 * B), k = mix(2.9, 4.1, e ** 1.6) + .12 * Math.abs(Math.sin(t / B * Math.PI)) ** 6, j = .01 + .05 * e * e; S.c.forEach(c => c.visible = false);
    put(S, 2, { k, z: -2.2, x: j * Math.sin(t * 71), rz: j * .8 * Math.sin(t * 57), ry: .1, sq: 1 + .05 * Math.sin(t / B * Math.PI * 2) * (1 + e) });
    return { pos: V(-.6 + .03 * e * Math.sin(t * 83), .75 + .03 * e * Math.sin(t * 67), mix(10.6, 9.6, e)), look: V(0, 3.15, -2), mm: 35, f: .02, focus: V(0, 1.6, -.6) }; } },
  { d: 7 * B, k: 'fest', f(S, t) { // ٧ الانفجار ومطر الحلاوة
    const tb = .3, a = t - tb; S.hs.forEach(h => h.userData.light(a < 0 ? .25 : Math.max(.25, lamp(a, .05)))); const k = a < 0 ? 4.1 + .9 * ss(0, tb, t) : mix(5, 1.7, eOut(a / .28)) ;
    put(S, 2, { k, z: -2.2, ry: .1, sq: a < 0 ? 1 - .22 * ss(0, tb, t) : 1 + .3 * pop(a - .1, 5, 17), fill: a < 0 ? 1 : .75, rz: a < 0 ? .03 * Math.sin(t * 90) : .1 * pop(a, 4, 13) });
    const G = 7.5; S.c.forEach((c, i) => { const r1 = (i * .618) % 1, r2 = (i * .414 + .3) % 1, r3 = (i * .732 + .1) % 1, rain = i >= 110; c.visible = a > 0; if (!c.visible) return; const s = 1.5 + r3 * .7, fl = .05 * s; let x, y, z, spin;
      let p0, v, q; if (!rain) { const an = r1 * 6.283; p0 = [0, 3, -2.2]; v = [Math.cos(an) * (1 + 2 * r2), 3 + 6.5 * r3, Math.sin(an) * 2 + 2.6 * r2 + .6]; q = a; } else { p0 = [(r1 - .5) * 5, 8 + r2 * 9, -6 + r3 * 11]; v = [0, 0, 0]; q = a; }
      const g = rain ? 3.4 : G, tl = (v[1] + Math.sqrt(v[1] ** 2 + 2 * g * (p0[1] - fl))) / g; if (q < tl) { x = p0[0] + v[0] * q; z = p0[2] + v[2] * q; y = p0[1] + v[1] * q - g * q * q / 2; spin = q; } else { const vb = (g * tl - v[1]) * .28, tb2 = 2 * vb / g, w = Math.min(q - tl, tb2); x = p0[0] + v[0] * (tl + w * .5); z = p0[2] + v[2] * (tl + w * .5); y = fl + vb * w - g * w * w / 2; spin = tl + w * .6; }
      if (Math.abs(x) > 2.6) { x = Math.sign(x) * (5.2 - Math.abs(x)); x = Math.max(-2.6, Math.min(2.6, x)); } c.position.set(x, Math.max(fl, y), z); c.rotation.set(i + spin * 6 * (r1 - .3), i * 2 + spin * 5, i * 3 + spin * 4 * r2); if (q >= tl) c.rotation.x *= 0; c.scale.setScalar(s); });
    const sh = .12 * Math.exp(-Math.max(0, a) * 5) * (a > 0); return { pos: V(-.6 + sh * Math.sin(t * 80), .75 + .5 * ss(.3, 3, t) + sh * Math.sin(t * 97), 9.6 + .9 * ss(.2, 3.4, t)), look: V(0, 3.15, -2), mm: 35, f: .025, focus: V(0, 1.5, -1.4) }; } },
  { d: 6 * B, k: 'ask', f(S, t) { // ٨ بيت منطقتك ينتظر
    S.hs.forEach((h, i) => h.userData.light(i === 1 ? .08 : .9)); const x = S.hs[1].userData.x, T = t / B, n = Math.floor(T), u = T - n; const kn = [1.5, 2, 4.5, 5].reduce((a, q) => a + Math.exp(-(((t - q * B) / .055) ** 2)), 0), arr = C01(t / B), h = arr < 1 ? hop(arr, .6) : { y: 0, sq: 1 + .03 * Math.sin(t * 6) };
    const turn = ss(2.5 * B, 3 * B, t) * (1 - ss(4 * B, 4.3 * B, t)); put(S, 2, { x: x + mix(1.6, 0, arr), z: 1.15 - .28 * kn, ...h, k: 1.2, rx: -.32 * kn + .12 * turn, ry: .12 + .0 * turn, rz: .12 * turn * Math.sin(t * 9) });
    S.key.position.set(x + 3, 4, 8); return { pos: V(x - .9, 1.3, 9.9 - .22 * t), look: V(x, 2.75, .3), mm: 46, f: .03, focus: V(x, 1.8, .8) }; } },
];
let acct = 0; for (const s of shots) { s.t0 = acct; acct += s.d; } const TOTAL = acct;
// حركة القطع: كل قطع له اتجاه (يطلع بسرعة ويدخل من نفس الاتجاه)
const WH = [null, [0, 1], [-1, 0], [-1, 0], [-1, 0], [0, -1], [-1, 0], [0, 1], null, [0, -1]];
// الكلام: [سطر, حجم, لون, y] مع وقت البداية
const W1 = '#ffffff', OR = '#ff8a2a'; const TX = [
  [0, 5 * B, [['منو يكمّلها؟', 84, W1, 300], ['ناصفة حلاوة…', 150, OR, 440]], -.5],
  [shots[1].t0 + .1, 4.8 * B, [['كيس واحد', 128, OR, 300], ['بيلف البحرين كلها الليلة', 86, W1, 425]]],
  [shots[2].t0 + .1, 2.8 * B, [['يدق الباب…', 120, W1, 290]]], [shots[3].t0 + .08, 3.9 * B, [['وتنزل الحلاوة!', 120, OR, 290]]],
  [shots[5].t0 + .1, 4.8 * B, [['بس الكيس', 92, W1, 290], ['قام يكبر…', 145, OR, 425]]],
  ...ROW.slice(3).map((n, i) => [shots[6].t0 + i * B + (i ? .12 : .03), B - .1, [[n + '!', 150, i % 2 ? OR : W1, 300]], -.2]),
  [shots[7].t0 + .1, 4.8 * B, [['وين بينفجر؟', 150, W1, 330]]], [shots[8].t0 + 1.05, 2.5, [['على النبي', 130, W1, 285], ['صلاوة', 185, OR, 480]]],
  [shots[9].t0 + .1, 6 * B - .1, [['ما ذكرنا منطقتك؟', 104, W1, 290], ['اكتبها تحت', 140, OR, 425]]] ];
function text(t) { for (const pass of [0, 1]) for (const [t0, d, lines, pre = 0] of TX) { const q = t - t0; if (q < 0 || q > d) continue; let n = 0; const fade = 1 - ss(d - .1, d, q); for (const [s, size, col, y] of lines) { ctx.font = `800 ${size}px Baloo`; ctx.textBaseline = 'middle'; ctx.textAlign = 'center'; ctx.direction = 'rtl'; ctx.lineJoin = 'round'; const ws = s.split(' '), sp = size * .26, w = ws.map(x => ctx.measureText(x).width), tot = w.reduce((a, b) => a + b, 0) + sp * (ws.length - 1), fit = Math.min(1, 900 / tot); let x = 540 + tot * fit / 2;
  ws.forEach((wd, i) => { const p = (q - pre - n++ * .11) / .2, cx = x - w[i] * fit / 2; x -= (w[i] + sp) * fit; if (p <= 0) return; const k = back(p) * fit; ctx.save(); ctx.globalAlpha = Math.min(1, p * 3) * fade; ctx.translate(cx, y + (1 - eOut(p)) * 40); ctx.scale(k, k); if (!pass) { ctx.shadowColor = 'rgba(5,10,28,.6)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 8; ctx.strokeStyle = '#0a1633'; ctx.lineWidth = size * .17; ctx.strokeText(wd, 0, 0); } else { ctx.fillStyle = col; ctx.fillText(wd, 0, 0); } ctx.restore(); }); } }
  const qa = t - shots[9].t0 - 1; if (qa > 0) { const p = back(qa / .25), y = 1500 + 22 * Math.sin(qa * 9); ctx.save(); ctx.translate(215, y); ctx.scale(p * 1.15, p * 1.15); ctx.beginPath(); ctx.moveTo(-34, -75); ctx.lineTo(34, -75); ctx.lineTo(34, 5); ctx.lineTo(82, 5); ctx.lineTo(0, 92); ctx.lineTo(-82, 5); ctx.lineTo(-34, 5); ctx.closePath(); ctx.lineJoin = 'round'; ctx.strokeStyle = '#0a1633'; ctx.lineWidth = 26; ctx.stroke(); ctx.fillStyle = OR; ctx.fill(); ctx.restore(); } }

const cam = new THREE.PerspectiveCamera(40, W / H, .1, 300);
const one = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }), acc = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const addQ = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: one.texture }, k: { value: 1 } }, vertexShader: VS, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, transparent: true, fragmentShader: 'varying vec2 v;uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(t,v).rgb,vec3(30.))*k,k);}' }));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .2, .55, 1.2);
const grade = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: acc.texture }, E: { value: 1 }, K: { value: 1 } }, vertexShader: VS, depthTest: false, fragmentShader: `varying vec2 v;uniform sampler2D t;uniform float E,K;vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
  void main(){vec3 c=aces(texture2D(t,v).rgb*E*.8);float l=dot(c,vec3(.2126,.7152,.0722));c+=K*mix(vec3(-.01,.003,.028),vec3(.03,.008,-.026),smoothstep(.05,.6,l));c=mix(vec3(l),c,1.14);c=mix(c,c*c*(3.-2.*c),.3);vec2 d=v-.5;c*=1.-.65*dot(d,d);c=pow(max(c,0.),vec3(1./2.2));c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)*.022;gl_FragColor=vec4(c,1.);}` }));
const FPS = 30, SHUT = .5;
window.seek = T => { let i = shots.findIndex(s => T < s.t0 + s.d - 1e-6); if (i < 0) i = shots.length - 1; const sh = shots[i], S = get(sh.k); let C; U.uWet.value = S.wet; U.uSea.value = S.sea; renderer.setRenderTarget(acc); renderer.setClearColor(0, 0); renderer.clear();
  for (let n = 0; n < N; n++) { const t = Math.max(0, Math.min(sh.d - 1e-4, T - sh.t0 + (n + halton(n + 1, 11)) / N * SHUT / FPS)); C = sh.f(S, t); U.uHero.value.set(...S.hero); cam.fov = 2 * Math.atan(18 / C.mm) * 180 / Math.PI;
    cam.position.copy(C.pos); cam.lookAt(C.look); const wi = WH[i], wo = WH[i + 1], ki = wi ? (1 - C01(t / .14)) ** 2 : 0, ko = wo ? C01(1 - (sh.d - t) / .12) ** 2 : 0; cam.rotateY(-.42 * ((wo?.[0] ?? 0) * ko - (wi?.[0] ?? 0) * ki)); cam.rotateX(.5 * ((wo?.[1] ?? 0) * ko - (wi?.[1] ?? 0) * ki)); cam.updateMatrixWorld();
    const fd = -C.focus.clone().applyMatrix4(cam.matrixWorldInverse.copy(cam.matrixWorld).invert()).z;
    const R = V().setFromMatrixColumn(cam.matrixWorld, 0), Up = V().setFromMatrixColumn(cam.matrixWorld, 1), r = Math.sqrt(halton(n + 1, 2)) * C.f, a = halton(n + 1, 3) * Math.PI * 2, ox = Math.cos(a) * r, oy = Math.sin(a) * r;
    cam.position.addScaledVector(R, ox).addScaledVector(Up, oy); cam.updateProjectionMatrix(); const P = cam.projectionMatrix.elements, hh = Math.tan(cam.fov * Math.PI / 360) * fd;
    P[8] += -ox / (hh * W / H) + (halton(n + 1, 5) - .5) * 2 / W; P[9] += -oy / hh + (halton(n + 1, 7) - .5) * 2 / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld(); U.uSeed.value = n * 1.37;
    if (S.wet) { S.g.visible = false; const bg = S.s.background; S.s.background = S.s.fog.color; renderer.setRenderTarget(null); mirror.onBeforeRender(renderer, S.s, cam); S.s.background = bg; S.g.visible = true; U.uMat.value.copy(mirror.material.uniforms.textureMatrix.value).multiply(mirror.matrixWorld.clone().invert()); }
    renderer.setRenderTarget(one); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(S.s, cam); renderer.autoClear = false; renderer.setRenderTarget(acc); addQ.material.uniforms.k.value = 1 / N; addQ.render(renderer); renderer.autoClear = true; }
  bloom.strength = S.bloom; bloom.render(renderer, null, acc, 0, false); grade.material.uniforms.E.value = S.exp; grade.material.uniforms.K.value = S.warm; renderer.setRenderTarget(null); grade.render(renderer); ctx.imageSmoothingQuality = 'high'; ctx.drawImage(renderer.domElement, 0, 0, 1080, 1920);
  const fl = T - shots[8].t0 - .3; if (fl >= 0 && fl < .2) { ctx.fillStyle = `rgba(255,246,222,${.75 * (1 - fl / .2) ** 2})`; ctx.fillRect(0, 0, 1080, 1920); } text(T); };
window.info = { total: TOTAL, fps: FPS, shots: shots.map(s => [s.t0, s.d]), beat: B, doors: DOOR }; window.ready = true;
