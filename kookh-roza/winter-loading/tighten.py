# Cut narration into word segments (from silencedetect) and rejoin with controlled gaps; atempo after. Prints word start times in final file.
import wave, numpy as np, subprocess, json
w=wave.open('voice/vo.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
SEG=[('body',.256,.985),('pants',1.291,2.221),('mitt',2.544,3.228),('hat',3.470,4.201),('ready',4.636,5.748),('turkish',6.299,7.398),('soft',7.693,8.973),('visit',9.558,10.716),('whats',11.031,12.446),('kookh',12.852,13.686)]
GAP=[0.0,.18,.18,.18,.28,.24,.10,.24,.14,.20]   # silence before each segment
P=.035; TEMPO=1.1
out=[]; t=0; starts={}
for (n,a,b),g in zip(SEG,GAP):
    out.append(np.zeros(int(g*sr))); t+=g; starts[n]=round(t/TEMPO,3)
    s=x[int((a-P)*sr):int((b+P)*sr)].copy(); f=int(.01*sr); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    out.append(s); t+=len(s)/sr
out.append(np.zeros(int(.1*sr))); y=np.concatenate(out)
wo=wave.open('voice/vo_tight.wav','wb'); wo.setnchannels(1); wo.setsampwidth(2); wo.setframerate(sr); wo.writeframes(y.astype(np.int16).tobytes()); wo.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voice/vo_tight.wav','-af',f'atempo={TEMPO}','voice/vo_final.wav'],check=True)
starts['_end']=round(len(y)/sr/TEMPO,3); json.dump(starts,open('voice/times.json','w')); print(starts)
