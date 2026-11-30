// يرسم طبقة النصوص والمؤثرات إطار إطار (PNG شفاف)
const {chromium}=require('/opt/node-tools/node_modules/playwright');
const fs=require('fs'),path=require('path');
const [tlPath,outDir,workers='3']=process.argv.slice(2);
const TL=JSON.parse(fs.readFileSync(tlPath,'utf8'));
const N=Math.ceil(TL.dur*TL.fps);
fs.mkdirSync(outDir,{recursive:true});
(async()=>{
  const b=await chromium.launch();
  const W=+workers, jobs=[];
  for(let w=0;w<W;w++) jobs.push((async()=>{
    const p=await b.newPage({viewport:{width:1080,height:1920}});
    await p.addInitScript(tl=>{window.TL=tl},TL);
    await p.goto('file://'+path.join(__dirname,'overlay.html'));
    await p.evaluate(()=>document.fonts.ready);
    await p.waitForTimeout(300);
    for(let f=w;f<N;f+=W){
      await p.evaluate(t=>render(t),f/TL.fps);
      await p.screenshot({path:path.join(outDir,`o_${String(f).padStart(5,'0')}.png`),omitBackground:true});
    }
  })());
  await Promise.all(jobs);await b.close();console.log('frames',N);
})();
