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
        map: mp,
        color: 0x1e140e,
        roughness: 0.72,
        side: THREE.DoubleSide,
        alphaTest: p.kind === 'hair' ? 0.5 : 0.35,
      });
    } else {
      m = new THREE.MeshStandardMaterial({
        map: mp,
        normalMap: nm,
        color: clothHex,
        roughness: 0.78,
        side: THREE.DoubleSide,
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
    root,
    B,
    meshes,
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
  torso.position.y = 1.05;
  torso.castShadow = true;
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 16), matSkin);
  head.position.y = 1.54;
  head.castShadow = true;
  const legL = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.06, 0.72, 12), matCloth);
  legL.position.set(-0.1, 0.36, 0);
  const legR = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.06, 0.72, 12), matCloth);
  legR.position.set(0.1, 0.36, 0);
  root.add(torso, head, legL, legR);
  return { root, B: {}, meshes: {}, rot() {}, reset() {} };
}

function drawOverlayText(ctx, w, h, t, payload, currentBeat) {
  // Top badge + title during first 3.5s
  if (t < 3.6 && payload.title) {
    const alpha = t < 0.4 ? t / 0.4 : t > 3.0 ? Math.max(0, (3.6 - t) / 0.6) : 1;
    ctx.save();
    ctx.globalAlpha = alpha;
    const grad = ctx.createLinearGradient(0, 0, 0, h * 0.36);
    grad.addColorStop(0, 'rgba(0,0,0,0.78)');
    grad.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, w, h * 0.36);

    ctx.fillStyle = '#f59e0b';
    ctx.font = `bold ${Math.round(w * 0.018)}px sans-serif`;
    ctx.textAlign = 'center';
    ctx.fillText((payload.badge || '3D GPU RENDER').toUpperCase(), w / 2, h * 0.09);

    ctx.fillStyle = '#ffffff';
    ctx.shadowColor = 'rgba(0,0,0,0.9)';
    ctx.shadowBlur = 14;
    ctx.font = `bold ${Math.round(w * 0.042)}px sans-serif`;
    ctx.fillText(payload.title, w / 2, h * 0.16);

    if (payload.subtitle) {
      ctx.fillStyle = '#cbd5e1';
      ctx.font = `${Math.round(w * 0.02)}px sans-serif`;
      ctx.fillText(payload.subtitle, w / 2, h * 0.21);
    }
    ctx.restore();
  }

  // Bottom cinematic subtitle bar
  const caption = currentBeat?.caption || '';
  if (caption) {
    ctx.save();
    const boxW = Math.min(w * 0.86, 980);
    const fontSize = Math.round(w * (w > h ? 0.026 : 0.036));
    ctx.font = `600 ${fontSize}px "Noto Sans Devanagari", "Kohinoor Devanagari", sans-serif`;
    ctx.textAlign = 'center';

    const words = caption.split(/\s+/);
    const lines = [];
    let line = '';
    for (const wd of words) {
      const test = line ? `${line} ${wd}` : wd;
      if (ctx.measureText(test).width > boxW - 48) {
        if (line) lines.push(line);
        line = wd;
      } else {
        line = test;
      }
    }
    if (line) lines.push(line);

    const lineH = fontSize * 1.35;
    const padY = 16;
    const totalH = lines.length * lineH + padY * 2;
    const boxY = h - totalH - h * 0.055;
    const boxX = (w - boxW) / 2;

    ctx.fillStyle = 'rgba(8, 12, 22, 0.76)';
    ctx.strokeStyle = 'rgba(245, 158, 11, 0.45)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.roundRect(boxX, boxY, boxW, totalH, 14);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#f8fafc';
    ctx.shadowColor = 'rgba(0,0,0,0.95)';
    ctx.shadowBlur = 8;
    lines.forEach((ln, idx) => {
      ctx.fillText(ln, w / 2, boxY + padY + (idx + 0.82) * lineH);
    });
    ctx.restore();
  }
}

export default function ClientWebGLRenderer({ payload, apiBase, userId, onComplete, onError }) {
  const displayCanvasRef = useRef(null);
  const [progress, setProgress] = useState(0);
  const [phaseLabel, setPhaseLabel] = useState('Initializing Local GPU WebGL Engine...');
  const [localBlobUrl, setLocalBlobUrl] = useState(null);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    if (!payload) return undefined;
    let cancelled = false;
    let audioCtx = null;
    let renderer = null;
    let rafId = null;

    const runRender = async () => {
      try {
        const W = payload.width || 1280;
        const H = payload.height || 720;
        const FPS = payload.fps || 24;
        const cutArr = payload.cut_arr || [0, 10];
        const totalDur = cutArr[cutArr.length - 1] || 15;
        const isDark = ['horror', 'thriller', 'sad'].includes(payload.mood);
        const isRomantic = payload.mood === 'romantic';

        const masterCanvas = displayCanvasRef.current;
        if (!masterCanvas) return;
        masterCanvas.width = W;
        masterCanvas.height = H;
        const ctx2d = masterCanvas.getContext('2d');

        // Offscreen WebGL canvas running on User's Hardware GPU
        const glCanvas = document.createElement('canvas');
        glCanvas.width = W;
        glCanvas.height = H;
        renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, powerPreference: 'high-performance' });
        renderer.setSize(W, H, false);
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFShadowMap;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = isDark ? 1.05 : 1.18;

        const scene = new THREE.Scene();
        const bgHex = isRomantic ? 0x240b24 : (isDark ? 0x050811 : 0x17253a);
        scene.background = new THREE.Color(bgHex);
        scene.fog = new THREE.FogExp2(bgHex, isDark ? 0.045 : 0.024);
        scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;

        const cam = new THREE.PerspectiveCamera(40, W / H, 0.05, 80);

        // Ground + Stage Architecture
        const ground = new THREE.Mesh(
          new THREE.PlaneGeometry(40, 40),
          new THREE.MeshStandardMaterial({ color: isDark ? 0x1b1714 : 0x363b42, roughness: 0.92 })
        );
        ground.rotation.x = -Math.PI / 2;
        ground.receiveShadow = true;
        scene.add(ground);

        // Temple / Monument Pillars + Torch Braziers + Floating Embers
        const pillarMat = new THREE.MeshStandardMaterial({ color: isDark ? 0x3b3532 : 0x8c6f52, roughness: 0.88 });
        const pillars = [];
        for (const [px, pz] of [[-2.6, -2.2], [2.6, -2.2], [-3.8, -5.2], [3.8, -5.2]]) {
          const pl = new THREE.Mesh(new THREE.BoxGeometry(0.55, 3.8, 0.55), pillarMat);
          pl.position.set(px, 1.9, pz);
          pl.castShadow = pl.receiveShadow = true;
          scene.add(pl);
          pillars.push(pl);
        }

        // Embers / Fireflies particle system
        const pCount = 160;
        const pPos = new Float32Array(pCount * 3);
        for (let i = 0; i < pCount; i++) {
          pPos[i * 3] = (Math.random() - 0.5) * 10;
          pPos[i * 3 + 1] = Math.random() * 4.2 + 0.1;
          pPos[i * 3 + 2] = (Math.random() - 0.5) * 10;
        }
        const pGeo = new THREE.BufferGeometry();
        pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
        const pMat = new THREE.PointsMaterial({
          color: isRomantic ? 0xf472b6 : (payload.engine === 'blender_song_video' ? 0xf59e0b : (isDark ? 0xff7733 : 0xa5f3fc)),
          size: 0.06,
          transparent: true,
          opacity: 0.88,
        });
        const particles = new THREE.Points(pGeo, pMat);
        scene.add(particles);

        // Key, Rim & Warm Fire Lights
        const keyLight = new THREE.SpotLight(isRomantic ? 0xffb3d9 : (isDark ? 0x9ec5ff : 0xfff1d6), isDark ? 32 : 45, 28, 0.65, 0.7, 1.6);
        keyLight.position.set(3.5, 5.2, 4.5);
        keyLight.castShadow = true;
        keyLight.shadow.mapSize.set(1024, 1024);
        scene.add(keyLight);

        const fireLight = new THREE.PointLight(isRomantic ? 0xf43f5e : 0xff6b1a, isDark ? 16 : 10, 12, 1.8);
        fireLight.position.set(-1.1, 1.2, 1.2);
        scene.add(fireLight);

        const rimLight = new THREE.DirectionalLight(0x60a5fa, isDark ? 1.1 : 1.5);
        rimLight.position.set(-3, 4, -4);
        scene.add(rimLight);

        // Load Real MakeHuman Rigged Characters from Server /cb3d-assets/models/
        setPhaseLabel('Loading 3D Rigged MakeHuman Characters into GPU Memory...');
        const baseAssets = `${apiBase || ''}${payload.assets_base_url || '/cb3d-assets'}`;
        let hero, companion;
        try {
          hero = await loadMakeHumanChar(baseAssets, 'boy', 0xffe4d1, 0x9a2b1e);
        } catch {
          hero = buildFallbackCharacter(0x9a2b1e);
        }
        try {
          companion = await loadMakeHumanChar(baseAssets, isDark ? 'elder1' : 'amma', 0xf3d4be, 0x1e3a5f);
        } catch {
          companion = buildFallbackCharacter(0x1e3a5f);
        }
        if (cancelled) return;
        scene.add(hero.root, companion.root);

        // Fetch Audio & Connect AudioContext -> MediaStreamDestination + Analyser
        setPhaseLabel('Syncing Audio & Starting Real-Time GPU Video Capture...');
        const audioFullUrl = `${apiBase || ''}${payload.audio_url}`;
        const audioResp = await fetch(audioFullUrl);
        if (!audioResp.ok) throw new Error('Failed to load audio track from server');
        const audioArrBuf = await audioResp.arrayBuffer();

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
          const mimeType = MediaRecorder.isTypeSupported('video/webm;codecs=vp9,opus')
            ? 'video/webm;codecs=vp9,opus'
            : (MediaRecorder.isTypeSupported('video/webm') ? 'video/webm' : '');
          const safeBitrate = Math.min(4000000, Math.max(900000, Math.floor((20 * 1024 * 1024 * 8) / Math.max(10, totalDur))));
          recorder = mimeType
            ? new MediaRecorder(combinedStream, { mimeType, videoBitsPerSecond: safeBitrate })
            : new MediaRecorder(combinedStream, { videoBitsPerSecond: safeBitrate });
          recorder.ondataavailable = (ev) => {
            if (ev.data && ev.data.size > 0) chunks.push(ev.data);
          };
          renderDonePromise = new Promise((resolve) => {
            recorder.onstop = () => resolve(new Blob(chunks, { type: mimeType || 'video/webm' }));
          });
          recorder.start(250);
        } else {
          // If MediaRecorder/captureStream is unavailable, still play audio through speakers while previewing 3D
          analyser.connect(audioCtx.destination);
        }

        source.start(0);
        const startTime = performance.now();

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

          analyser.getByteFrequencyData(freqData);
          const bass = freqData.slice(0, 8).reduce((a, b) => a + b, 0) / (8 * 255);

          // Determine active scene beat
          let beatIdx = 0;
          while (beatIdx < cutArr.length - 2 && elapsed >= cutArr[beatIdx + 1]) beatIdx++;
          const beat = (payload.scenes || [])[beatIdx] || {};
          const segStart = cutArr[beatIdx] || 0;
          const segEnd = cutArr[beatIdx + 1] || totalDur;
          const k = Math.min(1, Math.max(0, (elapsed - segStart) / Math.max(0.1, segEnd - segStart)));

          // Animate characters (walking, breathing, gesturing, beat bounce)
          hero.reset();
          companion.reset();
          const walkCycle = elapsed * (payload.engine === 'blender_song_video' ? 4.8 : 3.2);
          hero.root.position.set(
            THREE.MathUtils.lerp(-0.4, 0.3, k),
            bass * 0.08,
            THREE.MathUtils.lerp(1.5, 0.2, k)
          );
          hero.root.rotation.y = Math.sin(elapsed * 0.5) * 0.28;
          hero.rot('upperleg01.L', Math.sin(walkCycle) * 0.32, 0, 0);
          hero.rot('upperleg01.R', -Math.sin(walkCycle) * 0.32, 0, 0);
          hero.rot('upperarm01.L', -Math.sin(walkCycle) * 0.25, 0, -0.15);
          hero.rot('upperarm01.R', Math.sin(walkCycle) * 0.25 - bass * 0.45, 0, 0.15);
          hero.rot('head', Math.sin(elapsed * 1.4) * 0.08, Math.sin(elapsed * 0.7) * 0.18, 0);

          companion.root.position.set(-1.15, 0, -0.5 + Math.cos(elapsed * 0.4) * 0.25);
          companion.root.rotation.y = 0.45;
          companion.rot('upperarm01.R', -0.35 + Math.sin(elapsed * 2.1) * 0.12, 0, 0.15);
          companion.rot('head', 0.05, -0.25 + Math.sin(elapsed * 0.9) * 0.1, 0);

          // Flicker firelight & drift particles
          fireLight.intensity = (isDark ? 14 : 7) + Math.sin(elapsed * 11) * 2.5 + bass * 18;
          particles.rotation.y = elapsed * 0.06;

          // Cinematic moving camera per beat
          const camAngle = beatIdx * 0.75 + k * 0.38;
          const dist = (beatIdx % 2 === 0 ? 3.8 : 2.9) - bass * 0.28;
          cam.position.set(
            Math.sin(camAngle) * dist,
            1.55 + Math.sin(elapsed * 0.8) * 0.08,
            Math.cos(camAngle) * dist + 0.5
          );
          cam.lookAt(hero.root.position.x * 0.6, 1.25, hero.root.position.z * 0.6);

          renderer.render(scene, cam);

          // Composite WebGL GPU frame + Devanagari/English HUD onto master 2D canvas
          ctx2d.drawImage(glCanvas, 0, 0, W, H);
          drawOverlayText(ctx2d, W, H, elapsed, payload, beat);

          setProgress(Math.min(99, Math.round((elapsed / totalDur) * 100)));
          setPhaseLabel(`Rendering on Your GPU (${Math.round(elapsed)}s / ${Math.round(totalDur)}s)`);
          rafId = requestAnimationFrame(animateFrame);
        };

        rafId = requestAnimationFrame(animateFrame);
        const videoBlob = await renderDonePromise;
        if (cancelled) return;
        if (!videoBlob) {
          setPhaseLabel('3D Preview Completed (Use Chrome/Desktop for MP4/WebM Recording)');
          if (onComplete) onComplete({ blobUrl: null, cloudinaryUrl: null });
          return;
        }

        const blobUrl = URL.createObjectURL(videoBlob);
        setLocalBlobUrl(blobUrl);
        setPhaseLabel('Uploading Your GPU-Rendered Video to Cloud History...');
        setUploading(true);

        const fd = new FormData();
        fd.append('user_id', userId || 'anonymous');
        fd.append('file', videoBlob, `cloxel_gpu_${payload.job_id}.webm`);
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
        setUploading(false);
        setPhaseLabel('Completed on Your GPU!');
        if (onComplete) onComplete({ blobUrl, cloudinaryUrl: cldUrl });
      } catch (err) {
        if (!cancelled) {
          console.error('ClientWebGLRenderer Error:', err);
          if (onError) onError(err.message || 'Browser WebGL GPU Render Failed');
        }
      }
    };

    runRender();

    return () => {
      cancelled = true;
      if (rafId) cancelAnimationFrame(rafId);
      try { if (audioCtx) audioCtx.close(); } catch {}
      try { if (renderer) renderer.dispose(); } catch {}
    };
  }, [payload, apiBase]);

  return (
    <div style={{
      background: 'rgba(15, 23, 42, 0.92)',
      border: '1px solid rgba(245, 158, 11, 0.45)',
      borderRadius: '16px',
      padding: '18px',
      marginTop: '16px',
      color: '#f8fafc',
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
        <span style={{ fontWeight: 700, color: '#fbbf24', fontSize: '0.95rem' }}>
          ⚡ Client-Side GPU WebGL Renderer (Zero Server Load)
        </span>
        <span style={{ fontSize: '0.85rem', color: '#94a3b8' }}>{progress}%</span>
      </div>

      <div style={{ width: '100%', height: '8px', background: '#1e293b', borderRadius: '999px', overflow: 'hidden', marginBottom: '12px' }}>
        <div style={{
          width: `${progress}%`,
          height: '100%',
          background: 'linear-gradient(90deg, #f59e0b, #ef4444)',
          transition: 'width 0.15s linear',
        }} />
      </div>

      <div style={{ fontSize: '0.85rem', color: '#cbd5e1', marginBottom: '12px' }}>
        {uploading ? '☁️ ' : '🎬 '}{phaseLabel}
      </div>

      <canvas
        ref={displayCanvasRef}
        style={{
          width: '100%',
          maxHeight: '360px',
          objectFit: 'contain',
          borderRadius: '10px',
          background: '#020617',
          border: '1px solid rgba(255,255,255,0.08)',
        }}
      />

      {localBlobUrl && (
        <div style={{ marginTop: '12px', display: 'flex', gap: '10px' }}>
          <a
            href={localBlobUrl}
            download={`cloxel_3d_gpu_${payload?.job_id || 'video'}.webm`}
            style={{
              padding: '10px 18px',
              borderRadius: '10px',
              background: 'linear-gradient(135deg, #f59e0b, #ea580c)',
              color: '#fff',
              fontWeight: 700,
              textDecoration: 'none',
              fontSize: '0.9rem',
            }}
          >
            ⬇️ Download GPU Video (.webm)
          </a>
        </div>
      )}
    </div>
  );
}
