# "The 10 Days That Never Happened" - 15 shots, 32.27 s @ 30 fps, cut on voice/words.json.
# Opens renders/set1582.blend (4 sets + cast), keys mocap, faces, lights, cameras, saves renders/shots1582.blend.
# Run: blender -b renders/set1582.blend -P shots1582.py -- <out_dir> <samples> <width> <frames|mid|none>
#   mid = one still from the middle of every shot (contact-sheet check)
import bpy, bmesh, math, os, sys, json, random, wave
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "renders/shots"
SAMPLES = int(argv[1]) if len(argv) > 1 else 16
WIDTH = int(argv[2]) if len(argv) > 2 else 360
FRAMES = argv[3] if len(argv) > 3 else "none"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(bpy.data.filepath)))
sys.path.insert(0, HERE); import mocap as M
OUT = os.path.join(HERE, OUT); TEX = os.path.join(HERE, "tex")
bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
sc = bpy.context.scene; FPS = 30
VO = os.path.join(HERE, "voice", "vo.wav")
with wave.open(VO) as w: DUR = w.getnframes() / w.getframerate()
N = int(math.ceil(DUR * FPS)); sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
rnd = random.Random(3)
def F(t): return int(round(t * FPS)) + 1
def upd(): bpy.context.view_layer.update()
def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

# set positions (must match set1582.py)
KX, SX, PX = 12.0, 40.0, -14.0; DY = 0.35; MT = 0.436

# ================================================================ shot table (start time = first word of the beat)
SH = [  # name, start s
    ("sleep", 0.00), ("calnight", 1.68), ("wake", 3.42), ("square", 6.14), ("confused", 7.88), ("pope1", 10.36),
    ("clock", 11.96), ("years", 14.32), ("crier", 16.12), ("pope2", 19.68), ("desk", 22.22), ("mom", 23.70),
    ("birthday", 26.66), ("cal10", 28.40), ("sad", 29.52), ("cry", 30.66)]
SHOT = {}
for i, (n, t) in enumerate(SH):
    f0 = F(t); f1 = F(SH[i + 1][1]) - 1 if i + 1 < len(SH) else N
    SHOT[n] = (f0, f1)

# ================================================================ characters
RIG = {w: bpy.data.objects[w.capitalize() + "_rig"] for w in ("boy", "mom", "crier", "pope")}
BODY = {w: bpy.data.objects[w.capitalize() + "_body"] for w in RIG}
for r in RIG.values():
    r.animation_data_clear(); r.location = (0, 0, 0); r.rotation_euler = (0, 0, 0)
upd()

def skin_mats(arm, ob):
    """Per-vertex world skinning matrices (4x4 numpy) for mesh `ob` deformed by `arm` in its current pose."""
    vg = {g.index: g.name for g in ob.vertex_groups}
    bm = {}
    AW = np.array(arm.matrix_world)
    for pb in arm.pose.bones:
        if not pb.bone.use_deform: continue
        bm[pb.name] = AW @ np.array(pb.matrix) @ np.array(pb.bone.matrix_local.inverted()) @ np.linalg.inv(AW)
    return vg, bm

def rig_drape(name, who):
    """Turn a bone-parented draped cloth (built on the posed body) into an armature-deformed one, so arms move it."""
    o = bpy.data.objects.get(name)
    if not o: return
    arm, body = RIG[who], BODY[who]
    vg, bm = skin_mats(arm, body)
    bmat = np.array(body.matrix_world)
    gi = body.vertex_groups.get("body").index
    pts, ws = [], []
    for v in body.data.vertices:
        gs = {g.group: g.weight for g in v.groups}
        if gs.get(gi, 0) < 0.5: continue
        inf = sorted([(w, vg[g]) for g, w in gs.items() if vg.get(g) in bm and w > 0.01], reverse=True)[:4]
        if not inf: continue
        s = sum(w for w, _ in inf); inf = [(w / s, n) for w, n in inf]
        Mx = sum(w * bm[n] for w, n in inf)
        p = Mx @ (bmat @ np.array([*v.co, 1.0]))
        pts.append(p[:3]); ws.append(inf)
    kd = KDTree(len(pts))
    for i, p in enumerate(pts): kd.insert(p, i)
    kd.balance()
    mw = o.matrix_world.copy(); ow = np.array(mw)
    groups = {}
    rest = []
    for v in o.data.vertices:
        pw = ow @ np.array([*v.co, 1.0])
        near = kd.find_n(Vector(pw[:3]), 6)
        acc = {}
        tot = 0
        for co, idx, d in near:
            k = 1.0 / (d + 0.01); tot += k
            for w, n in ws[idx]: acc[n] = acc.get(n, 0) + w * k
        for n in list(acc):
            if n.startswith(("lowerarm", "wrist", "hand", "finger", "metacarpal")): acc.pop(n)
            elif n.startswith("upperarm"): acc[n] = acc[n] * 0.2
        if not acc: acc = {"spine03": 1.0}
        inf = sorted([(w / tot, n) for n, w in acc.items()], reverse=True)[:4]
        s = sum(w for w, _ in inf); inf = [(w / s, n) for w, n in inf]
        Mx = sum(w * bm[n] for w, n in inf)
        rest.append(np.linalg.inv(Mx) @ pw)                     # un-pose: the armature modifier will pose it back
        groups[v.index] = inf
    o.parent = arm; o.parent_type = "OBJECT"; o.matrix_parent_inverse = arm.matrix_world.inverted()
    o.matrix_world = Matrix.Identity(4)
    for v, p in zip(o.data.vertices, rest): v.co = Vector(p[:3])
    for i, inf in groups.items():
        for w, n in inf:
            g = o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
            g.add([i], w, "REPLACE")
    md = o.modifiers.new("Armature", "ARMATURE"); md.object = arm
    o.modifiers.move(len(o.modifiers) - 1, 0)
for nm, who in (("Crier_Cape", "crier"), ("Pope_Mozzetta", "pope"), ("Boy_Vest", "boy")):
    rig_drape(nm, who)
# vest: push 9 mm out along its normals so the shirt can't poke through when the arms go up
vd = bpy.data.objects["Boy_Vest"].modifiers.new("Clear", "DISPLACE"); vd.direction = "NORMAL"; vd.mid_level = 0.0; vd.strength = -0.024
bpy.data.objects["Boy_Vest"].modifiers.move(len(bpy.data.objects["Boy_Vest"].modifiers) - 1, 1)
upd()

SAVED = {w: {pb.name: (pb.rotation_quaternion.copy() if pb.rotation_mode == "QUATERNION" else pb.rotation_euler.to_quaternion(), pb.location.copy())
             for pb in arm.pose.bones} for w, arm in RIG.items()}
# key the saved pose (arms down) at frame 1 for every rig: shots without mocap hold it
for w, arm in RIG.items():
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.keyframe_insert("rotation_quaternion", frame=1); pb.keyframe_insert("location", frame=1)

# ================================================================ mocap per shot
CLIPS = {}
def clip(n):
    if n not in CLIPS: CLIPS[n] = M.load_bvh(os.path.join(HERE, "mocap", n + ".bvh"))
    return CLIPS[n]
def peak_time(c, joint, lo=0.0, hi=None):
    """Time (s) where `joint` is highest - finds the stretch / the point gesture inside long clips."""
    hi = hi or c.n * c.dt; best, bt = -9, lo
    t = lo
    while t < hi - 0.1:
        S, _ = M.sample(c, t)
        z = S[joint].z if joint in S else -9
        if z > best: best, bt = z, t
        t += 0.1
    return bt
def mo(who, shot, name, start, heading, src=0.0, speed=1.0, pre=0, plant=True):
    f0, f1 = SHOT[shot]; f0 -= pre
    c = clip(name)
    n = f1 - f0 + 1
    span = c.n * c.dt - src
    loop = (src + span) if n / FPS * speed > span - 0.05 else None
    M.apply(RIG[who], c, frame_start=f0, frames=n, fps=FPS, start=start, heading=heading, speed=speed, src_from=src,
            plant=plant, loop_to=loop)

yawn = clip("yawn_stretch"); t_yawn = peak_time(yawn, "LeftHand" if "LeftHand" in yawn.P else list(yawn.P)[0], 0, 40)
wpc = clip("wave_point"); t_pt = peak_time(wpc, "RightHand" if "RightHand" in wpc.P else list(wpc.P)[0], 0, 30)
print("YAWN PEAK", t_yawn, "POINT PEAK", t_pt)

BOYSPOT = (0.05, 0.55); TO_CAM = (0.15, -1.0)
mo("boy", "wake", "yawn_stretch", (-0.25, 0.2), (0.35, -1.0), src=max(0, t_yawn - 1.6))
mo("boy", "birthday", "wave_point", BOYSPOT, TO_CAM, src=max(0, t_pt - 1.2))



# ---------------------------------------------------------------- rig object transforms per shot (CONSTANT keys)
def key_rig(who, f, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = RIG[who]; r.location = loc; r.rotation_euler = rot
    r.keyframe_insert("location", frame=f); r.keyframe_insert("rotation_euler", frame=f)
FAR = (500, 0, 0)
for w in RIG: key_rig(w, 1, FAR)
def present(who, shot, loc=(0, 0, 0), rot=(0, 0, 0)):
    f0, f1 = SHOT[shot]; key_rig(who, f0, loc, rot); key_rig(who, f1 + 1, FAR)
def hold(who, shot, loc, rz_deg, nod=0.0, tilt=0.0, sway=1.0, sob=0.0, arms=None):
    """Saved standing pose placed in the set + living motion: breathing, head sway, expression nod/tilt, sobs."""
    f0, f1 = SHOT[shot]; present(who, shot, loc, (0, 0, math.radians(rz_deg)))
    arm = RIG[who]; ph = rnd.uniform(0, 6)
    for f in range(f0, f1 + 1):
        t = (f - f0) / FPS; u = smooth((f - f0) / 12)
        for pb in arm.pose.bones:
            q, l = SAVED[who][pb.name]
            extra = None
            if pb.name == "head":
                n_ = math.radians(u * nod + sway * 1.6 * math.sin(0.9 * t + ph) + sob * 2.2 * math.sin(2 * math.pi * 2.4 * t))
                t_ = math.radians(u * tilt + sway * 1.3 * math.sin(0.6 * t + ph * 2))
                extra = Euler((n_, 0, t_)).to_quaternion()
            elif pb.name in ("spine03", "spine04"):
                extra = Euler((math.radians(0.9 * math.sin(2 * math.pi * 0.28 * t) + sob * 1.5 * math.sin(2 * math.pi * 2.4 * t + 0.6)), 0, 0)).to_quaternion()
            elif pb.name in ("neck01",):
                extra = Euler((math.radians(u * nod * 0.4), 0, 0)).to_quaternion()
            pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (q @ extra) if extra else q; pb.location = l
            if f == f0 or extra:
                pb.keyframe_insert("rotation_quaternion", frame=f)
                if f == f0: pb.keyframe_insert("location", frame=f)
        if arms:                                                       # aimed arm (world directions, eased in)
            k = smooth((f - f0) / 9)
            Rz = Matrix.Rotation(math.radians(rz_deg), 3, "Z")
            for bn, d in arms(t).items():
                pb = arm.pose.bones[bn]; q0 = pb.rotation_quaternion.copy()
                aim_world(arm, pb, Rz @ Vector(d)); pb.rotation_quaternion = q0.slerp(pb.rotation_quaternion, k)
                pb.keyframe_insert("rotation_quaternion", frame=f)
def aim_world(arm, pb, d):
    upd(); Mw = arm.matrix_world @ pb.matrix
    q = (Mw.to_3x3() @ Vector((0, 1, 0))).normalized().rotation_difference(Vector(d).normalized())
    Rm = Matrix.Translation(Mw.translation) @ q.to_matrix().to_4x4() @ Matrix.Translation(-Mw.translation)
    pb.matrix = arm.matrix_world.inverted() @ Rm @ Mw
def crier_arm(t):                                                       # right arm raised, hand waving the news
    w = math.sin(2 * math.pi * 1.1 * t)
    up = Vector((-0.5, -0.62, 0.6)); fo = Vector((-0.15 + 0.18 * w, -0.4, 0.9))
    return {"upperarm01.R": up, "upperarm02.R": up, "lowerarm01.R": fo}
def pope_arm(t):                                                        # decree: right hand raised, finger up
    up = Vector((-0.22, -0.62, -0.5)); fo = Vector((-0.05, -0.5, 0.86 + 0.06 * math.sin(2 * math.pi * 1.6 * t)))
    return {"upperarm01.R": up, "upperarm02.R": up, "lowerarm01.R": fo}
def mom_arms(t):                                                       # shock: both hands fly up to her face
    out = {}
    for sd, sx in (("R", -1), ("L", 1)):
        up = Vector((sx * 0.22, -0.5, -0.84)); fo = Vector((-sx * 0.3, -0.38, 0.88))
        out.update({f"upperarm01.{sd}": up, f"upperarm02.{sd}": up, f"lowerarm01.{sd}": fo})
    return out
th = math.degrees(math.atan2(0.15, 1.0))
present("boy", "wake"); present("boy", "birthday")
hold("mom", "mom", (KX - 0.5, -0.55, 0), math.degrees(math.atan2(1.4, 1.3)), nod=-6, tilt=-4, arms=mom_arms)
hold("crier", "crier", (SX, -1.0, 0.46), 0, nod=-6, arms=crier_arm)
hold("boy", "confused", (*BOYSPOT, 0), th, nod=-4, tilt=9)
hold("boy", "sad", (*BOYSPOT, 0), th, nod=12, tilt=4)
hold("boy", "cry", (*BOYSPOT, 0), th, nod=10, tilt=-5, sob=1.0)
hold("pope", "pope1", (PX, DY + 0.86, 0), 0, nod=6, tilt=0, arms=pope_arm)
hold("pope", "pope2", (PX, DY + 0.86, 0), 0, nod=-5, tilt=6)
hold("crier", "square", (SX, -1.0, 0.46), 0, nod=-3)
# sleeping: the boy lies on his back in bed, head on the pillow
upd()
gb = BODY["boy"].vertex_groups["body"].index
ys = [v.co.y for v in BODY["boy"].data.vertices if any(g.group == gb and g.weight > 0.5 for g in v.groups)]
back = max(ys)
key_rig("boy", 1, (-1.35, 0.0, MT + back - 0.035), (math.radians(-90), 0, 0))
key_rig("boy", SHOT["sleep"][1] + 1, FAR)

# ================================================================ faces
def sym(**kw):
    out = {}
    for k, v in kw.items():
        if k.endswith("_"): out[k[:-1] + "Left"] = v; out[k[:-1] + "Right"] = v
        else: out[k] = v
    return out
EXPR = {
    "neutral":  sym(mouthSmile_=0.10),
    "sleep":    sym(eyeBlink_=1.0, mouthSmile_=0.15),
    "yawn":     sym(jawOpen=1.0, eyeSquint_=0.9, eyeBlink_=0.55, browInnerUp=0.5, mouthStretch_=0.35, mouthLowerDown_=0.4, mouthFunnel=0.25),
    "happy":    sym(mouthSmile_=0.95, cheekSquint_=0.8, eyeSquint_=0.5, browOuterUp_=0.45, browInnerUp=0.2, jawOpen=0.3,
                    mouthUpperUp_=0.35, mouthLowerDown_=0.35),
    "shock":    sym(eyeWide_=1.1, browInnerUp=1.5, browOuterUp_=1.35, jawOpen=0.85, mouthFunnel=0.35, mouthLowerDown_=0.45,
                    mouthStretch_=0.2),
    "confused": {**sym(mouthPress_=0.35, eyeSquint_=0.15), "browDownLeft": 1.0, "browOuterUpRight": 1.25, "browInnerUp": 0.35,
                 "eyeSquintLeft": 0.55, "mouthLeft": 0.55, "mouthFrownLeft": 0.4, "mouthSmileRight": 0.25, "noseSneerLeft": 0.3},
    "crying":   sym(browInnerUp=1.6, browDown_=0.3, eyeSquint_=1.0, mouthFrown_=1.4, mouthStretch_=0.75, cheekSquint_=0.85,
                    jawOpen=0.32, mouthLowerDown_=0.65, noseSneer_=0.65, mouthUpperUp_=0.35),
    "angry":    sym(browDown_=1.5, eyeSquint_=0.45, eyeWide_=0.35, noseSneer_=1.1, mouthFrown_=0.9, mouthUpperUp_=0.75,
                    mouthStretch_=0.45, jawOpen=0.18, mouthLowerDown_=0.3, jawForward=0.25),
    "sad":      sym(browInnerUp=1.25, mouthFrown_=1.1, eyeLookDown_=0.2, mouthShrugLower=0.6, mouthRollLower=0.2, eyeSquint_=0.1),
    "excited":  sym(mouthSmile_=1.2, cheekSquint_=0.7, eyeWide_=0.7, browOuterUp_=1.0, browInnerUp=0.6, jawOpen=0.6,
                    mouthLowerDown_=0.5, mouthUpperUp_=0.3),
    "shout":    sym(jawOpen=0.75, browOuterUp_=0.9, browInnerUp=0.5, eyeWide_=0.6, mouthUpperUp_=0.5, mouthLowerDown_=0.6, mouthStretch_=0.3),
}
def face_objs(who):
    pre = who.capitalize() + "_"
    return [BODY[who]] + [o for o in bpy.data.objects if o.name.startswith(pre) and o.type == "MESH" and o.data.shape_keys and o != BODY[who]]
def key_expr(who, f, name, strength=1.0, extra=None):
    want = dict(EXPR[name]); want.update(extra or {})
    for ob in face_objs(who):
        for k in ob.data.shape_keys.key_blocks:
            if k.name.startswith("!ex-"):
                k.value = min(2.0, want.get(k.name[4:], 0.0) * strength); k.keyframe_insert("value", frame=f)
    g = lambda *ks: max([want.get(k, 0) * strength for k in ks] + [0])
    m = BODY[who].material_slots[0].material
    if m and "wrinkle_fore" in m.node_tree.nodes:
        nd = m.node_tree.nodes
        vals = {"wrinkle_fore": 0.6 * g("browInnerUp") + 0.5 * g("browOuterUpLeft") + 0.3 * g("browDownLeft"),
                "wrinkle_fold": 0.7 * g("mouthSmileLeft") + 0.5 * g("noseSneerLeft") + 0.3 * g("cheekSquintLeft"),
                "wrinkle_crow": 0.8 * g("eyeSquintLeft") + 0.4 * g("cheekSquintLeft")}
        for k, v in vals.items():
            nd[k].outputs[0].default_value = min(1.0, v); nd[k].outputs[0].keyframe_insert("default_value", frame=f)
# timeline: (who, shot, [(offset_frames, expr, strength)])  - faces change gradually (keys are eased below)
TL = [
    ("boy", "sleep", [(0, "sleep", 1.0)]),
    ("boy", "wake", [(0, "sleep", 1.0), (14, "yawn", 1.0), (52, "yawn", 1.0), (66, "neutral", 1.0)]),
    ("boy", "confused", [(0, "neutral", 1.0), (10, "confused", 1.4)]),
    ("boy", "birthday", [(0, "happy", 0.6), (8, "excited", 1.0)]),
    ("boy", "sad", [(0, "excited", 0.5), (10, "sad", 1.0)]),
    ("boy", "cry", [(0, "sad", 1.0), (12, "crying", 0.85)]),
    ("pope", "pope1", [(0, "neutral", 1.0), (6, "angry", 0.9)]),
    ("pope", "pope2", [(0, "neutral", 1.0), (8, "happy", 1.0)]),
    ("crier", "square", [(0, "neutral", 1.0)]),
    ("crier", "crier", [(0, "shout", 1.0)]),
    ("mom", "mom", [(0, "neutral", 1.0), (8, "shock", 1.0)]),
]
for w in RIG: key_expr(w, 1, "neutral")
for who, shot, seq in TL:
    f0, f1 = SHOT[shot]
    for off, e, s in seq: key_expr(who, f0 + off, e, s)
# crier shouts: jaw follows the voice loudness through his shot
with wave.open(VO) as wv:
    a = np.frombuffer(wv.readframes(wv.getnframes()), dtype=np.int16).astype(np.float32)
    ch = wv.getnchannels(); sr = wv.getframerate()
a = a.reshape(-1, ch).mean(1); hop = sr // FPS
LOUD = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(N + 2)]); LOUD /= LOUD.max()
f0, f1 = SHOT["crier"]
for f in range(f0, f1 + 1, 2):
    key_expr("crier", f, "shout", 1.0, {"jawOpen": 0.2 + 0.9 * float(LOUD[f - 1]) ** 0.7})
# blinks (not while asleep)
for w in RIG:
    t = rnd.uniform(1.0, 2.5)
    while t < DUR - 0.3:
        f = F(t)
        if w == "boy" and f < SHOT["wake"][0] + 60: t += 2.0; continue
        for ob in face_objs(w):
            kb = ob.data.shape_keys.key_blocks
            for side in ("Left", "Right"):
                k = kb.get("!ex-eyeBlink" + side)
                if not k: continue
                base = k.value
                for df, v in ((0, None), (2, 1.0), (4, 1.0), (6, None)):
                    if v is None:
                        fc = ob.data.shape_keys.animation_data.action
                        k.value = 0.0 if df == 0 else 0.0
                    else: k.value = v
                    k.keyframe_insert("value", frame=f + df)
        t += rnd.uniform(2.6, 4.2)

def ease_action(idb, pred=lambda p: True, interp="BEZIER"):
    ad = idb.animation_data
    if not ad or not ad.action: return
    for fc in M_fcurves(ad.action):
        if pred(fc.data_path):
            for kp in fc.keyframe_points: kp.interpolation = interp
def M_fcurves(act):
    try: return list(act.fcurves)
    except AttributeError:
        out = []
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out
for w in RIG:
    for ob in face_objs(w):
        ease_action(ob.data.shape_keys, lambda p: "eyeBlink" not in p)
    m = BODY[w].material_slots[0].material
    if m: ease_action(m.node_tree)

# ================================================================ props / lights per shot
def obj(n): return bpy.data.objects.get(n)
def key_vis(o, f, show):
    o.hide_render = not show; o.keyframe_insert("hide_render", frame=f)
# blanket over the sleeping boy (raycast-shaped grid), only in the sleep shot
sc.frame_set(1); upd()
dg = bpy.context.evaluated_depsgraph_get()
bmb = bmesh.new(); nx, ny = 26, 30
x0, x1, y0, y1 = -1.98, -0.72, -0.32, 0.95
grid = {}
for i in range(nx + 1):
    for j in range(ny + 1):
        x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny
        hit = sc.ray_cast(dg, Vector((x, y, 1.4)), Vector((0, 0, -1)))
        z = (hit[1].z if hit[0] and hit[1].z < 1.0 else MT) + 0.03
        grid[i, j] = bmb.verts.new((x, y, z))
for i in range(nx):
    for j in range(ny): bmb.faces.new((grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]))
for _ in range(6):                                                    # relax so it drapes, not shrink-wraps
    zs = {v: v.co.z for v in bmb.verts}
    for v in bmb.verts:
        nb = [e.other_vert(v) for e in v.link_edges]
        v.co.z = max(zs[v], 0.5 * zs[v] + 0.5 * sum(zs[u] for u in nb) / len(nb))
for (i, j), v in grid.items():                                        # sides hang over the bed edges
    if i in (0, nx): v.co.z = MT - 0.12
me = bpy.data.meshes.new("Blanket"); bmb.to_mesh(me); bmb.free()
blanket = bpy.data.objects.new("Blanket", me); sc.collection.objects.link(blanket)
me.materials.append(bpy.data.materials["Quilt"])
for p in me.polygons: p.use_smooth = True
s_ = blanket.modifiers.new("t", "SOLIDIFY"); s_.thickness = 0.025
blanket.modifiers.new("sd", "SUBSURF").levels = 2
key_vis(blanket, 1, True); key_vis(blanket, SHOT["sleep"][1] + 1, False)
q = obj("Quilt")
for o in [q] + [x for x in bpy.data.objects if x.name.startswith("QuiltSide")]:
    key_vis(o, 1, False); key_vis(o, SHOT["sleep"][1] + 1, True)

# bedroom calendar: 1-3 crossed -> the X on 4 appears in the night insert
cal = obj("Calendar"); cm = cal.data.materials[0]; nt = cm.node_tree
t1 = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(os.path.join(TEX, "cal_before4.png"))
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
nt.links.new(t1.outputs["Color"], mx.inputs["A"]); nt.links.new(t2.outputs["Color"], mx.inputs["B"])
nt.links.new(mx.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Base Color"])
mx.inputs["Factor"].default_value = 0.0; mx.inputs["Factor"].keyframe_insert("default_value", frame=1)
fx = SHOT["calnight"][0] + 22
mx.inputs["Factor"].default_value = 1.0; mx.inputs["Factor"].keyframe_insert("default_value", frame=fx)

# night (sleep + calnight) vs day; timelapse sun in "years"
sun = obj("Sun"); wbg = sc.world.node_tree.nodes["Background"]
L = {n: obj(n) for n in ("BedWinFill", "BedFill", "CandleLight")}
def key_light(f, night):
    sun.data.energy = 0.0 if night else 4.0; sun.data.keyframe_insert("energy", frame=f)
    wbg.inputs["Strength"].default_value = 0.03 if night else 0.35; wbg.inputs["Strength"].keyframe_insert("default_value", frame=f)
    L["BedWinFill"].data.energy = 25 if night else 120; L["BedWinFill"].data.color = (0.35, 0.5, 1.0) if night else (0.86, 0.92, 1.0)
    L["BedWinFill"].data.keyframe_insert("energy", frame=f); L["BedWinFill"].data.keyframe_insert("color", frame=f)
    L["BedFill"].data.energy = 6 if night else 70; L["BedFill"].data.keyframe_insert("energy", frame=f)
    L["CandleLight"].data.energy = 14 if night else 6; L["CandleLight"].data.keyframe_insert("energy", frame=f)
key_light(1, True); key_light(SHOT["wake"][0], False)
# candle flicker at night
for f in range(1, SHOT["wake"][0], 3):
    L["CandleLight"].data.energy = 14 * rnd.uniform(0.8, 1.15); L["CandleLight"].data.keyframe_insert("energy", frame=f)
fire = obj("FireLight")
for f in range(1, N + 1, 3):
    fire.data.energy = 260 * rnd.uniform(0.75, 1.2); fire.data.keyframe_insert("energy", frame=f)
ease_action(fire.data, interp="LINEAR")
# timelapse: the sun sweeps across the square during "every single year"
fy0, fy1 = SHOT["years"]
sun.rotation_euler = (math.radians(55), 0, math.radians(160)); sun.keyframe_insert("rotation_euler", frame=1)
sun.rotation_euler = (math.radians(70), 0, math.radians(70)); sun.keyframe_insert("rotation_euler", frame=fy0)
sun.rotation_euler = (math.radians(70), 0, math.radians(290)); sun.keyframe_insert("rotation_euler", frame=fy1)
sun.rotation_euler = (math.radians(55), 0, math.radians(160)); sun.keyframe_insert("rotation_euler", frame=fy1 + 1)
ease_action(sun, lambda p: True, "CONSTANT")
for fc in M_fcurves(sun.animation_data.action):
    for kp in fc.keyframe_points:
        if abs(kp.co.x - fy0) < 0.5: kp.interpolation = "LINEAR"
# crier hidden in the timelapse (he'd be frozen)


# clock hands spin fast in the clock insert (the calendar drifting)
CT = Vector((SX + 3, 15.0 - 2.86, 11.0))
M_INK = bpy.data.materials.new("ClockInk"); ib = M_INK.node_tree.nodes["Principled BSDF"]
ib.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1); ib.inputs["Roughness"].default_value = 0.9; ib.inputs["Metallic"].default_value = 0.0; ib.inputs["Specular IOR Level"].default_value = 0.05
bpy.data.materials["ClockFace"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.28, 0.2, 1)
for i in range(12):
    a_ = i * math.pi / 6; rr = 0.82
    t_ = bpy.data.objects.new("Tick", bpy.data.meshes.new("Tick")); sc.collection.objects.link(t_)
    import bmesh as _bm
    bb = _bm.new(); _bm.ops.create_cube(bb, size=1.0)
    _bm.ops.transform(bb, matrix=Matrix.Translation(CT + Vector((rr * math.sin(a_), -0.005, rr * math.cos(a_)))) @ Matrix.Rotation(-a_, 4, "Y") @ Matrix.Diagonal((0.05, 0.03, 0.18 if i % 3 == 0 else 0.1, 1)), verts=bb.verts)
    bb.to_mesh(t_.data); bb.free(); t_.data.materials.append(M_INK)
hands = sorted([o for o in bpy.data.objects if o.name.startswith("Hand") and o.type == "MESH"], key=lambda o: o.name)
c0, c1 = SHOT["clock"]
print("HANDS", [(h.name, tuple(round(x, 2) for x in h.matrix_world.translation), h.hide_render) for h in hands])
for k, h in enumerate(hands):
    h.data = h.data.copy(); h.data.materials.clear(); h.data.materials.append(M_INK)
    piv = bpy.data.objects.new(f"HandPivot{k}", None); sc.collection.objects.link(piv); piv.location = CT; upd()
    mw = h.matrix_world.copy(); h.parent = piv; h.matrix_world = mw
    piv.rotation_euler = (0, 0, 0); piv.keyframe_insert("rotation_euler", frame=c0)
    piv.rotation_euler = (0, (12 if k == 0 else 1) * 2 * math.pi * (c1 - c0) / 70, 0); piv.keyframe_insert("rotation_euler", frame=c1)
    ease_action(piv, interp="LINEAR")

# ---------------------------------------------------------------- tears on the boy in the last shot (grow down the cheeks)
M_TEAR = bpy.data.materials.new("Tear"); tb = M_TEAR.node_tree.nodes["Principled BSDF"]
tb.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1); tb.inputs["Roughness"].default_value = 0.02
tb.inputs["Transmission Weight"].default_value = 1.0; tb.inputs["IOR"].default_value = 1.33
tb.inputs["Coat Weight"].default_value = 1.0; tb.inputs["Coat Roughness"].default_value = 0.02
def add_tears(who, f, grow0, grow1, hide_after):
    arm, body = RIG[who], BODY[who]
    sc.frame_set(f); upd()
    dg = bpy.context.evaluated_depsgraph_get(); be = body.evaluated_get(dg); Mi = body.matrix_world.inverted()
    fwd = (arm.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    def surf(p):
        o = Mi @ (p + fwd * 0.25); d = (Mi.to_3x3() @ -fwd).normalized()
        hit, loc, nrm, _ = be.ray_cast(o, d, distance=0.5)
        if not hit: return None
        return body.matrix_world @ loc + (body.matrix_world.to_3x3() @ nrm).normalized() * 0.0009
    side = arm.matrix_world.to_3x3() @ Vector((1, 0, 0))
    for sd, sx in (("L", 1), ("R", -1)):
        eye = arm.matrix_world @ arm.pose.bones["eye." + sd].head
        pts = [q for q in (surf(eye + side * sx * (0.002 + 0.010 * (i / 8) + 0.004 * (i / 8) ** 2) + Vector((0, 0, -0.011 - 0.050 * (i / 8) - 0.012 * (i / 8) ** 2))) for i in range(9)) if q]
        lid = [q for q in (surf(eye + side * sx * x + Vector((0, 0, -0.0105 + 0.0025 * (x / 0.012) ** 2))) for x in (-0.011, -0.006, 0.0, 0.006, 0.011)) if q]
        for nm, P, r in ((f"Tear{sd}", pts, 0.0012), (f"Lid{sd}", lid, 0.0006)):
            if len(P) < 2: continue
            cu = bpy.data.curves.new(nm, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
            sp = cu.splines.new("POLY"); sp.points.add(len(P) - 1)
            for i, q in enumerate(P):
                sp.points[i].co = (*q, 1)
                if "Tear" in nm: sp.points[i].radius = 0.8 + 1.6 * (i / max(1, len(P) - 1)) ** 3
            ob = bpy.data.objects.new(nm, cu); sc.collection.objects.link(ob); cu.materials.append(M_TEAR)
            ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = "head"; upd(); ob.matrix_world = Matrix.Identity(4)
            key_vis(ob, 1, False); key_vis(ob, grow0, True); key_vis(ob, hide_after, False)
            if "Tear" in nm:
                cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=grow0)
                cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=grow1)
                ease_action(cu, interp="BEZIER")
cf0, cf1 = SHOT["cry"]
add_tears("boy", cf0 + 2, cf0 + 6, cf0 + 34, cf1 + 1)
# papal white sash (fascia) over the top edge of the cassock bell
pr_ = RIG["pope"]; sc.frame_set(SHOT["pope1"][0]); upd()
rob = bpy.data.objects["Pope_Robe"]; dg = bpy.context.evaluated_depsgraph_get(); re_ = rob.evaluated_get(dg)
ps = [rob.matrix_world @ v.co for v in re_.data.vertices]
ztop = max(p.z for p in ps); ring = [p for p in ps if p.z > ztop - 0.03]
cx = sum(p.x for p in ring) / len(ring); cy = sum(p.y for p in ring) / len(ring)
rad = max(((p.x - cx) ** 2 + (p.y - cy) ** 2) ** 0.5 for p in ring) + 0.004
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rad, depth=0.035, location=(cx, cy, ztop - 0.012))
sash = bpy.context.object; sash.name = "Pope_Sash"
sm = bpy.data.materials.new("Sash"); sb = sm.node_tree.nodes["Principled BSDF"]
sb.inputs["Base Color"].default_value = (0.92, 0.9, 0.85, 1); sb.inputs["Roughness"].default_value = 0.45
sb.inputs["Sheen Weight"].default_value = 0.3; sash.data.materials.append(sm)
for pg in sash.data.polygons: pg.use_smooth = True
bv = sash.modifiers.new("b", "BEVEL"); bv.width = 0.006; bv.segments = 3
mw = sash.matrix_world.copy(); sash.parent = pr_; sash.parent_type = "BONE"; sash.parent_bone = "spine05"; upd(); sash.matrix_world = mw
print("SASH", round(rad, 3), round(ztop, 3))
# step changes stay steps: rigs, lights, world, calendar swap
for idb in list(RIG.values()) + [o.data for o in bpy.data.objects if o.type == "LIGHT"] + [sc.world.node_tree, cm.node_tree]:
    ease_action(idb, interp="CONSTANT")
ease_action(fire.data, interp="LINEAR")
# ================================================================ cameras
cam = bpy.data.objects["Cam"]; cd = cam.data; cam.animation_data_clear(); cd.animation_data_clear()
cam.rotation_mode = "XYZ"
def head(who, f):
    sc.frame_set(f); upd(); a = RIG[who]
    return a.matrix_world @ a.pose.bones["head"].head + Vector((0, 0, 0.06))
def look(loc, tgt): return (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
CAMS = {}
def shot_cam(n, loc0, loc1, tgt0, tgt1, lens, fstop=None, focus=None):
    CAMS[n] = (Vector(loc0), Vector(loc1), Vector(tgt0), Vector(tgt1), lens, fstop, focus)
def rel(who, shot, off0, off1, lens, fstop=2.4, tz=0.0):
    f0, f1 = SHOT[shot]; hh = head(who, (f0 + f1) // 2); h = hh + Vector((0, 0, tz))
    eyes = hh + Vector((0, 0, 0.03)) + Vector(off1).normalized() * 0.085      # focus on the eyes, not the skull centre
    shot_cam(shot, h + Vector(off0), h + Vector(off1), h, h, lens, fstop, eyes)
# bedroom
shot_cam("sleep", (-0.55, 0.35, 1.2), (-0.7, 0.6, 1.08), (-1.35, 1.3, 0.62), (-1.35, 1.35, 0.62), 32, 3.2, Vector((-1.35, 1.35, 0.64)))
calp = Vector((-0.44, 1.79, 1.82))
shot_cam("calnight", calp + Vector((0.25, -0.95, -0.05)), calp + Vector((0.15, -0.65, -0.03)), calp, calp, 50, 4.0, calp)
f0, f1 = SHOT["wake"]; hb = head("boy", f0 + 40)
shot_cam("wake", hb + Vector((0.9, -2.0, -0.1)), hb + Vector((0.75, -1.65, -0.1)), hb + Vector((0, 0, -0.35)), hb + Vector((0, 0, -0.3)), 30, 4.0, hb)
rel("boy", "confused", (0.12, -0.95, 0.02), (0.1, -0.75, 0.02), 55, 2.2)
rel("boy", "birthday", (0.55, -1.7, -0.15), (0.45, -1.45, -0.12), 35, 3.2, tz=-0.25)
shot_cam("cal10", calp + Vector((0.12, -0.75, 0.0)), calp + Vector((0.02, -0.32, -0.02)), calp + Vector((-0.02, 0, -0.02)), calp + Vector((-0.02, 0, -0.03)), 50, 4.0, calp)
rel("boy", "sad", (-0.1, -0.85, 0.02), (-0.08, -0.7, 0.02), 60, 2.2)
rel("boy", "cry", (0.06, -0.8, 0.0), (0.04, -0.62, 0.0), 70, 2.8)
# square
shot_cam("square", (SX + 3.0, -11.8, 1.6), (SX + 2.5, -9.6, 2.2), (SX, 4.0, 4.5), (SX, 4.0, 3.6), 20, 8.0)
shot_cam("clock", CT + Vector((0.4, -6.0, -1.5)), CT + Vector((0.2, -4.6, -1.1)), CT, CT, 50, 8.0, CT)
shot_cam("years", (SX - 6.0, -12.0, 5.5), (SX - 5.0, -12.0, 5.5), (SX + 2.0, 6.0, 2.0), (SX + 2.0, 6.0, 2.0), 18, 11.0)
rel("crier", "crier", (0.6, -2.6, -0.6), (0.45, -2.0, -0.5), 30, 3.5, tz=-0.25)
# pope
rel("pope", "pope1", (0.35, -2.1, -0.55), (0.25, -1.6, -0.5), 32, 3.2, tz=-0.3)
rel("pope", "pope2", (-0.18, -1.25, 0.22), (-0.12, -1.0, 0.2), 68, 2.8, tz=0.04)
dp = Vector((PX, DY - 0.05, 0.832))
shot_cam("desk", dp + Vector((0.05, -0.55, 0.55)), dp + Vector((0.02, -0.3, 0.38)), dp, dp + Vector((0, 0.02, 0)), 40, 4.0, dp)
# kitchen
rel("mom", "mom", (0.55, -1.15, -0.05), (0.42, -0.85, -0.05), 45, 2.4)

# soft catch light by the lens for face close-ups: eyes read, no black sockets
cl = bpy.data.lights.new("CatchCam", "AREA"); cl.size = 0.5; cl.color = (1.0, 0.93, 0.85)
clo = bpy.data.objects.new("CatchCam", cl); sc.collection.objects.link(clo)
cl.energy = 0.0; cl.keyframe_insert("energy", frame=1)
for n_, e_ in (("confused", 6), ("sad", 9), ("cry", 9), ("pope2", 6), ("mom", 5)):
    a_, b_ = SHOT[n_]; l0, l1, t0, t1 = CAMS[n_][:4]
    clo.location = l0.lerp(l1, 0.5) + Vector((0.15, 0, 0.12)); clo.rotation_euler = look(clo.location, t0)
    clo.keyframe_insert("location", frame=a_); clo.keyframe_insert("rotation_euler", frame=a_)
    cl.energy = e_; cl.keyframe_insert("energy", frame=a_); cl.energy = 0.0; cl.keyframe_insert("energy", frame=b_ + 1)
ease_action(clo, interp="CONSTANT"); ease_action(cl, interp="CONSTANT")
clo.visible_camera = False
for n, (f0, f1) in SHOT.items():
    l0, l1, t0, t1, lens, fstop, focus = CAMS[n]
    for f in range(f0, f1 + 1):
        u = smooth((f - f0) / max(1, f1 - f0)); u = 0.65 * u + 0.35 * (f - f0) / max(1, f1 - f0)
        loc = l0.lerp(l1, u); tgt = t0.lerp(t1, u)
        cam.location = loc; cam.rotation_euler = look(loc, tgt); cd.lens = lens
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cd.keyframe_insert("lens", frame=f)
        cd.dof.use_dof = fstop is not None
        cd.keyframe_insert("dof.use_dof", frame=f)
        if fstop:
            cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = ((focus or tgt) - loc).length
            cd.dof.keyframe_insert("aperture_fstop", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f)

# ================================================================ render
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
r.resolution_x = WIDTH; r.resolution_y = int(WIDTH * 16 / 9) // 2 * 2; r.resolution_percentage = 100
sc.render.film_transparent = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "renders", "shots1582.blend"))
json.dump({n: list(v) for n, v in SHOT.items()}, open(os.path.join(HERE, "voice", "shots.json"), "w"))
if FRAMES != "none":
    os.makedirs(OUT, exist_ok=True)
    if FRAMES == "mid": fl = [(n, (a + b) // 2) for n, (a, b) in SHOT.items()]
    elif FRAMES == "ends": fl = [(n + s, f) for n, (a, b) in SHOT.items() for s, f in (("_a", a + 2), ("_b", b - 2))]
    else: fl = [(f"f{int(x):04d}", int(x)) for x in FRAMES.split(",")]
    for nm, f in fl:
        sc.frame_set(f); r.filepath = os.path.join(OUT, nm + ".png"); bpy.ops.render.render(write_still=True); print("RENDERED", nm, f)
