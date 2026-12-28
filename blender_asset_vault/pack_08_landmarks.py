"""Pack 08 (Sculpted Human Statue & Architecture Upgrade): 25 Iconic Indian & World Landmarks using MakeHuman Posed Bronze/Marble Sculptures."""
import math
import os
import bpy
from mathutils import Euler, Vector
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset, link,
    box, cyl, cone, sphere, torus, tube_curve, hollow_dome, arch_portal_wall, build_walkthrough_room,
    render_pack_preview_grid, save_catalog_entries
)


def _aim_bone_world(arm, bone_name, target_dir):
    """Rotate a pose bone cleanly so its Y-axis points along exact world-space target_dir."""
    pb = arm.pose.bones.get(bone_name)
    if not pb:
        return
    rest_m3 = pb.bone.matrix_local.to_3x3()
    cur_w = (arm.matrix_world.to_3x3() @ (rest_m3 @ Vector((0, 1, 0)))).normalized()
    tgt_w = Vector(target_dir).normalized()
    q_diff = cur_w.rotation_difference(tgt_w)
    pb_m3 = pb.matrix.to_3x3()
    local_rot = (pb_m3.inverted() @ q_diff.to_matrix() @ pb_m3).to_quaternion()
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = pb.rotation_quaternion @ local_rot


def _sculpt_statue_from_vault_human(col, human_id, statue_mat, bone_rots=None, world_aims=None, scale=2.2, loc=(0, 0, 0), z_rot=0.0):
    """Append real MakeHuman mesh from Pack 04, pose bones cleanly, bake evaluated geometry, and return (parts, stats)."""
    blend_path = os.path.join(PACKS_DIR, "04_humans_wardrobe_clay_xray.blend")
    with bpy.data.libraries.load(blend_path, link=False) as (df, dt):
        if human_id in df.collections:
            dt.collections = [human_id]
        else:
            return [], {"top_z": loc[2] + 1.7 * scale, "shoulder_z": loc[2] + 1.4 * scale, "r_tip": (0, 0, loc[2] + scale), "l_tip": (0, 0, loc[2] + scale)}
    src_col = dt.collections[0]
    bpy.context.scene.collection.children.link(src_col)
    arm = next((o for o in src_col.objects if o.type == "ARMATURE"), None)
    if arm and bone_rots:
        for bname, deg_xyz in bone_rots.items():
            pb = arm.pose.bones.get(bname)
            if pb:
                pb.rotation_mode = "XYZ"
                pb.rotation_euler = Euler((math.radians(deg_xyz[0]), math.radians(deg_xyz[1]), math.radians(deg_xyz[2])), "XYZ")
        bpy.context.view_layer.update()
    if arm and world_aims:
        for bname, wvec in world_aims:
            _aim_bone_world(arm, bname, wvec)
            bpy.context.view_layer.update()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    baked_parts = []
    all_pts = []
    temp_meshes = []
    for ch in list(src_col.objects):
        if ch.type != "MESH":
            continue
        low = ch.name.lower()
        if any(skip in low for skip in ("eyelash", "teeth", "eyebrow")):
            continue
        ev = ch.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        mat_w = ch.matrix_world.copy()
        for v in me.vertices:
            v.co = mat_w @ v.co
            all_pts.append(v.co.copy())
        temp_meshes.append((ch.name, me))

    min_z = min((p.z for p in all_pts), default=0.0)
    world_verts = []
    for cname, me in temp_meshes:
        me.materials.clear()
        me.materials.append(statue_mat)
        ob = bpy.data.objects.new(f"StatuePart_{cname}", me)
        link(ob, col)
        ob.scale = (scale, scale, scale)
        ob.rotation_euler = (0, 0, z_rot)
        ob.location = (loc[0], loc[1], loc[2] - min_z * scale)
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        for p in ob.data.polygons:
            p.use_smooth = True
        for v in ob.data.vertices:
            world_verts.append(v.co.copy())
        baked_parts.append(ob)

    for o in list(src_col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(src_col)

    top_v = max(world_verts, key=lambda v: v.z) if world_verts else Vector((loc[0], loc[1], loc[2] + 1.7 * scale))
    # Head top & right/left highest hand tips
    torso_verts = [v for v in world_verts if abs(v.x - loc[0]) < 0.25 * scale]
    head_top_z = max((v.z for v in torso_verts), default=top_v.z)
    head_xs = [v.x for v in torso_verts if v.z > head_top_z - 0.14 * scale]
    head_ys = [v.y for v in torso_verts if v.z > head_top_z - 0.14 * scale]
    head_cx = sum(head_xs) / max(1, len(head_xs))
    head_cy = sum(head_ys) / max(1, len(head_ys))
    r_tip = min(world_verts, key=lambda v: v.x) if world_verts else Vector((loc[0] - 0.4 * scale, loc[1], loc[2] + scale))
    l_tip = max(world_verts, key=lambda v: v.x) if world_verts else Vector((loc[0] + 0.4 * scale, loc[1], loc[2] + scale))
    stats = {
        "top_z": head_top_z,
        "head_xy": (head_cx, head_cy),
        "r_tip": tuple(r_tip),
        "l_tip": tuple(l_tip),
        "highest": tuple(top_v),
    }
    return baked_parts, stats


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack08_Landmarks")
    entries, created = [], []

    # 1. STATUE OF UNITY (Real MakeHuman Sculpted Sardar Patel in Bronze Patina + Pleated Dhoti & Shoulder Shawl + Stepped Star Podium!)
    c = make_col("Statue_of_Unity_Gujarat", root)
    parts = [
        box(c, M["water"], (9.5, 9.5, 0.14), (0, 0, 0.07)),
        box(c, M["concrete"], (5.6, 5.6, 0.55), (0, 0, 0.35), bevel=0.06),
        cyl(c, M["concrete"], 2.25, 0.48, (0, 0, 0.85), segs=10),
        cyl(c, M["concrete"], 1.80, 1.55, (0, 0, 1.82), segs=10),
    ]
    for ri in range(10):
        ang = ri * 2 * math.pi / 10
        parts.append(box(c, M["concrete"], (0.30, 0.72, 1.65), (math.cos(ang) * 1.82, math.sin(ang) * 1.82, 1.72), rot=(0, 0, ang + 1.57)))
    patel_aims = [("upperarm01.L", (0.28, 0.02, -0.95)), ("upperarm01.R", (-0.28, 0.02, -0.95))]
    sparts, st = _sculpt_statue_from_vault_human(c, "Human_man_villager_kurta", M["bronze_patina"], None, patel_aims, scale=3.1, loc=(0, 0, 2.58))
    parts.extend(sparts)
    sh_z = st["top_z"] - 0.85
    parts.append(tube_curve(c, M["bronze_patina"], [(-0.48, -0.22, sh_z), (0.05, -0.28, sh_z - 0.95), (0.56, -0.18, sh_z - 0.1), (0.50, 0.24, sh_z), (-0.48, 0.24, sh_z)], rad=0.14))
    parts.append(cone(c, M["bronze_patina"], 0.68, 0.50, 2.35, (0, -0.04, 3.85), segs=18))
    created.append(join_asset(root, "Statue_of_Unity_Gujarat", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Statue_of_Unity_Gujarat", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["statue of unity", "gujarat", "kevadia", "patel", "sardar patel", "monument", "india"]})

    # 2. STATUE OF LIBERTY (Sculpted Copper Patina Robed Figure + Exact Hand-Mounted Raised Torch + 7-Spike Diadem Crown!)
    c = make_col("Statue_of_Liberty_NYC", root)
    parts = [
        box(c, M["sandstone_buff"], (3.6, 3.6, 1.15), (0, 0, 0.57)),
        box(c, M["concrete"], (2.25, 2.25, 2.85), (0, 0, 2.55), bevel=0.04),
    ]
    lib_aims = [
        ("upperarm01.R", (-0.18, -0.08, 1.0)), ("lowerarm01.R", (-0.08, -0.06, 1.0)),
        ("upperarm01.L", (0.35, -0.12, -0.85)), ("lowerarm01.L", (0.15, -0.45, 0.25)),
    ]
    sparts, st = _sculpt_statue_from_vault_human(c, "Human_woman_saree", M["copper_patina"], None, lib_aims, scale=2.7, loc=(0, 0, 3.95))
    parts.extend(sparts)
    tx, ty, tz = st["highest"]
    hx, hy = st["head_xy"]
    hz = st["top_z"]
    parts.append(cyl(c, M["copper_patina"], 0.08, 0.52, (tx, ty, tz + 0.22), segs=12))
    parts.append(cone(c, M["amber_glow"], 0.15, 0.02, 0.34, (tx, ty, tz + 0.58), segs=12))
    for si in range(7):
        ang = -0.95 + si * (1.90 / 6)
        parts.append(cone(c, M["copper_patina"], 0.032, 0.004, 0.38, (hx + math.sin(ang) * 0.22, hy - 0.05, hz - 0.06 + math.cos(ang) * 0.18), rot=(0, -ang, 0), segs=6))
    parts.append(box(c, M["copper_patina"], (0.36, 0.08, 0.52), (st["l_tip"][0] - 0.1, st["l_tip"][1] - 0.05, st["l_tip"][2] + 0.12), rot=(0.2, 0.3, 0.4)))
    created.append(join_asset(root, "Statue_of_Liberty_NYC", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Statue_of_Liberty_NYC", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["statue of liberty", "usa", "america", "new york", "landmark"]})

    # 3. MAHATMA GANDHI STATUE
    c = make_col("Mahatma_Gandhi_Statue", root)
    parts = [box(c, M["concrete"], (2.4, 2.4, 0.85), (0, 0, 0.425), bevel=0.05)]
    sparts, st = _sculpt_statue_from_vault_human(c, "Human_man_elder_beard", M["bronze_patina"], {"upperleg01.L": (-14, 0, 0), "upperleg01.R": (14, 0, 0)}, [("upperarm01.R", (-0.3, -0.35, -0.75))], scale=1.95, loc=(0, 0, 0.85))
    parts.extend(sparts)
    parts.append(cyl(c, M["bronze_patina"], 0.024, st["r_tip"][2] - 0.85 + 0.1, (st["r_tip"][0], st["r_tip"][1], 0.85 + (st["r_tip"][2] - 0.85) * 0.5), rot=(math.radians(6), 0, 0), segs=10))
    created.append(join_asset(root, "Mahatma_Gandhi_Statue", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mahatma_Gandhi_Statue", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["gandhi", "mahatma gandhi", "statue", "bapu", "rajghat", "sabarmati", "india"]})

    # 4. ADIYOGI SHIVA BUST (Exact Head-Top Jata & Crescent Moon!)
    c = make_col("Shiva_Adiyogi_Bust", root)
    parts = [box(c, M["concrete"], (5.2, 4.2, 0.75), (0, 0, 0.375), bevel=0.05)]
    sparts, st = _sculpt_statue_from_vault_human(c, "Human_man_elder_beard", M["basalt_statue"], None, None, scale=2.6, loc=(0, 0, 0.75))
    parts.extend(sparts)
    hx, hy = st["head_xy"]
    hz = st["top_z"]
    parts.append(sphere(c, M["basalt_statue"], 0.28, (hx, hy + 0.04, hz + 0.06), segs=14))
    parts.append(torus(c, M["gold"], 0.24, 0.04, (hx + 0.14, hy - 0.12, hz + 0.08), rot=(math.radians(78), 0, 0), segs=18))
    created.append(join_asset(root, "Shiva_Adiyogi_Bust", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Shiva_Adiyogi_Bust", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["adiyogi", "shiva", "mahadev", "statue", "coimbatore", "isha", "yoga"]})

    # 5. LORD BUDDHA GOLDEN STATUE
    c = make_col("Lord_Buddha_Statue", root)
    parts = [
        cyl(c, M["marble"], 1.85, 0.65, (0, 0, 0.325), segs=24),
        torus(c, M["gold"], 1.35, 0.16, (0, 0, 0.72), segs=24),
    ]
    sparts, st = _sculpt_statue_from_vault_human(c, "Human_man_villager_kurta", M["gold"], None, [("lowerarm01.L", (-0.4, -0.8, 0.4)), ("lowerarm01.R", (0.4, -0.8, 0.4))], scale=1.95, loc=(0, 0, 0.72))
    parts.extend(sparts)
    parts.append(sphere(c, M["gold"], 0.14, (st["head_xy"][0], st["head_xy"][1], st["top_z"] + 0.03), segs=12))
    created.append(join_asset(root, "Lord_Buddha_Statue", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Lord_Buddha_Statue", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["buddha", "gautam buddha", "statue", "bodh gaya", "sarnath", "peace", "gold"]})

    # 6. SWAMI VIVEKANANDA ROCK MEMORIAL STATUE
    c = make_col("Swami_Vivekananda_Statue", root)
    parts = [box(c, M["sandstone_red"], (2.4, 2.4, 0.90), (0, 0, 0.45))]
    sparts, st = _sculpt_statue_from_vault_human(c, "Human_man_villager_kurta", M["bronze_patina"], None, [("lowerarm01.L", (-0.8, -0.6, 0.2)), ("lowerarm01.R", (0.8, -0.6, 0.2))], scale=1.95, loc=(0, 0, 0.90))
    parts.extend(sparts)
    parts.append(torus(c, M["bronze_patina"], 0.19, 0.07, (st["head_xy"][0], st["head_xy"][1] - 0.02, st["top_z"] - 0.08), segs=14))
    created.append(join_asset(root, "Swami_Vivekananda_Statue", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Swami_Vivekananda_Statue", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["vivekananda", "kanyakumari", "statue", "monk", "india"]})

    # 7. CHRIST THE REDEEMER RIO (Exact World T-Pose Outstretched Arms!)
    c = make_col("Christ_the_Redeemer_Rio", root)
    parts = [
        cone(c, M["rock"], 2.8, 1.35, 2.6, (0, 0, 1.3), segs=12, smooth=False),
        box(c, M["concrete"], (1.6, 1.6, 1.4), (0, 0, 3.0)),
    ]
    t_aims = [
        ("upperarm01.L", (1.0, 0.0, 0.05)), ("lowerarm01.L", (1.0, 0.0, 0.05)),
        ("upperarm01.R", (-1.0, 0.0, 0.05)), ("lowerarm01.R", (-1.0, 0.0, 0.05)),
    ]
    sparts, _ = _sculpt_statue_from_vault_human(c, "Human_man_villager_kurta", M["marble_statue"], None, t_aims, scale=2.3, loc=(0, 0, 3.7))
    parts.extend(sparts)
    created.append(join_asset(root, "Christ_the_Redeemer_Rio", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Christ_the_Redeemer_Rio", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["christ the redeemer", "rio", "brazil", "statue", "wonder", "landmark"]})

    # 8. TAJ MAHAL AGRA (Hollow Walk-Through Arched Pishtaq Portals, Vaulted Inner Dome, Jali Screen & Twin Cenotaphs!)
    c = make_col("Taj_Mahal_Agra", root)
    parts = [
        box(c, M["marble"], (8.2, 8.2, 0.55), (0, 0, 0.27)),
        box(c, M["water"], (1.4, 3.6, 0.08), (0, -5.8, 0.04)),
        hollow_dome(c, M["marble"], 1.48, (0, 0, 3.15), scale=(1.0, 1.0, 1.25), segs=24, thickness=0.18),
        cone(c, M["gold"], 0.08, 0.01, 1.0, (0, 0, 5.45), segs=12),
        # Twin Carved Marble Cenotaphs & Hanging Lamp Inside Mausoleum Chamber!
        box(c, M["marble"], (0.65, 1.15, 0.45), (-0.42, 0, 0.78), bevel=0.03),
        box(c, M["marble"], (0.55, 0.95, 0.38), (0.42, 0, 0.74), bevel=0.03),
        sphere(c, M["amber_glow"], 0.16, (0, 0, 2.75), segs=12),
    ]
    for sgn_rot in (0, 1.57, 3.14, 4.71):
        px, py = math.sin(sgn_rot) * 1.95, -math.cos(sgn_rot) * 1.95
        parts.extend(arch_portal_wall(c, M["marble"], 3.9, 2.65, 0.26, 1.65, 2.05, (px, py, 0.55), rot=(0, 0, sgn_rot)))
    for mx in (-3.3, 3.3):
        for my in (-3.3, 3.3):
            parts.append(cone(c, M["marble"], 0.30, 0.20, 3.8, (mx, my, 2.45), segs=14))
            parts.append(torus(c, M["marble"], 0.28, 0.05, (mx, my, 2.2)))
            parts.append(torus(c, M["marble"], 0.25, 0.05, (mx, my, 3.3)))
            parts.append(sphere(c, M["marble"], 0.26, (mx, my, 4.45), segs=12))
    for cx, cy in [(-1.35, -1.35), (1.35, -1.35), (-1.35, 1.35), (1.35, 1.35)]:
        parts.append(sphere(c, M["marble"], 0.44, (cx, cy, 3.42), segs=14))
    created.append(join_asset(root, "Taj_Mahal_Agra", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Taj_Mahal_Agra", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["taj mahal", "agra", "marble", "wonder", "monument", "india", "walkthrough"]})

    # 9. DARGAH SHARIF MAZAR (Ajmer Sharif / Haji Ali Walk-Through Shrine with Green/Gold Chadar Tomb, Garlands & Oil Lamps!)
    c = make_col("Dargah_Sharif_Mazar", root)
    parts = [
        box(c, M["marble"], (7.8, 7.8, 0.45), (0, 0, 0.225)),
        box(c, M["carpet_royal"], (3.8, 3.8, 0.04), (0, 0, 0.47)),
        hollow_dome(c, M["marble"], 1.65, (0, 0, 3.15), scale=(1.0, 1.0, 1.22), segs=24, thickness=0.20),
        cone(c, M["gold"], 0.08, 0.01, 0.85, (0, 0, 5.45), segs=12),
        # Sculpted Sacred Mazar Tomb Inside with Velvet Green-Gold Chadar & Marigold Garland!
        box(c, M["marble"], (1.45, 2.35, 0.45), (0, 0, 0.70), bevel=0.04),
        box(c, M["velvet_green"], (1.25, 2.05, 0.55), (0, 0, 1.08), bevel=0.14),
        torus(c, M["gold"], 0.55, 0.05, (0, 0, 1.38), scale=(0.8, 1.4, 1.0), segs=18),
        torus(c, M["marigold"], 0.62, 0.07, (0, 0, 1.36), scale=(0.85, 1.45, 1.0), segs=18),
        sphere(c, M["amber_glow"], 0.16, (0, 0, 2.85), segs=12),
    ]
    for sgn_rot in (0, 1.57, 3.14, 4.71):
        px, py = math.sin(sgn_rot) * 2.15, -math.cos(sgn_rot) * 2.15
        parts.extend(arch_portal_wall(c, M["marble"], 4.3, 2.75, 0.24, 1.95, 2.25, (px, py, 0.45), rot=(0, 0, sgn_rot)))
    for mx in (-2.3, 2.3):
        for my in (-2.3, 2.3):
            parts.append(cyl(c, M["marble"], 0.22, 3.6, (mx, my, 2.25), segs=14))
            parts.append(cone(c, M["gold"], 0.24, 0.02, 0.55, (mx, my, 4.25), segs=12))
    created.append(join_asset(root, "Dargah_Sharif_Mazar", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Dargah_Sharif_Mazar", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["dargah", "mazar", "ajmer sharif", "haji ali", "shrine", "islamic", "sufi", "chadar", "india", "walkthrough"]})

    # 10. KEDARNATH TEMPLE HIMALAYA (Walk-Through Stone Mandap, Shiva Lingam Sanctum & Snowy Backdrop Plinth!)
    c = make_col("Kedarnath_Temple_Himalaya", root)
    parts = [
        box(c, M["rock"], (7.6, 8.2, 0.65), (0, 0, 0.325)),
        box(c, M["snow"], (7.6, 3.2, 0.14), (0, 2.5, 0.68)),
    ] + build_walkthrough_room(c, M["rock"], M["sandstone_buff"], M["rock"], 4.2, 5.2, 2.8, door_w=1.8, door_h=2.2, win_mat=M["amber_glow"], loc=(0, 0.2, 0.65))
    parts.extend([
        cone(c, M["rock"], 1.45, 0.32, 3.4, (0, 0.8, 4.85), segs=8, smooth=False),
        cone(c, M["gold"], 0.18, 0.01, 0.72, (0, 0.8, 6.85), segs=10),
        # Inner Shiva Lingam + Brass Nandi outside porch
        cyl(c, M["basalt_statue"], 0.42, 0.22, (0, 1.4, 0.92), segs=18),
        cyl(c, M["basalt_statue"], 0.16, 0.55, (0, 1.4, 1.25), segs=16),
        sphere(c, M["amber_glow"], 0.12, (0, 1.4, 2.6), segs=10),
        box(c, M["bronze_patina"], (0.55, 0.95, 0.55), (0, -3.2, 0.98), bevel=0.06),
    ])
    created.append(join_asset(root, "Kedarnath_Temple_Himalaya", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Kedarnath_Temple_Himalaya", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["kedarnath", "temple", "mandir", "shiva", "himalaya", "uttarakhand", "lingam", "india", "walkthrough"]})

    # 11. JAMA MASJID DELHI (Courtyard, Fountain, 3 Hollow Striped Domes & Open Prayer Hall with Minbar!)
    c = make_col("Jama_Masjid_Delhi", root)
    parts = [
        box(c, M["sandstone_red"], (9.6, 8.8, 0.55), (0, 0, 0.275)),
        box(c, M["water"], (1.8, 1.8, 0.22), (0, -2.2, 0.62)),
        box(c, M["carpet_royal"], (6.8, 2.8, 0.06), (0, 2.2, 0.58)),
    ] + build_walkthrough_room(c, M["sandstone_red"], M["carpet_royal"], M["marble"], 7.2, 3.2, 3.2, door_w=3.2, door_h=2.7, win_mat=M["amber_glow"], loc=(0, 2.2, 0.55))
    parts.append(hollow_dome(c, M["marble"], 1.35, (0, 2.2, 3.75), scale=(1, 1, 1.15), segs=22, thickness=0.18))
    parts.append(hollow_dome(c, M["marble"], 0.95, (-2.2, 2.2, 3.75), scale=(1, 1, 1.15), segs=18, thickness=0.15))
    parts.append(hollow_dome(c, M["marble"], 0.95, (2.2, 2.2, 3.75), scale=(1, 1, 1.15), segs=18, thickness=0.15))
    for mx in (-3.9, 3.9):
        parts.append(cyl(c, M["sandstone_red"], 0.36, 5.6, (mx, 2.2, 3.35), segs=16))
        parts.append(sphere(c, M["marble"], 0.42, (mx, 2.2, 6.25), segs=14))
    created.append(join_asset(root, "Jama_Masjid_Delhi", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Jama_Masjid_Delhi", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["jama masjid", "mosque", "masjid", "delhi", "india", "eid", "walkthrough"]})

    # 9-25. Remaining Iconic Indian & World Landmarks
    # India Gate
    c = make_col("India_Gate_Delhi", root)
    parts = [
        box(c, M["sandstone_buff"], (5.8, 3.4, 0.45), (0, 0, 0.22)),
        box(c, M["sandstone_buff"], (1.4, 2.2, 4.2), (-1.65, 0, 2.55)),
        box(c, M["sandstone_buff"], (1.4, 2.2, 4.2), (1.65, 0, 2.55)),
        box(c, M["sandstone_buff"], (4.9, 2.3, 1.65), (0, 0, 5.15)),
        box(c, M["sandstone_red"], (5.2, 2.5, 0.45), (0, 0, 6.15)),
        cyl(c, M["sandstone_buff"], 0.55, 0.5, (0, 0, 6.6), segs=16),
        cone(c, M["amber_glow"], 0.16, 0.02, 0.45, (0, 0, 0.72), segs=10),
    ]
    created.append(join_asset(root, "India_Gate_Delhi", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "India_Gate_Delhi", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["india gate", "delhi", "new delhi", "capital", "monument"]})

    # Red Fort
    c = make_col("Red_Fort_Lahori_Gate", root)
    parts = [
        box(c, M["sandstone_red"], (8.8, 2.2, 3.4), (0, 0, 1.7)),
        box(c, M["sandstone_red"], (3.4, 2.6, 4.4), (0, 0, 2.2)),
        cyl(c, M["sandstone_red"], 0.65, 4.8, (-1.8, -0.8, 2.4), segs=12),
        cyl(c, M["sandstone_red"], 0.65, 4.8, (1.8, -0.8, 2.4), segs=12),
        sphere(c, M["marble"], 0.58, (-1.8, -0.8, 5.05), segs=14),
        sphere(c, M["marble"], 0.58, (1.8, -0.8, 5.05), segs=14),
        cyl(c, M["steel"], 0.04, 2.6, (0, 0, 5.6), segs=8),
        box(c, M["saffron"], (1.0, 0.04, 0.22), (0.5, 0, 6.65)),
        box(c, M["white_paint"], (1.0, 0.04, 0.22), (0.5, 0, 6.43)),
        box(c, M["leaf_rich"], (1.0, 0.04, 0.22), (0.5, 0, 6.21)),
    ]
    created.append(join_asset(root, "Red_Fort_Lahori_Gate", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Red_Fort_Lahori_Gate", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["red fort", "lal qila", "delhi", "independence", "monument"]})

    # Qutub Minar
    c = make_col("Qutub_Minar_Delhi", root)
    parts = [box(c, M["sandstone_buff"], (2.8, 2.8, 0.45), (0, 0, 0.22))]
    z = 0.45
    for idx, (r1, r2, h) in enumerate([(1.05, 0.86, 2.2), (0.84, 0.68, 1.8), (0.66, 0.52, 1.5), (0.50, 0.40, 1.2), (0.38, 0.30, 1.0)]):
        parts.append(cone(c, M["sandstone_red"] if idx < 3 else M["marble"], r1, r2, h, (0, 0, z + h * 0.5), segs=16))
        parts.append(torus(c, M["sandstone_buff"], r2 + 0.08, 0.07, (0, 0, z + h), segs=18))
        z += h
    created.append(join_asset(root, "Qutub_Minar_Delhi", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Qutub_Minar_Delhi", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["qutub minar", "delhi", "tower", "monument", "heritage"]})

    # Gateway of India
    c = make_col("Gateway_of_India_Mumbai", root)
    parts = [
        box(c, M["water"], (7.5, 4.5, 0.12), (0, 1.5, 0.06)),
        box(c, M["sandstone_buff"], (6.2, 2.4, 0.45), (0, 0, 0.22)),
        box(c, M["sandstone_buff"], (1.4, 2.0, 3.6), (-1.75, 0, 2.2)),
        box(c, M["sandstone_buff"], (1.4, 2.0, 3.6), (1.75, 0, 2.2)),
        box(c, M["sandstone_buff"], (5.2, 2.1, 1.4), (0, 0, 4.3)),
        sphere(c, M["sandstone_buff"], 0.95, (0, 0, 5.25), segs=18),
    ]
    for tx in (-2.5, -1.1, 1.1, 2.5):
        parts.append(cyl(c, M["sandstone_buff"], 0.22, 4.9, (tx, -0.9, 2.85), segs=10))
    created.append(join_asset(root, "Gateway_of_India_Mumbai", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Gateway_of_India_Mumbai", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["gateway of india", "mumbai", "26/11", "maharashtra", "sea", "monument"]})

    # Golden Temple Harmandir Sahib (Walk-Through Golden Darbar Hall, Hollow Vaulted Dome & Palki Sahib!)
    c = make_col("Golden_Temple_Harmandir", root)
    parts = [
        box(c, M["water"], (8.4, 8.4, 0.14), (0, 0, 0.07)),
        box(c, M["marble"], (3.6, 3.6, 0.45), (0, 0, 0.30)),
        box(c, M["marble"], (1.05, 2.8, 0.22), (0, -3.0, 0.22)),
        hollow_dome(c, M["gold"], 0.92, (0, 0, 2.28), scale=(1, 1, 1.18), segs=20, thickness=0.14),
        cone(c, M["gold"], 0.12, 0.01, 0.55, (0, 0, 3.55), segs=12),
        # Inner Palki Sahib & Crimson Rug
        box(c, M["carpet_royal"], (1.8, 1.8, 0.04), (0, 0, 0.54)),
        box(c, M["gold"], (0.75, 0.75, 0.65), (0, 0.3, 0.88)),
        sphere(c, M["amber_glow"], 0.10, (0, 0, 1.95), segs=10),
    ]
    for sgn_rot in (0, 1.57, 3.14, 4.71):
        px, py = math.sin(sgn_rot) * 1.25, -math.cos(sgn_rot) * 1.25
        parts.extend(arch_portal_wall(c, M["gold"], 2.5, 1.85, 0.16, 1.15, 1.45, (px, py, 0.52), rot=(0, 0, sgn_rot)))
    created.append(join_asset(root, "Golden_Temple_Harmandir", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Golden_Temple_Harmandir", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["golden temple", "amritsar", "punjab", "harmandir sahib", "gurudwara", "walkthrough"]})

    # Hawa Mahal
    c = make_col("Hawa_Mahal_Jaipur", root)
    parts = []
    for row in range(5):
        w = 5.4 - row * 0.85
        z = 0.55 + row * 1.05
        parts.append(box(c, M["sandstone_pink"], (w, 1.2, 1.0), (0, 0, z)))
        n_win = max(1, 5 - row)
        for wi in range(n_win):
            wx = -w * 0.35 + (wi / max(1, n_win - 1)) * (w * 0.70) if n_win > 1 else 0
            parts.append(cyl(c, M["amber_glow"], 0.22, 0.55, (wx, -0.58, z), segs=10))
    created.append(join_asset(root, "Hawa_Mahal_Jaipur", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Hawa_Mahal_Jaipur", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["hawa mahal", "jaipur", "rajasthan", "palace", "pink city"]})

    # Charminar
    c = make_col("Charminar_Hyderabad", root)
    parts = [box(c, M["plaster"], (3.4, 3.4, 3.0), (0, 0, 1.5))]
    for mx in (-1.6, 1.6):
        for my in (-1.6, 1.6):
            parts.append(cyl(c, M["plaster"], 0.34, 5.2, (mx, my, 2.6), segs=14))
            parts.append(sphere(c, M["plaster"], 0.38, (mx, my, 5.35), segs=14))
    created.append(join_asset(root, "Charminar_Hyderabad", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Charminar_Hyderabad", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["charminar", "hyderabad", "telangana", "monument"]})

    # Ram Mandir (Walk-Through Pillared Mandapa Hall + Garbhagriha Golden Throne & Hanging Brass Bell!)
    c = make_col("Ram_Mandir_Ayodhya", root)
    parts = [
        box(c, M["sandstone_pink"], (7.8, 5.6, 0.75), (0, 0, 0.38)),
    ] + build_walkthrough_room(c, M["sandstone_pink"], M["marble"], M["sandstone_buff"], 5.8, 3.6, 2.2, door_w=2.4, door_h=1.9, win_mat=M["amber_glow"], loc=(0, 0, 0.75))
    parts.extend([
        cone(c, M["sandstone_pink"], 1.35, 0.22, 3.8, (1.5, 0, 4.85), segs=8, smooth=False),
        cone(c, M["gold"], 0.16, 0.01, 0.75, (1.5, 0, 7.05), segs=10),
        cone(c, M["sandstone_pink"], 0.95, 0.22, 1.6, (-0.3, 0, 3.7), segs=8, smooth=False),
        cone(c, M["sandstone_pink"], 0.75, 0.22, 1.2, (-1.8, 0, 3.4), segs=8, smooth=False),
        # Sanctum Altar Throne + Golden Ghanta Bell inside!
        box(c, M["gold"], (1.1, 0.8, 0.65), (1.8, 0, 1.20)),
        cone(c, M["gold"], 0.14, 0.04, 0.22, (0.2, 0, 2.55), segs=12),
        sphere(c, M["amber_glow"], 0.12, (1.8, 0, 2.35), segs=10),
    ])
    for px in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):
        parts.append(cyl(c, M["sandstone_buff"], 0.16, 2.2, (px, -1.95, 1.85), segs=10))
    created.append(join_asset(root, "Ram_Mandir_Ayodhya", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Ram_Mandir_Ayodhya", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["ram mandir", "ayodhya", "up", "temple", "nagara", "walkthrough"]})

    # Lotus Temple Delhi + Victoria Memorial Kolkata + Kashi Vishwanath + Gothic Cathedral + White House + Kaaba Mecca
    c = make_col("Lotus_Temple_Delhi", root)
    parts = [
        cyl(c, M["water"], 4.6, 0.14, (0, 0, 0.07), segs=28),
        cyl(c, M["marble"], 3.0, 0.35, (0, 0, 0.30), segs=24),
    ] + arch_portal_wall(c, M["marble"], 2.2, 2.0, 0.20, 1.4, 1.7, (0, -2.6, 0.45))
    for pi in range(9):
        ang = pi * 2 * math.pi / 9
        if abs(ang - math.pi * 1.5) > 0.35:
            parts.append(cone(c, M["white_paint"], 1.05, 0.08, 2.6, (math.cos(ang) * 2.2, math.sin(ang) * 2.2, 1.65), rot=(math.sin(ang) * 0.28, -math.cos(ang) * 0.28, ang), segs=6))
        parts.append(cone(c, M["white_paint"], 0.85, 0.06, 3.2, (math.cos(ang + 0.3) * 1.5, math.sin(ang + 0.3) * 1.5, 2.15), rot=(math.sin(ang + 0.3) * 0.18, -math.cos(ang + 0.3) * 0.18, ang), segs=6))
    for bx in (-1.2, 0.0, 1.2):
        parts.append(box(c, M["white_paint"], (0.65, 1.2, 0.42), (bx, 0.4, 0.68)))
    created.append(join_asset(root, "Lotus_Temple_Delhi", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Lotus_Temple_Delhi", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["lotus temple", "delhi", "bahai", "flower", "temple", "architecture", "walkthrough"]})

    c = make_col("Victoria_Memorial_Kolkata", root)
    parts = [
        box(c, M["marble"], (8.8, 6.2, 0.55), (0, 0, 0.275)),
    ] + build_walkthrough_room(c, M["marble"], M["marble"], M["marble"], 7.8, 4.4, 2.8, door_w=2.4, door_h=2.3, win_mat=M["amber_glow"], loc=(0, 0, 0.55))
    parts.extend([
        hollow_dome(c, M["marble"], 1.45, (0, 0, 3.35), scale=(1, 1, 1.2), segs=22, thickness=0.18),
        cyl(c, M["bronze_patina"], 0.12, 0.85, (0, 0, 5.45), segs=10),
    ])
    for cx_m in (-3.2, 3.2):
        parts.append(sphere(c, M["marble"], 0.65, (cx_m, 0, 3.65), segs=14))
    created.append(join_asset(root, "Victoria_Memorial_Kolkata", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Victoria_Memorial_Kolkata", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["victoria memorial", "kolkata", "west bengal", "marble", "museum", "india", "walkthrough"]})

    c = make_col("Kashi_Vishwanath_Temple", root)
    parts = [
        box(c, M["sandstone_red"], (6.2, 6.2, 0.55), (0, 0, 0.275)),
    ] + build_walkthrough_room(c, M["sandstone_buff"], M["marble"], M["gold"], 4.4, 4.4, 2.6, door_w=2.0, door_h=2.1, win_mat=M["amber_glow"], loc=(0, 0, 0.55))
    parts.extend([
        cone(c, M["gold"], 1.55, 0.22, 3.4, (0, 0, 4.85), segs=8, smooth=False),
        cyl(c, M["basalt_statue"], 0.36, 0.20, (0, 0.5, 0.82), segs=16),
        cyl(c, M["basalt_statue"], 0.14, 0.48, (0, 0.5, 1.12), segs=14),
    ])
    created.append(join_asset(root, "Kashi_Vishwanath_Temple", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Kashi_Vishwanath_Temple", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["kashi vishwanath", "varanasi", "banaras", "temple", "shiva", "gold", "india", "walkthrough"]})

    c = make_col("Gothic_Cathedral_Church", root)
    parts = build_walkthrough_room(c, M["sandstone_buff"], M["marble"], M["sandstone_buff"], 6.4, 10.2, 4.6, door_w=2.4, door_h=3.2, win_mat=M["stained_glass"])
    parts.extend([
        box(c, M["sandstone_buff"], (1.4, 1.4, 7.2), (-2.5, -4.6, 3.6)),
        box(c, M["sandstone_buff"], (1.4, 1.4, 7.2), (2.5, -4.6, 3.6)),
        cone(c, M["iron"], 0.95, 0.03, 2.6, (-2.5, -4.6, 8.5), segs=4, smooth=False),
        cone(c, M["iron"], 0.95, 0.03, 2.6, (2.5, -4.6, 8.5), segs=4, smooth=False),
        cyl(c, M["stained_glass"], 0.85, 0.22, (0, -5.1, 3.8), rot=(math.pi / 2, 0, 0), segs=20),
        box(c, M["carpet_royal"], (1.4, 8.6, 0.04), (0, 0.2, 0.18)),
        box(c, M["gold"], (2.0, 0.9, 1.05), (0, 4.0, 0.68)),
    ])
    for py in (-2.4, -1.0, 0.4, 1.8):
        for px in (-1.8, 1.8):
            parts.append(box(c, M["wood_polish"], (1.8, 0.45, 0.85), (px, py, 0.58)))
    created.append(join_asset(root, "Gothic_Cathedral_Church", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Gothic_Cathedral_Church", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["cathedral", "church", "notre dame", "vatican", "gothic", "pews", "altar", "europe", "walkthrough"]})

    c = make_col("White_House_Washington", root)
    parts = build_walkthrough_room(c, M["white_paint"], M["carpet_royal"], M["white_paint"], 8.6, 5.8, 3.4, door_w=2.2, door_h=2.6, win_mat=M["amber_glow"])
    parts.extend([
        cone(c, M["white_paint"], 2.8, 0.1, 1.1, (0, -3.2, 3.95), scale=(1.0, 0.5, 1.0), segs=4, smooth=False),
        box(c, M["wood_polish"], (2.0, 1.0, 0.82), (0, 1.2, 0.57)),  # Resolute Desk inside
        box(c, M["wood_polish"], (0.65, 0.65, 1.15), (0, 2.0, 0.72)),
    ])
    for cx_w in (-2.0, -1.0, 1.0, 2.0):
        parts.append(cyl(c, M["white_paint"], 0.15, 3.4, (cx_w, -3.3, 1.7), segs=12))
    created.append(join_asset(root, "White_House_Washington", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "White_House_Washington", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["white house", "usa", "washington", "president", "oval office", "america", "walkthrough"]})

    c = make_col("Grand_Mosque_Kaaba_Mecca", root)
    parts = [
        cyl(c, M["marble"], 5.6, 0.25, (0, 0, 0.125), segs=32),
        box(c, M["iron"], (2.2, 2.2, 2.6), (0, 0, 1.55)),
        box(c, M["gold"], (2.24, 2.24, 0.24), (0, 0, 2.25)),
        box(c, M["gold"], (0.45, 0.06, 1.15), (0.55, -1.12, 1.15)),
    ]
    for ai in range(18):
        ang = ai * 2 * math.pi / 18
        if abs(ang - math.pi * 1.5) > 0.35:
            parts.append(box(c, M["sandstone_buff"], (1.6, 0.65, 2.4), (math.cos(ang) * 5.2, math.sin(ang) * 5.2, 1.35), rot=(0, 0, ang + 1.57)))
    created.append(join_asset(root, "Grand_Mosque_Kaaba_Mecca", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Grand_Mosque_Kaaba_Mecca", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["kaaba", "mecca", "makkah", "masjid al haram", "islamic", "hajj", "walkthrough"]})

    # Konark Sun Wheel + Sanchi Stupa + Eiffel Tower + Burj Khalifa + Giza + Big Ben + Colosseum + Sydney Opera + Great Wall
    c = make_col("Konark_Sun_Wheel", root)
    parts = [
        box(c, M["sandstone_red"], (3.4, 1.4, 0.45), (0, 0, 0.225)),
        torus(c, M["sandstone_buff"], 1.25, 0.14, (0, 0, 1.65), rot=(math.pi / 2, 0, 0), segs=24),
        cyl(c, M["sandstone_red"], 0.28, 0.36, (0, 0, 1.65), rot=(math.pi / 2, 0, 0), segs=16),
    ]
    for si in range(12):
        parts.append(cyl(c, M["sandstone_buff"], 0.045, 2.4, (0, 0, 1.65), rot=(0, si * math.pi / 12, 0), segs=8))
    created.append(join_asset(root, "Konark_Sun_Wheel", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Konark_Sun_Wheel", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["konark", "sun temple", "odisha", "wheel", "chakra", "heritage"]})

    c = make_col("Sanchi_Stupa", root)
    parts = [
        cyl(c, M["sandstone_buff"], 3.2, 0.65, (0, 0, 0.325), segs=24),
        sphere(c, M["sandstone_pink"], 2.35, (0, 0, 0.65), scale=(1, 1, 0.85), segs=22),
        box(c, M["sandstone_buff"], (0.75, 0.75, 0.45), (0, 0, 2.75)),
        cyl(c, M["sandstone_buff"], 0.08, 0.75, (0, 0, 3.25), segs=10),
        box(c, M["sandstone_red"], (0.28, 0.28, 2.1), (-0.85, -3.3, 1.05)),
        box(c, M["sandstone_red"], (0.28, 0.28, 2.1), (0.85, -3.3, 1.05)),
        box(c, M["sandstone_red"], (2.4, 0.28, 0.25), (0, -3.3, 2.0)),
    ]
    created.append(join_asset(root, "Sanchi_Stupa", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Sanchi_Stupa", "pack": "08_landmarks_india_world.blend", "category": "landmarks_india", "keywords": ["sanchi", "stupa", "madhya pradesh", "buddhist", "ashoka", "heritage"]})

    c = make_col("Eiffel_Tower_Paris", root)
    parts = []
    for sx, sy in [(-1.4, -1.4), (1.4, -1.4), (-1.4, 1.4), (1.4, 1.4)]:
        parts.append(tube_curve(c, M["bronze"], [(sx, sy, 0), (sx * 0.65, sy * 0.65, 2.2), (sx * 0.35, sy * 0.35, 5.2), (sx * 0.12, sy * 0.12, 8.2)], rad=0.14))
    parts += [
        box(c, M["bronze"], (2.5, 2.5, 0.26), (0, 0, 2.2)),
        box(c, M["bronze"], (1.5, 1.5, 0.22), (0, 0, 5.0)),
        box(c, M["bronze"], (0.7, 0.7, 0.18), (0, 0, 7.6)),
        cyl(c, M["bronze"], 0.05, 1.6, (0, 0, 9.0), segs=8),
    ]
    created.append(join_asset(root, "Eiffel_Tower_Paris", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Eiffel_Tower_Paris", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["eiffel tower", "paris", "france", "europe", "landmark"]})

    c = make_col("Burj_Khalifa_Dubai", root)
    parts = [cyl(c, M["steel"], 1.6 - t * 0.21, 1.8, (math.cos(t * 0.45) * 0.12, math.sin(t * 0.45) * 0.12, t * 1.65 + 0.9), segs=6) for t in range(7)]
    parts.append(cyl(c, M["steel"], 0.06, 2.6, (0, 0, 12.6), segs=8))
    created.append(join_asset(root, "Burj_Khalifa_Dubai", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Burj_Khalifa_Dubai", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["burj khalifa", "dubai", "uae", "tower", "tallest", "landmark"]})

    c = make_col("Great_Pyramid_Giza", root)
    parts = [
        box(c, M["sandstone_buff"], (8.5, 8.5, 0.2), (0, 0, 0.1)),
        cone(c, M["sandstone_buff"], 3.8, 0.02, 3.6, (0, 0, 1.9), segs=4, smooth=False),
        cone(c, M["gold"], 0.45, 0.02, 0.42, (0, 0, 3.55), segs=4, smooth=False),
    ]
    created.append(join_asset(root, "Great_Pyramid_Giza", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Great_Pyramid_Giza", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["pyramid", "egypt", "giza", "pharaoh", "ancient", "landmark"]})

    c = make_col("Big_Ben_London", root)
    parts = [
        box(c, M["sandstone_buff"], (1.6, 1.6, 6.2), (0, 0, 3.1)),
        box(c, M["amber_glow"], (1.72, 0.9, 0.9), (0, 0, 5.4)),
        box(c, M["amber_glow"], (0.9, 1.72, 0.9), (0, 0, 5.4)),
        cone(c, M["iron"], 1.15, 0.04, 2.4, (0, 0, 7.4), segs=4, smooth=False),
    ]
    created.append(join_asset(root, "Big_Ben_London", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Big_Ben_London", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["big ben", "london", "uk", "england", "clock", "landmark"]})

    c = make_col("Colosseum_Rome", root)
    parts = [cyl(c, M["soil"], 2.8, 0.14, (0, 0, 0.07), segs=24)]
    for tier in range(3):
        zc = 0.45 + tier * 0.85
        n_bays = 24 if tier < 2 else 16
        parts.append(torus(c, M["sandstone_buff"], 2.95, 0.14, (0, 0, zc + 0.42), segs=28))
        for bi in range(n_bays):
            ang = bi * 2 * math.pi / 24
            parts.append(box(c, M["sandstone_buff"], (0.28, 0.44, 0.72), (math.cos(ang) * 2.95, math.sin(ang) * 2.95, zc), rot=(0, 0, ang)))
    created.append(join_asset(root, "Colosseum_Rome", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Colosseum_Rome", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["colosseum", "rome", "italy", "arena", "gladiator", "landmark"]})

    c = make_col("Sydney_Opera_House", root)
    parts = [box(c, M["concrete"], (7.5, 4.5, 0.45), (0, 0, 0.225))]
    for sx, sz in [(-2.2, 2.0), (-0.7, 2.5), (0.9, 2.3), (2.2, 1.7)]:
        parts.append(cone(c, M["white_paint"], 1.35, 0.08, sz, (sx, 0, 0.45 + sz * 0.5), rot=(math.radians(-18), 0, 0), segs=12))
    created.append(join_asset(root, "Sydney_Opera_House", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Sydney_Opera_House", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["sydney opera house", "australia", "sydney", "landmark"]})

    c = make_col("Great_Wall_China_Tower", root)
    parts = [
        box(c, M["rock"], (7.2, 1.4, 2.2), (0, 0, 1.1)),
        box(c, M["brick_old"], (2.2, 1.8, 3.6), (0, 0, 1.8)),
        box(c, M["clay_crimson"], (2.6, 2.1, 0.35), (0, 0, 3.75)),
    ]
    created.append(join_asset(root, "Great_Wall_China_Tower", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Great_Wall_China_Tower", "pack": "08_landmarks_india_world.blend", "category": "landmarks_world", "keywords": ["great wall", "china", "wall", "fort", "landmark"]})

    # Reorder highlight tiles on preview grid to showcase sculpted statues + Dargah + Taj Mahal + Temples + World Monuments!
    featured_ids = {
        "Statue_of_Unity_Gujarat", "Statue_of_Liberty_NYC", "Mahatma_Gandhi_Statue", "Shiva_Adiyogi_Bust",
        "Lord_Buddha_Statue", "Christ_the_Redeemer_Rio", "Taj_Mahal_Agra", "Dargah_Sharif_Mazar",
        "Ram_Mandir_Ayodhya", "Kedarnath_Temple_Himalaya", "Golden_Temple_Harmandir", "Jama_Masjid_Delhi",
        "Lotus_Temple_Delhi", "Victoria_Memorial_Kolkata", "Kashi_Vishwanath_Temple", "Gothic_Cathedral_Church",
        "White_House_Washington", "Grand_Mosque_Kaaba_Mecca", "India_Gate_Delhi", "Red_Fort_Lahori_Gate",
        "Gateway_of_India_Mumbai", "Hawa_Mahal_Jaipur", "Eiffel_Tower_Paris", "Burj_Khalifa_Dubai", "Colosseum_Rome",
    }
    featured = [ob for ob in created if ob.name in featured_ids]
    render_pack_preview_grid("08_landmarks", featured or created, os.path.join(PREV_DIR, "preview_08_landmarks.jpg"), cols_n=5, max_items=25)
    save_catalog_entries("08_landmarks", entries)
    out_b = os.path.join(PACKS_DIR, "08_landmarks_india_world.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 08 UPGRADED & SAVED: {out_b} ({len(created)} MakeHuman-sculpted statues & landmarks)")


if __name__ == "__main__":
    build_pack()
