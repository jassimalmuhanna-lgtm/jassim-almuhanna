// Renders index.html frame by frame. Usage: node render.mjs preview "t1,t2,..."  |  node render.mjs video
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const root = __dirname;
(async () => {
const types = { '.html':'text/html', '.json':'application/json', '.png':'image/png', '.ttf':'font/ttf', '.jpg':'image/jpeg' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); } }); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto(`http://localhost:${port}/${process.env.PAGE||'index.html'}`); const total = await p.evaluate(() => window.ready);
const mode = process.argv[2];
if (mode === 'preview') {
  fs.mkdirSync(path.join(root, 'out/prev'), { recursive: true });
  for (const t of process.argv[3].split(',').map(Number)) { await p.evaluate(t => setT(t), t); await p.screenshot({ path: path.join(root, `out/prev/t${t.toFixed(2)}.jpg`), type: 'jpeg', quality: 80 }); }
} else {
  const fps = 30, n = Math.ceil(total * fps);
  fs.mkdirSync(path.join(root, 'out'), { recursive: true });
  const ff = spawn('ffmpeg', ['-v','error','-y','-f','image2pipe','-framerate',String(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium', path.join(root,(process.env.OUT||'out/video.mp4'))], { stdio: ['pipe','inherit','inherit'] });
  for (let i = 0; i < n; i++) { await p.evaluate(t => setT(t), i / fps); const buf = await p.screenshot({ type: 'jpeg', quality: 92 }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 150 === 0) console.log(i, '/', n); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
}
await b.close(); srv.close();
})();
