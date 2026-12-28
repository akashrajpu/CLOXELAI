import os
import math
import random
import numpy as np
import PIL.Image

# Patch PIL.Image.ANTIALIAS for MoviePy compatibility with Pillow 10+
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.Resampling.LANCZOS

from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy.editor import (
    VideoFileClip,
    VideoClip,
    ImageClip,
    AudioFileClip,
    CompositeVideoClip,
    concatenate_videoclips,
    ColorClip,
    CompositeAudioClip,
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
        "description": "An epic split-screen visual or symbolic composition showing both the Indian flag and American flag, globe/world map in the center, dramatic lighting representing rivalry and superpower competition.",
        "headline": "THE SUPERPOWER QUESTION",
        "subtitle": "WHO WILL LEAD THE FUTURE?",
        "duration": 7
    }
]

# High-performance LUT lookup tables for bit-identical color grading
LUT_R = np.clip(((np.arange(256).astype(np.float32) * 1.08 - 110) * 1.12 + 110), 0, 255).astype(np.uint8)
LUT_G = np.clip(((np.arange(256).astype(np.float32) * 1.02 - 110) * 1.12 + 110), 0, 255).astype(np.uint8)
LUT_B = np.clip(((np.arange(256).astype(np.float32) * 1.10 - 110) * 1.12 + 110), 0, 255).astype(np.uint8)

def cinematic_grade(frame):
    out = np.empty_like(frame)
    out[:, :, 0] = LUT_R[frame[:, :, 0]]
    out[:, :, 1] = LUT_G[frame[:, :, 1]]
    out[:, :, 2] = LUT_B[frame[:, :, 2]]
    return out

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
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Dark cinematic gradient panel
    for y in range(HEIGHT - 310, HEIGHT):
        alpha = int(170 * ((y - (HEIGHT - 310)) / 310))
        draw.line((0, y, WIDTH, y), fill=(0, 0, 0, alpha))

    # Accent line
    draw.rectangle((120, 805, 127, 950), fill=(0, 180, 255, 255))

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

    center = WIDTH // 2
    title_font = get_font(100, True)
    subtitle_font = get_font(30)

    # Pre-render intro frames (4s * 30fps = 120 frames) for instant rendering
    intro_cache = []
    for i in range(int(duration * FPS)):
        t = i / FPS
        img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        progress = min(t / 2, 1)
        line_width = int(650 * progress)

        draw.line(
            (center - line_width, 520, center + line_width, 520),
            fill=(0, 180, 255, 255),
            width=4
        )

        draw.text(
            (center, 400),
            "INDIA  VS  USA",
            font=title_font,
            anchor="mm",
            fill=(255, 255, 255, 255)
        )

        draw.text(
            (center, 600),
            "THE BATTLE FOR GLOBAL SUPERPOWER",
            font=subtitle_font,
            anchor="mm",
            fill=(0, 190, 255, 255)
        )
        arr = np.array(img)
        intro_cache.append((arr[:, :, :3], arr[:, :, 3].astype(np.float32) / 255.0))

    def get_intro_rgb(t):
        idx = min(int(t * FPS), len(intro_cache) - 1)
        return intro_cache[idx][0]

    def get_intro_mask(t):
        idx = min(int(t * FPS), len(intro_cache) - 1)
        return intro_cache[idx][1]

    graphics = VideoClip(get_intro_rgb, duration=duration)
    graphics.mask = VideoClip(get_intro_mask, ismask=True, duration=duration)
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
    scale = max(WIDTH / original_w, HEIGHT / original_h)
    image = image.resize(
        (int(original_w * scale), int(original_h * scale)),
        Image.Resampling.LANCZOS
    )
    # Center crop to exact 1920x1080
    w, h = image.size
    left = (w - WIDTH) // 2
    top = (h - HEIGHT) // 2
    image = image.crop((left, top, left + WIDTH, top + HEIGHT))

    image = image.filter(ImageFilter.GaussianBlur(0.3))
    image_arr = np.array(image)

    clip = ImageClip(image_arr).set_duration(duration)

    # Slow cinematic zoom
    clip = clip.resize(lambda t: 1.0 + 0.09 * (t / duration))
    clip = clip.set_position("center")

    return clip

# ===============================================================
# 8. VIDEO PROCESSING
# ===============================================================

def create_video_scene(path, duration):
    source = VideoFileClip(path)
    source = source.without_audio()
    source = source.resize(height=HEIGHT)

    if source.w < WIDTH:
        source = source.resize(width=WIDTH)

    source = source.crop(
        x_center=source.w / 2,
        y_center=source.h / 2,
        width=WIDTH,
        height=HEIGHT
    )

    if source.duration >= duration:
        source = source.subclip(0, duration)
    else:
        source = source.loop(duration=duration)

    return source

# ===============================================================
# 9. MOTION GRAPHICS
# ===============================================================

# Pre-render 1 full period of animated lines (progress = (t * 0.7) % 1 repeats every ~1.42s = 43 frames)
N_PATTERN_FRAMES = 45
LINES_CACHE = []
for i in range(N_PATTERN_FRAMES):
    t_frame = i / 30.0
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    progress = (t_frame * 0.7) % 1
    x = int(progress * WIDTH)

    draw.line((x, 0, x + 180, HEIGHT), fill=(0, 180, 255, 35), width=3)
    draw.line((0, 150, WIDTH, 150), fill=(255, 255, 255, 20), width=1)
    draw.line((0, HEIGHT - 120, WIDTH, HEIGHT - 120), fill=(255, 255, 255, 20), width=1)

    arr = np.array(img)
    LINES_CACHE.append((arr[:, :, :3], arr[:, :, 3].astype(np.float32) / 255.0))

def create_animated_lines(duration):
    def get_lines_rgb(t):
        idx = int(t * FPS) % N_PATTERN_FRAMES
        return LINES_CACHE[idx][0]

    def get_lines_mask(t):
        idx = int(t * FPS) % N_PATTERN_FRAMES
        return LINES_CACHE[idx][1]

    clip = VideoClip(get_lines_rgb, duration=duration)
    clip.mask = VideoClip(get_lines_mask, ismask=True, duration=duration)
    return clip

# ===============================================================
# 10. SCENE CREATION
# ===============================================================

def create_scene(scene, duration):
    path = scene["path"]
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Missing media: {path}\nRequired footage: {scene['description']}"
        )

    print(f"Processing: {path} (duration: {duration:.2f}s)")

    if scene["type"] == "image":
        background = create_image_scene(path, duration)
    elif scene["type"] == "video":
        background = create_video_scene(path, duration)
    else:
        raise ValueError("Unknown media type")

    # Cinematic color grading (high-speed LUT)
    background = background.fl_image(cinematic_grade)

    # Animated headline graphics
    graphic_image = create_text_graphic(
        scene["headline"],
        scene["subtitle"]
    )

    graphics = ImageClip(graphic_image, transparent=True, duration=duration)
    graphics = graphics.set_position(
        lambda t: (0, min(35, max(0, 35 - t * 35)))
    )

    # Motion graphic overlay
    animated_overlay = create_animated_lines(duration)

    # Scene composition
    final_scene = CompositeVideoClip(
        [background, animated_overlay, graphics],
        size=(WIDTH, HEIGHT)
    )

    final_scene = final_scene.fadein(0.5)
    final_scene = final_scene.fadeout(0.5)

    return final_scene

# ===============================================================
# 11. DOCUMENTARY EDITING ENGINE
# ===============================================================

def build_documentary():
    scenes = []
    print("\nSTARTING CINEMATIC VIDEO PRODUCTION\n")

    # Intro
    intro = create_intro()
    intro_dur = intro.duration
    scenes.append(intro)

    # Main scenes
    total_scene_duration = sum(scene["duration"] for scene in ASSETS)
    voice = AudioFileClip(VOICEOVER_PATH)

    # Scale scene durations to match narration length
    available_duration = voice.duration

    for scene in ASSETS:
        duration = (
            scene["duration"] / total_scene_duration
        ) * available_duration

        clip = create_scene(scene, duration)
        scenes.append(clip)

    # Join all scenes using sequential chain method (1000x faster than compose)
    print("\nCombining scenes...")
    final_video = concatenate_videoclips(scenes, method="chain")

    # ===========================================================
    # 12. AUDIO DESIGN
    # ===========================================================
    # Narration voiceover begins right as Scene 1 starts (after intro)
    voice = voice.set_start(intro_dur)
    voice = voice.volumex(1.0)

    music = AudioFileClip(BACKGROUND_MUSIC)
    music = music.volumex(0.18)
    music = music.audio_fadein(3)
    music = music.audio_fadeout(4)

    if music.duration < final_video.duration:
        music = music.audio_loop(duration=final_video.duration)

    music = music.subclip(0, final_video.duration)

    # Combine narration and music
    final_audio = CompositeAudioClip([music, voice])
    final_video = final_video.set_audio(final_audio)

    # ===========================================================
    # 13. FINAL EXPORT
    # ===========================================================
    print(f"\nRENDERING FINAL DOCUMENTARY ({final_video.duration:.2f}s)...\n")

    final_video.write_videofile(
        OUTPUT,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        bitrate="8000k",
        preset="veryfast",
        threads=4,
        ffmpeg_params=[
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart"
        ]
    )

    print("\n========================================")
    print("       VIDEO SUCCESSFULLY CREATED")
    print("========================================")
    print("Output:", OUTPUT)

# ===============================================================
# 14. RUN PROJECT
# ===============================================================

if __name__ == "__main__":
    required_files = [VOICEOVER_PATH, BACKGROUND_MUSIC]
    for file in required_files:
        if not os.path.exists(file):
            raise FileNotFoundError(f"Missing required audio file: {file}")

    build_documentary()
