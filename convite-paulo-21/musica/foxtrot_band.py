"""Foxtrot anos 20 para banda (arranjo original) -> MIDI -> áudio com instrumentos reais (FluidR3 GM).

120 BPM (1 compasso = 2 s), Fá maior, 26 compassos = 52 s, sincronizado com o vídeo:
  c.1-4   (0-8 s)   banda ouvida atrás da porta (abafada na pós-produção)
  c.5-6   (8-12 s)  porta abre: fanfarra de metais + rufo
  c.7-14  (12-28 s) refrão: trompete, clarinete, saxofones, tuba, banjo, piano, vassouras
  c.15-18 (28-36 s) ponte: saxofones harmonizados
  c.19-22 (36-44 s) break: piano stride sozinho (suspense da cadeira) + crescendo
  c.23-24 (44-48 s) shout chorus: banda toda em bloco
  c.25-26 (48-52 s) final: acorde F6 com prato
"""
import mido, random
random.seed(21)
TPB = 480
BPM = 120
SW = 0.1  # swing

CH = {  # raiz (midi), intervalos
    "F": (41, [0, 4, 7, 9]), "D7": (38, [0, 4, 7, 10]), "G7": (43, [0, 4, 7, 10]),
    "C7": (36, [0, 4, 7, 10]), "Gm7": (43, [0, 3, 7, 10]), "Bb": (34, [0, 4, 7, 9]),
    "Bbm": (34, [0, 3, 7, 9]),
}
def pcs(c): r, iv = CH[c]; return {(r + i) % 12 for i in iv}
def below(m, c, n=3, gap=1):
    """n notas do acorde imediatamente abaixo de m (harmonização em bloco)."""
    out, p, used = [], m - gap, {m % 12}
    while len(out) < n and p > 40:
        if p % 12 in pcs(c) and p % 12 not in used:
            out.append(p); used.add(p % 12)
        p -= 1
    return out
def voicing(c, top, n=3):
    out, p, used = [], top, set()
    while len(out) < n:
        if p % 12 in pcs(c) and p % 12 not in used:
            out.append(p); used.add(p % 12)
        p -= 1
    return out

BARS = [  # (secção, [(acorde, tempos)])
    ("intro", [("F", 4)]), ("intro", [("D7", 4)]), ("intro", [("G7", 2), ("C7", 2)]), ("intro", [("F", 4)]),
    ("fan", [("C7", 4)]), ("fan2", [("C7", 4)]),
    ("cho", [("F", 4)]), ("cho", [("D7", 4)]), ("cho", [("G7", 4)]), ("cho", [("C7", 4)]),
    ("cho", [("F", 4)]), ("cho", [("D7", 4)]), ("cho", [("Gm7", 2), ("C7", 2)]), ("cho", [("F", 2), ("C7", 2)]),
    ("bri", [("Bb", 4)]), ("bri", [("Bbm", 4)]), ("bri", [("F", 2), ("D7", 2)]), ("bri", [("G7", 2), ("C7", 2)]),
    ("brk", [("F", 4)]), ("brk", [("D7", 4)]), ("brk", [("G7", 4)]), ("brk2", [("C7", 4)]),
    ("sho", [("F", 2), ("D7", 2)]), ("sho", [("Gm7", 2), ("C7", 2)]),
    ("end", [("F", 4)]), ("rest", [("F", 4)]),
]
MEL = {
    1: [(0, 1.5, 77), (1.5, .5, 76), (2, 1, 77), (3, 1, 72)],
    2: [(0, 1.5, 78), (1.5, .5, 76), (2, 1, 74), (3, 1, 72)],
    3: [(0, 1, 71), (1, 1, 74), (2, 1, 76), (3, 1, 79)],
    4: [(0, 2.5, 77)],
    6: [(2, .5, 70), (2.5, .5, 72), (3, .5, 74), (3.5, .5, 76)],
    7: [(0, 1.5, 77), (1.5, .5, 76), (2, 1, 77), (3, 1, 72)],
    8: [(0, 1.5, 78), (1.5, .5, 76), (2, 1, 74), (3, 1, 72)],
    9: [(0, 1, 71), (1, 1, 74), (2, 1, 77), (3, 1, 76)],
    10: [(0, 1.5, 79), (1.5, .5, 77), (2, 2, 76)],
    11: [(0, 1.5, 77), (1.5, .5, 76), (2, 1, 77), (3, 1, 81)],
    12: [(0, 1.5, 81), (1.5, .5, 78), (2, 1, 74), (3, 1, 78)],
    13: [(0, 1, 74), (1, 1, 70), (2, 1, 76), (3, 1, 72)],
    14: [(0, 2, 77), (2, .5, 72), (2.5, .5, 74), (3, .5, 76), (3.5, .5, 74)],
    15: [(0, 1.5, 77), (1.5, .5, 74), (2, 2, 70)],
    16: [(0, 1.5, 77), (1.5, .5, 73), (2, 2, 70)],
    17: [(0, 1, 69), (1, 1, 72), (2, 1, 78), (3, 1, 81)],
    18: [(0, 1.5, 79), (1.5, .5, 77), (2, 1, 76), (3, .5, 74), (3.5, .5, 76)],
    23: [(0, 1, 81), (1, .5, 79), (1.5, .5, 77), (2, 1, 78), (3, 1, 81)],
    24: [(0, 1, 82), (1, 1, 81), (2, 1, 79), (3, .5, 76), (3.5, .5, 79)],
    25: [(0, 3.5, 81)],
}

# canais: 0 trompete, 1 clarinete, 2 sax alto, 3 sax tenor, 4 trombone, 5 tuba, 6 banjo, 7 piano, 8 contrabaixo, 9 bateria
PROG = {0: 56, 1: 71, 2: 65, 3: 66, 4: 57, 5: 58, 6: 105, 7: 0, 8: 32}
ev = []  # (tick, ordem, msg)
def T(beat): return max(0, int(round(beat * TPB)))
def note(ch, beat, dur, m, vel, hum=True):
    if hum:
        beat += random.uniform(-.012, .012); vel += random.randint(-6, 6)
    vel = max(1, min(127, vel))
    ev.append((T(beat), 1, mido.Message("note_on", channel=ch, note=m, velocity=vel)))
    ev.append((T(beat + dur), 0, mido.Message("note_off", channel=ch, note=m, velocity=0)))
def sw(b):
    f = b % 1
    return b + SW if abs(f - .5) < 1e-6 else b
def cc(ch, beat, num, val): ev.append((T(beat), 0, mido.Message("control_change", channel=ch, control=num, value=val)))
def bend(ch, beat, val): ev.append((T(beat), 0, mido.Message("pitchwheel", channel=ch, pitch=val)))

for ch, p in PROG.items():
    ev.append((0, 0, mido.Message("program_change", channel=ch, program=p)))
    cc(ch, 0, 7, 110); cc(ch, 0, 11, 127); cc(ch, 0, 91, 40)
ev.append((0, 0, mido.Message("program_change", channel=9, program=40)))  # kit de vassouras
cc(9, 0, 91, 30)
cc(0, 0, 10, 70); cc(1, 0, 10, 40); cc(2, 0, 10, 52); cc(3, 0, 10, 76); cc(4, 0, 10, 88); cc(6, 0, 10, 38); cc(7, 0, 10, 64)

for bi, (sec, chords) in enumerate(BARS):
    bn = bi + 1
    b0 = bi * 4
    beat = 0
    for c, nb in chords:
        root, iv = CH[c]
        fifth = root + 7 if root + 7 <= 45 else root - 5
        for k in range(nb):
            gb = beat + k
            tb = b0 + gb
            full = sec in ("intro", "cho", "bri", "sho")
            if sec == "end" or sec == "rest":
                continue
            # --- tuba (2 tempos) / contrabaixo a andar no shout ---
            if sec in ("intro", "cho", "bri", "fan2") and gb % 2 == 0:
                note(5, tb, 1.6, root if gb % 4 == 0 else fifth, 100)
            if sec == "brk" and gb % 2 == 0:
                note(5, tb, 1.2, root if gb % 4 == 0 else fifth, 62)
            if sec == "brk2":
                note(5, tb, .9, [root, root + 4, fifth + 12 if fifth < 40 else fifth, root + 10][gb % 4], 60 + gb * 10)
            if sec == "sho":
                walk = [root, root + 4, root + 7, root + 9 if 9 in iv else root + 10]
                note(8, tb, .9, walk[gb % 4] + 12, 105)
                if gb % 2 == 0: note(5, tb, 1.5, root if gb % 4 == 0 else fifth, 105)
            # --- banjo: 4 tempos, acentos em 2 e 4 ---
            if full or sec == "fan2":
                v = voicing(c, 69 if c not in ("Bb", "Bbm") else 70, 4)
                for i, m in enumerate(sorted(v)):
                    note(6, tb + i * .02, .32, m, 92 if gb % 2 else 74)
            # --- piano stride ---
            if full or sec in ("brk", "brk2", "fan2"):
                pv = 76 if sec in ("brk", "brk2") else 62
                if gb % 2 == 0:
                    bass = (root if gb % 4 == 0 else fifth) + 12
                    note(7, tb, .45, bass, pv + 6); note(7, tb, .45, bass - 12, pv - 10)
                else:
                    for m in voicing(c, 66, 3): note(7, tb, .4, m, pv)
            # --- bateria ---
            if full or sec == "fan2" or sec.startswith("brk"):
                soft = sec.startswith("brk")
                if gb % 2 == 1: note(9, tb, .2, 38, 70 if soft else 104)   # vassoura no 2 e 4
                else: note(9, tb, .2, 36, 40 if soft else 82)              # bombo no 1 e 3
                note(9, sw(tb + .5), .1, 38, 38 if soft else 60)            # colcheia swingada
                if sec in ("cho", "sho"): note(9, tb, .15, 42, 58)          # prato de choque
                if sec == "cho" and gb % 2 == 1: note(9, sw(tb + .5), .1, 76, 55)  # woodblock
        beat += nb

    # --- secções de sopros ---
    if sec in ("intro", "cho"):
        bt = 0
        for c, nb in chords:  # saxofones + trombone: almofada suave
            for i, m in enumerate(voicing(c, 68, 3)): note([2, 3, 4][i], b0 + bt, nb - .1, m, 56)
            bt += nb
    if sec == "bri":  # saxofones com a melodia em bloco, trompete com surdina a responder
        for (b, d, m) in MEL.get(bn, []):
            cchord = chords[0][0] if b < chords[0][1] else chords[-1][0]
            note(2, b0 + sw(b), d * .92, m - 12, 96)
            for i, mm in enumerate(below(m - 12, cchord, 2)): note([3, 4][i], b0 + sw(b), d * .92, mm, 84)
    if sec == "fan":  # fanfarra: porta abre
        hits = [(0, 1.6, 112), (2.5, .35, 104), (3.5, .45, 108)]
        for b, d, v in hits:
            for i, m in enumerate([79] + below(79, "C7", 3)): note([0, 2, 3, 4][i], b0 + b, d, m, v)
            note(5, b0 + b, d, 36, v); note(7, b0 + b, d, 48, v); note(1, b0 + b, d, 84, v - 10)
        note(9, b0, 2.5, 49, 118); note(9, b0, .3, 36, 110)
        note(9, b0 + 2.5, .2, 38, 100); note(9, b0 + 3.5, .2, 38, 110); note(9, b0 + 3.5, .8, 55, 90)
    if sec == "fan2":  # resposta de metais + rufo para o refrão
        for b, d, v in [(0, .35, 108), (1, .35, 108)]:
            for i, m in enumerate([82] + below(82, "C7", 3)): note([0, 2, 3, 4][i], b0 + b, d, m, v)
        for s in range(8): note(9, b0 + 2 + s * .25, .1, 38, 70 + s * 6)
        bend(4, b0 + 2, -8192)  # trombone em glissando para o refrão
        note(4, b0 + 2, 1.9, 53, 96)
        for s in range(1, 17): bend(4, b0 + 2 + s * .1, int(-8192 + s * 512))
        bend(4, b0 + 3.95, 0)
    if sec == "cho":  # clarinete: obbligato nas notas longas
        if bn in (8, 10, 12, 14):
            c = chords[-1][0]
            arp = sorted(voicing(c, 89, 4), reverse=True)
            for i, m in enumerate(arp): note(1, b0 + sw(2 + i * .5), .45, m, 74)
        cc(9, b0, 0, 0)
    if sec in ("cho",) and bn == 7: note(9, b0, 2, 49, 112)
    if sec == "bri" and bn == 15: note(9, b0, 2, 49, 96)
    if sec == "bri":
        for (b, d, m) in [(2.5, .5, 0)]:
            pass
    if sec == "brk":  # piano: melodia na mão direita, oitava acima, suave
        src = {19: 1, 20: 2, 21: 3}[bn]
        for (b, d, m) in MEL[src]: note(7, b0 + sw(b), d * .9, m + 12, 64)
    if sec == "brk2":  # crescendo: sopros em C7 + rufo
        for i, m in enumerate([76] + below(76, "C7", 3)):
            ch = [0, 2, 3, 4][i]
            note(ch, b0, 3.9, m, 90)
            for s in range(17): cc(ch, b0 + s * .24, 11, 40 + s * 5)
        for s in range(16): note(9, b0 + s * .25, .1, 38, 50 + s * 4)
        note(9, b0 + 3.5, .4, 49, 100)
    if sec == "sho":
        note(9, b0, 2, 49, 115) if bn == 23 else None
        for ch in (0, 2, 3, 4): cc(ch, b0, 11, 127)
    if sec == "end":
        hit = [81, 77, 74, 72, 69]
        for i, m in enumerate(hit[:4]): note([0, 2, 3, 4][i], b0, 3.5, m, 118)
        note(1, b0, 3.5, 89, 100)
        note(5, b0, 3, 29, 115); note(8, b0, 2, 41, 110)
        for m in [41, 53, 57, 60, 62, 65]: note(7, b0, 4, m, 100)
        for m in sorted(voicing("F", 69, 4)): note(6, b0, 1, m, 110)
        note(9, b0, 4, 49, 127); note(9, b0, 4, 57, 110); note(9, b0, .4, 36, 120)
        for s in range(10): note(9, b0 + 1 + s * .2, .1, 38, 60 - s * 4)

    # --- melodia principal ---
    for (b, d, m) in MEL.get(bn, []):
        if sec in ("intro", "cho"):
            note(0, b0 + sw(b), d * .9, m, 104)
        elif sec == "fan2":
            note(0, b0 + sw(b), d * .9, m, 110); note(2, b0 + sw(b), d * .9, m - 12, 90)
        elif sec == "sho":
            c = chords[0][0] if b < chords[0][1] else chords[-1][0]
            note(0, b0 + sw(b), d * .9, m, 118)
            note(1, b0 + sw(b), d * .9, m + 12 if m < 82 else m, 88)
            for i, mm in enumerate(below(m, c, 3)): note([2, 3, 4][i], b0 + sw(b), d * .9, mm, 100)

ev.sort(key=lambda e: (e[0], e[1]))
mid = mido.MidiFile(ticks_per_beat=TPB)
tr = mido.MidiTrack(); mid.tracks.append(tr)
tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))
last = 0
for t, _, msg in ev:
    tr.append(msg.copy(time=t - last)); last = t
import os
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "foxtrot_band.mid")
mid.save(out)
print("ok", out, len(ev))
