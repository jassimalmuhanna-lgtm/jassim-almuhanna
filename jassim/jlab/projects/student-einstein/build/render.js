const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/index.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
const only=process.argv.slice(2).map(Number);
if(only.length){for(const s of only){await p.evaluate(s=>window.seek(s),s);await p.waitForTimeout(50);await p.screenshot({path:`/tmp/claude-0/s/803328122919/scratchpad/f_${s}.jpg`,type:'jpeg',quality:70});}await b.close();return;}
const T=await p.evaluate(()=>window.TOTAL);const n=Math.ceil(T*30);fs.rmSync(__dirname+'/fr',{recursive:true,force:true});fs.mkdirSync(__dirname+'/fr',{recursive:true});
for(let i=0;i<n;i++){await p.evaluate(s=>window.seek(s),i/30);await p.screenshot({path:`${__dirname}/fr/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:90});}
console.log('frames',n);await b.close()})();
