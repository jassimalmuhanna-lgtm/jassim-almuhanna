#!/usr/bin/env python3
"""يركّب اسم المحل على لوحة الباب ويطلع فيديو جاهز للواتساب. سريع، لأن المشهد مرندر من قبل: scene.mp4 (لوحة فاضية) و scene.json (مكان اللوحة).

  أول: pip install opencv-python-headless pillow
  python3 personalize.py "كوفي فلان"               اسم واحد
  python3 personalize.py --file names.txt          اسم في كل سطر
الناتج في out/ . أسامي المحلات ما تنرفع على المستودع (out/ و names*.txt متجاهلة في .gitignore).
"""
import glob, json, os, re, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(H, *a); FONT = P('fonts/BalooBhaijaan2.ttf'); W_, H_ = 1200, 600

def font(sz):
    f = ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM); f.set_variation_by_axes([800]); return f

KIND = 'كوفي كافيه كوفيشوب مطعم مطبخ محل متجر صالون مخبز مخابز حلويات حلا روضة حضانة أكاديمية بوتيك معرض مركز'.split()

def sign(name):
    """شفافية النص على لوحة 1200×600. يختار سطر أو سطرين، أيهم أكبر. "كوفي | فلان" يجبر السطرين."""
    ws, best = name.split(), None
    if '|' in ws: cuts = [ws.index('|')]; ws.remove('|')
    elif ws[0] in KIND and len(ws) == 3: cuts = [1]   # كلمة النوع بروحها فوق، والاسم كامل تحت
    else: cuts = range(len(ws))
    for cut in cuts:
        lines = [' '.join(ws)] if cut == 0 else [' '.join(ws[:cut]), ' '.join(ws[cut:])]; sz = 300 if len(lines) == 1 else 190
        while sz > 40 and max(font(sz).getlength(l) for l in lines) > 1000: sz -= 5
        wd = max(font(sz).getlength(l) for l in lines)
        if best is None or sz > best[0] * 1.08 or (sz == best[0] and len(best[1]) == 2 and wd < best[2]): best = (sz, lines, wd)
    sz, lines, _ = best; im = Image.new('L', (W_, H_)); d = ImageDraw.Draw(im); step = sz * 1.26; rtl = bool(re.search('[\u0600-\u06ff]', name))
    for i, l in enumerate(lines): d.text((W_ / 2, H_ / 2 + sz * .04 + (i - (len(lines) - 1) / 2) * step), l, font=font(sz), fill=255, anchor='mm', direction='rtl' if rtl else 'ltr')
    if sz < 90: print(f'⚠️ الاسم طويل والخط صغير: {name}')
    return np.asarray(im, np.float32) / 255

def make(name):
    t = sign(name); src = np.float32([[0, 0], [W_, 0], [W_, H_], [0, H_]]); info = json.load(open(P('scene.json'))); n = round(info['total'] * info['fps']); D = n / info['fps']
    os.makedirs(P('out'), exist_ok=True); out = P('out', re.sub(r'[^\w\u0600-\u06ff]+', '-', name).strip('-') + '.mp4')
    os.makedirs(P('base'), exist_ok=True); wav = P('base', f'a{os.getpid()}.wav'); subprocess.run(['python3', P('sfx.py'), P('scene.json'), wav], check=True)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', P('scene.mp4'), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    logo = P('../brand/jlab-logo-anim-3s.mp4'); off = D - .3
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(info['fps']), '-i', '-', '-i', logo, '-i', wav, '-filter_complex',
        f"[0:v]format=yuv420p,setsar=1,settb=1/30[a];[1:v]fps=30,pad=1080:1920:0:380:0x020203,drawtext=fontfile={FONT}:text='@jlab.bh':fontsize=76:fontcolor=0xFFF4DC:x=(w-text_w)/2:y=1500:alpha='min(1,max(0,(t-.9)*4))',format=yuv420p,setsar=1,settb=1/30[l];[a][l]xfade=transition=circleclose:duration=0.3:offset={off:.3f}[v];"
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(off * 1000)}:all=1[la];[2:a][la]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=192000,alimiter=limit=0.5:attack=2:release=60:level=0,aresample=48000[au]",
        '-map', '[v]', '-map', '[au]', '-c:v', 'libx264', '-crf', '22', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(n):
        im = np.frombuffer(dec.stdout.read(1080 * 1920 * 3), np.uint8).reshape(1920, 1080, 3).copy(); J = info['track'][i]
        if J:
            C = np.float32(J['c']); lit = J['lit']; x0, y0 = np.maximum(0, C.min((0, 1)) - 30).astype(int); x1, y1 = (C.max((0, 1)) + 30).astype(int); x1, y1 = min(1080, x1), min(1920, y1)
            if x1 > x0 and y1 > y0:
                a = np.zeros((y1 - y0, x1 - x0), np.float32)   # متوسط أماكن اللوحة داخل الفريم = نفس تغبيش الحركة والعدسة
                for c in C: a += cv2.warpPerspective(t, cv2.getPerspectiveTransform(src, c - np.float32([x0, y0])), (x1 - x0, y1 - y0), flags=cv2.INTER_AREA)
                a /= len(C); col = np.float32([214, 236, 246]) * (.8 + .2 * min(1, lit)) + np.float32([12, 12, 8]) * lit; roi = im[y0:y1, x0:x1].astype(np.float32)
                roi = roi * (1 - a[..., None]) + np.minimum(255, col) * a[..., None]; roi += cv2.GaussianBlur(a, (0, 0), 14)[..., None] * np.float32([38, 70, 92]) * lit * .55; im[y0:y1, x0:x1] = np.clip(roi, 0, 255)
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); assert ff.wait() == 0, 'ffmpeg فشل'; dec.wait(); os.remove(wav); print('✅', out, f'{os.path.getsize(out) / 1e6:.1f}MB')

if __name__ == '__main__':
    A = sys.argv[1:]; names = [l.strip() for l in open(A[1], encoding='utf8') if l.strip()] if A and A[0] == '--file' else A
    if not names: sys.exit(__doc__)
    for nm in names: make(nm)
