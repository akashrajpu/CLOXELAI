"""Extra synthesised foley for The Olympic Nap: coins, apple crunch, stomach growl, snore, footsteps on dirt, cicadas."""
import numpy as np, soundfile as sf, os
SR = 48000; H = os.path.dirname(os.path.abspath(__file__)); R = np.random.default_rng(9)
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def norm(x, g=0.9): return (x / (np.max(np.abs(x)) + 1e-9) * g).astype(np.float32)
def save(name, x): sf.write(os.path.join(H, "sfx", name), x, SR)
# coins: metallic pings (inharmonic partials) + slides
n = int(1.6 * SR); out = np.zeros(n)
for k in range(14):
    o = int(R.uniform(0, 1.2) * SR); m = int(0.35 * SR); t = np.arange(m) / SR; f0 = R.uniform(2800, 4200)
    ping = sum(np.sin(2 * np.pi * f0 * r * t) * w for r, w in ((1, 1), (2.32, 0.5), (3.9, 0.3), (5.4, 0.2))) * np.exp(-t / R.uniform(0.04, 0.12))
    out[o:o + m] += ping[: n - o] * R.uniform(0.3, 1)
save("coins.wav", norm(out))
# apple crunch: crackly broadband bursts
n = int(0.45 * SR); out = np.zeros(n)
for k in range(40):
    o = int(R.uniform(0, 0.25) * SR); m = int(0.02 * SR)
    out[o:o + m] += bp(R.normal(0, 1, m), 1500, 9000) * env(m, 0.0005, 0.004) * R.uniform(0.3, 1)
out += bp(R.normal(0, 1, n), 300, 2500) * env(n, 0.002, 0.06) * 0.4
save("crunch.wav", norm(out))
# stomach growl: low wobbling tone + gurgle
n = int(1.6 * SR); t = np.arange(n) / SR
f = 85 + 35 * np.sin(2 * np.pi * 1.7 * t) + 20 * np.sin(2 * np.pi * 5.1 * t)
g = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t) ** 2)
g += bp(R.normal(0, 1, n), 120, 600) * 0.3 * (np.sin(2 * np.pi * 3 * t) > 0.4)
save("growl.wav", norm(g * np.clip(np.sin(np.pi * t / t[-1]), 0, 1) ** 0.7))
# snore: breathy in + rattly out, 2 cycles
n = int(4.6 * SR); t = np.arange(n) / SR; out = np.zeros(n)
for c0 in (0.0, 2.3):
    m = int(2.2 * SR); tt = np.arange(m) / SR
    breath = bp(R.normal(0, 1, m), 200, 1800) * np.sin(np.pi * np.clip(tt / 1.0, 0, 1)) ** 2 * (tt < 1.0) * 0.4
    rattle = np.sin(2 * np.pi * 70 * tt) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * tt))) * np.sin(np.pi * np.clip((tt - 1.1) / 1.0, 0, 1)) ** 2 * (tt > 1.1)
    rattle = bp(rattle + 0.2 * R.normal(0, 1, m) * (tt > 1.1), 60, 900)
    o = int(c0 * SR); out[o:o + m] += (breath + rattle)[: n - o]
save("snore.wav", norm(out, 0.8))
# footsteps on a dirt road: dull thud + gritty scuff
def step(seed):
    r = np.random.default_rng(seed); m = int(0.12 * SR); tt = np.arange(m) / SR
    thud = np.sin(2 * np.pi * r.uniform(70, 95) * tt) * np.exp(-tt / 0.025)
    grit = bp(r.normal(0, 1, m), 1200, 6000) * env(m, 0.002, 0.03) * 0.5
    return thud + grit
for name, rate, L in (("steps_walk.wav", 1.7, 7.0), ("steps_run.wav", 2.9, 4.0)):
    n = int(L * SR); out = np.zeros(n); tk = 0.05; i = 0
    while tk < L - 0.15:
        s = step(i) * R.uniform(0.7, 1.0); o = int(tk * SR); out[o:o + len(s)] += s[: n - o]; tk += 1 / rate * R.uniform(0.93, 1.07); i += 1
    save(name, norm(out, 0.8))
# cicadas / summer field: pulsing high band
n = int(30 * SR); t = np.arange(n) / SR
c = bp(R.normal(0, 1, n), 4200, 6500) * (0.55 + 0.45 * np.sin(2 * np.pi * 22 * t) ** 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t))
save("cicadas.wav", norm(c, 0.6))
print("sfx2 ok")
