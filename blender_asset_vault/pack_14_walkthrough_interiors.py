"""Pack 14: Complete Walk-Through Furnished Interior Buildings & Rooms (Home, Courtroom, Hospital ICU, Classroom, Police/Jail, Parliament, Studio, Office, Restaurant, Royal Darbar, Bank Vault, Science Lab)."""
import math
import os
import bpy
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset,
    box, cyl, cone, sphere, torus, build_walkthrough_room, arch_portal_wall, hollow_dome,
    render_pack_preview_grid, save_catalog_entries
)


def _chair(c, M, loc=(0, 0, 0), rot_z=0.0, mat=None, cushion=None):
    """Build detailed chair with 4 legs, seat cushion, and backrest facing local -Y (or rotated)."""
    cx, cy, cz = loc
    m = mat or M["wood_polish"]
    cs = cushion or m
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    def wp(ox, oy, oz):
        return (cx + ox * ca - oy * sa, cy + ox * sa + oy * ca, cz + oz)
    parts = [
        box(c, cs, (0.46, 0.46, 0.06), wp(0, 0, 0.46), rot=(0, 0, rot_z), bevel=0.01),
        box(c, cs, (0.46, 0.06, 0.50), wp(0, 0.20, 0.72), rot=(0, 0, rot_z), bevel=0.01),
    ]
    for lx in (-0.18, 0.18):
        for ly in (-0.18, 0.18):
            parts.append(cyl(c, m, 0.022, 0.45, wp(lx, ly, 0.225), segs=8))
    return parts


def _dining_set(c, M, loc=(0, 0, 0)):
    cx, cy, cz = loc
    parts = [box(c, M["wood_polish"], (1.5, 0.95, 0.07), (cx, cy, cz + 0.76), bevel=0.02)]
    for lx in (-0.64, 0.64):
        for ly in (-0.38, 0.38):
            parts.append(cyl(c, M["wood_polish"], 0.036, 0.75, (cx + lx, cy + ly, cz + 0.375), segs=8))
    parts.extend(_chair(c, M, (cx - 0.38, cy - 0.65, cz), 0.0))
    parts.extend(_chair(c, M, (cx + 0.38, cy - 0.65, cz), 0.0))
    parts.extend(_chair(c, M, (cx - 0.38, cy + 0.65, cz), math.pi))
    parts.extend(_chair(c, M, (cx + 0.38, cy + 0.65, cz), math.pi))
    return parts


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack14_WalkthroughInteriors")
    entries, created = [], []

    # 1. COMPLETE FURNISHED HOUSE INTERIOR (Open Door -> Living Room + Bedroom + Kitchen/Dining!)
    c = make_col("House_Interior_Furnished_Walkthrough", root)
    parts = build_walkthrough_room(c, M["plaster"], M["marble"], M["white_paint"], 9.2, 7.2, 3.3, door_w=2.4, door_h=2.5, win_mat=M["amber_glow"], glass_mat=M["glass"], loc=(0, 0, 0))
    # Exterior Pitched Terracotta Roof + Front Entrance Canopy Pillars
    parts.append(cone(c, M["terracotta"], 6.6, 0.6, 1.85, (0, 0, 4.15), rot=(0, 0, math.pi * 0.25), scale=(1.0, 0.82, 1.0), segs=4, smooth=False))
    parts.append(box(c, M["terracotta"], (3.4, 1.2, 0.18), (0, -4.1, 2.75)))
    parts.append(cyl(c, M["marble"], 0.12, 2.7, (-1.4, -4.4, 1.35), segs=12))
    parts.append(cyl(c, M["marble"], 0.12, 2.7, (1.4, -4.4, 1.35), segs=12))
    # Inner room divider wall with open hallway doorway
    parts.extend(arch_portal_wall(c, M["plaster"], 9.0, 3.1, 0.16, 1.8, 2.3, (0, 0.6, 0.16)))
    # Living room: Sofa, Coffee Table, LED TV, Ceiling Fan
    parts.append(box(c, M["clay_cobalt"], (2.2, 0.85, 0.42), (-2.6, -1.2, 0.37), bevel=0.05))
    parts.append(box(c, M["clay_cobalt"], (2.2, 0.24, 0.78), (-2.6, -0.85, 0.68), bevel=0.04))
    parts.append(box(c, M["wood_polish"], (1.1, 0.65, 0.36), (-2.6, -2.2, 0.34)))
    parts.append(box(c, M["iron"], (1.4, 0.08, 0.82), (-2.6, -3.2, 1.25)))
    parts.append(box(c, M["cyan_glow"], (1.3, 0.09, 0.72), (-2.6, -3.18, 1.25)))
    # Bedroom (Rear Left): Double Bed + Pillows + Blanket + Almirah
    parts.append(box(c, M["wood_polish"], (1.9, 2.2, 0.32), (-2.5, 2.2, 0.32)))
    parts.append(box(c, M["white_paint"], (1.76, 2.0, 0.22), (-2.5, 2.2, 0.56)))
    parts.append(box(c, M["plaster_blue"], (1.78, 1.3, 0.24), (-2.5, 1.85, 0.58)))
    parts.append(box(c, M["wood_polish"], (1.1, 0.55, 1.95), (-3.8, 3.0, 1.12)))
    # Kitchen/Dining (Right): Dining Table + 4 Chairs + Fridge + Gas Stove
    parts.extend(_dining_set(c, M, (2.2, -1.4, 0.16)))
    parts.append(box(c, M["steel"], (0.76, 0.70, 1.75), (3.8, 2.8, 1.04)))
    parts.append(box(c, M["marble"], (2.2, 0.70, 0.86), (2.0, 3.0, 0.58)))
    parts.append(box(c, M["steel"], (0.72, 0.42, 0.10), (2.0, 3.0, 1.06)))
    # Ceiling Lights & Fan
    parts.append(cyl(c, M["amber_glow"], 0.38, 0.08, (-2.2, -1.6, 3.10), segs=16))
    parts.append(cyl(c, M["amber_glow"], 0.38, 0.08, (2.2, 1.6, 3.10), segs=16))
    created.append(join_asset(root, "House_Interior_Furnished_Walkthrough", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "House_Interior_Furnished_Walkthrough", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["house interior", "ghar", "room", "bedroom", "living room", "kitchen", "furniture", "chairs", "walkthrough"]})

    # 2. COURTROOM INTERIOR HALL (Judge Bench, Gavel, Witness Box, Lawyer Tables & Spectator Benches!)
    c = make_col("Courtroom_Interior_Hall", root)
    parts = build_walkthrough_room(c, M["sandstone_buff"], M["wood_polish"], M["plaster"], 9.0, 10.5, 4.2, door_w=2.8, door_h=3.0, win_mat=M["amber_glow"], glass_mat=M["glass"])
    # Exterior Courthouse Classical Pediment & Pillars
    parts.append(cone(c, M["sandstone_red"], 5.6, 0.2, 1.4, (0, -5.6, 4.85), scale=(1.0, 0.4, 1.0), segs=4, smooth=False))
    for cx_p in (-3.0, -1.8, 1.8, 3.0):
        parts.append(cyl(c, M["marble"], 0.20, 4.2, (cx_p, -5.55, 2.1), segs=14))
    parts.append(box(c, M["wood_polish"], (4.2, 1.4, 1.35), (0, 3.6, 0.84), bevel=0.04))
    parts.extend(_chair(c, M, (0, 4.5, 0.45), math.pi, M["wood_polish"], M["clay_crimson"]))
    parts.append(box(c, M["wood_polish"], (1.2, 1.2, 1.1), (-2.6, 2.2, 0.72)))  # Witness box
    parts.append(box(c, M["wood_polish"], (1.8, 0.9, 0.78), (-1.8, 0.8, 0.55)))
    parts.append(box(c, M["wood_polish"], (1.8, 0.9, 0.78), (1.8, 0.8, 0.55)))
    parts.extend(_chair(c, M, (-1.8, 0.1, 0.16), math.pi))
    parts.extend(_chair(c, M, (1.8, 0.1, 0.16), math.pi))
    for ry in (-1.2, -2.5, -3.8):
        for rx in (-2.2, 2.2):
            parts.append(box(c, M["wood_polish"], (2.8, 0.55, 0.46), (rx, ry, 0.39)))
            parts.append(box(c, M["wood_polish"], (2.8, 0.08, 0.48), (rx, ry - 0.24, 0.65)))
    parts.append(cyl(c, M["amber_glow"], 0.55, 0.12, (0, 0.5, 3.96), segs=18))
    created.append(join_asset(root, "Courtroom_Interior_Hall", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Courtroom_Interior_Hall", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["courtroom", "court", "adalat", "judge", "hall", "room", "chairs", "trial", "walkthrough"]})

    # 3. HOSPITAL WARD ICU INTERIOR (4 Beds + ECG Monitors + IV Stands + Doctor Desk & Chair!)
    c = make_col("Hospital_Ward_ICU_Interior", root)
    parts = build_walkthrough_room(c, M["white_paint"], M["concrete"], M["white_paint"], 9.0, 9.6, 3.6, door_w=2.6, door_h=2.7, win_mat=M["cyan_glow"], glass_mat=M["glass"])
    # Exterior Red Cross Emblem & Ambulance Canopy
    parts.append(box(c, M["clay_crimson"], (0.35, 0.14, 1.25), (0, -4.92, 3.1)))
    parts.append(box(c, M["clay_crimson"], (1.25, 0.14, 0.35), (0, -4.92, 3.1)))
    parts.append(box(c, M["plaster_blue"], (4.0, 1.4, 0.18), (0, -5.4, 2.6)))
    for bx in (-2.8, 2.8):
        for by in (-1.6, 1.8):
            parts.append(box(c, M["steel"], (1.1, 2.1, 0.45), (bx, by, 0.40)))
            parts.append(box(c, M["white_paint"], (1.0, 1.95, 0.22), (bx, by, 0.72)))
            parts.append(box(c, M["plaster_blue"], (1.02, 1.2, 0.24), (bx, by - 0.3, 0.74)))
            parts.append(cyl(c, M["steel"], 0.04, 1.4, (bx + (0.75 if bx < 0 else -0.75), by + 0.7, 0.86), segs=10))
            parts.append(box(c, M["green_glow"], (0.38, 0.12, 0.30), (bx + (0.75 if bx < 0 else -0.75), by + 0.7, 1.62)))
    parts.append(box(c, M["white_paint"], (1.6, 0.75, 0.76), (0, 3.6, 0.54)))
    parts.extend(_chair(c, M, (0, 4.2, 0.16), math.pi, M["iron"], M["plaster_blue"]))
    parts.append(box(c, M["cyan_glow"], (6.0, 0.35, 0.08), (0, 0, 3.42)))
    created.append(join_asset(root, "Hospital_Ward_ICU_Interior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Hospital_Ward_ICU_Interior", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["hospital", "icu", "ward", "room", "beds", "aspatal", "doctor", "walkthrough"]})

    # 4. SCHOOL CLASSROOM INTERIOR (Greenboard + Teacher Desk + 6 Student Desks & Benches!)
    c = make_col("School_Classroom_Interior", root)
    parts = build_walkthrough_room(c, M["sandstone_buff"], M["concrete"], M["white_paint"], 8.4, 9.2, 3.6, door_w=2.4, door_h=2.6, win_mat=M["amber_glow"], glass_mat=M["glass"])
    parts.append(box(c, M["terracotta"], (8.8, 9.6, 0.25), (0, 0, 3.72)))
    parts.append(box(c, M["leaf_pine"], (2.6, 0.12, 0.65), (0, -4.72, 3.15)))
    parts.append(box(c, M["leaf_pine"], (4.2, 0.08, 1.45), (0, 4.35, 1.95)))
    parts.append(box(c, M["wood_polish"], (1.6, 0.75, 0.76), (1.8, 3.2, 0.54)))
    parts.extend(_chair(c, M, (1.8, 3.8, 0.16), math.pi))
    for cy_r in (-2.4, -0.4, 1.4):
        for cx_c in (-2.1, 2.1):
            parts.append(box(c, M["wood_polish"], (1.6, 0.52, 0.74), (cx_c, cy_r + 0.35, 0.53)))
            parts.append(box(c, M["wood_polish"], (1.6, 0.36, 0.45), (cx_c, cy_r - 0.28, 0.38)))
    created.append(join_asset(root, "School_Classroom_Interior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "School_Classroom_Interior", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["classroom", "school", "bench", "desk", "board", "vidyalaya", "walkthrough"]})

    # 5. POLICE STATION & JAIL LOCKUP INTERIOR
    c = make_col("Police_Station_Jail_Interior", root)
    parts = build_walkthrough_room(c, M["plaster"], M["concrete"], M["concrete"], 8.6, 8.6, 3.5, door_w=2.4, door_h=2.6, win_mat=M["amber_glow"], glass_mat=M["glass"])
    # Police Blue Sign Fascia & Flashing Red/Blue Beacons
    parts.append(box(c, M["clay_cobalt"], (3.8, 0.14, 0.65), (0, -4.42, 3.05)))
    parts.append(cyl(c, M["red_alert"], 0.14, 0.24, (-1.4, -4.45, 3.55), segs=12))
    parts.append(cyl(c, M["cyan_glow"], 0.14, 0.24, (1.4, -4.45, 3.55), segs=12))
    parts.append(box(c, M["wood_polish"], (1.8, 0.85, 0.76), (-1.8, -0.8, 0.54)))
    parts.extend(_chair(c, M, (-1.8, -0.1, 0.16), math.pi, M["iron"]))
    parts.append(box(c, M["sandstone_buff"], (2.0, 0.08, 1.25), (-4.0, 0.5, 1.85)))
    # Jail cell cage in rear corner with bars & prisoner cot
    parts.extend(arch_portal_wall(c, M["concrete"], 4.4, 3.3, 0.18, 2.8, 2.6, (2.0, 1.6, 0.16)))
    for bx in range(1, 14):
        parts.append(cyl(c, M["iron"], 0.024, 2.6, (0.6 + bx * 0.20, 1.6, 1.46), segs=8))
    parts.append(box(c, M["wood_polish"], (1.8, 0.85, 0.42), (2.4, 3.2, 0.37)))
    created.append(join_asset(root, "Police_Station_Jail_Interior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Police_Station_Jail_Interior", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["police station", "jail", "lockup", "thana", "prison", "desk", "bars", "walkthrough"]})

    # 6. PARLIAMENT LOK SABHA ASSEMBLY HALL INTERIOR
    c = make_col("Parliament_Assembly_Hall_Interior", root)
    parts = [
        cyl(c, M["carpet_royal"], 6.0, 0.20, (0, 0, 0.10), segs=28),
        hollow_dome(c, M["sandstone_buff"], 6.2, (0, 0, 4.2), (1, 1, 0.65), segs=28, thickness=0.22),
    ]
    for ai in range(20):
        ang = ai * 2 * math.pi / 20
        if abs(ang - math.pi * 1.5) > 0.38:  # Open walk-through entrance facing -Y!
            parts.append(box(c, M["sandstone_buff"], (1.85, 0.35, 4.2), (math.cos(ang) * 5.8, math.sin(ang) * 5.8, 2.2), rot=(0, 0, ang + 1.57)))
    parts.append(box(c, M["wood_polish"], (2.2, 1.2, 1.35), (0, 3.8, 0.80)))
    parts.extend(_chair(c, M, (0, 4.6, 0.30), math.pi, M["wood_polish"], M["clay_crimson"]))
    for row_r, n_b in [(2.4, 7), (3.4, 9), (4.4, 11)]:
        for bi in range(n_b):
            ang = 0.25 + (bi / max(1, n_b - 1)) * (math.pi - 0.50)
            px, py = math.cos(ang + math.pi) * row_r, math.sin(ang + math.pi) * row_r + 1.5
            parts.append(box(c, M["leaf_pine"], (0.95, 0.45, 0.68), (px, py, 0.46), rot=(0, 0, ang + 1.57)))
    created.append(join_asset(root, "Parliament_Assembly_Hall_Interior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Parliament_Assembly_Hall_Interior", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["parliament", "lok sabha", "assembly", "sansad", "hall", "benches", "politics", "walkthrough"]})

    # 7. NEWS & PODCAST STUDIO INTERIOR
    c = make_col("News_Podcast_Studio_Interior", root)
    parts = build_walkthrough_room(c, M["iron"], M["asphalt"], M["iron"], 8.0, 7.6, 3.6, door_w=2.8, door_h=2.8, win_mat=M["cyan_glow"], glass_mat=M["glass"])
    parts.append(box(c, M["red_alert"], (2.2, 0.14, 0.55), (0, -3.92, 3.18)))
    parts.append(cyl(c, M["steel"], 0.05, 1.8, (2.6, 0, 4.5), segs=8))
    parts.append(cone(c, M["white_paint"], 0.75, 0.05, 0.35, (2.6, -0.2, 5.2), rot=(1.1, 0, 0), segs=14))
    parts.append(box(c, M["steel"], (3.4, 1.0, 0.92), (0, 1.4, 0.62), bevel=0.06))
    parts.append(box(c, M["cyan_glow"], (3.2, 0.08, 0.14), (0, 0.88, 0.85)))
    parts.extend(_chair(c, M, (-0.75, 2.2, 0.16), math.pi, M["iron"], M["clay_crimson"]))
    parts.extend(_chair(c, M, (0.75, 2.2, 0.16), math.pi, M["iron"], M["clay_cobalt"]))
    parts.append(box(c, M["cyan_glow"], (5.6, 0.14, 2.4), (0, 3.55, 1.8)))
    created.append(join_asset(root, "News_Podcast_Studio_Interior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "News_Podcast_Studio_Interior", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["news studio", "podcast", "tv studio", "anchor", "desk", "chairs", "media", "walkthrough"]})

    # 8. CORPORATE OFFICE CONFERENCE ROOM
    c = make_col("Office_Conference_Room_Interior", root)
    parts = build_walkthrough_room(c, M["white_paint"], M["concrete"], M["white_paint"], 8.2, 8.6, 3.5, door_w=2.4, door_h=2.7, win_mat=M["glass"], glass_mat=M["glass"])
    parts.append(box(c, M["iron"], (8.5, 8.9, 0.24), (0, 0, 3.62)))
    parts.append(box(c, M["cyan_glow"], (3.6, 0.12, 0.35), (0, -4.42, 3.22)))
    parts.append(box(c, M["wood_polish"], (2.0, 4.6, 0.08), (0, 0.4, 0.78), bevel=0.03))
    parts.append(box(c, M["iron"], (0.6, 3.2, 0.74), (0, 0.4, 0.42)))
    for cy_c in (-1.2, 0.0, 1.2, 2.2):
        parts.extend(_chair(c, M, (-1.25, cy_c, 0.16), -math.pi * 0.5, M["iron"], M["iron"]))
        parts.extend(_chair(c, M, (1.25, cy_c, 0.16), math.pi * 0.5, M["iron"], M["iron"]))
    parts.append(box(c, M["cyan_glow"], (3.4, 0.08, 1.8), (0, 4.05, 1.85)))
    created.append(join_asset(root, "Office_Conference_Room_Interior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Office_Conference_Room_Interior", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["office", "conference room", "meeting", "table", "chairs", "corporate", "ceo", "walkthrough"]})

    # 9. RESTAURANT / DHABA DINING HALL INTERIOR
    c = make_col("Restaurant_Dhaba_Dining_Interior", root)
    parts = build_walkthrough_room(c, M["terracotta"], M["sandstone_buff"], M["wood_polish"], 9.0, 8.8, 3.6, door_w=3.6, door_h=2.8, win_mat=M["amber_glow"], glass_mat=M["glass"])
    parts.append(box(c, M["saffron"], (5.2, 1.3, 0.18), (0, -4.9, 2.85), rot=(-0.25, 0, 0)))
    parts.append(box(c, M["amber_glow"], (3.4, 0.14, 0.48), (0, -4.52, 3.25)))
    for dx in (-2.2, 2.2):
        for dy in (-1.4, 1.4):
            parts.extend(_dining_set(c, M, (dx, dy, 0.16)))
            parts.append(cone(c, M["amber_glow"], 0.28, 0.08, 0.22, (dx, dy, 2.85), segs=12))
    parts.append(box(c, M["wood_polish"], (4.6, 0.85, 1.05), (0, 3.4, 0.68)))
    created.append(join_asset(root, "Restaurant_Dhaba_Dining_Interior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Restaurant_Dhaba_Dining_Interior", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["restaurant", "dhaba", "hotel", "cafe", "dining", "tables", "chairs", "walkthrough"]})

    # 10. ROYAL PALACE DARBAR HALL (Scalloped Arches, Crimson Carpet & Golden Throne!)
    c = make_col("Palace_Royal_Darbar_Hall", root)
    parts = build_walkthrough_room(c, M["sandstone_red"], M["marble"], M["marble"], 10.0, 11.0, 4.8, door_w=3.6, door_h=3.8, win_mat=M["amber_glow"], glass_mat=M["glass"])
    for cx_d in (-4.4, 4.4):
        for cy_d in (-4.9, 4.9):
            parts.append(cyl(c, M["sandstone_pink"], 0.35, 1.4, (cx_d, cy_d, 5.5), segs=12))
            parts.append(sphere(c, M["gold"], 0.55, (cx_d, cy_d, 6.4), segs=14))
    parts.append(hollow_dome(c, M["sandstone_pink"], 1.85, (0, 0, 4.8), scale=(1, 1, 1.15), segs=22, thickness=0.18))
    parts.append(box(c, M["carpet_royal"], (2.8, 8.4, 0.04), (0, -0.4, 0.18)))
    parts.append(box(c, M["gold"], (2.2, 1.4, 0.55), (0, 4.0, 0.44)))
    parts.extend(_chair(c, M, (0, 4.2, 0.72), math.pi, M["gold"], M["carpet_royal"]))
    for px in (-3.2, 3.2):
        for py in (-2.5, 0.0, 2.5):
            parts.append(cyl(c, M["sandstone_pink"], 0.28, 4.4, (px, py, 2.38), segs=16))
    parts.append(torus(c, M["gold"], 0.85, 0.08, (0, 0.2, 3.95), segs=24))
    created.append(join_asset(root, "Palace_Royal_Darbar_Hall", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Palace_Royal_Darbar_Hall", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["palace", "darbar", "mahal", "throne", "king", "mughal", "hall", "history", "walkthrough"]})

    # 11. BANK LOBBY & OPEN SAFE VAULT ROOM + 12. SCIENCE FORENSIC LAB
    c = make_col("Bank_Vault_Lobby_Interior", root)
    parts = build_walkthrough_room(c, M["plaster"], M["marble"], M["white_paint"], 8.6, 8.8, 3.6, door_w=2.6, door_h=2.8, win_mat=M["amber_glow"], glass_mat=M["glass"])
    parts.append(box(c, M["gold"], (3.4, 0.14, 0.55), (0, -4.52, 3.18)))
    for cx_b in (-2.4, 2.4):
        parts.append(cyl(c, M["marble"], 0.22, 3.6, (cx_b, -4.55, 1.8), segs=14))
    parts.append(box(c, M["wood_polish"], (4.8, 0.75, 1.15), (-1.2, 0.8, 0.74)))
    parts.append(box(c, M["glass"], (4.6, 0.06, 0.95), (-1.2, 0.8, 1.75)))
    parts.extend(_chair(c, M, (-2.8, -1.8, 0.16), 0.0, M["iron"], M["clay_cobalt"]))
    parts.extend(_chair(c, M, (-2.0, -1.8, 0.16), 0.0, M["iron"], M["clay_cobalt"]))
    # Rear Vault Room with Gold Bars & Cash Stacks
    parts.extend(arch_portal_wall(c, M["steel"], 8.4, 3.4, 0.28, 1.8, 2.4, (0, 2.2, 0.16)))
    parts.append(box(c, M["gold"], (0.8, 0.4, 0.35), (0, 3.6, 0.34)))
    parts.append(box(c, M["leaf_rich"], (0.7, 0.4, 0.30), (-1.2, 3.6, 0.31)))
    created.append(join_asset(root, "Bank_Vault_Lobby_Interior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Bank_Vault_Lobby_Interior", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["bank", "vault", "gold", "cash", "heist", "lobby", "counters", "walkthrough"]})

    c = make_col("Science_Forensic_Lab_Interior", root)
    parts = build_walkthrough_room(c, M["white_paint"], M["concrete"], M["white_paint"], 8.2, 8.2, 3.5, door_w=2.4, door_h=2.6, win_mat=M["cyan_glow"], glass_mat=M["glass"])
    parts.append(box(c, M["cyan_glow"], (3.4, 0.14, 0.45), (0, -4.22, 3.15)))
    parts.append(box(c, M["steel"], (1.6, 1.6, 0.75), (-1.8, 0, 3.88)))
    parts.append(box(c, M["steel"], (1.6, 1.6, 0.75), (1.8, 0, 3.88)))
    parts.append(box(c, M["iron"], (4.6, 0.9, 0.86), (0, 1.4, 0.58)))
    parts.extend(_chair(c, M, (-1.0, 0.6, 0.16), math.pi, M["iron"]))
    parts.extend(_chair(c, M, (1.0, 0.6, 0.16), math.pi, M["iron"]))
    parts.append(cyl(c, M["cyan_glow"], 0.12, 0.36, (-0.8, 1.4, 1.22), segs=14))
    parts.append(cyl(c, M["green_glow"], 0.12, 0.32, (-0.4, 1.4, 1.20), segs=14))
    parts.append(box(c, M["steel"], (0.35, 0.35, 0.55), (0.8, 1.4, 1.28)))
    parts.append(box(c, M["iron"], (0.9, 0.9, 2.2), (3.2, 3.2, 1.26)))
    created.append(join_asset(root, "Science_Forensic_Lab_Interior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Science_Forensic_Lab_Interior", "pack": "14_walkthrough_interiors_buildings.blend", "category": "interiors_walkthrough", "keywords": ["lab", "science", "forensic", "chemistry", "microscope", "room", "research", "walkthrough"]})

    render_pack_preview_grid("14_interiors_walkthrough", created, os.path.join(PREV_DIR, "preview_14_walkthrough_interiors.jpg"), cols_n=4, max_items=12)
    save_catalog_entries("14_interiors_walkthrough", entries)
    out_b = os.path.join(PACKS_DIR, "14_walkthrough_interiors_buildings.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 14 SAVED: {out_b} ({len(created)} walk-through furnished interior buildings)")


if __name__ == "__main__":
    build_pack()
