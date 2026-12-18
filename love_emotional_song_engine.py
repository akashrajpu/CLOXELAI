"""
love_emotional_song_engine.py — Dedicated Love-Emotional AE Motion Graphics Engine
===================================================================================
Distinct aesthetic engineered for romantic / heartbreak / longing Hindi songs (e.g., Khairiyat):
  - Warm Midnight Wine / Velvet Plum / Amber-Rose / Indigo Rain palette (distinct from cyan star-trails)
  - Clean logo-free movie clip intro (0s -> first vocal beat) with ZERO text until singing starts
  - 2 unclipped full-character BG-removed cutouts with Z-DEPTH layering (lyrics, ink ribbons & heartbeat pulse BEHIND subject)
  - 2 compact borderless NO-BG-removed movie memory photos (~56% size, smooth sine-feathered vignette, NO harsh borders)
  - Slow 1x Left->Right Warm-Color to Sepia-Charcoal Memory Filter Sweep per scene
  - Soft glowing Amber & Rose-Gold Glass Bokeh Orbs gliding monotonically Left->Right / Right->Left
  - Falling atmospheric rain streaks + rising candlelight embers + diagonal volumetric tungsten rays + 35mm vintage film perforations
  - Clean soft optical dissolve transitions + warm amber vinyl ending right at trimmed target end (3:43 / 223s)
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
# 1. LOVE-EMOTIONAL CODE ELEMENTS: RAIN, CANDLELIGHT EMBERS, GLASS BOKEH ORBS
# ---------------------------------------------------------------------------

def build_rain_and_embers_meta(w: int = 1280, h: int = 720) -> Tuple[List[Any], List[Any]]:
    rng = random.Random(7701)
    rain = []
    for _ in range(72):
        x0 = rng.uniform(0, w * 1.15)
        y0 = rng.uniform(0, h)
        speed = rng.uniform(220, 420)
        length = rng.uniform(18, 42)
        alpha = rng.randint(28, 76)
        rain.append((x0, y0, speed, length, alpha))

    embers = []
    for _ in range(38):
        x0 = rng.uniform(0, w)
        y0 = rng.uniform(0, h)
        vy = rng.uniform(18, 48)
        sway = rng.uniform(10, 26)
        phase = rng.uniform(0, math.tau)
        rad = rng.randint(2, 5)
        col = (255, 198, 132) if rng.random() > 0.35 else (246, 138, 168)
        alpha = rng.randint(75, 165)
        embers.append((x0, y0, vy, sway, phase, rad, col, alpha))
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
        r_outer = rad * 3.0
        d.ellipse((ex - r_outer, ey - r_outer, ex + r_outer, ey + r_outer), fill=(col[0], col[1], col[2], max(8, pulse // 5)))
        r_mid = rad * 1.6
        d.ellipse((ex - r_mid, ey - r_mid, ex + r_mid, ey + r_mid), fill=(col[0], col[1], col[2], max(12, pulse // 2)))
        r_core = max(1, rad * 0.55)
        d.ellipse((ex - r_core, ey - r_core, ex + r_core, ey + r_core), fill=(255, 245, 232, min(210, pulse)))


def draw_heartbeat_pulse_line(canvas: Image.Image, t: float, local_beat_t: float, base_y: int, color_rgb: Tuple[int, int, int] = (255, 165, 130)):
    """Draws a subtle glowing emotional pulse / ECG ribbon horizontally behind subjects."""
    w, _ = canvas.size
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov, "RGBA")
    pts = []
    pulse_center = ((t * 0.35) % 1.2) - 0.1
    step = 10
    for x in range(0, w + step, step):
        u = x / float(w)
        dist = u - pulse_center
        # Subtle cardiac waveform spike moving calmly L->R
        env = math.exp(-(dist * 18.0) ** 2)
        wave = env * (-36.0 * math.sin(dist * 70.0)) + 4.0 * math.sin(u * 12.0 + t * 1.6)
        pts.append((x, base_y + wave))
    if len(pts) >= 2:
        od.line(pts, fill=(color_rgb[0], color_rgb[1], color_rgb[2], 95), width=6, joint="curve")
        od.line(pts, fill=(255, 244, 232, 160), width=2, joint="curve")
        ov = ov.filter(ImageFilter.GaussianBlur(1))
        canvas.alpha_composite(ov)


def draw_rose_gold_ink_ribbon(canvas: Image.Image, local_t: float, color_rgba: Tuple[int, int, int, int], seed: int = 1):
    if local_t > 1.8:
        return
    w, h = canvas.size
    p = min(1.0, local_t / 1.1)
    fade = 1.0 if local_t < 1.1 else max(0.0, 1.0 - (local_t - 1.1) / 0.7)
    if fade <= 0.02:
        return
    rng = random.Random(seed)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov, "RGBA")
    p0 = (-w * 0.04, rng.uniform(h * 0.42, h * 0.80))
    p1 = (w * rng.uniform(0.32, 0.65), rng.uniform(h * 0.14, h * 0.38))
    p2 = (w * 1.05, rng.uniform(h * 0.28, h * 0.76))
    pts = []
    steps = max(2, int(26 * p))
    for i in range(steps + 1):
        u = i / 26.0
        pts.append((
            (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u ** 2 * p2[0],
            (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u ** 2 * p2[1],
        ))
    od.line(pts, fill=(color_rgba[0], color_rgba[1], color_rgba[2], int(color_rgba[3] * fade)), width=14, joint="curve")
    od.line(pts, fill=(255, 240, 224, int(130 * fade)), width=3, joint="curve")
    ov = ov.filter(ImageFilter.GaussianBlur(2))
    canvas.alpha_composite(ov)


def build_bokeh_orb_sprite(size: int, rgb: Tuple[int, int, int]) -> Image.Image:
    """Soft candlelight / rose-gold glass Bokeh orb sprite (distinct from grey lunar craters!)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = size * 0.40
    cx = cy = size * 0.5
    nx, ny = (xx - cx) / r, (yy - cy) / r
    dist = np.sqrt(nx * nx + ny * ny)

    # Glassy optical bokeh ring + luminous warm core + soft edge feather
    core = np.clip(1.0 - dist, 0.0, 1.0) ** 1.4
    ring = np.exp(-((dist - 0.84) / 0.10) ** 2) * 0.65
    halo = np.exp(-(dist / 1.15) ** 2) * 0.32
    intensity = np.clip(core * 0.72 + ring + halo, 0.0, 1.0)

    # Top-left warm specular sheen
    spec = np.exp(-((nx + 0.38) ** 2 + (ny + 0.38) ** 2) / 0.14) * 0.48
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    for ch in range(3):
        val = rgb[ch] * (0.65 + 0.35 * intensity) + spec * 255.0
        rgba[:, :, ch] = np.clip(val, 0, 255).astype(np.uint8)
    alpha = np.clip((intensity * 0.82 + halo * 0.45) * 235.0, 0, 255)
    rgba[:, :, 3] = np.where(dist < 1.24, alpha.astype(np.uint8), 0)
    return Image.fromarray(rgba, "RGBA").filter(ImageFilter.GaussianBlur(2))


def build_warm_sprocket_strip(w_strip: int = 86, h: int = 720) -> Image.Image:
    tile = Image.new("RGBA", (w_strip, h * 2), (14, 7, 11, 255))
    d = ImageDraw.Draw(tile, "RGBA")
    d.line([(w_strip - 2, 0), (w_strip - 2, h * 2)], fill=(185, 128, 86, 175), width=2)
    pitch = 144
    hw, hh = int(w_strip * 0.56), 86
    hx0 = (w_strip - hw) // 2
    for y0 in range(0, h * 2, pitch):
        d.rounded_rectangle((hx0 - 2, y0 + 20, hx0 + hw + 2, y0 + 20 + hh), radius=10, fill=(52, 26, 28, 240), outline=(145, 92, 68, 130), width=2)
        d.rounded_rectangle((hx0 + 2, y0 + 24, hx0 + hw - 2, y0 + 16 + hh), radius=8, fill=(22, 10, 14, 255))
    return tile


def build_rounded_corner_mask(w: int, h: int, radius: int = 24) -> np.ndarray:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    return (np.array(m, dtype=np.float32) / 255.0)[:, :, None]


# ---------------------------------------------------------------------------
# 2. DUAL-ASSET PIPELINE (2 CLEAN CUTOUTS + 2 COMPACT BORDERLESS MEMORY CARDS)
# ---------------------------------------------------------------------------

def prepare_emo_cutouts(cutout_paths: List[str], w: int, h: int) -> List[Dict[str, Image.Image]]:
    out = []
    for p in cutout_paths[:2]:
        im = Image.open(p).convert("RGBA")
        max_h = int(h * 0.62)
        max_w = int(w * 0.60)
        sc = min(max_w / max(1, im.width), max_h / max(1, im.height))
        nw, nh = max(20, int(im.width * sc)), max(20, int(im.height * sc))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)

        # Warm sepia-amber emotional skin/cloth grade
        graded_rgb = ImageEnhance.Color(resized.convert("RGB")).enhance(0.84)
        graded_rgb = ImageEnhance.Contrast(graded_rgb).enhance(1.14)
        gr_arr = np.array(graded_rgb, dtype=np.float32)
        gr_arr[:, :, 0] *= 1.07
        gr_arr[:, :, 1] *= 0.96
        gr_arr[:, :, 2] *= 0.88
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
        sil_rgb = np.stack([rim * 1.08, rim * 0.88, rim * 0.78], axis=2).astype(np.uint8)
        sil_rgba = Image.fromarray(sil_rgb, "RGB").convert("RGBA")
        sil_rgba.putalpha(alpha_soft)

        out.append({"graded": graded_rgba, "silhouette": sil_rgba})
    return out


def prepare_emo_compact_cards(photo_paths: List[str], w: int, h: int) -> List[Dict[str, Image.Image]]:
    card_w = int(w * 0.56)
    card_h = int(h * 0.54)
    yy, xx = np.mgrid[0:card_h, 0:card_w].astype(np.float32)
    fx, fy = 44.0, 38.0
    ax = np.minimum(np.clip(xx / fx, 0.0, 1.0), np.clip((card_w - 1 - xx) / fx, 0.0, 1.0))
    ay = np.minimum(np.clip(yy / fy, 0.0, 1.0), np.clip((card_h - 1 - yy) / fy, 0.0, 1.0))
    alpha_mask = (np.sin(ax * (math.pi / 2.0)) * np.sin(ay * (math.pi / 2.0))) ** 0.85
    alpha_pil = Image.fromarray(np.clip(alpha_mask * 255.0, 0, 255).astype(np.uint8), "L")

    plates = []
    for p in photo_paths[:2]:
        im = Image.open(p).convert("RGB")
        sc = max(card_w / max(1, im.width), card_h / max(1, im.height))
        rw, rh = int(im.width * sc), int(im.height * sc)
        im_r = im.resize((rw, rh), Image.Resampling.LANCZOS)
        crop_rgb = im_r.crop((max(0, (rw - card_w) // 2), max(0, (rh - card_h) // 2), max(0, (rw - card_w) // 2) + card_w, max(0, (rh - card_h) // 2) + card_h))

        # Warm vintage-amber / twilight memory tint (totally different from teal!)
        arr = np.array(crop_rgb, dtype=np.float32)
        arr[:, :, 0] *= 1.06
        arr[:, :, 1] *= 0.94
        arr[:, :, 2] *= 0.84
        col_rgb = ImageEnhance.Contrast(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")).enhance(1.10)
        col_rgba = col_rgb.convert("RGBA")
        col_rgba.putalpha(alpha_pil)

        # Nostalgic silver-charcoal fading memory filter plate for 1x slow sweep
        bw_rgb = ImageEnhance.Color(col_rgb).enhance(0.10)
        bw_rgb = ImageEnhance.Contrast(bw_rgb).enhance(1.18)
        bw_rgba = bw_rgb.convert("RGBA")
        bw_rgba.putalpha(alpha_pil)

        plates.append({"color": col_rgba, "bw": bw_rgba, "size": (card_w, card_h)})
    return plates


# ---------------------------------------------------------------------------
# 3. KINETIC ROMANTIC-EMOTIONAL TYPOGRAPHY (Warm Ivory + Rose-Gold Bloom)
# ---------------------------------------------------------------------------

def _render_emo_lyric_block(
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
    f_main = load_emo_font("condensed", max(64, int(h * 0.132 * scale_mul)))
    f_sub = load_emo_font("italic", max(26, int(h * 0.044 * min(1.15, scale_mul))))

    d_tmp = ImageDraw.Draw(canvas, "RGBA")
    mb = d_tmp.textbbox((0, 0), main_txt, font=f_main)
    mw, mh = mb[2] - mb[0], mb[3] - mb[1]
    if mw > max_w:
        f_main = load_emo_font("condensed", max(36, int(f_main.size * (max_w / max(1, mw)))))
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

    # Warm rose-amber halo glow instead of cyan
    glow = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))
    ImageDraw.Draw(glow, "RGBA").text((layer_w // 2, pad + mh // 2), main_txt, font=f_main, fill=(255, 168, 128, int(alpha * 0.50)), anchor="mm")
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    txt_layer.alpha_composite(glow)

    td = ImageDraw.Draw(txt_layer, "RGBA")
    td.text((layer_w // 2 + 3, pad + mh // 2 + 4), main_txt, font=f_main, fill=(10, 4, 8, int(alpha * 0.75)), anchor="mm")
    td.text((layer_w // 2, pad + mh // 2), main_txt, font=f_main, fill=(255, 248, 240, alpha), anchor="mm")

    if sub_txt:
        sy = pad + mh + 22
        td.text((layer_w // 2 + 2, sy + 2), sub_txt, font=f_sub, fill=(10, 4, 8, int(alpha * 0.78)), anchor="mm")
        td.text((layer_w // 2, sy), sub_txt, font=f_sub, fill=(255, 224, 206, int(alpha * 0.94)), anchor="mm")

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


def draw_emo_hinglish_lyric(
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
        _render_emo_lyric_block(
            canvas, str(cur_beat["main"]), str(cur_beat.get("sub", "")),
            cx=cx, cy=cy_cur, alpha=int(255 * p_in), wipe_p=min(1.0, local_t / 0.42), tilt_deg=0.0, max_w=max_w,
        )
        if prev_beat is not None and local_t < 1.1:
            p_old = ease_out_cubic(local_t / 1.1)
            _render_emo_lyric_block(
                canvas, str(prev_beat["main"]), str(prev_beat.get("sub", "")),
                cx=cx + int(w * 0.06), cy=int(lerp(h * 0.42, h * 0.78, p_old)),
                alpha=int(235 * (1.0 - p_old)), wipe_p=1.0, tilt_deg=0.0, max_w=max_w,
            )
    else:
        if above_compact_card:
            y_modes = [int(h * 0.16), int(h * 0.19), int(h * 0.17), int(h * 0.20)]
            scale_mul = 0.92
        elif behind_cutout:
            y_modes = [int(h * 0.26), int(h * 0.30), int(h * 0.28), int(h * 0.31)]
            scale_mul = 1.24
        else:
            y_modes = [int(h * 0.24), int(h * 0.30), int(h * 0.38), int(h * 0.28)]
            scale_mul = 1.0

        cy = y_modes[layout_idx % len(y_modes)]
        if layout_idx % 5 == 4 and not behind_cutout:
            cx = int(cx + w * 0.06)
        tilt = -5.5 if (layout_idx % 4 == 2) else (4.0 if layout_idx % 7 == 5 else 0.0)
        wipe_p = ease_out_cubic(min(1.0, local_t / min(0.50, dur * 0.32)))
        fade_out = 1.0 if (dur - local_t) > 0.22 else max(0.0, (dur - local_t) / 0.22)
        alpha = int(255 * min(1.0, local_t / 0.12) * fade_out)
        drift_y = int(lerp(5, -5, ease_in_out_sine(min(1.0, local_t / dur))))
        _render_emo_lyric_block(
            canvas, str(cur_beat["main"]), str(cur_beat.get("sub", "")),
            cx=cx, cy=cy + drift_y, alpha=alpha, wipe_p=wipe_p, tilt_deg=tilt, max_w=max_w, scale_mul=scale_mul,
        )


# ---------------------------------------------------------------------------
# 4. MASTER LOVE-EMOTIONAL FULL SONG RENDERER (TRIMMED CLEANLY AT 223s / 3:43)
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

    # Reserve last 6.0s cleanly for Warm Rose-Gold Credits + Amber Vinyl Outro (zero abrupt cut!)
    outro_start = max(120.0, total_dur - 6.0)
    clean_beats = [b for b in beats if float(b["start"]) < outro_start - 0.5]
    first_lyric_t = float(clean_beats[0]["start"]) if clean_beats else 22.5

    print(
        f"💔 [Love-Emotional AE Engine] Rendering {total_dur:.2f}s ({len(clean_beats)} lyrics) | "
        f"Clean intro until {first_lyric_t:.1f}s | Rain/Embers + Bokeh Orbs + Z-Depth + Compact Memories..."
    )

    rain_embers_meta = build_rain_and_embers_meta(w, h)
    orb_gold = build_bokeh_orb_sprite(290, (255, 194, 118))
    orb_rose_blur = build_bokeh_orb_sprite(460, (238, 114, 152)).filter(ImageFilter.GaussianBlur(12))
    orb_tiny = build_bokeh_orb_sprite(110, (255, 224, 178))
    sprocket_tile = build_warm_sprocket_strip(86, h)
    corner_mask = build_rounded_corner_mask(w, h, radius=24)

    cutouts = prepare_emo_cutouts(cutout_paths, w, h)
    compact_cards = prepare_emo_compact_cards(full_photo_paths, w, h)

    intro_decoder = None
    if intro_video_mp4 and os.path.exists(intro_video_mp4):
        intro_decoder = StreamingVideoDecoder(intro_video_mp4, w, h, fps)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sky_dist = np.sqrt(((xx - w * 0.5) / (w * 0.58)) ** 2 + ((yy - h * 0.25) / (h * 0.65)) ** 2)
    sky_glow = np.clip(1.0 - sky_dist * 0.85, 0.0, 1.0) ** 1.4
    horizon = np.clip((yy - h * 0.65) / (h * 0.35), 0.0, 1.0)

    # Sky 1: Deep Velvet Burgundy-Plum & Warm Candlelight Mist (NO cyan/teal!)
    wine_base = np.zeros((h, w, 3), dtype=np.float32)
    wine_base[:, :, 0] = 32 + 108 * sky_glow + 62 * (horizon ** 1.4)
    wine_base[:, :, 1] = 10 + 36 * sky_glow + 18 * horizon
    wine_base[:, :, 2] = 24 + 54 * sky_glow * (1.0 - 0.55 * horizon) + 12 * horizon
    wine_sky_pil = Image.fromarray(np.clip(wine_base, 0, 255).astype(np.uint8), "RGB")

    # Sky 2: Rainy Midnight Indigo & Amber Dusk (for monochrome Bokeh / scroll worlds)
    indigo_base = np.zeros((h, w, 3), dtype=np.float32)
    indigo_base[:, :, 0] = 16 + 44 * sky_glow + 58 * (horizon ** 1.5)
    indigo_base[:, :, 1] = 20 + 52 * sky_glow
    indigo_base[:, :, 2] = 48 + 112 * sky_glow * (1.0 - 0.5 * horizon)
    indigo_sky_pil = Image.fromarray(np.clip(indigo_base, 0, 255).astype(np.uint8), "RGB")

    # Precomputed Diagonal Volumetric Tungsten Stage Rays for Silhouette World (distinct from top dot flood!)
    ray_angle = (xx * 0.55 + yy * 0.83) / float(w)
    ray_beams = (
        np.exp(-((ray_angle - 0.25) / 0.14) ** 2) * 0.55
        + np.exp(-((ray_angle - 0.55) / 0.18) ** 2) * 0.85
        + np.exp(-((ray_angle - 0.82) / 0.12) ** 2) * 0.45
    )
    st_dist = np.sqrt(((xx - w * 0.52) / (w * 0.44)) ** 2 + ((yy - h * 0.45) / (h * 0.50)) ** 2)
    st_glow = np.clip(1.0 - st_dist, 0.0, 1.0) ** 1.5
    stage_colors = [
        (255, 168, 86),    # Warm candlelight tungsten gold
        (232, 82, 134),    # Dusty crimson rose
        (168, 122, 245),   # Melancholic twilight lavender
        (242, 126, 98),    # Sunset coral amber
    ]
    stage_bgs = []
    for nc in stage_colors:
        bg_arr = np.zeros((h, w, 3), dtype=np.float32)
        illum = st_glow * 0.65 + ray_beams * 0.42
        for ch in range(3):
            bg_arr[:, :, ch] = illum * nc[ch]
        stage_bgs.append(Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA"))

    worlds_timeline = [
        (0.0,           first_lyric_t, "intro_video_clean",          0),
        (first_lyric_t, 44.5,          "wine_rain_zdepth",           0),  # Shraddha cutout + rain/embers + text BEHIND
        (44.5,          66.0,          "compact_memory_sweep",       0),  # Canteen photo (compact borderless) + 1x slow sweep
        (66.0,          88.0,          "bokeh_orbs_indigo",          0),  # Amber & Rose glass Bokeh orbs drifting L->R / R->L
        (88.0,          116.0,         "sprocket_ray_silhouette",    1),  # Sushant backlit volumetric ray silhouette + text BEHIND
        (116.0,         140.0,         "compact_memory_sweep",       1),  # Midnight road bicycle (compact borderless) + 1x slow sweep
        (140.0,         166.0,         "sprocket_dusk_scroll",       0),  # Vertical scrolling chorus over rose-indigo rain
        (166.0,         188.0,         "wine_rain_zdepth",           1),  # Sushant emotional cutout + heartbeat wave BEHIND
        (188.0,         outro_start,   "bokeh_orbs_indigo",          1),  # Reverse drifting Bokeh orbs + golden streaks
        (outro_start,   total_dur + 1, "outro_amber_vinyl",          0),  # Warm credits & spinning amber vinyl right to 3:43
    ]

    FADE_HALF = 0.22
    f_bodoni_sm = load_emo_font("bodoni", 25)
    f_bodoni_lg = load_emo_font("bodoni", 96)
    cached_intro_frame: Optional[Image.Image] = None

    def render_world_rgba(
        world_info: Tuple[float, float, str, int],
        t: float,
        cur_beat: Optional[Dict[str, Any]],
        cur_beat_idx: int,
        prev_beat: Optional[Dict[str, Any]],
        stage_idx: int,
        render_intro_new: bool = True,
    ) -> Image.Image:
        w_start, w_end, world, asset_idx = world_info
        w_dur = max(1.0, w_end - w_start)
        local_t = max(0.0, t - w_start)
        p_world = max(0.0, min(1.0, local_t / w_dur))

        left_margin = 0
        cut_pack = cutouts[asset_idx % len(cutouts)]
        card_pack = compact_cards[asset_idx % len(compact_cards)]

        if world == "intro_video_clean":
            nonlocal cached_intro_frame
            v_arr = None
            if render_intro_new and intro_decoder is not None:
                v_arr = intro_decoder.read_frame()
            if v_arr is not None:
                # Warm nostalgic amber-cinema color balance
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
            draw_heartbeat_pulse_line(frame, t, local_t, int(h * 0.56), color_rgb=(255, 162, 128))

            # Z-DEPTH LAYER BEHIND FOREGROUND CUTOUT
            if cur_beat is not None:
                bt = t - float(cur_beat["start"])
                r_col = (255, 182, 118, 175) if cur_beat_idx % 2 == 0 else (242, 112, 152, 175)
                draw_rose_gold_ink_ribbon(frame, bt, r_col, seed=cur_beat_idx + 9)
                draw_emo_hinglish_lyric(
                    frame, cur_beat=cur_beat, prev_beat=prev_beat, t=t,
                    layout_idx=cur_beat_idx, left_margin_px=0, behind_cutout=True,
                )

            fg = cut_pack["graded"]
            sc_p = 0.92 + 0.05 * ease_in_out_sine(p_world)
            fw, fh = int(fg.width * sc_p), int(fg.height * sc_p)
            frame.alpha_composite(fg.resize((fw, fh), Image.Resampling.BILINEAR), (w // 2 - fw // 2, h - fh))

        elif world == "compact_memory_sweep":
            color_frame = indigo_sky_pil.copy().convert("RGBA")
            draw_rain_and_embers(color_frame, t, rain_embers_meta, embers_only=True)

            cw, ch = card_pack["size"]
            cx_card = (w - cw) // 2
            cy_card = int(h * 0.56 - ch // 2 + math.sin(p_world * math.pi) * (-6))
            color_frame.alpha_composite(card_pack["color"], (cx_card, cy_card))

            # Fading nostalgic sepia/charcoal monochrome plate
            bw_sky = indigo_sky_pil.copy().convert("RGBA")
            draw_rain_and_embers(bw_sky, t, rain_embers_meta, embers_only=True)
            bw_sky = ImageEnhance.Contrast(ImageEnhance.Color(bw_sky.convert("RGB")).enhance(0.10)).enhance(1.16).convert("RGBA")
            bw_sky.alpha_composite(card_pack["bw"], (cx_card, cy_card))

            # ONE slow smooth Left -> Right memory filter sweep over full scene duration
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
                    d_sw.line([(xl, 0), (xl, h)], fill=(255, 224, 192, 160), width=2)
                if x_right < w:
                    d_sw.line([(x_right, 0), (x_right, h)], fill=(255, 224, 192, 160), width=2)

            if cur_beat is not None:
                draw_emo_hinglish_lyric(
                    frame, cur_beat=cur_beat, prev_beat=prev_beat, t=t,
                    layout_idx=cur_beat_idx, left_margin_px=0, above_compact_card=True,
                )

        elif world == "bokeh_orbs_indigo":
            frame = indigo_sky_pil.copy().convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=False)
            if cur_beat is not None:
                draw_rose_gold_ink_ribbon(frame, t - float(cur_beat["start"]), (255, 190, 128, 180), seed=cur_beat_idx + 13)

            # Smooth monotonic Left->Right / Right->Left glass Bokeh orbs (NO grey craters!)
            p_m = ease_in_out_sine(p_world)
            if asset_idx % 2 == 0:
                ox1 = int(lerp(-40, w * 0.30, p_m))
                oy1 = int(lerp(h * 0.62, h * 0.54, p_m))
                ox2 = int(lerp(w * 0.84, w * 0.48, p_m))
                oy2 = int(h * 0.08)
                otx = int(lerp(w * 0.14, w * 0.36, p_m))
            else:
                ox1 = int(lerp(w * 0.72, w * 0.34, p_m))
                oy1 = int(lerp(h * 0.54, h * 0.62, p_m))
                ox2 = int(lerp(-120, w * 0.24, p_m))
                oy2 = int(h * 0.10)
                otx = int(lerp(w * 0.78, w * 0.52, p_m))

            frame.alpha_composite(orb_tiny, (otx, int(h * 0.22)))
            frame.alpha_composite(orb_gold, (ox1, oy1))
            if cur_beat is not None:
                draw_emo_hinglish_lyric(
                    frame, cur_beat=cur_beat, prev_beat=prev_beat, t=t,
                    layout_idx=cur_beat_idx, left_margin_px=0,
                )
            frame.alpha_composite(orb_rose_blur, (ox2, oy2))

        elif world == "sprocket_ray_silhouette":
            left_margin = 86
            frame = stage_bgs[stage_idx % len(stage_bgs)].copy()
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=True)
            if cur_beat is not None:
                draw_emo_hinglish_lyric(
                    frame, cur_beat=cur_beat, prev_beat=prev_beat, t=t,
                    layout_idx=cur_beat_idx, left_margin_px=left_margin, behind_cutout=True,
                )
            fg_sil = cut_pack["silhouette"]
            sc_s = 1.00 + 0.05 * ease_in_out_sine(p_world)
            fw, fh = int(fg_sil.width * sc_s), int(fg_sil.height * sc_s)
            frame.alpha_composite(fg_sil.resize((fw, fh), Image.Resampling.BILINEAR), (left_margin + (w - left_margin - fw) // 2, h - fh))
            sp_off = int((t * 110) % h)
            frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

        elif world == "sprocket_dusk_scroll":
            left_margin = 86
            grad = np.zeros((h, w, 3), dtype=np.float32)
            sh = ease_in_out_sine(p_world)
            # Crimson-violet to warm amber twilight gradient shift
            grad[:, :, 0] = 48 + 125 * sh * sky_glow
            grad[:, :, 1] = 24 + 68 * sh * sky_glow
            grad[:, :, 2] = 68 + 85 * (1.0 - sh) * sky_glow
            frame = Image.fromarray(np.clip(grad, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
            draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=False)
            if cur_beat is not None:
                draw_rose_gold_ink_ribbon(frame, t - float(cur_beat["start"]), (255, 224, 185, 190), seed=cur_beat_idx + 21)
                draw_emo_hinglish_lyric(
                    frame, cur_beat=cur_beat, prev_beat=prev_beat, t=t,
                    layout_idx=cur_beat_idx, left_margin_px=left_margin, scroll_handover=True,
                )
            sp_off = int((t * 110) % h)
            frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

        else:  # "outro_amber_vinyl"
            if t < total_dur - 2.6:
                frame = stage_bgs[0].copy()
                draw_rain_and_embers(frame, t, rain_embers_meta, embers_only=True)
                ed = ImageDraw.Draw(frame, "RGBA")
                a_e = int(255 * min(1.0, local_t / 0.7))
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
            w_start, w_end, cur_w_name, _ = cur_w_info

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

    print(f"💔 [Love-Emotional AE Engine] Muxing trimmed audio -> {output_mp4}...")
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
