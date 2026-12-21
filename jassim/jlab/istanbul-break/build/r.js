const {chromium}=require('playwright');const caps=require('./caps.json');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [id,t,k,sz,y] of caps){
await p.setContent(`<html><head><style>@font-face{font-family:B;src:url(file://${__dirname}/baloo800.ttf)}
html,body{margin:0;background:transparent}
.t{position:absolute;left:0;right:0;top:${y}px;transform:translateY(-50%);text-align:center;direction:rtl;font-family:B;font-size:${sz}px;line-height:1.15;color:#fff;
text-shadow:0 4px 18px rgba(0,0,0,.85),0 0 6px rgba(0,0,0,.7),0 0 46px rgba(0,0,0,.75),0 0 90px rgba(0,0,0,.55);padding:0 50px}
o{color:#FF7A1A}
.big{color:#FF7A1A;letter-spacing:2px;text-shadow:0 0 30px rgba(255,122,26,.55),0 6px 20px rgba(0,0,0,.8)}
.h{color:#cfd8f0;font-family:B;letter-spacing:1px}</style></head>
<body><div class="t ${k}">${t}</div></body></html>`);
await p.waitForTimeout(150);
await p.screenshot({path:`${id}.png`,omitBackground:true});}
await b.close()})()
