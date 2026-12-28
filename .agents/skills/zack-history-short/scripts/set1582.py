# 1582 sets for "The 10 Days That Never Happened".
# Opens renders/cast1582.blend, removes the studio and builds three sets:
#   bedroom (origin), kitchen with hearth (x = 12), town square (x = 40).
# Run: blender -b renders/cast1582.blend -P set1582.py -- <out_dir|none> <samples> <width> <views> [save.blend]
#   views: bed_wide, bed_cal, kitchen_wide, square_wide (comma list)
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "none"
SAMPLES = int(argv[1]) if len(argv) > 1 else 32
WIDTH = int(argv[2]) if len(argv) > 2 else 540
VIEWS = argv[3].split(",") if len(argv) > 3 else ["bed_wide"]
SAVE = argv[4] if len(argv) > 4 else None
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "assets"); TEX = os.path.join(HERE, "tex")
sc = bpy.context.scene; rnd = random.Random(7)

for n in ("Plane", "Plane.001", "Key", "Fill", "RimL", "RimR", "Catch"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)

# ================================================================ materials
def tex_mat(name, tex, scale, rough=None, tint=None, bump=0.5, wash=0.0):
    """Poly Haven texture, box-projected in object space (objects are built in metres around origin 0)."""
    m = bpy.data.materials.new(name); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale,) * 3; L(tc.outputs["Object"], mp.inputs["Vector"])
    d = os.path.join(A, "tex_" + tex)
    def img(kind, nc=False):
        f = next((os.path.join(d, x) for x in os.listdir(d) if f"_{kind}." in x), None)
        if not f: return None
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(f, check_existing=True)
        n.projection = "BOX"; n.projection_blend = 0.25
        if nc: n.image.colorspace_settings.name = "Non-Color"
        L(mp.outputs["Vector"], n.inputs["Vector"]); return n
    dif = img("Diffuse")
    if dif and tint:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1
        L(dif.outputs["Color"], mx.inputs["A"]); mx.inputs["B"].default_value = (*tint, 1); L(mx.outputs["Result"], b.inputs["Base Color"])
    elif dif: L(dif.outputs["Color"], b.inputs["Base Color"])
    if dif and wash:                                               # pull the photo toward a flat limewash colour
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; L(mp.outputs["Vector"], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.70, 0.62, 0.50, 1); cr.color_ramp.elements[1].color = (0.86, 0.80, 0.68, 1)
        L(nz.outputs["Fac"], cr.inputs["Fac"])
        mw = nt.nodes.new("ShaderNodeMix"); mw.data_type = "RGBA"; mw.inputs["Factor"].default_value = wash
        src = b.inputs["Base Color"].links[0].from_socket
        L(src, mw.inputs["A"]); L(cr.outputs["Color"], mw.inputs["B"]); L(mw.outputs["Result"], b.inputs["Base Color"])
    r = img("Rough", True)
    if r and rough is None: L(r.outputs["Color"], b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = rough if rough is not None else 0.7
    n = img("nor_gl", True)
    if n:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        L(n.outputs["Color"], nm.inputs["Color"]); L(nm.outputs["Normal"], b.inputs["Normal"])
    return m

def plain(name, col, rough=0.5, metal=0.0, emit=0.0, coat=0.0):
    m = bpy.data.materials.new(name); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m

def image_mat(name, path, rough=0.75):
    m = bpy.data.materials.new(name); nt = m.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path)
    b = nt.nodes["Principled BSDF"]; nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    return m

M_PLASTER = tex_mat("Plaster", "white_rough_plaster", 0.5, tint=(0.93, 0.86, 0.74), bump=0.5, wash=0.8)
M_HPLASTER = tex_mat("HousePlaster", "white_rough_plaster", 0.4, tint=(0.98, 0.93, 0.84))
M_YPLASTER = tex_mat("HouseYellow", "yellow_plaster", 0.4)
M_STONE = tex_mat("Stone", "rustic_stone_wall", 0.35, bump=0.9)
M_BLOCKS = tex_mat("Blocks", "medieval_blocks_02", 0.4, tint=(0.78, 0.80, 0.82), bump=0.9)
M_FLOORW = tex_mat("FloorWood", "old_wooden_floor_01", 0.2, rough=0.82, tint=(0.55, 0.45, 0.36), bump=0.9)
M_BEAM = tex_mat("Beam", "medieval_wood", 0.9, tint=(0.55, 0.42, 0.32))
M_TIMBER = tex_mat("Timber", "medieval_wood", 0.9, tint=(0.32, 0.22, 0.15))
M_COBBLE = tex_mat("Cobble", "cobblestone_square", 0.5, bump=1.0)
M_SLATE = tex_mat("Slate", "roof_slates_02", 0.45, bump=0.8)
M_THATCH = tex_mat("Thatch", "thatch_roof_angled", 0.4, bump=0.8)
M_GLASS = plain("WinDark", (0.03, 0.035, 0.04), 0.15, coat=1.0)
M_DOOR = tex_mat("DoorWood", "medieval_wood", 1.1, tint=(0.42, 0.28, 0.17))
M_SOOT = plain("Soot", (0.02, 0.018, 0.016), 0.95)
M_IRON = plain("Iron", (0.05, 0.05, 0.05), 0.45, metal=1.0)
M_WAX = plain("Wax", (0.93, 0.88, 0.74), 0.5)
M_FLAME = plain("Flame", (1.0, 0.55, 0.15), 0.5, emit=40.0)
M_EMBER = plain("Ember", (1.0, 0.25, 0.03), 0.6, emit=12.0)
M_LOG = tex_mat("Log", "medieval_wood", 1.5, tint=(0.35, 0.25, 0.18))
M_WOOL = tex_mat("Quilt", "medieval_wall_01", 2.0, rough=0.95, tint=(0.42, 0.10, 0.07), bump=0.3)
M_LINEN = plain("Sheet", (0.86, 0.82, 0.72), 0.9)
M_STRAW = plain("Straw", (0.72, 0.58, 0.30), 0.95)
M_GRASS = plain("Grass", (0.20, 0.32, 0.10), 0.9)
M_BREAD = plain("Bread", (0.55, 0.32, 0.12), 0.7)
M_ONION = plain("Onion", (0.55, 0.30, 0.12), 0.4, coat=0.4)
M_APPLE = plain("Apple", (0.55, 0.08, 0.05), 0.35, coat=0.3)
M_AWN = plain("Awning", (0.55, 0.12, 0.09), 0.9)
M_AWN2 = plain("Awning2", (0.85, 0.78, 0.62), 0.9)

# ================================================================ geometry helpers (world-space verts, origin 0)
def link(ob, parent=None):
    sc.collection.objects.link(ob)
    if parent: ob.parent = parent
    return ob

def box(name, c, s, mat, bevel=0.2, parent=None, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    M = Matrix.Translation(c) @ (rot.to_4x4() if rot else Matrix.Identity(4)) @ Matrix.Diagonal((*s, 1))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), parent); me.materials.append(mat)
    if bevel:
        bv = ob.modifiers.new("b", "BEVEL"); bv.width = min(min(s) * bevel, 0.015); bv.segments = 2
    return ob

def mesh(name, verts, faces, mat, parent=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = link(bpy.data.objects.new(name, me), parent); me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob

def quad(name, pts, mat, parent=None):
    return mesh(name, pts, [(0, 1, 2, 3)], mat, parent)

def cyl(name, c, r, h, mat, verts=24, parent=None, r2=None, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=h)
    M = Matrix.Translation(c) @ (rot.to_4x4() if rot else Matrix.Identity(4))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), parent); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return ob

def sphere(name, c, s, mat, parent=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*s, 1)), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), parent); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return ob

def place(asset, loc, rot_z=0.0, scale=1.0, name=None, keep=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(A, asset, asset + ".gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    if keep:
        for o in [o for o in new if not any(k in o.name for k in keep)]:
            new.remove(o); bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects.new(name or ("P_" + asset), None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rot_z)); root.scale = (scale,) * 3
    return root

M_CLAY = plain("ClayGlaze", (0.36, 0.17, 0.07), 0.3, coat=0.5)
def clay(root):
    """Re-skin a prop as plain brown glazed earthenware (the scanned jug has a modern flower print)."""
    for o in root.children_recursive:
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(M_CLAY)
    return root

def picture(name, path, c, w, h, normal="-y"):
    x, y, z = c
    if normal == "-y": pts = [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)]
    elif normal == "+x": pts = [(x, y + w / 2, z - h / 2), (x, y - w / 2, z - h / 2), (x, y - w / 2, z + h / 2), (x, y + w / 2, z + h / 2)]
    else: pts = [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)]
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in pts]; f = bm.faces.new(vs); uv = bm.loops.layers.uv.new()
    for l, cc in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]): l[uv].uv = cc
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me)); me.materials.append(image_mat(name, path)); return ob

def point(name, loc, energy, col, soft=0.05):
    l = bpy.data.lights.new(name, "POINT"); l.energy = energy; l.color = col; l.shadow_soft_size = soft
    o = link(bpy.data.objects.new(name, l)); o.location = loc; return o

def area(name, loc, target, size, energy, col=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = energy; l.color = col
    o = link(bpy.data.objects.new(name, l)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o

def flame(name, c, h=0.045, parent=None):
    """Teardrop flame: stretched sphere with a pointed top."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=10, radius=1.0)
    for v in bm.verts:
        t = (v.co.z + 1) / 2; k = (1 - t) ** 0.7 * (0.35 + 0.65 * (1 - t))
        v.co.x *= k * h * 0.32; v.co.y *= k * h * 0.32; v.co.z = t * h
    bmesh.ops.translate(bm, vec=Vector(c), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), parent); me.materials.append(M_FLAME)
    for p in me.polygons: p.use_smooth = True
    ob.visible_shadow = False; return ob

def candle(c, name="Candle", h=0.11):
    x, y, z = c
    cyl(name, (x, y, z + h / 2), 0.014, h, M_WAX, 16)
    cyl(name + "Wick", (x, y, z + h + 0.006), 0.0016, 0.012, M_SOOT, 6)
    flame(name + "Flame", (x, y, z + h + 0.006))
    return point(name + "Light", (x, y, z + h + 0.035), 6, (1.0, 0.62, 0.28), 0.01)

def room(ox, X0, X1, Y0, Y1, H, win, wall_mat, beams=True, win_wall="back"):
    """Room with a window opening in the back wall (y=Y1). win = (x0, x1, z0, z1) in local x."""
    X0 += ox; X1 += ox; wx0, wx1, wz0, wz1 = win[0] + ox, win[1] + ox, win[2], win[3]
    quad("Floor", [(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], M_FLOORW)
    quad("Ceil", [(X0, Y0, H), (X0, Y1, H), (X1, Y1, H), (X1, Y0, H)], M_BEAM)
    quad("WallL", [(X0, Y0, 0), (X0, Y1, 0), (X0, Y1, H), (X0, Y0, H)], wall_mat)
    quad("WallR", [(X1, Y1, 0), (X1, Y0, 0), (X1, Y0, H), (X1, Y1, H)], wall_mat)
    quad("WallF", [(X1, Y0, 0), (X0, Y0, 0), (X0, Y0, H), (X1, Y0, H)], wall_mat)
    T = 0.35                                                       # thick stone wall -> deep window reveal
    quad("WallB1", [(X0, Y1, 0), (wx0, Y1, 0), (wx0, Y1, H), (X0, Y1, H)], wall_mat)
    quad("WallB2", [(wx1, Y1, 0), (X1, Y1, 0), (X1, Y1, H), (wx1, Y1, H)], wall_mat)
    quad("WallB3", [(wx0, Y1, 0), (wx1, Y1, 0), (wx1, Y1, wz0), (wx0, Y1, wz0)], wall_mat)
    quad("WallB4", [(wx0, Y1, wz1), (wx1, Y1, wz1), (wx1, Y1, H), (wx0, Y1, H)], wall_mat)
    quad("RevL", [(wx0, Y1, wz0), (wx0, Y1 + T, wz0), (wx0, Y1 + T, wz1), (wx0, Y1, wz1)], wall_mat)
    quad("RevR", [(wx1, Y1 + T, wz0), (wx1, Y1, wz0), (wx1, Y1, wz1), (wx1, Y1 + T, wz1)], wall_mat)
    quad("RevT", [(wx0, Y1, wz1), (wx0, Y1 + T, wz1), (wx1, Y1 + T, wz1), (wx1, Y1, wz1)], wall_mat)
    box("Sill", ((wx0 + wx1) / 2, Y1 + T / 2 - 0.03, wz0 - 0.03), (wx1 - wx0 + 0.08, T + 0.1, 0.06), M_BEAM)
    # lead-light window frame (open casement swung inward) + wooden shutters folded back on the wall
    fw = (wx1 - wx0) / 2
    box("WinMid", ((wx0 + wx1) / 2, Y1 + T - 0.03, (wz0 + wz1) / 2), (0.05, 0.06, wz1 - wz0), M_TIMBER)
    box("WinBar", ((wx0 + wx1) / 2, Y1 + T - 0.03, (wz0 + wz1) / 2 + 0.05), (wx1 - wx0, 0.05, 0.04), M_TIMBER)
    for s, x in ((-1, wx0), (1, wx1)):
        box("Shutter", (x + s * (fw / 2 + 0.03), Y1 - 0.03, (wz0 + wz1) / 2), (fw, 0.035, wz1 - wz0 + 0.04), M_DOOR)
        for k in (0.25, 0.75):
            box("ShutHinge", (x + s * 0.06, Y1 - 0.055, wz0 + (wz1 - wz0) * k), (0.12, 0.01, 0.025), M_IRON, 0)
    if beams:
        n = int((X1 - X0) / 0.75)
        for i in range(1, n):
            x = X0 + (X1 - X0) * i / n
            box("Beam", (x, (Y0 + Y1) / 2, H - 0.09), (0.15, Y1 - Y0, 0.18), M_TIMBER)
        box("WallPlate", ((X0 + X1) / 2, Y1 - 0.07, H - 0.1), (X1 - X0, 0.14, 0.2), M_TIMBER)
        box("WallPlateF", ((X0 + X1) / 2, Y0 + 0.07, H - 0.1), (X1 - X0, 0.14, 0.2), M_TIMBER)
        for x in (X0 + 0.08, X1 - 0.08):
            for y in (Y0 + 0.08, Y1 - 0.08):
                box("Post", (x, y, H / 2), (0.16, 0.16, H), M_TIMBER)
    # stone footing band along the walls (rough stone under the plaster)
    for nm, c, s in (("FootL", (X0 + 0.02, (Y0 + Y1) / 2, 0.13), (0.06, Y1 - Y0, 0.26)), ("FootR", (X1 - 0.02, (Y0 + Y1) / 2, 0.13), (0.06, Y1 - Y0, 0.26)),
                     ("FootB", ((X0 + X1) / 2, Y1 - 0.02, 0.13), (X1 - X0, 0.06, 0.26)), ("FootF", ((X0 + X1) / 2, Y0 + 0.02, 0.13), (X1 - X0, 0.06, 0.26))):
        box(nm, c, s, M_STONE, 0.1)

# ================================================================ houses (for the square and the window views)
def house(loc, rot_deg, w, d, floors, seed, roof="slate", upper=None, door=True):
    """Half-timbered town house, front face toward local -y. Built around a root empty."""
    r = random.Random(seed)
    root = link(bpy.data.objects.new("House", None)); root.location = loc; root.rotation_euler = (0, 0, math.radians(rot_deg))
    G = 2.8; U = 2.5; J = 0.25                                    # ground storey, upper storey, jetty overhang
    up = upper or r.choice([M_HPLASTER, M_HPLASTER, M_YPLASTER])
    box("Ground", (0, 0, G / 2), (w, d, G), M_STONE, 0.05, root)
    top = G + U * floors
    box("Upper", (0, -J / 2, (G + top) / 2), (w + 0.1, d + J, top - G), up, 0.03, root)
    fy = -d / 2 - J - 0.035                                       # front face of the jettied storeys
    tm = M_TIMBER
    box("Sill", (0, fy + 0.02, G + 0.09), (w + 0.16, 0.16, 0.18), tm, 0.1, root)
    for k in range(floors):
        z0 = G + U * k
        box("Rail", (0, fy, z0 + U - 0.06), (w + 0.12, 0.08, 0.14), tm, 0.1, root)
        box("MidRail", (0, fy, z0 + 0.8), (w + 0.12, 0.06, 0.1), tm, 0.1, root)
        n = max(3, int(w / 0.9))
        for i in range(n + 1):
            x = -w / 2 + 0.06 + (w - 0.12) * i / n
            box("Stud", (x, fy, z0 + U / 2), (0.13, 0.07, U), tm, 0.1, root)
        for s in (-1, 1):                                          # corner braces
            x = s * (w / 2 - 0.55); a = math.atan2(U * 0.7, 0.9) * -s
            box("Brace", (x, fy - 0.005, z0 + U * 0.45), (0.11, 0.06, 1.25), tm, 0.1, root, Matrix.Rotation(a, 3, "Y"))
        nw = max(2, int(w / 1.6))
        for i in range(nw):
            x = -w / 2 + w * (i + 0.5) / nw
            box("Win", (x, fy - 0.01, z0 + 1.35), (0.55, 0.06, 0.8), M_GLASS, 0.1, root)
            box("WinFrame", (x, fy - 0.03, z0 + 1.35), (0.07, 0.05, 0.8), tm, 0.1, root)
            box("WinSill", (x, fy - 0.06, z0 + 0.92), (0.7, 0.12, 0.06), tm, 0.1, root)
            if r.random() < 0.5:
                for s in (-1, 1):
                    box("Shut", (x + s * 0.47, fy - 0.03, z0 + 1.35), (0.36, 0.04, 0.82), M_DOOR, 0.1, root)
    # gable roof, ridge along y (gable faces the square)
    ov = 0.35; rh = w * 0.62; z0 = top; y0 = -d / 2 - J - ov; y1 = d / 2 + ov; hw = w / 2 + ov
    rm = M_SLATE if roof == "slate" else M_THATCH
    th = 0.12
    for s in (-1, 1):
        mesh("Roof", [(s * hw, y0, z0 - 0.25), (0, y0, z0 + rh), (0, y1, z0 + rh), (s * hw, y1, z0 - 0.25),
                      (s * hw, y0, z0 - 0.25 + th), (0, y0, z0 + rh + th), (0, y1, z0 + rh + th), (s * hw, y1, z0 - 0.25 + th)],
             [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4)], rm, root)
    gy = -d / 2 - J - 0.01
    mesh("Gable", [(-w / 2 - 0.05, gy, z0), (w / 2 + 0.05, gy, z0), (0, gy, z0 + rh - 0.05)], [(0, 1, 2)], up, root)
    mesh("GableB", [(w / 2, d / 2, z0), (-w / 2, d / 2, z0), (0, d / 2, z0 + rh - 0.05)], [(0, 1, 2)], up, root)
    box("GablePost", (0, gy - 0.03, z0 + rh * 0.45), (0.13, 0.07, rh * 0.9), tm, 0.1, root)
    box("GableBeam", (0, gy - 0.03, z0 + 0.06), (w, 0.08, 0.13), tm, 0.1, root)
    box("GableWin", (0, gy - 0.02, z0 + rh * 0.38), (0.4, 0.06, 0.55), M_GLASS, 0.1, root)
    if r.random() < 0.6:
        box("Chimney", (r.uniform(-0.3, 0.3) * w, r.uniform(0, 0.4) * d, z0 + rh * 0.8), (0.5, 0.5, rh * 0.9), M_BLOCKS, 0.05, root)
    # ground floor: door + shop window / shutter
    fy0 = -d / 2 - 0.02
    if door:
        dx = r.uniform(-0.25, 0.25) * w
        box("Door", (dx, fy0, 1.05), (1.0, 0.08, 2.1), M_DOOR, 0.05, root)
        box("DoorLintel", (dx, fy0 - 0.03, 2.16), (1.3, 0.12, 0.16), tm, 0.1, root)
        for s in (-1, 1): box("DoorJamb", (dx + s * 0.56, fy0 - 0.02, 1.05), (0.12, 0.1, 2.15), tm, 0.1, root)
        box("DoorRing", (dx + 0.3, fy0 - 0.06, 1.05), (0.07, 0.02, 0.07), M_IRON, 0, root)
        wx = dx + (1.4 if dx < 0 else -1.4)
        if abs(wx) < w / 2 - 0.5:
            box("ShopWin", (wx, fy0, 1.45), (0.9, 0.06, 0.8), M_GLASS, 0.1, root)
            box("ShopShutter", (wx, fy0 - 0.2, 0.98), (0.95, 0.4, 0.05), M_DOOR, 0.1, root)
            box("ShopFrame", (wx, fy0 - 0.03, 1.88), (1.05, 0.08, 0.1), tm, 0.1, root)
    return root

# ================================================================ world: sky + sun
w = sc.world.node_tree; wn = w.nodes; bg = wn.get("Background")
try:
    sky = wn.new("ShaderNodeTexSky")
    for t in ("NISHITA", "MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "HOSEK_WILKIE"):
        try: sky.sky_type = t; break
        except Exception: pass
    for attr, val in (("sun_elevation", math.radians(28)), ("sun_rotation", math.radians(200)), ("altitude", 300.0), ("air_density", 1.0), ("dust_density", 1.5)):
        try: setattr(sky, attr, val)
        except Exception: pass
    w.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
except Exception as e:
    print("sky fallback", e); bg.inputs["Color"].default_value = (0.55, 0.7, 0.95, 1); bg.inputs["Strength"].default_value = 0.8
sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.energy = 4.0; sun_d.color = (1.0, 0.9, 0.75); sun_d.angle = math.radians(1.5)
sun = link(bpy.data.objects.new("Sun", sun_d)); sun.rotation_euler = (math.radians(-62), 0, math.radians(200))
sun.rotation_euler = (math.radians(55), 0, math.radians(160))

# ================================================================ BEDROOM (x -2.2..2.2, y -2.0..1.8)
BX0, BX1, BY0, BY1, BH = -2.2, 2.2, -2.0, 1.8, 2.5
room(0, BX0, BX1, BY0, BY1, BH, (0.25, 1.05, 1.05, 1.85), M_PLASTER)
bed = place("GothicBed_01", (-1.35, 0.72, 0), 0, 1.0, "Bed")          # head against the back wall
# wool blanket over the lower half of the mattress, at the height measured by a ray down onto the bed
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
hit = sc.ray_cast(dg, Vector((-1.35, 0.2, 2.0)), Vector((0, 0, -1)))
MT = hit[1].z if hit[0] else 0.6; print("MATTRESS TOP", MT, hit[4].name if hit[0] else None)
quilt = box("Quilt", (-1.35, 0.05, MT + 0.025), (1.16, 1.05, 0.05), M_WOOL, 0.4)
quilt.modifiers.new("sd", "SUBSURF").levels = 2
for s_ in (-1, 1):
    side = box("QuiltSide", (-1.35 + s_ * 0.59, 0.05, MT - 0.08), (0.04, 1.05, 0.22), M_WOOL, 0.4); side.modifiers.new("sd", "SUBSURF").levels = 2
place("treasure_chest", (-1.35, -0.62, 0), 180, 0.85, "Chest")
place("wooden_stool_01", (-0.25, 1.35, 0), 15, 1.0, "BedStool")
place("wooden_candlestick", (-0.25, 1.35, 0.437), 0, 1.0, "Candlestick")
CANDLE = candle((-0.25, 1.35, 0.437 + 0.10))
place("wicker_basket_01", (0.15, 1.55, 0), 20, 1.0)
place("wooden_bucket_01", (1.85, 1.45, 0), 0, 0.9)
place("wooden_broom", (2.1, -1.2, 0.12), 90, 1.0)
clay(place("jug_01", (-0.18, 1.42, 0.437), 140, 0.7))
# clothes on wall pegs + the calendar by the window
for i, (col, wd) in enumerate((((0.30, 0.20, 0.12), 0.38), ((0.55, 0.50, 0.38), 0.32))):
    x = 1.55 + i * 0.4
    cyl("Peg", (x, BY1 - 0.06, 1.72), 0.015, 0.12, M_TIMBER, 8, rot=Matrix.Rotation(math.pi / 2, 3, "X"))
    c = box("HangCloth", (x, BY1 - 0.07, 1.42), (wd, 0.05, 0.6), plain(f"Cloth{i}", col, 0.95), 0.45)
    c.modifiers.new("sd", "SUBSURF").levels = 2
box("PegRail", (1.75, BY1 - 0.02, 1.72), (0.9, 0.03, 0.08), M_TIMBER)
CAL = picture("Calendar", os.path.join(TEX, "cal_before.png"), (-0.44, BY1 - 0.012, 1.82), 0.42, 0.56)
box("CalNail", (-0.44, BY1 - 0.02, 2.13), (0.012, 0.02, 0.012), M_IRON, 0)
# straw on the floor near the door, small rug
# window view: a lane with two cottages and grass
quad("Lane", [(-40, BY1 + 0.35, -0.02), (40, BY1 + 0.35, -0.02), (40, BY1 + 80, -0.02), (-40, BY1 + 80, -0.02)], M_COBBLE)
x_ = -14.0; k_ = 0
while x_ < 16:
    wd_ = rnd.uniform(4.2, 5.4); house((x_ + wd_ / 2, BY1 + 9.0, 0), 0, wd_, 6.0, rnd.choice([1, 2, 2]), 11 + k_, rnd.choice(["slate", "thatch"])); x_ += wd_ + 0.05; k_ += 1
# lights: window daylight + soft bounce
area("BedWinFill", (0.65, BY1 - 0.15, 1.5), (0.0, -0.5, 0.8), 0.8, 120, (0.86, 0.92, 1.0))
area("BedFill", (0.5, -1.7, 2.3), (-0.6, 0.6, 0.6), 2.0, 70, (1.0, 0.92, 0.82))

# ================================================================ KITCHEN (x 10..14) with hearth on the back wall
KX = 12.0; KX0, KX1, KY0, KY1, KH = -2.2, 2.2, -2.0, 1.8, 2.6
room(KX, KX0, KX1, KY0, KY1, KH, (1.25, 1.9, 1.2, 1.9), M_PLASTER)
# hearth: stone cheeks, oak lintel, hood up to the ceiling, soot back, fire on a raised stone hearth
HX = KX - 0.4; HY = KY1
box("HearthBack", (HX, HY - 0.04, 0.9), (1.5, 0.08, 1.8), M_SOOT, 0)
for s in (-1, 1): box("Cheek", (HX + s * 0.85, HY - 0.32, 0.65), (0.3, 0.64, 1.3), M_BLOCKS, 0.05)
box("Lintel", (HX, HY - 0.36, 1.38), (2.05, 0.4, 0.22), M_TIMBER, 0.1)
box("Hood", (HX, HY - 0.3, 1.98), (1.9, 0.6, 1.0), M_BLOCKS, 0.03)
box("HearthStone", (HX, HY - 0.45, 0.08), (1.5, 0.9, 0.16), M_BLOCKS, 0.05)
box("Mantel", (HX, HY - 0.6, 1.52), (2.15, 0.22, 0.06), M_TIMBER, 0.1)
for i, (dx, rz) in enumerate(((-0.12, 20), (0.1, -15), (0.0, 80))):
    cyl("Log", (HX + dx, HY - 0.42, 0.22 + 0.05 * (i == 2)), 0.06, 0.6, M_LOG, 12, rot=Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.pi / 2, 3, "Y"))
for i in range(9):
    fx = HX + rnd.uniform(-0.25, 0.25); fh = rnd.uniform(0.18, 0.38)
    flame(f"Fire{i}", (fx, HY - 0.42 + rnd.uniform(-0.08, 0.08), 0.24), fh)
for i in range(14):
    sphere("Ember", (HX + rnd.uniform(-0.35, 0.35), HY - 0.42 + rnd.uniform(-0.15, 0.15), 0.17), (0.03, 0.03, 0.015), M_EMBER)
FIRE = point("FireLight", (HX, HY - 0.6, 0.5), 260, (1.0, 0.5, 0.18), 0.25)
# cauldron on an iron crane chain
cy = HY - 0.42
cauldron = sphere("Cauldron", (HX, cy, 0.62), (0.22, 0.22, 0.18), M_IRON)
cyl("CauldronRim", (HX, cy, 0.76), 0.19, 0.04, M_IRON, 24)
cyl("Chain", (HX, cy, 1.05), 0.01, 0.55, M_IRON, 6)
cyl("Crane", (HX - 0.3, cy, 1.32), 0.015, 0.6, M_IRON, 6, rot=Matrix.Rotation(math.pi / 2, 3, "Y"))
# things on the mantel + walls
place("ceramic_pot", (HX - 0.75, HY - 0.6, 1.55), 0, 0.5)
place("carved_wooden_plate", (HX + 0.5, HY - 0.56, 1.55), 0, 1.0).rotation_euler = (math.radians(75), 0, 0)
place("wooden_bowl_02", (HX + 0.85, HY - 0.6, 1.55), 0, 1.0)
CANDLE2 = candle((HX + 0.15, HY - 0.62, 1.55), "MantelCandle")
# table with food
TBX, TBY = KX + 0.4, -0.35
TT = 0.78
box("TableTop", (TBX, TBY, TT - 0.03), (1.7, 0.78, 0.06), M_BEAM, 0.15)
for s_ in (-1, 1):
    box("TrestleLeg", (TBX + s_ * 0.62, TBY, (TT - 0.06) / 2), (0.08, 0.12, TT - 0.06), M_BEAM, 0.1)
    box("TrestleFoot", (TBX + s_ * 0.62, TBY, 0.04), (0.1, 0.7, 0.08), M_BEAM, 0.1)
    box("TrestleHead", (TBX + s_ * 0.62, TBY, TT - 0.1), (0.1, 0.66, 0.06), M_BEAM, 0.1)
box("Stretcher", (TBX, TBY, 0.25), (1.24, 0.06, 0.08), M_BEAM, 0.1)
box("BenchTop", (TBX, TBY - 0.62, 0.44), (1.5, 0.28, 0.05), M_BEAM, 0.15)
for s_ in (-1, 1): box("BenchLeg", (TBX + s_ * 0.6, TBY - 0.62, 0.21), (0.06, 0.24, 0.42), M_BEAM, 0.1)
place("wooden_bowl_01", (TBX - 0.3, TBY + 0.05, TT), 0, 1.0)
for i in range(4): sphere("Apple", (TBX - 0.3 + rnd.uniform(-0.06, 0.06), TBY + 0.05 + rnd.uniform(-0.06, 0.06), TT + 0.06), (0.035,) * 3, M_APPLE)
clay(place("jug_01", (TBX + 0.35, TBY + 0.12, TT), 30, 1.0))
place("wooden_cutting_board", (TBX + 0.05, TBY - 0.1, TT), 10, 1.0)
bread = sphere("Bread", (TBX + 0.05, TBY - 0.1, TT + 0.07), (0.13, 0.08, 0.06), M_BREAD)
place("wooden_spoon", (TBX - 0.05, TBY + 0.15, TT + 0.01), 70, 1.0)
place("wooden_bowl_02", (TBX + 0.45, TBY - 0.12, TT), 0, 1.0)
place("wooden_stool_02", (KX - 1.5, -0.2, 0), 40, 1.3)
place("wooden_bucket_02", (KX - 1.65, 1.2, 0), 0, 0.8)
place("wooden_crate_02", (KX + 1.8, 0.9, 0), 0, 0.8)
place("wicker_basket_01", (KX + 1.8, 0.9, 0.37), 15, 1.0)
place("wooden_axe", (KX - 1.2, KY1 - 0.15, 0.22), 0, 1.0).rotation_euler = (math.radians(-12), 0, 0)
for i in range(6): cyl("Firewood", (KX - 1.25 + (i % 3) * 0.11, KY1 - 0.35, 0.06 + (i // 3) * 0.1), 0.05, 0.5, M_LOG, 10, rot=Matrix.Rotation(math.pi / 2, 3, "X"))
lan = place("wooden_lantern_01", (KX + 1.75, 1.0, 1.55), 0, 0.8)
box("LanternShelf", (KX + 1.75, 1.0, 1.52), (0.3, 0.3, 0.04), M_TIMBER, 0.1)
# shelf with pots on the left wall
box("Shelf", (KX + KX0 + 0.15, 0.3, 1.55), (0.28, 1.4, 0.04), M_TIMBER)
for i in range(4): place(["ceramic_pot", "wooden_bowl_02", "jug_01", "wooden_bowl_01"][i], (KX + KX0 + 0.15, -0.2 + i * 0.32, 1.57), 90, [0.35, 1.0, 0.7, 0.6][i])
area("KitWinFill", (KX + 1.55, KY1 - 0.15, 1.5), (KX + 0.5, -0.5, 0.8), 0.7, 90, (0.86, 0.92, 1.0))
area("KitFill", (KX + 0.5, -1.7, 2.4), (KX - 0.4, 0.8, 0.6), 2.0, 110, (1.0, 0.9, 0.78))
house((KX + 2.0, KY1 + 7.0, 0), 185, 4.6, 5.0, 1, 21, "thatch")
quad("KLane", [(KX - 6, KY1 + 0.35, -0.02), (KX + 8, KY1 + 0.35, -0.02), (KX + 8, KY1 + 30, -0.02), (KX - 6, KY1 + 30, -0.02)], M_COBBLE)

# ================================================================ TOWN SQUARE (centre x = 40)
SX = 40.0
quad("Square", [(SX - 30, -30, 0), (SX + 30, -30, 0), (SX + 30, 30, 0), (SX - 30, 30, 0)], M_COBBLE)
seed = 100
def row(x0, x1, y, rot, depth=8.0):
    global seed
    x = x0
    while x < x1 - 2.5:
        wd = rnd.uniform(4.0, 5.6); fl = rnd.choice([1, 2, 2, 3])
        if rot == 0: house((x + wd / 2, y, 0), 180, wd, depth, fl, seed, rnd.choice(["slate", "slate", "thatch"]))
        else: house((x + wd / 2, y, 0), rot, wd, depth, fl, seed, rnd.choice(["slate", "slate", "thatch"]))
        seed += 1; x += wd + rnd.uniform(0.0, 0.15)
# back row faces -y (toward camera), side rows face the centre
def row_at(points, rot):
    global seed
    for (cx, cy, wd) in points:
        house((cx, cy, 0), rot, wd, 8.0, rnd.choice([1, 2, 2, 3]), seed, rnd.choice(["slate", "slate", "thatch"])); seed += 1
xs = []; x = SX - 13
while x < SX + 13:
    wd = rnd.uniform(4.0, 5.4); xs.append((x + wd / 2, 13.0, wd)); x += wd + 0.05
row_at([p for p in xs if abs(p[0] - (SX + 3)) > 3.2], 0)                 # gap for the church
ys = []; y = -14
while y < 11:
    wd = rnd.uniform(4.0, 5.4); ys.append((y + wd / 2, wd)); y += wd + 0.05
row_at([(SX - 13, yy, wd) for yy, wd in ys], 90)
row_at([(SX + 13, yy, wd) for yy, wd in ys], -90)
xs2 = []; x = SX - 13
while x < SX + 13:
    wd = rnd.uniform(4.0, 5.4); xs2.append((x + wd / 2, -17.0, wd)); x += wd + 0.05
row_at(xs2, 180)
xs3 = []; x = SX - 20
while x < SX + 20:
    wd = rnd.uniform(4.5, 6.0); xs3.append((x + wd / 2, 23.0, wd)); x += wd + 0.05
for (cx, cy, wd) in xs3: house((cx, cy, 0), 0, wd, 8.0, 3, seed, "slate"); seed += 1
# church tower in the gap of the back row
CT = (SX + 3, 15.0)
box("Tower", (CT[0], CT[1], 9), (5.5, 5.5, 18), M_STONE, 0.02)
box("TowerBand", (CT[0], CT[1], 12.5), (5.8, 5.8, 0.35), M_BLOCKS, 0.02)
mesh("Spire", [(CT[0] - 3, CT[1] - 3, 18), (CT[0] + 3, CT[1] - 3, 18), (CT[0] + 3, CT[1] + 3, 18), (CT[0] - 3, CT[1] + 3, 18), (CT[0], CT[1], 27)],
     [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], M_SLATE)
cyl("Cross", (CT[0], CT[1], 27.6), 0.06, 1.2, M_IRON, 6); box("CrossBar", (CT[0], CT[1], 27.8), (0.7, 0.08, 0.08), M_IRON, 0)
for z in (14.5, 8.0):
    box("Belfry", (CT[0], CT[1] - 2.77, z), (1.0, 0.1, 1.8), M_GLASS, 0.05)
    mesh("BelfryArch", [(CT[0] - 0.5, CT[1] - 2.8, z + 0.9), (CT[0] + 0.5, CT[1] - 2.8, z + 0.9), (CT[0], CT[1] - 2.8, z + 1.35)], [(0, 1, 2)], M_GLASS)
place("large_castle_door", (CT[0], CT[1] - 2.75, 0), 0, 1.0, "ChurchDoor")
# clock face on the tower
clock = cyl("Clock", (CT[0], CT[1] - 2.8, 11.0), 1.0, 0.08, plain("ClockFace", (0.85, 0.80, 0.65), 0.6), 32, rot=Matrix.Rotation(math.pi / 2, 3, "X"))
cyl("ClockRim", (CT[0], CT[1] - 2.79, 11.0), 1.08, 0.06, plain("Gold", (0.8, 0.6, 0.25), 0.3, metal=1.0), 32, rot=Matrix.Rotation(math.pi / 2, 3, "X"))
for a in (0.0, 1.9):
    box("Hand", (CT[0] + 0.35 * math.sin(a), CT[1] - 2.86, 11.0 + 0.35 * math.cos(a)), (0.06, 0.02, 0.7), M_IRON, 0, rot=Matrix.Rotation(-a, 3, "Y"))
# well in the middle
WX, WY = SX - 3.5, 3.0
cyl("WellWall", (WX, WY, 0.45), 0.85, 0.9, M_BLOCKS, 28)
cyl("WellWater", (WX, WY, 0.85), 0.7, 0.02, plain("Water", (0.02, 0.04, 0.05), 0.05), 28)
for s in (-1, 1): box("WellPost", (WX + s * 0.75, WY, 1.4), (0.14, 0.14, 1.9), M_TIMBER, 0.1)
box("WellBeam", (WX, WY, 2.3), (1.7, 0.14, 0.14), M_TIMBER, 0.1)
for s in (-1, 1):
    mesh("WellRoof", [(WX - 1.1, WY, 2.95), (WX + 1.1, WY, 2.95), (WX + 1.1, WY + s * 0.9, 2.3), (WX - 1.1, WY + s * 0.9, 2.3)], [(0, 1, 2, 3)], M_THATCH)
place("wooden_bucket_01", (WX + 0.3, WY - 0.0, 0.9), 0, 0.7)
# market stall on the left
MX, MY = SX - 8.5, 1.5
place("WoodenTable_03", (MX, MY, 0), 90, 1.2, "StallTable")
for s in (-1, 1):
    for t in (-1, 1): box("StallPost", (MX + s * 0.6, MY + t * 0.9, 1.2), (0.08, 0.08, 2.4), M_TIMBER, 0.1)
for i in range(6):
    box("Awn", (MX, MY - 1.0 + i * 0.4, 2.45 - abs(i - 2.5) * 0.02), (1.6, 0.4, 0.03), M_AWN if i % 2 == 0 else M_AWN2, 0)
place("wooden_crate_01", (MX + 0.1, MY - 0.4, 1.0), 90, 0.7)
place("wicker_basket_01", (MX, MY + 0.45, 1.0), 0, 1.0)
for i in range(10): sphere("StallApple", (MX + 0.1 + rnd.uniform(-0.25, 0.25), MY - 0.4 + rnd.uniform(-0.12, 0.12), 1.27), (0.04,) * 3, M_APPLE)
for i in range(6): sphere("StallOnion", (MX + rnd.uniform(-0.1, 0.1), MY + 0.45 + rnd.uniform(-0.1, 0.1), 1.08), (0.04, 0.04, 0.045), M_ONION)
# barrels, crates, buckets along the house fronts
b = place("wooden_barrels_01", (SX + 9.0, 4.0, 0), 0, 1.0, "Barrels", keep=["barrel01"])
b2 = place("wooden_barrels_01", (SX + 9.6, 5.1, 0), 40, 1.0, "Barrels2", keep=["barrel02"])
place("wooden_crate_02", (SX + 9.3, 1.8, 0), 90, 1.0)
place("wooden_crate_01", (SX + 9.3, 1.8, 0.46), 80, 1.0)
place("wooden_bucket_02", (SX - 9.5, -4.0, 0), 0, 1.0)
CRATE_CRIER = place("wooden_crate_02", (SX, -1.0, 0), 0, 1.0, "CrierCrate")   # the crier stands up on this
area("SqFill", (SX, -10, 6), (SX, 3, 1.5), 8.0, 900, (0.85, 0.9, 1.0))

# ================================================================ POPE'S STUDY (x = -14): red walls, oak panelling, desk with the new calendar papers
PX = -14.0; PX0, PX1, PY0, PY1, PH = -2.5, 2.5, -2.2, 2.0, 3.2
M_DAMASK = tex_mat("Damask", "white_rough_plaster", 0.5, tint=(0.50, 0.07, 0.06), bump=0.35)
M_GOLD = plain("PGold", (0.85, 0.62, 0.25), 0.28, metal=1.0)
M_PAPER = plain("Paper", (0.90, 0.85, 0.72), 0.8)
M_VELVET = plain("Velvet", (0.40, 0.03, 0.03), 0.9)
room(PX, PX0, PX1, PY0, PY1, PH, (-1.9, -0.9, 1.0, 2.6), M_DAMASK, beams=False)
for i in range(7):                                                    # coffered ceiling beams
    box("PCoffer", (PX + PX0 + 0.6 + i * 0.65, 0, PH - 0.08), (0.12, PY1 - PY0, 0.16), M_TIMBER)
box("PCornice", (PX, PY1 - 0.06, PH - 0.2), (PX1 - PX0, 0.12, 0.14), M_GOLD, 0.1)
for nm, c, s in (("PanelB", (PX, PY1 - 0.03, 0.55), (PX1 - PX0, 0.06, 1.1)), ("PanelL", (PX + PX0 + 0.03, 0, 0.55), (0.06, PY1 - PY0, 1.1)),
                 ("PanelR", (PX + PX1 - 0.03, 0, 0.55), (0.06, PY1 - PY0, 1.1))):
    box(nm, c, s, M_BEAM, 0.05)
box("PanelRail", (PX, PY1 - 0.07, 1.12), (PX1 - PX0, 0.08, 0.06), M_GOLD, 0.1)
# bookshelf on the back wall (right) full of coloured spines
SHX = PX + 1.2
box("ShelfCase", (SHX, PY1 - 0.2, 1.25), (1.8, 0.4, 2.5), M_TIMBER, 0.05)
for k in range(5):
    z = 0.25 + k * 0.48
    box("ShelfBoard", (SHX, PY1 - 0.42, z), (1.7, 0.04, 0.03), M_BEAM, 0)
    x = SHX - 0.8
    while x < SHX + 0.78:
        bw = rnd.uniform(0.04, 0.08); bh = rnd.uniform(0.28, 0.4)
        col = rnd.choice([(0.25, 0.06, 0.04), (0.12, 0.07, 0.04), (0.20, 0.13, 0.07), (0.30, 0.20, 0.10), (0.10, 0.09, 0.07), (0.07, 0.10, 0.07)])
        box("Book", (x + bw / 2, PY1 - 0.45, z + 0.015 + bh / 2), (bw, 0.035, bh), plain("BookC", col, 0.7), 0.1)
        x += bw + 0.004
# painting in a gold frame on the left wall
box("Frame", (PX + PX0 + 0.04, 0.2, 2.05), (0.06, 1.3, 1.0), M_GOLD, 0.1)
box("Canvas", (PX + PX0 + 0.075, 0.2, 2.05), (0.02, 1.12, 0.84), plain("Canvas", (0.12, 0.10, 0.08), 0.6), 0)
# desk, chair, papers, quill, inkpot, candlesticks, seal, globe
DX, DY = PX, 0.35
box("DeskTop", (DX, DY, 0.79), (1.7, 0.85, 0.06), M_BEAM, 0.1)
box("DeskBody", (DX, DY + 0.05, 0.4), (1.6, 0.72, 0.74), M_TIMBER, 0.03)
box("DeskTrim", (DX, DY - 0.32, 0.74), (1.62, 0.04, 0.05), M_GOLD, 0.1)
for s in (-1, 1): box("DeskPanel", (DX + s * 0.45, DY - 0.32, 0.4), (0.55, 0.02, 0.5), M_BEAM, 0.1)
box("ChairBack", (DX, DY + 1.25, 0.95), (0.62, 0.08, 1.9), M_VELVET, 0.1)
box("ChairFrame", (DX, DY + 1.29, 0.95), (0.7, 0.06, 1.98), M_GOLD, 0.05)
box("Blotter", (DX, DY - 0.05, 0.825), (0.8, 0.5, 0.01), plain("Leather", (0.22, 0.08, 0.05), 0.5), 0)
PAPER = picture("DeskCalendar", os.path.join(TEX, "cal_after.png"), (DX, DY - 0.05, 0.832), 0.36, 0.48, "-y")

for v in PAPER.data.vertices:                                       # lay it flat on the desk
    x, y, z = v.co.x, v.co.y, v.co.z; v.co = Vector((x, DY - 0.05 + (z - 0.832), 0.832))
for i in range(5): box("Papers", (DX - 0.55 + rnd.uniform(-0.03, 0.03), DY + 0.05, 0.825 + i * 0.006), (0.3, 0.4, 0.005), M_PAPER, 0, rot=Matrix.Rotation(rnd.uniform(-0.2, 0.2), 3, "Z"))
for s in (-1, 1): cyl("Scroll", (DX + 0.55, DY + 0.1 + s * 0.08, 0.86), 0.035, 0.38, M_PAPER, 12, rot=Matrix.Rotation(math.pi / 2, 3, "Y"))
cyl("Inkpot", (DX + 0.4, DY - 0.18, 0.86), 0.04, 0.07, plain("Ink", (0.02, 0.02, 0.03), 0.1, coat=1.0), 16)
quill = sphere("Quill", (DX + 0.43, DY - 0.15, 0.98), (0.012, 0.035, 0.16), plain("Feather", (0.92, 0.9, 0.85), 0.8))
quill.rotation_euler = (math.radians(-20), math.radians(15), 0)
for s in (-1, 1):
    cyl("CandleBase", (DX + s * 0.72, DY + 0.25, 0.84), 0.06, 0.03, M_GOLD, 16)
    cyl("CandleStem", (DX + s * 0.72, DY + 0.25, 0.97), 0.015, 0.25, M_GOLD, 12)
    candle((DX + s * 0.72, DY + 0.25, 1.09), f"PCandle{s}", 0.16)
sphere("Globe", (DX - 0.6, DY + 0.25, 1.0), (0.13, 0.13, 0.13), tex_mat("GlobeMap", "medieval_wall_01", 4.0, rough=0.4, tint=(0.75, 0.6, 0.35)))
cyl("GlobeStand", (DX - 0.6, DY + 0.25, 0.86), 0.05, 0.08, M_GOLD, 16)
box("Seal", (DX + 0.2, DY + 0.18, 0.84), (0.07, 0.07, 0.03), plain("WaxRed", (0.6, 0.02, 0.02), 0.3), 0.3)
# red carpet + gold window light
box("PCarpet", (PX, -0.2, 0.006), (2.6, 2.4, 0.012), tex_mat("Carpet", "medieval_wall_01", 3.0, rough=0.95, tint=(0.45, 0.05, 0.05), bump=0.2), 0.3)
area("PWinFill", (PX - 1.4, PY1 - 0.2, 1.8), (PX, -0.5, 1.2), 1.0, 160, (1.0, 0.92, 0.8))
area("PFill", (PX + 0.8, -1.9, 2.6), (PX, 0.6, 1.2), 2.0, 110, (1.0, 0.88, 0.75))
quad("PView", [(PX - 30, PY1 + 15, -5), (PX + 30, PY1 + 15, -5), (PX + 30, PY1 + 15, 25), (PX - 30, PY1 + 15, 25)], plain("PSky", (0.55, 0.7, 0.9), 1.0, emit=0.7))

# ================================================================ characters into the sets
def rig(n): return bpy.data.objects.get(n)
boy, mom, crier, pope = rig("Boy_rig"), rig("Mom_rig"), rig("Crier_rig"), rig("Pope_rig")
def put(o, loc, rz):
    if o: o.location = loc; o.rotation_euler = (0, 0, math.radians(rz))
put(boy, (0.35, -0.35, 0), 35)
put(mom, (KX - 0.5, -0.55, 0), 30)
put(crier, (SX, -1.0, 0.46), 0)
put(pope, (PX, DY + 0.86, 0), 0)                                     # behind his desk

# ================================================================ cameras / render
cam = bpy.data.objects["Cam"]; cam.data.dof.use_dof = False
def aim(loc, tgt, lens):
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
SHOTS = {
    "bed_wide":     ((1.7, -1.75, 1.45), (-0.6, 0.9, 0.95), 18),
    "bed_cal":      ((0.2, -0.4, 1.6), (-0.4, 1.8, 1.4), 26),
    "kitchen_wide": ((KX + 0.9, -1.85, 1.45), (KX - 0.45, 1.3, 0.75), 18),
    "square_wide":  ((SX + 2.5, -9.5, 1.7), (SX, 6.0, 3.5), 20),
    "pope_wide":    ((PX + 0.9, -1.9, 1.55), (PX, 0.8, 1.2), 22),
}
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Punchy"
except Exception: pass
sc.view_settings.exposure = 0.0
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
r.resolution_x = WIDTH; r.resolution_y = int(WIDTH * 16 / 9); r.resolution_percentage = 100
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, SAVE))
if OUT != "none":
    os.makedirs(os.path.join(HERE, OUT), exist_ok=True)
    for v in VIEWS:
        aim(*SHOTS[v]); r.filepath = os.path.join(HERE, OUT, v + ".png")
        bpy.ops.render.render(write_still=True); print("RENDERED", v)
