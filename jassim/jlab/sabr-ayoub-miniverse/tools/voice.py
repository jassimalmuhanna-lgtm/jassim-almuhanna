import numpy as np, subprocess, json
SR=48000
raw=subprocess.run(['ffmpeg','-loglevel','error','-i','vo/doc.wav','-af','atempo=1.06','-f','s16le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
v=np.frombuffer(raw,'<i2').astype(float)/32768; k=1/1.06
P=[(0.0,2.6),(3.2,6.0),(7.2,13.0),(14.1,19.3),(20.2,23.6),(24.4,31.4),(32.2,35.8),(36.8,39.7),(41.0,45.6),(46.2,49.8),(50.6,54.0)]
def trim(s):
    fr=int(.02*SR); n=len(s)//fr; e=np.array([np.sqrt((s[i*fr:(i+1)*fr]**2).mean()) for i in range(n)]); th=max(e)*.06
    on=np.where(e>th)[0]; s=s[max(0,on[0]-2)*fr:(on[-1]+4)*fr]
    # cap internal silences to .4s
    e=np.array([np.sqrt((s[i*fr:(i+1)*fr]**2).mean()) for i in range(len(s)//fr)]); out=[]; run=0
    for i,x in enumerate(e):
        run = run+1 if x<th else 0
        if run<=20: out.append(s[i*fr:(i+1)*fr])
    return np.concatenate(out)
phr=[trim(v[int(max(0,a*k-.15)*SR):int((b*k+.25)*SR)]) for a,b in P]
# split P9 ("والنتيجة" | rest) at its first long-ish gap
s9=phr[8]; fr=int(.02*SR); e=np.array([np.sqrt((s9[i*fr:(i+1)*fr]**2).mean()) for i in range(len(s9)//fr)]); th=e.max()*.06
gaps=[i for i in range(10,len(e)-5) if all(e[i:i+8]<th)]
cut=(gaps[0]+4)*fr if gaps else int(1.0*SR)
phr=phr[:8]+[s9[:cut],s9[cut:]]+phr[9:]
json.dump([len(p)/SR for p in phr],open('vo/durs.json','w'))
np.save('vo/phr.npy',np.array(phr,dtype=object),allow_pickle=True)
print([round(len(p)/SR,2) for p in phr])
