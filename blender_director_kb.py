"""
blender_director_kb.py - Fast Clustered Scene Direction Lookup Engine for CATELL
===============================================================================
Powered by 190+ minutes of studied Professor Of How, Jared Owen, and Zack D Films
videos stored in `study_vault/clusters/blender_director_clusters.json`.

Given any narration script / subtitle cues, classifies every line into:
  - Genre pacing & exact shot duration (2.8s nuclear -> 9.0s technical cutaway)
  - When to PAUSE / HOLD ("kab rukna he" + exact silent beat duration)
  - Cutout / overlay style (Green proxy + Red threat, Newspaper + marker sweep,
    3D Pedestal Step Chain, Pinboard Strings, X-ray Anatomy, Scale Lineup)
  - Exact Camera Angle, Lens, Color Filter/Lighting Grade, and SFX trigger.
"""
import json
import os
import re
from typing import Any, Dict, List

V5_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "study_vault", "clusters", "blender_master_craft_v5.json"
)
CLUSTERS_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "study_vault", "clusters", "blender_director_clusters.json"
)
SKILL_CLUSTERS_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    ".agents", "skills", "cartoon-blender-new", "resources", "director_clusters.json"
)

_CACHE: Dict[str, Any] = {}


def load_clusters() -> Dict[str, Any]:
    global _CACHE
    if _CACHE:
        return _CACHE
    for p in (V5_PATH, SKILL_CLUSTERS_PATH, CLUSTERS_PATH):
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                _CACHE = json.load(f)
                return _CACHE
    return {}


def _match_best(text: str, bucket: Dict[str, Dict[str, Any]], cue_key: str, default_key: str) -> str:
    tl = (text or "").lower()
    best_k, best_s = default_key, 0
    for k, rule in bucket.items():
        score = sum(1 for c in rule.get(cue_key, []) if c.lower() in tl)
        if score > best_s:
            best_s, best_k = score, k
    return best_k


def direct_scene(narration_text: str, topic: str = "", scene_idx: int = 0, total_scenes: int = 10, aspect: str = "16:9") -> Dict[str, Any]:
    """
    Returns complete shot-by-shot Blender/AE direction blueprint + v5.0 Master Craft
    engineering constraints for a narration line (`aspect="9:16"` or `"16:9"`).
    """
    kb = load_clusters()
    cl = kb.get("clusters", {})
    v5 = kb.get("v5_craft_engineering_rules", {})
    combined = f"{topic} {narration_text}"

    # 1. Determine genre pacing across all 9 studied templates
    pacing_map = cl.get("1_shot_pacing_and_camera", {})
    if any(w in combined.lower() for w in ("rana sanga", "maharana", "rajput", "shoorveer", "khanwa", "haldighati", "chittorgarh", "talwar", "राणा", "शूरवीर", "मेवाड़")):
        genre = "shoorveer_war_anthem"
    elif any(w in combined.lower() for w in ("nuclear", "explosion", "bomb", "crisis", "200 crore", "तबाही", "न्यूक्लियर")):
        genre = "nuclear_disaster_urgent"
    elif any(w in combined.lower() for w in ("jewel", "heist", "robbery", "mystery", "vault", "चोरी", "डकैती", "रहस्य")):
        genre = "fern_mystery_cinema"
    elif any(w in combined.lower() for w in ("reactor", "power plant", "fluid", "cooling", "रिएक्टर")):
        genre = "animagraffs_continuous_tour"
    elif any(w in combined.lower() for w in ("kaise kaam", "spacecraft", "spacesuit", "mechanism", "valve", "engine", "मशीन")):
        genre = "blender_technical_cutaway"
    elif any(w in combined.lower() for w in ("saddam", "bunker", "manhunt", "raid", "gaddha", "बंकर")):
        genre = "manhunt_thriller_bunker"
    elif any(w in combined.lower() for w in ("kakori", "train", "1947", "1971", "काकोरी", "ट्रेन")):
        genre = "historical_heist_thriller"
    elif any(w in combined.lower() for w in ("war", "india", "pakistan", "starlink", "jio", "vs", "युद्ध", "तुलना")):
        genre = "geopolitics_tech_comparison"
    else:
        genre = "crime_investigation_social"

    # 2. Check pause / hold trigger ("kab rukna he")
    pause_rule = None
    for pk, pr in cl.get("2_pause_and_hold_rules", {}).items():
        if any(c.lower() in narration_text.lower() for c in pr.get("trigger_cues", [])):
            pause_rule = {"type": pk, **pr}
            break
    if pause_rule is None and scene_idx == 0:
        pr0 = cl.get("2_pause_and_hold_rules", {}).get("cold_open_quote_drop", {})
        pause_rule = {"type": "cold_open_quote_drop", **pr0}

    # 3. Cutout / overlay rule
    cutout_bucket = cl.get("3_cutout_and_overlay_grammar", {})
    cutout_type = _match_best(narration_text, cutout_bucket, "cues", "floating_stat_pill_and_ratio_array")

    # 4. 3D Cutaway / diorama archetype
    cutaway_bucket = cl.get("4_blender_3d_cutaway_and_lineup", {})
    cutaway_type = _match_best(narration_text, cutaway_bucket, "cues", "3d_perspective_timeline_runway")

    # 5. Color filter / lighting grade
    filter_bucket = cl.get("5_color_grade_and_filter_rules", {})
    filter_type = _match_best(narration_text, filter_bucket, "cues", "cold_hospital_teal")

    # 6. SFX triggers
    sfx_list = []
    for sfx_name, cues in cl.get("6_sound_design_triggers", {}).items():
        if any(c.lower() in narration_text.lower() for c in cues):
            sfx_list.append(sfx_name)
    if not sfx_list:
        sfx_list = ["whoosh_whip"]

    is_reel = (aspect == "9:16")
    return {
        "scene_idx": scene_idx,
        "aspect": aspect,
        "genre_profile": "short_story_viral_3d" if is_reel else genre,
        "pacing_and_camera": pacing_map.get("short_story_viral_3d" if is_reel else genre, {}),
        "pause_hold": pause_rule,
        "cutout_style": {"type": cutout_type, **cutout_bucket.get(cutout_type, {})},
        "blender_3d_setup": {"type": cutaway_type, **cutaway_bucket.get(cutaway_type, {})},
        "color_filter": {"type": filter_type, **filter_bucket.get(filter_type, {})},
        "sfx": sfx_list,
        "v5_craft": {
            "reels_9x16": v5.get("1_9x16_vertical_reels_grammar", {}) if is_reel else None,
            "three_plane_dof": v5.get("2_three_plane_staging_and_dof", {}),
            "color_60_30_10": v5.get("3_color_60_30_10_and_contrast_curve", {}),
            "geometry_standards": v5.get("4_blender_geometry_detail_standards", {}),
            "compositor_and_audio": v5.get("5_compositor_and_audio_sync", {}),
        },
    }


def plan_full_script(lines: List[str], topic: str = "", aspect: str = "16:9") -> List[Dict[str, Any]]:
    return [direct_scene(ln, topic=topic, scene_idx=i, total_scenes=len(lines), aspect=aspect) for i, ln in enumerate(lines)]


if __name__ == "__main__":
    sample_lines = [
        "3 दिसंबर 1984 की रात यूनियन कार्बाइड प्लांट के टैंक E-610 से जहरीली गैस लीक हो गई।",
        "लेकिन हर बार की तरह शुरू से शुरू करते हैं। 1979 में भोपाल में यह फैक्ट्री क्यों बनाई गई?",
        "गले में पानी देखते ही खतरनाक झटके लगने लगते हैं और फेफड़ों में ज़हर भर जाता है।",
        "सुप्रीम कोर्ट और WHO की रिपोर्ट के मुताबिक 5 लाख से ज्यादा लोग प्रभावित हुए।",
        "Step 1 से Step 3 तक इस समस्या का असली सॉल्यूशन क्या है?",
    ]
    out = plan_full_script(sample_lines, topic="Bhopal Gas Leak & Safety Solution")
    for item in out:
        print(
            f"S{item['scene_idx']}: genre={item['genre_profile']} (shot~{item['pacing_and_camera'].get('avg_shot_s')}s) "
            f"| filter={item['color_filter']['type']} | cutout={item['cutout_style']['type']} "
            f"| 3D={item['blender_3d_setup']['type']} | pause={item['pause_hold']['type'] if item['pause_hold'] else 'none'} | sfx={item['sfx']}"
        )
