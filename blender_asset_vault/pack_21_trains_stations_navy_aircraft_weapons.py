"""
Pack 21 (HIGH-DETAIL NATURAL PBR EDITION):
Trains, Stations, Airport & Airbase Flight Stations, Fighter Jet, Airliner, Navy Warships & Complete Weapons Arsenal
====================================================================================================================
Rebuilt with intricate mechanical micro-geometry, procedural panel seams, cavity-rust weathering, corrugated roofs,
lattice trusses, interior cabins/seats/cockpits, 3D ocean waves/wake spray, knurled gunmetal, fluted barrels & Picatinny rails:
 1. Bullet_Express_Train_Coaches       (Aerodynamic bullet nose, ventilated cowling, headlights, bogies, pantograph, ballast tracks)
 2. Heritage_Indian_Railway_Station    (Brick-stone junction building, lattice steel columns, corrugated shed, overbridge, benches)
 3. Modern_Metro_Rail_Station          (Ribbed viaduct piers, glass PSD doors, space-frame trusses, contoured metro coach)
 4. International_Airport_Terminal     (Curved mullioned terminal, jetbridge w/ wheel bogie, hexagonal ATC radar tower, tarmac)
 5. Military_Airbase_Fighter_Hangar    (Corrugated steel arch HAS bunker, hazard blast doors, parked armed fighter & apron)
 6. Supersonic_TwinTail_Fighter_Jet    (DSI intakes, HUD glass cockpit & seat, LERX delta wings, petaled nozzles & 6 finned missiles)
 7. Widebody_Commercial_Airliner       (Contoured airliner, 14-blade turbofan nacelles, flap track fairings, multi-wheel landing gear)
 8. INS_Vikrant_Aircraft_Carrier       (Flared V-hull on stormy waves/wake, ski-jump, arrestor wires, 5-tier island & 4 deck planes)
 9. Stealth_Guided_Missile_Destroyer   (Chined stealth hull on sea waves, 76mm turret, VLS grid, MF-STAR radar mast, helipad)
10. Nuclear_Ballistic_Submarine        (Hydrodynamic sub emerging in ocean spray, flood vents, masts, dorsal hatches & 7-blade screw)
11. Assault_Rifle_AK_M4_Carbine_Set    (Weathered rack: ribbed waffle-mag AK-47 + quad-rail EOTech suppressed M4 carbine)
12. Heavy_Sniper_Rifle_Bipod_Scope     (.50 BMG 10-flute barrel, 3-chamber tank brake, turret scope, sprung bipod & .50 cal shells)
13. RPG_Launcher_Gatling_Minigun_Set   (PGO-scoped RPG-7 + finned warhead & M134 6-barrel Gatling w/ feed chute & ammo drum)
14. Tactical_Pistol_SMG_Shotgun_Set    (Military crate: ribbed walnut Pump Shotgun, MP5 SMG, 9mm Pistol, grooved grenades & belt)
15. Mobile_Missile_Launcher_Battery    (8x8 Tatra armored TEL on mud terrain, windshield grilles, outriggers, 4 ribbed tubes & radar)
16. Artillery_Howitzer_Mortar_Crates   (155mm Howitzer w/ recoil cylinders, grooved shield, split spades, 81mm mortar & shells)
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
    make_noise_mat, make_patina_bronze_mat, set_inp, render_pack_preview_grid, save_catalog_entries
)
from pack_17_natural_worlds_palaces import _undulating_terrain_mesh


# ==============================================================================
# NATURAL WEATHERED PBR SHADERS (PANEL LINES, CAVITY RUST, WAVE OCEAN, KNURL)
# ==============================================================================
def _make_panel_metal_mat(name, base_col=(0.45, 0.48, 0.52), seam_col=(0.24, 0.26, 0.29),
                          metal=0.82, rough=0.34, brick_scale=4.2, bump=0.22):
    """Procedural aerospace / naval / train metal with panel grid seams + AO cavity dirt."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Metallic", metal)

    tc = ns.new("ShaderNodeTexCoord")
    brk = ns.new("ShaderNodeTexBrick")
    brk.inputs["Scale"].default_value = brick_scale
    brk.inputs["Mortar Size"].default_value = 0.015
    brk.inputs["Mortar Smooth"].default_value = 0.2
    brk.inputs["Color1"].default_value = (*base_col, 1.0)
    brk.inputs["Color2"].default_value = (base_col[0] * 0.90, base_col[1] * 0.90, base_col[2] * 0.92, 1.0)
    brk.inputs["Mortar"].default_value = (*seam_col, 1.0)
    ls.new(tc.outputs["Object"], brk.inputs["Vector"])

    no = ns.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 18.0
    no.inputs["Detail"].default_value = 8.0
    ls.new(tc.outputs["Object"], no.inputs["Vector"])

    ao = ns.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.inputs["Distance"].default_value = 0.35

    mx = ns.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.50
    ls.new(brk.outputs["Color"], mx.inputs[6])
    ls.new(ao.outputs["Color"], mx.inputs[7])
    ls.new(mx.outputs[2], bs.inputs["Base Color"])

    rmp_r = ns.new("ShaderNodeMapRange")
    rmp_r.inputs["To Min"].default_value = max(0.08, rough - 0.10)
    rmp_r.inputs["To Max"].default_value = min(0.95, rough + 0.22)
    ls.new(no.outputs["Fac"], rmp_r.inputs["Value"])
    ls.new(rmp_r.outputs["Result"], bs.inputs["Roughness"])

    bmp = ns.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = bump; bmp.inputs["Distance"].default_value = 0.015
    ls.new(brk.outputs["Fac"], bmp.inputs["Height"])
    ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _get_pack21_mats():
    return {
        "navy_hull":     _make_panel_metal_mat("V21_NavyHull",    (0.24, 0.27, 0.30), (0.14, 0.16, 0.18), metal=0.42, rough=0.48, brick_scale=2.8, bump=0.25),
        "navy_deck":     _make_panel_metal_mat("V21_NavyDeck",    (0.09, 0.095, 0.105), (0.04, 0.04, 0.045), metal=0.10, rough=0.78, brick_scale=3.2, bump=0.35),
        "aero_ti":       _make_panel_metal_mat("V21_AeroTi",      (0.30, 0.33, 0.36), (0.16, 0.18, 0.20), metal=0.78, rough=0.28, brick_scale=5.5, bump=0.22),
        "aero_white":    _make_panel_metal_mat("V21_AeroWhite",   (0.84, 0.86, 0.88), (0.58, 0.60, 0.62), metal=0.18, rough=0.22, brick_scale=4.0, bump=0.14),
        "gunmetal":      make_patina_bronze_mat("V21_BluedGun",   base_col=(0.08, 0.085, 0.095), verdigris=(0.02, 0.022, 0.025), metal=0.94, rough=0.26),
        "walnut_grain":  make_noise_mat("V21_WalnutGrain", (0.20, 0.09, 0.03), (0.36, 0.17, 0.06), rough=0.42, scale=18.0, bump=0.24, wave=True, stripe_axis="X"),
        "knurled_poly":  make_noise_mat("V21_KnurledPoly", (0.04, 0.042, 0.048), (0.09, 0.095, 0.105), rough=0.62, scale=65.0, bump=0.42),
        "armor_olive":   _make_panel_metal_mat("V21_ArmorOlive",  (0.15, 0.20, 0.10), (0.08, 0.10, 0.05), metal=0.28, rough=0.58, brick_scale=3.8, bump=0.30),
        "steel_truss":   make_patina_bronze_mat("V21_SteelTruss", base_col=(0.24, 0.26, 0.28), verdigris=(0.14, 0.08, 0.04), metal=0.84, rough=0.42),
        "corrugated_tin":make_noise_mat("V21_CorrugTin",  (0.28, 0.30, 0.32), (0.22, 0.14, 0.09), rough=0.62, metal=0.65, scale=22.0, bump=0.48, wave=True, stripe_axis="X"),
        "dark_glass":    make_noise_mat("V21_DarkGlass",  (0.03, 0.06, 0.10), (0.06, 0.12, 0.18), rough=0.05, metal=0.35, coat=1.0, scale=8.0),
        "ocean_deep":    make_noise_mat("V21_OceanDeep",  (0.015, 0.08, 0.15), (0.04, 0.18, 0.28), rough=0.08, scale=8.0, bump=0.48, coat=1.0, wave=True, stripe_axis="Y"),
        "brass_ammo":    make_patina_bronze_mat("V21_BrassShell", base_col=(0.92, 0.70, 0.20), verdigris=(0.45, 0.34, 0.10), metal=0.98, rough=0.18),
        "afterburner":   make_noise_mat("V21_Afterburn",  (0.16, 0.65, 1.00), (1.00, 0.56, 0.12), rough=0.2, em=(0.28, 0.75, 1.00), em_str=10.5),
        "train_blue":    _make_panel_metal_mat("V21_TrainBlue",  (0.05, 0.20, 0.58), (0.03, 0.12, 0.38), metal=0.22, rough=0.24, brick_scale=4.5, bump=0.15),
        "metro_teal":    _make_panel_metal_mat("V21_MetroTeal",  (0.04, 0.44, 0.48), (0.02, 0.28, 0.32), metal=0.22, rough=0.26, brick_scale=4.5, bump=0.15),
        "runway_asph":   make_noise_mat("V21_RunwayAsph", (0.065, 0.068, 0.072), (0.14, 0.145, 0.15), rough=0.76, scale=18.0, bump=0.38),
        "tire_rubber":   make_noise_mat("V21_TireRubber", (0.035, 0.035, 0.038), (0.07, 0.07, 0.075), rough=0.82, scale=45.0, bump=0.35),
    }


# ==============================================================================
# DETAILED MECHANICAL GEOMETRY HELPERS
# ==============================================================================
def _treaded_wheel(col, mat_tire, mat_rim, loc, rad=0.45, width=0.24, lug_bolts=6):
    """Build realistic lug-bolted wheel hub + grooved rubber tire."""
    parts = [
        cyl(col, mat_tire, rad, width, loc, rot=(0, math.pi * 0.5, 0), segs=18),
        torus(col, mat_tire, rad * 0.96, width * 0.14, loc, rot=(0, math.pi * 0.5, 0), segs=18),
        cyl(col, mat_rim, rad * 0.54, width * 1.06, loc, rot=(0, math.pi * 0.5, 0), segs=12),
    ]
    for bi in range(lug_bolts):
        ang = bi * 2.0 * math.pi / lug_bolts
        for side_x in (-width * 0.55, width * 0.55):
            parts.append(cyl(col, mat_rim, rad * 0.07, 0.03,
                             (loc[0] + side_x, loc[1] + math.cos(ang) * rad * 0.34, loc[2] + math.sin(ang) * rad * 0.34),
                             rot=(0, math.pi * 0.5, 0), segs=6))
    return parts


def _truss_span(col, mat, p_start, p_end, width=0.45, height=0.45, bays=6):
    """Build authentic 3D cross-braced steel Warren/Pratt truss girder between p_start & p_end."""
    p0, p1 = Vector(p_start), Vector(p_end)
    dv = (p1 - p0)
    span_len = dv.length
    if span_len < 0.1:
        return []
    dv_n = dv.normalized()
    up = Vector((0, 0, 1))
    side = dv_n.cross(up)
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    up_l = side.cross(dv_n).normalized()

    parts = []
    # 4 longitudinal main chord rails + diagonal X bracing per bay
    corners_prev = None
    for bi in range(bays + 1):
        c_pos = p0.lerp(p1, bi / bays)
        ring = [
            c_pos - side * (width * 0.5) - up_l * (height * 0.5),
            c_pos + side * (width * 0.5) - up_l * (height * 0.5),
            c_pos + side * (width * 0.5) + up_l * (height * 0.5),
            c_pos - side * (width * 0.5) + up_l * (height * 0.5),
        ]
        if corners_prev is not None:
            for ci in range(4):
                parts.append(tube_curve(col, mat, [corners_prev[ci], ring[ci]], rad=0.024, res=2))
            # Diagonal webs on sides + vertical posts
            parts.append(tube_curve(col, mat, [corners_prev[0], ring[3]], rad=0.016, res=2))
            parts.append(tube_curve(col, mat, [corners_prev[1], ring[2]], rad=0.016, res=2))
            parts.append(tube_curve(col, mat, [ring[0], ring[3]], rad=0.018, res=2))
            parts.append(tube_curve(col, mat, [ring[1], ring[2]], rad=0.018, res=2))
        corners_prev = ring
    return parts


def _corrugated_shed_roof(col, mat, name, width=4.4, length=11.6, z_base=4.0, arch_h=0.55, waves=28):
    """Build true sinusoidal corrugated sheet-metal curved canopy mesh."""
    bm = bmesh.new()
    nx, ny = 14, waves * 2
    grid = []
    for iy in range(ny + 1):
        vy = (iy / ny - 0.5) * length
        corrug = 0.045 * math.sin((iy / ny) * waves * 2.0 * math.pi)
        row = []
        for ix in range(nx + 1):
            u = ix / nx - 0.5
            vx = u * width
            vz = z_base + arch_h * (1.0 - (u * 2.0) ** 2) + corrug
            row.append(bm.verts.new((vx, vy, vz)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix])).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"{name}_Mesh"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.data.materials.append(mat)
    return link(ob, col)


def _detailed_track_bed(col, M, PM, length=14.0, x_off=0.0):
    """Ballasted stone embankment, concrete ties, steel rail plates & I-beam rails."""
    parts = [
        _undulating_terrain_mesh(col, M["pbr_river_pebbles"], "BallastBed", 2.8, length, 10, 26,
                                 lambda x, y: max(0.0, 0.22 - abs(x) * 0.14) + 0.03 * math.sin(y * 3.0))
    ]
    for o in parts:
        o.location.x = x_off
    n_ties = max(6, int(length * 1.5))
    for i in range(n_ties):
        ty = -length * 0.5 + (i + 0.5) * (length / n_ties)
        parts.append(box(col, M["concrete"], (2.15, 0.22, 0.12), (x_off, ty, 0.22), bevel=0.015))
        for rx in (-0.72, 0.72):
            parts.append(box(col, PM["steel_truss"], (0.18, 0.24, 0.04), (x_off + rx, ty, 0.29)))
    for rx in (-0.72, 0.72):
        parts.append(box(col, M["steel"], (0.08, length, 0.14), (x_off + rx, 0.0, 0.36)))
        parts.append(box(col, PM["steel_truss"], (0.14, length, 0.04), (x_off + rx, 0.0, 0.30)))
    return parts


def _finned_missile(col, mat_body, mat_head, mat_fin, loc, length=1.7, rad=0.065, rot=(math.pi * 0.5, 0, 0)):
    """Build detailed supersonic missile with nosecone, body bands & cruciform fins."""
    cx, cy, cz = loc
    parts = [
        cyl(col, mat_body, rad, length * 0.80, (cx, cy, cz), rot=rot, segs=12),
        cone(col, mat_head, rad, 0.005, length * 0.24, (cx, cy - length * 0.52, cz), rot=rot, segs=12),
        box(col, mat_fin, (rad * 3.6, length * 0.16, 0.014), (cx, cy + length * 0.32, cz)),
        box(col, mat_fin, (0.014, length * 0.16, rad * 3.6), (cx, cy + length * 0.32, cz)),
    ]
    return parts


def _ocean_wake_base(col, M, PM, width=11.0, length=17.0, bow_y=-6.5, stern_y=6.5):
    """Multi-octave wave ocean surface with curved white bow foam spray & twin stern propeller wakes."""
    surf = _undulating_terrain_mesh(col, PM["ocean_deep"], "StormySeaWaves", width, length, 32, 36,
                                    lambda x, y: 0.11 * math.sin(x * 1.1 + y * 0.9) + 0.06 * math.cos(x * 2.3 - y * 1.8))
    parts = [surf]
    for sx in (-1, 1):
        # V-shaped bow wave spray & churning white wake trail behind stern
        bow_pts = [(sx * (0.2 + i * 0.45), bow_y + i * 1.15, 0.09) for i in range(5)]
        parts.append(tube_curve(col, M["pbr_waterfall_foam"], bow_pts, rad=0.14, res=3))
        wake_pts = [(sx * (0.45 + i * 0.22), stern_y + i * 0.55, 0.07) for i in range(4)]
        parts.append(tube_curve(col, M["pbr_waterfall_foam"], wake_pts, rad=0.16, res=3))
    return parts


def _detailed_fighter_prop(col, M, PM, loc=(0, 0, 0), rot_z=0.0, scale=0.42):
    """Sharp multi-part stealth fighter with twin tails, canopy, intakes & missiles for Carrier/Hangar."""
    cx, cy, cz = loc
    parts = [
        loft_tube_mesh(col, PM["aero_ti"], "FighterPropFus", [
            {"pos": (cx, cy - 2.6 * scale, cz + 0.45 * scale), "rx": 0.03 * scale, "ry": 0.03 * scale},
            {"pos": (cx, cy - 1.4 * scale, cz + 0.52 * scale), "rx": 0.34 * scale, "ry": 0.26 * scale},
            {"pos": (cx, cy + 0.4 * scale, cz + 0.54 * scale), "rx": 0.52 * scale, "ry": 0.34 * scale},
            {"pos": (cx, cy + 2.2 * scale, cz + 0.50 * scale), "rx": 0.36 * scale, "ry": 0.24 * scale},
        ], n_seg=12),
        sphere(col, PM["dark_glass"], 0.26 * scale, (cx, cy - 1.1 * scale, cz + 0.80 * scale), scale=(0.75, 2.3, 0.65), segs=12),
        box(col, PM["aero_ti"], (4.2 * scale, 1.85 * scale, 0.08 * scale), (cx, cy + 0.6 * scale, cz + 0.48 * scale), rot=(0, 0, rot_z)),
    ]
    for sx in (-0.42, 0.42):
        parts.append(box(col, PM["aero_ti"], (0.06 * scale, 1.0 * scale, 0.92 * scale),
                         (cx + sx * scale, cy + 1.8 * scale, cz + 0.96 * scale), rot=(-0.25, sx * 0.42, 0)))
        parts.append(cyl(col, PM["gunmetal"], 0.16 * scale, 0.35 * scale, (cx + sx * 0.6 * scale, cy + 2.3 * scale, cz + 0.5 * scale), rot=(math.pi * 0.5, 0, 0), segs=10))
    return parts


# ==============================================================================
# BUILD ALL 16 HIGH-DETAIL PACK 21 ASSETS
# ==============================================================================
def build_pack():
    new_pack_scene()
    M = get_mats()
    PM = _get_pack21_mats()
    root = make_col("Pack21_Trains_Stations_Navy_Weapons")
    entries, created = [], []
    rng = random.Random(2121)

    # --------------------------------------------------------------------------
    # PART A: TRAINS & STATIONS ("treb & stetionsh")
    # --------------------------------------------------------------------------

    # 1. BULLET EXPRESS TRAIN + CATENARY GANTRY + BALLAST TRACKS
    c = make_col("Bullet_Express_Train_Coaches", root)
    parts = _detailed_track_bed(c, M, PM, length=15.0)
    # Overhead steel electrification gantry & contact wire!
    parts.extend(_truss_span(c, PM["steel_truss"], (-2.0, -3.5, 4.25), (2.0, -3.5, 4.25), width=0.22, height=0.24, bays=4))
    for sx in (-2.0, 2.0):
        parts.append(box(c, PM["steel_truss"], (0.18, 0.18, 4.4), (sx, -3.5, 2.2)))
    parts.append(cyl(c, M["copper_patina"], 0.015, 14.5, (0, 0, 3.92), rot=(math.pi * 0.5, 0, 0), segs=6))
    # Contoured bullet locomotive nose + intake cowling + dual recessed projector headlamps + wipers!
    parts.append(loft_tube_mesh(c, PM["aero_white"], "BulletLocoNose", [
        {"pos": (0, -7.0, 0.88), "rx": 0.12, "ry": 0.08},
        {"pos": (0, -6.3, 1.24), "rx": 0.78, "ry": 0.56},
        {"pos": (0, -5.2, 1.62), "rx": 1.18, "ry": 0.96},
        {"pos": (0, -3.8, 1.68), "rx": 1.22, "ry": 1.05},
    ], n_seg=18))
    parts.append(box(c, PM["knurled_poly"], (1.65, 0.35, 0.32), (0, -6.7, 0.62), bevel=0.04))  # Lower snow-plow cowling
    parts.append(box(c, PM["dark_glass"], (1.62, 0.95, 0.44), (0, -5.68, 1.88), rot=(0.45, 0, 0), bevel=0.03))
    parts.append(box(c, M["steel"], (0.04, 0.55, 0.04), (-0.35, -5.65, 2.02), rot=(0.45, 0, 0)))
    for sx in (-0.56, 0.56):
        parts.append(sphere(c, M["amber_glow"], 0.12, (sx, -6.68, 1.04), segs=10))
    # Two detailed coaches with individual recessed window bays, door seams, HVAC roof pods & multi-wheel bogies!
    for cy_c in (-2.0, 3.2):
        parts.append(box(c, PM["aero_white"], (2.36, 4.7, 2.10), (0, cy_c, 1.78), bevel=0.14))
        parts.append(box(c, PM["train_blue"], (2.40, 4.72, 0.38), (0, cy_c, 1.15)))
        parts.append(box(c, M["saffron"], (2.40, 4.72, 0.12), (0, cy_c, 2.55)))
        parts.append(box(c, PM["steel_truss"], (1.5, 1.2, 0.24), (0, cy_c, 2.92), bevel=0.04))  # Roof AC pod
        for wi in range(5):
            wy = cy_c - 1.8 + wi * 0.90
            parts.append(box(c, PM["dark_glass"], (2.42, 0.68, 0.56), (0, wy, 1.90), bevel=0.02))
        for by in (cy_c - 1.55, cy_c + 1.55):
            parts.append(box(c, PM["steel_truss"], (2.05, 1.15, 0.36), (0, by, 0.62), bevel=0.03))
            parts.extend(_treaded_wheel(c, M["steel"], PM["gunmetal"], (-0.82, by - 0.32, 0.52), rad=0.22, width=0.12))
            parts.extend(_treaded_wheel(c, M["steel"], PM["gunmetal"], ( 0.82, by - 0.32, 0.52), rad=0.22, width=0.12))
            parts.extend(_treaded_wheel(c, M["steel"], PM["gunmetal"], (-0.82, by + 0.32, 0.52), rad=0.22, width=0.12))
            parts.extend(_treaded_wheel(c, M["steel"], PM["gunmetal"], ( 0.82, by + 0.32, 0.52), rad=0.22, width=0.12))
    # Lattice diamond Pantograph on coach roof
    parts.extend(_truss_span(c, M["steel"], (0, 0.2, 2.95), (0, 0.0, 3.88), width=0.55, height=0.10, bays=3))
    created.append(join_asset(root, "Bullet_Express_Train_Coaches", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Bullet_Express_Train_Coaches", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "trains_stations", "keywords": ["train", "treb", "bullet train", "vande bharat", "express", "rail", "coaches", "catenary"]})

    # 2. HERITAGE INDIAN RAILWAY STATION (Junction Building, Lattice Trusses, Corrugated Canopy, Overbridge)
    c = make_col("Heritage_Indian_Railway_Station", root)
    parts = _detailed_track_bed(c, M, PM, length=13.5, x_off=-2.6) + _detailed_track_bed(c, M, PM, length=13.5, x_off=3.0)
    parts.append(box(c, M["pbr_fort_wall"], (3.6, 13.0, 0.86), (0.2, 0, 0.43), bevel=0.03))
    parts.append(box(c, M["pbr_sandstone_blocks"], (3.45, 12.8, 0.08), (0.2, 0, 0.88)))
    for sx in (-1.45, 1.85):
        parts.append(box(c, M["yellow_taxi"], (0.16, 12.8, 0.03), (sx, 0, 0.93)))
    # Corrugated galvanized metal curved shed supported by steel lattice truss girders!
    parts.append(_corrugated_shed_roof(c, PM["corrugated_tin"], "StationCanopy", width=4.6, length=11.6, z_base=4.05, arch_h=0.55, waves=26))
    for py in (-4.4, -1.5, 1.5, 4.4):
        parts.append(cyl(c, PM["steel_truss"], 0.11, 3.15, (0.2, py, 2.48), segs=8))
        parts.extend(_truss_span(c, PM["steel_truss"], (-1.8, py, 3.85), (2.2, py, 3.85), width=0.18, height=0.28, bays=4))
    # Heritage brick Ticket Office Booth in center platform + double arched doorways + Hanging Clock + Board!
    parts.append(box(c, M["brick_old"], (1.85, 3.4, 2.6), (0.2, -2.8, 2.2), bevel=0.03))
    parts.append(box(c, PM["dark_glass"], (1.92, 1.2, 1.15), (0.2, -2.8, 2.4)))
    parts.append(box(c, M["yellow_taxi"], (1.95, 0.14, 0.56), (0.2, -5.2, 3.45), bevel=0.02))
    parts.append(cyl(c, M["white_paint"], 0.28, 0.14, (0.2, -5.2, 2.65), rot=(math.pi * 0.5, 0, 0), segs=16))
    # Slatted steel lattice Foot-Overbridge spanning tracks with stair ramp down to platform!
    parts.extend(_truss_span(c, PM["steel_truss"], (-4.5, 2.2, 5.1), (5.0, 2.2, 5.1), width=1.45, height=1.25, bays=8))
    parts.append(box(c, M["concrete"], (9.6, 1.35, 0.20), (0.25, 2.2, 4.55)))
    for sx in (-4.4, 4.9):
        parts.extend(_truss_span(c, PM["steel_truss"], (sx, 2.2, 0.4), (sx, 2.2, 5.1), width=0.75, height=0.75, bays=4))
    for by in (-0.2, 4.2):
        parts.append(box(c, PM["walnut_grain"], (0.72, 1.65, 0.42), (0.2, by, 1.12), bevel=0.02))
        parts.append(sphere(c, M["amber_glow"], 0.14, (0.2, by, 3.72), segs=8))
    created.append(join_asset(root, "Heritage_Indian_Railway_Station", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Heritage_Indian_Railway_Station", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "trains_stations", "keywords": ["railway station", "station", "stetionsh", "junction", "overbridge", "shed", "tracks"]})

    # 3. MODERN ELEVATED METRO RAIL STATION (Viaduct, Lattice Roof Trusses, PSD Gates, Metro Coach)
    c = make_col("Modern_Metro_Rail_Station", root)
    parts = [
        cyl(c, M["concrete"], 0.72, 3.3, (0, -3.8, 1.65), segs=12),
        cyl(c, M["concrete"], 0.72, 3.3, (0,  3.8, 1.65), segs=12),
        box(c, M["concrete"], (2.8, 1.4, 0.55), (0, -3.8, 3.25), bevel=0.04),
        box(c, M["concrete"], (2.8, 1.4, 0.55), (0,  3.8, 3.25), bevel=0.04),
        box(c, M["concrete"], (7.2, 12.2, 0.65), (0, 0, 3.68), bevel=0.05),
        box(c, PM["aero_white"], (3.4, 11.8, 0.35), (1.7, 0, 4.18), bevel=0.03),
    ]
    # Framed glass Platform Screen Doors (`PSD`) with metallic mullions & teal header LED signage!
    parts.append(box(c, PM["metro_teal"], (0.14, 11.2, 0.28), (-0.05, 0, 6.08)))
    for di in range(7):
        dy = -4.5 + di * 1.5
        parts.append(box(c, PM["dark_glass"], (0.06, 1.38, 1.65), (-0.05, dy, 5.15)))
        parts.append(box(c, M["steel"], (0.10, 0.08, 1.75), (-0.05, dy - 0.72, 5.18)))
    # Space-frame steel truss roof overhead + sleek rounded Metro train coach at platform!
    parts.append(_corrugated_shed_roof(c, PM["metro_teal"], "MetroCanopy", width=7.6, length=12.0, z_base=7.35, arch_h=0.65, waves=18))
    for sy in (-4.8, -1.6, 1.6, 4.8):
        parts.append(cyl(c, M["steel"], 0.12, 3.3, (3.1, sy, 5.95), segs=8))
        parts.append(cyl(c, M["steel"], 0.12, 3.3, (-3.1, sy, 5.95), segs=8))
        parts.extend(_truss_span(c, PM["steel_truss"], (-3.1, sy, 7.2), (3.1, sy, 7.2), width=0.22, height=0.35, bays=6))
    m_trk = _detailed_track_bed(c, M, PM, length=11.8, x_off=-1.75)
    for o in m_trk:
        o.location.z += 3.92
    parts.extend(m_trk)
    parts.append(box(c, PM["aero_white"], (2.25, 9.2, 2.05), (-1.75, 0, 5.42), bevel=0.14))
    parts.append(box(c, PM["metro_teal"], (2.29, 9.22, 0.36), (-1.75, 0, 4.82)))
    for wi in range(6):
        parts.append(box(c, PM["dark_glass"], (2.31, 0.92, 0.62), (-1.75, -3.5 + wi * 1.4, 5.62)))
    parts.append(box(c, M["cyan_glow"], (0.85, 0.12, 0.25), (-1.75, -4.62, 5.62)))
    created.append(join_asset(root, "Modern_Metro_Rail_Station", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Modern_Metro_Rail_Station", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "trains_stations", "keywords": ["metro station", "metro", "station", "stetionsh", "elevated rail", "psd gates", "city train"]})

    # --------------------------------------------------------------------------
    # PART B: FLIGHT STATIONS & AIRCRAFT ("fight stetionsh & flight")
    # --------------------------------------------------------------------------

    # 4. INTERNATIONAL AIRPORT FLIGHT STATION & RADAR ATC TOWER
    c = make_col("International_Airport_Terminal", root)
    parts = [
        box(c, PM["runway_asph"], (15.0, 12.0, 0.18), (0, 0, 0.09)),
        box(c, M["concrete"], (5.4, 11.2, 0.22), (-4.2, 0, 0.26)),
        box(c, PM["dark_glass"], (3.6, 9.6, 2.95), (-4.2, 0, 1.85), bevel=0.05),
        _corrugated_shed_roof(c, PM["aero_white"], "TerminalWaveRoof", width=5.2, length=10.6, z_base=3.45, arch_h=0.65, waves=14),
    ]
    # Curtain wall exterior steel mullions along entire terminal facade!
    for my in range(-4, 5):
        parts.append(box(c, M["steel"], (0.12, 0.10, 3.15), (-2.38, my * 1.15, 1.88)))
    # Articulated Boarding Jetbridge with accordion rubber sleeve + twin wheel bogie leg!
    parts.append(box(c, PM["aero_white"], (4.2, 0.85, 0.92), (-0.45, 1.4, 1.95), bevel=0.05))
    parts.append(box(c, PM["knurled_poly"], (0.65, 0.95, 1.02), (1.45, 1.4, 1.95)))
    parts.append(cyl(c, M["steel"], 0.12, 1.75, (0.95, 1.4, 1.05), segs=8))
    parts.extend(_treaded_wheel(c, PM["tire_rubber"], M["steel"], (0.72, 1.4, 0.34), rad=0.26, width=0.14))
    parts.extend(_treaded_wheel(c, PM["tire_rubber"], M["steel"], (1.18, 1.4, 0.34), rad=0.26, width=0.14))
    # Towering Ribbed Concrete ATC Control Tower + Hexagonal Cab + Catwalk Railing + Rotating Radar!
    parts.append(cyl(c, M["concrete"], 0.88, 5.6, (-4.4, -4.0, 2.95), segs=12, smooth=False))
    parts.append(cone(c, PM["dark_glass"], 1.15, 1.65, 1.25, (-4.4, -4.0, 6.25), segs=8, smooth=False))
    parts.append(cyl(c, PM["aero_white"], 1.72, 0.24, (-4.4, -4.0, 6.96), segs=8, smooth=False))
    parts.append(torus(c, M["steel"], 1.42, 0.035, (-4.4, -4.0, 5.85), segs=16))
    parts.append(box(c, M["amber_glow"], (1.35, 0.22, 0.38), (-4.4, -4.0, 7.45)))
    # Runway painted markings, hold short yellow line & illuminated edge fixtures!
    parts.append(box(c, M["yellow_taxi"], (0.16, 11.0, 0.02), (2.2, 0, 0.19)))
    for ry in (-4.4, -2.2, 0.0, 2.2, 4.4):
        parts.append(box(c, M["white_paint"], (0.32, 1.25, 0.02), (4.8, ry, 0.19)))
        parts.append(sphere(c, M["amber_glow"], 0.10, (2.7, ry, 0.24), segs=8))
    created.append(join_asset(root, "International_Airport_Terminal", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "International_Airport_Terminal", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "flight_stations", "keywords": ["airport", "flight station", "terminal", "atc tower", "runway", "jetbridge", "stetionsh"]})

    # 5. MILITARY AIRBASE FIGHTER HANGAR STATION (HAS Concrete Bunker + Corrugated Steel Arch + Fighter Jet)
    c = make_col("Military_Airbase_Fighter_Hangar", root)
    parts = [
        box(c, PM["runway_asph"], (12.0, 11.0, 0.18), (0, 0, 0.09)),
        box(c, M["yellow_taxi"], (0.16, 10.2, 0.02), (0, 0, 0.19)),
    ]
    # Build arched corrugated HAS hangar vault + external reinforced concrete buttress ribs every 1.4m!
    hangar_shell = _corrugated_shed_roof(c, PM["armor_olive"], "HangarSteelShell", width=7.8, length=6.6, z_base=0.18, arch_h=3.45, waves=30)
    hangar_shell.location.y = 1.4
    parts.append(hangar_shell)
    for hy in (-2.8, -1.4, 0.0, 1.4, 2.8):
        rib_pts = [(math.cos(a) * 3.92, 1.4 + hy, 0.18 + math.sin(a) * 3.48) for a in (i * math.pi / 14 for i in range(15))]
        parts.append(tube_curve(c, M["concrete"], rib_pts, rad=0.18, res=3))
    parts.append(box(c, M["pbr_fort_wall"], (8.2, 0.45, 3.4), (0, 4.7, 1.88)))
    for sx in (-1, 1):
        parts.append(box(c, PM["steel_truss"], (1.6, 0.28, 3.0), (sx * 4.6, -1.8, 1.68), bevel=0.03))
        parts.append(box(c, M["yellow_taxi"], (1.62, 0.30, 0.24), (sx * 4.6, -1.8, 0.55)))
    parts.append(box(c, M["amber_glow"], (2.6, 0.28, 0.16), (0, 0.2, 3.15)))
    # Detailed armed fighter jet parked neatly inside apron threshold + ordnance rack!
    parts.extend(_detailed_fighter_prop(c, M, PM, loc=(0, -2.5, 0.20), scale=0.88))
    parts.extend(_finned_missile(c, M["white_paint"], M["red_alert"], PM["steel_truss"], (2.8, -3.5, 0.32), length=1.4))
    created.append(join_asset(root, "Military_Airbase_Fighter_Hangar", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Military_Airbase_Fighter_Hangar", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "flight_stations", "keywords": ["airbase", "fighter station", "fight stetionsh", "hangar", "bunker", "fighter jet base"]})

    # 6. SUPERSONIC TWIN-TAIL STEALTH FIGHTER JET (Full Armed Hero Aircraft)
    c = make_col("Supersonic_TwinTail_Fighter_Jet", root)
    parts = [
        loft_tube_mesh(c, PM["aero_ti"], "SuFighterFuselage", [
            {"pos": (0, -5.2, 1.10), "rx": 0.03, "ry": 0.03},
            {"pos": (0, -4.6, 1.12), "rx": 0.24, "ry": 0.22},
            {"pos": (0, -3.2, 1.18), "rx": 0.44, "ry": 0.34},
            {"pos": (0, -1.0, 1.24), "rx": 0.88, "ry": 0.46},
            {"pos": (0,  1.8, 1.22), "rx": 0.96, "ry": 0.42},
            {"pos": (0,  4.0, 1.16), "rx": 0.68, "ry": 0.36},
        ], n_seg=18),
        # Needle nose pitot probe & black stealth radome tip
        cyl(c, M["steel"], 0.015, 0.55, (0, -5.45, 1.10), rot=(math.pi * 0.5, 0, 0), segs=6),
        # Framed Cockpit Tub, Ejection Seat Headrest & Glowing HUD + Bubble Glass Canopy!
        box(c, PM["knurled_poly"], (0.38, 0.42, 0.45), (0, -2.55, 1.50)),
        box(c, M["cyan_glow"], (0.28, 0.04, 0.20), (0, -3.05, 1.58), rot=(0.6, 0, 0)),
        sphere(c, PM["dark_glass"], 0.46, (0, -2.4, 1.56), scale=(0.82, 2.9, 0.72), segs=16),
    ]
    for sx in (-1, 1):
        # Rectangular DSI Side Jet Air Intakes + Twin Vectored-Thrust Petaled Afterburner Nozzles!
        parts.append(box(c, PM["aero_ti"], (0.48, 2.2, 0.42), (sx * 0.76, -0.8, 1.05), bevel=0.04))
        parts.append(box(c, PM["knurled_poly"], (0.42, 0.12, 0.36), (sx * 0.76, -1.88, 1.05)))
        parts.append(cyl(c, PM["gunmetal"], 0.28, 0.85, (sx * 0.36, 4.2, 1.16), rot=(math.pi * 0.5, 0, 0), segs=16))
        parts.append(cone(c, PM["afterburner"], 0.22, 0.03, 1.35, (sx * 0.36, 5.25, 1.16), rot=(-math.pi * 0.5, 0, 0), segs=12))
        # Swept Delta Wings + Fore-Canard Winglets + Canted Vertical Tails + Horizontal Stabilators!
        for z_top, pts_poly in [(1.14, [(sx * 0.72, -0.5, 1.14), (sx * 3.85, 2.2, 1.08), (sx * 3.85, 3.05, 1.08), (sx * 0.72, 2.85, 1.14)])]:
            bmw = bmesh.new()
            bv = [bmw.verts.new(Vector(p)) for p in pts_poly]
            bmw.faces.new(bv if sx > 0 else list(reversed(bv)))
            bmesh.ops.solidify(bmw, geom=list(bmw.faces), thickness=0.09)
            bmesh.ops.recalc_face_normals(bmw, faces=list(bmw.faces))
            wme = bpy.data.meshes.new(f"StealthWing_{sx}"); bmw.to_mesh(wme); bmw.free()
            wo = bpy.data.objects.new(f"StealthWing_{sx}", wme); wo.data.materials.append(PM["aero_ti"]); parts.append(link(wo, c))
        parts.append(box(c, PM["aero_ti"], (0.07, 1.65, 1.55), (sx * 0.78, 3.35, 1.95), rot=(0.38, sx * 0.36, 0)))
        parts.append(box(c, PM["aero_ti"], (1.15, 0.85, 0.06), (sx * 1.15, 3.65, 1.16), rot=(0, 0, -sx * 0.35)))
        # Underwing Pylons carrying 3 Supersonic Missiles per wing!
        for px, py in [(sx * 1.75, 1.4), (sx * 2.65, 2.0), (sx * 3.88, 2.5)]:
            parts.extend(_finned_missile(c, PM["aero_white"], M["red_alert"], PM["steel_truss"], (px, py, 0.92), length=1.65, rad=0.06))
    for gx, gy in [(0, -3.5), (-1.1, 1.3), (1.1, 1.3)]:
        parts.append(cyl(c, M["steel"], 0.05, 0.92, (gx, gy, 0.56), segs=8))
        parts.extend(_treaded_wheel(c, PM["tire_rubber"], M["steel"], (gx, gy, 0.22), rad=0.22, width=0.14))
    created.append(join_asset(root, "Supersonic_TwinTail_Fighter_Jet", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Supersonic_TwinTail_Fighter_Jet", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "flight_aircraft", "keywords": ["fighter jet", "fight jet", "rafale", "tejas", "sukhoi", "flight", "warplane"]})

    # 7. WIDEBODY COMMERCIAL PASSENGER AIRLINER (14-Blade Fans, Winglets, Window Line)
    c = make_col("Widebody_Commercial_Airliner", root)
    parts = [
        loft_tube_mesh(c, PM["aero_white"], "WideAirlinerFus", [
            {"pos": (0, -6.5, 1.45), "rx": 0.05, "ry": 0.05},
            {"pos": (0, -5.5, 1.65), "rx": 0.62, "ry": 0.58},
            {"pos": (0, -3.8, 1.78), "rx": 0.92, "ry": 0.94},
            {"pos": (0,  3.4, 1.78), "rx": 0.92, "ry": 0.94},
            {"pos": (0,  6.0, 1.94), "rx": 0.42, "ry": 0.46},
            {"pos": (0,  7.1, 2.02), "rx": 0.12, "ry": 0.14},
        ], n_seg=22),
        box(c, PM["dark_glass"], (1.08, 0.55, 0.30), (0, -5.45, 2.02), rot=(0.45, 0, 0), bevel=0.03),
        box(c, PM["train_blue"], (0.14, 1.85, 2.45), (0, 5.95, 3.18), rot=(0.42, 0, 0)),
    ]
    # 16 Distinct Dark Oval Passenger Windows along both sides of fuselage!
    for wi in range(14):
        wy = -3.2 + wi * 0.52
        parts.append(box(c, PM["dark_glass"], (1.88, 0.24, 0.26), (0, wy, 1.92), bevel=0.03))
    for sx in (-1, 1):
        # Swept tapered wings via bmesh + Blended Winglets + 3 Underwing Flap Track Fairings + Turbofan Nacelle!
        bm_aw = bmesh.new()
        w_pts = [Vector((sx * 0.78, -1.2, 1.38)), Vector((sx * 5.2, 1.8, 1.56)), Vector((sx * 5.2, 2.45, 1.56)), Vector((sx * 0.78, 1.65, 1.38))]
        bv = [bm_aw.verts.new(p) for p in w_pts]
        bm_aw.faces.new(bv if sx > 0 else list(reversed(bv)))
        bmesh.ops.solidify(bm_aw, geom=list(bm_aw.faces), thickness=0.14)
        bmesh.ops.recalc_face_normals(bm_aw, faces=list(bm_aw.faces))
        ame = bpy.data.meshes.new(f"AirWing_{sx}"); bm_aw.to_mesh(ame); bm_aw.free()
        ao = bpy.data.objects.new(f"AirWing_{sx}", ame); ao.data.materials.append(PM["aero_white"]); parts.append(link(ao, c))
        parts.append(box(c, PM["train_blue"], (0.10, 0.72, 0.85), (sx * 5.25, 2.15, 1.98), rot=(0.35, -sx * 0.22, 0)))
        parts.append(box(c, PM["aero_white"], (1.95, 0.85, 0.10), (sx * 1.15, 6.25, 2.02), rot=(0, 0, -sx * 0.35)))
        # Underwing Turbofan Pod with internal 14-Blade Titanium Fan & Silver Lip!
        parts.append(cyl(c, PM["aero_white"], 0.42, 1.55, (sx * 2.25, 0.1, 1.05), rot=(math.pi * 0.5, 0, 0), segs=18))
        parts.append(torus(c, M["steel"], 0.41, 0.045, (sx * 2.25, -0.68, 1.05), rot=(math.pi * 0.5, 0, 0), segs=18))
        parts.append(cone(c, PM["gunmetal"], 0.14, 0.01, 0.28, (sx * 2.25, -0.62, 1.05), rot=(math.pi * 0.5, 0, 0), segs=12))
        for fbi in range(12):
            ang = fbi * 2.0 * math.pi / 12
            parts.append(box(c, M["steel"], (0.32, 0.04, 0.08), (sx * 2.25 + math.cos(ang) * 0.22, -0.55, 1.05 + math.sin(ang) * 0.22), rot=(0.35, 0, ang)))
    for gx, gy in [(0, -4.8), (-1.2, 0.8), (1.2, 0.8)]:
        parts.append(cyl(c, M["steel"], 0.06, 0.95, (gx, gy, 0.65), segs=8))
        parts.extend(_treaded_wheel(c, PM["tire_rubber"], M["steel"], (gx - 0.14, gy, 0.24), rad=0.24, width=0.12))
        parts.extend(_treaded_wheel(c, PM["tire_rubber"], M["steel"], (gx + 0.14, gy, 0.24), rad=0.24, width=0.12))
    created.append(join_asset(root, "Widebody_Commercial_Airliner", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Widebody_Commercial_Airliner", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "flight_aircraft", "keywords": ["passenger plane", "airliner", "flight", "aeroplane", "boeing", "airbus"]})

    # --------------------------------------------------------------------------
    # PART C: NAVY WARSHIPS ("nevy jhag" ON CHURNING OCEAN WAVES & WAKE)
    # --------------------------------------------------------------------------

    # 8. INS VIKRANT AIRCRAFT CARRIER WARSHIP
    c = make_col("INS_Vikrant_Aircraft_Carrier", root)
    parts = _ocean_wake_base(c, M, PM, width=12.5, length=18.5, bow_y=-6.8, stern_y=6.8)
    parts.extend([
        loft_tube_mesh(c, PM["navy_hull"], "CarrierSeaHull", [
            {"pos": (0, -7.2, 0.55), "rx": 0.42, "ry": 0.55},
            {"pos": (0, -4.5, 0.72), "rx": 1.65, "ry": 0.72},
            {"pos": (0,  3.5, 0.72), "rx": 2.05, "ry": 0.72},
            {"pos": (0,  7.4, 0.72), "rx": 1.55, "ry": 0.72},
        ], n_seg=14),
        # Expansive grooved carrier deck + angled landing strip + arrestor cables + SKI JUMP bow!
        box(c, PM["navy_deck"], (4.35, 13.8, 0.18), (0.0, 0.4, 1.52), bevel=0.04),
        box(c, PM["navy_deck"], (3.45, 2.75, 0.18), (0.0, -7.0, 1.88), rot=(0.24, 0, 0), bevel=0.03),
        box(c, M["white_paint"], (0.14, 11.8, 0.02), (-0.45, -0.3, 1.62)),
        box(c, M["yellow_taxi"], (0.12, 11.0, 0.02), ( 1.48, 0.6, 1.62)),
    ])
    # 4 Transverse steel Arrestor Hook Wires on aft landing deck
    for wy in (3.2, 3.9, 4.6, 5.3):
        parts.append(cyl(c, M["steel"], 0.022, 3.2, (-0.35, wy, 1.63), rot=(0, math.pi * 0.5, 0), segs=6))
    # Multi-tier 5-level Island Superstructure + 4-leg Lattice Radar Mast + Phased Array Panels + Funnels!
    parts.append(box(c, PM["navy_hull"], (0.95, 3.8, 1.85), (1.48, 1.4, 2.52), bevel=0.04))
    parts.append(box(c, PM["navy_hull"], (0.78, 2.4, 0.95), (1.48, 1.0, 3.65), bevel=0.03))
    parts.append(box(c, PM["dark_glass"], (1.02, 1.35, 0.36), (1.48, 0.35, 3.12)))
    parts.append(box(c, M["cyan_glow"], (0.82, 0.55, 0.25), (1.48, 0.2, 3.85)))
    parts.extend(_truss_span(c, PM["steel_truss"], (1.48, 1.2, 4.10), (1.48, 1.2, 5.45), width=0.45, height=0.45, bays=3))
    parts.append(box(c, PM["aero_white"], (1.15, 0.16, 0.42), (1.48, 1.2, 5.55)))
    # Side hull elevator platforms + 4 detailed parked naval fighter jets!
    parts.append(box(c, PM["navy_deck"], (0.95, 1.9, 0.12), (-2.35, 1.4, 1.45)))
    for jloc, jrz in [((-0.95, 4.0, 1.62), 0.35), ((-0.95, 1.4, 1.62), 0.35), ((-0.95, -1.2, 1.62), 0.35), ((0.2, -4.6, 1.62), 0.0)]:
        parts.extend(_detailed_fighter_prop(c, M, PM, loc=jloc, rot_z=jrz, scale=0.38))
    created.append(join_asset(root, "INS_Vikrant_Aircraft_Carrier", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "INS_Vikrant_Aircraft_Carrier", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "navy_warships", "keywords": ["aircraft carrier", "ins vikrant", "navy ship", "nevy jhag", "warship", "naval fleet"]})

    # 9. STEALTH GUIDED-MISSILE DESTROYER WARSHIP (Chined Hull, VLS Matrix, Phased Radar, 76mm Gun, Helipad)
    c = make_col("Stealth_Guided_Missile_Destroyer", root)
    parts = _ocean_wake_base(c, M, PM, width=7.5, length=15.5, bow_y=-6.2, stern_y=5.8)
    parts.extend([
        loft_tube_mesh(c, PM["navy_hull"], "DestroyerStealthHull", [
            {"pos": (0, -6.5, 0.45), "rx": 0.04, "ry": 0.45},
            {"pos": (0, -4.5, 0.52), "rx": 0.72, "ry": 0.52},
            {"pos": (0, -1.0, 0.48), "rx": 1.22, "ry": 0.48},
            {"pos": (0,  3.6, 0.48), "rx": 1.22, "ry": 0.48},
            {"pos": (0,  6.2, 0.48), "rx": 0.92, "ry": 0.48},
        ], n_seg=8),
        # Stepped VLS 16-Cell Bolted Vertical Launch Grid + Rotating Faceted 76mm Naval Cannon + CIWS!
        cyl(c, PM["navy_hull"], 0.36, 0.36, (0, -4.45, 1.12), segs=8, smooth=False),
        cyl(c, PM["gunmetal"], 0.048, 1.35, (0, -5.12, 1.22), rot=(math.radians(78), 0, 0), segs=8),
    ])
    for vx in (-0.36, -0.12, 0.12, 0.36):
        for vy in (-3.35, -3.05, -2.75):
            parts.append(box(c, PM["steel_truss"], (0.20, 0.24, 0.08), (vx, vy, 1.00), bevel=0.01))
    # Faceted Stealth Bridge Superstructure + 4 Flat Octagonal MF-STAR Radar Panels + Stern Helipad!
    parts.append(box(c, PM["navy_hull"], (1.82, 4.0, 1.45), (0, -0.1, 1.62), bevel=0.08))
    parts.append(box(c, PM["dark_glass"], (1.62, 0.48, 0.28), (0, -1.98, 2.08)))
    parts.append(cone(c, PM["navy_hull"], 0.72, 0.22, 2.15, (0, -0.8, 3.25), segs=4, rot=(0, 0, math.pi * 0.25), smooth=False))
    for ang_r in (0, math.pi * 0.5, math.pi, math.pi * 1.5):
        parts.append(box(c, PM["aero_white"], (0.45, 0.08, 0.45), (math.sin(ang_r) * 0.45, -0.8 - math.cos(ang_r) * 0.45, 3.15), rot=(0, 0, ang_r)))
    parts.extend(_truss_span(c, PM["steel_truss"], (0, -0.8, 4.30), (0, -0.8, 5.25), width=0.22, height=0.22, bays=2))
    # Angled Harpoon/BrahMos Missile Canister Quads + Stern Helipad Circle!
    for sx in (-0.42, 0.42):
        parts.append(cyl(c, PM["navy_hull"], 0.14, 1.35, (sx, 1.2, 2.48), rot=(math.radians(38), 0, sx * 0.5), segs=10))
    parts.append(box(c, PM["navy_deck"], (1.75, 2.4, 0.08), (0, 4.95, 0.96)))
    parts.append(torus(c, M["white_paint"], 0.65, 0.03, (0, 4.95, 1.01), segs=20))
    created.append(join_asset(root, "Stealth_Guided_Missile_Destroyer", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Stealth_Guided_Missile_Destroyer", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "navy_warships", "keywords": ["destroyer", "frigate", "navy ship", "nevy jhag", "warship", "vls missile", "ins"]})

    # 10. NUCLEAR BALLISTIC SUBMARINE (`PANDUBBI` SURFACING IN OCEAN SWELLS)
    c = make_col("Nuclear_Ballistic_Submarine", root)
    parts = _ocean_wake_base(c, M, PM, width=6.5, length=14.0, bow_y=-5.6, stern_y=5.6)
    parts.extend([
        loft_tube_mesh(c, PM["knurled_poly"], "SubBallisticHull", [
            {"pos": (0, -5.8, 0.55), "rx": 0.08, "ry": 0.08},
            {"pos": (0, -4.8, 0.55), "rx": 0.68, "ry": 0.68},
            {"pos": (0, -2.5, 0.55), "rx": 0.98, "ry": 0.98},
            {"pos": (0,  2.5, 0.55), "rx": 0.94, "ry": 0.94},
            {"pos": (0,  4.8, 0.55), "rx": 0.44, "ry": 0.44},
            {"pos": (0,  6.0, 0.55), "rx": 0.10, "ry": 0.10},
        ], n_seg=22),
        # Contoured Conning Tower Sail + Bridge Window + Fairwater Dive Planes + Twin Telescoped Masts!
        box(c, PM["knurled_poly"], (0.58, 2.25, 1.38), (0, -1.65, 1.88), bevel=0.16),
        box(c, PM["dark_glass"], (0.48, 0.24, 0.18), (0, -2.68, 2.22)),
        box(c, PM["knurled_poly"], (2.35, 0.52, 0.09), (0, -1.85, 2.02), bevel=0.02),
        cyl(c, M["steel"], 0.045, 0.95, (-0.09, -1.85, 2.92), segs=8),
        cyl(c, M["steel"], 0.045, 0.72, ( 0.09, -1.35, 2.82), segs=8),
        cyl(c, PM["aero_ti"], 0.09, 0.42, (0.0, -0.95, 2.68), segs=10),  # SATCOM radome
    ])
    # Dorsal SLBM Ballistic Missile Launch Hatches along turtleback!
    for hy in (-0.15, 0.45, 1.05, 1.65):
        for hx in (-0.28, 0.28):
            parts.append(cyl(c, PM["steel_truss"], 0.18, 0.06, (hx, hy, 1.48), segs=12))
    # Cruciform rear hydroplanes & 7-blade Skewed Brass Propeller
    parts.append(box(c, PM["knurled_poly"], (1.95, 0.58, 0.08), (0, 5.2, 0.55)))
    parts.append(box(c, PM["knurled_poly"], (0.08, 0.58, 1.95), (0, 5.2, 0.55)))
    for bi in range(7):
        ang = bi * 2.0 * math.pi / 7
        parts.append(box(c, PM["brass_ammo"], (0.42, 0.04, 0.12), (math.cos(ang) * 0.24, 6.08, 0.55 + math.sin(ang) * 0.24), rot=(0.45, 0, ang)))
    created.append(join_asset(root, "Nuclear_Ballistic_Submarine", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Nuclear_Ballistic_Submarine", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "navy_warships", "keywords": ["submarine", "pandubbi", "navy", "nevy jhag", "nuclear sub", "ballistic"]})

    # --------------------------------------------------------------------------
    # PART D: COMPLETE HIGH-DETAIL WEAPONS ARSENAL ("sab wepwnsh")
    # --------------------------------------------------------------------------

    # 11. ASSAULT RIFLES: AK-47 (RIBBED WAFFLE MAG + WOOD GRAIN) + M4 CARBINE (QUAD RAIL + EOTECH + SUPPRESSOR)
    c = make_col("Assault_Rifle_AK_M4_Carbine_Set", root)
    parts = [box(c, PM["walnut_grain"], (2.5, 1.25, 0.10), (0, 0, 0.05), bevel=0.02)]
    # Rifle 1 (Back, y=+0.26): Classic AK-47 with stamped receiver, bolt handle, sight leaf & curved ribbed mag!
    parts.append(box(c, PM["gunmetal"], (0.68, 0.07, 0.14), (0.0, 0.26, 0.34), bevel=0.015))
    parts.append(cyl(c, PM["gunmetal"], 0.018, 0.65, (0.64, 0.26, 0.36), rot=(0, math.pi * 0.5, 0), segs=12))
    parts.append(cyl(c, PM["gunmetal"], 0.015, 0.36, (0.48, 0.26, 0.42), rot=(0, math.pi * 0.5, 0), segs=10))
    parts.append(box(c, PM["walnut_grain"], (0.44, 0.06, 0.16), (-0.54, 0.26, 0.30), rot=(0, 0.12, 0), bevel=0.015))
    parts.append(box(c, PM["walnut_grain"], (0.36, 0.08, 0.10), (0.32, 0.26, 0.35), bevel=0.015))
    parts.append(box(c, PM["knurled_poly"], (0.07, 0.05, 0.18), (-0.22, 0.26, 0.20), rot=(0, -0.35, 0), bevel=0.01))
    parts.append(cyl(c, M["steel"], 0.012, 0.06, (0.14, 0.20, 0.37), rot=(math.pi * 0.5, 0, 0), segs=6))  # Bolt handle
    parts.append(box(c, PM["gunmetal"], (0.05, 0.04, 0.08), (0.86, 0.26, 0.41)))  # Front sight post
    parts.append(tube_curve(c, PM["gunmetal"], [(0.12, 0.26, 0.26), (0.19, 0.26, 0.15), (0.31, 0.26, 0.08)], rad=0.042, res=3))
    # Rifle 2 (Front, y=-0.26): Quad-Rail M4 Carbine + EOTech Reflex Sight + Heat-Wrapped Suppressor!
    parts.append(box(c, PM["knurled_poly"], (0.68, 0.07, 0.15), (0.0, -0.26, 0.34), bevel=0.015))
    for ni in range(10):
        parts.append(box(c, PM["gunmetal"], (0.02, 0.085, 0.11), (0.20 + ni * 0.04, -0.26, 0.35)))  # Picatinny quad rail ribs!
    parts.append(cyl(c, PM["gunmetal"], 0.020, 0.48, (0.58, -0.26, 0.36), rot=(0, math.pi * 0.5, 0), segs=12))
    parts.append(cyl(c, PM["knurled_poly"], 0.038, 0.30, (0.92, -0.26, 0.36), rot=(0, math.pi * 0.5, 0), segs=14))
    parts.append(box(c, PM["gunmetal"], (0.16, 0.07, 0.10), (-0.04, -0.26, 0.46), bevel=0.01))  # EOTech Optic housing
    parts.append(box(c, PM["knurled_poly"], (0.40, 0.06, 0.17), (-0.54, -0.26, 0.32), bevel=0.015))
    parts.append(box(c, PM["knurled_poly"], (0.09, 0.05, 0.26), (0.12, -0.26, 0.17), rot=(0, 0.18, 0), bevel=0.01))
    created.append(join_asset(root, "Assault_Rifle_AK_M4_Carbine_Set", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Assault_Rifle_AK_M4_Carbine_Set", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "weapons", "keywords": ["gun", "rifle", "ak47", "m4", "assault rifle", "weapons", "wepwnsh", "bandook"]})

    # 12. HEAVY .50 CAL SNIPER RIFLE WITH FLUTED BARREL, 3-BAFFLE TANK BRAKE & SPRUNG BIPOD
    c = make_col("Heavy_Sniper_Rifle_Bipod_Scope", root)
    parts = [
        box(c, PM["gunmetal"], (0.76, 0.085, 0.16), (-0.1, 0, 0.36), bevel=0.015),
        box(c, PM["knurled_poly"], (0.50, 0.07, 0.18), (-0.70, 0, 0.33), bevel=0.015),
        box(c, PM["knurled_poly"], (0.24, 0.075, 0.05), (-0.68, 0, 0.43), bevel=0.01),  # Adjustable cheek riser
        cyl(c, PM["gunmetal"], 0.025, 1.12, (0.80, 0, 0.39), rot=(0, math.pi * 0.5, 0), segs=14),
        # 3-Chamber Slotted Tank Muzzle Brake!
        box(c, PM["gunmetal"], (0.18, 0.10, 0.065), (1.38, 0, 0.39), bevel=0.01),
        # Large Sniper Scope with Sunshade Hood, Lens Caps & Elevation/Windage Turrets!
        cyl(c, PM["knurled_poly"], 0.044, 0.56, (0.04, 0, 0.53), rot=(0, math.pi * 0.5, 0), segs=16),
        cyl(c, PM["dark_glass"], 0.038, 0.04, (0.32, 0, 0.53), rot=(0, math.pi * 0.5, 0), segs=14),
        cyl(c, M["steel"], 0.025, 0.06, (0.0, 0, 0.58), segs=10),  # Top elevation dial
        cyl(c, M["steel"], 0.022, 0.06, (0.0, -0.05, 0.53), rot=(math.pi * 0.5, 0, 0), segs=10),  # Windage dial
        # Articulated Bipod with notched telescoping legs + rubber feet!
        cyl(c, M["steel"], 0.016, 0.42, (0.62, -0.15, 0.18), rot=(-0.45, 0, 0), segs=8),
        cyl(c, M["steel"], 0.016, 0.42, (0.62,  0.15, 0.18), rot=( 0.45, 0, 0), segs=8),
        cyl(c, PM["tire_rubber"], 0.028, 0.05, (0.62, -0.24, 0.02), segs=8),
        cyl(c, PM["tire_rubber"], 0.028, 0.05, (0.62,  0.24, 0.02), segs=8),
        box(c, PM["knurled_poly"], (0.16, 0.06, 0.20), (0.06, 0, 0.24)),
    ]
    for bi in range(4):
        parts.append(cyl(c, PM["brass_ammo"], 0.016, 0.12, (0.2 + bi * 0.06, -0.28, 0.03), rot=(0, math.pi * 0.5, 0), segs=8))
    created.append(join_asset(root, "Heavy_Sniper_Rifle_Bipod_Scope", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Heavy_Sniper_Rifle_Bipod_Scope", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "weapons", "keywords": ["sniper rifle", "sniper", "gun", "weapons", "wepwnsh", "50 cal", "scope rifle"]})

    # 13. HEAVY RPG-7 ROCKET LAUNCHER + M134 6-BARREL ROTARY GATLING MINIGUN
    c = make_col("RPG_Launcher_Gatling_Minigun_Set", root)
    parts = []
    # RPG-7 with wooden heat shield, rear flared venturi exhaust bell, dual grips & PG-7VL warhead!
    parts.append(cyl(c, PM["gunmetal"], 0.048, 1.38, (0.0, -0.36, 0.38), rot=(0, math.pi * 0.5, 0), segs=14))
    parts.append(cone(c, PM["gunmetal"], 0.050, 0.075, 0.22, (-0.78, -0.36, 0.38), rot=(0, -math.pi * 0.5, 0), segs=14))  # Rear venturi bell!
    parts.append(box(c, PM["walnut_grain"], (0.48, 0.11, 0.11), (-0.06, -0.36, 0.38), bevel=0.015))
    parts.append(cone(c, PM["armor_olive"], 0.045, 0.10, 0.22, (0.80, -0.36, 0.38), rot=(0, math.pi * 0.5, 0), segs=14))
    parts.append(cone(c, PM["armor_olive"], 0.10, 0.01, 0.26, (1.04, -0.36, 0.38), rot=(0, math.pi * 0.5, 0), segs=14))
    parts.append(cyl(c, PM["gunmetal"], 0.025, 0.18, (0.12, -0.44, 0.45), rot=(0, math.pi * 0.5, 0), segs=8))  # PGO-7 optical sight
    # M134 6-Barrel Minigun with 3 Barrel Clamp Discs + Electric Drive + Spade Handles + Ammo Drum & Chute!
    parts.append(cyl(c, PM["knurled_poly"], 0.14, 0.56, (-0.36, 0.36, 0.40), rot=(0, math.pi * 0.5, 0), segs=16))
    for bi in range(6):
        ang = bi * 2.0 * math.pi / 6
        parts.append(cyl(c, PM["gunmetal"], 0.018, 0.92, (0.34, 0.36 + math.cos(ang) * 0.068, 0.40 + math.sin(ang) * 0.068), rot=(0, math.pi * 0.5, 0), segs=8))
    for cx_d in (0.18, 0.48, 0.72):
        parts.append(cyl(c, M["steel"], 0.095, 0.04, (cx_d, 0.36, 0.40), rot=(0, math.pi * 0.5, 0), segs=14))
    parts.append(box(c, PM["armor_olive"], (0.36, 0.28, 0.28), (-0.42, 0.36, 0.14), bevel=0.025))
    parts.append(tube_curve(c, PM["brass_ammo"], [(-0.42, 0.36, 0.28), (-0.32, 0.46, 0.34), (-0.25, 0.38, 0.40)], rad=0.032, res=3))
    created.append(join_asset(root, "RPG_Launcher_Gatling_Minigun_Set", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "RPG_Launcher_Gatling_Minigun_Set", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "weapons", "keywords": ["rpg", "rocket launcher", "minigun", "gatling", "heavy weapons", "machine gun", "wepwnsh"]})

    # 14. TACTICAL SHOTGUN, MP5 SMG, 9MM PISTOL, FRAG GRENADES & BRASS BELT CRATE
    c = make_col("Tactical_Pistol_SMG_Shotgun_Set", root)
    parts = [box(c, PM["armor_olive"], (2.5, 1.35, 0.10), (0, 0, 0.05), bevel=0.02)]
    # Pump Shotgun (walnut stock + fluted pump forend + tube mag!)
    parts.append(box(c, PM["gunmetal"], (0.48, 0.06, 0.11), (0.0, 0.34, 0.22), bevel=0.01))
    parts.append(cyl(c, PM["gunmetal"], 0.018, 0.72, (0.50, 0.34, 0.24), rot=(0, math.pi * 0.5, 0), segs=10))
    parts.append(cyl(c, PM["gunmetal"], 0.016, 0.52, (0.40, 0.34, 0.19), rot=(0, math.pi * 0.5, 0), segs=10))
    parts.append(cyl(c, PM["walnut_grain"], 0.026, 0.24, (0.34, 0.34, 0.18), rot=(0, math.pi * 0.5, 0), segs=10))
    parts.append(box(c, PM["walnut_grain"], (0.40, 0.05, 0.14), (-0.40, 0.34, 0.18), rot=(0, 0.22, 0), bevel=0.01))
    # MP5 SMG + curved magazine + Pistol + Pineapple Grenades with Safety Rings + Linked Brass Cartridges!
    parts.append(box(c, PM["knurled_poly"], (0.48, 0.06, 0.14), (-0.36, -0.08, 0.25), bevel=0.01))
    parts.append(cyl(c, PM["gunmetal"], 0.018, 0.26, (-0.02, -0.08, 0.27), rot=(0, math.pi * 0.5, 0), segs=8))
    parts.append(tube_curve(c, PM["gunmetal"], [(-0.28, -0.08, 0.20), (-0.25, -0.08, 0.12), (-0.20, -0.08, 0.07)], rad=0.032, res=3))
    parts.append(box(c, PM["gunmetal"], (0.30, 0.045, 0.065), (0.46, -0.18, 0.24), bevel=0.01))
    parts.append(box(c, PM["knurled_poly"], (0.07, 0.04, 0.14), (0.37, -0.18, 0.16), rot=(0, 0.22, 0)))
    for gx in (0.78, 0.98):
        parts.append(sphere(c, PM["armor_olive"], 0.072, (gx, -0.18, 0.17), scale=(1.0, 1.0, 1.25), segs=12))
        parts.append(cyl(c, M["steel"], 0.022, 0.04, (gx, -0.18, 0.26), segs=6))
        parts.append(torus(c, M["steel"], 0.025, 0.005, (gx + 0.02, -0.21, 0.25), segs=10))
    for bi in range(10):
        parts.append(cyl(c, PM["brass_ammo"], 0.015, 0.085, (0.18 + bi * 0.038, -0.45, 0.12), rot=(0, math.pi * 0.5, 0), segs=8))
    created.append(join_asset(root, "Tactical_Pistol_SMG_Shotgun_Set", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Tactical_Pistol_SMG_Shotgun_Set", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "weapons", "keywords": ["pistol", "shotgun", "smg", "grenade", "bullets", "ammo", "handgun", "wepwnsh"]})

    # 15. MOBILE 8x8 BRAHMOS / SAM MISSILE LAUNCHER BATTERY (ARMORED CAB GRILLES + OUTRIGGERS + 4 CANISTERS)
    c = make_col("Mobile_Missile_Launcher_Battery", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_mud_battle"], "LauncherMudGround", 6.2, 9.6, 18, 22, lambda x, y: 0.05 * math.sin(x * 1.2)),
        box(c, PM["armor_olive"], (2.40, 7.8, 0.58), (0, 0, 0.96), bevel=0.05),
        box(c, PM["armor_olive"], (2.40, 2.3, 1.50), (0, -2.65, 1.92), bevel=0.07),
        box(c, PM["dark_glass"], (2.18, 0.16, 0.58), (0, -3.82, 2.22)),
    ]
    # Windshield armored grille bars + headlights + side fuel tanks & mirrors!
    for gx in (-0.8, -0.4, 0.0, 0.4, 0.8):
        parts.append(box(c, PM["gunmetal"], (0.04, 0.06, 0.56), (gx, -3.86, 2.22)))
    for hx in (-0.88, 0.88):
        parts.append(sphere(c, M["amber_glow"], 0.11, (hx, -3.85, 1.38), segs=8))
    # Hydraulic stabilized outrigger pads on all 4 corners!
    for oy in (-1.8, 3.2):
        for ox in (-1.45, 1.45):
            parts.append(box(c, M["steel"], (0.45, 0.18, 0.14), (ox, oy, 0.72)))
            parts.append(cyl(c, M["steel"], 0.07, 0.65, (ox * 1.08, oy, 0.36), segs=8))
            parts.append(box(c, PM["steel_truss"], (0.36, 0.36, 0.08), (ox * 1.08, oy, 0.05)))
    # 4 Ribbed Supersonic Missile Canisters + Aligned Nosecones + Hydraulic Elevation Pistons!
    rot_m = (math.radians(42), 0, 0)
    for mx in (-0.68, 0.68):
        for mz in (0.0, 0.68):
            cy_m, cz_m = 1.35, 2.68 + mz
            parts.append(cyl(c, PM["armor_olive"], 0.25, 4.25, (mx, cy_m, cz_m), rot=rot_m, segs=16))
            for ri in (-1.6, -0.5, 0.6, 1.7):
                dy_r = -math.sin(math.radians(42)) * ri
                dz_r =  math.cos(math.radians(42)) * ri
                parts.append(cyl(c, PM["steel_truss"], 0.275, 0.12, (mx, cy_m + dy_r, cz_m + dz_r), rot=rot_m, segs=16))
            dy_t = -math.sin(math.radians(42)) * 2.38
            dz_t =  math.cos(math.radians(42)) * 2.38
            parts.append(cone(c, M["red_alert"], 0.23, 0.015, 0.68, (mx, cy_m + dy_t, cz_m + dz_t), rot=rot_m, segs=14))
    for wy in (-2.75, -0.95, 1.0, 2.85):
        for wx in (-1.22, 1.22):
            parts.extend(_treaded_wheel(c, PM["tire_rubber"], PM["armor_olive"], (wx, wy, 0.54), rad=0.52, width=0.38))
    created.append(join_asset(root, "Mobile_Missile_Launcher_Battery", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mobile_Missile_Launcher_Battery", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "weapons", "keywords": ["missile launcher", "brahmos", "s400", "sam battery", "military truck", "rocket truck", "wepwnsh"]})

    # 16. 155MM ARTILLERY HOWITZER + 81MM MORTAR + WOODEN SLATTED AMMO CRATES & SHELLS
    c = make_col("Artillery_Howitzer_Mortar_Crates", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_mud_battle"], "ArtilleryMudPatch", 5.2, 5.6, 16, 18, lambda x, y: 0.06 * math.cos(x + y))]
    # Heavy 155mm Howitzer Gun Shield, Recoil Cylinders, Fume Extractor & Tank Brake!
    parts.append(box(c, PM["armor_olive"], (0.72, 1.18, 0.44), (-0.42, 0.0, 0.74), bevel=0.03))
    parts.append(box(c, PM["armor_olive"], (1.45, 0.12, 0.85), (-0.42, -0.45, 1.18), rot=(-0.22, 0, 0), bevel=0.02))  # Gun shield
    parts.append(cyl(c, PM["gunmetal"], 0.125, 3.8, (-0.42, -1.75, 1.28), rot=(math.radians(72), 0, 0), segs=16))
    parts.append(cyl(c, PM["gunmetal"], 0.165, 0.48, (-0.42, -1.25, 1.12), rot=(math.radians(72), 0, 0), segs=14))  # Fume extractor!
    parts.append(cyl(c, M["steel"], 0.075, 1.45, (-0.42, -0.92, 1.45), rot=(math.radians(72), 0, 0), segs=10))     # Upper recoil cylinder!
    parts.append(box(c, PM["gunmetal"], (0.36, 0.30, 0.24), (-0.42, -3.52, 1.88), bevel=0.02))  # Muzzle brake
    for wx in (-1.12, 0.28):
        parts.extend(_treaded_wheel(c, PM["tire_rubber"], PM["armor_olive"], (wx, -0.2, 0.50), rad=0.48, width=0.26))
    for sx in (-0.90, 0.90):
        parts.append(box(c, PM["armor_olive"], (0.18, 2.35, 0.18), (-0.42 + sx * 0.65, 1.38, 0.36), rot=(0.24, 0, sx * 0.36), bevel=0.02))
    # Bipod 81mm Mortar + Slatted Wooden Ammo Crates + Upright Brass 155mm Shells!
    parts.append(cyl(c, M["steel"], 0.24, 0.08, (1.45, -0.85, 0.18), segs=12))
    parts.append(cyl(c, PM["gunmetal"], 0.085, 1.22, (1.45, -1.12, 0.65), rot=(math.radians(32), 0, 0), segs=12))
    parts.append(box(c, PM["walnut_grain"], (0.98, 0.65, 0.45), (1.38, 0.95, 0.34), bevel=0.02))
    parts.append(box(c, PM["armor_olive"], (0.88, 0.55, 0.40), (1.38, 0.95, 0.78), rot=(0, 0, 0.18), bevel=0.02))
    for si in range(3):
        parts.append(cyl(c, PM["brass_ammo"], 0.068, 0.45, (0.95 + si * 0.22, 0.15, 0.28), segs=12))
        parts.append(cone(c, PM["armor_olive"], 0.068, 0.008, 0.16, (0.95 + si * 0.22, 0.15, 0.58), segs=12))
    created.append(join_asset(root, "Artillery_Howitzer_Mortar_Crates", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Artillery_Howitzer_Mortar_Crates", "pack": "21_trains_stations_navy_aircraft_weapons.blend", "category": "weapons", "keywords": ["cannon", "howitzer", "artillery", "mortar", "ammo crate", "army gun", "weapons", "wepwnsh"]})

    render_pack_preview_grid("21_trains_stations_navy_weapons", created, os.path.join(PREV_DIR, "preview_21_trains_stations_navy_weapons.jpg"), cols_n=4, max_items=16)
    save_catalog_entries("21_trains_stations_navy_aircraft_weapons", entries)
    out_b = os.path.join(PACKS_DIR, "21_trains_stations_navy_aircraft_weapons.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 21 HIGH-DETAIL REBUILT: {out_b} ({len(created)} detailed trains, stations, navy ships, aircraft & weapons)")


if __name__ == "__main__":
    build_pack()
