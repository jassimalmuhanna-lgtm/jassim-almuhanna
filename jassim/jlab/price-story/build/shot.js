const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(800);
const h=await p.evaluate(()=>{const l=document.querySelector('.list').getBoundingClientRect();return l.bottom});console.log('list bottom',h);
await p.screenshot({path:__dirname+'/../jlab-prices-story.png'});await b.close();})();
