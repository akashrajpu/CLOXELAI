"""
Generate high-detail procedural botanical leaf sprigs (RGBA alpha cutouts),
animal fur/hide coats, and bronze patina PBR textures via Pillow + NumPy.
"""
import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TEX_DIR = "/Users/mrakash/Desktop/CATELL/blender_asset_vault/textures"
os.makedirs(TEX_DIR, exist_ok=True)


def _draw_single_leaf(draw, cx, cy, length, width, angle, col_base, col_tip, col_vein, heart=False):
    ca, sa = math.cos(angle), math.sin(angle)
    n_pts = 28
    left_pts, right_pts = [], []
    for i in range(n_pts + 1):
        t = i / n_pts  # 0=base, 1=tip
        if heart:
            # Heart/Peepal ovate with pronounced drip tip
            w = math.sin(t * math.pi) * (1.25 - 0.55 * t) * width
            if t < 0.25:
                w = math.sin(t / 0.25 * math.pi * 0.5) * width * 1.05
            if t > 0.78:
                w *= max(0.03, (1.0 - t) / 0.22) * 0.45
        else:
            # Serrated ovate botanical leaf
            serr = 1.0 + 0.08 * math.sin(t * 26.0) * math.sin(t * math.pi)
            w = (math.sin(t * math.pi) ** 0.78) * width * serr
        along = t * length
        lx = cx + ca * along - sa * w
        ly = cy + sa * along + ca * w
        rx = cx + ca * along + sa * w
        ry = cy + sa * along - ca * w
        left_pts.append((lx, ly))
        right_pts.append((rx, ry))

    poly = left_pts + list(reversed(right_pts))
    draw.polygon(poly, fill=(*col_base, 255))

    # Lighter sunlit inner highlight & central midrib vein + lateral veins
    tip_x = cx + ca * length * 0.96
    tip_y = cy + sa * length * 0.96
    draw.line([(cx, cy), (tip_x, tip_y)], fill=(*col_vein, 255), width=max(2, int(width * 0.09)))
    for vi in range(2, 8):
        vt = vi / 9.0
        vx = cx + ca * length * vt
        vy = cy + sa * length * vt
        vw = width * math.sin(vt * math.pi) * 0.72
        for sgn in (-1, 1):
            va = angle + sgn * 0.78
            ex = vx + math.cos(va) * (vw * 0.56)
            ey = vy + math.sin(va) * (vw * 0.56)
            draw.line([(vx, vy), (ex, ey)], fill=(*col_vein, 190), width=1)


def make_leaf_cluster_tex(filename, heart=False, base_col=(36, 98, 28), tip_col=(72, 148, 44)):
    img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    rng = random.Random(42 if not heart else 88)

    # Central woody twig stem
    dr.line([(256, 498), (256, 260), (242, 120)], fill=(78, 54, 34, 255), width=8)
    dr.line([(256, 360), (155, 250)], fill=(78, 54, 34, 255), width=5)
    dr.line([(256, 330), (358, 225)], fill=(78, 54, 34, 255), width=5)
    dr.line([(250, 230), (175, 130)], fill=(78, 54, 34, 255), width=4)
    dr.line([(250, 210), (335, 125)], fill=(78, 54, 34, 255), width=4)

    leaves = [
        (256, 420, 125, 42, -2.35), (256, 415, 125, 42, -0.78),
        (256, 355, 135, 45, -2.55), (256, 350, 135, 45, -0.58),
        (195, 285, 120, 40, -2.75), (318, 270, 120, 40, -0.40),
        (254, 270, 130, 44, -2.10), (254, 265, 130, 44, -1.05),
        (170, 230, 118, 40, -2.65), (345, 215, 118, 40, -0.48),
        (246, 200, 122, 42, -1.95), (246, 195, 122, 42, -1.18),
        (195, 145, 110, 38, -2.20), (315, 140, 110, 38, -0.92),
        (242, 135, 128, 42, -1.58),
    ]
    for lx, ly, llen, lw, ang in leaves:
        jitter = rng.randint(-12, 16)
        cb = (max(10, base_col[0] + jitter), max(20, base_col[1] + jitter), max(10, base_col[2] + jitter // 2))
        cv = (min(255, tip_col[0] + 22), min(255, tip_col[1] + 28), min(255, tip_col[2] + 14))
        _draw_single_leaf(dr, lx, ly, llen, lw, ang + rng.uniform(-0.1, 0.1), cb, tip_col, cv, heart=heart)

    # Subtle micro-noise on RGB while keeping crisp alpha
    arr = np.array(img)
    noise = np.random.default_rng(7).integers(-10, 11, size=(512, 512, 3), dtype=np.int16)
    mask = arr[:, :, 3] > 20
    rgb = arr[:, :, :3].astype(np.int16)
    rgb[mask] = np.clip(rgb[mask] + noise[mask], 0, 255)
    arr[:, :, :3] = rgb.astype(np.uint8)
    Image.fromarray(arr, "RGBA").save(os.path.join(TEX_DIR, filename))


def make_palm_frond_tex(filename="leaf_palm_frond.png"):
    img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    # Central rachis spine
    dr.line([(256, 505), (256, 18)], fill=(96, 122, 42, 255), width=8)
    for yi in range(480, 32, -14):
        t = (500 - yi) / 480.0
        span = math.sin(t * math.pi * 0.92 + 0.12) * 235 + 22
        droop = 32 * (t ** 1.1)
        for sgn in (-1, 1):
            pts = [
                (256, yi),
                (256 + sgn * span * 0.55, yi - 18 + droop * 0.2),
                (256 + sgn * span, yi - 6 + droop),
                (256 + sgn * span * 0.52, yi - 8 + droop * 0.2),
            ]
            c_leaf = (42 + int(22 * t), 118 + int(32 * t), 28)
            dr.polygon(pts, fill=(*c_leaf, 255))
    img.save(os.path.join(TEX_DIR, filename))


def make_pine_needle_tex(filename="leaf_pine_needle.png"):
    img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    rng = random.Random(303)
    dr.line([(256, 500), (256, 80)], fill=(74, 48, 28, 255), width=7)
    for _ in range(260):
        by = rng.randint(90, 470)
        bx = 256 + rng.randint(-55, 55) * (1.0 - (480 - by) / 520.0)
        ang = rng.uniform(-math.pi + 0.2, -0.2)
        nlen = rng.uniform(55, 115)
        ex = bx + math.cos(ang) * nlen
        ey = by + math.sin(ang) * nlen
        col = (24 + rng.randint(0, 20), 76 + rng.randint(0, 38), 32 + rng.randint(0, 16), 255)
        dr.line([(bx, by), (ex, ey)], fill=col, width=3)
    img.save(os.path.join(TEX_DIR, filename))


def make_banana_leaf_tex(filename="leaf_banana.png"):
    img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    pts_l, pts_r = [], []
    for i in range(40):
        t = i / 39.0
        y = 500 - t * 470
        w = math.sin(t * math.pi) ** 0.65 * 145
        # Natural leaf margin splits
        if i in (12, 23, 30):
            w *= 0.35
        pts_l.append((256 - w, y))
        pts_r.append((256 + w, y))
    dr.polygon(pts_l + list(reversed(pts_r)), fill=(58, 138, 36, 255))
    dr.line([(256, 502), (256, 30)], fill=(116, 168, 62, 255), width=9)
    for y in range(70, 460, 24):
        dr.line([(256, y), (140, y - 16)], fill=(78, 152, 46, 180), width=2)
        dr.line([(256, y), (372, y - 16)], fill=(78, 152, 46, 180), width=2)
    img.save(os.path.join(TEX_DIR, filename))


def make_fur_textures():
    rng = np.random.default_rng(77)
    # 1. Realistic Zebu Cow spotted/shaded cream-white hide with fine fur strokes
    yy, xx = np.mgrid[0:512, 0:512]
    cow = np.zeros((512, 512, 3), dtype=np.float32)
    cow[:, :] = [212, 204, 190]
    # Add organic brown-tan patches (Sahiwal/Gir/Desi cow look)
    for cx, cy, rx, ry in [(130, 180, 95, 70), (370, 290, 110, 80), (240, 410, 75, 55), (410, 110, 65, 60)]:
        d = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        w = np.clip(1.3 - d, 0.0, 1.0) ** 1.4
        for c, tc in enumerate([136, 76, 44]):
            cow[:, :, c] = cow[:, :, c] * (1 - w * 0.85) + tc * (w * 0.85)
    # Fine horizontal fur grain
    fur = rng.normal(0, 8.0, size=(512, 512, 1))
    cow = np.clip(cow + fur, 0, 255).astype(np.uint8)
    Image.fromarray(cow, "RGB").filter(ImageFilter.GaussianBlur(0.5)).save(os.path.join(TEX_DIR, "fur_cow_desi.png"))

    # 2. Realistic Royal Bengal Tiger striped fur
    tig = np.zeros((512, 512, 3), dtype=np.float32)
    tig[:, :] = [218, 108, 22]
    # Pale cream underside near top/bottom UV wrap
    belly = np.clip((np.abs(yy - 256) - 160) / 80.0, 0.0, 1.0)
    for c, bc in enumerate([238, 226, 204]):
        tig[:, :, c] = tig[:, :, c] * (1 - belly) + bc * belly
    # Jagged vertical stripes
    phase = xx * 0.14 + np.sin(yy * 0.07) * 1.4 + np.sin(yy * 0.19) * 0.6
    stripe = np.clip((np.sin(phase) - 0.35) * 4.5, 0.0, 1.0) * (1.0 - belly * 0.75)
    for c, sc in enumerate([24, 18, 14]):
        tig[:, :, c] = tig[:, :, c] * (1 - stripe) + sc * stripe
    tig = np.clip(tig + rng.normal(0, 9.0, size=(512, 512, 1)), 0, 255).astype(np.uint8)
    Image.fromarray(tig, "RGB").save(os.path.join(TEX_DIR, "fur_tiger.png"))

    # 3. Aged Oxidized Statue Bronze + Verdigris Patina
    brz = np.zeros((512, 512, 3), dtype=np.float32)
    brz[:, :] = [110, 78, 44]
    ox = (np.sin(xx * 0.04) * np.cos(yy * 0.04) + np.sin((xx + yy) * 0.025)) * 0.5 + 0.5
    ox = np.clip((ox - 0.45) * 1.8, 0.0, 1.0)
    for c, vc in enumerate([58, 128, 96]):
        brz[:, :, c] = brz[:, :, c] * (1 - ox * 0.55) + vc * (ox * 0.55)
    brz = np.clip(brz + rng.normal(0, 10.0, size=(512, 512, 1)), 0, 255).astype(np.uint8)
    Image.fromarray(brz, "RGB").save(os.path.join(TEX_DIR, "bronze_patina.png"))


def make_historical_war_textures():
    """Generate Mewar battle campaign parchment map, lamellar armor scale, and Bhagwa banner textures."""
    rng = np.random.default_rng(1527)
    yy, xx = np.mgrid[0:1024, 0:1024]

    # 1. Mewar Campaign Parchment Map (inspired by QHXfx7C4WUE 02:22)
    parch = np.zeros((1024, 1024, 3), dtype=np.float32)
    parch[:, :] = [226, 204, 162]
    # Aged blotches & radial burn vignette
    rad = np.sqrt(((xx - 512) / 512.0) ** 2 + ((yy - 512) / 512.0) ** 2)
    burn = np.clip((rad - 0.58) / 0.45, 0.0, 1.0) ** 1.6
    stain = (np.sin(xx * 0.015) * np.cos(yy * 0.017) + np.sin((xx - yy) * 0.009)) * 0.5 + 0.5
    for c, bc in enumerate([92, 48, 22]):
        parch[:, :, c] = parch[:, :, c] * (1.0 - burn * 0.72) + bc * (burn * 0.72)
    for c, sc in enumerate([194, 164, 118]):
        parch[:, :, c] = parch[:, :, c] * (1.0 - stain * 0.24) + sc * (stain * 0.24)
    parch = np.clip(parch + rng.normal(0, 7.0, size=(1024, 1024, 1)), 0, 255).astype(np.uint8)
    img = Image.fromarray(parch, "RGB")
    dr = ImageDraw.Draw(img)
    ink = (78, 34, 16)
    crimson = (146, 24, 14)
    # Border rules & Aravalli mountain ridge chevrons
    dr.rectangle([(28, 28), (996, 996)], outline=ink, width=4)
    dr.rectangle([(38, 38), (986, 986)], outline=crimson, width=2)
    for mx, my in [(240, 620), (310, 560), (380, 490), (440, 430), (500, 360), (350, 640), (410, 580)]:
        dr.line([(mx - 22, my + 12), (mx, my - 16), (mx + 22, my + 12)], fill=ink, width=3)
    # Historic rivers & trade routes
    dr.line([(160, 740), (320, 650), (470, 520), (610, 410), (770, 260)], fill=crimson, width=3)
    dr.line([(470, 520), (630, 580), (800, 640), (900, 700)], fill=ink, width=2)
    dr.line([(360, 300), (490, 380), (640, 340)], fill=ink, width=2)
    # City forts & battle nodes
    towns = [
        (540, 490, "MEWAR"),
        (610, 540, "CHITTORGARH"),
        (420, 610, "UDAIPUR"),
        (405, 535, "HALDIGHATI"),
        (780, 290, "KHANWA"),
        (555, 315, "AJMER"),
        (695, 480, "BUNDI"),
        (755, 560, "KOTAH"),
    ]
    for tx, ty, nm in towns:
        dr.ellipse([(tx - 9, ty - 9), (tx + 9, ty + 9)], fill=crimson, outline=ink, width=2)
        dr.text((tx + 14, ty - 8), nm, fill=ink)
    # Compass rose bottom-right
    dr.ellipse([(830, 820), (920, 910)], outline=ink, width=2)
    dr.line([(875, 805), (875, 925)], fill=crimson, width=3)
    dr.line([(815, 865), (935, 865)], fill=ink, width=2)
    img.save(os.path.join(TEX_DIR, "mewar_battle_map.png"))

    # 2. Hammered Bronze/Iron Rajput Lamellar Scale Armor (Kavach)
    sy, sx = np.mgrid[0:512, 0:512]
    arm = np.zeros((512, 512, 3), dtype=np.float32)
    arm[:, :] = [118, 78, 34]
    row = (sy // 32)
    off = (row % 2) * 16
    ux = ((sx + off) % 32) / 32.0 - 0.5
    uy = (sy % 32) / 32.0
    arch = np.clip(1.0 - (ux * ux * 3.4 + uy * 0.45), 0.15, 1.0)
    rivet = ((ux * ux + (uy - 0.25) ** 2) < 0.015).astype(np.float32)
    for c, bc in enumerate([184, 134, 62]):
        arm[:, :, c] = arm[:, :, c] * (0.45 + 0.55 * arch) + bc * rivet * 0.55
    arm = np.clip(arm + rng.normal(0, 6.0, size=(512, 512, 1)), 0, 255).astype(np.uint8)
    Image.fromarray(arm, "RGB").save(os.path.join(TEX_DIR, "rajput_armor_scale.png"))

    # 3. Saffron Bhagwa Banner Texture
    flg = np.zeros((512, 512, 3), dtype=np.float32)
    flg[:, :] = [235, 92, 12]
    weave = (np.sin(sx * 0.4) * 5.0 + np.cos(sy * 0.4) * 5.0)
    flg = np.clip(flg + weave[:, :, None] + rng.normal(0, 6.0, size=(512, 512, 1)), 0, 255).astype(np.uint8)
    f_img = Image.fromarray(flg, "RGB")
    f_dr = ImageDraw.Draw(f_img)
    f_dr.rectangle([(10, 10), (502, 502)], outline=(245, 188, 52), width=8)
    f_dr.ellipse([(140, 196), (260, 316)], outline=(250, 206, 84), width=5)
    f_img.save(os.path.join(TEX_DIR, "bhagwa_emblem.png"))


if __name__ == "__main__":
    make_leaf_cluster_tex("leaf_broad_cluster.png", heart=False, base_col=(36, 102, 26), tip_col=(82, 158, 46))
    make_leaf_cluster_tex("leaf_peepal_cluster.png", heart=True, base_col=(44, 118, 30), tip_col=(96, 174, 52))
    make_leaf_cluster_tex("leaf_mango_cluster.png", heart=False, base_col=(28, 86, 24), tip_col=(68, 138, 38))
    make_palm_frond_tex("leaf_palm_frond.png")
    make_pine_needle_tex("leaf_pine_needle.png")
    make_banana_leaf_tex("leaf_banana.png")
    make_fur_textures()
    make_historical_war_textures()
    print("✅ Generated all realistic RGBA leaf sprig, fur/patina & Rana Sanga war PBR textures in", TEX_DIR)
