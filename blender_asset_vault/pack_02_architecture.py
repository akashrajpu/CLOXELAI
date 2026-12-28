"""Pack 02: Architecture — Village Huts, Brick Homes, Apartments, Skyscrapers, Hospital, School, Temple, Mosque, Factory."""
import math
import os
import bpy
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset,
    box, cyl, cone, sphere, torus, render_pack_preview_grid, save_catalog_entries
)


def add_window(c, M, loc, rot=(0, 0, 0), w=0.8, h=0.9, lit=True):
    parts = [
        box(c, M["wood_polish"], (w + 0.12, 0.12, h + 0.12), loc, rot=rot),
        box(c, M["amber_glow"] if lit else M["glass"], (w - 0.04, 0.14, h - 0.04), loc, rot=rot),
    ]
    return parts


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack02_Architecture")
    entries, created = [], []

    # 1. Mud Hut Thatch (Jhopdi / Kacha Ghar)
    c = make_col("MudHutThatch", root)
    parts = [
        box(c, M["soil"], (4.2, 4.6, 0.22), (0, 0, 0.11)),
        box(c, M["mud_wall"], (3.4, 3.2, 2.3), (0, 0.2, 1.35), bevel=0.04),
        box(c, M["wood_polish"], (0.95, 0.16, 1.75), (0, -1.42, 1.05)),
        cone(c, M["thatch"], 2.85, 0.25, 1.65, (0, 0.1, 3.25), segs=4, smooth=False),
        cyl(c, M["bark"], 0.08, 2.3, (-1.45, -1.65, 1.25), segs=8),
        cyl(c, M["bark"], 0.08, 2.3, (1.45, -1.65, 1.25), segs=8),
    ]
    parts += add_window(c, M, (-1.0, -1.42, 1.4), w=0.55, h=0.55)
    parts += add_window(c, M, (1.0, -1.42, 1.4), w=0.55, h=0.55)
    created.append(join_asset(root, "MudHutThatch", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "MudHutThatch", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["hut", "jhopdi", "mud", "village", "home", "ghar", "kacha"]})

    # 2. Village Brick House (Pakka Ghar + Veranda)
    c = make_col("VillageBrickHouse", root)
    parts = [
        box(c, M["concrete"], (5.4, 4.8, 0.28), (0, 0, 0.14)),
        box(c, M["brick"], (4.8, 3.8, 2.9), (0, 0.2, 1.73)),
        box(c, M["concrete"], (5.2, 4.2, 0.20), (0, 0.2, 3.25)),
        box(c, M["brick_old"], (5.0, 4.0, 0.55), (0, 0.2, 3.55)),
        box(c, M["terracotta"], (4.9, 1.35, 0.12), (0, -2.0, 2.65), rot=(math.radians(16), 0, 0)),
        box(c, M["wood_polish"], (1.05, 0.15, 2.05), (0, -1.72, 1.3)),
    ]
    for sx in (-1.5, 1.5):
        parts += add_window(c, M, (sx, -1.72, 1.65))
        parts.append(cyl(c, M["plaster"], 0.10, 2.3, (sx, -2.4, 1.35), segs=12))
    created.append(join_asset(root, "VillageBrickHouse", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "VillageBrickHouse", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["house", "home", "ghar", "brick", "village", "veranda", "town"]})

    # 3. Old Town Multi-Storey (2-Floor Bazaar / Mohalla)
    c = make_col("OldTownMultiStorey", root)
    parts = [
        box(c, M["plaster"], (5.6, 5.0, 6.2), (0, 0, 3.1)),
        box(c, M["concrete"], (5.9, 5.3, 0.26), (0, 0, 6.3)),
        box(c, M["plaster_blue"], (5.7, 5.1, 0.55), (0, 0, 6.65)),
        box(c, M["iron"], (2.2, 0.18, 2.2), (-1.2, -2.52, 1.15)),  # Shop shutter
        box(c, M["wood_polish"], (1.1, 0.18, 2.2), (1.5, -2.52, 1.15)),
        box(c, M["concrete"], (5.2, 1.0, 0.15), (0, -2.95, 3.15)),  # Balcony slab
        box(c, M["iron"], (5.2, 0.08, 0.75), (0, -3.40, 3.58)),  # Balcony rail
    ]
    for wx in (-1.6, 0.0, 1.6):
        parts += add_window(c, M, (wx, -2.52, 4.45), w=0.9, h=1.2)
    created.append(join_asset(root, "OldTownMultiStorey", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "OldTownMultiStorey", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["building", "town", "bazaar", "shop", "mohalla", "ghar", "home", "india"]})

    # 4. Bungalow Colonial (Pitched Terracotta Roof + Porch)
    c = make_col("BungalowColonial", root)
    parts = [
        box(c, M["plaster"], (7.2, 5.6, 3.2), (0, 0, 1.75)),
        box(c, M["concrete"], (7.6, 6.4, 0.30), (0, -0.2, 0.15)),
        box(c, M["terracotta"], (4.2, 6.2, 0.16), (-1.8, 0, 4.25), rot=(0, math.radians(-26), 0)),
        box(c, M["terracotta"], (4.2, 6.2, 0.16), (1.8, 0, 4.25), rot=(0, math.radians(26), 0)),
        box(c, M["wood_polish"], (1.3, 0.16, 2.3), (0, -2.82, 1.4)),
    ]
    for px in (-2.4, -0.9, 0.9, 2.4):
        parts.append(cyl(c, M["white_paint"], 0.14, 3.0, (px, -3.25, 1.65), segs=12))
    for wx in (-2.2, 2.2):
        parts += add_window(c, M, (wx, -2.82, 1.7), w=1.0, h=1.15)
    created.append(join_asset(root, "BungalowColonial", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "BungalowColonial", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["bungalow", "villa", "mansion", "bde ghar", "colonial", "home"]})

    # 5. Modern Glass Skyscraper (Tower / Corporate HQ)
    c = make_col("ModernGlassSkyscraper", root)
    parts = [
        box(c, M["concrete"], (6.2, 6.2, 1.4), (0, 0, 0.7)),
        box(c, M["glass"], (5.4, 5.4, 14.5), (0, 0, 8.65)),
    ]
    for fz in range(2, 16, 2):
        parts.append(box(c, M["steel"], (5.65, 5.65, 0.16), (0, 0, fz)))
    for mx in (-2.6, -1.3, 0.0, 1.3, 2.6):
        parts.append(box(c, M["steel"], (0.14, 5.6, 14.5), (mx, 0, 8.65)))
    parts.append(box(c, M["steel"], (3.4, 3.4, 1.2), (0, 0, 16.5)))
    parts.append(cyl(c, M["red_alert"], 0.08, 2.8, (0, 0, 18.4), segs=10))
    created.append(join_asset(root, "ModernGlassSkyscraper", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "ModernGlassSkyscraper", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["skyscraper", "tower", "office", "hq", "modern", "city", "glass", "bde ghar"]})

    # 6. Apartment Block 5-Floor (Shehar Flat)
    c = make_col("ApartmentBlock5Floor", root)
    parts = [box(c, M["plaster"], (7.6, 5.0, 11.5), (0, 0, 5.75))]
    for fl in range(1, 5):
        z = fl * 2.3 + 0.6
        parts.append(box(c, M["concrete"], (7.9, 5.6, 0.16), (0, -0.25, z - 0.85)))
        for wx in (-2.5, -0.8, 0.8, 2.5):
            parts += add_window(c, M, (wx, -2.52, z), w=0.9, h=1.0, lit=(fl % 2 == 1))
    parts.append(cyl(c, M["iron"], 0.85, 1.4, (2.2, 0.8, 12.2), segs=16))  # Rooftop water tank
    created.append(join_asset(root, "ApartmentBlock5Floor", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "ApartmentBlock5Floor", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["apartment", "flat", "building", "city", "society", "residential"]})

    # 7. Hospital Building (Asptal + Red Cross)
    c = make_col("HospitalBuilding", root)
    parts = [
        box(c, M["white_paint"], (8.2, 5.4, 5.6), (0, 0, 2.8)),
        box(c, M["concrete"], (3.4, 2.2, 0.25), (0, -3.5, 2.6)),  # Ambulance porch
        cyl(c, M["steel"], 0.14, 2.5, (-1.4, -4.3, 1.25), segs=12),
        cyl(c, M["steel"], 0.14, 2.5, (1.4, -4.3, 1.25), segs=12),
        box(c, M["glass"], (2.0, 0.16, 2.2), (0, -2.72, 1.15)),
        box(c, M["red_alert"], (0.36, 0.2, 1.2), (0, -2.76, 4.35)),  # Red Cross vertical
        box(c, M["red_alert"], (1.2, 0.2, 0.36), (0, -2.76, 4.35)),  # Red Cross horizontal
    ]
    for wx in (-2.8, -1.6, 1.6, 2.8):
        parts += add_window(c, M, (wx, -2.72, 4.1), w=0.85, h=0.9)
    created.append(join_asset(root, "HospitalBuilding", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "HospitalBuilding", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["hospital", "aspatal", "clinic", "medical", "emergency", "red cross"]})

    # 8. School Building (Vidyalaya + Flag)
    c = make_col("SchoolBuilding", root)
    parts = [
        box(c, M["sandstone_buff"], (9.2, 4.8, 4.2), (0, 0, 2.1)),
        box(c, M["brick"], (2.4, 5.2, 4.9), (0, -0.1, 2.45)),
        box(c, M["wood_polish"], (1.3, 0.18, 2.3), (0, -2.72, 1.2)),
        cyl(c, M["steel"], 0.05, 3.2, (0, -2.5, 6.2), segs=10),
        box(c, M["saffron"], (1.1, 0.05, 0.6), (0.55, -2.5, 7.4)),
    ]
    for wx in (-3.6, -2.2, 2.2, 3.6):
        parts += add_window(c, M, (wx, -2.42, 2.3), w=0.95, h=1.2)
    created.append(join_asset(root, "SchoolBuilding", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "SchoolBuilding", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["school", "college", "vidyalaya", "education", "study"]})

    # 9. Police Station (Thana)
    c = make_col("PoliceStationThana", root)
    parts = [
        box(c, M["plaster"], (6.8, 4.8, 3.8), (0, 0, 1.9)),
        box(c, M["khaki"], (6.9, 4.9, 0.65), (0, 0, 3.85)),
        box(c, M["red_alert"], (1.4, 0.18, 0.48), (-0.7, -2.45, 3.2)),
        box(c, M["clay_cobalt"], (1.4, 0.18, 0.48), (0.7, -2.45, 3.2)),
        box(c, M["iron"], (1.2, 0.16, 2.2), (0, -2.42, 1.15)),
    ]
    for wx in (-2.2, 2.2):
        parts += add_window(c, M, (wx, -2.42, 1.8), lit=True)
    created.append(join_asset(root, "PoliceStationThana", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "PoliceStationThana", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["police", "thana", "crime", "station", "law", "jail"]})

    # 10. Hindu Temple Shikhara (Mandir)
    c = make_col("HinduTempleShikhara", root)
    parts = [
        box(c, M["sandstone_buff"], (5.2, 5.2, 0.65), (0, 0, 0.32)),
        box(c, M["sandstone_pink"], (4.0, 4.0, 2.8), (0, 0, 2.05)),
        cone(c, M["sandstone_pink"], 1.85, 0.35, 3.2, (0, 0, 4.9), segs=8, smooth=False),
        torus(c, M["gold"], 0.38, 0.10, (0, 0, 6.55)),
        cone(c, M["gold"], 0.18, 0.01, 0.65, (0, 0, 6.95), segs=12),
        cyl(c, M["saffron"], 0.03, 1.2, (0.4, 0, 7.2), segs=6),
        box(c, M["saffron"], (0.65, 0.04, 0.38), (0.72, 0, 7.55)),
    ]
    for px in (-1.5, 1.5):
        parts.append(cyl(c, M["sandstone_buff"], 0.22, 2.8, (px, -2.1, 2.05), segs=12))
    created.append(join_asset(root, "HinduTempleShikhara", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "HinduTempleShikhara", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["temple", "mandir", "shikhara", "hindu", "worship", "india"]})

    # 11. Mosque Dome & Minaret (Masjid)
    c = make_col("MosqueDomeMinaret", root)
    parts = [
        box(c, M["marble"], (6.2, 5.2, 3.0), (0, 0, 1.5)),
        sphere(c, M["marble"], 1.55, (0, 0, 3.65), scale=(1.0, 1.0, 1.15), segs=24),
        cone(c, M["gold"], 0.08, 0.01, 0.75, (0, 0, 5.65), segs=10),
    ]
    for mx in (-2.7, 2.7):
        parts.append(cyl(c, M["marble"], 0.36, 5.4, (mx, -2.2, 2.7), segs=16))
        parts.append(sphere(c, M["marble"], 0.44, (mx, -2.2, 5.55), segs=16))
    created.append(join_asset(root, "MosqueDomeMinaret", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "MosqueDomeMinaret", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["mosque", "masjid", "dome", "minaret", "islamic", "prayer"]})

    # 12. Factory Industrial Shed (Karkhana + Chimni)
    c = make_col("FactoryIndustrialShed", root)
    parts = [
        box(c, M["concrete"], (9.0, 6.4, 0.35), (0, 0, 0.17)),
        box(c, M["rust"], (8.4, 5.6, 3.8), (0, 0, 2.2)),
        box(c, M["steel"], (4.6, 6.0, 0.14), (-2.1, 0, 4.75), rot=(0, math.radians(-18), 0)),
        box(c, M["steel"], (4.6, 6.0, 0.14), (2.1, 0, 4.75), rot=(0, math.radians(18), 0)),
        box(c, M["iron"], (2.4, 0.18, 2.9), (0, -2.82, 1.7)),  # Loading roll door
        cyl(c, M["brick_old"], 0.55, 8.8, (3.6, 2.2, 4.4), segs=18),  # Tall smokestack
        torus(c, M["red_alert"], 0.58, 0.08, (3.6, 2.2, 8.4), segs=18),
    ]
    created.append(join_asset(root, "FactoryIndustrialShed", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "FactoryIndustrialShed", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["factory", "karkhana", "plant", "industry", "warehouse", "shed", "chimney"]})

    # 13. Airport Terminal + ATC Control Tower
    c = make_col("Airport_Terminal_ATC", root)
    parts = [
        box(c, M["steel"], (10.5, 4.8, 2.4), (0, 0, 1.2), bevel=0.06),
        box(c, M["glass"], (9.8, 0.25, 1.9), (0, -2.35, 1.2)),
        cyl(c, M["concrete"], 0.65, 6.2, (4.2, 1.4, 3.1), segs=16),
        cyl(c, M["glass"], 1.15, 0.85, (4.2, 1.4, 6.4), segs=16),
        cyl(c, M["steel"], 1.25, 0.25, (4.2, 1.4, 6.95), segs=16),
    ]
    created.append(join_asset(root, "Airport_Terminal_ATC", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Airport_Terminal_ATC", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["airport", "terminal", "atc", "flight", "runway", "hawai adda"]})

    # 14. Railway Station Platform + Canopy
    c = make_col("Railway_Station_Platform", root)
    parts = [
        box(c, M["concrete"], (11.0, 4.4, 0.55), (0, 0, 0.275)),
        box(c, M["steel"], (10.5, 3.8, 0.14), (0, 0, 3.2)),
        box(c, M["brick"], (5.2, 2.2, 2.8), (0, 0.9, 1.85)),
        box(c, M["yellow_taxi"], (2.2, 0.14, 0.55), (-4.0, -1.6, 2.4)),
    ] + [cyl(c, M["iron"], 0.10, 2.65, (px, -1.4, 1.85), segs=10) for px in (-4.4, -1.5, 1.5, 4.4)]
    created.append(join_asset(root, "Railway_Station_Platform", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Railway_Station_Platform", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["railway station", "platform", "train", "station", "india"]})

    # 15. Indian Parliament Sansad Bhavan Circular Colonnade
    c = make_col("Parliament_Sansad_Bhavan", root)
    parts = [
        cyl(c, M["sandstone_red"], 5.2, 0.65, (0, 0, 0.325), segs=32),
        cyl(c, M["sandstone_buff"], 4.6, 2.8, (0, 0, 2.05), segs=32),
        cyl(c, M["marble"], 2.4, 3.4, (0, 0, 2.4), segs=24),
        sphere(c, M["sandstone_buff"], 1.5, (0, 0, 4.15), scale=(1, 1, 0.7), segs=24),
    ] + [cyl(c, M["sandstone_buff"], 0.16, 2.6, (math.cos(i * 0.26) * 4.7, math.sin(i * 0.26) * 4.7, 2.0), segs=10) for i in range(24)]
    created.append(join_asset(root, "Parliament_Sansad_Bhavan", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Parliament_Sansad_Bhavan", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["parliament", "sansad", "government", "delhi", "politics", "democracy"]})

    # 16. Supreme Court Building + 17. Shopping Mall + 18. Petrol Pump + 19. Stadium + 20. Church + 21. Forest Cabin + 22. Luxury Villa
    c = make_col("Supreme_Court_Dome", root)
    parts = [
        box(c, M["sandstone_buff"], (8.8, 5.2, 2.9), (0, 0, 1.45)),
        sphere(c, M["copper_patina"], 1.6, (0, 0, 3.15), scale=(1, 1, 1.05), segs=22),
    ] + [cyl(c, M["marble"], 0.18, 2.8, (px, -2.7, 1.45), segs=12) for px in (-2.4, -1.2, 0.0, 1.2, 2.4)]
    created.append(join_asset(root, "Supreme_Court_Dome", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Supreme_Court_Dome", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["supreme court", "court", "adalat", "judge", "law", "verdict"]})

    c = make_col("Shopping_Mall_Complex", root)
    parts = [
        box(c, M["concrete"], (9.6, 6.2, 4.4), (0, 0, 2.2), bevel=0.06),
        box(c, M["glass"], (5.2, 0.35, 3.8), (0, -3.12, 2.0)),
        box(c, M["cyan_glow"], (8.4, 0.25, 0.55), (0, -3.15, 4.05)),
    ]
    created.append(join_asset(root, "Shopping_Mall_Complex", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Shopping_Mall_Complex", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["mall", "shopping", "market", "cinema", "building", "city"]})

    c = make_col("Petrol_Fuel_Station", root)
    parts = [
        box(c, M["concrete"], (7.2, 5.2, 0.22), (0, 0, 0.11)),
        box(c, M["saffron"], (6.8, 4.2, 0.38), (0, 0, 3.6)),
        box(c, M["clay_cobalt"], (6.84, 4.24, 0.16), (0, 0, 3.72)),
    ] + [cyl(c, M["steel"], 0.14, 3.4, (px, 0, 1.8), segs=12) for px in (-2.2, 2.2)] + [box(c, M["clay_crimson"], (0.55, 0.42, 1.45), (px, -0.4, 0.92), bevel=0.03) for px in (-1.0, 1.0)]
    created.append(join_asset(root, "Petrol_Fuel_Station", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Petrol_Fuel_Station", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["petrol pump", "gas station", "fuel", "diesel", "oil"]})

    c = make_col("Stadium_Cricket_Arena", root)
    parts = [
        cyl(c, M["grass"], 4.8, 0.18, (0, 0, 0.09), segs=32),
        torus(c, M["concrete"], 5.2, 0.95, (0, 0, 0.85), segs=32),
        torus(c, M["clay_cobalt"], 5.5, 0.55, (0, 0, 1.65), segs=32),
    ] + [cyl(c, M["steel"], 0.12, 4.8, (math.cos(a) * 6.0, math.sin(a) * 6.0, 2.4), segs=10) for a in (0.78, 2.35, 3.92, 5.49)] + [box(c, M["amber_glow"], (0.9, 0.3, 0.65), (math.cos(a) * 5.8, math.sin(a) * 5.8, 4.9), rot=(0, 0, a + 1.57)) for a in (0.78, 2.35, 3.92, 5.49)]
    created.append(join_asset(root, "Stadium_Cricket_Arena", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Stadium_Cricket_Arena", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["stadium", "cricket", "sports", "arena", "match", "crowd"]})

    c = make_col("Church_Bell_Spire", root)
    parts = [
        box(c, M["sandstone_buff"], (4.2, 6.4, 3.2), (0, 0, 1.6)),
        box(c, M["sandstone_buff"], (1.4, 1.4, 4.8), (0, -2.5, 2.4)),
        cone(c, M["clay_crimson"], 1.15, 0.03, 2.8, (0, -2.5, 6.2), segs=4, smooth=False),
        box(c, M["gold"], (0.45, 0.08, 0.08), (0, -2.5, 7.95)),
        box(c, M["gold"], (0.08, 0.08, 0.65), (0, -2.5, 7.85)),
    ]
    created.append(join_asset(root, "Church_Bell_Spire", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Church_Bell_Spire", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["church", "cathedral", "chapel", "christian", "building"]})

    c = make_col("Wooden_Cabin_Forest", root)
    parts = [
        box(c, M["bark"], (4.6, 3.8, 2.4), (0, 0, 1.2)),
        box(c, M["dry_wood"], (2.9, 4.2, 0.14), (-1.2, 0, 3.0), rot=(0, math.radians(-30), 0)),
        box(c, M["dry_wood"], (2.9, 4.2, 0.14), (1.2, 0, 3.0), rot=(0, math.radians(30), 0)),
        box(c, M["brick_old"], (0.65, 0.65, 1.8), (1.3, 0.8, 3.4)),
        box(c, M["amber_glow"], (0.65, 0.12, 0.65), (-1.1, -1.92, 1.4)),
    ]
    created.append(join_asset(root, "Wooden_Cabin_Forest", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Wooden_Cabin_Forest", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["cabin", "wooden house", "forest", "horror", "hut", "cottage"]})

    c = make_col("Luxury_Villa_Pool", root)
    parts = [
        box(c, M["white_paint"], (6.8, 5.2, 2.8), (0, 1.0, 1.4), bevel=0.05),
        box(c, M["white_paint"], (4.6, 4.2, 2.4), (-1.0, 1.0, 3.8), bevel=0.05),
        box(c, M["glass"], (5.8, 0.18, 2.2), (0, -1.62, 1.3)),
        box(c, M["water"], (5.6, 2.8, 0.14), (0, -3.2, 0.07)),
    ]
    created.append(join_asset(root, "Luxury_Villa_Pool", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Luxury_Villa_Pool", "pack": "02_architecture_buildings.blend", "category": "architecture", "keywords": ["villa", "mansion", "luxury", "pool", "bungalow", "rich", "home"]})

    render_pack_preview_grid("02_architecture", created, os.path.join(PREV_DIR, "preview_02_architecture.jpg"), cols_n=5, max_items=20)
    save_catalog_entries("02_architecture", entries)
    out_b = os.path.join(PACKS_DIR, "02_architecture_buildings.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 02 SAVED: {out_b} ({len(created)} assets)")


if __name__ == "__main__":
    build_pack()
