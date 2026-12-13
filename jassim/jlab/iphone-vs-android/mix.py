import json,subprocess
tl=json.load(open('timeline.json'));st=tl['starts'];d=tl['durs'];T=tl['total']
hf=[0.02,0.6,0.1,0.4,0.1,0.62,0.8]
th=[st[i]+d[i]*hf[i] for i in range(7)]
fx=['whoosh','whoosh','whoosh','rise','glitch','rise','tremble']
ev=[('whoosh',0.0,0.7)]
for i in range(7):
  ev.append((f'../audio/l{i}',st[i],1.0))
  ev.append(('pop',st[i]-0.15,0.45))
  ev.append((fx[i],th[i]-0.05,0.75 if fx[i]!='boom' else 0.9))
ev+= [('boom',th[0]+0.26,1.0),('lock',th[2]+0.28,0.9),('boom',th[2]+0.28,0.8),('boom',th[5]+0.35,1.0),('pop',th[3]+0.75,0.6)]
for i in [1,2,3,4]: ev.append(('ding',th[i]+0.25,0.4))
ev.append(('ding',th[6]+1.0,0.5))
inp=['-i','sfx/music.wav'];flt=[f'[0]atrim=0:{T},volume=0.13,afade=t=out:st={T-1.2}:d=1.2[m]']
for k,(n,t,v) in enumerate(ev):
  inp+=['-i',f'sfx/{n}.wav'];ms=int(max(t,0)*1000)
  flt.append(f'[{k+1}]aresample=44100,volume={v},adelay={ms}|{ms}[a{k}]')
flt.append('[m]'+''.join(f'[a{k}]' for k in range(len(ev)))+f'amix=inputs={len(ev)+1}:normalize=0,alimiter=limit=0.95[out]')
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(flt),'-map','[out]','-ac','2','-t',str(T),'audio/mix.wav'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','30','-i','frames/f%04d.jpg','-i','audio/mix.wav','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','mr-j-iphone-vs-android.mp4'],check=True)
