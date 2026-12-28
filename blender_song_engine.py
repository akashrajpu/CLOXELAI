"""
blender_song_engine.py — Photorealistic 3D Blender + Animated Rigs & 2.5D Cutout Song Engine
=============================================================================================
Upgraded cleanly after deep study of QHXfx7C4WUE (0:10-0:28) & Rajput Cinema Crafts:
  - Layer 1: Atmospheric crimson-charcoal / kesariya gradient sky + cratered Blood-Eclipse Moon
  - Layer 2: Real Ashlar Stone Fort Walls, Watchtowers, Voussoir Archways, Peeling-Plaster Chhatri Domes & Ridged Aravalli Crags (PolyHaven 4-map PBR + physical beveled blocks, NO cartoon cylinders/cones!)
  - Layer 3: Live 22-Bone Rigged Warhorse (Gallop / Rear / Trot) + MakeHuman Rigged Rajput Warriors (Kavach, Talwar, Dhal, Pagdi, Wave-Cloth Cape — true animated motion, NO frozen statues!)
  - Layer 4: Verified Clean Epic Artworks/Cutouts inside parchment chronicles & shrines (zero checkerboards, zero clipart!)
  - Layer 5: f/2.0 DOF Out-of-Focus Lens Bokeh Fire Orbs + Flickering Wall Torches + Animated Wave Bhagwa Flag
  - Layer 6: Chrome Kohinoor Devanagari Gold / Saffron / Fire Typography + FFmpeg Whip Blur / Optical Flare / Vignette
"""
import json
import math
import os
import random
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = os.path.join(SCRIPT_DIR, "blender_asset_vault")
if VAULT_DIR not in sys.path:
    sys.path.insert(0, VAULT_DIR)

CUT_DIR = "/Users/mrakash/.gemini/antigravity/brain/5f8dd979-890e-459f-be50-1b375fed88e9/scratch/rajput_pin_cutouts"
ALT_PIN_DIR = "/Users/mrakash/.gemini/antigravity/brain/5f8dd979-890e-459f-be50-1b375fed88e9/scratch/pin_test"

# Exact 32-scene choreography synced 1-to-1 to zaOgZ2eghWk (RAJPUT ANTHEM - AJAY CHAUHAN, 152.09s)
RAJPUT_ANTHEM_SCENES = [
    {"id": "s00", "t0": 0.0, "t1": 3.0, "l1": "शूरवीर गाथा", "l2": "राणा जी • राजपूताना शौर्य", "tstyle": "gold_chisel", "tpos": "sky_top",
     "set": "fort_watchtower_warrior", "action": "sword_raise", "cut": None, "cam": "push_in", "grade": "crimson", "trans": "fade"},
    {"id": "s01", "t0": 3.0, "t1": 7.2, "l1": "मनै राणा जी चावे", "l2": "विजय या वीरगति", "tstyle": "saffron_sky", "tpos": "sky_left",
     "set": "arch_chhatri_flythrough", "action": "trot", "cut": None, "cam": "arch_flythrough", "grade": "kesariya", "trans": "whip"},
    {"id": "s02", "t0": 7.2, "t1": 12.2, "l1": "युद्ध टाले ना टाले", "l2": "म्हारी राजपूत मति", "tstyle": "gold_chisel", "tpos": "sky_right",
     "set": "parchment_chronicle", "prop": "Mewar_Parchment_War_Map", "cut": f"{CUT_DIR}/pratap_hero_0.png", "cam": "orbit_right", "grade": "crimson", "trans": "flare"},
    {"id": "s03", "t0": 12.2, "t1": 16.0, "l1": "पांव कदे पीछे हटे नहीं", "l2": "म्हारे राणा जी", "tstyle": "fire_impact", "tpos": "sky_left",
     "set": "cheetak_rear_moon", "action": "rear", "cut": None, "cam": "whip_push", "grade": "crimson", "trans": "whip"},
    {"id": "s04", "t0": 16.0, "t1": 19.8, "l1": "जद अड़े कहीं फिर", "l2": "दो हिस्सों में बांट दिया", "tstyle": "gold_chisel", "tpos": "sky_left",
     "set": "warrior_fort_duel", "action": "sword_slash", "cut": None, "cam": "orbit_left", "grade": "crimson", "trans": "slash"},
    {"id": "s05", "t0": 19.8, "t1": 22.8, "l1": "बहलोल खान को", "l2": "काट दिया", "tstyle": "fire_impact", "tpos": "center_low",
     "set": "macro_weapon_crest", "prop": "Rajput_Talwar_Gold_Hilt", "cut": None, "cam": "whip_push", "grade": "crimson", "trans": "flare"},
    {"id": "s06", "t0": 22.8, "t1": 25.5, "l1": "दुश्मन थर थर कांपे", "l2": "घोड़े सटपट भागे", "tstyle": "saffron_sky", "tpos": "sky_top",
     "set": "cavalry_gallop", "action": "gallop", "cut": None, "cam": "dolly_left", "grade": "kesariya", "trans": "whip"},
    {"id": "s07", "t0": 25.5, "t1": 28.5, "l1": "मुगल सेनाएं आगे आगे", "l2": "राणा पीछे भागे", "tstyle": "saffron_sky", "tpos": "sky_right",
     "set": "cavalry_gallop", "action": "gallop", "cut": f"{CUT_DIR}/cavalry_battle_1.png", "cam": "dolly_right", "grade": "kesariya", "trans": "whip"},
    {"id": "s08", "t0": 28.5, "t1": 31.2, "l1": "पानी से ज्यादा बहा खून", "l2": "ये है राजपूती जुनून", "tstyle": "fire_impact", "tpos": "sky_top",
     "set": "fort_watchtower_warrior", "action": "sword_slash", "cut": f"{ALT_PIN_DIR}/hero_cutout_0.png", "cam": "push_in", "grade": "crimson", "trans": "flare"},
    {"id": "s09", "t0": 31.2, "t1": 34.4, "l1": "सर हाथ से वार डाले", "l2": "कुछ भाले से मार डाले", "tstyle": "gold_chisel", "tpos": "center_low",
     "set": "macro_weapon_crest", "prop": "Crossed_Khanda_Swords_Emblem", "cut": None, "cam": "orbit_left", "grade": "crimson", "trans": "slash"},
    {"id": "s10", "t0": 34.4, "t1": 37.8, "l1": "कुछ रण छोड़ भागे", "l2": "कुछ तन छोड़ भागे", "tstyle": "saffron_sky", "tpos": "sky_left",
     "set": "aravalli_warrior_stand", "action": "sword_raise", "cut": f"{ALT_PIN_DIR}/hero_cutout_1.png", "cam": "crane_up", "grade": "kesariya", "trans": "whip"},
    {"id": "s11", "t0": 37.8, "t1": 41.2, "l1": "आगे आगे रणभूमि में", "l2": "राजपूत आगे", "tstyle": "gold_chisel", "tpos": "sky_top",
     "set": "arch_chhatri_flythrough", "action": "sword_raise", "cut": None, "cam": "push_in", "grade": "kesariya", "trans": "whip"},
    {"id": "s12", "t0": 41.2, "t1": 43.8, "l1": "जय राणा प्रताप", "l2": "जय राणा जी की", "tstyle": "fire_impact", "tpos": "sky_right",
     "set": "cheetak_rear_moon", "action": "rear", "cut": f"{CUT_DIR}/pratap_horse_0.png", "cam": "orbit_right", "grade": "kesariya", "trans": "flare"},
    {"id": "s13", "t0": 43.8, "t1": 46.8, "l1": "जय रामचंद्र जी की", "l2": "जय कान्हा जी की", "tstyle": "gold_chisel", "tpos": "sky_left",
     "set": "temple_shrine_cutout", "prop": "Ram_Mandir_Ayodhya", "cut": f"{CUT_DIR}/ram_krishna_1.png", "cam": "push_in", "grade": "kesariya", "trans": "flare"},
    {"id": "s14", "t0": 46.8, "t1": 49.4, "l1": "तलवारें खून मांगती है", "l2": "बेटा पानी नहीं", "tstyle": "fire_impact", "tpos": "sky_top",
     "set": "macro_weapon_crest", "prop": "Warrior_Armored_Gauntlet_Grip", "cut": None, "cam": "whip_push", "grade": "crimson", "trans": "slash"},
    {"id": "s15", "t0": 49.4, "t1": 51.6, "l1": "ये इतिहास है बेटा", "l2": "कहानी नहीं", "tstyle": "gold_chisel", "tpos": "center_low",
     "set": "fort_watchtower_warrior", "action": "sword_raise", "cut": f"{CUT_DIR}/rajput_fort_0.png", "cam": "dolly_left", "grade": "crimson", "trans": "whip"},
    {"id": "s16", "t0": 51.6, "t1": 56.2, "l1": "14 साल के बालक मर मिट गए", "l2": "मिट्टी में मिली जवानी यहीं", "tstyle": "saffron_sky", "tpos": "sky_top",
     "set": "fort_watchtower_warrior", "action": "sword_slash", "cut": None, "cam": "orbit_left", "grade": "crimson", "trans": "whip"},
    {"id": "s17", "t0": 56.2, "t1": 59.5, "l1": "जय भवानी!", "l2": "रणभेरी शंखनाद", "tstyle": "fire_impact", "tpos": "center_low",
     "set": "bhawani_shakti_crest", "prop": "Agni_Fire_Ring_Emblem", "cut": f"{CUT_DIR}/bhawani_trishul_1.png", "cam": "whip_push", "grade": "crimson", "trans": "flare"},
    {"id": "s18", "t0": 59.5, "t1": 64.5, "l1": "मनै राणा जी चावे", "l2": "विजय या वीरगति", "tstyle": "gold_chisel", "tpos": "sky_right",
     "set": "cheetak_rear_moon", "action": "rear", "cut": None, "cam": "orbit_right", "grade": "crimson", "trans": "whip"},
    {"id": "s19", "t0": 64.5, "t1": 69.2, "l1": "युद्ध टाले ना टाले", "l2": "म्हारी राजपूत मति", "tstyle": "gold_chisel", "tpos": "sky_left",
     "set": "macro_weapon_crest", "prop": "Surya_Chakra_War_Wheel", "cut": f"{CUT_DIR}/pratap_hero_0.png", "cam": "push_in", "grade": "crimson", "trans": "slash"},
    {"id": "s20", "t0": 69.2, "t1": 74.2, "l1": "मनै राणा जी चावे", "l2": "विजय या वीरगति", "tstyle": "saffron_sky", "tpos": "sky_top",
     "set": "arch_chhatri_flythrough", "action": "trot", "cut": None, "cam": "arch_flythrough", "grade": "kesariya", "trans": "whip"},
    {"id": "s21", "t0": 74.2, "t1": 79.4, "l1": "युद्ध टाले ना टाले", "l2": "म्हारी राजपूत मति", "tstyle": "gold_chisel", "tpos": "sky_top",
     "set": "temple_shrine_cutout", "prop": "Kedarnath_Temple_Himalaya", "cut": f"{CUT_DIR}/bhawani_trishul_0.png", "cam": "arch_flythrough", "grade": "crimson", "trans": "flare"},
    {"id": "s22", "t0": 79.4, "t1": 83.8, "l1": "ये विजय तिलक है माटी का", "l2": "राणा प्रताप और भाटी का", "tstyle": "saffron_sky", "tpos": "sky_left",
     "set": "parchment_chronicle", "prop": "Mewar_Parchment_War_Map", "cut": f"{CUT_DIR}/pratap_horse_1.png", "cam": "dolly_right", "grade": "kesariya", "trans": "whip"},
    {"id": "s23", "t0": 83.8, "t1": 88.8, "l1": "आन मान स्वाभिमान बने", "l2": "जब पृथ्वीराज चौहान जने", "tstyle": "gold_chisel", "tpos": "sky_right",
     "set": "macro_weapon_crest", "prop": "War_Arrow_Ground_Impact", "cut": f"{CUT_DIR}/prithviraj_bow_0.png", "cam": "orbit_left", "grade": "crimson", "trans": "whip"},
    {"id": "s24", "t0": 88.8, "t1": 93.8, "l1": "बलिदान मांगती धरती हमने खून दिया", "l2": "युद्ध लड़े युद्ध ने सुकून दिया", "tstyle": "fire_impact", "tpos": "sky_top",
     "set": "cavalry_gallop", "action": "gallop", "cut": None, "cam": "crane_up", "grade": "crimson", "trans": "slash"},
    {"id": "s25", "t0": 93.8, "t1": 99.6, "l1": "लाशों से इतिहास और इतिहास ने", "l2": "हमको जुनून दिया", "tstyle": "gold_chisel", "tpos": "center_low",
     "set": "aravalli_warrior_stand", "action": "sword_slash", "cut": f"{ALT_PIN_DIR}/hero_cutout_1.png", "cam": "push_in", "grade": "crimson", "trans": "whip"},
    {"id": "s26", "t0": 99.6, "t1": 104.8, "l1": "जब चमके माथे भवानी", "l2": "रण केसरिया हो जाए", "tstyle": "fire_impact", "tpos": "sky_top",
     "set": "bhawani_shakti_crest", "prop": "Surya_Chakra_War_Wheel", "cut": f"{CUT_DIR}/bhawani_trishul_1.png", "cam": "orbit_right", "grade": "kesariya", "trans": "flare"},
    {"id": "s27", "t0": 104.8, "t1": 109.8, "l1": "शत्रु भागे रणभूमि से", "l2": "मन केसरिया हो जाए", "tstyle": "saffron_sky", "tpos": "sky_right",
     "set": "cavalry_gallop", "action": "gallop", "cut": None, "cam": "dolly_left", "grade": "kesariya", "trans": "whip"},
    {"id": "s28", "t0": 109.8, "t1": 115.0, "l1": "मनै राणा जी चावे", "l2": "विजय या वीरगति", "tstyle": "gold_chisel", "tpos": "sky_left",
     "set": "fort_watchtower_warrior", "action": "sword_raise", "cut": None, "cam": "push_in", "grade": "crimson", "trans": "flare"},
    {"id": "s29", "t0": 115.0, "t1": 120.2, "l1": "युद्ध टाले ना टाले", "l2": "म्हारी राजपूत मति", "tstyle": "gold_chisel", "tpos": "center_low",
     "set": "macro_weapon_crest", "prop": "Rajput_Bronze_War_Helmet", "cut": f"{CUT_DIR}/sword_shield_0.png", "cam": "orbit_left", "grade": "crimson", "trans": "slash"},
    {"id": "s30", "t0": 120.2, "t1": 130.5, "l1": "मनै राणा जी चावे विजय या वीरगति", "l2": "युद्ध टाले ना टाले म्हारी राजपूत मति", "tstyle": "fire_impact", "tpos": "sky_left",
     "set": "cheetak_rear_moon", "action": "rear", "cut": None, "cam": "whip_push", "grade": "crimson", "trans": "whip"},
    {"id": "s31", "t0": 130.5, "t1": 152.1, "l1": "जय महाराणा प्रताप • मेवाड़ गौरव", "l2": "शूरवीर राजपूताना अमर रहे", "tstyle": "gold_chisel", "tpos": "sky_top",
     "set": "arch_chhatri_flythrough", "action": "rear", "cut": None, "cam": "crane_up", "grade": "kesariya", "trans": "flare"},
]


def prepare_lyric_cards(scenes, card_dir):
    plan_json = os.path.join(card_dir, "lyrics_plan.json")
    os.makedirs(card_dir, exist_ok=True)
    with open(plan_json, "w", encoding="utf-8") as f:
        json.dump([{"id": sc["id"], "line1": sc["l1"], "line2": sc["l2"], "style": sc["tstyle"]} for sc in scenes], f, ensure_ascii=False, indent=2)
    mjs = "/Users/mrakash/.gemini/antigravity/brain/5f8dd979-890e-459f-be50-1b375fed88e9/scratch/render_shoorveer_lyrics.cjs"
    subprocess.run(["node", mjs, card_dir, plan_json], check=True)


def _purge_collection_recursive(col):
    """Delete a scene sub-collection and all nested objects/children cleanly to prevent memory creep."""
    for sub in list(col.children):
        _purge_collection_recursive(sub)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    if col.name in bpy.data.collections:
        bpy.data.collections.remove(col)


def _build_scene_stage(stage_col, sc, idx, f0, f1, M, vault):
    """Populate a complete photorealistic 3D architectural set + live rigged warhorse/warriors + optional clean cutout."""
    st = sc["set"]
    act = sc.get("action", "sword_raise")
    cut_p = sc.get("cut")
    from shoorveer_rigs import (
        build_photoreal_fort_wall_scene, build_photoreal_arch_chhatri_scene,
        build_photoreal_aravalli_ridge, build_rigged_warhorse, build_rigged_rajput_warrior
    )
    from vault_lib import spawn_cutout_plane

    if st == "fort_watchtower_warrior":
        build_photoreal_fort_wall_scene(stage_col, M, loc=(0, 0.8, -0.15), start_f=f0, end_f=f1)
        # Rigged Animated Rajput Warrior standing in courtyard with glowing Talwar & billowing cloak!
        wx = -0.85 if not cut_p else -1.25
        build_rigged_rajput_warrior(stage_col, f"Warrior_{sc['id']}", action=act, loc=(wx, -0.2, -0.15),
                                    rot=(0, 0, math.radians(16)), scale=1.08, start_f=f0, end_f=f1, M=M)
        if cut_p and os.path.exists(cut_p):
            spawn_cutout_plane(stage_col, cut_p, f"Cut_{sc['id']}", height=2.25, loc=(1.15, 0.65, -0.15), rim_emit=0.14)

    elif st == "arch_chhatri_flythrough":
        build_photoreal_arch_chhatri_scene(stage_col, M, loc=(0, 0.2, -0.15), start_f=f0, end_f=f1)
        if act == "rear":
            h = build_rigged_warhorse(stage_col, f"Horse_{sc['id']}", preset="rear", loc=(-0.3, 2.2, -0.15),
                                      rot=(0, 0, math.radians(-52)), scale=0.88, start_f=f0, end_f=f1, M=M)
            build_rigged_rajput_warrior(stage_col, f"Rider_{sc['id']}", action="mounted_rider", scale=0.85,
                                        start_f=f0, end_f=f1, M=M, mount_horse=h)
        elif cut_p and os.path.exists(cut_p):
            spawn_cutout_plane(stage_col, cut_p, f"Cut_{sc['id']}", height=2.3, loc=(0.0, 2.0, -0.15), rim_emit=0.16)

    elif st == "cheetak_rear_moon":
        build_photoreal_aravalli_ridge(stage_col, M, loc=(0, 0.8, -0.2), show_moon=True)
        hx = 0.72 if sc["tpos"] == "sky_left" else (-0.72 if sc["tpos"] == "sky_right" else (0.0 if not cut_p else -0.85))
        h = build_rigged_warhorse(stage_col, f"Chetak_{sc['id']}", preset="rear", loc=(hx, 0.35, -0.2),
                                  rot=(0, 0, math.radians(-58 if hx >= 0 else 58)), scale=0.96, start_f=f0, end_f=f1, M=M)
        build_rigged_rajput_warrior(stage_col, f"Maharana_{sc['id']}", action="mounted_rider", scale=0.90,
                                    start_f=f0, end_f=f1, M=M, mount_horse=h)
        if cut_p and os.path.exists(cut_p):
            spawn_cutout_plane(stage_col, cut_p, f"Cut_{sc['id']}", height=2.25, loc=(-1.05 if hx >= 0 else 1.05, 1.0, -0.15), rim_emit=0.14)

    elif st == "cavalry_gallop":
        build_photoreal_aravalli_ridge(stage_col, M, loc=(0, 0.8, -0.15), show_moon=False)
        h = build_rigged_warhorse(stage_col, f"Gallop_{sc['id']}", preset="gallop", loc=(-0.2, 0.2, -0.15),
                                  rot=(0, 0, math.radians(-80 if idx % 2 == 0 else 80)), scale=1.05, start_f=f0, end_f=f1, M=M)
        build_rigged_rajput_warrior(stage_col, f"CavRider_{sc['id']}", action="mounted_rider", scale=0.92,
                                    start_f=f0, end_f=f1, M=M, mount_horse=h)
        dx = 0.95 if idx % 2 == 0 else -0.95
        h["armature"].location = (-0.2 - dx * 0.4, 0.2, -0.15)
        h["armature"].keyframe_insert(data_path="location", frame=f0)
        h["armature"].location = (-0.2 + dx * 0.5, 0.2, -0.15)
        h["armature"].keyframe_insert(data_path="location", frame=f1)
        if cut_p and os.path.exists(cut_p):
            cx_c = -1.15 if sc["tpos"] == "sky_right" else 1.15
            spawn_cutout_plane(stage_col, cut_p, f"Cut_{sc['id']}", height=2.2, loc=(cx_c, 2.4, -0.15), rim_emit=0.12)

    elif st in ("warrior_fort_duel", "aravalli_warrior_stand"):
        if st == "warrior_fort_duel":
            build_photoreal_fort_wall_scene(stage_col, M, loc=(0, 1.4, -0.15), start_f=f0, end_f=f1)
        else:
            build_photoreal_aravalli_ridge(stage_col, M, loc=(0, 0.8, -0.15), show_moon=True)
        wx = -0.25 if not cut_p else -0.95
        build_rigged_rajput_warrior(stage_col, f"Hero_{sc['id']}", action=act, loc=(wx, -0.1, -0.15),
                                    rot=(0, 0, math.radians(-12 if idx % 2 == 0 else 15)), scale=1.15, start_f=f0, end_f=f1, M=M)
        if cut_p and os.path.exists(cut_p):
            spawn_cutout_plane(stage_col, cut_p, f"Cut_{sc['id']}", height=2.3, loc=(1.05, 0.85, -0.15), rim_emit=0.14)

    elif st == "parchment_chronicle":
        build_photoreal_arch_chhatri_scene(stage_col, M, loc=(0, 0.6, -0.15), start_f=f0, end_f=f1)
        if sc.get("prop"):
            vault.spawn(sc["prop"], stage_col, loc=(-0.75, 2.2, 0.05), rot=(0, 0, 0.14), scale=0.82)
        if cut_p and os.path.exists(cut_p):
            spawn_cutout_plane(stage_col, cut_p, f"Cut_{sc['id']}", height=2.25, loc=(0.85, 1.25, -0.15), rim_emit=0.15)

    elif st in ("macro_weapon_crest", "bhawani_shakti_crest"):
        build_photoreal_fort_wall_scene(stage_col, M, loc=(0, 2.2, -0.35), start_f=f0, end_f=f1)
        if sc.get("prop"):
            is_ring = (sc["prop"] == "Agni_Fire_Ring_Emblem")
            is_blade = sc["prop"] in ("Rajput_Talwar_Gold_Hilt", "Warrior_Armored_Gauntlet_Grip")
            is_arrow = (sc["prop"] == "War_Arrow_Ground_Impact")
            if is_arrow:
                from shoorveer_rigs import _fractured_crag_rock
                _fractured_crag_rock(stage_col, M["pbr_rock_cracked"], "ArrowImpactRock", (2.6, 1.8, 0.9), (-0.7, 0.65, -0.05), seed=99)
            ox = 0.0 if is_ring else (-0.85 if cut_p else (-0.45 if is_blade else 0.0))
            oy = 1.9 if is_ring else (0.25 if is_blade else 0.65)
            oz = 0.75 if is_ring else (0.35 if is_blade else 0.15)
            sc_v = 0.75 if is_ring else (1.45 if is_blade else 1.25)
            r0 = (0.32, -0.62, 0.28) if is_blade else (0.06, 0.15, -0.22)
            r1 = (0.28, -0.45, 0.42) if is_blade else (0.06, 0.15, 0.22)
            ob = vault.spawn(sc["prop"], stage_col, loc=(ox, oy, oz), rot=r0, scale=sc_v)
            ob.keyframe_insert(data_path="rotation_euler", frame=f0)
            ob.rotation_euler = r1
            ob.keyframe_insert(data_path="rotation_euler", frame=f1)
        if cut_p and os.path.exists(cut_p):
            cx_b = 0.0 if sc["prop"] == "Agni_Fire_Ring_Emblem" else 0.95
            spawn_cutout_plane(stage_col, cut_p, f"Cut_{sc['id']}", height=2.25, loc=(cx_b, 0.95, 0.05), rim_emit=0.18)

    elif st == "temple_shrine_cutout":
        build_photoreal_arch_chhatri_scene(stage_col, M, loc=(0, 0.4, -0.15), start_f=f0, end_f=f1)
        if cut_p and os.path.exists(cut_p):
            spawn_cutout_plane(stage_col, cut_p, f"Cut_{sc['id']}", height=2.35, loc=(0.0, 1.85, -0.10), rim_emit=0.18)


def run_blender_render(mode="stills", fps=16, work_dir=None, only_scene_idx=None, frame_range=None):
    import bpy
    from mathutils import Vector
    import asset_vault_loader as vault
    from vault_lib import new_pack_scene, get_mats, make_col, spawn_cutout_plane

    globals()["bpy"] = bpy
    card_dir = os.path.join(work_dir, "lyric_cards")
    frame_dir = os.path.join(work_dir, "frames")
    os.makedirs(frame_dir, exist_ok=True)

    s = new_pack_scene()
    M = get_mats()
    for _m in M.values():
        _m.use_fake_user = True
    s.render.resolution_x = 1280
    s.render.resolution_y = 720
    s.eevee.taa_render_samples = 3 if mode == "render" else 6
    s.render.fps = fps
    s.view_settings.exposure = -0.15

    # Fast GPU-friendly compositor (FOG_GLOW + Warm Split-Tone; Vignette applied in FFmpeg!)
    s.use_nodes = True
    nt = s.node_tree
    ns, ls = nt.nodes, nt.links
    ns.clear()
    rl = ns.new("CompositorNodeRLayers")
    co = ns.new("CompositorNodeComposite")
    gl = ns.new("CompositorNodeGlare")
    gl.glare_type = "FOG_GLOW"
    gl.quality = "MEDIUM"
    gl.threshold = 0.86
    gl.size = 7
    cb = ns.new("CompositorNodeColorBalance")
    cb.correction_method = "LIFT_GAMMA_GAIN"
    cb.lift = (0.94, 0.85, 0.83)
    cb.gamma = (1.00, 0.92, 0.86)
    cb.gain = (1.14, 0.98, 0.82)
    ls.new(rl.outputs["Image"], gl.inputs["Image"])
    ls.new(gl.outputs["Image"], cb.inputs["Image"])
    ls.new(cb.outputs["Image"], co.inputs["Image"])

    # Deep Smoky Crimson / Kesariya World Horizon
    wn, wl = s.world.node_tree.nodes, s.world.node_tree.links
    wn.clear()
    wout = wn.new("ShaderNodeOutputWorld")
    wbg = wn.new("ShaderNodeBackground")
    wbg.inputs["Strength"].default_value = 0.45
    wtc = wn.new("ShaderNodeTexCoord")
    wsep = wn.new("ShaderNodeSeparateXYZ")
    wl.new(wtc.outputs["Generated"], wsep.inputs["Vector"])
    wrmp = wn.new("ShaderNodeValToRGB")
    wrmp.color_ramp.elements[0].position = 0.04
    wrmp.color_ramp.elements[0].color = (0.28, 0.015, 0.008, 1.0)
    wrmp.color_ramp.elements[1].position = 0.52
    wrmp.color_ramp.elements[1].color = (0.008, 0.002, 0.002, 1.0)
    wl.new(wsep.outputs["Z"], wrmp.inputs["Fac"])
    wl.new(wrmp.outputs["Color"], wbg.inputs["Color"])
    wl.new(wbg.outputs["Background"], wout.inputs["Surface"])

    col = bpy.context.scene.collection

    def _lt(nm, tp, loc, rot, en, clr, sz=4.0):
        ld = bpy.data.lights.new(nm, type=tp)
        ld.energy = en
        ld.color = clr
        if tp == "AREA":
            ld.size = sz
        lo = bpy.data.objects.new(nm, ld)
        lo.location = loc
        lo.rotation_euler = rot
        col.objects.link(lo)
        return lo

    _lt("GodSun", "SUN", (3, -4, 9), (0.70, -0.35, 0.45), 2.35, (1.0, 0.60, 0.24))
    _lt("CrimsonRim", "AREA", (-1, 6.2, 4.4), (math.radians(-68), 0, 0), 420.0, (1.0, 0.14, 0.03), sz=5.5)
    _lt("WarmKey", "AREA", (-3.0, -4.2, 2.8), (math.radians(65), 0, math.radians(-30)), 145.0, (1.0, 0.72, 0.40), sz=3.5)

    cd = bpy.data.cameras.new("MainCam")
    cd.lens = 26.0
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 2.0  # Rich cinematic shallow DOF so foreground embers become glowing bokeh orbs!
    cd.dof.focus_distance = 5.0
    cam = bpy.data.objects.new("MainCam", cd)
    col.objects.link(cam)
    s.camera = cam

    # Subtle Perimeter Foreground Bokeh Orbs (NEVER bright white disk in center of lens!) + Midground Sparks
    from vault_lib import make_noise_mat
    bokeh_amber = make_noise_mat("V_SoftBokehAmber", (1.0, 0.42, 0.04), (0.85, 0.18, 0.02), rough=0.4, em=(1.0, 0.40, 0.04), em_str=3.2)
    bokeh_amber.use_fake_user = True
    embers = []
    rng = random.Random(1540)
    for ei in range(28):
        is_fg_bokeh = (ei < 8)
        if is_fg_bokeh:
            ex_pos = rng.choice([-1, 1]) * rng.uniform(1.15, 2.45)
            ey_pos = rng.uniform(-2.6, -1.5)
            ez_pos = rng.uniform(0.1, 2.4)
            rad = rng.uniform(0.008, 0.015)
        else:
            ex_pos = rng.uniform(-3.4, 3.4)
            ey_pos = rng.uniform(-0.6, 3.6)
            ez_pos = rng.uniform(-0.1, 2.9)
            rad = rng.uniform(0.008, 0.018)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=6, ring_count=4, radius=rad, location=(ex_pos, ey_pos, ez_pos))
        em = bpy.context.active_object
        em.data.materials.append(bokeh_amber)
        embers.append((em, ex_pos, ey_pos, ez_pos, rng.uniform(0.45, 1.35), rng.uniform(0, 6.28)))

    still_tiles = []
    for idx, sc in enumerate(RAJPUT_ANTHEM_SCENES):
        if only_scene_idx is not None and idx not in only_scene_idx:
            continue

        f0 = int(round(sc["t0"] * fps)) + 1
        f1 = max(f0 + 1, int(round(sc["t1"] * fps)))
        n_f = f1 - f0 + 1

        if frame_range is not None and (f1 < frame_range[0] or f0 > frame_range[1]):
            continue

        if sc["grade"] == "kesariya":
            wrmp.color_ramp.elements[0].color = (0.38, 0.09, 0.012, 1.0)
            wrmp.color_ramp.elements[1].color = (0.024, 0.005, 0.002, 1.0)
        else:
            wrmp.color_ramp.elements[0].color = (0.28, 0.015, 0.008, 1.0)
            wrmp.color_ramp.elements[1].color = (0.008, 0.002, 0.002, 1.0)

        stage_col = make_col(f"_Stage_{sc['id']}", col)
        _build_scene_stage(stage_col, sc, idx, f0, f1, M, vault)

        # Chrome Kohinoor Devanagari 3D Lyric Card mounted cleanly inside sky space (front of arch when arch_set active!)
        card_png = os.path.join(card_dir, f"{sc['id']}.png")
        has_fg_arch = sc["set"] in ("arch_chhatri_flythrough", "parchment_chronicle", "temple_shrine_cutout")
        tx, ty, tz, th = 0.0, (-1.05 if has_fg_arch else 0.15), 2.02, 1.24
        if sc["cam"] == "arch_flythrough":
            tx, ty, tz, th = 0.0, -0.95, 1.72, 1.08
        elif sc["tpos"] == "sky_left":
            tx, tz, th = (-0.85 if has_fg_arch else -1.25), 1.80, (1.06 if has_fg_arch else 1.18)
        elif sc["tpos"] == "sky_right":
            tx, tz, th = (0.85 if has_fg_arch else 1.25), 1.80, (1.06 if has_fg_arch else 1.18)
        elif sc["tpos"] == "center_low":
            tx, ty, tz, th = 0.0, -0.45, 0.08, 1.20
        elif has_fg_arch:
            tx, tz, th = 0.0, 1.82, 1.08
        spawn_cutout_plane(stage_col, card_png, name=f"Txt_{sc['id']}", height=th, loc=(tx, ty, tz), rim_emit=0.88)

        # Cinematic 2.5D + 3D Camera Trajectory
        p_start, p_end = Vector((0.0, -4.8, 1.50)), Vector((0.0, -3.7, 1.55))
        t_start, t_end = Vector((0.0, 1.2, 1.55)), Vector((0.0, 1.2, 1.60))
        cm = sc["cam"]
        if cm == "orbit_left":
            p_start, p_end = Vector((1.05, -4.6, 1.50)), Vector((-0.70, -4.1, 1.62))
        elif cm == "orbit_right":
            p_start, p_end = Vector((-1.05, -4.6, 1.50)), Vector((0.70, -4.1, 1.62))
        elif cm == "crane_up":
            p_start, p_end = Vector((0.0, -4.9, 1.05)), Vector((0.12, -4.1, 2.02))
        elif cm == "whip_push":
            p_start, p_end = Vector((-0.38, -5.3, 1.42)), Vector((0.0, -3.3, 1.58))
        elif cm == "dolly_left":
            p_start, p_end = Vector((1.20, -4.5, 1.52)), Vector((-0.85, -4.5, 1.52))
        elif cm == "dolly_right":
            p_start, p_end = Vector((-1.20, -4.5, 1.52)), Vector((0.85, -4.5, 1.52))
        elif cm == "arch_flythrough":
            p_start, p_end = Vector((0.0, -5.4, 1.50)), Vector((0.0, -1.6, 1.68))

        if mode == "stills":
            mid_f = (f0 + f1) // 2
            s.frame_set(mid_f)
            cam.location = p_start.lerp(p_end, 0.45)
            cam.rotation_euler = (t_start.lerp(t_end, 0.45) - cam.location).to_track_quat("-Z", "Y").to_euler()
            sp = os.path.join(work_dir, f"still_{idx:02d}.jpg")
            s.render.filepath = sp
            bpy.ops.render.render(write_still=True)
            still_tiles.append(sp)
        else:
            for k in range(n_f):
                fr_num = f0 + k
                if frame_range is not None and (fr_num < frame_range[0] or fr_num > frame_range[1]):
                    continue
                s.frame_set(fr_num)
                u = k / max(1, n_f - 1)
                ease = u * u * (3.0 - 2.0 * u)
                pos = p_start.lerp(p_end, ease)
                pos.x += math.sin(u * math.pi * 2.0) * 0.04
                pos.z += math.cos(u * math.pi * 3.0) * 0.025
                cam.location = pos
                cam.rotation_euler = (t_start.lerp(t_end, ease) - pos).to_track_quat("-Z", "Y").to_euler()
                for em, ex, ey, ez, spd, ph in embers:
                    em.location = (ex + math.sin(u * 4.0 + ph) * 0.35, ey, ((ez + u * spd * 1.4) % 3.4) - 0.1)
                s.render.filepath = os.path.join(frame_dir, f"f_{fr_num:05d}.jpg")
                bpy.ops.render.render(write_still=True)

        # Clean purge scene stage + orphaned rigs/actions/meshes so RAM stays lean!
        _purge_collection_recursive(stage_col)
        try:
            bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
        except Exception:
            for blk_store in (bpy.data.armatures, bpy.data.actions, bpy.data.meshes, bpy.data.images):
                for itm in list(blk_store):
                    if itm.users == 0:
                        blk_store.remove(itm)
        print(f"✅ [Photoreal Blender Engine] Scene {idx + 1}/{len(RAJPUT_ANTHEM_SCENES)} ({sc['id']}) rendered!", flush=True)

    if mode == "stills" and still_tiles:
        out_grid = os.path.join(work_dir, "stills_grid_32.jpg")
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", os.path.join(work_dir, "still_%02d.jpg"),
            "-vf", "scale=320:180,tile=8x4", "-frames:v", "1", out_grid
        ], check=True)
        print(f"STILLS_GRID_SAVED: {out_grid}")


def assemble_final_mp4(work_dir, audio_path, out_mp4, fps=16):
    """Apply Studied Whip-Blur + Optical Flare + Slash Glint + Vignette & Mux Master Audio -> 24fps HD MP4!"""
    frame_dir = os.path.join(work_dir, "frames")
    whip_cond = "+".join(
        f"between(t,{sc['t0']-0.10:.2f},{sc['t0']+0.10:.2f})"
        for sc in RAJPUT_ANTHEM_SCENES[1:] if sc["trans"] == "whip"
    ) or "0"
    flare_cond = "+".join(
        f"between(t,{sc['t0']-0.10:.2f},{sc['t0']+0.12:.2f})"
        for sc in RAJPUT_ANTHEM_SCENES[1:] if sc["trans"] in ("flare", "slash")
    ) or "0"

    vf = (
        f"fps=24,"
        f"avgblur=sizeX=1:sizeY=36:enable='{whip_cond}',"
        f"eq=brightness='0.24*({flare_cond})':contrast=1.08:saturation=1.06,"
        f"vignette=PI/4.2,"
        f"drawbox=x=0:y=0:w=iw:h=16:color=black@0.92:t=fill,"
        f"drawbox=x=0:y=ih-16:w=iw:h=16:color=black@0.92:t=fill"
    )
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-framerate", str(fps),
        "-i", os.path.join(frame_dir, "f_%05d.jpg"),
        "-i", audio_path,
        "-vf", vf,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        out_mp4,
    ]
    subprocess.run(cmd, check=True)
    print(f"🎬 FINAL BLENDER SONG VIDEO DELIVERED: {out_mp4}")


if __name__ == "__main__":
    action = sys.argv[sys.argv.index("--action") + 1] if "--action" in sys.argv else "stills"
    work_dir = sys.argv[sys.argv.index("--workdir") + 1] if "--workdir" in sys.argv else "/Users/mrakash/.gemini/antigravity/brain/5f8dd979-890e-459f-be50-1b375fed88e9/scratch/rajput_blender_render"
    if action == "prep_lyrics":
        prepare_lyric_cards(RAJPUT_ANTHEM_SCENES, os.path.join(work_dir, "lyric_cards"))
    elif action == "stills":
        run_blender_render(mode="stills", fps=16, work_dir=work_dir)
    elif action == "render":
        run_blender_render(mode="render", fps=16, work_dir=work_dir)
    elif action == "mux":
        audio_p = "/Users/mrakash/.gemini/antigravity/brain/5f8dd979-890e-459f-be50-1b375fed88e9/scratch/target_song.m4a"
        out_mp4 = "/Users/mrakash/Desktop/CATELL/rajput_anthem_blender_25d_full.mp4"
        assemble_final_mp4(work_dir, audio_p, out_mp4, fps=16)
