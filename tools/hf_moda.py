#!/usr/bin/env python3
"""hf_moda.py: حركة شفايف بالذكاء الاصطناعي (MoDA على Hugging Face، مجاني بحساب جاسم).
الاستخدام: python3 tools/hf_moda.py وجه.jpg صوت.wav طلع.mp4 [المشاعر]
- الصورة: وجه قريب (مربع ~512). المشاعر: Happiness / Neutral / Anger / Surprise ...
- المفتاح محفوظ في إعدادات البيئة والبروكسي يحطه أوتوماتيك. لا تحط مفتاح حقيقي هني.
- مهم: لازم المفتاح يروح في هيدر Authorization (مو token=)، لأن مكتبة gradio تحوله لهيدر ثاني والبروكسي ما يبدله.
- الوقت المجاني محدود باليوم (كل تشغيل يحجز ~٣ دقايق).
"""
import sys, shutil
from gradio_client import Client, handle_file
img, aud, out = sys.argv[1:4]
emo = sys.argv[4] if len(sys.argv) > 4 else "Happiness"
c = Client("https://multimodalart-moda-fast-talking-head.hf.space/", headers={"Authorization": "Bearer proxy-injected"}, verbose=False)
r = c.predict(handle_file(img), handle_file(aud), emo, 1.2, api_name="/generate_motion")
shutil.copy(r["video"], out); print("خلص:", out)
