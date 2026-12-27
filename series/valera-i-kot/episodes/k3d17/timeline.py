"""3D-скетч 17 «Вай-фай подорожал» (неделя 3, серия 6) — timing for video (k3d12.py) and audio (mix.py). Built from BEATS:
  ('L', key, shots)  a line (voice/k3d12_t/<key>.mp3) + PAD; shots = name or [(name, sec|None), ...] cuts inside the line
  ('P', sec, shot)   a silent beat.   Rick's-Clips pace (owner 19.12.2026): a new view every ~2 s, the camera never parks."""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d17'
FPS = 30
LUFS = -14.0
VEP = 'k3d17_t'
S = f'series/{SLUG}/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='соседском.', v2='Есть!', c1='качает.', v3='то!', v4='мой?', g1='сидит!', c2='армии.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', [('hook', 1.7), ('router', None)]),
    ('L', 'v2', [('phone', 1.9), ('yes', None)]), ('P', 0.4, 'yes'),
    ('L', 'c1', 'cat'),
    ('L', 'v3', [('type', 1.9), ('pass', None)]),
    ('P', 0.35, 'twist'),
    ('L', 'v4', 'twist'), ('P', 0.25, 'twist'),
    ('L', 'g1', [('rug', 1.5), ('gena', None)]), ('P', 0.6, 'gena'),
    ('L', 'c2', [('note', 1.5), ('button', None)]), ('P', 0.8, 'button'),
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
TWIST = T0['twist']                     # the network the whole entrance sits on is his own: the password is his catchphrase

SFX = [
    (C + 'gong_strong.mp3', 0.0, 0.3), (C + 'cloth_rustle.mp3', 0.15, 0.5), (S + 'fridge_hum.mp3', 0.0, 0.12),
    (C + 'whoosh_1.mp3', T0['router'] - 0.05, 0.22), (S + 'switch_click.mp3', T0['router'] + 0.9, 0.5),
    (C + 'whoosh_3.mp3', T0['phone'] - 0.05, 0.2),
    (C + 'phone_key_click.mp3', T0['phone'] + 0.35, 0.5), (C + 'phone_key_click.mp3', T0['phone'] + 0.75, 0.5),
    (C + 'phone_key_click.mp3', T0['phone'] + 1.1, 0.5), (C + 'sms_message.mp3', T0['yes'] - 0.1, 0.4),
    (C + 'chair_creak.mp3', T0['yes'] + 0.1, 0.4),
    (C + 'whoosh_1.mp3', T0['cat'] - 0.05, 0.2), (S + 'clock_tick.mp3', T0['cat'] + 0.2, 0.25),
    (C + 'whoosh_3.mp3', T0['type'] - 0.05, 0.2), (C + 'phone_key_click.mp3', T0['type'] + 0.3, 0.5),
    (C + 'phone_key_click.mp3', T0['type'] + 0.7, 0.5), (C + 'phone_key_click.mp3', T0['pass'] + 0.2, 0.5),
    (S + 'checkout_beep.mp3', T0['pass'] + 0.5, 0.35), (S + 'checkout_beep.mp3', T0['pass'] + 1.6, 0.35),
    (C + 'vinyl_scratch.mp3', TWIST - 0.05, 0.3), (C + 'boing_cartoon.mp3', TWIST + 0.3, 0.2),
    (S + 'rug_rip.mp3', T0['rug'] + 0.05, 0.6), (S + 'plaster_crumble.mp3', T0['rug'] + 0.3, 0.4),
    (S + 'party_grannies_amb.mp3', T0['rug'] + 0.4, 0.25),
    (C + 'whoosh_1.mp3', T0['note'] - 0.05, 0.22), (C + 'whoosh_3.mp3', T0['button'] - 0.05, 0.2),
    (C + 'rimshot_joke.mp3', DUR - 0.55, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (CM + 'komiku_shoe_shop.mp3', 60.0, 0.0, TWIST, 0.65, True, VOICE_DIP),
    (CM + 'komiku_fetch_contest.mp3', 60.0, TWIST + 0.4, DUR, 0.75, True, VOICE_DIP),
]
VFX = {'gena': 'lowpass=f=4200,aecho=0.6:0.4:18:0.25'}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'gena': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key') or ''}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
