"""
Pack 22: Massive Railway Tracks ("Patri") & 8 Distinct Mega-Factories (Blender 4.4.3)
======================================================================================
Built with ultra-high mechanical & industrial PBR detailing, steel lattice trusses,
corrugated sheds, pipe racks, silos, rotary kilns, blast furnaces, robotics & OHE catenary:

RAILWAY TRACK NETWORKS ("patri"):
 1. Mega_DoubleLine_Electrified_Railway   (20m double ballasted I-rails, concrete sleepers, fasteners, OHE portals, signals)
 2. Railway_Junction_Switch_Turnout_Yard  (Split junction kaanta switches, curved turnout siding, point motor & red buffer stop)
 3. Giant_Truss_Railway_River_Bridge      (Stone river piers, towering steel Warren-truss bridge span, track bed & river)
 4. Indian_Railway_Level_Crossing_Phatak  (Road-rail asphalt intersection, striped boom barrier gates, cabin booth & signals)

8 DISTINCT MEGA FACTORIES ("alag-alag chij ki bahut badi badi factories"):
 5. Mega_Steel_Blast_Furnace_Plant        (Blast furnaces, 3 cowper stoves, zig-zag stair towers, molten crucible, ore yard & siding)
 6. Colossal_Petrochemical_Refinery       (Distillation columns w/ catwalks, Horton spheres, tank farm, pipe racks & flare flame)
 7. Giant_Car_Assembly_Robot_Plant        (Glass cutaway assembly hall, yellow 6-axis robot welders, conveyor line & car shells)
 8. Massive_Cement_Rotary_Kiln_Plant      (Inclined rotating kiln on tyre piers, 5-tier cyclone preheater, conveyor & twin silos)
 9. Mega_Thermal_Power_Plant_Station      (Hyperbolic cooling towers, boiler house, triple striped chimneys & HV switchyard pylons)
10. Clean_Pharma_Food_Silo_Factory        (White-blue paneled halls, stainless steel silos, solar roof arrays, HVAC & loading dock)
11. Giant_Shipyard_Goliath_Crane_Foundry  (Yellow Goliath portal gantry crane straddling drydock hull, erection hall & plates)
12. Mega_Fertilizer_Paper_Clarifier_Mill  (Digester towers, chemical tank farm, circular clarifier pools w/ rotating skimmer bridges)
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
    make_noise_mat, make_patina_bronze_mat, render_pack_preview_grid, save_catalog_entries
)
from pack_17_natural_worlds_palaces import _undulating_terrain_mesh
from pack_21_trains_stations_navy_aircraft_weapons import (
    _make_panel_metal_mat, _get_pack21_mats, _truss_span, _corrugated_shed_roof
)


def _get_pack22_mats():
    pm = _get_pack21_mats()
    pm.update({
        "stainless":    make_patina_bronze_mat("V22_Stainless", base_col=(0.74, 0.77, 0.80), verdigris=(0.48, 0.50, 0.54), metal=0.96, rough=0.20),
        "crane_yellow": _make_panel_metal_mat("V22_CraneYellow", (0.88, 0.58, 0.04), (0.38, 0.24, 0.02), metal=0.35, rough=0.45, brick_scale=4.0, bump=0.28),
        "cement_grey":  make_noise_mat("V22_CementGrey", (0.40, 0.41, 0.42), (0.56, 0.56, 0.55), rough=0.86, scale=10.0, bump=0.42),
        "coal_pile":    make_noise_mat("V22_CoalPile",   (0.025, 0.025, 0.028), (0.06, 0.06, 0.065), rough=0.88, scale=28.0, bump=0.65),
        "iron_ore":     make_noise_mat("V22_IronOre",    (0.32, 0.11, 0.05), (0.52, 0.18, 0.08), rough=0.88, scale=22.0, bump=0.58),
        "pipe_blue":    make_noise_mat("V22_PipeBlue",   (0.08, 0.34, 0.66), (0.14, 0.48, 0.82), rough=0.32, metal=0.45, scale=12.0),
        "pipe_orange":  make_noise_mat("V22_PipeOrange", (0.82, 0.28, 0.04), (0.95, 0.42, 0.08), rough=0.34, metal=0.45, scale=12.0),
        "steam_plume":  make_noise_mat("V22_SteamPlume", (0.82, 0.85, 0.90), (0.98, 0.99, 1.00), rough=0.85, scale=4.5, bump=0.32, alpha=0.78),
        "solar_cell":   _make_panel_metal_mat("V22_SolarCell", (0.03, 0.07, 0.24), (0.58, 0.62, 0.68), metal=0.65, rough=0.14, brick_scale=9.5, bump=0.12),
        "hazard_red":   make_noise_mat("V22_HazardRed",  (0.76, 0.06, 0.04), (0.92, 0.12, 0.06), rough=0.38, scale=12.0),
    })
    return pm


# ==============================================================================
# MODULAR HEAVY RAIL & INDUSTRIAL GEOMETRY HELPERS
# ==============================================================================
def _rail_track_line(col, M, PM, pts, gauge=1.42, sleeper_step=0.68, ballast_w=2.8):
    """Build realistic stone-ballasted curved or straight railway track (`patri`) following any 3D polyline."""
    parts = []
    p_vecs = [Vector(p) for p in pts]
    # Build continuous curved/straight ballast embankment & dual steel I-rails!
    left_pts, right_pts = [], []
    up = Vector((0, 0, 1))
    bm_b = bmesh.new()
    bal_rings = []
    for i, p in enumerate(p_vecs):
        if i == 0:
            tang = (p_vecs[1] - p).normalized()
        elif i == len(p_vecs) - 1:
            tang = (p - p_vecs[-2]).normalized()
        else:
            tang = (p_vecs[i + 1] - p_vecs[i - 1]).normalized()
        side = tang.cross(up).normalized()
        left_pts.append(p - side * (gauge * 0.5) + Vector((0, 0, 0.34)))
        right_pts.append(p + side * (gauge * 0.5) + Vector((0, 0, 0.34)))
        # Trapezoidal ballast cross-section ring
        v0 = bm_b.verts.new(p - side * (ballast_w * 0.62))
        v1 = bm_b.verts.new(p - side * (ballast_w * 0.42) + Vector((0, 0, 0.22)))
        v2 = bm_b.verts.new(p + side * (ballast_w * 0.42) + Vector((0, 0, 0.22)))
        v3 = bm_b.verts.new(p + side * (ballast_w * 0.62))
        bal_rings.append((v0, v1, v2, v3))

    for ri in range(len(bal_rings) - 1):
        a, b = bal_rings[ri], bal_rings[ri + 1]
        for k in range(3):
            bm_b.faces.new((a[k], a[k + 1], b[k + 1], b[k])).smooth = True
    bmesh.ops.recalc_face_normals(bm_b, faces=list(bm_b.faces))
    bme = bpy.data.meshes.new("RailBallast_Mesh"); bm_b.to_mesh(bme); bm_b.free()
    bob = bpy.data.objects.new("RailBallast", bme); bob.data.materials.append(M["pbr_river_pebbles"]); parts.append(link(bob, col))

    # Rails (steel I-beam look via vertical rail tube + base tie flange)
    parts.append(tube_curve(col, M["steel"], left_pts, rad=0.048, res=3))
    parts.append(tube_curve(col, M["steel"], right_pts, rad=0.048, res=3))

    # Distribute concrete sleepers + steel Pandrol rail clips evenly along total arc length!
    bm_s = bmesh.new()
    bm_c = bmesh.new()
    for i in range(len(p_vecs) - 1):
        seg_v = p_vecs[i + 1] - p_vecs[i]
        seg_l = seg_v.length
        tang = seg_v.normalized()
        side = tang.cross(up).normalized()
        yaw = math.atan2(tang.y, tang.x)
        n_sl = max(1, int(seg_l / sleeper_step))
        for si in range(n_sl):
            u = (si + 0.5) / n_sl
            sp = p_vecs[i].lerp(p_vecs[i + 1], u) + Vector((0, 0, 0.24))
            m_rot = Matrix.Translation(sp) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(0.24, 4, (1, 0, 0)) @ Matrix.Scale(gauge * 1.48, 4, (0, 1, 0)) @ Matrix.Scale(0.11, 4, (0, 0, 1))
            bmesh.ops.create_cube(bm_s, size=1.0, matrix=m_rot)
            for sc in (-0.5 * gauge, 0.5 * gauge):
                cp = sp + side * sc + Vector((0, 0, 0.06))
                m_clip = Matrix.Translation(cp) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(0.24, 4, (1, 0, 0)) @ Matrix.Scale(0.22, 4, (0, 1, 0)) @ Matrix.Scale(0.05, 4, (0, 0, 1))
                bmesh.ops.create_cube(bm_c, size=1.0, matrix=m_clip)
    sme = bpy.data.meshes.new("Sleepers_Mesh"); bm_s.to_mesh(sme); bm_s.free()
    sob = bpy.data.objects.new("Sleepers", sme); sob.data.materials.append(PM["cement_grey"]); parts.append(link(sob, col))
    cme = bpy.data.meshes.new("Clips_Mesh"); bm_c.to_mesh(cme); bm_c.free()
    cob = bpy.data.objects.new("Clips", cme); cob.data.materials.append(PM["steel_truss"]); parts.append(link(cob, col))
    return parts


def _hyperbolic_cooling_tower(col, mat_shell, mat_steam, loc=(0, 0, 0), r_bot=2.1, r_waist=1.28, r_top=1.55, height=7.2):
    """Build massive hyperbolic industrial cooling tower shell with diagonal base support columns & steam plume."""
    cx, cy, cz = loc
    rings = []
    for i in range(11):
        t = i / 10.0
        # Classic hourglass hyperboloid profile
        r = r_waist + ((t - 0.68) ** 2) * (r_bot - r_waist) * 2.15 if t < 0.68 else r_waist + ((t - 0.68) ** 2) * (r_top - r_waist) * 9.5
        rings.append({"pos": (cx, cy, cz + 0.55 + t * (height - 0.55)), "rx": r, "ry": r})
    parts = [
        loft_tube_mesh(col, mat_shell, "CoolingTowerShell", rings, n_seg=22, cap_start=False, cap_end=False, subdiv=0),
        cyl(col, mat_shell, r_bot * 0.96, 0.25, (cx, cy, cz + 0.125), segs=20),
    ]
    # V-shaped concrete intake stilts around base perimeter
    for si in range(14):
        ang = si * 2.0 * math.pi / 14
        parts.append(cyl(col, mat_shell, 0.09, 0.85, (cx + math.cos(ang) * r_bot * 0.94, cy + math.sin(ang) * r_bot * 0.94, cz + 0.38),
                         rot=(math.sin(ang) * 0.28, -math.cos(ang) * 0.28, 0), segs=6))
    # Fluffy rising white steam plume!
    for pi, (dz, sc, dx) in enumerate([(0.4, 1.0, 0), (1.4, 1.35, 0.35), (2.6, 1.75, 0.85), (3.8, 2.05, 1.45)]):
        parts.append(sphere(col, mat_steam, r_top * 0.65 * sc, (cx + dx, cy + dx * 0.2, cz + height + dz), scale=(1.1, 0.95, 0.72), segs=12, displace=0.22))
    return parts


def _striped_chimney(col, mat_white, mat_red, loc=(0, 0, 0), r_bot=0.65, r_top=0.35, height=9.2, bands=6):
    """Build tall concrete aviation-striped smokestack chimney with maintenance balcony rings."""
    cx, cy, cz = loc
    parts = []
    bh = height / bands
    for bi in range(bands):
        u0, u1 = bi / bands, (bi + 1) / bands
        rb = r_bot * (1.0 - u0) + r_top * u0
        rt = r_bot * (1.0 - u1) + r_top * u1
        parts.append(cone(col, mat_red if bi % 2 == 1 else mat_white, rb, rt, bh + 0.02, (cx, cy, cz + (bi + 0.5) * bh), segs=16))
        if bi in (2, 4):
            parts.append(torus(col, mat_red, rt + 0.14, 0.04, (cx, cy, cz + (bi + 1) * bh), segs=16))
    return parts


def _conveyor_gallery(col, M, PM, p0, p1, width=0.65):
    """Build enclosed elevated steel truss conveyor bridge belt transporting material between towers."""
    v0, v1 = Vector(p0), Vector(p1)
    mid = (v0 + v1) * 0.5
    dv = v1 - v0
    L = dv.length
    yaw = math.atan2(dv.y, dv.x)
    pitch = -math.asin(max(-0.99, min(0.99, dv.z / max(0.01, L))))
    parts = _truss_span(col, PM["steel_truss"], p0, p1, width=width, height=width * 0.85, bays=max(4, int(L * 0.9)))
    parts.append(box(col, PM["corrugated_tin"], (L, width * 0.88, width * 0.55), mid, rot=(0, pitch, yaw), bevel=0.02))
    return parts


# ==============================================================================
# BUILD ALL 12 PACK 22 HERO ASSETS (4 RAILWAY TRACKS + 8 MEGA FACTORIES)
# ==============================================================================
def build_pack():
    new_pack_scene()
    M = get_mats()
    PM = _get_pack22_mats()
    root = make_col("Pack22_Factories_RailwayTracks")
    entries, created = [], []
    rng = random.Random(2222)

    # --------------------------------------------------------------------------
    # PART A: 4 RAILWAY TRACK SYSTEMS ("PATRI")
    # --------------------------------------------------------------------------

    # 1. MEGA DOUBLE-LINE ELECTRIFIED RAILWAY CORRIDOR (20m)
    c = make_col("Mega_DoubleLine_Electrified_Railway", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_mud_battle"], "CorridorSubgrade", 7.8, 18.0, 20, 32, lambda x, y: -0.05 if abs(x) < 2.8 else 0.12 * math.sin(x)),
    ]
    pts_L = [(-1.65, -8.8 + i * 2.2, 0.0) for i in range(9)]
    pts_R = [( 1.65, -8.8 + i * 2.2, 0.0) for i in range(9)]
    parts.extend(_rail_track_line(c, M, PM, pts_L, sleeper_step=0.65))
    parts.extend(_rail_track_line(c, M, PM, pts_R, sleeper_step=0.65))
    # Overhead Electrification (`OHE`) steel lattice portal masts & dual catenary contact wires!
    for py in (-6.0, 0.0, 6.0):
        for sx in (-3.3, 3.3):
            parts.extend(_truss_span(c, PM["steel_truss"], (sx, py, 0.0), (sx, py, 4.95), width=0.34, height=0.34, bays=5))
            parts.append(box(c, PM["cement_grey"], (0.65, 0.65, 0.45), (sx, py, 0.22)))
        parts.extend(_truss_span(c, PM["steel_truss"], (-3.3, py, 4.75), (3.3, py, 4.75), width=0.28, height=0.36, bays=7))
        for rx in (-1.65, 1.65):
            parts.append(cyl(c, M["steel"], 0.04, 0.55, (rx, py, 4.35), segs=6))
    for rx in (-1.65, 1.65):
        parts.append(cyl(c, M["copper_patina"], 0.018, 17.5, (rx, 0, 4.10), rot=(math.pi * 0.5, 0, 0), segs=6))
        parts.append(cyl(c, M["steel"], 0.015, 17.5, (rx, 0, 4.65), rot=(math.pi * 0.5, 0, 0), segs=6))
    # High-visibility Railway Color-Light Signal Post (Green/Red/Amber aspects)!
    parts.append(cyl(c, PM["steel_truss"], 0.11, 4.2, (3.65, -7.2, 2.1), segs=8))
    parts.append(box(c, PM["knurled_poly"], (0.42, 0.28, 1.15), (3.45, -7.2, 3.85), bevel=0.02))
    parts.append(sphere(c, M["green_glow"], 0.10, (3.45, -7.36, 4.15), segs=8))
    parts.append(sphere(c, M["amber_glow"], 0.10, (3.45, -7.36, 3.85), segs=8))
    parts.append(sphere(c, M["red_alert"],  0.10, (3.45, -7.36, 3.55), segs=8))
    created.append(join_asset(root, "Mega_DoubleLine_Electrified_Railway", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mega_DoubleLine_Electrified_Railway", "pack": "22_factories_railway_tracks.blend", "category": "railway_tracks", "keywords": ["patri", "railway track", "double track", "train track", "ohe", "signal", "sleepers", "rails"]})

    # 2. RAILWAY JUNCTION SWITCH TURNOUT YARD (`KAANTA / SWITCH TRACKS + BUFFER STOP`)
    c = make_col("Railway_Junction_Switch_Turnout_Yard", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_mud_battle"], "SwitchYardBed", 10.5, 16.0, 22, 28, lambda x, y: 0.03 * math.sin(x)),
    ]
    main_pts = [(-1.4, -7.8 + i * 1.95, 0.0) for i in range(9)]
    # Curved branch turnout diverging cleanly from main line into yard siding!
    branch_pts = [
        (-1.4, -5.8, 0.0), (-1.2, -3.4, 0.0), (-0.4, -1.0, 0.0),
        ( 1.0,  1.4, 0.0), ( 2.5,  3.8, 0.0), ( 3.2,  6.2, 0.0), (3.4, 7.6, 0.0),
    ]
    parts.extend(_rail_track_line(c, M, PM, main_pts, sleeper_step=0.68))
    parts.extend(_rail_track_line(c, M, PM, branch_pts, sleeper_step=0.68))
    # Electric Switch Point-Motor lever box beside split points + Red/White Steel Buffer Stop!
    parts.append(box(c, M["yellow_taxi"], (0.65, 0.85, 0.35), (-2.6, -4.6, 0.25), bevel=0.02))
    parts.append(cyl(c, M["steel"], 0.03, 1.35, (-2.0, -4.6, 0.28), rot=(0, math.pi * 0.5, 0), segs=6))
    parts.append(box(c, PM["hazard_red"], (1.85, 0.45, 0.55), (3.35, 7.55, 0.72), rot=(0, 0, -0.15), bevel=0.02))
    parts.append(box(c, M["steel"], (1.65, 1.15, 0.14), (3.35, 7.55, 0.48), rot=(0.45, 0, -0.15)))
    # Tall Railway Yard High-Mast Floodlight Tower!
    parts.extend(_truss_span(c, PM["steel_truss"], (-3.8, 2.5, 0.0), (-3.8, 2.5, 6.4), width=0.42, height=0.42, bays=6))
    parts.append(box(c, M["amber_glow"], (1.1, 0.25, 0.45), (-3.8, 2.5, 6.45)))
    created.append(join_asset(root, "Railway_Junction_Switch_Turnout_Yard", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Railway_Junction_Switch_Turnout_Yard", "pack": "22_factories_railway_tracks.blend", "category": "railway_tracks", "keywords": ["patri", "railway switch", "turnout", "junction", "kaanta", "train yard", "buffer stop"]})

    # 3. GIANT WARREN-TRUSS RAILWAY RIVER BRIDGE (`PUL + PATRI`)
    c = make_col("Giant_Truss_Railway_River_Bridge", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_river_pebbles"], "BridgeRiverBed", 12.0, 18.0, 20, 24, lambda x, y: -0.2),
        box(c, M["pbr_water_stream"], (11.2, 17.5, 0.16), (0, 0, 0.05)),
        # Twin massive battered masonry river piers rising out of water!
    ]
    for py in (-5.2, 5.2):
        parts.append(cone(c, M["pbr_fort_wall"], 2.35, 1.85, 3.8, (0, py, 1.9), scale=(1.2, 0.72, 1.0), segs=8, smooth=False))
        parts.append(box(c, PM["cement_grey"], (4.8, 2.4, 0.35), (0, py, 3.85), bevel=0.04))
    # Main Steel Warren-Truss Deck & Overhead Portal Bracing carrying railway track 4.0m above river!
    parts.append(box(c, PM["steel_truss"], (3.4, 15.6, 0.38), (0, 0, 4.10), bevel=0.03))
    for sx in (-1.65, 1.65):
        parts.extend(_truss_span(c, PM["steel_truss"], (sx, -7.2, 4.35), (sx, 7.2, 4.35), width=0.28, height=2.2, bays=9))
    for by in (-6.0, -3.0, 0.0, 3.0, 6.0):
        parts.extend(_truss_span(c, PM["steel_truss"], (-1.65, by, 5.45), (1.65, by, 5.45), width=0.24, height=0.28, bays=4))
    b_pts = [(0.0, -7.8 + i * 1.95, 4.25) for i in range(9)]
    parts.extend(_rail_track_line(c, M, PM, b_pts, sleeper_step=0.65, ballast_w=2.1))
    created.append(join_asset(root, "Giant_Truss_Railway_River_Bridge", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Giant_Truss_Railway_River_Bridge", "pack": "22_factories_railway_tracks.blend", "category": "railway_tracks", "keywords": ["railway bridge", "train bridge", "patri", "truss bridge", "river bridge", "steel bridge"]})

    # 4. INDIAN RAILWAY LEVEL CROSSING (`PHATAK + BARRIER GATES + BOOTH + TRACK`)
    c = make_col("Indian_Railway_Level_Crossing_Phatak", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_mud_battle"], "PhatakGround", 11.5, 11.5, 18, 18, lambda x, y: 0.02),
        # Asphalt highway road perpendicular across tracks!
        box(c, PM["runway_asph"], (11.2, 3.8, 0.16), (0, 0, 0.12)),
        box(c, M["white_paint"], (10.8, 0.14, 0.02), (0, 0, 0.21)),
    ]
    ph_pts = [(0.0, -5.6 + i * 1.4, 0.0) for i in range(9)]
    parts.extend(_rail_track_line(c, M, PM, ph_pts, sleeper_step=0.65))
    # Concrete road crossing apron pads between rails + Striped Boom Barrier Gates + Gateman Cabin!
    parts.append(box(c, PM["cement_grey"], (1.95, 3.9, 0.34), (0, 0, 0.20), bevel=0.02))
    for gx, dir_s in [(-2.6, 1), (2.6, -1)]:
        parts.append(box(c, M["yellow_taxi"], (0.35, 0.35, 1.15), (gx, -2.05 * dir_s, 0.72), bevel=0.02))
        for bi in range(6):
            by_pos = -1.65 * dir_s + bi * 0.55 * dir_s
            parts.append(cyl(c, PM["hazard_red"] if bi % 2 == 0 else M["white_paint"], 0.045, 0.55, (gx, by_pos, 1.12), rot=(math.pi * 0.5, 0, 0), segs=8))
        # Flashing red railway warning post
        parts.append(cyl(c, M["steel"], 0.06, 2.4, (gx, 2.15 * dir_s, 1.32), segs=8))
        parts.append(sphere(c, M["red_alert"], 0.12, (gx, 2.15 * dir_s, 2.45), segs=8))
    parts.append(box(c, M["pbr_fort_wall"], (1.9, 2.2, 2.3), (-3.8, -3.4, 1.25), bevel=0.03))
    parts.append(_corrugated_shed_roof(c, PM["hazard_red"], "PhatakBoothRoof", width=2.2, length=2.4, z_base=2.42, arch_h=0.22, waves=12))
    parts[-1].location = (-3.8, -3.4, 0.0)
    parts.append(box(c, PM["dark_glass"], (1.96, 1.1, 0.85), (-3.8, -3.4, 1.65)))
    created.append(join_asset(root, "Indian_Railway_Level_Crossing_Phatak", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Indian_Railway_Level_Crossing_Phatak", "pack": "22_factories_railway_tracks.blend", "category": "railway_tracks", "keywords": ["railway phatak", "level crossing", "patri", "barrier gate", "train crossing", "road track"]})

    # --------------------------------------------------------------------------
    # PART B: 8 MASSIVE DIVERSE INDUSTRIAL FACTORIES ("BHUT BADI BADI FACTORIES")
    # --------------------------------------------------------------------------

    # 5. MEGA STEEL BLAST FURNACE & ORE SMELTING PLANT
    c = make_col("Mega_Steel_Blast_Furnace_Plant", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_mud_battle"], "SteelPlantGround", 18.5, 16.5, 24, 22, lambda x, y: 0.06 * math.sin(x * 0.5)),
        box(c, PM["cement_grey"], (16.5, 14.5, 0.28), (0, 0, 0.14)),
        # Giant Steel Furnace Shed Bay on Left (-4.2) with glowing open furnace crucible!
        box(c, PM["steel_truss"], (6.2, 9.2, 4.6), (-4.4, -0.5, 2.55), bevel=0.04),
        _corrugated_shed_roof(c, PM["corrugated_tin"], "SteelHallRoof", width=6.6, length=9.5, z_base=4.85, arch_h=0.75, waves=22),
    ]
    parts[-1].location = (-4.4, -0.5, 0.0)
    parts.append(cyl(c, PM["knurled_poly"], 1.35, 1.85, (-4.4, -5.2, 1.2), segs=16))
    parts.append(cyl(c, M["ember_fire_glow"], 1.05, 0.25, (-4.4, -5.2, 2.15), segs=16))  # Molten steel crucible ladle!
    # Twin Towering Blast Furnace Stacks (`+X=2.2`) + Lattice Steel Stair Exoskeleton + 3 Hot-Blast Cowper Stoves!
    for fz_y in (-2.4, 2.6):
        parts.append(cone(c, PM["steel_truss"], 1.95, 1.25, 8.2, (2.2, fz_y, 4.35), segs=16))
        parts.append(cyl(c, PM["knurled_poly"], 1.45, 2.2, (2.2, fz_y, 8.85), segs=16))
        parts.extend(_truss_span(c, PM["steel_truss"], (2.2, fz_y, 0.4), (2.2, fz_y, 10.2), width=3.4, height=3.4, bays=5))
    for cy_s in (-5.0, -2.5, 0.0):
        parts.append(cyl(c, PM["corrugated_tin"], 0.88, 6.2, (5.8, cy_s, 3.35), segs=14))
        parts.append(sphere(c, PM["corrugated_tin"], 0.88, (5.8, cy_s, 6.45), scale=(1, 1, 0.7), segs=12))
    # Thick Overhead Gas Downcomer Pipes & Coal / Iron-Ore Stockyard Piles + Siding Track!
    parts.append(tube_curve(c, PM["steel_truss"], [(2.2, -2.4, 9.6), (0.0, -2.4, 10.2), (-2.2, -2.4, 5.2)], rad=0.45, res=4))
    parts.append(sphere(c, PM["coal_pile"], 2.2, (-4.8, 5.8, 0.3), scale=(1.4, 1.1, 0.65), segs=12, displace=0.32))
    parts.append(sphere(c, PM["iron_ore"],  1.9, ( 0.2, 5.8, 0.3), scale=(1.3, 1.1, 0.60), segs=12, displace=0.30))
    parts.extend(_striped_chimney(c, M["white_paint"], PM["hazard_red"], loc=(6.2, 4.5, 0.28), r_bot=0.72, r_top=0.40, height=10.5))
    created.append(join_asset(root, "Mega_Steel_Blast_Furnace_Plant", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mega_Steel_Blast_Furnace_Plant", "pack": "22_factories_railway_tracks.blend", "category": "mega_factories", "keywords": ["steel factory", "blast furnace", "steel plant", "foundry", "smelter", "factory", "iron plant"]})

    # 6. COLOSSAL PETROCHEMICAL & OIL REFINERY COMPLEX
    c = make_col("Colossal_Petrochemical_Refinery", root)
    parts = [
        _undulating_terrain_mesh(c, PM["cement_grey"], "RefineryPad", 18.0, 16.0, 18, 16, lambda x, y: 0.0),
        # 3 Towering Fractionating Distillation Columns with Spiral Catwalk Platform Rings!
    ]
    for dx, dy, dh, dr in [(-4.2, -1.5, 10.8, 0.85), (-1.8, -1.5, 8.6, 0.72), (-3.0, 1.8, 9.4, 0.78)]:
        parts.append(cyl(c, PM["stainless"], dr, dh, (dx, dy, dh * 0.5), segs=16))
        parts.append(sphere(c, PM["stainless"], dr, (dx, dy, dh), segs=14))
        for rz in (2.8, 5.2, 7.6):
            if rz < dh:
                parts.append(torus(c, M["steel"], dr + 0.32, 0.045, (dx, dy, rz), segs=16))
    # 3 Spherical Horton Pressure Gas Spheres on Steel Stilts!
    for hx in (2.6, 5.4):
        parts.append(sphere(c, M["white_paint"], 1.35, (hx, -3.5, 2.35), segs=18))
        for sa in range(6):
            ang = sa * 2.0 * math.pi / 6
            parts.append(cyl(c, PM["steel_truss"], 0.075, 2.2, (hx + math.cos(ang) * 1.15, -3.5 + math.sin(ang) * 1.15, 1.1), segs=6))
    # Cylindrical Tank Farm in Rear + Multi-Color Pipe Racks + Tall Burning Flare Stack Tower!
    for tx, ty in [(2.8, 2.2), (6.2, 2.2), (4.5, 5.0)]:
        parts.append(cyl(c, PM["aero_white"], 1.45, 2.6, (tx, ty, 1.30), segs=18))
        parts.append(cone(c, PM["aero_white"], 1.46, 0.10, 0.45, (tx, ty, 2.82), segs=18))
    parts.extend(_truss_span(c, PM["steel_truss"], (-5.5, 4.2, 2.6), (6.5, 4.2, 2.6), width=0.95, height=0.45, bays=8))
    for pz, pmat in [(2.85, PM["pipe_blue"]), (2.95, PM["pipe_orange"]), (3.05, PM["stainless"])]:
        parts.append(cyl(c, pmat, 0.14, 12.2, (0.5, 4.2 + (pz - 2.95) * 3.0, pz), rot=(0, math.pi * 0.5, 0), segs=10))
    # Tall Lattice Flare Stack w/ Bright Amber Burner Flame!
    parts.extend(_truss_span(c, PM["steel_truss"], (-6.5, 4.8, 0.0), (-6.5, 4.8, 11.2), width=0.65, height=0.65, bays=8))
    parts.append(cone(c, M["ember_fire_glow"], 0.45, 0.04, 1.45, (-6.5, 4.8, 11.8), segs=10))
    created.append(join_asset(root, "Colossal_Petrochemical_Refinery", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Colossal_Petrochemical_Refinery", "pack": "22_factories_railway_tracks.blend", "category": "mega_factories", "keywords": ["refinery", "oil factory", "petrochemical", "gas factory", "chemical plant", "pipes", "tanks"]})

    # 7. GIANT AUTOMOBILE & ROBOT ASSEMBLY FACTORY (Cutaway Glass Hall + Yellow Robot Arms + Line!)
    c = make_col("Giant_Car_Assembly_Robot_Plant", root)
    parts = [
        box(c, PM["cement_grey"], (17.5, 13.5, 0.28), (0, 0, 0.14)),
        box(c, PM["aero_white"], (15.5, 0.35, 5.2), (0, 4.8, 2.88), bevel=0.04),  # Rear plant wall
        box(c, PM["aero_white"], (0.35, 10.2, 5.2), (-7.6, 0, 2.88)),
        box(c, PM["aero_white"], (0.35, 10.2, 5.2), ( 7.6, 0, 2.88)),
    ]
    # Sawtooth North-Light Glass Factory Roof Bays!
    for rx in (-5.0, 0.0, 5.0):
        parts.append(box(c, PM["steel_truss"], (4.9, 10.6, 0.22), (rx, 0, 5.85), rot=(0, -0.32, 0)))
        parts.append(box(c, PM["dark_glass"], (1.6, 10.4, 0.14), (rx + 2.1, 0, 6.05), rot=(0, 0.72, 0)))
        parts.extend(_truss_span(c, PM["steel_truss"], (rx - 2.2, -4.8, 5.1), (rx - 2.2, 4.8, 5.1), width=0.35, height=0.45, bays=6))
    # Central Robotic Conveyor Line + 4 Car Chassis Shells + 6 Bright Yellow Welding Robot Arms inside!
    parts.append(box(c, PM["knurled_poly"], (13.8, 1.85, 0.38), (0, 0, 0.45)))
    for cx_car, cmat in [(-4.8, PM["pipe_blue"]), (-1.6, PM["aero_white"]), (1.6, PM["hazard_red"]), (4.8, PM["crane_yellow"])]:
        parts.append(box(c, cmat, (2.25, 1.15, 0.58), (cx_car, 0, 0.92), bevel=0.12))
        parts.append(box(c, cmat, (1.25, 1.05, 0.42), (cx_car - 0.1, 0, 1.38), bevel=0.10))
    for rx_rob in (-3.2, 0.0, 3.2):
        for ry_rob in (-1.95, 1.95):
            parts.append(cyl(c, PM["crane_yellow"], 0.28, 0.55, (rx_rob, ry_rob, 0.55), segs=12))
            parts.append(cyl(c, PM["crane_yellow"], 0.14, 1.35, (rx_rob, ry_rob * 0.85, 1.35), rot=(-0.45 * (-1 if ry_rob > 0 else 1), 0, 0), segs=10))
            parts.append(cyl(c, PM["crane_yellow"], 0.10, 1.15, (rx_rob, ry_rob * 0.55, 1.85), rot=(-1.1 * (-1 if ry_rob > 0 else 1), 0, 0), segs=10))
            parts.append(sphere(c, M["cyan_glow"], 0.09, (rx_rob, ry_rob * 0.35, 1.45), segs=8))  # Welding spark arc!
    created.append(join_asset(root, "Giant_Car_Assembly_Robot_Plant", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Giant_Car_Assembly_Robot_Plant", "pack": "22_factories_railway_tracks.blend", "category": "mega_factories", "keywords": ["car factory", "auto plant", "robot factory", "assembly line", "automobile", "factory"]})

    # 8. MASSIVE CEMENT ROTARY KILN, PREHEATER CYCLONE TOWER & TWIN SILOS
    c = make_col("Massive_Cement_Rotary_Kiln_Plant", root)
    parts = [
        box(c, PM["cement_grey"], (18.5, 13.5, 0.28), (0, 0, 0.14)),
        # 5-Story Preheater Cyclone Steel Frame Tower (-X=-5.5)
        box(c, PM["steel_truss"], (3.4, 3.4, 8.8), (-5.5, 0, 4.68), bevel=0.04),
    ]
    parts.extend(_truss_span(c, PM["steel_truss"], (-5.5, 0, 0.3), (-5.5, 0, 9.6), width=3.8, height=3.8, bays=5))
    # Huge Inclined Steel ROTARY KILN Drum resting on 3 Concrete Support Roller Piers!
    parts.append(cyl(c, PM["corrugated_tin"], 0.92, 8.8, (-0.4, 0, 2.35), rot=(0, math.radians(82), 0), segs=22))
    for kx in (-3.2, -0.4, 2.4):
        kz = 2.35 + (kx + 0.4) * (-0.14)
        parts.append(cyl(c, PM["steel_truss"], 1.04, 0.24, (kx, 0, kz), rot=(0, math.radians(82), 0), segs=22))
        parts.append(box(c, PM["cement_grey"], (0.75, 2.3, kz - 0.55), (kx, 0, (kz - 0.55) * 0.5), bevel=0.03))
    # Clinker Cooler Shed -> Inclined Conveyor Bridge -> Twin Tall Concrete Cement Silos!
    parts.append(box(c, PM["armor_olive"], (3.2, 2.8, 2.2), (4.6, 0, 1.38), bevel=0.03))
    parts.extend(_conveyor_gallery(c, M, PM, (4.8, 0.0, 2.6), (6.4, 2.8, 7.8), width=0.72))
    for sy in (-2.4, 2.4):
        parts.append(cyl(c, PM["cement_grey"], 1.65, 7.6, (6.4, sy, 4.08), segs=20))
        parts.append(cone(c, PM["steel_truss"], 1.72, 0.35, 0.65, (6.4, sy, 8.2), segs=20))
    parts.extend(_striped_chimney(c, M["white_paint"], PM["hazard_red"], loc=(-6.5, -3.5, 0.28), r_bot=0.58, r_top=0.35, height=9.8))
    created.append(join_asset(root, "Massive_Cement_Rotary_Kiln_Plant", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Massive_Cement_Rotary_Kiln_Plant", "pack": "22_factories_railway_tracks.blend", "category": "mega_factories", "keywords": ["cement factory", "rotary kiln", "silos", "concrete plant", "crusher", "factory"]})

    # 9. MEGA THERMAL POWER PLANT (HYPERBOLIC COOLING TOWERS, TRIPLE CHIMNEYS & SWITCHYARD)
    c = make_col("Mega_Thermal_Power_Plant_Station", root)
    parts = [
        box(c, PM["cement_grey"], (19.0, 15.5, 0.28), (0, 0, 0.14)),
        # Giant Boiler & Turbine Generator Hall in Center
        box(c, PM["navy_hull"], (7.8, 6.2, 4.8), (0, -1.5, 2.68), bevel=0.04),
        box(c, PM["corrugated_tin"], (5.2, 4.6, 3.2), (0, -5.2, 1.88), bevel=0.04),
    ]
    # Twin Giant Hyperbolic Cooling Towers releasing white steam on Left!
    parts.extend(_hyperbolic_cooling_tower(c, PM["cement_grey"], PM["steam_plume"], loc=(-6.2, -2.5, 0.28), r_bot=2.1, r_waist=1.28, r_top=1.55, height=7.4))
    parts.extend(_hyperbolic_cooling_tower(c, PM["cement_grey"], PM["steam_plume"], loc=(-6.2,  3.2, 0.28), r_bot=1.9, r_waist=1.18, r_top=1.42, height=6.6))
    # Triple 10m Red-White Striped Smokestacks Behind Boiler Hall!
    for cx_s in (-2.2, 0.2, 2.6):
        parts.extend(_striped_chimney(c, M["white_paint"], PM["hazard_red"], loc=(cx_s, 3.8, 0.28), r_bot=0.62, r_top=0.36, height=10.2))
    # Coal Conveyor Feeding Boiler + High-Voltage Switchyard Transformers & Pylons on Right!
    parts.extend(_conveyor_gallery(c, M, PM, (6.5, 4.5, 0.6), (2.2, 0.5, 4.8), width=0.72))
    parts.append(sphere(c, PM["coal_pile"], 2.4, (6.8, 4.8, 0.35), scale=(1.3, 1.1, 0.55), segs=12, displace=0.3))
    for tx in (5.6, 7.6):
        parts.append(box(c, PM["steel_truss"], (1.1, 1.1, 1.4), (tx, -3.5, 0.98), bevel=0.03))
        parts.extend(_truss_span(c, PM["steel_truss"], (tx, -3.5, 1.65), (tx, -3.5, 5.4), width=0.45, height=0.45, bays=4))
    created.append(join_asset(root, "Mega_Thermal_Power_Plant_Station", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mega_Thermal_Power_Plant_Station", "pack": "22_factories_railway_tracks.blend", "category": "mega_factories", "keywords": ["power plant", "thermal power", "cooling tower", "electricity", "chimney", "factory", "bijli ghar"]})

    # 10. CLEAN PHARMA, FOOD & BEVERAGE STAINLESS SILO FACTORY
    c = make_col("Clean_Pharma_Food_Silo_Factory", root)
    parts = [
        box(c, PM["cement_grey"], (17.5, 14.0, 0.26), (0, 0, 0.13)),
        box(c, PM["aero_white"], (10.5, 8.2, 3.8), (-2.2, 0.5, 2.16), bevel=0.06),
        box(c, PM["pipe_blue"],  (10.6, 8.3, 0.45), (-2.2, 0.5, 3.88)),
        box(c, PM["dark_glass"], (8.2, 0.16, 1.35), (-2.2, -3.65, 2.15)),
    ]
    # Solar Panel Roof Arrays & HVAC Rooftop Chillers!
    for sx in (-5.2, -2.2, 0.8):
        for sy in (-1.5, 2.0):
            parts.append(box(c, PM["solar_cell"], (2.2, 2.6, 0.08), (sx, sy, 4.35), rot=(0.25, 0, 0)))
    # Gleaming Stainless-Steel Food/Pharma Fermentation Silo Battery (+X=5.4) + Overhead Pipe Bridge!
    for sy in (-2.4, 0.2, 2.8):
        parts.append(cyl(c, PM["stainless"], 1.12, 5.2, (5.4, sy, 2.85), segs=20))
        parts.append(cone(c, PM["stainless"], 1.12, 0.20, 0.65, (5.4, sy, 5.75), segs=20))
    parts.extend(_truss_span(c, PM["stainless"], (2.8, 0.2, 4.1), (5.4, 0.2, 4.1), width=0.55, height=0.45, bays=3))
    # Truck Loading Dock Bays w/ Rolling Doors in Front
    for dx in (-4.8, -2.4, 0.0):
        parts.append(box(c, PM["steel_truss"], (1.6, 0.18, 1.9), (dx, -3.65, 1.25)))
    created.append(join_asset(root, "Clean_Pharma_Food_Silo_Factory", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Clean_Pharma_Food_Silo_Factory", "pack": "22_factories_railway_tracks.blend", "category": "mega_factories", "keywords": ["pharma factory", "food factory", "dairy plant", "textile", "cleanroom", "stainless silos", "solar factory"]})

    # 11. GIANT SHIPYARD DRYDOCK & GOLIATH GANTRY CRANE FOUNDRY
    c = make_col("Giant_Shipyard_Goliath_Crane_Foundry", root)
    parts = [
        box(c, PM["cement_grey"], (18.0, 16.0, 0.26), (0, 0, 0.13)),
        # Flooded/Graving Drydock Channel carrying massive orange-primed steel Ship Hull Section!
        box(c, PM["ocean_deep"], (5.2, 13.5, 0.22), (0, 0, 0.18)),
        loft_tube_mesh(c, PM["pipe_orange"], "ShipHullUnderBuild", [
            {"pos": (0, -5.2, 0.65), "rx": 0.15, "ry": 0.65},
            {"pos": (0, -3.2, 0.78), "rx": 1.45, "ry": 0.85},
            {"pos": (0,  3.2, 0.78), "rx": 1.65, "ry": 0.85},
            {"pos": (0,  5.2, 0.78), "rx": 1.15, "ry": 0.85},
        ], n_seg=10),
        # Assembly Fabrication Workshop on Left
        box(c, PM["navy_hull"], (4.2, 10.2, 4.2), (-6.2, 0.5, 2.38), bevel=0.04),
    ]
    # Towering Yellow GOLIATH PORTAL GANTRY CRANE spanning the drydock!
    for sx in (-4.4, 4.4):
        parts.extend(_truss_span(c, PM["crane_yellow"], (sx, -1.8, 0.25), (sx, -0.5, 8.6), width=0.55, height=0.55, bays=6))
        parts.extend(_truss_span(c, PM["crane_yellow"], (sx,  1.2, 0.25), (sx, -0.2, 8.6), width=0.55, height=0.55, bays=6))
    parts.append(box(c, PM["crane_yellow"], (11.2, 1.35, 1.15), (0, -0.4, 8.85), bevel=0.05))
    parts.append(box(c, PM["knurled_poly"], (1.6, 1.5, 0.55), (0.8, -0.4, 8.15)))  # Trolley hoist cab!
    parts.append(cyl(c, M["steel"], 0.03, 4.6, (0.8, -0.4, 5.65), segs=6))
    created.append(join_asset(root, "Giant_Shipyard_Goliath_Crane_Foundry", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Giant_Shipyard_Goliath_Crane_Foundry", "pack": "22_factories_railway_tracks.blend", "category": "mega_factories", "keywords": ["shipyard", "goliath crane", "drydock", "heavy machinery", "gantry crane", "factory"]})

    # 12. MEGA FERTILIZER, PAPER & EFFLUENT CLARIFIER MILL
    c = make_col("Mega_Fertilizer_Paper_Clarifier_Mill", root)
    parts = [
        box(c, PM["cement_grey"], (18.5, 15.0, 0.26), (0, 0, 0.13)),
        box(c, M["pbr_fort_wall"], (6.8, 9.2, 3.6), (-4.6, -0.5, 2.08), bevel=0.04),
        _corrugated_shed_roof(c, PM["corrugated_tin"], "MillShedRoof", width=7.2, length=9.5, z_base=3.95, arch_h=0.65, waves=22),
    ]
    parts[-1].location = (-4.6, -0.5, 0.0)
    # 3 Vertical Chemical Digester Towers + Bagging Conveyor Bridge + Twin Circular Effluent Clarifier Pools!
    for dy in (-3.2, 0.0, 3.2):
        parts.append(cyl(c, PM["stainless"], 0.95, 6.2, (-0.2, dy, 3.38), segs=16))
        parts.append(sphere(c, PM["stainless"], 0.95, (-0.2, dy, 6.48), segs=12))
    parts.extend(_conveyor_gallery(c, M, PM, (-4.2, 2.5, 3.2), (1.8, 5.2, 1.4), width=0.65))
    for cy_pool in (-3.0, 3.0):
        parts.append(cyl(c, PM["cement_grey"], 2.35, 0.85, (4.8, cy_pool, 0.68), segs=24))
        parts.append(cyl(c, M["pbr_water_stream"], 2.15, 0.12, (4.8, cy_pool, 1.04), segs=24))
        parts.extend(_truss_span(c, PM["steel_truss"], (4.8, cy_pool, 1.25), (6.9, cy_pool, 1.25), width=0.35, height=0.28, bays=4))
    parts.extend(_striped_chimney(c, M["white_paint"], PM["hazard_red"], loc=(-6.8, 3.8, 0.28), r_bot=0.65, r_top=0.38, height=9.6))
    created.append(join_asset(root, "Mega_Fertilizer_Paper_Clarifier_Mill", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mega_Fertilizer_Paper_Clarifier_Mill", "pack": "22_factories_railway_tracks.blend", "category": "mega_factories", "keywords": ["paper mill", "fertilizer factory", "chemical factory", "clarifier tank", "digester", "factory"]})

    render_pack_preview_grid("22_factories_railway_tracks", created, os.path.join(PREV_DIR, "preview_22_factories_tracks.jpg"), cols_n=4, max_items=12)
    save_catalog_entries("22_factories_railway_tracks", entries)
    out_b = os.path.join(PACKS_DIR, "22_factories_railway_tracks.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 22 SAVED: {out_b} ({len(created)} railway tracks & mega factories)")


if __name__ == "__main__":
    build_pack()
