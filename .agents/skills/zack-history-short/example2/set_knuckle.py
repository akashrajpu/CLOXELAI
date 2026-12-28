# Sets for "The Man Who Cracked One Hand": 1930s kitchen (x=0), study (x=12), award stage (x=30).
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

# ================================================================ extra materials
M_WALLK = tex_mat("KitchenWall", "white_rough_plaster", 0.5, tint=(0.95, 0.90, 0.78), bump=0.4, wash=0.85)
M_WALLS = tex_mat("StudyWall", "yellow_plaster", 0.5, tint=(0.55, 0.62, 0.52), bump=0.3)
M_PAINT = plain("CupboardPaint", (0.32, 0.45, 0.40), 0.6)
M_CREAM = plain("CreamEnamel", (0.85, 0.80, 0.68), 0.35, coat=0.3)
M_CI = plain("CastIron", (0.03, 0.03, 0.03), 0.55, metal=0.6)
M_BRASS = plain("Brass", (0.70, 0.50, 0.20), 0.3, metal=1.0)
M_CURT = plain("CurtainCheck", (0.75, 0.70, 0.55), 0.9)
M_VELVET = plain("RedVelvet", (0.33, 0.02, 0.03), 0.75)
M_STAGEF = tex_mat("StageFloor", "old_wooden_floor_01", 0.25, rough=0.55, tint=(0.40, 0.26, 0.17), bump=0.7)
M_DARK = plain("DarkSeat", (0.05, 0.04, 0.04), 0.8)
M_GOLD = plain("Gold", (0.85, 0.62, 0.22), 0.25, metal=1.0)
M_BOOK = [plain(f"Book{i}", c, 0.7) for i, c in enumerate([(0.35, 0.06, 0.05), (0.08, 0.15, 0.30), (0.10, 0.22, 0.12), (0.45, 0.32, 0.15), (0.18, 0.10, 0.06), (0.55, 0.48, 0.38)])]
M_PAPER = plain("Paper", (0.90, 0.88, 0.82), 0.85)
M_LAMPG = plain("LampGreen", (0.05, 0.25, 0.14), 0.25, coat=0.8)
M_BULB = plain("Bulb", (1.0, 0.85, 0.6), 0.3, emit=25.0)
M_RUG = tex_mat("Rug", "medieval_wall_01", 1.5, rough=0.95, tint=(0.55, 0.12, 0.08), bump=0.2)
def fit(root, height=None, scale=None):
    bpy.context.view_layer.update()
    if scale: root.scale = (scale,) * 3
    return root
def books(x0, y, z, n, seed, axis="x", lean=0.0):
    r = random.Random(seed); x = x0
    for i in range(n):
        w = r.uniform(0.025, 0.05); h = r.uniform(0.2, 0.27); dpt = r.uniform(0.15, 0.2)
        c = (x + w / 2, y, z + h / 2) if axis == "x" else (y, x + w / 2, z + h / 2)
        s = (w, dpt, h) if axis == "x" else (dpt, w, h)
        box("Book", c, s, M_BOOK[r.randrange(len(M_BOOK))], 0.1); x += w + 0.003
def shelf(c, w, mat=M_BEAM):
    box("Shelf", c, (w, 0.24, 0.03), mat)
    for dx in (-w / 2 + 0.08, w / 2 - 0.08): box("Bracket", (c[0] + dx, c[1] + 0.05, c[2] - 0.08), (0.03, 0.14, 0.14), mat)
def wall_clock(c, name, normal="-y"):
    cyl(name, c, 0.16, 0.05, M_BEAM, 32, rot=Matrix.Rotation(math.radians(90), 3, "X"))
    cyl(name + "Face", (c[0], c[1] - 0.026, c[2]), 0.14, 0.004, M_PAPER, 32, rot=Matrix.Rotation(math.radians(90), 3, "X"))
    for i in range(12):
        a = i * math.pi / 6
        box("Tick", (c[0] + 0.12 * math.sin(a), c[1] - 0.03, c[2] + 0.12 * math.cos(a)), (0.008, 0.004, 0.022), M_CI, 0,
            rot=Matrix.Rotation(-a, 3, "Y"))
    box(name + "HandH", (c[0] + 0.03, c[1] - 0.032, c[2] + 0.02), (0.008, 0.003, 0.08), M_CI, 0, rot=Matrix.Rotation(math.radians(-55), 3, "Y"))
    box(name + "HandM", (c[0], c[1] - 0.034, c[2] + 0.05), (0.006, 0.003, 0.11), M_CI, 0)
def frame_pic(name, path, c, w, h, normal="-y"):
    picture(name, path, c, w, h, normal)
    x, y, z = c; t = 0.03
    if normal == "-y":
        for cc, s in (((x, y + 0.01, z + h / 2 + t / 2), (w + 2 * t, 0.025, t)), ((x, y + 0.01, z - h / 2 - t / 2), (w + 2 * t, 0.025, t)),
                      ((x - w / 2 - t / 2, y + 0.01, z), (t, 0.025, h)), ((x + w / 2 + t / 2, y + 0.01, z), (t, 0.025, h))):
            box(name + "Frame", cc, s, M_TIMBER, 0.1)
def curtain(name, x0, x1, y, z0, z1, mat, folds=9, depth=0.04, n=60):
    vs, fs = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; dy = depth * math.sin(i / n * folds * 2 * math.pi)
        vs += [(x, y + dy, z0), (x, y + dy, z1)]
        if i: fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    o = mesh(name, vs, fs, mat, smooth=True); o.modifiers.new("t", "SOLIDIFY").thickness = 0.01; return o

for n in ("Plane", "Plane.001", "Key", "Fill", "RimL", "RimR", "Catch"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)

# ================================================================ world + sun (window light)
w = sc.world.node_tree; wn = w.nodes; bg = wn.get("Background")
sky = wn.new("ShaderNodeTexSky")
try: sky.sky_type = "MULTIPLE_SCATTERING"
except Exception:
    try: sky.sky_type = "NISHITA"
    except Exception: pass
w.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.energy = 3.5; sun_d.color = (1.0, 0.88, 0.72); sun_d.angle = math.radians(2)
sun = link(bpy.data.objects.new("Sun", sun_d)); sun.rotation_euler = (math.radians(55), 0, math.radians(200))

# ================================================================ 1. KITCHEN, 1930s family home (x = 0)
KX = 0.0
room(KX, -2.2, 2.2, -2.0, 1.8, 2.6, (-0.55, 0.55, 1.0, 2.0), M_WALLK, beams=False)
curtain("CurtL", KX - 0.62, KX - 0.30, 1.76, 1.0, 2.05, M_CURT, 5, 0.025); curtain("CurtR", KX + 0.30, KX + 0.62, 1.76, 1.0, 2.05, M_CURT, 5, 0.025)
box("CurtRod", (KX, 1.74, 2.08), (1.4, 0.02, 0.02), M_BRASS, 0)
box("TableTop", (KX, 0.15, 0.74), (1.3, 0.8, 0.045), M_BEAM, 0.2)
box("TableApron", (KX, 0.15, 0.68), (1.18, 0.68, 0.08), M_TIMBER, 0.1)
for dx in (-0.58, 0.58):
    for dy in (-0.33, 0.33): box("TableLeg", (KX + dx, 0.15 + dy, 0.36), (0.06, 0.06, 0.72), M_TIMBER, 0.1)
for i, (x, y, rz) in enumerate(((KX - 0.05, -0.32, 0), (KX + 0.55, -0.30, 20), (KX + 0.75, 0.55, 80))):
    place("wooden_stool_01", (x, y, 0), rz, 1.05, name=f"Stool{i}")
TZ = 0.76
box("Cushion", (KX - 0.05, -0.32, 0.50), (0.36, 0.34, 0.09), plain("CushionRed", (0.45, 0.10, 0.07), 0.9), 0.35)
place("jug_01", (KX + 0.35, 0.25, TZ), 30, 0.8); clay(bpy.data.objects["P_jug_01"])
place("wooden_bowl_01", (KX - 0.3, 0.3, TZ), 0, 0.8)
place("wooden_cutting_board", (KX + 0.05, 0.32, TZ), 10, 0.9)
sphere("Bread", (KX + 0.05, 0.32, TZ + 0.07), (0.11, 0.06, 0.05), plain("BreadCrust", (0.55, 0.30, 0.10), 0.7))
place("wooden_spoon", (KX - 0.15, 0.05, TZ + 0.005), 70, 0.9)
cyl("Glass", (KX - 0.45, 0.05, TZ + 0.055), 0.03, 0.11, plain("Milk", (0.92, 0.92, 0.88), 0.2, coat=0.6), 20)
# iron stove with pipe on the left wall, cupboard + shelves on the right
box("Stove", (KX - 1.85, 0.6, 0.42), (0.6, 0.75, 0.84), M_CI, 0.05)
box("StoveTop", (KX - 1.85, 0.6, 0.86), (0.64, 0.8, 0.04), M_CREAM, 0.1)
cyl("StovePipe", (KX - 2.0, 0.85, 1.75), 0.07, 1.75, M_CI, 20)
place("brass_pot_02", (KX - 1.85, 0.45, 0.88), 0, 0.8)
box("Cupboard", (KX + 1.9, 0.6, 0.45), (0.5, 1.2, 0.9), M_PAINT, 0.05)
box("Counter", (KX + 1.9, 0.6, 0.92), (0.56, 1.26, 0.04), M_BEAM)
place("ceramic_pot", (KX + 1.9, 0.95, 0.94), 0, 0.45); clay(bpy.data.objects["P_ceramic_pot"])
place("wooden_bowl_01", (KX + 1.9, 0.3, 0.94), 0, 0.6, name="Bowl2")
shelf((KX + 1.0, 1.68, 1.65), 0.9)
for i, x in enumerate((0.7, 0.95, 1.2)): cyl(f"Jar{i}", (KX + x, 1.66, 1.74), 0.045, 0.15, plain(f"JarG{i}", (0.55, 0.62, 0.55), 0.1, coat=1.0), 16)
place("carved_wooden_plate", (KX + 1.38, 1.72, 1.80), 0, 0.9, name="ShelfPlate").rotation_euler = (math.radians(80), 0, 0)
place("wicker_basket_01", (KX - 1.1, 1.45, 0), 15, 0.9)
place("wooden_broom", (KX - 2.1, -1.6, 0.12), 0, 1.0).rotation_euler = (0, math.radians(-12), 0)
place("wooden_bucket_01", (KX - 1.5, -1.5, 0), 0, 0.8)
wall_clock((KX - 1.2, 1.78, 2.05), "KClock")
frame_pic("FamilyPhoto", os.path.join(TEX, "photo.png"), (KX + 1.0, 1.79, 1.25), 0.3, 0.4)
box("Rug", (KX, 0.15, 0.003), (1.8, 1.3, 0.006), M_RUG, 0)
# pendant lamp over the table
cyl("LampCord", (KX, 0.15, 2.35), 0.004, 0.5, M_CI, 6)
cyl("LampShade", (KX, 0.15, 2.05), 0.05, 0.16, M_CREAM, 32, r2=0.22)
sphere("LampBulb", (KX, 0.15, 1.98), (0.035, 0.035, 0.045), M_BULB)
K_LAMP = point("KLamp", (KX, 0.15, 1.93), 45, (1.0, 0.72, 0.42), 0.06)
K_WIN = area("KWin", (KX, 2.3, 1.6), (KX, 0.0, 0.8), 1.3, 220, (0.85, 0.92, 1.0))
K_FILL = area("KFill", (KX + 1.5, -1.6, 1.8), (KX, 0.1, 1.0), 1.5, 45, (1.0, 0.9, 0.8))
quad("KView", [(KX - 4, 5, -1), (KX + 4, 5, -1), (KX + 4, 5, 5), (KX - 4, 5, 5)], plain("KGarden", (0.45, 0.6, 0.4), 1.0, emit=1.2))

# ================================================================ 2. STUDY / doctor's office (x = 12)
SX = 12.0
room(SX, -2.0, 2.0, -1.8, 1.6, 2.7, (-0.7, 0.7, 0.95, 2.15), M_WALLS, beams=False)
DESK = fit(place("WoodenTable_03", (SX, 0.45, 0), 0, name="Desk"), scale=0.92)
DZ = 0.76
place("wooden_stool_01", (SX, 0.95, 0), 0, 1.08, name="DeskChair")
box("ChairBack", (SX, 1.17, 0.75), (0.42, 0.04, 0.5), M_TIMBER, 0.1)
# desk lamp (green banker's shade), papers, journal, books, mug, pen
cyl("DLampBase", (SX - 0.45, 0.55, DZ + 0.01), 0.07, 0.02, M_BRASS, 24)
cyl("DLampPole", (SX - 0.45, 0.55, DZ + 0.2), 0.008, 0.38, M_BRASS, 8)
cyl("DLampShade", (SX - 0.37, 0.48, DZ + 0.39), 0.035, 0.08, M_LAMPG, 24, r2=0.09, rot=Matrix.Rotation(math.radians(-25), 3, "X"))
sphere("DLampBulb", (SX - 0.36, 0.47, DZ + 0.355), (0.02, 0.02, 0.02), M_BULB)
S_LAMP = point("SLamp", (SX - 0.35, 0.45, DZ + 0.33), 22, (1.0, 0.78, 0.5), 0.04)
for i, (x, y, rz) in enumerate(((0.12, 0.35, 8), (0.18, 0.38, -4), (0.25, 0.33, 15))):
    box(f"Paper{i}", (SX + x, y, DZ + 0.002 + i * 0.001), (0.21, 0.29, 0.001), M_PAPER, 0, rot=Matrix.Rotation(math.radians(rz), 3, "Z"))
picture("JournalCover", os.path.join(TEX, "journal.png"), (SX - 0.1, 0.3, DZ + 0.012), 0.17, 0.24)
bpy.data.objects["JournalCover"].rotation_euler = (math.radians(-90), 0, 0)
jc = bpy.data.objects["JournalCover"]; jc.location = (0, 0, 0)
for v in jc.data.vertices: x, y, z = v.co; v.co = (x - (SX - 0.1), 0, 0) if False else (x, y, z)
jc.rotation_euler = (0, 0, 0)
for v in jc.data.vertices:                                       # lay it flat on the desk
    x, y, z = v.co; v.co = (x, 0.3 + (z - (DZ + 0.012)), DZ + 0.012)
box("JournalBody", (SX - 0.1, 0.3, DZ + 0.006), (0.17, 0.24, 0.01), M_PAPER, 0.1)
books(SX + 0.38, 0.55, DZ, 6, 3)
cyl("Mug", (SX + 0.42, 0.25, DZ + 0.05), 0.04, 0.1, M_CREAM, 20)
cyl("Pen", (SX + 0.05, 0.25, DZ + 0.006), 0.004, 0.14, M_CI, 8, rot=Matrix.Rotation(math.radians(90), 3, "Y") @ Matrix.Rotation(math.radians(30), 3, "X"))
# bookshelf along the right wall, diplomas on the back wall, plant, rug
for k, z in enumerate((0.35, 0.8, 1.25, 1.7)):
    box(f"BShelf{k}", (SX + 1.82, 0.4, z), (0.3, 1.4, 0.03), M_TIMBER)
    books(-0.25, SX + 1.82, z + 0.015, 22, 10 + k, axis="y")
box("BShelfSideA", (SX + 1.82, -0.31, 1.0), (0.3, 0.03, 2.0), M_TIMBER); box("BShelfSideB", (SX + 1.82, 1.11, 1.0), (0.3, 0.03, 2.0), M_TIMBER)
frame_pic("Diploma", os.path.join(TEX, "diploma.png"), (SX - 1.25, 1.59, 1.6), 0.5, 0.38)
frame_pic("Cert", os.path.join(TEX, "cert.png"), (SX + 1.15, 1.59, 1.6), 0.42, 0.32)
place("ceramic_pot", (SX - 1.6, 1.2, 0), 0, 0.55, name="PlantPot"); clay(bpy.data.objects["PlantPot"])
for i in range(14):
    a = i / 14 * 2 * math.pi
    cyl(f"Leaf{i}", (SX - 1.6 + 0.12 * math.cos(a), 1.2 + 0.12 * math.sin(a), 0.45), 0.02, 0.35, plain("LeafG", (0.10, 0.28, 0.08), 0.6), 6, r2=0.002,
        rot=Matrix.Rotation(math.radians(25), 3, "X") @ Matrix.Rotation(a, 3, "Z"))
box("SRug", (SX, 0.3, 0.003), (2.2, 1.6, 0.006), M_RUG, 0)
wall_clock((SX - 1.98 + 0.01, 0.2, 1.95), "SClock")
S_WIN = area("SWin", (SX, 2.2, 1.7), (SX, 0.5, 0.9), 1.6, 260, (0.88, 0.93, 1.0))
S_FILL = area("SFill", (SX - 1.2, -1.5, 1.9), (SX, 0.6, 1.0), 1.4, 40, (1.0, 0.88, 0.75))
quad("SView", [(SX - 5, 5, -1), (SX + 5, 5, -1), (SX + 5, 5, 6), (SX - 5, 5, 6)], plain("STrees", (0.35, 0.5, 0.42), 1.0, emit=1.0))

# ================================================================ 3. AWARD STAGE (x = 30): dark hall, red curtain, one spotlight
PX = 30.0; SZ = 0.0
box("StageFloor", (PX, 0.3, -0.05), (9.0, 5.0, 0.1), M_STAGEF, 0.02)
box("StageEdge", (PX, -2.22, -0.5), (9.0, 0.06, 0.9), M_TIMBER, 0.05)
curtain("BackCurtain", PX - 5, PX + 5, 2.6, 0.0, 6.0, M_VELVET, 34, 0.09, 260)
curtain("SideCurtL", PX - 4.4, PX - 3.4, -0.5, 0.0, 6.0, M_VELVET, 4, 0.08, 40)
curtain("SideCurtR", PX + 3.4, PX + 4.4, -0.5, 0.0, 6.0, M_VELVET, 4, 0.08, 40)
box("Valance", (PX, -0.6, 5.6), (9.0, 0.1, 0.9), M_VELVET, 0)
box("PodiumBody", (PX + 0.9, 0.2, 0.55), (0.6, 0.45, 1.1), M_TIMBER, 0.05)
box("PodiumTop", (PX + 0.9, 0.15, 1.12), (0.68, 0.5, 0.04), M_BEAM, 0.1, rot=Matrix.Rotation(math.radians(-15), 3, "X"))
box("PodiumPlate", (PX + 0.9, -0.03, 0.75), (0.3, 0.005, 0.18), M_GOLD, 0)
cyl("MicStand", (PX + 0.9, -0.08, 1.25), 0.006, 0.3, M_CI, 8, rot=Matrix.Rotation(math.radians(30), 3, "X"))
sphere("Mic", (PX + 0.9, -0.16, 1.38), (0.02, 0.02, 0.03), M_CI)
for row in range(4):                                          # audience seats, dark, below the stage edge
    for k in range(16):
        box("Seat", (PX - 4.5 + k * 0.6, -3.0 - row * 0.9, -0.9 + row * 0.25), (0.5, 0.5, 0.6), M_DARK, 0.1)
M_HALL = plain("HallDark", (0.02, 0.018, 0.018), 0.9)
quad("HallBack", [(PX + 12, -12, -2), (PX - 12, -12, -2), (PX - 12, -12, 9), (PX + 12, -12, 9)], M_HALL)
quad("HallL", [(PX - 6, -12, -2), (PX - 6, 3, -2), (PX - 6, 3, 9), (PX - 6, -12, 9)], M_HALL)
quad("HallR", [(PX + 6, 3, -2), (PX + 6, -12, -2), (PX + 6, -12, 9), (PX + 6, 3, 9)], M_HALL)
quad("HallBackStage", [(PX - 6, 3, -2), (PX + 6, 3, -2), (PX + 6, 3, 9), (PX - 6, 3, 9)], M_HALL)
quad("HallCeil", [(PX - 6, -12, 8), (PX - 6, 3, 8), (PX + 6, 3, 8), (PX + 6, -12, 8)], M_HALL)
quad("HallFloor", [(PX - 6, -12, -1.2), (PX + 6, -12, -1.2), (PX + 6, 3, -1.2), (PX - 6, 3, -1.2)], M_HALL)
P_SPOT = bpy.data.lights.new("PSpot", "SPOT"); P_SPOT.energy = 2600; P_SPOT.spot_size = math.radians(34); P_SPOT.spot_blend = 0.45
P_SPOT.color = (1.0, 0.92, 0.80); P_SPOT.shadow_soft_size = 0.2
spot = link(bpy.data.objects.new("PSpot", P_SPOT)); spot.location = (PX - 1.5, -6.0, 5.5)
spot.rotation_euler = (Vector((PX + 0.6, 0.2, 1.2)) - spot.location).to_track_quat("-Z", "Y").to_euler()
P_RIM = area("PRim", (PX + 0.5, 2.2, 3.2), (PX + 0.6, 0.0, 1.3), 1.0, 380, (1.0, 0.75, 0.55))
P_CURT = area("PCurtWash", (PX, 0.5, 5.2), (PX, 2.6, 2.0), 4.0, 260, (1.0, 0.45, 0.35))
P_FILL = area("PFill", (PX + 2.5, -3.0, 1.8), (PX + 0.6, 0.0, 1.3), 2.0, 60, (0.75, 0.82, 1.0))

# ================================================================ characters into the sets (shots.py re-places them per shot)
def rig(n): return bpy.data.objects.get(n)
for n, loc, rz in (("Boy_rig", (KX - 0.35, -0.55, 0), 0), ("Mom_rig", (KX + 0.9, -0.2, 0), 120), ("Aunt_rig", (KX + 1.25, 0.4, 0), 140),
                   ("Doc_rig", (SX, 1.0, 0), 180), ("Old_rig", (PX + 0.4, 0.0, 0), 0), ("Mil_rig", (KX + 0.9, -0.6, 0), 120)):
    o = rig(n)
    if o: o.location = loc; o.rotation_euler = (0, 0, math.radians(rz))

# ================================================================ cameras / render
cam = bpy.data.objects["Cam"]; cam.data.dof.use_dof = False
def aim(loc, tgt, lens):
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
SHOTS = {
    "kitchen_wide": ((KX + 0.4, -1.85, 1.45), (KX, 0.6, 0.9), 20),
    "study_wide":   ((SX + 0.3, -1.6, 1.35), (SX, 0.9, 1.0), 22),
    "stage_wide":   ((PX - 0.5, -4.5, 1.8), (PX + 0.4, 0.5, 1.4), 26),
}
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Punchy"
except Exception: pass
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
r.resolution_x = WIDTH; r.resolution_y = int(WIDTH * 16 / 9); r.resolution_percentage = 100
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, SAVE))
if OUT != "none":
    os.makedirs(os.path.join(HERE, OUT), exist_ok=True)
    for v in VIEWS:
        aim(*SHOTS[v]); r.filepath = os.path.join(HERE, OUT, v + ".png")
        bpy.ops.render.render(write_still=True); print("RENDERED", v)
