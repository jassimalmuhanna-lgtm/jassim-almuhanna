const {chromium}=require('playwright'),{spawn}=require('child_process');
(async()=>{const m=process.argv[2],b=await chromium.launch({args:['--allow-file-access-from-files']}),pg=await b.newPage({viewport:{width:1080,height:1920}});
pg.on('pageerror',e=>console.log('ERR',e.message));pg.on('console',e=>console.log(e.text()));await pg.goto('file://'+__dirname+'/web/index.html');await pg.evaluate(()=>window.ready);
if(m==='st')for(const t of process.argv.slice(3)){await pg.evaluate(t=>render(t),+t);await pg.screenshot({path:`st/${(+t).toFixed(2).padStart(5,'0')}.jpg`,type:'jpeg',quality:85})}
else{const [a,z,o]=[+process.argv[3],+process.argv[4],process.argv[5]],f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-threads','1',o],{stdio:['pipe',1,2]});
for(let i=a;i<z;i++){await pg.evaluate(t=>render(t),i/30);const s=await pg.screenshot({type:'jpeg',quality:95});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close()})();
