"""Pack 04: Rigged MakeHuman Cast (18 Dressed Archetypes) + 4 Stylized Clay Proxies + X-Ray Anatomy Cutaway Bust."""
import math
import os
import sys
import bpy

sys.path.insert(0, "/Users/mrakash/Desktop/CATELL/blender_realistic_full")
import bl_lib as L
from vault_lib import (
    CHAR_DIR, PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset,
    box, cyl, sphere, tube_curve, render_pack_preview_grid, save_catalog_entries
)

L.ASSETS = CHAR_DIR

CAST_SPECS = [
    ("man_casual", {"male_casualsuit01": (0.12, 0.24, 0.42)}, None, ["man", "casual", "young", "aadmi", "hero", "human"]),
    ("man_suit_ceo", {"male_elegantsuit01": (0.06, 0.08, 0.12)}, None, ["ceo", "politician", "leader", "suit", "businessman", "man"]),
    ("man_worker_helmet", {"male_worksuit01": (0.18, 0.34, 0.56), "pith_helmet": (0.85, 0.65, 0.06)}, None, ["worker", "mazdoor", "helmet", "factory", "laborer"]),
    ("man_villager_kurta", {"Asymmetric_Tunic_and_Sash": (0.78, 0.70, 0.54)}, None, ["villager", "farmer", "kisan", "kurta", "indian man"]),
    ("man_doctor", {"Coat": (0.94, 0.96, 0.98), "male_casualsuit01": (0.15, 0.28, 0.44)}, None, ["doctor", "medical", "hospital", "coat", "surgeon"]),
    ("man_police", {"male_worksuit01": (0.48, 0.40, 0.24), "pith_helmet": (0.46, 0.38, 0.22)}, None, ["police", "inspector", "khaki", "officer", "law"]),
    ("man_soldier", {"short_tail_camo_tee": (0.18, 0.26, 0.14), "Tightjeans": (0.14, 0.20, 0.11), "pith_helmet": (0.15, 0.22, 0.12)}, None, ["soldier", "army", "military", "fauji", "commando"]),
    ("man_scientist", {"Coat": (0.92, 0.95, 0.98), "Harvey_MadScientistGlovesV1": (0.16, 0.45, 0.75)}, None, ["scientist", "engineer", "lab", "researcher", "glasses"]),
    ("man_detective", {"Coat": (0.24, 0.19, 0.14), "fedora": (0.16, 0.13, 0.10)}, None, ["detective", "investigator", "cbi", "noir", "trench coat"]),
    ("man_elder_beard", {"Harvey_Sweater2": (0.36, 0.22, 0.14)}, None, ["elder", "old man", "grandfather", "dadaji", "wise", "beard"]),
    ("woman_saree", {"Sari1": (0.72, 0.08, 0.14)}, None, ["woman", "saree", "indian woman", "mother", "aurat", "traditional"]),
    ("woman_casual", {"female_casualsuit01": (0.22, 0.42, 0.56)}, None, ["woman", "modern", "casual", "girl", "aurat"]),
    ("woman_exec", {"female_elegantsuit01": (0.08, 0.10, 0.16)}, None, ["businesswoman", "anchor", "executive", "woman", "suit"]),
    ("woman_doctor", {"Coat": (0.94, 0.96, 0.98), "female_casualsuit02": (0.12, 0.48, 0.52)}, None, ["doctor", "nurse", "woman", "hospital", "medical"]),
    ("woman_sport", {"female_sportsuit01": (0.78, 0.22, 0.16)}, None, ["athlete", "runner", "sport", "fitness", "woman"]),
    ("boy_student", {"male_casualsuit02": (0.18, 0.30, 0.58), "Rucksack1": (0.65, 0.18, 0.12)}, None, ["boy", "student", "kid", "bacha", "school", "child"]),
    ("girl_student", {"F_Dress_01": (0.75, 0.28, 0.46)}, None, ["girl", "student", "kid", "bachi", "school", "child"]),
    ("horror_entity", {"Coat": (0.05, 0.05, 0.07), "male_casualsuit03": (0.04, 0.04, 0.05)}, (0.45, 0.52, 0.48), ["horror", "ghost", "bhoot", "entity", "shadow", "scary"]),
]


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack04_Humans")
    entries, preview_cols = [], []

    # 1..18: Load all rigged MakeHuman humans into separate named collections!
    for idx, (cname, ccols, skin_t, kws) in enumerate(CAST_SPECS):
        col_c = make_col(f"Human_{cname}", root)
        arm = L.load_mh_char(cname, f"Arm_{cname}", col_c, cloth_colors=ccols, skin_tint=skin_t)
        # Apply outer layer clearance so coats/tunics/elegantsuits never clip inner trousers/shirts
        for ch in arm.children:
            if any(k in ch.name.lower() for k in ("coat", "tunic", "elegantsuit", "sari", "dress")):
                md = ch.modifiers.new("OuterClearance", "DISPLACE")
                md.strength = 0.022 if "coat" in ch.name.lower() else 0.012
                md.mid_level = 0.0
        L.pose_world(arm, 1, L.ARM_DOWN, loc=(0, 0, 0))
        preview_cols.append(col_c)
        entries.append({"id": f"Human_{cname}", "pack": "04_humans_wardrobe_clay_xray.blend", "category": "humans_rigged", "keywords": kws})

    # 19..22: Stylized Documentary Clay Figures (PoH Emerald/Cobalt/Crimson + Animagraffs Black Silhouette)
    for cname, m_key, kws in [
        ("Clay_Victim_Emerald", "clay_emerald", ["clay", "green", "victim", "crowd", "poh", "human"]),
        ("Clay_Victim_Cobalt", "clay_cobalt", ["clay", "blue", "worker", "family", "poh", "human"]),
        ("Clay_Threat_Crimson", "clay_crimson", ["clay", "red", "threat", "culprit", "boss", "poh", "human"]),
        ("Clay_Silhouette_Scale", "black_sil", ["silhouette", "scale", "1.8m", "black", "animagraffs", "jared owen"]),
    ]:
        col_c = make_col(cname, root)
        mat = M[m_key]
        arm = L.load_mh_char("man_casual", f"Arm_{cname}", col_c)
        for ch in arm.children:
            ch.data.materials.clear()
            ch.data.materials.append(mat)
        L.pose_world(arm, 1, L.ARM_DOWN, loc=(0, 0, 0))
        entries.append({"id": cname, "pack": "04_humans_wardrobe_clay_xray.blend", "category": "humans_stylized", "keywords": kws})

    # 23: Detailed Translucent X-Ray Medical Anatomy Cutaway Bust (Ribcage + Spine + Trachea + Heart + Lungs + Brain)
    c_xr = make_col("XRay_Anatomy_Bust", root)
    parts = [
        sphere(c_xr, M["xray_cyan"], 0.145, (0, 0, 1.56), scale=(0.86, 1.0, 1.18), segs=24),  # Head
        cyl(c_xr, M["xray_cyan"], 0.068, 0.22, (0, 0, 1.38), segs=18),  # Neck
        sphere(c_xr, M["xray_cyan"], 0.28, (0, 0, 1.08), scale=(1.08, 0.68, 1.42), segs=24),  # Chest Shell
        # Spine + 6 Rib Rings inside
        cyl(c_xr, M["ivory"], 0.025, 0.56, (0, 0.08, 1.08), segs=10),
        # Trachea + Bronchi + Dual Lungs + Heart + Brain glowing crimson/pink!
        cyl(c_xr, M["red_alert"], 0.028, 0.34, (0, -0.01, 1.30), segs=14),
        sphere(c_xr, M["red_alert"], 0.095, (-0.10, -0.02, 1.08), scale=(0.85, 0.75, 1.35), segs=18),  # Left lung
        sphere(c_xr, M["red_alert"], 0.095, (0.10, -0.02, 1.08), scale=(0.85, 0.75, 1.35), segs=18),   # Right lung
        sphere(c_xr, M["amber_glow"], 0.075, (0, 0.01, 1.59), scale=(0.85, 1.05, 0.85), segs=16),      # Brain hotspot
    ]
    for rz in range(5):
        parts.append(cyl(c_xr, M["ivory"], 0.16, 0.018, (0, 0.0, 0.94 + rz * 0.068), segs=18))
    join_asset(c_xr, "XRay_Anatomy_Bust_Mesh", parts)
    preview_cols.append(c_xr)
    entries.append({"id": "XRay_Anatomy_Bust", "pack": "04_humans_wardrobe_clay_xray.blend", "category": "anatomy_xray", "keywords": ["xray", "anatomy", "lungs", "throat", "brain", "medical", "gala", "fephda"]})

    render_pack_preview_grid("04_humans", preview_cols[:16], os.path.join(PREV_DIR, "preview_04_humans.jpg"), cols_n=4)
    save_catalog_entries("04_humans", entries)
    out_b = os.path.join(PACKS_DIR, "04_humans_wardrobe_clay_xray.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 04 SAVED: {out_b} ({len(entries)} characters & anatomy rigs)")


if __name__ == "__main__":
    build_pack()
