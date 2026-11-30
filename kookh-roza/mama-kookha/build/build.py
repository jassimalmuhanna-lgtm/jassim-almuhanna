# بناء ريلز «ماما كوخة» — حلقة التعارف
# الاستخدام:  python3 build.py            (يبني الريلز كامل)
#             python3 build.py --preview  (بدون رسم الإطارات من جديد إذا موجودة)
# لإضافة/شيل مقطع: عدلي ORDER تحت. إذا ملف المقطع مو موجود، ينشال تلقائياً.
import json, os, subprocess, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = os.path.join(HERE, '..', 'clips')
SCRATCH = os.environ.get('MK_SCRATCH', '/tmp/mk-build')
# النسخ التجريبية تروح للسكراتشباد؛ النهائي بس مع --final يروح لمجلد المشروع
OUT = os.path.join(HERE, '..') if '--final' in sys.argv else os.path.join(SCRATCH, 'out')
WORK = os.path.join(SCRATCH, 'work')
FPS = 24
XF = 0.30          # مدة الانتقال بين المقاطع (blur dissolve)
END_HOLD = 2.7     # مدة كرت الختام
FY = 0.30          # نقطة تركيز الزوم (الوجه فوق)

# ---- المقاطع بالترتيب: (ملف، بداية، نهاية، نقاط الزوم [(ثانية محلية، زوم)]) ----
SEG = {
 'clip1': dict(a=0.30, b=7.05, zoom=[(0.30,1.00),(1.30,1.00),(1.75,1.07),(4.2,1.07),(4.6,1.11),(7.05,1.13)]),
 'clip2': dict(a=0.50, b=8.95, zoom=[(0.50,1.03),(4.9,1.06),(5.3,1.10),(8.95,1.12)]),
 'clip4': dict(a=0.30, b=9.15, zoom=[(0.30,1.03),(1.6,1.06),(1.9,1.11),(3.4,1.11),(4.0,1.04),(9.15,1.08)]),
 'clip3': dict(a=0.55, b=9.30, zoom=[(0.55,1.03),(2.3,1.04),(2.6,1.08),(6.2,1.08),(6.6,1.12),(9.3,1.14)]),
}
ORDER = [c for c in ['clip1', 'clip2', 'clip4', 'clip3'] if os.path.exists(os.path.join(CLIPS, c + '.mp4'))]

# ---- المؤثرات (بالوقت المحلي لكل مقطع) ----
FX = {
 'clip1': dict(title=(0.35, 3.2), sparkle=[dict(t=1.45, x=540, y=1080, w=760, h=300, n=7, seed=11),
                                           dict(t=1.7, x=540, y=430, w=520, h=360, n=5, seed=5)],
               sfx=[('ding', 1.45, 0.55), ('sparkle', 1.5, 0.5)]),
 'clip2': dict(sfx=[]),
 'clip4': dict(glint=dict(t0=1.05, t1=3.2, x=400, y=780, lx=150, ly=640, label='سر!'),
               hearts=[dict(t=4.6, x=470, y=1050, n=7, gap=0.16, dx=60, dy=-560, size=46, seed=21)],
               sfx=[('sparkle', 1.1, 0.45), ('pop', 4.7, 0.5), ('pop', 5.05, 0.4), ('pop', 5.4, 0.35)]),
 'clip3': dict(arrow=(0.95, 4.0, 1585), sfx=[('tick', 1.25, 0.6), ('tick', 1.8, 0.5)],
               hearts=[dict(t=7.05, x=520, y=640, n=8, gap=0.1, dx=260, dy=-520, size=40, seed=33)],
               kiss_pop=[7.1, 7.35, 7.6]),
}
WORDS = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf-8'))

def run(cmd):
    print('>>', ' '.join(cmd)[:300]); subprocess.run(cmd, check=True)

def zexpr(kf):
    # زوم ناعم (smoothstep) بين نقاط الزوم، t محلي يبدأ من صفر بعد القص
    a0 = kf[0][0]; e = f'{kf[-1][1]}'
    for (t0, z0), (t1, z1) in reversed(list(zip(kf, kf[1:]))):
        t0 -= a0; t1 -= a0
        u = f'clip((t-{t0:.3f})/{max(t1-t0,1e-3):.3f},0,1)'
        e = f'if(lt(t,{t1:.3f}),{z0}+({z1}-{z0})*({u})*({u})*(3-2*({u})),{e})'
    return e

def main():
    os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    # ---- الأوقات العامة ----
    off, t = {}, 0.0
    for c in ORDER:
        off[c] = t; t += SEG[c]['b'] - SEG[c]['a'] - XF
    vid_end = t + XF
    g = lambda c, x: off[c] + x - SEG[c]['a']
    end_t0 = vid_end - 0.20
    dur = end_t0 + END_HOLD
    TL = dict(fps=FPS, dur=dur, title=dict(t0=0, t1=0, sub='أمّكم اللي تبي مصلحتكم'), captions=[], sparkles=[], hearts=[],
              glint=None, arrow=None, leaks=[], end=dict(t0=end_t0))
    sfx = []
    for i, c in enumerate(ORDER):
        if i > 0:
            TL['leaks'].append(dict(t=off[c] + XF / 2, a=0.5)); sfx.append(('whoosh', off[c] - 0.12, 0.45))
        fx = FX.get(c, {})
        if 'title' in fx: TL['title'].update(t0=g(c, fx['title'][0]), t1=g(c, fx['title'][1]))
        for s in fx.get('sparkle', []): TL['sparkles'].append({**s, 't': g(c, s['t'])})
        for h in fx.get('hearts', []): TL['hearts'].append({**h, 't': g(c, h['t'])})
        if 'glint' in fx: G = dict(fx['glint']); G['t0'] = g(c, G['t0']); G['t1'] = g(c, G['t1']); TL['glint'] = G
        if 'arrow' in fx: TL['arrow'] = dict(t0=g(c, fx['arrow'][0]), t1=g(c, fx['arrow'][1]), y=fx['arrow'][2])
        for n, tt, v in fx.get('sfx', []): sfx.append((n, g(c, tt), v))
        for tt in fx.get('kiss_pop', []): sfx.append(('pop', g(c, tt), 0.3))
        # الكابشن: مجموعات بين علامات "|"
        cur = []
        for w, s, e in WORDS.get(c, []) + [['|', 0, 0]]:
            if w == '|':
                if cur:
                    TL['captions'].append(dict(t0=cur[0]['s'], t1=cur[-1]['e'], words=cur))
                cur = []; continue
            if s < SEG[c]['a'] or s > SEG[c]['b']: continue
            cur.append(dict(w=w, s=g(c, s), e=g(c, min(e, SEG[c]['b']))))
    # الكابشن ما يطلع وقت العنوان
    TL['captions'] = [p for p in TL['captions'] if not (p['t1'] <= TL['title']['t1'] + 0.05)]
    sfx.append(('whoosh', end_t0 - 0.1, 0.4)); sfx.append(('ding', end_t0 + 0.5, 0.35))
    json.dump(TL, open(os.path.join(WORK, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)
    print('order', ORDER, 'duration %.2f' % dur)

    # ---- الصوت (موسيقى ومؤثرات) ----
    adir = os.path.join(HERE, 'audio')
    if not os.path.exists(os.path.join(adir, 'music.wav')):
        os.makedirs(adir, exist_ok=True); run(['python3', os.path.join(HERE, 'gen_audio.py'), adir, '60'])

    # ---- طبقة النصوص ----
    fdir = os.path.join(WORK, 'frames')
    if '--preview' not in sys.argv or not os.path.isdir(fdir):
        shutil.rmtree(fdir, ignore_errors=True)
        run(['node', os.path.join(HERE, 'render.js'), os.path.join(WORK, 'timeline.json'), fdir, '4'])

    # ---- ffmpeg ----
    inputs, fc = [], []
    for i, c in enumerate(ORDER):
        inputs += ['-i', os.path.join(CLIPS, c + '.mp4')]
        S = SEG[c]; z = zexpr(S['zoom'])
        fc.append(f"[{i}:v]trim={S['a']}:{S['b']},setpts=PTS-STARTPTS,fps={FPS},"
                  f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.55:5:5:0,"
                  f"scale=w='2*trunc(540*({z}))':h='2*trunc(960*({z}))':eval=frame:flags=bicubic,"
                  f"crop=1080:1920:(iw-1080)/2:(ih-1920)*{FY},setsar=1,format=yuv420p[v{i}]")
        fc.append(f"[{i}:a]atrim={S['a']}:{S['b']},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[a{i}]")
    last_v, last_a = 'v0', 'a0'
    for i, c in enumerate(ORDER[1:], 1):
        fc.append(f"[{last_v}][v{i}]xfade=transition=hblur:duration={XF}:offset={off[c]:.3f}[x{i}]")
        fc.append(f"[{last_a}][a{i}]acrossfade=d={XF}:c1=qsin:c2=qsin[y{i}]")
        last_v, last_a = f'x{i}', f'y{i}'
    n = len(ORDER)
    fc.append(f"[{last_v}]tpad=stop_mode=clone:stop_duration={END_HOLD+1},trim=0:{dur:.3f},"
              f"eq=saturation=1.04:contrast=1.02,vignette=angle=0.42,noise=alls=2:allf=t,format=yuv420p[base]")
    inputs += ['-framerate', str(FPS), '-i', os.path.join(fdir, 'o_%05d.png')]
    fc.append(f"[base][{n}:v]overlay=0:0:format=auto:shortest=1,format=yuv420p[vout]")
    # الصوت: تنظيف الصوت + موسيقى مع ducking + مؤثرات
    fc.append(f"[{last_a}]highpass=f=80,acompressor=threshold=0.12:ratio=2.5:attack=8:release=120,apad,atrim=0:{dur:.3f},asplit=2[voice][side]")
    inputs += ['-i', os.path.join(adir, 'music.wav')]
    mi = n + 1
    fc.append(f"[{mi}:a]atrim=0:{dur:.3f},volume=0.30,afade=t=in:d=0.6,afade=t=out:st={dur-1.2:.3f}:d=1.2[mus]")
    fc.append("[mus][side]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=450:makeup=1[duck]")
    mix = ['[voice]', '[duck]']
    k = mi + 1
    for j, (name, tt, vol) in enumerate(sfx):
        inputs += ['-i', os.path.join(adir, name + '.wav')]
        ms = max(0, int(tt * 1000))
        fc.append(f"[{k}:a]volume={vol},adelay={ms}|{ms}[s{j}]"); mix.append(f'[s{j}]'); k += 1
    fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[aout]")
    out = os.path.join(OUT, 'mama-kookha-intro.mp4')
    run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-maxrate', '6M', '-bufsize', '12M', '-tune', 'film', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS),
         '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{dur:.3f}', out])
    # بوستر + كونتاكت شيت
    run(['ffmpeg', '-y', '-v', 'error', '-ss', f"{TL['title']['t0']+1.3:.2f}", '-i', out, '-frames:v', '1', '-q:v', '2', os.path.join(OUT, 'poster.jpg')])
    step = dur / 16
    run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-vf', f"fps=1/{step:.3f},scale=270:480,tile=8x2:padding=6:color=white", '-frames:v', '1', '-q:v', '3', os.path.join(OUT, 'contact-sheet.jpg')])
    print('done', out)

if __name__ == '__main__':
    main()
