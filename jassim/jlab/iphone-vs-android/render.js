const {chromium}=require('playwright');const fs=require('fs');
const tl=JSON.parse(fs.readFileSync('timeline.json'));const FPS=30;
const only=process.argv[2]; // optional: list of seconds for stills
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/video.html');await p.evaluate(()=>document.fonts.ready);
await p.evaluate(tl=>setup(tl),tl);
for(const n of ['point','tablet','stand','wave']) await p.evaluate(n=>new Promise(r=>{const i=new Image();i.onload=r;i.src='assets/mrj-'+n+'.png'}),n);
if(only){for(const s of only.split(',')){await p.evaluate(t=>render(t),+s);await p.waitForTimeout(50);await p.screenshot({path:`stills/s${s}.jpg`,type:'jpeg',quality:85})}}
else{fs.mkdirSync('frames',{recursive:true});const N=Math.ceil(tl.total*FPS);
for(let f=0;f<N;f++){await p.evaluate(t=>render(t),f/FPS);await p.screenshot({path:`frames/f${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:92})}}
await b.close()})();
