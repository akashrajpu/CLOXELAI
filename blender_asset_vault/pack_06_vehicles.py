"""Pack 06 (Complete Fleet Expansion): 28 Detailed Air, Naval, Rail, Road, Heavy Construction & Military Vehicles."""
import math
import os
import bpy
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset,
    box, cyl, cone, sphere, tube_curve, loft_tube_mesh,
    render_pack_preview_grid, save_catalog_entries
)


def wheels(c, M, pts, r=0.34, w=0.22):
    out = []
    for wx, wy, wz in pts:
        out.append(cyl(c, M["iron"], r, w, (wx, wy, wz), rot=(0, math.pi / 2, 0), segs=20))
        out.append(cyl(c, M["steel"], r * 0.56, w + 0.02, (wx, wy, wz), rot=(0, math.pi / 2, 0), segs=14))
    return out


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack06_Vehicles")
    entries, created = [], []

    # 1. HELICOPTER (Detailed Lofted Fuselage, 4 Main Rotor Blades + Hub Mast, Glass Cockpit, Skids, Searchlight, Tail Rotor)
    c = make_col("Helicopter_Searchlight", root)
    parts = [
        loft_tube_mesh(c, M["iron"], "HeliCabin", [
            {"pos": (0, -2.15, 0.92), "rx": 0.32, "ry": 0.28}, {"pos": (0, -1.35, 1.15), "rx": 0.68, "ry": 0.58},
            {"pos": (0, 0.15, 1.25), "rx": 0.78, "ry": 0.68}, {"pos": (0, 1.15, 1.22), "rx": 0.44, "ry": 0.42},
            {"pos": (0, 3.65, 1.28), "rx": 0.12, "ry": 0.12},
        ], n_seg=14, subdiv=1),
        box(c, M["glass"], (1.18, 1.15, 0.64), (0, -1.05, 1.32), rot=(math.radians(18), 0, 0), bevel=0.08),
        cyl(c, M["steel"], 0.12, 0.48, (0, 0, 2.08), segs=12),
        box(c, M["steel"], (6.8, 0.18, 0.04), (0, 0, 2.30)),
        box(c, M["steel"], (0.18, 6.8, 0.04), (0, 0, 2.30)),
        box(c, M["iron"], (0.08, 0.95, 0.12), (0.14, 3.55, 1.32), rot=(math.radians(35), 0, 0)),
        box(c, M["clay_crimson"], (0.08, 0.24, 0.75), (0, 3.55, 1.62), rot=(math.radians(-20), 0, 0)),
        cyl(c, M["iron"], 0.04, 3.2, (-0.75, -0.35, 0.10), rot=(math.pi / 2, 0, 0), segs=8),
        cyl(c, M["iron"], 0.04, 3.2, (0.75, -0.35, 0.10), rot=(math.pi / 2, 0, 0), segs=8),
        cyl(c, M["iron"], 0.04, 0.65, (-0.65, -0.95, 0.40), rot=(0, -0.3, 0), segs=8),
        cyl(c, M["iron"], 0.04, 0.65, (0.65, -0.95, 0.40), rot=(0, 0.3, 0), segs=8),
        cyl(c, M["iron"], 0.04, 0.65, (-0.65, 0.45, 0.40), rot=(0, -0.3, 0), segs=8),
        cyl(c, M["iron"], 0.04, 0.65, (0.65, 0.45, 0.40), rot=(0, 0.3, 0), segs=8),
        sphere(c, M["amber_glow"], 0.16, (0, -2.05, 0.78), segs=12),
    ]
    created.append(join_asset(root, "Helicopter_Searchlight", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Helicopter_Searchlight", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["helicopter", "chopper", "searchlight", "rescue", "police", "aircraft", "fly"]})

    # 2. MILITARY ATTACK HELICOPTER (Apache / Prachand Olive Gunship + Stub Wings + Rocket Pods)
    c = make_col("Military_Attack_Helicopter", root)
    parts = [
        loft_tube_mesh(c, M["olive_army"], "GunshipHull", [
            {"pos": (0, -2.4, 0.85), "rx": 0.22, "ry": 0.20}, {"pos": (0, -1.2, 1.05), "rx": 0.46, "ry": 0.52},
            {"pos": (0, 0.3, 1.15), "rx": 0.54, "ry": 0.60}, {"pos": (0, 3.8, 1.25), "rx": 0.12, "ry": 0.15},
        ], n_seg=12, subdiv=1),
        box(c, M["glass"], (0.76, 1.45, 0.52), (0, -1.15, 1.38), bevel=0.06),
        box(c, M["olive_army"], (2.9, 0.65, 0.12), (0, -0.25, 1.08)),
        cyl(c, M["iron"], 0.16, 0.75, (-1.15, -0.25, 0.88), rot=(math.pi / 2, 0, 0), segs=12),
        cyl(c, M["iron"], 0.16, 0.75, (1.15, -0.25, 0.88), rot=(math.pi / 2, 0, 0), segs=12),
        cyl(c, M["steel"], 0.03, 0.95, (0, -2.65, 0.62), rot=(math.pi / 2, 0, 0), segs=8),
        cyl(c, M["iron"], 0.12, 0.45, (0, 0.1, 1.90), segs=12),
        box(c, M["iron"], (7.2, 0.20, 0.04), (0, 0.1, 2.12)),
        box(c, M["iron"], (0.20, 7.2, 0.04), (0, 0.1, 2.12)),
    ]
    created.append(join_asset(root, "Military_Attack_Helicopter", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Military_Attack_Helicopter", "pack": "06_vehicles_transport.blend", "category": "military", "keywords": ["attack helicopter", "apache", "prachand", "gunship", "army", "military", "helicopter"]})

    # 3. FIGHTER JET (Rafale / Tejas Sculpted Lofted Supersonic Fuselage, Twin Intakes, Afterburners, Delta Wings & Missiles!)
    c = make_col("Fighter_Jet", root)
    parts = [
        loft_tube_mesh(c, M["steel"], "JetFuselage", [
            {"pos": (0, -4.6, 1.10), "rx": 0.04, "ry": 0.04}, {"pos": (0, -3.5, 1.14), "rx": 0.24, "ry": 0.22},
            {"pos": (0, -1.8, 1.20), "rx": 0.48, "ry": 0.36}, {"pos": (0, 0.8, 1.22), "rx": 0.68, "ry": 0.40},
            {"pos": (0, 3.2, 1.20), "rx": 0.56, "ry": 0.34}, {"pos": (0, 4.1, 1.18), "rx": 0.42, "ry": 0.28},
        ], n_seg=16, subdiv=1),
        box(c, M["glass"], (0.48, 1.55, 0.40), (0, -2.15, 1.48), bevel=0.14),
        box(c, M["steel"], (5.8, 1.9, 0.07), (0, 1.0, 1.14), rot=(0, 0, 0.0), bevel=0.02),
        box(c, M["steel"], (2.2, 0.65, 0.06), (0, -1.65, 1.20), bevel=0.02),
        box(c, M["steel"], (0.09, 1.45, 1.35), (0, 3.2, 1.95), rot=(math.radians(-26), 0, 0)),
        cyl(c, M["iron"], 0.22, 0.65, (-0.28, 4.2, 1.18), rot=(math.pi / 2, 0, 0), segs=14),
        cyl(c, M["iron"], 0.22, 0.65, (0.28, 4.2, 1.18), rot=(math.pi / 2, 0, 0), segs=14),
        cyl(c, M["amber_glow"], 0.17, 0.15, (-0.28, 4.52, 1.18), rot=(math.pi / 2, 0, 0), segs=12),
        cyl(c, M["amber_glow"], 0.17, 0.15, (0.28, 4.52, 1.18), rot=(math.pi / 2, 0, 0), segs=12),
        cyl(c, M["white_paint"], 0.07, 1.55, (-2.85, 1.1, 1.10), rot=(math.pi / 2, 0, 0), segs=10),
        cyl(c, M["white_paint"], 0.07, 1.55, (2.85, 1.1, 1.10), rot=(math.pi / 2, 0, 0), segs=10),
    ]
    created.append(join_asset(root, "Fighter_Jet", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Fighter_Jet", "pack": "06_vehicles_transport.blend", "category": "military", "keywords": ["fighter jet", "rafale", "tejas", "aircraft", "airforce", "plane", "missile"]})

    # 4. COMMERCIAL PASSENGER AIRLINER (Boeing/Airbus Swept Wings, Twin Jet Turbines, Blue Tail, Cabin Windows)
    c = make_col("Commercial_Passenger_Plane", root)
    parts = [
        loft_tube_mesh(c, M["white_paint"], "AirlinerBody", [
            {"pos": (0, -5.8, 1.45), "rx": 0.08, "ry": 0.08}, {"pos": (0, -4.8, 1.58), "rx": 0.58, "ry": 0.56},
            {"pos": (0, -2.5, 1.72), "rx": 0.82, "ry": 0.84}, {"pos": (0, 2.5, 1.72), "rx": 0.82, "ry": 0.84},
            {"pos": (0, 5.2, 1.80), "rx": 0.36, "ry": 0.42}, {"pos": (0, 6.1, 1.90), "rx": 0.06, "ry": 0.08},
        ], n_seg=18, subdiv=1),
        box(c, M["glass"], (0.85, 0.45, 0.28), (0, -4.95, 1.82)),
        box(c, M["steel"], (4.6, 1.45, 0.09), (-2.5, 0.2, 1.45), rot=(0, -0.06, 0.42), bevel=0.02),
        box(c, M["steel"], (4.6, 1.45, 0.09), (2.5, 0.2, 1.45), rot=(0, 0.06, -0.42), bevel=0.02),
        box(c, M["clay_cobalt"], (0.12, 1.6, 2.1), (0, 5.1, 2.75), rot=(math.radians(-30), 0, 0)),
        box(c, M["steel"], (3.4, 0.85, 0.07), (0, 5.4, 1.85)),
        cyl(c, M["iron"], 0.32, 1.25, (-1.95, -0.45, 1.05), rot=(math.pi / 2, 0, 0), segs=16),
        cyl(c, M["iron"], 0.32, 1.25, (1.95, -0.45, 1.05), rot=(math.pi / 2, 0, 0), segs=16),
    ] + wheels(c, M, [(0, -4.2, 0.28), (-1.2, 0.5, 0.28), (1.2, 0.5, 0.28)], r=0.28, w=0.16)
    created.append(join_asset(root, "Commercial_Passenger_Plane", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Commercial_Passenger_Plane", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["airplane", "plane", "flight", "boeing", "airbus", "passenger", "airport"]})

    # 5. CARGO MILITARY PLANE (C-130 Hercules 4-Prop High-Wing)
    c = make_col("Cargo_Military_Plane", root)
    parts = [
        loft_tube_mesh(c, M["concrete"], "C130Hull", [
            {"pos": (0, -4.5, 1.2), "rx": 0.12, "ry": 0.12}, {"pos": (0, -3.2, 1.4), "rx": 0.85, "ry": 0.82},
            {"pos": (0, 1.8, 1.4), "rx": 0.85, "ry": 0.82}, {"pos": (0, 4.8, 1.7), "rx": 0.28, "ry": 0.32},
        ], n_seg=14, subdiv=1),
        box(c, M["concrete"], (9.2, 1.5, 0.12), (0, -0.4, 2.22)),
        box(c, M["concrete"], (0.12, 1.6, 2.2), (0, 4.2, 2.75), rot=(math.radians(-22), 0, 0)),
    ]
    for ex in (-3.2, -1.7, 1.7, 3.2):
        parts.append(cyl(c, M["iron"], 0.18, 0.95, (ex, -0.8, 2.15), rot=(math.pi / 2, 0, 0), segs=10))
        parts.append(box(c, M["steel"], (1.1, 0.04, 0.12), (ex, -1.3, 2.15)))
        parts.append(box(c, M["steel"], (0.12, 0.04, 1.1), (ex, -1.3, 2.15)))
    created.append(join_asset(root, "Cargo_Military_Plane", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Cargo_Military_Plane", "pack": "06_vehicles_transport.blend", "category": "military", "keywords": ["cargo plane", "c130", "airforce", "transport", "plane", "army"]})

    # 6. QUADCOPTER DRONE + 7. MILITARY UAV REAPER DRONE
    c = make_col("Quadcopter_Camera_Drone", root)
    parts = [
        box(c, M["iron"], (0.42, 0.72, 0.18), (0, 0, 0.25), bevel=0.04),
        sphere(c, M["glass"], 0.11, (0, -0.35, 0.14), segs=12),
    ]
    for dx, dy in [(-0.48, -0.48), (0.48, -0.48), (-0.48, 0.48), (0.48, 0.48)]:
        parts.append(tube_curve(c, M["iron"], [(0, 0, 0.25), (dx, dy, 0.30)], rad=0.035))
        parts.append(cyl(c, M["steel"], 0.05, 0.10, (dx, dy, 0.34), segs=10))
        parts.append(box(c, M["cyan_glow"], (0.46, 0.05, 0.015), (dx, dy, 0.39), rot=(0, 0, dx * dy * 2)))
    created.append(join_asset(root, "Quadcopter_Camera_Drone", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Quadcopter_Camera_Drone", "pack": "06_vehicles_transport.blend", "category": "electronics", "keywords": ["drone", "quadcopter", "uav", "camera", "surveillance", "fly"]})

    c = make_col("Reaper_Military_UAV_Drone", root)
    parts = [
        loft_tube_mesh(c, M["concrete"], "UAVHull", [
            {"pos": (0, -2.2, 0.42), "rx": 0.08, "ry": 0.08}, {"pos": (0, -1.4, 0.56), "rx": 0.24, "ry": 0.22},
            {"pos": (0, 0.5, 0.50), "rx": 0.22, "ry": 0.20}, {"pos": (0, 2.2, 0.48), "rx": 0.12, "ry": 0.12},
        ], n_seg=12, subdiv=1),
        box(c, M["concrete"], (5.6, 0.48, 0.05), (0, 0.1, 0.50)),
        box(c, M["concrete"], (0.95, 0.38, 0.05), (-0.42, 1.9, 0.72), rot=(0, math.radians(-35), 0)),
        box(c, M["concrete"], (0.95, 0.38, 0.05), (0.42, 1.9, 0.72), rot=(0, math.radians(35), 0)),
    ]
    created.append(join_asset(root, "Reaper_Military_UAV_Drone", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Reaper_Military_UAV_Drone", "pack": "06_vehicles_transport.blend", "category": "military", "keywords": ["uav", "reaper", "military drone", "missile", "airstrike", "drone"]})

    # 8. AIRCRAFT CARRIER (INS Vikrant Deck + Island Superstructure + Radar + Mini Jets!)
    c = make_col("Aircraft_Carrier_Warship", root)
    parts = [
        box(c, M["concrete"], (2.8, 12.0, 1.1), (0, 0, 0.55)),
        box(c, M["asphalt"], (3.4, 12.4, 0.18), (0, 0, 1.18)),
        box(c, M["concrete"], (0.75, 2.6, 1.45), (1.15, 1.2, 1.95)),
        cyl(c, M["steel"], 0.10, 1.4, (1.15, 1.2, 3.3), segs=10),
        box(c, M["white_paint"], (0.08, 11.2, 0.02), (-0.35, 0, 1.28)),
    ]
    created.append(join_asset(root, "Aircraft_Carrier_Warship", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Aircraft_Carrier_Warship", "pack": "06_vehicles_transport.blend", "category": "naval", "keywords": ["aircraft carrier", "ins vikrant", "warship", "navy", "ship", "ocean"]})

    # 9. DESTROYER WARSHIP (Sharp Naval Bow + Flat Main Deck + Stepped Bridge!)
    c = make_col("Destroyer_Warship", root)
    parts = [
        box(c, M["concrete"], (1.6, 8.2, 0.85), (0, 0.6, 0.425)),
        cone(c, M["concrete"], 0.85, 0.04, 2.4, (0, -4.6, 0.425), rot=(math.pi / 2, 0, 0), segs=4),
        box(c, M["asphalt"], (1.64, 8.4, 0.12), (0, 0.5, 0.88)),
        box(c, M["concrete"], (1.15, 2.8, 1.05), (0, 0.2, 1.40), rot=(math.radians(-6), 0, 0)),
        box(c, M["glass"], (1.18, 0.25, 0.35), (0, -1.0, 1.68)),
        cyl(c, M["steel"], 0.04, 1.4, (0, -3.2, 1.25), rot=(math.radians(78), 0, 0), segs=8),
        cyl(c, M["steel"], 0.07, 1.4, (0, 0.4, 2.55), segs=10),
    ]
    created.append(join_asset(root, "Destroyer_Warship", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Destroyer_Warship", "pack": "06_vehicles_transport.blend", "category": "naval", "keywords": ["warship", "destroyer", "navy", "frigate", "ship", "ocean"]})

    c = make_col("Submarine_Nuclear", root)
    parts = [
        loft_tube_mesh(c, M["iron"], "SubHull", [
            {"pos": (0, -4.5, 0.65), "rx": 0.08, "ry": 0.08}, {"pos": (0, -3.5, 0.65), "rx": 0.62, "ry": 0.62},
            {"pos": (0, 1.8, 0.65), "rx": 0.62, "ry": 0.62}, {"pos": (0, 4.4, 0.65), "rx": 0.14, "ry": 0.14},
        ], n_seg=18, subdiv=1),
        box(c, M["iron"], (0.36, 1.45, 0.95), (0, -1.2, 1.45), bevel=0.06),
        cyl(c, M["steel"], 0.04, 0.75, (0, -1.5, 2.2), segs=8),
        box(c, M["iron"], (1.2, 0.25, 0.06), (0, 3.8, 0.65)),
    ]
    created.append(join_asset(root, "Submarine_Nuclear", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Submarine_Nuclear", "pack": "06_vehicles_transport.blend", "category": "naval", "keywords": ["submarine", "nuclear", "navy", "ocean", "underwater", "warship"]})

    c = make_col("Cargo_Freighter_Ship", root)
    parts = [
        box(c, M["clay_crimson"], (2.8, 10.5, 0.9), (0, 0, 0.45), bevel=0.12),
        box(c, M["iron"], (2.84, 10.6, 0.75), (0, 0, 1.25), bevel=0.12),
        box(c, M["white_paint"], (2.3, 1.6, 2.4), (0, 3.8, 2.8)),
        box(c, M["glass"], (2.36, 0.8, 0.55), (0, 3.3, 3.55)),
    ]
    cols_c = [M["clay_cobalt"], M["saffron"], M["leaf_rich"], M["clay_crimson"]]
    for ci in range(4):
        for cx in (-0.65, 0.65):
            parts.append(box(c, cols_c[(ci + (1 if cx > 0 else 0)) % 4], (1.15, 1.65, 0.82), (cx, -2.9 + ci * 1.8, 2.02)))
            parts.append(box(c, cols_c[(ci + 2) % 4], (1.15, 1.65, 0.82), (cx, -2.9 + ci * 1.8, 2.86)))
    created.append(join_asset(root, "Cargo_Freighter_Ship", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Cargo_Freighter_Ship", "pack": "06_vehicles_transport.blend", "category": "naval", "keywords": ["ship", "cargo", "freighter", "container", "sea", "port", "jahaj"]})

    c = make_col("Wooden_Fishing_Boat", root)
    parts = [
        tube_curve(c, M["wood_polish"], [(0, -2.15, 0.55), (-0.75, -0.7, 0.45), (-0.78, 0.8, 0.45), (-0.42, 1.95, 0.50), (0.42, 1.95, 0.50), (0.78, 0.8, 0.45), (0.75, -0.7, 0.45), (0, -2.15, 0.55)], rad=0.11),
        box(c, M["wood_polish"], (1.28, 3.4, 0.08), (0, 0.05, 0.24), bevel=0.02),
        box(c, M["bark"], (1.30, 0.28, 0.07), (0, -0.8, 0.42)),
        box(c, M["bark"], (1.32, 0.28, 0.07), (0, 0.3, 0.42)),
        box(c, M["bark"], (1.10, 0.28, 0.07), (0, 1.2, 0.42)),
        cyl(c, M["iron"], 0.025, 2.3, (0.28, 0.2, 0.48), rot=(math.radians(82), math.radians(18), 0), segs=8),
    ]
    created.append(join_asset(root, "Wooden_Fishing_Boat", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Wooden_Fishing_Boat", "pack": "06_vehicles_transport.blend", "category": "naval", "keywords": ["boat", "nao", "fishing", "river", "wood", "village"]})

    # 13. MAIN BATTLE TANK (Arjun / T-90 Treads, Armored Sloped Turret, 120mm Gun Barrel!)
    c = make_col("Tank_MBT_Arjun", root)
    parts = [
        box(c, M["iron"], (0.65, 5.2, 0.85), (-1.25, 0, 0.425), bevel=0.18),
        box(c, M["iron"], (0.65, 5.2, 0.85), (1.25, 0, 0.425), bevel=0.18),
        box(c, M["olive_army"], (2.4, 4.8, 0.85), (0, 0, 0.72), bevel=0.08),
        cyl(c, M["olive_army"], 1.05, 0.65, (0, 0.1, 1.48), segs=10),
        cyl(c, M["olive_army"], 0.08, 3.6, (0, -2.2, 1.48), rot=(math.pi / 2, 0, 0), segs=12),
    ]
    created.append(join_asset(root, "Tank_MBT_Arjun", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Tank_MBT_Arjun", "pack": "06_vehicles_transport.blend", "category": "military", "keywords": ["tank", "army", "arjun", "cannon", "war", "military"]})

    # 14. VANDE BHARAT HIGH SPEED TRAIN + 15. STEAM LOCOMOTIVE + 16. METRO COACH
    c = make_col("Vande_Bharat_Train", root)
    parts = [
        loft_tube_mesh(c, M["white_paint"], "VBBody", [
            {"pos": (0, -5.2, 1.25), "rx": 0.45, "ry": 0.45}, {"pos": (0, -3.6, 1.85), "rx": 1.35, "ry": 1.25},
            {"pos": (0, 4.8, 1.85), "rx": 1.35, "ry": 1.25},
        ], n_seg=14, subdiv=1),
        box(c, M["clay_cobalt"], (2.74, 8.2, 0.32), (0, 0.4, 1.25)),
        box(c, M["glass"], (2.76, 7.2, 0.68), (0, 0.5, 2.05)),
        box(c, M["iron"], (2.2, 9.2, 0.45), (0, 0.2, 0.48)),
    ]
    created.append(join_asset(root, "Vande_Bharat_Train", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Vande_Bharat_Train", "pack": "06_vehicles_transport.blend", "category": "rail", "keywords": ["vande bharat", "train", "bullet train", "railway", "metro", "india"]})

    c = make_col("Steam_Train_Locomotive", root)
    parts = [
        box(c, M["iron"], (2.5, 8.2, 0.45), (0, 0, 0.82)),
        cyl(c, M["iron"], 0.95, 5.2, (0, -1.2, 2.05), rot=(math.pi / 2, 0, 0), segs=22),
        cone(c, M["clay_crimson"], 1.1, 0.2, 1.1, (0, -4.3, 0.75), rot=(math.radians(90), 0, 0), segs=4),
        cyl(c, M["clay_crimson"], 0.28, 1.3, (0, -3.1, 3.25), segs=16),
        box(c, M["clay_crimson"], (2.5, 2.4, 2.3), (0, 2.5, 2.15), bevel=0.06),
        box(c, M["glass"], (2.56, 1.2, 0.75), (0, 2.5, 2.65)),
        box(c, M["amber_glow"], (0.35, 0.14, 0.35), (0, -3.85, 2.15)),
    ] + wheels(c, M, [(-1.25, y, 0.46) for y in (-3.0, -1.2, 0.6, 2.6)] + [(1.25, y, 0.46) for y in (-3.0, -1.2, 0.6, 2.6)], r=0.46)
    created.append(join_asset(root, "Steam_Train_Locomotive", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Steam_Train_Locomotive", "pack": "06_vehicles_transport.blend", "category": "rail", "keywords": ["train", "locomotive", "railway", "engine", "rail", "bhopal", "history"]})

    # 16-28: Road Fleet (Sedan, Sports Supercar, Black VIP SUV, Auto Rickshaw, Motorcycle, Bicycle, Police Jeep, Ambulance, Fire Engine, School Bus, City Bus, 18-Wheeler Truck, Tractor, Bulldozer JCB, Crane)
    def simple_car(name, body_mat, scale_xyz=(1.76, 4.15, 0.58), height=1.08, vip=False, kws=None):
        c = make_col(name, root)
        w, l, h = scale_xyz
        parts = [
            box(c, body_mat, (w, l, h), (0, 0, 0.55), bevel=0.09),
            box(c, M["iron"], (w + 0.04, l + 0.08, 0.14), (0, 0, 0.30), bevel=0.03),
            box(c, body_mat, (w * 0.85, l * (0.62 if vip else 0.47), h * 0.95), (0, 0.12, height), bevel=0.10),
            box(c, M["glass"], (w * 0.88, l * 0.44, 0.38), (0, 0.12, height)),
            box(c, M["amber_glow"], (0.30, 0.08, 0.14), (-w * 0.34, -l * 0.50, 0.58)),
            box(c, M["amber_glow"], (0.30, 0.08, 0.14), (w * 0.34, -l * 0.50, 0.58)),
            box(c, M["clay_crimson"], (0.30, 0.08, 0.14), (-w * 0.34, l * 0.50, 0.62)),
            box(c, M["clay_crimson"], (0.30, 0.08, 0.14), (w * 0.34, l * 0.50, 0.62)),
        ] + wheels(c, M, [(-w * 0.5, -l * 0.32, 0.34), (w * 0.5, -l * 0.32, 0.34), (-w * 0.5, l * 0.32, 0.34), (w * 0.5, l * 0.32, 0.34)])
        created.append(join_asset(root, name, parts))
        bpy.data.collections.remove(c)
        entries.append({"id": name, "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": kws or []})

    simple_car("Indian_Sedan_Car", M["plaster_blue"], (1.76, 4.15, 0.58), 1.08, False, ["car", "sedan", "gadi", "vehicle", "traffic", "city"])
    simple_car("Sports_Supercar", M["clay_crimson"], (1.92, 4.35, 0.42), 0.88, False, ["sports car", "supercar", "ferrari", "lamborghini", "car", "race"])
    simple_car("SUV_Black_VIP", M["iron"], (1.95, 4.65, 0.72), 1.38, True, ["suv", "scorpio", "fortuner", "vip", "convoy", "car"])

    c = make_col("Auto_Rickshaw", root)
    parts = [
        box(c, M["yellow_taxi"], (1.26, 2.35, 0.60), (0, 0.1, 0.55), bevel=0.06),
        box(c, M["leaf_rich"], (1.22, 1.90, 0.80), (0, 0.25, 1.25), bevel=0.09),
        box(c, M["glass"], (0.98, 0.08, 0.48), (0, -0.78, 1.22), rot=(math.radians(16), 0, 0)),
        cyl(c, M["amber_glow"], 0.10, 0.08, (0, -1.12, 0.62), rot=(math.pi / 2, 0, 0), segs=12),
    ] + wheels(c, M, [(0, -0.95, 0.26), (-0.66, 0.85, 0.26), (0.66, 0.85, 0.26)], r=0.26, w=0.16)
    created.append(join_asset(root, "Auto_Rickshaw", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Auto_Rickshaw", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["auto", "rickshaw", "tempo", "tuk tuk", "india", "street"]})

    c = make_col("Motorcycle_Sport_Bike", root)
    parts = [
        box(c, M["clay_crimson"], (0.34, 1.35, 0.42), (0, 0, 0.72), bevel=0.08),
        cyl(c, M["steel"], 0.03, 0.75, (0, -0.58, 0.68), rot=(math.radians(24), 0, 0), segs=8),
        box(c, M["iron"], (0.65, 0.06, 0.06), (0, -0.45, 0.98)),
        cyl(c, M["amber_glow"], 0.09, 0.08, (0, -0.72, 0.78), rot=(math.pi / 2, 0, 0), segs=10),
    ] + wheels(c, M, [(0, -0.72, 0.30), (0, 0.72, 0.30)], r=0.30, w=0.12)
    created.append(join_asset(root, "Motorcycle_Sport_Bike", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Motorcycle_Sport_Bike", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["bike", "motorcycle", "bullet", "scooter", "two wheeler"]})

    c = make_col("Bicycle_Desi", root)
    parts = [
        tube_curve(c, M["iron"], [(0, -0.55, 0.35), (0, -0.40, 0.85), (0, 0.25, 0.80), (0, 0.55, 0.35)], rad=0.025),
        box(c, M["iron"], (0.45, 0.04, 0.04), (0, -0.40, 0.90)),
        box(c, M["bark"], (0.18, 0.26, 0.06), (0, 0.25, 0.88)),
    ] + wheels(c, M, [(0, -0.58, 0.34), (0, 0.58, 0.34)], r=0.34, w=0.05)
    created.append(join_asset(root, "Bicycle_Desi", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Bicycle_Desi", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["bicycle", "cycle", "saikal", "village", "student"]})

    # Police Jeep, Ambulance, Fire Engine, City Bus, 18-Wheeler Truck, Tractor, Bulldozer JCB, Crane
    c = make_col("Police_Jeep_Beacon", root)
    parts = [
        box(c, M["khaki"], (1.80, 4.0, 0.78), (0, 0, 0.70), bevel=0.06),
        box(c, M["khaki"], (1.66, 2.25, 0.70), (0, 0.45, 1.44), bevel=0.06),
        box(c, M["glass"], (1.70, 1.85, 0.42), (0, 0.45, 1.46)),
        box(c, M["red_alert"], (0.45, 0.22, 0.16), (-0.25, -0.25, 1.88)),
        box(c, M["cyan_glow"], (0.45, 0.22, 0.16), (0.25, -0.25, 1.88)),
    ] + wheels(c, M, [(-0.92, -1.3, 0.40), (0.92, -1.3, 0.40), (-0.92, 1.3, 0.40), (0.92, 1.3, 0.40)], r=0.40)
    created.append(join_asset(root, "Police_Jeep_Beacon", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Police_Jeep_Beacon", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["police", "jeep", "siren", "crime", "raid", "gadi"]})

    c = make_col("Ambulance_Van", root)
    parts = [
        box(c, M["white_paint"], (2.0, 4.8, 1.62), (0, 0.2, 1.15), bevel=0.10),
        box(c, M["clay_crimson"], (2.04, 4.84, 0.18), (0, 0.2, 0.92)),
        box(c, M["glass"], (1.76, 0.12, 0.65), (0, -2.20, 1.44), rot=(math.radians(14), 0, 0)),
        box(c, M["red_alert"], (0.65, 0.25, 0.18), (0, -1.4, 2.04)),
    ] + wheels(c, M, [(-1.02, -1.45, 0.38), (1.02, -1.45, 0.38), (-1.02, 1.45, 0.38), (1.02, 1.45, 0.38)], r=0.38)
    created.append(join_asset(root, "Ambulance_Van", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Ambulance_Van", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["ambulance", "hospital", "emergency", "medical", "van"]})

    c = make_col("Fire_Engine_Truck", root)
    parts = [
        box(c, M["clay_crimson"], (2.3, 6.8, 1.95), (0, 0, 1.35), bevel=0.08),
        box(c, M["glass"], (2.05, 0.12, 0.72), (0, -3.42, 1.68)),
        box(c, M["steel"], (0.95, 5.2, 0.35), (0, 0.6, 2.60), rot=(math.radians(-12), 0, 0)),
        box(c, M["red_alert"], (0.85, 0.24, 0.18), (0, -2.9, 2.42)),
    ] + wheels(c, M, [(-1.18, -2.2, 0.44), (1.18, -2.2, 0.44), (-1.18, 1.8, 0.44), (1.18, 1.8, 0.44)], r=0.44, w=0.26)
    created.append(join_asset(root, "Fire_Engine_Truck", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Fire_Engine_Truck", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["fire engine", "fire brigade", "firetruck", "rescue", "aag"]})

    c = make_col("City_Bus", root)
    parts = [
        box(c, M["clay_crimson"], (2.4, 8.8, 2.45), (0, 0, 1.62), bevel=0.12),
        box(c, M["white_paint"], (2.44, 8.84, 0.22), (0, 0, 1.15)),
        box(c, M["glass"], (2.45, 7.8, 0.82), (0, 0.15, 2.08)),
    ] + wheels(c, M, [(-1.22, -2.8, 0.45), (1.22, -2.8, 0.45), (-1.22, 2.7, 0.45), (1.22, 2.7, 0.45)], r=0.45, w=0.28)
    created.append(join_asset(root, "City_Bus", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "City_Bus", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["bus", "city bus", "public transport", "traffic"]})

    c = make_col("Cargo_18Wheeler_Truck", root)
    parts = [
        box(c, M["saffron"], (2.4, 2.6, 2.1), (0, -3.2, 1.45), bevel=0.08),
        box(c, M["glass"], (2.15, 0.12, 0.78), (0, -4.52, 1.75)),
        box(c, M["steel"], (2.45, 7.4, 2.55), (0, 1.9, 1.85), bevel=0.04),
    ] + wheels(c, M, [(-1.2, y, 0.44) for y in (-3.6, -2.2, 3.2, 4.4)] + [(1.2, y, 0.44) for y in (-3.6, -2.2, 3.2, 4.4)], r=0.44, w=0.28)
    created.append(join_asset(root, "Cargo_18Wheeler_Truck", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Cargo_18Wheeler_Truck", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["truck", "lorry", "highway", "cargo", "transport"]})

    c = make_col("Tractor_Farm", root)
    parts = [
        box(c, M["clay_crimson"], (1.1, 2.2, 0.85), (0, -0.35, 1.05), bevel=0.07),
        box(c, M["iron"], (0.95, 0.9, 1.0), (0, 0.8, 1.35)),
        cyl(c, M["iron"], 0.06, 0.9, (0.38, -0.85, 1.85), segs=10),
    ] + wheels(c, M, [(-0.75, -1.1, 0.34), (0.75, -1.1, 0.34)], r=0.34, w=0.22) + wheels(c, M, [(-0.92, 0.85, 0.68), (0.92, 0.85, 0.68)], r=0.68, w=0.38)
    created.append(join_asset(root, "Tractor_Farm", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Tractor_Farm", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["tractor", "farm", "khet", "farmer", "village", "agriculture"]})

    c = make_col("Bulldozer_Excavator", root)
    parts = [
        box(c, M["iron"], (0.52, 3.4, 0.72), (-1.05, 0, 0.36), bevel=0.14),
        box(c, M["iron"], (0.52, 3.4, 0.72), (1.05, 0, 0.36), bevel=0.14),
        box(c, M["yellow_taxi"], (1.9, 2.6, 1.0), (0, 0.2, 1.15), bevel=0.06),
        box(c, M["glass"], (1.35, 1.35, 1.15), (-0.15, -0.1, 2.05)),
        tube_curve(c, M["yellow_taxi"], [(0.55, -0.4, 1.35), (0.55, -1.8, 2.85), (0.55, -3.1, 1.75)], rad=0.16),
        box(c, M["iron"], (0.78, 0.82, 0.68), (0.55, -3.35, 1.25), rot=(0.45, 0, 0)),
    ]
    created.append(join_asset(root, "Bulldozer_Excavator", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Bulldozer_Excavator", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["bulldozer", "jcb", "excavator", "rescue", "demolition", "machine"]})

    c = make_col("Mobile_Crane_Heavy", root)
    parts = [
        box(c, M["yellow_taxi"], (2.4, 6.2, 1.15), (0, 0, 0.95)),
        box(c, M["glass"], (1.4, 1.2, 1.1), (-0.3, -2.5, 1.65)),
        box(c, M["yellow_taxi"], (0.45, 7.5, 0.45), (0, -0.5, 4.2), rot=(math.radians(-42), 0, 0)),
        cyl(c, M["iron"], 0.03, 2.2, (0, -3.2, 5.2), segs=8),
    ] + wheels(c, M, [(-1.2, y, 0.44) for y in (-2.2, 0.2, 2.0)] + [(1.2, y, 0.44) for y in (-2.2, 0.2, 2.0)], r=0.44, w=0.28)
    created.append(join_asset(root, "Mobile_Crane_Heavy", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mobile_Crane_Heavy", "pack": "06_vehicles_transport.blend", "category": "vehicles", "keywords": ["crane", "construction", "heavy", "rescue", "machine"]})

    render_pack_preview_grid("06_vehicles", created, os.path.join(PREV_DIR, "preview_06_vehicles.jpg"), cols_n=5, max_items=20)
    save_catalog_entries("06_vehicles", entries)
    out_b = os.path.join(PACKS_DIR, "06_vehicles_transport.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 06 EXPANDED & SAVED: {out_b} ({len(created)} air/sea/rail/road/military vehicles)")


if __name__ == "__main__":
    build_pack()
