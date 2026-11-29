"""Gemini TTS (Zephyr) for the baby-court reel -> voice/vo.wav (24 kHz mono). The proxy injects the key."""
import json, base64, wave, urllib.request, time, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TEXT = "محكمة المواليد، تبدأ الحين! فريق النقوط يقول: الفلوس عملية وتنفع. فريق الطقم يرد: الطقم الناعم يطلع بالصور ويبقى ذكرى. والقاضي البيبي… محتار! احكموا انتوا: فلوس ولا طقم؟ كوخ روزا، عالي."
STYLE = ("Read aloud ONLY the Arabic text after the colon, in a warm, cheerful, playful young Bahraini (Gulf Arabic) "
         "female voice, smiling and lively, with a fun courtroom-comedy energy, at a brisk natural pace. "
         "Do not read this instruction. Text: ")
M = "gemini-2.5-flash-preview-tts"
body = {"contents": [{"parts": [{"text": STYLE + TEXT}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Zephyr"}}}}}
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "voice", "vo.wav")
last = None
for attempt in range(4):
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{M}:generateContent",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": "proxy-injected"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=180))
        pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        break
    except Exception as e:
        last = f"{getattr(e, 'code', '')} {e} {getattr(e, 'read', lambda: b'')()[:300]}"; print(last); time.sleep(4 * (attempt + 1))
else:
    raise SystemExit("TTS failed: " + str(last))
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
print(out, round(len(pcm) / 48000, 2), "s")
