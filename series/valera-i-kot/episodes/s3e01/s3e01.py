"""S03E01 «Где машина?!» — the morning after a huge snowfall, every car in the yard is a white dune. Valera (slippers, ushanka)
digs «his» one out with a child's pink heart-shaped spade for 40 minutes… and it is Gena's green «копейка»: «Мою откопал?! Вот спасибо!»
Gena drives off, the cat has been lying on Valera's blue one all along, then the grader buries it under a two-metre berm.
Style S03: the S01 folk rig (props/folk.py) + live faces (folk.VX + props/mimic.py) + 2.5D (depth25.shot25: parallax, depth blur,
occlusion, bloom) + real scale (props/vikwinter.py).
  python3 s3e01.py test 1 5 20 | frames t… | all [4] | shots <i|name>…      then  python3 mix.py <noaudio.mp4> final.mp4"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import math
import numpy as np
import stage as ST
from stage import Chars, Light
from scene import Layer, sm, lerp
import overlays as O
import depth25 as D25
from cam25 import kick
from episode import Episode
import paths as PATHS
from props import folk as F
from props import folkgena as G
from props import bytfx as B
from props import vikit as K
from props import decals as D
from props import rusigns as R
from props import mimic as M
from props import vikwinter as VW
import timeline as TL

ST.px_for_zoom = lambda Z: 1                    # S03: hero pixel = 3 screen px at any zoom (faces crisp, no 6-px «каша»)
EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: ЁЛКА ЗА 5 000'))
talk = EPI.talk
BGP = PATHS.series(TL.SLUG) / 'bg' / 'yard_snow.png'
W = ST.ai_world(BGP)
DEP = D25.of(W, BGP)
T0 = TL.T0

CU = 4.8                                         # world px per unit on the parking strip (Valera 25 u = 120 px; door 130 px)
CAR_G = (470.0, 612.0)                           # Gena's green «копейка» (the one Valera digs out)
CAR_V = (790.0, 618.0)                           # Valera's blue one (the cat lies on it)
GREEN, BLUE = (70, 150, 96), (60, 110, 200)
BENCH_Z, BENCH_L = (350.0, 505.0, 4.4), (408.0, 505.0, 4.4)
DOOR = (172.0, 518.0)
CAT_TOP = (CAR_V[0] + 2 * CU, CAR_V[1] - 21.0 * CU)

INK, RED, BLUE_I, PAPER = (34, 30, 30), (176, 30, 34), (40, 60, 150), (240, 234, 214)
D.attach(W, [
    (R.plate(112, 24, ['НЕ ПАРКОВАТЬСЯ!', 'ЧИСТИМ СНЕГ'], bg=(250, 230, 120), colors=[RED, INK], border=INK, weights=[1, 0.7], pad=2), 560, 452),
    (R.plate(26, 34, ['УБОРКА', 'СНЕГА —', 'ПО', 'ГРАФИКУ'], bg=PAPER, colors=[INK, INK, INK, RED], border=(150, 140, 120), pad=1.5, tilt=-2), 222, 420),
    (R.plate(34, 30, ['ЧИЩУ', 'МАШИНЫ.', 'ДОРОГО'], bg=(236, 236, 226), colors=[INK, INK, RED], border=(150, 140, 120), pad=1.5, tilt=4,
             hand=True), 1036, 468),
    (R.plate(30, 18, ['ПРОДАМ', 'ГАРАЖ'], bg=(220, 236, 250), colors=[BLUE_I, INK], border=(120, 130, 150), pad=1.3, tilt=3), 296, 448),
    (R.plate(56, 14, ['С НОВЫМ ГОДОМ!'], bg=(200, 40, 50), colors=[(255, 230, 120)], border=(120, 20, 30), pad=1.2), 634, 234),
])
STICKER_G = R.plate(34, 15, ['РЕМОНТ', 'С 2019'], bg=(255, 220, 60), colors=[INK, RED], border=INK, pad=1.0)


# ---------------------------------------------------------------- faces (S03: live, blended, blinking)
def _ft(pairs): return [(T0[n] + dt if isinstance(n, str) else n, e) for n, dt, e in pairs]


FACE_V = M.Face(_ft([(0.0, 0, 'panic'), ('cat_drift', 0, 'stunned'), ('v_spade', 0, 'command'), ('v_spade', 2.0, 'proud'),
                     ('zina', 0, 'normal'), ('v_white', 0, 'annoyed'), ('dig', 0, 'tired'), ('cat_yes', 0, 'tired'), ('hug', 0, 'joy'),
                     ('hug', 2.2, 'tender'), ('gena', 0, 'joy'), ('gena', 0.9, 'shock'), ('gena', 2.4, 'stunned'), ('v_where', 0, 'stunned'),
                     ('cat_under', 0, 'shock'), ('v_hat', 0, 'defeated'), ('loop', 0, 'panic')]), (F.VX,), seed=2)


def mouth(who, t, k=1.7):
    return M.mouth(talk, who, t, k)


def vface(t, base=(-0.4, 0.0)):
    m = mouth('valera', t)
    E = FACE_V.speak(t, m)
    E['blink'] = 1.0 if FACE_V.blink(t) else 0.0
    return E, m, FACE_V.look(t, base)


def cat_lid(t, base=0.55):
    """the cat blinks slowly (deadpan) and opens a bit wider on its punch words"""
    m = mouth('cat', t, 2.0)
    blink = (t % 4.3) < 0.1
    return 1.0 if blink else max(0.25, base - 0.25 * m), m


# ---------------------------------------------------------------- acts for depth25.shot25
class Act:
    def __init__(s, fn, wx, wy, near=None):
        s.fn, s.wx, s.wy = fn, wx, wy
        if near is not None: s.near = near

    def __call__(s, CH, v): s.fn(CH, v)


def light(v):
    lx, ly = v.opt(178.0, 368.0)
    sx, sy = v.opt(995.0, 255.0)
    return Light(amb=(0.93, 0.98, 1.1), keys=[(lx, ly, 520, (255, 210, 150), 0.45), (sx, sy, 700, (255, 220, 160), 0.4)],
                 rim=(1, -0.5, (210, 226, 255), 0.35), grad=(1.06, 0.93))


def valera_act(x, y, un, t, pose='stand', flip=True, base=(-0.4, 0.0), near=None, **kw):
    E, m, lk = vface(t, base)
    kw.setdefault('hat', 'ushanka'); kw.setdefault('cold', 0.25)
    y_ = y + M.bob(t, m) * un * 0.06

    def fn(CH, v):
        F.valera(CH, v.cam(x, y_, un, flip=flip), F.VPOSE[pose] if isinstance(pose, str) else pose, t, m, E, 'home', look=lk, **kw)
    return Act(fn, x, y, near)


def car_act(pos, col, t, dig=None, x_off=0.0, spin=0.0, helmet=False, driver=None, peek=None, seed=1, near=None, un=CU):
    x, y = pos[0] + x_off, pos[1]

    def fn(CH, v):
        VW.zhiguli(CH, v.cam(x, y, un), col, t, spin, helmet=helmet, driver=driver, roof_snow=0.6, wheel_snow=1.0 if dig is None else 0.0)
        if dig is not None: VW.mound(CH, v.cam(x, y, un), dig=dig, seed=seed, peek=peek)
    return Act(fn, x, y, near)


def cat_act(x, y, un, t, pose='loaf', base=0.55, look=(0.0, 0.0), near=None, tint=None):
    lid, m = cat_lid(t, base)

    def fn(CH, v):
        F.cat(CH, v.cam(x, y, un), t=t, pose=pose, mouth=m, lid=lid, look=look, tint=tint)
    return Act(fn, x, y, near)


def babki_act(t, zx=BENCH_Z, lx=BENCH_L, zexpr='sly', lexpr='normal', buried=0.75, near=None):
    def fn(CH, v):
        F.babushka(CH, v.cam(zx[0], zx[1], zx[2]), t, 'zina', 'sit', mouth=mouth('zina', t), expr=zexpr, look=0.4)
        F.babushka(CH, v.cam(lx[0], lx[1], lx[2]), t, 'lyuba', 'sit', mouth=mouth('lyuba', t, 2.0), expr=lexpr, look=-0.3)
        L = Layer(v.wcam())                                                    # snow up to the chest + caps on the hats
        u = zx[2]
        mx = (zx[0] + lx[0]) / 2
        F.ell(L, (mx, zx[1] + 4 * u), 24 * u, 9.0 * u * buried, VW.SNOW[0], 0, VW.SNOW[1], VW.SNOW[2])
        for (x, y_) in ((zx[0] + 1.0 * u, zx[1] - 16.0 * u), (lx[0] + 0.8 * u, lx[1] - 13.2 * u)):
            F.ell(L, (x, y_), 2.6 * u, 1.0 * u, VW.SNOW[0], 0, VW.SNOW[1], VW.SNOW[2])
        F.outline(L, (120, 134, 170)); CH.add(L)
    return Act(fn, zx[0], zx[1], near)


def gena_act(x, y, un, t, pose=None, flip=False, expr='happy', near=None):
    def fn(CH, v):
        G.gena(CH, v.cam(x, y, un, flip=flip), pose or F.vwalk(t, 11.0, 0.5), t, mouth('gena', t), expr)
    return Act(fn, x, y, near)


def shadows(*items):
    def pre(big, v):
        for (x, y, rx) in items: ST.shadow(big, v, x, y, rx, rx * 0.16, 0.32)
    return pre


def fx_snow(t, dens=70, fg=False, extra=None):
    def fx_(big, v):
        FX = Chars()
        x0, y0 = v.X0 if hasattr(v, 'X0') else 0, 0
        B.falling_snow(FX, v, t, 0, 0, 1280, 720, n=dens, speed=34)
        FX.comp(big)
        if extra: extra(big, v)
    return fx_


def place(cx, cy, Z, hx, hy, un, flip=True, h=21.3):
    """feet (world) so that the head lands at logical (hx, hy) of a view_at(W, cx, cy, Z, 180, 320)"""
    wx, wy = cx + (hx - 180) / Z, cy + (hy - 320) / Z
    return wx + (1.6 * un if flip else -1.6 * un), wy + h * un


def head_px(x, y, un, v, flip=True, h=21.3):
    return v.opt(x - (1.6 * un if flip else -1.6 * un), y - h * un)


def frame(acts, cx, cy, Z, t, par=(0.0, 0.0), dof_k=34.0, pre=None, fx_=None, hits=(), focus=None, back=()):
    return D25.shot25(W, light, cx, cy, Z, DEP, acts=acts, back=back, par=par, dof_k=dof_k, focus=focus, pre=pre,
                      haze_=((196, 210, 236), 0.28), fx_=fx_ or fx_snow(t), sx=180, sy=320, t=t, kick=kick(t, list(hits)))


def all_cars(t, dig_g=0.0, peek=True, gx=0.0, spin=0.0, gone=False, berm=0.0, cat=True, cat_pose='loaf'):
    out = []
    if not gone:
        out.append(car_act(CAR_G, GREEN, t, dig=None if dig_g >= 1 else dig_g, x_off=gx, spin=spin, helmet=True, seed=2))
    out.append(car_act(CAR_V, BLUE, t, dig=0.0, peek=BLUE if peek else None, seed=4))
    if berm > 0:
        out.append(Act(lambda CH, v: VW.snow_wall(CH, v.cam(CAR_V[0], CAR_V[1] + 4, CU), h=berm, w=80), CAR_V[0], CAR_V[1] + 4))
    if cat:
        top_u = max(21.0, 44.0 * berm - 0.8) if berm > 0 else 21.0
        top = CAR_V[1] + (4 if top_u > 21.0 else 0) - top_u * CU
        out.append(cat_act(CAT_TOP[0], top, CU * 0.42, t, cat_pose, near=0.5))
    return out


def sticker_g(big, v, gx=0.0):
    """«РЕМОНТ С 2019» on the rear glass of Gena's car"""
    D.blit(big, v, STICKER_G, CAR_G[0] + gx - 16.6 * CU, CAR_G[1] - 18.2 * CU)


# ================================================================ shots
def r_hook(t, u, loop=False):
    """«Где моя машина?!» — close-up: panic, ushanka, key fob in the raised fist; behind him a row of identical dunes"""
    k = sm(u / 2.6)
    cx, cy, Z = 560 - 20 * k, 470, 1.32 + 0.08 * k
    un = 22.0
    x, y = place(560, 470, 1.32, 196, 262, un)
    fob = lambda L, h: (F.ell(L, h, 1.0, 0.65, (30, 30, 34)), F.dot(L, (h[0] - 0.3, h[1] - 0.2), (255, 60, 60) if int(t * 6) % 2 else (90, 20, 20), 0.3))
    acts = all_cars(t) + [babki_act(t), valera_act(x, y, un, t, 'fist', flip=True, near=0.98, hand_n=F.H(6.2, 26.0), prop_n=fob)]
    big = frame(acts, cx, cy, Z, t, par=(-14 + 28 * k, 0), dof_k=40, focus=0.98, hits=[(0.05 if not loop else -1, 1.0)],
                fx_=fx_snow(t, extra=lambda b, v: B.puff(b, *head_px(x - 3.5 * un, y + 0.6 * un, un, v), 50 + 30 * ((t * 1.3) % 1), 0.35)))
    return big


def r_cat_drift(t, u):
    """«Зима. Пришла внезапно.» — the cat lies on a dune like on a pillow (that dune is Valera's blue car — the clue)"""
    x, y, un = 600.0, 1010.0, CU * 3.2
    acts = [car_act((x, y), BLUE, t, dig=0.0, peek=BLUE, seed=4, near=0.96, un=un),
            cat_act(x + 2 * un, y - 21.0 * un, un * 0.42, t, 'loaf', near=0.97)]
    return frame(acts, 560 + 10 * u, 520, 1.42, t, par=(-10 + 8 * u, 0), dof_k=42, focus=0.97)


def r_v_spade(t, u):
    """«Двадцать лет в армии! Откопаю за пять минут!» — he raises a child's pink heart-shaped spade like a sabre"""
    k = sm((u - 1.9) / 0.35)
    x, y, un = 640.0, 676.0, 6.6
    hand = (F.H(3.0, 15.0)[0] + (F.H(1.6, 26.0)[0] - F.H(3.0, 15.0)[0]) * k, F.H(3.0, 15.0)[1] + (F.H(1.6, 26.0)[1] - F.H(3.0, 15.0)[1]) * k)
    acts = all_cars(t) + [babki_act(t), valera_act(x, y, un, t, dict(F.VPOSE['stand'], n=(3.0, 15.0)), flip=True, hand_n=hand,
                                                    prop_n=lambda L, h: VW.heart_spade(L, h, lerp(-0.4, -1.75, k), 1.2))]
    cx = lerp(640, 600, sm(u / 3.6))
    big = frame(acts, cx, 470, lerp(1.05, 1.18, sm(u / 3.6)), t, par=(lerp(-12, 12, u / 3.7), 0), pre=shadows((x, y, 6 * un)),
                hits=[(T0['v_spade'] + 2.05 - (t - u), 0.8)] if False else [(t - u + 2.05, 0.8)])
    if 2.05 < u < 3.0:
        hx, hy = head_px(x, y, un, ST.view_at(W, cx, 470, lerp(1.05, 1.18, sm(u / 3.6)), 180, 320))
        M.sparkle(big, hx + 140, hy - 40, t, px=6, col=(255, 160, 210))
    return big


def r_zina(t, u, who='zina', Z=3.0):
    """the bench: two grannies buried in snow up to the chest, sitting as if nothing happened"""
    acts = [babki_act(t, zexpr='sly' if who == 'zina' else 'normal', lexpr='normal')]
    cx = 382 + (8 if who == 'zina' else -4) + 4 * u
    return frame(acts, cx, 452, Z, t, par=(-6 + 4 * u, 0), dof_k=40)


def r_v_white(t, u):
    """«Под снегом они все белые!» — annoyed, turning to the bench; the vein pulses"""
    un = 12.0
    x, y = place(500, 470, 1.35, 190, 270, un)
    acts = all_cars(t) + [valera_act(x, y, un, t, 'hips', flip=True, near=0.98, base=(-0.9, 0.0))]
    v = ST.view_at(W, 500, 470, 1.35, 180, 320)
    hx, hy = head_px(x, y, un, v)
    big = frame(acts, 500, 470, 1.35, t, par=(8 - 10 * u, 0), dof_k=40, focus=0.98,
                fx_=fx_snow(t, extra=lambda b, v_: M.vein(b, hx, hy, 3.4 * un * 3 * 1.35, t, side=1, px=6)))
    return big


def r_dig(t, u):
    """40 minutes of digging in 4 seconds: snow flies, the dune shrinks, sweat; then the rear glass shows an ORANGE HARD HAT"""
    dig = lerp(0.05, 0.86, sm(u / 3.9))
    near = u > 2.0
    x, y, un = CAR_G[0] - 33 * CU, CAR_G[1] + 14, 5.3
    pose = dict(F.VPOSE['strain'], n=(6.0 + 2.5 * math.sin(t * 13), 10.0 + 3.5 * abs(math.sin(t * 13))),
                f=(5.0 + 2.5 * math.sin(t * 13), 12.0 + 3.0 * abs(math.sin(t * 13))))
    va = valera_act(x, y, un, t, pose, flip=False, hand_n=F.H(*pose['n']), hand_f=F.H(*pose['f']),
                    prop_n=lambda L, h: VW.heart_spade(L, h, 0.6 + 0.5 * math.sin(t * 13), 1.2), base=(0.6, 0.2))
    acts = all_cars(t, dig_g=dig) + [va]
    cx, cy, Z = (CAR_G[0] - 95, 490, 1.05) if not near else (CAR_G[0] - 95, 530, 1.6)

    def extra(big, v):
        VW.spray(big, v, t, (x + 6 * un, y - 9 * un), t - u, n=22, power=0.9, dirx=-1.0)
        hx, hy = head_px(x, y, un, v, flip=False)
        M.sweat(big, hx, hy, 3.4 * un * Z, t, side=-1, px=5, t0=t - u)
        if dig > 0.55: sticker_g(big, v)
    return frame(acts, cx, cy, Z, t, par=(lerp(-14, 14, u / 4.1), 0), pre=shadows((x, y, 6 * un)), fx_=fx_snow(t, extra=extra),
                 dof_k=30 if not near else 36)


def r_cat_yes(t, u):
    return r_cat_drift(t, u + 2.5)


def r_hug(t, u):
    """«Откопал! Ласточка моя!» — the car is out: GREEN, sticker «РЕМОНТ С 2019», a hard hat on the parcel shelf. He hugs the bonnet."""
    x, y, un = CAR_G[0] + 37 * CU, CAR_G[1] + 8, 5.3
    va = valera_act(x, y, un, t, dict(F.VPOSE['hold'], n=(5.0, 13.0), f=(4.0, 13.4)), flip=True, base=(-0.2, -0.1), lean=1.4)
    acts = all_cars(t, dig_g=1.0) + [va]
    cx = lerp(CAR_G[0] + 95, CAR_G[0] + 130, sm(u / 3.5))

    def extra(big, v):
        sticker_g(big, v)
        hx, hy = head_px(x, y, un, v)
        if u > 0.3:
            for i in range(3): M.sparkle(big, hx - 60 + i * 60, hy - 90 - 10 * i, t + i * 0.3, px=6, col=(255, 140, 180))
    return frame(acts, cx, 505, 1.3, t, par=(lerp(-16, 16, u / 3.6), 0), pre=shadows((x, y, 6 * un), (CAR_G[0], CAR_G[1], 34 * CU)),
                 fx_=fx_snow(t, extra=extra))


def r_gena(t, u):
    """TWIST: Gena bursts out of the entrance in his hard hat — «Николаич! МОЮ откопал?!» (flash on «мою») — then the cut to the car:
    Valera frozen with shock while Gena runs in from the left, «Вот спасибо!»"""
    xv, yv, un = CAR_G[0] + 37 * CU, CAR_G[1] + 8, 5.3
    if u < 1.55:                                                            # A: the porch, Gena throws his arms up
        k = sm(u / 0.5)
        gx, gy = DOOR[0] + 6 + 26 * k, DOOR[1] + 4 + 6 * k
        acts = [babki_act(t), gena_act(gx, gy, 4.5, t, F.VPOSE['overhead'], expr='happy')]
        return frame(acts, 230, 445, 1.9, t, par=(-10 + 8 * u, 0), dof_k=30, pre=shadows((gx, gy, 22)), hits=[(TL.TWIST, 1.0)])
    run = sm((u - 1.55) / 2.0)                                              # B: the car, Valera frozen, Gena runs in
    gx, gy = lerp(CAR_G[0] - 150, CAR_G[0] - 10, run), CAR_G[1] + 10
    acts = all_cars(t, dig_g=1.0) + [gena_act(gx, gy, 4.9, t, None, expr='happy'),
                                     valera_act(xv, yv, un, t, 'shrug', flip=True, base=(-1.0, 0.0))]

    def extra(big, v):
        sticker_g(big, v)
        hx, hy = head_px(xv, yv, un, v)
        M.shock(big, hx, hy, 3.4 * un * 3 * 1.2, px=6, k=1.0)
        M.sweat(big, hx, hy, 3.4 * un * 3 * 1.2, t, side=1, px=6, t0=t - u)
    return frame(acts, CAR_G[0] + 90, 505, 1.2, t, par=(lerp(-10, 10, (u - 1.55) / 2.4), 0), pre=shadows((gx, gy, 24), (xv, yv, 6 * un)),
                 fx_=fx_snow(t, extra=extra))


def r_drive(t, u):
    """the «копейка» spins its wheels and drives off right; a wave of snow from the tyres buries Valera to the chest"""
    gx = 140 * sm(u / 0.9) ** 1.6
    xv, yv, un = CAR_G[0] + 37 * CU, CAR_G[1] + 8, 5.3
    drv = lambda L, c: (F.ell(L, c, 2.0, 2.2, (236, 196, 172)), F.ell(L, (c[0], c[1] - 2.0), 2.4, 1.5, VW.HAT[0], 0, VW.HAT[1], None))
    acts = [car_act(CAR_G, GREEN, t, None, x_off=gx, spin=t * 30, helmet=False, driver=drv)] + all_cars(t, gone=True)[0:] + \
           [valera_act(xv, yv, un, t, 'shrug', flip=True, base=(-1.0, 0.0))]

    def extra(big, v):
        VW.spray(big, v, t, (CAR_G[0] + gx - 18 * CU, CAR_G[1] - 2), t - u, n=40, power=1.3, dirx=-1.0)
        k = sm((u - 0.35) / 0.3)
        if k > 0:
            L = Layer(v.wcam())
            F.ell(L, (xv, yv - 6 * un * k), 10 * un, 9 * un * k, VW.SNOW[0], 0, VW.SNOW[1], VW.SNOW[2])
            F.outline(L, (120, 134, 170))
            CH = Chars(); CH.add(L); CH.comp(big, light(v))
    return frame(acts, CAR_G[0] + 60, 500, 1.05, t, par=(10, 0), fx_=fx_snow(t, extra=extra), hits=[(t - u + 0.45, 1.0)])


def r_v_where(t, u):
    """«А моя где?!» — Valera chest-deep in the snow wave, snow on the ushanka, stunned"""
    un = 12.0
    x, y = place(520, 480, 1.35, 190, 250, un)
    acts = all_cars(t, gone=True) + [valera_act(x, y, un, t, 'shrug', flip=True, near=0.98, base=(-0.2, -0.2), cold=0.45)]

    def extra(big, v):
        L = Layer(v.wcam())
        F.ell(L, (x, y - 6 * un), 13 * un, 9.5 * un, VW.SNOW[0], 0, VW.SNOW[1], VW.SNOW[2])
        F.ell(L, (x - 1.6 * un, y - 25.4 * un), 3.4 * un, 1.2 * un, VW.SNOW[0], 0, VW.SNOW[1], VW.SNOW[2])
        F.outline(L, (120, 134, 170)); CH = Chars(); CH.add(L); CH.comp(big, light(v))
    return frame(acts, 520, 480, 1.35, t, par=(-6 + 8 * u, 0), dof_k=40, focus=0.98, fx_=fx_snow(t, extra=extra), hits=[(t - u + 0.05, 0.6)])


def r_cat_under(t, u):
    """«Подо мной. С утра сторожу.» — the cat gets up: under its paws the snow is brushed off — BLUE paint"""
    x, y, un = 600.0, 1010.0, CU * 3.2
    acts = [car_act((x, y), BLUE, t, dig=0.0, peek=BLUE, seed=4, near=0.96, un=un),
            cat_act(x + 2 * un, y - 21.0 * un, un * 0.42, t, 'sit' if u > 0.3 else 'loaf', near=0.97, base=0.45)]
    return frame(acts, 570, 520, 1.42, t, par=(6 - 8 * u, 0), dof_k=42, focus=0.97)


def r_grader(t, u):
    """the grader thunders along the road and dumps a two-metre berm right onto the blue dune; the cat rides it to the top"""
    gx = lerp(1180, 380, u / 1.7)
    berm = sm((u - 0.65) / 0.7)
    acts = all_cars(t, gone=True, berm=berm) + [Act(lambda CH, v: VW.grader(CH, v.cam(gx, 690, CU), t, -t * 8, beacon=True), gx, 690, 0.8)]
    return frame(acts, 700, 450, 0.95, t, par=(lerp(-10, 10, u / 1.7), 0), dof_k=0, hits=[(t - u + 1.1, 1.0)],
                 fx_=fx_snow(t, extra=lambda b, v: VW.spray(b, v, t, (gx + 62 * CU, 690 - 6 * CU), t - u, n=30, power=1.4, dirx=1.0)))


def r_lyuba(t, u): return r_zina(t, u, 'lyuba', 3.1)


def r_v_hat(t, u):
    """«Двадцать лет в армии…» — of Valera only the ushanka sticks out of the berm (it wiggles as he talks)"""
    m = mouth('valera', t)
    acts = all_cars(t, gone=True, berm=1.0, cat=True)

    def extra(big, v):
        L = Layer(v.wcam())
        x, y = CAR_V[0] - 46 * CU, CAR_V[1] - 6 * CU + 2 * m * math.sin(t * 20)
        F.ell(L, (x, y), 3.7 * CU, 1.9 * CU, F.VC['ushanka'], 0, F.VC['ushanka_hi'], F.VC['ushanka_sh'])
        F.cap(L, (x - 3.4 * CU, y + 1.2 * CU), (x + 3.4 * CU, y + 1.2 * CU), 0.9 * CU, 0.9 * CU, F.VC['ushanka_hi'], None, F.VC['ushanka'])
        F.dot(L, (x + 0.4 * CU, y + 0.6 * CU), (190, 160, 70), 0.35 * CU)
        F.ell(L, (x + 6 * CU, y + 4.5 * CU), 12 * CU, 4 * CU, VW.SNOW[0], 0, VW.SNOW[1], VW.SNOW[2])
        F.outline(L); CH = Chars(); CH.add(L); CH.comp(big, light(v))
    return frame(acts, CAR_V[0] - 175, 545, 2.1, t, par=(-8 + 6 * u, 0), dof_k=30, fx_=fx_snow(t, extra=extra))


def r_zina2(t, u): return r_zina(t, u + 1.0, 'zina', 3.2)


def r_cat_btn(t, u):
    """the button: the cat on the summit of the berm, straight into the camera"""
    x, y, un = 560.0, 1040.0, CU * 3.0
    acts = [Act(lambda CH, v: VW.snow_wall(CH, v.cam(x, y, un), h=1.0, w=80), x, y, 0.96),
            cat_act(x + 6 * un, y - 43.0 * un, un * 0.42, t, 'sit', near=0.97, base=0.6)]
    return frame(acts, 560, 300, 1.4, t, par=(8 - 6 * u, 0), dof_k=42, focus=0.97)


SHOT = dict(hook=r_hook, cat_drift=r_cat_drift, v_spade=r_v_spade, zina=r_zina, v_white=r_v_white, dig=r_dig, cat_yes=r_cat_yes,
            hug=r_hug, gena=r_gena, drive=r_drive, v_where=r_v_where, cat_under=r_cat_under, grader=r_grader, lyuba=r_lyuba,
            v_hat=r_v_hat, zina2=r_zina2, cat_btn=r_cat_btn, loop=lambda t, u: r_hook(t, u, True))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


def clock_sticker(u):
    m = int(lerp(5, 45, sm(u / 3.9)))
    return O.sticker(f'08:05 → 08:{m:02d}', fg=(255, 236, 120), size=60)


SHOW = K.Show(EPI, 1, ['ГДЕ МАШИНА?!'], hook_t=(0.06, 2.7), hook_y=150,
              stickers=[(O.sticker('ЭТО НЕ ТВОЯ!', fg=(255, 120, 110), size=78), TL.TWIST + 0.1, T0['drive'] + 0.4, 540, 470),
                        (O.sticker('40 МИНУТ → 4 СЕКУНДЫ', fg=(255, 236, 120), size=54), T0['grader'] + 0.9, T0['lyuba'] + 1.2, 540, 1180),
                        (O.sticker('СИНЯЯ!', fg=(120, 190, 255), size=64), T0['cat_under'] + 0.6, T0['grader'], 540, 1120)],
              flashes=[TL.TWIST, T0['grader'] + 1.1], mosaics=[T0['dig'], T0['loop']],
              cap_y={'v_hat': 820, 'hook': 1520, 'v_white': 1520, 'v_where': 1520, 'zina': 1420, 'lyuba': 1420, 'zina2': 1420, 'cat_btn': 1480,
                     'cat_drift': 1480, 'cat_yes': 1480, 'cat_under': 1480}, cap_default=1380)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • СЕЗОН 3')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = SHOT[s['name']](t, t - s['t0'])
    SHOW.apply(big, t, s['name'])
    if s['name'] == 'dig':
        O.draw_sticker(big, clock_sticker(t - s['t0']), t, s['t0'] + 0.1, s['t1'], 540, 330)
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
