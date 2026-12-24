import json,base64,urllib.request,sys
P=[{"text":"Transcribe each separate Arabic clip exactly as heard. Format: name: text"}]
for n in sys.argv[1:]: P+=[{"text":n},{"inlineData":{"mimeType":"audio/wav","data":base64.b64encode(open(n,"rb").read()).decode()}}]
for m in("gemini-3.1-flash-lite","gemini-3.8-flash","gemini-3.1-flash-lite"):
    try:
        r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",data=json.dumps({"contents":[{"parts":P}]}).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
        print(m,json.load(urllib.request.urlopen(r,timeout=25))["candidates"][0]["content"]["parts"][0]["text"]);break
    except Exception as e: print(m,e)
