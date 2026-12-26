"""T3D-7 «Переноска» — timing for the picture (t3d07.py) and the sound (mix.py)."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / 'engine')]
from toy.kit import timeline, show, RADIO
S, C = 'series/valera-i-kot/sfx/', 'library/cc0/sfx/'
CAP = dict(v1='Дембе-ель! Поехали на ДАЧУ!', c1='ЯНВАРЬ, Валера.', v2='Ну… ШАШЛЫЧОК там…', c2='А ПЕРЕНОСКА зачем?', v3='КАКАЯ, блядь, переноска?', c3='К ВЕТЕРИНАРУ?! НЕ ПОЕДУ! Не поеду-у-у!', v4='ЛЕЗЬ! Лезь, сука!', c4='В прошлый раз ОТРЕЗАЛИ! Больше НЕ ДАМ!', v5='Да там ПРОСТОРНО! Во, смотри!', c5='Алло, КЛИНИКА? Везу. ТОЛСТЫЙ, усатый.', v6='Э! А чё ОТРЕЗАТЬ-то будут?!', c6='ЛИШНЕЕ.')
BEATS = [('L', 'v1', 'sweet'), ('L', 'c1', 'jan'), ('L', 'v2', 'shash'), ('L', 'c2', 'why'), ('L', 'v3', 'what'), ('L', 'c3', [('panic', 1.1), ('hang', None)]), ('L', 'v4', 'stuff'), ('L', 'c4', 'never'), ('L', 'v5', 'look'), ('P', .8, 'kick'), ('L', 'c5', 'call'), ('L', 'v6', 'cut'), ('L', 'c6', 'extra'), ('P', .8, 'extra')]
globals().update(timeline('valera-i-kot', 't3d07', BEATS, CAP)); T0, T1, V0, DUR = (globals()[k] for k in ('T0', 'T1', 'V0', 'DUR'))
KICK = T0['kick'] + .28; CLANG = T0['kick'] + .62; SNIP = [T0['extra'] + 1.0, T0['extra'] + 1.45, T0['extra'] + 1.8]
SFX = [(S + 'clock_tick.mp3', T0['jan'], .5), (C + 'whoosh_3.mp3', T0['panic'] - .05, .22), (C + 'cloth_rustle.mp3', T0['hang'], .8), (S + 'chain_rattle.mp3', T0['stuff'], .3), (C + 'suitcase.mp3', T0['stuff'] + .2, .5), (C + 'suitcase.mp3', T0['look'], .4), (C + 'whoosh_1.mp3', KICK - .1, .5), (C + 'canvas_bag_drop.mp3', KICK, .9), (S + 'padlock_click.mp3', CLANG, 1.2), (C + 'pot_bang.mp3', CLANG, .25), (C + 'phone_key_click.mp3', T0['call'], .6), (S + 'chain_rattle.mp3', T0['cut'], .35),
       *[(C + 'keys_lock.mp3', t, .35) for t in SNIP[:2]], (C + 'rimshot_joke.mp3', DUR - .8, .28)]
BEDS = [('series/valera-i-kot/music/song_dembel.mp3', 32.0, 0.0, DUR, .185, False, RADIO)]                    # one level all the way, no ducking (owner, 27.12.2026)
VFX, VGAIN = {}, {'valera': 1.9, 'cat': 2.0, 'tamara': 1.9, 'robot': 3.0}
if __name__ == '__main__': show(globals(), T0['kick'])
