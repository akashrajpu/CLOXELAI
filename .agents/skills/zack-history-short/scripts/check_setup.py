"""Check that this PC can make the video. Run inside the project folder:
    python check_setup.py            (quick)
    python check_setup.py --render   (also renders one test character face, ~1 min)
Prints PASS / FAIL / OPTIONAL per item and how to fix each FAIL."""
import os, sys, shutil, subprocess, glob, json, tempfile, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
OK = True
def res(state, what, fix=""):
    global OK
    if state == "FAIL": OK = False
    print(f"  [{state:8s}] {what}" + (f"\n             fix: {fix}" if fix and state != "PASS" else ""))

def find_blender():
    if os.environ.get("BLENDER") and os.path.exists(os.environ["BLENDER"]): return os.environ["BLENDER"]
    c = sorted(glob.glob("C:/Program Files/Blender Foundation/Blender */blender.exe"), reverse=True)
    c += ["/Applications/Blender.app/Contents/MacOS/Blender"] + [shutil.which("blender") or ""]
    return next((p for p in c if p and os.path.exists(p)), None)

print("\n== tools")
B = find_blender()
res("PASS" if B else "FAIL", f"Blender: {B}", "install Blender 5.x from blender.org (or set env BLENDER=<path to blender.exe>)")
res("PASS" if shutil.which("ffmpeg") else "FAIL", "ffmpeg", "install ffmpeg (winget install ffmpeg) and reopen the terminal")
for mod, pipn in (("numpy", "numpy"), ("PIL", "pillow"), ("soundfile", "soundfile"), ("faster_whisper", "faster-whisper")):
    res("PASS" if importlib.util.find_spec(mod) else "FAIL", f"python package {pipn}", f"pip install {pipn}")
res("PASS" if importlib.util.find_spec("modal") else "OPTIONAL", "modal (cloud GPU render)", "pip install modal && modal setup   (or render on your own PC, slower)")
key = os.environ.get("GEMINI_API_KEY")
res("PASS" if key else "OPTIONAL", "GEMINI_API_KEY (Fenrir voice)", "free key at aistudio.google.com -> setx GEMINI_API_KEY <key>   (or record your own voice as voice/vo.wav)")

print("\n== project files")
for d, pat, n in (("mocap", "*.bvh", 16), ("sfx", "*.og*", 5), ("sfx/kit", "*.ogg", 9), ("tex", "eye_*.png", 3), ("assets", "*", 25)):
    k = len(glob.glob(os.path.join(HERE, d, pat)))
    res("PASS" if k >= n else ("FAIL" if d != "assets" else "OPTIONAL"), f"{d}/ has {k} files (need {n})",
        "re-run: python <skill>/scripts/new_project.py <this folder>")
for f in ("chars1582.py", "hair.py", "costume.py", "doc_pose.py", "mocap.py", "set1582.py", "shots1582.py", "mix.py", "assemble.py", "captions.py"):
    res("PASS" if os.path.exists(os.path.join(HERE, f)) else "FAIL", f, "re-run new_project.py")

print("\n== sound")
bad = []
for f in glob.glob(os.path.join(HERE, "sfx", "*.og*")) + glob.glob(os.path.join(HERE, "sfx", "kit", "*.ogg")):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "null", "-"], capture_output=True) if shutil.which("ffmpeg") else None
    if r is None or r.returncode: bad.append(os.path.basename(f))
res("PASS" if not bad else "FAIL", f"all sound files decode ({'bad: ' + ', '.join(bad) if bad else 'ok'})", "re-copy the sfx folder")

if B:
    print("\n== Blender + MPFB characters")
    probe = os.path.join(tempfile.gettempdir(), "zh_probe.py")
    test_png = os.path.join(HERE, "renders", "setup_test.png")
    render = "--render" in sys.argv
    open(probe, "w").write(f'''
import bpy, addon_utils, json, sys
out = {{"version": bpy.app.version_string}}
try:
    addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
    from bl_ext.blender_org.mpfb.services.humanservice import HumanService
    out["mpfb"] = True
except Exception as e:
    out["mpfb"] = False; out["err"] = str(e)
if out["mpfb"]:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
        from bl_ext.blender_org.mpfb.services.humanservice import HumanService
        info = HumanService._create_default_human_info_dict()
        info["phenotype"].update({{"gender": 1.0, "age": 0.17}}); info["rig"] = "default"
        info["skin_mhmat"] = "young_caucasian_male/young_caucasian_male.mhmat"; info["skin_material_type"] = "ENHANCED_SSS"
        info["eyes"] = "high-poly/high-poly.mhclo"; info["eyebrows"] = "eyebrow001/eyebrow001.mhclo"; info["hair"] = "short02/short02.mhclo"
        st = HumanService.get_default_deserialization_settings(); st["scale"] = 0.1
        body = HumanService.deserialize_from_dict(info, st)
        out["human"] = True; out["dims"] = [round(v, 2) for v in body.dimensions]
        from bl_ext.blender_org.mpfb.services.faceservice import FaceService
        FaceService.set_expression(body, {{"jawOpen": 0.01, "eyeBlinkLeft": 0.01, "mouthSmileLeft": 0.01, "browInnerUp": 0.01}})
        keys = [k.name for k in (body.data.shape_keys.key_blocks if body.data.shape_keys else [])]
        out["facekeys"] = sum(1 for k in keys if k.startswith("!ex-"))
        mats = [s.material.name for o in bpy.data.objects if o.type == "MESH" for s in o.material_slots if s.material]
        out["materials"] = len(mats)
        if {render}:
            sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 16
            sc.render.resolution_x = 360; sc.render.resolution_y = 480
            cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam
            import mathutils
            rig = body.parent; top = (rig.matrix_world @ rig.data.bones["head"].head_local).z + 0.2 if rig and "head" in rig.data.bones else 1.2
            cam.location = (0, -1.1, top - 0.12); cam.rotation_euler = (1.5708, 0, 0); cam.data.lens = 70
            L = bpy.data.objects.new("L", bpy.data.lights.new("L", "AREA")); L.data.energy = 120; L.data.size = 1
            L.location = (0.6, -1.0, top); L.rotation_euler = (1.2, 0, 0.5); sc.collection.objects.link(L)
            sc.world = bpy.data.worlds.new("W"); sc.world.color = (0.3, 0.3, 0.32)
            sc.render.filepath = r"{test_png}"; bpy.ops.render.render(write_still=True); out["render"] = True
    except Exception as e:
        out["human"] = False; out["err"] = repr(e)
print("ZHPROBE" + json.dumps(out))
''')
    r = subprocess.run([B, "-b", "--factory-startup", "-P", probe], capture_output=True, text=True, timeout=900)
    line = next((l for l in r.stdout.splitlines() if l.startswith("ZHPROBE")), None)
    d = json.loads(line[7:]) if line else {"err": (r.stderr or r.stdout)[-400:]}
    v = d.get("version", "?")
    res("PASS" if v[:1] >= "5" else "FAIL", f"Blender version {v} (need 5.x)", "install Blender 5.x")
    res("PASS" if d.get("mpfb") else "FAIL", "MPFB extension enabled",
        "Blender > Edit > Preferences > Get Extensions > search MPFB > Install")
    if d.get("mpfb"):
        res("PASS" if d.get("human") else "FAIL", f"MPFB builds a human with skin/hair/eyes {d.get('dims', '')}",
            "load the CC0 asset pack: blender -b -P mpfb_loadpack.py -- makehuman_system_assets_cc0.zip "
            "(download: files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip)"
            + (f"\n             error: {d.get('err')}" if d.get("err") else ""))
        if d.get("human"):
            res("PASS" if d.get("facekeys", 0) >= 4 else "FAIL", f"ARKit face keys for expressions: {d.get('facekeys')}",
                "load faceunits: blender -b -P mpfb_loadpack.py -- faceunits01.zip "
                "(download: files.makehumancommunity.org/functional/faceunits01.zip)")
        if render:
            res("PASS" if d.get("render") and os.path.exists(test_png) else "FAIL", f"Cycles test render -> {test_png}",
                d.get("err", "check GPU drivers"))
    elif d.get("err"):
        print("             error:", d["err"])

print("\nRESULT:", "READY - you can build the video" if OK else "NOT READY - fix the FAIL lines above, then run again")
sys.exit(0 if OK else 1)
