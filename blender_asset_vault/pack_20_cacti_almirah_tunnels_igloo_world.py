"""
Pack 20: Cacti Trees, Almirahs, Walk-Through Tunnels, Snow Igloo & Adventure World Essentials (Blender 4.4.3)
=============================================================================================================
Builds 16 high-detail exterior + walk-through interior 3D assets requested by user:
CACTUS & DESERT ("cactesh ke ped"):
 1. Giant_Saguaro_Cactus_Tree         (Fluted ribbed Saguaro trunk + 3 arms + sharp spine clusters + blooms + sand base)
 2. PricklyPear_Barrel_Cacti_Set      (Nagphani flat-pad cactus + golden barrel cacti + spiky desert agave + flowers)
 3. Desert_Oasis_Cacti_Dunes          (Rolling sand dunes, emerald oasis pool, curved palms & desert cacti rocks)

ALMIRAHS / WARDROBES ("almiira"):
 4. Royal_Wooden_Almirah_Open_Interior (Sheesham wood double-door wardrobe open 115 deg: hangers, folded clothes, locker, mirror)
 5. Modern_Steel_Godrej_Almirah_Open   (Classic steel almirah with open door, inner tijori safe vault, shelves & clothes)
 6. Heritage_Library_Cupboard_Almirah  (Glass/open carved library & antique cabinet packed with books, brass pots & drawers)

TUNNELS ("turrnel" - true walk-through / drive-through 3D passages):
 7. Mountain_Highway_Rock_Tunnel       (Rocky cliff massif + concrete portal + asphalt road + ceiling sodium lights + fans)
 8. Ancient_Underground_Stone_Tunnel   (Walk-through vaulted ashlar stone secret passage + railway/cobbles + wall torches)

IGLOO & CAVE / WORLD ESSENTIALS ("eglu ghr or bhi sab"):
 9. Snow_Igloo_Ghar_Walkthrough        (Spiral-coursed 3D ice blocks, open arch tunnel, warm glowing lamp & fur bed inside)
10. Natural_Rocky_Mountain_Cave_Den    (Walk-through mountain cave with stalactites, glowing campfire & crystal veins)
11. Traditional_Village_Kua_Well       (Brick/sandstone round village well, pulley frame, rope, brass ghada pot & wet stones)
12. Wooden_Suspension_Rope_Bridge      (Twin rock cliff ledges spanned by plank suspension bridge, cables & prayer flags)
13. Classic_Wooden_Windmill_Tower      (Timber-and-stone windmill with angled lattice canvas sails & balcony)
14. Adventure_Campsite_Tent_Bonfire    (Open canvas tent with sleeping pad & lantern + stone-ringed glowing bonfire + logs)
15. Forest_Canopy_Treehouse_Ghar       (Wooden treehouse on thick oak trunk, rope ladder, porch railing & leafy branches)
16. Coastal_Rocky_Lighthouse_Beacon    (Striped coastal lighthouse tower on wet cliff rocks with glowing Fresnel beacon)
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
    hollow_dome, make_noise_mat, render_pack_preview_grid, save_catalog_entries
)
from shoorveer_rigs import _fractured_crag_rock, _ashlar_wall_mesh
from pack_17_natural_worlds_palaces import (
    _get_flora_mats, _undulating_terrain_mesh, _branching_forest_tree
)
from pack_19_mountains_floral_bushes_vines import _batch_flowers_mesh


def _get_pack20_mats():
    fm = _get_flora_mats()
    fm.update({
        "cactus_green": make_noise_mat("V_CactusRibs", (0.08, 0.30, 0.08), (0.18, 0.44, 0.14), rough=0.64, scale=18.0, bump=0.22, sss=0.14),
        "cactus_spine": make_noise_mat("V_CactusSpine",(0.78, 0.72, 0.48), (0.94, 0.88, 0.66), rough=0.45, scale=22.0),
        "desert_sand":  make_noise_mat("V_DesertSand", (0.76, 0.56, 0.30), (0.90, 0.70, 0.42), rough=0.88, scale=8.5, bump=0.26, wave=True, stripe_axis="X"),
        "almirah_steel":make_noise_mat("V_SteelAlmirah",(0.22, 0.34, 0.44), (0.30, 0.42, 0.52), rough=0.28, metal=0.65, coat=0.45, scale=10.0),
        "mirror_glass": make_noise_mat("V_Mirror",     (0.90, 0.92, 0.95), (0.96, 0.97, 0.98), rough=0.03, metal=0.98, coat=1.0),
        "ice_block":    make_noise_mat("V_IglooIce",   (0.76, 0.88, 0.98), (0.94, 0.98, 1.00), rough=0.26, scale=7.0, bump=0.18, sss=0.42, coat=0.35),
        "igloo_fur":    make_noise_mat("V_IglooFur",   (0.32, 0.22, 0.14), (0.58, 0.42, 0.28), rough=0.88, scale=45.0, bump=0.40),
        "tent_canvas":  make_noise_mat("V_TentCanvas", (0.72, 0.42, 0.12), (0.86, 0.56, 0.18), rough=0.84, scale=28.0, bump=0.22, sss=0.20),
        "rope_manila":  make_noise_mat("V_ManilaRope", (0.48, 0.36, 0.18), (0.64, 0.50, 0.28), rough=0.86, scale=32.0, bump=0.40),
        "cloth_blue":   make_noise_mat("V_ClothBlue",  (0.10, 0.24, 0.58), (0.18, 0.36, 0.74), rough=0.78, scale=24.0),
        "cloth_teal":   make_noise_mat("V_ClothTeal",  (0.06, 0.42, 0.38), (0.14, 0.58, 0.52), rough=0.78, scale=24.0),
    })
    return fm


# ==============================================================================
# CACTUS, TUNNEL & IGLOO PROCEDURAL GEOMETRY HELPERS
# ==============================================================================
def _fluted_cactus_column(col, mat_skin, mat_spine, pts, base_r=0.22, tip_r=0.16, ribs=12, spines=True):
    """Build pleated/ribbed Saguaro or Barrel cactus arm/trunk + batched radial spine needles."""
    bm = bmesh.new()
    n_u = ribs * 2
    n_rings = max(6, len(pts))
    ring_verts = []
    # Smoothly interpolate polyline pts
    up_ref = Vector((0, 1, 0))
    for i, pt in enumerate(pts):
        t = i / max(1, len(pts) - 1)
        p = Vector(pt)
        if i == 0:
            tang = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            tang = (p - Vector(pts[-2])).normalized()
        else:
            tang = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        side = tang.cross(up_ref)
        if side.length < 1e-4:
            side = tang.cross(Vector((1, 0, 0)))
        side.normalize()
        fwd = side.cross(tang).normalized()
        r_cur = (base_r * (1.0 - t) + tip_r * t)
        if i == len(pts) - 1:
            r_cur *= 0.65
        rv = []
        for iu in range(n_u):
            ang = (iu / n_u) * 2.0 * math.pi
            # Alternating deep valleys & crisp ridges!
            rib_f = 1.0 + (0.16 if iu % 2 == 0 else -0.14)
            rr = r_cur * rib_f
            wp = p + side * (math.cos(ang) * rr) + fwd * (math.sin(ang) * rr)
            rv.append(bm.verts.new(wp))
        ring_verts.append(rv)
    for ri in range(len(ring_verts) - 1):
        for iu in range(n_u):
            inext = (iu + 1) % n_u
            bm.faces.new((ring_verts[ri][iu], ring_verts[ri][inext], ring_verts[ri + 1][inext], ring_verts[ri + 1][iu])).smooth = True
    tip_p = Vector(pts[-1]) + (Vector(pts[-1]) - Vector(pts[-2])).normalized() * (tip_r * 0.45)
    v_cap = bm.verts.new(tip_p)
    for iu in range(n_u):
        inext = (iu + 1) % n_u
        bm.faces.new((ring_verts[-1][iu], ring_verts[-1][inext], v_cap)).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    spine_pts = []
    if spines:
        for ri in range(1, len(ring_verts)):
            p_cen = sum((v.co for v in ring_verts[ri]), Vector((0, 0, 0))) / n_u
            for iu in range(0, n_u, 2):
                p_ridge = ring_verts[ri][iu].co.copy()
                spine_pts.append((p_ridge, (p_ridge - p_cen).normalized()))
    me = bpy.data.meshes.new("FlutedCactus_Mesh"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("FlutedCactus", me); ob.data.materials.append(mat_skin)
    out = [link(ob, col)]

    if spines and spine_pts:
        bm_s = bmesh.new()
        for p_ridge, nrm in spine_pts:
            for sp_k in (-1, 0, 1):
                d_vec = (nrm + Vector((sp_k * 0.25, 0.0, 0.18))).normalized()
                v0 = bm_s.verts.new(p_ridge + Vector((0, 0.004, 0)))
                v1 = bm_s.verts.new(p_ridge - Vector((0, 0.004, 0)))
                v2 = bm_s.verts.new(p_ridge + d_vec * 0.065)
                bm_s.faces.new((v0, v1, v2))
        me_s = bpy.data.meshes.new("CactusSpines_Mesh"); bm_s.to_mesh(me_s); bm_s.free()
        ob_s = bpy.data.objects.new("CactusSpines", me_s); ob_s.data.materials.append(mat_spine)
        out.append(link(ob_s, col))
    return out


def _tunnel_arch_tube_shell(col, mat_outer, mat_inner, width=5.6, height=4.4, length=10.0, thick=0.55):
    """Build a true hollow horseshoe-arched walk/drive-through tunnel vault (open front & back ends!)."""
    bm = bmesh.new()
    segs_arc = 14
    y_steps = 8
    inner_rings, outer_rings = [], []
    # Cross-section profile: vertical side walls (0..1.8m) + horseshoe arch overhead
    def _profile_pts(rx, h_wall, h_arch):
        pts_2d = [(-rx, 0.0), (-rx, h_wall * 0.5), (-rx, h_wall)]
        for i in range(1, segs_arc):
            ang = math.pi - (i / segs_arc) * math.pi
            pts_2d.append((math.cos(ang) * rx, h_wall + math.sin(ang) * (h_arch - h_wall)))
        pts_2d.extend([(rx, h_wall), (rx, h_wall * 0.5), (rx, 0.0)])
        return pts_2d

    p_in = _profile_pts(width * 0.5, height * 0.45, height)
    p_out = _profile_pts(width * 0.5 + thick, height * 0.45, height + thick)
    n_p = len(p_in)

    for iy in range(y_steps + 1):
        vy = (iy / y_steps - 0.5) * length
        inner_rings.append([bm.verts.new((px, vy, pz)) for (px, pz) in p_in])
        outer_rings.append([bm.verts.new((px, vy, pz)) for (px, pz) in p_out])

    # Inner vault & outer shell quads
    for iy in range(y_steps):
        for ip in range(n_p - 1):
            f1 = bm.faces.new((inner_rings[iy][ip], inner_rings[iy + 1][ip], inner_rings[iy + 1][ip + 1], inner_rings[iy][ip + 1]))
            f1.smooth = True
            f1.material_index = 1
            f2 = bm.faces.new((outer_rings[iy][ip], outer_rings[iy][ip + 1], outer_rings[iy + 1][ip + 1], outer_rings[iy + 1][ip]))
            f2.smooth = True
            f2.material_index = 0
    # Front & Back horseshoe end-cap portals
    for end_i, flip in ((0, False), (y_steps, True)):
        for ip in range(n_p - 1):
            v0, v1 = inner_rings[end_i][ip], inner_rings[end_i][ip + 1]
            v2, v3 = outer_rings[end_i][ip + 1], outer_rings[end_i][ip]
            f = bm.faces.new((v3, v2, v1, v0) if flip else (v0, v1, v2, v3))
            f.material_index = 0
    # Base wall footings closing bottom
    for iy in range(y_steps):
        bm.faces.new((outer_rings[iy][0], outer_rings[iy + 1][0], inner_rings[iy + 1][0], inner_rings[iy][0]))
        bm.faces.new((inner_rings[iy][-1], inner_rings[iy + 1][-1], outer_rings[iy + 1][-1], outer_rings[iy][-1]))

    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("TunnelVault_Mesh"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("TunnelVault", me)
    ob.data.materials.append(mat_outer)
    ob.data.materials.append(mat_inner)
    return link(ob, col)


# ==============================================================================
# BUILD ALL 16 PACK 20 HERO ASSETS
# ==============================================================================
def build_pack():
    new_pack_scene()
    M = get_mats()
    FM = _get_pack20_mats()
    root = make_col("Pack20_Cacti_Almirah_Tunnels_Igloo")
    entries, created = [], []
    rng = random.Random(2020)

    # --------------------------------------------------------------------------
    # PART A: 3 CACTUS & DESERT SETS ("cactesh ke ped")
    # --------------------------------------------------------------------------

    # 1. GIANT SAGUARO CACTUS TREE
    c = make_col("Giant_Saguaro_Cactus_Tree", root)
    parts = [_undulating_terrain_mesh(c, FM["desert_sand"], "SaguaroSandBase", 3.6, 3.6, 16, 16, lambda x, y: 0.08 * math.sin(x * 1.4))]
    trunk_pts = [(0, 0, 0.0), (0.04, 0.02, 1.0), (0.02, -0.02, 2.2), (0, 0, 3.4), (0, 0, 4.4)]
    parts.extend(_fluted_cactus_column(c, FM["cactus_green"], FM["cactus_spine"], trunk_pts, base_r=0.30, tip_r=0.25, ribs=14, spines=True))
    # 3 Curved Saguaro Arms bursting outward then upward
    arm_specs = [
        ([(0.22, 0.0, 1.85), (0.72, 0.05, 1.75), (0.98, 0.08, 2.15), (1.02, 0.08, 3.15), (1.00, 0.06, 3.75)], 0.21, 0.17),
        ([(-0.22, 0.05, 2.35), (-0.68, 0.0, 2.28), (-0.92, -0.05, 2.70), (-0.94, -0.05, 3.55), (-0.92, -0.04, 4.05)], 0.19, 0.15),
        ([(0.02, 0.22, 2.75), (0.04, 0.65, 2.68), (0.06, 0.85, 3.05), (0.05, 0.85, 3.85)], 0.17, 0.14),
    ]
    for apts, br, tr in arm_specs:
        parts.extend(_fluted_cactus_column(c, FM["cactus_green"], FM["cactus_spine"], apts, base_r=br, tip_r=tr, ribs=10, spines=True))
    # Crown white & yellow Saguaro blossoms at column tips!
    parts.extend(_batch_flowers_mesh(c, FM["white"], FM["yellow"], "SaguaroBlooms", [
        ((0.0, 0.0, 4.48), (0, 0, 1), 0.14, 8, 2, 35.0),
        ((1.0, 0.06, 3.82), (0, 0, 1), 0.11, 7, 2, 35.0),
        ((-0.92, -0.04, 4.12), (0, 0, 1), 0.11, 7, 2, 35.0),
    ]))
    parts.append(_fractured_crag_rock(c, M["pbr_red_sandstone"], "CactusSandRock", (1.0, 0.8, 0.5), (-0.7, -0.5, 0.15), seed=14))
    created.append(join_asset(root, "Giant_Saguaro_Cactus_Tree", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Giant_Saguaro_Cactus_Tree", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "desert_flora", "keywords": ["cactus", "cactesh", "cactus ka ped", "saguaro", "nagphani", "desert plant", "thorny tree"]})

    # 2. PRICKLY PEAR (NAGPHANI), GOLDEN BARREL CACTI & AGAVE SET
    c = make_col("PricklyPear_Barrel_Cacti_Set", root)
    parts = [_undulating_terrain_mesh(c, FM["desert_sand"], "NagphaniGround", 4.6, 3.4, 18, 14, lambda x, y: 0.06 * math.cos(x))]
    # Multi-pad Prickly Pear (`Nagphani`) on left (-1.0)
    pad_specs = [
        ((-1.05, 0.0, 0.30), (0.05, 0.0, 0.1), (0.30, 0.09, 0.38)),
        ((-1.32, 0.04, 0.82), (0.0, 0.25, 0.2), (0.26, 0.08, 0.32)),
        ((-0.78, -0.05, 0.84), (0.0, -0.22, -0.15), (0.26, 0.08, 0.32)),
        ((-1.45, 0.06, 1.28), (0.1, 0.35, 0.2), (0.20, 0.07, 0.26)),
        ((-0.65, -0.08, 1.30), (-0.08, -0.28, -0.1), (0.20, 0.07, 0.25)),
        ((-1.05, 0.10, 1.25), (0.15, 0.05, 0.5), (0.22, 0.07, 0.27)),
    ]
    for ploc, prot, psc in pad_specs:
        parts.append(sphere(c, FM["cactus_green"], 1.0, ploc, rot=prot, scale=psc, segs=14))
    parts.extend(_batch_flowers_mesh(c, FM["yellow"], FM["red"], "NagphaniYellowBlooms", [
        ((-1.48, 0.08, 1.56), (0, 0, 1), 0.09, 7, 2, 42.0),
        ((-0.62, -0.10, 1.56), (0, 0, 1), 0.09, 7, 2, 42.0),
    ]))
    parts.extend(_batch_flowers_mesh(c, FM["red"], FM["saffron"], "NagphaniRedFruits", [
        ((-1.05, 0.10, 1.54), (0, 0, 1), 0.08, 6, 2, 24.0),
    ]))
    # Ribbed Golden Barrel Cacti cluster in center (0.2)
    for bx, by, bh, br in [(0.15, 0.0, 0.85, 0.42), (0.72, -0.35, 0.52, 0.28), (-0.20, 0.45, 0.44, 0.24)]:
        parts.extend(_fluted_cactus_column(c, FM["cactus_green"], FM["cactus_spine"],
                                           [(bx, by, 0.02), (bx, by, bh * 0.45), (bx, by, bh * 0.85), (bx, by, bh)],
                                           base_r=br, tip_r=br * 0.72, ribs=16, spines=True))
    # Spiky Desert Agave / Aloe rosette on right (1.45)
    for ai in range(16):
        ang = ai * 2.0 * math.pi / 16 + (ai % 2) * 0.15
        pitch = math.radians(28 + (ai % 3) * 18)
        parts.append(cone(c, FM["cactus_green"], 0.11, 0.012, 0.82,
                          (1.45 + math.cos(ang) * 0.30, 0.0 + math.sin(ang) * 0.30, 0.26),
                          rot=(math.sin(ang) * pitch, -math.cos(ang) * pitch, ang), scale=(1.0, 0.45, 1.0), segs=6))
    created.append(join_asset(root, "PricklyPear_Barrel_Cacti_Set", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "PricklyPear_Barrel_Cacti_Set", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "desert_flora", "keywords": ["nagphani", "prickly pear", "barrel cactus", "agave", "aloe", "cactus", "cactesh", "desert plants"]})

    # 3. DESERT OASIS PALMS & CACTUS DUNES
    c = make_col("Desert_Oasis_Cacti_Dunes", root)
    def _oasis_h(x, y):
        r = math.hypot(x * 0.85, y)
        pond = -0.68 * math.exp(-((r / 2.6) ** 2.2))
        dunes = 0.85 * math.sin(x * 0.32 + y * 0.22) ** 2 + 0.45 * max(0.0, (r - 3.2) * 0.32)
        return pond + dunes
    o_terr = _undulating_terrain_mesh(c, FM["desert_sand"], "OasisDunesMesh", 14.0, 12.0, 48, 42, _oasis_h)
    o_pool = cyl(c, M["pbr_water_stream"], 2.75, 0.10, (0, 0, -0.18), segs=28)
    parts = [o_terr, o_pool]
    # Curved Date Palm Trees at oasis shore
    for px, py, tilt_x in [(-2.6, 1.4, -0.4), (2.4, 1.8, 0.5), (-1.9, -2.4, -0.2)]:
        pz = _oasis_h(px, py)
        top = (px + tilt_x, py + 0.2, pz + 3.4)
        parts.append(tube_curve(c, M["palm_bark"], [(px, py, pz), (px + tilt_x * 0.4, py, pz + 1.8), top], rad=0.14, res=4))
        palm_tips = [(top[0] + math.cos(k * 0.9) * 1.1, top[1] + math.sin(k * 0.9) * 1.1, top[2] - 0.15, math.cos(k * 0.9), math.sin(k * 0.9), -0.3) for k in range(7)]
        parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_palm"], f"OasisPalm_{px}", palm_tips, sprig_size=1.25, cards_per_tip=3, seed=int(abs(px * 10))))
    # Flanking Giant Cacti on surrounding dunes
    for cx, cy in [(4.2, -1.6), (-4.5, 0.4)]:
        cz = _oasis_h(cx, cy)
        parts.extend(_fluted_cactus_column(c, FM["cactus_green"], FM["cactus_spine"],
                                           [(cx, cy, cz), (cx, cy, cz + 1.4), (cx, cy, cz + 2.6)], base_r=0.22, tip_r=0.18, ribs=12, spines=False))
        parts.extend(_fluted_cactus_column(c, FM["cactus_green"], FM["cactus_spine"],
                                           [(cx + 0.16, cy, cz + 1.2), (cx + 0.62, cy, cz + 1.2), (cx + 0.70, cy, cz + 2.1)], base_r=0.14, tip_r=0.12, ribs=10, spines=False))
    created.append(join_asset(root, "Desert_Oasis_Cacti_Dunes", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Desert_Oasis_Cacti_Dunes", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "desert_landscapes", "keywords": ["desert oasis", "registan", "sand dunes", "palm", "cactus", "cactesh", "thar", "water hole"]})

    # --------------------------------------------------------------------------
    # PART B: 3 REALISTIC ALMIRAH / WARDROBE MODELS ("almiira")
    # --------------------------------------------------------------------------

    # 4. ROYAL WOODEN ALMIRAH WITH OPEN DOOR & PACKED CLOTHING INTERIOR
    c = make_col("Royal_Wooden_Almirah_Open_Interior", root)
    parts = [
        # Outer cabinet box: Left wall, Right wall, Back, Top crown cornice, Bottom plinth & 4 carved feet
        box(c, M["wood_polish"], (0.06, 0.72, 2.10), (-0.72, 0.0, 1.15), bevel=0.01),
        box(c, M["wood_polish"], (0.06, 0.72, 2.10), ( 0.72, 0.0, 1.15), bevel=0.01),
        box(c, M["wood_polish"], (1.50, 0.05, 2.10), ( 0.00, 0.34, 1.15), bevel=0.01),
        box(c, M["wood_polish"], (1.58, 0.80, 0.10), ( 0.00, -0.02, 2.22), bevel=0.02),
        box(c, M["wood_polish"], (1.52, 0.74, 0.10), ( 0.00, 0.00, 0.14), bevel=0.01),
        # Internal divider + shelves!
        box(c, M["wood_polish"], (0.04, 0.64, 1.98), (0.0, 0.02, 1.18)),
        box(c, M["wood_polish"], (0.68, 0.64, 0.04), (-0.36, 0.02, 1.80)),  # Top left shelf
        box(c, M["wood_polish"], (0.68, 0.64, 0.04), (-0.36, 0.02, 0.62)),  # Bottom left shelf
        box(c, M["wood_polish"], (0.68, 0.64, 0.04), ( 0.36, 0.02, 1.68)),  # Right upper shelf
        box(c, M["wood_polish"], (0.68, 0.64, 0.04), ( 0.36, 0.02, 1.18)),  # Right mid shelf
        box(c, M["wood_polish"], (0.68, 0.64, 0.04), ( 0.36, 0.02, 0.68)),  # Right lower shelf
        # Steel hanging rod on Left side + 3 Hanging Shirts/Coats on hangers!
        cyl(c, M["steel"], 0.015, 0.66, (-0.36, 0.0, 1.72), rot=(0, math.pi * 0.5, 0), segs=8),
    ]
    for fx, fcol in [(-0.52, FM["cloth_blue"]), (-0.36, FM["red"]), (-0.20, FM["cloth_teal"])]:
        parts.append(box(c, fcol, (0.11, 0.42, 0.74), (fx, 0.02, 1.32), bevel=0.025))
        parts.append(cyl(c, M["gold"], 0.008, 0.08, (fx, 0.02, 1.70), segs=5))
    # Neatly folded clothes stacks on right shelves!
    for sz_s, cols_s in [(1.72, [FM["yellow"], FM["saffron"], FM["pink"]]), (1.22, [FM["cloth_blue"], FM["white"], FM["red"]]), (0.72, [FM["cloth_teal"], FM["white"]])]:
        for si, sc_m in enumerate(cols_s):
            parts.append(box(c, sc_m, (0.38, 0.36, 0.09), (0.36, 0.02, sz_s + si * 0.095), bevel=0.02))
    # 4 Carved corner legs
    for lx in (-0.66, 0.66):
        for ly in (-0.30, 0.28):
            parts.append(cyl(c, M["wood_polish"], 0.045, 0.12, (lx, ly, 0.06), segs=8))
    # Left Door closed cleanly with carved panel + brass handle
    parts.append(box(c, M["wood_polish"], (0.71, 0.05, 1.98), (-0.36, -0.36, 1.18), bevel=0.01))
    parts.append(cyl(c, M["gold"], 0.018, 0.22, (-0.06, -0.40, 1.18), segs=8))
    # Right Door SWUNG OPEN 115 degrees revealing interior & full inside mirror!
    ang_o = math.radians(115)
    hinge = Vector((0.72, -0.36, 1.18))
    door_ctr = hinge + Vector((-math.cos(ang_o) * 0.355, -math.sin(ang_o) * 0.355, 0))
    parts.append(box(c, M["wood_polish"], (0.71, 0.05, 1.98), door_ctr, rot=(0, 0, ang_o), bevel=0.01))
    mir_ctr = hinge + Vector((-math.cos(ang_o) * 0.355 + math.sin(ang_o) * 0.03, -math.sin(ang_o) * 0.355 - math.cos(ang_o) * 0.03, 0.04))
    parts.append(box(c, FM["mirror_glass"], (0.48, 0.012, 1.55), mir_ctr, rot=(0, 0, ang_o)))
    created.append(join_asset(root, "Royal_Wooden_Almirah_Open_Interior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Royal_Wooden_Almirah_Open_Interior", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "household_furniture", "keywords": ["almirah", "almira", "almiira", "wardrobe", "cupboard", "kabad", "wooden almirah", "clothes", "mirror"]})

    # 5. MODERN INDIAN STEEL GODREJ ALMIRAH (OPEN DOOR + TIJORI LOCKER + SHELVES)
    c = make_col("Modern_Steel_Godrej_Almirah_Open", root)
    parts = [
        box(c, FM["almirah_steel"], (0.04, 0.62, 1.98), (-0.54, 0.0, 1.07), bevel=0.008),
        box(c, FM["almirah_steel"], (0.04, 0.62, 1.98), ( 0.54, 0.0, 1.07), bevel=0.008),
        box(c, FM["almirah_steel"], (1.12, 0.04, 1.98), ( 0.00, 0.29, 1.07), bevel=0.008),
        box(c, FM["almirah_steel"], (1.12, 0.64, 0.05), ( 0.00, 0.00, 2.08), bevel=0.008),
        box(c, FM["almirah_steel"], (1.12, 0.64, 0.08), ( 0.00, 0.00, 0.09), bevel=0.008),
        box(c, FM["almirah_steel"], (1.04, 0.56, 0.03), ( 0.00, 0.02, 1.56)),  # Top locker bottom
        box(c, FM["almirah_steel"], (1.04, 0.56, 0.03), ( 0.00, 0.02, 1.08)),
        box(c, FM["almirah_steel"], (1.04, 0.56, 0.03), ( 0.00, 0.02, 0.58)),
        # Internal Tijori Lock-Safe Door on top right
        box(c, M["steel"], (0.48, 0.03, 0.44), (0.26, -0.24, 1.80), bevel=0.008),
        cyl(c, M["gold"], 0.025, 0.04, (0.08, -0.27, 1.80), rot=(math.pi * 0.5, 0, 0), segs=10),
    ]
    # Folded clothes + gold/cash locker box inside steel almirah
    parts.append(box(c, FM["red"], (0.42, 0.34, 0.14), (-0.26, 0.02, 1.65), bevel=0.02))
    parts.append(box(c, FM["saffron"], (0.42, 0.34, 0.12), (-0.26, 0.02, 1.16), bevel=0.02))
    parts.append(box(c, M["gold"], (0.34, 0.28, 0.14), (0.24, 0.02, 1.17), bevel=0.015))
    parts.append(box(c, FM["cloth_blue"], (0.46, 0.36, 0.14), (0.0, 0.02, 0.67), bevel=0.02))
    # Right steel door closed + Full mirror + Left door swung open 110 deg!
    parts.append(box(c, FM["almirah_steel"], (0.53, 0.035, 1.94), (0.27, -0.31, 1.07), bevel=0.008))
    parts.append(box(c, FM["mirror_glass"], (0.36, 0.012, 1.35), (0.28, -0.335, 1.12)))
    parts.append(cyl(c, M["steel"], 0.015, 0.18, (0.05, -0.345, 1.08), segs=8))
    ang_l = math.radians(-110)
    hinge_l = Vector((-0.54, -0.31, 1.07))
    l_ctr = hinge_l + Vector((math.cos(ang_l) * 0.265, math.sin(ang_l) * 0.265, 0))
    parts.append(box(c, FM["almirah_steel"], (0.53, 0.035, 1.94), l_ctr, rot=(0, 0, ang_l), bevel=0.008))
    created.append(join_asset(root, "Modern_Steel_Godrej_Almirah_Open", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Modern_Steel_Godrej_Almirah_Open", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "household_furniture", "keywords": ["steel almirah", "godrej almirah", "almiira", "almira", "locker", "tijori", "cupboard", "safe"]})

    # 6. HERITAGE LIBRARY & CROCKERY CUPBOARD ALMIRAH
    c = make_col("Heritage_Library_Cupboard_Almirah", root)
    parts = [
        box(c, M["wood_polish"], (0.06, 0.50, 2.20), (-0.82, 0.0, 1.10), bevel=0.01),
        box(c, M["wood_polish"], (0.06, 0.50, 2.20), ( 0.82, 0.0, 1.10), bevel=0.01),
        box(c, M["wood_polish"], (1.68, 0.04, 2.20), ( 0.00, 0.23, 1.10)),
        box(c, M["wood_polish"], (1.76, 0.56, 0.10), ( 0.00, -0.02, 2.22), bevel=0.02),
        # Lower base sideboard drawers
        box(c, M["wood_polish"], (1.64, 0.52, 0.62), (0.0, 0.0, 0.31), bevel=0.01),
    ]
    for dx in (-0.42, 0.42):
        parts.append(box(c, M["wood_polish"], (0.72, 0.04, 0.46), (dx, -0.26, 0.34), bevel=0.01))
        parts.append(cyl(c, M["gold"], 0.02, 0.05, (dx, -0.29, 0.34), rot=(math.pi * 0.5, 0, 0), segs=8))
    # Upper display shelves packed with books & brass/ceramic vessels
    book_cols = [FM["red"], FM["cloth_blue"], FM["yellow"], FM["cloth_teal"], FM["saffron"], M["leather_saddle"]]
    for sz in (0.72, 1.20, 1.68):
        parts.append(box(c, M["wood_polish"], (1.58, 0.44, 0.04), (0.0, 0.01, sz)))
        for bi in range(11):
            bx = -0.68 + bi * 0.105
            if (bi + int(sz * 10)) % 5 == 4:
                parts.append(cyl(c, M["gold"], 0.055, 0.24, (bx + 0.02, 0.0, sz + 0.14), segs=10))
            else:
                parts.append(box(c, book_cols[(bi + int(sz * 3)) % len(book_cols)], (0.075, 0.24, rng.uniform(0.24, 0.34)), (bx, 0.0, sz + 0.17), bevel=0.008))
    created.append(join_asset(root, "Heritage_Library_Cupboard_Almirah", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Heritage_Library_Cupboard_Almirah", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "household_furniture", "keywords": ["bookshelf", "cupboard", "almirah", "almiira", "cabinet", "library", "showcase", "wooden furniture"]})

    # --------------------------------------------------------------------------
    # PART C: 2 WALK-THROUGH TUNNELS ("turrnel")
    # --------------------------------------------------------------------------

    # 7. MOUNTAIN HIGHWAY ROCK TUNNEL (Drive-through inside + mountain over portal!)
    c = make_col("Mountain_Highway_Rock_Tunnel", root)
    parts = [
        _tunnel_arch_tube_shell(c, M["concrete"], M["concrete"], width=6.4, height=4.8, length=10.5, thick=0.58),
        # Continuous double-lane asphalt road running cleanly straight through the tunnel bore!
        box(c, M["asphalt"], (7.2, 13.5, 0.18), (0.0, 0.0, -0.09)),
        box(c, FM["yellow"], (0.14, 13.2, 0.02), (0.0, 0.0, 0.01)),
    ]
    for sx in (-2.9, 2.9):
        parts.append(box(c, M["white_paint"], (0.12, 13.2, 0.02), (sx, 0.0, 0.01)))
        # Sidewalk curbs inside tunnel
        parts.append(box(c, M["concrete"], (0.45, 10.6, 0.22), (sx * 1.06, 0.0, 0.11)))
    # Front concrete portal retaining headwall + warning chevrons
    parts.append(box(c, M["concrete"], (8.8, 0.55, 1.35), (0.0, -5.2, 5.15), bevel=0.04))
    parts.append(box(c, FM["saffron"], (1.2, 0.58, 0.35), (0.0, -5.2, 5.15)))
    # Yellow glowing overhead sodium tunnel lights running down the entire bore ceiling!
    for ly in (-4.0, -1.5, 1.0, 3.5):
        parts.append(box(c, M["amber_glow"], (1.1, 0.32, 0.12), (0.0, ly, 4.72)))
        parts.append(cyl(c, M["steel"], 0.34, 0.85, (1.55, ly, 4.10), rot=(math.pi * 0.5, 0, 0), segs=12))
    # Sculpted green-rock hillside mountain mound enveloping the tunnel cleanly while leaving both road portals 100% open!
    def _tun_hill_h(x, y):
        # High arched ridge over |y| < 4.5, sloping smoothly to ground at ends (|y| > 5.2) & sides
        along = math.exp(-((y / 4.2) ** 2))
        arch = max(0.0, 7.6 * math.exp(-((x / 5.4) ** 2)) * along)
        # Keep doorway corridor |x| < 3.55 below tunnel portal at |y| > 4.6 open!
        return arch + 0.18 * math.sin(x * 0.9) * math.cos(y * 0.7)
    hill_m = _undulating_terrain_mesh(c, M["pbr_cliff"], "TunnelMountainOver", 14.5, 10.0, 44, 34, _tun_hill_h)
    parts.append(hill_m)
    parts.extend(_branching_forest_tree(c, M, (-4.6, -2.5, _tun_hill_h(-4.6, -2.5) - 0.1), height=2.6, pine=True, seed=71))
    parts.extend(_branching_forest_tree(c, M, ( 4.8, -1.8, _tun_hill_h( 4.8, -1.8) - 0.1), height=2.8, pine=True, seed=72))
    created.append(join_asset(root, "Mountain_Highway_Rock_Tunnel", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mountain_Highway_Rock_Tunnel", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "infrastructure_tunnels", "keywords": ["tunnel", "turrnel", "highway tunnel", "mountain tunnel", "road tunnel", "walkthrough", "underground road"]})

    # 8. ANCIENT UNDERGROUND STONE VAULT & RAILWAY TUNNEL
    c = make_col("Ancient_Underground_Stone_Tunnel", root)
    parts = [
        _tunnel_arch_tube_shell(c, M["pbr_castle_broken"], M["pbr_fort_wall"], width=4.8, height=4.0, length=10.0, thick=0.55),
        box(c, M["pbr_mud_battle"], (6.0, 11.6, 0.18), (0.0, 0.0, -0.09)),
    ]
    # Steel narrow-gauge railway tracks + timber sleepers inside the tunnel!
    for ty in range(-5, 6):
        parts.append(box(c, M["wood_polish"], (2.2, 0.22, 0.10), (0.0, ty * 1.0, 0.05)))
    for tx in (-0.75, 0.75):
        parts.append(box(c, M["rust"], (0.10, 11.4, 0.12), (tx, 0.0, 0.14)))
    # Glowing wall sconces / torches mounted inside left & right stone tunnel walls
    for ty in (-3.2, 0.0, 3.2):
        for sx in (-1, 1):
            parts.append(cyl(c, M["iron"], 0.04, 0.45, (sx * 2.22, ty, 1.85), rot=(0, sx * 0.45, 0), segs=6))
            parts.append(sphere(c, M["ember_fire_glow"], 0.11, (sx * 2.10, ty, 2.08), segs=10))
    created.append(join_asset(root, "Ancient_Underground_Stone_Tunnel", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Ancient_Underground_Stone_Tunnel", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "infrastructure_tunnels", "keywords": ["stone tunnel", "train tunnel", "secret tunnel", "dungeon", "turrnel", "underground", "mine tunnel", "railway"]})

    # --------------------------------------------------------------------------
    # PART D: SNOW IGLOO GHAR & WORLD ESSENTIALS ("eglu ghr or bhi sab")
    # --------------------------------------------------------------------------

    # 9. SNOW IGLOO HOUSE (EGLU GHAR - Walk-through Interior + Coursed Ice Blocks!)
    c = make_col("Snow_Igloo_Ghar_Walkthrough", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_snow"], "IglooSnowGround", 7.2, 7.2, 24, 24, lambda x, y: 0.14 * math.sin(x * 0.7) * math.cos(y * 0.7)),
    ]
    # Hollow interior ice dome + true 3D spiraling ice blocks around exterior for iconic igloo block masonry!
    parts.append(hollow_dome(c, FM["ice_block"], r=2.35, loc=(0, 0.35, 0.0), scale=(1.0, 1.0, 0.96), segs=24, thickness=0.28))
    # Build staggered physical beveled ice bricks lying tangent to the igloo dome sphere (skip front entrance aperture!)
    for ring_i in range(5):
        phi = (ring_i + 0.38) * (math.pi * 0.42 / 5.0)
        rc = math.cos(phi) * 2.38
        zc = math.sin(phi) * 2.24 + 0.12
        n_b = max(7, int(18 - ring_i * 2.4))
        for bi in range(n_b):
            ang = (bi + 0.5 * ring_i) * (2.0 * math.pi / n_b)
            bx, by = math.cos(ang) * rc, 0.35 + math.sin(ang) * rc
            if ring_i < 2 and by < -1.1 and abs(bx) < 0.78:
                continue
            rad_nrm = Vector((bx, by - 0.35, zc - 0.12)).normalized()
            q_blk = rad_nrm.to_track_quat("Y", "Z").to_euler()
            blk_w = (2.0 * math.pi * rc / n_b) * 0.90
            parts.append(box(c, FM["ice_block"], (blk_w, 0.24, 0.38), (bx, by, zc), rot=q_blk, bevel=0.035))
    # Smooth snow keystone cap crowning the igloo zenith
    parts.append(sphere(c, FM["ice_block"], 0.62, (0.0, 0.35, 2.25), scale=(1.0, 1.0, 0.32), segs=14))
    # Extended Arctic arched entrance tunnel protruding toward front (-Y)
    tun = _tunnel_arch_tube_shell(c, FM["ice_block"], FM["ice_block"], width=1.28, height=1.35, length=1.65, thick=0.26)
    tun.location = (0.0, -2.15, 0.0)
    parts.append(tun)
    # Cozy warm INTERIOR inside the Igloo: Glowing oil lamp + Snow bed shelf + Fur hide blankets!
    parts.append(box(c, M["pbr_snow"], (2.2, 1.15, 0.32), (0.0, 1.35, 0.16), bevel=0.04))
    parts.append(box(c, FM["igloo_fur"], (1.95, 0.95, 0.08), (0.0, 1.35, 0.36), bevel=0.03))
    parts.append(cyl(c, M["stone"] if "stone" in M else M["rock"], 0.24, 0.12, (0.0, 0.25, 0.08), segs=12))
    parts.append(sphere(c, M["ember_fire_glow"], 0.14, (0.0, 0.25, 0.22), segs=12))
    created.append(join_asset(root, "Snow_Igloo_Ghar_Walkthrough", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Snow_Igloo_Ghar_Walkthrough", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "world_shelters", "keywords": ["igloo", "eglu", "igloo ghar", "eglu ghr", "snow house", "ice house", "arctic", "eskimo", "walkthrough"]})

    # 10. NATURAL ROCKY MOUNTAIN CAVE (GUFA - Walk-through interior + Stalactites + Campfire)
    c = make_col("Natural_Rocky_Mountain_Cave_Den", root)
    parts = [
        _tunnel_arch_tube_shell(c, M["pbr_cliff"], M["pbr_rock_cracked"], width=4.6, height=3.8, length=7.5, thick=1.15),
        box(c, M["pbr_mud_battle"], (7.5, 9.5, 0.24), (0.0, 0.0, -0.10)),
    ]
    # Close rear cavern back wall + rock boulders enveloping outside
    parts.append(_fractured_crag_rock(c, M["pbr_cliff"], "CaveBackWall", (5.5, 2.5, 4.4), (0.0, 3.8, 2.0), seed=31))
    parts.append(_fractured_crag_rock(c, M["pbr_cliff"], "CaveArchHood", (6.2, 3.6, 2.2), (0.0, -0.6, 4.5), seed=32))
    # Ceiling rock stalactites inside cavern!
    for si in range(9):
        sx, sy = rng.uniform(-1.4, 1.4), rng.uniform(-2.4, 2.4)
        parts.append(cone(c, M["pbr_rock_cracked"], 0.14, 0.015, rng.uniform(0.55, 1.15), (sx, sy, 3.25), rot=(math.pi, 0, 0), segs=7))
    # Glowing cavern campfire + crystalline mineral cluster inside
    parts.append(sphere(c, M["ember_fire_glow"], 0.22, (0.0, 0.5, 0.18), segs=10))
    parts.append(cone(c, M["cyan_glow"], 0.14, 0.02, 0.65, (-1.6, 1.8, 0.35), rot=(0.2, 0.3, 0), segs=5))
    created.append(join_asset(root, "Natural_Rocky_Mountain_Cave_Den", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Natural_Rocky_Mountain_Cave_Den", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "natural_landscapes", "keywords": ["cave", "gufa", "cavern", "rock cave", "den", "stalactite", "mountain cave", "walkthrough"]})

    # 11. TRADITIONAL INDIAN VILLAGE WELL (`KUA` with pulley, rope & brass pot)
    c = make_col("Traditional_Village_Kua_Well", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_grass_path"], "WellCourtyard", 5.2, 5.2, 16, 16, lambda x, y: 0.02),
        # Stone paved base apron + hollow well masonry wall!
        cyl(c, M["pbr_sandstone_blocks"], 1.85, 0.16, (0, 0, 0.08), segs=24),
        cyl(c, M["pbr_water_stream"], 0.85, 0.12, (0, 0, 0.28), segs=20),
    ]
    # Circular brick well cylinder ring built of 24 wedge blocks (hollow inside so water shows!)
    for wi in range(20):
        ang = wi * 2.0 * math.pi / 20
        parts.append(box(c, M["brick_old"], (0.36, 0.28, 0.95), (math.cos(ang) * 1.02, math.sin(ang) * 1.02, 0.56), rot=(0, 0, ang + math.pi * 0.5), bevel=0.02))
    # Wooden A-frame pulley gantry + crossbeam + spinning wheel + hanging rope + brass `Ghada` water pot!
    for sx in (-1.15, 1.15):
        parts.append(cyl(c, M["wood_polish"], 0.075, 2.55, (sx, 0, 1.32), segs=8))
    parts.append(cyl(c, M["wood_polish"], 0.065, 2.65, (0, 0, 2.48), rot=(0, math.pi * 0.5, 0), segs=8))
    parts.append(torus(c, M["iron"], 0.22, 0.035, (0, 0, 2.26), rot=(0, math.pi * 0.5, 0), segs=16))
    parts.append(cyl(c, FM["rope_manila"], 0.018, 1.15, (0, 0, 1.65), segs=6))
    parts.append(sphere(c, M["bronze"], 0.22, (0, 0, 0.98), scale=(1.0, 1.0, 0.92), segs=14))
    created.append(join_asset(root, "Traditional_Village_Kua_Well", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Traditional_Village_Kua_Well", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "village_props", "keywords": ["well", "kua", "water well", "village well", "pulley", "ghada", "pot", "gaav"]})

    # 12. WOODEN SUSPENSION ROPE BRIDGE ACROSS CANYON CLIFFS
    c = make_col("Wooden_Suspension_Rope_Bridge", root)
    parts = [
        _fractured_crag_rock(c, M["pbr_cliff"], "BridgeCliffL", (2.8, 3.2, 3.4), (-4.2, 0, 1.4), seed=51),
        _fractured_crag_rock(c, M["pbr_cliff"], "BridgeCliffR", (2.8, 3.2, 3.4), ( 4.2, 0, 1.4), seed=52),
    ]
    # Timber anchor pylons on left & right cliffs
    for sx in (-3.2, 3.2):
        for py in (-0.82, 0.82):
            parts.append(cyl(c, M["wood_polish"], 0.11, 2.1, (sx, py, 3.95), segs=8))
    # Catenary sagging timber deck planks + side handrail ropes + vertical hanger ropes!
    cable_L, cable_R = [], []
    for pi in range(21):
        u = pi / 20.0
        px = -3.15 + u * 6.3
        sag = -0.45 * math.sin(u * math.pi)
        pz = 3.05 + sag
        parts.append(box(c, M["wood_polish"], (0.24, 1.55, 0.06), (px, 0, pz), rot=(0, -math.cos(u * math.pi) * 0.15, 0), bevel=0.01))
        hz = 4.25 + sag * 0.85
        cable_L.append((px, -0.82, hz))
        cable_R.append((px,  0.82, hz))
        if pi % 2 == 0:
            parts.append(cyl(c, FM["rope_manila"], 0.018, hz - pz, (px, -0.82, (hz + pz) * 0.5), segs=5))
            parts.append(cyl(c, FM["rope_manila"], 0.018, hz - pz, (px,  0.82, (hz + pz) * 0.5), segs=5))
    parts.append(tube_curve(c, FM["rope_manila"], cable_L, rad=0.036, res=3))
    parts.append(tube_curve(c, FM["rope_manila"], cable_R, rad=0.036, res=3))
    created.append(join_asset(root, "Wooden_Suspension_Rope_Bridge", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Wooden_Suspension_Rope_Bridge", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "infrastructure_bridges", "keywords": ["suspension bridge", "rope bridge", "lakdi ka pul", "jhula pul", "himalayan bridge", "canyon bridge"]})

    # 13. CLASSIC WOODEN WINDMILL TOWER (`Pawan Chakki`)
    c = make_col("Classic_Wooden_Windmill_Tower", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_leafy_grass"], "WindmillGrass", 5.5, 5.5, 16, 16, lambda x, y: 0.06 * math.sin(x)),
        cone(c, M["pbr_sandstone_blocks"], 1.55, 0.98, 5.2, (0, 0, 2.6), segs=12, smooth=False),
        cone(c, M["terracotta"], 1.15, 0.12, 1.45, (0, 0, 5.85), segs=12),
        # Hub & 4 Lattice Canvas Windmill Sails projecting toward front (-Y)
        cyl(c, M["wood_polish"], 0.16, 0.75, (0, -1.18, 4.75), rot=(math.pi * 0.5, 0, 0), segs=10),
        box(c, M["wood_polish"], (0.85, 0.12, 1.55), (0, -1.42, 0.78)),  # Front wooden door
    ]
    for si in range(4):
        ang = si * math.pi * 0.5 + math.radians(22)
        dx, dz = math.cos(ang), math.sin(ang)
        # Main sail spar
        parts.append(cyl(c, M["wood_polish"], 0.055, 3.2, (dx * 1.6, -1.52, 4.75 + dz * 1.6), rot=(0, math.pi * 0.5 - ang, 0), segs=6))
        # Canvas sail panel offset beside spar
        px = dx * 1.85 - dz * 0.25
        pz = 4.75 + dz * 1.85 + dx * 0.25
        parts.append(box(c, M["white_paint"], (2.5, 0.04, 0.56), (px, -1.54, pz), rot=(0.18, -ang, 0)))
    created.append(join_asset(root, "Classic_Wooden_Windmill_Tower", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Classic_Wooden_Windmill_Tower", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "architecture_rural", "keywords": ["windmill", "pawan chakki", "farm mill", "tower", "rural building", "village"]})

    # 14. ADVENTURE CAMPSITE TENT, BONFIRE & LOGS
    c = make_col("Adventure_Campsite_Tent_Bonfire", root)
    parts = [
        _undulating_terrain_mesh(c, M["pbr_forest_leaves"], "CampGround", 5.2, 4.6, 16, 16, lambda x, y: 0.05 * math.cos(x + y)),
    ]
    # Open-front A-frame explorer tent so sleeping roll & warm lantern show inside!
    bm = bmesh.new()
    v0 = bm.verts.new((-1.15, -1.25, 0.02)); v1 = bm.verts.new((1.15, -1.25, 0.02))
    v2 = bm.verts.new((0.0, -1.25, 1.48))
    v3 = bm.verts.new((-1.15, 1.35, 0.02)); v4 = bm.verts.new((1.15, 1.35, 0.02))
    v5 = bm.verts.new((0.0, 1.35, 1.48))
    for verts in ((v0, v2, v5, v3), (v2, v1, v4, v5), (v3, v5, v4)):
        bm.faces.new(verts).smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    tme = bpy.data.meshes.new("TentShell_Mesh"); bm.to_mesh(tme); bm.free()
    t_ob = bpy.data.objects.new("CampTentShell", tme); t_ob.data.materials.append(FM["tent_canvas"])
    t_ob.location = (-0.85, 0.25, 0.0); link(t_ob, c)
    parts.append(t_ob)
    parts.append(box(c, FM["cloth_blue"], (1.45, 2.0, 0.12), (-0.85, 0.30, 0.08), bevel=0.03))
    parts.append(sphere(c, M["amber_glow"], 0.10, (-0.85, -0.55, 1.25), segs=10))
    # Stone-ringed glowing Bonfire next to tent + sitting log!
    fx, fy = 1.15, -0.35
    for ri in range(10):
        ang = ri * 2.0 * math.pi / 10
        parts.append(sphere(c, M["pbr_rock_cracked"], 0.14, (fx + math.cos(ang) * 0.45, fy + math.sin(ang) * 0.45, 0.10), segs=8))
    for li in range(4):
        ang = li * math.pi * 0.25
        parts.append(cyl(c, M["bark"], 0.06, 0.72, (fx, fy, 0.16), rot=(math.radians(65), 0, ang), segs=7))
    parts.append(cone(c, M["ember_fire_glow"], 0.24, 0.02, 0.65, (fx, fy, 0.42), segs=10))
    parts.append(cyl(c, M["bark"], 0.18, 1.65, (1.15, 0.95, 0.18), rot=(0, math.pi * 0.5, 0.2), segs=10))
    created.append(join_asset(root, "Adventure_Campsite_Tent_Bonfire", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Adventure_Campsite_Tent_Bonfire", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "world_shelters", "keywords": ["tent", "camping", "campfire", "bonfire", "aag", "tambu", "jungle camp", "shelter"]})

    # 15. FOREST CANOPY TREEHOUSE (`Ped Par Ghar`)
    c = make_col("Forest_Canopy_Treehouse_Ghar", root)
    parts = [
        cyl(c, M["bark"], 0.68, 5.2, (0, 0, 2.6), segs=12),
        # Flared wooden support struts + balcony deck
        box(c, M["wood_polish"], (3.8, 3.6, 0.18), (0.0, 0.0, 2.85), bevel=0.02),
        # Treehouse Cabin walls + slanted roof + wrap-around veranda railing & posts
        box(c, M["wood_polish"], (2.6, 2.4, 1.95), (0.2, 0.2, 3.92), bevel=0.02),
        cone(c, M["thatch"], 2.35, 0.18, 1.35, (0.2, 0.2, 5.55), segs=4, rot=(0, 0, math.pi * 0.25), smooth=False),
        box(c, M["amber_glow"], (0.55, 0.05, 0.55), (0.2, -1.02, 4.05)),
        box(c, M["wood_polish"], (3.8, 0.08, 0.10), (0.0, -1.72, 3.55)),
        box(c, M["wood_polish"], (0.08, 3.5, 0.10), (-1.82, 0.0, 3.55)),
    ]
    for px, py in [(-1.82, -1.72), (-0.6, -1.72), (0.6, -1.72), (1.82, -1.72), (-1.82, 0.0), (-1.82, 1.72)]:
        parts.append(cyl(c, M["wood_polish"], 0.04, 0.72, (px, py, 3.22), segs=6))
    # Rope ladder hanging down from front deck
    for ry in range(7):
        parts.append(cyl(c, M["wood_polish"], 0.025, 0.55, (-1.1, -1.75, 0.35 + ry * 0.38), rot=(0, math.pi * 0.5, 0), segs=6))
    for lx in (-1.34, -0.86):
        parts.append(cyl(c, FM["rope_manila"], 0.016, 2.75, (lx, -1.75, 1.52), segs=5))
    # Overhead spreading tree canopy crown starting above the roof eaves!
    parts.extend(_branching_forest_tree(c, M, (-0.1, 0.1, 5.05), height=3.8, pine=False, seed=1515))
    created.append(join_asset(root, "Forest_Canopy_Treehouse_Ghar", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Forest_Canopy_Treehouse_Ghar", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "world_shelters", "keywords": ["treehouse", "tree house", "ped par ghar", "jungle house", "cabin", "wooden house", "ladder"]})

    # 16. COASTAL ROCKY LIGHTHOUSE BEACON
    c = make_col("Coastal_Rocky_Lighthouse_Beacon", root)
    parts = [
        _fractured_crag_rock(c, M["pbr_cliff"], "LightRockBase", (4.8, 4.2, 1.8), (0, 0, 0.7), seed=99),
        box(c, M["plaster"], (2.1, 1.6, 1.4), (-1.45, 0.2, 1.95), bevel=0.02),
        cone(c, M["terracotta"], 1.55, 0.15, 0.85, (-1.45, 0.2, 3.05), segs=4, rot=(0, 0, math.pi * 0.25), smooth=False),
    ]
    # Red-and-white striped conical lighthouse shaft bands
    for bi in range(4):
        z0 = 1.4 + bi * 1.45
        r_bot = 1.15 - bi * 0.14
        r_top = r_bot - 0.14
        parts.append(cone(c, FM["red"] if bi % 2 == 1 else M["white_paint"], r_bot, r_top, 1.48, (0.35, 0, z0 + 0.74), segs=20))
    # Gallery ring, Glass Lantern Room with blazing Fresnel light & red cap dome!
    parts.append(cyl(c, M["iron"], 0.85, 0.16, (0.35, 0, 7.25), segs=18))
    parts.append(cyl(c, M["amber_glow"], 0.52, 0.88, (0.35, 0, 7.75), segs=14))
    parts.append(cone(c, FM["red"], 0.72, 0.04, 0.65, (0.35, 0, 8.50), segs=14))
    created.append(join_asset(root, "Coastal_Rocky_Lighthouse_Beacon", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Coastal_Rocky_Lighthouse_Beacon", "pack": "20_cacti_almirah_tunnels_igloo_world.blend", "category": "coastal_landmarks", "keywords": ["lighthouse", "beacon", "tower", "sea rock", "samudra", "coastal", "light house"]})

    render_pack_preview_grid("20_cacti_almirah_tunnels_igloo", created, os.path.join(PREV_DIR, "preview_20_cacti_almirah_tunnels_igloo.jpg"), cols_n=4, max_items=16)
    save_catalog_entries("20_cacti_almirah_tunnels_igloo_world", entries)
    out_b = os.path.join(PACKS_DIR, "20_cacti_almirah_tunnels_igloo_world.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 20 SAVED: {out_b} ({len(created)} cacti, almirahs, tunnels, igloo & world assets)")


if __name__ == "__main__":
    build_pack()
