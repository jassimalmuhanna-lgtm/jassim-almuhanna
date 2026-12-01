#!/usr/bin/env python3
"""فويس أوفر مفتوح المصدر على الجهاز بموديل Chatterbox Multilingual (رخصة MIT، تجاري مسموح).
يدعم العربي، والتحكم بالحماس (--emo) واستنساخ صوت من مقطع ٥–١٠ ثواني (--ref).
ملاحظة: الموديل يحط علامة مائية مخفية (Perth) في الصوت، ما تنسمع.

التثبيت (مرة وحدة، ~٦ جيجا):
  python3 -m venv ~/.cache/chatterbox-venv && ~/.cache/chatterbox-venv/bin/pip install chatterbox-tts
الاستخدام:
  ~/.cache/chatterbox-venv/bin/python tools/voice_chatterbox.py "النص" طلع.wav --ref صوت_مرجع.wav --emo 0.6
  --emo: 0.3 هادي، 0.5 عادي، 0.8 حماسي.   --cfg: أقل = أبطأ وأهدى (0.3–0.5).
الاستنساخ: بس لصوت جاسم أو صوت عندنا إذن صاحبه.
"""
import argparse, time
import torch, torchaudio
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

p = argparse.ArgumentParser()
p.add_argument("text"); p.add_argument("out")
p.add_argument("--ref"); p.add_argument("--emo", type=float, default=0.5)
p.add_argument("--cfg", type=float, default=0.5); p.add_argument("--lang", default="ar")
a = p.parse_args()
torch.set_num_threads(4)
t0 = time.time()
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
t1 = time.time()
kw = dict(language_id=a.lang, exaggeration=a.emo, cfg_weight=a.cfg)
if a.ref:
    kw["audio_prompt_path"] = a.ref
wav = m.generate(a.text, **kw)
torchaudio.save(a.out, wav, m.sr)
print(f"تم: {a.out}  (تحميل {t1-t0:.0f}ث، توليد {time.time()-t1:.0f}ث)")
