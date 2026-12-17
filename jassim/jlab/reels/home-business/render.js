// node render.js preview "t1,t2,..."  |  node render.js full
const {chromium}=require('playwright');const {spawn,execSync}=require('child_process');const fs=require('fs');
const http=require('http'),path=require('path');
const srv=http.createServer((q,r)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}
 r.writeHead(200,{'Content-Type':f.endsWith('.html')?'text/html':f.endsWith('.json')?'application/json':f.endsWith('.png')?'image/png':'font/woff2'});r.end(d)})}).listen(8765);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('http://localhost:8765/reel.html');await p.evaluate(()=>window.ready);
 const mode=process.argv[2];
 if(mode==='preview'){for(const t of process.argv[3].split(',')){await p.evaluate(t=>render(+t),t);
   fs.writeFileSync(`build/p_${t}.jpg`,Buffer.from((await p.evaluate(()=>document.getElementById('c').toDataURL('image/jpeg',.8))).split(',')[1],'base64'))}}
 else{const T=await p.evaluate(()=>TOTAL);const fps=30,N=Math.ceil(T*fps);
  const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',''+fps,'-i','-','-i','build/final_audio.wav','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium','-c:a','aac','-b:a','192k','-shortest','jlab-home-business.mp4'],{stdio:['pipe','inherit','inherit']});
  for(let i=0;i<N;i++){const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',.92)},i/fps);
   if(!ff.stdin.write(Buffer.from(d.split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r))}
  ff.stdin.end();await new Promise(r=>ff.on('close',r))}
 await b.close();srv.close()})();
