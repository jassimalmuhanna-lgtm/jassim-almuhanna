"""Gemini TTS (Charon) for the JLab ipad-tea test (cinematic) -> voice/vo.wav (24 kHz mono). The proxy injects the key."""
import json, base64, wave, urllib.request, time, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TEXT = "J Lab!"
STYLE = ("Say ONLY the words after the colon, pronounced \"Jay Lab\", in a very deep, slow, cinematic male movie-trailer voice, "
         "like a blockbuster logo reveal, powerful, calm and clear, short. Do not read this instruction. Text: ")
M = "gemini-2.5-flash-preview-tts"
body = {"contents": [{"parts": [{"text": STYLE + TEXT}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}}}}
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "audio", "jlab_charon.wav")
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
