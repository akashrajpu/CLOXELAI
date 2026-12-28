"""
Pack 26: Realistic Tortoise (Kachua), Human/Animal/Bird/Fish/Plant Internal Anatomy & Science Testing Lab (Blender 4.4.3)
========================================================================================================================
Covers biological, anatomical & laboratory assets with translucent X-ray shells & glowing internal structures:

 1. Tortoise_Kachua_Photoreal_Scutes     (Voronoi scuted carapace, wrinkled scaly limbs, armored beak skull & moss rock)
 2. Tortoise_Kachua_Anatomy_Cutaway      (Half-cutaway tortoise shell showing fused spine/ribs, lungs, heart & gut)
 3. Human_Full_Body_Internal_Anatomy     (Full MakeHuman translucent X-ray body: skull, brain, spine, ribs, heart, lungs, gut)
 4. Human_Heart_Lungs_Brain_Macro_Organs (Close-up museum organs: folded cerebrum brain, cutaway 4-chamber heart & bronchi)
 5. Animal_Quadruped_Internal_Anatomy    (Half-cutaway mammal revealing skeleton, ribcage, heart, lungs & digestive tract)
 6. Bird_Eagle_Flight_Anatomy_Cutaway    (Soaring bird cutaway: hollow wing bones, keel sternum, lungs, blue air sacs & heart)
 7. Fish_Marine_Gills_SwimBladder_Cut    (Scaled fish flank cutaway: crimson gill arches, spine, silvery swim bladder & heart)
 8. Tree_Trunk_Roots_Vascular_Anatomy    (Cutaway tree bark, phloem, cambium, growth rings, taproots & xylem water flow)
 9. Plant_Leaf_Chloroplast_Cell_Cutaway  (3D cellular cross-section: palisade chloroplasts, xylem/phloem veins & stomata pores)
10. Flower_Reproduction_Anatomy_Cutaway  (Halved flower showing ovary, ovules, style, stigma, anthers & filaments)
11. Chemistry_Testing_Tubes_Microscope   (12-tube glowing reagent rack, binocular microscope, Bunsen distillation & flasks)
12. Complete_BioChem_Science_Lab_Room    (Full walk-through research lab: fume hood, epoxy benches, centrifuge, tubes & DNA display)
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
    box, cyl, cone, sphere, torus, tube_curve, loft_tube_mesh, build_walkthrough_room,
    sculpt_posed_human_from_vault, make_noise_mat, set_inp,
    render_pack_preview_grid, save_catalog_entries
)
from pack_17_natural_worlds_palaces import _undulating_terrain_mesh, _branching_forest_tree
from shoorveer_rigs import _build_equine_mesh_parts


# ==============================================================================
# ANATOMICAL & LABORATORY PBR SHADERS (EEVEE-CRISP TRANSLUCENT SHELLS & ORGANS)
# ==============================================================================
def _make_xray_skin_mat(name="V26_XRayBody", tint=(0.45, 0.78, 1.0), fac_min=0.12, fac_max=0.58):
    """Crisp translucent anatomical body shell so internal skeleton & organs stay 100% visible inside."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    mix = ns.new("ShaderNodeMixShader")
    tr = ns.new("ShaderNodeBsdfTransparent")
    em = ns.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*tint, 1.0)
    em.inputs["Strength"].default_value = 1.45
    lw = ns.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    rmp = ns.new("ShaderNodeMapRange")
    rmp.inputs["To Min"].default_value = fac_min
    rmp.inputs["To Max"].default_value = fac_max
    ls.new(lw.outputs["Facing"], rmp.inputs["Value"])
    ls.new(rmp.outputs["Result"], mix.inputs["Fac"])
    ls.new(tr.outputs["BSDF"], mix.inputs[1])
    ls.new(em.outputs["Emission"], mix.inputs[2])
    ls.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def _make_lab_glass_mat(name="V26_LabGlass"):
    """Crystal clear laboratory borosilicate glass for test tubes, flasks & fume hood sash."""
    return _make_xray_skin_mat(name, tint=(0.78, 0.94, 1.0), fac_min=0.10, fac_max=0.68)


def _make_turtle_scute_mat(name="V26_TurtleShell"):
    """Realistic Voronoi hexagonal tortoiseshell keratin scute pattern with concentric growth bump."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled"); ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Roughness", 0.38); set_inp(bs, ["Coat Weight", "Clearcoat"], 0.45)
    tc = ns.new("ShaderNodeTexCoord")
    vor = ns.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 4.8
    ls.new(tc.outputs["Object"], vor.inputs["Vector"])
    rmp = ns.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.05; rmp.color_ramp.elements[0].color = (0.04, 0.03, 0.02, 1.0)
    rmp.color_ramp.elements[1].position = 0.42; rmp.color_ramp.elements[1].color = (0.56, 0.36, 0.12, 1.0)
    el = rmp.color_ramp.elements.new(0.18); el.color = (0.24, 0.16, 0.06, 1.0)
    ls.new(vor.outputs["Distance"], rmp.inputs["Fac"])
    ls.new(rmp.outputs["Color"], bs.inputs["Base Color"])
    bmp = ns.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.65; bmp.inputs["Distance"].default_value = 0.02
    ls.new(vor.outputs["Distance"], bmp.inputs["Height"]); ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def _get_pack26_mats():
    return {
        "xray_human":   _make_xray_skin_mat("V26_XRayHuman",  (0.32, 0.72, 1.00), 0.10, 0.50),
        "xray_animal":  _make_xray_skin_mat("V26_XRayAnimal", (0.72, 0.52, 0.34), 0.16, 0.62),
        "lab_glass":    _make_lab_glass_mat("V26_LabGlass"),
        "turtle_shell": _make_turtle_scute_mat("V26_TurtleShell"),
        "turtle_skin":  make_noise_mat("V26_TurtleSkin",  (0.14, 0.22, 0.10), (0.26, 0.34, 0.16), rough=0.72, scale=28.0, bump=0.45),
        "bone":         make_noise_mat("V26_Bone",        (0.84, 0.80, 0.70), (0.94, 0.91, 0.82), rough=0.48, scale=16.0, bump=0.14, sss=0.18),
        "brain_mat":    make_noise_mat("V26_BrainMatter", (0.78, 0.44, 0.48), (0.94, 0.66, 0.68), rough=0.28, scale=22.0, bump=0.68, sss=0.45, wave=True, stripe_axis="X"),
        "heart_mat":    make_noise_mat("V26_HeartMuscle", (0.48, 0.03, 0.04), (0.76, 0.08, 0.07), rough=0.24, scale=14.0, bump=0.25, sss=0.35, coat=0.65),
        "lung_mat":     make_noise_mat("V26_LungTissue",  (0.82, 0.38, 0.44), (0.96, 0.58, 0.62), rough=0.42, scale=24.0, bump=0.22, sss=0.45),
        "liver_mat":    make_noise_mat("V26_Liver",       (0.28, 0.05, 0.04), (0.44, 0.10, 0.06), rough=0.22, scale=12.0, coat=0.60, sss=0.25),
        "gut_mat":      make_noise_mat("V26_Intestine",   (0.76, 0.46, 0.38), (0.90, 0.62, 0.52), rough=0.30, scale=16.0, bump=0.20, coat=0.50, sss=0.35),
        "artery_red":   make_noise_mat("V26_ArteryRed",   (0.85, 0.04, 0.04), rough=0.28, em=(0.65, 0.02, 0.02), em_str=0.8),
        "vein_blue":    make_noise_mat("V26_VeinBlue",    (0.06, 0.24, 0.85), rough=0.28, em=(0.04, 0.16, 0.65), em_str=0.6),
        "air_sac":      make_noise_mat("V26_BirdAirSac",  (0.32, 0.78, 0.96), rough=0.18, alpha=0.68, em=(0.25, 0.68, 0.92), em_str=0.6),
        "chloroplast":  make_noise_mat("V26_Chloroplast", (0.04, 0.48, 0.08), (0.14, 0.78, 0.18), rough=0.32, scale=18.0, sss=0.38, em=(0.06, 0.35, 0.06), em_str=0.5),
        "xylem_blue":   make_noise_mat("V26_XylemWater",  (0.08, 0.56, 0.96), rough=0.18, em=(0.08, 0.56, 0.96), em_str=2.2),
        "phloem_amber": make_noise_mat("V26_PhloemSugar", (0.96, 0.58, 0.08), rough=0.22, em=(0.96, 0.58, 0.08), em_str=1.8),
        "plant_cell":   make_noise_mat("V26_PlantCell",   (0.24, 0.62, 0.22), (0.42, 0.78, 0.34), rough=0.45, scale=14.0, sss=0.35),
        "bunsen_flame": make_noise_mat("V26_BunsenFlame", (0.06, 0.48, 1.00), (0.38, 0.88, 1.00), rough=0.1, em=(0.12, 0.65, 1.00), em_str=10.0),
        "chem_cyan":    make_noise_mat("V26_ChemCyan",    (0.06, 0.82, 0.96), rough=0.12, em=(0.06, 0.82, 0.96), em_str=2.6),
        "chem_green":   make_noise_mat("V26_ChemGreen",   (0.10, 0.92, 0.28), rough=0.12, em=(0.10, 0.92, 0.28), em_str=2.6),
        "chem_mag":     make_noise_mat("V26_ChemMag",     (0.95, 0.12, 0.58), rough=0.12, em=(0.95, 0.12, 0.58), em_str=2.4),
        "chem_amber":   make_noise_mat("V26_ChemAmber",   (1.00, 0.58, 0.06), rough=0.12, em=(1.00, 0.58, 0.06), em_str=2.4),
        "epoxy_black":  make_noise_mat("V26_LabEpoxy",    (0.035, 0.038, 0.045), (0.07, 0.075, 0.085), rough=0.22, coat=0.6, scale=12.0),
        "lab_tile":     make_noise_mat("V26_LabTile",     (0.84, 0.86, 0.88), (0.94, 0.95, 0.96), rough=0.35, scale=8.0),
    }


# ==============================================================================
# SHARED ANATOMY & LAB PROP BUILDERS
# ==============================================================================
def _build_tortoise_body(col, M, PM, cutaway=False):
    """Build detailed land Tortoise / Kachua (domed scuted carapace + plastron + 4 clawed limbs + neck/head)."""
    # Domed shell: UV-squashed upper carapace + bottom flat plastron
    shell_up = sphere(col, PM["turtle_shell"], 1.0, (0, 0, 0.45), scale=(0.82, 1.12, 0.62), segs=28)
    # Clip bottom half of carapace cleanly in local coords (center is at 0,0,0; shell_up.location=(0,0,0.45))!
    bm = bmesh.new(); bm.from_mesh(shell_up.data)
    d_low = {f for f in bm.faces if f.calc_center_median().z < -0.01}
    if cutaway:
        # Also remove right-front quadrant (+X, -Y) of carapace to expose internal fused spine, ribs, lungs & heart!
        d_low |= {f for f in bm.faces if (fc := f.calc_center_median()).x > 0.04 and fc.y < 0.45}
    bmesh.ops.delete(bm, geom=list(d_low), context="FACES")
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(shell_up.data); bm.free()

    # Solidify shell rim slightly so cutaway wall has real bone/keratin thickness
    sd = shell_up.modifiers.new("ShellThick", "SOLIDIFY"); sd.thickness = 0.055; sd.offset = -1.0
    bpy.ops.object.select_all(action="DESELECT"); shell_up.select_set(True); bpy.context.view_layer.objects.active = shell_up
    bpy.ops.object.modifier_apply(modifier="ShellThick")

    parts = [
        shell_up,
        cyl(col, M["sandstone_buff"], 0.78, 0.14, (0, 0, 0.40), segs=24),  # Flat Plastron belly shield
        # Wrinkled scaly neck + armored beak head + glossy eyes facing -Y!
        loft_tube_mesh(col, PM["turtle_skin"], "TortoiseNeckHead", [
            {"pos": (0, -0.78, 0.50), "rx": 0.16, "ry": 0.16},
            {"pos": (0, -1.18, 0.66), "rx": 0.14, "ry": 0.14},
            {"pos": (0, -1.42, 0.74), "rx": 0.18, "ry": 0.16},
            {"pos": (0, -1.64, 0.70), "rx": 0.10, "ry": 0.11},
        ], n_seg=14),
        sphere(col, M["eye_gloss"], 0.036, (-0.12, -1.52, 0.78), segs=8),
        sphere(col, M["eye_gloss"], 0.036, ( 0.12, -1.52, 0.78), segs=8),
        cone(col, PM["turtle_skin"], 0.09, 0.015, 0.35, (0, 1.18, 0.38), rot=(-1.2, 0, 0), segs=8),  # Tail
    ]
    # 4 Muscular Elephantine Tortoise Legs + Claws!
    for lx, ly in [(-0.56, -0.62), (0.56, -0.62), (-0.54, 0.58), (0.54, 0.58)]:
        parts.append(cyl(col, PM["turtle_skin"], 0.16, 0.46, (lx, ly, 0.24), rot=(0.18 if ly < 0 else -0.18, 0.12 * (-1 if lx < 0 else 1), 0), segs=12))
        for ci in (-0.06, 0.0, 0.06):
            parts.append(cone(col, M["ivory"], 0.025, 0.004, 0.09, (lx + ci, ly - 0.18, 0.05), rot=(1.35, 0, 0), segs=6))

    if cutaway:
        # Fused dorsal carapace spine vertebrae + curved ribs + pink lungs + crimson heart + coiled gut!
        for vi in range(7):
            vy = -0.55 + vi * 0.18
            vz = 0.94 - 0.32 * (vy ** 2)
            parts.append(box(col, PM["bone"], (0.08, 0.14, 0.08), (0.0, vy, vz)))
            if 1 <= vi <= 5:
                rib_pts = [(0.02, vy, vz), (0.35, vy, vz - 0.08), (0.64, vy, 0.52)]
                parts.append(tube_curve(col, PM["bone"], rib_pts, rad=0.020, res=3))
        parts.append(sphere(col, PM["lung_mat"],  0.24, (0.28, -0.10, 0.72), scale=(0.8, 1.4, 0.65), segs=12))
        parts.append(sphere(col, PM["heart_mat"], 0.13, (0.14, -0.35, 0.56), segs=10))
        parts.append(torus(col, PM["gut_mat"],   0.18, 0.06, (0.24,  0.18, 0.52), segs=12))
    return parts


def _build_human_skeleton_and_organs(col, PM, offset_z=0.0):
    """Build detailed articulated human Skeleton (Skull, Spine, 10-pair Ribcage, Pelvis, Limbs) + Brain, Heart, Lungs, Liver, Stomach & Intestines."""
    oz = offset_z
    parts = [
        # Cranium Skull & Jaw + Sulci Folded Brain inside!
        sphere(col, PM["bone"], 0.105, (0, -0.02, 1.63 + oz), scale=(0.88, 1.05, 1.12), segs=14),
        sphere(col, PM["brain_mat"], 0.082, (0, -0.01, 1.66 + oz), scale=(0.86, 1.02, 0.92), segs=14),
        # Articulated Cervical -> Lumbar Spine (16 vertebrae discs) + Pelvis girdle!
        box(col, PM["bone"], (0.26, 0.14, 0.14), (0, 0.0, 0.95 + oz), bevel=0.03),
    ]
    for vi in range(16):
        vz = 0.98 + vi * 0.036 + oz
        parts.append(cyl(col, PM["bone"], 0.026, 0.028, (0, 0.04, vz), segs=8))
    # 9-Pair Curved Ribcage enclosing Lungs & Heart!
    for ri in range(8):
        rz = 1.18 + ri * 0.034 + oz
        rw = 0.11 + 0.06 * math.sin((ri / 7.0) * math.pi)
        for sx in (-1, 1):
            parts.append(tube_curve(col, PM["bone"], [
                (sx * 0.02, 0.04, rz), (sx * rw, 0.0, rz - 0.015), (sx * rw * 0.55, -0.085, rz - 0.025), (sx * 0.015, -0.09, rz - 0.02)
            ], rad=0.008, res=3))
    parts.append(box(col, PM["bone"], (0.035, 0.022, 0.24), (0, -0.092, 1.30 + oz)))  # Sternum breastbone
    # Limb bones (Humerus + Forearm + Femur + Tibia)
    for sx in (-1, 1):
        parts.append(cyl(col, PM["bone"], 0.018, 0.30, (sx * 0.20, -0.01, 1.30 + oz), rot=(0, sx * 0.18, 0), segs=8))
        parts.append(cyl(col, PM["bone"], 0.015, 0.26, (sx * 0.24, -0.04, 1.04 + oz), rot=(0.25, sx * 0.08, 0), segs=8))
        parts.append(cyl(col, PM["bone"], 0.024, 0.42, (sx * 0.10, 0.0, 0.72 + oz), segs=8))
        parts.append(cyl(col, PM["bone"], 0.018, 0.42, (sx * 0.10, 0.0, 0.30 + oz), segs=8))
    # INTERNAL ORGANS: Trachea + Twin Pink Lungs + Heart + Aorta + Liver + Stomach + Coiled Intestines!
    parts.append(cyl(col, PM["bone"], 0.018, 0.18, (0, -0.02, 1.46 + oz), segs=10))
    for sx in (-1, 1):
        parts.append(sphere(col, PM["lung_mat"], 0.075, (sx * 0.068, -0.02, 1.31 + oz), scale=(0.82, 0.95, 1.45), segs=12))
    parts.append(sphere(col, PM["heart_mat"], 0.048, (0.02, -0.055, 1.28 + oz), scale=(0.9, 0.9, 1.15), segs=12))
    parts.append(tube_curve(col, PM["artery_red"], [(0.01, -0.05, 1.32 + oz), (0.0, -0.02, 1.38 + oz), (0.0, 0.02, 1.05 + oz)], rad=0.012, res=3))
    parts.append(tube_curve(col, PM["vein_blue"],  [(-0.02, -0.04, 1.32 + oz), (-0.02, 0.01, 1.05 + oz)], rad=0.011, res=3))
    parts.append(sphere(col, PM["liver_mat"], 0.068, (-0.048, -0.04, 1.14 + oz), scale=(1.25, 0.85, 0.72), segs=10))
    parts.append(sphere(col, PM["gut_mat"],   0.052, ( 0.048, -0.04, 1.12 + oz), scale=(1.1, 0.85, 0.85), segs=10))
    # Coiled small & large intestines
    for gi in range(4):
        parts.append(torus(col, PM["gut_mat"], 0.058, 0.018, (0, -0.045, 0.98 + gi * 0.028 + oz), rot=(math.pi * 0.45, 0.1 * gi, 0), segs=14))
    return parts


def _build_test_tube_rack(col, M, PM, loc=(0, 0, 0), n_tubes=6, scale=1.0):
    """Build wooden/steel testing-tube rack filled with glowing colorful reagent glass tubes."""
    cx, cy, cz = loc
    chem_mats = [PM["chem_cyan"], PM["chem_green"], PM["chem_mag"], PM["chem_amber"], PM["xylem_blue"], PM["chem_cyan"]]
    w = (n_tubes * 0.12 + 0.12) * scale
    parts = [
        box(col, M["wood_polish"], (w, 0.16 * scale, 0.03 * scale), (cx, cy, cz + 0.015 * scale)),
        box(col, M["wood_polish"], (w, 0.16 * scale, 0.025 * scale), (cx, cy, cz + 0.22 * scale)),
        cyl(col, M["steel"], 0.012 * scale, 0.22 * scale, (cx - w * 0.45, cy, cz + 0.12 * scale), segs=6),
        cyl(col, M["steel"], 0.012 * scale, 0.22 * scale, (cx + w * 0.45, cy, cz + 0.12 * scale), segs=6),
    ]
    for ti in range(n_tubes):
        tx = cx - (n_tubes - 1) * 0.06 * scale + ti * 0.12 * scale
        parts.append(cyl(col, PM["lab_glass"], 0.026 * scale, 0.34 * scale, (tx, cy, cz + 0.20 * scale), segs=12))
        parts.append(torus(col, PM["lab_glass"], 0.028 * scale, 0.005 * scale, (tx, cy, cz + 0.37 * scale), segs=12))
        parts.append(cyl(col, chem_mats[ti % len(chem_mats)], 0.021 * scale, (0.14 + (ti % 3) * 0.05) * scale, (tx, cy, cz + 0.12 * scale), segs=10))
    return parts


def _build_microscope_prop(col, M, PM, loc=(0, 0, 0), scale=1.0):
    """Build detailed compound binocular microscope with rotating nosepiece, stage clips & lamp."""
    cx, cy, cz = loc
    parts = [
        box(col, M["white_paint"], (0.32 * scale, 0.42 * scale, 0.06 * scale), (cx, cy, cz + 0.03 * scale), bevel=0.01),
        box(col, M["white_paint"], (0.10 * scale, 0.12 * scale, 0.46 * scale), (cx, cy + 0.12 * scale, cz + 0.26 * scale), bevel=0.015),
        box(col, PM["epoxy_black"], (0.24 * scale, 0.24 * scale, 0.025 * scale), (cx, cy - 0.02 * scale, cz + 0.24 * scale)),  # Specimen Stage
        box(col, PM["lab_glass"], (0.14 * scale, 0.06 * scale, 0.008 * scale), (cx, cy - 0.02 * scale, cz + 0.26 * scale)),   # Glass Slide
        sphere(col, PM["chem_cyan"], 0.03 * scale, (cx, cy - 0.02 * scale, cz + 0.08 * scale), segs=8),  # Condenser LED
        cyl(col, M["steel"], 0.045 * scale, 0.16 * scale, (cx, cy - 0.02 * scale, cz + 0.44 * scale), segs=12),
    ]
    for ox in (-0.035, 0.035):
        parts.append(cyl(col, PM["epoxy_black"], 0.018 * scale, 0.16 * scale, (cx + ox * scale, cy - 0.12 * scale, cz + 0.56 * scale), rot=(-0.65, 0, 0), segs=10))
    return parts


# ==============================================================================
# BUILD ALL 12 PACK 26 ANATOMY, KACHUA, PLANTS & SCIENCE LAB HERO ASSETS
# ==============================================================================
def build_pack():
    new_pack_scene()
    M = get_mats()
    PM = _get_pack26_mats()
    root = make_col("Pack26_Anatomy_Kachua_ScienceLab")
    entries, created = [], []
    rng = random.Random(2626)

    # 1. PHOTOREAL SCUTED TORTOISE / TURTLE (`KACHUA`)
    c = make_col("Tortoise_Kachua_Photoreal_Scutes", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_river_pebbles"], "KachuaShore", 3.6, 3.6, 16, 16, lambda x, y: 0.06 * math.sin(x))]
    parts.extend(_build_tortoise_body(c, M, PM, cutaway=False))
    created.append(join_asset(root, "Tortoise_Kachua_Photoreal_Scutes", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Tortoise_Kachua_Photoreal_Scutes", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "animals_anatomy", "keywords": ["tortoise", "turtle", "kachua", "shell", "reptile", "animal"]})

    # 2. TORTOISE (`KACHUA`) SHELL & INTERNAL ANATOMY CUTAWAY
    c = make_col("Tortoise_Kachua_Anatomy_Cutaway", root)
    parts = [_undulating_terrain_mesh(c, M["pbr_river_pebbles"], "KachuaCutBase", 3.6, 3.6, 16, 16, lambda x, y: 0.04)]
    parts.extend(_build_tortoise_body(c, M, PM, cutaway=True))
    created.append(join_asset(root, "Tortoise_Kachua_Anatomy_Cutaway", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Tortoise_Kachua_Anatomy_Cutaway", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "animals_anatomy", "keywords": ["tortoise anatomy", "kachua ke andar", "turtle skeleton", "shell cutaway", "anatomy"]})

    # 3. FULL HUMAN INTERNAL ANATOMY (`INSAAN KI SANRACHNA - X-RAY SKIN + FULL SKELETON + ORGANS`)
    c = make_col("Human_Full_Body_Internal_Anatomy", root)
    h_parts, _ = sculpt_posed_human_from_vault(c, "Human_man_casual", override_mat=PM["xray_human"], scale=1.0, loc=(0, 0, 0))
    parts = h_parts + _build_human_skeleton_and_organs(c, PM, offset_z=0.0)
    parts.append(cyl(c, PM["epoxy_black"], 0.65, 0.06, (0, 0, 0.03), segs=24))
    created.append(join_asset(root, "Human_Full_Body_Internal_Anatomy", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Human_Full_Body_Internal_Anatomy", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "human_anatomy", "keywords": ["human anatomy", "insan ki sanrachna", "skeleton", "brain", "heart", "lungs", "organs", "xray body"]})

    # 4. MACRO MUSEUM ORGANS: FOLDED BRAIN, CUTAWAY 4-CHAMBER HEART & BRONCHIAL LUNGS
    c = make_col("Human_Heart_Lungs_Brain_Macro_Organs", root)
    parts = [box(c, PM["epoxy_black"], (3.8, 1.4, 0.08), (0, 0, 0.04), bevel=0.02)]
    # Left (-1.2): Macro Cerebral Cortex Brain w/ Twin Hemispheres, Cerebellum & Spinal Brainstem!
    for hx in (-1.35, -1.05):
        parts.append(sphere(col=c, mat=PM["brain_mat"], r=0.28, loc=(hx, 0, 0.65), scale=(0.68, 1.25, 0.92), segs=18, displace=0.025))
    parts.append(sphere(c, PM["brain_mat"], 0.16, (-1.2, 0.22, 0.42), scale=(1.2, 0.75, 0.7), segs=12))
    parts.append(cyl(c, PM["bone"], 0.065, 0.35, (-1.2, 0.14, 0.24), rot=(0.25, 0, 0), segs=10))
    # Center (0.0): Macro Cutaway Heart showing Left/Right Ventricle Cavities + Aortic Arch + Arteries!
    h_shell = sphere(c, PM["heart_mat"], 0.38, (0, 0, 0.58), scale=(0.88, 0.85, 1.15), segs=22)
    bm_h = bmesh.new(); bm_h.from_mesh(h_shell.data)
    bmesh.ops.delete(bm_h, geom=[f for f in bm_h.faces if (fc := f.calc_center_median()).y < -0.02 and fc.x > -0.05], context="FACES")
    bm_h.to_mesh(h_shell.data); bm_h.free()
    sd_h = h_shell.modifiers.new("HThick", "SOLIDIFY"); sd_h.thickness = 0.055
    bpy.ops.object.select_all(action="DESELECT"); h_shell.select_set(True); bpy.context.view_layer.objects.active = h_shell
    bpy.ops.object.modifier_apply(modifier="HThick")
    parts.extend([
        h_shell,
        tube_curve(c, PM["artery_red"], [(0.0, 0, 0.88), (-0.08, -0.04, 1.12), (0.14, 0.08, 1.10), (0.14, 0.12, 0.45)], rad=0.065, res=4),
        tube_curve(c, PM["vein_blue"],  [(-0.18, -0.02, 0.75), (-0.18, 0.02, 1.15)], rad=0.052, res=3),
    ])
    # Right (+1.2): Macro Trachea & Cutaway Bronchial Tree inside Pink Lung!
    parts.append(cyl(c, PM["bone"], 0.065, 0.55, (1.2, 0, 0.95), segs=12))
    for rx in (0.98, 1.42):
        parts.append(sphere(c, PM["lung_mat"], 0.24, (rx, 0.05, 0.52), scale=(0.82, 0.88, 1.38), segs=16))
        parts.append(tube_curve(c, PM["bone"], [(1.2, 0, 0.72), (rx, -0.04, 0.55), (rx + (0.12 if rx > 1.2 else -0.12), -0.06, 0.36)], rad=0.028, res=3))
    created.append(join_asset(root, "Human_Heart_Lungs_Brain_Macro_Organs", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Human_Heart_Lungs_Brain_Macro_Organs", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "human_anatomy", "keywords": ["heart", "brain", "lungs", "dil", "dimag", "fefde", "human organs", "anatomy cutaway"]})

    # 5. QUADRUPED ANIMAL INTERNAL ANATOMY (`PASU KE ANDAR KI SANRACHNA` - REAL ANATOMICAL HORSE/MAMMAL SILHOUETTE!)
    c = make_col("Animal_Quadruped_Internal_Anatomy", root)
    q_shell = _build_equine_mesh_parts(c, M)
    q_shell.data.materials.clear()
    q_shell.data.materials.append(PM["xray_animal"])
    q_shell.rotation_euler = (0, 0, math.pi * 0.5)  # Side view facing front (-Y)
    bpy.ops.object.select_all(action="DESELECT"); q_shell.select_set(True); bpy.context.view_layer.objects.active = q_shell
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
    parts = [
        q_shell,
        box(c, PM["epoxy_black"], (3.4, 1.8, 0.06), (0, 0, 0.03)),
        sphere(c, PM["bone"], 0.16, (-1.15, 0.0, 1.62), scale=(1.45, 0.72, 0.78), segs=12),   # Elongated Mammal Skull
        sphere(c, PM["brain_mat"], 0.09, (-1.05, 0.0, 1.68), scale=(1.2, 0.75, 0.75), segs=10),
        sphere(c, PM["heart_mat"], 0.14, (-0.42, 0.0, 1.05), segs=12),
        sphere(c, PM["lung_mat"],  0.22, (-0.22, 0.0, 1.18), scale=(1.3, 0.95, 0.85), segs=12),
        sphere(c, PM["liver_mat"], 0.17, ( 0.18, 0.0, 1.04), scale=(1.1, 0.95, 0.85), segs=10),
        torus(c, PM["gut_mat"],   0.19, 0.068, (0.48, 0.0, 1.08), rot=(0, math.pi * 0.5, 0), segs=14),
    ]
    # Neck + Dorsal Spine Vertebrae & Ribcage following anatomical arch!
    for vi in range(15):
        vx = -0.85 + vi * 0.125
        vz = 1.48 - 0.15 * math.sin((vi / 14.0) * math.pi)
        parts.append(cyl(c, PM["bone"], 0.04, 0.06, (vx, 0, vz), rot=(0, math.pi * 0.5, 0), segs=8))
        if 3 <= vi <= 10:
            for sy in (-1, 1):
                parts.append(tube_curve(c, PM["bone"], [(vx, 0, vz), (vx, sy * 0.28, vz - 0.25), (vx, sy * 0.08, vz - 0.48)], rad=0.015, res=3))
    created.append(join_asset(root, "Animal_Quadruped_Internal_Anatomy", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Animal_Quadruped_Internal_Anatomy", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "animals_anatomy", "keywords": ["animal anatomy", "pashu sanrachna", "horse cow skeleton", "veterinary", "organs", "mammal cutaway"]})

    # 6. BIRD (`PAKSHI` / EAGLE) HOLLOW-BONE & AIR-SAC FLIGHT ANATOMY
    c = make_col("Bird_Eagle_Flight_Anatomy_Cutaway", root)
    b_body = loft_tube_mesh(c, PM["xray_animal"], "BirdXRayBody", [
        {"pos": (0, -0.95, 1.15), "rx": 0.05, "ry": 0.05}, {"pos": (0, -0.70, 1.18), "rx": 0.14, "ry": 0.14},
        {"pos": (0, -0.15, 0.96), "rx": 0.28, "ry": 0.30}, {"pos": (0,  0.48, 0.86), "rx": 0.22, "ry": 0.22},
        {"pos": (0,  0.88, 0.82), "rx": 0.08, "ry": 0.06},
    ], n_seg=16)
    # Tapered Swept Feathered Wings & Fan Tail via bmesh (zero flat boxy planks!)
    bm_bw = bmesh.new()
    for sx in (-1, 1):
        wpts = [Vector((sx * 0.18, -0.24, 1.02)), Vector((sx * 1.45, -0.05, 1.32)), Vector((sx * 1.25, 0.38, 1.22)), Vector((sx * 0.18, 0.32, 0.96))]
        f = bm_bw.faces.new([bm_bw.verts.new(p) for p in (wpts if sx > 0 else list(reversed(wpts)))])
    tpts = [Vector((-0.08, 0.82, 0.82)), Vector((-0.42, 1.45, 0.78)), Vector((0.42, 1.45, 0.78)), Vector((0.08, 0.82, 0.82))]
    bm_bw.faces.new([bm_bw.verts.new(p) for p in tpts])
    bmesh.ops.solidify(bm_bw, geom=list(bm_bw.faces), thickness=0.04)
    bmesh.ops.recalc_face_normals(bm_bw, faces=list(bm_bw.faces))
    bwme = bpy.data.meshes.new("BirdWings_Mesh"); bm_bw.to_mesh(bwme); bm_bw.free()
    bw_ob = bpy.data.objects.new("BirdWings", bwme); bw_ob.data.materials.append(PM["xray_animal"]); link(bw_ob, c)
    parts = [
        b_body, bw_ob,
        cyl(c, M["bark"], 0.08, 1.4, (0, 0, 0.15), rot=(0, math.pi * 0.5, 0), segs=10),
        sphere(c, PM["bone"], 0.11, (0, -0.72, 1.18), scale=(0.8, 1.25, 0.85), segs=10),
        cone(c, M["saffron"], 0.045, 0.005, 0.16, (0, -0.92, 1.14), rot=(-math.pi * 0.45, 0, 0), segs=8),
        box(c, PM["bone"], (0.04, 0.58, 0.24), (0, -0.05, 0.78), rot=(0.22, 0, 0)),
        sphere(c, PM["heart_mat"], 0.11, (0, -0.22, 0.92), segs=10),
        sphere(c, PM["lung_mat"],  0.14, (0,  0.02, 1.06), scale=(1.2, 1.1, 0.75), segs=10),
        sphere(c, PM["air_sac"],   0.14, (-0.12, 0.24, 0.92), scale=(0.9, 1.3, 0.8), segs=10),
        sphere(c, PM["air_sac"],   0.14, ( 0.12, 0.24, 0.92), scale=(0.9, 1.3, 0.8), segs=10),
    ]
    for sx in (-1, 1):
        parts.append(cyl(c, PM["bone"], 0.022, 1.15, (sx * 0.72, -0.06, 1.16), rot=(0, math.pi * 0.5 - sx * 0.22, 0), segs=8))
        parts.append(cyl(c, PM["bone"], 0.018, 0.55, (sx * 0.16, 0.15, 0.44), segs=8))
    created.append(join_asset(root, "Bird_Eagle_Flight_Anatomy_Cutaway", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Bird_Eagle_Flight_Anatomy_Cutaway", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "animals_anatomy", "keywords": ["bird anatomy", "pakshi sanrachna", "eagle skeleton", "air sacs", "hollow bones", "keel"]})

    # 7. FISH INTERNAL ANATOMY (`GILLS, SPINE, SWIM BLADDER & HEART` WITH CURVED FINS!)
    c = make_col("Fish_Marine_Gills_SwimBladder_Cut", root)
    f_body = loft_tube_mesh(c, PM["xray_human"], "FishXRayBody", [
        {"pos": (0, -1.45, 0.95), "rx": 0.04, "ry": 0.05}, {"pos": (0, -1.10, 0.98), "rx": 0.18, "ry": 0.28},
        {"pos": (0, -0.35, 1.00), "rx": 0.26, "ry": 0.48}, {"pos": (0,  0.55, 0.98), "rx": 0.18, "ry": 0.34},
        {"pos": (0,  1.25, 0.96), "rx": 0.06, "ry": 0.12},
    ], n_seg=18)
    # Sculpted Crescent Caudal Tail Fin & Swept Dorsal Fin (zero square planks!)
    bm_ff = bmesh.new()
    bm_ff.faces.new([bm_ff.verts.new(p) for p in [(0, 1.22, 0.96), (0, 1.85, 1.48), (0, 1.56, 0.96), (0, 1.85, 0.44)]])
    bm_ff.faces.new([bm_ff.verts.new(p) for p in [(0, -0.25, 1.42), (0, 0.25, 1.82), (0, 0.55, 1.32)]])
    bm_ff.faces.new([bm_ff.verts.new(p) for p in [(0.22, -0.70, 0.80), (0.55, -0.25, 0.65), (0.20, -0.45, 0.72)]])
    bmesh.ops.solidify(bm_ff, geom=list(bm_ff.faces), thickness=0.03)
    bmesh.ops.recalc_face_normals(bm_ff, faces=list(bm_ff.faces))
    ffme = bpy.data.meshes.new("FishFins_Mesh"); bm_ff.to_mesh(ffme); bm_ff.free()
    ff_ob = bpy.data.objects.new("FishFins", ffme); ff_ob.data.materials.append(PM["xray_human"]); link(ff_ob, c)
    parts = [
        f_body, ff_ob,
        sphere(c, PM["heart_mat"], 0.11, (0, -0.92, 0.92), scale=(0.75, 1.2, 1.45), segs=10),
        sphere(c, PM["heart_mat"], 0.08, (0, -0.72, 0.72), segs=10),
        sphere(c, PM["air_sac"],   0.19, (0,  0.05, 1.02), scale=(0.65, 1.85, 0.65), segs=14),
        sphere(c, PM["gut_mat"],   0.16, (0, -0.18, 0.74), scale=(0.8, 1.6, 0.7), segs=12),
    ]
    for vi in range(14):
        vy = -0.95 + vi * 0.16
        parts.append(cyl(c, PM["bone"], 0.025, 0.08, (0, vy, 1.15), rot=(math.pi * 0.5, 0, 0), segs=6))
        parts.append(cyl(c, PM["bone"], 0.008, 0.32, (0, vy, 1.00), rot=(0.25, 0, 0), segs=5))
    created.append(join_asset(root, "Fish_Marine_Gills_SwimBladder_Cut", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Fish_Marine_Gills_SwimBladder_Cut", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "animals_anatomy", "keywords": ["fish anatomy", "machli", "gills", "swim bladder", "skeleton", "marine biology"]})

    # 8. TREE TRUNK, GROWTH RINGS, XYLEM/PHLOEM & ROOT SYSTEM ANATOMY (`PED KI SANRACHNA - TRUE 90-DEG CUTAWAY!`)
    c = make_col("Tree_Trunk_Roots_Vascular_Anatomy", root)
    def _cut_front_quad(ob_t):
        bm_q = bmesh.new(); bm_q.from_mesh(ob_t.data)
        d_f = [f for f in bm_q.faces if (fc := f.calc_center_median()).x > 0.0 and fc.y < 0.0]
        bmesh.ops.delete(bm_q, geom=d_f, context="FACES")
        bm_q.to_mesh(ob_t.data); bm_q.free()
    # Cutaway Soil Block exposing Root Network & Concentric Cutaway Trunk Rings (Bark -> Phloem -> Xylem -> Sapwood -> Heartwood)!
    soil_blk = box(c, M["soil"], (3.4, 3.2, 1.1), (0, 0, 0.55), bevel=0.03)
    _cut_front_quad(soil_blk)
    # Build 270-degree cutaway bark, phloem & xylem concentric rings so ALL layers show side-by-side!
    def _arc_cylinder(r_val, h_val, z_c, mat_c, segs=24, cut_angle=True):
        ob_c = cyl(c, mat_c, r_val, h_val, (0, 0, z_c), segs=segs)
        if cut_angle:
            _cut_front_quad(ob_c)
        return ob_c
    parts = [
        soil_blk,
        _arc_cylinder(0.68, 2.2, 2.15, M["bark"], cut_angle=True),
        _arc_cylinder(0.58, 2.42, 2.26, PM["phloem_amber"], cut_angle=True),
        _arc_cylinder(0.46, 2.64, 2.37, PM["xylem_blue"], cut_angle=True),
        _arc_cylinder(0.32, 2.86, 2.48, M["sandstone_buff"], cut_angle=False),
        _arc_cylinder(0.16, 2.94, 2.52, M["wood_polish"], cut_angle=False),
    ]
    # Organic Broadleaf Branching Crown atop trunk + Blue Xylem Roots inside cut-open soil cross-section!
    parts.extend(_branching_forest_tree(c, M, (0, 0, 2.8), height=2.9, pine=False, seed=888))
    for ri in range(7):
        ang = ri * 2.0 * math.pi / 7
        pts_r = [(math.cos(ang) * 0.16, math.sin(ang) * 0.16, 1.05),
                 (math.cos(ang) * 0.85, math.sin(ang) * 0.85, 0.65),
                 (math.cos(ang) * 1.45, math.sin(ang) * 1.45, 0.18)]
        parts.append(tube_curve(c, PM["xylem_blue"], pts_r, rad=0.055, res=3))
    created.append(join_asset(root, "Tree_Trunk_Roots_Vascular_Anatomy", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Tree_Trunk_Roots_Vascular_Anatomy", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "plant_anatomy", "keywords": ["tree anatomy", "ped ki sanrachna", "xylem", "phloem", "growth rings", "bark", "roots", "botany"]})

    # 9. PLANT LEAF CELLULAR PHOTOSYNTHESIS CUTAWAY (`CHLOROPLASTS, XYLEM/PHLOEM & STOMATA`)
    c = make_col("Plant_Leaf_Chloroplast_Cell_Cutaway", root)
    parts = [
        # Waxy Upper Cuticle & Epidermis + Lower Epidermis with Stomata Pores!
        box(c, M["leaf_rich"], (4.2, 3.2, 0.14), (0, 0, 2.25), bevel=0.02),
        box(c, M["leaf_rich"], (4.2, 3.2, 0.14), (0, 0, 0.35), bevel=0.02),
    ]
    # Tightly packed column row of Palisade Mesophyll Cells containing emerald green Chloroplasts!
    for ci in range(7):
        for cy_i in (-0.95, 0.0, 0.95):
            cx_c = -1.65 + ci * 0.55
            parts.append(cyl(c, PM["plant_cell"], 0.22, 0.78, (cx_c, cy_i, 1.72), segs=10))
            parts.append(sphere(c, PM["chloroplast"], 0.10, (cx_c, cy_i - 0.18, 1.72), segs=8))
    # Central Leaf Vascular Bundle Vein (Glowing Blue Xylem Water Pipes + Amber Phloem Sugar Pipes)!
    parts.append(torus(c, PM["plant_cell"], 0.45, 0.06, (0, 0, 0.98), rot=(math.pi * 0.5, 0, 0), segs=16))
    for vx, vz, vmat in [(-0.14, 1.10, PM["xylem_blue"]), (0.14, 1.10, PM["xylem_blue"]), (0.0, 0.84, PM["phloem_amber"])]:
        parts.append(cyl(c, vmat, 0.11, 3.4, (vx, 0, vz), rot=(math.pi * 0.5, 0, 0), segs=12))
    # Stomata Guard Cell Lip Pairs underneath
    for sx in (-1.1, 1.1):
        parts.append(torus(c, PM["chloroplast"], 0.24, 0.07, (sx, -0.4, 0.26), segs=14))
    created.append(join_asset(root, "Plant_Leaf_Chloroplast_Cell_Cutaway", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Plant_Leaf_Chloroplast_Cell_Cutaway", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "plant_anatomy", "keywords": ["leaf anatomy", "photosynthesis", "chloroplast", "stomata", "plant cell", "paudhe ki sanrachna"]})

    # 10. FLOWER REPRODUCTIVE ANATOMY CROSS-SECTION (OVARY, OVULES, PISTIL & STAMENS)
    c = make_col("Flower_Reproduction_Anatomy_Cutaway", root)
    parts = [
        cyl(c, M["grass"], 0.14, 1.25, (0, 0, 0.625), segs=12),
        # Cutaway Green Ovary Bulb revealing White Ovules inside!
        sphere(c, M["leaf_rich"], 0.44, (0, 0, 1.48), scale=(1.0, 1.0, 1.2), segs=18),
    ]
    bm_ov = bmesh.new(); bm_ov.from_mesh(parts[-1].data)
    bmesh.ops.delete(bm_ov, geom=[f for f in bm_ov.faces if f.calc_center_median().y < -0.02], context="FACES")
    bm_ov.to_mesh(parts[-1].data); bm_ov.free()
    for oy in (1.35, 1.52, 1.66):
        for ox in (-0.12, 0.12):
            parts.append(sphere(c, M["ivory"], 0.075, (ox, -0.05, oy), segs=8))
    # Central Style column + Sticky Stigma + 5 Pollen Anther Stamens + Halved Red/Pink Petals at Back!
    parts.append(cyl(c, M["grass"], 0.08, 1.35, (0, 0, 2.35), segs=10))
    parts.append(sphere(c, M["saffron"], 0.18, (0, 0, 3.05), scale=(1.2, 1.2, 0.65), segs=12))
    for ai in range(5):
        ang = 0.25 + ai * (math.pi - 0.5) / 4.0
        fx, fy = math.cos(ang) * 0.55, math.sin(ang) * 0.55
        parts.append(tube_curve(c, M["ivory"], [(0, 0, 1.75), (fx * 0.6, fy * 0.6, 2.35), (fx, fy, 2.85)], rad=0.022, res=3))
        parts.append(sphere(c, M["marigold"], 0.095, (fx, fy, 2.88), scale=(1.4, 0.8, 0.8), segs=10))
        parts.append(box(c, M["lotus"], (0.72, 0.06, 1.45), (math.cos(ang) * 0.85, math.sin(ang) * 0.85, 2.15), rot=(-0.45, 0, ang - math.pi * 0.5), bevel=0.02))
    created.append(join_asset(root, "Flower_Reproduction_Anatomy_Cutaway", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Flower_Reproduction_Anatomy_Cutaway", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "plant_anatomy", "keywords": ["flower anatomy", "ovary", "ovules", "stamen", "pistil", "botany", "phool ki sanrachna"]})

    # 11. CHEMISTRY TESTING TUBES RACK, MICROSCOPE & DISTILLATION BENCH (`LAB TESTING TUBE`)
    c = make_col("Chemistry_Testing_Tubes_Microscope", root)
    parts = [
        box(c, PM["epoxy_black"], (3.4, 1.5, 0.12), (0, 0, 0.82), bevel=0.02),
        box(c, M["wood_polish"], (3.2, 1.3, 0.76), (0, 0, 0.38)),
    ]
    # Dual Testing Tube Racks (12 Glowing Tubes) + Compound Microscope + Bunsen Distillation Flask Setup!
    parts.extend(_build_test_tube_rack(c, M, PM, loc=(-0.95, 0.0, 0.88), n_tubes=6, scale=1.25))
    parts.extend(_build_test_tube_rack(c, M, PM, loc=( 0.05, 0.25, 0.88), n_tubes=5, scale=1.05))
    parts.extend(_build_microscope_prop(c, M, PM, loc=(-0.05, -0.32, 0.88), scale=1.20))
    # Right: Bunsen Burner + Blue Flame + Heated Round Flask + Coiled Condenser Tube + Receiving Conical Flask + Petri Dishes!
    parts.append(cyl(c, M["steel"], 0.12, 0.04, (0.95, 0.0, 0.90), segs=12))
    parts.append(cyl(c, M["steel"], 0.025, 0.18, (0.95, 0.0, 1.00), segs=8))
    parts.append(cone(c, PM["bunsen_flame"], 0.045, 0.005, 0.14, (0.95, 0.0, 1.16), segs=10))
    parts.append(sphere(c, PM["lab_glass"], 0.18, (0.95, 0.0, 1.38), segs=18))
    parts.append(sphere(c, PM["chem_amber"], 0.15, (0.95, 0.0, 1.34), segs=14))
    parts.append(tube_curve(c, PM["lab_glass"], [(0.95, 0.0, 1.56), (0.95, 0.0, 1.72), (1.35, -0.1, 1.65), (1.38, -0.15, 1.25)], rad=0.022, res=3))
    parts.append(cone(c, PM["lab_glass"], 0.16, 0.04, 0.28, (1.38, -0.15, 1.02), segs=16))
    parts.append(cone(c, PM["chem_cyan"],  0.14, 0.08, 0.12, (1.38, -0.15, 0.95), segs=16))
    for px in (-0.85, -0.58):
        parts.append(cyl(c, PM["lab_glass"], 0.10, 0.03, (px, -0.38, 0.90), segs=14))
    created.append(join_asset(root, "Chemistry_Testing_Tubes_Microscope", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Chemistry_Testing_Tubes_Microscope", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "science_lab", "keywords": ["test tube", "testing tube", "chemistry lab", "microscope", "flask", "beaker", "bunsen burner", "experiment"]})

    # 12. COMPLETE OPEN-VIEW WALK-THROUGH BIOLOGY & CHEMISTRY SCIENCE LAB ROOM
    c = make_col("Complete_BioChem_Science_Lab_Room", root)
    parts = [
        # Floor & Rear/Left Structural Laboratory Walls (Open Cutaway Front & Right Glass Wall so interior is 100% clear!)
        box(c, PM["epoxy_black"], (9.2, 7.2, 0.16), (0, 0, 0.08)),
        box(c, PM["lab_tile"], (9.2, 0.22, 3.6), (0, 3.5, 1.88)),
        box(c, PM["lab_tile"], (0.22, 7.2, 3.6), (-4.5, 0, 1.88)),
        # Large panoramic window wall on +X with steel mullions & lab glass
        box(c, M["steel"], (0.14, 7.2, 0.9), (4.5, 0, 0.45)),
        box(c, PM["lab_glass"], (0.06, 6.8, 2.5), (4.5, 0, 2.25)),
        box(c, M["steel"], (0.14, 7.2, 0.22), (4.5, 0, 3.60)),
    ]
    # Rear Fume Hood Safety Cabinet w/ Glowing Sash + Left & Right Lab Counter Benches w/ Test Tubes, Centrifuge & Microscopes!
    parts.append(box(c, M["white_paint"], (2.8, 1.0, 2.5), (0, 2.85, 1.40), bevel=0.02))
    parts.append(box(c, PM["lab_glass"], (2.4, 0.04, 1.15), (0, 2.32, 1.75)))
    parts.extend(_build_test_tube_rack(c, M, PM, loc=(-0.55, 2.75, 1.02), n_tubes=6, scale=1.1))
    for bx in (-3.2, 3.2):
        parts.append(box(c, PM["epoxy_black"], (1.35, 4.8, 0.90), (bx, -0.2, 0.45), bevel=0.02))
    parts.extend(_build_microscope_prop(c, M, PM, loc=(-3.2, -1.2, 0.92), scale=1.15))
    parts.extend(_build_test_tube_rack(c, M, PM, loc=(-3.2, 0.4, 0.92), n_tubes=6, scale=1.15))
    parts.extend(_build_microscope_prop(c, M, PM, loc=( 3.2, -0.8, 0.92), scale=1.15))
    parts.extend(_build_test_tube_rack(c, M, PM, loc=( 3.2, 0.8, 0.92), n_tubes=6, scale=1.15))
    parts.append(box(c, PM["epoxy_black"], (2.6, 1.5, 0.90), (0, -0.6, 0.45), bevel=0.02))
    parts.extend(_build_test_tube_rack(c, M, PM, loc=(-0.55, -0.6, 0.92), n_tubes=6, scale=1.2))
    parts.append(box(c, PM["chem_cyan"], (0.95, 0.05, 0.62), (0.65, -0.6, 1.28), bevel=0.01))
    created.append(join_asset(root, "Complete_BioChem_Science_Lab_Room", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Complete_BioChem_Science_Lab_Room", "pack": "26_anatomy_kachua_plants_science_lab.blend", "category": "science_lab", "keywords": ["science lab", "laboratory", "testing lab", "biology lab", "chemistry room", "fume hood", "walkthrough", "test tubes"]})

    render_pack_preview_grid("26_anatomy_kachua_lab", created, os.path.join(PREV_DIR, "preview_26_anatomy_kachua_lab.jpg"), cols_n=4, max_items=12)
    save_catalog_entries("26_anatomy_kachua_plants_science_lab", entries)
    out_b = os.path.join(PACKS_DIR, "26_anatomy_kachua_plants_science_lab.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 26 SAVED: {out_b} ({len(created)} anatomy, kachua & science lab assets)")


if __name__ == "__main__":
    build_pack()
