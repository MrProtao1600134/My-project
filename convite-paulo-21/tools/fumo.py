#!/usr/bin/env python3
"""Fumo de charuto (particulas) para compor sobre o plano do senhor de costas a janela.

uso: python3 tools/fumo.py OUTDIR N_FRAMES [W H EX EY]
Escreve OUTDIR/f0001.png ... (RGBA, W x H) a 30 fps: um fio de fumo a subir da mao (EX,EY),
com turbulencia, a abrir e a desvanecer, que sobe ao lado dele e se enrola por cima da cabeca.
"""
import os, sys
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

out, N = sys.argv[1], int(sys.argv[2])
W, H, EX, EY = (int(v) for v in (sys.argv[3:7] if len(sys.argv) > 6 else (708, 476, 204, 150)))
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(21)
FPS, DT = 30, 1 / 30

# particulas: x, y, vx, vy, idade, vida, peso, sigma inicial
P = np.zeros((0, 8))
def emit(n, x, y, vx, vy, spread, life, w, s0=.9):
    return np.column_stack([x + rng.normal(0, .6, n), y + rng.normal(0, .6, n),
                            vx + rng.normal(0, spread, n), vy + rng.normal(0, spread, n),
                            np.zeros(n), life * rng.uniform(.7, 1.2, n), np.full(n, w), np.full(n, s0)])

PUFFS = []                                 # (instante, duracao) de baforadas; sem baforadas: so o fio do charuto          # (instante, duracao) das baforadas por cima do ombro
HEAD = (150, 44)
SIG = [1.2, 2.5, 5, 9, 15]
for f in range(-60, N):                   # 2 s de "pre-roll" para o fumo ja estar no ar
    t = f * DT
    P = np.vstack([P, emit(26, EX, EY, 0, -32, 1.6, 6.0, .95)])
    for t0, d in PUFFS:
        if t0 <= t < t0 + d:
            k = 1 - (t - t0) / d
            P = np.vstack([P, emit(int(34 * k) + 3, HEAD[0], HEAD[1], -40 * k - 10, -9, 9, 4.2, .42, 6.0)])
    x, y = P[:, 0], P[:, 1]
    # turbulencia suave (campo de senos em deriva) + impulso para cima e leve corrente de ar para a esquerda
    tx = (16 * np.sin(.05 * y + 1.6 * t) + 9 * np.sin(.13 * y - 2.4 * t + 1.3) + 5 * np.sin(.21 * y + 3.1 * t + .7)
          - 20 * np.clip((EY - 120 - y) / 90, 0, 1))   # acima do ombro, uma corrente de ar leva-o por cima da cabeca
    ty = 8 * np.sin(.05 * x + 1.3 * t + .4) + 5 * np.cos(.09 * y + 2.1 * t)
    age_k = np.clip((P[:, 4] - .12) / .9, 0, 1)    # o fio sobe direito no inicio e so depois se enrola
    P[:, 2] += (tx * age_k - 4 - P[:, 2] * .35) * DT * 2.2
    P[:, 3] += (ty * age_k - 6 - (P[:, 3] + 16) * .25) * DT * 2.2
    P[:, 0] += P[:, 2] * DT; P[:, 1] += P[:, 3] * DT; P[:, 4] += DT
    P = P[(P[:, 4] < P[:, 5]) & (P[:, 1] > -40)]
    if f < 0:
        continue
    life = P[:, 4] / P[:, 5]
    sig = P[:, 7] + 12 * life ** 1.5
    wgt = P[:, 6] * (1 - life) ** 1.6 * (1 + 2.5 * np.exp(-P[:, 4] * 4))
    dens = np.zeros((H, W))
    for a, b in zip([0] + SIG[:-1], SIG):
        m = (sig > a) & (sig <= b) if b != SIG[-1] else sig > a
        if not m.any():
            continue
        g = np.zeros((H, W))
        xi = np.clip(P[m, 0].astype(int), 0, W - 1); yi = np.clip(P[m, 1].astype(int), 0, H - 1)
        np.add.at(g, (yi, xi), wgt[m])
        dens += gaussian_filter(g, b * .8)
    alpha = np.clip(1 - np.exp(-dens * 2.4), 0, .66)
    ember = np.zeros((H, W)); ember[EY, EX] = 1
    ember = gaussian_filter(ember, 1.1) * 22 * (0.85 + .15 * np.sin(t * 9))
    a = alpha                                # charuto escondido pelo corpo: so o fumo se ve
    rgb = np.empty((H, W, 3)); rgb[...] = (186, 184, 180)   # cinza: claro sobre o fato, escuro contra a janela
    img = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8)
    Image.fromarray(img, 'RGBA').save(f'{out}/f{f + 1:04d}.png')
print('ok', N)
