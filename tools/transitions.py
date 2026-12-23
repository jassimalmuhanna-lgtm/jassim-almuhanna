#!/usr/bin/env python3
"""يلصق كذا كليب ورا بعض بانتقالات جاهزة (ffmpeg بس، مجاني، بدون نت).

الانتقالات الخاصة: whip (سحبة سريعة مع بلر)، zoom (زوم داخل)، glitch (تشويش ألوان)،
lightleak (ومضة ضو برتقالي/خوخي)، flash (ومضة بيضا)، shape-circle، shape-diag، shape-slice، pixel.
وتقدر تحط أي اسم من xfade الأصلي (58 انتقال) مثل: fade wipeleft slideup circleopen radial hblur squeezeh.

أمثلة:
  python3 tools/transitions.py a.mp4 b.mp4 c.mp4 -o out.mp4 --type whip
  python3 tools/transitions.py a.mp4 b.mp4 c.mp4 -o out.mp4 --type whip,glitch --dur 0.4
  python3 tools/transitions.py a.mp4 b.mp4 -o out.mp4 --type lightleak --size 1080x1920 --leak "#FF7A1A"
  python3 tools/transitions.py a.mp4 b.mp4 -o out.mp4 --type whip --sfx   (يحط صوت whoosh وغيره أوتوماتيك على كل انتقال)
  python3 tools/transitions.py --demo مجلد/     (يطلع فيديو تجربة لكل انتقال)
"""
import argparse, json, os, subprocess, sys, tempfile

SPECIAL = {
    # الاسم: (انتقال xfade الأساسي، المؤثر اللي ينحط فوق نقطة الانتقال)
    "whip": ("slideleft", "whip"),
    "whip-up": ("slideup", "whipv"),
    "zoom": ("zoomin", None),
    "glitch": ("pixelize", "glitch"),
    "lightleak": ("fadewhite", "leak"),
    "flash": ("fadewhite", None),
    "shape-circle": ("circleopen", None),
    "shape-diag": ("diagtl", None),
    "shape-slice": ("hlslice", None),
    "pixel": ("pixelize", None),
}


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
                          "-of", "json", path], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    has_audio = any(s.get("codec_type") == "audio" for s in j.get("streams", []))
    return float(j["format"]["duration"]), has_audio


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


SFX_FOR = {"whip": "whoosh", "whip-up": "whoosh", "zoom": "whoosh-short", "glitch": "glitch",
           "lightleak": "sparkle", "flash": "impact", "pixel": "glitch"}


def build(clips, out, types, dur, size, fps, leak, sfx=False, sfx_vol=0.6):
    w, h = size
    info = [probe(c) for c in clips]
    inputs, fc = [], []
    for i, c in enumerate(clips):
        inputs += ["-i", c]
    n = len(clips)
    for i in range(n):
        fc.append(f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
                  f"fps={fps},format=yuv420p,setsar=1,settb=AVTB[v{i}]")
        if info[i][1]:
            fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
        else:
            fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{info[i][0]:.3f}[a{i}]")
    vprev, aprev, t, fx, hits = "v0", "a0", info[0][0], [], []
    for i in range(1, n):
        name = types[(i - 1) % len(types)]
        base, eff = SPECIAL.get(name, (name, None))
        off = max(t - dur, 0)
        fc.append(f"[{vprev}][v{i}]xfade=transition={base}:duration={dur}:offset={off:.3f}[x{i}]")
        fc.append(f"[{aprev}][a{i}]acrossfade=d={dur}[y{i}]")
        if eff:
            fx.append((eff, off, off + dur))
        hits.append((SFX_FOR.get(name, "swipe"), off))
        vprev, aprev = f"x{i}", f"y{i}"
        t = off + info[i][0]
    # المؤثرات فوق نقاط الانتقال
    chain = vprev
    for k, (eff, a, b) in enumerate(fx):
        en = f"enable='between(t,{a:.3f},{b:.3f})'"
        o = f"f{k}"
        if eff == "whip":
            fc.append(f"[{chain}]gblur=sigma=40:sigmaV=0.01:{en}[{o}]")
        elif eff == "whipv":
            fc.append(f"[{chain}]gblur=sigma=0.01:sigmaV=40:{en}[{o}]")
        elif eff == "glitch":
            fc.append(f"[{chain}]rgbashift=rh=-18:bh=18:gv=6:{en},noise=alls=40:allf=t:{en}[{o}]")
        elif eff == "leak":
            r, g, bb = hex_rgb(leak)
            mid = (a + b) / 2
            # بقعة ضو ناعمة تطلع وتختفي حول نص الانتقال
            # البقعة تنحسب بربع الدقة وتتكبر (أسرع بوايد، وهي أصلاً ناعمة) وطولها لين آخر الانتقال بس
            fc.append(f"color=c=0x{r:02x}{g:02x}{bb:02x}:s={w//4}x{h//4}:r={fps}:d={b:.3f},format=rgba,"
                      f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':"
                      f"a='255*max(0,1-hypot(X-W*0.8,Y-H*0.2)/(W*0.9))',scale={w}:{h},"
                      f"fade=t=in:st={a:.3f}:d={dur/2:.3f}:alpha=1,fade=t=out:st={mid:.3f}:d={dur/2:.3f}:alpha=1[lk{k}]")
            fc.append(f"[{chain}][lk{k}]overlay=eof_action=pass:{en}[{o}]")
        chain = o
    fc.append(f"[{chain}]format=yuv420p[vout]")
    if sfx and hits:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sfx_gen
        tmp = tempfile.mkdtemp()
        mix = [f"[{aprev}]"]
        for k, (snd, at) in enumerate(hits):
            wpath = os.path.join(tmp, f"s{k}.wav")
            if not os.path.exists(wpath):
                sfx_gen.save(sfx_gen.SOUNDS[snd](), wpath)
            inputs += ["-i", wpath]
            idx = n + k
            # الصوت يبدأ قبل نص الانتقال بشوي عشان الذروة تجي مع القطع
            ms = max(int((at + dur / 2 - 0.25) * 1000), 0)
            fc.append(f"[{idx}:a]volume={sfx_vol},adelay={ms}|{ms}[s{k}]")
            mix.append(f"[s{k}]")
        fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first[afin]")
        aprev = "afin"
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc),
           "-map", "[vout]", "-map", f"[{aprev}]", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("تم:", out)


def demo(folder, size, fps, leak):
    os.makedirs(folder, exist_ok=True)
    w, h = size
    tmp = tempfile.mkdtemp()
    cols = ["0x0A1633", "0xFF7A1A", "0x0F5C63"]
    clips = []
    for i, c in enumerate(cols):
        p = os.path.join(tmp, f"c{i}.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"testsrc2=s={w}x{h}:r={fps}:d=1.5",
                        "-f", "lavfi", "-i", f"color=c={c}:s={w}x{h}:d=1.5",
                        "-filter_complex", "[0][1]blend=all_mode=overlay", "-pix_fmt", "yuv420p", p], check=True)
        clips.append(p)
    for name in SPECIAL:
        build(clips, os.path.join(folder, f"{name}.mp4"), [name], 0.4, size, fps, leak)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("clips", nargs="*")
    p.add_argument("-o", "--out")
    p.add_argument("--type", default="whip", help="اسم وحد أو كذا بفاصلة، يتكرر بالدور")
    p.add_argument("--dur", type=float, default=0.4)
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--leak", default="#FF7A1A", help="لون ومضة الضو")
    p.add_argument("--sfx", action="store_true", help="يحط مؤثر صوتي على كل انتقال")
    p.add_argument("--sfx-vol", type=float, default=0.6)
    p.add_argument("--demo")
    a = p.parse_args()
    size = tuple(int(x) for x in a.size.lower().split("x"))
    if a.demo:
        return demo(a.demo, size, a.fps, a.leak)
    if len(a.clips) < 2 or not a.out:
        p.error("لازم كليبين على الأقل و -o")
    build(a.clips, a.out, a.type.split(","), a.dur, size, a.fps, a.leak, a.sfx, a.sfx_vol)


if __name__ == "__main__":
    main()
