import json,base64,urllib.request,sys,wave,time
L=[("01","S","هالترند للحين ما وصل البحرين… خلك إنت الأول!"),
("02","M","برومت واحد، يسوي لك ملخص سنتك ألفين وستة وعشرين."),
("03","S","تحطه في الذكاء الاصطناعي، ويقول لك أكثر شي سألت عنه طول السنة."),
("04","M","وبعدها يعطيك لقب… يفشّل!"),
("05","S","وتوقعاته لسنتك ألفين وسبعة وعشرين بعد!"),
("06","M","تبي تعرف وش بيطلع لك إنت؟"),
("07","S","والبرومت؟ عندنا!"),
("08m","M","تابع الحساب، وعلّق ألفين وستة وعشرين، ويوصلك بالخاص!"),
("08s","S","تابع الحساب، وعلّق ألفين وستة وعشرين، ويوصلك بالخاص!")]
V={"M":"Fenrir","S":"Kore"};only=sys.argv[1:]
for id,who,text in L:
  if only and id not in only: continue
  body={"contents":[{"parts":[{"text":text}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":V[who]}}}}}
  ok=False
  for tr in range(3):
    try:
      r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{'gemini-3.8-flash-lite-tts'}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
      part=json.load(urllib.request.urlopen(r,timeout=120))["candidates"][0]["content"]["parts"][0]["inlineData"];ok=True;break
    except Exception as e: print(id,"err",str(e)[:50]);time.sleep(20)
  if not ok: print(id,"FAILED");continue
  raw=base64.b64decode(part["data"]);out=f"v3/audio/{id}.wav"
  if part["mimeType"].startswith("audio/wav"): open(out,'wb').write(raw)
  else: w=wave.open(out,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(raw);w.close()
  print(id,"ok")
