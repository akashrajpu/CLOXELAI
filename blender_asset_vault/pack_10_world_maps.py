"""Pack 10 (Upgraded Clean BMesh Extrusion): Complete World Maps — 242 Countries + 35 Indian States + 4K Satellite Plate."""
import json
import os
import bpy
import bmesh
from mathutils import Vector
from vault_lib import (
    MAPS_DIR, PACKS_DIR, PREV_DIR, new_pack_scene, get_mats, make_col, link,
    set_inp, render_pack_preview_grid, save_catalog_entries
)


def _main_poly_bounds(polys):
    """Return (cx, cy, main_span, filtered_polys) focused on mainland / regional islands (drops antimeridian & distant overseas specks)."""
    valid_pgs = [pg for pg in polys if len(pg) >= 3]
    if not valid_pgs:
        return 0.0, 0.0, 1.0, []
    def pg_area(pg):
        pxs = [p[0] for p in pg]
        pys = [p[1] for p in pg]
        return max(1e-6, (max(pxs) - min(pxs)) * (max(pys) - min(pys)))
    main_pg = max(valid_pgs, key=pg_area)
    mxs = [p[0] for p in main_pg]
    mys = [p[1] for p in main_pg]
    cx = (min(mxs) + max(mxs)) * 0.5
    cy = (min(mys) + max(mys)) * 0.5
    main_span = max(0.35, max(max(mxs) - min(mxs), max(mys) - min(mys)))
    max_dx = max(25.0, main_span * 1.35)
    max_dy = max(20.0, main_span * 1.35)
    kept = []
    for pg in valid_pgs:
        pxs = [p[0] for p in pg]
        pys = [p[1] for p in pg]
        pcx = (min(pxs) + max(pxs)) * 0.5
        pcy = (min(pys) + max(pys)) * 0.5
        if abs(pcx - cx) <= max_dx and abs(pcy - cy) <= max_dy:
            kept.append(pg)
    if not kept:
        kept = [main_pg]
    all_x = [p[0] for pg in kept for p in pg]
    all_y = [p[1] for pg in kept for p in pg]
    cx = (min(all_x) + max(all_x)) * 0.5
    cy = (min(all_y) + max(all_y)) * 0.5
    span = max(0.35, max(max(all_x) - min(all_x), max(all_y) - min(all_y)))
    return cx, cy, span, kept


def make_clean_country_mesh(col, name, polys, mat, scale_xy=0.10, height=0.14):
    """Build crisp 3D extruded country/state slab via pure BMesh triangle_fill centered cleanly on mainland."""
    cx, cy, _, polys = _main_poly_bounds(polys)

    bm = bmesh.new()
    for pg in polys:
        if len(pg) < 3:
            continue
        # Remove consecutive duplicate vertices & check antimeridian jump (> 180 deg)
        clean_pts = []
        for lx, ly in pg:
            if clean_pts and abs(lx - clean_pts[-1][0]) > 180.0:
                continue
            if not clean_pts or (abs(lx - clean_pts[-1][0]) > 1e-4 or abs(ly - clean_pts[-1][1]) > 1e-4):
                clean_pts.append((lx, ly))
        if len(clean_pts) >= 3 and clean_pts[0] == clean_pts[-1]:
            clean_pts.pop()
        if len(clean_pts) < 3:
            continue
        verts = [bm.verts.new(((lx - cx) * scale_xy, (ly - cy) * scale_xy, 0.0)) for lx, ly in clean_pts]
        edges = []
        for i in range(len(verts)):
            try:
                edges.append(bm.edges.new((verts[i], verts[(i + 1) % len(verts)])))
            except ValueError:
                pass
        if edges:
            try:
                bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
            except Exception:
                pass

    if len(bm.faces) > 0:
        res = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
        ext_verts = [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, vec=Vector((0, 0, height)), verts=ext_verts)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))

    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    link(obj, col)
    return obj


def build_pack():
    s = new_pack_scene()
    M = get_mats()
    root = make_col("Pack10_WorldMaps")
    entries, preview_objs = [], []

    # 1. Full 4K Equirectangular World Satellite Plate
    c_globe = make_col("World_Satellite_Map_4K", root)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=180, y_subdivisions=90, size=1.0, location=(0, 0, 0))
    wm = bpy.context.active_object
    wm.name = "World_Satellite_Plate_4K"
    wm.scale = (18.0, 9.0, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in wm.data.polygons:
        p.use_smooth = True
    link(wm, c_globe)

    m_world = bpy.data.materials.new("WorldReliefMat4K")
    m_world.use_nodes = True
    ns, ls = m_world.node_tree.nodes, m_world.node_tree.links
    ns.clear()
    out = ns.new("ShaderNodeOutputMaterial")
    bs = ns.new("ShaderNodeBsdfPrincipled")
    ls.new(bs.outputs["BSDF"], out.inputs["Surface"])
    set_inp(bs, "Roughness", 0.58)
    ta = ns.new("ShaderNodeTexImage")
    ta.image = bpy.data.images.load(os.path.join(MAPS_DIR, "world_albedo_4k.png"), check_existing=True)
    ls.new(ta.outputs["Color"], bs.inputs["Base Color"])
    tb = ns.new("ShaderNodeTexImage")
    tb.image = bpy.data.images.load(os.path.join(MAPS_DIR, "world_borders_4k.png"), check_existing=True)
    ls.new(tb.outputs["Color"], bs.inputs["Emission Color"])
    set_inp(bs, "Emission Strength", 2.0)
    wm.data.materials.append(m_world)

    th = bpy.data.textures.new("WorldDispTex", type="IMAGE")
    ih = bpy.data.images.load(os.path.join(MAPS_DIR, "world_height_4k.png"), check_existing=True)
    ih.colorspace_settings.name = "Non-Color"
    th.image = ih
    dm = wm.modifiers.new("WorldDisp", "DISPLACE")
    dm.texture = th
    dm.texture_coords = "UV"
    dm.mid_level = 0.0
    dm.strength = 0.45
    preview_objs.append(wm)
    entries.append({"id": "World_Satellite_Plate_4K", "pack": "10_world_country_maps_relief.blend", "category": "world_maps", "keywords": ["world map", "earth", "globe", "duniya", "satellite", "naksa"]})

    # 2. All 242 Countries
    world_polys = json.load(open(os.path.join(MAPS_DIR, "world_polygons.json"), encoding="utf-8"))
    c_countries = make_col("World_Countries_242", root)
    hero_countries = ["India", "Pakistan", "United States of America", "China", "Japan", "United Kingdom", "France", "Germany", "Brazil", "Australia", "Saudi Arabia", "Egypt"]

    for cname, cinfo in world_polys.items():
        safe_nm = "Country_" + "".join(ch if ch.isalnum() else "_" for ch in cname).strip("_")
        _, _, span, _ = _main_poly_bounds(cinfo["polys"])
        norm_scale = 3.2 / max(0.4, span)
        mat = M["gold"] if cname == "India" else (M["cyan_glow"] if cname == "Pakistan" else M["sandstone_buff"])
        try:
            ob = make_clean_country_mesh(c_countries, safe_nm, cinfo["polys"], mat, scale_xy=norm_scale, height=0.14)
            ob["lonlat_center"] = cinfo["center_lonlat"]
            ob["iso"] = cinfo["iso"]
            if cname in hero_countries and len(preview_objs) < 12:
                preview_objs.append(ob)
            entries.append({
                "id": safe_nm, "pack": "10_world_country_maps_relief.blend", "category": "country_map",
                "country_name": cname, "iso": cinfo["iso"],
                "keywords": ["map", "country", "naksa", cname.lower(), cinfo["iso"].lower(), cinfo["continent"].lower()],
            })
        except Exception as e:
            print(f"Skip country {cname}: {e}")

    # 3. All 35 Indian States
    states_polys = json.load(open(os.path.join(MAPS_DIR, "india_states_polygons.json"), encoding="utf-8"))
    c_states = make_col("India_States_35", root)
    hero_states = ["Gujarat", "Maharashtra", "Rajasthan", "Uttar Pradesh"]
    for sname, sinfo in states_polys.items():
        safe_sn = "State_" + "".join(ch if ch.isalnum() else "_" for ch in sname).strip("_")
        _, _, span, _ = _main_poly_bounds(sinfo["polys"])
        norm_scale = 3.0 / max(0.3, span)
        try:
            ob = make_clean_country_mesh(c_states, safe_sn, sinfo["polys"], M["sandstone_pink"], scale_xy=norm_scale, height=0.14)
            ob["lonlat_center"] = sinfo["center_lonlat"]
            if sname in hero_states and len(preview_objs) < 16:
                preview_objs.append(ob)
            entries.append({
                "id": safe_sn, "pack": "10_world_country_maps_relief.blend", "category": "india_state_map",
                "state_name": sname, "keywords": ["india", "state", "map", "naksa", sname.lower()],
            })
        except Exception as e:
            print(f"Skip state {sname}: {e}")

    render_pack_preview_grid("10_maps", preview_objs[:16], os.path.join(PREV_DIR, "preview_10_maps.jpg"), cols_n=4)
    save_catalog_entries("10_maps", entries)
    out_b = os.path.join(PACKS_DIR, "10_world_country_maps_relief.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_b)
    print(f"✅ PACK 10 UPGRADED & SAVED: {out_b} ({len(entries)} clean BMesh maps)")


if __name__ == "__main__":
    build_pack()
