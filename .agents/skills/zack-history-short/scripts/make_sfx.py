"""Synthesised foley: knuckle pops and an applause bed (no downloads needed)."""
import numpy as np, soundfile as sf, os
SR = 48000; H = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(4)
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def pop(seed):
    r = np.random.default_rng(seed); n = int(0.06 * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    for k in range(r.integers(2, 4)):                       # 2-3 tiny joint pops a few ms apart
        o = int(r.uniform(0, 0.018) * SR); m = int(0.025 * SR)
        burst = bp(r.normal(0, 1, m), 900, 5500) * np.exp(-np.arange(m) / SR / r.uniform(0.0025, 0.005))
        out[o:o + m] += burst[: n - o] * r.uniform(0.6, 1.0)
    body = np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.008) * 0.25
    out += body
    return out / np.max(np.abs(out))
crack = np.concatenate([pop(1), np.zeros(int(0.05 * SR)), pop(2) * 0.8])
sf.write(os.path.join(H, "sfx", "knuckle_crack.wav"), crack.astype(np.float32), SR)
# applause: ~120 people clapping at slightly different rates, swell in and fade
L = 6.0; n = int(L * SR); app = np.zeros((n, 2))
clap = lambda: bp(rng.normal(0, 1, int(0.03 * SR)), 700, 7000) * np.exp(-np.arange(int(0.03 * SR)) / SR / 0.006)
for p in range(120):
    rate = rng.uniform(3.2, 5.0); t = rng.uniform(0, 0.4); pan = rng.uniform(0.2, 0.8); g = rng.uniform(0.3, 1.0)
    while t < L - 0.05:
        c = clap(); i = int(t * SR); j = min(n, i + len(c))
        app[i:j, 0] += c[: j - i] * g * (1 - pan); app[i:j, 1] += c[: j - i] * g * pan
        t += 1 / rate * rng.uniform(0.9, 1.1)
env = np.minimum(1, np.arange(n) / SR / 0.6) * np.minimum(1, (L - np.arange(n) / SR) / 1.5)
app *= env[:, None]; app /= np.max(np.abs(app))
sf.write(os.path.join(H, "sfx", "applause.wav"), (app * 0.9).astype(np.float32), SR)
print("sfx ok")
