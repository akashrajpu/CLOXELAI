"""Dedicated 3D Story Engine for Cloxel Ultra -> '🎬 3D Cartoon Blender New'.
Uses Three.js + rigged MakeHuman CC0 characters + GTAO/DOF/ACES + Gemini/IndicF5/Edge-TTS
+ Chrome Devanagari/English overlays. Completely isolated from all other Cloxel modes.
"""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
import requests

REPO_ROOT = Path(__file__).resolve().parent
SKILL_DIR = REPO_ROOT / ".agents/skills/cartoon-blender-new"
SCRIPTS_DIR = SKILL_DIR / "scripts"
CB3D_ASSETS = REPO_ROOT / "cb3d_assets"
CACHE_STUDIO = REPO_ROOT / "horror_3d_studio"


def _detect_mood_and_lang(topic: str, script_text: str, voice_id: str) -> tuple[str, str, str, str]:
    blob = f"{topic} {script_text}".lower()
    is_hindi = bool(re.search(r"[\u0900-\u097F]", blob)) or ("hi-in" in str(voice_id or "").lower())
    lang = "Hindi" if is_hindi else "English"

    if any(k in blob for k in ("horror", "bhoot", "ghost", "shaitan", "pishach", "amavas", "darr", "खौफ", "भूत", "डरावनी", "अमावस", "चुड़ैल", "मंदिर", "साया")):
        mood, tts_voice = "horror", "Charon"
    elif any(k in blob for k in ("crime", "mystery", "murder", "secret", "raaz", "राज़", "अपराध", "जासूस")):
        mood, tts_voice = "thriller", "Fenrir"
    elif any(k in blob for k in ("sad", "emotional", "cry", "pain", "dukh", "दर्द", "आँसू", "माँ")):
        mood, tts_voice = "sad", "Kore"
    elif any(k in blob for k in ("kids", "moral", "jungle", "animal", "cartoon", "funny", "बच्चों", "कहानी", "जादू", "दोस्त")):
        mood, tts_voice = "kids", "Puck"
    else:
        mood, tts_voice = "documentary", "Charon"

    badge = "पूरी कहानी" if is_hindi else "FULL STORY"
    return mood, lang, tts_voice, badge


def _plan_story_scenes(req, mood: str, lang: str, tts_voice: str) -> dict:
    topic = (getattr(req, "topic", None) or "A Mysterious Night").strip()
    full_script = (getattr(req, "full_script", None) or "").strip()
    raw_scenes = getattr(req, "scenes", None) or []
    dur = int(getattr(req, "duration", 60) or 60)
    target_n = max(4, min(8, round(dur / 8.5)))

    api_key = os.getenv("GEMINI_API_KEY") or getattr(req, "api_key", None)
    if api_key and not raw_scenes:
        from director_verified_engine import DOCUMENTARY_EXAMPLES
        src_hint = f"Use and adapt this user script verbatim where possible:\n{full_script}" if full_script else f"Create a gripping documentary/story on: {topic}"
        prompt = (
            f"You are a 3D Documentary & Story Director. Language={lang}, Genre/Mood={mood}, TargetScenes={target_n}.\n"
            f"{DOCUMENTARY_EXAMPLES}\n"
            f"{src_hint}\n\n"
            "Return ONLY valid JSON with keys:\n"
            '{"title": "short catchy title (max 5 words)", "subtitle": "short 3-word tagline", "scenes": ['
            '{"id": 0, "key": "short_snake_key", "style": "acting emotion instruction in English", '
            '"caption": "short readable subtitle line", "vo": "expressive spoken line with ... pauses", '
            '"env": "one of flower_meadow|mountain_waterfall|royal_palace|moonlit_lake|rainy_street|rooftop_city|campfire_forest|ancient_temple|battlefield_fort|sunrise_meadow", '
            '"action": "one of explain_present|walk_together|dramatic_confront|solo_look_moon|kneel_pray|hero_stand|slow_dance|sit_bench", '
            '"camera": "one of orbit_slow|dolly_in_hero|low_angle_epic|over_shoulder|crane_reveal|silhouette_wide", '
            '"weather": "one of fireflies|embers|rain|petals|stars|none", '
            '"lighting_color": "#hex"}]}\n'
            f"Use {lang} script for title, subtitle, caption, and vo. Make exactly {target_n} unique scenes (NEVER repeat env+camera back-to-back)."
        )
        for model in ("gemini-3-flash-preview", "gemini-2.5-flash", "gemini-2.0-flash"):
            try:
                r = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}",
                    json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}},
                    timeout=35,
                )
                if r.status_code == 200:
                    txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                    parsed = json.loads(txt)
                    if parsed.get("scenes"):
                        return parsed
            except Exception as e_g:
                print(f"⚠️ [CB3D Planner] {model} fallback: {e_g}")

    # Deterministic offline fallback splitter
    lines = []
    if raw_scenes:
        lines = [str(getattr(s, "text", "") or "").strip() for s in raw_scenes if str(getattr(s, "text", "") or "").strip()]
    elif full_script:
        lines = [p.strip() for p in re.split(r"[।\.\n!?]+", full_script) if len(p.strip()) > 4][:8]
    if not lines:
        lines = (
            [
                f"{topic} की इस कहानी की शुरुआत एक अजीब रात से हुई।",
                "सब कुछ शांत दिख रहा था, लेकिन अंदर कुछ बड़ा छिपा था।",
                "हर कदम पर एक नया राज़ सामने आ रहा था।",
                "अंत में सच ऐसा निकला जिसने सबको हैरान कर दिया।",
            ]
            if lang == "Hindi"
            else [
                f"It started on a quiet night around {topic}.",
                "Everything looked calm, yet a secret waited beneath.",
                "With every step, the mystery grew deeper.",
                "And the final truth changed everything forever.",
            ]
        )

    envs = ["ancient_temple", "campfire_forest", "rainy_street", "royal_palace", "mountain_waterfall", "rooftop_city"]
    actions = ["explain_present", "walk_together", "dramatic_confront", "solo_look_moon", "hero_stand", "slow_dance"]
    cams = ["orbit_slow", "dolly_in_hero", "crane_reveal", "low_angle_epic", "over_shoulder", "silhouette_wide"]
    scenes = []
    for i, ln in enumerate(lines[:8]):
        scenes.append({
            "id": i,
            "key": f"scene_{i}",
            "style": "Deep dramatic storytelling tone with natural pauses" if mood in ("horror", "thriller") else "Clear expressive warm storytelling tone",
            "caption": ln,
            "vo": ln,
            "env": envs[i % len(envs)],
            "action": actions[i % len(actions)],
            "camera": cams[i % len(cams)],
            "weather": "embers" if mood in ("horror", "thriller", "epic") else "fireflies",
        })
    return {"title": topic[:32], "subtitle": "", "scenes": scenes}


def _write_universal_scene_js(scene_js_path: Path, scenes_cfg: list[dict], cut_arr: list[float], mood: str):
    """Writes a complete Three.js + MakeHuman multi-environment 3D scene.js driven by scenes_cfg + cut_arr."""
    cfg_json = json.dumps(scenes_cfg, ensure_ascii=False)
    cut_json = json.dumps(cut_arr)
    is_dark = "true" if mood in ("horror", "thriller", "sad") else "false"

    code = f"""// Auto-generated Cloxel 3D Cartoon Blender New Scene (MakeHuman + Three.js + GTAO + DOF + ACES)
import * as THREE from 'three';
import {{RoomEnvironment}} from 'three/addons/environments/RoomEnvironment.js';
import {{EffectComposer}} from 'three/addons/postprocessing/EffectComposer.js';
import {{RenderPass}} from 'three/addons/postprocessing/RenderPass.js';
import {{GTAOPass}} from 'three/addons/postprocessing/GTAOPass.js';
import {{ShaderPass}} from 'three/addons/postprocessing/ShaderPass.js';
import {{RoundedBoxGeometry}} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {{loadChar}} from './char.js';
import * as T from './tex.js';

const Q = new URLSearchParams(location.search);
const W = +(Q.get('w') || 1280);
const H = +(Q.get('h') || Math.round(W * 9 / 16));
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const M = THREE.MathUtils;
const PI = Math.PI;
const IS_DARK = {is_dark};

const r = new THREE.WebGLRenderer({{antialias: false, preserveDrawingBuffer: true}});
r.setSize(W, H);
document.body.append(r.domElement);
r.shadowMap.enabled = true;
r.shadowMap.type = THREE.PCFShadowMap;
r.toneMapping = THREE.NoToneMapping;

const S = new THREE.Scene();
S.background = new THREE.Color(IS_DARK ? 0x03050a : 0x162436);
S.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(38, W / H, 0.05, 90);

const std = (o) => new THREE.MeshStandardMaterial({{roughness: 0.85, ...o}});
const add = (p, g, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => {{
  const a = new THREE.Mesh(g, m);
  a.position.set(x, y, z); a.rotation.set(rx, ry, rz);
  a.castShadow = a.receiveShadow = true; p.add(a); return a;
}};
const box = (p, m, w, h, d, x, y, z, ry = 0, b = 0.015) =>
  add(p, new RoundedBoxGeometry(w, h, d, 2, Math.min(b, w / 3, h / 3, d / 3)), m, x, y, z, 0, ry);
const cyl = (p, m, a, b, h, x, y, z, n = 20) => add(p, new THREE.CylinderGeometry(a, b, h, n), m, x, y, z);
const plane = (p, m, w, h, x, y, z, rx = 0, ry = 0) => {{
  const a = add(p, new THREE.PlaneGeometry(w, h), m, x, y, z, rx, ry); a.castShadow = false; return a;
}};
const lathe = (p, m, pts, x, y, z, n = 28) =>
  add(p, new THREE.LatheGeometry(pts.map((q) => new THREE.Vector2(...q)), n), m, x, y, z);
const torus = (p, m, rad, tube, x, y, z, rx = 0, ry = 0, rz = 0) =>
  add(p, new THREE.TorusGeometry(rad, tube, 10, 20), m, x, y, z, rx, ry, rz);
const spot = (p, c, i, x, y, z, tx, ty, tz, ang = 0.6, pen = 0.75, sh = 1, sz = 1024) => {{
  const l = new THREE.SpotLight(c, i, 0, ang, pen, 2);
  l.position.set(x, y, z); l.target.position.set(tx, ty, tz); p.add(l, l.target);
  if (sh) {{ l.castShadow = true; l.shadow.mapSize.set(sz, sz); l.shadow.bias = -0.0004; l.shadow.normalBias = 0.015; l.shadow.camera.near = 0.1; l.shadow.camera.far = 22; }}
  return l;
}};
const pt = (p, c, i, x, y, z) => {{ const l = new THREE.PointLight(c, i, 0, 2); l.position.set(x, y, z); p.add(l); return l; }};

T.reseed(101);
const weave = T.weave();
const stoneTex = T.stone([4, 4]);
const woodDark = T.wood([46, 28, 18], 6, [2, 2]);
const woodWarm = T.wood([78, 46, 26], 5, [1.5, 1.5]);
const mudTex = T.plaster([76, 60, 46], [2, 2], 0.55);
const thatchTex = T.wood([78, 62, 34], 12, [4, 2]);
const mStone = std({{map: stoneTex, color: 0x62666e, roughness: 0.92, bumpMap: stoneTex, bumpScale: 0.03}});
const mStoneDark = std({{map: stoneTex, color: 0x353942, roughness: 0.95, bumpMap: stoneTex, bumpScale: 0.04}});
const mEarth = std({{map: mudTex, color: IS_DARK ? 0x32261e : 0x524436, roughness: 0.98}});
const mMud = std({{map: mudTex, color: 0x7c644e, roughness: 0.95}});
const mThatch = std({{map: thatchTex, color: 0x68502e, roughness: 0.96}});
const mWood = std({{map: woodDark, roughness: 0.84}});
const mWood2 = std({{map: woodWarm, roughness: 0.78}});
const mIron = std({{color: 0x262220, metalness: 0.78, roughness: 0.56}});
const mBrass = std({{color: 0xc2933e, metalness: 0.86, roughness: 0.34}});

const moonTex = T.cv(256, 256, (c, w, h) => {{
  const g = c.createRadialGradient(w / 2, h / 2, 10, w / 2, h / 2, 115);
  g.addColorStop(0, '#fff7dc'); g.addColorStop(0.7, '#dfd9c6'); g.addColorStop(1, '#9ca6b8');
  c.fillStyle = g; c.fillRect(0, 0, w, h);
}});
const scrollTex = T.cv(512, 512, (c, w, h) => {{
  c.fillStyle = '#c9b084'; c.fillRect(0, 0, w, h);
  c.strokeStyle = IS_DARK ? '#72120c' : '#1d4ed8'; c.lineWidth = 6;
  c.beginPath(); c.arc(w / 2, h * 0.44, 105, 0, 7); c.stroke();
  c.beginPath(); c.arc(w / 2, h * 0.44, 65, 0, 7); c.stroke();
  c.fillStyle = '#2d1c12';
  for (let y = 330; y <= 450; y += 28) c.fillRect(72, y, 330 - ((y * 17) % 85), 6);
}});

function deadTree(p, x, z, sc = 1, ry = 0) {{
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; g.scale.setScalar(sc); p.add(g);
  cyl(g, mWood, 0.13, 0.25, 3.4, 0, 1.7, 0, 10);
  for (const [bx, by, bz, r1, r2, bh, rx, ry2, rz] of [[0.02, 2.2, 0, 0.08, 0.025, 1.7, 0.2, 0.1, 0.72], [-0.02, 2.5, 0, 0.075, 0.022, 1.6, -0.25, -0.1, -0.78]]) {{
    const piv = new THREE.Group(); piv.position.set(bx, by, bz); piv.rotation.set(rx, ry2, rz); g.add(piv);
    cyl(piv, mWood, r2, r1, bh, 0, bh * 0.48, 0, 8);
  }}
}}
function hut(p, x, z, ry = 0, lit = false) {{
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; p.add(g);
  box(g, mMud, 3.2, 2.1, 2.8, 0, 1.05, 0);
  add(g, new THREE.ConeGeometry(2.55, 1.45, 4), mThatch, 0, 2.72, 0, 0, PI / 4, 0);
  box(g, mWood, 0.96, 1.65, 0.14, 0, 0.825, 1.38);
  plane(g, lit ? new THREE.MeshBasicMaterial({{color: new THREE.Color(1.2, 0.65, 0.22)}}) : std({{color: 0x090a0e}}), 0.42, 0.42, 0.92, 1.22, 1.445);
}}
function diya(p, x, y, z, sc = 1) {{
  const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(sc); p.add(g);
  lathe(g, mBrass, [[0, 0], [0.05, 0], [0.075, 0.028], [0.02, 0.008], [0, 0.008]], 0, 0, 0, 16);
  const fl = add(g, new THREE.ConeGeometry(0.015, 0.052, 10), new THREE.MeshBasicMaterial({{color: new THREE.Color(6.2, 2.8, 0.7)}}), 0, 0.048, 0);
  fl.castShadow = fl.receiveShadow = false; g.flame = fl; return g;
}}
function makeTorch() {{
  const g = new THREE.Group();
  cyl(g, mWood, 0.022, 0.018, 0.65, 0, 0.25, 0, 10);
  const f1 = add(g, new THREE.ConeGeometry(0.065, 0.24, 10), new THREE.MeshBasicMaterial({{color: new THREE.Color(6.5, 2.2, 0.35), transparent: true, opacity: 0.9}}), 0, 0.72, 0);
  f1.castShadow = f1.receiveShadow = false; g.f1 = f1; return g;
}}

const SETS = {{}};
const mk = (n) => {{ const g = new THREE.Group(); g.visible = false; S.add(g); SETS[n] = g; g.L = {{}}; return g; }};

// 1. TEMPLE / OUTDOOR THRESHOLD
{{
  const g = mk('temple');
  plane(g, mEarth, 42, 42, 0, 0, 0, -PI / 2);
  plane(g, mStoneDark, 2.6, 16, 0, 0.008, 4.5, -PI / 2);
  plane(g, new THREE.MeshBasicMaterial({{color: IS_DARK ? 0x0a1428 : 0x2a4a78}}), 65, 36, 0, 12, -19.5).receiveShadow = false;
  add(g, new THREE.CircleGeometry(2.0, 28), new THREE.MeshBasicMaterial({{map: moonTex, color: new THREE.Color(1.3, 1.4, 1.65)}}), -4.2, 5.8, -15.5).castShadow = false;
  box(g, mStoneDark, 6.4, 0.36, 3.6, 0, 0.18, -3.2);
  box(g, mStone, 5.4, 3.8, 0.9, -2.95, 2.26, -3.45);
  box(g, mStone, 5.4, 3.8, 0.9, 2.95, 2.26, -3.45);
  box(g, mStone, 2.6, 1.4, 0.95, 0, 3.55, -3.45);
  for (const s of [-1, 1]) {{ box(g, mStoneDark, 0.34, 2.75, 0.56, s * 0.92, 1.72, -3.05); cyl(g, mStone, 0.18, 0.22, 3.6, s * 2.25, 2.16, -2.05, 14); }}
  const caveBg = plane(g, new THREE.MeshBasicMaterial({{color: IS_DARK ? 0x420a05 : 0xffd296}}), 2.6, 2.9, 0, 1.75, -5.05);
  hut(g, -4.6, 2.2, 0.72, true); hut(g, 4.6, 2.0, -0.78, false);
  deadTree(g, -3.2, -1.6, 1.15, 0.4); deadTree(g, 3.6, -2.0, 1.05, -0.6);
  g.L.diya = diya(g, -0.46, 0.37, -1.7, 1.4);
  g.L.moon = spot(g, 0xa8c6ff, 440, -4.8, 9.5, 9.0, 0, 1.8, -2.8, 0.85, 0.9, 1, 1024);
  g.L.rim = spot(g, 0x82a6f8, 190, 5.2, 7.0, 5.0, 0, 1.5, -2.8, 0.85, 0.9, 0);
  g.L.fill = pt(g, 0x4566ad, 7.0, 0, 3.2, 4.8);
  g.L.hell = spot(g, IS_DARK ? 0xff3b14 : 0xffc878, 55, 0, 2.0, -5.0, 0, 1.2, 1.2, 0.7, 0.7, 1, 1024);
  g.env = IS_DARK ? 0.24 : 0.42;
}}

// 2. CAMPFIRE CIRCLE
{{
  const g = mk('fire');
  plane(g, mEarth, 40, 40, 0, 0, 0, -PI / 2);
  plane(g, new THREE.MeshBasicMaterial({{color: 0x050814}}), 60, 34, 0, 12, -18).receiveShadow = false;
  add(g, new THREE.CircleGeometry(1.9, 28), new THREE.MeshBasicMaterial({{map: moonTex}}), 4.6, 7.2, -15.5).castShadow = false;
  for (let i = 0; i < 12; i++) {{ const a = (i / 12) * PI * 2; add(g, new THREE.DodecahedronGeometry(0.11, 1), mStoneDark, Math.cos(a) * 0.62, 0.06, Math.sin(a) * 0.62); }}
  const fl = add(g, new THREE.ConeGeometry(0.2, 0.75, 10), new THREE.MeshBasicMaterial({{color: new THREE.Color(7.5, 2.5, 0.4)}}), 0, 0.42, 0);
  fl.castShadow = fl.receiveShadow = false; g.L.fl = fl;
  g.L.seats = [];
  for (let i = 0; i < 7; i++) {{
    const a = (i / 7) * PI * 2 - PI / 2, sx = Math.cos(a) * 1.92, sz = Math.sin(a) * 1.92, rot = Math.atan2(-sx, -sz);
    box(g, mWood2, 0.62, 0.07, 0.42, sx, 0.41, sz, rot); g.L.seats.push({{x: sx, z: sz, ry: rot}});
  }}
  hut(g, -6.0, -5.0, 0.7, false); hut(g, 5.8, -5.4, -0.65, false);
  g.L.fireP = pt(g, 0xff7b29, 12.0, 0, 0.65, 0);
  g.L.moon = spot(g, 0x8cb0ff, 180, 4.5, 9.5, -9.0, 0, 0.9, 0, 1.0, 0.9, 0);
  g.env = 0.18;
}}

// 3. HUT / STUDY ROOM & RITUAL TABLE
{{
  const g = mk('hut');
  plane(g, mEarth, 4.8, 4.4, 0, 0, 0, -PI / 2);
  plane(g, mMud, 4.8, 2.8, 0, 1.4, -2.2); plane(g, mMud, 4.4, 2.8, -2.4, 1.4, 0, 0, PI / 2); plane(g, mMud, 4.4, 2.8, 2.4, 1.4, 0, 0, -PI / 2);
  const tb = new THREE.Group(); tb.position.set(0.42, 0, -0.78); g.add(tb);
  box(tb, mWood2, 1.15, 0.05, 0.74, 0, 0.72, 0);
  for (const [a, b] of [[-0.5, -0.3], [0.5, -0.3], [-0.5, 0.3], [0.5, 0.3]]) box(tb, mWood, 0.055, 0.7, 0.055, a, 0.35, b);
  plane(tb, std({{map: scrollTex, roughness: 0.92}}), 0.44, 0.36, -0.05, 0.748, 0.03, -PI / 2);
  torus(tb, mBrass, 0.055, 0.008, 0.22, 0.752, 0.08, PI / 2, 0, 0);
  g.L.diya = diya(tb, -0.36, 0.745, -0.18, 1.3);
  g.L.lampP = pt(g, 0xff923e, 7.5, 0.1, 1.85, -0.35);
  g.L.tableP = pt(g, 0xff8a30, 4.2, 0.08, 0.98, -0.95);
  g.L.winSpot = spot(g, 0x8db2ff, 40, 1.2, 2.2, -3.2, 0.2, 0.9, 0.2, 0.85, 0.9, 0);
  g.env = 0.20;
}}
SETS.room = SETS.hut; // shared interior architecture

// 4. STREET MARCH
{{
  const g = mk('street');
  plane(g, mEarth, 42, 48, 0, 0, 0, -PI / 2);
  plane(g, mStoneDark, 2.8, 28, 0, 0.008, -2, -PI / 2);
  plane(g, new THREE.MeshBasicMaterial({{color: IS_DARK ? 0x060a16 : 0x2a4870}}), 70, 36, 0, 12, -22).receiveShadow = false;
  add(g, new THREE.CircleGeometry(2.0, 28), new THREE.MeshBasicMaterial({{map: moonTex}}), 4.2, 6.4, -18).castShadow = false;
  hut(g, -4.4, -1.5, 1.35, false); hut(g, 4.5, -2.0, -1.35, false);
  deadTree(g, -3.4, -4.5, 1.15, 0.5); deadTree(g, 3.5, -5.0, 1.2, -0.7);
  g.L.moon = spot(g, 0x7ea2f0, 260, 4.5, 9.0, 8.0, 0, 1.2, -3.0, 0.95, 0.9, 1, 1024);
  g.L.torchLight = pt(g, 0xff6e20, 11.0, 0, 1.9, -1.2);
  g.L.fill = pt(g, 0x3b5894, 4.5, 0, 3.2, 4.0);
  g.env = IS_DARK ? 0.16 : 0.36;
}}

// 5. DAWN COURTYARD
{{
  const g = mk('dawn');
  plane(g, mEarth, 42, 42, 0, 0, 0, -PI / 2);
  plane(g, mStoneDark, 2.6, 16, 0, 0.008, 4.5, -PI / 2);
  plane(g, new THREE.MeshBasicMaterial({{color: 0x3b5272}}), 65, 36, 0, 12, -19.5).receiveShadow = false;
  box(g, mStoneDark, 6.4, 0.36, 3.6, 0, 0.18, -3.2);
  hut(g, -4.6, 2.2, 0.72, false); hut(g, 4.6, 2.0, -0.78, false);
  g.L.sun = spot(g, 0xffe2b0, 490, -4.8, 9.5, 9.0, 0, 1.8, -2.8, 0.85, 0.9, 1, 1024);
  g.L.fill = pt(g, 0x88a4cc, 12.0, 0, 3.2, 4.8);
  g.env = 0.42;
}}

// ---------- CHARACTERS
const gy = (top, bot) => ({{male_casualsuit01: {{top, bot, y: 0.95}}}});
const cc = {{male_casualsuit01: 0xffffff}};
const smBoy = T.gown('#a68b67', '#5a432d', '70,56,42');
const smDoppel = T.gown('#16131a', '#0a080c', '14,12,16');
const smE1 = T.gown('#2a201b', '#17110e', '22,18,16');
const smE2 = T.gown('#362b26', '#1e1612', '32,26,22');

const C = {{}};
const boyBase = {{hair: 0x120c08, eye: 'brown_eye.png', cloth: weave, smock: 1, cloth_col: cc}};
C.boy = await loadChar('boy', {{...boyBase, smockTex: smBoy, gray: gy(0xa68b67, 0x3b2c20)}}); C.boy.root.scale.setScalar(0.87);
C.doppel = await loadChar('boy', {{...boyBase, smockTex: smDoppel, gray: gy(0x16131a, 0x0a080c)}}); C.doppel.root.scale.setScalar(0.88);
C.amma = await loadChar('amma', {{hair: 0x262322, eye: 'brown_eye.png', cloth: weave, cloth_col: {{Sari1: 0x7c2026}}}}); C.amma.root.scale.setScalar(0.95);
C.e1 = await loadChar('elder1', {{hair: 0x6e6a65, eye: 'brownlight_eye.png', cloth: weave, smock: 1, smockTex: smE1, cloth_col: cc, gray: gy(0x2a201b, 0x17110e)}});
C.e2 = await loadChar('elder2', {{hair: 0x28221e, eye: 'brownlight_eye.png', cloth: weave, smock: 1, smockTex: smE2, cloth_col: cc, gray: gy(0x362b26, 0x1e1612)}});

for (const k in C) {{
  C[k].root.traverse((o) => {{ if (o.isMesh && o.name === 'body' && o.material) o.material.color.lerp(new THREE.Color(k === 'doppel' ? 0x62504c : 0xb88664), 0.28); }});
  S.add(C[k].root); C[k].root.visible = false;
  const glowG = new THREE.Group(), emM = new THREE.MeshBasicMaterial({{color: new THREE.Color(6.0, 1.1, 0.25), transparent: true, opacity: 0.9}});
  const eL = new THREE.Mesh(new THREE.SphereGeometry(0.011, 8, 8), emM), eR = new THREE.Mesh(new THREE.SphereGeometry(0.011, 8, 8), emM);
  const hy = C[k].H.head.y, ey = C[k].H['eye.L'] ? C[k].H['eye.L'].y - hy : 0.045, ex = C[k].H['eye.L'] ? C[k].H['eye.L'].x : 0.032, ez = C[k].H['eye.L'] ? C[k].H['eye.L'].z - C[k].H.head.z : 0.088;
  eL.position.set(ex, ey, ez + 0.011); eR.position.set(-ex, ey, ez + 0.011);
  glowG.add(eL, eR); glowG.visible = false; C[k].attach('head', glowG, 0, 0, 0); C[k].eyeGlow = glowG;
}}
for (const k of ['e1', 'e2']) {{
  const th = makeTorch(); th.visible = false; C[k].attach('wrist.R', th, 0.01, 0.05, 0.02); th.rotation.set(-0.35, 0, 0); C[k].torch = th;
}}

const rt = new THREE.WebGLRenderTarget(W, H, {{type: THREE.HalfFloatType, samples: 4}});
const comp = new EffectComposer(r, rt); comp.setPixelRatio(1); comp.setSize(W, H); comp.addPass(new RenderPass(S, cam));
const ao = new GTAOPass(S, cam, W, H); ao.updateGtaoMaterial({{radius: 0.24, distanceExponent: 1.2, thickness: 0.65, scale: 1.15, samples: 10}});
ao.updatePdMaterial({{lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 5, radiusExponent: 1.5, rings: 2, samples: 10}}); ao.blendIntensity = 0.9;
if (Q.get('ao') !== '0') comp.addPass(ao);
const depth = new THREE.WebGLRenderTarget(W / 2, H / 2, {{type: THREE.HalfFloatType}}); depth.depthTexture = new THREE.DepthTexture(W / 2, H / 2, THREE.FloatType);
const fin = new ShaderPass({{
  uniforms: {{tDiffuse: {{value: null}}, tD: {{value: null}}, near: {{value: 0.05}}, far: {{value: 90}}, foc: {{value: 2}}, ap: {{value: 1}}, res: {{value: new THREE.Vector2(W, H)}}, t: {{value: 0}}, exp: {{value: 1}}, fade: {{value: 1}}, warm: {{value: 0}}}},
  vertexShader: 'varying vec2 u;void main(){{u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}}',
  fragmentShader: `varying vec2 u;uniform sampler2D tDiffuse,tD;uniform float near,far,foc,ap,t,exp,fade,warm;uniform vec2 res;
float z(vec2 p){{float d=texture2D(tD,p).x;return near*far/(far-d*(far-near));}}
float coc(float d){{return clamp(abs(d-foc)/d*ap*13.,0.,10.);}}
vec3 aces(vec3 x){{mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);vec3 v=a*x;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081);return clamp(b*v,0.,1.);}}
void main(){{float d0=z(u),c0=coc(d0);vec3 s=texture2D(tDiffuse,u).rgb;float w=1.;float k=res.x/1280.;
 for(int i=1;i<24;i++){{float f=float(i),a=f*2.39996,R=sqrt(f/24.);vec2 p=u+vec2(cos(a),sin(a))*R*9.*k/res;float d=z(p),c=coc(d);if(d>d0)c=min(c,c0*1.5);float m=smoothstep(R*9.-1.5,R*9.+1.5,max(c,d<d0-.05?c:c0)*step(R*9.-1.5,max(c,c0)));s+=min(texture2D(tDiffuse,p).rgb,vec3(6.))*m;w+=m;}}
 s/=w;s*=exp*1.25;vec3 wm=warm>=0.?mix(vec3(1.),vec3(1.12,.94,.78),warm):mix(vec3(1.),vec3(.80,.92,1.15),-warm);
 s*=wm;s=aces(s);s=pow(s,vec3(1./2.2));float l=dot(s,vec3(.3,.59,.11));s=mix(vec3(l),s,1.10);vec2 q=u-.5;s*=1.-dot(q,q)*.75;gl_FragColor=vec4(s*fade,1.);}}`
}});
comp.addPass(fin); fin.uniforms.tD.value = depth.depthTexture;

const sm = (a, b, t) => {{ t = M.clamp((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }};
const mix = M.lerp; const L3 = (a, b, k) => a.map((v, i) => mix(v, b[i], k));
const n1 = (t, s = 0) => Math.sin(t * 1.3 + s) * 0.5 + Math.sin(t * 2.17 + s * 2.1) * 0.3;
const blink = (t, s = 0) => Math.max(0, 1 - Math.abs(((t + s) % 3.4) - 0.1) / 0.085);
function on(k, x, z, ry) {{ const c = C[k]; c.root.visible = true; c.root.position.set(x, 0, z); c.root.rotation.y = ry; c.reset(); c.root.updateMatrixWorld(true); return c; }}
function stand(c, t, o = {{}}) {{
  const b = Math.sin(t * 1.9 + (o.s || 0)) * 0.006; c.hip(-0.012, 0, 0);
  c.rot('spine03', b * 1.5 + (o.lean || 0), o.tw || 0, 0); c.leg('L', [0.1, 0.075, 0.02]); c.leg('R', [-0.11, 0.075, -0.03]);
  const a = o.arms || {{}};
  if (a.L !== 0) c.arm('L', a.L || [0.245, 0.865, 0.035], a.Lp, a.Lh);
  if (a.R !== 0) c.arm('R', a.R || [-0.245, 0.865, 0.03], a.Rp, a.Rh);
  c.fist('L', o.fL ?? 0.42); c.fist('R', o.fR ?? 0.46);
}}
function sit(c, t, o = {{}}) {{
  c.hip(-0.49, 0); c.rot('spine03', o.lean || 0.08, o.tw || 0, 0);
  c.leg('L', [0.13, 0.075, 0.42], [0.15, 0.2, 1]); c.leg('R', [-0.14, 0.075, 0.36], [-0.15, 0.2, 1]);
  c.arm('L', [0.15, 0.615, 0.30]); c.arm('R', [-0.15, 0.615, 0.28]); c.fist('L', 0.35); c.fist('R', 0.35);
}}
function walk(c, ph, o = {{}}) {{
  const st = o.st || 0.30; c.hip(-0.03 + 0.016 * Math.cos(ph * 2), 0, 0.014 * Math.sin(ph));
  c.rot('spine03', 0.04 + (o.lean || 0), 0.09 * Math.cos(ph), 0);
  for (const [s, x, p] of [['L', 0.085, ph], ['R', -0.085, ph + PI]]) {{
    const u = ((p / (2 * PI)) % 1 + 1) % 1;
    let z = u < 0.6 ? mix(st, -st, u / 0.6) : mix(-st, st, ((u - 0.6) / 0.4));
    let y = 0.075 + (u >= 0.6 ? 0.09 * Math.sin(((u - 0.6) / 0.4) * PI) : 0);
    c.leg(s, [x, y, z], [x * 0.5, 0, 1], 0);
    if (!(o.keep || '').includes(s)) {{
      const a = s === 'L' ? 1 : -1, th = -0.28 * Math.cos(p);
      c.arm(s, [a * 0.22, 0.92 + 0.05 * Math.sin(th), 0.24 * Math.sin(th)]); c.fist(s, 0.5);
    }}
  }}
}}
const head = (c, t, x = 0, y = 0, z = 0) => {{ c.rot('neck02', x * 0.4, y * 0.4, z * 0.5); c.rot('head', x * 0.6 + n1(t * 0.8) * 0.012, y * 0.6 + n1(t * 0.7, 2) * 0.014, z * 0.5); }};
const face = (c, e, k, b) => {{ const o = {{}}; for (const i in e) o[i] = e[i] * k; o['eye-left-closure'] = o['eye-right-closure'] = b; c.face(o); }};
const view = (p, tg, fov, foc, ap = 0.3, ex = 1.25, wm = 0) => {{
  cam.position.set(...p); cam.fov = fov; cam.up.set(0, 1, 0); cam.lookAt(...tg); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const f = foc ? V(...foc).sub(cam.position).dot(cam.getWorldDirection(V(0, 0, 0))) : V(...tg).distanceTo(cam.position);
  fin.uniforms.foc.value = Math.max(0.2, f); fin.uniforms.ap.value = ap; fin.uniforms.exp.value = ex; fin.uniforms.warm.value = wm;
}};
const drift = (p, t, k = 0.008) => [p[0] + n1(t * 0.5, 1) * k, p[1] + n1(t * 0.6, 4) * k, p[2]];
const set = (n) => {{ for (const k in SETS) SETS[k].visible = k === n; S.environmentIntensity = SETS[n].env; return SETS[n].L; }};

const worry = {{'eyebrows-left-inner-up': 1, 'eyebrows-right-inner-up': 1, 'mouth-compression': 0.45, 'eye-left-opened-up': 0.45, 'eye-right-opened-up': 0.45}};
const shock = {{'eyebrows-left-up': 1, 'eyebrows-right-up': 1, 'mouth-open': 0.42, 'eye-left-opened-up': 1, 'eye-right-opened-up': 1}};
const smile = {{'eyebrows-left-inner-up': 0.35, 'eyebrows-right-inner-up': 0.35, 'mouth-corner-puller': 0.55}};

const SCENES = {cfg_json};
const CUT = {cut_json};

function renderBeat(idx, t) {{
  const sc = SCENES[idx] || SCENES[0];
  const u = t - CUT[idx];
  const dur = Math.max(1.0, CUT[idx + 1] - CUT[idx]);
  const k = sm(0, dur * 0.9, u);
  const env = SETS[sc.env] ? sc.env : 'temple';
  const L = set(env);
  if (L.fl) L.fl.scale.set(0.95, 0.9 + 0.2 * Math.sin(t * 14), 0.95);
  if (L.diya) L.diya.flame.scale.set(0.95, 0.9 + 0.2 * Math.sin(t * 15), 0.95);

  const act = sc.action || 'walk_scene';
  if (act === 'threshold' || act === 'confront') {{
    set('temple');
    const b = on('boy', -0.58, -1.05, 2.72); stand(b, t, {{lean: -0.05}}); head(b, t, -0.06, -0.15, 0); face(b, IS_DARK ? shock : worry, 0.9, blink(t));
    const d = on(IS_DARK ? 'doppel' : 'e1', 0.04, -4.15, 0); stand(d, t, {{lean: 0.05}}); d.hip(0.36, 0);
    head(d, t, 0.04, 0, 0.14 * k); face(d, smile, 0.8, 0); if (IS_DARK) d.eyeGlow.visible = true;
    view(drift(L3([-0.38, 1.48, 0.85], [-0.14, 1.54, -1.15], k), t), L3([-0.08, 1.45, -3.5], [0.02, 1.56, -4.1], k), mix(42, 34, k), [0.02, 1.55, -4.1], 0.25, 1.3, 0.1);
  }} else if (act === 'campfire') {{
    const Lf = set('fire');
    const cast = ['boy', 'amma', 'e1', 'e2', 'e1', 'e2', 'e1'];
    for (let i = 0; i < 4; i++) {{
      const st = Lf.seats[i], c = on(cast[i], st.x, st.z, st.ry); sit(c, t); face(c, i === 0 ? worry : smile, 0.7, blink(t, i));
    }}
    const ang = mix(-0.4, 0.35, k), rad = mix(4.6, 3.6, k);
    view(drift([Math.sin(ang) * rad, mix(2.0, 1.45, k), Math.cos(ang) * rad], t), [0, 0.8, -0.4], mix(42, 36, k), [0, 0.9, -1.7], 0.35, 1.3, 0.22);
  }} else if (act === 'table_point') {{
    set('hut');
    const am = on('amma', 0.22, -1.16, 0.18); stand(am, t, {{lean: 0.34}});
    am.root.updateMatrixWorld(true);
    const loc = am.root.worldToLocal(V(0.38, 0.79, -0.74));
    am.arm('R', L3([0.08, 0.94, 0.30], loc.toArray(), sm(0.5, 2.5, u)), [-0.5, 0.4, -0.2], {{F: [0.05, -0.55, 0.82], P: [0, -1, 0]}});
    am.fist('R', 0.65, {{point: 1}});
    view(drift(L3([0.06, 1.24, -0.05], [0.16, 1.15, -0.22], k), t, 0.004), [0.35, 0.78, -0.73], mix(40, 34, k), [0.36, 0.78, -0.74], 0.30, 1.35, 0.25);
  }} else if (act === 'march') {{
    set('street');
    for (const [nm, x0, z0, ph0] of [['e1', 0, -2.8, 0], ['e2', -0.95, -3.5, 1.2]]) {{
      const c = on(nm, x0, z0 + u * 0.45, 0); walk(c, ph0 + u * 2.5, {{st: 0.26, keep: 'R'}});
      if (c.torch) {{ c.torch.visible = true; c.arm('R', [-0.28, 1.18, 0.38]); c.fist('R', 0.85); }}
      face(c, worry, 0.8, 0); if (IS_DARK) c.eyeGlow.visible = true;
    }}
    view(drift(L3([0.1, 1.22, 2.1], [-0.15, 1.3, 1.3], k), t), [0, 1.32, -2.0 + u * 0.3], mix(44, 36, k), [0, 1.45, -2.4 + u * 0.45], 0.25, 1.25, 0.2);
  }} else if (act === 'whisper' || act === 'handoff') {{
    set('hut');
    const b = on('boy', 0.28, 0.4, -2.2); stand(b, t, {{lean: 0.05}}); head(b, t, 0.02, -0.35, 0); face(b, worry, 0.9, blink(t));
    const am = on('amma', -0.32, 0.1, 0.75); stand(am, t, {{lean: 0.12}}); head(am, t, -0.05, 0.15, 0); face(am, worry, 0.9, blink(t, 0.8));
    view(drift(L3([0.85, 1.48, 1.85], [0.22, 1.46, 1.35], k), t), [-0.05, 1.38, 0.2], mix(38, 34, k), [-0.2, 1.44, 0.15], 0.35, 1.3, 0.2);
  }} else {{
    const curEnv = (env === 'fire' || env === 'hut') ? 'temple' : env;
    set(curEnv);
    const b = on('boy', mix(-1.2, 0.2, k), mix(2.8, 0.6, k), 0.15);
    walk(b, u * 4.5, {{st: 0.28}}); head(b, t, -0.04, 0.25 * Math.sin(u), 0); face(b, IS_DARK ? worry : smile, 0.85, blink(t));
    view(drift(L3([1.2, 1.45, 4.4], [0.45, 1.52, 2.2], k), t), [mix(-0.8, 0.1, k), 1.35, mix(1.8, 0.2, k)], mix(44, 36, k), [mix(-1.0, 0.2, k), 1.42, mix(2.5, 0.6, k)], 0.28, 1.32, IS_DARK ? -0.15 : 0.15);
  }}
}}

window.CUT = CUT;
window.DUR = CUT[CUT.length - 1];
window.frame = (t) => {{
  for (const k in C) {{ C[k].root.visible = false; C[k].eyeGlow.visible = false; if (C[k].torch) C[k].torch.visible = false; }}
  let i = 0; while (i < CUT.length - 2 && t >= CUT[i + 1] - 1e-6) i++;
  renderBeat(i, t);
  fin.uniforms.t.value = t; fin.uniforms.fade.value = 1 - sm(window.DUR - 0.85, window.DUR - 0.05, t);
  r.setRenderTarget(depth); r.shadowMap.autoUpdate = true; r.render(S, cam);
  r.shadowMap.autoUpdate = false; r.setRenderTarget(null); comp.render(); r.shadowMap.autoUpdate = true;
  return i;
}};
frame(0); window.ready = 1;
"""
    scene_js_path.write_text(code, encoding="utf-8")


def build_cartoon_blender_3d_video(req, job_id: str, job_dir: str, output_file: str, cancel_check_fn=None):
    print(f"🎬 [CARTOON BLENDER NEW 3D] Starting Three.js + MakeHuman Pipeline for Job {job_id}...")
    studio_dir = Path(job_dir).resolve() / "cb3d"

    # 1. Initialize project cleanly (instant cache symlink)
    subprocess.run([sys.executable, str(SCRIPTS_DIR / "init_project.py"), str(studio_dir)], check=True)
    # Reuse baked MakeHuman binaries cleanly from cb3d_assets (cloud+local) or local horror_3d_studio
    cache_assets = (CB3D_ASSETS / "models") if (CB3D_ASSETS / "models").exists() else (CACHE_STUDIO / "web/assets")
    target_assets = studio_dir / "web/assets"
    if cache_assets.exists():
        for f in cache_assets.iterdir():
            dst = target_assets / f.name
            if not dst.exists():
                os.symlink(f, dst)

    # 2. Plan story scenes & synthesize expressive voiceover
    topic = (getattr(req, "topic", None) or "").strip()
    full_script = (getattr(req, "full_script", None) or "").strip()
    mood, lang, tts_voice, badge = _detect_mood_and_lang(topic, full_script, getattr(req, "voice_id", ""))
    plan = _plan_story_scenes(req, mood, lang, tts_voice)
    scenes_cfg = plan["scenes"]

    plan_path = studio_dir / "voice/story_plan.json"
    plan_path.write_text(json.dumps({"voice": tts_voice, "lang": lang, "scenes": scenes_cfg}, indent=2, ensure_ascii=False), encoding="utf-8")

    subprocess.run(
        [sys.executable, str(studio_dir / "tts_director.py"), "--plan", str(plan_path), "--voice", tts_voice, "--lang", lang],
        cwd=str(studio_dir),
        check=True,
    )
    tl = json.loads((studio_dir / "voice/story_timeline.json").read_text(encoding="utf-8"))
    cut_arr = [s["start"] for s in tl] + [tl[-1]["end"]]

    if cancel_check_fn and cancel_check_fn():
        return

    # 3. Write scene.js dynamically synced to CUT timestamps
    _write_universal_scene_js(studio_dir / "web/scene.js", scenes_cfg, cut_arr, mood)

    # 4. Mix audio & render Chrome transparent subtitle/title overlays
    aspect = "9:16" if (getattr(req, "video_type", "") == "short" or str(getattr(req, "aspect_ratio", "16:9")) == "9:16") else "16:9"
    width = 1080 if aspect == "9:16" else 1280
    fps = 24
    theme = "horror" if mood in ("horror", "thriller") else "story"

    subprocess.run(
        [sys.executable, str(studio_dir / "mix_audio.py"), "--mood", mood, "--timeline", "voice/story_timeline.json", "--out", "voice/mix.wav"],
        cwd=str(studio_dir),
        check=True,
    )
    subprocess.run(
        [
            "node", str(studio_dir / "render_overlays.mjs"),
            "--title", plan.get("title", topic or "3D Story"),
            "--sub", plan.get("subtitle", ""),
            "--badge", badge,
            "--title-shot", "1" if len(scenes_cfg) > 1 else "0",
            "--aspect", aspect,
            "--theme", theme,
        ],
        cwd=str(studio_dir),
        check=True,
    )

    if cancel_check_fn and cancel_check_fn():
        return

    # 5. Render 3D shots: dual GPU workers at 1280x720@24 on macOS; memory-safe single SwiftShader worker at 640px@16 (upscaled to 720p) on Cloud CPU
    env = os.environ.copy()
    is_mac = platform.system() == "Darwin"
    if is_mac:
        env["GPU"] = "1"
        r_width, r_fps, ao_flag = width, fps, "1"
    else:
        r_width = 540 if aspect == "9:16" else 640
        r_fps = 16
        ao_flag = "0"

    shot_ids = list(range(len(scenes_cfg)))
    if is_mac and len(shot_ids) > 1:
        even_list = ",".join(str(i) for i in shot_ids if i % 2 == 0)
        odd_list = ",".join(str(i) for i in shot_ids if i % 2 == 1)
        procs = []
        if even_list:
            procs.append(subprocess.Popen(["node", "render.mjs", "8221", even_list, str(r_width), str(r_fps), aspect, ao_flag], cwd=str(studio_dir), env=env))
        if odd_list:
            procs.append(subprocess.Popen(["node", "render.mjs", "8222", odd_list, str(r_width), str(r_fps), aspect, ao_flag], cwd=str(studio_dir), env=env))
        for p in procs:
            if p.wait() != 0:
                raise RuntimeError(f"3D render worker failed with code {p.returncode}")
    else:
        all_list = ",".join(str(i) for i in shot_ids)
        subprocess.run(["node", "render.mjs", "8221", all_list, str(r_width), str(r_fps), aspect, ao_flag], cwd=str(studio_dir), env=env, check=True)

    if cancel_check_fn and cancel_check_fn():
        return

    # 6. Composite final MP4 cleanly to output_file (upscaled cleanly to 1280x720 or 1080x1920)
    out_abs = os.path.abspath(output_file)
    subprocess.run(
        [sys.executable, str(studio_dir / "compose_video.py"), out_abs, "--audio", "voice/mix.wav", "--aspect", aspect],
        cwd=str(studio_dir),
        check=True,
    )
    print(f"🎉 [CARTOON BLENDER NEW 3D] Video ready -> {out_abs}")


def _enrich_scenes_with_director_kb(scenes_cfg: list[dict], topic: str, aspect: str) -> list[dict]:
    """Enrich every scene with studied Professor Of How / Zack D / Blender Director KB rules."""
    try:
        from blender_director_kb import plan_full_script
        lines = [s.get("caption") or s.get("vo") or topic for s in scenes_cfg]
        kb_plan = plan_full_script(lines, topic=topic, aspect=aspect)
        for i, sc in enumerate(scenes_cfg):
            if i < len(kb_plan):
                kb = kb_plan[i]
                sc["camera_style"] = kb.get("camera_angle") or kb.get("camera_motion") or "dynamic_orbit"
                sc["lighting_grade"] = kb.get("lighting_grade") or kb.get("filter") or "cinematic"
                sc["kb_duration"] = kb.get("duration_s", 6.0)
    except Exception as e_kb:
        print(f"⚠️ [Director KB] Enrichment skipped: {e_kb}")
    return scenes_cfg


def _gemini_plan_song_scenes_batch(
    song_title: str,
    singer: str,
    batch_items: list[dict],
    dur: int,
    mood_hint: str,
    api_key: str,
) -> dict:
    """Ask Gemini to deeply understand a batch of timestamped lyric lines and write custom 3D scene blueprints + props."""
    numbered_lines = "\n".join(
        f"{item['idx']} [{item['start']:.1f}s->{item['end']:.1f}s]: {item['text']}"
        for item in batch_items
    )
    from director_verified_engine import SONG_EXAMPLES
    prompt = (
        f"You are a Master 3D Blender Music Video Director & Three.js Technical Artist.\n"
        f"{SONG_EXAMPLES}\n"
        f"Song='{song_title}', Singer='{singer}', MoodHint='{mood_hint}', TotalDuration={dur}s.\n"
        f"First UNDERSTAND the story, emotion, and rhythm of these timestamped lyric lines, then write a UNIQUE 3D scene + custom 3D prop/camera blueprint for EVERY line:\n"
        f"{numbered_lines}\n\n"
        "RULES:\n"
        "1. NEVER repeat the exact same env+action back-to-back. Match the exact meaning of each lyric line!\n"
        "2. For each scene, choose:\n"
        "   - env: flower_meadow|mountain_waterfall|royal_palace|moonlit_lake|rainy_street|rooftop_city|campfire_forest|ancient_temple|battlefield_fort|sunrise_meadow\n"
        "   - action: slow_dance|romantic_embrace|walk_together|sit_bench|solo_look_moon|kneel_pray|sword_salute|dramatic_confront|hero_stand|explain_present\n"
        "   - facial_expr: neutral|smile|sad|sing|shock|determined|blink_soft\n"
        "   - meaning: short 1-line meaning of this lyric line\n"
        "   - body_detail: short note on hands, legs & head movement for this line\n"
        "   - camera: orbit_slow|dolly_in_hero|low_angle_epic|over_shoulder|crane_reveal|silhouette_wide\n"
        "   - weather: petals|rain|embers|fireflies|stars|none\n"
        "   - lighting_color: '#hex' accent light matching line emotion\n"
        "   - camera_custom: optional {\"start\": [x,y,z], \"end\": [x,y,z], \"lookY\": 1.3} (within x:-5..5, y:0.6..4.5, z:1.8..6.5)\n"
        "   - scene_code: array of 1-3 custom 3D Three.js props to spawn for this exact lyric line! Each item:\n"
        "     {\"type\": \"one of sword_glow|war_banner|shield_emblem|torch_pillar|throne_gold|horse_silhouette|flower_arch|glowing_lantern|floating_lotus|heart_aura|star_cluster|crescent_moon|crystal_pillar|boat_wooden\", "
        "\"x\": float(-3.5..3.5), \"y\": float(0..3.5), \"z\": float(-4.5..1.5), \"scale\": float(0.6..1.8), \"color\": \"#hex\", \"anim\": \"one of float_spin|wave|pulse_beat|orbit_hero|rise_up|sway\"}\n\n"
        "Return ONLY valid JSON:\n"
        '{"mood": "romantic|epic|sad|horror|energetic", '
        '"character_pair": "couple|warriors|solo_hero|mentor_youth", '
        '"scenes": [{"id": <idx>, "caption": "<line>", "meaning": "...", "body_detail": "...", "facial_expr": "...", "env": "...", "action": "...", "camera": "...", "weather": "...", "sky_top": "#hex", "sky_horizon": "#hex", "lighting_color": "#hex", "camera_custom": {"start":[x,y,z],"end":[x,y,z],"lookY":1.3}, "scene_code": [...]}]}'
    )
    for model in ("gemini-3-flash-preview", "gemini-2.5-flash", "gemini-2.0-flash"):
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}",
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 8192},
                },
                timeout=55,
            )
            if r.status_code == 200:
                parsed = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                if parsed.get("scenes"):
                    return parsed
        except Exception as e_g:
            print(f"⚠️ [Song Gemini Planner] {model} fallback: {e_g}")
    return {}


def _gemini_plan_song_scenes(
    song_title: str,
    singer: str,
    raw_lyrics: list[str],
    dur: int,
    n_beats: int,
    mood_hint: str = "romantic",
    synced_items: list[dict] | None = None,
) -> dict:
    """Call Gemini API in clean batches with exact timestamps so Gemini understands every lyric and writes custom 3D scene code."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {}

    step = round(dur / max(1, n_beats), 2)
    items = []
    for i in range(n_beats):
        if synced_items and i < len(synced_items):
            st = float(synced_items[i].get("start", i * step))
            en = float(synced_items[i].get("end", (i + 1) * step))
            txt = str(synced_items[i].get("text") or "").strip()
        else:
            st = round(i * step, 2)
            en = round((i + 1) * step, 2)
            txt = raw_lyrics[i] if i < len(raw_lyrics) else f"{song_title} • Beat {i + 1}"
        items.append({"idx": i, "start": st, "end": en, "text": txt})

    all_scenes = []
    mood_out = mood_hint
    pair_out = None
    batch_size = 10
    for b_start in range(0, len(items), batch_size):
        batch = items[b_start:b_start + batch_size]
        res = _gemini_plan_song_scenes_batch(song_title, singer, batch, dur, mood_hint, api_key)
        if res.get("mood") and b_start == 0:
            mood_out = res["mood"]
        if res.get("character_pair") and b_start == 0:
            pair_out = res["character_pair"]
        b_scenes = res.get("scenes") or []
        for j, it in enumerate(batch):
            sc = b_scenes[j] if j < len(b_scenes) else {}
            all_scenes.append(sc)
    return {"mood": mood_out, "character_pair": pair_out, "scenes": all_scenes}


def _probe_audio_duration(audio_path: Path, fallback: float = 30.0, max_cap: float = 600.0) -> float:
    """Probe exact natural duration of an audio file using ffprobe."""
    try:
        pr = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(audio_path)],
            capture_output=True, text=True, timeout=10,
        )
        val = float(pr.stdout.strip() or 0)
        if val > 1.0:
            return round(min(max_cap, val), 2)
    except Exception:
        pass
    return float(fallback)


def prepare_cartoon_blender_3d_client_bundle(req, job_id: str, job_dir: str, cancel_check_fn=None, progress_cb=None) -> dict:
    """Zero-GPU Server Planner for 🎬 3D Cartoon Blender New (Story / Explainer):
    Accepts YouTube link voice, written script/topic, OR uploaded voiceover audio.
    Auto-decides full duration from script or audio, uses Gemini + Director KB, then renders on Browser GPU!"""
    def _prog(pct: int, msg: str):
        if progress_cb:
            try:
                progress_cb(pct, msg)
            except Exception:
                pass

    print(f"⚡ [CLIENT GPU BUNDLE] Planning 3D Cartoon Blender scenes + audio on server for Job {job_id}...")
    _prog(12, "Initializing 3D Story Workspace...")
    studio_dir = Path(job_dir).resolve() / "cb3d"
    subprocess.run([sys.executable, str(SCRIPTS_DIR / "init_project.py"), str(studio_dir)], check=True)

    topic = (getattr(req, "topic", None) or "").strip()
    full_script = (getattr(req, "full_script", None) or "").strip()
    yt_voice_url = (getattr(req, "song_url", None) or "").strip()
    uploaded_audio = (getattr(req, "uploaded_audio_path", None) or "").strip()
    raw_scenes = getattr(req, "scenes", None) or []

    has_upload = bool(uploaded_audio and os.path.exists(uploaded_audio))
    has_yt = bool(yt_voice_url and yt_voice_url.startswith("http"))
    has_script = bool(full_script or topic or raw_scenes)
    if not (has_upload or has_yt or has_script):
        raise ValueError("Please provide a YouTube video link, write a script/topic, or upload a voiceover audio file.")

    mood, lang, tts_voice, badge = _detect_mood_and_lang(topic, full_script, getattr(req, "voice_id", ""))
    aspect = "9:16" if (getattr(req, "video_type", "") == "short" or str(getattr(req, "aspect_ratio", "16:9")) == "9:16") else "16:9"
    width = 1080 if aspect == "9:16" else 1280
    height = 1920 if aspect == "9:16" else 720
    out_wav = Path(job_dir).resolve() / "client_mix.wav"

    # Path 1 / 2: External Voice Audio (Uploaded Voiceover OR YouTube Link Audio) — keep full natural duration!
    external_audio_ready = False
    if has_upload:
        _prog(28, "Processing uploaded voiceover audio...")
        subprocess.run(
            ["ffmpeg", "-y", "-i", uploaded_audio, "-ar", "44100", "-ac", "2", str(out_wav)],
            timeout=60,
            check=True,
        )
        external_audio_ready = out_wav.exists()
    elif has_yt:
        _prog(25, "Extracting spoken voice track from YouTube video (no song matching)...")
        try:
            # 1. Fetch exact video title via YouTube oEmbed so topic/story always matches the video
            if not topic:
                try:
                    oe = requests.get(f"https://www.youtube.com/oembed?url={requests.utils.quote(yt_voice_url, safe='')}&format=json", timeout=8)
                    if oe.status_code == 200:
                        yt_title = (oe.json().get("title") or "").strip()
                        if yt_title:
                            topic = yt_title
                            try:
                                req.topic = yt_title
                            except Exception:
                                pass
                except Exception:
                    pass

            # 2. Extract ACTUAL spoken YouTube audio directly via yt-dlp (NEVER JioSaavn song search!)
            yt_raw_out = str(Path(job_dir).resolve() / "yt_voice.%(ext)s")
            yt_cmd = [
                sys.executable, "-m", "yt_dlp",
                "--no-playlist", "-x", "--audio-format", "mp3",
                "-o", yt_raw_out,
            ]
            cookies_p = BASE_DIR / "cookies.txt"
            if cookies_p.exists():
                yt_cmd.extend(["--cookies", str(cookies_p)])
            yt_cmd.append(yt_voice_url)
            subprocess.run(yt_cmd, timeout=90, check=False)
            yt_mp3 = Path(job_dir).resolve() / "yt_voice.mp3"
            if yt_mp3.exists() and yt_mp3.stat().st_size > 5000:
                subprocess.run(
                    ["ffmpeg", "-y", "-i", str(yt_mp3), "-ar", "44100", "-ac", "2", str(out_wav)],
                    timeout=60,
                    check=True,
                )
                external_audio_ready = out_wav.exists()
            else:
                print(f"⚠️ [CB3D YT Voice] YouTube blocked cloud IP; falling back to AI voiceover on '{topic or yt_voice_url}' (no song).")
        except Exception as e_ytv:
            print(f"⚠️ [CB3D YT Voice] Fallback to AI voiceover: {e_ytv}")

    _prog(45, "Planning & AI-verifying 3D documentary scenes...")
    plan = _plan_story_scenes(req, mood, lang, tts_voice)
    scenes_cfg = _enrich_scenes_with_director_kb(plan["scenes"], topic or "3D Story", aspect)
    from director_verified_engine import verify_and_fix_scene_plan
    scenes_cfg = verify_and_fix_scene_plan(scenes_cfg, mode="documentary", context_hint=(full_script or topic or "3D Documentary"))

    if external_audio_ready:
        actual_dur = _probe_audio_duration(out_wav, fallback=45.0, max_cap=600.0)
        n_sc = max(1, len(scenes_cfg))
        step = round(actual_dur / n_sc, 2)
        tl, cut_arr = [], [0.0]
        for i, sc in enumerate(scenes_cfg):
            st_t = round(i * step, 2)
            en_t = round((i + 1) * step, 2) if i < n_sc - 1 else round(actual_dur, 2)
            tl.append({"id": i, "start": st_t, "end": en_t, "caption": sc.get("caption", "")})
            cut_arr.append(en_t)
        _prog(90, "Syncing 3D scene timeline to voiceover...")
    else:
        _prog(60, "Synthesizing expressive AI voiceover for full script...")
        plan_path = studio_dir / "voice/story_plan.json"
        plan_path.write_text(
            json.dumps({"voice": tts_voice, "lang": lang, "scenes": scenes_cfg}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        subprocess.run(
            [sys.executable, str(studio_dir / "tts_director.py"), "--plan", str(plan_path), "--voice", tts_voice, "--lang", lang],
            cwd=str(studio_dir),
            check=True,
        )
        tl = json.loads((studio_dir / "voice/story_timeline.json").read_text(encoding="utf-8"))
        cut_arr = [s["start"] for s in tl] + [tl[-1]["end"]]
        if cancel_check_fn and cancel_check_fn():
            return {}
        _prog(85, "Mixing cinematic background score & SFX...")
        subprocess.run(
            [sys.executable, str(studio_dir / "mix_audio.py"), "--mood", mood, "--timeline", "voice/story_timeline.json", "--out", "voice/mix.wav"],
            cwd=str(studio_dir),
            check=True,
        )
        shutil.copy2(studio_dir / "voice/mix.wav", out_wav)

    _prog(96, "Handing over 3D scenes to your Device GPU...")
    return {
        "engine": "cartoon_blender_3d",
        "job_id": job_id,
        "title": plan.get("title", topic or "3D Story"),
        "subtitle": plan.get("subtitle", ""),
        "badge": badge,
        "mood": mood,
        "lang": lang,
        "aspect_ratio": aspect,
        "width": width,
        "height": height,
        "fps": 24,
        "scenes": scenes_cfg,
        "timeline": tl,
        "cut_arr": cut_arr,
        "audio_url": f"/client-render-media/{job_id}/client_mix.wav",
        "assets_base_url": "/cb3d-assets",
    }


def prepare_blender_song_client_bundle(req, job_id: str, job_dir: str, cancel_check_fn=None, progress_cb=None) -> dict:
    """Zero-GPU Server Planner for 🎬 Blender Song Video:
    Requires YouTube Song Link, Singer/Song Name (auto-random hit by singer if no song title), OR Uploaded Song Audio.
    Auto-decides full duration from song audio, calls Gemini + Director KB, then renders on User Browser GPU!"""
    import random as _rnd
    def _prog(pct: int, msg: str):
        if progress_cb:
            try:
                progress_cb(pct, msg)
            except Exception:
                pass

    print(f"🎶 [CLIENT GPU BUNDLE] Preparing Blender Song audio + Gemini 3D beat timeline for Job {job_id}...")
    _prog(15, "Fetching song audio...")
    jdir = Path(job_dir).resolve()
    jdir.mkdir(parents=True, exist_ok=True)
    out_mp3 = jdir / "client_song.mp3"

    singer = (getattr(req, "singer_name", None) or "").strip()
    song_title = (getattr(req, "song_title", None) or "").strip()
    song_url = (getattr(req, "song_url", None) or "").strip()
    uploaded_audio = (getattr(req, "uploaded_audio_path", None) or "").strip()

    has_upload = bool(uploaded_audio and os.path.exists(uploaded_audio))
    has_yt = bool(song_url and song_url.startswith("http"))
    has_singer = bool(singer or song_title)
    if not (has_upload or has_yt or has_singer):
        raise ValueError("Please provide a YouTube song link, enter Singer/Song name, or upload a song audio file.")

    # 1. Acquire FULL song audio via battle-tested multi-CDN + SoundCloud + YouTube engine
    _prog(30, "Fetching song audio (YouTube / Cloud CDN / Upload)...")
    from song_video_engine import download_youtube_song_audio
    src_type = "upload" if has_upload else ("url" if has_yt else "singer")
    dl_info = download_youtube_song_audio(
        source_type=src_type,
        song_url=song_url if has_yt else None,
        singer_name=singer or None,
        song_title=song_title or None,
        uploaded_audio_path=uploaded_audio if has_upload else None,
        target_dir=str(jdir),
        song_mood=(getattr(req, "song_mood", None) or "romantic"),
    )
    dl_path = (dl_info or {}).get("audio_path")
    if not dl_path or not os.path.exists(dl_path) or os.path.getsize(dl_path) < 5000:
        raise RuntimeError("Could not download or decode song audio from the provided source. Please try uploading the MP3 or checking the link/singer name.")

    if os.path.abspath(dl_path) != os.path.abspath(out_mp3):
        shutil.copy2(dl_path, out_mp3)

    if not song_title:
        song_title = (dl_info or {}).get("title") or singer or "3D Blender Song"
    if not singer:
        singer = (dl_info or {}).get("artist") or ""
    extra_lyrics = (dl_info or {}).get("jio_lyrics") or []

    # Auto-detect full natural song duration & smart mood hint from song/artist!
    dur = _probe_audio_duration(out_mp3, fallback=60.0, max_cap=420.0)
    title_blob = f"{song_title} {singer}".lower()
    mood_hint = (
        "epic" if any(k in title_blob for k in ("shoorveer", "maharana", "pratap", "shivaji", "rajput", "yoddha", "rapperiya", "war", "fight", "khalifa"))
        else (getattr(req, "song_mood", None) or "romantic")
    )
    _prog(55, f"Syncing exact vocal lyrics & timestamps ({int(dur)}s)...")

    raw_lines_in = [ln.strip() for ln in str(getattr(req, "song_lyrics", "") or "").splitlines() if ln.strip()]
    synced_items = []
    if not raw_lines_in:
        try:
            from song_video_engine import fetch_song_synced_lyrics
            synced_items, _intro_s = fetch_song_synced_lyrics(
                song_title=song_title or "",
                singer_name=singer or "",
                target_duration=int(dur),
                fallback_lyrics=extra_lyrics or None,
                song_id=(dl_info or {}).get("song_id"),
                audio_path=str(out_mp3),
                song_mood=mood_hint,
            )
            if synced_items:
                raw_lines_in = [str(x.get("text") or "").strip() for x in synced_items if str(x.get("text") or "").strip()]
        except Exception as e_fl:
            print(f"⚠️ [Blender Song Lyrics] Synced lyrics fallback: {e_fl}")

    if not raw_lines_in and extra_lyrics:
        raw_lines_in = [str(ln).strip() for ln in extra_lyrics if str(ln).strip()]

    raw_lyrics = []
    for ln in raw_lines_in:
        parts = [p.strip() for p in re.split(r"(?<=[,।|])\s+|\s+(?=(?:और|लेकिन|पर|तुझे|जहाँ|aur|lekin|tujhe|jahan)\b)", ln, flags=re.I) if p.strip()]
        raw_lyrics.extend(parts if len(parts) > 1 else [ln])

    # Deduplicate consecutive identical lyric lines so repeats stay in ONE continuous scene (zero cut!)
    if synced_items:
        from director_verified_engine import deduplicate_lyric_beats
        synced_items = deduplicate_lyric_beats(synced_items)
        raw_lines_in = [x["text"] for x in synced_items]

    display_title = song_title or singer or "3D Blender Song"
    # Use exact synced vocal timestamps when available; otherwise space every ~5s
    use_synced_ts = bool(synced_items and len(synced_items) >= 4 and len(synced_items) == len(raw_lines_in))
    n_beats = len(synced_items) if use_synced_ts else max(10, min(52, len(raw_lyrics) if len(raw_lyrics) >= 10 else round(dur / 5.0)))
    _prog(68, f"Understanding lyrics & generating Gemini 3D scene code ({n_beats} scenes)...")
    gem = _gemini_plan_song_scenes(
        display_title,
        singer,
        (raw_lines_in if use_synced_ts else raw_lyrics),
        int(dur),
        n_beats,
        mood_hint=mood_hint,
        synced_items=(synced_items if use_synced_ts else None),
    )
    gem_scenes = gem.get("scenes") or []
    song_mood = gem.get("mood") or mood_hint
    char_pair = gem.get("character_pair") or ("couple" if song_mood == "romantic" else "warriors")

    step = round(dur / max(1, n_beats), 2)
    envs_default = (
        ["flower_meadow", "mountain_waterfall", "royal_palace", "moonlit_lake", "rainy_street", "sunrise_meadow", "rooftop_city", "campfire_forest"]
        if song_mood in ("romantic", "sad")
        else ["battlefield_fort", "ancient_temple", "mountain_waterfall", "campfire_forest", "royal_palace", "rooftop_city"]
    )
    actions_default = (
        ["slow_dance", "walk_together", "romantic_embrace", "solo_look_moon", "sit_bench"]
        if song_mood in ("romantic", "sad")
        else ["hero_stand", "sword_salute", "dramatic_confront", "kneel_pray", "walk_together"]
    )
    cams_default = ["orbit_slow", "dolly_in_hero", "silhouette_wide", "over_shoulder", "crane_reveal", "low_angle_epic"]
    scenes_cfg, tl, cut_arr = [], [], [0.0]
    prev_env, prev_act, prev_cam = None, None, None

    # If song has an instrumental intro before first vocal line, start with a clean no-lyric intro beat
    if use_synced_ts and float(synced_items[0].get("start", 0.0)) > 1.2:
        intro_end = round(float(synced_items[0]["start"]), 2)
        intro_env = envs_default[0]
        prev_env = intro_env
        scenes_cfg.append({
            "id": 0, "key": "intro", "caption": "", "vo": "",
            "env": intro_env, "action": actions_default[0], "camera": "crane_reveal",
            "weather": "embers" if song_mood == "epic" else "petals",
            "sky_top": "#1a0505" if song_mood == "epic" else "#13072e",
            "sky_horizon": "#c2410c" if song_mood == "epic" else "#9d174d",
            "props": ["moon", "trees"], "character_pair": char_pair,
        })
        tl.append({"id": 0, "start": 0.0, "end": intro_end, "caption": ""})
        cut_arr.append(intro_end)

    for i in range(n_beats):
        if use_synced_ts:
            st_t = round(float(synced_items[i].get("start", i * step)), 2)
            en_t = round(float(synced_items[i].get("end", (i + 1) * step)), 2)
            if en_t <= st_t:
                en_t = round(st_t + 3.5, 2)
            if i == n_beats - 1:
                en_t = max(en_t, float(dur))
            line = str(synced_items[i].get("text") or "").strip()
        else:
            st_t = round(i * step, 2)
            en_t = round((i + 1) * step, 2) if i < n_beats - 1 else float(dur)
            gs = gem_scenes[i] if i < len(gem_scenes) else {}
            line = gs.get("caption") or (raw_lyrics[i % len(raw_lyrics)] if raw_lyrics else f"{display_title} • Part {i + 1}")

        gs = gem_scenes[i] if i < len(gem_scenes) else {}
        chosen_env = gs.get("env") or envs_default[i % len(envs_default)]
        if chosen_env == prev_env:
            chosen_env = envs_default[(i + 1) % len(envs_default)]
        prev_env = chosen_env
        chosen_act = gs.get("action") or actions_default[i % len(actions_default)]
        if chosen_act == "sit_bench" and chosen_env != "rainy_street":
            chosen_act = "walk_together" if i % 2 == 0 else ("sword_salute" if song_mood == "epic" else "slow_dance")
        if chosen_act == prev_act:
            chosen_act = actions_default[(i + 1) % len(actions_default)]
        prev_act = chosen_act
        chosen_cam = gs.get("camera") or gs.get("camera_style") or cams_default[i % len(cams_default)]
        if chosen_cam == prev_cam:
            chosen_cam = cams_default[(i + 1) % len(cams_default)]
        prev_cam = chosen_cam
        sc_id = len(scenes_cfg)
        sc_code = gs.get("scene_code") or []
        if not sc_code:
            ll = line.lower()
            if any(w in ll for w in ("khadag", "talwar", "sword", "bhaala", "yoddha", "warrior", "shoorveer", "rana", "pratap", "shivaji")):
                sc_code = [
                    {"type": "sword_glow", "x": -1.3, "y": 1.3, "z": 0.4, "scale": 1.1, "color": "#f59e0b", "anim": "float_spin"},
                    {"type": "war_banner", "x": 1.8, "y": 0.0, "z": -1.2, "scale": 1.1, "color": "#ea580c", "anim": "wave"},
                ]
            elif any(w in ll for w in ("ghoda", "horse", "chetak", "ran", "battle", "sena", "fauj")):
                sc_code = [
                    {"type": "horse_silhouette", "x": -1.8, "y": 0.0, "z": -1.4, "scale": 1.2, "color": "#1c1917", "anim": "pulse_beat"},
                    {"type": "torch_pillar", "x": 1.9, "y": 0.0, "z": -1.2, "scale": 1.0, "color": "#fb923c", "anim": "pulse_beat"},
                ]
            elif any(w in ll for w in ("chaand", "moon", "raat", "night", "sitare", "taare", "star")):
                sc_code = [
                    {"type": "crescent_moon", "x": 0.0, "y": 2.8, "z": -3.2, "scale": 1.4, "color": "#fde68a", "anim": "float_spin"},
                    {"type": "glowing_lantern", "x": -1.4, "y": 1.6, "z": -0.8, "scale": 0.9, "color": "#f472b6", "anim": "rise_up"},
                ]
            elif any(w in ll for w in ("phool", "flower", "bagh", "ishq", "pyaar", "love", "dil", "jaanu", "sanam")):
                sc_code = [
                    {"type": "flower_arch", "x": 0.0, "y": 0.0, "z": -1.8, "scale": 1.2, "color": "#f472b6", "anim": "sway"},
                    {"type": "heart_aura", "x": 0.0, "y": 0.5, "z": 0.2, "scale": 1.1, "color": "#fb7185", "anim": "pulse_beat"},
                ]
            elif any(w in ll for w in ("mahal", "palace", "raja", "singhasan", "crown", "taj")):
                sc_code = [
                    {"type": "throne_gold", "x": 0.0, "y": 0.0, "z": -1.8, "scale": 1.1, "color": "#f59e0b", "anim": "pulse_beat"},
                    {"type": "torch_pillar", "x": -2.0, "y": 0.0, "z": -1.2, "scale": 1.0, "color": "#fbbf24", "anim": "sway"},
                ]
            elif song_mood == "epic":
                sc_code = [
                    {"type": "shield_emblem", "x": -1.6, "y": 1.4, "z": -0.8, "scale": 1.0, "color": "#f59e0b", "anim": "float_spin"},
                    {"type": "torch_pillar", "x": 1.8, "y": 0.0, "z": -1.4, "scale": 1.0, "color": "#f97316", "anim": "pulse_beat"},
                ]
            else:
                sc_code = [
                    {"type": "glowing_lantern", "x": -1.5, "y": 1.5, "z": -0.6, "scale": 1.0, "color": "#fbbf24", "anim": "rise_up"},
                    {"type": "floating_lotus", "x": 1.4, "y": 0.4, "z": -0.5, "scale": 1.0, "color": "#f472b6", "anim": "float_spin"},
                ]

        default_expr = "smile" if song_mood == "romantic" else ("sad" if song_mood == "sad" else ("determined" if song_mood == "epic" else "sing"))
        scenes_cfg.append({
            "id": sc_id,
            "key": f"beat_{sc_id}",
            "time_range": f"{st_t:.1f}s - {en_t:.1f}s",
            "caption": line,
            "vo": line,
            "meaning": gs.get("meaning") or line,
            "body_detail": gs.get("body_detail") or f"{chosen_act} (arms, legs & head synchronized)",
            "facial_expr": gs.get("facial_expr") or default_expr,
            "env": chosen_env,
            "action": chosen_act,
            "camera": chosen_cam,
            "weather": gs.get("weather") or ("petals" if song_mood == "romantic" else ("rain" if song_mood == "sad" else "embers")),
            "sky_top": gs.get("sky_top") or ("#1a0505" if song_mood == "epic" else "#13072e"),
            "sky_horizon": gs.get("sky_horizon") or ("#c2410c" if song_mood == "epic" else "#9d174d"),
            "props": gs.get("props") or ["moon", "trees", "lanterns"],
            "lighting_color": gs.get("lighting_color") or ("#f97316" if song_mood == "epic" else "#f43f5e"),
            "camera_custom": gs.get("camera_custom"),
            "scene_code": sc_code,
            "character_pair": char_pair,
        })
        tl.append({"id": sc_id, "start": st_t, "end": en_t, "caption": line})
        cut_arr.append(en_t)

    aspect = "9:16" if str(getattr(req, "aspect_ratio", "16:9")) == "9:16" else "16:9"
    scenes_cfg = _enrich_scenes_with_director_kb(scenes_cfg, display_title, aspect)
    from director_verified_engine import verify_and_fix_scene_plan
    scenes_cfg = verify_and_fix_scene_plan(scenes_cfg, mode="song", context_hint=display_title)
    stream_url = str((dl_info or {}).get("stream_url") or "")
    direct_audio_url = stream_url if ("saavncdn.com" in stream_url and stream_url.startswith("http")) else ""
    _prog(95, "Handing over 3D Song stage to your Device GPU...")
    return {
        "engine": "blender_song_video",
        "job_id": job_id,
        "title": display_title,
        "subtitle": singer or "Cloxel 3D Stage",
        "badge": "3D BLENDER SONG",
        "mood": song_mood,
        "lang": "Hindi" if re.search(r"[\u0900-\u097F]", " ".join(raw_lyrics)) else "English",
        "aspect_ratio": aspect,
        "width": 1080 if aspect == "9:16" else 1280,
        "height": 1920 if aspect == "9:16" else 720,
        "fps": 24,
        "scenes": scenes_cfg,
        "timeline": tl,
        "cut_arr": cut_arr,
        "audio_url": f"/client-render-media/{job_id}/client_song.mp3",
        "direct_audio_url": direct_audio_url,
        "assets_base_url": "/cb3d-assets",
    }
