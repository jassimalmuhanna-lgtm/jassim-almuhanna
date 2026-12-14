const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.argv[2]+'/index.html');await p.waitForTimeout(800);
const only=process.argv[3];const fps=30,N=+(process.env.N||450);
const list=only?only.split(',').map(Number):[...Array(N).keys()];
for(const i of list){await p.evaluate(t=>setTime(t),i/fps);
 await p.screenshot({path:`${process.argv[2]}/frames/${only?'chk_':''}${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});}
await b.close();})();
