#!/usr/bin/env python3
"""Pure-code 44-Scene HTML5 + CSS3D + WebGL2 + SVG Music Video Engine for "Aaj Bhi".

Features:
- 44 distinct, zero-duplicate visual scenes synced 1:1 to every lyric line & musical beat.
- True 3D depth sandwich: WebGL2 atmospheric sky (z=1) -> Distant Backdrop (z=2) ->
  Large 3D Background-Color-Matched Typography in varied macOS display/serif fonts (z=3) ->
  Foreground Story Characters & Props (z=4) -> Canvas2D Particles/Rain/Spectrum (z=5).
- Zero external photos or video clips; 100% deterministic code rendered across parallel
  Chrome + FFmpeg workers -> 1280x720 @ 24fps, 238.00s exact match to 0:13..4:11 audio.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import multiprocessing as mp
import shutil
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
WORK_DIR = Path(
    "/Users/mrakash/.gemini/antigravity/brain/5f8dd979-890e-459f-be50-1b375fed88e9/scratch/r0kl_song"
)
AUDIO_TRIMMED = WORK_DIR / "audio_trimmed.mp3"
AUDIO_ENV_JSON = WORK_DIR / "audio_env_24fps.json"
DEFAULT_OUTPUT = Path("/Users/mrakash/Desktop/CATELL/aaj_bhi_pure_animation_edit.mp4")

WIDTH = 1280
HEIGHT = 720
FPS = 24
DURATION = 238.00
TOTAL_FRAMES = int(round(DURATION * FPS))  # 5712 frames

# Typography presets matching macOS system fonts + background-harmonized gradients
FONT_STYLES = [
    {"id": "didot_moon",   "mainFont": "'Didot', 'Bodoni 72', Georgia, serif",        "subFont": "Georgia, serif",                    "mainStyle": "italic", "weight": "500", "grad": ["#ffffff", "#bae6fd", "#fda4af"], "glow": "rgba(125,211,252,0.45)"},
    {"id": "futura_dawn",  "mainFont": "'Futura', 'Avenir Next', sans-serif",         "subFont": "'Baskerville', Georgia, serif",     "mainStyle": "normal", "weight": "700", "grad": ["#fffbeb", "#fde68a", "#fb923c"], "glow": "rgba(251,191,36,0.45)"},
    {"id": "bask_mist",    "mainFont": "'Baskerville', 'Hoefler Text', serif",        "subFont": "'Snell Roundhand', cursive",        "mainStyle": "normal", "weight": "600", "grad": ["#f8fafc", "#cbd5e1", "#93c5fd"], "glow": "rgba(147,197,253,0.42)"},
    {"id": "optima_rose",  "mainFont": "'Optima', 'Palatino', serif",                 "subFont": "'Didot', Georgia, serif",           "mainStyle": "normal", "weight": "700", "grad": ["#fff1f2", "#fda4af", "#fbbf24"], "glow": "rgba(251,113,133,0.50)"},
    {"id": "bodoni_gold",  "mainFont": "'Bodoni 72', 'Didot', serif",                 "subFont": "'Avenir Next', sans-serif",         "mainStyle": "italic", "weight": "600", "grad": ["#fefce8", "#fcd34d", "#f472b6"], "glow": "rgba(245,158,11,0.45)"},
    {"id": "avenir_tears", "mainFont": "'Avenir Next', 'Gill Sans', sans-serif",      "subFont": "'Hoefler Text', Georgia, serif",    "mainStyle": "normal", "weight": "700", "grad": ["#ecfeff", "#a5f3fc", "#c4b5fd"], "glow": "rgba(165,243,252,0.45)"},
    {"id": "copper_storm", "mainFont": "'Copperplate', 'Optima', serif",              "subFont": "Georgia, serif",                    "mainStyle": "normal", "weight": "700", "grad": ["#ffffff", "#fecdd3", "#fb7185"], "glow": "rgba(244,63,94,0.55)"},
    {"id": "type_memory",  "mainFont": "'American Typewriter', 'Courier', monospace", "subFont": "'Baskerville', serif",              "mainStyle": "normal", "weight": "600", "grad": ["#f1f5f9", "#e2e8f0", "#fdba74"], "glow": "rgba(253,186,116,0.40)"},
]

# Color palettes [c1_bottom, c2_top, accent, storm_speed]
PALETTES = {
    "indigo_rain":   [[0.02,0.04,0.12], [0.08,0.15,0.34], [0.38,0.70,0.99], 0.25],
    "silver_frost":  [[0.03,0.07,0.15], [0.12,0.22,0.38], [0.64,0.86,0.99], 0.30],
    "amber_dawn":    [[0.08,0.05,0.10], [0.24,0.14,0.22], [0.99,0.72,0.32], 0.35],
    "violet_dusk":   [[0.04,0.02,0.13], [0.16,0.09,0.30], [0.82,0.48,0.96], 0.38],
    "lantern_warm":  [[0.04,0.03,0.11], [0.18,0.09,0.24], [0.99,0.55,0.22], 0.42],
    "emerald_night": [[0.01,0.07,0.10], [0.05,0.19,0.24], [0.32,0.88,0.78], 0.28],
    "gold_clock":    [[0.06,0.04,0.08], [0.20,0.13,0.18], [0.98,0.78,0.28], 0.50],
    "rose_star":     [[0.04,0.05,0.14], [0.14,0.16,0.30], [0.98,0.62,0.68], 0.30],
    "crimson_storm": [[0.10,0.02,0.05], [0.26,0.05,0.13], [0.99,0.28,0.44], 0.92],
    "deep_void":     [[0.01,0.02,0.07], [0.05,0.08,0.18], [0.50,0.75,0.98], 0.18],
}

# COHESIVE, VOCAL-SYNCED STORY SCENES aligned to aligned_20s_lyrics.json (0.1s precision)
# Intro (0..31.4s), Bridge (101..123.5s), and Outro (207.5..238s) kept smooth & unified without choppy cuts.
SCENES = [
    # --- INTRO (0.0 - 31.4s): One cohesive cinematic midnight rain bench scene ---
    {"id": 0,  "start": 0.0,   "end": 31.4,  "scene": "rain_bench",       "pal": "indigo_rain",   "font": 0, "main": "Aaj Bhi",                         "sub": "Vishal Mishra", "textStart": 3.0, "textEnd": 14.5},

    # --- VERSE 1 (31.4 - 62.0s): Exact voice-matched timestamps ---
    {"id": 1,  "start": 31.4,  "end": 34.2,  "scene": "mending_heart",    "pal": "silver_frost",  "font": 5, "main": "Na dard hai",                     "sub": ""},
    {"id": 2,  "start": 34.2,  "end": 37.2,  "scene": "misty_cliff",      "pal": "indigo_rain",   "font": 2, "main": "Na gham tere",                    "sub": ""},
    {"id": 3,  "start": 37.2,  "end": 41.2,  "scene": "parting_couple",   "pal": "violet_dusk",   "font": 0, "main": "Na ishq hai, na teri",            "sub": ""},
    {"id": 4,  "start": 41.2,  "end": 48.5,  "scene": "wilted_rose",      "pal": "violet_dusk",   "font": 3, "main": "Woh chaahatein",                  "sub": "", "textEnd": 46.2},
    {"id": 5,  "start": 48.5,  "end": 52.2,  "scene": "dawn_walker",      "pal": "amber_dawn",    "font": 1, "main": "Haan khush hoon main",            "sub": ""},
    {"id": 6,  "start": 52.2,  "end": 56.2,  "scene": "shore_footprints", "pal": "amber_dawn",    "font": 4, "main": "Tere bina",                       "sub": ""},
    {"id": 7,  "start": 56.2,  "end": 59.5,  "scene": "cafe_empty_chair", "pal": "emerald_night", "font": 7, "main": "Na mujhme bachi kahin",           "sub": ""},
    {"id": 8,  "start": 59.5,  "end": 62.0,  "scene": "autumn_shelter",   "pal": "emerald_night", "font": 2, "main": "Teri aadatein",                   "sub": ""},

    # --- CHORUS 1 (62.0 - 101.0s): Exact voice-matched timestamps & unique non-duplicate scenes ---
    {"id": 9,  "start": 62.0,  "end": 65.0,  "scene": "orbit_frames",     "pal": "violet_dusk",   "font": 4, "main": "Teri yaadein...",                 "sub": ""},
    {"id": 10, "start": 65.0,  "end": 68.2,  "scene": "crying_eye",       "pal": "indigo_rain",   "font": 0, "main": "Toh phir kyun",                   "sub": "Aankhon mein nami"},
    {"id": 11, "start": 68.2,  "end": 74.0,  "scene": "lantern_pier",     "pal": "lantern_warm",  "font": 3, "main": "Kyun main rota hoon",             "sub": "Aaj bhi", "textEnd": 72.2},
    {"id": 12, "start": 74.0,  "end": 77.6,  "scene": "empty_swing",      "pal": "silver_frost",  "font": 2, "main": "Kya khalti teri",                 "sub": "Hai kami"},
    {"id": 13, "start": 77.6,  "end": 82.2,  "scene": "paper_boat",       "pal": "emerald_night", "font": 5, "main": "Kyun main rota hoon",             "sub": "Aaj bhi"},
    {"id": 14, "start": 82.2,  "end": 85.3,  "scene": "fog_window_heart", "pal": "indigo_rain",   "font": 0, "main": "Toh phir kyun",                   "sub": "Aankhon mein nami"},
    {"id": 15, "start": 85.3,  "end": 88.4,  "scene": "fading_candles",   "pal": "amber_dawn",    "font": 4, "main": "Kyun main rota hoon",             "sub": "Aaj bhi"},
    {"id": 16, "start": 88.4,  "end": 94.5,  "scene": "ghost_bench",      "pal": "indigo_rain",   "font": 1, "main": "Kya khalti teri",                 "sub": "Hai kami"},
    {"id": 17, "start": 94.5,  "end": 101.0, "scene": "open_book_embers", "pal": "gold_clock",    "font": 3, "main": "Kya khalti teri...",              "sub": "Hai kami", "textEnd": 99.0},

    # --- INSTRUMENTAL BRIDGE (101.0 - 123.5s): One smooth continuous 3D clockwork + hourglass scene ---
    {"id": 18, "start": 101.0, "end": 123.5, "scene": "clockwork_hourglass", "pal": "gold_clock", "font": 4, "main": "",                                "sub": ""},

    # --- VERSE 2 (123.5 - 183.4s): Exact voice-matched timestamps ---
    {"id": 19, "start": 123.5, "end": 126.6, "scene": "bridge_couple",    "pal": "rose_star",     "font": 0, "main": "Tumne kaha tha",                 "sub": "Saath jiyenge"},
    {"id": 20, "start": 126.6, "end": 130.4, "scene": "blossom_pond",     "pal": "rose_star",     "font": 4, "main": "Honge juda na",                   "sub": "Hum kabhi"},
    {"id": 21, "start": 130.4, "end": 134.6, "scene": "star_staircase",   "pal": "indigo_rain",   "font": 2, "main": "Haath ye thaame",                 "sub": "Chalti rahungi"},
    {"id": 22, "start": 134.6, "end": 146.0, "scene": "origami_birds",    "pal": "amber_dawn",    "font": 1, "main": "Waqt ye le jaaye kahin",          "sub": "", "textEnd": 141.5},
    {"id": 23, "start": 146.0, "end": 149.3, "scene": "star_compass",     "pal": "emerald_night", "font": 5, "main": "Tumne kaha tha",                 "sub": "Saath jiyenge"},
    {"id": 24, "start": 149.3, "end": 154.5, "scene": "portal_arches",    "pal": "rose_star",     "font": 0, "main": "Honge juda na",                   "sub": "Hum kabhi", "textEnd": 153.2},
    {"id": 25, "start": 154.5, "end": 158.1, "scene": "night_train",      "pal": "violet_dusk",   "font": 1, "main": "Haath ye thaame",                 "sub": "Chalti rahungi"},
    {"id": 26, "start": 158.1, "end": 163.8, "scene": "paper_plane",      "pal": "indigo_rain",   "font": 2, "main": "Waqt ye le jaaye kahin",          "sub": "", "textEnd": 162.8},
    {"id": 27, "start": 163.8, "end": 167.5, "scene": "snapping_thread",  "pal": "crimson_storm", "font": 6, "main": "Jhoothi hai ye",                 "sub": "Saari kasmein"},
    {"id": 28, "start": 167.5, "end": 171.5, "scene": "cracked_mirror",   "pal": "crimson_storm", "font": 3, "main": "Saare vaade",                     "sub": "Pyaar ke"},
    {"id": 29, "start": 171.5, "end": 175.5, "scene": "sinking_chest",    "pal": "violet_dusk",   "font": 7, "main": "Dafn main unko",                  "sub": "Ho kar aaya"},
    {"id": 30, "start": 175.5, "end": 183.4, "scene": "dissolving_hand",  "pal": "rose_star",     "font": 0, "main": "Jashn mein apni",                 "sub": "Haar ke", "textEnd": 181.2},

    # --- FINAL CLIMAX CHORUS (183.4 - 207.5s): Exact voice-matched timestamps ---
    {"id": 31, "start": 183.4, "end": 186.5, "scene": "lighthouse_storm", "pal": "indigo_rain",   "font": 1, "main": "Toh phir kyun",                   "sub": "Aankhon mein nami"},
    {"id": 32, "start": 186.5, "end": 190.0, "scene": "neon_rain_walk",   "pal": "crimson_storm", "font": 6, "main": "Kyun main rota hoon",             "sub": "Aaj bhi"},
    {"id": 33, "start": 190.0, "end": 193.5, "scene": "crystal_shards",   "pal": "crimson_storm", "font": 0, "main": "Kya khalti teri",                 "sub": "Hai kami"},
    {"id": 34, "start": 193.5, "end": 197.5, "scene": "breaking_strings", "pal": "gold_clock",    "font": 3, "main": "Kyun main rota hoon",             "sub": "Aaj bhi"},
    {"id": 35, "start": 197.5, "end": 201.5, "scene": "crimson_birds",    "pal": "crimson_storm", "font": 4, "main": "Toh phir kyun",                   "sub": "Aankhon mein nami"},
    {"id": 36, "start": 201.5, "end": 207.5, "scene": "petal_vortex",     "pal": "crimson_storm", "font": 6, "main": "Kyun main rota hoon",             "sub": "Aaj bhi..."},

    # --- OUTRO (207.5 - 238.0s): One smooth cohesive rising lantern + constellation finale ---
    {"id": 37, "start": 207.5, "end": 238.0, "scene": "outro_constellation", "pal": "deep_void",  "font": 0, "main": "Aaj Bhi",                         "sub": "Vishal Mishra", "textStart": 219.0, "textEnd": 235.5},
]


def build_stage_html(scenes: list[dict], fonts: list[dict], palettes: dict, env: list[list[float]]) -> str:
    """Build self-contained HTML5 + WebGL2 + CSS3D + SVG 44-scene stage."""
    scenes_json = json.dumps(scenes, ensure_ascii=False)
    fonts_json = json.dumps(fonts, ensure_ascii=False)
    palettes_json = json.dumps(palettes, ensure_ascii=False)
    env_json = json.dumps(env)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {WIDTH}px;
    height: {HEIGHT}px;
    overflow: hidden;
    background: #020308;
    color: #ffffff;
    user-select: none;
  }}

  /* Z=1: Fullscreen WebGL2 Volumetric Shader */
  #gl-bg {{
    position: fixed;
    inset: 0;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    z-index: 1;
  }}

  /* Z=2: Distant Atmospheric Backdrop SVG */
  #bg-svg {{
    position: fixed;
    inset: 0;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    z-index: 2;
    pointer-events: none;
  }}

  /* Z=3: HUGE 3D LYRIC TYPOGRAPHY BEHIND FOREGROUND CHARACTERS (Photo-2 aesthetic, ZERO box!) */
  #lyric-3d-stage {{
    position: fixed;
    inset: 0;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    perspective: 950px;
    perspective-origin: 50% 42%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding-bottom: 165px; /* Keeps lyric gracefully in open sky while foreground peaks cross lower edge */
    z-index: 3;
    pointer-events: none;
  }}
  #lyric-3d-block {{
    width: 1120px;
    max-width: 90vw;
    text-align: center;
    transform-style: preserve-3d;
    will-change: transform, opacity;
  }}
  #lyric-main {{
    font-size: 74px;
    line-height: 1.08;
    letter-spacing: 0.02em;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    padding: 4px 12px;
  }}
  #lyric-sub {{
    margin-top: 10px;
    font-size: 29px;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    opacity: 0.96;
  }}
  #lyric-accent-line {{
    margin: 14px auto 0;
    height: 2px;
    width: 180px;
    border-radius: 2px;
    opacity: 0.85;
  }}

  /* Z=4: FOREGROUND 3D STAGE (Characters, Bench, Trees, Lanterns, Bridge, Props IN FRONT of Text!) */
  #fg-3d-stage {{
    position: fixed;
    inset: 0;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    perspective: 1100px;
    transform-style: preserve-3d;
    z-index: 4;
    pointer-events: none;
  }}
  #fg-svg {{
    position: absolute;
    inset: 0;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    transform-style: preserve-3d;
  }}

  /* Z=5: Canvas2D Rain, Snow Embers, Teardrop Ripples & Subtle Frequency Bars */
  #fx-canvas {{
    position: fixed;
    inset: 0;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    z-index: 5;
    pointer-events: none;
  }}

  /* Z=6: Cinema Vignette & Letterbox */
  .vignette {{
    position: fixed;
    inset: 0;
    z-index: 6;
    background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 52%, rgba(2,4,12,0.68) 100%);
    pointer-events: none;
  }}
  .bar-top, .bar-bot {{
    position: fixed;
    left: 0;
    width: 100%;
    height: 30px;
    background: #020308;
    z-index: 8;
  }}
  .bar-top {{ top: 0; }}
  .bar-bot {{ bottom: 0; }}

  #progress-line {{
    position: fixed;
    left: 0;
    bottom: 30px;
    height: 2px;
    width: 0%;
    background: linear-gradient(90deg, #38bdf8, #fda4af, #fbbf24);
    z-index: 9;
  }}
  #fade-veil {{
    position: fixed;
    inset: 0;
    background: #020308;
    z-index: 20;
    opacity: 1;
    pointer-events: none;
  }}
</style>
</head>
<body>
  <canvas id="gl-bg" width="{WIDTH}" height="{HEIGHT}"></canvas>
  <svg id="bg-svg" viewBox="0 0 {WIDTH} {HEIGHT}"></svg>

  <!-- 3D Depth Layer: Text Behind Foreground Characters -->
  <div id="lyric-3d-stage">
    <div id="lyric-3d-block">
      <div id="lyric-main"></div>
      <div id="lyric-sub"></div>
      <div id="lyric-accent-line"></div>
    </div>
  </div>

  <!-- Foreground Layer: Characters & Storytelling Props overlapping text depth -->
  <div id="fg-3d-stage">
    <svg id="fg-svg" viewBox="0 0 {WIDTH} {HEIGHT}"></svg>
  </div>

  <canvas id="fx-canvas" width="{WIDTH}" height="{HEIGHT}"></canvas>
  <div class="vignette"></div>
  <div class="bar-top"></div>
  <div class="bar-bot"></div>
  <div id="progress-line"></div>
  <div id="fade-veil"></div>

<script>
(() => {{
  const W = {WIDTH}, H = {HEIGHT}, FPS = {FPS}, DURATION = {DURATION};
  const SCENES = {scenes_json};
  const FONTS = {fonts_json};
  const PALETTES = {palettes_json};
  const AUDIO_ENV = {env_json};
  const NS = "http://www.w3.org/2000/svg";

  // ---------------- WebGL2 Procedural Sky & Storm Shader ----------------
  const glCanvas = document.getElementById("gl-bg");
  const gl = glCanvas.getContext("webgl2", {{ antialias: false, preserveDrawingBuffer: true }});
  const vsSrc = `#version 300 es
    in vec2 pos;
    void main() {{ gl_Position = vec4(pos, 0.0, 1.0); }}
  `;
  const fsSrc = `#version 300 es
    precision highp float;
    uniform float u_time;
    uniform float u_energy;
    uniform float u_bass;
    uniform vec3 u_c1;
    uniform vec3 u_c2;
    uniform vec3 u_accent;
    uniform float u_storm;
    out vec4 outColor;

    float hash(vec2 p) {{
      p = fract(p * vec2(123.34, 456.21));
      p += dot(p, p + 45.32);
      return fract(p.x * p.y);
    }}
    float noise(vec2 p) {{
      vec2 i = floor(p), f = fract(p);
      vec2 u = f * f * (3.0 - 2.0 * f);
      return mix(mix(hash(i), hash(i+vec2(1,0)), u.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), u.x), u.y);
    }}
    float fbm(vec2 p) {{
      float v = 0.0, a = 0.5;
      mat2 rot = mat2(0.8, 0.6, -0.6, 0.8);
      for (int i = 0; i < 4; i++) {{ v += a * noise(p); p = rot * p * 2.06; a *= 0.5; }}
      return v;
    }}
    void main() {{
      vec2 uv = gl_FragCoord.xy / vec2({WIDTH}.0, {HEIGHT}.0);
      vec2 p = (gl_FragCoord.xy - 0.5 * vec2({WIDTH}.0, {HEIGHT}.0)) / {HEIGHT}.0;
      float t = u_time * (0.16 + u_storm * 0.22);
      float n1 = fbm(p * 2.3 + vec2(t, -t * 0.5));
      float n2 = fbm(p * 4.0 - vec2(t * 1.1, n1 * 1.3));
      vec3 col = mix(u_c1, u_c2, smoothstep(0.05, 0.95, uv.y * 0.72 + n1 * 0.45));
      float rib = exp(-abs(p.y - 0.06 + (n2 - 0.5) * 0.52) * (3.8 - u_bass * 1.3));
      col += u_accent * rib * (0.38 + 0.55 * u_energy);
      float dCore = length(p - vec2(sin(u_time * 0.14) * 0.16, 0.10));
      col += u_accent * exp(-dCore * (2.5 - u_bass * 0.55)) * (0.28 + 0.34 * u_bass);
      outColor = vec4(col + vec3(0.025, 0.04, 0.07) * n2, 1.0);
    }}
  `;
  function cs(tp, s) {{ const x = gl.createShader(tp); gl.shaderSource(x, s); gl.compileShader(x); return x; }}
  const pr = gl.createProgram();
  gl.attachShader(pr, cs(gl.VERTEX_SHADER, vsSrc));
  gl.attachShader(pr, cs(gl.FRAGMENT_SHADER, fsSrc));
  gl.linkProgram(pr); gl.useProgram(pr);
  const qb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, qb);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,1,-1,-1,1,1,1]), gl.STATIC_DRAW);
  const pL = gl.getAttribLocation(pr, "pos"); gl.enableVertexAttribArray(pL); gl.vertexAttribPointer(pL,2,gl.FLOAT,false,0,0);
  const uTime = gl.getUniformLocation(pr, "u_time"), uEn = gl.getUniformLocation(pr, "u_energy"),
        uBs = gl.getUniformLocation(pr, "u_bass"), uC1 = gl.getUniformLocation(pr, "u_c1"),
        uC2 = gl.getUniformLocation(pr, "u_c2"), uAc = gl.getUniformLocation(pr, "u_accent"),
        uSt = gl.getUniformLocation(pr, "u_storm");

  const bgSvg = document.getElementById("bg-svg");
  const fgSvg = document.getElementById("fg-svg");
  const lyrBlock = document.getElementById("lyric-3d-block");
  const lyrMain = document.getElementById("lyric-main");
  const lyrSub = document.getElementById("lyric-sub");
  const lyrLine = document.getElementById("lyric-accent-line");
  const fx = document.getElementById("fx-canvas");
  const ctx = fx.getContext("2d");
  const progLine = document.getElementById("progress-line");
  const fadeVeil = document.getElementById("fade-veil");

  function clamp(v, a, b) {{ return Math.max(a, Math.min(b, v)); }}
  function lerp(a, b, t) {{ return a + (b - a) * t; }}
  function smoothstep(e0, e1, x) {{ const t = clamp((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t); }}
  function getEnv(t) {{ return AUDIO_ENV[clamp(Math.floor(t * FPS), 0, AUDIO_ENV.length - 1)] || [0.2,0.2,0.2]; }}

  // ---------------- Reusable SVG Helpers ----------------
  function hillPath(amp = 32, yBase = 515, phase = 0) {{
    let d = `M 0 720 L 0 ${{yBase}}`;
    for (let x = 0; x <= 1280; x += 64) {{
      const y = yBase - Math.sin(x * 0.0055 + phase) * amp - Math.cos(x * 0.011 + phase * 1.3) * (amp * 0.45);
      d += ` L ${{x}} ${{y.toFixed(1)}}`;
    }}
    return d + " L 1280 720 Z";
  }}

  function personStand(x, y, scale = 1, col = "#060913", rim = "#93c5fd", pose = "man", look = 1) {{
    const s = scale;
    if (pose === "woman") {{
      return `<g transform="translate(${{x}},${{y}}) scale(${{s * look}},${{s}})">
        <circle cx="0" cy="-84" r="9.5" fill="${{col}}" stroke="${{rim}}" stroke-width="1.2"/>
        <path d="M-3,-88 C-10,-85 -12,-70 -10,-62 C-6,-68 -4,-76 -3,-88 Z" fill="${{col}}"/>
        <path d="M-9,-72 C-4,-75 5,-75 9,-71 L14,-38 L22,0 L-18,0 L-11,-38 Z" fill="${{col}}"/>
        <path d="M8,-67 L17,-47" stroke="${{col}}" stroke-width="4" stroke-linecap="round"/>
      </g>`;
    }}
    return `<g transform="translate(${{x}},${{y}}) scale(${{s * look}},${{s}})">
      <circle cx="0" cy="-88" r="10" fill="${{col}}" stroke="${{rim}}" stroke-width="1.2"/>
      <path d="M-11,-75 C-4,-78 6,-78 12,-74 L16,-36 L9,-36 L8,0 L1,0 L0,-34 L-4,0 L-11,0 L-12,-40 Z" fill="${{col}}"/>
      <path d="M10,-69 L20,-48" stroke="${{col}}" stroke-width="4.5" stroke-linecap="round"/>
    </g>`;
  }}

  function personSeated(x, y, scale = 1, col = "#060913", rim = "#fde68a") {{
    return `<g transform="translate(${{x}},${{y}}) scale(${{scale}})">
      <path d="M-6,-44 C-11,-52 -2,-60 7,-56 C14,-53 15,-43 8,-38 C3,-35 -4,-37 -6,-44 Z" fill="${{col}}" stroke="${{rim}}" stroke-width="1"/>
      <path d="M-16,-28 C-12,-37 8,-38 17,-28 L24,10 C26,22 20,38 14,40 L4,40 L6,12 L-14,12 L-20,38 L-28,38 C-24,18 -20,-12 -16,-28 Z" fill="${{col}}"/>
      <path d="M10,-26 Q24,-8 11,8" fill="none" stroke="${{col}}" stroke-width="7" stroke-linecap="round"/>
    </g>`;
  }}

  // ---------------- 44 Bespoke Visual Scene Generators ----------------
  function drawSceneLayers(sc, pLoc, t, bass, rms) {{
    const kind = sc.scene;
    let bg = "";
    let fg = "";

    // Moon / atmospheric sun discs go in bg (z=2), foreground characters/pillars/lanterns go in fg (z=4, overlapping 3D text at z=3!)
    if (kind === "rain_bench") {{
      bg = `<circle cx="1050" cy="170" r="105" fill="#93c5fd" opacity="0.10"/><circle cx="1050" cy="170" r="46" fill="#e2e8f0" opacity="0.92"/>`;
      fg = `<defs><radialGradient id="lampRad" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#fde68a" stop-opacity="0.72"/><stop offset="40%" stop-color="#fbbf24" stop-opacity="0.24"/><stop offset="100%" stop-color="#fbbf24" stop-opacity="0"/></radialGradient></defs>
        <path d="${{hillPath(22, 520, 0.2)}}" fill="#070d1d"/>
        <rect x="0" y="518" width="1280" height="202" fill="#040814"/>
        <ellipse cx="290" cy="575" rx="220" ry="24" fill="#fbbf24" opacity="0.15"/>
        <rect x="245" y="190" width="8" height="334" fill="#1e293b"/>
        <path d="M249,196 Q249,165 288,165 L312,165" fill="none" stroke="#334155" stroke-width="6"/>
        <polygon points="292,169 322,169 314,198 298,198" fill="#fef3c7"/>
        <circle cx="307" cy="186" r="${{(150 + bass*32).toFixed(1)}}" fill="url(#lampRad)"/>
        <g transform="translate(345,456)"><rect x="0" y="42" width="210" height="9" rx="3" fill="#1e293b"/><rect x="12" y="12" width="186" height="7" rx="3" fill="#1e293b"/><rect x="12" y="26" width="186" height="7" rx="3" fill="#1e293b"/><rect x="18" y="48" width="7" height="34" fill="#0f172a"/><rect x="185" y="48" width="7" height="34" fill="#0f172a"/></g>
        ${{personSeated(435, 456, 1.18, "#050811", "#fde68a")}}`;
    }} else if (kind === "moon_pines") {{
      const mx = 640 + Math.sin(pLoc * 1.5) * 90;
      bg = `<path d="M${{mx}},115 A64,64 0 1,0 ${{mx+62}},188 A50,50 0 1,1 ${{mx}},115 Z" fill="#f1f5f9" opacity="0.9"/>`;
      fg = `<path d="${{hillPath(38, 530, 1.1)}}" fill="#050a18"/>
        ${{[90,170,250,1010,1095,1180].map((px, i) => `<polygon points="${{px}},530 ${{px-28}},530 ${{px-14}},${{350 + (i%2)*45}}" fill="#030712"/>`).join("")}}`;
    }} else if (kind === "piano_keys") {{
      bg = `<circle cx="640" cy="340" r="${{(160 + bass*40).toFixed(1)}}" fill="#a855f7" opacity="0.14"/>`;
      let keys = "";
      for (let i = 0; i < 16; i++) {{
        const kx = 190 + i * 56;
        const press = Math.sin(t * 4.5 + i * 0.7) * 14;
        const blk = (i % 7 !== 2 && i % 7 !== 6);
        keys += `<rect x="${{kx}}" y="${{(460 + press).toFixed(1)}}" width="46" height="190" rx="6" fill="rgba(241,245,249,0.22)" stroke="rgba(255,255,255,0.45)" stroke-width="1.5"/>`;
        if (blk) keys += `<rect x="${{kx+30}}" y="${{(450 + press*0.6).toFixed(1)}}" width="24" height="115" rx="4" fill="#090d1a" stroke="#c084fc" stroke-width="1"/>`;
      }}
      fg = keys;
    }} else if (kind === "city_window") {{
      bg = `<rect x="440" y="120" width="400" height="440" rx="22" fill="rgba(148,197,255,0.08)" stroke="rgba(226,232,240,0.28)" stroke-width="2"/>
        <line x1="640" y1="120" x2="640" y2="560" stroke="rgba(226,232,240,0.24)" stroke-width="2"/>
        <line x1="440" y1="340" x2="840" y2="340" stroke="rgba(226,232,240,0.24)" stroke-width="2"/>`;
      fg = `<rect x="0" y="545" width="1280" height="175" fill="#050914"/>
        ${{[120,210,290,940,1040,1130].map((bx,i)=>`<rect x="${{bx}}" y="${{380+(i%3)*42}}" width="68" height="220" fill="#060c1a" stroke="rgba(147,197,253,0.18)"/>`).join("")}}
        ${{personStand(640, 545, 1.35, "#040710", "#93c5fd", "man", 1)}}`;
    }} else if (kind === "mending_heart") {{
      const glow = (0.4 + 0.4 * Math.sin(pLoc * 6)).toFixed(2);
      fg = `<path d="${{hillPath(18, 565, 0.4)}}" fill="#040813"/>
        ${{personStand(545, 560, 1.25, "#050914", "#bae6fd", "man", 1)}}
        <g transform="translate(650,485) scale(${{(0.72 + bass*0.08).toFixed(3)}})">
          <path d="M0,45 C-75,-5 -95,-68 -45,-92 C-15,-106 0,-75 0,-75 C0,-75 15,-106 45,-92 C95,-68 75,-5 0,45 Z" fill="rgba(148,197,255,0.20)" stroke="#bae6fd" stroke-width="2.5"/>
          <path d="M0,-74 L-12,-42 L10,-16 L-8,16 L0,44" fill="none" stroke="#f8fafc" stroke-width="2.2" opacity="${{glow}}"/>
        </g>`;
    }} else if (kind === "parting_couple") {{
      // Characters turning & walking apart under violet twilight (replaces circles!)
      const sep = 45 + pLoc * 145;
      fg = `<path d="${{hillPath(20, 560, 2.0)}}" fill="#050814"/>
        <ellipse cx="640" cy="560" rx="${{(120 + sep*0.8).toFixed(1)}}" ry="10" fill="#c084fc" opacity="0.16"/>
        ${{personStand((615 - sep).toFixed(1), 548, 1.26, "#060916", "#93c5fd", "man", -1)}}
        ${{personStand((665 + sep).toFixed(1), 548, 1.24, "#160a24", "#fda4af", "woman", 1)}}`;
    }} else if (kind === "dawn_walker") {{
      const wx = 320 + pLoc * 620;
      bg = `<circle cx="640" cy="485" r="160" fill="#fde68a" opacity="0.24"/><circle cx="640" cy="485" r="85" fill="#fef3c7" opacity="0.72"/>`;
      fg = `<path d="${{hillPath(24, 520, 0.5)}}" fill="#0b0812"/>
        ${{personStand(wx.toFixed(1), 506, 1.38, "#08060e", "#fde68a", "man", 1)}}`;
    }} else if (kind === "cafe_empty_chair") {{
      const fadeOp = (1 - pLoc * 0.72).toFixed(2);
      fg = `<rect x="0" y="575" width="1280" height="145" fill="#040912"/>
        <!-- Table -->
        <rect x="530" y="470" width="220" height="10" rx="4" fill="#1e293b"/>
        <rect x="635" y="480" width="10" height="95" fill="#0f172a"/>
        <!-- Two cups: left glowing warm, right fading empty -->
        <rect x="565" y="446" width="26" height="24" rx="4" fill="#fde68a" opacity="0.85"/>
        <path d="M578,440 Q584,422 574,405" fill="none" stroke="#fde68a" stroke-width="2" opacity="0.6"/>
        <rect x="688" y="448" width="24" height="22" rx="4" fill="#94a3b8" opacity="${{fadeOp}}"/>
        <!-- Left chair + seated person, Right empty chair -->
        <g transform="translate(465,492)"><rect x="-26" y="25" width="44" height="8" rx="2" fill="#1e293b"/><rect x="-26" y="-32" width="7" height="112" rx="2" fill="#1e293b"/><rect x="10" y="33" width="7" height="48" fill="#0f172a"/></g>
        ${{personSeated(465, 495, 1.25, "#050912", "#67e8f9")}}
        <g transform="translate(815,492)" opacity="${{fadeOp}}"><rect x="-18" y="25" width="44" height="8" rx="2" fill="#334155"/><rect x="18" y="-32" width="7" height="112" rx="2" fill="#334155"/><rect x="-16" y="33" width="7" height="48" fill="#1e293b"/></g>`;
    }} else if (kind === "autumn_shelter") {{
      fg = `<path d="${{hillPath(14, 560, 0.9)}}" fill="#09070f"/>
        <!-- Bus Stop Shelter -->
        <rect x="470" y="320" width="340" height="10" rx="3" fill="#334155"/>
        <rect x="490" y="330" width="8" height="230" fill="#1e293b"/><rect x="782" y="330" width="8" height="230" fill="#1e293b"/>
        <rect x="498" y="330" width="284" height="200" fill="rgba(253,186,116,0.06)"/>
        ${{personStand(640, 560, 1.32, "#07050c", "#fdba74", "man", 1)}}`;
    }} else if (kind === "orbit_frames") {{
      let fr = "";
      for (let i = 0; i < 6; i++) {{
        const ang = t * 0.65 + i * (Math.PI / 3);
        const fx = 640 + Math.cos(ang) * 340;
        const fy = 450 + Math.sin(ang) * 85;
        const sc = 0.72 + 0.35 * Math.sin(ang);
        fr += `<g transform="translate(${{fx.toFixed(1)}},${{fy.toFixed(1)}}) scale(${{sc.toFixed(2)}}) rotate(${{((i-2.5)*7 + Math.sin(t+i)*8).toFixed(1)}})">
          <rect x="-54" y="-68" width="108" height="136" rx="8" fill="rgba(15,23,42,0.52)" stroke="#e9d5ff" stroke-width="2"/>
          <rect x="-42" y="-56" width="84" height="82" rx="4" fill="rgba(168,85,247,0.22)"/>
          <circle cx="0" cy="-22" r="14" fill="#fde68a" opacity="0.65"/>
        </g>`;
      }}
      fg = fr + `<path d="${{hillPath(18, 595, 0.3)}}" fill="#05040d"/>`;
    }} else if (kind === "crying_eye") {{
      const tearY = 485 + (pLoc * 145);
      bg = `<circle cx="640" cy="460" r="185" fill="#38bdf8" opacity="0.12"/>`;
      fg = `<g transform="translate(640,465)">
        <path d="M-210,0 Q0,-105 210,0 Q0,105 -210,0 Z" fill="rgba(9,15,32,0.65)" stroke="#bae6fd" stroke-width="3"/>
        <circle cx="0" cy="0" r="56" fill="#0c4a6e" stroke="#7dd3fc" stroke-width="2.5"/>
        <circle cx="0" cy="0" r="24" fill="#020617"/>
        <circle cx="-18" cy="-16" r="10" fill="#ffffff" opacity="0.88"/>
      </g>
      <path d="M640,${{tearY.toFixed(1)}} Q652,${{(tearY+24).toFixed(1)}} 640,${{(tearY+36).toFixed(1)}} Q628,${{(tearY+24).toFixed(1)}} 640,${{tearY.toFixed(1)}} Z" fill="#7dd3fc" opacity="0.92"/>`;
    }} else if (kind === "lantern_pier") {{
      fg = `<path d="M0,490 L220,415 L440,465 L690,400 L960,460 L1280,410 L1280,520 L0,520 Z" fill="#090d1b"/>
        <rect x="0" y="515" width="1280" height="205" fill="#040710"/>
        <rect x="520" y="512" width="240" height="8" fill="#050811"/>
        ${{personStand(640, 512, 1.28, "#03050c", "#fb923c", "man", 1)}}`;
      for (let i = 0; i < 10; i++) {{
        const lx = 140 + ((i * 119) % 1000) + Math.sin(t * 0.9 + i) * 18;
        const ly = 440 - ((t * 28 + i * 55) % 360);
        fg += `<ellipse cx="${{lx.toFixed(1)}}" cy="${{ly.toFixed(1)}}" rx="11" ry="15" fill="#fb923c" opacity="0.88"/><circle cx="${{lx.toFixed(1)}}" cy="${{(ly+4).toFixed(1)}}" r="5" fill="#fef08a"/>`;
      }}
    }} else if (kind === "empty_swing") {{
      const sw = Math.sin(t * 1.9) * 10;
      fg = `<path d="${{hillPath(20, 565, 1.4)}}" fill="#050a16"/>
        <path d="M360,565 Q380,310 350,150 Q520,90 760,145 Q960,190 920,565" fill="none" stroke="#081020" stroke-width="18"/>
        <g transform="translate(640,140) rotate(${{sw.toFixed(2)}})">
          <line x1="-55" y1="0" x2="-55" y2="335" stroke="#94a3b8" stroke-width="2.5"/>
          <line x1="55" y1="0" x2="55" y2="335" stroke="#94a3b8" stroke-width="2.5"/>
          <rect x="-70" y="335" width="140" height="12" rx="4" fill="#334155"/>
        </g>`;
    }} else if (kind === "paper_boat") {{
      const bx = 460 + pLoc * 360;
      const by = 528 + Math.sin(t * 3.2) * 5;
      fg = `<rect x="0" y="530" width="1280" height="190" fill="#030b14"/>
        <g transform="translate(${{bx.toFixed(1)}},${{by.toFixed(1)}}) rotate(${{(Math.sin(t*2.4)*4).toFixed(1)}})">
          <polygon points="-55,0 55,0 32,24 -32,24" fill="#e2e8f0" opacity="0.9"/>
          <polygon points="-28,0 0,-42 28,0" fill="#bae6fd" opacity="0.95"/>
        </g>
        <ellipse cx="${{bx.toFixed(1)}}" cy="558" rx="95" ry="9" fill="none" stroke="#67e8f9" stroke-width="1.5" opacity="0.5"/>`;
    }} else if (kind === "fog_window_heart") {{
      bg = `<rect x="340" y="130" width="600" height="440" rx="28" fill="rgba(148,197,255,0.10)" stroke="rgba(226,232,240,0.28)" stroke-width="2"/>`;
      fg = `<g transform="translate(640,465)" opacity="${{(1 - pLoc*0.45).toFixed(2)}}">
        <path d="M0,38 C-62,-8 -74,-58 -36,-76 C-10,-88 0,-60 0,-60 C0,-60 10,-88 36,-76 C74,-58 62,-8 0,38 Z" fill="none" stroke="#bae6fd" stroke-width="4" stroke-dasharray="10 6"/>
      </g><rect x="0" y="575" width="1280" height="145" fill="#040814"/>`;
    }} else if (kind === "fading_candles") {{
      let cnds = "";
      for (let i = 0; i < 5; i++) {{
        const cx = 360 + i * 140;
        const lit = (i / 5) > pLoc * 0.85;
        cnds += `<rect x="${{cx-14}}" y="${{470 + (i%2)*18}}" width="28" height="115" rx="4" fill="#1e293b" stroke="#fbbf24" stroke-width="1"/>`;
        if (lit) {{
          const fl = Math.sin(t * 14 + i) * 3;
          cnds += `<path d="M${{cx}},${{466+(i%2)*18}} Q${{cx+9+fl}},${{445+(i%2)*18}} ${{cx+fl}},${{426+(i%2)*18}} Q${{cx-9+fl}},${{445+(i%2)*18}} ${{cx}},${{466+(i%2)*18}} Z" fill="#fef08a"/>`;
        }} else {{
          cnds += `<path d="M${{cx}},${{460+(i%2)*18}} Q${{cx+14}},${{425+(i%2)*18}} ${{cx-6}},${{390+(i%2)*18}}" fill="none" stroke="#94a3b8" stroke-width="2" opacity="0.5"/>`;
        }}
      }}
      fg = cnds + `<rect x="0" y="582" width="1280" height="138" fill="#05060e"/>`;
    }} else if (kind === "shore_footprints") {{
      fg = `<path d="M0,515 Q420,490 880,520 T1280,505 L1280,720 L0,720 Z" fill="#071022"/>
        <path d="M0,565 Q360,${{(548 + Math.sin(t*2)*12).toFixed(1)}} 740,572 T1280,555 L1280,720 L0,720 Z" fill="#0c1b36" stroke="#bae6fd" stroke-width="2"/>`;
      for (let i = 0; i < 8; i++) {{
        const fx = 240 + i * 105;
        const fy = 532 + (i % 2) * 18;
        fg += `<ellipse cx="${{fx}}" cy="${{fy}}" rx="13" ry="5" fill="#93c5fd" opacity="${{(0.55 - i*0.05).toFixed(2)}}"/>`;
      }}
    }} else if (kind === "wilted_rose") {{
      fg = `<g transform="translate(640,585)">
        <path d="M0,0 Q-12,-70 14,-145" fill="none" stroke="#334155" stroke-width="6"/>
        <path d="M14,-145 C-22,-175 -12,-215 16,-195 C44,-215 54,-175 14,-145 Z" fill="#fb7185" opacity="0.88"/>
      </g>
      <path d="${{hillPath(14, 590, 0.8)}}" fill="#0a0308"/>`;
      for (let i = 0; i < 7; i++) {{
        const px = 590 + Math.sin(t * 2.1 + i * 1.3) * 110;
        const py = 435 + ((t * 55 + i * 32) % 160);
        fg += `<ellipse cx="${{px.toFixed(1)}}" cy="${{py.toFixed(1)}}" rx="9" ry="5" fill="#fb7185" opacity="0.78" transform="rotate(${{(i*35 + t*40).toFixed(1)}} ${{px.toFixed(1)}} ${{py.toFixed(1)}})"/>`;
      }}
    }} else if (kind === "night_train") {{
      let lights = "";
      for (let i = 0; i < 12; i++) {{
        const lx = ((i * 155 - t * 380) % 1400 + 1400) % 1400 - 60;
        lights += `<circle cx="${{lx.toFixed(1)}}" cy="${{390 + (i%4)*32}}" r="${{12 + (i%3)*6}}" fill="#fde68a" opacity="0.24"/>`;
      }}
      bg = lights;
      fg = `<path d="M0,0 H1280 V720 H0 Z M190,140 V540 H1090 V140 Z" fill="#05060f" fill-rule="evenodd" opacity="0.92"/>
        <rect x="190" y="140" width="900" height="400" rx="22" fill="none" stroke="#334155" stroke-width="8"/>
        ${{personSeated(880, 495, 1.35, "#03040a", "#c084fc")}}`;
    }} else if (kind === "ghost_bench") {{
      fg = `<rect x="0" y="545" width="1280" height="175" fill="#040813"/>
        <g transform="translate(490,465)"><rect x="0" y="42" width="300" height="10" rx="3" fill="#1e293b"/><rect x="15" y="12" width="270" height="8" rx="3" fill="#1e293b"/><rect x="20" y="48" width="8" height="36" fill="#0f172a"/><rect x="272" y="48" width="8" height="36" fill="#0f172a"/></g>
        ${{personSeated(565, 466, 1.18, "#050812", "#93c5fd")}}
        <g opacity="${{(0.38 - pLoc*0.28).toFixed(2)}}">${{personSeated(710, 466, 1.14, "rgba(147,197,253,0.16)", "#bae6fd")}}</g>`;
    }} else if (kind === "misty_cliff") {{
      fg = `<polygon points="0,720 0,470 460,485 590,545 540,720" fill="#070a15"/>
        <circle cx="960" cy="430" r="145" fill="#fb923c" opacity="0.16"/>
        ${{personStand(435, 480, 1.25, "#04060d", "#fdba74", "man", 1)}}`;
    }} else if (kind === "open_book_embers") {{
      fg = `<g transform="translate(640,515)">
        <path d="M-160,10 Q-80,-25 0,10 Q80,-25 160,10 L145,45 Q75,18 0,45 Q-75,18 -145,45 Z" fill="#1e293b" stroke="#fcd34d" stroke-width="2"/>
        <path d="M-130,-10 Q-65,-38 0,-2 Q65,-38 130,-10" fill="none" stroke="#fef3c7" stroke-width="1.5" opacity="0.7"/>
      </g><rect x="0" y="575" width="1280" height="145" fill="#05060f"/>`;
    }} else if (kind === "clockwork_hourglass") {{
      let rings = "";
      for (let i = 0; i < 4; i++) {{
        const r = 95 + i * 55;
        const ang = t * (i % 2 === 0 ? 28 : -20);
        rings += `<circle cx="640" cy="400" r="${{r}}" fill="none" stroke="#fbbf24" stroke-width="1.8" stroke-dasharray="${{14 + i*6}} 10" opacity="0.48" transform="rotate(${{ang.toFixed(1)}} 640 400)"/>`;
      }}
      const rot = Math.sin(t * 0.7) * 10;
      fg = rings + `<g transform="translate(640,400) rotate(${{rot.toFixed(1)}})">
        <polygon points="-78,-115 78,-115 11,0 78,115 -78,115 -11,0" fill="rgba(253,224,71,0.10)" stroke="#fde68a" stroke-width="2.6"/>
        <polygon points="-50,-98 50,-98 4,-16 -4,-16" fill="#fbbf24" opacity="0.45"/>
        <polygon points="-62,108 62,108 35,48 -35,48" fill="#f59e0b" opacity="0.65"/>
        <line x1="0" y1="-16" x2="0" y2="62" stroke="#fef08a" stroke-width="2.2" stroke-dasharray="6 4"/>
      </g>`;
    }} else if (kind === "outro_constellation") {{
      const ly = 520 - pLoc * 240;
      bg = `<g stroke="rgba(186,230,253,0.45)" stroke-width="1.6" fill="#f8fafc">
        <line x1="280" y1="360" x2="450" y2="300"/><line x1="450" y1="300" x2="640" y2="375"/><line x1="640" y1="375" x2="830" y2="290"/><line x1="830" y1="290" x2="1000" y2="365"/>
        <circle cx="280" cy="360" r="4"/><circle cx="450" cy="300" r="5"/><circle cx="640" cy="375" r="6"/><circle cx="830" cy="290" r="5"/><circle cx="1000" cy="365" r="4"/>
      </g>`;
      fg = `<path d="${{hillPath(22, 565, 1.9)}}" fill="#030612"/>
        <circle cx="640" cy="${{ly.toFixed(1)}}" r="50" fill="#fb923c" opacity="0.22"/>
        <path d="M624,${{(ly-20).toFixed(1)}} Q640,${{(ly-28).toFixed(1)}} 656,${{(ly-20).toFixed(1)}} L650,${{(ly+15).toFixed(1)}} L630,${{(ly+15).toFixed(1)}} Z" fill="#fb923c"/>
        <circle cx="640" cy="${{(ly+8).toFixed(1)}}" r="8" fill="#fef08a"/>`;
    }} else if (kind === "star_compass") {{
      const rot = Math.sin(t * 1.4) * 35 + t * 18;
      fg = `<circle cx="640" cy="430" r="165" fill="none" stroke="#67e8f9" stroke-width="2" opacity="0.55"/>
        <circle cx="640" cy="430" r="130" fill="none" stroke="#67e8f9" stroke-width="1" stroke-dasharray="6 8" opacity="0.4"/>
        <g transform="translate(640,430) rotate(${{rot.toFixed(1)}})">
          <polygon points="0,-140 20,0 0,-18 -20,0" fill="#fda4af"/>
          <polygon points="0,140 20,0 0,18 -20,0" fill="#93c5fd" opacity="0.8"/>
        </g>`;
    }} else if (kind === "portal_arches") {{
      let ar = "";
      for (let i = 0; i < 6; i++) {{
        const s = 0.35 + ((pLoc * 1.8 + i * 0.25) % 1.4);
        ar += `<rect x="${{(640 - 140*s).toFixed(1)}}" y="${{(460 - 160*s).toFixed(1)}}" width="${{(280*s).toFixed(1)}}" height="${{(300*s).toFixed(1)}}" rx="${{(140*s).toFixed(1)}}" fill="none" stroke="#fda4af" stroke-width="2" opacity="${{clamp(1.2 - s*0.7, 0, 0.7).toFixed(2)}}"/>`;
      }}
      fg = ar;
    }} else if (kind === "bridge_couple") {{
      fg = `<path d="${{hillPath(22, 565, 0.5)}}" fill="#070b18"/>
        <path d="M120,520 Q640,415 1160,520" fill="none" stroke="#fde68a" stroke-width="5" opacity="0.85"/>
        <path d="M120,537 Q640,432 1160,537" fill="none" stroke="rgba(255,255,255,0.28)" stroke-width="2"/>
        ${{personStand(612, 462, 1.15, "#080d1d", "#93c5fd", "man", 1)}}
        ${{personStand(668, 462, 1.14, "#160d24", "#fda4af", "woman", -1)}}`;
    }} else if (kind === "star_staircase") {{
      let st = "";
      for (let i = 0; i < 9; i++) {{
        st += `<rect x="${{360 + i*62}}" y="${{600 - i*24}}" width="78" height="10" rx="4" fill="#bae6fd" opacity="0.48"/>`;
      }}
      const walk = pLoc * 180;
      fg = st + personStand(490 + walk, 520 - pLoc*70, 1.05, "#060a16", "#93c5fd", "man", 1)
             + personStand(535 + walk, 512 - pLoc*70, 1.04, "#160d24", "#fda4af", "woman", 1);
    }} else if (kind === "blossom_pond") {{
      fg = `<rect x="0" y="535" width="1280" height="185" fill="#030b14"/>
        <path d="M380,540 Q365,430 315,375 M370,455 Q425,405 460,390" fill="none" stroke="#1e293b" stroke-width="10"/>
        <circle cx="315" cy="375" r="46" fill="#fda4af" opacity="0.32"/><circle cx="460" cy="390" r="38" fill="#67e8f9" opacity="0.28"/>
        <path d="M900,540 Q915,430 965,375 M910,455 Q855,405 820,390" fill="none" stroke="#1e293b" stroke-width="10"/>
        <circle cx="965" cy="375" r="46" fill="#fda4af" opacity="0.32"/><circle cx="820" cy="390" r="38" fill="#67e8f9" opacity="0.28"/>
        ${{personStand(610, 535, 1.15, "#040812", "#67e8f9", "man", 1)}}
        ${{personStand(670, 535, 1.14, "#0f091a", "#fda4af", "woman", -1)}}`;
    }} else if (kind === "origami_birds") {{
      const fx = 280 + pLoc * 680;
      const w1 = Math.sin(t * 7) * 18;
      fg = `<g transform="translate(${{fx.toFixed(1)}},${{(440 - pLoc*45).toFixed(1)}})"><polygon points="-45,0 45,-6 -10,${{(-38+w1).toFixed(1)}}" fill="#fef3c7" opacity="0.92"/><polygon points="-30,0 45,-6 5,18" fill="#fde68a"/></g>
        <g transform="translate(${{(fx-110).toFixed(1)}},${{(485 - pLoc*30).toFixed(1)}}) scale(0.85)"><polygon points="-45,0 45,-6 -10,${{(-38-w1).toFixed(1)}}" fill="#fda4af" opacity="0.92"/><polygon points="-30,0 45,-6 5,18" fill="#fb7185"/></g>
        <path d="${{hillPath(20, 595, 1.2)}}" fill="#08060e"/>`;
    }} else if (kind === "snapping_thread") {{
      const gap = pLoc * 95;
      fg = `<line x1="80" y1="470" x2="${{(615 - gap).toFixed(1)}}" y2="470" stroke="#fbbf24" stroke-width="4"/>
        <line x1="${{(665 + gap).toFixed(1)}}" y1="470" x2="1200" y2="470" stroke="#fb7185" stroke-width="4"/>
        <circle cx="640" cy="470" r="${{(22 + bass*35).toFixed(1)}}" fill="none" stroke="#fda4af" stroke-width="2" opacity="${{(1 - pLoc*0.6).toFixed(2)}}"/>
        <path d="${{hillPath(22, 575, 2.3)}}" fill="#0a0308"/>`;
    }} else if (kind === "sinking_chest") {{
      const sy = 430 + pLoc * 115;
      fg = `<g transform="translate(640,${{sy.toFixed(1)}}) rotate(${{(pLoc*10).toFixed(1)}})">
        <rect x="-78" y="-42" width="156" height="84" rx="10" fill="#1e1b4b" stroke="#fcd34d" stroke-width="2.5"/>
        <line x1="-78" y1="-8" x2="78" y2="-8" stroke="#fcd34d" stroke-width="2"/>
        <circle cx="0" cy="-8" r="10" fill="#fb7185"/>
      </g><rect x="0" y="575" width="1280" height="145" fill="#05030d" opacity="0.85"/>`;
    }} else if (kind === "cracked_mirror") {{
      fg = `<rect x="520" y="310" width="240" height="310" rx="120" fill="rgba(255,255,255,0.08)" stroke="#fda4af" stroke-width="3"/>
        <path d="M640,315 L610,410 L665,470 L595,580 M610,410 L545,445" fill="none" stroke="#ffffff" stroke-width="2" opacity="0.75"/>
        ${{personStand(640, 590, 1.25, "#090207", "#fb7185", "man", 1)}}`;
    }} else if (kind === "lighthouse_storm") {{
      const beam = Math.sin(t * 2.2) * 28;
      bg = `<polygon points="315,345 1280,${{(170+beam*5).toFixed(1)}} 1280,${{(370+beam*5).toFixed(1)}}" fill="#fef08a" opacity="0.16"/>`;
      fg = `<rect x="275" y="355" width="52" height="225" fill="#0f172a"/><polygon points="270,355 332,355 301,320" fill="#fb7185"/>
        <circle cx="301" cy="345" r="14" fill="#fef08a"/>
        <path d="M0,565 Q320,${{(545 + Math.sin(t*5)*14).toFixed(1)}} 640,570 T1280,555 L1280,720 L0,720 Z" fill="#050914" stroke="#7dd3fc" stroke-width="2"/>`;
    }} else if (kind === "crystal_shards") {{
      let sh = "";
      for (let i = 0; i < 12; i++) {{
        const a = t * 0.9 + i * (Math.PI / 6);
        const sx = 640 + Math.cos(a) * (240 + (i%3)*55);
        const sy = 440 + Math.sin(a) * 95;
        sh += `<polygon points="0,-24 18,0 0,24 -18,0" fill="rgba(251,113,133,0.42)" stroke="#fef08a" stroke-width="1.5" transform="translate(${{sx.toFixed(1)}},${{sy.toFixed(1)}}) rotate(${{(t*45+i*30).toFixed(1)}})"/>`;
      }}
      fg = sh + personStand(640, 560, 1.24, "#060208", "#fbbf24", "man", 1) + `<path d="${{hillPath(18, 565, 0.7)}}" fill="#070208"/>`;
    }} else if (kind === "neon_rain_walk") {{
      fg = `<rect x="0" y="545" width="1280" height="175" fill="#06040f"/>
        ${{[180,380,920,1100].map((nx,i)=>`<rect x="${{nx}}" y="370" width="14" height="175" rx="6" fill="${{i%2?'#fb7185':'#38bdf8'}}" opacity="0.55"/>`).join("")}}
        ${{personStand((480 + pLoc*280).toFixed(1), 545, 1.32, "#04030a", "#c084fc", "man", 1)}}`;
    }} else if (kind === "breaking_strings") {{
      let st = "";
      for (let i = 0; i < 6; i++) {{
        const y = 415 + i * 26;
        const vib = Math.sin(t * 28 + i) * (4 + bass * 14);
        st += `<path d="M140,${{y}} Q640,${{(y+vib).toFixed(1)}} 1140,${{y}}" fill="none" stroke="${{i%2?'#fde68a':'#fda4af'}}" stroke-width="2"/>`;
      }}
      fg = st + `<rect x="0" y="585" width="1280" height="135" fill="#08040a"/>`;
    }} else if (kind === "crimson_birds") {{
      bg = `<circle cx="640" cy="390" r="145" fill="#fb7185" opacity="0.22"/><circle cx="640" cy="390" r="95" fill="#fda4af" opacity="0.65"/>`;
      let bd = "";
      for (let i = 0; i < 9; i++) {{
        const bx = 420 + i * 58 + Math.sin(t * 2 + i) * 16;
        const by = 430 - i * 14 - pLoc * 45 + Math.cos(t * 3 + i) * 12;
        bd += `<path d="M${{bx-14}},${{by}} Q${{bx-6}},${{by-10}} ${{bx}},${{by}} Q${{bx+6}},${{by-10}} ${{bx+14}},${{by}}" fill="none" stroke="#090207" stroke-width="3.5" stroke-linecap="round"/>`;
      }}
      fg = bd + `<path d="${{hillPath(20, 580, 1.5)}}" fill="#080206"/>`;
    }} else if (kind === "dissolving_hand") {{
      fg = `<g transform="translate(590,545)">
        <path d="M-30,70 L-10,-30 L25,-75 L35,-70 L12,-22 L52,-65 L60,-58 L24,-10 L65,-38 L72,-30 L28,6 L58,0 L62,10 L18,28 L10,70 Z" fill="rgba(253,164,175,0.28)" stroke="#fda4af" stroke-width="2"/>
      </g><path d="${{hillPath(14, 595, 0.7)}}" fill="#06040d"/>`;
    }} else if (kind === "petal_vortex") {{
      let pv = "";
      for (let i = 0; i < 16; i++) {{
        const a = t * 1.8 + i * 0.42;
        const r = 90 + (i % 4) * 55;
        const px = 640 + Math.cos(a) * r;
        const py = 460 + Math.sin(a) * (r * 0.35);
        pv += `<ellipse cx="${{px.toFixed(1)}}" cy="${{py.toFixed(1)}}" rx="11" ry="5" fill="#fb7185" opacity="0.82" transform="rotate(${{(a*57).toFixed(1)}} ${{px.toFixed(1)}} ${{py.toFixed(1)}})"/>`;
      }}
      fg = pv + personStand(640, 555, 1.25, "#060208", "#fbbf24", "man", 1) + `<path d="${{hillPath(18, 555, 0.2)}}" fill="#070208"/>`;
    }} else if (kind === "constellation") {{
      bg = `<g stroke="rgba(186,230,253,0.45)" stroke-width="1.6" fill="#f8fafc">
        <line x1="280" y1="360" x2="450" y2="300"/><line x1="450" y1="300" x2="640" y2="375"/><line x1="640" y1="375" x2="830" y2="290"/><line x1="830" y1="290" x2="1000" y2="365"/>
        <circle cx="280" cy="360" r="4"/><circle cx="450" cy="300" r="5"/><circle cx="640" cy="375" r="6"/><circle cx="830" cy="290" r="5"/><circle cx="1000" cy="365" r="4"/>
      </g>`;
      fg = `<path d="${{hillPath(22, 565, 1.9)}}" fill="#030612"/>`;
    }} else if (kind === "paper_plane") {{
      const px = 220 + pLoc * 840;
      const py = 460 - Math.sin(pLoc * Math.PI) * 90;
      fg = `<path d="M180,470 Q${{px.toFixed(1)}},${{(py+25).toFixed(1)}} ${{px.toFixed(1)}},${{py.toFixed(1)}}" fill="none" stroke="rgba(147,197,253,0.35)" stroke-width="2" stroke-dasharray="8 8"/>
        <polygon points="${{px}},${{py}} ${{px-64}},${{py-12}} ${{px-42}},${{py+18}}" fill="#e2e8f0" opacity="0.95" transform="rotate(-8 ${{px}} ${{py}})"/>
        <path d="${{hillPath(20, 575, 0.4)}}" fill="#030714"/>`;
    }} else if (kind === "last_lantern") {{
      const ly = 510 - pLoc * 240;
      fg = `<path d="${{hillPath(24, 560, 0.8)}}" fill="#050814"/>
        <circle cx="640" cy="${{ly.toFixed(1)}}" r="55" fill="#fb923c" opacity="0.24"/>
        <path d="M622,${{(ly-24).toFixed(1)}} Q640,${{(ly-32).toFixed(1)}} 658,${{(ly-24).toFixed(1)}} L652,${{(ly+18).toFixed(1)}} L628,${{(ly+18).toFixed(1)}} Z" fill="#fb923c"/>
        <circle cx="640" cy="${{(ly+10).toFixed(1)}}" r="9" fill="#fef08a"/>`;
    }} else {{
      // star_finale
      bg = `<circle cx="640" cy="480" r="140" fill="#93c5fd" opacity="0.10"/>`;
      fg = `<path d="${{hillPath(18, 565, 2.2)}}" fill="#030510"/>`;
    }}

    bgSvg.innerHTML = bg;
    fgSvg.innerHTML = fg;
  }}

  // ---------------- Canvas2D Deterministic Rain + Dust + Audio Bars ----------------
  const DUST = Array.from({{length: 70}}, (_, i) => ({{ x0: (i*173.3)%W, y0: (i*91.7)%H, r: 1+(i%4)*0.8, vx: ((i%7)-3)*6, vy: -12-(i%5)*5, ph: i*0.51 }}));
  const RAIN = Array.from({{length: 80}}, (_, i) => ({{ x0: (i*149.1)%W, y0: (i*83.9)%H, len: 16+(i%5)*5, sp: 470+(i%6)*80 }}));

  window.renderFrame = function(frameIdx) {{
    const t = frameIdx / FPS;
    const [rms, bass, mid] = getEnv(t);

    let scIdx = 0;
    for (let i = 0; i < SCENES.length; i++) {{
      if (t >= SCENES[i].start) scIdx = i;
    }}
    const sc = SCENES[scIdx];
    const scDur = Math.max(0.5, sc.end - sc.start);
    const pLoc = clamp((t - sc.start) / scDur, 0, 1);

    // Smoothly blend shader palette across scene cuts (0.45s transition)
    let blend = 0;
    if (scIdx < SCENES.length - 1) blend = smoothstep(sc.end - 0.45, sc.end, t);
    const palA = PALETTES[sc.pal];
    const palB = PALETTES[SCENES[Math.min(scIdx + 1, SCENES.length - 1)].pal];
    const c1 = [0,1,2].map(k => lerp(palA[0][k], palB[0][k], blend));
    const c2 = [0,1,2].map(k => lerp(palA[1][k], palB[1][k], blend));
    const acc = [0,1,2].map(k => lerp(palA[2][k], palB[2][k], blend));
    const storm = lerp(palA[3], palB[3], blend);

    gl.uniform1f(uTime, t);
    gl.uniform1f(uEn, rms);
    gl.uniform1f(uBs, bass);
    gl.uniform3fv(uC1, c1);
    gl.uniform3fv(uC2, c2);
    gl.uniform3fv(uAc, acc);
    gl.uniform1f(uSt, storm);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);

    // Draw unique SVG background & foreground characters for this lyric scene
    drawSceneLayers(sc, pLoc, t, bass, rms);

    // Dynamic 3D depth camera sway on Foreground SVG
    const camZ = (bass * 24 + Math.sin(t * 0.7) * 10).toFixed(1);
    const camRy = (Math.cos(t * 0.4) * 2.4).toFixed(2);
    fgSvg.style.transform = `translateZ(${{camZ}}px) rotateY(${{camRy}}deg)`;

    // ---------------- 3D BEHIND-CHARACTER TYPOGRAPHY (Photo-2 aesthetic, NO BOX!) ----------------
    const fnt = FONTS[sc.font % FONTS.length];
    const tStart = (sc.textStart !== undefined) ? sc.textStart : sc.start;
    const tEnd   = (sc.textEnd   !== undefined) ? sc.textEnd   : sc.end;
    if (sc.main && t >= tStart && t <= tEnd) {{
      const enter = smoothstep(0.0, 0.28, t - tStart);
      const exit  = 1 - smoothstep(tEnd - 0.25, tEnd, t);
      const lOp = enter * exit;
      const tiltY = Math.sin(t * 0.9 + sc.id) * 6.5;
      const tiltX = (1 - enter) * 18 + Math.cos(t * 0.6) * 2.5;
      const zPush = -35 + enter * 35 + bass * 18;

      lyrMain.textContent = sc.main;
      lyrMain.style.fontFamily = fnt.mainFont;
      lyrMain.style.fontStyle = fnt.mainStyle;
      lyrMain.style.fontWeight = fnt.weight;
      // Scale long lines so they stay razor clean inside margins
      lyrMain.style.fontSize = sc.main.length > 26 ? "56px" : (sc.main.length > 18 ? "64px" : "78px");
      lyrMain.style.backgroundImage = `linear-gradient(115deg, ${{fnt.grad[0]}} 12%, ${{fnt.grad[1]}} 52%, ${{fnt.grad[2]}} 92%)`;
      lyrMain.style.filter = `drop-shadow(0 10px 26px ${{fnt.glow}}) drop-shadow(0 2px 6px rgba(0,0,0,0.45))`;

      if (sc.sub) {{
        lyrSub.style.display = "block";
        lyrSub.textContent = sc.sub;
        lyrSub.style.fontFamily = fnt.subFont;
        lyrSub.style.color = fnt.grad[0];
        lyrSub.style.textShadow = `0 2px 12px rgba(2,4,12,0.88), 0 0 22px ${{fnt.glow}}`;
      }} else {{
        lyrSub.style.display = "none";
      }}
      lyrLine.style.background = `linear-gradient(90deg, transparent, ${{fnt.grad[2]}}, ${{fnt.grad[1]}}, transparent)`;
      lyrLine.style.width = `${{(80 + pLoc * 180).toFixed(0)}}px`;

      lyrBlock.style.opacity = lOp.toFixed(3);
      lyrBlock.style.transform = `translateZ(${{zPush.toFixed(1)}}px) rotateY(${{tiltY.toFixed(2)}}deg) rotateX(${{tiltX.toFixed(2)}}deg)`;
    }} else {{
      lyrBlock.style.opacity = "0";
    }}

    // ---------------- Canvas2D Rain, Dust & Minimal Frequency Bars ----------------
    ctx.clearRect(0, 0, W, H);
    if (sc.pal === "indigo_rain" || sc.pal === "silver_frost" || sc.pal === "crimson_storm") {{
      ctx.strokeStyle = "rgba(186,230,253,0.28)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      for (const r of RAIN) {{
        const x = ((r.x0 - t*42)%W + W)%W;
        const y = (r.y0 + t*r.sp) % (H - 80);
        ctx.moveTo(x, y); ctx.lineTo(x - 3, y + r.len);
      }}
      ctx.stroke();
    }}
    for (const d of DUST) {{
      const x = ((d.x0 + t*d.vx + Math.sin(t + d.ph)*16)%W + W)%W;
      const y = ((d.y0 + t*d.vy)%H + H)%H;
      const al = 0.22 + 0.3*(0.5+0.5*Math.sin(t*2+d.ph)) + rms*0.2;
      ctx.fillStyle = `rgba(255,255,255,${{clamp(al,0,0.75).toFixed(2)}})`;
      ctx.beginPath(); ctx.arc(x, y, d.r, 0, Math.PI*2); ctx.fill();
    }}
    // Minimal delicate baseline frequency dots/bars along bottom bar
    const nB = 44, bw = 4, gap = 7, sx = (W - nB*(bw+gap))*0.5;
    for (let i = 0; i < nB; i++) {{
      const distC = Math.abs(i - (nB-1)*0.5) / (nB*0.5);
      const bh = (4 + (mid*26 + bass*16) * (0.45 + 0.55*Math.sin(t*7 + i*0.45))) * (1 - distC*0.7);
      ctx.fillStyle = "rgba(255,255,255,0.22)";
      ctx.fillRect(sx + i*(bw+gap), H - 36 - bh, bw, bh);
    }}

    progLine.style.width = ((t / DURATION) * 100).toFixed(2) + "%";
    const vis = smoothstep(0.0, 1.3, t) * (1 - smoothstep(DURATION - 2.0, DURATION, t));
    fadeVeil.style.opacity = (1 - vis).toFixed(3);
  }};
}})();
</script>
</body>
</html>
"""


def launch_chrome_page(html_path: Path):
    """Launch headless Chrome with SwiftShader WebGL2 support."""
    pw = sync_playwright().start()
    browser = pw.chromium.launch(
        executable_path=CHROME_BIN,
        headless=True,
        args=[
            "--no-sandbox",
            "--use-gl=angle",
            "--use-angle=swiftshader-webgl",
            "--enable-webgl",
            "--enable-unsafe-swiftshader",
            "--ignore-gpu-blocklist",
            "--disable-dev-shm-usage",
        ],
    )
    page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
    page.goto(f"file://{html_path}", wait_until="load")
    cdp = page.context.new_cdp_session(page)
    return pw, browser, page, cdp


def render_preview(html_path: Path) -> Path:
    """Render 9 diverse per-line synced scenes into a 3x3 contact sheet for inspection."""
    sample_times = [6.0, 32.5, 38.8, 50.0, 66.2, 79.0, 110.0, 125.0, 191.5]
    pw, browser, page, cdp = launch_chrome_page(html_path)
    tiles = []
    try:
        for idx, t in enumerate(sample_times):
            frame_idx = int(round(t * FPS))
            page.evaluate(f"window.renderFrame({frame_idx})")
            shot = cdp.send("Page.captureScreenshot", {"format": "png"})
            tile_path = WORK_DIR / f"v2_tile_{idx}.png"
            tile_path.write_bytes(base64.b64decode(shot["data"]))
            tiles.append((t, tile_path))
    finally:
        browser.close()
        pw.stop()

    tw, th = 640, 360
    grid = Image.new("RGB", (tw * 3, th * 3), (4, 6, 12))
    draw = ImageDraw.Draw(grid)
    for idx, (t, p) in enumerate(tiles):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        gx, gy = (idx % 3) * tw, (idx // 3) * th
        grid.paste(im, (gx, gy))
        draw.rectangle([gx + 8, gy + 8, gx + 100, gy + 30], fill=(0, 0, 0))
        draw.text((gx + 14, gy + 13), f"t={t:.1f}s", fill=(250, 204, 21))
    out_grid = WORK_DIR / "preview_aaj_bhi_v2_9scenes.jpg"
    grid.save(out_grid, quality=92)
    return out_grid


def render_worker(args: tuple[int, int, int, str, str]) -> str:
    """Render frames [start_f, end_f) to H.264 MP4 segment via FFmpeg image2pipe."""
    worker_id, start_f, end_f, html_str_path, seg_path = args
    ff_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        seg_path,
    ]
    ff = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    pw, browser, page, cdp = launch_chrome_page(Path(html_str_path))
    try:
        t0 = time.time()
        total = end_f - start_f
        for idx, f in enumerate(range(start_f, end_f)):
            page.evaluate(f"window.renderFrame({f})")
            shot = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 93})
            ff.stdin.write(base64.b64decode(shot["data"]))
            if (idx + 1) % 300 == 0:
                rate = (idx + 1) / max(0.1, time.time() - t0)
                print(f"[Worker {worker_id}] {idx + 1}/{total} frames ({rate:.1f} fps)", flush=True)
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError(f"Worker {worker_id} ffmpeg failed")
    finally:
        browser.close()
        pw.stop()
    return seg_path


def render_full(html_path: Path, output_mp4: Path, workers: int = 4) -> None:
    """Render all 5712 frames across parallel Chrome workers and mux 238.00s audio."""
    seg_dir = WORK_DIR / "segments_v2"
    if seg_dir.exists():
        shutil.rmtree(seg_dir)
    seg_dir.mkdir(parents=True, exist_ok=True)

    chunk = math.ceil(TOTAL_FRAMES / workers)
    jobs = []
    for w in range(workers):
        sf, ef = w * chunk, min(TOTAL_FRAMES, (w + 1) * chunk)
        if sf < ef:
            jobs.append((w, sf, ef, str(html_path), str(seg_dir / f"seg_{w:02d}.mp4")))

    t0 = time.time()
    print(f"Starting v2 44-scene full render: {TOTAL_FRAMES} frames @ {FPS}fps across {len(jobs)} workers...", flush=True)
    ctx = mp.get_context("spawn")
    with ctx.Pool(len(jobs)) as pool:
        segs = pool.map(render_worker, jobs)

    concat_list = seg_dir / "concat.txt"
    with open(concat_list, "w") as f:
        for s in segs:
            f.write(f"file '{s}'\n")

    print(f"Segments finished in {time.time() - t0:.1f}s. Muxing audio...", flush=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-i", str(AUDIO_TRIMMED),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart",
            str(output_mp4),
        ],
        check=True,
    )
    print(f"DONE -> {output_mp4} ({time.time() - t0:.1f}s total)", flush=True)


def make_verify_grid(mp4_path: Path, out_grid: Path) -> None:
    """Extract 12 frames across final MP4 into a 4x3 verification sheet."""
    times = [4, 33, 44, 52, 66, 75, 110, 128, 166, 188, 205, 233]
    tw, th = 480, 270
    grid = Image.new("RGB", (tw * 4, th * 3), (4, 6, 12))
    draw = ImageDraw.Draw(grid)
    for idx, t in enumerate(times):
        tmp_png = WORK_DIR / f"vv2_{idx:02d}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(mp4_path), "-vframes", "1", str(tmp_png)], check=True)
        im = Image.open(tmp_png).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        gx, gy = (idx % 4) * tw, (idx // 4) * th
        grid.paste(im, (gx, gy))
        draw.rectangle([gx + 6, gy + 6, gx + 88, gy + 26], fill=(0, 0, 0))
        draw.text((gx + 10, gy + 10), f"{t}s", fill=(250, 204, 21))
    grid.save(out_grid, quality=90)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    if args.verify:
        make_verify_grid(args.output, WORK_DIR / "verify_aaj_bhi_v2_final.jpg")
        return 0

    env = json.loads(AUDIO_ENV_JSON.read_text())
    html_path = WORK_DIR / "aaj_bhi_stage_v2.html"
    html_path.write_text(build_stage_html(SCENES, FONT_STYLES, PALETTES, env), encoding="utf-8")

    if args.preview:
        grid = render_preview(html_path)
        print("Preview grid:", grid)
        return 0

    render_full(html_path, args.output, workers=args.workers)
    make_verify_grid(args.output, WORK_DIR / "verify_aaj_bhi_v2_final.jpg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
