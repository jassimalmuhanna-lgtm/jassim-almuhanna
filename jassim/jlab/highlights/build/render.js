// node render.js page.html storyNum outdir [t1 t2 ...]  (بدون أوقات = كل الفريمات)
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [page,s,out,...ts]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/'+page+'?s='+s);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
fs.mkdirSync(out,{recursive:true});
if(ts.length){for(const t of ts){await p.evaluate(x=>window.seek(x),+t);await p.screenshot({path:`${out}/t_${s}_${t}.jpg`,type:'jpeg',quality:70});}await b.close();return;}
const T=await p.evaluate(()=>window.TOTAL);const n=Math.round(T*30);
for(let i=0;i<n;i++){await p.evaluate(x=>window.seek(x),i/30);await p.screenshot({path:`${out}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:90});}
console.log('frames',n);await b.close()})();
