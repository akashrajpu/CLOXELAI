# 1582 costumes for MPFB characters: period fabrics + garments built from the body itself so they deform with it.
#   shell(): copy part of the BODY mesh (keeps its bone weights + body shape keys) -> offset out -> coif, vest, cape,
#            beard, mozzetta. It moves exactly like the skin, so nothing pokes through.
#   bell():  long skirt / robe from the waist to the floor, weighted to the hips (+ a little thigh) so walking legs
#            stay inside it.
import bpy, bmesh, math
from mathutils import Vector

def fabric(name, color, rough=0.85, weave=900.0, bump=0.25, sheen=0.4, pattern=None, color2=None, scale=1.0):
    sheen = sheen * 0.25                  # AgX + white sheen washed every fabric to pastel
    """procedural cloth: weave bump + soft colour mottling (+ optional stripes / checks)"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; L = nt.links.new
    bs = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); a = N.new("ShaderNodeAttribute"); a.attribute_name = "restpos"
    vec = a.outputs["Vector"]
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = weave
    wv2 = N.new("ShaderNodeTexWave"); wv2.wave_type = "BANDS"; wv2.bands_direction = "X"; wv2.inputs["Scale"].default_value = weave
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18 * scale; nz.inputs["Detail"].default_value = 4
    for t in (wv, wv2, nz): L(vec, t.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L(wv.outputs["Fac"], mx.inputs[0]); L(wv2.outputs["Fac"], mx.inputs[1])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.0005
    L(mx.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], bs.inputs["Normal"])
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"; base.blend_type = "MULTIPLY"
    base.inputs["A"].default_value = (*color, 1)
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.82; mr.inputs["To Max"].default_value = 1.08
    L(nz.outputs["Fac"], mr.inputs["Value"])
    cmb = N.new("ShaderNodeCombineColor"); L(mr.outputs["Result"], cmb.inputs[0]); L(mr.outputs["Result"], cmb.inputs[1]); L(mr.outputs["Result"], cmb.inputs[2])
    L(cmb.outputs["Color"], base.inputs["B"]); base.inputs["Factor"].default_value = 1.0
    col = base.outputs["Result"]
    if pattern and color2:
        pw = N.new("ShaderNodeTexWave"); pw.wave_type = "BANDS"; pw.bands_direction = "Z" if pattern == "hstripe" else "X"
        pw.inputs["Scale"].default_value = 22; pw.wave_profile = "SAW"; L(vec, pw.inputs["Vector"])
        st = N.new("ShaderNodeMath"); st.operation = "GREATER_THAN"; st.inputs[1].default_value = 0.6; L(pw.outputs["Fac"], st.inputs[0])
        p = N.new("ShaderNodeMix"); p.data_type = "RGBA"; L(st.outputs[0], p.inputs["Factor"]); L(col, p.inputs["A"])
        p.inputs["B"].default_value = (*color2, 1); col = p.outputs["Result"]
    L(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough; bs.inputs["Sheen Weight"].default_value = sheen
    bs.inputs["Sheen Roughness"].default_value = 0.5; bs.inputs["Sheen Tint"].default_value = (*color, 1); bs.inputs["Specular IOR Level"].default_value = 0.3
    return m

def retex(obj, mat, keep_normal=True):
    """replace a garment's look with our fabric (the MPFB normal map is kept for the fold detail)"""
    old = obj.material_slots[0].material if obj.material_slots else None
    nrm = None
    if keep_normal and old and old.node_tree:
        for n in old.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and "normal" in n.image.filepath.lower(): nrm = n.image
    m = mat.copy(); m.name = mat.name + "_" + obj.name
    if nrm:
        nt = m.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = nrm; nrm.colorspace_settings.name = "Non-Color"
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.8
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        bp = next(n for n in nt.nodes if n.type == "BUMP"); nt.links.new(nm.outputs["Normal"], bp.inputs["Normal"])
    for s in obj.material_slots: s.material = m
    _restpos(obj)

def _restpos(obj):
    """store rest positions so the procedural cloth texture sticks to the cloth (doesn't swim when it moves)"""
    if obj.type != "MESH" or obj.data.attributes.get("restpos"): return
    a = obj.data.attributes.new("restpos", "FLOAT_VECTOR", "POINT"); W = obj.matrix_world
    flat = []
    for v in obj.data.vertices:
        p = W @ v.co; flat += [p.x, p.y, p.z]
    a.data.foreach_set("vector", flat)

def rest_points(body):
    mods = [(m, m.show_viewport) for m in body.modifiers]
    for m, _ in mods: m.show_viewport = False
    bpy.context.view_layer.update()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
    P = [body.matrix_world @ v.co for v in me.vertices]; N_ = [(body.matrix_world.to_3x3() @ v.normal).normalized() for v in me.vertices]
    ev.to_mesh_clear()
    for m, v in mods: m.show_viewport = v
    # MPFB bodies carry hidden helper geometry (tights, skirt, hair, joint cubes): only the "body" group is skin
    g = body.vertex_groups.get("body")
    if g:
        gi = g.index; inb = [any(x.group == gi and x.weight > 0.5 for x in v.groups) for v in body.data.vertices]
        P = [p if k else Vector((0, 0, -99)) for p, k in zip(P, inb)]       # helpers parked far below: never selected
    return P, N_

def shell(body, name, keep, mat, offset=0.006, thick=0.003, subsurf=1, extrude_down=None):
    """new object = the body's vertices where keep(p) is True, pushed out along the normal"""
    P, _ = rest_points(body)
    ob = body.copy(); ob.data = body.data.copy(); ob.name = name; ob.data.name = name
    for c in body.users_collection: c.objects.link(ob)
    for m in list(ob.modifiers):
        if m.type != "ARMATURE": ob.modifiers.remove(m)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    kill = [v for v in bm.verts if not keep(P[v.index])]
    bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(ob.data); bm.free()
    # drop helper geometry/attributes we don't need, keep shape keys (body shape) + vertex groups (weights)
    for a in ("flush", "fore", "fold", "crow", "restpos"):
        if ob.data.attributes.get(a): ob.data.attributes.remove(ob.data.attributes[a])
    ob.data.materials.clear(); ob.data.materials.append(mat)
    d = ob.modifiers.new("Out", "DISPLACE"); d.strength = offset; d.mid_level = 0.0; d.direction = "NORMAL"
    if subsurf: s = ob.modifiers.new("Sub", "SUBSURF"); s.levels = subsurf; s.render_levels = subsurf
    so = ob.modifiers.new("Thick", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0
    # displace must come AFTER the armature so it pushes along the posed normal
    _restpos(ob)
    ob.data.shade_smooth()
    return ob

def bell(arm, body, name, mat, top_z, bot_z, r_top, r_bot, y_off=0.0, leg_inf=0.25, segs=48, rings=14):
    """lathe skirt from top_z (waist) to bot_z (hem); weighted to root/pelvis with a little upperleg influence"""
    bm = bmesh.new(); vs = []
    P, _ = rest_points(body)
    cx = 0.0; cy = sum(p.y for p in P if abs(p.z - top_z) < 0.02) / max(1, sum(1 for p in P if abs(p.z - top_z) < 0.02))
    for i in range(rings + 1):
        t = i / rings; z = top_z + (bot_z - top_z) * t
        rr = r_top + (r_bot - r_top) * (t ** 0.8)
        row = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            fold = 1 + 0.035 * t * math.sin(a * 9) + 0.02 * t * math.sin(a * 5 + 1.3)      # soft vertical folds
            x = math.sin(a) * rr * fold * 1.05; y = -math.cos(a) * rr * fold * 0.88
            row.append(bm.verts.new((cx + x, cy + y + y_off * t, z)))
        vs.append(row)
    for i in range(rings):
        for j in range(segs):
            bm.faces.new((vs[i][j], vs[i][(j + 1) % segs], vs[i + 1][(j + 1) % segs], vs[i + 1][j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    for c in body.users_collection: c.objects.link(ob)
    me.materials.append(mat)
    # weights
    vg = {n: ob.vertex_groups.new(name=n) for n in ("root", "upperleg01.L", "upperleg01.R")}
    for v in me.vertices:
        t = (top_z - v.co.z) / (top_z - bot_z); side = "upperleg01.L" if v.co.x > 0 else "upperleg01.R"
        li = leg_inf * math.sin(math.pi * min(1, t * 1.4)) * min(1, abs(v.co.x) / 0.08)
        vg["root"].add([v.index], 1 - li, "REPLACE"); vg[side].add([v.index], li, "REPLACE")
    am = ob.modifiers.new("Arm", "ARMATURE"); am.object = arm; ob.parent = arm
    so = ob.modifiers.new("Thick", "SOLIDIFY"); so.thickness = 0.004
    s = ob.modifiers.new("Sub", "SUBSURF"); s.levels = 1; s.render_levels = 2
    _restpos(ob)
    return ob

def attach(obj, arm, bone):
    mw = obj.matrix_world.copy(); obj.parent = arm; obj.parent_type = "BONE"; obj.parent_bone = bone
    bpy.context.view_layer.update(); obj.matrix_world = mw

def head_info(arm, body):
    P, _ = rest_points(body)
    eL = arm.matrix_world @ arm.pose.bones["eye.L"].head; eR = arm.matrix_world @ arm.pose.bones["eye.R"].head
    c = (eL + eR) / 2; iod = (eL - eR).length
    headpts = [p for p in P if p.z > c.z - 0.02 and abs(p.x - c.x) < 0.12 and abs(p.y - c.y) < 0.2]
    top = max(p.z for p in headpts)
    back = max(p.y for p in headpts if p.z > c.z)
    return c, iod, top, back

def hat(arm, body, name, mat, band_mat, brim=0.075, crown_h=0.07, tilt=-8, feather=None):
    c, iod, top, back = head_info(arm, body)
    hc = Vector((c.x, (c.y + back) / 2 + 0.005, top - 0.035))
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.098, depth=crown_h, location=hc + Vector((0, 0, crown_h / 2)))
    cr = bpy.context.object; cr.name = name + "_crown"
    bm = bmesh.new(); bm.from_mesh(cr.data)
    for v in bm.verts:
        if v.co.z > 0: v.co.x *= 0.82; v.co.y *= 0.82                       # tapered crown
    bm.to_mesh(cr.data); bm.free()
    cr.modifiers.new("Bev", "BEVEL").width = 0.012; cr.modifiers.new("Sub", "SUBSURF").levels = 2
    cr.data.materials.append(mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.098 + brim, depth=0.008, location=hc + Vector((0, 0, 0.004)))
    br = bpy.context.object; br.name = name + "_brim"; br.data.materials.append(mat)
    br.modifiers.new("Bev", "BEVEL").width = 0.003; br.modifiers.new("Sub", "SUBSURF").levels = 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.093, depth=0.016, location=hc + Vector((0, 0, 0.013)))
    bd = bpy.context.object; bd.name = name + "_band"; bd.data.materials.append(band_mat)
    parts = [cr, br, bd]
    if feather:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.05, location=hc + Vector((0.08, 0.04, 0.06)))
        f = bpy.context.object; f.name = name + "_feather"; f.scale = (0.18, 1.0, 2.6); f.rotation_euler = (math.radians(-35), math.radians(25), 0)
        f.data.materials.append(feather); parts.append(f)
    piv = bpy.data.objects.new(name, None); body.users_collection[0].objects.link(piv); piv.location = hc
    for p in parts:
        _restpos(p); p.parent = piv; p.matrix_parent_inverse = piv.matrix_world.inverted()
    piv.rotation_euler.x = math.radians(tilt)
    attach(piv, arm, "head")
    return parts

def split_retex(obj, top, bottom, z_cut):
    """one MPFB suit mesh = shirt + trousers: faces above z_cut get `top`, below get `bottom`"""
    retex(obj, top); m_top = obj.material_slots[0].material
    rb = bottom.copy(); rb.name = bottom.name + "_" + obj.name
    if m_top.node_tree:  # reuse the normal map hookup
        pass
    obj.data.materials.append(rb)
    W = obj.matrix_world
    for f in obj.data.polygons:
        if (W @ f.center).z < z_cut: f.material_index = 1

def face_pts(arm, body):
    P, _ = rest_points(body)
    eL = arm.matrix_world @ arm.pose.bones["eye.L"].head; eR = arm.matrix_world @ arm.pose.bones["eye.R"].head
    c = (eL + eR) / 2; iod = (eL - eR).length
    near = [p for p in P if abs(p.x - c.x) < 0.1 and c.z - 0.1 < p.z < c.z + 0.02]
    nose = min((p for p in near if abs(p.x - c.x) < 0.008 and c.z - 0.06 < p.z < c.z - 0.01), key=lambda p: p.y)
    lip = min((p for p in near if abs(p.x - c.x) < 0.005 and nose.z - 0.06 < p.z < nose.z - 0.015), key=lambda p: p.y)
    return c, iod, nose, lip

def arc_panel(arm, body, name, mat, top_z, bot_z, r_top, r_bot, a0=-55, a1=55, segs=24, rings=10, front=0.0):
    """open panel (apron) in front of a bell skirt"""
    P, _ = rest_points(body)
    band = [p for p in P if abs(p.z - top_z) < 0.02]
    cy = sum(p.y for p in band) / max(1, len(band))
    bm = bmesh.new(); vs = []
    for i in range(rings + 1):
        t = i / rings; z = top_z + (bot_z - top_z) * t; rr = r_top + (r_bot - r_top) * (t ** 0.8)
        row = []
        for j in range(segs + 1):
            a = math.radians(a0 + (a1 - a0) * j / segs)
            fold = 1 + 0.03 * t * math.sin(a * 11)
            row.append(bm.verts.new((math.sin(a) * rr * fold * 1.05, cy - math.cos(a) * rr * fold * 0.88 - front, z)))
        vs.append(row)
    for i in range(rings):
        for j in range(segs):
            bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    for c in body.users_collection: c.objects.link(ob)
    me.materials.append(mat)
    vg = {n: ob.vertex_groups.new(name=n) for n in ("root", "upperleg01.L", "upperleg01.R")}
    for v in me.vertices:
        t = (top_z - v.co.z) / (top_z - bot_z); side = "upperleg01.L" if v.co.x > 0 else "upperleg01.R"
        li = 0.25 * min(1, t * 1.4) * min(1, abs(v.co.x) / 0.08)
        vg["root"].add([v.index], 1 - li, "REPLACE"); vg[side].add([v.index], li, "REPLACE")
    am = ob.modifiers.new("Arm", "ARMATURE"); am.object = arm; ob.parent = arm
    so = ob.modifiers.new("Thick", "SOLIDIFY"); so.thickness = 0.003
    s = ob.modifiers.new("Sub", "SUBSURF"); s.levels = 1; s.render_levels = 2
    _restpos(ob)
    return ob

def radius_at(body, z, half=0.015):
    P, _ = rest_points(body)
    band = [p for p in P if abs(p.z - z) < half and abs(p.x) < 0.25 and p.z > -9]
    return max(abs(p.x) for p in band), (max(p.y for p in band) - min(p.y for p in band)) / 2

# ------------------------------------------------------------------ v2 caps: clean analytic edges + soft folds
def skull(arm, body):
    """skull centre + eye centre + head-top z, from the skin only"""
    P, _ = rest_points(body)
    eL = arm.matrix_world @ arm.pose.bones["eye.L"].head; eR = arm.matrix_world @ arm.pose.bones["eye.R"].head
    c = (eL + eR) / 2
    band = [p for p in P if c.z - 0.005 < p.z < c.z + 0.08 and abs(p.x - c.x) < 0.13 and abs(p.y - c.y) < 0.25]
    hc = Vector((sum(p.x for p in band) / len(band), (min(p.y for p in band) + max(p.y for p in band)) / 2, c.z + 0.02))
    top = max(p.z for p in P if abs(p.x - c.x) < 0.1 and abs(p.y - hc.y) < 0.12 and p.z > -9)
    return hc, c, top

def relax_edge(ob, iters=12):
    """smooth the open boundary of a shell so its edge is a clean curve, not a jagged vertex staircase"""
    import bmesh as _bm
    bm = _bm.new(); bm.from_mesh(ob.data)
    sk = bm.verts.layers.shape
    for _ in range(iters):
        bverts = [v for v in bm.verts if v.is_boundary]
        new = {}
        for v in bverts:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2: new[v] = (v.co * 0.5 + (nb[0].co + nb[1].co) * 0.25)
        for v, co in new.items():
            d = co - v.co; v.co = co
            for layer in sk.values(): v[layer] = v[layer] + d
    bm.to_mesh(ob.data); bm.free()

def folds(ob, strength=0.004, scale=0.35, stretch=(1, 1, 3)):
    tex = bpy.data.textures.new(ob.name + "_folds", "CLOUDS"); tex.noise_scale = scale; tex.noise_depth = 2
    d = ob.modifiers.new("Folds", "DISPLACE"); d.texture = tex; d.strength = strength; d.mid_level = 0.5
    d.texture_coords = "GLOBAL"

def coif(arm, body, name, mat):
    hc, c, top = skull(arm, body)
    # edge: 2 cm behind the hairline -> just ABOVE the ears (ears stay out, they crumple cloth) -> down to the nape
    g = body.vertex_groups.get("ears"); P, _ = rest_points(body)
    ev = [P[v.index] for v in body.data.vertices if g and any(x.group == g.index and x.weight > 0.5 for x in v.groups)]
    ey = sum(p.y for p in ev) / len(ev) if ev else hc.y; ez = max(p.z for p in ev) if ev else c.z
    earset = set(v.index for v in body.data.vertices if g and any(x.group == g.index and x.weight > 0.2 for x in v.groups))
    pts = [(hc.y - 0.065, c.z + 0.055), (ey + 0.01, ez + 0.008), (hc.y + 0.10, c.z - 0.12)]
    def edge_z(y):
        if y <= pts[0][0]: return pts[0][1]
        for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
            if y <= y1: return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
        return pts[-1][1]
    keep = lambda p: p.z > edge_z(p.y) and (p - hc).length < 0.17
    # own material: linen + radial GATHERS pulled toward the back of the head (that is what makes it read as cloth)
    m = mat.copy(); m.name = name + "_linen"; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    bs = N["Principled BSDF"]; bp = next(n for n in N if n.type == "BUMP")
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "restpos"
    sub = N.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (hc.x, hc.y + 0.11, hc.z - 0.02)
    L(a.outputs["Vector"], sub.inputs[0]); sp = N.new("ShaderNodeSeparateXYZ"); L(sub.outputs[0], sp.inputs[0])
    at = N.new("ShaderNodeMath"); at.operation = "ARCTAN2"; L(sp.outputs["Z"], at.inputs[0]); L(sp.outputs["X"], at.inputs[1])
    ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 40; L(a.outputs["Vector"], ns.inputs["Vector"])
    wob = N.new("ShaderNodeMath"); wob.operation = "MULTIPLY_ADD"; L(at.outputs[0], wob.inputs[0]); wob.inputs[1].default_value = 26
    L(ns.outputs["Fac"], wob.inputs[2])
    sn = N.new("ShaderNodeMath"); sn.operation = "SINE"; L(wob.outputs[0], sn.inputs[0])
    ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L(sn.outputs[0], ab.inputs[0])
    bp2 = N.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value = 0.4; bp2.inputs["Distance"].default_value = 0.004
    L(ab.outputs[0], bp2.inputs["Height"]); L(bp2.outputs["Normal"], bp.inputs["Normal"])
    ob = shell(body, name, keep, m, offset=0.017, thick=0.009, subsurf=2)
    relax_edge(ob, 16); folds(ob, 0.007, 0.18)
    return ob

def zucchetto(arm, body, name, mat):
    hc, c, top = skull(arm, body)
    keep = lambda p: (p - hc - Vector((0, 0.01, 0))).normalized().z > 0.74 and (p - hc).length < 0.16
    ob = shell(body, name, keep, mat, offset=0.006, thick=0.004, subsurf=2)
    relax_edge(ob, 20)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=0.006, location=(hc.x, hc.y + 0.01, top + 0.008))
    st = bpy.context.object; st.name = name + "_stem"; st.scale.z = 0.7; st.data.materials.append(mat); _restpos(st)
    attach(st, arm, "head")
    return ob

def flat_cap(arm, body, name, mat, band_mat, feather_mat):
    """16th-century soft flat cap (Tudor bonnet): puffy crown + narrow brim, sitting ON the head"""
    hc, c, top = skull(arm, body)
    P, _ = rest_points(body)
    bz = c.z + 0.055
    ring = [p for p in P if abs(p.z - bz) < 0.006 and abs(p.x - hc.x) < 0.13 and abs(p.y - hc.y) < 0.14]
    rx = max(abs(p.x - hc.x) for p in ring) + 0.012; ry = (max(p.y for p in ring) - min(p.y for p in ring)) / 2 + 0.012
    cy = (max(p.y for p in ring) + min(p.y for p in ring)) / 2
    piv = bpy.data.objects.new(name, None); body.users_collection[0].objects.link(piv); piv.location = (hc.x, cy, bz)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.12, major_segments=64, minor_segments=12, location=(hc.x, cy, bz))
    br = bpy.context.object; br.name = name + "_brim"; br.scale = (rx + 0.03, ry + 0.03, 0.09)
    br.data.materials.append(mat)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=(hc.x + 0.01, cy - 0.005, bz + 0.028))
    cr = bpy.context.object; cr.name = name + "_crown"; cr.scale = (rx + 0.022, ry + 0.02, 0.04)
    cr.data.materials.append(mat)
    tex = bpy.data.textures.new(name + "_pleat", "WOOD"); tex.wood_type = "RINGS"; tex.noise_scale = 0.03
    d = cr.modifiers.new("Pleat", "DISPLACE"); d.texture = tex; d.strength = 0.004; d.texture_coords = "LOCAL"
    cr.modifiers.new("Sub", "SUBSURF").levels = 1
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.0, depth=0.012, location=(hc.x, cy, bz + 0.006))
    bd = bpy.context.object; bd.name = name + "_band"; bd.scale = (rx + 0.004, ry + 0.004, 1); bd.data.materials.append(band_mat)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1.0, location=(hc.x + rx + 0.02, cy + 0.02, bz + 0.06))
    fe = bpy.context.object; fe.name = name + "_feather"; fe.scale = (0.006, 0.022, 0.09)
    fe.rotation_euler = (math.radians(-30), math.radians(-20), 0); fe.data.materials.append(feather_mat)
    parts = [br, cr, bd, fe]
    for p in parts:
        _restpos(p); p.parent = piv; p.matrix_parent_inverse = piv.matrix_world.inverted()
        for poly in p.data.polygons: poly.use_smooth = True
    piv.rotation_euler = (math.radians(-4), math.radians(7), 0)     # worn at a slight jaunty angle
    attach(piv, arm, "head")
    return parts

# ------------------------------------------------------------------ v2 capes / vest: a cloth "dropped" over the body
def _posed_points(objs):
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in objs:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        out += [o.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    return out

def drape(arm, objs, name, mat, z_top, z_bot, center, clearance=0.018, sectors=72, rings=28, flare=0.03,
          front_gap=0.0, xlim=None, trim=None, bone="spine01", collar=0.012):
    """Envelope cloth: at every angle the radius is the widest body point at ANY height above (so it drapes over the
    shoulders and then hangs straight down), plus clearance + a little flare. Clean straight hem, no ragged shell edges."""
    bpy.context.view_layer.update()
    P = _posed_points(objs)
    cx, cy = center
    P = [p for p in P if z_bot - 0.02 < p.z < z_top + 0.01 and (xlim is None or abs(p.x - cx) < xlim) and abs(p.x - cx) < 0.5 and abs(p.y - cy) < 0.4]
    zs = [z_top + (z_bot - z_top) * (i / rings) ** 1.35 for i in range(rings + 1)]    # dense rings over the shoulder curve
    rad = [[0.0] * sectors for _ in zs]
    for p in P:
        a = math.atan2(p.x - cx, -(p.y - cy)); s = int((a + math.pi) / (2 * math.pi) * sectors) % sectors
        r = math.hypot(p.x - cx, p.y - cy)
        for i, z in enumerate(zs):
            if p.z >= z - 0.03: rad[i][s] = max(rad[i][s], r)       # anything at, above or just below this ring pushes it out
    # neck collar at the top ring; smooth around the circle; monotone going down
    rad[0] = [max(v, collar) for v in rad[0]]
    for i in range(len(zs)):
        row = rad[i]
        for _ in range(3): row = [(row[k - 1] + 2 * row[k] + row[(k + 1) % sectors]) / 4 for k in range(sectors)]
        rad[i] = row
        if i: rad[i] = [max(a, b) for a, b in zip(rad[i], rad[i - 1])]
    bm = bmesh.new(); V = []
    for i, z in enumerate(zs):
        t = i / rings; row = []
        for k in range(sectors):
            a = -math.pi + 2 * math.pi * (k + 0.5) / sectors
            r = rad[i][k] + clearance + flare * t * t + 0.006 * t * math.sin(a * 11)       # soft hanging folds
            row.append(bm.verts.new((cx + math.sin(a) * r, cy - math.cos(a) * r, z)))
        V.append(row)
    gap = int(front_gap / 360 * sectors)
    front = sectors // 2                                             # a = 0 -> front (-y)
    skip = set((front + d) % sectors for d in range(-gap, gap)) if gap else set()
    faces = []
    for i in range(rings):
        for k in range(sectors):
            if k in skip: continue
            f = bm.faces.new((V[i][k], V[i][(k + 1) % sectors], V[i + 1][(k + 1) % sectors], V[i + 1][k]))
            f.material_index = 1 if (trim and i >= rings - 1) else 0
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth()
    ob = bpy.data.objects.new(name, me); objs[0].users_collection[0].objects.link(ob)
    me.materials.append(mat)
    if trim: me.materials.append(trim)
    so = ob.modifiers.new("Thick", "SOLIDIFY"); so.thickness = 0.005; so.offset = 1.0
    sb = ob.modifiers.new("Sub", "SUBSURF"); sb.levels = 1; sb.render_levels = 2
    _restpos(ob)
    mw = ob.matrix_world.copy(); ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = bone
    bpy.context.view_layer.update(); ob.matrix_world = mw
    return ob

def buttons(arm, name, mat, cx, y_front, z_top, z_bot, n=7, r=0.006, bone="spine01"):
    out = []
    for i in range(n):
        z = z_top + (z_bot - z_top) * (i + 0.5) / n
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r, location=(cx, y_front - 0.003, z))
        b = bpy.context.object; b.name = f"{name}_btn{i}"; b.scale.y = 0.6; b.data.materials.append(mat); _restpos(b)
        mw = b.matrix_world.copy(); b.parent = arm; b.parent_type = "BONE"; b.parent_bone = bone
        bpy.context.view_layer.update(); b.matrix_world = mw; out.append(b)
    return out
