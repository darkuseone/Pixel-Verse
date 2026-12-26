"""3D-скетч 5 «Гаражный консилиум» — timing for video (k3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d05'
FPS = 30
LUFS = -14.0
VEP = 'k3d05_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='починю!', g1='карбюратор', s1='свечи.', z1='повернул?', v2='консилиум!', c1='залить.',
            g2='бензин', v3='году.', v4='Дотолкаем!', c2='Поехали.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'g1', 'gena'), ('L', 's1', 'semenych'), ('L', 'z1', 'zina'), ('P', 1.1, 'later'), ('L', 'v2', 'crowd'),
    ('L', 'c1', 'twist'), ('P', 1.0, 'gauge'), ('L', 'g2', 'gena2'), ('L', 'v3', 'was'), ('L', 'v4', 'push'), ('P', 1.6, 'roll'),
    ('L', 'c2', 'drive'), ('P', 0.3, 'end'),
]
PAD = 0.06
SHOTS, VOICE = [], []
t = 0.0
for b in BEATS:
    if b[0] == 'L':
        k = b[1]; d = CLIP[k] + PAD
        VOICE.append((k, VEP, k, round(t + 0.02, 3), 0.0, CLIP[k], LINES[k][0], _cap(k)))
        name = b[2]
    else:
        d = b[1]; name = b[2]
    if SHOTS and SHOTS[-1]['name'] == name: SHOTS[-1]['t1'] += d
    else: SHOTS.append(dict(name=name, t0=t, t1=t + d, key=b[1] if b[0] == 'L' else None))
    t += d
DUR = round(t, 3)
CUTS = [s['t0'] for s in SHOTS]
NAMES = [s['name'] for s in SHOTS]
T0 = {s['name']: s['t0'] for s in SHOTS}
TWIST = T0['twist']                            # the cat: «Бензин залить.» — the gauge is at zero

SFX = [
    (C + 'anvil_clank.mp3', 0.05, 0.35), (S + 'old_car_start_go.mp3', 0.6, 0.35, 0.0, 1.1), (C + 'snow_steps.mp3', T0['gena'] - 0.2, 0.5),
    (C + 'cloth_rustle.mp3', T0['semenych'] + 0.1, 0.5), (C + 'snow_steps.mp3', T0['zina'] - 0.2, 0.45),
    (C + 'whoosh_3.mp3', T0['later'], 0.5), (C + 'anvil_clank.mp3', T0['later'] + 0.4, 0.25), (C + 'anvil_clank.mp3', T0['crowd'] + 1.2, 0.25),
    (C + 'gong_strong.mp3', TWIST, 0.3), (C + 'boing_cartoon.mp3', T0['gauge'] + 0.15, 0.35), (C + 'rimshot_joke.mp3', T0['push'] - 0.15, 0.35),
    (C + 'snow_steps.mp3', T0['push'] + 0.3, 0.6), (C + 'car_arrive_stop.mp3', T0['roll'], 0.5, 0.0, 2.5),
    (S + 'old_car_start_go.mp3', T0['drive'] - 0.2, 0.6),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'amb_winter_yard.mp3', 8.0, 0.0, DUR, 0.6, True, None),
    (CM + 'komiku_weekly_fair.mp3', 60.0, 0.0, TWIST, 0.75, True, VOICE_DIP),
    (CM + 'komiku_fetch_contest.mp3', 60.0, T0['gena2'], DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'gena': 1.9, 'semenych': 2.0, 'zina': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
