"""T3D-6 «Служебный транспорт» — timing for the picture (t3d06.py) and the sound (mix.py)."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / 'engine')]
from toy.kit import timeline, show, RADIO
S, C = 'series/valera-i-kot/sfx/', 'library/cc0/sfx/'
CAP = dict(c1='ДОРОГУ! Дорогу, ПЕХОТА!', v1='А ну СЛЕЗЬ с пылесоса!', c2='Это НЕ пылесос! Это СЛУЖЕБНЫЙ транспорт!', v2='А-а-ай! МИЗИНЕЦ, сука!', c3='ЛЕВЕЕ бери! Там ВТОРОЙ!', v3='А-А-АЙ, блядь!', r1='Обнаружен КРУПНЫЙ мусор.', v4='Это кто тут МУСОР?!', c4='Не спорь с ТЕХНИКОЙ, Валер.', v5='Я его сейчас в ОКНО выкину!', r2='Выгружаю КОНТЕЙНЕР.', r3='Уборка ЗАВЕРШЕНА.', c5='Во-о-от. Теперь ЧИСТО.')
BEATS = [('L', 'c1', 'hook'), ('L', 'v1', 'off'), ('L', 'c2', 'proud'), ('P', .45, 'toe'), ('L', 'v2', 'hop'), ('L', 'c3', 'left'), ('P', .4, 'toe2'), ('L', 'v3', 'sofa'), ('L', 'r1', 'trash'), ('L', 'v4', 'who'), ('L', 'c4', 'tech'), ('L', 'v5', 'window'), ('L', 'r2', 'drop'), ('P', .7, 'puff'), ('L', 'r3', 'done'), ('L', 'c5', 'done'), ('P', .7, 'done')]
globals().update(timeline('valera-i-kot', 't3d06', BEATS, CAP)); T0, T1, V0, DUR = (globals()[k] for k in ('T0', 'T1', 'V0', 'DUR'))
HIT = T0['toe'] + .22; HIT2 = T0['toe2'] + .18; PUFF = T0['puff'] + .04
SFX = [(S + 'meter_whirr.mp3', .0, .5), (C + 'bus_horn.mp3', .0, .10), (S + 'meter_whirr.mp3', T0['proud'], .4), (C + 'pot_bang.mp3', HIT, .35), (S + 'crunch_bite.mp3', HIT, .4), (C + 'boing_cartoon.mp3', T0['hop'] + .1, .25), (S + 'meter_whirr.mp3', T0['left'], .4), (C + 'pot_bang.mp3', HIT2, .35), (S + 'crunch_bite.mp3', HIT2, .4), (C + 'whoosh_1.mp3', T0['sofa'] + .15, .5), (C + 'canvas_bag_drop.mp3', T0['sofa'] + .7, .6),
       (S + 'checkout_beep.mp3', T0['trash'], .4), (C + 'cloth_rustle.mp3', T0['window'], .5), (S + 'checkout_beep.mp3', T0['drop'], .4), (S + 'snow_whump.mp3', PUFF, 1.2), (C + 'champagne_cork.mp3', PUFF, .5), (S + 'checkout_beep.mp3', T0['done'], .3), (C + 'rimshot_joke.mp3', DUR - .75, .28)]
BEDS = [('series/valera-i-kot/music/song_devyatka.mp3', 32.0, 0.0, DUR, .27, False, RADIO)]                    # one level all the way, no ducking (owner, 27.12.2026)
VFX, VGAIN = {}, {'valera': 1.9, 'cat': 2.0, 'tamara': 1.9, 'robot': 3.0}
if __name__ == '__main__': show(globals(), T0['puff'])
