const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');
(async()=>{const mode=process.argv[2]||'preview';
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('LOG',m.text()));
 await p.goto('http://localhost:8765/'+(process.env.PAGE||'reel.html')+'');await p.evaluate(()=>window.ready);
 if(mode==='preview'){const ts=process.argv.slice(3).map(Number);
  for(const t of ts){const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',.85)},t);
   fs.writeFileSync(`/tmp/claude-0/s/822921522517/scratchpad/pv_${t}.jpg`,Buffer.from(d.split(',')[1],'base64'))}
 }else{const FPS=30;const total=await p.evaluate(()=>TOTAL);const n=Math.round(total*FPS);
  const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate',''+FPS,'-c:v','mjpeg','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium',(process.env.OUT||'build/video.mp4')],{stdio:['pipe','inherit','inherit']});
  for(let i=0;i<n;i++){const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',.93)},i/FPS);
   if(!ff.stdin.write(Buffer.from(d.split(',')[1],'base64')))await new Promise(r=>ff.stdin.once('drain',r));if(i%150==0)console.log(i,'/',n)}
  ff.stdin.end();await new Promise(r=>ff.on('close',r))}
 await b.close()})();
