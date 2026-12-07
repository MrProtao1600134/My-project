"""Foxtrot original estilo anos 20 (composição própria, sem direitos de autor).

Gera musica/foxtrot.wav: ~42 s, 112 BPM, em Fá maior.
Banda: tuba, piano stride, banjo, clarinete / trompete com surdina, bateria de vassouras,
com som de gramofone (crepitar de vinil) e o estalido do selo de lacre aos 4,29 s.
"""
import numpy as np
from scipy.signal import lfilter, butter, sosfilt
import wave, os

SR = 44100
BPM = 112
BEAT = 60 / BPM
BAR = 4 * BEAT
N_BARS = 19
TOTAL = N_BARS * BAR + 2.0
rng = np.random.default_rng(21)
mix = {k: np.zeros(int(TOTAL * SR)) for k in ["tuba", "piano", "banjo", "lead", "drums", "fx"]}


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def swing(b):
    f = b % 1
    return b + 0.09 if abs(f - 0.5) < 1e-6 else b


def add(track, t, sig):
    i = int(t * SR)
    if i >= len(mix[track]):
        return
    sig = sig[: len(mix[track]) - i]
    mix[track][i : i + len(sig)] += sig


def env(n, a, d_tau, rel=0.02, hold=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d_tau)
    r = int(rel * SR)
    if r and n > r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


# ---------- instrumentos ----------
def tuba(f, dur, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = sum(w * np.sin(2 * np.pi * f * k * t) for k, w in [(1, 1), (2, 0.45), (3, 0.25), (4, 0.12), (5, 0.05)])
    return 0.5 * vel * s * env(n, 0.035, 0.45, 0.05)


def piano(f, dur, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * (1 + 0.0004 * k * k)
        s += (0.6 ** (k - 1)) * np.sin(2 * np.pi * fk * t + k) * np.exp(-t * (1.2 + 0.9 * k))
    return 0.32 * vel * s * env(n, 0.003, 3.0, 0.04)


def banjo(f, dur, vel=1.0):
    N = max(2, int(round(SR / f)))
    n = int(dur * SR)
    x = np.zeros(n)
    x[:N] = rng.uniform(-1, 1, N)
    d = 0.993
    a = np.zeros(N + 2)
    a[0] = 1
    a[N] = -d / 2
    a[N + 1] = -d / 2
    y = lfilter([1], a, x)
    y = lfilter([1, -0.6], [1], y)  # brilho metálico
    return 0.16 * vel * y * env(n, 0.001, 0.22, 0.03)


def clarinet(f, dur, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.005 * np.sin(2 * np.pi * 5.3 * t) * np.minimum(1, t / 0.35)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    s = sum(w * np.sin(k * ph) for k, w in [(1, 1), (3, 0.55), (5, 0.28), (7, 0.14), (9, 0.06), (2, 0.08)])
    breath = sosfilt(butter(2, [1500, 5000], "band", fs=SR, output="sos"), rng.normal(0, 1, n)) * 0.05
    e = np.minimum(1, t / 0.04) * np.minimum(1, (dur - t) / 0.05).clip(0, 1) * (1 - 0.15 * t / max(dur, 0.1))
    return 0.22 * vel * (s + breath) * e


def trumpet(f, dur, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.8 * t) * np.minimum(1, t / 0.3)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    s = sum(np.sin(k * ph) / k ** 0.9 for k in range(1, 12))
    s = sosfilt(butter(2, [700, 2600], "band", fs=SR, output="sos"), s) * 2.2  # surdina "wah"
    e = np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.05).clip(0, 1)
    return 0.2 * vel * s * e


def brush(dur, vel=1.0):
    n = int(dur * SR)
    s = sosfilt(butter(2, [2000, 9000], "band", fs=SR, output="sos"), rng.normal(0, 1, n))
    return 0.22 * vel * s * env(n, 0.004, 0.09, 0.02)


def kick(vel=1.0):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    f = 55 + 60 * np.exp(-t * 30)
    return 0.45 * vel * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)


def cymbal(dur=2.5, vel=1.0):
    n = int(dur * SR)
    s = sosfilt(butter(2, 5000, "high", fs=SR, output="sos"), rng.normal(0, 1, n))
    return 0.12 * vel * s * env(n, 0.002, 0.8, 0.2)


# ---------- harmonia (baixo raiz, baixo quinta, voicing) ----------
CH = {
    "F": (41, 36, [57, 60, 65]), "F6": (41, 36, [57, 62, 65, 60]),
    "D7": (38, 45, [54, 57, 60]), "G7": (43, 38, [53, 59, 62]),
    "C7": (36, 43, [52, 58, 60]), "Gm7": (43, 38, [53, 58, 62]),
    "Bb": (34, 41, [53, 58, 62]), "Bbm": (34, 41, [53, 58, 61]),
}
# cada compasso: lista de (acorde, batidas)
BARS = [
    [("C7", 4)], [("C7", 4)],  # intro (piano a solo)
    [("F", 4)], [("D7", 4)], [("G7", 4)], [("C7", 4)],
    [("F", 4)], [("D7", 4)], [("Gm7", 2), ("C7", 2)], [("F", 2), ("C7", 2)],
    [("Bb", 4)], [("Bbm", 4)], [("F", 4)], [("D7", 4)],
    [("G7", 4)], [("C7", 4)], [("F", 4)], [("C7", 4)],
    [("F6", 4)],  # final
]
MEL = {
    2: [(2.5, .5, 72), (3, .5, 74), (3.5, .5, 76)],
    3: [(0, 1.5, 77), (1.5, .5, 76), (2, 1, 77), (3, 1, 72)],
    4: [(0, 1.5, 78), (1.5, .5, 76), (2, 1, 74), (3, 1, 72)],
    5: [(0, 1, 71), (1, 1, 74), (2, 1, 77), (3, 1, 76)],
    6: [(0, 1.5, 79), (1.5, .5, 77), (2, 2, 76)],
    7: [(0, 1.5, 77), (1.5, .5, 76), (2, 1, 77), (3, 1, 81)],
    8: [(0, 1.5, 81), (1.5, .5, 78), (2, 1, 74), (3, 1, 78)],
    9: [(0, 1, 74), (1, 1, 70), (2, 1, 76), (3, 1, 72)],
    10: [(0, 2, 77), (2, .5, 72), (2.5, .5, 74), (3, 1, 76)],
    11: [(0, 1.5, 77), (1.5, .5, 74), (2, 2, 70)],
    12: [(0, 1.5, 77), (1.5, .5, 73), (2, 2, 70)],
    13: [(0, 1, 69), (1, 1, 72), (2, 1, 77), (3, 1, 81)],
    14: [(0, 2, 78), (2, 1, 81), (3, 1, 78)],
    15: [(0, 1.5, 79), (1.5, .5, 77), (2, 1, 74), (3, 1, 71)],
    16: [(0, 1, 72), (1, 1, 76), (2, 1, 79), (3, 1, 82)],
    17: [(0, 1.5, 81), (1.5, .5, 79), (2, 2, 77)],
    18: [(0, 1, 79), (1, 1, 76), (2, .5, 72), (2.5, .5, 74), (3, .5, 76), (3.5, .5, 79)],
    19: [(0, 3.2, 77)],
}

for bi, bar in enumerate(BARS):
    bn = bi + 1
    t0 = bi * BAR
    intro = bn <= 2
    final = bn == 19
    beat = 0
    for ch, nb in bar:
        root, fifth, voic = CH[ch]
        for b in range(nb):
            gb = beat + b
            tt = t0 + gb * BEAT
            if final:
                if gb == 0:
                    add("tuba", tt, tuba(hz(root), 2.5, 1.1))
                    for i, m in enumerate(voic + [69, 74]):
                        add("piano", tt + i * 0.012, piano(hz(m), 3.0, 0.9))
                        add("banjo", tt + i * 0.01, banjo(hz(m + 12), 1.2, 1.0))
                    add("drums", tt, kick(1.0))
                    add("drums", tt, cymbal(3.0, 1.2))
                continue
            # piano stride: baixo em 1 e 3, acorde em 2 e 4
            if gb % 2 == 0:
                bass = root if gb % 4 == 0 else fifth
                add("piano", tt, piano(hz(bass + 12), 0.5, 0.8 if intro else 0.55))
            else:
                for i, m in enumerate(voic):
                    add("piano", tt + i * 0.006, piano(hz(m), 0.4, 0.75 if intro else 0.5))
            if intro:
                continue
            if gb % 2 == 0:
                add("tuba", tt, tuba(hz(root if gb % 4 == 0 else fifth), BEAT * 1.6))
                add("drums", tt, kick(0.5))
            else:
                add("drums", tt, brush(0.25, 1.0))
            # banjo a 4 tempos (acentos em 2 e 4)
            for i, m in enumerate(sorted(voic)):
                add("banjo", tt + i * 0.011, banjo(hz(m + 12), 0.45, 1.0 if gb % 2 else 0.7))
            # vassoura contínua em colcheias swingadas
            add("drums", t0 + swing(gb + 0.5) * BEAT, brush(0.15, 0.45))
        beat += nb
    # pequeno floreado de piano na intro
    if bn == 1:
        for i, m in enumerate([76, 79, 82, 84]):
            add("piano", t0 + (2 + i * 0.5) * BEAT, piano(hz(m), 1.2, 0.5))
    # melodia
    for (b, d, m) in MEL.get(bn, []):
        tt = t0 + swing(b) * BEAT
        dd = d * BEAT * 0.92
        if 11 <= bn <= 16:
            add("lead", tt, trumpet(hz(m), dd, 1.0))
            add("lead", tt, clarinet(hz(m - 12), dd, 0.35))
        elif bn >= 17:
            add("lead", tt, clarinet(hz(m), dd, 0.9))
            add("lead", tt, trumpet(hz(m - 12), dd, 0.55))
        else:
            add("lead", tt, clarinet(hz(m), dd, 1.0))

# ---------- efeitos: estalido do selo aos 2 compassos ----------
t_seal = 2 * BAR - 0.04
n = int(0.35 * SR)
tt = np.arange(n) / SR
crack = rng.normal(0, 1, n) * np.exp(-tt * 40)
crack = sosfilt(butter(2, [800, 6000], "band", fs=SR, output="sos"), crack)
thump = np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 25)
add("fx", t_seal, 0.5 * crack + 0.3 * thump)

# ---------- mistura ----------
lvl = {"tuba": 0.9, "piano": 0.75, "banjo": 0.6, "lead": 1.0, "drums": 0.7, "fx": 1.0}
out = sum(mix[k] * v for k, v in lvl.items())

# sala: reverberação curta
ir_n = int(0.7 * SR)
ir = rng.normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR * 7)
ir = sosfilt(butter(2, 3500, "low", fs=SR, output="sos"), ir)
wet = np.convolve(out, ir)[: len(out)]
wet *= 0.12 * np.abs(out).max() / (np.abs(wet).max() + 1e-9)
out = out + wet

# som de gramofone: banda limitada + saturação suave
out = sosfilt(butter(2, [110, 7000], "band", fs=SR, output="sos"), out)
out = np.tanh(1.4 * out / (np.abs(out).max() + 1e-9)) / np.tanh(1.4)

# crepitar de vinil + chiado
N = len(out)
crk = np.zeros(N)
idx = rng.integers(0, N, int(TOTAL * 9))
crk[idx] = rng.normal(0, 1, len(idx)) * rng.choice([0.15, 0.4, 1.0], len(idx), p=[0.7, 0.25, 0.05])
crk = sosfilt(butter(2, [1000, 8000], "band", fs=SR, output="sos"), crk) * 0.25
hiss = sosfilt(butter(2, [3000, 8000], "band", fs=SR, output="sos"), rng.normal(0, 1, N)) * 0.006
out = out * 0.85 + crk + hiss

# fade final
fo = int(1.6 * SR)
out[-fo:] *= np.linspace(1, 0, fo) ** 2
out = out / np.abs(out).max() * 0.89

stereo = np.stack([out, out], 1)
pcm = (stereo * 32767).astype(np.int16)
path = os.path.join(os.path.dirname(__file__), "foxtrot.wav")
with wave.open(path, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("ok", path, round(TOTAL, 2), "s")
