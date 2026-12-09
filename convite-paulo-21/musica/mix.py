"""Mistura final: banda (FluidSynth) + efeitos sonoros sincronizados com o vídeo.
0-8 s  banda abafada atrás da porta + chuva + batidas + postigo; 8 s porta abre -> banda a todo o volume.
"""
import numpy as np, wave, os
from scipy.signal import butter, sosfilt, sosfiltfilt

D = os.path.dirname(os.path.abspath(__file__))
SR = 44100
rng = np.random.default_rng(22)

def read(p):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768
    return a.astype(np.float64)

band = read(os.path.join(D, "band_raw.wav"))
DUR = 52.0
N = int(DUR * SR)
band = np.vstack([band, np.zeros((max(0, N - len(band)), 2))])[:N]
t = np.arange(N) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)
def lp(x, f, o=4): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x, axis=0)
def ramp(a, b): return np.clip((t - a) / (b - a), 0, 1)

# ---- banda: abafada até a porta abrir (8,0 s) ----
DOOR = 8.0
muff = lp(band, 420) * 0.42
muff = muff + 0.25 * lp(np.roll(band, int(.03 * SR), 0), 250)
k = ramp(DOOR - .06, DOOR + .04)[:, None]
music = muff * (1 - k) + band * k
music = hp(music, 45)

fx = np.zeros((N, 2))
def put(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); s = sig[: N - i]
    fx[i : i + len(s), 0] += s * gain * (1 - max(0, pan))
    fx[i : i + len(s), 1] += s * gain * (1 + min(0, pan))
def decay(n, tau): return np.exp(-np.arange(n) / SR / tau)

# chuva (0 - 8,4 s)
rain = bp(rng.normal(0, 1, (N, 2)), 900, 9000) * .028 + lp(rng.normal(0, 1, (N, 2)), 500) * .018
drops = np.zeros((N, 2)); idx = rng.integers(0, int(8.6 * SR), 900)
drops[idx, rng.integers(0, 2, 900)] = rng.uniform(.2, 1, 900)
rain += bp(drops, 2000, 7000) * .35
fx += rain * (1 - ramp(7.9, 8.5))[:, None]
import sys
if '--dbg' in sys.argv:
    r=lambda x: float(np.sqrt((x[:int(8*SR)]**2).mean()))
    print('rain',r(rain),'muff',r(muff),'band',float(np.sqrt((band[int(8*SR):int(36*SR)]**2).mean())))

# batidas na porta
for at in (4.1, 4.42, 4.74):
    n = int(.25 * SR); tt = np.arange(n) / SR
    knock = (np.sin(2 * np.pi * 95 * tt) * .8 + np.sin(2 * np.pi * 180 * tt) * .4) * decay(n, .05)
    knock += lp(rng.normal(0, 1, n), 1500, 2) * decay(n, .015) * .9
    put(knock, at, .45)
# postigo a abrir (metal) e a fechar
for at, g in ((5.05, .5), (7.45, .45)):
    n = int(.3 * SR)
    scrape = bp(rng.normal(0, 1, n), 2500, 6000) * np.sin(np.linspace(0, np.pi, n)) ** 2
    click = np.zeros(n); click[int(.26 * SR)] = 1; click = bp(click, 1500, 8000) * 6
    put(scrape + click, at, g)
# fechadura + porta a abrir
n = int(.6 * SR); tt = np.arange(n) / SR
latch = np.zeros(n); latch[0] = 1; latch[int(.07 * SR)] = .7
put(bp(latch, 800, 6000) * 8, 7.82, .6)
creak = np.sin(2 * np.pi * np.cumsum(140 + 60 * np.sin(tt * 9)) / SR) * np.sin(np.linspace(0, np.pi, n)) * .25
put(bp(creak + rng.normal(0, .05, n), 120, 1500), 7.9, .5)
# brinde (copo)
n = int(1.4 * SR); tt = np.arange(n) / SR
clink = sum(np.sin(2 * np.pi * f * tt) * a * decay(n, d) for f, a, d in [(2637, .5, .5), (3951, .3, .35), (5274, .2, .25), (6650, .12, .2)])
put(clink, 19.0, .35, .2)
# relógio: tiquetaque 24 - 29,8 s
for i in range(24):
    n = int(.03 * SR)
    tick = bp(rng.normal(0, 1, n), 3000, 9000) * decay(n, .004)
    put(tick, 24.0 + i * .25, .55 if i % 2 == 0 else .35)
n = int(.15 * SR); snap = bp(rng.normal(0, 1, n), 1200, 7000) * decay(n, .02)
put(snap, 29.55, .7)
# cadeira de pele a rodar (41,0 s)
n = int(1.2 * SR); tt = np.arange(n) / SR
groan = bp(rng.normal(0, 1, n) * (1 + .8 * np.sin(2 * np.pi * 23 * tt)), 150, 900) * np.sin(np.linspace(0, np.pi, n))
put(groan, 41.0, .22)
# envelope a deslizar na mesa (42,6 s)
n = int(.7 * SR)
swish = bp(rng.normal(0, 1, n), 1500, 7000) * np.sin(np.linspace(0, np.pi, n)) ** 1.5
put(swish, 42.6, .18)

# crepitar subtil de vinil (cor de época)
crk = np.zeros((N, 2)); idx = rng.integers(0, N, 400)
crk[idx, :] = rng.normal(0, 1, (400, 1)) * rng.choice([.2, .5, 1], (400, 1), p=[.75, .2, .05])
crk = bp(crk, 1200, 8000) * .08

out = music * 1.0 + fx + crk
# cauda: banda termina com o acorde final ~50 s
fo = int(1.2 * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
out /= np.abs(out).max() + 1e-9
out *= .97
pcm = (out * 32767).astype(np.int16)
p = os.path.join(D, "trilha_final_raw.wav")
with wave.open(p, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", p)
