"""Pack 13: Hyper-Realistic Flying & Water Creatures (Birds with Layered Feathers, Bats, Sharks with Teeth/Gills, Whales, Dolphins, Turtles, Octopus, Fish, Crocodile, Frog, Crab)."""
import math
import os
import bpy
from mathutils import Vector
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset,
    box, cyl, cone, sphere, torus, tube_curve, loft_tube_mesh, fuse_sculpt_mesh,
    render_pack_preview_grid, save_catalog_entries
)


def _feathered_wing(col, mat, side=1, span=1.15, base_pt=(0.08, 0.10, 0.36)):
    """Build contoured airfoil wing arm + overlapping layered primary/secondary tapered feather blades!"""
    bx, by, bz = base_pt
    parts = [loft_tube_mesh(col, mat, f"WingArm_{side}", [
        {"pos": (bx, by, bz), "rx": 0.036, "ry": 0.032},
        {"pos": (bx + side * span * 0.48, by - 0.05, bz + 0.08), "rx": 0.028, "ry": 0.024},
        {"pos": (bx + side * span * 0.96, by + 0.08, bz + 0.02), "rx": 0.014, "ry": 0.012},
    ], n_seg=8, subdiv=1)]
    for fi in range(13):
        t = fi / 12.0
        wx = bx + side * (0.10 + span * 0.90 * t)
        wy = by + 0.04 + (t ** 1.3) * 0.15
        wz = bz + 0.06 * math.sin(t * math.pi)
        flen = 0.36 * (1.0 - 0.35 * t) + 0.08
        parts.append(loft_tube_mesh(col, mat, f"Feather_{fi}", [
            {"pos": (wx, wy, wz), "rx": 0.042, "ry": 0.008},
            {"pos": (wx + side * 0.04, wy + flen * 0.55, wz - 0.015), "rx": 0.048, "ry": 0.006},
            {"pos": (wx + side * 0.08, wy + flen, wz - 0.035), "rx": 0.012, "ry": 0.004},
        ], n_seg=6, subdiv=1))
    return parts


def _realistic_eyes(col, iris_mat, pupil_mat, sclera_mat, lx, ly, lz, er=0.018):
    parts = []
    for sgn in (-1, 1):
        parts.append(sphere(col, sclera_mat, er * 1.06, (sgn * lx * 0.96, ly, lz), segs=8))
        parts.append(sphere(col, iris_mat, er * 0.95, (sgn * lx * 1.01, ly + er * 0.12, lz), segs=8))
        parts.append(sphere(col, pupil_mat, er * 0.65, (sgn * lx * 1.05, ly + er * 0.25, lz), segs=8))
    return parts


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack13_Birds_Marine")
    entries, created = [], []

    def finish(c, name, flesh, hard, mat, voxel=0.016, scale=1.0, decimate=0.55, kws=None):
        skin = fuse_sculpt_mesh(c, mat, f"{name}_Skin", flesh, voxel_size=voxel, smooth_iters=5, decimate_ratio=decimate) if flesh else None
        all_parts = ([skin] if skin else []) + [p for p in hard if p is not None]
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
        entries.append({"id": name, "pack": "13_birds_marine_creatures.blend", "category": "animals", "keywords": kws or []})

    # ======================== FLYING CREATURES ========================
    def build_bird(name, body_mat, wing_mat, beak_mat, scale=1.0, wing_span=1.05, neck_ext=0.0, crest=False, train=False, disc_eyes=False, kws=None):
        c = make_col(name, root)
        if neck_ext > 0.18:
            # S-curved waterbird/flamingo neck + centered head + curved bill
            ny = 0.22
            nz = 0.34 + neck_ext
            flesh = [
                loft_tube_mesh(c, body_mat, "BirdBody", [
                    {"pos": (0, ny, nz), "rx": 0.044, "ry": 0.042},
                    {"pos": (0, ny - 0.06, nz - 0.06), "rx": 0.036, "ry": 0.036},
                    {"pos": (0, ny - 0.10, nz * 0.65), "rx": 0.032, "ry": 0.032},
                    {"pos": (0, 0.10, 0.30), "rx": 0.11, "ry": 0.13},
                    {"pos": (0, -0.18, 0.24), "rx": 0.08, "ry": 0.085},
                    {"pos": (0, -0.34, 0.18), "rx": 0.03, "ry": 0.04},
                ], n_seg=12, subdiv=1),
            ]
        else:
            ny = 0.28
            nz = 0.42 + neck_ext
            flesh = [
                loft_tube_mesh(c, body_mat, "BirdBody", [
                    {"pos": (0, ny, nz), "rx": 0.048, "ry": 0.046},
                    {"pos": (0, ny * 0.6, nz * 0.85), "rx": 0.052, "ry": 0.058},
                    {"pos": (0, 0.08, 0.30), "rx": 0.11, "ry": 0.13},
                    {"pos": (0, -0.18, 0.24), "rx": 0.08, "ry": 0.085},
                    {"pos": (0, -0.34, 0.18), "rx": 0.03, "ry": 0.04},
                ], n_seg=12, subdiv=1),
            ]
        hard = _realistic_eyes(c, M["eye_amber"] if disc_eyes else M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.036, ny + 0.005, nz + 0.005, 0.013 if disc_eyes else 0.009)
        hard.append(cone(c, beak_mat, 0.022, 0.002, 0.09, (0, ny + 0.055, nz - 0.012), rot=(math.pi * (0.68 if neck_ext > 0.3 else 0.56), 0, 0), segs=8))
        if wing_span > 0:
            hard.extend(_feathered_wing(c, wing_mat, -1, wing_span, (-0.08, 0.12, 0.34)))
            hard.extend(_feathered_wing(c, wing_mat, 1, wing_span, (0.08, 0.12, 0.34)))
        # Sculpted Fanned Tail Feathers + Grasping Curved Talons
        for ti in range(-2, 3):
            hard.append(loft_tube_mesh(c, wing_mat, f"Tail_{ti}", [
                {"pos": (0, -0.32, 0.18), "rx": 0.020, "ry": 0.007},
                {"pos": (ti * 0.042, -0.58, 0.15), "rx": 0.036, "ry": 0.006},
            ], n_seg=6, subdiv=1))
        for lx in (-0.05, 0.05):
            leg_h = 0.22 + neck_ext * 0.65
            hard.append(cyl(c, M["marigold"], 0.010, leg_h, (lx, 0.02, leg_h * 0.5), segs=8))
            for toe_a in (-0.4, 0.0, 0.4):
                hard.append(tube_curve(c, M["marigold"], [(lx, 0.02, 0.012), (lx + math.sin(toe_a) * 0.045, 0.07, 0.006)], rad=0.005))
        if crest:
            for ci in range(4):
                hard.append(cyl(c, body_mat, 0.004, 0.08, (0, ny - 0.02, nz + 0.07), rot=(-0.3 + ci * 0.18, 0, 0), segs=6))
        if train:
            for fi in range(15):
                ang = -1.15 + fi * (2.30 / 14)
                fx, fz = math.sin(ang) * 0.92, 0.44 + math.cos(ang) * 0.92
                hard.append(tube_curve(c, M["feather_peacock"], [(0, -0.22, 0.28), (fx * 0.6, -0.34, fz * 0.65), (fx, -0.42, fz)], rad=0.024))
                hard.append(sphere(c, M["clay_cobalt"], 0.052, (fx, -0.43, fz), scale=(1.0, 0.3, 1.25), segs=10))
                hard.append(sphere(c, M["gold"], 0.024, (fx, -0.44, fz), scale=(1.0, 0.3, 1.25), segs=8))
        finish(c, name, flesh, hard, body_mat, voxel=0.014, scale=scale, kws=kws)

    build_bird("Eagle_Golden_Soaring", M["feather_eagle"], M["feather_eagle"], M["marigold"], 1.15, 1.15, 0.0, False, False, True, ["eagle", "baaz", "hawk", "bird", "flying", "sky", "predator"])
    build_bird("Peacock_National", M["feather_peacock"], M["feather_peacock"], M["wheat"], 1.05, 0.0, 0.24, True, True, False, ["peacock", "mor", "bird", "india", "national", "feather"])
    build_bird("Owl_Night_Flying", M["sandstone_buff"], M["feather_eagle"], M["wheat"], 0.88, 0.85, -0.04, False, False, True, ["owl", "ullu", "bird", "flying", "night", "horror"])
    build_bird("Crow_Raven_Flying", M["iron"], M["iron"], M["iron"], 0.78, 0.78, 0.0, False, False, False, ["crow", "kauwa", "raven", "bird", "flying", "horror"])
    build_bird("Pigeon_Dove", M["plaster"], M["concrete"], M["marigold"], 0.65, 0.68, 0.0, False, False, False, ["pigeon", "kabutar", "dove", "bird", "flying", "peace"])
    build_bird("Parrot_Macaw", M["feather_parrot"], M["clay_cobalt"], M["wheat"], 0.75, 0.72, 0.02, False, False, False, ["parrot", "tota", "macaw", "bird", "flying", "colorful"])
    build_bird("Flamingo_Pink", M["feather_flamingo"], M["feather_flamingo"], M["iron"], 1.0, 0.0, 0.48, False, False, False, ["flamingo", "bird", "pink", "lake", "waterbird"])
    build_bird("Swan_Duck_White", M["white_paint"], M["white_paint"], M["marigold"], 0.85, 0.0, 0.28, False, False, False, ["swan", "hans", "duck", "batakh", "water", "bird"])

    # 9. Bat Fruit Flying (Furry Sculpted Head/Body + Articulated Leathery Membrane Wings!)
    c = make_col("Bat_Fruit_Flying", root)
    flesh = [
        loft_tube_mesh(c, M["fur_buffalo"], "BatBody", [
            {"pos": (0, 0.16, 0.28), "rx": 0.045, "ry": 0.042}, {"pos": (0, 0.0, 0.24), "rx": 0.065, "ry": 0.068},
            {"pos": (0, -0.14, 0.18), "rx": 0.040, "ry": 0.042},
        ], n_seg=10, subdiv=1),
        cone(c, M["fur_buffalo"], 0.022, 0.004, 0.08, (-0.035, 0.14, 0.34), rot=(0, -0.2, 0), segs=6),
        cone(c, M["fur_buffalo"], 0.022, 0.004, 0.08, (0.035, 0.14, 0.34), rot=(0, 0.2, 0), segs=6),
    ]
    hard = _realistic_eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.030, 0.17, 0.29, 0.009)
    for sgn in (-1, 1):
        hard.append(box(c, M["iron"], (0.68, 0.28, 0.008), (sgn * 0.38, 0.04, 0.25), rot=(0.1, -sgn * 0.1, -sgn * 0.15)))
        for ang in (0.15, 0.45, 0.85):
            hard.append(tube_curve(c, M["bark"], [(sgn * 0.06, 0.06, 0.26), (sgn * (0.35 + math.sin(ang) * 0.35), 0.06 - ang * 0.15, 0.26)], rad=0.010))
    finish(c, "Bat_Fruit_Flying", flesh, hard, M["fur_buffalo"], voxel=0.012, kws=["bat", "chamgadar", "flying", "night", "horror", "cave"])

    # 10. Butterfly Monarch (True Horizontal Spread Curved Wing Petals!)
    c = make_col("Butterfly_Monarch", root)
    flesh = [cyl(c, M["iron"], 0.020, 0.32, (0, 0, 0.16), rot=(math.pi / 2, 0, 0), segs=10)]
    hard = []
    for sgn in (-1, 1):
        hard.append(loft_tube_mesh(c, M["saffron"], f"ForeWing_{sgn}", [
            {"pos": (sgn * 0.02, 0.04, 0.17), "rx": 0.008, "ry": 0.06},
            {"pos": (sgn * 0.22, 0.09, 0.20), "rx": 0.006, "ry": 0.12},
            {"pos": (sgn * 0.38, 0.12, 0.22), "rx": 0.004, "ry": 0.06},
        ], n_seg=8, subdiv=1))
        hard.append(loft_tube_mesh(c, M["marigold"], f"HindWing_{sgn}", [
            {"pos": (sgn * 0.02, -0.06, 0.16), "rx": 0.008, "ry": 0.05},
            {"pos": (sgn * 0.18, -0.14, 0.17), "rx": 0.006, "ry": 0.09},
            {"pos": (sgn * 0.28, -0.18, 0.18), "rx": 0.004, "ry": 0.04},
        ], n_seg=8, subdiv=1))
        hard.append(tube_curve(c, M["iron"], [(sgn * 0.01, 0.16, 0.17), (sgn * 0.06, 0.27, 0.22)], rad=0.004))
    finish(c, "Butterfly_Monarch", flesh, hard, M["iron"], voxel=0.010, kws=["butterfly", "titli", "insect", "flying", "flower", "garden"])

    # ======================== WATER & AMPHIBIOUS CREATURES ========================
    # 11. GREAT WHITE SHARK (Sculpted Swept Hydrofoil Dorsal/Caudal/Pectoral Fins + Teeth + 5 Gill Slits!)
    c = make_col("Great_White_Shark", root)
    flesh = [
        loft_tube_mesh(c, M["skin_shark"], "SharkBody", [
            {"pos": (0, 1.72, 0.45), "rx": 0.055, "ry": 0.05}, {"pos": (0, 1.32, 0.48), "rx": 0.23, "ry": 0.20},
            {"pos": (0, 0.55, 0.52), "rx": 0.36, "ry": 0.38}, {"pos": (0, -0.25, 0.50), "rx": 0.29, "ry": 0.31},
            {"pos": (0, -1.15, 0.48), "rx": 0.11, "ry": 0.14}, {"pos": (0, -1.58, 0.48), "rx": 0.05, "ry": 0.08},
        ], n_seg=16, subdiv=1),
        loft_tube_mesh(c, M["skin_shark"], "DorsalFin", [
            {"pos": (0, 0.38, 0.72), "rx": 0.025, "ry": 0.24}, {"pos": (0, 0.20, 1.05), "rx": 0.016, "ry": 0.14}, {"pos": (0, 0.06, 1.24), "rx": 0.006, "ry": 0.03}
        ], n_seg=8, subdiv=1),
        loft_tube_mesh(c, M["skin_shark"], "CaudalTop", [
            {"pos": (0, -1.52, 0.48), "rx": 0.024, "ry": 0.12}, {"pos": (0, -1.78, 0.88), "rx": 0.010, "ry": 0.06}, {"pos": (0, -1.94, 1.05), "rx": 0.004, "ry": 0.02}
        ], n_seg=8, subdiv=1),
        loft_tube_mesh(c, M["skin_shark"], "CaudalBot", [
            {"pos": (0, -1.52, 0.46), "rx": 0.020, "ry": 0.10}, {"pos": (0, -1.78, 0.20), "rx": 0.006, "ry": 0.03}
        ], n_seg=8, subdiv=1),
        loft_tube_mesh(c, M["skin_shark"], "PecL", [
            {"pos": (-0.28, 0.56, 0.34), "rx": 0.14, "ry": 0.022}, {"pos": (-0.68, 0.30, 0.24), "rx": 0.05, "ry": 0.010}
        ], n_seg=8, subdiv=1),
        loft_tube_mesh(c, M["skin_shark"], "PecR", [
            {"pos": (0.28, 0.56, 0.34), "rx": 0.14, "ry": 0.022}, {"pos": (0.68, 0.30, 0.24), "rx": 0.05, "ry": 0.010}
        ], n_seg=8, subdiv=1),
    ]
    hard = _realistic_eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.175, 1.32, 0.51, 0.022)
    # Recessed White Serrated Shark Teeth + 5 Gill Slits
    for ti in range(-3, 4):
        hard.append(cone(c, M["ivory"], 0.015, 0.002, 0.038, (ti * 0.035, 1.56 - abs(ti) * 0.03, 0.37), rot=(math.pi, 0, 0), segs=6))
    for sgn in (-1, 1):
        for gi in range(5):
            hard.append(box(c, M["iron"], (0.012, 0.015, 0.16), (sgn * 0.30, 0.96 - gi * 0.06, 0.48), rot=(0, 0, sgn * 0.2)))
    finish(c, "Great_White_Shark", flesh, hard, M["skin_shark"], voxel=0.026, kws=["shark", "fish", "machli", "ocean", "sea", "predator", "water"])

    # 12. Hammerhead Shark + 13. Dolphin + 14. Orca + 15. Blue Whale + 16. Manta Ray
    c = make_col("Hammerhead_Shark", root)
    flesh = [
        loft_tube_mesh(c, M["skin_shark"], "HHBody", [
            {"pos": (0, 1.45, 0.42), "rx": 0.14, "ry": 0.11}, {"pos": (0, 0.55, 0.48), "rx": 0.26, "ry": 0.28},
            {"pos": (0, -0.45, 0.46), "rx": 0.20, "ry": 0.22}, {"pos": (0, -1.45, 0.44), "rx": 0.05, "ry": 0.08},
        ], n_seg=14, subdiv=1),
        box(c, M["skin_shark"], (0.85, 0.22, 0.12), (0, 1.38, 0.42), bevel=0.04),  # Wide hammer head
        box(c, M["skin_shark"], (0.04, 0.36, 0.56), (0, 0.25, 0.88), rot=(math.radians(-22), 0, 0)),
        box(c, M["skin_shark"], (0.04, 0.22, 0.65), (0, -1.52, 0.60), rot=(math.radians(-28), 0, 0)),
    ]
    hard = _realistic_eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.41, 1.42, 0.44, 0.020)
    finish(c, "Hammerhead_Shark", flesh, hard, M["skin_shark"], voxel=0.024, kws=["hammerhead", "shark", "ocean", "sea", "fish"])

    c = make_col("Dolphin_BottleNose", root)
    flesh = [
        loft_tube_mesh(c, M["plaster_blue"], "DolphinBody", [
            {"pos": (0, 1.25, 0.38), "rx": 0.04, "ry": 0.04}, {"pos": (0, 1.02, 0.44), "rx": 0.12, "ry": 0.12},
            {"pos": (0, 0.45, 0.48), "rx": 0.25, "ry": 0.26}, {"pos": (0, -0.35, 0.44), "rx": 0.18, "ry": 0.19},
            {"pos": (0, -1.05, 0.40), "rx": 0.06, "ry": 0.08},
        ], n_seg=14, subdiv=1),
        box(c, M["plaster_blue"], (0.04, 0.26, 0.34), (0, 0.18, 0.80), rot=(math.radians(-24), 0, 0), bevel=0.01),
        box(c, M["plaster_blue"], (0.58, 0.18, 0.03), (0, -1.10, 0.40), bevel=0.01),
        box(c, M["plaster_blue"], (0.45, 0.16, 0.03), (-0.28, 0.45, 0.32), rot=(0, -0.25, -0.35)),
        box(c, M["plaster_blue"], (0.45, 0.16, 0.03), (0.28, 0.45, 0.32), rot=(0, 0.25, 0.35)),
    ]
    hard = _realistic_eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.115, 0.96, 0.46, 0.018)
    finish(c, "Dolphin_BottleNose", flesh, hard, M["plaster_blue"], voxel=0.020, kws=["dolphin", "ocean", "sea", "ganga", "marine", "water"])

    c = make_col("Orca_Killer_Whale", root)
    flesh = [
        loft_tube_mesh(c, M["skin_orca"], "OrcaBody", [
            {"pos": (0, 1.85, 0.55), "rx": 0.14, "ry": 0.12}, {"pos": (0, 1.15, 0.62), "rx": 0.42, "ry": 0.44},
            {"pos": (0, 0.15, 0.64), "rx": 0.52, "ry": 0.54}, {"pos": (0, -1.25, 0.56), "rx": 0.26, "ry": 0.28},
            {"pos": (0, -2.05, 0.52), "rx": 0.08, "ry": 0.10},
        ], n_seg=16, subdiv=1),
        box(c, M["skin_orca"], (0.06, 0.42, 0.92), (0, 0.25, 1.28), rot=(math.radians(-16), 0, 0), bevel=0.015),
        box(c, M["skin_orca"], (1.15, 0.34, 0.06), (0, -2.12, 0.52), bevel=0.02),
        box(c, M["skin_orca"], (0.75, 0.34, 0.06), (-0.52, 0.72, 0.34), rot=(0, -0.25, -0.25), bevel=0.02),
        box(c, M["skin_orca"], (0.75, 0.34, 0.06), (0.52, 0.72, 0.34), rot=(0, 0.25, 0.25), bevel=0.02),
    ]
    hard = _realistic_eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.35, 1.25, 0.66, 0.024)
    finish(c, "Orca_Killer_Whale", flesh, hard, M["skin_orca"], voxel=0.032, kws=["orca", "killer whale", "whale", "ocean", "sea", "marine"])

    c = make_col("Blue_Whale", root)
    flesh = [
        loft_tube_mesh(c, M["clay_cobalt"], "WhaleBody", [
            {"pos": (0, 2.8, 0.62), "rx": 0.22, "ry": 0.18}, {"pos": (0, 1.6, 0.75), "rx": 0.65, "ry": 0.62},
            {"pos": (0, 0.0, 0.78), "rx": 0.72, "ry": 0.70}, {"pos": (0, -1.8, 0.68), "rx": 0.36, "ry": 0.38},
            {"pos": (0, -2.9, 0.60), "rx": 0.10, "ry": 0.12},
        ], n_seg=16, subdiv=1),
        box(c, M["clay_cobalt"], (1.65, 0.45, 0.08), (0, -3.0, 0.60), bevel=0.02),
        box(c, M["clay_cobalt"], (1.1, 0.35, 0.06), (-0.75, 0.95, 0.36), rot=(0, -0.22, -0.35)),
        box(c, M["clay_cobalt"], (1.1, 0.35, 0.06), (0.75, 0.95, 0.36), rot=(0, 0.22, 0.35)),
    ]
    hard = _realistic_eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.56, 1.85, 0.74, 0.032)
    finish(c, "Blue_Whale", flesh, hard, M["clay_cobalt"], voxel=0.042, kws=["whale", "blue whale", "ocean", "sea", "giant", "marine"])

    c = make_col("Manta_Ray", root)
    flesh = [
        sphere(c, M["skin_orca"], 0.38, (0, 0.08, 0.28), scale=(1.1, 1.4, 0.32), segs=16),
        box(c, M["skin_orca"], (1.15, 0.65, 0.06), (-0.75, -0.02, 0.28), rot=(0, 0.08, 0.52), bevel=0.02),
        box(c, M["skin_orca"], (1.15, 0.65, 0.06), (0.75, -0.02, 0.28), rot=(0, -0.08, -0.52), bevel=0.02),
        tube_curve(c, M["skin_orca"], [(0, -0.52, 0.28), (0, -1.25, 0.26), (0, -1.80, 0.24)], rad=0.022),
    ]
    hard = _realistic_eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.24, 0.52, 0.32, 0.020)
    finish(c, "Manta_Ray", flesh, hard, M["skin_orca"], voxel=0.022, kws=["manta ray", "stingray", "ocean", "sea", "fish", "marine"])

    # 17. SEA TURTLE (Hexagonal Domed Carapace + Paddle Flippers!)
    c = make_col("Sea_Turtle", root)
    flesh = [
        loft_tube_mesh(c, M["leaf_palm"], "TurtleHead", [
            {"pos": (0, 0.85, 0.28), "rx": 0.06, "ry": 0.06}, {"pos": (0, 0.65, 0.28), "rx": 0.09, "ry": 0.09},
            {"pos": (0, 0.42, 0.24), "rx": 0.08, "ry": 0.08},
        ], n_seg=10, subdiv=1),
        box(c, M["leaf_palm"], (0.68, 0.22, 0.04), (-0.42, 0.22, 0.16), rot=(0, -0.1, -0.45), bevel=0.015),
        box(c, M["leaf_palm"], (0.68, 0.22, 0.04), (0.42, 0.22, 0.16), rot=(0, 0.1, 0.45), bevel=0.015),
        box(c, M["leaf_palm"], (0.36, 0.16, 0.04), (-0.28, -0.48, 0.14), rot=(0, 0, 0.6), bevel=0.012),
        box(c, M["leaf_palm"], (0.36, 0.16, 0.04), (0.28, -0.48, 0.14), rot=(0, 0, -0.6), bevel=0.012),
    ]
    hard = [
        sphere(c, M["skin_turtle"], 0.48, (0, 0.0, 0.24), scale=(0.95, 1.25, 0.55), segs=18),
    ] + _realistic_eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.075, 0.78, 0.30, 0.016)
    finish(c, "Sea_Turtle", flesh, hard, M["leaf_palm"], voxel=0.018, kws=["turtle", "tortoise", "kachua", "sea turtle", "ocean", "marine"])

    # 18. OCTOPUS REEF (Bulbous Mantle + 8 Curling Tapered Tentacles + Ventral Suction Cup Rows!)
    c = make_col("Octopus_Reef", root)
    flesh = [sphere(c, M["clay_crimson"], 0.30, (0, 0, 0.45), scale=(0.85, 1.05, 1.25), segs=16)]
    hard = _realistic_eyes(c, M["eye_amber"], M["eye_gloss"], M["white_paint"], 0.18, 0.18, 0.42, 0.032)
    for ti in range(8):
        ang = ti * 2 * math.pi / 8
        dx, dy = math.cos(ang), math.sin(ang)
        flesh.append(loft_tube_mesh(c, M["clay_crimson"], f"Tent_{ti}", [
            {"pos": (dx * 0.18, dy * 0.18, 0.25), "rx": 0.065, "ry": 0.065},
            {"pos": (dx * 0.45, dy * 0.45, 0.12), "rx": 0.048, "ry": 0.048},
            {"pos": (dx * 0.78 - dy * 0.12, dy * 0.78 + dx * 0.12, 0.08), "rx": 0.030, "ry": 0.030},
            {"pos": (dx * 1.05 - dy * 0.22, dy * 1.05 + dx * 0.22, 0.14), "rx": 0.012, "ry": 0.012},
        ], n_seg=8, subdiv=1))
        for si in range(5):
            r_k = 0.28 + si * 0.16
            hard.append(cyl(c, M["sandstone_pink"], 0.024 - si * 0.003, 0.02, (dx * r_k - dy * 0.03 * si, dy * r_k + dx * 0.03 * si, 0.10 - si * 0.008), segs=8))
    finish(c, "Octopus_Reef", flesh, hard, M["clay_crimson"], voxel=0.018, kws=["octopus", "squid", "ocean", "sea", "tentacles", "marine"])

    # 19. Rohu / Koi Goldfish (Iridescent Scales + Swept Tapered Rayed Fins!)
    c = make_col("Koi_River_Fish", root)
    flesh = [
        loft_tube_mesh(c, M["skin_fish"], "FishBody", [
            {"pos": (0, 0.48, 0.24), "rx": 0.035, "ry": 0.04}, {"pos": (0, 0.22, 0.25), "rx": 0.12, "ry": 0.16},
            {"pos": (0, -0.15, 0.24), "rx": 0.10, "ry": 0.13}, {"pos": (0, -0.45, 0.24), "rx": 0.025, "ry": 0.05},
        ], n_seg=14, subdiv=1),
    ]
    hard = _realistic_eyes(c, M["eye_amber"], M["eye_gloss"], M["white_paint"], 0.08, 0.36, 0.27, 0.018) + [
        cone(c, M["marigold"], 0.14, 0.02, 0.24, (0, 0.0, 0.42), rot=(-0.45, 0, 0), segs=4),
        cone(c, M["marigold"], 0.18, 0.02, 0.32, (0, -0.58, 0.24), rot=(math.pi * 0.5, 0, 0), segs=4),
        cone(c, M["marigold"], 0.10, 0.01, 0.22, (-0.16, 0.20, 0.18), rot=(0, -1.2, -0.35), segs=4),
        cone(c, M["marigold"], 0.10, 0.01, 0.22, (0.16, 0.20, 0.18), rot=(0, 1.2, 0.35), segs=4),
    ]
    finish(c, "Koi_River_Fish", flesh, hard, M["skin_fish"], voxel=0.014, kws=["fish", "machli", "koi", "goldfish", "rohu", "river", "water"])

    # 20. Crocodile Mugger (Voxel-Fused Armored Torso + Interlocking Teeth + Dorsal Scutes!)
    c = make_col("Crocodile_Mugger", root)
    flesh = [
        loft_tube_mesh(c, M["skin_croc"], "CrocBody", [
            {"pos": (0, 1.55, 0.18), "rx": 0.08, "ry": 0.05}, {"pos": (0, 1.05, 0.22), "rx": 0.16, "ry": 0.11},
            {"pos": (0, 0.45, 0.24), "rx": 0.26, "ry": 0.18}, {"pos": (0, -0.35, 0.22), "rx": 0.28, "ry": 0.18},
            {"pos": (0, -1.10, 0.18), "rx": 0.16, "ry": 0.14}, {"pos": (0, -2.05, 0.12), "rx": 0.04, "ry": 0.09},
        ], n_seg=12, subdiv=1),
    ]
    for lx in (-0.28, 0.28):
        for ly in (0.40, -0.45):
            flesh.append(box(c, M["skin_croc"], (0.24, 0.13, 0.10), (lx, ly, 0.09), rot=(0, 0.2, 0), bevel=0.02))
    hard = _realistic_eyes(c, M["eye_amber"], M["eye_gloss"], M["white_paint"], 0.095, 1.12, 0.29, 0.020)
    for ti in range(5):
        for sgn in (-1, 1):
            hard.append(cone(c, M["ivory"], 0.012, 0.002, 0.036, (sgn * 0.075, 1.18 + ti * 0.08, 0.15), rot=(math.pi, 0, 0), segs=6))
    for si in range(10):
        for sx in (-0.08, 0.08):
            hard.append(cone(c, M["skin_croc"], 0.035, 0.006, 0.055, (sx, 0.65 - si * 0.18, 0.39 - si * 0.01), segs=6))
    finish(c, "Crocodile_Mugger", flesh, hard, M["skin_croc"], voxel=0.024, kws=["crocodile", "magarmach", "alligator", "river", "reptile", "water"])

    # 21. Snake King Cobra + 22. Frog Tree Amphibian + 23. Sea Crab + 24. Jellyfish
    c = make_col("Snake_Cobra", root)
    pts = [(math.cos(t * 2.8) * (0.42 - t * 0.28), math.sin(t * 2.8) * (0.42 - t * 0.28), 0.045) for t in [i / 14.0 for i in range(15)]]
    pts.extend([(0.0, 0.12, 0.28), (0.0, 0.22, 0.55), (0.0, 0.34, 0.66)])
    flesh = [
        tube_curve(c, M["skin_croc"], pts, rad=0.042),
        sphere(c, M["skin_croc"], 0.12, (0, 0.22, 0.56), scale=(1.15, 0.32, 1.55), segs=12),
    ]
    hard = _realistic_eyes(c, M["eye_amber"], M["eye_gloss"], M["white_paint"], 0.034, 0.35, 0.67, 0.010)
    finish(c, "Snake_Cobra", flesh, hard, M["skin_croc"], voxel=0.014, kws=["snake", "cobra", "saanp", "naag", "venom", "bite", "reptile"])

    c = make_col("Frog_Tree_Green", root)
    flesh = [
        loft_tube_mesh(c, M["skin_frog"], "FrogTorso", [
            {"pos": (0, 0.24, 0.18), "rx": 0.09, "ry": 0.055}, {"pos": (0, 0.10, 0.19), "rx": 0.14, "ry": 0.095},
            {"pos": (0, -0.14, 0.13), "rx": 0.12, "ry": 0.085}, {"pos": (0, -0.24, 0.09), "rx": 0.07, "ry": 0.06},
        ], n_seg=12, subdiv=1),
        tube_curve(c, M["skin_frog"], [(-0.11, 0.12, 0.15), (-0.15, 0.18, 0.08), (-0.16, 0.22, 0.02)], rad=0.028),
        tube_curve(c, M["skin_frog"], [(0.11, 0.12, 0.15), (0.15, 0.18, 0.08), (0.16, 0.22, 0.02)], rad=0.028),
        tube_curve(c, M["skin_frog"], [(-0.11, -0.14, 0.12), (-0.19, -0.04, 0.16), (-0.18, -0.18, 0.04), (-0.24, -0.08, 0.02)], rad=0.036),
        tube_curve(c, M["skin_frog"], [(0.11, -0.14, 0.12), (0.19, -0.04, 0.16), (0.18, -0.18, 0.04), (0.24, -0.08, 0.02)], rad=0.036),
    ]
    hard = _realistic_eyes(c, M["eye_amber"], M["eye_gloss"], M["white_paint"], 0.085, 0.16, 0.24, 0.024)
    finish(c, "Frog_Tree_Green", flesh, hard, M["skin_frog"], voxel=0.012, kws=["frog", "mendhak", "amphibian", "pond", "rain", "water"])

    c = make_col("Crab_Sea_Red", root)
    flesh = [sphere(c, M["clay_crimson"], 0.28, (0, 0, 0.16), scale=(1.35, 1.0, 0.45), segs=16)]
    hard = _realistic_eyes(c, M["eye_gloss"], M["eye_gloss"], M["white_paint"], 0.09, 0.26, 0.24, 0.016)
    for sgn in (-1, 1):
        for li in range(4):
            ay = -0.18 + li * 0.11
            hard.append(tube_curve(c, M["clay_crimson"], [(sgn * 0.30, ay, 0.14), (sgn * 0.48, ay * 1.1, 0.18), (sgn * 0.56, ay * 1.2, 0.02)], rad=0.022))
        hard.append(tube_curve(c, M["clay_crimson"], [(sgn * 0.22, 0.22, 0.16), (sgn * 0.36, 0.40, 0.22)], rad=0.035))
        hard.append(sphere(c, M["clay_crimson"], 0.085, (sgn * 0.38, 0.46, 0.24), scale=(0.8, 1.35, 0.7), segs=10))
    finish(c, "Crab_Sea_Red", flesh, hard, M["clay_crimson"], voxel=0.016, kws=["crab", "kekda", "ocean", "beach", "sea", "marine"])

    c = make_col("Jellyfish_Bioluminescent", root)
    hard = [sphere(c, M["cyan_glow"], 0.36, (0, 0, 0.75), scale=(1.0, 1.0, 0.65), segs=20)]
    for ji in range(10):
        ang = ji * 2 * math.pi / 10
        rx, ry = math.cos(ang) * 0.18, math.sin(ang) * 0.18
        hard.append(tube_curve(c, M["cyan_glow"], [(rx, ry, 0.65), (rx * 1.2, ry * 1.2, 0.38), (rx * 0.9, ry * 0.9, 0.08)], rad=0.014))
    finish(c, "Jellyfish_Bioluminescent", [], hard, M["cyan_glow"], kws=["jellyfish", "ocean", "sea", "marine", "glowing", "water"])

    render_pack_preview_grid("13_birds_marine", created, os.path.join(PREV_DIR, "preview_13_birds_marine.jpg"), cols_n=5, max_items=25)
    save_catalog_entries("13_birds_marine", entries)
    out_b = os.path.join(PACKS_DIR, "13_birds_marine_creatures.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 13 SAVED: {out_b} ({len(created)} realistic flying & water creatures)")


if __name__ == "__main__":
    build_pack()
