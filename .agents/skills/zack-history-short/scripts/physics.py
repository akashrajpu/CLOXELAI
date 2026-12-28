"""Contact physics for posed characters (no simulation needed).
Import inside a Blender script after the actors are keyed:
    import physics as PH
    PH.hold_all_bones(rig, f)                      # stop bones drifting between distant keys
    PH.fit_seat(chair, rig, frames, back_dir)      # slide a chair back until the sitter is clear of it
    PH.lift_arms(rig, frames, props)               # raise arms out of tables/props, frame by frame
    PH.report(rig, frames, props)                  # list of (prop, frame, pairs) still intersecting
All tests are real triangle-vs-triangle overlaps between the evaluated (posed, clothed) character
mesh and the prop mesh, so they work for open meshes (chairs, cards, trees) too.
"""
import bpy, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ARM_BONES = ("shoulder01", "upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist", "metacarpal", "finger")
SKIP_PARTS = ("hair", "eyebrow", "eyelash", "eyes", "teeth", "tongue")

def upd(): bpy.context.view_layer.update()

def hold_all_bones(rig, f):
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=f); pb.keyframe_insert("location", frame=f)

def parts(rig):
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and o.parent == rig and not o.hide_render
            and not any(s in o.name.lower() for s in SKIP_PARTS)]

_VG = {}
def _vert_bones(o):
    """dominant deform bone per vertex, from the vertex groups (cached per object)."""
    if o.name in _VG: return _VG[o.name]
    names = [g.name for g in o.vertex_groups]; out = []
    for v in o.data.vertices:
        best, bw = None, 0.0
        for g in v.groups:
            if g.weight > bw and g.group < len(names) and not names[g.group].startswith(("Delete", "delete")): bw, best = g.weight, names[g.group]
        out.append(best)
    _VG[o.name] = out; return out

def char_mesh(rig, with_bones=False):
    dg = bpy.context.evaluated_depsgraph_get(); V = []; P = []; VB = []
    for o in parts(rig):
        ev = o.evaluated_get(dg); me = ev.to_mesh(); b = len(V)
        V += [o.matrix_world @ v.co for v in me.vertices]
        P += [tuple(b + i for i in pl.vertices) for pl in me.polygons]
        if with_bones:
            vb = _vert_bones(o); VB += vb if len(vb) == len(me.vertices) else [None] * len(me.vertices)
        ev.to_mesh_clear()
    return (V, P, VB) if with_bones else (V, P)

def obj_bvh(o):
    objs = [o] + [c for c in o.children_recursive if c.type == "MESH"] if o.type != "MESH" else [o]
    dg = bpy.context.evaluated_depsgraph_get(); V = []; P = []
    for m in objs:
        if m.type != "MESH": continue
        ev = m.evaluated_get(dg); me = ev.to_mesh(); b = len(V)
        V += [m.matrix_world @ v.co for v in me.vertices]
        P += [tuple(b + i for i in pl.vertices) for pl in me.polygons]
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(V, P) if P else None

def nearest_bone(rig, p):
    best, bd = None, 9.0
    for pb in rig.pose.bones:
        a = rig.matrix_world @ pb.head; b = rig.matrix_world @ pb.tail; ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9))); d = (a + ab * t - p).length
        if d < bd: bd, best = d, pb.name
    return best

def hits(rig, props, with_bones=False):
    """props: list of (name, bvh). Returns {name: (pairs, [bones])}."""
    V, P, VB = char_mesh(rig, True)
    if not P: return {}
    cb = BVHTree.FromPolygons(V, P); out = {}
    for name, b in props:
        if b is None: continue
        pr = cb.overlap(b)
        if pr:
            bones = []
            if with_bones:
                for a, _ in pr[::max(1, len(pr) // 12)]:
                    bn = next((VB[i] for i in P[a] if VB[i]), None)
                    if bn is None:
                        c = sum((V[i] for i in P[a]), Vector()) / len(P[a]); bn = nearest_bone(rig, c)
                    bones.append(bn)
            out[name] = (len(pr), bones)
    return out

def fit_seat(chair, rig, frames, back_dir, max_shift=0.35, step=0.01):
    """Slide `chair` along back_dir (world vector pointing behind the sitter) until no overlap on any frame."""
    d = Vector(back_dir).normalized(); base = chair.location.copy(); sc = bpy.context.scene
    for k in range(int(max_shift / step) + 1):
        chair.location = base + d * (k * step); upd()
        b = obj_bvh(chair); bad = 0
        for f in frames:
            sc.frame_set(f); bad += sum(n for n, _ in hits(rig, [(chair.name, b)]).values())
            if bad: break
        if not bad:
            print(f"fit_seat {chair.name}: moved {k * step:.2f} m", flush=True); return k * step
    print(f"fit_seat {chair.name}: still touching after {max_shift} m", flush=True); return None

def _rot_world(rig, pb, axis, deg):
    hd = rig.matrix_world @ pb.head
    R = Matrix.Translation(hd) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-hd)
    pb.matrix = rig.matrix_world.inverted() @ R @ rig.matrix_world @ pb.matrix

def lift_arms(rig, frames, props, step_deg=3.0, max_iter=18):
    """For each frame: while an arm (any arm/hand bone) intersects a prop, rotate that arm's upper arm and
    forearm upward about the character's side axis, then re-key. Fingers curl back if a fingertip still hits."""
    sc = bpy.context.scene; P = rig.pose.bones; fixed = 0
    for f in frames:
        sc.frame_set(f); upd()
        side_axis = (rig.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        changed = set(); extra = False
        for it in range(max_iter + 1):
            h = hits(rig, props, with_bones=True)
            sides = set()
            for _, (n, bones) in h.items():
                for bn in bones:
                    if bn and bn.startswith(ARM_BONES) and bn[-2:] in (".L", ".R"): sides.add(bn[-1])
            if not sides:
                if not changed or extra: break
                sides = set(changed); extra = True        # one more small step = a little air above the surface
            for s in sides:
                for bn, probe, k in (("upperarm01." + s, "lowerarm01." + s, 0.7), ("lowerarm01." + s, "wrist." + s, 1.0)):
                    pb = P[bn]; z0 = (rig.matrix_world @ P[probe].head).z       # upper arm lifts the elbow, forearm lifts the hand
                    _rot_world(rig, pb, side_axis, step_deg * k); upd()
                    if (rig.matrix_world @ P[probe].head).z < z0:      # wrong way: flip
                        _rot_world(rig, pb, side_axis, -2 * step_deg * k); upd()
                changed.add(s)
        for s in changed:
            for bn in ("upperarm01." + s, "upperarm02." + s, "lowerarm01." + s, "lowerarm02." + s, "wrist." + s):
                P[bn].keyframe_insert("rotation_quaternion", frame=f)
        if changed: fixed += 1
    print(f"lift_arms {rig.name}: adjusted {fixed}/{len(frames)} frames", flush=True)

def report(rig, frames, props):
    sc = bpy.context.scene; bad = []
    for f in frames:
        sc.frame_set(f)
        for name, (n, bones) in hits(rig, props, with_bones=True).items():
            if n >= 4: bad.append((name, f, n, sorted(set(bones))[:4]))
    return bad

def shift_rig_keys(rig, frames, delta):
    """Move a rig's keyed location at the given frames by delta (works with Blender 4/5 layered actions)."""
    sc = bpy.context.scene
    for f in frames:
        sc.frame_set(f); rig.location = rig.location + Vector(delta); rig.keyframe_insert("location", frame=f)
    upd()

def _pairs(rig, b, frames, only=None):
    sc = bpy.context.scene; tot = 0
    for f in frames:
        sc.frame_set(f); h = hits(rig, [("x", b)], with_bones=only is not None)
        if "x" in h:
            n, bones = h["x"]
            if only is None or any(bn and bn.startswith(only) for bn in bones): tot += n
    return tot

def sit(rig, chair, key_frames, frames, fwd, table=None, max_back=0.4):
    """Seat a character for real: chair under the hips, body resting ON the seat (raised until the seat no
    longer cuts the body), backrest clear, then body+chair slid back from the table until the torso and
    thighs clear it on every frame. fwd = world direction the sitter faces. key_frames = frames where the
    rig's location is keyed for this hold."""
    sc = bpy.context.scene; fwd = Vector(fwd).normalized(); sc.frame_set(frames[0]); upd()
    P = rig.pose.bones; M = rig.matrix_world
    hip = (M @ P["upperleg01.L"].head + M @ P["upperleg01.R"].head) / 2
    # 1. chair centred 7 cm behind the hip joints (horizontal)
    want = hip - fwd * 0.07; chair.location.x = want.x; chair.location.y = want.y; upd()
    cb = obj_bvh(chair)
    # 2. raise the body until the seat stops cutting the hips/thighs
    lift = 0.0
    for _ in range(30):
        if not _pairs(rig, cb, frames[::6], only=("pelvis", "upperleg", "root", "spine05", "spine04")): break
        shift_rig_keys(rig, key_frames, (0, 0, 0.005)); lift += 0.005; upd()
    # 3. backrest: slide the chair back a little until nothing touches
    back = 0.0
    for _ in range(20):
        if not _pairs(rig, cb, frames[::6]): break
        chair.location -= fwd * 0.01; back += 0.01; upd(); cb = obj_bvh(chair)
    # 4. table: move body and chair together away from the table until clear (arms are solved later)
    away = 0.0
    if table:
        torso = ("spine", "breast", "pelvis", "upperleg", "lowerleg", "neck", "clavicle", "root")
        for _ in range(int(max_back / 0.01)):
            bad = sum(_pairs(rig, tb, frames[::4], only=torso) for tb in table)
            if not bad: break
            shift_rig_keys(rig, key_frames, tuple(-fwd * 0.01)); chair.location -= fwd * 0.01; away += 0.01; upd()
    print(f"sit {rig.name} on {chair.name}: raised {lift*100:.1f} cm, chair back {back*100:.0f} cm, away from table {away*100:.0f} cm", flush=True)
