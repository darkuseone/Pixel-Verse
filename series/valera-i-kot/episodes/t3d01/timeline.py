"""T3D-1 «Ты куда пошёл?» — timing for the picture (t3d01.py) and the sound (mix.py). BEATS like in k3d18: ('L', key, shots) / ('P', sec, shot)."""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG, EP, FPS, LUFS, VEP = 'valera-i-kot', 't3d01', 24, -14.0, 't3d01_t'
S, C, CM = f'series/{SLUG}/sfx/', 'library/cc0/sfx/', 'library/cc0/music/'
LINES = {k: (w, t) for k, w, t in json.load(open(ROOT / 'series' / SLUG / 'voice/t3d01/lines_src.json'))}
CAP = dict(v1='Встала, красавица. РОВНО!', v2='Э! Ты куда ПОШЁЛ?', c1='НИКУДА.', v3='А чё на ЁЛКУ смотришь?', c2='Я… СКВОЗЬ неё смотрю.', v4='А лапа чё на ШАРИКЕ?!', c3='Это шарик НА ЛАПЕ.',
           v5='Так. Уронишь — КАСТРИРУЮ.', c4='Валер… ты УЖЕ.', v6='Бля…', c5='Мне терять НЕЧЕГО.', v7='Не-не-не! Дембель! Дембель, НЕ НАДО!', v8='С-сука…', c6='Вот теперь — РОВНО.')


def _dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') - .05 for k in LINES}
BEATS = [
    ('L', 'v1', [('hook', 1.3), ('proud', None)]), ('P', .55, 'sneak'), ('L', 'v2', 'where'), ('L', 'c1', 'nowhere'), ('L', 'v3', 'lean'), ('L', 'c2', [('gaze', 1.0), ('through', None)]),
    ('L', 'v4', [('paw', .8), ('outrage', None)]), ('L', 'c3', 'ball'), ('L', 'v5', [('threat', .95), ('nose', None)]), ('L', 'c4', 'already'), ('L', 'v6', 'realise'), ('L', 'c5', 'doom'),
    ('L', 'v7', [('push', .5), ('leap', .95), ('lean2', .75), ('pov', None)]), ('P', .5, 'crash'), ('L', 'v8', 'under'), ('L', 'c6', 'level'), ('P', .75, 'level'),
]
SHOTS, VOICE = [], []
t = 0.0
for b in BEATS:
    d = CLIP[b[1]] if b[0] == 'L' else b[1]
    if b[0] == 'L': VOICE.append((b[1], VEP, b[1], round(t, 3), 0.0, CLIP[b[1]], LINES[b[1]][0], CAP[b[1]]))
    tt = t
    for name, sec in ([(b[2], None)] if isinstance(b[2], str) else b[2]):
        dd = sec if sec is not None else t + d - tt
        if SHOTS and SHOTS[-1]['name'] == name: SHOTS[-1]['t1'] = tt + dd
        else: SHOTS.append(dict(name=name, t0=tt, t1=tt + dd))
        tt += dd
    t += d
N = round(t * FPS); DUR = N / FPS
for q in SHOTS: q['f0'], q['f1'] = round(q['t0'] * FPS), round(q['t1'] * FPS)
T0 = {q['name']: q['f0'] / FPS for q in SHOTS}
V0 = {v[0]: v[3] for v in VOICE}
TWIST = T0['already']; CRASH = T0['crash']

SFX = [
    (S + 'ornament_clink.mp3', .15, .5), (C + 'whoosh_3.mp3', T0['proud'] - .05, .2), (C + 'floor_squeak.mp3', T0['sneak'] + .02, .5), (C + 'floor_squeak.mp3', T0['sneak'] + .3, .35), (C + 'vinyl_scratch.mp3', T0['where'] - .12, .5),
    (C + 'whoosh_1.mp3', T0['where'] - .04, .3), (C + 'whoosh_3.mp3', T0['nowhere'] - .05, .25), (C + 'whoosh_1.mp3', T0['lean'] - .05, .25), (C + 'whoosh_3.mp3', T0['gaze'] - .05, .2), (S + 'ornament_clink.mp3', T0['paw'] + .12, .9), (C + 'whoosh_1.mp3', T0['outrage'] - .05, .3),
    (S + 'ornament_clink.mp3', T0['ball'] + .3, .4), (C + 'whoosh_1.mp3', T0['threat'] - .05, .28), (C + 'whoosh_3.mp3', T0['nose'] - .05, .22), (S + 'clock_tick.mp3', T0['already'] + .05, .55), (C + 'gong_strong.mp3', T0['realise'] + .02, .45), (S + 'switch_click.mp3', T0['doom'] - .02, .9),
    (S + 'ornament_clink.mp3', T0['push'] + .22, 1.0), (C + 'whoosh_1.mp3', T0['leap'] - .05, .5), (S + 'hatch_creak.mp3', T0['lean2'] - .1, .7), (C + 'whoosh_1.mp3', T0['pov'] + .35, .6),
    (S + 'tree_crash.mp3', CRASH - .06, 1.25), (S + 'jars_clink_crate.mp3', CRASH + .02, .6), (S + 'twig_snap_ornament.mp3', CRASH + .1, .7), (S + 'mandarins_tumble.mp3', CRASH + .3, .4), (S + 'ornament_clink.mp3', T0['under'] + .75, .4), (C + 'whoosh_3.mp3', T0['level'] - .05, .2),
    (C + 'rimshot_joke.mp3', DUR - .72, .3),
]
DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [(CM + 'happy_lullaby.mp3', 40.0, 0.0, T0['where'] - .1, .55, True, DIP), (CM + 'komiku_weekly_fair.mp3', 60.0, T0['where'] + .15, T0['already'], .5, True, DIP), (CM + 'happy_lullaby.mp3', 40.0, T0['level'], DUR, .8, True, DIP)]
VFX, VGAIN = {}, {'valera': 1.9, 'cat': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['f0']:4d}-{s['f1']:4d} {s['name']}")
    print('N', N, 'DUR', DUR, 'twist', f'{TWIST / DUR:.0%}')
