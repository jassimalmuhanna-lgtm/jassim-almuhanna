const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
for(const n of [1,2,3]){await p.goto('file://'+process.argv[2]+'/carousel.html?n='+n);await p.waitForTimeout(600);
await p.screenshot({path:`${process.argv[2]}/ep1-slide${n}.png`});}await b.close();})();
