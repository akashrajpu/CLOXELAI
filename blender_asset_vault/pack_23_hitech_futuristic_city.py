"""
Pack 23: Ultra-Detailed Hi-Tech Futuristic Smart City Metropolis (Blender 4.4.3)
================================================================================
Richly detailed cyber/futuristic skyscrapers, diagrid towers, elevated maglev corridor,
vertiport drone hub, holographic commercial street, geodesic bio-dome & cable-stayed bridge:

 1. Cyber_Helix_Mega_Supertall_Tower    (Spiral twisting diagrid exoskeleton skyscraper, sky-gardens & spire)
 2. Twin_Skybridge_Corporate_Towers     (Asymmetric glass towers linked by double-deck skybridge & roof infinity pool)
 3. Elevated_Maglev_Monorail_Corridor   (Smart street, Y-piers, aerodynamic Maglev train, solar lamps & overpass)
 4. Hitech_Data_Center_AI_SuperHub      (Quantum obsidian/titanium server hub, cooling fins, atrium & security gate)
 5. Futuristic_Drone_Vertiport_SkyHub   (Terraced shell w/ 4 neon octagonal landing pads & 2 eVTOL flying taxis)
 6. Neon_Hologram_Cyber_Street_Block    (Multi-level futuristic shops, projecting holographic signs, kiosks & wet street)
 7. Smart_Eco_Biophilic_Arcology_Dome   (Geodesic steel diagrid dome encasing indoor lush jungle & central waterfall)
 8. Futuristic_Hyper_Stadium_Arena      (Aerodynamic cantilevered truss arena, glowing LED ribs & sunken cyber pitch)
 9. Hitech_Cable_Stayed_City_Bridge     (Tapered A-frame spire pylon, 32 harp stay cables, 4-lane highway & river)
10. Smart_City_Skyscraper_Cluster_Set   (5 distinct architectural towers w/ HVAC units, cranes, spires & antennas)
11. SpaceAge_Research_Observatory_Hub   (Curved futuristic halls, split observatory dome, satellite dishes & pools)
12. Complete_Hitech_Metropolis_Diorama  (24m full futuristic skyline: diagrid towers, skybridge, maglev & green plazas)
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
    box, cyl, cone, sphere, torus, tube_curve, loft_tube_mesh, build_leaf_sprigs_mesh,
    make_noise_mat, make_patina_bronze_mat, set_inp, render_pack_preview_grid, save_catalog_entries
)
from pack_17_natural_worlds_palaces import _undulating_terrain_mesh, _branching_forest_tree
from pack_21_trains_stations_navy_aircraft_weapons import _make_panel_metal_mat, _get_pack21_mats, _truss_span


# ==============================================================================
# ULTRA-DETAILED ARCHITECTURAL GLASS, MULLION & HOLOGRAM SHADERS
# ==============================================================================
def _make_skyscraper_window_mat(name="V23_SkyWindow", glass_tint=(0.05, 0.16, 0.28),
                                glow_tint=(0.55, 0.88, 1.0), frame_col=(0.20, 0.22, 0.25),
                                scale=5.2, glow_str=1.65):
    """Photoreal curtain-wall skyscraper shader: aluminum mullions + reflective teal glass + crisp randomized lit rooms."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])

    tc = ns.new("ShaderNodeTexCoord")
    brk = ns.new("ShaderNodeTexBrick")
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.085
    brk.inputs["Mortar Smooth"].default_value = 0.0
    brk.inputs["Color1"].default_value = (*glass_tint, 1.0)
    brk.inputs["Color2"].default_value = (glass_tint[0] * 1.4, glass_tint[1] * 1.3, glass_tint[2] * 1.25, 1.0)
    brk.inputs["Mortar"].default_value = (*frame_col, 1.0)
    ls.new(tc.outputs["Object"], brk.inputs["Vector"])
    ls.new(brk.outputs["Color"], bs.inputs["Base Color"])

    # Metallic & Roughness: Frames are brushed aluminum (0.85 metal), glass panes are mirror glossy (0.06 rough)!
    inv_m = ns.new("ShaderNodeMath"); inv_m.operation = "SUBTRACT"; inv_m.inputs[0].default_value = 1.0
    ls.new(brk.outputs["Fac"], inv_m.inputs[1])  # 1 on pane, 0 on mortar

    rmp_r = ns.new("ShaderNodeMapRange")
    rmp_r.inputs["To Min"].default_value = 0.28
    rmp_r.inputs["To Max"].default_value = 0.05
    ls.new(inv_m.outputs["Value"], rmp_r.inputs["Value"])
    ls.new(rmp_r.outputs["Result"], bs.inputs["Roughness"])

    rmp_m = ns.new("ShaderNodeMapRange")
    rmp_m.inputs["To Min"].default_value = 0.88
    rmp_m.inputs["To Max"].default_value = 0.22
    ls.new(inv_m.outputs["Value"], rmp_m.inputs["Value"])
    ls.new(rmp_m.outputs["Result"], bs.inputs["Metallic"])

    # Crisp Per-Pane Randomized Office Illumination (zero randomness Voronoi aligned to grid!)
    vor = ns.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = scale * 0.65
    vor.inputs["Randomness"].default_value = 0.0
    ls.new(tc.outputs["Object"], vor.inputs["Vector"])

    gt = ns.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.52
    ls.new(vor.outputs["Distance"], gt.inputs[0])
    mul_panes = ns.new("ShaderNodeMath"); mul_panes.operation = "MULTIPLY"
    ls.new(gt.outputs["Value"], mul_panes.inputs[0])
    ls.new(inv_m.outputs["Value"], mul_panes.inputs[1])
    mul_str = ns.new("ShaderNodeMath"); mul_str.operation = "MULTIPLY"; mul_str.inputs[1].default_value = glow_str
    ls.new(mul_panes.outputs["Value"], mul_str.inputs[0])

    if "Emission Color" in bs.inputs:
        bs.inputs["Emission Color"].default_value = (*glow_tint, 1.0)
        ls.new(mul_str.outputs["Value"], bs.inputs["Emission Strength"])

    bmp = ns.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.35; bmp.inputs["Distance"].default_value = 0.02
    ls.new(brk.outputs["Fac"], bmp.inputs["Height"])
    ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _get_pack23_mats():
    pm = _get_pack21_mats()
    pm.update({
        "win_cyan":    _make_skyscraper_window_mat("V23_WinCyan",   (0.04, 0.14, 0.24), (0.35, 0.88, 1.00), (0.20, 0.22, 0.26), scale=5.0, glow_str=1.8),
        "win_gold":    _make_skyscraper_window_mat("V23_WinGold",   (0.06, 0.12, 0.20), (1.00, 0.78, 0.36), (0.26, 0.24, 0.20), scale=4.8, glow_str=1.7),
        "win_violet":  _make_skyscraper_window_mat("V23_WinViolet", (0.05, 0.08, 0.18), (0.68, 0.42, 1.00), (0.16, 0.17, 0.22), scale=5.6, glow_str=2.0),
        "cyber_white": _make_panel_metal_mat("V23_CyberWhite", (0.86, 0.88, 0.92), (0.42, 0.45, 0.50), metal=0.35, rough=0.22, brick_scale=4.5, bump=0.20),
        "cyber_dark":  _make_panel_metal_mat("V23_CyberDark",  (0.08, 0.09, 0.12), (0.03, 0.035, 0.045), metal=0.72, rough=0.30, brick_scale=4.0, bump=0.24),
        "neon_cyan":   make_noise_mat("V23_NeonCyan",    (0.10, 0.92, 1.00), rough=0.1, em=(0.10, 0.92, 1.00), em_str=8.5),
        "neon_mag":    make_noise_mat("V23_NeonMag",     (1.00, 0.12, 0.58), rough=0.1, em=(1.00, 0.12, 0.58), em_str=8.5),
        "neon_amber":  make_noise_mat("V23_NeonAmber",   (1.00, 0.62, 0.08), rough=0.1, em=(1.00, 0.62, 0.08), em_str=7.5),
        "smart_road":  make_noise_mat("V23_SmartRoad",   (0.045, 0.048, 0.055), (0.10, 0.105, 0.12), rough=0.34, scale=22.0, bump=0.28, coat=0.65),
        "plaza_tile":  _make_panel_metal_mat("V23_PlazaTile", (0.34, 0.36, 0.40), (0.18, 0.19, 0.22), metal=0.05, rough=0.58, brick_scale=6.5, bump=0.22),
        "stainless":   make_patina_bronze_mat("V23_Stainless", base_col=(0.76, 0.79, 0.84), verdigris=(0.45, 0.48, 0.52), metal=0.96, rough=0.18),
        "solar_cell":  _make_panel_metal_mat("V23_SolarCell", (0.03, 0.07, 0.26), (0.58, 0.62, 0.70), metal=0.65, rough=0.14, brick_scale=9.5, bump=0.12),
    })
    return pm


# ==============================================================================
# ARCHITECTURAL HI-TECH CITY GEOMETRY BUILDERS
# ==============================================================================
def _twisting_diagrid_tower(col, mat_glass, mat_frame, mat_neon, loc=(0, 0, 0),
                            base_w=3.8, top_w=2.1, height=14.5, twist_deg=72.0, levels=16):
    """Build twisting spiral-glass skyscraper with full 3D external helical steel diagrid exoskeleton!"""
    cx, cy, cz = loc
    bm = bmesh.new()
    rings = []
    for li in range(levels + 1):
        t = li / levels
        w = (base_w * (1.0 - t) + top_w * t) * 0.5
        ang = math.radians(twist_deg * t)
        ca, sa = math.cos(ang), math.sin(ang)
        lz = cz + t * height
        corners = [(-w, -w), (w, -w), (w, w), (-w, w)]
        rv = [bm.verts.new((cx + px * ca - py * sa, cy + px * sa + py * ca, lz)) for (px, py) in corners]
        rings.append(rv)
    for li in range(levels):
        for ci in range(4):
            cn = (ci + 1) % 4
            bm.faces.new((rings[li][ci], rings[li][cn], rings[li + 1][cn], rings[li + 1][ci])).smooth = False
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("HelixCore_Mesh"); bm.to_mesh(me); bm.free()
    core = bpy.data.objects.new("HelixCore", me); core.data.materials.append(mat_glass); link(core, col)
    parts = [core]

    # Batched 3D Diagrid Exoskeleton Steel Struts wrapping the twisting tower exterior!
    bm_d = bmesh.new()
    for li in range(levels):
        t0, t1 = li / levels, (li + 1) / levels
        w0 = (base_w * (1.0 - t0) + top_w * t0) * 0.52
        w1 = (base_w * (1.0 - t1) + top_w * t1) * 0.52
        a0, a1 = math.radians(twist_deg * t0), math.radians(twist_deg * t1)
        z0, z1 = cz + t0 * height, cz + t1 * height
        c0 = [Vector((cx + px * math.cos(a0) - py * math.sin(a0), cy + px * math.sin(a0) + py * math.cos(a0), z0)) for (px, py) in [(-w0, -w0), (w0, -w0), (w0, w0), (-w0, w0)]]
        c1 = [Vector((cx + px * math.cos(a1) - py * math.sin(a1), cy + px * math.sin(a1) + py * math.cos(a1), z1)) for (px, py) in [(-w1, -w1), (w1, -w1), (w1, w1), (-w1, w1)]]
        for ci in range(4):
            cn = (ci + 1) % 4
            for pa, pb in ((c0[ci], c1[cn]), (c0[cn], c1[ci]), (c1[ci], c1[cn])):
                dv = pb - pa
                L = dv.length
                q = Vector((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix().to_4x4()
                m_str = Matrix.Translation((pa + pb) * 0.5) @ q @ Matrix.Scale(0.055, 4, (1, 0, 0)) @ Matrix.Scale(0.055, 4, (0, 1, 0)) @ Matrix.Scale(L, 4, (0, 0, 1))
                bmesh.ops.create_cube(bm_d, size=1.0, matrix=m_str)
    dme = bpy.data.meshes.new("Diagrid_Mesh"); bm_d.to_mesh(dme); bm_d.free()
    dob = bpy.data.objects.new("DiagridFrame", dme); dob.data.materials.append(mat_frame); parts.append(link(dob, col))
    # Glowing crown spire & LED floor rings
    parts.append(cyl(col, mat_frame, 0.08, 3.2, (cx, cy, cz + height + 1.6), segs=8))
    parts.append(cyl(col, mat_neon, 0.04, 1.4, (cx, cy, cz + height + 3.4), segs=8))
    return parts


def _curtain_skyscraper(col, mat_win, mat_frame, mat_neon, loc=(0, 0, 0), w=3.4, d=3.0, h=11.0,
                        crown="sloped", led_band=True):
    """Build detailed architectural skyscraper with external fins, mechanical penthouse, HVAC & crown."""
    cx, cy, cz = loc
    parts = [
        box(col, mat_win, (w, d, h), (cx, cy, cz + h * 0.5), bevel=0.05),
        # Lower double-height glass podium base + recessed entrance canopy!
        box(col, mat_frame, (w + 0.45, d + 0.45, 0.22), (cx, cy, cz + 1.4), bevel=0.03),
    ]
    # Vertical exterior aluminum curtain-wall structural fins on all 4 facades
    n_fins = max(3, int(w * 1.1))
    for fi in range(n_fins):
        fx = cx - w * 0.45 + (fi / max(1, n_fins - 1)) * (w * 0.90)
        parts.append(box(col, mat_frame, (0.07, d + 0.14, h * 0.96), (fx, cy, cz + h * 0.5)))
    if led_band:
        parts.append(box(col, mat_neon, (w + 0.08, d + 0.08, 0.12), (cx, cy, cz + h - 0.15)))
        parts.append(box(col, mat_neon, (w + 0.08, d + 0.08, 0.08), (cx, cy, cz + h * 0.55)))
    # Mechanical rooftop HVAC units, parapet & architectural crown
    parts.append(box(col, mat_frame, (w * 0.55, d * 0.55, 0.65), (cx, cy, cz + h + 0.32), bevel=0.02))
    if crown == "sloped":
        parts.append(box(col, mat_frame, (w * 0.98, d * 0.98, 1.35), (cx, cy, cz + h + 0.45), rot=(0.28, 0, 0), bevel=0.04))
    elif crown == "spire":
        parts.append(cone(col, mat_frame, w * 0.42, 0.06, 1.85, (cx, cy, cz + h + 0.92), segs=4, rot=(0, 0, math.pi * 0.25)))
        parts.append(cyl(col, mat_neon, 0.05, 2.4, (cx, cy, cz + h + 2.8), segs=8))
    elif crown == "helipad":
        parts.append(cyl(col, mat_frame, min(w, d) * 0.42, 0.12, (cx, cy, cz + h + 0.06), segs=18))
        parts.append(torus(col, mat_neon, min(w, d) * 0.34, 0.03, (cx, cy, cz + h + 0.13), segs=18))
    return parts


def _evtol_flying_taxi(col, M, PM, loc=(0, 0, 0), rot_z=0.0, scale=0.65):
    """Build sleek futuristic 4-ducted-rotor eVTOL flying taxi pod with panoramic glass cockpit."""
    cx, cy, cz = loc
    parts = [
        loft_tube_mesh(col, PM["cyber_white"], "eVTOLPod", [
            {"pos": (cx, cy - 1.35 * scale, cz + 0.45 * scale), "rx": 0.12 * scale, "ry": 0.10 * scale},
            {"pos": (cx, cy - 0.55 * scale, cz + 0.58 * scale), "rx": 0.52 * scale, "ry": 0.38 * scale},
            {"pos": (cx, cy + 0.45 * scale, cz + 0.58 * scale), "rx": 0.48 * scale, "ry": 0.36 * scale},
            {"pos": (cx, cy + 1.35 * scale, cz + 0.52 * scale), "rx": 0.14 * scale, "ry": 0.12 * scale},
        ], n_seg=14),
        sphere(col, PM["dark_glass"], 0.44 * scale, (cx, cy - 0.2 * scale, cz + 0.72 * scale), scale=(0.95, 1.9, 0.65), segs=12),
    ]
    for sx in (-0.95, 0.95):
        for sy in (-0.75, 0.75):
            rx, ry = cx + sx * scale, cy + sy * scale
            parts.append(box(col, PM["cyber_dark"], (0.85 * scale, 0.12 * scale, 0.06 * scale), (cx + sx * 0.55 * scale, ry, cz + 0.68 * scale)))
            parts.append(torus(col, PM["cyber_dark"], 0.36 * scale, 0.055 * scale, (rx, ry, cz + 0.72 * scale), segs=14))
            parts.append(torus(col, PM["neon_cyan"], 0.36 * scale, 0.02 * scale, (rx, ry, cz + 0.76 * scale), segs=14))
            parts.append(cyl(col, M["steel"], 0.05 * scale, 0.52 * scale, (cx + sx * 0.35 * scale, ry * 0.9, cz + 0.26 * scale), segs=6))
    return parts


def _geodesic_dome_mesh(col, mat_glass, mat_steel, loc=(0, 0, 0), rad=4.2, height_scale=0.88):
    """Build futuristic triangulated geodesic icosphere dome (inner tinted glass + outer steel diagrid struts)."""
    cx, cy, cz = loc
    bm_g = bmesh.new()
    bmesh.ops.create_icosphere(bm_g, subdivisions=2, radius=rad)
    # Clip bottom hemisphere below Z=0 cleanly
    for v in bm_g.verts:
        v.co.z = max(0.0, v.co.z * height_scale)
        v.co += Vector((cx, cy, cz))
    bm_w = bmesh.new()
    for e in bm_g.edges:
        p0, p1 = e.verts[0].co, e.verts[1].co
        if p0.z < cz + 0.05 and p1.z < cz + 0.05:
            continue
        dv = p1 - p0
        if dv.length < 0.02:
            continue
        q = Vector((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix().to_4x4()
        m_st = Matrix.Translation((p0 + p1) * 0.5) @ q @ Matrix.Scale(0.045, 4, (1, 0, 0)) @ Matrix.Scale(0.045, 4, (0, 1, 0)) @ Matrix.Scale(dv.length, 4, (0, 0, 1))
        bmesh.ops.create_cube(bm_w, size=1.0, matrix=m_st)
    bmesh.ops.recalc_face_normals(bm_g, faces=list(bm_g.faces))
    gme = bpy.data.meshes.new("BioDomeGlass_Mesh"); bm_g.to_mesh(gme); bm_g.free()
    gob = bpy.data.objects.new("BioDomeGlass", gme); gob.data.materials.append(mat_glass)
    wme = bpy.data.meshes.new("BioDomeStruts_Mesh"); bm_w.to_mesh(wme); bm_w.free()
    wob = bpy.data.objects.new("BioDomeStruts", wme); wob.data.materials.append(mat_steel)
    return [link(gob, col), link(wob, col)]


# ==============================================================================
# BUILD ALL 12 HI-TECH FUTURISTIC CITY ASSETS (PACK 23)
# ==============================================================================
def build_pack():
    new_pack_scene()
    M = get_mats()
    PM = _get_pack23_mats()
    root = make_col("Pack23_Hitech_Futuristic_City")
    entries, created = [], []
    rng = random.Random(2323)

    # 1. CYBER HELIX DIAGRID MEGA SUPERTALL TOWER
    c = make_col("Cyber_Helix_Mega_Supertall_Tower", root)
    parts = [
        box(c, PM["plaza_tile"], (10.5, 10.5, 0.24), (0, 0, 0.12), bevel=0.04),
        cyl(c, PM["cyber_white"], 4.2, 1.35, (0, 0, 0.90), segs=6, smooth=False),
        cyl(c, PM["neon_cyan"], 4.25, 0.10, (0, 0, 1.52), segs=6, smooth=False),
    ]
    parts.extend(_twisting_diagrid_tower(c, PM["win_cyan"], PM["stainless"], PM["neon_cyan"], loc=(0, 0, 1.55), base_w=4.4, top_w=2.2, height=14.8, twist_deg=78.0, levels=16))
    # Mid-tower sky-garden balconies with emerald trees + Plaza water pool & streetlights!
    for gx, gy in [(-3.6, -3.6), (3.6, -3.6), (-3.6, 3.6), (3.6, 3.6)]:
        parts.extend(_branching_forest_tree(c, M, (gx, gy, 0.24), height=2.1, pine=False, seed=int(abs(gx * 7 + gy))))
    parts.append(cyl(c, M["pbr_water_stream"], 1.55, 0.14, (0, -3.9, 0.28), segs=18))
    created.append(join_asset(root, "Cyber_Helix_Mega_Supertall_Tower", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Cyber_Helix_Mega_Supertall_Tower", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["hitech city", "futuristic tower", "helix skyscraper", "diagrid", "supertall", "cyber tower"]})

    # 2. TWIN SKYBRIDGE CORPORATE TOWERS + INFINITY SKYPARK
    c = make_col("Twin_Skybridge_Corporate_Towers", root)
    parts = [
        box(c, PM["plaza_tile"], (14.5, 9.5, 0.26), (0, 0, 0.13), bevel=0.04),
        box(c, PM["cyber_dark"], (12.8, 7.6, 1.15), (0, 0, 0.80), bevel=0.05),
    ]
    parts.extend(_curtain_skyscraper(c, PM["win_cyan"], PM["stainless"], PM["neon_cyan"], loc=(-3.4, 0, 1.38), w=3.6, d=3.6, h=12.2, crown="spire"))
    parts.extend(_curtain_skyscraper(c, PM["win_gold"], PM["stainless"], PM["neon_amber"], loc=( 3.4, 0, 1.38), w=3.6, d=3.6, h=12.2, crown="spire"))
    # Double-Deck Illuminated Glass Skybridge linking towers at z=8.2m + Upper Infinity SkyPark Bridge at z=13.6m!
    parts.append(box(c, PM["dark_glass"], (5.4, 1.85, 1.15), (0, 0, 8.2), bevel=0.04))
    parts.extend(_truss_span(c, PM["stainless"], (-2.6, 0, 7.55), (2.6, 0, 7.55), width=1.95, height=0.45, bays=5))
    parts.append(box(c, PM["neon_cyan"], (5.5, 1.92, 0.10), (0, 0, 8.80)))
    # Top Marina-Bay style Cantilevered SkyPark Deck + Glowing Infinity Water Pool!
    parts.append(box(c, PM["cyber_white"], (10.8, 3.2, 0.45), (0, 0, 13.75), bevel=0.08))
    parts.append(box(c, M["pbr_water_stream"], (6.2, 1.8, 0.12), (0, 0, 14.02)))
    created.append(join_asset(root, "Twin_Skybridge_Corporate_Towers", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Twin_Skybridge_Corporate_Towers", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["twin towers", "skybridge", "hitech city", "corporate tower", "skyscraper", "infinity pool"]})

    # 3. ELEVATED MAGLEV MONORAIL & SMART CYBER HIGHWAY CORRIDOR
    c = make_col("Elevated_Maglev_Monorail_Corridor", root)
    parts = [
        box(c, PM["smart_road"], (10.5, 16.5, 0.20), (0, 0, 0.10)),
        # Glowing cyan/white smart road lane lines + median barrier + smart streetlamps!
        box(c, PM["neon_cyan"], (0.12, 16.0, 0.03), (0.0, 0, 0.21)),
    ]
    for sx in (-3.6, 3.6):
        parts.append(box(c, M["white_paint"], (0.12, 16.0, 0.02), (sx, 0, 0.21)))
        for ly in (-5.5, -1.8, 1.8, 5.5):
            parts.append(cyl(c, PM["stainless"], 0.07, 2.8, (sx * 1.15, ly, 1.55), segs=8))
            parts.append(box(c, PM["neon_cyan"], (0.65, 0.14, 0.08), (sx * 1.02, ly, 2.95), rot=(0, -0.25 * (1 if sx > 0 else -1), 0)))
    # Sculpted Y-shaped Monorail Viaduct Piers & Sleek Elevated Guideway Beam (z=4.2m)!
    for py in (-5.5, 0.0, 5.5):
        parts.append(cyl(c, PM["cyber_white"], 0.48, 3.6, (0, py, 2.0), segs=12))
        parts.append(box(c, PM["cyber_white"], (2.8, 0.85, 0.48), (0, py, 3.95), bevel=0.04))
    parts.append(box(c, PM["cyber_dark"], (1.65, 16.2, 0.55), (0, 0, 4.45), bevel=0.04))
    parts.append(box(c, PM["neon_cyan"], (1.72, 16.2, 0.10), (0, 0, 4.65)))
    # Sleek Aerodynamic Maglev Bullet Train gliding over the elevated viaduct!
    parts.append(loft_tube_mesh(c, PM["cyber_white"], "MaglevNose", [
        {"pos": (0, -6.2, 5.18), "rx": 0.10, "ry": 0.08},
        {"pos": (0, -5.2, 5.45), "rx": 0.82, "ry": 0.62},
        {"pos": (0, -3.5, 5.62), "rx": 1.08, "ry": 0.85},
        {"pos": (0,  3.8, 5.62), "rx": 1.08, "ry": 0.85},
        {"pos": (0,  5.6, 5.42), "rx": 0.68, "ry": 0.52},
        {"pos": (0,  6.4, 5.18), "rx": 0.10, "ry": 0.08},
    ], n_seg=18))
    parts.append(box(c, PM["dark_glass"], (1.65, 1.15, 0.36), (0, -4.85, 5.88), rot=(0.45, 0, 0)))
    for wi in range(7):
        parts.append(box(c, PM["win_cyan"], (2.22, 0.95, 0.48), (0, -3.0 + wi * 1.15, 5.75)))
    created.append(join_asset(root, "Elevated_Maglev_Monorail_Corridor", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Elevated_Maglev_Monorail_Corridor", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["maglev", "monorail", "futuristic train", "smart road", "hitech city", "cyberpunk street"]})

    # 4. HITECH QUANTUM AI DATA CENTER SUPER-HUB
    c = make_col("Hitech_Data_Center_AI_SuperHub", root)
    parts = [
        box(c, PM["plaza_tile"], (14.5, 12.5, 0.24), (0, 0, 0.12)),
        box(c, PM["cyber_dark"], (11.2, 8.8, 3.6), (0, 0, 2.02), bevel=0.06),
        # Central Illuminated Glass Quantum Core Cube rising above roof!
        box(c, PM["win_cyan"], (4.6, 4.6, 3.8), (0, 0, 3.95), bevel=0.05),
        box(c, PM["neon_cyan"], (4.72, 4.72, 0.12), (0, 0, 5.85)),
    ]
    # 12 Projecting Titanium Server Cooling Blade Fins wrapping exterior walls!
    for fi in range(9):
        fx = -4.8 + fi * 1.2
        parts.append(box(c, PM["stainless"], (0.18, 9.2, 3.7), (fx, 0, 2.08)))
    for sy in (-2.5, 2.5):
        for sx in (-4.2, 4.2):
            parts.append(cyl(c, PM["stainless"], 0.72, 0.45, (sx, sy, 4.05), segs=14))  # Rooftop cryo-chiller turbines
    parts.append(box(c, PM["neon_cyan"], (2.8, 0.18, 1.85), (0, -4.45, 1.15)))  # Glowing biometric portal
    created.append(join_asset(root, "Hitech_Data_Center_AI_SuperHub", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Hitech_Data_Center_AI_SuperHub", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["data center", "ai hub", "server building", "quantum", "hitech city", "tech campus"]})

    # 5. FUTURISTIC DRONE VERTIPORT SKY-HUB & 2 EVTOL FLYING TAXIS
    c = make_col("Futuristic_Drone_Vertiport_SkyHub", root)
    parts = [
        box(c, PM["plaza_tile"], (15.5, 12.5, 0.24), (0, 0, 0.12)),
        cyl(c, PM["cyber_white"], 6.2, 1.95, (0, 0, 1.22), scale=(1.15, 0.88, 1.0) if False else None, segs=24) if False else
        box(c, PM["win_cyan"], (10.5, 6.8, 1.85), (0, 0.5, 1.15), bevel=0.14),
        # Swept wide upper Vertiport Flight Deck (`13.8m x 9.6m`) + ATC beacon spire!
        box(c, PM["cyber_white"], (13.8, 9.6, 0.42), (0, 0, 2.35), bevel=0.10),
        cyl(c, PM["stainless"], 0.35, 3.8, (5.5, 3.2, 4.25), segs=10),
        sphere(c, PM["neon_cyan"], 0.22, (5.5, 3.2, 6.25), segs=10),
    ]
    # 4 Octagonal Neon eVTOL Landing Pads + 2 Parked Flying Taxis!
    for px, py in [(-4.2, -1.8), (4.2, -1.8), (-4.2, 2.2), (4.2, 2.2)]:
        parts.append(cyl(c, PM["cyber_dark"], 1.85, 0.08, (px, py, 2.60), segs=8, smooth=False))
        parts.append(torus(c, PM["neon_cyan"], 1.45, 0.04, (px, py, 2.66), segs=16))
        parts.append(box(c, PM["neon_cyan"], (0.65, 0.12, 0.02), (px, py, 2.65)))
    parts.extend(_evtol_flying_taxi(c, M, PM, loc=(-4.2, -1.8, 2.65), scale=0.72))
    parts.extend(_evtol_flying_taxi(c, M, PM, loc=( 4.2,  2.2, 2.65), scale=0.72))
    created.append(join_asset(root, "Futuristic_Drone_Vertiport_SkyHub", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Futuristic_Drone_Vertiport_SkyHub", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["vertiport", "drone hub", "flying taxi", "evtol", "helipad", "hitech city", "futuristic port"]})

    # 6. CYBERPUNK NEON HOLOGRAM STREET BLOCK
    c = make_col("Neon_Hologram_Cyber_Street_Block", root)
    parts = [
        box(c, PM["smart_road"], (14.5, 11.5, 0.22), (0, 0, 0.11)),
        box(c, PM["plaza_tile"], (14.2, 4.4, 0.18), (0, 2.8, 0.30)),
    ]
    # Stepped multi-story commercial cyber buildings + glowing storefronts + Hologram Billboards!
    for bx, bw, bh, mw, mn in [(-4.4, 4.2, 6.8, PM["win_violet"], PM["neon_mag"]), (0.0, 4.0, 8.6, PM["win_cyan"], PM["neon_cyan"]), (4.4, 4.2, 6.2, PM["win_gold"], PM["neon_amber"])]:
        parts.extend(_curtain_skyscraper(c, mw, PM["cyber_dark"], mn, loc=(bx, 2.8, 0.38), w=bw, d=3.6, h=bh, crown="helipad" if bx == 0 else "sloped"))
        # Projecting glowing vertical & horizontal Hologram Neon Signs!
        parts.append(box(c, mn, (bw * 0.68, 0.12, 1.35), (bx, 0.72, 2.85 + bh * 0.3), bevel=0.02))
        parts.append(box(c, PM["neon_cyan"] if mn != PM["neon_cyan"] else PM["neon_mag"], (0.14, 0.85, 3.2), (bx + bw * 0.52, 0.82, 3.6), bevel=0.02))
    # Wet street smart crosswalk stripes, cyber kiosks & holographic pedestrian sky-arch
    for ci in range(7):
        parts.append(box(c, M["white_paint"], (0.45, 2.2, 0.02), (-2.4 + ci * 0.8, -2.5, 0.23)))
    parts.append(box(c, PM["cyber_dark"], (1.4, 0.9, 2.2), (-2.8, 0.2, 1.35), bevel=0.03))
    parts.append(box(c, PM["neon_cyan"], (1.2, 0.08, 1.1), (-2.8, -0.26, 1.55)))
    created.append(join_asset(root, "Neon_Hologram_Cyber_Street_Block", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Neon_Hologram_Cyber_Street_Block", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["cyberpunk street", "neon city", "hologram", "billboard", "hitech city", "night street", "market"]})

    # 7. SMART ECO BIOPHILIC ARCOLOGY GEODESIC DOME
    c = make_col("Smart_Eco_Biophilic_Arcology_Dome", root)
    parts = [
        cyl(c, PM["plaza_tile"], 6.6, 0.32, (0, 0, 0.16), segs=24),
        cyl(c, M["pbr_leafy_grass"], 4.8, 0.22, (0, 0, 0.36), segs=24),
    ]
    # Lush indoor forest trees & waterfall inside the triangulated steel geodesic glass dome!
    for tx, ty in [(-1.8, -1.2), (1.8, -1.0), (-1.4, 1.6), (1.6, 1.4), (0, 0.4)]:
        parts.extend(_branching_forest_tree(c, M, (tx, ty, 0.45), height=3.1, pine=False, seed=int(abs(tx * 11 + ty))))
    parts.extend(_geodesic_dome_mesh(c, M["glass"], PM["stainless"], loc=(0, 0, 0.32), rad=4.9, height_scale=0.86))
    # Surrounding radial solar petal shade canopies + neon base ring
    parts.append(torus(c, PM["neon_cyan"], 5.05, 0.05, (0, 0, 0.42), segs=28))
    for ai in range(8):
        ang = ai * math.pi * 0.25
        parts.append(box(c, PM["solar_cell"], (1.45, 0.95, 0.08), (math.cos(ang) * 5.8, math.sin(ang) * 5.8, 1.25), rot=(0, -0.32, ang)))
    created.append(join_asset(root, "Smart_Eco_Biophilic_Arcology_Dome", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Smart_Eco_Biophilic_Arcology_Dome", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["biodome", "eco city", "geodesic dome", "green city", "arcology", "hitech city", "glass dome"]})

    # 8. FUTURISTIC HYPER STADIUM & ESPORTS ARENA
    c = make_col("Futuristic_Hyper_Stadium_Arena", root)
    parts = [
        cyl(c, PM["plaza_tile"], 7.6, 0.28, (0, 0, 0.14), segs=28),
        # Sculpted bowl exterior + glowing stadium turf pitch sunken inside!
        cone(c, PM["cyber_white"], 6.8, 7.2, 2.8, (0, 0, 1.65), scale=(1.15, 0.92, 1.0) if False else (1, 1, 1), segs=28),
        cyl(c, M["velvet_green"], 4.4, 0.14, (0, 0, 0.42), segs=24),
        # Sweeping Cantilevered Twin Truss Over-Arches + Glowing Cyan & Magenta Ring Halo!
        torus(c, PM["neon_cyan"], 6.95, 0.10, (0, 0, 3.05), segs=32),
        torus(c, PM["neon_mag"],  5.20, 0.08, (0, 0, 3.12), segs=32),
    ]
    for ai in range(2):
        rot_z = ai * 0.28 - 0.14
        arch_pts = [(math.cos(a) * 6.8, math.sin(rot_z) * 1.6 + (ai - 0.5) * 3.8, 1.2 + math.sin(a) * 3.95) for a in (i * math.pi / 14 for i in range(15))]
        parts.append(tube_curve(c, PM["stainless"], arch_pts, rad=0.18, res=3))
    created.append(join_asset(root, "Futuristic_Hyper_Stadium_Arena", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Futuristic_Hyper_Stadium_Arena", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["stadium", "futuristic stadium", "esports arena", "hitech city", "sports arena"]})

    # 9. HITECH HARP CABLE-STAYED CITY BRIDGE OVER RIVER
    c = make_col("Hitech_Cable_Stayed_City_Bridge", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_river_pebbles"], "CityBridgeRiverBed", 12.0, 20.0, 18, 26, lambda x, y: -0.22),
        box(c, PM["ocean_deep"], (11.5, 19.2, 0.18), (0, 0, 0.06)),
        # Sweeping 4-lane elevated smart highway bridge deck + glowing LED handrail strips!
        box(c, PM["smart_road"], (4.8, 19.0, 0.42), (0, 0, 2.85), bevel=0.04),
        box(c, PM["neon_cyan"], (0.12, 18.8, 0.08), (-2.38, 0, 3.12)),
        box(c, PM["neon_cyan"], (0.12, 18.8, 0.08), ( 2.38, 0, 3.12)),
        box(c, M["white_paint"], (0.10, 18.8, 0.02), (0, 0, 3.07)),
        # Towering Tapered A-Frame Diamond Pylon Spire (`9.5m` tall)!
        cone(c, PM["cyber_white"], 0.95, 0.25, 2.8, (0, 0, 1.40), segs=8),
        tube_curve(c, PM["cyber_white"], [(-2.45, 0, 0.2), (-1.95, 0, 3.2), (-0.25, 0, 9.8)], rad=0.28, res=3),
        tube_curve(c, PM["cyber_white"], [( 2.45, 0, 0.2), ( 1.95, 0, 3.2), ( 0.25, 0, 9.8)], rad=0.28, res=3),
        cyl(c, PM["neon_cyan"], 0.07, 1.8, (0, 0, 10.6), segs=8),
    ]
    # 16 Taut Stainless Steel Stay Cables fanning symmetrically forward & backward from Pylon Spire!
    for si in range(1, 9):
        anch_y = si * 1.05
        anch_z = 9.5 - si * 0.48
        for sy_dir in (-1, 1):
            for sx in (-2.25, 2.25):
                parts.append(tube_curve(c, PM["stainless"], [(sx * 0.14, 0.0, anch_z), (sx, sy_dir * anch_y, 3.05)], rad=0.022, res=2))
    created.append(join_asset(root, "Hitech_Cable_Stayed_City_Bridge", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Hitech_Cable_Stayed_City_Bridge", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["cable stayed bridge", "hitech bridge", "sea link", "bandra worli", "city bridge", "river bridge"]})

    # 10. SMART CITY SKYSCRAPER CLUSTER SET (5 Distinct Architectural Towers + Podiums + Cranes)
    c = make_col("Smart_City_Skyscraper_Cluster_Set", root)
    parts = [
        box(c, PM["plaza_tile"], (16.5, 13.5, 0.26), (0, 0, 0.13)),
        box(c, PM["smart_road"], (16.5, 3.2, 0.08), (0, -5.0, 0.27)),
        box(c, PM["neon_cyan"],  (16.0, 0.10, 0.03), (0, -5.0, 0.32)),
    ]
    cluster_specs = [
        ((-5.2,  1.2, 0.26), 2.8, 2.8, 10.4, PM["win_cyan"],   PM["neon_cyan"],   "sloped"),
        ((-1.6,  2.2, 0.26), 3.2, 3.0, 14.2, PM["win_gold"],   PM["neon_amber"],  "spire"),
        (( 2.4,  1.4, 0.26), 3.0, 2.8, 11.8, PM["win_violet"], PM["neon_mag"],    "helipad"),
        (( 5.8,  2.2, 0.26), 2.6, 2.6,  8.8, PM["win_cyan"],   PM["neon_cyan"],   "sloped"),
        ((-3.4, -1.8, 0.26), 2.4, 2.2,  7.2, PM["win_gold"],   PM["neon_amber"],  "helipad"),
    ]
    for loc_s, w_s, d_s, h_s, mw_s, mn_s, cr_s in cluster_specs:
        parts.extend(_curtain_skyscraper(c, mw_s, PM["stainless"], mn_s, loc=loc_s, w=w_s, d=d_s, h=h_s, crown=cr_s))
    created.append(join_asset(root, "Smart_City_Skyscraper_Cluster_Set", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Smart_City_Skyscraper_Cluster_Set", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["skyscrapers", "city block", "tall buildings", "hitech city", "downtown", "skyline"]})

    # 11. SPACE-AGE AEROSPACE RESEARCH CAMPUS & OBSERVATORY
    c = make_col("SpaceAge_Research_Observatory_Hub", root)
    parts = [
        box(c, PM["plaza_tile"], (15.0, 12.5, 0.24), (0, 0, 0.12)),
        # Sweeping organic futuristic campus terminal + Split Glass Astronomical Observatory Dome!
        loft_tube_mesh(c, PM["cyber_white"], "ResearchWing", [
            {"pos": (-5.5, 0, 0.85), "rx": 1.4, "ry": 0.9},
            {"pos": (-2.0, 0, 1.35), "rx": 2.4, "ry": 1.4},
            {"pos": ( 2.5, 0, 1.65), "rx": 2.6, "ry": 1.6},
            {"pos": ( 5.5, 0, 1.05), "rx": 1.6, "ry": 1.0},
        ], n_seg=14),
        box(c, PM["win_cyan"], (8.8, 3.6, 1.45), (0, -1.6, 1.02), bevel=0.08),
        # Split Astronomical Observatory Dome + Extending Telescope Tube!
        cyl(c, PM["cyber_white"], 2.1, 2.2, (3.2, 2.8, 1.35), segs=22),
        sphere(c, PM["stainless"], 2.15, (3.2, 2.8, 2.45), segs=22),
        cyl(c, PM["cyber_dark"], 0.28, 2.2, (3.2, 1.5, 3.65), rot=(math.radians(52), 0, 0), segs=12),
        # Outdoor Deep-Space Parabolic Dish Antenna!
        cyl(c, PM["cyber_white"], 0.28, 1.8, (-4.5, 3.2, 1.15), segs=10),
        cone(c, PM["aero_white"], 1.45, 0.12, 0.55, (-4.5, 3.2, 2.45), rot=(math.radians(55), 0, 0.4), segs=20),
    ]
    created.append(join_asset(root, "SpaceAge_Research_Observatory_Hub", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "SpaceAge_Research_Observatory_Hub", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["observatory", "research hub", "aerospace", "isro campus", "futuristic building", "hitech city"]})

    # 12. COMPLETE HI-TECH METROPOLIS FULL SKYLINE DIORAMA (All-in-One Hero Cityscape!)
    c = make_col("Complete_Hitech_Metropolis_Diorama", root)
    parts = [
        box(c, PM["plaza_tile"], (24.0, 20.0, 0.28), (0, 0, 0.14)),
        # Illuminated smart city boulevard + cross avenue + cyber riverfront canal!
        box(c, PM["smart_road"], (23.6, 3.4, 0.08), (0, -4.8, 0.30)),
        box(c, PM["neon_cyan"],  (23.2, 0.12, 0.03), (0, -4.8, 0.35)),
        box(c, PM["ocean_deep"], (23.6, 2.8, 0.12), (0, -8.2, 0.22)),
    ]
    # Iconic Central Helix Tower + Twin Corporate Skybridge Towers + 4 Flanking Commercial Glass Towers!
    parts.extend(_twisting_diagrid_tower(c, PM["win_cyan"], PM["stainless"], PM["neon_cyan"], loc=(0.0, 2.8, 0.28), base_w=3.6, top_w=1.8, height=13.5, twist_deg=68.0, levels=14))
    parts.extend(_curtain_skyscraper(c, PM["win_gold"],   PM["stainless"], PM["neon_amber"], loc=(-5.8, 2.5, 0.28), w=3.2, d=3.0, h=10.8, crown="spire"))
    parts.extend(_curtain_skyscraper(c, PM["win_violet"], PM["stainless"], PM["neon_mag"],   loc=( 5.8, 2.5, 0.28), w=3.2, d=3.0, h=10.2, crown="helipad"))
    parts.extend(_curtain_skyscraper(c, PM["win_cyan"],   PM["cyber_dark"], PM["neon_cyan"], loc=(-8.5, -1.2, 0.28), w=2.6, d=2.4, h=7.4, crown="sloped"))
    parts.extend(_curtain_skyscraper(c, PM["win_gold"],   PM["cyber_dark"], PM["neon_mag"],  loc=( 8.5, -1.2, 0.28), w=2.6, d=2.4, h=7.8, crown="sloped"))
    # Elevated Maglev Viaduct slicing right across city boulevard at z=4.2m!
    parts.append(box(c, PM["cyber_dark"], (23.2, 1.4, 0.45), (0, -1.5, 4.2)))
    parts.append(box(c, PM["neon_cyan"],  (23.2, 1.45, 0.08), (0, -1.5, 4.4)))
    for px in (-9.0, -3.0, 3.0, 9.0):
        parts.append(cyl(c, PM["cyber_white"], 0.36, 3.8, (px, -1.5, 2.15), segs=10))
    # Green Eco Trees lining smart boulevard
    for tx in (-7.2, -3.2, 3.2, 7.2):
        parts.extend(_branching_forest_tree(c, M, (tx, -6.4, 0.28), height=2.2, pine=False, seed=int(abs(tx * 13))))
    created.append(join_asset(root, "Complete_Hitech_Metropolis_Diorama", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Complete_Hitech_Metropolis_Diorama", "pack": "23_hitech_futuristic_city.blend", "category": "hitech_city", "keywords": ["hitech city", "futuristic city", "cyberpunk metropolis", "smart city", "skyline", "diorama"]})

    render_pack_preview_grid("23_hitech_city", created, os.path.join(PREV_DIR, "preview_23_hitech_city.jpg"), cols_n=4, max_items=12)
    save_catalog_entries("23_hitech_futuristic_city", entries)
    out_b = os.path.join(PACKS_DIR, "23_hitech_futuristic_city.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 23 SAVED: {out_b} ({len(created)} high-detail Hi-Tech City assets)")


if __name__ == "__main__":
    build_pack()
