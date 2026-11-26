#!/usr/bin/env python3
"""VELOROSSI asset prep: white-bg keying, crops, procedural textures."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageOps
import os, sys

A = "/workspace/velorossi/assets"
OUT = "/workspace/velorossi/build/assets"
os.makedirs(OUT, exist_ok=True)

def key_white(img, strength=1.0, feather=1.5):
    """Soft white-key with spill suppression -> RGBA."""
    rgb = np.asarray(img.convert("RGB")).astype(np.float32) / 255.0
    mn = rgb.min(axis=2)
    mx = rgb.max(axis=2)
    sat = mx - mn
    lum = rgb.mean(axis=2)
    # alpha: opaque where dark or saturated; transparent where white & unsaturated
    alpha = np.clip((1.0 - lum) * 1.35 + sat * 2.2, 0, 1) * strength
    alpha = np.clip(alpha, 0, 1)
    # clean: remove tiny holes
    a8 = Image.fromarray((alpha * 255).astype(np.uint8))
    a8 = a8.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    a8 = a8.filter(ImageFilter.GaussianBlur(feather))
    alpha = np.asarray(a8).astype(np.float32) / 255.0
    # despill: reduce white halo by darkening near-edge semi pixels
    out = rgb.copy()
    halo = (lum > 0.75) & (alpha < 0.9) & (alpha > 0.05)
    out[halo] *= 0.55
    rgba = np.dstack([np.clip(out, 0, 1), alpha])
    return Image.fromarray((rgba * 255).astype(np.uint8), "RGBA")

def autocrop_alpha(img, pad=24):
    a = np.asarray(img)[:, :, 3]
    ys, xs = np.where(a > 8)
    if len(xs) == 0: return img
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    x0 = max(0, x0 - pad); y0 = max(0, y0 - pad)
    x1 = min(img.width, x1 + pad); y1 = min(img.height, y1 + pad)
    return img.crop((x0, y0, x1, y1))

cut_map = {
    "Z7bstCMF-shot_02_three_quarter_angle.jpg": "cut_three_quarter.png",
    "dPrxyudH-shot_03_side_profile.jpg": "cut_side_profile.png",
    "FITP3cvs-shot_04_low_angle_hero.jpg": "cut_low_angle.png",
    "GJJAXt4R-shot_07_gold_cap_detail.jpg": "cut_cap_macro.png",
    "GnqE7yVd-shot_05_top_down.jpg": "cut_top_down.png",
    "RJGxSvT7-shot_11_cap_open_nozzle.jpg": "cut_open_nozzle.png",
    "a8vhNBhA-shot_08_premium_packaging.jpg": "cut_packaging.png",
}
for src, dst in cut_map.items():
    img = Image.open(os.path.join(A, src))
    c = key_white(img)
    c = autocrop_alpha(c)
    c.save(os.path.join(OUT, dst))
    print(dst, c.size)

# ---------- procedural textures ----------

def velvet(w, h, base=(8, 34, 20), sheen=(30, 90, 55), seed=7):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w]
    # fine nap
    nap = rng.normal(0, 1, (h, w)).astype(np.float32)
    nap = np.asarray(Image.fromarray(((nap - nap.min()) / (np.ptp(nap)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)).filter(ImageFilter.EMBOSS_EMBOSS if False else ImageFilter.EMBOSS).convert("L"), dtype=np.float32) / 255.0
    # large soft folds via low-freq noise
    low = rng.normal(0, 1, (h // 24 + 1, w // 24 + 1)).astype(np.float32)
    low = np.asarray(Image.fromarray(((low - low.min()) / np.ptp(low) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18)), dtype=np.float32) / 255.0
    low = (low - 0.5) * 2
    grad = np.clip(0.55 + 0.45 * np.cos((x / w - 0.35) * 2.2) * 0.5 + low * 0.9, 0, 1.4)
    img = np.zeros((h, w, 3), np.float32)
    for i in range(3):
        img[:, :, i] = base[i] + (sheen[i] - base[i]) * grad * 0.55
    img += (nap - 0.5)[..., None] * 26
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

def amber_resin(w, h, seed=3):
    rng = np.random.default_rng(seed)
    low = rng.normal(0, 1, (h // 14 + 1, w // 14 + 1)).astype(np.float32)
    low = np.asarray(Image.fromarray(((low - low.min()) / np.ptp(low) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10)), dtype=np.float32) / 255.0
    mid = rng.normal(0, 1, (h // 4 + 1, w // 4 + 1)).astype(np.float32)
    mid = np.asarray(Image.fromarray(((mid - mid.min()) / np.ptp(mid) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(4)), dtype=np.float32) / 255.0
    y, x = np.mgrid[0:h, 0:w]
    glow = np.exp(-(((x - w * 0.42) / (w * 0.55)) ** 2 + ((y - h * 0.45) / (h * 0.55)) ** 2))
    t = np.clip(low * 0.65 + mid * 0.35, 0, 1)
    r = 40 + 215 * np.clip(t * 1.1 + glow * 0.55, 0, 1)
    g = 12 + 130 * np.clip(t * 0.9 + glow * 0.42, 0, 1)
    b = 4 + 30 * np.clip(t * 0.5 + glow * 0.2, 0, 1)
    img = np.dstack([r, g, b])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))

def smoke_sprite(size=512, seed=11):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (size // 8, size // 8)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n - n.min()) / np.ptp(n) * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14)), dtype=np.float32) / 255.0
    y, x = np.mgrid[0:size, 0:size]
    d = np.sqrt((x - size / 2) ** 2 + (y - size / 2) ** 2) / (size / 2)
    alpha = np.clip(n * 1.6 - 0.35, 0, 1) * np.clip(1 - d, 0, 1) ** 1.2
    rgba = np.zeros((size, size, 4), np.float32)
    rgba[..., 0:3] = 225
    rgba[..., 3] = alpha * 255
    return Image.fromarray(rgba.astype(np.uint8), "RGBA")

def gold_bokeh(w, h, n=90, seed=5):
    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    for _ in range(n):
        r = int(rng.uniform(3, 26) * (w / 1080))
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        a = int(rng.uniform(20, 120))
        col = (int(rng.uniform(200, 255)), int(rng.uniform(160, 210)), int(rng.uniform(60, 110)), a)
        dr.ellipse([x - r, y - r, x + r, y + r], fill=col)
    return img.filter(ImageFilter.GaussianBlur(max(1, w // 540)))

W, H = 1080, 1920  # texture working size
velvet(W, H).save(os.path.join(OUT, "tex_velvet.jpg"), quality=92)
velvet(W, H, base=(6, 26, 34), sheen=(20, 70, 88), seed=12).save(os.path.join(OUT, "tex_velvet_teal.jpg"), quality=92)
amber_resin(W, H).save(os.path.join(OUT, "tex_amber.jpg"), quality=92)
smoke_sprite().save(os.path.join(OUT, "smoke.png"))
gold_bokeh(W, H).save(os.path.join(OUT, "bokeh.png"))
print("textures done")
