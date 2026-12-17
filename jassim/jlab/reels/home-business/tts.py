# Free Gemini TTS for each line. Usage: python3 tts.py [ids...]
import json,base64,subprocess,sys,time,urllib.request,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LINES=json.load(open('lines.json'))
V={'mrj':('Fenrir','a cheerful, energetic young Gulf Arab man (Bahraini accent), fast and punchy like a viral reel'),
   'msj':('Zephyr','a lively, playful young Gulf Arab woman (Bahraini accent), bright and fast like a viral reel host')}
MODELS=['gemini-3.8-flash-tts','gemini-2.5-flash-preview-tts','gemini-3.1-flash-tts-preview']
def gen(l):
    voice,style=V[l['who']]
    body={"contents":[{"parts":[{"text":f"Read this Gulf Arabic line as {style}. {l.get('how','')}\n\n{l['text']}"}]}],
          "generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voice}}}}}
    for m in MODELS:
        for t in range(3):
            try:
                r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                  data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":"proxy-injected"})
                d=json.load(urllib.request.urlopen(r,timeout=120))
                pcm=base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data'])
                open('/tmp/p.pcm','wb').write(pcm)
                subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar','24000','-ac','1','-i','/tmp/p.pcm',
                  '-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                  f"audio/{l['id']}_{l['who']}.wav"],check=True)
                print(l['id'],m,'ok');return
            except Exception as e:
                print(l['id'],m,'err',str(e)[:120]);time.sleep(4*(t+1))
ids=sys.argv[1:]
for l in LINES:
    if not ids or l['id'] in ids: gen(l)
