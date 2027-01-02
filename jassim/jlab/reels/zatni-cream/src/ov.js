const{chromium}=require('playwright');const fs=require('fs');const VO=JSON.parse(fs.readFileSync('vo.json'));
const list=process.argv[2]?process.argv[2].split(',').map(Number):[...Array(VO.N).keys()];fs.mkdirSync('ov',{recursive:true});
(async()=>{const b=await chromium.launch();await Promise.all([0,1,2,3].map(async k=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+__dirname+'/ov.html');await p.evaluate(async v=>{window.VO=v;await document.fonts.load('800 50px B','ابت');await document.fonts.ready},VO);
for(let i=k;i<list.length;i+=4){await p.evaluate(t=>seek(t),list[i]/24);await p.screenshot({path:`ov/${String(list[i]).padStart(4,'0')}.png`,omitBackground:true})}}));await b.close()})()
