// Light and FX: fragment shaders running on the live text.
(() => {
  const TM = globalThis.TM;
  const K = (id, ar, en, d, body) => TM.add('light', id, ar, en, d, (c, t, a, env) => TM.fx(c, a, id, body, t, env.time || 0));

  K('burn-in', 'احتراق', 'Burn in', 1.7, `
    float n=fbm(p/s*2.4)*.8+.2*(dir*p.x/hw*.5+.5), d=mix(-.15,1.15,t)-n; vec4 x=T(p); float e=exp(-abs(d)*16.)*(1.-io(.9,1.,t)), g=exp(-abs(d)*5.)*W(p)*(1.-t);
    vec3 fire=mix(acc,vec3(1,.98,.88),io(.45,1.,e)); c=x*io(0.,.025,d); c=over(paint(fire,e*x.a),c); c.rgb+=acc*g*.55; c.a=max(c.a,g*.4);`);
  K('liquid-warp', 'انسياب سائل', 'Liquid warp', 1.5, `
    float k=pow(1.-t,2.2); vec2 n=vec2(fbm(p/s*1.1+t*1.3),fbm(p/s*1.1+31.-t))-.5, m=vec2(fbm(p/s*2.7+n*2.),fbm(p/s*2.7+7.+n*2.))-.5; vec2 q=p+s*k*(n*3.4+m*1.1);
    c=T(q)*io(0.,.35,t);`);
  K('glitch', 'تشويش رقمي', 'Glitch', 1.0, `
    float k=1.-io(.55,.98,t), f=floor(t*22.), r=floor(p.y/(s*.13)), b=floor(p.y/(s*.5)); float on=step(.45,h2(vec2(b,f))), x=(h2(vec2(r,f))-.5)*on*s*1.9*k+(h2(vec2(b,f+9.))-.5)*s*.8*k*step(.5,h1(f));
    vec2 q=p+vec2(x,0.), e=vec2(s*.1*k*(h1(f+3.)+.3),0.); vec4 A=T(q+e),M=T(q),Z=T(q-e); float al=max(M.a,max(A.a,Z.a)*step(.001,k));
    c=vec4(M.rgb,al); c=over(M,over(paint(acc,A.a*.85*step(.001,k)),paint(acc2,Z.a*.85*step(.001,k)))); c*=(t<.45?step(h1(f+17.),.88):1.)*io(0.,.05,t);`);
  K('fluted-glass', 'زجاج مضلّع', 'Fluted glass', 1.7, `
    float w=s*.26, e=mix(hw+s*1.6,-hw-s*1.6,io(0.,1.,t))*-dir, side=(p.x-e)*dir, k=io(-s*.2,s*1.5,side)*(1.-io(.86,1.,t)); float f=fract(p.x/w)-.5; vec2 q=p; q.x+=-f*w*(2.2+3.*k)*k*1.7;
    vec4 x=vec4(0); for(int i=-3;i<=3;i++) x+=T(q+vec2(0.,float(i)*s*.05*k)); x/=7.; float shine=pow(abs(f)*2.,6.)*W(p)*k; float inn=io(hw*2.+s*2.,0.,side-mix(0.,hw*2.+s*2.,t)*.0);
    c=x*io(0.,.18,t); c+=vec4(vec3(1.),1.)*shine*.28*io(0.,.2,t);`);
  K('light-sweep', 'لمعة معدنية', 'Metal sweep', 1.6, `
    vec4 x=T(p); float P=mix(-hw-s*2.,hw+s*2.,io(0.,.95,t)), u=(p.x*-1.*-dir+p.y*.35)-P; vec2 n=vec2(G(p+vec2(2.,0))-G(p-vec2(2.,0)),G(p+vec2(0,2.))-G(p-vec2(0,2.)))*s*.09;
    float rev=1.-io(-s*.2,s*.5,u), band=exp(-pow(u/(s*.34),2.)), rim=pow(clamp(length(n),0.,1.),1.4)*exp(-pow(u/(s*1.1),2.));
    c=x*mix(rev,1.,io(.9,1.,t)); vec3 hot=mix(acc,vec3(1.),band); c=over(paint(hot,x.a*clamp(band*1.1+rim,0.,1.)),c); float g=W(p)*exp(-pow(u/(s*.7),2.))*.5*(1.-t*.4)*(1.-io(.9,1.,t)); c.rgb+=acc*g; c.a=max(c.a,g*.7);`);
  K('god-rays', 'أشعة الضوء', 'God rays', 1.7, `
    vec2 L=vec2(mix(hw*.9,-hw*.7,t)*-dir,-hh-s*.7); float r=0., d=1.; for(int i=0;i<56;i++){ r+=G(mix(p,L,float(i)/56.*.78))*d; d*=.962; } r/=17.; float k=1.-io(.35,1.,t);
    vec4 x=T(p); c=x*io(.12,.7,t); vec3 ray=mix(acc,vec3(1.),r*r*.6); float a=r*k*io(0.,.2,t)*.95; c=over(c,paint(ray,clamp(a,0.,1.)));`);
  K('ink-bleed', 'تشرّب الحبر', 'Ink bleed', 1.6, `
    float n=fbm(p/s*3.)-.5, g=G(p)+n*.42*(1.-t)+W(p)*.35*(1.-t), h=mix(1.05,.42,io(0.,.7,t)), m=io(h-.035,h+.035,g), z=io(.6,.95,t); vec4 x=T(p); vec3 col=mix(acc,ink,io(.2,.7,t));
    c=mix(paint(col,m),x,z);`);
  K('heat-haze', 'سراب', 'Heat haze', 1.6, `
    float k=pow(1.-t,1.5); vec2 q=p; q.x+=(sin(p.y/s*7.+time*11.)+sin(p.y/s*13.-time*17.)*.5)*s*.17*k; q.y+=sin(p.x/s*4.+time*9.)*s*.1*k-(vn(vec2(p.x/s*3.,time*2.))-.3)*s*1.3*k;
    for(int i=0;i<9;i++) c+=T(q+vec2(0.,float(i)*s*.075*k)); c/=9.; c*=io(0.,.5,t);`);
  K('mosaic', 'فسيفساء', 'Mosaic', 1.2, `
    float q=min(floor(t*8.)/7.,1.), z=s*.62*pow(1.-q,1.7); vec2 u=z>1.5?(floor(p/z)+.5)*z:p; c=z>s*.1?S(blr,u)*io(.08,.3,S(blr,u).a):T(u); vec2 f=abs(fract(p/max(z,1.))-.5); if(z>8.) c*=1.-.35*step(.46,max(f.x,f.y));
    if(z>1.5&&h2(floor(p/z)+q)>.84) c=paint(acc,c.a); c*=step(h2(floor(p/max(z,1.))*1.7),t*3.);`);
  K('halftone', 'نقاط الطباعة', 'Halftone', 1.4, `
    float z=s*.062; mat2 m=mat2(.866,.5,-.5,.866); vec2 q=m*p, i=(floor(q/z)+.5)*z, cc=i*m; float dl=.5+.5*dir*cc.x/hw, r=ex(clamp((t-dl*.4)/.6,0.,1.))*.74*z*io(.22,.62,G(cc)); float d=length(q-i);
    float m2=io(r+1.2,r-1.2,d)*step(.5,r); vec4 x=T(p); float e=io(.72,1.,t); vec3 col=mix(acc,ink,io(.3,.75,t-dl*.2)); c=mix(paint(col,m2),x,e);`);
  K('crt-on', 'شاشة قديمة', 'CRT power on', 1.2, `
    float o1=ex(clamp(t/.28,0.,1.)), o2=ex(clamp((t-.22)/.5,0.,1.)), sy=max(.012,o2), sx=mix(.02,1.,o1); vec2 q=vec2(p.x/sx,p.y/sy); float k=1.-io(.5,1.,t); float e=s*.05*k; vec4 A=T(q+vec2(e,0)),M=T(q),Z=T(q-vec2(e,0));
    c=over(M,over(paint(acc,A.a*.8*k),paint(acc2,Z.a*.8*k))); c*=1.-.45*k*step(.5,fract(p.y/(s*.055))); float ln=exp(-abs(p.y)/(s*.02))*step(abs(p.x),hw*1.1*o1)*(1.-o2); c=over(paint(vec3(1.),ln),c); c.rgb+=c.a*k*.4*(.5+.5*sin(time*60.)); c.rgb=min(c.rgb,vec3(c.a));`);
  K('ripple', 'تموّج الماء', 'Ripple', 1.6, `
    float r=length(p*vec2(1.,1.25)), R=t*(hw+hh+s*2.5), d=R-r, k=pow(1.-t,1.1), w=sin(d/s*7.)*exp(-abs(d)/s*.55)*k; vec2 n=r>1.?p/r:vec2(0); vec4 x=T(p+n*w*s*.42); c=x*io(-s*.1,s*.5,d); float l=max(0.,w)*x.a*.9; c.rgb+=acc*l*.6; c.rgb=min(c.rgb,vec3(c.a)); float ring=exp(-pow(d/(s*.07),2.))*k*.5; c=over(c,paint(acc,ring));`);
  K('glass-shards', 'شظايا زجاج', 'Glass shards', 1.5, `
    vec2 g=p/(s*.62), i=floor(g), f=fract(g), id=vec2(0); float a1=9., a2=9.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 o2=vec2(x,y), h=vec2(h2(i+o2),h2(i+o2+41.)); float d=length(o2+h-f); if(d<a1){a2=a1;a1=d;id=i+o2;} else if(d<a2) a2=d; }
    float dl=h2(id+3.)*.45, q=ex(clamp((t-dl)/.55,0.,1.)), k=1.-q; vec2 v=vec2(h2(id+11.),h2(id+23.))-.5; float an=v.x*1.1*k; mat2 m=mat2(cos(an),-sin(an),sin(an),cos(an)); vec2 u=m*p+v*s*3.*k; c=T(u)*io(0.,.3,t-dl); float ed=io(.09,.0,a2-a1)*sqrt(k)*min(1.,W(p)*1.8); c=over(paint(mix(acc,vec3(1.),.5),ed*.8*step(.001,t-dl)),c);`);
  K('smoke', 'دخان', 'Smoke', 1.9, `
    float k=pow(1.-t,1.3); vec2 q=p; for(int i=0;i<3;i++){ float f=1.4+float(i)*1.5; q+=s*k*.85/(1.+float(i)*.6)*(vec2(fbm(q/s*f+vec2(0.,t*2.)),fbm(q/s*f+vec2(5.2,-t*2.+1.3)))-.5)*2.; } q.y+=-s*.5*k; float n=fbm(p/s*1.6+vec2(0.,t*1.5));
    vec4 x=mix(T(q),S(blr,q),clamp(k*1.6,0.,1.)); x=mix(x,S(glo,q)*.9,clamp(k*1.4-.35,0.,1.)); c=x*io(n-.25,n+.3,t*1.55);`);
  K('zoom-blur', 'اندفاع', 'Zoom blur', .95, `
    float k=pow(1.-ex(t),1.); vec2 q=p/mix(1.,2.4,k); for(int i=0;i<40;i++) c+=T(q*(1.-k*.75*float(i)/40.)); c/=40.; c*=io(0.,.16,t)*mix(1.,1.7,k); c=min(c,vec4(1.)); c.rgb=min(c.rgb,vec3(c.a));`);
  K('neon-tube', 'أنبوب نيون', 'Neon tube', 1.9, `
    vec4 x=T(p); float e=exp(-pow((G(p)-.5)/.13,2.)), dl=.5+.5*dir*p.x/hw, f=io(0.,.1,t*1.6-dl)*(t<.62?.35+.65*step(.3,h1(floor(t*32.))):1.), z=io(.74,1.,t); float g=W(p);
    vec4 tube=paint(mix(acc,vec3(1.),pow(e,4.)*.85),e*f); vec4 halo=vec4(acc*g*.75,g*.55)*f*(1.-z); c=over(over(tube*(1.-z),x*z),halo);`);
  K('hologram', 'هولوغرام', 'Hologram', 1.6, `
    float k=1.-io(.62,1.,t), f=floor(time*24.); vec2 q=p; q.x+=(h1(floor(p.y/(s*.09))+f)-.5)*s*.09*k*step(.6,h1(f*1.3)); q.y+=(1.-ex(t))*s*.25*(h1(f)-.5); vec4 M=T(q); float e=s*.035*k, A=T(q+vec2(e,0)).a, Z=T(q-vec2(e,0)).a;
    float ln=.55+.45*step(.42,fract((p.y+time*s*.5)/(s*.075))), sw=exp(-pow((p.y-mix(-hh-s,hh+s,fract(time*.9)))/(s*.3),2.)); vec3 col=mix(acc2,acc,.5+.5*p.y/(hh+1.)); float al=(max(M.a,(A+Z)*.32)*ln*.85+sw*M.a*.4)*(.72+.28*h1(f+4.));
    float rev=io(.0,.12,t*1.5-(.5+.5*p.y/(hh+s))); vec4 H=paint(col,clamp(al,0.,1.)); H+=vec4(col*W(p)*.3,W(p)*.22)*k; c=mix(M,H,k)*rev;`);
  K('aurora', 'شفق', 'Aurora', 1.9, `
    vec4 x=T(p); vec2 q=p/s*.5; float n=fbm(q+vec2(t*2.2,-t*1.4)), m=fbm(q*1.4+n*2.+vec2(-t*1.7,t)); vec3 col=mix(acc,acc2,io(.3,.62,n)); col=mix(col,vec3(1.),io(.55,.8,m)*.7); float k=1.-io(.62,1.,t), rv=io(-.12,.22,t*1.5-(.5-.5*p.y/(hh+s*.2))*.85-n*.25);
    c=mix(x,paint(col,x.a),k)*rv; float g=W(p)*k*.5*rv; c=over(c,vec4(col*g,g*.7));`);
})();
