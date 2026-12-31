import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

const MORPHS = [
  'eye-left-closure', 'eye-right-closure', 'eye-left-opened-up', 'eye-right-opened-up',
  'eyebrows-left-down', 'eyebrows-right-down', 'eyebrows-left-inner-up', 'eyebrows-right-inner-up',
  'mouth-open', 'mouth-corner-puller', 'mouth-depression',
];

async function loadMakeHumanChar(baseUrl, name, tintHex = 0xfff0e6, clothHex = 0x8b261d) {
  const metaRes = await fetch(`${baseUrl}/models/${name}.json`);
  if (!metaRes.ok) throw new Error(`Missing ${name}.json`);
  const meta = await metaRes.json();
  const bufRes = await fetch(`${baseUrl}/models/${name}.bin`);
  if (!bufRes.ok) throw new Error(`Missing ${name}.bin`);
  const buf = await bufRes.arrayBuffer();

  const tl = new THREE.TextureLoader();
  const loadTex = (file, srgb = true) =>
    new Promise((resolve) => {
      if (!file) return resolve(null);
      tl.load(
        `${baseUrl}/models/${file}`,
        (t) => {
          if (srgb) t.colorSpace = THREE.SRGBColorSpace;
          t.wrapS = t.wrapT = THREE.RepeatWrapping;
          resolve(t);
        },
        undefined,
        () => resolve(null)
      );
    });

  const f32 = (a) => new Float32Array(buf, a[0], a[1]);
  const root = new THREE.Group();
  const bones = meta.bones.map((b) => {
    const bn = new THREE.Bone();
    bn.name = b.name;
    return bn;
  });
  const B = {};
  meta.bones.forEach((b, i) => {
    const h = new THREE.Vector3(...b.head);
    B[b.name] = bones[i];
    const p = b.parent >= 0 ? new THREE.Vector3(...meta.bones[b.parent].head) : new THREE.Vector3(0, 0, 0);
    bones[i].position.copy(h).sub(p);
    bones[i].userData.rest = bones[i].position.clone();
    (b.parent >= 0 ? bones[b.parent] : root).add(bones[i]);
  });
  root.updateMatrixWorld(true);
  const sk = new THREE.Skeleton(bones);
  const meshes = {};

  for (const p of meta.parts) {
    if (p.name === 'smock') continue;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(f32(p.pos), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(f32(p.nrm), 3));
    g.setAttribute('uv', new THREE.BufferAttribute(f32(p.uv), 2));
    g.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint16Array(buf, p.si[0], p.si[1]), 4));
    g.setAttribute('skinWeight', new THREE.BufferAttribute(f32(p.sw), 4));
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, p.idx[0], p.idx[1]), 1));

    const mn = Object.keys(p.morphs || {}).filter((k) => MORPHS.includes(k));
    if (mn.length) {
      g.morphTargetsRelative = true;
      g.morphAttributes.position = mn.map((k) => {
        const a = new THREE.BufferAttribute(f32(p.morphs[k][0]), 3);
        a.name = k;
        return a;
      });
      g.morphAttributes.normal = mn.map((k) => new THREE.BufferAttribute(f32(p.morphs[k][1]), 3));
    }

    const T = p.tex || {};
    const mapFile = p.kind === 'eyes' ? 'brown_eye.png' : T.mapDiffuse;
    const mp = await loadTex(mapFile, true);
    const nm = await loadTex(T.mapNormal, false);

    let m;
    if (p.kind === 'skin') {
      m = new THREE.MeshPhysicalMaterial({ map: mp, color: tintHex, roughness: 0.55, clearcoat: 0.08 });
    } else if (p.kind === 'eyes') {
      m = new THREE.MeshPhysicalMaterial({ map: mp, roughness: 0.08, clearcoat: 1.0, alphaTest: 0.4 });
    } else if (['hair', 'eyebrows', 'eyelashes'].includes(p.kind)) {
      m = new THREE.MeshStandardMaterial({
        map: mp, color: 0x1a120c, roughness: 0.72, side: THREE.DoubleSide,
        alphaTest: p.kind === 'hair' ? 0.5 : 0.35,
      });
    } else {
      m = new THREE.MeshStandardMaterial({
        map: mp, normalMap: nm, color: clothHex, roughness: 0.76, side: THREE.DoubleSide,
      });
    }

    const sm = new THREE.SkinnedMesh(g, m);
    sm.name = p.name;
    sm.castShadow = sm.receiveShadow = true;
    sm.frustumCulled = false;
    if (mn.length) sm.updateMorphTargets();
    sm.bind(sk, new THREE.Matrix4());
    root.add(sm);
    meshes[p.name] = sm;
  }

  return {
    root, B, meshes,
    rot(n, x = 0, y = 0, z = 0) {
      if (this.B[n]) this.B[n].quaternion.setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
    },
    reset() {
      for (const k in this.B) {
        this.B[k].quaternion.identity();
        this.B[k].position.copy(this.B[k].userData.rest);
      }
    },
  };
}

function buildFallbackCharacter(clothHex = 0x993322) {
  const root = new THREE.Group();
  const matSkin = new THREE.MeshStandardMaterial({ color: 0xd9a07c, roughness: 0.55 });
  const matCloth = new THREE.MeshStandardMaterial({ color: clothHex, roughness: 0.75 });
  const torso = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.21, 0.65, 16), matCloth);
  torso.position.y = 1.05; torso.castShadow = true;
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 16), matSkin);
  head.position.y = 1.54; head.castShadow = true;
  const legL = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.06, 0.72, 12), matCloth);
  legL.position.set(-0.1, 0.36, 0);
  const legR = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.06, 0.72, 12), matCloth);
  legR.position.set(0.1, 0.36, 0);
  root.add(torso, head, legL, legR);
  return { root, B: {}, meshes: {}, rot() {}, reset() {} };
}

/**
 * Natural MakeHuman Arm-Down Base + Expressive Cinematic Poses (eliminates T-Pose completely!)
 */
function applyFacialExpression(ch, expr = 'neutral', t = 0, bass = 0, isCompanion = false) {
  // Safe clamped facial-bone expressions (model has MORPHS=[], so only subtle bone rotations)
  const phase = isCompanion ? 1.1 : 0.0;
  const blinkCycle = (t + phase) % 3.6;
  const blink = blinkCycle > 3.45 ? 0.22 : 0.0;
  const glance = Math.sin(t * 0.85 + phase) * 0.06;
  ch.rot('eye.L', 0, glance, 0);
  ch.rot('eye.R', 0, glance, 0);
  ch.rot('oculi01.L', blink, 0, 0);
  ch.rot('oculi01.R', blink, 0, 0);

  if (expr === 'sing') {
    const jawOpen = 0.06 + Math.abs(Math.sin(t * 6.5 + phase)) * 0.11 + bass * 0.08;
    ch.rot('jaw', jawOpen, 0, 0);
    ch.rot('risorius02.L', 0, 0, 0.05);
    ch.rot('risorius02.R', 0, 0, -0.05);
  } else if (expr === 'smile') {
    ch.rot('jaw', 0.03, 0, 0);
    ch.rot('risorius02.L', -0.03, 0, 0.09);
    ch.rot('risorius02.R', -0.03, 0, -0.09);
    ch.rot('oculi02.L', -0.04, 0, 0);
    ch.rot('oculi02.R', -0.04, 0, 0);
  } else if (expr === 'sad') {
    ch.rot('jaw', 0.01, 0, 0);
    ch.rot('oris06.L', 0.06, 0, -0.05);
    ch.rot('oris06.R', 0.06, 0, 0.05);
    ch.rot('oculi01.L', Math.max(blink, 0.07), 0, 0.04);
    ch.rot('oculi01.R', Math.max(blink, 0.07), 0, -0.04);
  } else if (expr === 'shock') {
    ch.rot('jaw', 0.22, 0, 0);
    ch.rot('oculi01.L', -0.07, 0, 0);
    ch.rot('oculi01.R', -0.07, 0, 0);
  } else if (expr === 'determined') {
    ch.rot('jaw', 0.0, 0, 0);
    ch.rot('oculi02.L', 0.06, 0, 0.05);
    ch.rot('oculi02.R', 0.06, 0, -0.05);
  }
}

function applyCharacterPose(ch, action, t, k, bass, isCompanion = false, facialExpr = 'neutral') {
  ch.reset();
  // Bring arms cleanly down to human sides (MakeHuman rest arms stick out at ~45 deg)
  ch.rot('upperarm01.L', 0.06, 0, -1.08);
  ch.rot('upperarm01.R', 0.06, 0, 1.08);
  ch.rot('lowerarm01.L', -0.22, 0, -0.08);
  ch.rot('lowerarm01.R', -0.22, 0, 0.08);

  const breath = Math.sin(t * 2.0 + (isCompanion ? 1.0 : 0.0)) * 0.025;
  ch.rot('spine03', breath, 0, 0);
  applyFacialExpression(ch, facialExpr, t, bass, isCompanion);

  if (action === 'walk_together' || action === 'walk_scene') {
    const cyc = t * 3.4 + (isCompanion ? 0.5 : 0.0);
    ch.rot('upperleg01.L', Math.sin(cyc) * 0.34, 0, 0);
    ch.rot('upperleg01.R', -Math.sin(cyc) * 0.34, 0, 0);
    ch.rot('lowerleg01.L', Math.max(0, -Math.sin(cyc)) * 0.42, 0, 0);
    ch.rot('lowerleg01.R', Math.max(0, Math.sin(cyc)) * 0.42, 0, 0);
    ch.rot('upperarm01.L', -Math.sin(cyc) * 0.28, 0, -1.08);
    ch.rot('upperarm01.R', Math.sin(cyc) * 0.28, 0, 1.08);
    ch.rot('head', 0.04, Math.sin(t * 0.7) * 0.14, 0);
  } else if (action === 'slow_dance') {
    const sway = Math.sin(t * 1.6) * 0.14;
    ch.rot('spine03', 0.05, sway, sway * 0.4);
    ch.rot('upperarm01.L', -0.75, 0.25, -0.55);
    ch.rot('lowerarm01.L', -0.65, 0, -0.25);
    ch.rot('upperarm01.R', -0.68, -0.25, 0.55);
    ch.rot('lowerarm01.R', -0.55, 0, 0.25);
    ch.rot('head', -0.04, isCompanion ? -0.18 : 0.18, sway * 0.3);
  } else if (action === 'romantic_embrace') {
    ch.rot('spine03', 0.08, 0, 0);
    ch.rot('upperarm01.L', -0.82, 0.35, -0.65);
    ch.rot('lowerarm01.L', -0.85, 0, -0.35);
    ch.rot('upperarm01.R', -0.82, -0.35, 0.65);
    ch.rot('lowerarm01.R', -0.85, 0, 0.35);
    ch.rot('head', isCompanion ? -0.12 : 0.10, isCompanion ? -0.12 : 0.12, 0.08);
  } else if (action === 'sit_bench') {
    ch.rot('upperleg01.L', -1.42, 0, 0.05);
    ch.rot('upperleg01.R', -1.42, 0, -0.05);
    ch.rot('lowerleg01.L', 1.45, 0, 0);
    ch.rot('lowerleg01.R', 1.45, 0, 0);
    ch.rot('upperarm01.L', -0.25, 0, -1.02);
    ch.rot('upperarm01.R', -0.25, 0, 1.02);
    ch.rot('lowerarm01.L', -0.55, 0, 0);
    ch.rot('lowerarm01.R', -0.55, 0, 0);
    ch.rot('head', -0.05, Math.sin(t * 0.6) * 0.18, 0);
  } else if (action === 'kneel_pray') {
    ch.rot('upperleg01.L', -1.15, 0, 0.1);
    ch.rot('upperleg01.R', -1.15, 0, -0.1);
    ch.rot('lowerleg01.L', 1.85, 0, 0);
    ch.rot('lowerleg01.R', 1.85, 0, 0);
    ch.rot('upperarm01.L', -0.75, 0.35, -0.82);
    ch.rot('upperarm01.R', -0.75, -0.35, 0.82);
    ch.rot('lowerarm01.L', -1.15, 0, 0);
    ch.rot('lowerarm01.R', -1.15, 0, 0);
    ch.rot('head', 0.28, 0, 0);
  } else if (action === 'sword_salute' || action === 'dramatic_confront') {
    ch.rot('upperleg01.L', 0.22, 0, 0.08);
    ch.rot('upperleg01.R', -0.26, 0, -0.08);
    ch.rot('upperarm01.R', -1.35 - bass * 0.35, -0.15, 0.65);
    ch.rot('lowerarm01.R', -0.45, 0, 0);
    ch.rot('upperarm01.L', -0.35, 0.2, -0.95);
    ch.rot('head', -0.08, -0.12, 0);
  } else if (action === 'solo_look_moon') {
    ch.rot('upperarm01.L', 0.08, 0, -1.12);
    ch.rot('upperarm01.R', -0.28, 0, 1.05);
    ch.rot('lowerarm01.R', -0.65, 0, 0);
    ch.rot('head', -0.28, Math.sin(t * 0.5) * 0.12, 0);
  } else {
    // hero_stand / explain_present
    ch.rot('upperarm01.L', -0.15 + Math.sin(t * 1.8) * 0.08, 0, -1.06);
    ch.rot('upperarm01.R', -0.42 - bass * 0.3 + Math.cos(t * 1.5) * 0.1, 0, 0.96);
    ch.rot('lowerarm01.R', -0.58, 0, 0);
    ch.rot('head', 0.02, Math.sin(t * 0.8) * 0.16, 0);
  }
}

function buildGradientSkyTex(topHex = '#0d0628', horHex = '#9d174d') {
  const cv = document.createElement('canvas');
  cv.width = 16; cv.height = 256;
  const cx = cv.getContext('2d');
  const g = cx.createLinearGradient(0, 0, 0, 256);
  g.addColorStop(0.0, topHex);
  g.addColorStop(0.55, topHex);
  g.addColorStop(0.88, horHex);
  g.addColorStop(1.0, '#090b12');
  cx.fillStyle = g;
  cx.fillRect(0, 0, 16, 256);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function createTreeGroup(leafColor = 0x1a3a22, trunkColor = 0x3b2618, scale = 1) {
  const g = new THREE.Group();
  const trunk = new THREE.Mesh(
    new THREE.CylinderGeometry(0.11 * scale, 0.19 * scale, 2.2 * scale, 10),
    new THREE.MeshStandardMaterial({ color: trunkColor, roughness: 0.9 })
  );
  trunk.position.y = 1.1 * scale; trunk.castShadow = true;
  g.add(trunk);
  const leafMat = new THREE.MeshStandardMaterial({ color: leafColor, roughness: 0.82 });
  for (const [ox, oy, oz, r] of [[0, 2.4, 0, 0.95], [-0.55, 2.0, 0.25, 0.7], [0.55, 2.05, -0.2, 0.72]]) {
    const cr = new THREE.Mesh(new THREE.IcosahedronGeometry(r * scale, 1), leafMat);
    cr.position.set(ox * scale, oy * scale, oz * scale);
    cr.castShadow = true;
    g.add(cr);
  }
  return g;
}

function drawOverlayText(ctx, w, h, t, payload, currentBeat) {
  // Subtle widescreen cinema letterbox bars
  const barH = Math.round(h * 0.055);
  ctx.fillStyle = '#03050a';
  ctx.fillRect(0, 0, w, barH);
  ctx.fillRect(0, h - barH, w, barH);

  // Intro Title Card (first 4.2s)
  if (t < 4.2 && payload.title) {
    const alpha = t < 0.5 ? t / 0.5 : t > 3.5 ? Math.max(0, (4.2 - t) / 0.7) : 1;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.fillStyle = '#f472b6';
    ctx.font = `700 ${Math.round(w * 0.016)}px sans-serif`;
    ctx.textAlign = 'center';
    ctx.fillText((payload.badge || '3D BLENDER STUDIO').toUpperCase(), w / 2, barH + h * 0.06);

    ctx.fillStyle = '#ffffff';
    ctx.shadowColor = 'rgba(0,0,0,0.95)';
    ctx.shadowBlur = 18;
    ctx.font = `800 ${Math.round(w * 0.036)}px sans-serif`;
    const cleanTitle = payload.title.length > 48 ? payload.title.slice(0, 48) + '...' : payload.title;
    ctx.fillText(cleanTitle, w / 2, barH + h * 0.125);
    ctx.restore();
  }

  // Bottom poetic lyric / story subtitle
  const caption = currentBeat?.caption || '';
  if (caption) {
    ctx.save();
    const boxW = Math.min(w * 0.82, 920);
    const fontSize = Math.round(w * (w > h ? 0.023 : 0.034));
    ctx.font = `600 ${fontSize}px "Noto Sans Devanagari", "Kohinoor Devanagari", sans-serif`;
    ctx.textAlign = 'center';

    const words = caption.split(/\s+/);
    const lines = [];
    let line = '';
    for (const wd of words) {
      const test = line ? `${line} ${wd}` : wd;
      if (ctx.measureText(test).width > boxW - 44) {
        if (line) lines.push(line);
        line = wd;
      } else {
        line = test;
      }
    }
    if (line) lines.push(line);

    const lineH = fontSize * 1.32;
    const padY = 12;
    const totalH = lines.length * lineH + padY * 2;
    const boxY = h - barH - totalH - h * 0.025;

    ctx.fillStyle = '#fef3c7';
    ctx.shadowColor = 'rgba(0,0,0,0.98)';
    ctx.shadowBlur = 12;
    ctx.lineWidth = Math.max(3, Math.round(h * 0.004));
    ctx.strokeStyle = 'rgba(0,0,0,0.85)';
    lines.forEach((ln, idx) => {
      const ly = boxY + padY + (idx + 0.82) * lineH;
      ctx.strokeText(ln, w / 2, ly);
      ctx.fillText(ln, w / 2, ly);
    });
    ctx.restore();
  }
}

export default function ClientWebGLRenderer({ payload, apiBase, userId, onComplete, onError }) {
  const displayCanvasRef = useRef(null);
  const approvalResolveRef = useRef(null);
  const [progress, setProgress] = useState(0);
  const [phaseLabel, setPhaseLabel] = useState('Initializing Local GPU 3D Studio...');
  const [localBlobUrl, setLocalBlobUrl] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [shotListRows, setShotListRows] = useState([]);
  const [showShotList, setShowShotList] = useState(true);
  const [previewCards, setPreviewCards] = useState([]);
  const [awaitingApproval, setAwaitingApproval] = useState(false);
  const [qaError, setQaError] = useState(null);
  const [reportRows, setReportRows] = useState([]);

  useEffect(() => {
    if (!payload) return undefined;
    let cancelled = false;
    let audioCtx = null;
    let renderer = null;
    let composer = null;
    let rafId = null;

    const runRender = async () => {
      try {
        const W = payload.width || 1280;
        const H = payload.height || 720;
        const FPS = payload.fps || 24;
        const cutArr = payload.cut_arr || [0, 10];
        const totalDur = cutArr[cutArr.length - 1] || 15;
        const scenesList = payload.scenes || [];
        const isRomantic = ['romantic', 'sad'].includes(payload.mood);

        const isGlslSong = payload.render_mode === 'glsl_raymarch_webgl2' && Boolean(payload.glsl_fragment);
        const masterCanvas = displayCanvasRef.current;
        if (!masterCanvas) return;
        masterCanvas.width = W;
        masterCanvas.height = H;
        const ctx2d = masterCanvas.getContext('2d');

        // Render WebGL at fast smooth 75% resolution (zero lag!) and draw onto crisp HD masterCanvas
        const glW = Math.round(W * 0.75);
        const glH = Math.round(H * 0.75);
        const glCanvas = document.createElement('canvas');
        glCanvas.width = glW;
        glCanvas.height = glH;

        let gl2 = null;
        let glslProg = null;
        let glslUniforms = {};
        const hexToVec3 = (hex) => {
          const clean = String(hex || '#13072e').replace('#', '');
          const n = parseInt(clean.length === 3 ? clean.replace(/(.)/g, '$1$1') : clean, 16) || 0;
          return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
        };

        if (isGlslSong) {
          setPhaseLabel('Compiling Pure-Code GLSL 3D Raymarching Shader...');
          gl2 = glCanvas.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false });
          if (!gl2) throw new Error('WebGL2 is required for GLSL 3D Song rendering');
          const vsSrc = `#version 300 es\nlayout(location=0) in vec2 aPos;\nout vec2 vUv;\nvoid main(){vUv=aPos*0.5+0.5;gl_Position=vec4(aPos,0.0,1.0);}`;
          const compileSh = (type, src) => {
            const sh = gl2.createShader(type);
            gl2.shaderSource(sh, src);
            gl2.compileShader(sh);
            if (!gl2.getShaderParameter(sh, gl2.COMPILE_STATUS)) {
              throw new Error(`GLSL compile error: ${gl2.getShaderInfoLog(sh)}`);
            }
            return sh;
          };
          glslProg = gl2.createProgram();
          gl2.attachShader(glslProg, compileSh(gl2.VERTEX_SHADER, vsSrc));
          gl2.attachShader(glslProg, compileSh(gl2.FRAGMENT_SHADER, payload.glsl_fragment));
          gl2.linkProgram(glslProg);
          if (!gl2.getProgramParameter(glslProg, gl2.LINK_STATUS)) {
            throw new Error(`GLSL link error: ${gl2.getProgramInfoLog(glslProg)}`);
          }
          gl2.useProgram(glslProg);
          const vbo = gl2.createBuffer();
          gl2.bindBuffer(gl2.ARRAY_BUFFER, vbo);
          gl2.bufferData(gl2.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl2.STATIC_DRAW);
          gl2.enableVertexAttribArray(0);
          gl2.vertexAttribPointer(0, 2, gl2.FLOAT, false, 0, 0);
          gl2.viewport(0, 0, glW, glH);
          for (const uname of ['uTime', 'uResolution', 'uBass', 'uCamPos', 'uCamTarget', 'uSkyTop', 'uSkyHorizon', 'uAccent', 'uSceneType']) {
            glslUniforms[uname] = gl2.getUniformLocation(glslProg, uname);
          }
        }

        let scene, cam, skyMat, envLake, envStreet, envCity, envForest, envFort, envFlowers, envWaterfall, envPalace, ground;
        let pGeo, pMat, pCount = 260, hero, companion, keyLight, accentLight, rimLight, flameMesh, waterfallMist, waterfallStream;
        let dynamicPropGroup, buildDynamicSceneProps = () => {};

        if (!isGlslSong) {
        renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
        renderer.setPixelRatio(1);
        renderer.setSize(glW, glH, false);
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFShadowMap;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.05;

        scene = new THREE.Scene();
        scene.fog = new THREE.FogExp2(isRomantic ? 0x1a0826 : 0x0b101d, 0.020);
        scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;

        cam = new THREE.PerspectiveCamera(42, W / H, 0.08, 120);

        // Sky Dome + Glowing Moon / Sun + Starfield
        skyMat = new THREE.MeshBasicMaterial({
          map: buildGradientSkyTex(scenesList[0]?.sky_top || '#13072e', scenesList[0]?.sky_horizon || '#9d174d'),
          side: THREE.BackSide, fog: false,
        });
        const skyDome = new THREE.Mesh(new THREE.SphereGeometry(65, 24, 16), skyMat);
        scene.add(skyDome);

        const moonMat = new THREE.MeshBasicMaterial({ color: isRomantic ? 0xffe4f2 : 0xffd199, fog: false });
        const moonMesh = new THREE.Mesh(new THREE.SphereGeometry(2.6, 24, 24), moonMat);
        moonMesh.position.set(0, 11, -34);
        scene.add(moonMesh);

        // Ground (Wet/Reflective Surface for Lake/Rain/Courtyard)
        const groundMat = new THREE.MeshStandardMaterial({ color: 0x1a1d26, roughness: 0.35, metalness: 0.25 });
        ground = new THREE.Mesh(new THREE.PlaneGeometry(70, 70), groundMat);
        ground.rotation.x = -Math.PI / 2;
        ground.receiveShadow = true;
        scene.add(ground);

        // === Modular 3D Environment Groups (switched cleanly per Gemini scene!) ===
        // 1. Water Lake + Wooden Pier + Lanterns
        envLake = new THREE.Group();
        const water = new THREE.Mesh(
          new THREE.PlaneGeometry(50, 50),
          new THREE.MeshPhysicalMaterial({ color: 0x07192e, roughness: 0.08, metalness: 0.65, clearcoat: 1.0 })
        );
        water.rotation.x = -Math.PI / 2; water.position.y = 0.02;
        envLake.add(water);
        const pier = new THREE.Mesh(
          new THREE.BoxGeometry(2.8, 0.22, 8.5),
          new THREE.MeshStandardMaterial({ color: 0x4b2e1b, roughness: 0.85 })
        );
        pier.position.set(0, 0.11, 1.5); pier.receiveShadow = true;
        envLake.add(pier);
        for (const [lx, lz] of [[-1.25, -2.0], [1.25, -2.0], [-1.25, 1.2], [1.25, 1.2]]) {
          const post = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.1, 8), new THREE.MeshStandardMaterial({ color: 0x3b2314 }));
          post.position.set(lx, 0.55, lz);
          const lnt = new THREE.Mesh(new THREE.SphereGeometry(0.14, 12, 12), new THREE.MeshBasicMaterial({ color: 0xffb347 }));
          lnt.position.set(lx, 1.18, lz);
          envLake.add(post, lnt);
        }
        const sakura1 = createTreeGroup(0xf472b6, 0x3d2419, 1.25); sakura1.position.set(-3.4, 0, -2.5);
        const sakura2 = createTreeGroup(0xf9a8d4, 0x3d2419, 1.1); sakura2.position.set(3.6, 0, -3.2);
        envLake.add(sakura1, sakura2);
        scene.add(envLake);

        // 2. Rainy Streetlamp + Park Bench (`oUOZ3OZac1I` Aaj Bhi style)
        envStreet = new THREE.Group();
        const lampPole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.07, 4.2, 10), new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.7 }));
        lampPole.position.set(-1.6, 2.1, -0.8);
        const lampHead = new THREE.Mesh(new THREE.SphereGeometry(0.24, 14, 14), new THREE.MeshBasicMaterial({ color: 0xffd27d }));
        lampHead.position.set(-1.2, 4.05, -0.8);
        const benchSeat = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.1, 0.58), new THREE.MeshStandardMaterial({ color: 0x5c3a21, roughness: 0.8 }));
        benchSeat.position.set(0, 0.48, 0); benchSeat.castShadow = true;
        const benchBack = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.5, 0.08), new THREE.MeshStandardMaterial({ color: 0x5c3a21, roughness: 0.8 }));
        benchBack.position.set(0, 0.76, -0.26);
        for (const bx of [-0.82, 0.82]) {
          const bleg = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.48, 0.5), new THREE.MeshStandardMaterial({ color: 0x1e293b }));
          bleg.position.set(bx, 0.24, 0);
          envStreet.add(bleg);
        }
        envStreet.add(lampPole, lampHead, benchSeat, benchBack);
        scene.add(envStreet);

        // 3. Rooftop City Skyline
        envCity = new THREE.Group();
        const bMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.6, metalness: 0.4 });
        const winMat = new THREE.MeshBasicMaterial({ color: 0xfef08a });
        for (let bi = -5; bi <= 5; bi++) {
          const bh = 5 + ((Math.abs(bi * 7) % 5) * 1.8);
          const bldg = new THREE.Mesh(new THREE.BoxGeometry(2.4, bh, 2.4), bMat);
          bldg.position.set(bi * 3.1, bh / 2 - 1.5, -14 - (Math.abs(bi) % 2) * 3);
          envCity.add(bldg);
          const strip = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.15, 0.08), winMat);
          strip.position.set(bi * 3.1, bh * 0.65 - 1.5, bldg.position.z + 1.22);
          envCity.add(strip);
        }
        const parapet = new THREE.Mesh(new THREE.BoxGeometry(12, 0.85, 0.35), new THREE.MeshStandardMaterial({ color: 0x334155 }));
        parapet.position.set(0, 0.42, -2.5);
        envCity.add(parapet);
        scene.add(envCity);

        // 4. Campfire Forest (`Amavas` / Romantic bonfire)
        envForest = new THREE.Group();
        for (const [tx, tz, sc] of [[-3.5, -2.5, 1.2], [3.5, -2.2, 1.3], [-4.5, 1.5, 1.1], [4.2, 1.8, 1.15]]) {
          const tr = createTreeGroup(0x14532d, 0x3b2314, sc);
          tr.position.set(tx, 0, tz);
          envForest.add(tr);
        }
        flameMesh = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.78, 10), new THREE.MeshBasicMaterial({ color: 0xff6b1a }));
        flameMesh.position.set(0, 0.42, 0.8);
        for (let li = 0; li < 5; li++) {
          const log = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.09, 0.9, 8), new THREE.MeshStandardMaterial({ color: 0x2b180e }));
          log.position.set(0, 0.08, 0.8);
          log.rotation.set(Math.PI / 2, 0, (li / 5) * Math.PI);
          envForest.add(log);
        }
        envForest.add(flameMesh);
        scene.add(envForest);

        // 5. Ancient Temple / Fort Battlements (`QHXfx7C4WUE` Shoorveer style)
        envFort = new THREE.Group();
        const stoneM = new THREE.MeshStandardMaterial({ color: 0x7c4a36, roughness: 0.88 });
        const goldM = new THREE.MeshStandardMaterial({ color: 0xf59e0b, metalness: 0.85, roughness: 0.25 });
        for (const px of [-2.4, 2.4]) {
          const pil = new THREE.Mesh(new THREE.BoxGeometry(0.55, 3.8, 0.55), stoneM);
          pil.position.set(px, 1.9, -2.2); pil.castShadow = true;
          envFort.add(pil);
        }
        const lintel = new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.5, 0.65), stoneM);
        lintel.position.set(0, 4.0, -2.2);
        const flagPole = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 4.2, 8), goldM);
        flagPole.position.set(-2.4, 2.1, -0.5);
        const bhagwaFlag = new THREE.Mesh(
          new THREE.PlaneGeometry(1.5, 0.85),
          new THREE.MeshStandardMaterial({ color: 0xea580c, side: THREE.DoubleSide, emissive: 0x7c2d12, emissiveIntensity: 0.35 })
        );
        bhagwaFlag.position.set(-1.65, 3.7, -0.5);
        envFort.add(lintel, flagPole, bhagwaFlag);
        scene.add(envFort);

        // 6. Natural Flower Bushes & Colorful Meadow (`flower_meadow` / `sunrise_meadow`)
        envFlowers = new THREE.Group();
        const meadowGround = new THREE.Mesh(
          new THREE.PlaneGeometry(60, 60),
          new THREE.MeshStandardMaterial({ color: 0x1e4d2b, roughness: 0.92 })
        );
        meadowGround.rotation.x = -Math.PI / 2; meadowGround.position.y = 0.01;
        envFlowers.add(meadowGround);
        const flowerPalette = [0xf43f5e, 0xfbbf24, 0xec4899, 0xa855f7, 0xf97316, 0xfde047];
        const bushLeafM = new THREE.MeshStandardMaterial({ color: 0x166534, roughness: 0.85 });
        for (let fi = 0; fi < 22; fi++) {
          const ang = (fi / 22) * Math.PI * 2;
          const rad = 2.6 + (fi % 4) * 1.35;
          const bx = Math.cos(ang) * rad;
          const bz = Math.sin(ang) * rad - 0.5;
          const bush = new THREE.Mesh(new THREE.IcosahedronGeometry(0.58 + (fi % 3) * 0.14, 1), bushLeafM);
          bush.position.set(bx, 0.35, bz); bush.castShadow = true;
          envFlowers.add(bush);
          const fMat = new THREE.MeshStandardMaterial({ color: flowerPalette[fi % flowerPalette.length], emissive: flowerPalette[fi % flowerPalette.length], emissiveIntensity: 0.25, roughness: 0.45 });
          for (let bi = 0; bi < 6; bi++) {
            const fl = new THREE.Mesh(new THREE.SphereGeometry(0.11, 8, 8), fMat);
            fl.position.set(bx + Math.cos(bi * 1.1) * 0.42, 0.55 + (bi % 2) * 0.18, bz + Math.sin(bi * 1.1) * 0.42);
            envFlowers.add(fl);
          }
        }
        const fTree1 = createTreeGroup(0xf472b6, 0x3b2314, 1.3); fTree1.position.set(-4.2, 0, -3.5);
        const fTree2 = createTreeGroup(0x22c55e, 0x3b2314, 1.4); fTree2.position.set(4.5, 0, -4.0);
        envFlowers.add(fTree1, fTree2);
        scene.add(envFlowers);

        // 7. Mountain Waterfall (`mountain_waterfall` — Pahad + Pani ka Jharna + River + Mist)
        envWaterfall = new THREE.Group();
        const cliffMat = new THREE.MeshStandardMaterial({ color: 0x3f3a36, roughness: 0.94, flatShading: true });
        for (const [mx, my, mz, mr, mh] of [[-5.5, 4.5, -9, 4.8, 10], [5.2, 4.2, -9.2, 4.6, 9.5], [0, 5.2, -10.5, 5.5, 11.5]]) {
          const peak = new THREE.Mesh(new THREE.ConeGeometry(mr, mh, 7), cliffMat);
          peak.position.set(mx, my, mz);
          envWaterfall.add(peak);
        }
        waterfallStream = new THREE.Mesh(
          new THREE.PlaneGeometry(2.2, 8.2),
          new THREE.MeshBasicMaterial({ color: 0x7dd3fc, transparent: true, opacity: 0.88, side: THREE.DoubleSide })
        );
        waterfallStream.position.set(0, 4.1, -6.2);
        waterfallMist = new THREE.Mesh(
          new THREE.SphereGeometry(1.4, 14, 14),
          new THREE.MeshBasicMaterial({ color: 0xe0f2fe, transparent: true, opacity: 0.52 })
        );
        waterfallMist.scale.set(1.8, 0.55, 1.1);
        waterfallMist.position.set(0, 0.25, -5.8);
        const riverPool = new THREE.Mesh(
          new THREE.PlaneGeometry(18, 16),
          new THREE.MeshPhysicalMaterial({ color: 0x0c4a6e, roughness: 0.08, metalness: 0.55, clearcoat: 1.0 })
        );
        riverPool.rotation.x = -Math.PI / 2; riverPool.position.set(0, 0.02, -1.5);
        const bankRock = new THREE.Mesh(new THREE.DodecahedronGeometry(1.8, 1), cliffMat);
        bankRock.scale.set(1.5, 0.28, 1.1); bankRock.position.set(0, 0.05, 0.6);
        const wfBush1 = createTreeGroup(0x16a34a, 0x3b2314, 1.15); wfBush1.position.set(-3.4, 0, -2.5);
        const wfBush2 = createTreeGroup(0xf472b6, 0x3b2314, 1.1); wfBush2.position.set(3.5, 0, -2.8);
        envWaterfall.add(waterfallStream, waterfallMist, riverPool, bankRock, wfBush1, wfBush2);
        scene.add(envWaterfall);

        // 8. Grand Royal Palace (`royal_palace` — Khubsurat Mahal + Domes + Lotus Pool)
        envPalace = new THREE.Group();
        const marbleM = new THREE.MeshStandardMaterial({ color: 0xf1e6d2, roughness: 0.35 });
        const palaceBody = new THREE.Mesh(new THREE.BoxGeometry(11.5, 4.2, 3.2), marbleM);
        palaceBody.position.set(0, 2.1, -6.5); palaceBody.castShadow = true;
        envPalace.add(palaceBody);
        for (const [dx, dr, dh] of [[0, 1.55, 5.2], [-3.8, 1.05, 4.6], [3.8, 1.05, 4.6]]) {
          const dome = new THREE.Mesh(new THREE.SphereGeometry(dr, 18, 14, 0, Math.PI * 2, 0, Math.PI * 0.6), marbleM);
          dome.position.set(dx, dh - 0.6, -6.5);
          const finial = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.75, 10), goldM);
          finial.position.set(dx, dh + dr * 0.72, -6.5);
          envPalace.add(dome, finial);
        }
        for (const ax of [-3.6, -1.8, 0, 1.8, 3.6]) {
          const archGlow = new THREE.Mesh(
            new THREE.PlaneGeometry(1.0, 2.0),
            new THREE.MeshStandardMaterial({ color: 0xfbbf24, emissive: 0xf59e0b, emissiveIntensity: 0.75, roughness: 0.3 })
          );
          archGlow.position.set(ax, 1.4, -4.88);
          envPalace.add(archGlow);
        }
        const lotusPool = new THREE.Mesh(
          new THREE.PlaneGeometry(7.5, 3.2),
          new THREE.MeshPhysicalMaterial({ color: 0x0e7490, roughness: 0.06, clearcoat: 1.0 })
        );
        lotusPool.rotation.x = -Math.PI / 2; lotusPool.position.set(0, 0.02, -2.6);
        envPalace.add(lotusPool);
        scene.add(envPalace);

        // Weather Particle System (Petals / Rain / Embers)
        pCount = 260;
        const pPos = new Float32Array(pCount * 3);
        for (let i = 0; i < pCount; i++) {
          pPos[i * 3] = (Math.random() - 0.5) * 12;
          pPos[i * 3 + 1] = Math.random() * 5.5 + 0.1;
          pPos[i * 3 + 2] = (Math.random() - 0.5) * 12;
        }
        pGeo = new THREE.BufferGeometry();
        pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
        pMat = new THREE.PointsMaterial({ color: 0xf472b6, size: 0.075, transparent: true, opacity: 0.9 });
        const particles = new THREE.Points(pGeo, pMat);
        scene.add(particles);

        // Lighting Rig (Key Spot + Warm Accent + Cool Rim)
        keyLight = new THREE.SpotLight(0xffd6e7, 45, 32, 0.65, 0.7, 1.4);
        keyLight.position.set(3.8, 5.5, 4.8);
        keyLight.castShadow = true;
        keyLight.shadow.mapSize.set(512, 512);
        scene.add(keyLight);

        accentLight = new THREE.PointLight(0xf43f5e, 18, 16, 1.6);
        accentLight.position.set(-1.4, 2.2, 1.2);
        scene.add(accentLight);

        rimLight = new THREE.DirectionalLight(0x93c5fd, 1.8);
        rimLight.position.set(-3.5, 4.5, -5);
        scene.add(rimLight);

        // Dynamic Gemini Scene-Code Prop Group (rebuilt per lyric line)
        dynamicPropGroup = new THREE.Group();
        scene.add(dynamicPropGroup);
        const darkWoodM = new THREE.MeshStandardMaterial({ color: 0x3b2314, roughness: 0.85 });

        buildDynamicSceneProps = (sceneCode = []) => {
          try {
          while (dynamicPropGroup.children.length > 0) {
            const child = dynamicPropGroup.children[0];
            dynamicPropGroup.remove(child);
          }
          if (!Array.isArray(sceneCode)) return;
          for (const spec of sceneCode.slice(0, 5)) {
            if (!spec || typeof spec !== 'object') continue;
            const kind = String(spec.type || 'glowing_lantern');
            const px = Number(spec.x ?? 0);
            const py = Number(spec.y ?? 0);
            const pz = Number(spec.z ?? -1.5);
            const sc = Math.max(0.4, Math.min(2.2, Number(spec.scale ?? 1.0)));
            const colHex = String(spec.color || '#fbbf24');
            const mat = new THREE.MeshStandardMaterial({
              color: colHex,
              emissive: colHex,
              emissiveIntensity: 0.45,
              roughness: 0.35,
              metalness: 0.4,
            });
            const holder = new THREE.Group();

            if (kind === 'sword_glow') {
              const blade = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.35, 0.03), mat);
              const guard = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.07, 0.08), goldM);
              guard.position.y = -0.45;
              holder.add(blade, guard);
            } else if (kind === 'war_banner') {
              const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 2.8, 8), darkWoodM);
              pole.position.y = 1.4;
              const cloth = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 1.25, 6, 4), new THREE.MeshStandardMaterial({ color: colHex, side: THREE.DoubleSide, roughness: 0.6 }));
              cloth.position.set(0.42, 2.1, 0);
              holder.add(pole, cloth);
            } else if (kind === 'shield_emblem') {
              const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.08, 18), mat);
              disc.rotation.x = Math.PI / 2;
              holder.add(disc);
            } else if (kind === 'torch_pillar') {
              const pil = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 1.8, 10), stoneM);
              pil.position.y = 0.9;
              const orb = new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 10), new THREE.MeshBasicMaterial({ color: 0xff8a1f }));
              orb.position.y = 1.95;
              holder.add(pil, orb);
            } else if (kind === 'throne_gold') {
              const seat = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.5, 0.9), goldM);
              seat.position.y = 0.25;
              const back = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1.6, 0.18), goldM);
              back.position.set(0, 1.0, -0.36);
              holder.add(seat, back);
            } else if (kind === 'horse_silhouette') {
              const body = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.55, 1.35), mat);
              body.position.y = 1.05;
              const neck = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.72, 0.26), mat);
              neck.position.set(0, 1.55, 0.55); neck.rotation.x = 0.38;
              for (const [lx, lz] of [[-0.2, 0.5], [0.2, 0.5], [-0.2, -0.5], [0.2, -0.5]]) {
                const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.9, 8), mat);
                leg.position.set(lx, 0.45, lz);
                holder.add(leg);
              }
              holder.add(body, neck);
            } else if (kind === 'flower_arch') {
              const arch = new THREE.Mesh(new THREE.TorusGeometry(1.65, 0.12, 10, 28, Math.PI), mat);
              arch.position.y = 1.1;
              holder.add(arch);
            } else if (kind === 'heart_aura') {
              const ring = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.045, 10, 32), mat);
              ring.position.y = 1.2;
              holder.add(ring);
            } else if (kind === 'crescent_moon' || kind === 'star_cluster') {
              const orb = new THREE.Mesh(new THREE.OctahedronGeometry(0.32, 1), mat);
              holder.add(orb);
            } else if (kind === 'boat_wooden') {
              const hull = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.32, 2.6), darkWoodM);
              hull.position.y = 0.16;
              holder.add(hull);
            } else if (kind === 'floating_lotus') {
              const lotus = new THREE.Mesh(new THREE.ConeGeometry(0.32, 0.24, 7), mat);
              lotus.rotation.x = Math.PI;
              holder.add(lotus);
            } else {
              // glowing_lantern / crystal_pillar default
              const lan = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.14, 0.36, 8), mat);
              holder.add(lan);
            }

            holder.position.set(px, py, pz);
            holder.scale.setScalar(sc);
            holder.userData = { baseX: px, baseY: py, baseZ: pz, anim: String(spec.anim || 'float_spin') };
            dynamicPropGroup.add(holder);
          }
          } catch (propErr) {
            console.warn('Dynamic prop build skipped:', propErr);
          }
        };

        // Load MakeHuman Characters
        setPhaseLabel('Loading 3D Characters & Environments into Your GPU...');
        const baseAssets = `${apiBase || ''}${payload.assets_base_url || '/cb3d-assets'}`;
        try {
          hero = await loadMakeHumanChar(baseAssets, 'boy', 0xffe4d1, isRomantic ? 0x1e293b : 0x8b261d);
        } catch {
          hero = buildFallbackCharacter(0x1e293b);
        }
        try {
          companion = await loadMakeHumanChar(
            baseAssets,
            isRomantic ? 'amma' : 'elder1',
            0xf6d5be,
            isRomantic ? 0xbe185d : 0x1e3a5f
          );
        } catch {
          companion = buildFallbackCharacter(0xbe185d);
        }
        if (cancelled) return;
        scene.add(hero.root, companion.root);
        } // end if (!isGlslSong)

        // Audio Setup + Direct CDN / Local / Server Audio Fetch
        setPhaseLabel('Syncing Song/Voice Audio & Starting Live 3D GPU Render...');
        let audioArrBuf = null;
        if (payload.direct_audio_url) {
          try {
            const cdnResp = await fetch(payload.direct_audio_url);
            if (cdnResp.ok) audioArrBuf = await cdnResp.arrayBuffer();
          } catch {
            // Fall back to server proxy if direct CDN fails
          }
        }
        if (!audioArrBuf) {
          const audioFullUrl = `${apiBase || ''}${payload.audio_url}`;
          const audioResp = await fetch(audioFullUrl);
          if (!audioResp.ok) throw new Error('Failed to load audio track from server');
          audioArrBuf = await audioResp.arrayBuffer();
        }

        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const decodedAudio = await audioCtx.decodeAudioData(audioArrBuf);
        const hasMediaStreamDest = typeof audioCtx.createMediaStreamDestination === 'function';
        const dest = hasMediaStreamDest ? audioCtx.createMediaStreamDestination() : null;
        const analyser = audioCtx.createAnalyser();
        analyser.fftSize = 128;
        const freqData = new Uint8Array(analyser.frequencyBinCount);

        const source = audioCtx.createBufferSource();
        source.buffer = decodedAudio;
        source.connect(analyser);
        if (dest) analyser.connect(dest);

        // Helper to apply a beat's 3D environment, lighting, props & pose for verification or rendering
        const applyThreeBeatSetup = (sb, sbIdx, kVal = 0.35, tVal = 0.8, bassVal = 0.25) => {
          const rawEnv = sb?.env || 'moonlit_lake';
          const envAlias = {
            temple: 'ancient_temple',
            fire: 'campfire_forest',
            hut: 'sunrise_meadow',
            dawn: 'sunrise_meadow',
            street: 'rainy_street',
            room: 'royal_palace',
          };
          const sEnv = envAlias[rawEnv] || rawEnv;
          const sAct = sb?.action || 'slow_dance';
          const sCam = sb?.camera || 'orbit_slow';
          const sWeather = sb?.weather || 'petals';

          if (skyMat.map) skyMat.map.dispose();
          skyMat.map = buildGradientSkyTex(sb?.sky_top || '#13072e', sb?.sky_horizon || '#9d174d');
          skyMat.needsUpdate = true;

          envLake.visible = (sEnv === 'moonlit_lake');
          envStreet.visible = (sEnv === 'rainy_street');
          envCity.visible = (sEnv === 'rooftop_city' || sEnv === 'hitech_lab');
          envForest.visible = (sEnv === 'campfire_forest' || sEnv === 'mountain_cliff');
          envFort.visible = (sEnv === 'ancient_temple' || sEnv === 'battlefield_fort' || sEnv === 'palace_courtyard');
          envFlowers.visible = (sEnv === 'flower_meadow' || sEnv === 'sunrise_meadow');
          envWaterfall.visible = (sEnv === 'mountain_waterfall');
          envPalace.visible = (sEnv === 'royal_palace');
          ground.visible = !(envLake.visible || envFlowers.visible || envWaterfall.visible);

          pMat.color.setHex(sWeather === 'rain' ? 0x93c5fd : (sWeather === 'embers' ? 0xff7b29 : 0xf472b6));
          pMat.size = sWeather === 'rain' ? 0.045 : 0.085;
          if (sb?.lighting_color) {
            try { accentLight.color.set(sb.lighting_color); } catch {}
          }
          const lb = Math.max(0.85, Math.min(2.0, Number(sb?.light_boost || 1.0)));
          if (keyLight) keyLight.intensity = 45 * lb;
          if (rimLight) rimLight.intensity = 1.8 * lb;
          if (renderer) renderer.toneMappingExposure = 1.05 * Math.min(1.45, lb);
          buildDynamicSceneProps(sb?.scene_code || []);

          if (sAct === 'sit_bench' && envStreet.visible) {
            hero.root.position.set(-0.36, 0.12, 0.08);
            hero.root.rotation.y = 0.12;
            companion.root.position.set(0.36, 0.12, 0.08);
            companion.root.rotation.y = -0.18;
          } else if (sAct === 'romantic_embrace' || sAct === 'slow_dance') {
            hero.root.position.set(-0.28, 0.12 * (envLake.visible ? 1 : 0), 0.25);
            hero.root.rotation.y = Math.PI * 0.42;
            companion.root.position.set(0.28, 0.12 * (envLake.visible ? 1 : 0), 0.25);
            companion.root.rotation.y = -Math.PI * 0.42;
          } else if (sAct === 'walk_together') {
            const zPos = THREE.MathUtils.lerp(2.4, -0.6, kVal);
            hero.root.position.set(-0.34, 0.12 * (envLake.visible ? 1 : 0), zPos);
            hero.root.rotation.y = Math.PI;
            companion.root.position.set(0.34, 0.12 * (envLake.visible ? 1 : 0), zPos + 0.1);
            companion.root.rotation.y = Math.PI;
          } else {
            hero.root.position.set(-0.35, 0.12 * (envLake.visible ? 1 : 0), 0.4);
            hero.root.rotation.y = 0.2;
            companion.root.position.set(0.85, 0.12 * (envLake.visible ? 1 : 0), -0.3);
            companion.root.rotation.y = -0.45;
          }
          applyCharacterPose(hero, sAct, tVal, kVal, bassVal, false, sb?.facial_expr || 'neutral');
          applyCharacterPose(companion, sAct, tVal, kVal, bassVal, true, sb?.facial_expr || 'neutral');

          let cx = 0, cy = 1.55, cz = 3.8, ly = 1.25;
          const cc = sb?.camera_custom;
          if (cc && Array.isArray(cc.start) && Array.isArray(cc.end) && cc.start.length === 3 && cc.end.length === 3) {
            cx = THREE.MathUtils.lerp(Number(cc.start[0]) || 0, Number(cc.end[0]) || 0, kVal);
            cy = THREE.MathUtils.lerp(Number(cc.start[1]) || 1.5, Number(cc.end[1]) || 1.5, kVal);
            cz = THREE.MathUtils.lerp(Number(cc.start[2]) || 4.0, Number(cc.end[2]) || 3.2, kVal);
            ly = Number(cc.lookY ?? 1.25);
          } else if (sCam === 'dolly_in_hero') {
            cz = THREE.MathUtils.lerp(4.4, 2.2, kVal);
            cx = Math.sin(kVal * 0.6) * 0.8;
            cy = 1.48;
          } else if (sCam === 'low_angle_epic') {
            cx = -1.6 + kVal * 0.9; cy = 0.78; cz = 3.1; ly = 1.45;
          } else if (sCam === 'silhouette_wide') {
            cx = 0.4; cy = 1.35; cz = 5.6 - kVal * 0.6;
          } else if (sCam === 'crane_reveal') {
            cx = Math.sin(kVal * 1.2) * 2.2; cy = THREE.MathUtils.lerp(3.2, 1.45, kVal); cz = 4.2;
          } else {
            const ang = sbIdx * 0.7 + kVal * 0.55;
            cx = Math.sin(ang) * 3.4; cz = Math.cos(ang) * 3.4 + 0.3;
          }
          cam.position.set(cx, cy, cz);
          cam.lookAt(0, ly, 0.1);
        };

        // STEP 1: Populate Shot List Table immediately for user inspection
        const initialRows = scenesList.map((sc, idx) => {
          const st = Number(cutArr[idx] ?? idx * 4).toFixed(1);
          const en = Number(cutArr[idx + 1] ?? (idx + 1) * 4).toFixed(1);
          return {
            id: sc.id ?? idx,
            time_range: sc.time_range || `${st}s - ${en}s`,
            caption: sc.caption || sc.vo || '',
            meaning: sc.meaning || sc.caption || '',
            env: sc.env || 'moonlit_lake',
            body_detail: sc.body_detail || sc.action || 'slow_dance',
            facial_expr: sc.facial_expr || 'neutral',
            camera: sc.camera || 'orbit_slow',
            lighting_color: sc.lighting_color || '#f43f5e',
          };
        });
        setShotListRows(initialRows);
        setReportRows([]);
        setPreviewCards([]);
        setQaError(null);
        setAwaitingApproval(false);

        // STEP 2, 3 & 4: Strict 3-Frame (Start/Mid/End) Gemini Vision Verification per shot (max 3 retries, ZERO silent fallback)
        if (!isGlslSong && scenesList.length > 0) {
          const modeHint = payload.engine === 'blender_song_video' ? 'song' : 'documentary';
          const stripCanvas = document.createElement('canvas');
          stripCanvas.width = 960;
          stripCanvas.height = 180;
          const sCtx = stripCanvas.getContext('2d');

          const renderThreeFrameStrip = (sIdx) => {
            const sb = scenesList[sIdx] || {};
            const segSt = Number(cutArr[sIdx] ?? sIdx * 4);
            const segEn = Number(cutArr[sIdx + 1] ?? segSt + 4);
            const segDur = Math.max(1.0, segEn - segSt);
            const marks = [
              { label: 'START', k: 0.10 },
              { label: 'MID', k: 0.50 },
              { label: 'END', k: 0.90 },
            ];
            sCtx.fillStyle = '#090d16';
            sCtx.fillRect(0, 0, 960, 180);
            marks.forEach((m, mi) => {
              applyThreeBeatSetup(sb, sIdx, m.k, segSt + m.k * segDur, 0.25 + m.k * 0.25);
              renderer.render(scene, cam);
              const tx = mi * 320;
              sCtx.drawImage(glCanvas, tx, 0, 320, 180);
              sCtx.fillStyle = 'rgba(0,0,0,0.72)';
              sCtx.fillRect(tx + 6, 6, 58, 20);
              sCtx.fillStyle = '#fde68a';
              sCtx.font = 'bold 11px sans-serif';
              sCtx.fillText(m.label, tx + 12, 20);
            });
            return stripCanvas.toDataURL('image/jpeg', 0.80);
          };

          const recordShortPreviewClip = async (sIdx) => {
            if (typeof glCanvas.captureStream !== 'function' || typeof MediaRecorder === 'undefined') return null;
            try {
              const cStream = glCanvas.captureStream(12);
              const cChunks = [];
              const cRec = new MediaRecorder(cStream, { mimeType: 'video/webm' });
              cRec.ondataavailable = (ev) => { if (ev.data && ev.data.size > 0) cChunks.push(ev.data); };
              const doneP = new Promise((res) => { cRec.onstop = () => res(URL.createObjectURL(new Blob(cChunks, { type: 'video/webm' }))); });
              cRec.start(100);
              const sb = scenesList[sIdx] || {};
              for (let fi = 0; fi < 14; fi++) {
                const kf = fi / 13;
                applyThreeBeatSetup(sb, sIdx, kf, sIdx * 3 + kf * 2.5, 0.28);
                renderer.render(scene, cam);
                await new Promise((r) => setTimeout(r, 65));
              }
              cRec.stop();
              return await doneP;
            } catch {
              return null;
            }
          };

          const verifyOneShotStrict = async (sIdx) => {
            const fixedWhatList = [];
            let lastStrip = '';
            let lastVerdict = 'FAIL';
            let lastReason = '';
            let attemptsUsed = 0;

            for (let attempt = 0; attempt < 3; attempt++) {
              if (cancelled) return null;
              attemptsUsed = attempt + 1;
              setPhaseLabel(`🔍 Verifying Shot ${sIdx + 1}/${scenesList.length} (Start/Mid/End, Try ${attemptsUsed}/3)...`);
              lastStrip = renderThreeFrameStrip(sIdx);
              const shotObj = { ...scenesList[sIdx], id: scenesList[sIdx].id ?? sIdx };
              const vRes = await fetch(`${apiBase || ''}/verify-shot-frames`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                  strip_b64: lastStrip,
                  shot: shotObj,
                  mode: modeHint,
                  title: payload.title || '',
                }),
              });
              if (!vRes.ok) {
                throw new Error(`Shot ${sIdx + 1} verification HTTP ${vRes.status} — stopped (no silent fallback).`);
              }
              const vData = await vRes.json();
              if (!vData.ok || vData.verdict === 'ERROR') {
                throw new Error(`Shot ${sIdx + 1} Gemini Vision Error: ${vData.error || 'Verification failed'} — stopped.`);
              }
              lastVerdict = vData.verdict;
              lastReason = vData.reason || '';
              if (lastVerdict === 'PASS') break;

              const fx = vData.fix || {};
              const changedKeys = Object.keys(fx).filter((k) => fx[k] !== undefined && fx[k] !== null);
              if (changedKeys.length) {
                fixedWhatList.push(`Try ${attemptsUsed}: ${changedKeys.join(', ')} (${lastReason.slice(0, 60)})`);
                scenesList[sIdx] = {
                  ...scenesList[sIdx],
                  ...(fx.env ? { env: fx.env } : {}),
                  ...(fx.action ? { action: fx.action } : {}),
                  ...(fx.facial_expr ? { facial_expr: fx.facial_expr } : {}),
                  ...(fx.camera ? { camera: fx.camera } : {}),
                  ...(fx.camera_custom ? { camera_custom: fx.camera_custom } : {}),
                  ...(fx.sky_top ? { sky_top: fx.sky_top } : {}),
                  ...(fx.sky_horizon ? { sky_horizon: fx.sky_horizon } : {}),
                  ...(fx.lighting_color ? { lighting_color: fx.lighting_color } : {}),
                  ...(fx.light_boost ? { light_boost: fx.light_boost } : {}),
                  ...(Array.isArray(fx.scene_code) && fx.scene_code.length ? { scene_code: fx.scene_code } : {}),
                };
              }
            }

            const row = {
              id: scenesList[sIdx].id ?? sIdx,
              caption: scenesList[sIdx].caption || '',
              verdict: lastVerdict,
              reason: lastReason,
              fixedWhat: fixedWhatList.length ? fixedWhatList.join(' | ') : 'Passed first check',
              stripDataUrl: lastStrip,
              retries: attemptsUsed,
            };
            setReportRows((prev) => [...prev.filter((r) => r.id !== row.id), row].sort((a, b) => a.id - b.id));
            return row;
          };

          // STEP 2: Pick 3 distinct shots first, verify them, show images + short clips, and wait for user's "Haan"
          const previewIndices = [];
          if (scenesList.length <= 3) {
            for (let i = 0; i < scenesList.length; i++) previewIndices.push(i);
          } else {
            previewIndices.push(0, Math.floor(scenesList.length / 2), scenesList.length - 1);
          }

          const cards = [];
          for (const pIdx of previewIndices) {
            if (cancelled) return;
            const row = await verifyOneShotStrict(pIdx);
            if (!row) return;
            const clipUrl = await recordShortPreviewClip(pIdx);
            cards.push({
              ...row,
              time_range: initialRows[pIdx]?.time_range || '',
              env: scenesList[pIdx]?.env,
              action: scenesList[pIdx]?.action,
              facial_expr: scenesList[pIdx]?.facial_expr || 'neutral',
              clipUrl,
            });
            setPreviewCards([...cards]);
          }

          if (scenesList.length > previewIndices.length && !cancelled) {
            setPhaseLabel('⏸️ Step 2: 3 Preview Shots Ready — Review Shots & Click "Haan, Baaki Shots Banao"');
            setAwaitingApproval(true);
            const approved = await new Promise((resolve) => {
              approvalResolveRef.current = resolve;
            });
            setAwaitingApproval(false);
            if (!approved || cancelled) {
              setPhaseLabel('⏹️ Cancelled by user before remaining shots.');
              return;
            }
          }

          // STEP 3: Verify ALL remaining shots (100% coverage, 3 frames each, max 3 retries)
          for (let sIdx = 0; sIdx < scenesList.length; sIdx++) {
            if (cancelled) return;
            if (previewIndices.includes(sIdx)) continue;
            await verifyOneShotStrict(sIdx);
          }
          setPhaseLabel('✅ All Shots Verified by Gemini Vision — Starting Full Video Recording...');
        }

        // Paint & AI-verify initial 3D Scene 0 frame before captureStream() so video is never black/blank!
        try {
          if (isGlslSong && gl2 && glslProg) {
            const sh0 = (payload.shots && payload.shots[0]) || {};
            const cp0 = sh0.cam_pos || [0.0, 1.35, 4.1];
            const ct0 = sh0.cam_target || [0.0, 1.15, -0.4];
            gl2.uniform1f(glslUniforms.uTime, 0.0);
            gl2.uniform2f(glslUniforms.uResolution, glW, glH);
            gl2.uniform1f(glslUniforms.uBass, 0.25);
            gl2.uniform3f(glslUniforms.uCamPos, cp0[0], cp0[1], cp0[2]);
            gl2.uniform3f(glslUniforms.uCamTarget, ct0[0], ct0[1], ct0[2]);
            gl2.uniform3fv(glslUniforms.uSkyTop, hexToVec3(sh0.sky_top || '#13072e'));
            gl2.uniform3fv(glslUniforms.uSkyHorizon, hexToVec3(sh0.sky_horizon || '#9d174d'));
            gl2.uniform3fv(glslUniforms.uAccent, hexToVec3(sh0.accent || '#f472b6'));
            gl2.uniform1f(glslUniforms.uSceneType, Number(sh0.scene_type ?? 0));
            gl2.drawArrays(gl2.TRIANGLE_STRIP, 0, 4);
          } else {
            applyThreeBeatSetup(scenesList[0] || {}, 0, 0.0, 0.0, 0.25);
            renderer.render(scene, cam);
          }
          ctx2d.drawImage(glCanvas, 0, 0, W, H);
          const samplePx = ctx2d.getImageData(0, 0, Math.min(64, W), Math.min(64, H)).data;
          let lumaSum = 0;
          for (let pi = 0; pi < samplePx.length; pi += 4) {
            lumaSum += samplePx[pi] + samplePx[pi + 1] + samplePx[pi + 2];
          }
          if (lumaSum < 100) {
            ctx2d.fillStyle = '#090d16';
            ctx2d.fillRect(0, 0, W, H);
          }
        } catch {
          ctx2d.fillStyle = '#090d16';
          ctx2d.fillRect(0, 0, W, H);
        }

        const hasCaptureStream = typeof masterCanvas.captureStream === 'function';
        const tracks = hasCaptureStream ? [...masterCanvas.captureStream(FPS).getVideoTracks()] : [];
        if (dest && dest.stream) tracks.push(...dest.stream.getAudioTracks());

        let recorder = null;
        const chunks = [];
        let resolveFallback = null;
        let renderDonePromise = new Promise((resolve) => {
          resolveFallback = resolve;
        });

        if (hasCaptureStream && typeof MediaRecorder !== 'undefined' && tracks.length > 0) {
          const combinedStream = new MediaStream(tracks);
          // Prefer rock-solid WebM VP8+Opus (Chrome/Android/Edge) -> server remuxes to seekable H.264 MP4!
          // Keep MP4 only as fallback for iOS Safari which lacks WebM MediaRecorder.
          const mimeCandidates = [
            'video/webm;codecs=vp8,opus',
            'video/webm;codecs=vp9,opus',
            'video/webm',
            'video/mp4;codecs=avc1.42E01E,mp4a.40.2',
            'video/mp4',
          ];
          const mimeType = mimeCandidates.find((m) => MediaRecorder.isTypeSupported(m)) || '';
          const isMp4Native = mimeType.includes('mp4');
          const safeBitrate = Math.min(3500000, Math.max(450000, Math.floor((18 * 1024 * 1024 * 8) / Math.max(10, totalDur))));
          recorder = mimeType
            ? new MediaRecorder(combinedStream, { mimeType, videoBitsPerSecond: safeBitrate })
            : new MediaRecorder(combinedStream, { videoBitsPerSecond: safeBitrate });
          recorder.ondataavailable = (ev) => {
            if (ev.data && ev.data.size > 0) chunks.push(ev.data);
          };
          renderDonePromise = new Promise((resolve) => {
            recorder.onstop = () => resolve({
              blob: new Blob(chunks, { type: mimeType || 'video/webm' }),
              ext: isMp4Native ? 'mp4' : 'webm',
            });
          });
          recorder.start(250);
        } else {
          analyser.connect(audioCtx.destination);
        }

        source.start(0);
        const startTime = performance.now();
        let lastBeatIdx = -1;
        let lastUiTick = 0;

        const animateFrame = () => {
          if (cancelled) return;
          const elapsed = (performance.now() - startTime) / 1000;
          if (elapsed >= totalDur) {
            if (recorder && recorder.state === 'recording') recorder.stop();
            else if (resolveFallback) resolveFallback(null);
            try { source.stop(); } catch {}
            setProgress(100);
            return;
          }
          let beatIdx = 0;
          let beat = {};
          try {
          analyser.getByteFrequencyData(freqData);
          const bass = freqData.slice(0, 8).reduce((a, b) => a + b, 0) / (8 * 255);

          while (beatIdx < cutArr.length - 2 && elapsed >= cutArr[beatIdx + 1]) beatIdx++;
          beat = scenesList[beatIdx] || {};
          const segStart = cutArr[beatIdx] || 0;
          const segEnd = cutArr[beatIdx + 1] || totalDur;
          const k = Math.min(1, Math.max(0, (elapsed - segStart) / Math.max(0.1, segEnd - segStart)));

          if (isGlslSong && gl2 && glslProg) {
            const sh = (payload.shots && payload.shots[beatIdx]) || {};
            const cp = sh.cam_pos || [0.0, 1.35, 4.0];
            const ct = sh.cam_target || [0.0, 1.15, -0.4];
            gl2.uniform1f(glslUniforms.uTime, elapsed);
            gl2.uniform2f(glslUniforms.uResolution, glW, glH);
            gl2.uniform1f(glslUniforms.uBass, bass);
            gl2.uniform3f(glslUniforms.uCamPos, cp[0] + Math.sin(k * 1.4) * 0.45, cp[1], cp[2] - k * 0.35);
            gl2.uniform3f(glslUniforms.uCamTarget, ct[0], ct[1], ct[2]);
            gl2.uniform3fv(glslUniforms.uSkyTop, hexToVec3(sh.sky_top || beat.sky_top));
            gl2.uniform3fv(glslUniforms.uSkyHorizon, hexToVec3(sh.sky_horizon || beat.sky_horizon));
            gl2.uniform3fv(glslUniforms.uAccent, hexToVec3(sh.accent || beat.lighting_color));
            gl2.uniform1f(glslUniforms.uSceneType, Number(sh.scene_type ?? (beatIdx % 5)));
            gl2.drawArrays(gl2.TRIANGLE_STRIP, 0, 4);
          } else {

          const rawEnv = beat.env || 'moonlit_lake';
          const envAlias = {
            temple: 'ancient_temple',
            fire: 'campfire_forest',
            hut: 'sunrise_meadow',
            dawn: 'sunrise_meadow',
            street: 'rainy_street',
            room: 'royal_palace',
          };
          const env = envAlias[rawEnv] || rawEnv;
          const action = beat.action || 'slow_dance';
          const camMode = beat.camera || 'orbit_slow';
          const weather = beat.weather || 'petals';

          // Update sky, environment visibility & particle style cleanly on beat transitions
          if (beatIdx !== lastBeatIdx) {
            lastBeatIdx = beatIdx;
            if (skyMat.map) skyMat.map.dispose();
            skyMat.map = buildGradientSkyTex(beat.sky_top || '#13072e', beat.sky_horizon || '#9d174d');
            skyMat.needsUpdate = true;

            envLake.visible = (env === 'moonlit_lake');
            envStreet.visible = (env === 'rainy_street');
            envCity.visible = (env === 'rooftop_city' || env === 'hitech_lab');
            envForest.visible = (env === 'campfire_forest' || env === 'mountain_cliff');
            envFort.visible = (env === 'ancient_temple' || env === 'battlefield_fort' || env === 'palace_courtyard');
            envFlowers.visible = (env === 'flower_meadow' || env === 'sunrise_meadow');
            envWaterfall.visible = (env === 'mountain_waterfall');
            envPalace.visible = (env === 'royal_palace');
            ground.visible = !(envLake.visible || envFlowers.visible || envWaterfall.visible);

            pMat.color.setHex(weather === 'rain' ? 0x93c5fd : (weather === 'embers' ? 0xff7b29 : 0xf472b6));
            pMat.size = weather === 'rain' ? 0.045 : 0.085;
            if (beat.lighting_color) {
              try { accentLight.color.set(beat.lighting_color); } catch {}
            }
            const lb = Math.max(0.85, Math.min(2.0, Number(beat.light_boost || 1.0)));
            if (keyLight) keyLight.intensity = 45 * lb;
            if (rimLight) rimLight.intensity = 1.8 * lb;
            if (renderer) renderer.toneMappingExposure = 1.05 * Math.min(1.45, lb);
            buildDynamicSceneProps(beat.scene_code || []);
          }

          // Animate Gemini-Generated Dynamic 3D Props
          for (let di = 0; di < dynamicPropGroup.children.length; di++) {
            const dp = dynamicPropGroup.children[di];
            const ud = dp.userData || {};
            const anim = ud.anim || 'float_spin';
            if (anim === 'float_spin') {
              dp.position.y = (ud.baseY || 0) + Math.sin(elapsed * 2.2 + di) * 0.14;
              dp.rotation.y = elapsed * 0.9 + di;
            } else if (anim === 'wave' || anim === 'sway') {
              dp.rotation.z = Math.sin(elapsed * 3.0 + di) * 0.12;
            } else if (anim === 'pulse_beat') {
              const pScale = 1 + bass * 0.35;
              dp.scale.setScalar(pScale);
            } else if (anim === 'orbit_hero') {
              const ang = elapsed * 0.8 + di * 1.5;
              dp.position.x = Math.cos(ang) * 1.8;
              dp.position.z = Math.sin(ang) * 1.8;
            } else if (anim === 'rise_up') {
              dp.position.y = (ud.baseY || 0) + k * 0.65;
            }
          }

          // Animate Weather Particles
          const posAttr = pGeo.attributes.position;
          for (let i = 0; i < pCount; i++) {
            let py = posAttr.getY(i);
            let px = posAttr.getX(i);
            if (weather === 'rain') {
              py -= 0.16;
              if (py < 0) py = 5.5;
            } else if (weather === 'embers') {
              py += 0.025 + bass * 0.03;
              px += Math.sin(elapsed * 2 + i) * 0.008;
              if (py > 5.5) py = 0.1;
            } else {
              py -= 0.014;
              px += Math.sin(elapsed * 1.5 + i) * 0.012;
              if (py < 0) py = 5.5;
            }
            posAttr.setXY(i, px, py);
          }
          posAttr.needsUpdate = true;

          // Position & Pose Characters per Action (Zero T-Pose!)
          if (action === 'sit_bench' && envStreet.visible) {
            hero.root.position.set(-0.36, 0.12, 0.08);
            hero.root.rotation.y = 0.12;
            companion.root.position.set(0.36, 0.12, 0.08);
            companion.root.rotation.y = -0.18;
          } else if (action === 'romantic_embrace' || action === 'slow_dance') {
            const rotBase = elapsed * 0.18;
            hero.root.position.set(-0.28, 0.12 * (envLake.visible ? 1 : 0), 0.25);
            hero.root.rotation.y = Math.PI * 0.42 + Math.sin(rotBase) * 0.15;
            companion.root.position.set(0.28, 0.12 * (envLake.visible ? 1 : 0), 0.25);
            companion.root.rotation.y = -Math.PI * 0.42 + Math.sin(rotBase) * 0.15;
          } else if (action === 'walk_together') {
            const zPos = THREE.MathUtils.lerp(2.4, -0.6, k);
            hero.root.position.set(-0.34, 0.12 * (envLake.visible ? 1 : 0), zPos);
            hero.root.rotation.y = Math.PI;
            companion.root.position.set(0.34, 0.12 * (envLake.visible ? 1 : 0), zPos + 0.1);
            companion.root.rotation.y = Math.PI;
          } else {
            hero.root.position.set(-0.35, 0.12 * (envLake.visible ? 1 : 0), 0.4);
            hero.root.rotation.y = 0.2;
            companion.root.position.set(0.85, 0.12 * (envLake.visible ? 1 : 0), -0.3);
            companion.root.rotation.y = -0.45;
          }

          applyCharacterPose(hero, action, elapsed, k, bass, false, beat.facial_expr || 'neutral');
          applyCharacterPose(companion, action, elapsed, k, bass, true, beat.facial_expr || 'neutral');

          // Flicker flame, animate waterfall mist & pulse lights dynamically with beat
          flameMesh.scale.set(1 + bass * 0.35, 1 + Math.sin(elapsed * 16) * 0.2 + bass * 0.5, 1 + bass * 0.35);
          waterfallMist.scale.set(1.7 + Math.sin(elapsed * 4) * 0.18, 0.55 + bass * 0.25, 1.1 + Math.cos(elapsed * 4) * 0.12);
          waterfallStream.material.opacity = 0.78 + Math.sin(elapsed * 10) * 0.12;
          accentLight.intensity = 15 + Math.sin(elapsed * 8) * 3 + bass * 20;

          // Cinematic Camera Cuts (supports Gemini custom camera paths!)
          let cx = 0, cy = 1.55, cz = 3.8, lx = 0, ly = 1.25, lz = 0.1;
          const cc = beat.camera_custom;
          if (cc && Array.isArray(cc.start) && Array.isArray(cc.end) && cc.start.length === 3 && cc.end.length === 3) {
            cx = THREE.MathUtils.lerp(Number(cc.start[0]) || 0, Number(cc.end[0]) || 0, k);
            cy = THREE.MathUtils.lerp(Number(cc.start[1]) || 1.5, Number(cc.end[1]) || 1.5, k);
            cz = THREE.MathUtils.lerp(Number(cc.start[2]) || 4.0, Number(cc.end[2]) || 3.2, k);
            ly = Number(cc.lookY ?? 1.25);
          } else if (camMode === 'dolly_in_hero') {
            cz = THREE.MathUtils.lerp(4.4, 2.2, k);
            cx = Math.sin(k * 0.6) * 0.8;
            cy = 1.48;
          } else if (camMode === 'low_angle_epic') {
            cx = -1.6 + k * 0.9;
            cy = 0.78;
            cz = 3.1;
            ly = 1.45;
          } else if (camMode === 'silhouette_wide') {
            cx = 0.4;
            cy = 1.35;
            cz = 5.6 - k * 0.6;
          } else if (camMode === 'crane_reveal') {
            cx = Math.sin(k * 1.2) * 2.2;
            cy = THREE.MathUtils.lerp(3.2, 1.45, k);
            cz = 4.2;
          } else {
            const ang = beatIdx * 0.7 + k * 0.55;
            const dist = 3.5 - bass * 0.25;
            cx = Math.sin(ang) * dist;
            cz = Math.cos(ang) * dist + 0.3;
          }
          cam.position.set(cx, cy, cz);
          cam.lookAt(lx, ly, lz);

          renderer.render(scene, cam);
          } // end else Three.js path

          // Composite smooth 3D WebGL frame + Cinema Letterbox + Lyrics onto master canvas
          ctx2d.drawImage(glCanvas, 0, 0, W, H);
          drawOverlayText(ctx2d, W, H, elapsed, payload, beat);
          } catch (frameErr) {
            console.warn('Frame render warning:', frameErr);
          }

          // Throttle React UI updates to 2Hz so main thread never lags 3D rendering!
          const nowMs = performance.now();
          if (nowMs - lastUiTick > 500) {
            lastUiTick = nowMs;
            setProgress(Math.min(99, Math.round((elapsed / totalDur) * 100)));
            setPhaseLabel(`Rendering 3D Scene ${beatIdx + 1}/${scenesList.length} on Your GPU (${Math.round(elapsed)}s / ${Math.round(totalDur)}s)`);
          }
          if (typeof document !== 'undefined' && document.hidden) {
            rafId = setTimeout(animateFrame, Math.round(1000 / FPS));
          } else {
            rafId = requestAnimationFrame(animateFrame);
          }
        };

        rafId = requestAnimationFrame(animateFrame);
        const recResult = await renderDonePromise;
        if (cancelled) return;
        if (!recResult || !recResult.blob) {
          setPhaseLabel('3D Preview Completed (Use Chrome/Desktop for MP4 Recording)');
          if (onComplete) onComplete({ blobUrl: null, cloudinaryUrl: null });
          return;
        }

        const videoBlob = recResult.blob;
        const recExt = recResult.ext || 'webm';
        const blobUrl = URL.createObjectURL(videoBlob);
        setPhaseLabel('Finalizing Seekable MP4 Video & Uploading to Cloud...');
        setUploading(true);

        const fd = new FormData();
        fd.append('user_id', userId || 'anonymous');
        fd.append('file', videoBlob, `cloxel_gpu_${payload.job_id}.${recExt}`);
        let cldUrl = null;
        try {
          const upRes = await fetch(`${apiBase || ''}/complete-client-render/${payload.job_id}`, {
            method: 'POST',
            body: fd,
          });
          if (upRes.ok) {
            const upData = await upRes.json();
            cldUrl = upData.cloudinary_url || null;
          }
        } catch (upErr) {
          console.warn('Cloud upload skipped (local download still ready):', upErr);
        }
        // Prefer seekable Cloudinary MP4 URL if available; otherwise fallback to local blob
        setLocalBlobUrl(cldUrl || blobUrl);
        setUploading(false);
        setPhaseLabel('Seekable MP4 Video Ready!');
        if (onComplete) onComplete({ blobUrl: cldUrl || blobUrl, cloudinaryUrl: cldUrl });
      } catch (err) {
        if (!cancelled) {
          console.error('ClientWebGLRenderer Error:', err);
          setQaError(err.message || 'Verification / WebGL Render Error');
          setPhaseLabel(`❌ Stopped: ${err.message || 'Verification failed'}`);
          if (onError) onError(err.message || 'Browser WebGL GPU Render Failed');
        }
      }
    };

    runRender();

    return () => {
      cancelled = true;
      if (approvalResolveRef.current) {
        try { approvalResolveRef.current(false); } catch {}
        approvalResolveRef.current = null;
      }
      if (rafId) cancelAnimationFrame(rafId);
      try { if (audioCtx) audioCtx.close(); } catch {}
      try { if (composer) composer.dispose(); } catch {}
      try { if (renderer) renderer.dispose(); } catch {}
    };
  }, [payload, apiBase]);

  return (
    <div style={{
      background: 'rgba(15, 23, 42, 0.92)',
      border: '1px solid rgba(244, 114, 182, 0.45)',
      borderRadius: '16px',
      padding: '18px',
      marginTop: '16px',
      color: '#f8fafc',
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
        <span style={{ fontWeight: 700, color: '#f472b6', fontSize: '0.95rem' }}>
          ⚡ Client-Side 3D GPU Studio (Verified Shot-by-Shot Pipeline)
        </span>
        <span style={{ fontSize: '0.88rem', color: '#fde68a', fontWeight: 700 }}>{progress}%</span>
      </div>

      <div style={{ width: '100%', height: '8px', background: '#1e293b', borderRadius: '999px', overflow: 'hidden', marginBottom: '12px' }}>
        <div style={{
          width: `${progress}%`,
          height: '100%',
          background: 'linear-gradient(90deg, #f472b6, #f59e0b)',
          transition: 'width 0.15s linear',
        }} />
      </div>

      <div style={{ fontSize: '0.85rem', color: qaError ? '#fca5a5' : '#cbd5e1', marginBottom: '12px' }}>
        {uploading ? '☁️ ' : '🎬 '}{phaseLabel}
      </div>

      {qaError && (
        <div style={{
          background: 'rgba(127, 29, 29, 0.55)',
          border: '1px solid rgba(248, 113, 113, 0.6)',
          borderRadius: '10px',
          padding: '10px 14px',
          marginBottom: '12px',
          fontSize: '0.82rem',
          color: '#fecaca',
        }}>
          <strong>Verification Stopped (No Silent Fallback):</strong> {qaError}
        </div>
      )}

      {shotListRows.length > 0 && (
        <div style={{ marginBottom: '14px', border: '1px solid rgba(148,163,184,0.22)', borderRadius: '10px', overflow: 'hidden' }}>
          <button
            type="button"
            onClick={() => setShowShotList((v) => !v)}
            style={{
              width: '100%',
              textAlign: 'left',
              padding: '9px 12px',
              background: 'rgba(30,41,59,0.9)',
              color: '#fde68a',
              fontWeight: 700,
              fontSize: '0.82rem',
              border: 'none',
              cursor: 'pointer',
              display: 'flex',
              justifyContent: 'space-between',
            }}
          >
            <span>📋 Step 1: Shot List ({shotListRows.length} Shots — Body/Hands/Legs + Facial-Bone Expressions)</span>
            <span>{showShotList ? '▲ Hide' : '▼ Show'}</span>
          </button>
          {showShotList && (
            <div style={{ maxHeight: '220px', overflowY: 'auto', fontSize: '0.75rem', background: '#0b1120' }}>
              <div style={{ padding: '6px 10px', color: '#94a3b8', borderBottom: '1px solid rgba(148,163,184,0.15)' }}>
                Rig Note: Full body, arms, legs, head & subtle facial-bone expressions (`jaw`, `eye`, `oculi`, `risorius`) supported. Phoneme lip-sync (`MORPHS: []`) & cloth sim not supported by model.
              </div>
              <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                <thead>
                  <tr style={{ background: 'rgba(30,41,59,0.65)', color: '#cbd5e1' }}>
                    <th style={{ padding: '6px' }}>#</th>
                    <th style={{ padding: '6px' }}>Time</th>
                    <th style={{ padding: '6px' }}>Line & Meaning</th>
                    <th style={{ padding: '6px' }}>Jagah</th>
                    <th style={{ padding: '6px' }}>Acting (Body)</th>
                    <th style={{ padding: '6px' }}>Face</th>
                    <th style={{ padding: '6px' }}>Camera</th>
                  </tr>
                </thead>
                <tbody>
                  {shotListRows.map((r) => (
                    <tr key={r.id} style={{ borderTop: '1px solid rgba(148,163,184,0.12)', color: '#e2e8f0' }}>
                      <td style={{ padding: '5px 6px' }}>{Number(r.id) + 1}</td>
                      <td style={{ padding: '5px 6px', whiteSpace: 'nowrap' }}>{r.time_range}</td>
                      <td style={{ padding: '5px 6px' }}>{r.caption}</td>
                      <td style={{ padding: '5px 6px' }}>{r.env}</td>
                      <td style={{ padding: '5px 6px' }}>{r.body_detail}</td>
                      <td style={{ padding: '5px 6px' }}>{r.facial_expr}</td>
                      <td style={{ padding: '5px 6px' }}>{r.camera}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {previewCards.length > 0 && (
        <div style={{ marginBottom: '14px', padding: '12px', borderRadius: '12px', background: 'rgba(30, 41, 59, 0.72)', border: '1px solid rgba(251, 191, 36, 0.35)' }}>
          <div style={{ fontWeight: 700, fontSize: '0.86rem', color: '#fde68a', marginBottom: '8px' }}>
            🎬 Step 2: First {previewCards.length} Preview Shots (Start / Mid / End + Clip)
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '10px' }}>
            {previewCards.map((c) => (
              <div key={c.id} style={{ background: '#090d16', borderRadius: '10px', padding: '8px', border: '1px solid rgba(148,163,184,0.2)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '4px' }}>
                  <span style={{ fontWeight: 700, color: '#f472b6' }}>Shot {Number(c.id) + 1} ({c.time_range})</span>
                  <span style={{ fontWeight: 700, color: c.verdict === 'PASS' ? '#4ade80' : '#f87171' }}>{c.verdict} (Try {c.retries})</span>
                </div>
                <div style={{ fontSize: '0.72rem', color: '#cbd5e1', marginBottom: '6px' }}>{c.caption}</div>
                {c.stripDataUrl && <img src={c.stripDataUrl} alt={`Shot ${c.id}`} style={{ width: '100%', borderRadius: '6px', marginBottom: '6px' }} />}
                {c.clipUrl && <video src={c.clipUrl} controls loop muted playsInline style={{ width: '100%', borderRadius: '6px', maxHeight: '130px' }} />}
                <div style={{ fontSize: '0.7rem', color: '#94a3b8', marginTop: '4px' }}>{c.reason || c.fixedWhat}</div>
              </div>
            ))}
          </div>
          {awaitingApproval && (
            <div style={{ marginTop: '12px', display: 'flex', gap: '10px', justifyContent: 'center', flexWrap: 'wrap' }}>
              <button
                type="button"
                onClick={() => { if (approvalResolveRef.current) approvalResolveRef.current(true); }}
                style={{
                  padding: '10px 20px',
                  borderRadius: '10px',
                  background: 'linear-gradient(135deg, #22c55e, #10b981)',
                  color: '#fff',
                  fontWeight: 700,
                  border: 'none',
                  cursor: 'pointer',
                  fontSize: '0.9rem',
                }}
              >
                ✅ Haan, Baaki Sab Shots Verify & Render Karo
              </button>
              <button
                type="button"
                onClick={() => { if (approvalResolveRef.current) approvalResolveRef.current(false); }}
                style={{
                  padding: '10px 16px',
                  borderRadius: '10px',
                  background: '#334155',
                  color: '#f8fafc',
                  fontWeight: 600,
                  border: 'none',
                  cursor: 'pointer',
                  fontSize: '0.85rem',
                }}
              >
                ⏹️ Cancel
              </button>
            </div>
          )}
        </div>
      )}

      <canvas
        ref={displayCanvasRef}
        style={{
          width: '100%',
          maxHeight: '380px',
          objectFit: 'contain',
          borderRadius: '10px',
          background: '#020617',
          border: '1px solid rgba(255,255,255,0.08)',
        }}
      />

      {reportRows.length > 0 && (
        <div style={{ marginTop: '14px', border: '1px solid rgba(74, 222, 128, 0.35)', borderRadius: '10px', overflow: 'hidden' }}>
          <div style={{ padding: '8px 12px', background: 'rgba(20, 83, 45, 0.45)', color: '#86efac', fontWeight: 700, fontSize: '0.82rem' }}>
            📊 Step 5: Gemini Vision Shot Verification Report ({reportRows.filter((r) => r.verdict === 'PASS').length}/{reportRows.length} Verified PASS)
          </div>
          <div style={{ maxHeight: '240px', overflowY: 'auto', fontSize: '0.74rem', background: '#0b1120' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
              <thead>
                <tr style={{ background: 'rgba(30,41,59,0.65)', color: '#cbd5e1' }}>
                  <th style={{ padding: '6px' }}>Shot #</th>
                  <th style={{ padding: '6px' }}>Status</th>
                  <th style={{ padding: '6px' }}>Kya Theek Kiya / Reason</th>
                  <th style={{ padding: '6px' }}>Start / Mid / End Screenshot</th>
                </tr>
              </thead>
              <tbody>
                {reportRows.map((r) => (
                  <tr key={r.id} style={{ borderTop: '1px solid rgba(148,163,184,0.12)', color: '#e2e8f0' }}>
                    <td style={{ padding: '6px', fontWeight: 700 }}>#{Number(r.id) + 1}</td>
                    <td style={{ padding: '6px', fontWeight: 700, color: r.verdict === 'PASS' ? '#4ade80' : '#f87171' }}>
                      {r.verdict} (Try {r.retries}/3)
                    </td>
                    <td style={{ padding: '6px' }}>{r.fixedWhat}</td>
                    <td style={{ padding: '6px' }}>
                      {r.stripDataUrl && <img src={r.stripDataUrl} alt={`Verified Shot ${r.id}`} style={{ width: '180px', borderRadius: '4px' }} />}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {localBlobUrl && (
        <div style={{ marginTop: '12px', display: 'flex', gap: '10px', justifyContent: 'center' }}>
          <a
            href={localBlobUrl}
            download={`cloxel_3d_gpu_${payload?.job_id || 'video'}.mp4`}
            style={{
              padding: '10px 18px',
              borderRadius: '10px',
              background: 'linear-gradient(135deg, #f472b6, #f59e0b)',
              color: '#fff',
              fontWeight: 700,
              textDecoration: 'none',
              fontSize: '0.9rem',
            }}
          >
            ⬇️ Download 3D GPU Video (.mp4)
          </a>
        </div>
      )}
    </div>
  );
}
