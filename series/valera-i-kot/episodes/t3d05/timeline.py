"""T3D-5 «Лежанка» — timing for the picture (t3d05.py) and the sound (mix.py)."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / 'engine')]
from toy.kit import timeline, show, RADIO
S, C = 'series/valera-i-kot/sfx/', 'library/cc0/sfx/'
CAP = dict(v1='Сюрпри-из! ЦАРСКАЯ лежанка! ПЯТЬ ТЫСЯЧ!', c1='О-о-о! Вот это ВЕЩЬ!', v2='Это КОРОБКА, блядь!', c2='ПРОСТОР! Евроремонт!', v3='Да она с ПОДОГРЕВОМ! С эффектом ПАМЯТИ!', c3='Вот и ПОМНИ, сколько отдал.', v4='Лежи! ЛЕЖИ, сука!', c4='ПОМОГИТЕ! Душно! ДОРОГО!', v5='Всё! ВЕРНУ нахер! Где ЧЕК?!', c5='Какой чек?', c6='Две НЕДЕЛЬКИ посижу… и ОТДАМ.')
BEATS = [('L', 'v1', 'hook'), ('L', 'c1', [('wow', 1.15), ('jump', None)]), ('L', 'v2', 'box'), ('L', 'c2', 'euro'), ('L', 'v3', 'warm'), ('L', 'c3', 'laugh'), ('P', .65, 'stare'), ('L', 'v4', 'push'), ('L', 'c4', 'help'), ('L', 'v5', 'rage'), ('L', 'c5', 'check'), ('L', 'c6', 'check'), ('P', 1.0, 'check')]
globals().update(timeline('valera-i-kot', 't3d05', BEATS, CAP)); T0, T1, V0, DUR = (globals()[k] for k in ('T0', 'T1', 'V0', 'DUR'))
HOP = T0['jump'] + .30; LAND = T0['jump'] + .72
SFX = [(C + 'party_horn.mp3', .0, .22), (C + 'whoosh_1.mp3', HOP, .5), (C + 'canvas_bag_drop.mp3', LAND, .8), (C + 'cloth_rustle.mp3', T0['euro'] + .1, .5), (C + 'cloth_rustle.mp3', T0['warm'] + .2, .5), (S + 'clock_tick.mp3', T0['stare'], .8), (C + 'cloth_rustle.mp3', T0['push'], .8), (C + 'chair_creak.mp3', T0['push'] + .3, .4), (C + 'whoosh_3.mp3', T0['rage'] - .05, .22), (S + 'pen_scribble.mp3', T0['check'] + .2, .3), (S + 'clock_tick.mp3', DUR - 1.0, .7), (C + 'rimshot_joke.mp3', DUR - .8, .28)]
BEDS = [('series/valera-i-kot/music/song_sklad.mp3', 45.0, 0.0, DUR, .185, False, RADIO)]                    # one level all the way, no ducking (owner, 27.12.2026)
VFX, VGAIN = {}, {'valera': 1.9, 'cat': 2.0, 'tamara': 1.9, 'robot': 3.0}
if __name__ == '__main__': show(globals(), T0['check'])
