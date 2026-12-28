"""
Pack 25: Realistic 3D Planet Earth ("Prithvi") — 3D Mountains, Natural Oceans, Clouds & Atmosphere (Blender 4.4.3)
=================================================================================================================
Combines 4K Earth Elevation (`world_height_4k.png`) & Coastline/Albedo maps with 3D physical mesh displacement,
deep sapphire-to-turquoise natural oceans, emerald forests, Sahara golden deserts, snowy Himalayas/Poles,
swirling 3D atmospheric cloud layers & Rayleigh blue Fresnel rim glow:

 1. Prithvi_Earth_Realistic_Globe_IndiaCenter (Hero 3D Earth showing India, Himalayas, Asia, Africa & Indian Ocean)
 2. Prithvi_Earth_Americas_Atlantic_Globe     (Hero 3D Earth rotated for Americas, Andes, Rockies & Atlantic/Pacific)
 3. Prithvi_Earth_Cutaway_Core_Layers         (3/4 cutaway Earth revealing glowing Core, Mantle, Crust, Mountains & Sea)
 4. Prithvi_Night_Day_Terminator_Earth        (Twilight Earth: glowing city lights night side + sunlit oceans & peaks)
 5. India_Himalayas_IndianOcean_3D_Relief     (Close-up 3D topographic relief slab of India, Himalayas & Indian Ocean)
 6. Ocean_Abyss_Tectonic_Seabed_CrossSection  (Natural Ocean-to-Mountain cross-section: coral shelf, trench, waves & peaks)
 7. Prithvi_Earth_Moon_Space_Orbit_Set        (3D Earth + Orbiting Cratered Moon + Orbit ring & starlight sun glow)
 8. Continental_Earth_Mountain_Globe_NoClouds (Cloud-free high-relief 3D geographical Earth showing every mountain range)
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
    MAPS_DIR, PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, join_asset, link,
    box, cyl, cone, sphere, torus, tube_curve,
    make_noise_mat, set_inp, render_pack_preview_grid, save_catalog_entries
)
from pack_17_natural_worlds_palaces import _undulating_terrain_mesh, _make_snow_rock_slope_mat, _branching_forest_tree


# ==============================================================================
# 4K REALISTIC PRITHVI SHADERS (BIOME ELEVATION, NATURAL OCEAN, CLOUDS, HALO)
# ==============================================================================
def _make_prithvi_surface_mat(name="V25_PrithviSurface", night_lights=False):
    """Natural 4K Planet Earth shader combining world_height_4k.png + world_albedo_4k.png:
    - Sapphire deep abyssal ocean -> Vibrant turquoise coral coastlines + glossy specular waves
    - Rich emerald tropical forests -> Golden Sahara/Arabian/Thar deserts -> Rocky mountain slopes -> Crisp White Snow Peaks & Poles!
    """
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
    t_alb = ns.new("ShaderNodeTexImage")
    t_alb.image = bpy.data.images.load(os.path.join(MAPS_DIR, "world_albedo_4k.png"), check_existing=True)
    ls.new(tc.outputs["UV"], t_alb.inputs["Vector"])

    t_hgt = ns.new("ShaderNodeTexImage")
    t_hgt.image = bpy.data.images.load(os.path.join(MAPS_DIR, "world_height_4k.png"), check_existing=True)
    try:
        t_hgt.image.colorspace_settings.name = "Non-Color"
    except Exception:
        pass
    ls.new(tc.outputs["UV"], t_hgt.inputs["Vector"])

    # Fine earth surface detail noise for natural biomes, clouds-free micro ridges & ocean ripples
    no_bio = ns.new("ShaderNodeTexNoise")
    no_bio.inputs["Scale"].default_value = 18.0
    no_bio.inputs["Detail"].default_value = 10.0
    ls.new(tc.outputs["Object"], no_bio.inputs["Vector"])

    no_sea = ns.new("ShaderNodeTexNoise")
    no_sea.inputs["Scale"].default_value = 42.0
    no_sea.inputs["Detail"].default_value = 6.0
    ls.new(tc.outputs["Object"], no_sea.inputs["Vector"])

    # Latitude V (0=South Pole, 0.5=Equator, 1=North Pole)
    sep_uv = ns.new("ShaderNodeSeparateXYZ")
    ls.new(tc.outputs["UV"], sep_uv.inputs["Vector"])
    # Distance from equator |V - 0.5| * 2.0 (0 at Equator, 1 at Poles)
    sub_eq = ns.new("ShaderNodeMath"); sub_eq.operation = "SUBTRACT"; sub_eq.inputs[1].default_value = 0.5
    ls.new(sep_uv.outputs["Y"], sub_eq.inputs[0])
    abs_eq = ns.new("ShaderNodeMath"); abs_eq.operation = "ABSOLUTE"
    ls.new(sub_eq.outputs["Value"], abs_eq.inputs[0])
    lat_n = ns.new("ShaderNodeMath"); lat_n.operation = "MULTIPLY"; lat_n.inputs[1].default_value = 2.0
    ls.new(abs_eq.outputs["Value"], lat_n.inputs[0])

    # Ocean Mask: Blue channel of world_albedo > Green + 0.02 OR Height < 0.04
    sep_alb = ns.new("ShaderNodeSeparateColor") if "ShaderNodeSeparateColor" in dir(bpy.types) else ns.new("ShaderNodeSeparateRGB")
    ls.new(t_alb.outputs["Color"], sep_alb.inputs["Color"] if "Color" in sep_alb.inputs else sep_alb.inputs["Image"])

    # Detect Land mask from Height > 0.045
    land_mask = ns.new("ShaderNodeMath"); land_mask.operation = "GREATER_THAN"; land_mask.inputs[1].default_value = 0.035
    ls.new(t_hgt.outputs["Color"], land_mask.inputs[0])

    # Natural Ocean Gradient (shallow coastal glow from albedo shoreline blue -> deep abyssal sapphire!)
    b_ch = sep_alb.outputs["Blue"] if "Blue" in sep_alb.outputs else sep_alb.outputs["B"]
    sea_rmp = ns.new("ShaderNodeValToRGB")
    sea_rmp.color_ramp.elements[0].position = 0.04
    sea_rmp.color_ramp.elements[0].color = (0.012, 0.075, 0.24, 1.0)  # Deep Sapphire Ocean
    sea_rmp.color_ramp.elements[1].position = 0.26
    sea_rmp.color_ramp.elements[1].color = (0.04, 0.42, 0.58, 1.0)    # Turquoise Tropical Shelf
    ls.new(b_ch, sea_rmp.inputs["Fac"])

    # Natural Land Biome Ramp driven by (Height + Polar Latitude + Subtle Noise):
    # Emerald Rainforest (0.10) -> Olive Savanna (0.28) -> Arid Sandstone/Highland (0.45) -> Granite Mountain Ridge (0.68) -> Crisp White Snow (0.82+)
    mul_lat = ns.new("ShaderNodeMath"); mul_lat.operation = "MULTIPLY"; mul_lat.inputs[1].default_value = 0.42
    ls.new(lat_n.outputs["Value"], mul_lat.inputs[0])
    # Boost polar snow aggressively near poles (lat > 0.72)
    gt_pole = ns.new("ShaderNodeMapRange")
    gt_pole.inputs["From Min"].default_value = 0.68; gt_pole.inputs["From Max"].default_value = 0.88
    gt_pole.inputs["To Min"].default_value = 0.0; gt_pole.inputs["To Max"].default_value = 0.75
    ls.new(lat_n.outputs["Value"], gt_pole.inputs["Value"])

    add_bio1 = ns.new("ShaderNodeMath"); add_bio1.operation = "ADD"
    ls.new(t_hgt.outputs["Color"], add_bio1.inputs[0])
    ls.new(gt_pole.outputs["Result"], add_bio1.inputs[1])

    mul_nb = ns.new("ShaderNodeMath"); mul_nb.operation = "MULTIPLY"; mul_nb.inputs[1].default_value = 0.18
    ls.new(no_bio.outputs["Fac"], mul_nb.inputs[0])
    add_bio2 = ns.new("ShaderNodeMath"); add_bio2.operation = "ADD"
    ls.new(add_bio1.outputs["Value"], add_bio2.inputs[0])
    ls.new(mul_nb.outputs["Value"], add_bio2.inputs[1])

    # Emerald Rainforest & Green Plains (0.10..0.52) -> Mountain Foothills (0.58) -> Granite Peaks (0.68) -> Crisp Snow (0.78+)!
    land_rmp = ns.new("ShaderNodeValToRGB")
    e0 = land_rmp.color_ramp.elements[0]
    e0.position = 0.08; e0.color = (0.025, 0.17, 0.035, 1.0)    # Deep Emerald Jungle Forest
    e1 = land_rmp.color_ramp.elements[1]
    e1.position = 0.79; e1.color = (0.95, 0.97, 1.00, 1.0)      # Snow-Capped Himalayas / Poles!
    for pos, col_v in [
        (0.38, (0.065, 0.27, 0.055, 1.0)),  # Lush Green Continents & Plains
        (0.52, (0.20, 0.31, 0.09, 1.0)),    # Savanna Grasslands & Highlands
        (0.60, (0.36, 0.28, 0.19, 1.0)),    # Brown Mountain Foothills
        (0.69, (0.42, 0.39, 0.36, 1.0)),    # High Alpine Granite Ridge
    ]:
        el = land_rmp.color_ramp.elements.new(pos)
        el.color = col_v
    ls.new(add_bio2.outputs["Value"], land_rmp.inputs["Fac"])

    # Subtropical Arid Desert Belt (lat 0.15..0.42) blended gently with noise so Sahara/Arabia glow golden sand while rainforests stay emerald!
    des_band = ns.new("ShaderNodeMapRange")
    des_band.inputs["From Min"].default_value = 0.16; des_band.inputs["From Max"].default_value = 0.36
    des_band.inputs["To Min"].default_value = 0.0; des_band.inputs["To Max"].default_value = 0.85
    ls.new(lat_n.outputs["Value"], des_band.inputs["Value"])
    hi_cut = ns.new("ShaderNodeMapRange")
    hi_cut.inputs["From Min"].default_value = 0.42; hi_cut.inputs["From Max"].default_value = 0.62
    hi_cut.inputs["To Min"].default_value = 0.85; hi_cut.inputs["To Max"].default_value = 0.0
    ls.new(lat_n.outputs["Value"], hi_cut.inputs["Value"])
    mul_belt = ns.new("ShaderNodeMath"); mul_belt.operation = "MULTIPLY"
    ls.new(des_band.outputs["Result"], mul_belt.inputs[0])
    ls.new(hi_cut.outputs["Result"], mul_belt.inputs[1])
    mul_des_n = ns.new("ShaderNodeMath"); mul_des_n.operation = "MULTIPLY"
    ls.new(mul_belt.outputs["Value"], mul_des_n.inputs[0])
    ls.new(no_bio.outputs["Fac"], mul_des_n.inputs[1])

    mix_des = ns.new("ShaderNodeMix"); mix_des.data_type = "RGBA"
    ls.new(mul_des_n.outputs["Value"], mix_des.inputs["Factor"])
    ls.new(land_rmp.outputs["Color"], mix_des.inputs[6])
    mix_des.inputs[7].default_value = (0.72, 0.56, 0.28, 1.0)  # Golden Sahara/Thar Desert Sand

    # Mix Ocean Color vs Rich Biome Land Color cleanly using Land Mask!
    mix_col = ns.new("ShaderNodeMix"); mix_col.data_type = "RGBA"
    ls.new(land_mask.outputs["Value"], mix_col.inputs["Factor"])
    ls.new(sea_rmp.outputs["Color"], mix_col.inputs[6])
    ls.new(mix_des.outputs[2], mix_col.inputs[7])
    ls.new(mix_col.outputs[2], bs.inputs["Base Color"])

    # Roughness: Mirror-like Glossy Ocean (0.10) vs Textured Matte Continents & Mountains (0.78)
    rmp_r = ns.new("ShaderNodeMapRange")
    rmp_r.inputs["To Min"].default_value = 0.10
    rmp_r.inputs["To Max"].default_value = 0.82
    ls.new(land_mask.outputs["Value"], rmp_r.inputs["Value"])
    ls.new(rmp_r.outputs["Result"], bs.inputs["Roughness"])

    # Mountain Ridge Micro-Bump + Ocean Ripples
    mix_bmp = ns.new("ShaderNodeMix"); mix_bmp.data_type = "FLOAT"
    ls.new(land_mask.outputs["Value"], mix_bmp.inputs["Factor"])
    ls.new(no_sea.outputs["Fac"], mix_bmp.inputs[2])
    ls.new(t_hgt.outputs["Color"], mix_bmp.inputs[3])
    bmp = ns.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.72; bmp.inputs["Distance"].default_value = 0.03
    ls.new(mix_bmp.outputs[0], bmp.inputs["Height"])
    ls.new(bmp.outputs["Normal"], bs.inputs["Normal"])

    if night_lights and "Emission Color" in bs.inputs:
        # Warm golden city clusters along coastal plains on dark side
        vor = ns.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 46.0
        ls.new(tc.outputs["Object"], vor.inputs["Vector"])
        lt_city = ns.new("ShaderNodeMath"); lt_city.operation = "LESS_THAN"; lt_city.inputs[1].default_value = 0.18
        ls.new(vor.outputs["Distance"], lt_city.inputs[0])
        mul_l = ns.new("ShaderNodeMath"); mul_l.operation = "MULTIPLY"
        ls.new(lt_city.outputs["Value"], mul_l.inputs[0])
        ls.new(land_mask.outputs["Value"], mul_l.inputs[1])
        mul_e = ns.new("ShaderNodeMath"); mul_e.operation = "MULTIPLY"; mul_e.inputs[1].default_value = 2.4
        ls.new(mul_l.outputs["Value"], mul_e.inputs[0])
        bs.inputs["Emission Color"].default_value = (1.0, 0.72, 0.24, 1.0)
        ls.new(mul_e.outputs["Value"], bs.inputs["Emission Strength"])

    return m


def _make_cloud_layer_mat(name="V25_EarthClouds"):
    """Swirling semi-transparent natural cumulus & cyclone cloud bands hovering above Earth."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ns, ls = m.node_tree.nodes, m.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    mix = ns.new("ShaderNodeMixShader")
    tr = ns.new("ShaderNodeBsdfTransparent")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (0.98, 0.99, 1.0, 1.0)
    set_inp(bs, "Roughness", 0.85)
    ls.new(tr.outputs["BSDF"], mix.inputs[1])
    ls.new(bs.outputs["BSDF"], mix.inputs[2])
    ls.new(mix.outputs["Shader"], out.inputs["Surface"])

    tc = ns.new("ShaderNodeTexCoord")
    mp = ns.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.1, 1.1, 2.6)  # East-West trade wind cloud bands!
    ls.new(tc.outputs["Object"], mp.inputs["Vector"])

    no = ns.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 1.25
    no.inputs["Detail"].default_value = 6.0
    no.inputs["Distortion"].default_value = 2.4
    ls.new(mp.outputs["Vector"], no.inputs["Vector"])

    rmp = ns.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.55
    rmp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rmp.color_ramp.elements[1].position = 0.78
    rmp.color_ramp.elements[1].color = (0.88, 0.88, 0.88, 1.0)
    ls.new(no.outputs["Fac"], rmp.inputs["Fac"])
    ls.new(rmp.outputs["Color"], mix.inputs["Fac"])
    return m


def _make_atmosphere_halo_mat(name="V25_RayleighHalo"):
    """Glowing atmospheric Rayleigh scattering blue-cyan rim aura around Earth's horizon."""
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
    em.inputs["Color"].default_value = (0.22, 0.66, 1.00, 1.0)
    em.inputs["Strength"].default_value = 2.2
    ls.new(tr.outputs["BSDF"], mix.inputs[1])
    ls.new(em.outputs["Emission"], mix.inputs[2])
    ls.new(mix.outputs["Shader"], out.inputs["Surface"])

    lw = ns.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    rmp = ns.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].position = 0.45
    rmp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rmp.color_ramp.elements[1].position = 0.88
    rmp.color_ramp.elements[1].color = (0.72, 0.72, 0.72, 1.0)
    ls.new(lw.outputs["Facing"], rmp.inputs["Fac"])
    ls.new(rmp.outputs["Color"], mix.inputs["Fac"])
    return m


# ==============================================================================
# 3D DISPLACED PLANET EARTH & REGIONAL RELIEF BUILDER
# ==============================================================================
def _build_3d_displaced_earth(col, mat_surf, mat_cloud, mat_halo, radius=2.35,
                              loc=(0, 0, 2.55), z_rot=0.0, mountain_height=0.28, include_clouds=True):
    """Build real 3D Planet Earth with UV-displaced Himalayas/Andes/Rockies + Clouds + Atmosphere Halo."""
    # Load 4K elevation texture once
    tex = bpy.data.textures.get("PrithviHeightDispTex") or bpy.data.textures.new("PrithviHeightDispTex", type="IMAGE")
    tex.image = bpy.data.images.load(os.path.join(MAPS_DIR, "world_height_4k.png"), check_existing=True)

    # High-res UV sphere (144x72 = 10,368 vertices) so mountains cast sharp physical 3D relief!
    bpy.ops.mesh.primitive_uv_sphere_add(segments=144, ring_count=72, radius=radius, location=loc)
    earth = bpy.context.active_object
    earth.name = "PrithviEarth3D"
    earth.data.materials.append(mat_surf)
    for p in earth.data.polygons:
        p.use_smooth = True
    link(earth, col)

    # Physically extrude all continents & mountains outward along surface normals using world_height_4k.png!
    md = earth.modifiers.new("EarthMountainDisp", "DISPLACE")
    md.texture = tex
    md.texture_coords = "UV"
    md.mid_level = 0.0
    md.strength = mountain_height
    bpy.ops.object.select_all(action="DESELECT")
    earth.select_set(True)
    bpy.context.view_layer.objects.active = earth
    bpy.ops.object.modifier_apply(modifier=md.name)
    earth.rotation_euler = (math.radians(23.5), 0.0, z_rot)  # Real 23.5 deg axial tilt!
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    parts = [earth]

    if include_clouds and mat_cloud is not None:
        cl = sphere(col, mat_cloud, radius + mountain_height * 0.42 + 0.05, loc, segs=48)
        parts.append(cl)
    if mat_halo is not None:
        hl = sphere(col, mat_halo, radius + mountain_height * 0.45 + 0.16, loc, segs=40)
        parts.append(hl)
    return parts


# ==============================================================================
# BUILD ALL 8 PRITHVI PLANET EARTH ASSETS (PACK 25)
# ==============================================================================
def build_pack():
    new_pack_scene()
    M = get_mats()
    m_earth_day = _make_prithvi_surface_mat("V25_PrithviDay", night_lights=False)
    m_earth_night = _make_prithvi_surface_mat("V25_PrithviNight", night_lights=True)
    m_clouds = _make_cloud_layer_mat("V25_EarthClouds")
    m_halo = _make_atmosphere_halo_mat("V25_RayleighHalo")
    m_core_inner = make_noise_mat("V25_CoreInner", (1.0, 0.92, 0.55), rough=0.1, em=(1.0, 0.88, 0.42), em_str=11.0)
    m_core_outer = make_noise_mat("V25_CoreOuter", (1.0, 0.36, 0.02), (0.85, 0.12, 0.02), rough=0.25, em=(1.0, 0.32, 0.02), em_str=5.5)
    m_mantle = make_noise_mat("V25_Mantle", (0.58, 0.06, 0.02), (0.28, 0.03, 0.02), rough=0.75, scale=8.0, bump=0.45)

    root = make_col("Pack25_Planet_Earth_Prithvi")
    entries, created = [], []

    # 1. HERO PLANET EARTH (PRITHVI) - INDIA, HIMALAYAS & INDIAN OCEAN FACING FRONT!
    c = make_col("Prithvi_Earth_Realistic_Globe_IndiaCenter", root)
    parts = _build_3d_displaced_earth(c, m_earth_day, m_clouds, m_halo, radius=2.40, loc=(0, 0, 2.75), z_rot=math.radians(-128), mountain_height=0.34, include_clouds=True)
    created.append(join_asset(root, "Prithvi_Earth_Realistic_Globe_IndiaCenter", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Prithvi_Earth_Realistic_Globe_IndiaCenter", "pack": "25_planet_earth_prithvi.blend", "category": "planet_earth", "keywords": ["earth", "prithvi", "dharti", "globe", "india", "himalayas", "ocean", "mountains"]})

    # 2. HERO PLANET EARTH - AMERICAS, ANDES, ROCKIES & ATLANTIC/PACIFIC
    c = make_col("Prithvi_Earth_Americas_Atlantic_Globe", root)
    parts = _build_3d_displaced_earth(c, m_earth_day, m_clouds, m_halo, radius=2.40, loc=(0, 0, 2.75), z_rot=math.radians(52), mountain_height=0.34, include_clouds=True)
    created.append(join_asset(root, "Prithvi_Earth_Americas_Atlantic_Globe", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Prithvi_Earth_Americas_Atlantic_Globe", "pack": "25_planet_earth_prithvi.blend", "category": "planet_earth", "keywords": ["earth", "prithvi", "americas", "andes", "rockies", "globe", "ocean"]})

    # 3. CUTAWAY EARTH GEOLOGICAL CORE, MANTLE & 3D MOUNTAINS/OCEANS
    c = make_col("Prithvi_Earth_Cutaway_Core_Layers", root)
    parts = _build_3d_displaced_earth(c, m_earth_day, None, m_halo, radius=2.35, loc=(0, 0, 2.65), z_rot=math.radians(-125), mountain_height=0.28, include_clouds=False)
    # Trim front-right (+X, -Y, +Z in local coords centered at (0,0,0)!) octant faces cleanly off outer Earth & Halo shells!
    def _cut_octant(ob_t):
        bm_o = bmesh.new()
        bm_o.from_mesh(ob_t.data)
        d_f = [f for f in bm_o.faces if (fc := f.calc_center_median()).x > 0.0 and fc.y < 0.0 and fc.z > -0.15]
        bmesh.ops.delete(bm_o, geom=d_f, context="FACES")
        bm_o.to_mesh(ob_t.data)
        bm_o.free()
    for o_sh in parts:
        _cut_octant(o_sh)
    # Concentric Inner Core (White-Gold), Outer Molten Core (Orange) & Crimson Mantle spheres inside cutaway!
    mantle_sp = sphere(c, m_mantle, 2.22, (0, 0, 2.65), segs=36)
    _cut_octant(mantle_sp)
    core_out_sp = sphere(c, m_core_outer, 1.48, (0, 0, 2.65), segs=32)
    _cut_octant(core_out_sp)
    core_in_sp = sphere(c, m_core_inner, 0.88, (0, 0, 2.65), segs=28)
    parts.extend([mantle_sp, core_out_sp, core_in_sp])
    created.append(join_asset(root, "Prithvi_Earth_Cutaway_Core_Layers", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Prithvi_Earth_Cutaway_Core_Layers", "pack": "25_planet_earth_prithvi.blend", "category": "planet_earth", "keywords": ["earth cutaway", "earth core", "mantle", "crust", "prithvi", "geology", "tectonic"]})

    # 4. NIGHT & DAY TWILIGHT CITY-LIGHTS PRITHVI EARTH
    c = make_col("Prithvi_Night_Day_Terminator_Earth", root)
    parts = _build_3d_displaced_earth(c, m_earth_night, m_clouds, m_halo, radius=2.40, loc=(0, 0, 2.75), z_rot=math.radians(-110), mountain_height=0.30, include_clouds=True)
    created.append(join_asset(root, "Prithvi_Night_Day_Terminator_Earth", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Prithvi_Night_Day_Terminator_Earth", "pack": "25_planet_earth_prithvi.blend", "category": "planet_earth", "keywords": ["earth night", "city lights", "prithvi", "globe", "twilight", "space earth"]})

    # 5. CLOSE-UP 3D TOPOGRAPHIC RELIEF OF INDIA, HIMALAYAS & INDIAN OCEAN
    c = make_col("India_Himalayas_IndianOcean_3D_Relief", root)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    nx, ny = 92, 92
    grid = []
    for iy in range(ny + 1):
        v_t = iy / ny
        uv_v = 0.505 + v_t * 0.215
        row = []
        for ix in range(nx + 1):
            u_t = ix / nx
            uv_u = 0.675 + u_t * 0.105
            px = (u_t - 0.5) * 11.5
            py = (v_t - 0.5) * 11.5
            pz = 0.38 - 0.010 * (px ** 2 + py ** 2)
            row.append((bm.verts.new((px, py, pz)), (uv_u, uv_v)))
        grid.append(row)
    for iy in range(ny):
        for ix in range(nx):
            a, ua = grid[iy][ix]; b, ub = grid[iy][ix + 1]
            c_v, uc = grid[iy + 1][ix + 1]; d, ud = grid[iy + 1][ix]
            f = bm.faces.new((a, b, c_v, d)); f.smooth = True
            for lp, uv in zip(f.loops, (ua, ub, uc, ud)):
                lp[uv_layer].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    rme = bpy.data.meshes.new("IndiaRelief_Mesh"); bm.to_mesh(rme); bm.free()
    rob = bpy.data.objects.new("IndiaHimalayasRelief", rme)
    rob.data.materials.append(m_earth_day); link(rob, c)
    tex_h = bpy.data.textures.get("PrithviHeightDispTex")
    md_i = rob.modifiers.new("India3DMtn", "DISPLACE")
    md_i.texture = tex_h; md_i.texture_coords = "UV"; md_i.mid_level = 0.0; md_i.strength = 1.65
    bpy.ops.object.select_all(action="DESELECT"); rob.select_set(True); bpy.context.view_layer.objects.active = rob
    bpy.ops.object.modifier_apply(modifier=md_i.name)
    parts = [rob, box(c, M["basalt_statue"], (11.6, 11.6, 0.35), (0, 0, -0.05))]
    created.append(join_asset(root, "India_Himalayas_IndianOcean_3D_Relief", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "India_Himalayas_IndianOcean_3D_Relief", "pack": "25_planet_earth_prithvi.blend", "category": "planet_earth", "keywords": ["india 3d", "himalayas", "indian ocean", "bharat", "earth relief", "topography", "prithvi"]})

    # 6. NATURAL OCEAN ABYSS & COASTAL MOUNTAIN CROSS-SECTION (`PRITHVI SAMUDRA + PAHAD`)
    c = make_col("Ocean_Abyss_Tectonic_Seabed_CrossSection", root)
    slope_snow_mat = _make_snow_rock_slope_mat()
    def _coast_seabed_h(x, y):
        if x < 0.0:
            # Snowy jagged coastal peaks up to 4.2m sloping cleanly to beach!
            ridge = 1.0 - abs(math.sin(x * 0.8 + y * 0.65))
            return min(4.2, (-x * 0.62) ** 1.15) + ridge * min(0.85, -x * 0.25)
        else:
            shelf = -0.35 * min(1.0, x * 0.5)
            trench = -2.2 * math.exp(-(((x - 4.0) / 1.4) ** 2)) - 0.9 * max(0.0, (x - 1.8) * 0.35)
            return shelf + trench + 0.10 * math.sin(x * 1.4 + y * 1.1)
    seabed = _undulating_terrain_mesh(c, slope_snow_mat, "SeabedTectonicMesh", 14.0, 10.5, 64, 48, _coast_seabed_h)
    water_top = _undulating_terrain_mesh(c, M["pbr_water_stream"], "NaturalOceanTop", 7.4, 10.4, 24, 30, lambda x, y: 0.08 * math.sin(x * 1.5 + y * 1.2) + 0.02)
    water_top.location.x = 3.3
    parts = [seabed, water_top, box(c, M["basalt_statue"], (14.0, 10.5, 0.35), (0, 0, -3.2))]
    for tx, ty in [(-1.4, -2.5), (-1.8, 1.8), (-2.4, -0.5)]:
        parts.extend(_branching_forest_tree(c, M, (tx, ty, _coast_seabed_h(tx, ty) - 0.05), height=1.8, pine=True, seed=int(abs(tx * 11))))
    created.append(join_asset(root, "Ocean_Abyss_Tectonic_Seabed_CrossSection", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Ocean_Abyss_Tectonic_Seabed_CrossSection", "pack": "25_planet_earth_prithvi.blend", "category": "planet_earth", "keywords": ["ocean", "samundra", "seabed", "trench", "mountain coast", "earth cross section", "prithvi"]})

    # 7. PRITHVI EARTH, ORBITING MOON & SOLAR SYSTEM SPACE SET
    c = make_col("Prithvi_Earth_Moon_Space_Orbit_Set", root)
    parts = _build_3d_displaced_earth(c, m_earth_day, m_clouds, m_halo, radius=2.1, loc=(0, 0, 2.4), z_rot=math.radians(-128), mountain_height=0.28, include_clouds=True)
    parts.append(sphere(c, M["concrete"], 0.58, (3.85, -1.8, 2.75), segs=24, displace=0.05))
    parts.append(torus(c, M["cyan_glow"], 4.25, 0.018, (0, 0, 2.55), rot=(0.08, -0.05, 0), segs=48))
    created.append(join_asset(root, "Prithvi_Earth_Moon_Space_Orbit_Set", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Prithvi_Earth_Moon_Space_Orbit_Set", "pack": "25_planet_earth_prithvi.blend", "category": "planet_earth", "keywords": ["earth moon", "prithvi chand", "orbit", "solar system", "planet earth", "space"]})

    # 8. CLOUD-FREE ULTRA-RELIEF 3D GEOGRAPHICAL GLOBE (100% CLEAR MOUNTAINS & CONTINENTS)
    c = make_col("Continental_Earth_Mountain_Globe_NoClouds", root)
    parts = _build_3d_displaced_earth(c, m_earth_day, None, m_halo, radius=2.40, loc=(0, 0, 2.75), z_rot=math.radians(-125), mountain_height=0.40, include_clouds=False)
    created.append(join_asset(root, "Continental_Earth_Mountain_Globe_NoClouds", parts))
    bpy.data.collections.remove(c)
    entries.append({"id": "Continental_Earth_Mountain_Globe_NoClouds", "pack": "25_planet_earth_prithvi.blend", "category": "planet_earth", "keywords": ["clear earth", "prithvi", "3d mountains globe", "continent", "geography", "map globe"]})

    render_pack_preview_grid("25_planet_earth", created, os.path.join(PREV_DIR, "preview_25_planet_earth.jpg"), cols_n=4, max_items=8)
    save_catalog_entries("25_planet_earth_prithvi", entries)
    out_b = os.path.join(PACKS_DIR, "25_planet_earth_prithvi.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 25 SAVED: {out_b} ({len(created)} realistic 3D Planet Earth assets)")


if __name__ == "__main__":
    build_pack()
