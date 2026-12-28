"""Pack 05 (Ecorche Anatomical Sculpt Upgrade): 25 High-Detail Continuous-Spine Land Mammals with Scapula, Ribs, Pelvis, Eye Sockets, Cloven Hooves & 3D Fur Shaders."""
import math
import os
import bpy
from mathutils import Vector
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset,
    box, cyl, cone, sphere, tube_curve, loft_tube_mesh, fuse_sculpt_mesh,
    render_pack_preview_grid, save_catalog_entries
)


def _limb_chain(col, mat, pts_radii, n_seg=10):
    rings = [{"pos": p, "rx": r * 0.90, "ry": r * 1.10} for p, r in pts_radii]
    return loft_tube_mesh(col, mat, "AnatLimb", rings, n_seg=n_seg, subdiv=1)


def _eyes(col, iris_mat, pupil_mat, sclera_mat, lx, ly, lz, er=0.022):
    parts = []
    for sgn in (-1, 1):
        parts.append(sphere(col, sclera_mat, er * 1.06, (sgn * lx * 0.98, ly, lz), scale=(0.78, 1.10, 0.92), segs=10))
        parts.append(sphere(col, iris_mat, er * 0.96, (sgn * lx * 1.02, ly + er * 0.14, lz), scale=(0.82, 0.98, 0.90), segs=10))
        parts.append(sphere(col, pupil_mat, er * 0.68, (sgn * lx * 1.06, ly + er * 0.28, lz), segs=10))
    return parts


def _tapered_horn(col, mat, pts_r):
    rings = [{"pos": p, "rx": r, "ry": r} for p, r in pts_r]
    return loft_tube_mesh(col, mat, "Horn", rings, n_seg=10, subdiv=1)


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack05_Animals")
    entries, created = [], []

    def finalize(c, name, flesh, hard, mat, voxel=0.015, smooth=3, scale=1.0, dec=0.72, kws=None):
        skin = fuse_sculpt_mesh(c, mat, f"{name}_Skin", flesh, voxel_size=voxel, smooth_iters=smooth, decimate_ratio=dec)
        all_parts = [skin] + [p for p in hard if p is not None]
        ob = join_asset(root, name, all_parts)
        if scale != 1.0:
            ob.scale = (scale, scale, scale)
        ob.rotation_euler = (0, 0, math.pi)
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        bpy.data.collections.remove(c)
        created.append(ob)
        entries.append({"id": name, "pack": "05_animals_livestock.blend", "category": "animals", "keywords": kws or []})

    # ================= 1-10. ECORCHE UNGULATES (Cow, Buffalo, Bull, Goat, Sheep, Horse, Zebra, Donkey, Giraffe, Pig) =================
    def build_ungulate(name, mat, scale=1.0, voxel=0.015, has_hump=True, horn_style="lyre", heavy=False,
                       udder=True, beard=False, wool=False, long_neck=0.0, long_ears=False, mane=False, kws=None):
        c = make_col(name, root)
        w = 1.16 if heavy else 1.0
        nz = 0.80 + long_neck * 1.15
        ny = 1.38 + long_neck * 0.22
        hump = 1.48 if has_hump else 1.14
        dewlap = 1.45 if has_hump else 1.10

        # ONE continuous anatomical spine loft: Muzzle -> Nasal -> Brow -> Cranium -> Neck -> Withers -> Chest -> Ribcage -> Lumbar -> Pelvis -> Rump
        spine = [
            {"pos": (0, ny, nz), "rx": 0.072 * w, "ry": 0.062},
            {"pos": (0, ny - 0.10, nz + 0.08 + long_neck * 0.02), "rx": 0.074 * w, "ry": 0.070},
            {"pos": (0, ny - 0.22, nz + 0.18 + long_neck * 0.04), "rx": 0.095 * w, "ry": 0.090},
            {"pos": (0, ny - 0.32, nz + 0.28 + long_neck * 0.06), "rx": 0.130 * w, "ry": 0.120},
            {"pos": (0, ny - 0.42, nz + 0.32 + long_neck * 0.06), "rx": 0.122 * w, "ry": 0.122},
            {"pos": (0, ny * 0.62, 1.07 + long_neck * 0.55), "rx": 0.130 * w, "ry": 0.170, "asym_bot": dewlap},
            {"pos": (0, 0.66, 1.05 + long_neck * 0.20), "rx": 0.160 * w, "ry": 0.215, "asym_bot": dewlap},
            {"pos": (0, 0.44, 1.05), "rx": 0.225 * w, "ry": 0.275, "asym_top": hump, "asym_bot": dewlap},
            {"pos": (0, 0.20, 1.02), "rx": 0.265 * w, "ry": 0.340, "asym_top": 1.14, "asym_bot": 1.24},
            {"pos": (0, -0.16, 1.01), "rx": 0.285 * w, "ry": 0.345, "asym_bot": 1.14},
            {"pos": (0, -0.48, 1.01), "rx": 0.245 * w, "ry": 0.295, "asym_bot": 0.86},
            {"pos": (0, -0.74, 1.00), "rx": 0.235 * w, "ry": 0.255, "asym_top": 1.06},
            {"pos": (0, -0.94, 0.90), "rx": 0.115 * w, "ry": 0.135},
        ]
        flesh = [
            loft_tube_mesh(c, mat, "Spine", spine, n_seg=18, subdiv=1),
            # Jaw mandible + chin
            tube_curve(c, mat, [(0, ny - 0.38, nz + 0.20), (0, ny - 0.22, nz + 0.10), (0, ny - 0.05, nz - 0.01)], rad=0.052 * w, res=4),
        ]
        if has_hump or heavy:
            # Hanging throat-to-chest brisket dewlap folds
            flesh.append(loft_tube_mesh(c, mat, "Dewlap", [
                {"pos": (0, ny - 0.24, nz + 0.10), "rx": 0.025, "ry": 0.055},
                {"pos": (0, 0.92, 0.84), "rx": 0.032, "ry": 0.092},
                {"pos": (0, 0.66, 0.78), "rx": 0.044, "ry": 0.105},
                {"pos": (0, 0.42, 0.72), "rx": 0.088, "ry": 0.105},
                {"pos": (0, 0.18, 0.74), "rx": 0.078, "ry": 0.085},
            ], n_seg=10, subdiv=1))
        if wool:
            for wx in (-0.18, 0.0, 0.18):
                for wy in (-0.52, -0.14, 0.26):
                    flesh.append(sphere(c, mat, 0.23, (wx, wy, 1.04), segs=10, displace=0.05))

        for sgn in (-1, 1):
            # Cheekbone + orbital brow arch + nostril wings
            flesh.append(tube_curve(c, mat, [(sgn * 0.10 * w, ny - 0.32, nz + 0.33), (sgn * 0.125 * w, ny - 0.27, nz + 0.26), (sgn * 0.085 * w, ny - 0.17, nz + 0.16)], rad=0.022))
            flesh.append(sphere(col=c, mat=mat, r=0.030 * w, loc=(sgn * 0.045 * w, ny - 0.01, nz + 0.01), scale=(0.85, 1.2, 0.9), segs=10))
            # Thin cupped ear pinna angled naturally
            ear_l = 0.24 if long_ears else 0.16
            flesh.append(loft_tube_mesh(c, mat, "Ear", [
                {"pos": (sgn * 0.11 * w, ny - 0.40, nz + 0.28), "rx": 0.022, "ry": 0.028},
                {"pos": (sgn * (0.11 * w + ear_l * 0.55), ny - 0.42, nz + 0.28 + (0.08 if long_ears else -0.02)), "rx": 0.015, "ry": 0.042},
                {"pos": (sgn * (0.11 * w + ear_l), ny - 0.43, nz + 0.26 + (0.16 if long_ears else -0.04)), "rx": 0.007, "ry": 0.022},
            ], n_seg=8, subdiv=1))
            # Prominent Scapula Shoulder Blade + Triceps
            flesh.append(loft_tube_mesh(c, mat, "Scapula", [
                {"pos": (sgn * 0.12 * w, 0.44, 1.15), "rx": 0.055 * w, "ry": 0.095},
                {"pos": (sgn * 0.18 * w, 0.38, 0.96), "rx": 0.080 * w, "ry": 0.125},
                {"pos": (sgn * 0.18 * w, 0.32, 0.78), "rx": 0.092 * w, "ry": 0.105},
            ], n_seg=10, subdiv=1))
            # Pelvic Ilium Hook Bone + Hamstring Thigh
            flesh.append(sphere(c, mat, 0.068 * w, (sgn * 0.20 * w, -0.64, 1.12), scale=(0.70, 1.35, 0.75), segs=10))
            flesh.append(sphere(c, mat, 0.130 * w, (sgn * 0.175 * w, -0.74, 0.90), scale=(0.72, 1.25, 1.32), segs=12))
            # 7 Subtle Sculpted Ribcage Arches conforming along barrel curve
            if not wool:
                for ri in range(7):
                    ry = 0.18 - ri * 0.082
                    rx_mid = (0.282 - abs(ri - 2) * 0.008) * w
                    flesh.append(tube_curve(c, mat, [
                        (sgn * 0.14 * w, ry + 0.03, 1.21),
                        (sgn * rx_mid, ry - 0.04, 1.02),
                        (sgn * (rx_mid * 0.72), ry - 0.11, 0.79),
                    ], rad=0.013, res=3))
            # Articulated Foreleg & Hindleg with Elbow, Carpus, Hock & Fetlock Knob
            lx = 0.155 * w
            flesh.append(_limb_chain(c, mat, [
                ((sgn * lx, 0.35, 0.86), 0.110 * w),
                ((sgn * lx, 0.28, 0.65), 0.072 * w),
                ((sgn * lx, 0.33, 0.44), 0.044 * w),
                ((sgn * lx, 0.32, 0.18), 0.028 * w),
                ((sgn * lx, 0.31, 0.11), 0.034 * w),
                ((sgn * lx, 0.35, 0.04), 0.028 * w),
            ]))
            flesh.append(_limb_chain(c, mat, [
                ((sgn * (lx + 0.01), -0.72, 0.90), 0.130 * w),
                ((sgn * (lx + 0.01), -0.61, 0.66), 0.086 * w),
                ((sgn * lx, -0.80, 0.45), 0.050 * w),
                ((sgn * lx, -0.74, 0.18), 0.028 * w),
                ((sgn * lx, -0.75, 0.11), 0.034 * w),
                ((sgn * lx, -0.70, 0.04), 0.028 * w),
            ]))

        if udder:
            flesh.append(sphere(c, mat, 0.095, (0, -0.50, 0.72), scale=(0.9, 1.1, 0.75), segs=10))
        flesh.append(tube_curve(c, mat, [(0, -0.92, 0.96), (0, -1.03, 0.74), (0.01, -1.04, 0.36)], rad=0.020, res=4))

        hard = _eyes(c, M["eye_amber"], M["eye_gloss"], M["white_paint"], 0.110 * w, ny - 0.29, nz + 0.245, er=0.023)
        for sgn in (-1, 1):
            hard.append(sphere(c, M["hoof_black"], 0.015, (sgn * 0.036 * w, ny + 0.01, nz + 0.005), segs=8))
            if horn_style == "lyre":
                hard.append(_tapered_horn(c, M["ivory"], [
                    ((sgn * 0.068 * w, ny - 0.40, nz + 0.36), 0.030),
                    ((sgn * 0.145 * w, ny - 0.38, nz + 0.43), 0.021),
                    ((sgn * 0.140 * w, ny - 0.31, nz + 0.51), 0.011),
                    ((sgn * 0.110 * w, ny - 0.27, nz + 0.57), 0.002),
                ]))
            elif horn_style == "swept":
                hard.append(_tapered_horn(c, M["hoof_black"], [
                    ((sgn * 0.10 * w, ny - 0.40, nz + 0.34), 0.044),
                    ((sgn * 0.30 * w, ny - 0.54, nz + 0.38), 0.032),
                    ((sgn * 0.32 * w, ny - 0.74, nz + 0.36), 0.016),
                    ((sgn * 0.22 * w, ny - 0.84, nz + 0.39), 0.003),
                ]))
            elif horn_style == "goat":
                hard.append(_tapered_horn(c, M["hoof_black"], [
                    ((sgn * 0.05, ny - 0.39, nz + 0.34), 0.022),
                    ((sgn * 0.11, ny - 0.54, nz + 0.45), 0.012),
                    ((sgn * 0.14, ny - 0.66, nz + 0.42), 0.002),
                ]))
            elif horn_style == "ossicone":
                hard.append(cyl(c, M["bark"], 0.022, 0.16, (sgn * 0.06, ny - 0.40, nz + 0.40), segs=8))
            lx = 0.155 * w
            for fy in (0.36, -0.69):
                for toe in (-0.015 * w, 0.015 * w):
                    hard.append(cone(c, M["hoof_black"], 0.022 * w, 0.013 * w, 0.052, (sgn * lx + toe, fy, 0.026), segs=8))
        if beard:
            hard.append(cone(c, mat, 0.040, 0.008, 0.16, (0, ny - 0.20, nz - 0.04), rot=(math.radians(20), 0, 0), segs=8))
        if mane:
            for mi in range(9):
                t = mi / 8.0
                hard.append(box(c, M["hoof_black"], (0.042, 0.14, 0.12), (0, ny - 0.45 - t * (ny - 0.88), nz + 0.32 - t * (nz + 0.32 - 1.15)), rot=(0.45, 0, 0), bevel=0.015))
        hard.append(loft_tube_mesh(c, M["hoof_black"], "TailTuft", [
            {"pos": (0.01, -1.04, 0.37), "rx": 0.015, "ry": 0.015},
            {"pos": (0.01, -1.04, 0.28), "rx": 0.036, "ry": 0.036},
            {"pos": (0.01, -1.04, 0.18), "rx": 0.011, "ry": 0.011},
            {"pos": (0.01, -1.04, 0.14), "rx": 0.002, "ry": 0.002},
        ], n_seg=10, subdiv=1))

        finalize(c, name, flesh, hard, mat, voxel=voxel, smooth=4, scale=scale, kws=kws)

    build_ungulate("Cow_Indian", M["fur_cow"], 1.0, 0.015, True, "lyre", False, True, False, False, 0.0, False, False, ["cow", "gaye", "gai", "cattle", "dairy", "milk", "zebu"])
    build_ungulate("Buffalo_Black", M["fur_buffalo"], 1.08, 0.017, False, "swept", True, True, False, False, 0.0, False, False, ["buffalo", "bhains", "dairy", "cattle", "animal"])
    build_ungulate("Bull_Ox_Plow", M["fur_horse"], 1.12, 0.017, True, "lyre", True, False, False, False, 0.0, False, False, ["bull", "ox", "bail", "nandi", "farm", "cattle"])
    build_ungulate("Goat_Village", M["plaster"], 0.56, 0.012, False, "goat", False, True, True, False, 0.06, False, False, ["goat", "bakri", "farm", "village", "animal"])
    build_ungulate("Sheep_Wool", M["white_paint"], 0.62, 0.014, False, "goat", False, False, False, True, 0.0, False, False, ["sheep", "bhed", "wool", "farm", "fluffy"])
    build_ungulate("Horse_Gallop", M["fur_horse"], 1.05, 0.016, False, "none", False, False, False, False, 0.36, False, True, ["horse", "ghoda", "stallion", "cavalry", "animal"])
    build_ungulate("Zebra_African", M["fur_zebra"], 0.96, 0.016, False, "none", False, False, False, False, 0.32, False, True, ["zebra", "safari", "africa", "stripes", "animal"])
    build_ungulate("Donkey_Village", M["concrete"], 0.72, 0.014, False, "none", False, False, False, False, 0.22, True, True, ["donkey", "gadha", "village", "mule", "animal"])
    build_ungulate("Giraffe_Savannah", M["fur_giraffe"], 1.15, 0.020, True, "ossicone", False, False, False, False, 1.35, False, True, ["giraffe", "africa", "safari", "tall", "wildlife"])
    build_ungulate("Pig_Farm", M["sandstone_pink"], 0.56, 0.013, False, "none", True, False, False, False, -0.05, True, False, ["pig", "suar", "farm", "animal"])

    # ================= 11. CAMEL DESERT =================
    c = make_col("Camel_Desert", root)
    flesh = [
        loft_tube_mesh(c, M["sandstone_buff"], "CamelSpine", [
            {"pos": (0, 1.38, 1.84), "rx": 0.075, "ry": 0.068}, {"pos": (0, 1.16, 1.92), "rx": 0.115, "ry": 0.125},
            {"pos": (0, 0.96, 1.50), "rx": 0.110, "ry": 0.155}, {"pos": (0, 0.78, 1.16), "rx": 0.145, "ry": 0.195},
            {"pos": (0, 0.44, 1.24), "rx": 0.245, "ry": 0.305}, {"pos": (0, -0.05, 1.38), "rx": 0.315, "ry": 0.480, "asym_top": 1.65},
            {"pos": (0, -0.58, 1.26), "rx": 0.245, "ry": 0.285}, {"pos": (0, -0.88, 1.16), "rx": 0.120, "ry": 0.140},
        ], n_seg=16, subdiv=1),
        _limb_chain(c, M["sandstone_buff"], [((-0.18, 0.38, 1.08), 0.12), ((-0.18, 0.33, 0.58), 0.06), ((-0.18, 0.37, 0.24), 0.045), ((-0.18, 0.38, 0.04), 0.065)]),
        _limb_chain(c, M["sandstone_buff"], [((0.18, 0.38, 1.08), 0.12), ((0.18, 0.33, 0.58), 0.06), ((0.18, 0.37, 0.24), 0.045), ((0.18, 0.38, 0.04), 0.065)]),
        _limb_chain(c, M["sandstone_buff"], [((-0.18, -0.64, 1.08), 0.14), ((-0.18, -0.55, 0.58), 0.065), ((-0.18, -0.72, 0.24), 0.045), ((-0.18, -0.64, 0.04), 0.065)]),
        _limb_chain(c, M["sandstone_buff"], [((0.18, -0.64, 1.08), 0.14), ((0.18, -0.55, 0.58), 0.065), ((0.18, -0.72, 0.24), 0.045), ((0.18, -0.64, 0.04), 0.065)]),
    ]
    hard = _eyes(c, M["eye_amber"], M["eye_gloss"], M["white_paint"], 0.105, 1.18, 1.93, 0.024)
    finalize(c, "Camel_Desert", flesh, hard, M["sandstone_buff"], voxel=0.020, smooth=4, kws=["camel", "oont", "desert", "rajasthan", "thar"])

    # ================= 12-19. ECORCHE FELINES, CANINES & BEAR (Continuous Spine + Scapula + Ribs + Thighs + Fangs!) =================
    def build_carnivore(name, mat, scale=1.0, voxel=0.015, has_mane=False, bushy_tail=False, tall_ears=False, bear=False, fangs=False, kws=None):
        c = make_col(name, root)
        bk = 1.40 if bear else 1.0
        spine = [
            {"pos": (0, 1.02, 0.72), "rx": 0.064 * bk, "ry": 0.054},   # Wide muzzle
            {"pos": (0, 0.88, 0.80), "rx": 0.100 * bk, "ry": 0.088},   # Nasal bridge
            {"pos": (0, 0.72, 0.88), "rx": 0.150 * bk, "ry": 0.135},   # Cheek/brow cranium
            {"pos": (0, 0.54, 0.82), "rx": 0.148 * bk, "ry": 0.155},   # Neck
            {"pos": (0, 0.26, 0.72), "rx": 0.195 * bk, "ry": 0.235 * bk, "asym_top": 1.24 if bear else 1.08},
            {"pos": (0, -0.16, 0.67), "rx": 0.205 * bk, "ry": 0.220 * bk},
            {"pos": (0, -0.52, 0.67), "rx": 0.160 * bk, "ry": 0.175 * bk, "asym_bot": 0.78},
            {"pos": (0, -0.78, 0.65), "rx": 0.155 * bk, "ry": 0.165 * bk},
            {"pos": (0, -0.90, 0.61), "rx": 0.065, "ry": 0.065},
        ]
        flesh = [
            loft_tube_mesh(c, mat, "CarnSpine", spine, n_seg=16, subdiv=1),
            tube_curve(c, mat, [(0, 0.72, 0.78), (0, 0.88, 0.73), (0, 1.00, 0.67)], rad=0.048 * bk),
        ]
        for sgn in (-1, 1):
            # Cheekbone + brow arch
            flesh.append(tube_curve(c, mat, [(sgn * 0.11 * bk, 0.72, 0.94), (sgn * 0.13 * bk, 0.78, 0.86), (sgn * 0.09 * bk, 0.88, 0.78)], rad=0.022 * bk))
            # Scapula shoulder + Thigh hamstring + 5 subtle rib arches
            flesh.append(sphere(c, mat, 0.115 * bk, (sgn * 0.13 * bk, 0.25, 0.66), scale=(0.75, 1.15, 1.3), segs=10))
            flesh.append(sphere(c, mat, 0.135 * bk, (sgn * 0.13 * bk, -0.62, 0.66), scale=(0.75, 1.2, 1.3), segs=10))
            if not bear and not has_mane:
                for ri in range(5):
                    ry = 0.08 - ri * 0.075
                    flesh.append(tube_curve(c, mat, [(sgn * 0.11, ry, 0.80), (sgn * 0.195, ry - 0.04, 0.66), (sgn * 0.14, ry - 0.09, 0.50)], rad=0.010, res=3))
            if tall_ears:
                flesh.append(cone(c, mat, 0.046, 0.008, 0.15, (sgn * 0.09, 0.66, 0.98), rot=(-0.15, sgn * 0.22, 0), segs=8))
            else:
                flesh.append(sphere(c, mat, 0.048, (sgn * 0.115 * bk, 0.66, 0.97), scale=(0.8, 0.45, 0.95), segs=10))
            # Articulated bent limbs + wrist/hock + splayed paw pad
            lx = 0.13 * bk
            flesh.append(_limb_chain(c, mat, [
                ((sgn * lx, 0.26, 0.60), 0.105 * bk),
                ((sgn * lx, 0.20, 0.36), 0.062 * bk),
                ((sgn * lx, 0.25, 0.15), 0.042 * bk),
                ((sgn * lx, 0.30, 0.03), 0.054 * bk),
            ]))
            flesh.append(_limb_chain(c, mat, [
                ((sgn * lx, -0.62, 0.62), 0.120 * bk),
                ((sgn * lx, -0.52, 0.36), 0.072 * bk),
                ((sgn * lx, -0.70, 0.16), 0.042 * bk),
                ((sgn * lx, -0.62, 0.03), 0.054 * bk),
            ]))
        if not bear:
            flesh.append(tube_curve(c, mat, [(0, -0.88, 0.64), (0, -1.16, 0.50), (0.04, -1.38, 0.65 if not bushy_tail else 0.42)], rad=0.065 if bushy_tail else 0.034))

        hard = _eyes(c, M["eye_amber"], M["eye_gloss"], M["white_paint"], 0.095 * bk, 0.80, 0.86, 0.022)
        hard.append(sphere(c, M["hoof_black"], 0.034, (0, 1.03, 0.72), segs=10))
        if fangs:
            for sgn in (-1, 1):
                hard.append(cone(c, M["ivory"], 0.011, 0.002, 0.048, (sgn * 0.032, 0.96, 0.69), rot=(math.pi, 0, 0), segs=6))
        if has_mane:
            for ri_m, (ym, rad_m, cnt) in enumerate([(0.66, 0.18, 12), (0.52, 0.22, 14), (0.38, 0.21, 12)]):
                for ai in range(cnt):
                    ang = ai * 2 * math.pi / cnt + ri_m * 0.25
                    hard.append(sphere(c, M["fur_mane"], 0.11, (math.cos(ang) * rad_m, ym, 0.78 + math.sin(ang) * rad_m), scale=(1.0, 1.35, 1.15), segs=10, displace=0.04))

        finalize(c, name, flesh, hard, mat, voxel=voxel, smooth=3, scale=scale, kws=kws)

    build_carnivore("Tiger_Royal", M["fur_tiger"], 1.15, 0.016, False, False, False, False, True, ["tiger", "sher", "bagh", "bengal", "wildlife", "forest"])
    build_carnivore("Lion_Mane", M["fur_lion"], 1.15, 0.016, True, False, False, False, True, ["lion", "sher", "babbar", "king", "gir", "gujarat"])
    build_carnivore("Leopard_Spotted", M["fur_leopard"], 0.94, 0.015, False, False, False, False, True, ["leopard", "tendua", "panther", "wildlife", "forest"])
    build_carnivore("Bear_Brown_Sloth", M["bark"], 1.18, 0.020, False, False, False, True, True, ["bear", "bhalu", "forest", "wildlife"])
    build_carnivore("Wolf_Pack", M["concrete"], 0.78, 0.014, False, True, True, False, False, ["wolf", "bhediya", "forest", "pack", "wildlife"])
    build_carnivore("Fox_Red", M["fur_fox"], 0.56, 0.013, False, True, True, False, False, ["fox", "lomdi", "jungle", "forest", "animal"])
    build_carnivore("Street_Dog", M["fur_dog"], 0.62, 0.013, False, False, True, False, False, ["dog", "kutta", "stray", "pet", "rabies", "street"])
    build_carnivore("House_Cat", M["wheat"], 0.38, 0.012, False, False, True, False, False, ["cat", "billi", "pet", "home", "animal"])

    # ================= 20-25. DEER, RABBIT, MONKEY, ELEPHANT, RHINO, HIPPO =================
    c = make_col("Deer_Spotted_Antlers", root)
    flesh = [
        loft_tube_mesh(c, M["fur_deer"], "DeerSpine", [
            {"pos": (0, 0.94, 1.06), "rx": 0.044, "ry": 0.038}, {"pos": (0, 0.74, 1.18), "rx": 0.078, "ry": 0.078},
            {"pos": (0, 0.56, 0.95), "rx": 0.090, "ry": 0.128}, {"pos": (0, 0.30, 0.86), "rx": 0.168, "ry": 0.210},
            {"pos": (0, -0.15, 0.85), "rx": 0.178, "ry": 0.195}, {"pos": (0, -0.58, 0.86), "rx": 0.150, "ry": 0.162},
        ], n_seg=14, subdiv=1),
        _limb_chain(c, M["fur_deer"], [((-0.11, 0.26, 0.76), 0.075), ((-0.11, 0.22, 0.44), 0.032), ((-0.11, 0.26, 0.20), 0.022), ((-0.11, 0.26, 0.03), 0.028)]),
        _limb_chain(c, M["fur_deer"], [((0.11, 0.26, 0.76), 0.075), ((0.11, 0.22, 0.44), 0.032), ((0.11, 0.26, 0.20), 0.022), ((0.11, 0.26, 0.03), 0.028)]),
        _limb_chain(c, M["fur_deer"], [((-0.11, -0.48, 0.78), 0.092), ((-0.11, -0.42, 0.44), 0.034), ((-0.11, -0.55, 0.20), 0.022), ((-0.11, -0.48, 0.03), 0.028)]),
        _limb_chain(c, M["fur_deer"], [((0.11, -0.48, 0.78), 0.092), ((0.11, -0.42, 0.44), 0.034), ((0.11, -0.55, 0.20), 0.022), ((0.11, -0.48, 0.03), 0.028)]),
        cone(c, M["fur_deer"], 0.032, 0.008, 0.14, (-0.09, 0.64, 1.24), rot=(0, -0.8, 0), segs=8),
        cone(c, M["fur_deer"], 0.032, 0.008, 0.14, (0.09, 0.64, 1.24), rot=(0, 0.8, 0), segs=8),
    ]
    hard = _eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.074, 0.78, 1.18, 0.018)
    for sgn in (-1, 1):
        hard.append(_tapered_horn(c, M["ivory"], [((sgn * 0.04, 0.68, 1.25), 0.016), ((sgn * 0.16, 0.60, 1.45), 0.012), ((sgn * 0.22, 0.52, 1.65), 0.003)]))
        hard.append(_tapered_horn(c, M["ivory"], [((sgn * 0.12, 0.64, 1.40), 0.011), ((sgn * 0.10, 0.78, 1.52), 0.002)]))
    finalize(c, "Deer_Spotted_Antlers", flesh, hard, M["fur_deer"], voxel=0.015, smooth=3, kws=["deer", "hiran", "stag", "antlers", "forest", "wildlife"])

    c = make_col("Rabbit_White", root)
    flesh = [
        loft_tube_mesh(c, M["white_paint"], "RabBody", [
            {"pos": (0, 0.22, 0.22), "rx": 0.055, "ry": 0.05}, {"pos": (0, 0.14, 0.24), "rx": 0.075, "ry": 0.07},
            {"pos": (0, -0.02, 0.20), "rx": 0.11, "ry": 0.12}, {"pos": (0, -0.18, 0.16), "rx": 0.085, "ry": 0.095},
        ], n_seg=12, subdiv=1),
        cone(c, M["white_paint"], 0.026, 0.008, 0.18, (-0.04, 0.12, 0.36), rot=(-0.3, -0.15, 0), segs=8),
        cone(c, M["white_paint"], 0.026, 0.008, 0.18, (0.04, 0.12, 0.36), rot=(-0.3, 0.15, 0), segs=8),
        sphere(c, M["white_paint"], 0.055, (-0.08, -0.16, 0.09), scale=(0.8, 1.3, 0.8), segs=8),
        sphere(c, M["white_paint"], 0.055, (0.08, -0.16, 0.09), scale=(0.8, 1.3, 0.8), segs=8),
        sphere(c, M["white_paint"], 0.045, (0, -0.26, 0.16), segs=8),
    ]
    hard = _eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.062, 0.18, 0.26, 0.014)
    finalize(c, "Rabbit_White", flesh, hard, M["white_paint"], voxel=0.012, smooth=3, kws=["rabbit", "khargosh", "bunny", "forest", "cute"])

    c = make_col("Monkey_Langur", root)
    flesh = [
        loft_tube_mesh(c, M["concrete"], "MonkeySpine", [
            {"pos": (0, 0.36, 0.48), "rx": 0.08, "ry": 0.07}, {"pos": (0, 0.24, 0.50), "rx": 0.11, "ry": 0.11},
            {"pos": (0, 0.10, 0.42), "rx": 0.11, "ry": 0.12}, {"pos": (0, -0.14, 0.36), "rx": 0.12, "ry": 0.13},
            {"pos": (0, -0.36, 0.34), "rx": 0.11, "ry": 0.12},
        ], n_seg=12, subdiv=1),
        _limb_chain(c, M["concrete"], [((-0.11, 0.08, 0.36), 0.055), ((-0.12, 0.10, 0.18), 0.036), ((-0.12, 0.14, 0.03), 0.030)]),
        _limb_chain(c, M["concrete"], [((0.11, 0.08, 0.36), 0.055), ((0.12, 0.10, 0.18), 0.036), ((0.12, 0.14, 0.03), 0.030)]),
        _limb_chain(c, M["concrete"], [((-0.11, -0.32, 0.34), 0.062), ((-0.12, -0.26, 0.18), 0.038), ((-0.12, -0.32, 0.03), 0.030)]),
        _limb_chain(c, M["concrete"], [((0.11, -0.32, 0.34), 0.062), ((0.12, -0.26, 0.18), 0.038), ((0.12, -0.32, 0.03), 0.030)]),
        sphere(c, M["concrete"], 0.036, (-0.12, 0.22, 0.50), scale=(0.4, 0.7, 1.0), segs=8),
        sphere(c, M["concrete"], 0.036, (0.12, 0.22, 0.50), scale=(0.4, 0.7, 1.0), segs=8),
        tube_curve(c, M["concrete"], [(0, -0.38, 0.36), (0, -0.62, 0.45), (0, -0.78, 0.72), (0, -0.66, 0.86)], rad=0.024),
    ]
    hard = [sphere(c, M["hoof_black"], 0.068, (0, 0.31, 0.48), scale=(0.9, 1.0, 0.85), segs=10)] + _eyes(c, M["eye_amber"], M["eye_gloss"], M["white_paint"], 0.042, 0.31, 0.52, 0.014)
    finalize(c, "Monkey_Langur", flesh, hard, M["concrete"], voxel=0.014, smooth=3, kws=["monkey", "bandar", "langur", "jungle", "temple"])

    c = make_col("Elephant_Indian", root)
    flesh = [
        loft_tube_mesh(c, M["skin_elephant"], "EleSpine", [
            {"pos": (0, 1.42, 1.96), "rx": 0.34, "ry": 0.42}, {"pos": (0, 0.92, 1.88), "rx": 0.44, "ry": 0.48},
            {"pos": (0, 0.32, 1.86), "rx": 0.68, "ry": 0.78}, {"pos": (0, -0.35, 1.88), "rx": 0.74, "ry": 0.82},
            {"pos": (0, -0.95, 1.76), "rx": 0.58, "ry": 0.66}, {"pos": (0, -1.25, 1.56), "rx": 0.25, "ry": 0.30},
        ], n_seg=16, subdiv=1),
        loft_tube_mesh(c, M["skin_elephant"], "EleTrunk", [
            {"pos": (0, 1.58, 1.82), "rx": 0.19, "ry": 0.19}, {"pos": (0, 1.82, 1.45), "rx": 0.14, "ry": 0.14},
            {"pos": (0, 1.86, 0.95), "rx": 0.10, "ry": 0.10}, {"pos": (0, 1.74, 0.52), "rx": 0.075, "ry": 0.075},
            {"pos": (0, 1.88, 0.36), "rx": 0.055, "ry": 0.055},
        ], n_seg=12, subdiv=1),
        _limb_chain(c, M["skin_elephant"], [((-0.42, 0.42, 1.48), 0.32), ((-0.42, 0.42, 0.88), 0.22), ((-0.42, 0.42, 0.35), 0.20), ((-0.42, 0.42, 0.06), 0.21)]),
        _limb_chain(c, M["skin_elephant"], [((0.42, 0.42, 1.48), 0.32), ((0.42, 0.42, 0.88), 0.22), ((0.42, 0.42, 0.35), 0.20), ((0.42, 0.42, 0.06), 0.21)]),
        _limb_chain(c, M["skin_elephant"], [((-0.42, -0.78, 1.48), 0.34), ((-0.42, -0.78, 0.88), 0.22), ((-0.42, -0.78, 0.35), 0.20), ((-0.42, -0.78, 0.06), 0.21)]),
        _limb_chain(c, M["skin_elephant"], [((0.42, -0.78, 1.48), 0.34), ((0.42, -0.78, 0.88), 0.22), ((0.42, -0.78, 0.35), 0.20), ((0.42, -0.78, 0.06), 0.21)]),
        tube_curve(c, M["skin_elephant"], [(0, -1.24, 1.58), (0, -1.42, 1.10), (0, -1.46, 0.75)], rad=0.036),
    ]
    hard = _eyes(c, M["eye_amber"], M["eye_gloss"], M["white_paint"], 0.31, 1.42, 2.02, 0.035)
    for sgn in (-1, 1):
        hard.append(sphere(c, M["skin_elephant"], 0.46, (sgn * 0.56, 1.20, 1.92), rot=(0, 0, sgn * 0.42), scale=(0.95, 0.14, 1.28), segs=16, displace=0.025))
        hard.append(_tapered_horn(c, M["ivory"], [((sgn * 0.19, 1.52, 1.66), 0.052), ((sgn * 0.24, 1.92, 1.45), 0.036), ((sgn * 0.22, 2.26, 1.58), 0.004)]))
        for ly in (0.42, -0.78):
            hard.append(cyl(c, M["ivory"], 0.22, 0.06, (sgn * 0.42, ly + 0.04, 0.03), segs=12))
    finalize(c, "Elephant_Indian", flesh, hard, M["skin_elephant"], voxel=0.032, smooth=4, kws=["elephant", "hathi", "haathi", "wildlife", "temple", "forest"])

    c = make_col("Rhinoceros_Indian", root)
    flesh = [
        loft_tube_mesh(c, M["skin_elephant"], "RhinoSpine", [
            {"pos": (0, 1.14, 1.05), "rx": 0.16, "ry": 0.16}, {"pos": (0, 0.78, 1.14), "rx": 0.28, "ry": 0.32},
            {"pos": (0, 0.20, 1.12), "rx": 0.52, "ry": 0.56}, {"pos": (0, -0.45, 1.10), "rx": 0.54, "ry": 0.54},
            {"pos": (0, -0.92, 1.02), "rx": 0.38, "ry": 0.42},
        ], n_seg=14, subdiv=1),
        _limb_chain(c, M["skin_elephant"], [((-0.32, 0.35, 0.88), 0.22), ((-0.32, 0.35, 0.45), 0.15), ((-0.32, 0.35, 0.04), 0.14)]),
        _limb_chain(c, M["skin_elephant"], [((0.32, 0.35, 0.88), 0.22), ((0.32, 0.35, 0.45), 0.15), ((0.32, 0.35, 0.04), 0.14)]),
        _limb_chain(c, M["skin_elephant"], [((-0.32, -0.65, 0.88), 0.23), ((-0.32, -0.65, 0.45), 0.15), ((-0.32, -0.65, 0.04), 0.14)]),
        _limb_chain(c, M["skin_elephant"], [((0.32, -0.65, 0.88), 0.23), ((0.32, -0.65, 0.45), 0.15), ((0.32, -0.65, 0.04), 0.14)]),
    ]
    hard = _eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.22, 0.90, 1.18, 0.024) + [
        _tapered_horn(c, M["hoof_black"], [((0, 1.06, 1.14), 0.09), ((0, 1.12, 1.32), 0.045), ((0, 1.14, 1.46), 0.005)])
    ]
    finalize(c, "Rhinoceros_Indian", flesh, hard, M["skin_elephant"], voxel=0.028, smooth=4, kws=["rhino", "rhinoceros", "gainda", "kaziranga", "assam", "wildlife"])

    c = make_col("Hippopotamus_River", root)
    flesh = [
        loft_tube_mesh(c, M["fur_buffalo"], "HippoSpine", [
            {"pos": (0, 1.18, 0.72), "rx": 0.28, "ry": 0.22}, {"pos": (0, 0.78, 0.84), "rx": 0.36, "ry": 0.32},
            {"pos": (0, 0.15, 0.86), "rx": 0.56, "ry": 0.52}, {"pos": (0, -0.62, 0.84), "rx": 0.52, "ry": 0.48},
        ], n_seg=14, subdiv=1),
        _limb_chain(c, M["fur_buffalo"], [((-0.34, 0.32, 0.62), 0.20), ((-0.34, 0.32, 0.34), 0.15), ((-0.34, 0.32, 0.04), 0.14)]),
        _limb_chain(c, M["fur_buffalo"], [((0.34, 0.32, 0.62), 0.20), ((0.34, 0.32, 0.34), 0.15), ((0.34, 0.32, 0.04), 0.14)]),
        _limb_chain(c, M["fur_buffalo"], [((-0.34, -0.52, 0.62), 0.21), ((-0.34, -0.52, 0.34), 0.15), ((-0.34, -0.52, 0.04), 0.14)]),
        _limb_chain(c, M["fur_buffalo"], [((0.34, -0.52, 0.62), 0.21), ((0.34, -0.52, 0.34), 0.15), ((0.34, -0.52, 0.04), 0.14)]),
    ]
    hard = _eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.22, 0.88, 1.02, 0.025)
    finalize(c, "Hippopotamus_River", flesh, hard, M["fur_buffalo"], voxel=0.028, smooth=4, kws=["hippo", "hippopotamus", "river", "wildlife", "africa"])

    render_pack_preview_grid("05_animals", created, os.path.join(PREV_DIR, "preview_05_animals.jpg"), cols_n=5, max_items=25)
    save_catalog_entries("05_animals", entries)
    out_b = os.path.join(PACKS_DIR, "05_animals_livestock.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 05 ECORCHE UPGRADED & SAVED: {out_b} ({len(created)} anatomical animals)")


if __name__ == "__main__":
    build_pack()
