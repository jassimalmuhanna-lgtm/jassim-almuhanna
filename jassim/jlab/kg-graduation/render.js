// node render.js out.mp4            full render (4 parallel workers) + audio
// node render.js out --stills 1,2.5 single frames
const {chromium}=require('playwright'),{spawn,execFileSync:ex}=require('child_process'),fs=require('fs'),path=require('path');
(async()=>{const out=path.resolve(process.argv[2]),base=out.replace(/\.mp4$/,''),si=process.argv.indexOf('--stills'),fps=30;
const br=await chromium.launch({args:['--allow-file-access-from-files']});
const open=async()=>{const p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/index.html?render');await p.evaluate(()=>READY);return p};
const shot=async(p,t,q)=>Buffer.from(await p.evaluate(([t,q])=>{seek(t);return cv.toDataURL('image/jpeg',q).split(',')[1]},[t,q]),'base64');
if(si>0){const p=await open();for(const t of process.argv[si+1].split(','))fs.writeFileSync(`${base}_${(+t).toFixed(2).padStart(5,'0')}.jpg`,await shot(p,+t,.8));return br.close()}
const p0=await open(),[T,ev]=await p0.evaluate(()=>[TOTAL,SFX]);fs.writeFileSync(base+'.sfx.json',JSON.stringify({total:T,events:ev}));
const n=T*fps,K=4,parts=[];await Promise.all([...Array(K).keys()].map(async k=>{const p=await open(),f=`${base}.p${k}.mp4`;parts[k]=f;const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',fps,'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f],{stdio:['pipe','inherit','inherit']});
for(let i=Math.round(n*k/K);i<Math.round(n*(k+1)/K);i++)if(!ff.stdin.write(await shot(p,i/fps,.95)))await new Promise(r=>ff.stdin.once('drain',r));ff.stdin.end();await new Promise(r=>ff.on('close',r))}));
await br.close();fs.writeFileSync(base+'.txt',parts.map(f=>`file '${f}'`).join('\n'));
ex('python3',[__dirname+'/audio.py',base+'.sfx.json',base+'.wav'],{stdio:'inherit'});
ex('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',base+'.txt','-i',base+'.wav','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',base+'.mp4'],{stdio:'inherit'});
[...parts,base+'.txt',base+'.sfx.json',base+'.wav'].forEach(f=>fs.unlinkSync(f));console.log('done')})();
