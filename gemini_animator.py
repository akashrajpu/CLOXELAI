import os
import re
import time
import math
import gc
import subprocess
import imageio
import warnings
import logging
import types
import numpy as np
from PIL import Image, ImageDraw, ImageFont

warnings.filterwarnings("ignore")
logging.getLogger("google_genai").setLevel(logging.ERROR)

REPO_DIR = os.path.dirname(os.path.abspath(__file__))


def load_cartoon_font(size: int = 24, text_sample: str = "") -> ImageFont.ImageFont:
    """Loads crisp cartoon/storytelling font supporting Latin, Hinglish, and Devanagari."""
    size = max(12, int(size))
    has_dev = bool(re.search(r"[\u0900-\u097F]", text_sample or ""))
    fonts_dir = os.path.join(REPO_DIR, "fonts")
    if has_dev:
        candidates = [
            os.path.join(fonts_dir, "NotoSansDevanagari-Bold.ttf"),
            os.path.join(fonts_dir, "Mukta-Bold.ttf"),
            "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
            "/System/Library/Fonts/Kohinoor.ttc",
            os.path.join(fonts_dir, "Arial.ttf"),
        ]
    else:
        candidates = [
            os.path.join(fonts_dir, "Mukta-Bold.ttf"),
            os.path.join(fonts_dir, "Arial.ttf"),
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
        ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


# =============================================================================
# 2D STORYBOOK VECTOR CARTOON STUDIO KIT (Rich Outlined Chibi & Scenery API)
# =============================================================================
_SKY_BASE_CACHE = {}


def _tint(col, factor: float):
    return tuple(max(0, min(255, int(c * factor))) for c in col[:3])


def draw_sky_and_hills(img: Image.Image, frame_idx: int = 0, is_night: bool = False, ground_ratio: float = 0.72, **kwargs):
    """Paints smooth gradient sky, dual rolling outlined hills & subtle grass tufts onto img."""
    w, h = img.size
    key = (w, h, bool(is_night), round(ground_ratio, 2))
    if key not in _SKY_BASE_CACHE:
        yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
        if is_night:
            top = np.array([14, 24, 58], dtype=np.float32)
            bot = np.array([48, 72, 118], dtype=np.float32)
        else:
            top = np.array([116, 194, 238], dtype=np.float32)
            bot = np.array([255, 244, 214], dtype=np.float32)
        t_sky = np.clip(yy / max(0.2, ground_ratio + 0.05), 0.0, 1.0)
        grad = (top[None, None, :] * (1.0 - t_sky[:, :, None]) + bot[None, None, :] * t_sky[:, :, None]).astype(np.uint8)
        grad = np.broadcast_to(grad, (h, w, 3)).copy()
        base = Image.fromarray(grad)
        d = ImageDraw.Draw(base)

        gy = int(h * ground_ratio)
        outline = (30, 41, 59)
        ow = max(2, int(h * 0.0045))

        # Night stars
        if is_night:
            for si in range(28):
                sx = int(((si * 97 + 31) % 100) / 100.0 * w)
                sy = int(((si * 53 + 17) % 58) / 100.0 * h)
                sr = 1 if si % 3 else 2
                d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 250, 210))

        # Back hill (soft sunny lime green)
        hill_back = (36, 78, 56) if is_night else (154, 214, 96)
        pts_back = [(0, h)]
        for x in range(0, w + 16, 16):
            ang = (x / max(1, w)) * math.pi * 2.0
            yy_h = gy - int(h * 0.08 * math.sin(ang * 0.85 + 0.4) + h * 0.03)
            pts_back.append((x, yy_h))
        pts_back.append((w, h))
        d.polygon(pts_back, fill=hill_back, outline=outline)
        d.line(pts_back[1:-1], fill=outline, width=ow)

        # Front rolling lawn (rich meadow green)
        hill_front = (26, 62, 42) if is_night else (96, 186, 72)
        pts_front = [(0, h)]
        for x in range(0, w + 16, 16):
            ang = (x / max(1, w)) * math.pi * 2.0
            yy_f = gy + int(h * 0.032 * math.sin(ang * 1.15 - 1.1))
            pts_front.append((x, yy_f))
        pts_front.append((w, h))
        d.polygon(pts_front, fill=hill_front, outline=outline)
        d.line(pts_front[1:-1], fill=outline, width=ow)

        # Crisp little 'v' grass tufts scattered on foreground meadow
        tuft_col = (20, 48, 32) if is_night else (64, 146, 48)
        for ti in range(18):
            tx = int(((ti * 71 + 29) % 94 + 3) / 100.0 * w)
            ty = gy + int(h * 0.06 + ((ti * 43) % 18) / 100.0 * h)
            if ty < h - int(h * 0.03):
                sz = max(4, int(h * 0.014))
                d.line((tx, ty, tx - sz, ty - sz), fill=tuft_col, width=max(1, ow - 1))
                d.line((tx, ty, tx + sz // 2, ty - sz), fill=tuft_col, width=max(1, ow - 1))

        if len(_SKY_BASE_CACHE) > 8:
            _SKY_BASE_CACHE.clear()
        _SKY_BASE_CACHE[key] = base

    img.paste(_SKY_BASE_CACHE[key], (0, 0))


def draw_smiling_sun(draw, cx: int, cy: int, r: int = 34, frame_idx: int = 0, is_night: bool = False, **kwargs):
    """Draws outlined smiling cartoon sun with pulsing rays (or outlined crescent moon at night)."""
    cx, cy, r = int(cx), int(cy), max(14, int(r))
    ow = max(2, int(r * 0.07))
    outline = (30, 41, 59)
    if is_night:
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(248, 244, 200), outline=outline, width=ow)
        draw.ellipse((cx - int(r * 0.45), cy - int(r * 0.9), cx + int(r * 0.85), cy + int(r * 0.55)), fill=(22, 34, 72))
        return

    # 10 radiating sunbeams
    rot = frame_idx * 0.03
    for i in range(10):
        ang = rot + i * (2.0 * math.pi / 10.0)
        r1 = r * 1.18
        r2 = r * (1.48 if i % 2 == 0 else 1.36)
        x1, y1 = cx + int(math.cos(ang) * r1), cy + int(math.sin(ang) * r1)
        x2, y2 = cx + int(math.cos(ang) * r2), cy + int(math.sin(ang) * r2)
        draw.line((x1, y1, x2, y2), fill=(250, 204, 21), width=max(2, ow + 1))

    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(253, 224, 71), outline=outline, width=ow)
    er = max(2, int(r * 0.09))
    ex_off = int(r * 0.30)
    ey = cy - int(r * 0.14)
    draw.ellipse((cx - ex_off - er, ey - er, cx - ex_off + er, ey + er), fill=outline)
    draw.ellipse((cx + ex_off - er, ey - er, cx + ex_off + er, ey + er), fill=outline)
    sm_r = int(r * 0.38)
    draw.arc((cx - sm_r, cy - int(r * 0.12), cx + sm_r, cy + int(r * 0.48)), start=15, end=165, fill=outline, width=max(2, ow))


def draw_cloud(draw, cx: int, cy: int, scale: float = 1.0, **kwargs):
    """Draws soft fluffy storybook white cloud."""
    cx, cy = int(cx), int(cy)
    s = max(0.35, float(scale))
    c_fill = (255, 255, 255)
    c_shadow = (232, 242, 252)
    puffs = [(-32, 4, 22), (-10, -10, 28), (18, -4, 25), (38, 6, 19), (4, 10, 22)]
    for dx, dy, rad in puffs:
        rr = int(rad * s)
        px, py = cx + int(dx * s), cy + int(dy * s)
        draw.ellipse((px - rr, py - rr + 3, px + rr, py + rr + 3), fill=c_shadow)
    for dx, dy, rad in puffs:
        rr = int(rad * s)
        px, py = cx + int(dx * s), cy + int(dy * s)
        draw.ellipse((px - rr, py - rr, px + rr, py + rr), fill=c_fill)


def draw_cartoon_tree(draw, cx: int, ground_y: int, scale: float = 1.0, fruits: str = None, **kwargs):
    """Draws lush multi-puff outlined tree with optional apples/fruits."""
    cx, gy = int(cx), int(ground_y)
    s = max(0.4, float(scale))
    outline = (30, 41, 59)
    ow = max(2, int(2.6 * s))

    # Ground shadow
    draw.ellipse((cx - int(55 * s), gy - int(8 * s), cx + int(55 * s), gy + int(10 * s)), fill=(72, 148, 56))
    # Tapered trunk
    tw_bot = int(20 * s)
    tw_top = int(12 * s)
    th = int(112 * s)
    trunk_pts = [(cx - tw_bot, gy), (cx - tw_top, gy - th), (cx + tw_top, gy - th), (cx + tw_bot, gy)]
    draw.polygon(trunk_pts, fill=(142, 92, 50), outline=outline)
    draw.line(trunk_pts + [trunk_pts[0]], fill=outline, width=ow)

    # Canopy puffs (left, right, top)
    puffs = [
        (-int(44 * s), -int(130 * s), int(48 * s), (68, 166, 72)),
        (int(44 * s), -int(128 * s), int(46 * s), (68, 166, 72)),
        (0, -int(162 * s), int(56 * s), (78, 182, 82)),
        (-int(12 * s), -int(122 * s), int(48 * s), (86, 190, 90)),
    ]
    for dx, dy, rad, col in puffs:
        px, py = cx + dx, gy + dy
        draw.ellipse((px - rad, py - rad, px + rad, py + rad), fill=col, outline=outline, width=ow)

    if fruits:
        fr_col = (239, 68, 68) if "apple" in fruits.lower() or "seb" in fruits.lower() else (245, 158, 11)
        spots = [(-42, -135), (8, -172), (38, -126), (-10, -118), (22, -148)]
        ar = max(4, int(9 * s))
        for fx, fy in spots:
            ax, ay = cx + int(fx * s), gy + int(fy * s)
            draw.ellipse((ax - ar, ay - ar, ax + ar, ay + ar), fill=fr_col, outline=outline, width=max(1, ow - 1))
            draw.ellipse((ax - ar // 2, ay - ar // 2, ax - ar // 6, ay - ar // 6), fill=(255, 210, 210))


def draw_cartoon_house(draw, cx: int, ground_y: int, scale: float = 1.0, **kwargs):
    """Draws cozy storybook cottage with outlined pitched roof, door & lit window."""
    cx, gy = int(cx), int(ground_y)
    s = max(0.4, float(scale))
    outline = (30, 41, 59)
    ow = max(2, int(2.6 * s))
    bw, bh = int(120 * s), int(86 * s)
    x0, y0 = cx - bw // 2, gy - bh
    draw.rectangle((x0, y0, x0 + bw, gy), fill=(254, 240, 194), outline=outline, width=ow)
    roof = [(x0 - int(14 * s), y0 + 2), (cx, y0 - int(58 * s)), (x0 + bw + int(14 * s), y0 + 2)]
    draw.polygon(roof, fill=(216, 67, 57), outline=outline)
    draw.line(roof + [roof[0]], fill=outline, width=ow)
    # Door & window
    dw, dh = int(28 * s), int(48 * s)
    draw.rectangle((cx - int(36 * s), gy - dh, cx - int(36 * s) + dw, gy), fill=(138, 84, 42), outline=outline, width=ow)
    wx, wy, ws = cx + int(10 * s), y0 + int(22 * s), int(28 * s)
    draw.rectangle((wx, wy, wx + ws, wy + ws), fill=(147, 213, 250), outline=outline, width=ow)
    draw.line((wx + ws // 2, wy, wx + ws // 2, wy + ws), fill=outline, width=max(1, ow - 1))
    draw.line((wx, wy + ws // 2, wx + ws, wy + ws // 2), fill=outline, width=max(1, ow - 1))


def draw_pond(draw, cx: int, ground_y: int, rx: int = 90, ry: int = 24, frame_idx: int = 0, **kwargs):
    """Draws outlined sparkling water pond with subtle animated ripples."""
    cx, gy = int(cx), int(ground_y)
    rx, ry = max(24, int(rx)), max(10, int(ry))
    outline = (30, 41, 59)
    draw.ellipse((cx - rx, gy - ry, cx + rx, gy + ry), fill=(56, 189, 248), outline=outline, width=2)
    draw.ellipse((cx - int(rx * 0.78), gy - int(ry * 0.68), cx + int(rx * 0.78), gy + int(ry * 0.52)), fill=(125, 211, 252))
    rip = 0.25 + 0.20 * abs(math.sin(frame_idx * 0.14))
    draw.arc((cx - int(rx * rip), gy - int(ry * rip * 0.7), cx + int(rx * rip), gy + int(ry * rip * 0.7)),
             start=10, end=170, fill=(255, 255, 255), width=2)


def draw_chibi_character(
    draw, cx: int, ground_y: int, scale: float = 1.0, frame_idx: int = 0,
    action: str = "idle", shirt_color=(255, 142, 43), hair_color=(62, 28, 16),
    pants_color=(36, 78, 152), skin_color=(248, 200, 158), facing_right: bool = True,
    expression: str = "talk", facing_left: bool = None, **kwargs
):
    """Draws cute outlined Chibi cartoon boy/girl character matching storybook animation quality."""
    if facing_left is not None:
        facing_right = not bool(facing_left)
    cx, gy = int(cx), int(ground_y)
    s = max(0.45, float(scale))
    outline = (30, 41, 59)
    ow = max(2, int(2.6 * s))
    dir_m = 1 if facing_right else -1

    bob = int(math.sin(frame_idx * 0.45) * 3 * s) if action in ("walk", "run") else int(math.sin(frame_idx * 0.18) * 1.5 * s)
    step = int(math.sin(frame_idx * 0.5) * 12 * s) if action in ("walk", "run") else 0
    arm_sw = int(math.sin(frame_idx * 0.5) * 14 * s) if action in ("walk", "run") else (int(math.sin(frame_idx * 0.4) * 10 * s) if action == "wave" else 0)

    # Subtle ground shadow
    draw.ellipse((cx - int(28 * s), gy - int(5 * s), cx + int(28 * s), gy + int(6 * s)), fill=(72, 148, 56))

    # Shoes & blue pants legs
    foot_y = gy - int(4 * s)
    leg_top = gy - int(42 * s) + bob
    lw = int(11 * s)
    # Left leg + red shoe
    lx = cx - int(12 * s) - step // 2
    draw.rectangle((lx - lw // 2, leg_top, lx + lw // 2, foot_y - int(4 * s)), fill=pants_color, outline=outline, width=ow)
    draw.ellipse((lx - int(13 * s), foot_y - int(11 * s), lx + int(11 * s), foot_y + int(3 * s)), fill=(220, 53, 53), outline=outline, width=ow)
    # Right leg + red shoe
    rx = cx + int(12 * s) + step // 2
    draw.rectangle((rx - lw // 2, leg_top, rx + lw // 2, foot_y - int(4 * s)), fill=pants_color, outline=outline, width=ow)
    draw.ellipse((rx - int(11 * s), foot_y - int(11 * s), rx + int(13 * s), foot_y + int(3 * s)), fill=(220, 53, 53), outline=outline, width=ow)

    # Shirt torso + sleeves + round hands
    torso_top = gy - int(94 * s) + bob
    torso_bot = leg_top + int(6 * s)
    # Back/side arms
    sh_y = torso_top + int(10 * s)
    for side in (-1, 1):
        ax0 = cx + side * int(20 * s)
        ax1 = cx + side * int(34 * s) + (side * arm_sw // 2)
        ay1 = torso_bot + int(2 * s) - (abs(arm_sw) if (action == "wave" and side == dir_m) else 0)
        if action == "wave" and side == dir_m:
            ay1 = torso_top - int(14 * s) + arm_sw
        draw.line((ax0, sh_y, ax1, ay1), fill=shirt_color, width=max(4, int(11 * s)))
        draw.line((ax0, sh_y, ax1, ay1), fill=outline, width=max(1, ow - 1))
        hr = int(6.5 * s)
        draw.ellipse((ax1 - hr, ay1 - hr, ax1 + hr, ay1 + hr), fill=skin_color, outline=outline, width=ow)

    # Tapered shirt tunic
    t_pts = [
        (cx - int(22 * s), torso_top),
        (cx + int(22 * s), torso_top),
        (cx + int(29 * s), torso_bot),
        (cx - int(29 * s), torso_bot),
    ]
    draw.polygon(t_pts, fill=shirt_color, outline=outline)
    draw.line(t_pts + [t_pts[0]], fill=outline, width=ow)
    # Shirt collar rim
    draw.arc((cx - int(16 * s), torso_top - int(6 * s), cx + int(16 * s), torso_top + int(10 * s)),
             start=0, end=180, fill=_tint(shirt_color, 1.15), width=max(2, ow))

    # Head + Ears
    hr = int(34 * s)
    hy = torso_top - int(28 * s)
    ear_r = int(8 * s)
    draw.ellipse((cx - hr - ear_r // 2, hy - ear_r, cx - hr + ear_r, hy + ear_r), fill=skin_color, outline=outline, width=ow)
    draw.ellipse((cx + hr - ear_r, hy - ear_r, cx + hr + ear_r // 2, hy + ear_r), fill=skin_color, outline=outline, width=ow)
    draw.ellipse((cx - hr, hy - hr, cx + hr, hy + hr), fill=skin_color, outline=outline, width=ow)

    # Spiky Cartoon Hair Cap
    hair_pts = [
        (cx - hr - int(2 * s), hy - int(4 * s)),
        (cx - int(28 * s), hy - int(32 * s)),
        (cx - int(14 * s), hy - int(26 * s)),
        (cx - int(2 * s), hy - int(40 * s)),
        (cx + int(12 * s), hy - int(27 * s)),
        (cx + int(26 * s), hy - int(34 * s)),
        (cx + hr + int(2 * s), hy - int(4 * s)),
        (cx + int(22 * s), hy - int(16 * s)),
        (cx, hy - int(12 * s)),
        (cx - int(22 * s), hy - int(16 * s)),
    ]
    draw.polygon(hair_pts, fill=hair_color, outline=outline)
    draw.line(hair_pts + [hair_pts[0]], fill=outline, width=ow)

    # Big Expressive Cartoon Eyes (white sclera + dark pupil + shine!)
    ey = hy + int(2 * s)
    for eside in (-1, 1):
        ex = cx + eside * int(13 * s) + int(2 * s * dir_m)
        erw, erh = int(8 * s), int(10 * s)
        draw.ellipse((ex - erw, ey - erh, ex + erw, ey + erh), fill=(255, 255, 255), outline=outline, width=max(1, ow - 1))
        pr = int(4.6 * s)
        px = ex + int(1.5 * s * dir_m)
        draw.ellipse((px - pr, ey - pr, px + pr, ey + pr), fill=(20, 24, 34))
        sr = max(1, int(2 * s))
        draw.ellipse((px - pr // 2, ey - pr // 2, px - pr // 2 + sr * 2, ey - pr // 2 + sr * 2), fill=(255, 255, 255))

    # Rosy Blush Cheeks
    for bside in (-1, 1):
        bx = cx + bside * int(20 * s)
        by = hy + int(14 * s)
        brx, bry = int(7 * s), int(4.5 * s)
        draw.ellipse((bx - brx, by - bry, bx + brx, by + bry), fill=(248, 152, 152))

    # Expressive Mouth (animated talk or surprised 'O' or happy smile)
    my = hy + int(18 * s)
    if expression == "talk" and (frame_idx % 8 < 4):
        mr = int(6 * s)
        draw.ellipse((cx - mr, my - mr, cx + mr, my + mr), fill=(158, 42, 42), outline=outline, width=max(1, ow - 1))
    elif expression == "surprised":
        mr = int(6.5 * s)
        draw.ellipse((cx - mr, my - mr, cx + mr, my + mr), fill=(158, 42, 42), outline=outline, width=max(1, ow - 1))
    else:
        sm = int(10 * s)
        draw.arc((cx - sm, my - int(5 * s), cx + sm, my + int(7 * s)), start=15, end=165, fill=outline, width=max(2, ow))


def draw_cartoon_bird(draw, cx: int, gy: int, scale: float = 1.0, frame_idx: int = 0, color=(74, 158, 224), facing_left: bool = True, flying: bool = False, facing_right: bool = None, **kwargs):
    """Draws expressive outlined cartoon bird matching storybook style."""
    if facing_right is not None:
        facing_left = not bool(facing_right)
    cx, gy = int(cx), int(gy)
    s = max(0.45, float(scale))
    outline = (30, 41, 59)
    ow = max(2, int(2.4 * s))
    dir_m = -1 if facing_left else 1
    hop = int(abs(math.sin(frame_idx * 0.35)) * 10 * s) if flying else int(abs(math.sin(frame_idx * 0.25)) * 3 * s)
    by = gy - int(22 * s) - hop

    # Feet
    if not flying:
        for fx in (-6, 6):
            lx = cx + int(fx * s)
            draw.line((lx, by + int(14 * s), lx, gy), fill=(245, 158, 11), width=max(2, int(3 * s)))
            draw.line((lx, gy, lx + dir_m * int(7 * s), gy), fill=(245, 158, 11), width=max(2, int(3 * s)))

    # Tail feathers
    tx = cx - dir_m * int(22 * s)
    t_pts = [(tx, by - int(2 * s)), (tx - dir_m * int(20 * s), by - int(12 * s)), (tx - dir_m * int(14 * s), by + int(8 * s))]
    draw.polygon(t_pts, fill=_tint(color, 0.85), outline=outline)
    draw.line(t_pts + [t_pts[0]], fill=outline, width=ow)

    # Plump oval body + cream belly
    brx, bry = int(26 * s), int(18 * s)
    draw.ellipse((cx - brx, by - bry, cx + brx, by + bry), fill=color, outline=outline, width=ow)
    draw.ellipse((cx - int(16 * s), by, cx + int(16 * s), by + bry - 2), fill=(254, 249, 235))

    # Flap wing
    wy_flap = int(math.sin(frame_idx * 0.65) * 8 * s) if flying else int(math.sin(frame_idx * 0.2) * 2 * s)
    w_pts = [(cx - dir_m * int(4 * s), by - int(4 * s)), (cx - dir_m * int(18 * s), by + int(10 * s) - wy_flap), (cx + dir_m * int(8 * s), by + int(8 * s))]
    draw.polygon(w_pts, fill=_tint(color, 0.80), outline=outline)
    draw.line(w_pts + [w_pts[0]], fill=outline, width=ow)

    # Head + Beak + Eye
    hx = cx + dir_m * int(18 * s)
    hy = by - int(12 * s)
    hr = int(15 * s)
    draw.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=color, outline=outline, width=ow)
    beak_gap = 3 if (frame_idx % 8 < 4) else 1
    b_top = [(hx + dir_m * int(12 * s), hy - int(3 * s)), (hx + dir_m * int(28 * s), hy - int(beak_gap * s)), (hx + dir_m * int(12 * s), hy + int(2 * s))]
    b_bot = [(hx + dir_m * int(12 * s), hy + int(2 * s)), (hx + dir_m * int(25 * s), hy + int((4 + beak_gap) * s)), (hx + dir_m * int(12 * s), hy + int(7 * s))]
    draw.polygon(b_top, fill=(251, 191, 36), outline=outline)
    draw.polygon(b_bot, fill=(245, 158, 11), outline=outline)
    ex = hx + dir_m * int(4 * s)
    ey = hy - int(3 * s)
    er = max(2, int(4 * s))
    draw.ellipse((ex - er, ey - er, ex + er, ey + er), fill=(255, 255, 255), outline=outline, width=1)
    draw.ellipse((ex - er // 2, ey - er // 2, ex + er // 2, ey + er // 2), fill=outline)


def draw_cartoon_animal(draw, cx: int, gy: int, kind: str = "fox", scale: float = 1.0, frame_idx: int = 0, **kwargs):
    """Draws expressive outlined cartoon animal (fox, rabbit, dog/cat) matching storybook look."""
    cx, gy = int(cx), int(gy)
    s = max(0.45, float(scale))
    outline = (30, 41, 59)
    ow = max(2, int(2.4 * s))
    col = (234, 98, 42) if "fox" in kind.lower() else ((178, 140, 108) if "rab" in kind.lower() else (218, 152, 78))
    bob = int(math.sin(frame_idx * 0.35) * 3 * s)
    # Tail
    tail_s = int(math.sin(frame_idx * 0.45) * 6 * s)
    draw.ellipse((cx + int(20 * s), gy - int(46 * s) + tail_s, cx + int(52 * s), gy - int(20 * s) + tail_s), fill=col, outline=outline, width=ow)
    # Legs
    for lx in (-18, 14):
        draw.rectangle((cx + int(lx * s), gy - int(24 * s), cx + int((lx + 9) * s), gy), fill=_tint(col, 0.8), outline=outline, width=ow)
    # Body
    draw.ellipse((cx - int(30 * s), gy - int(46 * s) + bob, cx + int(30 * s), gy - int(14 * s) + bob), fill=col, outline=outline, width=ow)
    # Head + Ears
    hx, hy = cx - int(24 * s), gy - int(54 * s) + bob
    for ex_o in (-10, 6):
        pts_e = [(hx + int(ex_o * s), hy - int(8 * s)), (hx + int((ex_o + 4) * s), hy - int(26 * s)), (hx + int((ex_o + 10) * s), hy - int(8 * s))]
        draw.polygon(pts_e, fill=col, outline=outline)
        draw.line(pts_e + [pts_e[0]], fill=outline, width=ow)
    hr = int(17 * s)
    draw.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=col, outline=outline, width=ow)
    draw.ellipse((hx - int(9 * s), hy - int(4 * s), hx - int(2 * s), hy + int(3 * s)), fill=(255, 255, 255), outline=outline, width=1)
    draw.ellipse((hx - int(7 * s), hy - int(2 * s), hx - int(4 * s), hy + int(1 * s)), fill=outline)
    draw.ellipse((hx - int(20 * s), hy + int(1 * s), hx - int(13 * s), hy + int(7 * s)), fill=outline)


def draw_story_banner(draw, w: int, h: int, text: str, font=None, **kwargs):
    """Draws cream rounded top story caption card matching target 2D storybook screenshot."""
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if not clean:
        return
    if font is None:
        font = load_cartoon_font(max(15, int(h * 0.048)), clean)
    max_w = int(w * 0.56)
    words = clean.split()
    lines, cur = [], []
    for wd in words:
        cand = " ".join(cur + [wd])
        bb = draw.textbbox((0, 0), cand, font=font)
        if (bb[2] - bb[0]) <= max_w or not cur:
            cur.append(wd)
        else:
            lines.append(" ".join(cur))
            cur = [wd]
    if cur:
        lines.append(" ".join(cur))
    lines = lines[:2]

    lh = int((getattr(font, "size", 20)) * 1.28)
    widths = [draw.textbbox((0, 0), ln, font=font)[2] for ln in lines]
    bw = min(int(w * 0.64), max(widths) + int(w * 0.05))
    bh = len(lines) * lh + int(h * 0.032)
    x0 = (w - bw) // 2
    y0 = int(h * 0.04)
    outline = (30, 41, 59)
    draw.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=int(h * 0.032), fill=(255, 252, 238), outline=outline, width=max(2, int(h * 0.005)))
    for li, ln in enumerate(lines):
        bb = draw.textbbox((0, 0), ln, font=font)
        tw = bb[2] - bb[0]
        tx = (w - tw) // 2 - bb[0]
        ty = y0 + int(h * 0.018) + li * lh - bb[1]
        draw.text((tx, ty), ln, font=font, fill=(24, 28, 38))


def draw_comic_sfx(draw, x: int, y: int, text: str, font=None, **kwargs):
    """Draws bold dark comic sound effect with crisp white outline (e.g. 'chee... chee...')."""
    if not text:
        return
    if font is None:
        font = load_cartoon_font(18, text)
    x, y = int(x), int(y)
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            if dx or dy:
                draw.text((x + dx, y + dy), text, font=font, fill=(38, 22, 14))
    draw.text((x, y), text, font=font, fill=(255, 252, 240))


def _build_cartoon_kit_module():
    mod = types.ModuleType("cartoon_kit")
    mod.draw_sky_and_hills = draw_sky_and_hills
    mod.draw_smiling_sun = draw_smiling_sun
    mod.draw_cloud = draw_cloud
    mod.draw_cartoon_tree = draw_cartoon_tree
    mod.draw_cartoon_house = draw_cartoon_house
    mod.draw_pond = draw_pond
    mod.draw_chibi_character = draw_chibi_character
    mod.draw_cartoon_bird = draw_cartoon_bird
    mod.draw_cartoon_animal = draw_cartoon_animal
    mod.draw_story_banner = draw_story_banner
    mod.draw_comic_sfx = draw_comic_sfx
    mod.load_cartoon_font = load_cartoon_font
    return mod


CARTOON_KIT_MODULE = _build_cartoon_kit_module()


class SafeImageDraw:
    def __init__(self, draw_obj):
        self._draw = draw_obj

    def _normalize_box(self, xy):
        if isinstance(xy, (tuple, list)):
            flat = []
            for item in xy:
                if isinstance(item, (tuple, list)):
                    flat.extend(item)
                elif isinstance(item, (int, float)):
                    flat.append(int(item))
                else:
                    try:
                        flat.append(int(item))
                    except Exception:
                        pass
            if len(flat) == 2:
                x, y = flat
                return [(x - 10, y - 10), (x + 10, y + 10)]
            elif len(flat) == 3:
                x, y, r = flat
                return [(x - r, y - r), (x + r, y + r)]
            elif len(flat) >= 4:
                return [(flat[0], flat[1]), (flat[2], flat[3])]
        return xy

    def _normalize_points(self, xy):
        if isinstance(xy, (tuple, list)):
            flat = []
            for item in xy:
                if isinstance(item, (tuple, list)):
                    flat.extend(item)
                elif isinstance(item, (int, float)):
                    flat.append(int(item))
                else:
                    try:
                        flat.append(int(item))
                    except Exception:
                        pass
            if len(flat) >= 4:
                return [(flat[i], flat[i+1]) for i in range(0, len(flat)-1, 2)]
            elif len(flat) == 2:
                x, y = flat
                return [(x, y), (x + 10, y + 10)]
        return xy

    def _extract_target_and_args(self, args):
        if not args:
            return self._draw, []
        first = args[0]
        if hasattr(first, '_draw'):
            return first._draw, list(args[1:])
        elif hasattr(first, 'line') or hasattr(first, 'im'):
            return first, list(args[1:])
        return self._draw, list(args)

    def line(self, *args, **kwargs):
        draw_obj, rem_args = self._extract_target_and_args(args)
        if not rem_args:
            return None
        pts = self._normalize_points(rem_args[0])
        fill = kwargs.get('fill', rem_args[1] if len(rem_args) > 1 else (255, 255, 255))
        width = kwargs.get('width', rem_args[2] if len(rem_args) > 2 and isinstance(rem_args[2], (int, float)) else 1)
        try:
            return draw_obj.line(pts, fill=fill, width=int(width))
        except Exception:
            try:
                return draw_obj.line(pts, fill=(255, 255, 255), width=1)
            except Exception:
                pass

    def draw_line(self, *args, **kwargs):
        return self.line(*args, **kwargs)

    def rectangle(self, *args, **kwargs):
        draw_obj, rem_args = self._extract_target_and_args(args)
        if not rem_args:
            return None
        box = self._normalize_box(rem_args[0])
        fill = kwargs.get('fill', rem_args[1] if len(rem_args) > 1 else None)
        outline = kwargs.get('outline', rem_args[2] if len(rem_args) > 2 else None)
        width = kwargs.get('width', 1)
        try:
            return draw_obj.rectangle(box, fill=fill, outline=outline, width=int(width))
        except Exception:
            try:
                return draw_obj.rectangle(box, fill=(100, 100, 100))
            except Exception:
                pass

    def draw_rectangle(self, *args, **kwargs):
        return self.rectangle(*args, **kwargs)

    def rounded_rectangle(self, *args, **kwargs):
        draw_obj, rem_args = self._extract_target_and_args(args)
        if not rem_args:
            return None
        box = self._normalize_box(rem_args[0])
        radius = int(kwargs.get('radius', 12))
        fill = kwargs.get('fill', rem_args[1] if len(rem_args) > 1 else None)
        outline = kwargs.get('outline', rem_args[2] if len(rem_args) > 2 else None)
        width = int(kwargs.get('width', 2))
        try:
            return draw_obj.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)
        except Exception:
            return self.rectangle(box, fill=fill, outline=outline, width=width)

    def ellipse(self, *args, **kwargs):
        draw_obj, rem_args = self._extract_target_and_args(args)
        if not rem_args:
            return None
        box = self._normalize_box(rem_args[0])
        fill = kwargs.get('fill', rem_args[1] if len(rem_args) > 1 else None)
        outline = kwargs.get('outline', rem_args[2] if len(rem_args) > 2 else None)
        width = kwargs.get('width', 1)
        try:
            return draw_obj.ellipse(box, fill=fill, outline=outline, width=int(width))
        except Exception:
            try:
                return draw_obj.ellipse(box, fill=(200, 200, 200))
            except Exception:
                pass

    def draw_ellipse(self, *args, **kwargs):
        return self.ellipse(*args, **kwargs)

    def polygon(self, *args, **kwargs):
        draw_obj, rem_args = self._extract_target_and_args(args)
        if not rem_args:
            return None
        pts = self._normalize_points(rem_args[0])
        fill = kwargs.get('fill', rem_args[1] if len(rem_args) > 1 else None)
        outline = kwargs.get('outline', rem_args[2] if len(rem_args) > 2 else None)
        try:
            return draw_obj.polygon(pts, fill=fill, outline=outline)
        except Exception:
            try:
                return draw_obj.polygon(pts, fill=(150, 150, 150))
            except Exception:
                pass

    def draw_polygon(self, *args, **kwargs):
        return self.polygon(*args, **kwargs)

    def text(self, *args, **kwargs):
        draw_obj, rem_args = self._extract_target_and_args(args)
        if not rem_args:
            return None
        pts = self._normalize_points(rem_args[0])
        pos = pts[0] if isinstance(pts, (list, tuple)) and len(pts) > 0 else (20, 20)
        text_val = kwargs.get('text', rem_args[1] if len(rem_args) > 1 else "")
        fill = kwargs.get('fill', rem_args[2] if len(rem_args) > 2 else (255, 255, 255))
        font = kwargs.get('font')
        try:
            if font:
                return draw_obj.text(pos, str(text_val), fill=fill, font=font)
            return draw_obj.text(pos, str(text_val), fill=fill)
        except Exception:
            try:
                return draw_obj.text((20, 20), str(text_val), fill=(255, 255, 255))
            except Exception:
                pass

    def draw_text(self, *args, **kwargs):
        return self.text(*args, **kwargs)

    def arc(self, *args, **kwargs):
        draw_obj, rem_args = self._extract_target_and_args(args)
        if not rem_args:
            return None
        box = self._normalize_box(rem_args[0])
        start = kwargs.get('start', rem_args[1] if len(rem_args) > 1 else 0)
        end = kwargs.get('end', rem_args[2] if len(rem_args) > 2 else 360)
        fill = kwargs.get('fill', rem_args[3] if len(rem_args) > 3 else (255, 255, 255))
        width = int(kwargs.get('width', 2))
        try:
            return draw_obj.arc(box, int(start), int(end), fill=fill, width=width)
        except Exception:
            pass

    def draw_arc(self, *args, **kwargs):
        return self.arc(*args, **kwargs)

    def chord(self, *args, **kwargs):
        draw_obj, rem_args = self._extract_target_and_args(args)
        if not rem_args:
            return None
        box = self._normalize_box(rem_args[0])
        start = kwargs.get('start', rem_args[1] if len(rem_args) > 1 else 0)
        end = kwargs.get('end', rem_args[2] if len(rem_args) > 2 else 360)
        fill = kwargs.get('fill', rem_args[3] if len(rem_args) > 3 else (255, 255, 255))
        try:
            return draw_obj.chord(box, int(start), int(end), fill=fill)
        except Exception:
            pass

    def draw_chord(self, *args, **kwargs):
        return self.chord(*args, **kwargs)

    def pieslice(self, *args, **kwargs):
        draw_obj, rem_args = self._extract_target_and_args(args)
        if not rem_args:
            return None
        box = self._normalize_box(rem_args[0])
        start = kwargs.get('start', rem_args[1] if len(rem_args) > 1 else 0)
        end = kwargs.get('end', rem_args[2] if len(rem_args) > 2 else 360)
        fill = kwargs.get('fill', rem_args[3] if len(rem_args) > 3 else (255, 255, 255))
        try:
            return draw_obj.pieslice(box, int(start), int(end), fill=fill)
        except Exception:
            pass

    def draw_pieslice(self, *args, **kwargs):
        return self.pieslice(*args, **kwargs)

    def __getattr__(self, name):
        return getattr(self._draw, name)


class SafeImageDrawModule:
    def __init__(self, original_mod):
        self._mod = original_mod

    def Draw(self, im, mode=None):
        raw_draw = self._mod.Draw(im, mode=mode)
        return SafeImageDraw(raw_draw)

    def _delegate_draw_call(self, method_name, args, kwargs):
        if args and (hasattr(args[0], '_draw') or hasattr(args[0], 'im') or hasattr(args[0], 'line')):
            d = args[0]
            if isinstance(d, SafeImageDraw):
                return getattr(d, method_name)(*args[1:], **kwargs)
            else:
                return getattr(SafeImageDraw(d), method_name)(*args[1:], **kwargs)
        return None

    def line(self, *args, **kwargs): return self._delegate_draw_call("line", args, kwargs)
    def draw_line(self, *args, **kwargs): return self.line(*args, **kwargs)
    def rectangle(self, *args, **kwargs): return self._delegate_draw_call("rectangle", args, kwargs)
    def draw_rectangle(self, *args, **kwargs): return self.rectangle(*args, **kwargs)
    def rounded_rectangle(self, *args, **kwargs): return self._delegate_draw_call("rounded_rectangle", args, kwargs)
    def ellipse(self, *args, **kwargs): return self._delegate_draw_call("ellipse", args, kwargs)
    def draw_ellipse(self, *args, **kwargs): return self.ellipse(*args, **kwargs)
    def polygon(self, *args, **kwargs): return self._delegate_draw_call("polygon", args, kwargs)
    def draw_polygon(self, *args, **kwargs): return self.polygon(*args, **kwargs)
    def text(self, *args, **kwargs): return self._delegate_draw_call("text", args, kwargs)
    def draw_text(self, *args, **kwargs): return self.text(*args, **kwargs)
    def arc(self, *args, **kwargs): return self._delegate_draw_call("arc", args, kwargs)
    def draw_arc(self, *args, **kwargs): return self.arc(*args, **kwargs)
    def chord(self, *args, **kwargs): return self._delegate_draw_call("chord", args, kwargs)
    def draw_chord(self, *args, **kwargs): return self.chord(*args, **kwargs)
    def pieslice(self, *args, **kwargs): return self._delegate_draw_call("pieslice", args, kwargs)
    def draw_pieslice(self, *args, **kwargs): return self.pieslice(*args, **kwargs)
    def __getattr__(self, name): return getattr(self._mod, name)


class SafeMathModule:
    """Wraps stdlib math with common JS/GLSL helpers (min, max, clamp, lerp) often hallucinated by LLMs."""
    def __init__(self, mod):
        self._mod = mod

    @staticmethod
    def min(*args): return min(*args)
    @staticmethod
    def max(*args): return max(*args)
    @staticmethod
    def abs(x): return abs(x)
    @staticmethod
    def round(x, ndigits=None): return round(x) if ndigits is None else round(x, ndigits)
    @staticmethod
    def clamp(x, lo, hi): return max(lo, min(hi, x))
    @staticmethod
    def lerp(a, b, t): return a + (b - a) * t
    @staticmethod
    def sign(x): return 1 if x > 0 else (-1 if x < 0 else 0)
    def __getattr__(self, name): return getattr(self._mod, name)


def _verify_mp4_playable(mp4_path: str) -> bool:
    if not mp4_path or not os.path.exists(mp4_path) or os.path.getsize(mp4_path) < 1000:
        return False
    try:
        cmd = [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=codec_type,nb_frames", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", os.path.abspath(mp4_path),
        ]
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=15).decode(errors="ignore").strip().splitlines()
        return bool(out) and any("video" in line for line in out)
    except Exception:
        return os.path.getsize(mp4_path) > 5000


def _resolve_cartoon_size(target_size: tuple) -> tuple:
    """Sharp 960x540 (or 540x960) vector cartoon resolution with tiny <25MB streaming footprint."""
    if target_size and len(target_size) == 2 and target_size[1] > target_size[0]:
        return (540, 960)
    return (960, 540)


def generate_gemini_cartoon_animation(user_prompt: str, output_mp4: str, duration: float = 5.0, target_size: tuple = (960, 540), fps: int = 15) -> str:
    """
    Generates a detailed, outlined 2D Storybook Cartoon Animation MP4 using Gemini AI + `cartoon_kit`.
    Exclusive ONLY to Ultra Cartoon Mode.
    """
    api_keys = []
    for env_k in (os.getenv("GEMINI_API_KEY"), os.getenv("GOOGLE_API_KEY"), os.getenv("AI_API_KEY")):
        if env_k and env_k.strip() and env_k.strip() not in api_keys:
            api_keys.append(env_k.strip())
    if not api_keys:
        print("⚠️ GEMINI_API_KEY not set. Using rich local 2D Storybook Cartoon Renderer...")
        return create_pro_cartoon_canvas_mp4(user_prompt, output_mp4, duration, target_size, fps)

    w, h = _resolve_cartoon_size(target_size)
    total_frames = max(15, int(duration * fps))
    aspect_desc = "Vertical Shorts (9:16 aspect ratio)" if h > w else "Horizontal Video (16:9 aspect ratio)"

    system_instruction = f"""
    You are an expert 2D Storybook Cartoon Director & Python Animator.
    Write a COMPLETE, ERROR-FREE Python script that renders a rich, expressive, vibrant 2D Cartoon Animation MP4 from the Hinglish/Hindi prompt below.

    VISUAL QUALITY STANDARD (MANDATORY — STRICTLY NO BARE STICK FIGURES!):
    - Every character, tree, house, animal, bird, sun, and text banner MUST look like a high-detail 2D Kids Storybook / Panchatantra Vector Cartoon:
      * Smooth sky gradient + two-layer curved green hills + scattered grass tufts
      * Smiling sun with radiating beams + soft drifting clouds
      * Outlined chibi characters (spiky hair, big white/black expressive eyes, rosy cheeks, colorful shirt, blue pants, shoes — NEVER stick-line bodies!)
      * Context props (lush outlined trees with apples/leaves, cozy cottage, sparkling pond, forest animals, cute birds, rain, water pot) matching each scene
      * Top-center cream rounded story caption box (`#FFFDF0` with `#1E293B` outline) displaying each scene's short caption cleanly inside margins + comic SFX bubbles!

    PRE-LOADED `cartoon_kit` STUDIO HELPERS (Already available globally & via `import cartoon_kit`):
    - `cartoon_kit.draw_sky_and_hills(img, frame_idx, is_night=False, ground_ratio=0.72)`
    - `cartoon_kit.draw_smiling_sun(draw, x, y, r=36, frame_idx=0, is_night=False)`
    - `cartoon_kit.draw_cloud(draw, x, y, scale=1.0)`
    - `cartoon_kit.draw_cartoon_tree(draw, x, ground_y, scale=1.0, fruits=None)` (pass `fruits="apple"` for apple trees!)
    - `cartoon_kit.draw_cartoon_house(draw, x, ground_y, scale=1.0)`
    - `cartoon_kit.draw_pond(draw, x, ground_y, rx=90, ry=24, frame_idx=0)`
    - `cartoon_kit.draw_chibi_character(draw, cx, ground_y, scale=1.0, frame_idx=0, action="idle", shirt_color=(255,142,43), facing_right=True, expression="talk")` (actions: "idle","walk","run","wave"; expressions: "talk","smile","surprised")
    - `cartoon_kit.draw_cartoon_bird(draw, cx, gy, scale=1.0, frame_idx=0, color=(74,158,224), facing_left=True, flying=False)`
    - `cartoon_kit.draw_cartoon_animal(draw, cx, gy, kind="fox", scale=1.0, frame_idx=0)` (kinds: "fox", "rabbit", "dog")
    - `cartoon_kit.draw_story_banner(draw, w, h, text)`
    - `cartoon_kit.draw_comic_sfx(draw, x, y, text)`

    STRICT TECHNICAL RULES:
    1. Output ONLY raw runnable Python code (NO markdown ```python fences, NO explanations).
    2. Use exact imports:
       from PIL import Image, ImageDraw
       import cartoon_kit, math, imageio, gc, numpy as np
    3. Use exact resolution {w}x{h} ({aspect_desc}) and EXACTLY {total_frames} frames matching the frame ranges in the story prompt.
    4. Combine `cartoon_kit` helpers with your own custom detailed PIL props (`matka`, falling apples, rain streaks, stars, bridges, sparkles, waving birds, character walk paths) for every scene — detailed rich scripts (150-350 lines) are encouraged!
    5. Pass integer coordinates (`int(...)`) to PIL draw functions. All text captions MUST stay safely within 80% width and NEVER clip off screen edges.
    6. ZERO-RAM STREAMING RULE: Open `writer = imageio.get_writer('{output_mp4}', fps={fps}, macro_block_size=1)` FIRST, render and append one frame at a time inside `for frame_idx in range({total_frames}):`, `del img, draw`, and `if frame_idx % 15 == 0: gc.collect()`, then `writer.close()`.
    7. Put everything in top-level global scope (no `if __name__ == "__main__":` guard needed).

    Story Scenes & Prompt:
    "{user_prompt}"
    """

    print(f"🎬 [Gemini Cartoon Engine] Generating Rich 2D Storybook Cartoon Code ({w}x{h}, {total_frames} frames)...")

    generated_code = ""
    max_retries = 3
    models_to_try = [
        'gemini-3-flash-preview',
        'gemini-flash-latest',
        'gemini-2.5-pro',
        'gemini-pro-latest',
        'gemini-3.1-pro-preview',
    ]
    for attempt in range(max_retries):
        print(f"   🤖 Calling Gemini API (attempt {attempt+1}/{max_retries}, read timeout=300s)...")
        used_model = None
        saw_rate_limit = False
        retry_wait_sec = 8
        for cur_key in api_keys:
            for m_name in models_to_try:
                try:
                    import requests
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{m_name}:generateContent?key={cur_key}"
                    payload = {"contents": [{"parts": [{"text": system_instruction}]}]}
                    r_rest = requests.post(url, json=payload, timeout=(20.0, 300.0))
                    if r_rest.status_code == 200:
                        r_data = r_rest.json()
                        candidates = r_data.get("candidates", [])
                        if candidates and "content" in candidates[0]:
                            parts = candidates[0]["content"].get("parts", [])
                            if parts:
                                generated_code = parts[0].get("text", "")
                                if generated_code:
                                    used_model = m_name
                                    break
                    elif r_rest.status_code == 429:
                        saw_rate_limit = True
                        ra = r_rest.headers.get("Retry-After")
                        if ra and str(ra).isdigit():
                            retry_wait_sec = max(retry_wait_sec, min(30, int(ra)))
                        print(f"      ⚠️ Model {m_name} rate-limited (HTTP 429) - trying next model...")
                    else:
                        print(f"      ⚠️ Model {m_name} failed (HTTP {r_rest.status_code}) - skipping...")
                except Exception as e:
                    print(f"      ⚠️ Model {m_name} exception: {e} - skipping...")
            if generated_code:
                break

        if generated_code:
            print(f"   ✅ Gemini API returned rich cartoon code ({len(generated_code)} chars) via {used_model}")
            break
        else:
            sleep_sec = retry_wait_sec if saw_rate_limit else 3
            print(f"⚠️ All Gemini models failed on attempt {attempt+1}. Sleeping {sleep_sec}s...")
            time.sleep(sleep_sec)

    if not generated_code:
        print("⚠️ Gemini API unavailable. Rendering Rich Local 2D Storybook Cartoon...")
        return create_pro_cartoon_canvas_mp4(user_prompt, output_mp4, duration, target_size, fps)

    clean_code = re.sub(r"^```python\n?", "", generated_code, flags=re.MULTILINE)
    clean_code = re.sub(r"^```\n?", "", clean_code, flags=re.MULTILINE).strip()

    import random, sys, colorsys, copy, builtins
    safe_math = SafeMathModule(math)

    def _safe_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "math":
            return safe_math
        if name == "PIL.ImageDraw":
            return SafeImageDrawModule(ImageDraw)
        if name == "cartoon_kit":
            return CARTOON_KIT_MODULE
        return builtins.__import__(name, globals, locals, fromlist, level)

    exec_builtins = dict(vars(builtins))
    exec_builtins["__import__"] = _safe_import

    exec_globals = {
        "__builtins__": exec_builtins,
        "Image": Image,
        "ImageDraw": SafeImageDrawModule(ImageDraw),
        "ImageFont": ImageFont,
        "cartoon_kit": CARTOON_KIT_MODULE,
        "math": safe_math,
        "clamp": safe_math.clamp,
        "lerp": safe_math.lerp,
        "random": random,
        "sys": sys,
        "time": time,
        "re": re,
        "colorsys": colorsys,
        "copy": copy,
        "imageio": imageio,
        "np": np,
        "os": os,
    }

    try:
        print("   ⚙️ Executing Gemini generated Storybook Cartoon script...")
        exec(clean_code, exec_globals)
        if _verify_mp4_playable(output_mp4):
            print(f"🎉 [Gemini Cartoon Engine] Successfully rendered Rich AI Cartoon MP4: {output_mp4}")
            return output_mp4
        print("⚠️ Output MP4 invalid. Falling back to Rich Local 2D Storybook Cartoon...")
        return create_pro_cartoon_canvas_mp4(user_prompt, output_mp4, duration, target_size, fps)
    except Exception as exec_err:
        import traceback
        print(f"❌ [Gemini Cartoon Engine] Execution Error: {exec_err}")
        traceback.print_exc()
        return create_pro_cartoon_canvas_mp4(user_prompt, output_mp4, duration, target_size, fps)


def render_pil_frames_to_mp4(frames: list, output_mp4: str, w: int, h: int, fps: int = 15) -> bool:
    try:
        cmd = [
            "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
            "-c:v", "libx264", "-threads", "1", "-pix_fmt", "yuv420p", output_mp4
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for img in frames:
            proc.stdin.write(img.convert("RGB").tobytes())
        proc.stdin.close()
        proc.wait()
        return os.path.exists(output_mp4) and os.path.getsize(output_mp4) > 1000
    except Exception as e_pipe:
        print(f"⚠️ FFmpeg rawvideo pipe error: {e_pipe}")
        return False


def _parse_scenes_from_prompt(user_prompt: str, total_frames: int) -> list:
    """Extracts per-scene frame spans and dialogue text from structured story prompts."""
    pat = re.compile(r"Scene\s+\d+\s*\(Frames\s*(\d+)\s*to\s*(\d+)[^)]*\)\s*:\s*(?:Dialogue\s*&\s*Action:\s*)?'?([^'\n]+)'?", re.IGNORECASE)
    parsed = []
    for m in pat.finditer(user_prompt or ""):
        f0, f1, txt = int(m.group(1)), int(m.group(2)), m.group(3).strip()
        parsed.append((f0, max(f0 + 1, f1), txt))
    if not parsed:
        # Split sentences cleanly across total_frames
        sents = [s.strip() for s in re.split(r"[.\n!?]+", user_prompt or "") if s.strip()]
        if not sents:
            sents = ["Ek sundar si kahani shuru hoti hai!"]
        step = max(1, total_frames // len(sents))
        for i, s in enumerate(sents):
            parsed.append((i * step, total_frames if i == len(sents) - 1 else (i + 1) * step, s))
    return parsed


def create_pro_cartoon_canvas_mp4(user_prompt: str, output_mp4: str, duration: float = 5.0, target_size: tuple = (960, 540), fps: int = 15) -> str:
    """
    Rich Local 2D Storybook Cartoon Renderer (Zero Stick Figures):
    Draws gradient sky, dual rolling hills, grass tufts, smiling outlined sun, fluffy drifting clouds,
    lush outlined trees/cottage/pond, outlined chibi characters + bird/animal companions, and cream rounded caption box.
    """
    w, h = _resolve_cartoon_size(target_size)
    total_frames = max(15, int(duration * fps))
    scenes = _parse_scenes_from_prompt(user_prompt, total_frames)
    sc_scale = min(w / 960.0, h / 540.0) if w >= h else min(w / 540.0, h / 540.0)

    writer = None
    try:
        writer = imageio.get_writer(
            output_mp4, fps=fps, macro_block_size=1, pixelformat="yuv420p",
            ffmpeg_params=["-movflags", "+faststart", "-g", str(max(1, int(fps)))],
        )
    except Exception:
        try:
            writer = imageio.get_writer(output_mp4, fps=fps, macro_block_size=1)
        except Exception:
            writer = None

    written_frames = 0
    frames_fallback = [] if writer is None else None
    font_cache = {}

    for frame_idx in range(total_frames):
        cur_text = scenes[-1][2]
        cur_idx = len(scenes) - 1
        cur_span = (0, total_frames)
        for s_i, (f0, f1, stxt) in enumerate(scenes):
            if f0 <= frame_idx < f1:
                cur_text = stxt
                cur_idx = s_i
                cur_span = (f0, f1)
                break

        tl = cur_text.lower()
        is_night = any(k in tl for k in ["night", "raat", "moon", "chand", "star", "space", "dark", "andhera"])
        has_bird = any(k in tl for k in ["bird", "chidiya", "crow", "kauwa", "panchhi", "sparrow", "flying", "ud", "pyaas"])
        has_pond = any(k in tl for k in ["pond", "paani", "pani", "water", "river", "nadi", "talab", "pyaas", "jheel"])
        has_house = any(k in tl for k in ["house", "ghar", "home", "village", "gaon", "cottage"])
        has_apple = any(k in tl for k in ["apple", "seb", "fruit", "fal", "jahrile", "poison"])
        has_animal = any(k in tl for k in ["fox", "lomdi", "dog", "kutta", "rabbit", "khargosh", "cat", "sher", "animal"])

        img = Image.new("RGB", (w, h), (116, 194, 238))
        draw_sky_and_hills(img, frame_idx, is_night=is_night, ground_ratio=0.72)
        draw = ImageDraw.Draw(img)

        gy = int(h * 0.74)
        # Smiling Sun top-right + Fluffy Drifting Clouds
        draw_smiling_sun(draw, int(w * 0.89), int(h * 0.17), r=int(36 * sc_scale), frame_idx=frame_idx, is_night=is_night)
        c1_x = int(((w * 0.22) + frame_idx * 0.8) % (w + 160)) - 80
        c2_x = int(((w * 0.74) + frame_idx * 0.5) % (w + 160)) - 80
        draw_cloud(draw, c1_x, int(h * 0.16), scale=0.95 * sc_scale)
        draw_cloud(draw, c2_x, int(h * 0.24), scale=0.82 * sc_scale)

        # Left scenic prop (Tree w/ optional apples or House; show both cleanly if both mentioned)
        if has_house and not has_apple and cur_idx % 2 == 1:
            draw_cartoon_house(draw, int(w * 0.15), gy, scale=1.12 * sc_scale)
        else:
            draw_cartoon_tree(draw, int(w * 0.14), gy, scale=1.22 * sc_scale, fruits=("apple" if has_apple else None))
            if has_house:
                draw_cartoon_house(draw, int(w * 0.87), gy, scale=0.95 * sc_scale)

        # Pond right-foreground if water/thirsty scene
        if has_pond:
            draw_pond(draw, int(w * 0.80), gy + int(22 * sc_scale), rx=int(88 * sc_scale), ry=int(22 * sc_scale), frame_idx=frame_idx)

        # Local progress within current scene for natural character walk-in & motion
        loc_den = max(1, cur_span[1] - cur_span[0])
        loc_p = min(1.0, max(0.0, (frame_idx - cur_span[0]) / float(loc_den)))
        walk_action = "walk" if (loc_p < 0.45 and cur_idx % 2 == 0) else ("wave" if loc_p > 0.75 else "idle")
        char1_x = int(w * (0.28 + 0.10 * loc_p)) if walk_action == "walk" else int(w * 0.36)
        draw_chibi_character(
            draw, char1_x, gy + int(10 * sc_scale),
            scale=1.15 * sc_scale, frame_idx=frame_idx, action=walk_action,
            shirt_color=(255, 142, 43) if cur_idx % 2 == 0 else (59, 130, 246),
            facing_right=True, expression=("surprised" if has_bird else "talk"),
        )

        # Companion (Bird, Animal, or Friend Chibi Character placed cleanly beside pond)
        comp_x = int(w * (0.60 if has_pond else 0.68))
        if has_bird:
            draw_cartoon_bird(draw, comp_x + int(w * 0.06), gy + int(6 * sc_scale), scale=1.25 * sc_scale, frame_idx=frame_idx, flying=(loc_p > 0.70))
            if frame_idx % 12 < 6:
                sfx_f = font_cache.setdefault("sfx", load_cartoon_font(max(14, int(h * 0.044))))
                draw_comic_sfx(draw, int(w * 0.43), gy - int(62 * sc_scale), "chee... chee...", font=sfx_f)
        elif has_animal:
            kind = "rabbit" if "rab" in tl or "khargosh" in tl else ("fox" if "fox" in tl or "lomdi" in tl else "dog")
            draw_cartoon_animal(draw, comp_x, gy + int(10 * sc_scale), kind=kind, scale=1.18 * sc_scale, frame_idx=frame_idx)
        else:
            draw_chibi_character(
                draw, comp_x, gy + int(10 * sc_scale),
                scale=1.10 * sc_scale, frame_idx=frame_idx + 4, action="idle",
                shirt_color=(16, 185, 129), hair_color=(30, 27, 24), pants_color=(51, 65, 85),
                facing_right=False, expression="smile",
            )

        # Top Cream Rounded Story Caption Box
        short_cap = cur_text[:72] + ("..." if len(cur_text) > 72 else "")
        f_key = "dev" if re.search(r"[\u0900-\u097F]", short_cap) else "lat"
        cap_font = font_cache.setdefault(f_key, load_cartoon_font(max(15, int(h * 0.046)), short_cap))
        draw_story_banner(draw, w, h, short_cap, font=cap_font)

        if writer:
            try:
                writer.append_data(np.array(img))
                written_frames += 1
            except Exception as e_app:
                print(f"⚠️ [Local 2D Cartoon Engine] Frame append failed at {frame_idx}: {e_app}")
                try:
                    writer.close()
                except Exception:
                    pass
                writer = None
                frames_fallback = [img]
                continue
            del img, draw
            if frame_idx % 15 == 0:
                gc.collect()
        else:
            frames_fallback.append(img)

    if writer:
        try:
            writer.close()
        except Exception:
            pass
        gc.collect()

    if written_frames >= max(5, int(total_frames * 0.8)) and _verify_mp4_playable(output_mp4):
        print(f"🎨 [Local 2D Storybook Cartoon] Rendered ({written_frames}/{total_frames} frames @ {w}x{h}): {output_mp4}")
        return output_mp4

    if frames_fallback and render_pil_frames_to_mp4(frames_fallback, output_mp4, w, h, fps):
        return output_mp4

    return output_mp4
