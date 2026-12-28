# "The Man Who Cracked One Hand" - 8 long moving takes cut on voice/words.json.
# Opens renders/set_knuckle.blend, keys poses, faces, hands, lights, cameras, saves renders/shots_knuckle.blend.
# Run: blender -b renders/set_knuckle.blend -P shots_knuckle.py -- <out_dir> <samples> <width> <frames|mid|ends|none>
import bpy, math, os, sys, json, random, wave
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "renders/shots"
SAMPLES = int(argv[1]) if len(argv) > 1 else 16
WIDTH = int(argv[2]) if len(argv) > 2 else 360
FRAMES = argv[3] if len(argv) > 3 else "none"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(bpy.data.filepath)))
sys.path.insert(0, HERE); import mocap as M
OUT = os.path.join(HERE, OUT)
sc = bpy.context.scene; FPS = 30
VO = os.path.join(HERE, "voice", "vo.wav")
with wave.open(VO) as w: DUR = w.getnframes() / w.getframerate()
TAIL = 1.3
N = int(math.ceil((DUR + TAIL) * FPS)); sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
rnd = random.Random(5)
def F(t): return int(round(t * FPS)) + 1
def upd(): bpy.context.view_layer.update()
def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def ramp(t, a, b): return smooth((t - a) / max(1e-6, b - a))
KX, SX, PX = 0.0, 12.0, 30.0

# ================================================================ shot table (start = first word of the beat)
SH = [("home", 0.0), ("test", 9.62), ("grown", 23.62), ("years", 29.9), ("compare", 39.12), ("journal", 46.62),
      ("stage", 49.36), ("end", 54.2)]
SHOT = {}
for i, (n, t) in enumerate(SH):
    f0 = F(t); f1 = F(SH[i + 1][1]) - 1 if i + 1 < len(SH) else N
    SHOT[n] = (f0, f1)
T_OLD = 34.0                                    # "FIFTY years": the young doctor becomes the old man

# ================================================================ characters
WHO = ("boy", "doc", "old", "mom", "aunt", "mil")
RIG = {w: bpy.data.objects[w.capitalize() + "_rig"] for w in WHO}
BODY = {w: bpy.data.objects[w.capitalize() + "_body"] for w in WHO}
for r in RIG.values():
    r.animation_data_clear(); r.location = (0, 0, 0); r.rotation_euler = (0, 0, 0)
upd()
SAVED = {}
REST_KEYED = True
for w, arm in RIG.items():
    SAVED[w] = {}
    for pb in arm.pose.bones:
        q = pb.rotation_quaternion.copy() if pb.rotation_mode == "QUATERNION" else pb.rotation_euler.to_quaternion()
        pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = q
        SAVED[w][pb.name] = (q, pb.location.copy())
def reset(who):
    for pb in RIG[who].pose.bones:
        q, l = SAVED[who][pb.name]; pb.rotation_quaternion = q; pb.location = l
def rot_world(arm, pb, axis, deg):
    upd(); hd = arm.matrix_world @ pb.head
    R = Matrix.Translation(hd) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-hd)
    pb.matrix = arm.matrix_world.inverted() @ R @ arm.matrix_world @ pb.matrix
def aim_world(arm, pb, d):
    upd(); Mw = arm.matrix_world @ pb.matrix
    q = (Mw.to_3x3() @ Vector((0, 1, 0))).normalized().rotation_difference(Vector(d).normalized())
    Rm = Matrix.Translation(Mw.translation) @ q.to_matrix().to_4x4() @ Matrix.Translation(-Mw.translation)
    pb.matrix = arm.matrix_world.inverted() @ Rm @ Mw

# seated legs: thighs forward, shins down (computed once with the rig at the origin facing -Y)
SEAT = {}; HIPZ = {}
for w in ("boy", "doc", "old"):
    arm = RIG[w]; reset(w); upd()
    for sd in ("L", "R"):
        rot_world(arm, arm.pose.bones["upperleg01." + sd], Vector((1, 0, 0)), -88)
        rot_world(arm, arm.pose.bones["lowerleg01." + sd], Vector((1, 0, 0)), 90)
    upd()
    SEAT[w] = {n: arm.pose.bones[n].rotation_quaternion.copy() for n in
               [f"{b}.{s}" for b in ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02", "foot") for s in "LR"]}
    HIPZ[w] = (arm.matrix_world @ arm.pose.bones["upperleg01.L"].head).z
    reset(w)
upd()

for w, arm in RIG.items():
    reset(w)
    for pb in arm.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=1); pb.keyframe_insert("location", frame=1)
FINGERS = [f"finger{f}-{j}" for f in "12345" for j in (1, 2, 3)]
FIST = {"1": (25, 35, 25), "2": (75, 95, 60), "3": (80, 95, 60), "4": (82, 95, 60), "5": (85, 95, 60)}
OPEN = {"1": (5, 5, 5), "2": (6, 8, 5), "3": (6, 8, 5), "4": (8, 10, 6), "5": (10, 12, 8)}
POINT = {"1": (30, 40, 20), "2": (0, 0, 0), "3": (85, 95, 60), "4": (85, 95, 60), "5": (85, 95, 60)}
def fingers(arm, side, shape, k=1.0):
    """shape: dict finger -> (deg1, deg2, deg3) blended from the saved relaxed curl by k"""
    for f, angs in shape.items():
        for j, a in zip((1, 2, 3), angs):
            pb = arm.pose.bones.get(f"finger{f}-{j}.{side}")
            if not pb: continue
            q0 = SAVED_ARM_Q[arm.name][pb.name]
            pb.rotation_quaternion = q0.slerp(Euler((math.radians(a), 0, 0)).to_quaternion(), k)
SAVED_ARM_Q = {RIG[w].name: {n: SAVED[w][n][0] for n in SAVED[w]} for w in WHO}

def crack_k(t, times, up=0.12, hold=0.10, down=0.18):
    """0..1 fist amount: quick squeeze around each crack time"""
    k = 0.0
    for c in times:
        if c - up <= t <= c + hold + down:
            if t < c: k = max(k, smooth((t - (c - up)) / up))
            elif t < c + hold: k = 1.0
            else: k = max(k, 1 - smooth((t - c - hold) / down))
    return k

# ---------------------------------------------------------------- per-frame acting
FAR = (500, 0, 0)
def key_rig(who, f, loc, rz):
    r = RIG[who]; r.location = loc; r.rotation_euler = (0, 0, math.radians(rz))
    r.keyframe_insert("location", frame=f); r.keyframe_insert("rotation_euler", frame=f)
for w in WHO: key_rig(w, 1, FAR, 0)
KEYB = ["head", "neck01", "neck02", "spine03", "spine04", "spine05"] + \
       [f"{b}.{s}" for b in ("shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist") for s in "LR"] + \
       [f"{n}.{s}" for n in FINGERS for s in "LR"]
def act(who, shot, loc, rz, seated=False, a=None, b=None, head=None, arms=None, hands=None, sway=1.0, sob=None):
    """Place `who` for frames [a,b] (default the whole shot) and key a living pose every frame.
    head(t)->(nod, yaw, tilt) deg; arms(t)->{bone: (world dir in the character frame, weight)}; hands(t)->[(side, shape, k)]"""
    f0, f1 = SHOT[shot]; fa = a or f0; fb = b or f1
    z = 0.0
    arm = RIG[who]
    if seated:
        seat_top = loc[2]; z = seat_top + 0.06 - HIPZ[who]; loc = (loc[0], loc[1], 0)
    key_rig(who, fa, (loc[0], loc[1], loc[2] + z), rz); key_rig(who, fb + 1, FAR, 0)
    Rz = Matrix.Rotation(math.radians(rz), 3, "Z"); ph = rnd.uniform(0, 6)
    sc.frame_set(fa); upd()
    for f in range(fa, fb + 1):
        t = (f - 1) / FPS; lt = (f - fa) / FPS
        reset(who)
        if seated:
            for n, q in SEAT[who].items(): arm.pose.bones[n].rotation_quaternion = q
        nod, yaw, tilt = head(t) if head else (0, 0, 0)
        s_ = sob(t) if sob else 0.0
        n_ = math.radians(nod + sway * 1.5 * math.sin(0.9 * lt + ph) + s_ * 2.2 * math.sin(2 * math.pi * 2.4 * lt))
        y_ = math.radians(yaw + sway * 1.2 * math.sin(0.5 * lt + ph * 1.7))
        t_ = math.radians(tilt + sway * 1.2 * math.sin(0.6 * lt + ph * 2))
        P = arm.pose.bones
        P["head"].rotation_quaternion = SAVED[who]["head"][0] @ Euler((n_ * 0.7, y_ * 0.65, t_)).to_quaternion()
        P["neck01"].rotation_quaternion = SAVED[who]["neck01"][0] @ Euler((n_ * 0.3, y_ * 0.35, 0)).to_quaternion()
        br = math.radians(0.9 * math.sin(2 * math.pi * 0.27 * lt) + s_ * 1.5 * math.sin(2 * math.pi * 2.4 * lt + 0.6))
        for sp in ("spine03", "spine04"): P[sp].rotation_quaternion = SAVED[who][sp][0] @ Euler((br, 0, 0)).to_quaternion()
        if arms:
            upd()
            for bn, (d, wgt) in arms(t).items():
                pb = P[bn]; q0 = pb.rotation_quaternion.copy()
                aim_world(arm, pb, Rz @ Vector(d)); pb.rotation_quaternion = q0.slerp(pb.rotation_quaternion, max(0.0, min(1.0, wgt)))
        if hands:
            for side, shape, k in hands(t): fingers(arm, side, shape, k)
        for n in KEYB + (list(SEAT[who]) if seated else []):
            pb = P.get(n)
            if pb: pb.keyframe_insert("rotation_quaternion", frame=f)
        if f == fa: P["root"].keyframe_insert("location", frame=f)
    # back to rest pose right after, so the next shot starts clean
    reset(who)
    for pb in arm.pose.bones: pb.keyframe_insert("rotation_quaternion", frame=fb + 1)
    arm.pose.bones["root"].keyframe_insert("location", frame=fb + 1)

def ease(t, a, b): return ramp(t, a, b)
# arm targets in the character frame (character faces -Y, +X is its LEFT)
def hands_front(side, lift=0.0, spread=1.0):
    sx = 1 if side == "L" else -1
    up = Vector((sx * 0.20, -0.42, -0.88)); fo = Vector((-sx * 0.32 * spread, -0.88, 0.30 + lift))
    return {f"upperarm01.{side}": (up, 1), f"upperarm02.{side}": (up, 1), f"lowerarm01.{side}": (fo, 1)}
def hands_face(side, spread=1.0):
    sx = 1 if side == "L" else -1
    up = Vector((sx * 0.30, -0.55, -0.62)); fo = Vector((-sx * 0.12 * spread, -0.55, 0.85))
    return {f"upperarm01.{side}": (up, 1), f"upperarm02.{side}": (up, 1), f"lowerarm01.{side}": (fo, 1)}
def wag(side, t, rate=2.4):
    sx = 1 if side == "L" else -1; w = math.sin(2 * math.pi * rate * t)
    up = Vector((sx * 0.35, -0.75, -0.45)); fo = Vector((sx * (0.05 + 0.14 * w), -0.55, 0.85))
    return {f"upperarm01.{side}": (up, 1), f"upperarm02.{side}": (up, 1), f"lowerarm01.{side}": (fo, 1)}
def weighted(d, k): return {n: (v, wg * k) for n, (v, wg) in d.items()}

W = json.load(open(os.path.join(HERE, "voice", "words.json")))
def wt(word, after=0.0):
    for x in W:
        if x["s"] >= after and x["w"].strip(".,?!\"'").lower() == word.lower(): return x["s"]
    raise KeyError(word)

# ---------------------------------------------------------------- 1. HOME (boy cracks at the table, mom + aunt scold)
t_stop = wt("Stop"); t_mom = wt("mom"); t_aunt = wt("aunt")
CR1 = [0.55, 1.3, 2.05, 2.9]
act("boy", "home", (KX - 0.05, -0.32, 0.55), 180, seated=True,
    head=lambda t: (10 - 18 * ease(t, t_stop - 0.2, t_stop + 0.4), 12 * ease(t, t_stop - 0.2, t_stop + 0.5) - 20 * ease(t, t_aunt - 0.2, t_aunt + 0.4), 0),
    arms=lambda t: {**hands_front("L"), **hands_front("R")},
    hands=lambda t: [("L", FIST, crack_k(t, CR1) if t < t_stop else 0.15), ("R", OPEN, 0.6)])
act("mom", "home", (KX + 0.55, -1.05, 0), 205,
    head=lambda t: (6, 0, -4 + 5 * math.sin(2 * math.pi * 1.3 * t) * ease(t, t_stop, t_stop + 0.3)),
    arms=lambda t: weighted(wag("R", t), ease(t, t_stop - 0.3, t_stop + 0.2)),
    hands=lambda t: [("R", POINT, ease(t, t_stop - 0.3, t_stop + 0.2))])
act("aunt", "home", (KX - 0.85, -1.15, 0), 150,
    head=lambda t: (4, 0, 5 * math.sin(2 * math.pi * 1.6 * t) * ease(t, t_aunt - 0.2, t_aunt + 0.2)),
    arms=lambda t: weighted(wag("L", t, 2.0), ease(t, t_aunt - 0.3, t_aunt + 0.1)),
    hands=lambda t: [("L", POINT, ease(t, t_aunt - 0.3, t_aunt + 0.1))])

# ---------------------------------------------------------------- 2. TEST (alone: left hand cracks, right hand never)
t_every = wt("Every"); t_left = wt("left"); t_right = wt("right"); t_never = wt("never"); t_ctrl = wt("control")
CR2 = [t_every + 0.3, t_left + 0.15, wt("twice") + 0.1, wt("day", t_left + 1) + 0.1, t_right - 0.4]
act("boy", "test", (KX - 0.05, -0.32, 0.55), 180, seated=True,
    head=lambda t: (8 - 10 * ease(t, 10.5, 12.0) + 10 * ease(t, t_every - 0.3, t_every + 0.2) - 10 * ease(t, t_ctrl - 0.5, t_ctrl),
                    18 * ease(t, t_every, t_every + 0.4) - 36 * ease(t, t_right - 0.3, t_right + 0.4) + 18 * ease(t, t_ctrl - 0.6, t_ctrl), 0),
    arms=lambda t: {**weighted(hands_face("L", 1.6), 1.0), **weighted(hands_face("R", 1.6), 1.0)},
    hands=lambda t: [("L", FIST, crack_k(t, CR2)), ("R", OPEN, 1.0)])

# ---------------------------------------------------------------- 3. GROWN (young doctor cracks; mother-in-law scolds)
t_doc = wt("doctor"); t_now = wt("now"); t_mil = wt("mother")
act("doc", "grown", (KX + 0.8, 0.3, 0), -60,
    head=lambda t: (4 - 8 * ease(t, t_mil, t_mil + 0.4), -18 * ease(t, t_mil - 0.2, t_mil + 0.4), 0),
    arms=lambda t: {**hands_front("L", 0.15), **hands_front("R", 0.15)},
    hands=lambda t: [("L", FIST, crack_k(t, [24.4, 25.3, 26.4, 28.3, 29.4])), ("R", OPEN, 0.5)])
act("mil", "grown", (KX - 0.4, -0.25, 0), 115,
    head=lambda t: (2, 0, 6 * math.sin(2 * math.pi * 1.5 * t) * ease(t, t_now, t_now + 0.3)),
    arms=lambda t: weighted(wag("R", t, 2.6), ease(t, t_now - 0.4, t_now)),
    hands=lambda t: [("R", POINT, ease(t, t_now - 0.4, t_now))])

# ---------------------------------------------------------------- 4. YEARS (study: same seat, the decades pass, he ages)
fy0, fy1 = SHOT["years"]; fsw = F(T_OLD)
CR4 = [30.4, 31.0, 31.9, 32.5, 33.0, 33.6, 34.3, 34.9, 35.6, 36.3, 37.0, 37.6, 38.25]
spec4 = dict(head=lambda t: (14, 0, 0), arms=lambda t: {**hands_front("L", 0.1), **hands_front("R", 0.1)},
             hands=lambda t: [("L", FIST, crack_k(t, CR4)), ("R", OPEN, 0.5)], sway=0.6)
act("doc", "years", (SX, 0.95, 0.475), 0, seated=True, a=fy0, b=fsw - 1, **spec4)
act("old", "years", (SX, 0.95, 0.475), 0, seated=True, a=fsw, b=fy1, **spec4)

# ---------------------------------------------------------------- 5. COMPARE (both hands up: no arthritis, no difference)
t_then = wt("Then"); t_noA = wt("No"); t_L = wt("left", 42); t_R = wt("right", 43); t_diff = wt("difference")
act("old", "compare", (SX, 0.95, 0.475), 0, seated=True,
    head=lambda t: (6 - 4 * ease(t, t_diff - 0.3, t_diff + 0.3), 16 * ease(t, t_L - 0.3, t_L + 0.2) - 32 * ease(t, t_R - 0.3, t_R + 0.2) + 16 * ease(t, t_diff - 0.3, t_diff + 0.3), 0),
    arms=lambda t: {**weighted(hands_face("L", 1.9), 0.35 + 0.65 * ease(t, 39.1, 39.9)), **weighted(hands_face("R", 1.9), 0.35 + 0.65 * ease(t, 39.1, 39.9))},
    hands=lambda t: [("L", OPEN, 1.0), ("R", OPEN, 1.0)])

# ---------------------------------------------------------------- 7. STAGE (he walks to the podium: real mocap walk)
fs0, fs1 = SHOT["stage"]
present_old = (PX - 2.45, 0.45)
key_rig("old", fs0, (0, 0, 0), 0); key_rig("old", fs1 + 1, FAR, 0)
clip = M.load_bvh(os.path.join(HERE, "mocap", "slow_walk.bvh"))
sc.frame_set(fs0); upd()
M.apply(RIG["old"], clip, frame_start=fs0, frames=fs1 - fs0 + 1, fps=FPS, start=present_old, heading=(1.0, -0.12), speed=0.55,
        src_from=0.0, plant=True)
reset("old")
for pb in RIG["old"].pose.bones:
    pb.keyframe_insert("rotation_quaternion", frame=fs1 + 1); pb.keyframe_insert("location", frame=fs1 + 1)

# ---------------------------------------------------------------- 8. END (podium close-up: one last crack, mom was wrong)
t_sixty = wt("cracking", 54); t_mom2 = wt("Mom", 57)
act("old", "end", (PX + 0.35, -0.05, 0), 0,
    head=lambda t: (4 - 14 * ease(t, t_mom2 - 0.5, t_mom2 + 0.6), 0, 3 * ease(t, t_mom2, t_mom2 + 1.0)),
    arms=lambda t: {**weighted(hands_front("L", 0.35), ease(t, 54.4, 55.0) * (1 - ease(t, 57.4, 58.2)))},
    hands=lambda t: [("L", FIST, crack_k(t, [t_sixty + 0.05, t_sixty + 0.6]))], sway=0.7)

# ================================================================ faces
def sym(**kw):
    out = {}
    for k, v in kw.items():
        if k.endswith("_"): out[k[:-1] + "Left"] = v; out[k[:-1] + "Right"] = v
        else: out[k] = v
    return out
EXPR = {
    "neutral":  sym(mouthSmile_=0.10),
    "focus":    sym(browDown_=0.45, eyeSquint_=0.35, mouthPress_=0.4, mouthSmile_=0.05),
    "happy":    sym(mouthSmile_=0.95, cheekSquint_=0.8, eyeSquint_=0.5, browOuterUp_=0.45, browInnerUp=0.2, jawOpen=0.3,
                    mouthUpperUp_=0.35, mouthLowerDown_=0.35),
    "smile":    sym(mouthSmile_=0.7, cheekSquint_=0.5, eyeSquint_=0.3, browInnerUp=0.15),
    "shock":    sym(eyeWide_=1.0, browInnerUp=1.3, browOuterUp_=1.2, jawOpen=0.55, mouthFunnel=0.3),
    "guilty":   {**sym(browInnerUp=0.9, mouthPress_=0.5, eyeLookUp_=0.4), "mouthLeft": 0.3},
    "confused": {**sym(mouthPress_=0.35, eyeSquint_=0.15), "browDownLeft": 1.0, "browOuterUpRight": 1.25, "browInnerUp": 0.35,
                 "eyeSquintLeft": 0.55, "mouthLeft": 0.55, "mouthFrownLeft": 0.4, "mouthSmileRight": 0.25, "noseSneerLeft": 0.3},
    "angry":    sym(browDown_=1.3, eyeSquint_=0.4, eyeWide_=0.3, noseSneer_=0.8, mouthFrown_=0.7, mouthUpperUp_=0.45,
                    mouthStretch_=0.3, jawOpen=0.22, mouthLowerDown_=0.3),
    "scold":    sym(browDown_=1.0, browInnerUp=0.4, eyeWide_=0.3, jawOpen=0.35, mouthFunnel=0.2, mouthLowerDown_=0.3, mouthFrown_=0.4),
    "determined": sym(browDown_=0.7, mouthPress_=0.5, mouthSmile_=0.25, eyeSquint_=0.25, jawForward=0.15),
    "excited":  sym(mouthSmile_=1.2, cheekSquint_=0.7, eyeWide_=0.6, browOuterUp_=1.0, browInnerUp=0.6, jawOpen=0.5,
                    mouthLowerDown_=0.5, mouthUpperUp_=0.3),
    "teary":    sym(mouthSmile_=0.75, cheekSquint_=0.55, eyeSquint_=0.45, browInnerUp=0.8, mouthPress_=0.25),
}
def face_objs(who):
    pre = who.capitalize() + "_"
    return [BODY[who]] + [o for o in bpy.data.objects if o.name.startswith(pre) and o.type == "MESH" and o.data.shape_keys and o != BODY[who]]
def key_expr(who, f, name, strength=1.0, extra=None):
    want = dict(EXPR[name]); want.update(extra or {})
    for ob in face_objs(who):
        for k in ob.data.shape_keys.key_blocks:
            if k.name.startswith("!ex-") and "eyeBlink" not in k.name:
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
TL = [  # who, [(time s, expr, strength)]
    ("boy", [(0, "focus", 0.8), (t_stop + 0.1, "guilty", 1.0), (9.62, "neutral", 1.0), (11.0, "determined", 1.0),
             (t_every, "focus", 1.0), (t_right, "confused", 0.6), (t_ctrl - 0.4, "excited", 0.9)]),
    ("mom", [(0, "neutral", 1.0), (t_stop - 0.3, "scold", 1.1), (t_mom + 0.4, "angry", 0.8)]),
    ("aunt", [(0, "neutral", 1.0), (t_aunt - 0.3, "scold", 1.1)]),
    ("doc", [(23.62, "smile", 0.6), (t_mil, "guilty", 0.9), (29.9, "focus", 0.8)]),
    ("mil", [(23.62, "neutral", 1.0), (t_now - 0.3, "scold", 1.2)]),
    ("old", [(0, "focus", 0.8), (t_then, "focus", 1.0), (t_noA, "shock", 0.6), (t_L, "smile", 0.6), (t_diff, "happy", 1.0),
             (49.36, "smile", 0.8), (54.2, "smile", 0.6), (t_sixty, "smile", 0.9), (t_mom2 - 0.4, "teary", 1.1)]),
]
for w in WHO: key_expr(w, 1, "neutral")
for who, seq in TL:
    for t, e, s in seq: key_expr(who, F(t), e, s)
# mom + aunt + mother-in-law "talk" while they scold: jaw follows the voice loudness
with wave.open(VO) as wv:
    a_ = np.frombuffer(wv.readframes(wv.getnframes()), dtype=np.int16).astype(np.float32)
    ch = wv.getnchannels(); sr = wv.getframerate()
a_ = a_.reshape(-1, ch).mean(1); hop = sr // FPS
LOUD = np.array([np.sqrt(np.mean(a_[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(a_) else 0 for i in range(N + 2)]); LOUD /= LOUD.max()
for who, ta, tb in (("mom", t_stop - 0.1, 6.4), ("aunt", t_aunt - 0.1, 9.4), ("mil", t_mil - 0.1, 29.5)):
    for f in range(F(ta), F(tb), 2):
        key_expr(who, f, "scold", 1.0, {"jawOpen": 0.12 + 0.6 * float(LOUD[f - 1]) ** 0.7})
# blinks
for w in WHO:
    t = rnd.uniform(0.8, 2.0)
    while t < DUR + TAIL - 0.3:
        f = F(t)
        for ob in face_objs(w):
            kb = ob.data.shape_keys.key_blocks
            for side in ("Left", "Right"):
                k = kb.get("!ex-eyeBlink" + side)
                if not k: continue
                for df, v in ((0, 0.0), (2, 1.0), (3, 1.0), (6, 0.0)):
                    k.value = v; k.keyframe_insert("value", frame=f + df)
        t += rnd.uniform(2.4, 4.0)

def M_fcurves(act_):
    try: return list(act_.fcurves)
    except AttributeError:
        out = []
        for lay in act_.layers:
            for st in lay.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out
def ease_action(idb, pred=lambda p: True, interp="BEZIER"):
    ad = idb.animation_data
    if not ad or not ad.action: return
    for fc in M_fcurves(ad.action):
        if pred(fc.data_path):
            for kp in fc.keyframe_points: kp.interpolation = interp
for w in WHO:
    for ob in face_objs(w): ease_action(ob.data.shape_keys, lambda p: "eyeBlink" not in p)
    m = BODY[w].material_slots[0].material
    if m: ease_action(m.node_tree)

# ================================================================ tears (old man, last beat)
M_TEAR = bpy.data.materials.new("Tear"); tb = M_TEAR.node_tree.nodes["Principled BSDF"]
tb.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1); tb.inputs["Roughness"].default_value = 0.02
tb.inputs["Transmission Weight"].default_value = 1.0; tb.inputs["IOR"].default_value = 1.33
tb.inputs["Coat Weight"].default_value = 1.0; tb.inputs["Coat Roughness"].default_value = 0.02
def key_vis(o, f, show):
    o.hide_render = not show; o.keyframe_insert("hide_render", frame=f)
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
        pts = [q for q in (surf(eye + side * sx * (0.002 + 0.010 * (i / 8) + 0.004 * (i / 8) ** 2) + Vector((0, 0, -0.011 - 0.045 * (i / 8) - 0.010 * (i / 8) ** 2))) for i in range(9)) if q]
        if len(pts) < 2: continue
        cu = bpy.data.curves.new(f"Tear{sd}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0011; cu.bevel_resolution = 3; cu.use_fill_caps = True
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for i, q in enumerate(pts): sp.points[i].co = (*q, 1); sp.points[i].radius = 0.8 + 1.4 * (i / max(1, len(pts) - 1)) ** 3
        ob = bpy.data.objects.new(f"Tear{sd}", cu); sc.collection.objects.link(ob); cu.materials.append(M_TEAR)
        mw = ob.matrix_world.copy(); ob.parent = arm; ob.parent_type = "BONE"; ob.parent_bone = "head"; upd(); ob.matrix_world = Matrix.Identity(4)
        key_vis(ob, 1, False); key_vis(ob, grow0, True); key_vis(ob, hide_after, False)
        cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=grow0)
        cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=grow1)
fe0, fe1 = SHOT["end"]
add_tears("old", F(t_mom2) - 6, F(t_mom2) - 4, F(t_mom2) + 30, fe1 + 1)

# ================================================================ props + lights per shot
def obj(n): return bpy.data.objects.get(n)
# trophy on the podium (lathe-built gold cup)
import bmesh
prof = [(0.0, 0.0), (0.06, 0.0), (0.06, 0.02), (0.02, 0.04), (0.015, 0.11), (0.05, 0.14), (0.075, 0.2), (0.08, 0.26), (0.0, 0.26)]
bm = bmesh.new(); rings = []
for r_, z_ in prof:
    rings.append([bm.verts.new((r_ * math.cos(a), r_ * math.sin(a), z_)) for a in [i * 2 * math.pi / 32 for i in range(32)]])
for i in range(len(rings) - 1):
    for k in range(32): bm.faces.new((rings[i][k], rings[i][(k + 1) % 32], rings[i + 1][(k + 1) % 32], rings[i + 1][k]))
me = bpy.data.meshes.new("Trophy"); bm.to_mesh(me); bm.free(); me.shade_smooth()
tro = bpy.data.objects.new("Trophy", me); sc.collection.objects.link(tro); me.materials.append(bpy.data.materials["Gold"])
tro.location = (PX + 1.05, 0.12, 1.16); tro.rotation_euler = (math.radians(-15), 0, 0)

sun = obj("Sun"); wbg = sc.world.node_tree.nodes["Background"]
LT = {n: obj(n) for n in ("KLamp", "KWin", "KFill", "SLamp", "SWin", "SFill", "PSpot", "PRim", "PCurtWash", "PFill")}
def key_light(f, **vals):
    for n, (e, col) in vals.items():
        if n == "sun":
            sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
            if col: sun.rotation_euler = col; sun.keyframe_insert("rotation_euler", frame=f)
        elif n == "world":
            wbg.inputs["Strength"].default_value = e; wbg.inputs["Strength"].keyframe_insert("default_value", frame=f)
        else:
            L = LT[n].data; L.energy = e; L.keyframe_insert("energy", frame=f)
            if col: L.color = col; L.keyframe_insert("color", frame=f)
day = dict(sun=(3.5, (math.radians(55), 0, math.radians(200))), world=(0.35, None), KLamp=(25, None), KWin=(220, (0.88, 0.93, 1.0)))
key_light(1, **day)
key_light(SHOT["grown"][0], sun=(0.0, None), world=(0.06, None), KLamp=(70, (1.0, 0.66, 0.36)), KWin=(60, (0.35, 0.45, 0.85)), KFill=(25, None))
# study: the decades pass in the window light (morning gold -> noon white -> evening amber -> late gold)
YL = [(29.9, 230, (1.0, 0.85, 0.62), 0.35), (wt("10") - 0.05, 300, (0.92, 0.96, 1.0), 0.4), (wt("30") - 0.05, 210, (1.0, 0.7, 0.45), 0.25),
      (wt("50") - 0.05, 260, (1.0, 0.82, 0.58), 0.3)]
for t, e, col, wl in YL: key_light(F(t), SWin=(e, col), world=(wl, None), sun=(2.5, (math.radians(50), 0, math.radians(195))))
key_light(SHOT["compare"][0], SWin=(150, (0.95, 0.85, 0.7)), SLamp=(40, None), world=(0.18, None))
key_light(SHOT["journal"][0], SLamp=(45, None))
key_light(SHOT["stage"][0], sun=(0.0, None), world=(0.01, None))
for idb in [o.data for o in bpy.data.objects if o.type == "LIGHT"] + [sc.world.node_tree, sun]:
    ease_action(idb, interp="CONSTANT")
for w in WHO: ease_action(RIG[w], interp="CONSTANT")

# ================================================================ cameras: few cuts, every take keeps moving
cam = bpy.data.objects["Cam"]; cd = cam.data; cam.animation_data_clear(); cd.animation_data_clear(); cam.rotation_mode = "XYZ"
def headp(who, f):
    sc.frame_set(f); upd(); a = RIG[who]
    return a.matrix_world @ a.pose.bones["head"].head + Vector((0, 0, 0.06))
def handp(who, f, side):
    sc.frame_set(f); upd(); a = RIG[who]
    return a.matrix_world @ a.pose.bones[f"wrist.{side}"].tail
def look(loc, tgt): return (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
PATHS = {}
def path(shot, keys, fstop=2.8, focus=None):
    """keys: [(t abs s, loc, tgt, lens)] eased between; focus(f, tgt)->point or None = target"""
    PATHS[shot] = (keys, fstop, focus)
# 1 home: tight on the boy's cracking hands -> pull back + up to reveal mom, then the aunt
f1h = SHOT["home"][0] + 40
bh = headp("boy", f1h); hl = handp("boy", f1h, "L"); hr = handp("boy", f1h, "R"); hc = (hl + hr) / 2
mh = headp("mom", F(5)); ah = headp("aunt", F(9))
path("home", [(0.0, hc + Vector((0.12, 0.55, 0.12)), hc, 50), (2.6, hc + Vector((0.08, 0.75, 0.25)), (hc + bh) / 2, 45),
              (t_stop + 0.2, bh + Vector((0.35, 1.35, 0.1)), (bh + mh) / 2, 35), (9.6, bh + Vector((-0.3, 1.85, 0.3)), (bh + mh + ah) / 3 + Vector((0.05, 0, -0.1)), 24)], 3.2)
# 2 test: medium on his raised hands -> left hand -> right hand -> up to his smile
f2 = SHOT["test"][0] + 90
bh2 = headp("boy", f2); lh = handp("boy", F(16), "L"); rh = handp("boy", F(20), "R")
path("test", [(9.62, bh2 + Vector((0.1, 1.2, -0.05)), bh2 + Vector((0, 0, -0.1)), 40), (12.8, bh2 + Vector((0.05, 0.8, -0.05)), (lh + rh) / 2, 45),
              (t_left - 0.6, lh + Vector((-0.08, 0.78, 0.08)), lh + Vector((0, 0, 0.05)), 50), (t_right - 0.3, lh + Vector((-0.12, 0.82, 0.08)), lh + Vector((0, 0, 0.05)), 50),
              (t_never, rh + Vector((0.08, 0.78, 0.08)), rh + Vector((0, 0, 0.05)), 50), (t_ctrl - 0.8, rh + Vector((0.1, 0.82, 0.08)), rh + Vector((0, 0, 0.05)), 50),
              (23.5, bh2 + Vector((0.0, 0.62, 0.0)), bh2, 60)], 2.6)
# 3 grown: on the young doctor, then swing to reveal the mother-in-law in the foreground
f3 = SHOT["grown"][0] + 30; dh = headp("doc", f3); mlh = headp("mil", F(28))
path("grown", [(23.62, dh + Vector((-0.55, -1.0, -0.12)), dh + Vector((0, 0, -0.22)), 42), (26.9, dh + Vector((-0.6, -1.25, -0.08)), dh + Vector((0, 0, -0.15)), 40),
               (28.1, Vector((KX + 0.25, -1.75, 1.45)), (dh + mlh) / 2 + Vector((0, 0, -0.1)), 30),
               (29.85, dh + Vector((0.65, 0.85, 0.05)), mlh + Vector((0, 0, -0.05)), 45)], 3.5)
# 4 years: low on the desk -> slow crane up (time passing) over the cut from 35 to 83
fh = headp("doc", F(31)); dsk = Vector((SX, 0.55, 0.9))
path("years", [(29.9, Vector((SX + 0.4, -0.5, 1.0)), fh + Vector((0, 0, -0.22)), 34), (T_OLD, Vector((SX + 0.15, -0.62, 1.3)), fh + Vector((0, 0, -0.2)), 34),
               (39.1, Vector((SX - 0.25, -0.75, 1.62)), fh + Vector((0, 0, -0.25)), 32)], 4.0)
# 5 compare: medium -> slow push into his face between the two raised hands
oh = headp("old", F(42))
path("compare", [(39.12, oh + Vector((0.08, -1.35, -0.12)), oh + Vector((0, 0, -0.14)), 38), (t_diff, oh + Vector((0.03, -0.95, -0.05)), oh + Vector((0, 0, -0.06)), 45),
                 (46.6, oh + Vector((0.02, -0.8, -0.03)), oh + Vector((0, 0, -0.03)), 52)], 3.2)
# 6 journal: top-down drift onto the cover
jp = Vector((SX - 0.1, 0.3, 0.77))
path("journal", [(46.62, jp + Vector((0.1, -0.5, 0.42)), jp, 40), (49.35, jp + Vector((0.03, -0.24, 0.26)), jp, 45)], 5.0, focus=lambda f, t: jp)
# 7 stage: wide from the hall, pan with him as he walks into the spotlight
sw0 = headp("old", SHOT["stage"][0] + 2); sw1 = headp("old", SHOT["stage"][1] - 2)
path("stage", [(49.36, Vector((PX + 1.8, -5.2, 0.9)), sw0 + Vector((0.6, 0, -0.5)), 30), (54.15, Vector((PX + 0.9, -3.8, 1.2)), sw1 + Vector((0.2, 0, -0.35)), 40)], 4.0)
# 8 end: medium on him at the podium -> slow push into the face (emotion)
eh = headp("old", F(56))
path("end", [(54.2, eh + Vector((-0.25, -1.3, -0.2)), eh + Vector((0, 0, -0.2)), 45), (t_mom2 - 0.3, eh + Vector((-0.12, -0.8, -0.05)), eh + Vector((0, 0, -0.03)), 60),
             (DUR + TAIL, eh + Vector((-0.08, -0.62, 0.0)), eh + Vector((0, 0, 0.0)), 72)], 2.4)

# catch light by the lens on every face shot
cl = bpy.data.lights.new("CatchCam", "AREA"); cl.size = 0.4; cl.color = (1.0, 0.93, 0.85)
clo = bpy.data.objects.new("CatchCam", cl); sc.collection.objects.link(clo); clo.visible_camera = False
for n, (f0, f1) in SHOT.items():
    keys, fstop, focus = PATHS[n]
    tk = [F(k[0]) for k in keys]
    for f in range(f0, f1 + 1):
        i = max(0, min(len(keys) - 2, max(j for j in range(len(keys)) if tk[j] <= f) if f >= tk[0] else 0))
        a, b = keys[i], keys[i + 1]; u = smooth((f - tk[i]) / max(1, tk[i + 1] - tk[i]))
        loc = a[1].lerp(b[1], u); tgt = a[2].lerp(b[2], u); lens = a[3] + (b[3] - a[3]) * u
        hs = 0.004 * math.sin(f * 0.13) + 0.002 * math.sin(f * 0.37)                       # slight handheld drift
        loc = loc + Vector((hs, 0, 0.6 * hs))
        cam.location = loc; cam.rotation_euler = look(loc, tgt); cd.lens = lens
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cd.keyframe_insert("lens", frame=f)
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        fp = focus(f, tgt) if focus else tgt + (loc - tgt).normalized() * 0.08
        cd.dof.focus_distance = (fp - loc).length
        cd.dof.keyframe_insert("aperture_fstop", frame=f); cd.dof.keyframe_insert("focus_distance", frame=f); cd.dof.keyframe_insert("use_dof", frame=f)
        if f == f0 or f % 3 == 0:
            clo.location = loc + Vector((0.12, 0, 0.12)); clo.rotation_euler = look(clo.location, tgt)
            clo.keyframe_insert("location", frame=f); clo.keyframe_insert("rotation_euler", frame=f)
            cl.energy = 0 if n in ("journal", "stage") else 5; cl.keyframe_insert("energy", frame=f)

# ================================================================ render settings + save
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
r.resolution_x = WIDTH; r.resolution_y = int(WIDTH * 16 / 9) // 2 * 2; r.resolution_percentage = 100
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "renders", "shots_knuckle.blend"))
json.dump({n: list(v) for n, v in SHOT.items()}, open(os.path.join(HERE, "voice", "shots.json"), "w"))
print("FRAMES", N, "SHOTS", SHOT)
if FRAMES != "none":
    os.makedirs(OUT, exist_ok=True)
    if FRAMES == "mid": fl = [(n, (a + b) // 2) for n, (a, b) in SHOT.items()]
    elif FRAMES == "ends": fl = [(n + s, f) for n, (a, b) in SHOT.items() for s, f in (("_a", a + 2), ("_b", b - 2))]
    else: fl = [(f"f{int(x):04d}", int(x)) for x in FRAMES.split(",")]
    for nm, f in fl:
        sc.frame_set(f); r.filepath = os.path.join(OUT, nm + ".png"); bpy.ops.render.render(write_still=True); print("RENDERED", nm, f, flush=True)
