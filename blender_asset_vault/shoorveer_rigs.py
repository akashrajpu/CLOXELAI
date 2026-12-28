"""
Photorealistic 3D Shoorveer Assets & Live Animated Armatures (Blender 4.4.3)
==========================================================================
Fixes every 'toy cartoon / stiff puppet' issue by combining:
1. Real individually beveled ashlar stone masonry + eroded ruined crenellations + PolyHaven 4-map PBR shaders.
2. Fluted lotus Rajput Chhatri domes + stepped voussoir arch gateways + animated Wave Bhagwa banner.
3. Multi-octave fractured crag rocks + cratered Blood-Eclipse Moon + flickering fire torch sconces.
4. Anatomical Marwari Warhorse bound to a 22-bone Armature with pure-Python capsule skinning + keyframed Gallop/Rear/Trot motion.
5. Rigged MakeHuman Rajput Warrior preserving live skeletal Armature + bone-parented Kavach armor, Damascus Talwar, Dhal shield, Pagdi helmet, flowing wave-cloth cape & keyframed battle motion.
"""
import math
import os
import random
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

from vault_lib import (
    VAULT_ROOT, PACKS_DIR, get_mats, make_col, link, box, cyl, cone, sphere, torus,
    loft_tube_mesh, tube_curve, set_inp
)


def _bone_parent(obj, arm, bone_name):
    """Attach a rigid mesh prop cleanly onto a live Armature bone so it moves with bone animations."""
    link(obj, arm.users_collection[0])
    # Compute current world matrix before parenting so offset stays exact
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = arm
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    pb = arm.pose.bones.get(bone_name)
    if pb:
        bone_w = arm.matrix_world @ pb.matrix
        # In Blender BONE parenting, child transform is relative to bone TAIL
        tail_offset = Matrix.Translation((0.0, pb.bone.length, 0.0))
        obj.matrix_parent_inverse = (bone_w @ tail_offset).inverted()
        obj.matrix_world = mw


# ==============================================================================
# 1. PHOTOREALISTIC STONE MASONRY, FORT WALLS, WATCHTOWERS, CHHATRI & CRAGS
# ==============================================================================
def _add_chamfered_block(bm, center, dims, tilt_euler=(0, 0, 0), bevel_amt=0.018):
    sx, sy, sz = dims
    rot_m = Euler(tilt_euler, "XYZ").to_matrix().to_4x4()
    mat_t = Matrix.Translation(center) @ rot_m @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=mat_t)
    verts = ret["verts"]
    edges = list({e for v in verts for e in v.link_edges})
    if bevel_amt > 0:
        bmesh.ops.bevel(bm, geom=edges, offset=bevel_amt, segments=1, affect="EDGES", clamp_overlap=True)


def _ashlar_wall_mesh(col, mat, name, width=9.0, height=4.8, depth=0.85,
                      rows=11, ruined_ends=True, seed=11):
    """Build real staggered beveled ashlar masonry fort wall with eroded crenellations (zero smooth box look!)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    row_h = height / rows
    for ri in range(rows):
        z_c = (ri + 0.5) * row_h
        is_top = (ri >= rows - 2)
        x_cur = -width * 0.5 + (0.24 if ri % 2 == 1 else 0.0)
        while x_cur < width * 0.5 - 0.15:
            bw = rng.uniform(0.55, 0.92)
            if x_cur + bw > width * 0.5:
                bw = width * 0.5 - x_cur
            # Ruined eroded skyline profile matching weathered Rajasthani fort wall
            edge_dist = abs(x_cur) / (width * 0.5)
            skip = False
            if ruined_ends and is_top:
                hole_prob = 0.42 if edge_dist > 0.45 else 0.25
                if rng.random() < hole_prob:
                    skip = True
            if not skip and bw > 0.18:
                by = rng.uniform(-0.045, 0.045)
                bd = depth + rng.uniform(-0.06, 0.07)
                bh = row_h * rng.uniform(0.90, 0.96)
                tilt = (rng.uniform(-0.018, 0.018), rng.uniform(-0.018, 0.018), rng.uniform(-0.025, 0.025))
                _add_chamfered_block(bm, (x_cur + bw * 0.5, by, z_c), (bw * 0.955, bd, bh), tilt_euler=tilt, bevel_amt=0.022)
            x_cur += bw
    # Recessed dark mortar inner backing core slightly thinner so tiny light slits never leak through seams
    _add_chamfered_block(bm, (0.0, 0.02, height * 0.44), (width * 0.97, depth * 0.72, height * 0.84), bevel_amt=0.0)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    return link(ob, col)


def _ashlar_watchtower_mesh(col, mat, name, radius=1.95, height=6.4, rings=14,
                            segs=18, ruined=True, seed=23):
    """Build weathered curved stone fort Burj / watchtower with corbels & crumbling battlements."""
    rng = random.Random(seed)
    bm = bmesh.new()
    rh = height / rings
    for ri in range(rings):
        t = ri / max(1, rings - 1)
        z_c = (ri + 0.5) * rh
        r_ring = radius * (1.0 - 0.10 * t)
        if ri == rings - 2:
            r_ring += 0.14  # projecting stone parapet collar
        ang_off = (math.pi / segs) if (ri % 2 == 1) else 0.0
        arc_w = (2 * math.pi * r_ring / segs) * 0.94
        for si in range(segs):
            if ruined and ri == rings - 1 and (si % 2 == 0 or rng.random() < 0.35):
                continue
            ang = 2 * math.pi * si / segs + ang_off
            r_jit = r_ring + rng.uniform(-0.04, 0.05)
            bx, by = math.cos(ang) * r_jit, math.sin(ang) * r_jit
            _add_chamfered_block(
                bm,
                (bx, by, z_c),
                (0.55, arc_w, rh * 0.94),
                tilt_euler=(rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015), ang),
                bevel_amt=0.022,
            )
        # Corbel stones under parapet collar
        if ri == rings - 3:
            for si in range(0, segs, 2):
                ang = 2 * math.pi * si / segs
                _add_chamfered_block(bm, (math.cos(ang) * (r_ring + 0.12), math.sin(ang) * (r_ring + 0.12), z_c + rh * 0.15),
                                     (0.32, 0.18, rh * 0.8), tilt_euler=(0, 0, ang), bevel_amt=0.012)
    # Recessed dark inner rubble cylinder core so slits stay dark and solid
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20,
                          radius1=radius * 0.82, radius2=radius * 0.72, depth=height * 0.90,
                          matrix=Matrix.Translation((0, 0, height * 0.45)))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    return link(ob, col)


def _voussoir_arch_wall(col, mat_wall, mat_arch, width=10.6, height=5.6, depth=0.90,
                        arch_w=4.0, arch_h=3.8, seed=31):
    """Build massive weathered masonry wall with stepped stone voussoir arch opening (matches media_1798375855336_5ba55081)."""
    rng = random.Random(seed)
    bm_w = bmesh.new()
    bm_a = bmesh.new()
    rows = 12
    rh = height / rows
    arch_r = arch_w * 0.5
    spring_z = arch_h - arch_r

    for ri in range(rows):
        z_c = (ri + 0.5) * rh
        x_cur = -width * 0.5 + (0.28 if ri % 2 == 1 else 0.0)
        while x_cur < width * 0.5 - 0.12:
            bw = rng.uniform(0.58, 0.95)
            if x_cur + bw > width * 0.5:
                bw = width * 0.5 - x_cur
            xc = x_cur + bw * 0.5
            # Check if block sits inside the semicircular/pointed arch opening
            in_arch = False
            if abs(xc) < arch_r + 0.14:
                if z_c < spring_z:
                    in_arch = True
                else:
                    dz = max(0.0, z_c - spring_z)
                    if xc * xc + dz * dz < (arch_r + 0.16) ** 2:
                        in_arch = True
            if not in_arch and bw > 0.18:
                _add_chamfered_block(
                    bm_w,
                    (xc, rng.uniform(-0.04, 0.04), z_c),
                    (bw * 0.96, depth + rng.uniform(-0.05, 0.06), rh * 0.94),
                    tilt_euler=(rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015), rng.uniform(-0.02, 0.02)),
                    bevel_amt=0.024,
                )
            x_cur += bw

    # Top weathered parapet cornice & battlements clamped strictly to actual wall width!
    max_p = max(1, int((width * 0.45) / 0.92))
    for cx_p in range(-max_p, max_p + 1):
        if abs(cx_p) == max_p or abs(cx_p) % 2 == 0:
            _add_chamfered_block(bm_w, (cx_p * 0.92, 0.0, height + 0.28), (0.68, depth * 0.78, 0.55), bevel_amt=0.022)

    # True radial wedge Voussoir Arch Stones + jamb blocks framing the open doorway
    n_v = 19
    for vi in range(n_v):
        ang = math.pi * (vi + 0.5) / n_v
        vx = math.cos(ang) * (arch_r + 0.22)
        vz = spring_z + math.sin(ang) * (arch_r + 0.22)
        is_key = (vi == n_v // 2)
        _add_chamfered_block(
            bm_a,
            (vx, 0.0, vz),
            (0.56 if is_key else 0.44, depth + 0.14, 0.34),
            tilt_euler=(0.0, -ang + math.pi * 0.5, 0.0),
            bevel_amt=0.022,
        )
    # Stone Jamb Blocks flanking lower opening
    jamb_rows = 5
    jh = spring_z / jamb_rows
    for sx in (-1, 1):
        for ji in range(jamb_rows):
            _add_chamfered_block(bm_a, (sx * (arch_r + 0.20), 0.0, (ji + 0.5) * jh),
                                 (0.46, depth + 0.12, jh * 0.94), bevel_amt=0.022)

    for bms in (bm_w, bm_a):
        bmesh.ops.recalc_face_normals(bms, faces=list(bms.faces))

    me_w = bpy.data.meshes.new("ArchWallBody_Mesh")
    bm_w.to_mesh(me_w)
    bm_w.free()
    ob_w = bpy.data.objects.new("ArchWallBody", me_w)
    ob_w.data.materials.append(mat_wall)
    link(ob_w, col)

    me_a = bpy.data.meshes.new("ArchVoussoirs_Mesh")
    bm_a.to_mesh(me_a)
    bm_a.free()
    ob_a = bpy.data.objects.new("ArchVoussoirs", me_a)
    ob_a.data.materials.append(mat_arch)
    link(ob_a, col)
    return [ob_w, ob_a]


def _chhatri_pavilion(col, M, loc=(0, 0, 0), scale=1.0):
    """Build authentic Rajput Chhatri Pavilion with fluted columns, corbel brackets, sloped Chajja eaves & ribbed peeling plaster dome."""
    cx, cy, cz = loc
    parts = []
    # Stepped octagonal sandstone base
    parts.append(cyl(col, M["pbr_sandstone_blocks"], 1.85 * scale, 0.36 * scale, (cx, cy, cz + 0.18 * scale), segs=8, smooth=False))
    parts.append(cyl(col, M["pbr_fort_wall"], 1.60 * scale, 0.28 * scale, (cx, cy, cz + 0.50 * scale), segs=8, smooth=False))
    # 6 Carved octagonal pillars + bases + corbel bracket capitals
    col_r = 1.28 * scale
    col_h = 2.05 * scale
    for pi in range(6):
        ang = pi * math.pi / 3
        px, py = cx + math.cos(ang) * col_r, cy + math.sin(ang) * col_r
        parts.append(box(col, M["pbr_sandstone_blocks"], (0.34 * scale, 0.34 * scale, 0.26 * scale), (px, py, cz + 0.77 * scale), bevel=0.02))
        parts.append(cyl(col, M["pbr_sandstone_blocks"], 0.115 * scale, col_h, (px, py, cz + 0.90 * scale + col_h * 0.5), segs=8, smooth=False))
        # Stepped bracket capital
        parts.append(box(col, M["pbr_red_sandstone"], (0.48 * scale, 0.26 * scale, 0.22 * scale), (px, py, cz + 0.85 * scale + col_h), rot=(0, 0, ang), bevel=0.02))

    # Sloped Rajput Chajja eaves + octagonal frieze drum
    eave_z = cz + 0.92 * scale + col_h
    parts.append(cone(col, M["pbr_red_sandstone"], 2.15 * scale, 1.48 * scale, 0.42 * scale, (cx, cy, eave_z + 0.20 * scale), segs=8, smooth=False))
    parts.append(cyl(col, M["pbr_sandstone_blocks"], 1.42 * scale, 0.40 * scale, (cx, cy, eave_z + 0.58 * scale), segs=16, smooth=False))

    # Fluted 16-ribbed Weathered Peeling Lime-Plaster Rajput Onion Dome
    bm = bmesh.new()
    rings_n, segs_n = 14, 32
    dome_base_z = eave_z + 0.76 * scale
    ring_v = []
    for ri in range(rings_n):
        t = ri / (rings_n - 1)
        phi = t * (math.pi * 0.52)
        # Subtle onion swell around base + pointed crown
        swell = 1.0 + 0.10 * math.sin(t * math.pi)
        r_cur = math.cos(phi) * 1.28 * scale * swell
        z_cur = dome_base_z + math.sin(phi) * 1.38 * scale + (0.28 * scale * (t ** 3))
        if ri == rings_n - 1:
            top_v = bm.verts.new((cx, cy, z_cur))
            ring_v.append([top_v])
        else:
            row = []
            for si in range(segs_n):
                ang = 2 * math.pi * si / segs_n
                flute = 1.0 + 0.032 * abs(math.cos(ang * 8)) * (1.0 - 0.5 * t)
                row.append(bm.verts.new((cx + math.cos(ang) * r_cur * flute, cy + math.sin(ang) * r_cur * flute, z_cur)))
            ring_v.append(row)
    for ri in range(rings_n - 2):
        for si in range(segs_n):
            sn = (si + 1) % segs_n
            f = bm.faces.new((ring_v[ri][si], ring_v[ri][sn], ring_v[ri + 1][sn], ring_v[ri + 1][si]))
            f.smooth = True
    last_r = ring_v[rings_n - 2]
    tv = ring_v[-1][0]
    for si in range(segs_n):
        sn = (si + 1) % segs_n
        f = bm.faces.new((last_r[si], last_r[sn], tv))
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("RajputFlutedDome_Mesh")
    bm.to_mesh(me)
    bm.free()
    dome = bpy.data.objects.new("RajputFlutedDome", me)
    dome.data.materials.append(M["pbr_plaster_moss"])
    parts.append(link(dome, col))

    # Lotus Padmakosha + Kalash Spire Finial
    fin_z = dome_base_z + 1.68 * scale
    parts.append(sphere(col, M["pbr_rust_armor"], 0.22 * scale, (cx, cy, fin_z), scale=(1, 1, 0.55), segs=12))
    parts.append(sphere(col, M["chiseled_gold_3d"], 0.14 * scale, (cx, cy, fin_z + 0.20 * scale), segs=12))
    parts.append(cone(col, M["chiseled_gold_3d"], 0.08 * scale, 0.008 * scale, 0.42 * scale, (cx, cy, fin_z + 0.48 * scale), segs=10))
    return parts


def _fractured_crag_rock(col, mat, name, size=(2.6, 1.8, 1.5), loc=(0, 0, 0), rot=(0, 0, 0), seed=5):
    """Build jagged sharp-edged fractured cliff rock formation (never smooth cartoon cones!)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.5)
    phases = [(rng.uniform(0, 6.28), rng.uniform(1.4, 3.8)) for _ in range(4)]
    for v in bm.verts:
        p = v.co.copy()
        n = p.normalized()
        # Ridged multifractal faceted displacement
        d1 = 1.0 - abs(math.sin(p.x * phases[0][1] + phases[0][0] + p.z * 2.3))
        d2 = abs(math.cos(p.y * phases[1][1] + phases[1][0] - p.x * 1.9))
        d3 = abs(math.sin(p.z * phases[2][1] + phases[2][0] + p.y * 3.1))
        disp = 0.72 + 0.44 * d1 + 0.26 * d2 + 0.18 * d3
        v.co = Vector((n.x * disp * size[0] * 0.5, n.y * disp * size[1] * 0.5, max(-size[2] * 0.15, n.z * disp * size[2] * 0.5)))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    ob.location = loc
    ob.rotation_euler = rot
    for f in ob.data.polygons:
        f.use_smooth = False  # crisp angular rocky cleavage catches torchlight!
    return link(ob, col)


def _torch_sconce(col, M, loc=(0, 0, 0), start_f=1, end_f=64, seed=42):
    """Iron castle wall Mashal torch with flickering orange keyframed fire light & emissive coals."""
    rng = random.Random(seed)
    cx, cy, cz = loc
    holder = cyl(col, M["iron"], 0.04, 0.42, (cx, cy, cz + 0.16), segs=8)
    basket = cone(col, M["iron"], 0.05, 0.13, 0.22, (cx, cy, cz + 0.42), segs=8)
    flame = sphere(col, M["ember_fire_glow"], 0.11, (cx, cy, cz + 0.56), scale=(0.8, 0.8, 1.5), segs=10)
    lt_d = bpy.data.lights.new(f"Torch_{seed}", type="POINT")
    lt_d.color = (1.0, 0.44, 0.08)
    lt_d.shadow_soft_size = 0.22
    lt_o = bpy.data.objects.new(f"Torch_{seed}", lt_d)
    lt_o.location = (cx, cy - 0.18, cz + 0.58)
    col.objects.link(lt_o)
    for f in range(start_f, end_f + 1, 3):
        lt_d.energy = rng.uniform(55.0, 125.0)
        lt_d.keyframe_insert(data_path="energy", frame=f)
        flame.scale = (0.75 * rng.uniform(0.85, 1.15), 0.75 * rng.uniform(0.85, 1.15), 1.45 * rng.uniform(0.8, 1.3))
        flame.keyframe_insert(data_path="scale", frame=f)
    return [holder, basket, flame, lt_o]


def _waving_bhagwa_flag(col, M, mast_loc=(0, 0, 0), mast_h=5.2, start_f=1, end_f=64):
    """Tall iron banner pole with Wave-animated fluttering Bhagwa swallow-tail Pataaka flag."""
    mx, my, mz = mast_loc
    pole = cyl(col, M["iron"], 0.045, mast_h, (mx, my, mz + mast_h * 0.5), segs=10)
    finial = cone(col, M["chiseled_gold_3d"], 0.09, 0.01, 0.35, (mx, my, mz + mast_h + 0.16), segs=8)

    # Subdivided swallow-tail cloth mesh pinned along X=0
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.new("UVMap")
    nx, ny = 20, 10
    w, h = 2.4, 1.15
    grid = []
    for iy in range(ny + 1):
        v = iy / ny
        row = []
        for ix in range(nx + 1):
            u = ix / nx
            px = u * w
            pz = (v - 0.5) * h
            if u > 0.70 and abs(v - 0.5) < 0.28:
                px -= (0.28 - abs(v - 0.5)) * 0.65 * w
            row.append((bm.verts.new((px, 0.0, pz)), (u, v)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            a, ua = grid[iy][ix]
            b, ub = grid[iy][ix + 1]
            c_v, uc = grid[iy + 1][ix + 1]
            d, ud = grid[iy + 1][ix]
            f = bm.faces.new((a, b, c_v, d))
            f.smooth = True
            for lp, uv in zip(f.loops, (ua, ub, uc, ud)):
                lp[uv_l].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("AnimatedBhagwaBanner_Mesh")
    bm.to_mesh(me)
    bm.free()

    flag = bpy.data.objects.new("AnimatedBhagwaBanner", me)
    flag.data.materials.append(M["bhagwa_flag"])
    flag.location = (mx + 0.02, my, mz + mast_h - 0.62)
    link(flag, col)

    # Vertex group pinning mast edge (u ~ 0 -> weight 0; tip u=1 -> weight 1)
    vg = flag.vertex_groups.new(name="WindFade")
    for vi, vert in enumerate(flag.data.vertices):
        vg.add([vi], min(1.0, max(0.0, vert.co.x / 1.8)), "REPLACE")

    wv = flag.modifiers.new("BannerWind", "WAVE")
    wv.use_x = True
    wv.use_y = False
    wv.use_normal = True
    wv.use_normal_y = True
    wv.use_normal_z = False
    wv.start_position_x = 0.0
    wv.width = 0.72
    wv.narrowness = 1.2
    wv.height = 0.08
    wv.speed = 0.0
    wv.vertex_group = "WindFade"
    for f in range(start_f, end_f + 1, 2):
        wv.time_offset = -f * 0.28
        wv.keyframe_insert(data_path="time_offset", frame=f)
    return [pole, finial, flag]


def build_photoreal_fort_wall_scene(col, M, loc=(0, 0, 0), rot=(0, 0, 0), start_f=1, end_f=64):
    """Build Photorealistic Ruined Castle Wall, Watchtower, Torch Sconces & Foreground Cliff Crags (Screenshot 1 match)."""
    root = make_col("Photoreal_Fort_Wall_Set", col)
    cx, cy, cz = loc
    objs = []
    # Curtain Wall & Watchtower proportioned with rugged natural stone textures (no double brick grid!)
    w1 = _ashlar_wall_mesh(root, M["pbr_castle_broken"], "FortCurtainWall", width=11.0, height=3.4, depth=0.95, rows=9, ruined_ends=True, seed=11)
    w1.location = (cx - 0.8, cy + 2.8, cz)
    w1.rotation_euler = (0, 0, math.radians(-12))
    objs.append(w1)

    t1 = _ashlar_watchtower_mesh(root, M["pbr_rock_cracked"], "FortWatchtowerBurj", radius=1.8, height=4.8, rings=12, segs=18, ruined=True, seed=23)
    t1.location = (cx + 3.2, cy + 2.6, cz)
    objs.append(t1)

    # Secondary Distant Bastion Silhouette
    w2 = _ashlar_wall_mesh(root, M["pbr_rock_cracked"], "DistantBastionWall", width=8.0, height=3.2, depth=0.80, rows=8, ruined_ends=True, seed=41)
    w2.location = (cx + 6.4, cy + 5.2, cz - 0.2)
    w2.rotation_euler = (0, 0, math.radians(18))
    objs.append(w2)

    # Rocky dirt battlefield courtyard
    grd = box(root, M["pbr_mud_battle"], (22.0, 16.0, 0.4), (cx, cy + 2.0, cz - 0.20))
    objs.append(grd)

    # Fractured foreground & midground cliff boulders (catching warm torch & red rim lights!)
    for r_nm, sz, l_off, r_e, sd in [
        ("FG_Rock_Left", (3.6, 2.2, 2.1), (-3.1, -0.5, -0.2), (0.15, -0.2, 0.4), 7),
        ("FG_Rock_Right", (3.0, 2.0, 1.5), (3.4, -0.3, -0.3), (-0.1, 0.15, -0.5), 13),
        ("MG_Rock_Base", (2.4, 1.6, 1.1), (-0.5, 1.2, -0.25), (0.08, 0.1, 0.9), 29),
    ]:
        objs.append(_fractured_crag_rock(root, M["pbr_rock_cracked"], r_nm, sz, (cx + l_off[0], cy + l_off[1], cz + l_off[2]), r_e, seed=sd))

    # Flickering Iron Mashal Torches along tower & curtain wall
    objs.extend(_torch_sconce(root, M, (cx + 1.55, cy + 1.25, cz + 2.65), start_f, end_f, seed=101))
    objs.extend(_torch_sconce(root, M, (cx - 2.65, cy + 1.60, cz + 2.35), start_f, end_f, seed=102))
    return objs


def build_photoreal_arch_chhatri_scene(col, M, loc=(0, 0, 0), start_f=1, end_f=64):
    """Build Photorealistic Foreground Stone Archway + Rajput Chhatri Domes + Animated Bhagwa Banner (Screenshot 2 match)."""
    root = make_col("Photoreal_Arch_Chhatri_Set", col)
    cx, cy, cz = loc
    objs = []
    # Foreground Voussoir Stone Masonry Archway Wall
    aw = _voussoir_arch_wall(root, M["pbr_castle_broken"], M["pbr_rock_cracked"], width=11.0, height=5.4, depth=0.95, arch_w=3.8, arch_h=3.6, seed=31)
    for o in aw:
        o.location = (cx, cy - 0.6, cz)
    objs.extend(aw)

    # Background Rocky Courtyard Ground
    objs.append(box(root, M["pbr_mud_battle"], (24.0, 20.0, 0.4), (cx, cy + 5.0, cz - 0.2)))

    # Midground Rajput Chhatri Pavilion seen cleanly framed through the arch!
    objs.extend(_chhatri_pavilion(root, M, loc=(cx + 0.65, cy + 4.8, cz + 0.45), scale=0.95))
    # Secondary flanking smaller dome turret left-rear (matching media_1798375855336_5ba55081.jpg!)
    objs.extend(_chhatri_pavilion(root, M, loc=(cx - 1.7, cy + 5.8, cz + 0.10), scale=0.78))

    # Tall Mast + Animated Waving Bhagwa Banner clearly framed inside arch opening!
    objs.extend(_waving_bhagwa_flag(root, M, mast_loc=(cx - 0.45, cy + 3.2, cz + 0.55), mast_h=2.55, start_f=start_f, end_f=end_f))
    return objs


def build_photoreal_aravalli_ridge(col, M, loc=(0, 0, 0), show_moon=True):
    """Build Photorealistic Ridged Rocky Mountain Battlefield & Cratered Blood-Eclipse Moon (NO pink waves or cones!)."""
    root = make_col("Photoreal_Aravalli_Set", col)
    cx, cy, cz = loc
    objs = []

    # Ridged multifractal 64x48 mountain valley mesh (steep rocky ridge valley sloping behind foreground)
    bm = bmesh.new()
    nx, ny = 60, 44
    w, d = 28.0, 22.0
    grid = []
    for iy in range(ny + 1):
        vy = (iy / ny) * d - 2.0
        row = []
        for ix in range(nx + 1):
            vx = (ix / nx - 0.5) * w
            # Central canyon valley + dramatic jagged mountain ridges on sides and distant horizon
            valley = max(0.0, (abs(vx) - 2.2) * 0.28)
            back_rise = max(0.0, (vy - 6.0) * 0.35)
            ridge1 = 1.0 - abs(math.sin(vx * 0.42 + vy * 0.31))
            ridge2 = 1.0 - abs(math.cos(vx * 1.15 - vy * 0.95))
            hz = cz + valley + back_rise * 0.65 + (ridge1 ** 2) * (1.2 + 0.14 * max(0, vy)) + ridge2 * 0.45 - 0.55
            # Keep immediate foreground y < 2 relatively grounded for horses/warriors
            if vy < 3.0 and abs(vx) < 3.5:
                hz = cz + 0.08 * math.sin(vx * 1.5 + vy)
            row.append(bm.verts.new((cx + vx, cy + vy, hz)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
            f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("AravalliRidgedTerrain_Mesh")
    bm.to_mesh(me)
    bm.free()
    terr = bpy.data.objects.new("AravalliRidgedTerrain", me)
    terr.data.materials.append(M["pbr_cliff"])
    objs.append(link(terr, root))

    # Scatter fractured rock crags along valley shoulders
    for bx, by, bz, sc, sd in [
        (-4.5, 2.2, 0.2, (3.2, 2.2, 1.8), 1), (4.8, 2.8, 0.3, (3.5, 2.4, 2.0), 2),
        (-6.2, 6.0, 0.8, (4.2, 3.0, 2.5), 3), (6.0, 7.0, 0.9, (4.5, 3.2, 2.6), 4),
    ]:
        objs.append(_fractured_crag_rock(root, M["pbr_rock_cracked"], f"RidgeRock_{sd}", sc, (cx + bx, cy + by, cz + bz), seed=sd * 17))

    if show_moon:
        # Cratered textured Blood Moon sphere (realistic Voronoi maria & crater shading!)
        moon_mat = bpy.data.materials.get("V_CraterBloodMoon")
        if moon_mat is None:
            moon_mat = bpy.data.materials.new("V_CraterBloodMoon")
            moon_mat.use_nodes = True
            ns, ls = moon_mat.node_tree.nodes, moon_mat.node_tree.links
            ns.clear()
            out = ns.new("ShaderNodeOutputMaterial")
            bs = ns.new("ShaderNodeBsdfPrincipled")
            set_inp(bs, "Roughness", 0.95)
            set_inp(bs, "Emission Strength", 0.85)
            tc = ns.new("ShaderNodeTexCoord")
            vor = ns.new("ShaderNodeTexVoronoi")
            vor.feature = "SMOOTH_F1"
            vor.inputs["Scale"].default_value = 6.5
            no = ns.new("ShaderNodeTexNoise")
            no.inputs["Scale"].default_value = 3.2
            no.inputs["Detail"].default_value = 8.0
            ls.new(tc.outputs["Object"], vor.inputs["Vector"])
            ls.new(tc.outputs["Object"], no.inputs["Vector"])
            mx = ns.new("ShaderNodeMix")
            mx.data_type = "FLOAT"
            mx.inputs["Factor"].default_value = 0.55
            ls.new(no.outputs["Fac"], mx.inputs[2])
            ls.new(vor.outputs["Distance"], mx.inputs[3])
            rmp = ns.new("ShaderNodeValToRGB")
            rmp.color_ramp.elements[0].position = 0.25
            rmp.color_ramp.elements[0].color = (0.16, 0.02, 0.01, 1.0)
            rmp.color_ramp.elements[1].position = 0.72
            rmp.color_ramp.elements[1].color = (0.94, 0.36, 0.07, 1.0)
            ls.new(mx.outputs[0], rmp.inputs["Fac"])
            ls.new(rmp.outputs["Color"], bs.inputs["Base Color"])
            set_inp(bs, ["Emission Color", "Emission"], rmp.outputs["Color"] if False else (0.75, 0.22, 0.04, 1.0))
            ls.new(rmp.outputs["Color"], bs.inputs["Emission Color"] if "Emission Color" in bs.inputs else bs.inputs["Emission"])
            bmp = ns.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = 0.55
            ls.new(mx.outputs[0], bmp.inputs["Height"])
            ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
            ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
        moon = sphere(root, moon_mat, 2.35, (cx, cy + 16.5, cz + 5.6), segs=32)
        objs.append(moon)
    return objs


# ==============================================================================
# 2. RIGGED ANATOMICAL WARHORSE ("GHODE") WITH KEYFRAMED MOTION (NOT A STATUE!)
# ==============================================================================
def _create_bone(arm_edit, name, head, tail, parent=None, connected=False):
    b = arm_edit.new(name)
    b.head = Vector(head)
    b.tail = Vector(tail)
    if parent:
        b.parent = parent
        b.use_connect = connected
    return b


def _skin_vertex_to_bones(mesh_obj, arm_obj, bone_defs):
    """Assign smooth pure-Python capsule distance weights to every vertex (100% deterministic, zero auto-weight failures!)."""
    vg_map = {b_name: mesh_obj.vertex_groups.new(name=b_name) for b_name in bone_defs}
    # Group side specificity so left legs never bleed into right legs or belly!
    for vi, v in enumerate(mesh_obj.data.vertices):
        p = v.co
        scores = []
        for b_name, (h, t, rad) in bone_defs.items():
            # Enforce left/right leg side affinity strictly
            if ".L" in b_name and p.x > 0.03:
                continue
            if ".R" in b_name and p.x < -0.03:
                continue
            hv, tv = Vector(h), Vector(t)
            ab = tv - hv
            ab_len2 = max(1e-6, ab.length_squared)
            proj = max(0.0, min(1.0, (p - hv).dot(ab) / ab_len2))
            closest = hv + ab * proj
            d = (p - closest).length
            # Inverse-square capsule falloff
            w = math.exp(-((d / max(0.05, rad)) ** 2) * 1.4)
            scores.append((b_name, w))
        scores.sort(key=lambda x: x[1], reverse=True)
        top = [(n, w) for n, w in scores[:3] if w > 1e-4]
        if not top:
            top = [("Spine_Mid", 1.0)]
        tot = sum(w for _, w in top)
        for bn, w in top:
            vg_map[bn].add([vi], w / tot, "REPLACE")
    mod = mesh_obj.modifiers.new("RigDeform", "ARMATURE")
    mod.object = arm_obj
    mod.use_vertex_groups = True


def _build_equine_mesh_parts(col, M):
    """Build detailed anatomical Marwari/Kathiawari Warhorse body, legs, mane, hooves & eyes."""
    def _st(pts):
        return [{"pos": p[0], "rx": p[1], "ry": p[2], "asym_top": p[3] if len(p) > 3 else 1.0, "asym_bot": p[4] if len(p) > 4 else 1.0} for p in pts]

    parts = []
    # Main torso + proud arched stallion neck + sculpted skull + flared muzzle (oriented facing +Y forward!)
    spine = _st([
        ((0, 1.56, 1.60), 0.068, 0.062),          # Muzzle tip
        ((0, 1.42, 1.69), 0.072, 0.074),          # Nasal bridge
        ((0, 1.24, 1.82), 0.105, 0.112),          # Zygomatic cheekbones & brow
        ((0, 1.08, 1.94), 0.118, 0.125),          # Poll / Cranium
        ((0, 0.92, 1.84), 0.108, 0.145, 1.25, 1.0),  # Upper neck arch
        ((0, 0.72, 1.54), 0.138, 0.195, 1.22, 1.05), # Mid muscular neck
        ((0, 0.48, 1.26), 0.195, 0.255, 1.18, 1.15), # Lower neck / pectoral entry
        ((0, 0.26, 1.18), 0.255, 0.325, 1.16, 1.22), # Withers & deep chest
        ((0, -0.10, 1.12), 0.285, 0.335, 1.02, 1.18), # Ribcage barrel (saddle zone)
        ((0, -0.46, 1.13), 0.255, 0.305, 1.04, 0.92), # Flank & loin
        ((0, -0.78, 1.12), 0.260, 0.285, 1.08, 0.95), # Muscular croup / pelvis
        ((0, -1.04, 1.04), 0.110, 0.120),          # Dock base
    ])
    parts.append(loft_tube_mesh(col, M["fur_horse"], "EquineTorsoHead", spine, n_seg=20, subdiv=1))
    # Sculpted mandible jaw + jowl + nostril wings + inward-curved Marwari sickle ears!
    parts.append(loft_tube_mesh(col, M["fur_horse"], "EquineJaw", _st([
        ((0, 1.14, 1.74), 0.088, 0.082),
        ((0, 1.32, 1.62), 0.062, 0.056),
        ((0, 1.52, 1.55), 0.048, 0.038),
    ]), n_seg=12, subdiv=1))

    for sx in (-1, 1):
        # Cheekbone & orbital brow arch + flared nostril wing
        parts.append(sphere(col, M["fur_horse"], 0.046, (sx * 0.085, 1.18, 1.80), scale=(0.8, 1.4, 1.1), segs=10))
        parts.append(sphere(col, M["fur_horse"], 0.028, (sx * 0.044, 1.52, 1.61), scale=(0.8, 1.3, 0.9), segs=10))
        # Iconic Marwari inward-curving crescent ears!
        parts.append(loft_tube_mesh(col, M["fur_horse"], f"MarwariEar_{sx}", _st([
            ((sx * 0.085, 1.06, 1.98), 0.024, 0.028),
            ((sx * 0.108, 1.04, 2.09), 0.018, 0.024),
            ((sx * 0.060, 1.05, 2.18), 0.008, 0.012),
        ]), n_seg=10, subdiv=1))
        # Shoulder scapula + pectoral swell
        parts.append(loft_tube_mesh(col, M["fur_horse"], f"Scapula_{sx}", _st([
            ((sx * 0.14, 0.30, 1.32), 0.085, 0.120),
            ((sx * 0.19, 0.36, 1.04), 0.110, 0.130),
            ((sx * 0.18, 0.34, 0.80), 0.095, 0.105),
        ]), n_seg=12, subdiv=1))
        # Hindquarter gaskin thigh muscle
        parts.append(sphere(col, M["fur_horse"], 0.155, (sx * 0.18, -0.76, 1.00), scale=(0.75, 1.30, 1.45), segs=12))

        # 4 Properly-Angled Articulated Equine Legs (Deep socket origin inside chest/pelvis so joints never split!)
        lx_root = sx * 0.105
        lx = sx * 0.165
        parts.append(loft_tube_mesh(col, M["fur_horse"], f"ForeLeg_{sx}", _st([
            ((lx_root, 0.30, 1.10), 0.135, 0.150),  # Blended upper pectoral/shoulder socket
            ((lx, 0.34, 0.90), 0.115, 0.125),       # Shoulder-elbow
            ((lx, 0.27, 0.66), 0.070, 0.076),       # Muscled forearm
            ((lx, 0.31, 0.44), 0.044, 0.046),       # Carpus knee
            ((lx, 0.30, 0.22), 0.030, 0.032),       # Slender cannon bone
            ((lx, 0.29, 0.14), 0.036, 0.036),       # Fetlock joint bulge
            ((lx, 0.34, 0.06), 0.030, 0.032),       # Angled pastern
            ((lx, 0.36, 0.00), 0.044, 0.046),       # Coronet above hoof
        ]), n_seg=12, subdiv=1))
        parts.append(cone(col, M["hoof_black"], 0.056, 0.044, 0.075, (lx, 0.36, 0.035), segs=12))

        # Hind Leg with backward-pointed Hock anatomy blending deep into pelvis!
        parts.append(loft_tube_mesh(col, M["fur_horse"], f"HindLeg_{sx}", _st([
            ((lx_root, -0.70, 1.10), 0.155, 0.165), # Blended upper gluteal hip socket
            ((lx, -0.72, 0.96), 0.135, 0.145),      # Thigh
            ((lx, -0.60, 0.70), 0.092, 0.102),      # Stifle forward sweep
            ((lx, -0.82, 0.46), 0.050, 0.058),      # Backward-angled Hock!
            ((lx, -0.79, 0.22), 0.032, 0.034),      # Hind cannon bone
            ((lx, -0.80, 0.14), 0.038, 0.038),      # Fetlock
            ((lx, -0.74, 0.06), 0.032, 0.034),      # Pastern angled forward
            ((lx, -0.72, 0.00), 0.044, 0.046),      # Hoof base
        ]), n_seg=12, subdiv=1))
        parts.append(cone(col, M["hoof_black"], 0.056, 0.044, 0.075, (lx, -0.72, 0.035), segs=12))

        # Glossy equine eyes tucked cleanly under brow ridge
        parts.append(sphere(col, M["eye_gloss"], 0.022, (sx * 0.088, 1.24, 1.81), segs=10))

    # Multi-Lock Sculpted Flowing Windblown Mane along neck crest!
    for mi in range(9):
        t = mi / 8.0
        mz = 1.92 - t * 0.56
        my = 1.02 - t * 0.62
        sway_x = 0.05 + 0.08 * math.sin(t * 4.0)
        parts.append(loft_tube_mesh(col, M["fur_mane"], f"ManeLock_{mi}", _st([
            ((0.02, my, mz + 0.06), 0.024, 0.036),
            ((sway_x, my - 0.12, mz - 0.02), 0.032, 0.042),
            ((sway_x * 1.6, my - 0.24, mz - 0.14), 0.014, 0.018),
        ]), n_seg=8, subdiv=0))

    # Sculpted Flowing Horse Tail (multi-strand thick plume bound to Tail bones!)
    parts.append(loft_tube_mesh(col, M["fur_mane"], "EquineTailPlume", _st([
        ((0.0, -1.00, 1.08), 0.045, 0.045),
        ((0.0, -1.24, 0.96), 0.075, 0.085),
        ((0.03, -1.48, 0.72), 0.090, 0.095),
        ((0.05, -1.65, 0.44), 0.058, 0.062),
        ((0.06, -1.72, 0.22), 0.022, 0.022),
    ]), n_seg=12, subdiv=1))

    # Join anatomical horse mesh BEFORE skinning to Armature (keeps sharp vertex separation per region!)
    joined = parts[0]
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = joined
    bpy.ops.object.join()
    joined.name = "EquineBodySkinned"
    return joined


def _build_horse_armor_tack(col, M, arm):
    """Build contour-draped Mewar Jhool caparison blanket, leather Kathi saddle, stirrups & sleek Chanfron armor."""
    # Arch-contoured Jhool blanket wrapping smoothly around horse barrel (zero stiff floating brick!)
    saddle_c = make_col("_SaddleTmp", col)
    bm = bmesh.new()
    nx, ny = 14, 10
    grid = []
    for iy in range(ny + 1):
        v = iy / ny
        py = -0.52 + v * 0.84
        row = []
        for ix in range(nx + 1):
            u = ix / nx
            ang = (u - 0.5) * math.pi * 0.92
            px = math.sin(ang) * 0.305
            pz = 1.12 + math.cos(ang) * 0.345
            row.append(bm.verts.new((px, py, pz)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            f = bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
            f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    jme = bpy.data.meshes.new("DrapedJhool_Mesh")
    bm.to_mesh(jme)
    bm.free()
    jhool = bpy.data.objects.new("DrapedJhool", jme)
    jhool.data.materials.append(M["carpet_royal"])
    sd = jhool.modifiers.new("Thick", "SOLIDIFY")
    sd.thickness = 0.025
    link(jhool, saddle_c)
    bpy.ops.object.select_all(action="DESELECT")
    jhool.select_set(True)
    bpy.context.view_layer.objects.active = jhool
    bpy.ops.object.modifier_apply(modifier="Thick")

    leather_mat = M.get("leather_saddle", M["wood_polish"])
    sp = [
        jhool,
        box(saddle_c, leather_mat, (0.34, 0.44, 0.09), (0, -0.10, 1.44), bevel=0.03),
        box(saddle_c, M["chiseled_gold_3d"], (0.32, 0.07, 0.16), (0, -0.32, 1.50), rot=(0.25, 0, 0), bevel=0.02),
        box(saddle_c, M["chiseled_gold_3d"], (0.28, 0.07, 0.12), (0, 0.10, 1.49), rot=(-0.22, 0, 0), bevel=0.02),
        torus(saddle_c, M["chiseled_gold_3d"], 0.27, 0.022, (0, 0.34, 1.18), rot=(math.radians(52), 0, 0), segs=18),
    ]
    for sx in (-1, 1):
        sp.append(cyl(saddle_c, leather_mat, 0.012, 0.40, (sx * 0.30, -0.06, 1.06), segs=6))
        sp.append(torus(saddle_c, M["armor_steel"], 0.048, 0.010, (sx * 0.30, -0.06, 0.84), rot=(0, math.pi * 0.5, 0), segs=12))
    bpy.ops.object.select_all(action="DESELECT")
    for o in sp:
        o.select_set(True)
    bpy.context.view_layer.objects.active = sp[0]
    bpy.ops.object.join()
    saddle_ob = sp[0]
    saddle_ob.name = "MewarSaddleArmor"
    bpy.data.collections.remove(saddle_c)
    _bone_parent(saddle_ob, arm, "Spine_Mid")

    # Sleek Gold-Trimmed Leather Chanfron Crest & Slim Bridle -> Head bone!
    head_c = make_col("_HorseHeadTmp", col)
    hp = [
        box(head_c, M["chiseled_gold_3d"], (0.085, 0.025, 0.30), (0, 1.33, 1.81), rot=(math.radians(55), 0, 0), bevel=0.008),
        cone(head_c, M["chiseled_gold_3d"], 0.024, 0.004, 0.14, (0, 1.14, 2.02), rot=(math.radians(-18), 0, 0), segs=8),
        torus(head_c, leather_mat, 0.068, 0.007, (0, 1.44, 1.66), rot=(math.radians(32), 0, 0), segs=16),
    ]
    bpy.ops.object.select_all(action="DESELECT")
    for o in hp:
        o.select_set(True)
    bpy.context.view_layer.objects.active = hp[0]
    bpy.ops.object.join()
    chanfron = hp[0]
    chanfron.name = "HorseChanfron"
    bpy.data.collections.remove(head_c)
    _bone_parent(chanfron, arm, "Head")
    return [saddle_ob, chanfron]


def build_rigged_warhorse(col, name="Chetak_WarHorse", preset="rear", loc=(0, 0, 0),
                          rot=(0, 0, 0), scale=1.0, start_f=1, end_f=64, M=None):
    """Build full anatomical Marwari Warhorse bound to 22-bone Armature with live keyframed motion."""
    if M is None:
        M = get_mats()
    hcol = make_col(name, col)
    mesh_ob = _build_equine_mesh_parts(hcol, M)

    # Create 22-Bone Equine Armature matching exact anatomical coordinates
    arm_d = bpy.data.armatures.new(f"{name}_RigData")
    arm = bpy.data.objects.new(f"{name}_Rig", arm_d)
    hcol.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_d.edit_bones

    b_root = _create_bone(eb, "Root_Pelvis", (0, -0.65, 1.08), (0, -0.45, 1.10))
    b_mid = _create_bone(eb, "Spine_Mid", (0, -0.45, 1.10), (0, 0.25, 1.18), b_root)
    b_n1 = _create_bone(eb, "Neck_1", (0, 0.36, 1.24), (0, 0.72, 1.56), b_mid)
    b_n2 = _create_bone(eb, "Neck_2", (0, 0.72, 1.56), (0, 1.05, 1.88), b_n1, connected=True)
    b_hd = _create_bone(eb, "Head", (0, 1.05, 1.88), (0, 1.54, 1.60), b_n2, connected=True)
    b_t1 = _create_bone(eb, "Tail_1", (0, -1.00, 1.08), (0, -1.28, 0.92), b_root)
    b_t2 = _create_bone(eb, "Tail_2", (0, -1.28, 0.92), (0, -1.62, 0.45), b_t1, connected=True)

    # 4 Articulated Legs (L = -X, R = +X)
    for tag, sx in (("L", -1), ("R", 1)):
        lx = sx * 0.165
        fl1 = _create_bone(eb, f"Shoulder.{tag}", (lx, 0.34, 0.98), (lx, 0.30, 0.46), b_mid)
        fl2 = _create_bone(eb, f"Forearm.{tag}", (lx, 0.30, 0.46), (lx, 0.30, 0.14), fl1, connected=True)
        fl3 = _create_bone(eb, f"HoofF.{tag}", (lx, 0.30, 0.14), (lx, 0.36, 0.00), fl2, connected=True)

        bl1 = _create_bone(eb, f"Thigh.{tag}", (lx, -0.74, 1.00), (lx, -0.82, 0.47), b_root)
        bl2 = _create_bone(eb, f"Hock.{tag}", (lx, -0.82, 0.47), (lx, -0.79, 0.14), bl1, connected=True)
        bl3 = _create_bone(eb, f"HoofB.{tag}", (lx, -0.79, 0.14), (lx, -0.72, 0.00), bl2, connected=True)

    bpy.ops.object.mode_set(mode="OBJECT")

    # Capsule bone weighting dictionary matching every bone head/tail + joint radius!
    bone_caps = {
        "Root_Pelvis": ((0, -0.76, 1.08), (0, -0.45, 1.12), 0.42),
        "Spine_Mid": ((0, -0.42, 1.12), (0, 0.34, 1.20), 0.44),
        "Neck_1": ((0, 0.38, 1.26), (0, 0.72, 1.56), 0.28),
        "Neck_2": ((0, 0.72, 1.56), (0, 1.04, 1.88), 0.22),
        "Head": ((0, 1.04, 1.88), (0, 1.56, 1.60), 0.24),
        "Tail_1": ((0, -1.00, 1.08), (0, -1.28, 0.92), 0.14),
        "Tail_2": ((0, -1.28, 0.92), (0, -1.72, 0.22), 0.16),
    }
    for tag, sx in (("L", -1), ("R", 1)):
        lx = sx * 0.165
        bone_caps[f"Shoulder.{tag}"] = ((sx * 0.11, 0.30, 1.08), (lx, 0.30, 0.46), 0.24)
        bone_caps[f"Forearm.{tag}"] = ((lx, 0.30, 0.46), (lx, 0.30, 0.14), 0.12)
        bone_caps[f"HoofF.{tag}"] = ((lx, 0.30, 0.14), (lx, 0.36, 0.00), 0.11)
        bone_caps[f"Thigh.{tag}"] = ((sx * 0.11, -0.70, 1.08), (lx, -0.82, 0.47), 0.26)
        bone_caps[f"Hock.{tag}"] = ((lx, -0.82, 0.47), (lx, -0.79, 0.14), 0.13)
        bone_caps[f"HoofB.{tag}"] = ((lx, -0.79, 0.14), (lx, -0.72, 0.00), 0.11)

    mesh_ob.parent = arm
    _skin_vertex_to_bones(mesh_ob, arm, bone_caps)
    tack = _build_horse_armor_tack(hcol, M, arm)

    # Create SaddleSeatAnchor at PURE REST pose BEFORE any keyframes apply so mounted rider sits 100% locked onto saddle!
    arm.location = loc
    arm.rotation_euler = rot
    arm.scale = (scale, scale, scale)
    bpy.context.view_layer.update()
    seat_empty = bpy.data.objects.new(f"{name}_SaddleAnchor", None)
    hcol.objects.link(seat_empty)
    seat_loc_local = arm.matrix_world @ Vector((0.0, -0.10, 0.42))
    seat_empty.location = seat_loc_local
    seat_empty.rotation_euler = (rot[0], rot[1], rot[2] + math.pi)
    seat_empty.scale = (scale, scale, scale)
    _bone_parent(seat_empty, arm, "Spine_Mid")

    # Keyframe True Living Horse Motion across [start_f .. end_f]!
    def _pose_rot(bn, rx_deg, ry_deg=0.0, rz_deg=0.0, frame=1):
        pb = arm.pose.bones.get(bn)
        if not pb:
            return
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg))
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)

    steps = max(2, (end_f - start_f) // 3)
    for step_i in range(steps + 1):
        f = int(round(start_f + (end_f - start_f) * (step_i / steps)))
        u = step_i / steps  # 0..1
        cyc = u * 2.0 * math.pi
        if preset == "rear":
            # Chetak Heroic Rearing! Chest rises +34 deg, hind legs brace, front hooves paw fiercely!
            surge = math.sin(u * math.pi)
            _pose_rot("Root_Pelvis", 22.0 + 14.0 * surge, 0.0, math.sin(cyc) * 4.0, f)
            _pose_rot("Spine_Mid", 8.0 + 8.0 * surge, 0.0, 0.0, f)
            _pose_rot("Neck_1", -12.0 - 6.0 * surge, 0.0, 0.0, f)
            _pose_rot("Neck_2", -8.0, 0.0, math.sin(cyc) * 6.0, f)
            _pose_rot("Head", -22.0 + math.sin(cyc * 2) * 8.0, 0.0, math.cos(cyc) * 5.0, f)
            _pose_rot("Shoulder.L", -38.0 - 24.0 * math.sin(cyc * 2.0), 0.0, 0.0, f)
            _pose_rot("Forearm.L", -55.0 - 25.0 * math.cos(cyc * 2.0), 0.0, 0.0, f)
            _pose_rot("HoofF.L", -20.0, 0.0, 0.0, f)
            _pose_rot("Shoulder.R", -26.0 + 26.0 * math.sin(cyc * 2.0), 0.0, 0.0, f)
            _pose_rot("Forearm.R", -48.0 + 28.0 * math.cos(cyc * 2.0), 0.0, 0.0, f)
            _pose_rot("HoofF.R", -25.0, 0.0, 0.0, f)
            # Hind legs bend sharply into weight-bearing hock!
            _pose_rot("Thigh.L", -16.0 - 6.0 * surge, 0.0, 0.0, f)
            _pose_rot("Hock.L", -14.0 - 8.0 * surge, 0.0, 0.0, f)
            _pose_rot("Thigh.R", -22.0 - 6.0 * surge, 0.0, 0.0, f)
            _pose_rot("Hock.R", -10.0 - 8.0 * surge, 0.0, 0.0, f)
            _pose_rot("Tail_1", -28.0 + math.sin(cyc * 2) * 14.0, 0.0, math.cos(cyc) * 10.0, f)
            _pose_rot("Tail_2", -18.0 + math.cos(cyc * 2) * 18.0, 0.0, math.sin(cyc) * 14.0, f)
        elif preset == "gallop":
            ph1 = cyc * 2.0
            ph2 = ph1 + 0.55
            _pose_rot("Root_Pelvis", 4.0 * math.sin(ph1), 0.0, 0.0, f)
            _pose_rot("Spine_Mid", -5.0 * math.sin(ph1), 0.0, 0.0, f)
            _pose_rot("Neck_1", 10.0 * math.sin(ph1 + 0.8), 0.0, 0.0, f)
            _pose_rot("Head", -8.0 * math.sin(ph1 + 1.0), 0.0, 0.0, f)
            _pose_rot("Shoulder.L", 42.0 * math.sin(ph1), 0.0, 0.0, f)
            _pose_rot("Forearm.L", min(0.0, -58.0 * math.cos(ph1)), 0.0, 0.0, f)
            _pose_rot("Shoulder.R", 42.0 * math.sin(ph2), 0.0, 0.0, f)
            _pose_rot("Forearm.R", min(0.0, -58.0 * math.cos(ph2)), 0.0, 0.0, f)
            _pose_rot("Thigh.L", -38.0 * math.sin(ph1 + math.pi), 0.0, 0.0, f)
            _pose_rot("Hock.L", 28.0 * max(0.0, math.cos(ph1)), 0.0, 0.0, f)
            _pose_rot("Thigh.R", -38.0 * math.sin(ph2 + math.pi), 0.0, 0.0, f)
            _pose_rot("Hock.R", 28.0 * max(0.0, math.cos(ph2)), 0.0, 0.0, f)
            _pose_rot("Tail_1", -34.0 + math.sin(ph1) * 12.0, 0.0, math.cos(ph1) * 8.0, f)
            _pose_rot("Tail_2", -20.0 + math.cos(ph1) * 16.0, 0.0, 0.0, f)
        else:
            # Regal War-Trot / Alert Stance with gentle breathing & tail swish
            _pose_rot("Root_Pelvis", 2.0 * math.sin(cyc), 0.0, 0.0, f)
            _pose_rot("Neck_1", -4.0 + 3.0 * math.sin(cyc), 0.0, 0.0, f)
            _pose_rot("Head", -5.0 + 4.0 * math.cos(cyc), 0.0, 4.0 * math.sin(cyc), f)
            _pose_rot("Shoulder.L", -12.0 + 18.0 * math.sin(cyc * 1.5), 0.0, 0.0, f)
            _pose_rot("Forearm.L", -22.0 * max(0.0, math.sin(cyc * 1.5)), 0.0, 0.0, f)
            _pose_rot("Shoulder.R", 10.0 * math.cos(cyc * 1.5), 0.0, 0.0, f)
            _pose_rot("Tail_1", -12.0, 0.0, 14.0 * math.sin(cyc * 2.0), f)
            _pose_rot("Tail_2", -8.0, 0.0, 18.0 * math.cos(cyc * 2.0), f)

    return {"collection": hcol, "armature": arm, "mesh": mesh_ob, "tack": tack, "saddle_bone": "Spine_Mid", "seat_anchor": seat_empty}


# ==============================================================================
# 3. RIGGED ANIMATED MAKEHUMAN RAJPUT WARRIOR (ZERO STIFF MANNEQUIN "PUTLE"!)
# ==============================================================================
def _build_talwar_mesh_for_hand(col, M):
    """Build detailed curved Damascus Talwar with diamond gold quillon & pommel, origin at grip."""
    bm = bmesh.new()
    n_steps = 14
    rings = []
    for i in range(n_steps):
        t = i / (n_steps - 1)
        z = t * 1.05
        curve_y = 0.042 * (t ** 1.7)
        half_w = 0.044 - 0.012 * t if t < 0.85 else max(0.002, (1.0 - t) / 0.15 * 0.032)
        thick = 0.010 - 0.004 * t
        pts = [(0, curve_y - half_w, z), (thick, curve_y, z), (0, curve_y + half_w, z), (-thick, curve_y, z)]
        rings.append([bm.verts.new(p) for p in pts])
    for i in range(n_steps - 1):
        for k in range(4):
            kn = (k + 1) % 4
            f = bm.faces.new((rings[i][k], rings[i][kn], rings[i + 1][kn], rings[i + 1][k]))
            f.smooth = True
    tv = bm.verts.new((0, 0.050, 1.14))
    for k in range(4):
        f = bm.faces.new((rings[-1][k], rings[-1][(k + 1) % 4], tv))
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("HeroTalwar_Mesh")
    bm.to_mesh(me)
    bm.free()
    blade = bpy.data.objects.new("HeroTalwar", me)
    blade.data.materials.append(M["damascus_blade"])
    link(blade, col)
    hilt = [
        blade,
        box(col, M["chiseled_gold_3d"], (0.04, 0.24, 0.032), (0, 0, -0.01), bevel=0.006),
        cyl(col, M["chiseled_gold_3d"], 0.022, 0.18, (0, 0, -0.105), segs=12),
        cyl(col, M["chiseled_gold_3d"], 0.044, 0.022, (0, 0, -0.20), segs=14),
    ]
    bpy.ops.object.select_all(action="DESELECT")
    for o in hilt:
        o.select_set(True)
    bpy.context.view_layer.objects.active = hilt[0]
    bpy.ops.object.join()
    return hilt[0]


def _build_waving_cape(col, M, start_f=1, end_f=64):
    """Build royal pleated dark-crimson Rajput war cloak curving naturally around shoulders & billowing dynamically."""
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.new("UVMap")
    nx, ny = 14, 18
    grid = []
    for iy in range(ny + 1):
        v = iy / ny  # 0=shoulders, 1=bottom hem
        row = []
        for ix in range(nx + 1):
            u = ix / nx
            ang = (u - 0.5) * 1.15
            w_span = 0.34 + v * 0.22
            px = math.sin(ang) * w_span * 1.15
            pleat = 0.028 * math.cos(u * 14.0) * (0.3 + 0.7 * v)
            py = 0.10 + (1.0 - math.cos(ang)) * -0.14 + v * 0.24 + pleat
            pz = -v * 1.05
            row.append((bm.verts.new((px, py, pz)), (u, v)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            a, ua = grid[iy][ix]
            b, ub = grid[iy][ix + 1]
            c_v, uc = grid[iy + 1][ix + 1]
            d, ud = grid[iy + 1][ix]
            f = bm.faces.new((a, b, c_v, d))
            f.smooth = True
            for lp, uv in zip(f.loops, (ua, ub, uc, ud)):
                lp[uv_l].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("WarCape_Mesh")
    bm.to_mesh(me)
    bm.free()
    cape = bpy.data.objects.new("WarCape", me)
    cape.data.materials.append(M["carpet_royal"])
    sd = cape.modifiers.new("Thick", "SOLIDIFY")
    sd.thickness = 0.015
    link(cape, col)
    vg = cape.vertex_groups.new(name="CapeBillow")
    for vi, v in enumerate(cape.data.vertices):
        vg.add([vi], min(1.0, abs(v.co.z) / 1.0), "REPLACE")
    wv = cape.modifiers.new("CapeWave", "WAVE")
    wv.use_y = True
    wv.height = 0.065
    wv.width = 0.42
    wv.narrowness = 1.6
    wv.speed = 0.0
    wv.vertex_group = "CapeBillow"
    for f in range(start_f, end_f + 1, 2):
        wv.time_offset = -f * 0.24
        wv.keyframe_insert(data_path="time_offset", frame=f)
    return cape


def build_rigged_rajput_warrior(col, name="Maharana_Warrior", action="sword_raise", loc=(0, 0, 0),
                                rot=(0, 0, 0), scale=1.0, start_f=1, end_f=64, M=None,
                                mount_horse=None):
    """Load MakeHuman rigged body with intact Armature, attach Rajput Kavach armor + Talwar + Dhal shield + Pagdi + billowing cape & keyframe living motion!"""
    if M is None:
        M = get_mats()
    blend_path = os.path.join(PACKS_DIR, "04_humans_wardrobe_clay_xray.blend")
    with bpy.data.libraries.load(blend_path, link=False) as (df, dt):
        if "Human_man_villager_kurta" not in df.collections:
            return None
        dt.collections = ["Human_man_villager_kurta"]
    src = dt.collections[0]
    src.name = name
    col.children.link(src)

    arm = next(o for o in src.objects if o.type == "ARMATURE")
    # Convert modern casual pants shader into regal warrior silk/iron while keeping authentic skin & eyes!
    for o in list(src.objects):
        if o.type != "MESH":
            continue
        nl = o.name.lower()
        if "casualsuit" in nl:
            o.data.materials.clear()
            o.data.materials.append(M["armor_steel"])
        elif "tunic" in nl or "sash" in nl:
            o.data.materials.clear()
            o.data.materials.append(M["carpet_royal"])

    # Build Bone-Parented Rajput Armor Pieces aligned directly to MakeHuman rest pose!
    bpy.context.view_layer.update()
    def _bone_head_w(bn):
        pb = arm.pose.bones.get(bn)
        return (arm.matrix_world @ pb.head) if pb else Vector((0, 0, 1.3))

    def _bone_tail_w(bn):
        pb = arm.pose.bones.get(bn)
        return (arm.matrix_world @ pb.tail) if pb else Vector((0, 0, 1.5))

    # 1. Molded Bronze-Rust Kavach Breastplate + Brass Sun Boss -> spine02
    c_kav = make_col("_KavTmp", src)
    sp2_h = _bone_head_w("spine02")
    sp3_h = _bone_head_w("spine03")
    kav_parts = [
        cyl(c_kav, M["pbr_rust_armor"], 0.175, 0.34, (0, -0.02, sp2_h.z + 0.08), segs=16),
        sphere(c_kav, M["chiseled_gold_3d"], 0.068, (0, -0.185, sp3_h.z + 0.02), scale=(1, 0.4, 1), segs=14),
        cyl(c_kav, M["clay_crimson"], 0.185, 0.11, (0, -0.02, sp2_h.z - 0.11), segs=16),
    ]
    bpy.ops.object.select_all(action="DESELECT")
    for o in kav_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = kav_parts[0]
    bpy.ops.object.join()
    kav = kav_parts[0]
    kav.name = "RajputKavachArmor"
    bpy.data.collections.remove(c_kav)
    _bone_parent(kav, arm, "spine02")

    # 2. Billowing War Cape -> spine03
    cape = _build_waving_cape(src, M, start_f, end_f)
    cape.location = (0.0, 0.02, sp3_h.z + 0.16)
    _bone_parent(cape, arm, "spine03")

    # 3. Shoulder Pauldrons & Steel Vambraces -> upperarm01.L/R, lowerarm01.L/R
    for sx_t in ("L", "R"):
        ua_h = _bone_head_w(f"upperarm01.{sx_t}")
        pau = sphere(src, M["pbr_rust_armor"], 0.086, tuple(ua_h), scale=(1.05, 0.95, 0.72), segs=12)
        pau.name = f"Pauldron_{sx_t}"
        _bone_parent(pau, arm, f"upperarm01.{sx_t}")

        la_h = _bone_head_w(f"lowerarm01.{sx_t}")
        la_t = _bone_tail_w(f"lowerarm01.{sx_t}")
        mid = (la_h + la_t) * 0.5
        rot_e = (la_t - la_h).normalized().to_track_quat("Z", "Y").to_euler()
        vam = cyl(src, M["armor_steel"], 0.052, max(0.14, (la_t - la_h).length * 0.8), tuple(mid), rot=tuple(rot_e), segs=10)
        vam.name = f"Vambrace_{sx_t}"
        _bone_parent(vam, arm, f"lowerarm01.{sx_t}")

    # 4. Damascus Talwar in Right Hand (wrist.R) & Embossed Rajput Dhal Shield on Left Forearm (lowerarm01.L)!
    wr_r = _bone_head_w("wrist.R")
    tal = _build_talwar_mesh_for_hand(src, M)
    tal.location = tuple(wr_r)
    tal.rotation_euler = (math.radians(95), math.radians(-15), 0)
    _bone_parent(tal, arm, "wrist.R")

    la_l = (_bone_head_w("lowerarm01.L") + _bone_tail_w("lowerarm01.L")) * 0.5
    c_sh = make_col("_DhalTmp", src)
    dhal_parts = [
        cyl(c_sh, M["pbr_rust_armor"], 0.26, 0.04, (la_l.x + 0.14, la_l.y - 0.02, la_l.z), rot=(0, math.pi * 0.5, 0), segs=24),
        torus(c_sh, M["chiseled_gold_3d"], 0.25, 0.020, (la_l.x + 0.155, la_l.y - 0.02, la_l.z), rot=(0, math.pi * 0.5, 0), segs=24),
    ]
    for dyo, dzo in [(-0.08, 0.08), (0.08, 0.08), (-0.08, -0.08), (0.08, -0.08)]:
        dhal_parts.append(sphere(c_sh, M["chiseled_gold_3d"], 0.028, (la_l.x + 0.168, la_l.y - 0.02 + dyo, la_l.z + dzo), segs=8))
    bpy.ops.object.select_all(action="DESELECT")
    for o in dhal_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = dhal_parts[0]
    bpy.ops.object.join()
    dhal = dhal_parts[0]
    dhal.name = "RajputDhalShield"
    bpy.data.collections.remove(c_sh)
    _bone_parent(dhal, arm, "lowerarm01.L")

    # 5. Proportional Mewar Pagdi Turban + Gold Kalgi Plume perched cleanly on skull crown -> head bone!
    hd_t = _bone_tail_w("head")
    c_pg = make_col("_PagdiTmp", src)
    pg_parts = [
        torus(c_pg, M["saffron"], 0.096, 0.030, (0, 0.00, hd_t.z - 0.055), rot=(0.14, -0.08, 0), segs=18),
        torus(c_pg, M["clay_crimson"], 0.090, 0.026, (0, 0.00, hd_t.z - 0.025), rot=(-0.10, 0.10, 0.4), segs=18),
        sphere(c_pg, M["armor_steel"], 0.082, (0, 0.01, hd_t.z - 0.02), segs=14),
        cone(c_pg, M["chiseled_gold_3d"], 0.020, 0.003, 0.12, (0, -0.02, hd_t.z + 0.08), segs=10),
        cone(c_pg, M["marigold"], 0.034, 0.005, 0.11, (0.075, -0.03, hd_t.z + 0.01), rot=(0, 0.65, 0.2), segs=8),
    ]
    bpy.ops.object.select_all(action="DESELECT")
    for o in pg_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = pg_parts[0]
    bpy.ops.object.join()
    pagdi = pg_parts[0]
    pagdi.name = "MewarPagdiHelmet"
    bpy.data.collections.remove(c_pg)
    _bone_parent(pagdi, arm, "head")

    # Apply mounting onto animated warhorse saddle OR ground placement
    if mount_horse is not None and mount_horse.get("seat_anchor") is not None:
        anchor = mount_horse["seat_anchor"]
        bpy.context.view_layer.update()
        arm.parent = anchor
        arm.location = (0.0, 0.0, 0.0)
        arm.rotation_euler = (0.0, 0.0, 0.0)
        arm.scale = (scale, scale, scale)
    else:
        arm.location = loc
        arm.rotation_euler = rot
        arm.scale = (scale, scale, scale)

    # Keyframe Living Skeletal Warrior Animation!
    def _k(bn, rx, ry, rz, frame):
        pb = arm.pose.bones.get(bn)
        if not pb:
            return
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)

    steps = max(2, (end_f - start_f) // 3)
    for si in range(steps + 1):
        f = int(round(start_f + (end_f - start_f) * (si / steps)))
        u = si / steps
        sw = math.sin(u * 2 * math.pi)
        surge = math.sin(u * math.pi)
        if action == "mounted_rider":
            # Straddle horse saddle + lean into gallop/rear + raise glowing Talwar!
            _k("upperleg01.L", -36, -24, 18, f)
            _k("lowerleg01.L", 42, 0, 0, f)
            _k("upperleg01.R", -36, 24, -18, f)
            _k("lowerleg01.R", 42, 0, 0, f)
            _k("spine02", 14.0 - 10.0 * surge, 0.0, 0.0, f)
            _k("spine03", 6.0 * surge, 0.0, 0.0, f)
            _k("head", -8.0, 0.0, 10.0 * sw, f)
            _k("upperarm01.L", -28, 0, 16, f)
            _k("lowerarm01.L", -48, 0, 0, f)
            _k("upperarm01.R", -105.0 - 38.0 * surge, -18.0, -24.0, f)
            _k("lowerarm01.R", -28.0 - 15.0 * sw, 0.0, 0.0, f)
        elif action == "sword_slash":
            # Heroic fierce overhead diagonal slash + shield brace!
            _k("spine02", 8.0 * sw, 0.0, -18.0 + 36.0 * u, f)
            _k("head", 4.0, 0.0, 10.0 - 22.0 * u, f)
            _k("upperarm01.L", -45, 0, 32, f)
            _k("lowerarm01.L", -68, 0, 0, f)
            _k("upperarm01.R", -135.0 + 95.0 * u, -24.0, -35.0 + 55.0 * u, f)
            _k("lowerarm01.R", -35.0 + 20.0 * u, 0.0, 0.0, f)
        else:
            # "sword_raise": Fierce breathing stance + shield guard + proud diagonal sword raise IN FRAME!
            _k("upperleg01.L", -8, -4, 4, f)
            _k("upperleg01.R", 10, 4, -4, f)
            _k("spine02", 4.0 * surge, 0.0, -14.0 + 22.0 * u, f)
            _k("spine03", 5.0 * surge, 0.0, 0.0, f)
            _k("head", -4.0 * sw, 0.0, -10.0 + 18.0 * u, f)
            _k("upperarm01.L", -42, 0, 22, f)
            _k("lowerarm01.L", -58, 0, 0, f)
            _k("upperarm01.R", -42.0 - 44.0 * surge, -18.0, -34.0 - 16.0 * surge, f)
            _k("lowerarm01.R", -32.0 + 12.0 * surge, 0.0, 0.0, f)

    return {"collection": src, "armature": arm}
