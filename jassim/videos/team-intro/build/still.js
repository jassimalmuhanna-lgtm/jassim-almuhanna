const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/index.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
const ts=JSON.parse(process.argv[2]);for(const t of ts){await p.evaluate(s=>window.seek(s),t);await p.screenshot({path:`/tmp/claude-0/-home-user-jassim-almuhanna/88449a3d-a49a-5170-99a4-d63bd4f56f50/scratchpad/st_${t}.jpg`,type:'jpeg',quality:70});}
await b.close()})();
