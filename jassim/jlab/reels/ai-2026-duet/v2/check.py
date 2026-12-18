import json,base64,urllib.request,glob,sys,time
fs=sys.argv[1:] or sorted(glob.glob('v2/build/*.wav'))
parts=[{"text":"Transcribe each Arabic clip exactly, one line per clip: <name>: <text> (male/female)."}]
for f in fs: parts+= [{"text":"clip "+f.split('/')[-1]},{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(f,'rb').read()).decode()}}]
for m in ["gemini-3.8-flash","gemini-3.8-flash","gemini-3.8-flash","gemini-3.8-flash"]:
  try:
    r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",data=json.dumps({"contents":[{"parts":parts}]}).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
    print(json.load(urllib.request.urlopen(r,timeout=300))["candidates"][0]["content"]["parts"][0]["text"]);break
  except Exception as e: print(m,e);time.sleep(10)
