"""Pack 12: Space, Science & Astronomy — 4K UV Earth Globe, Moon, Glowing Sun, ISRO LVM3 Rocket, Satellite, Spacecraft Capsule, Asteroid."""
import math
import os
import bpy
from vault_lib import (
    MAPS_DIR, PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset,
    box, cyl, cone, sphere, torus, set_inp, render_pack_preview_grid, save_catalog_entries
)


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack12_Space_Science")
    entries, created = [], []

    # 1. Earth Globe 4K (Mapped with our real world_albedo_4k.png!)
    c = make_col("Earth_Globe_3D_4K", root)
    m_earth = bpy.data.materials.new("Earth4KMat")
    m_earth.use_nodes = True
    ns, ls = m_earth.node_tree.nodes, m_earth.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Roughness", 0.42)
    te = ns.new("ShaderNodeTexImage")
    te.image = bpy.data.images.load(os.path.join(MAPS_DIR, "world_albedo_4k.png"), check_existing=True)
    ls.new(te.outputs["Color"], bs.inputs["Base Color"])
    e_sp = sphere(c, m_earth, 1.85, (0, 0, 1.95), segs=36)
    created.append(join_asset(root, "Earth_Globe_3D_4K", [e_sp]))
    bpy.data.collections.remove(c)
    entries.append({"id": "Earth_Globe_3D_4K", "pack": "12_space_science.blend", "category": "space", "keywords": ["earth", "globe", "planet", "prithvi", "world", "space"]})

    # 2. Moon Crater Sphere
    c = make_col("Moon_Crater_Sphere", root)
    parts = [sphere(c, M["concrete"], 1.25, (0, 0, 1.35), segs=28, displace=0.06)]
    created.append(join_asset(root, "Moon_Crater_Sphere", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Moon_Crater_Sphere", "pack": "12_space_science.blend", "category": "space", "keywords": ["moon", "chand", "chandrayaan", "lunar", "space"]})

    # 3. Sun Glowing Corona
    c = make_col("Sun_Glowing_Corona", root)
    parts = [sphere(c, M["amber_glow"], 1.45, (0, 0, 1.55), segs=28)]
    created.append(join_asset(root, "Sun_Glowing_Corona", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Sun_Glowing_Corona", "pack": "12_space_science.blend", "category": "space", "keywords": ["sun", "suraj", "solar", "star", "space"]})

    # 4. ISRO LVM3 / Chandrayaan Rocket
    c = make_col("Space_Rocket_ISRO", root)
    parts = [
        cyl(c, M["white_paint"], 0.42, 4.6, (0, 0, 2.5), segs=22),
        cone(c, M["saffron"], 0.44, 0.03, 1.25, (0, 0, 5.4), segs=22),
        cyl(c, M["white_paint"], 0.24, 3.0, (-0.72, 0, 1.7), segs=16),
        cyl(c, M["white_paint"], 0.24, 3.0, (0.72, 0, 1.7), segs=16),
        cone(c, M["iron"], 0.24, 0.02, 0.65, (-0.72, 0, 3.5), segs=16),
        cone(c, M["iron"], 0.24, 0.02, 0.65, (0.72, 0, 3.5), segs=16),
        cone(c, M["amber_glow"], 0.34, 0.04, 1.1, (0, 0, 0.1), rot=(math.pi, 0, 0), segs=14),
    ]
    created.append(join_asset(root, "Space_Rocket_ISRO", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Space_Rocket_ISRO", "pack": "12_space_science.blend", "category": "space", "keywords": ["rocket", "isro", "lvm3", "chandrayaan", "launch", "space"]})

    # 5. Satellite with Solar Wings (Starlink / Communication)
    c = make_col("Satellite_Solar_Wings", root)
    parts = [
        box(c, M["gold"], (0.65, 0.65, 0.85), (0, 0, 1.0)),
        cyl(c, M["white_paint"], 0.38, 0.14, (0, -0.45, 1.0), rot=(math.pi / 2, 0, 0), segs=18),
        box(c, M["clay_cobalt"], (2.4, 0.85, 0.04), (-1.65, 0, 1.0)),
        box(c, M["clay_cobalt"], (2.4, 0.85, 0.04), (1.65, 0, 1.0)),
    ]
    created.append(join_asset(root, "Satellite_Solar_Wings", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Satellite_Solar_Wings", "pack": "12_space_science.blend", "category": "space", "keywords": ["satellite", "starlink", "orbit", "communication", "space"]})

    # 6. Spacecraft Capsule (Orion / Gaganyaan)
    c = make_col("Spacecraft_Capsule", root)
    parts = [
        cyl(c, M["white_paint"], 0.65, 0.85, (0, 0, 0.65), segs=22),
        cone(c, M["steel"], 0.68, 0.25, 0.78, (0, 0, 1.46), segs=22),
        cone(c, M["iron"], 0.28, 0.45, 0.45, (0, 0, 0.05), segs=18),
    ]
    created.append(join_asset(root, "Spacecraft_Capsule", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Spacecraft_Capsule", "pack": "12_space_science.blend", "category": "space", "keywords": ["spacecraft", "capsule", "gaganyaan", "orion", "apollo", "space"]})

    # 7. Asteroid Crater Rock
    c = make_col("Asteroid_Crater_Rock", root)
    parts = [sphere(c, M["rock"], 1.15, (0, 0, 1.2), scale=(1.35, 0.92, 0.85), segs=20, displace=0.32)]
    created.append(join_asset(root, "Asteroid_Crater_Rock", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Asteroid_Crater_Rock", "pack": "12_space_science.blend", "category": "space", "keywords": ["asteroid", "meteor", "rock", "space", "impact"]})

    # 8. Mars Red Planet + 9. Saturn Ringed Planet + 10. ISS Space Station + 11. Pragyan Moon Rover + 12. DNA Helix 3D + 13. Black Hole Accretion
    c = make_col("Mars_Red_Planet", root)
    created.append(join_asset(root, "Mars_Red_Planet", [sphere(c, M["terracotta"], 1.35, (0, 0, 1.4), segs=28, displace=0.05)]))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mars_Red_Planet", "pack": "12_space_science.blend", "category": "space", "keywords": ["mars", "mangal", "planet", "red planet", "space"]})

    c = make_col("Saturn_Rings_Planet", root)
    parts = [
        sphere(c, M["sandstone_buff"], 1.15, (0, 0, 1.4), segs=28),
        torus(c, M["wheat"], 1.85, 0.22, (0, 0, 1.4), rot=(math.radians(22), math.radians(12), 0), segs=36),
    ]
    created.append(join_asset(root, "Saturn_Rings_Planet", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Saturn_Rings_Planet", "pack": "12_space_science.blend", "category": "space", "keywords": ["saturn", "shani", "rings", "planet", "space", "solar system"]})

    c = make_col("ISS_Space_Station", root)
    parts = [
        cyl(c, M["steel"], 0.14, 5.4, (0, 0, 1.2), rot=(0, math.pi / 2, 0), segs=12),
        cyl(c, M["white_paint"], 0.32, 2.2, (0, 0, 1.2), rot=(math.pi / 2, 0, 0), segs=16),
    ] + [box(c, M["clay_cobalt"], (0.65, 3.2, 0.04), (sx, 0, 1.2)) for sx in (-2.2, -1.3, 1.3, 2.2)]
    created.append(join_asset(root, "ISS_Space_Station", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "ISS_Space_Station", "pack": "12_space_science.blend", "category": "space", "keywords": ["iss", "space station", "orbit", "nasa", "spacecraft"]})

    c = make_col("Moon_Rover_Pragyan", root)
    parts = [
        box(c, M["gold"], (0.85, 0.95, 0.35), (0, 0, 0.42)),
        box(c, M["clay_cobalt"], (0.82, 0.72, 0.04), (0, 0.1, 0.65), rot=(math.radians(-18), 0, 0)),
        cyl(c, M["steel"], 0.04, 0.45, (0, -0.35, 0.78), segs=8),
        box(c, M["white_paint"], (0.22, 0.14, 0.12), (0, -0.35, 1.02)),
    ] + [cyl(c, M["iron"], 0.14, 0.12, (wx, wy, 0.14), rot=(0, math.pi / 2, 0), segs=14) for wx in (-0.5, 0.5) for wy in (-0.38, 0, 0.38)]
    created.append(join_asset(root, "Moon_Rover_Pragyan", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Moon_Rover_Pragyan", "pack": "12_space_science.blend", "category": "space", "keywords": ["rover", "pragyan", "chandrayaan", "isro", "moon", "mars"]})

    c = make_col("DNA_Double_Helix_3D", root)
    parts = []
    for di in range(16):
        z = 0.25 + di * 0.22
        ang = di * 0.42
        x1, y1 = math.cos(ang) * 0.45, math.sin(ang) * 0.45
        x2, y2 = -x1, -y1
        parts.append(sphere(c, M["cyan_glow"], 0.08, (x1, y1, z), segs=10))
        parts.append(sphere(c, M["clay_crimson"], 0.08, (x2, y2, z), segs=10))
        parts.append(cyl(c, M["white_paint"], 0.025, 0.90, (0, 0, z), rot=(math.pi / 2, 0, ang + 1.57), segs=8))
    created.append(join_asset(root, "DNA_Double_Helix_3D", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "DNA_Double_Helix_3D", "pack": "12_space_science.blend", "category": "science", "keywords": ["dna", "biology", "genetics", "helix", "science", "medical"]})

    render_pack_preview_grid("12_space", created, os.path.join(PREV_DIR, "preview_12_space.jpg"), cols_n=4, max_items=16)
    save_catalog_entries("12_space", entries)
    out_b = os.path.join(PACKS_DIR, "12_space_science.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 12 SAVED: {out_b} ({len(created)} space assets)")


if __name__ == "__main__":
    build_pack()
