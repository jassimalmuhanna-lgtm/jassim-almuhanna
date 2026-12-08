const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const k of ['about','services','work','order']){await p.goto('file://'+__dirname+'/cover-'+k+'.html');await p.screenshot({path:__dirname+'/../covers/cover-'+k+'.png'});}await b.close()})();
