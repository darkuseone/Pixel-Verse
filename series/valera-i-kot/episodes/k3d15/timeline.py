"""3D-скетч 15 «Открой! Это я!» (неделя 3, серия 4) — timing for video (k3d12.py) and audio (mix.py). Built from BEATS:
  ('L', key, shots)  a line (voice/k3d12_t/<key>.mp3) + PAD; shots = name or [(name, sec|None), ...] cuts inside the line
  ('P', sec, shot)   a silent beat.   Rick's-Clips pace (owner 19.12.2026): a new view every ~2 s, the camera never parks."""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d15'
FPS = 30
LUFS = -14.0
VEP = 'k3d15_t'
S = f'series/{SLUG}/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='Дома!', v2='дома!', c1='там?', v3='Открывай!', c2='Докажите.', v4='армии!', c3='неверный.', v5='пароль?!', c4='Докторская.', v6='пароль!', c5='домой,')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'),
    ('L', 'v2', [('panel', 1.45), ('dial', None)]),
    ('L', 'c1', 'cat'),
    ('L', 'v3', 'valera'),
    ('L', 'c2', [('cat2', 1.85), ('slippers', None)]),
    ('L', 'v4', 'salute'),
    ('L', 'c3', 'keys'),
    ('L', 'v5', 'valera2'),
    ('P', 0.5, 'twist'),
    ('L', 'c4', [('twist', 1.7), ('deal', 1.3), ('corner', None)]),
    ('L', 'v6', 'kiosk'),
    ('L', 'c5', 'button'), ('P', 0.5, 'button'),
]
PAD = 0.07
SHOTS, VOICE = [], []


def _add(name, t, d, key=None):
    if SHOTS and SHOTS[-1]['name'] == name: SHOTS[-1]['t1'] += d
    else: SHOTS.append(dict(name=name, t0=t, t1=t + d, key=key))


t = 0.0
for b in BEATS:
    if b[0] == 'L':
        k = b[1]; d = CLIP[k] + PAD
        VOICE.append((k, VEP, k, round(t + 0.02, 3), 0.0, CLIP[k], LINES[k][0], _cap(k)))
        parts = [(b[2], None)] if isinstance(b[2], str) else b[2]
        tt = t
        for name, sec in parts:
            dd = sec if sec is not None else t + d - tt
            _add(name, tt, dd, k); tt += dd
    else:
        d = b[1]; _add(b[2], t, d)
    t += d
DUR = round(t, 3)
CUTS = [s['t0'] for s in SHOTS]
NAMES = [s['name'] for s in SHOTS]
T0 = {s['name']: s['t0'] for s in SHOTS}
TWIST = T0['twist']                     # the cat names the password: «Колбаса. Докторская.» — the pet runs the door

SFX = [
    (C + 'door_apartment_close.mp3', 0.0, 0.8), (S + 'amb_winter_yard.mp3', 0.0, 0.35), (C + 'wind_whistle.mp3', 0.3, 0.25),
    (C + 'cloth_rustle.mp3', 0.5, 0.5),
    (C + 'whoosh_1.mp3', T0['panel'] - 0.05, 0.22), (C + 'phone_key_click.mp3', T0['panel'] + 0.35, 0.6), (C + 'phone_key_click.mp3', T0['panel'] + 0.75, 0.6),
    (C + 'intercom_ring.mp3', T0['dial'] + 0.1, 0.45),
    (C + 'whoosh_3.mp3', T0['cat'] - 0.05, 0.2), (S + 'speaker_crackle.mp3', T0['cat'] + 0.05, 0.4),
    (C + 'teeth_chatter.mp3', T0['valera'] + 0.6, 0.35),
    (C + 'whoosh_1.mp3', T0['slippers'] - 0.05, 0.2), (C + 'snow_steps.mp3', T0['slippers'] + 0.1, 0.45),
    (C + 'whoosh_3.mp3', T0['salute'] - 0.05, 0.22), (C + 'wind_whistle.mp3', T0['salute'] + 0.3, 0.3),
    (C + 'whoosh_1.mp3', T0['keys'] - 0.05, 0.2), (C + 'keys_on_table.mp3', T0['keys'] + 0.25, 0.35),
    (C + 'teeth_chatter.mp3', T0['valera2'] + 0.2, 0.3),
    (C + 'vinyl_scratch.mp3', TWIST - 0.05, 0.3), (S + 'speaker_crackle.mp3', TWIST + 0.1, 0.45), (C + 'boing_cartoon.mp3', TWIST + 0.4, 0.22),
    (C + 'whoosh_3.mp3', T0['kiosk'] - 0.05, 0.25), (C + 'snow_steps.mp3', T0['kiosk'] - 0.05, 0.5), (S + 'checkout_beep.mp3', T0['kiosk'] + 2.6, 0.35),
    (C + 'intercom_ring.mp3', T0['button'] - 0.1, 0.35), (S + 'steel_door_open.mp3', T0['button'] + 0.1, 0.45),
    (C + 'rimshot_joke.mp3', DUR - 0.55, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (CM + 'komiku_shoe_shop.mp3', 60.0, 0.0, TWIST, 0.7, True, VOICE_DIP),
    (CM + 'komiku_fetch_contest.mp3', 60.0, TWIST + 0.4, DUR, 0.75, True, VOICE_DIP),
]
VFX = {'cat': 'highpass=f=350,lowpass=f=3800,acrusher=bits=10:mix=0.25'}

VGAIN = {'valera': 2.0, 'cat': 2.3}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key') or ''}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
