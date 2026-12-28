"""
Pack 18: Massive Grand Palaces, Royal Rajwadas & Fortified Citadels (Blender 4.4.3)
====================================================================================
8 Colossal, High-Detail Exterior + Walk-Through Interior Palace Complexes:
1. Grand_Lake_Jal_Mahal_Palace          (Floating tiered marble lakeside palace + causeway bridge + lotus gumbad)
2. Colossal_Sheesh_Mahal_Charbagh       (Giant Pishtaak Iwan portal + mirror-inlay Darbar + 4-quadrant gardens)
3. Hawa_Jharokha_MultiTier_Wind_Palace  (5-story tapering pink sandstone palace with Bangaldar canopies & Jharokhas)
4. Chittor_Vijay_Citadel_Rajwada        (9-story carved Vijay Stambh victory tower + Tripolia archway + Rajwada)
5. Golden_Swarna_Darbar_Audience_Hall   (Massive walk-through 12-pillar throne hall + golden Sinhasan canopy)
6. Kumbhalgarh_Badal_Mahal_Bastion      (Sweeping fortified rampart walls + stacked arched Badal Mahal loggia)
7. Surya_Chariot_Grand_Temple_Palace    (Spoked Sun Chariot wheels + tiered Shikhara spire + sacred Kund pool)
8. Royal_Marble_Baradari_Garden_Palace  (12-arch open white marble Baradari in blooming rose-lotus Charbagh)
"""
import math
import os
import sys
_CUR_DIR = os.path.dirname(os.path.abspath(__file__))
if _CUR_DIR not in sys.path:
    sys.path.insert(0, _CUR_DIR)

import bpy
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset, link,
    box, cyl, cone, sphere, torus, build_walkthrough_room, make_noise_mat,
    render_pack_preview_grid, save_catalog_entries
)
from shoorveer_rigs import _ashlar_wall_mesh, _voussoir_arch_wall, _chhatri_pavilion
from pack_17_natural_worlds_palaces import _curved_petal_flower, _branching_forest_tree, _get_flora_mats


def _lotus_gumbad(col, M, radius=2.2, loc=(0, 0, 0), mat_dome=None, gold_finial=True):
    """Build grand onion lotus dome + carved base drum + golden Kalash finial."""
    cx, cy, cz = loc
    dm = mat_dome or M["pbr_marble_royal"]
    parts = [
        cyl(col, M["pbr_red_sandstone"], radius * 1.06, radius * 0.36, (cx, cy, cz + radius * 0.18), segs=24),
        sphere(col, dm, radius, (cx, cy, cz + radius * 0.62), scale=(1.0, 1.0, 1.18), segs=28),
        cone(col, M["chiseled_gold_3d"] if gold_finial else dm, radius * 0.38, radius * 0.08, radius * 0.25, (cx, cy, cz + radius * 1.78), segs=16),
    ]
    if gold_finial:
        parts.append(sphere(col, M["chiseled_gold_3d"], radius * 0.12, (cx, cy, cz + radius * 1.98), segs=12))
        parts.append(cone(col, M["chiseled_gold_3d"], radius * 0.07, 0.01, radius * 0.48, (cx, cy, cz + radius * 2.25), segs=10))
    return parts


def _jharokha_bay(col, M, loc=(0, 0, 0), rot_z=0.0, scale=1.0, pink=False):
    """Build projecting Rajput ornate bay balcony with curved Bangaldar canopy & scalloped arch screen."""
    cx, cy, cz = loc
    mw = M["sandstone_pink"] if pink else M["pbr_sandstone_blocks"]
    mr = M["pbr_red_sandstone"]
    parts = [
        box(col, mr, (1.5 * scale, 0.78 * scale, 0.22 * scale), (cx, cy, cz), rot=(0, 0, rot_z), bevel=0.02),
        box(col, mw, (1.35 * scale, 0.66 * scale, 0.42 * scale), (cx, cy, cz + 0.32 * scale), rot=(0, 0, rot_z), bevel=0.02),
    ]
    for sx in (-0.52 * scale, 0.0, 0.52 * scale):
        ox = sx * math.cos(rot_z)
        oy = sx * math.sin(rot_z)
        parts.append(cyl(col, mw, 0.075 * scale, 1.15 * scale, (cx + ox, cy + oy, cz + 1.10 * scale), segs=8))
    parts.append(sphere(col, mr, 0.85 * scale, (cx, cy, cz + 1.72 * scale), scale=(1.0, 0.58, 0.48), segs=14))
    return parts


def _arches_colonnade_facade(col, M, width=12.0, height=3.8, n_bays=3, loc=(0, 0, 0), mat_wall=None, mat_arch=None):
    """Build multi-bay open arched palace colonnade (cleanly passes light & camera)."""
    cx, cy, cz = loc
    mw = mat_wall or M["pbr_sandstone_blocks"]
    ma = mat_arch or M["pbr_red_sandstone"]
    bay_w = width / n_bays
    parts = []
    for bi in range(n_bays):
        bx = cx - width * 0.5 + (bi + 0.5) * bay_w
        aw = _voussoir_arch_wall(col, mw, ma, width=bay_w + 0.04, height=height, depth=0.62,
                                 arch_w=bay_w * 0.62, arch_h=height * 0.76, seed=10 + bi)
        for o in aw:
            o.location = (bx, cy, cz)
        parts.extend(aw)
    return parts


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    FM = _get_flora_mats()
    root = make_col("Pack18_GrandPalaces")
    entries, created = [], []

    # 1. GRAND LAKE JAL MAHAL PALACE (Floating Multi-Story Marble Lake Palace + Causeway Bridge!)
    c = make_col("Grand_Lake_Jal_Mahal_Palace", root)
    parts = [
        # Expansive reflective lake basin + submerged marble embankment steps
        box(c, M["pbr_mud_battle"], (28.0, 24.0, 0.4), (0, 1.5, -0.45)),
        cyl(c, M["pbr_water_stream"], 13.5, 0.16, (0, 1.5, -0.15), segs=36),
        box(c, M["pbr_sandstone_blocks"], (15.5, 11.5, 1.2), (0, 2.5, 0.35), bevel=0.04),
        box(c, M["pbr_marble_royal"], (14.8, 10.8, 0.18), (0, 2.5, 0.98)),
        # Sculpted Marble Causeway Bridge approaching front portal from lakefront!
        box(c, M["pbr_marble_royal"], (3.4, 8.0, 0.42), (0, -6.8, 0.45), bevel=0.03),
    ]
    for by in (-9.8, -7.8, -5.8, -3.8):
        for bx in (-1.45, 1.45):
            parts.append(cyl(c, M["pbr_marble_royal"], 0.18, 0.95, (bx, by, 1.10), segs=8))
            parts.append(sphere(c, M["ember_fire_glow"], 0.12, (bx, by, 1.64), segs=8))

    # Tier 1 & Tier 2 Palace Colonnades (15m wide!)
    parts.extend(_arches_colonnade_facade(c, M, width=14.4, height=3.6, n_bays=3, loc=(0, -2.6, 1.05), mat_wall=M["pbr_marble_royal"], mat_arch=M["pbr_sandstone_blocks"]))
    parts.extend(build_walkthrough_room(c, M["pbr_marble_royal"], M["pbr_marble_royal"], M["pbr_red_sandstone"],
                                      w=13.4, d=8.8, h=3.6, door_w=3.2, door_h=2.9, glass_mat=M["glass"], loc=(0, 2.4, 1.05)))
    parts.extend(_arches_colonnade_facade(c, M, width=12.4, height=3.2, n_bays=3, loc=(0, -1.6, 4.65), mat_wall=M["pbr_marble_royal"], mat_arch=M["pbr_red_sandstone"]))
    parts.append(box(c, M["pbr_marble_royal"], (13.6, 8.2, 0.35), (0, 2.4, 4.65), bevel=0.03))
    parts.append(box(c, M["pbr_marble_royal"], (12.2, 7.2, 0.35), (0, 2.4, 7.85), bevel=0.03))

    # 4 Octagonal Corner Towers + Rooftop Chhatris + Central Grand Lotus Gumbad!
    for sx in (-1, 1):
        for sy in (-1, 1):
            tx, ty = sx * 7.0, 2.4 + sy * 4.4
            parts.append(cyl(c, M["pbr_marble_royal"], 1.15, 7.0, (tx, ty, 4.45), segs=8, smooth=False))
            parts.extend(_chhatri_pavilion(c, M, loc=(tx, ty, 7.95), scale=0.72))
    parts.extend(_lotus_gumbad(c, M, radius=2.3, loc=(0, 2.2, 8.05), mat_dome=M["pbr_marble_royal"], gold_finial=True))
    parts.extend(_chhatri_pavilion(c, M, loc=(-3.6, 1.2, 8.05), scale=0.82))
    parts.extend(_chhatri_pavilion(c, M, loc=(3.6, 1.2, 8.05), scale=0.82))
    created.append(join_asset(root, "Grand_Lake_Jal_Mahal_Palace", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Grand_Lake_Jal_Mahal_Palace", "pack": "18_grand_palaces_fortresses.blend", "category": "grand_palaces", "keywords": ["jal mahal", "lake palace", "udaipur", "mahal", "marble palace", "big palace", "bridge", "water"]})

    # 2. COLOSSAL SHEESH MAHAL & CHARBAGH GARDEN CITADEL (Massive 24m Pishtaak Iwan + Mirror Darbar + 4-Quadrant Pool!)
    c = make_col("Colossal_Sheesh_Mahal_Charbagh", root)
    parts = [
        box(c, M["pbr_red_sandstone"], (24.0, 18.0, 0.75), (0, 0, 0.375), bevel=0.04),
        box(c, M["pbr_marble_royal"], (23.0, 17.0, 0.12), (0, 0, 0.76)),
        # Charbagh Cross Water Channels + Central Fountain Basin in Forecourt!
        box(c, M["pbr_water_stream"], (2.2, 10.5, 0.10), (0, -4.5, 0.80)),
        box(c, M["pbr_water_stream"], (16.0, 2.0, 0.10), (0, -4.5, 0.80)),
        cyl(c, M["pbr_marble_royal"], 2.1, 0.42, (0, -4.5, 0.98), segs=8, smooth=False),
        cyl(c, M["pbr_water_stream"], 1.8, 0.32, (0, -4.5, 1.06), segs=16),
    ]
    # Colossal Central Pishtaak Iwan Grand Archway (10m wide x 9m tall!)
    aw_big = _voussoir_arch_wall(c, M["pbr_red_sandstone"], M["pbr_marble_royal"], width=9.2, height=8.8, depth=1.35, arch_w=5.2, arch_h=6.8, seed=21)
    for o in aw_big:
        o.location = (0, 1.2, 0.82)
    parts.extend(aw_big)
    # Symmetrical Double-Story Arched Wings Left & Right (-8m & +8m)
    for sx in (-1, 1):
        wx = sx * 7.8
        parts.extend(_arches_colonnade_facade(c, M, width=6.6, height=3.8, n_bays=2, loc=(wx, 1.5, 0.82), mat_wall=M["pbr_red_sandstone"], mat_arch=M["pbr_sandstone_blocks"]))
        parts.extend(_arches_colonnade_facade(c, M, width=6.6, height=3.5, n_bays=2, loc=(wx, 1.5, 4.62), mat_wall=M["pbr_sandstone_blocks"], mat_arch=M["pbr_red_sandstone"]))
        parts.append(box(c, M["pbr_red_sandstone"], (6.8, 5.4, 0.32), (wx, 4.0, 4.62)))
        parts.append(box(c, M["pbr_red_sandstone"], (6.8, 5.4, 0.32), (wx, 4.0, 8.12)))
        parts.append(cyl(c, M["pbr_sandstone_blocks"], 1.05, 8.8, (sx * 11.2, 1.4, 5.2), segs=12, smooth=False))
        parts.extend(_chhatri_pavilion(c, M, loc=(sx * 11.2, 1.4, 9.6), scale=0.80))
        parts.extend(_chhatri_pavilion(c, M, loc=(wx, 3.8, 8.28), scale=0.95))

    # Walk-through Mirrored Sheesh Mahal Hall behind Central Pishtaak (`armor_steel` silver-mirror reflection inlay!)
    parts.extend(build_walkthrough_room(c, M["armor_steel"], M["pbr_marble_royal"], M["chiseled_gold_3d"],
                                      w=9.2, d=6.8, h=6.4, door_w=4.6, door_h=5.2, glass_mat=M["glass"], loc=(0, 5.0, 0.82)))
    parts.extend(_lotus_gumbad(c, M, radius=3.0, loc=(0, 4.8, 9.62), mat_dome=M["pbr_marble_royal"], gold_finial=True))
    # Charbagh Flowering Garden Plots
    for qx in (-5.5, 5.5):
        for qy in (-7.2, -1.8):
            parts.append(box(c, M["pbr_leafy_grass"], (4.8, 3.2, 0.14), (qx, qy, 0.84)))
            parts.extend(_curved_petal_flower(c, FM["red"], FM["yellow"], (qx, qy, 0.92), flower_r=0.22, petals=8, layers=2, stem_h=0.22, mat_stem=M["grass"]))
    created.append(join_asset(root, "Colossal_Sheesh_Mahal_Charbagh", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Colossal_Sheesh_Mahal_Charbagh", "pack": "18_grand_palaces_fortresses.blend", "category": "grand_palaces", "keywords": ["sheesh mahal", "charbagh", "mughal palace", "grand palace", "iwan", "fountain", "mirror hall", "big palace"]})

    # 3. HAWA JHAROKHA 5-STORY WIND PALACE (Iconic Jaipur-Style Tapering Honeycombed Jharokha Palace!)
    c = make_col("Hawa_Jharokha_Wind_Palace", root)
    parts = [
        box(c, M["pbr_red_sandstone"], (18.0, 10.5, 0.85), (0, 0, 0.425), bevel=0.04),
        box(c, M["pbr_sandstone_blocks"], (16.4, 6.2, 2.8), (0, 2.2, 2.25)),
    ]
    # Build 5 Tapering Tiers packed with curved Bangaldar roofs & Jharokha window bays!
    tier_specs = [
        (0.85, 16.2, 2.8, 7),
        (3.65, 14.0, 2.6, 5),
        (6.25, 11.4, 2.4, 5),
        (8.65,  8.4, 2.2, 3),
        (10.85, 5.2, 2.0, 3),
    ]
    for z_t, w_t, h_t, n_bays in tier_specs:
        parts.extend(_arches_colonnade_facade(c, M, width=w_t, height=h_t, n_bays=n_bays, loc=(0, -0.4, z_t), mat_wall=M["sandstone_pink"], mat_arch=M["pbr_red_sandstone"]))
        parts.append(box(c, M["sandstone_pink"], (w_t + 0.5, 2.8, 0.25), (0, 0.9, z_t + h_t)))
        for ji in range(n_bays):
            jx = -w_t * 0.5 + (ji + 0.5) * (w_t / n_bays)
            parts.extend(_jharokha_bay(c, M, loc=(jx, -0.95, z_t + 0.25), scale=0.82, pink=True))
    # Crown Chhatri Pavilions atop the 5th wind gallery
    for sx in (-1.6, 0.0, 1.6):
        parts.extend(_chhatri_pavilion(c, M, loc=(sx, 0.4, 13.0), scale=0.58))
    created.append(join_asset(root, "Hawa_Jharokha_Wind_Palace", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Hawa_Jharokha_Wind_Palace", "pack": "18_grand_palaces_fortresses.blend", "category": "grand_palaces", "keywords": ["hawa mahal", "jharokha", "wind palace", "jaipur", "pink palace", "rajasthan", "mahal", "big palace"]})

    # 4. CHITTOR VIJAY CITADEL & VICTORY TOWER PALACE (9-Story Vijay Stambh + Tripolia Pol + Rajwada!)
    c = make_col("Chittor_Vijay_Citadel_Rajwada", root)
    parts = [
        _ashlar_wall_mesh(c, M["pbr_fort_wall"], "CitadelRampart", width=22.0, height=3.8, depth=1.6, rows=8, ruined_ends=False, seed=31),
        box(c, M["pbr_sandstone_blocks"], (21.0, 14.0, 1.2), (0, 4.5, 0.6)),
    ]
    parts[0].location = (0, -2.5, 0)
    # Grand Triple Tripolia Entrance Gate Arch
    parts.extend(_arches_colonnade_facade(c, M, width=13.5, height=4.4, n_bays=3, loc=(-2.2, -2.2, 1.2), mat_wall=M["pbr_sandstone_blocks"], mat_arch=M["pbr_red_sandstone"]))
    # Towering 9-Story Carved Victory Tower (`Vijay Stambh` 15m tall right corner!)
    vx, vy = 7.2, 1.2
    parts.append(box(c, M["pbr_red_sandstone"], (3.4, 3.4, 1.8), (vx, vy, 2.1), bevel=0.05))
    for st_i in range(9):
        sz = 3.0 + st_i * 1.32
        sr = 1.42 - st_i * 0.065
        parts.append(cyl(c, M["pbr_sandstone_blocks"] if st_i % 2 == 0 else M["pbr_red_sandstone"], sr, 1.18, (vx, vy, sz + 0.59), segs=8, smooth=False))
        parts.append(cyl(c, M["pbr_red_sandstone"], sr + 0.24, 0.20, (vx, vy, sz + 1.22), segs=8, smooth=False))
    parts.extend(_chhatri_pavilion(c, M, loc=(vx, vy, 15.0), scale=0.72))

    # Royal 2-Story Maharana Rajwada Palace Wing in Courtyard
    parts.extend(build_walkthrough_room(c, M["pbr_sandstone_blocks"], M["pbr_marble_royal"], M["pbr_red_sandstone"],
                                      w=11.0, d=6.2, h=4.2, door_w=3.0, door_h=3.0, glass_mat=M["glass"], loc=(-2.8, 5.2, 1.2)))
    parts.extend(_arches_colonnade_facade(c, M, width=11.0, height=3.6, n_bays=3, loc=(-2.8, 2.0, 5.4), mat_wall=M["pbr_sandstone_blocks"], mat_arch=M["pbr_red_sandstone"]))
    parts.extend(_chhatri_pavilion(c, M, loc=(-2.8, 5.0, 9.0), scale=1.05))
    created.append(join_asset(root, "Chittor_Vijay_Citadel_Rajwada", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Chittor_Vijay_Citadel_Rajwada", "pack": "18_grand_palaces_fortresses.blend", "category": "grand_palaces", "keywords": ["chittorgarh", "vijay stambh", "citadel", "rajwada", "fort palace", "tripolia", "mahal", "victory tower"]})

    # 5. GOLDEN SWARNA DARBAR THRONE HALL (Huge 12-Pillar Walk-Through Audience Hall + Sinhasan + Forecourt!)
    c = make_col("Golden_Swarna_Darbar_Hall", root)
    parts = [
        box(c, M["pbr_sandstone_blocks"], (20.0, 18.0, 0.70), (0, 0, 0.35), bevel=0.04),
        box(c, M["pbr_marble_royal"], (19.2, 17.2, 0.14), (0, 0, 0.76)),
        box(c, M["pbr_red_sandstone"], (17.5, 11.5, 0.42), (0, 3.0, 7.25), bevel=0.04),
        box(c, M["chiseled_gold_3d"], (3.4, 13.0, 0.05), (0, 1.2, 0.85)),  # Golden carpet aisle
        box(c, M["carpet_royal"], (2.8, 12.6, 0.06), (0, 1.2, 0.87)),
    ]
    # 12 Carved Double-Height Sandstone & Gold Capitals Pillars + Scalloped Entrance Colonnade!
    parts.extend(_arches_colonnade_facade(c, M, width=16.8, height=6.4, n_bays=3, loc=(0, -2.4, 0.84), mat_wall=M["pbr_sandstone_blocks"], mat_arch=M["chiseled_gold_3d"]))
    for px in (-6.5, -2.4, 2.4, 6.5):
        for py in (0.6, 4.2, 7.8):
            parts.append(box(c, M["pbr_red_sandstone"], (0.68, 0.68, 0.48), (px, py, 1.08), bevel=0.02))
            parts.append(cyl(c, M["pbr_marble_royal"], 0.24, 5.4, (px, py, 4.02), segs=12, smooth=False))
            parts.append(box(c, M["chiseled_gold_3d"], (0.76, 0.76, 0.42), (px, py, 6.85), bevel=0.02))
    # Rear Royal Wall + Golden Canopy Mandap Throne (`Sinhasan`)
    parts.append(box(c, M["pbr_red_sandstone"], (16.8, 0.75, 6.4), (0, 8.6, 4.04)))
    parts.append(box(c, M["pbr_marble_royal"], (5.2, 3.4, 0.65), (0, 6.6, 1.15), bevel=0.03))
    parts.append(box(c, M["chiseled_gold_3d"], (2.4, 1.6, 0.55), (0, 6.8, 1.75), bevel=0.04))
    parts.append(box(c, M["chiseled_gold_3d"], (2.2, 0.22, 1.85), (0, 7.4, 2.85), bevel=0.03))
    parts.extend(_chhatri_pavilion(c, M, loc=(0, 6.8, 1.48), scale=1.18))
    parts.extend(_lotus_gumbad(c, M, radius=2.8, loc=(0, 3.2, 7.46), mat_dome=M["pbr_marble_royal"], gold_finial=True))
    parts.extend(_chhatri_pavilion(c, M, loc=(-5.8, 2.8, 7.46), scale=0.88))
    parts.extend(_chhatri_pavilion(c, M, loc=(5.8, 2.8, 7.46), scale=0.88))
    created.append(join_asset(root, "Golden_Swarna_Darbar_Hall", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Golden_Swarna_Darbar_Hall", "pack": "18_grand_palaces_fortresses.blend", "category": "grand_palaces", "keywords": ["darbar hall", "throne hall", "sinhasan", "diwan e khas", "swarna mahal", "gold palace", "interior", "pillars"]})

    # 6. KUMBHALGARH BADAL MAHAL & RAMPART PALACE (Cloud-Top Mountain Fortress Palace!)
    c = make_col("Kumbhalgarh_Badal_Mahal_Bastion", root)
    parts = [
        _ashlar_wall_mesh(c, M["pbr_castle_broken"], "RampartLeft", width=11.0, height=4.4, depth=1.5, rows=9, ruined_ends=False, seed=61),
        _ashlar_wall_mesh(c, M["pbr_castle_broken"], "RampartRight", width=11.0, height=4.4, depth=1.5, rows=9, ruined_ends=False, seed=62),
        box(c, M["pbr_cliff"], (24.0, 16.0, 1.6), (0, 2.0, -0.8)),
        box(c, M["pbr_sandstone_blocks"], (15.0, 9.0, 3.2), (0, 3.5, 1.6)),
    ]
    parts[0].location = (-7.5, -2.5, 0); parts[0].rotation_euler = (0, 0, math.radians(-16))
    parts[1].location = (7.5, -2.5, 0); parts[1].rotation_euler = (0, 0, math.radians(16))
    # Towering Semicircular Bastion Turrets + Double-Tier Badal Mahal Arched Cloud Loggia!
    for sx in (-1, 1):
        parts.append(cyl(c, M["pbr_castle_broken"], 2.3, 6.2, (sx * 6.2, 0.2, 3.1), segs=16, smooth=False))
        parts.extend(_chhatri_pavilion(c, M, loc=(sx * 6.2, 0.2, 6.2), scale=0.85))
    parts.extend(_arches_colonnade_facade(c, M, width=11.5, height=3.8, n_bays=3, loc=(0, -0.8, 3.2), mat_wall=M["pbr_sandstone_blocks"], mat_arch=M["pbr_red_sandstone"]))
    parts.extend(_arches_colonnade_facade(c, M, width=9.5, height=3.2, n_bays=3, loc=(0, 0.4, 7.0), mat_wall=M["pbr_plaster_moss"], mat_arch=M["pbr_sandstone_blocks"]))
    parts.append(box(c, M["pbr_sandstone_blocks"], (12.0, 7.2, 0.35), (0, 2.8, 7.0)))
    parts.append(box(c, M["pbr_sandstone_blocks"], (10.0, 5.8, 0.35), (0, 3.2, 10.2)))
    parts.extend(_lotus_gumbad(c, M, radius=2.1, loc=(0, 3.0, 10.38), mat_dome=M["pbr_plaster_moss"], gold_finial=True))
    created.append(join_asset(root, "Kumbhalgarh_Badal_Mahal_Bastion", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Kumbhalgarh_Badal_Mahal_Bastion", "pack": "18_grand_palaces_fortresses.blend", "category": "grand_palaces", "keywords": ["kumbhalgarh", "badal mahal", "fortress palace", "bastion", "rampart", "mahal", "rajasthan"]})

    # 7. SURYA CHARIOT GRAND TEMPLE-PALACE (Konark / Modhera Inspired Spoked Wheels + Soaring Shikhara + Kund Pool!)
    c = make_col("Surya_Chariot_Grand_Temple_Palace", root)
    parts = [
        box(c, M["pbr_sandstone_blocks"], (18.0, 20.0, 0.70), (0, 0, 0.35), bevel=0.04),
        # Sacred Stepped Pond (`Surya Kund`) in Forecourt
        box(c, M["pbr_water_stream"], (8.5, 5.2, 0.12), (0, -6.2, 0.70)),
        box(c, M["pbr_red_sandstone"], (12.4, 11.8, 1.85), (0, 2.8, 1.62), bevel=0.04),
    ]
    # Giant Carved Chariot Stone Wheels along Left & Right Terrace Flanks!
    for sx in (-1, 1):
        for wy in (-1.2, 2.6, 6.4):
            wx = sx * 6.35
            parts.append(cyl(c, M["pbr_red_sandstone"], 1.35, 0.24, (wx, wy, 1.65), rot=(0, math.pi * 0.5, 0), segs=24))
            parts.append(torus(c, M["chiseled_gold_3d"], 1.28, 0.08, (wx + sx * 0.12, wy, 1.65), rot=(0, math.pi * 0.5, 0), segs=24))
            parts.append(sphere(c, M["chiseled_gold_3d"], 0.26, (wx + sx * 0.14, wy, 1.65), segs=12))
    # Pillared Assembly Mandap Hall + Pyramidal Shikhara Tower Spire (14m tall!)
    parts.extend(_arches_colonnade_facade(c, M, width=10.8, height=4.4, n_bays=3, loc=(0, -2.5, 2.55), mat_wall=M["pbr_sandstone_blocks"], mat_arch=M["pbr_red_sandstone"]))
    parts.extend(build_walkthrough_room(c, M["pbr_sandstone_blocks"], M["pbr_marble_royal"], M["pbr_red_sandstone"],
                                      w=9.8, d=5.6, h=4.4, door_w=3.2, door_h=3.4, glass_mat=M["glass"], loc=(0, 0.5, 2.55)))
    parts.append(cone(c, M["pbr_red_sandstone"], 5.2, 1.6, 2.6, (0, 0.5, 8.2), segs=4, rot=(0, 0, math.pi * 0.25), smooth=False))
    # Curvilinear stepped Ratha Shikhara Garbhagriha Spire behind Mandap!
    for ti in range(8):
        tw = 6.2 - ti * 0.58
        tz = 2.55 + 0.65 + ti * 1.32
        parts.append(box(c, M["pbr_red_sandstone"] if ti % 2 == 0 else M["pbr_sandstone_blocks"], (tw, tw, 1.22), (0, 6.2, tz), bevel=0.05))
    parts.append(sphere(c, M["pbr_red_sandstone"], 1.15, (0, 6.2, 13.8), scale=(1.0, 1.0, 0.42), segs=20))
    parts.append(cone(c, M["chiseled_gold_3d"], 0.32, 0.02, 1.35, (0, 6.2, 14.8), segs=12))
    created.append(join_asset(root, "Surya_Chariot_Grand_Temple_Palace", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Surya_Chariot_Grand_Temple_Palace", "pack": "18_grand_palaces_fortresses.blend", "category": "grand_palaces", "keywords": ["surya mandir", "sun temple", "palace", "shikhara", "chariot wheels", "kund", "grand temple", "rajput"]})

    # 8. ROYAL MARBLE BARADARI LAKE PAVILION (12-Door Open Marble Summer Palace in Mughal Rose Garden!)
    c = make_col("Royal_Marble_Baradari_Palace", root)
    parts = [
        box(c, M["pbr_leafy_grass"], (22.0, 20.0, 0.35), (0, 0, 0.175)),
        box(c, M["pbr_water_stream"], (15.5, 13.5, 0.18), (0, 0, 0.38)),
        box(c, M["pbr_red_sandstone"], (11.5, 11.5, 0.85), (0, 0, 0.72), bevel=0.04),
        box(c, M["pbr_marble_royal"], (10.8, 10.8, 0.16), (0, 0, 1.18)),
    ]
    # All 4 Sides Feature 3 Open Scalloped White Marble Arches (Classic 12-Door Baradari!)
    for ry, (ox, oy) in [(0.0, (0, -4.6)), (math.pi, (0, 4.6)), (math.pi * 0.5, (4.6, 0)), (-math.pi * 0.5, (-4.6, 0))]:
        aw_b = _arches_colonnade_facade(c, M, width=9.4, height=4.0, n_bays=3, loc=(ox, oy, 1.26), mat_wall=M["pbr_marble_royal"], mat_arch=M["pbr_red_sandstone"])
        for o in aw_b:
            # Pivot each bay cleanly around center of palace
            dx, dy = o.location.x - ox, o.location.y - oy
            o.rotation_euler = (0, 0, ry)
            o.location = (ox + dx * math.cos(ry) - dy * math.sin(ry), oy + dx * math.sin(ry) + dy * math.cos(ry), 1.26)
        parts.extend(aw_b)
    parts.append(box(c, M["pbr_marble_royal"], (10.2, 10.2, 0.38), (0, 0, 5.26), bevel=0.03))
    parts.extend(_lotus_gumbad(c, M, radius=2.6, loc=(0, 0, 5.45), mat_dome=M["pbr_marble_royal"], gold_finial=True))
    for sx in (-3.6, 3.6):
        for sy in (-3.6, 3.6):
            parts.extend(_chhatri_pavilion(c, M, loc=(sx, sy, 5.45), scale=0.68))
    # Garden Trees & Rose Flowerbeds Around Pool Perimeter
    for gx, gy in [(-8.2, -7.2), (8.2, -7.2), (-8.2, 7.2), (8.2, 7.2)]:
        parts.extend(_branching_forest_tree(c, M, (gx, gy, 0.35), height=4.2, pine=True, seed=int(abs(gx * 7 + gy))))
        parts.extend(_curved_petal_flower(c, FM["red"], FM["yellow"], (gx * 0.72, gy * 0.72, 0.36), flower_r=0.25, petals=8, layers=2, stem_h=0.25, mat_stem=M["grass"]))
    created.append(join_asset(root, "Royal_Marble_Baradari_Palace", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Royal_Marble_Baradari_Palace", "pack": "18_grand_palaces_fortresses.blend", "category": "grand_palaces", "keywords": ["baradari", "marble pavilion", "summer palace", "garden palace", "12 door palace", "mughal garden", "mahal"]})

    render_pack_preview_grid("18_grand_palaces", created, os.path.join(PREV_DIR, "preview_18_grand_palaces.jpg"), cols_n=4, max_items=8)
    save_catalog_entries("18_grand_palaces_fortresses", entries)
    out_b = os.path.join(PACKS_DIR, "18_grand_palaces_fortresses.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 18 SAVED: {out_b} ({len(created)} massive grand palace complexes)")


if __name__ == "__main__":
    build_pack()
