const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/reel.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
const N=Math.round(20.8*30);require('fs').mkdirSync('/tmp/claude-0/frames',{recursive:true});
for(let f=0;f<N;f++){await p.evaluate(t=>render(t),f/30);await p.screenshot({path:`/tmp/claude-0/frames/f${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:94});}
await b.close();console.log('frames',N)})();
