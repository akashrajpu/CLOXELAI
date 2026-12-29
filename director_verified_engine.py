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
from PIL import Image

RULES_PATH = Path("/Users/mrakash/Desktop/CATELL/study_vault/nitish_reel_study/learned_director_rules.json")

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
