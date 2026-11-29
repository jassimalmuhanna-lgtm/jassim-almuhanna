#!/usr/bin/env python3
# يولد حرف ثري دي مصنوع من أداة (مجاني، على الجهاز، بدون مفتاح ولا كريدت).
# الموديل: SDXL-Turbo + ControlNet Scribble (xinsir، رخصة Apache 2.0). الحرف يتحدد بخط أبيض، والأداة بالبرومبت.
# التثبيت أول مرة (بره المشروع):
#   python3 -m venv ~/.cache/sd-venv
#   ~/.cache/sd-venv/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch
#   ~/.cache/sd-venv/bin/pip install diffusers transformers accelerate safetensors
# الاستخدام:
#   ~/.cache/sd-venv/bin/python tools/ai_letter.py A "a copper camera tripod with a camera on top" out_dir [--seeds 1,2,3] [--scales 0.7,0.9] [--scribble ملف.png]
# نصايح: لا تكتب كلمة letter في وصف الأداة (يطلع حرف سادة). قوة 0.7 = أداة أوضح، 0.9 = حرف أوضح.
# للحروف الصعبة ارسم خطوط الأداة بنفسك (أبيض على أسود 512) ومررها بـ --scribble.
# الطلع 512 بكسل على خلفية غامقة، بعدها: tools/remove_bg.sh in.png out.png birefnet-hrsod --clean
import argparse, os, torch
from diffusers import ControlNetModel, StableDiffusionXLControlNetPipeline
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("letter"); ap.add_argument("tool"); ap.add_argument("out")
ap.add_argument("--seeds", default="1,2,3"); ap.add_argument("--scales", default="0.7,0.9")
ap.add_argument("--scribble"); ap.add_argument("--material", default="polished copper metal with highlights")
ap.add_argument("--font", default="/mnt/skills/examples/canvas-design/canvas-fonts/InstrumentSans-Regular.ttf")
a = ap.parse_args()
torch.set_num_threads(os.cpu_count() or 4)
os.makedirs(a.out, exist_ok=True)

if a.scribble:
    ctrl = Image.open(a.scribble).convert("RGB").resize((512, 512))
else:
    im = Image.new("RGB", (1024, 1024)); d = ImageDraw.Draw(im); f = ImageFont.truetype(a.font, 760)
    b = d.textbbox((0, 0), a.letter, font=f)
    d.text(((1024 - (b[2] - b[0])) / 2 - b[0], (1024 - (b[3] - b[1])) / 2 - b[1]), a.letter, font=f, fill="white")
    ctrl = im.resize((512, 512))

cn = ControlNetModel.from_pretrained("xinsir/controlnet-scribble-sdxl-1.0", torch_dtype=torch.bfloat16)
pipe = StableDiffusionXLControlNetPipeline.from_pretrained("stabilityai/sdxl-turbo", controlnet=cn,
                                                           torch_dtype=torch.bfloat16, variant="fp16")
prompt = (f"{a.tool}, detailed realistic object, 3D render, {a.material}, studio lighting, "
          "isolated on pure black background, product shot")
for sc in [float(x) for x in a.scales.split(",")]:
    for sd in [int(x) for x in a.seeds.split(",")]:
        p = f"{a.out}/{a.letter}_c{int(sc*100)}_s{sd}.png"
        pipe(prompt, image=ctrl, controlnet_conditioning_scale=sc, num_inference_steps=4, guidance_scale=0.0,
             width=512, height=512, generator=torch.Generator().manual_seed(sd)).images[0].save(p)
        print("تم:", p, flush=True)
