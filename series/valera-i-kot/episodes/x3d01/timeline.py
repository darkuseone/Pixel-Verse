"""Спецвыпуск 3D «Лифт застрял?!» — timing for video (x3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'x3d01'
FPS = 30
LUFS = -14.0
VEP = 'x3d01_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='этажами!', z1='сериал', v2='паники!', n1='мастера.', v3='ждать?!', n2='понедельника.', v4='«Люк»!', c1='Герой.',
            g1='забыли?', z2='первом.', v5='шахту!', g2='девятый!', v6='Стой!', c2='Поехал.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'z1', 'zina'), ('L', 'v2', 'bell'), ('L', 'n1', 'speaker'), ('L', 'v3', 'v_shout'), ('L', 'n2', 'speaker2'),
    ('L', 'v4', 'hatch'), ('L', 'c1', 'cat'), ('P', 0.6, 'roof'), ('L', 'g1', 'gena'), ('L', 'z2', 'zina_up'), ('L', 'v5', 'v_roof'),
    ('L', 'g2', 'gena_press'), ('L', 'v6', 'rush'), ('L', 'c2', 'cat_end'), ('P', 0.2, 'end'),
]
PAD = 0.06
SHOTS, VOICE = [], []
t = 0.0
for b in BEATS:
    if b[0] == 'L':
        k = b[1]; d = CLIP[k] + PAD
        VOICE.append((k, VEP, k, round(t + 0.02, 3), 0.0, CLIP[k], LINES[k][0], _cap(k)))
        SHOTS.append(dict(name=b[2], t0=t, t1=t + d, key=k))
    else:
        d = b[1]; SHOTS.append(dict(name=b[2], t0=t, t1=t + d))
    t += d
DUR = round(t, 3)
CUTS = [s['t0'] for s in SHOTS]
NAMES = [s['name'] for s in SHOTS]


def first(name):
    return next(s for s in SHOTS if s['name'] == name)


T0 = {s['name']: s['t0'] for s in SHOTS}
TWIST = T0['gena']                             # the doors open from outside: the lift has been on the ground floor all along

SFX = [
    (S + 'lift_stop_clunk.mp3', 0.0, 0.9), (C + 'door_knock.mp3', 0.5, 0.6),
    (S + 'lift_alarm_bell.mp3', T0['bell'] + 0.4, 0.55), (S + 'lift_alarm_bell.mp3', T0['bell'] + 1.6, 0.45),
    (S + 'speaker_crackle.mp3', T0['speaker'] - 0.15, 0.7), (S + 'speaker_crackle.mp3', T0['speaker2'] - 0.15, 0.6),
    (S + 'hatch_creak.mp3', T0['hatch'] + 1.2, 0.8), (C + 'cloth_rustle.mp3', T0['roof'], 0.5),
    (C + 'sliding_door_open.mp3', TWIST - 0.1, 0.8), (C + 'vinyl_scratch.mp3', TWIST + 0.05, 0.45),
    (C + 'phone_key_click.mp3', T0['gena_press'] + 1.4, 0.8), (C + 'sliding_door_open.mp3', T0['gena_press'] + 1.7, 0.6),
    (S + 'lift_rush_up.mp3', T0['rush'] - 0.1, 0.9), (C + 'whoosh_3.mp3', T0['rush'] + 0.6, 0.5),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (MUS + 'operation_sneaky_15s.mp3', 15.0, 0.0, TWIST, 0.75, True, VOICE_DIP),
    (CM + 'komiku_fetch_contest.mp3', 42.0, TWIST + 0.2, DUR, 0.8, True, VOICE_DIP),
]
PHONE = 'highpass=f=320,lowpass=f=3200,acompressor=threshold=0.2:ratio=4,volume=1.25'
VFX = {'nina': PHONE}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.1, 'nina': 2.0, 'gena': 1.9}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
