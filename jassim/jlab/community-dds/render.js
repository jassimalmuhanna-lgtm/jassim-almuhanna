// node render.js مجلد_الأصول out.mp4 [--stills 1,2,3]
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
const [,,W,OUT,flag,list]=process.argv,FPS=30,END=39.2,N=4;
(async()=>{const nm=JSON.parse(fs.readFileSync(W+'/names.json'));fs.writeFileSync(W+'/index.html',fs.readFileSync(__dirname+'/index.html','utf8').replace(/{{(\w+)}}/g,(_,k)=>nm[k]));const b=await chromium.launch({args:['--allow-file-access-from-files']});
const open=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+W+'/index.html');await p.evaluate(e=>{ENV=e;return document.fonts.load('800 50px B','ا')},JSON.parse(fs.readFileSync(W+'/env.json')));await p.evaluate(()=>seek(0));return p};
const go=async(p,t,path)=>{await p.evaluate(t=>seek(t),t);await p.screenshot({path,type:'jpeg',quality:94})};
if(flag){const T=list.split(',');await Promise.all([0,1,2,3].map(async k=>{const p=await open();for(let i=k;i<T.length;i+=4)await go(p,+T[i],`${W}/st-${String(i).padStart(2,'0')}.jpg`)}));await b.close();return}
fs.rmSync(W+'/f',{recursive:true,force:true});fs.mkdirSync(W+'/f');const tot=Math.round(END*FPS);let nx=0;
await Promise.all(Array.from({length:N},async()=>{const p=await open();for(;;){const s=nx;nx+=24;if(s>=tot)break;for(let i=s;i<Math.min(tot,s+24);i++)await go(p,i/FPS,`${W}/f/${String(i).padStart(5,'0')}.jpg`)}}));await b.close();console.log('frames',tot)})()
