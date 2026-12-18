"""
love_emotional_song_engine.py — Dynamic Per-Line 12-Scene Love-Emotional AE Engine
==================================================================================
Switches scene cleanly AT EVERY NEW LYRIC LINE so consecutive lyrics never look static or repetitive!
Features 12 distinct visual templates + 12 logo-free movie stills + 2 unclipped full-character cutouts:
  1. wine_rain_zdepth          - Velvet Burgundy Rain + Heartbeat ECG + Z-depth lyrics BEHIND cutout
  2. compact_memory_sweep      - Midnight Indigo Embers + Borderless Compact Card + 1x L->R Filter Sweep
  3. tungsten_ray_silhouette   - 35mm Warm Sprocket + Diagonal Tungsten Light Rays + Z-depth Silhouette
  4. bokeh_orbs_indigo         - Glass Amber/Rose Bokeh Orbs drifting monotonically + Rain + Ink Curve
  5. dual_tone_split_memory    - Split Velvet-Rose / Deep Slate canvas + Off-center Feathered Memory Card
  6. circular_lens_portal      - Soft Glowing Memory Iris Portal with Golden Orbital Bokeh Dots
  7. crimson_dusk_scroll       - 35mm Sprocket + Crimson-Amber Aurora + Vertical Scroll Lyric Handover
  8. mirror_reflection_dream   - Rainy Indigo Twilight Card + Rippling Horizon Reflection
  9. analog_35mm_trio_glide    - 3 Borderless 35mm Mini-Memories Gliding Calmly Left->Right
 10. rose_aurora_zdepth        - Rose-Gold to Twilight-Violet Aurora + Stardust Arcs + Z-depth Cutout
 11. candle_forest_sweep       - Warm Deep Forest-Moss & Candlelight Gold + Compact Memory + 1x Sweep
 12. rain_glass_bokeh_card     - Out-of-Focus Warm Streetlamp Rain-Glass Bokeh + Compact Couple Card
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


_FONT_CACHE: Dict[Tuple[str, int], ImageFont.ImageFont] = {}


def load_emo_font(style: str, size: int) -> ImageFont.ImageFont:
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


def ease_in_out_sine(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return -(math.cos(math.pi * x) - 1.0) / 2.0


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


# ---------------------------------------------------------------------------
# 1. PROCEDURAL ATMOSPHERE & MOTION ELEMENTS
# ---------------------------------------------------------------------------

def build_rain_and_embers_meta(w: int = 1280, h: int = 720) -> Tuple[List[Any], List[Any]]:
    rng = random.Random(7701)
    rain = [
        (rng.uniform(0, w * 1.15), rng.uniform(0, h), rng.uniform(220, 420), rng.uniform(18, 42), rng.randint(28, 72))
        for _ in range(72)
    ]
    embers = [
        (
            rng.uniform(0, w), rng.uniform(0, h), rng.uniform(18, 48), rng.uniform(10, 26),
            rng.uniform(0, math.tau), rng.randint(2, 4),
            (255, 198, 132) if rng.random() > 0.35 else (246, 138, 168), rng.randint(65, 145),
        )
        for _ in range(36)
    ]
    return rain, embers


def draw_rain_and_embers(frame: Image.Image, t: float, meta: Tuple[List[Any], List[Any]], embers_only: bool = False):
    w, h = frame.size
    rain, embers = meta
    d = ImageDraw.Draw(frame, "RGBA")

    if not embers_only:
        for x0, y0, sp, length, alpha in rain:
            cy = (y0 + t * sp) % (h + 60) - 30
            cx = (x0 - t * sp * 0.16) % (w + 80) - 40
            d.line([(cx, cy), (cx - length * 0.16, cy + length)], fill=(235, 220, 240, alpha), width=1)

    for x0, y0, vy, sway, ph, rad, col, alpha in embers:
        ey = (y0 - t * vy) % (h + 40) - 20
        ex = (x0 + math.sin(t * 0.7 + ph) * sway) % w
        pulse = int(alpha * (0.55 + 0.35 * math.sin(t * 1.4 + ph)))
        d.ellipse((ex - rad * 3.0, ey - rad * 3.0, ex + rad * 3.0, ey + rad * 3.0), fill=(col[0], col[1], col[2], max(8, pulse // 5)))
        d.ellipse((ex - rad * 1.6, ey - rad * 1.6, ex + rad * 1.6, ey + rad * 1.6), fill=(col[0], col[1], col[2], max(12, pulse // 2)))
        rc = max(1, rad * 0.55)
        d.ellipse((ex - rc, ey - rc, ex + rc, ey + rc), fill=(255, 245, 232, min(200, pulse)))


def draw_heartbeat_pulse_line(canvas: Image.Image, t: float, base_y: int, color_rgb: Tuple[int, int, int] = (255, 165, 130)):
    w, _ = canvas.size
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov, "RGBA")
    pts = []
    pulse_center = ((t * 0.42) % 1.2) - 0.1
    for x in range(0, w + 12, 12):
        u = x / float(w)
        dist = u - pulse_center
        env = math.exp(-(dist * 18.0) ** 2)
        wave = env * (-36.0 * math.sin(dist * 70.0)) + 4.0 * math.sin(u * 12.0 + t * 1.6)
        pts.append((x, base_y + wave))
    if len(pts) >= 2:
        od.line(pts, fill=(color_rgb[0], color_rgb[1], color_rgb[2], 95), width=6, joint="curve")
        od.line(pts, fill=(255, 244, 232, 160), width=2, joint="curve")
        canvas.alpha_composite(ov.filter(ImageFilter.GaussianBlur(1)))


def draw_rose_gold_ink_ribbon(canvas: Image.Image, local_t: float, color_rgba: Tuple[int, int, int, int], seed: int = 1):
    if local_t > 2.2:
        return
    w, h = canvas.size
    p = min(1.0, local_t / 1.0)
    fade = 1.0 if local_t < 1.3 else max(0.0, 1.0 - (local_t - 1.3) / 0.9)
    if fade <= 0.02:
        return
    rng = random.Random(seed)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov, "RGBA")
    p0 = (-w * 0.04, rng.uniform(h * 0.38, h * 0.78))
    p1 = (w * rng.uniform(0.32, 0.65), rng.uniform(h * 0.14, h * 0.42))
    p2 = (w * 1.05, rng.uniform(h * 0.25, h * 0.76))
    steps = max(2, int(26 * p))
    pts = [
        (
            (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u ** 2 * p2[0],
            (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u ** 2 * p2[1],
        )
        for u in (i / 26.0 for i in range(steps + 1))
    ]
    od.line(pts, fill=(color_rgba[0], color_rgba[1], color_rgba[2], int(color_rgba[3] * fade)), width=14, joint="curve")
    od.line(pts, fill=(255, 240, 224, int(130 * fade)), width=3, joint="curve")
    canvas.alpha_composite(ov.filter(ImageFilter.GaussianBlur(2)))


def build_bokeh_orb_sprite(size: int, rgb: Tuple[int, int, int]) -> Image.Image:
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = size * 0.40
    nx, ny = (xx - size * 0.5) / r, (yy - size * 0.5) / r
    dist = np.sqrt(nx * nx + ny * ny)
    core = np.clip(1.0 - dist, 0.0, 1.0) ** 1.4
    ring = np.exp(-((dist - 0.84) / 0.10) ** 2) * 0.65
    halo = np.exp(-(dist / 1.15) ** 2) * 0.32
    intensity = np.clip(core * 0.72 + ring + halo, 0.0, 1.0)
    spec = np.exp(-((nx + 0.38) ** 2 + (ny + 0.38) ** 2) / 0.14) * 0.48
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    for ch in range(3):
        rgba[:, :, ch] = np.clip(rgb[ch] * (0.65 + 0.35 * intensity) + spec * 255.0, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.where(dist < 1.24, np.clip((intensity * 0.82 + halo * 0.45) * 235.0, 0, 255).astype(np.uint8), 0)
    return Image.fromarray(rgba, "RGBA").filter(ImageFilter.GaussianBlur(2))


def build_warm_sprocket_strip(w_strip: int = 86, h: int = 720) -> Image.Image:
    tile = Image.new("RGBA", (w_strip, h * 2), (14, 7, 11, 255))
    d = ImageDraw.Draw(tile, "RGBA")
    d.line([(w_strip - 2, 0), (w_strip - 2, h * 2)], fill=(185, 128, 86, 175), width=2)
    hw, hh = int(w_strip * 0.56), 86
    hx0 = (w_strip - hw) // 2
    for y0 in range(0, h * 2, 144):
        d.rounded_rectangle((hx0 - 2, y0 + 20, hx0 + hw + 2, y0 + 20 + hh), radius=10, fill=(52, 26, 28, 240), outline=(145, 92, 68, 130), width=2)
        d.rounded_rectangle((hx0 + 2, y0 + 24, hx0 + hw - 2, y0 + 16 + hh), radius=8, fill=(22, 10, 14, 255))
    return tile


def build_rounded_corner_mask(w: int, h: int, radius: int = 24) -> np.ndarray:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    return (np.array(m, dtype=np.float32) / 255.0)[:, :, None]


# ---------------------------------------------------------------------------
# 2. MULTI-STILL ASSET PROCESSOR (2 Cutouts + Full Pool of 12 Borderless Photos)
# ---------------------------------------------------------------------------

def prepare_emo_cutouts(cutout_paths: List[str], w: int, h: int) -> List[Dict[str, Image.Image]]:
    out = []
    for p in cutout_paths[:2]:
        im = Image.open(p).convert("RGBA")
        sc = min((w * 0.58) / max(1, im.width), (h * 0.62) / max(1, im.height))
        nw, nh = max(20, int(im.width * sc)), max(20, int(im.height * sc))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)

        graded_rgb = ImageEnhance.Contrast(ImageEnhance.Color(resized.convert("RGB")).enhance(0.84)).enhance(1.14)
        gr_arr = np.array(graded_rgb, dtype=np.float32)
        gr_arr[:, :, 0] *= 1.07
        gr_arr[:, :, 1] *= 0.96
        gr_arr[:, :, 2] *= 0.88
        graded_rgba = Image.fromarray(np.clip(gr_arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

        a_np = np.array(resized.split()[3], dtype=np.float32)
        fade_rows = max(12, int(nh * 0.14))
        a_np[-fade_rows:, :] *= np.linspace(1.0, 0.16, fade_rows, dtype=np.float32)[:, None]
        alpha_soft = Image.fromarray(np.clip(a_np, 0, 255).astype(np.uint8), "L")
        graded_rgba.putalpha(alpha_soft)

        sil_arr = np.array(graded_rgba.convert("RGB"), dtype=np.float32)
        lum = 0.299 * sil_arr[:, :, 0] + 0.587 * sil_arr[:, :, 1] + 0.114 * sil_arr[:, :, 2]
        rim = np.clip((lum - 140.0) * 0.55, 0, 125)
        sil_rgba = Image.fromarray(np.stack([rim * 1.08, rim * 0.88, rim * 0.78], axis=2).astype(np.uint8), "RGB").convert("RGBA")
        sil_rgba.putalpha(alpha_soft)
        out.append({"graded": graded_rgba, "silhouette": sil_rgba})
    return out


def prepare_emo_photo_pool(photo_paths: List[str], w: int, h: int) -> List[Dict[str, Any]]:
    """
    Precomputes multiple borderless soft-feathered formats for every distinct movie photo:
      - `card`: (~56% size, feathered box) for memory sweep & split layouts
      - `iris`: soft radial circular vignette portal (no edges at all!)
      - `strip`: compact 35mm-height mini tile for horizontal triple glide
      - `blur_bg`: dreamy out-of-focus bokeh background wash
    """
    card_w, card_h = int(w * 0.52), int(h * 0.48)
    yy, xx = np.mgrid[0:card_h, 0:card_w].astype(np.float32)
    ax = np.minimum(np.clip(xx / 44.0, 0.0, 1.0), np.clip((card_w - 1 - xx) / 44.0, 0.0, 1.0))
    ay = np.minimum(np.clip(yy / 38.0, 0.0, 1.0), np.clip((card_h - 1 - yy) / 38.0, 0.0, 1.0))
    box_alpha = Image.fromarray(np.clip((np.sin(ax * 1.57) * np.sin(ay * 1.57)) ** 0.85 * 255.0, 0, 255).astype(np.uint8), "L")

    iris_d = int(h * 0.54)  # ~388x388 circle portal
    iy, ix = np.mgrid[0:iris_d, 0:iris_d].astype(np.float32)
    idist = np.sqrt(((ix - iris_d * 0.5) / (iris_d * 0.46)) ** 2 + ((iy - iris_d * 0.5) / (iris_d * 0.46)) ** 2)
    iris_alpha = Image.fromarray(np.clip((1.0 - np.clip(idist, 0.0, 1.0)) ** 0.6 * 255.0, 0, 255).astype(np.uint8), "L")

    sw, sh = int(w * 0.28), int(h * 0.28)
    sy, sx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    sax = np.minimum(np.clip(sx / 22.0, 0.0, 1.0), np.clip((sw - 1 - sx) / 22.0, 0.0, 1.0))
    say = np.minimum(np.clip(sy / 20.0, 0.0, 1.0), np.clip((sh - 1 - sy) / 20.0, 0.0, 1.0))
    strip_alpha = Image.fromarray(np.clip((np.sin(sax * 1.57) * np.sin(say * 1.57)) * 235.0, 0, 235).astype(np.uint8), "L")

    plates = []
    for p in photo_paths:
        im = Image.open(p).convert("RGB")
        # 1) Compact feathered card + B&W plate
        sc = max(card_w / max(1, im.width), card_h / max(1, im.height))
        rw, rh = int(im.width * sc), int(im.height * sc)
        im_r = im.resize((rw, rh), Image.Resampling.LANCZOS)
        c_crop = im_r.crop(((rw - card_w) // 2, (rh - card_h) // 2, (rw - card_w) // 2 + card_w, (rh - card_h) // 2 + card_h))
        arr = np.array(c_crop, dtype=np.float32)
        arr[:, :, 0] *= 1.06
        arr[:, :, 1] *= 0.94
        arr[:, :, 2] *= 0.85
        col_rgb = ImageEnhance.Contrast(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")).enhance(1.10)
        col_rgba = col_rgb.convert("RGBA"); col_rgba.putalpha(box_alpha)
        bw_rgb = ImageEnhance.Contrast(ImageEnhance.Color(col_rgb).enhance(0.10)).enhance(1.18)
        bw_rgba = bw_rgb.convert("RGBA"); bw_rgba.putalpha(box_alpha)

        # 2) Circular soft iris portal (gently lifted luminance so faces glow inside dark velvet vignette)
        isc = max(iris_d / max(1, im.width), iris_d / max(1, im.height))
        irw, irh = int(im.width * isc), int(im.height * isc)
        i_im = im.resize((irw, irh), Image.Resampling.LANCZOS).crop(((irw - iris_d) // 2, (irh - iris_d) // 2, (irw - iris_d) // 2 + iris_d, (irh - iris_d) // 2 + iris_d))
        i_im = ImageEnhance.Brightness(ImageEnhance.Contrast(i_im).enhance(1.12)).enhance(1.14)
        iris_rgba = i_im.convert("RGBA"); iris_rgba.putalpha(iris_alpha)

        # 3) Mini soft-edged strip frame
        st_im = col_rgb.resize((sw, sh), Image.Resampling.BILINEAR).convert("RGBA"); st_im.putalpha(strip_alpha)

        # 4) Soft atmospheric bokeh blur background
        blur_bg = ImageEnhance.Brightness(col_rgb.resize((w // 4, h // 4)).filter(ImageFilter.GaussianBlur(8))).enhance(0.45).resize((w, h), Image.Resampling.BILINEAR).convert("RGBA")

        plates.append({
            "color": col_rgba, "bw": bw_rgba, "size": (card_w, card_h),
            "iris": iris_rgba, "iris_d": iris_d,
            "strip": st_im, "strip_size": (sw, sh),
            "blur_bg": blur_bg,
        })
    return plates


# ---------------------------------------------------------------------------
# 3. KINETIC ROMANTIC-EMOTIONAL TYPOGRAPHY
# ---------------------------------------------------------------------------

def _render_emo_lyric_block(
    canvas: Image.Image, main_txt: str, sub_txt: str, cx: int, cy: int,
    alpha: int, wipe_p: float, tilt_deg: float, max_w: int, scale_mul: float = 1.0,
    style: str = "condensed",
):
    if not main_txt or alpha <= 4:
        return
    h = canvas.size[1]
    f_main = load_emo_font(style, max(60, int(h * 0.130 * scale_mul)))
    f_sub = load_emo_font("italic", max(25, int(h * 0.044 * min(1.15, scale_mul))))

    d_tmp = ImageDraw.Draw(canvas, "RGBA")
    mb = d_tmp.textbbox((0, 0), main_txt, font=f_main)
    mw, mh = mb[2] - mb[0], mb[3] - mb[1]
    if mw > max_w:
        f_main = load_emo_font(style, max(34, int(f_main.size * (max_w / max(1, mw)))))
        mb = d_tmp.textbbox((0, 0), main_txt, font=f_main)
        mw, mh = mb[2] - mb[0], mb[3] - mb[1]

    pad = 42
    sb_w = d_tmp.textbbox((0, 0), sub_txt, font=f_sub)[2] if sub_txt else 0
    layer_w = max(mw, sb_w) + pad * 2
    layer_h = mh + pad * 2 + 64
    txt_layer = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))

    glow = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))
    ImageDraw.Draw(glow, "RGBA").text((layer_w // 2, pad + mh // 2), main_txt, font=f_main, fill=(255, 168, 128, int(alpha * 0.50)), anchor="mm")
    txt_layer.alpha_composite(glow.filter(ImageFilter.GaussianBlur(7)))

    td = ImageDraw.Draw(txt_layer, "RGBA")
    td.text((layer_w // 2 + 3, pad + mh // 2 + 4), main_txt, font=f_main, fill=(10, 4, 8, int(alpha * 0.78)), anchor="mm")
    td.text((layer_w // 2, pad + mh // 2), main_txt, font=f_main, fill=(255, 248, 240, alpha), anchor="mm")
    if sub_txt:
        sy = pad + mh + 22
        td.text((layer_w // 2 + 2, sy + 2), sub_txt, font=f_sub, fill=(10, 4, 8, int(alpha * 0.80)), anchor="mm")
        td.text((layer_w // 2, sy), sub_txt, font=f_sub, fill=(255, 224, 206, int(alpha * 0.94)), anchor="mm")

    vis_w = max(8, int(layer_w * max(0.05, min(1.0, wipe_p))))
    wiped = txt_layer.crop((0, 0, vis_w, layer_h))
    if wiped.width < layer_w:
        padded = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))
        padded.paste(wiped, (0, 0))
        wiped = padded
    if abs(tilt_deg) > 0.2:
        wiped = wiped.rotate(tilt_deg, resample=Image.Resampling.BICUBIC, expand=True)

    dx = max(14, int(cx - wiped.width // 2))
    dy = max(12, int(cy - wiped.height // 2))
    canvas.alpha_composite(wiped, dest=(dx, dy))


def draw_emo_hinglish_lyric(
    canvas: Image.Image, cur_beat: Dict[str, Any], prev_beat: Optional[Dict[str, Any]],
    t: float, layout_idx: int, left_margin_px: int,
    scroll_handover: bool = False, behind_cutout: bool = False, above_compact_card: bool = False,
    custom_pos: Optional[Tuple[int, int]] = None, font_style: str = "condensed",
):
    w, h = canvas.size
    safe_left = left_margin_px + int(w * 0.05)
    max_w = w - safe_left - int(w * 0.06)
    cx = custom_pos[0] if custom_pos else (safe_left + (w - int(w * 0.05))) // 2

    start_t = float(cur_beat["start"])
    end_t = float(cur_beat["end"])
    dur = max(0.5, end_t - start_t)
    local_t = t - start_t

    if scroll_handover:
        p_in = ease_out_cubic(min(1.0, local_t / 0.50))
        _render_emo_lyric_block(
            canvas, str(cur_beat["main"]), str(cur_beat.get("sub", "")),
            cx=cx, cy=int(lerp(h * 0.26, h * 0.42, p_in)),
            alpha=int(255 * p_in), wipe_p=min(1.0, local_t / 0.38), tilt_deg=0.0, max_w=max_w, style=font_style,
        )
        if prev_beat is not None and local_t < 1.0:
            p_old = ease_out_cubic(local_t / 1.0)
            _render_emo_lyric_block(
                canvas, str(prev_beat["main"]), str(prev_beat.get("sub", "")),
                cx=cx + int(w * 0.06), cy=int(lerp(h * 0.42, h * 0.78, p_old)),
                alpha=int(235 * (1.0 - p_old)), wipe_p=1.0, tilt_deg=0.0, max_w=max_w, style=font_style,
            )
    else:
        if custom_pos:
            cy = custom_pos[1]
            scale_mul = 0.84
            max_w = int(w * 0.44)
        elif above_compact_card:
            cy = [int(h * 0.21), int(h * 0.22), int(h * 0.20), int(h * 0.22)][layout_idx % 4]
            scale_mul = 0.86
        elif behind_cutout:
            cy = [int(h * 0.28), int(h * 0.31), int(h * 0.29), int(h * 0.32)][layout_idx % 4]
            scale_mul = 1.15
        else:
            cy = [int(h * 0.27), int(h * 0.32), int(h * 0.38), int(h * 0.29)][layout_idx % 4]
            scale_mul = 0.96

        tilt = -5.0 if (layout_idx % 4 == 2 and not custom_pos) else (3.5 if layout_idx % 5 == 4 and not custom_pos else 0.0)
        wipe_p = ease_out_cubic(min(1.0, local_t / min(0.45, dur * 0.30)))
        fade_out = 1.0 if (dur - local_t) > 0.18 else max(0.0, (dur - local_t) / 0.18)
        alpha = int(255 * min(1.0, local_t / 0.10) * fade_out)
        drift_y = int(lerp(4, -4, ease_in_out_sine(min(1.0, local_t / dur))))
        _render_emo_lyric_block(
            canvas, str(cur_beat["main"]), str(cur_beat.get("sub", "")),
            cx=cx, cy=cy + drift_y, alpha=alpha, wipe_p=wipe_p, tilt_deg=tilt, max_w=max_w, scale_mul=scale_mul, style=font_style,
        )


# ---------------------------------------------------------------------------
# 4. MASTER PER-LINE 12-SCENE LOVE-EMOTIONAL RENDERER (CHANGES AT EVERY LINE!)
# ---------------------------------------------------------------------------

def render_love_emotional_song(
    audio_mp3: str,
    lyrics_json: str,
    cutout_paths: List[str],
    full_photo_paths: List[str],
    output_mp4: str,
    intro_video_mp4: Optional[str] = None,
    song_title_caps: str = "K H A I R I Y A T",
    credits_line: str = "ARIJIT SINGH   •   PRITAM   •   CHHICHHORE",
    fps: int = 24,
    target_size: Tuple[int, int] = (1280, 720),
    max_duration: Optional[float] = 223.0,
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

    outro_start = max(120.0, total_dur - 5.5)
    clean_beats = [b for b in beats if float(b["start"]) < outro_start - 0.5]
    first_lyric_t = float(clean_beats[0]["start"]) if clean_beats else 22.5

    rain_embers_meta = build_rain_and_embers_meta(w, h)
    orb_gold = build_bokeh_orb_sprite(280, (255, 194, 118))
    orb_rose_blur = build_bokeh_orb_sprite(440, (238, 114, 152)).filter(ImageFilter.GaussianBlur(12))
    orb_tiny = build_bokeh_orb_sprite(105, (255, 224, 178))
    sprocket_tile = build_warm_sprocket_strip(86, h)
    corner_mask = build_rounded_corner_mask(w, h, radius=24)

    cutouts = prepare_emo_cutouts(cutout_paths, w, h)
    photo_pool = prepare_emo_photo_pool(full_photo_paths, w, h)

    intro_decoder = None
    if intro_video_mp4 and os.path.exists(intro_video_mp4):
        intro_decoder = StreamingVideoDecoder(intro_video_mp4, w, h, fps)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sky_dist = np.sqrt(((xx - w * 0.5) / (w * 0.58)) ** 2 + ((yy - h * 0.25) / (h * 0.65)) ** 2)
    sky_glow = np.clip(1.0 - sky_dist * 0.85, 0.0, 1.0) ** 1.4
    horizon = np.clip((yy - h * 0.65) / (h * 0.35), 0.0, 1.0)

    def make_grad(c_dark, c_bright, c_bot):
        arr = np.zeros((h, w, 3), dtype=np.float32)
        for ch in range(3):
            arr[:, :, ch] = c_dark[ch] + c_bright[ch] * sky_glow + c_bot[ch] * (horizon ** 1.45)
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")

    wine_sky_pil = make_grad((30, 8, 22), (108, 34, 52), (55, 16, 20))
    indigo_sky_pil = make_grad((14, 18, 44), (44, 52, 112), (48, 22, 38))
    forest_gold_pil = make_grad((12, 24, 22), (46, 78, 52), (72, 42, 20))
    rose_violet_pil = make_grad((28, 12, 38), (128, 54, 96), (48, 24, 34))

    # Vertical split backdrop (Rose-Plum left | Twilight Slate-Gold right)
    x_mix = np.clip((xx - w * 0.44) / 36.0, 0.0, 1.0)
    w_arr = np.array(wine_sky_pil, dtype=np.float32)
    f_arr = np.array(indigo_sky_pil, dtype=np.float32)
    split_sky_pil = Image.fromarray(np.clip(w_arr * (1.0 - x_mix[:, :, None]) + f_arr * x_mix[:, :, None], 0, 255).astype(np.uint8), "RGB")

    # Volumetric diagonal rays for 35mm silhouette stages
    ray_angle = (xx * 0.55 + yy * 0.83) / float(w)
    ray_beams = np.exp(-((ray_angle - 0.25) / 0.14) ** 2) * 0.55 + np.exp(-((ray_angle - 0.55) / 0.18) ** 2) * 0.85
    st_dist = np.sqrt(((xx - w * 0.52) / (w * 0.44)) ** 2 + ((yy - h * 0.45) / (h * 0.50)) ** 2)
    st_glow = np.clip(1.0 - st_dist, 0.0, 1.0) ** 1.5
    stage_colors = [(255, 168, 86), (232, 82, 134), (168, 122, 245), (242, 126, 98)]
    stage_bgs = []
    for nc in stage_colors:
        bg_arr = np.zeros((h, w, 3), dtype=np.float32)
        illum = st_glow * 0.65 + ray_beams * 0.42
        for ch in range(3):
            bg_arr[:, :, ch] = illum * nc[ch]
        stage_bgs.append(Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA"))

    # 12 Distinct AE Scene Templates rotated so EVERY new lyric line switches scene & photo!
    SCENE_ROTATION = [
        "wine_rain_zdepth",
        "compact_memory_sweep",
        "circular_lens_portal",
        "tungsten_ray_silhouette",
        "dual_tone_split_memory",
        "bokeh_orbs_indigo",
        "analog_35mm_trio_glide",
        "candle_forest_sweep",
        "rose_aurora_zdepth",
        "rain_glass_bokeh_card",
        "crimson_dusk_scroll",
        "mirror_reflection_dream",
    ]

    # Build PER-LINE Timeline! Every beat boundary triggers a scene change!
    worlds_timeline: List[Tuple[float, float, str, int, int, Optional[Dict[str, Any]]]] = []
    worlds_timeline.append((0.0, first_lyric_t, "intro_video_clean", 0, 0, None))

    num_photos = max(1, len(photo_pool))
    for k, b in enumerate(clean_beats):
        seg_start = float(b["start"])
        next_start = float(clean_beats[k + 1]["start"]) if k + 1 < len(clean_beats) else outro_start
        gap_after = next_start - float(b["end"])
        scene_name = SCENE_ROTATION[k % len(SCENE_ROTATION)]
        # Pick distinct movie photo index coprime/offset to template so combinations stay varied across all 29 lines!
        photo_idx = (k * 5 + 3) % num_photos
        cut_idx = k % 2

        if gap_after > 5.0:
            # Vocal line has its own scene right up to end+1.2s, THEN instrumental bridge switches scene too!
            mid_cut = min(next_start - 0.5, float(b["end"]) + 1.2)
            worlds_timeline.append((seg_start, mid_cut, scene_name, photo_idx, cut_idx, b))
            br_scene = SCENE_ROTATION[(k + 6) % len(SCENE_ROTATION)]
            worlds_timeline.append((mid_cut, next_start, br_scene, (photo_idx + 1) % num_photos, (cut_idx + 1) % 2, None))
        else:
            worlds_timeline.append((seg_start, next_start, scene_name, photo_idx, cut_idx, b))

    worlds_timeline.append((outro_start, total_dur + 1.0, "outro_amber_vinyl", 0, 1, None))

    print(
        f"🔥 [Per-Line Dynamic AE] Built {len(worlds_timeline)} rapid scenes across {total_dur:.1f}s "
        f"(switches AT EVERY LYRIC LINE across {len(SCENE_ROTATION)} distinct templates + {num_photos} clean photos)!"
    )

    # Crisp fast crossfade dissolve (0.26s) right on new line entrance!
    FADE_HALF = 0.13
    f_bodoni_sm = load_emo_font("bodoni", 25)
    f_bodoni_lg = load_emo_font("bodoni", 96)
    cached_intro_frame: Optional[Image.Image] = None

    def render_world_rgba(
        world_info: Tuple[float, float, str, int, int, Optional[Dict[str, Any]]],
        t: float,
        cur_beat: Optional[Dict[str, Any]],
        cur_beat_idx: int,
        prev_beat: Optional[Dict[str, Any]],
        stage_idx: int,
        render_intro_new: bool = True,
    ) -> Image.Image:
        w_start, w_end, world, p_idx, c_idx, _ = world_info
        w_dur = max(0.8, w_end - w_start)
        local_t = max(0.0, t - w_start)
        p_world = max(0.0, min(1.0, local_t / w_dur))

        left_margin = 0
        cut_pack = cutouts[c_idx % len(cutouts)]
        card_pack = photo_pool[p_idx % len(photo_pool)]
        card_alt1 = photo_pool[(p_idx + 3) % len(photo_pool)]
        card_alt2 = photo_pool[(p_idx + 7) % len(photo_pool)]

        if world == "intro_video_clean":
            nonlocal cached_intro_frame
            v_arr = intro_decoder.read_frame() if (render_intro_new and intro_decoder is not None) else None
            if v_arr is not None:
                v_f = v_arr.astype(np.float32)
                v_f[:, :, 0] *= 1.05
                v_f[:, :, 1] *= 0.96
                v_f[:, :, 2] *= 0.88
                cached_intro_frame = Image.fromarray(np.clip(v_f, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
                frame = cached_intro_frame.copy()
            elif cached_intro_frame is not None:
                frame = cached_intro_frame.copy()
            else:
                frame = wine_sky_pil.copy().convert("RGBA")

        elif world == "wine_rain_zdepth":
            frame = wine_sky_pil.copy().convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=False)
            draw_heartbeat_pulse_line(frame, t, int(h * 0.56), color_rgb=(255, 162, 128))
            if cur_beat is not None:
                draw_rose_gold_ink_ribbon(frame, t - float(cur_beat["start"]), (255, 182, 118, 175), seed=cur_beat_idx + 9)
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, 0, behind_cutout=True)
            fg = cut_pack["graded"]
            sc_p = 0.92 + 0.05 * ease_in_out_sine(p_world)
            fw, fh = int(fg.width * sc_p), int(fg.height * sc_p)
            frame.alpha_composite(fg.resize((fw, fh), Image.Resampling.BILINEAR), (w // 2 - fw // 2, h - fh))

        elif world == "rose_aurora_zdepth":
            frame = rose_violet_pil.copy().convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=True)
            if cur_beat is not None:
                draw_rose_gold_ink_ribbon(frame, t - float(cur_beat["start"]), (248, 142, 186, 185), seed=cur_beat_idx + 17)
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, 0, behind_cutout=True, font_style="bodoni")
            fg = cut_pack["graded"]
            sc_p = 0.94 + 0.05 * ease_in_out_sine(p_world)
            fw, fh = int(fg.width * sc_p), int(fg.height * sc_p)
            frame.alpha_composite(fg.resize((fw, fh), Image.Resampling.BILINEAR), (w // 2 - fw // 2, h - fh))

        elif world in ("compact_memory_sweep", "candle_forest_sweep"):
            base_sky = indigo_sky_pil if world == "compact_memory_sweep" else forest_gold_pil
            frame = base_sky.copy().convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=True)
            cw, ch = card_pack["size"]
            cx_c = (w - cw) // 2
            cy_c = int(h * 0.61 - ch // 2 + math.sin(p_world * math.pi) * (-5))
            frame.alpha_composite(card_pack["color"], (cx_c, cy_c))

            bw_sky = base_sky.copy().convert("RGBA")
            bw_sky = ImageEnhance.Contrast(ImageEnhance.Color(bw_sky.convert("RGB")).enhance(0.10)).enhance(1.16).convert("RGBA")
            bw_sky.alpha_composite(card_pack["bw"], (cx_c, cy_c))

            # 1x slow smooth Left -> Right sweep across this line
            p_s = ease_in_out_sine(p_world)
            bw_w = int(w * 0.42)
            x_l = int(lerp(-bw_w * 0.85, w + bw_w * 0.05, p_s))
            x_r = min(w, x_l + bw_w)
            xl = max(0, x_l)
            if x_r > xl:
                frame.paste(bw_sky.crop((xl, 0, x_r, h)), (xl, 0))
                d_sw = ImageDraw.Draw(frame, "RGBA")
                if x_l >= 0: d_sw.line([(xl, 0), (xl, h)], fill=(255, 224, 192, 160), width=2)
                if x_r < w:  d_sw.line([(x_r, 0), (x_r, h)], fill=(255, 224, 192, 160), width=2)
            if cur_beat is not None:
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, 0, above_compact_card=True)

        elif world == "circular_lens_portal":
            frame = wine_sky_pil.copy().convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=False)
            idim = card_pack["iris_d"]
            ix = int(lerp(w * 0.14, w * 0.18, p_world)) if p_idx % 2 == 0 else int(w - idim - w * 0.14)
            iy = int(h * 0.52 - idim // 2)
            frame.alpha_composite(card_pack["iris"], (ix, iy))
            # Soft glowing gold halo ring subtly pulsing around iris portal
            ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(ov, "RGBA").ellipse((ix + 12, iy + 12, ix + idim - 12, iy + idim - 12), outline=(255, 198, 138, 110), width=3)
            frame.alpha_composite(ov.filter(ImageFilter.GaussianBlur(2)))
            if cur_beat is not None:
                # Place lyric cleanly on the opposite open side of the iris portal!
                tx = int(w * 0.68) if p_idx % 2 == 0 else int(w * 0.32)
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, 0, custom_pos=(tx, int(h * 0.46)), font_style="bodoni")

        elif world == "dual_tone_split_memory":
            frame = split_sky_pil.copy().convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=True)
            cw, ch = card_pack["size"]
            # Off-center feathered card balanced asymmetrically with stacked typography!
            cx_c = int(w * 0.34 - cw // 2) if p_idx % 2 == 0 else int(w * 0.66 - cw // 2)
            cy_c = int(h * 0.61 - ch // 2)
            frame.alpha_composite(card_pack["color"], (cx_c, cy_c))
            if cur_beat is not None:
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, 0, above_compact_card=True)

        elif world == "bokeh_orbs_indigo":
            frame = indigo_sky_pil.copy().convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=False)
            if cur_beat is not None:
                draw_rose_gold_ink_ribbon(frame, t - float(cur_beat["start"]), (255, 190, 128, 180), seed=cur_beat_idx + 13)
            p_m = ease_in_out_sine(p_world)
            if p_idx % 2 == 0:
                ox1, oy1 = int(lerp(-40, w * 0.30, p_m)), int(lerp(h * 0.62, h * 0.54, p_m))
                ox2, oy2 = int(lerp(w * 0.84, w * 0.48, p_m)), int(h * 0.08)
                otx = int(lerp(w * 0.14, w * 0.36, p_m))
            else:
                ox1, oy1 = int(lerp(w * 0.72, w * 0.34, p_m)), int(lerp(h * 0.54, h * 0.62, p_m))
                ox2, oy2 = int(lerp(-120, w * 0.24, p_m)), int(h * 0.10)
                otx = int(lerp(w * 0.78, w * 0.52, p_m))
            frame.alpha_composite(orb_tiny, (otx, int(h * 0.22)))
            frame.alpha_composite(orb_gold, (ox1, oy1))
            if cur_beat is not None:
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, 0)
            frame.alpha_composite(orb_rose_blur, (ox2, oy2))

        elif world == "analog_35mm_trio_glide":
            frame = wine_sky_pil.copy().convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=True)
            sw, sh = card_pack["strip_size"]
            base_x = int(lerp(-60, 80, ease_in_out_sine(p_world)))
            y_strip = int(h * 0.54)
            for si, st_pack in enumerate((card_pack, card_alt1, card_alt2)):
                px = base_x + 48 + si * (sw + 36)
                py = y_strip + (si % 2) * 18
                if -sw < px < w:
                    frame.alpha_composite(st_pack["strip"], (px, py))
            if cur_beat is not None:
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, 0, above_compact_card=True, font_style="bodoni")

        elif world == "tungsten_ray_silhouette":
            left_margin = 86
            frame = stage_bgs[stage_idx % len(stage_bgs)].copy()
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=True)
            if cur_beat is not None:
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, left_margin, behind_cutout=True)
            fg_sil = cut_pack["silhouette"]
            sc_s = 1.00 + 0.05 * ease_in_out_sine(p_world)
            fw, fh = int(fg_sil.width * sc_s), int(fg_sil.height * sc_s)
            frame.alpha_composite(fg_sil.resize((fw, fh), Image.Resampling.BILINEAR), (left_margin + (w - left_margin - fw) // 2, h - fh))
            sp_off = int((t * 110) % h)
            frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

        elif world == "crimson_dusk_scroll":
            left_margin = 86
            grad = np.zeros((h, w, 3), dtype=np.float32)
            sh = ease_in_out_sine(p_world)
            grad[:, :, 0] = 48 + 125 * sh * sky_glow
            grad[:, :, 1] = 24 + 68 * sh * sky_glow
            grad[:, :, 2] = 68 + 85 * (1.0 - sh) * sky_glow
            frame = Image.fromarray(np.clip(grad, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=False)
            if cur_beat is not None:
                draw_rose_gold_ink_ribbon(frame, t - float(cur_beat["start"]), (255, 224, 185, 190), seed=cur_beat_idx + 21)
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, left_margin, scroll_handover=True)
            sp_off = int((t * 110) % h)
            frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

        elif world == "mirror_reflection_dream":
            frame = indigo_sky_pil.copy().convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=False)
            cw, ch = card_pack["size"]
            cx_c = (w - cw) // 2
            cy_c = int(h * 0.56 - ch // 2)
            frame.alpha_composite(card_pack["color"], (cx_c, cy_c))
            # Subtle moody upside-down blurred mirror water reflection below card
            refl = card_pack["color"].transpose(Image.Transpose.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(5))
            r_arr = np.array(refl, dtype=np.float32)
            r_arr[:, :, 3] *= np.linspace(0.38, 0.0, refl.height, dtype=np.float32)[:, None]
            frame.alpha_composite(Image.fromarray(np.clip(r_arr, 0, 255).astype(np.uint8), "RGBA"), (cx_c, cy_c + ch - 28))
            if cur_beat is not None:
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, 0, above_compact_card=True)

        elif world == "rain_glass_bokeh_card":
            # Soft out-of-focus cinematic ambient backdrop of alternate still + crisp floating memory!
            frame = card_alt1["blur_bg"].copy()
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=False)
            cw, ch = card_pack["size"]
            cx_c = int(w * 0.50 - cw // 2)
            cy_c = int(h * 0.61 - ch // 2)
            frame.alpha_composite(card_pack["color"], (cx_c, cy_c))
            if cur_beat is not None:
                draw_emo_hinglish_lyric(frame, cur_beat, prev_beat, t, cur_beat_idx, 0, above_compact_card=True, font_style="bodoni")

        else:  # "outro_amber_vinyl"
            if t < total_dur - 2.6:
                frame = stage_bgs[0].copy()
                draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=True)
                ed = ImageDraw.Draw(frame, "RGBA")
                a_e = int(255 * min(1.0, local_t / 0.6))
                ed.text((w // 2, int(h * 0.34)), song_title_caps, font=f_bodoni_lg, fill=(255, 248, 240, a_e), anchor="mm")
                ed.text((w // 2, int(h * 0.49)), credits_line, font=f_bodoni_sm, fill=(255, 214, 185, a_e), anchor="mm")
                fg_sil = cutouts[1]["silhouette"]
                fw, fh = int(fg_sil.width * 0.90), int(fg_sil.height * 0.90)
                frame.alpha_composite(fg_sil.resize((fw, fh), Image.Resampling.BILINEAR), (w // 2 - fw // 2, h - fh))
            else:
                frame = Image.new("RGBA", (w, h), (250, 242, 234, 255))
                vd = ImageDraw.Draw(frame, "RGBA")
                vx, vy, vr = w // 2, h // 2, 130
                vd.ellipse((vx - vr, vy - vr, vx + vr, vy + vr), fill=(32, 20, 26, 255), outline=(78, 52, 58, 255), width=4)
                for gr in (110, 92, 74):
                    vd.ellipse((vx - gr, vy - gr, vx + gr, vy + gr), outline=(68, 44, 52, 190), width=1)
                vd.ellipse((vx - 40, vy - 40, vx + 40, vy + 40), fill=(214, 92, 108, 255))
                vd.ellipse((vx - 9, vy - 9, vx + 9, vy + 9), fill=(250, 242, 234, 255))
                sa = int((t * 140) % 360)
                vd.arc((vx - 115, vy - 115, vx + 115, vy + 115), start=sa, end=sa + 45, fill=(245, 220, 205, 130), width=4)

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
    stage_idx = 0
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
                    stage_idx = (stage_idx + 1) % len(stage_colors)

            cur_w_info = worlds_timeline[tl_idx]
            w_start, w_end, cur_w_name, _, _, _ = cur_w_info

            frame = None
            if tl_idx < len(worlds_timeline) - 1 and t >= (w_end - FADE_HALF):
                next_w_info = worlds_timeline[tl_idx + 1]
                p_fade = ease_in_out_sine((t - (w_end - FADE_HALF)) / (2.0 * FADE_HALF))
                f_a = render_world_rgba(cur_w_info, t, cur_beat, cur_beat_idx, prev_beat, stage_idx, render_intro_new=(cur_w_name == "intro_video_clean"))
                f_b = render_world_rgba(next_w_info, t, cur_beat, cur_beat_idx, prev_beat, stage_idx, render_intro_new=False)
                frame = Image.blend(f_a, f_b, p_fade)
                del f_a, f_b
            elif tl_idx > 0 and t < (w_start + FADE_HALF):
                prev_w_info = worlds_timeline[tl_idx - 1]
                p_fade = ease_in_out_sine((t - (w_start - FADE_HALF)) / (2.0 * FADE_HALF))
                f_a = render_world_rgba(prev_w_info, t, cur_beat, cur_beat_idx, prev_beat, stage_idx, render_intro_new=False)
                f_b = render_world_rgba(cur_w_info, t, cur_beat, cur_beat_idx, prev_beat, stage_idx, render_intro_new=(cur_w_name == "intro_video_clean"))
                frame = Image.blend(f_a, f_b, p_fade)
                del f_a, f_b

            if frame is None:
                frame = render_world_rgba(cur_w_info, t, cur_beat, cur_beat_idx, prev_beat, stage_idx, render_intro_new=True)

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

    print(f"💔 [Per-Line Dynamic AE] Muxing 3:43 audio -> {output_mp4}...")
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
