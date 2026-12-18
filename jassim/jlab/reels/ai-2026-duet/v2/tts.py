import json,base64,urllib.request,sys,wave,io,time,os
L=[
("01","S","بحماس ومكر، كأنها تكشف فضيحة","خليت الذكاء الاصطناعي يلخص سنة مستر جي… وفضحه!"),
("02a","M","مفزوع يترجاها بسرعة","لا لا! لا تنشرينه!"),
("02b","S","بدلع وتحدي","بنشره… وبعطيكم البرومت بعد!"),
("03","S","تشرح ببساطة وسرعة","نسخت البرومت، وحطيته في الذكاء الاصطناعي."),
("04","S","بتشويق، تبطّئ في آخرها","وأول شي طلع… ما توقعته!"),
("05a","S","مصدومة وتضحك","الأكل؟! سنة كاملة؟"),
("05b","M","يدافع عن نفسه بمزح","شنو أسوي؟ جوعان!"),
("06","S","بحماس وتشويق","استنوا استنوا… اللقب أقوى!"),
("07","M","محرج ويتأفف بمزح","لاااا… مو عدل!"),
("08","S","بحماس ودعوة واضحة","تبي البرومت؟ علّق ألفين وستة وعشرين، ويوصلك بالخاص!"),
]
V={"M":"Fenrir","S":"Kore"};MODELS=["gemini-3.8-flash-tts"]
only=sys.argv[1:]
for id,who,style,text in L:
  if only and id not in only: continue
  p=f"اقرأ بلهجة بحرينية خليجية عامية ({'صوت رجالي حماسي' if who=='M' else 'صوت بنت واثقة تمزح'})، {style}:\n{text}"
  body={"contents":[{"parts":[{"text":p}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":V[who]}}}}}
  ok=False
  for m in MODELS:
    for tr in range(4):
      try:
        r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
        d=json.load(urllib.request.urlopen(r,timeout=120));part=d["candidates"][0]["content"]["parts"][0]["inlineData"]
        raw=base64.b64decode(part["data"]);ok=True;break
      except Exception as e: print(id,m,"err",str(e)[:60]);time.sleep(25);
    if ok: break
  if not ok: print(id,"FAILED");continue
  out=f"v2/audio/{id}.wav"
  if part["mimeType"].startswith("audio/wav"): open(out,'wb').write(raw)
  else:
    w=wave.open(out,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(raw);w.close()
  print(id,m,"ok")
