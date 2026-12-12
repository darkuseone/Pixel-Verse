"""3D-скетч 11 «ГИРЛЯНДА НЕ ГОРИТ!» (Валера и кот 3D, неделя 2, серия 6, 12.12.2026). Valera's khrushchyovka living room, 30 December.
Valera with a tangled garland: «Опять не горит! Каждый год!» — the cat on the sofa: «Одна лампочка — и вся цепь.» — «Двадцать лет в армии!
Найду — и обезврежу!» — he counts bulbs «Первая… сорок седьмая… сто двенадцатая…» while the garland snakes over to the cat — Gena comes in
with a fir tree: «Николаич, я ёлку принёс!» — «Последняя! Включаю!» TWIST: the garland lights up — all of it wound round the cat, a star
between his ears. — «Николаич… а ёлку куда?» — «Отставить ёлку. Ёлка у нас — есть.» — the glowing cat: «Подарки — под меня. Колбасой.» CUT."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import stage as ST
import r3d as R
import overlays as O
from scene import sm, lerp
from episode import Episode
from props import folk as F
from props import vikit as K
from props import vik3d as V
import set as S
import timeline as TL

V.MID = 0.85
V.comic()

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ДАЛЬШЕ: 31 ДЕКАБРЯ'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'angry'), ('cat', 0, 'annoyed'), ('valera', 0, 'proud'), ('count', 0, 'tired'),
                                         ('gena', 0, 'tired'), ('plug', 0, 'joy'), ('twist', 0, 'stunned'), ('gena2', 0, 'stunned'),
                                         ('valera2', 0, 'command')]})
ROOM = S.build()
VP = (-0.1, 0.0, -1.1)
CATP = S.CATP
GP_DOOR = (-1.85, 0.0, 0.95)
GP_IN = (-1.35, 0.0, 0.15)
BULBS = [(236, 50, 60), (250, 210, 60), (70, 200, 90), (70, 140, 250), (240, 120, 220)]


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


# ------------------------------------------------------------------ the garland
def tangle2d(L_, h):
    """the tangled garland ball in a hand (unit coords, +y down)"""
    hx, hy = h
    for k in range(9):
        a = k * 0.7
        F.cap(L_, (hx + 1.6 * math.cos(a), hy - 0.4 + 1.3 * math.sin(a)), (hx + 1.6 * math.cos(a + 2.3), hy - 0.4 + 1.3 * math.sin(a + 2.3)),
              0.12, 0.12, (40, 90, 50))
    for k in range(8):
        a = k * 0.8 + 0.3
        F.ell(L_, (hx + 1.4 * math.cos(a), hy - 0.4 + 1.1 * math.sin(a)), 0.3, 0.38, tuple(int(c * 0.55) for c in BULBS[k % 5]))
    F.cap(L_, (hx + 1.2, hy + 0.6), (hx + 2.2, hy + 3.4), 0.12, 0.12, (40, 90, 50))                    # the plug cord
    F.ell(L_, (hx + 2.3, hy + 3.7), 0.4, 0.35, (230, 230, 226))


_GLOW = {}


def _paint(big, ops, lit, dark=0.0):
    """ops: list of ('w', pts) wires / ('b', (x, y), r, col) bulbs / ('s', (x, y), r) star — drawn over the frame; lit bulbs glow"""
    im = Image.fromarray(big)
    if dark: im = Image.fromarray((np.asarray(im).astype(np.float32) * (1 - dark)).astype(np.uint8))
    d = ImageDraw.Draw(im)
    gl = Image.new('RGB', im.size, (0, 0, 0)) if lit else None
    gd = ImageDraw.Draw(gl) if lit else None
    for op in ops:
        if op[0] == 'w':
            d.line(op[1], fill=(20, 40, 24), width=9); d.line(op[1], fill=(50, 110, 60), width=5)
        elif op[0] == 'b':
            (x, y), r, c = op[1], op[2], op[3]
            cc = c if lit else tuple(int(v * 0.5) for v in c)
            d.ellipse([x - r, y - r * 1.3, x + r, y + r * 1.3], fill=cc, outline=(20, 20, 24), width=3)
            if lit:
                d.ellipse([x - r * 0.45, y - r * 0.8, x + r * 0.1, y - r * 0.2], fill=(255, 255, 240))
                gd.ellipse([x - r * 3.2, y - r * 3.2, x + r * 3.2, y + r * 3.2], fill=c)
        elif op[0] == 's':
            (x, y), r = op[1], op[2]
            pts = [(x + (r if i % 2 == 0 else r * 0.45) * math.sin(i * math.pi / 5), y - (r if i % 2 == 0 else r * 0.45) * math.cos(i * math.pi / 5))
                   for i in range(10)]
            d.polygon(pts, fill=(255, 220, 60) if lit else (150, 120, 40), outline=(30, 24, 20))
            if lit: gd.ellipse([x - r * 1.5, y - r * 1.5, x + r * 1.5, y + r * 1.5], fill=(200, 170, 70))
    a = np.asarray(im).astype(np.float32)
    if lit:
        g = np.asarray(gl.filter(ImageFilter.GaussianBlur(28))).astype(np.float32)
        a = np.minimum(255, a + g * 0.9)
    big[:] = a.astype(np.uint8)


def cat_garland(c2, loops=5, t=0.0, phase=0.0):
    """screen-space ops for the garland wound round the cat on the sofa (front halves of the loops) + the star between the ears"""
    base = V.project(c2, CATP)
    top = V.project(c2, (CATP[0], CATP[1] + 0.5, CATP[2]))
    hpx = base[1] - top[1]
    cx = base[0]
    r = hpx * 0.32
    ops = []
    for i in range(loops):
        h = 0.05 + i * 0.05
        y = base[1] - hpx * h / 0.5
        rr = r * (1.0 - 0.15 * abs(i - 1.5) / 1.5) * (0.7 if i >= 4 else 1.0)
        pts = [(cx + rr * math.cos(a), y + rr * 0.28 * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 14)]
        ops.append(('w', pts))
        for j, a in enumerate(np.linspace(0.35, math.pi - 0.35, 5)):
            ops.append(('b', (cx + rr * math.cos(a), y + rr * 0.28 * math.sin(a) + 6), max(5, hpx * 0.022), BULBS[(i * 2 + j) % 5]))
    if loops >= 5:
        sy = base[1] - hpx * 1.06
        ops.append(('s', (cx, sy), max(10, hpx * 0.09)))
    return ops


def strand(c2, a_world, b_world, n=9):
    """a sagging garland strand between two world points (screen-space ops)"""
    a = V.project(c2, a_world); b = V.project(c2, b_world)
    L_ = math.dist(a, b)
    pts = [(lerp(a[0], b[0], u), lerp(a[1], b[1], u) + 0.18 * L_ * math.sin(math.pi * u)) for u in np.linspace(0, 1, 18)]
    ops = [('w', pts)]
    for k, u in enumerate(np.linspace(0.08, 0.92, n)):
        ops.append(('b', (lerp(a[0], b[0], u), lerp(a[1], b[1], u) + 0.18 * L_ * math.sin(math.pi * u) + 6), max(5, L_ * 0.012), BULBS[k % 5]))
    return ops


# ------------------------------------------------------------------ heroes
def valera(t, pos=VP, pose='stand', flip=False, tangle=True, **kw):
    if tangle: kw.setdefault('prop_n', tangle2d)
    return KIT.valera(t, pos, pose, flip=flip, base=(0.6, 0.0), outfit='home', **kw)


def cat(t, pos=CATP, **kw):
    return KIT.cat(t, pos, pose='sit', **kw)


OFF_DOOR, OFF_IN = (0.15, 0.4), (-0.22, 0.36)          # the fir beside Gena, on his near-arm side (screen left)


def gena(t, c2, pos, off, expr='happy'):
    dx, dy = R.aim(c2, dict(pos=pos, ppm=V.PPM, mid=V.MID), (pos[0] + off[0], 1.0, pos[2] + off[1]))
    return KIT.gena(t, pos, expr=expr, hand_n=F.H(dx, dy))


def fir(pos, off):
    return S.fir(pos[0] + off[0], pos[2] + off[1])


# ------------------------------------------------------------------ frame
def shot(cam, t, spr, dyn=(), garl=None, lit=False, dark=0.0, **kw):
    ex = None
    if garl is not None:
        ex = lambda big, zb, c2: _paint(big, garl(c2), lit, dark)
    return KIT.shot(ROOM, cam, t, spr, dyn=list(dyn), warm=0.1, sat=1.3, dust=False, extra=ex, **kw)


# ------------------------------------------------------------------ shots
def r_hook(t, u):
    """«Опять не горит! Каждый год!» — Valera with the tangled garland ball"""
    tg = (-0.1, 1.45, VP[2])
    keys = [KV(0.0, (0.15, 1.5, 0.55), tg, 2.7), KV(2.5, (0.12, 1.5, 0.3), tg, 2.2)]
    cam = R.cine(keys, u, hand=0.01, seed=1)
    return shot(cam, t, [valera(t, VP, 'hold')], focus=V.dist(cam, tg), dof=0.3)


def r_cat(t, u):
    """«Одна лампочка — и вся цепь.» — the cat on the sofa, under the wall rug"""
    tg = (CATP[0], 0.72, CATP[2])
    keys = [KV(0.0, (0.75, 0.95, -0.75), tg, 1.45), KV(2.7, (0.78, 0.92, -0.9), tg, 1.25)]
    cam = R.cine(keys, u, hand=0.004, seed=2)
    return shot(cam, t, [cat(t)], focus=V.dist(cam, tg), dof=0.45)


def r_valera(t, u):
    """«Двадцать лет в армии! Найду — и обезврежу!» — chest out"""
    tg = (-0.1, 1.45, VP[2])
    keys = [KV(0.0, (-0.75, 1.5, 0.45), tg, 2.9), KV(3.6, (-0.68, 1.5, 0.25), tg, 2.5)]
    cam = R.cine(keys, u, hand=0.008, seed=3)
    return shot(cam, t, [valera(t, VP, 'proud')], focus=V.dist(cam, tg), dof=0.3)


def r_count(t, u):
    """«Первая… сорок седьмая… сто двенадцатая…» — pan from the counting Valera along the strand to the cat getting wound in it"""
    keys = [KV(0.0, (0.25, 1.35, 0.45), (-0.05, 1.25, VP[2]), 2.8), KV(3.5, (0.55, 1.1, 0.15), (0.6, 0.85, -1.8), 2.6)]
    cam = R.cine(keys, u, hand=0.006, seed=4)
    loops = 1 + int(min(3, u / 0.9))
    return shot(cam, t, [valera(t, VP, 'hold'), cat(t)],
                garl=lambda c2: strand(c2, (VP[0] + 0.32, 1.0, VP[2] + 0.1), (CATP[0] - 0.1, CATP[1] + 0.1, CATP[2] + 0.1)) +
                cat_garland(c2, loops, t))


def r_gena(t, u):
    """«Николаич, я ёлку принёс!» — Gena in the doorway with a real fir tree"""
    tg = (GP_DOOR[0] + 0.2, 1.25, GP_DOOR[2])
    keys = [KV(0.0, (0.55, 1.45, 0.15), tg, 2.9), KV(2.4, (0.45, 1.45, 0.25), tg, 2.5)]
    cam = R.cine(keys, u, hand=0.008, seed=5)
    return shot(cam, t, lambda c2: [gena(t, c2, GP_DOOR, OFF_DOOR)], dyn=[fir(GP_DOOR, OFF_DOOR)], focus=V.dist(cam, tg), dof=0.3)


def r_plug(t, u):
    """«Последняя! Включаю!» — the last bulb screwed in, the plug goes into the socket"""
    tg = (-0.1, 1.5, VP[2])
    keys = [KV(0.0, (0.25, 1.55, 0.0), tg, 2.0), KV(2.3, (0.22, 1.55, -0.15), tg, 1.75)]
    cam = R.cine(keys, u, hand=0.006, seed=6)
    return shot(cam, t, [valera(t, VP, 'hold')], focus=V.dist(cam, tg), dof=0.35)


def r_twist(t, u):
    """TWIST: click — the garland lights up: all of it on the cat, a star between the ears; the room dims round him"""
    tg = (0.9, 0.78, -2.0)
    keys = [KV(0.0, (1.0, 1.2, 0.35), tg, 2.4), KV(1.8, (0.95, 1.0, -0.45), tg, 1.55)]
    cam = R.cine(keys, u, hand=0.006, seed=7)
    lit = u > 0.15 or (0.08 < u < 0.11)
    return shot(cam, t, [valera(t, VP, 'shrug', tangle=False), cat(t)], garl=lambda c2: cat_garland(c2, 5, t), lit=lit,
                dark=0.35 if lit else 0.55)


def r_gena2(t, u):
    """«Николаич… а ёлку куда?» — Gena in the room with his fir, lit by the cat's glow"""
    tg = (GP_IN[0] + 0.2, 1.3, GP_IN[2])
    keys = [KV(0.0, (0.5, 1.45, 1.2), tg, 2.6), KV(3.3, (0.4, 1.45, 1.05), tg, 2.3)]
    cam = R.cine(keys, u, hand=0.006, seed=8)
    return shot(cam, t, lambda c2: [gena(t, c2, GP_IN, OFF_IN, expr='shock')], dyn=[fir(GP_IN, OFF_IN)], focus=V.dist(cam, tg), dof=0.3,
                garl=lambda c2: [], lit=False, dark=0.2)


def r_valera2(t, u):
    """«Отставить ёлку. Ёлка у нас — есть.» — Valera points at the glowing cat"""
    tg = (0.4, 1.1, -1.6)
    keys = [KV(0.0, (0.2, 1.4, 0.65), tg, 3.1), KV(3.2, (0.22, 1.38, 0.45), tg, 2.8)]
    cam = R.cine(keys, u, hand=0.006, seed=9)
    P = dict(F.VPOSE['point'])
    return shot(cam, t, [valera(t, VP, P, tangle=False), cat(t)], garl=lambda c2: cat_garland(c2, 5, t), lit=True, dark=0.3)


def r_button(t, u):
    """«Подарки — под меня. Колбасой.» — the glowing cat, to camera"""
    tg = (CATP[0], 0.75, CATP[2])
    keys = [KV(0.0, (0.9, 0.85, -0.95), tg, 1.35), KV(3.3, (0.9, 0.83, -1.1), tg, 1.15)]
    cam = R.cine(keys, u, hand=0.004, seed=10)
    return shot(cam, t, [cat(t)], garl=lambda c2: cat_garland(c2, 5, t), lit=True, dark=0.3, focus=V.dist(cam, tg), dof=0.45)


SHOT = dict(hook=r_hook, cat=r_cat, valera=r_valera, count=r_count, gena=r_gena, plug=r_plug, twist=r_twist, gena2=r_gena2,
            valera2=r_valera2, button=r_button)


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 6, ['ГИРЛЯНДА', 'НЕ ГОРИТ!'], hook_t=(0.06, 2.0), hook_y=150,
              stickers=[(O.sticker('ОДНА ЛАМПОЧКА', fg=(255, 236, 120), size=76), T0['cat'] + 0.6, T0['valera'], 540, 380),
                        (O.sticker('112 ИЗ 300', fg=(140, 230, 140), size=84), T0['count'] + 1.8, T0['gena'], 540, 380),
                        (O.sticker('ГОРИТ!', fg=(255, 220, 90), size=96), T0['twist'] + 0.5, T0['gena2'], 540, 380)],
              flashes=[TL.TWIST + 0.1], mosaics=[T0['count'], T0['gena2']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
