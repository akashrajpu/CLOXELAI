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
                    "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 8192},
                },
                timeout=25,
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


def verify_screenshot_with_gemini_vision(
    screenshot_b64: str,
    sampled_scenes: List[Dict[str, Any]],
    mode: str = "song",
    title: str = "",
    api_key: str | None = None,
) -> Dict[str, Any]:
    """
    Send the rendered 3D contact-sheet screenshot to Gemini Vision so Gemini
    inspects actual pixels (darkness, blocked camera, floating/overlapping props,
    weak emotion/color, character framing) and returns concrete code/scene fixes.
    """
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        return {"ok": False, "verdict": "SKIPPED", "summary": "GEMINI_API_KEY not set", "fixes": []}

    b64_clean = (screenshot_b64 or "").strip()
    if "," in b64_clean and b64_clean.startswith("data:"):
        b64_clean = b64_clean.split(",", 1)[1]
    if not b64_clean:
        return {"ok": False, "verdict": "SKIPPED", "summary": "Empty screenshot", "fixes": []}

    valid_envs = {
        "flower_meadow", "mountain_waterfall", "royal_palace", "moonlit_lake",
        "rainy_street", "rooftop_city", "campfire_forest", "ancient_temple",
        "battlefield_fort", "sunrise_meadow",
    }
    valid_actions = {
        "slow_dance", "romantic_embrace", "walk_together", "sit_bench",
        "solo_look_moon", "kneel_pray", "sword_salute", "dramatic_confront",
        "hero_stand", "explain_present",
    }
    valid_cams = {
        "orbit_slow", "dolly_in_hero", "low_angle_epic",
        "over_shoulder", "crane_reveal", "silhouette_wide",
    }
    valid_prop_types = {
        "sword_glow", "war_banner", "shield_emblem", "torch_pillar", "throne_gold",
        "horse_silhouette", "flower_arch", "glowing_lantern", "floating_lotus",
        "heart_aura", "star_cluster", "crescent_moon", "crystal_pillar", "boat_wooden",
    }
    valid_anims = {"float_spin", "wave", "pulse_beat", "orbit_hero", "rise_up", "sway"}

    compact_scenes = [
        {
            "id": sc.get("id", idx),
            "caption": str(sc.get("caption") or "")[:90],
            "env": sc.get("env"),
            "action": sc.get("action"),
            "camera": sc.get("camera"),
            "camera_custom": sc.get("camera_custom"),
            "lighting_color": sc.get("lighting_color"),
            "sky_top": sc.get("sky_top"),
            "sky_horizon": sc.get("sky_horizon"),
            "scene_code": sc.get("scene_code") or [],
        }
        for idx, sc in enumerate(sampled_scenes or [])
    ]

    vision_prompt = (
        f"You are a Strict 3D Blender/Three.js Visual QA Director ({mode.upper()} mode, Title='{title[:80]}').\n"
        "Look closely at this rendered 3D contact-sheet screenshot. Each tile is labeled S<id> in the top-left.\n"
        f"Current scene blueprints:\n{json.dumps(compact_scenes, ensure_ascii=False)}\n\n"
        "Inspect the ACTUAL RENDERED PIXELS of every tile for:\n"
        "1. Too dark / underexposed / characters hard to see -> increase light_boost (1.2 to 1.8) & brighten sky/lighting_color.\n"
        "2. Camera blocked by prop/pillar, too far, or characters cut off -> set camera_custom {start:[x,y,z], end:[x,y,z], lookY:1.25} (x:-4..4, y:0.8..3.5, z:2.2..5.5).\n"
        "3. Environment or sky colors clash with the caption emotion -> fix env, sky_top, sky_horizon, lighting_color.\n"
        "4. Props (scene_code) floating weirdly, blocking faces, or missing -> return cleaner scene_code array (1-3 props).\n\n"
        f"Allowed env: {', '.join(sorted(valid_envs))}\n"
        f"Allowed action: {', '.join(sorted(valid_actions))}\n"
        f"Allowed camera: {', '.join(sorted(valid_cams))}\n"
        f"Allowed scene_code types: {', '.join(sorted(valid_prop_types))}\n"
        f"Allowed anim: {', '.join(sorted(valid_anims))}\n\n"
        'Return ONLY valid JSON: {"verdict": "PASS" or "FIXED", "summary": "short 1-line report of what you saw", '
        '"fixes": [{"id": 0, "reason": "short reason", "env": "...", "action": "...", "camera": "...", '
        '"camera_custom": {"start":[x,y,z],"end":[x,y,z],"lookY":1.25}, "sky_top": "#hex", "sky_horizon": "#hex", '
        '"lighting_color": "#hex", "light_boost": 1.35, "scene_code": [{"type":"...","x":0,"y":0,"z":-1.5,"scale":1.0,"color":"#hex","anim":"..."}]}]}\n'
        "If all tiles look crisp, well-lit, well-framed and emotionally accurate, return verdict='PASS' and fixes=[]."
    )

    for model in ("gemini-3-flash-preview", "gemini-2.0-flash"):
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                json={
                    "contents": [{
                        "parts": [
                            {"inline_data": {"mime_type": "image/jpeg", "data": b64_clean}},
                            {"text": vision_prompt},
                        ]
                    }],
                    "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 8192},
                },
                timeout=35,
            )
            if r.status_code != 200:
                print(f"⚠️ [Gemini Vision QA] {model} HTTP {r.status_code}: {r.text[:160]}")
                continue
            parsed = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
            raw_fixes = parsed.get("fixes") or []
            clean_fixes = []
            for fx in raw_fixes:
                if not isinstance(fx, dict) or "id" not in fx:
                    continue
                item: Dict[str, Any] = {"id": int(fx["id"]), "reason": str(fx.get("reason") or "Visual refinement")[:120]}
                if fx.get("env") in valid_envs:
                    item["env"] = fx["env"]
                if fx.get("action") in valid_actions:
                    item["action"] = fx["action"]
                if fx.get("camera") in valid_cams:
                    item["camera"] = fx["camera"]
                cc = fx.get("camera_custom")
                if isinstance(cc, dict) and isinstance(cc.get("start"), list) and isinstance(cc.get("end"), list) and len(cc["start"]) == 3 and len(cc["end"]) == 3:
                    item["camera_custom"] = {
                        "start": [max(-5.0, min(5.0, float(v))) for v in cc["start"]],
                        "end": [max(-5.0, min(5.0, float(v))) for v in cc["end"]],
                        "lookY": max(0.5, min(3.0, float(cc.get("lookY", 1.25)))),
                    }
                for ckey in ("sky_top", "sky_horizon", "lighting_color"):
                    cval = str(fx.get(ckey) or "").strip()
                    if cval.startswith("#") and len(cval) in (4, 7):
                        item[ckey] = cval
                if "light_boost" in fx:
                    try:
                        item["light_boost"] = max(0.85, min(2.0, float(fx["light_boost"])))
                    except Exception:
                        pass
                if isinstance(fx.get("scene_code"), list):
                    sc_list = []
                    for p in fx["scene_code"][:4]:
                        if not isinstance(p, dict) or p.get("type") not in valid_prop_types:
                            continue
                        sc_list.append({
                            "type": p["type"],
                            "x": max(-4.0, min(4.0, float(p.get("x", 0)))),
                            "y": max(0.0, min(3.8, float(p.get("y", 0)))),
                            "z": max(-5.0, min(2.0, float(p.get("z", -1.5)))),
                            "scale": max(0.5, min(2.0, float(p.get("scale", 1.0)))),
                            "color": str(p.get("color") or "#fbbf24") if str(p.get("color") or "").startswith("#") else "#fbbf24",
                            "anim": p.get("anim") if p.get("anim") in valid_anims else "float_spin",
                        })
                    if sc_list:
                        item["scene_code"] = sc_list
                clean_fixes.append(item)

            verdict = "FIXED" if clean_fixes else "PASS"
            summary = str(parsed.get("summary") or ("All sampled scenes look clean" if not clean_fixes else f"Fixed {len(clean_fixes)} scene(s)"))[:180]
            print(f"🔍 [Gemini Vision QA] ({model}) Verdict={verdict} | {summary}")
            return {"ok": True, "model": model, "verdict": verdict, "summary": summary, "fixes": clean_fixes}
        except Exception as e_vis:
            print(f"⚠️ [Gemini Vision QA] {model} failed: {e_vis}")

    return {"ok": False, "verdict": "FALLBACK", "summary": "Gemini Vision check unavailable", "fixes": []}


def verify_shot_frames_strict(
    strip_b64: str,
    shot: Dict[str, Any],
    mode: str = "song",
    title: str = "",
) -> Dict[str, Any]:
    """
    Strict 3-frame (Start / Mid / End) Gemini Vision QA for a SINGLE shot.
    - Uses responseMimeType='application/json' + strict responseSchema.
    - NEVER silently passes on API error, timeout, missing key, or broken JSON.
    """
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return {
            "ok": False,
            "verdict": "ERROR",
            "error": "GEMINI_API_KEY environment variable is missing. Cannot verify shot without Gemini Vision.",
        }

    b64_clean = (strip_b64 or "").strip()
    if "," in b64_clean and b64_clean.startswith("data:"):
        b64_clean = b64_clean.split(",", 1)[1]
    if not b64_clean:
        return {"ok": False, "verdict": "ERROR", "error": "Empty 3-frame screenshot strip received."}

    valid_envs = [
        "flower_meadow", "mountain_waterfall", "royal_palace", "moonlit_lake",
        "rainy_street", "rooftop_city", "campfire_forest", "ancient_temple",
        "battlefield_fort", "sunrise_meadow",
    ]
    valid_actions = [
        "slow_dance", "romantic_embrace", "walk_together", "sit_bench",
        "solo_look_moon", "kneel_pray", "sword_salute", "dramatic_confront",
        "hero_stand", "explain_present",
    ]
    valid_exprs = ["neutral", "smile", "sad", "sing", "shock", "determined", "blink_soft"]
    valid_cams = [
        "orbit_slow", "dolly_in_hero", "low_angle_epic",
        "over_shoulder", "crane_reveal", "silhouette_wide",
    ]
    valid_prop_types = [
        "sword_glow", "war_banner", "shield_emblem", "torch_pillar", "throne_gold",
        "horse_silhouette", "flower_arch", "glowing_lantern", "floating_lotus",
        "heart_aura", "star_cluster", "crescent_moon", "crystal_pillar", "boat_wooden",
    ]
    valid_anims = ["float_spin", "wave", "pulse_beat", "orbit_hero", "rise_up", "sway"]

    response_schema = {
        "type": "OBJECT",
        "properties": {
            "verdict": {"type": "STRING", "enum": ["PASS", "FAIL"]},
            "action_matches_line": {"type": "BOOLEAN"},
            "motion_across_frames": {"type": "BOOLEAN"},
            "face_visible": {"type": "BOOLEAN"},
            "limbs_clean": {"type": "BOOLEAN"},
            "lighting_ok": {"type": "BOOLEAN"},
            "camera_ok": {"type": "BOOLEAN"},
            "reason": {"type": "STRING"},
            "fix": {
                "type": "OBJECT",
                "properties": {
                    "env": {"type": "STRING"},
                    "action": {"type": "STRING"},
                    "facial_expr": {"type": "STRING"},
                    "camera": {"type": "STRING"},
                    "sky_top": {"type": "STRING"},
                    "sky_horizon": {"type": "STRING"},
                    "lighting_color": {"type": "STRING"},
                    "light_boost": {"type": "NUMBER"},
                    "camera_custom": {
                        "type": "OBJECT",
                        "properties": {
                            "start": {"type": "ARRAY", "items": {"type": "NUMBER"}},
                            "end": {"type": "ARRAY", "items": {"type": "NUMBER"}},
                            "lookY": {"type": "NUMBER"},
                        },
                    },
                    "scene_code": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "type": {"type": "STRING"},
                                "x": {"type": "NUMBER"},
                                "y": {"type": "NUMBER"},
                                "z": {"type": "NUMBER"},
                                "scale": {"type": "NUMBER"},
                                "color": {"type": "STRING"},
                                "anim": {"type": "STRING"},
                            },
                        },
                    },
                },
            },
        },
        "required": [
            "verdict", "action_matches_line", "motion_across_frames",
            "face_visible", "limbs_clean", "lighting_ok", "camera_ok", "reason",
        ],
    }

    shot_summary = {
        "id": shot.get("id", 0),
        "time_range": shot.get("time_range", ""),
        "line": str(shot.get("caption") or shot.get("vo") or "")[:140],
        "meaning": str(shot.get("meaning") or "")[:140],
        "env": shot.get("env"),
        "action": shot.get("action"),
        "facial_expr": shot.get("facial_expr", "neutral"),
        "camera": shot.get("camera"),
        "camera_custom": shot.get("camera_custom"),
        "lighting_color": shot.get("lighting_color"),
        "scene_code": shot.get("scene_code") or [],
    }

    prompt = (
        f"You are a Strict 3D Visual QA Inspector ({mode.upper()}, Title='{title[:80]}').\n"
        "This image shows 3 frames of ONE shot side-by-side: LEFT=Start, CENTER=Mid, RIGHT=End.\n"
        f"Planned Shot:\n{json.dumps(shot_summary, ensure_ascii=False)}\n\n"
        "Check ALL 6 questions strictly:\n"
        "1. action_matches_line: Does the character pose/environment match the line & meaning?\n"
        "2. motion_across_frames: Is there clear visible movement between Left, Center, and Right frames?\n"
        "3. face_visible: Can you clearly see the character's face/head (not hidden behind props or turned away in darkness)?\n"
        "4. limbs_clean: Are arms/legs natural (not twisted inside torso, floating, or clipping into ground/props)?\n"
        "5. lighting_ok: Is the scene well-lit (not too dark/underexposed)?\n"
        "6. camera_ok: Is the camera framing good (not blocked by pillars/trees, characters not cut off)?\n\n"
        "If ANY of the 6 checks fails, set verdict='FAIL', explain clearly in 'reason', and provide concrete 'fix' values.\n"
        f"Allowed env: {', '.join(valid_envs)}\n"
        f"Allowed action: {', '.join(valid_actions)}\n"
        f"Allowed facial_expr: {', '.join(valid_exprs)}\n"
        f"Allowed camera: {', '.join(valid_cams)}\n"
        f"Allowed scene_code types: {', '.join(valid_prop_types)}\n"
        f"Allowed anim: {', '.join(valid_anims)}"
    )

    import time
    last_err = "Unknown Gemini error"
    for attempt_idx, model in enumerate(("gemini-3-flash-preview", "gemini-3-flash-preview", "gemini-2.0-flash")):
        if attempt_idx > 0:
            time.sleep(1.5)
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                json={
                    "contents": [{
                        "parts": [
                            {"inline_data": {"mime_type": "image/jpeg", "data": b64_clean}},
                            {"text": prompt},
                        ]
                    }],
                    "generationConfig": {
                        "responseMimeType": "application/json",
                        "responseSchema": response_schema,
                        "maxOutputTokens": 2048,
                    },
                },
                timeout=45,
            )
            if r.status_code != 200:
                last_err = f"{model} HTTP {r.status_code}: {r.text[:160]}"
                continue

            raw_text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(raw_text)
            verdict = str(parsed.get("verdict") or "").upper()
            if verdict not in ("PASS", "FAIL"):
                last_err = f"{model} invalid verdict '{verdict}'"
                continue

            checks_ok = all(
                bool(parsed.get(k))
                for k in ("action_matches_line", "motion_across_frames", "face_visible", "limbs_clean", "lighting_ok", "camera_ok")
            )
            if not checks_ok:
                verdict = "FAIL"

            clean_fix: Dict[str, Any] = {}
            raw_fix = parsed.get("fix") or {}
            if isinstance(raw_fix, dict):
                if raw_fix.get("env") in valid_envs:
                    clean_fix["env"] = raw_fix["env"]
                if raw_fix.get("action") in valid_actions:
                    clean_fix["action"] = raw_fix["action"]
                if raw_fix.get("facial_expr") in valid_exprs:
                    clean_fix["facial_expr"] = raw_fix["facial_expr"]
                if raw_fix.get("camera") in valid_cams:
                    clean_fix["camera"] = raw_fix["camera"]
                cc = raw_fix.get("camera_custom")
                if isinstance(cc, dict) and isinstance(cc.get("start"), list) and isinstance(cc.get("end"), list) and len(cc["start"]) == 3 and len(cc["end"]) == 3:
                    clean_fix["camera_custom"] = {
                        "start": [max(-5.0, min(5.0, float(v))) for v in cc["start"]],
                        "end": [max(-5.0, min(5.0, float(v))) for v in cc["end"]],
                        "lookY": max(0.5, min(3.0, float(cc.get("lookY", 1.25)))),
                    }
                for ckey in ("sky_top", "sky_horizon", "lighting_color"):
                    cval = str(raw_fix.get(ckey) or "").strip()
                    if cval.startswith("#") and len(cval) in (4, 7):
                        clean_fix[ckey] = cval
                if "light_boost" in raw_fix:
                    try:
                        clean_fix["light_boost"] = max(0.85, min(2.0, float(raw_fix["light_boost"])))
                    except Exception:
                        pass
                if isinstance(raw_fix.get("scene_code"), list):
                    sc_list = []
                    for p in raw_fix["scene_code"][:4]:
                        if not isinstance(p, dict) or p.get("type") not in valid_prop_types:
                            continue
                        sc_list.append({
                            "type": p["type"],
                            "x": max(-4.0, min(4.0, float(p.get("x", 0)))),
                            "y": max(0.0, min(3.8, float(p.get("y", 0)))),
                            "z": max(-5.0, min(2.0, float(p.get("z", -1.5)))),
                            "scale": max(0.5, min(2.0, float(p.get("scale", 1.0)))),
                            "color": str(p.get("color") or "#fbbf24") if str(p.get("color") or "").startswith("#") else "#fbbf24",
                            "anim": p.get("anim") if p.get("anim") in valid_anims else "float_spin",
                        })
                    if sc_list:
                        clean_fix["scene_code"] = sc_list

            return {
                "ok": True,
                "model": model,
                "verdict": verdict,
                "checks": {
                    "action_matches_line": bool(parsed.get("action_matches_line")),
                    "motion_across_frames": bool(parsed.get("motion_across_frames")),
                    "face_visible": bool(parsed.get("face_visible")),
                    "limbs_clean": bool(parsed.get("limbs_clean")),
                    "lighting_ok": bool(parsed.get("lighting_ok")),
                    "camera_ok": bool(parsed.get("camera_ok")),
                },
                "reason": str(parsed.get("reason") or "")[:220],
                "fix": clean_fix,
            }
        except Exception as e_strict:
            last_err = f"{model} error: {str(e_strict)[:160]}"

    return {"ok": False, "verdict": "ERROR", "error": last_err}
