# Zack-style eyes: enlarge the iris in the MPFB eye texture (radial remap), warm the colour, clean the sclera.
#   python big_iris.py <src.png> <out.png> [scale=1.35] [sat=0.85]
import sys, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
K = float(sys.argv[3]) if len(sys.argv) > 3 else 1.35
SAT = float(sys.argv[4]) if len(sys.argv) > 4 else 0.85
BR = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float32) / 255
H, W = im.shape[:2]
lum = im[..., :3].mean(-1)
res = im.copy()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
for (cx0, cy0) in ((0.70 * W, 0.29 * H), (0.29 * W, 0.70 * H)):
    win = (np.abs(xx - cx0) < 0.12 * W) & (np.abs(yy - cy0) < 0.12 * H)
    dark = win & (lum < np.percentile(lum[win], 30))
    cx, cy = xx[dark].mean(), yy[dark].mean()
    r = np.hypot(xx - cx, yy - cy)
    ring = win & (lum < 0.45)
    R = np.percentile(np.hypot(xx[ring] - cx, yy[ring] - cy), 95)
    R2, R3 = R * K, R * K + 0.25 * R
    s = np.where(r < R2, r / K, np.where(r < R3, R + (r - R2) * (R3 - R) / (R3 - R2), r))   # continuous radial remap
    sx = np.clip(cx + (xx - cx) * np.where(r > 0, s / np.maximum(r, 1e-6), 1), 0, W - 1).astype(int)
    sy = np.clip(cy + (yy - cy) * np.where(r > 0, s / np.maximum(r, 1e-6), 1), 0, H - 1).astype(int)
    m = r < R3 + 2
    res[m] = im[sy[m], sx[m]]
    # iris colour: less red, a bit more saturated-brown; limbal ring darker
    iris = r < R2
    c = res[..., :3]
    g = c[iris].mean(-1, keepdims=True)
    c[iris] = g + (c[iris] - g) * SAT
    c[iris] *= np.array([0.92, 1.0, 1.05]) * BR
    limb = (r > R2 * 0.88) & (r < R2 * 1.04)
    c[limb] *= 0.55
    res[..., :3] = c
    # sclera: slightly whiter & less grey (but not paper white)
    w = (np.clip((R * 3.4 - r) / (R * 1.6), 0, 1) * np.clip((r - R2 * 1.04) / (R * 0.1), 0, 1))[..., None] * 0.22
    res[..., :3] = res[..., :3] * (1 - w) + np.array([0.93, 0.9, 0.87]) * w
    print("eye", int(cx), int(cy), "R", round(R, 1), "->", round(R2, 1))
Image.fromarray((np.clip(res, 0, 1) * 255).astype(np.uint8)).save(out)
