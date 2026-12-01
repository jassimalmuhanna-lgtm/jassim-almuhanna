#!/usr/bin/env python3
"""فويس أوفر عربي/خليجي على الجهاز بموديل Audar-TTS V1 Flash (رخصة AudarAI Open License: تجاري مسموح).
يستنسخ أي صوت من مقطع ٥–١٥ ثانية + نصه، ويقبل علامات مشاعر داخل النص مثل [excited] [whispers] [laughs] [curious].

التثبيت (مرة وحدة، ~٦ جيجا):
  python3 -m venv ~/.cache/audar-venv
  ~/.cache/audar-venv/bin/pip install llama-cpp-python neucodec soundfile huggingface_hub "torchao==0.16.0"
الاستخدام:
  ~/.cache/audar-venv/bin/python tools/voice_audar.py "النص" طلع.wav --ref مرجع.wav --ref-text "نص المرجع بالضبط"
  --temp 0.8 أهدى وأثبت، 1.0 أكثر تعبير.  --seed رقم عشان تطلع نفس النتيجة.
الاستنساخ: بس لصوت جاسم أو صوت عندنا إذن صاحبه. لازم نحفظ ملف LICENSE حق Audar مع أي توزيع للموديل.
"""
import argparse, os, re, subprocess, tempfile, time
import soundfile as sf, torch
from huggingface_hub import hf_hub_download
from llama_cpp import Llama
from neucodec import NeuCodec

p = argparse.ArgumentParser()
p.add_argument("text"); p.add_argument("out")
p.add_argument("--ref", required=True); p.add_argument("--ref-text", required=True)
p.add_argument("--quant", default="Q8_0"); p.add_argument("--temp", type=float, default=0.9)
p.add_argument("--seed", type=int, default=7)
a = p.parse_args()
torch.set_num_threads(os.cpu_count() or 4)
t0 = time.time()
gguf = hf_hub_download("audarai/Audar-TTS-V1-Flash", f"Audar-TTS-V1-Flash-{a.quant}.gguf")
llm = Llama(model_path=gguf, n_ctx=4096, n_gpu_layers=0, seed=a.seed, verbose=False)
codec = NeuCodec.from_pretrained("neuphonic/neucodec").eval()
ref16 = os.path.join(tempfile.mkdtemp(), "ref.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.ref, "-ac", "1", "-ar", "16000", ref16], check=True)
with torch.no_grad():
    ref_codes = codec.encode_code(ref16).squeeze().tolist()
ref = "".join(f"<|speech_{c}|>" for c in ref_codes)
prompt = ("user: Convert the text to speech:"
          f"<|REF_TEXT_START|>{a.ref_text}<|REF_TEXT_END|>"
          f"<|REF_SPEECH_START|>{ref}<|REF_SPEECH_END|>"
          f"<|TARGET_TEXT_START|>{a.text}<|TARGET_TEXT_END|>"
          "\nassistant:<|TARGET_CODES_START|>")
t1 = time.time()
tce = llm.tokenize(b"<|TARGET_CODES_END|>", add_bos=False, special=True)[0]
toks = llm.tokenize(prompt.encode("utf-8"), add_bos=False, special=True)
ids = []
for tid in llm.generate(toks, temp=a.temp, top_k=40, top_p=0.9, repeat_penalty=1.1):
    if tid == tce or len(ids) >= 2048:
        break
    ids.append(tid)
txt = "".join(llm.detokenize([t], special=True).decode("utf-8", "ignore") for t in ids)
codes = [int(x) for x in re.findall(r"<\|speech_(\d+)\|>", txt)]
with torch.no_grad():
    wav = codec.decode_code(torch.tensor(codes)[None, None, :]).cpu().numpy()[0, 0, :]
sf.write(a.out, wav, 24000)
print(f"تم: {a.out}  (تحميل {t1-t0:.0f}ث، توليد {time.time()-t1:.0f}ث، {len(wav)/24000:.1f}ث صوت)")
