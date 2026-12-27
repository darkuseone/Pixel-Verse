"""3D-скетч 12 «Свет подорожал!» (неделя 3, пилот) — timing for video (k3d12.py) and audio (mix.py). Built from BEATS:
  ('L', key, shots)  a line (voice/k3d12_t/<key>.mp3) + PAD; shots = name or [(name, sec|None), ...] cuts inside the line
  ('P', sec, shot)   a silent beat.   Rick's-Clips pace (owner 19.12.2026): a new view every ~2 s, the camera never parks."""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d12'
FPS = 30
LUFS = -14.0
VEP = 'k3d12_t'
S = f'series/{SLUG}/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='свечах!', v2='армии!', c1='прапорщик.', v3='крутится?!', v4='провод?', g1='темноте', v5='свет!', g2='тарифу.',
            c2='светло.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', [('hook', 1.55), ('room', None)]),
    ('L', 'v2', [('fridge', 1.9), ('tv', 1.25), ('salute', None)]),
    ('L', 'c1', [('cat', 1.85), ('cave', None)]),
    ('L', 'v3', [('meter', 1.2), ('meterv', None)]),
    ('L', 'v4', 'cable'),
    ('P', 1.1, 'twist'),
    ('L', 'g1', [('gena', 1.55), ('flat', None)]),
    ('L', 'v5', 'valera2'),
    ('L', 'g2', [('gena2', 1.3), ('pilot', None)]),
    ('L', 'c2', 'button'), ('P', 0.5, 'button'),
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
TWIST = T0['twist']                     # the rug drops: behind it a hole into Gena's blazing flat — he's been living on Valera's meter

SFX = [
    (S + 'switch_click.mp3', 0.0, 0.6), (C + 'cloth_rustle.mp3', 0.25, 0.45), (C + 'whoosh_1.mp3', T0['room'] - 0.05, 0.25),
    (C + 'whoosh_3.mp3', T0['fridge'] - 0.05, 0.25), (C + 'fridge_door.mp3', T0['fridge'] + 0.5, 0.4), (C + 'wind_whistle.mp3', T0['fridge'] + 0.2, 0.15),
    (C + 'whoosh_1.mp3', T0['tv'] - 0.05, 0.25), (C + 'door_apartment_close.mp3', T0['tv'] + 0.45, 0.35),
    (C + 'whoosh_3.mp3', T0['salute'] - 0.05, 0.25), (C + 'slipper_steps.mp3', T0['salute'] + 0.1, 0.35),
    (C + 'whoosh_1.mp3', T0['cat'] - 0.05, 0.2), (C + 'teeth_chatter.mp3', T0['cave'] + 0.2, 0.25),
    (S + 'meter_whirr.mp3', T0['meter'] - 0.05, 0.9), (S + 'meter_whirr.mp3', T0['meterv'] + 0.9, 0.45),
    (C + 'whoosh_3.mp3', T0['cable'] - 0.05, 0.2), (C + 'slipper_steps.mp3', T0['cable'] + 0.3, 0.4), (C + 'floor_squeak.mp3', T0['cable'] + 1.4, 0.35),
    (S + 'rug_rip.mp3', TWIST + 0.05, 1.0), (S + 'floodlights_on.mp3', TWIST + 0.3, 0.7), (S + 'plaster_crumble.mp3', TWIST + 0.35, 0.45),
    (S + 'weld_crackle.mp3', T0['gena'] + 0.3, 0.25), (C + 'vinyl_scratch.mp3', T0['valera2'] - 0.05, 0.3),
    (S + 'weld_crackle.mp3', T0['gena2'] + 1.2, 0.2), (C + 'whoosh_1.mp3', T0['button'] - 0.05, 0.25),
    (C + 'rimshot_joke.mp3', DUR - 0.55, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (CM + 'komiku_mandolin.mp3', 60.0, 0.0, TWIST, 0.7, True, VOICE_DIP),
    (CM + 'komiku_fetch_contest.mp3', 60.0, TWIST + 0.5, DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'gena': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key') or ''}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
