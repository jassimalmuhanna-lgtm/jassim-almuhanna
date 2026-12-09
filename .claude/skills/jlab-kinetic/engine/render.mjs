// JLab Kinetic renderer: node render.mjs <project-folder> [--preview] [--fps 30]
// Reads <project>/script.json, writes <project>/<name>.mp4 (with SFX) and poster.jpg.
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
import { spawn, execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const proj = path.resolve(args.find(a => !a.startsWith("--")) || ".");
const preview = args.includes("--preview");
const fps = +(args[args.indexOf("--fps") + 1] || 0) || (preview ? 15 : 30);
const script = JSON.parse(fs.readFileSync(path.join(proj, "script.json"), "utf8"));
const name = script.name || path.basename(proj);
const out = path.join(proj, preview ? `${name}-preview.mp4` : `${name}.mp4`);
const tmp = fs.mkdtempSync(path.join(proj, ".render-"));

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
await page.goto("file://" + path.join(HERE, "index.html"));
await page.evaluate(s => window.JL.setup(s), script);
const total = await page.evaluate(() => window.JL.total());
const events = await page.evaluate(() => window.JL.events());
fs.writeFileSync(path.join(tmp, "events.json"), JSON.stringify({ total, events }));

const frames = Math.round(total * fps);
const scale = preview ? "scale=540:960," : "";
const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-",
  "-vf", scale + "format=yuv420p", "-c:v", "libx264", "-preset", preview ? "veryfast" : "medium", "-crf", "18", path.join(tmp, "v.mp4")],
  { stdio: ["pipe", "inherit", "inherit"] });
const t0 = Date.now();
for (let f = 0; f < frames; f++) {
  await page.evaluate(t => window.JL.seek(t), f / fps);
  const buf = await page.screenshot({ type: "jpeg", quality: 92 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
  if (f % 60 === 0) process.stdout.write(`\rframe ${f}/${frames}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  if (f === Math.round((script.posterAt ?? 1.2) * fps)) fs.writeFileSync(path.join(proj, "poster.jpg"), buf);
}
ff.stdin.end();
await new Promise(r => ff.on("close", r));
await browser.close();
console.log(`\nvideo done (${total.toFixed(2)}s)`);

// sound: procedural SFX + beat (free), plus optional voice.wav in the project folder
execFileSync("python3", [path.join(HERE, "sfx.py"), path.join(tmp, "events.json"), path.join(tmp, "sfx.wav"), String(script.bpm || 120), String(script.beat ?? 1)], { stdio: "inherit" });
const voice = path.join(proj, "voice.wav");
const ins = ["-i", path.join(tmp, "v.mp4"), "-i", path.join(tmp, "sfx.wav")];
const mix = fs.existsSync(voice)
  ? ["-i", voice, "-filter_complex", `[1:a]volume=0.5[s];[2:a]adelay=${Math.round((script.voiceDelay ?? 0.2) * 1000)}:all=1[v];[s][v]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]`, "-map", "0:v", "-map", "[a]"]
  : ["-map", "0:v", "-map", "1:a"];
execFileSync("ffmpeg", ["-v", "error", "-y", ...ins, ...mix, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], { stdio: "inherit" });
fs.rmSync(tmp, { recursive: true, force: true });
console.log("saved:", out);
