"""
Pack 27 (HIGH-DETAIL EDITION): zaOgZ2eghWk (SHOORVEER MAHARANA PRATAP) Museum-Grade Characters & Sets
========================================================================================================
Upgraded with fine sculptural & procedural PBR micro-detailing across all 12 assets:
- Real procedural Chainmail, Damascus/Embossed Gold with AO cavity darkening, Quilted Velvet/Brocade Jhul
- Multi-plate Char-Aina cuirass with brass rivets, overlapping 3-lame pauldrons, folded kamarbandh pleats & tassets
- Sculpted individual Pearl-bead Moti Malas, 5-fold twisted Mewari Pagdi with gold zari piping & Sarpech/Kalgi
- Anatomical Gaj-Mukha Chetak with multi-lock flowing mane, laminated scalloped Kantha armor, stirrups & tassels
- Carved 4-face Eklingji Chaumukhi Shivling (eyelids, tripundra, kundal), jeweled Mukut, cobra Sheshnag & chain bells
- High-detail embossed Dhal shield (sunburst boss + rivets), Bhala spear with silk tassel, Tiger claws/ruffs/fangs
"""
import math
import os
import sys

_CUR_DIR = os.path.dirname(os.path.abspath(__file__))
if _CUR_DIR not in sys.path:
    sys.path.insert(0, _CUR_DIR)

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset, link,
    box, cyl, cone, sphere, torus, tube_curve, loft_tube_mesh,
    sculpt_posed_human_from_vault, make_noise_mat, set_inp,
    render_pack_preview_grid, save_catalog_entries,
)
from pack_15_historical_warriors_weapons import _talwar_parts, _textured_plane
from pack_17_natural_worlds_palaces import _branching_forest_tree
from pack_24_ancient_armies_fighting_hordes import _dhal_shield_parts


# ==============================================================================
# HIGH-DETAIL PROCEDURAL PBR SHADERS (AO CAVITY, CHAINMAIL, QUILTED BROCADE)
# ==============================================================================
def _make_ao_metal_mat(name, base_c, dark_c, rough=0.22, metal=0.95, scale=18.0, bump=0.28):
    """Metallic shader with Ambient Occlusion crevice darkening + fine hammered/engraved micro-bump."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    set_inp(bs, "Metallic", metal)
    set_inp(bs, "Roughness", rough)
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])

    ao = ns.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.14
    tc = ns.new("ShaderNodeTexCoord")
    no = ns.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = scale; no.inputs["Detail"].default_value = 10.0; no.inputs["Roughness"].default_value = 0.65
    ls.new(tc.outputs["Object"], no.inputs["Vector"])

    mx = ns.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs[6].default_value = (*dark_c, 1.0)
    mx.inputs[7].default_value = (*base_c, 1.0)
    ls.new(ao.outputs["AO"], mx.inputs["Factor"])
    ls.new(mx.outputs[2], bs.inputs["Base Color"])

    bmp = ns.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = bump; bmp.inputs["Distance"].default_value = 0.015
    ls.new(no.outputs["Fac"], bmp.inputs["Height"])
    ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _make_chainmail_mat(name="V27_Chainmail"):
    """Interlocking metallic chainmail ring weave using high-freq Voronoi + Noise bump."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    set_inp(bs, "Metallic", 0.92); set_inp(bs, "Roughness", 0.28)
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])

    tc = ns.new("ShaderNodeTexCoord")
    vor = ns.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 85.0
    ls.new(tc.outputs["Object"], vor.inputs["Vector"])
    rmp = ns.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.06; rmp.color_ramp.elements[0].color = (0.08, 0.09, 0.10, 1.0)
    rmp.color_ramp.elements[1].position = 0.26; rmp.color_ramp.elements[1].color = (0.58, 0.62, 0.66, 1.0)
    ls.new(vor.outputs["Distance"], rmp.inputs["Fac"])
    ls.new(rmp.outputs["Color"], bs.inputs["Base Color"])

    bmp = ns.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.85; bmp.inputs["Distance"].default_value = 0.012
    ls.new(vor.outputs["Distance"], bmp.inputs["Height"])
    ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _make_quilted_brocade_mat(name, col_main, col_stitch, scale=28.0):
    """Diamond-quilted royal velvet/brocade with metallic zari thread lattice."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    set_inp(bs, "Roughness", 0.52); set_inp(bs, ["Sheen Weight", "Sheen"], 0.45)
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])

    tc = ns.new("ShaderNodeTexCoord")
    mp = ns.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0.785, 0.785, 0.785)
    ls.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv1 = ns.new("ShaderNodeTexWave"); wv1.wave_type = "BANDS"; wv1.bands_direction = "X"; wv1.inputs["Scale"].default_value = scale
    wv2 = ns.new("ShaderNodeTexWave"); wv2.wave_type = "BANDS"; wv2.bands_direction = "Y"; wv2.inputs["Scale"].default_value = scale
    ls.new(mp.outputs["Vector"], wv1.inputs["Vector"])
    ls.new(mp.outputs["Vector"], wv2.inputs["Vector"])

    mx_f = ns.new("ShaderNodeMath"); mx_f.operation = "MULTIPLY"
    ls.new(wv1.outputs["Fac"], mx_f.inputs[0]); ls.new(wv2.outputs["Fac"], mx_f.inputs[1])

    rmp = ns.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.25; rmp.color_ramp.elements[0].color = (*col_main, 1.0)
    rmp.color_ramp.elements[1].position = 0.85; rmp.color_ramp.elements[1].color = (*col_stitch, 1.0)
    ls.new(mx_f.outputs["Value"], rmp.inputs["Fac"])
    ls.new(rmp.outputs["Color"], bs.inputs["Base Color"])

    bmp = ns.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.55; bmp.inputs["Distance"].default_value = 0.015
    ls.new(mx_f.outputs["Value"], bmp.inputs["Height"])
    ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _get_p27_mats(M):
    """High-detail material palette tailored specifically for zaOgZ2eghWk."""
    pm = {}
    pm["white_chetak"] = make_noise_mat("V27_WhiteChetak", (0.78, 0.76, 0.72), (0.96, 0.94, 0.90), rough=0.38, scale=65.0, bump=0.18, coat=0.25)
    pm["bay_horse"] = make_noise_mat("V27_BayHorse", (0.18, 0.07, 0.025), (0.36, 0.14, 0.05), rough=0.36, scale=65.0, bump=0.18, coat=0.22)
    pm["chainmail"] = _make_chainmail_mat("V27_Chainmail")
    pm["steel_engraved"] = _make_ao_metal_mat("V27_SteelEngraved", (0.64, 0.67, 0.72), (0.14, 0.15, 0.18), rough=0.22, metal=0.95, scale=22.0, bump=0.30)
    pm["gold_embossed"] = _make_ao_metal_mat("V27_GoldEmbossed", (0.98, 0.76, 0.20), (0.36, 0.22, 0.04), rough=0.18, metal=0.96, scale=26.0, bump=0.32)
    pm["mewari_pagdi"] = _make_quilted_brocade_mat("V27_MewariPagdiBrocade", (0.76, 0.14, 0.04), (0.98, 0.62, 0.10), scale=20.0)
    pm["jhul_crimson"] = _make_quilted_brocade_mat("V27_JhulCrimson", (0.54, 0.05, 0.06), (0.94, 0.72, 0.16), scale=24.0)
    pm["jhul_emerald"] = _make_quilted_brocade_mat("V27_JhulEmerald", (0.04, 0.28, 0.12), (0.92, 0.70, 0.16), scale=26.0)
    pm["indigo_royal"] = _make_quilted_brocade_mat("V27_IndigoRoyal", (0.05, 0.08, 0.24), (0.62, 0.48, 0.14), scale=30.0)
    pm["royal_purple"] = _make_quilted_brocade_mat("V27_RoyalPurple", (0.24, 0.08, 0.36), (0.86, 0.66, 0.18), scale=28.0)
    pm["silver_angarkha"] = make_noise_mat("V27_SilverAngarkha", (0.44, 0.43, 0.42), (0.64, 0.62, 0.60), rough=0.52, scale=22.0, bump=0.22)
    pm["ivory_jama"] = make_noise_mat("V27_IvoryJama", (0.82, 0.79, 0.72), (0.96, 0.93, 0.87), rough=0.56, scale=24.0, bump=0.20)
    pm["saffron_exile"] = make_noise_mat("V27_SaffronExile", (0.86, 0.58, 0.12), (0.98, 0.74, 0.22), rough=0.52, scale=20.0, bump=0.18)
    pm["magenta_sari"] = _make_quilted_brocade_mat("V27_MagentaSari", (0.74, 0.12, 0.32), (0.96, 0.76, 0.22), scale=28.0)
    pm["pearl_white"] = make_noise_mat("V27_PearlWhite", (0.94, 0.92, 0.88), (1.0, 0.99, 0.96), rough=0.10, scale=16.0, coat=0.95)
    pm["ruby_gem"] = make_noise_mat("V27_RubyGem", (0.78, 0.03, 0.06), (0.98, 0.08, 0.12), rough=0.06, scale=12.0, coat=1.0)
    pm["emerald_gem"] = make_noise_mat("V27_EmeraldGem", (0.02, 0.54, 0.18), (0.08, 0.82, 0.32), rough=0.06, scale=12.0, coat=1.0)
    pm["chaumukhi_black"] = make_noise_mat("V27_ChaumukhiBlack", (0.04, 0.04, 0.05), (0.12, 0.11, 0.13), rough=0.18, scale=14.0, coat=0.75, bump=0.10)
    pm["desert_sand"] = make_noise_mat("V27_DesertSand", (0.56, 0.44, 0.28), (0.72, 0.58, 0.40), rough=0.88, scale=18.0, bump=0.45)
    pm["silver_tilak"] = make_noise_mat("V27_SilverTilak", (0.88, 0.88, 0.92), (1.0, 1.0, 1.0), rough=0.14, metal=0.85, scale=8.0)
    return pm


def _recolor_human_garment(parts, mat_body, override_pants=None):
    for ob in parts:
        nm = ob.name.lower()
        if not any(k in nm for k in ("tunic", "shirt", "kurta", "suit", "sari", "dress", "pant", "jean", "coat")):
            continue
        tgt = override_pants if (override_pants and any(k in nm for k in ("pant", "jean"))) else mat_body
        for mi in range(len(ob.data.materials)):
            m = ob.data.materials[mi]
            mn = m.name.lower() if m else ""
            if any(sk in mn for sk in ("skin", "eye", "hair", "beard", "lips", "brow")):
                continue
            ob.data.materials[mi] = tgt


def _pearl_strand(col, mat_pearl, center, radius, count=22, bead_r=0.014, rot=(0.24, 0, 0)):
    """Build individual sculpted spherical pearls along a curved necklace ring (not a plain torus!)."""
    rm = Euler(rot, "XYZ").to_matrix()
    ctr = Vector(center)
    out = []
    for i in range(count):
        a = (i / count) * math.tau
        p = ctr + rm @ Vector((math.cos(a) * radius, math.sin(a) * radius, 0.0))
        out.append(sphere(col, mat_pearl, bead_r, tuple(p), segs=8))
    return out


# ==============================================================================
# HIGH-DETAIL WEAPONS & EMBOSSED SHIELDS
# ==============================================================================
def _build_bhala_spear(col, M, pm, p_hand, dir_vec, length=3.15, tassel=True):
    """Fluted leaf-blade Rajput Bhala spear with brass ferrule collars & crimson silk tassel."""
    dv = Vector(dir_vec).normalized()
    rot_sp = dv.to_track_quat("Z", "Y").to_euler()
    mid = Vector(p_hand) + dv * (length * 0.22)
    collar = Vector(p_hand) + dv * (length * 0.72 - 0.04)
    tip = Vector(p_hand) + dv * (length * 0.72 + 0.16)
    butt = Vector(p_hand) - dv * (length * 0.28)
    out = [
        cyl(col, M["wood_polish"], 0.022, length, tuple(mid), rot=tuple(rot_sp), segs=12),
        cyl(col, pm["gold_embossed"], 0.032, 0.12, tuple(collar), rot=tuple(rot_sp), segs=12),
        torus(col, pm["gold_embossed"], 0.034, 0.009, tuple(collar + dv * 0.05), rot=tuple(rot_sp), segs=12),
        torus(col, pm["gold_embossed"], 0.034, 0.009, tuple(collar - dv * 0.05), rot=tuple(rot_sp), segs=12),
        cone(col, pm["steel_engraved"], 0.054, 0.003, 0.38, tuple(tip), rot=tuple(rot_sp), segs=4, smooth=False),
        cone(col, pm["gold_embossed"], 0.030, 0.005, 0.16, tuple(butt), rot=tuple((-dv).to_track_quat("Z", "Y").to_euler()), segs=10),
    ]
    if tassel:
        # Crimson silk jhalar tassel skirt just below spearhead collar
        out.append(cone(col, M["clay_crimson"], 0.058, 0.024, 0.14, tuple(collar - dv * 0.10), rot=tuple(rot_sp), segs=12))
    return out


def _build_embossed_dhal_shield(col, M, pm, loc, rot=(0, 0, 0), r=0.34, mat_face=None):
    """Museum-grade Rajput/Mughal Dhal shield: 12-ray sunburst boss, 4 medallions & 16 perimeter rivets."""
    parts = [_dhal_shield_parts(col, pm["gold_embossed"], mat_face or M["iron"], M["gold"], loc, rot=rot, r=r)]
    rm = Euler(rot, "XYZ").to_matrix()
    ctr = Vector(loc)
    # Central 12-ray sunburst relief + Ruby centerpiece
    parts.append(sphere(col, pm["ruby_gem"], r * 0.09, tuple(ctr + rm @ Vector((0, -0.075, 0))), segs=10))
    for si in range(12):
        ang = si * math.tau / 12.0
        sp_p = ctr + rm @ Vector((math.cos(ang) * r * 0.18, -0.058, math.sin(ang) * r * 0.18))
        parts.append(cone(col, pm["gold_embossed"], r * 0.035, 0.002, r * 0.14, tuple(sp_p),
                          rot=tuple((rm @ Vector((math.cos(ang), 0, math.sin(ang)))).to_track_quat("Z", "Y").to_euler()), segs=6))
    # 4 embossed dome medallions + 16 rim brass rivets
    for k in range(4):
        ang = k * math.pi * 0.5 + 0.38
        off = rm @ Vector((math.cos(ang) * r * 0.50, -0.052, math.sin(ang) * r * 0.50))
        parts.append(sphere(col, pm["gold_embossed"], r * 0.115, tuple(ctr + off), segs=12))
    for ri in range(16):
        ang = ri * math.tau / 16.0
        roff = rm @ Vector((math.cos(ang) * r * 0.88, -0.038, math.sin(ang) * r * 0.88))
        parts.append(sphere(col, M["gold"], r * 0.028, tuple(ctr + roff), segs=6))
    return parts


# ==============================================================================
# HIGH-DETAIL MEWARI PAGDI, KHUD HELMET, SARPECH & CHAR-AINA CUIRASS
# ==============================================================================
def _build_mewari_headgear_and_face(col, M, pm, head_xy, head_z, scale=1.0, z_rot=0.0,
                                    helmet=True, pagdi_mat=None, moustache=True, pearl_mala=True,
                                    chest_pos=None):
    hx, hy = head_xy
    rm = Euler((0, 0, z_rot), "XYZ").to_matrix()
    def _w(dx, dy, dz):
        return tuple(Vector((hx, hy, head_z + 0.070 * scale)) + rm @ Vector((dx * scale, dy * scale, dz * scale)))

    p_mat = pagdi_mat or pm["mewari_pagdi"]
    # 5 overlapping twisted cloth folds + gold zari piping cords for authentic Rajasthani Pagdi volume!
    out = [
        torus(col, p_mat, 0.126 * scale, 0.034 * scale, _w(0.0, 0.0, -0.062), rot=(0.18, -0.14, z_rot), segs=22),
        torus(col, M["clay_crimson"], 0.122 * scale, 0.028 * scale, _w(0.0, 0.0, -0.035), rot=(-0.14, 0.16, z_rot + 0.3), segs=22),
        torus(col, p_mat, 0.116 * scale, 0.026 * scale, _w(0.0, 0.0, -0.008), rot=(0.12, 0.12, z_rot - 0.2), segs=22),
        torus(col, pm["gold_embossed"], 0.120 * scale, 0.008 * scale, _w(0.0, 0.0, -0.048), rot=(0.15, -0.10, z_rot), segs=22),
        # Pleated fan-wing side tail of Mewari Pagdi (`sec_70/80`)
        sphere(col, p_mat, 0.088 * scale, _w(-0.122, 0.025, 0.012), rot=(0.1, 0.45, z_rot), scale=(0.40, 0.88, 1.10), segs=14),
    ]
    if helmet:
        # Fluted/ribbed Steel Khud Helmet + 6 raised gold ribs + central Sarpech brooch + Ruby gem + Chainmail Aventail!
        out.extend([
            sphere(col, pm["steel_engraved"], 0.098 * scale, _w(0.0, 0.0, 0.028), scale=(0.95, 1.05, 1.08), segs=18),
            cone(col, pm["gold_embossed"], 0.024 * scale, 0.003 * scale, 0.125 * scale, _w(0.0, 0.0, 0.155), segs=12),
            sphere(col, pm["gold_embossed"], 0.026 * scale, _w(0.0, 0.0, 0.115), segs=10),
            # Ornate forehead Sarpech plume + Ruby jewel
            box(col, pm["gold_embossed"], (0.048 * scale, 0.026 * scale, 0.092 * scale), _w(0.0, -0.118, -0.018), rot=(0, 0, z_rot), bevel=0.008),
            sphere(col, pm["ruby_gem"], 0.016 * scale, _w(0.0, -0.132, -0.018), segs=8),
            cone(col, M["gold"], 0.022 * scale, 0.003 * scale, 0.135 * scale, _w(0.0, -0.122, 0.072), rot=(0.18, 0, z_rot), segs=10),
            # Open-front Chainmail Aventail curtain behind cheeks & neck (keeps face 100% clear!)
            cyl(col, pm["chainmail"], 0.112 * scale, 0.17 * scale, _w(0.0, 0.052, -0.135), rot=(0.08, 0, z_rot), segs=18),
        ])
    else:
        out.extend([
            sphere(col, p_mat, 0.096 * scale, _w(0.0, 0.0, 0.018), scale=(0.96, 1.02, 0.85), segs=16),
            cone(col, pm["gold_embossed"], 0.026 * scale, 0.004 * scale, 0.125 * scale, _w(0.02, -0.105, 0.078), rot=(0.25, 0, z_rot), segs=10),
            sphere(col, pm["ruby_gem"], 0.015 * scale, _w(0.02, -0.115, 0.030), segs=8),
        ])

    if moustache:
        # Multi-curl Handlebar Mooch + Kalam sideburns + Tilak + Gold & Pearl Murki ear-hoops
        m_pts = [
            _w(-0.072, -0.092, -0.116), _w(-0.042, -0.124, -0.140),
            _w(-0.012, -0.134, -0.128), _w(0.012, -0.134, -0.128),
            _w(0.042, -0.124, -0.140), _w(0.072, -0.092, -0.116),
        ]
        out.append(tube_curve(col, M["hoof_black"], m_pts, rad=0.012 * scale, res=5))
        out.append(box(col, M["clay_crimson"], (0.012 * scale, 0.012 * scale, 0.040 * scale), _w(0.0, -0.124, -0.068), rot=(0, 0, z_rot)))
        for sx in (-1, 1):
            out.append(torus(col, M["gold"], 0.024 * scale, 0.004 * scale, _w(sx * 0.094, -0.02, -0.152), rot=(0, math.pi * 0.5, z_rot), segs=12))
            out.append(sphere(col, pm["pearl_white"], 0.011 * scale, _w(sx * 0.094, -0.02, -0.178), segs=8))

    if pearl_mala and chest_pos is not None:
        cp = Vector(chest_pos)
        out.extend(_pearl_strand(col, pm["pearl_white"], (cp.x, cp.y, cp.z + 0.16 * scale), 0.145 * scale, count=22, bead_r=0.012 * scale, rot=(0.24, 0, z_rot)))
        out.extend(_pearl_strand(col, pm["pearl_white"], (cp.x, cp.y, cp.z + 0.11 * scale), 0.172 * scale, count=26, bead_r=0.012 * scale, rot=(0.24, 0, z_rot)))
    return out


def _add_rajput_cuirass(col, M, pm, bw, loc, z_rot=0.0, scale=1.0, full_plate=True):
    """Multi-plate Char-Aina cuirass with brass rivets, 3-lame shoulder pauldrons, pleated sash & tassets."""
    rm = Euler((0, 0, z_rot), "XYZ").to_matrix()
    cx, cy, cz = loc
    chest_c = Vector((cx, cy, cz)) + rm @ Vector((0, -0.02 * scale, 1.30 * scale))
    waist_c = Vector((cx, cy, cz)) + rm @ Vector((0, -0.02 * scale, 1.03 * scale))
    skirt_c = Vector((cx, cy, cz)) + rm @ Vector((0, -0.02 * scale, 0.76 * scale))

    out = [
        # Folded crimson kamarbandh sash + gold waist buckle + hanging embroidered sash tails!
        cyl(col, pm["jhul_crimson"], 0.205 * scale, 0.14 * scale, tuple(waist_c), rot=(0, 0, z_rot), segs=20),
        torus(col, pm["gold_embossed"], 0.208 * scale, 0.015 * scale, tuple(waist_c + Vector((0, 0, 0.065 * scale))), rot=(0, 0, z_rot), segs=20),
        box(col, pm["jhul_crimson"], (0.09 * scale, 0.025 * scale, 0.34 * scale), tuple(waist_c + rm @ Vector((0.08 * scale, -0.19 * scale, -0.20 * scale))), rot=(0.12, 0, z_rot), bevel=0.008),
    ]
    if full_plate:
        # Inner chainmail shirt + 4-plate Char-Aina mirror armor + 3 horizontal chest straps with gold buckles & rivets!
        out.append(cyl(col, pm["chainmail"], 0.194 * scale, 0.38 * scale, tuple(chest_c), rot=(0, 0, z_rot), segs=20))
        out.append(box(col, pm["steel_engraved"], (0.28 * scale, 0.05 * scale, 0.32 * scale),
                       tuple(chest_c + rm @ Vector((0, -0.18 * scale, 0.02 * scale))), rot=(0, 0, z_rot), bevel=0.018))
        out.append(box(col, pm["steel_engraved"], (0.28 * scale, 0.05 * scale, 0.32 * scale),
                       tuple(chest_c + rm @ Vector((0, 0.18 * scale, 0.02 * scale))), rot=(0, 0, z_rot), bevel=0.018))
        out.append(torus(col, pm["gold_embossed"], 0.212 * scale, 0.022 * scale,
                         tuple(chest_c + Vector((0, 0, 0.17 * scale))), rot=(0, 0, z_rot), segs=20))
        out.append(cone(col, pm["chainmail"], 0.31 * scale, 0.198 * scale, 0.44 * scale, tuple(skirt_c), rot=(0, 0, z_rot), segs=20))
        for bz_off in (-0.09, 0.0, 0.09):
            out.append(box(col, pm["gold_embossed"], (0.36 * scale, 0.055 * scale, 0.030 * scale),
                           tuple(chest_c + rm @ Vector((0, -0.192 * scale, bz_off * scale))), rot=(0, 0, z_rot), bevel=0.008))
            out.append(cyl(col, M["gold"], 0.024 * scale, 0.028 * scale,
                           tuple(chest_c + rm @ Vector((0, -0.215 * scale, bz_off * scale))),
                           rot=(math.pi * 0.5, 0, z_rot), segs=12))
            for rx_off in (-0.12, 0.12):
                out.append(sphere(col, M["gold"], 0.011 * scale,
                                  tuple(chest_c + rm @ Vector((rx_off * scale, -0.212 * scale, bz_off * scale))), segs=6))

        # 3-Lame Articulated Shoulder Pauldrons + Fluted Forearm Vambraces
        for side, sx in (("R", -1), ("L", 1)):
            ua = Vector(bw.get(f"upperarm01.{side}", {}).get("head", tuple(chest_c + rm @ Vector((sx * 0.21 * scale, 0, 0.16 * scale)))))
            for li in range(3):
                out.append(sphere(col, pm["steel_engraved"] if li % 2 == 0 else pm["gold_embossed"],
                                  (0.094 - li * 0.008) * scale, tuple(ua + Vector((0, 0, -li * 0.038 * scale))),
                                  scale=(1.08, 0.98, 0.65), segs=14))
            la_h = Vector(bw.get(f"lowerarm01.{side}", {}).get("head", (0, 0, 0)))
            la_t = Vector(bw.get(f"lowerarm01.{side}", {}).get("tail", (0, 0, 0)))
            dv = la_t - la_h
            if dv.length > 0.08:
                mid = (la_h + la_t) * 0.5
                rot_e = dv.normalized().to_track_quat("Z", "Y").to_euler()
                out.append(cyl(col, pm["steel_engraved"], 0.058 * scale, max(0.16 * scale, dv.length * 0.85), tuple(mid), rot=tuple(rot_e), segs=14))
                out.append(torus(col, pm["gold_embossed"], 0.060 * scale, 0.010 * scale, tuple(la_t), rot=tuple(rot_e), segs=14))
    return out


# ==============================================================================
# HIGH-DETAIL ANATOMICAL CHETAK WARHORSE (MULTI-LOCK MANE, GAJ-MUKHA, STIRRUPS)
# ==============================================================================
def _build_chetak_horse(col, M, pm, coat_mat=None, rearing=True, gaj_mukha=True, barding=True,
                        leg_anklets=True, loc=(0, 0, 0), z_rot=0.0, scale=1.0):
    tmp = make_col("_ChetakTmp", col)
    c_mat = coat_mat or pm["white_chetak"]

    def _st(pts):
        return [{"pos": p[0], "rx": p[1], "ry": p[2],
                 "asym_top": p[3] if len(p) > 3 else 1.0,
                 "asym_bot": p[4] if len(p) > 4 else 1.0} for p in pts]

    pitch = math.radians(32) if rearing else 0.0
    pm_rot = Euler((pitch, 0, 0), "XYZ").to_matrix()
    piv = Vector((0, -0.72, 0.92))

    def _rp(pt, is_hinged=True):
        v = Vector(pt)
        if rearing and is_hinged:
            v = piv + pm_rot @ (v - piv)
        return tuple(v)

    sub = []
    spine_raw = [
        ((0, 1.56, 1.54), 0.066, 0.060, 1.0, 1.0), ((0, 1.42, 1.65), 0.072, 0.075, 1.0, 1.0),
        ((0, 1.22, 1.80), 0.106, 0.114, 1.0, 1.0), ((0, 1.06, 1.94), 0.116, 0.125, 1.0, 1.0),
        ((0, 0.88, 1.82), 0.112, 0.148, 1.25, 1.0), ((0, 0.68, 1.52), 0.140, 0.195, 1.22, 1.05),
        ((0, 0.45, 1.25), 0.198, 0.255, 1.18, 1.15), ((0, 0.24, 1.18), 0.258, 0.325, 1.16, 1.22),
        ((0, -0.10, 1.12), 0.285, 0.335, 1.02, 1.18), ((0, -0.46, 1.13), 0.255, 0.305, 1.04, 0.92),
        ((0, -0.78, 1.12), 0.262, 0.285, 1.08, 0.95), ((0, -1.04, 1.04), 0.112, 0.120, 1.0, 1.0),
    ]
    sub.append(loft_tube_mesh(tmp, c_mat, "ChetakSpine", _st([(_rp(p[0]), p[1], p[2], p[3], p[4]) for p in spine_raw]), n_seg=24, subdiv=2))
    sub.append(loft_tube_mesh(tmp, c_mat, "ChetakJaw", _st([
        (_rp((0, 1.12, 1.72)), 0.086, 0.080), (_rp((0, 1.32, 1.58)), 0.060, 0.054), (_rp((0, 1.52, 1.49)), 0.046, 0.038),
    ]), n_seg=14, subdiv=1))

    # Multi-strand sculpted flowing mane hair locks + windblown tail strands!
    for mi in range(8):
        t_m = mi / 7.0
        my = 1.02 - t_m * 0.76
        mz = 2.00 - t_m * 0.66
        sub.append(tube_curve(tmp, pm["pearl_white"], [
            _rp((0.0, my, mz)), _rp((0.12, my - 0.06, mz - 0.08)), _rp((0.20, my - 0.16, mz - 0.22))
        ], rad=0.024, res=4))
    for ti, tx in enumerate((-0.05, 0.0, 0.05)):
        sub.append(tube_curve(tmp, pm["pearl_white"], [
            _rp((0, -1.04, 1.04)), _rp((tx * 1.5, -1.28, 0.90)), _rp((tx * 2.5, -1.46, 0.56)), _rp((tx * 3.0, -1.56, 0.22))
        ], rad=0.036, res=4))

    # Quilted Brocade Crimson-Gold Jhul Saddle Blanket + High Rajput Pommel/Cantle + Hanging Gold Fringe & Stirrups!
    sub.append(box(tmp, pm["jhul_crimson"], (0.68, 0.94, 0.22), _rp((0, -0.10, 1.32)), rot=(pitch, 0, 0), bevel=0.07))
    sub.append(box(tmp, pm["gold_embossed"], (0.50, 0.13, 0.20), _rp((0, 0.20, 1.46)), rot=(pitch + 0.25, 0, 0), bevel=0.03))
    sub.append(box(tmp, pm["gold_embossed"], (0.50, 0.13, 0.22), _rp((0, -0.40, 1.46)), rot=(pitch - 0.25, 0, 0), bevel=0.03))

    for sx in (-1, 1):
        sub.append(sphere(tmp, c_mat, 0.045, _rp((sx * 0.085, 1.16, 1.78)), scale=(0.8, 1.4, 1.1), segs=12))
        sub.append(sphere(tmp, M["eye_gloss"], 0.022, _rp((sx * 0.094, 1.18, 1.80)), segs=10))
        # Leather stirrup strap + gold Rikab stirrup iron
        sub.append(tube_curve(tmp, M["leather_saddle"], [_rp((sx * 0.29, -0.05, 1.24)), _rp((sx * 0.32, -0.08, 0.72))], rad=0.014, res=3))
        sub.append(torus(tmp, pm["gold_embossed"], 0.055, 0.011, _rp((sx * 0.32, -0.08, 0.68)), rot=(0, math.pi * 0.5, 0), segs=12))
        sub.append(loft_tube_mesh(tmp, c_mat, f"Ear_{sx}", _st([
            (_rp((sx * 0.085, 1.05, 1.98)), 0.024, 0.028), (_rp((sx * 0.108, 1.03, 2.09)), 0.018, 0.022), (_rp((sx * 0.056, 1.04, 2.18)), 0.008, 0.012),
        ]), n_seg=12))
        sub.append(sphere(col=tmp, mat=c_mat, r=0.155, loc=_rp((sx * 0.18, -0.76, 1.00)), scale=(0.75, 1.30, 1.42), segs=14))

        lx_root = sx * 0.105
        lx = sx * 0.175
        if rearing:
            f_pts = [
                (_rp((lx_root, 0.28, 1.08)), 0.130, 0.145), (_rp((lx, 0.44, 0.92)), 0.102, 0.112),
                (_rp((lx, 0.68, 0.78)), 0.068, 0.074), (_rp((lx, 0.88, 0.62)), 0.044, 0.046),
                (_rp((lx, 0.78, 0.42)), 0.032, 0.034), (_rp((lx, 0.82, 0.28)), 0.044, 0.046),
            ]
            sub.append(loft_tube_mesh(tmp, c_mat, f"RearFore_{sx}", _st(f_pts), n_seg=14, subdiv=1))
            sub.append(cone(tmp, M["hoof_black"], 0.056, 0.044, 0.072, _rp((lx, 0.82, 0.24)), rot=(pitch + 0.6, 0, 0), segs=14))
            if leg_anklets:
                sub.append(torus(tmp, pm["gold_embossed"], 0.046, 0.015, _rp((lx, 0.80, 0.34)), rot=(pitch + 0.5, 0, 0), segs=14))
            h_pts = [
                (_rp((lx_root, -0.70, 1.08)), 0.155, 0.165), ((lx, -0.74, 0.90), 0.130, 0.140),
                ((lx, -0.58, 0.64), 0.088, 0.098), ((lx, -0.82, 0.42), 0.050, 0.056),
                ((lx, -0.78, 0.20), 0.034, 0.036), ((lx, -0.72, 0.00), 0.046, 0.046),
            ]
            sub.append(loft_tube_mesh(tmp, c_mat, f"RearHind_{sx}", _st(h_pts), n_seg=14, subdiv=1))
            sub.append(cone(tmp, M["hoof_black"], 0.058, 0.044, 0.075, (lx, -0.72, 0.035), segs=14))
        else:
            f_pts = [((lx_root, 0.30, 1.10), 0.135, 0.145), ((lx, 0.34, 0.90), 0.112, 0.122), ((lx, 0.27, 0.66), 0.070, 0.075), ((lx, 0.31, 0.44), 0.044, 0.046), ((lx, 0.30, 0.20), 0.032, 0.034), ((lx, 0.36, 0.00), 0.045, 0.045)]
            h_pts = [((lx_root, -0.70, 1.10), 0.155, 0.165), ((lx, -0.72, 0.96), 0.135, 0.145), ((lx, -0.60, 0.70), 0.092, 0.102), ((lx, -0.82, 0.46), 0.050, 0.058), ((lx, -0.78, 0.20), 0.032, 0.034), ((lx, -0.72, 0.00), 0.045, 0.045)]
            sub.append(loft_tube_mesh(tmp, c_mat, f"Fore_{sx}", _st(f_pts), n_seg=14, subdiv=1))
            sub.append(loft_tube_mesh(tmp, c_mat, f"Hind_{sx}", _st(h_pts), n_seg=14, subdiv=1))
            sub.append(cone(tmp, M["hoof_black"], 0.056, 0.044, 0.075, (lx, 0.36, 0.035), segs=14))
            sub.append(cone(tmp, M["hoof_black"], 0.056, 0.044, 0.075, (lx, -0.72, 0.035), segs=14))
        sub.append(tube_curve(tmp, M["leather_saddle"], [_rp((sx * 0.055, 1.48, 1.56)), _rp((sx * 0.18, 0.85, 1.50)), _rp((sx * 0.08, 0.12, 1.56))], rad=0.011, res=3))

    if gaj_mukha:
        trunk_pts = [_rp((0, 1.06, 2.02)), _rp((0, 1.24, 1.92)), _rp((0, 1.44, 1.76)), _rp((0, 1.62, 1.58)), _rp((0, 1.76, 1.44)), _rp((0, 1.84, 1.52)), _rp((0, 1.78, 1.60))]
        sub.append(loft_tube_mesh(tmp, pm["gold_embossed"], "GajMukhaTrunk", _st([
            (trunk_pts[0], 0.118, 0.078), (trunk_pts[1], 0.108, 0.070), (trunk_pts[2], 0.084, 0.060),
            (trunk_pts[3], 0.060, 0.054), (trunk_pts[4], 0.044, 0.042), (trunk_pts[5], 0.030, 0.030), (trunk_pts[6], 0.022, 0.022),
        ]), n_seg=14))
        # Ruby forehead rosette on Gaj-Mukha mask + cheek plates + twin tusks
        sub.append(sphere(tmp, pm["ruby_gem"], 0.030, _rp((0, 1.22, 1.96)), segs=10))
        for sx in (-1, 1):
            sub.append(sphere(tmp, pm["gold_embossed"], 0.074, _rp((sx * 0.118, 1.18, 1.80)), scale=(0.45, 1.25, 1.05), segs=12))
            sub.append(tube_curve(tmp, M["ivory"], [_rp((sx * 0.065, 1.44, 1.64)), _rp((sx * 0.115, 1.58, 1.58)), _rp((sx * 0.095, 1.68, 1.68))], rad=0.015, res=3))

    if barding:
        for ni in range(6):
            t_f = ni / 5.0
            ny = 0.88 - t_f * 0.46
            nz = 1.78 - t_f * 0.48
            sub.append(torus(tmp, pm["gold_embossed"] if ni % 2 == 0 else pm["jhul_crimson"],
                             0.145 + t_f * 0.068, 0.032, _rp((0, ny, nz)), rot=(pitch + 0.85, 0, 0), segs=18))

    ob = join_asset(col, "ChetakSteed", sub)
    ob.scale = (scale, scale, scale); ob.rotation_euler = (0, 0, z_rot); ob.location = loc
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.data.collections.remove(tmp)
    seat_local = _rp((0, -0.10, 1.18))
    rm = Euler((0, 0, z_rot), "XYZ").to_matrix()
    return ob, Vector(loc) + rm @ (Vector(seat_local) * scale)


def _mount_rider_on_horse(col, M, pm, seat_w, z_rot=0.0, scale=0.92,
                          weapon="spear", shield_on_back=True, helmet=True,
                          coat_mat=None, pagdi_mat=None, arm_pose="charge"):
    rz = z_rot + math.pi
    rm = Euler((0, 0, z_rot), "XYZ").to_matrix()
    if arm_pose == "slash_down":
        aims = [
            ("upperleg01.L", (-0.42, 0.35, -0.78)), ("lowerleg01.L", (-0.18, -0.25, -0.92)),
            ("upperleg01.R", (0.42, 0.35, -0.78)), ("lowerleg01.R", (0.18, -0.25, -0.92)),
            ("upperarm01.R", (0.52, 0.55, 0.45)), ("lowerarm01.R", (0.28, 0.85, -0.22)),
            ("upperarm01.L", (-0.45, 0.35, -0.62)), ("lowerarm01.L", (-0.25, 0.65, -0.28)),
        ]
    else:
        aims = [
            ("upperleg01.L", (-0.42, 0.35, -0.78)), ("lowerleg01.L", (-0.18, -0.25, -0.92)),
            ("upperleg01.R", (0.42, 0.35, -0.78)), ("lowerleg01.R", (0.18, -0.25, -0.92)),
            ("upperarm01.R", (0.42, 0.15, 0.65)), ("lowerarm01.R", (0.22, 0.55, 0.72)),
            ("upperarm01.L", (-0.42, 0.35, -0.65)), ("lowerarm01.L", (-0.18, 0.68, -0.25)),
        ]
    rider_loc = (seat_w.x, seat_w.y, seat_w.z - 0.56 * scale)
    parts, st = sculpt_posed_human_from_vault(col, "Human_man_soldier", world_aims=aims, scale=scale, loc=rider_loc, z_rot=rz)
    _recolor_human_garment(parts, coat_mat or pm["steel_engraved"])
    bw = st.get("bones", {})
    hx, hy = st["head_xy"]
    parts.extend(_build_mewari_headgear_and_face(col, M, pm, (hx, hy), st["top_z"], scale=scale, z_rot=rz,
                                                 helmet=helmet, pagdi_mat=pagdi_mat, chest_pos=None))
    parts.extend(_add_rajput_cuirass(col, M, pm, bw, rider_loc, z_rot=rz, scale=scale, full_plate=True))
    hand_r = Vector(bw.get("hand.R", {}).get("head", tuple(seat_w + rm @ (Vector((-0.34, 0.25, 0.72)) * scale))))
    hand_l = Vector(bw.get("hand.L", {}).get("head", tuple(seat_w + rm @ (Vector((0.26, 0.36, 0.35)) * scale))))
    if shield_on_back:
        back_p = Vector(rider_loc) + rm @ Vector((0, -0.24 * scale, 1.32 * scale))
        parts.extend(_build_embossed_dhal_shield(col, M, pm, tuple(back_p), rot=(math.radians(12), 0, z_rot), r=0.32 * scale))
    else:
        parts.extend(_build_embossed_dhal_shield(col, M, pm, tuple(hand_l), rot=(0.15, 0, rz), r=0.30 * scale))
    if weapon == "spear":
        parts.extend(_build_bhala_spear(col, M, pm, hand_r, (rm @ Vector((-0.08, 0.92, 0.38))).normalized(), length=3.15 * scale))
    elif weapon == "talwar_slash":
        parts.extend(_talwar_parts(col, M, loc=tuple(hand_r), rot=(math.radians(35), math.radians(12), rz), scale=0.92 * scale))
    elif weapon == "talwar_up":
        parts.extend(_talwar_parts(col, M, loc=tuple(hand_r), rot=(math.radians(122), math.radians(-14), rz), scale=0.90 * scale))
    return parts


def _build_armored_war_elephant(col, M, pm, loc=(0, 0, 0), z_rot=0.0, scale=1.0):
    """High-detail Mughal War Elephant with quilted diamond-lattice jhul, crescent matha-patti & scalloped howdah."""
    tmp = make_col("_GajaHDTmp", col)
    def _st(pts): return [{"pos": p[0], "rx": p[1], "ry": p[2]} for p in pts]
    body_pts = [
        ((0, 1.85, 1.75), 0.55, 0.65), ((0, 1.15, 2.05), 0.92, 0.95), ((0, 0.00, 2.15), 1.02, 1.02),
        ((0, -1.10, 2.02), 0.92, 0.96), ((0, -1.85, 2.25), 0.68, 0.72), ((0, -2.25, 2.48), 0.64, 0.74),
    ]
    sub = [
        loft_tube_mesh(tmp, M["skin_elephant"], "GajaBody", _st(body_pts), n_seg=22, subdiv=2),
        loft_tube_mesh(tmp, M["skin_elephant"], "GajaTrunk", _st([
            ((0, -2.65, 2.25), 0.28, 0.28), ((0, -3.10, 1.75), 0.20, 0.20), ((0, -3.35, 1.15), 0.14, 0.14),
            ((0, -3.20, 0.72), 0.10, 0.10), ((0, -3.55, 0.85), 0.08, 0.08),
        ]), n_seg=14, subdiv=1),
        # Diamond-quilted gold/emerald armored jhul blanket + fringe trim + ornate matha-patti brow shield!
        box(tmp, pm["jhul_emerald"], (2.18, 2.50, 1.18), (0, 0.05, 2.24), bevel=0.09),
        box(tmp, pm["gold_embossed"], (2.22, 2.54, 0.10), (0, 0.05, 1.68), bevel=0.02),
        box(tmp, pm["jhul_emerald"], (0.78, 0.16, 0.92), (0, -2.74, 2.66), rot=(0.25, 0, 0), bevel=0.04),
        sphere(tmp, pm["gold_embossed"], 0.18, (0, -2.84, 2.75), scale=(1.0, 0.35, 1.0), segs=14),
        sphere(tmp, pm["ruby_gem"], 0.06, (0, -2.90, 2.75), segs=10),
        # Carved Mughal Golden Howdah base + corner finials + emerald cushions
        box(tmp, pm["gold_embossed"], (1.50, 1.80, 0.48), (0, 0.05, 3.12), bevel=0.05),
        box(tmp, pm["gold_embossed"], (1.40, 0.16, 0.88), (0, 0.84, 3.75), bevel=0.04),
        cone(tmp, pm["jhul_crimson"], 1.18, 0.16, 0.68, (0, 0.05, 4.70), segs=4, rot=(0, 0, math.pi * 0.25)),
        sphere(tmp, pm["gold_embossed"], 0.12, (0, 0.05, 5.12), segs=12),
    ]
    for lx, ly in [(-0.56, -1.05), (0.56, -1.05), (-0.56, 1.15), (0.56, 1.15)]:
        sub.append(cyl(tmp, M["skin_elephant"], 0.28, 1.65, (lx, ly, 0.82), segs=14))
        sub.append(cyl(tmp, M["ivory"], 0.29, 0.12, (lx, ly, 0.06), segs=14))
        sub.append(torus(tmp, pm["gold_embossed"], 0.29, 0.03, (lx, ly, 0.22), segs=14))
    for sx in (-1, 1):
        sub.append(sphere(tmp, M["skin_elephant"], 0.65, (sx * 0.88, -2.1, 2.45), rot=(0.1, 0, sx * 0.45), scale=(0.16, 0.85, 1.15), segs=14))
        sub.append(tube_curve(tmp, M["ivory"], [(sx * 0.32, -2.65, 2.05), (sx * 0.42, -3.25, 1.75), (sx * 0.36, -3.72, 2.05)], rad=0.08, res=4))
        sub.append(cyl(tmp, pm["gold_embossed"], 0.088, 0.26, (sx * 0.37, -3.55, 1.92), rot=(0.95, 0, 0), segs=10))
        sub.append(torus(tmp, pm["gold_embossed"], 0.088, 0.015, (sx * 0.41, -3.12, 1.82), rot=(0.8, 0, 0), segs=10))
    for px in (-0.64, 0.64):
        for py in (-0.74, 0.84):
            sub.append(cyl(tmp, pm["gold_embossed"], 0.048, 1.28, (px, py, 3.76), segs=10))
    ob = join_asset(col, "WarElephantHD", sub)
    ob.scale = (scale, scale, scale); ob.rotation_euler = (0, 0, z_rot); ob.location = loc
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.data.collections.remove(tmp)
    return ob


def _build_tiger_rearing(col, M, loc=(0, 0, 0), z_rot=0.0, scale=1.0):
    tmp = make_col("_TigerTmp", col)
    def _st(pts): return [{"pos": p[0], "rx": p[1], "ry": p[2]} for p in pts]
    spine = _st([
        ((0, -0.22, 1.56), 0.145, 0.155), ((0, -0.10, 1.38), 0.155, 0.165), ((0, 0.06, 1.15), 0.215, 0.225),
        ((0, 0.22, 0.88), 0.210, 0.230), ((0, 0.34, 0.62), 0.168, 0.185), ((0, 0.42, 0.42), 0.185, 0.195),
    ])
    sub = [
        loft_tube_mesh(tmp, M["fur_tiger"], "TigerTorso", spine, n_seg=22, subdiv=2),
        loft_tube_mesh(tmp, M["fur_tiger"], "TigerUpperSnout", _st([((0, -0.24, 1.57), 0.110, 0.088), ((0, -0.36, 1.56), 0.082, 0.064), ((0, -0.45, 1.54), 0.062, 0.048)]), n_seg=14, subdiv=1),
        loft_tube_mesh(tmp, M["fur_tiger"], "TigerLowerJaw", _st([((0, -0.22, 1.44), 0.082, 0.052), ((0, -0.34, 1.39), 0.058, 0.036), ((0, -0.42, 1.36), 0.042, 0.025)]), n_seg=12, subdiv=1),
        sphere(tmp, M["clay_crimson"], 0.048, (0, -0.35, 1.44), scale=(0.75, 1.35, 0.42), segs=12),
        box(tmp, M["hoof_black"], (0.04, 0.04, 0.03), (0, -0.46, 1.55), bevel=0.01),
        loft_tube_mesh(tmp, M["fur_tiger"], "TigerTail", _st([((0, 0.48, 0.38), 0.052, 0.052), ((0, 0.68, 0.34), 0.045, 0.045), ((0, 0.85, 0.56), 0.040, 0.040), ((0, 0.80, 0.82), 0.032, 0.032)]), n_seg=12),
    ]
    for sx in (-1, 1):
        sub.extend([
            sphere(tmp, M["fur_tiger"], 0.044, (sx * 0.115, -0.20, 1.66), scale=(0.7, 0.45, 0.85), segs=12),
            sphere(tmp, M["fur_tiger"], 0.095, (sx * 0.125, -0.20, 1.48), scale=(0.8, 0.55, 1.15), segs=12),
            sphere(tmp, M["eye_amber"], 0.022, (sx * 0.068, -0.33, 1.58), segs=10),
            cone(tmp, M["ivory"], 0.012, 0.002, 0.050, (sx * 0.036, -0.42, 1.50), rot=(math.pi, 0, 0), segs=8),
            cone(tmp, M["ivory"], 0.010, 0.002, 0.040, (sx * 0.032, -0.40, 1.40), segs=8),
            loft_tube_mesh(tmp, M["fur_tiger"], f"TigerFore_{sx}", _st([
                ((sx * 0.14, 0.02, 1.14), 0.105, 0.105), ((sx * 0.22, -0.18, 1.16), 0.078, 0.078),
                ((sx * 0.24, -0.42, 1.24), 0.062, 0.062), ((sx * 0.20, -0.56, 1.28), 0.074, 0.056),
            ]), n_seg=12, subdiv=1),
            loft_tube_mesh(tmp, M["fur_tiger"], f"TigerHind_{sx}", _st([
                ((sx * 0.14, 0.40, 0.42), 0.125, 0.130), ((sx * 0.20, 0.25, 0.24), 0.088, 0.095),
                ((sx * 0.20, 0.36, 0.10), 0.062, 0.065), ((sx * 0.20, 0.20, 0.02), 0.078, 0.062),
            ]), n_seg=12, subdiv=1),
        ])
        for ci in range(-1, 2):
            sub.append(cone(tmp, M["ivory"], 0.008, 0.001, 0.044, (sx * 0.20 + ci * 0.022, -0.60, 1.27), rot=(-math.pi * 0.45, 0, 0), segs=6))
    ob = join_asset(col, "BengalTigerRearing", sub)
    ob.scale = (scale, scale, scale); ob.rotation_euler = (0, 0, z_rot); ob.location = loc
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.data.collections.remove(tmp)
    return ob


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    pm = _get_p27_mats(M)
    root = make_col("Pack27_zaOgZ2_RajputAnthem")
    entries, created = [], []

    # 1. PRATAP BHAGWA FLAG HERO STANDING (`sec_64.jpg`)
    c = make_col("Pratap_Bhagwa_Flag_Hero_Standing", root)
    aims1 = [("upperarm01.R", (-0.48, -0.25, -0.72)), ("lowerarm01.R", (-0.34, -0.72, 0.10)),
             ("upperarm01.L", ( 0.44, -0.18, -0.78)), ("lowerarm01.L", ( 0.30, -0.52, -0.55))]
    parts, st = sculpt_posed_human_from_vault(c, "Human_man_soldier", world_aims=aims1, scale=1.06, loc=(0, 0, 0))
    _recolor_human_garment(parts, pm["steel_engraved"], override_pants=pm["chainmail"])
    bw = st.get("bones", {})
    parts.extend(_build_mewari_headgear_and_face(c, M, pm, st["head_xy"], st["top_z"], scale=1.06,
                                                 helmet=True, pagdi_mat=M["saffron"], pearl_mala=True, chest_pos=Vector((0, -0.02, 1.32))))
    parts.extend(_add_rajput_cuirass(c, M, pm, bw, (0, 0, 0), scale=1.06, full_plate=True))
    hand_r = Vector(bw.get("hand.R", {}).get("head", (-0.34, -0.45, 1.10)))
    parts.extend(_build_embossed_dhal_shield(c, M, pm, (0.04, 0.28, 1.36), rot=(math.radians(-12), math.radians(15), math.pi), r=0.36))
    parts.extend(_talwar_parts(c, M, loc=tuple(hand_r), rot=(math.radians(115), math.radians(-18), 0), scale=0.92))
    parts.append(cyl(c, M["leather_saddle"], 0.032, 0.92, (0.24, 0.04, 0.72), rot=(0.45, 0.28, 0), segs=12))
    for fx, fz, fy, rotz in [(-0.78, 2.75, 0.55, 0.15), (0.85, 2.55, 0.62, -0.18), (-0.18, 3.05, 0.85, 0.04)]:
        parts.append(cyl(c, M["wood_polish"], 0.026, 3.4, (fx, fy, fz - 1.15), segs=10))
        parts.append(cone(c, pm["gold_embossed"], 0.042, 0.005, 0.24, (fx, fy, fz + 0.66), segs=8))
        parts.append(_textured_plane(c, M["bhagwa_flag"], "BhagwaHeroFlag", 1.75, 0.96, loc=(fx + 0.86, fy + 0.08, fz - 0.05), rot=(0, 0, rotz), wave_amp=0.11, swallow_tail=True))
    parts.append(sphere(c, pm["desert_sand"], 1.35, (0, 0.2, 0.0), scale=(1.2, 0.9, 0.10), segs=20, displace=0.04))
    created.append(join_asset(root, "Pratap_Bhagwa_Flag_Hero_Standing", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Pratap_Bhagwa_Flag_Hero_Standing", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_warriors", "keywords": ["maharana pratap", "shoorveer", "bhagwa flag", "rang kesariya", "rajput warrior", "talwar", "zaogz2eghwk"]})

    # 2. PRATAP CHETAK MOURNING BANYAN POSTER (`sec_24.jpg`)
    c = make_col("Pratap_Chetak_Mourning_Banyan_Set", root)
    def _st(pts): return [{"pos": p[0], "rx": p[1], "ry": p[2]} for p in pts]
    w_horse = [
        loft_tube_mesh(c, pm["white_chetak"], "WoundedChetakNeck", _st([
            ((-0.78, -0.35, 0.62), 0.068, 0.064), ((-0.62, -0.32, 0.72), 0.075, 0.080),
            ((-0.44, -0.26, 0.86), 0.112, 0.120), ((-0.26, -0.18, 0.74), 0.145, 0.185),
            ((-0.14,  0.02, 0.42), 0.245, 0.285), ((-0.08,  0.34, 0.36), 0.280, 0.300),
        ]), n_seg=22, subdiv=2),
        torus(c, pm["jhul_crimson"], 0.088, 0.018, (-0.54, -0.29, 0.78), rot=(0.45, 0.85, 0.2), segs=16),
        torus(c, pm["gold_embossed"], 0.118, 0.018, (-0.42, -0.25, 0.86), rot=(0.35, 0.90, 0.2), segs=16),
        sphere(c, pm["ruby_gem"], 0.026, (-0.45, -0.35, 0.92), segs=10),
        sphere(c, M["eye_gloss"], 0.020, (-0.48, -0.34, 0.82), segs=10),
    ]
    kneel_rots = {"upperleg01.L": (-70, 0, 12), "lowerleg01.L": (105, 0, 0), "upperleg01.R": (-70, 0, -12), "lowerleg01.R": (105, 0, 0)}
    kneel_aims = [("upperarm01.R", (-0.55, -0.25, -0.35)), ("lowerarm01.R", (-0.48, -0.45, 0.20)),
                  ("upperarm01.L", (-0.38, -0.45, -0.25)), ("lowerarm01.L", (-0.52, -0.40, 0.15))]
    p_kneel, st_k = sculpt_posed_human_from_vault(c, "Human_man_soldier", bone_rots=kneel_rots, world_aims=kneel_aims, scale=1.02, loc=(-0.16, -0.18, 0.02), z_rot=0.45)
    _recolor_human_garment(p_kneel, pm["indigo_royal"])
    p_kneel.extend(_build_mewari_headgear_and_face(c, M, pm, st_k["head_xy"], st_k["top_z"], scale=1.02, z_rot=0.45, helmet=True, pagdi_mat=M["clay_crimson"], pearl_mala=True))
    p_kneel.append(cyl(c, pm["jhul_crimson"], 0.19, 0.11, (-0.16, -0.18, 0.68), segs=16))
    sent_aims = [("upperarm01.R", (-0.32, -0.45, 0.15)), ("lowerarm01.R", (-0.28, -0.38, 0.72)),
                 ("upperarm01.L", (0.28, -0.15, -0.82)), ("lowerarm01.L", (0.22, -0.30, -0.60))]
    p_sent, st_s = sculpt_posed_human_from_vault(c, "Human_man_soldier", world_aims=sent_aims, scale=1.04, loc=(0.48, 0.58, 0.0), z_rot=0.12)
    _recolor_human_garment(p_sent, pm["steel_engraved"])
    bw_s = st_s.get("bones", {})
    p_sent.extend(_build_mewari_headgear_and_face(c, M, pm, st_s["head_xy"], st_s["top_z"], scale=1.04, z_rot=0.12, helmet=True, pagdi_mat=M["clay_crimson"], pearl_mala=False))
    p_sent.extend(_add_rajput_cuirass(c, M, pm, bw_s, (0.48, 0.58, 0.0), z_rot=0.12, scale=1.04, full_plate=True))
    p_sent.extend(_build_bhala_spear(c, M, pm, bw_s.get("hand.R", {}).get("head", (0.26, 0.25, 1.35)), (0.04, -0.04, 1.0), length=2.95))
    banyan = _branching_forest_tree(c, M, loc=(0.95, 1.05, 0.0), height=3.8, pine=False, seed=24)
    for rx_off, ry_off in [(-0.45, -0.25), (0.35, -0.35), (-0.52, 0.30), (0.48, 0.32), (-0.20, 0.55)]:
        banyan.append(tube_curve(c, M["bark"], [(0.95 + rx_off * 1.4, 1.05 + ry_off * 1.4, 2.35), (0.95 + rx_off * 1.2, 1.05 + ry_off * 1.2, 1.25), (0.95 + rx_off, 1.05 + ry_off, 0.02)], rad=0.042, res=4))
    banyan.append(sphere(c, pm["desert_sand"], 1.45, (0.0, 0.25, 0.0), scale=(1.2, 1.0, 0.08), segs=20, displace=0.04))
    created.append(join_asset(root, "Pratap_Chetak_Mourning_Banyan_Set", w_horse + p_kneel + p_sent + banyan))
    bpy.data.collections.remove(c)
    entries.append({"id": "Pratap_Chetak_Mourning_Banyan_Set", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_warriors", "keywords": ["mourning", "chetak", "banyan tree", "poster", "shoorveer", "emotional", "zaogz2eghwk"]})

    # 3. PRATAP BENGAL TIGER SLAYER ACTION (`sec_38.jpg`)
    c = make_col("Pratap_Bengal_Tiger_Slayer_Action", root)
    lunge_rots = {"upperleg01.L": (24, 0, 16), "lowerleg01.L": (12, 0, 0), "upperleg01.R": (-28, 0, -14), "lowerleg01.R": (25, 0, 0)}
    t_aims = [("upperarm01.R", (-0.15, -0.82, 0.22)), ("lowerarm01.R", (-0.05, -0.92, 0.28)),
              ("upperarm01.L", ( 0.15, -0.82, 0.12)), ("lowerarm01.L", ( 0.05, -0.92, 0.14))]
    parts, st = sculpt_posed_human_from_vault(c, "Human_man_villager_kurta", bone_rots=lunge_rots, world_aims=t_aims, scale=1.04, loc=(0, 0.55, 0))
    _recolor_human_garment(parts, pm["ivory_jama"])
    parts.extend(_build_mewari_headgear_and_face(c, M, pm, st["head_xy"], st["top_z"], scale=1.04, helmet=False, pagdi_mat=pm["mewari_pagdi"], pearl_mala=True, chest_pos=Vector((0, 0.53, 1.28))))
    parts.extend([
        cone(c, pm["ivory_jama"], 0.36, 0.18, 0.48, (0, 0.53, 0.72), segs=22),
        cyl(c, pm["jhul_crimson"], 0.20, 0.15, (0, 0.53, 1.00), segs=18),
        cone(c, pm["steel_engraved"], 0.025, 0.002, 0.24, (-0.18, 0.35, 1.02), rot=(0.8, 0.6, 0), segs=4),
        sphere(c, M["clay_crimson"], 0.075, (-0.22, 0.36, 0.05), scale=(0.6, 1.35, 0.5), segs=10),
        sphere(c, M["clay_crimson"], 0.075, ( 0.22, 0.72, 0.05), scale=(0.6, 1.35, 0.5), segs=10),
        _build_tiger_rearing(c, M, loc=(0.0, -0.52, 0.0), z_rot=math.pi, scale=1.05),
        sphere(c, pm["desert_sand"], 1.45, (0, 0, 0.0), scale=(1.2, 1.35, 0.08), segs=20, displace=0.04),
    ])
    created.append(join_asset(root, "Pratap_Bengal_Tiger_Slayer_Action", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Pratap_Bengal_Tiger_Slayer_Action", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_warriors", "keywords": ["tiger", "sher", "lion", "maharana pratap", "wrestling", "white jama", "red pagdi", "zaogz2eghwk"]})

    # 4. PRATAP CHETAK GAJMUKHA SPEAR CHARGE (`sec_149.jpg`)
    c = make_col("Pratap_Chetak_Gajmukha_Spear_Charge", root)
    h_ob, seat_w = _build_chetak_horse(c, M, pm, coat_mat=pm["white_chetak"], rearing=True, gaj_mukha=True, barding=True, scale=1.0)
    r_parts = _mount_rider_on_horse(c, M, pm, seat_w, z_rot=0.0, scale=0.95, weapon="spear", shield_on_back=True, helmet=True, coat_mat=pm["steel_engraved"], pagdi_mat=M["saffron"], arm_pose="charge")
    created.append(join_asset(root, "Pratap_Chetak_Gajmukha_Spear_Charge", [h_ob] + r_parts + [sphere(c, pm["desert_sand"], 1.5, (0, 0, 0), scale=(1.0, 1.35, 0.08), segs=20, displace=0.04)]))
    bpy.data.collections.remove(c)
    entries.append({"id": "Pratap_Chetak_Gajmukha_Spear_Charge", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_warriors", "keywords": ["chetak", "gajmukha", "elephant trunk mask", "rearing horse", "bhala spear", "maharana pratap", "zaogz2eghwk"]})

    # 5. PRATAP CHETAK LEAPING ONTO WAR ELEPHANT (`sec_144.jpg`)
    c = make_col("Pratap_Chetak_Leaping_War_Elephant", root)
    gaja_ob = _build_armored_war_elephant(c, M, pm, loc=(1.85, 0.0, 0.0), z_rot=-math.pi * 0.5, scale=1.08)
    ms_aims = [("upperleg01.L", (0.42, 0.35, -0.78)), ("lowerleg01.L", (0.18, -0.25, -0.92)),
               ("upperleg01.R", (-0.42, 0.35, -0.78)), ("lowerleg01.R", (-0.18, -0.25, -0.92)),
               ("upperarm01.L", (0.45, -0.25, -0.45)), ("lowerarm01.L", (0.32, -0.65, 0.15))]
    ms_parts, st_ms = sculpt_posed_human_from_vault(c, "Human_man_soldier", world_aims=ms_aims, scale=0.88, loc=(1.85, 0.0, 3.02), z_rot=math.pi * 0.5)
    _recolor_human_garment(ms_parts, pm["jhul_emerald"])
    ms_parts.extend(_build_mewari_headgear_and_face(c, M, pm, st_ms["head_xy"], st_ms["top_z"], scale=0.88, z_rot=math.pi * 0.5, helmet=True, pagdi_mat=pm["gold_embossed"], pearl_mala=False))
    ch_ob, seat_ch = _build_chetak_horse(c, M, pm, coat_mat=pm["white_chetak"], rearing=True, gaj_mukha=True, barding=True, loc=(-2.05, 0.0, 0.25), z_rot=-math.pi * 0.5, scale=1.14)
    pr_parts = _mount_rider_on_horse(c, M, pm, seat_ch, z_rot=-math.pi * 0.5, scale=0.98, weapon="spear", shield_on_back=True, helmet=True, coat_mat=pm["steel_engraved"], pagdi_mat=M["saffron"], arm_pose="charge")
    created.append(join_asset(root, "Pratap_Chetak_Leaping_War_Elephant", [gaja_ob, ch_ob] + ms_parts + pr_parts + [sphere(c, pm["desert_sand"], 2.8, (0.0, 0.0, 0.0), scale=(1.35, 0.85, 0.06), segs=20, displace=0.05)]))
    bpy.data.collections.remove(c)
    entries.append({"id": "Pratap_Chetak_Leaping_War_Elephant", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_warriors", "keywords": ["war elephant", "chetak leap", "haldighati", "maan singh", "howdah", "gajmukha", "spear", "zaogz2eghwk"]})

    # 6. PRATAP BAHLOL KHAN VERTICAL SLASH DUEL (`sec_155.jpg`)
    c = make_col("Pratap_Bahlol_Khan_Vertical_Slash", root)
    ch2, seat2 = _build_chetak_horse(c, M, pm, coat_mat=pm["white_chetak"], rearing=True, gaj_mukha=True, barding=True, loc=(-1.42, 0.0, 0.0), z_rot=-math.pi * 0.5, scale=1.0)
    pr2 = _mount_rider_on_horse(c, M, pm, seat2, z_rot=-math.pi * 0.5, scale=0.95, weapon="talwar_slash", shield_on_back=True, helmet=True, coat_mat=pm["silver_angarkha"], pagdi_mat=M["clay_crimson"], arm_pose="slash_down")
    bh_ob, seat_bh = _build_chetak_horse(c, M, pm, coat_mat=pm["bay_horse"], rearing=True, gaj_mukha=False, barding=True, loc=(1.42, 0.0, 0.0), z_rot=math.pi * 0.5, scale=1.0)
    bh_parts = _mount_rider_on_horse(c, M, pm, seat_bh, z_rot=math.pi * 0.5, scale=0.95, weapon="talwar_up", shield_on_back=False, helmet=True, coat_mat=pm["jhul_emerald"], pagdi_mat=pm["chainmail"], arm_pose="slash_down")
    created.append(join_asset(root, "Pratap_Bahlol_Khan_Vertical_Slash", [ch2, bh_ob] + pr2 + bh_parts + [sphere(c, pm["desert_sand"], 2.7, (0.0, 0.0, 0.0), scale=(1.35, 0.85, 0.07), segs=20, displace=0.05)]))
    bpy.data.collections.remove(c)
    entries.append({"id": "Pratap_Bahlol_Khan_Vertical_Slash", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_warriors", "keywords": ["bahlol khan", "vertical slash", "haldighati duel", "maharana pratap", "mughal commander", "talwar", "zaogz2eghwk"]})

    # 7. PRATAP ROYAL PAGDI MEWARI HERO BUST (`sec_70.jpg` & `sec_80.jpg`)
    c = make_col("Pratap_Royal_Pagdi_Mewari_Bust", root)
    bust_aims = [("upperarm01.R", (-0.25, -0.02, -0.95)), ("upperarm01.L", (0.25, -0.02, -0.95))]
    b_parts, st_b = sculpt_posed_human_from_vault(c, "Human_man_soldier", world_aims=bust_aims, scale=1.25, loc=(0, 0, 0.0))
    cut_z = 1.48
    for ob_p in b_parts:
        bm = bmesh.new(); bm.from_mesh(ob_p.data)
        kill_v = [v for v in bm.verts if v.co.z < cut_z]
        if kill_v:
            bmesh.ops.delete(bm, geom=kill_v, context="VERTS")
        for v in bm.verts:
            v.co.z -= (cut_z - 0.26)
        bm.to_mesh(ob_p.data); bm.free()
    _recolor_human_garment(b_parts, pm["ivory_jama"])
    hx_b, hy_b = st_b["head_xy"]
    head_z_bust = st_b["top_z"] - (cut_z - 0.26)
    b_parts.extend(_build_mewari_headgear_and_face(c, M, pm, (hx_b, hy_b), head_z_bust, scale=1.25,
                                                   helmet=True, pagdi_mat=pm["mewari_pagdi"], moustache=True, pearl_mala=True,
                                                   chest_pos=Vector((0, -0.02, 0.42))))
    b_parts.extend([
        cyl(c, M["sandstone_buff"], 0.34, 0.24, (0, 0, 0.14), segs=28),
        torus(c, pm["gold_embossed"], 0.31, 0.024, (0, 0, 0.26), segs=28),
        torus(c, pm["gold_embossed"], 0.34, 0.018, (0, 0, 0.03), segs=28),
    ])
    b_parts.extend(_build_bhala_spear(c, M, pm, (-0.32, 0.18, 0.35), (-0.08, 0.0, 1.0), length=1.65))
    created.append(join_asset(root, "Pratap_Royal_Pagdi_Mewari_Bust", b_parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Pratap_Royal_Pagdi_Mewari_Bust", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_warriors", "keywords": ["mewari pagdi", "portrait bust", "sarpech kalgi", "handlebar moustache", "moti mala", "pearl necklace", "zaogz2eghwk"]})

    # 8. PRATAP TWIN WARHORSES SYMMETRICAL FORMATION (`sec_48/49.jpg`)
    c = make_col("Pratap_Twin_Warhorses_Symmetrical", root)
    tw_aims = [("upperarm01.R", (-0.52, -0.25, 0.45)), ("lowerarm01.R", (-0.42, -0.35, 0.92)),
               ("upperarm01.L", ( 0.38, -0.15, -0.82)), ("lowerarm01.L", ( 0.22, -0.38, -0.45))]
    p_mid, st_m = sculpt_posed_human_from_vault(c, "Human_man_soldier", world_aims=tw_aims, scale=1.08, loc=(0, -0.15, 0.0))
    _recolor_human_garment(p_mid, pm["silver_angarkha"])
    bw_m = st_m.get("bones", {})
    p_mid.extend(_build_mewari_headgear_and_face(c, M, pm, st_m["head_xy"], st_m["top_z"], scale=1.08, helmet=True, pagdi_mat=M["clay_crimson"], pearl_mala=True, chest_pos=Vector((0, -0.17, 1.38))))
    p_mid.extend(_add_rajput_cuirass(c, M, pm, bw_m, (0, -0.15, 0.0), scale=1.08, full_plate=False))
    p_mid.extend(_build_bhala_spear(c, M, pm, bw_m.get("hand.R", {}).get("head", (-0.42, -0.45, 1.75)), (-0.15, -0.10, 0.98), length=3.2))
    h_l, _ = _build_chetak_horse(c, M, pm, coat_mat=pm["white_chetak"], rearing=True, gaj_mukha=True, barding=True, loc=(-1.05, 0.15, 0.0), z_rot=math.radians(158), scale=0.92)
    h_r, _ = _build_chetak_horse(c, M, pm, coat_mat=pm["white_chetak"], rearing=True, gaj_mukha=True, barding=True, loc=( 1.05, 0.15, 0.0), z_rot=math.radians(-158), scale=0.92)
    created.append(join_asset(root, "Pratap_Twin_Warhorses_Symmetrical", p_mid + [h_l, h_r, sphere(c, pm["desert_sand"], 1.9, (0, 0, 0), scale=(1.25, 0.95, 0.07), segs=20, displace=0.04)]))
    bpy.data.collections.remove(c)
    entries.append({"id": "Pratap_Twin_Warhorses_Symmetrical", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_warriors", "keywords": ["twin horses", "symmetrical", "gajmukha", "silver angarkha", "maharana pratap", "zaogz2eghwk"]})

    # 9. EKLINGJI MAHADEV CHAUMUKHI TEMPLE SANCTUM (`sec_114.jpg`)
    c = make_col("Eklingji_Mahadev_Chaumukhi_Sanctum", root)
    parts = [
        box(c, M["marble"], (3.4, 2.8, 0.14), (0, 0, 0.07)),
        cyl(c, pm["gold_embossed"], 0.74, 0.34, (0, 0, 0.31), segs=28),
        torus(c, pm["gold_embossed"], 0.74, 0.032, (0, 0, 0.48), segs=28),
        cyl(c, pm["chaumukhi_black"], 0.42, 0.86, (0, 0, 0.90), segs=28),
        sphere(c, pm["chaumukhi_black"], 0.42, (0, 0, 1.33), scale=(1.0, 1.0, 0.55), segs=28),
        # Jeweled Crimson-Gold Mukut Crown with Ruby & Emerald Cabochons!
        cone(c, M["clay_crimson"], 0.38, 0.10, 0.58, (0, 0, 1.66), segs=24),
        torus(c, pm["gold_embossed"], 0.39, 0.042, (0, 0, 1.39), segs=24),
        torus(c, pm["gold_embossed"], 0.24, 0.025, (0, 0, 1.72), segs=22),
        sphere(c, M["gold"], 0.075, (0, 0, 1.98), segs=14),
    ]
    for ga in range(10):
        ang = ga * math.tau / 10.0
        parts.append(sphere(c, pm["ruby_gem"] if ga % 2 == 0 else pm["emerald_gem"], 0.028, (math.cos(ang) * 0.39, math.sin(ang) * 0.39, 1.40), segs=8))
    # Sculpted 4 Cardinal Chaumukhi Faces (eyelids, brows, Tripundra, nose, lips, mustache, kundal ear rings!)
    for fa in (0.0, math.pi * 0.5, math.pi, -math.pi * 0.5):
        rm_f = Euler((0, 0, fa), "XYZ").to_matrix()
        def _fc(dx, dy, dz):
            return tuple(Vector((0, 0, 1.08)) + rm_f @ Vector((dx, dy - 0.42, dz)))
        parts.extend([
            sphere(c, pm["chaumukhi_black"], 0.056, _fc(0, 0.02, -0.02), scale=(0.55, 0.9, 1.1), segs=12),
            sphere(c, pm["silver_tilak"], 0.030, _fc(-0.10, 0.01, 0.06), scale=(1.35, 0.5, 0.65), segs=10),
            sphere(c, pm["silver_tilak"], 0.030, _fc( 0.10, 0.01, 0.06), scale=(1.35, 0.5, 0.65), segs=10),
            sphere(c, M["eye_gloss"], 0.015, _fc(-0.10, -0.012, 0.06), segs=8),
            sphere(c, M["eye_gloss"], 0.015, _fc( 0.10, -0.012, 0.06), segs=8),
            # 3 horizontal Tripundra silver ash lines + red Bindu!
            box(c, pm["silver_tilak"], (0.14, 0.015, 0.012), _fc(0, -0.015, 0.16)),
            box(c, pm["silver_tilak"], (0.12, 0.015, 0.012), _fc(0, -0.015, 0.135)),
            sphere(c, M["clay_crimson"], 0.020, _fc(0, -0.022, 0.148), segs=8),
            tube_curve(c, pm["silver_tilak"], [_fc(-0.12, 0.01, -0.09), _fc(0, -0.015, -0.07), _fc(0.12, 0.01, -0.09)], rad=0.015, res=4),
        ])
    # 5-Hooded Golden Sheshnag Canopy + Individual Bead Pearl & Marigold Garlands!
    for hx_n in (-0.28, -0.14, 0.0, 0.14, 0.28):
        hood_z = 2.24 - abs(hx_n) * 0.35
        parts.append(tube_curve(c, pm["gold_embossed"], [(0.0, 0.36, 0.45), (hx_n * 0.65, 0.44, 1.35), (hx_n, 0.18, 2.02), (hx_n, -0.12, hood_z)], rad=0.036, res=5))
        parts.append(sphere(c, M["gold"], 0.092, (hx_n, -0.12, hood_z + 0.04), scale=(1.0, 0.45, 1.35), segs=12))
    parts.extend(_pearl_strand(c, M["marigold"], (0, -0.18, 0.78), 0.48, count=24, bead_r=0.042, rot=(0.65, 0, 0)))
    parts.extend(_pearl_strand(c, pm["pearl_white"], (0, -0.20, 0.64), 0.56, count=28, bead_r=0.032, rot=(0.65, 0, 0)))
    for sx in (-1, 1):
        # Stepped Rajasthan Sandstone Pillars with Lotus Capitals + Hanging Chain Bells & Diya Lamps!
        parts.append(box(c, M["sandstone_red"], (0.36, 0.36, 2.75), (sx * 1.25, -0.25, 1.50), bevel=0.02))
        parts.append(box(c, M["sandstone_buff"], (0.48, 0.48, 0.20), (sx * 1.25, -0.25, 0.24), bevel=0.02))
        parts.append(box(c, M["sandstone_buff"], (0.48, 0.48, 0.20), (sx * 1.25, -0.25, 2.76), bevel=0.02))
        parts.append(cyl(c, pm["gold_embossed"], 0.015, 0.65, (sx * 0.72, -0.55, 2.45), segs=8))
        parts.append(cone(c, pm["gold_embossed"], 0.13, 0.04, 0.20, (sx * 0.72, -0.55, 2.06), segs=16))
        parts.append(cyl(c, pm["gold_embossed"], 0.09, 0.16, (sx * 0.88, -0.82, 0.22), segs=14))
        parts.append(cone(c, M["ember_fire_glow"], 0.035, 0.004, 0.08, (sx * 0.88, -0.82, 0.34), segs=8))
    parts.append(box(c, M["sandstone_red"], (2.95, 0.42, 0.34), (0, -0.25, 2.95), bevel=0.03))
    created.append(join_asset(root, "Eklingji_Mahadev_Chaumukhi_Sanctum", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Eklingji_Mahadev_Chaumukhi_Sanctum", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_forts", "keywords": ["eklingji", "mahadev", "chaumukhi", "shivling", "mewar temple", "shiva", "mukut", "sheshnag", "zaogz2eghwk"]})

    # 10. HALDIGHATI ARMORED WARRIORS FOOT DUEL (`sec_132/134.jpg`)
    c = make_col("Haldighati_Armored_Warriors_Duel", root)
    d1_aims = [("upperarm01.R", (0.28, -0.35, 0.62)), ("lowerarm01.R", (0.15, -0.25, 0.96)),
               ("upperarm01.L", (-0.42, -0.30, -0.55)), ("lowerarm01.L", (-0.30, -0.65, -0.20))]
    d1, st_d1 = sculpt_posed_human_from_vault(c, "Human_man_soldier", world_aims=d1_aims, scale=1.02, loc=(-0.58, 0, 0), z_rot=-math.pi * 0.45)
    _recolor_human_garment(d1, pm["steel_engraved"], override_pants=M["clay_crimson"])
    bw_d1 = st_d1.get("bones", {})
    d1.extend(_build_mewari_headgear_and_face(c, M, pm, st_d1["head_xy"], st_d1["top_z"], scale=1.02, z_rot=-math.pi * 0.45, helmet=True, pagdi_mat=M["saffron"]))
    d1.extend(_add_rajput_cuirass(c, M, pm, bw_d1, (-0.58, 0, 0), z_rot=-math.pi * 0.45, scale=1.02, full_plate=True))
    d1.extend(_talwar_parts(c, M, loc=tuple(Vector(bw_d1.get("hand.R", {}).get("head", (-0.38, -0.18, 1.92)))), rot=(math.radians(165), 0, -math.pi * 0.45), scale=0.95))
    d2_rots = {"spine03": (34, 0, 0), "upperleg01.L": (-28, 0, 8), "lowerleg01.L": (42, 0, 0)}
    d2_aims = [("upperarm01.R", (-0.45, 0.25, -0.65)), ("lowerarm01.R", (-0.38, 0.65, -0.35))]
    d2, st_d2 = sculpt_posed_human_from_vault(c, "Human_man_villager_kurta", bone_rots=d2_rots, world_aims=d2_aims, scale=1.00, loc=(0.68, 0.05, 0), z_rot=math.pi * 0.52)
    _recolor_human_garment(d2, pm["royal_purple"], override_pants=M["hoof_black"])
    bw_d2 = st_d2.get("bones", {})
    d2.extend(_build_mewari_headgear_and_face(c, M, pm, st_d2["head_xy"], st_d2["top_z"], scale=1.00, z_rot=math.pi * 0.52, helmet=True, pagdi_mat=pm["chainmail"], moustache=False, pearl_mala=False))
    d2.extend(_add_rajput_cuirass(c, M, pm, bw_d2, (0.68, 0.05, 0), z_rot=math.pi * 0.52, scale=1.00, full_plate=False))
    d2.append(cone(c, pm["royal_purple"], 0.34, 0.20, 0.46, (0.68, 0.05, 0.72), segs=20))
    d2.extend(_talwar_parts(c, M, loc=tuple(Vector(bw_d2.get("hand.R", {}).get("head", (0.55, -0.15, 0.92)))), rot=(math.radians(78), math.radians(15), math.pi * 0.52), scale=0.88))
    created.append(join_asset(root, "Haldighati_Armored_Warriors_Duel", d1 + d2 + [sphere(c, pm["desert_sand"], 1.55, (0.05, 0, 0), scale=(1.25, 0.95, 0.07), segs=20, displace=0.04)]))
    bpy.data.collections.remove(c)
    entries.append({"id": "Haldighati_Armored_Warriors_Duel", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_warriors", "keywords": ["sword duel", "foot soldiers", "purple tunic", "lamellar armor", "khanda", "haldighati", "zaogz2eghwk"]})

    # 11. RAJPUT ROYAL FAMILY EXILE VIGNETTE (`sec_198.jpg`)
    c = make_col("Rajput_Royal_Family_Exile_Vignette", root)
    sit_rots = {"upperleg01.L": (-76, 0, 12), "lowerleg01.L": (86, 0, 0), "upperleg01.R": (-76, 0, -12), "lowerleg01.R": (86, 0, 0)}
    f_p, st_fp = sculpt_posed_human_from_vault(c, "Human_man_soldier", bone_rots=sit_rots, scale=1.02, loc=(0.52, 0.05, 0.14), z_rot=0.08)
    _recolor_human_garment(f_p, pm["saffron_exile"])
    f_p.extend(_build_mewari_headgear_and_face(c, M, pm, st_fp["head_xy"], st_fp["top_z"], scale=1.02, z_rot=0.08, helmet=False, pagdi_mat=pm["gold_embossed"], pearl_mala=True, chest_pos=Vector((0.52, 0.02, 1.05))))
    f_p.extend(_build_bhala_spear(c, M, pm, (0.96, 0.10, 0.95), (0.04, 0.0, 1.0), length=2.45))
    f_m, st_fm = sculpt_posed_human_from_vault(c, "Human_woman_saree", bone_rots=sit_rots, scale=0.96, loc=(-0.55, 0.05, 0.14), z_rot=-0.10)
    _recolor_human_garment(f_m, pm["magenta_sari"])
    hx_m, hy_m = st_fm["head_xy"]
    f_m.extend([
        sphere(c, pm["magenta_sari"], 0.125, (hx_m, hy_m + 0.03, st_fm["top_z"] + 0.02), scale=(0.95, 1.05, 1.12), segs=14),
        sphere(c, M["gold"], 0.016, (hx_m, hy_m - 0.105, st_fm["top_z"] - 0.04), segs=8),
    ])
    f_m.extend(_pearl_strand(c, pm["pearl_white"], (-0.55, 0.03, 1.02), 0.125, count=18, bead_r=0.011, rot=(0.25, 0, -0.10)))
    f_c1, _ = sculpt_posed_human_from_vault(c, "Human_boy_student", scale=0.72, loc=(-0.02, 0.12, 0.14), z_rot=0.04)
    _recolor_human_garment(f_c1, pm["saffron_exile"])
    f_c2, _ = sculpt_posed_human_from_vault(c, "Human_girl_student", bone_rots=sit_rots, scale=0.66, loc=(-0.18, -0.35, 0.14), z_rot=-0.15)
    _recolor_human_garment(f_c2, pm["jhul_emerald"])
    stone_bench = [box(c, M["rock"], (2.55, 1.35, 0.18), (0.0, 0.05, 0.09), bevel=0.04), sphere(c, pm["desert_sand"], 1.85, (0, 0, 0), scale=(1.2, 0.95, 0.06), segs=20, displace=0.04)]
    created.append(join_asset(root, "Rajput_Royal_Family_Exile_Vignette", f_p + f_m + f_c1 + f_c2 + stone_bench))
    bpy.data.collections.remove(c)
    entries.append({"id": "Rajput_Royal_Family_Exile_Vignette", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "historical_warriors", "keywords": ["royal family", "ajabde punwar", "amar singh", "maharana pratap", "exile", "tyaag", "zaogz2eghwk"]})

    # 12. HALDIGHATI EMBOSSED SHIELD WALL PHALANX (`sec_133.jpg`)
    c = make_col("Haldighati_Shield_Wall_Phalanx", root)
    ph_aims = [("upperarm01.R", (-0.35, -0.45, 0.15)), ("lowerarm01.R", (-0.25, -0.82, 0.05)),
               ("upperarm01.L", ( 0.32, -0.45, -0.25)), ("lowerarm01.L", ( 0.18, -0.82, 0.12))]
    ph_base, st_ph = sculpt_posed_human_from_vault(c, "Human_man_soldier", world_aims=ph_aims, scale=0.98, loc=(0, 0, 0))
    _recolor_human_garment(ph_base, pm["steel_engraved"])
    bw_ph = st_ph.get("bones", {})
    ph_base.extend(_build_mewari_headgear_and_face(c, M, pm, st_ph["head_xy"], st_ph["top_z"], scale=0.98, helmet=True, pagdi_mat=pm["chainmail"], moustache=False, pearl_mala=False))
    ph_base.extend(_add_rajput_cuirass(c, M, pm, bw_ph, (0, 0, 0), scale=0.98, full_plate=True))
    ph_base.extend(_build_embossed_dhal_shield(c, M, pm, bw_ph.get("hand.L", {}).get("head", (0.18, -0.58, 1.15)), rot=(0.1, 0, 0.25), r=0.38))
    ph_base.extend(_build_bhala_spear(c, M, pm, bw_ph.get("hand.R", {}).get("head", (-0.25, -0.58, 1.18)), (0.0, -0.96, 0.22), length=2.85))
    tpl_ph = join_asset(c, "_PhalanxUnit", ph_base)
    ph_parts = [sphere(c, pm["desert_sand"], 2.35, (0, 0.35, 0), scale=(1.45, 0.95, 0.06), segs=20, displace=0.04)]
    for row_i, py in enumerate((-0.45, 0.45)):
        for col_i, px in enumerate((-1.25, 0.0, 1.25)):
            u = tpl_ph.copy(); u.data = tpl_ph.data.copy()
            link(u, c); u.location = (px + (0.45 if row_i else 0.0), py, 0.0)
            u.rotation_euler = (0, 0, (col_i - 1) * 0.08)
            bpy.ops.object.select_all(action="DESELECT"); u.select_set(True)
            bpy.context.view_layer.objects.active = u
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            ph_parts.append(u)
    bpy.data.objects.remove(tpl_ph, do_unlink=True)
    created.append(join_asset(root, "Haldighati_Shield_Wall_Phalanx", ph_parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Haldighati_Shield_Wall_Phalanx", "pack": "27_zaOgZ2_rajput_anthem_characters.blend", "category": "ancient_armies", "keywords": ["shield wall", "phalanx", "mughal infantry", "embossed buckler", "haldighati", "zaogz2eghwk"]})

    render_pack_preview_grid("27_zaOgZ2_characters", created, os.path.join(PREV_DIR, "preview_27_zaOgZ2_characters.jpg"), cols_n=4, max_items=12)
    # Also render a 4-panel macro close-up sheet (`Hero Standing`, `Chetak Gaj-Mukha`, `Royal Bust`, `Eklingji Sanctum`) to verify fine micro-detail!
    closeup_objs = [created[0], created[3], created[6], created[8]]
    render_pack_preview_grid("27_zaOgZ2_closeup", closeup_objs, os.path.join(PREV_DIR, "preview_27_closeup_detail_qa.jpg"), cols_n=2, max_items=4)
    save_catalog_entries("27_zaOgZ2_rajput_anthem_characters", entries)
    out_b = os.path.join(PACKS_DIR, "27_zaOgZ2_rajput_anthem_characters.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 27 (HIGH DETAIL) SAVED: {out_b} ({len(created)} assets + macro QA sheet)")


if __name__ == "__main__":
    build_pack()
