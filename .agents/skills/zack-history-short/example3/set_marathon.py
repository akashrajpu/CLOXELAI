# Sets for "The Olympic Nap" (1904): New Orleans gambling room (x=0), country road + orchard (x=40), stadium start/finish (x=-40).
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

# ================================================================ helpers for big outdoor sets
def inst(root, loc, rz=0.0, s=1.0, name=None):
    """linked copy of an imported asset (shares mesh data -> cheap)"""
    r = bpy.data.objects.new(name or (root.name + "_i"), None); sc.collection.objects.link(r)
    for ch in root.children:
        c = ch.copy(); sc.collection.objects.link(c); c.parent = r
    r.location = loc; r.rotation_euler = (0, 0, math.radians(rz)); r.scale = (s,) * 3; return r
def ground(name, x0, x1, y0, y1, z, mat, uvs=1.0):
    o = quad(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat)
    return o
rng = random.Random(7)
M_GRASS = tex_mat("Meadow", "leafy_grass", 0.5, rough=0.95, tint=(0.50, 0.62, 0.30), bump=0.6)
M_GRASS2 = tex_mat("DryGrass", "sparse_grass", 0.6, rough=0.95, tint=(0.75, 0.72, 0.48), bump=0.5)
M_ROAD = tex_mat("DirtRoad", "stony_dirt_path", 0.6, rough=0.95, tint=(0.85, 0.72, 0.58), bump=0.8)
M_TRACK = tex_mat("Track", "dry_ground_01", 0.6, rough=0.95, tint=(0.85, 0.72, 0.58), bump=0.7)
M_FELT = plain("Felt", (0.05, 0.22, 0.10), 0.95)
M_SALOON = tex_mat("SaloonWall", "medieval_wood", 1.2, rough=0.7, tint=(0.75, 0.55, 0.38), bump=0.5)
M_FENCE = plain("FenceWood", (0.28, 0.21, 0.14), 0.9)
M_GOLDC = plain("CoinGold", (0.85, 0.62, 0.22), 0.3, metal=1.0)
M_SILV = plain("CoinSilver", (0.8, 0.8, 0.82), 0.3, metal=1.0)
M_BOTTLE = [plain(f"Bottle{i}", c, 0.08, coat=1.0) for i, c in enumerate([(0.10, 0.18, 0.06), (0.25, 0.10, 0.03), (0.06, 0.08, 0.05)])]
M_LAMPGLOW = plain("LampGlow", (1.0, 0.75, 0.4), 0.3, emit=12.0)
M_CLOTH = plain("BannerCloth", (0.9, 0.9, 0.9), 0.9)
M_HAT = plain("HatDark", (0.06, 0.05, 0.04), 0.8)
M_COATS = [plain(f"Coat{i}", c, 0.85) for i, c in enumerate([(0.08, 0.08, 0.10), (0.22, 0.17, 0.12), (0.30, 0.28, 0.25), (0.55, 0.50, 0.42), (0.12, 0.14, 0.22), (0.45, 0.12, 0.10), (0.80, 0.78, 0.70)])]
M_SKIN = plain("CrowdSkin", (0.72, 0.52, 0.40), 0.6)

for n in ("Sun",):
    pass

# ================================================================ 1. GAMBLING ROOM, New Orleans, night (x = 0)
GX = 0.0
room(GX, -2.4, 2.4, -2.2, 2.0, 2.8, (-0.5, 0.5, 1.1, 2.0), M_SALOON, beams=True)
quad("GNight", [(GX - 3, 4, -1), (GX + 3, 4, -1), (GX + 3, 4, 5), (GX - 3, 4, 5)], plain("NightSky", (0.05, 0.08, 0.18), 1.0, emit=0.6))
# round poker table with green felt, 3 chairs
cyl("PTableTop", (GX, 0.1, 0.74), 0.62, 0.05, M_BEAM, 48)
cyl("PTableFelt", (GX, 0.1, 0.767), 0.55, 0.006, M_FELT, 48)
cyl("PTableLeg", (GX, 0.1, 0.38), 0.07, 0.72, M_TIMBER, 16); cyl("PTableFoot", (GX, 0.1, 0.03), 0.17, 0.05, M_TIMBER, 24)
for i, (x, y, rz) in enumerate(((0.0, -0.66, 180), (0.0, 0.86, 0), (0.70, 0.15, -90))):   # backrest away from the table
    ch = place("painted_wooden_chair_01", (GX + x, y, 0), rz, 1.0, name=f"PChair{i}")
    for o in ch.children:
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(M_TIMBER)
TZ = 0.773
rr = random.Random(3)
for k in range(9):                                             # the pot: coins piled in the middle
    cyl(f"PotCoin{k}", (GX + rr.uniform(-0.08, 0.08), 0.12 + rr.uniform(-0.06, 0.06), TZ + 0.003 + 0.004 * (k % 3)), 0.018, 0.004, M_GOLDC if k % 2 else M_SILV, 16)
for s_ in range(3):                                            # dealer's coin stacks (his winnings)
    for k in range(6 + s_ * 3):
        cyl(f"Stack{s_}_{k}", (GX + 0.12 * (s_ - 1), 0.45, TZ + 0.0025 + k * 0.0045), 0.018, 0.0042, M_GOLDC if s_ != 1 else M_SILV, 16)
for i in range(5):                                             # Felix's cards, face up (he lost)
    picture(f"CardF{i}", os.path.join(TEX, "card_face.png" if i < 3 else "card_back.png"), (GX - 0.12 + i * 0.06, -0.2, TZ + 0.001 + i * 0.0005), 0.06, 0.085)
    c = bpy.data.objects[f"CardF{i}"]
    for v in c.data.vertices:
        x, y, z = v.co; v.co = (x, -0.2 + (z - (TZ + 0.001 + i * 0.0005)), TZ + 0.001 + i * 0.0005)
box("Purse", (GX - 0.32, -0.25, TZ + 0.012), (0.1, 0.07, 0.022), plain("PurseLeather", (0.22, 0.12, 0.06), 0.6), 0.3)
cyl("Glass1", (GX + 0.35, -0.1, TZ + 0.045), 0.03, 0.09, plain("Whiskey", (0.55, 0.30, 0.08), 0.05, coat=1.0), 16)
# bar counter with bottles on the back wall, barrels, lanterns
box("Bar", (GX + 1.5, 1.6, 0.55), (1.6, 0.6, 1.1), M_TIMBER, 0.04); box("BarTop", (GX + 1.5, 1.55, 1.12), (1.7, 0.7, 0.05), M_BEAM)
shelf((GX + 1.5, 1.88, 1.55), 1.4); shelf((GX + 1.5, 1.88, 1.95), 1.4)
for i in range(14):
    z = 1.58 if i < 7 else 1.98; x = GX + 0.95 + (i % 7) * 0.18
    cyl(f"Bottle{i}", (x, 1.86, z + 0.13), 0.035, 0.26, M_BOTTLE[i % 3], 16, r2=0.02)
for i, (x, y) in enumerate(((-2.0, 1.6), (-1.6, 1.65), (-2.05, 1.05))):
    place("barrel_03", (GX + x, y, 0), rng.uniform(0, 360), 1.0, name=f"Barrel{i}")
lan = place("wooden_lantern_01", (GX, 0.1, 1.75), 0, 1.0, name="Lantern")
cyl("LanternChain", (GX, 0.1, 2.3), 0.004, 0.9, M_CI, 6)
G_LAMP = point("GLamp", (GX, 0.1, 1.85), 140, (1.0, 0.62, 0.30), 0.05)
G_LAMP2 = point("GLamp2", (GX + 1.5, 1.2, 2.2), 30, (1.0, 0.6, 0.3), 0.08)
G_FILL = area("GFill", (GX - 1.5, -1.8, 1.9), (GX, 0.1, 1.0), 1.2, 60, (0.55, 0.65, 1.0))
wall_clock((GX - 1.0, 1.98, 2.1), "GClock")
place("brass_pot_02", (GX + 0.7, -0.6, 0), 0, 0.8, name="Spittoon")

# ================================================================ 2. COUNTRY ROAD + APPLE ORCHARD, hot afternoon (x = 40)
RX = 40.0
ground("Meadow", RX - 60, RX + 60, -40, 60, 0.0, M_GRASS)
ground("Road", RX - 60, RX + 60, -1.9, 1.9, 0.004, M_ROAD)
ground("RoadEdgeN", RX - 60, RX + 60, 1.9, 2.6, 0.003, M_GRASS2); ground("RoadEdgeS", RX - 60, RX + 60, -2.6, -1.9, 0.003, M_GRASS2)
for i in range(48):                                            # split-rail fence on the far side of the road
    x = RX - 30 + i * 2.5
    if RX + 3 < x < RX + 32: continue                          # opening: orchard + the nap tree
    box(f"Post{i}", (x, 2.9, 0.55), (0.1, 0.1, 1.1), M_FENCE, 0.02)
    if i < 47 and not (RX + 0.5 < x < RX + 32): 
        for z in (0.45, 0.85): box(f"Rail{i}_{z}", (x + 1.25, 2.9, z), (2.5, 0.06, 0.08), M_FENCE, 0.02)
box("SignPost", (RX - 22, -2.5, 1.1), (0.12, 0.12, 2.2), M_FENCE, 0.02)
picture("SignStLouis", os.path.join(TEX, "sign_stlouis.png"), (RX - 22, -2.56, 1.85), 0.95, 0.27)
# trees: real Poly Haven trees, instanced
T1 = place("tree_small_02", (RX + 8, 6.0, 0), 0, 1.0, name="Apple0")
T2 = place("island_tree_01", (RX + 26, 4.6, 0), 30, 1.15, name="NapTree")
apple = place("food_apple_01", (RX + 500, 0, 0), 0, 1.0, name="AppleSrc")
ORCH = [(RX + 8, 6.0)]
for i, (x, y) in enumerate(((4, 9.5), (12, 9.3), (16, 5.8), (6, 13), (14, 13.2), (19, 9.8), (10, 16.5), (2, 16), (18, 16))):
    ORCH.append((RX + x, y)); inst(T1, (RX + x, y, 0), rng.uniform(0, 360), rng.uniform(0.9, 1.15), f"Apple{i+1}")
for k, (x, y) in enumerate(ORCH):                              # red apples in each canopy + fallen ones underneath
    for j in range(26):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0.6, 1.25); z = rng.uniform(2.0, 3.4)
        inst(apple, (x + r * math.cos(a), y + r * math.sin(a), z), rng.uniform(0, 360), 1.1, f"Ap{k}_{j}")
    for j in range(7):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0.3, 1.6)
        inst(apple, (x + r * math.cos(a), y + r * math.sin(a), 0.0), rng.uniform(0, 360), 1.1, f"ApG{k}_{j}")
for i in range(26):                                            # background woods
    x = RX - 55 + i * 4.3 + rng.uniform(-1.5, 1.5); y = rng.uniform(24, 40)
    inst(T2 if i % 2 else T1, (x, y, 0), rng.uniform(0, 360), rng.uniform(1.2, 2.0), f"BgTree{i}")
for i in range(10):                                            # trees on the near side
    x = RX - 40 + i * 9 + rng.uniform(-2, 2); y = rng.uniform(-14, -8)
    inst(T2 if i % 2 else T1, (x, y, 0), rng.uniform(0, 360), rng.uniform(1.0, 1.4), f"NearTree{i}")
G1 = place("grass_medium_01", (RX - 500, 0, 0), 0, 1.0, name="GrassSrc1"); G2 = place("grass_medium_02", (RX - 500, 0, 0), 0, 1.0, name="GrassSrc2")
SH = place("shrub_01", (RX - 500, 5, 0), 0, 1.0, name="ShrubSrc")
for i in range(90):
    x = RX - 35 + rng.uniform(0, 75); y = rng.choice([rng.uniform(2.3, 3.6), rng.uniform(-3.6, -2.2), rng.uniform(3.5, 9)])
    inst(G1 if i % 3 else G2, (x, y, 0), rng.uniform(0, 360), rng.uniform(0.7, 1.2), f"Grass{i}")
for i in range(14):
    inst(SH, (RX - 30 + i * 5 + rng.uniform(-1, 1), rng.uniform(-6, -3.2), 0), rng.uniform(0, 360), rng.uniform(0.8, 1.3), f"Shrub{i}")
place("tree_stump_01", (RX + 23, 2.5, 0), 40, 0.6, name="Stump")
place("dead_tree_trunk", (RX - 10, 3.4, 0), 80, 1.0, name="Log")

# ================================================================ 3. STADIUM start/finish (x = -40)
SX = -40.0
ground("Infield", SX - 40, SX + 40, -30, 40, 0.0, M_GRASS)
ground("TrackLane", SX - 40, SX + 40, -2.2, 2.2, 0.004, M_TRACK)
for row in range(7):                                           # wooden grandstand + crowd on the far side
    y = 7.0 + row * 0.8; z = 0.45 + row * 0.45
    box(f"Stand{row}", (SX, y, z / 2), (26, 0.8, z), M_TIMBER, 0.02)
    for k in range(48):
        x = SX - 12.5 + k * 0.52 + rng.uniform(-0.08, 0.08)
        if rng.random() < 0.12: continue
        m = M_COATS[rng.randrange(len(M_COATS))]
        cyl(f"Body{row}_{k}", (x, y - 0.05, z + 0.32), 0.17, 0.62, m, 10, r2=0.13)
        sphere(f"Head{row}_{k}", (x, y - 0.05, z + 0.75), (0.1, 0.1, 0.12), M_SKIN)
        if rng.random() < 0.7: cyl(f"Hat{row}_{k}", (x, y - 0.05, z + 0.86), 0.15, 0.03, M_HAT, 12)
box("StandRoof", (SX, 9.6, 4.6), (27, 4.5, 0.12), M_BEAM, 0.02)
for k in range(6): box(f"StandCol{k}", (SX - 12.5 + k * 5, 11.5, 2.3), (0.15, 0.15, 4.6), M_TIMBER, 0.02)
for x in (SX - 3.3, SX + 3.3):                                 # banner poles across the track (y = 0 line)
    pass
for y in (-2.6, 2.6): cyl(f"BannerPole{y}", (SX, y, 2.0), 0.06, 4.0, M_FENCE, 12)
picture("Banner", os.path.join(TEX, "banner.png"), (SX, 0.0, 3.4), 5.0, 0.75, "-x") if False else None
bn = quad("Banner", [(SX, -2.5, 3.0), (SX, 2.5, 3.0), (SX, 2.5, 3.75), (SX, -2.5, 3.75)], M_CLOTH)
mbn = bpy.data.materials.new("BannerMat"); nt = mbn.node_tree; bsdf = nt.nodes["Principled BSDF"]
txb = nt.nodes.new("ShaderNodeTexImage"); txb.image = bpy.data.images.load(os.path.join(TEX, "banner.png")); nt.links.new(txb.outputs[0], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.9; bn.data.materials.clear(); bn.data.materials.append(mbn)
uvl = bn.data.uv_layers.new(); 
for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uvl.data[i].uv = c
bn.modifiers.new("t", "SOLIDIFY").thickness = 0.005
box("FinishTape", (SX - 0.02, 0.0, 1.05), (0.01, 4.4, 0.03), plain("Tape", (0.95, 0.95, 0.92), 0.6), 0)
box("FinishLine", (SX, 0.0, 0.006), (0.08, 4.4, 0.002), plain("Chalk", (0.95, 0.95, 0.9), 0.9), 0)
# results chalkboard on an easel beside the finish
box("EaselLegA", (SX + 0.9, -3.2, 0.8), (0.05, 0.05, 1.7), M_FENCE, 0, rot=Matrix.Rotation(math.radians(-8), 3, "X"))
picture("Results", os.path.join(TEX, "results_board_m.png"), (SX + 0.95, -3.15, 1.3), 0.8, 1.0, "+x")
box("ResultsFrame", (SX + 0.92, -3.15, 1.3), (0.03, 0.86, 1.06), M_TIMBER, 0)
# officials' table, flags
box("OffTable", (SX + 2.5, -3.6, 0.38), (1.6, 0.6, 0.76), M_TIMBER, 0.02)
for k, col in enumerate([(0.75, 0.10, 0.12), (0.92, 0.92, 0.9), (0.12, 0.18, 0.45)] * 4):
    cyl(f"FlagPole{k}", (SX - 15 + k * 2.6, 6.2, 1.6), 0.025, 3.2, M_FENCE, 8)
    quad(f"Flag{k}", [(SX - 15 + k * 2.6, 6.2, 2.7), (SX - 14.3 + k * 2.6, 6.2, 2.75), (SX - 14.3 + k * 2.6, 6.2, 3.15), (SX - 15 + k * 2.6, 6.2, 3.2)], plain(f"FlagC{k}", col, 0.9))

# ================================================================ characters off-stage (shots.py places them)
for n in ("Felix_rig", "Dealer_rig", "Runner_rig"):
    o = bpy.data.objects.get(n)
    if o: o.location = (500, 0, 0)

cam = bpy.data.objects["Cam"]; cam.data.dof.use_dof = False
def aim(loc, tgt, lens):
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sun.rotation_euler = (math.radians(42), 0, math.radians(215)); sun.data.energy = 3.0
bg.inputs["Strength"].default_value = 0.35
SHOTS = {
    "room_wide":   ((GX + 0.5, -1.9, 1.6), (GX, 0.3, 0.9), 22),
    "road_wide":   ((RX - 4, -6.5, 1.7), (RX + 6, 4, 1.4), 24),
    "orchard":     ((RX + 6, -1.5, 1.6), (RX + 9, 7, 2.0), 26),
    "stadium":     ((SX - 6, -5.5, 1.6), (SX, 2, 1.8), 24),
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
