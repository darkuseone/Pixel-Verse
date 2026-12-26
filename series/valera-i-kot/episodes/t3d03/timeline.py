"""T3D-3 «Зина со мной» — timing for the picture (t3d03.py) and the sound (mix.py)."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / 'engine')]
from toy.kit import timeline, show, RADIO
S, C = 'series/valera-i-kot/sfx/', 'library/cc0/sfx/'
CAP = dict(v1='МЫШЬ! Мышь на СТОЛЕ! ЛОВИ её!', c1='Где-е?', v2='Да вот же, блядь! КОЛБАСУ мою жрёт!', c2='А-а-а! Так это ЗИНА! Она со мной!', m1='Мужчина, НЕ ОРИТЕ. Люди едят.', v3='Ты КОТ! Ты её ЖРАТЬ должен!', c3='ЗИНУ?! Ты чё, БОЛЬНОЙ?!', m2='ГОРЧИЧКИ принеси.', c4='Глухой, что ли? ГОРЧИЦУ! Бегом!', v4='Сука… Вам ОСТРУЮ… или ОБЫЧНУЮ?')
BEATS = [('L', 'v1', 'hook'), ('L', 'c1', 'lazy'), ('L', 'v2', 'there'), ('L', 'c2', 'zina'), ('L', 'm1', 'eat'), ('P', .75, 'stare'), ('L', 'v3', 'must'), ('L', 'c3', 'sick'), ('L', 'm2', 'ask'), ('L', 'c4', 'order'),
         ('L', 'v4', [('sad', 1.0), ('waiter', None)]), ('P', .9, 'waiter')]
globals().update(timeline('valera-i-kot', 't3d03', BEATS, CAP)); T0, T1, V0, DUR = (globals()[k] for k in ('T0', 'T1', 'V0', 'DUR'))

SFX = [(C + 'floor_squeak.mp3', .05, .4), (S + 'eat_salad.mp3', T0['lazy'] + .3, .35), (C + 'whoosh_3.mp3', T0['there'] - .05, .22), (C + 'cloth_rustle.mp3', T0['zina'] + .3, .5), (S + 'eat_salad.mp3', T0['eat'], .3), (S + 'clock_tick.mp3', T0['stare'], .8), (C + 'vinyl_scratch.mp3', T0['stare'] - .02, .18), (C + 'whoosh_3.mp3', T0['must'] - .05, .22), (S + 'spoon_plate.mp3', T0['ask'] + .05, .5), (S + 'spoon_plate.mp3', T0['ask'] + .8, .35),
       (C + 'slipper_steps.mp3', T0['waiter'] - .15, .5), (C + 'bottle_clink.mp3', T0['waiter'] + .15, .5), (C + 'rimshot_joke.mp3', DUR - .85, .3)]
BEDS = [('series/valera-i-kot/music/song_devyatka.mp3', 45.0, 0.0, DUR, .27, False, RADIO)]                    # one level all the way, no ducking (owner, 27.12.2026)
VFX, VGAIN = {}, {'valera': 1.9, 'cat': 2.0, 'tamara': 1.9, 'robot': 3.0}
if __name__ == '__main__': show(globals(), T0['waiter'])
