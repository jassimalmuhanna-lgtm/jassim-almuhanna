// JLab reel "حفلة التخرج: فرحة ولا مبالغة؟" - deterministic canvas timeline: seek(t). 120 bpm, beat = 0.5s.
const cv=document.getElementById('c'),g=cv.getContext('2d'),W=1080,H=1920,TOTAL=31;
const NAVY='#0A1633',NAVY2='#16265c',OR='#FF7A1A',CR='#FFF3E2',PEACH='#FFC39A',PINK='#FF9FA8',GOLD='#FFC845',BLUE='#4470F5',SKIN='#F2BE94',HAIR='#2a1a16',GREEN='#25D366';
const img={};const load=n=>new Promise(r=>{const i=new Image;i.onload=r;i.src=n+'.png';img[n]=i});
const READY=Promise.all([load('cat-arms'),load('cat-wave'),...['Big','Soft'].flatMap(f=>[document.fonts.load('40px '+f,'أبجد'),document.fonts.load('40px '+f,'abc')])]);
const SFX=[];const sfx=(t,type,gain=1)=>SFX.push({t,type,gain});
// ---- easing
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),P=(t,a,d)=>cl((t-a)/d),out=x=>1-(1-x)**3,io=x=>x<.5?4*x*x*x:1-(-2*x+2)**3/2,inn=x=>x*x*x;
const back=(x,k=1.9)=>x<=0?0:1+(k+1)*(x-1)**3+k*(x-1)**2,ela=x=>x<=0?0:x>=1?1:2**(-9*x)*Math.sin((x*10-.75)*2.094)+1;
const mix=(a,b,k)=>a+(b-a)*k,S=Math.sin,PI=Math.PI,beat=t=>Math.abs(S(t*PI*2)); // bounces twice per beat pair
const rnd=i=>{const x=S(i*127.1+3.3)*43758.5453;return x-Math.floor(x)};
// ---- draw helpers
function at(x,y,o,f){g.save();g.translate(x,y);if(o.r)g.rotate(o.r);if(o.s!=null||o.sx!=null)g.scale(o.sx??o.s,o.sy??o.s);if(o.a!=null)g.globalAlpha*=cl(o.a);f();g.restore()}
const circ=(x,y,r,c)=>{g.fillStyle=c;g.beginPath();g.arc(x,y,Math.max(0,r),0,7);g.fill()};
const ell=(x,y,a,b,c,r=0)=>{g.fillStyle=c;g.beginPath();g.ellipse(x,y,a,b,r,0,7);g.fill()};
const rr=(x,y,w,h,r,c)=>{g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()};
const poly=(c,...p)=>{g.fillStyle=c;g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.closePath();g.fill()};
const line=(c,w,...p)=>{g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.stroke()};
// sticker text: thick outline + hard drop shadow
function txt(s,x,y,size,o={}){at(x,y,o,()=>{g.font=`${size}px ${o.f||'Big'}`;g.textAlign=o.al||'center';g.textBaseline='middle';g.direction='rtl';g.lineJoin='round';
 const w=o.o===null?0:(o.w||size*.17);
 if(w){g.strokeStyle=g.fillStyle=o.sh||'rgba(0,0,0,.28)';g.lineWidth=w;g.strokeText(s,0,size*.07);g.strokeStyle=o.o||NAVY;g.strokeText(s,0,0)}
 g.fillStyle=o.c||'#fff';g.fillText(s,0,0)})}
// each word pops in on its own (right to left)
function words(s,x,y,size,t0,t,o={}){const ws=s.split(' ');g.font=`${size}px ${o.f||'Big'}`;const sp=size*.26,wd=ws.map(w=>g.measureText(w).width),tot=wd.reduce((a,b)=>a+b)+sp*(ws.length-1);let cx=x+tot/2;
 ws.forEach((w,i)=>{const p=P(t,t0+i*(o.st??.12),.35);if(p>0)txt(w,cx-wd[i]/2,y+(1-out(p))*60,size,{...o,s:back(p),r:(1-out(p))*(i%2?.25:-.25)+(o.r||0),c:(o.hl||[]).includes(i)?(o.hc||OR):o.c});cx-=wd[i]+sp})}
function bg(a,b,cy=1100){const q=g.createRadialGradient(540,cy,60,540,cy,1250);q.addColorStop(0,a);q.addColorStop(1,b);g.fillStyle=q;g.fillRect(-60,-60,W+120,H+120)}
function rays(t,c,cy=1150,a=.1){at(540,cy,{r:t*.12,a},()=>{for(let i=0;i<14;i++)at(0,0,{r:i*PI/7},()=>poly(c,[0,0],[1700,-150],[1700,150]))})}
function floor(c,y=1560){g.fillStyle=c;g.beginPath();g.ellipse(540,y+500,1300,520,0,0,7);g.fill()}
// ---- the graduate (origin = feet, ~560 tall)
function kid(x,y,s,o={}){const {t=0,mouth='smile',eyes='open',armL=.5,armR=.5,tilt=0,cap=0,look=0,bob=0,zz=0}=o;
at(x,y,{sx:s*(1+bob*.04),sy:s*(1-bob*.05),r:o.r||0},()=>{
 g.save();g.shadowColor='rgba(0,0,0,.0)';ell(0,4,130,20,'rgba(0,0,0,.22)');g.restore();
 for(const d of[-1,1]){rr(d*42-24,-60,48,50,14,SKIN);ell(d*48,-10,42,22,'#fff');ell(d*48,-3,42,12,OR)}
 const arm=(d,a)=>at(d*78,-240,{r:-d*a},()=>{poly('#345ad0',[-26,-10],[26,-10],[46,128],[-46,128]);ell(0,128,46,13,'#2643a8');circ(0,146,27,SKIN);if(d>0&&o.dip){at(0,150,{r:.5},()=>{rr(-85,-17,170,34,16,'#FFF8E6');rr(-12,-20,24,40,5,OR);ell(85,0,8,17,'#e6d8b4')})}});
 arm(-1,armL);if(!o.front)arm(1,armR);
 g.fillStyle=BLUE;g.beginPath();g.moveTo(-72,-272);g.quadraticCurveTo(0,-300,72,-272);g.lineTo(140,-52);g.quadraticCurveTo(0,-22,-140,-52);g.closePath();g.fill();
 line('#2f55c9',5,[0,-150],[0,-40]);
 poly(OR,[-60,-284],[-22,-284],[4,-190],[32,-120],[-12,-112],[-38,-180]);poly('#ff9442',[60,-284],[22,-284],[-4,-190],[-32,-120],[12,-112],[38,-180]);
 if(o.front)arm(1,armR);
 at(0,-280,{r:tilt},()=>{
  ell(0,-14,30,34,'#dba57b');circ(-124,-124,26,SKIN);circ(124,-124,26,SKIN);circ(-124,-124,13,'#e09f78');circ(124,-124,13,'#e09f78');
  ell(0,-150,134,128,HAIR);ell(0,-124,124,116,SKIN);
  g.fillStyle=HAIR;g.beginPath();g.ellipse(0,-196,112,48,0,PI,0);g.quadraticCurveTo(70,-170,30,-196);g.quadraticCurveTo(0,-164,-34,-196);g.quadraticCurveTo(-80,-166,-112,-196);g.fill();
  ell(-76,-84,24,15,'rgba(255,110,90,.38)');ell(76,-84,24,15,'rgba(255,110,90,.38)');
  const bl=eyes==='open'&&(t%2.3)<.12;
  for(const d of[-1,1]){const ex=d*48;
   if(eyes==='closed'||bl){g.strokeStyle=HAIR;g.lineWidth=8;g.lineCap='round';g.beginPath();g.arc(ex,-126,20,.25,PI-.25);g.stroke()}
   else if(eyes==='half'){g.save();g.beginPath();g.rect(ex-30,-122,60,40);g.clip();ell(ex,-120,23,27,'#fff');circ(ex+look*8,-112,14,HAIR);g.restore();line(HAIR,8,[ex-26,-122],[ex+26,-122])}
   else{const w=eyes==='wide'?1.22:1;ell(ex,-120,23*w,27*w,'#fff');circ(ex+look*9,-116,15,HAIR);circ(ex+look*9+5,-122,5,'#fff')}
   const by=-162-(eyes==='wide'?12:0),hp=mouth==='smile'?-3:6;line(HAIR,7,[ex-20,by+(d<0?hp:0)],[ex,by-(mouth==='smile'?7:0)],[ex+20,by+(d>0?hp:0)])}
  ell(0,-96,11,8,'#e09f78');
  if(mouth==='smile'){g.fillStyle='#8d2f2f';g.beginPath();g.arc(0,-74,34,0,PI);g.closePath();g.fill();rr(-22,-74,44,11,3,'#fff');ell(0,-46,16,7,'#ff8b8b')}
  else if(mouth==='flat')line('#8d2f2f',8,[-20,-58],[20,-58]);
  else if(mouth==='o')ell(0,-58,15,18,'#8d2f2f');
  else if(mouth==='yawn'){ell(0,-54,30,12+30*(o.yw??1),'#8d2f2f');ell(0,-54+24*(o.yw??1),18,10,'#ff8b8b')}
  else if(mouth==='sleep'){ell(0,-58,12,9+4*S(t*3),'#8d2f2f');ell(16,-46,5,10+4*S(t*3),'#bfe6ff')}
  at(0,-214-cap,{r:cap*.004},()=>{poly('#2f55c9',[-96,0],[96,0],[84,-52],[-84,-52]);poly(BLUE,[0,-112],[182,-60],[0,-8],[-182,-60]);poly('#5c84ff',[0,-112],[182,-60],[0,-52],[-182,-60]);circ(0,-62,10,OR);
   const sw=S(t*5)*14;line(OR,6,[0,-62],[-128,-44],[-132+sw*.5,10]);rr(-144+sw,8,24,40,6,OR)});
 })})}
// ---- wedding props
const rose=(x,y,r,c)=>{circ(x,y,r,c[0]);circ(x+r*.12,y+r*.05,r*.72,c[1]);circ(x-r*.05,y,r*.42,c[0]);circ(x+r*.05,y,r*.18,c[1])};
const RC=[['#FF7A1A','#ff9a4d'],['#fff','#ffe4d0'],['#FFB487','#ffcfae'],['#FF9FA8','#ffc0c6']];
function arch(x,y,s,fl=1,t=0){at(x,y,{s},()=>{ // origin bottom-centre
 rr(-430,-14,860,44,20,'#fff');rr(-370,-48,740,40,18,'#ffe7d2');
 g.fillStyle='#fff8ee';g.beginPath();g.moveTo(-330,-48);g.lineTo(-330,-470);g.arc(0,-470,330,PI,0);g.lineTo(330,-48);g.fill();
 for(let i=-6;i<=6;i++)line(i%2?'#ffe6d0':'#fff',22,[i*47,-52],[i*40,-700+Math.abs(i)**2*9]);
 for(const d of[-1,1]){g.fillStyle='#FFC39A';g.beginPath();g.moveTo(d*325,-480);g.quadraticCurveTo(d*120,-560,0,-770);g.quadraticCurveTo(d*330,-760,d*330,-480);g.quadraticCurveTo(d*300,-300,d*230,-240);g.quadraticCurveTo(d*330,-160,d*325,-48);g.lineTo(d*250,-48);g.quadraticCurveTo(d*280,-180,d*222,-240);g.quadraticCurveTo(d*250,-380,d*325,-480);g.fill();circ(d*228,-240,16,GOLD)}
 // throne
 rr(-170,-330,340,290,90,GOLD);rr(-146,-306,292,250,74,'#fff');rr(-196,-150,392,100,40,GOLD);rr(-172,-146,344,62,28,'#fff');
 // flowers around the arch
 const N=30;for(let i=0;i<=N;i++){const k=i/N,p=back(cl(fl*1.6-Math.abs(k-.5)*1.2));let fx,fy;if(k<.22){fx=-335;fy=-60-410*k/.22}else if(k>.78){fx=335;fy=-60-410*(1-k)/.22}else{const a=PI+PI*(k-.22)/.56;fx=335*Math.cos(a);fy=-470+335*S(a)}
  ell(fx+26,fy+18,26*p,13*p,'#6fae7c',i);rose(fx+14*S(i*5),fy+10*S(i*3),(36+12*rnd(i))*p,RC[i%4])}
})}
function balloon(x,y,s,c,t,i){at(x+S(t*1.6+i)*12,y+S(t*2.1+i*2)*10,{s,r:S(t*1.6+i)*.07},()=>{line('rgba(255,255,255,.55)',4,[0,84],[S(t*3+i)*14,170],[0,260]);ell(0,0,68,82,c);poly(c,[-14,92],[14,92],[0,76]);ell(-24,-30,13,22,'rgba(255,255,255,.55)',.4)})}
const BC=[OR,'#fff',PINK,GOLD,PEACH,BLUE];
function confetti(t,t0,n=70,dur=4,col=[OR,'#fff',GOLD,PINK,BLUE]){const u=t-t0;if(u<0||u>dur)return;for(let i=0;i<n;i++){const v=260+rnd(i)*340,x=rnd(i+50)*W+S(u*2+i)*40,y=-120-rnd(i+9)*700+v*u*1.7;at(x,y,{r:u*4*(rnd(i+3)-.5)*3+i,sx:1,sy:S(u*7+i)},()=>rr(-11,-16,22,32,5,col[i%col.length]))}}
function burst(t,t0,x,y,n=26){const u=t-t0;if(u<0||u>1.1)return;for(let i=0;i<n;i++){const a=i/n*2*PI+rnd(i),v=500+rnd(i+7)*700,k=out(u/1.1);at(x+Math.cos(a)*v*k*.8,y+S(a)*v*k*.8+500*u*u,{r:u*9+i,a:1-inn(u/1.1)},()=>i%3?rr(-12,-12,24,24,6,BC[i%6]):circ(0,0,13,BC[i%6]))}}
function drummer(x,y,s,t,d,skin='#d9a076'){const h=Math.max(0,S(t*PI*4+(d>0?0:PI)));at(x,y-h*26,{sx:s*d,sy:s,r:S(t*PI*2)*.05*d},()=>{ // man in thobe with frame drum
 ell(0,h*26+6,110,16,'rgba(0,0,0,.18)');ell(-34,-6,36,16,'#7a4a2a');ell(34,-6,36,16,'#7a4a2a');
 poly('#fff',[-84,-320],[84,-320],[104,-16],[-104,-16]);line('#dfe4ee',5,[0,-300],[0,-180]);
 circ(0,-400,78,skin);g.fillStyle='#fff';g.beginPath();g.moveTo(-96,-290);g.quadraticCurveTo(-112,-500,0,-500);g.quadraticCurveTo(112,-500,96,-290);g.lineTo(62,-300);g.quadraticCurveTo(84,-440,0,-446);g.quadraticCurveTo(-84,-440,-62,-300);g.fill();line('#1b1b1b',13,[-80,-454],[-40,-476],[40,-476],[80,-454]);line('#1b1b1b',9,[-82,-438],[-40,-460],[40,-460],[82,-438]);
 line(HAIR,7,[-40,-412],[-16,-412]);line(HAIR,7,[16,-412],[40,-412]);g.fillStyle='#8d2f2f';g.beginPath();g.arc(0,-376,24,0,PI);g.fill();line(HAIR,12,[-26,-384],[0,-390],[26,-384]);
 circ(70,-210,86,'#b5672f');circ(70,-210,72,'#ffe9cc');circ(70,-210,18+h*16,'rgba(255,122,26,.35)');
 line('#fff',40,[-70,-290],[-60,-210],[mix(30,54,h),mix(-250,-214,h)]);circ(mix(36,60,h),mix(-252,-214,h),23,skin)})}
function cat(n,x,y,h,o={}){const i=img[n],w=h*i.width/i.height;at(x,y,o,()=>g.drawImage(i,-w*(n==='cat-arms'?.41:.44),-h,w,h))}
// cats never speak: only a meow bubble, wobbling with the tone
function meow(s,x,y,t0,t1,t,r){const p=P(t,t0,.3);if(p<=0||t>t1)return;const k=S((t-t0)*26)*.05*(1-P(t,t0,.7)),d=r<0?1:-1;at(x,y,{s:back(p)*(1-P(t,t1-.15,.15)),r:r+k},()=>{poly('#fff',[d*70,60],[d*125,30],[d*165,120]);ell(0,0,165,98,'#fff');txt(s,0,0,120,{o:null,c:NAVY})})}
// ================= SCENES =================
function s1(t){ // hook
 bg(NAVY2,NAVY,1200);const grow=ela(P(t,2,.9));rays(t,OR,1200,.05+.17*cl(grow));floor('#0d1c48');
 if(t>2)arch(540,1610,.95*grow,P(t,2.2,.9),t);
 for(let i=0;i<6;i++){const p=back(P(t,2.35+i*.07,.5));if(p>0)balloon([110,215,95,970,870,990][i],[1190,1030,900,1190,1030,900][i],1.05*p,BC[i],t,i)}
 const sc=t>2;kid(540,1610,mix(1.02,.62,io(P(t,1.85,.35))),{t,eyes:sc?'wide':'open',mouth:sc?'o':'smile',armL:sc?.5+.1*S(t*9):2.35+.35*S(t*9),armR:sc?.5:.6,dip:1,bob:sc?0:beat(t),look:sc?S(t*3):0});
 burst(t,2.15,540,1150,36);
 if(t<1.55){const o=1-P(t,1.42,.13);txt('عمره',540,400,190,{s:back(P(t,-.3,.4))*o});txt('٥ سنين',540,610,250,{c:OR,s:back(P(t,-.1,.4))*o,r:S(t*7)*.025})}
 else{words('وحفلته',t>2?500:540,300,160,1.5,t);
  const b=P(t,2,.5);if(b>0)txt('أكبر',540,570,mix(120,370,cl(ela(b),0,1.12)),{c:OR,o:'#fff',w:26,r:S(t*12)*.02*(1-P(t,2.5,.8))});
  words('من عرسي!',540,800,150,2.6,t,{st:.2})}
}
function s2(t){ // promise: the judge
 bg('#ff9a45',OR,900);rays(t,'#fff',950,.13);
 words('تعالوا نحكم',540,330,180,4.35,t,{o:NAVY,st:.22});
 const up=back(P(t,4.3,.55),1.3),hit=[5,5.5].map(q=>t>=q?Math.exp(-(t-q)*9):0),j=hit[0]+hit[1];
 cat('cat-arms',540,1420+(1-up)*1200,730,{sy:1-j*.03,sx:1+j*.02,r:S(t*2.4)*.018});
 at(0,(1-up)*900+j*8,{},()=>{rr(120,1330,840,90,24,'#8a4a22');rr(160,1410,760,600,10,'#6f3917');rr(210,1465,660,400,20,'#7d4420');txt('القاضي أبو خلف',540,1560,92,{c:GOLD,o:null})});
 // gavel
 const ph=t<4.75?0:t<5?P(t,4.75,.25):t<5.08?1-P(t,5,.06):t<5.42?P(t,5.1,.3):1-P(t,5.42,.08);
 at(930,1310+(1-up)*900,{r:.15+.75*ph},()=>{line('#5a2d12',30,[0,0],[-150,-10]);rr(-235,-75,100,130,18,'#a65b2b');rr(-245,-82,120,24,10,GOLD);rr(-245,40,120,24,10,GOLD)});
 [['فرحة',5,810,-.1,NAVY],['مبالغة',5.5,275,.1,NAVY]].forEach(([w,q,x,r,c],i)=>{const p=P(t,q,.35);if(p>0)at(x,560,{s:mix(2.2,1,out(p)),a:p*3,r:r+S(t*4+i)*.03},()=>{const ww=i?430:370;rr(-ww/2,-88,ww,176,40,i?CR:NAVY);txt(w,0,4,140,{o:null,c:i?NAVY:'#fff'})})});
 meow('ماو!',205,1000,5.62,6.4,t,-.12);
 if(t>5.7)txt('ولا',555,565,100,{s:back(P(t,5.7,.3)),o:NAVY});
}
const IT=[['كوشة!',6.5],['بالونات!',7.5],['ورد!',8.5],['زفّة!!',9.5]];
function s3(t){ // evidence piles up, then everything drops
 const stop=t>=11.5,fall=inn(P(t,11.5,.6)),ft=Math.min(t,11.5);
 if(!stop)bg('#fff',CR,1100);else bg('#fff',CR,1100);
 rays(ft,PEACH,1150,stop?.12:.34);floor('#ffd9b8');
 const dr=(i,f)=>at(0,fall*(1500+i*260),{r:fall*(i%2?.18:-.18)},f);
 const a=ela(P(ft,6.5,.9));if(a>0)dr(0,()=>arch(540,1590,1.02*a,P(ft,8.5,.7),ft));
 for(let i=0;i<12;i++){const p=back(P(ft,7.5+i*.05,.5));if(p>0)at(0,-inn(P(t,11.5+i*.03,.8))*1800,{},()=>balloon(i%2?60+rnd(i)*230:790+rnd(i)*230,860+(i*61%430)+(1-p)*700,.95,BC[i%6]==='#fff'?GOLD:BC[i%6],t,i))}
 if(ft>8.5)dr(1,()=>{for(let i=0;i<18;i++){const u=(ft-8.5)*1.1-i*.05;if(u>0){const y=750+u*(300+rnd(i)*250);if(y<1650)at(rnd(i+4)*W,y,{r:u*3+i},()=>rose(0,0,24+rnd(i)*14,RC[[0,3,2][i%3]]))}}
   for(const d of[-1,1])at(540+d*350,1640,{s:back(P(ft,8.55,.45))},()=>{poly('#d9b26a',[-46,0],[46,0],[66,-130],[-66,-130]);for(let k=0;k<9;k++)rose(-70+k%3*68,-160-Math.floor(k/3)*52,42,RC[(k*3+1)%4===1?0:(k*3)%4])})});
 if(ft>9.4)for(const d of[-1,1]){const p=out(P(ft,9.4,.45));at(d*inn(P(t,11.55,.55))*700,0,{},()=>drummer(540+d*(330+(1-p)*600),1740,1.12,ft,-d,d>0?'#d9a076':'#c98d62'))}
 const calm=P(t,11.5,.2),danc=!stop&&t>9.5;
 kid(540,1640,mix(.72,1.0,io(P(t,11.9,.5))),{t,eyes:stop?(t<13?'open':'open'):'wide',mouth:stop?(t<12.6?'flat':'smile'):'o',look:stop?0:S(ft*5),armL:stop?.35:danc?1.2+.8*S(t*12):.6+.25*S(t*8),armR:stop?mix(.35,2.3,back(P(t,12.6,.4))):.6,dip:1,bob:stop?0:beat(ft)*(danc?1.6:.7)});
 // words: each one behaves like its meaning
 IT.forEach(([w,q],i)=>{const nx=i<3?IT[i+1][1]:11.4;if(t<q||t>nx)return;const p=P(t,q,.45),e=P(t,nx-.12,.12);let o={c:OR,o:'#fff',sh:'rgba(10,22,51,.25)',w:40,s:mix(1,.0,e)},y=545,z=290;
  if(i===0){o.sx=ela(p)*(1-e);o.sy=(2-ela(p))*(1-e);delete o.s}
  if(i===1){y=545+(1-out(p))*500-10*S(t*5);o.r=S(t*4)*.06;z=260;o.c=BLUE}
  if(i===2){o.s=back(p)*(1-e);o.r=(1-out(p))*-2.5;o.c='#ff6f7d'}
  if(i===3){const k=beat(t);y=570;o.sx=(1+.1*k)*back(p)*(1-e);o.sy=(1-.12*k+.04)*back(p)*(1-e);o.r=S(t*PI*4)*.07;delete o.s;z=300}
  txt(w,540,y,z,o)});
 if(t>=6.5&&t<11.4)txt('الدليل '+['الأول','الثاني','الثالث','الرابع'][Math.min(3,Math.floor(t-6.5))],540,305,84,{f:'Soft',o:null,c:NAVY,s:back(P((t-6.5)%1+(t>10.5?1:0),0,.2))});
 if(t>=11.8){words('وكل اللي سوّاه؟',540,370,150,11.8,t,{c:NAVY,o:'#fff',st:.12});
  ['أ','ب','ت'].forEach((l,i)=>{const q=12.6+i*.2,p=P(t,q,.45);if(p>0)at(810-i*270,650+(1-out(p))*-300+S(t*3+i)*6,{r:(i-1)*-.08+(1-out(p))*1.5,s:back(p)},()=>{rr(-98,-90,196,196,34,'rgba(10,22,51,.2)');rr(-98,-104,196,196,34,[OR,BLUE,'#ff6f7d'][i]);txt(l,0,[14,-26,6][i],170,{o:null})})});
  if(t>13.15)words('حفظ الحروف!',540,870,130,13.15,t,{c:OR,o:'#fff',st:.1})}
}
const MSG=[['أم سارة','فرحة! أول تخرج ما يتكرر 😍',15,OR],['أم علي','الفستان ينلبس مرة وحدة بس 🙃',16.4,'#7aa2ff'],['أم سارة','خلوا العيال يفرحون!',17.8,OR],['أم يوسف','العيال؟ ولا إحنا؟ 👀',19,'#ff8fa0'],[null,'أم سارة غادرت المجموعة',20.4]];
function s4(t){ // chat fight
 bg('#1d3a8f',NAVY,1000);rays(t,'#fff',1000,.05);
 const T1=t<20.3;if(t<14.9){}words('بس في رأي ثاني…',540,330,130,14.1,t,{hl:[2,3],st:.09});
 const up=out(P(t,14.3,.5)),zg=P(t,21.3,.45);let shake=0;
 at(540,1130+(1-up)*1500,{s:1-inn(zg),r:(1-up)*.25+inn(zg)*2.5+S(t*3)*.008},()=>{
  rr(-455,-655,910,1330,84,'#050b1c');rr(-430,-630,860,1280,64,'#efe6da');
  g.save();g.beginPath();g.roundRect(-430,-630,860,1280,64);g.clip();g.fillStyle='#0f6a5b';g.fillRect(-430,-630,860,160);circ(350,-550,52,PEACH);txt('👩',350,-546,56,{o:null});txt('أمهات الروضة',280,-572,56,{o:null,al:'right',f:'Soft'});
  const lt=MSG.filter(m=>m[0]).find(m=>t<m[2]&&t>m[2]-.7);txt(lt?lt[0]+' تكتب'+'.'.repeat(1+Math.floor(t*6)%3):'متصلات الآن',280,-512,36,{o:null,al:'right',f:'Soft',c:'#c9f2e6'});
  let y=-435;MSG.forEach((m,i)=>{const p=P(t,m[2],.35);if(p<=0)return;
   if(m[0]){const me=i%2;g.font='50px Soft';const w=Math.max(g.measureText(m[1]).width+76,330),x=me?-395:395-w;at(me?x:x+w,y+170,{s:back(p,1.4),r:i===3?S(t*22)*.025*(1-P(t,19,.7)):0},()=>{const X=me?0:-w;rr(X,-166,w,176,34,'rgba(0,0,0,.13)');rr(X,-172,w,176,34,me?'#dcf8c6':'#fff');txt(m[0],X+w-34,-132,38,{o:null,al:'right',f:'Soft',c:m[3]===OR?'#e05f00':m[3]==='#7aa2ff'?'#2d5be0':'#d8405a'});txt(m[1],X+w-34,-60,50,{o:null,al:'right',f:'Soft',c:'#1b2233'})});y+=202}
   else at(0,y+70,{s:back(p)},()=>{rr(-330,-48,660,96,40,'#ffe1a8');txt(m[1],0,2,46,{o:null,f:'Soft',c:'#6b4a00'})})});
  g.restore()});
 // floating reactions
 [[16.7,'😂'],[16.9,'😂'],[19.3,'🔥'],[19.45,'😂'],[19.6,'🔥'],[19.75,'😂'],[19.9,'👏'],[20.6,'😱'],[20.75,'😂']].forEach(([q,e],i)=>{const u=t-q;if(u>0&&t<(i<2?18.4:i<7?20.5:21.4))txt(e,i<2?460+i*160:i<7?260+(i-2)*140:460+(i-7)*160,1716-Math.abs(S(u*6))*26*Math.exp(-u),104,{o:null,s:back(P(u,0,.25)),r:S(u*9)*.15*Math.exp(-u)})});
}
function s5(t){ // ask the graduate, answer: sleep
 const sl=io(P(t,24.9,.8));bg('#ffa552',OR,1200);g.globalAlpha=sl;bg('#23397f',NAVY,1200);g.globalAlpha=1;rays(t,'#fff',1200,.13*(1-sl));
 if(sl>0)for(let i=0;i<34;i++)circ(rnd(i)*W,rnd(i+77)*1000,2+3*rnd(i+5)+1.5*S(t*3+i),`rgba(255,235,190,${sl*.8})`);
 if(sl>0)at(200,330-(1-back(sl))*400,{a:1-P(t,24.9,.01)*0},()=>{circ(0,0,86,GOLD);circ(38,-24,74,'#101e4a')});
 floor(sl>.5?'#101d4b':'#e8640a');
 if(t<23.4){const e=1-P(t,23.25,.15);at(540,0,{sx:1,sy:1},()=>{});words('والخريج؟',540,350,230,21.8,t,{o:NAVY,s:e});if(t>22.3)words('شنو رايه؟',540,590,190,22.3,t,{o:NAVY,c:CR})}
 const z=mix(1.15,1.5,io(P(t,23.2,.6))),yw=S(PI*P(t,23.5,1)),n=P(t,24.9,.7);
 const dip=n+.05*S(t*2)*n;
 kid(540,mix(1690,1840,io(P(t,23.2,.6))),z,{t,eyes:t<22.4?'open':t<23.5?'open':t<24.4?(yw>.5?'closed':'half'):t<24.9?'half':'closed',mouth:t<23.5?'flat':t<24.5?'yawn':t<24.9?'flat':'sleep',yw,look:t<23.4?S(t*4):0,tilt:.42*ela(P(t,24.9,.9))*(1)+.02*S(t*2)*n-.1*yw,armL:.35,armR:t<23.4?.35:mix(.35,2.6,yw),cap:0,bob:n*.5*(1+S(t*2.2))});
 // reporters' mics
 const m=out(P(t,22.1,.4))-inn(P(t,24.6,.4));for(const d of[-1,1])at(540+d*(330+(1-m)*600),1560,{r:-d*.55},()=>{rr(-34,0,68,460,30,'#1a2342');rr(-62,-34,124,74,16,d>0?NAVY2:CR);txt(d>0?'فرحة':'مبالغة',0,3,d>0?46:38,{o:null,c:d>0?'#fff':NAVY});circ(0,-92,66,'#3c4668');for(let i=-2;i<=2;i++)line('#59648c',4,[-58,-92+i*22],[58,-92+i*22])});
 if(t>24.1){txt('أبي',760,560,210,{s:back(P(t,24.1,.4)),o:NAVY});
  // the word "أنام" itself lies down
  const f=P(t,24.4,.3),l=io(P(t,25,.7));if(f>0)txt('أنام',mix(385,400,l),mix(560,590,l),270,{s:back(f),r:-.26*l+.012*S(t*2),c:mix(0,1,l)>.5?'#ffd9a0':'#fff',o:NAVY})}
 if(t>25.2)for(let i=0;i<4;i++){const u=((t-25.2)*.7+i*.25)%1;if(t-25.2>i*.35)txt('Z',760+u*170+S(u*7)*24,1130-u*420,60+u*90,{a:S(u*PI),r:.2,o:null,c:'#cfe0ff'})}
}
function s6(t){ // vote
 const a=out(P(t,27,.45));bg(NAVY2,NAVY);
 g.save();g.translate(0,0);poly(OR,[W+60-(a*W/2+60)*1,-10],[W+60,-10],[W+60,H+10],[W-(a*W/2)-60*a,H+10]);poly(CR,[-60,-10],[a*W/2+0,-10],[a*W/2-60*a,H+10],[-60,H+10]);g.restore();
 const b=beat(t);confetti(t,28.1,40,3.2);
 txt('فرحة',812,430,205,{s:back(P(t,27.3,.4))*(1+.04*b),r:-.06+.02*S(t*5),o:NAVY});txt('🥳',870,640,170,{o:null,s:back(P(t,27.45,.4)),r:.15*S(t*6)});
 txt('مبالغة',262,430,185,{s:back(P(t,27.6,.4))*(1.04-.04*b),r:.06-.02*S(t*5),c:OR,o:NAVY});txt('🙄',262,640,170,{o:null,s:back(P(t,27.75,.4)),r:-.15*S(t*6)});
 if(t>27.9)txt('ولا',535,520,110,{s:back(P(t,27.9,.3)),o:NAVY});
 const up=back(P(t,27.7,.5),1.2);cat('cat-wave',520,1500+(1-up)*1300,740,{r:S(t*PI*2)*.03,sy:1-.02*b});
 at(0,(1-back(P(t,28.1,.45),1.2))*700,{},()=>{rr(70,1330,940,250,60,'rgba(0,0,0,.25)');rr(70,1316,940,250,60,NAVY);txt('إنتِ ويا منو؟',540,1390,104,{o:null,c:GOLD});txt('اكتبيها بالتعليقات 👇',540,1500,74,{o:null,f:'Soft'})});
 if(t>28.7)at(540,1645,{s:back(P(t,28.7,.4))},()=>{rr(-190,-48,380,96,48,NAVY);txt('jlab.bh@',0,2,56,{o:null,c:OR,f:'Soft'})});
meow('مياو؟',215,880,28.85,30.8,t,-.12);
}
// ---- transitions, each one built for its own pair of shots
function draw(t){
 if(t<4)s1(t);
 else if(t<4.35){const k=io(P(t,4,.35));s2(t);g.save();g.beginPath();g.rect(0,0,W,H);g.moveTo(540+k*1300,1150);g.arc(540,1150,k*1300,0,2*PI);g.clip('evenodd');at(540,1150,{s:1+k*1.8},()=>{g.translate(-540,-1150);s1(3.99)});g.restore();g.strokeStyle=GOLD;g.lineWidth=30*(1-k);g.beginPath();g.arc(540,1150,k*1300,0,7);g.stroke()}
 else if(t<6.15)s2(t);
 else if(t<6.95){t<6.5?s2(t):s3(t);const k=P(t,6.15,.8); // balloons rise past the lens
  for(let r=0;r<7;r++)for(let i=0;i<6;i++){const y=2350+r*190-k*3900+(i%2)*90;balloon(i*216+(r%2)*70-20,y,2.1,BC[(i+r*2)%6],t,i+r)}}
 else if(t<14.0)s3(t);
 else if(t<14.4){const k=io(P(t,14,.4));g.save();g.translate(k*W,0);s3(13.99);g.restore();if(k>0){g.save();g.beginPath();g.rect(0,0,k*W,H);g.clip();g.translate((k-1)*W,0);s4(t);g.restore()}}
 else if(t<21.35)s4(t);
 else if(t<21.75){s5(t);const k=io(P(t,21.35,.4));g.save();g.beginPath();g.arc(540,1250,(1-k)*1500,0,7);g.clip();s4(t);g.restore()}
 else if(t<27)s5(t);
 else if(t<27.45){s5(26.99);const a=out(P(t,27,.45));g.save();g.beginPath();g.rect(0,0,a*W/2+2,H);g.rect(W-a*W/2-2,0,W/2+2,H);g.clip();s6(t);g.restore()}
 else s6(t);
}
window.seek=t=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;draw(t)};
// ---- sound events (all on visible motion)
sfx(0,'pop');sfx(.12,'pop');sfx(1.5,'pop');sfx(1.85,'inflate');sfx(2.15,'boom');sfx(2.2,'sparkle');[2.35,2.42,2.49,2.56].forEach(x=>sfx(x,'pop',.5));sfx(2.6,'pop',.8);sfx(2.8,'pop',.8);
sfx(4,'whoosh');sfx(4.35,'pop',.6);sfx(5,'gavel');sfx(5.5,'gavel');sfx(6.15,'rise');
sfx(6.5,'boom',.7);sfx(6.55,'boing');for(let i=0;i<10;i++)sfx(7.5+i*.05,'pop',.45);sfx(7.55,'squeak',.5);sfx(8.5,'sparkle');sfx(9.45,'zagh');
sfx(11.5,'scratch');sfx(11.75,'crash',.8);[0,1,2].forEach(i=>sfx(12.62+i*.2,'note'+i));sfx(13.15,'pop');sfx(13.25,'pop');
sfx(14,'whoosh');sfx(14.35,'swish');[15,16.4,17.8,19].forEach((x,i)=>{for(let k=0;k<5;k++)sfx(x-.6+k*.11,'key',.7);sfx(x,'msg',i===3?1.2:1)});sfx(19.3,'sting');[16.7,19.45,20.6].forEach(x=>sfx(x,'pop',.4));sfx(20.4,'leave');sfx(21.35,'swish');
sfx(21.8,'pop');sfx(22.1,'whoosh',.6);sfx(22.3,'pop');sfx(22.42,'pop');sfx(23.5,'yawn');sfx(24.1,'pop',.6);sfx(24.4,'pop',.6);sfx(24.9,'slide');sfx(25.5,'snore');sfx(26.3,'snore',.8);
sfx(27,'whoosh');sfx(27.3,'pop');sfx(27.6,'pop');sfx(27.7,'boing',.6);sfx(28.1,'swish');sfx(28.7,'ding');
sfx(5.62,'meow:no',1);sfx(28.85,'meow:what',1);
