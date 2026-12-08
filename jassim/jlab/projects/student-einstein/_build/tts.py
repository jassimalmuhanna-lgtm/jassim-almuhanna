"""Gemini TTS (free, proxy injects key). usage: tts.py VOICE out.wav"""
import json, base64, wave, urllib.request, time, sys
TEXT = ("يا أولياء الأمور… بروجكت بكرة؟ لا تسهرون! "
        "عطونا الفكرة، ونصممها لوحة حلوة تشرح فيها بنتكم قدام الصف. "
        "توصلكم جاهزة للطباعة… وتطلع بهالشكل! "
        "جيلاب… ارتاحوا، شغلكم علينا.")
STYLE = ("Read the Arabic text after the colon in a Gulf (Bahraini) accent, as an energetic, upbeat, "
         "warm young male promo voice for a fun school-project ad. Fast, punchy, smiling. "
         "Pronounce جيلاب as 'Jay Lab'. Do not read this instruction. Text: ")
voice, out = sys.argv[1], sys.argv[2]
if len(sys.argv) > 3: TEXT = sys.argv[3]
body = {"contents": [{"parts": [{"text": STYLE + TEXT}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
for a in range(4):
    try:
        req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent",
            data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": "proxy-injected"})
        d = json.load(urllib.request.urlopen(req, timeout=180))
        pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]); break
    except Exception as e:
        print(e, getattr(e, 'read', lambda: b'')()[:200]); time.sleep(5 * (a + 1))
else: raise SystemExit("fail")
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
print(out, round(len(pcm) / 48000, 2), "s")
