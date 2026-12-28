"""
Shared Blender 4.4.3 PBR Shader, Geometry, Studio Preview & Catalog Engine for CATELL 3D Asset Vault.
"""
import json
import math
import os
import random
import subprocess
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

VAULT_ROOT = "/Users/mrakash/Desktop/CATELL/blender_asset_vault"
PACKS_DIR = os.path.join(VAULT_ROOT, "packs")
PREV_DIR = os.path.join(VAULT_ROOT, "previews")
CAT_DIR = os.path.join(VAULT_ROOT, "catalog_entries")
TEX_DIR = os.path.join(VAULT_ROOT, "textures")
MAPS_DIR = os.path.join(VAULT_ROOT, "maps")
CHAR_DIR = os.path.join(VAULT_ROOT, "web", "assets")

for _d in (PACKS_DIR, PREV_DIR, CAT_DIR, TEX_DIR):
    os.makedirs(_d, exist_ok=True)


def set_inp(node, names, val):
    if isinstance(names, str):
        names = [names]
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = val
            return


def new_pack_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE_NEXT"
    s.eevee.taa_render_samples = 4
    s.eevee.use_raytracing = False
    s.eevee.use_shadows = True
    s.render.use_motion_blur = False
    s.render.resolution_x = 480
    s.render.resolution_y = 360
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 92
    try:
        s.view_settings.view_transform = "AgX"
        s.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        s.view_settings.view_transform = "Filmic"
    s.view_settings.exposure = 0.25

    w = bpy.data.worlds.new("VaultWorld")
    s.world = w
    w.use_nodes = True
    wn = w.node_tree.nodes
    wl = w.node_tree.links
    wn.clear()
    bg = wn.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.10, 0.13, 0.18, 1.0)
    bg.inputs["Strength"].default_value = 0.85
    out = wn.new("ShaderNodeOutputWorld")
    wl.new(bg.outputs["Background"], out.inputs["Surface"])
    return s


def make_noise_mat(name, c1, c2=None, rough=0.65, metal=0.0, scale=8.0, bump=0.2,
                   em=None, em_str=0.0, sss=0.0, coat=0.0, wave=False, stripe_axis="X", alpha=1.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    if alpha < 1.0 and hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    ns = m.node_tree.nodes
    ls = m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Roughness", rough)
    set_inp(bs, "Metallic", metal)
    if alpha < 1.0:
        set_inp(bs, "Alpha", alpha)
    if sss > 0:
        set_inp(bs, ["Subsurface Weight", "Subsurface"], sss)
        set_inp(bs, "Subsurface Scale", 0.02)
    if coat > 0:
        set_inp(bs, ["Coat Weight", "Clearcoat"], coat)
        set_inp(bs, ["Coat Roughness", "Clearcoat Roughness"], 0.06)
    if em is not None and em_str > 0:
        set_inp(bs, ["Emission Color", "Emission"], (*em[:3], 1.0))
        set_inp(bs, "Emission Strength", em_str)

    if c2 is None:
        c2 = (min(1.0, c1[0] * 1.25), min(1.0, c1[1] * 1.25), min(1.0, c1[2] * 1.25))

    tc = ns.new("ShaderNodeTexCoord")
    if wave:
        tex = ns.new("ShaderNodeTexWave")
        tex.wave_type = "BANDS"
        tex.bands_direction = stripe_axis
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Distortion"].default_value = 6.5
        tex.inputs["Detail"].default_value = 4.0
    else:
        tex = ns.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 7.0
        tex.inputs["Roughness"].default_value = 0.65
    ls.new(tc.outputs["Object"], tex.inputs["Vector"])

    ramp = ns.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = (*c1[:3], 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (*c2[:3], 1.0)
    ls.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    ls.new(ramp.outputs["Color"], bs.inputs["Base Color"])

    if bump > 0:
        bmp = ns.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.03
        ls.new(tex.outputs["Fac"], bmp.inputs["Height"])
        ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_brick_mat(name="BrickMat", col_a=(0.50, 0.22, 0.14), col_b=(0.34, 0.14, 0.09), mortar=(0.62, 0.60, 0.56), scale=3.2):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns = m.node_tree.nodes
    ls = m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Roughness", 0.84)
    tc = ns.new("ShaderNodeTexCoord")
    brk = ns.new("ShaderNodeTexBrick")
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.028
    brk.inputs["Color1"].default_value = (*col_a, 1.0)
    brk.inputs["Color2"].default_value = (*col_b, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    ls.new(tc.outputs["Object"], brk.inputs["Vector"])
    ls.new(brk.outputs["Color"], bs.inputs["Base Color"])
    bmp = ns.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.45
    bmp.inputs["Distance"].default_value = 0.03
    ls.new(brk.outputs["Fac"], bmp.inputs["Height"])
    ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_glass_mat(name="GlassModern", col=(0.55, 0.78, 0.92), rough=0.06, alpha=0.38):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    bs = m.node_tree.nodes.get("Principled BSDF")
    set_inp(bs, "Base Color", (*col, 1.0))
    set_inp(bs, "Roughness", rough)
    set_inp(bs, ["Coat Weight", "Clearcoat"], 1.0)
    set_inp(bs, "Alpha", alpha)
    return m


def make_xray_mat(name="XRayCyan"):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    ns = m.node_tree.nodes
    ls = m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    mix = ns.new("ShaderNodeMixShader")
    tr = ns.new("ShaderNodeBsdfTransparent")
    em = ns.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.06, 0.80, 1.0, 1.0)
    em.inputs["Strength"].default_value = 1.65
    lw = ns.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.36
    ls.new(lw.outputs["Facing"], mix.inputs["Fac"])
    ls.new(tr.outputs["BSDF"], mix.inputs[1])
    ls.new(em.outputs["Emission"], mix.inputs[2])
    ls.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def get_mats():
    """Return full library of realistic colored PBR shaders."""
    return {
        "bark": make_noise_mat("V_Bark", (0.16, 0.10, 0.06), (0.28, 0.19, 0.12), rough=0.88, scale=14.0, bump=0.55, wave=True, stripe_axis="Z"),
        "palm_bark": make_noise_mat("V_PalmBark", (0.26, 0.18, 0.11), (0.40, 0.30, 0.19), rough=0.82, scale=22.0, bump=0.50, wave=True, stripe_axis="Z"),
        "leaf_rich": make_noise_mat("V_LeafRich", (0.06, 0.24, 0.05), (0.14, 0.42, 0.08), rough=0.58, scale=12.0, bump=0.25, sss=0.18),
        "leaf_pine": make_noise_mat("V_LeafPine", (0.04, 0.16, 0.07), (0.09, 0.28, 0.12), rough=0.62, scale=16.0, bump=0.28),
        "leaf_palm": make_noise_mat("V_LeafPalm", (0.08, 0.32, 0.06), (0.18, 0.48, 0.10), rough=0.50, scale=14.0, bump=0.22, sss=0.22),
        "dry_wood": make_noise_mat("V_DryWood", (0.18, 0.13, 0.09), (0.28, 0.22, 0.16), rough=0.90, scale=18.0, bump=0.45),
        "grass": make_noise_mat("V_Grass", (0.08, 0.26, 0.05), (0.20, 0.42, 0.09), rough=0.72, scale=18.0, bump=0.22),
        "marigold": make_noise_mat("V_Marigold", (0.88, 0.38, 0.02), (1.00, 0.65, 0.05), rough=0.58, scale=24.0, bump=0.35),
        "lotus": make_noise_mat("V_Lotus", (0.85, 0.32, 0.55), (0.98, 0.65, 0.78), rough=0.46, scale=18.0, sss=0.25),
        "wheat": make_noise_mat("V_Wheat", (0.62, 0.48, 0.14), (0.84, 0.68, 0.24), rough=0.75, scale=24.0, bump=0.30),
        "rock": make_noise_mat("V_Rock", (0.24, 0.24, 0.25), (0.42, 0.40, 0.38), rough=0.84, scale=6.5, bump=0.55),
        "moss_rock": make_noise_mat("V_MossRock", (0.16, 0.24, 0.14), (0.34, 0.34, 0.32), rough=0.86, scale=7.0, bump=0.55),
        "snow": make_noise_mat("V_Snow", (0.82, 0.87, 0.94), (0.96, 0.98, 1.00), rough=0.42, scale=9.0, bump=0.18),
        "soil": make_noise_mat("V_Soil", (0.22, 0.14, 0.08), (0.35, 0.23, 0.14), rough=0.90, scale=12.0, bump=0.48),
        "water": make_noise_mat("V_Water", (0.04, 0.22, 0.34), (0.08, 0.36, 0.48), rough=0.06, scale=16.0, bump=0.12, coat=1.0),
        "mud_wall": make_noise_mat("V_MudWall", (0.48, 0.36, 0.24), (0.62, 0.48, 0.34), rough=0.92, scale=10.0, bump=0.42),
        "thatch": make_noise_mat("V_Thatch", (0.46, 0.35, 0.17), (0.64, 0.50, 0.26), rough=0.90, scale=26.0, bump=0.50, wave=True, stripe_axis="Y"),
        "brick": make_brick_mat("V_Brick"),
        "brick_old": make_brick_mat("V_BrickOld", (0.36, 0.18, 0.12), (0.24, 0.12, 0.09), (0.42, 0.40, 0.37), scale=3.6),
        "plaster": make_noise_mat("V_Plaster", (0.76, 0.72, 0.64), (0.88, 0.84, 0.76), rough=0.78, scale=8.0, bump=0.18),
        "plaster_blue": make_noise_mat("V_PlasterBlue", (0.42, 0.58, 0.72), (0.56, 0.70, 0.82), rough=0.74, scale=8.0, bump=0.16),
        "terracotta": make_noise_mat("V_Terracotta", (0.58, 0.22, 0.12), (0.72, 0.30, 0.17), rough=0.72, scale=14.0, bump=0.35, wave=True, stripe_axis="Y"),
        "sandstone_red": make_noise_mat("V_SandRed", (0.54, 0.18, 0.13), (0.68, 0.25, 0.18), rough=0.78, scale=9.0, bump=0.32),
        "sandstone_pink": make_noise_mat("V_SandPink", (0.74, 0.44, 0.36), (0.86, 0.56, 0.46), rough=0.76, scale=10.0, bump=0.28),
        "sandstone_buff": make_noise_mat("V_SandBuff", (0.68, 0.56, 0.38), (0.82, 0.70, 0.50), rough=0.76, scale=9.0, bump=0.28),
        "marble": make_noise_mat("V_Marble", (0.86, 0.85, 0.82), (0.97, 0.96, 0.94), rough=0.22, scale=5.0, bump=0.05, coat=0.6, wave=True),
        "gold": make_noise_mat("V_Gold", (0.88, 0.66, 0.14), (1.00, 0.78, 0.24), rough=0.18, metal=0.95, scale=8.0, bump=0.05),
        "bronze": make_noise_mat("V_Bronze", (0.36, 0.24, 0.14), (0.52, 0.36, 0.20), rough=0.34, metal=0.88, scale=10.0, bump=0.16),
        "copper_patina": make_noise_mat("V_Patina", (0.20, 0.54, 0.44), (0.32, 0.68, 0.56), rough=0.46, metal=0.68, scale=8.0, bump=0.22),
        "iron": make_noise_mat("V_Iron", (0.10, 0.11, 0.12), (0.18, 0.19, 0.21), rough=0.42, metal=0.88, scale=14.0, bump=0.16),
        "steel": make_noise_mat("V_Steel", (0.52, 0.55, 0.58), (0.72, 0.75, 0.78), rough=0.24, metal=0.94, scale=10.0, bump=0.08),
        "rust": make_noise_mat("V_Rust", (0.18, 0.16, 0.16), (0.36, 0.14, 0.05), rough=0.64, metal=0.72, scale=6.0, bump=0.35),
        "asphalt": make_noise_mat("V_Asphalt", (0.09, 0.095, 0.10), (0.16, 0.165, 0.17), rough=0.52, scale=22.0, bump=0.32),
        "concrete": make_noise_mat("V_Concrete", (0.36, 0.36, 0.35), (0.50, 0.50, 0.48), rough=0.82, scale=8.0, bump=0.28),
        "wood_polish": make_noise_mat("V_WoodPolish", (0.26, 0.13, 0.05), (0.42, 0.22, 0.09), rough=0.32, scale=12.0, bump=0.12, wave=True),
        "glass": make_glass_mat("V_Glass"),
        "white_paint": make_noise_mat("V_White", (0.86, 0.88, 0.90), (0.96, 0.97, 0.98), rough=0.45, scale=8.0, bump=0.06),
        "red_alert": make_noise_mat("V_RedAlert", (0.82, 0.08, 0.05), (0.95, 0.14, 0.08), rough=0.35, scale=8.0, em=(1.0, 0.10, 0.04), em_str=3.2),
        "yellow_taxi": make_noise_mat("V_YellowTaxi", (0.88, 0.64, 0.04), (0.98, 0.74, 0.08), rough=0.28, coat=0.6, scale=8.0),
        "saffron": make_noise_mat("V_Saffron", (0.92, 0.36, 0.02), (1.0, 0.48, 0.05), rough=0.62, scale=12.0),
        "olive_army": make_noise_mat("V_OliveArmy", (0.16, 0.22, 0.11), (0.24, 0.30, 0.16), rough=0.58, scale=10.0),
        "khaki": make_noise_mat("V_Khaki", (0.46, 0.39, 0.24), (0.56, 0.48, 0.30), rough=0.72, scale=14.0),
        "amber_glow": make_noise_mat("V_AmberGlow", (1.0, 0.72, 0.24), rough=0.2, em=(1.0, 0.68, 0.20), em_str=6.0),
        "cyan_glow": make_noise_mat("V_CyanGlow", (0.18, 0.86, 1.0), rough=0.2, em=(0.15, 0.82, 1.0), em_str=4.5),
        "green_glow": make_noise_mat("V_GreenGlow", (0.12, 0.92, 0.38), rough=0.2, em=(0.10, 0.90, 0.35), em_str=3.8),
        "cow_white": make_noise_mat("V_CowWhite", (0.76, 0.73, 0.68), (0.90, 0.88, 0.84), rough=0.78, scale=14.0, bump=0.14),
        "buffalo_dark": make_noise_mat("V_BuffaloDark", (0.09, 0.09, 0.10), (0.17, 0.16, 0.16), rough=0.72, scale=12.0, bump=0.16),
        "dog_tan": make_noise_mat("V_DogTan", (0.48, 0.31, 0.14), (0.64, 0.44, 0.22), rough=0.76, scale=16.0, bump=0.18),
        "tiger_stripe": make_noise_mat("V_Tiger", (0.85, 0.36, 0.04), (0.06, 0.05, 0.04), rough=0.74, scale=7.5, wave=True, stripe_axis="X"),
        "elephant_skin": make_noise_mat("V_Elephant", (0.28, 0.27, 0.26), (0.38, 0.37, 0.35), rough=0.88, scale=16.0, bump=0.45),
        "ivory": make_noise_mat("V_Ivory", (0.88, 0.84, 0.74), (0.96, 0.93, 0.86), rough=0.28, scale=8.0),
        "clay_emerald": make_noise_mat("V_ClayEmerald", (0.05, 0.34, 0.14), (0.08, 0.44, 0.18), rough=0.52, scale=8.0),
        "clay_cobalt": make_noise_mat("V_ClayCobalt", (0.06, 0.18, 0.48), (0.10, 0.26, 0.60), rough=0.52, scale=8.0),
        "clay_crimson": make_noise_mat("V_ClayCrimson", (0.58, 0.07, 0.06), (0.76, 0.12, 0.09), rough=0.52, scale=8.0),
        "black_sil": make_noise_mat("V_BlackSil", (0.02, 0.02, 0.025), (0.03, 0.03, 0.035), rough=0.65),
        "xray_cyan": make_xray_mat("V_XRayCyan"),
        "bronze_patina": make_patina_bronze_mat("V_BronzePatina"),
        "basalt_statue": make_patina_bronze_mat("V_BasaltStatue", base_col=(0.08, 0.085, 0.095), verdigris=(0.04, 0.045, 0.05), metal=0.12, rough=0.62),
        "marble_statue": make_patina_bronze_mat("V_MarbleStatue", base_col=(0.88, 0.86, 0.82), verdigris=(0.62, 0.59, 0.54), metal=0.0, rough=0.36),
        "fur_cow": make_pattern_skin_mat("V_FurCow3D", "cow"),
        "fur_buffalo": make_fur_mat("V_FurBuffalo", None, c1=(0.05, 0.05, 0.06), c2=(0.13, 0.12, 0.12), rough=0.64, fur_scale=95.0, bump=0.35),
        "fur_tiger": make_pattern_skin_mat("V_FurTiger3D", "tiger"),
        "fur_leopard": make_pattern_skin_mat("V_FurLeopard3D", "leopard"),
        "fur_giraffe": make_pattern_skin_mat("V_FurGiraffe3D", "giraffe"),
        "fur_zebra": make_pattern_skin_mat("V_FurZebra3D", "zebra"),
        "fur_lion": make_fur_mat("V_FurLion", None, c1=(0.68, 0.48, 0.22), c2=(0.48, 0.30, 0.12), rough=0.72, fur_scale=110.0),
        "fur_mane": make_fur_mat("V_FurMane", None, c1=(0.14, 0.07, 0.03), c2=(0.28, 0.14, 0.06), rough=0.86, fur_scale=145.0, bump=0.45),
        "fur_dog": make_fur_mat("V_FurDog", None, c1=(0.54, 0.35, 0.16), c2=(0.34, 0.20, 0.09), rough=0.74, fur_scale=115.0),
        "fur_fox": make_fur_mat("V_FurFox", None, c1=(0.76, 0.26, 0.04), c2=(0.52, 0.15, 0.02), rough=0.72, fur_scale=120.0),
        "fur_horse": make_fur_mat("V_FurHorse", None, c1=(0.08, 0.025, 0.012), c2=(0.20, 0.075, 0.028), rough=0.36, fur_scale=135.0, bump=0.20),
        "fur_deer": make_pattern_skin_mat("V_FurDeer3D", "deer"),
        "skin_elephant": make_pattern_skin_mat("V_SkinEle3D", "elephant"),
        "skin_croc": make_pattern_skin_mat("V_SkinCroc3D", "croc"),
        "skin_shark": make_pattern_skin_mat("V_SkinShark3D", "shark"),
        "skin_orca": make_pattern_skin_mat("V_SkinOrca3D", "orca"),
        "skin_fish": make_pattern_skin_mat("V_SkinFish3D", "fish"),
        "skin_frog": make_pattern_skin_mat("V_SkinFrog3D", "frog"),
        "skin_turtle": make_pattern_skin_mat("V_SkinTurtle3D", "turtle"),
        "feather_eagle": make_fur_mat("V_FeatherEagle", None, c1=(0.20, 0.12, 0.06), c2=(0.36, 0.24, 0.14), rough=0.58, fur_scale=140.0, bump=0.38),
        "feather_peacock": make_fur_mat("V_FeatherPeacock", None, c1=(0.02, 0.28, 0.42), c2=(0.04, 0.56, 0.34), rough=0.28, fur_scale=120.0, bump=0.28),
        "feather_flamingo": make_fur_mat("V_FeatherFlamingo", None, c1=(0.94, 0.42, 0.56), c2=(0.82, 0.26, 0.42), rough=0.56, fur_scale=110.0),
        "feather_parrot": make_fur_mat("V_FeatherParrot", None, c1=(0.08, 0.58, 0.12), c2=(0.82, 0.14, 0.08), rough=0.48, fur_scale=45.0),
        "hoof_black": make_noise_mat("V_HoofBlack", (0.04, 0.04, 0.045), (0.09, 0.09, 0.10), rough=0.35, scale=14.0),
        "eye_gloss": make_noise_mat("V_EyeGloss", (0.012, 0.010, 0.008), (0.025, 0.020, 0.015), rough=0.04, coat=1.0),
        "eye_amber": make_noise_mat("V_EyeAmber", (0.78, 0.45, 0.04), (0.95, 0.68, 0.10), rough=0.06, coat=1.0),
        "leaf_card_broad": make_leaf_card_mat("V_LeafCardBroad", "leaf_broad_cluster.png", sss=0.28),
        "leaf_card_peepal": make_leaf_card_mat("V_LeafCardPeepal", "leaf_peepal_cluster.png", sss=0.32),
        "leaf_card_mango": make_leaf_card_mat("V_LeafCardMango", "leaf_mango_cluster.png", sss=0.24),
        "leaf_card_palm": make_leaf_card_mat("V_LeafCardPalm", "leaf_palm_frond.png", sss=0.30),
        "leaf_card_pine": make_leaf_card_mat("V_LeafCardPine", "leaf_pine_needle.png", sss=0.20),
        "leaf_card_banana": make_leaf_card_mat("V_LeafCardBanana", "leaf_banana.png", sss=0.36),
        "velvet_green": make_noise_mat("V_VelvetGreen", (0.04, 0.36, 0.14), (0.12, 0.56, 0.24), rough=0.82, scale=18.0, bump=0.20),
        "carpet_royal": make_noise_mat("V_CarpetRoyal", (0.22, 0.012, 0.015), (0.44, 0.032, 0.028), rough=0.82, scale=42.0, bump=0.26, wave=False),
        "leather_saddle": make_noise_mat("V_LeatherSaddle", (0.09, 0.04, 0.02), (0.18, 0.08, 0.04), rough=0.48, scale=24.0, bump=0.22),
        "stained_glass": make_noise_mat("V_StainedGlass", (0.18, 0.45, 0.92), (0.92, 0.38, 0.16), rough=0.14, scale=12.0, em=(0.65, 0.55, 0.95), em_str=2.2),
        # Historical War / Shoorveer Rana Sanga Shaders (QHXfx7C4WUE)
        "armor_bronze": make_tex_mat("V_ArmorBronze", "rajput_armor_scale.png", rough=0.28, metal=0.90, bump=0.35),
        "armor_steel": make_patina_bronze_mat("V_ArmorSteel", base_col=(0.44, 0.46, 0.49), verdigris=(0.14, 0.13, 0.12), metal=0.94, rough=0.24),
        "damascus_blade": make_noise_mat("V_DamascusBlade", (0.64, 0.67, 0.72), (0.38, 0.41, 0.46), rough=0.16, metal=0.98, scale=26.0, bump=0.10, coat=0.45, wave=True, stripe_axis="Y"),
        "bhagwa_flag": make_tex_mat("V_BhagwaFlag", "bhagwa_emblem.png", rough=0.58, metal=0.0, bump=0.15, sss=0.25),
        "parchment_map": make_tex_mat("V_ParchmentMap", "mewar_battle_map.png", rough=0.84, metal=0.0, bump=0.18),
        "blood_moon_glow": make_noise_mat("V_BloodMoon", (0.92, 0.28, 0.06), (0.36, 0.05, 0.02), rough=0.9, scale=7.5, bump=0.45, em=(0.92, 0.26, 0.05), em_str=1.15),
        "ember_fire_glow": make_noise_mat("V_EmberFire", (1.0, 0.52, 0.05), (0.85, 0.12, 0.02), rough=0.3, scale=9.0, em=(1.0, 0.46, 0.04), em_str=9.5),
        "chiseled_gold_3d": make_patina_bronze_mat("V_ChiseledGold", base_col=(0.96, 0.68, 0.16), verdigris=(0.24, 0.13, 0.04), metal=0.96, rough=0.22),
        "carved_sandstone_dark": make_pbr_pack_mat("V_CarvedSandDark", "sandstone_blocks_04", scale=0.24, tint=(0.56, 0.44, 0.36), normal_str=0.90, bump_str=0.50, ao_fac=0.62),
        "pbr_fort_wall": make_pbr_pack_mat("V_PBR_FortWall", "sandstone_blocks_04", scale=0.22, tint=(0.82, 0.72, 0.62), normal_str=0.95, bump_str=0.55, ao_fac=0.62),
        "pbr_castle_broken": make_pbr_pack_mat("V_PBR_CastleBroken", "medieval_blocks_05", scale=0.24, tint=(0.80, 0.68, 0.58), normal_str=1.0, bump_str=0.60, ao_fac=0.64),
        "pbr_sandstone_blocks": make_pbr_pack_mat("V_PBR_SandstoneBlocks", "worn_mossy_plasterwall", scale=0.35, tint=(0.88, 0.78, 0.64), normal_str=0.95, bump_str=0.52, ao_fac=0.58),
        "pbr_red_sandstone": make_pbr_pack_mat("V_PBR_RedSandstone", "red_sandstone_wall", scale=0.26, tint=(0.84, 0.64, 0.52), normal_str=0.92, bump_str=0.50, ao_fac=0.56),
        "pbr_plaster_moss": make_pbr_pack_mat("V_PBR_PlasterMoss", "worn_mossy_plasterwall", scale=0.45, tint=(0.82, 0.76, 0.66), normal_str=0.88, bump_str=0.48, ao_fac=0.65),
        "pbr_rock_cracked": make_pbr_pack_mat("V_PBR_RockCracked", "rock_boulder_cracked", scale=0.30, tint=(0.48, 0.44, 0.42), normal_str=1.15, bump_str=0.70, ao_fac=0.68),
        "pbr_cliff": make_pbr_pack_mat("V_PBR_Cliff", "cliff_side", scale=0.20, tint=(0.46, 0.40, 0.38), normal_str=1.15, bump_str=0.72, ao_fac=0.64),
        "pbr_mud_battle": make_pbr_pack_mat("V_PBR_MudBattle", "brown_mud_rocks_01", scale=0.28, tint=(0.56, 0.44, 0.38), normal_str=0.95, bump_str=0.58, ao_fac=0.58),
        "pbr_rust_armor": make_pbr_pack_mat("V_PBR_RustArmor", "rust_coarse_01", scale=0.85, metal=0.86, rough_bias=0.30, tint=(0.68, 0.58, 0.44), normal_str=0.78, bump_str=0.40, ao_fac=0.48),
        # Natural World, Terrain, Snow, Flora & Palace Shaders (Pack 17)
        "pbr_snow": make_pbr_pack_mat("V_PBR_Snow", "snow_02", scale=0.35, tint=(0.94, 0.96, 1.0), normal_str=0.85, bump_str=0.45, ao_fac=0.35),
        "pbr_leafy_grass": make_pbr_pack_mat("V_PBR_LeafyGrass", "leafy_grass", scale=0.32, tint=(0.88, 0.96, 0.80), normal_str=1.0, bump_str=0.60, ao_fac=0.52),
        "pbr_forest_leaves": make_pbr_pack_mat("V_PBR_ForestLeaves", "leaves_forest_ground", scale=0.36, tint=(0.90, 0.82, 0.72), normal_str=1.0, bump_str=0.62, ao_fac=0.58),
        "pbr_river_pebbles": make_pbr_pack_mat("V_PBR_RiverPebbles", "ganges_river_pebbles", scale=0.42, tint=(0.85, 0.84, 0.80), normal_str=1.1, bump_str=0.68, ao_fac=0.58),
        "pbr_marble_royal": make_pbr_pack_mat("V_PBR_MarbleRoyal", "marble_01", scale=0.45, rough_bias=0.14, tint=(0.98, 0.96, 0.92), normal_str=0.45, bump_str=0.18, ao_fac=0.35),
        "pbr_grass_path": make_pbr_pack_mat("V_PBR_GrassPath", "grass_path_3", scale=0.30, tint=(0.88, 0.84, 0.76), normal_str=1.0, bump_str=0.60, ao_fac=0.55),
        "pbr_water_stream": make_noise_mat("V_WaterStream", (0.04, 0.24, 0.34), (0.14, 0.44, 0.56), rough=0.04, scale=14.0, bump=0.18, coat=1.0, wave=True, stripe_axis="Y", alpha=0.82),
        "pbr_waterfall_foam": make_noise_mat("V_WaterfallFoam", (0.72, 0.88, 0.95), (0.98, 0.99, 1.0), rough=0.22, scale=18.0, bump=0.32, em=(0.82, 0.92, 1.0), em_str=0.45, wave=True, stripe_axis="Z", alpha=0.88),
    }


def make_pattern_skin_mat(name, pattern="tiger"):
    """True 3D Coordinate Procedural Animal Fur, Wrinkle, Scale, and Countershading Shaders (UV-independent for Voxel Remesh!)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    tc = ns.new("ShaderNodeTexCoord")
    ao = ns.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.inputs["Distance"].default_value = 0.25

    col_out = None
    bump_src = None
    bump_str = 0.28

    if pattern == "cow":
        set_inp(bs, "Roughness", 0.72)
        set_inp(bs, ["Sheen Weight", "Sheen"], 0.6)
        n_patch = ns.new("ShaderNodeTexNoise")
        n_patch.inputs["Scale"].default_value = 2.4
        n_patch.inputs["Detail"].default_value = 5.0
        ls.new(tc.outputs["Object"], n_patch.inputs["Vector"])
        rmp = ns.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.44
        rmp.color_ramp.elements[0].color = (0.86, 0.82, 0.76, 1.0)
        rmp.color_ramp.elements[1].position = 0.56
        rmp.color_ramp.elements[1].color = (0.36, 0.15, 0.07, 1.0)
        ls.new(n_patch.outputs["Fac"], rmp.inputs["Fac"])
        col_out = rmp.outputs["Color"]
        n_fur = ns.new("ShaderNodeTexNoise")
        n_fur.inputs["Scale"].default_value = 120.0
        n_fur.inputs["Detail"].default_value = 8.0
        ls.new(tc.outputs["Object"], n_fur.inputs["Vector"])
        bump_src = n_fur.outputs["Fac"]
    elif pattern in ("tiger", "zebra"):
        set_inp(bs, "Roughness", 0.66)
        set_inp(bs, ["Sheen Weight", "Sheen"], 0.65)
        wav = ns.new("ShaderNodeTexWave")
        wav.wave_type = "BANDS"
        wav.bands_direction = "Y"
        wav.inputs["Scale"].default_value = 6.5 if pattern == "tiger" else 8.5
        wav.inputs["Distortion"].default_value = 5.5
        wav.inputs["Detail"].default_value = 5.0
        ls.new(tc.outputs["Object"], wav.inputs["Vector"])
        rmp = ns.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.36
        rmp.color_ramp.elements[0].color = (0.82, 0.34, 0.04, 1.0) if pattern == "tiger" else (0.90, 0.90, 0.88, 1.0)
        rmp.color_ramp.elements[1].position = 0.58
        rmp.color_ramp.elements[1].color = (0.04, 0.03, 0.03, 1.0)
        ls.new(wav.outputs["Fac"], rmp.inputs["Fac"])
        col_out = rmp.outputs["Color"]
        n_fur = ns.new("ShaderNodeTexNoise")
        n_fur.inputs["Scale"].default_value = 135.0
        ls.new(tc.outputs["Object"], n_fur.inputs["Vector"])
        bump_src = n_fur.outputs["Fac"]
    elif pattern in ("leopard", "deer", "frog"):
        set_inp(bs, "Roughness", 0.16 if pattern == "frog" else 0.68)
        if pattern == "frog":
            set_inp(bs, ["Coat Weight", "Clearcoat"], 0.90)
        vor = ns.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 18.0 if pattern == "leopard" else (12.0 if pattern == "deer" else 8.0)
        ls.new(tc.outputs["Object"], vor.inputs["Vector"])
        rmp = ns.new("ShaderNodeValToRGB")
        if pattern == "leopard":
            rmp.color_ramp.elements[0].position = 0.25
            rmp.color_ramp.elements[0].color = (0.05, 0.04, 0.03, 1.0)
            rmp.color_ramp.elements[1].position = 0.40
            rmp.color_ramp.elements[1].color = (0.80, 0.56, 0.18, 1.0)
        elif pattern == "deer":
            rmp.color_ramp.elements[0].position = 0.16
            rmp.color_ramp.elements[0].color = (0.94, 0.89, 0.80, 1.0)
            rmp.color_ramp.elements[1].position = 0.28
            rmp.color_ramp.elements[1].color = (0.56, 0.34, 0.14, 1.0)
        else:
            rmp.color_ramp.elements[0].position = 0.24
            rmp.color_ramp.elements[0].color = (0.04, 0.18, 0.06, 1.0)
            rmp.color_ramp.elements[1].position = 0.45
            rmp.color_ramp.elements[1].color = (0.22, 0.68, 0.12, 1.0)
        ls.new(vor.outputs["Distance"], rmp.inputs["Fac"])
        col_out = rmp.outputs["Color"]
        bump_src = vor.outputs["Distance"]
        bump_str = 0.16
    elif pattern == "giraffe":
        set_inp(bs, "Roughness", 0.68)
        vor = ns.new("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = 6.5
        ls.new(tc.outputs["Object"], vor.inputs["Vector"])
        rmp = ns.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.08
        rmp.color_ramp.elements[0].color = (0.92, 0.84, 0.64, 1.0)
        rmp.color_ramp.elements[1].position = 0.14
        rmp.color_ramp.elements[1].color = (0.48, 0.22, 0.08, 1.0)
        ls.new(vor.outputs["Distance"], rmp.inputs["Fac"])
        col_out = rmp.outputs["Color"]
        bump_src = vor.outputs["Distance"]
        bump_str = 0.18
    elif pattern in ("elephant", "croc", "turtle"):
        set_inp(bs, "Roughness", 0.86 if pattern == "elephant" else 0.38)
        vor = ns.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 26.0 if pattern == "elephant" else 14.0
        ls.new(tc.outputs["Object"], vor.inputs["Vector"])
        rmp = ns.new("ShaderNodeValToRGB")
        if pattern == "elephant":
            rmp.color_ramp.elements[0].color = (0.18, 0.17, 0.17, 1.0)
            rmp.color_ramp.elements[1].color = (0.34, 0.33, 0.31, 1.0)
        elif pattern == "croc":
            rmp.color_ramp.elements[0].color = (0.09, 0.14, 0.07, 1.0)
            rmp.color_ramp.elements[1].color = (0.24, 0.28, 0.15, 1.0)
        else:
            rmp.color_ramp.elements[0].color = (0.12, 0.24, 0.10, 1.0)
            rmp.color_ramp.elements[1].color = (0.42, 0.36, 0.16, 1.0)
        ls.new(vor.outputs["Distance"], rmp.inputs["Fac"])
        col_out = rmp.outputs["Color"]
        bump_src = vor.outputs["Distance"]
        bump_str = 0.62 if pattern != "elephant" else 0.48
    elif pattern in ("shark", "orca"):
        set_inp(bs, "Roughness", 0.18)
        set_inp(bs, ["Coat Weight", "Clearcoat"], 0.85)
        sep = ns.new("ShaderNodeSeparateXYZ")
        ls.new(tc.outputs["Generated"], sep.inputs["Vector"])
        rmp = ns.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.44
        rmp.color_ramp.elements[0].color = (0.88, 0.90, 0.92, 1.0)
        rmp.color_ramp.elements[1].position = 0.54
        rmp.color_ramp.elements[1].color = (0.16, 0.21, 0.27, 1.0) if pattern == "shark" else (0.02, 0.02, 0.03, 1.0)
        ls.new(sep.outputs["Z"], rmp.inputs["Fac"])
        col_out = rmp.outputs["Color"]
        bump_str = 0.0
    elif pattern == "fish":
        set_inp(bs, "Roughness", 0.16)
        set_inp(bs, "Metallic", 0.35)
        set_inp(bs, ["Coat Weight", "Clearcoat"], 0.95)
        vor = ns.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 34.0
        ls.new(tc.outputs["Object"], vor.inputs["Vector"])
        rmp = ns.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].color = (0.94, 0.36, 0.05, 1.0)
        rmp.color_ramp.elements[1].color = (0.96, 0.78, 0.18, 1.0)
        ls.new(vor.outputs["Distance"], rmp.inputs["Fac"])
        col_out = rmp.outputs["Color"]
        bump_src = vor.outputs["Distance"]
        bump_str = 0.32

    mul = ns.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 0.55
    ls.new(col_out, mul.inputs[6])
    ls.new(ao.outputs["Color"], mul.inputs[7])
    ls.new(mul.outputs[2], bs.inputs["Base Color"])
    if bump_src is not None and bump_str > 0:
        bmp = ns.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.015
        ls.new(bump_src, bmp.inputs["Height"])
        ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_leaf_card_mat(name, tex_file, sss=0.28):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Roughness", 0.42)
    set_inp(bs, ["Subsurface Weight", "Subsurface"], sss)
    set_inp(bs, "Subsurface Scale", 0.03)
    ti = ns.new("ShaderNodeTexImage")
    tp = os.path.join(TEX_DIR, tex_file)
    if os.path.exists(tp):
        ti.image = bpy.data.images.load(tp, check_existing=True)
    # Subtle brightness variation across different leaf islands via Object/World Noise
    tc = ns.new("ShaderNodeTexCoord")
    no = ns.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 1.6
    ls.new(tc.outputs["Object"], no.inputs["Vector"])
    hsv = ns.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 1.05
    ls.new(ti.outputs["Color"], hsv.inputs["Color"])
    ramp = ns.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.76, 0.76, 0.76, 1.0)
    ramp.color_ramp.elements[1].color = (1.16, 1.16, 1.16, 1.0)
    ls.new(no.outputs["Fac"], ramp.inputs["Fac"])
    mixv = ns.new("ShaderNodeMix")
    mixv.data_type = "RGBA"
    mixv.blend_type = "MULTIPLY"
    mixv.inputs["Factor"].default_value = 0.65
    ls.new(hsv.outputs["Color"], mixv.inputs[6])
    ls.new(ramp.outputs["Color"], mixv.inputs[7])
    ls.new(mixv.outputs[2], bs.inputs["Base Color"])
    # Sharp alpha cutout
    gt = ns.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.42
    ls.new(ti.outputs["Alpha"], gt.inputs[0])
    ls.new(gt.outputs["Value"], bs.inputs["Alpha"])
    return m


def make_tex_mat(name, tex_file, rough=0.55, metal=0.0, bump=0.18, sss=0.0):
    """UV/Generated image-textured PBR material with micro-bump."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Roughness", rough)
    set_inp(bs, "Metallic", metal)
    if sss > 0:
        set_inp(bs, ["Subsurface Weight", "Subsurface"], sss)
        set_inp(bs, "Subsurface Scale", 0.02)
    tc = ns.new("ShaderNodeTexCoord")
    ti = ns.new("ShaderNodeTexImage")
    tp = os.path.join(TEX_DIR, tex_file)
    if os.path.exists(tp):
        ti.image = bpy.data.images.load(tp, check_existing=True)
    ls.new(tc.outputs["UV"], ti.inputs["Vector"])
    ls.new(ti.outputs["Color"], bs.inputs["Base Color"])
    if bump > 0:
        bmp = ns.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.015
        ls.new(ti.outputs["Color"], bmp.inputs["Height"])
        ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_pbr_pack_mat(name, folder_name, scale=0.45, metal=0.0, rough_bias=0.0,
                      tint=(1.0, 1.0, 1.0), normal_str=0.95, bump_str=0.50, ao_fac=0.52):
    """Photorealistic 4-channel PolyHaven CC0 PBR shader (Albedo + NormalGL + Roughness + Displacement + AO Dirt) with Tri-Planar BOX projection."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    pbr_dir = os.path.join(TEX_DIR, "pbr", folder_name)
    diff_p = os.path.join(pbr_dir, "diff.jpg")
    if not os.path.exists(diff_p):
        return make_noise_mat(name, (0.28 * tint[0], 0.22 * tint[1], 0.18 * tint[2]), rough=0.82, metal=metal, scale=10.0, bump=0.42)

    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Metallic", metal)

    tc = ns.new("ShaderNodeTexCoord")
    mp = ns.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    ls.new(tc.outputs["Object"], mp.inputs["Vector"])

    def _load_box_tex(fname, colorspace="sRGB"):
        fp = os.path.join(pbr_dir, fname)
        if not os.path.exists(fp):
            return None
        ti = ns.new("ShaderNodeTexImage")
        img = bpy.data.images.load(fp, check_existing=True)
        try:
            img.colorspace_settings.name = colorspace
        except Exception:
            pass
        ti.image = img
        ti.projection = "BOX"
        ti.projection_blend = 0.25
        ls.new(mp.outputs["Vector"], ti.inputs["Vector"])
        return ti

    t_diff = _load_box_tex("diff.jpg", "sRGB")
    t_rough = _load_box_tex("rough.jpg", "Non-Color")
    t_nor = _load_box_tex("nor.jpg", "Non-Color")
    t_disp = _load_box_tex("disp.jpg", "Non-Color")

    # Albedo * Tint * Ambient Occlusion crevice grime
    tint_mix = ns.new("ShaderNodeMix")
    tint_mix.data_type = "RGBA"
    tint_mix.blend_type = "MULTIPLY"
    tint_mix.inputs["Factor"].default_value = 1.0
    ls.new(t_diff.outputs["Color"], tint_mix.inputs[6])
    tint_mix.inputs[7].default_value = (*tint[:3], 1.0)

    ao = ns.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.65
    ao_mix = ns.new("ShaderNodeMix")
    ao_mix.data_type = "RGBA"
    ao_mix.blend_type = "MULTIPLY"
    ao_mix.inputs["Factor"].default_value = ao_fac
    ls.new(tint_mix.outputs[2], ao_mix.inputs[6])
    ls.new(ao.outputs["Color"], ao_mix.inputs[7])
    ls.new(ao_mix.outputs[2], bs.inputs["Base Color"])

    if t_rough:
        if rough_bias > 0:
            rmx = ns.new("ShaderNodeMix")
            rmx.data_type = "FLOAT"
            rmx.inputs["Factor"].default_value = 0.4
            ls.new(t_rough.outputs["Color"], rmx.inputs[2])
            rmx.inputs[3].default_value = rough_bias
            ls.new(rmx.outputs[0], bs.inputs["Roughness"])
        else:
            ls.new(t_rough.outputs["Color"], bs.inputs["Roughness"])
    else:
        set_inp(bs, "Roughness", 0.78)

    nor_socket = None
    if t_nor:
        nm = ns.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_str
        ls.new(t_nor.outputs["Color"], nm.inputs["Color"])
        nor_socket = nm.outputs["Normal"]
    if t_disp and bump_str > 0:
        bmp = ns.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.04
        ls.new(t_disp.outputs["Color"], bmp.inputs["Height"])
        if nor_socket is not None:
            ls.new(nor_socket, bmp.inputs["Normal"])
        ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    elif nor_socket is not None:
        ls.new(nor_socket, bs.inputs["Normal"])
    return m


def make_patina_bronze_mat(name="V_BronzePatina", base_col=(0.16, 0.10, 0.05), verdigris=(0.18, 0.44, 0.35), metal=0.90, rough=0.38):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Metallic", metal)
    set_inp(bs, "Roughness", rough)
    ao = ns.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.35
    tc = ns.new("ShaderNodeTexCoord")
    no = ns.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 14.0
    no.inputs["Detail"].default_value = 8.0
    ls.new(tc.outputs["Object"], no.inputs["Vector"])
    # Cavity mixes verdigris/dark crevice with sculpted metallic highlights
    mix_f = ns.new("ShaderNodeMix")
    mix_f.data_type = "FLOAT"
    mix_f.inputs["Factor"].default_value = 0.45
    ls.new(ao.outputs["AO"], mix_f.inputs[2])
    ls.new(no.outputs["Fac"], mix_f.inputs[3])
    ramp = ns.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*verdigris, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (*base_col, 1.0)
    ls.new(mix_f.outputs[0], ramp.inputs["Fac"])
    ls.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    bmp = ns.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.02
    ls.new(no.outputs["Fac"], bmp.inputs["Height"])
    ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_fur_mat(name, tex_file=None, c1=(0.5, 0.35, 0.2), c2=(0.3, 0.2, 0.1), rough=0.72, fur_scale=95.0, bump=0.28):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Roughness", rough)
    set_inp(bs, ["Sheen Weight", "Sheen"], 0.65)
    set_inp(bs, "Sheen Roughness", 0.55)
    tc = ns.new("ShaderNodeTexCoord")
    ao = ns.new("ShaderNodeAmbientOcclusion")
    ao.samples = 6
    ao.inputs["Distance"].default_value = 0.22
    no = ns.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = fur_scale
    no.inputs["Detail"].default_value = 10.0
    no.inputs["Roughness"].default_value = 0.72
    ls.new(tc.outputs["Object"], no.inputs["Vector"])

    if tex_file and os.path.exists(os.path.join(TEX_DIR, tex_file)):
        ti = ns.new("ShaderNodeTexImage")
        ti.image = bpy.data.images.load(os.path.join(TEX_DIR, tex_file), check_existing=True)
        ls.new(tc.outputs["UV"], ti.inputs["Vector"])
        col_src = ti.outputs["Color"]
    else:
        rmp = ns.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.30
        rmp.color_ramp.elements[0].color = (*c1, 1.0)
        rmp.color_ramp.elements[1].position = 0.70
        rmp.color_ramp.elements[1].color = (*c2, 1.0)
        ls.new(no.outputs["Fac"], rmp.inputs["Fac"])
        col_src = rmp.outputs["Color"]

    mul = ns.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 0.55
    ls.new(col_src, mul.inputs[6])
    ls.new(ao.outputs["Color"], mul.inputs[7])
    ls.new(mul.outputs[2], bs.inputs["Base Color"])

    bmp = ns.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.015
    ls.new(no.outputs["Fac"], bmp.inputs["Height"])
    ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_col(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def link(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def join_asset(col, name, objs):
    """Join multi-part mesh objects cleanly after applying modifiers (preserving Subsurf & UVs)."""
    valid = [o for o in objs if o is not None and o.type == "MESH"]
    if not valid:
        return None
    for o in valid:
        if o.modifiers:
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            for md in list(o.modifiers):
                try:
                    bpy.ops.object.modifier_apply(modifier=md.name)
                except Exception:
                    pass
    bpy.ops.object.select_all(action="DESELECT")
    for o in valid:
        o.select_set(True)
    bpy.context.view_layer.objects.active = valid[0]
    if len(valid) > 1:
        bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = name
    ob.data.name = f"{name}_Mesh"
    link(ob, col)
    return ob


def box(col, mat, sz, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = sz
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        bv = o.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
        bpy.ops.object.modifier_apply(modifier="Bevel")
    o.data.materials.append(mat)
    return link(o, col)


def cyl(col, mat, r, d, loc=(0, 0, 0), rot=(0, 0, 0), segs=18, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    o.data.materials.append(mat)
    return link(o, col)


def cone(col, mat, r1, r2, d, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), segs=18, smooth=True):
    bpy.ops.mesh.primitive_cone_add(vertices=segs, radius1=r1, radius2=r2, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    if scale != (1, 1, 1):
        o.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    o.data.materials.append(mat)
    return link(o, col)


def sphere(col, mat, r, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), segs=18, smooth=True, displace=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=max(8, segs // 2), radius=r, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if displace > 0:
        tex = bpy.data.textures.get("VaultDispTex") or bpy.data.textures.new("VaultDispTex", type="CLOUDS")
        tex.noise_scale = 0.45
        md = o.modifiers.new("Disp", "DISPLACE")
        md.texture = tex
        md.strength = displace
        bpy.ops.object.modifier_apply(modifier="Disp")
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    o.data.materials.append(mat)
    return link(o, col)


def torus(col, mat, maj_r, min_r, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), segs=24):
    bpy.ops.mesh.primitive_torus_add(major_radius=maj_r, minor_radius=min_r, major_segments=segs, minor_segments=10, location=loc, rotation=rot)
    o = bpy.context.active_object
    if scale != (1, 1, 1):
        o.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    return link(o, col)


def tube_curve(col, mat, pts, rad=0.05, res=5, fill_caps=True):
    crv = bpy.data.curves.new("VaultTube", type="CURVE")
    crv.dimensions = "3D"
    crv.bevel_depth = rad
    crv.bevel_resolution = res
    crv.use_fill_caps = fill_caps
    spl = crv.splines.new("NURBS" if len(pts) >= 4 else "POLY")
    spl.points.add(len(pts) - 1)
    for i, pt in enumerate(pts):
        spl.points[i].co = (pt[0], pt[1], pt[2], 1.0)
    if len(pts) >= 4:
        spl.use_endpoint_u = True
    o = bpy.data.objects.new("VaultTubeObj", crv)
    o.data.materials.append(mat)
    link(o, col)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH")
    return bpy.context.active_object


def loft_tube_mesh(col, mat, name, rings, n_seg=14, cap_start=True, cap_end=True, subdiv=1):
    """Build an organic sculpted mesh with parallel-transported frames (zero vertical leg twisting!) and UV mapping."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    ring_verts = []
    n_rings = len(rings)
    prev_side = None
    for ri, st in enumerate(rings):
        pos = Vector(st["pos"])
        rx, ry = st["rx"], st["ry"]
        asym_bot = st.get("asym_bot", 1.0)
        asym_top = st.get("asym_top", 1.0)
        if ri < n_rings - 1:
            fwd = Vector(rings[ri + 1]["pos"]) - pos
        else:
            fwd = pos - Vector(rings[ri - 1]["pos"])
        if fwd.length < 1e-6:
            fwd = Vector((0, 1, 0))
        fwd.normalize()
        if prev_side is None:
            up_ref = Vector((0, 0, 1)) if abs(fwd.z) < 0.85 else Vector((0, 1, 0))
            side = fwd.cross(up_ref).normalized()
        else:
            side = prev_side - fwd * prev_side.dot(fwd)
            if side.length < 1e-5:
                up_ref = Vector((0, 0, 1)) if abs(fwd.z) < 0.85 else Vector((0, 1, 0))
                side = fwd.cross(up_ref)
            side.normalize()
        prev_side = side
        up = side.cross(fwd).normalized()

        rv = []
        for si in range(n_seg):
            ang = 2.0 * math.pi * si / n_seg
            cs, sn = math.cos(ang), math.sin(ang)
            y_scale = asym_top if sn >= 0 else asym_bot
            v_pos = pos + side * (cs * rx) + up * (sn * ry * y_scale)
            rv.append(bm.verts.new(v_pos))
        ring_verts.append(rv)

    for ri in range(n_rings - 1):
        v0 = ri / max(1, n_rings - 1)
        v1 = (ri + 1) / max(1, n_rings - 1)
        r0, r1 = ring_verts[ri], ring_verts[ri + 1]
        for si in range(n_seg):
            sn = (si + 1) % n_seg
            u0 = si / n_seg
            u1 = (si + 1) / n_seg
            f = bm.faces.new((r0[si], r0[sn], r1[sn], r1[si]))
            f.smooth = True
            uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            for lp, uv in zip(f.loops, uvs):
                lp[uv_layer].uv = uv

    if cap_start and ring_verts:
        f = bm.faces.new(list(reversed(ring_verts[0])))
        f.smooth = True
    if cap_end and ring_verts:
        f = bm.faces.new(ring_verts[-1])
        f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    link(obj, col)
    if subdiv > 0:
        md = obj.modifiers.new("Subsurf", "SUBSURF")
        md.levels = subdiv
        md.render_levels = subdiv
    return obj


def fuse_sculpt_mesh(col, mat, name, flesh_parts, voxel_size=0.024, smooth_iters=6, decimate_ratio=0.55):
    """Voxel-fuse overlapping anatomical muscle/limb volumes into ONE seamless organic sculpted skin mesh (zero glued-on stick joints!)."""
    fused = join_asset(col, name, flesh_parts)
    if fused is None:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    fused.select_set(True)
    bpy.context.view_layer.objects.active = fused
    fused.data.remesh_voxel_size = voxel_size
    bpy.ops.object.voxel_remesh()
    if smooth_iters > 0:
        sm = fused.modifiers.new("SculptSmooth", "SMOOTH")
        sm.factor = 0.65
        sm.iterations = smooth_iters
        bpy.ops.object.modifier_apply(modifier=sm.name)
    if decimate_ratio < 0.99 and len(fused.data.polygons) > 1500:
        dc = fused.modifiers.new("SculptDecimate", "DECIMATE")
        dc.ratio = decimate_ratio
        bpy.ops.object.modifier_apply(modifier=dc.name)
    fused.data.materials.clear()
    fused.data.materials.append(mat)
    for p in fused.data.polygons:
        p.use_smooth = True
    return fused


def hollow_dome(col, mat, r, loc=(0, 0, 0), scale=(1.0, 1.0, 1.15), segs=24, thickness=0.20):
    """Build a true hollow thickened spherical dome open underneath so cameras can fly inside!"""
    bm = bmesh.new()
    rings = max(6, segs // 3)
    ring_verts = []
    for ri in range(rings + 1):
        phi = (math.pi * 0.5) * (ri / rings)  # 0 at equator -> pi/2 at zenith
        cr = math.cos(phi) * r
        cz = math.sin(phi) * r
        if ri == rings:
            top_v = bm.verts.new((0, 0, r))
            ring_verts.append([top_v])
        else:
            rv = [bm.verts.new((math.cos(2 * math.pi * si / segs) * cr, math.sin(2 * math.pi * si / segs) * cr, cz)) for si in range(segs)]
            ring_verts.append(rv)
    for ri in range(rings - 1):
        r0, r1 = ring_verts[ri], ring_verts[ri + 1]
        for si in range(segs):
            sn = (si + 1) % segs
            f = bm.faces.new((r0[si], r0[sn], r1[sn], r1[si]))
            f.smooth = True
    r_last = ring_verts[rings - 1]
    top_v = ring_verts[rings][0]
    for si in range(segs):
        sn = (si + 1) % segs
        f = bm.faces.new((r_last[si], r_last[sn], top_v))
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("HollowDome_Mesh")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("HollowDome", me)
    obj.data.materials.append(mat)
    link(obj, col)
    obj.location = loc
    obj.scale = scale
    sd = obj.modifiers.new("Solidify", "SOLIDIFY")
    sd.thickness = thickness
    sd.offset = 0.0
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier="Solidify")
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


def arch_portal_wall(col, mat, width, height, thick, door_w, door_h, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Build a solid wall with a true open walk-through arched/rectangular portal (camera passes cleanly inside!)."""
    pier_w = max(0.25, (width - door_w) * 0.5)
    top_h = max(0.25, height - door_h)
    rz = rot[2] if isinstance(rot, (tuple, list)) else 0.0
    cx, cy, cz = loc
    parts = []
    for ox, oy, sx, sy, sz, oz in [
        (-(door_w * 0.5 + pier_w * 0.5), 0, pier_w, thick, height, height * 0.5),
        ((door_w * 0.5 + pier_w * 0.5), 0, pier_w, thick, height, height * 0.5),
        (0, 0, door_w, thick, top_h, door_h + top_h * 0.5),
    ]:
        wx = cx + ox * math.cos(rz) - oy * math.sin(rz)
        wy = cy + ox * math.sin(rz) + oy * math.cos(rz)
        parts.append(box(col, mat, (sx, sy, sz), (wx, wy, cz + oz), rot=(0, 0, rz)))
    return parts


def build_walkthrough_room(col, m_wall, m_floor, m_ceil, w, d, h, door_w=1.8, door_h=2.4,
                           win_mat=None, loc=(0, 0, 0), open_front=True, open_back=False,
                           side_windows=True, glass_mat=None):
    """Build a complete walk-through interior room with real cutaway framed side windows, floor, ceiling & open doorway."""
    cx, cy, cz = loc
    parts = [
        box(col, m_floor, (w, d, 0.16), (cx, cy, cz + 0.08)),
        box(col, m_ceil, (w, d, 0.16), (cx, cy, cz + h - 0.08)),
        box(col, m_wall, (0.22, d, h), (cx - w * 0.5 + 0.11, cy, cz + h * 0.5)),
    ]
    if side_windows and d >= 4.0 and h >= 2.4:
        # Build +X wall with two real open glass-paned windows so exterior looks architectural & light/camera see in!
        rx = cx + w * 0.5 - 0.11
        win_y = d * 0.56
        sill_h = h * 0.28
        top_h = h * 0.24
        win_h = h - sill_h - top_h
        parts.append(box(col, m_wall, (0.22, d, sill_h), (rx, cy, cz + sill_h * 0.5)))
        parts.append(box(col, m_wall, (0.22, d, top_h), (rx, cy, cz + h - top_h * 0.5)))
        parts.append(box(col, m_wall, (0.22, d * 0.16, win_h), (rx, cy - d * 0.42, cz + sill_h + win_h * 0.5)))
        parts.append(box(col, m_wall, (0.22, d * 0.16, win_h), (rx, cy + d * 0.42, cz + sill_h + win_h * 0.5)))
        parts.append(box(col, m_wall, (0.22, d * 0.12, win_h), (rx, cy, cz + sill_h + win_h * 0.5)))
        gm = glass_mat or win_mat
        if gm:
            parts.append(box(col, gm, (0.04, win_y, win_h * 0.92), (rx, cy, cz + sill_h + win_h * 0.5)))
    else:
        parts.append(box(col, m_wall, (0.22, d, h), (cx + w * 0.5 - 0.11, cy, cz + h * 0.5)))
    if open_front:
        parts.extend(arch_portal_wall(col, m_wall, w, h, 0.24, door_w, door_h, (cx, cy - d * 0.5 + 0.12, cz)))
    else:
        parts.append(box(col, m_wall, (w, 0.24, h), (cx, cy - d * 0.5 + 0.12, cz + h * 0.5)))
    if open_back:
        parts.extend(arch_portal_wall(col, m_wall, w, h, 0.24, door_w, door_h, (cx, cy + d * 0.5 - 0.12, cz)))
    else:
        parts.append(box(col, m_wall, (w, 0.24, h), (cx, cy + d * 0.5 - 0.12, cz + h * 0.5)))
    if win_mat:
        for wy in (-d * 0.22, d * 0.22):
            parts.append(box(col, win_mat, (0.06, min(1.2, d * 0.25), min(1.1, h * 0.36)), (cx - w * 0.5 + 0.24, cy + wy, cz + h * 0.54)))
    return parts


def build_leaf_sprigs_mesh(col, mat, name, tips, sprig_size=0.95, cards_per_tip=3, seed=42):
    """Scatter crossed, cupped 3D botanical UV-mapped leaf sprig cards around tree branch tips (never spherical blobs!)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    for tx, ty, tz, dx, dy, dz in tips:
        tip = Vector((tx, ty, tz))
        dvec = Vector((dx, dy, dz))
        if dvec.length < 1e-4:
            dvec = Vector((0, 0, 1))
        dvec.normalize()
        for ci in range(cards_per_tip):
            sz = sprig_size * rng.uniform(0.75, 1.25)
            yaw = rng.uniform(0, 2 * math.pi)
            pitch = rng.uniform(-0.55, 0.45)
            roll = rng.uniform(-0.55, 0.55)
            rot_m = Euler((pitch, roll, yaw), "XYZ").to_matrix()
            center = tip + Vector((rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), rng.uniform(-0.14, 0.22)))

            # Create a 2x2 arched/cupped quad sprig so leaf cluster catches 3D rim light naturally
            grid = []
            for iy in range(3):
                v_t = iy / 2.0  # 0=base, 1=tip
                row = []
                for ix in range(3):
                    u_t = ix / 2.0
                    lx = (u_t - 0.5) * sz
                    ly = (v_t - 0.15) * sz
                    # Subtle natural leaf droop & central camber
                    lz = -0.14 * sz * (v_t ** 1.6) - 0.08 * sz * abs(u_t - 0.5)
                    wp = center + rot_m @ Vector((lx, ly, lz))
                    row.append((bm.verts.new(wp), (u_t, v_t)))
                grid.append(row)

            for iy in range(2):
                for ix in range(2):
                    a, ua = grid[iy][ix]
                    b, ub = grid[iy][ix + 1]
                    c, uc = grid[iy + 1][ix + 1]
                    d, ud = grid[iy + 1][ix]
                    f = bm.faces.new((a, b, c, d))
                    f.smooth = True
                    for lp, uv in zip(f.loops, (ua, ub, uc, ud)):
                        lp[uv_layer].uv = uv

    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    link(obj, col)
    return obj


def save_catalog_entries(pack_id, entries):
    p = os.path.join(CAT_DIR, f"{pack_id}.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)


def render_pack_preview_grid(pack_id, asset_objs_or_cols, out_jpg, cols_n=4, max_items=20):
    """Render a clean 4-column studio contact sheet showing every asset inside the pack."""
    s = bpy.context.scene
    # Add temporary studio lights & camera in a temp collection, render per asset bounding box, then remove temp stage!
    st = make_col("_PreviewStage")
    for lt_name, lt_type, loc, rot, en in [
        ("_P_Sun", "SUN", (6, -6, 10), (math.radians(48), 0, math.radians(35)), 2.8),
        ("_P_Rim", "AREA", (-5, 5, 6), (math.radians(60), 0, math.radians(-140)), 140),
    ]:
        ld = bpy.data.lights.new(lt_name, type=lt_type)
        ld.energy = en
        if lt_type == "AREA":
            ld.size = 4.0
        lo = bpy.data.objects.new(lt_name, ld)
        lo.location = loc
        lo.rotation_euler = rot
        st.objects.link(lo)

    cd = bpy.data.cameras.new("_PCam")
    cd.lens = 42.0
    co = bpy.data.objects.new("_PCam", cd)
    st.objects.link(co)
    tgt = bpy.data.objects.new("_PTgt", None)
    st.objects.link(tgt)
    trk = co.constraints.new("TRACK_TO")
    trk.target = tgt
    trk.track_axis = "TRACK_NEGATIVE_Z"
    trk.up_axis = "UP_Y"
    s.camera = co

    # Hide ALL mesh objects across the scene first so un-previewed objects never bleed into shots!
    prev_states = {}
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            prev_states[o] = o.hide_render
            o.hide_render = True

    items = []
    for item in asset_objs_or_cols:
        if isinstance(item, bpy.types.Collection):
            objs = [o for o in item.objects if o.type == "MESH"]
        else:
            objs = [item]
        if objs:
            items.append((item.name, objs))

    tmp_dir = os.path.join(PREV_DIR, f"_tmp_{pack_id}")
    os.makedirs(tmp_dir, exist_ok=True)
    thumbs = []
    for idx, (nm, objs) in enumerate(items[:max_items]):
        for o in objs:
            o.hide_render = False
        # Compute world bounding box
        pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        ctr = (mn + mx) * 0.5
        span = max(0.6, (mx - mn).length)
        tgt.location = ctr
        co.location = ctr + Vector((span * 0.95, -span * 1.15, span * 0.42))
        tp = os.path.join(tmp_dir, f"t_{idx:02d}.jpg")
        s.render.filepath = tp
        bpy.ops.render.render(write_still=True)
        thumbs.append(tp)
        for o in objs:
            o.hide_render = True

    # Restore visibility cleanly before saving final .blend
    for o, st_vis in prev_states.items():
        o.hide_render = st_vis

    # Remove temp stage cleanly so .blend stays 100% pure!
    for o in list(st.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(st)

    if thumbs:
        rows_n = max(1, math.ceil(len(thumbs) / cols_n))
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp_dir, "t_%02d.jpg"),
            "-vf", f"scale=360:270,tile={cols_n}x{rows_n}", "-frames:v", "1", out_jpg
        ], check=False)
        for tp in thumbs:
            if os.path.exists(tp):
                os.remove(tp)
        os.rmdir(tmp_dir)
    print(f"🖼️ Preview contact sheet saved: {out_jpg} ({len(thumbs)} assets)")


def _aim_bone_world(arm, bone_name, target_dir):
    """Rotate pose bone so its local Y-axis points along exact world-space target_dir."""
    pb = arm.pose.bones.get(bone_name)
    if not pb:
        return
    rest_m3 = pb.bone.matrix_local.to_3x3()
    cur_w = (arm.matrix_world.to_3x3() @ (rest_m3 @ Vector((0, 1, 0)))).normalized()
    tgt_w = Vector(target_dir).normalized()
    q_diff = cur_w.rotation_difference(tgt_w)
    pb_m3 = pb.matrix.to_3x3()
    local_rot = (pb_m3.inverted() @ q_diff.to_matrix() @ pb_m3).to_quaternion()
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = pb.rotation_quaternion @ local_rot


def sculpt_posed_human_from_vault(col, human_id, override_mat=None, bone_rots=None, world_aims=None,
                                  scale=1.0, loc=(0, 0, 0), z_rot=0.0):
    """Append rigged MakeHuman mesh from Pack 04, pose bones, bake geometry & return (parts, stats)."""
    blend_path = os.path.join(PACKS_DIR, "04_humans_wardrobe_clay_xray.blend")
    with bpy.data.libraries.load(blend_path, link=False) as (df, dt):
        if human_id not in df.collections:
            return [], {"top_z": loc[2] + 1.7 * scale, "head_xy": (loc[0], loc[1]), "r_tip": loc, "l_tip": loc}
        dt.collections = [human_id]
    src_col = dt.collections[0]
    bpy.context.scene.collection.children.link(src_col)
    arm = next((o for o in src_col.objects if o.type == "ARMATURE"), None)
    if arm and bone_rots:
        for bname, deg_xyz in bone_rots.items():
            pb = arm.pose.bones.get(bname)
            if pb:
                pb.rotation_mode = "XYZ"
                pb.rotation_euler = Euler((math.radians(deg_xyz[0]), math.radians(deg_xyz[1]), math.radians(deg_xyz[2])), "XYZ")
        bpy.context.view_layer.update()
    if arm and world_aims:
        for bname, wvec in world_aims:
            _aim_bone_world(arm, bname, wvec)
            bpy.context.view_layer.update()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    baked_parts, all_pts, temp_meshes = [], [], []
    for ch in list(src_col.objects):
        if ch.type != "MESH" or any(sk in ch.name.lower() for sk in ("eyelash", "teeth", "eyebrow")):
            continue
        ev = ch.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        mw = ch.matrix_world.copy()
        for v in me.vertices:
            v.co = mw @ v.co
            all_pts.append(v.co.copy())
        temp_meshes.append((ch.name, me))

    min_z = min((p.z for p in all_pts), default=0.0)
    bones_world = {}
    if arm:
        rz_m = Euler((0, 0, z_rot), "XYZ").to_matrix()
        off_v = Vector((loc[0], loc[1], loc[2] - min_z * scale))
        for bn in ("upperarm01.L", "lowerarm01.L", "hand.L", "upperarm01.R", "lowerarm01.R", "hand.R", "spine03", "neck01"):
            pb = arm.pose.bones.get(bn)
            if pb:
                h_w = (rz_m @ (arm.matrix_world @ pb.head) * scale) + off_v
                t_w = (rz_m @ (arm.matrix_world @ pb.tail) * scale) + off_v
                bones_world[bn] = {"head": tuple(h_w), "tail": tuple(t_w)}

    world_verts = []
    for cname, me in temp_meshes:
        if override_mat is not None:
            me.materials.clear()
            me.materials.append(override_mat)
        ob = bpy.data.objects.new(f"PosedPart_{cname}", me)
        link(ob, col)
        ob.scale = (scale, scale, scale)
        ob.rotation_euler = (0, 0, z_rot)
        ob.location = (loc[0], loc[1], loc[2] - min_z * scale)
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        for p in ob.data.polygons:
            p.use_smooth = True
        for v in ob.data.vertices:
            world_verts.append(v.co.copy())
        baked_parts.append(ob)

    for o in list(src_col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(src_col)

    torso_verts = [v for v in world_verts if abs(v.x - loc[0]) < 0.28 * scale]
    head_top_z = max((v.z for v in torso_verts), default=loc[2] + 1.7 * scale)
    head_xs = [v.x for v in torso_verts if v.z > head_top_z - 0.14 * scale]
    head_ys = [v.y for v in torso_verts if v.z > head_top_z - 0.14 * scale]
    r_tip = min(world_verts, key=lambda v: v.x) if world_verts else Vector((loc[0] - 0.4 * scale, loc[1], loc[2] + scale))
    l_tip = max(world_verts, key=lambda v: v.x) if world_verts else Vector((loc[0] + 0.4 * scale, loc[1], loc[2] + scale))
    stats = {
        "top_z": head_top_z,
        "head_xy": (sum(head_xs) / max(1, len(head_xs)), sum(head_ys) / max(1, len(head_ys))),
        "r_tip": tuple(r_tip),
        "l_tip": tuple(l_tip),
        "bones": bones_world,
    }
    return baked_parts, stats


def setup_shoorveer_crimson_filter(scene):
    """Apply the studied QHXfx7C4WUE (SHOORVEER Rana Sanga) Crimson-Ember Battle Grade & Compositor Filter:
    - Deep crimson-charcoal sky atmosphere (shadow R-B=+0.142, highlight R-B=+0.324, 6.25x contrast)
    - AgX Medium High Contrast + FOG_GLOW golden glare + subtle chromatic dispersion + dark battle vignette."""
    if scene.world is None:
        scene.world = bpy.data.worlds.new("ShoorveerWorld")
    w = scene.world
    w.use_nodes = True
    wn, wl = w.node_tree.nodes, w.node_tree.links
    wn.clear()
    out = wn.new("ShaderNodeOutputWorld")
    bg = wn.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.25
    tc = wn.new("ShaderNodeTexCoord")
    sep = wn.new("ShaderNodeSeparateXYZ")
    wl.new(tc.outputs["Generated"], sep.inputs["Vector"])
    rmp = wn.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.05
    rmp.color_ramp.elements[0].color = (0.38, 0.025, 0.012, 1.0)  # Deep blood-crimson horizon fog
    rmp.color_ramp.elements[1].position = 0.62
    rmp.color_ramp.elements[1].color = (0.025, 0.004, 0.004, 1.0)  # Charcoal-crimson night sky
    wl.new(sep.outputs["Z"], rmp.inputs["Fac"])
    wl.new(rmp.outputs["Color"], bg.inputs["Color"])
    wl.new(bg.outputs["Background"], out.inputs["Surface"])

    # Compositor Chain: Glare FOG_GLOW -> Lens Dispersion -> Warm Shadow/Highlight Split-Tone -> Vignette
    scene.use_nodes = True
    nt = scene.node_tree
    ns, ls = nt.nodes, nt.links
    ns.clear()
    rl = ns.new("CompositorNodeRLayers")
    co = ns.new("CompositorNodeComposite")

    gl = ns.new("CompositorNodeGlare")
    gl.glare_type = "FOG_GLOW"
    gl.quality = "HIGH"
    gl.threshold = 0.85
    gl.size = 7
    ls.new(rl.outputs["Image"], gl.inputs["Image"])

    ld = ns.new("CompositorNodeLensdist")
    ld.inputs["Dispersion"].default_value = 0.005
    ls.new(gl.outputs["Image"], ld.inputs["Image"])

    cb = ns.new("CompositorNodeColorBalance")
    cb.correction_method = "LIFT_GAMMA_GAIN"
    cb.lift = (0.98, 0.90, 0.88)     # Deep warm crimson-maroon shadows (+R-B)
    cb.gamma = (1.03, 0.96, 0.90)
    cb.gain = (1.16, 1.02, 0.86)     # Blazing amber-gold highlights
    ls.new(ld.outputs["Image"], cb.inputs["Image"])

    # Soft Dark Frame Vignette (matches 8mm battle border)
    msk = ns.new("CompositorNodeEllipseMask")
    msk.width = 0.86
    msk.height = 0.86
    blr = ns.new("CompositorNodeBlur")
    blr.size_x = 180
    blr.size_y = 180
    ls.new(msk.outputs["Mask"], blr.inputs["Image"])
    vig = ns.new("CompositorNodeMixRGB")
    vig.blend_type = "MULTIPLY"
    vig.inputs["Fac"].default_value = 0.55
    ls.new(cb.outputs["Image"], vig.inputs[1])
    ls.new(blr.outputs["Image"], vig.inputs[2])
    ls.new(vig.outputs["Image"], co.inputs["Image"])


def spawn_cutout_plane(col, img_path, name="CutoutCard", height=2.2, loc=(0, 0, 0),
                       rot=(0, 0, 0), rim_emit=0.22, rough=0.65):
    """Mount any Pinterest/BG-removed RGBA image as a crisp aspect-matched 2.5D Blender plane (with bottom at loc.z)."""
    img = bpy.data.images.load(os.path.abspath(img_path), check_existing=True)
    iw, ih = max(1, img.size[0]), max(1, img.size[1])
    width = height * (iw / ih)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    v0 = bm.verts.new((-width * 0.5, 0.0, 0.0))
    v1 = bm.verts.new((width * 0.5, 0.0, 0.0))
    v2 = bm.verts.new((width * 0.5, 0.0, height))
    v3 = bm.verts.new((-width * 0.5, 0.0, height))
    f = bm.faces.new((v0, v1, v2, v3))
    f.smooth = False
    for lp, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        lp[uv_layer].uv = uv
    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()

    m = bpy.data.materials.new(f"Mat_{name}")
    m.use_nodes = True
    if hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    set_inp(bs, "Roughness", rough)
    set_inp(bs, "Emission Strength", rim_emit)
    ti = ns.new("ShaderNodeTexImage")
    ti.image = img
    ti.extension = "CLIP"
    ls.new(ti.outputs["Color"], bs.inputs["Base Color"])
    if "Emission Color" in bs.inputs:
        ls.new(ti.outputs["Color"], bs.inputs["Emission Color"])
    elif "Emission" in bs.inputs:
        ls.new(ti.outputs["Color"], bs.inputs["Emission"])
    ls.new(ti.outputs["Alpha"], bs.inputs["Alpha"])
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])

    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(m)
    ob.location = loc
    ob.rotation_euler = rot
    return link(ob, col)
