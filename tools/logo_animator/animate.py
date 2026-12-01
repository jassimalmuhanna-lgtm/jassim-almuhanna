#!/usr/bin/env python3
"""موشن لوقو لأي زبون (مجاني بالكامل: Chromium + Canvas/Three.js + ffmpeg + صوت مولد بالكود).

أمثلة:
  python3 tools/logo_animator/animate.py --logo لوقو.png --style glitch --color "#FF7A1A" --name "اسم المحل" --out out.mp4
  python3 tools/logo_animator/animate.py --logo لوقو.png --all --out مجلد/
  python3 tools/logo_animator/animate.py --list

المخرج: 1080x1080 و1080x1920، 30fps، الصوت -14 LUFS، كل ملف أقل من 3MB.
"""
import argparse, base64, colorsys, io, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
STYLES = {
    'glitch': 'تقني: تقطيع وألوان RGB وسكان لاين',
    'shine': 'فخم: لمعة تمر على اللوقو وبريق',
    'bounce': 'مرح: يطيح وينط مع كونفيتي',
    'particles': 'ذرات تتجمع وتصير لوقو',
    'draw': 'خط يرسم حدود اللوقو وبعدين يتعبى',
    'zoom': 'سينمائي: زوم من بعيد مع blur وفلير',
    'ink': 'حبر سايل يكشف اللوقو',
    'flip': 'ثري دي: يلف ويوقف مع انعكاس',
    'pixel': 'بكسل ٨-بت يوضح شوي شوي',
}
SIZES = {'1x1': (1080, 1080), '9x16': (1080, 1920)}


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise SystemExit(f'فشل الأمر: {" ".join(map(str, cmd[:4]))}...\n{r.stderr[-1500:]}')
    return r


# ---------------- تجهيز اللوقو ----------------
def prep_logo(path, mode, work):
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im)
    alpha = a[..., 3]
    has_alpha = (alpha < 250).mean() > 0.01
    note = 'شفاف'
    if mode == 'rembg' or not has_alpha:
        h, w = alpha.shape; b = max(2, int(min(h, w) * 0.02))
        border = np.concatenate([a[:b].reshape(-1, 4), a[-b:].reshape(-1, 4), a[:, :b].reshape(-1, 4), a[:, -b:].reshape(-1, 4)])[:, :3].astype(float)
        uniform = border.std(0).max() < 6  # خلفية سادة فعلاً (مو ورق أو رسم)
        if mode == 'rembg':
            out = os.path.join(work, 'nobg.png')
            run([os.path.join(TOOLS, 'remove_bg.sh'), path, out, 'birefnet-hrsod', '--clean'])
            im = Image.open(out).convert('RGBA'); note = 'شلت الخلفية بـ remove_bg'
        elif mode == 'key' or (mode == 'auto' and uniform):
            key = np.median(border, 0)
            d = np.sqrt(((a[..., :3].astype(float) - key) ** 2).sum(-1))
            # بس الخلفية المتصلة بحواف الصورة (عشان ما ناكل الأبيض اللي داخل اللوقو)
            near = Image.fromarray(((d < 40) * 255).astype('uint8'), 'L').copy()  # copy: بدونها floodfill ما يشتغل
            h, w = d.shape
            for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)] + [(x, 0) for x in range(0, w, 16)] + [(x, h - 1) for x in range(0, w, 16)] + [(0, y) for y in range(0, h, 16)] + [(w - 1, y) for y in range(0, h, 16)]:
                if near.getpixel((x, y)) == 255: ImageDraw.floodfill(near, (x, y), 128)
            bg = np.asarray(near.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(5))) > 0
            k = np.where(bg, np.clip((d - 18) / 42, 0, 1), 1.0)
            rgb = a[..., :3].astype(float)
            kk = np.maximum(k, 1e-3)[..., None]
            rgb = np.where(bg[..., None], np.clip((rgb - key * (1 - kk)) / kk, 0, 255), rgb)
            im = Image.fromarray(np.dstack([rgb, k * 255]).astype('uint8'), 'RGBA')
            note = 'شلت الخلفية بمفتاح اللون'
        elif mode in ('auto', 'card'):
            # لوقو مربع بخلفية مرسومة: نخليه كرت بزوايا دائرية
            w, h = im.size; r = int(min(w, h) * 0.07)
            m = Image.new('L', (w * 3, h * 3), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 3 - 1, h * 3 - 1], r * 3, fill=255)
            im.putalpha(m.resize((w, h), Image.LANCZOS)); note = 'كرت بزوايا دائرية (الخلفية جزء من التصميم)'
    bbox = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    if bbox: im = im.crop(bbox)
    if max(im.size) > 1400:
        k = 1400 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return im, note


def auto_color(im):
    a = np.asarray(im.convert('RGBA')).reshape(-1, 4).astype(float) / 255
    a = a[a[:, 3] > 0.6][::7]
    if not len(a): return '#FF7A1A'
    hsv = np.array([colorsys.rgb_to_hsv(*p[:3]) for p in a])
    m = (hsv[:, 1] > 0.35) & (hsv[:, 2] > 0.3)
    if m.sum() < 30: return '#FF7A1A'
    hb = (hsv[m, 0] * 24).astype(int) % 24
    best = np.bincount(hb, weights=hsv[m, 1] * hsv[m, 2], minlength=24).argmax()
    sel = a[m][hb == best][:, :3]
    c = np.median(sel, 0)
    return '#%02X%02X%02X' % tuple(int(v * 255) for v in c)


def auto_theme(im):
    a = np.asarray(im.convert('RGBA')).astype(float) / 255
    op = a[..., 3] > 0.5
    cover = op.mean(); lum = (a[..., :3][op] @ [0.3, 0.59, 0.11]).mean() if op.any() else 1
    return 'light' if (lum < 0.3 and cover < 0.6) else 'dark'


def data_url(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


# ---------------- الصوت ----------------
def measure(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr, re.S); d = json.loads(m.group(0))
    return float(d['input_i']), float(d['input_tp'])


def make_audio(style, dur, work):
    raw = os.path.join(work, f'{style}_raw.wav'); run([sys.executable, os.path.join(HERE, 'sfx.py'), style, str(dur), raw])
    cur, gain = raw, 0.0
    for i in range(4):
        I, tp = measure(cur)
        if abs(I + 14) < 0.3 and tp <= -1.0: break
        gain += -14 - I
        nxt = os.path.join(work, f'{style}_n{i}.wav')
        run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af', f'volume={gain:.2f}dB,alimiter=limit=0.83:attack=2:release=40:level=false', '-ar', '48000', nxt])
        cur = nxt
    return cur


# ---------------- الرسم والتجميع ----------------
def render_style(style, sizes, cfg, work, out_paths, fps, dur):
    jobs = []
    for sz in sizes:
        w, h = SIZES[sz]
        jobs.append(dict(cfg, style=style, w=w, h=h, dur=dur, fps=fps, outDir=os.path.join(work, f'{style}_{sz}')))
    jf = os.path.join(work, f'{style}_jobs.json'); json.dump(jobs, open(jf, 'w'))
    r = subprocess.run(['node', os.path.join(HERE, 'render.js'), jf], capture_output=True, text=True)
    if r.returncode != 0 or 'PAGE ERR' in r.stderr:
        raise SystemExit(f'[{style}] الرسم فشل:\n{r.stderr[-1500:]}')
    wav = make_audio(style, dur, work)
    for sz, out in zip(sizes, out_paths):
        frames = os.path.join(work, f'{style}_{sz}', 'f%04d.jpg')
        for crf in (19, 22, 25, 28, 31):
            run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(fps), '-i', frames, '-i', wav, '-c:v', 'libx264', '-preset', 'slow',
                 '-crf', str(crf), '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '160k',
                 '-ar', '48000', '-shortest', out])
            if os.path.getsize(out) < 2.9 * 1024 * 1024: break
        print(f'  {style} {sz}: {out} ({os.path.getsize(out) / 1e6:.2f}MB)', flush=True)
        shutil.rmtree(os.path.join(work, f'{style}_{sz}'), ignore_errors=True)


def find_font():
    f = os.path.join(HERE, 'assets', 'BalooBhaijaan2.ttf')
    return f if os.path.exists(f) else None


def contact_sheet(videos, out, times=(0.25, 0.6, 1.0, 1.5, 2.2, 3.3), thumb=200):
    """صورة مقارنة: كل ستايل سطر، وكل لقطة وقت."""
    fnt = ImageFont.truetype(find_font(), 30) if find_font() else ImageFont.load_default()
    small = ImageFont.truetype(find_font(), 20) if find_font() else ImageFont.load_default()
    lab = 190; W = lab + len(times) * (thumb + 8) + 8; H = 50 + len(videos) * (thumb + 8) + 8
    sheet = Image.new('RGB', (W, H), (18, 18, 24)); dr = ImageDraw.Draw(sheet)
    for j, t in enumerate(times): dr.text((lab + 8 + j * (thumb + 8) + thumb // 2, 26), f'{t:.1f}s', fill=(200, 200, 200), font=small, anchor='mm')
    with tempfile.TemporaryDirectory() as td:
        for i, (name, v) in enumerate(videos):
            y = 50 + i * (thumb + 8)
            dr.text((14, y + thumb // 2 - 14), name, fill=(255, 255, 255), font=fnt)
            dr.text((14, y + thumb // 2 + 22), STYLES.get(name, '')[:0], fill=(160, 160, 160), font=small)
            for j, t in enumerate(times):
                p = os.path.join(td, f'{i}_{j}.png')
                subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t), '-i', v, '-frames:v', '1', '-vf', f'scale={thumb}:-1', p])
                if os.path.exists(p):
                    im = Image.open(p); sheet.paste(im, (lab + 8 + j * (thumb + 8), y + (thumb - im.height) // 2))
    sheet.save(out, quality=90); return out


def main():
    ap = argparse.ArgumentParser(description='موشن لوقو مجاني')
    ap.add_argument('--logo'); ap.add_argument('--style', default='shine', help='اسم ستايل أو أكثر بفاصلة')
    ap.add_argument('--all', action='store_true', help='كل الستايلات')
    ap.add_argument('--color', help='اللون الرئيسي، مثل #FF7A1A (إذا ما عطيته، ياخذه من اللوقو)')
    ap.add_argument('--name', default='', help='اسم المحل تحت اللوقو (اختياري)')
    ap.add_argument('--out', default='logo_anim.mp4', help='ملف mp4 أو مجلد مع --all')
    ap.add_argument('--sizes', default='1x1,9x16', help='1x1 و/أو 9x16')
    ap.add_argument('--theme', default='auto', choices=['auto', 'dark', 'light'], help='لون الخلفية')
    ap.add_argument('--bg-remove', default='auto', choices=['auto', 'key', 'rembg', 'card', 'none'],
                    help='auto: شفاف يبقى، خلفية سادة تنشال بمفتاح لون، غيرها يصير كرت. rembg: يستخدم remove_bg.sh')
    ap.add_argument('--dur', type=float, default=3.5); ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--jobs', type=int, default=3, help='كم ستايل يشتغل بنفس الوقت')
    ap.add_argument('--sheet', action='store_true', help='يطلع صورة مقارنة (تلقائي مع --all)')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    if a.list:
        for k, v in STYLES.items(): print(f'{k:10s} {v}')
        return
    if not a.logo: ap.error('لازم --logo')
    styles = list(STYLES) if a.all else [s.strip() for s in a.style.split(',')]
    for s in styles:
        if s not in STYLES: ap.error(f'ستايل مو معروف: {s}. الموجود: {", ".join(STYLES)}')
    sizes = [s.strip() for s in a.sizes.split(',')]
    for s in sizes:
        if s not in SIZES: ap.error('المقاسات: 1x1 أو 9x16')
    if not 2.5 <= a.dur <= 6: ap.error('المدة بين 2.5 و6 ثواني')
    if a.color and not re.fullmatch(r'#?[0-9a-fA-F]{6}', a.color): ap.error('اللون لازم يكون مثل #FF7A1A')

    multi = len(styles) > 1
    if multi or a.out.endswith('/') or os.path.isdir(a.out):
        outdir = a.out[:-4] if a.out.endswith('.mp4') else a.out; prefix = ''
    else:
        outdir = os.path.dirname(os.path.abspath(a.out)); prefix = os.path.splitext(os.path.basename(a.out))[0]
    os.makedirs(outdir, exist_ok=True)

    work = tempfile.mkdtemp(prefix='logoanim_')
    try:
        im, note = prep_logo(a.logo, a.bg_remove, work)
        color = ('#' + a.color.lstrip('#')).upper() if a.color else auto_color(im)
        theme = a.theme if a.theme != 'auto' else auto_theme(im)
        print(f'اللوقو: {im.size[0]}x{im.size[1]} ({note}) | اللون {color} | الخلفية {theme}', flush=True)
        cfg = dict(logo=data_url(im), color=color, theme=theme, name=a.name)
        results = {}

        def job(s):
            outs = []
            for sz in sizes:
                if multi: outs.append(os.path.join(outdir, f'{prefix + "_" if prefix else ""}{s}_{sz}.mp4'))
                elif len(sizes) == 1: outs.append(os.path.join(outdir, f'{prefix}.mp4'))
                else: outs.append(os.path.join(outdir, f'{prefix}_{sz}.mp4'))
            render_style(s, sizes, cfg, work, outs, a.fps, a.dur); results[s] = outs

        with ThreadPoolExecutor(max(1, a.jobs)) as ex:
            list(ex.map(job, styles))
        if a.all or a.sheet:
            sq = sizes.index('1x1') if '1x1' in sizes else 0
            vids = [(s, results[s][sq]) for s in styles]
            sheet = os.path.join(outdir, f'{prefix + "_" if prefix else ""}contact_sheet.jpg')
            print('صورة المقارنة:', contact_sheet(vids, sheet))
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    main()
