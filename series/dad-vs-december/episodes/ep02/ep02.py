"""S01E02 «NO BONUS?!» (≈38 s, twist at 58 %: the reward is the same problem — the grand prize is a paid day off on a day the store is
already closed). Main question: can Ron turn the white elephant into a bonus? Souvenir number: «$25 limit, $11/hr intern, Dec 25».
  python3 ep02.py test 1 5 | frames 1 5 | all      then  python3 mix.py <noaudio.mp4> final.mp4"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import math
import numpy as np
import overlays as O
from stage import OUT_W, OUT_H
from scene import sm, lerp
from cam25 import glide, kick
from episode import Episode
from props import ddcast as C, ddkit as K
from timeline import DUR, FPS, VOICE, SLUG, CUTS, NAMES, TWIST, T, E

EPI = Episode('ep02', VOICE, DUR, FPS, colors=K.COL, slug=SLUG, endcard=dict(style='dd', lang='us', promise='TOMORROW: $847 FOR LIGHTS'))
FACE = CM.Faces(EPI, dict(
    ron=[(0.0, 'hurt'), (T['r1'] + 1.6, 'system'), (T['t1'], 'smug'), (T['r2'], 'furious'), (T['t2'], 'scheme'), (T['r3'], 'triumph'),
         (T['f3'] + 0.8, 'stunned'), (T['r4'], 'hurt'), (T['f4'], 'dead'), (T['r5'], 'sad')],
    tinsel=[(0.0, 'noir')],
    fenwick=[(0.0, 'beaming'), (T['f2'], 'triumph'), (T['f3'], 'beaming'), (T['f4'], 'grin')]))
TABLE = (1002.0, 420.0)                   # the elf sits on the gift table edge
BOX = (1128.0, 400.0)                     # the gold box on the table
FEN = (880.0, 706.0)
RON = (430.0, 712.0)
BONUS = lambda sp, h: C.paper(sp, h, ('BONUS', '$0.00'), w=8.0, hgt=7.0)
CERT = lambda sp, h: C.paper(sp, h, ('1 PAID', 'DAY OFF'), col=(250, 236, 180), w=9.0, hgt=7.0)


def gold(sp, h, open_=0.0):
    C.gold_box(sp, (h[0] - 2.0, h[1] - 3.0), open_)


def cu(who, fn, t, head, s, base=(0.8, 0.0), cx=640.0, cy=330.0, Z=1.5, kick_=(0, 0), flip=False, **kw):
    k, dy = FACE(who, t, base, **kw)
    big, a, v = CM.cu('office', None, fn, t, cx, cy, Z, (head[0], head[1] + dy * 10), s, k, kick=kick_, flip=flip)
    return big


def tinsel_table(t, u, Z=2.7):
    cx, cy = TABLE[0] + 20, TABLE[1] - (75 if Z > 3 else 30) + 4 * u
    zz = Z * (1 + 0.012 * u)
    v = K.V('office', cx, cy, zz)
    k, dy = FACE('tinsel', t, (0.95, 0.0), pad=True)
    a = K.A(C.tinsel, TABLE[0], TABLE[1], K.tinsel_s(v, 'office') * 1.6, t=t, **k)
    a.near = 0.7
    return K.shot('office', None, cx, cy, zz, acts=[a], t=t, dof_k=16, bokeh_=True)


def fen_act(v, t, s=None, **kw):
    k, dy = FACE('fenwick', t, (-0.8, 0.0), prop_n=C.mic, hand_n=(9.0, 40.0), **kw)
    return K.A(C.fenwick, FEN[0], FEN[1] + dy * 2, s or K.S_of(v, 'office'), t=t, flip=True, **k)


# ================================================================== shots
def r_hook(t, u):
    big = cu('ron', C.ron, t, (520, 930), 15.5 * (1 + 0.012 * u), (0.9, 0.2), cx=420, prop_n=BONUS, hand_n=(18.0, 46.0),
             kick_=kick(t, [(0.1, 1.0)]))
    return big


def r_limit(t, u):
    big = tinsel_table(t, u)
    O.draw_sticker(big, ST_LIMIT, t, T['t1'] + 0.2, T['t1'] + 1.7, 540, 330)
    O.draw_sticker(big, ST_FRUIT, t, T['t1'] + 1.8, CUTS[2], 540, 330)
    return big


def r_gold(t, u):
    Z = 1.35
    cx = lerp(900.0, 940.0, glide(u / 3.9))
    v = K.V('office', cx, 420.0, Z)
    el = K.A(C.tinsel, TABLE[0], TABLE[1], K.tinsel_s(v, 'office'), t=t, expr='noir', look=(-0.6, 0.0))
    big = K.shot('office', None, cx, 420.0, Z, acts=[el, fen_act(v, t)], t=t, dof_k=10, bokeh_=True, par=(-4 + 3 * u, 0))
    O.draw_sticker(big, ST_MAX, t, T['f1'] + 1.6, CUTS[3], 540, 1290)
    return big


def r_steal(t, u):
    return cu('ron', C.ron, t, (470, 930), 17.0, (0.95, 0.0), cx=600, hand_n=(30.0, 62.0), kick_=kick(t, [(T['r2'] + 0.1, 1.2)]))


def r_intern(t, u):
    Z = 1.15
    cx = lerp(820.0, 620.0, glide(u / 2.3))
    v = K.V('office', cx, 420.0, Z)
    x = lerp(980.0, 640.0, min(1.0, u / 2.1))
    k, dy = FACE('ron', t, (-0.9, 0.0), hand_n=(18.0, 46.0), hand_f=(-14.0, 46.0), prop_n=gold, walk=t * 9)
    a = K.A(C.ron, x, RON[1] + dy, K.S_of(v, 'office'), t=t, flip=True, **k)
    el = K.A(C.tinsel, TABLE[0], TABLE[1], K.tinsel_s(v, 'office'), t=t, expr='noir', look=(-0.8, 0.0))
    big = K.shot('office', None, cx, 420.0, Z, acts=[el, a], t=t, dof_k=10, bokeh_=True)
    O.draw_sticker(big, ST_INTERN, t, T['t2'] + 0.6, CUTS[5], 540, 1290)
    return big


def r_frozen(t, u):
    big = cu('fenwick', C.fenwick, t, (560, 960), 19.0 * (1 + 0.02 * u), (-0.9, 0.2), cx=900, flip=True, prop_n=C.mic,
             hand_n=(9.0, 44.0))
    O.draw_sticker(big, ST_FROZEN, t, T['f2'] + 1.0, CUTS[6], 540, 1290)
    return big


def r_bonus(t, u):
    Z = 1.45
    v = K.V('office', 520.0, 440.0, Z)
    lift = sm(u / 0.5)
    k, dy = FACE('ron', t, (0.6, 0.6), hand_n=(16.0, lerp(46.0, 90.0, lift)), hand_f=(-12.0, lerp(46.0, 90.0, lift)), prop_n=gold)
    a = K.A(C.ron, RON[0] + 60, RON[1] + dy - 6 * abs(math.sin(t * 8)) * lift, K.S_of(v, 'office'), t=t, **k)
    def f(big, _):
        import atmos as AT
        AT.sparks(big, 540, 520, t, CUTS[6] + 0.3, n=18, col=(255, 220, 110))
    return K.shot('office', None, 520.0, 440.0, Z, acts=[a], fx_=f, t=t, dof_k=10, bokeh_=True, par=(3 * u, 0))


def r_twist(t, u):
    if u < 0.9:                                                       # the lid pops: gold light out of the box
        big = cu('ron', C.ron, t, (460, 960), 15.0, (0.7, -0.6), cx=520, prop_n=lambda sp, h: gold(sp, h, min(1.0, u / 0.5)),
                 hand_n=(22.0, 40.0), hand_f=(-10.0, 40.0))
        CM.glow(big, 760, 1300, 380, (255, 220, 120), 0.6 * min(1.0, u / 0.5))
        return big
    rows = [(0.0, 'THIS CERTIFIES THAT', 'RON P.'), (0.0, 'IS AWARDED', ''), (TWIST + 1.3, 'ONE (1) EXTRA', 'PAID'),
            (TWIST + 1.6, 'DAY OFF:', 'DEC 25'), (TWIST + 2.4, 'VALUE TO COMPANY:', '$0.00')]
    img = K.paper_screen(t, 'MATTRESS KINGDOM AWARD', rows, head=(30, 110, 64), stamp='DEC 25', t_stamp=TWIST + 2.0)
    return K.insert('office', img, t, u - 0.9, y=360, k=0.9, cx=1000, cy=360, Z=1.4, zoom=0.03)


def r_closed(t, u):
    big = cu('ron', C.ron, t, (500, 960), 18.0 * (1 + 0.03 * u), (0.9, 0.0), cx=380, prop_n=CERT, hand_n=(18.0, 46.0), tears=0.6)
    O.draw_sticker(big, ST_CLOSED, t, T['r4'] + 0.5, CUTS[9], 540, 1290)
    return big


def r_nothing(t, u):
    big = cu('fenwick', C.fenwick, t, (560, 960), 19.0, (-0.9, 0.0), cx=900, flip=True, prop_n=C.mic, hand_n=(9.0, 44.0),
             kick_=kick(t, [(T['f4'] + 1.2, 0.8)]))
    O.draw_sticker(big, ST_ZERO, t, T['f4'] + 1.3, CUTS[10], 540, 1290)
    return big


def r_send(t, u):
    big = tinsel_table(t, u, Z=3.2)
    O.draw_sticker(big, ST_SEND, t, T['t3'] + 0.4, CUTS[11], 540, 330)
    return big


def r_friday(t, u):
    Z = 1.5
    v = K.V('office', 470.0, 470.0, Z * (1 + 0.02 * u))
    k, dy = FACE('ron', t, (0.8, -0.5), prop_n=CERT, hand_n=(16.0, 40.0))
    a = K.A(C.ron, 470.0, 600.0 + dy, K.S_of(v, 'office') * 0.95, t=t, crouch=1.0, **k)
    big = K.shot('office', None, 470.0, 470.0, Z * (1 + 0.02 * u), acts=[a], t=t, dof_k=10, bokeh_=True)
    O.draw_sticker(big, ST_FRIDAY, t, T['r5'] + 1.2, DUR, 540, 1290)
    return big


ST_LIMIT = K.st('$25 LIMIT', fg=(150, 214, 255), size=60)
ST_FRUIT = K.st('REGIFTED FRUITCAKE', fg=(255, 214, 80), size=50)
ST_MAX = K.st('3 STEALS MAX', fg=(255, 214, 80), size=60)
ST_INTERN = K.st('INTERN: $11/HR', fg=(255, 120, 150), size=58)
ST_FROZEN = K.st('BOX FROZEN', fg=(150, 214, 255), size=62)
ST_CLOSED = K.st('STORE: CLOSED DEC 25', fg=(255, 110, 130), size=50)
ST_ZERO = K.st('COST: $0', fg=(120, 230, 140), size=64)
ST_SEND = K.st('PIZZA PARTY > BONUS?', fg=(255, 214, 80), size=50)
ST_FRIDAY = K.st('STOLEN: 1 FREE FRIDAY', fg=(150, 214, 255), size=48)
R = [r_hook, r_limit, r_gold, r_steal, r_intern, r_frozen, r_bonus, r_twist, r_closed, r_nothing, r_send, r_friday]
assert len(R) == len(CUTS) - 1 == len(NAMES)

SHOW = K.Show(EPI, ['NO BONUS?!'], hook_t=(0.10, 2.6), hook_y=250, hook_size=96, flashes=[TWIST + 0.9], mosaics=[TWIST],
              cap_y={i: 1480 for i in range(len(R))})


def render(t):
    i = max(0, min(len(R) - 1, int(np.searchsorted(CUTS, t, side='right')) - 1))
    big = R[i](t, t - CUTS[i])
    return SHOW.apply(big, t, i)


if __name__ == '__main__':
    EPI.main(render, __file__)
