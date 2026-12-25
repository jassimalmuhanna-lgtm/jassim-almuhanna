import json,numpy as np
o=json.load(open('track.json')); M0=None
i=np.arange(1,241); ok=[];s=[];tx=[];ty=[]
E1=np.array(o[-1]['M']+[[0,0,1]])  # frame0->last
# steady estimate of last from several late frames
for a in o:
    use=None
    if a['i']<=90 and a['n']>=24: use=np.array(a['M'])
    elif a['i']>=177 and a['n2']>=80: use=(np.array(a['M2']+[[0,0,1]])@E1)[:2]
    if use is None: continue
    ok.append(a['i']); s.append(np.hypot(use[0,0],use[1,0])); c=use@np.array([350,147,1]); tx.append(c[0]); ty.append(c[1])
ok=np.array(ok)
def fit(v):
    v=np.interp(i,ok,v); k=np.exp(-.5*(np.arange(-9,10)/3.)**2);k/=k.sum()
    return np.convolve(np.pad(v,9,mode='edge'),k,'valid')
r=np.stack([fit(s),fit(tx),fit(ty)],1); np.save('path.npy',r)
for f in (1,20,40,60,80,90,100,176,180,190,200,220,240): print(f,r[f-1].round(2))
