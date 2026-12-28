# "The 10 Days That Never Happened" (1582) - NEW cast, better skin + faces than the onion short.
#   blender -b --factory-startup -P chars1582.py -- <out_dir> <samples> <width> <views> [save.blend]
# views: <who>_<expr> (who = boy, mom, crier, pope), <who>_<expr>_old (old onion-short skin for A/B), cast
import bpy, sys, os, math, addon_utils
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "renders/cast")
SAMPLES = int(argv[1]) if len(argv) > 1 else 48
RESW = int(argv[2]) if len(argv) > 2 else 540
VIEWS = argv[3].split(",") if len(argv) > 3 else ["cast"]
SAVE = argv[4] if len(argv) > 4 else None
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE); import doc_pose as D

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.faceservice import FaceService
scene = bpy.context.scene

# ------------------------------------------------------------------ expressions (values may go past 1: slider_max = 2)
def sym(**kw):
    out = {}
    for k, v in kw.items():
        if k.endswith("_"): out[k[:-1] + "Left"] = v; out[k[:-1] + "Right"] = v
        else: out[k] = v
    return out
EXPR = {
    "neutral":  sym(mouthSmile_=0.10),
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
    "sad":      sym(browInnerUp=1.25, mouthFrown_=1.1, eyeLookDown_=0.55, mouthShrugLower=0.6, mouthRollLower=0.2, eyeSquint_=0.2),
    "excited":  sym(mouthSmile_=1.2, cheekSquint_=0.7, eyeWide_=0.7, browOuterUp_=1.0, browInnerUp=0.6, jawOpen=0.6,
                    mouthLowerDown_=0.5, mouthUpperUp_=0.3),
}
# head pose per expression: (nod down deg, tilt deg) - a face never acts alone
POSE = {"happy": (-4, 5), "shock": (-7, 0), "confused": (2, 9), "crying": (9, -5), "angry": (3, 0), "sad": (12, 4),
        "excited": (-6, -4), "neutral": (0, 0)}
ALLKEYS = set(["eyeBlinkLeft", "eyeBlinkRight"])
for e in EXPR.values(): ALLKEYS |= set(e)

T = lambda n, v: {"target": n, "value": v}

# ------------------------------------------------------------------ new skin
def gauss(d2, s): return math.exp(-d2 / (2 * s * s))

def face_masks(arm, body, age):
    """per-vertex masks in rest pose: flush (cheeks/nose/lips/ears), forehead, smile folds, crow's feet + rest position"""
    mods = [(m, m.show_render, m.show_viewport) for m in body.modifiers]
    for m, _, _ in mods: m.show_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    W = body.matrix_world
    P = [W @ v.co for v in me.vertices]
    ev.to_mesh_clear()
    for m, r, v in mods: m.show_viewport = v
    eL = arm.matrix_world @ arm.pose.bones["eye.L"].head; eR = arm.matrix_world @ arm.pose.bones["eye.R"].head
    c = (eL + eR) / 2; iod = (eL - eR).length          # inter-ocular distance: scales everything to the face
    near = [p for p in P if abs(p.x - c.x) < 0.08 * iod / 0.064 and c.z - 1.6 * iod < p.z < c.z + 0.3 * iod]
    nose = min((p for p in near if abs(p.x - c.x) < 0.12 * iod and c.z - 0.9 * iod < p.z < c.z - 0.2 * iod), key=lambda p: p.y)
    lipz = [p for p in near if abs(p.x - c.x) < 0.08 * iod and nose.z - 0.9 * iod < p.z < nose.z - 0.25 * iod]
    lip = min(lipz, key=lambda p: p.y)
    front = c.y + 0.25 * iod
    flush, fore, fold, crow = [], [], [], []
    for p in P:
        f = 0.0; fh = fo = cr = 0.0
        if p.y < front + 0.6 * iod and abs(p.z - c.z) < 2.2 * iod:
            for e in (eL, eR):
                sx = 1 if e.x > c.x else -1
                ck = e + Vector((sx * 0.25 * iod, 0, -0.55 * iod))
                f = max(f, 0.85 * gauss((p.x - ck.x) ** 2 + (p.z - ck.z) ** 2, 0.33 * iod))
                # crow's feet: outer eye corner
                oc = e + Vector((sx * 0.42 * iod, 0, -0.02 * iod))
                cr = max(cr, gauss((p.x - oc.x) ** 2 + (p.z - oc.z) ** 2, 0.12 * iod))
                # smile fold: line from nose wing to mouth corner
                a = Vector((nose.x + sx * 0.3 * iod, nose.z - 0.1 * iod)); b = Vector((lip.x + sx * 0.62 * iod, lip.z - 0.35 * iod))
                q = Vector((p.x, p.z)); t = max(0, min(1, (q - a).dot(b - a) / (b - a).length_squared))
                fo = max(fo, gauss((q - (a + (b - a) * t)).length_squared, 0.07 * iod))
            f = max(f, 0.75 * gauss((p.x - nose.x) ** 2 + (p.z - nose.z) ** 2, 0.2 * iod))
            f = max(f, 0.9 * gauss(((p.x - lip.x) / 2.2) ** 2 + (p.z - lip.z) ** 2, 0.15 * iod))
            if c.z + 0.45 * iod < p.z < c.z + 1.5 * iod and abs(p.x - c.x) < 0.75 * iod: fh = min(1, (p.z - c.z - 0.45 * iod) / (0.25 * iod)) * min(1, (c.z + 1.5 * iod - p.z) / (0.3 * iod))
        if abs(abs(p.x - c.x) - 1.15 * iod) < 0.35 * iod and abs(p.z - c.z) < 0.7 * iod and p.y > c.y + 0.3 * iod:
            f = max(f, 0.6)                                 # ears
        flush.append(f); fore.append(fh); fold.append(fo); crow.append(cr)
    for nm, vals in (("flush", flush), ("fore", fore), ("fold", fold), ("crow", crow)):
        a = body.data.attributes.get(nm) or body.data.attributes.new(nm, "FLOAT", "POINT")
        a.data.foreach_set("value", vals)
    rp = body.data.attributes.get("restpos") or body.data.attributes.new("restpos", "FLOAT_VECTOR", "POINT")
    flat = []
    for p in P: flat += [p.x - c.x, p.y - c.y, p.z - c.z]
    rp.data.foreach_set("vector", flat)
    print("MASKS", body.name, "iod", round(iod, 4), "nose", tuple(round(v, 3) for v in nose), "lip", tuple(round(v, 3) for v in lip))

def find_diffuse(mat):
    def walk(nt):
        for n in nt.nodes:
            if n.type == "TEX_IMAGE" and n.image and "diffuse" in n.image.filepath.lower(): return n.image
            if n.type == "GROUP" and n.node_tree:
                r = walk(n.node_tree)
                if r: return r
    return walk(mat.node_tree)

def new_skin(body, tint, red, age, old=False):
    """Zack-ish skin: warm saturated base, real flush on cheeks/nose/lips/ears, pores, roughness breakup,
    thin SSS (the thick SSS + flat albedo is what read as wax). Wrinkle bump driven by values 'wrinkle_*'."""
    if old: return
    mat0 = body.material_slots[0].material; img = find_diffuse(mat0)
    m = bpy.data.materials.new(body.name + "_Skin"); nt = m.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links.new
    out = N.new("ShaderNodeOutputMaterial"); bs = N.new("ShaderNodeBsdfPrincipled")
    tx = N.new("ShaderNodeTexImage"); tx.image = img
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.18; hs.inputs["Value"].default_value = 1.0
    L(tx.outputs["Color"], hs.inputs["Color"])
    tn = N.new("ShaderNodeMix"); tn.data_type = "RGBA"; tn.blend_type = "MULTIPLY"; tn.inputs["Factor"].default_value = 1.0
    tn.inputs["B"].default_value = (*tint, 1); L(hs.outputs["Color"], tn.inputs["A"])
    def attr(nm, kind="Fac"):
        a = N.new("ShaderNodeAttribute"); a.attribute_name = nm; return a.outputs[kind]
    rf = N.new("ShaderNodeMath"); rf.operation = "MULTIPLY"; rf.inputs[1].default_value = red; L(attr("flush"), rf.inputs[0])
    fl = N.new("ShaderNodeMix"); fl.data_type = "RGBA"; fl.blend_type = "MULTIPLY"; L(rf.outputs[0], fl.inputs["Factor"])
    fl.inputs["B"].default_value = (1.0, 0.55, 0.50, 1); L(tn.outputs["Result"], fl.inputs["A"])
    # wrinkle values (keyed per frame by set_expr): fore = brows up, fold = smile, crow = squint
    def val(nm, v=0.0):
        n = N.new("ShaderNodeValue"); n.name = nm; n.label = nm; n.outputs[0].default_value = v; return n.outputs[0]
    rest = attr("restpos", "Vector")
    sc = 1.0 / 0.0006                                         # pore size ~0.6 mm (restpos is metres)
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = sc
    L(rest, vo.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180; nz.inputs["Detail"].default_value = 6
    L(rest, nz.inputs["Vector"])
    # forehead lines: horizontal bands, crease lines on the smile fold + crow's feet
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 95
    wv.inputs["Distortion"].default_value = 3.0; wv.inputs["Detail"].default_value = 1.5; L(rest, wv.inputs["Vector"])
    wvc = N.new("ShaderNodeTexWave"); wvc.wave_type = "RINGS"; wvc.inputs["Scale"].default_value = 160
    wvc.inputs["Distortion"].default_value = 2.0; L(rest, wvc.inputs["Vector"])
    def mul(a, b):
        n = N.new("ShaderNodeMath"); n.operation = "MULTIPLY"; L(a, n.inputs[0])
        if isinstance(b, float): n.inputs[1].default_value = b
        else: L(b, n.inputs[1])
        return n.outputs[0]
    def add(a, b):
        n = N.new("ShaderNodeMath"); n.operation = "ADD"; L(a, n.inputs[0]); L(b, n.inputs[1]); return n.outputs[0]
    agew = 0.35 + 1.3 * max(0.0, age - 0.25)                 # older faces crease deeper, kids barely
    w_fore = mul(mul(attr("fore"), val("wrinkle_fore")), agew)
    w_fold = mul(mul(attr("fold"), val("wrinkle_fold")), agew + 0.35)
    w_crow = mul(mul(attr("crow"), val("wrinkle_crow")), agew)
    h_fore = mul(wv.outputs["Fac"], w_fore); h_crow = mul(wvc.outputs["Fac"], w_crow)
    crease = add(add(h_fore, h_crow), mul(w_fold, 1.0))
    # darken creases a touch (fake AO in the folds)
    dk = N.new("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"
    L(mul(crease, 0.35), dk.inputs["Factor"]); dk.inputs["B"].default_value = (0.62, 0.42, 0.38, 1); L(fl.outputs["Result"], dk.inputs["A"])
    L(dk.outputs["Result"], bs.inputs["Base Color"])
    # bump: pores + fine noise + creases
    hgt = add(add(mul(vo.outputs["Distance"], 1.0), mul(nz.outputs["Fac"], 0.25)), mul(crease, -1.4))
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.28; bp.inputs["Distance"].default_value = 0.0004
    L(hgt, bp.inputs["Height"]); L(bp.outputs["Normal"], bs.inputs["Normal"])
    # roughness: 0.42 base, oilier on nose/forehead (flush+fore), breakup noise
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.45; mr.inputs["To Max"].default_value = 0.62
    L(nz.outputs["Fac"], mr.inputs["Value"])
    oil = N.new("ShaderNodeMath"); oil.operation = "SUBTRACT"; L(mr.outputs["Result"], oil.inputs[0])
    L(mul(add(attr("fore"), mul(attr("flush"), 0.4)), 0.08), oil.inputs[1])
    L(oil.outputs[0], bs.inputs["Roughness"])
    bs.inputs["Subsurface Weight"].default_value = 0.22
    bs.inputs["Subsurface Radius"].default_value = (1.0, 0.38, 0.2)
    bs.inputs["Subsurface Scale"].default_value = 0.0035
    bs.inputs["Specular IOR Level"].default_value = 0.42
    bs.inputs["Coat Weight"].default_value = 0.0
    L(bs.outputs["BSDF"], out.inputs["Surface"])
    body.material_slots[0].material = m
    return m

def fix_parts(new, eye_tex=None, brow_dark=0.35, hair_col=None, brow_grey=False):
    for o in new:
        if o.type != "MESH": continue
        nm = o.name.lower()
        for sl in o.material_slots:
            mt = sl.material
            if not (mt and mt.node_tree): continue
            for n in mt.node_tree.nodes:
                if n.type != "BSDF_PRINCIPLED": continue
                if "high-poly" in nm:                               # WET eyes: catchlights, not matte plastic
                    n.inputs["Roughness"].default_value = 0.35                # iris must stay readable
                    n.inputs["Coat Weight"].default_value = 0.3; n.inputs["Coat Roughness"].default_value = 0.0   # small sharp catchlight
                    n.inputs["Coat IOR"].default_value = 1.3; n.inputs["Specular IOR Level"].default_value = 0.25
                    if eye_tex:
                        for t in mt.node_tree.nodes:
                            if t.type == "TEX_IMAGE": t.image = bpy.data.images.load(os.path.join(HERE, "tex", eye_tex))
                elif ("eyebrow" in nm) and brow_grey and n.inputs["Base Color"].is_linked:
                    lk = n.inputs["Base Color"].links[0]; gm = mt.node_tree.nodes.new("ShaderNodeMix"); gm.data_type = "RGBA"
                    gm.inputs["Factor"].default_value = 0.8; gm.inputs["B"].default_value = (0.72, 0.71, 0.68, 1)
                    mt.node_tree.links.new(lk.from_socket, gm.inputs["A"]); mt.node_tree.links.new(gm.outputs["Result"], n.inputs["Base Color"])
                elif "eyebrow" in nm or "eyelash" in nm:
                    if not n.inputs["Base Color"].is_linked:
                        c = n.inputs["Base Color"].default_value; n.inputs["Base Color"].default_value = (c[0] * brow_dark, c[1] * brow_dark, c[2] * brow_dark, 1)
                elif "teeth" in nm:
                    n.inputs["Roughness"].default_value = 0.32; n.inputs["Coat Weight"].default_value = 0.1
                    n.inputs["Subsurface Weight"].default_value = 0.15
                    for t in mt.node_tree.nodes:
                        if t.type == "TEX_IMAGE" and t.image:          # warm ivory, never the blue-grey we got under AgX
                            wm = mt.node_tree.nodes.new("ShaderNodeMix"); wm.data_type = "RGBA"; wm.blend_type = "MULTIPLY"
                            wm.inputs["Factor"].default_value = 1.0; wm.inputs["B"].default_value = (1.0, 0.9, 0.76, 1)
                            mt.node_tree.links.new(t.outputs["Color"], wm.inputs["A"]); mt.node_tree.links.new(wm.outputs["Result"], n.inputs["Base Color"]); break
                elif any(h in nm for h in ("short0", "long0", "bob0", "braid0", "ponytail0", "afro0")) and hair_col:
                    grey = hair_col[0] > 1.0                             # >1 = grey/white hair: mix toward it instead of multiply
                    mx = mt.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX" if grey else "MULTIPLY"
                    mx.inputs["Factor"].default_value = 0.82 if grey else 1.0
                    mx.inputs["B"].default_value = (*([c / 2.4 for c in hair_col] if grey else hair_col), 1)
                    src = n.inputs["Base Color"]
                    if src.is_linked:
                        lk = src.links[0]; mt.node_tree.links.new(lk.from_socket, mx.inputs["A"])
                    else: mx.inputs["A"].default_value = src.default_value
                    mt.node_tree.links.new(mx.outputs["Result"], src)

def make(name, pheno, targets, hair, brows, suit, skin, tint, red, eye_tex=None, hair_col=None, old=False, brow_grey=False):
    info = HumanService._create_default_human_info_dict()
    info["phenotype"].update(pheno); info["targets"] = targets; info["rig"] = "default"
    info["eyes"] = "high-poly/high-poly.mhclo"; info["eyebrows"] = f"{brows}/{brows}.mhclo"
    info["eyelashes"] = "eyelashes01/eyelashes01.mhclo"; info["teeth"] = "teeth_base/teeth_base.mhclo"
    info["tongue"] = "tongue01/tongue01.mhclo"
    if hair: info["hair"] = f"{hair}/{hair}.mhclo"
    info["clothes"] = [f"{s}/{s}.mhclo" for s in suit]
    info["skin_mhmat"] = f"{skin}/{skin}.mhmat"; info["skin_material_type"] = "ENHANCED_SSS"
    st = HumanService.get_default_deserialization_settings(); st["scale"] = 0.1
    before = set(bpy.data.objects)
    body = HumanService.deserialize_from_dict(info, st)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE"); arm.name = name + "_rig"; body.name = name + "_body"
    for o in new:
        if o.type == "MESH" and any(s in o.name.lower() for s in suit):
            dm = o.modifiers.new("ClothOut", "DISPLACE"); dm.strength = 0.006; dm.mid_level = 0.0
    FaceService.set_expression(body, {k: 0.01 for k in ALLKEYS})
    for k in body.data.shape_keys.key_blocks:
        if k.name.startswith("!ex-"): k.slider_max = 2.0; k.value = 0.0
    if old:   # the onion-short material, for the A/B
        def walk(nt):
            for n in nt.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Roughness"].default_value = max(n.inputs["Roughness"].default_value, 0.5); n.inputs["Coat Weight"].default_value = 0.0
                if n.type == "GROUP" and n.node_tree: walk(n.node_tree)
        walk(body.material_slots[0].material.node_tree)
    else:
        face_masks(arm, body, pheno.get("age", 0.5))
        new_skin(body, tint, red, pheno.get("age", 0.5))
        fix_parts(new, eye_tex=eye_tex, hair_col=hair_col, brow_grey=brow_grey)
    print("BODY", name, tuple(round(v, 2) for v in body.dimensions))
    return arm, body, new

OLD = any(v.endswith("_old") for v in VIEWS)
CAST = {}
# Mateo, 9: round face, big eyes, chubby cheeks, sun-tanned, dark messy hair
CAST["boy"] = make("Boy",
    {"gender": 1.0, "age": 0.17, "muscle": 0.45, "weight": 0.62, "height": 0.45, "proportions": 0.5,
     "race": {"caucasian": 0.8, "asian": 0.05, "african": 0.15}},
    [T("head-round", 0.55), T("r-eye-scale-incr", 0.55), T("l-eye-scale-incr", 0.55), T("r-cheek-volume-incr", 0.6),
     T("l-cheek-volume-incr", 0.6), T("chin-width-decr", 0.3), T("r-ear-flap-incr", 0.35), T("l-ear-flap-incr", 0.35)],
    "short02", "eyebrow001", ["male_casualsuit01", "shoes05"], "young_caucasian_male", (1.0, 0.86, 0.74), 0.55,
    eye_tex="eye_boy.png", hair_col=(0.35, 0.22, 0.14), old=OLD)
# Lucia, ~35: long face, strong cheekbones, braid, olive skin
CAST["mom"] = make("Mom",
    {"gender": 0.0, "age": 0.58, "muscle": 0.45, "weight": 0.5, "height": 0.5, "proportions": 0.7, "cupsize": 0.5, "firmness": 0.5,
     "race": {"caucasian": 0.8, "asian": 0.0, "african": 0.2}},
    [T("head-oval", 0.6), T("r-eye-scale-incr", 0.45), T("l-eye-scale-incr", 0.45), T("r-cheek-bones-incr", 0.45),
     T("l-cheek-bones-incr", 0.45), T("chin-width-decr", 0.45), T("chin-height-decr", 0.1), T("head-age-decr", 0.4)],
    "long01", "eyebrow010", ["female_elegantsuit01", "shoes06"], "young_caucasian_female", (1.0, 0.85, 0.72), 0.62,
    eye_tex="eye_mom.png", hair_col=(0.22, 0.13, 0.08), old=OLD)
# Bartolo the town crier, ~65: heavy, round nose, saggy cheeks, grey hair
CAST["crier"] = make("Crier",
    {"gender": 1.0, "age": 0.95, "muscle": 0.4, "weight": 0.85, "height": 0.48, "proportions": 0.4,
     "race": {"caucasian": 0.9, "asian": 0.0, "african": 0.1}},
    [T("head-round", 0.4), T("r-cheek-volume-incr", 0.7), T("l-cheek-volume-incr", 0.7), T("chin-prominent-incr", 0.4),
     T("r-eye-bag-incr", 0.6), T("l-eye-bag-incr", 0.6), T("r-ear-scale-incr", 0.4), T("l-ear-scale-incr", 0.4),
     T("head-age-incr", 1.0)],
    "short01", "eyebrow012", ["male_casualsuit03", "shoes04"], "old_caucasian_male", (1.0, 0.84, 0.74), 0.8,
    eye_tex="eye_crier.png", hair_col=(1.6, 1.6, 1.6), old=OLD, brow_grey=True)
# Pope Gregory XIII, 80 in 1582: thin long face, long nose, bald under the white skull cap, full white beard
CAST["pope"] = make("Pope",
    {"gender": 1.0, "age": 1.0, "muscle": 0.3, "weight": 0.42, "height": 0.45, "proportions": 0.4,
     "race": {"caucasian": 0.95, "asian": 0.0, "african": 0.05}},
    [T("head-oval", 0.6), T("r-eye-bag-incr", 0.7), T("l-eye-bag-incr", 0.7), T("r-cheek-bones-incr", 0.5),
     T("l-cheek-bones-incr", 0.5), T("r-cheek-volume-decr", 0.4), T("l-cheek-volume-decr", 0.4), T("head-age-incr", 1.0),
     T("chin-height-incr", 0.3)],
    None, "eyebrow012", ["male_elegantsuit01", "shoes01"], "old_caucasian_male", (1.0, 0.86, 0.78), 0.6,
    eye_tex="eye_crier.png", old=OLD, brow_grey=True)

# ------------------------------------------------------------------ 1582 costumes
import costume as C
FAB = {
    "linen":  C.fabric("Linen", (0.78, 0.71, 0.58), rough=0.9, weave=1400, bump=0.35),
    "linenW": C.fabric("LinenWhite", (0.88, 0.85, 0.77), rough=0.9, weave=1500, bump=0.3),
    "brown":  C.fabric("WoolBrown", (0.26, 0.16, 0.09), rough=0.95, weave=700, bump=0.45, sheen=0.6),
    "felt":   C.fabric("FeltDark", (0.13, 0.09, 0.06), rough=0.95, weave=420, bump=0.25, sheen=0.8),
    "green":  C.fabric("WoolGreen", (0.12, 0.22, 0.15), rough=0.92, weave=750, bump=0.4, sheen=0.6),
    "rust":   C.fabric("WoolRust", (0.40, 0.14, 0.07), rough=0.93, weave=700, bump=0.4, sheen=0.6),
    "red":    C.fabric("WoolRed", (0.48, 0.05, 0.04), rough=0.9, weave=700, bump=0.4, sheen=0.6),
    "hose":   C.fabric("WoolBlack", (0.035, 0.035, 0.04), rough=0.85, weave=900, bump=0.3, sheen=0.5),
    "blue":   C.fabric("FeltBlue", (0.05, 0.11, 0.30), rough=0.95, weave=420, bump=0.25, sheen=0.8),
    "leather":C.fabric("Leather", (0.16, 0.09, 0.05), rough=0.55, weave=200, bump=0.15, sheen=0.1),
    "pwhite": C.fabric("PopeWhite", (0.90, 0.88, 0.83), rough=0.6, weave=1600, bump=0.15, sheen=0.4),
    "pred":   C.fabric("PopeVelvet", (0.50, 0.02, 0.04), rough=0.7, weave=1800, bump=0.1, sheen=1.0),
    "beard":  C.fabric("BeardWhite", (0.86, 0.85, 0.82), rough=0.55, weave=2600, bump=0.6, sheen=1.0),
    "gold":   C.fabric("Gold", (0.75, 0.55, 0.2), rough=0.35, weave=300, bump=0.1, sheen=0.0),
}
FAB["gold"].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
def parts(who, key): return [o for o in CAST[who][2] if o.type == "MESH" and key in o.name.lower()]
def H(who, b): a = CAST[who][0]; return a.matrix_world @ a.data.bones[b].head_local
for who in CAST:
    if OLD: break
    arm, body, new = CAST[who]; nm = arm.name.replace("_rig", "")
    waist = H(who, "root").z + 0.02
    c, iod, nose, lip = C.face_pts(arm, body)
    for s in parts(who, "shoes"): C.retex(s, FAB["leather"])
    if who == "boy":
        for g in parts(who, "casualsuit"): C.split_retex(g, FAB["linen"], FAB["brown"], waist)
    elif who == "mom":
        for g in parts(who, "elegantsuit"): C.split_retex(g, FAB["green"], FAB["rust"], waist)
        wz = waist + 0.10; rx, ry = C.radius_at(body, wz)
        C.bell(arm, body, nm + "_Skirt", FAB["rust"], wz, 0.035, max(rx, ry) + 0.02, 0.36)
        C.arc_panel(arm, body, nm + "_Apron", FAB["linenW"], wz - 0.005, 0.30, max(rx, ry) + 0.03, 0.31, front=0.004)
        C.coif(arm, body, nm + "_Coif", FAB["linenW"])
    elif who == "crier":
        for g in parts(who, "casualsuit"): C.split_retex(g, FAB["red"], FAB["hose"], waist)
        C.flat_cap(arm, body, nm + "_Hat", FAB["felt"], FAB["red"], FAB["linenW"])
    elif who == "pope":
        for g in parts(who, "elegantsuit"): C.split_retex(g, FAB["pwhite"], FAB["pwhite"], waist)
        wz = waist + 0.06; rx, ry = C.radius_at(body, wz)
        C.bell(arm, body, nm + "_Robe", FAB["pwhite"], wz, 0.02, max(rx, ry) + 0.03, 0.30)
        C.zucchetto(arm, body, nm + "_Cap", FAB["pwhite"])

# ------------------------------------------------------------------ strand hair + beard (replaces the helmet hair)
import hair as HR
HM = {"boy": HR.hair_mat("HairBoy", 0.93, 0.4), "mom": HR.hair_mat("HairMom", 0.92, 0.3),
      "crier": HR.hair_mat("HairCrier", 0.18, 0.2, random_color=0.45), "pope": HR.hair_mat("HairPope", 0.04, 0.1, rough=0.45, random_color=0.2)}
for who in CAST:
    if OLD: break
    arm, body, new = CAST[who]; nm = arm.name.replace("_rig", "")
    for o in new:
        if any(h in o.name.lower() for h in ("short0", "long0", "bob0", "braid0", "ponytail0", "afro0")): o.hide_render = True; o.hide_viewport = True
    hc, c, top = C.skull(arm, body)
    tang = lambda d, n: (d - n * d.dot(n)).normalized()
    if who == "boy":
        crown = hc + Vector((0.01, 0.055, 0.07))
        def comb(p, n):
            away = tang(p - crown, n)
            if p.y < hc.y - 0.03: away = tang(away * 0.4 + Vector((0, -0.5, -1.0)), n)      # fringe falls on the forehead
            return away
        R = HR.sample(body, lambda p: True, 26000, seed=3, group="scalp")
        S = HR.grow(R, lambda p: 0.062 if p.y < hc.y - 0.03 else 0.046, comb, lift=0.1, noise=0.4, clumps=420, clump=0.6, center=hc, frizz=0.12)
        HR.make_curves(nm + "_Hair", S, HM[who], 0.00038, arm, "head")
    elif who == "mom":
        R = HR.sample(body, lambda p: p.y < hc.y - 0.0 and p.z > c.z + 0.0, 14000, seed=4, group="scalp")
        comb = lambda p, n: tang(Vector((0.55 if p.x > c.x else -0.55, 1.0, 0.25)), n)      # centre part, swept back under the coif
        S = HR.grow(R, lambda p: 0.06, comb, lift=0.05, noise=0.1, clumps=220, clump=0.55, center=hc)
        HR.make_curves(nm + "_Hair", S, HM[who], 0.00036, arm, "head")
    elif who in ("crier", "pope"):
        bald = hc.z + (0.045 if who == "crier" else 0.03)
        R = HR.sample(body, lambda p: p.z < bald or (who == "crier" and p.y > hc.y + 0.05), 10000 if who == "crier" else 7000, seed=5, group="scalp")
        comb = lambda p, n: tang(Vector((0.3 if p.x > c.x else -0.3, 0.55, -1.0)), n)
        S = HR.grow(R, lambda p: 0.028, comb, lift=0.3, noise=0.4, clumps=250, clump=0.4, center=hc, frizz=0.35)
        HR.make_curves(nm + "_Hair", S, HM[who], 0.00034, arm, "head")
    if who == "pope":
        c2, iod, nose, lip = C.face_pts(arm, body)
        front = c.y + 0.045
        def is_beard(p):
            if p.y > front: return False
            if abs(p.x - c.x) < 0.028 and lip.z - 0.010 < p.z < lip.z + 0.0015: return False          # keep the lips clear
            chin = c.z - 0.17 < p.z < lip.z - 0.010 and abs(p.x - c.x) < 0.066
            cheek = 0.036 < abs(p.x - c.x) < 0.066 and lip.z - 0.01 < p.z < c.z - 0.045
            mous = lip.z + 0.0015 < p.z < nose.z - 0.007 and abs(p.x - c.x) < 0.033
            return chin or cheek or mous
        on_jaw = lambda p: p.z < lip.z - 0.012 and abs(p.x - c.x) < 0.05
        RB = HR.sample(body, is_beard, 22000, seed=6)
        for part, sel, bone in (("Beard", lambda p: on_jaw(Vector(p)), "jaw"), ("BeardHead", lambda p: not on_jaw(Vector(p)), "head")):
            Rp = [r for r in RB if sel(r[0])]
            def ln(p):
                p = Vector(p)
                if p.z > lip.z: return 0.026                    # moustache
                return 0.055 + 0.07 * max(0.0, min(1.0, (lip.z - p.z) / 0.08))
            def cb(p, n):
                if p.z > lip.z: return Vector((0.9 if p.x > c.x else -0.9, -0.25, -0.8)).normalized()
                return Vector((-(p.x - c.x) * 2.0, -0.3, -1.0)).normalized()      # hangs DOWN (not along the skin), leaning to the chin
            S = HR.grow(Rp, ln, cb, npts=10, lift=0.12, gravity=0.6, noise=0.15, clumps=350, clump=0.75, frizz=0.08, project=False)
            HR.make_curves(nm + "_" + part, S, HM["pope"], 0.0005, arm, bone)

xs = {"boy": -0.3, "mom": -1.0, "crier": 0.4, "pope": 1.15}
for who, (arm, body, new) in CAST.items():
    arm.location = (xs[who], 0, 0)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
    D.relaxed_hands(arm); D.pose_arms(arm)
    for sd, sx in (("L", 1), ("R", -1)):
        D.rot_world(arm, arm.pose.bones["upperleg01." + sd], Vector((0, 1, 0)), sx * 4.5)
        D.rot_world(arm, arm.pose.bones["foot." + sd], Vector((0, 1, 0)), -sx * 4.5)
    bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.update()

# ------------------------------------------------------------------ draped capes + vest (built on the POSED body, arms down)
if not OLD:
    def HW(who, b): a = CAST[who][0]; return a.matrix_world @ a.data.bones[b].head_local
    def wear(who):
        arm, body, new = CAST[who]
        return [body] + [o for o in new if o.type == "MESH" and any(k in o.name.lower() for k in ("suit", "worksuit"))]
    # crier: blue felt shoulder cape with a gold hem, open a little at the front
    a = CAST["crier"][0]; nk = HW("crier", "neck01")
    C.drape(a, wear("crier"), "Crier_Cape", FAB["blue"], nk.z + 0.005, HW("crier", "spine03").z - 0.01, (a.location.x, nk.y + 0.01),
            clearance=0.02, flare=0.05, front_gap=9, trim=FAB["gold"], collar=0.058)
    # pope: red velvet mozzetta to the elbows, closed with a row of small red buttons
    a = CAST["pope"][0]; nk = HW("pope", "neck01")
    mz = C.drape(a, wear("pope"), "Pope_Mozzetta", FAB["pred"], nk.z + 0.005, HW("pope", "spine02").z - 0.035, (a.location.x, nk.y + 0.01),
                 clearance=0.016, flare=0.025, collar=0.055)
    fy = min(v.co.y for v in mz.data.vertices if abs(v.co.x - a.location.x) < 0.01 and v.co.z < nk.z - 0.06)
    C.buttons(a, "Pope_Moz", FAB["pred"], a.location.x, fy - 0.004, nk.z - 0.05, HW("pope", "spine02").z - 0.03, n=6)
    # boy: brown felt vest over the shirt, open at the front, no sleeves
    a = CAST["boy"][0]; nk = HW("boy", "neck01"); sx = abs(HW("boy", "shoulder01.L").x - a.location.x) + 0.03
    C.drape(a, wear("boy"), "Boy_Vest", FAB["felt"], nk.z - 0.012, HW("boy", "root").z + 0.03, (a.location.x, nk.y + 0.012),
            clearance=0.007, flare=0.0, front_gap=18, xlim=sx, collar=0.05, bone="spine03")

def set_expr(who, name, strength=1.0):
    arm, body, _ = CAST[who]
    want = EXPR[name]
    pre = arm.name.replace("_rig", "") + "_"
    for ob in [body] + [o for o in bpy.data.objects if o.name.startswith(pre) and o.type == "MESH" and o.data.shape_keys]:
        for k in ob.data.shape_keys.key_blocks:
            if k.name.startswith("!ex-"): k.value = min(2.0, want.get(k.name[4:], 0.0) * strength)
    g = lambda *ks: max([want.get(k, 0) for k in ks] + [0])
    m = body.material_slots[0].material
    if m and "wrinkle_fore" in m.node_tree.nodes:
        nd = m.node_tree.nodes
        nd["wrinkle_fore"].outputs[0].default_value = min(1.0, 0.6 * g("browInnerUp") + 0.5 * g("browOuterUpLeft", "browOuterUpRight") + 0.3 * g("browDownLeft"))
        nd["wrinkle_fold"].outputs[0].default_value = min(1.0, 0.7 * g("mouthSmileLeft", "mouthSmileRight") + 0.5 * g("noseSneerLeft") + 0.3 * g("cheekSquintLeft"))
        nd["wrinkle_crow"].outputs[0].default_value = min(1.0, 0.8 * g("eyeSquintLeft", "eyeSquintRight") + 0.4 * g("cheekSquintLeft"))
    # head acts too
    nod, tilt = POSE.get(name, (0, 0))
    hb = arm.pose.bones["head"]; hb.rotation_mode = "XYZ"; hb.matrix_basis.identity()
    bpy.context.view_layer.update()
    D.rot_world(arm, hb, Vector((1, 0, 0)), nod * strength); D.rot_world(arm, hb, Vector((0, 1, 0)), tilt * strength)

# ------------------------------------------------------------------ studio: Zack blue + warm key, cool fill, strong rims
bg_m = bpy.data.materials.new("Backdrop"); b = bg_m.node_tree.nodes["Principled BSDF"]
ZB = (0.085, 0.371, 0.730, 1)
b.inputs["Base Color"].default_value = tuple(c * 0.55 for c in ZB[:3]) + (1,); b.inputs["Roughness"].default_value = 0.95
b.inputs["Emission Color"].default_value = ZB; b.inputs["Emission Strength"].default_value = 0.10
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 3.0, 0), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(bg_m)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); bpy.context.object.data.materials.append(bg_m)
def area(name, loc, size, energy, color=(1, 1, 1), tgt=(0, 0, 1.3)):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
KEY = area("Key", (-1.6, -2.4, 2.4), 1.6, 380, (1.0, 0.88, 0.76))
area("Fill", (2.2, -2.2, 1.5), 2.5, 70, (0.80, 0.90, 1.0))
area("RimR", (1.3, 1.6, 2.2), 0.8, 260, (0.85, 0.95, 1.0))
area("RimL", (-1.4, 1.5, 2.0), 0.8, 200, (1.0, 0.92, 0.85))
CATCH = area("Catch", (0, -2.0, 1.4), 0.3, 6, (1, 1, 1))       # small eye catchlight from camera side
world = bpy.data.worlds.new("W"); scene.world = world
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.45, 0.65, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
cam_d = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
r = scene.render; r.engine = "CYCLES"; scene.cycles.samples = SAMPLES; scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
try:
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Punchy"
except Exception as e:
    print("LOOK", e)
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences; prefs.get_devices()
    for t in ("OPTIX", "CUDA", "HIP"):
        try:
            prefs.compute_device_type = t; prefs.get_devices()
            if any(d.type == t for d in prefs.devices):
                for d in prefs.devices: d.use = True
                scene.cycles.device = "GPU"; print("GPU", t); break
        except Exception: pass
except Exception as e: print("NOGPU", e)
if SAVE: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))

def head_pos(arm):
    bpy.context.view_layer.update(); return arm.matrix_world @ arm.pose.bones["head"].head
for v in VIEWS:
    if v == "cast":
        r.resolution_x = RESW; r.resolution_y = int(RESW * 0.75)
        cam_d.lens = 45; cam.location = (0.07, -5.2, 1.1); tgt = Vector((0.07, 0, 0.88)); cam_d.dof.use_dof = False
        for w in CAST: set_expr(w, "neutral")
    else:
        parts = v.split("_"); who, ex = parts[0], parts[1]
        for w in CAST: set_expr(w, "neutral")
        set_expr(who, ex)
        arm = CAST[who][0]
        h = head_pos(arm) + Vector((0, 0, 0.05 if who == "boy" else 0.065))
        r.resolution_x = RESW; r.resolution_y = RESW
        cam_d.lens = 85; cam.location = h + Vector((0.14, -1.2, 0.03)); tgt = h
        cam_d.dof.use_dof = True; cam_d.dof.focus_distance = (cam.location - h).length - 0.08; cam_d.dof.aperture_fstop = 4.0
        CATCH.location = cam.location + Vector((0.15, 0, 0.25))
        CATCH.rotation_euler = (h - CATCH.location).to_track_quat("-Z", "Y").to_euler()
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    r.filepath = os.path.join(OUT, f"{v}.png"); bpy.ops.render.render(write_still=True); print("RENDERED", v, flush=True)
