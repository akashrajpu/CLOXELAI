"""Pack 01 (Realistic Foliage Upgrade): Recursive Branching Trees with Alpha-Cutout Veined Leaves & 31 Nature Assets."""
import math
import os
import random
import bpy
import bmesh
from mathutils import Euler, Vector
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset, link,
    box, cyl, cone, sphere, torus, tube_curve, loft_tube_mesh, build_leaf_sprigs_mesh,
    render_pack_preview_grid, save_catalog_entries
)


def _grow_tree_skeleton(col, m_bark, trunk_h=3.6, trunk_r=0.38, spread=2.2, levels=3,
                        branches_per_node=3, seed=42, aerial_roots=False, droop=0.0):
    """Grow an organic multi-level branching trunk + root buttresses and return (parts, leaf_tips)."""
    rng = random.Random(seed)
    parts = []
    tips = []

    # Tapered organic main trunk lofted with slight S-bend + root flares
    trunk_pts = [
        {"pos": (0, 0, -0.05), "rx": trunk_r * 1.55, "ry": trunk_r * 1.55},
        {"pos": (rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), trunk_h * 0.25), "rx": trunk_r * 1.05, "ry": trunk_r * 1.05},
        {"pos": (rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14), trunk_h * 0.60), "rx": trunk_r * 0.78, "ry": trunk_r * 0.78},
        {"pos": (rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), trunk_h), "rx": trunk_r * 0.45, "ry": trunk_r * 0.45},
    ]
    parts.append(loft_tube_mesh(col, m_bark, "Trunk", trunk_pts, n_seg=12, subdiv=1))

    # Ground root buttresses
    for ri in range(5):
        ang = ri * 2 * math.pi / 5 + rng.uniform(-0.2, 0.2)
        dx, dy = math.cos(ang), math.sin(ang)
        parts.append(tube_curve(col, m_bark, [
            (dx * trunk_r * 0.4, dy * trunk_r * 0.4, 0.55),
            (dx * trunk_r * 1.4, dy * trunk_r * 1.4, 0.16),
            (dx * trunk_r * 2.5, dy * trunk_r * 2.5, -0.04),
        ], rad=trunk_r * 0.22, res=3))

    def recurse(start_pt, dir_vec, length, rad, lvl):
        mid = start_pt + dir_vec * (length * 0.52) + Vector((rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18), rng.uniform(0.05, 0.25) - droop * 0.2))
        end = start_pt + dir_vec * length + Vector((rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), -droop * 0.45))
        if rad >= 0.025:
            parts.append(loft_tube_mesh(col, m_bark, f"B_{lvl}", [
                {"pos": tuple(start_pt), "rx": rad, "ry": rad},
                {"pos": tuple(mid), "rx": rad * 0.72, "ry": rad * 0.72},
                {"pos": tuple(end), "rx": max(0.014, rad * 0.45), "ry": max(0.014, rad * 0.45)},
            ], n_seg=7, subdiv=0))
        if lvl <= 1:
            tips.append((end.x, end.y, end.z, dir_vec.x, dir_vec.y, dir_vec.z))
            tips.append((mid.x, mid.y, mid.z, dir_vec.x, dir_vec.y, dir_vec.z))
            return
        n_ch = branches_per_node if lvl >= 2 else 3
        base_yaw = math.atan2(dir_vec.y, dir_vec.x)
        for bi in range(n_ch):
            yaw = base_yaw + (bi - (n_ch - 1) * 0.5) * (1.25 / max(1, lvl - 1)) + rng.uniform(-0.45, 0.45)
            elev = rng.uniform(0.22, 0.72) if lvl >= 2 else rng.uniform(-0.10, 0.55)
            nd = Vector((math.cos(yaw) * math.cos(elev), math.sin(yaw) * math.cos(elev), math.sin(elev))).normalized()
            sub_start = mid if bi % 2 == 1 and lvl >= 2 else end
            recurse(sub_start, nd, length * rng.uniform(0.62, 0.80), rad * 0.56, lvl - 1)

    top_pos = Vector(trunk_pts[-1]["pos"])
    n_main = 5 if aerial_roots else 4
    for mi in range(n_main):
        yaw = mi * 2 * math.pi / n_main + rng.uniform(-0.25, 0.25)
        elev = 0.42 if aerial_roots else 0.58
        dvec = Vector((math.cos(yaw) * math.cos(elev), math.sin(yaw) * math.cos(elev), math.sin(elev))).normalized()
        recurse(top_pos - Vector((0, 0, 0.25)), dvec, spread * rng.uniform(0.75, 0.95), trunk_r * 0.42, levels)
    # Central crown leader
    recurse(top_pos, Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), 1.0)).normalized(), spread * 0.72, trunk_r * 0.36, levels)

    if aerial_roots:
        for ai in range(9):
            ang = ai * 2 * math.pi / 9 + 0.2
            rx = math.cos(ang) * rng.uniform(1.3, 2.3)
            ry = math.sin(ang) * rng.uniform(1.3, 2.3)
            parts.append(tube_curve(col, m_bark, [
                (rx * 0.65, ry * 0.65, trunk_h * 1.15),
                (rx, ry, trunk_h * 0.55),
                (rx * 1.05, ry * 1.05, -0.02),
            ], rad=0.042, res=3))

    return parts, tips


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack01_Nature")
    entries, created = [], []
    rng = random.Random(101)

    def add_tree(name, leaf_mat, trunk_h=3.4, trunk_r=0.34, spread=2.1, sprig_sz=1.05, cards=3,
                 levels=3, aerial_roots=False, fruits=None, seed=42, m_bark=None, kws=None):
        c = make_col(name, root)
        parts, tips = _grow_tree_skeleton(
            c, m_bark or M["bark"], trunk_h=trunk_h, trunk_r=trunk_r, spread=spread,
            levels=levels, branches_per_node=3, seed=seed, aerial_roots=aerial_roots
        )
        parts.append(build_leaf_sprigs_mesh(c, leaf_mat, f"{name}_Leaves", tips, sprig_size=sprig_sz, cards_per_tip=cards, seed=seed + 9))
        if fruits:
            for fx, fy, fz in fruits:
                parts.append(sphere(c, M["marigold"], 0.09, (fx, fy, fz), scale=(0.85, 0.85, 1.25), segs=10))
        created.append(join_asset(root, name, parts))
        bpy.data.collections.remove(c)
        entries.append({"id": name, "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": kws or []})

    # 1. Banyan Tree (Bargad) with aerial roots & dense real broad leaves
    add_tree("BanyanTree", M["leaf_card_broad"], trunk_h=3.2, trunk_r=0.46, spread=2.6, sprig_sz=1.25, cards=4,
             aerial_roots=True, seed=11, kws=["banyan", "bargad", "tree", "ped", "nature", "village", "india"])

    # 2. Peepal Tree (Sacred Heart-Leaf Foliage)
    add_tree("PeepalTree", M["leaf_card_peepal"], trunk_h=3.6, trunk_r=0.36, spread=2.2, sprig_sz=1.15, cards=4,
             seed=22, kws=["peepal", "tree", "ped", "temple", "sacred", "nature"])

    # 3. Neem Tree (Medicinal Airy Canopy)
    add_tree("NeemTree", M["leaf_card_broad"], trunk_h=3.5, trunk_r=0.30, spread=2.0, sprig_sz=1.05, cards=3,
             seed=33, kws=["neem", "tree", "ped", "village", "roadside", "nature"])

    # 4. Mango Tree (Aam) with real golden hanging mangoes
    add_tree("MangoTree", M["leaf_card_mango"], trunk_h=2.9, trunk_r=0.35, spread=2.1, sprig_sz=1.15, cards=4,
             fruits=[(1.3, 0.4, 3.6), (-1.1, 0.3, 3.5), (0.3, -1.3, 3.7), (0.8, 1.1, 3.8), (-0.7, -1.0, 3.4), (0.2, 1.4, 3.9)],
             seed=44, kws=["mango", "aam", "fruit", "tree", "ped", "orchard", "nature"])

    # 5. Coconut Palm (Nariyal) with Curved Pinnate Feather Fronds
    def build_palm(name, height=5.8, bend=0.55, n_fronds=14, seed=55, desert=False, kws=None):
        c = make_col(name, root)
        parts = [tube_curve(c, M["palm_bark"], [(0, 0, -0.04), (bend * 0.3, 0.06, height * 0.32), (bend * 0.8, 0.14, height * 0.68), (bend, 0.16, height)], rad=0.17 if not desert else 0.22)]
        top = Vector((bend, 0.16, height))
        tips = []
        prng = random.Random(seed)
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        for fi in range(n_fronds):
            ang = fi * 2 * math.pi / n_fronds + prng.uniform(-0.1, 0.1)
            lift = 0.75 if fi % 3 == 0 else (0.35 if fi % 3 == 1 else -0.05)
            fl = prng.uniform(2.1, 2.7)
            fw = 0.95
            grid = []
            for iy in range(6):
                t = iy / 5.0
                r_dist = 0.15 + fl * t
                z_arch = top.z + lift * math.sin(t * math.pi * 0.65) - (t ** 1.8) * 1.15
                cx = top.x + math.cos(ang) * r_dist
                cy = top.y + math.sin(ang) * r_dist
                row = []
                for ix in range(3):
                    u = ix / 2.0
                    lateral = (u - 0.5) * fw * (0.4 + 0.6 * math.sin(t * math.pi))
                    lx = cx - math.sin(ang) * lateral
                    ly = cy + math.cos(ang) * lateral
                    lz = z_arch - abs(u - 0.5) * 0.22
                    row.append((bm.verts.new((lx, ly, lz)), (u, t)))
                grid.append(row)
            for iy in range(5):
                for ix in range(2):
                    f = bm.faces.new((grid[iy][ix][0], grid[iy][ix + 1][0], grid[iy + 1][ix + 1][0], grid[iy + 1][ix][0]))
                    f.smooth = True
                    for lp, uv in zip(f.loops, (grid[iy][ix][1], grid[iy][ix + 1][1], grid[iy + 1][ix + 1][1], grid[iy + 1][ix][1])):
                        lp[uv_layer].uv = uv
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        me = bpy.data.meshes.new(f"{name}_Fronds")
        bm.to_mesh(me)
        bm.free()
        fo = bpy.data.objects.new(f"{name}_Fronds", me)
        fo.data.materials.append(M["leaf_card_palm"])
        link(fo, c)
        parts.append(fo)
        for ci in range(5):
            ang = ci * 1.25
            parts.append(sphere(c, M["bark"], 0.13, (top.x + math.cos(ang) * 0.22, top.y + math.sin(ang) * 0.22, top.z - 0.22), segs=10))
        created.append(join_asset(root, name, parts))
        bpy.data.collections.remove(c)
        entries.append({"id": name, "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": kws or []})

    build_palm("CoconutPalm", 5.8, 0.55, 14, 55, False, ["coconut", "palm", "nariyal", "beach", "coastal", "kerala", "tree", "ped"])
    build_palm("DatePalmTree", 6.2, 0.25, 16, 56, True, ["date palm", "khajoor", "oasis", "desert", "palm", "tree", "ped"])

    # 7. Pine Himalayan Tree (Tiered Conifer Sprays)
    c = make_col("PineHimalayanTree", root)
    parts = [cone(c, M["bark"], 0.22, 0.04, 5.4, (0, 0, 2.7), segs=12)]
    pine_tips = []
    for li, (zh, rad, nb) in enumerate([(1.5, 1.55, 7), (2.3, 1.30, 7), (3.1, 1.05, 6), (3.8, 0.78, 5), (4.5, 0.52, 4), (5.1, 0.26, 3)]):
        for bi in range(nb):
            ang = bi * 2 * math.pi / nb + li * 0.45
            bx, by = math.cos(ang) * rad, math.sin(ang) * rad
            parts.append(tube_curve(c, M["bark"], [(0, 0, zh + 0.12), (bx * 0.6, by * 0.6, zh), (bx, by, zh - 0.18)], rad=0.04, res=3))
            pine_tips.append((bx * 0.75, by * 0.75, zh - 0.08, math.cos(ang), math.sin(ang), -0.15))
            pine_tips.append((bx, by, zh - 0.18, math.cos(ang), math.sin(ang), -0.15))
    parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_pine"], "PineNeedles", pine_tips, sprig_size=1.05, cards_per_tip=3, seed=66))
    created.append(join_asset(root, "PineHimalayanTree", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "PineHimalayanTree", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["pine", "deodar", "himalaya", "kashmir", "forest", "tree", "ped"]})

    # 8. Ashoka Tree (Tall Slender Avenue Spire)
    add_tree("AshokaTree", M["leaf_card_mango"], trunk_h=4.8, trunk_r=0.22, spread=0.95, sprig_sz=0.85, cards=4,
             levels=2, seed=77, kws=["ashoka", "tree", "ped", "garden", "avenue", "roadside"])

    # 9. Banana Plant (Kela)
    c = make_col("BananaPlant", root)
    parts = [cone(c, M["leaf_palm"], 0.18, 0.10, 1.85, (0, 0, 0.92), segs=12)]
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for li in range(8):
        ang = li * 2 * math.pi / 8 + 0.2
        fl = 1.65 if li % 2 == 0 else 1.35
        grid = []
        for iy in range(5):
            t = iy / 4.0
            r_d = 0.08 + fl * t
            z_a = 1.75 + 0.55 * math.sin(t * math.pi * 0.7) - (t ** 1.7) * 0.65
            cx, cy = math.cos(ang) * r_d, math.sin(ang) * r_d
            row = []
            for ix in range(3):
                u = ix / 2.0
                lat = (u - 0.5) * 0.75 * math.sin(max(0.1, t * math.pi))
                row.append((bm.verts.new((cx - math.sin(ang) * lat, cy + math.cos(ang) * lat, z_a - abs(u - 0.5) * 0.08)), (u, t)))
            grid.append(row)
        for iy in range(4):
            for ix in range(2):
                f = bm.faces.new((grid[iy][ix][0], grid[iy][ix + 1][0], grid[iy + 1][ix + 1][0], grid[iy + 1][ix][0]))
                f.smooth = True
                for lp, uv in zip(f.loops, (grid[iy][ix][1], grid[iy][ix + 1][1], grid[iy + 1][ix + 1][1], grid[iy + 1][ix][1])):
                    lp[uv_layer].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("BananaLeaves")
    bm.to_mesh(me)
    bm.free()
    bo = bpy.data.objects.new("BananaLeaves", me)
    bo.data.materials.append(M["leaf_card_banana"])
    link(bo, c)
    parts.append(bo)
    created.append(join_asset(root, "BananaPlant", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "BananaPlant", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["banana", "kela", "plant", "ped", "tropical", "kerala", "temple"]})

    # 10. Bamboo Clump (Baans)
    c = make_col("BambooClump", root)
    parts, b_tips = [], []
    for bi in range(11):
        ang = rng.uniform(0, 6.28)
        r = rng.uniform(0.05, 0.45)
        bx, by = math.cos(ang) * r, math.sin(ang) * r
        bh = rng.uniform(3.2, 5.2)
        parts.append(tube_curve(c, M["leaf_palm"], [(bx, by, 0), (bx * 1.15, by * 1.15, bh * 0.5), (bx * 1.45, by * 1.45, bh)], rad=0.042, res=3))
        b_tips.append((bx * 1.45, by * 1.45, bh * 0.85, bx, by, 0.4))
        b_tips.append((bx * 1.45, by * 1.45, bh, bx, by, 0.4))
    parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_broad"], "BambooLeaves", b_tips, sprig_size=0.72, cards_per_tip=3, seed=88))
    created.append(join_asset(root, "BambooClump", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "BambooClump", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["bamboo", "baans", "forest", "jungle", "tree", "paudha"]})

    # 11. Dead Dry Horror Tree
    c = make_col("DeadDryTree", root)
    parts, _ = _grow_tree_skeleton(c, M["dry_wood"], trunk_h=3.0, trunk_r=0.34, spread=2.2, levels=3, branches_per_node=3, seed=99)
    created.append(join_asset(root, "DeadDryTree", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "DeadDryTree", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["dead", "dry", "horror", "sukha", "tree", "ped", "ghost"]})

    # 12. Dense Shrub / Bush (Real Crossed Sprigs!)
    c = make_col("BushDense", root)
    bush_tips = [(rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), rng.uniform(0.28, 0.68), 0, 0, 1) for _ in range(14)]
    parts = [build_leaf_sprigs_mesh(c, M["leaf_card_broad"], "BushFoliage", bush_tips, sprig_size=0.78, cards_per_tip=3, seed=108)]
    created.append(join_asset(root, "BushDense", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "BushDense", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["bush", "jhari", "paudha", "plant", "garden", "shrub"]})

    # 13. Rose Bush (Gulab)
    c = make_col("RoseBush", root)
    r_tips = [(rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(0.25, 0.65), 0, 0, 1) for _ in range(10)]
    parts = [build_leaf_sprigs_mesh(c, M["leaf_card_broad"], "RoseLeaves", r_tips, sprig_size=0.65, cards_per_tip=3, seed=112)]
    for _ in range(9):
        parts.append(sphere(c, M["clay_crimson"], 0.055, (rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(0.45, 0.85)), segs=10, displace=0.015))
    created.append(join_asset(root, "RoseBush", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "RoseBush", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["rose", "gulab", "flower", "phool", "garden", "bush"]})

    # 14. Tulsi Plant in Terracotta Planter
    c = make_col("TulsiPlantPot", root)
    parts = [
        box(c, M["terracotta"], (0.55, 0.55, 0.45), (0, 0, 0.225), bevel=0.02),
        box(c, M["terracotta"], (0.62, 0.62, 0.08), (0, 0, 0.46), bevel=0.01),
        box(c, M["soil"], (0.48, 0.48, 0.06), (0, 0, 0.44)),
        build_leaf_sprigs_mesh(c, M["leaf_card_broad"], "TulsiLeaves", [(0, 0, 0.72, 0, 0, 1), (0.12, 0.08, 0.68, 0, 0, 1), (-0.12, -0.08, 0.68, 0, 0, 1)], sprig_size=0.55, cards_per_tip=4, seed=115),
    ]
    created.append(join_asset(root, "TulsiPlantPot", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "TulsiPlantPot", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["tulsi", "pot", "plant", "courtyard", "hindu", "home", "paudha"]})

    # 15-20. Grass, Marigold, Sunflower, Lotus, Wheat, Sugarcane, Rice Terrace
    c = make_col("TallGrassClump", root)
    parts = [cone(c, M["grass"], 0.032, 0.002, rng.uniform(0.45, 0.90), (math.cos(a) * r, math.sin(a) * r, 0.34), rot=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0), segs=5)
             for a, r in [(rng.uniform(0, 6.28), rng.uniform(0.04, 0.42)) for _ in range(24)]]
    created.append(join_asset(root, "TallGrassClump", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "TallGrassClump", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["grass", "ghas", "paudha", "meadow", "field"]})

    c = make_col("MarigoldFlowerBed", root)
    parts = [box(c, M["soil"], (1.6, 0.8, 0.14), (0, 0, 0.07))]
    for gx in (-0.55, -0.18, 0.18, 0.55):
        for gy in (-0.18, 0.18):
            parts.append(cyl(c, M["leaf_rich"], 0.02, 0.28, (gx, gy, 0.22), segs=6))
            parts.append(sphere(c, M["marigold"], 0.10, (gx, gy, 0.39), segs=10, displace=0.028))
    created.append(join_asset(root, "MarigoldFlowerBed", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "MarigoldFlowerBed", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["flower", "marigold", "genda", "phool", "garden", "temple"]})

    c = make_col("SunflowerBed", root)
    parts = [box(c, M["soil"], (1.8, 0.8, 0.14), (0, 0, 0.07))]
    for sx in (-0.6, 0.0, 0.6):
        parts.append(cyl(c, M["leaf_rich"], 0.025, 1.1, (sx, 0, 0.62), segs=8))
        parts.append(cyl(c, M["bark"], 0.12, 0.05, (sx, -0.06, 1.18), rot=(math.radians(65), 0, 0), segs=16))
        parts.append(torus(c, M["marigold"], 0.15, 0.045, (sx, -0.05, 1.18), rot=(math.radians(65), 0, 0), segs=18))
    created.append(join_asset(root, "SunflowerBed", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "SunflowerBed", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["sunflower", "surajmukhi", "flower", "farm", "field"]})

    c = make_col("LotusPondPatch", root)
    parts = [cyl(c, M["water"], 1.45, 0.06, (0, 0, 0.03), segs=28)]
    for lx, ly in [(-0.5, 0.2), (0.4, -0.3), (0.1, 0.5), (-0.3, -0.4)]:
        parts.append(cyl(c, M["leaf_palm"], 0.26, 0.02, (lx, ly, 0.07), segs=16))
    for fx, fy in [(-0.35, 0.1), (0.32, 0.3)]:
        for pi in range(7):
            ang = pi * 2 * math.pi / 7
            parts.append(cone(c, M["lotus"], 0.065, 0.008, 0.18, (fx + math.cos(ang) * 0.05, fy + math.sin(ang) * 0.05, 0.15), rot=(math.sin(ang) * 0.6, -math.cos(ang) * 0.6, 0), segs=6))
    created.append(join_asset(root, "LotusPondPatch", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "LotusPondPatch", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["lotus", "kamal", "pond", "water", "talab", "flower"]})

    c = make_col("WheatCropPatch", root)
    parts = [box(c, M["soil"], (2.2, 2.2, 0.12), (0, 0, 0.06))]
    for wx in (-0.8, -0.4, 0.0, 0.4, 0.8):
        for wy in (-0.8, -0.4, 0.0, 0.4, 0.8):
            parts.append(cyl(c, M["wheat"], 0.022, 0.72, (wx, wy, 0.42), segs=6))
            parts.append(sphere(c, M["wheat"], 0.065, (wx, wy, 0.78), scale=(0.65, 0.65, 1.9), segs=8))
    created.append(join_asset(root, "WheatCropPatch", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "WheatCropPatch", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["wheat", "crop", "gehu", "khet", "farm", "agriculture"]})

    c = make_col("SugarcaneCrop", root)
    parts = [box(c, M["soil"], (2.0, 2.0, 0.12), (0, 0, 0.06))]
    s_tips = []
    for sx in (-0.65, 0.0, 0.65):
        for sy in (-0.65, 0.0, 0.65):
            parts.append(cyl(c, M["leaf_palm"], 0.03, 1.9, (sx, sy, 1.0), segs=8))
            s_tips.append((sx, sy, 1.95, 0, 0, 1))
    parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_banana"], "CaneTops", s_tips, sprig_size=0.65, cards_per_tip=2, seed=120))
    created.append(join_asset(root, "SugarcaneCrop", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "SugarcaneCrop", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["sugarcane", "ganna", "crop", "khet", "farm"]})

    c = make_col("RicePaddyTerrace", root)
    parts = []
    for ti in range(4):
        z = ti * 0.35
        parts.append(box(c, M["soil"], (3.4, 1.2, 0.38), (0, -1.5 + ti * 1.0, z + 0.19)))
        parts.append(box(c, M["water"], (3.1, 0.9, 0.04), (0, -1.5 + ti * 1.0, z + 0.39)))
        parts.append(box(c, M["grass"], (2.8, 0.75, 0.16), (0, -1.5 + ti * 1.0, z + 0.45)))
    created.append(join_asset(root, "RicePaddyTerrace", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "RicePaddyTerrace", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["rice", "paddy", "terrace", "khet", "dhan", "farm", "hills"]})

    # 22. Cactus Desert
    c = make_col("CactusDesert", root)
    parts = [
        loft_tube_mesh(c, M["leaf_palm"], "CacBody", [
            {"pos": (0, 0, 0), "rx": 0.15, "ry": 0.15}, {"pos": (0, 0, 1.0), "rx": 0.17, "ry": 0.17},
            {"pos": (0, 0, 1.8), "rx": 0.15, "ry": 0.15}, {"pos": (0, 0, 1.95), "rx": 0.04, "ry": 0.04}
        ], n_seg=12, subdiv=1),
        tube_curve(c, M["leaf_palm"], [(0.12, 0, 0.9), (0.48, 0, 0.95), (0.50, 0, 1.55)], rad=0.10),
        tube_curve(c, M["leaf_palm"], [(-0.12, 0, 1.15), (-0.44, 0, 1.20), (-0.45, 0, 1.72)], rad=0.09),
    ]
    created.append(join_asset(root, "CactusDesert", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "CactusDesert", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["cactus", "desert", "rajasthan", "thar", "registan"]})

    # 23-24. Boulders & Mossy Rocks
    c = make_col("BoulderGraniteRough", root)
    created.append(join_asset(root, "BoulderGraniteRough", [sphere(c, M["rock"], 0.92, (0, 0, 0.58), scale=(1.25, 0.95, 0.72), segs=22, displace=0.30)]))
    bpy.data.collections.remove(c)
    entries.append({"id": "BoulderGraniteRough", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["rock", "boulder", "pathar", "stone", "granite"]})

    c = make_col("RockClusterMossy", root)
    parts = [
        sphere(c, M["moss_rock"], 0.80, (0, 0, 0.45), scale=(1.3, 1.0, 0.75), segs=18, displace=0.22),
        sphere(c, M["rock"], 0.48, (0.78, 0.35, 0.28), scale=(1.1, 0.9, 0.7), segs=14, displace=0.15),
        sphere(c, M["moss_rock"], 0.42, (-0.68, -0.30, 0.24), scale=(1.0, 1.2, 0.65), segs=14, displace=0.14),
    ]
    created.append(join_asset(root, "RockClusterMossy", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "RockClusterMossy", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["rock", "moss", "pathar", "forest", "stream"]})

    # 25. Sculpted Ridged Himalayan Mountain Peak (BMesh Multi-Octave Terrain + Snowline Material!)
    c = make_col("HimalayanPeakSnowy", root)
    bm = bmesh.new()
    nx, ny = 36, 36
    span = 6.2
    grid = []
    for iy in range(ny):
        row = []
        for ix in range(nx):
            ux = (ix / (nx - 1) - 0.5) * 2.0
            uy = (iy / (ny - 1) - 0.5) * 2.0
            r = math.sqrt(ux * ux + uy * uy)
            ridge = 1.0 - abs(math.sin(ux * 3.8 + math.cos(uy * 3.2))) * 0.32
            crag = 0.22 * math.sin(ux * 8.5) * math.cos(uy * 8.5) + 0.12 * math.cos((ux - uy) * 14.0)
            hz = max(0.0, (1.0 - min(1.0, r * 0.92)) ** 1.35 * 3.4 * ridge + (crag if r < 0.88 else 0.0))
            row.append(bm.verts.new((ux * span * 0.5, uy * span * 0.5, hz)))
        grid.append(row)
    rock_idx, snow_idx = 0, 1
    for iy in range(ny - 1):
        for ix in range(nx - 1):
            v1, v2, v3, v4 = grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]
            f = bm.faces.new((v1, v2, v3, v4))
            f.smooth = True
            z_avg = (v1.co.z + v2.co.z + v3.co.z + v4.co.z) * 0.25
            f.material_index = snow_idx if z_avg > 1.75 else rock_idx
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("HimalayanMesh")
    bm.to_mesh(me)
    bm.free()
    mtn = bpy.data.objects.new("HimalayanPeakSnowy", me)
    mtn.data.materials.append(M["rock"])
    mtn.data.materials.append(M["snow"])
    link(mtn, root)
    bpy.data.collections.remove(c)
    created.append(mtn)
    entries.append({"id": "HimalayanPeakSnowy", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["mountain", "pahad", "phad", "himalaya", "snow", "peak", "kashmir"]})

    # 26-31. Cliff Wall, Waterfall, River Stream, Cave Mouth, Volcano, Soil Cutaway
    c = make_col("CliffRockWall", root)
    parts = [sphere(c, M["rock"], 1.8, (dx, 0, dz), scale=(1.5, 0.7, 1.3), segs=18, displace=0.38) for dx, dz in [(-1.4, 1.6), (0, 2.0), (1.4, 1.5)]]
    created.append(join_asset(root, "CliffRockWall", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "CliffRockWall", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["cliff", "rock", "pahad", "canyon", "chattan"]})

    c = make_col("WaterfallCliff", root)
    parts = [
        sphere(c, M["rock"], 1.6, (-1.2, 0.4, 1.4), scale=(1.1, 0.8, 1.4), segs=16, displace=0.30),
        sphere(c, M["rock"], 1.6, (1.2, 0.4, 1.4), scale=(1.1, 0.8, 1.4), segs=16, displace=0.30),
        box(c, M["water"], (0.95, 0.16, 2.6), (0, -0.22, 1.35), rot=(math.radians(8), 0, 0), bevel=0.04),
        cyl(c, M["water"], 1.7, 0.12, (0, -0.9, 0.06), segs=24),
        sphere(c, M["white_paint"], 0.45, (0, -0.45, 0.15), scale=(1.6, 0.8, 0.45), segs=12, displace=0.12),
    ]
    created.append(join_asset(root, "WaterfallCliff", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "WaterfallCliff", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["waterfall", "jharna", "water", "cliff", "river", "nature"]})

    c = make_col("RiverStreamSegment", root)
    parts = [
        box(c, M["grass"], (5.0, 6.0, 0.18), (0, 0, 0.09)),
        tube_curve(c, M["water"], [(0, -3.0, 0.18), (0.65, -1.0, 0.18), (-0.55, 1.0, 0.18), (0.2, 3.0, 0.18)], rad=0.72),
    ]
    created.append(join_asset(root, "RiverStreamSegment", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "RiverStreamSegment", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["river", "nadi", "ganga", "stream", "water", "canal"]})

    c = make_col("CaveEntranceRock", root)
    parts = [
        sphere(c, M["rock"], 1.5, (-1.2, 0, 1.1), scale=(0.9, 1.2, 1.2), segs=14, displace=0.25),
        sphere(c, M["rock"], 1.5, (1.2, 0, 1.1), scale=(0.9, 1.2, 1.2), segs=14, displace=0.25),
        sphere(c, M["rock"], 1.6, (0, 0.1, 2.3), scale=(1.5, 1.1, 0.8), segs=14, displace=0.25),
        box(c, M["black_sil"], (1.2, 0.8, 1.6), (0, 0.4, 0.8)),
    ]
    created.append(join_asset(root, "CaveEntranceRock", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "CaveEntranceRock", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["cave", "gufa", "tunnel", "rock", "dark", "horror"]})

    c = make_col("VolcanoCraterCone", root)
    parts = [
        cone(c, M["rock"], 2.8, 0.85, 2.4, (0, 0, 1.2), segs=22, smooth=False),
        cyl(c, M["red_alert"], 0.72, 0.14, (0, 0, 2.32), segs=18),
        tube_curve(c, M["red_alert"], [(0.55, 0, 2.25), (1.35, 0.1, 1.2), (2.25, 0.2, 0.12)], rad=0.14),
    ]
    created.append(join_asset(root, "VolcanoCraterCone", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "VolcanoCraterCone", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["volcano", "jwalamukhi", "lava", "mountain", "disaster"]})

    c = make_col("SoilCrossSectionBlock", root)
    parts = [
        box(c, M["rock"], (4.0, 2.4, 1.1), (0, 0, 0.55)),
        box(c, M["soil"], (4.0, 2.4, 0.7), (0, 0, 1.45)),
        box(c, M["grass"], (4.0, 2.4, 0.22), (0, 0, 1.91)),
    ]
    created.append(join_asset(root, "SoilCrossSectionBlock", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "SoilCrossSectionBlock", "pack": "01_nature_trees_rocks.blend", "category": "nature", "keywords": ["soil", "underground", "cutaway", "zameen", "mitti", "tunnel", "bunker"]})

    render_pack_preview_grid("01_nature", created, os.path.join(PREV_DIR, "preview_01_nature.jpg"), cols_n=5, max_items=20)
    save_catalog_entries("01_nature", entries)
    out_b = os.path.join(PACKS_DIR, "01_nature_trees_rocks.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 01 UPGRADED & SAVED: {out_b} ({len(created)} realistic nature assets)")


if __name__ == "__main__":
    build_pack()
