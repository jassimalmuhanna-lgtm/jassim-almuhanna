// Render the template to MP4 (free): node render.js out.mp4 [--fps 30] [--stills]
// Needs Playwright + Chromium (pre-installed in cloud sessions) and ffmpeg.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const path = require('path'), fs = require('fs');

(async () => {
  const out = path.resolve(process.argv[2] || 'out.mp4');
  const fps = +(process.argv.includes('--fps') ? process.argv[process.argv.indexOf('--fps') + 1] : 30);
  const stills = process.argv.includes('--stills');
  const dir = __dirname;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(dir, 'index.html') + '?render');
  await page.evaluate(() => document.fonts.ready);
  const total = await page.evaluate(() => window.VIDEO_TOTAL);
  const sfx = await page.evaluate(() => window.VIDEO_SFX);
  fs.writeFileSync(out.replace(/\.mp4$/, '') + '.sfx.json', JSON.stringify({ total, events: sfx }));

  if (stills) { // quick check: one frame per second
    for (let t = 0.6; t < total; t += 1) {
      await page.evaluate(t => seek(t), t);
      await page.screenshot({ path: out.replace(/\.mp4$/, '') + `_still_${t.toFixed(1)}.jpg`, type: 'jpeg', quality: 80 });
    }
    await browser.close(); return;
  }
  const silent = out.replace(/\.mp4$/, '') + '.silent.mp4';
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(total * fps);
  for (let f = 0; f < n; f++) {
    await page.evaluate(t => seek(t), f / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 60 === 0) process.stdout.write(`frame ${f}/${n}\r`);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  await browser.close();
  // sound effects from the timeline, then mux
  const wav = out.replace(/\.mp4$/, '') + '.sfx.wav';
  execFileSync('python3', [path.join(dir, 'sfx.py'), out.replace(/\.mp4$/, '') + '.sfx.json', wav], { stdio: 'inherit' });
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]);
  fs.unlinkSync(silent);
  console.log('\ndone', out, total.toFixed(1) + 's');
})();
