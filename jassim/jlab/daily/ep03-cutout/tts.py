import json,sys,base64,urllib.request,subprocess
model,voice,out=sys.argv[1],sys.argv[2],sys.argv[3]
text="""Say excitedly and fast: بثانية وحدة! تبي تشيل خلفية أي صورة، بدون أي برنامج؟ افتح الصورة في الصور، واضغط ضغطة طويلة على الشي اللي تبيه. بيلمع وينقص من الخلفية. اختار نسخ، أو أضف ملصق. وبعدها الصقه وين ما تبي، في الواتساب أو في تصميمك. تشتغل في الآيفون، آي أو إس ستطعش وفوق. تابعوا جيه لاب، كل يوم معلومة."""
body={"contents":[{"parts":[{"text":text}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"proxy-injected"})
d=json.load(urllib.request.urlopen(req,timeout=180))
pcm=base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
open(out+".pcm","wb").write(pcm)
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","s16le","-ar","24000","-ac","1","-i",out+".pcm",out],check=True)
