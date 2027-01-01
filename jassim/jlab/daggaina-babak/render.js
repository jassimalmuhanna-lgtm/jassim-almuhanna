// node render.js out.mp4            الفيديو كامل مع المؤثرات
// node render.js مجلد --stills      صورة لكل مستوى (٠ إلى ٦) للتشييك
// خيارات: --samples 4 (أسرع للتجربة)   --workers 2
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import { execFileSync } from 'node:child_process'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const dir = path.dirname(fileURLToPath(import.meta.url)), args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args[i + 1]; };
const out = path.resolve(args[0] || 'out.mp4'), stills = args.includes('--stills');
if (!fs.existsSync(path.join(dir, 'node_modules/three'))) execFileSync('npm', ['i', '--silent'], { cwd: dir, stdio: 'inherit' });
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, r) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  if (!f.startsWith(dir) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
await new Promise(r => srv.listen(0, r));
const url = `http://localhost:${srv.address().port}/?render=1${opt('--samples') ? '&samples=' + opt('--samples') : ''}${opt('--name') ? '&name=' + encodeURIComponent(opt('--name')) : ''}`;
const open = async () => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage();
  p.on('pageerror', e => { console.error(e.message); process.exit(1); }); p.on('console', m => { if (m.type() === 'error' && !/favicon|404/.test(m.text())) console.error(m.text().slice(0, 1500)); });
  await p.goto(url); await p.waitForFunction('window.ready', null, { timeout: 120000 }); return [b, p]; };
const grab = (p, f, fn, a) => p.evaluate(`${fn}(${a}); document.getElementById('out').toDataURL('image/jpeg',.95)`).then(async d => { const c = await p.evaluate('({ c: window.corners, lit: window.lit })'); if (c.c.length) fs.writeFileSync(f.replace('.jpg', '.json'), JSON.stringify(c)); fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); });
const t0 = Date.now();
if (stills) { // --stills --times 0,1.5,3
  fs.mkdirSync(out, { recursive: true }); const ts = opt('--times').split(',').map(Number), W = +opt('--workers', 1); let next = 0;
  await Promise.all(Array.from({ length: W }, async () => { const [b, p] = await open(); while (next < ts.length) { const t = ts[next++]; await grab(p, path.join(out, t.toFixed(2).padStart(5, '0') + '.jpg'), 'seek', t); } await b.close(); })); console.log(((Date.now() - t0) / 1000).toFixed(1) + 's');
} else { // فريمات فقط، وإعادة التشغيل تكمّل من وين وقف. --from --to بالثواني
  fs.mkdirSync(out, { recursive: true }); const W = +opt('--workers', 3), pages = await Promise.all(Array.from({ length: W }, open)), info = await pages[0][1].evaluate('window.info'); fs.writeFileSync(path.join(out, 'info.json'), JSON.stringify(info));
  const n = Math.round(+opt('--to', info.total) * info.fps); let next = Math.round(+opt('--from', 0) * info.fps);
  await Promise.all(pages.map(async ([b, p]) => { while (next < n) { const i = next++, f = path.join(out, String(i).padStart(5, '0') + '.jpg'); if (!fs.existsSync(f)) await grab(p, f, 'seek', i / info.fps); if (i % 30 === 0) console.log(`${i}/${n}`, ((Date.now() - t0) / 1000).toFixed(0) + 's'); } await b.close(); }));
}
srv.close(); process.exit(0);
