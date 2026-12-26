#!/usr/bin/env node
// CutBoost Text: text in, finished video out.
import {spawn, spawnSync} from 'node:child_process';
import {existsSync, mkdirSync, readFileSync, statSync} from 'node:fs';
import {basename, extname, join, resolve} from 'node:path';
import {args, loadMoves, openBrowser, serve} from './lib.mjs';

const HELP = `CutBoost Text
  node scripts/render.mjs --text "حوّل *كلمتك* إلى حركة" --move kashida-stretch

  --text       the words. \\n starts a new line, *stars* mark the word to emphasise
  --move       the entrance, or any move (node scripts/list.mjs shows all)
  --out-move   an entrance played backwards as the exit · same (default) · none
  --mark       an emphasis move on the *marked* word, after the entrance
  --loop       a loop that runs while the text holds · --cycle exports one seamless cycle
  --size       9:16 (default) 16:9 1:1 4:5 or 1200x628     --res 1080 (default) 1440 2160
  --fps        60 (default) 30 25 24    --dur seconds    --speed 1    --blur 6 (motion blur samples, 1 = off)
  --look       solid gradient metal gold neon sticker block outline
  --font       plex cairo tajawal readex, or the name of a font installed on this computer
  --ink --accent --accent2 "#hex"
  --bg         stage ink paper lime none (transparent) "#hex" "gradient:#111111,#334455"
  --x --y      place, 0..1 (default .5 .5)    --scale 1    --leading 1.36    --life 1 (slow push, 0 = off)
  --formats    mp4,mov,webm,gif,png   (mov = ProRes 4444, mov/webm/png keep transparency)
  --name --out names and folder (default out/)
  --plan FILE  a JSON list of scenes, or {"scenes": [...], other defaults}
  --srt FILE   one clip per subtitle · --moves a,b,c to rotate moves
  --video FILE lay the text over this video (size, fps and sound come from it) · --at seconds
  --still SEC  one PNG at that second, to check a frame`;

const o = args(process.argv.slice(2));
if (o.help || (!o.text && !o.plan && !o.srt)) { console.log(HELP); process.exit(o.help ? 0 : 1); }
const die = m => { console.error('✗ ' + m); process.exit(1); };
const TM = loadMoves();
const even = n => Math.max(2, Math.round(n / 2) * 2), num = (k, d) => { if (o[k] === undefined) return d; const v = Number(o[k]); return Number.isFinite(v) ? v : die(`--${k} needs a number, not "${o[k]}"`); };

let W, H, fps = num('fps', 60), base = null;
if (o.video) {
  if (!existsSync(o.video)) die('no such video: ' + o.video);
  const r = spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,duration:stream_side_data=rotation:format=duration', '-of', 'json', o.video], {encoding: 'utf8'});
  if (r.status !== 0) die('ffprobe could not read the video'); const j = JSON.parse(r.stdout), s = j.streams[0], rot = Math.abs(s.side_data_list?.find(x => x.rotation !== undefined)?.rotation || 0) % 180 === 90;
  [W, H] = rot ? [s.height, s.width] : [s.width, s.height]; W = even(W); H = even(H); const [a, b] = s.r_frame_rate.split('/').map(Number); base = {rate: s.r_frame_rate, dur: +s.duration || +j.format.duration}; fps = a / (b || 1);
} else {
  const m = String(o.size || '9:16').match(/^(\d+)x(\d+)$/), z = m ? [+m[1], +m[2]] : TM.sizes[o.size || '9:16']; if (!z) die('unknown --size ' + o.size);
  const k = m ? 1 : num('res', 1080) / 1080; W = even(z[0] * k); H = even(z[1] * k);
}
if (W > 7680 || H > 7680) die('the largest side is 7680 px');

const camel = {'out-move': 'out'}, known = ['text', 'move', 'mark', 'loop', 'cycle', 'dur', 'speed', 'blur', 'look', 'font', 'ink', 'accent', 'accent2', 'bg', 'x', 'y', 'scale', 'leading', 'life', 'maxW', 'maxH'];
const shared = {}; for (const k of known) if (o[k] !== undefined) shared[k] = o[k]; if (o['out-move']) shared[camel['out-move']] = o['out-move'];
if (o.video) shared.bg = 'none';
let scenes;
if (o.plan) { const j = JSON.parse(readFileSync(o.plan, 'utf8')), {scenes: list = j, ...rest} = Array.isArray(j) ? {} : j; scenes = (Array.isArray(j) ? j : list).map(s => ({...rest, ...shared, ...s})); }
else if (o.srt) {
  const sec = t => { const [h, m, s] = t.replace(',', '.').split(':').map(Number); return h * 3600 + m * 60 + s; }, rota = String(o.moves || o.move || 'rise-words,soft-focus,letter-rise,spring-pop').split(',');
  scenes = readFileSync(o.srt, 'utf8').replace(/^\uFEFF/, '').split(/\r?\n\r?\n/).map(b => { const m = b.match(/([\d:,.]+)\s*-->\s*([\d:,.]+)[^\n]*\n([\s\S]+)/); return m && {at: sec(m[1]), dur: Math.max(.2, sec(m[2]) - sec(m[1])), text: m[3].replace(/<[^>]+>/g, '').trim()}; }).filter(Boolean).map((s, i) => ({y: .74, scale: .62, ...shared, ...s, move: rota[i % rota.length].trim()}));
} else scenes = [{...shared, ...(o.at !== undefined || o.video ? {at: num('at', 0)} : {})}];
if (!scenes.length) die('nothing to render');
const nums = ['dur', 'speed', 'blur', 'x', 'y', 'scale', 'leading', 'life', 'maxW', 'maxH', 'at'];
for (const s of scenes) {
  s.text = String(s.text ?? '').replace(/\\n/g, '\n'); if (!s.text.trim()) die('a scene has no text');
  for (const k of nums) if (s[k] !== undefined) { s[k] = Number(s[k]); if (!Number.isFinite(s[k])) die(`${k} needs a number`); }
  for (const k of ['ink', 'accent', 'accent2']) if (s[k] && !/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(s[k])) die(`${k} must be a hex colour like "#C6FF3D"`);
  if (s.look && !TM.looks[s.look]) die(`no look "${s.look}". Looks: ${Object.keys(TM.looks).join(' ')}`);
  for (const k of ['move', 'mark', 'loop', 'out']) if (s[k] && !['same', 'none'].includes(s[k]) && !TM.byId[s[k]]) { const near = TM.moves.filter(m => m.id.includes(String(s[k]).split('-')[0]) || m.ar.includes(s[k])).slice(0, 5).map(m => m.id); die(`no move called "${s[k]}".${near.length ? ' Close: ' + near.join(', ') : ''} (node scripts/list.mjs)`); }
  Object.assign(s, {W, H, fps});
}
const formats = o.still !== undefined ? ['still'] : String(o.formats || (o.bg === 'none' && !o.video ? 'mov,webm' : 'mp4')).split(',').map(s => s.trim());
for (const f of formats) if (!['mp4', 'mov', 'webm', 'gif', 'png', 'still'].includes(f)) die('unknown format ' + f);
if (o.video && formats.some(f => f !== 'mp4' && f !== 'still')) die('--video exports mp4');
if (formats.includes('mp4') && scenes.some(s => s.bg === 'none') && !o.video) console.log('! mp4 has no transparency: the text will sit on black. Use mov or webm.');

const dir = resolve(o.out || 'out'); mkdirSync(dir, {recursive: true});
const name = String(o.name || (o.plan ? basename(o.plan, extname(o.plan)) : o.srt ? basename(o.srt, extname(o.srt)) : (scenes[0].mark || scenes[0].loop || scenes[0].move || 'rise-words'))).replace(/[^\p{L}\p{N}._-]+/gu, '-');
const t0 = Date.now(); let ff, failed = '';
const browser = await openBrowser(); let server;
try {
  let write = null; server = await serve((d, n) => write(d, n));
  const first = await browser.page(server.base + '/engine/page.html');
  const durs = await first.run(`measure(${JSON.stringify(scenes)})`);
  let clock = 0; scenes.forEach((s, i) => { s.len = Math.max(1, Math.round((s.dur || durs[i]) * fps)) / fps; s.at = s.at ?? clock; clock = s.at + s.len; });
  scenes.sort((a, b) => a.at - b.at); const end = Math.max(...scenes.map(s => s.at + s.len));
  let list = Array.from({length: Math.round(end * fps)}, (_, i) => i);
  if (base) { const last = Math.max(1, Math.floor(base.dur * fps + .01)); if (list.length > last) { list.length = last; console.log(`! the text runs past the end of the video (${base.dur.toFixed(2)} s); the rest is left out`); } }
  if (o.still !== undefined) list = [Math.min(list.length - 1, Math.round(num('still', 0) * fps))];
  const files = [], raw = ['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', base ? base.rate : String(fps), '-i', 'pipe:0'], file = e => { const f = join(dir, `${name}${e}`); files.push(f); return f; };
  const tag = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv'], to709 = 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int', x264 = ['-c:v', 'libx264', '-preset', o.preset || 'slow', '-crf', String(o.crf || 15), '-pix_fmt', 'yuv420p', ...tag, '-movflags', '+faststart'];
  const cmd = ['-y', '-hide_banner', '-loglevel', 'error', ...raw];
  if (o.still !== undefined) cmd.push('-frames:v', '1', file('.png'));
  else if (o.video) cmd.push('-i', o.video, '-filter_complex', `[0:v]${to709},format=yuva444p[t];[1:v][t]overlay=0:0:eof_action=pass:format=yuv444,format=yuv420p[v]`, '-map', '[v]', '-map', '1:a?', '-c:a', 'copy', ...x264, file('.mp4'));
  else for (const f of formats) {
    if (f === 'mp4') cmd.push('-map', '0:v', '-vf', to709 + ',format=yuv420p', ...x264, file('.mp4'));
    if (f === 'mov') cmd.push('-map', '0:v', '-vf', to709 + ',format=yuva444p10le', '-c:v', 'prores_ks', '-profile:v', '4444', '-qscale:v', '9', '-vendor', 'apl0', ...tag, file('.mov'));
    if (f === 'webm') cmd.push('-map', '0:v', '-vf', to709 + ',format=yuva420p', '-c:v', 'libvpx-vp9', '-crf', '18', '-b:v', '0', '-row-mt', '1', '-auto-alt-ref', '0', ...tag, file('.webm'));
    if (f === 'gif') cmd.push('-map', '0:v', '-vf', `fps=25,scale='min(720,iw)':-2:flags=lanczos,split[a][b];[a]palettegen=reserve_transparent=1:stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a`, file('.gif'));
    if (f === 'png') { mkdirSync(join(dir, name), {recursive: true}); files.push(join(dir, name)); cmd.push('-map', '0:v', join(dir, name, `${name}_%05d.png`)); }
  }
  ff = spawn('ffmpeg', cmd, {stdio: ['pipe', 'inherit', 'pipe']}); ff.stderr.on('data', d => failed += d); ff.on('error', e => failed += e.message); ff.stdin.on('error', () => {});
  const done = new Promise(r => ff.on('close', r)); let last = 0;
  write = async (d, n) => { if (ff.exitCode !== null) throw Error('ffmpeg stopped'); if (d.length !== W * H * 4) throw Error('a frame arrived with the wrong size'); if (!ff.stdin.write(d)) { let timer; const quiet = new Promise((_, no) => timer = setTimeout(() => no(Error('ffmpeg stopped reading')), 90000)); try { await Promise.race([new Promise(r => ff.stdin.once('drain', r)), done, quiet]); } finally { clearTimeout(timer); } } if (list.length > 1 && Date.now() - last > 4000) { last = Date.now(); process.stdout.write(`  ${Math.round((n + 1) / list.length * 100)}% `); } };
  // a browser opens at most six connections to one address, and every page holds one while it waits its turn
  const N = Math.min(5, list.length, num('workers', W * H > 4e6 ? 3 : 4)), pages = [first]; while (pages.length < N) pages.push(await browser.page(server.base + '/engine/page.html'));
  // pages take turns, frame by frame; the sink puts the frames back in order
  await Promise.all(pages.map((p, k) => { const mine = list.map((f, n) => [f, n]).filter(([, n]) => n % N === k); return p.run(`run(${JSON.stringify({W, H, fps, scenes, frames: mine.map(x => x[0]), sink: server.base + '/frame', at: k, step: N})})`); }));
  ff.stdin.end(); const code = await done; if (code !== 0) throw Error('ffmpeg: ' + failed.trim());
  console.log(`\n✓ ${W}x${H} · ${Math.round(fps * 100) / 100} fps · ${(list.length / fps).toFixed(2)} s · ${list.length} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  for (const f of files) console.log(`  ${f}${statSync(f).isFile() ? `  ${(statSync(f).size / 1e6).toFixed(2)} MB` : ''}`);
} catch (e) { console.error('\n✗ ' + (e.message || e) + (failed ? '\n' + failed : '')); process.exitCode = 1; ff?.kill(); } finally { server?.close(); await browser.close(); }
