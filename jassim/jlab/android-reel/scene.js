import * as THREE from 'three';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
const W=1080,H=1920,cv=document.getElementById('c'),X=cv.getContext('2d');
const OR='#FF7A1A',NV='#0A1633',WH='#fff';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),P=(t,a,b)=>cl((t-a)/(b-a)),mix=(a,b,k)=>a+(b-a)*k;
const io=k=>k*k*(3-2*k),out=k=>1-Math.pow(1-k,3),inn=k=>k*k*k,back=k=>{const c=1.70158;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const mk=(w=W,h=H)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const img=s=>new Promise(r=>{const i=new Image;i.onload=()=>r(i);i.src='as/'+s});
const [photo,blur,sad,joy,mini,mrj]=await Promise.all(['photo.jpg','blur.jpg','sad.jpg','joy.jpg','mini.png','mrj.jpg'].map(img));
await Promise.all([document.fonts.load('900 50px T','ا'),document.fonts.load('900 50px TL','A')]);
const F=s=>`900 ${s}px T,TL`;
const rr=(c,x,y,w,h,r)=>{c.beginPath();c.roundRect(x,y,w,h,r)};
const circ=(c,x,y,r)=>{c.beginPath();c.arc(x,y,Math.max(0,r),0,7)};
// ---- live words: fx per word
function words(t,t0,s,y,size,o={}){const ws=s.split(' ');X.save();X.font=F(size);X.direction='rtl';X.textAlign='center';X.textBaseline='middle';
 const sp=size*.24,w=ws.map(q=>X.measureText(q).width);let x=(o.x??W/2)+(w.reduce((a,b)=>a+b)+sp*(ws.length-1))/2;
 const gone=o.end?io(P(t,o.end,o.end+.35)):0;
 ws.forEach((q,i)=>{const st=t0+(o.at?o.at[i]:i*.16),k=out(P(t,st,st+.4)),cx=x-w[i]/2;x-=w[i]+sp;if(k<=0||gone>=1)return;
  X.save();X.globalAlpha=k*(1-gone);X.translate(cx,y+(1-k)*46-gone*30);const bl=(1-k)*14+gone*8;
  const fx=(o.fx||{})[i];if(fx)fx(t-st,q);if(bl>.3)X.filter=`blur(${bl}px)`;
  X.shadowColor='rgba(3,8,24,.75)';X.shadowBlur=26;X.shadowOffsetY=5;X.fillStyle=(o.hl||[]).includes(i)?OR:(o.col||WH);X.fillText(q,0,0);X.restore()});X.restore()}
const cover=(im,s=1,fx=.5,fy=.5,c=X)=>c.drawImage(im,W*fx-W*fx*s,H*fy-H*fy*s,W*s,H*s);
function bg(g=.5,gy=1150){X.fillStyle=NV;X.fillRect(0,0,W,H);const r=X.createRadialGradient(W/2,gy,40,W/2,gy,950);r.addColorStop(0,`rgba(255,122,26,${.62*g})`);r.addColorStop(.45,`rgba(150,60,30,${.3*g})`);r.addColorStop(1,'rgba(10,22,51,0)');X.fillStyle=r;X.fillRect(0,0,W,H)}
function dust(t,a=.5){X.save();for(let i=0;i<46;i++){const s=(i*73.13)%1,q=i*137.5;const x=(q*7.3+Math.sin(t*.5+i)*40)%W,y=H-((q*11.7+t*(18+i%5*9))%H);X.globalAlpha=a*(.25+.5*Math.abs(Math.sin(t+i)));X.fillStyle=i%3?'#ffc48c':'#fff';circ(X,x,y,1.5+i%4);X.fill()}X.restore()}
function topShade(a){const g=X.createLinearGradient(0,0,0,760);g.addColorStop(0,`rgba(5,11,28,${a})`);g.addColorStop(1,'rgba(5,11,28,0)');X.fillStyle=g;X.fillRect(0,0,W,760)}
const T1=mk(),x1=T1.getContext('2d');
// draw im through soft circle
function soft(im,cx,cy,r,f=260,s=1,fx=.5,fy=.5){if(r<=0)return;x1.globalCompositeOperation='source-over';x1.clearRect(0,0,W,H);cover(im,s,fx,fy,x1);x1.globalCompositeOperation='destination-in';const g=x1.createRadialGradient(cx,cy,Math.max(0,r-f),cx,cy,r);g.addColorStop(0,'#000');g.addColorStop(1,'rgba(0,0,0,0)');x1.fillStyle=g;x1.fillRect(0,0,W,H);X.drawImage(T1,0,0)}
// ---- 3D
const R=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});R.setSize(W,H);R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.05;
const env=new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;
const S1=new THREE.Scene;S1.environment=env;S1.environmentIntensity=.55;const cam=new THREE.PerspectiveCamera(32,W/H,.1,200);
const kl=new THREE.DirectionalLight('#ffb070',2.6);kl.position.set(-4,3,5);S1.add(kl);const rl=new THREE.DirectionalLight('#5d8bff',2.2);rl.position.set(5,2,-3);S1.add(rl);
const ph=new THREE.Group;S1.add(ph);const PW=2.1,PH=4.5;
function rs(w,h,r){const s=new THREE.Shape,x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.absarc(x+w-r,y+r,r,-Math.PI/2,0);s.lineTo(x+w,y+h-r);s.absarc(x+w-r,y+h-r,r,0,Math.PI/2);s.lineTo(x+r,y+h);s.absarc(x+r,y+h-r,r,Math.PI/2,Math.PI);s.lineTo(x,y+r);s.absarc(x+r,y+r,r,Math.PI,Math.PI*1.5);return s}
const body=new THREE.Mesh(new THREE.ExtrudeGeometry(rs(PW-.08,PH-.08,.24),{depth:.13,bevelEnabled:true,bevelSize:.04,bevelThickness:.04,bevelSegments:5,curveSegments:20}),new THREE.MeshStandardMaterial({color:'#1b1e27',metalness:.75,roughness:.32}));body.position.z=-.065;ph.add(body);
const sc=mk(720,1584),sx=sc.getContext('2d'),stx=new THREE.CanvasTexture(sc);stx.colorSpace=THREE.SRGBColorSpace;stx.anisotropy=8;
const sg=new THREE.ShapeGeometry(rs(PW-.14,PH-.14,.2),20),uv=sg.attributes.uv,po=sg.attributes.position;for(let i=0;i<uv.count;i++)uv.setXY(i,po.getX(i)/(PW-.14)+.5,po.getY(i)/(PH-.14)+.5);
const scr=new THREE.Mesh(sg,new THREE.MeshBasicMaterial({map:stx,toneMapped:false}));scr.position.z=.11;ph.add(scr);
for(let i=0;i<3;i++){const y=1.75-i*.52,x=.62;const a=new THREE.Mesh(new THREE.CylinderGeometry(.21,.21,.09,40),new THREE.MeshStandardMaterial({color:'#8c93a3',metalness:1,roughness:.2}));a.rotation.x=Math.PI/2;a.position.set(x,y,-.13);ph.add(a);
 const b=new THREE.Mesh(new THREE.CylinderGeometry(.165,.165,.1,40),new THREE.MeshPhysicalMaterial({color:'#05070f',roughness:.05,clearcoat:1}));b.rotation.x=Math.PI/2;b.position.set(x,y,-.135);ph.add(b);
 const c=new THREE.Mesh(new THREE.SphereGeometry(.075,24,16),new THREE.MeshPhysicalMaterial({color:'#1b2d66',roughness:.05,clearcoat:1}));c.position.set(x,y,-.13);ph.add(c)}
function screen(t){const w=720,h=1584;const ds=(im,x=0)=>{const s=h/H;sx.drawImage(im,(w-W*s)/2,0,W*s,h)};
 ds(photo);const sp=io(P(t,13.95,14.8))*w*.5; // left half blurry
 if(sp>1){sx.save();sx.beginPath();sx.rect(0,0,sp,h);sx.clip();ds(blur);sx.fillStyle='rgba(10,16,35,.18)';sx.fillRect(0,0,sp,h);sx.restore();sx.fillStyle='#fff';sx.fillRect(sp-3,0,6,h);circ(sx,sp,860,26);sx.fill();sx.fillStyle=NV;sx.font=F(30);sx.textAlign='center';sx.textBaseline='middle';sx.fillText('‹›',sp,858)}
 sx.fillStyle='rgba(0,0,0,.6)';sx.fillRect(0,1330,w,254);sx.fillStyle='#05070f';circ(sx,w/2,44,15);sx.fill();
 const pr=P(t,11.35,11.5)-P(t,11.5,11.75);sx.strokeStyle='#fff';sx.lineWidth=8;circ(sx,w/2,1445,72);sx.stroke();if(t<16.5){sx.fillStyle='#fff';circ(sx,w/2,1445,58-pr*14);sx.fill()}
 rr(sx,96,1405,80,80,18);sx.save();sx.clip();sx.drawImage(photo,-60,1150,400,710);sx.restore();
 sx.strokeStyle='#fff';sx.lineWidth=6;circ(sx,584,1445,34);sx.stroke();
 if(pr>0){sx.fillStyle=`rgba(5,8,20,${pr*.55})`;sx.fillRect(0,0,w,h)}stx.needsUpdate=true}
function phone(t){screen(t);const zi=io(P(t,10.3,11.2)),dn=inn(P(t,16.6,17.5));const spin=io(P(t,7.1,8.9));
 ph.rotation.y=mix(Math.PI*1.0-.35,Math.PI*2-.2,spin)+Math.sin(t*1.1)*.1*(1-zi)+zi*.2+Math.sin(t*.7)*.05*zi;ph.rotation.z=mix(.22,.05,spin)*(1-zi);ph.rotation.x=.05*Math.sin(t*.9)-dn*.9;
 ph.position.set(0,mix(-.75,-.92,zi)+Math.sin(t*1.4)*.05-dn*6,mix(-2.6,.9,zi)-dn*2);cam.position.set(0,0,12.4);cam.lookAt(0,0,0);cam.fov=32;cam.updateProjectionMatrix();R.render(S1,cam);X.drawImage(R.domElement,0,0)}
// ---- voxels
const GX=36,GY=64,S2=new THREE.Scene;S2.environment=env;S2.environmentIntensity=.12;const vl=new THREE.DirectionalLight('#ffd0a0',2.4);vl.position.set(-6,9,10);S2.add(vl);S2.add(new THREE.AmbientLight('#c9d0ff',.75));
const px=mk(GX,GY),pq=px.getContext('2d');pq.imageSmoothingQuality='high';pq.drawImage(photo,0,0,GX,GY);const pd=pq.getImageData(0,0,GX,GY).data;
const cg=new THREE.BoxGeometry(.94,.94,1);const vox=new THREE.InstancedMesh(cg,new THREE.MeshStandardMaterial({roughness:.85,metalness:0}),GX*GY);S2.add(vox);const lum=[];
{const c=new THREE.Color;for(let i=0;i<GX*GY;i++){c.setRGB(pd[i*4]/255,pd[i*4+1]/255,pd[i*4+2]/255,THREE.SRGBColorSpace);lum.push((pd[i*4]+pd[i*4+1]*.8+pd[i*4+2]*.6)/612);c.multiplyScalar(1.25);vox.setColorAt(i,c)}}
const vc=new THREE.PerspectiveCamera(36,W/H,.1,400),D0=(GY/2)/Math.tan(18*Math.PI/180),dm=new THREE.Object3D;
function voxels(t){const k=io(P(t,25.9,26.9))*(1-io(P(t,29.0,29.9)));
 for(let i=0;i<GX*GY;i++){const x=i%GX,y=i/GX|0;const w=Math.sin(x*.45+t*2.4)*Math.cos(y*.3-t*1.8);const d=1+k*(lum[i]*9+1.6*(w+1));dm.position.set(x-GX/2+.5,GY/2-y-.5,d/2-.5);const g=1+.064*(1-k);dm.scale.set(g,g,d);dm.updateMatrix();vox.setMatrixAt(i,dm.matrix)}vox.instanceMatrix.needsUpdate=true;
 const a=k*(.42+.1*Math.sin(t*.8));vc.position.set(Math.sin(a)*D0*.93,-k*20,Math.cos(a)*D0*mix(1,.97,k)+.5);vc.lookAt(0,-k*5,0);R.render(S2,vc);X.drawImage(R.domElement,0,0);return k}
function bubble(x,y,s,txt,k,left,col='#fff',tc=NV){if(k<=0)return;X.save();X.translate(x,y);X.scale(k,k);X.rotate((left?-.05:.05));X.font=F(s);X.direction='rtl';const w=X.measureText(txt).width+s*1.1,h=s*1.75;X.shadowColor='rgba(0,0,0,.45)';X.shadowBlur=30;X.shadowOffsetY=10;X.fillStyle=col;X.beginPath();X.roundRect(-w/2,-h/2,w,h,h*.36);const d=left?-1:1;X.moveTo(d*w*.18,h/2-2);X.lineTo(d*w*.3,h/2+s*.5);X.lineTo(d*w*.34,h/2-2);X.fill();X.shadowColor='transparent';X.fillStyle=tc;X.textAlign='center';X.textBaseline='middle';X.fillText(txt,0,s*.06);X.restore()}
function badge(n,t,a,b){const k=back(P(t,a,a+.4))*(1-io(P(t,b,b+.3)));if(k<=0)return;X.save();X.translate(W/2,178);X.scale(k,k);X.fillStyle=OR;circ(X,0,0,50);X.fill();X.fillStyle=NV;X.font=F(66);X.textAlign='center';X.textBaseline='middle';X.fillText(n,0,6);X.restore()}
const LX=(354-6)/756*W,LY=949/1344*H;
// ---------- timeline
function draw(t){X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.filter='none';X.fillStyle='#000';X.fillRect(0,0,W,H);
 if(t<7.6){ // family -> alone -> into lens
  const z=1+.05*P(t,0,6)+0;const zz=t<5.9?z:z*Math.pow(300,inn(P(t,5.7,7.6)));const dk=io(P(t,3.1,5));
  X.save();if(zz<=1.06){cover(photo,z,.5,.72);soft(sad,W/2,1330,mix(-260,1750,io(P(t,3,5.1))),620,z,.5,.72)}
  else{X.translate(LX,LY);X.scale(zz/1.05,zz/1.05);X.translate(-LX,-LY);cover(sad,1.05,.5,.72);}
  X.restore();
  if(zz>1.06){const q=zz/1.05,r=8.1*q;for(const [f,c] of [[1.17,'#4a474c'],[1,'#06070c'],[.82,'#10172c'],[.62,'#070b18']]){circ(X,LX,LY,r*f);X.globalAlpha=P(q,1.5,4);X.fillStyle=c;X.fill()}X.globalAlpha=1;
   // portal
   const r2=r*.62;if(t>6.4){X.save();circ(X,LX,LY,r2);X.clip();X.globalAlpha=P(t,6.4,6.9);s3(t);X.restore();X.save();X.globalAlpha=.35;X.strokeStyle='#9db8ff';X.lineWidth=r*.03;X.beginPath();X.arc(LX,LY,r2,3.5,4.6);X.stroke();X.restore()}}
  // viewfinder
  const v=1-io(P(t,2.35,3.1));if(v>0){X.save();X.globalAlpha=v;X.strokeStyle='#fff';X.lineWidth=7;const m=70+(1-v)*-60,a=90;[[m,170,1,1],[W-m,170,-1,1],[m,1500,1,-1],[W-m,1500,-1,-1]].forEach(([x,y,i,j])=>{X.beginPath();X.moveTo(x+a*i,y);X.lineTo(x,y);X.lineTo(x,y+a*j);X.stroke()});
   const f=back(P(t,.05,.45));X.strokeStyle=OR;X.lineWidth=5;[[540,1215,95],[142,1225,85],[948,1290,85]].forEach(([x,y,r])=>{const q=r*(2-f);X.strokeRect(x-q,y-q,q*2,q*2)});
   X.translate(0,(1-v)*260);X.strokeStyle='#fff';X.lineWidth=11;circ(X,W/2,1690,88);X.stroke();X.fillStyle='#fff';circ(X,W/2,1690,70-10*P(t,.3,.5));X.fill();X.restore()}
  if(t<3.4){const e=1-io(P(t,2.6,3));words(t+1,0,'راعي الأندرويد؟ هذا لك',290,82,{hl:[1],end:3.5});
   bubble(330,560,100,'لا لا لا!',back(P(t,.55,.85))*e,true);bubble(620,790,104,'صوّروا بالآيفون!',back(P(t,1.4,1.75))*e,false,OR,NV)}
  words(t,4.2,'وصار هو…',300,120,{end:6.1});words(t,5.3,'اللّي يصوّرهم.',455,120,{hl:[1],end:6.1,at:[0,.25]});
 }else if(t<17.5)s3(t);
 if(t>=16.5&&t<23.4)s5(t);
 if(t>=23.4&&t<30.2)s7(t);
 if(t>=30.2&&t<33.4)s8(t);
 if(t>=33.4)s9(t);
}
function s3(t){bg(.35+.65*P(t,8,9.4));dust(t);phone(t);if(t<7.6)return;topShade(.5);
 words(t,7.7,'جوّالك…',300,140,{end:10.2});
 words(t,8.9,'مو خربان.',480,150,{hl:[1],end:10.2,at:[0,.28],fx:{1:d=>X.rotate(-.35*Math.exp(-d*2.6)*Math.cos(d*7))}});
 words(t,9.45,'٣ حركات ترجّع حقّك',1745,88,{hl:[0],end:10.45});
 badge('١',t,10.7,16.5);words(t,11.2,'صوّر من',345,96,{end:13.75});words(t,11.7,'كاميرا الجوّال',470,128,{hl:[0,1],end:13.75});
 const e=16.4;words(t,14.0,'مو من داخل',345,96,{end:e});words(t,14.6,'انستقرام',470,128,{end:e});
 const s=io(P(t,15.2,15.6))*(1-io(P(t,e,e+.35)));if(s>0){X.save();X.globalAlpha=1-io(P(t,e,e+.35));X.strokeStyle=OR;X.lineWidth=16;X.lineCap='round';X.beginPath();X.moveTo(790,470);X.lineTo(mix(790,290,io(P(t,15.2,15.6))),470);X.stroke();X.restore()}
 const l=back(P(t,14.85,15.25))*(1-io(P(t,e,e+.3)));if(l>0){const tag=(x,s,c,tc)=>{X.save();X.translate(x,900);X.scale(l,l);X.font=F(40);X.direction='rtl';const w=X.measureText(s).width+48;rr(X,-w/2,-44,w,88,44);X.fillStyle=c;X.fill();X.fillStyle=tc;X.textAlign='center';X.textBaseline='middle';X.fillText(s,0,4);X.restore()};tag(358,'داخل التطبيق','#39415c','#fff');tag(722,'كاميرا الجوّال',OR,NV)}
}
function s5(t){const f=io(P(t,16.5,17.5)),on=io(P(t,19.35,19.75)),dk=io(P(t,21.6,22.1));
 X.save();X.globalAlpha=f;cover(blur,1.08);X.fillStyle='rgba(8,14,32,.45)';X.fillRect(0,0,W,H);X.restore();
 const kx=mix(690,390,on),ky=1000;const wv=io(P(t,19.55,20.8));if(wv>0){soft(photo,390,ky,wv*2100,300,1.08-.05*P(t,19.5,22));X.save();X.globalAlpha=(1-wv)*.8;X.strokeStyle=OR;X.lineWidth=14;circ(X,390,ky,wv*1900);X.stroke();X.restore()}
 topShade(.7*f);badge('٢',t,17.1,21.5);words(t,17.4,'شغّل',345,100,{end:21.5});words(t,18.75,'الرفع بأعلى جودة',480,124,{hl:[1,2],end:21.5,at:[0,.5,1.0],fx:{1:d=>{const k=1+.12*Math.sin(cl(d*2)*Math.PI);X.scale(k,k);X.translate(0,-22*Math.sin(cl(d*2)*Math.PI))}}});
 // toggle grown from shutter button
 const g=io(P(t,16.6,17.45)),of=io(P(t,20.6,21.2)),tk=out(P(t,17.35,17.8));X.save();X.globalAlpha=1-of;
 if(tk>0){X.save();X.globalAlpha*=tk;const l=mix(690-125,265,tk),w=815-l;X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=50;rr(X,l,ky-125,w,250,125);X.fillStyle='#4a5168';X.fill();X.shadowBlur=0;X.globalAlpha*=on;X.fillStyle=OR;X.fill();X.restore()}
 const bx=mix(540,kx,g),by=mix(1768,ky,g),br=mix(42,100,g);X.shadowColor='rgba(0,0,0,.4)';X.shadowBlur=24;X.fillStyle='#fff';circ(X,bx,by,br);X.fill();X.shadowBlur=0;
 X.strokeStyle=OR;X.lineWidth=16;X.lineCap='round';X.lineJoin='round';const ck=P(t,19.7,20);if(ck>0){X.beginPath();X.moveTo(bx-38,by+4);const a=cl(ck*2),b=cl(ck*2-1);X.lineTo(bx-38+28*a,by+4+28*a);if(b>0)X.lineTo(bx-10+52*b,by+32-62*b);X.stroke()}X.restore();
 words(t,17.9,'الإعدادات ← جودة الوسائط',1235,58,{end:19.55});
 if(dk>0){X.save();X.globalAlpha=dk*.93;X.fillStyle='#050A1A';X.fillRect(0,0,W,H);X.restore()}
 if(t>21.95){const s=1+.1*P(t,22,23.4);X.save();X.translate(W/2,860);X.scale(s,s);X.translate(-W/2,-860);words(t,22.05,'والثالثة',860,196,{x:612,end:23.05});X.restore();
  const k=back(P(t,22.45,22.8));if(k>0){X.save();X.globalAlpha=1-io(P(t,23.0,23.2));X.translate(150,850);X.scale(k,k);X.strokeStyle=OR;X.lineWidth=30;X.lineCap='round';X.beginPath();X.scale(-1,1);X.arc(0,-50,46,Math.PI,Math.PI*2.35);X.quadraticCurveTo(0,10,0,40);X.stroke();X.restore();
   const q=P(t,22.95,23.4);X.fillStyle=OR;circ(X,mix(150,540,io(q)),mix(925,1080,q*q)-Math.sin(q*3.14)*120,19*k);X.fill()}}
}
const sm=mk(),smx=sm.getContext('2d');
function s7(t){bg(.35,1100);dust(t,.35);const o=back(P(t,23.4,23.95)),sq=io(P(t,24.75,25.65)),rel=io(P(t,25.75,26.1));
 let k=0;
 if(t<26.05){ // chat bubble with photo being squeezed
  X.save();X.globalAlpha=1-rel;const w=620*mix(.05,1,o)*(1+.22*sq),h=1000*mix(.04,1,o)*(1-.6*sq),y=1090;X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=60;rr(X,540-w/2-22,y-h/2-22,w+44,h+44,56*o);X.fillStyle=o<.6?OR:'#0f7a5a';X.fill();X.shadowBlur=0;
  if(o>.3){rr(X,540-w/2,y-h/2,w,h,38);X.save();X.clip();const n=Math.max(36,Math.round(400*Math.pow(1-sq,2.2)));smx.imageSmoothingEnabled=true;smx.drawImage(photo,0,310,W,1610,0,0,n,n*1.6|0);X.imageSmoothingEnabled=sq<.35;X.drawImage(sm,0,0,n,n*1.6|0,540-w/2,y-h/2,w,h);X.imageSmoothingEnabled=true;X.restore()}
  X.beginPath();X.rect(0,585,W,H);X.clip();const pr=out(P(t,24.35,24.75)),gap=h/2+22;for(const d of[-1,1]){const yy=y+d*(gap+(1-pr)*1100);const g=X.createLinearGradient(0,yy,0,yy+d*150);g.addColorStop(0,'#c9d0e0');g.addColorStop(.15,'#6d7690');g.addColorStop(1,'#262d44');X.fillStyle=g;rr(X,90,d<0?yy-150:yy,900,150,24);X.fill();X.fillStyle='#343c56';X.fillRect(480,d<0?yy-1300:yy+150,120,1150)}
  X.restore()}
 if(t>25.75){X.save();X.globalAlpha=rel;k=voxels(t);X.restore();
  const cr=io(P(t,29.35,30.1));if(cr>0)soft(photo,540,1100,cr*2200,900);
  const m=back(P(t,26.4,26.9))*(1-io(P(t,29.1,29.5)));if(m>0){const mh=330*m,mw=mh*418/722,my=1700+Math.sin(t*3)*3;X.save();X.fillStyle='rgba(0,0,0,.45)';X.filter='blur(12px)';X.beginPath();X.ellipse(540,my,mw*.5,16,0,0,7);X.fill();X.filter='none';X.drawImage(mini,540-mw/2,my-mh,mw,mh);X.restore()}}
 topShade(.75);badge('٣',t,23.6,29.6);const e=26.6;
 words(t,24.1,'الواتساب',345,104,{end:e});words(t,25.2,'يعصر صورتك',480,136,{hl:[0],end:e,at:[0,.6],fx:{0:d=>{const s=1-.5*io(P(d,.25,.8));X.scale(1+(1-s)*.16,s)}}});
 words(t,27.75,'اضغط',345,104,{end:29.5});
 const h=back(P(t,28.2,28.6))*(1-io(P(t,29.5,29.8)));if(h>0){const p=P(t,28.85,28.97)-P(t,28.97,29.2);X.save();X.translate(540,500);X.scale(h*(1-.14*p),h*(1-.14*p));X.shadowColor=OR;X.shadowBlur=30+70*P(t,28.95,29.2);rr(X,-170,-95,340,190,60);X.fillStyle=t>28.95?OR:'#fff';X.fill();X.shadowBlur=0;X.fillStyle=NV;X.font=F(130);X.textAlign='center';X.textBaseline='middle';X.direction='ltr';X.fillText('HD',0,12);X.restore()}
}
const BB=[[270,410,true],[800,440,false],[525,565,true],[215,690,true],[815,700,false]];
function s8(t,z=1){const s=1+.04*P(t,30.2,33.6);cover(photo,1);soft(joy,540,1250,io(P(t,30.2,31.3))*2200,800,s,.5,.7);topShade(.5);
 words(t,30.35,'الحين… كلهم يبون صورتك',255,84,{hl:[3],at:[0,.9,1.35,1.8],end:33.2});
 BB.forEach(([x,y,l],i)=>{const a=31.1+i*.27,k=back(P(t,a,a+.32)),g=inn(P(t,32.95+i*.03,33.4+i*.03));bubble(mix(x,540,g),mix(y,600,g),58,'أرسلها لي!',k*(1-.8*g),l,i%2?OR:'#fff')})}
function tri(x,y,r){X.beginPath();for(let i=0;i<3;i++){const a=i*2*Math.PI/3;X.lineTo(x+Math.cos(a)*r,y+Math.sin(a)*r)}X.closePath()}
function s9(t){const o=io(P(t,33.55,34.5));if(o<1)s8(t);const r=mix(0,150,back(P(t,33.35,33.7)))+inn(P(t,33.75,34.6))*4200;
 if(r>0&&t<34.7){X.save();X.lineJoin='round';tri(540,600,r);X.fillStyle=OR;X.fill();X.restore()}
 const r2=inn(P(t,33.95,34.75))*4200;if(r2>0){X.save();tri(540,600,r2);X.clip();X.fillStyle='#071126';X.fillRect(0,0,W,H);
  const b=1+.02*Math.sin(t*1.3),en=out(P(t,34.1,35));X.save();X.translate(540,1920+(1-en)*160);X.scale(b,b);X.drawImage(mrj,-540,-1351);X.restore();
  const g=X.createLinearGradient(0,560,0,760);g.addColorStop(0,'#071126');g.addColorStop(1,'rgba(7,17,38,0)');X.fillStyle=g;X.fillRect(0,540,W,240);dust(t,.4);X.restore()}
 words(t,34.35,'أرسله حقّ',270,120,{});words(t,34.95,'راعي الأندرويد',430,146,{hl:[1],at:[0,.3]});
 const k=back(P(t,35.5,35.9));if(k>0){X.save();X.translate(540,1740);X.scale(k,k);X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=30;rr(X,-210,-55,420,110,55);X.fillStyle=OR;X.fill();X.shadowBlur=0;X.fillStyle=NV;X.font=F(62);X.textAlign='center';X.textBaseline='middle';X.direction='ltr';X.fillText('@jlab.bh',0,2);X.restore()}
}
window.frame=(t,q=.93)=>{draw(t);return cv.toDataURL('image/jpeg',q)};window.ready=1;
