// node render.js [t1,t2,...]  -> preview stills;  no args -> all frames to frames/
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
await pg.goto('file://'+__dirname+'/index.html');await pg.evaluate(()=>window.ready);
const args=process.argv[2];
if(args){for(const t of args.split(',')){await pg.evaluate(t=>render(+t),t);await pg.screenshot({path:`prev/${t}.jpg`,type:'jpeg',quality:70})}}
else{fs.mkdirSync('frames',{recursive:true});const N=26*30;
 for(let i=0;i<N;i++){await pg.evaluate(t=>render(t),i/30);await pg.screenshot({path:`frames/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92})}}
await b.close()})();
