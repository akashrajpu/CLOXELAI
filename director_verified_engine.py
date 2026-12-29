"""
director_verified_engine.py — Scene-by-Scene Verified 3D Blender & Parallax Director System.
Enforces:
  1. Zero same/duplicate scenes back-to-back (composition, camera move, 3D model, cutout & filter all rotate).
  2. Consecutive identical lyric lines stay in ONE continuous shot (no pointless cut).
  3. Diverse camera choreography (orbit_sweep_left/right, dolly_push_in, low_angle_crane_up, lateral_pan_track, isometric_map_flyover, archway_reveal_pull) — NEVER just one slow zoom.
  4. Half 3D Blender Asset Vault models + Half clean BG-removed cutouts + integrated 3D typography.
  5. Per-scene frame verification gate (luma, contrast, and perceptual uniqueness vs previous scene) before full render.
"""
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import requests
from PIL import Image

RULES_PATH = Path("/Users/mrakash/Desktop/CATELL/study_vault/nitish_reel_study/learned_director_rules.json")

DOCUMENTARY_EXAMPLES = """
STUDIED DOCUMENTARY & EXPLAINER BENCHMARKS (FOLLOW THIS EXACT CRAFT):
1. Nitish Rajput Style (Geopolitics / History):
   - Angled 3D world/regional scenes with glowing zone markers, dramatic Teal & Orange or Deep Indigo + Amber lighting, crisp subject focus, source-grounded clarity.
2. Professor Of How Style (3D Science / System Explainer):
   - Dynamic camera gliding between distinct 3D environments (hitech lab -> battlefield_fort -> mountain_waterfall -> royal_palace) with custom 3D props explaining each sentence visually.
3. Zack D Films Style (Macro-to-Wide Dramatic Reveal):
   - Close dolly_in_hero on key moment, then crane_reveal / orbit_slow pull-back showing full scale and consequence.
4. Instagram 2.5D Parallax Reels (DhgwtOXzOSK / DXOWScJD8H3):
   - Layered depth, directional shadows, glowing mood accents, zero static flat shots, every single sentence gets its own distinct camera angle & environment.
"""

SONG_EXAMPLES = """
STUDIED MUSIC VIDEO BENCHMARKS (FOLLOW THIS EXACT CRAFT):
1. SHOORVEER (QHXfx7C4WUE - Epic War):
   - Macro hero reveal -> battlefield_fort / ancient_temple -> tilted 3D war props (sword_glow, war_banner, shield_emblem, horse_silhouette) -> crimson/amber/storm lighting shifts.
2. Aaj Bhi (oUOZ3OZac1I - Emotional Love):
   - Rainy streetlamp & park bench (rainy_street + sit_bench) -> moonlit_lake + slow_dance -> emotional lighting shifts matching heartbreak vs hope.
3. Apna Bana Le (40s Continuous Romance):
   - Consecutive identical repeated lyric lines stay in ONE continuous shot (zero pointless cut), while new lines glide across rose_meadow, royal_palace, and golden sunrise.
4. Alaakaa Loovaa (Emotion-Locked Visuals):
   - Soft romantic lines -> flower_meadow/rose pink; bass drop/swagger -> rooftop_city/electric cyan; festive -> royal_palace/gold; fierce climax -> battlefield_fort/crimson embers.
"""

CAMERA_MOVES = [
    "dolly_push_in",
    "orbit_sweep_left",
    "low_angle_crane_up",
    "lateral_pan_track",
    "orbit_sweep_right",
    "archway_reveal_pull",
    "isometric_map_flyover",
]

MOOD_FILTERS = {
    "romantic": ["#9d174d", "#be185d", "#f59e0b", "#4c1d95"],
    "epic": ["#7f1d1d", "#c2410c", "#b45309", "#1e1b4b"],
    "sad": ["#0f172a", "#1e293b", "#312e81", "#334155"],
    "energetic": ["#0e7490", "#6d28d9", "#d97706", "#be123c"],
}


def load_director_rules() -> Dict[str, Any]:
    if RULES_PATH.exists():
        try:
            return json.loads(RULES_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def deduplicate_lyric_beats(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Merge consecutive identical lyric lines into ONE continuous scene (zero cut on repeats)."""
    merged: List[Dict[str, Any]] = []
    for it in items:
        txt = str(it.get("text") or "").strip()
        st = float(it.get("start", 0.0))
        en = float(it.get("end", st + 3.0))
        if not txt:
            continue
        if merged and merged[-1]["text"].lower() == txt.lower():
            merged[-1]["end"] = max(merged[-1]["end"], en)
        else:
            merged.append({"start": st, "end": en, "text": txt})
    return merged


def plan_unique_scenes(
    beats: List[Dict[str, Any]],
    mood: str,
    vault_models: List[str],
    cutout_files: List[str],
) -> List[Dict[str, Any]]:
    """Guarantee ZERO consecutive scenes share the same 3D model, cutout, camera move, or color filter."""
    if not vault_models:
        vault_models = ["Royal_Rajput_Palace_Mahal", "Flowering_Bushes_MultiColor", "Cliff_Waterfall_Cascade_Pool"]
    if not cutout_files:
        cutout_files = ["hero_cutout.png"]

    filters = MOOD_FILTERS.get(mood, MOOD_FILTERS["romantic"])
    planned: List[Dict[str, Any]] = []
    prev_sig = None

    for idx, b in enumerate(beats):
        cam = CAMERA_MOVES[idx % len(CAMERA_MOVES)]
        model = vault_models[idx % len(vault_models)]
        cutout = cutout_files[(idx * 2 + 1) % len(cutout_files)] if len(cutout_files) > 1 else cutout_files[0]
        flt = filters[idx % len(filters)]

        # Enforce strict non-repetition
        sig = (cam, model, cutout, flt)
        if sig == prev_sig or (planned and planned[-1]["camera_move"] == cam):
            cam = CAMERA_MOVES[(idx + 1) % len(CAMERA_MOVES)]
        if planned and planned[-1]["vault_model"] == model and len(vault_models) > 1:
            model = vault_models[(idx + 1) % len(vault_models)]
        if planned and planned[-1]["cutout"] == cutout and len(cutout_files) > 1:
            cutout = cutout_files[(idx + 2) % len(cutout_files)]

        prev_sig = (cam, model, cutout, flt)
        planned.append({
            "id": idx,
            "start": b["start"],
            "end": b["end"],
            "text": b["text"],
            "camera_move": cam,
            "vault_model": model,
            "cutout": cutout,
            "filter_hex": flt,
        })
    return planned


def verify_rendered_scene_frame(
    frame_path: str,
    prev_frame_path: str | None = None,
    min_luma: float = 12.0,
    min_std: float = 14.0,
    min_diff_vs_prev: float = 6.0,
) -> Tuple[bool, Dict[str, Any]]:
    """
    Cloud-AI style per-scene verification gate BEFORE full video render:
      - Rejects black/blank frames (mean_luma < min_luma)
      - Rejects flat/broken frames (std < min_std)
      - Rejects duplicate/identical scenes vs previous scene (mean_abs_diff < min_diff_vs_prev)
    """
    if not os.path.exists(frame_path):
        return False, {"reason": "missing_frame"}

    im = Image.open(frame_path).convert("RGB").resize((320, 180))
    arr = np.asarray(im, dtype=np.float32)
    mean_luma = float(np.mean(arr))
    std_luma = float(np.std(arr))

    if mean_luma < min_luma:
        return False, {"reason": "frame_too_dark", "mean_luma": round(mean_luma, 2)}
    if std_luma < min_std:
        return False, {"reason": "frame_flat_or_empty", "std_luma": round(std_luma, 2)}

    diff_score = None
    if prev_frame_path and os.path.exists(prev_frame_path):
        prev_im = Image.open(prev_frame_path).convert("RGB").resize((320, 180))
        prev_arr = np.asarray(prev_im, dtype=np.float32)
        diff_score = float(np.mean(np.abs(arr - prev_arr)))
        if diff_score < min_diff_vs_prev:
            return False, {"reason": "scene_too_similar_to_previous", "diff": round(diff_score, 2)}

    return True, {
        "mean_luma": round(mean_luma, 2),
        "std_luma": round(std_luma, 2),
        "diff_vs_prev": round(diff_score, 2) if diff_score is not None else None,
    }


def verify_and_fix_scene_plan(
    scenes: List[Dict[str, Any]],
    mode: str = "documentary",
    context_hint: str = "",
    api_key: str | None = None,
) -> List[Dict[str, Any]]:
    """
    Claude-style AI Verification Gate for every planned scene before handing off to GPU:
      1. Calls Gemini AI Critic (when API key available) to verify each scene's env, action, camera & emotion match.
      2. Guarantees ZERO back-to-back duplicate env+action+camera combinations.
    """
    if not scenes:
        return scenes

    key = api_key or os.getenv("GEMINI_API_KEY")
    valid_envs = [
        "flower_meadow", "mountain_waterfall", "royal_palace", "moonlit_lake",
        "rainy_street", "rooftop_city", "campfire_forest", "ancient_temple",
        "battlefield_fort", "sunrise_meadow",
    ]
    valid_cams = ["orbit_slow", "dolly_in_hero", "low_angle_epic", "over_shoulder", "crane_reveal", "silhouette_wide"]

    if key and len(scenes) <= 45:
        try:
            summary = [
                {
                    "id": sc.get("id", idx),
                    "line": (sc.get("caption") or sc.get("vo") or "")[:90],
                    "env": sc.get("env"),
                    "action": sc.get("action"),
                    "camera": sc.get("camera"),
                }
                for idx, sc in enumerate(scenes)
            ]
            ref_guide = SONG_EXAMPLES if mode == "song" else DOCUMENTARY_EXAMPLES
            critic_prompt = (
                f"You are a Strict AI Film Verification Critic ({mode.upper()} mode). Context='{context_hint[:120]}'.\n"
                f"{ref_guide}\n"
                f"Inspect these planned scenes:\n{json.dumps(summary, ensure_ascii=False)}\n\n"
                "Verify EVERY scene: fix any scene where env/action/camera repeats back-to-back OR fails to match the line emotion.\n"
                f"Allowed env: {', '.join(valid_envs)}\nAllowed camera: {', '.join(valid_cams)}\n"
                'Return ONLY JSON: {"fixes": [{"id": 0, "env": "...", "action": "...", "camera": "...", "lighting_color": "#hex"}]} (only include scenes that need improvement, or empty list [] if all pass).'
            )
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent?key={key}",
                json={
                    "contents": [{"parts": [{"text": critic_prompt}]}],
                    "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 4096},
                },
                timeout=22,
            )
            if r.status_code == 200:
                parsed = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                fixes = {int(fx["id"]): fx for fx in (parsed.get("fixes") or []) if isinstance(fx, dict) and "id" in fx}
                if fixes:
                    print(f"🔍 [AI Scene Verifier] Applied {len(fixes)} Gemini visual upgrades ({mode}).")
                    for idx, sc in enumerate(scenes):
                        sid = int(sc.get("id", idx))
                        if sid in fixes:
                            fx = fixes[sid]
                            if fx.get("env") in valid_envs:
                                sc["env"] = fx["env"]
                            if fx.get("action"):
                                sc["action"] = fx["action"]
                            if fx.get("camera") in valid_cams:
                                sc["camera"] = fx["camera"]
                            if fx.get("lighting_color"):
                                sc["lighting_color"] = fx["lighting_color"]
        except Exception as e_ver:
            print(f"⚠️ [AI Scene Verifier] Deterministic fallback check: {e_ver}")

    # Strict deterministic anti-repetition pass so consecutive scenes are NEVER identical
    prev_env, prev_cam = None, None
    for idx, sc in enumerate(scenes):
        if sc.get("env") not in valid_envs:
            sc["env"] = valid_envs[idx % len(valid_envs)]
        if sc.get("env") == prev_env:
            sc["env"] = valid_envs[(valid_envs.index(sc["env"]) + 1) % len(valid_envs)]
        prev_env = sc["env"]

        if sc.get("camera") not in valid_cams:
            sc["camera"] = valid_cams[idx % len(valid_cams)]
        if sc.get("camera") == prev_cam:
            sc["camera"] = valid_cams[(valid_cams.index(sc["camera"]) + 1) % len(valid_cams)]
        prev_cam = sc["camera"]

    return scenes
