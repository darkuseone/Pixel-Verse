"""T3D-4 «Дверь» — timing for the picture (t3d04.py) and the sound (mix.py)."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / 'engine')]
from toy.kit import timeline, show, RADIO
S, C = 'series/valera-i-kot/sfx/', 'library/cc0/sfx/'
CAP = dict(c1='ОТКРОЙ! ОТКРОЙ! Откро-о-ой!', v1='Да ИДУ я, иду!', v2='Ну? ИДИ!', c2='Я-я-я… ДУМАЮ.', v3='ДУЕТ, блядь! ТУДА или СЮДА?!', c3='НЕ ДАВИ на меня!', v4='Всё! ЗАКРЫВАЮ!', c4='ОТКРОЙ!', v5='Да ты ОХУЕЛ?!', v6='НА! Нет больше ДВЕРИ! Ходи!', c5='Фу… ДУЕТ. ЗАКРОЙ.')
BEATS = [('L', 'c1', 'hook'), ('L', 'v1', 'run'), ('P', .5, 'open'), ('L', 'v2', 'open'), ('L', 'c2', 'think'), ('L', 'v3', 'cold'), ('L', 'c3', 'press'), ('L', 'v4', 'slam'), ('P', .65, 'silent'), ('L', 'c4', 'again'), ('L', 'v5', 'what'),
         ('P', 1.05, 'rip'), ('L', 'v6', 'nodoor'), ('L', 'c5', 'close'), ('P', 1.0, 'end')]
globals().update(timeline('valera-i-kot', 't3d04', BEATS, CAP)); T0, T1, V0, DUR = (globals()[k] for k in ('T0', 'T1', 'V0', 'DUR'))
KNOCK = [.0, .22, .44, .72, .94, 1.16, 1.5, 1.72, 1.94, 2.16, 2.38, 2.6]; OPEN = T0['open'] + .05; SLAM = T1['slam'] + .06
SFX = [*[(S + 'mop_knock_ceiling.mp3', t, .5) for t in KNOCK[::3]], (C + 'slipper_steps.mp3', T0['run'], .7), (S + 'steel_door_open.mp3', OPEN - .1, .5), (C + 'wind_whistle.mp3', OPEN + .1, .32), (C + 'teeth_chatter.mp3', T0['cold'], .5), (S + 'snow_whump.mp3', OPEN + .3, .4), (C + 'door_apartment_close.mp3', SLAM - .1, 1.1), (S + 'clock_tick.mp3', T0['silent'] + .1, .8), (S + 'mop_knock_ceiling.mp3', T0['again'], .5),
       (S + 'hammer_drill_wall.mp3', T0['rip'], .22), (S + 'plaster_crumble.mp3', T0['rip'] + .35, .8), (S + 'rug_rip.mp3', T0['rip'] + .5, .5), (C + 'canvas_bag_drop.mp3', T0['nodoor'] + .05, .8), (C + 'wind_whistle.mp3', T0['nodoor'], .32), (C + 'teeth_chatter.mp3', T0['end'], .6), (C + 'rimshot_joke.mp3', DUR - .8, .28)]
BEDS = [('series/valera-i-kot/music/song_dembel.mp3', 45.0, 0.0, DUR, .185, False, RADIO)]                    # one level all the way, no ducking (owner, 27.12.2026)
VFX, VGAIN = {}, {'valera': 1.9, 'cat': 2.0, 'tamara': 1.9, 'robot': 3.0}
if __name__ == '__main__': show(globals(), T0['nodoor'])
