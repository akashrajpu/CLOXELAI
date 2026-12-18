"""
after_effects_song_engine.py - Hybrid Self-Learning After Effects Music Video Engine
===================================================================================
Triggered when User selects '🎶 After Effect Song' in Ultra mode.

Combines:
1. Self-learning Sentiment + Keyword Vault (`ae_code_vault.py` / `ae_code_library.json`):
   - Retrieves proven Python AE renderers matching the song/lyric sentiment
     (e.g. `aggressive_hiphop`, `romantic_love`, `sad_heartbreak`, `royal_warrior`,
      `hustle_motivational`, `party_banger`, `uk_drill_street`, `legacy_tribute`).
2. Gemini AI Custom Code Synthesizer:
   - Learns from retrieved vault examples and repo primitives to code NEW bespoke
     Python `fx_*` scene functions tailored to the current song's sentiment & lyrics.
   - AST-validates + live-renders a test frame for every AI function before accepting it,
     then stores verified functions back into `ae_code_library.json` (with GitHub sync).
3. Battle-tested Repo Primitives:
   - `motion_ae_runtime.py` (`create_bg_canvas`, `frame_photo_card`, `draw_highlighter_headline`, ...)
   - `collage_cutout_engine.py` (`create_collage_canvas`, `draw_concentric_framing_arcs`, ...)
   - `color_anime_engine.py` (`draw_dynamic_viewfinder_reticles`, `draw_planetary_halo_ring`, ...)
   - `glsl_transitions.py` (`render_glsl_transition_frame` bridges between scenes)
   - `vfx_overlays/` (FootageCrate Film Burn / Sparks subtle screen overlays)
4. Strictly Enforced Creative Rules:
   - ALWAYS open with live video (`0s..~10s`, zero AE cutout at start).
   - ZERO beat bounce / white strobe flashing (smooth easing & drift only).
   - Animated Left <-> Right giant background text layered behind every cutout.
   - Pixel-locked `live-to-freeze` cutout transitions where live clips end.
   - Safe margin-clamped synced subtitles (English / Devanagari / Gurmukhi).
"""

import os
import re
import ast
import sys
import math
import time
import glob
import json
import uuid
import shutil
import subprocess
from typing import Any, Callable, Dict, List, Optional, Tuple

import requests
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont, ImageOps

import motion_ae_runtime as mae
import collage_cutout_engine as cce
import color_anime_engine as cae
import glsl_transitions as glsl_fx
from ae_code_vault import (
    classify_song_sentiment,
    lookup_sentiment_ae_fx,
    store_song_ae_fx_code,
)

REPO_DIR = os.path.dirname(os.path.abspath(__file__))

GEMINI_MODELS_PRIORITY = [
    "gemini-3-flash-preview",
    "gemini-flash-latest",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
    "gemini-pro-latest",
]

_FONT_CACHE: Dict[Tuple[int, bool, bool, bool], ImageFont.ImageFont] = {}
_SANDBOX_CACHE: Dict[Any, Any] = {}


def _has_devanagari(txt: str) -> bool:
    return bool(re.search(r"[\u0900-\u097F]", txt or ""))


def _has_gurmukhi(txt: str) -> bool:
    return bool(re.search(r"[\u0A00-\u0A7F]", txt or ""))


def load_song_font(
    size: int = 40,
    condensed: bool = False,
    text_sample: str = "",
) -> ImageFont.ImageFont:
    size = max(12, int(size))
    is_hi = _has_devanagari(text_sample)
    is_pa = _has_gurmukhi(text_sample)
    key = (size, condensed, is_hi, is_pa)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    fonts_dir = os.path.join(REPO_DIR, "fonts")
    if is_pa:
        candidates = [
            "/System/Library/Fonts/MuktaMahee.ttc",
            "/System/Library/Fonts/Kohinoor.ttc",
            "/System/Library/Fonts/Supplemental/Gurmukhi Sangam MN.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansGurmukhi-Bold.ttf",
            os.path.join(fonts_dir, "Arial.ttf"),
        ]
    elif is_hi:
        candidates = [
            "/System/Library/Fonts/Kohinoor.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
            os.path.join(fonts_dir, "NotoSansDevanagari-Bold.ttf"),
            os.path.join(fonts_dir, "Mukta-Bold.ttf"),
            os.path.join(fonts_dir, "Arial.ttf"),
        ]
    elif condensed:
        candidates = [
            "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf",
            "/System/Library/Fonts/Supplemental/Impact.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            os.path.join(fonts_dir, "CarbonBlock.ttf"),
            os.path.join(fonts_dir, "Arial.ttf"),
        ]
    else:
        candidates = [
            "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            os.path.join(fonts_dir, "Inter.ttf"),
            os.path.join(fonts_dir, "Arial.ttf"),
        ]

    for fp in candidates:
        if fp and os.path.exists(fp):
            try:
                fnt = ImageFont.truetype(fp, size)
                _FONT_CACHE[key] = fnt
                return fnt
            except Exception:
                pass
    try:
        fnt = mae.load_font(size, "condensed" if condensed else "bold", is_hindi=is_hi)
    except Exception:
        fnt = ImageFont.load_default()
    _FONT_CACHE[key] = fnt
    return fnt


def build_repo_adapter() -> Dict[str, Any]:
    """Uniform repo primitive toolkit injected into every stored & Gemini-coded FX renderer."""
    def _reticles(canvas, cx, cy, size=300, accent=(0, 240, 255), t=0.0, **kwargs):
        acc = kwargs.get("accent_rgb3", accent)
        w, h = canvas.size
        draw = ImageDraw.Draw(canvas, "RGBA")
        cae.draw_dynamic_viewfinder_reticles(draw, w, h, {"primary_neon": (*acc[:3], 255), "is_dark": True}, t, 2.0)

    def _halo(canvas, cx, cy, radius=260, accent=(0, 240, 255), t=0.0, **kwargs):
        acc = kwargs.get("accent_rgb3", accent)
        rad = kwargs.get("base_radius", radius)
        draw = ImageDraw.Draw(canvas, "RGBA")
        cae.draw_planetary_halo_ring(draw, (int(cx), int(cy)), int(rad), {"primary_neon": (*acc[:3], 255), "is_dark": True}, 1.0, t)

    def _spotlight_bg(w, h, accent=(0, 240, 255), **kwargs):
        acc = kwargs.get("accent_rgb3", accent)
        base = mae.create_bg_canvas(w, h, "dark_cosmic", tuple(acc[:3]))
        draw = ImageDraw.Draw(base, "RGBA")
        cae.draw_spotlight_horizon_bg(draw, w, h, {"glow_rgb": tuple(acc[:3])}, t=0.5)
        return base

    def _pedestal_bg(w, h, accent=(212, 175, 55), **kwargs):
        acc = kwargs.get("accent_rgb3", accent)
        base = mae.create_bg_canvas(w, h, "museum_gallery", tuple(acc[:3]))
        draw = ImageDraw.Draw(base, "RGBA")
        cae.draw_heritage_pedestal_bg(draw, w, h, t=0.5)
        return base

    def _tape(w, h, color_name="red"):
        return cae.get_paper_tape_sprite(w=int(w), h=int(h), color_name=color_name)

    def _concentric_arcs(draw, center_xy, base_radius=240, scale_factor=1.0, is_dark_bg=True, **kwargs):
        rad = kwargs.get("radius", base_radius)
        sc = kwargs.get("scale", scale_factor)
        if "is_dark" in kwargs:
            is_dark_bg = bool(kwargs["is_dark"])
        return cce.draw_concentric_framing_arcs(draw, center_xy, int(rad), scale_factor=float(sc), is_dark_bg=is_dark_bg)

    return {
        "create_bg_canvas": mae.create_bg_canvas,
        "create_collage_canvas": cce.create_collage_canvas,
        "frame_photo_card": mae.frame_photo_card,
        "create_shadow": mae.create_shadow,
        "draw_highlighter_headline": mae.draw_highlighter_headline,
        "draw_year_badge": mae.draw_year_badge,
        "draw_callout_pointer": mae.draw_callout_pointer,
        "draw_concentric_framing_arcs": _concentric_arcs,
        "draw_curved_callout_arrow": cce.draw_curved_callout_arrow,
        "draw_dynamic_viewfinder_reticles": _reticles,
        "draw_planetary_halo_ring": _halo,
        "draw_spotlight_horizon_bg": _spotlight_bg,
        "draw_heritage_pedestal_bg": _pedestal_bg,
        "get_paper_tape_sprite": _tape,
        "load_font": load_song_font,
        "apply_color_filter": mae.apply_color_filter,
    }


def _shared_fx_preamble() -> str:
    return '''import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps

_STATIC_CACHE = {}

def _paste_rgba(dst, fg, x, y):
    if fg.mode != "RGBA":
        fg = fg.convert("RGBA")
    dw, dh = dst.size
    fw, fh = fg.size
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(dw, int(x) + fw), min(dh, int(y) + fh)
    if x1 <= x0 or y1 <= y0:
        return
    sx0, sy0 = x0 - int(x), y0 - int(y)
    dst.alpha_composite(fg.crop((sx0, sy0, sx0 + (x1 - x0), sy0 + (y1 - y0))), (x0, y0))

def _fit_hero(cut_rgba, target_h, key_prefix=""):
    cw, ch = cut_rgba.size
    sc = float(target_h) / float(max(1, ch))
    hw, hh = max(1, int(cw * sc)), max(1, int(ch * sc))
    ck = (id(cut_rgba), hw, hh, key_prefix)
    if ck in _STATIC_CACHE:
        return _STATIC_CACHE[ck]
    if len(_STATIC_CACHE) > 256:
        _STATIC_CACHE.clear()
    hero = cut_rgba.resize((hw, hh), Image.Resampling.LANCZOS)
    _STATIC_CACHE[ck] = hero
    return hero
'''


def _compile_and_test_fx(
    fn_name: str,
    code_str: str,
    repo: Dict[str, Any],
) -> Optional[Callable]:
    """
    AST-validates and dry-runs a Python AE scene renderer on a synthetic frame.
    Returns compiled callable on success, or None if invalid/unsafe/crashes.
    """
    try:
        ast.parse(code_str)
        ns: Dict[str, Any] = {
            "math": math,
            "np": np,
            "Image": Image,
            "ImageDraw": ImageDraw,
            "ImageFilter": ImageFilter,
            "ImageEnhance": ImageEnhance,
            "ImageOps": ImageOps,
        }
        # Always inject shared fast helpers first so generated code never hits missing _STATIC_CACHE/_fit_hero
        exec(_shared_fx_preamble(), ns)
        exec(code_str, ns)
        fn = ns.get(fn_name)
        if not callable(fn):
            return None

        # Dry-run safety test at 640x360 across BOTH normal and empty lyric/text inputs
        dummy_cut = Image.new("RGBA", (180, 260), (220, 180, 140, 255))
        dummy_raw = Image.new("RGB", (320, 180), (40, 60, 90))
        t0 = time.time()
        out = fn(640, 360, 0.8, 0.45, dummy_cut, dummy_raw, "TEST", "HEADLINE", "2026", "Sample lyric", 1, repo)
        out2 = fn(640, 360, 0.2, 0.0, dummy_cut, dummy_raw, "HERO", "TITLE", "2026", "", 2, repo)
        dt = time.time() - t0
        if not isinstance(out, Image.Image) or out.size != (640, 360) or not isinstance(out2, Image.Image):
            return None
        if dt > 1.25:
            print(f"⚠️ [AE Learning] Skipping slow generated function '{fn_name}' ({dt:.2f}s dry-run)")
            return None
        return fn
    except Exception as e:
        print(f"⚠️ [AE Learning] Rejecting invalid FX '{fn_name}': {e}")
        return None


def _split_top_level_fx_functions(code_str: str) -> List[Tuple[str, str]]:
    """Extracts each top-level `def fx_...` source block cleanly using Python AST."""
    results: List[Tuple[str, str]] = []
    try:
        tree = ast.parse(code_str)
        lines = code_str.splitlines()
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("fx_"):
                src = "\n".join(lines[node.lineno - 1:node.end_lineno])
                results.append((node.name, src))
    except Exception:
        pass
    return results


def _generate_fresh_sentiment_fx_via_gemini(
    song_title: str,
    singer: str,
    sentiment: str,
    lyrics_summary: str,
    vault_examples: List[Dict[str, Any]],
    repo: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """
    Calls Gemini to learn from stored sentiment vault functions and synthesize 4 fresh,
    non-repetitive Python `fx_*` scene functions tailored to this exact song & sentiment.
    """
    try:
        from dotenv import load_dotenv
        for env_f in ("config.env", ".env"):
            p = os.path.join(REPO_DIR, env_f)
            if os.path.exists(p):
                load_dotenv(p)
    except Exception:
        pass

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or os.getenv("AI_API_KEY")
    if not api_key:
        print("ℹ️ [AE Learning] No GEMINI_API_KEY available; using stored sentiment vault FX.")
        return []

    ex_snippets = []
    for ex in vault_examples[:2]:
        code_body = str(ex.get("python_code", ""))
        def_idx = code_body.find(f"def {ex.get('fn_name')}")
        if def_idx >= 0:
            ex_snippets.append(f"# Stored Learned Example ({ex.get('sentiment')}):\n{code_body[def_idx:def_idx+1400]}")
    learned_ref = "\n\n".join(ex_snippets) if ex_snippets else "# No prior examples yet."

    prompt = f"""You are a Senior After Effects Python Motion Graphics Architect.
We are crafting a music video for:
- Song: "{song_title}"
- Artist: "{singer}"
- Detected Sentiment: "{sentiment}"
- Key Lyrics / Themes:
{lyrics_summary[:1200]}

LEARN FROM PREVIOUS STORED CODE IN OUR VAULT (reuse proven repo helpers & fast caching patterns, NEVER copy these identically — invent 4 BRAND-NEW visual concepts tailored to "{sentiment}"!):
{learned_ref}

Helpers ALREADY available inside `repo` dict (PAY ATTENTION TO RETURN VALUES!):
- `canvas = repo["create_bg_canvas"](w, h, bg_style, accent_rgb3)` -> returns SINGLE `PIL.Image` RGBA (NEVER unpack!)
- `canvas, palette = repo["create_collage_canvas"](w, h, palette_name)` -> returns 2-tuple `(PIL.Image RGBA, dict)`
- `repo["draw_heritage_pedestal_bg"](w, h, accent_rgb3)` -> returns SINGLE `PIL.Image` RGBA (NEVER unpack!)
- `repo["draw_spotlight_horizon_bg"](w, h, accent_rgb3)` -> returns SINGLE `PIL.Image` RGBA (NEVER unpack!)
- `repo["frame_photo_card"](photo_rgb, frame_style, max_w, max_h)` (`"polaroid"|"antique_gold"|"torn_paper"`) -> returns `PIL.Image`
- `repo["create_shadow"](rgba_img, offset=(12,16), blur=12, opacity=0.45)` -> returns `PIL.Image`
- `repo["draw_highlighter_headline"](canvas, headline, kicker, highlight_word, accent_rgb3, t, is_dark)` -> in-place
- `repo["draw_year_badge"](canvas, year, accent_rgb3, t)` -> in-place
- `repo["draw_callout_pointer"](canvas, label, target_xy, accent_rgb3, t, is_dark)` -> in-place
- `repo["draw_concentric_framing_arcs"](draw, center_xy, radius, scale_factor=1.0, is_dark_bg=True)` -> in-place on `draw`
- `repo["draw_curved_callout_arrow"](draw, start_pt, end_pt, rgba4, width=4, curvature=0.25, has_head=True, has_bead=True)` -> in-place on `draw`
- `repo["draw_dynamic_viewfinder_reticles"](canvas, cx, cy, size, accent_rgb3, t)` -> in-place
- `repo["draw_planetary_halo_ring"](canvas, cx, cy, radius, accent_rgb3, t)` -> in-place
- `repo["get_paper_tape_sprite"](w, h, color_name)` (`"red"|"yellow"|"cream"`) -> returns `PIL.Image`
- `repo["load_font"](size, condensed=False)` -> returns `ImageFont`
- `repo["apply_color_filter"](rgb_np_uint8, filter_name)` -> returns `np.ndarray` uint8

Predefined helper functions in scope: `_paste_rgba(dst, fg, x, y)`, `_fit_hero(cut_rgba, target_h, key_prefix="")`, `_STATIC_CACHE`.

REQUIREMENTS FOR YOUR 4 NEW `fx_*` FUNCTIONS:
1. Exact signature:
   `def fx_<unique_short_name>(w, h, t, p, cut_rgba, raw_rgb, bg_text, headline, year, lyric, seed, repo):`
2. Return `canvas.convert("RGB")` of exact size `(w, h)`.
3. Tailor colors, typography, overlays, shapes, and mood specifically to sentiment `"{sentiment}"` (e.g., if romantic -> warm bokeh hearts/rose petals/film frames/watercolor wash; if sad -> rain streaks/monochrome fog/cracked glass/lonely spotlight; if aggressive/hiphop -> brutalist concrete/cyber radar/neon split/chrome steel; if royal_warrior -> gold shields/torch sparks/scroll banners; if party -> disco laser beams/prism spectrum!).
4. Background giant `bg_text` MUST drift horizontally Left<->Right (`drift = (p - 0.5) * 280 * (-1 if seed % 2 == 0 else 1)`) BEHIND the cutout (`cut_rgba`).
5. ZERO beat strobe / white flash / negative alpha_composite errors (ALWAYS use `_paste_rgba(canvas, fg, x, y)`!).
6. PROVEN LEARNED STYLE RULES FROM PAST BUILDS (CRITICAL):
   - NEVER clip character heads/sides on cutouts; ALWAYS keep Z-depth (`bg_text`, ribbons, and stars rendered BEHIND `cut_rgba` so faces stay 100% clear!).
   - When using non-BG-removed movie stills (`raw_rgb`), render them as COMPACT BORDERLESS floating cards (`~56%` size with soft sine-feathered alpha edges inside the sky canvas — zero harsh frames, zero full-screen stretch).
   - Vertical monochrome/sepia filter sweeps MUST glide slowly ONLY ONCE (`1x` via `0.5 - 0.5*cos(pi*p)`) Left -> Right across `p` (never 3-4 rapid loops).
   - Orbs/3D moons MUST drift smoothly & monotonically Left->Right or Right->Left (`p` curve), never jittering or snapping.
   - Keep transitions soft and natural without jarring whole-screen slide cuts.
   - Change scenes briskly on EVERY new lyric line (never hold the exact same scene/still across 3-4 consecutive lines; rotate templates, palettes & photo stills constantly!).
7. Fast execution (< 50ms/frame): cache heavy static paper/photo frames in `_STATIC_CACHE`, NO nested `for x in range(w): for y in range(h):` pixel loops! Pass 3-tuple RGB `(r,g,b)` to `repo` tint functions (NEVER 4-tuple RGBA to `accent`).
8. Output RAW PYTHON CODE ONLY (starting directly with `def fx_...`), defining 4 distinct `def fx_...` functions plus a metadata dict `FX_METADATA = {{"fx_...": {{"mood_tags": [...], "scene_cues": [...], "keywords": [...]}}}}`. No markdown fences!"""

    for model in GEMINI_MODELS_PRIORITY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            print(f"🤖 [AE Song Gemini] Generating fresh '{sentiment}' AE scenes via {model}...")
            r = requests.post(
                url,
                json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.45, "maxOutputTokens": 24576}},
                timeout=(20.0, 300.0),
            )
            if r.status_code != 200:
                print(f"   ⚠️ {model} HTTP {r.status_code}")
                continue
            raw_txt = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            m = re.search(r"```(?:python)?\s*(.*?)```", raw_txt, flags=re.S)
            clean_code = m.group(1).strip() if m else raw_txt

            fns = _split_top_level_fx_functions(clean_code)
            meta_map: Dict[str, Any] = {}
            try:
                meta_ns: Dict[str, Any] = {}
                exec(compile(clean_code, "<gemini_meta>", "exec"), {"math": math, "np": np, "Image": Image, "ImageDraw": ImageDraw, "ImageFilter": ImageFilter, "ImageEnhance": ImageEnhance, "ImageOps": ImageOps, "_paste_rgba": lambda *a: None, "_fit_hero": lambda *a: None, "_STATIC_CACHE": {}}, meta_ns)
                meta_map = meta_ns.get("FX_METADATA") or {}
            except Exception:
                pass

            validated = []
            for fn_name, fn_src in fns:
                compiled_fn = _compile_and_test_fx(fn_name, fn_src, repo)
                if compiled_fn is not None:
                    fmeta = meta_map.get(fn_name, {}) if isinstance(meta_map, dict) else {}
                    validated.append({
                        "fn_name": fn_name,
                        "fn": compiled_fn,
                        "sentiment": sentiment,
                        "mood_tags": fmeta.get("mood_tags", [sentiment]),
                        "scene_cues": fmeta.get("scene_cues", []),
                        "keywords": fmeta.get("keywords", [song_title, sentiment]),
                        "python_code": _shared_fx_preamble() + "\n" + fn_src,
                    })
            if validated:
                print(f"✅ [AE Song Gemini] Validated {len(validated)} new '{sentiment}' AE scenes via {model}!")
                return validated
        except Exception as e:
            print(f"   ⚠️ {model} error: {e}")

    return []


def prepare_fx_pool_for_song(
    song_title: str,
    singer: str,
    lyrics_lines: List[str],
    song_mood: str = "",
) -> Tuple[str, Dict[str, Dict[str, Any]]]:
    """
    Builds the active FX renderer pool for a song:
    1. Classifies sentiment (`aggressive_hiphop`, `romantic_love`, `sad_heartbreak`, etc.).
    2. Loads matching stored Python FX from `ae_code_vault`.
    3. Synthesizes up to 4 fresh bespoke FX functions via Gemini (using vault memory as few-shot).
    4. Persists newly learned valid FX back into `ae_code_library.json` (and GitHub).
    Returns `(primary_sentiment, {fn_name: {"fn": callable, "sentiment": str, ...}})`.
    """
    repo = build_repo_adapter()
    lyrics_summary = "\n".join(lyrics_lines[:24])
    primary_sentiment, _ = classify_song_sentiment(lyrics_summary, song_title, singer, song_mood)
    print(f"🧠 [AE Song Engine] Detected song sentiment: '{primary_sentiment}' | Loading learned vault FX...")

    stored = lookup_sentiment_ae_fx(primary_sentiment, lyrics_summary, limit=8, include_other_sentiments=True)
    pool: Dict[str, Dict[str, Any]] = {}

    # 1. Generate brand-new song-specific FX learned from vault + store back
    fresh_list = _generate_fresh_sentiment_fx_via_gemini(
        song_title, singer, primary_sentiment, lyrics_summary, stored, repo
    )
    if fresh_list:
        for item in fresh_list:
            pool[item["fn_name"]] = item
        store_song_ae_fx_code(song_title, singer, primary_sentiment, fresh_list, async_push=True)

    # 2. Supplement cleanly with proven sentiment-matched FX from vault so every song has 6-8 distinct looks
    for rec in stored:
        fn_name = rec.get("fn_name", "")
        if fn_name in pool:
            continue
        fn = _compile_and_test_fx(fn_name, rec.get("python_code", ""), repo)
        if fn is not None:
            pool[fn_name] = {
                "fn_name": fn_name,
                "fn": fn,
                "sentiment": rec.get("sentiment", primary_sentiment),
                "mood_tags": rec.get("mood_tags", []),
            }
        if len(pool) >= 8:
            break

    print(f"🎨 [AE Song Engine] Active hybrid FX pool ({len(pool)} distinct renderers): {list(pool.keys())}")
    return primary_sentiment, pool


def _probe_duration(path: str) -> float:
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path],
            stderr=subprocess.DEVNULL,
        ).decode().strip()
        return max(0.0, float(out))
    except Exception:
        return 0.0


def _download_music_video_clips(song_title: str, singer: str, song_url: str, target_dir: str) -> List[str]:
    """Downloads 1-2 clean HD music/live videos for live cinema & AI cutout extraction."""
    clips_dir = os.path.join(target_dir, "ae_song_clips")
    os.makedirs(clips_dir, exist_ok=True)
    downloaded: List[str] = []

    queries = []
    if song_url and ("youtube.com" in song_url or "youtu.be" in song_url):
        queries.append(song_url)
    base_q = f"{song_title} {singer}".strip() or "official music video"
    queries.append(f"ytsearch1:{base_q} official music video")
    if singer:
        queries.append(f"ytsearch1:{singer} cinematic music video 4k")

    for i, q in enumerate(queries[:2]):
        out_tpl = os.path.join(clips_dir, f"mv_{i}.mp4")
        if os.path.exists(out_tpl) and os.path.getsize(out_tpl) > 200_000:
            downloaded.append(out_tpl)
            continue
        cmd = [
            "yt-dlp",
            "--no-playlist",
            "-f", "bestvideo[height<=720][ext=mp4]/best[height<=720][ext=mp4]/best[height<=720]",
            "--merge-output-format", "mp4",
            "--max-filesize", "60M",
            "-o", out_tpl,
            q,
        ]
        try:
            subprocess.run(cmd, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if os.path.exists(out_tpl) and os.path.getsize(out_tpl) > 200_000:
                downloaded.append(out_tpl)
        except Exception as e:
            print(f"⚠️ [AE Song Clips] Download skip for '{q}': {e}")
    return downloaded


def _extract_cutout_assets_from_videos(
    clip_paths: List[str],
    out_dir: str,
    target_size: Tuple[int, int],
    max_assets: int = 8,
    singer: str = "",
    sentiment: str = "",
    allow_web_fallback: bool = True,
    min_luma: float = 26.0,
    min_box_fill: float = 0.24,
) -> List[Tuple[str, float, Image.Image, Image.Image]]:
    """
    Samples candidate frames from downloaded live clips (plus Pinterest portrait fallback for
    low-light videos) and removes backgrounds via `bg_remover`.
    """
    os.makedirs(out_dir, exist_ok=True)
    w, h = target_size
    results: List[Tuple[str, float, Image.Image, Image.Image]] = []

    remove_fn = None
    try:
        from bg_remover import remove_background
        remove_fn = remove_background
    except Exception:
        try:
            from bg_remover import remove_background_pro
            remove_fn = remove_background_pro
        except Exception:
            remove_fn = None

    def _try_cutout(raw_im: Image.Image, tag: str, src_ref: str, ts_val: float) -> bool:
        if float(np.mean(np.array(raw_im))) < min_luma:
            return False
        cut_im = remove_fn(raw_im) if remove_fn else raw_im.convert("RGBA")
        if isinstance(cut_im, str) and os.path.exists(cut_im):
            cut_im = Image.open(cut_im).convert("RGBA")
        elif isinstance(cut_im, Image.Image):
            cut_im = cut_im.convert("RGBA")
        else:
            return False

        alpha_arr = np.array(cut_im.split()[3])
        fg_ratio = float(np.mean(alpha_arr > 128))
        # Reject full-frame landscapes/backdrops (isolated subject cutouts occupy 8%..48% and stay clear of all 4 edges)
        if fg_ratio < 0.08 or fg_ratio > 0.48:
            return False
        border_fg = np.concatenate([
            alpha_arr[0:6, :].ravel(),
            alpha_arr[-6:, :].ravel(),
            alpha_arr[:, 0:6].ravel(),
            alpha_arr[:, -6:].ravel(),
        ])
        if float(np.mean(border_fg > 128)) > 0.22:
            return False
        bbox = cut_im.split()[3].getbbox()
        if not bbox:
            return False
        cut_im = cut_im.crop(bbox)
        cw, ch = cut_im.size
        box_fill = float(np.mean(np.array(cut_im.split()[3]) > 128))
        if cw < raw_im.width * 0.14 or ch < raw_im.height * 0.25 or cw > raw_im.width * 0.85 or box_fill < min_box_fill:
            return False
        cut_p = os.path.join(out_dir, f"cut_{len(results)}_{tag}.png")
        cut_im.save(cut_p)
        results.append((src_ref, ts_val, cut_im, raw_im))
        return True

    seen_sizes = set()
    for cpath in clip_paths:
        if not os.path.exists(cpath):
            continue
        fsize = os.path.getsize(cpath)
        if fsize in seen_sizes:
            continue
        seen_sizes.add(fsize)
        dur = _probe_duration(cpath)
        if dur < 8.0:
            continue
        for f in (0.12, 0.22, 0.34, 0.48, 0.62, 0.78):
            if len(results) >= max_assets:
                break
            ts = round(dur * f, 2)
            raw_p = os.path.join(out_dir, f"vraw_{len(results)}_{int(ts)}.jpg")
            try:
                subprocess.run([
                    "ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", cpath,
                    "-frames:v", "1", "-vf", f"crop=iw*0.92:ih*0.84:iw*0.04:ih*0.08,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                    "-q:v", "2", raw_p,
                ], check=True, timeout=20)
                if os.path.exists(raw_p):
                    _try_cutout(Image.open(raw_p).convert("RGB"), f"vid_{int(ts)}", cpath, ts)
            except Exception:
                continue

    # Only fetch external portrait fallback when explicitly allowed and video yielded < 2 clean cutouts
    if allow_web_fallback and len(results) < 2:
        pin_dir = os.path.join(out_dir, "pinterest_portraits")
        os.makedirs(pin_dir, exist_ok=True)
        sent_theme = {
            "hustle_motivational": "athletic boxer fighter athlete portrait dramatic lighting",
            "aggressive_hiphop": "rapper hip hop artist dark sunglasses studio portrait",
            "romantic_love": "indian romantic couple aesthetic portrait golden hour",
            "sad_heartbreak": "lonely person silhouette rain emotional portrait aesthetic",
            "royal_warrior": "royal indian king warrior silhouette epic gold portrait",
        }.get(sentiment, "music artist singer portrait studio lighting")
        queries = [q for q in (f"{singer} singer portrait photography" if singer else "", sent_theme) if q]
        pin_paths: List[str] = []
        try:
            from pinterest_downloader import fetch_pinterest_photos_via_gallery_dl
            for q in queries:
                if len(pin_paths) >= 6:
                    break
                got = fetch_pinterest_photos_via_gallery_dl(q, limit=4, output_dir=pin_dir, orientation="any")
                pin_paths.extend(got or [])
        except Exception:
            pass
        if not pin_paths:
            try:
                from web_image_fetcher import fetch_web_image
                for qi, q in enumerate(queries):
                    sp = os.path.join(pin_dir, f"web_{qi}.jpg")
                    if fetch_web_image(q, sp, orientation="portrait"):
                        pin_paths.append(sp)
            except Exception:
                pass
        for pi, pp in enumerate(pin_paths):
            if len(results) >= max_assets:
                break
            try:
                raw_im = Image.open(pp).convert("RGB")
                raw_fit = ImageOps.fit(raw_im, (w, h))
                _try_cutout(raw_fit, f"pin_{pi}", pp, 0.0)
            except Exception:
                continue

    return results


def _decode_live_segment(clip_path: str, start_sec: float, src_dur: float, target_frames: int, w: int, h: int, fps: int) -> List[Image.Image]:
    vf = f"fps={fps},crop=iw*0.92:ih*0.84:iw*0.04:ih*0.08,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    try:
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error",
            "-ss", f"{max(0.0, start_sec):.2f}", "-t", f"{src_dur + 0.35:.2f}",
            "-i", clip_path, "-vf", vf,
            "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
        ], timeout=45)
    except Exception:
        return [Image.new("RGB", (w, h), (16, 18, 22))] * target_frames

    fb = w * h * 3
    cnt = len(raw) // fb
    if cnt <= 0:
        return [Image.new("RGB", (w, h), (16, 18, 22))] * target_frames
    src = [Image.fromarray(np.frombuffer(raw[i * fb:(i + 1) * fb], dtype=np.uint8).reshape((h, w, 3))) for i in range(cnt)]
    out = []
    for i in range(target_frames):
        pos = (i / max(1, target_frames - 1)) * (len(src) - 1)
        out.append(src[int(round(pos))])
    return out


def _draw_clamped_subtitle(canvas: Image.Image, lyric: str, local_t: float, w: int, h: int) -> Image.Image:
    if not lyric or not lyric.strip():
        return canvas
    alpha = int(255 * min(1.0, max(0.0, local_t / 0.25)))
    if alpha <= 8:
        return canvas
    if canvas.mode != "RGBA":
        canvas = canvas.convert("RGBA")
    d = ImageDraw.Draw(canvas, "RGBA")
    txt = lyric.strip()
    if not _has_devanagari(txt) and not _has_gurmukhi(txt):
        txt = txt.upper()

    f_sz = max(18, int(min(w, h) * 0.038))
    fnt = load_song_font(f_sz, condensed=False, text_sample=txt)
    bb = d.textbbox((0, 0), txt, font=fnt)
    tw = bb[2] - bb[0]
    max_w = int(w * 0.88)
    while tw > max_w and f_sz > 14:
        f_sz -= 2
        fnt = load_song_font(f_sz, condensed=False, text_sample=txt)
        bb = d.textbbox((0, 0), txt, font=fnt)
        tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    cx, cy = w // 2, int(h - max(42, h * 0.072))
    px, py = 20, 9
    d.rounded_rectangle(
        [cx - tw // 2 - px, cy - th // 2 - py, cx + tw // 2 + px, cy + th // 2 + py],
        radius=11,
        fill=(10, 12, 16, int(188 * (alpha / 255.0))),
        outline=(245, 195, 55, int(195 * (alpha / 255.0))),
        width=2,
    )
    d.text((cx + 2, cy + 2), txt, font=fnt, fill=(0, 0, 0, int(210 * (alpha / 255.0))), anchor="mm")
    d.text((cx, cy), txt, font=fnt, fill=(255, 252, 242, alpha), anchor="mm")
    return canvas


def _pick_bg_keyword(lyric_text: str, sentiment: str, song_title: str) -> str:
    words = [w for w in re.findall(r"[a-zA-Z0-9']+", lyric_text or "") if len(w) >= 3]
    stop = {"the", "and", "for", "with", "this", "that", "you", "all", "are", "was"}
    clean = [w.upper() for w in words if w.lower() not in stop]
    if clean:
        return " ".join(clean[:2])[:14]
    sent_words = sentiment.upper().split("_")
    return sent_words[0] if sent_words else (song_title.upper()[:10] or "VIBES")


def _render_timeline_with_glsl_and_mux(
    timeline: List[Dict[str, Any]],
    total_frames: int,
    w: int,
    h: int,
    fps: int,
    render_seg_frame: Callable[[int, int], Image.Image],
    audio_path: Optional[str],
    job_dir: str,
    output_path: str,
    cancel_check_fn: Optional[Callable[[], bool]] = None,
) -> str:
    """Shared streaming FFmpeg encoder + 6-frame GLSL transition bridge + audio muxer."""
    tmp_vid = os.path.join(job_dir, "ae_editor_noaudio.mp4")
    enc = subprocess.Popen([
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        tmp_vid,
    ], stdin=subprocess.PIPE)

    bounds = []
    for i, s in enumerate(timeline):
        fs = int(round(s["start"] * fps))
        fe = total_frames if i == len(timeline) - 1 else int(round(s["end"] * fps))
        bounds.append((i, fs, fe))

    cur_idx = 0
    bridge_n = 6
    for f_abs in range(total_frames):
        if cancel_check_fn and f_abs % 48 == 0 and cancel_check_fn():
            enc.kill()
            return ""
        while cur_idx < len(bounds) - 1 and f_abs >= bounds[cur_idx][2]:
            cur_idx += 1
        si, fs, fe = bounds[cur_idx]
        sh_out = timeline[si].get("shader_out")
        if sh_out and si < len(bounds) - 1 and f_abs >= fe - bridge_n:
            prog = (f_abs - (fe - bridge_n) + 1) / float(bridge_n + 1)
            fr_arr = np.array(render_seg_frame(si, f_abs), dtype=np.uint8)
            to_arr = np.array(render_seg_frame(si + 1, fe), dtype=np.uint8)
            out_arr = glsl_fx.render_glsl_transition_frame(sh_out, fr_arr, to_arr, prog)
            enc.stdin.write(out_arr.tobytes())
        else:
            enc.stdin.write(render_seg_frame(si, f_abs).tobytes())

    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError("FFmpeg AE encode failed!")

    if audio_path and os.path.exists(audio_path) and os.path.getsize(audio_path) > 512:
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", tmp_vid, "-i", audio_path,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart", output_path,
        ], check=True)
    else:
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", tmp_vid, "-c:v", "copy", "-movflags", "+faststart", output_path,
        ], check=True)
    return output_path


def build_after_effects_song_video(
    req: Any,
    job_id: str,
    job_dir: str,
    output_path: str,
    cancel_check_fn: Optional[Callable[[], bool]] = None,
) -> str:
    """
    End-to-end production builder for Ultra '🎶 After Effect Song'.
    """
    from song_video_engine import download_youtube_song_audio, fetch_song_synced_lyrics

    aspect = getattr(req, "aspect_ratio", "16:9") or "16:9"
    if aspect == "9:16":
        w, h = 720, 1280
    elif aspect == "1:1":
        w, h = 720, 720
    else:
        w, h = 1280, 720
    fps = 24

    song_title = (getattr(req, "song_title", "") or getattr(req, "topic", "") or "Song").strip()
    singer = (getattr(req, "singer_name", "") or "").strip()
    song_url = (getattr(req, "song_url", "") or "").strip()
    song_mood = (getattr(req, "song_mood", "") or "").strip()
    req_dur = int(getattr(req, "duration", 0) or 0)
    src_type = getattr(req, "song_source_type", "url") or "url"
    up_audio = getattr(req, "uploaded_audio_path", None) or getattr(req, "song_audio_file", None)

    print(f"\n🎬 [AFTER EFFECT SONG ENGINE] Job={job_id} | Song='{song_title}' | Artist='{singer}' | Size={w}x{h}")

    # 1. Master Audio & Optional Copyright Shield
    audio_res = download_youtube_song_audio(
        source_type=src_type, song_url=song_url, singer_name=singer, song_title=song_title,
        uploaded_audio_path=up_audio, target_dir=job_dir, desired_duration=req_dur, song_mood=song_mood,
    )
    raw_audio = audio_res.get("audio_path")
    if not raw_audio or not os.path.exists(raw_audio):
        raise RuntimeError(f"Could not download/load song audio for '{song_title}'")
    actual_dur = float(audio_res.get("duration") or 60.0)
    exact_title = (audio_res.get("title") or song_title).strip()
    exact_singer = (audio_res.get("singer") or singer).strip()

    master_audio = os.path.join(job_dir, "ae_song_mastered.mp3")
    # Preserve natural 1.0x studio tempo/pitch by default (small pitch shifts do not stop Content ID)
    dur_scale = 1.0
    eff_audio = raw_audio
    if getattr(req, "enable_copyright_shield", False):
        shield_speed = 1.036
        try:
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-i", raw_audio,
                "-af", f"asetrate=44100*{shield_speed},aresample=44100,bass=g=1.2,treble=g=0.8,extrastereo=m=1.15",
                "-b:a", "192k", master_audio,
            ], check=True, timeout=60)
            eff_audio = master_audio
            dur_scale = shield_speed
        except Exception:
            eff_audio = raw_audio
            dur_scale = 1.0

    total_dur = float(req_dur) if req_dur > 0 else min(280.0, max(15.0, _probe_duration(eff_audio) or actual_dur))
    total_frames = max(24, int(round(total_dur * fps)))

    # 2. Synced Lyrics (use song_video_engine + direct LRCLIB fallback if sparse)
    lyrics_res, _ = fetch_song_synced_lyrics(exact_title, exact_singer, int(total_dur), audio_path=eff_audio, song_mood=song_mood)
    lyric_events: List[Tuple[float, float, str]] = []
    for item in (lyrics_res or []):
        st = float(item.get("start_time", item.get("start", 0.0))) / dur_scale
        en = float(item.get("end_time", item.get("end", st + 3.5))) / dur_scale
        txt = str(item.get("text", "")).strip()
        if txt and st < total_dur:
            lyric_events.append((st, min(total_dur, max(st + 1.5, en)), txt))

    if len(lyric_events) < 5:
        try:
            clean_q_title = re.sub(r"[\(\[\{].*?[\)\]\}]", "", exact_title).strip()
            lrc_r = requests.get(
                "https://lrclib.net/api/search",
                params={"track_name": clean_q_title, "artist_name": exact_singer},
                timeout=10,
            )
            if lrc_r.status_code == 200:
                cands = [c for c in lrc_r.json() if c.get("syncedLyrics")]
                if cands:
                    best = min(cands, key=lambda c: abs(float(c.get("duration") or total_dur) - total_dur))
                    parsed: List[Tuple[float, str]] = []
                    for line in str(best["syncedLyrics"]).splitlines():
                        m = re.match(r"\[(\d+):(\d+\.\d+)\]\s*(.*)", line.strip())
                        if m and m.group(3).strip():
                            ts = (int(m.group(1)) * 60 + float(m.group(2))) / dur_scale
                            if ts < total_dur:
                                parsed.append((ts, m.group(3).strip()))
                    if len(parsed) >= 5:
                        lyric_events = []
                        for k, (ts, ltxt) in enumerate(parsed):
                            nxt = parsed[k + 1][0] if k + 1 < len(parsed) else total_dur
                            lyric_events.append((ts, min(total_dur, max(ts + 1.2, nxt - 0.05)), ltxt))
                        print(f"🎤 [AE Song Lyrics] Loaded {len(lyric_events)} synced LRC lines from LRCLIB for '{clean_q_title}'!")
        except Exception as e_lrc:
            print(f"⚠️ [AE Song Lyrics] LRCLIB fallback notice: {e_lrc}")

    if not lyric_events:
        # Fallback clean spaced title cues
        lyric_events = [(0.5, total_dur, exact_title)]

    # 3. Sentiment + Self-Learning FX Pool (Vault Lookup + Gemini Generation + Vault Store)
    primary_sent, fx_pool = prepare_fx_pool_for_song(
        exact_title, exact_singer, [x[2] for x in lyric_events], song_mood
    )
    if not fx_pool:
        raise RuntimeError("No valid AE Song FX functions available from Vault or Gemini!")

    # 4. Live Video Clips + Cutout Assets
    clip_paths = _download_music_video_clips(exact_title, exact_singer, song_url, job_dir)
    cutouts_dir = os.path.join(job_dir, "ae_song_cutouts")
    cutout_assets = _extract_cutout_assets_from_videos(
        clip_paths, cutouts_dir, (w, h), max_assets=8, singer=exact_singer, sentiment=primary_sent
    )
    if not cutout_assets:
        # Clean studio fallback portrait image from raw cover/frame if video cutout unavailable
        fb_raw = Image.new("RGB", (w, h), (24, 28, 36))
        fb_cut = Image.new("RGBA", (w // 2, int(h * 0.7)), (45, 55, 70, 255))
        cutout_assets = [(clip_paths[0] if clip_paths else "", 2.0, fb_cut, fb_raw)]

    # 5. Dynamic Choreography Plan: ALWAYS open with live intro (~10-12s), then alternate Live & AI FX!
    intro_end = min(11.0, max(4.5, total_dur * 0.16))
    timeline: List[Dict[str, Any]] = []
    if clip_paths:
        timeline.append({
            "type": "live_intro",
            "start": 0.0,
            "end": intro_end,
            "clip": clip_paths[0],
            "clip_t": max(2.0, min(15.0, _probe_duration(clip_paths[0]) * 0.12)),
        })
        cursor = intro_end
    else:
        cursor = 0.0

    fx_names = list(fx_pool.keys())
    shaders = ["glich_vhs.glsl", "color_panels.glsl", "light_coloring.glsl", "click_photo.glsl", "smoke.glsl"]
    step_idx = 0
    while cursor < total_dur - 0.5:
        seg_len = min(8.5, max(4.5, (total_dur - cursor)))
        if total_dur - (cursor + seg_len) < 3.5:
            seg_len = total_dur - cursor
        seg_end = min(total_dur, cursor + seg_len)

        # Interleave live performance cut every 3rd segment (never opening AE without live footage first)
        is_live_slice = bool(clip_paths) and (step_idx % 3 == 2) and (seg_end < total_dur - 2.0)
        mid_t = 0.5 * (cursor + seg_end)
        seg_lyrics = [t[2] for t in lyric_events if t[0] <= mid_t <= t[1]] or [lyric_events[min(len(lyric_events) - 1, step_idx)][2]]
        line = seg_lyrics[0]
        sent_here, _ = classify_song_sentiment(line, exact_title, exact_singer, song_mood)

        if is_live_slice:
            cp = clip_paths[step_idx % len(clip_paths)]
            cdur = max(10.0, _probe_duration(cp))
            c_st = min(cdur - 4.0, max(1.5, ((step_idx * 17.3) % max(4.0, cdur - 6.0))))
            timeline.append({
                "type": "live",
                "start": cursor,
                "end": seg_end,
                "clip": cp,
                "clip_t": c_st,
                "kw": _pick_bg_keyword(line, sent_here, exact_title),
                "lyric": line,
                "shader_out": None,
            })
        else:
            # Prefer FX whose sentiment matches this exact lyric line!
            matching_fx = [fn for fn, info in fx_pool.items() if info.get("sentiment") == sent_here]
            choices = matching_fx if matching_fx else fx_names
            chosen_fn = choices[step_idx % len(choices)]
            # Never repeat same FX twice consecutively
            if timeline and timeline[-1].get("fx") == chosen_fn and len(fx_names) > 1:
                chosen_fn = fx_names[(fx_names.index(chosen_fn) + 1) % len(fx_names)]

            asset_rec = cutout_assets[step_idx % len(cutout_assets)]
            inset_rec = cutout_assets[(step_idx + 1) % len(cutout_assets)]
            timeline.append({
                "type": "ai_ae",
                "start": cursor,
                "end": seg_end,
                "fx": chosen_fn,
                "cut": asset_rec[2],
                "inset": inset_rec[3],
                "bg_text": _pick_bg_keyword(line, sent_here, exact_title),
                "headline": line[:38] if not (_has_devanagari(line) or _has_gurmukhi(line)) else exact_title[:28],
                "year": exact_singer[:12] or "AE STUDIO",
                "lyric": line,
                "freeze": bool(timeline and timeline[-1]["type"] in ("live_intro", "live")),
                "shader_out": shaders[step_idx % len(shaders)] if seg_end < total_dur - 1.0 else None,
            })
        cursor = seg_end
        step_idx += 1

    # 6. Decode live clip segments & render frames cleanly
    repo = build_repo_adapter()
    live_frames: Dict[int, List[Image.Image]] = {}
    for idx, seg in enumerate(timeline):
        nf = max(1, int(round(seg["end"] * fps)) - int(round(seg["start"] * fps)))
        if seg["type"] in ("live_intro", "live"):
            live_frames[idx] = _decode_live_segment(seg["clip"], seg["clip_t"], seg["end"] - seg["start"], nf, w, h, fps)

    def render_seg_frame(idx: int, f_abs: int) -> Image.Image:
        seg = timeline[idx]
        f0 = int(round(seg["start"] * fps))
        f_idx = min(max(0, f_abs - f0), max(0, int(round(seg["end"] * fps)) - f0 - 1))
        local_t = f_idx / float(fps)
        seg_dur = max(0.2, seg["end"] - seg["start"])
        p = min(1.0, max(0.0, local_t / seg_dur))

        # Active LRC subtitle aligned cleanly to exact frame time
        t_abs = f_abs / float(fps)
        active_lyric = ""
        for lst, len_t, ltxt in lyric_events:
            if lst <= t_abs <= len_t:
                active_lyric = ltxt
                break
        if not active_lyric:
            active_lyric = seg.get("lyric", "")

        if seg["type"] == "live_intro":
            im = live_frames[idx][f_idx].convert("RGBA")
            d = ImageDraw.Draw(im, "RGBA")
            f_big = load_song_font(max(24, int(min(w, h) * 0.065)), condensed=False, text_sample=exact_title)
            f_sm = load_song_font(max(16, int(min(w, h) * 0.036)), condensed=False, text_sample=exact_singer)
            u = 1.0 - math.pow(1.0 - min(1.0, local_t / 0.8), 3)
            fade = min(1.0, max(0.0, (seg_dur - local_t) / 0.6))
            a = int(255 * u * fade)
            d.text((w // 2 + 2, int(h * 0.78) + 2), exact_title.upper()[:28], font=f_big, fill=(0, 0, 0, int(a * 0.8)), anchor="mm")
            d.text((w // 2, int(h * 0.78)), exact_title.upper()[:28], font=f_big, fill=(255, 255, 255, a), anchor="mm")
            if exact_singer:
                d.text((w // 2, int(h * 0.86)), exact_singer.upper()[:34], font=f_sm, fill=(246, 192, 48, a), anchor="mm")
            return im.convert("RGB")

        if seg["type"] == "live":
            im = live_frames[idx][f_idx]
            return _draw_clamped_subtitle(im, active_lyric, local_t, w, h).convert("RGB")

        fn_entry = fx_pool[seg["fx"]]
        im = None
        for cand_entry in [fn_entry] + [v for k, v in fx_pool.items() if k != seg["fx"]]:
            try:
                im = cand_entry["fn"](
                    w, h, local_t, p, seg["cut"], seg["inset"],
                    seg["bg_text"], seg["headline"], seg["year"], "", idx + 1, repo,
                )
                break
            except Exception:
                continue
        if im is None:
            im = seg["inset"].resize((w, h))

        if seg.get("freeze") and local_t < 0.50 and (idx - 1) in live_frames:
            wipe_u = 1.0 - math.pow(1.0 - min(1.0, local_t / 0.50), 4)
            prev_end = np.array(live_frames[idx - 1][-1], dtype=np.float32)
            curr_arr = np.array(im, dtype=np.float32)
            cut_x = int(wipe_u * w)
            mask = np.zeros((h, w, 1), dtype=np.float32)
            mask[:, cut_x:, 0] = 1.0 - wipe_u
            im = Image.fromarray(np.clip(curr_arr * (1.0 - mask) + prev_end * mask, 0, 255).astype(np.uint8))

        im = _draw_clamped_subtitle(im, active_lyric, local_t, w, h)
        return im.convert("RGB")

    # 7. Pipe Video Stream -> FFmpeg & Mux Master Audio
    _render_timeline_with_glsl_and_mux(
        timeline=timeline,
        total_frames=total_frames,
        w=w,
        h=h,
        fps=fps,
        render_seg_frame=render_seg_frame,
        audio_path=eff_audio,
        job_dir=job_dir,
        output_path=output_path,
        cancel_check_fn=cancel_check_fn,
    )
    if output_path and os.path.exists(output_path):
        print(f"🎉 [AFTER EFFECT SONG] Rendered {output_path} ({os.path.getsize(output_path)} bytes)")
    return output_path


def _probe_video_streams(path: str) -> Tuple[float, bool]:
    """Returns `(duration_seconds, has_audio_stream)` for a user-uploaded video."""
    dur = _probe_duration(path)
    has_audio = False
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type", "-of", "csv=p=0", path],
            stderr=subprocess.DEVNULL,
        ).decode().strip()
        has_audio = bool(out)
    except Exception:
        has_audio = False
    return dur, has_audio


def _decode_vfx_burn_overlay(w: int, h: int, fps: int) -> List[np.ndarray]:
    vfx_path = os.path.join(REPO_DIR, "vfx_overlays", "FootageCrate-Film_Burn_Overlay_2-LQ.mov")
    if not os.path.exists(vfx_path):
        return []
    try:
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-t", "2.5", "-i", vfx_path,
            "-vf", f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
        ], timeout=25)
        fb = w * h * 3
        cnt = len(raw) // fb
        return [np.frombuffer(raw[i * fb:(i + 1) * fb], dtype=np.uint8).reshape((h, w, 3)).copy() for i in range(cnt)]
    except Exception:
        return []


def _render_live_ae_hud_overlay(
    frame_rgb: Image.Image,
    repo: Dict[str, Any],
    headline: str,
    kicker: str,
    badge: str,
    bg_word: str,
    local_t: float,
    seg_dur: float,
    w: int,
    h: int,
    accent: Tuple[int, int, int],
    seed: int,
) -> Image.Image:
    """
    Upgrades live uploaded footage cleanly with After Effects HUD/grading/typography/polaroid
    overlays when keeping the full motion shot (or when no isolated cutout is used).
    """
    p = min(1.0, max(0.0, local_t / max(0.2, seg_dur)))
    # Smooth 1.0 -> 1.045 camera push (zero beat strobe)
    sc = 1.0 + 0.045 * p
    nw, nh = int(w * sc), int(h * sc)
    zoomed = frame_rgb.resize((nw, nh), Image.Resampling.BILINEAR)
    x0, y0 = (nw - w) // 2, (nh - h) // 2
    cropped = zoomed.crop((x0, y0, x0 + w, y0 + h))

    # Subtle contrast + cinematic LUT
    arr = repo["apply_color_filter"](np.array(cropped, dtype=np.uint8), "teal_orange" if seed % 2 == 0 else "warm_epic")
    canvas = Image.fromarray(arr).convert("RGBA")

    # Dark top vignette gradient strip for crisp editorial headline readability
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad, "RGBA")
    for gy in range(0, int(h * 0.24)):
        a = int(125 * (1.0 - gy / max(1.0, h * 0.24)))
        gd.line([(0, gy), (w, gy)], fill=(8, 10, 14, a))
    canvas = Image.alpha_composite(canvas, grad)

    if seed % 3 == 0:
        repo["draw_dynamic_viewfinder_reticles"](canvas, w // 2, h // 2, min(w, h) // 2, accent, local_t)
    else:
        if seed % 3 == 1 and local_t > 0.25:
            snap = cropped.resize((int(w * 0.22), int(h * 0.24)), Image.Resampling.LANCZOS)
            card = repo["frame_photo_card"](snap, "polaroid", int(w * 0.25), int(h * 0.30)).rotate(-5, expand=True, resample=Image.Resampling.BICUBIC)
            cx_pos = w - card.size[0] - 28
            cy_pos = int(h * 0.22)
            canvas.alpha_composite(card, (max(0, cx_pos), max(0, cy_pos)))
        if headline:
            repo["draw_highlighter_headline"](canvas, headline, kicker or "AE AI EDIT", headline.split()[0] if headline.split() else "", accent, local_t, True)
        if badge:
            repo["draw_year_badge"](canvas, badge, accent, local_t)
    return canvas.convert("RGB")


def build_after_effects_video_edit(
    req: Any,
    job_id: str,
    job_dir: str,
    output_path: str,
    cancel_check_fn: Optional[Callable[[], bool]] = None,
) -> str:
    """
    Production AI After Effects Editor for User-Uploaded Videos:
    1. Takes user's uploaded video (`req.uploaded_video_path`) preserving its authentic audio track.
    2. Classifies video sentiment/vibe (`req.topic`, `req.song_mood`, `req.full_script`).
    3. Queries `ae_code_vault` + synthesizes fresh Gemini Python AE FX functions and stores new
       verified functions back into `ae_code_library.json` (with GitHub sync).
    4. Alternates smooth Live HUD/graded user clips, Pixel-Locked `Live-to-Freeze` transitions,
       clean AI Cutout AE scenes (only when sharp cutouts exist!), FootageCrate film burns,
       and GLSL shader transitions (`glich_vhs`, `color_panels`, `light_coloring`, `smoke`).
    """
    src_vid = getattr(req, "uploaded_video_path", None) or getattr(req, "phonk_bg_image_path", None)
    if not src_vid or not os.path.exists(src_vid):
        raise RuntimeError("No uploaded video file found! Please upload your video before generating.")

    aspect = getattr(req, "aspect_ratio", "16:9") or "16:9"
    if aspect == "9:16":
        w, h = 720, 1280
    elif aspect == "1:1":
        w, h = 720, 720
    else:
        w, h = 1280, 720
    fps = 24

    vid_dur, has_audio = _probe_video_streams(src_vid)
    if vid_dur <= 0.5:
        raise RuntimeError("Uploaded video duration could not be read or file is empty.")

    req_dur = int(getattr(req, "duration", 0) or 0)
    total_dur = min(vid_dur, float(req_dur)) if req_dur > 0 else min(vid_dur, 240.0)
    total_frames = max(24, int(round(total_dur * fps)))

    topic_txt = (getattr(req, "topic", "") or getattr(req, "song_title", "") or "Cinematic Highlight").strip()
    mood_txt = (getattr(req, "song_mood", "") or "hustle").strip()
    script_txt = (getattr(req, "full_script", "") or getattr(req, "song_lyrics", "") or "").strip()
    cue_lines = [l.strip() for l in script_txt.splitlines() if l.strip()] or [topic_txt, f"{mood_txt} edit", "After Effects AI"]

    print(f"\n🎬 [AFTER EFFECT VIDEO EDITOR] Job={job_id} | Source='{os.path.basename(src_vid)}' ({vid_dur:.1f}s -> target {total_dur:.1f}s) | Topic='{topic_txt}' | Mood='{mood_txt}'")

    # 1. Audio Track: Keep User's Original Video Audio (or fallback subtle BG music if video is silent)
    audio_out = os.path.join(job_dir, "user_video_audio.aac")
    eff_audio: Optional[str] = None
    if has_audio:
        try:
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-i", src_vid, "-t", f"{total_dur:.2f}",
                "-vn", "-c:a", "aac", "-b:a", "192k", audio_out,
            ], check=True, timeout=60)
            if os.path.exists(audio_out) and os.path.getsize(audio_out) > 512:
                eff_audio = audio_out
        except Exception:
            eff_audio = None

    if eff_audio is None:
        bg_name = getattr(req, "bg_music", "") or ""
        for cand_dir in ("bg_music", "AUDIO"):
            cand_p = os.path.join(REPO_DIR, cand_dir, os.path.basename(bg_name)) if bg_name else ""
            if cand_p and os.path.exists(cand_p):
                eff_audio = cand_p
                break

    # 2. Sentiment + Self-Learning FX Pool (Vault + Gemini + Persist)
    primary_sent, fx_pool = prepare_fx_pool_for_song(topic_txt, "Creator Edit", cue_lines, mood_txt)
    if not fx_pool:
        raise RuntimeError("No AE FX renderers available from Vault or Gemini!")

    # 3. Extract ONLY crisp cutouts directly from user's own uploaded video (never inject foreign web images)
    cutouts_dir = os.path.join(job_dir, "user_vid_cutouts")
    cutout_assets = _extract_cutout_assets_from_videos(
        [src_vid], cutouts_dir, (w, h), max_assets=6, singer="", sentiment=primary_sent,
        allow_web_fallback=False, min_luma=36.0, min_box_fill=0.28,
    )
    print(f"✂️ [AE Video Editor] Clean subject cutouts from user video: {len(cutout_assets)}")

    # 4. Build Timeline Editing User's Actual Footage 1:1 (Live Intro -> Live HUD / AE Cutout Inserts)
    intro_len = min(4.2, max(1.8, total_dur * 0.16))
    timeline: List[Dict[str, Any]] = [{
        "type": "live_intro",
        "start": 0.0,
        "end": intro_len,
        "clip": src_vid,
        "clip_t": 0.0,
        "shader_out": None,
    }]

    fx_names = list(fx_pool.keys())
    shaders = ["glich_vhs.glsl", "color_panels.glsl", "light_coloring.glsl", "click_photo.glsl", "smoke.glsl"]
    accents = [(255, 200, 45), (0, 235, 255), (244, 63, 94), (168, 85, 247), (34, 197, 94)]

    cursor = intro_len
    step = 0
    while cursor < total_dur - 0.3:
        seg_len = min(5.5, max(2.8, total_dur - cursor))
        if total_dur - (cursor + seg_len) < 2.2:
            seg_len = total_dur - cursor
        seg_end = min(total_dur, cursor + seg_len)
        cue = cue_lines[step % len(cue_lines)]
        use_cutout_ae = bool(cutout_assets) and (step % 2 == 0)

        if use_cutout_ae:
            # Prefer a cutout near this timestamp so freeze transition feels continuous
            nearest = min(cutout_assets, key=lambda rec: abs(rec[1] - cursor))
            inset_rec = cutout_assets[(step + 1) % len(cutout_assets)]
            chosen_fn = fx_names[step % len(fx_names)]
            timeline.append({
                "type": "ai_ae",
                "start": cursor,
                "end": seg_end,
                "fx": chosen_fn,
                "cut": nearest[2],
                "inset": inset_rec[3],
                "bg_text": _pick_bg_keyword(cue, primary_sent, topic_txt),
                "headline": cue[:34] if len(cue) > 3 else topic_txt[:28],
                "year": mood_txt.upper()[:10] or "EDIT",
                "caption": cue if script_txt else "",
                "freeze": bool(timeline and timeline[-1]["type"] in ("live_intro", "live_hud")),
                "shader_out": shaders[step % len(shaders)] if seg_end < total_dur - 0.8 else None,
            })
        else:
            timeline.append({
                "type": "live_hud",
                "start": cursor,
                "end": seg_end,
                "clip": src_vid,
                "clip_t": cursor,
                "headline": cue[:34] if (script_txt or step == 1) else "",
                "kicker": primary_sent.replace("_", " ").upper()[:22],
                "badge": f"{int(cursor):02d}S" if step % 2 == 1 else "",
                "bg_word": _pick_bg_keyword(cue, primary_sent, topic_txt),
                "caption": cue if script_txt else "",
                "accent": accents[step % len(accents)],
                "vfx_burn": (step % 3 == 1),
                "shader_out": shaders[step % len(shaders)] if seg_end < total_dur - 0.8 else None,
            })
        cursor = seg_end
        step += 1

    # 5. Decode live segments + subtle film burn overlay
    repo = build_repo_adapter()
    burn_frames = _decode_vfx_burn_overlay(w, h, fps)
    live_frames: Dict[int, List[Image.Image]] = {}
    for idx, seg in enumerate(timeline):
        nf = max(1, int(round(seg["end"] * fps)) - int(round(seg["start"] * fps)))
        if seg["type"] in ("live_intro", "live_hud"):
            live_frames[idx] = _decode_live_segment(seg["clip"], seg["clip_t"], seg["end"] - seg["start"], nf, w, h, fps)

    def render_editor_frame(idx: int, f_abs: int) -> Image.Image:
        seg = timeline[idx]
        f0 = int(round(seg["start"] * fps))
        f_idx = min(max(0, f_abs - f0), max(0, int(round(seg["end"] * fps)) - f0 - 1))
        local_t = f_idx / float(fps)
        seg_dur = max(0.2, seg["end"] - seg["start"])
        p = min(1.0, max(0.0, local_t / seg_dur))

        if seg["type"] == "live_intro":
            im = live_frames[idx][f_idx].convert("RGBA")
            d = ImageDraw.Draw(im, "RGBA")
            f_big = load_song_font(max(24, int(min(w, h) * 0.062)), condensed=False, text_sample=topic_txt)
            u = 1.0 - math.pow(1.0 - min(1.0, local_t / 0.7), 3)
            fade = min(1.0, max(0.0, (seg_dur - local_t) / 0.5))
            a = int(255 * u * fade)
            d.text((w // 2 + 2, int(h * 0.80) + 2), topic_txt.upper()[:30], font=f_big, fill=(0, 0, 0, int(a * 0.8)), anchor="mm")
            d.text((w // 2, int(h * 0.80)), topic_txt.upper()[:30], font=f_big, fill=(255, 255, 255, a), anchor="mm")
            return im.convert("RGB")

        if seg["type"] == "live_hud":
            base_im = live_frames[idx][f_idx]
            im = _render_live_ae_hud_overlay(
                base_im, repo, seg.get("headline", ""), seg.get("kicker", ""), seg.get("badge", ""),
                seg.get("bg_word", ""), local_t, seg_dur, w, h, seg["accent"], idx + 1,
            )
            if seg.get("vfx_burn") and burn_frames and local_t <= 2.2:
                bf = burn_frames[f_idx % len(burn_frames)].astype(np.float32)
                va = 0.34 * math.sin(min(1.0, local_t / 2.2) * math.pi)
                im = Image.fromarray(np.clip(np.array(im, dtype=np.float32) + bf * va, 0, 255).astype(np.uint8))
            if seg.get("caption"):
                im = _draw_clamped_subtitle(im, seg["caption"], local_t, w, h)
            return im.convert("RGB")

        fn_entry = fx_pool[seg["fx"]]
        im = None
        for cand in [fn_entry] + [v for k, v in fx_pool.items() if k != seg["fx"]]:
            try:
                im = cand["fn"](
                    w, h, local_t, p, seg["cut"], seg["inset"],
                    seg["bg_text"], seg["headline"], seg["year"], "", idx + 1, repo,
                )
                break
            except Exception:
                continue
        if im is None:
            im = seg["inset"].resize((w, h))

        if seg.get("freeze") and local_t < 0.45 and (idx - 1) in live_frames:
            wipe_u = 1.0 - math.pow(1.0 - min(1.0, local_t / 0.45), 4)
            prev_end = np.array(live_frames[idx - 1][-1], dtype=np.float32)
            curr_arr = np.array(im, dtype=np.float32)
            cut_x = int(wipe_u * w)
            mask = np.zeros((h, w, 1), dtype=np.float32)
            mask[:, cut_x:, 0] = 1.0 - wipe_u
            im = Image.fromarray(np.clip(curr_arr * (1.0 - mask) + prev_end * mask, 0, 255).astype(np.uint8))

        if seg.get("caption"):
            im = _draw_clamped_subtitle(im, seg["caption"], local_t, w, h)
        return im.convert("RGB")

    _render_timeline_with_glsl_and_mux(
        timeline=timeline,
        total_frames=total_frames,
        w=w,
        h=h,
        fps=fps,
        render_seg_frame=render_editor_frame,
        audio_path=eff_audio,
        job_dir=job_dir,
        output_path=output_path,
        cancel_check_fn=cancel_check_fn,
    )
    if output_path and os.path.exists(output_path):
        print(f"🎉 [AFTER EFFECT VIDEO EDITOR] Rendered {output_path} ({os.path.getsize(output_path)} bytes)")
    return output_path
