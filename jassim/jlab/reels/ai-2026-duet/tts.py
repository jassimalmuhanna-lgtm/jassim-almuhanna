import json,base64,urllib.request,sys,wave,os,time
L=[
("01m","M","بصدمة وصوت عالي","الذكاء الاصطناعي فضحني!"),
("01s","S","بصدمة وحماس","شوف شنو قال عني!"),
("03","M","بسرعة وحماس، يوقف الكل","ستوب ستوب! واحد واحد!"),
("04","S","بثقة ودلع وتنافس","زين، بس أنا أول!"),
("05","S","بغموض وتشويق، بطيء شوي","وآخر شي قاله لي... ما توقعته أبد!"),
("06","M","يضحك ويطنز بمزح","ههه! ما توقعت منك غير هالشي!"),
("07","S","بثقة ومكر","انتظر انتظر... شوف لقبك أول!"),
("08","S","مصدومة وتضحك","الأكل؟! سنة كاملة؟"),
("09","M","بفخر ومزح، يتفلسف","شنو أسوي؟ الذكاء الاصطناعي طباخي!"),
("10m","M","بتحدي للكاميرا","منو أحسن؟"),
("10s","S","بتحدي للكاميرا","منو أحسن؟"),
("11","S","همس واطي جداً، سر","قال إن ألفين وسبعة وعشرين..."),
("12","M","يقاطع بسرعة ومزح","لا لا لا! لا تقولين! خلهم يجربونه بنفسهم!"),
("13m","M","بحماس، دعوة","تابعنا وعلّق ألفين وستة وعشرين، ويوصلك بالخاص!"),
("13s","S","بحماس، دعوة","تابعنا وعلّق ألفين وستة وعشرين، ويوصلك بالخاص!"),
("14","S","تطالع الكاميرا بفضول ومزح","بس انتظر... الذكاء الاصطناعي شنو قال عنك إنت؟"),
]
MODEL=os.environ.get("MODEL","gemini-2.5-flash-preview-tts")
V={"M":"Fenrir","S":"Kore"}
only=sys.argv[1:]
for id,who,style,text in L:
  if only and id not in only: continue
  p=f"اقرأ بلهجة بحرينية خليجية عامية ({'صوت رجالي حماسي' if who=='M' else 'صوت بنت واثقة تمزح'})، {style}:\n{text}"
  body={"contents":[{"parts":[{"text":p}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":V[who]}}}}}
  pcm=None
  for tr in range(6):
    try:
      r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/"+MODEL+":generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"dummy"})
      d=json.load(urllib.request.urlopen(r,timeout=120))
      pcm=base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]);break
    except Exception as e:
      print(id,"err",e);time.sleep(25)
  if pcm is None: print(id,"FAILED");continue
  w=wave.open(f"audio/{id}.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm);w.close()
  print(id,len(pcm)/48000)
