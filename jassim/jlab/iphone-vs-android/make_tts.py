import json,base64,subprocess,sys,urllib.request,os,time
L=["أراهنك... ما تقدر تدافع عن جوالك! آيفون ولا أندرويد؟",
"الآيفون؟ كل شي فيه سلس.",
"بس مقفل... على كيفهم.",
"الأندرويد؟ حر! سوّ اللي تبي.",
"بس يلخبط... إذا ما تعرف له.",
"طيب... الذكاء في الجهاز؟ ولا فيك أنت؟",
"صوّت الحين... واللي ما يصوّت؟ خايف!"]
url="https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent"
for i,t in enumerate(L):
  if len(sys.argv)>1 and str(i) not in sys.argv[1:]: continue
  body={"contents":[{"parts":[{"text":"اقرأ بلهجة خليجية بحرينية، بصوت رجالي حماسي ومستفز بمزح، يتحدى المشاهد، سريع، مثل مقدم برنامج تحدي:\n"+t}]}],
   "generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Fenrir"}}}}}
  for a in range(3):
    try:
      r=urllib.request.urlopen(urllib.request.Request(url,json.dumps(body).encode(),{"Content-Type":"application/json","x-goog-api-key":"dummy"}),timeout=120)
      d=json.load(r); break
    except Exception as e: print(i,e); time.sleep(5)
  pcm=base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
  open(f"audio/l{i}.pcm","wb").write(pcm)
  subprocess.run(["ffmpeg","-y","-loglevel","error","-f","s16le","-ar","24000","-ac","1","-i",f"audio/l{i}.pcm",
   "-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",f"audio/l{i}.wav"])
  os.remove(f"audio/l{i}.pcm")
  print(i,subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"audio/l{i}.wav"]).decode().strip())
