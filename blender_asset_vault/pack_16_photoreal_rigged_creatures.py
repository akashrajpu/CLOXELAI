"""
Pack 16: Photorealistic Rigify-Rigged Anatomical Creatures & Characters (Blender 4.4.3)
======================================================================================
Built around Blender's official Rigify Wolf, Cat, and Horse control rigs (`rigify_generate()`):
1. Dog_Doberman_Rigify     (Satin Black & Rust Doberman + alert panting/wagging tail)
2. Dog_Studio_Rigify       (Anatomical Studio Hound matching user reference + trot cycle)
3. Dog_Shepherd_Rigify     (German Shepherd coat + Rigify IK/FK trot cycle)
4. Wolf_Timber_Rigify      (Silver-Grey Timber Wolf + bushy tail + Rigify IK/FK)
5. Tiger_Bengal_Rigify     (Royal Bengal Tiger on Rigify Cat rig + prowl cycle)
6. Lion_Gir_Rigify         (Asiatic Lion + sculpted shaggy mane on Rigify Cat rig)
7. Leopard_Panther_Rigify  (Spotted Leopard on Rigify Cat rig + stealth prowl)
8. Horse_Marwari_Rigify    (Sculpted Marwari Warhorse on official Rigify Horse rig + gallop)
"""
import math
import os
import sys
_CUR_DIR = os.path.dirname(os.path.abspath(__file__))
if _CUR_DIR not in sys.path:
    sys.path.insert(0, _CUR_DIR)

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, link, box, cyl, cone, sphere,
    loft_tube_mesh, tube_curve, fuse_sculpt_mesh, make_noise_mat, set_inp,
    render_pack_preview_grid, save_catalog_entries
)


def _enable_rigify():
    try:
        bpy.ops.preferences.addon_enable(module="rigify")
    except Exception:
        import addon_utils
        addon_utils.enable("rigify", default_set=True, persistent=True)


def _clone_rigify_template(tmpl_rig, new_name, col):
    """Clone an already-generated Rigify armature cleanly so multi-creature builds skip redundant 30s generation."""
    r = tmpl_rig.copy()
    r.data = tmpl_rig.data.copy()
    r.animation_data_clear()
    r.name = new_name
    link(r, col)
    return r


def _make_dog_coat_mat(name="V_DogDoberman", mode="doberman"):
    """Photorealistic Black & Rust Doberman (legs, muzzle & chest points), White Studio, Shepherd, or Timber Wolf coat."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    if mode == "studio_clay":
        return make_noise_mat(name, (0.78, 0.78, 0.79), (0.88, 0.88, 0.90), rough=0.48, scale=18.0, bump=0.06, sss=0.05)

    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Roughness", 0.42 if mode == "doberman" else 0.66)
    set_inp(bs, ["Sheen Weight", "Sheen"], 0.58)
    set_inp(bs, "Sheen Roughness", 0.45)

    tc = ns.new("ShaderNodeTexCoord")
    ao = ns.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.16

    sep = ns.new("ShaderNodeSeparateXYZ")
    ls.new(tc.outputs["Object"], sep.inputs["Vector"])
    no = ns.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 185.0
    no.inputs["Detail"].default_value = 10.0
    no.inputs["Roughness"].default_value = 0.75
    ls.new(tc.outputs["Object"], no.inputs["Vector"])

    if mode == "doberman":
        c_black = (0.014, 0.013, 0.016, 1.0)
        c_rust = (0.35, 0.125, 0.032, 1.0)
        rmp_leg = ns.new("ShaderNodeValToRGB")
        rmp_leg.color_ramp.elements[0].position = 0.25
        rmp_leg.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
        rmp_leg.color_ramp.elements[1].position = 0.35
        rmp_leg.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
        ls.new(sep.outputs["Z"], rmp_leg.inputs["Fac"])

        # Muzzle tan mask (y < -0.69 & z < 0.845)
        lt_y = ns.new("ShaderNodeMath"); lt_y.operation = "LESS_THAN"; lt_y.inputs[1].default_value = -0.69
        ls.new(sep.outputs["Y"], lt_y.inputs[0])
        lt_z = ns.new("ShaderNodeMath"); lt_z.operation = "LESS_THAN"; lt_z.inputs[1].default_value = 0.845
        ls.new(sep.outputs["Z"], lt_z.inputs[0])
        muz_mul = ns.new("ShaderNodeMath"); muz_mul.operation = "MULTIPLY"
        ls.new(lt_y.outputs["Value"], muz_mul.inputs[0]); ls.new(lt_z.outputs["Value"], muz_mul.inputs[1])

        # Chest twin rust-tan shield zone ONLY on front lower chest (y in -0.26..-0.10 AND z < 0.72)
        gt_cy = ns.new("ShaderNodeMath"); gt_cy.operation = "GREATER_THAN"; gt_cy.inputs[1].default_value = -0.26
        ls.new(sep.outputs["Y"], gt_cy.inputs[0])
        lt_cy = ns.new("ShaderNodeMath"); lt_cy.operation = "LESS_THAN"; lt_cy.inputs[1].default_value = -0.10
        ls.new(sep.outputs["Y"], lt_cy.inputs[0])
        lt_cz = ns.new("ShaderNodeMath"); lt_cz.operation = "LESS_THAN"; lt_cz.inputs[1].default_value = 0.70
        ls.new(sep.outputs["Z"], lt_cz.inputs[0])
        ch_y = ns.new("ShaderNodeMath"); ch_y.operation = "MULTIPLY"
        ls.new(gt_cy.outputs["Value"], ch_y.inputs[0]); ls.new(lt_cy.outputs["Value"], ch_y.inputs[1])
        ch_yz = ns.new("ShaderNodeMath"); ch_yz.operation = "MULTIPLY"
        ls.new(ch_y.outputs["Value"], ch_yz.inputs[0]); ls.new(lt_cz.outputs["Value"], ch_yz.inputs[1])

        tan_mask = ns.new("ShaderNodeMath"); tan_mask.operation = "MAXIMUM"
        ls.new(rmp_leg.outputs["Color"], tan_mask.inputs[0]); ls.new(muz_mul.outputs["Value"], tan_mask.inputs[1])
        tan_all = ns.new("ShaderNodeMath"); tan_all.operation = "MAXIMUM"
        ls.new(tan_mask.outputs["Value"], tan_all.inputs[0]); ls.new(ch_yz.outputs["Value"], tan_all.inputs[1])

        cmix = ns.new("ShaderNodeMix"); cmix.data_type = "RGBA"
        cmix.inputs[6].default_value = c_black; cmix.inputs[7].default_value = c_rust
        ls.new(tan_all.outputs["Value"], cmix.inputs["Factor"])
        base_src = cmix.outputs[2]
    elif mode == "wolf":
        rmp = ns.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.34
        rmp.color_ramp.elements[0].color = (0.58, 0.56, 0.52, 1.0)
        rmp.color_ramp.elements[1].position = 0.72
        rmp.color_ramp.elements[1].color = (0.14, 0.13, 0.13, 1.0)
        ls.new(sep.outputs["Z"], rmp.inputs["Fac"])
        base_src = rmp.outputs["Color"]
    else:
        rmp = ns.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.45
        rmp.color_ramp.elements[0].color = (0.48, 0.30, 0.11, 1.0)
        rmp.color_ramp.elements[1].position = 0.78
        rmp.color_ramp.elements[1].color = (0.04, 0.03, 0.025, 1.0)
        ls.new(sep.outputs["Z"], rmp.inputs["Fac"])
        base_src = rmp.outputs["Color"]

    mul = ns.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 0.65
    ls.new(base_src, mul.inputs[6]); ls.new(ao.outputs["Color"], mul.inputs[7])
    ls.new(mul.outputs[2], bs.inputs["Base Color"])

    bmp = ns.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14 if mode == "doberman" else 0.30
    bmp.inputs["Distance"].default_value = 0.008
    ls.new(no.outputs["Fac"], bmp.inputs["Height"])
    ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _build_multi_toe_paw(col, mat_coat, mat_claw, center_xy, side_sgn, paw_scale=1.0):
    """Build crisp sculpted 4-toed paw with arched digits, ground pad & dark curved claws."""
    px, py = center_xy
    sc = paw_scale
    parts = [
        sphere(col, mat_coat, 0.036 * sc, (px, py, 0.032 * sc), scale=(0.95, 1.15, 0.68), segs=12),
        sphere(col, mat_claw, 0.026 * sc, (px, py + 0.008 * sc, 0.012 * sc), scale=(1.0, 1.0, 0.42), segs=10),
    ]
    for dx, dy, tr in [(-0.024, -0.028, 0.018), (-0.008, -0.042, 0.022), (0.008, -0.042, 0.022), (0.024, -0.028, 0.018)]:
        tx, ty = px + dx * side_sgn * sc, py + dy * sc
        parts.append(loft_tube_mesh(col, mat_coat, "ToeDigit", [
            {"pos": (px + dx * 0.5 * side_sgn * sc, py - 0.010 * sc, 0.032 * sc), "rx": tr * 0.72 * sc, "ry": tr * 0.72 * sc},
            {"pos": (tx, ty + 0.012 * sc, 0.024 * sc), "rx": tr * 0.68 * sc, "ry": tr * 0.68 * sc},
            {"pos": (tx, ty, 0.016 * sc), "rx": tr * 0.58 * sc, "ry": tr * 0.56 * sc},
        ], n_seg=10, subdiv=1))
        parts.append(cone(col, mat_claw, tr * 0.30 * sc, 0.002 * sc, 0.022 * sc, (tx, ty - 0.015 * sc, 0.011 * sc), rot=(math.radians(-108), 0, 0), segs=8))
    return parts


def _build_erect_canine_ear(col, mat, side_sgn):
    bm = bmesh.new()
    specs = [
        ((0.068 * side_sgn, -0.555, 0.945), 0.036, 0.026, 0.008),
        ((0.082 * side_sgn, -0.560, 0.995), 0.034, 0.022, 0.012),
        ((0.092 * side_sgn, -0.564, 1.055), 0.026, 0.016, 0.010),
        ((0.100 * side_sgn, -0.568, 1.110), 0.015, 0.009, 0.006),
        ((0.104 * side_sgn, -0.570, 1.155), 0.004, 0.003, 0.002),
    ]
    n_seg, rings = 12, []
    for (cx, cy, cz), w_lat, d_front, conc in specs:
        row = []
        for si in range(n_seg):
            ang = 2 * math.pi * si / n_seg
            lx, ly = math.cos(ang) * d_front, math.sin(ang) * w_lat
            if math.sin(ang) < 0:
                ly *= 0.45; lx += conc
            row.append(bm.verts.new((cx + lx * 0.45 * side_sgn + ly * 0.88 * side_sgn, cy - lx * 0.88 + ly * 0.45, cz)))
        rings.append(row)
    for ri in range(len(rings) - 1):
        for si in range(n_seg):
            sn = (si + 1) % n_seg
            bm.faces.new((rings[ri][si], rings[ri][sn], rings[ri + 1][sn], rings[ri + 1][si])).smooth = True
    tip_v = bm.verts.new((0.106 * side_sgn, -0.572, 1.170))
    for si in range(n_seg):
        bm.faces.new((rings[-1][si], rings[-1][(si + 1) % n_seg], tip_v)).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"CanineEar_{side_sgn}_Mesh"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f"CanineEar_{side_sgn}", me)
    ob.data.materials.append(mat)
    return link(ob, col)


def _build_lolling_tongue(col, mat_tongue):
    bm = bmesh.new()
    steps, n_seg, rings = 9, 14, []
    for i in range(steps):
        t = i / (steps - 1)
        py, pz = -0.685 - t * 0.125, 0.790 - (t ** 1.55) * 0.055
        w = 0.021 * math.sin(max(0.15, (1.0 - t * 0.45)) * math.pi * 0.55)
        th = 0.0065 * (1.0 - 0.30 * t)
        row = []
        for si in range(n_seg):
            ang = 2 * math.pi * si / n_seg
            cs, sn = math.cos(ang), math.sin(ang)
            groove = -0.0020 * max(0.0, sn) * math.exp(-((cs * 2.2) ** 2))
            row.append(bm.verts.new((cs * w, py, pz + sn * th + groove)))
        rings.append(row)
    for i in range(steps - 1):
        for si in range(n_seg):
            sn = (si + 1) % n_seg
            bm.faces.new((rings[i][si], rings[i][sn], rings[i + 1][sn], rings[i + 1][si])).smooth = True
    bm.faces.new(rings[-1]).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("DogTongue_Mesh"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("DogTongue", me)
    ob.data.materials.append(mat_tongue)
    ob.modifiers.new("Sub", "SUBSURF").levels = 1
    return link(ob, col)


def _skin_mesh_to_rigify_def(mesh_obj, rig_obj, scale_fac=1.0, z_chin_cut=0.77, y_nose_cut=-0.66):
    """Smoothly bind sculpted mesh vertices to Rigify `DEF-*` deform bones via capsule proximity + side lock."""
    def_bones = [b for b in rig_obj.data.bones if b.name.startswith("DEF-")]
    vg_map = {b.name: mesh_obj.vertex_groups.new(name=b.name) for b in def_bones}

    bone_segs = []
    for b in def_bones:
        bn = b.name
        side = "L" if (".L" in bn or "_L" in bn) else ("R" if (".R" in bn or "_R" in bn) else "C")
        rad = 0.085
        if "spine" in bn: rad = 0.22
        elif "thigh" in bn or "shoulder" in bn or "upper_arm" in bn: rad = 0.145
        elif "shin" in bn or "forearm" in bn or "fore_shin" in bn or "hind_foot" in bn or "forefoot" in bn: rad = 0.115
        elif "toe" in bn or "foot" in bn or "paw" in bn: rad = 0.068
        elif "jaw" in bn or "tongue" in bn: rad = 0.052
        elif "ear" in bn: rad = 0.065
        elif "nose" in bn: rad = 0.055
        elif "tail" in bn: rad = 0.085
        bone_segs.append((bn, b.head_local.copy(), b.tail_local.copy(), rad * scale_fac, side))

    for vi, v in enumerate(mesh_obj.data.vertices):
        p = v.co
        scores = []
        for bn, hv, tv, rad, side in bone_segs:
            if side == "L" and p.x < -0.02 * scale_fac: continue
            if side == "R" and p.x > 0.02 * scale_fac: continue
            if z_chin_cut and p.z < z_chin_cut and p.y < y_nose_cut and "nose" in bn: continue
            ab = tv - hv
            proj = max(0.0, min(1.0, (p - hv).dot(ab) / max(1e-6, ab.length_squared)))
            d = (p - (hv + ab * proj)).length
            scores.append((bn, math.exp(-((d / max(0.03 * scale_fac, rad)) ** 2) * 1.65)))
        scores.sort(key=lambda x: x[1], reverse=True)
        top = [(n, w) for n, w in scores[:3] if w > 1e-4] or [(bone_segs[0][0], 1.0)]
        tot = sum(w for _, w in top)
        for bn, w in top:
            vg_map[bn].add([vi], w / tot, "REPLACE")

    mod = mesh_obj.modifiers.new("RigifyDeform", "ARMATURE")
    mod.object = rig_obj
    mod.use_vertex_groups = True


def _create_wolf_rigify_template(col):
    _enable_rigify()
    bpy.ops.object.armature_wolf_metarig_add()
    m = bpy.context.active_object
    link(m, col)
    bpy.context.view_layer.objects.active = m
    bpy.ops.object.mode_set(mode="EDIT")
    eb = m.data.edit_bones
    for sx_t, sx in (("L", 1), ("R", -1)):
        if f"ear.{sx_t}" in eb:
            eb[f"ear.{sx_t}"].head = (0.072 * sx, -0.555, 0.945)
            eb[f"ear.{sx_t}"].tail = (0.088 * sx, -0.562, 1.015)
        for idx_e, z_e in [(".001", 1.06), (".002", 1.11), (".003", 1.15), (".004", 1.165)]:
            if f"ear.{sx_t}{idx_e}" in eb:
                eb[f"ear.{sx_t}{idx_e}"].head = (0.092 * sx, -0.565, z_e - 0.04)
                eb[f"ear.{sx_t}{idx_e}"].tail = (0.104 * sx, -0.570, z_e)
    for tname, tp in [("spine.003", (0, 0.50, 0.74)), ("spine.002", (0, 0.57, 0.64)), ("spine.001", (0, 0.62, 0.49)), ("spine", (0, 0.65, 0.34))]:
        if tname in eb:
            eb[tname].tail = tp
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT"); m.select_set(True); bpy.context.view_layer.objects.active = m
    bpy.ops.pose.rigify_generate()
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o != m)
    bpy.data.objects.remove(m, do_unlink=True)
    return rig


def build_rigged_photoreal_dog(col, name="Dog_Doberman_Rigify", style="doberman", action="alert_pant",
                               loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, start_f=1, end_f=64, M=None,
                               rig_template=None):
    """Build Photorealistic Anatomical Dog/Wolf on live Rigify Wolf IK/FK rig."""
    if M is None: M = get_mats()
    dcol = make_col(name, col)
    mat_coat = _make_dog_coat_mat(f"V_Coat_{style}", mode=style)
    mat_nose = make_noise_mat("V_WetNoseBlack", (0.015, 0.015, 0.018), (0.035, 0.035, 0.04), rough=0.22, scale=40.0, coat=0.55)
    mat_tongue = make_noise_mat("V_WetPinkTongue", (0.76, 0.22, 0.28), (0.88, 0.34, 0.38), rough=0.18, scale=32.0, sss=0.45, coat=0.65)
    def _st(pts):
        return [{"pos": p[0], "rx": p[1], "ry": p[2], "asym_top": p[3] if len(p) > 3 else 1.0, "asym_bot": p[4] if len(p) > 4 else 1.0} for p in pts]

    flesh_col = make_col("_DogFleshTmp", dcol)
    is_wolf = (style == "wolf")
    tail_rad = 0.052 if is_wolf else 0.034
    spine = _st([
        ((0.0, -0.822, 0.832), 0.038, 0.032), ((0.0, -0.745, 0.848), 0.052, 0.046),
        ((0.0, -0.668, 0.875), 0.072, 0.064), ((0.0, -0.585, 0.922), 0.098, 0.094, 1.08, 0.88),
        ((0.0, -0.485, 0.898), 0.105, 0.105), ((0.0, -0.355, 0.838), 0.125, 0.145, 1.04, 1.15),
        ((0.0, -0.205, 0.775), 0.155, 0.195, 1.06, 1.28), ((0.0, -0.065, 0.745), 0.165, 0.220, 1.06, 1.32),
        ((0.0,  0.095, 0.755), 0.156, 0.195, 1.04, 1.12), ((0.0,  0.265, 0.778), 0.132, 0.142, 1.02, 0.78),
        ((0.0,  0.415, 0.768), 0.145, 0.152, 1.05, 0.90), ((0.0,  0.515, 0.725), 0.062, 0.066),
    ])
    flesh = [
        loft_tube_mesh(flesh_col, mat_coat, "DogSpineBody", spine, n_seg=24, subdiv=1),
        loft_tube_mesh(flesh_col, mat_coat, "DogLowerJaw", _st([
            ((0.0, -0.600, 0.842), 0.056, 0.036), ((0.0, -0.700, 0.796), 0.038, 0.026), ((0.0, -0.798, 0.764), 0.026, 0.018),
        ]), n_seg=14, subdiv=1),
        loft_tube_mesh(flesh_col, mat_coat, "DogTail", _st([
            ((0.0, 0.49, 0.735), tail_rad, tail_rad), ((0.0, 0.57, 0.630), tail_rad * 0.9, tail_rad * 0.9),
            ((0.0, 0.62, 0.480), tail_rad * 0.7, tail_rad * 0.7), ((0.0, 0.64, 0.340), 0.012, 0.012),
        ]), n_seg=10, subdiv=1),
    ]
    for sx in (-1, 1):
        flesh.append(tube_curve(flesh_col, mat_coat, [(sx * 0.032, -0.635, 0.955), (sx * 0.062, -0.635, 0.935), (sx * 0.056, -0.695, 0.895)], rad=0.017, res=3))
        flesh.append(loft_tube_mesh(flesh_col, mat_coat, f"CanineForeLimb_{sx}", _st([
            ((sx * 0.045, -0.220, 0.820), 0.095, 0.115), ((sx * 0.088, -0.270, 0.720), 0.088, 0.105),
            ((sx * 0.114, -0.225, 0.520), 0.060, 0.072), ((sx * 0.114, -0.220, 0.415), 0.048, 0.054),
            ((sx * 0.112, -0.218, 0.270), 0.036, 0.038), ((sx * 0.110, -0.216, 0.155), 0.031, 0.033),
            ((sx * 0.109, -0.242, 0.055), 0.028, 0.030), ((sx * 0.109, -0.258, 0.026), 0.034, 0.024),
        ]), n_seg=14, subdiv=1))
        flesh.append(loft_tube_mesh(flesh_col, mat_coat, f"CanineHindLimb_{sx}", _st([
            ((sx * 0.055, 0.340, 0.745), 0.108, 0.120), ((sx * 0.108, 0.320, 0.625), 0.086, 0.105),
            ((sx * 0.118, 0.285, 0.475), 0.062, 0.074), ((sx * 0.114, 0.385, 0.350), 0.046, 0.054),
            ((sx * 0.111, 0.472, 0.245), 0.034, 0.040), ((sx * 0.110, 0.440, 0.140), 0.028, 0.030),
            ((sx * 0.109, 0.408, 0.048), 0.028, 0.028), ((sx * 0.109, 0.402, 0.026), 0.034, 0.024),
        ]), n_seg=14, subdiv=1))

    body_fused = fuse_sculpt_mesh(dcol, mat_coat, "DogSculptedBody", flesh, voxel_size=0.009, smooth_iters=8, decimate_ratio=0.90)
    bpy.data.collections.remove(flesh_col)

    detail_col = make_col("_DogDetailTmp", dcol)
    details = [body_fused]
    for sx in (-1, 1):
        details.append(_build_erect_canine_ear(detail_col, mat_coat, sx))
        details.extend(_build_multi_toe_paw(detail_col, mat_coat, mat_nose, (sx * 0.109, -0.258), sx))
        details.extend(_build_multi_toe_paw(detail_col, mat_coat, mat_nose, (sx * 0.109,  0.402), sx))
        details.append(sphere(detail_col, M["eye_gloss"], 0.017, (sx * 0.056, -0.680, 0.906), segs=12))
        details.append(cone(detail_col, M["ivory"], 0.0045, 0.001, 0.018, (sx * 0.018, -0.785, 0.808), rot=(math.pi, 0, 0), segs=8))
        details.append(cone(detail_col, M["ivory"], 0.0040, 0.001, 0.015, (sx * 0.015, -0.775, 0.782), rot=(0, 0, 0), segs=8))
    # Flush triangular nose pad nestled cleanly into muzzle front!
    details.append(sphere(detail_col, mat_nose, 0.025, (0.0, -0.812, 0.835), scale=(1.08, 0.65, 0.82), segs=14))
    details.append(_build_lolling_tongue(detail_col, mat_tongue))

    bpy.ops.object.select_all(action="DESELECT")
    for o in details: o.select_set(True)
    bpy.context.view_layer.objects.active = body_fused
    bpy.ops.object.join()
    dog_mesh = body_fused; dog_mesh.name = f"{name}_Mesh"
    bpy.data.collections.remove(detail_col)

    rig = _clone_rigify_template(rig_template, f"{name}_Rigify", dcol) if rig_template else _create_wolf_rigify_template(dcol)
    rig.name = f"{name}_Rigify"; link(rig, dcol)
    dog_mesh.parent = rig
    _skin_mesh_to_rigify_def(dog_mesh, rig)
    rig.location = loc; rig.rotation_euler = rot; rig.scale = (scale, scale, scale)

    def _kr(bn, rx=0, ry=0, rz=0, loc_off=None, frame=1):
        pb = rig.pose.bones.get(bn)
        if not pb: return
        if loc_off is not None: pb.location = Vector(loc_off); pb.keyframe_insert(data_path="location", frame=frame)
        pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)

    for p_ik in ("front_thigh_parent.L", "front_thigh_parent.R", "thigh_parent.L", "thigh_parent.R"):
        pb_p = rig.pose.bones.get(p_ik)
        if pb_p and "IK_FK" in pb_p: pb_p["IK_FK"] = 1.0

    steps = max(2, (end_f - start_f) // 3)
    for si in range(steps + 1):
        f = int(round(start_f + (end_f - start_f) * (si / steps)))
        cyc = (si / steps) * 2.0 * math.pi
        if action == "trot_walk":
            st1, st2 = math.sin(cyc * 1.5), math.sin(cyc * 1.5 + math.pi)
            _kr("front_thigh_fk.L", rx=26.0 * st1, frame=f); _kr("front_shin_fk.L", rx=-44.0 * max(0.0, st1), frame=f)
            _kr("front_thigh_fk.R", rx=26.0 * st2, frame=f); _kr("front_shin_fk.R", rx=-44.0 * max(0.0, st2), frame=f)
            _kr("thigh_fk.L", rx=-22.0 * st2, frame=f); _kr("shin_fk.L", rx=32.0 * max(0.0, st2), frame=f)
            _kr("thigh_fk.R", rx=-22.0 * st1, frame=f); _kr("shin_fk.R", rx=32.0 * max(0.0, st1), frame=f)
            _kr("torso", rx=2.5 * math.sin(cyc * 3.0), loc_off=(0, 0.02 * math.cos(cyc * 3.0), 0), frame=f)
            _kr("head", rx=-6.0 + 5.0 * math.sin(cyc * 2.0), rz=6.0 * math.sin(cyc), frame=f)
            _kr("jaw_master", rx=10.0 + 5.0 * abs(math.sin(cyc * 2.0)), frame=f)
            _kr("tongue_master", rx=8.0 * math.sin(cyc * 2.0), frame=f)
            _kr("spine.003", ry=22.0 * math.sin(cyc * 2.0), rx=-10.0, frame=f)
        else:
            _kr("chest", rx=2.0 * math.sin(cyc), frame=f)
            _kr("head", rx=-4.0 + 5.0 * math.sin(cyc), ry=16.0 * math.sin(cyc), rz=8.0 * math.cos(cyc), frame=f)
            _kr("jaw_master", rx=8.0 + 7.0 * abs(math.sin(cyc * 2.5)), frame=f)
            _kr("tongue_master", rx=7.0 * math.sin(cyc * 2.5), frame=f)
            _kr("spine.003", ry=26.0 * math.sin(cyc * 3.0), rx=-12.0, frame=f)
    return {"collection": dcol, "armature": rig, "mesh": dog_mesh}


# ==============================================================================
# BIG CATS ON RIGIFY CAT METARIG (Tiger, Lion w/ Shaggy Mane, Leopard)
# ==============================================================================
def _create_cat_rigify_template(col):
    _enable_rigify()
    bpy.ops.object.armature_cat_metarig_add()
    m = bpy.context.active_object; link(m, col)
    bpy.ops.object.select_all(action="DESELECT"); m.select_set(True); bpy.context.view_layer.objects.active = m
    bpy.ops.pose.rigify_generate()
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o != m)
    bpy.data.objects.remove(m, do_unlink=True)
    return rig


def build_rigged_big_cat(col, name="Tiger_Bengal_Rigify", species="tiger", loc=(0, 0, 0),
                         rot=(0, 0, 0), scale=2.7, start_f=1, end_f=64, M=None, rig_template=None):
    """Build photorealistic rigged Big Cat (Tiger / Lion with Mane / Leopard) matched to Blender's Rigify Cat metarig."""
    if M is None: M = get_mats()
    ccol = make_col(name, col)
    mat = M["fur_tiger"] if species == "tiger" else (M["fur_lion"] if species == "lion" else M["fur_leopard"])
    mat_nose = make_noise_mat("V_CatNose", (0.28, 0.12, 0.10), (0.14, 0.06, 0.05), rough=0.32, scale=25.0)
    def _st(pts):
        return [{"pos": p[0], "rx": p[1], "ry": p[2], "asym_top": p[3] if len(p) > 3 else 1.0, "asym_bot": p[4] if len(p) > 4 else 1.0} for p in pts]

    # Built strictly at Cat Metarig scale (length ~0.55m, height ~0.28m -> scaled cleanly by Rigify object scale=2.7x!)
    fc = make_col("_CatFleshTmp", ccol)
    flesh = [
        loft_tube_mesh(fc, mat, "CatBody", _st([
            ((0, -0.275, 0.232), 0.024, 0.020), ((0, -0.245, 0.250), 0.036, 0.032),
            ((0, -0.205, 0.268), 0.046, 0.042), ((0, -0.165, 0.250), 0.048, 0.052),
            ((0, -0.095, 0.235), 0.056, 0.066, 1.08, 1.18), ((0, 0.005, 0.228), 0.058, 0.062),
            ((0,  0.090, 0.235), 0.048, 0.050, 1.02, 0.86), ((0, 0.145, 0.238), 0.048, 0.052),
            ((0,  0.185, 0.228), 0.022, 0.022),
        ]), n_seg=18, subdiv=1),
        loft_tube_mesh(fc, mat, "CatJaw", _st([
            ((0, -0.205, 0.230), 0.028, 0.018), ((0, -0.245, 0.208), 0.020, 0.014), ((0, -0.268, 0.200), 0.016, 0.012),
        ]), n_seg=10, subdiv=1),
        loft_tube_mesh(fc, mat, "CatTail", _st([
            ((0, 0.175, 0.238), 0.014, 0.014), ((0, 0.265, 0.225), 0.013, 0.013),
            ((0, 0.375, 0.226), 0.012, 0.012), ((0, 0.495, 0.242), 0.011, 0.011),
        ]), n_seg=10, subdiv=1),
    ]
    for sx in (-1, 1):
        flesh.append(loft_tube_mesh(fc, mat, f"CatForeLimb_{sx}", _st([
            ((sx * 0.018, -0.098, 0.252), 0.032, 0.038), ((sx * 0.032, -0.125, 0.205), 0.028, 0.034),
            ((sx * 0.032, -0.102, 0.125), 0.021, 0.023), ((sx * 0.031, -0.114, 0.042), 0.016, 0.016),
            ((sx * 0.031, -0.126, 0.010), 0.018, 0.012),
        ]), n_seg=12, subdiv=1))
        flesh.append(loft_tube_mesh(fc, mat, f"CatHindLimb_{sx}", _st([
            ((sx * 0.020, 0.115, 0.240), 0.035, 0.040), ((sx * 0.032, 0.108, 0.172), 0.028, 0.034),
            ((sx * 0.030, 0.165, 0.108), 0.018, 0.020), ((sx * 0.030, 0.153, 0.025), 0.015, 0.015),
            ((sx * 0.030, 0.140, 0.010), 0.018, 0.012),
        ]), n_seg=12, subdiv=1))

    body_f = fuse_sculpt_mesh(ccol, mat, "CatBodyFused", flesh, voxel_size=0.0045, smooth_iters=6, decimate_ratio=0.90)
    bpy.data.collections.remove(fc)

    dc = make_col("_CatDetailTmp", ccol)
    details = [body_f, sphere(dc, mat_nose, 0.011, (0, -0.276, 0.236), scale=(1.1, 0.7, 0.8), segs=10)]
    for sx in (-1, 1):
        details.append(sphere(dc, mat, 0.018, (sx * 0.036, -0.215, 0.292), scale=(0.8, 0.5, 0.9), segs=10))  # Round feline ear
        details.append(sphere(dc, M["eye_amber"], 0.0085, (sx * 0.024, -0.242, 0.264), segs=10))
        details.append(cone(dc, M["ivory"], 0.0028, 0.0006, 0.011, (sx * 0.011, -0.262, 0.218), rot=(math.pi, 0, 0), segs=6))
        details.extend(_build_multi_toe_paw(dc, mat, M["hoof_black"], (sx * 0.031, -0.128), sx, paw_scale=0.45))
        details.extend(_build_multi_toe_paw(dc, mat, M["hoof_black"], (sx * 0.030,  0.142), sx, paw_scale=0.45))

    if species == "lion":
        for my, mr, cnt in [(-0.185, 0.056, 12), (-0.145, 0.068, 14), (-0.105, 0.064, 12)]:
            for ai in range(cnt):
                ang = ai * 2 * math.pi / cnt
                details.append(sphere(dc, M["fur_mane"], 0.034, (math.cos(ang) * mr, my, 0.248 + math.sin(ang) * mr), scale=(1.0, 1.3, 1.15), segs=8, displace=0.012))

    bpy.ops.object.select_all(action="DESELECT")
    for o in details: o.select_set(True)
    bpy.context.view_layer.objects.active = body_f
    bpy.ops.object.join()
    cat_mesh = body_f; cat_mesh.name = f"{name}_Mesh"
    bpy.data.collections.remove(dc)

    rig = _clone_rigify_template(rig_template, f"{name}_Rigify", ccol) if rig_template else _create_cat_rigify_template(ccol)
    rig.name = f"{name}_Rigify"; link(rig, ccol)
    cat_mesh.parent = rig
    _skin_mesh_to_rigify_def(cat_mesh, rig, scale_fac=0.35, z_chin_cut=None, y_nose_cut=0.0)
    rig.location = loc; rig.rotation_euler = rot; rig.scale = (scale, scale, scale)

    def _kc(bn, rx=0, ry=0, rz=0, frame=1):
        pb = rig.pose.bones.get(bn)
        if not pb: return
        pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)

    for p_ik in ("front_thigh_parent.L", "front_thigh_parent.R", "thigh_parent.L", "thigh_parent.R"):
        pb_p = rig.pose.bones.get(p_ik)
        if pb_p and "IK_FK" in pb_p: pb_p["IK_FK"] = 1.0

    steps = max(2, (end_f - start_f) // 3)
    for si in range(steps + 1):
        f = int(round(start_f + (end_f - start_f) * (si / steps)))
        cyc = (si / steps) * 2.0 * math.pi
        st1, st2 = math.sin(cyc), math.sin(cyc + math.pi)
        _kc("front_thigh_fk.L", rx=24 * st1, frame=f); _kc("front_shin_fk.L", rx=-35 * max(0, st1), frame=f)
        _kc("front_thigh_fk.R", rx=24 * st2, frame=f); _kc("front_shin_fk.R", rx=-35 * max(0, st2), frame=f)
        _kc("thigh_fk.L", rx=-20 * st2, frame=f); _kc("shin_fk.L", rx=28 * max(0, st2), frame=f)
        _kc("thigh_fk.R", rx=-20 * st1, frame=f); _kc("shin_fk.R", rx=28 * max(0, st1), frame=f)
        _kc("head", rx=-6.0, ry=10 * math.sin(cyc), frame=f)
        _kc("jaw_master", rx=14.0 if species == "lion" else 6.0, frame=f)
        _kc("tail.001", rx=-32.0, ry=18 * math.sin(cyc), frame=f)
        _kc("tail.002", rx=14.0, ry=14 * math.sin(cyc), frame=f)
    return {"collection": ccol, "armature": rig, "mesh": cat_mesh}


# ==============================================================================
# MARWARI WARHORSE ON OFFICIAL RIGIFY HORSE METARIG
# ==============================================================================
def build_rigged_horse_rigify(col, name="Horse_Marwari_Rigify", loc=(0, 0, 0), rot=(0, 0, 0),
                              scale=0.85, start_f=1, end_f=64, M=None):
    """Build sculpted Marwari Warhorse bound directly onto Blender's official Rigify Horse rig!"""
    _enable_rigify()
    if M is None: M = get_mats()
    hcol = make_col(name, col)
    def _st(pts):
        return [{"pos": p[0], "rx": p[1], "ry": p[2], "asym_top": p[3] if len(p) > 3 else 1.0, "asym_bot": p[4] if len(p) > 4 else 1.0} for p in pts]

    # Built directly onto Horse Metarig coords (-Y facing, height ~1.78m, chest ~1.30m)
    fc = make_col("_HorseFleshTmp", hcol)
    flesh = [
        loft_tube_mesh(fc, M["fur_horse"], "HorseBody", _st([
            ((0, -1.64, 1.70), 0.068, 0.062), ((0, -1.46, 1.74), 0.075, 0.080),
            ((0, -1.28, 1.78), 0.115, 0.125), ((0, -1.04, 1.68), 0.125, 0.175, 1.2, 1.05),
            ((0, -0.76, 1.38), 0.195, 0.245, 1.15, 1.20), ((0, -0.36, 1.28), 0.255, 0.315, 1.1, 1.22),
            ((0,  0.03, 1.28), 0.275, 0.320, 1.02, 1.16), ((0,  0.40, 1.36), 0.245, 0.285),
            ((0,  0.80, 1.38), 0.245, 0.265), ((0,  0.96, 1.34), 0.095, 0.105),
        ]), n_seg=18, subdiv=1),
        loft_tube_mesh(fc, M["fur_horse"], "HorseJaw", _st([
            ((0, -1.30, 1.72), 0.085, 0.072), ((0, -1.46, 1.66), 0.062, 0.056), ((0, -1.62, 1.64), 0.048, 0.042),
        ]), n_seg=10, subdiv=1),
    ]
    for sx in (-1, 1):
        flesh.append(loft_tube_mesh(fc, M["fur_horse"], f"HFore_{sx}", _st([
            ((sx * 0.09, -0.50, 1.48), 0.125, 0.145), ((sx * 0.16, -0.68, 1.15), 0.105, 0.115),
            ((sx * 0.16, -0.53, 0.84), 0.078, 0.085), ((sx * 0.16, -0.54, 0.48), 0.056, 0.058),
            ((sx * 0.16, -0.52, 0.22), 0.046, 0.046), ((sx * 0.16, -0.57, 0.04), 0.052, 0.052),
        ]), n_seg=12, subdiv=1))
        flesh.append(loft_tube_mesh(fc, M["fur_horse"], f"HHind_{sx}", _st([
            ((sx * 0.10, 0.62, 1.38), 0.145, 0.155), ((sx * 0.19, 0.56, 1.03), 0.110, 0.125),
            ((sx * 0.19, 0.76, 0.60), 0.068, 0.076), ((sx * 0.19, 0.69, 0.20), 0.050, 0.052),
            ((sx * 0.19, 0.63, 0.04), 0.052, 0.052),
        ]), n_seg=12, subdiv=1))

    body_h = fuse_sculpt_mesh(hcol, M["fur_horse"], "HorseFused", flesh, voxel_size=0.015, smooth_iters=6, decimate_ratio=0.92)
    bpy.data.collections.remove(fc)

    dc = make_col("_HorseDetTmp", hcol)
    details = [body_h, loft_tube_mesh(dc, M["fur_mane"], "HTail", _st([
        ((0, 0.90, 1.44), 0.045, 0.045), ((0, 1.18, 1.24), 0.08, 0.085), ((0, 1.48, 0.78), 0.07, 0.07), ((0, 1.65, 0.42), 0.025, 0.025),
    ]), n_seg=10, subdiv=1)]
    for sx in (-1, 1):
        details.append(loft_tube_mesh(dc, M["fur_horse"], f"MarwariEar_{sx}", _st([
            ((sx * 0.085, -1.22, 1.84), 0.022, 0.025), ((sx * 0.105, -1.21, 1.96), 0.016, 0.020), ((sx * 0.055, -1.22, 2.04), 0.008, 0.010),
        ]), n_seg=8, subdiv=0))
        details.append(sphere(dc, M["eye_gloss"], 0.022, (sx * 0.095, -1.36, 1.77), segs=10))
        details.append(cone(dc, M["hoof_black"], 0.052, 0.042, 0.07, (sx * 0.16, -0.57, 0.035), segs=12))
        details.append(cone(dc, M["hoof_black"], 0.052, 0.042, 0.07, (sx * 0.19, 0.63, 0.035), segs=12))

    bpy.ops.object.select_all(action="DESELECT")
    for o in details: o.select_set(True)
    bpy.context.view_layer.objects.active = body_h
    bpy.ops.object.join()
    h_mesh = body_h; h_mesh.name = f"{name}_Mesh"
    bpy.data.collections.remove(dc)

    bpy.ops.object.armature_horse_metarig_add()
    hm = bpy.context.active_object; link(hm, hcol)
    bpy.ops.object.select_all(action="DESELECT"); hm.select_set(True); bpy.context.view_layer.objects.active = hm
    bpy.ops.pose.rigify_generate()
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o != hm and "Horse" not in o.name) if False else next(o for o in bpy.data.objects if o.type == "ARMATURE" and o != hm and o.name == "rig")
    bpy.data.objects.remove(hm, do_unlink=True)
    rig.name = f"{name}_Rigify"; link(rig, hcol)
    h_mesh.parent = rig
    _skin_mesh_to_rigify_def(h_mesh, rig, scale_fac=1.8, z_chin_cut=None, y_nose_cut=0.0)
    rig.location = loc; rig.rotation_euler = rot; rig.scale = (scale, scale, scale)

    for p_ik in ("front_thigh_parent.L", "front_thigh_parent.R", "thigh_parent.L", "thigh_parent.R"):
        pb_p = rig.pose.bones.get(p_ik)
        if pb_p and "IK_FK" in pb_p: pb_p["IK_FK"] = 1.0
    steps = max(2, (end_f - start_f) // 3)
    for si in range(steps + 1):
        f = int(round(start_f + (end_f - start_f) * (si / steps)))
        cyc = (si / steps) * 2.0 * math.pi
        for bn, rx_v in [("front_thigh_fk.L", 28 * math.sin(cyc)), ("front_shin_fk.L", -38 * max(0, math.sin(cyc))),
                         ("front_thigh_fk.R", 28 * math.sin(cyc + 0.6)), ("thigh_fk.L", -26 * math.sin(cyc + 2.6)),
                         ("thigh_fk.R", -26 * math.sin(cyc + 3.2)), ("neck", -8 * math.sin(cyc)), ("tail.001", 18 * math.sin(cyc))]:
            pb = rig.pose.bones.get(bn)
            if pb:
                pb.rotation_mode = "XYZ"; pb.rotation_euler = (math.radians(rx_v), 0, 0)
                pb.keyframe_insert(data_path="rotation_euler", frame=f)
    return {"collection": hcol, "armature": rig, "mesh": h_mesh}


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack16_PhotorealRiggedCreatures")
    entries, preview_cols = [], []

    # Cache 1 Rigify Wolf + 1 Rigify Cat template rig in hidden staging so generating 7 rigs finishes in ~75s!
    tmpl_col = make_col("_RigTemplates")
    wolf_tmpl = _create_wolf_rigify_template(tmpl_col)
    wolf_tmpl.name = "Template_Wolf_Rigify"
    cat_tmpl = _create_cat_rigify_template(tmpl_col)
    cat_tmpl.name = "Template_Cat_Rigify"

    dog_dob = build_rigged_photoreal_dog(root, "Dog_Doberman_Rigify", style="doberman", action="alert_pant", M=M, rig_template=wolf_tmpl)
    preview_cols.append(dog_dob["collection"])
    entries.append({"id": "Dog_Doberman_Rigify", "pack": "16_photoreal_rigged_creatures.blend", "category": "rigged_creatures", "keywords": ["dog", "kutta", "doberman", "rigify", "canine", "guard dog", "pet", "animal"]})

    dog_stu = build_rigged_photoreal_dog(root, "Dog_Studio_Rigify", style="studio_clay", action="trot_walk", M=M, rig_template=wolf_tmpl)
    preview_cols.append(dog_stu["collection"])
    entries.append({"id": "Dog_Studio_Rigify", "pack": "16_photoreal_rigged_creatures.blend", "category": "rigged_creatures", "keywords": ["dog", "kutta", "anatomical", "sculpt", "rigify", "hound", "creature"]})

    dog_sh = build_rigged_photoreal_dog(root, "Dog_Shepherd_Rigify", style="shepherd", action="trot_walk", M=M, rig_template=wolf_tmpl)
    preview_cols.append(dog_sh["collection"])
    entries.append({"id": "Dog_Shepherd_Rigify", "pack": "16_photoreal_rigged_creatures.blend", "category": "rigged_creatures", "keywords": ["dog", "kutta", "german shepherd", "police dog", "rigify", "animal"]})

    wolf = build_rigged_photoreal_dog(root, "Wolf_Timber_Rigify", style="wolf", action="alert_pant", M=M, rig_template=wolf_tmpl)
    preview_cols.append(wolf["collection"])
    entries.append({"id": "Wolf_Timber_Rigify", "pack": "16_photoreal_rigged_creatures.blend", "category": "rigged_creatures", "keywords": ["wolf", "bhediya", "pack", "wildlife", "rigify", "forest"]})

    tiger = build_rigged_big_cat(root, "Tiger_Bengal_Rigify", species="tiger", scale=2.7, M=M, rig_template=cat_tmpl)
    preview_cols.append(tiger["collection"])
    entries.append({"id": "Tiger_Bengal_Rigify", "pack": "16_photoreal_rigged_creatures.blend", "category": "rigged_creatures", "keywords": ["tiger", "sher", "bagh", "bengal", "feline", "rigify", "wildlife"]})

    lion = build_rigged_big_cat(root, "Lion_Gir_Rigify", species="lion", scale=2.7, M=M, rig_template=cat_tmpl)
    preview_cols.append(lion["collection"])
    entries.append({"id": "Lion_Gir_Rigify", "pack": "16_photoreal_rigged_creatures.blend", "category": "rigged_creatures", "keywords": ["lion", "babbar sher", "mane", "gir", "king", "rigify", "wildlife"]})

    leopard = build_rigged_big_cat(root, "Leopard_Panther_Rigify", species="leopard", scale=2.3, M=M, rig_template=cat_tmpl)
    preview_cols.append(leopard["collection"])
    entries.append({"id": "Leopard_Panther_Rigify", "pack": "16_photoreal_rigged_creatures.blend", "category": "rigged_creatures", "keywords": ["leopard", "tendua", "panther", "spotted", "rigify", "wildlife"]})

    # Clean template helper rigs before generating fresh Horse Rigify (`name == 'rig'`)
    for o in list(tmpl_col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(tmpl_col)

    horse = build_rigged_horse_rigify(root, "Horse_Marwari_Rigify", scale=0.85, M=M)
    preview_cols.append(horse["collection"])
    entries.append({"id": "Horse_Marwari_Rigify", "pack": "16_photoreal_rigged_creatures.blend", "category": "rigged_creatures", "keywords": ["horse", "ghoda", "chetak", "stallion", "cavalry", "rigify", "animal"]})

    # Pose all creatures at frame 12 for dynamic studio showcase preview sheet!
    s.frame_set(12)
    render_pack_preview_grid("16_rigged_creatures", preview_cols, os.path.join(PREV_DIR, "preview_16_rigged_creatures.jpg"), cols_n=4, max_items=8)
    save_catalog_entries("16_photoreal_rigged_creatures", entries)
    out_b = os.path.join(PACKS_DIR, "16_photoreal_rigged_creatures.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 16 SAVED: {out_b} ({len(entries)} Rigify photorealistic creatures)")


if __name__ == "__main__":
    build_pack()
