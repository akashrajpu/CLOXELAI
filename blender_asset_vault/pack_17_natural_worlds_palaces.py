"""
Pack 17: Natural Valleys, Mountains, Snow Peaks, Rivers, Waterfalls, Rain, Flora & Royal Palace (Blender 4.4.3)
===============================================================================================================
Covers every natural environment & royal heritage asset requested:
1.  Valley_Meadow_River_Set         (Undulating green valley + winding PBR river + pebble shoreline)
2.  Himalayan_Mountain_Ridge        (Ridged craggy green & granite mountain massif + forest pines)
3.  Snowy_Alpine_Peak_Glacier       (Jagged snow-capped peaks using slope-blended snow + rock PBR + frost pines)
4.  Cliff_Waterfall_Cascade_Pool    (3-tier rocky cliff waterfall crashing into plunge pool & splash foam)
5.  Forest_Pond_Lotus_Shore         (Talab/pond + wet pebble kinara + lilypads + floating lotus flowers + reeds)
6.  Undulating_Forest_Floor_Leaves  (Uneven ground + grassy tufts + fallen curled leaves + mossy log + trees)
7.  Natural_Boulder_Crag_Cluster    (Fractured sharp granite boulders, slate slabs & river stones)
8.  Rainstorm_Streaks_Puddles       (Barsta pani: animated slanted falling rain streaks + ripple rings + wet ground)
9.  Flowering_Bushes_MultiColor     (Foolo wali jhadiya: lush leafy bushes bursting with multi-color blossoms)
10. Hero_Large_Flowers_Lotus_Rose   (Bade phool: cupped layered red rose, sacred lotus & golden marigold)
11. Meadow_Small_Wildflowers_Mix    (Chhote phool: daisies, poppies, bluebells, saffron marigolds, lavender)
12. Flowering_Grass_Plume_Clumps    (Grass wale phool: arching grass blades topped with colorful plumes)
13. Natural_Winding_Trail_Path      (Raste: undulating dirt + cobblestone trail edged with grass & stones)
14. Royal_Rajput_Palace_Mahal       (Rajaon ka Mahal with interior Darbar Hall, Marble Fountain, Jharokhas & Chhatris)
15. Complete_Nature_Wonder_Valley   (All-in-one snowy peak + waterfall + river + meadow + flowers + trail diorama)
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
    box, cyl, cone, sphere, torus, tube_curve, build_leaf_sprigs_mesh, build_walkthrough_room,
    make_noise_mat, set_inp, render_pack_preview_grid, save_catalog_entries
)
from shoorveer_rigs import _ashlar_wall_mesh, _voussoir_arch_wall, _chhatri_pavilion, _fractured_crag_rock


def _make_petal_mat(name, col1, col2, sss=0.45):
    return make_noise_mat(name, col1, col2, rough=0.38, scale=16.0, bump=0.08, sss=sss)


def _get_flora_mats():
    return {
        "red":    _make_petal_mat("V_FlwRed",    (0.76, 0.04, 0.06), (0.98, 0.14, 0.14)),
        "pink":   _make_petal_mat("V_FlwPink",   (0.86, 0.24, 0.48), (1.00, 0.62, 0.78)),
        "yellow": _make_petal_mat("V_FlwYellow", (0.92, 0.64, 0.02), (1.00, 0.88, 0.12)),
        "saffron":_make_petal_mat("V_FlwSaffron",(0.92, 0.30, 0.02), (1.00, 0.56, 0.06)),
        "purple": _make_petal_mat("V_FlwPurple", (0.42, 0.10, 0.68), (0.72, 0.32, 0.94)),
        "blue":   _make_petal_mat("V_FlwBlue",   (0.10, 0.32, 0.84), (0.34, 0.64, 1.00)),
        "white":  _make_petal_mat("V_FlwWhite",  (0.88, 0.88, 0.85), (1.00, 1.00, 0.98)),
    }


def _make_snow_rock_slope_mat(name="V_SlopeSnowRock"):
    """Slope & Altitude-blended photoreal alpine shader: Snow on high ridges/ledges, dark cracked cliff rock on steep walls."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])

    gm = ns.new("ShaderNodeNewGeometry")
    sep_n = ns.new("ShaderNodeSeparateXYZ")
    ls.new(gm.outputs["Normal"], sep_n.inputs["Vector"])
    tc = ns.new("ShaderNodeTexCoord")
    sep_p = ns.new("ShaderNodeSeparateXYZ")
    ls.new(tc.outputs["Object"], sep_p.inputs["Vector"])
    no = ns.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 3.2
    no.inputs["Detail"].default_value = 8.0
    ls.new(tc.outputs["Object"], no.inputs["Vector"])

    # Combine Up-facing Normal.Z + Height.Z + Noise to decide where snow sticks naturally!
    add1 = ns.new("ShaderNodeMath"); add1.operation = "ADD"
    ls.new(sep_n.outputs["Z"], add1.inputs[0])
    mul_h = ns.new("ShaderNodeMath"); mul_h.operation = "MULTIPLY"; mul_h.inputs[1].default_value = 0.25
    ls.new(sep_p.outputs["Z"], mul_h.inputs[0])
    ls.new(mul_h.outputs["Value"], add1.inputs[1])

    add2 = ns.new("ShaderNodeMath"); add2.operation = "SUBTRACT"
    ls.new(add1.outputs["Value"], add2.inputs[0])
    mul_n = ns.new("ShaderNodeMath"); mul_n.operation = "MULTIPLY"; mul_n.inputs[1].default_value = 0.35
    ls.new(no.outputs["Fac"], mul_n.inputs[0])
    ls.new(mul_n.outputs["Value"], add2.inputs[1])

    rmp = ns.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.82
    rmp.color_ramp.elements[0].color = (0.12, 0.11, 0.12, 1.0)   # Steep dark granite cliff faces exposed!
    rmp.color_ramp.elements[1].position = 0.98
    rmp.color_ramp.elements[1].color = (0.94, 0.96, 1.00, 1.0)   # Crisp sparkling alpine snow on ridges & high ledges!
    ls.new(add2.outputs["Value"], rmp.inputs["Fac"])
    ls.new(rmp.outputs["Color"], bs.inputs["Base Color"])

    rmp_r = ns.new("ShaderNodeValToRGB")
    rmp_r.color_ramp.elements[0].position = 0.82; rmp_r.color_ramp.elements[0].color = (0.88, 0.88, 0.88, 1.0)
    rmp_r.color_ramp.elements[1].position = 0.98; rmp_r.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1.0)
    ls.new(add2.outputs["Value"], rmp_r.inputs["Fac"])
    ls.new(rmp_r.outputs["Color"], bs.inputs["Roughness"])

    bmp = ns.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.55; bmp.inputs["Distance"].default_value = 0.05
    ls.new(no.outputs["Fac"], bmp.inputs["Height"]); ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


# ==============================================================================
# ORGANIC FLORA HELPERS (NO SPHERE BLOBS OR CONE TREES!)
# ==============================================================================
def _grass_tuft_mesh(col, mat, name, clusters, blade_h=0.35, blades_per=9, seed=10):
    """Build single batched curved grass-blade mesh across multiple positions."""
    rng = random.Random(seed)
    bm = bmesh.new()
    for (cx, cy, cz) in clusters:
        for bi in range(blades_per):
            ang = rng.uniform(0, 6.28)
            rad = rng.uniform(0.01, 0.08)
            bx, by = cx + math.cos(ang) * rad, cy + math.sin(ang) * rad
            bh = blade_h * rng.uniform(0.65, 1.35)
            lean_x, lean_y = math.cos(ang) * bh * 0.45, math.sin(ang) * bh * 0.45
            bw = 0.014 * rng.uniform(0.7, 1.2)
            nx, ny = -math.sin(ang) * bw, math.cos(ang) * bw
            v0 = bm.verts.new((bx - nx, by - ny, cz))
            v1 = bm.verts.new((bx + nx, by + ny, cz))
            v2 = bm.verts.new((bx + lean_x * 0.4 + nx * 0.5, by + lean_y * 0.4 + ny * 0.5, cz + bh * 0.55))
            v3 = bm.verts.new((bx + lean_x * 0.4 - nx * 0.5, by + lean_y * 0.4 - ny * 0.5, cz + bh * 0.55))
            vt = bm.verts.new((bx + lean_x, by + lean_y, cz + bh))
            f1 = bm.faces.new((v0, v1, v2, v3)); f1.smooth = True
            f2 = bm.faces.new((v3, v2, vt)); f2.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"{name}_Mesh"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.data.materials.append(mat)
    return link(ob, col)


def _curved_petal_flower(col, mat_petal, mat_core, loc, flower_r=0.14, petals=10, layers=2, cup_deg=35.0, stem_h=0.22, mat_stem=None):
    """Sculpt realistic multi-layer cupped-petal 3D flower (Rose, Lotus, Hibiscus, Daisy, Marigold)."""
    cx, cy, cz = loc
    parts = []
    if stem_h > 0:
        parts.append(cyl(col, mat_stem or mat_core, flower_r * 0.06, stem_h, (cx, cy, cz + stem_h * 0.5), segs=6))
    cz_head = cz + stem_h

    bm = bmesh.new()
    for li in range(layers):
        l_t = li / max(1, layers - 1) if layers > 1 else 0.0
        n_p = max(5, petals - li * 2)
        p_len = flower_r * (1.0 - 0.32 * l_t)
        p_wid = p_len * 0.55
        pitch = math.radians(cup_deg + l_t * 32.0)
        for pi in range(n_p):
            yaw = (pi + 0.5 * li) * (2 * math.pi / n_p)
            rm = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(pitch, 3, "X")
            grid = []
            for r_step in range(3):
                u = r_step / 2.0
                row = []
                for w_step in (-1, 0, 1):
                    lx = w_step * p_wid * math.sin(max(0.18, u * math.pi * 0.78))
                    ly = u * p_len
                    # Spoon cup curvature!
                    lz = (w_step ** 2) * p_len * 0.14 + (u ** 1.8) * p_len * 0.18
                    wp = Vector((cx, cy, cz_head)) + rm @ Vector((lx, ly, lz))
                    row.append(bm.verts.new(wp))
                grid.append(row)
            for ri in range(2):
                for ci in range(2):
                    f = bm.faces.new((grid[ri][ci], grid[ri][ci + 1], grid[ri + 1][ci + 1], grid[ri + 1][ci]))
                    f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("FlowerPetals_Mesh"); bm.to_mesh(me); bm.free()
    f_ob = bpy.data.objects.new("FlowerPetals", me); f_ob.data.materials.append(mat_petal)
    parts.append(link(f_ob, col))
    parts.append(sphere(col, mat_core, flower_r * 0.22, (cx, cy, cz_head + flower_r * 0.12), scale=(1, 1, 0.55), segs=10))
    return parts


def _branching_forest_tree(col, M, loc=(0, 0, 0), height=4.2, pine=False, seed=42):
    """Build organic natural broadleaf or alpine pine tree (zero primitive cone-on-stick look!)."""
    rng = random.Random(seed)
    cx, cy, cz = loc
    parts = []
    if pine:
        parts.append(cyl(col, M["bark"], 0.14, height * 0.88, (cx, cy, cz + height * 0.44), segs=8))
        tips = []
        for tier in range(5):
            tz = cz + height * (0.28 + tier * 0.15)
            tr = height * (0.36 - tier * 0.06)
            for bi in range(6):
                ang = bi * math.pi / 3 + tier * 0.4
                tx, ty = cx + math.cos(ang) * tr, cy + math.sin(ang) * tr
                tips.append((tx, ty, tz, math.cos(ang), math.sin(ang), -0.2))
        parts.append(build_leaf_sprigs_mesh(col, M["leaf_card_pine"], "PineSprigs", tips, sprig_size=1.15, cards_per_tip=3, seed=seed))
    else:
        trunk_top = (cx + rng.uniform(-0.12, 0.12), cy + rng.uniform(-0.12, 0.12), cz + height * 0.46)
        parts.append(tube_curve(col, M["bark"], [
            (cx, cy, cz), (cx + rng.uniform(-0.08, 0.08), cy, cz + height * 0.22), trunk_top
        ], rad=0.18, res=4))
        tips = []
        for bi in range(6):
            ang = bi * math.pi / 3 + rng.uniform(-0.2, 0.2)
            bx = trunk_top[0] + math.cos(ang) * height * 0.34
            by = trunk_top[1] + math.sin(ang) * height * 0.34
            bz = trunk_top[2] + height * rng.uniform(0.24, 0.44)
            parts.append(tube_curve(col, M["bark"], [trunk_top, ((trunk_top[0] + bx) * 0.5, (trunk_top[1] + by) * 0.5, bz - 0.15), (bx, by, bz)], rad=0.065, res=3))
            tips.append((bx, by, bz, math.cos(ang), math.sin(ang), 0.3))
        tips.append((trunk_top[0], trunk_top[1], cz + height * 0.92, 0, 0, 1.0))
        parts.append(build_leaf_sprigs_mesh(col, M["leaf_card_broad"], "TreeCanopySprigs", tips, sprig_size=1.35, cards_per_tip=4, seed=seed))
    return parts


def _undulating_terrain_mesh(col, mat, name, width=16.0, depth=14.0, nx=64, ny=52, height_fn=None):
    bm = bmesh.new()
    grid = []
    for iy in range(ny + 1):
        vy = (iy / ny - 0.5) * depth
        row = []
        for ix in range(nx + 1):
            vx = (ix / nx - 0.5) * width
            vz = height_fn(vx, vy) if height_fn else 0.0
            row.append(bm.verts.new((vx, vy, vz)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
            f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"{name}_Mesh"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.data.materials.append(mat)
    return link(ob, col)


# ==============================================================================
# BUILD ALL 15 NATURAL WORLD & ROYAL PALACE HERO ASSETS (PACK 17)
# ==============================================================================
def build_pack():
    s = new_pack_scene()
    M = get_mats()
    FM = _get_flora_mats()
    slope_snow_mat = _make_snow_rock_slope_mat()
    root = make_col("Pack17_NaturalWorldsPalaces")
    entries, created = [], []

    # 1. VALLEY MEADOW & WINDING RIVER (netural ghadiya + rever + kinara)
    c = make_col("Valley_Meadow_River_Set", root)
    def _valley_h(x, y):
        river_x = math.sin(y * 0.38) * 1.8
        d_riv = abs(x - river_x)
        bed = -0.58 * math.exp(-((d_riv / 1.35) ** 2))
        hills = max(0.0, (d_riv - 1.8) * 0.42) + 0.32 * math.sin(x * 0.45) * math.cos(y * 0.35) + 0.14 * math.sin(x * 1.3 - y * 1.1)
        return bed + hills
    terr = _undulating_terrain_mesh(c, M["pbr_leafy_grass"], "ValleyMeadowTerrain", 16.0, 14.0, 56, 48, _valley_h)
    # Winding S-curve water surface inside riverbed
    riv_pts = []
    bm = bmesh.new()
    for iy in range(44):
        vy = -6.8 + (iy / 43.0) * 13.6
        rx = math.sin(vy * 0.38) * 1.8
        riv_pts.append((bm.verts.new((rx - 1.45, vy, -0.22)), bm.verts.new((rx + 1.45, vy, -0.22))))
    for iy in range(len(riv_pts) - 1):
        f = bm.faces.new((riv_pts[iy][0], riv_pts[iy][1], riv_pts[iy + 1][1], riv_pts[iy + 1][0])); f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    rme = bpy.data.meshes.new("RiverStream_Mesh"); bm.to_mesh(rme); bm.free()
    riv_ob = bpy.data.objects.new("RiverStream", rme); riv_ob.data.materials.append(M["pbr_water_stream"]); link(riv_ob, c)
    parts = [terr, riv_ob]
    rng = random.Random(101)
    for ri in range(18):
        vy = rng.uniform(-6.0, 6.0)
        rx = math.sin(vy * 0.38) * 1.8 + rng.choice([-1, 1]) * rng.uniform(1.1, 1.8)
        parts.append(_fractured_crag_rock(c, M["pbr_river_pebbles"], f"BankStone_{ri}", (0.65, 0.55, 0.38), (rx, vy, _valley_h(rx, vy) - 0.06), seed=ri))
    tufts = []
    for _ in range(75):
        gx, gy = rng.uniform(-6.2, 6.2), rng.uniform(-5.5, 5.5)
        gz = _valley_h(gx, gy)
        if gz > -0.15:
            tufts.append((gx, gy, gz))
    parts.append(_grass_tuft_mesh(c, M["grass"], "MeadowGrass", tufts, blade_h=0.36, blades_per=8, seed=11))
    for tx, ty in [(-4.8, -2.0), (4.6, 1.5), (-5.2, 3.2)]:
        parts.extend(_branching_forest_tree(c, M, (tx, ty, _valley_h(tx, ty)), height=3.8, pine=False, seed=int(abs(tx) * 10)))
    created.append(join_asset(root, "Valley_Meadow_River_Set", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Valley_Meadow_River_Set", "pack": "17_natural_worlds_palaces.blend", "category": "natural_landscapes", "keywords": ["valley", "ghadiya", "ghati", "river", "nadi", "kinara", "meadow", "grass", "nature"]})

    # 2. HIMALAYAN MOUNTAIN RIDGE (phad)
    c = make_col("Himalayan_Mountain_Ridge", root)
    def _mtn_h(x, y):
        r1 = 1.0 - abs(math.sin(x * 0.35 + y * 0.28))
        r2 = 1.0 - abs(math.cos(x * 0.85 - y * 0.72))
        peak = max(0.0, 4.6 - 0.38 * math.hypot(x * 0.7, y * 0.7))
        return peak + (r1 ** 2) * 1.45 + r2 * 0.48 - 0.25
    m_terr = _undulating_terrain_mesh(c, M["pbr_cliff"], "MountainMassif", 14.0, 12.0, 56, 48, _mtn_h)
    parts = [m_terr]
    for ci in range(8):
        cx, cy = rng.uniform(-4.5, 4.5), rng.uniform(-4.0, 4.0)
        parts.append(_fractured_crag_rock(c, M["pbr_rock_cracked"], f"MtnCrag_{ci}", (2.4, 1.8, 1.5), (cx, cy, _mtn_h(cx, cy) - 0.4), seed=ci + 50))
    for px, py in [(-3.8, -3.2), (3.4, -2.8), (-2.2, 3.4), (2.8, 2.6)]:
        parts.extend(_branching_forest_tree(c, M, (px, py, _mtn_h(px, py) - 0.1), height=2.9, pine=True, seed=int(abs(px) * 13)))
    created.append(join_asset(root, "Himalayan_Mountain_Ridge", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Himalayan_Mountain_Ridge", "pack": "17_natural_worlds_palaces.blend", "category": "natural_landscapes", "keywords": ["mountain", "pahad", "parvat", "cliff", "himalaya", "hill", "nature"]})

    # 3. SNOWY ALPINE PEAK & GLACIER (warrf / barf peaks with jagged exposed granite cliffs!)
    c = make_col("Snowy_Alpine_Peak_Glacier", root)
    def _snow_h(x, y):
        r1 = 1.0 - abs(math.sin(x * 0.48 + y * 0.40))
        r2 = 1.0 - abs(math.cos(x * 1.25 - y * 1.05))
        peak = max(0.0, 6.2 - 0.65 * math.hypot(x * 0.85, y * 0.85))
        return peak + (r1 ** 2) * 2.15 + r2 * 0.65 - 0.35
    s_terr = _undulating_terrain_mesh(c, slope_snow_mat, "SnowyPeakTerrain", 14.0, 12.0, 64, 54, _snow_h)
    parts = [s_terr]
    for si in range(6):
        sx, sy = rng.uniform(-4.5, 4.5), rng.uniform(-4.0, 4.0)
        parts.append(_fractured_crag_rock(c, slope_snow_mat, f"SnowDriftCrag_{si}", (2.4, 1.9, 1.25), (sx, sy, _snow_h(sx, sy) - 0.35), seed=si + 80))
    for px, py in [(-4.0, -3.5), (3.8, -3.2), (0.5, -4.4)]:
        parts.extend(_branching_forest_tree(c, M, (px, py, _snow_h(px, py) - 0.1), height=2.6, pine=True, seed=int(abs(px) * 19)))
    created.append(join_asset(root, "Snowy_Alpine_Peak_Glacier", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Snowy_Alpine_Peak_Glacier", "pack": "17_natural_worlds_palaces.blend", "category": "natural_landscapes", "keywords": ["snow", "barf", "warrf", "winter", "glacier", "himalaya", "snowy mountain", "ice"]})

    # 4. CLIFF WATERFALL CASCADE & PLUNGE POOL (Stepped rocky cliff ledges, mossy crags & plunge pool!)
    c = make_col("Cliff_Waterfall_Cascade_Pool", root)
    parts = [
        _fractured_crag_rock(c, M["pbr_cliff"], "WFCliff_BaseL",  (4.4, 3.2, 3.2), (-2.2, 1.9, 1.2), seed=11),
        _fractured_crag_rock(c, M["pbr_rock_cracked"], "WFCliff_UpperL", (3.6, 2.8, 3.4), (-1.9, 2.2, 3.2), rot=(0.1, -0.1, 0.4), seed=12),
        _fractured_crag_rock(c, M["pbr_cliff"], "WFCliff_BaseR", (4.4, 3.2, 3.0), (2.2, 1.9, 1.1), seed=22),
        _fractured_crag_rock(c, M["pbr_rock_cracked"], "WFCliff_UpperR", (3.5, 2.8, 3.2), (1.9, 2.2, 3.0), rot=(-0.1, 0.1, -0.5), seed=23),
        _fractured_crag_rock(c, M["pbr_cliff"], "WFCliff_BackWall", (4.6, 2.8, 5.2), (0.0, 2.6, 2.2), seed=33),
        box(c, M["pbr_river_pebbles"], (8.5, 7.0, 0.25), (0.0, -0.8, -0.12)),
        cyl(c, M["pbr_water_stream"], 2.9, 0.12, (0.0, -1.0, 0.04), segs=28),
    ]
    # Curved 3-tier waterfall cascade curtain + animated frothy white plunge foam!
    bm = bmesh.new()
    nx, nz = 12, 18
    wf_g = []
    for iz in range(nz + 1):
        t = iz / nz
        vz = 4.6 - t * 4.65
        vy = 1.6 - (t ** 1.35) * 2.2 + 0.18 * math.sin(t * 9.0)
        row = []
        for ix in range(nx + 1):
            u = ix / nx - 0.5
            vx = u * (1.85 + 0.45 * t)
            vy_rip = vy + 0.08 * math.sin(u * 14.0 + t * 8.0)
            row.append(bm.verts.new((vx, vy_rip, vz)))
        wf_g.append(row)
    for iz in range(nz):
        for ix in range(nx):
            bm.faces.new((wf_g[iz][ix], wf_g[iz][ix + 1], wf_g[iz + 1][ix + 1], wf_g[iz + 1][ix])).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    wme = bpy.data.meshes.new("WaterfallCurtain_Mesh"); bm.to_mesh(wme); bm.free()
    wf_ob = bpy.data.objects.new("WaterfallCurtain", wme); wf_ob.data.materials.append(M["pbr_waterfall_foam"]); link(wf_ob, c)
    parts.append(wf_ob)
    for fi in range(14):
        fx = rng.uniform(-1.35, 1.35)
        fy = rng.uniform(-1.25, 0.25)
        parts.append(sphere(c, M["pbr_waterfall_foam"], rng.uniform(0.18, 0.42), (fx, fy, rng.uniform(0.05, 0.28)), scale=(1.3, 1.1, 0.45), segs=10, displace=0.05))
    for rx, ry in [(-2.6, -1.6), (2.7, -1.4), (-1.8, -2.8), (2.1, -2.6)]:
        parts.append(_fractured_crag_rock(c, M["pbr_river_pebbles"], f"PoolBoulder_{rx}", (1.1, 0.9, 0.65), (rx, ry, 0.12), seed=int(abs(rx * 10))))
    created.append(join_asset(root, "Cliff_Waterfall_Cascade_Pool", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Cliff_Waterfall_Cascade_Pool", "pack": "17_natural_worlds_palaces.blend", "category": "natural_water", "keywords": ["waterfall", "jharna", "jharrne", "cascade", "cliff water", "mountain stream", "foam"]})

    # 5. FOREST POND, LOTUS & SHORELINE (talab + kinara)
    c = make_col("Forest_Pond_Lotus_Shore", root)
    def _pond_h(x, y):
        r = math.hypot(x * 0.9, y)
        return -0.65 * math.exp(-((r / 2.8) ** 2)) + 0.24 * math.sin(x * 0.6) * math.cos(y * 0.6) + 0.12
    p_terr = _undulating_terrain_mesh(c, M["pbr_mud_battle"], "PondBasinTerrain", 11.0, 10.0, 44, 40, _pond_h)
    p_wat = cyl(c, M["pbr_water_stream"], 3.1, 0.08, (0, 0, -0.14), segs=32)
    parts = [p_terr, p_wat]
    for pi in range(9):
        ang = pi * 2 * math.pi / 9 + 0.2
        pr = rng.uniform(0.6, 2.2)
        px, py = math.cos(ang) * pr, math.sin(ang) * pr
        parts.append(cyl(c, M["leaf_rich"], rng.uniform(0.22, 0.34), 0.02, (px, py, -0.09), segs=16))
        if pi % 2 == 0:
            parts.extend(_curved_petal_flower(c, FM["pink"], FM["yellow"], (px + 0.05, py, -0.07), flower_r=0.22, petals=10, layers=3, cup_deg=28.0, stem_h=0.02))
    for si in range(14):
        ang = si * 2 * math.pi / 14
        sx, sy = math.cos(ang) * rng.uniform(3.2, 4.1), math.sin(ang) * rng.uniform(2.9, 3.8)
        parts.append(_fractured_crag_rock(c, M["pbr_river_pebbles"], f"ShoreStone_{si}", (0.75, 0.60, 0.40), (sx, sy, _pond_h(sx, sy) - 0.02), seed=si + 9))
    reed_locs = [(math.cos(i * 0.5) * 3.1, math.sin(i * 0.5) * 2.8, -0.05) for i in range(12)]
    parts.append(_grass_tuft_mesh(c, M["grass"], "PondReeds", reed_locs, blade_h=0.75, blades_per=7, seed=55))
    created.append(join_asset(root, "Forest_Pond_Lotus_Shore", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Forest_Pond_Lotus_Shore", "pack": "17_natural_worlds_palaces.blend", "category": "natural_water", "keywords": ["pond", "talab", "lake", "jheel", "kinara", "lotus", "kamal", "shoreline"]})

    # 6. UNDULATING FOREST GROUND, GRASS, FALLEN LEAVES & TREES (uper-niche jamin + ghass patte)
    c = make_col("Undulating_Forest_Floor_Leaves", root)
    def _flr_h(x, y):
        return 0.42 * math.sin(x * 0.52) * math.cos(y * 0.48) + 0.18 * math.cos(x * 1.3 + y * 0.9) + 0.08 * math.sin(x * 2.4 - y * 2.1)
    f_terr = _undulating_terrain_mesh(c, M["pbr_forest_leaves"], "ForestGroundMesh", 12.0, 12.0, 48, 48, _flr_h)
    parts = [f_terr]
    f_tufts = [(rx := rng.uniform(-4.8, 4.8), ry := rng.uniform(-4.8, 4.8), _flr_h(rx, ry)) for _ in range(95)]
    parts.append(_grass_tuft_mesh(c, M["grass"], "ForestFloorGrass", f_tufts, blade_h=0.32, blades_per=8, seed=71))
    # Mossy fallen tree trunk + dense forest canopy
    parts.append(cyl(c, M["bark"], 0.28, 3.8, (-1.2, 0.5, _flr_h(-1.2, 0.5) + 0.16), rot=(math.radians(82), 0.1, 0.6), segs=12))
    for tx, ty in [(-3.4, 2.2), (3.2, -1.8), (0.8, 3.5)]:
        parts.extend(_branching_forest_tree(c, M, (tx, ty, _flr_h(tx, ty)), height=3.8, pine=False, seed=int(abs(tx * 21))))
    created.append(join_asset(root, "Undulating_Forest_Floor_Leaves", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Undulating_Forest_Floor_Leaves", "pack": "17_natural_worlds_palaces.blend", "category": "natural_landscapes", "keywords": ["forest ground", "jamin", "grass", "ghass", "patte", "leaves", "jungle floor", "trees"]})

    # 7. NATURAL ROCK & BOULDER CLUSTER (pathar)
    c = make_col("Natural_Boulder_Crag_Cluster", root)
    parts = [
        _fractured_crag_rock(c, M["pbr_rock_cracked"], "CragMain", (2.8, 2.2, 2.1), (0, 0, 0.7), seed=3),
        _fractured_crag_rock(c, M["pbr_cliff"], "CragSideL", (1.9, 1.5, 1.3), (-1.5, -0.4, 0.4), rot=(0.1, 0.2, 0.5), seed=9),
        _fractured_crag_rock(c, M["pbr_river_pebbles"], "CragSideR", (1.5, 1.2, 0.85), (1.4, -0.5, 0.25), rot=(-0.1, -0.15, -0.4), seed=15),
    ]
    for pi in range(8):
        px, py = rng.uniform(-2.0, 2.0), rng.uniform(-1.8, 1.2)
        parts.append(_fractured_crag_rock(c, M["pbr_rock_cracked"], f"PebbleSlab_{pi}", (0.55, 0.45, 0.28), (px, py, 0.10), seed=pi + 40))
    created.append(join_asset(root, "Natural_Boulder_Crag_Cluster", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Natural_Boulder_Crag_Cluster", "pack": "17_natural_worlds_palaces.blend", "category": "natural_landscapes", "keywords": ["rock", "pathar", "boulder", "crag", "chattan", "stones", "nature"]})

    # 8. RAINSTORM STREAKS & WET RIPPLE PUDDLES (barsta hua pani)
    c = make_col("Rainstorm_Streaks_Puddles", root)
    mat_rain = make_noise_mat("V_RainDrop", (0.78, 0.90, 1.0), (0.95, 0.98, 1.0), rough=0.05, em=(0.82, 0.92, 1.0), em_str=1.8, alpha=0.65)
    wet_grd = box(c, make_noise_mat("V_WetMudPuddle", (0.05, 0.04, 0.035), (0.09, 0.075, 0.06), rough=0.08, coat=1.0, bump=0.25), (8.0, 7.0, 0.14), (0, 0, -0.07))
    parts = [wet_grd]
    # Concentric water ripple rings on wet ground + slanted falling rain streaks!
    for ri in range(6):
        rx, ry = rng.uniform(-2.5, 2.5), rng.uniform(-2.0, 2.0)
        for rr in (0.12, 0.24):
            parts.append(torus(c, mat_rain, rr, 0.008, (rx, ry, 0.015), segs=20))
    for di in range(140):
        dx, dy, dz = rng.uniform(-3.6, 3.6), rng.uniform(-3.0, 3.0), rng.uniform(0.3, 4.2)
        parts.append(cyl(c, mat_rain, 0.006, rng.uniform(0.28, 0.55), (dx, dy, dz), rot=(0.06, 0.14, 0), segs=4))
    created.append(join_asset(root, "Rainstorm_Streaks_Puddles", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Rainstorm_Streaks_Puddles", "pack": "17_natural_worlds_palaces.blend", "category": "natural_weather", "keywords": ["rain", "barish", "barsta hua pani", "monsoon", "puddle", "storm", "water drops"]})

    # 9. MULTI-COLOR FLOWERING BUSHES (bhut trh trrh ke folo walii jhadiya)
    c = make_col("Flowering_Bushes_MultiColor", root)
    parts = []
    bush_specs = [
        ((-1.45, 0.0, 0.0), 1.0, FM["red"], FM["yellow"]),
        (( 0.00, 0.2, 0.0), 1.15, FM["pink"], FM["white"]),
        (( 1.45, 0.0, 0.0), 0.95, FM["purple"], FM["saffron"]),
    ]
    for bi, ((bx, by, bz), sc, mf1, mf2) in enumerate(bush_specs):
        tips = [(bx + math.cos(i * 0.9) * 0.48 * sc, by + math.sin(i * 0.9) * 0.48 * sc, bz + 0.35 * sc + (i % 3) * 0.22 * sc, math.cos(i), math.sin(i), 0.5) for i in range(10)]
        parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_broad"], f"BushLeaf_{bi}", tips, sprig_size=0.65 * sc, cards_per_tip=3, seed=bi + 7))
        for fi in range(18):
            fang = rng.uniform(0, 6.28); frad = rng.uniform(0.18, 0.62) * sc; fz = bz + rng.uniform(0.28, 0.92) * sc
            fx, fy = bx + math.cos(fang) * frad, by + math.sin(fang) * frad
            parts.extend(_curved_petal_flower(c, mf1 if fi % 2 == 0 else mf2, FM["yellow"], (fx, fy, fz), flower_r=0.095, petals=6, layers=2, cup_deg=40.0, stem_h=0.02))
    created.append(join_asset(root, "Flowering_Bushes_MultiColor", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Flowering_Bushes_MultiColor", "pack": "17_natural_worlds_palaces.blend", "category": "natural_flora", "keywords": ["flower bush", "jhadiya", "foolo wali jhadiya", "shrub", "garden", "blossom"]})

    # 10. HERO LARGE MULTI-PETAL FLOWERS (bde fole: Red Rose, Sacred Lotus, Golden Marigold with green stems!)
    c = make_col("Hero_Large_Flowers_Lotus_Rose", root)
    parts = [
        _undulating_terrain_mesh(c, M["leaf_rich"], "LotusPadBase", 1.2, 1.2, 8, 8, lambda x, y: 0.0),
    ]
    parts.extend(_curved_petal_flower(c, FM["red"], FM["yellow"], (-1.1, 0, 0.05), flower_r=0.45, petals=9, layers=4, cup_deg=22.0, stem_h=0.75, mat_stem=M["grass"]))
    parts.extend(_curved_petal_flower(c, FM["pink"], FM["yellow"], (0.0, 0, 0.05), flower_r=0.52, petals=12, layers=3, cup_deg=32.0, stem_h=0.35, mat_stem=M["grass"]))
    parts.extend(_curved_petal_flower(c, FM["saffron"], FM["red"], (1.1, 0, 0.05), flower_r=0.44, petals=14, layers=3, cup_deg=38.0, stem_h=0.70, mat_stem=M["grass"]))
    created.append(join_asset(root, "Hero_Large_Flowers_Lotus_Rose", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Hero_Large_Flowers_Lotus_Rose", "pack": "17_natural_worlds_palaces.blend", "category": "natural_flora", "keywords": ["large flower", "bade phool", "rose", "gulab", "lotus", "kamal", "marigold", "genda"]})

    # 11. SMALL COLORFUL MEADOW WILDFLOWERS MIX (chhote phool sabhi colors)
    c = make_col("Meadow_Small_Wildflowers_Mix", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_leafy_grass"], "FlowerMeadowPatch", 4.4, 3.8, 18, 16, lambda x, y: 0.08 * math.sin(x) * math.cos(y))]
    f_tufts = [(rx := rng.uniform(-1.9, 1.9), ry := rng.uniform(-1.6, 1.6), 0.08 * math.sin(rx) * math.cos(ry)) for _ in range(38)]
    parts.append(_grass_tuft_mesh(c, M["grass"], "WildflowerGrass", f_tufts, blade_h=0.22, blades_per=6, seed=31))
    cols_list = [FM["white"], FM["yellow"], FM["red"], FM["pink"], FM["purple"], FM["blue"], FM["saffron"]]
    for fi in range(42):
        fx, fy = rng.uniform(-1.85, 1.85), rng.uniform(-1.55, 1.55)
        fz = 0.08 * math.sin(fx) * math.cos(fy)
        parts.extend(_curved_petal_flower(c, cols_list[fi % len(cols_list)], FM["yellow"], (fx, fy, fz), flower_r=rng.uniform(0.055, 0.095), petals=6, layers=1, cup_deg=65.0, stem_h=rng.uniform(0.14, 0.28)))
    created.append(join_asset(root, "Meadow_Small_Wildflowers_Mix", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Meadow_Small_Wildflowers_Mix", "pack": "17_natural_worlds_palaces.blend", "category": "natural_flora", "keywords": ["small flowers", "chote phool", "wildflowers", "colorful flowers", "daisy", "meadow"]})

    # 12. FLOWERING GRASS PLUME CLUMPS (grass wale phool)
    c = make_col("Flowering_Grass_Plume_Clumps", root)
    g_pts = [(math.cos(i * 0.8) * 0.35, math.sin(i * 0.8) * 0.35, 0.0) for i in range(10)]
    parts = [_grass_tuft_mesh(c, M["grass"], "TallFloweringGrass", g_pts, blade_h=0.68, blades_per=10, seed=92)]
    for pi in range(14):
        pang = pi * 2 * math.pi / 14; prad = rng.uniform(0.12, 0.45)
        px, py, pz = math.cos(pang) * prad, math.sin(pang) * prad, rng.uniform(0.42, 0.72)
        parts.append(cyl(c, M["grass"], 0.008, pz, (px * 0.75, py * 0.75, pz * 0.5), rot=(math.sin(pang) * 0.15, -math.cos(pang) * 0.15, 0), segs=5))
        parts.extend(_curved_petal_flower(c, [FM["white"], FM["pink"], FM["yellow"], FM["purple"]][pi % 4], FM["saffron"], (px, py, pz), flower_r=0.075, petals=7, layers=2, cup_deg=45.0, stem_h=0.01))
    created.append(join_asset(root, "Flowering_Grass_Plume_Clumps", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Flowering_Grass_Plume_Clumps", "pack": "17_natural_worlds_palaces.blend", "category": "natural_flora", "keywords": ["flowering grass", "grass wale phool", "pampas", "wild grass", "blossom"]})

    # 13. NATURAL WINDING COBBLESTONE FOREST TRAIL (raste)
    c = make_col("Natural_Winding_Trail_Path", root)
    def _trail_h(x, y):
        tx = math.sin(y * 0.45) * 1.4
        dt = abs(x - tx)
        dip = -0.14 * math.exp(-((dt / 0.95) ** 2))
        embank = 0.35 * max(0.0, dt - 1.1) + 0.15 * math.sin(x * 0.8 + y * 0.6)
        return dip + embank
    t_terr = _undulating_terrain_mesh(c, M["pbr_grass_path"], "TrailGroundMesh", 10.0, 14.0, 44, 52, _trail_h)
    parts = [t_terr]
    # Physical stepping cobblestones & trail boundary stones along curve
    for si in range(28):
        sy = -6.0 + (si / 27.0) * 12.0
        sx = math.sin(sy * 0.45) * 1.4 + rng.uniform(-0.42, 0.42)
        parts.append(_fractured_crag_rock(c, M["pbr_river_pebbles"], f"TrailCobble_{si}", (0.48, 0.38, 0.14), (sx, sy, _trail_h(sx, sy) - 0.02), seed=si + 3))
    e_tufts = []
    for _ in range(45):
        sy = rng.uniform(-5.8, 5.8)
        sx = math.sin(sy * 0.45) * 1.4 + rng.choice([-1, 1]) * rng.uniform(1.05, 2.2)
        e_tufts.append((sx, sy, _trail_h(sx, sy)))
    parts.append(_grass_tuft_mesh(c, M["grass"], "TrailEdgeGrass", e_tufts, blade_h=0.28, blades_per=7, seed=44))
    created.append(join_asset(root, "Natural_Winding_Trail_Path", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Natural_Winding_Trail_Path", "pack": "17_natural_worlds_palaces.blend", "category": "natural_landscapes", "keywords": ["path", "rasta", "raste", "trail", "pagdandi", "forest path", "cobble"]})

    # 14. GRAND ROYAL RAJPUT PALACE EXTERIOR + INTERIOR DARBAR HALL (rajao ke mhl + into wle diteliing!)
    c = make_col("Royal_Rajput_Palace_Mahal", root)
    parts = [
        # Royal Carved Marble Courtyard & Base Plinth
        box(c, M["pbr_sandstone_blocks"], (14.5, 11.5, 0.55), (0, 0, 0.275), bevel=0.04),
        box(c, M["pbr_marble_royal"], (13.8, 10.8, 0.10), (0, 0, 0.56)),
    ]
    # Walk-through Open Darbar Hall Wing at Rear (+Y=2.4) with carved arched facade!
    parts.extend(build_walkthrough_room(c, M["pbr_sandstone_blocks"], M["pbr_marble_royal"], M["pbr_red_sandstone"],
                                      w=9.8, d=4.8, h=4.2, door_w=3.2, door_h=3.2, glass_mat=M["glass"], loc=(0, 2.6, 0.6)))
    # Ashlar Sandstone Upper Wing + Carved Voussoir Grand Entryway Arch + Twin Flanking Jharokha Balconies!
    aw = _voussoir_arch_wall(c, M["pbr_sandstone_blocks"], M["pbr_red_sandstone"], width=10.6, height=4.4, depth=0.65, arch_w=3.4, arch_h=3.2, seed=77)
    for o in aw:
        o.location = (0, 0.15, 0.6)
    parts.extend(aw)
    for sx in (-1, 1):
        # Projecting carved Jharokha bay balconies left & right of palace portal
        jx = sx * 3.8
        parts.append(box(c, M["pbr_red_sandstone"], (1.6, 0.9, 0.24), (jx, -0.45, 2.45), bevel=0.02))
        for kp in (-0.55, 0.55):
            parts.append(cyl(c, M["pbr_sandstone_blocks"], 0.08, 1.45, (jx + kp, -0.78, 3.25), segs=8))
        parts.append(cone(c, M["pbr_red_sandstone"], 1.15, 0.65, 0.45, (jx, -0.45, 4.18), segs=4, smooth=False))
        # Flanking Octagonal Palace Corner Towers + Fluted Rooftop Rajput Chhatris!
        parts.append(cyl(c, M["pbr_sandstone_blocks"], 1.15, 5.4, (sx * 5.6, 0.6, 3.25), segs=8, smooth=False))
        parts.extend(_chhatri_pavilion(c, M, loc=(sx * 5.6, 0.6, 5.95), scale=0.72))

    # Central Grand Palace Rooftop Chhatri Dome
    parts.extend(_chhatri_pavilion(c, M, loc=(0.0, 2.6, 4.8), scale=1.08))

    # Courtyard Royal Marble Fountain (`Hauz`) in Forecourt!
    parts.append(cyl(c, M["pbr_marble_royal"], 1.65, 0.36, (0, -2.5, 0.78), segs=8, smooth=False))
    parts.append(cyl(c, M["pbr_water_stream"], 1.42, 0.28, (0, -2.5, 0.84), segs=16))
    parts.append(cyl(c, M["chiseled_gold_3d"], 0.14, 0.85, (0, -2.5, 1.22), segs=12))

    # INTERIOR DARBAR HALL ROYAL DETAILS (Red Carpet, Golden Sinhasan Throne, Bolsters, Brass Diyas!)
    parts.append(box(c, M["carpet_royal"], (2.2, 4.2, 0.04), (0, 2.3, 0.68)))
    parts.append(box(c, M["chiseled_gold_3d"], (1.6, 1.2, 0.45), (0, 4.1, 0.88), bevel=0.03))
    parts.append(box(c, M["chiseled_gold_3d"], (1.45, 0.18, 1.35), (0, 4.6, 1.72), bevel=0.03))
    parts.append(box(c, M["carpet_royal"], (1.15, 0.85, 0.18), (0, 4.1, 1.18), bevel=0.04))
    for bx in (-0.42, 0.42):
        parts.append(cyl(c, M["saffron"], 0.14, 0.55, (bx, 4.1, 1.38), rot=(math.pi * 0.5, 0, 0), segs=10))
        parts.append(cyl(c, M["chiseled_gold_3d"], 0.12, 1.35, (bx * 3.8, 3.8, 1.35), segs=10))
        parts.append(sphere(c, M["ember_fire_glow"], 0.10, (bx * 3.8, 3.8, 2.12), segs=10))

    created.append(join_asset(root, "Royal_Rajput_Palace_Mahal", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Royal_Rajput_Palace_Mahal", "pack": "17_natural_worlds_palaces.blend", "category": "historical_palaces", "keywords": ["palace", "mahal", "mhl", "rajmahal", "rajwada", "darbar", "throne", "jharokha", "chhatri", "fountain", "walkthrough", "interior"]})

    # 15. COMPLETE ALL-IN-ONE NATURAL VALLEY DIORAMA (Snowy Peak + Waterfall + River + Meadow + Flowers + Trail)
    c = make_col("Complete_Nature_Wonder_Valley", root)
    def _all_h(x, y):
        riv_x = math.sin(y * 0.35) * 1.4
        d_riv = abs(x - riv_x)
        bed = -0.45 * math.exp(-((d_riv / 1.1) ** 2))
        r_j = 1.0 - abs(math.sin(x * 0.7 + y * 0.5))
        mtn_back = max(0.0, (y - 1.2) * 0.72) * (0.65 + 0.45 * r_j)
        undul = 0.25 * math.sin(x * 0.5) * math.cos(y * 0.4)
        return bed + mtn_back + undul
    d_terr = _undulating_terrain_mesh(c, M["pbr_leafy_grass"], "FullValleyMesh", 18.0, 16.0, 60, 54, _all_h)
    def _ridge_snow_h(x, y):
        return max(0.0, 4.8 - 0.55 * math.hypot(x * 0.55, y * 1.1)) + (1.0 - abs(math.sin(x * 0.75 + y * 0.6))) * 1.3
    snow_ridge = _undulating_terrain_mesh(c, slope_snow_mat, "DistantAlpineRange", 16.0, 6.0, 48, 22, _ridge_snow_h)
    snow_ridge.location = (0, 5.8, 0.6)
    parts = [
        d_terr,
        cyl(c, M["pbr_water_stream"], 2.4, 0.08, (0, -2.5, -0.15), segs=24),
        snow_ridge,
        box(c, M["pbr_waterfall_foam"], (1.1, 0.25, 3.2), (0.0, 3.4, 1.5)),
    ]
    all_tufts = [(rx := rng.uniform(-5.5, 5.5), ry := rng.uniform(-5.5, 1.2), max(0.0, _all_h(rx, ry))) for _ in range(70)]
    parts.append(_grass_tuft_mesh(c, M["grass"], "AllValleyGrass", all_tufts, blade_h=0.30, blades_per=6, seed=19))
    for fi in range(24):
        fx, fy = rng.uniform(-4.5, 4.5), rng.uniform(-4.8, 0.8)
        if abs(fx) > 1.2:
            parts.extend(_curved_petal_flower(c, [FM["yellow"], FM["pink"], FM["red"], FM["white"]][fi % 4], FM["yellow"], (fx, fy, _all_h(fx, fy)), flower_r=0.11, petals=6, layers=1, cup_deg=55.0, stem_h=0.18))
    for tx, ty in [(-4.8, -1.5), (4.6, -2.2), (-5.2, 2.2), (5.0, 1.8)]:
        parts.extend(_branching_forest_tree(c, M, (tx, ty, _all_h(tx, ty)), height=3.6, pine=(ty > 1.0), seed=int(abs(tx * 31))))
    created.append(join_asset(root, "Complete_Nature_Wonder_Valley", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Complete_Nature_Wonder_Valley", "pack": "17_natural_worlds_palaces.blend", "category": "natural_landscapes", "keywords": ["full landscape", "nature valley", "waterfall mountain river", "scenery", "meadow", "snow peak", "india"]})

    render_pack_preview_grid("17_natural_worlds", created, os.path.join(PREV_DIR, "preview_17_natural_worlds.jpg"), cols_n=5, max_items=15)
    save_catalog_entries("17_natural_worlds_palaces", entries)
    out_b = os.path.join(PACKS_DIR, "17_natural_worlds_palaces.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 17 SAVED: {out_b} ({len(created)} natural world, flora, weather & palace assets)")


if __name__ == "__main__":
    build_pack()
