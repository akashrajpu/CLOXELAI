"""Physics check for a whole shots blend: nothing may pass through anything.
Usage: blender -b renders/shots_<name>.blend -P physics_check.py -- [step=6] [first] [last]
Tests real triangle overlaps between every visible character (posed + clothed) and every nearby prop,
names the body part (from vertex weights) and writes renders/physics_report.json.
Last line: PHYSICS_OK, or PHYSICS_FAIL <n> followed by HIT lines to fix (see SKILL.md "Physics").
Ground-like objects (floor, ground, road, meadow, track, grass, finish line) are skipped: feet stand on them.
"""
import bpy, sys, os, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as PH

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sc = bpy.context.scene
step = int(argv[0]) if argv else 6
first = int(argv[1]) if len(argv) > 1 else sc.frame_start
last = int(argv[2]) if len(argv) > 2 else sc.frame_end
SKIP = ("floor", "ground", "road", "meadow", "track", "grass", "terrain", "sky", "line", "shadow", "cam", "decal", "rug")
HELD = ("hand",)          # props named Hand* are held on purpose (apple in the palm): contact is correct

def is_char(o):
    p = o
    while p:
        if p.type == "ARMATURE": return True
        p = p.parent
    return False

rigs = [o for o in sc.objects if o.type == "ARMATURE"]
cache = {}; results = {}
for f in range(first, last + 1, step):
    sc.frame_set(f)
    props = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and o.visible_get() and not is_char(o)
             and not any(s in o.name.lower() for s in SKIP) and not o.name.lower().startswith(HELD)]
    for rig in rigs:
        if (rig.matrix_world.translation - Vector((500, 0, 0))).length < 50: continue      # parked off-stage
        V, P = PH.char_mesh(rig)
        if not P: continue
        lo = Vector((min(p.x for p in V), min(p.y for p in V), min(p.z for p in V)))
        hi = Vector((max(p.x for p in V), max(p.y for p in V), max(p.z for p in V)))
        near = []
        for pr in props:
            bb = [pr.matrix_world @ Vector(c) for c in pr.bound_box]
            plo = Vector((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
            phi = Vector((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
            if any(plo[i] > hi[i] or phi[i] < lo[i] for i in range(3)) or (phi - plo).length > 30: continue
            key = (pr.name, tuple(round(x, 3) for x in pr.matrix_world.translation))
            if key not in cache: cache[key] = PH.obj_bvh(pr)
            near.append((pr.name, cache[key]))
        for name, (n, bones) in PH.hits(rig, near, with_bones=True).items():
            if n < 4: continue
            r = results.setdefault((rig.name, name), {"frames": [], "max": 0, "bones": {}})
            r["frames"].append(f); r["max"] = max(r["max"], n)
            for b in bones:
                if b: r["bones"][b] = r["bones"].get(b, 0) + 1
    print("checked", f, flush=True)

out = [{"char": c, "prop": p, "pairs": v["max"], "first": v["frames"][0], "last": v["frames"][-1], "n": len(v["frames"]),
        "body": sorted(v["bones"], key=lambda k: -v["bones"][k])[:4]}
       for (c, p), v in sorted(results.items(), key=lambda kv: -kv[1]["max"])]
for r in out: print("HIT", json.dumps(r))
json.dump(out, open(bpy.path.abspath("//physics_report.json"), "w"), indent=1)
print("PHYSICS_OK" if not out else f"PHYSICS_FAIL {len(out)}")
