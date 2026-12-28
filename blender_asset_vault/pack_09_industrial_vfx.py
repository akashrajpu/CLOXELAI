"""Pack 09: Industrial Engineering, Energy, Tanks, Flanged Valves, Cooling Towers, Nuclear Core, Gauges & VFX."""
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
    root = make_col("Pack09_Industrial_VFX")
    entries, created = [], []

    # 1. MIC Pressure Tank E-610 (Domed Caps + Weld Rings + Saddle Cradles + Manway Flange + Valves)
    c = make_col("MIC_Pressure_Tank_E610", root)
    parts = [
        cyl(c, M["rust"], 1.15, 4.2, (0, 0, 1.45), rot=(math.pi / 2, 0, 0), segs=28),
        sphere(c, M["rust"], 1.15, (0, -2.1, 1.45), segs=24),
        sphere(c, M["rust"], 1.15, (0, 2.1, 1.45), segs=24),
        box(c, M["concrete"], (2.0, 0.48, 1.1), (0, -1.2, 0.55)),
        box(c, M["concrete"], (2.0, 0.48, 1.1), (0, 1.2, 0.55)),
        cyl(c, M["steel"], 0.36, 0.42, (0, 0, 2.75), segs=18),  # Top Manway
        torus(c, M["red_alert"], 0.24, 0.04, (0, 0.6, 2.95), segs=16),  # Valve wheel
    ]
    for ry in (-1.4, 0.0, 1.4):
        parts.append(torus(c, M["iron"], 1.18, 0.045, (0, ry, 1.45), rot=(math.pi / 2, 0, 0), segs=28))
    created.append(join_asset(root, "MIC_Pressure_Tank_E610", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "MIC_Pressure_Tank_E610", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["tank", "pressure vessel", "bhopal", "e610", "chemical", "industrial"]})

    # 2. Flanged Pipe Elbow & Red Handwheel Valve
    c = make_col("Flanged_Pipe_Elbow_Valve", root)
    parts = [
        tube_curve(c, M["steel"], [(-1.4, 0, 0.8), (0, 0, 0.8), (0, 0, 2.0)], rad=0.18),
        cyl(c, M["iron"], 0.28, 0.08, (-1.4, 0, 0.8), rot=(0, math.pi / 2, 0), segs=18),
        cyl(c, M["iron"], 0.28, 0.08, (0, 0, 2.0), segs=18),
        cyl(c, M["iron"], 0.05, 0.38, (0, -0.25, 0.8), rot=(math.pi / 2, 0, 0), segs=10),
        torus(c, M["red_alert"], 0.24, 0.04, (0, -0.45, 0.8), rot=(math.pi / 2, 0, 0), segs=18),
    ]
    created.append(join_asset(root, "Flanged_Pipe_Elbow_Valve", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Flanged_Pipe_Elbow_Valve", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["pipe", "valve", "flange", "wheel", "plumbing", "plant"]})

    # 3. Industrial Cooling Tower (Hyperbolic Shell)
    c = make_col("Industrial_Cooling_Tower", root)
    parts = [
        cone(c, M["concrete"], 2.2, 1.35, 3.8, (0, 0, 1.9), segs=28),
        cone(c, M["concrete"], 1.35, 1.65, 2.2, (0, 0, 4.9), segs=28),
        sphere(c, M["white_paint"], 1.4, (0, 0, 6.4), scale=(1.1, 1.1, 0.65), segs=16, displace=0.25),
    ]
    created.append(join_asset(root, "Industrial_Cooling_Tower", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Industrial_Cooling_Tower", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["cooling tower", "power plant", "nuclear", "steam", "factory"]})

    # 4. Nuclear Reactor Cutaway (Animagraffs Translucent Shell + Fuel Rods)
    c = make_col("Nuclear_Reactor_Cutaway", root)
    parts = [
        cyl(c, M["steel"], 1.1, 0.45, (0, 0, 0.22), segs=24),
        cyl(c, M["xray_cyan"], 1.0, 2.8, (0, 0, 1.85), segs=24),
        sphere(c, M["xray_cyan"], 1.0, (0, 0, 3.25), segs=20),
    ]
    for rx in (-0.35, 0.0, 0.35):
        for ry in (-0.35, 0.0, 0.35):
            parts.append(cyl(c, M["red_alert"], 0.07, 2.1, (rx, ry, 1.65), segs=10))
    created.append(join_asset(root, "Nuclear_Reactor_Cutaway", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Nuclear_Reactor_Cutaway", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["reactor", "nuclear", "cutaway", "animagraffs", "energy", "core"]})

    # 5. Analog PSI Dial Gauge
    c = make_col("Analog_PSI_Dial_Gauge", root)
    parts = [
        cyl(c, M["bronze"], 0.62, 0.22, (0, 0, 0.7), rot=(math.pi / 2, 0, 0), segs=28),
        cyl(c, M["white_paint"], 0.54, 0.04, (0, -0.10, 0.7), rot=(math.pi / 2, 0, 0), segs=28),
        box(c, M["red_alert"], (0.04, 0.04, 0.42), (0.12, -0.13, 0.80), rot=(0, math.radians(-38), 0)),
        cyl(c, M["steel"], 0.08, 0.55, (0, 0, 0.15), segs=12),
    ]
    created.append(join_asset(root, "Analog_PSI_Dial_Gauge", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Analog_PSI_Dial_Gauge", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["gauge", "dial", "psi", "meter", "pressure", "clock"]})

    # 6. Solar Panel Array
    c = make_col("Solar_Panel_Array", root)
    parts = [
        cyl(c, M["steel"], 0.10, 1.4, (0, 0, 0.7), segs=10),
        box(c, M["steel"], (2.8, 1.6, 0.08), (0, 0, 1.42), rot=(math.radians(28), 0, 0)),
        box(c, M["clay_cobalt"], (2.65, 1.45, 0.10), (0, 0, 1.43), rot=(math.radians(28), 0, 0)),
    ]
    created.append(join_asset(root, "Solar_Panel_Array", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Solar_Panel_Array", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["solar panel", "renewable", "energy", "electricity", "green"]})

    # 7. Wind Turbine
    c = make_col("Wind_Turbine", root)
    parts = [
        cone(c, M["white_paint"], 0.35, 0.16, 6.2, (0, 0, 3.1), segs=18),
        box(c, M["white_paint"], (0.48, 1.1, 0.45), (0, 0.15, 6.25), bevel=0.06),
    ]
    for bi in range(3):
        ang = bi * 2 * math.pi / 3
        parts.append(cone(c, M["white_paint"], 0.16, 0.03, 2.5, (math.sin(ang) * 1.25, -0.45, 6.25 + math.cos(ang) * 1.25), rot=(0, -ang, 0), segs=8))
    created.append(join_asset(root, "Wind_Turbine", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Wind_Turbine", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["wind turbine", "windmill", "energy", "power"]})

    # 8. Radar Dish Communications
    c = make_col("Radar_Dish_Station", root)
    parts = [
        cone(c, M["concrete"], 0.8, 0.4, 1.4, (0, 0, 0.7), segs=14),
        sphere(c, M["white_paint"], 1.15, (0, -0.25, 2.0), scale=(1.0, 0.32, 1.0), rot=(math.radians(-30), 0, 0), segs=20),
        cyl(c, M["red_alert"], 0.04, 0.75, (0, -0.65, 2.25), rot=(math.radians(60), 0, 0), segs=8),
    ]
    created.append(join_asset(root, "Radar_Dish_Station", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Radar_Dish_Station", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["radar", "satellite", "dish", "starlink", "telecom", "military"]})

    # 9. Ballistic Missile Launcher
    c = make_col("Ballistic_Missile", root)
    parts = [
        box(c, M["concrete"], (2.4, 2.4, 0.25), (0, 0, 0.12)),
        cyl(c, M["white_paint"], 0.32, 3.8, (0, 0, 2.15), segs=18),
        cone(c, M["red_alert"], 0.32, 0.02, 0.95, (0, 0, 4.52), segs=18),
        sphere(c, M["amber_glow"], 0.28, (0, 0, 0.26), segs=12),
    ]
    created.append(join_asset(root, "Ballistic_Missile", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Ballistic_Missile", "pack": "09_industrial_vfx.blend", "category": "military", "keywords": ["missile", "rocket", "nuclear", "war", "weapon", "launch"]})

    # 10. Explosion Blast Plume
    c = make_col("Explosion_Blast_Plume", root)
    parts = [
        sphere(c, M["amber_glow"], 0.95, (0, 0, 0.9), segs=16, displace=0.22),
        sphere(c, M["red_alert"], 0.75, (0.5, -0.3, 1.4), segs=14, displace=0.18),
        sphere(c, M["iron"], 1.15, (-0.2, 0.2, 2.2), segs=16, displace=0.28),
    ]
    created.append(join_asset(root, "Explosion_Blast_Plume", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Explosion_Blast_Plume", "pack": "09_industrial_vfx.blend", "category": "vfx", "keywords": ["explosion", "blast", "fire", "smoke", "dhamaka", "bomb"]})

    # 11. 3D Pedestal Step Disc (PoH / Dhruv Solutions)
    c = make_col("Pedestal_Step_Disc", root)
    parts = [
        cyl(c, M["iron"], 1.15, 0.22, (0, 0, 0.11), segs=32),
        torus(c, M["cyan_glow"], 1.16, 0.035, (0, 0, 0.22), segs=32),
    ]
    created.append(join_asset(root, "Pedestal_Step_Disc", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Pedestal_Step_Disc", "pack": "09_industrial_vfx.blend", "category": "vfx", "keywords": ["pedestal", "disc", "step", "solution", "stage", "poh"]})

    # 12. Target Beacon Pin & Ring
    c = make_col("Target_Beacon_Pin", root)
    parts = [
        cone(c, M["red_alert"], 0.28, 0.01, 0.68, (0, 0, 0.42), rot=(math.pi, 0, 0), segs=18),
        sphere(c, M["red_alert"], 0.32, (0, 0, 0.92), segs=18),
        torus(c, M["amber_glow"], 0.85, 0.04, (0, 0, 0.06), segs=28),
    ]
    created.append(join_asset(root, "Target_Beacon_Pin", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Target_Beacon_Pin", "pack": "09_industrial_vfx.blend", "category": "vfx", "keywords": ["pin", "target", "beacon", "marker", "location", "map"]})

    # 13. Hydroelectric Dam Spillway + 14. Oil Rig Offshore Platform + 15. Factory Robot Arm + 16. Artillery Howitzer + 17. Dark Toxic Smoke Plume + 18. Fire Flame Cluster
    c = make_col("Hydroelectric_Dam_Spillway", root)
    parts = [
        box(c, M["concrete"], (10.5, 2.4, 3.8), (0, 0, 1.9), rot=(math.radians(-16), 0, 0)),
        box(c, M["water"], (10.0, 4.5, 2.8), (0, 2.8, 1.4)),
        box(c, M["water"], (1.4, 0.25, 3.6), (-2.2, -1.2, 1.8), rot=(math.radians(-20), 0, 0)),
        box(c, M["water"], (1.4, 0.25, 3.6), (2.2, -1.2, 1.8), rot=(math.radians(-20), 0, 0)),
    ]
    created.append(join_asset(root, "Hydroelectric_Dam_Spillway", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Hydroelectric_Dam_Spillway", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["dam", "bandh", "hydroelectric", "water", "spillway", "bhakra", "sardar sarovar"]})

    c = make_col("Oil_Rig_Platform", root)
    parts = [
        box(c, M["water"], (9.0, 9.0, 0.14), (0, 0, 0.07)),
        box(c, M["clay_crimson"], (5.2, 5.2, 0.65), (0, 0, 2.8)),
        cone(c, M["steel"], 0.85, 0.15, 3.8, (0, 0, 5.0), segs=4, smooth=False),
        box(c, M["amber_glow"], (0.35, 0.35, 0.45), (0, 0, 7.1)),
    ] + [cyl(c, M["iron"], 0.24, 2.8, (lx, ly, 1.4), segs=12) for lx in (-2.0, 2.0) for ly in (-2.0, 2.0)]
    created.append(join_asset(root, "Oil_Rig_Platform", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Oil_Rig_Platform", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["oil rig", "offshore", "petroleum", "drilling", "sea", "energy"]})

    c = make_col("Factory_Robot_Arm", root)
    parts = [
        cyl(c, M["iron"], 0.48, 0.28, (0, 0, 0.14), segs=18),
        tube_curve(c, M["saffron"], [(0, 0, 0.28), (0, 0.25, 1.25), (0, -0.55, 1.85), (0, -0.85, 1.45)], rad=0.14),
        box(c, M["steel"], (0.24, 0.18, 0.14), (0, -0.92, 1.38)),
    ]
    created.append(join_asset(root, "Factory_Robot_Arm", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Factory_Robot_Arm", "pack": "09_industrial_vfx.blend", "category": "industrial", "keywords": ["robot", "factory", "automation", "ai", "manufacturing", "arm"]})

    c = make_col("Artillery_Howitzer_Cannon", root)
    parts = [
        cyl(c, M["olive_army"], 0.52, 0.22, (-0.75, 0, 0.52), rot=(0, math.pi / 2, 0), segs=18),
        cyl(c, M["olive_army"], 0.52, 0.22, (0.75, 0, 0.52), rot=(0, math.pi / 2, 0), segs=18),
        cyl(c, M["olive_army"], 0.10, 3.6, (0, -1.1, 1.45), rot=(math.radians(66), 0, 0), segs=14),
        box(c, M["olive_army"], (0.25, 2.2, 0.18), (-0.45, 1.2, 0.35), rot=(0, 0, -0.3)),
        box(c, M["olive_army"], (0.25, 2.2, 0.18), (0.45, 1.2, 0.35), rot=(0, 0, 0.3)),
    ]
    created.append(join_asset(root, "Artillery_Howitzer_Cannon", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Artillery_Howitzer_Cannon", "pack": "09_industrial_vfx.blend", "category": "military", "keywords": ["cannon", "artillery", "howitzer", "bofors", "army", "war", "weapon"]})

    c = make_col("Fire_Flame_Cluster", root)
    parts = [
        cone(c, M["amber_glow"], 0.45, 0.03, 1.45, (0, 0, 0.72), segs=12),
        cone(c, M["red_alert"], 0.35, 0.03, 1.15, (-0.28, 0.12, 0.58), rot=(0, -0.18, 0), segs=10),
        cone(c, M["amber_glow"], 0.32, 0.03, 1.05, (0.26, -0.10, 0.52), rot=(0, 0.18, 0), segs=10),
    ]
    created.append(join_asset(root, "Fire_Flame_Cluster", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Fire_Flame_Cluster", "pack": "09_industrial_vfx.blend", "category": "vfx", "keywords": ["fire", "aag", "flame", "burning", "disaster", "vfx"]})

    c = make_col("Smoke_Plume_Cloud", root)
    parts = [
        sphere(c, M["iron"], 0.55, (0, 0, 0.55), segs=14, displace=0.18),
        sphere(c, M["iron"], 0.78, (0.22, -0.15, 1.35), segs=14, displace=0.22),
        sphere(c, M["concrete"], 1.05, (-0.15, 0.15, 2.35), segs=14, displace=0.28),
    ]
    created.append(join_asset(root, "Smoke_Plume_Cloud", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Smoke_Plume_Cloud", "pack": "09_industrial_vfx.blend", "category": "vfx", "keywords": ["smoke", "dhuan", "gas", "cloud", "pollution", "bhopal", "disaster"]})

    render_pack_preview_grid("09_industrial", created, os.path.join(PREV_DIR, "preview_09_industrial.jpg"), cols_n=5, max_items=20)
    save_catalog_entries("09_industrial", entries)
    out_b = os.path.join(PACKS_DIR, "09_industrial_vfx.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 09 SAVED: {out_b} ({len(created)} industrial/VFX assets)")


if __name__ == "__main__":
    build_pack()
