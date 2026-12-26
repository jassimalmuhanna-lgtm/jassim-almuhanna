#!/usr/bin/env node
// A contact sheet: each move as a row of frames, to judge it without watching a video.
// node scripts/sheet.mjs --group arabic | --moves a,b [--text ...] [--look ...] [--steps 7] [--out out/sheet.jpg]
import {mkdirSync, writeFileSync} from 'node:fs';
import {dirname, resolve} from 'node:path';
import {args, loadMoves, openBrowser, serve} from './lib.mjs';
const o = args(process.argv.slice(2)), TM = loadMoves();
const ids = o.moves ? String(o.moves).split(',') : TM.moves.filter(m => !o.group || m.group === o.group).map(m => m.id);
const SAMPLE = {rhythm: 'خلّي *الكلام* يتحرك معك', mark: 'اعرض *الخبر* المهم'}, NUM = {'count-up': 'أكثر من *12,500* عميل', odometer: 'أكثر من *12,500* عميل'};
const {scenes, W, H, steps} = {W: +(o.w || 540), H: +(o.h || 540), steps: +(o.steps || 7), scenes: ids.map(id => { const m = TM.byId[id]; if (!m) { console.error('no move ' + id); process.exit(1); } return {...Object.fromEntries(Object.entries(o).filter(([k]) => ['look', 'font', 'bg', 'ink', 'accent', 'scale'].includes(k))), text: String(o.text || NUM[id] || SAMPLE[m.group] || 'حوّل *كلمتك* إلى حركة').replace(/\\n/g, '\n'), move: id, blur: 1}; })};
const b = await openBrowser(), s = await serve(() => {});
try {
  const p = await b.page(s.base + '/engine/page.html');
  const url = await p.run(`(async()=>{const S=${JSON.stringify(scenes)},W=${W},H=${H},n=${steps};for(const s of S)await TM.loadFont(s.font||'plex');const k=${+(o.zoom || .5)},cw=W*k,ch=H*k,out=TM.canvas(cw*n,(ch+22)*S.length),x=out.getContext('2d'),f=TM.canvas(W,H),c=f.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,out.width,out.height);
  for(let i=0;i<S.length;i++){const q=TM.clip({...S[i],W,H,fps:60}),m=TM.byId[S[i].move],span=m.kind==='in'?m.d:q.dur;x.fillStyle='#000';x.font='14px sans-serif';x.fillText(m.n+' '+m.id+'  '+q.dur.toFixed(1)+'s',6,i*(ch+22)+16);
  for(let j=0;j<n;j++){const t=m.kind==='in'?span*[.08,.2,.33,.48,.64,.82,1][Math.round(j*6/(n-1))]:span*(j+.5)/n;try{q.draw(c,t)}catch(e){throw Error(m.id+': '+e.message)}x.imageSmoothingQuality='high';x.drawImage(f,j*cw,i*(ch+22)+22,cw-2,ch)}q.free()}
  return out.toDataURL('image/jpeg',.88)})()`);
  const file = resolve(String(o.out || 'out/sheet.jpg')); mkdirSync(dirname(file), {recursive: true}); writeFileSync(file, Buffer.from(url.split(',')[1], 'base64')); console.log(file);
} finally { s.close(); await b.close(); }
