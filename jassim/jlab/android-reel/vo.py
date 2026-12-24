import os,wave,numpy as np
for i in range(10):
    p=f'vo2/{i}.wav';w=wave.open(p if os.path.exists(p) else f'vo/{i}.wav');sr=w.getframerate();x=np.frombuffer(w.readframes(-1),np.int16).astype(float)/32768
    n=480;f=x[:len(x)//n*n].reshape(-1,n);db=20*np.log10(np.sqrt((f**2).mean(1))+1e-6);v=db>max(-52,db.max()-34)
    idx=np.where(v)[0];keep=[];gap=0;lim=8 if i in(3,4) else 14
    for k in range(max(0,idx[0]-3),min(len(f),idx[-1]+6)):
        gap=0 if v[k] else gap+1
        if gap<=lim: keep.append(k)
    y=f[keep].ravel(); y=y/abs(y).max()*.9; e=240; y[:e]*=np.linspace(0,1,e); y[-e:]*=np.linspace(1,0,e)
    o=wave.open(f'wav/{i}.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((y*32767).astype(np.int16).tobytes());print(i,round(len(y)/sr,2))
