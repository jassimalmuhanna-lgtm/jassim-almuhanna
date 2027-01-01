// node render.js مجلد_الأصول [--stills 1,2]  (الأصول والصوت مو في المستودع)
const{chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const D=path.resolve(process.argv[2]),st=process.argv.indexOf('--stills'),N=Math.round(JSON.parse(fs.readFileSync(D+'/time.json')).end*30);
(async()=>{const s=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u=='/'?path.join(__dirname,'index.html'):path.join(D,path.normalize(u));fs.readFile(f,(e,b)=>{r.writeHead(e?404:200,{'content-type':f.endsWith('html')?'text/html':'application/octet-stream'.replace('application/octet-stream',f.endsWith('jpg')?'image/jpeg':f.endsWith('png')?'image/png':'application/octet-stream')});r.end(b)})}).listen(0);
const b=await chromium.launch(),U='http://127.0.0.1:'+s.address().port+'/';fs.mkdirSync(D+'/f',{recursive:true});
const pg=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(U);await p.evaluate(()=>init());return p};
if(st>0){const p=await pg();for(const t of process.argv[st+1].split(',')){await p.evaluate(t=>seek(t),+t);await p.screenshot({path:`${D}/s_${t}.jpg`,type:'jpeg',quality:85})}}
else{let i=0;await Promise.all([0,1,2,3].map(async()=>{const p=await pg();for(;;){const n=i++;if(n>=N)break;const f=`${D}/f/${String(n).padStart(5,'0')}.jpg`;if(fs.existsSync(f))continue;await p.evaluate(t=>seek(t),n/30);await p.screenshot({path:f,type:'jpeg',quality:93});if(n%600==0)console.log(n)}}))}
await b.close();s.close()})()
