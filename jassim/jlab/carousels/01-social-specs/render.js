// node render.js : makes slides/*.png and carousel.pdf, and reports text that overflows its slide
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350}});
await p.goto('file://'+path.join(__dirname,'carousel.html'));await p.waitForSelector('body[data-ready]');
console.log(await p.evaluate(()=>[...document.querySelectorAll('.pg')].flatMap(s=>{const S=s.getBoundingClientRect();return [...s.querySelectorAll('h1,h2,p,td,span,.hd')].filter(e=>{const r=document.createRange();r.selectNodeContents(e);const q=r.getBoundingClientRect();return q.left<S.left+40||q.right>S.right-40||q.bottom>S.bottom-20}).map(e=>s.id+': '+e.textContent.slice(0,40))})));
for(let i=1;i<=8;i++)await p.locator('#p'+i).screenshot({path:path.join(__dirname,`slides/${i}.png`)});
await p.pdf({path:path.join(__dirname,'carousel.pdf'),width:'1080px',height:'1350px',printBackground:true});await b.close()})()
