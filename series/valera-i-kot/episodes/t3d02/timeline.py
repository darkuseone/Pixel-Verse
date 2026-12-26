"""T3D-2 «Рота, подъём!» — timing for the picture (t3d02.py) and the sound (mix.py)."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / 'engine')]
from toy.kit import timeline, show
S, C = 'series/valera-i-kot/sfx/', 'library/cc0/sfx/'
CAP = dict(c1='РОТА! ПОДЪЁМ!', v1='А?! Чё?! ГДЕ?!', c2='Миска ПУСТАЯ.', v2='ПЯТЬ УТРА, сука… Я в ЧЕТЫРЕ лёг!', c3='ТВОИ проблемы.', v3='Она ПОЛНАЯ!', c4='ДНО… видно.', v4='ГДЕ, блядь?!', c5='Вот. ДНО. Прям как ТЫ, Валер.', v5='НА. Свежая.',
           c7='Не. Я СЫТЫЙ.', v7='А НАХЕРА ты меня будил?!', c8='Место НАГРЕЛ — свободен. Рота… ОТБОЙ.')
BEATS = [('L', 'c1', 'hook'), ('L', 'v1', 'wake'), ('L', 'c2', 'empty'), ('L', 'v2', [('clock', .75), ('four', None)]), ('L', 'c3', 'problems'), ('L', 'v3', 'full'), ('L', 'c4', 'bottom'), ('L', 'v4', 'where'), ('L', 'c5', [('point', .95), ('like', None)]),
         ('P', .7, 'stare'), ('L', 'v5', 'shake'), ('P', .5, 'sniff'), ('L', 'c7', [('yawn', 1.15), ('nope', None)]), ('L', 'v7', 'rage'), ('L', 'c8', [('warm', 1.55), ('off', None)]), ('P', .75, 'off')]
globals().update(timeline('valera-i-kot', 't3d02', BEATS, CAP)); T0, T1 = globals()['T0'], globals()['T1']; DUR = globals()['DUR']
TWIST = T0['yawn']; OFF = DUR - .85; HITS = [0.0, .27, .54, .95]; SHAKE = (T0['shake'] + .75, T0['shake'] + 1.45)
SFX = [*[(C + 'pot_bang.mp3', t, g) for t, g in zip(HITS, (.30, .24, .24, .16))], (C + 'whoosh_1.mp3', T0['wake'] - .05, .3), (S + 'clock_tick.mp3', T0['clock'], .8), (C + 'whoosh_3.mp3', T0['four'] - .05, .25), (C + 'cloth_rustle.mp3', T0['four'], .5),
       (C + 'whoosh_1.mp3', T0['full'] - .08, .45), (C + 'gong_strong.mp3', T0['bottom'] + .1, .3), (C + 'whoosh_3.mp3', T0['where'] - .05, .3), (S + 'crunch_bite.mp3', T0['point'] + .1, .2), (S + 'clock_tick.mp3', T0['stare'], .9), (C + 'floor_squeak.mp3', T0['stare'] + .1, .25),
       (S + 'sand_scatter.mp3', SHAKE[0] - .05, .8), (S + 'cans_rattle.mp3', SHAKE[0], .22), (C + 'whoosh_1.mp3', T0['rage'] - .05, .5), (S + 'sand_scatter.mp3', T0['rage'] + .5, .5), (C + 'whoosh_3.mp3', T0['warm'] - .06, .3), (C + 'cloth_rustle.mp3', T0['warm'] + .1, .6), (S + 'switch_click.mp3', OFF - .02, 1.2), (C + 'rimshot_joke.mp3', OFF + .12, .3)]
RADIO = 'highpass=f=240,lowpass=f=3400,equalizer=f=1500:t=q:w=0.8:g=-4'                                         # the song plays from an old radio behind the wall
SONG = 'series/valera-i-kot/music/song_sklad_chorus.mp3'
BEDS = [(SONG, 30.5, 0.0, OFF, .62, True, RADIO)]
VFX, VGAIN = {}, {'valera': 1.9, 'cat': 2.0}
if __name__ == '__main__': show(globals(), TWIST)
