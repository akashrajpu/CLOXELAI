#!/usr/bin/env python3
"""High-Craft 1080x1920 Reels Commercial Engine for the 'Z' All-in-One Super App.

Combines WebGL2 vibrant gradient shaders matching the uploaded app logo,
3D CSS titanium iPhone hardware mockup with 8 real-time animated app UI screens
(Search & Chat, Reels Scroll, Any Movie Streaming, India Trending Feed, Study Hub,
Creator Channel Growth, Hero Logo Reveal & CTA), kinetic SaaS typography,
and synced English commercial voiceover + upbeat music + transition SFX.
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
LOGO_PATH = Path(
    "/Users/mrakash/.gemini/antigravity/brain/5f8dd979-890e-459f-be50-1b375fed88e9/.user_uploaded/media_1798122785804_82d5aac8.jpg"
)
WORK_DIR = Path(
    "/Users/mrakash/.gemini/antigravity/brain/5f8dd979-890e-459f-be50-1b375fed88e9/scratch/z_app_ad"
)
TIMELINE_JSON = WORK_DIR / "ad_timeline.json"
ENV_JSON = WORK_DIR / "ad_env_30fps.json"
MASTER_AUDIO = WORK_DIR / "master_ad_audio.mp3"
DEFAULT_OUTPUT = Path("/Users/mrakash/Desktop/CATELL/z_super_app_reels_ad.mp4")

WIDTH = 1080
HEIGHT = 1920
FPS = 30


def load_logo_data_uri() -> str:
    raw = LOGO_PATH.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def build_ad_html(timeline: list[dict], env: list[list[float]], logo_uri: str) -> str:
    """Construct self-contained 1080x1920 Apple/Reels-style 3D commercial HTML stage."""
    total_dur = float(timeline[-1]["end"])
    tl_json = json.dumps(timeline, ensure_ascii=False)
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
    background: #0a0414;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Avenir Next", "Segoe UI", sans-serif;
    color: #ffffff;
    user-select: none;
  }}

  /* Z=1: Fullscreen WebGL2 Liquid Gradient Backdrop */
  #gl-bg {{
    position: fixed;
    inset: 0;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    z-index: 1;
  }}

  /* Z=2: Canvas2D Floating Bokeh & Energy Sparks */
  #fx-canvas {{
    position: fixed;
    inset: 0;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    z-index: 2;
    pointer-events: none;
  }}

  /* Z=3: Top Kinetic Ad Headline Zone (Clean Reels Ad Copy) */
  #top-copy {{
    position: fixed;
    top: 118px;
    left: 68px;
    right: 68px;
    text-align: center;
    z-index: 5;
    pointer-events: none;
  }}
  #kicker-pill {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 10px 24px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.34);
    backdrop-filter: blur(12px);
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #fff;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
  }}
  #kicker-dot {{
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #fde047;
    box-shadow: 0 0 12px #fde047;
  }}
  #headline-text {{
    margin-top: 22px;
    font-size: 82px;
    font-weight: 900;
    line-height: 1.04;
    letter-spacing: -0.025em;
    text-shadow: 0 14px 36px rgba(10, 4, 24, 0.45);
  }}

  /* Z=4: Hero Logo Stage (Scenes 0 & 7) */
  #logo-hero {{
    position: fixed;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding-top: 140px;
    z-index: 6;
    pointer-events: none;
    perspective: 1200px;
    opacity: 0;
  }}
  .logo-ring {{
    position: absolute;
    width: 520px;
    height: 520px;
    border-radius: 50%;
    border: 2px dashed rgba(255, 255, 255, 0.35);
    box-shadow: 0 0 60px rgba(236, 0, 140, 0.45);
  }}
  .logo-ring-outer {{
    position: absolute;
    width: 660px;
    height: 660px;
    border-radius: 50%;
    border: 1.5px solid rgba(253, 224, 71, 0.28);
  }}
  .logo-squircle {{
    width: 360px;
    height: 360px;
    border-radius: 86px;
    overflow: hidden;
    border: 4px solid rgba(255, 255, 255, 0.72);
    box-shadow: 0 36px 90px rgba(0, 0, 0, 0.55), 0 0 80px rgba(255, 140, 26, 0.55);
    transform-style: preserve-3d;
  }}
  .logo-squircle img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}
  .feature-chips {{
    margin-top: 64px;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 14px;
    max-width: 860px;
  }}
  .f-chip {{
    padding: 13px 26px;
    border-radius: 999px;
    background: rgba(15, 10, 28, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.28);
    backdrop-filter: blur(10px);
    font-size: 26px;
    font-weight: 700;
    letter-spacing: 0.04em;
  }}
  #cta-pill {{
    margin-top: 42px;
    padding: 22px 58px;
    border-radius: 999px;
    background: linear-gradient(120deg, #fde047, #ffffff 55%, #fbcfe8);
    color: #160624;
    font-size: 34px;
    font-weight: 900;
    letter-spacing: 0.08em;
    box-shadow: 0 20px 50px rgba(253, 224, 71, 0.45);
  }}

  /* Z=4: 3D Floating Titanium Phone Mockup (Scenes 1..6) */
  #phone-stage {{
    position: fixed;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    padding-top: 210px;
    perspective: 1400px;
    z-index: 6;
    pointer-events: none;
    opacity: 0;
  }}
  #phone-3d {{
    position: relative;
    width: 530px;
    height: 1080px;
    border-radius: 72px;
    padding: 18px;
    background: linear-gradient(145deg, #f8fafc 0%, #94a3b8 38%, #334155 75%, #cbd5e1 100%);
    box-shadow:
      0 50px 120px rgba(5, 2, 16, 0.72),
      0 0 80px rgba(236, 0, 140, 0.35),
      inset 0 0 0 2px rgba(255, 255, 255, 0.65);
    transform-style: preserve-3d;
  }}
  #phone-screen {{
    position: relative;
    width: 100%;
    height: 100%;
    border-radius: 56px;
    overflow: hidden;
    background: #0b0d17;
    border: 3px solid #02040a;
    display: flex;
    flex-direction: column;
  }}
  .dynamic-island {{
    position: absolute;
    top: 16px;
    left: 50%;
    transform: translateX(-50%);
    width: 148px;
    height: 38px;
    border-radius: 999px;
    background: #020307;
    z-index: 20;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    padding-right: 14px;
  }}
  .cam-lens {{
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: radial-gradient(circle, #38bdf8 0%, #0f172a 70%);
  }}

  /* App Top Header Bar inside Phone */
  .app-topbar {{
    padding: 68px 24px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(15, 20, 36, 0.85);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  }}
  .mini-logo {{
    width: 42px;
    height: 42px;
    border-radius: 12px;
    overflow: hidden;
    border: 1.5px solid rgba(255, 255, 255, 0.5);
  }}
  .mini-logo img {{ width: 100%; height: 100%; object-fit: cover; }}
  .app-tab-title {{ font-size: 23px; font-weight: 800; letter-spacing: 0.02em; }}
  .live-badge {{
    padding: 6px 14px;
    border-radius: 999px;
    background: linear-gradient(90deg, #f97316, #ec4899);
    font-size: 15px;
    font-weight: 800;
  }}

  /* Dynamic Phone Screen Body */
  #app-body {{
    position: relative;
    flex: 1;
    overflow: hidden;
    padding: 20px 22px;
  }}

  /* Floating 3D Popout Callout Cards around Phone */
  #pop-left, #pop-right {{
    position: absolute;
    padding: 16px 26px;
    border-radius: 24px;
    background: rgba(15, 10, 30, 0.72);
    border: 1.5px solid rgba(255, 255, 255, 0.32);
    backdrop-filter: blur(14px);
    box-shadow: 0 22px 45px rgba(0, 0, 0, 0.45);
    font-size: 24px;
    font-weight: 800;
    white-space: nowrap;
    z-index: 9;
  }}
  #pop-left {{ left: 38px; top: 760px; }}
  #pop-right {{ right: 38px; top: 1220px; }}

  /* UI Cards inside Screen */
  .ui-search {{
    padding: 16px 20px;
    border-radius: 18px;
    background: rgba(255, 255, 255, 0.09);
    border: 1px solid rgba(255, 255, 255, 0.16);
    font-size: 21px;
    color: #e2e8f0;
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .ui-row {{
    margin-top: 14px;
    padding: 16px;
    border-radius: 20px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.10);
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .avatar {{
    width: 54px;
    height: 54px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    font-size: 22px;
    color: #fff;
    flex-shrink: 0;
  }}
  .chat-bubble-in {{
    margin-top: 14px;
    max-width: 82%;
    padding: 16px 20px;
    border-radius: 22px 22px 22px 6px;
    background: #1e293b;
    font-size: 20px;
    line-height: 1.35;
  }}
  .chat-bubble-out {{
    margin-top: 14px;
    margin-left: auto;
    max-width: 82%;
    padding: 16px 20px;
    border-radius: 22px 22px 6px 22px;
    background: linear-gradient(120deg, #ec4899, #8b5cf6);
    font-size: 20px;
    font-weight: 600;
    line-height: 1.35;
  }}
  .prog-track {{
    height: 14px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.12);
    overflow: hidden;
    margin-top: 10px;
  }}
  .prog-fill {{
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #38bdf8, #a855f7, #f43f5e);
  }}

  /* Z=8: Crisp Kinetic Bottom Voice Caption */
  #caption-wrap {{
    position: fixed;
    left: 60px;
    right: 60px;
    bottom: 84px;
    display: flex;
    justify-content: center;
    z-index: 12;
    pointer-events: none;
  }}
  #caption-pill {{
    padding: 16px 34px;
    border-radius: 24px;
    background: rgba(8, 5, 18, 0.72);
    border: 1px solid rgba(255, 255, 255, 0.22);
    backdrop-filter: blur(12px);
    font-size: 32px;
    font-weight: 700;
    text-align: center;
    line-height: 1.28;
    color: #ffffff;
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.45);
  }}
  #progress-bar {{
    position: fixed;
    left: 0;
    bottom: 0;
    height: 8px;
    width: 0%;
    background: linear-gradient(90deg, #fbbf24, #ec4899, #8b5cf6);
    z-index: 15;
  }}
</style>
</head>
<body>
  <canvas id="gl-bg" width="{WIDTH}" height="{HEIGHT}"></canvas>
  <canvas id="fx-canvas" width="{WIDTH}" height="{HEIGHT}"></canvas>

  <div id="top-copy">
    <div id="kicker-pill"><span id="kicker-dot"></span><span id="kicker-txt">ONE SUPER APP</span></div>
    <div id="headline-text">Everything.<br/>In One Place.</div>
  </div>

  <!-- Hero Logo Stage (Scenes 0 & 7) -->
  <div id="logo-hero">
    <div class="logo-ring-outer" id="ring-outer"></div>
    <div class="logo-ring" id="ring-inner"></div>
    <div class="logo-squircle" id="logo-box">
      <img src="{logo_uri}" alt="App Logo" />
    </div>
    <div class="feature-chips" id="feature-chips">
      <div class="f-chip">💬 Search &amp; Chat</div>
      <div class="f-chip">🎞️ Endless Reels</div>
      <div class="f-chip">🎬 Any Movie</div>
      <div class="f-chip">🇮🇳 India Trends</div>
      <div class="f-chip">📚 Study Hub</div>
      <div class="f-chip">🚀 Grow Followers</div>
    </div>
    <div id="cta-pill">DOWNLOAD NOW</div>
  </div>

  <!-- 3D Floating Titanium Phone Stage (Scenes 1..6) -->
  <div id="phone-stage">
    <div id="pop-left"></div>
    <div id="pop-right"></div>
    <div id="phone-3d">
      <div id="phone-screen">
        <div class="dynamic-island"><div class="cam-lens"></div></div>
        <div class="app-topbar">
          <div style="display:flex;align-items:center;gap:12px">
            <div class="mini-logo"><img src="{logo_uri}" alt="Z" /></div>
            <div class="app-tab-title" id="phone-tab-title">Messages</div>
          </div>
          <div class="live-badge" id="phone-badge">LIVE</div>
        </div>
        <div id="app-body"></div>
      </div>
    </div>
  </div>

  <div id="caption-wrap">
    <div id="caption-pill"></div>
  </div>
  <div id="progress-bar"></div>

<script>
(() => {{
  const W = {WIDTH}, H = {HEIGHT}, FPS = {FPS}, DURATION = {total_dur};
  const TIMELINE = {tl_json};
  const AUDIO_ENV = {env_json};

  // ---------------- WebGL2 Logo-Matched Fluid Gradient Shader ----------------
  const gl = document.getElementById("gl-bg").getContext("webgl2", {{ antialias: false, preserveDrawingBuffer: true }});
  const vs = `#version 300 es
    in vec2 pos; void main(){{ gl_Position = vec4(pos,0.0,1.0); }}`;
  const fs = `#version 300 es
    precision highp float;
    uniform float u_time;
    uniform float u_bass;
    uniform vec3 u_c1;
    uniform vec3 u_c2;
    uniform vec3 u_c3;
    out vec4 outColor;
    float hash(vec2 p){{ p = fract(p*vec2(127.1,311.7)); p += dot(p,p+34.5); return fract(p.x*p.y); }}
    float noise(vec2 p){{
      vec2 i=floor(p), f=fract(p), u=f*f*(3.0-2.0*f);
      return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x),u.y);
    }}
    void main(){{
      vec2 uv = gl_FragCoord.xy / vec2({WIDTH}.0, {HEIGHT}.0);
      vec2 p = (gl_FragCoord.xy - 0.5*vec2({WIDTH}.0,{HEIGHT}.0)) / {WIDTH}.0;
      float n = noise(p*3.0 + vec2(u_time*0.25, -u_time*0.18));
      vec3 base = mix(u_c1, u_c2, smoothstep(0.0, 0.72, uv.y + (n-0.5)*0.22));
      base = mix(base, u_c3, smoothstep(0.28, 1.0, uv.x*0.75 + uv.y*0.45 + (n-0.5)*0.18));
      float dGlow = length(p - vec2(sin(u_time*0.6)*0.14, 0.08));
      base += vec3(1.0, 0.65, 0.85) * exp(-dGlow*2.4) * (0.16 + u_bass*0.22);
      outColor = vec4(base, 1.0);
    }}`;
  function cs(t,s){{ const x=gl.createShader(t); gl.shaderSource(x,s); gl.compileShader(x); return x; }}
  const pr = gl.createProgram();
  gl.attachShader(pr, cs(gl.VERTEX_SHADER, vs));
  gl.attachShader(pr, cs(gl.FRAGMENT_SHADER, fs));
  gl.linkProgram(pr); gl.useProgram(pr);
  const qb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, qb);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,1,-1,-1,1,1,1]), gl.STATIC_DRAW);
  const pL = gl.getAttribLocation(pr, "pos"); gl.enableVertexAttribArray(pL); gl.vertexAttribPointer(pL,2,gl.FLOAT,false,0,0);
  const uT=gl.getUniformLocation(pr,"u_time"), uB=gl.getUniformLocation(pr,"u_bass"),
        u1=gl.getUniformLocation(pr,"u_c1"), u2=gl.getUniformLocation(pr,"u_c2"), u3=gl.getUniformLocation(pr,"u_c3");

  // Vibrant gradients inspired by uploaded Z logo (#ff9214 -> #ec008c -> #6a00f4)
  const PAL = {{
    hook:    [[0.96,0.48,0.08], [0.88,0.06,0.52], [0.38,0.08,0.88]],
    chat:    [[0.12,0.08,0.34], [0.46,0.08,0.78], [0.92,0.16,0.56]],
    reels:   [[0.92,0.22,0.12], [0.90,0.04,0.48], [0.48,0.04,0.84]],
    movies:  [[0.08,0.04,0.18], [0.42,0.05,0.28], [0.90,0.38,0.12]],
    india:   [[0.94,0.42,0.08], [0.68,0.06,0.54], [0.06,0.38,0.52]],
    study:   [[0.08,0.14,0.44], [0.34,0.12,0.78], [0.92,0.22,0.52]],
    creator: [[0.56,0.06,0.82], [0.92,0.12,0.48], [0.98,0.58,0.10]],
    finale:  [[0.96,0.48,0.08], [0.88,0.06,0.52], [0.42,0.08,0.90]],
  }};

  const fx = document.getElementById("fx-canvas");
  const ctx = fx.getContext("2d");
  const ORBS = Array.from({{length: 36}}, (_, i) => ({{
    x0: (i*197)%W, y0: (i*139)%H, r: 4+(i%5)*5, vy: -30-(i%4)*18, ph: i*0.6
  }}));

  const kickerTxt = document.getElementById("kicker-txt");
  const headlineEl = document.getElementById("headline-text");
  const logoHero = document.getElementById("logo-hero");
  const logoBox = document.getElementById("logo-box");
  const ringIn = document.getElementById("ring-inner");
  const ringOut = document.getElementById("ring-outer");
  const chipsEl = document.getElementById("feature-chips");
  const ctaPill = document.getElementById("cta-pill");
  const phoneStage = document.getElementById("phone-stage");
  const phone3d = document.getElementById("phone-3d");
  const phoneTabTitle = document.getElementById("phone-tab-title");
  const phoneBadge = document.getElementById("phone-badge");
  const appBody = document.getElementById("app-body");
  const popL = document.getElementById("pop-left");
  const popR = document.getElementById("pop-right");
  const capPill = document.getElementById("caption-pill");
  const progBar = document.getElementById("progress-bar");

  function clamp(v,a,b){{ return Math.max(a,Math.min(b,v)); }}
  function lerp(a,b,t){{ return a+(b-a)*t; }}
  function smoothstep(e0,e1,x){{ const t=clamp((x-e0)/(e1-e0),0,1); return t*t*(3-2*t); }}
  function envAt(t){{ return AUDIO_ENV[clamp(Math.floor(t*FPS),0,AUDIO_ENV.length-1)] || [0.2,0.2,0.2]; }}

  function buildPhoneScreen(key, p, t, bass) {{
    if (key === "chat") {{
      phoneTabTitle.textContent = "Friends & Chat";
      phoneBadge.textContent = "ONLINE";
      popL.textContent = "🔍 Instant Friend Search";
      popR.textContent = "🎙️ HD Voice & Chat";
      const typed = "Aarav Sharma".slice(0, Math.max(1, Math.floor(p * 18)));
      const msg1Op = smoothstep(0.18, 0.32, p);
      const msg2Op = smoothstep(0.45, 0.60, p);
      const msg3Op = smoothstep(0.70, 0.84, p);
      return `
        <div class="ui-search"><span>🔍</span><span style="color:#fff;font-weight:700">${{typed}}<span style="opacity:${{Math.floor(t*3)%2}}">|</span></span></div>
        <div class="ui-row" style="border-color:rgba(56,189,248,0.45);background:rgba(56,189,248,0.12)">
          <div class="avatar" style="background:linear-gradient(135deg,#38bdf8,#6366f1)">AS</div>
          <div style="flex:1">
            <div style="font-size:22px;font-weight:800">Aarav Sharma <span style="color:#4ade80;font-size:15px">● Online</span></div>
            <div style="font-size:16px;color:#94a3b8">@aarav_official • Best Friend</div>
          </div>
          <div style="padding:10px 18px;border-radius:999px;background:#ec4899;font-size:16px;font-weight:800">Chat</div>
        </div>
        <div style="margin-top:20px;display:flex;flex-direction:column">
          <div class="chat-bubble-in" style="opacity:${{msg1Op.toFixed(2)}}">Hey! Did you check the new trending reel in India? 🔥</div>
          <div class="chat-bubble-out" style="opacity:${{msg2Op.toFixed(2)}}">Just saw it! Want to watch that sci-fi movie together tonight? 🎬</div>
          <div class="chat-bubble-in" style="opacity:${{msg3Op.toFixed(2)}}">100%! Hopping on live voice right here 🎙️</div>
        </div>
        <div style="margin-top:28px;padding:18px;border-radius:22px;background:rgba(255,255,255,0.06);display:flex;align-items:center;gap:14px">
          <div style="width:42px;height:42px;border-radius:50%;background:#22c55e;display:flex;align-items:center;justify-content:center;font-size:20px">📞</div>
          <div style="flex:1">
            <div style="font-size:18px;font-weight:700">Live Audio Room</div>
            <div style="display:flex;gap:5px;margin-top:8px;align-items:flex-end;height:28px">
              ${{Array.from({{length:18}},(_,i)=>`<div style="width:6px;height:${{(8+Math.abs(Math.sin(t*10+i))*18*(0.5+bass)).toFixed(0)}}px;border-radius:3px;background:#4ade80"></div>`).join("")}}
            </div>
          </div>
        </div>`;
    }}
    if (key === "reels") {{
      phoneTabTitle.textContent = "Reels";
      phoneBadge.textContent = "FOR YOU";
      popL.textContent = "⚡ Smooth Swipe Feed";
      popR.textContent = "❤️ 48.9K Likes";
      const scrollY = -(p * 520);
      const likes = (12.4 + p * 36.5).toFixed(1);
      return `
        <div style="transform:translateY(${{scrollY.toFixed(1)}}px);display:flex;flex-direction:column;gap:22px">
          <div style="height:560px;border-radius:30px;padding:28px;background:linear-gradient(155deg,#f97316,#ec4899 55%,#4f46e5);display:flex;flex-direction:column;justify-content:space-between;position:relative">
            <div style="font-size:20px;font-weight:800">@neha_creates • Original Vibe</div>
            <div style="text-align:center;font-size:104px">💃✨</div>
            <div>
              <div style="font-size:26px;font-weight:900">Golden Hour Transitions</div>
              <div style="font-size:18px;opacity:0.88;margin-top:6px">#Reels #ViralIndia #CreatorLife</div>
            </div>
          </div>
          <div style="height:560px;border-radius:30px;padding:28px;background:linear-gradient(155deg,#06b6d4,#6366f1 55%,#ec4899);display:flex;flex-direction:column;justify-content:space-between">
            <div style="font-size:20px;font-weight:800">@rohan_moto • Mountain Ride</div>
            <div style="text-align:center;font-size:104px">🏍️💨</div>
            <div>
              <div style="font-size:26px;font-weight:900">Ladakh Sunrise Run 4K</div>
              <div style="font-size:18px;opacity:0.88;margin-top:6px">#TravelIndia #Reels</div>
            </div>
          </div>
          <div style="height:560px;border-radius:30px;padding:28px;background:linear-gradient(155deg,#a855f7,#f43f5e 60%,#fbbf24);display:flex;flex-direction:column;justify-content:space-between">
            <div style="font-size:20px;font-weight:800">@arjun_beats • Live Jam</div>
            <div style="text-align:center;font-size:104px">🎧🔥</div>
            <div>
              <div style="font-size:26px;font-weight:900">Midnight Synth Studio</div>
              <div style="font-size:18px;opacity:0.88;margin-top:6px">#Music #ReelsIndia</div>
            </div>
          </div>
        </div>
        <div style="position:absolute;right:34px;bottom:80px;display:flex;flex-direction:column;align-items:center;gap:18px">
          <div style="width:64px;height:64px;border-radius:50%;background:rgba(0,0,0,0.55);display:flex;align-items:center;justify-content:center;font-size:30px">❤️</div>
          <div style="font-size:18px;font-weight:800">${{likes}}K</div>
          <div style="width:64px;height:64px;border-radius:50%;background:rgba(0,0,0,0.55);display:flex;align-items:center;justify-content:center;font-size:28px">💬</div>
          <div style="font-size:18px;font-weight:800">2.1K</div>
        </div>`;
    }}
    if (key === "movies") {{
      phoneTabTitle.textContent = "Cinema Stream";
      phoneBadge.textContent = "4K HDR";
      popL.textContent = "🎬 Watch Any Movie";
      popR.textContent = "🍿 Theater Mode";
      const playW = clamp(p * 100, 5, 95);
      return `
        <div style="height:310px;border-radius:26px;background:radial-gradient(circle at 55% 40%,#f97316 0%,#7c2d12 36%,#090d1a 82%);border:1.5px solid rgba(251,191,36,0.45);position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:space-between;padding:20px">
          <div style="display:flex;justify-content:space-between;font-size:16px;font-weight:800">
            <span style="background:rgba(0,0,0,0.6);padding:6px 12px;border-radius:999px">★ 9.4 IMDb</span>
            <span style="background:#ef4444;padding:6px 12px;border-radius:999px">NOW PLAYING</span>
          </div>
          <div style="align-self:center;width:78px;height:78px;border-radius:50%;background:rgba(255,255,255,0.22);backdrop-filter:blur(8px);display:flex;align-items:center;justify-content:center;font-size:34px;border:2px solid #fff">▶</div>
          <div>
            <div style="font-size:26px;font-weight:900">SOLARIS HORIZON</div>
            <div class="prog-track" style="height:7px"><div class="prog-fill" style="width:${{playW.toFixed(0)}}%;background:#fbbf24"></div></div>
          </div>
        </div>
        <div style="margin-top:22px;font-size:20px;font-weight:800;color:#cbd5e1">Every Genre • Zero Limits</div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px">
          <div style="height:175px;border-radius:22px;padding:18px;background:linear-gradient(135deg,#1d4ed8,#0f172a);display:flex;flex-direction:column;justify-content:flex-end"><div style="font-size:21px;font-weight:800">Sci-Fi Hits</div><div style="font-size:15px;color:#93c5fd">420+ Titles</div></div>
          <div style="height:175px;border-radius:22px;padding:18px;background:linear-gradient(135deg,#be123c,#1e1b4b);display:flex;flex-direction:column;justify-content:flex-end"><div style="font-size:21px;font-weight:800">Bollywood</div><div style="font-size:15px;color:#fda4af">New Releases</div></div>
          <div style="height:175px;border-radius:22px;padding:18px;background:linear-gradient(135deg,#047857,#0f172a);display:flex;flex-direction:column;justify-content:flex-end"><div style="font-size:21px;font-weight:800">Action</div><div style="font-size:15px;color:#6ee7b7">Dubbed HD</div></div>
          <div style="height:175px;border-radius:22px;padding:18px;background:linear-gradient(135deg,#b45309,#1c1917);display:flex;flex-direction:column;justify-content:flex-end"><div style="font-size:21px;font-weight:800">Anime &amp; Docs</div><div style="font-size:15px;color:#fde68a">All Episodes</div></div>
        </div>`;
    }}
    if (key === "india") {{
      phoneTabTitle.textContent = "India Pulse";
      phoneBadge.textContent = "🇮🇳 NEW TODAY";
      popL.textContent = "🇮🇳 Trending Across India";
      popR.textContent = "⚡ Fresh Posts Live";
      const yShift = -(p * 85);
      return `
        <div style="display:flex;gap:10px;margin-bottom:16px">
          <span style="padding:8px 16px;border-radius:999px;background:#f97316;font-size:16px;font-weight:800">All India</span>
          <span style="padding:8px 16px;border-radius:999px;background:rgba(255,255,255,0.1);font-size:16px;font-weight:700">#TechDrop</span>
          <span style="padding:8px 16px;border-radius:999px;background:rgba(255,255,255,0.1);font-size:16px;font-weight:700">Cricket</span>
        </div>
        <div style="transform:translateY(${{yShift.toFixed(1)}}px);display:flex;flex-direction:column;gap:16px">
          <div class="ui-row" style="flex-direction:column;align-items:flex-start;background:linear-gradient(135deg,rgba(249,115,22,0.22),rgba(15,23,42,0.8));border-color:rgba(251,146,60,0.45)">
            <div style="font-size:15px;font-weight:800;color:#fdba74">BREAKING • 2 MIN AGO • BENGALURU</div>
            <div style="font-size:23px;font-weight:900;line-height:1.25">India's Biggest Creator &amp; AI Summit Announces Live Grants 🚀</div>
            <div style="font-size:16px;color:#cbd5e1">1.8M reads • Trending #1 Nationwide</div>
          </div>
          <div class="ui-row" style="flex-direction:column;align-items:flex-start">
            <div style="font-size:15px;font-weight:800;color:#38bdf8">NEW POST • MUMBAI</div>
            <div style="font-size:22px;font-weight:800;line-height:1.25">Top 5 Weekend Blockbusters Dropping Tonight 🎬</div>
            <div style="font-size:16px;color:#94a3b8">940K shares across India</div>
          </div>
          <div class="ui-row" style="flex-direction:column;align-items:flex-start">
            <div style="font-size:15px;font-weight:800;color:#4ade80">FRESH UPDATE • NEW DELHI</div>
            <div style="font-size:22px;font-weight:800;line-height:1.25">Free Open Study Bootcamps Open for Students 📚</div>
            <div style="font-size:16px;color:#94a3b8">620K joined today</div>
          </div>
        </div>`;
    }}
    if (key === "study") {{
      phoneTabTitle.textContent = "Study Hub";
      phoneBadge.textContent = "FOCUS PRO";
      popL.textContent = "📚 Notes, Courses & AI";
      popR.textContent = "🎯 96% Daily Goal";
      const pct1 = Math.round(45 + p * 51);
      const pct2 = Math.round(30 + p * 58);
      return `
        <div style="padding:24px;border-radius:26px;background:linear-gradient(135deg,#312e81,#1e1b4b);border:1.5px solid rgba(129,140,248,0.5)">
          <div style="font-size:16px;font-weight:800;color:#a5b4fc">ACTIVE STUDY SESSION</div>
          <div style="font-size:28px;font-weight:900;margin-top:6px">Master Anything Faster</div>
          <div style="margin-top:16px;font-size:19px">Coding &amp; Tech Mastery <span style="float:right;font-weight:800;color:#38bdf8">${{pct1}}%</span></div>
          <div class="prog-track"><div class="prog-fill" style="width:${{pct1}}%"></div></div>
          <div style="margin-top:16px;font-size:19px">Exam Prep &amp; Flashcards <span style="float:right;font-weight:800;color:#f472b6">${{pct2}}%</span></div>
          <div class="prog-track"><div class="prog-fill" style="width:${{pct2}}%"></div></div>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:18px">
          <div class="ui-row" style="flex-direction:column;align-items:flex-start;margin-top:0;padding:20px">
            <div style="font-size:34px">🧠</div>
            <div style="font-size:20px;font-weight:800">Smart Notes</div>
            <div style="font-size:15px;color:#94a3b8">Instant summaries</div>
          </div>
          <div class="ui-row" style="flex-direction:column;align-items:flex-start;margin-top:0;padding:20px">
            <div style="font-size:34px">🎓</div>
            <div style="font-size:20px;font-weight:800">Live Classes</div>
            <div style="font-size:15px;color:#94a3b8">Ask doubts 24/7</div>
          </div>
        </div>
        <div class="ui-row" style="margin-top:18px;background:rgba(34,197,94,0.14);border-color:rgba(74,222,128,0.4)">
          <div style="font-size:30px">🏆</div>
          <div><div style="font-size:20px;font-weight:800">14-Day Learning Streak!</div><div style="font-size:15px;color:#86efac">Keep going — top 5% learner</div></div>
        </div>`;
    }}
    // creator
    phoneTabTitle.textContent = "Creator Studio";
    phoneBadge.textContent = "+FOLLOWERS";
    popL.textContent = "🚀 Build Your Channel";
    popR.textContent = "👥 125K+ Followers";
    const fol = (1.4 + Math.pow(p, 1.35) * 123.6).toFixed(1);
    const barHeights = [24, 38, 52, 74, 96, 130, 175];
    return `
      <div style="padding:24px;border-radius:28px;background:linear-gradient(145deg,rgba(168,85,247,0.28),rgba(236,72,153,0.22));border:1.5px solid rgba(251,191,36,0.45);text-align:center">
        <div style="font-size:17px;font-weight:800;color:#fde68a">CHANNEL ANALYTICS • LIVE</div>
        <div style="font-size:64px;font-weight:900;margin-top:6px;background:linear-gradient(90deg,#fde047,#ffffff);-webkit-background-clip:text;-webkit-text-fill-color:transparent">${{fol}}K</div>
        <div style="font-size:19px;font-weight:700;color:#4ade80">▲ +420% Follower Growth</div>
        <div style="display:flex;align-items:flex-end;justify-content:space-between;height:185px;margin-top:20px;padding:0 12px">
          ${{barHeights.map((bh,i)=>`<div style="width:42px;height:${{(bh*clamp(p*1.4 - i*0.08, 0.15, 1)).toFixed(0)}}px;border-radius:10px 10px 4px 4px;background:linear-gradient(180deg,#fde047,#ec4899)"></div>`).join("")}}
        </div>
      </div>
      <div class="ui-row" style="margin-top:18px;justify-content:space-between;background:rgba(255,255,255,0.09)">
        <div style="font-size:21px;font-weight:800">✨ New Channel Ready</div>
        <div style="padding:10px 20px;border-radius:999px;background:linear-gradient(90deg,#fbbf24,#f97316);color:#090514;font-size:17px;font-weight:900">POST NOW</div>
      </div>
      <div class="ui-row" style="margin-top:14px">
        <div style="font-size:26px">🔔</div>
        <div style="font-size:19px;font-weight:700">+1,480 people followed your channel just now!</div>
      </div>`;
  }}

  let lastUiKey = "";
  window.renderFrame = function(frameIdx) {{
    const t = frameIdx / FPS;
    const [rms, bass, mid] = envAt(t);

    let scIdx = 0;
    for (let i = 0; i < TIMELINE.length; i++) {{
      if (t >= TIMELINE[i].start) scIdx = i;
    }}
    const sc = TIMELINE[scIdx];
    const p = clamp((t - sc.start) / Math.max(0.4, sc.end - sc.start), 0, 1);

    // WebGL2 Palette Transition
    let blend = 0;
    if (scIdx < TIMELINE.length - 1) blend = smoothstep(sc.end - 0.35, sc.end, t);
    const palA = PAL[sc.key], palB = PAL[TIMELINE[Math.min(scIdx+1, TIMELINE.length-1)].key];
    gl.uniform1f(uT, t);
    gl.uniform1f(uB, 0.0);
    gl.uniform3fv(u1, [0,1,2].map(k=>lerp(palA[0][k],palB[0][k],blend)));
    gl.uniform3fv(u2, [0,1,2].map(k=>lerp(palA[1][k],palB[1][k],blend)));
    gl.uniform3fv(u3, [0,1,2].map(k=>lerp(palA[2][k],palB[2][k],blend)));
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);

    // Canvas2D Orbs (steady float, zero beat zoom)
    ctx.clearRect(0, 0, W, H);
    for (const o of ORBS) {{
      const x = (o.x0 + Math.sin(t*1.2 + o.ph)*40 + W) % W;
      const y = ((o.y0 + t*o.vy)%H + H) % H;
      ctx.fillStyle = `rgba(255,255,255,${{(0.12 + 0.14*Math.sin(t*2+o.ph)).toFixed(2)}})`;
      ctx.beginPath(); ctx.arc(x, y, o.r, 0, Math.PI*2); ctx.fill();
    }}

    // Top Copy Animation
    const enter = smoothstep(0.0, 0.25, t - sc.start);
    const exit = (scIdx === TIMELINE.length - 1) ? 1 : (1 - smoothstep(sc.end - 0.20, sc.end, t));
    const headOp = enter * exit;
    kickerTxt.textContent = sc.kicker;
    headlineEl.innerHTML = sc.headline.replace(". ", ".<br/>");
    document.getElementById("top-copy").style.opacity = headOp.toFixed(3);
    document.getElementById("top-copy").style.transform = `translateY(${{((1-enter)*26).toFixed(1)}}px)`;

    // Show Logo Hero (Scenes 0 & 7) vs 3D Interactive Phone (Scenes 1..6) — smooth ease, zero beat zoom
    const isHero = (sc.key === "hook" || sc.key === "finale");
    if (isHero) {{
      logoHero.style.opacity = enter.toFixed(3);
      phoneStage.style.opacity = "0";
      const ry = Math.sin(t * 1.1) * 12;
      const scBox = 0.92 + enter * 0.08;
      logoBox.style.transform = `scale(${{scBox.toFixed(3)}}) rotateY(${{ry.toFixed(1)}}deg) rotateX(${{(Math.cos(t)*5).toFixed(1)}}deg)`;
      ringIn.style.transform = `rotate(${{(t*34).toFixed(1)}}deg)`;
      ringOut.style.transform = `rotate(${{(-t*22).toFixed(1)}}deg)`;
      chipsEl.style.opacity = (sc.key === "finale" ? smoothstep(0.15, 0.45, p) : smoothstep(0.35, 0.65, p)).toFixed(2);
      ctaPill.style.display = sc.key === "finale" ? "block" : "none";
      ctaPill.style.transform = "scale(1)";
    }} else {{
      logoHero.style.opacity = "0";
      phoneStage.style.opacity = enter.toFixed(3);
      // Smooth deterministic 3D tilt per feature (zero beat-zoom jitter)
      const angles = {{
        chat:    [-14, 6, -2],
        reels:   [14, 5, 2],
        movies:  [-10, 10, -5],
        india:   [12, 6, 3],
        study:   [-12, 7, -2],
        creator: [0, 5, 0],
      }}[sc.key] || [0, 5, 0];
      const ry = angles[0] + Math.sin(t*1.2)*3.5;
      const rx = angles[1] + Math.cos(t*1.0)*2.0;
      const rz = angles[2];
      const zBounce = (1 - enter) * -90;
      phone3d.style.transform = `translateZ(${{zBounce.toFixed(1)}}px) rotateY(${{ry.toFixed(1)}}deg) rotateX(${{rx.toFixed(1)}}deg) rotateZ(${{rz.toFixed(1)}}deg)`;
      popL.style.transform = `translateY(${{(Math.sin(t*2.4)*10).toFixed(1)}}px) scale(${{(0.9+0.1*enter).toFixed(2)}})`;
      popR.style.transform = `translateY(${{(Math.cos(t*2.2)*10).toFixed(1)}}px) scale(${{(0.9+0.1*enter).toFixed(2)}})`;
      appBody.innerHTML = buildPhoneScreen(sc.key, p, t, bass);
    }}

    // Crisp Bottom English Voiceover Caption
    capPill.textContent = sc.text;
    capPill.style.opacity = headOp.toFixed(3);
    progBar.style.width = ((t / DURATION) * 100).toFixed(2) + "%";
  }};
}})();
</script>
</body>
</html>
"""


def launch_chrome(html_path: Path):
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


def render_preview(html_path: Path, timeline: list[dict]) -> Path:
    """Render 1 frame from the middle of each of the 8 scenes into a 4x2 vertical sheet."""
    pw, browser, page, cdp = launch_chrome(html_path)
    tiles = []
    try:
        for sc in timeline:
            mid_t = sc["start"] + (sc["end"] - sc["start"]) * 0.55
            f_idx = int(round(mid_t * FPS))
            page.evaluate(f"window.renderFrame({f_idx})")
            shot = cdp.send("Page.captureScreenshot", {"format": "png"})
            p = WORK_DIR / f"ad_prev_{sc['id']}.png"
            p.write_bytes(base64.b64decode(shot["data"]))
            tiles.append((sc["key"], mid_t, p))
    finally:
        browser.close()
        pw.stop()

    tw, th = 360, 640
    grid = Image.new("RGB", (tw * 4, th * 2), (8, 4, 16))
    draw = ImageDraw.Draw(grid)
    for idx, (k, t, p) in enumerate(tiles):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        gx, gy = (idx % 4) * tw, (idx // 4) * th
        grid.paste(im, (gx, gy))
        draw.rectangle([gx + 8, gy + 8, gx + 150, gy + 34], fill=(0, 0, 0))
        draw.text((gx + 14, gy + 14), f"{k} ({t:.1f}s)", fill=(250, 204, 21))
    out_grid = WORK_DIR / "preview_z_app_ad_8scenes.jpg"
    grid.save(out_grid, quality=92)
    return out_grid


def render_worker(args: tuple[int, int, int, str, str]) -> str:
    worker_id, start_f, end_f, html_str_path, seg_path = args
    ff_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        seg_path,
    ]
    ff = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    pw, browser, page, cdp = launch_chrome(Path(html_str_path))
    try:
        t0 = time.time()
        total = end_f - start_f
        for idx, f in enumerate(range(start_f, end_f)):
            page.evaluate(f"window.renderFrame({f})")
            shot = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 93})
            ff.stdin.write(base64.b64decode(shot["data"]))
            if (idx + 1) % 100 == 0:
                rate = (idx + 1) / max(0.1, time.time() - t0)
                print(f"[Worker {worker_id}] {idx + 1}/{total} frames ({rate:.1f} fps)", flush=True)
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError(f"Worker {worker_id} ffmpeg failed")
    finally:
        browser.close()
        pw.stop()
    return seg_path


def render_full(html_path: Path, timeline: list[dict], output_mp4: Path, workers: int = 4) -> None:
    total_frames = int(round(float(timeline[-1]["end"]) * FPS))
    seg_dir = WORK_DIR / "segments"
    if seg_dir.exists():
        shutil.rmtree(seg_dir)
    seg_dir.mkdir(parents=True, exist_ok=True)

    chunk = math.ceil(total_frames / workers)
    jobs = []
    for w in range(workers):
        sf, ef = w * chunk, min(total_frames, (w + 1) * chunk)
        if sf < ef:
            jobs.append((w, sf, ef, str(html_path), str(seg_dir / f"seg_{w:02d}.mp4")))

    t0 = time.time()
    print(f"Rendering {total_frames} frames (1080x1920 @ {FPS}fps) across {len(jobs)} workers...", flush=True)
    ctx = mp.get_context("spawn")
    with ctx.Pool(len(jobs)) as pool:
        segs = pool.map(render_worker, jobs)

    concat_list = seg_dir / "concat.txt"
    with open(concat_list, "w") as f:
        for s in segs:
            f.write(f"file '{s}'\n")

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-i", str(MASTER_AUDIO),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart",
            str(output_mp4),
        ],
        check=True,
    )
    print(f"DONE -> {output_mp4} ({time.time() - t0:.1f}s)", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    timeline = json.loads(TIMELINE_JSON.read_text(encoding="utf-8"))
    env = json.loads(ENV_JSON.read_text(encoding="utf-8"))
    logo_uri = load_logo_data_uri()

    html_path = WORK_DIR / "z_app_ad_stage.html"
    html_path.write_text(build_ad_html(timeline, env, logo_uri), encoding="utf-8")

    if args.preview:
        grid = render_preview(html_path, timeline)
        print("Preview grid:", grid)
        return 0

    render_full(html_path, timeline, args.output, workers=args.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
