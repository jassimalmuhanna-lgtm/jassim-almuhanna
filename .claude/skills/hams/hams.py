import json,base64,os,sys,urllib.request,wave
def tts(text,voice,out,style):
    body={"contents":[{"parts":[{"text":f"{style}\n{text}"}]}],
      "generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
    for m in ["gemini-2.5-flash-preview-tts","gemini-2.5-flash-tts"]:
        try:
            r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":os.environ.get("GEMINI_API_KEY","dummy")})
            d=json.load(urllib.request.urlopen(r,timeout=120))
            pcm=base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            w=wave.open(out,"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm);w.close();print("ok",m,out);return
        except Exception as e: print(m,e, getattr(e,'read',lambda:b'')()[:200])
style=sys.argv[4] if len(sys.argv)>4 else "Whisper this very softly and slowly, breathy intimate female whisper close to the mic, Gulf Arabic (Bahraini) accent:"
tts(sys.argv[1],sys.argv[2],sys.argv[3],style)
