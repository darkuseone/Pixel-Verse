"""S01E05 «$400 FOR A TOY?!» (≈42 s, twist at 52 %: success is worse than failure — Ron scores the last Gloomie and it's already
over; now every kid wants a $45 rock). Clue: PEBBL boxes in Chad's trunk next to the Gloomies. Main question: is a Gloomie worth
$400? Souvenir number: «$19.99 -> $400, 4 x $100».
  python3 ep05.py test 1 5 | frames 1 5 | all      then  python3 mix.py <noaudio.mp4> final.mp4"""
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

EPI = Episode('ep05', VOICE, DUR, FPS, colors=K.COL, slug=SLUG, endcard=dict(style='dd', lang='us', promise='TOMORROW: $79 FOR SANTA'))
FACE = CM.Faces(EPI, dict(
    ron=[(0.0, 'whisper'), (T['c1'] + 1.5, 'stunned'), (T['r2'], 'system'), (T['r3'], 'triumph'), (T['k1'] + 1.0, 'stunned'),
         (T['r4'], 'furious'), (T['k2'] + 1.0, 'dead'), (T['r5'], 'scheme')],
    kay=[(0.0, 'bored'), (T['k2'], 'deadpan')],
    tinsel=[(0.0, 'noir')],
    chad=[(0.0, 'bro')]))
CAR = (800.0, 640.0)                       # rear bumper centre of Chad's SUV (lot world px)
CHAD = (690.0, 650.0)
RON = (605.0, 662.0)
KAY = (880.0, 590.0)                       # on the couch
RON_L = (520.0, 706.0)
SHELF = (676.0, 203.0)
GLOOMIE = lambda sp, h: C.gloomie(sp, h, 1.2)


def suv(big, v):
    """the rear of Chad's lifted SUV, hatch up, trunk full of Gloomie boxes and two PEBBL boxes (the clue)"""
    from PIL import Image, ImageDraw
    s = 3 * v.Z
    x, y = v.opt(*CAR)
    W, H = 150 * s, 100 * s
    im = Image.fromarray(big); d = ImageDraw.Draw(im)
    d.rectangle([x - W / 2, y - H, x + W / 2, y - H * 0.1], fill=(34, 34, 40), outline=(10, 10, 14), width=int(2 * s))       # body
    d.rectangle([x - W * 0.42, y - H * 0.92, x + W * 0.42, y - H * 0.35], fill=(60, 44, 30))                                 # cargo
    d.polygon([(x - W * 0.46, y - H), (x + W * 0.46, y - H), (x + W * 0.40, y - H * 1.55), (x - W * 0.40, y - H * 1.55)],
              fill=(40, 40, 48), outline=(10, 10, 14))                                                                     # hatch up
    d.rectangle([x - W * 0.36, y - H * 1.50, x + W * 0.36, y - H * 1.20], fill=(90, 120, 150))                             # hatch glass
    for i in range(6):                                                                                                     # Gloomies
        bx = x - W * 0.40 + (i % 3) * W * 0.27; by = y - H * 0.92 + (i // 3) * H * 0.29
        d.rectangle([bx, by, bx + W * 0.25, by + H * 0.27], fill=(250, 236, 120), outline=(120, 90, 30), width=max(2, int(s * 0.6)))
        d.ellipse([bx + W * 0.06, by + H * 0.05, bx + W * 0.19, by + H * 0.22], fill=(150, 80, 200))
    for i in range(2):                                                                                                     # PEBBL
        bx = x + W * 0.05 + i * W * 0.2; by = y - H * 0.34
        d.rectangle([bx, by - H * 0.16, bx + W * 0.18, by], fill=(220, 220, 214), outline=(90, 90, 90), width=max(2, int(s * 0.6)))
        d.ellipse([bx + W * 0.05, by - H * 0.12, bx + W * 0.13, by - H * 0.04], fill=(140, 136, 140))
    d.rectangle([x - W / 2, y - H * 0.34, x + W / 2, y - H * 0.1], fill=(30, 30, 36))                                      # bumper
    for sx in (-1, 1):
        d.rectangle([x + sx * W * 0.47 - 6 * s, y - H * 0.9, x + sx * W * 0.47 + 6 * s, y - H * 0.6], fill=(230, 40, 40))  # tail lights
    d.rectangle([x - 30 * s, y - H * 0.30, x + 30 * s, y - H * 0.16], fill=(240, 236, 220))
    big[:] = np.array(im)
    from props import decals as D
    pl = D.plate(56, 12, ['HUSTLE 1'], bg=(240, 236, 220), fg=(30, 40, 120), border=(30, 40, 120))
    k_ = v.Z * 3 / D.WS
    pl = np.array(Image.fromarray(pl).resize((max(1, int(pl.shape[1] * k_)), max(1, int(pl.shape[0] * k_))), Image.LANCZOS))
    O.overlay(big, pl, int(x - pl.shape[1] / 2), int(y - H * 0.30), 1.0)
    CM.glow(big, x, y - H * 0.6, 240 * v.Z, (255, 240, 200), 0.18)


def cu(who, fn, t, head, s, base=(0.8, 0.0), name='lot', cx=500.0, cy=330.0, Z=1.4, kick_=(0, 0), flip=False, pre=None, **kw):
    k, dy = FACE(who, t, base, **kw)
    big, a, v = CM.cu(name, None, fn, t, cx, cy, Z, (head[0], head[1] + dy * 10), s, k, kick=kick_, flip=flip)
    return big


def tinsel_trunk(t, u, Z=2.6):
    """the elf sits on top of the Gloomie boxes in the open trunk"""
    ex, ey = CAR[0] - 30, CAR[1] - 92
    cx, cy = ex + 10, ey - 50 + 4 * u
    zz = Z * (1 + 0.012 * u)
    v = K.V('lot', cx, cy, zz)
    k, dy = FACE('tinsel', t, (0.95, 0.0), pad=True, snow_cap=True)
    a = K.A(C.tinsel, ex, ey, K.tinsel_s(v, 'lot') * 1.6, t=t, **k)
    a.near = 0.8
    return K.shot('lot', None, cx, cy, zz, acts=[a], pre=lambda b, _: suv(b, v), t=t, dof_k=16, bokeh_=True)


# ================================================================== shots
def r_hook(t, u):
    big = cu('ron', C.ron, t, (520, 960), 15.5 * (1 + 0.015 * u), (0.9, 0.2), cx=600, cy=330, prop_n=C.card, hand_n=(19.0, 46.0),
             sweat=2.0, kick_=kick(t, [(0.1, 1.2), (2.4, 0.9)]))
    return big


def r_gloomie(t, u):
    big = tinsel_trunk(t, u)
    O.draw_sticker(big, ST_PRICE, t, T['t1'] + 0.5, CUTS[2], 540, 1290)
    return big


def r_trunk(t, u):
    Z = lerp(1.15, 1.25, glide(u / 4.3))
    cx, cy = 720.0, 470.0
    v = K.V('lot', cx, cy, Z)
    k, dy = FACE('chad', t, (-0.8, 0.0), prop_n=GLOOMIE, hand_n=(16.0, 40.0))
    chad = K.A(C.chad, CHAD[0], CHAD[1] + dy, K.S_of(v, 'lot'), t=t, flip=True, **k)
    k2, dy2 = FACE('ron', t, (0.8, 0.0), prop_n=C.card, hand_n=(16.0, 44.0))
    ron = K.A(C.ron, RON[0], RON[1] + dy2, K.S_of(v, 'lot'), t=t, **k2)
    big = K.shot('lot', None, cx, cy, Z, acts=[ron, chad], pre=lambda b, _: suv(b, v), t=t, dof_k=8, bokeh_=True,
                 kick=kick(t, [(T['c1'] + 2.6, 1.0)]))
    O.draw_sticker(big, ST_FIRM, t, T['c1'] + 2.7, CUTS[3], 540, 330)
    return big


def r_payl8r(t, u):
    if t < T['r2'] + 1.9:
        return cu('ron', C.ron, t, (520, 940), 16.0, (0.7, 0.4), cx=620, cy=330, prop_n=C.phone, hand_n=(20.0, 44.0))
    rows = [(0.0, 'BUY NOW. CRY LATER.', (120, 120, 140), 11), (0.0, 'GLOOMIE (PLUSH, 9 IN.)', (30, 30, 40), 13),
            (T['r2'] + 2.1, '#4 x $100.00', (110, 40, 200), 34), (T['r2'] + 2.6, 'FIRST PAYMENT: TODAY', (30, 30, 40), 13),
            (T['r2'] + 3.0, 'LAST PAYMENT: MARCH', (30, 30, 40), 13), (T['r2'] + 3.4, 'APR: 29.99%', (220, 40, 60), 16)]
    img = K.app_screen(t, 'PAYL8R', rows, bar=(110, 40, 200), stamp='APPROVED', t_stamp=T['r2'] + 3.9, stamp_col=(60, 200, 110))
    return K.insert('lot', img, t, u, y=300, k=0.9, cx=700, cy=330, Z=1.4, zoom=0.03)


def r_honda(t, u):
    big = tinsel_trunk(t, u, Z=3.1)
    O.draw_sticker(big, ST_HONDA, t, T['t2'] + 1.2, CUTS[5], 540, 1290)
    return big


def r_kay(t, u):
    Z = 1.05
    cx, cy = 745.0, 400.0
    v = K.V('living', cx, cy, Z)
    x = lerp(520.0, 640.0, sm(u / 0.8))
    k, dy = FACE('ron', t, (0.8, 0.0), prop_n=GLOOMIE, hand_n=(18.0, lerp(46.0, 80.0, sm(u / 0.6))), walk=t * 9 if u < 0.8 else None)
    ron = K.A(C.ron, x, RON_L[1] + dy, K.S_of(v, 'living'), t=t, **k)
    k2, dy2 = FACE('kay', t, (-0.9, 0.0), sit=True)
    kay = K.A(C.kay, KAY[0], KAY[1] + dy2, K.S_of(v, 'living', 0.85), t=t, flip=True, **k2)
    return K.shot('living', None, cx, cy, Z, acts=[kay, ron], t=t, dof_k=8, bokeh_=True, kick=kick(t, [(T['r3'] + 0.1, 1.0)]))


def r_twist(t, u):
    big = cu('kay', C.kay, t, (560, 900), 17.0 * (1 + 0.02 * u), (-0.9, 0.0), name='living', cx=820, cy=360, flip=True, sit=True)
    O.draw_sticker(big, ST_OVER, t, T['k1'] + 1.0, CUTS[7], 540, 1290)
    return big


def r_week(t, u):
    return cu('ron', C.ron, t, (540, 930), 17.5, (0.9, 0.4), name='living', cx=560, cy=340, prop_n=GLOOMIE, hand_n=(22.0, 44.0),
              sweat=2.0, kick_=kick(t, [(T['r4'] + 0.5, 1.6)]))


def r_rock(t, u):
    rows = [(0.0, 'TRENDING GIFTS 2026', (120, 120, 140), 11), (T['k2'] + 1.3, '#PEBBL', (90, 90, 100), 40),
            (T['k2'] + 1.6, "It's a rock.", (30, 30, 40), 14), (T['k2'] + 2.0, '#1 GIFT OF 2026', (220, 40, 60), 16),
            (T['k2'] + 2.4, '#$45.00', (30, 30, 40), 30), (T['k2'] + 2.6, 'SOLD OUT', (220, 40, 60), 13)]
    img = K.app_screen(t, 'TOKTOK SHOP', rows, bar=(24, 24, 30))
    return K.insert('living', img, t, u, y=300, k=0.9, cx=820, cy=360, Z=1.4, zoom=0.03)


def r_sellback(t, u):
    rows = [(0.0, 'TODAY 6:14 AM', (120, 120, 140), 10), (T['c2'] - 0.25, '< wanna sell it back? $20 bro', None, 13),
            (T['c2'] + 1.3, '< cash only', None, 13), (T['c2'] + 1.8, '< merry xmas bro', None, 13)]
    img = K.app_screen(t, 'CHAD (HUSTLE HOUSE)', rows, bar=(30, 120, 60))
    return K.insert('living', img, t, u, y=300, k=0.9, cx=820, cy=360, Z=1.4, zoom=0.03)


def r_send(t, u):
    cx, cy = SHELF[0] + 10, SHELF[1] - 40 + 4 * u
    zz = 3.4 * (1 + 0.012 * u)
    v = K.V('living', cx, cy, zz)
    k, dy = FACE('tinsel', t, (0.95, 0.0), pad=True)
    a = K.A(C.tinsel, SHELF[0], SHELF[1], K.tinsel_s(v, 'living') * 1.2, t=t, **k)
    a.near = 0.8
    big = K.shot('living', None, cx, cy, zz, acts=[a], t=t, dof_k=16, bokeh_=True)
    O.draw_sticker(big, ST_SCALP, t, T['t3'] + 0.6, CUTS[11], 540, 1290)
    return big


def r_driveway(t, u):
    big = cu('ron', C.ron, t, (520, 930), 16.0 * (1 + 0.02 * u), (0.8, 0.3), name='porch', cx=700, cy=420, prop_n=C.rock,
             hand_n=(20.0, 46.0), kick_=kick(t, [(T['r5'] + 1.2, 0.8)]))
    O.draw_sticker(big, ST_Q, t, DUR - 2.6, DUR, 540, 330)
    return big


ST_PRICE = K.st('$19.99 -> $400', fg=(255, 214, 80), size=60)
ST_FIRM = K.st('FIRM.', fg=(255, 110, 130), size=70)
ST_HONDA = K.st('APR 29.99%', fg=(255, 110, 130), size=60)
ST_OVER = K.st('OVER?!', fg=(255, 110, 130), size=72)
ST_SCALP = K.st('XMAS BUDGET: -$815', fg=(255, 110, 130), size=52)
ST_Q = K.st('ROCK or GLOOMIE?', fg=(150, 214, 255), size=60)
R = [r_hook, r_gloomie, r_trunk, r_payl8r, r_honda, r_kay, r_twist, r_week, r_rock, r_sellback, r_send, r_driveway]
assert len(R) == len(CUTS) - 1 == len(NAMES)

SHOW = K.Show(EPI, ['$400 FOR', 'A TOY?!'], hook_t=(0.10, 2.8), hook_y=250, hook_size=84, flashes=[T['k1'] + 0.95], mosaics=[TWIST],
              cap_y={i: 1480 for i in range(len(R))})


def render(t):
    i = max(0, min(len(R) - 1, int(np.searchsorted(CUTS, t, side='right')) - 1))
    big = R[i](t, t - CUTS[i])
    return SHOW.apply(big, t, i)


if __name__ == '__main__':
    EPI.main(render, __file__)
