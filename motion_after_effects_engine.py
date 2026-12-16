"""
motion_after_effects_engine.py - Gemini-Coded After Effects Documentary Engine
==============================================================================
Workflow triggered when User selects '🎞️ Motion After Effects':
  1. Synthesize Voiceover narration per scene first -> measure exact scene durations.
  2. Call Google Gemini API with the full script, exact scene timings, and
     real After Effects documentary choreography guidelines (derived from
     Vane Motion, MotionVFXLab, Nitish Rajput, Videotrix, Vox, Johnny Harris).
     Gemini writes a complete, runnable Python script defining:
       - `ASSETS`: Exact required cutouts (BG-removed PNG), HD photos, and b-roll
         videos with descriptive Pinterest English search queries.
       - `SCENES`: Exact filter, camera zoom/dolly, background canvas, giant 3D text
         behind cutout, highlighter sweep, callouts, frames, SFX, and transitions.
       - `build_documentary()`: Entrypoint calling `render_documentary_from_plan`.
  3. AST-validate & save Gemini's generated Python code (`gemini_motion_ae_script.py`).
  4. Download every required asset from Pinterest / Pexels and run AI/Contour
     background removal for every `cutout` asset, saving files to the exact paths
     referenced in Gemini's code (with strict zero-duplicate hashing).
  5. Execute Gemini's Python script to produce the final rendered MP4!
"""

import os
import re
import ast
import gc
import time
import json
import uuid
import shutil
import random
import hashlib
import subprocess
from typing import Dict, Any, List, Tuple, Optional, Callable

import requests
from PIL import Image

from motion_ae_runtime import render_documentary_from_plan, release_memory

try:
    from dotenv import load_dotenv
    if os.path.exists("config.env"):
        load_dotenv("config.env")
    elif os.path.exists(".env"):
        load_dotenv(".env")
except Exception:
    pass


# ---------------------------------------------------------------------------
# 1. GEMINI API PYTHON CODE GENERATOR
# ---------------------------------------------------------------------------

GEMINI_MODELS_PRIORITY = [
    "gemini-2.5-flash",
    "gemini-3-flash-preview",
    "gemini-flash-latest",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-2.5-pro",
    "gemini-4-hydrogen",
    "gemini-pro-latest",
    "gemini-3.1-pro-preview",
]


def _build_gemini_prompt(
    topic: str,
    scenes_meta: List[Dict[str, Any]],
    target_size: Tuple[int, int],
    aspect_ratio: str,
    filter_style: str,
    media_dir: str,
) -> str:
    w, h = target_size
    scenes_json = json.dumps(
        [
            {
                "scene_index": idx,
                "duration": round(float(sc["duration"]), 2),
                "narration_text": sc["text"],
            }
            for idx, sc in enumerate(scenes_meta)
        ],
        ensure_ascii=False,
        indent=2,
    )

    orient_word = "vertical portrait 9:16" if h > w else ("square 1:1" if h == w else "widescreen landscape 16:9")

    vault_guidance = ""
    try:
        from ae_code_vault import get_blender_doc_prompt_context
        vault_guidance = get_blender_doc_prompt_context(topic=topic, scenes_meta=scenes_meta)
    except Exception:
        vault_guidance = ""

    return f"""You are a Senior Blender 3D & After Effects Documentary Director (expert in Dhruv Rathee, Professor Of How, Nitish Rajput, Vane Motion, and Johnny Harris documentary workflows).

I am giving you a complete spoken script broken into exact timed scenes for a {orient_word} ({w}x{h}) video on the topic: "{topic}".
User's preferred color tone hint: "{filter_style}".

SCENES & EXACT VOICEOVER DURATIONS:
{scenes_json}

{vault_guidance}

YOUR TASK:
Write a COMPLETE, CLEAN, ERROR-FREE, RUNNABLE Python script that defines:
1. `ASSETS`: A Python list of media assets required for EVERY scene, designed so our downloader can fetch them accurately from Pinterest (photos/cutouts) and Pinterest/Pexels (b-roll videos).
2. `SCENES`: A Python list of After Effects scene choreographies (one dict per scene, matching exact `scene_index`, `duration`, and `narration_text`).
3. `def build_documentary():` which calls `render_documentary_from_plan(...)`.

CRITICAL RULES FOR `ASSETS` (READ CAREFULLY):
- Every asset dict MUST have:
  - `"id"`: unique short string like `"a0_hero"`, `"a1_bg"`, `"a2_cutout_left"`, `"a2_cutout_right"`.
  - `"scene_index"`: int (`0` to `{len(scenes_meta)-1}`).
  - `"media_type"`: MUST be one of `"cutout"`, `"photo"`, or `"video"`:
    * Use `"cutout"` (transparent PNG via background removal!) whenever the narration mentions a person, leader, historical figure, monument, rocket, phone, flag, weapon, money, brain, globe, car, etc. whose cutout can pop in with spring bounce over giant background typography or a textured canvas! Path MUST end with `.png` inside `"{media_dir}/"`.
    * Use `"photo"` for historical scenes, archival paintings, newspapers, maps, cityscapes, or polaroid/framed evidence shots. Path MUST end with `.jpg` inside `"{media_dir}/"`.
    * Use `"video"` ONLY for true dynamic atmospheric b-roll (e.g., rocket liftoff, city drone flight, ocean/warship, crowd waving flag, server room). Use `"video"` selectively on 25-35% of scenes; use `"cutout"` + `"photo"` on 65-75% of scenes just like real After Effects documentaries! Path MUST end with `.mp4` inside `"{media_dir}/"`.
  - `"path"`: exact file path inside `"{media_dir}/"`, e.g. `"{media_dir}/scene_01_usa_flag_cutout.png"`.
  - `"pinterest_query"`: A HIGHLY SPECIFIC, DETAILED 5-9 word English visual search query tuned specifically for Pinterest photography/cutouts/videos! Example: `"1776 American declaration of independence historical oil painting"` or `"ISRO Chandrayaan rocket launch pad night fire"` or `"Elon Musk portrait suit isolated clean studio background"`. NEVER write vague queries like `"amazing background"` or Hindi words.
  - `"fallback_query"`: Simpler 2-4 word English query if primary search misses.
  - `"role"`: `"hero_cutout"` | `"secondary_cutout"` | `"bg_media"` | `"card_photo"`.

CRITICAL RULES FOR `SCENES` (NON-REPETITIVE REAL AFTER EFFECTS CHOREOGRAPHY):
- Every scene dict MUST have:
  - `"scene_index"`: int
  - `"duration"`: exact float from input scenes
  - `"narration_text"`: exact narration text from input scenes (do NOT translate or alter!)
  - `"bg_style"`: Choose intentionally from the Blender Playbook stages: `"blender_city_fog"` (crisis/warning/urban), `"blender_cyber_stage"` (AI/tech/stats/economy), `"blender_dusk_spotlight"` (human/emotional/dramatic), `"tactical_map_stage"` (war/borders/geopolitics), `"parchment_dossier"` (newspapers/reports/history proof), `"blender_studio_teal"` (explainer/facts), `"ambient_mirror"` (video b-roll in vertical), `"dark_cosmic"`, `"vintage_newspaper"`.
  - `"filter"`: Match scene mood precisely: `"blender_crimson_noir"`, `"magenta_tech_depth"`, `"blender_studio_teal"`, `"tactical_teal_amber"`, `"warm_archival_dof"`, `"teal_orange"`, `"warm_epic"`, `"vintage_sepia"`, `"dramatic_noir"`, `"clean_editorial"`.
  - `"camera_motion"`: Prefer smooth Blender Bezier curves: `"bezier_dolly_push"`, `"slow_push_rack_focus"`, `"orbital_3d_drift"`, `"tilt_pan_3d"`, `"smooth_ortho_drift"`, `"dolly_push_in"`, `"slow_zoom_out"`, `"punch_snap_in"`, `"parallax_pan_left"`, `"parallax_pan_right"`.
  - `"dof_bg_blur"`: int `8..15` (shallow depth-of-field background blur separating foreground subject from Z0 backdrop).
  - `"rim_light"`: optional `[R, G, B]` backlight halo tuple matching scene lighting (e.g. `[255, 78, 68]` crimson, `[72, 218, 255]` teal, `[255, 192, 92]` warm gold).
  - `"zoom_range"`: tuple `(start_zoom, end_zoom)` e.g. `(1.0, 1.12)` or `(1.14, 1.02)`.
  - `"bg_text"`: Short punchy 1-2 word English uppercase word/year layered BEHIND cutouts (e.g. `"1776"`, `"1947"`, `"POWER"`, `"AI"`, `"SPACE"`, `"REALITY"`, `"FUTURE?"`, or `""` when using full video).
  - `"headline"`: Short crisp English editorial headline (2-5 words, e.g. `"THE BIRTH OF A NATION"`).
  - `"kicker"`: Short 2-4 word English eyebrow label (e.g. `"HISTORICAL TURNING POINT"`).
  - `"highlight_word"`: Key word from headline for fluorescent yellow highlighter sweep.
  - `"year_badge"`: e.g. `"1776"`, `"1947"`, `"2026"`, `"#1"`, or `""`.
  - `"callout_label"`: Short pointer arrow label if pointing to cutout (e.g. `"KEY FACTOR"`, `"ISRO MISSION"`, or `""`).
  - `"entrance"`: NEVER repeat the exact same entrance in two consecutive scenes! Cycle naturally across: `"slide_left"`, `"slide_right"`, `"pop_bottom"`, `"drop_top"`, `"diagonal_left"`, `"diagonal_right"`, `"scale_pop"`.
  - `"frame_style"`: `"none"` (for cutouts or full video), `"polaroid"`, `"antique_gold"`, `"torn_paper"` (for framed archival photos!).
  - `"sfx"`: Match visual action cleanly: `"whoosh"` (slides/pans), `"paper_rustle"` (newspaper/polaroid/parchment), `"camera_click"` (photo snapshots), `"riser"` (final climax/question), `"glitch"` (tech/shock), `"typewriter"` (dates/stats), `"thud"` (heavy impact).
  - `"transition_out"`: Smooth optical transition matching mood: `"light_leak_anamorphic"`, `"light_leak_cyan"`, `"motion_blur_whip"`, `"radial_paper_wipe"`, `"cinema_dissolve_bloom"`, `"light_burn"`, `"crossfade"`.
  - `"assets"`: list of dicts referencing IDs in `ASSETS` for this scene, e.g. `[{{"id": "a0_cutout", "position": "center", "scale": 1.0}}]` or for dual comparisons `[{{"id": "a1_left", "position": "left", "scale": 0.78}}, {{"id": "a1_right", "position": "right", "scale": 0.78}}]`.

REQUIRED PYTHON CODE STRUCTURE (OUTPUT ONLY RAW PYTHON CODE, NO MARKDOWN ``` FENCES, NO EXPLANATION):
```
from motion_ae_runtime import render_documentary_from_plan

ASSETS = [
    ...
]

SCENES = [
    ...
]

def build_documentary(output_mp4, job_dir, audio_paths, target_size, bg_music="cool.mp3", font_path=None, font_color="yellow", font_size=200):
    return render_documentary_from_plan(
        assets=ASSETS,
        scenes=SCENES,
        output_mp4=output_mp4,
        job_dir=job_dir,
        audio_paths=audio_paths,
        target_size=target_size,
        bg_music=bg_music,
        font_path=font_path,
        font_color=font_color,
        font_size=font_size,
    )
```
Remember:
- Output ONLY pure, valid, runnable Python code (no markdown backticks!).
- Every single scene from `0` to `{len(scenes_meta)-1}` MUST be present in `SCENES` with exact matching `duration` and `narration_text`.
- Every scene MUST have at least 1 matching asset in `ASSETS` and referenced in `SCENES[i]["assets"]`.
"""


def _strip_code_fences(raw_text: str) -> str:
    txt = (raw_text or "").strip()
    txt = re.sub(r"^```python\s*", "", txt, flags=re.IGNORECASE | re.MULTILINE)
    txt = re.sub(r"^```\s*", "", txt, flags=re.MULTILINE)
    txt = re.sub(r"\s*```\s*$", "", txt, flags=re.MULTILINE)
    return txt.strip()


def _validate_generated_python(code_str: str) -> Tuple[bool, str]:
    """AST-validates Gemini-generated Python code for syntax & safety."""
    try:
        tree = ast.parse(code_str)
    except SyntaxError as se:
        return False, f"SyntaxError at line {se.lineno}: {se.msg}"

    forbidden_calls = {"eval", "exec", "compile", "__import__", "open", "system", "popen", "rmtree", "remove", "unlink"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in ("motion_ae_runtime", "os", "math", "random"):
                    return False, f"Disallowed import: {alias.name}"
        elif isinstance(node, ast.ImportFrom):
            if node.module not in ("motion_ae_runtime", "os", "math", "random"):
                return False, f"Disallowed from-import: {node.module}"
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in forbidden_calls:
                return False, f"Disallowed call: {node.func.id}"
            elif isinstance(node.func, ast.Attribute) and node.func.attr in forbidden_calls:
                return False, f"Disallowed method call: {node.func.attr}"

    # Ensure ASSETS, SCENES, and build_documentary are defined
    top_names = set()
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name):
                    top_names.add(tgt.id)
        elif isinstance(node, ast.FunctionDef):
            top_names.add(node.name)

    missing = {"ASSETS", "SCENES", "build_documentary"} - top_names
    if missing:
        return False, f"Missing required definitions: {missing}"

    return True, "OK"


def _call_gemini_for_ae_code(
    topic: str,
    scenes_meta: List[Dict[str, Any]],
    target_size: Tuple[int, int],
    aspect_ratio: str,
    filter_style: str,
    media_dir: str,
) -> Tuple[Optional[str], Optional[str]]:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or os.getenv("AI_API_KEY")
    if not api_key:
        print("⚠️ [Motion AE Gemini] No GEMINI_API_KEY found in env.")
        return None, None

    prompt = _build_gemini_prompt(topic, scenes_meta, target_size, aspect_ratio, filter_style, media_dir)

    for attempt in range(2):
        saw_rate_limit = False
        retry_wait_sec = 8
        for model_name in GEMINI_MODELS_PRIORITY:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
                payload = {
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"temperature": 0.45, "maxOutputTokens": 32768},
                }
                print(f"🤖 [Motion AE Gemini] Requesting After Effects Python code from {model_name} (attempt {attempt+1}, timeout=300s)...")
                r = requests.post(url, json=payload, timeout=(20.0, 300.0))
                if r.status_code == 200:
                    data = r.json()
                    cands = data.get("candidates", [])
                    if cands and "content" in cands[0]:
                        parts = cands[0]["content"].get("parts", [])
                        if parts:
                            raw_code = parts[0].get("text", "")
                            clean_code = _strip_code_fences(raw_code)
                            ok, reason = _validate_generated_python(clean_code)
                            if ok:
                                print(f"✅ [Motion AE Gemini] Validated After Effects Python code ({len(clean_code)} chars) via {model_name}!")
                                return clean_code, model_name
                            else:
                                print(f"⚠️ [Motion AE Gemini] Code validation failed from {model_name}: {reason}")
                elif r.status_code == 429:
                    saw_rate_limit = True
                    ra = r.headers.get("Retry-After")
                    if ra and str(ra).isdigit():
                        retry_wait_sec = max(retry_wait_sec, min(30, int(ra)))
                    print(f"   ⚠️ {model_name} rate-limited (HTTP 429 quota/RPM limit, not timeout) - trying next model...")
                else:
                    print(f"   ⚠️ {model_name} HTTP {r.status_code} - trying next model...")
            except Exception as e:
                print(f"   ⚠️ {model_name} request error: {e}")
        time.sleep(retry_wait_sec if saw_rate_limit else 2.0)

    return None, None


def _build_deterministic_fallback_code(
    topic: str,
    scenes_meta: List[Dict[str, Any]],
    filter_style: str,
    media_dir: str,
) -> str:
    """Guaranteed fallback Python generator matching the exact Gemini contract."""
    try:
        from web_image_fetcher import translate_to_visual_english
    except Exception:
        translate_to_visual_english = None
    try:
        from ae_code_vault import lookup_documentary_playbook_rules
    except Exception:
        lookup_documentary_playbook_rules = None

    bg_cycle = ["blender_city_fog", "parchment_dossier", "tactical_map_stage", "blender_cyber_stage", "blender_dusk_spotlight", "blender_studio_teal"]
    entrances = ["pop_bottom", "slide_left", "slide_right", "diagonal_left", "scale_pop", "diagonal_right", "drop_top"]
    cams = ["bezier_dolly_push", "slow_push_rack_focus", "orbital_3d_drift", "tilt_pan_3d", "smooth_ortho_drift"]
    filters = {
        "warm_epic": "warm_epic",
        "vintage_parchment": "warm_archival_dof",
        "dramatic_cinematic": "blender_studio_teal",
    }
    base_filter = filters.get(str(filter_style), "blender_studio_teal")

    assets = []
    scenes = []
    for idx, sc in enumerate(scenes_meta):
        txt = sc["text"]
        kw = sc.get("keyword") or topic or "documentary"
        pb_rule = lookup_documentary_playbook_rules(f"{kw} {txt}", topic=topic) if lookup_documentary_playbook_rules else {}
        if translate_to_visual_english:
            try:
                en_q = translate_to_visual_english(kw or txt, topic or "")
            except Exception:
                en_q = f"{topic} {kw}".strip()
        else:
            en_q = f"{topic} {kw}".strip()

        clean_words = [w for w in re.findall(r"[a-zA-Z0-9]+", en_q) if len(w) > 1][:7]
        query = " ".join(clean_words) or "cinematic documentary history"

        aid = f"asset_{idx}"
        if pb_rule.get("bg_style") == "parchment_dossier" or idx % 3 == 1:
            mtype = "photo"
            ext = "jpg"
            role = "card_photo"
            frame_style = "polaroid" if idx % 2 == 1 else "antique_gold"
            bg_st = pb_rule.get("bg_style") or "parchment_dossier"
            sfx = pb_rule.get("sfx") or "paper_rustle"
        elif idx % 4 == 3:
            mtype = "video"
            ext = "mp4"
            role = "bg_media"
            frame_style = "none"
            bg_st = "ambient_mirror"
            sfx = pb_rule.get("sfx") or "whoosh"
        else:
            mtype = "cutout"
            ext = "png"
            role = "hero_cutout"
            frame_style = "none"
            bg_st = pb_rule.get("bg_style") or bg_cycle[idx % len(bg_cycle)]
            sfx = pb_rule.get("sfx") or ("riser" if idx == len(scenes_meta) - 1 else "whoosh")

        assets.append({
            "id": aid,
            "scene_index": idx,
            "media_type": mtype,
            "path": f"{media_dir}/scene_{idx:02d}_{aid}.{ext}",
            "pinterest_query": f"{query} dramatic editorial",
            "fallback_query": " ".join(clean_words[:3]) or "cinematic history",
            "role": role,
        })

        # Extract year if present in text
        ym = re.search(r"\b(1[5-9]\d{2}|20[0-2]\d)\b", txt)
        year_b = ym.group(1) if ym else ""
        bg_txt = year_b or (clean_words[0].upper() if clean_words else "FACT")
        hl = " ".join(clean_words[:4]).upper() if clean_words else f"CHAPTER {idx+1}"

        scenes.append({
            "scene_index": idx,
            "duration": round(float(sc["duration"]), 2),
            "narration_text": txt,
            "bg_style": bg_st,
            "filter": pb_rule.get("filter") or ("warm_archival_dof" if bg_st in ("vintage_newspaper", "parchment_paper", "parchment_dossier") else base_filter),
            "camera_motion": pb_rule.get("camera_motion") or cams[idx % len(cams)],
            "zoom_range": (1.0, 1.12) if idx % 2 == 0 else (1.13, 1.02),
            "dof_bg_blur": pb_rule.get("dof_bg_blur", 11),
            "rim_light": pb_rule.get("rim_light", [72, 218, 255]),
            "bg_text": bg_txt if mtype != "video" else "",
            "headline": hl,
            "kicker": f"SCENE {idx+1:02d} • {pb_rule.get('mood', 'investigation').replace('_', ' ').upper()[:22]}",
            "highlight_word": clean_words[0].upper() if clean_words else "",
            "year_badge": year_b,
            "callout_label": clean_words[1].upper() if (mtype == "cutout" and len(clean_words) > 1) else "",
            "entrance": entrances[idx % len(entrances)],
            "frame_style": frame_style,
            "sfx": sfx,
            "transition_out": pb_rule.get("transition_out") or ("light_leak_anamorphic" if idx % 2 == 0 else "motion_blur_whip"),
            "assets": [{"id": aid, "position": "center", "scale": 1.0}],
        })

    code = (
        "from motion_ae_runtime import render_documentary_from_plan\n\n"
        f"ASSETS = {json.dumps(assets, ensure_ascii=False, indent=4)}\n\n"
        f"SCENES = {json.dumps(scenes, ensure_ascii=False, indent=4)}\n\n"
        "def build_documentary(output_mp4, job_dir, audio_paths, target_size, bg_music='cool.mp3', font_path=None, font_color='yellow', font_size=200):\n"
        "    return render_documentary_from_plan(\n"
        "        assets=ASSETS,\n"
        "        scenes=SCENES,\n"
        "        output_mp4=output_mp4,\n"
        "        job_dir=job_dir,\n"
        "        audio_paths=audio_paths,\n"
        "        target_size=target_size,\n"
        "        bg_music=bg_music,\n"
        "        font_path=font_path,\n"
        "        font_color=font_color,\n"
        "        font_size=font_size,\n"
        "    )\n"
    )
    return code


# ---------------------------------------------------------------------------
# 2. PINTEREST / PEXELS MEDIA & BG-REMOVAL CUTOUT DOWNLOADER
# ---------------------------------------------------------------------------

def _file_fingerprint(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        h.update(f.read(256 * 1024))
    return f"{os.path.getsize(path)}_{h.hexdigest()}"


def _download_and_prepare_assets(
    assets: List[Dict[str, Any]],
    job_dir: str,
    orientation: str,
) -> List[Dict[str, Any]]:
    from web_image_fetcher import fetch_web_image, fetch_pexels_photo
    from video_fetcher import fetch_videos
    from pinterest_downloader import fetch_pinterest_videos_via_gallery_dl, fetch_pinterest_photos_via_gallery_dl

    try:
        from bg_remover import remove_background
    except Exception:
        remove_background = None
    try:
        from collage_cutout_engine import make_transparent_cutout
    except Exception:
        make_transparent_cutout = None

    gradio_rmbg_client = None
    try:
        from gradio_client import Client, handle_file
        _HAS_GRADIO_RMBG = True
    except Exception:
        _HAS_GRADIO_RMBG = False
        Client = None
        handle_file = None

    def _alpha_stats(png_path: str) -> float:
        try:
            import numpy as np
            im = Image.open(png_path).convert("RGBA")
            arr = np.array(im)[:, :, 3]
            return float((arr < 128).sum()) / max(1, arr.size)
        except Exception:
            return 0.0

    used_fingerprints = set()
    used_media_ids = set()

    for idx, asset in enumerate(assets):
        if not isinstance(asset, dict):
            continue
        mtype = str(asset.get("media_type", "photo")).lower()
        target_path = asset.get("path") or os.path.join(job_dir, f"ae_asset_{idx}.jpg")
        # Ensure path lives inside job_dir so concurrent jobs never collide
        if not os.path.abspath(target_path).startswith(os.path.abspath(job_dir)):
            target_path = os.path.join(job_dir, os.path.basename(target_path))
        os.makedirs(os.path.dirname(target_path) or job_dir, exist_ok=True)
        asset["path"] = target_path

        pq = str(asset.get("pinterest_query") or asset.get("fallback_query") or "cinematic documentary").strip()
        fq = str(asset.get("fallback_query") or pq).strip()

        if mtype == "video":
            print(f"📥 [Motion AE Asset {idx+1}] Fetching VIDEO for: '{pq}'...")
            vid_ok = False
            try:
                pv = fetch_pinterest_videos_via_gallery_dl(pq, limit=1, output_dir=job_dir, used_media_ids=used_media_ids, orientation=orientation)
                if pv and os.path.exists(pv[0]) and os.path.getsize(pv[0]) > 5000:
                    fp = _file_fingerprint(pv[0])
                    if fp not in used_fingerprints:
                        used_fingerprints.add(fp)
                        shutil.copy2(pv[0], target_path)
                        vid_ok = True
            except Exception as e_pv:
                print(f"   ⚠️ Pinterest video warn: {e_pv}")

            if not vid_ok:
                try:
                    vids = fetch_videos(pq, f"ae_{uuid.uuid4().hex[:6]}", count=1, orientation=orientation, used_media_ids=used_media_ids)
                    if not vids:
                        vids = fetch_videos(fq, f"ae_{uuid.uuid4().hex[:6]}", count=1, orientation=orientation, used_media_ids=used_media_ids)
                    if vids and os.path.exists(vids[0]) and os.path.getsize(vids[0]) > 5000:
                        fp = _file_fingerprint(vids[0])
                        if fp not in used_fingerprints:
                            used_fingerprints.add(fp)
                            shutil.copy2(vids[0], target_path)
                            vid_ok = True
                except Exception as e_fv:
                    print(f"   ⚠️ Pexels video warn: {e_fv}")

            if vid_ok:
                print(f"   ✅ Video ready -> {os.path.basename(target_path)}")
                continue
            else:
                # Fallback gracefully to HD photo if video couldn't be fetched
                print("   🔄 Video unavailable; switching asset to HD Photo...")
                mtype = "photo"
                asset["media_type"] = "photo"
                target_path = os.path.splitext(target_path)[0] + ".jpg"
                asset["path"] = target_path

        # Photo or Cutout
        raw_img_path = os.path.join(job_dir, f"raw_ae_{idx}.jpg")
        img_ok = False
        role = str(asset.get("role", "bg_media")).lower()
        # For scenic photographic backgrounds (bg_media), prefer Pexels clean photography first
        # so labeled educational diagrams never sneak in; for cutouts/portraits, prefer Pinterest HD first.
        prefer_pexels_first = (mtype == "photo" and role == "bg_media")
        for q_try in [pq, fq, f"{fq} cinematic"]:
            if prefer_pexels_first:
                try:
                    if fetch_pexels_photo(q_try, raw_img_path, orientation=orientation):
                        if os.path.exists(raw_img_path) and os.path.getsize(raw_img_path) > 2000:
                            fp = _file_fingerprint(raw_img_path)
                            if fp not in used_fingerprints:
                                used_fingerprints.add(fp)
                                img_ok = True
                                break
                except Exception:
                    pass
            try:
                if fetch_web_image(q_try, raw_img_path, prefer_source="pinterest", orientation=orientation):
                    if os.path.exists(raw_img_path) and os.path.getsize(raw_img_path) > 2000:
                        fp = _file_fingerprint(raw_img_path)
                        if fp not in used_fingerprints:
                            used_fingerprints.add(fp)
                            img_ok = True
                            break
            except Exception:
                pass
            if not prefer_pexels_first:
                try:
                    if fetch_pexels_photo(q_try, raw_img_path, orientation=orientation):
                        if os.path.exists(raw_img_path) and os.path.getsize(raw_img_path) > 2000:
                            fp = _file_fingerprint(raw_img_path)
                            if fp not in used_fingerprints:
                                used_fingerprints.add(fp)
                                img_ok = True
                                break
                except Exception:
                    pass

        if not img_ok:
            # Ultimate clean synthetic fallback so render never crashes
            fallback_col = (random.randint(25, 65), random.randint(35, 85), random.randint(60, 110))
            Image.new("RGB", (960, 960), fallback_col).save(raw_img_path)

        if mtype == "cutout":
            print(f"✂️ [Motion AE Asset {idx+1}] Removing background for CUTOUT: '{pq}'...")
            target_png = os.path.splitext(target_path)[0] + ".png"
            asset["path"] = target_png
            cut_done = False

            # Check if raw image already has clean alpha
            if os.path.exists(raw_img_path):
                tr0 = _alpha_stats(raw_img_path)
                if 0.06 <= tr0 <= 0.88:
                    im_a = Image.open(raw_img_path).convert("RGBA")
                    if make_transparent_cutout is not None:
                        make_transparent_cutout(im_a, output_png=target_png)
                    else:
                        im_a.save(target_png, format="PNG")
                    if os.path.exists(target_png) and 0.06 <= _alpha_stats(target_png) <= 0.88:
                        cut_done = True

            # Try Gradio AI RMBG (studio-grade human & object segmentation)
            if not cut_done and _HAS_GRADIO_RMBG:
                try:
                    if gradio_rmbg_client is None:
                        gradio_rmbg_client = Client("not-lain/background-removal", verbose=False)
                    res = gradio_rmbg_client.predict(image=handle_file(raw_img_path), api_name="/image")
                    out_cut_src = res[1] if isinstance(res, (list, tuple)) and len(res) > 1 else res
                    if isinstance(out_cut_src, dict):
                        out_cut_src = out_cut_src.get("path") or out_cut_src.get("url")
                    if out_cut_src and os.path.exists(str(out_cut_src)):
                        im_g = Image.open(str(out_cut_src)).convert("RGBA")
                        bbox_g = im_g.getbbox()
                        if bbox_g:
                            im_g = im_g.crop(bbox_g)
                        im_g.save(target_png, format="PNG")
                        tr_g = _alpha_stats(target_png)
                        if 0.05 <= tr_g <= 0.90:
                            cut_done = True
                            print(f"   ✨ AI Studio RMBG Cutout ready ({tr_g*100:.1f}% transparent) -> {os.path.basename(target_png)}")
                except Exception as e_gr:
                    print(f"   ⚠️ Gradio RMBG warn: {e_gr}")

            # Local fallback if AI RMBG unavailable
            if not cut_done and remove_background is not None:
                try:
                    remove_background(raw_img_path, target_png)
                    if make_transparent_cutout is not None and os.path.exists(target_png):
                        make_transparent_cutout(target_png, output_png=target_png)
                    tr_l = _alpha_stats(target_png)
                    if os.path.exists(target_png) and 0.08 <= tr_l <= 0.85:
                        cut_done = True
                except Exception as e_rm:
                    print(f"   ⚠️ remove_background warn: {e_rm}")

            if not cut_done:
                # Complex background couldn't be isolated cleanly -> switch cleanly to Polaroid/framed photo!
                print(f"   🔄 Switching complex image to clean framed photo card -> {os.path.basename(raw_img_path)}")
                asset["media_type"] = "photo"
                target_jpg = os.path.splitext(target_path)[0] + ".jpg"
                shutil.copy2(raw_img_path, target_jpg)
                asset["path"] = target_jpg
            else:
                print(f"   ✅ Cutout PNG ready -> {os.path.basename(target_png)}")
        else:
            shutil.copy2(raw_img_path, target_path)
            print(f"   ✅ Photo ready -> {os.path.basename(target_path)}")

    return assets


# ---------------------------------------------------------------------------
# 3. MASTER PIPELINE ENTRYPOINT (Called by main.py)
# ---------------------------------------------------------------------------

def build_motion_after_effects_video(
    req: Any,
    job_id: str,
    job_dir: str,
    output_file: str,
    make_audio_fn: Callable[[str, str, str], Any],
    smart_split_fn: Callable[[str], List[str]],
    get_audio_duration_fn: Callable[[str, float], float],
    generate_ai_script_fn: Optional[Callable] = None,
) -> str:
    """
    Executes the complete Gemini-Coded After Effects Documentary pipeline:
      1. Prepare script scenes & synthesize scene narration MP3s (exact timings).
      2. Call Gemini to generate custom After Effects Python script + asset queries.
      3. Download Pinterest/Pexels photos, videos, and BG-removed cutouts per code.
      4. Execute Gemini's Python script to render the final MP4.
    """
    media_dir = os.path.join(job_dir, "MEDIA")
    os.makedirs(media_dir, exist_ok=True)

    # Resolve target dimensions
    aspect_ratio = getattr(req, "aspect_ratio", None) or ("9:16" if req.video_type == "short" else "16:9")
    if req.video_type == "short":
        aspect_ratio = "9:16"
        orientation = "portrait"
        target_size = (720, 1280)
    elif req.video_type == "long":
        aspect_ratio = "16:9"
        orientation = "landscape"
        target_size = (1280, 720)
    else:
        if aspect_ratio == "16:9":
            orientation = "landscape"
            target_size = (1280, 720)
        elif aspect_ratio == "1:1":
            orientation = "portrait"
            target_size = (720, 720)
        else:
            orientation = "portrait"
            target_size = (720, 1280)

    # 1. Extract script sentences
    raw_scenes: List[Dict[str, Any]] = []
    if getattr(req, "full_script", None) and req.full_script.strip():
        parts = smart_split_fn(req.full_script.strip())
        for p in parts:
            if p and p.strip():
                raw_scenes.append({"text": p.strip(), "keyword": req.topic or ""})
    elif getattr(req, "scenes", None) and any(s.text and s.text.strip() for s in req.scenes):
        for s in req.scenes:
            if not s.text or not s.text.strip():
                continue
            for p in smart_split_fn(s.text.strip()):
                if p and p.strip():
                    raw_scenes.append({"text": p.strip(), "keyword": (s.keyword or req.topic or "").strip()})
    elif generate_ai_script_fn is not None:
        dur_req = int(getattr(req, "duration", None) or (30 if req.video_type == "short" else 60))
        lang_req = "hi" if (req.voice_id and any(k in str(req.voice_id).lower() for k in ["hi-", "hf_", "hm_"])) else "en"
        sc_data = generate_ai_script_fn(
            topic=req.topic or "India Global Rise",
            duration=dur_req,
            video_type=req.video_type or "ultra",
            language=lang_req,
            tone="viral",
            category=req.category or "Motion After Effects",
        )
        for s in sc_data.get("scenes", []):
            if s.get("text"):
                raw_scenes.append({"text": s["text"].strip(), "keyword": s.get("keyword", req.topic or "")})

    if not raw_scenes:
        raw_scenes = [{"text": req.topic or "A dramatic documentary story unfolds.", "keyword": req.topic or "documentary"}]

    # 2. Synthesize narration audio per scene upfront so durations are 100% exact
    print(f"🎙️ [Motion After Effects] Synthesizing voiceover for {len(raw_scenes)} scenes...")
    audio_paths: List[str] = []
    scenes_meta: List[Dict[str, Any]] = []
    total_dur = 0.0
    max_cap = 58.0 if req.video_type == "short" else float(getattr(req, "duration", None) or 300.0)
    if getattr(req, "full_script", None) and req.full_script.strip() and req.video_type != "short":
        max_cap = max(max_cap, 300.0)

    for idx, sc in enumerate(raw_scenes):
        a_path = os.path.join(job_dir, f"ae_voice_{idx}.mp3")
        try:
            make_audio_fn(sc["text"], a_path, req.voice_id)
        except Exception as e_a:
            print(f"   ⚠️ Voice synthesis warning (scene {idx+1}): {e_a}")
        if not os.path.exists(a_path) or os.path.getsize(a_path) < 500:
            subprocess.run(
                ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "4.0", "-acodec", "libmp3lame", a_path],
                check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
        dur = max(2.2, get_audio_duration_fn(a_path, 4.0))
        audio_paths.append(a_path)
        scenes_meta.append({"text": sc["text"], "keyword": sc["keyword"], "duration": dur})
        total_dur += dur
        if len(scenes_meta) >= 1 and total_dur >= max_cap:
            break

    # 3. Call Gemini to generate complete After Effects Python script
    filter_style = getattr(req, "filter_style", None) or "teal_orange"
    generated_code, gemini_model_used = _call_gemini_for_ae_code(
        topic=req.topic or "Documentary Story",
        scenes_meta=scenes_meta,
        target_size=target_size,
        aspect_ratio=aspect_ratio,
        filter_style=filter_style,
        media_dir=media_dir,
    )

    if not generated_code:
        print("🔄 [Motion AE] Using deterministic After Effects Python codegen fallback...")
        generated_code = _build_deterministic_fallback_code(
            topic=req.topic or "Documentary Story",
            scenes_meta=scenes_meta,
            filter_style=filter_style,
            media_dir=media_dir,
        )

    script_file = os.path.join(job_dir, "gemini_motion_ae_script.py")
    with open(script_file, "w", encoding="utf-8") as f:
        f.write(generated_code)
    print(f"📝 [Motion AE] Saved Gemini Python editing script -> {script_file}")

    # 4. Execute namespace to inspect ASSETS & SCENES, then download media
    exec_ns: Dict[str, Any] = {
        "render_documentary_from_plan": render_documentary_from_plan,
    }
    exec(compile(generated_code, script_file, "exec"), exec_ns)

    assets_list = exec_ns.get("ASSETS", [])
    scenes_list = exec_ns.get("SCENES", [])

    # Normalize scene count & exact voice durations if Gemini skipped or altered any timing
    for idx, sc_meta in enumerate(scenes_meta):
        if idx < len(scenes_list):
            scenes_list[idx]["duration"] = sc_meta["duration"]
            scenes_list[idx]["narration_text"] = sc_meta["text"]
    if len(scenes_list) > len(scenes_meta):
        scenes_list = scenes_list[:len(scenes_meta)]

    # Store Gemini-generated code in sectored, keyword-indexed GitHub repo vault
    if gemini_model_used:
        try:
            from ae_code_vault import store_gemini_ae_code
            store_gemini_ae_code(
                topic=req.topic or "Documentary Story",
                code_str=generated_code,
                assets=assets_list,
                scenes=scenes_list,
                aspect_ratio=aspect_ratio,
                model_name=gemini_model_used,
                async_push=True,
            )
        except Exception as e_vault:
            print(f"⚠️ [AE Code Vault] Storage warning: {e_vault}")

    print(f"📥 [Motion AE] Downloading {len(assets_list)} assets (Pinterest HD photos, videos & BG-removed cutouts)...")
    _download_and_prepare_assets(assets_list, job_dir=job_dir, orientation=orientation)

    # 5. Execute build_documentary() from Gemini's generated Python code!
    font_path = f"./fonts/{getattr(req, 'font_name', 'NotoSansDevanagari-Bold.ttf')}"
    font_color = getattr(req, "font_color", "yellow") or "yellow"
    font_size = int(getattr(req, "font_size", 200) or 200)
    bg_music = getattr(req, "bg_music", "cool.mp3") or "cool.mp3"

    try:
        print(f"🎬 [Motion AE] Executing Gemini-generated build_documentary() -> {output_file}...")
        build_fn = exec_ns.get("build_documentary")
        if callable(build_fn):
            build_fn(
                output_mp4=output_file,
                job_dir=job_dir,
                audio_paths=audio_paths,
                target_size=target_size,
                bg_music=bg_music,
                font_path=font_path,
                font_color=font_color,
                font_size=font_size,
            )
        else:
            raise RuntimeError("build_documentary not callable in generated script")
    except Exception as e_exec:
        print(f"⚠️ [Motion AE] Generated build_documentary() exception ({e_exec}); running safe plan executor...")
        render_documentary_from_plan(
            assets=assets_list,
            scenes=scenes_list,
            output_mp4=output_file,
            job_dir=job_dir,
            audio_paths=audio_paths,
            target_size=target_size,
            bg_music=bg_music,
            font_path=font_path,
            font_color=font_color,
            font_size=font_size,
        )

    release_memory()
    return output_file
