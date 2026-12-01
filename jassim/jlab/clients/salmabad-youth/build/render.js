const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for(const [m,w,h] of [['post',1080,1350],['story',1080,1920]]){
const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1});
await p.goto('file://'+__dirname+'/make.html?m='+m);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
await p.screenshot({path:__dirname+'/../salmabad-womens-day-'+m+'.png'});await p.close();}
await b.close();})();
