"""
INDIA vs USA — PREMIUM DOCUMENTARY MOTION GRAPHICS ENGINE
=========================================================
Enhanced with MoviePy 1.0.3 RGBA transparency masking and high-speed execution.
"""

import os
import math
import random
import textwrap
import warnings
from pathlib import Path

import PIL.Image
# Patch PIL.Image.ANTIALIAS for MoviePy compatibility with Pillow 10+
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.Resampling.LANCZOS

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from moviepy.editor import (
    AudioFileClip,
    VideoFileClip,
    ImageClip,
    VideoClip,
    ColorClip,
    CompositeVideoClip,
    CompositeAudioClip,
    concatenate_videoclips,
    vfx,
    afx,
)

# ============================================================
# 1. PROJECT SETTINGS
# ============================================================

PROJECT_NAME = "INDIA_VS_USA_PREMIUM_DOCUMENTARY"
OUTPUT_FILE = f"{PROJECT_NAME}_1080p.mp4"

W, H = 1920, 1080
FPS = 30
VIDEO_BITRATE = "10000k"
AUDIO_BITRATE = "320k"
PRESET = "fast"
THREADS = 4

VOICEOVER_PATH = "AUDIO/voiceover_hindi.mp3"
MUSIC_PATH = "AUDIO/cinematic_music.mp3"

MUSIC_VOLUME = 0.14
VOICE_VOLUME = 1.0

FONT_REGULAR_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
]
FONT_BOLD_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]

BRAND_TEXT = "GLOBAL POWER  /  DOCUMENTARY"
BRAND_LOGO_PATH = None
ALLOW_PLACEHOLDER_MEDIA = True

# ============================================================
# 2. SCRIPT + STORYBOARD
# ============================================================

FULL_SCRIPT = (
    "एक देश ने दुनिया पर राज करने के लिए अपनी ताकत दिखाई, तो दूसरे ने "
    "सदियों की गुलामी के बाद अपनी पहचान बनाई। अमेरिका ने 1776 में आज़ादी "
    "हासिल की, जबकि भारत ने 1947 में ब्रिटिश साम्राज्य की लगभग 200 साल "
    "पुरानी हुकूमत को खत्म करके स्वतंत्रता प्राप्त की। एक तरफ अमेरिका "
    "अपनी सैन्य शक्ति, आधुनिक तकनीक और आर्थिक ताकत के लिए जाना जाता है, "
    "तो दूसरी तरफ भारत अपनी हजारों साल पुरानी सभ्यता, संस्कृति और विशाल "
    "जनशक्ति के लिए। लेकिन आज कहानी बदल रही है... भारत अंतरिक्ष से लेकर "
    "आर्टिफिशियल इंटेलिजेंस तक अपनी ताकत दिखा रहा है। सवाल सिर्फ इतना है—"
    "क्या आने वाले समय में भारत अमेरिका को टक्कर देकर दुनिया की अगली "
    "महाशक्ति बन पाएगा?"
)

ASSETS = [
    {
        "id": "opening",
        "kind": "video",
        "path": "MEDIA/01_global_power_opening.mp4",
        "brief": (
            "Wide cinematic aerial footage of planet Earth at night, "
            "city lights visible across continents, slow orbital camera "
            "movement, deep navy atmosphere, premium documentary look."
        ),
        "title": "TWO NATIONS",
        "kicker": "TWO DIFFERENT JOURNEYS",
        "graphic": "world",
        "accent": (70, 190, 255),
    },
    {
        "id": "identity",
        "kind": "image",
        "path": "MEDIA/02_india_usa_flags.jpg",
        "brief": (
            "A premium editorial photograph with the Indian tricolour "
            "and United States flag in separate visual zones."
        ),
        "title": "POWER AND IDENTITY",
        "kicker": "A STORY OF TWO NATIONS",
        "graphic": "split",
        "accent": (80, 180, 255),
    },
    {
        "id": "america_1776",
        "kind": "image",
        "path": "MEDIA/03_american_independence_1776.jpg",
        "brief": (
            "Historically accurate 18th-century American independence era: "
            "colonial-era assembly, parchment documents, 1776 setting."
        ),
        "title": "1776",
        "kicker": "THE UNITED STATES DECLARES INDEPENDENCE",
        "graphic": "timeline_1776",
        "accent": (220, 190, 115),
    },
    {
        "id": "india_1947",
        "kind": "video",
        "path": "MEDIA/04_indian_independence_1947.mp4",
        "brief": (
            "Authentic archival footage or reconstruction of India's independence "
            "in August 1947: celebrations and historic atmosphere."
        ),
        "title": "1947",
        "kicker": "INDIA BECOMES INDEPENDENT",
        "graphic": "timeline_1947",
        "accent": (255, 165, 70),
    },
    {
        "id": "military",
        "kind": "video",
        "path": "MEDIA/05_usa_military_strength.mp4",
        "brief": (
            "Cinematic documentary footage of a US aircraft carrier at sea, "
            "military aircraft and broad defence infrastructure."
        ),
        "title": "MILITARY REACH",
        "kicker": "A MAJOR GLOBAL DEFENCE POWER",
        "graphic": "data_military",
        "accent": (75, 175, 255),
    },
    {
        "id": "technology",
        "kind": "video",
        "path": "MEDIA/06_usa_technology_economy.mp4",
        "brief": (
            "Premium technology and economy montage: Silicon Valley, "
            "semiconductor manufacturing, modern financial district."
        ),
        "title": "TECHNOLOGY & ECONOMY",
        "kicker": "INNOVATION AT GLOBAL SCALE",
        "graphic": "data_technology",
        "accent": (90, 205, 255),
    },
    {
        "id": "civilization",
        "kind": "image",
        "path": "MEDIA/07_ancient_indian_civilization.jpg",
        "brief": (
            "Wide cinematic photograph of ancient Indian architecture and heritage: "
            "temple carvings, historic stone structures, intricate craftsmanship."
        ),
        "title": "AN ANCIENT CIVILIZATION",
        "kicker": "THOUSANDS OF YEARS OF HERITAGE",
        "graphic": "heritage",
        "accent": (235, 175, 95),
    },
    {
        "id": "people",
        "kind": "video",
        "path": "MEDIA/08_india_people_culture.mp4",
        "brief": (
            "Cinematic documentary montage of India's diverse people, "
            "vibrant energy, and modern city life."
        ),
        "title": "PEOPLE & CULTURE",
        "kicker": "A VAST AND DIVERSE SOCIETY",
        "graphic": "people",
        "accent": (255, 175, 75),
    },
    {
        "id": "space",
        "kind": "video",
        "path": "MEDIA/09_isro_space_mission.mp4",
        "brief": (
            "Real documentary footage of an Indian space launch, rocket lifting off, "
            "satellite in orbit and lunar exploration."
        ),
        "title": "INDIA IN SPACE",
        "kicker": "FROM EARTH TO THE MOON",
        "graphic": "orbit",
        "accent": (80, 190, 255),
    },
    {
        "id": "ai",
        "kind": "video",
        "path": "MEDIA/10_india_ai_innovation.mp4",
        "brief": (
            "Modern AI research and computing montage: software engineers, "
            "server racks, neural-network visualization, robotics."
        ),
        "title": "THE AI FRONTIER",
        "kicker": "BUILDING TOMORROW'S TECHNOLOGY",
        "graphic": "neural",
        "accent": (160, 120, 255),
    },
    {
        "id": "future",
        "kind": "video",
        "path": "MEDIA/11_india_future_cities.mp4",
        "brief": (
            "Cinematic aerial footage of modern India: Mumbai skyline, "
            "Delhi infrastructure, highways, urban development."
        ),
        "title": "A CHANGING INDIA",
        "kicker": "A NEW CHAPTER IS EMERGING",
        "graphic": "world",
        "accent": (255, 175, 75),
    },
    {
        "id": "final",
        "kind": "image",
        "path": "MEDIA/12_india_usa_future_question.jpg",
        "brief": (
            "Premium cinematic editorial composition: planet Earth from space, "
            "India and United States flags in opposing sides."
        ),
        "title": "THE NEXT SUPERPOWER?",
        "kicker": "CAN INDIA CHALLENGE THE UNITED STATES?",
        "graphic": "final",
        "accent": (255, 190, 85),
    },
]

# ============================================================
# 3. UTILITIES
# ============================================================

def find_font(bold=False):
    candidates = FONT_BOLD_CANDIDATES if bold else FONT_REGULAR_CANDIDATES
    for item in candidates:
        if os.path.exists(item):
            return item
    return None

def font(size, bold=False):
    path = find_font(bold)
    try:
        return ImageFont.truetype(path, size) if path else ImageFont.load_default()
    except Exception:
        return ImageFont.load_default()

def ease_out_cubic(x):
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3

def ease_in_out(x):
    x = max(0.0, min(1.0, x))
    return 3 * x * x - 2 * x * x * x

def lerp(a, b, t):
    return a + (b - a) * t

def cover_resize(image, width, height):
    iw, ih = image.size
    scale = max(width / iw, height / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    image = image.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - width) // 2
    top = (nh - height) // 2
    return image.crop((left, top, left + width, top + height))

def make_gradient(width, height, top=(5, 10, 22), bottom=(15, 25, 43)):
    arr = np.zeros((height, width, 3), dtype=np.uint8)
    for y in range(height):
        t = y / max(1, height - 1)
        c = tuple(int(lerp(top[i], bottom[i], t)) for i in range(3))
        arr[y, :, :] = c
    return Image.fromarray(arr, "RGB").convert("RGBA")

def draw_text_shadow(draw, xy, text, fnt, fill, shadow=(0, 0, 0, 180), stroke_width=0):
    x, y = xy
    draw.text((x + 3, y + 5), text, font=fnt, fill=shadow,
              stroke_width=stroke_width, stroke_fill=shadow)
    draw.text((x, y), text, font=fnt, fill=fill,
              stroke_width=stroke_width, stroke_fill=(0, 0, 0, 130))

def draw_tracking(draw, xy, text, fnt, fill, tracking=4):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        box = draw.textbbox((0, 0), ch, font=fnt)
        x += (box[2] - box[0]) + tracking

# ============================================================
# 4. PROCEDURAL DOCUMENTARY GRAPHICS
# ============================================================

def draw_world_map(draw, t, accent):
    cx, cy = int(W * 0.69), int(H * 0.47)
    rx, ry = int(W * 0.29), int(H * 0.31)

    for i in range(-3, 4):
        x = cx + i * rx / 3
        draw.line((x, cy - ry, x, cy + ry), fill=(130, 180, 220, 25), width=1)
    for i in range(-2, 3):
        y = cy + i * ry / 2
        draw.line((cx - rx, y, cx + rx, y), fill=(130, 180, 220, 25), width=1)

    shapes = [
        [(0.10,0.25),(0.17,0.12),(0.28,0.16),(0.31,0.28),(0.26,0.39),(0.20,0.43),(0.16,0.58),(0.10,0.47)],
        [(0.29,0.53),(0.35,0.56),(0.39,0.70),(0.35,0.90),(0.30,0.79),(0.27,0.64)],
        [(0.46,0.23),(0.55,0.17),(0.63,0.22),(0.67,0.31),(0.62,0.40),(0.57,0.39),(0.54,0.51),(0.48,0.43)],
        [(0.57,0.49),(0.66,0.45),(0.73,0.55),(0.70,0.72),(0.64,0.82),(0.59,0.69)],
        [(0.68,0.21),(0.80,0.12),(0.93,0.23),(0.91,0.39),(0.82,0.43),(0.77,0.34),(0.70,0.39)],
        [(0.83,0.65),(0.90,0.62),(0.94,0.73),(0.88,0.82),(0.82,0.76)],
    ]
    for shape in shapes:
        pts = [(int(cx - rx + px * 2 * rx), int(cy - ry + py * 2 * ry)) for px, py in shape]
        draw.polygon(pts, fill=(50, 100, 145, 45), outline=(120, 175, 220, 90))

    p = (t * 0.22) % 1.0
    x1, y1 = int(W * 0.62), int(H * 0.43)
    x2, y2 = int(W * 0.79), int(H * 0.50)
    control = (int(W * 0.71), int(H * (0.22 + 0.05 * math.sin(t))))

    points = []
    for i in range(81):
        u = i / 80
        x = (1-u)**2*x1 + 2*(1-u)*u*control[0] + u*u*x2
        y = (1-u)**2*y1 + 2*(1-u)*u*control[1] + u*u*y2
        points.append((int(x), int(y)))
    draw.line(points, fill=(*accent, 170), width=3)

    idx = int(p * (len(points)-1))
    px, py = points[idx]
    draw.ellipse((px-10, py-10, px+10, py+10), fill=(*accent, 230))
    draw.ellipse((px-24, py-24, px+24, py+24), outline=(*accent, 100), width=2)

    for x, y, label in [
        (int(W*0.62), int(H*0.43), "USA"),
        (int(W*0.79), int(H*0.50), "INDIA"),
    ]:
        draw.ellipse((x-7, y-7, x+7, y+7), fill=(255,255,255,240))
        draw.text((x+16, y-18), label, font=font(20, True), fill=(235,245,255,230))

def draw_timeline(draw, t, year, accent):
    x0, x1 = int(W * 0.12), int(W * 0.88)
    y = int(H * 0.72)
    draw.line((x0, y, x1, y), fill=(220, 230, 245, 120), width=3)
    progress = ease_out_cubic(min(1, t / 2.5))
    px = int(lerp(x0, x1, progress))
    draw.line((x0, y, px, y), fill=(*accent, 255), width=6)

    for i, yr in enumerate(["1700", "1750", "1800", "1850", "1900", "1950", "2000", "2026"]):
        x = int(lerp(x0, x1, i / 7))
        draw.ellipse((x-6, y-6, x+6, y+6), fill=(230,240,250,210))
        draw.text((x-28, y+24), yr, font=font(18), fill=(205,215,230,190))

    draw.ellipse((px-14, y-14, px+14, y+14), fill=(*accent,255))
    draw.rounded_rectangle(
        (px-110, y-105, px+110, y-42),
        radius=12, fill=(8,15,29,225), outline=(*accent,230), width=2
    )
    draw.text((px, y-74), str(year), anchor="mm",
              font=font(38, True), fill=(255,255,255,255))

def draw_data_panel(draw, t, accent, rows):
    x, y = int(W*0.66), int(H*0.28)
    panel_w, panel_h = int(W*0.27), 330
    draw.rounded_rectangle(
        (x, y, x+panel_w, y+panel_h),
        radius=18, fill=(5,12,25,205), outline=(*accent,145), width=2
    )
    draw_tracking(draw, (x+28, y+25), "POWER PROFILE", font(18, True),
                  (190,220,245,220), tracking=3)
    draw.line((x+28, y+65, x+panel_w-28, y+65),
              fill=(180,205,230,65), width=1)

    for i, (label, value, width) in enumerate(rows):
        yy = y + 95 + i*72
        draw.text((x+28, yy), label, font=font(20), fill=(220,230,240,220))
        draw.text((x+panel_w-28, yy), value, font=font(21, True),
                  fill=(255,255,255,245), anchor="ra")
        bx, by = x+28, yy+34
        bw = panel_w-56
        draw.rounded_rectangle((bx,by,bx+bw,by+7), radius=4, fill=(100,130,160,60))
        draw.rounded_rectangle((bx,by,bx+bw*max(0.05,min(1,width)),by+7),
                                radius=4, fill=(*accent,220))

def draw_orbit(draw, t, accent):
    cx, cy = int(W*0.70), int(H*0.47)
    rx, ry = int(W*0.22), int(H*0.20)
    draw.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),
                 outline=(130,190,240,90), width=2)
    draw.ellipse((cx-rx*0.72,cy-ry*0.72,cx+rx*0.72,cy+ry*0.72),
                 outline=(130,190,240,55), width=1)
    draw.ellipse((cx-110,cy-110,cx+110,cy+110),
                 fill=(15,55,95,180), outline=(100,190,255,180), width=3)
    draw.text((cx,cy), "EARTH", font=font(25,True),
              fill=(235,245,255,230), anchor="mm")

    angle = t * 1.3
    sx = cx + int(rx * math.cos(angle))
    sy = cy + int(ry * math.sin(angle))
    draw.ellipse((sx-13,sy-13,sx+13,sy+13), fill=(*accent,255))
    draw.ellipse((sx-25,sy-25,sx+25,sy+25), outline=(*accent,130), width=2)
    draw.line((cx,cy,sx,sy), fill=(*accent,95), width=2)
    draw.text((cx+rx+18,cy-ry+10), "ORBITAL PATH",
              font=font(17,True), fill=(205,225,245,210))

def draw_neural(draw, t, accent):
    rng = random.Random(27)
    nodes = []
    for i in range(34):
        x = int(W*0.58 + rng.random()*W*0.34)
        y = int(H*0.20 + rng.random()*H*0.58)
        nodes.append((x,y))
    for i, (x1,y1) in enumerate(nodes):
        distances = []
        for j, (x2,y2) in enumerate(nodes):
            if i != j:
                d = (x1-x2)**2 + (y1-y2)**2
                if d < 125000:
                    distances.append((d,x2,y2))
        for _,x2,y2 in sorted(distances)[:3]:
            draw.line((x1,y1,x2,y2), fill=(*accent,45), width=1)
    pulse = 0.5 + 0.5*math.sin(t*3)
    for i,(x,y) in enumerate(nodes):
        r = 3 + int(4*pulse*((i%4)/3))
        draw.ellipse((x-r,y-r,x+r,y+r), fill=(*accent,180))

def draw_heritage(draw, t, accent):
    margin = 95 + int(7*math.sin(t*1.5))
    draw.rounded_rectangle(
        (margin, int(H*0.20), W-margin, int(H*0.82)),
        radius=8, outline=(*accent,120), width=2
    )
    for i in range(8):
        x = margin + 25 + i*22
        draw.line((x,int(H*0.20),x,int(H*0.24)), fill=(*accent,120), width=2)
        draw.line((x,int(H*0.82),x,int(H*0.78)), fill=(*accent,120), width=2)

def draw_graphic(draw, scene, t):
    graphic = scene["graphic"]
    accent = scene["accent"]

    if graphic in ("world", "final"):
        draw_world_map(draw, t, accent)
    elif graphic == "timeline_1776":
        draw_timeline(draw, t, 1776, accent)
    elif graphic == "timeline_1947":
        draw_timeline(draw, t, 1947, accent)
    elif graphic == "data_military":
        draw_data_panel(draw, t, accent, [
            ("GLOBAL PRESENCE", "WORLDWIDE", 0.90),
            ("DEFENCE SYSTEMS", "ADVANCED", 0.82),
            ("NAVAL CAPABILITY", "EXTENSIVE", 0.76),
        ])
    elif graphic == "data_technology":
        draw_data_panel(draw, t, accent, [
            ("RESEARCH", "INNOVATION", 0.88),
            ("COMPUTING", "ADVANCED", 0.94),
            ("ECONOMY", "GLOBAL", 0.91),
        ])
    elif graphic == "orbit":
        draw_orbit(draw, t, accent)
    elif graphic == "neural":
        draw_neural(draw, t, accent)
    elif graphic == "heritage":
        draw_heritage(draw, t, accent)
    elif graphic == "people":
        base_y = int(H*0.76)
        for i in range(22):
            x = int(W*0.59 + i*22)
            h = 35 + int(100*(0.5+0.5*math.sin(t*1.8+i*0.55)))
            draw.rounded_rectangle((x,base_y-h,x+9,base_y),
                                   radius=4, fill=(*accent,110))
    elif graphic == "split":
        x = int(W/2 + 18*math.sin(t*0.8))
        draw.line((x, int(H*0.12), x, int(H*0.86)),
                  fill=(*accent,150), width=3)

# ============================================================
# 5. FULL-FRAME MOTION GRAPHICS OVERLAY
# ============================================================

def make_overlay(scene, duration):
    accent = scene["accent"]
    cache = {}

    def render(t):
        frame_idx = int(round(t * FPS))
        if frame_idx in cache:
            return cache[frame_idx]

        img = Image.new("RGBA", (W,H), (0,0,0,0))
        draw = ImageDraw.Draw(img, "RGBA")

        # Top and bottom editorial bars
        draw.rectangle((0,0,W,7), fill=(255,255,255,22))
        draw.rectangle((0,H-8,W,H), fill=(0,0,0,110))

        # Fine grid on right side
        for x in range(int(W*0.53), W, 80):
            draw.line((x,0,x,H), fill=(160,190,220,13), width=1)
        for y in range(0,H,80):
            draw.line((int(W*0.53),y,W,y), fill=(160,190,220,13), width=1)

        # Animated scan sweep
        sweep_y = int((t*170) % (H+240)) - 120
        draw.line((0,sweep_y,W,sweep_y), fill=(*accent,22), width=2)

        # Small particle field
        rng = random.Random(101)
        for i in range(65):
            px = int((rng.random()*W + t*(15+i%7)*(-1 if i%2 else 1)) % W)
            py = int((rng.random()*H + t*(8+i%5)) % H)
            alpha = 25 + int(25*(0.5+0.5*math.sin(t*2+i)))
            r = 1 + (i % 3)
            draw.ellipse((px-r,py-r,px+r,py+r), fill=(*accent,alpha))

        # Scene-specific procedural graphic
        draw_graphic(draw, scene, t)

        # Headline reveal
        reveal = ease_out_cubic(min(1, t/0.75))
        title = scene["title"]
        title_font = font(70 if len(title) < 19 else 54, True)
        tx = int(115 - 75*(1-reveal))
        ty = int(H*0.70)

        # Lower-third gradient-like dark plate
        plate_top = int(H*0.66)
        for yy in range(plate_top,H):
            alpha = int(160*((yy-plate_top)/(H-plate_top)))
            draw.line((0,yy,int(W*0.64),yy), fill=(0,0,0,alpha), width=1)

        # Accent marker and headline
        draw.rounded_rectangle((tx,ty,tx+7,ty+105), radius=3,
                               fill=(*accent,int(255*reveal)))
        draw_text_shadow(draw, (tx+32,ty-4), title, title_font,
                         (255,255,255,int(255*reveal)))

        # Kicker
        kicker_font = font(23, True)
        draw_tracking(draw, (tx+34,ty+82), scene["kicker"],
                      kicker_font, (accent[0],accent[1],accent[2],
                                    int(230*reveal)), tracking=2)

        # Top-left chapter index
        idx = ASSETS.index(scene) + 1
        draw_tracking(draw, (115,68), f"CHAPTER  /  {idx:02d}",
                      font(18,True), (230,240,250,180), tracking=3)

        # Top-right branding
        draw_tracking(draw, (W-510,68), BRAND_TEXT,
                      font(16,True), (210,225,240,175), tracking=2)

        # Animated progress line
        progress = min(1, t/max(0.001,duration))
        draw.rectangle((115,H-65,W-115,H-61), fill=(180,200,220,45))
        draw.rectangle((115,H-65,115+int((W-230)*progress),H-61),
                       fill=(*accent,220))

        # Timecode marker
        draw.text((W-120,H-100), f"{t:05.2f}s",
                  font=font(18), fill=(230,240,250,170), anchor="ra")

        arr = np.array(img)
        res = (arr[:, :, :3], arr[:, :, 3].astype(np.float32) / 255.0)
        cache[frame_idx] = res
        return res

    clip = VideoClip(make_frame=lambda t: render(t)[0], duration=duration, has_constant_size=True)
    clip.mask = VideoClip(make_frame=lambda t: render(t)[1], duration=duration, ismask=True, has_constant_size=True)
    return clip

# ============================================================
# 6. MEDIA LOADING + CAMERA MOVEMENT
# ============================================================

def make_placeholder(scene, duration):
    accent = scene["accent"]
    img = make_gradient(W,H,(5,10,22),(12,24,42))
    d = ImageDraw.Draw(img, "RGBA")

    for i in range(12):
        r = 90 + i*48
        x = int(W*0.72)
        y = int(H*0.43)
        d.ellipse((x-r,y-r,x+r,y+r), outline=(*accent,max(8,55-i*3)), width=2)

    d.text((W*0.68,H*0.45), "MEDIA PLACEHOLDER",
           font=font(30,True), fill=(220,235,250,130), anchor="mm")
    d.text((W*0.68,H*0.51), scene["id"].upper(),
           font=font(20), fill=(*accent,170), anchor="mm")

    return ImageClip(np.array(img.convert("RGB"))).set_duration(duration)

def load_media(scene, duration):
    path = scene["path"]

    if not os.path.exists(path):
        print(f"[MISSING MEDIA] {path}")
        if ALLOW_PLACEHOLDER_MEDIA:
            return make_placeholder(scene, duration)
        raise FileNotFoundError(path)

    if scene["kind"] == "image":
        image = Image.open(path).convert("RGB")
        image = cover_resize(image, W, H)
        clip = ImageClip(np.array(image)).set_duration(duration)

        def zoom(t):
            return 1.0 + 0.055 * ease_in_out(t / max(duration, 0.001))
        clip = clip.resize(zoom)
        clip = clip.set_position(
            lambda t: (
                int(-W * 0.027 * ease_in_out(t / max(duration, 0.001))),
                int(-H * 0.027 * ease_in_out(t / max(duration, 0.001)))
            )
        )
        return clip

    if scene["kind"] == "video":
        source = VideoFileClip(path, audio=False)
        if source.duration > duration:
            source = source.subclip(0, duration)
        else:
            source = source.loop(duration=duration)

        scale = max(W / source.w, H / source.h)
        source = source.resize(scale)
        source = source.crop(
            x_center=source.w / 2,
            y_center=source.h / 2,
            width=W,
            height=H
        )
        return source

    raise ValueError(f"Unsupported media kind: {scene['kind']}")

# ============================================================
# 7. SCENE TIMING + TRANSITIONS
# ============================================================

def allocate_durations(total_duration, scenes):
    weights = [s.get("weight", 1.0) for s in scenes]
    total = sum(weights)
    return [total_duration * w / total for w in weights]

def create_scene(scene, duration):
    print(f"[SCENE] {scene['id']}  |  {duration:.2f}s")
    background = load_media(scene, duration)
    background = background.fx(vfx.colorx, 1.04)
    overlay = make_overlay(scene, duration)

    composite = CompositeVideoClip(
        [background, overlay],
        size=(W,H)
    ).set_duration(duration)

    composite = composite.fadein(0.35).fadeout(0.35)
    return composite

def create_opening(duration=3.5):
    bg = ColorClip((W,H), color=(4,9,19)).set_duration(duration)
    cache = {}

    def frame(t):
        frame_idx = int(round(t * FPS))
        if frame_idx in cache:
            return cache[frame_idx]

        img = Image.new("RGBA",(W,H),(0,0,0,0))
        d = ImageDraw.Draw(img,"RGBA")

        cx,cy = W//2,H//2
        pulse = 1 + 0.025*math.sin(t*2)
        for i in range(8):
            r = int((110+i*75)*pulse)
            d.ellipse((cx-r,cy-r,cx+r,cy+r),
                      outline=(70,160,230,max(12,70-i*6)),width=2)

        x = int(-W*0.3 + (W*1.6)*(t/duration))
        d.polygon([(x-100,0),(x+80,0),(x-300,H),(x-480,H)],
                  fill=(60,150,230,22))

        title_font = font(104,True)
        d.text((cx,cy-50),"INDIA  /  USA",
               font=title_font,fill=(255,255,255,255),anchor="mm")
        d.rectangle((cx-330,cy+45,cx+330,cy+49),fill=(80,190,255,220))
        d.text((cx,cy+105),"THE GLOBAL POWER EQUATION",
               font=font(27,True),fill=(190,220,245,235),anchor="mm")
        d.text((cx,H-95),"A CINEMATIC DOCUMENTARY",
               font=font(18,True),fill=(130,160,190,190),anchor="mm")

        arr = np.array(img)
        res = (arr[:, :, :3], arr[:, :, 3].astype(np.float32) / 255.0)
        cache[frame_idx] = res
        return res

    overlay = VideoClip(make_frame=lambda t: frame(t)[0], duration=duration, has_constant_size=True)
    overlay.mask = VideoClip(make_frame=lambda t: frame(t)[1], duration=duration, ismask=True, has_constant_size=True)
    return CompositeVideoClip([bg,overlay],size=(W,H)).fadein(0.8).fadeout(0.6)

def create_ending(duration=2.5):
    bg = ColorClip((W,H), color=(3,7,15)).set_duration(duration)
    cache = {}

    def frame(t):
        frame_idx = int(round(t * FPS))
        if frame_idx in cache:
            return cache[frame_idx]

        img = Image.new("RGBA",(W,H),(0,0,0,0))
        d = ImageDraw.Draw(img,"RGBA")
        pulse = 0.5+0.5*math.sin(t*2.5)
        d.ellipse((W//2-180,H//2-180,W//2+180,H//2+180),
                  outline=(90,175,240,int(65+50*pulse)),width=2)
        d.text((W//2,H//2-40),"THE FUTURE IS UNWRITTEN",
               font=font(43,True),fill=(255,255,255,245),anchor="mm")
        d.text((W//2,H//2+35),"INDIA  ×  USA",
               font=font(27,True),fill=(110,190,255,230),anchor="mm")
        d.text((W//2,H-100),"END OF FILM",
               font=font(17,True),fill=(160,180,205,170),anchor="mm")

        arr = np.array(img)
        res = (arr[:, :, :3], arr[:, :, 3].astype(np.float32) / 255.0)
        cache[frame_idx] = res
        return res

    overlay = VideoClip(make_frame=lambda t: frame(t)[0], duration=duration, has_constant_size=True)
    overlay.mask = VideoClip(make_frame=lambda t: frame(t)[1], duration=duration, ismask=True, has_constant_size=True)
    return CompositeVideoClip([bg,overlay],size=(W,H)).fadein(0.4).fadeout(0.8)

# ============================================================
# 8. AUDIO MIX
# ============================================================

def build_audio(video_duration, intro_duration=3.5):
    tracks = []

    if os.path.exists(VOICEOVER_PATH):
        voice = AudioFileClip(VOICEOVER_PATH)
        voice = voice.set_start(intro_duration)
        voice = voice.volumex(VOICE_VOLUME)
        if voice.duration + intro_duration > video_duration:
            voice = voice.subclip(0, video_duration - intro_duration)
        tracks.append(voice)
    else:
        raise FileNotFoundError(f"Voiceover not found: {VOICEOVER_PATH}")

    if os.path.exists(MUSIC_PATH):
        music = AudioFileClip(MUSIC_PATH)
        if music.duration < video_duration:
            music = afx.audio_loop(music, duration=video_duration)
        else:
            music = music.subclip(0, video_duration)

        music = music.volumex(MUSIC_VOLUME)
        music = music.audio_fadein(2.0).audio_fadeout(3.0)
        tracks.append(music)
    else:
        print("[WARNING] Background music missing; exporting voiceover only.")

    return CompositeAudioClip(tracks)

# ============================================================
# 9. VALIDATION + RENDER
# ============================================================

def print_media_manifest():
    print("\n" + "="*72)
    print("MEDIA MANIFEST — 12 PREMIUM SCENES")
    print("="*72)
    for scene in ASSETS:
        status = "FOUND" if os.path.exists(scene["path"]) else "MISSING"
        print(f"[{status}] {scene['path']}")
    print("="*72 + "\n")

def render():
    os.makedirs("MEDIA", exist_ok=True)
    os.makedirs("AUDIO", exist_ok=True)
    os.makedirs("RENDERS", exist_ok=True)

    print_media_manifest()

    if not os.path.exists(VOICEOVER_PATH):
        raise FileNotFoundError(f"\nAdd your Hindi narration here:\n{VOICEOVER_PATH}")

    voice = AudioFileClip(VOICEOVER_PATH)
    narration_duration = voice.duration
    voice.close()

    opening_duration = 3.5
    ending_duration = 2.5
    scene_budget = max(5.0, narration_duration)

    durations = allocate_durations(scene_budget, ASSETS)

    clips = [create_opening(opening_duration)]

    for scene, duration in zip(ASSETS, durations):
        clips.append(create_scene(scene, duration))

    clips.append(create_ending(ending_duration))

    print("\n[EDIT] Concatenating cinematic scenes...")
    final = concatenate_videoclips(clips, method="chain")

    final_audio = build_audio(final.duration, intro_duration=opening_duration)
    final = final.set_audio(final_audio)

    output_path = os.path.join("RENDERS", OUTPUT_FILE)

    print("\n[RENDER] Starting final export...")
    print("Resolution:", f"{W}x{H}")
    print("FPS:", FPS)
    print("Duration:", f"{final.duration:.2f} seconds")
    print("Output:", output_path)

    final.write_videofile(
        output_path,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        bitrate=VIDEO_BITRATE,
        audio_bitrate=AUDIO_BITRATE,
        preset=PRESET,
        threads=THREADS,
        temp_audiofile="RENDERS/temp_audio.m4a",
        remove_temp=True,
        ffmpeg_params=[
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            "-profile:v", "high",
        ],
        logger="bar"
    )

    final.close()
    final_audio.close()

    print("\n" + "="*72)
    print("RENDER COMPLETE")
    print("Saved to:", output_path)
    print("="*72)

if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    render()
