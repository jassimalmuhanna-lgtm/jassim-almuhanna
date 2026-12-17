import json,base64,urllib.request,wave,time,os
L=[
("بصوت هامس دافي وبطيء جداً، قريب من الأذن، كأنك تكلمين صديقتك بسر: ","حامل؟"),
("بصوت هادي وناعم وبطيء، فيه ابتسامة: ","وتبين تسوين جندر ريفيل؟"),
("بصوت دافي هادي، فيه حماس خفيف يبدأ: ","تعالي… أعطيج فكرة جديدة."),
("بصوت أعلى شوي، متوسط السرعة، فيه إحساس: ","صديقاتج بعيد… وخواتج مسافرين؟"),
("بصوت يرتفع ويتحمس، أسرع شوي: ","الحين يتجمعون وياج… من أي مكان!"),
("بصوت متحمس وعالي وسريع، طاقة عالية: ","جندر ريفيل أونلاين! رابط واحد للكل!"),
("بصوت متحمس وسريع جداً، إيقاع ريلز: ","باسم عائلتكم، ألوانكم، صوركم… على كيفكم!"),
("بأعلى حماس، صوت فرحان ومنفجر بالفرحة: ","ولحظة الكشف… تنفجر فرحة!"),
("بصوت دافي وواثق، يهدى شوي بالختام، فيه ابتسامة: ","من جي لاب… خلي فرحتج توصل."),
]
pre="اقرئي بلهجة بحرينية خليجية طبيعية، صوت أنثى. "
for i,(st,t) in enumerate(L):
    if os.path.exists(f"l{i}.wav"): continue
    body={"contents":[{"parts":[{"text":pre+st+t}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Zephyr"}}}}}
    for a in range(4):
        try:
            req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
            r=json.load(urllib.request.urlopen(req,timeout=120))
            pcm=base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            with wave.open(f"l{i}.wav","wb") as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm)
            print(i,round(len(pcm)/48000,2),flush=True); break
        except Exception as e:
            print(i,"retry",getattr(e,'code',e),flush=True); time.sleep(65)
    time.sleep(6)
