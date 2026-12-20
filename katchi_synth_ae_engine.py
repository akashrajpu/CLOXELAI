#!/usr/bin/env python3
"""
katchi_synth_ae_engine.py — Katchi Sera Y2K Synth-Pop Glass & Solar-Aura AE Engine
===================================================================================
Built specifically for Sai Abhyankkar's "Katchi Sera" (distinct aesthetic from prior
engines: frosted ice-cyan/rose glassmorphism, molten solar-disc silhouettes, emerald
brass parlor portals, Y2K perspective vapor-grids, chrome duotone panoramas, and live
24-band audio-reactive synth equalizers).

Audio-locked 1:1 to `audio_trimmed.mp3` (0.0s .. 176.5s @ 24fps, 1280x720):
  - 0.0s .. 29.0s : Pure clean music-video footage (zero fake text overlays)
  - 29.0s .. 61.5s : Verse 1 + Chorus (calm scenic AE chapters, voice-locked Hinglish lyrics)
  - 61.5s .. 99.2s : Instrumental Dance Groove (AE synth frames + real MV insert windows)
  - 99.2s .. 154.5s: Verse 2 + Finale Hook (calm AE chapters, dual hero cutouts + parallax)
  - 154.5s .. 172.0s: Outro synth groove with real MV showcase inside frosted AE glass
  - 172.0s .. 176.5s: Frosted glass vinyl signature end-card + smooth audio fadeout
"""

import json
import math
import os
import subprocess
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

import motion_ae_runtime as mae

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ASSETS_DIR = (
    "/Users/mrakash/.gemini/antigravity/brain/5f8dd979-890e-459f-be50-1b375fed88e9/scratch/vu23_song"
)

# ---------------------------------------------------------------------------
# Color Palettes (Strictly Katchi Sera Y2K Synth-Pop / Solar / Glass / Brass)
# ---------------------------------------------------------------------------
PALETTES = {
    "solar_aura": {
        "bg0": (7, 4, 5),
        "bg1": (36, 12, 10),
        "sun_top": (255, 224, 118),
        "sun_bot": (245, 72, 28),
        "accent": (255, 196, 84),
        "secondary": (255, 98, 128),
        "text_sub": (255, 214, 122),
    },
    "ice_rose_glass": {
        "bg0": (8, 34, 48),
        "bg1": (16, 78, 102),
        "accent": (124, 236, 255),
        "secondary": (255, 128, 176),
        "glass": (195, 245, 255, 36),
        "text_sub": (148, 240, 255),
    },
    "emerald_parlor": {
        "bg0": (7, 34, 26),
        "bg1": (18, 72, 54),
        "accent": (236, 188, 86),
        "secondary": (255, 114, 134),
        "text_sub": (245, 206, 112),
    },
    "synth_card": {
        "bg0": (14, 10, 34),
        "bg1": (44, 16, 66),
        "accent": (94, 242, 255),
        "secondary": (255, 92, 168),
        "text_sub": (255, 152, 214),
    },
    "retro_horizon": {
        "bg0": (10, 12, 38),
        "bg1": (38, 14, 54),
        "accent": (255, 110, 182),
        "secondary": (102, 244, 255),
        "text_sub": (128, 242, 255),
    },
    "chrome_duotone": {
        "bg0": (12, 24, 34),
        "bg1": (32, 48, 66),
        "accent": (255, 166, 98),
        "secondary": (128, 234, 255),
        "text_sub": (255, 205, 145),
    },
}

_FONT_CACHE: Dict[Tuple[int, str], ImageFont.ImageFont] = {}
_BG_GRAD_CACHE: Dict[Tuple[int, int, Tuple[int, int, int], Tuple[int, int, int], str], Image.Image] = {}


def _ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, float(x)))
    return 1.0 - (1.0 - x) ** 3


def _ease_in_out_sine(x: float) -> float:
    x = max(0.0, min(1.0, float(x)))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def load_katchi_font(size: int, style: str = "bold") -> ImageFont.ImageFont:
    key = (max(10, int(size)), style)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    if style == "condensed":
        cands = [
            "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf",
            "/System/Library/Fonts/Supplemental/Impact.ttf",
            os.path.join(REPO_DIR, "fonts", "CarbonBlock.ttf"),
        ]
    elif style == "italic":
        cands = [
            "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            os.path.join(REPO_DIR, "fonts", "Arial.ttf"),
        ]
    else:
        cands = [
            "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            os.path.join(REPO_DIR, "fonts", "Arial.ttf"),
        ]
    for p in cands:
        if os.path.exists(p):
            try:
                f = ImageFont.truetype(p, key[0])
                _FONT_CACHE[key] = f
                return f
            except Exception:
                pass
    f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def _grad_bg(w: int, h: int, c0: Tuple[int, int, int], c1: Tuple[int, int, int], mode: str = "radial") -> Image.Image:
    key = (w, h, c0, c1, mode)
    if key in _BG_GRAD_CACHE:
        return _BG_GRAD_CACHE[key].copy()
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if mode == "radial":
        dx = (xx / max(1, w) - 0.5) * 1.45
        dy = (yy / max(1, h) - 0.42) * 1.45
        t = np.clip(1.0 - np.sqrt(dx * dx + dy * dy), 0.0, 1.0)
    else:
        t = np.clip(1.0 - yy / max(1, h), 0.0, 1.0)
    rgb = np.zeros((h, w, 3), dtype=np.uint8)
    for c in range(3):
        rgb[:, :, c] = np.clip(c0[c] + (c1[c] - c0[c]) * t, 0, 255).astype(np.uint8)
    im = Image.fromarray(rgb, mode="RGB")
    if len(_BG_GRAD_CACHE) > 24:
        _BG_GRAD_CACHE.clear()
    _BG_GRAD_CACHE[key] = im
    return im.copy()


def _load_clean_cutout(path: str, rim_rgb: Tuple[int, int, int] = (255, 220, 160)) -> Image.Image:
    """Loads pre-cleaned solo RGBA cutout, trims minor white edge halo & softly feathers 1px perimeter."""
    im = Image.open(path).convert("RGBA")
    r, g, b, a = im.split()
    # Gentle 1px erode-and-blur alpha smoothing removes jagged matting halo cleanly
    a_min = a.filter(ImageFilter.MinFilter(3))
    a_smooth = Image.blend(a, a_min, 0.35).filter(ImageFilter.GaussianBlur(0.6))
    im.putalpha(a_smooth)
    # Add soft studio rim tint subtly inside edges
    rim = Image.new("RGBA", im.size, rim_rgb + (0,))
    edge = ImageChops.subtract(a_smooth.filter(ImageFilter.MaxFilter(3)), a_smooth)
    rim.putalpha(edge.point(lambda v: int(v * 0.25)))
    im = Image.alpha_composite(im, rim)
    return im


def _extract_audio_envelopes(audio_path: str, fps: int, total_frames: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    Extracts per-frame overall RMS energy [0..1] and low-mid punch [0..1] directly from
    trimmed MP3 so visuals groove cleanly 1-to-1 with Katchi Sera's drums and synth bass.
    """
    sr = 2400
    cmd = ["ffmpeg", "-v", "error", "-i", audio_path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"]
    raw = subprocess.check_output(cmd)
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    spf = max(1, sr // fps)
    env = np.zeros(total_frames, dtype=np.float32)
    bass = np.zeros(total_frames, dtype=np.float32)
    for idx in range(total_frames):
        s0 = idx * spf
        s1 = min(len(samples), s0 + spf)
        if s1 > s0:
            chunk = samples[s0:s1]
            env[idx] = float(np.sqrt(np.mean(chunk * chunk)))
            # Smooth consecutive difference inverse gives low-end weight
            if len(chunk) >= 4:
                low = 0.5 * (chunk[:-1] + chunk[1:])
                bass[idx] = float(np.sqrt(np.mean(low * low)))
    def _norm(arr: np.ndarray) -> np.ndarray:
        p96 = float(np.percentile(arr, 96)) if len(arr) else 1.0
        p96 = max(p96, 1e-4)
        out = np.clip(arr / p96, 0.0, 1.0)
        # Temporal EMA smoothing so movement feels fluid, never jittery
        smoothed = np.zeros_like(out)
        val = 0.0
        for i, v in enumerate(out):
            val = 0.68 * val + 0.32 * float(v)
            smoothed[i] = val
        return smoothed
    return _norm(env), _norm(bass)


def _cover_crop(img: Image.Image, target_w: int, target_h: int, pan_x: float = 0.5, pan_y: float = 0.5, zoom: float = 1.0) -> Image.Image:
    sw, sh = img.size
    if sw <= 0 or sh <= 0:
        return Image.new("RGB", (target_w, target_h), (12, 16, 24))
    scale = max(target_w / sw, target_h / sh) * max(1.0, zoom)
    nw, nh = max(target_w, int(sw * scale)), max(target_h, int(sh * scale))
    resized = img.resize((nw, nh), Image.Resampling.BILINEAR)
    max_ox = max(0, nw - target_w)
    max_oy = max(0, nh - target_h)
    ox = int(max_ox * max(0.0, min(1.0, pan_x)))
    oy = int(max_oy * max(0.0, min(1.0, pan_y)))
    return resized.crop((ox, oy, ox + target_w, oy + target_h))


def _composite_glass_card(
    base_rgba: Image.Image,
    inner_rgb: Image.Image,
    box: Tuple[int, int, int, int],
    border_rgb: Tuple[int, int, int],
    radius: int = 18,
    blur_back: bool = True,
    shadow_alpha: int = 115,
) -> Image.Image:
    """Places a sleek frosted-glass rounded card frame onto base_rgba."""
    x0, y0, x1, y1 = box
    cw, ch = max(4, x1 - x0), max(4, y1 - y0)
    mask = Image.new("L", (cw, ch), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=radius, fill=255)

    # Soft drop shadow
    shadow = Image.new("RGBA", (cw + 24, ch + 24), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((12, 14, cw + 11, ch + 13), radius=radius, fill=(0, 0, 0, shadow_alpha))
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    base_rgba.paste(shadow, (x0 - 12, y0 - 8), shadow)

    # Inner content fitted with optional subtle specular top sheen
    card = inner_rgb.resize((cw, ch), Image.Resampling.BILINEAR).convert("RGBA")
    sheen = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    shd = ImageDraw.Draw(sheen)
    shd.polygon([(0, 0), (cw, 0), (int(cw * 0.45), ch), (0, ch)], fill=(255, 255, 255, 20))
    shd.rounded_rectangle((1, 1, cw - 2, ch - 2), radius=radius, outline=border_rgb + (215,), width=2)
    shd.rounded_rectangle((4, 4, cw - 5, ch - 5), radius=max(4, radius - 3), outline=(255, 255, 255, 65), width=1)
    card = Image.alpha_composite(card, sheen)
    base_rgba.paste(card, (x0, y0), mask)
    return base_rgba


def _paste_cutout_clean(
    canvas_rgba: Image.Image,
    cutout_rgba: Optional[Image.Image],
    cx_frac: float,
    bottom_frac: float = 1.0,
    height_frac: float = 0.78,
    glow_rgb: Optional[Tuple[int, int, int]] = None,
    tilt_deg: float = 0.0,
) -> Image.Image:
    """Safely places cutout inside screen bounds without clipping head or horizontal borders."""
    if cutout_rgba is None:
        return canvas_rgba
    w, h = canvas_rgba.size
    cw, ch = cutout_rgba.size
    if cw <= 0 or ch <= 0:
        return canvas_rgba

    target_h = max(40, int(h * min(0.88, height_frac)))
    target_w = max(20, int(cw * (target_h / ch)))
    # Ensure width stays within 46% of screen so cutout never overflows left/right
    if target_w > int(w * 0.46):
        scale = (w * 0.46) / target_w
        target_w = int(target_w * scale)
        target_h = int(target_h * scale)

    spr = cutout_rgba.resize((target_w, target_h), Image.Resampling.BILINEAR)
    if abs(tilt_deg) > 0.25:
        spr = spr.rotate(tilt_deg, resample=Image.Resampling.BILINEAR, expand=True)

    sw, sh = spr.size
    margin_x = int(w * 0.04)
    cx = int(w * cx_frac)
    x0 = max(margin_x, min(w - margin_x - sw, cx - sw // 2))
    # Guarantee headroom >= 6% so hair/head never hits top bar
    y_bot = int(h * bottom_frac)
    y0 = max(int(h * 0.06), y_bot - sh)

    if glow_rgb is not None:
        a_ch = spr.split()[3]
        gl = Image.new("RGBA", spr.size, glow_rgb + (0,))
        gl.putalpha(a_ch.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.55)))
        canvas_rgba.alpha_composite(gl, (x0 - 4, y0 - 2))

    # Crisp soft depth drop-shadow behind cutout
    sh_a = spr.split()[3].filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.42))
    sh_img = Image.new("RGBA", spr.size, (0, 0, 0, 0))
    sh_img.putalpha(sh_a)
    canvas_rgba.alpha_composite(sh_img, (min(w - sw, x0 + 10), min(h - sh, y0 + 8)))
    canvas_rgba.alpha_composite(spr, (x0, y0))
    return canvas_rgba


def _draw_equalizer_ribbon(
    canvas_rgba: Image.Image,
    energy: float,
    bass: float,
    t: float,
    accent_rgb: Tuple[int, int, int],
    sec_rgb: Tuple[int, int, int],
    x_center_frac: float = 0.5,
    y_base_frac: float = 0.955,
    width_frac: float = 0.34,
    bars: int = 24,
) -> None:
    w, h = canvas_rgba.size
    d = ImageDraw.Draw(canvas_rgba, "RGBA")
    total_w = float(w) * width_frac
    step = total_w / max(1, bars)
    bw = max(2, int(step * 0.56))
    x_start = w * x_center_frac - (step * (bars - 1) + bw) * 0.5
    y_base = int(h * y_base_frac)
    for i in range(bars):
        dist = abs((i / max(1, bars - 1)) - 0.5) * 2.0
        wave = 0.45 + 0.55 * abs(math.sin(t * 7.2 + i * 0.52))
        amp = (0.28 + 0.72 * (energy * 0.65 + bass * 0.35)) * (1.05 - 0.42 * dist) * wave
        bh = max(3, int(h * 0.044 * amp))
        bx = int(x_start + i * step)
        c = accent_rgb if i % 2 == 0 else sec_rgb
        d.rounded_rectangle((bx, y_base - bh, bx + bw, y_base), radius=2, fill=c + (210,))


def _draw_safe_lyrics_overlay(
    canvas_rgba: Image.Image,
    main_line: str,
    sub_line: str,
    local_p: float,
    accent_rgb: Tuple[int, int, int],
    sub_rgb: Tuple[int, int, int],
    energy: float,
    align: str = "center",
) -> None:
    """
    Renders voice-locked Tamil-Hinglish lyrics inside frosted translucent pills with strict
    left/right margin safety (<=76% frame width) and zero bottom edge clipping.
    """
    if not (main_line or "").strip():
        return
    w, h = canvas_rgba.size
    d = ImageDraw.Draw(canvas_rgba, "RGBA")
    fade = min(1.0, local_p / 0.14) if local_p < 0.14 else (min(1.0, (1.0 - local_p) / 0.12) if local_p > 0.88 else 1.0)
    alpha = int(255 * max(0.0, min(1.0, fade)))
    if alpha <= 8:
        return

    max_text_w = int(w * 0.76)
    fsize = int(h * 0.068)
    font_m = load_katchi_font(fsize, "bold")
    while fsize > int(h * 0.036):
        bb = d.textbbox((0, 0), main_line, font=font_m)
        if (bb[2] - bb[0]) <= max_text_w:
            break
        fsize -= 2
        font_m = load_katchi_font(fsize, "bold")

    m_bb = d.textbbox((0, 0), main_line, font=font_m)
    mw, mh = m_bb[2] - m_bb[0], m_bb[3] - m_bb[1]

    sub_font = load_katchi_font(max(14, int(fsize * 0.56)), "italic")
    sw, sh = 0, 0
    if sub_line:
        sf_sz = max(14, int(fsize * 0.56))
        while sf_sz > int(h * 0.024):
            sb = d.textbbox((0, 0), sub_line, font=sub_font)
            if (sb[2] - sb[0]) <= max_text_w:
                break
            sf_sz -= 1
            sub_font = load_katchi_font(sf_sz, "italic")
        sb = d.textbbox((0, 0), sub_line, font=sub_font)
        sw, sh = sb[2] - sb[0], sb[3] - sb[1]

    pad_x = int(w * 0.024)
    pad_y = int(h * 0.017)
    box_w = min(int(w * 0.86), max(mw, sw) + pad_x * 2)
    gap = int(h * 0.012) if sub_line else 0
    box_h = mh + (sh + gap if sub_line else 0) + pad_y * 2

    slide_y = int((1.0 - _ease_out_cubic(min(1.0, local_p / 0.18))) * h * 0.022)
    if align == "left":
        cx = int(w * 0.30)
    elif align == "right":
        cx = int(w * 0.70)
    else:
        cx = w // 2
    cx = max(box_w // 2 + int(w * 0.04), min(w - box_w // 2 - int(w * 0.04), cx))

    y_bot = int(h * 0.868) + slide_y
    x0 = cx - box_w // 2
    y0 = max(int(h * 0.54), y_bot - box_h)

    # Frosted dark glass pill backing
    d.rounded_rectangle(
        (x0, y0, x0 + box_w, y0 + box_h),
        radius=int(h * 0.024),
        fill=(8, 12, 20, int(168 * (alpha / 255.0))),
        outline=accent_rgb + (int((145 + 65 * energy) * (alpha / 255.0)),),
        width=2,
    )
    # Main lyric line
    mx = cx - mw // 2 - m_bb[0]
    my = y0 + pad_y - m_bb[1]
    d.text((mx + 2, my + 2), main_line, font=font_m, fill=(0, 0, 0, int(185 * (alpha / 255.0))))
    d.text((mx, my), main_line, font=font_m, fill=(250, 252, 255, alpha))

    if sub_line:
        sx = cx - sw // 2 - sb[0]
        sy = y0 + pad_y + mh + gap - sb[1]
        d.text((sx + 1, sy + 1), sub_line, font=sub_font, fill=(0, 0, 0, int(170 * (alpha / 255.0))))
        d.text((sx, sy), sub_line, font=sub_font, fill=sub_rgb + (alpha,))


# ---------------------------------------------------------------------------
# 6 Distinct Katchi Sera Y2K Synth-Pop / Solar-Aura / Glass FX Templates
# ---------------------------------------------------------------------------

def fx_katchi_solar_disc_silhouette(
    w: int, h: int, t: float, p: float,
    cut_rgba: Optional[Image.Image], raw_rgb: Optional[Image.Image],
    bg_text: str, headline: str, year: str, lyric: str,
    seed: int, repo: Dict[str, Any],
    sub_lyric: str = "", energy: float = 0.5, bass: float = 0.5, mv_rgb: Optional[Image.Image] = None,
) -> Image.Image:
    """Obsidian stage with molten glowing outrun solar disc, horizontal synth cuts & cutout parallax."""
    pal = PALETTES["solar_aura"]
    canvas = _grad_bg(w, h, pal["bg0"], pal["bg1"], mode="radial").convert("RGBA")

    # Background translucent MV/still panorama behind solar aura
    src_bg = mv_rgb or raw_rgb
    if src_bg is not None:
        bg_still = _cover_crop(src_bg, w, h, pan_x=0.35 + 0.30 * p, pan_y=0.45, zoom=1.08)
        bg_still = ImageEnhance.Color(bg_still).enhance(1.15)
        bg_still = bg_still.filter(ImageFilter.GaussianBlur(4))
        bg_rgba = bg_still.convert("RGBA")
        bg_rgba.putalpha(68)
        canvas = Image.alpha_composite(canvas, bg_rgba)

    d = ImageDraw.Draw(canvas, "RGBA")
    # Glowing solar disc anchored right-center or left-center depending on seed
    sun_on_right = (seed % 2 == 0)
    scx = int(w * (0.64 if sun_on_right else 0.36))
    scy = int(h * 0.43)
    srad = int(h * (0.31 + 0.025 * bass))

    # Outer solar corona glow
    corona = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(corona, "RGBA")
    cd.ellipse((scx - int(srad * 1.35), scy - int(srad * 1.35), scx + int(srad * 1.35), scy + int(srad * 1.35)),
               fill=(255, 118, 28, int(65 + 45 * energy)))
    corona = corona.filter(ImageFilter.GaussianBlur(24))
    canvas = Image.alpha_composite(canvas, corona)
    d = ImageDraw.Draw(canvas, "RGBA")

    # Solar disc body + synthwave horizontal horizon stripes in lower half
    sun_box = (scx - srad, scy - srad, scx + srad, scy + srad)
    d.ellipse(sun_box, fill=pal["sun_top"] + (245,))
    # Warm coral gradient overlay on lower sun arc
    for k in range(8):
        yk = scy + int(k * (srad * 0.115))
        thick = max(2, int(h * (0.006 + k * 0.0022)))
        if yk + thick < scy + srad:
            d.rectangle((scx - srad - 4, yk, scx + srad + 4, yk + thick), fill=pal["bg0"] + (215,))

    # Subtle mirrored horizon stage floor line
    hy = int(h * 0.74)
    d.line((int(w * 0.06), hy, int(w * 0.94), hy), fill=pal["accent"] + (115,), width=2)

    # Big faint editorial backdrop word tucked strictly behind cutout side
    ghost = (bg_text or "KATCHI").upper()
    gf = load_katchi_font(int(h * 0.21), "condensed")
    gb = d.textbbox((0, 0), ghost, font=gf)
    gx = int(w * (0.72 if sun_on_right else 0.28) - (gb[2] - gb[0]) * 0.5)
    gx = max(int(w * 0.04), min(w - (gb[2] - gb[0]) - int(w * 0.04), gx))
    d.text((gx, int(h * 0.09)), ghost, font=gf, fill=(255, 205, 118, 28))

    # Optional clean inset card opposite cutout
    card_src = mv_rgb or raw_rgb
    if card_src is not None:
        cw_card, ch_card = int(w * 0.34), int(h * 0.38)
        cx_card = int(w * (0.06 if not sun_on_right else 0.07))
        if not sun_on_right:
            cx_card = int(w * 0.59)
        cy_card = int(h * 0.22 + math.sin(t * 1.4) * h * 0.014)
        crop_card = _cover_crop(card_src, cw_card, ch_card, pan_x=0.5 + 0.18 * math.sin(p * math.pi), zoom=1.10)
        _composite_glass_card(canvas, crop_card, (cx_card, cy_card, cx_card + cw_card, cy_card + ch_card), pal["accent"], radius=16)

    # Z-Depth Cutout foreground
    cut_cx = 0.72 if sun_on_right else 0.28
    _paste_cutout_clean(canvas, cut_rgba, cx_frac=cut_cx + (0.018 * (p - 0.5)), bottom_frac=0.98, height_frac=0.80, glow_rgb=pal["accent"])

    _draw_equalizer_ribbon(canvas, energy, bass, t, pal["accent"], pal["secondary"])
    _draw_safe_lyrics_overlay(canvas, lyric, sub_lyric, p, pal["accent"], pal["text_sub"], energy)
    return canvas.convert("RGB")


def fx_katchi_ice_rose_glass_aquarium(
    w: int, h: int, t: float, p: float,
    cut_rgba: Optional[Image.Image], raw_rgb: Optional[Image.Image],
    bg_text: str, headline: str, year: str, lyric: str,
    seed: int, repo: Dict[str, Any],
    sub_lyric: str = "", energy: float = 0.5, bass: float = 0.5, mv_rgb: Optional[Image.Image] = None,
) -> Image.Image:
    """Ice-cyan & pastel rose frosted glass aquarium with floating prism windows & parallax cutout."""
    pal = PALETTES["ice_rose_glass"]
    canvas = _grad_bg(w, h, pal["bg0"], pal["bg1"], mode="radial").convert("RGBA")

    src_bg = raw_rgb or mv_rgb
    if src_bg is not None:
        calm_pan = (0.20 + 0.60 * _ease_in_out_sine(p)) if (seed % 2 == 0) else (0.80 - 0.60 * _ease_in_out_sine(p))
        bg_still = _cover_crop(src_bg, w, h, pan_x=calm_pan, zoom=1.10)
        bg_still = bg_still.filter(ImageFilter.GaussianBlur(7))
        bg_a = bg_still.convert("RGBA")
        bg_a.putalpha(82)
        canvas = Image.alpha_composite(canvas, bg_a)

    d = ImageDraw.Draw(canvas, "RGBA")
    # Floating luminous rose/cyan aquarium orbs
    for i in range(7):
        bx = int(w * ((0.12 + 0.14 * i + t * (0.015 if i % 2 == 0 else -0.012)) % 1.0))
        by = int(h * ((0.78 - t * (0.04 + 0.012 * (i % 3)) + i * 0.19) % 1.0))
        rad = int(h * (0.025 + 0.014 * (i % 3)))
        col = pal["accent"] if i % 2 == 0 else pal["secondary"]
        d.ellipse((bx - rad, by - rad, bx + rad, by + rad), outline=col + (110,), width=2)

    # Glass Aquarium Prism Frame in center-left / center-right
    right_cut = (seed % 2 == 0)
    card_src = mv_rgb or raw_rgb
    if card_src is not None:
        cw_c, ch_c = int(w * 0.44), int(h * 0.48)
        x0 = int(w * (0.07 if right_cut else 0.49))
        y0 = int(h * 0.17 + math.cos(t * 1.2) * h * 0.015)
        inner = _cover_crop(card_src, cw_c, ch_c, pan_x=0.5, zoom=1.06 + 0.05 * p)
        _composite_glass_card(canvas, inner, (x0, y0, x0 + cw_c, y0 + ch_c), pal["accent"], radius=22)

        # Tiny secondary glass chip above/overlapping corner
        sw_c, sh_c = int(w * 0.18), int(h * 0.18)
        sx0 = x0 + cw_c - int(sw_c * 0.45) if right_cut else x0 - int(sw_c * 0.35)
        sy0 = int(h * 0.10)
        sx0 = max(int(w * 0.04), min(w - sw_c - int(w * 0.04), sx0))
        _composite_glass_card(canvas, _cover_crop(card_src, sw_c, sh_c, pan_x=0.35, pan_y=0.35, zoom=1.22),
                              (sx0, sy0, sx0 + sw_c, sy0 + sh_c), pal["secondary"], radius=14)

    # Ghost watermark text tucked neatly behind foreground cutout
    gf = load_katchi_font(int(h * 0.17), "condensed")
    d = ImageDraw.Draw(canvas, "RGBA")
    ghost = (bg_text or "KATCHI").upper()
    gb = d.textbbox((0, 0), ghost, font=gf)
    tx = int(w * (0.74 if right_cut else 0.25) - (gb[2] - gb[0]) * 0.5)
    tx = max(int(w * 0.04), min(w - (gb[2] - gb[0]) - int(w * 0.04), tx))
    d.text((tx, int(h * 0.09)), ghost, font=gf, fill=pal["accent"] + (34,))

    # Foreground hero cutout
    _paste_cutout_clean(canvas, cut_rgba, cx_frac=(0.74 if right_cut else 0.25), bottom_frac=0.98, height_frac=0.81, glow_rgb=pal["secondary"])

    _draw_equalizer_ribbon(canvas, energy, bass, t, pal["accent"], pal["secondary"])
    _draw_safe_lyrics_overlay(canvas, lyric, sub_lyric, p, pal["accent"], pal["text_sub"], energy)
    return canvas.convert("RGB")


def fx_katchi_emerald_parlor_split_magazine(
    w: int, h: int, t: float, p: float,
    cut_rgba: Optional[Image.Image], raw_rgb: Optional[Image.Image],
    bg_text: str, headline: str, year: str, lyric: str,
    seed: int, repo: Dict[str, Any],
    sub_lyric: str = "", energy: float = 0.5, bass: float = 0.5, mv_rgb: Optional[Image.Image] = None,
) -> Image.Image:
    """Vintage emerald velvet & brushed antique brass split portal + slow studio cutout."""
    pal = PALETTES["emerald_parlor"]
    canvas = _grad_bg(w, h, pal["bg0"], pal["bg1"], mode="radial").convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")

    # Subtle geometric diamond filigree dots on background
    step = int(h * 0.13)
    dr = max(1, int(h * 0.0025))
    for gx in range(step // 2, w, step):
        for gy in range(step // 2, h, step):
            d.ellipse((gx - dr, gy - dr, gx + dr, gy + dr), fill=pal["accent"] + (36,))

    # Left / Right emerald brass portal card
    portal_left = (seed % 2 == 0)
    card_src = mv_rgb or raw_rgb
    px0 = int(w * (0.06 if portal_left else 0.50))
    py0 = int(h * 0.13)
    pw, ph = int(w * 0.44), int(h * 0.56)
    if card_src is not None:
        inner = _cover_crop(card_src, pw, ph, pan_x=0.45 + 0.12 * p, zoom=1.08)
        _composite_glass_card(canvas, inner, (px0, py0, px0 + pw, py0 + ph), pal["accent"], radius=28)

    # Top thin brass studio pill header (safe inside margins, sleek editorial look)
    d = ImageDraw.Draw(canvas, "RGBA")
    hdr = (headline or "KATCHI SERA  //  SAI ABHYANKKAR").upper()[:34]
    hf = load_katchi_font(int(h * 0.026), "bold")
    hb = d.textbbox((0, 0), hdr, font=hf)
    hw, hh = hb[2] - hb[0], hb[3] - hb[1]
    hx0 = int(w * 0.06) if portal_left else int(w * 0.94 - hw - 28)
    hy0 = int(h * 0.05)
    d.rounded_rectangle((hx0, hy0, hx0 + hw + 28, hy0 + hh + 14), radius=99,
                        fill=(10, 28, 22, 185), outline=pal["accent"] + (180,), width=1)
    d.text((hx0 + 14, hy0 + 7 - hb[1]), hdr, font=hf, fill=pal["accent"] + (235,))

    # Hero Cutout opposite portal
    _paste_cutout_clean(canvas, cut_rgba, cx_frac=(0.73 if portal_left else 0.27), bottom_frac=0.98, height_frac=0.82, glow_rgb=pal["accent"])

    _draw_equalizer_ribbon(canvas, energy, bass, t, pal["accent"], pal["secondary"])
    _draw_safe_lyrics_overlay(canvas, lyric, sub_lyric, p, pal["accent"], pal["text_sub"], energy)
    return canvas.convert("RGB")


def fx_katchi_kinetic_synth_waveform_card(
    w: int, h: int, t: float, p: float,
    cut_rgba: Optional[Image.Image], raw_rgb: Optional[Image.Image],
    bg_text: str, headline: str, year: str, lyric: str,
    seed: int, repo: Dict[str, Any],
    sub_lyric: str = "", energy: float = 0.5, bass: float = 0.5, mv_rgb: Optional[Image.Image] = None,
) -> Image.Image:
    """Twilight synth-indigo & neon magenta holographic vinyl/waveform player stage."""
    pal = PALETTES["synth_card"]
    canvas = _grad_bg(w, h, pal["bg0"], pal["bg1"], mode="radial").convert("RGBA")

    src_bg = raw_rgb or mv_rgb
    if src_bg is not None:
        bg_still = _cover_crop(src_bg, w, h, pan_x=0.5, zoom=1.08 + 0.06 * p).filter(ImageFilter.GaussianBlur(8))
        bg_a = bg_still.convert("RGBA")
        bg_a.putalpha(72)
        canvas = Image.alpha_composite(canvas, bg_a)

    d = ImageDraw.Draw(canvas, "RGBA")
    # Rotating holographic vinyl orbital ring in center-back
    vx, vy = int(w * (0.34 if seed % 2 == 0 else 0.66)), int(h * 0.43)
    vrad = int(h * 0.27)
    ang = (t * 48.0) % 360.0
    d.ellipse((vx - vrad, vy - vrad, vx + vrad, vy + vrad), outline=pal["secondary"] + (130,), width=3)
    d.arc((vx - int(vrad * 1.14), vy - int(vrad * 1.14), vx + int(vrad * 1.14), vy + int(vrad * 1.14)),
          start=int(ang), end=int(ang + 150), fill=pal["accent"] + (190,), width=4)

    card_src = mv_rgb or raw_rgb
    if card_src is not None:
        cw_c, ch_c = int(w * 0.38), int(h * 0.42)
        cx0 = vx - cw_c // 2
        cy0 = vy - ch_c // 2 + int(math.sin(t * 1.6) * h * 0.012)
        _composite_glass_card(canvas, _cover_crop(card_src, cw_c, ch_c, pan_x=0.5, zoom=1.10),
                              (cx0, cy0, cx0 + cw_c, cy0 + ch_c), pal["secondary"], radius=20)

    _paste_cutout_clean(canvas, cut_rgba, cx_frac=(0.74 if seed % 2 == 0 else 0.26), bottom_frac=0.98, height_frac=0.80, glow_rgb=pal["accent"])

    _draw_equalizer_ribbon(canvas, energy, bass, t, pal["accent"], pal["secondary"], width_frac=0.44, bars=30)
    _draw_safe_lyrics_overlay(canvas, lyric, sub_lyric, p, pal["accent"], pal["text_sub"], energy)
    return canvas.convert("RGB")


def fx_katchi_retro_grid_persp_horizon(
    w: int, h: int, t: float, p: float,
    cut_rgba: Optional[Image.Image], raw_rgb: Optional[Image.Image],
    bg_text: str, headline: str, year: str, lyric: str,
    seed: int, repo: Dict[str, Any],
    sub_lyric: str = "", energy: float = 0.5, bass: float = 0.5, mv_rgb: Optional[Image.Image] = None,
) -> Image.Image:
    """Y2K Synth-Pop vanishing-point perspective floor grid + floating orbital rings & cutout."""
    pal = PALETTES["retro_horizon"]
    canvas = _grad_bg(w, h, pal["bg0"], pal["bg1"], mode="vertical").convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")

    hy = int(h * 0.56)
    vx = int(w * 0.5)
    # Perspective rays from horizon center
    for i in range(-9, 10):
        bx = vx + int(i * w * 0.14)
        d.line((vx, hy, bx, h), fill=pal["accent"] + (95,), width=2)
    # Scrolling horizontal depth rungs
    scroll = (t * 0.75) % 1.0
    for k in range(10):
        z = (k + scroll) / 10.0
        yy = hy + int((z ** 2.1) * (h - hy))
        d.line((0, yy, w, yy), fill=pal["secondary"] + (int(45 + 115 * z),), width=1 if z < 0.5 else 2)
    d.line((0, hy, w, hy), fill=pal["secondary"] + (210,), width=2)

    # Dual symmetrical or asymmetric floating video/still frames above horizon
    card_src = mv_rgb or raw_rgb
    if card_src is not None:
        cw_c, ch_c = int(w * 0.42), int(h * 0.44)
        x0 = int(w * (0.07 if seed % 2 == 0 else 0.51))
        y0 = int(h * 0.13)
        _composite_glass_card(canvas, _cover_crop(card_src, cw_c, ch_c, pan_x=0.5, zoom=1.08),
                              (x0, y0, x0 + cw_c, y0 + ch_c), pal["secondary"], radius=18)

    _paste_cutout_clean(canvas, cut_rgba, cx_frac=(0.74 if seed % 2 == 0 else 0.26), bottom_frac=0.98, height_frac=0.80, glow_rgb=pal["accent"])

    _draw_equalizer_ribbon(canvas, energy, bass, t, pal["secondary"], pal["accent"])
    _draw_safe_lyrics_overlay(canvas, lyric, sub_lyric, p, pal["secondary"], pal["text_sub"], energy)
    return canvas.convert("RGB")


def fx_katchi_chrome_duotone_panorama(
    w: int, h: int, t: float, p: float,
    cut_rgba: Optional[Image.Image], raw_rgb: Optional[Image.Image],
    bg_text: str, headline: str, year: str, lyric: str,
    seed: int, repo: Dict[str, Any],
    sub_lyric: str = "", energy: float = 0.5, bass: float = 0.5, mv_rgb: Optional[Image.Image] = None,
) -> Image.Image:
    """Smooth single-sweep duotone panorama with centered/framed color showcase & layered depth."""
    pal = PALETTES["chrome_duotone"]
    canvas = _grad_bg(w, h, pal["bg0"], pal["bg1"], mode="radial").convert("RGBA")

    src_bg = raw_rgb or mv_rgb
    if src_bg is not None:
        pan_dir = 0.15 + 0.70 * _ease_in_out_sine(p) if (seed % 2 == 0) else 0.85 - 0.70 * _ease_in_out_sine(p)
        mono = ImageOps.grayscale(_cover_crop(src_bg, w, h, pan_x=pan_dir, zoom=1.14))
        duotone = ImageOps.colorize(mono, black=pal["bg0"], white=(130, 218, 240)).convert("RGBA")
        duotone.putalpha(150)
        canvas = Image.alpha_composite(canvas, duotone)

    # Full-color inset showcase card sliding gently opposite backdrop
    card_src = mv_rgb or raw_rgb
    if card_src is not None:
        cw_c, ch_c = int(w * 0.48), int(h * 0.48)
        cx0 = int(w * (0.06 if seed % 2 == 0 else 0.46))
        cy0 = int(h * 0.16)
        _composite_glass_card(canvas, _cover_crop(card_src, cw_c, ch_c, pan_x=0.5, zoom=1.06),
                              (cx0, cy0, cx0 + cw_c, cy0 + ch_c), pal["accent"], radius=20)

    _paste_cutout_clean(canvas, cut_rgba, cx_frac=(0.75 if seed % 2 == 0 else 0.25), bottom_frac=0.98, height_frac=0.80, glow_rgb=pal["accent"])

    _draw_equalizer_ribbon(canvas, energy, bass, t, pal["accent"], pal["secondary"])
    _draw_safe_lyrics_overlay(canvas, lyric, sub_lyric, p, pal["accent"], pal["text_sub"], energy)
    return canvas.convert("RGB")


# ---------------------------------------------------------------------------
# Scenic Chapter Plan + Audio-Locked Lyrics + Clean MV Decoder
# ---------------------------------------------------------------------------

def _load_clean_lyrics(lyrics_path: str) -> List[Dict[str, Any]]:
    with open(lyrics_path, "r", encoding="utf-8") as f:
        items = json.load(f)
    clean = []
    for it in items:
        s, e = float(it["start"]), float(it["end"])
        m = str(it.get("main", "")).strip()
        sub = str(it.get("sub", "")).strip()
        if e > s and m:
            clean.append({"start": s, "end": e, "main": m, "sub": sub})
    return clean


def _build_katchi_chapters(assets_dir: str) -> List[Dict[str, Any]]:
    """
    Calm scenic AE chapter sequence (6.0s - 9.0s each, zero frantic 2s jumps):
      - 0.0 .. 29.0s : clean_mv_intro (streamed directly from source.mp4 @ ss=12.0s, 0 text)
      - 29.0 .. 61.5s: 5 calm AE chapters matching Verse 1 -> Chorus 1
      - 61.5 .. 99.2s: 5 calm groove AE chapters (dance MV window + synth visuals, no fake lyrics)
      - 99.2 .. 154.5s: 7 calm AE chapters matching Verse 2 -> Climax Hook
      - 154.5 .. 172.0s: 2 calm outro showcase AE chapters with MV stream
      - 172.0 .. 176.5s: katchi_endcard (sleek frosted-glass vinyl signature card)
    """
    a = os.path.join(assets_dir, "assets")
    cut_sai = os.path.join(assets_dir, "cutout_sai.png")
    cut_sam = os.path.join(assets_dir, "cutout_samyuktha_solo.png")

    chapters = [
        {"start": 0.0,   "end": 29.0,  "kind": "clean_mv_intro", "mv_start": 12.0},
        # Verse 1 + Hook 1 (29.0 .. 61.5s)
        {"start": 29.0,  "end": 37.0,  "kind": "ice_rose_glass_aquarium",      "img": f"{a}/k_30.jpg",  "cut": cut_sai, "bg": "ENNALE",    "seed": 1},
        {"start": 37.0,  "end": 45.0,  "kind": "emerald_parlor_split_magazine","img": f"{a}/k_41.jpg",  "cut": cut_sam, "bg": "KAADHAL",   "seed": 2},
        {"start": 45.0,  "end": 53.0,  "kind": "solar_disc_silhouette",        "img": f"{a}/k_58.jpg",  "cut": cut_sai, "bg": "KATCHI",    "seed": 3},
        {"start": 53.0,  "end": 61.5,  "kind": "kinetic_synth_waveform_card",  "img": f"{a}/k_63.jpg",  "cut": cut_sam, "bg": "SERA",      "seed": 4, "mv_start": 53.0},
        # Dance Groove & Instrumental Bridge (61.5 .. 99.2s) — real MV frames inside AE glass!
        {"start": 61.5,  "end": 69.5,  "kind": "retro_grid_persp_horizon",     "img": f"{a}/k_74.jpg",  "cut": cut_sai, "bg": "DANCE",     "seed": 5, "mv_start": 62.0},
        {"start": 69.5,  "end": 77.5,  "kind": "chrome_duotone_panorama",      "img": f"{a}/k_80.jpg",  "cut": cut_sam, "bg": "SYNTH",     "seed": 6, "mv_start": 70.0},
        {"start": 77.5,  "end": 85.0,  "kind": "solar_disc_silhouette",        "img": f"{a}/k_85.jpg",  "cut": cut_sai, "bg": "SOLAR",     "seed": 7, "mv_start": 78.0},
        {"start": 85.0,  "end": 92.5,  "kind": "ice_rose_glass_aquarium",      "img": f"{a}/k_24.jpg",  "cut": cut_sam, "bg": "GLASS",     "seed": 8, "mv_start": 86.0},
        {"start": 92.5,  "end": 99.2,  "kind": "emerald_parlor_split_magazine","img": f"{a}/k_14.jpg",  "cut": cut_sai, "bg": "RHYTHM",    "seed": 9, "mv_start": 93.0},
        # Verse 2 + Finale Hook (99.2 .. 154.5s)
        {"start": 99.2,  "end": 106.5, "kind": "kinetic_synth_waveform_card",  "img": f"{a}/k_102.jpg", "cut": cut_sam, "bg": "YAARUM",    "seed": 10},
        {"start": 106.5, "end": 114.0, "kind": "chrome_duotone_panorama",      "img": f"{a}/k_124.jpg", "cut": cut_sai, "bg": "MANASIL",   "seed": 11},
        {"start": 114.0, "end": 122.0, "kind": "ice_rose_glass_aquarium",      "img": f"{a}/k_41.jpg",  "cut": cut_sam, "bg": "KANNALA",   "seed": 12, "mv_start": 114.0},
        {"start": 122.0, "end": 131.8, "kind": "retro_grid_persp_horizon",     "img": f"{a}/k_146.jpg", "cut": cut_sai, "bg": "KATCHI",    "seed": 13},
        {"start": 131.8, "end": 139.8, "kind": "emerald_parlor_split_magazine","img": f"{a}/k_58.jpg",  "cut": cut_sam, "bg": "THANNANE",  "seed": 14},
        {"start": 139.8, "end": 147.8, "kind": "solar_disc_silhouette",        "img": f"{a}/k_156.jpg", "cut": cut_sai, "bg": "SERA",      "seed": 15, "mv_start": 140.0},
        {"start": 147.8, "end": 154.5, "kind": "kinetic_synth_waveform_card",  "img": f"{a}/k_85.jpg",  "cut": cut_sam, "bg": "ANBU",      "seed": 16},
        # Outro Showcase & Signature Vinyl Card (154.5 .. 176.5s)
        {"start": 154.5, "end": 163.5, "kind": "chrome_duotone_panorama",      "img": f"{a}/k_156.jpg", "cut": cut_sai, "bg": "KATCHI",    "seed": 17, "mv_start": 154.5},
        {"start": 163.5, "end": 172.0, "kind": "ice_rose_glass_aquarium",      "img": f"{a}/k_14.jpg",  "cut": cut_sam, "bg": "SERA",      "seed": 18, "mv_start": 163.5},
        {"start": 172.0, "end": 176.5, "kind": "katchi_endcard",               "img": f"{a}/k_85.jpg",  "cut": cut_sai, "bg": "FINALE",    "seed": 19},
    ]
    return chapters


TEMPLATE_FUNCS: Dict[str, Callable[..., Image.Image]] = {
    "solar_disc_silhouette": fx_katchi_solar_disc_silhouette,
    "ice_rose_glass_aquarium": fx_katchi_ice_rose_glass_aquarium,
    "emerald_parlor_split_magazine": fx_katchi_emerald_parlor_split_magazine,
    "kinetic_synth_waveform_card": fx_katchi_kinetic_synth_waveform_card,
    "retro_grid_persp_horizon": fx_katchi_retro_grid_persp_horizon,
    "chrome_duotone_panorama": fx_katchi_chrome_duotone_panorama,
}


def _render_endcard(w: int, h: int, t: float, p: float, raw_rgb: Optional[Image.Image], energy: float, bass: float) -> Image.Image:
    pal = PALETTES["solar_aura"]
    canvas = _grad_bg(w, h, (8, 12, 22), (24, 14, 28), mode="radial").convert("RGBA")
    if raw_rgb is not None:
        bg_a = _cover_crop(raw_rgb, w, h, zoom=1.08 + 0.06 * p).filter(ImageFilter.GaussianBlur(10)).convert("RGBA")
        bg_a.putalpha(65)
        canvas = Image.alpha_composite(canvas, bg_a)

    d = ImageDraw.Draw(canvas, "RGBA")
    cx, cy = w // 2, int(h * 0.44)
    r_outer = int(h * (0.20 + 0.015 * bass))
    ang = (t * 52.0) % 360.0
    d.ellipse((cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer), fill=(16, 18, 26, 220), outline=pal["accent"] + (225,), width=3)
    d.arc((cx - int(r_outer * 1.15), cy - int(r_outer * 1.15), cx + int(r_outer * 1.15), cy + int(r_outer * 1.15)),
          start=int(ang), end=int(ang + 185), fill=PALETTES["ice_rose_glass"]["accent"] + (200,), width=4)
    d.ellipse((cx - int(h * 0.06), cy - int(h * 0.06), cx + int(h * 0.06), cy + int(h * 0.06)), fill=pal["secondary"] + (220,))
    d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=(10, 12, 18, 255))

    ft = load_katchi_font(int(h * 0.088), "bold")
    fs = load_katchi_font(int(h * 0.036), "italic")
    t1 = "KATCHI SERA"
    t2 = "Sai Abhyankkar  •  Samyuktha  •  AE Synth Edition"
    b1 = d.textbbox((0, 0), t1, font=ft)
    b2 = d.textbbox((0, 0), t2, font=fs)
    d.text((cx - (b1[2] - b1[0]) // 2, int(h * 0.69)), t1, font=ft, fill=(252, 252, 255, 245))
    d.text((cx - (b2[2] - b2[0]) // 2, int(h * 0.80)), t2, font=fs, fill=pal["accent"] + (235,))

    if p > 0.72:
        fade = _ease_in_out_sine((p - 0.72) / 0.28)
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, int(235 * fade)))
        canvas = Image.alpha_composite(canvas, overlay)
    return canvas.convert("RGB")


def _render_clean_mv_frame(mv_img: Image.Image, w: int, h: int, t: float, progress: float, energy: float) -> Image.Image:
    """Renders real clean intro video with subtle cinematic synth tint & zero fake text."""
    base = mv_img.resize((w, h), Image.Resampling.BILINEAR).convert("RGBA")
    # Subtle glass vignette border frame
    d = ImageDraw.Draw(base, "RGBA")
    m = int(h * 0.035)
    d.rounded_rectangle((m, m, w - m - 1, h - m - 1), radius=14, outline=(255, 214, 128, 70), width=1)
    # Ultra-minimal live progress hairline at very bottom
    pw = int((w - 2 * m) * max(0.0, min(1.0, progress)))
    d.line((m, h - m + 6, m + pw, h - m + 6), fill=(124, 236, 255, int(115 + 70 * energy)), width=2)
    return base.convert("RGB")


class _ClipVideoSampler:
    """On-demand FFmpeg pipe reader starting cleanly at chapter mv_start so audio stays synced."""
    def __init__(self, source_mp4: str, width: int, height: int, fps: int):
        self.source_mp4 = source_mp4
        self.width = width
        self.height = height
        self.fps = fps
        self.active_key: Optional[float] = None
        self.proc: Optional[subprocess.Popen] = None
        self.last_frame: Optional[Image.Image] = None

    def get_frame(self, mv_start: float) -> Optional[Image.Image]:
        if self.active_key != mv_start:
            self.close()
            self.active_key = mv_start
            cmd = [
                "ffmpeg", "-v", "error", "-ss", f"{mv_start:.3f}", "-i", self.source_mp4,
                "-vf", f"scale={self.width}:{self.height}:force_original_aspect_ratio=increase,crop={self.width}:{self.height},fps={self.fps}",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
            ]
            self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if self.proc is None or self.proc.stdout is None:
            return self.last_frame
        need = self.width * self.height * 3
        buf = self.proc.stdout.read(need)
        if not buf or len(buf) < need:
            return self.last_frame
        arr = np.frombuffer(buf, dtype=np.uint8).reshape((self.height, self.width, 3))
        self.last_frame = Image.fromarray(arr, mode="RGB")
        return self.last_frame

    def close(self) -> None:
        if self.proc is not None:
            try:
                if self.proc.stdout:
                    self.proc.stdout.close()
                self.proc.terminate()
                self.proc.wait(timeout=2)
            except Exception:
                pass
            self.proc = None


def render_preview_6scenes(
    out_jpg: str,
    assets_dir: str = DEFAULT_ASSETS_DIR,
    w: int = 640,
    h: int = 360,
) -> str:
    """Renders 1 representative mid-frame from all 6 distinct templates and tiles into 3x2 grid."""
    chapters = [ch for ch in _build_katchi_chapters(assets_dir) if ch["kind"] in TEMPLATE_FUNCS]
    picks: List[Dict[str, Any]] = []
    seen = set()
    for ch in chapters:
        if ch["kind"] not in seen:
            seen.add(ch["kind"])
            picks.append(ch)
        if len(picks) == 6:
            break

    lyrics = _load_clean_lyrics(os.path.join(assets_dir, "katchi_clean_lyrics.json"))
    cut_cache: Dict[str, Image.Image] = {}
    tiles: List[Image.Image] = []
    for ch in picks:
        t_mid = 0.5 * (ch["start"] + ch["end"])
        cut_p = ch["cut"]
        if cut_p not in cut_cache:
            cut_cache[cut_p] = _load_clean_cutout(cut_p)
        raw = Image.open(ch["img"]).convert("RGB")
        m_txt, s_txt = "Katchi Sera Nikkudhu", "Kannu Alaikkudhu"
        for ly in lyrics:
            if ly["start"] <= t_mid <= ly["end"]:
                m_txt, s_txt = ly["main"], ly["sub"]
                break
        fn = TEMPLATE_FUNCS[ch["kind"]]
        fr = fn(
            w, h, t_mid, 0.52, cut_cache[cut_p], raw,
            ch["bg"], "KATCHI SERA // SAI ABHYANKKAR", "2024", m_txt,
            ch["seed"], {}, sub_lyric=s_txt, energy=0.68, bass=0.72, mv_rgb=None,
        )
        tiles.append(fr)

    grid = Image.new("RGB", (w * 3, h * 2), (10, 12, 18))
    for idx, im in enumerate(tiles):
        grid.paste(im, ((idx % 3) * w, (idx // 3) * h))
    grid.save(out_jpg, quality=92)
    print(f"Saved 6-template preview grid -> {out_jpg} ({grid.size})")
    return out_jpg


def render_katchi_synth_song(
    output_mp4: str,
    assets_dir: str = DEFAULT_ASSETS_DIR,
    width: int = 1280,
    height: int = 720,
    fps: int = 24,
    total_dur: float = 176.5,
) -> str:
    """Full 1280x720 @ 24fps audio-locked render muxed cleanly with `audio_trimmed.mp3`."""
    t0 = time.time()
    audio_path = os.path.join(assets_dir, "audio_trimmed.mp3")
    source_mp4 = os.path.join(assets_dir, "source.mp4")
    lyrics_path = os.path.join(assets_dir, "katchi_clean_lyrics.json")

    lyrics = _load_clean_lyrics(lyrics_path)
    chapters = _build_katchi_chapters(assets_dir)
    total_frames = int(round(total_dur * fps))

    print(f"🎵 Extracting live audio RMS + bass envelopes ({total_frames} frames @ {fps}fps)...")
    env, bass = _extract_audio_envelopes(audio_path, fps, total_frames)

    cut_cache: Dict[str, Image.Image] = {}
    still_cache: Dict[str, Image.Image] = {}
    for ch in chapters:
        if "cut" in ch and ch["cut"] not in cut_cache and os.path.exists(ch["cut"]):
            cut_cache[ch["cut"]] = _load_clean_cutout(ch["cut"])
        if "img" in ch and ch["img"] not in still_cache and os.path.exists(ch["img"]):
            still_cache[ch["img"]] = Image.open(ch["img"]).convert("RGB")

    temp_video = output_mp4 + ".silent.mp4"
    ff_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{width}x{height}", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", temp_video,
    ]
    enc_proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    mv_sampler = _ClipVideoSampler(source_mp4, width, height, fps)

    def _chapter_at(sec: float) -> Tuple[int, Dict[str, Any]]:
        for idx, ch in enumerate(chapters):
            if ch["start"] <= sec < ch["end"]:
                return idx, ch
        return len(chapters) - 1, chapters[-1]

    def _lyric_at(sec: float) -> Tuple[str, str, float]:
        for ly in lyrics:
            if ly["start"] <= sec < ly["end"]:
                dur = max(0.2, ly["end"] - ly["start"])
                return ly["main"], ly["sub"], (sec - ly["start"]) / dur
        return "", "", 0.5

    crossfade_sec = 0.36
    last_log = -1

    try:
        prev_hold_mv: Optional[Image.Image] = None
        prev_hold_idx = -1
        for f_idx in range(total_frames):
            t = f_idx / float(fps)
            e_val = float(env[f_idx])
            b_val = float(bass[f_idx])
            ch_idx, ch = _chapter_at(t)
            ch_dur = max(0.2, ch["end"] - ch["start"])
            ch_p = (t - ch["start"]) / ch_dur
            main_ly, sub_ly, ly_p = _lyric_at(t)

            if ch_idx != prev_hold_idx:
                prev_hold_mv = mv_sampler.last_frame
                prev_hold_idx = ch_idx

            mv_im: Optional[Image.Image] = None
            if "mv_start" in ch:
                mv_im = mv_sampler.get_frame(float(ch["mv_start"]))
            else:
                mv_sampler.close()

            def _eval_chapter(c_obj: Dict[str, Any], loc_p: float, cur_mv: Optional[Image.Image]) -> Image.Image:
                kind = c_obj["kind"]
                if kind == "clean_mv_intro":
                    base_im = cur_mv or prev_hold_mv or still_cache.get(f"{assets_dir}/assets/k_14.jpg") or Image.new("RGB", (width, height), (12, 16, 24))
                    return _render_clean_mv_frame(base_im, width, height, t, loc_p, e_val)
                if kind == "katchi_endcard":
                    return _render_endcard(width, height, t, loc_p, still_cache.get(c_obj["img"]), e_val, b_val)
                fn = TEMPLATE_FUNCS[kind]
                return fn(
                    width, height, t, loc_p,
                    cut_cache.get(c_obj.get("cut", "")),
                    still_cache.get(c_obj.get("img", "")),
                    c_obj.get("bg", "KATCHI"), "KATCHI SERA  //  SAI ABHYANKKAR", "2024",
                    main_ly, c_obj.get("seed", 1), {},
                    sub_lyric=sub_ly, energy=e_val, bass=b_val,
                    mv_rgb=cur_mv if c_obj["start"] >= 53.0 else None,
                )

            frame_rgb = _eval_chapter(ch, ch_p, mv_im)

            # Smooth 0.36s cross-dissolve coming out of previous chapter
            if ch_idx > 0 and (t - ch["start"]) < crossfade_sec:
                prev_ch = chapters[ch_idx - 1]
                prev_dur = max(0.2, prev_ch["end"] - prev_ch["start"])
                prev_p = min(1.0, (t - prev_ch["start"]) / prev_dur)
                prev_rgb = _eval_chapter(prev_ch, prev_p, prev_hold_mv if prev_ch["kind"] == "clean_mv_intro" else None)
                blend_a = _ease_in_out_sine((t - ch["start"]) / crossfade_sec)
                frame_rgb = Image.blend(prev_rgb, frame_rgb, blend_a)

            enc_proc.stdin.write(frame_rgb.tobytes())

            sec_int = int(t)
            if sec_int % 20 == 0 and sec_int != last_log:
                last_log = sec_int
                print(f"🎬 Katchi Sera AE Render: {sec_int}/{int(total_dur)}s ({100.0 * f_idx / total_frames:.1f}%)")
    finally:
        mv_sampler.close()
        if enc_proc.stdin:
            enc_proc.stdin.close()
        ret = enc_proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg video encode exited with code {ret}")

    print("🎧 Muxing video + trimmed mastered audio (1:1 locked)...")
    mux_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", temp_video, "-i", audio_path,
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", output_mp4,
    ]
    subprocess.run(mux_cmd, check=True)
    if os.path.exists(temp_video):
        os.remove(temp_video)
    print(f"✅ Rendered Katchi Sera Synth AE Edit in {time.time() - t0:.1f}s -> {output_mp4}")
    return output_mp4


def get_vault_fx_entries() -> List[Dict[str, Any]]:
    """Returns full self-extracting keyword-tagged primitives for ae_code_library.json."""
    src = open(__file__, "r", encoding="utf-8").read()
    def _extract_fn(fn_name: str, next_fn_name: str) -> str:
        marker = f"def {fn_name}("
        end_marker = f"def {next_fn_name}(" if next_fn_name else "# -----------"
        part = marker + src.split(marker, 1)[1]
        if end_marker in part:
            part = part.split(end_marker, 1)[0]
        return part.strip()

    return [
        {
            "fn_name": "fx_katchi_solar_disc_silhouette",
            "sentiment": "katchi_synth_pop_ae",
            "purpose": "Obsidian solar synth disc + horizontal outrun cuts + clean foreground cutout parallax",
            "mood_tags": ["katchi", "synth", "solar", "outrun", "romantic", "vibrant"],
            "scene_cues": ["solar_disc_silhouette", "ice_rose_glass_aquarium"],
            "keywords": ["katchi", "solar", "sun", "disc", "synth", "parallax", "cutout", "equalizer"],
            "repo_primitives_used": ["load_katchi_font", "_paste_cutout_clean"],
            "python_code": _extract_fn("fx_katchi_solar_disc_silhouette", "fx_katchi_ice_rose_glass_aquarium"),
        },
        {
            "fn_name": "fx_katchi_ice_rose_glass_aquarium",
            "sentiment": "katchi_synth_pop_ae",
            "purpose": "Ice-cyan & pastel rose frosted glassmorphism prism panels + caustics + depth cutout",
            "mood_tags": ["glassmorphism", "cyan", "rose", "aquarium", "modern", "pop"],
            "scene_cues": ["ice_rose_glass_aquarium", "kinetic_synth_waveform_card"],
            "keywords": ["glass", "frosted", "cyan", "rose", "aquarium", "prism", "card"],
            "repo_primitives_used": ["_composite_glass_card", "_draw_safe_lyrics_overlay"],
            "python_code": _extract_fn("fx_katchi_ice_rose_glass_aquarium", "fx_katchi_emerald_parlor_split_magazine"),
        },
        {
            "fn_name": "fx_katchi_retro_grid_persp_horizon",
            "sentiment": "romantic_love",
            "purpose": "Y2K synth-pop vanishing-point perspective floor grid + orbital ring + music video inset",
            "mood_tags": ["retro", "y2k", "horizon", "grid", "synthpop", "romantic"],
            "scene_cues": ["retro_grid_persp_horizon", "chrome_duotone_panorama"],
            "keywords": ["retro", "horizon", "grid", "y2k", "synthpop", "orbital", "equalizer"],
            "repo_primitives_used": ["_draw_equalizer_ribbon", "_composite_glass_card"],
            "python_code": _extract_fn("fx_katchi_retro_grid_persp_horizon", "fx_katchi_chrome_duotone_panorama"),
        },
    ]


if __name__ == "__main__":
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    if mode == "preview":
        render_preview_6scenes(os.path.join(DEFAULT_ASSETS_DIR, "preview_katchi_6scenes.jpg"))
    elif mode == "render":
        out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPO_DIR, "katchi_sera_synth_ae_edit.mp4")
        render_katchi_synth_song(out)
