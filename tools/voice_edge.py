#!/usr/bin/env python3
"""فويس أوفر مجاني بأصوات Microsoft Edge (بدون مفتاح ولا كريدت).

التثبيت (مرة وحدة):
  python3 -m venv ~/.cache/tts-venv && ~/.cache/tts-venv/bin/pip install edge-tts

الاستخدام:
  ~/.cache/tts-venv/bin/python tools/voice_edge.py "النص" طلع.mp3
  ~/.cache/tts-venv/bin/python tools/voice_edge.py "النص" طلع.mp3 --voice ar-KW-NouraNeural --rate=-8% --pitch=+2Hz
  ~/.cache/tts-venv/bin/python tools/voice_edge.py --list        (يطلع الأصوات العربية)

أصوات خليجية: ar-BH-LailaNeural (بحرينية، الافتراضي) ar-BH-AliNeural ar-KW-NouraNeural
ar-AE-FatimaNeural ar-QA-AmalNeural ar-OM-AyshaNeural ar-SA-ZariyahNeural
--srt يطلع ملف كابشن بتوقيت كل جملة جنب الصوت.
ملاحظة: الأصوات خليجية النطق بس تقرا فصحى أكثر من لهجة، فاكتبوا النص بلهجة خفيفة.
"""
import argparse, asyncio, os, ssl, sys

import edge_tts
from edge_tts import communicate as _comm, network as _net

# نستخدم شهادات بروكسي الجهاز إذا موجودة (التحقق يبقى شغال)
_CA = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(_CA):
    ctx = ssl.create_default_context(cafile=_CA)
    _net.SSL_CTX = ctx
    _comm.SSL_CTX = ctx


async def list_voices():
    vm = await edge_tts.list_voices()
    for v in sorted(vm, key=lambda x: x["ShortName"]):
        if v["ShortName"].startswith("ar-"):
            print(v["ShortName"], v["Gender"])


async def speak(text, out, voice, rate, pitch, srt):
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    sub = edge_tts.SubMaker()
    with open(out, "wb") as f:
        async for chunk in c.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                sub.feed(chunk)
    if srt:
        with open(os.path.splitext(out)[0] + ".srt", "w", encoding="utf-8") as f:
            f.write(sub.get_srt())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("text", nargs="?")
    p.add_argument("out", nargs="?")
    p.add_argument("--voice", default="ar-BH-LailaNeural")
    p.add_argument("--rate", default="+0%")
    p.add_argument("--pitch", default="+0Hz")
    p.add_argument("--srt", action="store_true")
    p.add_argument("--list", action="store_true")
    a = p.parse_args()
    if a.list:
        return asyncio.run(list_voices())
    if not a.text or not a.out:
        p.error("لازم النص واسم الملف")
    text = open(a.text[1:], encoding="utf-8").read() if a.text.startswith("@") else a.text
    asyncio.run(speak(text, a.out, a.voice, a.rate, a.pitch, a.srt))
    print("تم:", a.out)


if __name__ == "__main__":
    main()
