"""Pack 03: Infrastructure — Roads, Streets, Railway, Brick Walls, Fences, Bricks, Gates & Bridges."""
import math
import os
import bpy
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset,
    box, cyl, cone, sphere, torus, tube_curve, render_pack_preview_grid, save_catalog_entries
)


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack03_Infrastructure")
    entries, created = [], []

    # 1. Asphalt Two-Lane Road (Sadak + Curbs + Dashed Lines)
    c = make_col("AsphaltTwoLaneRoad", root)
    parts = [
        box(c, M["asphalt"], (6.4, 10.0, 0.14), (0, 0, 0.07)),
        box(c, M["concrete"], (0.55, 10.0, 0.24), (-3.45, 0, 0.12)),
        box(c, M["concrete"], (0.55, 10.0, 0.24), (3.45, 0, 0.12)),
    ]
    for ly in (-3.6, -1.2, 1.2, 3.6):
        parts.append(box(c, M["white_paint"], (0.14, 1.1, 0.02), (0, ly, 0.15)))
    created.append(join_asset(root, "AsphaltTwoLaneRoad", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "AsphaltTwoLaneRoad", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["road", "sadak", "raste", "highway", "asphalt", "street"]})

    # 2. Cobblestone Heritage Street
    c = make_col("CobblestoneStreet", root)
    parts = [box(c, M["soil"], (4.8, 8.0, 0.10), (0, 0, 0.05))]
    for rx in range(-3, 4):
        for ry in range(-5, 6):
            parts.append(box(c, M["rock"], (0.55, 0.62, 0.08), (rx * 0.64, ry * 0.70, 0.11), bevel=0.02))
    created.append(join_asset(root, "CobblestoneStreet", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "CobblestoneStreet", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["cobblestone", "street", "gali", "raste", "vintage", "old road"]})

    # 3. Dirt Village Track (Kacha Rasta)
    c = make_col("DirtVillageTrack", root)
    parts = [
        box(c, M["soil"], (4.2, 9.0, 0.10), (0, 0, 0.05)),
        box(c, M["grass"], (1.2, 9.0, 0.12), (-2.6, 0, 0.06)),
        box(c, M["grass"], (1.2, 9.0, 0.12), (2.6, 0, 0.06)),
    ]
    created.append(join_asset(root, "DirtVillageTrack", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "DirtVillageTrack", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["dirt", "village", "track", "kacha rasta", "mud road"]})

    # 4. Railway Track Segment (Patri)
    c = make_col("RailwayTrackSegment", root)
    parts = [
        box(c, M["rock"], (3.4, 8.0, 0.18), (0, 0, 0.09)),
        box(c, M["steel"], (0.12, 8.0, 0.18), (-0.84, 0, 0.34)),
        box(c, M["steel"], (0.12, 8.0, 0.18), (0.84, 0, 0.34)),
    ]
    for ty in range(-7, 8):
        parts.append(box(c, M["wood_polish"], (2.5, 0.24, 0.14), (0, ty * 0.52, 0.20)))
    created.append(join_asset(root, "RailwayTrackSegment", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "RailwayTrackSegment", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["railway", "track", "patri", "train", "rail", "kakori"]})

    # 5. Red Brick Wall Section (Deewar + Pillar)
    c = make_col("RedBrickWallSection", root)
    parts = [
        box(c, M["concrete"], (5.2, 0.55, 0.22), (0, 0, 0.11)),
        box(c, M["brick"], (4.8, 0.34, 2.2), (0, 0, 1.3)),
        box(c, M["concrete"], (5.0, 0.44, 0.14), (0, 0, 2.45)),
        box(c, M["brick_old"], (0.62, 0.62, 2.65), (-2.4, 0, 1.35)),
        box(c, M["brick_old"], (0.62, 0.62, 2.65), (2.4, 0, 1.35)),
    ]
    created.append(join_asset(root, "RedBrickWallSection", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "RedBrickWallSection", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["wall", "deewar", "diware", "brick", "eent", "boundary"]})

    # 6. Old Plaster Compound Wall
    c = make_col("OldPlasterCompoundWall", root)
    parts = [
        box(c, M["plaster"], (5.4, 0.35, 2.1), (0, 0, 1.05)),
        box(c, M["terracotta"], (5.5, 0.48, 0.16), (0, 0, 2.18)),
        box(c, M["plaster"], (0.58, 0.58, 2.55), (-2.5, 0, 1.28)),
        box(c, M["plaster"], (0.58, 0.58, 2.55), (2.5, 0, 1.28)),
    ]
    created.append(join_asset(root, "OldPlasterCompoundWall", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "OldPlasterCompoundWall", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["wall", "compound", "deewar", "plaster", "boundary"]})

    # 7. Barbed Wire Security Fence (Border / Jail / Factory)
    c = make_col("BarbedWireSecurityFence", root)
    parts = []
    for px in (-2.4, -0.8, 0.8, 2.4):
        parts.append(cyl(c, M["steel"], 0.05, 2.4, (px, 0, 1.2), segs=10))
        parts.append(cyl(c, M["steel"], 0.04, 0.55, (px, -0.15, 2.55), rot=(math.radians(38), 0, 0), segs=8))
    for hz in (0.4, 0.8, 1.2, 1.6, 2.0, 2.55):
        parts.append(cyl(c, M["iron"], 0.015, 4.9, (0, 0 if hz < 2.2 else -0.25, hz), rot=(0, math.pi / 2, 0), segs=8))
    created.append(join_asset(root, "BarbedWireSecurityFence", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "BarbedWireSecurityFence", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["fence", "barbed wire", "border", "jail", "security", "factory"]})

    # 8. Prison Cell Bars Wall (Sariya / Jail)
    c = make_col("PrisonCellBarsWall", root)
    parts = [
        box(c, M["concrete"], (3.4, 0.35, 0.25), (0, 0, 0.12)),
        box(c, M["concrete"], (3.4, 0.35, 0.25), (0, 0, 2.85)),
        box(c, M["iron"], (3.2, 0.12, 0.12), (0, 0, 1.45)),
    ]
    for bx in range(-7, 8):
        parts.append(cyl(c, M["steel"], 0.032, 2.6, (bx * 0.20, 0, 1.5), segs=10))
    created.append(join_asset(root, "PrisonCellBarsWall", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "PrisonCellBarsWall", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["jail", "prison", "bars", "cell", "kaidi", "police"]})

    # 9. Stacked Brick Pile (Ite / Construction)
    c = make_col("StackedBrickPile", root)
    parts = []
    for layer in range(4):
        for r in range(3):
            for col_i in range(4):
                parts.append(box(c, M["brick"], (0.28, 0.14, 0.10), (-0.45 + col_i * 0.30, -0.16 + r * 0.16, 0.05 + layer * 0.11), bevel=0.008))
    created.append(join_asset(root, "StackedBrickPile", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "StackedBrickPile", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["bricks", "ite", "eent", "pile", "construction", "masonry"]})

    # 10. Iron Mansion Gate (Ornamental Spiked Double Gate)
    c = make_col("IronMansionGate", root)
    parts = [
        box(c, M["sandstone_buff"], (0.75, 0.75, 3.0), (-2.4, 0, 1.5)),
        box(c, M["sandstone_buff"], (0.75, 0.75, 3.0), (2.4, 0, 1.5)),
        sphere(c, M["gold"], 0.22, (-2.4, 0, 3.18), segs=12),
        sphere(c, M["gold"], 0.22, (2.4, 0, 3.18), segs=12),
        box(c, M["iron"], (4.0, 0.08, 0.12), (0, 0, 0.35)),
        box(c, M["iron"], (4.0, 0.08, 0.12), (0, 0, 2.05)),
    ]
    for gx in range(-9, 10):
        parts.append(cyl(c, M["iron"], 0.025, 2.1, (gx * 0.20, 0, 1.25), segs=8))
        parts.append(cone(c, M["gold"], 0.04, 0.004, 0.16, (gx * 0.20, 0, 2.38), segs=6))
    created.append(join_asset(root, "IronMansionGate", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "IronMansionGate", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["gate", "door", "darwaza", "mansion", "iron", "entrance"]})

    # 11. Factory Checkpost Gate + Guard Booth
    c = make_col("FactoryCheckpostGate", root)
    parts = [
        box(c, M["plaster"], (1.6, 1.6, 2.4), (-2.6, 0, 1.2)),
        box(c, M["glass"], (1.2, 0.14, 0.9), (-2.6, -0.78, 1.55)),
        box(c, M["iron"], (0.35, 0.35, 1.1), (-1.2, 0, 0.55)),
        cyl(c, M["red_alert"], 0.045, 3.6, (0.6, 0, 0.95), rot=(0, math.pi / 2, 0), segs=10),
    ]
    created.append(join_asset(root, "FactoryCheckpostGate", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "FactoryCheckpostGate", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["gate", "checkpost", "barrier", "factory", "security", "guard"]})

    # 12. Highway Flyover Bridge (Pul)
    c = make_col("HighwayFlyoverBridge", root)
    parts = [
        box(c, M["asphalt"], (5.2, 12.0, 0.36), (0, 0, 3.2)),
        box(c, M["concrete"], (0.28, 12.0, 0.75), (-2.5, 0, 3.72)),
        box(c, M["concrete"], (0.28, 12.0, 0.75), (2.5, 0, 3.72)),
        cyl(c, M["concrete"], 0.65, 3.1, (0, -3.5, 1.55), segs=18),
        cyl(c, M["concrete"], 0.65, 3.1, (0, 3.5, 1.55), segs=18),
    ]
    created.append(join_asset(root, "HighwayFlyoverBridge", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "HighwayFlyoverBridge", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["bridge", "pul", "flyover", "highway", "road"]})

    # 13. Suspension Cable Bridge (Sea Link / Golden Gate Style)
    c = make_col("Suspension_Cable_Bridge", root)
    parts = [
        box(c, M["asphalt"], (3.4, 14.0, 0.35), (0, 0, 2.2)),
        box(c, M["concrete"], (0.36, 0.36, 6.8), (-1.6, -2.5, 3.4)),
        box(c, M["concrete"], (0.36, 0.36, 6.8), (1.6, -2.5, 3.4)),
        box(c, M["concrete"], (3.6, 0.36, 0.45), (0, -2.5, 6.4)),
        box(c, M["concrete"], (0.36, 0.36, 6.8), (-1.6, 2.5, 3.4)),
        box(c, M["concrete"], (0.36, 0.36, 6.8), (1.6, 2.5, 3.4)),
        box(c, M["concrete"], (3.6, 0.36, 0.45), (0, 2.5, 6.4)),
    ]
    for cy_cab in (-2.5, 2.5):
        for cx in (-1.6, 1.6):
            for ty in (-6.5, -4.5, -0.5, 0.5, 4.5, 6.5):
                parts.append(tube_curve(c, M["steel"], [(cx, cy_cab, 6.5), (cx, ty, 2.35)], rad=0.035))
    created.append(join_asset(root, "Suspension_Cable_Bridge", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Suspension_Cable_Bridge", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["suspension bridge", "sea link", "mumbai", "golden gate", "bridge", "pul"]})

    # 14. Traffic Signal Crossroad Pole + 15. Elevated Concrete Water Tank + 16. High-Voltage Pylon + 17. Helipad + 18. Toll Plaza + 19. Market Stall + 20. Park Bench
    c = make_col("Traffic_Signal_Pole", root)
    parts = [
        cyl(c, M["iron"], 0.12, 4.6, (0, 0, 2.3), segs=12),
        cyl(c, M["iron"], 0.09, 2.6, (1.2, 0, 4.4), rot=(0, math.pi / 2, 0), segs=10),
        box(c, M["iron"], (0.38, 0.28, 1.05), (1.8, 0, 4.3)),
        sphere(c, M["red_alert"], 0.10, (1.8, -0.15, 4.62), segs=10),
        sphere(c, M["amber_glow"], 0.10, (1.8, -0.15, 4.30), segs=10),
        sphere(c, M["green_glow"], 0.10, (1.8, -0.15, 3.98), segs=10),
    ]
    created.append(join_asset(root, "Traffic_Signal_Pole", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Traffic_Signal_Pole", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["traffic light", "signal", "crossroad", "chowk", "road"]})

    c = make_col("Water_Tank_Overhead", root)
    parts = [
        cyl(c, M["concrete"], 1.85, 1.8, (0, 0, 6.2), segs=20),
        cone(c, M["concrete"], 1.90, 0.25, 0.75, (0, 0, 7.45), segs=20),
    ] + [cyl(c, M["concrete"], 0.16, 5.4, (math.cos(i * 1.05) * 1.35, math.sin(i * 1.05) * 1.35, 2.7), segs=10) for i in range(6)]
    created.append(join_asset(root, "Water_Tank_Overhead", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Water_Tank_Overhead", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["water tank", "pani ki tanki", "tower", "village", "town", "sholay"]})

    c = make_col("Transmission_Pylon_Tower", root)
    parts = [
        cone(c, M["steel"], 1.35, 0.28, 7.2, (0, 0, 3.6), segs=4, smooth=False),
        box(c, M["steel"], (3.4, 0.22, 0.18), (0, 0, 5.2)),
        box(c, M["steel"], (2.6, 0.22, 0.18), (0, 0, 6.4)),
    ]
    created.append(join_asset(root, "Transmission_Pylon_Tower", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Transmission_Pylon_Tower", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["pylon", "electricity", "tower", "power grid", "bijli", "khamba"]})

    c = make_col("Helipad_Concrete_Pad", root)
    parts = [
        cyl(c, M["asphalt"], 3.2, 0.18, (0, 0, 0.09), segs=28),
        torus(c, M["yellow_taxi"], 2.8, 0.08, (0, 0, 0.19), segs=28),
        box(c, M["yellow_taxi"], (0.35, 2.4, 0.04), (-0.75, 0, 0.19)),
        box(c, M["yellow_taxi"], (0.35, 2.4, 0.04), (0.75, 0, 0.19)),
        box(c, M["yellow_taxi"], (1.5, 0.35, 0.04), (0, 0, 0.19)),
    ]
    created.append(join_asset(root, "Helipad_Concrete_Pad", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Helipad_Concrete_Pad", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["helipad", "helicopter", "landing", "pad", "rooftop"]})

    c = make_col("Park_Wooden_Bench", root)
    parts = [
        box(c, M["wood_polish"], (1.8, 0.55, 0.07), (0, 0, 0.45)),
        box(c, M["wood_polish"], (1.8, 0.07, 0.52), (0, 0.26, 0.72)),
        box(c, M["iron"], (0.08, 0.52, 0.45), (-0.76, 0, 0.225)),
        box(c, M["iron"], (0.08, 0.52, 0.45), (0.76, 0, 0.225)),
    ]
    created.append(join_asset(root, "Park_Wooden_Bench", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Park_Wooden_Bench", "pack": "03_roads_walls_gates.blend", "category": "infrastructure", "keywords": ["bench", "park", "seat", "garden", "street"]})

    render_pack_preview_grid("03_infra", created, os.path.join(PREV_DIR, "preview_03_infra.jpg"), cols_n=5, max_items=20)
    save_catalog_entries("03_infra", entries)
    out_b = os.path.join(PACKS_DIR, "03_roads_walls_gates.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 03 SAVED: {out_b} ({len(created)} assets)")


if __name__ == "__main__":
    build_pack()
