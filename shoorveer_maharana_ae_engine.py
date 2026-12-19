"""
shoorveer_maharana_ae_engine.py — Epic Warrior AE Engine Modeling QXCby2NBnrs Visual Graphics
==============================================================================================
Uses 100% FRESH EXTERNAL HD PAINTINGS & HERITAGE PHOTOS (zero text-stamped video screenshots!)
combined with every signature graphic effect observed inside QXCby2NBnrs:
  1. parchment_ink_reveal       - Aged Mewar Parchment + Torn Watercolor/Ink-Bleed Paint Reveal Masks
  2. tilted_archival_card       - Tilted Matte Archival Frame + Drop Shadow over Historic Tapestry/Map
  3. blazing_battle_embers      - Crimson/Saffron Sunset + Blazing Sun Rays + Fire Embers + Pratap Cutout
  4. crimson_ink_drop_parchment - Blossoming Crimson Ink Splatter Drops on Aged Parchment + Talwar
  5. diagonal_sword_slash_split - Dual-Battle Diagonal Blade Slash Split with Animated Metallic Glint
  6. golden_sunbeam_crest       - Monumental `SHOORVEER MAHARANA PRATAP` Sunburst + Sword & Cutout Crest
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

if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.Resampling.LANCZOS


_FONT_CACHE: Dict[Tuple[str, int], ImageFont.ImageFont] = {}


def load_hero_font(style: str, size: int) -> ImageFont.ImageFont:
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
        "serif": [
            "/System/Library/Fonts/Supplemental/Bodoni 72.ttc",
            "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
            "./fonts/Arial.ttf",
        ],
        "italic": [
            "/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf",
            "/System/Library/Fonts/Supplemental/Times New Roman Bold Italic.ttf",
            "./fonts/Arial.ttf",
        ],
    }

    for path in candidates.get(style, candidates["condensed"]):
        if os.path.exists(path):
            for idx in ([1, 0] if (path.endswith(".ttc") and style == "serif") else [0]):
                try:
                    f = ImageFont.truetype(path, size=size, index=idx)
                    _FONT_CACHE[key] = f
                    return f
                except Exception:
                    continue

    f = ImageFont.load_default()
    _FONT_CACHE[key] = f
    return f


def ease_out_expo(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 if x >= 1.0 else 1.0 - (2.0 ** (-10.0 * x))


def ease_in_out_sine(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return -(math.cos(math.pi * x) - 1.0) / 2.0


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


# ---------------------------------------------------------------------------
# 1. PROCEDURAL PARCHMENT, TORN INK MASKS, SUN FLARE & FIRE EMBERS
# ---------------------------------------------------------------------------

def build_aged_parchment(w: int, h: int, tone: Tuple[int, int, int] = (224, 206, 170)) -> Image.Image:
    """Authentic coffee-stained / sepia Mewar manuscript canvas matching `QXCby2NBnrs` #1, #19, #27."""
    rng = np.random.default_rng(1576)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vign = np.sqrt(((xx - w * 0.5) / (w * 0.62)) ** 2 + ((yy - h * 0.5) / (h * 0.62)) ** 2)
    # Soft organic parchment blotches
    stain = (
        0.06 * np.sin(xx * 0.011) * np.cos(yy * 0.013)
        + 0.04 * np.cos((xx + yy) * 0.008)
    )
    shade = 1.08 - 0.30 * np.clip(vign, 0.0, 1.5) + stain
    noise = rng.normal(0.0, 7.5, size=(h, w)).astype(np.float32)
    arr = np.zeros((h, w, 3), dtype=np.float32)
    for ch in range(3):
        arr[:, :, ch] = tone[ch] * shade + noise
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def build_ink_splatter_masks(w: int, h: int, variants: int = 4) -> List[Image.Image]:
    """
    Creates organic torn watercolor / ink-bleed masks (`scan_shoorveer` #6, #8, #14, #17, #25, #31)
    so external paintings bleed onto the aged parchment with rough brush edges & splatters!
    """
    masks = []
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for v in range(variants):
        rng = random.Random(1576 + v * 97)
        cx = w * (0.50 if v % 2 == 0 else (0.36 if v == 1 else 0.62))
        cy = h * (0.48 if v != 2 else 0.44)
        rx = w * (0.38 if v % 2 == 0 else 0.32)
        ry = h * 0.36
        nx = (xx - cx) / rx
        ny = (yy - cy) / ry
        ang = np.arctan2(ny, nx)
        # Torn angular brush edge distortion
        noise_r = (
            0.16 * np.sin(ang * 5.0 + v * 1.4)
            + 0.11 * np.cos(ang * 11.0 - v)
            + 0.07 * np.sin(ang * 23.0 + v * 2.1)
        )
        dist = np.sqrt(nx * nx + ny * ny) - noise_r
        core = np.clip((1.0 - dist) * 4.5, 0.0, 1.0)

        m_pil = Image.fromarray((core * 255.0).astype(np.uint8), "L")
        md = ImageDraw.Draw(m_pil, "L")
        # Add organic outer brush splatters & ink specks along mask edge
        for _ in range(34):
            a = rng.uniform(0, math.tau)
            rr = rng.uniform(0.75, 1.18)
            sx = int(cx + math.cos(a) * rx * rr)
            sy = int(cy + math.sin(a) * ry * rr)
            sr = rng.randint(6, 28)
            md.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=rng.randint(150, 245))
        masks.append(m_pil.filter(ImageFilter.GaussianBlur(3)))
    return masks


def build_fire_embers_meta(w: int = 1280, h: int = 720) -> List[Any]:
    rng = random.Random(1540)
    return [
        (
            rng.uniform(0, w), rng.uniform(0, h), rng.uniform(45, 110), rng.uniform(16, 40),
            rng.uniform(0, math.tau), rng.randint(2, 5),
            (255, 196, 72) if rng.random() > 0.4 else (255, 92, 34), rng.randint(120, 220),
        )
        for _ in range(44)
    ]


def draw_battle_fire_embers(frame: Image.Image, t: float, embers: List[Any]):
    w, h = frame.size
    d = ImageDraw.Draw(frame, "RGBA")
    for x0, y0, vy, sway, ph, rad, col, alpha in embers:
        ey = (y0 - t * vy) % (h + 40) - 20
        ex = (x0 + t * 28.0 + math.sin(t * 2.2 + ph) * sway) % w
        pulse = int(alpha * (0.55 + 0.45 * math.sin(t * 3.1 + ph)))
        d.ellipse((ex - rad * 2.6, ey - rad * 2.6, ex + rad * 2.6, ey + rad * 2.6), fill=(col[0], col[1], col[2], max(10, pulse // 4)))
        d.ellipse((ex - rad, ey - rad * 0.7, ex + rad, ey + rad * 0.7), fill=(255, 240, 180, min(230, pulse)))


def draw_blazing_sun_flare(frame: Image.Image, cx: int, cy: int, intensity: float = 0.75):
    w, h = frame.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    for r, a, col in ((220, 65, (255, 142, 48)), (135, 115, (255, 212, 110)), (65, 165, (255, 248, 210))):
        alpha = int(a * intensity)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(col[0], col[1], col[2], alpha))
    # Subtle anamorphic golden glare streak
    d.rectangle((0, cy - 8, w, cy + 8), fill=(255, 210, 120, int(45 * intensity)))
    ov = ov.filter(ImageFilter.GaussianBlur(18))
    frame.alpha_composite(ov)


def draw_crimson_ink_splatters(frame: Image.Image, local_t: float, seed: int = 1):
    """Animated falling/blossoming crimson ink drops on aged parchment (`scan_shoorveer` #28)."""
    w, h = frame.size
    rng = random.Random(seed)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    for k in range(14):
        trig = (k * 0.14)
        if local_t < trig:
            continue
        p = ease_out_expo(min(1.0, (local_t - trig) / 0.35))
        cx = int(rng.uniform(w * 0.08, w * 0.92))
        cy = int(rng.uniform(h * 0.12, h * 0.88))
        r = int(rng.uniform(18, 72) * p)
        alpha = int(rng.randint(140, 215))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(118, 16, 16, alpha))
        for _ in range(4):
            ang = rng.uniform(0, math.tau)
            dist = r * rng.uniform(1.0, 1.55)
            sr = max(3, int(r * 0.18))
            sx, sy = int(cx + math.cos(ang) * dist), int(cy + math.sin(ang) * dist)
            d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(128, 18, 18, alpha))
    frame.alpha_composite(ov.filter(ImageFilter.GaussianBlur(1)))


# ---------------------------------------------------------------------------
# 2. CLEAN CALLIGRAPHIC HINGLISH TYPOGRAPHY
# ---------------------------------------------------------------------------

def _truncate_sub(sub: str, max_chars: int = 42) -> str:
    return sub if len(sub) <= max_chars else sub[:max_chars].rsplit(" ", 1)[0]


def draw_shoorveer_caption(
    canvas: Image.Image,
    main_txt: str,
    sub_txt: str,
    cx: int,
    cy: int,
    local_t: float,
    dur: float,
    max_w: int,
    dark_ink: bool = True,
    with_banner: bool = False,
    style: str = "condensed",
    scale: float = 1.0,
):
    if not main_txt:
        return
    h = canvas.size[1]
    sub_txt = _truncate_sub(sub_txt, 42)
    f_main = load_hero_font(style, max(46, int(h * 0.105 * scale)))
    f_sub = load_hero_font("italic", max(22, int(h * 0.040 * min(1.1, scale))))

    d = ImageDraw.Draw(canvas, "RGBA")
    mb = d.textbbox((0, 0), main_txt, font=f_main)
    mw, mh = mb[2] - mb[0], mb[3] - mb[1]
    if mw > max_w:
        f_main = load_hero_font(style, max(28, int(f_main.size * (max_w / max(1, mw)))))
        mb = d.textbbox((0, 0), main_txt, font=f_main)
        mw, mh = mb[2] - mb[0], mb[3] - mb[1]

    sb_w, sb_h = 0, 0
    if sub_txt:
        sb = d.textbbox((0, 0), sub_txt, font=f_sub)
        sb_w, sb_h = sb[2] - sb[0], sb[3] - sb[1]
        if sb_w > max_w:
            f_sub = load_hero_font("italic", max(16, int(f_sub.size * (max_w / max(1, sb_w)))))
            sb = d.textbbox((0, 0), sub_txt, font=f_sub)
            sb_w, sb_h = sb[2] - sb[0], sb[3] - sb[1]

    pop = ease_out_expo(min(1.0, local_t / 0.25))
    fade_out = 1.0 if (dur - local_t) > 0.12 else max(0.0, (dur - local_t) / 0.12)
    alpha = int(255 * min(1.0, local_t / 0.06) * fade_out)
    if alpha <= 4:
        return

    cy_cur = max(mh // 2 + 18, cy + int(lerp(16, 0, pop)))
    if cy_cur + mh // 2 + sb_h + 24 > h:
        cy_cur = h - mh // 2 - sb_h - 24

    if with_banner:
        bw = max(mw, sb_w) + 60
        bh = mh + (sb_h + 22 if sub_txt else 0) + 30
        x0 = max(14, cx - bw // 2)
        y0 = max(10, cy_cur - mh // 2 - 14)
        d.rounded_rectangle(
            (x0, y0, min(canvas.size[0] - 14, x0 + bw), y0 + bh),
            radius=12,
            fill=(24, 12, 8, int(alpha * 0.80)) if not dark_ink else (240, 224, 188, int(alpha * 0.86)),
            outline=(192, 54, 28, int(alpha * 0.72)),
            width=2,
        )

    if dark_ink:
        c_main = (22, 14, 10, alpha)
        c_sub = (146, 18, 16, alpha)
        c_sh = (248, 236, 206, int(alpha * 0.92))
    else:
        c_main = (255, 242, 208, alpha)
        c_sub = (255, 198, 92, alpha)
        c_sh = (14, 6, 4, int(alpha * 0.88))

    if dark_ink:
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            d.text((cx + dx, cy_cur + dy), main_txt, font=f_main, fill=c_sh, anchor="mm")
    else:
        d.text((cx + 3, cy_cur + 3), main_txt, font=f_main, fill=c_sh, anchor="mm")
    d.text((cx, cy_cur), main_txt, font=f_main, fill=c_main, anchor="mm")
    if sub_txt:
        sy = cy_cur + mh // 2 + 22
        if dark_ink:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                d.text((cx + dx, sy + dy), sub_txt, font=f_sub, fill=c_sh, anchor="mm")
        else:
            d.text((cx + 2, sy + 2), sub_txt, font=f_sub, fill=c_sh, anchor="mm")
        d.text((cx, sy), sub_txt, font=f_sub, fill=c_sub, anchor="mm")


# ---------------------------------------------------------------------------
# 3. MASTER SHOORVEER GRAPHICS AE ENGINE (EXTERNAL HD ARTWORK + CODE FX)
# ---------------------------------------------------------------------------

def render_shoorveer_maharana_song(
    audio_mp3: str,
    lyrics_json: str,
    external_photo_paths: List[str],
    cutout_pratap_path: str,
    cutout_talwar_path: str,
    map_photo_path: str,
    output_mp4: str,
    fps: int = 24,
    target_size: Tuple[int, int] = (1280, 720),
    max_duration: Optional[float] = 211.0,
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

    outro_start = max(120.0, total_dur - 6.0)
    clean_beats = [b for b in beats if float(b["start"]) < outro_start - 0.5]

    parchment = build_aged_parchment(w, h, (224, 206, 170))
    parchment_dark = build_aged_parchment(w, h, (42, 22, 16))
    ink_masks = build_ink_splatter_masks(w, h, variants=4)
    embers_meta = build_fire_embers_meta(w, h)

    # Load clean external HD artwork (overscaled slightly for silky Ken Burns motion)
    art_pool: List[Image.Image] = []
    for p in external_photo_paths:
        im = Image.open(p).convert("RGB")
        # Slight warm sepia-saffron heritage polish so all photos feel part of one epic world
        im = ImageEnhance.Color(im).enhance(1.06)
        im = ImageEnhance.Contrast(im).enhance(1.10)
        sc = max((w * 1.08) / im.width, (h * 1.08) / im.height)
        rw, rh = int(im.width * sc), int(im.height * sc)
        r_im = im.resize((rw, rh), Image.Resampling.LANCZOS)
        art_pool.append(r_im.crop(((rw - w) // 2, (rh - h) // 2, (rw + w) // 2, (rh + h) // 2)))

    # Historic map parchment wash (`scan_shoorveer` #3 style)
    map_bg = parchment.copy()
    if map_photo_path and os.path.exists(map_photo_path):
        mp = Image.open(map_photo_path).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
        mp_sepia = ImageEnhance.Color(mp).enhance(0.45)
        map_bg = Image.blend(parchment, mp_sepia, 0.42)

    # Load unclipped Maharana Pratap portrait + Engraved Royal Talwar cutouts
    pratap_im = Image.open(cutout_pratap_path).convert("RGBA")
    ps = min((w * 0.48) / pratap_im.width, (h * 0.86) / pratap_im.height)
    pratap_cut = pratap_im.resize((int(pratap_im.width * ps), int(pratap_im.height * ps)), Image.Resampling.LANCZOS)

    talwar_im = Image.open(cutout_talwar_path).convert("RGBA")
    ts = (h * 0.72) / max(1, talwar_im.height)
    talwar_cut = talwar_im.resize((int(talwar_im.width * ts), int(talwar_im.height * ts)), Image.Resampling.LANCZOS)

    # Precompute Crimson Sunset Battlefield Backdrop for `blazing_battle_embers`
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sd = np.sqrt(((xx - w * 0.5) / (w * 0.55)) ** 2 + ((yy - h * 0.35) / (h * 0.65)) ** 2)
    glow = np.clip(1.0 - sd, 0.0, 1.0) ** 1.35
    fire_bg = np.zeros((h, w, 3), dtype=np.float32)
    fire_bg[:, :, 0] = 68 + 178 * glow
    fire_bg[:, :, 1] = 16 + 98 * (glow ** 1.6)
    fire_bg[:, :, 2] = 10 + 22 * (glow ** 2.0)
    fire_bg_pil = Image.fromarray(np.clip(fire_bg, 0, 255).astype(np.uint8), "RGB")

    # Precompute rounded subtle frame for tilted archival card (`scan_shoorveer` #2, #33)
    cw, ch = int(w * 0.58), int(h * 0.54)
    matte_mask = Image.new("L", (cw + 24, ch + 24), 255)

    SHOORVEER_SCENES = [
        "parchment_ink_reveal",
        "blazing_battle_embers",
        "tilted_archival_card",
        "diagonal_sword_slash_split",
        "crimson_ink_drop_parchment",
        "parchment_ink_reveal",
    ]

    # Build RAPID PER-LINE TIMELINE + Title Crest (`17.8s..31.0s` war-horn break) & Finale!
    timeline: List[Tuple[float, float, str, int, int, Optional[Dict[str, Any]]]] = []
    num_art = len(art_pool)

    for k, b in enumerate(clean_beats):
        s_t = float(b["start"])
        n_t = float(clean_beats[k + 1]["start"]) if k + 1 < len(clean_beats) else outro_start
        gap = n_t - float(b["end"])
        sc_name = SHOORVEER_SCENES[k % len(SHOORVEER_SCENES)]
        a_id = (k * 5 + 1) % num_art
        m_id = k % len(ink_masks)

        if gap > 5.0:
            mid = min(n_t - 0.5, float(b["end"]) + 0.8)
            timeline.append((s_t, mid, sc_name, a_id, m_id, b))
            # During long instrumental war-horn breaks (like 18s..31s & 118s..128s), show epic Golden Title Crest!
            br_sc = "golden_sunbeam_crest" if (16.0 <= mid <= 32.0 or 116.0 <= mid <= 130.0) else "blazing_battle_embers"
            timeline.append((mid, n_t, br_sc, (a_id + 3) % num_art, (m_id + 1) % len(ink_masks), None))
        else:
            timeline.append((s_t, n_t, sc_name, a_id, m_id, b))

    timeline.append((outro_start, total_dur + 1.0, "golden_sunbeam_crest", 0, 0, None))

    print(
        f"⚔️ [Shoorveer Maharana AE] Built {len(timeline)} per-line epic scenes across {total_dur:.1f}s "
        f"using {num_art} fresh external HD artworks + 2 crisp cutouts!"
    )

    FADE_HALF = 0.12
    f_crest_sub = load_hero_font("condensed", 34)
    f_crest_lg = load_hero_font("serif", 82)
    f_crest_xl = load_hero_font("condensed", 104)

    def render_scene(
        w_info: Tuple[float, float, str, int, int, Optional[Dict[str, Any]]],
        t: float,
        cur_beat: Optional[Dict[str, Any]],
    ) -> Image.Image:
        w_s, w_e, sc, a_idx, mask_i, _ = w_info
        dur = max(0.5, w_e - w_s)
        local_t = max(0.0, t - w_s)
        p_w = max(0.0, min(1.0, local_t / dur))

        art_a = art_pool[a_idx % num_art]
        art_b = art_pool[(a_idx + 5) % num_art]
        m_txt = str(cur_beat["main"]) if cur_beat else ""
        s_txt = str(cur_beat.get("sub", "")) if cur_beat else ""

        if sc == "parchment_ink_reveal":
            # Exact replica of `scan_shoorveer` #6, #8, #14, #17, #25: Parchment + Torn Watercolor Mask Reveal!
            frame = (map_bg if a_idx % 3 == 0 else parchment).copy().convert("RGBA")
            # Animate mask spreading open cleanly in first 0.55s
            rev_sc = lerp(0.45, 1.08, ease_out_expo(min(1.0, local_t / 0.55)))
            base_mask = ink_masks[mask_i % len(ink_masks)]
            mw, mh = int(w * rev_sc), int(h * rev_sc)
            m_scaled = base_mask.resize((mw, mh), Image.Resampling.BILINEAR)
            m_crop = m_scaled.crop(((mw - w) // 2, (mh - h) // 2, (mw + w) // 2, (mh + h) // 2)) if rev_sc > 1.0 else Image.new("L", (w, h), 0)
            if rev_sc <= 1.0:
                m_crop.paste(m_scaled, ((w - mw) // 2, (h - mh) // 2))

            art_rgba = ImageEnhance.Color(art_a).enhance(0.88).convert("RGBA")
            art_rgba.putalpha(m_crop)
            frame.alpha_composite(art_rgba)
            draw_battle_fire_embers(frame, t, embers_meta[:18])
            # Clean lyric positioned in banner along lower edge (`#6`, #8, #14) so artwork faces never get buried!
            draw_shoorveer_caption(frame, m_txt, s_txt, w // 2, int(h * 0.82), local_t, dur, int(w * 0.86), dark_ink=False, with_banner=True, style="condensed")

        elif sc == "tilted_archival_card":
            # Exact replica of `scan_shoorveer` #2, #33: Tilted Matte Archival Photo over Map Parchment!
            frame = map_bg.copy().convert("RGBA")
            card_rgb = art_a.resize((cw, ch), Image.Resampling.LANCZOS)
            # Crisp archival ivory-border card (`+12px` margin) + drop shadow
            bordered = Image.new("RGBA", (cw + 24, ch + 24), (244, 234, 208, 255))
            bordered.paste(card_rgb, (12, 12))
            ang = (-4.8 if a_idx % 2 == 0 else 4.2) + math.sin(p_w * math.pi) * 1.2
            shadow = Image.new("RGBA", bordered.size, (16, 10, 6, 120)).rotate(ang, resample=Image.Resampling.BICUBIC, expand=True).filter(ImageFilter.GaussianBlur(8))
            rot_card = bordered.rotate(ang, resample=Image.Resampling.BICUBIC, expand=True)

            px = (w - rot_card.width) // 2
            py = int(h * 0.42 - rot_card.height // 2)
            frame.alpha_composite(shadow, (px + 10, py + 12))
            frame.alpha_composite(rot_card, (px, py))
            draw_shoorveer_caption(frame, m_txt, s_txt, w // 2, int(h * 0.84), local_t, dur, int(w * 0.88), dark_ink=True, with_banner=True, style="serif")

        elif sc == "blazing_battle_embers":
            # Exact replica of `scan_shoorveer` #10, #11, #20, #29: Crimson Saffron Sunset + Blazing Sun Flare + Embers + Pratap Cutout!
            bg_blend = Image.blend(fire_bg_pil, art_a, 0.52).convert("RGBA")
            frame = bg_blend
            draw_blazing_sun_flare(frame, int(w * 0.25 if a_idx % 2 == 0 else w * 0.75), int(h * 0.26), intensity=0.82)
            draw_battle_fire_embers(frame, t, embers_meta)

            # Place Maharana Pratap cutout on Left/Right opposite lyrics (`#20` silhouette / fiery warrior look)
            sc_p = 0.94 + 0.05 * ease_in_out_sine(p_w)
            pw_c, ph_c = int(pratap_cut.width * sc_p), int(pratap_cut.height * sc_p)
            p_res = pratap_cut.resize((pw_c, ph_c), Image.Resampling.BILINEAR)
            if a_idx % 2 == 0:
                frame.alpha_composite(p_res, (int(w * 0.05), h - ph_c))
                tx = int(w * 0.65)
            else:
                frame.alpha_composite(p_res, (int(w * 0.95 - pw_c), h - ph_c))
                tx = int(w * 0.35)
            draw_shoorveer_caption(frame, m_txt, s_txt, tx, int(h * 0.48), local_t, dur, int(w * 0.52), dark_ink=False, with_banner=False, style="condensed", scale=1.05)

        elif sc == "crimson_ink_drop_parchment":
            # Exact replica of `scan_shoorveer` #28 + Talwar: Crimson Splatter Ink Drops + Antique Sword!
            frame = parchment.copy().convert("RGBA")
            draw_crimson_ink_splatters(frame, local_t, seed=a_idx + 28)
            tx_off = int(w * 0.80) if a_idx % 2 == 0 else int(w * 0.14)
            frame.alpha_composite(talwar_cut, (tx_off - talwar_cut.width // 2, int(h * 0.14)))
            cx_txt = int(w * 0.42) if a_idx % 2 == 0 else int(w * 0.58)
            draw_shoorveer_caption(frame, m_txt, s_txt, cx_txt, int(h * 0.48), local_t, dur, int(w * 0.66), dark_ink=True, with_banner=False, style="serif", scale=1.06)

        elif sc == "diagonal_sword_slash_split":
            # Exact replica of `scan_shoorveer` #34: Diagonal Battle Slash Splitting 2 Paintings + Metallic Glint!
            split_mask = (xx / w * 1.15 + yy / h * 0.25) > 0.70
            a_np = np.array(art_a, dtype=np.uint8)
            b_np = np.array(art_b, dtype=np.uint8)
            comp = np.where(split_mask[:, :, None], b_np, a_np)
            frame = Image.fromarray(comp, "RGB").convert("RGBA")
            # Sharp diagonal crimson-gold sword slash line across split
            d = ImageDraw.Draw(frame, "RGBA")
            x_top = int(w * 0.70 / 1.15)
            x_bot = int((0.70 - 0.25) * w / 1.15)
            d.line([(x_top, 0), (x_bot, h)], fill=(255, 224, 142, 235), width=6)
            d.line([(x_top, 0), (x_bot, h)], fill=(196, 28, 22, 180), width=12)
            draw_battle_fire_embers(frame, t, embers_meta[:20])
            draw_shoorveer_caption(frame, m_txt, s_txt, w // 2, int(h * 0.80), local_t, dur, int(w * 0.86), dark_ink=False, with_banner=True, style="condensed")

        else:  # "golden_sunbeam_crest" (`18..31s` & `205..211s` Title Crest!)
            frame = Image.blend(fire_bg_pil, art_a, 0.42).convert("RGBA")
            draw_blazing_sun_flare(frame, int(w * 0.52), int(h * 0.22), intensity=0.68)
            draw_battle_fire_embers(frame, t, embers_meta)

            sc_p = 0.92 + 0.04 * ease_in_out_sine(p_w)
            pw_c, ph_c = int(pratap_cut.width * sc_p), int(pratap_cut.height * sc_p)
            frame.alpha_composite(pratap_cut.resize((pw_c, ph_c), Image.Resampling.BILINEAR), (int(w * 0.02), h - ph_c))
            tw_c, th_c = int(talwar_cut.width * 0.84), int(talwar_cut.height * 0.84)
            frame.alpha_composite(talwar_cut.resize((tw_c, th_c), Image.Resampling.BILINEAR), (int(w * 0.89 - tw_c // 2), int(h * 0.16)))

            d = ImageDraw.Draw(frame, "RGBA")
            a_o = int(255 * min(1.0, local_t / 0.65))
            tx_c = int(w * 0.54)
            d.rounded_rectangle((int(w * 0.30), int(h * 0.26), int(w * 0.78), int(h * 0.77)), radius=18, fill=(18, 8, 6, int(a_o * 0.55)), outline=(235, 168, 72, int(a_o * 0.45)), width=2)
            for txt, fnt, yy_p, col in (
                ("S H O O R V E E R", f_crest_sub, 0.33, (255, 224, 152, a_o)),
                ("MAHARANA", load_hero_font("condensed", 86), 0.46, (255, 248, 224, a_o)),
                ("PRATAP", load_hero_font("serif", 74), 0.59, (255, 198, 92, a_o)),
                ("RAPPERIYA BAALAM • JAGIRDAR RV", load_hero_font("italic", 19), 0.70, (255, 232, 200, a_o)),
            ):
                d.text((tx_c + 3, int(h * yy_p) + 3), txt, font=fnt, fill=(12, 4, 2, int(a_o * 0.88)), anchor="mm")
                d.text((tx_c, int(h * yy_p)), txt, font=fnt, fill=col, anchor="mm")

        return frame

    temp_v = output_mp4 + ".video_only.mp4"
    proc = subprocess.Popen([
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-threads", "2",
        temp_v,
    ], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    tl_idx = 0
    beat_cursor = 0
    try:
        for f_idx in range(total_frames):
            t = f_idx / float(fps)
            while tl_idx < len(timeline) - 1 and t >= timeline[tl_idx][1]:
                tl_idx += 1
            while beat_cursor < len(clean_beats) and t > float(clean_beats[beat_cursor]["end"]):
                beat_cursor += 1
            cur_beat = None
            if beat_cursor < len(clean_beats) and float(clean_beats[beat_cursor]["start"]) <= t <= float(clean_beats[beat_cursor]["end"]):
                cur_beat = clean_beats[beat_cursor]

            w_info = timeline[tl_idx]
            w_s, w_e = w_info[0], w_info[1]
            frame = None
            if tl_idx < len(timeline) - 1 and t >= (w_e - FADE_HALF):
                p_f = ease_in_out_sine((t - (w_e - FADE_HALF)) / (2.0 * FADE_HALF))
                fa = render_scene(w_info, t, cur_beat)
                fb = render_scene(timeline[tl_idx + 1], t, cur_beat)
                frame = Image.blend(fa, fb, p_f)
                del fa, fb
            elif tl_idx > 0 and t < (w_s + FADE_HALF):
                p_f = ease_in_out_sine((t - (w_s - FADE_HALF)) / (2.0 * FADE_HALF))
                fa = render_scene(timeline[tl_idx - 1], t, cur_beat)
                fb = render_scene(w_info, t, cur_beat)
                frame = Image.blend(fa, fb, p_f)
                del fa, fb

            if frame is None:
                frame = render_scene(w_info, t, cur_beat)

            out_u8 = np.array(frame.convert("RGB"), dtype=np.uint8)
            proc.stdin.write(out_u8.tobytes())
            del frame, out_u8
            if f_idx % 48 == 0:
                gc.collect()
    finally:
        if proc.stdin:
            try:
                proc.stdin.close()
            except Exception:
                pass
        proc.wait()

    print(f"⚔️ [Shoorveer Maharana AE] Muxing original audio -> {output_mp4}...")
    subprocess.run([
        "ffmpeg", "-y",
        "-i", temp_v, "-i", audio_mp3,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart",
        output_mp4,
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(temp_v):
        try:
            os.remove(temp_v)
        except Exception:
            pass
    gc.collect()
    return output_mp4
