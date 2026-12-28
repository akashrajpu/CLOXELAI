"""
===============================================================
        INDIA vs USA | CINEMATIC DOCUMENTARY VIDEO ENGINE
        AFTER EFFECTS INSPIRED | PROFESSIONAL MOTION GRAPHICS
===============================================================

INSTRUCTIONS:
1. Add your image/video paths in the ASSETS section.
2. Add your Hindi voiceover audio path.
3. Add background music path.
4. Run this Python file.
5. Your final cinematic documentary video will be exported automatically.

REQUIRED:
pip install moviepy==1.0.3 pillow numpy
"""

import os
import math
import random
import numpy as np

from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy.editor import (
    VideoFileClip,
    ImageClip,
    AudioFileClip,
    CompositeVideoClip,
    concatenate_videoclips,
    ColorClip,
    vfx,
    afx
)

# ===============================================================
# 1. PROJECT SETTINGS
# ===============================================================

WIDTH = 1920
HEIGHT = 1080
FPS = 30

OUTPUT = "INDIA_VS_USA_CINEMATIC_DOCUMENTARY.mp4"

VOICEOVER_PATH = "AUDIO/hindi_narration.mp3"
BACKGROUND_MUSIC = "AUDIO/cinematic_background_music.mp3"

FONT_PATH = "/System/Library/Fonts/Supplemental/Arial.ttf"
BOLD_FONT_PATH = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

random.seed(42)

# ===============================================================
# 2. MEDIA ASSETS
# Add your downloaded images and videos here.
# All descriptions are in English.
# ===============================================================

ASSETS = [

    {
        "type": "video",
        "path": "MEDIA/01_usa_flag.mp4",
        "description": "A cinematic aerial shot of the American flag waving dramatically against a blue sky. Slow-motion footage.",
        "headline": "TWO NATIONS",
        "subtitle": "TWO DIFFERENT JOURNEYS",
        "duration": 5
    },

    {
        "type": "image",
        "path": "MEDIA/02_america_1776.jpg",
        "description": "Historical painting of American independence in 1776, American revolutionaries and colonial-era flags. Dramatic cinematic composition.",
        "headline": "1776",
        "subtitle": "THE BIRTH OF AMERICAN INDEPENDENCE",
        "duration": 5
    },

    {
        "type": "video",
        "path": "MEDIA/03_india_freedom.mp4",
        "description": "Historical archival footage of India's independence in 1947, Indian national flag being raised, freedom celebrations and crowds.",
        "headline": "1947",
        "subtitle": "A NATION FINALLY FREE",
        "duration": 6
    },

    {
        "type": "image",
        "path": "MEDIA/04_american_military.jpg",
        "description": "Powerful cinematic photograph of modern American military aircraft carriers, fighter jets and military technology. Wide-angle composition.",
        "headline": "MILITARY POWER",
        "subtitle": "AMERICA'S GLOBAL INFLUENCE",
        "duration": 5
    },

    {
        "type": "video",
        "path": "MEDIA/05_american_technology.mp4",
        "description": "Futuristic American technology, Silicon Valley, advanced robotics, semiconductor manufacturing, modern skyscrapers and financial district aerial footage.",
        "headline": "TECHNOLOGY & ECONOMY",
        "subtitle": "A GLOBAL ECONOMIC POWERHOUSE",
        "duration": 5
    },

    {
        "type": "image",
        "path": "MEDIA/06_indian_civilization.jpg",
        "description": "Beautiful cinematic aerial photograph of ancient Indian temples, historical architecture, traditional Indian culture and heritage.",
        "headline": "AN ANCIENT CIVILIZATION",
        "subtitle": "THOUSANDS OF YEARS OF HISTORY",
        "duration": 5
    },

    {
        "type": "video",
        "path": "MEDIA/07_india_isro.mp4",
        "description": "Realistic footage of ISRO rocket launch, spacecraft travelling into space, Chandrayaan lunar mission and satellite technology.",
        "headline": "INDIA IN SPACE",
        "subtitle": "FROM EARTH TO THE MOON",
        "duration": 6
    },

    {
        "type": "video",
        "path": "MEDIA/08_india_ai.mp4",
        "description": "Modern Indian artificial intelligence research laboratories, computer scientists, advanced robotics, data centers, AI neural network visualizations and futuristic technology.",
        "headline": "THE AI REVOLUTION",
        "subtitle": "BUILDING THE FUTURE",
        "duration": 5
    },

    {
        "type": "video",
        "path": "MEDIA/09_india_future.mp4",
        "description": "Epic cinematic aerial footage of modern Indian cities, Mumbai skyline, New Delhi infrastructure, technology hubs, modern highways and India's national flag.",
        "headline": "A NEW GLOBAL POWER",
        "subtitle": "INDIA'S RISE ON THE WORLD STAGE",
        "duration": 6
    },

    {
        "type": "image",
        "path": "MEDIA/10_india_usa_final.jpg",
        "description": "Epic cinematic split composition showing the Indian flag on one side and American flag on the other, Earth visible in the background, dramatic lighting and global superpower rivalry.",
        "headline": "THE NEXT SUPERPOWER?",
        "subtitle": "CAN INDIA CHALLENGE AMERICA?",
        "duration": 7
    }

]


# ===============================================================
# 3. CINEMATIC COLOR GRADING
# ===============================================================

def cinematic_grade(frame):

    frame = frame.astype(np.float32)

    frame[:, :, 0] *= 1.08
    frame[:, :, 1] *= 1.02
    frame[:, :, 2] *= 1.10

    frame = (frame - 110) * 1.12 + 110

    frame = np.clip(frame, 0, 255)

    return frame.astype("uint8")


# ===============================================================
# 4. FONT SYSTEM
# ===============================================================

def get_font(size, bold=False):

    path = BOLD_FONT_PATH if bold else FONT_PATH

    try:
        return ImageFont.truetype(path, size)

    except:
        return ImageFont.load_default()


# ===============================================================
# 5. CINEMATIC TEXT GRAPHICS
# ===============================================================

def create_text_graphic(headline, subtitle):

    img = Image.new(
        "RGBA",
        (WIDTH, HEIGHT),
        (0, 0, 0, 0)
    )

    draw = ImageDraw.Draw(img)

    # Dark cinematic gradient panel

    for y in range(HEIGHT - 310, HEIGHT):

        alpha = int(
            170 * ((y - (HEIGHT - 310)) / 310)
        )

        draw.line(
            (0, y, WIDTH, y),
            fill=(0, 0, 0, alpha)
        )

    # Accent line

    draw.rectangle(
        (120, 805, 127, 950),
        fill=(0, 180, 255, 255)
    )

    # Main heading

    title_font = get_font(75, True)

    draw.text(
        (165, 815),
        headline,
        font=title_font,
        fill=(255, 255, 255, 255),
        stroke_width=1,
        stroke_fill=(0, 0, 0, 180)
    )

    # Subtitle

    subtitle_font = get_font(28)

    draw.text(
        (170, 915),
        subtitle,
        font=subtitle_font,
        fill=(0, 190, 255, 255)
    )

    # Documentary branding

    branding_font = get_font(20, True)

    draw.text(
        (WIDTH - 480, 60),
        "GLOBAL POWER | DOCUMENTARY",
        font=branding_font,
        fill=(255, 255, 255, 210)
    )

    return np.array(img)


# ===============================================================
# 6. CINEMATIC INTRO
# ===============================================================

def create_intro():

    duration = 4

    background = ColorClip(
        size=(WIDTH, HEIGHT),
        color=(5, 9, 20)
    ).set_duration(duration)

    def intro_graphics(t):

        img = Image.new(
            "RGBA",
            (WIDTH, HEIGHT),
            (0, 0, 0, 0)
        )

        draw = ImageDraw.Draw(img)

        progress = min(t / 2, 1)

        center = WIDTH // 2

        line_width = int(650 * progress)

        draw.line(
            (
                center - line_width,
                520,
                center + line_width,
                520
            ),
            fill=(0, 180, 255, 255),
            width=4
        )

        title_font = get_font(100, True)

        draw.text(
            (center, 400),
            "INDIA  VS  USA",
            font=title_font,
            anchor="mm",
            fill=(255, 255, 255, 255)
        )

        subtitle_font = get_font(30)

        draw.text(
            (center, 600),
            "THE BATTLE FOR GLOBAL SUPERPOWER",
            font=subtitle_font,
            anchor="mm",
            fill=(0, 190, 255, 255)
        )

        return np.array(img)

    graphics = ImageClip(
        intro_graphics,
        duration=duration
    )

    graphics = graphics.set_position("center")

    intro = CompositeVideoClip(
        [background, graphics],
        size=(WIDTH, HEIGHT)
    )

    return intro.fadein(1).fadeout(1)


# ===============================================================
# 7. IMAGE PROCESSING
# ===============================================================

def create_image_scene(path, duration):

    image = Image.open(path).convert("RGB")

    original_w, original_h = image.size

    scale = max(
        WIDTH / original_w,
        HEIGHT / original_h
    )

    image = image.resize(
        (
            int(original_w * scale),
            int(original_h * scale)
        ),
        Image.Resampling.LANCZOS
    )

    image = image.filter(
        ImageFilter.GaussianBlur(0.3)
    )

    image = np.array(image)

    clip = ImageClip(image).set_duration(duration)

    # Slow cinematic zoom

    clip = clip.resize(
        lambda t: 1.0 + 0.09 * (t / duration)
    )

    clip = clip.set_position("center")

    return clip


# ===============================================================
# 8. VIDEO PROCESSING
# ===============================================================

def create_video_scene(path, duration):

    source = VideoFileClip(path)

    source = source.without_audio()

    source = source.resize(
        height=HEIGHT
    )

    if source.w < WIDTH:

        source = source.resize(
            width=WIDTH
        )

    source = source.crop(
        x_center=source.w / 2,
        y_center=source.h / 2,
        width=WIDTH,
        height=HEIGHT
    )

    if source.duration >= duration:

        source = source.subclip(
            0,
            duration
        )

    else:

        source = source.loop(
            duration=duration
        )

    return source


# ===============================================================
# 9. MOTION GRAPHICS
# ===============================================================

def create_animated_lines(duration):

    def make_frame(t):

        img = Image.new(
            "RGBA",
            (WIDTH, HEIGHT),
            (0, 0, 0, 0)
        )

        draw = ImageDraw.Draw(img)

        progress = (t * 0.7) % 1

        x = int(progress * WIDTH)

        draw.line(
            (x, 0, x + 180, HEIGHT),
            fill=(0, 180, 255, 35),
            width=3
        )

        draw.line(
            (0, 150, WIDTH, 150),
            fill=(255, 255, 255, 20),
            width=1
        )

        draw.line(
            (0, HEIGHT - 120, WIDTH, HEIGHT - 120),
            fill=(255, 255, 255, 20),
            width=1
        )

        return np.array(img)

    return ImageClip(
        make_frame,
        duration=duration
    )


# ===============================================================
# 10. SCENE CREATION
# ===============================================================

def create_scene(scene, duration):

    path = scene["path"]

    if not os.path.exists(path):

        raise FileNotFoundError(
            f"Missing media: {path}\n"
            f"Required footage: {scene['description']}"
        )

    print("Processing:", path)

    if scene["type"] == "image":

        background = create_image_scene(
            path,
            duration
        )

    elif scene["type"] == "video":

        background = create_video_scene(
            path,
            duration
        )

    else:

        raise ValueError("Unknown media type")

    # Cinematic color grading

    background = background.fl_image(
        cinematic_grade
    )

    # Animated headline graphics

    graphic_image = create_text_graphic(
        scene["headline"],
        scene["subtitle"]
    )

    graphics = ImageClip(
        graphic_image,
        duration=duration
    )

    graphics = graphics.set_position(
        lambda t: (
            0,
            min(35, max(0, 35 - t * 35))
        )
    )

    # Motion graphic overlay

    animated_overlay = create_animated_lines(
        duration
    )

    # Scene composition

    final_scene = CompositeVideoClip(
        [
            background,
            animated_overlay,
            graphics
        ],
        size=(WIDTH, HEIGHT)
    )

    final_scene = final_scene.fadein(0.5)
    final_scene = final_scene.fadeout(0.5)

    return final_scene


# ===============================================================
# 11. DOCUMENTARY EDITING ENGINE
# ===============================================================

def build_documentary()