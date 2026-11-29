# Cut narration into word segments (from silencedetect) and rejoin with controlled gaps; atempo after. Prints word start times in final file.
import wave, numpy as np, subprocess, json
w=wave.open('voice/vo.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
SEG=[('intro',.324,1.674),('body',2.098,2.654),('pants',2.996,3.777),('mitt',4.156,5.016),('hat',5.312,5.999),
     ('ready',6.551,7.444),('turkish',8.202,10.201),('kookh',10.832,11.517),('aali',12.214,12.666)]
GAP=[0.0,.30,.24,.24,.24,.34,.34,.30,.16]   # silence before each segment
P=.035; TEMPO=1.06
out=[]; t=0; starts={}
for (n,a,b),g in zip(SEG,GAP):
    out.append(np.zeros(int(g*sr))); t+=g; starts[n]=round(t/TEMPO,3)
    s=x[int((a-P)*sr):int((b+P)*sr)].copy(); f=int(.01*sr); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    out.append(s); t+=len(s)/sr
out.append(np.zeros(int(.1*sr))); y=np.concatenate(out)
wo=wave.open('voice/vo_tight.wav','wb'); wo.setnchannels(1); wo.setsampwidth(2); wo.setframerate(sr); wo.writeframes(y.astype(np.int16).tobytes()); wo.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voice/vo_tight.wav','-af',f'atempo={TEMPO}','voice/vo_final.wav'],check=True)
starts['_end']=round(len(y)/sr/TEMPO,3); json.dump(starts,open('voice/times.json','w')); print(starts)
