"""S01E06 «$79 FOR SANTA?!» (season finale, ≈43 s, twist at 50 %: the hunter asks for help — Fenwick, who chased the «unlicensed
Santa», begs Ron to be the mall Santa: the official one just quit for DoorDosh). Clue: «BACK IN 5 MIN» on the empty throne from
the first wide shot. Callbacks: #ELFDAD (Kay films Dad, E01), «Noted.» (season loop), budget counter. Hook to S2: TAX SEASON.
  python3 ep06.py test 1 5 | frames 1 5 | all      then  python3 mix.py <noaudio.mp4> final.mp4"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import math
import numpy as np
import overlays as O
from stage import OUT_W, OUT_H
from scene import sm, lerp
from cam25 import glide, kick
from episode import Episode
from props import ddcast as C, ddkit as K, decals as D
from timeline import DUR, FPS, VOICE, SLUG, CUTS, NAMES, TWIST, T, E

EPI = Episode('ep06', VOICE, DUR, FPS, colors=K.COL, slug=SLUG, endcard=dict(style='dd', lang='us', promise='SEASON 2: TAX SEASON'))
FACE = CM.Faces(EPI, dict(
    ron=[(0.0, 'shout'), (T['r2'], 'system'), (T['f2'] + 0.8, 'smug'), (T['r3'], 'triumph'), (T['f3'], 'stunned'),
         (T['f3'] + 2.0, 'beaming'), (T['k1'], 'sheepish'), (T['r4'], 'cheer'), (T['k2'] + 0.5, 'hurt'), (T['k2'] + 2.4, 'dead'),
         (T['r5'], 'sad')],
    fenwick=[(0.0, 'beaming'), (T['f2'], 'furious'), (T['f3'], 'desperate')],
    kay=[(0.0, 'bored'), (T['k2'], 'deadpan')],
    tinsel=[(0.0, 'noir')]))
RON = (260.0, 662.0)                      # Ron's «free Santa» spot by the tree
SIGN = (360.0, 548.0)
FEN = (1085.0, 658.0)                     # Fenwick at the photo kiosk
RAIL = (420.0, 420.0)                     # the elf on the Santa-village picket fence
THRONE = (545.0, 470.0)
KAY = (720.0, 660.0)
SANTA_ON = lambda t: t >= T['r2'] + 1.0


def plate_at(big, v, img, wx, wy):
    """a decal plate (D.plate) at a world point (top centre), scaled to the shot"""
    from PIL import Image
    k_ = v.Z * 3 / D.WS
    im = np.array(Image.fromarray(img).resize((max(1, int(img.shape[1] * k_)), max(1, int(img.shape[0] * k_))), Image.LANCZOS))
    x, y = v.opt(wx, wy)
    O.overlay(big, im, int(x - im.shape[1] / 2), int(y), 1.0)


FREE = D.plate(96, 40, ['FREE SANTA', 'BRING YOUR OWN PHONE'], bg=(250, 244, 232), fg=(200, 34, 48), border=(30, 110, 64),
               colors=[(200, 34, 48), (30, 110, 64)])


def free_sign(big, v):
    x, y = v.opt(*SIGN)
    s = 3 * v.Z
    big[int(y):int(y + 54 * s), int(x - s):int(x + s)] = (120, 90, 50)
    plate_at(big, v, FREE, SIGN[0], SIGN[1] - 36)


def cu(who, fn, t, head, s, base=(0.8, 0.0), cx=600.0, cy=330.0, Z=1.4, kick_=(0, 0), flip=False, **kw):
    k, dy = FACE(who, t, base, **kw)
    big, a, v = CM.cu('mall', None, fn, t, cx, cy, Z, (head[0], head[1] + dy * 10), s, k, kick=kick_, flip=flip)
    return big


def tinsel_fence(t, u, Z=3.0):
    cx, cy = RAIL[0] + 10, RAIL[1] - 60 + 4 * u
    zz = Z * (1 + 0.012 * u)
    v = K.V('mall', cx, cy, zz)
    k, dy = FACE('tinsel', t, (0.95, 0.0), pad=True)
    a = K.A(C.tinsel, RAIL[0], RAIL[1], K.tinsel_s(v, 'mall') * 2.0, t=t, **k)
    a.near = 0.8
    return K.shot('mall', None, cx, cy, zz, acts=[a], t=t, dof_k=18, bokeh_=True)


def ron_act(v, t, x=RON[0], y=RON[1], flip=False, **kw):
    k, dy = FACE('ron', t, (0.8, 0.0), **kw)
    return K.A(C.ron, x, y + dy, K.S_of(v, 'mall'), t=t, flip=flip, santa=SANTA_ON(t), **k)


# ================================================================== shots
def r_hook(t, u):
    return cu('ron', C.ron, t, (520, 960), 15.5 * (1 + 0.015 * u), (0.9, 0.2), cx=1000, cy=330, hand_n=(26.0, 58.0), sweat=2.0,
              kick_=kick(t, [(0.1, 1.2), (1.9, 0.8)]))


def r_extra(t, u):
    Z = lerp(1.3, 1.36, glide(u / 2.8))
    cx, cy = 1100.0, 430.0
    v = K.V('mall', cx, cy, Z)
    k, dy = FACE('fenwick', t, (-0.8, 0.0), prop_n=C.terminal, hand_n=(9.0, 40.0))
    fen = K.A(C.fenwick, FEN[0], FEN[1] + dy * 2, K.S_of(v, 'mall'), t=t, flip=True, **k)
    big = K.shot('mall', None, cx, cy, Z, acts=[fen], t=t, dof_k=8, bokeh_=True)
    O.draw_sticker(big, ST_PRINTS, t, T['f1'] + 1.5, CUTS[2], 540, 1290)
    return big


def r_system(t, u):
    Z = 1.25
    cx, cy = 300.0, 450.0
    v = K.V('mall', cx, cy, Z)
    ron = ron_act(v, t, hand_n=(16.0, 46.0))
    big = K.shot('mall', None, cx, cy, Z, acts=[ron], pre=lambda b, _: free_sign(b, v), t=t, dof_k=8, bokeh_=True,
                 kick=kick(t, [(T['r2'] + 1.0, 1.2)]))
    tw = T['r2'] + 1.0
    if tw <= t < tw + 0.12: O.flash(big, 0.6 * (1 - (t - tw) / 0.12))
    return big


def r_competitor(t, u):
    big = tinsel_fence(t, u)
    O.draw_sticker(big, ST_TWO, t, T['t1'] + 1.6, CUTS[4], 540, 1290)
    return big


def r_unlicensed(t, u):
    return cu('fenwick', C.fenwick, t, (560, 960), 19.0, (-0.9, 0.2), cx=900, flip=True, hand_n=(-12.0, 30.0),
              kick_=kick(t, [(T['f2'] + 0.2, 1.4)]))


def r_joy(t, u):
    k, dy = FACE('ron', t, (0.9, 0.2), hand_n=(24.0, 60.0))
    big, a, v = CM.cu('mall', None, C.ron, t, 420, 330, 1.4, (520, 930 + dy * 10), 16.0 * (1 + 0.02 * u), dict(k, santa=True))
    return big


def r_quit(t, u):
    rows = [(0.0, 'Hi, SANTA GARY!', (30, 30, 40), 16), (CUTS[6] + 0.3, '#DRIVER', (230, 60, 40), 30),
            (CUTS[6] + 0.4, '#APPROVED', (230, 60, 40), 30), (CUTS[6] + 0.9, 'First order: 2 min away', (30, 30, 40), 13),
            (CUTS[6] + 1.3, 'Pay: $14/hr + tips', (30, 140, 70), 14)]
    img = K.app_screen(t, 'DOORDOSH', rows, bar=(230, 60, 40))
    return K.insert('mall', img, t, u, y=300, k=0.9, cx=560, cy=360, Z=1.4, zoom=0.03)


def r_twist(t, u):
    Z = 1.35
    cx, cy = 345.0, 470.0 + 6 * u
    v = K.V('mall', cx, cy, Z)
    ron = ron_act(v, t, x=270.0, hand_n=(16.0, 46.0))
    k, dy = FACE('fenwick', t, (-0.9, -0.4), kneel=1.0, hand_n=(-6.0, 30.0), hand_f=(10.0, 32.0))
    fen = K.A(C.fenwick, 400.0, RON[1] + dy * 2, K.S_of(v, 'mall'), t=t, flip=True, **k)
    big = K.shot('mall', None, cx, cy, Z, acts=[ron, fen], pre=lambda b, _: free_sign(b, v), t=t, dof_k=8, bokeh_=True,
                 kick=kick(t, [(T['f3'] + 0.85, 1.4)]))
    O.draw_sticker(big, ST_HIRED, t, T['f3'] + 0.9, CUTS[8], 540, 330)
    return big


def r_kay(t, u):
    Z = 1.1
    cx, cy = 620.0, 440.0
    v = K.V('mall', cx, cy, Z)
    ron = ron_act(v, t, x=THRONE[0], y=THRONE[1], hand_n=(18.0, 50.0))
    k, dy = FACE('kay', t, (-0.9, 0.0), ring=True)
    kay = K.A(C.kay, KAY[0], KAY[1] + dy, K.S_of(v, 'mall'), t=t, flip=True, **k)
    big = K.shot('mall', None, cx, cy, Z, acts=[ron, kay], t=t, dof_k=8, bokeh_=True)
    O.draw_sticker(big, ST_LIVE, t, CUTS[8] + 0.2, CUTS[9], 540, 330)
    return big


def r_hoho(t, u):
    k, dy = FACE('ron', t, (0.9, 0.3), hand_n=(26.0, 60.0))
    big, a, v = CM.cu('mall', None, C.ron, t, 545, 330, 1.4, (540, 940 + dy * 10), 16.5 * (1 + 0.02 * u), dict(k, santa=True))
    return big


def r_stop(t, u):
    big = cu('kay', C.kay, t, (560, 900), 17.0 * (1 + 0.02 * u), (-0.9, 0.0), cx=760, cy=360, flip=True, ring=True)
    O.draw_sticker(big, ST_PRICE, t, T['k2'] + 2.4, CUTS[11], 540, 1290)
    return big


def r_send(t, u):
    big = tinsel_fence(t, u, Z=3.5)
    O.draw_sticker(big, ST_SEND, t, T['t2'] + 0.6, CUTS[12], 540, 1290)
    return big


def r_paid(t, u):
    k, dy = FACE('ron', t, (0.9, 0.3), hand_n=(22.0, 46.0), prop_n=C.card, tears=0.5)
    big, a, v = CM.cu('mall', None, C.ron, t, 1000, 330, 1.4, (520, 940 + dy * 10), 16.5 * (1 + 0.02 * u), dict(k, santa=True),
                      kick=kick(t, [(T['r5'] + 1.2, 0.8)]))
    O.draw_sticker(big, ST_BUDGET, t, T['r5'] + 1.3, CUTS[13], 540, 330)
    return big


def r_noted(t, u):
    big = tinsel_fence(t, u, Z=3.2)
    O.draw_sticker(big, ST_NAUGHTY, t, T['t3'] + 1.0, DUR - 1.0, 540, 1290)
    return big


ST_PRINTS = K.st('PRINTS: +$24.99', fg=(255, 214, 80), size=60)
ST_TWO = K.st('SANTA #2', fg=(150, 214, 255), size=66)
ST_HIRED = K.st('HIRED?!', fg=(255, 110, 130), size=76)
ST_LIVE = K.st('#ELFDAD LIVE', fg=(255, 110, 130), size=60)
ST_PRICE = K.st('$79.99', fg=(255, 214, 80), size=74)
ST_SEND = K.st('SANTA PAYS TOO', fg=(150, 214, 255), size=60)
ST_BUDGET = K.st('XMAS BUDGET: -$887', fg=(255, 110, 130), size=54)
ST_NAUGHTY = K.st('NAUGHTY LIST', fg=(255, 110, 130), size=64)
R = [r_hook, r_extra, r_system, r_competitor, r_unlicensed, r_joy, r_quit, r_twist, r_kay, r_hoho, r_stop, r_send, r_paid, r_noted]
assert len(R) == len(CUTS) - 1 == len(NAMES)

SHOW = K.Show(EPI, ['$79 FOR', 'SANTA?!'], hook_t=(0.10, 2.6), hook_y=250, hook_size=88, flashes=[T['f3'] + 0.85], mosaics=[TWIST],
              cap_y={i: 1480 for i in range(len(R))})


def render(t):
    i = max(0, min(len(R) - 1, int(np.searchsorted(CUTS, t, side='right')) - 1))
    big = R[i](t, t - CUTS[i])
    return SHOW.apply(big, t, i)


if __name__ == '__main__':
    EPI.main(render, __file__)
