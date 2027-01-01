// المحرك: كل فريم = معدل عينات كثيرة، كل عينة وقتها ومكان عدستها يختلفون شوي.
// هذا يعطي Motion Blur وعزل عدسة وحواف ناعمة وانعكاس مبلّل حقيقي، مو فلاتر.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import cfg from './config.js';
import { buildSubject } from './subject.js';

const q = new URLSearchParams(location.search);
const [W, H] = cfg.size, N = +(q.get('samples') || cfg.samples);
const out = document.getElementById('out'); out.width = W; out.height = H;
const ctx = out.getContext('2d');
const font = new FontFace('Baloo', 'url(fonts/BalooBhaijaan2.ttf)', { weight: '400 800' });
document.fonts.add(await font.load());

const renderer = new THREE.WebGLRenderer({ preserveDrawingBuffer: true });
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.toneMapping = THREE.NoToneMapping;
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;

// عشوائي ثابت: نفس الفريم يطلع نفس الصورة دايماً
const rng = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const canvasTex = (w, h, draw, srgb = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const textTex = (s, fg, bg, w = 512, h = 192) => canvasTex(w, h, (c) => {
  c.fillStyle = bg; c.fillRect(0, 0, w, h); c.fillStyle = fg; c.font = `800 ${h * .62}px Baloo`;
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.direction = 'rtl'; c.fillText(s, w / 2, h * .54, w * .9);
});

const scene = new THREE.Scene(), world = new THREE.Group(); scene.add(world);
const subject = await buildSubject(cfg, { plate: textTex(cfg.plate, '#111', '#eee', 512, 128) });
scene.add(subject.group);

// ---------- الشارع والمباني ----------
const LOOP = 96, movers = [];
const mover = (o, z) => { o.userData.z = z; movers.push(o); world.add(o); return o; };
const R = rng(7), night = [], ngt = (m, v) => { night.push([m, v]); return m; };
const windowsTex = (seed) => {
  const mk = lit => canvasTex(256, 512, (c, w, h) => {
    const r = rng(seed); c.fillStyle = lit ? '#000' : '#8b8377'; c.fillRect(0, 0, w, h);
    for (let y = 0; y < 16; y++) for (let x = 0; x < 6; x++) {
      const on = r() > .68, warm = r();
      c.fillStyle = lit ? (on ? `hsl(${24 + warm * 16} ${75 - warm * 30}% ${18 + warm * 34}%)` : '#020304') : '#26313c';
      c.fillRect(x * 42 + 10, y * 32 + 7, 26, 19);
      if (!lit) { c.fillStyle = '#a89f92'; c.fillRect(x * 42 + 6, y * 32 + 27, 34, 3); }
    }
  }, true);
  return [mk(false), mk(true)];
};
const sets = [1, 2, 3].map(windowsTex); sets.flat().forEach(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1.5, 1); });
const stone = new THREE.MeshStandardMaterial({ color: '#6f675d', roughness: .85 });
const B = (w, h, d, m) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.castShadow = o.receiveShadow = true; return o; };
for (const side of [-1, 1]) for (let i = 0; i < 8; i++) {
  const g = new THREE.Group(), h = 9 + R() * 17, [day, lit] = sets[i % 3];
  const wall = ngt(new THREE.MeshStandardMaterial({ map: day, emissiveMap: lit, emissive: '#fff', emissiveIntensity: 0, roughness: .8 }), 1.1);
  const t = B(9, h, 11, wall); t.position.set(side * 14, h / 2 + 4, 0); g.add(t);
  const base = B(9.6, 4, 11.4, stone); base.position.set(side * 14, 2, 0); g.add(base);
  const [txt, col] = cfg.signs[(i * 2 + (side > 0 ? 1 : 0)) % cfg.signs.length];
  const shop = new THREE.Mesh(new THREE.PlaneGeometry(9.5, 2.3), ngt(new THREE.MeshStandardMaterial({ color: '#39434d', emissive: '#ffb56b', emissiveMap: shopTex(i), emissiveIntensity: .15, roughness: .15 }), 1.5));
  shop.position.set(side * 9.15, 1.45, 0); shop.rotation.y = -side * Math.PI / 2; g.add(shop);
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(5.4, 1.5), ngt(new THREE.MeshStandardMaterial({ color: '#000', emissive: '#fff', emissiveMap: textTex(txt, col, '#08090c', 512, 142), emissiveIntensity: .9 }), 3));
  sg.position.set(side * 9.1, 3.35, 0); sg.rotation.y = -side * Math.PI / 2; g.add(sg);
  const bl = new THREE.Group(), face = new THREE.Mesh(new THREE.PlaneGeometry(1.9, .8), sg.material); // لوحة طالعة تواجه الكاميرا
  face.position.set(side * 7.9, 4.6, 5.3); bl.add(face); g.add(bl);
  mover(g, i * 12);
}
function shopTex(i) {
  return canvasTex(512, 128, (c, w, h) => { const r = rng(i + 40);
    c.fillStyle = '#1a1009'; c.fillRect(0, 0, w, h);
    for (let x = 0; x < 6; x++) { const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#fff3da'); g.addColorStop(1, '#6b3a14'); c.fillStyle = g; c.fillRect(x * 86 + 5, 8, 74, h - 12);
      for (let k = 0; k < 7; k++) { c.fillStyle = `hsla(${r() * 50} 50% ${15 + r() * 30}% / .75)`; c.fillRect(x * 86 + 8 + r() * 56, 45 + r() * 50, 6 + r() * 14, 12 + r() * 30); } } });
}
// أعمدة إنارة ونخل وزينة لمبات
const pole = new THREE.MeshStandardMaterial({ color: '#23262b', roughness: .45, metalness: .8 });
const bulb = ngt(new THREE.MeshStandardMaterial({ color: '#fff', emissive: '#ffc27a', emissiveIntensity: 0 }), 12);
const trunk = new THREE.MeshStandardMaterial({ color: '#5c4630', roughness: .95 });
const leaf = new THREE.MeshStandardMaterial({ color: '#2d5a2c', roughness: .7, side: THREE.DoubleSide });
const frond = new THREE.PlaneGeometry(.42, 2.5, 2, 8); { const p = frond.attributes.position; for (let i = 0; i < p.count; i++) { const k = (p.getY(i) + 1.25) / 2.5, e = Math.sin(Math.PI * Math.min(1, k * .92 + .08)); p.setXYZ(i, p.getX(i) * e, .55 * k - 1.5 * k * k - Math.abs(p.getX(i)) * .5, k * 2.3); } frond.computeVertexNormals(); }
const bulbs = new THREE.InstancedMesh(new THREE.SphereGeometry(.05, 8, 6), bulb, 8 * 26);
for (let i = 0; i < 8; i++) for (const s of [-1, 1]) {
  const g = new THREE.Group(), x = s * 6.3;
  const p = new THREE.Mesh(new THREE.CylinderGeometry(.06, .1, 7, 12), pole); p.position.set(x, 3.5, 0); g.add(p);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(1.5, .07, .1), pole); arm.position.set(x - s * .7, 6.95, 0); g.add(arm);
  const l = new THREE.Mesh(new THREE.BoxGeometry(.6, .05, .2), bulb); l.position.set(x - s * 1.2, 6.89, 0); g.add(l);
  const pt = new THREE.Mesh(new THREE.CylinderGeometry(.13, .2, 5, 12), trunk); pt.position.set(s * 7.4, 2.5, 6); g.add(pt);
  for (let k = 0; k < 15; k++) { const f = new THREE.Mesh(frond, leaf); f.position.set(s * 7.4, 4.95, 6); f.rotation.set(0, k * 2.4, 0); f.rotateX(-.5 + (k % 3) * .35); f.castShadow = true; g.add(f); }
  mover(g, i * 12 + 6);
}
{ const g = new THREE.Group(), m = new THREE.Matrix4(); let n = 0;
  for (let i = 0; i < 8; i++) for (let k = 0; k < 26; k++) { const u = k / 25 * 2 - 1; m.setPosition(u * 6.2, 5.2 + 1.5 * u * u, 0); bulbs.setMatrixAt(n++, m); }
  // كل سلك لمبات يتحرك بروحه: تتحدث المصفوفة في place()
  g.add(bulbs); world.add(g); bulbs.frustumCulled = false; }
// سيارات بعيدة: ليتات حمر وبيض
const white = ngt(new THREE.MeshStandardMaterial({ emissive: '#fff0d8', emissiveIntensity: 1 }), 14), redL = ngt(new THREE.MeshStandardMaterial({ emissive: '#ff1c10', emissiveIntensity: 1 }), 9);
const traffic = [];
for (let i = 0; i < 7; i++) {
  const g = new THREE.Group(), on = i % 2, m = new THREE.MeshStandardMaterial({ color: ['#c9ccd1', '#22262c', '#7d1d1d', '#e8e8e8'][i % 4], roughness: .3, metalness: .4 });
  const a = B(1.75, .6, 4.2, m); a.position.y = .65; const b = B(1.5, .5, 2.1, m); b.position.set(0, 1.18, -.2); g.add(a, b);
  for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.BoxGeometry(.3, .14, .04), on ? white : redL); l.position.set(s * .62, .75, 2.13); g.add(l); }
  g.position.x = on ? 3.9 : -3.9; g.userData = { z: -18 - i * 9, v: on ? -1.5 : 1 }; traffic.push(g); scene.add(g);
}
// رصيف
const curb = new THREE.Mesh(new THREE.BoxGeometry(4, .16, 260), new THREE.MeshStandardMaterial({ color: '#77736c', roughness: .7 }));
for (const s of [-1, 1]) { const c = curb.clone(); c.position.set(s * 8, .08, -60); c.receiveShadow = true; scene.add(c); }

// ---------- القار: خشونة، خطوط، برك ماي، وانعكاس حقيقي ----------
const mirror = new Reflector(new THREE.PlaneGeometry(1, 1), { textureWidth: W >> 1, textureHeight: H >> 1, clipBias: .002, multisample: 0 });
mirror.rotation.x = -Math.PI / 2; mirror.updateMatrixWorld();
const U = { uMirror: { value: mirror.getRenderTarget().texture }, uMat: { value: new THREE.Matrix4() }, uWet: { value: 0 }, uScroll: { value: 0 }, uSeed: { value: 0 } };
const roadMat = new THREE.MeshStandardMaterial({ color: '#4a4b4f', roughness: .9 });
roadMat.onBeforeCompile = s => {
  Object.assign(s.uniforms, U);
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
    varying vec3 vW; uniform sampler2D uMirror; uniform mat4 uMat; uniform float uWet,uScroll,uSeed;
    float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
    float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
    float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+7.1;a*=.5;}return s;}
    vec2 rp(){return vec2(vW.x,mod(vW.z+uScroll,960.));}
    float puddle(){return smoothstep(.44,.6,fbm(rp()*vec2(.55,.3)+3.))*uWet;}`)
  .replace('#include <color_fragment>', `#include <color_fragment>
    vec2 P=rp(); float pud=puddle(), gr=vn(P*55.)*.5+vn(P*130.)*.5;
    diffuseColor.rgb*=mix(.55,1.35,gr)*(.8+.4*fbm(P*.7));
    float dash=step(fract(P.y/6.),.5), lane=max(smoothstep(.07,.05,abs(abs(P.x)-1.95))*dash, smoothstep(.07,.05,abs(abs(P.x)-5.6)));
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62),lane*(.55+.45*gr)); diffuseColor.rgb*=mix(1.,.42,uWet*.6+pud*.4);`)
  .replace('#include <roughnessmap_fragment>', `float roughnessFactor=mix(mix(.92,.5,uWet),.08,pud);`)
  .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
    reflectedLight.directSpecular*=mix(1.,.12,uWet); reflectedLight.indirectSpecular*=mix(1.,.06,uWet);
    float ao=mix(.12,1.,smoothstep(-.25,.55,length(max(abs(vW.xz-vec2(0.,-.03))-vec2(.72,1.95),0.))-.12)); reflectedLight.directDiffuse*=ao; reflectedLight.indirectDiffuse*=ao; reflectedLight.indirectSpecular*=ao;`) // الانعكاس من المراية، مو من اللمبات
  .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
    if(uWet>0.){ vec4 m=uMat*vec4(vW,1.); vec2 uv=m.xy/m.w; vec3 V=normalize(cameraPosition-vW);
      float a=h21(gl_FragCoord.xy*.731+uSeed*17.3), b=h21(gl_FragCoord.yx*.517+uSeed*9.1+3.);
      float sp=mix(.05,.004,pud); uv+=vec2((a-.5)*sp*.35,(b-.5)*sp*2.2)+(gr-.5)*.01*(1.-pud);
      float fr=.04+.96*pow(1.-max(V.y,0.),5.); vec3 r=min(texture2D(uMirror,clamp(uv,0.001,.999)).rgb,vec3(7.));
      totalEmissiveRadiance+=r*mix(.26,.95,pud)*mix(.55,1.,fr)*uWet; }`);
};
const road = new THREE.Mesh(new THREE.PlaneGeometry(12, 260), roadMat); road.rotation.x = -Math.PI / 2; road.position.z = -60; road.receiveShadow = true; scene.add(road);

// ---------- الإضاءة ----------
const sky = new THREE.HemisphereLight('#cfe4ff', '#6a5a48', 1); scene.add(sky);
const sun = new THREE.DirectionalLight('#fff', 1); sun.position.set(-9, 14, 10); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024);
Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 45 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; scene.add(sun);
const lamps = [0, 1, 2, 3].map(i => { const l = new THREE.PointLight(i % 2 ? '#ffb066' : '#ffc98a', 0, 22, 1.7); scene.add(l); return l; });
const rim = new THREE.SpotLight('#7fb4ff', 0, 40, .7, .8, 1.4); rim.position.set(6, 6, -8); scene.add(rim, rim.target);
const key = new THREE.SpotLight('#ffb37a', 0, 40, .6, .9, 1.4); key.position.set(-7, 4.5, 8); scene.add(key, key.target);

// بيئة الانعكاس: استوديو بسيط، نهاري وليلي
const pm = new THREE.PMREMGenerator(renderer);
const envOf = (bg, list) => { const s = new THREE.Scene(); s.background = new THREE.Color(bg);
  for (const [c, i, x, y, z, w, h] of list) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); }
  return pm.fromScene(s, .015).texture; };
const envDay = envOf('#8fb0d0', [['#ffffff', 5, 0, 14, 2, 26, 26], ['#fff2dd', 9, -12, 9, 8, 7, 7], ['#4d463d', 1, 0, -9, 0, 60, 60], ['#7d7468', 1, 13, 1, 0, 40, 9], ['#7d7468', 1, -13, 1, 0, 40, 9]]);
const strips = []; for (let i = 0; i < 9; i++) for (const s of [-1, 1]) strips.push([cfg.signs[(i + (s > 0 ? 3 : 0)) % cfg.signs.length][1], 7, s * 10, 1.6 + (i % 3) * 1.2, -18 + i * 4.5, 2.6, .7], ['#ffc27a', 22, s * 5, 8, -18 + i * 4.5, .9, .35]);
const envNight = envOf('#070b16', [...strips, ['#050505', 1, 0, -9, 0, 60, 60], ['#31456e', 1.2, 0, 15, 0, 30, 12]]);

// ---------- الضوء المرئي في الضباب ----------
const beamMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  uniforms: { uT: { value: 0 }, uI: { value: 1 }, uC: { value: new THREE.Color('#ffdcae') } },
  vertexShader: `varying vec3 vP,vN,vV;void main(){vP=position;vec4 m=modelViewMatrix*vec4(position,1.);vN=normalMatrix*normal;vV=-m.xyz;gl_Position=projectionMatrix*m;}`,
  fragmentShader: `varying vec3 vP,vN,vV;uniform float uT,uI;uniform vec3 uC;
   float h(vec3 p){return fract(sin(dot(p,vec3(12.98,78.23,37.7)))*43758.5);}
   float n(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
   void main(){float d=clamp(-vP.y,0.,1.);float e=pow(abs(dot(normalize(vN),normalize(vV))),2.2);float f=pow(1.-d,2.4)*smoothstep(0.,.02,d);
   gl_FragColor=vec4(uC*uI*e*f*(.55+.9*n(vec3(vP.xz*3.,vP.y*5.+uT*1.6))),1.);}` });
const coneGeo = new THREE.ConeGeometry(1, 1, 48, 24, true); coneGeo.translate(0, -.5, 0); // الرأس عند الليت
const beams = new THREE.Group();
for (const p of subject.headlights) { const c = new THREE.Mesh(coneGeo, beamMat); c.scale.set(.95, 5.5, .95); c.position.copy(p); c.rotation.x = -Math.PI / 2 - .09; c.rotation.z = 0; beams.add(c); }
subject.group.add(beams);
const lampMat = beamMat.clone(); lampMat.uniforms.uI.value = .5; lampMat.uniforms.uC.value.set('#ffb566');
for (let i = 0; i < 8; i++) for (const s of [-1, 1]) { const c = new THREE.Mesh(coneGeo, lampMat); c.scale.set(2.1, 6.8, 2.1); c.position.set(s * 5.1, 6.85, 0); c.userData.beam = 1; mover(c, i * 12 + 6); }

// ---------- الكرتوني (قبل) ----------
const flatCache = new Map(), origMat = new Map();
const flat = m => { if (!flatCache.has(m)) { const c = m.color ? m.color.clone() : new THREE.Color('#888'); if (m.map) c.set(['#f2a65a', '#8fc7d8', '#c9a0dc', '#f4d06f'][flatCache.size % 4]); flatCache.set(m, new THREE.MeshLambertMaterial({ color: c, side: m.side })); } return flatCache.get(m); };
scene.traverse(o => { if (o.isMesh && !o.material.isShaderMaterial) origMat.set(o, o.material); });
const setFlat = on => origMat.forEach((m, o) => { o.material = on ? (Array.isArray(m) ? m.map(flat) : flat(m)) : m; });

// ---------- الكاميرا ----------
const cam = new THREE.PerspectiveCamera(50, W / H, .1, 300);
const fovOf = mm => 2 * Math.atan(18 / mm) * 180 / Math.PI; // فل فريم بالطول
let mirrorCam = cam;

function place(t, L) {
  const d = t * cfg.speed;
  for (const o of movers) o.position.z = 22 - (((o.userData.z + d) % LOOP) + LOOP) % LOOP;
  const m = new THREE.Matrix4(); let n = 0;
  for (let i = 0; i < 8; i++) { const z = 22 - (((i * 12 + 1 + d) % LOOP) + LOOP) % LOOP; for (let k = 0; k < 26; k++) { const u = k / 25 * 2 - 1; m.setPosition(u * 6.2, 5.2 + 1.5 * u * u, z); bulbs.setMatrixAt(n++, m); } }
  bulbs.instanceMatrix.needsUpdate = true;
  lamps.forEach((l, i) => l.position.set(i % 2 ? 5 : -5, 6.6, 16 - (((Math.floor(i / 2) * 12 + 6 + d) % 24) + 24) % 24));
  for (const c of traffic) c.position.z = -14 - ((-c.userData.z - 14 + c.userData.v * t * 4) % 70 + 70) % 70;
  U.uScroll.value = d;
  for (const w of subject.wheels) w.rotation.x = d / subject.radius;  // الكفر يلف على قد المسافة بالضبط
  subject.group.position.y = L >= 5 ? .008 * Math.sin(t * 9) + .005 * Math.sin(t * 23) : 0;
  subject.group.rotation.x = L >= 5 ? .0035 * Math.sin(t * 7.3) : 0;
  scene.environmentRotation.y = L >= 2 ? t * .12 : 0;
  beamMat.uniforms.uT.value = t;
  // تصوير: سيارة تصوير تمشي جدامها، وهزة يد خفيفة
  const long = L >= 4, sh = L >= 5 ? 1 : 0, mm = long ? cfg.lens.mm : 35, k = long ? 2.3 : 1;
  cam.fov = fovOf(mm); const a = long ? -.27 + .012 * (t - 6) : -.5 + .02 * t, r = 8.6 * k;
  cam.position.set(Math.sin(a) * r + sh * .012 * Math.sin(t * 5.1), (long ? 1.25 : 1.6) + sh * .009 * Math.sin(t * 6.7 + 1), Math.cos(a) * r);
  return new THREE.Vector3(.05, long ? 1.75 : 1.7, .6);
}

function setLevel(L) {
  const nightOn = L >= 2; setFlat(L === 0);
  scene.environment = L === 0 ? null : nightOn ? envNight : envDay; scene.environmentIntensity = nightOn ? .6 : .6;
  const bg = L === 0 ? '#7db8ee' : nightOn ? (L >= 3 ? '#1b2031' : '#0a0f1e') : '#a9c0d6';
  scene.background = new THREE.Color(bg);
  scene.fog = L >= 3 ? new THREE.FogExp2('#1b2031', cfg.fog) : L >= 1 ? new THREE.FogExp2(bg, .006) : null;
  sky.intensity = L === 0 ? 2.2 : nightOn ? .25 : .9; sun.intensity = L === 0 ? 2 : nightOn ? .35 : 2.6;
  sun.color.set(nightOn ? '#8fb2ff' : '#fff0da');
  lamps.forEach(l => l.intensity = nightOn ? 34 : 0); rim.intensity = nightOn ? 60 : 0; key.intensity = nightOn ? 55 : 0;
  night.forEach(([m, v]) => { m.userData.day ??= m.emissiveIntensity; m.emissiveIntensity = nightOn ? v : m.userData.day; });
  U.uWet.value = nightOn ? cfg.rain : 0;
  beams.visible = L >= 3; movers.forEach(o => { if (o.userData.beam) o.visible = L >= 3; });
}

// ---------- تجميع العينات + بلوم + ألوان ----------
const rt = () => new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
const one = rt(), acc = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const addQ = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: one.texture }, k: { value: 1 } }, vertexShader: VS, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, transparent: true,
  fragmentShader: 'varying vec2 v;uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(t,v).rgb,vec3(40.))*k,k);}' }));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .3, .55, 1.3);
const grade = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: acc.texture }, L: { value: 0 }, T: { value: 0 }, E: { value: 1 } }, vertexShader: VS, depthTest: false,
  fragmentShader: `varying vec2 v;uniform sampler2D t;uniform float L,T,E;
  vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
  float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+T*7.)*43758.5453);}
  void main(){vec3 c=texture2D(t,v).rgb*E; c=L<.5?clamp(c,0.,1.):aces(c);
   if(L>5.5){float l=dot(c,vec3(.2126,.7152,.0722)); c+=mix(vec3(-.012,.004,.032),vec3(.035,.008,-.03),smoothstep(.05,.6,l)); c=mix(vec3(l),c,1.1);
     c=mix(c,c*c*(3.-2.*c),.35); vec2 d=v-.5; c*=1.-.75*dot(d,d);}
   c=pow(max(c,0.),vec3(1./2.2)); if(L>5.5)c+=(h(gl_FragCoord.xy)-.5)*.028; gl_FragColor=vec4(c,1.);}` }));

function shot(t, L) {
  setLevel(L);
  const n = L === 0 ? Math.min(N, 4) : N, blur = L >= 5 ? cfg.shutter / cfg.fps : 0;
  const ap = L >= 4 ? cfg.lens.mm / 1000 / cfg.lens.f / 2 * cfg.lens.boost : 0;
  renderer.setRenderTarget(acc); renderer.setClearColor(0, 0); renderer.clear();
  for (let i = 0; i < n; i++) {
    const look = place(t + blur * ((i + .5) / n - .5), L);
    cam.lookAt(look); cam.updateMatrixWorld();
    const focus = cam.position.distanceTo(new THREE.Vector3(0, 1, 2)), right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0), up = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1);
    const r = Math.sqrt(halton(i + 1, 2)) * ap, a = halton(i + 1, 3) * Math.PI * 2, ox = Math.cos(a) * r, oy = Math.sin(a) * r;
    cam.position.addScaledVector(right, ox).addScaledVector(up, oy); // إزاحة العدسة مع ثبات مستوى الفوكس
    cam.updateProjectionMatrix();
    const near = cam.near / focus, hh = Math.tan(cam.fov * Math.PI / 360) * cam.near, P = cam.projectionMatrix.elements;
    P[8] += -ox * near / (hh * W / H) + (halton(i + 1, 5) - .5) * 2 / W; P[9] += -oy * near / hh + (halton(i + 1, 7) - .5) * 2 / H;
    cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld();
    U.uSeed.value = i * 1.37 + t;
    if (L >= 2) {
      road.visible = false; renderer.setRenderTarget(null); mirror.onBeforeRender(renderer, scene, cam); road.visible = true;
      U.uMat.value.copy(mirror.material.uniforms.textureMatrix.value).multiply(mirror.matrixWorld.clone().invert());
    }
    renderer.setRenderTarget(one); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, cam);
    renderer.autoClear = false; renderer.setRenderTarget(acc); addQ.material.uniforms.k.value = 1 / n; addQ.render(renderer); renderer.autoClear = true;
  }
  if (L >= 2) { bloom.strength = L >= 3 ? .2 : .12; bloom.render(renderer, null, acc, 0, false); }
  grade.material.uniforms.L.value = L; grade.material.uniforms.T.value = t; grade.material.uniforms.E.value = L === 0 ? .8 : L === 1 ? .8 : .95;
  renderer.setRenderTarget(null); grade.render(renderer);
  return renderer.domElement;
}

// ---------- المونتاج: مسحة بين المستويات وكرت الكلام ----------
const starts = []; let total = 0; for (const s of cfg.scenes) { starts.push(total); total += s.dur; }
const WIPE = .4, ease = x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2;
window.seek = (t, plain) => {
  let i = starts.findLastIndex(s => t >= s - 1e-6); const s = cfg.scenes[i], lt = t - starts[i];
  const wiping = i > 0 && lt < WIPE && cfg.scenes[i - 1].level !== s.level;
  if (wiping) ctx.drawImage(shot(t, cfg.scenes[i - 1].level), 0, 0);
  const x = wiping ? ease(lt / WIPE) * W : W;
  const c = shot(t, s.level); ctx.save(); ctx.beginPath(); ctx.rect(0, 0, x, H); ctx.clip(); ctx.drawImage(c, 0, 0); ctx.restore();
  if (wiping) { ctx.save(); ctx.shadowColor = cfg.paint; ctx.shadowBlur = 24; ctx.fillStyle = '#fff'; ctx.fillRect(x - 2, 0, 4, H); ctx.restore(); }
  if (s.text && !plain) {
    const a = Math.min(1, Math.max(0, lt / .25)), y = H * .2 - (1 - a) * 18; ctx.save(); ctx.globalAlpha = a;
    ctx.font = `700 ${W * .058}px Baloo`; ctx.direction = 'rtl'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const w = ctx.measureText(s.text).width + W * .09, h = W * .115; ctx.shadowColor = '#0006'; ctx.shadowBlur = 20;
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.roundRect(W / 2 - w / 2, y - h / 2, w, h, h * .32); ctx.fill(); ctx.shadowBlur = 0; ctx.fillStyle = '#0b1b3a'; ctx.fillText(s.text, W / 2, y + h * .05); ctx.restore();
  }
  return total;
};
window.still = (t, L) => { ctx.drawImage(shot(t, L), 0, 0); };
window.info = { total, fps: cfg.fps, wipes: starts.slice(1) };
window.ready = true;
if (!q.has('render')) { const t0 = performance.now(); const loop = () => { window.seek(((performance.now() - t0) / 1000) % total); requestAnimationFrame(loop); }; loop(); }
