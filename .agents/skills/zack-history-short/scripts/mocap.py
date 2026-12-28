# Real motion capture (CMU BVH, free for any use) -> our MPFB characters.
# Direction retarget: legs/arms copy each limb's DIRECTION (so A-pose vs T-pose and kid vs adult proportions
# don't matter), torso/neck/head copy the ROTATION change of semantic frames (hips line, shoulder line, head).
# Then a foot-plant pass: while the mocap foot is on the ground, our foot is locked to one spot (2-bone IK),
# so there is no foot sliding and no sinking.
#
#   import mocap as M
#   clip = M.load_bvh("mocap/walk.bvh")
#   M.apply(arm, clip, frame_start=1, frames=120, fps=30, start=(0,0), heading=(0,-1), speed=1.0, src_from=0.0)
import math, numpy as np, bpy
from mathutils import Vector, Matrix, Quaternion

# ------------------------------------------------------------------ BVH parsing + numpy forward kinematics
def _rot(axis, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); n = a.shape[0]
    R = np.zeros((n, 3, 3)); R[:, 0, 0] = R[:, 1, 1] = R[:, 2, 2] = 1
    i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[axis]
    R[:, i, i] = c; R[:, j, j] = c; R[:, i, j] = -s; R[:, j, i] = s
    return R

class Clip:
    pass

def load_bvh(path):
    tok = open(path).read().split()
    joints, stack, i = [], [], 0
    cur = None
    while tok[i] != "MOTION":
        t = tok[i]
        if t in ("ROOT", "JOINT"):
            j = {"name": tok[i + 1], "parent": stack[-1] if stack else -1, "end": None}
            joints.append(j); cur = len(joints) - 1; i += 2
        elif t == "End":
            cur = ("end", stack[-1]); i += 2
        elif t == "{":
            stack.append(cur if not isinstance(cur, tuple) else -2); i += 1
        elif t == "}":
            stack.pop(); i += 1
        elif t == "OFFSET":
            o = np.array([float(x) for x in tok[i + 1:i + 4]])
            if isinstance(cur, tuple): joints[cur[1]]["end"] = o
            else: joints[cur]["offset"] = o
            i += 4
        elif t == "CHANNELS":
            n = int(tok[i + 1]); joints[cur]["ch"] = tok[i + 2:i + 2 + n]; i += 2 + n
        else: i += 1
    # fix parents for joints declared after an End Site block (stack entries of -2 are end sites)
    nF = int(tok[i + 2]); dt = float(tok[i + 5]); data = np.array(tok[i + 6:], dtype=float)
    nch = sum(len(j["ch"]) for j in joints); data = data[:nF * nch].reshape(nF, nch)
    G = [None] * len(joints); P = {}
    col = 0
    for k, j in enumerate(joints):
        R = np.tile(np.eye(3), (nF, 1, 1)); pos = np.zeros((nF, 3))
        for c in j["ch"]:
            v = data[:, col]; col += 1
            if c.endswith("position"): pos[:, "XYZ".index(c[0])] = v
            else: R = R @ _rot(c[0], v)
        if j["parent"] < 0:
            Gr = R; Gt = j["offset"] + pos
        else:
            pr, pt = G[j["parent"]]
            Gt = pt + np.einsum("nij,j->ni", pr, j["offset"]); Gr = pr @ R
        G[k] = (Gr, Gt); P[j["name"]] = Gt
        if j["end"] is not None: P[j["name"] + "_end"] = Gt + np.einsum("nij,j->ni", Gr, j["end"])
    # BVH Y-up, actor faces +Z  ->  Blender Z-up, faces -Y
    C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
    clip = Clip(); clip.dt = dt; clip.n = nF; clip.path = path
    clip.P = {k: v @ C.T for k, v in P.items()}
    clip.Rhead = np.einsum("ij,njk,lk->nil", C, G[[j["name"] for j in joints].index("Head")][0], C)
    # rest (T-pose) positions: FK with zero rotations
    rest = {}
    for k, j in enumerate(joints):
        base = rest[joints[j["parent"]]["name"]] if j["parent"] >= 0 else np.zeros(3)
        rest[j["name"]] = base + j["offset"]
        if j["end"] is not None: rest[j["name"] + "_end"] = rest[j["name"]] + j["end"]
    clip.rest = {k: C @ v for k, v in rest.items()}
    floor = min(v[2] for v in clip.rest.values())
    clip.hip_h = clip.rest["Hips"][2] - floor
    # floor of the motion: low percentile of the toe heights
    toes = np.concatenate([clip.P["LeftToeBase"][:, 2], clip.P["RightToeBase"][:, 2]])
    clip.floor = np.percentile(toes, 2) - (clip.rest["LeftToeBase"][2] - floor)
    return clip

def sample(clip, t):
    """positions at time t (s), linear interpolation"""
    f = min(max(t / clip.dt, 0), clip.n - 1.001); a = int(f); w = f - a
    return {k: Vector(v[a] * (1 - w) + v[a + 1] * w) for k, v in clip.P.items()}, Matrix(clip.Rhead[int(round(f))].tolist())

# ------------------------------------------------------------------ frames
def frame(x, up):
    x = x.normalized(); z = (up - x * up.dot(x)).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed()          # columns = x, y, z

LIMBS = {  # dst chain start -> (dst chain end bone (head), src from, src to)
    "upperleg01.L": ("lowerleg01.L", "LeftUpLeg", "LeftLeg"),   "lowerleg01.L": ("foot.L", "LeftLeg", "LeftFoot"),
    "upperleg01.R": ("lowerleg01.R", "RightUpLeg", "RightLeg"), "lowerleg01.R": ("foot.R", "RightLeg", "RightFoot"),
    "foot.L": (None, "LeftFoot", "LeftToeBase"), "foot.R": (None, "RightFoot", "RightToeBase"),
    "upperarm01.L": ("lowerarm01.L", "LeftArm", "LeftForeArm"),  "lowerarm01.L": ("wrist.L", "LeftForeArm", "LeftHand"),
    "upperarm01.R": ("lowerarm01.R", "RightArm", "RightForeArm"), "lowerarm01.R": ("wrist.R", "RightForeArm", "RightHand"),
    "wrist.L": (None, "LeftHand", "LeftHand_end"), "wrist.R": (None, "RightHand", "RightHand_end"),
}
SPINE = ["spine05", "spine04", "spine03", "spine02", "spine01"]
NECK = ["neck01", "neck02", "neck03"]

def _src_frames(S, Rh):
    fp = frame(S["LeftUpLeg"] - S["RightUpLeg"], S["Spine1"] - S["Hips"])
    fc = frame(S["LeftArm"] - S["RightArm"], S["Head"] - S["Spine1"])
    return fp, fc, Rh

def _hand_end(clip):
    for side in ("Left", "Right"):
        for cand in (side + "HandIndex1", side + "FingerBase", side + "Hand_end"):
            if cand in clip.P:
                clip.P[side + "Hand_end"] = clip.P[cand]; clip.rest[side + "Hand_end"] = clip.rest[cand]; break

# ------------------------------------------------------------------ main
def apply(arm, clip, frame_start=1, frames=None, fps=30, start=(0.0, 0.0), heading=(0.0, -1.0), speed=1.0,
          src_from=0.0, plant=True, key=True, root_motion=True, loop_to=None):
    """Retarget `clip` onto `arm` and key frames [frame_start, frame_start+frames). Returns per-frame foot world pos."""
    _hand_end(clip)
    B = arm.data.bones; PB = arm.pose.bones
    AW = arm.matrix_world; AWi = AW.inverted(); AW3i = AWi.to_3x3()
    rest = {b.name: b.matrix_local.copy() for b in B}
    order = []
    def rec(b):
        order.append(b.name)
        for c in b.children: rec(c)
    for b in B:
        if not b.parent: rec(b)
    if frames is None: frames = int((clip.n * clip.dt - src_from) / speed * fps)
    # dst rest semantics (armature space)
    H = lambda n: rest[n].to_translation()
    dfp = frame(H("upperleg01.L") - H("upperleg01.R"), H("spine01") - H("spine05"))
    dfc = frame(H("upperarm01.L") - H("upperarm01.R"), H("neck01") - H("spine02"))
    # src rest semantics
    R0 = {k: Vector(v) for k, v in clip.rest.items()}
    sfp0 = frame(R0["LeftUpLeg"] - R0["RightUpLeg"], R0["Spine1"] - R0["Hips"])
    sfc0 = frame(R0["LeftArm"] - R0["RightArm"], R0["Head"] - R0["Spine1"])
    # head: src rest head rotation is identity (converted); dst head rest = bone rest
    # scale = leg length ratio (rest poses differ: CMU legs splay in its T-pose)
    dleg = (H("lowerleg01.L") - H("upperleg01.L")).length + (H("foot.L") - H("lowerleg01.L")).length
    sleg = (R0["LeftLeg"] - R0["LeftUpLeg"]).length + (R0["LeftFoot"] - R0["LeftLeg"]).length
    sc = dleg / sleg
    # heading yaw: src initial facing -> desired heading
    S0, _ = sample(clip, src_from)
    f0 = _src_frames(S0, None)[0].col[1]                       # pelvis frame y = forward(ish)
    fwd0 = Vector((f0.x, f0.y, 0)).normalized()
    hd = Vector((heading[0], heading[1], 0)).normalized()
    # pelvis-frame y axis = z cross x; with x = left->... x points to actor's LEFT, z up -> y = up x left = backward? fix sign:
    fwd0 = -fwd0
    yaw = math.atan2(hd.y, hd.x) - math.atan2(fwd0.y, fwd0.x)
    Y = Matrix.Rotation(yaw, 3, "Z")
    hip0 = S0["Hips"].copy()
    st = Vector((start[0], start[1], 0))

    def src_world(S):
        out = {}
        for k, v in S.items():
            d = Y @ (v - hip0) * sc
            out[k] = st + Vector((d.x, d.y, 0)) + Vector((0, 0, (v.z - clip.floor) * sc)) if root_motion else \
                Vector((st.x, st.y, 0)) + Vector((0, 0, (v.z - clip.floor) * sc)) + Vector((d.x - (Y @ (S["Hips"] - hip0) * sc).x, d.y - (Y @ (S["Hips"] - hip0) * sc).y, 0))
        return out

    # ---- pass 1: gather per-frame targets
    T = []
    for fi in range(frames):
        t = src_from + fi / fps * speed
        if loop_to:
            span = loop_to - src_from; t = src_from + ((fi / fps * speed) % span)
        S, Rh = sample(clip, t)
        W = src_world(S)
        Rh = Y @ Rh
        T.append((W, Rh, t))
    # foot contact detection on the source (scaled): low + slow
    contact = {"L": [], "R": []}
    for side, toe, ank in (("L", "LeftToeBase", "LeftFoot"), ("R", "RightToeBase", "RightFoot")):
        for fi in range(frames):
            W = T[fi][0]; Wp = T[max(fi - 1, 0)][0]; Wn = T[min(fi + 1, frames - 1)][0]
            v = (Wn[ank] - Wp[ank]).length * fps / 2              # our metres / s
            low = W[ank].z < 0.15 * dleg or W[toe].z < 0.05 * dleg
            contact[side].append(low and v < 0.55 * dleg)
    # ---- pass 2: FK solve each frame (no IK) to know where our feet land
    KEYED = set(["root"] + SPINE + NECK + ["head"] + list(LIMBS))
    for pb in PB:
        if pb.name in KEYED: pb.matrix_basis.identity()         # fingers etc. keep their relaxed pose
    # palm normals (rest) for wrist twist
    def palm_rest(sd):
        w = H("wrist." + sd); return ((H("finger2-1." + sd) - w).cross(H("finger1-1." + sd) - w)).normalized()
    PALM = {sd: palm_rest(sd) for sd in ("L", "R")}
    TH = {"L": ("LThumb_end" if "LThumb_end" in clip.P else "LThumb"), "R": ("RThumb_end" if "RThumb_end" in clip.P else "RThumb")}
    hipmid = lambda: (H("upperleg01.L") + H("upperleg01.R")) / 2
    root_off = H("root") - hipmid()
    FLOOR = [0.0]
    def solve_full(W, Rh, dov):
        Wa = {k: AWi @ v for k, v in W.items()}
        sfp, sfc, _ = _src_frames(Wa, None)
        Dp = sfp @ sfp0.inverted(); Dc = sfc @ sfc0.inverted(); Dh = AW3i @ Rh
        rel = (Dp.inverted() @ Dc).to_quaternion(); relh = (Dc.inverted() @ Dh).to_quaternion()
        dirs = {c: (Wa[b] - Wa[a]).normalized() for c, (_, a, b) in LIMBS.items()}
        pose = {}
        for n in order:
            bn = B[n]; r = rest[n]
            follow = (pose[bn.parent.name] @ rest[bn.parent.name].inverted() @ r) if bn.parent else r.copy()
            head = follow.to_translation()
            if n == "root":
                M = Matrix.Translation(Wa["Hips"] + Dp @ root_off + Vector((0, 0, -FLOOR[0]))) @ (Dp @ r.to_3x3()).to_4x4()
            elif n in SPINE:
                k = SPINE.index(n) + 1
                R = Dp @ Quaternion().slerp(rel, k / len(SPINE)).to_matrix()
                M = Matrix.Translation(head) @ (R @ r.to_3x3()).to_4x4()
            elif n in NECK or n == "head":
                k = (NECK.index(n) + 1) if n in NECK else len(NECK) + 1
                R = Dc @ Quaternion().slerp(relh, k / (len(NECK) + 1)).to_matrix()
                M = Matrix.Translation(head) @ (R @ r.to_3x3()).to_4x4()
            elif n in LIMBS:
                end = LIMBS[n][0]; d = dov.get(n, dirs[n])
                if end:
                    e = follow @ (r.inverted() @ rest[end].to_translation()); cur = (e - head).normalized()
                else: cur = follow.to_3x3().col[1].normalized()
                R3 = cur.rotation_difference(d).to_matrix() @ follow.to_3x3()
                if n.startswith("wrist."):                      # twist the hand so the palm faces where the actor's palm faced
                    sd = n[-1]; side = "Left" if sd == "L" else "Right"
                    ns = (Wa[side + "Hand_end"] - Wa[side + "Hand"]).cross(Wa[TH[sd]] - Wa[side + "Hand"])
                    nd = R3 @ r.to_3x3().inverted() @ PALM[sd]
                    ns = ns - d * ns.dot(d); nd = nd - d * nd.dot(d)
                    if ns.length > 1e-6 and nd.length > 1e-6:
                        ang = nd.normalized().angle(ns.normalized())
                        if nd.cross(ns).dot(d) < 0: ang = -ang
                        R3 = Matrix.Rotation(ang, 3, d) @ R3
                M = Matrix.Translation(head) @ R3.to_4x4()
            else: M = follow
            pose[n] = M
        return pose
    feet = []
    for fi, (W, Rh, t) in enumerate(T):
        pose = solve_full(W, Rh, {})
        feet.append({s: pose["foot." + s].to_translation().copy() for s in ("L", "R")})
    # ---- pass 3: foot plant (lock each contact run to its mean position, IK the leg)
    # first ground the clip: planted ankles sit at our rest ankle height (no floating, no sinking)
    pz = sorted(feet[k][sd].z - H("foot." + sd).z for sd in ("L", "R") for k in range(frames) if contact[sd][k])
    if pz:
        FLOOR[0] = pz[len(pz) // 4]                              # lower quartile = the flat-foot moments
        for k in range(frames):
            for sd in ("L", "R"): feet[k][sd] = feet[k][sd] - Vector((0, 0, FLOOR[0]))
    over = [dict() for _ in range(frames)]
    if plant:
        for side in ("L", "R"):
            fi = 0; c = contact[side]
            while fi < frames:
                if not c[fi]: fi += 1; continue
                j = fi
                while j < frames and c[j]: j += 1
                lock = sum((feet[k][side] for k in range(fi, j)), Vector()) / (j - fi)
                lock.z = max(min(feet[k][side].z for k in range(fi, j)), H("foot." + side).z)   # never under the floor
                for k in range(fi, j):
                    # ease in/out over 3 frames at the edges of the contact
                    w = min(1.0, (k - fi + 1) / 2, (j - k) / 2)
                    over[k][side] = (feet[k][side].lerp(lock, w))
                fi = j
    # floor clamp for the swing/heel-strike frames too: an ankle may never go under its standing height
    for k in range(frames):
        for sd in ("L", "R"):
            p = over[k].get(sd, feet[k][sd])
            rz = H("foot." + sd).z
            if p.z < rz: over[k][sd] = Vector((p.x, p.y, rz))
    # ---- pass 4: final solve with IK overrides + keys
    for fi in range(frames):
        W, Rh, t = T[fi]
        pose = solve_full(W, Rh, {})
        if over[fi]:
            dov = {}
            for side, tgt in over[fi].items():
                hip = pose["upperleg01." + side].to_translation(); knee = pose["lowerleg01." + side].to_translation()
                ank = pose["foot." + side].to_translation()
                a = (knee - hip).length; bl = (ank - knee).length
                dvec = tgt - hip; dl = min(dvec.length, (a + bl) * 0.999); dn = dvec.normalized()
                pole = (knee - hip) - dn * (knee - hip).dot(dn)
                if pole.length < 1e-6: pole = Vector((0, -1, 0))
                pole.normalize()
                ca = max(-1, min(1, (a * a + dl * dl - bl * bl) / (2 * a * dl)))
                k2 = hip + dn * (a * ca) + pole * (a * math.sqrt(1 - ca * ca))
                dov["upperleg01." + side] = (k2 - hip).normalized(); dov["lowerleg01." + side] = (hip + dn * dl - k2).normalized()
            pose = solve_full(W, Rh, dov)
        if key:
            f = frame_start + fi
            for n in order:
                if not (n == "root" or n in SPINE or n in NECK or n == "head" or n in LIMBS): continue
                bn = B[n]
                follow = (pose[bn.parent.name] @ rest[bn.parent.name].inverted() @ rest[n]) if bn.parent else rest[n]
                pb = PB[n]; pb.rotation_mode = "QUATERNION"; pb.matrix_basis = follow.inverted() @ pose[n]
                pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
                if n == "root": pb.keyframe_insert("location", frame=f, group=n)
    return {"contact": contact, "scale": sc, "frames": frames, "floor": FLOOR[0]}
