"""
vizhi_veekura_song_engine.py — Exact Code-Driven Graphic & Motion Replica of Vizhi Veekura (oUOZ3OZac1I)
=======================================================================================================
Uses ONLY 2-3 clean movie stills + 100% code-generated graphic backgrounds, lighting,
textures, motion curves, 35mm film sprockets, rotating star-trail skies, 3D-shaded moon,
animated neon paint ribbons, sepia center-split reveals, neon emerald/blue/magenta backlit
silhouettes, and exact condensed + italic Hinglish typography.
"""

import os
import gc
import json
import math
import time
import random
import subprocess
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops

if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.Resampling.LANCZOS


# ---------------------------------------------------------------------------
# 1. FONT SYSTEM (100% Match: Tall Condensed Display + Classic Bodoni + Italic)
# ---------------------------------------------------------------------------

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.ImageFont] = {}


def load_vizhi_font(style: str, size: int) -> ImageFont.ImageFont:
    size = max(12, int(size))
    key = (style, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    candidates = {
        "condensed": [
            "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf",
            "/System/Library/Fonts/Supplemental/Impact.ttf",
            "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf",
            "./fonts/Arial.ttf",
        ],
        "bodoni": [
            "/System/Library/Fonts/Supplemental/Bodoni 72.ttc",
            "/System/Library/Fonts/Supplemental/Didot.ttc",
            "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
            "./fonts/Arial.ttf",
        ],
        "italic": [
            "/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf",
            "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman Bold Italic.ttf",
            "./fonts/Arial.ttf",
        ],
        "clean_caps": [
            "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf",
            "/System/Library/Fonts/Supplemental/Futura.ttc",
            "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "./fonts/Arial.ttf",
        ],
    }

    for path in candidates.get(style, candidates["condensed"]):
        if os.path.exists(path):
            for idx in ([1, 0] if (path.endswith(".ttc") and style == "bodoni") else [0]):
                try:
                    f = ImageFont.truetype(path, size=size, index=idx)
                    _FONT_CACHE[key] = f
                    return f
                except Exception:
                    continue

    f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_in_out_quint(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 16.0 * (x ** 5) if x < 0.5 else 1.0 - ((-2.0 * x + 2.0) ** 5) / 2.0


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


# ---------------------------------------------------------------------------
# 2. PRECOMPUTED PROCEDURAL TEXTURES (Star Trails, Moon, Proscenium, Sprockets)
# ---------------------------------------------------------------------------

def build_star_arcs_meta(dim: int = 1280) -> List[Tuple[int, float, float, Tuple[int, int, int, int], int]]:
    """Precomputes 85 long-exposure concentric star-trail arc parameters for 5ms vector drawing."""
    rng = random.Random(2026)
    arcs = []
    for _ in range(85):
        rad = rng.randint(int(dim * 0.08), int(dim * 0.62))
        a0 = rng.uniform(0.0, 360.0)
        arc_len = rng.uniform(12.0, 44.0)
        alpha = rng.randint(55, 175)
        w_line = 2 if rng.random() > 0.25 else 3
        col = (215, 252, 255, alpha) if rng.random() > 0.2 else (130, 235, 245, alpha)
        arcs.append((rad, a0, arc_len, col, w_line))
    return arcs


def draw_rotating_star_trails(frame: Image.Image, t: float, arcs_meta: List[Any], cx: int, cy: int):
    d = ImageDraw.Draw(frame, "RGBA")
    spin = t * 4.5
    for rad, a0, arc_len, col, w_line in arcs_meta:
        s_a = (a0 + spin) % 360.0
        d.arc((cx - rad, cy - rad, cx + rad, cy + rad), start=s_a, end=s_a + arc_len, fill=col, width=w_line)


def build_3d_moon_sprite(size: int = 380) -> Image.Image:
    """Procedural 3D-lit cratered Moon sphere with realistic terminator shading & halo."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = size * 0.42
    cx = cy = size * 0.5
    nx = (xx - cx) / r
    ny = (yy - cy) / r
    r2 = nx * nx + ny * ny
    inside = r2 <= 1.0

    nz = np.sqrt(np.clip(1.0 - r2, 0.0, 1.0))
    # Organic lunar maria + realistic impact craters (zero checkerboard pattern)
    tex = np.full((size, size), 0.78, dtype=np.float32)
    rng = np.random.default_rng(19)
    for _ in range(28):
        mx, my = rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7)
        mr = rng.uniform(0.14, 0.42)
        md = ((nx - mx) ** 2 + (ny - my) ** 2) / (mr * mr)
        tex -= rng.uniform(0.04, 0.12) * np.exp(-md)
    for _ in range(42):
        cx_c, cy_c = rng.uniform(-0.85, 0.85), rng.uniform(-0.85, 0.85)
        cr = rng.uniform(0.03, 0.11)
        cd = np.sqrt((nx - cx_c) ** 2 + (ny - cy_c) ** 2)
        rim = np.exp(-((cd - cr) / max(0.008, cr * 0.25)) ** 2)
        pit = np.exp(-(cd / max(0.008, cr * 0.75)) ** 2)
        tex += 0.09 * rim - 0.08 * pit
    tex += rng.normal(0.0, 0.025, size=(size, size)).astype(np.float32)

    # Directional lighting from upper-left
    lx, ly, lz = -0.45, -0.35, 0.82
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0.05, 1.0) ** 0.72
    lum = np.clip(tex * diff * 248.0, 0, 255)

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(lum * 0.96, 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(lum * 0.98, 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(lum * 1.02, 0, 255).astype(np.uint8)
    edge_soft = np.clip((1.0 - np.sqrt(np.clip(r2, 0.0, 1.2))) * 22.0, 0.0, 1.0)
    rgba[:, :, 3] = np.where(inside, (edge_soft * 255.0).astype(np.uint8), 0)

    moon = Image.fromarray(rgba, "RGBA")
    # Soft outer moonlight aura
    halo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo, "RGBA")
    hr = int(r * 1.08)
    hd.ellipse((cx - hr, cy - hr, cx + hr, cy + hr), fill=(210, 235, 245, 70))
    halo = halo.filter(ImageFilter.GaussianBlur(14))
    halo.alpha_composite(moon)
    return halo


def build_sprocket_strip(w_strip: int = 86, h: int = 720) -> Image.Image:
    """Scrolling 35mm black film margin tile (2x height for seamless vertical loop)."""
    tile = Image.new("RGBA", (w_strip, h * 2), (6, 7, 10, 255))
    d = ImageDraw.Draw(tile, "RGBA")
    # Subtle warm emulsion vertical edge line
    d.line([(w_strip - 2, 0), (w_strip - 2, h * 2)], fill=(95, 78, 52, 165), width=2)
    # Rounded sprocket holes every 144px
    pitch = 144
    hw, hh = int(w_strip * 0.56), 86
    hx0 = (w_strip - hw) // 2
    for y0 in range(0, h * 2, pitch):
        # Warm film gate glow rim + dark cutout perforation
        d.rounded_rectangle((hx0 - 2, y0 + 20, hx0 + hw + 2, y0 + 20 + hh), radius=10, fill=(38, 30, 24, 240), outline=(88, 68, 48, 130), width=2)
        d.rounded_rectangle((hx0 + 2, y0 + 24, hx0 + hw - 2, y0 + 16 + hh), radius=8, fill=(14, 14, 16, 255))
    return tile


def build_cinema_hall_overlay(w: int, h: int) -> Tuple[Image.Image, Image.Image]:
    """Generates (1) vintage baroque cinema proscenium arches & (2) crimson theater chairs foreground."""
    # Proscenium theater arches
    arch = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arch, "RGBA")
    # Outer ornate balconies silhouette on left & right edges
    for side in (-1, 1):
        for tier in range(3):
            y_b = int(h * (0.14 + tier * 0.22))
            x_in = int(w * (0.18 + tier * 0.03))
            if side == -1:
                ad.polygon([(0, y_b - 35), (x_in, y_b + 10), (x_in - 18, y_b + 95), (0, y_b + 85)], fill=(4, 18, 26, 215), outline=(42, 165, 185, 95))
            else:
                ad.polygon([(w, y_b - 35), (w - x_in, y_b + 10), (w - x_in + 18, y_b + 95), (w, y_b + 85)], fill=(4, 18, 26, 215), outline=(42, 165, 185, 95))
    # Top theater arch drape
    ad.pieslice((int(w * 0.06), -int(h * 0.35), int(w * 0.94), int(h * 0.36)), start=180, end=360, fill=(5, 22, 30, 185))
    arch = arch.filter(ImageFilter.GaussianBlur(2))

    # Red theater seats rows at bottom 24%
    chairs = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(chairs, "RGBA")
    rng = random.Random(303)
    for row_i in range(4):
        ry = int(h * (0.76 + row_i * 0.06))
        cw = int(34 + row_i * 9)
        ch = int(36 + row_i * 8)
        r_col = (115 - row_i * 14, 14, 22, 235)
        for cx in range(-10, w + cw, int(cw * 1.18)):
            if w * 0.42 < cx < w * 0.58 and row_i <= 1:
                continue  # leave center aisle clear for couple silhouette
            off = (row_i % 2) * (cw // 2)
            cd.rounded_rectangle((cx + off, ry, cx + off + cw, ry + ch), radius=8, fill=r_col, outline=(165, 32, 42, 130), width=1)
    chairs = chairs.filter(ImageFilter.GaussianBlur(1))
    return arch, chairs


def build_rounded_corner_mask(w: int, h: int, radius: int = 24) -> np.ndarray:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    return (np.array(m, dtype=np.float32) / 255.0)[:, :, None]


# ---------------------------------------------------------------------------
# 3. STYLIZE 3 CLEAN MOVIE STILLS INTO BACKLIT DUOTONES & SILHOUETTES
# ---------------------------------------------------------------------------

def prepare_movie_stills(still_paths: List[str], w: int, h: int) -> Dict[str, Any]:
    """
    Takes the 3 clean text-free movie stills and builds:
      - soft-edge atmospheric stills (`bg_still_i`)
      - high-contrast monochrome cutouts/silhouettes for glowing neon Worlds (`sil_still_i`)
    """
    stills = []
    for p in still_paths:
        im = Image.open(p).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
        # Soft atmospheric blur vignette + high-contrast S-curve for theater silhouette feel
        arr = np.array(im, dtype=np.float32)
        lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2])
        # Deep shadow contrast LUT for silhouette drama
        lum_hc = np.clip((lum - 115.0) * 1.48 + 105.0, 0, 255)
        stills.append({"rgb": arr, "lum_hc": lum_hc, "pil": im})

    # Build elliptical radial-feathered romantic couple vignette from still_0 (`still_1_couple.jpg`)
    c0 = stills[0]["pil"].copy()
    card_w, card_h = int(w * 0.46), int(h * 0.56)
    c0_crop = c0.crop((int(w * 0.15), int(h * 0.08), int(w * 0.85), int(h * 0.94))).resize((card_w, card_h), Image.Resampling.LANCZOS).convert("RGBA")
    mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(mask).ellipse((24, 18, card_w - 24, card_h - 10), fill=235)
    mask = mask.filter(ImageFilter.GaussianBlur(34))
    c0_crop.putalpha(mask)

    return {"stills": stills, "couple_card": c0_crop}


def colorize_neon_backdrop(lum_arr: np.ndarray, tint_rgb: Tuple[int, int, int], stage_glow: np.ndarray, w: int, h: int) -> np.ndarray:
    """
    Recreates Vizhi Veekura's Emerald-Green / Electric-Blue / Neon-Magenta backlit silhouette shots:
    Deep crushed dark foreground subjects + glowing neon radial stage bloom behind them.
    """
    norm = (lum_arr / 255.0)
    shadow_crush = np.clip((norm - 0.18) * 1.35, 0.0, 1.0)
    intensity = shadow_crush * (0.52 + 0.78 * stage_glow)
    bloom = (stage_glow ** 2.2) * 0.45

    out = np.empty((h, w, 3), dtype=np.float32)
    out[:, :, 0] = intensity * tint_rgb[0] + bloom * tint_rgb[0]
    out[:, :, 1] = intensity * tint_rgb[1] + bloom * tint_rgb[1]
    out[:, :, 2] = intensity * tint_rgb[2] + bloom * tint_rgb[2]
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# 4. SIGNATURE CODE EFFECTS: NEON PAINT RIBBON, BOKEH, HINGLISH TYPOGRAPHY
# ---------------------------------------------------------------------------

def draw_neon_paint_ribbon(canvas: Image.Image, local_t: float, color_rgba: Tuple[int, int, int, int], seed: int = 1):
    """Animated sweeping Bézier paint ribbon (`trans_ref_1.jpg` & `trans_ref_2.jpg` style)."""
    if local_t > 1.8:
        return
    w, h = canvas.size
    p = min(1.0, local_t / 1.1)
    fade = 1.0 if local_t < 1.1 else max(0.0, 1.0 - (local_t - 1.1) / 0.7)
    if fade <= 0.02:
        return

    rng = random.Random(seed)
    p0 = (-w * 0.05, rng.uniform(h * 0.55, h * 0.90))
    p1 = (w * rng.uniform(0.32, 0.65), rng.uniform(h * 0.08, h * 0.35))
    p2 = (w * 1.06, rng.uniform(h * 0.25, h * 0.78))

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov, "RGBA")
    pts = []
    steps = max(2, int(28 * p))
    for i in range(steps + 1):
        u = i / 28.0
        bx = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u ** 2 * p2[0]
        by = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u ** 2 * p2[1]
        pts.append((bx, by))
    if len(pts) >= 2:
        col = (color_rgba[0], color_rgba[1], color_rgba[2], int(color_rgba[3] * fade))
        od.line(pts, fill=col, width=18, joint="curve")
        od.line(pts, fill=(255, 255, 255, int(110 * fade)), width=5, joint="curve")
        ov = ov.filter(ImageFilter.GaussianBlur(3))
        canvas.alpha_composite(ov)


def draw_vizhi_hinglish_lyric(
    canvas: Image.Image,
    main_txt: str,
    sub_txt: str,
    local_t: float,
    dur: float,
    layout_idx: int = 0,
    left_margin_px: int = 0,
):
    """
    100% Matched Vizhi Veekura Typography:
      - Primary: Tall DIN Condensed Bold, bright #FFFFFF with subtle soft glow + left-to-right wipe
      - Secondary: Delicate Georgia Bold Italic tucked cleanly below/offset
    """
    if not main_txt:
        return
    w, h = canvas.size
    safe_left = left_margin_px + int(w * 0.05)
    cx = (safe_left + (w - int(w * 0.05))) // 2

    # Position presets mirroring Vizhi Veekura frames cleanly (upper sky / mid / lower-mid)
    y_modes = [int(h * 0.24), int(h * 0.44), int(h * 0.34), int(h * 0.50)]
    base_y = y_modes[layout_idx % len(y_modes)]
    if layout_idx % 5 == 4:
        cx = int(cx + w * 0.12)  # occasional right-weighted asymmetric beat like trans_ref_2

    # Typewriter / horizontal reveal wipe + subtle breathe
    reveal_p = ease_out_cubic(min(1.0, local_t / min(0.52, dur * 0.35)))
    fade_out = 1.0 if (dur - local_t) > 0.22 else max(0.0, (dur - local_t) / 0.22)
    alpha = int(255 * min(1.0, local_t / 0.12) * fade_out)
    if alpha <= 4:
        return

    f_main = load_vizhi_font("condensed", max(62, int(h * 0.132)))
    f_sub = load_vizhi_font("italic", max(26, int(h * 0.044)))

    # Scale down cleanly if line has many letters
    d_tmp = ImageDraw.Draw(canvas, "RGBA")
    mb = d_tmp.textbbox((0, 0), main_txt, font=f_main)
    mw, mh = mb[2] - mb[0], mb[3] - mb[1]
    max_allowed_w = (w - safe_left - int(w * 0.08))
    if mw > max_allowed_w:
        new_sz = max(36, int(f_main.size * (max_allowed_w / max(1, mw))))
        f_main = load_vizhi_font("condensed", new_sz)
        mb = d_tmp.textbbox((0, 0), main_txt, font=f_main)
        mw, mh = mb[2] - mb[0], mb[3] - mb[1]

    # Render crisp text overlay to alpha layer so horizontal wipe is pixel-smooth
    pad = 40
    txt_layer = Image.new("RGBA", (mw + pad * 2, mh + pad * 2 + 56), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt_layer, "RGBA")
    # Soft backlit outer glow
    glow_layer = Image.new("RGBA", txt_layer.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer, "RGBA")
    gd.text((pad, pad), main_txt, font=f_main, fill=(145, 240, 255, int(alpha * 0.55)))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(7))
    txt_layer.alpha_composite(glow_layer)

    # Crisp dark drop shadow + sharp pure white display letters
    td.text((pad + 3, pad + 4), main_txt, font=f_main, fill=(0, 0, 0, int(alpha * 0.72)))
    td.text((pad, pad), main_txt, font=f_main, fill=(255, 255, 255, alpha))

    # Clip horizontally for signature Vizhi Veekura left-to-right wipe
    vis_w = max(8, int((mw + pad * 2) * reveal_p))
    wiped = txt_layer.crop((0, 0, vis_w, txt_layer.height))
    drift_y = int(lerp(6, -6, ease_in_out_quint(min(1.0, local_t / max(0.2, dur)))))
    dest_x = int(cx - mw // 2 - pad)
    dest_y = int(base_y - mh // 2 - pad + drift_y)
    canvas.alpha_composite(wiped, dest=(max(0, dest_x), max(0, dest_y)))

    # Secondary small italic phrase tucked cleanly below right/center after 0.18s
    if sub_txt and local_t > 0.15:
        sub_p = ease_out_cubic(min(1.0, (local_t - 0.15) / 0.35))
        sa = int(alpha * 0.92 * sub_p)
        sb = d_tmp.textbbox((0, 0), sub_txt, font=f_sub)
        sw = sb[2] - sb[0]
        sx = int(cx - sw // 2 + (w * 0.04 if layout_idx % 2 == 1 else 0))
        sy = int(base_y + mh // 2 + 16 + drift_y)
        d_tmp.text((sx + 2, sy + 2), sub_txt, font=f_sub, fill=(0, 0, 0, int(sa * 0.75)))
        d_tmp.text((sx, sy), sub_txt, font=f_sub, fill=(242, 248, 255, sa))


# ---------------------------------------------------------------------------
# 5. MASTER VIZHI-STYLE FULL SONG RENDERER (FFmpeg Rawvideo Pipe -> Zero Bloat)
# ---------------------------------------------------------------------------

def render_vizhi_style_hinglish_song(
    audio_mp3: str,
    lyrics_json: str,
    still_paths: List[str],
    output_mp4: str,
    fps: int = 24,
    target_size: Tuple[int, int] = (1280, 720),
    max_duration: Optional[float] = None,
) -> str:
    w, h = target_size
    with open(lyrics_json, "r", encoding="utf-8") as f:
        beats = json.load(f)

    # Probe exact song duration
    dur_probe = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", audio_mp3],
            text=True,
        ).strip()
    )
    total_dur = min(dur_probe, max_duration) if max_duration else dur_probe
    total_frames = int(round(total_dur * fps))

    print(f"🎬 [Vizhi-Style Song Engine] Precomputing graphic plates & stylizing {len(still_paths)} movie stills...")
    star_arcs = build_star_arcs_meta(w)
    moon_sprite = build_3d_moon_sprite(380)
    moon_blur = moon_sprite.resize((520, 520), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(10))
    sprocket_tile = build_sprocket_strip(86, h)
    arch_ov, chair_ov = build_cinema_hall_overlay(w, h)
    corner_mask = build_rounded_corner_mask(w, h, radius=24)
    assets = prepare_movie_stills(still_paths, w, h)
    stills = assets["stills"]
    couple_card = assets["couple_card"]

    # Base radial cyan gradient & stage glow LUTs (precomputed once!)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sky_dist = np.sqrt(((xx - w * 0.5) / (w * 0.58)) ** 2 + ((yy - h * 0.25) / (h * 0.65)) ** 2)
    sky_glow = np.clip(1.0 - sky_dist * 0.85, 0.0, 1.0) ** 1.4
    stage_dist = np.sqrt(((xx - w * 0.5) / (w * 0.48)) ** 2 + ((yy - h * 0.44) / (h * 0.52)) ** 2)
    stage_glow = np.clip(1.0 - stage_dist, 0.0, 1.0) ** 1.4
    horizon = np.clip((yy - h * 0.62) / (h * 0.38), 0.0, 1.0)

    # Teal Star-Trail Sky base + crimson lower horizon
    teal_base = np.zeros((h, w, 3), dtype=np.float32)
    teal_base[:, :, 0] = 6 + 18 * sky_glow + 88 * (horizon ** 1.6)
    teal_base[:, :, 1] = 44 + 145 * sky_glow * (1.0 - 0.7 * horizon)
    teal_base[:, :, 2] = 64 + 168 * sky_glow * (1.0 - 0.7 * horizon)
    teal_sky_pil = Image.fromarray(np.clip(teal_base, 0, 255).astype(np.uint8), "RGB")

    # Section timeline schedule matching Vizhi Veekura structure cleanly over Kaise Hua
    def get_world(t_sec: float) -> Tuple[str, int]:
        if t_sec < 21.0:
            return "intro_cinema_hall", 0
        if t_sec < 40.2:
            return "star_trail_sky", 0
        if t_sec < 58.2:
            return "moon_matte_window", 1
        if t_sec < 85.5:
            return "sprocket_neon_silhouette", 0
        if t_sec < 108.5:
            return "center_sepia_split", 2
        if t_sec < 131.5:
            return "star_trail_sky", 1
        if t_sec < 151.5:
            return "sprocket_gradient_scroll", 2
        if t_sec < 175.0:
            return "moon_matte_window", 2
        if t_sec < 205.5:
            return "sprocket_neon_silhouette", 1
        if t_sec < 230.0:
            return "center_sepia_split", 0
        return "outro_vinyl", 0

    neon_colors = [
        (20, 255, 118),   # emerald green
        (24, 128, 255),   # electric cobalt blue
        (215, 38, 255),   # royal violet magenta
        (16, 225, 210),   # neon cyan
    ]

    # Pre-clean beats (ignore bogus end-outro lines after 228s)
    clean_beats = [b for b in beats if float(b["start"]) < 228.5]

    temp_v = output_mp4 + ".video_only.mp4"
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-threads", "2",
        temp_v,
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    f_bodoni_sm = load_vizhi_font("bodoni", 26)
    f_bodoni_md = load_vizhi_font("bodoni", 38)
    f_bodoni_lg = load_vizhi_font("bodoni", 104)

    # Precompute 3 soft Gaussian stage bokeh orb sprites once (<1ms/frame paste!)
    bokeh_orbs = []
    for br in (36, 50, 66):
        sz_b = br * 4
        bo = Image.new("RGBA", (sz_b, sz_b), (0, 0, 0, 0))
        ImageDraw.Draw(bo, "RGBA").ellipse((sz_b // 2 - br, sz_b // 2 - br, sz_b // 2 + br, sz_b // 2 + br), fill=(255, 255, 255, 82))
        bokeh_orbs.append(bo.filter(ImageFilter.GaussianBlur(18)))

    beat_cursor = 0
    last_world = None
    world_enter_t = 0.0
    neon_idx = 0
    last_beat_id = -1

    try:
        for f_idx in range(total_frames):
            t = f_idx / float(fps)
            world, still_idx = get_world(t)
            if world != last_world:
                world_enter_t = t
                last_world = world

            # Locate current sung lyric beat
            while beat_cursor < len(clean_beats) and t > float(clean_beats[beat_cursor]["end"]):
                beat_cursor += 1
            cur_beat = None
            cur_beat_idx = -1
            if beat_cursor < len(clean_beats) and float(clean_beats[beat_cursor]["start"]) <= t <= float(clean_beats[beat_cursor]["end"]):
                cur_beat = clean_beats[beat_cursor]
                cur_beat_idx = beat_cursor
                if cur_beat_idx != last_beat_id:
                    last_beat_id = cur_beat_idx
                    neon_idx = (neon_idx + 1) % len(neon_colors)

            local_world_t = t - world_enter_t
            left_margin = 0

            # --- RENDER CHOSEN CODE-GENERATED WORLD ---
            if world == "intro_cinema_hall":
                # Subtle teal-graded vintage hall silhouettes over still 0
                arr_bg = colorize_neon_backdrop(stills[0]["lum_hc"], (18, 165, 190), stage_glow, w, h)
                frame = Image.fromarray(arr_bg, "RGB").filter(ImageFilter.GaussianBlur(4)).convert("RGBA")
                # Soft cyan proscenium arches + foreground theater seats + small romantic cutout
                frame.alpha_composite(arch_ov)
                sc_c = 0.56 + 0.04 * (t / 21.0)
                cw, ch = int(couple_card.width * sc_c), int(couple_card.height * sc_c)
                c_small = couple_card.resize((cw, ch), Image.Resampling.BILINEAR)
                frame.alpha_composite(c_small, (w // 2 - cw // 2, int(h * 0.44)))
                frame.alpha_composite(chair_ov)

                # Intro typography timeline (100% Vizhi Veekura Title Opening)
                d = ImageDraw.Draw(frame, "RGBA")
                if 1.5 <= t < 5.5:
                    a_i = int(255 * min(1.0, (t - 1.5) / 0.6) * min(1.0, (5.5 - t) / 0.6))
                    d.text((w // 2, int(h * 0.44)), "K A B I R   S I N G H", font=f_bodoni_sm, fill=(210, 248, 255, a_i), anchor="mm")
                    d.text((w // 2, int(h * 0.51)), "SHAHID KAPOOR  •  KIARA ADVANI", font=f_bodoni_sm, fill=(255, 255, 255, int(a_i * 0.85)), anchor="mm")
                elif 5.8 <= t < 10.2:
                    a_i = int(255 * min(1.0, (t - 5.8) / 0.6) * min(1.0, (10.2 - t) / 0.6))
                    d.text((w // 2, int(h * 0.46)), "A   V I S H A L   M I S H R A   M U S I C A L", font=f_bodoni_md, fill=(255, 255, 255, a_i), anchor="mm")
                    d.text((w // 2, int(h * 0.53)), "LYRICS : MANOJ MUNTASHIR", font=f_bodoni_sm, fill=(185, 242, 255, a_i), anchor="mm")
                elif 10.6 <= t < 20.8:
                    a_i = int(255 * min(1.0, (t - 10.6) / 0.8) * min(1.0, (20.8 - t) / 0.7))
                    d.text((w // 2 + 2, int(h * 0.34) + 3), "K A I S E", font=f_bodoni_lg, fill=(0, 30, 40, int(a_i * 0.8)), anchor="mm")
                    d.text((w // 2, int(h * 0.34)), "K A I S E", font=f_bodoni_lg, fill=(240, 252, 255, a_i), anchor="mm")
                    d.text((w // 2 + 2, int(h * 0.49) + 3), "H U A", font=f_bodoni_lg, fill=(0, 30, 40, int(a_i * 0.8)), anchor="mm")
                    d.text((w // 2, int(h * 0.49)), "H U A", font=f_bodoni_lg, fill=(240, 252, 255, a_i), anchor="mm")

            elif world == "star_trail_sky":
                frame = teal_sky_pil.copy().convert("RGBA")
                draw_rotating_star_trails(frame, t, star_arcs, int(w * 0.50), int(h * 0.22))

                # Animated glowing neon paint ribbons whipping across sky on new lines
                if cur_beat is not None:
                    bt = t - float(cur_beat["start"])
                    r_col = (255, 118, 68, 175) if cur_beat_idx % 2 == 0 else (85, 245, 130, 165)
                    draw_neon_paint_ribbon(frame, bt, r_col, seed=cur_beat_idx + 5)

                # Bottom theater seats + lower-center couple card silhouette
                sc_p = 0.50 + 0.04 * math.sin(t * 0.6)
                cw, ch = int(couple_card.width * sc_p), int(couple_card.height * sc_p)
                c_img = couple_card.resize((cw, ch), Image.Resampling.BILINEAR)
                frame.alpha_composite(chair_ov)
                frame.alpha_composite(c_img, (w // 2 - cw // 2, int(h * 0.50)))

            elif world == "moon_matte_window":
                frame = teal_sky_pil.copy().convert("RGBA")
                draw_rotating_star_trails(frame, t, star_arcs, int(w * 0.50), int(h * 0.22))

                # Floating tilted frosted grey matte window holding soft stylized movie frame
                mw, mh = int(w * 0.58), int(h * 0.52)
                card_src = stills[still_idx]["pil"].resize((mw, mh), Image.Resampling.BILINEAR)
                card_gray = ImageEnhance.Color(card_src).enhance(0.28)
                card_gray = ImageEnhance.Brightness(card_gray).enhance(0.76).convert("RGBA")
                cd = ImageDraw.Draw(card_gray, "RGBA")
                cd.rectangle((0, 0, mw - 1, mh - 1), outline=(225, 245, 255, 130), width=3)
                pan_x = int(math.sin(t * 0.8) * 18)
                frame.alpha_composite(card_gray, (w // 2 - mw // 2 + pan_x, int(h * 0.24)))

                # 3D cratered Moon drifting lower-left + giant out-of-focus foreground Moon sweeping right
                mx = int(-60 + (local_world_t * 14) % 180)
                frame.alpha_composite(moon_sprite, (mx, int(h * 0.56)))
                bx = int(w - 260 - math.sin(local_world_t * 0.65) * 90)
                frame.alpha_composite(moon_blur, (bx, int(h * 0.08)))

            elif world == "center_sepia_split":
                # Teal backdrop with central vertical monochrome sepia split pillar (`grid_ref_1` row 3 col 3)
                arr_t = colorize_neon_backdrop(stills[still_idx]["lum_hc"], (18, 175, 195), stage_glow, w, h)
                frame = Image.fromarray(arr_t, "RGB").convert("RGBA")
                # Vertical center sepia strip animated height
                strip_p = ease_out_cubic(min(1.0, local_world_t / 0.8))
                sw_s = int(w * 0.27)
                sh_s = max(10, int(h * strip_p))
                sx_s = (w - sw_s) // 2
                mono = ImageEnhance.Color(stills[still_idx]["pil"]).enhance(0.12)
                mono_crop = mono.crop((sx_s, 0, sx_s + sw_s, sh_s)).convert("RGBA")
                frame.alpha_composite(mono_crop, (sx_s, 0))
                ImageDraw.Draw(frame, "RGBA").line([(sx_s, 0), (sx_s, sh_s)], fill=(255, 255, 255, 110), width=2)
                ImageDraw.Draw(frame, "RGBA").line([(sx_s + sw_s, 0), (sx_s + sw_s, sh_s)], fill=(255, 255, 255, 110), width=2)

            elif world == "sprocket_neon_silhouette":
                left_margin = 86
                tint = neon_colors[neon_idx % len(neon_colors)]
                arr_n = colorize_neon_backdrop(stills[still_idx]["lum_hc"], tint, stage_glow, w, h)
                frame = Image.fromarray(arr_n, "RGB").convert("RGBA")
                # Soft dreamy Gaussian stage bokeh floodlights behind silhouetted couple
                for bi in range(6):
                    orb = bokeh_orbs[bi % 3]
                    bx = int(w * (0.28 + 0.11 * bi) + math.sin(t * 1.1 + bi) * 28) - orb.width // 2
                    by = int(h * (0.22 + 0.08 * (bi % 3)) + math.cos(t * 0.9 + bi) * 16) - orb.height // 2
                    frame.alpha_composite(orb, (max(0, min(w - orb.width, bx)), max(0, min(h - orb.height, by))))
                # Scrolling 35mm film sprocket strip on left edge
                sp_off = int((t * 130) % h)
                frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

            elif world == "sprocket_gradient_scroll":
                left_margin = 86
                # Smooth Cobalt -> Violet -> Teal gradient sky + star-trails + sweeping white ribbon
                grad = np.zeros((h, w, 3), dtype=np.float32)
                shift_c = 0.5 + 0.5 * math.sin(t * 0.45)
                grad[:, :, 0] = 24 + 98 * shift_c * sky_glow
                grad[:, :, 1] = 48 + 140 * (1.0 - shift_c) * sky_glow
                grad[:, :, 2] = 165 + 75 * sky_glow
                frame = Image.fromarray(np.clip(grad, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
                draw_rotating_star_trails(frame, t, star_arcs, int(w * 0.54), int(h * 0.24))
                if cur_beat is not None:
                    draw_neon_paint_ribbon(frame, t - float(cur_beat["start"]), (255, 255, 255, 195), seed=cur_beat_idx + 21)
                sp_off = int((t * 130) % h)
                frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

            else:
                # Outro Credits + Minimalist Spinning Vinyl End-Card (grid_ref_2 row 4 cols 2-3!)
                if t < total_dur - 5.5:
                    arr_end = colorize_neon_backdrop(stills[0]["lum_hc"], (18, 155, 185), stage_glow, w, h)
                    frame = Image.fromarray(arr_end, "RGB").filter(ImageFilter.GaussianBlur(3)).convert("RGBA")
                    ed = ImageDraw.Draw(frame, "RGBA")
                    a_e = int(255 * min(1.0, local_world_t / 0.8))
                    ed.text((w // 2, int(h * 0.38)), "K A I S E   H U A", font=f_bodoni_lg, fill=(245, 252, 255, a_e), anchor="mm")
                    ed.text((w // 2, int(h * 0.54)), "VISHAL MISHRA   •   MANOJ MUNTASHIR   •   KABIR SINGH", font=f_bodoni_sm, fill=(200, 240, 255, a_e), anchor="mm")
                else:
                    # Clean signature white spinning vinyl disc outro
                    frame = Image.new("RGBA", (w, h), (252, 252, 252, 255))
                    vd = ImageDraw.Draw(frame, "RGBA")
                    vx, vy, vr = w // 2, h // 2, 130
                    vd.ellipse((vx - vr, vy - vr, vx + vr, vy + vr), fill=(26, 26, 30, 255), outline=(60, 60, 66, 255), width=4)
                    for gr in (110, 92, 74):
                        vd.ellipse((vx - gr, vy - gr, vx + gr, vy + gr), outline=(55, 55, 62, 190), width=1)
                    vd.ellipse((vx - 40, vy - 40, vx + 40, vy + 40), fill=(225, 82, 48, 255))
                    vd.ellipse((vx - 9, vy - 9, vx + 9, vy + 9), fill=(252, 252, 252, 255))
                    # Spinning highlight wedge
                    sa = int((t * 140) % 360)
                    vd.arc((vx - 115, vy - 115, vx + 115, vy + 115), start=sa, end=sa + 45, fill=(220, 220, 230, 120), width=4)

            # --- LAYER SYNCHRONIZED HINGLISH KINETIC LYRICS ---
            if world not in ("intro_cinema_hall", "outro_vinyl") and cur_beat is not None:
                bt = t - float(cur_beat["start"])
                bdur = float(cur_beat["end"]) - float(cur_beat["start"])
                draw_vizhi_hinglish_lyric(
                    frame,
                    str(cur_beat["main"]),
                    str(cur_beat.get("sub", "")),
                    bt,
                    bdur,
                    layout_idx=cur_beat_idx,
                    left_margin_px=left_margin,
                )

            # --- FILM BURN / CORAL FLASH ON WORLD TRANSITIONS ---
            out_rgb = np.array(frame.convert("RGB"), dtype=np.float32)
            if local_world_t < 0.45 and t > 2.0:
                p_fl = 1.0 - (local_world_t / 0.45)
                if world == "sprocket_neon_silhouette":
                    # Golden amber light-leak burn matching trans_ref_2 row 3 cols 2-3!
                    out_rgb[:, :, 0] += p_fl * 185.0
                    out_rgb[:, :, 1] += p_fl * 115.0
                    out_rgb[:, :, 2] += p_fl * 22.0
                else:
                    # Soft coral-rose / white flash matching trans_ref_1 row 4 col 6!
                    out_rgb[:, :, 0] += p_fl * 125.0
                    out_rgb[:, :, 1] += p_fl * 78.0
                    out_rgb[:, :, 2] += p_fl * 78.0

            # Apply Vizhi Veekura signature rounded CRT/cinema corners
            out_rgb *= corner_mask
            out_u8 = np.clip(out_rgb, 0, 255).astype(np.uint8)
            proc.stdin.write(out_u8.tobytes())

            del frame, out_rgb, out_u8
            if f_idx % 48 == 0:
                gc.collect()
    finally:
        if proc.stdin:
            try:
                proc.stdin.close()
            except Exception:
                pass
        proc.wait()

    print(f"🎵 [Vizhi-Style Song Engine] Muxing original audio into -> {output_mp4}...")
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", temp_v,
            "-i", audio_mp3,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart",
            output_mp4,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if os.path.exists(temp_v):
        try:
            os.remove(temp_v)
        except Exception:
            pass
    gc.collect()
    return output_mp4
