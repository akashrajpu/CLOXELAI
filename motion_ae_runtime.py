"""
motion_ae_runtime.py - Pro After Effects Documentary Runtime Engine
====================================================================
High-precision, ultra-low-RAM (<75MB via FFmpeg rawvideo pipe) rendering runtime
imported and driven by Gemini-generated Python documentary scripts.

Visual grammar modeled directly on real After Effects documentary workflows
(Vane Motion, MotionVFXLab, Nitish Rajput, Videotrix, Vox, Johnny Harris):
  - Multi-layer depth: textured background + grain/grid + giant 3D text behind
    cutout + spring-animated BG-removed cutouts / tilted polaroid & archival
    photos / real b-roll video windows + highlighter marker sweeps + curved
    callout arrows + timeline year slams + glassmorphism data badges + synced SFX.
"""

import os
import sys
import gc
import math
import time
import random
import subprocess
import hashlib
from typing import Dict, Any, List, Tuple, Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.Resampling.LANCZOS

FPS_DEFAULT = 24


def release_memory():
    gc.collect()
    try:
        import ctypes
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# 1. EASING & SPRING PHYSICS (After Effects Motion Curves)
# ---------------------------------------------------------------------------

def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_in_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def ease_in_out_quint(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 16.0 * (x ** 5) if x < 0.5 else 1.0 - ((-2.0 * x + 2.0) ** 5) / 2.0


def spring_overshoot(t: float, settle_time: float = 0.52, damping: float = 6.2, freq: float = 11.5) -> float:
    if t <= 0:
        return 0.0
    if t >= settle_time * 1.6:
        return 1.0
    u = t / max(0.08, settle_time)
    val = 1.0 - math.exp(-damping * u) * math.cos(freq * u)
    return max(0.0, min(1.16, val))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


# ---------------------------------------------------------------------------
# 2. COLOR GRADING FILTERS (Fast 256-entry LUTs)
# ---------------------------------------------------------------------------

def _build_luts():
    x = np.arange(256, dtype=np.float32)

    # S-curve contrast helper
    def scurve(v, strength=1.14, mid=124.0):
        return np.clip((v - mid) * strength + mid, 0, 255)

    # 1. teal_orange: shadows cool cyan-teal, highlights warm amber
    t_norm = x / 255.0
    r_to = np.clip(scurve(x * (0.94 + 0.16 * t_norm), 1.15), 0, 255).astype(np.uint8)
    g_to = np.clip(scurve(x * (0.98 + 0.03 * np.sin(t_norm * math.pi)), 1.10), 0, 255).astype(np.uint8)
    b_to = np.clip(scurve(x * (1.14 - 0.22 * t_norm), 1.12), 0, 255).astype(np.uint8)

    # 2. warm_epic: golden highlights, deep rich shadows
    r_we = np.clip(scurve(x * 1.10 + 4, 1.16), 0, 255).astype(np.uint8)
    g_we = np.clip(scurve(x * 1.02, 1.12), 0, 255).astype(np.uint8)
    b_we = np.clip(scurve(x * 0.88 - 2, 1.12), 0, 255).astype(np.uint8)

    # 3. vintage_sepia: archival faded sepia look
    r_vs = np.clip(x * 0.96 + 22, 0, 255).astype(np.uint8)
    g_vs = np.clip(x * 0.86 + 15, 0, 255).astype(np.uint8)
    b_vs = np.clip(x * 0.70 + 10, 0, 255).astype(np.uint8)

    # 4. dramatic_noir: high contrast cool slate
    r_dn = np.clip(scurve(x * 0.92, 1.24, 118.0), 0, 255).astype(np.uint8)
    g_dn = np.clip(scurve(x * 0.97, 1.22, 118.0), 0, 255).astype(np.uint8)
    b_dn = np.clip(scurve(x * 1.08, 1.22, 118.0), 0, 255).astype(np.uint8)

    # 5. clean_editorial: subtle crisp boost
    r_ce = np.clip(scurve(x * 1.03, 1.08), 0, 255).astype(np.uint8)
    g_ce = np.clip(scurve(x * 1.02, 1.08), 0, 255).astype(np.uint8)
    b_ce = np.clip(scurve(x * 1.04, 1.08), 0, 255).astype(np.uint8)

    # 6. blender_crimson_noir: Dhruv Rathee crisis studio red + deep charcoal shadows
    r_bc = np.clip(scurve(x * (1.16 + 0.08 * t_norm) + 8, 1.22, 120.0), 0, 255).astype(np.uint8)
    g_bc = np.clip(scurve(x * 0.84, 1.18, 122.0), 0, 255).astype(np.uint8)
    b_bc = np.clip(scurve(x * 0.88, 1.18, 122.0), 0, 255).astype(np.uint8)

    # 7. magenta_tech_depth: Deep violet/indigo futuristic tech documentary grade
    r_mt = np.clip(scurve(x * (1.06 + 0.08 * t_norm), 1.16), 0, 255).astype(np.uint8)
    g_mt = np.clip(scurve(x * 0.88, 1.12), 0, 255).astype(np.uint8)
    b_mt = np.clip(scurve(x * 1.18 + 6, 1.16), 0, 255).astype(np.uint8)

    # 8. blender_studio_teal: Crisp midnight-teal Blender key-light + shadow depth
    r_st = np.clip(scurve(x * 0.90, 1.16, 120.0), 0, 255).astype(np.uint8)
    g_st = np.clip(scurve(x * (1.05 + 0.04 * t_norm), 1.14, 120.0), 0, 255).astype(np.uint8)
    b_st = np.clip(scurve(x * (1.16 + 0.05 * t_norm) + 4, 1.14, 120.0), 0, 255).astype(np.uint8)

    # 9. tactical_teal_amber: Olive-slate map shadows + glowing amber peaks
    r_ta = np.clip(scurve(x * (0.98 + 0.14 * t_norm), 1.18), 0, 255).astype(np.uint8)
    g_ta = np.clip(scurve(x * (1.02 + 0.05 * t_norm), 1.14), 0, 255).astype(np.uint8)
    b_ta = np.clip(scurve(x * (1.06 - 0.18 * t_norm), 1.14), 0, 255).astype(np.uint8)

    # 10. warm_archival_dof: Crisp aged parchment contrast for dossier documents
    r_wa = np.clip(scurve(x * 1.01 + 14, 1.12), 0, 255).astype(np.uint8)
    g_wa = np.clip(scurve(x * 0.94 + 9, 1.12), 0, 255).astype(np.uint8)
    b_wa = np.clip(scurve(x * 0.80 + 4, 1.10), 0, 255).astype(np.uint8)

    return {
        "teal_orange": (r_to, g_to, b_to),
        "warm_epic": (r_we, g_we, b_we),
        "vintage_sepia": (r_vs, g_vs, b_vs),
        "dramatic_noir": (r_dn, g_dn, b_dn),
        "clean_editorial": (r_ce, g_ce, b_ce),
        "blender_crimson_noir": (r_bc, g_bc, b_bc),
        "magenta_tech_depth": (r_mt, g_mt, b_mt),
        "blender_studio_teal": (r_st, g_st, b_st),
        "tactical_teal_amber": (r_ta, g_ta, b_ta),
        "warm_archival_dof": (r_wa, g_wa, b_wa),
    }


_FILTER_LUTS = _build_luts()


def apply_color_filter(rgb_arr: np.ndarray, filter_name: str = "clean_editorial") -> np.ndarray:
    if not filter_name or filter_name == "none":
        return rgb_arr
    if filter_name in ("vintage_sepia", "warm_archival_dof"):
        # Desaturate partially first for archival documentary look
        mix = 0.55 if filter_name == "vintage_sepia" else 0.35
        gray = (0.299 * rgb_arr[:, :, 0] + 0.587 * rgb_arr[:, :, 1] + 0.114 * rgb_arr[:, :, 2]).astype(np.float32)
        blended = ((1.0 - mix) * rgb_arr.astype(np.float32) + mix * gray[:, :, None]).astype(np.uint8)
        lut = _FILTER_LUTS[filter_name]
        out = np.empty_like(blended)
        out[:, :, 0] = lut[0][blended[:, :, 0]]
        out[:, :, 1] = lut[1][blended[:, :, 1]]
        out[:, :, 2] = lut[2][blended[:, :, 2]]
        return out
    lut = _FILTER_LUTS.get(filter_name, _FILTER_LUTS["clean_editorial"])
    out = np.empty_like(rgb_arr)
    out[:, :, 0] = lut[0][rgb_arr[:, :, 0]]
    out[:, :, 1] = lut[1][rgb_arr[:, :, 1]]
    out[:, :, 2] = lut[2][rgb_arr[:, :, 2]]
    return out


# ---------------------------------------------------------------------------
# 3. FONT RESOLVER (Supports English Bold/Serif + Devanagari Hindi)
# ---------------------------------------------------------------------------

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.ImageFont] = {}


def load_font(size: int = 36, style: str = "bold", is_hindi: bool = False, custom_font_path: Optional[str] = None) -> ImageFont.ImageFont:
    size = max(12, int(size))
    key = (f"{style}_{is_hindi}_{custom_font_path or ''}", size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    candidates = []
    if is_hindi:
        if custom_font_path and os.path.exists(custom_font_path) and "ams " not in custom_font_path.lower():
            candidates.append(custom_font_path)
        candidates.extend([
            "./fonts/NotoSansDevanagari-Bold.ttf",
            "./fonts/NotoSansDevanagari-Regular.ttf",
            "./fonts/Mukta-Bold.ttf",
            "./fonts/TiroDevanagariHindi-Regular.ttf",
            "/System/Library/Fonts/Supplemental/ITFDevanagari.ttc",
            "/System/Library/Fonts/Supplemental/DevanagariMT.ttc",
            "/System/Library/Fonts/Supplemental/Devanagari Sangam MN.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
        ])
    elif style == "condensed":
        candidates.extend([
            "/System/Library/Fonts/Supplemental/Impact.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "./fonts/Mukta-Bold.ttf",
            "./fonts/Arial.ttf",
        ])
    elif style == "serif":
        candidates.extend([
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "./fonts/Arial.ttf",
        ])
    elif style == "mono":
        candidates.extend([
            "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "./fonts/Arial.ttf",
        ])
    else:
        if custom_font_path and os.path.exists(custom_font_path):
            candidates.append(custom_font_path)
        candidates.extend([
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "./fonts/Arial.ttf",
        ])

    for p in candidates:
        if p and os.path.exists(p):
            try:
                f = ImageFont.truetype(p, size=size)
                _FONT_CACHE[key] = f
                return f
            except Exception:
                continue

    f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def has_devanagari(text: str) -> bool:
    return any("\u0900" <= ch <= "\u097f" for ch in (text or ""))


# ---------------------------------------------------------------------------
# 4. STUDIO / DOCUMENTARY BACKGROUND BASES (Cached Per Scene)
# ---------------------------------------------------------------------------

def create_bg_canvas(w: int, h: int, bg_style: str = "dark_cosmic", accent: Tuple[int, int, int] = (70, 190, 255)) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.5, h * 0.44
    dist = np.sqrt(((xx - cx) / max(1.0, w * 0.55)) ** 2 + ((yy - cy) / max(1.0, h * 0.55)) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 1.7

    rng = np.random.default_rng(42)
    grain = rng.normal(0.0, 4.2, size=(h, w, 1)).astype(np.float32)

    if bg_style == "parchment_paper":
        base = np.zeros((h, w, 3), dtype=np.float32)
        base[:, :, 0] = 243 - 22 * dist
        base[:, :, 1] = 236 - 24 * dist
        base[:, :, 2] = 221 - 28 * dist
        base = np.clip(base + grain * 1.4, 0, 255).astype(np.uint8)
        img = Image.fromarray(base, "RGB").convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        step = max(48, w // 16)
        for gx in range(0, w, step):
            d.line((gx, 0, gx, h), fill=(175, 165, 148, 55), width=1)
        for gy in range(0, h, step):
            d.line((0, gy, w, gy), fill=(175, 165, 148, 55), width=1)
        return img

    if bg_style == "vintage_newspaper":
        base = np.zeros((h, w, 3), dtype=np.float32)
        base[:, :, 0] = 232 - 26 * dist
        base[:, :, 1] = 225 - 28 * dist
        base[:, :, 2] = 208 - 30 * dist
        base = np.clip(base + grain * 1.8, 0, 255).astype(np.uint8)
        img = Image.fromarray(base, "RGB").convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle((int(w * 0.05), int(h * 0.06), int(w * 0.95), int(h * 0.94)), outline=(75, 68, 58, 120), width=2)
        d.line((int(w * 0.05), int(h * 0.13), int(w * 0.95), int(h * 0.13)), fill=(50, 45, 38, 165), width=3)
        d.text((int(w * 0.07), int(h * 0.08)), "THE ARCHIVE CHRONICLE  •  INVESTIGATIVE REPORT", font=load_font(max(16, w // 38), "serif"), fill=(42, 38, 32, 180))
        # Subtle muted news columns
        col_w = int(w * 0.25)
        for col in range(3):
            x0 = int(w * 0.08 + col * w * 0.29)
            for row in range(18):
                ry = int(h * 0.18 + row * h * 0.036)
                d.rectangle((x0, ry, x0 + int(col_w * 0.9), ry + 4), fill=(130, 122, 110, 42))
        return img

    if bg_style == "editorial_red":
        base = np.zeros((h, w, 3), dtype=np.float32)
        base[:, :, 0] = 178 + 38 * glow
        base[:, :, 1] = 28 + 16 * glow
        base[:, :, 2] = 30 + 16 * glow
        base = np.clip(base + grain, 0, 255).astype(np.uint8)
        img = Image.fromarray(base, "RGB").convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        step = max(56, w // 14)
        for gx in range(0, w, step):
            d.line((gx, 0, gx, h), fill=(255, 255, 255, 26), width=1)
        for gy in range(0, h, step):
            d.line((0, gy, w, gy), fill=(255, 255, 255, 26), width=1)
        return img

    if bg_style == "museum_gallery":
        base = np.zeros((h, w, 3), dtype=np.float32)
        base[:, :, 0] = 24 + 54 * glow
        base[:, :, 1] = 20 + 42 * glow
        base[:, :, 2] = 18 + 30 * glow
        base = np.clip(base + grain, 0, 255).astype(np.uint8)
        return Image.fromarray(base, "RGB").convert("RGBA")

    if bg_style == "blender_city_fog":
        # Dhruv Rathee volumetric crimson/magenta studio fog + blurred cityscape skyline silhouettes
        base = np.zeros((h, w, 3), dtype=np.float32)
        base[:, :, 0] = 36 + 138 * (glow ** 1.25)
        base[:, :, 1] = 8 + 26 * (glow ** 1.4)
        base[:, :, 2] = 24 + 62 * (glow ** 1.35)
        base = np.clip(base + grain * 1.1, 0, 255).astype(np.uint8)
        sky = Image.fromarray(base, "RGB").convert("RGBA")
        sil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sil, "RGBA")
        rng_b = random.Random(101)
        x_cur = 0
        while x_cur < w:
            bw_b = rng_b.randint(max(24, w // 22), max(48, w // 10))
            bh_b = rng_b.randint(int(h * 0.20), int(h * 0.58))
            sd.rectangle((x_cur, h - bh_b, x_cur + bw_b + 4, h), fill=(18, 6, 14, 155))
            x_cur += int(bw_b * 0.85)
        sil = sil.filter(ImageFilter.GaussianBlur(max(4, w // 140)))
        sky.alpha_composite(sil)
        return sky

    if bg_style == "blender_cyber_stage":
        # Deep indigo/violet volumetric stage + holographic bokeh + subtle concentric rings
        base = np.zeros((h, w, 3), dtype=np.float32)
        base[:, :, 0] = 16 + 76 * (glow ** 1.3)
        base[:, :, 1] = 10 + 38 * (glow ** 1.3)
        base[:, :, 2] = 34 + 135 * (glow ** 1.2)
        base = np.clip(base + grain, 0, 255).astype(np.uint8)
        img = Image.fromarray(base, "RGB").convert("RGBA")
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov, "RGBA")
        step = max(64, w // 14)
        for gx in range(0, w, step):
            d.line((gx, 0, gx, h), fill=(140, 120, 255, 18), width=1)
        for gy in range(0, h, step):
            d.line((0, gy, w, gy), fill=(140, 120, 255, 18), width=1)
        rng_c = random.Random(202)
        for _ in range(14):
            rx, ry = rng_c.randint(0, w), rng_c.randint(0, h)
            rr = rng_c.randint(16, max(28, w // 16))
            d.ellipse((rx - rr, ry - rr, rx + rr, ry + rr), outline=(145, 210, 255, 28), width=2)
        ov = ov.filter(ImageFilter.GaussianBlur(3))
        img.alpha_composite(ov)
        return img

    if bg_style == "blender_dusk_spotlight":
        # Professor Of How warm tungsten key-light beam vs deep charcoal dusk shadow
        beam_d = np.sqrt(((xx - w * 0.34) / max(1.0, w * 0.45)) ** 2 + ((yy - h * 0.38) / max(1.0, h * 0.55)) ** 2)
        beam = np.clip(1.0 - beam_d, 0.0, 1.0) ** 1.6
        base = np.zeros((h, w, 3), dtype=np.float32)
        base[:, :, 0] = 14 + 112 * beam
        base[:, :, 1] = 14 + 78 * beam
        base[:, :, 2] = 18 + 38 * beam
        base = np.clip(base + grain * 1.2, 0, 255).astype(np.uint8)
        return Image.fromarray(base, "RGB").convert("RGBA")

    if bg_style == "tactical_map_stage":
        # Dark satellite/tactical slate + topographic contour curves + war-room crosshair grid
        base = np.zeros((h, w, 3), dtype=np.float32)
        base[:, :, 0] = 12 + 34 * glow
        base[:, :, 1] = 20 + 48 * glow
        base[:, :, 2] = 22 + 40 * glow
        base = np.clip(base + grain, 0, 255).astype(np.uint8)
        img = Image.fromarray(base, "RGB").convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        step = max(54, w // 16)
        for gx in range(0, w, step):
            d.line((gx, 0, gx, h), fill=(95, 165, 145, 22), width=1)
        for gy in range(0, h, step):
            d.line((0, gy, w, gy), fill=(95, 165, 145, 22), width=1)
        for rad in range(max(80, min(w, h) // 6), max(w, h), max(85, min(w, h) // 5)):
            d.ellipse((int(cx) - rad, int(cy) - rad, int(cx) + rad, int(cy) + rad), outline=(255, 178, 65, 26), width=1)
        return img

    if bg_style == "parchment_dossier":
        # Dhruv Rathee / Prof Of How investigative dossier cream paper + soft DOF blur perimeter
        base = np.zeros((h, w, 3), dtype=np.float32)
        base[:, :, 0] = 236 - 30 * dist
        base[:, :, 1] = 228 - 32 * dist
        base[:, :, 2] = 211 - 36 * dist
        base = np.clip(base + grain * 1.7, 0, 255).astype(np.uint8)
        img = Image.fromarray(base, "RGB").convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle((int(w * 0.04), int(h * 0.05), int(w * 0.96), int(h * 0.95)), outline=(82, 74, 64, 110), width=2)
        col_w = int(w * 0.25)
        for col in range(3):
            x0 = int(w * 0.08 + col * w * 0.29)
            for row in range(18):
                ry = int(h * 0.16 + row * h * 0.038)
                d.rectangle((x0, ry, x0 + int(col_w * 0.9), ry + 4), fill=(118, 110, 98, 40))
        return img

    if bg_style == "blender_studio_teal":
        # Crisp midnight-teal volumetric studio spotlight
        base = np.zeros((h, w, 3), dtype=np.float32)
        base[:, :, 0] = 10 + 42 * glow
        base[:, :, 1] = 24 + 92 * glow
        base[:, :, 2] = 34 + 124 * glow
        base = np.clip(base + grain, 0, 255).astype(np.uint8)
        return Image.fromarray(base, "RGB").convert("RGBA")

    # Default: dark_cosmic / ambient_mirror base
    base = np.zeros((h, w, 3), dtype=np.float32)
    base[:, :, 0] = 7 + (accent[0] * 0.18) * glow
    base[:, :, 1] = 11 + (accent[1] * 0.18) * glow
    base[:, :, 2] = 20 + (accent[2] * 0.22) * glow
    base = np.clip(base + grain, 0, 255).astype(np.uint8)
    img = Image.fromarray(base, "RGB").convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    step = max(60, w // 14)
    for gx in range(0, w, step):
        d.line((gx, 0, gx, h), fill=(150, 190, 235, 16), width=1)
    for gy in range(0, h, step):
        d.line((0, gy, w, gy), fill=(150, 190, 235, 16), width=1)
    return img


# ---------------------------------------------------------------------------
# 5. MEDIA HELPERS (Photos, Frames, Cutouts, Drop Shadows, Video Reader)
# ---------------------------------------------------------------------------

def fit_cover(pil_img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    iw, ih = pil_img.size
    if iw <= 0 or ih <= 0:
        return pil_img.resize((target_w, target_h))
    scale = max(target_w / iw, target_h / ih)
    nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
    resized = pil_img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = max(0, (nw - target_w) // 2)
    top = max(0, (nh - target_h) // 2)
    return resized.crop((left, top, left + target_w, top + target_h))


def create_shadow(rgba_img: Image.Image, offset: Tuple[int, int] = (10, 14), blur: int = 12, opacity: float = 0.55) -> Image.Image:
    alpha = rgba_img.split()[3]
    shadow_alpha = alpha.point(lambda p: int(p * opacity))
    pad = blur * 2
    sw, sh = rgba_img.width + pad * 2, rgba_img.height + pad * 2
    sh_img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    black_layer = Image.new("RGBA", rgba_img.size, (0, 0, 0, 255))
    black_layer.putalpha(shadow_alpha)
    sh_img.paste(black_layer, (pad + offset[0], pad + offset[1]))
    sh_img = sh_img.filter(ImageFilter.GaussianBlur(blur))
    sh_img.paste(rgba_img, (pad, pad), rgba_img)
    return sh_img


def frame_photo_card(photo: Image.Image, frame_style: str = "polaroid", max_w: int = 600, max_h: int = 440) -> Image.Image:
    pw, ph = photo.size
    scale = min(max_w / max(1, pw), max_h / max(1, ph))
    nw, nh = max(20, int(pw * scale)), max(20, int(ph * scale))
    pic = photo.convert("RGBA").resize((nw, nh), Image.Resampling.LANCZOS)

    if frame_style == "polaroid":
        pad_x = max(16, int(nw * 0.055))
        pad_top = pad_x
        pad_bot = max(44, int(nw * 0.14))
        card = Image.new("RGBA", (nw + pad_x * 2, nh + pad_top + pad_bot), (248, 245, 238, 255))
        card.paste(pic, (pad_x, pad_top))
        d = ImageDraw.Draw(card, "RGBA")
        d.rectangle((0, 0, card.width - 1, card.height - 1), outline=(195, 188, 175, 220), width=2)
        # Red/kraft masking tape on top center
        tw, th = max(56, int(nw * 0.22)), 20
        tx = (card.width - tw) // 2
        d.rectangle((tx, 2, tx + tw, 2 + th), fill=(215, 58, 48, 225))
        return create_shadow(card, offset=(8, 14), blur=12, opacity=0.52)

    if frame_style == "antique_gold":
        b = max(18, int(nw * 0.06))
        card = Image.new("RGBA", (nw + b * 2, nh + b * 2), (168, 132, 60, 255))
        d = ImageDraw.Draw(card, "RGBA")
        d.rectangle((3, 3, card.width - 4, card.height - 4), outline=(228, 194, 105, 255), width=4)
        d.rectangle((b - 4, b - 4, card.width - b + 3, card.height - b + 3), outline=(92, 68, 24, 255), width=3)
        card.paste(pic, (b, b))
        return create_shadow(card, offset=(10, 16), blur=14, opacity=0.60)

    if frame_style == "torn_paper":
        b = max(14, int(nw * 0.04))
        card = Image.new("RGBA", (nw + b * 2, nh + b * 2), (242, 236, 220, 255))
        card.paste(pic, (b, b))
        d = ImageDraw.Draw(card, "RGBA")
        d.rectangle((0, 0, card.width - 1, card.height - 1), outline=(165, 155, 135, 210), width=2)
        return create_shadow(card, offset=(6, 10), blur=9, opacity=0.45)

    # Default crisp borderless card with subtle white hairline
    d = ImageDraw.Draw(pic, "RGBA")
    d.rectangle((0, 0, nw - 1, nh - 1), outline=(255, 255, 255, 180), width=2)
    return create_shadow(pic, offset=(8, 12), blur=10, opacity=0.50)


class StreamingVideoDecoder:
    """Streams resized video frames directly from FFmpeg with minimal RAM."""

    def __init__(self, video_path: str, width: int, height: int, fps: int):
        self.width = width
        self.height = height
        self.frame_bytes = width * height * 3
        self.last_frame = None
        cmd = [
            "ffmpeg", "-y",
            "-stream_loop", "-1",
            "-i", video_path,
            "-vf", f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps={fps}",
            "-f", "rawvideo",
            "-pix_fmt", "rgb24",
            "-threads", "1",
            "pipe:1",
        ]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def read_frame(self) -> Optional[np.ndarray]:
        if not self.proc or not self.proc.stdout:
            return self.last_frame
        raw = self.proc.stdout.read(self.frame_bytes)
        if not raw or len(raw) < self.frame_bytes:
            return self.last_frame
        arr = np.frombuffer(raw, dtype=np.uint8).reshape((self.height, self.width, 3)).copy()
        self.last_frame = arr
        return arr

    def close(self):
        try:
            if self.proc:
                if self.proc.stdout:
                    self.proc.stdout.close()
                self.proc.terminate()
                self.proc.wait(timeout=2)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass


# ---------------------------------------------------------------------------
# 6. SIGNATURE AFTER EFFECTS OVERLAY PRIMITIVES
# ---------------------------------------------------------------------------

def draw_giant_bg_text(canvas: Image.Image, text: str, y_center: int, accent: Tuple[int, int, int], t: float, is_dark: bool = True):
    if not text or not str(text).strip():
        return
    w, h = canvas.size
    clean_t = str(text).strip().upper()[:18]
    # Scale slam settle in first 0.35s
    slam = spring_overshoot(t, settle_time=0.35)
    anim_scale = 0.85 + 0.15 * min(1.0, slam)
    is_hi = has_devanagari(clean_t)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Start with bold size and strictly shrink to fit actual measured bounding box inside 88% canvas width
    base_fs = int(min(h * 0.36, w * 0.24) * anim_scale)
    f_size = max(28, base_fs)
    fnt = load_font(f_size, "condensed", is_hindi=is_hi)
    bb = d.textbbox((0, 0), clean_t, font=fnt)
    tw, th = max(1, bb[2] - bb[0]), max(1, bb[3] - bb[1])
    max_allowed_w = int(w * 0.88)
    max_allowed_h = int(h * 0.45)
    if tw > max_allowed_w or th > max_allowed_h:
        ratio = min(max_allowed_w / float(tw), max_allowed_h / float(th))
        f_size = max(24, int(f_size * ratio * 0.96))
        fnt = load_font(f_size, "condensed", is_hindi=is_hi)

    alpha = int(52 * min(1.0, t / 0.22)) if is_dark else int(38 * min(1.0, t / 0.22))
    col = (*accent, alpha) if is_dark else (30, 30, 35, alpha)
    d.text((w // 2 + 4, y_center + 6), clean_t, font=fnt, fill=(0, 0, 0, int(alpha * 0.7)), anchor="mm")
    d.text((w // 2, y_center), clean_t, font=fnt, fill=col, anchor="mm")


def draw_highlighter_headline(canvas: Image.Image, headline: str, kicker: str, highlight_word: str, accent: Tuple[int, int, int], t: float, is_dark: bool = True):
    if not headline and not kicker:
        return
    w, h = canvas.size
    d = ImageDraw.Draw(canvas, "RGBA")
    reveal = ease_out_cubic(min(1.0, t / 0.45))

    pad_x = int(w * 0.055)
    top_y = int(h * 0.065)
    max_zone_w = int(w * 0.70)  # Reserve right side for year badge & right margin

    # Kicker pill at top
    if kicker:
        kf_size = max(15, int(min(w, h * 1.4) * 0.024))
        k_txt = str(kicker).upper()[:42]
        kf = load_font(kf_size, "bold", is_hindi=has_devanagari(k_txt))
        kb = d.textbbox((0, 0), k_txt, font=kf)
        if (kb[2] - kb[0] + 24) > max_zone_w:
            kf_size = max(12, int(kf_size * (max_zone_w / max(1, kb[2] - kb[0] + 24))))
            kf = load_font(kf_size, "bold", is_hindi=has_devanagari(k_txt))
            kb = d.textbbox((0, 0), k_txt, font=kf)
        kw = kb[2] - kb[0] + 24
        kh = kb[3] - kb[1] + 14
        kx = max(int(w * 0.03), int(pad_x - 30 * (1.0 - reveal)))
        kx = min(kx, w - kw - int(w * 0.03))
        bg_pill = (12, 18, 32, int(205 * reveal)) if is_dark else (28, 26, 24, int(225 * reveal))
        d.rounded_rectangle((kx, top_y, kx + kw, top_y + kh), radius=8, fill=bg_pill, outline=(*accent, int(220 * reveal)), width=2)
        d.text((kx + kw // 2, top_y + kh // 2), k_txt, font=kf, fill=(255, 255, 255, int(245 * reveal)), anchor="mm")

    # Headline + animated fluorescent highlighter sweep
    if headline:
        hf_size = max(22, int(min(w, h * 1.4) * 0.042))
        h_txt = str(headline).strip()[:44]
        hf = load_font(hf_size, "bold", is_hindi=has_devanagari(h_txt))
        hb0 = d.textbbox((0, 0), h_txt, font=hf)
        if (hb0[2] - hb0[0] + 28) > max_zone_w:
            hf_size = max(16, int(hf_size * (max_zone_w / max(1, hb0[2] - hb0[0] + 28))))
            hf = load_font(hf_size, "bold", is_hindi=has_devanagari(h_txt))
            hb0 = d.textbbox((0, 0), h_txt, font=hf)
        hw = hb0[2] - hb0[0]
        hy = top_y + int(h * 0.052)
        hx = max(int(w * 0.03), int(pad_x - 40 * (1.0 - reveal)))
        hx = min(hx, max(int(w * 0.03), w - hw - int(w * 0.04)))
        hb = d.textbbox((hx, hy), h_txt, font=hf)

        # Animated yellow/accent highlighter sweep under headline
        sweep = ease_out_cubic(max(0.0, min(1.0, (t - 0.18) / 0.55)))
        if sweep > 0.02:
            bar_w = int((hb[2] - hb[0] + 24) * sweep)
            bar_col = (255, 224, 30, 215) if not is_dark else (*accent, 130)
            d.rounded_rectangle((max(8, hb[0] - 10), hb[1], min(w - 8, hb[0] - 10 + bar_w), hb[3] + 8), radius=6, fill=bar_col)

        txt_fill = (22, 22, 24, int(255 * reveal)) if not is_dark else (255, 255, 255, int(255 * reveal))
        if is_dark:
            d.text((hx + 2, hy + 3), h_txt, font=hf, fill=(0, 0, 0, int(190 * reveal)))
        d.text((hx, hy), h_txt, font=hf, fill=txt_fill)


def draw_year_badge(canvas: Image.Image, year_badge: str, accent: Tuple[int, int, int], t: float):
    if not year_badge or not str(year_badge).strip():
        return
    w, h = canvas.size
    d = ImageDraw.Draw(canvas, "RGBA")
    pop = spring_overshoot(max(0.0, t - 0.12), settle_time=0.4)
    if pop <= 0.05:
        return
    label = str(year_badge).strip()[:16]
    f_size = max(20, int(min(w, h * 1.4) * 0.040 * min(1.05, pop)))
    fnt = load_font(f_size, "condensed")
    tb = d.textbbox((0, 0), label, font=fnt)
    if (tb[2] - tb[0] + 34) > int(w * 0.24):
        f_size = max(16, int(f_size * (int(w * 0.24) / max(1, tb[2] - tb[0] + 34))))
        fnt = load_font(f_size, "condensed")
        tb = d.textbbox((0, 0), label, font=fnt)
    bw, bh = (tb[2] - tb[0]) + 34, (tb[3] - tb[1]) + 20
    bx = max(int(w * 0.04), w - bw - int(w * 0.055))
    by = int(h * 0.065)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=10, fill=(10, 14, 24, 220), outline=(*accent, 245), width=3)
    d.text((bx + bw // 2, by + bh // 2), label, font=fnt, fill=(255, 255, 255, 255), anchor="mm")


def draw_callout_pointer(canvas: Image.Image, label: str, target_xy: Tuple[int, int], accent: Tuple[int, int, int], t: float, is_dark: bool = True):
    if not label or not str(label).strip():
        return
    w, h = canvas.size
    prog = ease_out_cubic(max(0.0, min(1.0, (t - 0.25) / 0.55)))
    if prog <= 0.05:
        return
    d = ImageDraw.Draw(canvas, "RGBA")
    tx, ty = target_xy
    # Draw pulsing focus ring around target point
    r = int(max(24, min(w, h) * 0.042) * (0.85 + 0.15 * math.sin(t * 4.0)))
    ring_col = (255, 224, 30, int(235 * prog)) if not is_dark else (*accent, int(235 * prog))
    d.ellipse((tx - r, ty - r, tx + r, ty + r), outline=ring_col, width=4)

    fnt = load_font(max(15, int(min(w, h * 1.4) * 0.024)), "bold")
    txt = str(label).strip().upper()[:22]
    tb = d.textbbox((0, 0), txt, font=fnt)
    pw, ph = (tb[2] - tb[0]) + 22, (tb[3] - tb[1]) + 14

    # Keep callout pill safely inside horizontal margins
    safe_lx = int(w * 0.18) if tx >= w * 0.5 else int(w * 0.78)
    bx = max(int(w * 0.045), min(w - pw - int(w * 0.045), safe_lx - pw // 2))
    lx = bx + pw // 2
    ly = max(int(h * 0.22), min(int(h * 0.70), ty - int(h * 0.12)))
    ctrl_x = (tx + lx) // 2
    ctrl_y = min(ty, ly) - int(h * 0.06)
    pts = []
    steps = max(2, int(24 * prog))
    for i in range(steps + 1):
        u = (i / 24.0)
        px = int((1 - u) ** 2 * tx + 2 * (1 - u) * u * ctrl_x + u * u * lx)
        py = int((1 - u) ** 2 * ty + 2 * (1 - u) * u * ctrl_y + u * u * ly)
        pts.append((px, py))
    if len(pts) >= 2:
        d.line(pts, fill=ring_col, width=3)
        ex, ey = pts[-1]
        d.ellipse((ex - 6, ey - 6, ex + 6, ey + 6), fill=ring_col)
    if prog > 0.7:
        by = max(int(h * 0.15), min(int(h * 0.72), ly - ph - 8))
        d.rounded_rectangle((bx, by, bx + pw, by + ph), radius=8, fill=(14, 18, 28, 225), outline=ring_col, width=2)
        d.text((bx + pw // 2, by + ph // 2), txt, font=fnt, fill=(255, 255, 255, 255), anchor="mm")


def draw_kinetic_subtitle(canvas: Image.Image, text: str, t: float, duration: float, font_path: Optional[str], font_color: str, font_size: int):
    if not text or not str(text).strip():
        return
    w, h = canvas.size
    words = str(text).strip().split()
    if not words:
        return

    chunk_size = 4 if w >= h else 3
    chunks = [words[i:i + chunk_size] for i in range(0, len(words), chunk_size)]
    progress = min(0.999, max(0.0, t / max(0.1, duration)))
    chunk_idx = min(len(chunks) - 1, int(progress * len(chunks)))
    chunk = chunks[chunk_idx]
    rel_t = (progress * len(chunks)) - chunk_idx
    active_idx = min(len(chunk) - 1, max(0, int(rel_t * len(chunk))))

    is_hi = has_devanagari(text)
    base_fs = max(24, min(int(h * 0.044), int(font_size * (0.20 if w < h else 0.18))))
    d = ImageDraw.Draw(canvas, "RGBA")

    color_map = {
        "yellow": (255, 225, 40, 255),
        "cyan": (56, 220, 255, 255),
        "green": (80, 245, 140, 255),
        "orange": (255, 155, 45, 255),
        "pink": (255, 105, 180, 255),
        "red": (255, 85, 85, 255),
    }
    hi_col = color_map.get(str(font_color).lower(), (255, 225, 40, 255))

    fnt = load_font(base_fs, "bold", is_hindi=is_hi, custom_font_path=font_path)
    word_boxes = []
    total_w = 0
    sp_w = max(8, base_fs // 3)
    for idx, wd in enumerate(chunk):
        bb = d.textbbox((0, 0), wd, font=fnt)
        ww = bb[2] - bb[0]
        wh = bb[3] - bb[1]
        word_boxes.append((wd, ww, wh, idx == active_idx))
        total_w += ww + sp_w
    total_w -= sp_w

    # Scale down if wider than 86% of canvas
    if total_w > w * 0.86:
        scale_f = (w * 0.86) / max(1, total_w)
        base_fs = max(18, int(base_fs * scale_f))
        fnt = load_font(base_fs, "bold", is_hindi=is_hi, custom_font_path=font_path)
        word_boxes = []
        total_w = 0
        sp_w = max(6, base_fs // 3)
        for idx, wd in enumerate(chunk):
            bb = d.textbbox((0, 0), wd, font=fnt)
            ww = bb[2] - bb[0]
            wh = bb[3] - bb[1]
            word_boxes.append((wd, ww, wh, idx == active_idx))
            total_w += ww + sp_w
        total_w -= sp_w

    cur_x = (w - total_w) // 2
    sub_y = int(h * 0.81)
    max_h = max([b[2] for b in word_boxes] + [base_fs])

    # Crisp semi-transparent pill behind caption for 100% legibility on any background
    d.rounded_rectangle(
        (cur_x - 18, sub_y - 10, cur_x + total_w + 18, sub_y + max_h + 14),
        radius=12,
        fill=(8, 10, 18, 165),
    )

    for wd, ww, wh, is_act in word_boxes:
        col = hi_col if is_act else (255, 255, 255, 255)
        d.text((cur_x + 2, sub_y + 3), wd, font=fnt, fill=(0, 0, 0, 235), stroke_width=2, stroke_fill=(0, 0, 0, 235))
        d.text((cur_x, sub_y), wd, font=fnt, fill=col, stroke_width=1, stroke_fill=(0, 0, 0, 220))
        cur_x += ww + sp_w


def apply_vignette_and_burn(arr: np.ndarray, t: float, duration: float, transition_out: str = "crossfade") -> np.ndarray:
    h, w, _ = arr.shape
    out = arr.astype(np.float32)

    # Subtle edge vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w * 0.5) / max(1.0, w * 0.5)
    ny = (yy - h * 0.5) / max(1.0, h * 0.5)
    rad = np.sqrt(nx * nx + ny * ny)
    vig = np.clip(1.0 - 0.34 * np.maximum(0.0, rad - 0.55), 0.55, 1.0)
    out *= vig[:, :, None]

    # Subtle film flash on entry (first 0.16s)
    if t < 0.16:
        flash = (1.0 - t / 0.16) * 32.0
        out += flash

    # Blender-grade optical transition-out in final 0.28s
    win_t = 0.28
    if duration - t < win_t:
        p = max(0.0, (duration - t) / win_t)
        p_out = 1.0 - p
        if transition_out == "light_burn":
            burn = p_out * 145.0
            out[:, :, 0] += burn * 1.15
            out[:, :, 1] += burn * 0.72
            out[:, :, 2] += burn * 0.25
        elif transition_out == "light_leak_anamorphic":
            xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
            flare = np.exp(-((xs - (1.0 - p_out)) ** 2) / 0.055) * p_out * 175.0
            out[:, :, 0] += flare * 1.20
            out[:, :, 1] += flare * 0.50
            out[:, :, 2] += flare * 0.22
        elif transition_out == "light_leak_cyan":
            xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
            flare = np.exp(-((xs - p_out) ** 2) / 0.055) * p_out * 165.0
            out[:, :, 0] += flare * 0.30
            out[:, :, 1] += flare * 0.95
            out[:, :, 2] += flare * 1.20
        elif transition_out == "motion_blur_whip":
            shift = max(3, int(w * 0.042 * (p_out ** 1.4)))
            out = (out + np.roll(out, shift, axis=1) + np.roll(out, -shift, axis=1)) / 3.0
            out *= (0.45 + 0.55 * p)
        elif transition_out == "radial_paper_wipe":
            iris = (rad < (p * 1.45 + 0.05)).astype(np.float32)
            out = out * iris[:, :, None] + np.array([236.0, 228.0, 211.0], dtype=np.float32) * (1.0 - iris[:, :, None]) * p_out
        elif transition_out == "cinema_dissolve_bloom":
            out = out * (0.35 + 0.65 * p) + p_out * 42.0
        else:
            out *= (0.28 + 0.72 * p)

    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# 7. SCENE CHOREOGRAPHY RENDERER (FFmpeg Rawvideo Pipe -> Zero RAM Bloat)
# ---------------------------------------------------------------------------

def _paste_rgba_centered(canvas: Image.Image, fg: Image.Image, cx: int, cy: int, scale: float = 1.0, angle_deg: float = 0.0):
    if fg is None or scale <= 0.02:
        return
    nw = max(4, int(fg.width * scale))
    nh = max(4, int(fg.height * scale))
    resized = fg.resize((nw, nh), Image.Resampling.BILINEAR)
    if abs(angle_deg) > 0.2:
        resized = resized.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    x = int(cx - resized.width / 2)
    y = int(cy - resized.height / 2)
    canvas.alpha_composite(resized, dest=(x, y))


def _compute_entrance_offset(entrance: str, t: float, w: int, h: int) -> Tuple[float, float, float, float]:
    """Returns (dx, dy, scale_mult, angle_deg) using damped spring physics."""
    s = spring_overshoot(t, settle_time=0.50)
    rem = 1.0 - s
    if entrance == "slide_left":
        return (-w * 0.75 * rem, 0.0, 1.0, -4.0 * rem)
    if entrance == "slide_right":
        return (w * 0.75 * rem, 0.0, 1.0, 4.0 * rem)
    if entrance == "pop_bottom":
        return (0.0, h * 0.65 * rem, 0.75 + 0.25 * s, 0.0)
    if entrance == "drop_top":
        return (0.0, -h * 0.65 * rem, 1.0, 2.5 * rem)
    if entrance == "diagonal_left":
        return (-w * 0.55 * rem, h * 0.45 * rem, 0.85 + 0.15 * s, -6.0 * rem)
    if entrance == "diagonal_right":
        return (w * 0.55 * rem, h * 0.45 * rem, 0.85 + 0.15 * s, 6.0 * rem)
    # scale_pop / default
    return (0.0, 0.0, max(0.05, s), 0.0)


def render_ae_scene_clip(
    scene_plan: Dict[str, Any],
    assets_by_id: Dict[str, Dict[str, Any]],
    output_mp4: str,
    target_size: Tuple[int, int],
    fps: int = FPS_DEFAULT,
    font_path: Optional[str] = None,
    font_color: str = "yellow",
    font_size: int = 200,
) -> str:
    w, h = target_size
    duration = max(2.0, float(scene_plan.get("duration", 4.5)))
    total_frames = max(12, int(round(duration * fps)))

    bg_style = scene_plan.get("bg_style", "dark_cosmic")
    filter_name = scene_plan.get("filter", "teal_orange")
    camera_motion = scene_plan.get("camera_motion", "dolly_push_in")
    zoom_range = scene_plan.get("zoom_range", (1.0, 1.12))
    if not isinstance(zoom_range, (list, tuple)) or len(zoom_range) != 2:
        zoom_range = (1.0, 1.12)
    z0, z1 = float(zoom_range[0]), float(zoom_range[1])

    bg_text = scene_plan.get("bg_text", "")
    headline = scene_plan.get("headline", "")
    kicker = scene_plan.get("kicker", "")
    highlight_word = scene_plan.get("highlight_word", "")
    year_badge = scene_plan.get("year_badge", "")
    callout_label = scene_plan.get("callout_label", "")
    entrance = scene_plan.get("entrance", "pop_bottom")
    frame_style = scene_plan.get("frame_style", "none")
    transition_out = scene_plan.get("transition_out", "crossfade")
    narration_text = scene_plan.get("narration_text", "")
    dof_bg_blur = int(scene_plan.get("dof_bg_blur", 9 if bg_style.startswith(("blender_", "tactical_")) else 0) or 0)
    raw_rim = scene_plan.get("rim_light", None)

    accent_map = {
        "teal_orange": (56, 200, 255),
        "warm_epic": (255, 185, 65),
        "vintage_sepia": (235, 180, 95),
        "dramatic_noir": (220, 75, 85),
        "clean_editorial": (90, 200, 255),
        "blender_crimson_noir": (255, 78, 68),
        "magenta_tech_depth": (145, 118, 255),
        "blender_studio_teal": (72, 218, 255),
        "tactical_teal_amber": (255, 175, 58),
        "warm_archival_dof": (245, 195, 105),
    }
    accent = accent_map.get(filter_name, (70, 190, 255))
    rim_rgb = tuple(int(c) for c in raw_rim[:3]) if isinstance(raw_rim, (list, tuple)) and len(raw_rim) >= 3 else accent
    is_dark = bg_style not in ("parchment_paper", "vintage_newspaper", "parchment_dossier")

    canvas_base = create_bg_canvas(w, h, bg_style=bg_style, accent=accent)
    # Pre-bake shallow DOF blur on far background photo when Blender depth mode is active
    dof_rng = random.Random(hash(headline or narration_text or bg_style) & 0xFFFF)
    dust_motes = [
        (dof_rng.randint(0, w), dof_rng.randint(0, h), dof_rng.uniform(10.0, 24.0), dof_rng.randint(2, 4), i)
        for i in range(16 if is_dark else 6)
    ]

    # Load and classify scene assets
    asset_refs = scene_plan.get("assets", [])
    if not asset_refs and scene_plan.get("asset_ids"):
        asset_refs = [{"id": aid, "position": "center", "scale": 1.0} for aid in scene_plan["asset_ids"]]

    bg_video_decoder = None
    bg_photo_img = None
    fg_elements = []  # List of dicts: {img, cx, cy, base_angle, entrance}

    for idx_a, ref in enumerate(asset_refs):
        aid = ref.get("id") if isinstance(ref, dict) else str(ref)
        a_info = assets_by_id.get(aid)
        if not a_info:
            continue
        a_path = a_info.get("path", "")
        if not a_path or not os.path.exists(a_path) or os.path.getsize(a_path) < 500:
            continue

        mtype = a_info.get("media_type", "photo")
        role = a_info.get("role", "bg_media")
        pos = (ref.get("position", "center") if isinstance(ref, dict) else "center").lower()
        rel_scale = float(ref.get("scale", 1.0) if isinstance(ref, dict) else 1.0)

        if mtype == "video":
            if bg_video_decoder is None:
                if bg_style == "ambient_mirror":
                    win_w, win_h = int(w * 0.88), int(h * 0.50 if h > w else h * 0.78)
                    bg_video_decoder = StreamingVideoDecoder(a_path, win_w, win_h, fps)
                else:
                    bg_video_decoder = StreamingVideoDecoder(a_path, w, h, fps)
        elif mtype == "cutout":
            try:
                cut_pil = Image.open(a_path).convert("RGBA")
                max_ch = int(h * 0.54 * rel_scale)
                max_cw = int(w * 0.68 * rel_scale)
                sc = min(max_cw / max(1, cut_pil.width), max_ch / max(1, cut_pil.height))
                cut_pil = cut_pil.resize((max(20, int(cut_pil.width * sc)), max(20, int(cut_pil.height * sc))), Image.Resampling.LANCZOS)
                cut_shadowed = create_shadow(cut_pil, offset=(8, 14), blur=12, opacity=0.58)
                cx = w // 2
                cy = int(h * 0.52)
                if pos == "left":
                    cx = int(w * 0.30)
                elif pos == "right":
                    cx = int(w * 0.70)
                elif pos == "top":
                    cy = int(h * 0.36)
                elif pos == "bottom":
                    cy = int(h * 0.64)
                fg_elements.append({
                    "img": cut_shadowed,
                    "cx": cx,
                    "cy": cy,
                    "base_angle": 0.0,
                    "entrance": entrance if idx_a == 0 else ("slide_right" if pos == "right" else "slide_left"),
                    "delay": 0.0 if len(fg_elements) == 0 else 0.32,
                    "is_cutout": True,
                    "pos": pos,
                })
            except Exception as e_cut:
                print(f"⚠️ Cutout load warning ({a_path}): {e_cut}")
        else:
            # Photo
            try:
                ph_pil = Image.open(a_path).convert("RGB")
                if role == "bg_media" and bg_photo_img is None and bg_style != "ambient_mirror":
                    bg_photo_img = fit_cover(ph_pil, int(w * 1.18), int(h * 1.18))
                else:
                    use_frame = frame_style if frame_style != "none" else ("polaroid" if bg_style in ("parchment_paper", "vintage_newspaper") else "polaroid")
                    has_other_fg = any(a_ref.get("id") != aid for a_ref in asset_refs if isinstance(a_ref, dict))
                    size_mult = 0.52 if (len(asset_refs) >= 2 and has_other_fg) else 0.78
                    max_pw = int(w * size_mult * rel_scale)
                    max_ph = int(h * (0.46 if h > w else 0.58) * rel_scale)
                    card = frame_photo_card(ph_pil, frame_style=use_frame, max_w=max_pw, max_h=max_ph)
                    cx = w // 2
                    cy = int(h * 0.50)
                    if pos == "left":
                        cx = int(w * 0.28)
                    elif pos == "right":
                        cx = int(w * 0.72)
                    elif pos == "top":
                        cy = int(h * 0.34)
                    elif pos == "bottom":
                        cy = int(h * 0.64)
                    tilt = -4.5 if len(fg_elements) % 2 == 0 else 4.5
                    if use_frame == "none":
                        tilt = 0.0
                    fg_elements.append({
                        "img": card,
                        "cx": cx,
                        "cy": cy,
                        "base_angle": tilt,
                        "entrance": entrance if len(fg_elements) == 0 else ("slide_right" if pos == "right" else "slide_left"),
                        "delay": 0.0 if len(fg_elements) == 0 else 0.35,
                        "is_cutout": False,
                        "pos": pos,
                    })
            except Exception as e_ph:
                print(f"⚠️ Photo load warning ({a_path}): {e_ph}")

    # Auto-stagger overlapping center foreground items so nothing hides another
    if len(fg_elements) >= 2:
        center_items = [fg for fg in fg_elements if fg.get("pos") == "center"]
        if len(center_items) >= 2:
            center_items[0]["cx"] = int(w * 0.34)
            center_items[0]["cy"] = int(h * 0.44)
            center_items[1]["cx"] = int(w * 0.68)
            center_items[1]["cy"] = int(h * 0.58)

    # Launch FFmpeg rawvideo pipe
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{w}x{h}",
        "-pix_fmt", "rgb24",
        "-r", str(fps),
        "-i", "pipe:0",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "22",
        "-pix_fmt", "yuv420p",
        "-threads", "1",
        os.path.abspath(output_mp4),
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    bg_photo_blurred = None
    try:
        for f_idx in range(total_frames):
            t = f_idx / float(fps)
            t_norm = f_idx / max(1.0, float(total_frames - 1))
            eased = ease_in_out_quint(t_norm) if camera_motion in (
                "bezier_dolly_push", "slow_push_rack_focus", "orbital_3d_drift", "tilt_pan_3d", "smooth_ortho_drift"
            ) else ease_in_out_cubic(t_norm)

            # Camera zoom / dolly
            if camera_motion == "punch_snap_in":
                snap = spring_overshoot(t, settle_time=0.30)
                cam_z = lerp(1.16, 1.02, min(1.0, snap)) + 0.04 * eased
            elif camera_motion in ("slow_zoom_out",):
                cam_z = lerp(max(z0, z1), min(z0, z1), eased)
            elif camera_motion in ("bezier_dolly_push", "slow_push_rack_focus"):
                cam_z = lerp(1.0, 1.14, eased)
            else:
                cam_z = lerp(z0, z1, eased)

            pan_x = 0
            pan_y = 0
            if camera_motion == "parallax_pan_left":
                pan_x = int(lerp(w * 0.04, -w * 0.04, eased))
            elif camera_motion == "parallax_pan_right":
                pan_x = int(lerp(-w * 0.04, w * 0.04, eased))
            elif camera_motion in ("orbital_drift", "orbital_3d_drift"):
                pan_x = int(math.sin(t * 1.2) * w * 0.018)
                pan_y = int(math.cos(t * 0.95) * h * 0.014)
            elif camera_motion == "tilt_pan_3d":
                pan_x = int(lerp(-w * 0.035, w * 0.035, eased))
                pan_y = int(lerp(h * 0.025, -h * 0.025, eased))
            elif camera_motion == "smooth_ortho_drift":
                pan_x = int(lerp(-w * 0.045, w * 0.045, eased))
                pan_y = int(math.sin(t_norm * math.pi) * h * 0.018)

            if bg_video_decoder is not None:
                v_arr = bg_video_decoder.read_frame()
                if v_arr is not None:
                    v_arr = apply_color_filter(v_arr, filter_name)
                    if bg_style == "ambient_mirror":
                        frame = canvas_base.copy()
                        v_pil = Image.fromarray(v_arr, "RGB")
                        amb = v_pil.resize((w, h), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(22))
                        amb = ImageEnhance.Brightness(amb).enhance(0.45).convert("RGBA")
                        frame.paste(amb, (0, 0))
                        wx = (w - v_pil.width) // 2
                        wy = (h - v_pil.height) // 2
                        win_rgba = v_pil.convert("RGBA")
                        d_win = ImageDraw.Draw(win_rgba, "RGBA")
                        d_win.rounded_rectangle((0, 0, win_rgba.width - 1, win_rgba.height - 1), radius=14, outline=(255, 255, 255, 210), width=3)
                        frame.alpha_composite(win_rgba, dest=(wx, wy))
                    else:
                        frame = Image.fromarray(v_arr, "RGB").convert("RGBA")
                else:
                    frame = canvas_base.copy()
            elif bg_photo_img is not None:
                # Layer Z0 (far): slow 0.35x parallax zoom + optional shallow DOF Gaussian blur
                if bg_photo_blurred is None and dof_bg_blur > 0 and fg_elements:
                    bg_photo_blurred = bg_photo_img.filter(ImageFilter.GaussianBlur(min(16, dof_bg_blur)))
                src_bg = bg_photo_blurred if (bg_photo_blurred is not None and fg_elements) else bg_photo_img
                bw, bh = src_bg.size
                cw = max(100, min(bw, int(bw / cam_z)))
                ch = max(100, min(bh, int(bh / cam_z)))
                cx0 = max(0, min(bw - cw, (bw - cw) // 2 + int(pan_x * 0.45)))
                cy0 = max(0, min(bh - ch, (bh - ch) // 2 + int(pan_y * 0.45)))
                cropped = src_bg.crop((cx0, cy0, cx0 + cw, cy0 + ch)).resize((w, h), Image.Resampling.BILINEAR)
                arr_c = apply_color_filter(np.array(cropped), filter_name)
                if dof_bg_blur > 0 and fg_elements:
                    arr_c = (arr_c.astype(np.float32) * 0.72).astype(np.uint8)
                frame = Image.fromarray(arr_c, "RGB").convert("RGBA")
            else:
                frame = canvas_base.copy()

            # Layer Z1 (mid): subtle volumetric drifting dust motes + clockwork/radar rings + giant 3D bg text
            if is_dark and (bg_style.startswith(("blender_", "tactical_")) or fg_elements):
                d_z1 = ImageDraw.Draw(frame, "RGBA")
                for bx, by, spd, rad_m, m_idx in dust_motes:
                    px = int((bx + pan_x * 0.55 + t * spd * (1 if m_idx % 2 == 0 else -1)) % w)
                    py = int((by + pan_y * 0.55 - t * spd * 0.75) % h)
                    a_m = int(42 + 34 * math.sin(t * 2.2 + m_idx))
                    d_z1.ellipse((px - rad_m, py - rad_m, px + rad_m, py + rad_m), fill=(*rim_rgb, max(12, a_m)))
                if bg_style == "blender_cyber_stage":
                    gx, gy = int(w * 0.80 + pan_x * 0.4), int(h * 0.44 + pan_y * 0.4)
                    for k_g, r_g in enumerate((84, 66, 50)):
                        ang_g = int(t * (28 + 14 * k_g)) % 360
                        d_z1.arc((gx - r_g, gy - r_g, gx + r_g, gy + r_g), start=ang_g, end=(ang_g + 240) % 360, fill=(*rim_rgb, 90), width=4)

            if bg_text:
                draw_giant_bg_text(frame, bg_text, y_center=int(h * 0.44), accent=accent, t=t, is_dark=is_dark)

            # Layer Z2 (near): foreground cutouts / framed photos with rim glow + spring entrance + 3D parallax
            primary_target = (w // 2, int(h * 0.48))
            for idx_fg, fg in enumerate(fg_elements):
                t_el = max(0.0, t - fg["delay"])
                if t_el <= 0.0 and fg["delay"] > 0.0:
                    continue
                dx, dy, sc_mult, ang = _compute_entrance_offset(fg["entrance"], t_el, w, h)
                breath_y = math.sin(t * 1.9 + idx_fg) * (h * 0.005)
                breath_sc = 1.0 + 0.012 * math.sin(t * 1.4 + idx_fg)
                draw_cx = int(fg["cx"] + dx + pan_x * 0.72)
                draw_cy = int(fg["cy"] + dy + breath_y + pan_y * 0.72)
                sc_eff = sc_mult * breath_sc * (0.98 + 0.04 * eased)
                # Subtle volumetric rim-light aura behind hero cutout when on a Blender dark stage
                if fg.get("is_cutout") and is_dark and idx_fg == 0:
                    d_rim = ImageDraw.Draw(frame, "RGBA")
                    rr_w = int(fg["img"].width * sc_eff * 0.42)
                    rr_h = int(fg["img"].height * sc_eff * 0.42)
                    d_rim.ellipse((draw_cx - rr_w, draw_cy - rr_h, draw_cx + rr_w, draw_cy + rr_h), fill=(*rim_rgb, 36))
                _paste_rgba_centered(
                    frame,
                    fg["img"],
                    draw_cx,
                    draw_cy,
                    scale=sc_eff,
                    angle_deg=fg["base_angle"] + ang,
                )
                if idx_fg == 0:
                    primary_target = (draw_cx, min(int(h * 0.66), draw_cy + int(fg["img"].height * 0.18)))

            # Optional shallow DOF lens perimeter on parchment_dossier newspaper shots
            if bg_style == "parchment_dossier":
                d_dof = ImageDraw.Draw(frame, "RGBA")
                d_dof.rectangle((0, 0, w, int(h * 0.08)), fill=(224, 214, 196, 55))
                d_dof.rectangle((0, int(h * 0.90), w, h), fill=(224, 214, 196, 55))

            # Layer Z3 (UI/Typography): editorial headlines, highlighter sweep, year badge, callout pointer
            draw_highlighter_headline(frame, headline, kicker, highlight_word, accent, t, is_dark=is_dark)
            draw_year_badge(frame, year_badge, accent, t)
            if callout_label and len(fg_elements) == 1:
                draw_callout_pointer(frame, callout_label, primary_target, accent, t, is_dark=is_dark)

            # Layer Z4: Synced kinetic subtitle
            draw_kinetic_subtitle(frame, narration_text, t, duration, font_path, font_color, font_size)

            # Post-process: film vignette, optical flare, whip/paper transitions
            rgb_out = apply_vignette_and_burn(np.array(frame.convert("RGB")), t, duration, transition_out=transition_out)
            proc.stdin.write(rgb_out.tobytes())

            del frame, rgb_out
            if f_idx % 24 == 0:
                gc.collect()
    finally:
        if bg_video_decoder is not None:
            bg_video_decoder.close()
        if proc.stdin:
            try:
                proc.stdin.close()
            except Exception:
                pass
        proc.wait()
        release_memory()

    return output_mp4


# ---------------------------------------------------------------------------
# 8. STUDIO SOUND DESIGN + NARRATION + DUCKED MUSIC MIXER
# ---------------------------------------------------------------------------

SFX_CATALOG = {
    "whoosh": ["mixkit-air-woosh-1489.wav", "mixkit-cinematic-whoosh-fast-transition-1492.wav", "mixkit-arrow-whoosh-1491.wav"],
    "paper_rustle": ["49053354-page-turn-305789.mp3"],
    "camera_click": ["mixkit-fast-small-sweep-transition-166.wav"],
    "riser": ["mixkit-air-zoom-vacuum-2608.wav", "mixkit-epic-orchestra-transition-2290.wav"],
    "glitch": ["mixkit-intro-text-glitch-2950.wav", "mixkit-cinematic-glitch-trailer-1021.wav", "mixkit-small-electric-glitch-2595.wav"],
    "typewriter": ["mixkit-keyboard-typing-1386.wav", "mixkit-tick-tock-clock-timer-1045.wav"],
    "thud": ["mixkit-cinematic-laser-gun-thunder-1287.wav", "mixkit-glitch-roar-1033.wav"],
}


def _resolve_sfx_file(sfx_kind: str) -> Optional[str]:
    candidates = SFX_CATALOG.get(str(sfx_kind or "whoosh").lower(), SFX_CATALOG["whoosh"])
    for fname in candidates:
        p = os.path.join("sound_effects", fname)
        if os.path.exists(p) and os.path.getsize(p) > 1000:
            return p
    return None


def mix_scene_audio_with_sfx(voice_mp3: str, sfx_kind: str, scene_dur: float, out_wav: str) -> str:
    sfx_path = _resolve_sfx_file(sfx_kind)
    if not sfx_path or not os.path.exists(voice_mp3):
        return voice_mp3
    try:
        sfx_dur = min(1.3, max(0.35, scene_dur * 0.45))
        cmd = [
            "ffmpeg", "-y",
            "-i", voice_mp3,
            "-i", sfx_path,
            "-filter_complex",
            f"[0:a]aresample=44100,aformat=channel_layouts=stereo[v];"
            f"[1:a]atrim=0:{sfx_dur:.2f},aresample=44100,aformat=channel_layouts=stereo,volume=0.38,afade=t=out:st={max(0.05, sfx_dur-0.25):.2f}:d=0.25[s];"
            f"[v][s]amix=inputs=2:duration=first:normalize=0[a]",
            "-map", "[a]",
            "-ar", "44100",
            "-ac", "2",
            out_wav,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(out_wav) and os.path.getsize(out_wav) > 1000:
            return out_wav
    except Exception:
        pass
    return voice_mp3


# ---------------------------------------------------------------------------
# 9. MASTER DOCUMENTARY COMPOSER CALLED BY GEMINI PYTHON CODE
# ---------------------------------------------------------------------------

def render_documentary_from_plan(
    assets: List[Dict[str, Any]],
    scenes: List[Dict[str, Any]],
    output_mp4: str,
    job_dir: str,
    audio_paths: List[str],
    target_size: Tuple[int, int] = (720, 1280),
    fps: int = FPS_DEFAULT,
    bg_music: str = "cool.mp3",
    font_path: Optional[str] = None,
    font_color: str = "yellow",
    font_size: int = 200,
) -> str:
    """
    Renders every scene clip via FFmpeg pipe, mixes synced SFX + voiceover,
    applies optional GLSL transitions, concatenates, and mixes background music.
    """
    assets_by_id = {str(a.get("id")): a for a in assets if isinstance(a, dict) and a.get("id")}
    segment_files = []

    for i, sc in enumerate(scenes):
        release_memory()
        a_path = audio_paths[i] if i < len(audio_paths) else None
        sc_video_only = os.path.join(job_dir, f"ae_motion_v_{i}.mp4")
        sc_muxed = os.path.join(job_dir, f"ae_motion_seg_{i}.mp4")

        print(f"🎬 [Motion AE Scene {i+1}/{len(scenes)}] style={sc.get('bg_style')} | filter={sc.get('filter')} | cam={sc.get('camera_motion')} | entrance={sc.get('entrance')}")
        render_ae_scene_clip(
            scene_plan=sc,
            assets_by_id=assets_by_id,
            output_mp4=sc_video_only,
            target_size=target_size,
            fps=fps,
            font_path=font_path,
            font_color=font_color,
            font_size=font_size,
        )

        # Mix SFX + narration and mux with scene video
        sc_dur = float(sc.get("duration", 4.5))
        if a_path and os.path.exists(a_path) and os.path.getsize(a_path) > 500:
            sfx_wav = os.path.join(job_dir, f"ae_sfx_audio_{i}.wav")
            final_a = mix_scene_audio_with_sfx(a_path, sc.get("sfx", "whoosh"), sc_dur, sfx_wav)
            mux_cmd = [
                "ffmpeg", "-y",
                "-i", sc_video_only,
                "-i", final_a,
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                "-shortest",
                sc_muxed,
            ]
        else:
            mux_cmd = [
                "ffmpeg", "-y",
                "-i", sc_video_only,
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                "-t", f"{sc_dur:.2f}",
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "128k",
                sc_muxed,
            ]
        subprocess.run(mux_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(sc_video_only):
            try:
                os.remove(sc_video_only)
            except Exception:
                pass
        if os.path.exists(sc_muxed) and os.path.getsize(sc_muxed) > 1000:
            segment_files.append(sc_muxed)

    if not segment_files:
        raise RuntimeError("No valid Motion After Effects segments rendered.")

    # Apply GLSL transitions ONLY when scenes do NOT already use built-in Blender optical transitions
    glsl_temps = []
    blender_opt_transitions = {
        "light_leak_anamorphic", "light_leak_cyan", "motion_blur_whip",
        "radial_paper_wipe", "cinema_dissolve_bloom",
    }
    uses_blender_opt = any(str(s.get("transition_out", "")) in blender_opt_transitions for s in scenes)
    if not uses_blender_opt:
        try:
            from glsl_transitions import apply_glsl_transitions_to_segments
            sc_texts = [s.get("narration_text", "") for s in scenes]
            segment_files, glsl_temps, _ = apply_glsl_transitions_to_segments(
                segment_paths=segment_files,
                scene_texts=sc_texts,
                mode="ultra",
                target_size=target_size,
                job_dir=job_dir,
                fps=fps,
            )
        except Exception as e_glsl:
            print(f"⚠️ [Motion AE GLSL Notice]: {e_glsl}")

    # Concatenate all segments
    concat_txt = os.path.abspath(os.path.join(job_dir, "ae_concat_list.txt"))
    with open(concat_txt, "w", encoding="utf-8") as f:
        for seg in segment_files:
            f.write(f"file '{os.path.abspath(seg)}'\n")

    merged_mp4 = os.path.abspath(os.path.join(job_dir, "ae_merged_pre_music.mp4"))
    if glsl_temps:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-r", str(fps), "-threads", "1", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", merged_mp4],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    else:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", merged_mp4],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )

    # Mix background music cleanly underneath narration
    music_file = None
    if bg_music and str(bg_music).lower() != "none":
        if str(bg_music).lower() == "random":
            choices = [f for f in ["cool.mp3", "suspense.mp3", "lofi.mp3", "upbeat.mp3"] if os.path.exists(f)]
            music_file = random.choice(choices) if choices else None
        elif os.path.exists(bg_music):
            music_file = bg_music
        elif os.path.exists(os.path.join(".", bg_music)):
            music_file = os.path.join(".", bg_music)

    if music_file and os.path.exists(music_file):
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", merged_mp4,
                "-stream_loop", "-1", "-i", music_file,
                "-filter_complex", "[1:a]volume=0.13[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart",
                output_mp4,
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    else:
        subprocess.run(
            ["ffmpeg", "-y", "-i", merged_mp4, "-c", "copy", "-movflags", "+faststart", output_mp4],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )

    release_memory()
    return output_mp4
