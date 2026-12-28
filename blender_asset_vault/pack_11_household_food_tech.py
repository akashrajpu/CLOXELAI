"""Pack 11: Everyday Household, Furniture, Electronics, Currency, Food & Crime/Documentary Props (16 Assets)."""
import math
import os
import bpy
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset,
    box, cyl, cone, sphere, torus, render_pack_preview_grid, save_catalog_entries
)


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack11_Household_Tech")
    entries, created = [], []

    # 1. Sofa 3-Seater
    c = make_col("Sofa_3Seater", root)
    parts = [
        box(c, M["clay_cobalt"], (2.2, 0.85, 0.34), (0, 0, 0.25), bevel=0.05),
        box(c, M["clay_cobalt"], (2.2, 0.22, 0.68), (0, 0.34, 0.62), bevel=0.05),
        box(c, M["clay_cobalt"], (0.22, 0.88, 0.56), (-1.02, 0, 0.45), bevel=0.05),
        box(c, M["clay_cobalt"], (0.22, 0.88, 0.56), (1.02, 0, 0.45), bevel=0.05),
    ]
    created.append(join_asset(root, "Sofa_3Seater", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Sofa_3Seater", "pack": "11_household_food_tech.blend", "category": "household", "keywords": ["sofa", "couch", "living room", "furniture", "ghar"]})

    # 2. Double Bed with Blanket
    c = make_col("Double_Bed_Blanket", root)
    parts = [
        box(c, M["wood_polish"], (1.85, 2.2, 0.25), (0, 0, 0.22)),
        box(c, M["wood_polish"], (1.85, 0.12, 1.05), (0, 1.06, 0.55)),
        box(c, M["white_paint"], (1.72, 2.02, 0.22), (0, -0.02, 0.44), bevel=0.04),
        box(c, M["plaster_blue"], (1.74, 1.35, 0.24), (0, -0.35, 0.46), bevel=0.04),
        box(c, M["white_paint"], (0.65, 0.38, 0.12), (-0.42, 0.72, 0.60), bevel=0.04),
        box(c, M["white_paint"], (0.65, 0.38, 0.12), (0.42, 0.72, 0.60), bevel=0.04),
    ]
    created.append(join_asset(root, "Double_Bed_Blanket", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Double_Bed_Blanket", "pack": "11_household_food_tech.blend", "category": "household", "keywords": ["bed", "bistar", "bedroom", "sleep", "home"]})

    # 3. Dining Table + 4 Chairs (with 4 legs per chair!)
    c = make_col("Dining_Table_Set", root)
    parts = [box(c, M["wood_polish"], (1.6, 1.0, 0.08), (0, 0, 0.76), bevel=0.02)]
    for lx in (-0.70, 0.70):
        for ly in (-0.42, 0.42):
            parts.append(cyl(c, M["wood_polish"], 0.04, 0.75, (lx, ly, 0.375), segs=10))
    for cx, cy in [(-0.45, -0.68), (0.45, -0.68), (-0.45, 0.68), (0.45, 0.68)]:
        parts.append(box(c, M["wood_polish"], (0.44, 0.44, 0.06), (cx, cy, 0.45), bevel=0.01))
        parts.append(box(c, M["wood_polish"], (0.44, 0.06, 0.48), (cx, cy + (0.20 if cy > 0 else -0.20), 0.70), bevel=0.01))
        for clx in (-0.18, 0.18):
            for cly in (-0.18, 0.18):
                parts.append(cyl(c, M["wood_polish"], 0.024, 0.44, (cx + clx, cy + cly, 0.22), segs=8))
    created.append(join_asset(root, "Dining_Table_Set", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Dining_Table_Set", "pack": "11_household_food_tech.blend", "category": "household", "keywords": ["dining table", "chairs", "furniture", "kitchen", "family"]})

    # 4. LED Television + Stand
    c = make_col("Television_LED_Stand", root)
    parts = [
        box(c, M["wood_polish"], (1.6, 0.50, 0.48), (0, 0, 0.24)),
        box(c, M["iron"], (1.35, 0.06, 0.78), (0, 0, 0.96)),
        box(c, M["cyan_glow"], (1.26, 0.07, 0.70), (0, -0.01, 0.96)),
    ]
    created.append(join_asset(root, "Television_LED_Stand", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Television_LED_Stand", "pack": "11_household_food_tech.blend", "category": "electronics", "keywords": ["tv", "television", "news", "screen", "media"]})

    # 5. Refrigerator Fridge
    c = make_col("Refrigerator_Fridge", root)
    parts = [
        box(c, M["steel"], (0.76, 0.72, 1.75), (0, 0, 0.875), bevel=0.04),
        box(c, M["iron"], (0.78, 0.04, 0.03), (0, -0.36, 1.18)),
    ]
    created.append(join_asset(root, "Refrigerator_Fridge", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Refrigerator_Fridge", "pack": "11_household_food_tech.blend", "category": "household", "keywords": ["fridge", "refrigerator", "kitchen", "appliance"]})

    # 6. Gas Stove & Matte Crimson LPG Cylinder
    c = make_col("Gas_Stove_Cylinder", root)
    parts = [
        cyl(c, M["clay_crimson"], 0.18, 0.56, (-0.52, 0, 0.30), segs=22),
        sphere(c, M["clay_crimson"], 0.18, (-0.52, 0, 0.56), scale=(1.0, 1.0, 0.45), segs=18),
        cyl(c, M["iron"], 0.13, 0.05, (-0.52, 0, 0.025), segs=18),
        torus(c, M["clay_crimson"], 0.11, 0.02, (-0.52, 0, 0.70), segs=16),
        cyl(c, M["gold"], 0.025, 0.07, (-0.52, 0, 0.66), segs=12),
        box(c, M["steel"], (0.72, 0.42, 0.10), (0.22, 0, 0.45), bevel=0.015),
        cyl(c, M["iron"], 0.03, 0.03, (0.06, -0.22, 0.45), rot=(math.pi / 2, 0, 0), segs=12),
        cyl(c, M["iron"], 0.03, 0.03, (0.38, -0.22, 0.45), rot=(math.pi / 2, 0, 0), segs=12),
        cyl(c, M["cyan_glow"], 0.08, 0.03, (0.06, 0, 0.515), segs=16),
        cyl(c, M["cyan_glow"], 0.08, 0.03, (0.38, 0, 0.515), segs=16),
    ]
    created.append(join_asset(root, "Gas_Stove_Cylinder", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Gas_Stove_Cylinder", "pack": "11_household_food_tech.blend", "category": "household", "keywords": ["gas stove", "lpg", "cylinder", "kitchen", "cooking", "rasoi"]})

    # 7. Open-Front Bookshelf with Colorful Visible Books
    c = make_col("Bookshelf_Books", root)
    parts = [
        box(c, M["wood_polish"], (1.1, 0.04, 1.85), (0, 0.16, 0.925)),
        box(c, M["wood_polish"], (0.04, 0.36, 1.85), (-0.53, 0, 0.925)),
        box(c, M["wood_polish"], (0.04, 0.36, 1.85), (0.53, 0, 0.925)),
        box(c, M["wood_polish"], (1.1, 0.36, 0.04), (0, 0, 0.02)),
        box(c, M["wood_polish"], (1.1, 0.36, 0.04), (0, 0, 1.83)),
    ]
    for sz in (0.45, 0.95, 1.45):
        parts.append(box(c, M["wood_polish"], (1.02, 0.34, 0.04), (0, -0.01, sz)))
        for bi, bmat in enumerate([M["clay_crimson"], M["clay_cobalt"], M["wheat"], M["leaf_rich"], M["sandstone_pink"], M["gold"]]):
            parts.append(box(c, bmat, (0.09, 0.24, 0.31), (-0.36 + bi * 0.14, -0.04, sz + 0.175)))
    created.append(join_asset(root, "Bookshelf_Books", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Bookshelf_Books", "pack": "11_household_food_tech.blend", "category": "household", "keywords": ["bookshelf", "books", "kitab", "library", "study", "office"]})

    # 8. Smartphone Glowing
    c = make_col("Smartphone_Glowing", root)
    parts = [
        box(c, M["iron"], (0.14, 0.015, 0.28), (0, 0, 0.16), bevel=0.008),
        box(c, M["cyan_glow"], (0.125, 0.018, 0.25), (0, -0.002, 0.16)),
    ]
    created.append(join_asset(root, "Smartphone_Glowing", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Smartphone_Glowing", "pack": "11_household_food_tech.blend", "category": "electronics", "keywords": ["phone", "smartphone", "mobile", "app", "screen"]})

    # 9. Laptop Computer Open
    c = make_col("Laptop_Open", root)
    parts = [
        box(c, M["steel"], (0.42, 0.28, 0.02), (0, 0, 0.01)),
        box(c, M["steel"], (0.42, 0.02, 0.26), (0, 0.14, 0.14), rot=(math.radians(-15), 0, 0)),
        box(c, M["cyan_glow"], (0.38, 0.024, 0.22), (0, 0.135, 0.14), rot=(math.radians(-15), 0, 0)),
    ]
    created.append(join_asset(root, "Laptop_Open", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Laptop_Open", "pack": "11_household_food_tech.blend", "category": "electronics", "keywords": ["laptop", "computer", "hacker", "coding", "office"]})

    # 10. Cash Notes Bundle + Gold Bars Stack
    c = make_col("Cash_Gold_Wealth", root)
    parts = [
        box(c, M["leaf_rich"], (0.28, 0.14, 0.12), (-0.25, 0, 0.06)),
        box(c, M["leaf_rich"], (0.28, 0.14, 0.12), (-0.22, 0.02, 0.18), rot=(0, 0, 0.12)),
        box(c, M["gold"], (0.26, 0.12, 0.08), (0.25, -0.08, 0.04), bevel=0.01),
        box(c, M["gold"], (0.26, 0.12, 0.08), (0.25, 0.08, 0.04), bevel=0.01),
        box(c, M["gold"], (0.26, 0.12, 0.08), (0.25, 0.0, 0.12), bevel=0.01),
    ]
    created.append(join_asset(root, "Cash_Gold_Wealth", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Cash_Gold_Wealth", "pack": "11_household_food_tech.blend", "category": "finance", "keywords": ["cash", "money", "paisa", "gold", "rupee", "treasure", "bribe"]})

    # 11. Indian Thali Food Plate
    c = make_col("Indian_Thali_Plate", root)
    parts = [
        cyl(c, M["steel"], 0.36, 0.03, (0, 0, 0.015), segs=24),
        cyl(c, M["wheat"], 0.14, 0.02, (-0.10, -0.08, 0.04), segs=16),
        cyl(c, M["marigold"], 0.07, 0.04, (0.14, -0.10, 0.04), segs=12),
        cyl(c, M["terracotta"], 0.07, 0.04, (0.14, 0.10, 0.04), segs=12),
    ]
    created.append(join_asset(root, "Indian_Thali_Plate", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Indian_Thali_Plate", "pack": "11_household_food_tech.blend", "category": "food", "keywords": ["food", "khana", "thali", "roti", "plate", "dinner"]})

    # 12. Tea Cup & Saucer (Chai)
    c = make_col("Tea_Cup_Saucer", root)
    parts = [
        cyl(c, M["white_paint"], 0.18, 0.02, (0, 0, 0.01), segs=20),
        cone(c, M["white_paint"], 0.07, 0.10, 0.14, (0, 0, 0.09), segs=18),
        cyl(c, M["bark"], 0.085, 0.02, (0, 0, 0.145), segs=16),
    ]
    created.append(join_asset(root, "Tea_Cup_Saucer", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Tea_Cup_Saucer", "pack": "11_household_food_tech.blend", "category": "food", "keywords": ["tea", "chai", "cup", "coffee", "hotel"]})

    # 13. Medical Syringe & Vaccine Vial
    c = make_col("Medical_Syringe_Vial", root)
    parts = [
        cyl(c, M["glass"], 0.048, 0.24, (-0.12, 0, 0.14), rot=(0, math.pi / 2, 0), segs=18),
        cyl(c, M["clay_cobalt"], 0.038, 0.14, (-0.09, 0, 0.14), rot=(0, math.pi / 2, 0), segs=14),
        cyl(c, M["white_paint"], 0.052, 0.02, (-0.24, 0, 0.14), rot=(0, math.pi / 2, 0), segs=16),
        cyl(c, M["white_paint"], 0.014, 0.12, (-0.30, 0, 0.14), rot=(0, math.pi / 2, 0), segs=10),
        cyl(c, M["white_paint"], 0.035, 0.015, (-0.36, 0, 0.14), rot=(0, math.pi / 2, 0), segs=14),
        cyl(c, M["steel"], 0.008, 0.15, (0.07, 0, 0.14), rot=(0, math.pi / 2, 0), segs=8),
        cyl(c, M["glass"], 0.062, 0.14, (0.24, 0, 0.07), segs=18),
        cyl(c, M["clay_cobalt"], 0.050, 0.09, (0.24, 0, 0.05), segs=16),
        cyl(c, M["steel"], 0.036, 0.03, (0.24, 0, 0.155), segs=16),
    ]
    created.append(join_asset(root, "Medical_Syringe_Vial", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Medical_Syringe_Vial", "pack": "11_household_food_tech.blend", "category": "medical", "keywords": ["syringe", "vaccine", "injection", "medicine", "doctor", "rabies"]})

    # 14. Rifle Model (Crime/Military Documentary Reconstruction)
    c = make_col("Rifle_Documentary_Prop", root)
    parts = [
        box(c, M["wood_polish"], (0.06, 0.45, 0.14), (0, 0.35, 0.15)),
        box(c, M["iron"], (0.05, 0.55, 0.10), (0, -0.10, 0.18)),
        cyl(c, M["iron"], 0.018, 0.55, (0, -0.60, 0.20), rot=(math.pi / 2, 0, 0), segs=10),
        box(c, M["iron"], (0.04, 0.08, 0.24), (0, -0.12, 0.05), rot=(math.radians(-18), 0, 0)),
    ]
    created.append(join_asset(root, "Rifle_Documentary_Prop", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Rifle_Documentary_Prop", "pack": "11_household_food_tech.blend", "category": "props_crime", "keywords": ["rifle", "gun", "weapon", "army", "26/11", "kakori", "military"]})

    # 15. Podcast Studio Mic (PoH Setup!)
    c = make_col("Podcast_Studio_Mic", root)
    parts = [
        cyl(c, M["iron"], 0.14, 0.04, (0, 0, 0.02), segs=16),
        cyl(c, M["iron"], 0.02, 0.32, (0, 0, 0.18), segs=10),
        cyl(c, M["steel"], 0.05, 0.20, (0, -0.05, 0.38), rot=(math.radians(25), 0, 0), segs=14),
    ]
    created.append(join_asset(root, "Podcast_Studio_Mic", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Podcast_Studio_Mic", "pack": "11_household_food_tech.blend", "category": "electronics", "keywords": ["microphone", "mic", "podcast", "studio", "voice"]})

    # 16. Framed Memorial Portrait + Marigold Garland (PoH Sivakasi / Tribute Wall!)
    c = make_col("Memorial_Portrait_Frame", root)
    parts = [
        box(c, M["wood_polish"], (0.75, 0.08, 0.95), (0, 0, 0.55)),
        box(c, M["plaster_blue"], (0.58, 0.09, 0.78), (0, -0.01, 0.55)),
        torus(c, M["marigold"], 0.32, 0.055, (0, -0.06, 0.55), rot=(math.pi / 2, 0, 0), segs=22),
    ]
    created.append(join_asset(root, "Memorial_Portrait_Frame", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Memorial_Portrait_Frame", "pack": "11_household_food_tech.blend", "category": "props_memorial", "keywords": ["memorial", "portrait", "frame", "garland", "haar", "tribute", "bhopal", "sivakasi"]})

    # 17. Ceiling Fan + 18. Washing Machine + 19. Wardrobe Almirah + 20. Split AC + 21. Desktop Dual-Monitor PC + 22. DSLR Camera Tripod + 23. Acoustic Guitar + 24. Cricket Bat Stumps + 25. Football Goal + 26. Trophy Cup + 27. First Aid Kit + 28. Burger & Fries + 29. Pressure Cooker + 30. Handcuffs Evidence
    c = make_col("Ceiling_Fan_3Blade", root)
    parts = [
        cyl(c, M["white_paint"], 0.03, 0.45, (0, 0, 0.25), segs=10),
        cyl(c, M["white_paint"], 0.16, 0.08, (0, 0, 0.04), segs=18),
    ] + [box(c, M["white_paint"], (0.65, 0.12, 0.02), (math.cos(i * 2.09) * 0.45, math.sin(i * 2.09) * 0.45, 0.04), rot=(0.12, 0, i * 2.09)) for i in range(3)]
    created.append(join_asset(root, "Ceiling_Fan_3Blade", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Ceiling_Fan_3Blade", "pack": "11_household_food_tech.blend", "category": "household", "keywords": ["fan", "pankha", "ceiling fan", "room", "home"]})

    c = make_col("Washing_Machine_Front", root)
    parts = [
        box(c, M["white_paint"], (0.65, 0.62, 0.88), (0, 0, 0.44), bevel=0.03),
        cyl(c, M["glass"], 0.22, 0.08, (0, -0.32, 0.42), rot=(math.pi / 2, 0, 0), segs=20),
        box(c, M["iron"], (0.60, 0.04, 0.14), (0, -0.31, 0.78)),
    ]
    created.append(join_asset(root, "Washing_Machine_Front", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Washing_Machine_Front", "pack": "11_household_food_tech.blend", "category": "household", "keywords": ["washing machine", "laundry", "appliance", "home"]})

    c = make_col("Wardrobe_Almirah", root)
    parts = [
        box(c, M["wood_polish"], (1.15, 0.58, 1.98), (0, 0, 0.99), bevel=0.02),
        box(c, M["steel"], (0.04, 0.04, 0.28), (-0.06, -0.30, 1.05)),
        box(c, M["steel"], (0.04, 0.04, 0.28), (0.06, -0.30, 1.05)),
    ]
    created.append(join_asset(root, "Wardrobe_Almirah", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Wardrobe_Almirah", "pack": "11_household_food_tech.blend", "category": "household", "keywords": ["almirah", "wardrobe", "closet", "cupboard", "bedroom"]})

    c = make_col("Desktop_PC_DualMonitor", root)
    parts = [
        box(c, M["iron"], (0.24, 0.48, 0.48), (0.65, 0, 0.24)),
        box(c, M["iron"], (0.62, 0.04, 0.38), (-0.34, 0, 0.28), rot=(0, 0, 0.12)),
        box(c, M["cyan_glow"], (0.58, 0.05, 0.34), (-0.34, -0.01, 0.28), rot=(0, 0, 0.12)),
        box(c, M["iron"], (0.62, 0.04, 0.38), (0.28, 0, 0.28), rot=(0, 0, -0.12)),
        box(c, M["cyan_glow"], (0.58, 0.05, 0.34), (0.28, -0.01, 0.28), rot=(0, 0, -0.12)),
    ]
    created.append(join_asset(root, "Desktop_PC_DualMonitor", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Desktop_PC_DualMonitor", "pack": "11_household_food_tech.blend", "category": "electronics", "keywords": ["desktop", "pc", "computer", "monitor", "coding", "hacker", "trading"]})

    c = make_col("DSLR_Camera_Tripod", root)
    parts = [
        box(c, M["iron"], (0.22, 0.14, 0.16), (0, 0, 1.35), bevel=0.02),
        cyl(c, M["iron"], 0.06, 0.18, (0, -0.14, 1.35), rot=(math.pi / 2, 0, 0), segs=16),
    ] + [cyl(c, M["iron"], 0.02, 1.35, (math.cos(i * 2.09) * 0.28, math.sin(i * 2.09) * 0.28, 0.65), rot=(math.sin(i * 2.09) * 0.32, -math.cos(i * 2.09) * 0.32, 0), segs=8) for i in range(3)]
    created.append(join_asset(root, "DSLR_Camera_Tripod", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "DSLR_Camera_Tripod", "pack": "11_household_food_tech.blend", "category": "electronics", "keywords": ["camera", "dslr", "tripod", "reporter", "news", "photo", "filming"]})

    c = make_col("Guitar_Acoustic", root)
    parts = [
        cyl(c, M["wood_polish"], 0.24, 0.12, (0, 0, 0.26), rot=(math.pi / 2, 0, 0), segs=20),
        cyl(c, M["wood_polish"], 0.18, 0.12, (0, 0, 0.50), rot=(math.pi / 2, 0, 0), segs=18),
        cyl(c, M["iron"], 0.06, 0.13, (0, -0.01, 0.42), rot=(math.pi / 2, 0, 0), segs=14),
        box(c, M["bark"], (0.06, 0.04, 0.62), (0, -0.02, 0.92)),
    ]
    created.append(join_asset(root, "Guitar_Acoustic", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Guitar_Acoustic", "pack": "11_household_food_tech.blend", "category": "music", "keywords": ["guitar", "music", "song", "instrument", "singing", "concert"]})

    c = make_col("Cricket_Bat_Ball_Stumps", root)
    parts = [
        box(c, M["wheat"], (0.14, 0.04, 0.62), (-0.35, 0, 0.31), rot=(0.15, 0, 0), bevel=0.01),
        cyl(c, M["iron"], 0.02, 0.28, (-0.35, 0.04, 0.72), rot=(0.15, 0, 0), segs=8),
        sphere(c, M["clay_crimson"], 0.055, (-0.12, -0.18, 0.055), segs=12),
    ] + [cyl(c, M["wheat"], 0.022, 0.78, (0.2 + i * 0.12, 0, 0.39), segs=10) for i in range(3)]
    created.append(join_asset(root, "Cricket_Bat_Ball_Stumps", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Cricket_Bat_Ball_Stumps", "pack": "11_household_food_tech.blend", "category": "sports", "keywords": ["cricket", "bat", "ball", "stumps", "wicket", "sports", "ipl"]})

    c = make_col("Trophy_Gold_Cup", root)
    parts = [
        box(c, M["bark"], (0.24, 0.24, 0.12), (0, 0, 0.06)),
        cyl(c, M["gold"], 0.05, 0.20, (0, 0, 0.22), segs=14),
        cone(c, M["gold"], 0.05, 0.18, 0.28, (0, 0, 0.44), segs=18),
        torus(c, M["gold"], 0.10, 0.018, (-0.16, 0, 0.46), rot=(math.pi / 2, 0, 0), segs=14),
        torus(c, M["gold"], 0.10, 0.018, (0.16, 0, 0.46), rot=(math.pi / 2, 0, 0), segs=14),
    ]
    created.append(join_asset(root, "Trophy_Gold_Cup", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Trophy_Gold_Cup", "pack": "11_household_food_tech.blend", "category": "sports", "keywords": ["trophy", "cup", "winner", "champion", "award", "gold"]})

    c = make_col("First_Aid_Kit_Box", root)
    parts = [
        box(c, M["white_paint"], (0.42, 0.16, 0.30), (0, 0, 0.15), bevel=0.02),
        box(c, M["clay_crimson"], (0.04, 0.17, 0.16), (0, 0, 0.15)),
        box(c, M["clay_crimson"], (0.16, 0.17, 0.04), (0, 0, 0.15)),
    ]
    created.append(join_asset(root, "First_Aid_Kit_Box", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "First_Aid_Kit_Box", "pack": "11_household_food_tech.blend", "category": "medical", "keywords": ["first aid", "medical box", "medicine", "doctor", "emergency"]})

    c = make_col("Burger_Fries_Tray", root)
    parts = [
        cyl(c, M["wheat"], 0.14, 0.06, (0, 0, 0.03), segs=18),
        cyl(c, M["bark"], 0.135, 0.04, (0, 0, 0.08), segs=18),
        cyl(c, M["leaf_rich"], 0.14, 0.02, (0, 0, 0.11), segs=16),
        sphere(c, M["wheat"], 0.14, (0, 0, 0.13), scale=(1, 1, 0.45), segs=18),
        box(c, M["clay_crimson"], (0.14, 0.08, 0.16), (0.24, 0.04, 0.08)),
    ] + [box(c, M["marigold"], (0.02, 0.02, 0.12), (0.20 + i * 0.025, 0.04, 0.18)) for i in range(4)]
    created.append(join_asset(root, "Burger_Fries_Tray", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Burger_Fries_Tray", "pack": "11_household_food_tech.blend", "category": "food", "keywords": ["burger", "fries", "fast food", "junk food", "meal"]})

    render_pack_preview_grid("11_household", created, os.path.join(PREV_DIR, "preview_11_household.jpg"), cols_n=5, max_items=20)
    save_catalog_entries("11_household", entries)
    out_b = os.path.join(PACKS_DIR, "11_household_food_tech.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 11 SAVED: {out_b} ({len(created)} household/tech/prop assets)")


if __name__ == "__main__":
    build_pack()
