"""Mood-aware Studio Sound & Voiceover Mixer for Cartoon Blender New.
Reads voice/story_timeline.json (+ optional mood SFX config) -> voice/mix.wav (-14 LUFS).
Moods: horror | thriller | adventure | kids | sad | documentary
"""
import argparse
import json
import os
import subprocess
import numpy as np

from pathlib import Path
SR = 48000
_ROOT = Path(__file__).resolve().parent
for _cand in (_ROOT, _ROOT.parent.parent.parent, Path("/app")):
    if (_cand / "cb3d_assets").exists() or (_cand / "suspense.mp3").exists():
        _ROOT = _cand
        break
K = str((_ROOT / "cb3d_assets/sfx") if (_ROOT / "cb3d_assets/sfx").exists() else (_ROOT / ".agents/skills/zack-history-short/template/sfx")) + "/"
MSX = str(_ROOT / "sound_effects") + "/"
SUSP = str(_ROOT / "suspense.mp3")
UPBEAT = str(_ROOT / "upbeat.mp3")


def load(f, ss=0, t=None):
    c = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(c, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def put(b, a, t, N, g=1.0, fi=0.01, fo=0.05, pan=0.0):
    i = max(0, int(t * SR))
    a = a[:max(0, N - i)].copy()
    n = len(a)
    if n < 10:
        return
    f = min(int(fi * SR), n // 2)
    o = min(int(fo * SR), n // 2)
    if f > 0:
        a[:f] *= np.linspace(0, 1, f)[:, None]
    if o > 0:
        a[-o:] *= np.linspace(1, 0, o)[:, None]
    b[i:i + n] += a * g * np.array([1.0 - max(0.0, pan), 1.0 + min(0.0, pan)])


def lp(x, fc):
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (f / fc) ** 4))[:, None]
    return np.fft.irfft(X, len(x), axis=0)


def hp(x, fc):
    return x - lp(x, fc)


def synth_note(m, d, v):
    f = 440.0 * 2 ** ((m - 69) / 12.0)
    t = np.arange(int(d * SR)) / SR
    y = sum(
        a * np.sin(2 * np.pi * f * h * (1 + 0.0005 * h * h) * t + h) * np.exp(-t * (1.0 + 0.7 * h) * (f / 260.0) ** 0.4)
        for h, a in enumerate([1.0, 0.42, 0.18, 0.09], 1)
    )
    y *= v * np.minimum(1.0, t / 0.008)
    return np.stack([y, np.roll(y, 120)], 1).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mood", default="horror", choices=["horror", "thriller", "adventure", "kids", "sad", "documentary"])
    ap.add_argument("--timeline", default="voice/story_timeline.json")
    ap.add_argument("--out", default="voice/mix.wav")
    args = ap.parse_args()

    tl = json.load(open(args.timeline))
    D = float(tl[-1]["end"])
    N = int(SR * D)
    rng = np.random.default_rng(17)
    nz = lambda t: rng.standard_normal((int(t * SR), 2)).astype(np.float32)

    mus = np.zeros((N, 2), dtype=np.float32)
    sfx = np.zeros((N, 2), dtype=np.float32)
    voi = np.zeros((N, 2), dtype=np.float32)

    # 1. Place narration clips at exact vo_start timestamps
    for sc in tl:
        v = load(sc["vo_file"])
        rms = np.sqrt((v[np.abs(v).max(1) > 0.015] ** 2).mean()) + 1e-6
        v /= rms
        vo_st = sc.get("vo_start", sc["start"] + 0.5)
        put(voi, v, vo_st, N, g=0.22, fi=0.015, fo=0.03)

    # 2. Mood-matched music bed + procedural harmonic notes
    dark = args.mood in ("horror", "thriller", "sad")
    bed_file = SUSP if (dark and os.path.exists(SUSP)) else (UPBEAT if (not dark and os.path.exists(UPBEAT)) else None)
    if bed_file:
        put(mus, load(bed_file, 0, min(D, 180)), 0, N, g=0.38, fi=0.8, fo=1.6)

    bpm = 64 if dark else (106 if args.mood == "kids" else 88)
    B = 60.0 / bpm
    chords = (
        [(48, [60, 63, 67, 72]), (44, [56, 60, 63, 68]), (47, [59, 62, 65, 71]), (43, [55, 59, 62, 67])]
        if dark else
        [(48, [60, 64, 67, 72]), (43, [55, 59, 62, 67]), (45, [57, 60, 64, 69]), (41, [53, 57, 60, 65])]
    )
    t = 0.0
    bar = 0
    while t < D - 0.8:
        bs, ns = chords[bar % 4]
        put(mus, synth_note(bs - 12, 4.2, 0.11), t, N)
        for k in range(4):
            put(mus, synth_note(ns[k % len(ns)], 2.4, 0.055 if dark else 0.075), t + k * B, N, pan=0.3 * np.sin(k + bar))
        t += 4 * B
        bar += 1

    # Room reverb
    ir = nz(2.0) * np.exp(-np.arange(int(2.0 * SR)) / SR * 2.5)[:, None]
    ir = lp(ir, 3400)
    L = N + len(ir)
    mus += np.fft.irfft(np.fft.rfft(mus, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[:N] * 0.015

    # 3. Cut-aligned transition & atmospheric SFX
    for i, sc in enumerate(tl):
        st = sc["start"]
        if i == 0:
            if dark and os.path.exists(K + "bell.oga"):
                put(sfx, load(K + "bell.oga", 0, 3.5), 0.25, N, g=0.14, fo=1.4)
            elif os.path.exists(K + "kit/whoosh-slow-medium.ogg"):
                put(sfx, load(K + "kit/whoosh-slow-medium.ogg"), 0.1, N, g=0.28)
        else:
            if dark and i % 2 == 1 and os.path.exists(K + "kit/boom-hit-medium.ogg"):
                put(sfx, load(K + "kit/boom-hit-medium.ogg"), max(0, st - 0.05), N, g=0.42)
            elif os.path.exists(K + "kit/whoosh-fast-soft.ogg"):
                put(sfx, load(K + "kit/whoosh-fast-soft.ogg"), max(0, st - 0.05), N, g=0.32)

    if dark and os.path.exists(K + "kit/boom-drop-soft.ogg"):
        put(sfx, load(K + "kit/boom-drop-soft.ogg"), max(0, tl[-1]["start"] + 0.5), N, g=0.52)

    # Voice-ducked -14 LUFS master
    env = lp((np.abs(voi).max(1, keepdims=True) > 0.008).astype(np.float32), 3.0)
    duck = 1.0 - 0.60 * np.clip(env * 1.4, 0.0, 1.0)
    bed = hp(mus * 0.30 * duck + sfx * 0.45 * (1.0 - 0.38 * np.clip(env * 1.3, 0.0, 1.0)), 65)
    out = voi + bed
    fo = int(0.8 * SR)
    out[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", args.out],
        stdin=subprocess.PIPE,
    )
    p.communicate(out.astype(np.float32).tobytes())
    print("MIX READY:", args.out, "rc=", p.returncode, "dur=", round(D, 2))


if __name__ == "__main__":
    main()
