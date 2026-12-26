// Shared by the CutBoost Text scripts: engine loader, browser driver, frame sink. No npm packages.
import {spawn, spawnSync} from 'node:child_process';
import {createServer} from 'node:http';
import {randomBytes} from 'node:crypto';
import {createReadStream, existsSync, mkdtempSync, readFileSync, readdirSync, rmSync} from 'node:fs';
import {extname, join, normalize, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';
import {tmpdir} from 'node:os';
import vm from 'node:vm';

export const ROOT = resolve(fileURLToPath(new URL('..', import.meta.url)));
export const ENGINE = ['core.js', 'gl.js', 'stage.js', ...readdirSync(join(ROOT, 'engine/moves')).sort().map(f => 'moves/' + f), 'about.js'];

/** the move list, read from the engine itself */
export function loadMoves() {
  const ctx = vm.createContext({});
  for (const f of ENGINE) vm.runInContext(readFileSync(join(ROOT, 'engine', f), 'utf8'), ctx, {filename: f});
  return vm.runInContext('TM', ctx);
}

export const has = cmd => { const r = spawnSync(cmd, ['-version'], {encoding: 'utf8'}); return r.status === 0 ? r.stdout.split('\n')[0] : null; };

export function findBrowser() {
  const env = process.env, tries = [env.CUTBOOST_TEXT_BROWSER];
  if (process.platform === 'win32') for (const b of [env.PROGRAMFILES, env['PROGRAMFILES(X86)'], env.LOCALAPPDATA]) b && tries.push(join(b, 'Google/Chrome/Application/chrome.exe'), join(b, 'Microsoft/Edge/Application/msedge.exe'));
  else if (process.platform === 'darwin') tries.push('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/Applications/Chromium.app/Contents/MacOS/Chromium');
  else tries.push('/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge', '/snap/bin/chromium');
  return tries.find(p => p && existsSync(p)) || null;
}

/** Chrome or Edge over the DevTools protocol, in a throwaway profile */
export async function openBrowser() {
  const exe = findBrowser(); if (!exe) throw Error('Chrome or Edge was not found. Install one, or set CUTBOOST_TEXT_BROWSER to its path.');
  const profile = mkdtempSync(join(tmpdir(), 'cutboost-text-'));
  const child = spawn(exe, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--force-color-profile=srgb', '--ignore-gpu-blocklist', ...(process.env.CUTBOOST_TEXT_GPU === 'low' ? [] : ['--force_high_performance_gpu', '--force-high-performance-gpu']), '--disable-component-update', '--disable-background-networking', '--disable-sync', '--disk-cache-size=1', '--hide-scrollbars', '--mute-audio', 'about:blank'], {stdio: ['ignore', 'ignore', 'pipe']});
  const wipe = tries => { for (let i = 0; ; i++) { try { rmSync(profile, {recursive: true, force: true, maxRetries: tries, retryDelay: 200}); return; } catch { if (i >= 1) return; } } };
  const stop = () => { child.kill(); wipe(10); process.exit(130); }; process.once('SIGINT', stop); process.once('SIGTERM', stop);
  const url = await new Promise((ok, no) => { let s = ''; const timer = setTimeout(() => no(Error('the browser did not start in 30 s')), 30000); child.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) { clearTimeout(timer); ok(m[0]); } }); child.on('exit', c => no(Error('the browser closed at start, code ' + c))); });
  const ws = new WebSocket(url); await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = () => no(Error('could not reach the browser')); });
  let id = 0; const wait = new Map();
  ws.onmessage = e => { const m = JSON.parse(e.data), w = wait.get(m.id); if (!w) return; wait.delete(m.id); m.error ? w[1](Error(m.error.message)) : w[0](m.result); };
  ws.onclose = () => { for (const w of wait.values()) w[1](Error('the browser closed')); wait.clear(); };
  const send = (method, params = {}, sessionId) => new Promise((ok, no) => { const n = ++id; wait.set(n, [ok, no]); ws.send(JSON.stringify({id: n, method, params, sessionId})); });
  return {
    async page(address, ready = '!!window.run') {
      const {targetId} = await send('Target.createTarget', {url: 'about:blank'}), {sessionId} = await send('Target.attachToTarget', {targetId, flatten: true});
      const run = async expression => { const r = await send('Runtime.evaluate', {expression, awaitPromise: true, returnByValue: true}, sessionId); if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
      await send('Page.enable', {}, sessionId); await send('Page.navigate', {url: address}, sessionId);
      for (let i = 0; i < 200; i++) { if (await run(`document.readyState==="complete" && ${ready}`).catch(() => false)) return {run, send: (m, p) => send(m, p, sessionId)}; await new Promise(r => setTimeout(r, 50)); }
      throw Error('the render page did not load');
    },
    async close() {
      const gone = new Promise(r => child.once('exit', r)); await send('Browser.close').catch(() => {}); await Promise.race([gone, new Promise(r => setTimeout(r, 4000))]); if (child.exitCode === null) child.kill();
      process.off('SIGINT', stop); process.off('SIGTERM', stop); wipe(20);
    },
  };
}

/** serves the engine to the browser on this computer only and takes raw frames back, in order */
export async function serve(onFrame, ahead = 8) {
  const key = randomBytes(12).toString('hex'), types = {'.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf', '.otf': 'font/otf', '.woff2': 'font/woff2'};
  let next = 0, busy = false, dead = null; const held = new Map();
  const pump = async () => { if (busy) return; busy = true; try { while (held.has(next)) { const h = held.get(next); held.delete(next); await onFrame(h.data, next); next++; h.done(200); for (const [k, x] of held) if (k < next + ahead && !x.free) { x.free = true; } } } catch (e) { dead = e; for (const h of held.values()) h.done(500); held.clear(); } busy = false; };
  const server = createServer((req, res) => {
    const u = new URL(req.url, 'http://x'); if (!u.pathname.startsWith(`/${key}/`)) { res.writeHead(404).end(); return; }
    const path = decodeURIComponent(u.pathname.slice(key.length + 2));
    if (path === 'frame' && req.method === 'POST') { const parts = []; req.on('data', d => parts.push(d)); req.on('end', () => { if (dead) return res.writeHead(500).end(); if (+u.searchParams.get('n') < next) return res.writeHead(200).end(); held.set(+u.searchParams.get('n'), {data: Buffer.concat(parts), done: s => { if (!res.headersSent) res.writeHead(s).end(); }}); pump(); }); return; }
    const file = normalize(join(ROOT, path)); if (!file.startsWith(ROOT + sep) || !existsSync(file)) { res.writeHead(404).end(); return; }
    res.writeHead(200, {'content-type': types[extname(file)] || 'application/octet-stream'}); createReadStream(file).pipe(res);
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  return {base: `http://127.0.0.1:${server.address().port}/${key}`, close: () => { server.closeAllConnections?.(); server.close(); }, error: () => dead};
}

export function args(argv) {
  const o = {_: []}; for (let i = 0; i < argv.length; i++) { const a = argv[i]; if (!a.startsWith('--')) { o._.push(a); continue; } const [k, v] = a.slice(2).split(/=(.*)/s); if (v !== undefined) o[k] = v; else if (argv[i + 1] !== undefined && !argv[i + 1].startsWith('--')) o[k] = argv[++i]; else o[k] = true; } return o;
}
