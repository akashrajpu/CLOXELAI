# "The Olympic Nap" (1904) - cast: Felix Carvajal, the dealer, a rival runner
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


OLD = False
CAST = {}
# Felix, 29: Cuban mailman - lean and short, long face, strong cheekbones, slight nose hump, tanned, dark side-parted hair + moustache
CAST["felix"] = make("Felix",
    {"gender": 1.0, "age": 0.52, "muscle": 0.55, "weight": 0.35, "height": 0.42, "proportions": 0.6,
     "race": {"caucasian": 0.72, "asian": 0.05, "african": 0.23}},
    [T("head-oval", 0.45), T("nose-hump-incr", 0.3), T("r-cheek-bones-incr", 0.45), T("l-cheek-bones-incr", 0.45),
     T("r-eye-scale-incr", 0.25), T("l-eye-scale-incr", 0.25), T("chin-prominent-incr", 0.2), T("mouth-scale-horiz-incr", 0.15)],
    "short04", "eyebrow001", ["male_casualsuit01", "shoes01"], "young_caucasian_male", (0.84, 0.64, 0.48), 0.5,
    eye_tex="eye_boy.png", hair_col=(0.08, 0.05, 0.03))
# Dealer, ~55: heavy round face, small eyes, bald crown with grey sides, big moustache
CAST["dealer"] = make("Dealer",
    {"gender": 1.0, "age": 0.8, "muscle": 0.4, "weight": 0.85, "height": 0.55, "proportions": 0.5,
     "race": {"caucasian": 0.95, "asian": 0.0, "african": 0.05}},
    [T("head-round", 0.6), T("r-eye-scale-decr", 0.3), T("l-eye-scale-decr", 0.3), T("nose-volume-incr", 0.5),
     T("r-cheek-volume-incr", 0.6), T("l-cheek-volume-incr", 0.6), T("r-eye-bag-incr", 0.5), T("l-eye-bag-incr", 0.5)],
    None, "eyebrow007", ["male_elegantsuit01", "shoes01"], "middleage_caucasian_male", (1.0, 0.83, 0.74), 0.7,
    eye_tex="eye_crier.png", brow_grey=True)
# Rival runner, ~25: tall athletic, narrow face, light brown hair, white running kit
CAST["runner"] = make("Runner",
    {"gender": 1.0, "age": 0.48, "muscle": 0.75, "weight": 0.4, "height": 0.62, "proportions": 0.7,
     "race": {"caucasian": 0.97, "asian": 0.0, "african": 0.03}},
    [T("head-oval", 0.6), T("nose-scale-vert-incr", 0.3), T("chin-width-decr", 0.3), T("r-ear-scale-incr", 0.3), T("l-ear-scale-incr", 0.3)],
    "short02", "eyebrow002", ["male_casualsuit02", "shoes05"], "young_caucasian_male", (1.0, 0.84, 0.75), 0.6,
    eye_tex="eye_mom.png", hair_col=(0.40, 0.27, 0.16))

# ------------------------------------------------------------------ clothes
import costume as C, random as _r
FAB = {
    "shirtW": C.fabric("ShirtWhite", (0.84, 0.82, 0.76), rough=0.85, weave=1500, bump=0.25),
    "trouser": C.fabric("TrouserBrown", (0.13, 0.10, 0.08), rough=0.95, weave=800, bump=0.4, sheen=0.4),
    "vest":   C.fabric("VestBrown", (0.20, 0.11, 0.06), rough=0.85, weave=900, bump=0.3, sheen=0.4),
    "kit":    C.fabric("KitWhite", (0.88, 0.87, 0.83), rough=0.85, weave=1400, bump=0.2),
    "leather":C.fabric("Leather", (0.10, 0.06, 0.035), rough=0.5, weave=200, bump=0.15, sheen=0.1),
}
def parts(who, key): return [o for o in CAST[who][2] if o.type == "MESH" and key in o.name.lower()]
def H(who, b): a = CAST[who][0]; return a.matrix_world @ a.data.bones[b].head_local
def cut_legs(obj, z_cut, name, fray=0.012, seed=1, body=None):
    """copy `obj` and delete everything of the trouser legs below z_cut (frayed, uneven hem) -> home-made shorts"""
    rr = _r.Random(seed)
    cp = obj.copy(); cp.data = obj.data.copy(); cp.name = name; bpy.context.scene.collection.objects.link(cp)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(cp.data); Mw = cp.matrix_world
    kill = [v for v in bm.verts if (Mw @ v.co).z < z_cut + rr.uniform(-fray, fray)]
    # show the bare legs: take the leg verts below the hem out of the body's "Delete.<suit>" mask group
    who_body = body
    if who_body:
        vg = next((g for g in who_body.vertex_groups if g.name.startswith("Delete.male_casual")), None)
        if vg:
            Bw = who_body.matrix_world
            vg.remove([v.index for v in who_body.data.vertices if (Bw @ v.co).z < z_cut - 0.015])
    bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(cp.data); bm.free()
    return cp
SHORTS = {}
for who in CAST:
    arm, body, new = CAST[who]; nm = arm.name.replace("_rig", "")
    waist = H(who, "root").z + 0.02
    for s in parts(who, "shoes"): C.retex(s, FAB["leather"])
    if who == "felix":
        for g in parts(who, "casualsuit"):
            C.split_retex(g, FAB["shirtW"], FAB["trouser"], waist)
            knee = H(who, "lowerleg01.L").z
            SHORTS[who] = cut_legs(g, knee + 0.06, "Felix_Shorts", 0.015, 3, body)
    elif who == "dealer":
        for g in parts(who, "elegantsuit"): C.split_retex(g, FAB["vest"], FAB["trouser"], waist)
    else:
        for g in parts(who, "casualsuit"):
            C.split_retex(g, FAB["kit"], FAB["kit"], waist)
            knee = H(who, "lowerleg01.L").z
            sh = cut_legs(g, knee + 0.13, "Runner_Shorts", 0.003, 5, body); g.hide_render = True; g.hide_viewport = True
            SHORTS[who] = sh
# race numbers on the chest
def bib(who, num):
    arm, body, new = CAST[who]; nm = arm.name.replace("_rig", "")
    p = os.path.join(HERE, "tex", f"bib_{num}.png")
    sp = H(who, "spine03"); nk = H(who, "neck01")
    # find the chest surface in front of spine03 with a ray from the front
    dg = bpy.context.evaluated_depsgraph_get(); z = sp.z + (nk.z - sp.z) * 0.15; ys = []
    for o_ in [body] + [o for o in list(new) + list(SHORTS.values()) if o.type == "MESH" and ("suit" in o.name.lower() or "Shorts" in o.name) and not o.hide_viewport]:
        be = o_.evaluated_get(dg); Mi = o_.matrix_world.inverted()
        hit, loc, nrm, _ = be.ray_cast(Mi @ Vector((sp.x, sp.y - 0.4, z)), (Mi.to_3x3() @ Vector((0, 1, 0))).normalized(), distance=1.0)
        if hit: ys.append((o_.matrix_world @ loc).y)
    y = (min(ys) - 0.008) if ys else sp.y - 0.16
    bw, bh = 0.15, 0.13
    vs = [(sp.x - bw / 2, y, z - bh / 2), (sp.x + bw / 2, y, z - bh / 2), (sp.x + bw / 2, y, z + bh / 2), (sp.x - bw / 2, y, z + bh / 2)]
    me = bpy.data.meshes.new(nm + "_Bib"); me.from_pydata(vs, [], [(0, 1, 2, 3)]); me.update()
    uv = me.uv_layers.new();
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    ob = bpy.data.objects.new(nm + "_Bib", me); bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new(nm + "_BibMat"); nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(p); nt.links.new(tx.outputs[0], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.85; me.materials.append(m)
    ob.modifiers.new("t", "SOLIDIFY").thickness = 0.002
    C.attach(ob, arm, "spine03")
bib("felix", 3); bib("runner", 7)

# ------------------------------------------------------------------ strand hair + moustaches
import hair as HR
HM = {"felix": HR.hair_mat("HairFelix", 0.97, 0.2), "dealer": HR.hair_mat("HairDealer", 0.35, 0.2, random_color=0.3),
      "runner": HR.hair_mat("HairRunner", 0.6, 0.5)}
tang = lambda d, n: (d - n * d.dot(n)).normalized()
for who in CAST:
    arm, body, new = CAST[who]; nm = arm.name.replace("_rig", "")
    for o in new:
        if any(h in o.name.lower() for h in ("short0", "long0", "bob0", "braid0", "ponytail0", "afro0")): o.hide_render = True; o.hide_viewport = True
    hc, c, top = C.skull(arm, body)
    if who == "felix":                       # side part on his left, combed flat with pomade
        px = c.x + 0.028
        def comb(p, n):
            d = Vector((-1.0 if p.x < px else 1.0, 0.5, 0.1)) if p.y < hc.y else Vector((0.25 if p.x > c.x else -0.25, 0.4, -1.0))
            return tang(d, n)
        R = HR.sample(body, lambda p: True, 22000, seed=11, group="scalp")
        S = HR.grow(R, lambda p: 0.045 if p.z > hc.z else 0.025, comb, lift=0.04, noise=0.12, clumps=320, clump=0.7, center=hc, frizz=0.03)
        HR.make_curves(nm + "_Hair", S, HM[who], 0.00036, arm, "head")
    elif who == "dealer":
        bald = hc.z + 0.03
        R = HR.sample(body, lambda p: p.z < bald or p.y > hc.y + 0.05, 9000, seed=12, group="scalp")
        comb = lambda p, n: tang(Vector((0.3 if p.x > c.x else -0.3, 0.55, -1.0)), n)
        S = HR.grow(R, lambda p: 0.022, comb, lift=0.25, noise=0.35, clumps=250, clump=0.4, center=hc, frizz=0.3)
        HR.make_curves(nm + "_Hair", S, HM[who], 0.00034, arm, "head")
    else:
        crown = hc + Vector((0.0, 0.05, 0.07))
        comb = lambda p, n: tang(p - crown, n)
        R = HR.sample(body, lambda p: True, 18000, seed=13, group="scalp")
        S = HR.grow(R, lambda p: 0.03, comb, lift=0.15, noise=0.3, clumps=400, clump=0.6, center=hc, frizz=0.1)
        HR.make_curves(nm + "_Hair", S, HM[who], 0.00036, arm, "head")
    if who in ("felix", "dealer"):            # moustache only
        c2, iod, nose, lip = C.face_pts(arm, body)
        front = c.y + 0.045; wide = 0.034 if who == "felix" else 0.045
        mous = lambda p: p.y < front and lip.z + 0.0015 < p.z < nose.z - 0.006 and abs(p.x - c.x) < wide
        RB = HR.sample(body, mous, 4500, seed=14)
        ln = lambda p: 0.016 if who == "felix" else 0.026
        cb = lambda p, n: Vector((0.9 if p.x > c.x else -0.9, -0.25, -0.75)).normalized()
        S = HR.grow(RB, ln, cb, npts=8, lift=0.06, gravity=0.5, noise=0.25, clumps=260, clump=0.35, frizz=0.12, project=False)
        HR.make_curves(nm + "_Moustache", S, HM[who], 0.00032, arm, "head")

xs = {"felix": -0.2, "dealer": 0.7, "runner": 1.6}
for who, (arm, body, new) in CAST.items():
    arm.location = (xs[who], 0, 0)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="POSE")
    D.relaxed_hands(arm); D.pose_arms(arm)
    for sd, sx in (("L", 1), ("R", -1)):
        D.rot_world(arm, arm.pose.bones["upperleg01." + sd], Vector((0, 1, 0)), sx * 4.5)
        D.rot_world(arm, arm.pose.bones["foot." + sd], Vector((0, 1, 0)), -sx * 4.5)
    bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.update()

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
        cam_d.lens = 45; cam.location = (0.7, -4.6, 1.05); tgt = Vector((0.7, 0, 0.9)); cam_d.dof.use_dof = False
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
