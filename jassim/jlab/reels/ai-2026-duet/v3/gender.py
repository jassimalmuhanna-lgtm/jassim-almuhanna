import json,base64,urllib.request,sys,time
fs=sys.argv[1:]
parts=[{"text":"For each clip, say only whether the speaker is a MAN or a WOMAN. Format: <name>: MAN/WOMAN"}]
for f in fs: parts+=[{"text":"clip "+f},{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}]
for i in range(5):
  try:
    r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",data=json.dumps({"contents":[{"parts":parts}]}).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
    print(json.load(urllib.request.urlopen(r,timeout=300))["candidates"][0]["content"]["parts"][0]["text"]);break
  except Exception as e: print(e);time.sleep(15)
