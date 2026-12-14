import json,sys,base64,urllib.request,subprocess
model,voice,out=sys.argv[1],sys.argv[2],sys.argv[3]
text="""Say excitedly and fast: بثانية وحدة! ميزة جبارة نزلت في الواتساب. عندك عزيمة أو حجز ملعب، وتبي تعرف منو بيحضر؟ ادخل الإعدادات، واضغط على المناسبات. اضغط علامة الزائد، واكتب اسم المناسبة والوقت. بعدها ارسلها للناس اللي تبيهم. يوصلهم الكرت، ويقدرون يأكدون الحضور أو يعتذرون. وأنت تفتح المناسبة، وتشوف منو جاي ومنو معتذر. تابعوا جيه لاب، كل يوم معلومة."""
body={"contents":[{"parts":[{"text":text}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"proxy-injected"})
d=json.load(urllib.request.urlopen(req,timeout=180))
pcm=base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
open(out+".pcm","wb").write(pcm)
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","s16le","-ar","24000","-ac","1","-i",out+".pcm",out],check=True)
