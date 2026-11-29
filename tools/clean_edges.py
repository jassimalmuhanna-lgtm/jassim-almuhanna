#!/usr/bin/env python3
"""تنظيف حواف صورة مفرّغة (PNG شفاف): يشيل لون الخلفية (مثل الخشب) من الحافة،
يآكل الحافة ١-٢ بكسل، وينعّم الشفافية.

الاستخدام:
  python3 tools/clean_edges.py in.png out.png [--erode 2] [--feather 1.0] [--band 6] [--keep-largest]
  python3 tools/clean_edges.py in_folder/ out_folder/        (يشتغل على كل PNG في المجلد)

يحتاج numpy و Pillow بس. خيار --keep-largest يحتاج scipy (موجود في ~/.cache/rembg-venv).
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageFilter


def _box1d(arr, r, axis):
    """تمويه صندوقي سريع على محور واحد (بالـ cumsum) مع تكرار الطرف."""
    if r < 1:
        return arr
    pad = [(0, 0)] * arr.ndim
    pad[axis] = (r + 1, r)
    p = np.pad(arr, pad, mode="edge")
    c = np.cumsum(p, axis=axis, dtype=np.float64)
    n = arr.shape[axis]
    hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=axis)
    lo = np.take(c, np.arange(0, n), axis=axis)
    return ((hi - lo) / (2 * r + 1)).astype(np.float32)


def _blur(arr, sigma):
    """تمويه شبه Gaussian (٣ مرات تمويه صندوقي) لقناة float، بـ numpy بس."""
    arr = arr.astype(np.float32)
    if sigma <= 0:
        return arr
    r = max(1, int(round((np.sqrt(4 * sigma * sigma + 1) - 1) / 2)))
    if sigma < 0.8:
        r = 1
    for _ in range(3):
        arr = _box1d(_box1d(arr, r, 0), r, 1)
    return arr


def _min(arr, size):
    if size <= 1:
        return arr
    im = Image.fromarray(arr.astype(np.float32), mode="F")
    return np.asarray(im.filter(ImageFilter.MinFilter(size)), dtype=np.float32)


def _keep_largest(alpha, min_ratio=0.15):
    """يخلي أكبر قطعة (وأي قطعة حجمها ١٥٪ منها أو أكثر) ويشيل الجزر الصغيرة."""
    try:
        from scipy import ndimage
    except ImportError:
        print("تنبيه: scipy مو موجود، تخطيت --keep-largest", file=sys.stderr)
        return alpha
    lab, n = ndimage.label(alpha > 0.5)
    if n <= 1:
        return alpha
    sizes = ndimage.sum(np.ones_like(alpha), lab, range(1, n + 1))
    keep_ids = [i + 1 for i, s in enumerate(sizes) if s >= sizes.max() * min_ratio]
    keep = np.isin(lab, keep_ids)
    # نوسع القناع شوي عشان ما نقص الحواف الناعمة
    keep = ndimage.binary_dilation(keep, iterations=4)
    return alpha * keep


def clean(img, erode=2, feather=1.0, band=6, keep_largest=False):
    img = img.convert("RGBA")
    arr = np.asarray(img, dtype=np.float32) / 255.0
    rgb, a = arr[..., :3], arr[..., 3]

    # ١) نشيل الغبار: شفافية ضعيفة جداً = صفر
    a = np.where(a < 0.08, 0.0, a)
    if keep_largest:
        a = _keep_largest(a)

    # ٢) تآكل الحافة (erode)
    a_er = _min(a, 2 * erode + 1) if erode > 0 else a

    # ٣) تنعيم الشفافية: تمويه خفيف ثم شد بسيط عشان تبقى الحافة حادة ومو مغبشة
    if feather > 0:
        a_sm = _blur(a_er, feather)
        a_sm = np.clip((a_sm - 0.1) / 0.8, 0.0, 1.0)
        a_new = np.minimum(a_sm, _blur(a_er, feather * 0.5) + 0.02)  # ما نكبر القطعة
    else:
        a_new = a_er

    # ٤) إزالة لون الخلفية من الحافة (color decontamination):
    #    ناخذ لون القماش من الداخل (البكسلات الصلبة) ونسحبه للحافة.
    solid = _min((a > 0.97).astype(np.float32), 2 * (erode + 2) + 1)
    if solid.sum() < 10:
        solid = (a > 0.9).astype(np.float32)
    fill = np.zeros_like(rgb)
    have = np.zeros(a.shape, np.float32)
    for r in (2, 4, 8, 16, 32, 64):
        w = _blur(solid, r)
        for c in range(3):
            num = _blur(rgb[..., c] * solid, r)
            est = num / np.maximum(w, 1e-6)
            fill[..., c] = np.where((have == 0) & (w > 0.02), est, fill[..., c])
        have = np.where(w > 0.02, 1.0, have)
    fill = np.where(have[..., None] > 0, fill, rgb)

    # وزن الاستبدال: ١ عند الحافة الخارجية ويقل لين صفر داخل القطعة بمسافة band
    inner = solid.copy()
    dist_w = np.zeros(a.shape, np.float32)
    cur = inner
    for k in range(band):
        grown = 1.0 - _min(1.0 - cur, 3)  # توسيع بكسل
        ring = (grown > 0.5) & (cur <= 0.5)
        dist_w[ring] = (k + 1) / band
        cur = grown
    dist_w[cur <= 0.5] = 1.0  # أي شي أبعد = حافة بالكامل
    dist_w[inner > 0.5] = 0.0
    dist_w = np.clip(_blur(dist_w, 1.0), 0, 1)

    # نخلي الإضاءة الأصلية (الظلال والطيات) بس بلون القماش
    lum_src = rgb.mean(axis=2, keepdims=True)
    lum_fill = fill.mean(axis=2, keepdims=True)
    fill_shaded = np.clip(fill * (lum_src / np.maximum(lum_fill, 1e-4)), 0, 1)
    fill_mix = 0.5 * fill_shaded + 0.5 * fill
    w = dist_w[..., None]
    out_rgb = rgb * (1 - w) + fill_mix * w

    out = np.dstack([out_rgb, a_new])
    out = (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def main():
    p = argparse.ArgumentParser(description="تنظيف حواف الصور المفرغة")
    p.add_argument("inp")
    p.add_argument("out")
    p.add_argument("--erode", type=int, default=2, help="كم بكسل ناكل من الحافة (افتراضي ٢)")
    p.add_argument("--feather", type=float, default=1.0, help="قوة تنعيم الحافة (افتراضي ١)")
    p.add_argument("--band", type=int, default=6, help="عرض الحافة اللي ننظف لونها بالبكسل")
    p.add_argument("--keep-largest", action="store_true", help="يشيل القطع الصغيرة الطايرة")
    args = p.parse_args()

    if os.path.isdir(args.inp):
        os.makedirs(args.out, exist_ok=True)
        files = sorted(f for f in os.listdir(args.inp) if f.lower().endswith(".png"))
        pairs = [(os.path.join(args.inp, f), os.path.join(args.out, f)) for f in files]
    else:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        pairs = [(args.inp, args.out)]

    for src, dst in pairs:
        res = clean(Image.open(src), args.erode, args.feather, args.band, args.keep_largest)
        res.save(dst, optimize=True)
        print(f"تم: {dst}", file=sys.stderr)


if __name__ == "__main__":
    main()
