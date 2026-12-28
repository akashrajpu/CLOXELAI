"""
Pack 24: Ancient Armies, Fighting Hordes & Royal War Formations (Blender 4.4.3)
=============================================================================
Mass-crowd MakeHuman warrior hordes, clashing armies, royal war elephants,
cavalry charges, archers, shield walls, siege assaults & epic Mahayuddh battles:

 1. Raja_Grand_Marching_Sena_Horde     (King on Warhorse upfront, Nagada drums, Bhagwa standards & 18 marching soldiers)
 2. Fierce_Sword_Shield_Clash_Horde    (20 rival warriors in furious head-on sword & shield melee combat across mud)
 3. Royal_War_Elephant_Gaja_Sena       (Armored War Elephant carrying Golden Howdah + King & Mahout + 8 bodyguards)
 4. Mass_Archers_Volley_Formation      (12 standing/aiming MakeHuman archers drawing bows + Commander w/ raised sword)
 5. Iron_Spear_ShieldWall_Phalanx      (16 armored warriors locked shoulder-to-shoulder in bristling spear & shield wall)
 6. Heavy_Cavalry_Horse_Charge_Wedge   (5 charging armored horse riders in V-wedge with lances, sabers & banners)
 7. Castle_Gate_Siege_Assault_Horde    (Ashlar fort gatehouse under crowd assault w/ wheeled Battering Ram & Siege Ladder)
 8. Chakravyuh_Circular_Battle_Ring    (16 warriors encircling fierce central sword duel with blazing fire braziers)
 9. Night_Mashaal_Torch_Army_March     (14 night-march warriors carrying blazing Mashaal fire torches & spears)
10. Complete_Kurukshetra_Mahayuddh     (30+ figure monumental war field: Elephant, Cavalry, Infantry Clash & Banners)
"""
import math
import os
import random
import sys

_CUR_DIR = os.path.dirname(os.path.abspath(__file__))
if _CUR_DIR not in sys.path:
    sys.path.insert(0, _CUR_DIR)

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset, link,
    box, cyl, cone, sphere, torus, tube_curve, loft_tube_mesh,
    sculpt_posed_human_from_vault, make_noise_mat, render_pack_preview_grid, save_catalog_entries
)
from shoorveer_rigs import (
    _ashlar_wall_mesh, _voussoir_arch_wall, _fractured_crag_rock, _build_equine_mesh_parts
)
from pack_15_historical_warriors_weapons import _talwar_parts, _make_helmet_mesh, _textured_plane
from pack_17_natural_worlds_palaces import _undulating_terrain_mesh


# ==============================================================================
# POSED WARRIOR TEMPLATE BAKING & MULTI-FACTION CLONING ENGINE
# ==============================================================================
def _bake_warrior_template(col, M, pose_name, world_aims):
    """Bake 1 realistic MakeHuman soldier template in a specific combat stance (decimated cleanly for 30-man crowds)."""
    parts, st = sculpt_posed_human_from_vault(col, "Human_man_villager_kurta", world_aims=world_aims, scale=1.0, loc=(0, 0, 0))
    for ob in parts:
        # Lightweight planar/collapse decimate so 30-soldier hordes stay blazing fast & keep crisp anatomy
        if len(ob.data.vertices) > 1200:
            bpy.ops.object.select_all(action="DESELECT")
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            md = ob.modifiers.new("CrowdOpt", "DECIMATE")
            md.ratio = 0.52
            try:
                bpy.ops.object.modifier_apply(modifier=md.name)
            except Exception:
                pass
    return {"parts": parts, "st": st, "name": pose_name}


def _dhal_shield_parts(col, mat_rim, mat_face, mat_gold, loc, rot=(0, 0, 0), r=0.31):
    """Round Indian Rajput `Dhal` war shield with central boss and 4 brass studs."""
    tmp = make_col("_DhalTmp", col)
    sub = [
        cyl(tmp, mat_face, r, 0.035, (0, 0, 0), rot=(math.pi * 0.5, 0, 0), segs=16),
        torus(tmp, mat_rim, r, 0.022, (0, -0.015, 0), rot=(math.pi * 0.5, 0, 0), segs=16),
        sphere(tmp, mat_gold, r * 0.24, (0, -0.025, 0), scale=(1, 0.45, 1), segs=10),
    ]
    for si in range(4):
        ang = si * math.pi * 0.5 + 0.78
        sub.append(sphere(tmp, mat_gold, 0.022, (math.cos(ang) * r * 0.58, -0.025, math.sin(ang) * r * 0.58), segs=6))
    ob = join_asset(col, "DhalJoined", sub)
    ob.location = loc
    ob.rotation_euler = rot
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
    bpy.data.collections.remove(tmp)
    return ob


def _bow_dhanush_parts(col, M, loc, rot=(0, 0, 0)):
    """Recurved war bow (`Dhanush`) + taut string + steel-tipped arrow."""
    tmp = make_col("_BowTmp", col)
    bow_pts = [
        (0.0, 0.16, -0.68), (0.0, 0.04, -0.36), (0.0, -0.06, 0.0),
        (0.0, 0.04,  0.36), (0.0, 0.16,  0.68),
    ]
    sub = [
        tube_curve(tmp, M["wood_polish"], bow_pts, rad=0.020, res=3),
        cyl(tmp, M["ivory"], 0.005, 1.36, (0.0, 0.16, 0.0), segs=5),  # Bowstring
        cyl(tmp, M["wood_polish"], 0.010, 0.85, (0.02, -0.26, 0.02), rot=(math.pi * 0.5, 0, 0), segs=6),  # Nocked Arrow
        cone(tmp, M["armor_steel"], 0.026, 0.003, 0.09, (0.02, -0.71, 0.02), rot=(math.pi * 0.5, 0, 0), segs=6),
    ]
    ob = join_asset(col, "BowJoined", sub)
    ob.location = loc
    ob.rotation_euler = rot
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
    bpy.data.collections.remove(tmp)
    return ob


def _spawn_soldier(col, M, tpl, loc, z_rot=0.0, faction="rajput", weapon="talwar",
                   shield=True, head="turban", scale=1.0, extra_pitch=0.0):
    """Instantiate a fully dressed, armored & armed warrior from a baked MakeHuman template."""
    cx, cy, cz = loc
    rz_m = Matrix.Rotation(z_rot, 3, "Z")
    out = []

    if faction == "rajput":
        mat_tunic, mat_pant, mat_armor, mat_head = M["carpet_royal"], M["armor_steel"], M["armor_bronze"], M["saffron"]
    elif faction == "royal":
        mat_tunic, mat_pant, mat_armor, mat_head = M["saffron"], M["chiseled_gold_3d"], M["chiseled_gold_3d"], M["carpet_royal"]
    else:  # rival army (dark steel / cobalt / crimson)
        mat_tunic, mat_pant, mat_armor, mat_head = M["clay_cobalt"], M["black_sil"], M["armor_steel"], M["clay_crimson"]

    # Clone human mesh objects and transform into world slot cleanly
    for src_ob in tpl["parts"]:
        dup = src_ob.copy()
        dup.data = src_ob.data.copy()
        if any(k in dup.name.lower() for k in ("pant", "jean", "tunic", "human_m")):
            for mi in range(len(dup.data.materials)):
                mn = dup.data.materials[mi].name.lower() if dup.data.materials[mi] else ""
                if any(ck in mn for ck in ("pant", "jean", "cloth", "tunic", "fabric")):
                    dup.data.materials[mi] = mat_tunic if "tunic" in mn else mat_pant
        dup.scale = (scale, scale, scale)
        dup.rotation_euler = (extra_pitch, 0.0, z_rot)
        dup.location = (cx, cy, cz)
        link(dup, col)
        bpy.ops.object.select_all(action="DESELECT")
        dup.select_set(True)
        bpy.context.view_layer.objects.active = dup
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        out.append(dup)

    st = tpl["st"]
    bw = st.get("bones", {})
    p0 = Vector((cx, cy, cz))

    def _xform(pt):
        return p0 + (rz_m @ (Vector(pt) * scale))

    hx, hy = st["head_xy"]
    head_pos = _xform((hx, hy, st["top_z"]))
    chest_pos = _xform((0, -0.02, 1.30))
    waist_pos = _xform((0, -0.02, 1.02))
    hand_r = _xform(bw.get("hand.R", {}).get("head", (-0.28, -0.32, 1.15)))
    hand_l = _xform(bw.get("hand.L", {}).get("head", ( 0.28, -0.32, 1.12)))

    # Chestplate Armor + Belt + Headgear (Pagdi Turban or Steel Helmet)
    out.append(cyl(col, mat_armor, 0.19 * scale, 0.34 * scale, tuple(chest_pos), rot=(0, 0, z_rot), segs=12))
    out.append(cyl(col, M["clay_crimson"] if faction == "rajput" else M["bronze"], 0.195 * scale, 0.12 * scale, tuple(waist_pos), rot=(0, 0, z_rot), segs=12))
    if head == "helmet":
        out.append(sphere(col, mat_armor, 0.125 * scale, tuple(head_pos + Vector((0, 0, 0.01 * scale))), segs=10))
        out.append(cone(col, M["gold"], 0.022 * scale, 0.004 * scale, 0.10 * scale, tuple(head_pos + Vector((0, 0, 0.13 * scale))), segs=6))
    else:
        out.append(torus(col, mat_head, 0.12 * scale, 0.042 * scale, tuple(head_pos - Vector((0, 0, 0.04 * scale))), rot=(0.12, -0.1, z_rot), segs=14))
        out.append(sphere(col, mat_armor, 0.088 * scale, tuple(head_pos + Vector((0, 0, 0.02 * scale))), segs=10))

    # Left Hand Shield (`Dhal`)
    if shield and weapon != "bow":
        sh_rot = (0.15, 0.0, z_rot + 0.35)
        out.append(_dhal_shield_parts(col, mat_armor, M["leather_saddle"], M["chiseled_gold_3d"], tuple(hand_l), rot=sh_rot, r=0.30 * scale))

    # Right Hand Weapons (`Talwar / Spear / Axe / Bow / Torch / Banner`)
    if weapon == "talwar":
        out.extend(_talwar_parts(col, M, loc=tuple(hand_r), rot=(math.radians(65), math.radians(-18), z_rot), scale=0.82 * scale))
    elif weapon == "spear":
        # Long 3.1m Bhala spear held diagonally forward!
        dir_sp = (rz_m @ Vector((0.0, -0.45, 0.89))).normalized()
        rot_sp = dir_sp.to_track_quat("Z", "Y").to_euler()
        sp_cen = hand_r + dir_sp * (0.45 * scale)
        out.append(cyl(col, M["wood_polish"], 0.020 * scale, 3.0 * scale, tuple(sp_cen), rot=tuple(rot_sp), segs=8))
        tip_p = hand_r + dir_sp * (2.05 * scale)
        out.append(cone(col, M["armor_steel"], 0.048 * scale, 0.004 * scale, 0.34 * scale, tuple(tip_p), rot=tuple(rot_sp), segs=4, smooth=False))
    elif weapon == "axe":
        rot_ax = (math.radians(52), 0.0, z_rot)
        dir_ax = Euler(rot_ax, "XYZ").to_matrix() @ Vector((0, 0, 1))
        out.append(cyl(col, M["wood_polish"], 0.024 * scale, 1.35 * scale, tuple(hand_r + dir_ax * (0.4 * scale)), rot=rot_ax, segs=7))
        out.append(box(col, M["armor_steel"], (0.03 * scale, 0.34 * scale, 0.24 * scale), tuple(hand_r + dir_ax * (0.98 * scale)), rot=rot_ax, bevel=0.01))
    elif weapon == "bow":
        out.append(_bow_dhanush_parts(col, M, tuple(hand_l), rot=(0.0, 0.0, z_rot)))
    elif weapon == "torch":
        dir_t = (rz_m @ Vector((0.0, -0.25, 0.96))).normalized()
        rot_t = dir_t.to_track_quat("Z", "Y").to_euler()
        out.append(cyl(col, M["wood_polish"], 0.022 * scale, 1.25 * scale, tuple(hand_r + dir_t * (0.45 * scale)), rot=tuple(rot_t), segs=7))
        out.append(cone(col, M["ember_fire_glow"], 0.085 * scale, 0.015 * scale, 0.34 * scale, tuple(hand_r + dir_t * (1.18 * scale)), rot=tuple(rot_t), segs=8))
    elif weapon == "banner":
        flag_top = hand_r + Vector((0, 0, 1.65 * scale))
        out.append(cyl(col, M["steel"], 0.028 * scale, 3.8 * scale, tuple(hand_r + Vector((0, 0, 1.25 * scale))), segs=8))
        out.append(_textured_plane(col, M["bhagwa_flag"] if faction != "rival" else M["clay_crimson"],
                                   f"ArmyBanner_{faction}", 1.65 * scale, 0.92 * scale,
                                   loc=tuple(flag_top + rz_m @ Vector((0, 0.78 * scale, 0.95 * scale))),
                                   rot=(0, 0, z_rot + math.pi * 0.5), wave_amp=0.09, swallow_tail=True))
    return out


def _build_war_elephant_with_howdah(col, M, loc=(0, 0, 0), z_rot=0.0, scale=1.0):
    """Build massive armored Indian War Elephant (`Gaja`) carrying carved Golden Royal Howdah."""
    cx, cy, cz = loc
    tmp = make_col("_GajaTmp", col)
    # Muscular elephant body loft + arched trunk + domed skull + flared ears + twin white tusks + 4 pillar legs!
    body_pts = [
        ((0,  1.85, 1.75), 0.55, 0.65), ((0,  1.15, 2.05), 0.92, 0.95),
        ((0,  0.00, 2.15), 1.02, 1.02), ((0, -1.10, 2.02), 0.92, 0.96),
        ((0, -1.85, 2.25), 0.68, 0.72), ((0, -2.25, 2.48), 0.64, 0.74),
    ]
    sub = [
        loft_tube_mesh(tmp, M["skin_elephant"], "GajaBody", [{"pos": p[0], "rx": p[1], "ry": p[2]} for p in body_pts], n_seg=18),
        # Sweeping curling Trunk pointing forward (-Y)!
        loft_tube_mesh(tmp, M["skin_elephant"], "GajaTrunk", [
            {"pos": (0, -2.65, 2.25), "rx": 0.28, "ry": 0.28},
            {"pos": (0, -3.10, 1.75), "rx": 0.20, "ry": 0.20},
            {"pos": (0, -3.35, 1.15), "rx": 0.14, "ry": 0.14},
            {"pos": (0, -3.20, 0.72), "rx": 0.10, "ry": 0.10},
            {"pos": (0, -3.55, 0.85), "rx": 0.08, "ry": 0.08},
        ], n_seg=12),
        # Royal crimson-gold armored forehead plate (`Mastak`) & Crimson/Gold Saddle Caparison (`Jhool`)!
        box(tmp, M["chiseled_gold_3d"], (0.72, 0.12, 0.85), (0, -2.72, 2.65), rot=(0.25, 0, 0), bevel=0.03),
        box(tmp, M["carpet_royal"], (2.15, 2.45, 1.15), (0, 0.05, 2.25), bevel=0.08),
        # Carved Golden Royal Howdah Canopy Frame on Elephant's Back!
        box(tmp, M["chiseled_gold_3d"], (1.45, 1.75, 0.45), (0, 0.05, 3.12), bevel=0.04),
        box(tmp, M["chiseled_gold_3d"], (1.35, 0.15, 0.85), (0, 0.82, 3.75), bevel=0.03),
    ]
    for lx, ly in [(-0.56, -1.05), (0.56, -1.05), (-0.56, 1.15), (0.56, 1.15)]:
        sub.append(cyl(tmp, M["skin_elephant"], 0.28, 1.65, (lx, ly, 0.82), segs=12))
        sub.append(cyl(tmp, M["ivory"], 0.29, 0.12, (lx, ly, 0.06), segs=12))
    for sx in (-1, 1):
        # Flapping huge scalloped elephant ears + curved ivory Tusks tipped with brass war blades!
        sub.append(sphere(tmp, M["skin_elephant"], 0.65, (sx * 0.88, -2.1, 2.45), rot=(0.1, 0, sx * 0.45), scale=(0.16, 0.85, 1.15), segs=12))
        sub.append(tube_curve(tmp, M["ivory"], [(sx * 0.32, -2.65, 2.05), (sx * 0.42, -3.25, 1.75), (sx * 0.36, -3.72, 2.05)], rad=0.08, res=4))
        sub.append(cyl(tmp, M["chiseled_gold_3d"], 0.085, 0.25, (sx * 0.37, -3.55, 1.92), rot=(0.95, 0, 0), segs=8))
    for px in (-0.62, 0.62):
        for py in (-0.72, 0.82):
            sub.append(cyl(tmp, M["chiseled_gold_3d"], 0.045, 1.25, (px, py, 3.75), segs=8))
    sub.append(cone(tmp, M["carpet_royal"], 1.15, 0.15, 0.65, (0, 0.05, 4.68), segs=4, rot=(0, 0, math.pi * 0.25)))

    ob = join_asset(col, "WarElephant_Howdah", sub)
    ob.scale = (scale, scale, scale)
    ob.rotation_euler = (0, 0, z_rot)
    ob.location = (cx, cy, cz)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.data.collections.remove(tmp)
    return ob


def _build_mounted_rider(col, M, tpl_ride, loc=(0, 0, 0), z_rot=0.0, faction="rajput", weapon="talwar"):
    """Build Marwari Warhorse + Armored MakeHuman Warrior mounted cleanly in the saddle."""
    cx, cy, cz = loc
    tmp = make_col("_CavTmp", col)
    horse_ob = _build_equine_mesh_parts(tmp, M)
    # Note: _build_equine_mesh_parts faces +Y; rotate z_rot + pi so rider & horse face -Y cleanly when z_rot=0!
    horse_ob.rotation_euler = (0, 0, z_rot + math.pi)
    horse_ob.location = (cx, cy, cz)
    bpy.ops.object.select_all(action="DESELECT")
    horse_ob.select_set(True)
    bpy.context.view_layer.objects.active = horse_ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
    out = [link(horse_ob, col)]
    rz_m = Matrix.Rotation(z_rot, 3, "Z")
    saddle_pos = Vector((cx, cy, cz)) + rz_m @ Vector((0, 0.08, 0.44))
    out.extend(_spawn_soldier(col, M, tpl_ride, tuple(saddle_pos), z_rot=z_rot, faction=faction, weapon=weapon, shield=True, head="turban" if faction != "rival" else "helmet", scale=0.92))
    out.append(box(col, M["carpet_royal"] if faction != "rival" else M["clay_cobalt"], (0.58, 0.82, 0.14), (cx, cy, cz + 1.32), rot=(0, 0, z_rot), bevel=0.04))
    bpy.data.collections.remove(tmp)
    return out


# ==============================================================================
# BUILD ALL 10 ANCIENT ARMIES & FIGHTING HORDES (PACK 24)
# ==============================================================================
def build_pack():
    new_pack_scene()
    M = get_mats()
    root = make_col("Pack24_AncientArmies_FightingHordes")
    entries, created = [], []
    rng = random.Random(2424)

    # Bake 5 reusable dynamic MakeHuman battle stance templates ONCE (<2 seconds!)
    tmpl_c = make_col("_BakedPoseTemplates")
    T_SWORD_RAISE = _bake_warrior_template(tmpl_c, M, "sword_raise", [
        ("upperarm01.R", (-0.42, -0.35,  0.65)), ("lowerarm01.R", (-0.15, -0.45,  0.88)),
        ("upperarm01.L", ( 0.45, -0.42, -0.35)), ("lowerarm01.L", ( 0.18, -0.78,  0.22)),
    ])
    T_SWORD_SLASH = _bake_warrior_template(tmpl_c, M, "sword_slash", [
        ("upperarm01.R", (-0.52, -0.68,  0.15)), ("lowerarm01.R", (-0.25, -0.88, -0.15)),
        ("upperarm01.L", ( 0.48, -0.25, -0.55)), ("lowerarm01.L", ( 0.25, -0.65,  0.18)),
        ("thigh01.R",    (-0.15, -0.45, -0.85)), ("thigh01.L",    ( 0.15,  0.35, -0.90)),
    ])
    T_SPEAR_GUARD = _bake_warrior_template(tmpl_c, M, "spear_guard", [
        ("upperarm01.R", (-0.38, -0.35, -0.42)), ("lowerarm01.R", (-0.18, -0.75,  0.32)),
        ("upperarm01.L", ( 0.42, -0.45, -0.28)), ("lowerarm01.L", ( 0.18, -0.82,  0.18)),
    ])
    T_ARCHER_BOW = _bake_warrior_template(tmpl_c, M, "archer_bow", [
        ("upperarm01.L", ( 0.10, -0.95,  0.18)), ("lowerarm01.L", ( 0.05, -0.98,  0.22)),
        ("upperarm01.R", (-0.48, -0.25,  0.15)), ("lowerarm01.R", (-0.18, -0.85,  0.12)),
    ])
    T_CAVALRY = _bake_warrior_template(tmpl_c, M, "cavalry_ride", [
        ("upperleg01.L", (-0.42, -0.35, -0.78)), ("lowerleg01.L", (-0.18,  0.25, -0.92)),
        ("upperleg01.R", ( 0.42, -0.35, -0.78)), ("lowerleg01.R", ( 0.18,  0.25, -0.92)),
        ("upperarm01.R", (-0.42, -0.35,  0.65)), ("lowerarm01.R", (-0.18, -0.45,  0.88)),
    ])

    # 1. RAJA GRAND MARCHING SENA HORDE (King on Warhorse upfront + Drummer + 2 Banner Bearers + 18 Armored Infantry!)
    c = make_col("Raja_Grand_Marching_Sena_Horde", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_mud_battle"], "SenaMarchMud", 12.5, 14.5, 24, 24, lambda x, y: 0.10 * math.sin(x * 0.6) * math.cos(y * 0.5))]
    # Royal King upfront mounted on armored Marwari Warhorse leading the army (-Y)
    parts.extend(_build_mounted_rider(c, M, T_CAVALRY, loc=(0.0, -4.6, 0.0), z_rot=0.0, faction="royal", weapon="talwar"))
    # Twin Standard Bearers flanking the King + Twin War Drummer (`Nagada`) + 16 Marching Warriors behind!
    parts.extend(_spawn_soldier(c, M, T_SPEAR_GUARD, (-1.9, -2.6, 0.0), z_rot=0.0, faction="rajput", weapon="banner", shield=False, head="turban"))
    parts.extend(_spawn_soldier(c, M, T_SPEAR_GUARD, ( 1.9, -2.6, 0.0), z_rot=0.0, faction="rajput", weapon="banner", shield=False, head="turban"))
    for row_i, ry in enumerate((-1.2, 0.6, 2.4, 4.2)):
        for col_i, rx in enumerate((-3.2, -1.5, 0.0, 1.5, 3.2)):
            if row_i == 0 and col_i == 2:
                continue
            wpn = "spear" if (row_i + col_i) % 2 == 0 else "talwar"
            hd = "helmet" if col_i % 2 == 1 else "turban"
            tpl_u = T_SPEAR_GUARD if wpn == "spear" else T_SWORD_RAISE
            parts.extend(_spawn_soldier(c, M, tpl_u, (rx + rng.uniform(-0.15, 0.15), ry + rng.uniform(-0.15, 0.15), 0.0),
                                        z_rot=rng.uniform(-0.15, 0.15), faction="rajput", weapon=wpn, shield=True, head=hd))
    created.append(join_asset(root, "Raja_Grand_Marching_Sena_Horde", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Raja_Grand_Marching_Sena_Horde", "pack": "24_ancient_armies_fighting_hordes.blend", "category": "ancient_armies", "keywords": ["king army", "raja sena", "marching horde", "jhund", "warriors", "warhorse", "ancient battle"]})

    # 2. FIERCE SWORD & SHIELD CLASHING HORDE (20 Warriors in Chaotic Head-On Melee Combat!)
    c = make_col("Fierce_Sword_Shield_Clash_Horde", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_mud_battle"], "ClashMud", 12.5, 11.5, 22, 22, lambda x, y: 0.12 * math.sin(x * 0.7) * math.cos(y * 0.7)),
        _fractured_crag_rock(c, M["pbr_rock_cracked"], "ClashCragL", (1.8, 1.4, 0.8), (-4.8, -3.5, 0.2), seed=12),
        _fractured_crag_rock(c, M["pbr_rock_cracked"], "ClashCragR", (1.6, 1.3, 0.7), ( 4.8,  3.2, 0.2), seed=13),
    ]
    # Left Army (`rajput`, x < 0, facing right -pi/2) smashing into Right Army (`rival`, x > 0, facing left +pi/2)!
    for row in range(3):
        ry = -2.8 + row * 2.6 + rng.uniform(-0.3, 0.3)
        for rank, lx in enumerate((-0.85, -2.25, -3.65)):
            wpn = ["talwar", "axe", "spear"][(row + rank) % 3]
            tpl_u = T_SWORD_SLASH if rank == 0 else T_SWORD_RAISE
            parts.extend(_spawn_soldier(c, M, tpl_u, (lx, ry + rng.uniform(-0.35, 0.35), 0.0),
                                        z_rot=-math.pi * 0.5 + rng.uniform(-0.3, 0.3), faction="rajput", weapon=wpn, shield=True, head="turban" if rank % 2 == 0 else "helmet"))
        for rank, rx in enumerate((0.85, 2.25, 3.65)):
            wpn = ["talwar", "spear", "axe"][(row + rank) % 3]
            tpl_u = T_SWORD_SLASH if rank == 0 else T_SWORD_RAISE
            parts.extend(_spawn_soldier(c, M, tpl_u, (rx, ry + rng.uniform(-0.35, 0.35), 0.0),
                                        z_rot=math.pi * 0.5 + rng.uniform(-0.3, 0.3), faction="rival", weapon=wpn, shield=True, head="helmet"))
    # Glowing fire brazier & scattered battle arrows
    parts.append(sphere(c, M["ember_fire_glow"], 0.25, (-4.2, 3.5, 0.35), segs=8))
    created.append(join_asset(root, "Fierce_Sword_Shield_Clash_Horde", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Fierce_Sword_Shield_Clash_Horde", "pack": "24_ancient_armies_fighting_hordes.blend", "category": "ancient_armies", "keywords": ["fighting crowd", "jhund me ladte hue", "melee", "sword fight", "warriors clashing", "battlefield"]})

    # 3. ROYAL WAR ELEPHANT (`GAJA SENA` + KING IN GOLDEN HOWDAH + BODYGUARDS)
    c = make_col("Royal_War_Elephant_Gaja_Sena", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_mud_battle"], "GajaGround", 10.5, 10.5, 20, 20, lambda x, y: 0.08 * math.cos(x * 0.6))]
    parts.append(_build_war_elephant_with_howdah(c, M, loc=(0, 0, 0.0), z_rot=0.0, scale=1.05))
    # King seated/standing inside Golden Howdah raising sword + Mahout in front + 8 Infantry Spearsmen!
    parts.extend(_spawn_soldier(c, M, T_SWORD_RAISE, (0.0, 0.15, 2.35), z_rot=0.0, faction="royal", weapon="talwar", shield=False, head="turban", scale=0.92))
    parts.extend(_spawn_soldier(c, M, T_SPEAR_GUARD, (0.0, -1.75, 1.95), z_rot=0.0, faction="rajput", weapon="spear", shield=False, head="turban", scale=0.85))
    for ang_i in range(8):
        ang = ang_i * 2.0 * math.pi / 8 + 0.3
        gx, gy = math.cos(ang) * 3.6, math.sin(ang) * 3.8
        parts.extend(_spawn_soldier(c, M, T_SPEAR_GUARD, (gx, gy, 0.0), z_rot=rng.uniform(-0.25, 0.25), faction="rajput", weapon="spear" if ang_i % 2 == 0 else "talwar", shield=True, head="helmet"))
    created.append(join_asset(root, "Royal_War_Elephant_Gaja_Sena", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Royal_War_Elephant_Gaja_Sena", "pack": "24_ancient_armies_fighting_hordes.blend", "category": "ancient_armies", "keywords": ["war elephant", "hathi sena", "gaja", "howdah", "raja", "king elephant", "ancient army"]})

    # 4. MASS ARCHERS VOLLEY FORMATION (`DHANURDHAR SENA` - 12 ARCHERS + CAPTAIN)
    c = make_col("Mass_Archers_Volley_Formation", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_mud_battle"], "ArcherHill", 10.5, 9.5, 18, 18, lambda x, y: max(0.0, y * 0.18))]
    for row_i, ry in enumerate((-2.0, 0.2, 2.4)):
        for col_i in range(4):
            ax = -2.85 + col_i * 1.9 + (0.6 if row_i % 2 == 1 else 0.0)
            az = max(0.0, ry * 0.18)
            parts.extend(_spawn_soldier(c, M, T_ARCHER_BOW, (ax, ry, az), z_rot=0.0, faction="rajput", weapon="bow", shield=False, head="turban" if col_i % 2 == 0 else "helmet"))
    # Archer Captain forward right shouting volley order with raised Talwar!
    parts.extend(_spawn_soldier(c, M, T_SWORD_RAISE, (3.4, -2.5, 0.0), z_rot=0.25, faction="royal", weapon="talwar", shield=True, head="turban"))
    created.append(join_asset(root, "Mass_Archers_Volley_Formation", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mass_Archers_Volley_Formation", "pack": "24_ancient_armies_fighting_hordes.blend", "category": "ancient_armies", "keywords": ["archers", "dhanush", "arrows", "dhanurdhar", "army volley", "bowman horde"]})

    # 5. IRON SPEAR & SHIELD-WALL PHALANX BATTALION (16 LOCKED WARRIORS)
    c = make_col("Iron_Spear_ShieldWall_Phalanx", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_mud_battle"], "PhalanxGround", 10.5, 8.5, 18, 16, lambda x, y: 0.05 * math.sin(x))]
    for row_i, ry in enumerate((-1.8, -0.4, 1.0, 2.4)):
        for col_i in range(4):
            px = -2.4 + col_i * 1.6 + (0.35 if row_i % 2 == 1 else 0.0)
            parts.extend(_spawn_soldier(c, M, T_SPEAR_GUARD, (px, ry, 0.0), z_rot=0.0, faction="rival" if row_i > 1 else "rajput",
                                        weapon="spear", shield=True, head="helmet"))
    created.append(join_asset(root, "Iron_Spear_ShieldWall_Phalanx", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Iron_Spear_ShieldWall_Phalanx", "pack": "24_ancient_armies_fighting_hordes.blend", "category": "ancient_armies", "keywords": ["phalanx", "shield wall", "spears", "bhala", "battalion", "infantry horde"]})

    # 6. HEAVY CAVALRY WARHORSE CHARGE WEDGE (5 CHARGING HORSE RIDERS + BANNERS)
    c = make_col("Heavy_Cavalry_Horse_Charge_Wedge", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_mud_battle"], "CavMud", 11.5, 12.5, 18, 20, lambda x, y: 0.08 * math.sin(x * 0.6))]
    for hx, hy, wpn, fac in [
        (0.0, -3.5, "talwar", "royal"), (-2.2, -1.2, "spear", "rajput"), (2.2, -1.2, "spear", "rajput"),
        (-4.0, 1.5, "banner", "rajput"), (4.0, 1.5, "talwar", "rajput"),
    ]:
        parts.extend(_build_mounted_rider(c, M, T_CAVALRY, loc=(hx, hy, 0.0), z_rot=rng.uniform(-0.12, 0.12), faction=fac, weapon=wpn))
    created.append(join_asset(root, "Heavy_Cavalry_Horse_Charge_Wedge", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Heavy_Cavalry_Horse_Charge_Wedge", "pack": "24_ancient_armies_fighting_hordes.blend", "category": "ancient_armies", "keywords": ["cavalry", "horse charge", "ghudsawar sena", "knights", "rajput riders", "warhorses"]})

    # 7. CASTLE GATE SIEGE ASSAULT CROWD (Stone Fort Portal + Battering Ram + Siege Ladder + 12 Warriors!)
    c = make_col("Castle_Gate_Siege_Assault_Horde", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_mud_battle"], "SiegeMud", 12.5, 12.5, 20, 20, lambda x, y: 0.06 * math.sin(y)),
    ]
    gate_wall = _voussoir_arch_wall(c, M["pbr_castle_broken"], M["pbr_rock_cracked"], width=9.6, height=4.8, depth=0.95, arch_w=3.2, arch_h=3.2, seed=41)
    for o in gate_wall:
        o.location.y = 3.2
    parts.extend(gate_wall)
    # Closed heavy studded wooden fort doors under assault + Wheeled Heavy Battering Ram!
    parts.append(box(c, M["wood_polish"], (3.1, 0.24, 3.1), (0, 3.2, 1.55), bevel=0.03))
    parts.append(cyl(c, M["wood_polish"], 0.22, 3.6, (0, 0.8, 1.05), rot=(math.pi * 0.5, 0, 0), segs=10))
    parts.append(cone(c, M["iron"], 0.26, 0.05, 0.48, (0, 2.75, 1.05), rot=(-math.pi * 0.5, 0, 0), segs=8))
    for wx in (-0.55, 0.55):
        for wy in (-0.2, 1.6):
            parts.append(cyl(c, M["wood_polish"], 0.34, 0.14, (wx, wy, 0.34), rot=(0, math.pi * 0.5, 0), segs=12))
    # Siege Scaling Ladder leaning onto right rampart (-X=-2.6)
    for sx in (-2.95, -2.35):
        parts.append(cyl(c, M["wood_polish"], 0.04, 5.2, (sx, 1.6, 2.45), rot=(-0.38, 0, 0), segs=6))
    for ri in range(10):
        u = ri / 9.0
        parts.append(cyl(c, M["wood_polish"], 0.025, 0.65, (-2.65, 0.6 + u * 1.9, 0.4 + u * 4.1), rot=(0, math.pi * 0.5, 0), segs=6))
    # 12 Besieging Soldiers pushing Battering Ram + scaling & guarding + 2 Defenders on parapet!
    for sx, sy, rot_z, wpn in [
        (-0.8, 0.2, math.pi, "spear"), (0.8, 0.2, math.pi, "spear"),
        (-0.8, 1.4, math.pi, "talwar"), (0.8, 1.4, math.pi, "talwar"),
        (-2.6, 0.2, math.pi, "axe"), (-3.6, -1.5, math.pi, "talwar"),
        ( 2.4, -0.8, math.pi, "spear"), ( 3.4, -2.0, math.pi, "banner"),
        (-1.4, -2.8, math.pi, "bow"), ( 1.4, -2.8, math.pi, "bow"),
    ]:
        parts.extend(_spawn_soldier(c, M, T_SWORD_RAISE if wpn != "bow" else T_ARCHER_BOW, (sx, sy, 0.0), z_rot=rot_z, faction="rajput", weapon=wpn, shield=True, head="helmet"))
    for dx in (-2.8, 2.8):
        parts.extend(_spawn_soldier(c, M, T_ARCHER_BOW, (dx, 3.2, 4.8), z_rot=0.0, faction="rival", weapon="bow", shield=False, head="helmet"))
    created.append(join_asset(root, "Castle_Gate_Siege_Assault_Horde", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Castle_Gate_Siege_Assault_Horde", "pack": "24_ancient_armies_fighting_hordes.blend", "category": "ancient_armies", "keywords": ["siege", "castle assault", "battering ram", "kila hamla", "ladder", "fighting crowd", "fort gate"]})

    # 8. CHAKRAVYUH CIRCULAR BATTLE DUEL RING (16 WARRIORS ENCIRCLING CENTRAL CLASH!)
    c = make_col("Chakravyuh_Circular_Battle_Ring", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_mud_battle"], "RingGround", 11.5, 11.5, 20, 20, lambda x, y: 0.06 * math.sin(x * 0.8))]
    # Hero Central Duel: Saffron Hero vs Cobalt Commander mid-sword clash!
    parts.extend(_spawn_soldier(c, M, T_SWORD_SLASH, (-0.58, 0.0, 0.0), z_rot=-math.pi * 0.5, faction="royal", weapon="talwar", shield=True, head="turban"))
    parts.extend(_spawn_soldier(c, M, T_SWORD_SLASH, ( 0.58, 0.0, 0.0), z_rot= math.pi * 0.5, faction="rival", weapon="axe",    shield=True, head="helmet"))
    # Outer tight ring of 14 shouting & clashing warriors looking inward!
    for ri in range(14):
        ang = ri * 2.0 * math.pi / 14
        rx, ry = math.cos(ang) * 3.45, math.sin(ang) * 3.45
        z_in = ang + math.pi * 0.5
        parts.extend(_spawn_soldier(c, M, T_SWORD_RAISE if ri % 2 == 0 else T_SPEAR_GUARD, (rx, ry, 0.0), z_rot=z_in,
                                    faction="rajput" if ri % 2 == 0 else "rival", weapon="talwar" if ri % 3 else "spear", shield=True, head="helmet" if ri % 2 else "turban"))
    for fx, fy in [(-2.2, -2.2), (2.2, -2.2), (-2.2, 2.2), (2.2, 2.2)]:
        parts.append(cyl(c, M["iron"], 0.14, 0.85, (fx, fy, 0.42), segs=8))
        parts.append(sphere(c, M["ember_fire_glow"], 0.22, (fx, fy, 0.95), segs=8))
    created.append(join_asset(root, "Chakravyuh_Circular_Battle_Ring", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Chakravyuh_Circular_Battle_Ring", "pack": "24_ancient_armies_fighting_hordes.blend", "category": "ancient_armies", "keywords": ["chakravyuh", "duel ring", "fighting circle", "jhund", "braziers", "gladiator", "warriors"]})

    # 9. NIGHT MASHAAL FIRE-TORCH MARCHING RAID ARMY (14 SOLDIERS W/ BLAZING TORCHES!)
    c = make_col("Night_Mashaal_Torch_Army_March", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_cliff"], "NightPassTrail", 10.5, 13.5, 18, 22, lambda x, y: max(0.0, (abs(x) - 2.6) * 0.55) + 0.08 * math.sin(y)),
    ]
    for row_i, ry in enumerate((-4.2, -1.8, 0.6, 3.0)):
        for col_i, rx in enumerate((-1.8, 0.0, 1.8)):
            wpn = "torch" if (row_i + col_i) % 2 == 0 else "spear"
            parts.extend(_spawn_soldier(c, M, T_SWORD_RAISE if wpn == "torch" else T_SPEAR_GUARD,
                                        (rx + rng.uniform(-0.2, 0.2), ry + rng.uniform(-0.2, 0.2), 0.0),
                                        z_rot=rng.uniform(-0.15, 0.15), faction="rajput", weapon=wpn, shield=True, head="turban"))
    parts.extend(_spawn_soldier(c, M, T_SPEAR_GUARD, (0.0, -5.6, 0.0), z_rot=0.0, faction="royal", weapon="banner", shield=False, head="turban"))
    created.append(join_asset(root, "Night_Mashaal_Torch_Army_March", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Night_Mashaal_Torch_Army_March", "pack": "24_ancient_armies_fighting_hordes.blend", "category": "ancient_armies", "keywords": ["torch march", "mashaal", "night army", "raid", "jhund", "ancient soldiers", "fire torches"]})

    # 10. COMPLETE KURUKSHETRA MAHAYUDDH EPIC WAR FIELD (30+ FIGURES: ELEPHANT, CAVALRY, HORDES & BANNERS!)
    c = make_col("Complete_Kurukshetra_Mahayuddh", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_mud_battle"], "MahayuddhField", 18.0, 16.0, 28, 26, lambda x, y: 0.14 * math.sin(x * 0.4) * math.cos(y * 0.4)),
        _fractured_crag_rock(c, M["pbr_rock_cracked"], "BattleRockL", (2.4, 1.8, 1.2), (-6.8, -5.5, 0.2), seed=77),
        _fractured_crag_rock(c, M["pbr_rock_cracked"], "BattleRockR", (2.4, 1.8, 1.2), ( 6.8,  5.5, 0.2), seed=78),
    ]
    # Royal Elephant commanding center-back Left + 2 Warhorse Riders on flanks!
    parts.append(_build_war_elephant_with_howdah(c, M, loc=(-4.6, -0.5, 0.0), z_rot=-math.pi * 0.45, scale=0.95))
    parts.extend(_spawn_soldier(c, M, T_SWORD_RAISE, (-4.6, -0.5, 2.2), z_rot=-math.pi * 0.45, faction="royal", weapon="talwar", shield=False, head="turban", scale=0.9))
    parts.extend(_build_mounted_rider(c, M, T_CAVALRY, loc=(-3.2, 3.8, 0.0), z_rot=-math.pi * 0.5, faction="rajput", weapon="spear"))
    parts.extend(_build_mounted_rider(c, M, T_CAVALRY, loc=( 3.8, -3.6, 0.0), z_rot= math.pi * 0.5, faction="rival", weapon="talwar"))
    # Two Huge Clashing Armies colliding along center ridge (x=-2..+2)!
    for row in range(4):
        ry = -3.8 + row * 2.4
        for col_i, lx in enumerate((-0.75, -2.05)):
            parts.extend(_spawn_soldier(c, M, T_SWORD_SLASH if col_i == 0 else T_SPEAR_GUARD, (lx, ry, 0.0), z_rot=-math.pi * 0.5,
                                        faction="rajput", weapon="talwar" if col_i == 0 else "spear", shield=True, head="turban"))
        for col_i, rx in enumerate((0.75, 2.05, 3.55)):
            wpn = "bow" if col_i == 2 else ("talwar" if col_i == 0 else "spear")
            tpl_u = T_ARCHER_BOW if wpn == "bow" else (T_SWORD_SLASH if col_i == 0 else T_SPEAR_GUARD)
            parts.extend(_spawn_soldier(c, M, tpl_u, (rx, ry, 0.0), z_rot=math.pi * 0.5,
                                        faction="rival", weapon=wpn, shield=(wpn != "bow"), head="helmet"))
    # Tall fluttering War Banners rising above both armies!
    parts.extend(_spawn_soldier(c, M, T_SPEAR_GUARD, (-3.6, -3.8, 0.0), z_rot=-math.pi * 0.5, faction="rajput", weapon="banner", shield=False, head="turban"))
    parts.extend(_spawn_soldier(c, M, T_SPEAR_GUARD, ( 5.2,  1.2, 0.0), z_rot= math.pi * 0.5, faction="rival",  weapon="banner", shield=False, head="helmet"))
    created.append(join_asset(root, "Complete_Kurukshetra_Mahayuddh", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Complete_Kurukshetra_Mahayuddh", "pack": "24_ancient_armies_fighting_hordes.blend", "category": "ancient_armies", "keywords": ["mahayuddh", "kurukshetra", "mahabharat", "big war", "raja sena", "elephant cavalry", "jhund battle"]})

    # Clean temporary template collection before saving
    for o in list(tmpl_c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(tmpl_c)

    render_pack_preview_grid("24_ancient_armies_hordes", created, os.path.join(PREV_DIR, "preview_24_ancient_armies_hordes.jpg"), cols_n=5, max_items=10)
    save_catalog_entries("24_ancient_armies_fighting_hordes", entries)
    out_b = os.path.join(PACKS_DIR, "24_ancient_armies_fighting_hordes.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 24 SAVED: {out_b} ({len(created)} ancient armies & fighting hordes)")


if __name__ == "__main__":
    build_pack()
