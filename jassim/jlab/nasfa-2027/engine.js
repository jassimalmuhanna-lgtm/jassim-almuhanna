// نفس محرك cinematic-3d (تجميع عينات: عزل + حركة + انعكاس)، بمشهد الفريج.
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
const q = new URLSearchParams(location.search), W = 720, H = 1280, N = +(q.get('samples') || 16);
const out = document.getElementById('out'); out.width = W; out.height = H; const ctx = out.getContext('2d');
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

const looks = [
  // ١: ليل سينمائي
  () => { const L = { sky: skyTex('#050a1c', '#13204a', '#3b3560', 420, [395, 520, 44]), fog: ['#1a2140', .03], hemi: ['#5a78c8', '#2a1a10', .35], sun: ['#8fb0ff', .9, [-5, 14, 6], 12], envI: .55,
      env: envOf('#0a1024', [['#ffb25a', 16, 5, 3, 3, 1, 1.4], ['#ffb25a', 14, -5, 3, 1, 1, 1.4], ['#ffb25a', 10, 4, 3, -5, 1, 1], ['#4a68b8', 1.5, 0, 14, 0, 26, 26], ['#2a1a10', .6, 0, -8, 0, 40, 40]]) }, s = base(L);
    const g = new THREE.Mesh(new THREE.PlaneGeometry(6, 60), groundMat('#8d7a62', 1)); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; g.position.z = -20; s.add(g);
    alley(s, k => k < 9 ? 1 : .12); strings(s, 1.2, 10, 2.7, 4.1, ['#ffbe66']); const b = bag({}); b.scale.setScalar(1.25); b.rotation.y = .12; b.position.y = .0; s.add(b); scatter(s, 26, .95, 0, .25);
    for (const [x, z] of [[2, 1.2], [-2, -.5], [2, -5], [-2, -7]]) { const l = new THREE.PointLight('#ffab55', 13, 11, 1.8); l.position.set(x, 2.3, z); s.add(l); } spot(s, '#ffca8a', 60, [2.2, 3.6, 4.2], [0, .6, 0], .4); spot(s, '#6f95ff', 60, [-1.5, 4, -4], [0, .8, 0], .4);
    return { s, g, wet: .8, sea: 0, hero: [0, 0, .62, 1], pos: V(-.75, .95, 9.6), look: V(0, 1.72, 0), mm: 62, f: .05, focus: V(0, .6, .5), exp: 1.25, bloom: .22, warm: 1 }; },
  // ٢: البحرين مصغّرة على بحر
  () => { const L = { sky: skyTex('#0a1230', '#3a3f86', '#f08a5c', 260, [560, 105, 40]), fog: ['#8a6a8c', .004], hemi: ['#8fa4ff', '#7a5a48', .55], sun: ['#ffa35e', 1.7, [-14, 10, 11], 17], envI: .5,
      env: envOf('#5068a8', [['#ffb27a', 9, -12, 6, 8, 9, 6], ['#dfe8ff', 2.5, 0, 14, 0, 22, 22], ['#25407a', 1, 0, -8, 0, 40, 40]]) }, s = base(L);
    const sea = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), groundMat('#0a4a66', 2)); sea.rotation.x = -Math.PI / 2; sea.position.y = -.5; s.add(sea);
    const sh = new THREE.Shape(), pts = []; for (let i = 0; i < 40; i++) { const a = i / 40 * Math.PI * 2, r = 1 + .07 * Math.sin(a * 3 + 1) + .05 * Math.sin(a * 5); pts.push(new THREE.Vector2(Math.cos(a) * 8.6 * r, Math.sin(a) * 12.5 * r)); } sh.setFromPoints(new THREE.SplineCurve([...pts, pts[0]]).getPoints(200));
    const ig = new THREE.ExtrudeGeometry(sh, { depth: .5, bevelEnabled: true, bevelSize: .5, bevelThickness: .35, bevelSegments: 6 }); const isl = new THREE.Mesh(ig, groundMat('#e6c795', 0)); isl.rotation.x = -Math.PI / 2; isl.position.y = -.85; isl.receiveShadow = true; s.add(isl);
    const rr = rng(4), spots = []; let k = 0; for (const [n, rx, rz] of [[13, 6.6, 9.9], [8, 4.5, 6.3]]) for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2 + (n === 8 ? .4 : .24), x = Math.cos(a) * rx, z = Math.sin(a) * rz; if (z > 4.6 && Math.abs(x) < 3.2) continue; const o = house({ w: 3.9, h: 3.4 + rr() * 1.5, d: 2.6, color: WALLS[k % 5], name: AREAS[k % 14], seed: k + 2, tower: k % 5 === 1, sign: 0 }); o.scale.setScalar(.62); o.position.set(x, 0, z); o.rotation.y = Math.atan2(-x * .35, 1) * -1 * .8; o.userData.light(k % 4 === 3 ? .2 : 1); s.add(o); spots.push([x, z]); k++; }
    for (let i = 0; i < 40; i++) { const a = i * 2.4, x = Math.cos(a) * (3.4 + (i % 4) * 1.45), z = Math.sin(a) * (5 + (i % 4) * 2); const p = palm(3, i); p.scale.setScalar(.6); p.position.set(x, 0, z); if (!(z > 1.5 && Math.abs(x) < 2.6) && !spots.some(h => Math.hypot(h[0] - x, h[1] - z) < 2)) s.add(p); }
    const b = bag({ cloth: '#0f6f78', trim: '#ffb02e' }); b.scale.setScalar(4.1); b.position.set(0, 0, 1.2); b.rotation.y = .1; s.add(b); scatter(s, 34, 2.1, 0, 1.6, 5, 2.4); spot(s, '#ffe2b8', 110, [4, 9, 13], [0, 2, 1], .3); for (let i = 0; i < 5; i++) { const l = new THREE.PointLight('#ffa84f', 16, 8, 1.6), a = i * 1.257 + .5; l.position.set(Math.cos(a) * 4.3, 1.6, Math.sin(a) * 5.6); s.add(l); };
    return { s, g: sea, wet: 0, sea: .75, hero: [0, 1.2, 2, 1], pos: V(-4, 16.5, 39), look: V(0, 3.1, 0), mm: 54, f: .36, focus: V(0, 2.4, 2.6), exp: 1, bloom: .14, warm: .8 }; },
  // ٣: غروب ملوّن، كيس عملاق ومهرجان
  () => { const L = { sky: skyTex('#3b2a7a', '#e0567e', '#ffc061', 60, [250, 330, 46]), fog: ['#f0876e', .016], hemi: ['#ffb7c8', '#8a5a3a', 1.1], sun: ['#ffb56a', 2.7, [6, 9, 12], 14], envI: .8,
      env: envOf('#b0588a', [['#ffc070', 9, 8, 5, 9, 8, 6], ['#ff8fb0', 3, 0, 14, 0, 26, 26], ['#7a4cc0', 2, -12, 4, -4, 10, 8], ['#8a5a3a', 1, 0, -8, 0, 40, 40]]) }, s = base(L);
    const g = new THREE.Mesh(new THREE.PlaneGeometry(6, 60), groundMat('#d9ab78', 0)); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; g.position.z = -20; s.add(g);
    alley(s, () => .8); flags(s, 1.5, 9, 2.7, 4.3); const b = bag({ cloth: '#6a35c9', trim: '#ffb02e' }); b.scale.setScalar(3.3); b.rotation.y = .1; b.position.set(0, .0, -2.2); s.add(b); scatter(s, 60, 1.35, 0, -.6, 6, 1.5);
    const r = rng(20); for (let i = 0; i < 46; i++) { const c = candy(i); c.scale.setScalar(1.7); c.position.set((r() - .5) * 4.6, 2.6 + r() * 4.6, -3.6 + r() * 5.4); c.rotation.set(r() * 6, r() * 6, r() * 6); s.add(c); }
    spot(s, '#fff0dc', 34, [-1.8, 4.6, 6.5], [0, 1.6, -2], .42);
    return { s, g, wet: 0, sea: 0, hero: [0, -2.2, 1.6, 1], pos: V(-.5, 1.15, 9.4), look: V(0, 2.6, -2), mm: 40, f: .03, focus: V(0, 1.6, -1), exp: .95, bloom: .12, warm: .6 }; },
];
const cache = [], cam = new THREE.PerspectiveCamera(40, W / H, .1, 300);
const one = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }), acc = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const addQ = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: one.texture }, k: { value: 1 } }, vertexShader: VS, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false, transparent: true, fragmentShader: 'varying vec2 v;uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(t,v).rgb,vec3(30.))*k,k);}' }));
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .2, .55, 1.2);
const grade = new FullScreenQuad(new THREE.ShaderMaterial({ uniforms: { t: { value: acc.texture }, E: { value: 1 }, K: { value: 1 } }, vertexShader: VS, depthTest: false, fragmentShader: `varying vec2 v;uniform sampler2D t;uniform float E,K;vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
  void main(){vec3 c=aces(texture2D(t,v).rgb*E*.8);float l=dot(c,vec3(.2126,.7152,.0722));c+=K*mix(vec3(-.01,.003,.028),vec3(.03,.008,-.026),smoothstep(.05,.6,l));c=mix(vec3(l),c,1.14);c=mix(c,c*c*(3.-2.*c),.3);vec2 d=v-.5;c*=1.-.65*dot(d,d);c=pow(max(c,0.),vec3(1./2.2));c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)*.022;gl_FragColor=vec4(c,1.);}` }));
window.still = (t, i) => { const S = cache[i] ??= looks[i](); cam.fov = 2 * Math.atan(18 / S.mm) * 180 / Math.PI; U.uWet.value = S.wet; U.uSea.value = S.sea; U.uHero.value.set(...S.hero);
  renderer.setRenderTarget(acc); renderer.setClearColor(0, 0); renderer.clear();
  for (let n = 0; n < N; n++) { cam.position.copy(S.pos); cam.lookAt(S.look); cam.updateMatrixWorld(); const fd = S.focus.clone().applyMatrix4(cam.matrixWorldInverse.copy(cam.matrixWorld).invert()).z * -1;
    const R = V().setFromMatrixColumn(cam.matrixWorld, 0), Up = V().setFromMatrixColumn(cam.matrixWorld, 1), r = Math.sqrt(halton(n + 1, 2)) * S.f, a = halton(n + 1, 3) * Math.PI * 2, ox = Math.cos(a) * r, oy = Math.sin(a) * r;
    cam.position.addScaledVector(R, ox).addScaledVector(Up, oy); cam.updateProjectionMatrix(); const P = cam.projectionMatrix.elements, hh = Math.tan(cam.fov * Math.PI / 360) * fd;
    P[8] += -ox / (hh * W / H) + (halton(n + 1, 5) - .5) * 2 / W; P[9] += -oy / hh + (halton(n + 1, 7) - .5) * 2 / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld(); U.uSeed.value = n * 1.37;
    if (S.wet || S.sea) { S.g.visible = false; mirror.position.y = S.g.position.y; mirror.updateMatrixWorld(); const bg = S.s.background; S.s.background = S.s.fog.color; renderer.setRenderTarget(null); mirror.onBeforeRender(renderer, S.s, cam); S.s.background = bg; S.g.visible = true; U.uMat.value.copy(mirror.material.uniforms.textureMatrix.value).multiply(mirror.matrixWorld.clone().invert()); }
    renderer.setRenderTarget(one); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(S.s, cam); renderer.autoClear = false; renderer.setRenderTarget(acc); addQ.material.uniforms.k.value = 1 / N; addQ.render(renderer); renderer.autoClear = true; }
  bloom.strength = S.bloom; bloom.render(renderer, null, acc, 0, false); grade.material.uniforms.E.value = S.exp; grade.material.uniforms.K.value = S.warm; renderer.setRenderTarget(null); grade.render(renderer); ctx.drawImage(renderer.domElement, 0, 0); };
window.ready = true;
