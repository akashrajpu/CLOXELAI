"""Pack 15: Historical Rajput Warriors, Weapons, Chittorgarh Fort Bastions & Shoorveer VFX Assets (Distilled from QHXfx7C4WUE)."""
import math
import os
import sys
_CUR_DIR = os.path.dirname(os.path.abspath(__file__))
if _CUR_DIR not in sys.path:
    sys.path.insert(0, _CUR_DIR)
import bpy
import bmesh
from mathutils import Vector
from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset, link,
    box, cyl, cone, sphere, torus, tube_curve, loft_tube_mesh, fuse_sculpt_mesh,
    hollow_dome, arch_portal_wall, sculpt_posed_human_from_vault,
    render_pack_preview_grid, save_catalog_entries
)
from shoorveer_rigs import (
    _ashlar_wall_mesh, _ashlar_watchtower_mesh, _voussoir_arch_wall,
    _chhatri_pavilion, _fractured_crag_rock, _build_equine_mesh_parts,
    _build_waving_cape, _waving_bhagwa_flag, build_photoreal_aravalli_ridge
)


def _talwar_parts(c, M, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Build detailed Rajput Talwar / Khanda broadsword with fuller-grooved Damascus blade, diamond gold guard & lotus pommel."""
    cx, cy, cz = loc
    tmp_col = make_col("_TalwarTmp", c)
    # Sculpted tapered curved blade via bmesh (clean diamond cross-section with fuller bevel)
    bm = bmesh.new()
    n_steps = 16
    rings = []
    for i in range(n_steps):
        t = i / (n_steps - 1)
        z = 0.0 + t * 1.15 * scale
        curve_y = 0.045 * scale * (t ** 1.8)
        half_w = (0.048 - 0.014 * (t ** 1.5)) * scale if t < 0.86 else max(0.002, (1.0 - t) / 0.14 * 0.036 * scale)
        thick = (0.011 - 0.005 * t) * scale
        mid_ridge = thick * 0.55
        pts = [
            (0.0, curve_y - half_w, z),          # back spine
            (thick * 0.65, curve_y - half_w * 0.45, z),
            (mid_ridge, curve_y, z),             # central fuller crease
            (thick * 0.65, curve_y + half_w * 0.45, z),
            (0.0, curve_y + half_w, z),          # sharp edge
            (-thick * 0.65, curve_y + half_w * 0.45, z),
            (-mid_ridge, curve_y, z),
            (-thick * 0.65, curve_y - half_w * 0.45, z),
        ]
        rings.append([bm.verts.new(p) for p in pts])
    for i in range(n_steps - 1):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(len(r0)):
            kn = (k + 1) % len(r0)
            f = bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
            f.smooth = True
    tip_v = bm.verts.new((0.0, 0.055 * scale, 1.24 * scale))
    for k in range(len(rings[-1])):
        kn = (k + 1) % len(rings[-1])
        f = bm.faces.new((rings[-1][k], rings[-1][kn], tip_v))
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("TalwarBlade_Mesh")
    bm.to_mesh(me)
    bm.free()
    blade = bpy.data.objects.new("TalwarBlade", me)
    blade.data.materials.append(M["damascus_blade"])
    link(blade, tmp_col)

    # Hammered Gold Rajput Quillon Guard, Central Diamond Boss, Ribbed Grip & Disc Pommel
    pts_sub = [
        blade,
        cone(tmp_col, M["chiseled_gold_3d"], 0.055 * scale, 0.008 * scale, 0.09 * scale, (0, 0, 0.03 * scale), segs=4, smooth=False),
        box(tmp_col, M["chiseled_gold_3d"], (0.042 * scale, 0.25 * scale, 0.034 * scale), (0, 0, -0.01 * scale), bevel=0.008 * scale),
        sphere(tmp_col, M["chiseled_gold_3d"], 0.030 * scale, (0, -0.135 * scale, -0.028 * scale), segs=12),
        sphere(tmp_col, M["chiseled_gold_3d"], 0.030 * scale, (0, 0.135 * scale, -0.028 * scale), segs=12),
        cyl(tmp_col, M["chiseled_gold_3d"], 0.024 * scale, 0.19 * scale, (0, 0, -0.115 * scale), segs=14),
        cyl(tmp_col, M["chiseled_gold_3d"], 0.048 * scale, 0.024 * scale, (0, 0, -0.22 * scale), segs=18),
        cone(tmp_col, M["chiseled_gold_3d"], 0.022 * scale, 0.003 * scale, 0.04 * scale, (0, 0, -0.25 * scale), rot=(math.pi, 0, 0), segs=12),
    ]
    for ri in range(4):
        pts_sub.append(torus(tmp_col, M["gold"], 0.026 * scale, 0.004 * scale, (0, 0, (-0.05 - ri * 0.04) * scale), segs=14))
    ob = join_asset(c, "Talwar_TempJoin", pts_sub)
    ob.location = (cx, cy, cz)
    ob.rotation_euler = rot
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
    bpy.data.collections.remove(tmp_col)
    return [ob]


def _make_helmet_mesh(c, M, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Build weathered Corinthian/Rajput Topa battle helmet with flared cheekguards & nasal guard."""
    bm = bmesh.new()
    rings_v = []
    segs = 24
    # Crown dome -> brow -> cheekguard wrap (leaving face T-opening cleanly open in -Y!)
    for zi, (z_f, r_f, cut_front) in enumerate([
        (0.55, 0.00, 0.0), (0.50, 0.14, 0.0), (0.40, 0.24, 0.0), (0.28, 0.265, 0.0),
        (0.16, 0.26, 0.22), (0.04, 0.24, 0.34), (-0.08, 0.27, 0.38),
    ]):
        row = []
        for si in range(segs):
            ang = 2 * math.pi * si / segs
            # Shift front opening toward -Y (ang ~ -pi/2 = 1.5*pi)
            d_front = abs(((ang - 1.5 * math.pi + math.pi) % (2 * math.pi)) - math.pi)
            rx = r_f * scale * (0.92 if abs(math.cos(ang)) > 0.5 else 1.04)
            ry = r_f * scale * 1.06
            if cut_front > 0 and d_front < cut_front * math.pi:
                # Pull front opening outward subtly and skip cheek gap later via face filter
                ry *= 0.94
            row.append((bm.verts.new((math.cos(ang) * rx, math.sin(ang) * ry, z_f * scale)), d_front < cut_front * math.pi))
        rings_v.append(row)
    for ri in range(len(rings_v) - 1):
        r0, r1 = rings_v[ri], rings_v[ri + 1]
        for si in range(segs):
            sn = (si + 1) % segs
            if r1[si][1] and r1[sn][1]:
                continue  # Leave face visor/cheek aperture open!
            f = bm.faces.new((r0[si][0], r0[sn][0], r1[sn][0], r1[si][0]))
            f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("RajputHelmet_Mesh")
    bm.to_mesh(me)
    bm.free()
    shell = bpy.data.objects.new("RajputHelmet_Shell", me)
    shell.data.materials.append(M["armor_bronze"])
    link(shell, c)
    sd = shell.modifiers.new("Thick", "SOLIDIFY")
    sd.thickness = 0.025 * scale
    sd.offset = -1.0
    parts = [
        shell,
        box(c, M["chiseled_gold_3d"], (0.036 * scale, 0.035 * scale, 0.14 * scale), (0, -0.255 * scale, 0.11 * scale)),  # Nasal guard
        box(c, M["chiseled_gold_3d"], (0.035 * scale, 0.42 * scale, 0.07 * scale), (0, 0.02 * scale, 0.56 * scale), bevel=0.01 * scale),  # Top crest ridge
        cone(c, M["gold"], 0.04 * scale, 0.005 * scale, 0.15 * scale, (0, 0, 0.62 * scale), segs=10),  # Kalgi top spike
    ]
    ob = join_asset(c, "HelmetTemp", parts)
    ob.location = loc
    ob.rotation_euler = rot
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
    return ob


def _scalloped_arch_parts(c, M, width=5.0, height=3.8, arch_w=3.2, lobes=9, loc=(0, 0, 0)):
    """Build true 3D multi-foil cusped/scalloped Rajput palace archway (Mehrab) open cleanly inside."""
    cx, cy, cz = loc
    parts = []
    pier_w = (width - arch_w) * 0.5
    for sx in (-1, 1):
        px = cx + sx * (arch_w * 0.5 + pier_w * 0.5)
        parts.append(box(c, M["carved_sandstone_dark"], (pier_w, 0.45, height), (px, cy, cz + height * 0.5)))
        parts.append(cyl(c, M["carved_sandstone_dark"], 0.16, height * 0.78, (cx + sx * (arch_w * 0.5 + 0.04), cy - 0.18, cz + height * 0.39), segs=8))
    parts.append(box(c, M["carved_sandstone_dark"], (width + 0.3, 0.50, 0.55), (cx, cy, cz + height - 0.275)))
    arch_r = arch_w * 0.52
    arch_cy = cz + height * 0.62
    for li in range(lobes):
        ang = 0.08 + (li / max(1, lobes - 1)) * (math.pi - 0.16)
        lx = cx + math.cos(ang) * arch_r
        lz = arch_cy + math.sin(ang) * (height * 0.30)
        parts.append(sphere(c, M["carved_sandstone_dark"], 0.26, (lx, cy, lz), scale=(1.0, 0.85, 1.0), segs=12))
    return parts


def _textured_plane(c, M_mat, name, size_x, size_y, loc=(0, 0, 0), rot=(0, 0, 0), wave_amp=0.0, swallow_tail=False):
    """Build crisp UV-mapped curved/waving panel (parchment map or fluttering Bhagwa war banner)."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    nx, ny = 14, 10
    grid = []
    for iy in range(ny + 1):
        v = iy / ny
        row = []
        for ix in range(nx + 1):
            u = ix / nx
            px = (u - 0.5) * size_x
            pz = (v - 0.5) * size_y
            if swallow_tail and u > 0.72 and abs(v - 0.5) < 0.26:
                px -= (0.26 - abs(v - 0.5)) * 0.65 * size_x
            py = math.sin(u * 6.5) * wave_amp if wave_amp > 0 else 0.0
            row.append((bm.verts.new((px, py, pz)), (u, v)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            a, ua = grid[iy][ix]
            b, ub = grid[iy][ix + 1]
            c_v, uc = grid[iy + 1][ix + 1]
            d, ud = grid[iy + 1][ix]
            f = bm.faces.new((a, b, c_v, d))
            f.smooth = True
            for lp, uv in zip(f.loops, (ua, ub, uc, ud)):
                lp[uv_layer].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(M_mat)
    ob.location = loc
    ob.rotation_euler = rot
    link(ob, c)
    return ob


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack15_HistoricalWarriors")
    entries, created = [], []

    # 1. RANA SANGA RAJPUT WARRIOR (Hero MakeHuman + Layered Kavach Armor + Pagdi + Talwar + Stance!)
    c = make_col("Rana_Sanga_Rajput_Warrior", root)
    rana_aims = [
        ("upperarm01.R", (-0.55, -0.35, -0.65)),
        ("lowerarm01.R", (-0.30, -0.78, 0.20)),
        ("upperarm01.L", (0.42, -0.15, -0.82)),
        ("lowerarm01.L", (0.28, -0.45, -0.65)),
    ]
    parts, st = sculpt_posed_human_from_vault(c, "Human_man_villager_kurta", override_mat=None, world_aims=rana_aims, scale=1.05, loc=(0, 0, 0))
    for ob_p in parts:
        if any(k in ob_p.name.lower() for k in ("pant", "jean", "tunic", "human_m")):
            for mi in range(len(ob_p.data.materials)):
                mn = ob_p.data.materials[mi].name.lower() if ob_p.data.materials[mi] else ""
                if any(ck in mn for ck in ("pant", "jean", "cloth", "tunic", "fabric")):
                    ob_p.data.materials[mi] = M["carpet_royal"] if "tunic" in mn else M["armor_steel"]
    head_z = st["top_z"]
    hx, hy = st["head_xy"]
    bw = st.get("bones", {})
    ua_r = Vector(bw.get("upperarm01.R", {}).get("head", (-0.21, -0.02, 1.48)))
    ua_l = Vector(bw.get("upperarm01.L", {}).get("head", (0.21, -0.02, 1.48)))
    la_r_h = Vector(bw.get("lowerarm01.R", {}).get("head", (-0.30, -0.10, 1.24)))
    la_r_t = Vector(bw.get("lowerarm01.R", {}).get("tail", (-0.26, -0.32, 1.15)))
    la_l_h = Vector(bw.get("lowerarm01.L", {}).get("head", (0.28, -0.06, 1.22)))
    la_l_t = Vector(bw.get("lowerarm01.L", {}).get("tail", (0.28, -0.22, 1.06)))
    hand_r = Vector(bw.get("hand.R", {}).get("head", tuple(la_r_t)))
    def _vambrace(p0, p1):
        mid = (p0 + p1) * 0.5
        dvec = p1 - p0
        rot_e = dvec.normalized().to_track_quat("Z", "Y").to_euler()
        return cyl(c, M["armor_steel"], 0.056, max(0.16, dvec.length * 0.85), tuple(mid), rot=tuple(rot_e), segs=12)
    parts.extend([
        # Sculpted Bronze Kavach Breastplate + 6 Brass Chest Medallions + Crimson Kamarbandh + Flared Baktar Skirt
        cyl(c, M["armor_bronze"], 0.195, 0.36, (0, -0.02, 1.32), segs=18),
        torus(c, M["chiseled_gold_3d"], 0.205, 0.028, (0, -0.02, 1.48), segs=18),
        cyl(c, M["clay_crimson"], 0.205, 0.13, (0, -0.02, 1.04), segs=18),
        cone(c, M["armor_bronze"], 0.30, 0.19, 0.42, (0, -0.02, 0.78), segs=16),
        # Shoulder Pauldrons & Forearm Steel Vambrace Gauntlets snapped onto exact bone transforms!
        sphere(c, M["armor_bronze"], 0.092, tuple(ua_r), scale=(1.05, 0.95, 0.75), segs=14),
        sphere(c, M["armor_bronze"], 0.092, tuple(ua_l), scale=(1.05, 0.95, 0.75), segs=14),
        _vambrace(la_r_h, la_r_t),
        _vambrace(la_l_h, la_l_t),
        # Rajput Pagdi Turban + Steel Topa Helmet Dome + Saffron Plume (Kalgi) + Handlebar Moustache
        torus(c, M["saffron"], 0.125, 0.042, (hx, hy, head_z - 0.05), rot=(0.12, -0.1, 0), segs=18),
        torus(c, M["clay_crimson"], 0.115, 0.036, (hx, hy, head_z - 0.01), rot=(-0.10, 0.12, 0.4), segs=18),
        sphere(c, M["armor_steel"], 0.095, (hx, hy, head_z + 0.02), segs=14),
        cone(c, M["chiseled_gold_3d"], 0.022, 0.003, 0.11, (hx, hy, head_z + 0.14), segs=10),
        cone(c, M["marigold"], 0.045, 0.006, 0.12, (hx + 0.10, hy - 0.04, head_z + 0.03), rot=(0, 0.7, 0.2), segs=8),
        tube_curve(c, M["hoof_black"], [(hx - 0.06, hy - 0.11, head_z - 0.11), (hx - 0.02, hy - 0.13, head_z - 0.10), (hx + 0.02, hy - 0.13, head_z - 0.10), (hx + 0.06, hy - 0.11, head_z - 0.11)], rad=0.012),
    ])
    for bz in (1.24, 1.34, 1.43):
        for bx in (-0.085, 0.085):
            parts.append(cyl(c, M["chiseled_gold_3d"], 0.022, 0.022, (bx, -0.205, bz), rot=(math.pi / 2, 0, 0), segs=10))
    # Right-hand Rajput Talwar snapped right inside hand.R grip!
    parts.extend(_talwar_parts(c, M, loc=tuple(hand_r + Vector((0.0, -0.04, -0.02))), rot=(math.radians(118), math.radians(-18), math.radians(12)), scale=0.88))
    created.append(join_asset(root, "Rana_Sanga_Rajput_Warrior", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Rana_Sanga_Rajput_Warrior", "pack": "15_historical_warriors_weapons.blend", "category": "historical_warriors", "keywords": ["rana sanga", "rajput", "warrior", "yoddha", "maharana", "king", "armor", "sword", "india", "history"]})

    # 2. RAJPUT TALWAR GOLD HILT (Macro Hero Broadsword from 02:32)
    c = make_col("Rajput_Talwar_Gold_Hilt", root)
    parts = _talwar_parts(c, M, loc=(0, 0, 0.45), rot=(0, 0, 0), scale=1.45)
    created.append(join_asset(root, "Rajput_Talwar_Gold_Hilt", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Rajput_Talwar_Gold_Hilt", "pack": "15_historical_warriors_weapons.blend", "category": "historical_weapons", "keywords": ["talwar", "sword", "khanda", "blade", "weapon", "rajput", "gold hilt"]})

    # 3. CROSSED KHANDA SWORDS EMBLEM (02:42 & 02:50)
    c = make_col("Crossed_Khanda_Swords_Emblem", root)
    parts = _talwar_parts(c, M, loc=(-0.42, 0, 0.48), rot=(0, math.radians(38), 0), scale=1.35)
    parts.extend(_talwar_parts(c, M, loc=(0.42, 0, 0.48), rot=(0, math.radians(-38), 0), scale=1.35))
    created.append(join_asset(root, "Crossed_Khanda_Swords_Emblem", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Crossed_Khanda_Swords_Emblem", "pack": "15_historical_warriors_weapons.blend", "category": "historical_weapons", "keywords": ["crossed swords", "khanda", "talwar", "war", "emblem", "shoorveer", "clash"]})

    # 4. WAR ARROW GROUND IMPACT (01:04 / 02:08 - Flanged War Arrowhead Shattering Cracked Sandstone Mound!)
    c = make_col("War_Arrow_Ground_Impact", root)
    parts = [
        sphere(c, M["sandstone_red"], 0.95, (0, 0, 0.05), scale=(1.25, 1.25, 0.32), segs=22, displace=0.06),
    ]
    for fi in range(6):
        fang = fi * math.pi / 3 + 0.3
        parts.append(box(c, M["iron"], (0.045, 0.72, 0.07), (math.cos(fang) * 0.38, math.sin(fang) * 0.38, 0.34), rot=(0, 0, fang + 1.57)))
    # Bold 4-Flanged Barbed Steel Arrowhead + Collar + Fletched Wooden Shaft built straight along Z & rotated together!
    arrow_tmp = make_col("_ArrowCol", c)
    ar_parts = [
        cyl(arrow_tmp, M["gold"], 0.095, 0.22, (0, 0, 1.16), segs=12),
        cyl(arrow_tmp, M["wood_polish"], 0.065, 1.65, (0, 0, 2.08), segs=12),
        cone(arrow_tmp, M["armor_steel"], 0.34, 0.01, 1.05, (0, 0, 0.525), rot=(math.pi, 0, 0), segs=4, smooth=False),
    ]
    ar_joined = join_asset(c, "JoinedWarArrow", ar_parts)
    ar_joined.location = (0, 0, 0.18)
    ar_joined.rotation_euler = (math.radians(-26), math.radians(28), 0)
    bpy.ops.object.select_all(action="DESELECT")
    ar_joined.select_set(True)
    bpy.context.view_layer.objects.active = ar_joined
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
    bpy.data.collections.remove(arrow_tmp)
    parts.append(ar_joined)
    created.append(join_asset(root, "War_Arrow_Ground_Impact", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "War_Arrow_Ground_Impact", "pack": "15_historical_warriors_weapons.blend", "category": "historical_weapons", "keywords": ["arrow", "baan", "dhanush", "war arrow", "impact", "cracks", "shoorveer"]})

    # 5. CHITTORGARH FORT BASTION GATEWAY (Photoreal Ashlar Masonry Wall + Eroded Watchtower + Fluted Chhatri + Bhagwa Flag!)
    c = make_col("Chittorgarh_Fort_Bastion_Gateway", root)
    tw = _ashlar_watchtower_mesh(c, M["pbr_rock_cracked"], "VaultBurj", radius=1.75, height=5.0, rings=12, segs=18, ruined=True, seed=23)
    tw.location = (-2.6, 0.3, 0.0)
    wl = _ashlar_wall_mesh(c, M["pbr_castle_broken"], "VaultWall", width=5.6, height=3.6, depth=0.85, rows=9, ruined_ends=True, seed=11)
    wl.location = (1.6, 0.2, 0.0)
    parts = [tw, wl] + _chhatri_pavilion(c, M, loc=(-2.6, 0.3, 4.9), scale=0.68)
    parts.append(_fractured_crag_rock(c, M["pbr_rock_cracked"], "BastionCliffBase", (4.5, 2.5, 1.0), (-0.8, 0.2, -0.2), seed=7))
    parts.append(cyl(c, M["steel"], 0.04, 3.2, (-0.5, 0.2, 5.2), segs=8))
    parts.append(_textured_plane(c, M["bhagwa_flag"], "FortBhagwaFlag", 1.85, 1.05, loc=(0.4, 0.2, 6.2), wave_amp=0.10, swallow_tail=True))
    created.append(join_asset(root, "Chittorgarh_Fort_Bastion_Gateway", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Chittorgarh_Fort_Bastion_Gateway", "pack": "15_historical_warriors_weapons.blend", "category": "historical_forts", "keywords": ["chittorgarh", "fort", "qila", "kumbhalgarh", "bastion", "chhatri", "bhagwa flag", "rajasthan", "walkthrough"]})

    # 6. RAJPUT SCALLOPED ARCH PORTAL (Photoreal Voussoir Stone Masonry Archway + Carved Scallop + Parchment)
    c = make_col("Rajput_Scalloped_Arch_Portal", root)
    parts = _voussoir_arch_wall(c, M["pbr_castle_broken"], M["pbr_rock_cracked"], width=6.4, height=4.4, depth=0.80, arch_w=3.2, arch_h=3.2, seed=31)
    parts.append(_textured_plane(c, M["parchment_map"], "ScallopedScrollBack", 4.2, 3.0, loc=(0, 1.1, 1.7), wave_amp=0.04, swallow_tail=False))
    created.append(join_asset(root, "Rajput_Scalloped_Arch_Portal", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Rajput_Scalloped_Arch_Portal", "pack": "15_historical_warriors_weapons.blend", "category": "historical_forts", "keywords": ["rajput arch", "mehrab", "scalloped arch", "portal", "parchment", "mewar", "frame", "walkthrough"]})

    # 7. SURYA CHAKRA WAR WHEEL (00:44 - Carved Sun-Blade Chakra Shield!)
    c = make_col("Surya_Chakra_War_Wheel", root)
    parts = [
        cyl(c, M["carved_sandstone_dark"], 1.35, 0.14, (0, 0, 1.8), rot=(math.pi / 2, 0, 0), segs=32),
        torus(c, M["armor_bronze"], 1.35, 0.11, (0, -0.05, 1.8), rot=(math.pi / 2, 0, 0), segs=32),
        torus(c, M["chiseled_gold_3d"], 0.96, 0.08, (0, -0.08, 1.8), rot=(math.pi / 2, 0, 0), segs=28),
        cyl(c, M["sandstone_red"], 0.85, 0.10, (0, -0.06, 1.8), rot=(math.pi / 2, 0, 0), segs=24),
        sphere(c, M["chiseled_gold_3d"], 0.24, (0, -0.10, 1.8), scale=(1, 0.45, 1), segs=16),
    ]
    for ri in range(16):
        ang = ri * 2 * math.pi / 16
        px, pz = math.cos(ang) * 1.56, 1.8 + math.sin(ang) * 1.56
        parts.append(cone(c, M["armor_steel"], 0.16, 0.01, 0.48, (px, -0.02, pz), rot=(0, -ang + math.pi * 0.5, 0), segs=4, smooth=False))
        # Engraved geometric studs on inner bronze ring
        sx, sz = math.cos(ang) * 1.15, 1.8 + math.sin(ang) * 1.15
        parts.append(box(c, M["chiseled_gold_3d"], (0.09, 0.09, 0.09), (sx, -0.10, sz), rot=(0, ang, 0)))
    created.append(join_asset(root, "Surya_Chakra_War_Wheel", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Surya_Chakra_War_Wheel", "pack": "15_historical_warriors_weapons.blend", "category": "historical_weapons", "keywords": ["surya chakra", "chakra", "shield", "wheel", "shoorveer", "sun", "emblem"]})

    # 8. RAJPUT BRONZE WAR HELMET (02:28 & 02:40 - Pitted Topa Helm)
    c = make_col("Rajput_Bronze_War_Helmet", root)
    parts = [_make_helmet_mesh(c, M, loc=(0, 0, 0.35), scale=2.2)]
    created.append(join_asset(root, "Rajput_Bronze_War_Helmet", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Rajput_Bronze_War_Helmet", "pack": "15_historical_warriors_weapons.blend", "category": "historical_weapons", "keywords": ["helmet", "topa", "war helmet", "armor", "rajput", "bronze"]})

    # 9. EKLING CARVED STONE FRIEZE GATE (02:12 / 03:16)
    c = make_col("Ekling_Carved_Stone_Frieze_Gate", root)
    parts = [
        box(c, M["carved_sandstone_dark"], (6.2, 0.65, 0.62), (0, 0, 3.2)),
        box(c, M["carved_sandstone_dark"], (6.2, 0.65, 0.62), (0, 0, 0.31)),
        torus(c, M["carved_sandstone_dark"], 1.55, 0.24, (0, 0.2, 1.75), rot=(math.pi / 2, 0, 0), segs=28),
    ]
    for fx in range(-5, 6):
        parts.append(box(c, M["sandstone_buff"], (0.34, 0.14, 0.34), (fx * 0.52, -0.34, 3.2), bevel=0.02))
        parts.append(box(c, M["sandstone_buff"], (0.34, 0.14, 0.34), (fx * 0.52, -0.34, 0.31), bevel=0.02))
    created.append(join_asset(root, "Ekling_Carved_Stone_Frieze_Gate", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Ekling_Carved_Stone_Frieze_Gate", "pack": "15_historical_warriors_weapons.blend", "category": "historical_forts", "keywords": ["ekling", "frieze", "carved stone", "temple gate", "mewar", "shoorveer"]})

    # 10. RAJPUT CAVALRY RIDER & WAR HORSE (Anatomical Marwari Steed + Draped Jhool + Chanfron + Mounted MakeHuman Rider!)
    c = make_col("Rajput_Cavalry_Rider_Horse", root)
    horse_mesh = _build_equine_mesh_parts(c, M)
    rider_aims = [
        ("upperleg01.L", (-0.42, -0.35, -0.78)), ("lowerleg01.L", (-0.18, 0.25, -0.92)),
        ("upperleg01.R", (0.42, -0.35, -0.78)), ("lowerleg01.R", (0.18, 0.25, -0.92)),
        ("upperarm01.R", (-0.48, -0.35, 0.45)), ("lowerarm01.R", (-0.28, -0.25, 0.88)),
    ]
    r_parts, _ = sculpt_posed_human_from_vault(c, "Human_man_villager_kurta", world_aims=rider_aims, scale=0.92, loc=(0, -0.10, 0.44), z_rot=math.pi)
    rider_parts = [horse_mesh] + r_parts + [
        box(c, M["carpet_royal"], (0.58, 0.82, 0.14), (0, -0.12, 1.34), bevel=0.05),
        box(c, M["chiseled_gold_3d"], (0.09, 0.03, 0.30), (0, 1.33, 1.81), rot=(math.radians(55), 0, 0), bevel=0.008),
        cyl(c, M["armor_bronze"], 0.18, 0.40, (0, -0.10, 1.56), segs=14),
        torus(c, M["saffron"], 0.096, 0.030, (0, -0.06, 1.98), rot=(0.14, -0.08, 0), segs=16),
        cyl(c, M["wood_polish"], 0.024, 2.8, (0.28, -0.04, 2.15), rot=(0.22, 0, 0), segs=8),
        _textured_plane(c, M["bhagwa_flag"], "CavalryBanner", 1.25, 0.68, loc=(0.28, -0.28, 3.15), rot=(0, 0, math.pi * 0.5), wave_amp=0.08, swallow_tail=True),
    ]
    created.append(join_asset(root, "Rajput_Cavalry_Rider_Horse", rider_parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Rajput_Cavalry_Rider_Horse", "pack": "15_historical_warriors_weapons.blend", "category": "historical_warriors", "keywords": ["cavalry", "horse", "chetak", "rider", "rajput", "bhala", "war banner", "silhouette"]})

    # 11. ARAVALLI BATTLEFIELD & BLOOD MOON SET (Ridged Mountain Terrain + Cratered Moon + Crags!)
    c = make_col("Aravalli_Battlefield_BloodMoon_Set", root)
    parts = build_photoreal_aravalli_ridge(c, M, loc=(0, 0, 0), show_moon=True)
    created.append(join_asset(root, "Aravalli_Battlefield_BloodMoon_Set", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Aravalli_Battlefield_BloodMoon_Set", "pack": "15_historical_warriors_weapons.blend", "category": "historical_forts", "keywords": ["aravalli", "battlefield", "khanwa", "haldighati", "blood moon", "terrain", "ridge", "war"]})

    # 12. MEWAR PARCHMENT WAR MAP (02:22 / 03:06)
    c = make_col("Mewar_Parchment_War_Map", root)
    parts = [
        _textured_plane(c, M["parchment_map"], "MewarMapSheet", 4.6, 3.4, loc=(0, 0, 1.8), rot=(math.radians(24), 0, 0), wave_amp=0.04, swallow_tail=False),
        cyl(c, M["wood_polish"], 0.08, 3.7, (-2.35, 0.05, 1.8), rot=(math.radians(24), 0, 0), segs=12),
        cyl(c, M["wood_polish"], 0.08, 3.7, (2.35, 0.05, 1.8), rot=(math.radians(24), 0, 0), segs=12),
    ]
    created.append(join_asset(root, "Mewar_Parchment_War_Map", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mewar_Parchment_War_Map", "pack": "15_historical_warriors_weapons.blend", "category": "historical_maps", "keywords": ["mewar", "chittorgarh", "khanwa", "haldighati", "rajasthan", "parchment map", "scroll", "historical map"]})

    # 13. AGNI FIRE RING EMBLEM (02:46)
    c = make_col("Agni_Fire_Ring_Emblem", root)
    parts = [
        torus(c, M["ember_fire_glow"], 1.35, 0.16, (0, 0, 1.75), rot=(math.pi / 2, 0, 0), segs=28),
    ]
    for fi in range(22):
        ang = fi * 2 * math.pi / 22
        fx, fz = math.cos(ang) * 1.48, 1.75 + math.sin(ang) * 1.48
        parts.append(cone(c, M["ember_fire_glow"], 0.18, 0.01, 0.58 + (fi % 3) * 0.22, (fx, 0, fz), rot=(0, -ang + math.pi * 0.5, 0), segs=6))
    created.append(join_asset(root, "Agni_Fire_Ring_Emblem", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Agni_Fire_Ring_Emblem", "pack": "15_historical_warriors_weapons.blend", "category": "historical_vfx", "keywords": ["fire ring", "agni", "flames", "emblem", "shoorveer", "vfx"]})

    # 14. WARRIOR ARMORED GAUNTLET GRIP (00:08 / 02:48 - Close-Up Vambrace Forearm + Hilt Grip!)
    c = make_col("Warrior_Armored_Gauntlet_Grip", root)
    parts = [
        cyl(c, M["armor_bronze"], 0.14, 0.65, (0, 0.35, 1.15), rot=(1.35, 0.15, 0), segs=16),
        torus(c, M["armor_steel"], 0.155, 0.032, (0, 0.12, 1.08), rot=(1.35, 0.15, 0), segs=16),
        sphere(c, M["armor_bronze"], 0.145, (0, -0.04, 1.02), segs=14),
    ] + _talwar_parts(c, M, loc=(0, -0.08, 1.02), rot=(math.radians(115), 0, math.radians(-15)), scale=1.05)
    created.append(join_asset(root, "Warrior_Armored_Gauntlet_Grip", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Warrior_Armored_Gauntlet_Grip", "pack": "15_historical_warriors_weapons.blend", "category": "historical_weapons", "keywords": ["gauntlet", "armor hand", "sword grip", "vambrace", "warrior arm", "closeup"]})

    # 15. RAJPUT CHHATRI & BHAGWA MAST (Fluted 16-ribbed Peeling Plaster Chhatri + Corbel Capitals + Bhagwa Dhwaj!)
    c = make_col("Rajput_Chhatri_Bhagwa_Mast", root)
    parts = _chhatri_pavilion(c, M, loc=(0, 0, 0), scale=1.0)
    parts.extend([
        cyl(c, M["steel"], 0.045, 4.4, (-1.95, 0, 2.2), segs=8),
        _textured_plane(c, M["bhagwa_flag"], "ChhatriBhagwaFlag", 2.0, 1.15, loc=(-0.95, 0, 3.8), wave_amp=0.12, swallow_tail=True),
    ])
    created.append(join_asset(root, "Rajput_Chhatri_Bhagwa_Mast", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Rajput_Chhatri_Bhagwa_Mast", "pack": "15_historical_warriors_weapons.blend", "category": "historical_forts", "keywords": ["chhatri", "bhagwa", "flag", "dhwaj", "rajput", "pavilion", "dome", "walkthrough"]})

    render_pack_preview_grid("15_historical_warriors", created, os.path.join(PREV_DIR, "preview_15_historical_warriors.jpg"), cols_n=5, max_items=15)
    save_catalog_entries("15_historical_warriors", entries)
    out_b = os.path.join(PACKS_DIR, "15_historical_warriors_weapons.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 15 SAVED: {out_b} ({len(created)} Rana Sanga Shoorveer 3D assets)")


if __name__ == "__main__":
    build_pack()
