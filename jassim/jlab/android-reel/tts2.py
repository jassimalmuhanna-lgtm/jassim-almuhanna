import json,base64,sys,urllib.request,wave
m,text,out=sys.argv[1:4]
st="[whispers softly]"
b={"contents":[{"parts":[{"text":st+" "+text}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Achernar"}}}}}
try:
    r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",data=json.dumps(b).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"d"})
    pcm=base64.b64decode(json.load(urllib.request.urlopen(r,timeout=45))["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    w=wave.open(out,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm);w.close();print("ok",m,out)
except Exception as e: print(m,e,[l for l in getattr(e,'read',lambda:b'')().decode().split('\n') if 'quotaId' in l or 'retry' in l.lower()][:3])
