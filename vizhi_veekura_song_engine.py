"""
vizhi_veekura_song_engine.py — Exact Code-Driven Graphic & Motion Replica of Vizhi Veekura (oUOZ3OZac1I)
=======================================================================================================
v4 Precision Match:
  - Pure clean movie video intro (`0s -> first lyric`) with ZERO text/lyrics until singing starts
  - Clean soft optical dissolve between worlds (ZERO jarring slide/pan boxes)
  - TRUE Z-DEPTH LAYERING on BG-removed cutouts: lyrics + neon ribbons pass BEHIND foreground couple cutout
  - Compact borderless floating movie photos (`~58%` size, soft feathered edges, NO harsh frame border)
    floating inside the teal star-trail sky with 1x slow Left -> Right monochrome filter sweep
  - 3D cratered & foreground blurred Moons glide slowly & monotonically Left->Right / Right->Left
  - 35mm left film sprockets + emerald/cobalt/magenta backlit silhouettes + DIN Condensed Bold & Georgia Italic
"""

import os
import gc
import json
import math
import random
import subprocess
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

from motion_ae_runtime import StreamingVideoDecoder

if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.Resampling.LANCZOS


# ---------------------------------------------------------------------------
# 1. FONT SYSTEM & EASING CURVES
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


def ease_in_out_sine(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return -(math.cos(math.pi * x) - 1.0) / 2.0


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


# ---------------------------------------------------------------------------
# 2. CODE-GENERATED SKY, METEORS, 3D MOON, SPROCKETS & ROUNDED FILM MASK
# ---------------------------------------------------------------------------

def build_star_arcs_meta(dim: int = 1280) -> List[Tuple[int, float, float, Tuple[int, int, int, int], int]]:
    rng = random.Random(2026)
    arcs = []
    for _ in range(90):
        rad = rng.randint(int(dim * 0.08), int(dim * 0.64))
        a0 = rng.uniform(0.0, 360.0)
        arc_len = rng.uniform(12.0, 44.0)
        alpha = rng.randint(48, 168)
        w_line = 2 if rng.random() > 0.25 else 3
        col = (215, 252, 255, alpha) if rng.random() > 0.2 else (130, 235, 245, alpha)
        arcs.append((rad, a0, arc_len, col, w_line))
    return arcs


def draw_rotating_star_trails(frame: Image.Image, t: float, arcs_meta: List[Any], cx: int, cy: int):
    d = ImageDraw.Draw(frame, "RGBA")
    spin = t * 4.0
    for rad, a0, arc_len, col, w_line in arcs_meta:
        s_a = (a0 + spin) % 360.0
        d.arc((cx - rad, cy - rad, cx + rad, cy + rad), start=s_a, end=s_a + arc_len, fill=col, width=w_line)

    w, h = frame.size
    for mi in range(2):
        phase = ((t * 0.36 + mi * 0.52) % 1.0)
        if phase < 0.44:
            mp = phase / 0.44
            x1 = lerp(w * (0.68 + mi * 0.14), w * (0.28 + mi * 0.18), mp)
            y1 = lerp(h * 0.02, h * 0.38, mp)
            x0 = x1 + 65
            y0 = y1 - 52
            a_m = int(195 * math.sin(mp * math.pi))
            d.line([(x0, y0), (x1, y1)], fill=(235, 252, 255, a_m), width=2)
            d.ellipse((x1 - 3, y1 - 3, x1 + 3, y1 + 3), fill=(255, 255, 255, a_m))


def build_3d_moon_sprite(size: int = 340) -> Image.Image:
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = size * 0.42
    cx = cy = size * 0.5
    nx = (xx - cx) / r
    ny = (yy - cy) / r
    r2 = nx * nx + ny * ny
    inside = r2 <= 1.0
    nz = np.sqrt(np.clip(1.0 - r2, 0.0, 1.0))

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

    lx, ly, lz = -0.45, -0.35, 0.82
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0.06, 1.0) ** 0.72
    lum = np.clip(tex * diff * 248.0, 0, 255)

    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(lum * 0.96, 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(lum * 0.98, 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(lum * 1.02, 0, 255).astype(np.uint8)
    edge_soft = np.clip((1.0 - np.sqrt(np.clip(r2, 0.0, 1.2))) * 22.0, 0.0, 1.0)
    rgba[:, :, 3] = np.where(inside, (edge_soft * 255.0).astype(np.uint8), 0)

    moon = Image.fromarray(rgba, "RGBA")
    halo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo, "RGBA")
    hr = int(r * 1.08)
    hd.ellipse((cx - hr, cy - hr, cx + hr, cy + hr), fill=(210, 235, 245, 70))
    halo = halo.filter(ImageFilter.GaussianBlur(14))
    halo.alpha_composite(moon)
    return halo


def build_sprocket_strip(w_strip: int = 86, h: int = 720) -> Image.Image:
    tile = Image.new("RGBA", (w_strip, h * 2), (6, 7, 10, 255))
    d = ImageDraw.Draw(tile, "RGBA")
    d.line([(w_strip - 2, 0), (w_strip - 2, h * 2)], fill=(95, 78, 52, 165), width=2)
    pitch = 144
    hw, hh = int(w_strip * 0.56), 86
    hx0 = (w_strip - hw) // 2
    for y0 in range(0, h * 2, pitch):
        d.rounded_rectangle((hx0 - 2, y0 + 20, hx0 + hw + 2, y0 + 20 + hh), radius=10, fill=(38, 30, 24, 240), outline=(88, 68, 48, 130), width=2)
        d.rounded_rectangle((hx0 + 2, y0 + 24, hx0 + hw - 2, y0 + 16 + hh), radius=8, fill=(14, 14, 16, 255))
    return tile


def build_rounded_corner_mask(w: int, h: int, radius: int = 24) -> np.ndarray:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    return (np.array(m, dtype=np.float32) / 255.0)[:, :, None]


# ---------------------------------------------------------------------------
# 3. DUAL-ASSET PIPELINE:
#    - 2 BG-REMOVED FULL CUTOUTS (for Z-depth foreground over text & silhouettes)
#    - 2 COMPACT BORDERLESS NO-BG MOVIE PHOTOS (floating inside teal sky!)
# ---------------------------------------------------------------------------

def prepare_clean_cutouts(cutout_paths: List[str], w: int, h: int) -> List[Dict[str, Image.Image]]:
    """
    Prepares the 2 unclipped full-character AI BG-removed cutouts as foreground
    actors so lyrics & neon ribbons cleanly layer BEHIND them without covering faces.
    """
    out = []
    for p in cutout_paths[:2]:
        im = Image.open(p).convert("RGBA")
        max_h = int(h * 0.62)
        max_w = int(w * 0.60)
        sc = min(max_w / max(1, im.width), max_h / max(1, im.height))
        nw, nh = max(20, int(im.width * sc)), max(20, int(im.height * sc))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)

        graded_rgb = ImageEnhance.Color(resized.convert("RGB")).enhance(0.78)
        graded_rgb = ImageEnhance.Contrast(graded_rgb).enhance(1.16)
        gr_arr = np.array(graded_rgb, dtype=np.float32)
        gr_arr[:, :, 0] *= 0.90
        gr_arr[:, :, 1] *= 0.98
        gr_arr[:, :, 2] *= 1.07
        graded_rgba = Image.fromarray(np.clip(gr_arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

        alpha = resized.split()[3]
        a_np = np.array(alpha, dtype=np.float32)
        fade_rows = max(12, int(nh * 0.14))
        grad_bot = np.linspace(1.0, 0.16, fade_rows, dtype=np.float32)[:, None]
        a_np[-fade_rows:, :] *= grad_bot
        alpha_soft = Image.fromarray(np.clip(a_np, 0, 255).astype(np.uint8), "L")
        graded_rgba.putalpha(alpha_soft)

        sil_arr = np.array(graded_rgba.convert("RGB"), dtype=np.float32)
        lum = 0.299 * sil_arr[:, :, 0] + 0.587 * sil_arr[:, :, 1] + 0.114 * sil_arr[:, :, 2]
        rim = np.clip((lum - 140.0) * 0.55, 0, 125)
        sil_rgb = np.stack([rim * 0.85, rim * 0.95, rim * 1.05], axis=2).astype(np.uint8)
        sil_rgba = Image.fromarray(sil_rgb, "RGB").convert("RGBA")
        sil_rgba.putalpha(alpha_soft)

        out.append({"graded": graded_rgba, "silhouette": sil_rgba})
    return out


def prepare_compact_floating_photos(photo_paths: List[str], w: int, h: int) -> List[Dict[str, Image.Image]]:
    """
    Prepares the 2 NO-BG-removed movie photos sized as COMPACT FLOATING CARDS
    (~58% frame size, ZERO hard borders or outline frames — instead smooth soft-feathered
    alpha vignette around all 4 edges) so they sit naturally inside the teal star-trail sky!
    """
    card_w = int(w * 0.56)   # ~716px inside 1280px
    card_h = int(h * 0.54)   # ~388px inside 720px

    # Build borderless smooth feathered alpha mask (NO frame/border lines!)
    yy, xx = np.mgrid[0:card_h, 0:card_w].astype(np.float32)
    fx = 44.0
    fy = 38.0
    ax = np.minimum(np.clip(xx / fx, 0.0, 1.0), np.clip((card_w - 1 - xx) / fx, 0.0, 1.0))
    ay = np.minimum(np.clip(yy / fy, 0.0, 1.0), np.clip((card_h - 1 - yy) / fy, 0.0, 1.0))
    alpha_mask = (np.sin(ax * (math.pi / 2.0)) * np.sin(ay * (math.pi / 2.0))) ** 0.85
    alpha_u8 = np.clip(alpha_mask * 255.0, 0, 255).astype(np.uint8)
    alpha_pil = Image.fromarray(alpha_u8, "L")

    plates = []
    for p in photo_paths[:2]:
        im = Image.open(p).convert("RGB")
        sc = max(card_w / max(1, im.width), card_h / max(1, im.height))
        rw, rh = int(im.width * sc), int(im.height * sc)
        im_r = im.resize((rw, rh), Image.Resampling.LANCZOS)
        x0 = max(0, (rw - card_w) // 2)
        y0 = max(0, (rh - card_h) // 2)
        crop_rgb = im_r.crop((x0, y0, x0 + card_w, y0 + card_h))

        # Subtle nocturnal teal atmosphere to harmonize seamlessly inside star sky
        arr = np.array(crop_rgb, dtype=np.float32)
        arr[:, :, 0] *= 0.82
        arr[:, :, 1] *= 0.96
        arr[:, :, 2] *= 1.06
        col_rgb = ImageEnhance.Contrast(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")).enhance(1.10)
        col_rgba = col_rgb.convert("RGBA")
        col_rgba.putalpha(alpha_pil)

        # Crisp monochrome plate for Left->Right filter sweep
        bw_rgb = ImageEnhance.Color(col_rgb).enhance(0.06)
        bw_rgb = ImageEnhance.Contrast(bw_rgb).enhance(1.22)
        bw_rgba = bw_rgb.convert("RGBA")
        bw_rgba.putalpha(alpha_pil)

        plates.append({"color": col_rgba, "bw": bw_rgba, "size": (card_w, card_h)})
    return plates


# ---------------------------------------------------------------------------
# 4. SIGNATURE CODE EFFECTS: NEON PAINT RIBBONS & MATCHED HINGLISH LYRICS
# ---------------------------------------------------------------------------

def draw_neon_paint_ribbon(canvas: Image.Image, local_t: float, color_rgba: Tuple[int, int, int, int], seed: int = 1, zigzag: bool = False):
    if local_t > 1.7:
        return
    w, h = canvas.size
    p = min(1.0, local_t / 1.05)
    fade = 1.0 if local_t < 1.05 else max(0.0, 1.0 - (local_t - 1.05) / 0.65)
    if fade <= 0.02:
        return

    rng = random.Random(seed)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov, "RGBA")
    pts = []
    if zigzag:
        ctrl_pts = [
            (w * 0.25, h * 0.12),
            (w * 0.52, h * 0.08),
            (w * 0.38, h * 0.28),
            (w * 0.64, h * 0.24),
            (w * 0.45, h * 0.52),
        ]
        max_k = max(2, int(round(len(ctrl_pts) * p)))
        pts = ctrl_pts[:max_k]
    else:
        p0 = (-w * 0.05, rng.uniform(h * 0.45, h * 0.85))
        p1 = (w * rng.uniform(0.32, 0.66), rng.uniform(h * 0.10, h * 0.38))
        p2 = (w * 1.06, rng.uniform(h * 0.25, h * 0.78))
        steps = max(2, int(28 * p))
        for i in range(steps + 1):
            u = i / 28.0
            bx = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u ** 2 * p2[0]
            by = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u ** 2 * p2[1]
            pts.append((bx, by))

    if len(pts) >= 2:
        col = (color_rgba[0], color_rgba[1], color_rgba[2], int(color_rgba[3] * fade))
        od.line(pts, fill=col, width=16 if not zigzag else 11, joint="curve")
        od.line(pts, fill=(255, 255, 255, int(115 * fade)), width=4, joint="curve")
        ov = ov.filter(ImageFilter.GaussianBlur(2))
        canvas.alpha_composite(ov)


def _render_lyric_block(
    canvas: Image.Image,
    main_txt: str,
    sub_txt: str,
    cx: int,
    cy: int,
    alpha: int,
    wipe_p: float,
    tilt_deg: float,
    max_w: int,
    scale_mul: float = 1.0,
):
    if not main_txt or alpha <= 4:
        return
    h = canvas.size[1]
    f_main = load_vizhi_font("condensed", max(64, int(h * 0.135 * scale_mul)))
    f_sub = load_vizhi_font("italic", max(26, int(h * 0.044 * min(1.15, scale_mul))))

    d_tmp = ImageDraw.Draw(canvas, "RGBA")
    mb = d_tmp.textbbox((0, 0), main_txt, font=f_main)
    mw, mh = mb[2] - mb[0], mb[3] - mb[1]
    if mw > max_w:
        new_sz = max(36, int(f_main.size * (max_w / max(1, mw))))
        f_main = load_vizhi_font("condensed", new_sz)
        mb = d_tmp.textbbox((0, 0), main_txt, font=f_main)
        mw, mh = mb[2] - mb[0], mb[3] - mb[1]

    pad = 42
    sb_w = 0
    if sub_txt:
        sb = d_tmp.textbbox((0, 0), sub_txt, font=f_sub)
        sb_w = sb[2] - sb[0]

    layer_w = max(mw, sb_w) + pad * 2
    layer_h = mh + pad * 2 + 64
    txt_layer = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))

    glow = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))
    ImageDraw.Draw(glow, "RGBA").text((layer_w // 2, pad + mh // 2), main_txt, font=f_main, fill=(140, 240, 255, int(alpha * 0.48)), anchor="mm")
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    txt_layer.alpha_composite(glow)

    td = ImageDraw.Draw(txt_layer, "RGBA")
    td.text((layer_w // 2 + 3, pad + mh // 2 + 4), main_txt, font=f_main, fill=(0, 0, 0, int(alpha * 0.72)), anchor="mm")
    td.text((layer_w // 2, pad + mh // 2), main_txt, font=f_main, fill=(255, 255, 255, alpha), anchor="mm")

    if sub_txt:
        sy = pad + mh + 22
        td.text((layer_w // 2 + 2, sy + 2), sub_txt, font=f_sub, fill=(0, 0, 0, int(alpha * 0.75)), anchor="mm")
        td.text((layer_w // 2, sy), sub_txt, font=f_sub, fill=(242, 248, 255, int(alpha * 0.92)), anchor="mm")

    vis_w = max(8, int(layer_w * max(0.05, min(1.0, wipe_p))))
    wiped = txt_layer.crop((0, 0, vis_w, layer_h))
    if wiped.width < layer_w:
        padded = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))
        padded.paste(wiped, (0, 0))
        wiped = padded
    if abs(tilt_deg) > 0.2:
        wiped = wiped.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=True)

    dx = int(cx - wiped.width // 2)
    dy = int(cy - wiped.height // 2)
    canvas.alpha_composite(wiped, dest=(max(-200, dx), max(-120, dy)))


def draw_vizhi_hinglish_lyric(
    canvas: Image.Image,
    cur_beat: Dict[str, Any],
    prev_beat: Optional[Dict[str, Any]],
    t: float,
    layout_idx: int,
    left_margin_px: int,
    scroll_handover: bool = False,
    behind_cutout: bool = False,
    above_compact_card: bool = False,
):
    w, h = canvas.size
    safe_left = left_margin_px + int(w * 0.05)
    max_w = w - safe_left - int(w * 0.06)
    cx = (safe_left + (w - int(w * 0.05))) // 2

    start_t = float(cur_beat["start"])
    end_t = float(cur_beat["end"])
    dur = max(0.5, end_t - start_t)
    local_t = t - start_t

    if scroll_handover:
        p_in = ease_out_cubic(min(1.0, local_t / 0.55))
        cy_cur = int(lerp(h * 0.26, h * 0.42, p_in))
        a_cur = int(255 * p_in)
        _render_lyric_block(
            canvas,
            str(cur_beat["main"]),
            str(cur_beat.get("sub", "")),
            cx=cx,
            cy=cy_cur,
            alpha=a_cur,
            wipe_p=min(1.0, local_t / 0.42),
            tilt_deg=0.0,
            max_w=max_w,
        )
        if prev_beat is not None and local_t < 1.1:
            p_old = ease_out_cubic(local_t / 1.1)
            cy_old = int(lerp(h * 0.42, h * 0.78, p_old))
            a_old = int(235 * (1.0 - p_old))
            _render_lyric_block(
                canvas,
                str(prev_beat["main"]),
                str(prev_beat.get("sub", "")),
                cx=cx + int(w * 0.06),
                cy=cy_old,
                alpha=a_old,
                wipe_p=1.0,
                tilt_deg=0.0,
                max_w=max_w,
            )
    else:
        if above_compact_card:
            # Sits gracefully in upper star-trail sky directly above the compact floating photo
            y_modes = [int(h * 0.16), int(h * 0.19), int(h * 0.17), int(h * 0.20)]
            scale_mul = 0.92
        elif behind_cutout:
            # Giant depth-layered display peeking right behind foreground actor silhouettes (clear & cinematic!)
            y_modes = [int(h * 0.26), int(h * 0.30), int(h * 0.28), int(h * 0.31)]
            scale_mul = 1.24
        else:
            y_modes = [int(h * 0.24), int(h * 0.30), int(h * 0.38), int(h * 0.28)]
            scale_mul = 1.0

        cy = y_modes[layout_idx % len(y_modes)]
        if layout_idx % 5 == 4 and not behind_cutout:
            cx = int(cx + w * 0.06)
        tilt = -6.0 if (layout_idx % 4 == 2) else (4.0 if layout_idx % 7 == 5 else 0.0)
        wipe_p = ease_out_cubic(min(1.0, local_t / min(0.48, dur * 0.32)))
        fade_out = 1.0 if (dur - local_t) > 0.20 else max(0.0, (dur - local_t) / 0.20)
        alpha = int(255 * min(1.0, local_t / 0.10) * fade_out)
        drift_y = int(lerp(5, -5, ease_in_out_quint(min(1.0, local_t / dur))))
        _render_lyric_block(
            canvas,
            str(cur_beat["main"]),
            str(cur_beat.get("sub", "")),
            cx=cx,
            cy=cy + drift_y,
            alpha=alpha,
            wipe_p=wipe_p,
            tilt_deg=tilt,
            max_w=max_w,
            scale_mul=scale_mul,
        )


# ---------------------------------------------------------------------------
# 5. MASTER VIZHI-STYLE FULL SONG RENDERER v4
# ---------------------------------------------------------------------------

def render_vizhi_style_hinglish_song(
    audio_mp3: str,
    lyrics_json: str,
    cutout_paths: List[str],
    output_mp4: str,
    intro_video_mp4: Optional[str] = None,
    full_photo_paths: Optional[List[str]] = None,
    fps: int = 24,
    target_size: Tuple[int, int] = (1280, 720),
    max_duration: Optional[float] = None,
) -> str:
    w, h = target_size
    with open(lyrics_json, "r", encoding="utf-8") as f:
        beats = json.load(f)

    dur_probe = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", audio_mp3],
            text=True,
        ).strip()
    )
    total_dur = min(dur_probe, max_duration) if max_duration else dur_probe
    total_frames = int(round(total_dur * fps))

    clean_beats = [b for b in beats if float(b["start"]) < 205.5]
    first_lyric_t = float(clean_beats[0]["start"]) if clean_beats else 21.5

    if not full_photo_paths:
        full_photo_paths = cutout_paths[:2]

    print(
        f"🎬 [Vizhi-Style v4] Init: Z-depth text behind {len(cutout_paths[:2])} BG cutouts + "
        f"{len(full_photo_paths[:2])} compact borderless floating photos, clean soft transitions..."
    )
    star_arcs = build_star_arcs_meta(w)
    moon_sprite = build_3d_moon_sprite(340)
    moon_blur = moon_sprite.resize((520, 520), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(11))
    moon_tiny = moon_sprite.resize((90, 90), Image.Resampling.BILINEAR)
    sprocket_tile = build_sprocket_strip(86, h)
    corner_mask = build_rounded_corner_mask(w, h, radius=24)

    cutouts = prepare_clean_cutouts(cutout_paths, w, h)
    compact_photos = prepare_compact_floating_photos(full_photo_paths, w, h)

    intro_decoder = None
    if intro_video_mp4 and os.path.exists(intro_video_mp4):
        intro_decoder = StreamingVideoDecoder(intro_video_mp4, w, h, fps)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sky_dist = np.sqrt(((xx - w * 0.5) / (w * 0.58)) ** 2 + ((yy - h * 0.25) / (h * 0.65)) ** 2)
    sky_glow = np.clip(1.0 - sky_dist * 0.85, 0.0, 1.0) ** 1.4
    horizon = np.clip((yy - h * 0.68) / (h * 0.32), 0.0, 1.0)

    teal_base = np.zeros((h, w, 3), dtype=np.float32)
    teal_base[:, :, 0] = 6 + 18 * sky_glow + 84 * (horizon ** 1.55)
    teal_base[:, :, 1] = 42 + 148 * sky_glow * (1.0 - 0.72 * horizon)
    teal_base[:, :, 2] = 62 + 172 * sky_glow * (1.0 - 0.72 * horizon)
    teal_sky_pil = Image.fromarray(np.clip(teal_base, 0, 255).astype(np.uint8), "RGB")

    st_dist = np.sqrt(((xx - w * 0.52) / (w * 0.44)) ** 2 + ((yy - h * 0.42) / (h * 0.50)) ** 2)
    st_glow = np.clip(1.0 - st_dist, 0.0, 1.0) ** 1.55

    top_flood = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tfd = ImageDraw.Draw(top_flood, "RGBA")
    for fx in (w * 0.32, w * 0.52, w * 0.70):
        tfd.ellipse((int(fx - 95), -40, int(fx + 95), 110), fill=(255, 255, 255, 95))
    top_flood = top_flood.filter(ImageFilter.GaussianBlur(36))

    neon_colors = [
        (18, 255, 118),
        (24, 128, 255),
        (215, 38, 255),
        (16, 225, 210),
    ]
    neon_bgs = []
    for nc in neon_colors:
        bg_arr = np.zeros((h, w, 3), dtype=np.float32)
        for ch in range(3):
            bg_arr[:, :, ch] = (st_glow * 0.85 + (st_glow ** 2.4) * 0.45) * nc[ch]
        neon_bgs.append(Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA"))

    green_sky_arr = np.zeros((h, w, 3), dtype=np.float32)
    green_sky_arr[:, :, 0] = 16 + 38 * sky_glow
    green_sky_arr[:, :, 1] = 148 + 95 * sky_glow
    green_sky_arr[:, :, 2] = 68 + 85 * sky_glow
    green_sky_pil = Image.fromarray(np.clip(green_sky_arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    worlds_timeline = [
        (0.0,            first_lyric_t, "intro_video_clean",        0),
        (first_lyric_t,  40.5,          "star_trail_sky",           0),
        (40.5,           55.5,          "filter_sweep_wipe",        0),  # Compact floating photo 1 + 1x slow sweep
        (55.5,           71.5,          "moon_2d_3d_sky",           0),  # Slow monotonic moon drift
        (71.5,           94.5,          "sprocket_neon_silhouette", 1),  # Backlit silhouette + text BEHIND subject!
        (94.5,           115.0,         "filter_sweep_wipe",        1),  # Compact floating photo 2 + 1x slow sweep
        (115.0,          135.0,         "star_trail_sky",           1),  # Text & ribbons BEHIND BG cutout 2!
        (135.0,          147.0,         "sprocket_green_moon",      1),
        (147.0,          161.5,         "sprocket_gradient_scroll", 0),
        (161.5,          182.0,         "moon_2d_3d_sky",           1),
        (182.0,          205.5,         "sprocket_neon_silhouette", 0),  # Backlit silhouette + text BEHIND subject!
        (205.5,          232.0,         "filter_sweep_wipe",        0),  # Humming bridge: compact floating photo 1 + 1x slow sweep
        (232.0,          total_dur + 1, "outro_vinyl",              0),
    ]

    # Clean, gentle 0.36s crossfade dissolve (ZERO ugly sliding panels!)
    FADE_HALF = 0.18

    f_bodoni_sm = load_vizhi_font("bodoni", 26)
    f_bodoni_lg = load_vizhi_font("bodoni", 104)
    cached_intro_frame: Optional[Image.Image] = None

    def render_world_rgba(
        world_info: Tuple[float, float, str, int],
        t: float,
        cur_beat: Optional[Dict[str, Any]],
        cur_beat_idx: int,
        prev_beat: Optional[Dict[str, Any]],
        neon_idx: int,
        render_intro_new: bool = True,
    ) -> Image.Image:
        w_start, w_end, world, asset_idx = world_info
        w_dur = max(1.0, w_end - w_start)
        local_t = max(0.0, t - w_start)
        p_world = max(0.0, min(1.0, local_t / w_dur))

        left_margin = 0
        cut_pack = cutouts[asset_idx % len(cutouts)]
        card_pack = compact_photos[asset_idx % len(compact_photos)]

        if world == "intro_video_clean":
            nonlocal cached_intro_frame
            v_arr = None
            if render_intro_new and intro_decoder is not None:
                v_arr = intro_decoder.read_frame()
            if v_arr is not None:
                v_f = v_arr.astype(np.float32)
                v_f[:, :, 0] *= 0.86
                v_f[:, :, 1] *= 1.02
                v_f[:, :, 2] *= 1.08
                cached_intro_frame = Image.fromarray(np.clip(v_f, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
                frame = cached_intro_frame.copy()
            elif cached_intro_frame is not None:
                frame = cached_intro_frame.copy()
            else:
                frame = teal_sky_pil.copy().convert("RGBA")

        elif world == "star_trail_sky":
            frame = teal_sky_pil.copy().convert("RGBA")
            draw_rotating_star_trails(frame, t, star_arcs, int(w * 0.50), int(h * 0.22))

            # STEP 1 (MID-LAYER BEHIND SUBJECT): Draw ribbons + Hinglish lyrics BEFORE foreground cutout!
            if cur_beat is not None:
                bt = t - float(cur_beat["start"])
                r_col = (255, 118, 68, 175) if cur_beat_idx % 2 == 0 else (85, 245, 130, 165)
                draw_neon_paint_ribbon(frame, bt, r_col, seed=cur_beat_idx + 5)
                draw_vizhi_hinglish_lyric(
                    frame,
                    cur_beat=cur_beat,
                    prev_beat=prev_beat,
                    t=t,
                    layout_idx=cur_beat_idx,
                    left_margin_px=0,
                    scroll_handover=False,
                    behind_cutout=True,
                )

            # STEP 2 (FOREGROUND): Composite clean BG-removed couple IN FRONT so text & streaks pass BEHIND them!
            fg = cut_pack["graded"]
            sc_p = 0.90 + 0.05 * ease_in_out_sine(p_world)
            fw, fh = int(fg.width * sc_p), int(fg.height * sc_p)
            fg_r = fg.resize((fw, fh), Image.Resampling.BILINEAR)
            frame.alpha_composite(fg_r, (w // 2 - fw // 2, h - fh))

        elif world == "filter_sweep_wipe":
            # Full deep teal star-trail sky with COMPACT BORDERLESS FLOATING PHOTO inside it!
            color_frame = teal_sky_pil.copy().convert("RGBA")
            draw_rotating_star_trails(color_frame, t, star_arcs, int(w * 0.50), int(h * 0.22))

            cw, ch = card_pack["size"]
            cx_card = (w - cw) // 2
            # Placed gracefully center-lower so lyrics sit cleanly above without crowding
            cy_card = int(h * 0.56 - ch // 2 + math.sin(p_world * math.pi) * (-6))
            color_frame.alpha_composite(card_pack["color"], (cx_card, cy_card))

            # Prepare B&W version of the sky + compact photo for slow 1x L->R filter sweep
            bw_frame = teal_sky_pil.copy().convert("RGBA")
            draw_rotating_star_trails(bw_frame, t, star_arcs, int(w * 0.50), int(h * 0.22))
            bw_sky = ImageEnhance.Color(bw_frame.convert("RGB")).enhance(0.10)
            bw_sky = ImageEnhance.Contrast(bw_sky).enhance(1.16).convert("RGBA")
            bw_sky.alpha_composite(card_pack["bw"], (cx_card, cy_card))

            # ONE single slow Left -> Right sweep across full scene duration
            p_sweep = ease_in_out_sine(p_world)
            band_w = int(w * 0.42)
            x_left = int(lerp(-band_w * 0.85, w + band_w * 0.05, p_sweep))
            x_right = min(w, x_left + band_w)
            frame = color_frame
            xl = max(0, x_left)
            if x_right > xl:
                frame.paste(bw_sky.crop((xl, 0, x_right, h)), (xl, 0))
                d_sw = ImageDraw.Draw(frame, "RGBA")
                if x_left >= 0:
                    d_sw.line([(xl, 0), (xl, h)], fill=(255, 245, 225, 160), width=2)
                if x_right < w:
                    d_sw.line([(x_right, 0), (x_right, h)], fill=(255, 245, 225, 160), width=2)

            if cur_beat is not None:
                draw_vizhi_hinglish_lyric(
                    frame,
                    cur_beat=cur_beat,
                    prev_beat=prev_beat,
                    t=t,
                    layout_idx=cur_beat_idx,
                    left_margin_px=0,
                    scroll_handover=False,
                    above_compact_card=True,
                )

        elif world == "moon_2d_3d_sky":
            frame = teal_sky_pil.copy().convert("RGBA")
            draw_rotating_star_trails(frame, t, star_arcs, int(w * 0.50), int(h * 0.22))
            if cur_beat is not None:
                draw_neon_paint_ribbon(frame, t - float(cur_beat["start"]), (255, 95, 58, 185), seed=cur_beat_idx + 11, zigzag=True)

            p_m = ease_in_out_sine(p_world)
            if asset_idx % 2 == 0:
                mx = int(lerp(-55, w * 0.26, p_m))
                my = int(lerp(h * 0.62, h * 0.54, p_m))
                bx = int(lerp(w * 0.86, w * 0.52, p_m))
                by = int(h * 0.05)
            else:
                mx = int(lerp(w * 0.72, w * 0.36, p_m))
                my = int(lerp(h * 0.54, h * 0.62, p_m))
                bx = int(lerp(-140, w * 0.22, p_m))
                by = int(h * 0.08)

            # Background crisp moon behind text, blurred foreground moon slightly in front of edge
            frame.alpha_composite(moon_sprite, (mx, my))
            if cur_beat is not None:
                draw_vizhi_hinglish_lyric(
                    frame,
                    cur_beat=cur_beat,
                    prev_beat=prev_beat,
                    t=t,
                    layout_idx=cur_beat_idx,
                    left_margin_px=0,
                    scroll_handover=False,
                )
            frame.alpha_composite(moon_blur, (bx, by))

        elif world == "sprocket_neon_silhouette":
            left_margin = 86
            frame = neon_bgs[neon_idx % len(neon_colors)].copy()
            frame.alpha_composite(top_flood)

            # Lyrics BEHIND the dark backlit foreground silhouette!
            if cur_beat is not None:
                draw_vizhi_hinglish_lyric(
                    frame,
                    cur_beat=cur_beat,
                    prev_beat=prev_beat,
                    t=t,
                    layout_idx=cur_beat_idx,
                    left_margin_px=left_margin,
                    scroll_handover=False,
                    behind_cutout=True,
                )

            fg_sil = cut_pack["silhouette"]
            sc_s = 1.00 + 0.05 * ease_in_out_sine(p_world)
            fw, fh = int(fg_sil.width * sc_s), int(fg_sil.height * sc_s)
            frame.alpha_composite(fg_sil.resize((fw, fh), Image.Resampling.BILINEAR), (left_margin + (w - left_margin - fw) // 2, h - fh))
            sp_off = int((t * 115) % h)
            frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

        elif world == "sprocket_green_moon":
            left_margin = 86
            frame = green_sky_pil.copy()
            draw_rotating_star_trails(frame, t, star_arcs, int(w * 0.54), int(h * 0.24))
            if cur_beat is not None:
                draw_neon_paint_ribbon(frame, t - float(cur_beat["start"]), (255, 88, 175, 185), seed=cur_beat_idx + 17, zigzag=True)
            p_m = ease_in_out_sine(p_world)
            tx = int(lerp(110, 260, p_m))
            mx = int(lerp(w * 0.16, w * 0.44, p_m))
            frame.alpha_composite(moon_tiny, (tx, int(h * 0.72)))
            frame.alpha_composite(moon_sprite, (mx, int(h * 0.54)))
            if cur_beat is not None:
                draw_vizhi_hinglish_lyric(
                    frame,
                    cur_beat=cur_beat,
                    prev_beat=prev_beat,
                    t=t,
                    layout_idx=cur_beat_idx,
                    left_margin_px=left_margin,
                    scroll_handover=False,
                )
            sp_off = int((t * 115) % h)
            frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

        elif world == "sprocket_gradient_scroll":
            left_margin = 86
            grad = np.zeros((h, w, 3), dtype=np.float32)
            shift_c = ease_in_out_sine(p_world)
            grad[:, :, 0] = 24 + 98 * shift_c * sky_glow
            grad[:, :, 1] = 48 + 140 * (1.0 - shift_c) * sky_glow
            grad[:, :, 2] = 165 + 75 * sky_glow
            frame = Image.fromarray(np.clip(grad, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
            draw_rotating_star_trails(frame, t, star_arcs, int(w * 0.54), int(h * 0.24))
            if cur_beat is not None:
                draw_neon_paint_ribbon(frame, t - float(cur_beat["start"]), (255, 255, 255, 195), seed=cur_beat_idx + 21)
                draw_vizhi_hinglish_lyric(
                    frame,
                    cur_beat=cur_beat,
                    prev_beat=prev_beat,
                    t=t,
                    layout_idx=cur_beat_idx,
                    left_margin_px=left_margin,
                    scroll_handover=True,
                )
            sp_off = int((t * 115) % h)
            frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

        else:  # "outro_vinyl"
            if t < total_dur - 5.5:
                frame = neon_bgs[3].copy()
                ed = ImageDraw.Draw(frame, "RGBA")
                a_e = int(255 * min(1.0, local_t / 0.8))
                ed.text((w // 2, int(h * 0.34)), "K A I S E   H U A", font=f_bodoni_lg, fill=(245, 252, 255, a_e), anchor="mm")
                ed.text((w // 2, int(h * 0.49)), "VISHAL MISHRA   •   MANOJ MUNTASHIR   •   KABIR SINGH", font=f_bodoni_sm, fill=(200, 240, 255, a_e), anchor="mm")
                fg_sil = cutouts[0]["silhouette"]
                fw, fh = int(fg_sil.width * 0.90), int(fg_sil.height * 0.90)
                frame.alpha_composite(fg_sil.resize((fw, fh), Image.Resampling.BILINEAR), (w // 2 - fw // 2, h - fh))
            else:
                frame = Image.new("RGBA", (w, h), (252, 252, 252, 255))
                vd = ImageDraw.Draw(frame, "RGBA")
                vx, vy, vr = w // 2, h // 2, 130
                vd.ellipse((vx - vr, vy - vr, vx + vr, vy + vr), fill=(26, 26, 30, 255), outline=(60, 60, 66, 255), width=4)
                for gr in (110, 92, 74):
                    vd.ellipse((vx - gr, vy - gr, vx + gr, vy + gr), outline=(55, 55, 62, 190), width=1)
                vd.ellipse((vx - 40, vy - 40, vx + 40, vy + 40), fill=(225, 82, 48, 255))
                vd.ellipse((vx - 9, vy - 9, vx + 9, vy + 9), fill=(252, 252, 252, 255))
                sa = int((t * 140) % 360)
                vd.arc((vx - 115, vy - 115, vx + 115, vy + 115), start=sa, end=sa + 45, fill=(220, 220, 230, 120), width=4)

        return frame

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

    beat_cursor = 0
    neon_idx = 0
    last_beat_id = -1
    prev_beat: Optional[Dict[str, Any]] = None
    tl_idx = 0

    try:
        for f_idx in range(total_frames):
            t = f_idx / float(fps)

            while tl_idx < len(worlds_timeline) - 1 and t >= worlds_timeline[tl_idx][1]:
                tl_idx += 1

            while beat_cursor < len(clean_beats) and t > float(clean_beats[beat_cursor]["end"]):
                prev_beat = clean_beats[beat_cursor]
                beat_cursor += 1
            cur_beat = None
            cur_beat_idx = -1
            if beat_cursor < len(clean_beats) and float(clean_beats[beat_cursor]["start"]) <= t <= float(clean_beats[beat_cursor]["end"]):
                cur_beat = clean_beats[beat_cursor]
                cur_beat_idx = beat_cursor
                if cur_beat_idx != last_beat_id:
                    last_beat_id = cur_beat_idx
                    neon_idx = (neon_idx + 1) % len(neon_colors)

            cur_w_info = worlds_timeline[tl_idx]
            w_start, w_end, cur_w_name, _ = cur_w_info

            # Clean subtle crossfade dissolve at boundaries (NO sideways/vertical sliding panels!)
            frame = None
            if tl_idx < len(worlds_timeline) - 1 and t >= (w_end - FADE_HALF):
                next_w_info = worlds_timeline[tl_idx + 1]
                p_fade = ease_in_out_sine((t - (w_end - FADE_HALF)) / (2.0 * FADE_HALF))
                f_a = render_world_rgba(cur_w_info, t, cur_beat, cur_beat_idx, prev_beat, neon_idx, render_intro_new=(cur_w_name == "intro_video_clean"))
                f_b = render_world_rgba(next_w_info, t, cur_beat, cur_beat_idx, prev_beat, neon_idx, render_intro_new=False)
                frame = Image.blend(f_a, f_b, p_fade)
                del f_a, f_b
            elif tl_idx > 0 and t < (w_start + FADE_HALF):
                prev_w_info = worlds_timeline[tl_idx - 1]
                p_fade = ease_in_out_sine((t - (w_start - FADE_HALF)) / (2.0 * FADE_HALF))
                f_a = render_world_rgba(prev_w_info, t, cur_beat, cur_beat_idx, prev_beat, neon_idx, render_intro_new=False)
                f_b = render_world_rgba(cur_w_info, t, cur_beat, cur_beat_idx, prev_beat, neon_idx, render_intro_new=(cur_w_name == "intro_video_clean"))
                frame = Image.blend(f_a, f_b, p_fade)
                del f_a, f_b

            if frame is None:
                frame = render_world_rgba(cur_w_info, t, cur_beat, cur_beat_idx, prev_beat, neon_idx, render_intro_new=True)

            out_rgb = np.array(frame.convert("RGB"), dtype=np.float32) * corner_mask
            out_u8 = np.clip(out_rgb, 0, 255).astype(np.uint8)
            proc.stdin.write(out_u8.tobytes())

            del frame, out_rgb, out_u8
            if f_idx % 48 == 0:
                gc.collect()
    finally:
        if intro_decoder is not None:
            intro_decoder.close()
        if proc.stdin:
            try:
                proc.stdin.close()
            except Exception:
                pass
        proc.wait()

    print(f"🎵 [Vizhi-Style v4] Muxing audio into -> {output_mp4}...")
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
