# Cap long pauses in the narration at 0.18 s, then speed up with atempo (pitch kept). Prints segment map.
import wave, numpy as np, subprocess, json, sys
w = wave.open('voice/vo.wav'); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
win = int(.01 * sr); e = np.sqrt(np.convolve(x**2, np.ones(win)/win, 'same')); db = 20*np.log10(e/32768+1e-9)
loud = db > -38
# find silent runs
runs=[]; i=0; n=len(x)
while i<n:
    if not loud[i]:
        j=i
        while j<n and not loud[j]: j+=1
        runs.append((i,j)); i=j
    else: i+=1
cap = int(.18*sr); out=[]; pos=0; mp=[]
for a,b in runs:
    if a==0: pos=max(0,b-int(.03*sr)); continue
    if b==n: out.append(x[pos:a+int(.08*sr)]); pos=n; break
    if b-a>cap:
        keep = x[pos:a+cap//2]; out.append(keep); mp.append((a/sr, b/sr)); pos=b-cap//2
if pos<n: out.append(x[pos:])
y=np.concatenate(out)
wo=wave.open('voice/vo_tight.wav','wb'); wo.setnchannels(1); wo.setsampwidth(2); wo.setframerate(sr); wo.writeframes(y.astype(np.int16).tobytes()); wo.close()
tempo=float(sys.argv[1]) if len(sys.argv)>1 else 1.15
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voice/vo_tight.wav','-af',f'atempo={tempo}','voice/vo_final.wav'],check=True)
print('tight',round(len(y)/sr,2),'final',round(len(y)/sr/tempo,2))
# map original speech-start times to final times
starts=[b for a,b in runs if a>0 and b<n and b-a>int(.1*sr)]
def mapt(s):
    # rebuild: walk the same cut list
    removed=0; lead=max(0,runs[0][1]-int(.03*sr)) if runs[0][0]==0 else 0
    for a,b in runs:
        if a==0 or b==n: continue
        if b-a>cap and b<=s: removed += (b-a)-cap
    return (s-lead-removed)/sr/tempo
print(json.dumps([[round(s/sr,2), round(mapt(s),2)] for s in starts]))
