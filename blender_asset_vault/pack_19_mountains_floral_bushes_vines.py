"""
Pack 19: Colossal Mountains, Colorful Flowering Bushes & Long Climbing/Fruiting Vines (Blender 4.4.3)
====================================================================================================
High-detail geological mountain massifs, diverse multi-color flowering bushes (small/medium/large/hedges),
and long creeping/hanging vines with realistic sculpted Bottle Gourds (Lauki), Pumpkins (Kaddu),
Bitter Gourds (Karela), Cucumbers (Kheera), Grapes (Angoor), Tomatoes (Tamatar) & cascading blossoms:

MOUNTAINS ("bade bade phad"):
 1. Mega_Himalayan_Triple_Massif       (Massive 3-peak glaciated granite Himalayas + alpine pine belt)
 2. Grand_Volcanic_Crater_Peak         (Towering basalt stratovolcano + glowing magma caldera & lava gullies)
 3. Monumental_Red_Sandstone_Canyon    (Terraced stratified red sandstone mesa/butte & carved canyon gorge)
 4. Emerald_Monsoon_WesternGhats_Peak  (Lush Sahyadri monsoon peak + basalt ledges + cliff waterfall ribbon)

COLORFUL FLOWERING BUSHES ("jhadiya bhut type ki colourful phool badi/choti"):
 5. Giant_Bougainvillea_Magenta_Bush   (Massive sprawling thorny shrub exploding with magenta/pink/crimson bracts)
 6. Royal_Rose_MultiSize_Bushes        (Trio of Large, Medium & Small bushes overflowing with 5-color roses)
 7. Tropical_Hibiscus_Saffron_Red_Bush (Glossy dark foliage shrub with wide red, saffron & yellow hibiscus + stamens)
 8. Cottage_Hydrangea_Blue_Violet_Bush (Lush dome shrub packed with sky-blue, lavender-purple & white blossom domes)
 9. Dwarf_Colorful_Border_Shrubs_Set   (4 compact small bushes bursting with marigold, yellow, purple & scarlet blooms)
10. Grand_Mixed_Wildflower_Hedge_Bank  (Long 3-tier rainbow floral hedge bank combining tall, mid & dwarf shrubs)

LONG CLIMBING & FRUITING VINES ("lambi bel - lauki, kaddu, karela, angoor, phoolon ki bel"):
11. Long_Lauki_BottleGourd_Trellis_Vine (7m bamboo pergola vine with tendrils, white flowers & 9 hanging pale-green Lauki)
12. Sprawling_Kaddu_Pumpkin_Vine_Patch  (Trailing soil & fence vine runners, golden blossoms & 8 ribbed orange/green Kaddu)
13. Climbing_Karela_Kheera_Gourd_Fence  (Bamboo trellis creeper with bumpy emerald Karela, Kheera cucumbers & yellow blooms)
14. Flowering_Bougainvillea_Vine_Arch   (4.2m garden arch cascading with magenta bougainvillea, white jasmine & gold trumpets)
15. Hanging_Grapevine_Tomato_Arbor_Wall (Stone-column arbor loaded with hanging purple/green grape clusters & red tomatoes)
"""
import math
import os
import random
import sys

_CUR_DIR = os.path.dirname(os.path.abspath(__file__))
if _CUR_DIR not in sys.path:
    sys.path.insert(0, _CUR_DIR)

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

from vault_lib import (
    PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset, link,
    box, cyl, cone, sphere, tube_curve, loft_tube_mesh, build_leaf_sprigs_mesh,
    make_noise_mat, set_inp, render_pack_preview_grid, save_catalog_entries
)
from shoorveer_rigs import _fractured_crag_rock
from pack_17_natural_worlds_palaces import (
    _make_petal_mat, _get_flora_mats,
    _undulating_terrain_mesh, _branching_forest_tree, _grass_tuft_mesh
)


def _make_mega_alpine_snow_mat(name="V_MegaAlpineSnowRock"):
    """Slope & Altitude geological mountain shader: crisp snow on gentler high ridges & valleys, dark rugged granite cliffs on all steep faces."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])

    gm = ns.new("ShaderNodeNewGeometry")
    sep_n = ns.new("ShaderNodeSeparateXYZ")
    ls.new(gm.outputs["Normal"], sep_n.inputs["Vector"])
    tc = ns.new("ShaderNodeTexCoord")
    sep_p = ns.new("ShaderNodeSeparateXYZ")
    ls.new(tc.outputs["Object"], sep_p.inputs["Vector"])

    no = ns.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 2.4
    no.inputs["Detail"].default_value = 10.0
    no.inputs["Roughness"].default_value = 0.65
    ls.new(tc.outputs["Object"], no.inputs["Vector"])

    # Rock cracks Voronoi for sharp granite ridges
    no_fine = ns.new("ShaderNodeTexNoise")
    no_fine.inputs["Scale"].default_value = 14.0
    no_fine.inputs["Detail"].default_value = 8.0
    ls.new(tc.outputs["Object"], no_fine.inputs["Vector"])

    # Altitude factor normalized cleanly for 0..14m peaks: clamp(Z / 6.0) * 0.35 + Normal.Z * 1.15 - Noise * 0.32
    div_z = ns.new("ShaderNodeMath"); div_z.operation = "MULTIPLY"; div_z.inputs[1].default_value = 0.045
    ls.new(sep_p.outputs["Z"], div_z.inputs[0])
    mul_nz = ns.new("ShaderNodeMath"); mul_nz.operation = "MULTIPLY"; mul_nz.inputs[1].default_value = 1.20
    ls.new(sep_n.outputs["Z"], mul_nz.inputs[0])
    add1 = ns.new("ShaderNodeMath"); add1.operation = "ADD"
    ls.new(mul_nz.outputs["Value"], add1.inputs[0])
    ls.new(div_z.outputs["Value"], add1.inputs[1])
    sub_n = ns.new("ShaderNodeMath"); sub_n.operation = "SUBTRACT"
    ls.new(add1.outputs["Value"], sub_n.inputs[0])
    mul_n = ns.new("ShaderNodeMath"); mul_n.operation = "MULTIPLY"; mul_n.inputs[1].default_value = 0.42
    ls.new(no.outputs["Fac"], mul_n.inputs[0])
    ls.new(mul_n.outputs["Value"], sub_n.inputs[1])

    # Three-band alpine blend: Dark granite cliffs (<0.74) -> Rocky slate/moss transition (0.74..0.88) -> Crisp Snow (>0.90)
    rmp = ns.new("ShaderNodeValToRGB")
    e0 = rmp.color_ramp.elements[0]
    e0.position = 0.68
    e0.color = (0.09, 0.095, 0.11, 1.0)
    e1 = rmp.color_ramp.elements[1]
    e1.position = 0.90
    e1.color = (0.94, 0.96, 1.00, 1.0)
    e_mid = rmp.color_ramp.elements.new(0.79)
    e_mid.color = (0.24, 0.23, 0.23, 1.0)
    ls.new(sub_n.outputs["Value"], rmp.inputs["Fac"])
    ls.new(rmp.outputs["Color"], bs.inputs["Base Color"])

    rmp_r = ns.new("ShaderNodeValToRGB")
    rmp_r.color_ramp.elements[0].position = 0.70; rmp_r.color_ramp.elements[0].color = (0.90, 0.90, 0.90, 1.0)
    rmp_r.color_ramp.elements[1].position = 0.92; rmp_r.color_ramp.elements[1].color = (0.40, 0.40, 0.40, 1.0)
    ls.new(sub_n.outputs["Value"], rmp_r.inputs["Fac"])
    ls.new(rmp_r.outputs["Color"], bs.inputs["Roughness"])

    bmp = ns.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.68; bmp.inputs["Distance"].default_value = 0.06
    ls.new(no_fine.outputs["Fac"], bmp.inputs["Height"]); ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


# ==============================================================================
# SPECIALTY SHADERS FOR VOLCANO, VEG SKINS & ORCHARD FRUITS
# ==============================================================================
def _get_pack19_mats():
    fm = _get_flora_mats()
    fm.update({
        "magenta": _make_petal_mat("V_FlwMagenta", (0.86, 0.04, 0.42), (1.00, 0.18, 0.62), sss=0.52),
        "coral":   _make_petal_mat("V_FlwCoral",   (0.95, 0.24, 0.18), (1.00, 0.52, 0.36), sss=0.45),
        "lavender":_make_petal_mat("V_FlwLavend",  (0.56, 0.38, 0.90), (0.80, 0.66, 1.00), sss=0.48),
        "skyblue": _make_petal_mat("V_FlwSkyBlue", (0.14, 0.52, 0.96), (0.48, 0.78, 1.00), sss=0.45),
        "lauki":   make_noise_mat("V_LaukiSkin",   (0.46, 0.74, 0.30), (0.66, 0.88, 0.44), rough=0.34, scale=14.0, bump=0.06, sss=0.22, coat=0.25),
        "kaddu_o": make_noise_mat("V_KadduOrange", (0.86, 0.30, 0.02), (0.98, 0.48, 0.06), rough=0.42, scale=10.0, bump=0.14, sss=0.12),
        "kaddu_g": make_noise_mat("V_KadduGreen",  (0.10, 0.30, 0.06), (0.24, 0.46, 0.12), rough=0.44, scale=12.0, bump=0.18),
        "karela":  make_noise_mat("V_KarelaGreen", (0.06, 0.34, 0.05), (0.16, 0.50, 0.09), rough=0.46, scale=28.0, bump=0.45),
        "kheera":  make_noise_mat("V_KheeraGreen", (0.08, 0.44, 0.08), (0.26, 0.62, 0.16), rough=0.26, scale=18.0, bump=0.16, coat=0.40),
        "grape_p": make_noise_mat("V_GrapePurple", (0.20, 0.04, 0.28), (0.38, 0.10, 0.48), rough=0.24, scale=20.0, sss=0.28, coat=0.55),
        "grape_g": make_noise_mat("V_GrapeGreen",  (0.44, 0.72, 0.14), (0.64, 0.86, 0.26), rough=0.24, scale=20.0, sss=0.32, coat=0.55),
        "tomato":  make_noise_mat("V_TomatoRed",   (0.82, 0.06, 0.03), (0.98, 0.16, 0.06), rough=0.16, scale=16.0, sss=0.24, coat=0.80),
        "vine_stem": make_noise_mat("V_VineStem",  (0.10, 0.32, 0.06), (0.22, 0.44, 0.11), rough=0.72, scale=18.0, bump=0.28),
        "volc_rock": make_noise_mat("V_VolcBasalt",(0.04, 0.038, 0.04), (0.13, 0.11, 0.10), rough=0.88, scale=8.5, bump=0.65),
        "lava_glow": make_noise_mat("V_MagmaLava", (0.98, 0.24, 0.02), (1.00, 0.65, 0.05), rough=0.30, scale=7.0, em=(1.0, 0.36, 0.02), em_str=7.5),
        "bamboo":    make_noise_mat("V_BambooPole",(0.48, 0.38, 0.16), (0.66, 0.54, 0.26), rough=0.56, scale=18.0, bump=0.18, wave=True, stripe_axis="Z"),
    })
    return fm


# ==============================================================================
# FAST BATCHED BOTANICAL MESH BUILDERS (100s of 3D Flowers, Leaves & Veggies)
# ==============================================================================
def _batch_flowers_mesh(col, mat_petal, mat_core, name, bloom_specs):
    """Build dozens/hundreds of layered 3D cupped flowers in one fast batched bmesh pair (petals + golden centers).
    bloom_specs: list of (pos_xyz, normal_xyz, radius, n_petals, n_layers, cup_deg)
    """
    bm_p = bmesh.new()
    bm_c = bmesh.new()
    up_ref = Vector((0, 0, 1))
    for idx, spec in enumerate(bloom_specs):
        pos = Vector(spec[0])
        nrm = Vector(spec[1]).normalized() if Vector(spec[1]).length > 1e-4 else up_ref
        fl_r = spec[2]
        n_pet = spec[3]
        n_lay = spec[4]
        cup_deg = spec[5]
        q_rot = up_ref.rotation_difference(nrm).to_matrix()

        # Cupped layered petals
        for li in range(n_lay):
            lt = li / max(1, n_lay - 1) if n_lay > 1 else 0.0
            np_cur = max(4, n_pet - li * 2)
            p_len = fl_r * (1.0 - 0.30 * lt)
            p_wid = p_len * 0.54
            pitch = math.radians(cup_deg + lt * 30.0)
            for pi in range(np_cur):
                yaw = (pi + 0.5 * li) * (2.0 * math.pi / np_cur) + idx * 0.37
                rm = q_rot @ Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(pitch, 3, "X")
                grid = []
                for rs in range(3):
                    u = rs / 2.0
                    row = []
                    for ws in (-1, 0, 1):
                        lx = ws * p_wid * math.sin(max(0.22, u * math.pi * 0.80))
                        ly = u * p_len
                        lz = (ws ** 2) * p_len * 0.14 + (u ** 1.7) * p_len * 0.18
                        row.append(bm_p.verts.new(pos + rm @ Vector((lx, ly, lz))))
                    grid.append(row)
                for ri in range(2):
                    for ci in range(2):
                        bm_p.faces.new((grid[ri][ci], grid[ri][ci + 1], grid[ri + 1][ci + 1], grid[ri + 1][ci])).smooth = True

        # Low-poly octahedral/dome floral core stamen center
        cr = fl_r * 0.20
        v_top = bm_c.verts.new(pos + q_rot @ Vector((0, 0, cr * 1.15)))
        v_bot = bm_c.verts.new(pos + q_rot @ Vector((0, 0, -cr * 0.2)))
        ring = [
            bm_c.verts.new(pos + q_rot @ Vector((math.cos(a) * cr, math.sin(a) * cr, cr * 0.35)))
            for a in (k * 2.0 * math.pi / 6 for k in range(6))
        ]
        for k in range(6):
            kn = (k + 1) % 6
            bm_c.faces.new((ring[k], ring[kn], v_top)).smooth = True
            bm_c.faces.new((ring[kn], ring[k], v_bot)).smooth = True

    bmesh.ops.recalc_face_normals(bm_p, faces=list(bm_p.faces))
    bmesh.ops.recalc_face_normals(bm_c, faces=list(bm_c.faces))
    me_p = bpy.data.meshes.new(f"{name}_PetalsMesh"); bm_p.to_mesh(me_p); bm_p.free()
    me_c = bpy.data.meshes.new(f"{name}_CoresMesh"); bm_c.to_mesh(me_c); bm_c.free()
    ob_p = bpy.data.objects.new(f"{name}_Petals", me_p); ob_p.data.materials.append(mat_petal)
    ob_c = bpy.data.objects.new(f"{name}_Cores", me_c); ob_c.data.materials.append(mat_core)
    return [link(ob_p, col), link(ob_c, col)]


def _batch_broad_leaves_mesh(col, mat, name, leaf_specs):
    """Build 3D curved heart/teardrop green vine/bush leaves (pos, dir_xyz, length, width) in one fast mesh."""
    bm = bmesh.new()
    up_ref = Vector((0, 0, 1))
    for pos_t, dir_t, L, W in leaf_specs:
        pos = Vector(pos_t)
        dv = Vector(dir_t)
        dv.z = dv.z * 0.45
        if dv.length < 1e-4:
            dv = Vector((1, 0, 0))
        dv.normalize()
        side = dv.cross(up_ref)
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        nrm = side.cross(dv).normalized()
        # 5-point folded diamond/cordate leaf blade with natural droop
        v_base = bm.verts.new(pos)
        v_midL = bm.verts.new(pos + dv * (L * 0.40) - side * (W * 0.55) + nrm * (L * 0.06))
        v_midC = bm.verts.new(pos + dv * (L * 0.45) - nrm * (L * 0.02))
        v_midR = bm.verts.new(pos + dv * (L * 0.40) + side * (W * 0.55) + nrm * (L * 0.06))
        v_tip  = bm.verts.new(pos + dv * L - nrm * (L * 0.14))
        bm.faces.new((v_base, v_midL, v_tip, v_midC)).smooth = True
        bm.faces.new((v_base, v_midC, v_tip, v_midR)).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(f"{name}_Mesh"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.data.materials.append(mat)
    return link(ob, col)


def _helical_tendril(col, mat, top_loc, length=0.38, turns=4.5, r_coil=0.032):
    """Build a curly corkscrew vine tendril gripping air/trellis."""
    pts = []
    cx, cy, cz = top_loc
    n_pts = 18
    for i in range(n_pts):
        t = i / (n_pts - 1)
        ang = t * turns * 2.0 * math.pi
        rad = r_coil * math.sin(t * math.pi)
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad, cz - t * length))
    return tube_curve(col, mat, pts, rad=0.008, res=3)


def _sculpt_lauki(col, mat_skin, mat_stem, top_loc, length=0.68, curve_x=0.07, scale=1.0, tilt=0.08):
    """Sculpt realistic hanging Bottle Gourd (Lauki/Ghiyya): slim curved neck expanding into plump teardrop belly."""
    cx, cy, cz = top_loc
    rings = []
    n_steps = 11
    for i in range(n_steps):
        t = i / (n_steps - 1)
        # Profile: narrow stem base -> slim neck (t=0.25) -> plump lower belly (t=0.78) -> rounded bottom (t=1.0)
        if t < 0.05:
            rad = 0.015
        elif t < 0.35:
            rad = 0.032 + 0.016 * math.sin((t - 0.05) / 0.30 * math.pi)
        else:
            u = (t - 0.35) / 0.65
            rad = 0.036 + 0.068 * math.sin(u * math.pi * 0.88)
        if i == n_steps - 1:
            rad = 0.012
        px = cx + math.sin(t * math.pi) * curve_x * scale + tilt * t * length * scale
        py = cy + 0.02 * math.sin(t * 3.14) * scale
        pz = cz - t * length * scale
        rings.append({"pos": (px, py, pz), "rx": rad * scale, "ry": rad * scale})
    stem = cyl(col, mat_stem, 0.014 * scale, 0.09 * scale, (cx, cy, cz + 0.04 * scale), segs=6)
    gourd = loft_tube_mesh(col, mat_skin, "LaukiGourd", rings, n_seg=14, cap_start=True, cap_end=True, subdiv=1)
    return [stem, gourd]


def _sculpt_ribbed_kaddu(col, mat_skin, mat_stem, loc, rad=0.32, height=0.24, ribs=12, rot_z=0.0):
    """Sculpt realistic deeply-ribbed Pumpkin (Kaddu/Kumhda) with curved woody stalk on top."""
    bm = bmesh.new()
    n_u = ribs * 3
    n_v = 12
    cx, cy, cz = loc
    grid = []
    for iv in range(1, n_v):
        phi = (iv / n_v) * math.pi - math.pi * 0.5  # -pi/2 .. +pi/2
        row = []
        for iu in range(n_u):
            theta = (iu / n_u) * 2.0 * math.pi + rot_z
            rib_groove = 1.0 - 0.14 * abs(math.sin(ribs * 0.5 * theta)) ** 1.6
            # Flatten top & bottom poles slightly like a real kaddu
            r_xy = math.cos(phi) * rad * rib_groove
            pz = cz + height * 0.5 + math.sin(phi) * (height * 0.5) * (0.86 + 0.14 * abs(math.sin(ribs * 0.5 * theta)))
            row.append(bm.verts.new((cx + math.cos(theta) * r_xy, cy + math.sin(theta) * r_xy, pz)))
        grid.append(row)
    v_bot = bm.verts.new((cx, cy, cz + height * 0.09))
    v_top = bm.verts.new((cx, cy, cz + height * 0.88))
    for iv in range(len(grid) - 1):
        for iu in range(n_u):
            inext = (iu + 1) % n_u
            bm.faces.new((grid[iv][iu], grid[iv][inext], grid[iv + 1][inext], grid[iv + 1][iu])).smooth = True
    for iu in range(n_u):
        inext = (iu + 1) % n_u
        bm.faces.new((v_bot, grid[0][inext], grid[0][iu])).smooth = True
        bm.faces.new((grid[-1][iu], grid[-1][inext], v_top)).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new("Kaddu_Mesh"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("KadduPumpkin", me); ob.data.materials.append(mat_skin)
    stalk = tube_curve(col, mat_stem, [
        (cx, cy, cz + height * 0.84),
        (cx + rad * 0.06, cy, cz + height * 1.02),
        (cx + rad * 0.18, cy + rad * 0.04, cz + height * 1.12),
    ], rad=rad * 0.09, res=3)
    return [link(ob, col), stalk]


def _sculpt_karela_or_kheera(col, mat_skin, mat_stem, top_loc, length=0.34, width=0.045, bumpy=True):
    """Sculpt bumpy Bitter Gourd (Karela) or smooth curved Cucumber (Kheera)."""
    cx, cy, cz = top_loc
    rings = []
    for i in range(9):
        t = i / 8.0
        rad = width * (math.sin(max(0.10, t * math.pi)) ** 0.72)
        if bumpy:
            rad *= (0.85 + 0.25 * abs(math.sin(t * 22.0)))
        rings.append({"pos": (cx + math.sin(t * math.pi) * 0.035, cy, cz - t * length), "rx": rad, "ry": rad})
    stem = cyl(col, mat_stem, 0.008, 0.06, (cx, cy, cz + 0.025), segs=5)
    body = loft_tube_mesh(col, mat_skin, "GourdFruit", rings, n_seg=10, cap_start=True, cap_end=True, subdiv=0)
    return [stem, body]


def _sculpt_grape_bunch(col, mat_berry, mat_stem, top_loc, scale=1.0, seed=1):
    """Sculpt conical hanging cluster of glossy grapes (Angoor ka guchha) packed in one bmesh."""
    rng = random.Random(seed)
    bm = bmesh.new()
    cx, cy, cz = top_loc
    for layer in range(5):
        lt = layer / 4.0
        n_b = max(3, int(9 - layer * 1.7))
        ring_r = (0.075 - lt * 0.055) * scale
        lz = cz - (0.05 + lt * 0.24) * scale
        for bi in range(n_b):
            ang = bi * 2.0 * math.pi / n_b + layer * 0.5
            bx = cx + math.cos(ang) * ring_r * rng.uniform(0.6, 1.05)
            by = cy + math.sin(ang) * ring_r * rng.uniform(0.6, 1.05)
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.028 * scale,
                                       matrix=Matrix.Translation((bx, by, lz + rng.uniform(-0.01, 0.01))))
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.026 * scale, matrix=Matrix.Translation((cx, cy, cz - 0.30 * scale)))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new("GrapeCluster_Mesh"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("GrapeCluster", me); ob.data.materials.append(mat_berry)
    stem = cyl(col, mat_stem, 0.009 * scale, 0.08 * scale, (cx, cy, cz), segs=5)
    return [stem, link(ob, col)]


# ==============================================================================
# BUILD ALL 15 MOUNTAINS, FLORAL BUSHES & FRUITING/FLOWERING VINES (PACK 19)
# ==============================================================================
def build_pack():
    new_pack_scene()
    M = get_mats()
    FM = _get_pack19_mats()
    slope_snow_mat = _make_mega_alpine_snow_mat()
    root = make_col("Pack19_Mountains_FloralBushes_Vines")
    entries, created = [], []
    rng = random.Random(1901)

    # --------------------------------------------------------------------------
    # PART A: 4 COLOSSAL MOUNTAINS ("bade bade phad")
    # --------------------------------------------------------------------------

    # 1. MEGA HIMALAYAN TRIPLE MASSIF
    c = make_col("Mega_Himalayan_Triple_Massif", root)
    peaks = [(-5.4, 1.4, 10.6, 0.40), (0.4, -0.6, 14.5, 0.32), (6.5, 1.8, 11.8, 0.38)]
    def _himalaya_h(x, y):
        ridge1 = (1.0 - abs(math.sin(x * 0.28 + y * 0.21))) ** 1.85
        ridge2 = (1.0 - abs(math.cos(x * 0.72 - y * 0.61))) ** 1.5
        ridge3 = (1.0 - abs(math.sin(x * 1.45 + y * 1.15))) ** 1.3
        h_max = 0.0
        for px, py, ph, falloff in peaks:
            d = math.hypot((x - px) * 0.90, (y - py) * 1.05)
            cone_h = max(0.0, ph - d * ph * falloff * 0.24)
            if cone_h > h_max:
                h_max = cone_h
        if h_max > 0.25:
            h_max += ridge1 * (2.2 + 0.14 * h_max) + ridge2 * 0.92 + ridge3 * 0.35
        return max(-0.2, h_max - 0.35)
    terr = _undulating_terrain_mesh(c, slope_snow_mat, "HimalayaMassifMesh", 28.0, 24.0, 96, 84, _himalaya_h)
    parts = [terr]
    # Angular fractured granite rock ribs along lower glacial moraine slopes
    for ci in range(10):
        cx, cy = rng.uniform(-10.5, 10.5), rng.uniform(-9.0, 8.0)
        cz = _himalaya_h(cx, cy)
        if cz < 5.5:
            parts.append(_fractured_crag_rock(c, M["pbr_rock_cracked"], f"HimaMoraine_{ci}", (2.4, 1.9, 1.3), (cx, cy, cz - 0.4), seed=ci + 120))
    for tx, ty in [(-10.8, -7.2), (-6.8, -8.5), (0.2, -9.2), (7.5, -8.0), (11.2, -5.5), (-9.8, 6.8), (10.6, 7.2)]:
        tz = _himalaya_h(tx, ty)
        if tz < 3.4:
            parts.extend(_branching_forest_tree(c, M, (tx, ty, tz - 0.1), height=3.1, pine=True, seed=int(abs(tx * 17 + ty))))
    created.append(join_asset(root, "Mega_Himalayan_Triple_Massif", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Mega_Himalayan_Triple_Massif", "pack": "19_mountains_floral_bushes_vines.blend", "category": "mountains", "keywords": ["big mountain", "bade pahad", "phad", "himalaya", "snow peak", "massif", "triple peak", "everest"]})

    # 2. GRAND VOLCANIC CRATER PEAK
    c = make_col("Grand_Volcanic_Crater_Peak", root)
    def _volc_h(x, y):
        r = math.hypot(x, y)
        slope = 11.2 * math.exp(-((r / 7.4) ** 1.42))
        crater_bowl = -4.2 * math.exp(-((r / 2.05) ** 2.3))
        flute = 0.72 * (1.0 - abs(math.sin(math.atan2(y, x) * 11.0))) * min(1.0, r / 3.0) * math.exp(-r / 9.2)
        rough = 0.42 * math.sin(x * 0.85 + y * 0.72) + 0.22 * math.cos(x * 1.9 - y * 1.6)
        return max(-0.2, slope + crater_bowl + flute + rough - 0.35)
    v_terr = _undulating_terrain_mesh(c, FM["volc_rock"], "VolcanoConeMesh", 25.0, 25.0, 86, 86, _volc_h)
    caldera_lava = cyl(c, FM["lava_glow"], 1.85, 0.40, (0, 0, _volc_h(0, 0) + 0.52), segs=24)
    parts = [v_terr, caldera_lava]
    # Twin branching glowing magma lava streams spilling down sculpted volcanic gullies
    for side_f, ang_off in ((-1, -0.35), (1, 0.25)):
        lava_pts = []
        for i in range(9):
            dist = 1.65 + i * 1.05
            lx = math.sin(i * 0.55 + ang_off) * 0.85 + side_f * 0.45 * (i / 8.0)
            ly = -dist
            lava_pts.append((lx, ly, _volc_h(lx, ly) + 0.06))
        parts.append(tube_curve(c, FM["lava_glow"], lava_pts, rad=0.14 if side_f < 0 else 0.10, res=4))
    for ri in range(8):
        ang = ri * 2.0 * math.pi / 8 + 0.3
        rx, ry = math.cos(ang) * rng.uniform(5.8, 9.8), math.sin(ang) * rng.uniform(5.8, 9.8)
        parts.append(_fractured_crag_rock(c, FM["volc_rock"], f"BasaltOutcrop_{ri}", (2.2, 1.8, 1.1), (rx, ry, _volc_h(rx, ry) - 0.35), seed=ri + 30))
    created.append(join_asset(root, "Grand_Volcanic_Crater_Peak", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Grand_Volcanic_Crater_Peak", "pack": "19_mountains_floral_bushes_vines.blend", "category": "mountains", "keywords": ["volcano", "jwalamukhi", "big mountain", "phad", "lava", "crater", "basalt peak"]})

    # 3. MONUMENTAL RED SANDSTONE CANYON BUTTE
    c = make_col("Monumental_Red_Sandstone_Canyon", root)
    def _canyon_h(x, y):
        canyon_x = math.sin(y * 0.22) * 2.1
        dc = abs(x - canyon_x)
        wall_h = 9.2 * (1.0 - math.exp(-((max(0.0, dc - 1.5) / 3.1) ** 2.3)))
        outer_drop = max(0.0, 1.0 - max(0.0, (math.hypot(x * 0.80, y * 0.85) - 7.8) / 4.8))
        raw = wall_h * outer_drop
        # Crisp multi-step sedimentary sandstone strata ledges!
        terrace = math.floor(raw * 1.4) / 1.4 + (raw * 1.4 - math.floor(raw * 1.4)) * 0.25
        noise = 0.28 * math.sin(x * 0.95 + y * 0.78) + 0.16 * math.cos(x * 2.1 - y * 1.6)
        return max(0.0, terrace + noise)
    c_terr = _undulating_terrain_mesh(c, M["pbr_red_sandstone"], "RedCanyonMesa", 26.0, 22.0, 88, 76, _canyon_h)
    parts = [c_terr]
    for ci in range(8):
        cx = rng.choice([-1, 1]) * rng.uniform(5.5, 9.8)
        cy = rng.uniform(-7.0, 7.0)
        parts.append(_fractured_crag_rock(c, M["pbr_red_sandstone"], f"MesaScree_{ci}", (2.2, 1.8, 1.1), (cx, cy, _canyon_h(cx, cy) - 0.3), seed=ci + 61))
    created.append(join_asset(root, "Monumental_Red_Sandstone_Canyon", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Monumental_Red_Sandstone_Canyon", "pack": "19_mountains_floral_bushes_vines.blend", "category": "mountains", "keywords": ["canyon", "red mountain", "mesa", "butte", "sandstone cliff", "bade pahad", "desert mountain"]})

    # 4. EMERALD MONSOON WESTERN GHATS PEAK + WATERFALL
    c = make_col("Emerald_Monsoon_WesternGhats_Peak", root)
    def _ghat_h(x, y):
        r1 = 1.0 - abs(math.sin(x * 0.32 + y * 0.26))
        base = max(0.0, 10.2 - 0.50 * math.hypot(x * 0.88, y * 0.95))
        terrace = math.floor(base * 0.85) / 0.85 * 0.35 + base * 0.65
        gorge = -1.7 * math.exp(-((x / 1.45) ** 2)) * max(0.0, min(1.0, (2.2 - y) / 5.2))
        return max(-0.2, terrace + (r1 ** 2) * 1.65 + gorge - 0.2)
    g_terr = _undulating_terrain_mesh(c, M["pbr_leafy_grass"], "GhatsPeakMesh", 26.0, 22.0, 86, 76, _ghat_h)
    parts = [g_terr]
    for ci in range(7):
        cx, cy = rng.uniform(-7.5, 7.5), rng.uniform(-6.5, 6.5)
        parts.append(_fractured_crag_rock(c, M["pbr_cliff"], f"GhatRockLedge_{ci}", (2.4, 1.9, 1.2), (cx, cy, _ghat_h(cx, cy) - 0.4), seed=ci + 88))
    # Stepped cascading misty waterfall + plunge foam at the gorge base
    wf_pts = [(math.sin(i * 0.35) * 0.16, 0.2 - i * 1.15, _ghat_h(0.0, 0.2 - i * 1.15) + 0.10) for i in range(9)]
    parts.append(tube_curve(c, M["pbr_waterfall_foam"], wf_pts, rad=0.38, res=4))
    parts.append(cyl(c, M["pbr_water_stream"], 2.1, 0.14, (0.0, -8.8, max(0.1, _ghat_h(0.0, -8.8)) + 0.08), segs=22))
    for tx, ty in [(-6.5, -5.5), (6.2, -5.0), (-5.2, 4.5), (5.5, 4.2), (-2.8, -6.8), (3.1, -6.4), (-7.8, 0.5), (7.6, -0.4)]:
        parts.extend(_branching_forest_tree(c, M, (tx, ty, _ghat_h(tx, ty) - 0.1), height=3.1, pine=False, seed=int(abs(tx * 19 + ty))))
    created.append(join_asset(root, "Emerald_Monsoon_WesternGhats_Peak", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Emerald_Monsoon_WesternGhats_Peak", "pack": "19_mountains_floral_bushes_vines.blend", "category": "mountains", "keywords": ["green mountain", "sahyadri", "western ghats", "monsoon", "phad", "cliff", "jungle mountain"]})

    # --------------------------------------------------------------------------
    # PART B: 6 DIVERSE FLOWERING BUSHES (Large, Medium, Small, Rainbow, Hedges)
    # --------------------------------------------------------------------------

    # 5. GIANT BOUGAINVILLEA MAGENTA/CRIMSON BUSH (Badi Phoolon Wali Jhadi)
    c = make_col("Giant_Bougainvillea_Magenta_Bush", root)
    parts = []
    tips = []
    for bi in range(14):
        ang = bi * 2.0 * math.pi / 14 + rng.uniform(-0.15, 0.15)
        rad = rng.uniform(0.9, 1.65)
        bh = rng.uniform(1.3, 2.35)
        bx, by = math.cos(ang) * rad, math.sin(ang) * rad
        parts.append(tube_curve(c, M["bark"], [
            (math.cos(ang) * 0.12, math.sin(ang) * 0.12, 0.0),
            (bx * 0.55, by * 0.55, bh * 0.52),
            (bx, by, bh)
        ], rad=0.045, res=3))
        tips.append((bx * 0.85, by * 0.85, bh * 0.82, math.cos(ang), math.sin(ang), 0.35))
        tips.append((bx * 0.55, by * 0.55, bh * 0.55, math.cos(ang), math.sin(ang), 0.25))
    parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_broad"], "BougFoliage", tips, sprig_size=0.92, cards_per_tip=3, seed=501))
    b_mag, b_pink, b_red = [], [], []
    for fi in range(110):
        ang = rng.uniform(0, 6.28); frad = rng.uniform(0.25, 1.72); fz = rng.uniform(0.45, 2.40) * math.sqrt(max(0.15, 1.0 - (frad / 1.95) ** 2))
        px, py = math.cos(ang) * frad, math.sin(ang) * frad
        nrm = (px, py, max(0.2, fz * 0.6))
        [b_mag, b_pink, b_red][fi % 3].append(((px, py, fz + 0.18), nrm, rng.uniform(0.09, 0.14), 5, 2, 34.0))
    parts.extend(_batch_flowers_mesh(c, FM["magenta"], FM["white"], "BougMag", b_mag))
    parts.extend(_batch_flowers_mesh(c, FM["pink"], FM["white"], "BougPink", b_pink))
    parts.extend(_batch_flowers_mesh(c, FM["red"], FM["yellow"], "BougCrimson", b_red))
    created.append(join_asset(root, "Giant_Bougainvillea_Magenta_Bush", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Giant_Bougainvillea_Magenta_Bush", "pack": "19_mountains_floral_bushes_vines.blend", "category": "floral_bushes", "keywords": ["bougainvillea", "big bush", "badi jhadi", "jhadiya", "pink flower", "magenta bush", "colorful shrub"]})

    # 6. ROYAL ROSE MULTISIZE BUSHES TRIO (Large + Medium + Small Gulab Jhadiya)
    c = make_col("Royal_Rose_MultiSize_Bushes", root)
    parts = []
    rose_groups = {"red": [], "yellow": [], "pink": [], "saffron": [], "white": []}
    rose_keys = list(rose_groups.keys())
    for bx, by, sc, n_fl in [(-1.45, 0.1, 1.25, 36), (0.0, -0.1, 0.92, 26), (1.35, 0.15, 0.62, 18)]:
        rtips = [(bx + math.cos(i * 0.9) * 0.46 * sc, by + math.sin(i * 0.9) * 0.46 * sc, (0.35 + (i % 3) * 0.24) * sc, math.cos(i), math.sin(i), 0.4) for i in range(10)]
        parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_broad"], f"RoseBushLeaves_{sc}", rtips, sprig_size=0.68 * sc, cards_per_tip=3, seed=int(sc * 100)))
        for st_i in range(4):
            ang = st_i * 1.57 + 0.3
            parts.append(tube_curve(c, M["bark"], [(bx, by, 0), (bx + math.cos(ang) * 0.35 * sc, by + math.sin(ang) * 0.35 * sc, 0.68 * sc)], rad=0.025 * sc, res=2))
        for fi in range(n_fl):
            ang = rng.uniform(0, 6.28); rad = rng.uniform(0.15, 0.66) * sc; fz = rng.uniform(0.32, 1.05) * sc
            px, py = bx + math.cos(ang) * rad, by + math.sin(ang) * rad
            rose_groups[rose_keys[fi % len(rose_keys)]].append(((px, py, fz), (px - bx, py - by, 0.5), 0.095 * max(0.75, sc), 8, 3, 24.0))
    for k, sp in rose_groups.items():
        if sp:
            parts.extend(_batch_flowers_mesh(c, FM[k], FM["yellow"], f"Rose_{k}", sp))
    created.append(join_asset(root, "Royal_Rose_MultiSize_Bushes", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Royal_Rose_MultiSize_Bushes", "pack": "19_mountains_floral_bushes_vines.blend", "category": "floral_bushes", "keywords": ["rose bush", "gulab jhadi", "jhadiya", "small bush", "medium bush", "large bush", "colorful flowers"]})

    # 7. TROPICAL HIBISCUS SAFFRON/RED BUSH (Gudhal Jhadi)
    c = make_col("Tropical_Hibiscus_Saffron_Red_Bush", root)
    parts = []
    htips = [(math.cos(i * 0.72) * 0.72, math.sin(i * 0.72) * 0.72, 0.42 + (i % 4) * 0.32, math.cos(i), math.sin(i), 0.45) for i in range(14)]
    parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_mango"], "HibiscusLeaves", htips, sprig_size=0.85, cards_per_tip=3, seed=707))
    h_red, h_saf, h_yel = [], [], []
    for fi in range(54):
        ang = rng.uniform(0, 6.28); rad = rng.uniform(0.32, 0.98); fz = rng.uniform(0.42, 1.55)
        px, py = math.cos(ang) * rad, math.sin(ang) * rad
        [h_red, h_saf, h_yel][fi % 3].append(((px, py, fz), (px, py, 0.45), rng.uniform(0.11, 0.16), 5, 1, 52.0))
    parts.extend(_batch_flowers_mesh(c, FM["red"], FM["yellow"], "HibRed", h_red))
    parts.extend(_batch_flowers_mesh(c, FM["saffron"], FM["red"], "HibSaf", h_saf))
    parts.extend(_batch_flowers_mesh(c, FM["yellow"], FM["red"], "HibYel", h_yel))
    created.append(join_asset(root, "Tropical_Hibiscus_Saffron_Red_Bush", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Tropical_Hibiscus_Saffron_Red_Bush", "pack": "19_mountains_floral_bushes_vines.blend", "category": "floral_bushes", "keywords": ["hibiscus", "gudhal", "jhadi", "tropical shrub", "red flower", "saffron flower", "garden bush"]})

    # 8. COTTAGE HYDRANGEA BLUE-VIOLET-WHITE DOME BUSH
    c = make_col("Cottage_Hydrangea_Blue_Violet_Bush", root)
    parts = []
    dtips = [(math.cos(i * 0.72) * 0.85, math.sin(i * 0.72) * 0.85, 0.22 + (i % 4) * 0.26, math.cos(i), math.sin(i), 0.35) for i in range(18)]
    parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_broad"], "HydrangeaLeaves", dtips, sprig_size=0.92, cards_per_tip=3, seed=808))
    hyd_b, hyd_p, hyd_w, hyd_k = [], [], [], []
    # Build 16 clustered pom-pom dome heads packed with dense tiny 4-petal florets!
    for hi in range(16):
        hang = hi * 2.0 * math.pi / 12 + 0.2
        hrad = 0.72 if hi < 11 else 0.30
        hx, hy, hz = math.cos(hang) * hrad, math.sin(hang) * hrad, 0.68 if hi < 11 else 1.25
        target_list = [hyd_b, hyd_p, hyd_w, hyd_k][hi % 4]
        for sub in range(12):
            sa = rng.uniform(0, 6.28); se = rng.uniform(0.1, 1.35)
            dx = math.cos(sa) * math.cos(se) * 0.24
            dy = math.sin(sa) * math.cos(se) * 0.24
            dz = math.sin(se) * 0.22
            target_list.append(((hx + dx, hy + dy, hz + dz), (dx, dy, dz + 0.08), 0.088, 4, 1, 56.0))
    parts.extend(_batch_flowers_mesh(c, FM["skyblue"], FM["white"], "HydSky", hyd_b))
    parts.extend(_batch_flowers_mesh(c, FM["lavender"], FM["yellow"], "HydLav", hyd_p))
    parts.extend(_batch_flowers_mesh(c, FM["white"], FM["yellow"], "HydWht", hyd_w))
    parts.extend(_batch_flowers_mesh(c, FM["pink"], FM["white"], "HydPnk", hyd_k))
    created.append(join_asset(root, "Cottage_Hydrangea_Blue_Violet_Bush", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Cottage_Hydrangea_Blue_Violet_Bush", "pack": "19_mountains_floral_bushes_vines.blend", "category": "floral_bushes", "keywords": ["hydrangea", "blue flower bush", "violet shrub", "jhadiya", "dome bush", "garden flower"]})

    # 9. DWARF COMPACT COLORFUL BORDER SHRUBS SET (Choti Phoolon Wali Jhadiya - 4 pieces)
    c = make_col("Dwarf_Colorful_Border_Shrubs_Set", root)
    parts = []
    dwarf_specs = [
        ((-1.65, 0.0, 0.0), 0.55, FM["saffron"], FM["yellow"], "DwarfMarigold"),
        ((-0.55, 0.1, 0.0), 0.48, FM["purple"],  FM["white"],  "DwarfLavender"),
        (( 0.55, 0.0, 0.0), 0.52, FM["red"],     FM["coral"],  "DwarfScarlet"),
        (( 1.65, 0.1, 0.0), 0.45, FM["skyblue"], FM["pink"],   "DwarfDaisy"),
    ]
    for idx_d, ((dx, dy, dz), rad, m1, m2, lbl) in enumerate(dwarf_specs):
        ltips = [(dx + math.cos(i) * rad * 0.65, dy + math.sin(i) * rad * 0.65, dz + 0.18 + (i % 2) * 0.16, math.cos(i), math.sin(i), 0.5) for i in range(10)]
        parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_broad"], f"{lbl}_Lvs", ltips, sprig_size=rad * 1.05, cards_per_tip=3, seed=900 + idx_d))
        g1, g2 = [], []
        for fi in range(34):
            ang = rng.uniform(0, 6.28); rr = rng.uniform(0.10, rad * 0.95); fz = dz + rng.uniform(0.18, rad * 1.15)
            px, py = dx + math.cos(ang) * rr, dy + math.sin(ang) * rr
            (g1 if fi % 2 == 0 else g2).append(((px, py, fz), (px - dx, py - dy, 0.45), 0.085, 7, 2, 40.0))
        parts.extend(_batch_flowers_mesh(c, m1, FM["yellow"], f"{lbl}A", g1))
        parts.extend(_batch_flowers_mesh(c, m2, FM["yellow"], f"{lbl}B", g2))
    created.append(join_asset(root, "Dwarf_Colorful_Border_Shrubs_Set", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Dwarf_Colorful_Border_Shrubs_Set", "pack": "19_mountains_floral_bushes_vines.blend", "category": "floral_bushes", "keywords": ["small bush", "choti jhadi", "dwarf shrub", "border flowers", "marigold bush", "colorful shrubs"]})

    # 10. GRAND MIXED RAINBOW FLOWERING HEDGE BANK (Badi + Choti Sabhi Colors Edge Hedge)
    c = make_col("Grand_Mixed_Wildflower_Hedge_Bank", root)
    parts = [box(c, M["soil"], (5.8, 1.8, 0.14), (0, 0, 0.07))]
    ht_tips = []
    for hx_i in range(26):
        hx = -2.6 + (hx_i / 25.0) * 5.2
        tier_z = 0.45 + 0.55 * (hx_i % 3 == 1) + 0.25 * (hx_i % 2 == 0)
        hy = rng.uniform(-0.45, 0.45)
        ht_tips.append((hx, hy, tier_z, rng.uniform(-0.4, 0.4), rng.uniform(-1, 1), 0.5))
    parts.append(build_leaf_sprigs_mesh(c, M["leaf_card_broad"], "HedgeLeaves", ht_tips, sprig_size=0.92, cards_per_tip=3, seed=1010))
    hedge_palette = ["red", "pink", "saffron", "yellow", "purple", "skyblue", "white", "magenta"]
    hedge_buckets = {k: [] for k in hedge_palette}
    for fi in range(200):
        hx = rng.uniform(-2.75, 2.75)
        hy = rng.uniform(-0.68, 0.68)
        hz = rng.uniform(0.28, 1.48)
        col_k = hedge_palette[fi % len(hedge_palette)]
        hedge_buckets[col_k].append(((hx, hy, hz), (0, -0.7 if hy < 0 else 0.7, 0.55), rng.uniform(0.088, 0.135), 6, 2, 42.0))
    for k, sp in hedge_buckets.items():
        parts.extend(_batch_flowers_mesh(c, FM[k], FM["yellow"], f"Hedge_{k}", sp))
    created.append(join_asset(root, "Grand_Mixed_Wildflower_Hedge_Bank", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Grand_Mixed_Wildflower_Hedge_Bank", "pack": "19_mountains_floral_bushes_vines.blend", "category": "floral_bushes", "keywords": ["flower hedge", "rainbow bush", "jhadiya", "garden fence bush", "colorful wildflowers", "landscape shrub"]})

    # --------------------------------------------------------------------------
    # PART C: 5 LONG CLIMBING & FRUITING VINES ("lambi bel — lauki, kaddu, karela, angoor, phool")
    # --------------------------------------------------------------------------

    # 11. LONG BOTTLE GOURD (LAUKI) PERGOLA TRELLIS VINE
    c = make_col("Long_Lauki_BottleGourd_Trellis_Vine", root)
    parts = []
    # Farmer's rustic bamboo machaan pergola frame (5.4m wide x 2.4m tall)
    for px in (-2.5, 0.0, 2.5):
        for py in (-0.8, 0.8):
            parts.append(cyl(c, FM["bamboo"], 0.045, 2.45, (px, py, 1.225), segs=8))
        parts.append(cyl(c, FM["bamboo"], 0.038, 1.85, (px, 0, 2.40), rot=(math.pi * 0.5, 0, 0), segs=8))
    for ry in (-0.75, -0.25, 0.25, 0.75):
        parts.append(cyl(c, FM["bamboo"], 0.032, 5.4, (0, ry, 2.45), rot=(0, math.pi * 0.5, 0), segs=8))
    # 3 long winding helical creepers climbing up posts & sprawling 6.5m across pergola roof!
    lauki_lvs = []
    lauki_flw = []
    for vi, sy in enumerate((-0.55, 0.0, 0.55)):
        sx0 = -2.5 + vi * 2.5 if vi < 2 else 2.5
        pts = [
            (sx0, -0.78, 0.05),
            (sx0 + 0.08, -0.72, 0.85),
            (sx0 - 0.07, -0.76, 1.75),
            (sx0, -0.68, 2.46),
        ]
        for st in range(10):
            u = st / 9.0
            vx = -2.4 + u * 4.8
            vy = sy + math.sin(u * 12.0 + vi) * 0.24
            vz = 2.48 + 0.05 * math.cos(u * 10.0)
            pts.append((vx, vy, vz))
            lauki_lvs.append(((vx, vy, vz + 0.04), (math.cos(u * 5 + vi), math.sin(u * 7), 0.15), 0.28, 0.24))
            lauki_lvs.append(((vx + 0.18, vy - 0.14, vz + 0.02), (-math.sin(u * 4), math.cos(u * 6), 0.1), 0.24, 0.20))
            if st % 2 == 0:
                lauki_flw.append(((vx, vy, vz + 0.08), (0, 0, 1), 0.065, 5, 1, 50.0))
                parts.append(_helical_tendril(c, FM["vine_stem"], (vx + 0.1, vy, vz), length=0.34))
        parts.append(tube_curve(c, FM["vine_stem"], pts, rad=0.026, res=4))
    parts.append(_batch_broad_leaves_mesh(c, M["leaf_rich"], "LaukiCordateLeaves", lauki_lvs))
    parts.extend(_batch_flowers_mesh(c, FM["white"], FM["yellow"], "LaukiBlossoms", lauki_flw))
    # 9 LONG SCULPTED BOTTLE GOURDS (LAUKI) hanging visibly below the pergola canopy!
    lauki_spots = [
        (-2.05, -0.35, 2.42, 0.78, 0.07, 1.05), (-1.45, 0.30, 2.42, 0.68, -0.06, 0.95),
        (-0.85, -0.10, 2.42, 0.84, 0.08, 1.12), (-0.25, 0.48, 2.42, 0.62, 0.04, 0.92),
        ( 0.35, -0.45, 2.42, 0.80, -0.08, 1.08), (0.92, 0.12, 2.42, 0.74, 0.06, 1.00),
        ( 1.50, -0.28, 2.42, 0.70, 0.05, 0.98), (1.98, 0.38, 2.42, 0.82, -0.07, 1.10),
        ( 0.02, -0.58, 2.42, 0.72, 0.06, 1.00),
    ]
    for lx, ly, lz, ll, lc, lsc in lauki_spots:
        parts.extend(_sculpt_lauki(c, FM["lauki"], FM["vine_stem"], (lx, ly, lz), length=ll, curve_x=lc, scale=lsc))
    created.append(join_asset(root, "Long_Lauki_BottleGourd_Trellis_Vine", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Long_Lauki_BottleGourd_Trellis_Vine", "pack": "19_mountains_floral_bushes_vines.blend", "category": "vines_crops", "keywords": ["lauki", "loky", "bottle gourd", "ghiyya", "dudhi", "long vine", "lambi bel", "bel", "pergola", "trellis"]})

    # 12. SPRAWLING PUMPKIN (KADDU) VINE PATCH + RUSTIC FENCE
    c = make_col("Sprawling_Kaddu_Pumpkin_Vine_Patch", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_mud_battle"], "KadduSoilBed", 6.2, 4.6, 28, 24, lambda x, y: 0.12 * math.sin(x * 0.8) * math.cos(y * 0.7))]
    # Low rear bamboo farm fence so part of the kaddu vine climbs too!
    for fx in (-2.5, 0.0, 2.5):
        parts.append(cyl(c, FM["bamboo"], 0.04, 1.15, (fx, 1.65, 0.58), segs=7))
    parts.append(cyl(c, FM["bamboo"], 0.03, 5.4, (0, 1.65, 0.95), rot=(0, math.pi * 0.5, 0), segs=7))
    kaddu_lvs, kaddu_flw = [], []
    # 3 long sprawling vine runners (6.5m winding arcs across ground & fence)
    runner_paths = [
        [(-2.5, -1.6, 0.12), (-1.4, -0.8, 0.14), (-0.2, 0.1, 0.14), (1.1, -0.5, 0.13), (2.4, 0.3, 0.15)],
        [(-2.2, 0.6, 0.14), (-0.8, 1.2, 0.22), (0.6, 1.62, 0.78), (2.1, 1.62, 0.96)],
        [(1.8, -1.5, 0.12), (0.5, -1.1, 0.13), (-0.9, -0.3, 0.14), (-2.1, 0.4, 0.15)],
    ]
    for rpi, rpts in enumerate(runner_paths):
        parts.append(tube_curve(c, FM["vine_stem"], rpts, rad=0.032, res=4))
        for si in range(len(rpts) - 1):
            p0, p1 = Vector(rpts[si]), Vector(rpts[si + 1])
            for k in range(3):
                mp = p0.lerp(p1, (k + 0.4) / 3.0)
                ang = k * 2.1 + rpi
                kaddu_lvs.append(((mp.x, mp.y, mp.z + 0.08), (math.cos(ang), math.sin(ang), 0.35), 0.34, 0.30))
                if (si + k) % 2 == 0:
                    kaddu_flw.append(((mp.x + 0.12, mp.y - 0.10, mp.z + 0.14), (0, 0, 1), 0.085, 5, 1, 36.0))
    parts.append(_batch_broad_leaves_mesh(c, M["leaf_rich"], "KadduBroadLeaves", kaddu_lvs))
    parts.extend(_batch_flowers_mesh(c, FM["saffron"], FM["yellow"], "KadduTrumpetBlooms", kaddu_flw))
    # 8 SCULPTED RIBBED PUMPKINS (KADDU) - mix of ripe orange & heirloom dark-green!
    kaddu_specs = [
        ((-1.85, -0.95, 0.04), 0.42, 0.32, "kaddu_o", 0.2),
        ((-0.60, -0.45, 0.06), 0.50, 0.38, "kaddu_o", 1.1),
        (( 0.85, -0.90, 0.05), 0.38, 0.30, "kaddu_g", 0.7),
        (( 1.95, -0.15, 0.06), 0.46, 0.34, "kaddu_o", 2.0),
        ((-1.35,  0.75, 0.06), 0.36, 0.28, "kaddu_g", 0.4),
        (( 0.15,  0.88, 0.05), 0.44, 0.33, "kaddu_o", 1.6),
        (( 1.45,  0.92, 0.05), 0.34, 0.26, "kaddu_g", 2.5),
        ((-0.10,  1.42, 0.06), 0.30, 0.24, "kaddu_o", 0.9),
    ]
    for loc_k, kr, kh, mk, rz in kaddu_specs:
        parts.extend(_sculpt_ribbed_kaddu(c, FM[mk], FM["vine_stem"], loc_k, rad=kr, height=kh, ribs=12, rot_z=rz))
    created.append(join_asset(root, "Sprawling_Kaddu_Pumpkin_Vine_Patch", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Sprawling_Kaddu_Pumpkin_Vine_Patch", "pack": "19_mountains_floral_bushes_vines.blend", "category": "vines_crops", "keywords": ["kaddu", "addu", "pumpkin", "kumhda", "sitafal", "creeper vine", "lambi bel", "farm vegetable"]})

    # 13. CLIMBING KARELA (BITTER GOURD) & KHEERA (CUCUMBER) TRELLIS FENCE
    c = make_col("Climbing_Karela_Kheera_Gourd_Fence", root)
    parts = []
    for px in (-2.4, -0.8, 0.8, 2.4):
        parts.append(cyl(c, FM["bamboo"], 0.042, 2.2, (px, 0, 1.1), segs=8))
    for rz in (0.65, 1.25, 1.85, 2.15):
        parts.append(cyl(c, FM["bamboo"], 0.025, 5.1, (0, 0, rz), rot=(0, math.pi * 0.5, 0), segs=7))
    k_lvs, k_flw = [], []
    # 4 long meandering vines weaving along the bamboo fence rails
    for vi in range(4):
        z_rail = 0.72 + vi * 0.42
        pts = [(-2.3 + s * 0.48, math.sin(s * 0.9 + vi) * 0.12, z_rail + math.sin(s * 1.4 + vi) * 0.14) for s in range(11)]
        parts.append(tube_curve(c, FM["vine_stem"], pts, rad=0.020, res=3))
        for vx, vy, vz in pts:
            k_lvs.append(((vx, vy + 0.04, vz + 0.04), (rng.uniform(-0.8, 0.8), 0.7, 0.3), 0.24, 0.20))
            k_lvs.append(((vx + 0.15, vy - 0.04, vz + 0.02), (rng.uniform(-0.8, 0.8), -0.7, 0.3), 0.22, 0.18))
            if rng.random() > 0.35:
                k_flw.append(((vx, vy - 0.08, vz + 0.05), (0, -1, 0.4), 0.052, 5, 1, 55.0))
                parts.append(_helical_tendril(c, FM["vine_stem"], (vx + 0.08, vy, vz), length=0.26))
    parts.append(_batch_broad_leaves_mesh(c, M["leaf_rich"], "KarelaLeaves", k_lvs))
    parts.extend(_batch_flowers_mesh(c, FM["yellow"], FM["saffron"], "KarelaFlowers", k_flw))
    # Alternate hanging bumpy emerald Karela (bitter gourd) and crisp Kheera (cucumbers)!
    for fi in range(12):
        fx = -2.1 + fi * 0.38
        fy = rng.choice([-0.09, 0.09])
        fz = 1.98 if fi % 2 == 0 else 1.45
        is_karela = (fi % 2 == 0)
        parts.extend(_sculpt_karela_or_kheera(c, FM["karela"] if is_karela else FM["kheera"], FM["vine_stem"],
                                              (fx, fy, fz), length=0.32 if is_karela else 0.42, width=0.048, bumpy=is_karela))
    created.append(join_asset(root, "Climbing_Karela_Kheera_Gourd_Fence", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Climbing_Karela_Kheera_Gourd_Fence", "pack": "19_mountains_floral_bushes_vines.blend", "category": "vines_crops", "keywords": ["karela", "bitter gourd", "kheera", "cucumber", "gourd", "vine", "lambi bel", "fence creeper"]})

    # 14. FLOWERING BOUGAINVILLEA, JASMINE & TRUMPET ARCH VINE ("Phoolon wali lambi bel")
    c = make_col("Flowering_Bougainvillea_Vine_Arch", root)
    parts = []
    # Dual curved garden arch arbor (2.8m wide x 3.2m tall)
    for ay in (-0.55, 0.55):
        arch_pts = []
        for si in range(17):
            u = si / 16.0
            if u < 0.25:
                arch_pts.append((-1.45, ay, u / 0.25 * 1.95))
            elif u > 0.75:
                arch_pts.append((1.45, ay, (1.0 - u) / 0.25 * 1.95))
            else:
                ang = math.pi - ((u - 0.25) / 0.50) * math.pi
                arch_pts.append((math.cos(ang) * 1.45, ay, 1.95 + math.sin(ang) * 1.35))
        parts.append(tube_curve(c, M["wood_polish"], arch_pts, rad=0.052, res=4))
    for rx in (-1.45, -1.0, -0.45, 0.0, 0.45, 1.0, 1.45):
        rz = 1.95 + math.sqrt(max(0.0, 1.45 ** 2 - rx ** 2)) * (1.35 / 1.45) if abs(rx) < 1.42 else 1.5
        parts.append(cyl(c, M["wood_polish"], 0.025, 1.25, (rx, 0, rz), rot=(math.pi * 0.5, 0, 0), segs=6))
    # Wrapping long spiral creeper stems + hanging flower curtains cascading down both sides!
    v_lvs = []
    v_mag, v_wht, v_yel, v_cor = [], [], [], []
    for side_x in (-1, 1):
        wrap_pts = []
        for wi in range(28):
            t = wi / 27.0
            if t < 0.55:
                h = (t / 0.55) * 2.05
                ang = t * 14.0
                px = side_x * 1.45 + math.cos(ang) * 0.09
                py = math.sin(ang) * 0.52
                pz = h
            else:
                u = (t - 0.55) / 0.45
                ang = math.pi * (1.0 - u) * 0.5 if side_x < 0 else u * math.pi * 0.5
                px = math.cos(math.pi - u * math.pi * 0.55) * 1.48 * (-side_x)
                py = math.sin(t * 20.0) * 0.48
                pz = 1.95 + math.sin(u * math.pi * 0.55) * 1.38
            wrap_pts.append((px, py, pz))
            v_lvs.append(((px, py, pz), (side_x, py, 0.3), 0.22, 0.16))
            for k in range(2):
                ox, oy, oz = px + rng.uniform(-0.18, 0.18), py + rng.uniform(-0.18, 0.18), pz + rng.uniform(-0.14, 0.18)
                [v_mag, v_wht, v_yel, v_cor][(wi + k) % 4].append(((ox, oy, oz), (side_x * 0.6, oy, 0.5), rng.uniform(0.085, 0.125), 5, 2, 36.0))
        parts.append(tube_curve(c, FM["vine_stem"], wrap_pts, rad=0.024, res=3))
        # Hanging cascading floral vine strands draping down from the arch top!
        for hi in range(5):
            hx = side_x * rng.uniform(0.15, 1.15)
            hy = rng.uniform(-0.48, 0.48)
            hz_top = 1.95 + math.sqrt(max(0.0, 1.45 ** 2 - hx ** 2)) * 0.90
            hang_len = rng.uniform(0.55, 1.05)
            hpts = [(hx + math.sin(j * 0.8) * 0.04, hy, hz_top - j * (hang_len / 5.0)) for j in range(6)]
            parts.append(tube_curve(c, FM["vine_stem"], hpts, rad=0.012, res=3))
            for px, py, pz in hpts[1:]:
                v_lvs.append(((px, py, pz), (0, 0, -0.5), 0.18, 0.13))
                [v_mag, v_wht, v_yel, v_cor][hi % 4].append(((px, py + 0.06, pz), (0, -0.6, 0.4), 0.092, 5, 1, 44.0))
    parts.append(_batch_broad_leaves_mesh(c, M["leaf_rich"], "ArchVineLeaves", v_lvs))
    parts.extend(_batch_flowers_mesh(c, FM["magenta"], FM["white"], "ArchMag", v_mag))
    parts.extend(_batch_flowers_mesh(c, FM["white"], FM["yellow"], "ArchWht", v_wht))
    parts.extend(_batch_flowers_mesh(c, FM["yellow"], FM["saffron"], "ArchYel", v_yel))
    parts.extend(_batch_flowers_mesh(c, FM["coral"], FM["yellow"], "ArchCor", v_cor))
    created.append(join_asset(root, "Flowering_Bougainvillea_Vine_Arch", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Flowering_Bougainvillea_Vine_Arch", "pack": "19_mountains_floral_bushes_vines.blend", "category": "vines_crops", "keywords": ["flower vine", "arch vine", "lambi bel", "bougainvillea vine", "jasmine", "hanging flowers", "garden arch"]})

    # 15. HANGING GRAPEVINE & TOMATO ARBOR WALL (Angoor & Tamatar ki Bel)
    c = make_col("Hanging_Grapevine_Tomato_Arbor_Wall", root)
    parts = [
        # Rustic sandstone pillar & wooden roof arbor
        box(c, M["pbr_sandstone_blocks"], (0.55, 0.55, 2.5), (-2.1, 0, 1.25), bevel=0.02),
        box(c, M["pbr_sandstone_blocks"], (0.55, 0.55, 2.5), ( 2.1, 0, 1.25), bevel=0.02),
        box(c, M["wood_polish"], (4.9, 0.16, 0.18), (0, -0.35, 2.58)),
        box(c, M["wood_polish"], (4.9, 0.16, 0.18), (0,  0.35, 2.58)),
    ]
    for rx in (-1.7, -1.0, -0.3, 0.4, 1.1, 1.8):
        parts.append(cyl(c, M["wood_polish"], 0.032, 1.5, (rx, 0, 2.68), rot=(math.pi * 0.5, 0, 0), segs=6))
    gt_lvs = []
    # Main woody climbing grape/tomato stems looping up pillars & across beams
    for vi in range(3):
        vy = -0.38 + vi * 0.38
        pts = [(-2.0 + vi * 1.9, -0.35, 0.05), (-1.9 + vi * 1.9, 0.1, 1.3), (-1.85 + vi * 1.9, vy, 2.62)]
        for s in range(9):
            pts.append((-2.0 + s * 0.5, vy + math.sin(s + vi) * 0.2, 2.70 + 0.04 * math.cos(s * 1.5)))
        parts.append(tube_curve(c, M["bark"], pts, rad=0.030, res=3))
        for px, py, pz in pts[3:]:
            gt_lvs.append(((px, py, pz + 0.04), (rng.uniform(-1, 1), rng.uniform(-1, 1), 0.25), 0.30, 0.28))
            gt_lvs.append(((px + 0.16, py - 0.12, pz), (0, -0.7, 0.2), 0.24, 0.22))
    parts.append(_batch_broad_leaves_mesh(c, M["leaf_rich"], "GrapeTomatoLeaves", gt_lvs))
    # Hanging clusters of Purple Grapes & Green Grapes (`Angoor`) + Red Vine Tomatoes (`Tamatar`)!
    for bi in range(12):
        bx = -1.85 + bi * 0.34
        by = rng.uniform(-0.36, 0.36)
        if bi % 3 == 2:
            # Red Vine Tomatoes hanging in a 4-fruit cluster
            parts.append(cyl(c, FM["vine_stem"], 0.010, 0.28, (bx, by, 2.50), segs=5))
            for ti in range(4):
                parts.append(sphere(c, FM["tomato"], 0.088, (bx + (ti % 2 - 0.5) * 0.10, by + rng.uniform(-0.05, 0.05), 2.42 - ti * 0.07), scale=(1.05, 1.05, 0.85), segs=12))
        else:
            mat_gr = FM["grape_p"] if bi % 2 == 0 else FM["grape_g"]
            parts.extend(_sculpt_grape_bunch(c, mat_gr, FM["vine_stem"], (bx, by, 2.54), scale=rng.uniform(1.15, 1.45), seed=bi + 15))
    created.append(join_asset(root, "Hanging_Grapevine_Tomato_Arbor_Wall", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Hanging_Grapevine_Tomato_Arbor_Wall", "pack": "19_mountains_floral_bushes_vines.blend", "category": "vines_crops", "keywords": ["grapevine", "angoor", "grapes", "tomato", "tamatar", "fruit vine", "lambi bel", "arbor"]})

    render_pack_preview_grid("19_mountains_bushes_vines", created, os.path.join(PREV_DIR, "preview_19_mountains_bushes_vines.jpg"), cols_n=5, max_items=15)
    save_catalog_entries("19_mountains_floral_bushes_vines", entries)
    out_b = os.path.join(PACKS_DIR, "19_mountains_floral_bushes_vines.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 19 SAVED: {out_b} ({len(created)} mountains, floral bushes & vines)")


if __name__ == "__main__":
    build_pack()
