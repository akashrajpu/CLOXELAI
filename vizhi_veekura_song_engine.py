"""
vizhi_veekura_song_engine.py — Exact Code-Driven Graphic & Motion Replica of Vizhi Veekura (oUOZ3OZac1I)
=======================================================================================================
v2 Precision Match:
  - Pure clean movie video intro (ZERO text/lyrics until singing starts!)
  - Real AI background-removed couple cutouts (ZERO rectangular courtyard photos, ZERO red blocks)
  - Left-to-Right sweeping monochrome/amber vertical filter curtains
  - Rotating concentric star-trails + diagonal shooting meteor streaks
  - Organic 3D cratered Moon + huge shallow-DOF blurred Moon (zero checkerboard)
  - 35mm scrolling left film sprockets + emerald/cobalt/magenta backlit silhouettes
  - Vertical scrolling lyric handovers + tilted kinetic beats + DIN Condensed Bold & Georgia Italic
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
    spin = t * 4.5
    for rad, a0, arc_len, col, w_line in arcs_meta:
        s_a = (a0 + spin) % 360.0
        d.arc((cx - rad, cy - rad, cx + rad, cy + rad), start=s_a, end=s_a + arc_len, fill=col, width=w_line)

    # Diagonal shooting meteor streaks passing smoothly across sky (`ref_detail_sky_motion.jpg`)
    w, h = frame.size
    for mi in range(2):
        phase = ((t * 0.48 + mi * 0.52) % 1.0)
        if phase < 0.42:
            mp = phase / 0.42
            x1 = lerp(w * (0.68 + mi * 0.14), w * (0.28 + mi * 0.18), mp)
            y1 = lerp(h * 0.02, h * 0.38, mp)
            x0 = x1 + 65
            y0 = y1 - 52
            a_m = int(200 * math.sin(mp * math.pi))
            d.line([(x0, y0), (x1, y1)], fill=(235, 252, 255, a_m), width=2)
            d.ellipse((x1 - 3, y1 - 3, x1 + 3, y1 + 3), fill=(255, 255, 255, a_m))


def build_3d_moon_sprite(size: int = 340) -> Image.Image:
    """Organic 3D-lit cratered Moon sphere (zero grid/checkerboard artifacts)."""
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
# 3. CLEAN CUTOUT PREPROCESSOR (Color-Graded + Backlit Silhouette)
# ---------------------------------------------------------------------------

def prepare_clean_cutouts(cutout_paths: List[str], w: int, h: int) -> List[Dict[str, Image.Image]]:
    """
    Takes AI background-removed RGBA cutouts (`cutout_1_pair.png`, `cutout_2_bike.png`, `cutout_3_gaze.png`)
    and creates crisp cinema-graded RGBA cutouts AND deep silhouette overlays for neon stage worlds!
    """
    out = []
    for idx, p in enumerate(cutout_paths):
        im = Image.open(p).convert("RGBA")
        # Target natural bottom-aligned hero size cleanly without stretching
        max_h = int(h * (0.58 if idx == 0 else 0.78))
        max_w = int(w * (0.56 if idx == 0 else 0.78))
        sc = min(max_w / max(1, im.width), max_h / max(1, im.height))
        nw, nh = max(20, int(im.width * sc)), max(20, int(im.height * sc))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)

        # Moody theatrical color-graded cutout (subtle contrast + cool/warm shadow balance)
        graded_rgb = ImageEnhance.Color(resized.convert("RGB")).enhance(0.75)
        graded_rgb = ImageEnhance.Contrast(graded_rgb).enhance(1.18)
        graded_rgba = graded_rgb.convert("RGBA")
        alpha = resized.split()[3]
        # Feather bottom edge slightly so cutout stands naturally inside crimson mist / stage floor
        a_np = np.array(alpha, dtype=np.float32)
        fade_rows = max(12, int(nh * 0.14))
        grad_bot = np.linspace(1.0, 0.18, fade_rows, dtype=np.float32)[:, None]
        a_np[-fade_rows:, :] *= grad_bot
        alpha_soft = Image.fromarray(np.clip(a_np, 0, 255).astype(np.uint8), "L")
        graded_rgba.putalpha(alpha_soft)

        # Deep high-contrast rim-lit silhouette version for neon concert worlds (`sprocket_neon_silhouette`)
        sil_arr = np.array(graded_rgba.convert("RGB"), dtype=np.float32)
        lum = 0.299 * sil_arr[:, :, 0] + 0.587 * sil_arr[:, :, 1] + 0.114 * sil_arr[:, :, 2]
        # Crush body deep black while keeping edge rim highlights subtle
        rim = np.clip((lum - 135.0) * 0.65, 0, 140)
        sil_rgb = np.stack([rim * 0.85, rim * 0.95, rim * 1.05], axis=2).astype(np.uint8)
        sil_rgba = Image.fromarray(sil_rgb, "RGB").convert("RGBA")
        sil_rgba.putalpha(alpha_soft)

        # Monochrome sepia/B&W version for Left->Right filter sweeps
        bw_rgb = ImageEnhance.Color(graded_rgba.convert("RGB")).enhance(0.10).convert("RGBA")
        bw_rgba = bw_rgb.copy()
        bw_rgba.putalpha(alpha_soft)

        out.append({"graded": graded_rgba, "silhouette": sil_rgba, "bw": bw_rgba})
    return out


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
        # Expressive hand-drawn zig-zag coral streak (`ref_detail_sky_motion.jpg` row 2 cols 4-5)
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
        p0 = (-w * 0.05, rng.uniform(h * 0.50, h * 0.88))
        p1 = (w * rng.uniform(0.32, 0.66), rng.uniform(h * 0.08, h * 0.34))
        p2 = (w * 1.06, rng.uniform(h * 0.24, h * 0.78))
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
):
    if not main_txt or alpha <= 4:
        return
    h = canvas.size[1]
    f_main = load_vizhi_font("condensed", max(64, int(h * 0.135)))
    f_sub = load_vizhi_font("italic", max(26, int(h * 0.045)))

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

    # Subtle outer cyan-white bloom
    glow = Image.new("RGBA", (layer_w, layer_h), (0, 0, 0, 0))
    ImageDraw.Draw(glow, "RGBA").text((layer_w // 2, pad + mh // 2), main_txt, font=f_main, fill=(140, 240, 255, int(alpha * 0.50)), anchor="mm")
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    txt_layer.alpha_composite(glow)

    td = ImageDraw.Draw(txt_layer, "RGBA")
    td.text((layer_w // 2 + 3, pad + mh // 2 + 4), main_txt, font=f_main, fill=(0, 0, 0, int(alpha * 0.72)), anchor="mm")
    td.text((layer_w // 2, pad + mh // 2), main_txt, font=f_main, fill=(255, 255, 255, alpha), anchor="mm")

    if sub_txt:
        sy = pad + mh + 22
        td.text((layer_w // 2 + 2, sy + 2), sub_txt, font=f_sub, fill=(0, 0, 0, int(alpha * 0.75)), anchor="mm")
        td.text((layer_w // 2, sy), sub_txt, font=f_sub, fill=(242, 248, 255, int(alpha * 0.92)), anchor="mm")

    # Apply horizontal wipe reveal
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
):
    """
    Exact Vizhi Veekura kinetic text motion:
      - Normal worlds: horizontal wipe-in + gentle drift + optional 6-deg tilt (`பல்லால` style)
      - Sprocket gradient scroll: previous beat scrolls downward smoothly while new beat glides in!
    """
    w, h = canvas.size
    safe_left = left_margin_px + int(w * 0.05)
    max_w = w - safe_left - int(w * 0.06)
    cx = (safe_left + (w - int(w * 0.05))) // 2

    start_t = float(cur_beat["start"])
    end_t = float(cur_beat["end"])
    dur = max(0.5, end_t - start_t)
    local_t = t - start_t

    if scroll_handover:
        # Incoming beat slides smoothly up/down into center while previous scrolls downward (`ref_detail_sprocket_motion` rows 3-4!)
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
        y_modes = [int(h * 0.26), int(h * 0.34), int(h * 0.44), int(h * 0.30)]
        cy = y_modes[layout_idx % len(y_modes)]
        if layout_idx % 5 == 4:
            cx = int(cx + w * 0.08)
        tilt = -6.0 if (layout_idx % 4 == 2) else (4.0 if layout_idx % 7 == 5 else 0.0)
        wipe_p = ease_out_cubic(min(1.0, local_t / min(0.48, dur * 0.32)))
        fade_out = 1.0 if (dur - local_t) > 0.20 else max(0.0, (dur - local_t) / 0.20)
        alpha = int(255 * min(1.0, local_t / 0.10) * fade_out)
        drift_y = int(lerp(6, -6, ease_in_out_quint(min(1.0, local_t / dur))))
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
        )


# ---------------------------------------------------------------------------
# 5. MASTER VIZHI-STYLE FULL SONG RENDERER v2
# ---------------------------------------------------------------------------

def render_vizhi_style_hinglish_song(
    audio_mp3: str,
    lyrics_json: str,
    cutout_paths: List[str],
    output_mp4: str,
    intro_video_mp4: Optional[str] = None,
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

    # First lyric vocal timestamp -> ZERO text on screen before first_lyric_t!
    clean_beats = [b for b in beats if float(b["start"]) < 205.5]
    first_lyric_t = float(clean_beats[0]["start"]) if clean_beats else 21.5

    print(f"🎬 [Vizhi-Style v2] Precomputing code sky/moon/sprockets + {len(cutout_paths)} clean BG-removed cutouts (intro video until {first_lyric_t:.1f}s)...")
    star_arcs = build_star_arcs_meta(w)
    moon_sprite = build_3d_moon_sprite(340)
    moon_blur = moon_sprite.resize((520, 520), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(11))
    moon_tiny = moon_sprite.resize((90, 90), Image.Resampling.BILINEAR)
    sprocket_tile = build_sprocket_strip(86, h)
    corner_mask = build_rounded_corner_mask(w, h, radius=24)
    cutouts = prepare_clean_cutouts(cutout_paths, w, h)

    intro_decoder = None
    if intro_video_mp4 and os.path.exists(intro_video_mp4):
        intro_decoder = StreamingVideoDecoder(intro_video_mp4, w, h, fps)

    # Precomputed sky gradients & radial stage spotlight
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sky_dist = np.sqrt(((xx - w * 0.5) / (w * 0.58)) ** 2 + ((yy - h * 0.25) / (h * 0.65)) ** 2)
    sky_glow = np.clip(1.0 - sky_dist * 0.85, 0.0, 1.0) ** 1.4
    horizon = np.clip((yy - h * 0.68) / (h * 0.32), 0.0, 1.0)

    # Deep teal star-trail sky fading smoothly into deep velvet burgundy horizon (NO red square blocks!)
    teal_base = np.zeros((h, w, 3), dtype=np.float32)
    teal_base[:, :, 0] = 6 + 18 * sky_glow + 84 * (horizon ** 1.55)
    teal_base[:, :, 1] = 42 + 148 * sky_glow * (1.0 - 0.72 * horizon)
    teal_base[:, :, 2] = 62 + 172 * sky_glow * (1.0 - 0.72 * horizon)
    teal_sky_pil = Image.fromarray(np.clip(teal_base, 0, 255).astype(np.uint8), "RGB")

    # Stage glow gradient for neon silhouette backdrops
    st_dist = np.sqrt(((xx - w * 0.52) / (w * 0.44)) ** 2 + ((yy - h * 0.42) / (h * 0.50)) ** 2)
    st_glow = np.clip(1.0 - st_dist, 0.0, 1.0) ** 1.55

    # Precompute 3 subtle concert stage blurred top floodlights (soft atmospheric, ZERO polka dots!)
    top_flood = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tfd = ImageDraw.Draw(top_flood, "RGBA")
    for fx in (w * 0.32, w * 0.52, w * 0.70):
        tfd.ellipse((int(fx - 95), -40, int(fx + 95), 110), fill=(255, 255, 255, 95))
    top_flood = top_flood.filter(ImageFilter.GaussianBlur(36))

    # Precompute solid neon backdrop stages so frame loop runs super fast
    neon_colors = [
        (18, 255, 118),   # emerald green
        (24, 128, 255),   # electric cobalt blue
        (215, 38, 255),   # royal violet magenta
        (16, 225, 210),   # neon cyan
    ]
    neon_bgs = []
    for nc in neon_colors:
        bg_arr = np.zeros((h, w, 3), dtype=np.float32)
        for ch in range(3):
            bg_arr[:, :, ch] = (st_glow * 0.85 + (st_glow ** 2.4) * 0.45) * nc[ch]
        neon_bgs.append(Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA"))

    # Emerald-green sky for moon + sprocket world (`ref_detail_sprocket_motion` row 2)
    green_sky_arr = np.zeros((h, w, 3), dtype=np.float32)
    green_sky_arr[:, :, 0] = 16 + 38 * sky_glow
    green_sky_arr[:, :, 1] = 148 + 95 * sky_glow
    green_sky_arr[:, :, 2] = 68 + 85 * sky_glow
    green_sky_pil = Image.fromarray(np.clip(green_sky_arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    def get_world(t_sec: float) -> Tuple[str, int]:
        if t_sec < first_lyric_t:
            return "intro_video_clean", 0
        if t_sec < 39.8:
            return "star_trail_sky", 0
        if t_sec < 49.5:
            return "filter_sweep_wipe", 1
        if t_sec < 61.0:
            return "moon_2d_3d_sky", 1
        if t_sec < 85.5:
            return "sprocket_neon_silhouette", 0
        if t_sec < 108.5:
            return "filter_sweep_wipe", 2
        if t_sec < 131.5:
            return "star_trail_sky", 1
        if t_sec < 141.5:
            return "sprocket_green_moon", 1
        if t_sec < 155.0:
            return "sprocket_gradient_scroll", 0
        if t_sec < 175.0:
            return "moon_2d_3d_sky", 2
        if t_sec < 205.5:
            return "sprocket_neon_silhouette", 1
        if t_sec < 232.0:
            return "filter_sweep_wipe", 0
        return "outro_vinyl", 0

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
    f_bodoni_lg = load_vizhi_font("bodoni", 104)

    beat_cursor = 0
    last_world = None
    world_enter_t = 0.0
    neon_idx = 0
    last_beat_id = -1
    prev_beat: Optional[Dict[str, Any]] = None

    try:
        for f_idx in range(total_frames):
            t = f_idx / float(fps)
            world, cut_idx = get_world(t)
            if world != last_world:
                world_enter_t = t
                last_world = world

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

            local_world_t = t - world_enter_t
            left_margin = 0
            cut_pack = cutouts[cut_idx % len(cutouts)]

            # --- 1. CLEAN MOVIE VIDEO INTRO (0.0 -> first_lyric_t, ZERO text!) ---
            if world == "intro_video_clean":
                v_arr = intro_decoder.read_frame() if intro_decoder is not None else None
                if v_arr is not None:
                    # Subtle Vizhi-style teal-cinema grade over clean Kabir Singh video clip
                    v_f = v_arr.astype(np.float32)
                    v_f[:, :, 0] *= 0.86
                    v_f[:, :, 1] *= 1.02
                    v_f[:, :, 2] *= 1.08
                    frame = Image.fromarray(np.clip(v_f, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
                else:
                    frame = teal_sky_pil.copy().convert("RGBA")

            # --- 2. ROTATING STAR-TRAIL SKY + BG-REMOVED COUPLE CUTOUT ---
            elif world == "star_trail_sky":
                frame = teal_sky_pil.copy().convert("RGBA")
                draw_rotating_star_trails(frame, t, star_arcs, int(w * 0.50), int(h * 0.22))

                if cur_beat is not None:
                    bt = t - float(cur_beat["start"])
                    r_col = (255, 118, 68, 180) if cur_beat_idx % 2 == 0 else (85, 245, 130, 170)
                    draw_neon_paint_ribbon(frame, bt, r_col, seed=cur_beat_idx + 5)

                # Clean background-removed cutout standing center bottom!
                fg = cut_pack["graded"]
                sc_p = 0.88 + 0.05 * math.sin(t * 0.55)
                fw, fh = int(fg.width * sc_p), int(fg.height * sc_p)
                fg_r = fg.resize((fw, fh), Image.Resampling.BILINEAR)
                frame.alpha_composite(fg_r, (w // 2 - fw // 2, h - fh))

            # --- 3. LEFT-TO-RIGHT SWEEPING VERTICAL FILTER CURTAIN (`ref_detail_filter_sweep`) ---
            elif world == "filter_sweep_wipe":
                # Color side: teal star-trail + graded cutout
                color_frame = teal_sky_pil.copy().convert("RGBA")
                draw_rotating_star_trails(color_frame, t, star_arcs, int(w * 0.50), int(h * 0.22))
                fg_c = cut_pack["graded"]
                sc_f = 1.02 + 0.04 * ease_in_out_quint(min(1.0, local_world_t / 8.0))
                fw, fh = int(fg_c.width * sc_f), int(fg_c.height * sc_f)
                color_frame.alpha_composite(fg_c.resize((fw, fh), Image.Resampling.BILINEAR), (w // 2 - fw // 2, h - fh))

                # Monochrome side: crisp B&W/sepia version of same frame
                bw_frame = ImageEnhance.Color(color_frame.convert("RGB")).enhance(0.10)
                bw_frame = ImageEnhance.Contrast(bw_frame).enhance(1.18).convert("RGBA")

                # Animate sweeping vertical filter curtain moving LEFT -> RIGHT cleanly!
                sweep_cycle = (local_world_t * 0.22) % 1.0
                # Curtain spans width ~38% of frame sliding smoothly left-to-right across 0..w
                band_w = int(w * 0.38)
                x_left = int(lerp(-band_w * 0.3, w - band_w * 0.5, ease_in_out_quint(sweep_cycle)))
                x_right = min(w, x_left + band_w)
                frame = color_frame
                if x_right > max(0, x_left):
                    xl = max(0, x_left)
                    bw_slice = bw_frame.crop((xl, 0, x_right, h))
                    frame.paste(bw_slice, (xl, 0))
                    d_sw = ImageDraw.Draw(frame, "RGBA")
                    d_sw.line([(xl, 0), (xl, h)], fill=(255, 245, 225, 175), width=2)
                    d_sw.line([(x_right, 0), (x_right, h)], fill=(255, 245, 225, 175), width=2)

            # --- 4. DUAL-MOON SKY + ZIG-ZAG PAINT RIBBONS (`ref_detail_sky_motion` rows 2-4) ---
            elif world == "moon_2d_3d_sky":
                frame = teal_sky_pil.copy().convert("RGBA")
                draw_rotating_star_trails(frame, t, star_arcs, int(w * 0.50), int(h * 0.22))

                if cur_beat is not None:
                    draw_neon_paint_ribbon(frame, t - float(cur_beat["start"]), (255, 95, 58, 190), seed=cur_beat_idx + 11, zigzag=True)

                # Small crisp 3D cratered Moon lower-left + huge blurred foreground Moon right
                mx = int(-40 + (local_world_t * 16) % 180)
                frame.alpha_composite(moon_sprite, (mx, int(h * 0.58)))
                bx = int(w - 280 - math.sin(local_world_t * 0.7) * 95)
                frame.alpha_composite(moon_blur, (bx, int(h * 0.06)))

            # --- 5. 35MM SPROCKET + BACKLIT NEON SILHOUETTE (`ref_detail_sprocket_motion` row 1) ---
            elif world == "sprocket_neon_silhouette":
                left_margin = 86
                frame = neon_bgs[neon_idx % len(neon_bgs)].copy()
                frame.alpha_composite(top_flood)
                # Place clean BG-removed dark silhouette cutout centered in front of radial stage light!
                fg_sil = cut_pack["silhouette"]
                sc_s = 1.04 + 0.05 * math.sin(t * 0.8)
                fw, fh = int(fg_sil.width * sc_s), int(fg_sil.height * sc_s)
                frame.alpha_composite(fg_sil.resize((fw, fh), Image.Resampling.BILINEAR), (left_margin + (w - left_margin - fw) // 2, h - fh))
                sp_off = int((t * 130) % h)
                frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

            # --- 6. 35MM SPROCKET + EMERALD GREEN MOON (`ref_detail_sprocket_motion` row 2) ---
            elif world == "sprocket_green_moon":
                left_margin = 86
                frame = green_sky_pil.copy()
                draw_rotating_star_trails(frame, t, star_arcs, int(w * 0.54), int(h * 0.24))
                if cur_beat is not None:
                    draw_neon_paint_ribbon(frame, t - float(cur_beat["start"]), (255, 88, 175, 190), seed=cur_beat_idx + 17, zigzag=True)
                frame.alpha_composite(moon_tiny, (130, int(h * 0.72)))
                frame.alpha_composite(moon_sprite, (int(w * 0.24 + math.sin(t * 0.4) * 30), int(h * 0.54)))
                sp_off = int((t * 130) % h)
                frame.alpha_composite(sprocket_tile.crop((0, sp_off, 86, sp_off + h)), (0, 0))

            # --- 7. 35MM SPROCKET + COBALT/VIOLET VERTICAL SCROLL (`ref_detail_sprocket_motion` rows 3-4) ---
            elif world == "sprocket_gradient_scroll":
                left_margin = 86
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

            # --- 8. OUTRO CREDITS & SPINNING VINYL ---
            else:
                if t < total_dur - 5.5:
                    frame = neon_bgs[3].copy()
                    fg_sil = cutouts[0]["silhouette"]
                    fw, fh = int(fg_sil.width * 0.92), int(fg_sil.height * 0.92)
                    frame.alpha_composite(fg_sil.resize((fw, fh), Image.Resampling.BILINEAR), (w // 2 - fw // 2, h - fh))
                    ed = ImageDraw.Draw(frame, "RGBA")
                    a_e = int(255 * min(1.0, local_world_t / 0.8))
                    ed.text((w // 2, int(h * 0.36)), "K A I S E   H U A", font=f_bodoni_lg, fill=(245, 252, 255, a_e), anchor="mm")
                    ed.text((w // 2, int(h * 0.52)), "VISHAL MISHRA   •   MANOJ MUNTASHIR   •   KABIR SINGH", font=f_bodoni_sm, fill=(200, 240, 255, a_e), anchor="mm")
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

            # --- LAYER SYNCHRONIZED HINGLISH KINETIC LYRICS (NEVER during intro_video_clean!) ---
            if world not in ("intro_video_clean", "outro_vinyl") and cur_beat is not None:
                draw_vizhi_hinglish_lyric(
                    frame,
                    cur_beat=cur_beat,
                    prev_beat=prev_beat,
                    t=t,
                    layout_idx=cur_beat_idx,
                    left_margin_px=left_margin,
                    scroll_handover=(world == "sprocket_gradient_scroll"),
                )

            # --- FILM BURN / CORAL FLASH ON WORLD TRANSITIONS ---
            out_rgb = np.array(frame.convert("RGB"), dtype=np.float32)
            if local_world_t < 0.42 and t > first_lyric_t:
                p_fl = 1.0 - (local_world_t / 0.42)
                if world == "sprocket_neon_silhouette":
                    out_rgb[:, :, 0] += p_fl * 180.0
                    out_rgb[:, :, 1] += p_fl * 112.0
                    out_rgb[:, :, 2] += p_fl * 20.0
                else:
                    out_rgb[:, :, 0] += p_fl * 120.0
                    out_rgb[:, :, 1] += p_fl * 75.0
                    out_rgb[:, :, 2] += p_fl * 75.0

            out_rgb *= corner_mask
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

    print(f"🎵 [Vizhi-Style v2] Muxing original audio into -> {output_mp4}...")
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
