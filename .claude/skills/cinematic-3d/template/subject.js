// البطل: سيارة مربعة بدون ماركة، مرسومة بالكود. الأمام = ‎+z، والأرض y=0.
// بطل ثاني (منتج)؟ رجّع { group, wheels: [], headlights: [] } بنفس الشكل، أو حط GLB في config.js
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export async function buildSubject(cfg, tex) {
  if (cfg.model) return loadModel(cfg);
  const g = new THREE.Group(), wheels = [];
  const M = {
    paint: new THREE.MeshPhysicalMaterial({ color: cfg.paint, metalness: .35, roughness: .38, clearcoat: 1, clearcoatRoughness: .04 }),
    black: new THREE.MeshStandardMaterial({ color: '#0c0d10', roughness: .6, metalness: .1 }),
    gloss: new THREE.MeshPhysicalMaterial({ color: '#08090c', roughness: .2, clearcoat: 1 }),
    chrome: new THREE.MeshStandardMaterial({ color: '#dfe5ee', roughness: .12, metalness: 1 }),
    glass: new THREE.MeshPhysicalMaterial({ color: '#0a1016', roughness: .04, metalness: 0, clearcoat: 1, envMapIntensity: 1.6 }),
    rubber: new THREE.MeshStandardMaterial({ color: '#0b0b0c', roughness: .88 }),
    lamp: new THREE.MeshStandardMaterial({ color: '#fff', emissive: '#ffe9c8', emissiveIntensity: 5 }),
    amber: new THREE.MeshStandardMaterial({ color: '#ff9a2e', emissive: '#ff7a10', emissiveIntensity: 1.5 }),
    red: new THREE.MeshStandardMaterial({ color: '#900', emissive: '#ff1a10', emissiveIntensity: 4 }),
  };
  const add = (geo, mat, x, y, z, rx = 0, ry = 0, rz = 0, p = g) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
    m.castShadow = m.receiveShadow = true; p.add(m); return m;
  };
  const box = (w, h, d, r = .03) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.01, h / 2.01, d / 2.01));
  const cyl = (r, h, s = 40, r2 = r) => new THREE.CylinderGeometry(r, r2, h, s);

  // الهيكل
  add(box(1.72, .5, 4.3, .06), M.paint, 0, .98, 0);
  add(box(1.5, .3, 3.9, .03), M.black, 0, .62, 0);
  add(box(1.52, .1, 1.3, .05), M.paint, 0, 1.25, 1.38);               // الكبوت
  add(box(.34, .09, 1.2, .04), M.paint, 0, 1.29, 1.38);
  for (const s of [-1, 1]) add(box(.22, .1, 1.25, .045), M.paint, s * .76, 1.24, 1.42); // كتوف الكبوت
  // الكبينة: شبه منحرف
  const sh = new THREE.Shape([[-2.08, 0], [.72, 0], [.5, .68], [-2.03, .68]].map(p => new THREE.Vector2(...p)));
  const cab = new THREE.ExtrudeGeometry(sh, { depth: 1.5, bevelEnabled: true, bevelSize: .05, bevelThickness: .05, bevelSegments: 4 });
  cab.translate(0, 0, -.75);
  add(cab, M.paint, 0, 1.24, 0, 0, -Math.PI / 2, 0);
  add(box(1.5, .05, 2.45, .025), M.paint, 0, 1.985, -.78);
  // الزجاج
  add(box(1.38, .55, .03, .012), M.glass, 0, 1.59, .69, -.314);
  add(box(1.5, .05, .05, .02), M.black, 0, 1.29, .8);
  for (const s of [-1, 1]) {
    for (const [z, w] of [[.06, .78], [-.82, .8], [-1.64, .62]]) add(box(.03, .47, w, .012), M.glass, s * .805, 1.6, z);
    add(box(.035, .07, 3.9, .015), M.black, s * .87, 1.0, -.05);      // خط الحماية
    add(box(.04, .02, 3.9, .008), M.chrome, s * .875, 1.0, -.05);
    for (const z of [.52, -.38, -1.27]) add(box(.012, .5, .014, .004), M.black, s * .862, .99, z);
    for (const z of [-.25, -1.14]) add(box(.04, .035, .17, .015), M.chrome, s * .875, 1.17, z);
    add(box(.16, .08, 2.2, .03), M.black, s * .88, .5, -.03);         // الدعسة
    const mir = add(box(.2, .2, .1, .045), M.gloss, s * 1.0, 1.42, .55);
    add(box(.17, .15, .01, .004), M.chrome, s * 1.0, 1.42, .497);
    add(box(.14, .04, .04, .015), M.black, s * .88, 1.36, .56);
    add(box(.04, .05, 2.3, .02), M.black, s * .66, 2.06, -.78);       // شيال السقف
  }
  for (let i = 0; i < 5; i++) add(box(1.3, .03, .05, .012), M.black, 0, 2.06, .2 - i * .48);
  // الواجهة
  add(box(1.62, .46, .06, .04), M.gloss, 0, 1.0, 2.15);
  add(box(.84, .34, .04, .04), M.chrome, 0, 1.03, 2.18);
  add(box(.79, .29, .05, .03), M.black, 0, 1.03, 2.185);
  for (let i = 0; i < 3; i++) add(box(.79, .03, .04, .012), M.chrome, 0, .94 + i * .09, 2.205);
  add(cyl(.06, .02), M.chrome, 0, 1.03, 2.235, Math.PI / 2);
  const headlights = [];
  for (const s of [-1, 1]) {
    add(cyl(.165, .07), M.chrome, s * .62, 1.03, 2.17, Math.PI / 2);
    add(cyl(.143, .03), M.gloss, s * .62, 1.03, 2.2, Math.PI / 2);
    add(new THREE.TorusGeometry(.112, .014, 12, 48), M.lamp, s * .62, 1.03, 2.22);
    add(cyl(.05, .03), M.lamp, s * .62, 1.03, 2.215, Math.PI / 2);
    add(box(.15, .05, .16, .02), M.amber, s * .76, 1.315, 1.9);
    headlights.push(new THREE.Vector3(s * .62, 1.03, 2.24));
    add(box(.1, .2, .04, .015), M.red, s * .78, .95, -2.17);
  }
  add(box(1.84, .25, .3, .07), M.black, 0, .66, 2.24);
  add(box(1.0, .1, .04, .02), M.chrome, 0, .56, 2.4);
  for (const s of [-1, 1]) add(cyl(.055, .04), M.chrome, s * .68, .66, 2.39, Math.PI / 2);
  add(box(1.8, .22, .24, .06), M.black, 0, .64, -2.22);
  const plate = new THREE.MeshStandardMaterial({ map: tex.plate, roughness: .4 });
  add(box(.5, .125, .015, .006), [plate, plate, plate, plate, plate, plate], 0, .7, 2.4);

  // الكفرات: تاير + نقشة + رنق + ديسك
  const wheel = (x, z, turn = true) => {
    const w = new THREE.Group(), side = Math.sign(x) || 1; w.position.set(x, .41, z);
    const tire = new THREE.LatheGeometry([[.25, -.13], [.36, -.14], [.4, -.12], [.41, -.08], [.41, .08], [.4, .12], [.36, .14], [.25, .13]].map(p => new THREE.Vector2(...p)), 56);
    add(tire, M.rubber, 0, 0, 0, 0, 0, Math.PI / 2, w);
    for (let i = 0; i < 36; i++) { const a = i / 36 * Math.PI * 2; for (const s of [-1, 1]) add(box(.1, .018, .045, .004), M.rubber, s * .065, Math.cos(a + s * .05) * .412, Math.sin(a + s * .05) * .412, a + s * .05, 0, 0, w); }
    add(cyl(.255, .2), M.black, 0, 0, 0, 0, 0, Math.PI / 2, w);
    add(new THREE.TorusGeometry(.25, .018, 12, 56), M.chrome, side * .125, 0, 0, 0, Math.PI / 2, 0, w);
    for (let i = 0; i < 5; i++) { const a = i / 5 * Math.PI * 2; for (const d of [-.13, .13]) add(box(.035, .2, .035, .01), M.chrome, side * .125, Math.cos(a + d) * .145, Math.sin(a + d) * .145, a + d, 0, 0, w); }
    add(cyl(.055, .05), M.gloss, side * .13, 0, 0, 0, 0, Math.PI / 2, w);
    g.add(w); if (turn) wheels.push(w); return w;
  };
  for (const x of [-.8, .8]) for (const z of [1.42, -1.38]) {
    wheel(x, z);
    const f = new THREE.TorusGeometry(.5, .06, 10, 40, Math.PI); f.scale(1, 1, 2.2);
    add(f, M.black, x + Math.sign(x) * .04, .44, z, 0, Math.PI / 2, 0);
  }
  const spare = wheel(0, -2.32, false); spare.position.y = 1.15; spare.rotation.y = Math.PI / 2;
  return { group: g, wheels, headlights, radius: .41 };
}

// موديل جاهز: ينضبط مقاسه ومكانه، والأجزاء اللي اسمها فيه wheel أو tire تدور
async function loadModel(cfg) {
  const { scene } = await new GLTFLoader().loadAsync(cfg.model);
  const g = new THREE.Group(); g.add(scene);
  const b = new THREE.Box3().setFromObject(scene), s = b.getSize(new THREE.Vector3());
  scene.scale.multiplyScalar(cfg.modelLength / Math.max(s.x, s.y, s.z));
  b.setFromObject(scene); const c = b.getCenter(new THREE.Vector3());
  scene.position.sub(new THREE.Vector3(c.x, b.min.y, c.z));
  const wheels = [];
  scene.traverse(o => {
    if (o.isMesh) o.castShadow = o.receiveShadow = true;
    if (/wheel|tire|tyre/i.test(o.name) && !wheels.some(w => w.getObjectById(o.id))) wheels.push(o);
  });
  return { group: g, wheels, headlights: [], radius: .36 };
}
