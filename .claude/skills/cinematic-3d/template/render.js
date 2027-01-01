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
const url = `http://localhost:${srv.address().port}/?render=1${opt('--samples') ? '&samples=' + opt('--samples') : ''}`;
const open = async () => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage();
  p.on('pageerror', e => { console.error(e.message); process.exit(1); }); p.on('console', m => { if (m.type() === 'error' && !/favicon|404/.test(m.text())) console.error(m.text().slice(0, 1500)); });
  await p.goto(url); await p.waitForFunction('window.ready', null, { timeout: 120000 }); return [b, p]; };
const grab = (p, f, fn, a) => p.evaluate(`${fn}(${a}); document.getElementById('out').toDataURL('image/jpeg',.95)`).then(d => fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')));
const t0 = Date.now();
if (stills) {
  fs.mkdirSync(out, { recursive: true }); const [b, p] = await open();
  for (const L of opt('--levels', '0,1,2,3,4,5,6').split(',')) { await grab(p, path.join(out, `level${L}.jpg`), 'still', `1.2,${L}`); console.log(L, ((Date.now() - t0) / 1000).toFixed(1) + 's'); }
  await b.close();
} else {
  const tmp = fs.mkdtempSync(out + '.frames-'), W = +opt('--workers', 2), pages = await Promise.all(Array.from({ length: W }, open));
  const { total, fps, wipes } = await pages[0][1].evaluate('window.info'), n = Math.round(total * fps); let next = 0;
  await Promise.all(pages.map(async ([b, p]) => { while (next < n) { const i = next++; await grab(p, path.join(tmp, String(i).padStart(5, '0') + '.jpg'), 'seek', i / fps); if (i % 30 === 0) console.log(`${i}/${n}`, ((Date.now() - t0) / 1000).toFixed(0) + 's'); } await b.close(); }));
  execFileSync('python3', [path.join(dir, 'sfx.py'), path.join(tmp, 'a.wav'), String(total), ...wipes.map(String)], { stdio: 'inherit' });
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(fps), '-i', path.join(tmp, '%05d.jpg'), '-i', path.join(tmp, 'a.wav'), '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]);
  fs.rmSync(tmp, { recursive: true }); console.log('✅', out);
}
srv.close(); process.exit(0);
