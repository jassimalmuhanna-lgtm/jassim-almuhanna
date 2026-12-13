import json,subprocess
d=[float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"audio/l{i}.wav"])) for i in range(7)]
gaps=[0.5,0.45,0.35,0.45,0.35,0.6,0.6]
st=[];t=0.6
for i in range(7):
  st.append(round(t,3)); t+=d[i]+gaps[i]
json.dump({"starts":st,"durs":d,"total":round(t+1.6,2)},open("timeline.json","w"));print(st,t+1.6)
