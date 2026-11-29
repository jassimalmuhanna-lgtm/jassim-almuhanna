# Cut narration into word segments (from silencedetect) and rejoin with controlled gaps; atempo after. Prints word start times in final file.
import wave, numpy as np, subprocess, json
w=wave.open('voice/vo.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)
SEG=[('body',.132,.776),('pants',1.180,2.0),('mitt',2.318,3.441),('hat',3.748,4.507),('ready',5.013,6.086),('turkish',6.577,7.489),('soft',7.850,9.059),('whats',9.573,10.677),('kookh',11.108,11.799),('aali',12.230,12.80)]
GAP=[0.0,.20,.20,.20,.30,.26,.10,.26,.20,.12]   # silence before each segment
P=.035; TEMPO=1.07
out=[]; t=0; starts={}
for (n,a,b),g in zip(SEG,GAP):
    out.append(np.zeros(int(g*sr))); t+=g; starts[n]=round(t/TEMPO,3)
    s=x[int((a-P)*sr):int((b+P)*sr)].copy(); f=int(.01*sr); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    out.append(s); t+=len(s)/sr
out.append(np.zeros(int(.1*sr))); y=np.concatenate(out)
wo=wave.open('voice/vo_tight.wav','wb'); wo.setnchannels(1); wo.setsampwidth(2); wo.setframerate(sr); wo.writeframes(y.astype(np.int16).tobytes()); wo.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voice/vo_tight.wav','-af',f'atempo={TEMPO}','voice/vo_final.wav'],check=True)
starts['_end']=round(len(y)/sr/TEMPO,3); json.dump(starts,open('voice/times.json','w')); print(starts)
