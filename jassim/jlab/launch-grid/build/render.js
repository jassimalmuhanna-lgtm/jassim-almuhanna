const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:3240,height:4320}});
await p.goto('file://'+__dirname+'/grid.html');await p.waitForTimeout(1500);
await p.locator('#c').screenshot({path:__dirname+'/full.png'});await b.close();})();
