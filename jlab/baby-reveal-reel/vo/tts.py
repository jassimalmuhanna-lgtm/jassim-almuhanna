import json,sys,base64,urllib.request,wave
lines=[
"صديقاتج بعيد… وخواتج مسافرين.",
"بس الكل يبي يعرف: ولد ولا بنت؟",
"الحين يتجمعون وياج… من أي مكان.",
"جندر ريفيل أونلاين… رابط واحد للكل.",
"باسم عائلتكم.",
"ألوانكم، صوركم… كل شي على كيفكم.",
"ولحظة الكشف… تنفجر فرحة!",
"من جي لاب… خلي فرحتج توصل.",
]
style="اقرئي بصوت أنثى خليجية دافية ومتحمسة شوي، بلهجة بحرينية طبيعية، وبإيقاع ريلز سريع: "
for i,t in enumerate(lines):
    body={"contents":[{"parts":[{"text":style+t}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Zephyr"}}}}}
    req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
    try:
        r=json.load(urllib.request.urlopen(req,timeout=120))
        pcm=base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        with wave.open(f"l{i}.wav","wb") as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm)
        print(i,len(pcm)/48000)
    except Exception as e:
        print(i,"ERR",getattr(e,'read',lambda:b'')()[:300] or e)
