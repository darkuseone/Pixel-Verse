"""S01E01 «FORGOT THE ELF?!» (≈43 s, twist at 50 %: the network sees all — the daughter has been filming «Elf Dad» for 2M views).
Main question: will Dad move the elf before the kids wake up? Souvenir number: «night 14, forgot 13 times» / «2.1M views».
  python3 ep01.py test 1 5 | frames 1 5 | all      then  python3 mix.py <noaudio.mp4> final.mp4"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import math
import numpy as np
import fx
import atmos as AT
import overlays as O
import stage as ST
from stage import OUT_W, OUT_H
from scene import sm, lerp
from cam25 import glide, kick
from episode import Episode
from props import ddcast as C, ddkit as K
from timeline import DUR, FPS, VOICE, SLUG, CUTS, NAMES, TWIST, T, E

EPI = Episode('ep01', VOICE, DUR, FPS, colors=K.COL, slug=SLUG, endcard=dict(style='dd', lang='us', promise='TOMORROW: THE OFFICE PARTY'))
FACE = CM.Faces(EPI, dict(
    ron=[(0.0, 'panic'), (T['r2'], 'system'), (T['t2'], 'smug'), (T['r3'], 'triumph'), (T['t3'], 'scheme'), (T['r4'] - 0.3, 'shock'),
         (T['k1'], 'stunned'), (T['r5'], 'hurt'), (T['k3'], 'sad'), (T['k4'], 'dead'), (T['r6'], 'determined')],
    tinsel=[(0.0, 'noir'), (T['t3'], 'dead'), (T['t5'], 'noir')],
    kay=[(0.0, 'beaming'), (T['k2'], 'bored'), (T['k3'], 'deadpan'), (T['k4'], 'beaming')]))
SHELF = (676.0, 203.0)                       # the elf's seat on the wall shelf (living)
SINK = (560.0, 424.0)                        # the elf in the sink (kitchen)
SINK_CLIP = (396.0, 0.0, 676.0, 404.0)
RON_K = (330.0, 712.0)                       # Ron at the kitchen counter
RON_L = (470.0, 706.0)                       # Ron in the dark living room
KAY = (1146.0, 452.0)                        # Kay sitting on the stairs


def ron_dark_light(x, y, r=520):
    return CM.dark_light([(x, y, r, (255, 214, 150), 0.55)])


def ron_cu(t, head, s, base=(0.8, 0.0), name='living', cx=560.0, cy=330.0, Z=1.6, dark=0.5, prop=C.phone_light, kick_=(0, 0), **kw):
    k, dy = FACE('ron', t, base, **kw)
    hand = kw.pop('hand_n', None)
    k.setdefault('hand_n', (15.0, 50.0 + 1.5 * math.sin(t * 5)))
    if prop: k['prop_n'] = prop
    lt = ron_dark_light(head[0] + 120, head[1] + 160, 700) if dark else None
    def f(big, _):
        if dark and prop is C.phone_light:
            CM.glow(big, head[0] + s * 13, head[1] + s * 4, s * 22, (255, 236, 190), 0.38)
    big, a, v = CM.cu(name, lt, C.ron, t, cx, cy, Z, (head[0], head[1] + dy * 10), s, k, dark=dark, fx_=f, kick=kick_)
    return big


def tinsel_shelf(t, u, Z=2.6, s_k=1.0, **kw):
    cx, cy = SHELF[0] + 10, SHELF[1] - 30 + 6 * u
    v = K.V('living', cx, cy, Z * (1 + 0.012 * u))
    k, dy = FACE('tinsel', t, (0.95, 0.0), pad=True, **kw)
    a = K.A(C.tinsel, SHELF[0], SHELF[1], K.tinsel_s(v, 'living') * 1.7 * s_k, t=t, **k)
    a.near = 0.6
    def pre(big, _): K.darken(big, 0.42)
    return K.shot('living', CM.dark_light([(540, 900, 900, (255, 200, 140), 0.30)]), cx, cy, Z * (1 + 0.012 * u), acts=[a], pre=pre,
                  t=t, dof_k=16, bokeh_=True)


def tinsel_sink(t, u, Z=3.2, push=0.03, **kw):
    cx, cy = SINK[0] + 6, SINK[1] - 50
    zz = Z * (1 + push * u)
    v = K.V('kitchen', cx, cy, zz)
    k, dy = FACE('tinsel', t, (0.95, 0.0), buried=0.85, **kw)
    a = K.A(C.tinsel, SINK[0], SINK[1] + 8, K.tinsel_s(v, 'kitchen') * 1.6, t=t, **k)
    def f(big, _):
        x0, y0 = v.opt(SINK_CLIP[0] + 30, SINK_CLIP[3] - 6)
        CM.marsh_pile(big, x0, v.opt(SINK_CLIP[2] - 30, 0)[0], y0, t)
    return K.shot('kitchen', None, cx, cy, zz, acts=[CM.Clip(a, SINK_CLIP)], fx_=f, t=t, dof_k=14, bokeh_=True)


def kay_stairs(t, u, Z=1.9, cx=1120.0, cy=360.0, par=(0, 0), ring_a=1.0, **kw):
    v = K.V('living', cx, cy, Z)
    k, dy = FACE('kay', t, (-0.9, 0.0), sit=True, **kw)
    a = K.A(C.kay, KAY[0], KAY[1] + dy, K.S_of(v, 'living', 0.62), t=t, flip=True, **k)
    a.near = 0.75
    def pre(big, _): K.darken(big, 0.40)
    def f(big, _):
        px, py = K.aout(a, v, 'phone') if a.last is not None else (540, 900)
        CM.ring(big, px, py, 0.16 * v.Z * 3 * 120 / 3 + 60, t, ring_a)
        CM.glow(big, px, py, 160, (150, 220, 255), 0.30)
    lt = CM.dark_light([(540, 760, 700, (255, 246, 236), 0.75)], amb=(0.62, 0.64, 0.86))
    return K.shot('living', lt, cx, cy, Z, acts=[a], pre=pre, fx_=f, t=t, dof_k=14, bokeh_=True, par=par), a, v


# ================================================================== shots
def r_hook(t, u):
    return ron_cu(t, (470, 900), 15.5 * (1 + 0.012 * u), (0.95, 0.2), sweat=1.0, kick_=kick(t, [(0.1, 1.0)]))


def r_shelf(t, u):
    big = tinsel_shelf(t, u)
    O.draw_sticker(big, ST_NIGHT, t, T['t1'] + 0.2, CUTS[2], 540, 330)
    return big


def r_system(t, u):
    Z = 1.25
    cx = lerp(560.0, 600.0, glide(u / 1.9))
    v = K.V('living', cx, 360.0, Z)
    k, dy = FACE('ron', t, (0.9, 0.0), hand_n=(16.0, 50.0), prop_n=C.phone_light)
    a = K.A(C.ron, RON_L[0], RON_L[1] + dy * 2, K.S_of(v, 'living'), t=t, **k)
    el = K.A(C.tinsel, SHELF[0], SHELF[1], K.tinsel_s(v, 'living'), t=t, expr='noir', look=(-0.8, -0.3))
    def pre(big, _): K.darken(big, 0.48)
    def f(big, _):
        if a.last is not None:
            px, py = K.aout(a, v, 'phone')
            K.flashlight(big, px, py, -0.6, t, length=1100, spread=0.22, a=0.35)
            CM.glow(big, px, py, 220, (255, 240, 200), 0.35)
    return K.shot('living', ron_dark_light(540, 1000, 900), cx, 360.0, Z, acts=[el, a], pre=pre, fx_=f, t=t, dof_k=10, bokeh_=True,
                  par=(-5 + 4 * u, 0))


def r_pins(t, u):
    rows = [(T['t2'] - 0.2, '24 MAGICAL ELF IDEAS', (200, 20, 40), 12), (T['t2'] + 0.0, 'by @CraftyMom_Jen', (120, 120, 130), 7),
            (T['t2'] + 0.4, '1. Elf marshmallow BATH', (30, 30, 40), 9), (T['t2'] + 0.8, '2. Elf zipline (glue gun)', (30, 30, 40), 9),
            (T['t2'] + 1.2, '3. Elf hostage cookies', (30, 30, 40), 9), (T['t2'] + 1.6, '4. Elf builds a SNOWMAN', (30, 30, 40), 9),
            (T['t2'] + 1.9, '   out of 900 Q-tips', (30, 30, 40), 9), (T['t2'] + 2.3, '5. Elf does your TAXES', (30, 30, 40), 9),
            (T['t2'] + 2.6, '#elfontheshelf #blessed', (60, 120, 220), 8)]
    img = K.app_screen(t, 'PINSTEREST', rows, bar=(222, 20, 44))
    def dark(big): pass
    big = K.insert('living', img, t, u, y=300, k=0.9, cx=500, cy=330, Z=1.4, zoom=0.03)
    O.draw_sticker(big, ST_GLUE, t, T['t2'] + 1.1, CUTS[4], 540, 1300)
    return big


def r_idea(t, u):
    big = ron_cu(t, (520, 930), 16.5, (0.9, -0.5), hand_n=(16.0, 52.0))
    O.draw_sticker(big, ST_BUDGET, t, T['r3'] + 1.3, CUTS[5], 540, 330)
    return big


def r_sink(t, u):
    if u < 1.3:                                                       # Ron pours the bag over the sink (medium), then push in on the elf
        Z = 1.55
        v = K.V('kitchen', 470.0, 430.0, Z)
        k, dy = FACE('ron', t, (0.9, -0.4), hand_n=(26.0, 48.0), prop_n=lambda sp, h: C.marsh_bag(sp, h, pour=min(1.0, u * 1.5)))
        a = K.A(C.ron, RON_K[0], RON_K[1] + dy, K.S_of(v, 'kitchen'), t=t, **k)
        el = K.A(C.tinsel, SINK[0], SINK[1] + 8, K.tinsel_s(v, 'kitchen'), t=t, expr='shock', buried=min(0.85, u * 0.9))
        return K.shot('kitchen', None, 470.0, 430.0, Z, acts=[CM.Clip(el, SINK_CLIP), a], t=t, dof_k=10, bokeh_=True, par=(3 * u, 0))
    big = tinsel_sink(t, u - 1.3)
    O.draw_sticker(big, ST_SINK, t, T['t3'] + 1.6, CUTS[6], 540, 330)
    return big


def r_stairs(t, u):
    big = ron_cu(t, (560, 940), 17.0 * (1 + 0.03 * u), (-0.95, 0.4), name='kitchen', cx=500, cy=330, Z=1.5, dark=0.0,
                 prop=lambda sp, h: C.marsh_bag(sp, h, 0.0), sweat=2.0, kick_=kick(t, [(CUTS[6] + 0.05, 1.2)]))
    return big


def r_twist(t, u):
    zz = lerp(1.35, 1.9, glide(min(1.0, u / 1.2)))
    big, a, v = kay_stairs(t, u, Z=zz, cx=lerp(1000.0, 1120.0, glide(min(1.0, u / 1.2))), cy=lerp(400.0, 360.0, glide(min(1.0, u / 1.2))),
                           ring_a=min(1.0, u * 4))
    O.draw_sticker(big, ST_ELFDAD, t, TWIST + 0.15, CUTS[8], 540, 330)
    return big


def r_views(t, u):
    rows = [(0.0, '@kayleigh.vlogs', (40, 40, 50), 9), (0.0, '#2,1OO,OOO', (230, 20, 80), 24), (0.0, 'VIEWS', (120, 120, 130), 9),
            (T['k2'] + 0.8, '"ELF DAD" night 14', (30, 30, 40), 10), (T['k2'] + 1.4, '> HE FORGOT AGAIN LMAO', (0, 0, 0), 8),
            (T['k2'] + 2.0, '> elf dad is my dad', (0, 0, 0), 8), (T['k2'] + 2.6, '> marshmallows??? 💀', (0, 0, 0), 8)]
    img = K.app_screen(t, 'TOKTOK  #ELFDAD', rows, bar=(24, 24, 30), bg=(250, 250, 252))
    big = K.insert('living', img, t, u, y=300, k=0.9, cx=1100, cy=360, Z=1.6, zoom=0.02)
    return big


def r_knew(t, u):
    return ron_cu(t, (520, 960), 19.0, (0.95, 0.3), name='living', cx=900, cy=320, Z=1.5, dark=0.35, prop=None, hand_n=(18.0, 44.0),
                  kick_=kick(t, [(T['r5'] + 0.4, 1.0)]))


def r_grade(t, u):
    big, a, v = kay_stairs(t, u, Z=2.9 * (1 + 0.02 * u), cx=1130.0, cy=330.0)
    return big


def r_toilet(t, u):
    big, a, v = kay_stairs(t, u, Z=1.7, cx=1080.0, cy=380.0, par=(-4 + 4 * u, 0))
    O.draw_sticker(big, ST_TOILET, t, T['k4'] + 0.2, CUTS[12], 540, 330)
    return big


def r_send(t, u):
    big = tinsel_sink(t, u, Z=3.6, push=0.02)
    O.draw_sticker(big, ST_SEND, t, T['t5'] + 0.3, CUTS[13], 540, 330)
    return big


def r_plunger(t, u):
    return ron_cu(t, (470, 900), 15.5 * (1 + 0.012 * u), (0.95, 0.2), prop=C.plunger, hand_n=(18.0, 58.0),
                  kick_=kick(t, [(T['r6'] + 0.5, 1.0)]))


ST_NIGHT = K.st('NIGHT 14: FORGOT 13', fg=(150, 214, 255), size=50)
ST_GLUE = K.st('GLUE GUN REQUIRED', fg=(255, 120, 150), size=50)
ST_BUDGET = K.st('XMAS BUDGET: $492', fg=(255, 214, 80), size=54)
ST_SINK = K.st('2 A.M. SINK', fg=(150, 214, 255), size=56)
ST_ELFDAD = K.st('#ELFDAD  2.1M', fg=(255, 110, 160), size=64)
ST_TOILET = K.st('TOMORROW: TOILET', fg=(255, 214, 80), size=56)
ST_SEND = K.st('SEND TO A 3 A.M. DAD', fg=(150, 214, 255), size=50)
R = [r_hook, r_shelf, r_system, r_pins, r_idea, r_sink, r_stairs, r_twist, r_views, r_knew, r_grade, r_toilet, r_send, r_plunger]
assert len(R) == len(CUTS) - 1 == len(NAMES)

SHOW = K.Show(EPI, ['FORGOT', 'THE ELF?!'], hook_t=(0.10, 2.6), hook_y=250, hook_size=92,
              flashes=[TWIST, CUTS[13]], mosaics=[TWIST],
              cap_y={0: 1470, 1: 1500, 2: 1470, 3: 1520, 4: 1470, 5: 1500, 6: 1470, 7: 1500, 8: 1520, 9: 1470, 10: 1500, 11: 1500,
                     12: 1500, 13: 1470})


def render(t):
    i = max(0, min(len(R) - 1, int(np.searchsorted(CUTS, t, side='right')) - 1))
    big = R[i](t, t - CUTS[i])
    return SHOW.apply(big, t, i)


if __name__ == '__main__':
    EPI.main(render, __file__)
