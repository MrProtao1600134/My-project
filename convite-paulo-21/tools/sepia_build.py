#!/usr/bin/env python3
"""Monta o video-convite sepia N°21 com filmagens de arquivo (dominio publico) + foxtrot de 1925.

uso: python3 tools/sepia_build.py SEGDIR MUSICA OUT.mp4 [WORKDIR]
  SEGDIR  pasta com os excertos (L_*.mp4, O_*.mp4, I_*.mp4) tirados dos filmes de 1927-28
  MUSICA  'Charleston (Fox Trot)', Golden Gate Orchestra, 1925 (Internet Archive, charleston1925)
"""
import json, os, subprocess, sys

SEG, MUS, OUT = sys.argv[1:4]
WORK = sys.argv[4] if len(sys.argv) > 4 else '/tmp/n21_work'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS = os.path.join(ROOT, 'sepia', 'cartoes')
os.makedirs(WORK, exist_ok=True)
FPS = 30
BEAT, PHASE = 0.3004, 0.285          # 200 BPM medidos na gravacao; cortes caem na batida

# (tipo, fonte, inicio, batidas, centro-x do recorte 4:5, legenda {who,line,cap}, flash)
SHOTS = [
    ('card', 'abre', 0, 8, 0, None, False),
    ('film', 'I_doorman', 14.0, 8, .50, dict(cap='Terça-feira, 22 de Dezembro<br>19h59 · algures na cidade'), False),
    ('film', 'L_nighthawk', 4.0, 12, .45, dict(cap='Uma porta sem nome.<br>Três pancadas.'), False),
    ('film', 'L_nighthawk', 12.8, 8, .50, dict(who='O porteiro', line='— Festa privada. Senha?'), False),
    ('card', 'vinte', 0, 6, 0, None, True),
    ('film', 'L_nighthawk', 8.0, 10, .50, dict(who='O porteiro', line='— Bem-vindo aos Loucos Anos&nbsp;20… +1'), True),
    ('film', 'L_door', 16.0, 8, .50, dict(cap='A noite secreta de<br>Paulo Guerreiro'), False),
    ('film', 'O_balloon', 8.0, 8, .50, dict(cap='A noite secreta de<br>Paulo Guerreiro'), False),
    ('film', 'L_club', 10.0, 6, .50, None, False),
    ('film', 'L_door', 4.0, 12, .12, dict(who='A anfitriã', line='— Para ti. O Paulo está à tua espera…'), False),
    ('film', 'L_tuxw', 0.0, 10, .50, dict(who='A anfitriã', line='— …para celebrar os 21 anos dele.'), False),
    ('card', 'hora', 0, 10, 0, None, True),
    ('film', 'O_crowd', 14.0, 8, .50, None, False),
    ('film', 'I_ritz', 76.5, 8, .50, dict(who='O cavalheiro', line='— Fato, laço e chapéu, meu caro.'), False),
    ('film', 'L_furs', 6.0, 8, .70, dict(who='A dama', line='— E pérolas, querida. Sempre pérolas.'), False),
    ('card', 'dress', 0, 8, 0, None, True),
    ('film', 'O_dance', 40.0, 6, .50, None, False),
    ('card', 'cadeira', 0, 8, 0, None, True),
    ('film', 'L_boss', 3.5, 10, .50, dict(who='Paulo', line='— Revelo-te o local secreto…'), False),
    ('film', 'L_boss', 13.6, 8, .50, dict(who='Paulo', line='— …quando confirmares este convite.'), False),
    ('card', 'fim', 0, 22, 0, None, True),
]

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])

# 1) legendas
subs = [dict(id=f's{i:02d}', who=s[5].get('who', ''), line=s[5].get('line', ''), cap=s[5].get('cap', ''))
        for i, s in enumerate(SHOTS) if s[0] == 'film' and s[5]]
subs.append(dict(id='blank', who='', line='', cap=''))
json.dump(subs, open(f'{WORK}/subs.json', 'w'))
run(['node', os.path.join(ROOT, 'tools/legendas.js'), f'{WORK}/subs.json', WORK])

# 2) planos
SEPIA = 'colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131'
CURVE = "curves=all='0/0.035 0.22/0.15 0.55/0.55 0.85/0.88 1/0.96'"
def flick(flash, amp):
    f = f"{amp}*sin(t*41)+{amp*.6}*sin(t*97+1)"
    return f"eq=brightness='{f}+if(lt(t,0.12),0.55*(1-t/0.12),0)':eval=frame" if flash else f"eq=brightness='{f}':eval=frame"

parts, beat_acc = [], 0
for i, (kind, src, t0, beats, cx, sub, flash) in enumerate(SHOTS):
    a = 0 if i == 0 else PHASE + BEAT * beat_acc
    beat_acc += beats
    b = PHASE + BEAT * beat_acc
    nf = round(b * FPS) - round(a * FPS)
    dur = nf / FPS + .2
    out = f'{WORK}/p{i:02d}.mp4'
    if kind == 'card':
        z = "zoompan=z='1+0.0006*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30"
        vf = (f"[0:v]scale=1188:2112,{z},format=rgb24,noise=alls=7:allf=t+u,{flick(flash, .012)},"
              f"vignette=PI/5,format=yuv420p[v]")
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-t', str(dur), '-i', f'{CARDS}/{src}.png',
             '-filter_complex', vf, '-map', '[v]', '-frames:v', str(nf), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', out])
    else:
        ov = f'{WORK}/s{i:02d}.png' if sub else f'{WORK}/blank.png'
        z = "zoompan=z='1+0.0011*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1350:fps=30"
        vf = (f"[0:v]fps=30,crop=ih*4/5:ih:(iw-ih*4/5)*{cx}:0,scale=1620:2026:flags=lanczos,{z},"
              f"format=rgb24,{SEPIA},{CURVE},noise=alls=16:allf=t+u,{flick(flash, .022)},vignette=PI/4.2,"
              f"pad=1080:1920:0:285:black[f];[f][1:v]overlay=0:0,format=yuv420p[v]")
        run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-t', str(dur), '-i', f'{SEG}/{src}.mp4', '-i', ov,
             '-filter_complex', vf, '-map', '[v]', '-frames:v', str(nf), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', out])
    parts.append(out)
    print(f'{i:02d} {src:12s} {a:6.2f}-{b:6.2f} ({nf} fr)', flush=True)

total = round((PHASE + BEAT * beat_acc) * FPS) / FPS
open(f'{WORK}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{WORK}/list.txt', '-c', 'copy', f'{WORK}/video.mp4'])

# 3) som: o disco de 1925 desde o inicio, a acabar em fade no cartao final
af = (f"atrim=0:{total},asetpts=N/SR/TB,highpass=f=45,lowpass=f=9500,"
      f"afade=t=in:d=0.08,afade=t=out:st={total-3.2}:d=3.2,loudnorm=I=-14:TP=-1.2:LRA=11")
run(['ffmpeg', '-v', 'error', '-y', '-i', MUS, '-af', af, '-ar', '48000', '-ac', '2', f'{WORK}/audio.wav'])

# 4) WhatsApp: x264 em 2 passagens (~2.6 Mb/s) + AAC
br = '2600k'
for ps in (1, 2):
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', f'{WORK}/video.mp4', '-i', f'{WORK}/audio.wav', '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-b:v', br,
           '-pass', str(ps), '-passlogfile', f'{WORK}/x264']
    cmd += ['-an', '-f', 'mp4', os.devnull] if ps == 1 else ['-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', OUT]
    run(cmd)
print('total', total, 's ->', OUT)
