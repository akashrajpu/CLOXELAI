"""Pack 07: Interior Rooms & Props — Hospital Bed, ECG Monitor, Desk, Chair, Pinboard, Dossier, Charpai, Streetlamp, Crates, Barrels, Mic."""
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
    root = make_col("Pack07_Interiors_Props")
    entries, created = [], []

    # 1. Hospital Bed Metal + Mattress + Pillow
    c = make_col("Hospital_Bed_Metal", root)
    parts = [
        box(c, M["steel"], (1.05, 2.05, 0.08), (0, 0, 0.45)),
        box(c, M["white_paint"], (0.98, 1.96, 0.22), (0, 0, 0.60), bevel=0.04),
        box(c, M["plaster_blue"], (0.98, 1.35, 0.23), (0, 0.28, 0.61), bevel=0.03),
        box(c, M["white_paint"], (0.62, 0.36, 0.14), (0, -0.75, 0.76), bevel=0.05),
        box(c, M["steel"], (1.05, 0.06, 0.95), (0, -1.0, 0.52)),
        box(c, M["steel"], (1.05, 0.06, 0.72), (0, 1.0, 0.40)),
    ]
    for lx in (-0.48, 0.48):
        for ly in (-0.98, 0.98):
            parts.append(cyl(c, M["steel"], 0.03, 0.45, (lx, ly, 0.22), segs=8))
    created.append(join_asset(root, "Hospital_Bed_Metal", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Hospital_Bed_Metal", "pack": "07_interiors_props.blend", "category": "props_hospital", "keywords": ["hospital bed", "patient", "aspatal", "clinic", "bed"]})

    # 2. ECG Heart Monitor + Stand
    c = make_col("ECG_Heart_Monitor", root)
    parts = [
        cyl(c, M["steel"], 0.26, 0.06, (0, 0, 0.03), segs=16),
        cyl(c, M["steel"], 0.03, 1.25, (0, 0, 0.65), segs=12),
        box(c, M["white_paint"], (0.42, 0.22, 0.34), (0, 0, 1.38), bevel=0.02),
        box(c, M["iron"], (0.34, 0.04, 0.24), (0, -0.10, 1.40)),
        tube_curve(c, M["green_glow"], [(-0.14, -0.12, 1.40), (-0.06, -0.12, 1.40), (-0.02, -0.12, 1.48), (0.02, -0.12, 1.32), (0.06, -0.12, 1.40), (0.14, -0.12, 1.40)], rad=0.008),
    ]
    created.append(join_asset(root, "ECG_Heart_Monitor", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "ECG_Heart_Monitor", "pack": "07_interiors_props.blend", "category": "props_hospital", "keywords": ["ecg", "heart monitor", "hospital", "pulse", "icu", "medical"]})

    # 3. IV Drip Stand
    c = make_col("IV_Drip_Stand", root)
    parts = [
        cyl(c, M["steel"], 0.24, 0.05, (0, 0, 0.025), segs=14),
        cyl(c, M["steel"], 0.022, 1.85, (0, 0, 0.95), segs=10),
        box(c, M["glass"], (0.12, 0.08, 0.24), (0.12, 0, 1.68), bevel=0.02),
    ]
    created.append(join_asset(root, "IV_Drip_Stand", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "IV_Drip_Stand", "pack": "07_interiors_props.blend", "category": "props_hospital", "keywords": ["iv drip", "saline", "hospital", "medical"]})

    # 4. Executive Office Wooden Desk + Lamp + Files
    c = make_col("Executive_Wooden_Desk", root)
    parts = [
        box(c, M["wood_polish"], (1.65, 0.85, 0.08), (0, 0, 0.76), bevel=0.015),
        box(c, M["wood_polish"], (0.45, 0.78, 0.72), (-0.56, 0, 0.36)),
        box(c, M["wood_polish"], (0.45, 0.78, 0.72), (0.56, 0, 0.36)),
        box(c, M["sandstone_buff"], (0.32, 0.42, 0.03), (-0.15, -0.10, 0.82), rot=(0, 0, 0.12)),
        box(c, M["red_alert"], (0.28, 0.38, 0.03), (0.24, 0.05, 0.82), rot=(0, 0, -0.2)),
    ]
    created.append(join_asset(root, "Executive_Wooden_Desk", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Executive_Wooden_Desk", "pack": "07_interiors_props.blend", "category": "props_office", "keywords": ["desk", "table", "office", "interrogation", "boss", "judge"]})

    # 5. Office Swivel Chair
    c = make_col("Office_Swivel_Chair", root)
    parts = [
        cyl(c, M["iron"], 0.28, 0.06, (0, 0, 0.06), segs=12),
        cyl(c, M["steel"], 0.04, 0.40, (0, 0, 0.25), segs=10),
        box(c, M["buffalo_dark"], (0.52, 0.50, 0.10), (0, 0, 0.48), bevel=0.03),
        box(c, M["buffalo_dark"], (0.48, 0.10, 0.62), (0, 0.22, 0.82), bevel=0.03),
    ]
    created.append(join_asset(root, "Office_Swivel_Chair", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Office_Swivel_Chair", "pack": "07_interiors_props.blend", "category": "props_office", "keywords": ["chair", "kursi", "office", "seat"]})

    # 6. Detective Investigation Pinboard (Cork + Polaroids + Red Threads)
    c = make_col("Pinboard_Cork_Strings", root)
    parts = [
        box(c, M["wood_polish"], (2.2, 0.10, 1.4), (0, 0, 1.5)),
        box(c, M["mud_wall"], (2.05, 0.12, 1.25), (0, -0.01, 1.5)),
        box(c, M["white_paint"], (0.34, 0.03, 0.42), (-0.55, -0.08, 1.65), rot=(0, 0.08, 0)),
        box(c, M["white_paint"], (0.34, 0.03, 0.42), (0.05, -0.08, 1.75), rot=(0, -0.06, 0)),
        box(c, M["white_paint"], (0.36, 0.03, 0.44), (0.58, -0.08, 1.40), rot=(0, 0.10, 0)),
        tube_curve(c, M["red_alert"], [(-0.55, -0.10, 1.65), (0.05, -0.10, 1.75), (0.58, -0.10, 1.40)], rad=0.008),
    ]
    created.append(join_asset(root, "Pinboard_Cork_Strings", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Pinboard_Cork_Strings", "pack": "07_interiors_props.blend", "category": "props_office", "keywords": ["pinboard", "conspiracy", "crime", "investigation", "detective", "evidence", "cbi"]})

    # 7. Hanging Tungsten Interrogation Lamp
    c = make_col("Hanging_Tungsten_Lamp", root)
    parts = [
        cyl(c, M["iron"], 0.015, 0.85, (0, 0, 2.2), segs=8),
        cone(c, M["iron"], 0.28, 0.06, 0.22, (0, 0, 1.72), segs=18),
        sphere(c, M["amber_glow"], 0.07, (0, 0, 1.62), segs=12),
    ]
    created.append(join_asset(root, "Hanging_Tungsten_Lamp", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Hanging_Tungsten_Lamp", "pack": "07_interiors_props.blend", "category": "props_office", "keywords": ["lamp", "interrogation", "bulb", "light", "noir"]})

    # 8. Streetlamp Sodium (Road Light)
    c = make_col("Streetlamp_Sodium", root)
    parts = [
        cyl(c, M["iron"], 0.07, 4.8, (0, 0, 2.4), segs=12),
        tube_curve(c, M["iron"], [(0, 0, 4.7), (0.5, 0, 4.95), (1.0, 0, 4.88)], rad=0.045),
        box(c, M["amber_glow"], (0.36, 0.18, 0.09), (1.05, 0, 4.84)),
    ]
    created.append(join_asset(root, "Streetlamp_Sodium", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Streetlamp_Sodium", "pack": "07_interiors_props.blend", "category": "props_street", "keywords": ["streetlamp", "light", "khamba", "road", "night"]})

    # 9. Charpai Village Cot (Khatiya)
    c = make_col("Charpai_Cot", root)
    parts = [
        box(c, M["wood_polish"], (0.08, 1.9, 0.08), (-0.48, 0, 0.44)),
        box(c, M["wood_polish"], (0.08, 1.9, 0.08), (0.48, 0, 0.44)),
        box(c, M["wood_polish"], (1.0, 0.08, 0.08), (0, -0.92, 0.44)),
        box(c, M["wood_polish"], (1.0, 0.08, 0.08), (0, 0.92, 0.44)),
        box(c, M["thatch"], (0.90, 1.76, 0.05), (0, 0, 0.44)),
    ]
    for lx in (-0.48, 0.48):
        for ly in (-0.92, 0.92):
            parts.append(cyl(c, M["wood_polish"], 0.045, 0.44, (lx, ly, 0.22), segs=8))
    created.append(join_asset(root, "Charpai_Cot", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Charpai_Cot", "pack": "07_interiors_props.blend", "category": "props_village", "keywords": ["charpai", "khatiya", "cot", "bed", "village", "india"]})

    # 10. Wooden Crates & Oil Drum Barrel
    c = make_col("Wood_Crate_Stack", root)
    parts = [
        box(c, M["wood_polish"], (0.85, 0.85, 0.85), (0, 0, 0.425), bevel=0.02),
        box(c, M["wood_polish"], (0.65, 0.65, 0.65), (0.08, -0.05, 1.18), rot=(0, 0, 0.35), bevel=0.02),
        cyl(c, M["red_alert"], 0.32, 0.92, (0.95, 0.15, 0.46), segs=18),
    ]
    created.append(join_asset(root, "Wood_Crate_Stack", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Wood_Crate_Stack", "pack": "07_interiors_props.blend", "category": "props_street", "keywords": ["crate", "box", "barrel", "drum", "warehouse", "dock"]})

    # 11. Clay Matka Pot
    c = make_col("Clay_Matka_Pot", root)
    parts = [
        sphere(c, M["terracotta"], 0.26, (0, 0, 0.24), scale=(1.0, 1.0, 0.92), segs=18),
        cyl(c, M["terracotta"], 0.10, 0.12, (0, 0, 0.48), segs=16),
    ]
    created.append(join_asset(root, "Clay_Matka_Pot", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Clay_Matka_Pot", "pack": "07_interiors_props.blend", "category": "props_village", "keywords": ["matka", "pot", "ghada", "water", "clay", "village"]})

    # 12. CCTV Security Camera
    c = make_col("CCTV_Security_Camera", root)
    parts = [
        box(c, M["iron"], (0.14, 0.08, 0.22), (0, 0.25, 0.22)),
        cyl(c, M["iron"], 0.03, 0.35, (0, 0.08, 0.22), rot=(math.pi / 2, 0, 0), segs=10),
        box(c, M["white_paint"], (0.16, 0.42, 0.15), (0, -0.14, 0.22), rot=(math.radians(-18), 0, 0), bevel=0.02),
        cyl(c, M["red_alert"], 0.05, 0.06, (0, -0.35, 0.15), rot=(math.radians(72), 0, 0), segs=12),
    ]
    created.append(join_asset(root, "CCTV_Security_Camera", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "CCTV_Security_Camera", "pack": "07_interiors_props.blend", "category": "props_office", "keywords": ["cctv", "camera", "surveillance", "security", "heist", "fern"]})

    # 13. Courtroom Judge Bench & Gavel + 14. Server Rack + 15. Bank Gold Vault + 16. Lab Microscope + 17. Classroom Desk + 18. Wheelchair + 19. Stretcher + 20. Whiteboard
    c = make_col("Courtroom_Judge_Bench", root)
    parts = [
        box(c, M["wood_polish"], (3.4, 1.3, 1.25), (0, 0, 0.625), bevel=0.04),
        box(c, M["wood_polish"], (1.2, 0.45, 0.95), (0, 0.8, 0.95), bevel=0.03),
        cyl(c, M["wood_polish"], 0.04, 0.28, (0.7, -0.35, 1.32), rot=(0, 1.4, 0.3), segs=10),
        cyl(c, M["wood_polish"], 0.06, 0.14, (0.82, -0.35, 1.34), rot=(math.pi / 2, 0, 0), segs=12),
    ]
    created.append(join_asset(root, "Courtroom_Judge_Bench", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Courtroom_Judge_Bench", "pack": "07_interiors_props.blend", "category": "props_office", "keywords": ["court", "judge", "bench", "gavel", "adalat", "law", "trial"]})

    c = make_col("Server_Rack_DataCenter", root)
    parts = [
        box(c, M["iron"], (0.85, 1.0, 2.2), (0, 0, 1.1)),
    ] + [box(c, M["cyan_glow"] if i % 2 == 0 else M["green_glow"], (0.68, 0.04, 0.04), (0, -0.51, 0.35 + i * 0.22)) for i in range(8)]
    created.append(join_asset(root, "Server_Rack_DataCenter", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Server_Rack_DataCenter", "pack": "07_interiors_props.blend", "category": "electronics", "keywords": ["server", "data center", "ai", "cyber", "computer", "rack"]})

    c = make_col("Safe_Vault_Door_Gold", root)
    parts = [
        box(c, M["steel"], (1.8, 0.8, 2.1), (0, 0, 1.05), bevel=0.05),
        cyl(c, M["iron"], 0.65, 0.24, (0, -0.45, 1.05), rot=(math.pi / 2, 0, 0), segs=24),
        torus(c, M["gold"], 0.32, 0.04, (0, -0.60, 1.05), rot=(math.pi / 2, 0, 0), segs=18),
    ]
    created.append(join_asset(root, "Safe_Vault_Door_Gold", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Safe_Vault_Door_Gold", "pack": "07_interiors_props.blend", "category": "props_office", "keywords": ["safe", "vault", "bank", "locker", "heist", "tijori"]})

    c = make_col("Lab_Microscope_Beakers", root)
    parts = [
        box(c, M["white_paint"], (0.28, 0.36, 0.05), (-0.18, 0, 0.025)),
        tube_curve(c, M["white_paint"], [(-0.18, 0.12, 0.05), (-0.18, 0.14, 0.28), (-0.18, 0.0, 0.38)], rad=0.03),
        cyl(c, M["steel"], 0.025, 0.18, (-0.18, -0.02, 0.34), rot=(math.radians(24), 0, 0), segs=10),
        cyl(c, M["glass"], 0.07, 0.18, (0.18, 0, 0.09), segs=14),
        cyl(c, M["cyan_glow"], 0.058, 0.10, (0.18, 0, 0.05), segs=14),
    ]
    created.append(join_asset(root, "Lab_Microscope_Beakers", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Lab_Microscope_Beakers", "pack": "07_interiors_props.blend", "category": "props_medical", "keywords": ["microscope", "lab", "science", "beaker", "chemistry", "research"]})

    c = make_col("Classroom_Desk_Bench", root)
    parts = [
        box(c, M["wood_polish"], (1.2, 0.45, 0.05), (0, -0.22, 0.72)),
        box(c, M["wood_polish"], (1.2, 0.35, 0.05), (0, 0.26, 0.45)),
        box(c, M["iron"], (0.04, 0.04, 0.72), (-0.54, -0.35, 0.36)),
        box(c, M["iron"], (0.04, 0.04, 0.72), (0.54, -0.35, 0.36)),
        box(c, M["iron"], (0.04, 0.04, 0.45), (-0.54, 0.35, 0.225)),
        box(c, M["iron"], (0.04, 0.04, 0.45), (0.54, 0.35, 0.225)),
    ]
    created.append(join_asset(root, "Classroom_Desk_Bench", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Classroom_Desk_Bench", "pack": "07_interiors_props.blend", "category": "props_office", "keywords": ["school desk", "bench", "classroom", "student", "study"]})

    c = make_col("Wheelchair_Medical", root)
    parts = [
        box(c, M["iron"], (0.58, 0.55, 0.06), (0, 0, 0.48)),
        box(c, M["iron"], (0.58, 0.06, 0.52), (0, 0.26, 0.74)),
        cyl(c, M["iron"], 0.34, 0.05, (-0.34, 0.05, 0.34), rot=(0, math.pi / 2, 0), segs=20),
        cyl(c, M["iron"], 0.34, 0.05, (0.34, 0.05, 0.34), rot=(0, math.pi / 2, 0), segs=20),
    ]
    created.append(join_asset(root, "Wheelchair_Medical", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Wheelchair_Medical", "pack": "07_interiors_props.blend", "category": "props_medical", "keywords": ["wheelchair", "hospital", "patient", "medical", "disabled"]})

    render_pack_preview_grid("07_interiors", created, os.path.join(PREV_DIR, "preview_07_interiors.jpg"), cols_n=5, max_items=20)
    save_catalog_entries("07_interiors", entries)
    out_b = os.path.join(PACKS_DIR, "07_interiors_props.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 07 SAVED: {out_b} ({len(created)} assets)")


if __name__ == "__main__":
    build_pack()
