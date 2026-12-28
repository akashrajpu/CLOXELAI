# "The Olympic Nap" (1904) - 10 moving takes cut on voice/words.json.
# Opens renders/set_marathon.blend, keys poses, mocap, faces, props, lights, cameras; saves renders/shots_marathon.blend.
# Run: blender -b renders/set_marathon.blend -P shots_marathon.py -- <out_dir> <samples> <width> <frames|mid|ends|none>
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
GX, RX, SX = 0.0, 40.0, -40.0

W = json.load(open(os.path.join(HERE, "voice", "words.json")))
def wt(word, after=0.0):
    for x in W:
        if x["s"] >= after and x["w"].strip(".,?!\"'").lower() == word.lower(): return x["s"]
    raise KeyError(word)

# ================================================================ shot table (each beat starts on its first word)
SH = [("broke", 0.0), ("road", wt("It's")), ("shorts", wt("cut") - 0.12), ("run", wt("In")), ("orchard", wt("So")),
      ("rotten", wt("They")), ("nap", wt("He", 24)), ("wake", wt("When")), ("again", wt("he", 30.5)), ("finish", wt("And", 31.5))]
SHOT = {}
for i, (n, t) in enumerate(SH):
    f0 = F(t); f1 = F(SH[i + 1][1]) - 1 if i + 1 < len(SH) else N
    SHOT[n] = (f0, f1)
def T0(n): return (SHOT[n][0] - 1) / FPS

# ================================================================ characters
WHO = ("felix", "dealer", "runner")
RIG = {w: bpy.data.objects[w.capitalize() + "_rig"] for w in WHO}
BODY = {w: bpy.data.objects[w.capitalize() + "_body"] for w in WHO}
for r in RIG.values():
    r.animation_data_clear(); r.location = (0, 0, 0); r.rotation_euler = (0, 0, 0)
upd()
SAVED = {}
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
SEAT = {}; HIPZ = {}
for w in ("felix", "dealer"):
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
GRIP = {"1": (30, 30, 20), "2": (40, 55, 35), "3": (45, 55, 35), "4": (48, 55, 35), "5": (50, 55, 35)}   # holding an apple
SAVED_ARM_Q = {RIG[w].name: {n: SAVED[w][n][0] for n in SAVED[w]} for w in WHO}
def fingers(arm, side, shape, k=1.0):
    for f, angs in shape.items():
        for j, a in zip((1, 2, 3), angs):
            pb = arm.pose.bones.get(f"finger{f}-{j}.{side}")
            if pb: pb.rotation_quaternion = SAVED_ARM_Q[arm.name][pb.name].slerp(Euler((math.radians(a), 0, 0)).to_quaternion(), k)

FAR = (500, 0, 0)
def key_rig(who, f, loc, rz, rx=0.0):
    r = RIG[who]; r.location = loc; r.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    r.keyframe_insert("location", frame=f); r.keyframe_insert("rotation_euler", frame=f)
for w in WHO: key_rig(w, 1, FAR, 0)
KEYB = ["head", "neck01", "neck02", "spine01", "spine02", "spine03", "spine04", "spine05"] + \
       [f"{b}.{s}" for b in ("shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist") for s in "LR"] + \
       [f"{n}.{s}" for n in FINGERS for s in "LR"]
def act(who, shot, loc, rz, seated=False, rx=0.0, a=None, b=None, head=None, arms=None, hands=None, sway=1.0, hunch=None, breath=1.0):
    """Hold pose with life for frames [a,b]. head(t)->(nod,yaw,tilt); arms(t)->{bone:(dir in character frame, weight)};
    hands(t)->[(side, shape, k)]; hunch(t)->deg forward bend of the spine; rx = -90 lies him on his back (head to +Y)."""
    f0, f1 = SHOT[shot]; fa = a or f0; fb = b or f1
    arm = RIG[who]; z = 0.0
    if seated: z = loc[2] + 0.06 - HIPZ[who]; loc = (loc[0], loc[1], 0)
    key_rig(who, fa, (loc[0], loc[1], loc[2] + z), rz, rx); key_rig(who, fb + 1, FAR, 0)
    R = Euler((math.radians(rx), 0, math.radians(rz))).to_matrix(); ph = rnd.uniform(0, 6)
    sc.frame_set(fa); upd()
    for f in range(fa, fb + 1):
        t = (f - 1) / FPS; lt = (f - fa) / FPS
        reset(who)
        if seated:
            for n, q in SEAT[who].items(): arm.pose.bones[n].rotation_quaternion = q
        nod, yaw, tilt = head(t) if head else (0, 0, 0)
        n_ = math.radians(nod + sway * 1.5 * math.sin(0.9 * lt + ph))
        y_ = math.radians(yaw + sway * 1.2 * math.sin(0.5 * lt + ph * 1.7))
        t_ = math.radians(tilt + sway * 1.2 * math.sin(0.6 * lt + ph * 2))
        P = arm.pose.bones
        P["head"].rotation_quaternion = SAVED[who]["head"][0] @ Euler((n_ * 0.7, y_ * 0.65, t_)).to_quaternion()
        P["neck01"].rotation_quaternion = SAVED[who]["neck01"][0] @ Euler((n_ * 0.3, y_ * 0.35, 0)).to_quaternion()
        hb = math.radians(hunch(t)) if hunch else 0.0
        br = math.radians(breath * 0.9 * math.sin(2 * math.pi * 0.27 * lt))
        for sp, k in (("spine01", 0.25), ("spine02", 0.25), ("spine03", 0.25), ("spine04", 0.25)):
            P[sp].rotation_quaternion = SAVED[who][sp][0] @ Euler((br + hb * k, 0, 0)).to_quaternion()
        if arms:
            upd()
            for bn, (d, wgt) in arms(t).items():
                pb = P[bn]; q0 = pb.rotation_quaternion.copy()
                aim_world(arm, pb, R @ Vector(d)); pb.rotation_quaternion = q0.slerp(pb.rotation_quaternion, max(0.0, min(1.0, wgt)))
        if hands:
            for side, shape, k in hands(t): fingers(arm, side, shape, k)
        for n in KEYB + (list(SEAT[who]) if seated else []):
            pb = P.get(n)
            if pb: pb.keyframe_insert("rotation_quaternion", frame=f)
        if f in (fa, fb):
            for pb in P: pb.keyframe_insert("rotation_quaternion", frame=f); pb.keyframe_insert("location", frame=f)   # hold every bone: no drift from neighbour shots
    reset(who)
    for pb in arm.pose.bones: pb.keyframe_insert("rotation_quaternion", frame=fb + 1)
    arm.pose.bones["root"].keyframe_insert("location", frame=fb + 1)

def move(who, shot, clip, start, heading, speed=1.0, src_from=0.0, a=None, b=None):
    """real mocap (root motion, feet planted) for frames [a,b] of a shot, then back to rest + FAR"""
    f0, f1 = SHOT[shot]; fa = a or f0; fb = b or f1
    key_rig(who, fa, (0, 0, 0), 0); key_rig(who, fb + 1, FAR, 0)
    sc.frame_set(fa); upd()
    cl = M.load_bvh(os.path.join(HERE, "mocap", clip + ".bvh"))
    M.apply(RIG[who], cl, frame_start=fa, frames=fb - fa + 1, fps=FPS, start=start, heading=heading, speed=speed, src_from=src_from, plant=True)
    reset(who)
    for pb in RIG[who].pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=fb + 1); pb.keyframe_insert("location", frame=fb + 1)

def E(t, a, b): return ramp(t, a, b)
def weighted(d, k): return [(n, v, wg * k) for n, (v, wg) in d.items()]
def mix(*parts):
    """blend several weighted arm targets per bone: direction = weighted average, weight = clamp(sum)"""
    acc = {}
    for part in parts:
        items = part if isinstance(part, list) else [(n, v, wg) for n, (v, wg) in part.items()]
        for n, v, wg in items:
            if wg <= 1e-4: continue
            a = acc.setdefault(n, [Vector((0, 0, 0)), 0.0]); a[0] += Vector(v).normalized() * wg; a[1] += wg
    return {n: (d / max(w, 1e-6), min(1.0, w)) for n, (d, w) in acc.items()}
def hands_front(side, lift=0.0, spread=1.0):
    sx = 1 if side == "L" else -1
    up = Vector((sx * 0.20, -0.42, -0.88)); fo = Vector((-sx * 0.32 * spread, -0.88, 0.30 + lift))
    return {f"upperarm01.{side}": (up, 1), f"upperarm02.{side}": (up, 1), f"lowerarm01.{side}": (fo, 1)}
def hands_face(side, spread=1.0):
    sx = 1 if side == "L" else -1
    up = Vector((sx * 0.30, -0.55, -0.62)); fo = Vector((-sx * 0.12 * spread, -0.55, 0.85))
    return {f"upperarm01.{side}": (up, 1), f"upperarm02.{side}": (up, 1), f"lowerarm01.{side}": (fo, 1)}
def to_mouth(side):
    sx = 1 if side == "L" else -1
    up = Vector((sx * 0.25, -0.45, -0.75)); fo = Vector((-sx * 0.45, -0.35, 0.82))
    return {f"upperarm01.{side}": (up, 1), f"upperarm02.{side}": (up, 1), f"lowerarm01.{side}": (fo, 1)}
def look_at_hand(side):
    sx = 1 if side == "L" else -1
    up = Vector((sx * 0.25, -0.55, -0.75)); fo = Vector((-sx * 0.25, -0.9, 0.35))
    return {f"upperarm01.{side}": (up, 1), f"upperarm02.{side}": (up, 1), f"lowerarm01.{side}": (fo, 1)}
def belly(side):
    sx = 1 if side == "L" else -1
    up = Vector((sx * 0.18, -0.30, -0.93)); fo = Vector((-sx * 0.92, -0.38, 0.10))
    return {f"upperarm01.{side}": (up, 1), f"upperarm02.{side}": (up, 1), f"lowerarm01.{side}": (fo, 1)}
def on_hips(side):
    sx = 1 if side == "L" else -1
    up = Vector((sx * 0.75, 0.15, -0.65)); fo = Vector((-sx * 0.55, 0.05, -0.83))
    return {f"upperarm01.{side}": (up, 1), f"upperarm02.{side}": (up, 1), f"lowerarm01.{side}": (fo, 1)}

# ---------------------------------------------------------------- 1. BROKE (gambling table, night: he loses it all)
t_lost, t_all, t_money, t_life = wt("lost"), wt("all"), wt("money"), wt("life")
act("felix", "broke", (GX, -0.70, 0.46), 180, seated=True,
    head=lambda t: (6 - 6 * E(t, t_all - 0.3, t_all + 0.2) + 22 * E(t, t_money + 0.6, t_life), -8 * E(t, t_lost, t_lost + 0.4), 0),
    arms=lambda t: mix(weighted(hands_front("L", -0.1), 1 - E(t, 2.6, 3.4)), weighted(hands_front("R", -0.1), 1 - E(t, 2.6, 3.4)),
                       weighted(hands_face("L", 2.2), E(t, 2.6, 3.4)), weighted(hands_face("R", 2.2), E(t, 2.6, 3.4))),
    hands=lambda t: [("L", OPEN, 1.0), ("R", OPEN, 1.0)], hunch=lambda t: 8 + 10 * E(t, t_money + 0.6, t_life))
act("dealer", "broke", (GX, 0.92, 0.46), 0, seated=True,
    head=lambda t: (8, 0, 3 * math.sin(2 * math.pi * 0.8 * t)),
    arms=lambda t: mix(weighted(hands_front("L", -0.15, 1.6), 0.55 + 0.45 * math.sin(2 * math.pi * 0.7 * t) ** 2 * E(t, t_lost - 0.2, t_lost + 0.2)),
                       weighted(hands_front("R", -0.15, 1.6), 0.55 + 0.45 * math.sin(2 * math.pi * 0.7 * t + 1) ** 2 * E(t, t_lost - 0.2, t_lost + 0.2))),
    hands=lambda t: [("L", GRIP, 0.6), ("R", GRIP, 0.6)])

# ---------------------------------------------------------------- 2. ROAD (on foot to St. Louis, long trousers)
move("felix", "road", "walk_long", (RX - 24.9, -0.45), (1.0, 0.0), speed=0.62)

# ---------------------------------------------------------------- 3. SHORTS (start line: the home-made shorts)
t_shorts = wt("shorts")
act("felix", "shorts", (SX + 1.6, -0.9, 0), 0,
    head=lambda t: (14 - 22 * E(t, t_shorts - 0.2, t_shorts + 0.6), 0, 4 * E(t, t_shorts, t_shorts + 0.6)),
    arms=lambda t: {**on_hips("L"), **on_hips("R")}, hands=lambda t: [("L", OPEN, 0.6), ("R", OPEN, 0.6)])
act("runner", "shorts", (SX + 3.1, 0.4, 0), -25, head=lambda t: (4, -25, 0), sway=0.8)

# ---------------------------------------------------------------- 4. RUN (the race; getting hungry)
move("felix", "run", "run_jog", (RX - 5.5, -0.3), (1.0, 0.0), speed=0.55)

# ---------------------------------------------------------------- 5-6. ORCHARD + ROTTEN (eats apples; they're rotten; cramps)
t_ate, t_rot, t_stom = wt("ate"), wt("rotten"), wt("stomach")
BITES = [t_ate - 0.05, t_ate + 0.75]
orch_head = lambda t: (6 + 10 * E(t, wt("They") - 0.1, t_rot) + 14 * E(t, t_stom, t_stom + 0.5),
                       0, -4 * E(t, t_rot, t_rot + 0.4))
def orch_arms(t):
    eat = E(t, 18.6, 19.4) * (1 - E(t, wt("They") - 0.1, wt("They") + 0.4))
    look = E(t, wt("They") - 0.1, wt("They") + 0.4) * (1 - E(t, t_stom - 0.3, t_stom + 0.2))
    bel = E(t, t_stom - 0.3, t_stom + 0.2)
    return mix(weighted(to_mouth("R"), eat), weighted(look_at_hand("R"), look), weighted(belly("R"), bel), weighted(belly("L"), bel))
for nm in ("orchard", "rotten"):
    act("felix", nm, (RX + 8.0, 4.75, 0), 0, head=orch_head, arms=orch_arms,
        hands=lambda t: [("R", GRIP, 1.0 - E(t, t_stom - 0.3, t_stom + 0.2)), ("L", OPEN, 0.6)],
        hunch=lambda t: 22 * E(t, t_stom - 0.2, t_stom + 0.5), breath=1.6)

# ---------------------------------------------------------------- 7-8. NAP + WAKE (asleep by the road; a rival runs past)
t_asleep, t_olym, t_woke = wt("asleep"), wt("Olympics"), wt("woke")
NAP = (RX + 25.2, 2.15, 0.105)
nap_arms = lambda t: mix(belly("L"), weighted(belly("R"), 0.5))
act("felix", "nap", NAP, 0, rx=-90, head=lambda t: (-6 + 8 * E(t, t_asleep - 0.3, t_asleep + 0.5), 12 * E(t, t_asleep, t_asleep + 0.8), 0),
    arms=nap_arms, hands=lambda t: [("L", OPEN, 1.0), ("R", OPEN, 1.0)], sway=0.4, breath=2.2)
act("felix", "wake", NAP, 0, rx=-90, head=lambda t: (2 - 26 * E(t, t_woke + 0.1, t_woke + 0.6), 12 * (1 - E(t, t_woke, t_woke + 0.4)), 0),
    arms=nap_arms, hands=lambda t: [("L", OPEN, 1.0), ("R", OPEN, 1.0)], sway=0.6, breath=1.5)
fr0 = F(t_olym - 0.9); fr1 = SHOT["nap"][1]
move("runner", "nap", "run_fast", (RX + 17.0, -0.7), (1.0, 0.0), speed=0.5, a=fr0, b=fr1)

# ---------------------------------------------------------------- 9. AGAIN (he gets up and runs on)
move("felix", "again", "run_jog", (RX + 21.5, -0.2), (1.0, 0.0), speed=1.0)

# ---------------------------------------------------------------- 10. FINISH (into the stadium: fourth)
ff0, ff1 = SHOT["finish"]
fend = min(ff1, ff0 + int(1.55 / 0.85 * FPS))
move("felix", "finish", "run_jog", (SX - 4.2, -0.4), (1.0, 0.05), speed=0.85, b=fend)

# ================================================================ faces
def sym(**kw):
    out = {}
    for k, v in kw.items():
        if k.endswith("_"): out[k[:-1] + "Left"] = v; out[k[:-1] + "Right"] = v
        else: out[k] = v
    return out
EXPR = {
    "neutral":  sym(mouthSmile_=0.10),
    "hopeful":  sym(mouthSmile_=0.45, browInnerUp=0.5, browOuterUp_=0.3, eyeWide_=0.2),
    "shock":    sym(eyeWide_=1.0, browInnerUp=1.3, browOuterUp_=1.2, jawOpen=0.55, mouthFunnel=0.3),
    "sad":      sym(browInnerUp=1.1, mouthFrown_=0.9, mouthPress_=0.3, eyeSquint_=0.2, eyeLookDown_=0.3),
    "tired":    sym(eyeSquint_=0.45, eyeBlink_=0.25, browInnerUp=0.3, mouthFrown_=0.2, jawOpen=0.08),
    "determined": sym(browDown_=0.7, mouthPress_=0.5, mouthSmile_=0.2, eyeSquint_=0.25, jawForward=0.15),
    "proud":    sym(mouthSmile_=0.85, cheekSquint_=0.55, eyeSquint_=0.3, browOuterUp_=0.4, jawForward=0.1),
    "focus":    sym(browDown_=0.45, eyeSquint_=0.35, mouthPress_=0.3),
    "hungry":   sym(browInnerUp=0.6, mouthFrown_=0.3, eyeLookDown_=0.2, mouthPucker=0.2),
    "happy":    sym(mouthSmile_=0.95, cheekSquint_=0.8, eyeSquint_=0.5, browOuterUp_=0.45, browInnerUp=0.2, jawOpen=0.3,
                    mouthUpperUp_=0.35, mouthLowerDown_=0.35),
    "chew":     sym(mouthSmile_=0.6, cheekSquint_=0.5, eyeSquint_=0.4, cheekPuff=0.35, mouthPress_=0.3),
    "disgust":  sym(noseSneer_=1.2, mouthUpperUp_=0.9, browDown_=0.9, eyeSquint_=0.7, mouthFrown_=0.6, jawOpen=0.15, mouthStretch_=0.3),
    "pain":     sym(browInnerUp=1.2, browDown_=0.6, eyeSquint_=0.9, mouthStretch_=0.7, mouthFrown_=0.6, jawOpen=0.2, noseSneer_=0.4),
    "asleep":   sym(eyeBlink_=1.0, jawOpen=0.12, mouthSmile_=0.05, browInnerUp=0.1),
    "excited":  sym(mouthSmile_=1.2, cheekSquint_=0.7, eyeWide_=0.6, browOuterUp_=1.0, browInnerUp=0.6, jawOpen=0.5,
                    mouthLowerDown_=0.5, mouthUpperUp_=0.3),
}
def face_objs(who):
    pre = who.capitalize() + "_"
    return [BODY[who]] + [o for o in bpy.data.objects if o.name.startswith(pre) and o.type == "MESH" and o.data.shape_keys and o != BODY[who]]
def key_expr(who, f, name, strength=1.0, extra=None, blink=False):
    want = dict(EXPR[name]); want.update(extra or {})
    for ob in face_objs(who):
        for k in ob.data.shape_keys.key_blocks:
            if k.name.startswith("!ex-") and (blink or "eyeBlink" not in k.name):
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
TL = [
    ("felix", [(0, "hopeful", 1.0), (t_all - 0.1, "shock", 1.0), (t_money + 0.7, "sad", 1.1),
               (T0("road"), "tired", 1.0), (wt("hitchhike") - 0.2, "determined", 0.8),
               (T0("shorts"), "proud", 1.0), (T0("run"), "focus", 0.9), (wt("hungry") - 0.2, "hungry", 1.0),
               (T0("orchard"), "happy", 0.9), (t_ate + 0.2, "chew", 1.0), (t_rot - 0.15, "disgust", 1.1), (t_stom - 0.1, "pain", 1.1),
               (T0("again"), "determined", 1.0), (T0("finish"), "excited", 1.0)]),
    ("dealer", [(0, "hopeful", 0.6), (t_all, "happy", 1.0)]),
    ("runner", [(0, "neutral", 1.0), (T0("shorts"), "focus", 0.6)]),
]
for w in WHO: key_expr(w, 1, "neutral", blink=True)
for who, seq in TL:
    for t, e, s in seq: key_expr(who, F(t), e, s)
# chewing: jaw open/close twice a second after each bite
for f in range(F(t_ate + 0.25), F(wt("They") - 0.15), 3):
    ph = ((f - F(t_ate + 0.25)) / FPS) * 2 * math.pi * 2.2
    key_expr("felix", f, "chew", 1.0, {"jawOpen": 0.1 + 0.18 * (0.5 + 0.5 * math.sin(ph))})
# eyes: closed for the nap (tired droop before), open wide on "woke"
EYE = [(T0("nap"), 0.55), (t_asleep - 0.2, 0.6), (t_asleep + 0.3, 1.0), (t_woke - 0.05, 1.0), (t_woke + 0.15, 0.0)]
def key_eyes(who, f, v):
    for ob in face_objs(who):
        for side in ("Left", "Right"):
            k = ob.data.shape_keys.key_blocks.get("!ex-eyeBlink" + side)
            if k: k.value = v; k.keyframe_insert("value", frame=f)
key_eyes("felix", SHOT["nap"][0] - 1, 0.0)
for t, v in EYE: key_eyes("felix", F(t), v)
for f, e in ((F(t_woke + 0.1), "shock"),): key_expr("felix", f, e, 1.1)
key_eyes("felix", F(t_woke + 0.15) + 1, 0.0)
NOBLINK = (SHOT["nap"][0] - 2, F(t_woke + 0.3))
# blinks
for w in WHO:
    t = rnd.uniform(0.8, 2.0)
    while t < DUR + TAIL - 0.3:
        f = F(t)
        if not (w == "felix" and NOBLINK[0] <= f <= NOBLINK[1]):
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


# ================================================================ props: home-made shorts, apple in the hand
def obj(n): return bpy.data.objects.get(n)
def key_vis(o, f, show):
    o.hide_render = not show; o.keyframe_insert("hide_render", frame=f)
    o.hide_viewport = not show; o.keyframe_insert("hide_viewport", frame=f)
long_suit = [o for o in bpy.data.objects if o.type == "MESH" and "casualsuit01" in o.name and o.parent == RIG["felix"]]
shorts = obj("Felix_Shorts")
for o in long_suit: key_vis(o, 1, True); key_vis(o, SHOT["shorts"][0], False)
key_vis(shorts, 1, False); key_vis(shorts, SHOT["shorts"][0], True)
key_vis(obj("Felix_Bib"), 1, False); key_vis(obj("Felix_Bib"), SHOT["shorts"][0], True)          # race number only from the start line on
src = next(o for o in obj("AppleSrc").children if o.type == "MESH")
def apple_copy(name, mat=None):
    me = src.data.copy() if mat else src.data
    if mat: me.materials.clear(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.scale = (0.95,) * 3; return o
rot = bpy.data.materials.new("RottenApple"); nt = rot.node_tree; bs = nt.nodes["Principled BSDF"]
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18.0
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.10, 0.05, 0.02, 1); cr.color_ramp.elements[1].color = (0.42, 0.22, 0.06, 1)
nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.85
A_GOOD = apple_copy("HandApple"); A_ROT = apple_copy("HandAppleRot", rot); A_DROP = apple_copy("DroppedApple", rot)
for o in (A_GOOD, A_ROT, A_DROP): key_vis(o, 1, False)
fo0 = SHOT["orchard"][0]; f_rot = F(t_rot - 0.15); f_drop = F(t_stom + 0.1)
key_vis(A_GOOD, fo0, True); key_vis(A_GOOD, f_rot, False); key_vis(A_ROT, f_rot, True); key_vis(A_ROT, f_drop, False)
key_vis(A_DROP, f_drop, True); key_vis(A_DROP, SHOT["rotten"][1] + 1, False)
A_DROP.location = (RX + 8.22, 4.42, 0.04); A_DROP.keyframe_insert("location", frame=f_drop)
arm = RIG["felix"]
for f in range(fo0, f_drop + 1):
    sc.frame_set(f); upd()
    P = arm.pose.bones; Mw = arm.matrix_world
    w = Mw @ P["wrist.R"].head; k2 = Mw @ P["finger3-1.R"].head; k5 = Mw @ P["finger5-1.R"].head; k1 = Mw @ P["finger2-1.R"].head
    palm_n = (k2 - w).cross(k5 - k1).normalized()
    p = (w + k2) / 2 * 0.5 + k2 * 0.5 + palm_n * 0.035
    for o in (A_GOOD, A_ROT): o.location = p; o.keyframe_insert("location", frame=f)
for o in (A_GOOD, A_ROT, A_DROP):
    ease_action(o, interp="CONSTANT")

# ================================================================ physics: nothing passes through anything
sys.path.insert(0, HERE); import physics as PH
b0, b1 = SHOT["broke"]; fr = list(range(b0, b1 + 1))
TB = [PH.obj_bvh(obj(n)) for n in ("PTableTop", "PTableFelt", "PTableLeg", "PTableFoot")]
for who, ch, fwd in (("felix", "PChair0", (0, 1, 0)), ("dealer", "PChair1", (0, -1, 0))):
    PH.sit(RIG[who], obj(ch), [b0], fr, fwd, table=TB)
table_props = ["PTableTop", "PTableFelt", "PTableLeg", "PTableFoot", "Purse", "Whiskey", "Glass"] + \
    [o.name for o in bpy.data.objects if o.name.startswith(("PotCoin", "Stack", "CardF", "CardD", "Card"))]
TP = [(n, PH.obj_bvh(obj(n))) for n in table_props if obj(n)]
for who in ("felix", "dealer"): PH.lift_arms(RIG[who], fr, TP)
for who, ch in (("felix", "PChair0"), ("dealer", "PChair1")):
    left = PH.report(RIG[who], fr[::3], TP + [(ch, PH.obj_bvh(obj(ch)))])
    print("PHYS", who, "remaining", len(left), left[:6], flush=True)
ft = obj("FinishTape")
if ft: ft.hide_render = True; ft.hide_viewport = True                       # Hicks broke the tape hours earlier

# ================================================================ lights per shot
sun = obj("Sun"); wbg = sc.world.node_tree.nodes["Background"]
def key_env(f, sun_e, world_s):
    sun.data.energy = sun_e; sun.data.keyframe_insert("energy", frame=f)
    wbg.inputs["Strength"].default_value = world_s; wbg.inputs["Strength"].keyframe_insert("default_value", frame=f)
key_env(1, 0.0, 0.02)                         # night interior
key_env(SHOT["road"][0], 3.0, 0.35)           # hot afternoon outside
for idb in [sun.data, sc.world.node_tree]: ease_action(idb, interp="CONSTANT")
for w in WHO: ease_action(RIG[w], lambda p: p in ("location", "rotation_euler"), interp="CONSTANT")
# rigs moved every frame by mocap keep their per-frame keys; CONSTANT only matters between sparse keys

# ================================================================ cameras: few cuts, every take moves
cam = bpy.data.objects["Cam"]; cd = cam.data; cam.animation_data_clear(); cd.animation_data_clear(); cam.rotation_mode = "XYZ"
def headp(who, f):
    sc.frame_set(f); upd(); a = RIG[who]
    return a.matrix_world @ a.pose.bones["head"].head + a.matrix_world.to_3x3() @ Vector((0, 0, 0.06)).normalized() * 0.06
def look(loc, tgt): return (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
PATHS = {}
def path(shot, keys, fstop=2.8, focus=None): PATHS[shot] = (keys, fstop, focus)
V = Vector
# 1 broke: over the dealer's shoulder -> push into Felix's face as he loses everything
fh = headp("felix", SHOT["broke"][0] + 30)
path("broke", [(0.0, V((GX - 0.62, 1.30, 1.42)), fh + V((0, 0, -0.18)), 30), (2.6, V((GX - 0.55, 0.42, 1.25)), fh + V((0, 0, -0.10)), 40),
               (T0("road") - 0.03, V((GX - 0.36, 0.28, 1.14)), headp("felix", SHOT["broke"][1] - 2) + V((0, 0, -0.02)), 48)], 2.6)
# 2 road: side tracking shot, the St. Louis sign slides through the foreground
r0, r1 = SHOT["road"]; rh = [headp("felix", f) for f in (r0 + 1, (r0 + r1) // 2, r1 - 1)]
path("road", [(T0("road"), rh[0] + V(( 1.2, -5.2, -0.15)), rh[0] + V((0.5, 0, -0.35)), 36),
              ((T0("road") + T0("shorts")) / 2, rh[1] + V((1.0, -4.6, -0.2)), rh[1] + V((0.4, 0, -0.35)), 38),
              (T0("shorts") - 0.03, rh[2] + V((0.7, -3.6, -0.25)), rh[2] + V((0.2, 0, -0.3)), 42)], 4.0)
# 3 shorts: low on the cut-off trousers -> tilt + rise to his proud face, banner behind
sh_h = headp("felix", SHOT["shorts"][0] + 20)
path("shorts", [(T0("shorts"), V((SX + 1.75, -2.25, 0.55)), V((SX + 1.6, -0.9, 0.55)), 35), (t_shorts + 0.15, V((SX + 1.75, -2.35, 0.75)), V((SX + 1.6, -0.9, 0.8)), 35),
                (T0("run") - 0.03, V((SX + 2.1, -3.2, 1.5)), sh_h + V((0, 0, -0.1)), 34)], 3.2)
# 4 run: tracking from ahead and to the side
u0, u1 = SHOT["run"]; uh = [headp("felix", f) for f in (u0 + 1, (u0 + u1) // 2, u1 - 1)]
path("run", [(T0("run"), uh[0] + V((3.0, -1.7, -0.25)), uh[0] + V((0, 0, -0.35)), 38), ((T0("run") + T0("orchard")) / 2, uh[1] + V((2.7, -1.8, -0.2)), uh[1] + V((0, 0, -0.3)), 40),
             (T0("orchard") - 0.03, uh[2] + V((2.3, -1.9, -0.1)), uh[2] + V((0, 0, -0.2)), 42)], 4.0)
# 5 orchard: from the road, reveal the apple trees -> push in as he bites
oh = headp("felix", SHOT["orchard"][0] + 40)
path("orchard", [(T0("orchard"), V((RX + 7.2, 0.1, 1.45)), V((RX + 8.3, 5.6, 1.9)), 26), (t_ate - 0.2, V((RX + 7.8, 2.4, 1.5)), oh + V((0, 0, -0.1)), 36),
                 (T0("rotten") - 0.03, V((RX + 8.0, 3.35, 1.52)), oh + V((0, 0, -0.06)), 45)], 3.2)
# 6 rotten: close on the rotten apple + disgust -> pull back as the cramps hit
rh6 = headp("felix", SHOT["rotten"][0] + 5)
path("rotten", [(T0("rotten"), rh6 + V((-0.42, -1.15, -0.12)), rh6 + V((0, 0, -0.2)), 42), (t_stom - 0.1, rh6 + V((-0.36, -1.05, -0.14)), rh6 + V((0, 0, -0.2)), 44),
                (T0("nap") - 0.03, rh6 + V((0.25, -1.45, -0.25)), rh6 + V((0, 0, -0.35)), 40)], 2.8)
# 7 nap: above his sleeping face -> crane up and back: the road, a rival running past
fp = headp("felix", SHOT["nap"][0] + 10)
path("nap", [(T0("nap"), fp + V((0.30, -0.40, 0.55)), fp, 45), (t_asleep + 0.4, fp + V((0.42, -0.55, 0.70)), fp, 42),
             (t_olym - 0.6, fp + V((0.9, -0.2, 1.25)), fp + V((-0.3, -1.2, -0.1)), 32), (T0("wake") - 0.03, V((RX + 28.4, 4.0, 2.1)), V((RX + 23.6, -0.2, 0.55)), 26)], 4.0)
# 8 wake: close on his eyes snapping open
fw = headp("felix", SHOT["wake"][1] - 2)
path("wake", [(T0("wake"), fp + V((0.22, -0.32, 0.42)), fp, 52), (t_woke + 0.15, fp + V((0.24, -0.36, 0.46)), fp, 52),
              (T0("again") - 0.03, fw + V((0.4, -0.85, 0.55)), fw, 40)], 2.8)
# 9 again: low, ahead of him as he runs on
g0, g1 = SHOT["again"]; gh = [headp("felix", f) for f in (g0 + 1, g1 - 1)]
path("again", [(T0("again"), gh[0] + V((3.2, -1.4, -0.95)), gh[0] + V((0, 0, -0.45)), 32), (T0("finish") - 0.03, gh[1] + V((2.6, -1.5, -0.85)), gh[1] + V((0, 0, -0.35)), 35)], 4.5)
# 10 finish: he runs in toward us -> the camera turns to the results board: 4. F. CARVAJAL
fh0 = headp("felix", SHOT["finish"][0] + 2); fh1 = headp("felix", fend - 2)
BOARD = V((SX + 0.9, -3.15, 1.3))
path("finish", [(T0("finish"), V((SX + 4.2, -3.3, 1.25)), fh0 + V((0, 0, -0.3)), 34), (wt("fourth") - 0.25, V((SX + 3.9, -3.25, 1.3)), fh1 + V((0, 0, -0.25)), 36),
                (wt("fourth") + 0.6, V((SX + 3.0, -3.2, 1.3)), BOARD + V((0.05, 0, -0.1)), 38), (DUR + TAIL, V((SX + 2.55, -3.17, 1.15)), V((SX + 0.95, -3.15, 1.05)), 44)], 5.0)
cl = bpy.data.lights.new("CatchCam", "AREA"); cl.size = 0.4; cl.color = (1.0, 0.93, 0.85)
clo = bpy.data.objects.new("CatchCam", cl); sc.collection.objects.link(clo); clo.visible_camera = False
FACE = {"broke", "shorts", "orchard", "rotten", "nap", "wake"}
for n, (f0, f1) in SHOT.items():
    keys, fstop, focus = PATHS[n]
    tk = [F(k[0]) for k in keys]
    for f in range(f0, f1 + 1):
        i = max(0, min(len(keys) - 2, max([j for j in range(len(keys)) if tk[j] <= f] or [0])))
        a, b = keys[i], keys[i + 1]; u = smooth((f - tk[i]) / max(1, tk[i + 1] - tk[i]))
        loc = a[1].lerp(b[1], u); tgt = a[2].lerp(b[2], u); lens = a[3] + (b[3] - a[3]) * u
        hs = 0.004 * math.sin(f * 0.13) + 0.002 * math.sin(f * 0.37)
        loc = loc + V((hs, 0, 0.6 * hs))
        cam.location = loc; cam.rotation_euler = look(loc, tgt); cd.lens = lens
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cd.keyframe_insert("lens", frame=f)
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        fp_ = focus(f, tgt) if focus else tgt + (loc - tgt).normalized() * (0.08 if n in FACE else 0.0)
        cd.dof.focus_distance = (fp_ - loc).length
        for prop in ("aperture_fstop", "focus_distance", "use_dof"): cd.dof.keyframe_insert(prop, frame=f)
        if f == f0 or f % 3 == 0:
            clo.location = loc + V((0.12, 0, 0.12)); clo.rotation_euler = look(clo.location, tgt)
            clo.keyframe_insert("location", frame=f); clo.keyframe_insert("rotation_euler", frame=f)
            cl.energy = 5 if n in FACE else 0; cl.keyframe_insert("energy", frame=f)

# ================================================================ render settings + save
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
r.resolution_x = WIDTH; r.resolution_y = int(WIDTH * 16 / 9) // 2 * 2; r.resolution_percentage = 100
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "renders", "shots_marathon.blend"))
json.dump({n: list(v) for n, v in SHOT.items()}, open(os.path.join(HERE, "voice", "shots.json"), "w"))
print("FRAMES", N, "SHOTS", SHOT)
if FRAMES != "none":
    os.makedirs(OUT, exist_ok=True)
    if FRAMES == "mid": fl = [(n, (a + b) // 2) for n, (a, b) in SHOT.items()]
    elif FRAMES == "ends": fl = [(n + s, f) for n, (a, b) in SHOT.items() for s, f in (("_a", a + 2), ("_b", b - 2))]
    else: fl = [(f"f{int(x):04d}", int(x)) for x in FRAMES.split(",")]
    for nm, f in fl:
        sc.frame_set(f); r.filepath = os.path.join(OUT, nm + ".png"); bpy.ops.render.render(write_still=True); print("RENDERED", nm, f, flush=True)
