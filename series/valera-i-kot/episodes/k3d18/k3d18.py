"""3D-скетч 18 «ПРОСПАЛИ?!» (Валера и кот 3D, предновогодний разовый, 22.12.2026). Three.js world, v2 post chain.
Morning, the feast untouched: «Проспали! Новый год проспали!» — the cat: «Прилёг на пять минут. В девять вечера.» — «Ничего не съедено!
Подъём!» with a pot and a ladle — the landing: «С Новым годом!», Zina: «Батюшки! И я проспала!», Gena: «Николаич, и я!» — «Догоняем!
Три! Два! Один! Ура-а!», confetti, the table is swept clean — TWIST: the cat under the calendar «Сегодня тридцатое.» — «Как тридцатое?!
Мы же всё съели!» — «Отставить панику! Это была репетиция!» — the cat by the empty bowl: «Салат репетицию не пережил.» CUT."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import math
import numpy as np
import gl3d
gl3d.enable(hi=2)
import stage as ST
import r3d as R
import overlays as O
from episode import Episode
from props import folk as F
from props import vikit as K
from props import vik3d as V
import w3kit as W
import set as S
import timeline as TL

ZOOM = 1.5


def KV(t, p, g, v, z=None): return W.KV(t, p, g, v * (ZOOM if z is None else z))


V.MID = 0.85
V.BW, V.FEET = 1200, (600.0, 1340.0)      # a wider bake: the pot in the outstretched hand is not cut by the canvas
V.comic()
R.SPRITE_Z = True
CUTS, NAMES = TL.CUTS, TL.NAMES

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='С НАСТУПАЮЩИМ!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'panic'), ('full', 0, 'shock'), ('pot', 0, 'command'), ('landing', 0, 'shout'),
                                         ('count', 0, 'joy'), ('hooray', 0, 'joy'), ('cal', 0, 'stunned'), ('calm', 0, 'command'),
                                         ('drill', 0, 'proud'), ('button', 0, 'defeated')]})
ROOM = S.build()
POST = W.Post(KIT)
cine = POST.cine
VS, CATC = S.VS, S.CATC
Y = S.TABLE[4]
ZP, VP, GP = (0.4, 0.0, -S.ROW - 0.05), (1.08, 0.0, -S.ROW + 0.05), (1.88, 0.0, -S.ROW - 0.05)      # behind the table


# ------------------------------------------------------------------ props
def pot2d(L_, h):
    """a red enamel pot held upside down by its rim"""
    hx, hy = h
    F.cap(L_, (hx - 1.3, hy - 0.9), (hx + 1.3, hy - 0.9), 1.35, 1.35, (206, 44, 48), (240, 90, 86), (150, 26, 34))
    F.cap(L_, (hx - 1.9, hy + 0.35), (hx + 1.9, hy + 0.35), 0.24, 0.24, (240, 236, 226))
    for k in (-0.9, 0.1, 1.1): F.cap(L_, (hx + k, hy - 1.0), (hx + k, hy - 1.0), 0.28, 0.28, (250, 240, 220))
    for s in (-1, 1): F.cap(L_, (hx + s * 2.7, hy - 0.7), (hx + s * 2.9, hy - 0.7), 0.3, 0.3, (40, 36, 40))


def ladle2d(L_, h):
    hx, hy = h
    F.cap(L_, (hx - 1.4, hy - 0.6), (hx + 2.0, hy + 0.7), 0.2, 0.18, (196, 200, 210))
    F.cap(L_, (hx + 2.3, hy + 0.75), (hx + 2.7, hy + 0.9), 0.75, 0.75, (210, 214, 224), (246, 248, 255), (150, 156, 170))


def glass2d(L_, h):
    hx, hy = h
    F.cap(L_, (hx, hy), (hx, hy - 0.9), 0.1, 0.1, (220, 234, 246))
    F.cap(L_, (hx, hy - 1.4), (hx, hy - 2.7), 0.45, 0.62, (250, 220, 110), (255, 244, 180), (220, 180, 70))
    F.cap(L_, (hx - 0.45, hy - 2.95), (hx + 0.45, hy - 2.95), 0.18, 0.18, (255, 252, 236))


def spoon2d(L_, h, load=True):
    hx, hy = h
    F.cap(L_, (hx, hy + 0.3), (hx + 0.5, hy - 1.6), 0.15, 0.15, (200, 204, 214))
    F.cap(L_, (hx + 0.55, hy - 2.0), (hx + 0.6, hy - 2.3), 0.42, 0.46, (214, 218, 228))
    if load:
        F.cap(L_, (hx + 0.5, hy - 2.5), (hx + 0.7, hy - 2.5), 0.4, 0.4, (242, 228, 172))
        F.cap(L_, (hx + 0.8, hy - 2.7), (hx + 0.8, hy - 2.7), 0.15, 0.15, (96, 176, 70))


def tinted(sp, c=(1.0, 0.98, 0.95)):
    sp['tint'] = c; sp['side'] = None
    return sp


def valera(t, pos, pose='stand', **kw):
    kw.setdefault('base', (0.6, 0.0))
    return tinted(KIT.valera(t, pos, pose, outfit='home', **kw), (1.0, 0.98, 0.96))


def vbang(t, pos, **kw):
    """Valera marching with the pot in the far hand, the ladle hitting it"""
    b = abs(math.sin(t * 2 * math.pi * 2.4))
    s = math.sin(t * 2 * math.pi * 1.7)
    P = dict(F.VPOSE['stand']); P['nleg'] = (0.3 * s, 0.6 * max(0, -s)); P['fleg'] = (-0.3 * s, 0.6 * max(0, s))
    kw.update(hand_f=F.H(7.6, 16.6), hand_n=F.H(6.2 - 0.8 * b, 21.0 + 2.4 * b),
              prop_n=lambda L_, h: (pot2d(L_, F.H(9.4, 16.4)), ladle2d(L_, h)))
    return valera(t, (pos[0], pos[1] + 0.03 * abs(s), pos[2]), P, **kw)


def spoonk(t, ph):
    """0 at the plate … 1 at the mouth, fast"""
    return 0.5 - 0.5 * math.cos((t * 3.4 + ph) * 2 * math.pi)


def zina(t, pos, expr='joy', what=None, flip=False, **kw):
    if what == 'glass': kw.update(hand_n=F.H(3.8, 17.6 + 0.4 * math.sin(t * 9)), prop_n=glass2d)
    if what == 'spoon': kw.update(hand_n=F.H(3.6, 12.4 + 5.4 * spoonk(t, 0.0)), prop_n=lambda L_, h: spoon2d(L_, h))
    if what == 'spoon0': kw.update(hand_n=F.H(3.8, 14.5), prop_n=lambda L_, h: spoon2d(L_, h, False))
    return tinted(KIT.zina(t, pos, expr=expr, pose='stand', flip=flip, **kw), (1.0, 0.97, 0.94))


def gena(t, pos, expr='happy', pose='stand', what=None, flip=False, **kw):
    if what == 'glass': kw.update(hand_n=F.H(3.2, 24.6 + 0.4 * math.sin(t * 9 + 1)), prop_n=glass2d)
    if what == 'spoon': kw.update(hand_n=F.H(3.4 - 0.4 * spoonk(t, 0.35), 14.0 + 6.0 * spoonk(t, 0.35)), prop_n=lambda L_, h: spoon2d(L_, h))
    if what == 'spoon0': kw.update(hand_n=F.H(3.4, 16.0), prop_n=lambda L_, h: spoon2d(L_, h, False))
    return tinted(KIT.gena(t, pos, F.VPOSE[pose], flip=flip, expr=expr, hat=False, **kw))


def vfeast(t, what='glass', **kw):
    if what == 'glass': kw.update(hand_n=F.H(6.2, 24.8 + 0.5 * math.sin(t * 9 + 2)), prop_n=glass2d)
    if what == 'spoon': kw.update(hand_n=F.H(4.8 - 1.4 * spoonk(t, 0.6), 14.0 + 6.4 * spoonk(t, 0.6)), prop_n=lambda L_, h: spoon2d(L_, h))
    if what == 'spoon0': kw.update(hand_n=F.H(4.8, 16.4), prop_n=lambda L_, h: spoon2d(L_, h, False))
    return valera(t, VP, 'stand', **kw)


def cat(t, pos=CATC, **kw):
    return tinted(KIT.cat(t, pos, pose='sit', **kw), (1.0, 0.97, 0.92))


# ------------------------------------------------------------------ confetti (3D points drawn over the frame)
_rng = np.random.default_rng(11)
_CF = [(_rng.uniform(-0.3, 2.3), _rng.uniform(-1.9, -0.1), _rng.uniform(0.0, 1.0), _rng.uniform(0, 6.28), _rng.integers(0, 6)) for _ in range(150)]
_CC = [(255, 70, 90), (255, 220, 70), (90, 220, 120), (80, 170, 255), (255, 130, 220), (255, 255, 255)]


def confetti(since, fade=1.0):
    def ex(big, zb, c2):
        H, W_ = big.shape[:2]
        for i, (x, z, a, ph, c) in enumerate(_CF):
            if i > fade * len(_CF): break
            up = 1.0 + 1.5 * min(1.0, since / 0.22)
            y = up - max(0.0, since - 0.1 - 0.25 * a) * (0.55 + 0.35 * a) + 0.12 * a
            if y < 0.05: continue
            p = (x + 0.05 * math.sin(since * 5 + ph), y, z)
            Pz = float(c2.view(np.array(p, np.float32))[2])
            if Pz < 0.35: continue
            sx, sy = V.project(c2, p)
            w = 13.0 / Pz * 1.25; h = w * (0.35 + 0.65 * abs(math.sin(since * 9 + ph)))
            x0, x1, y0, y1 = int(sx - w), int(sx + w), int(sy - h), int(sy + h)
            if x1 < 0 or y1 < 0 or x0 >= W_ or y0 >= H: continue
            big[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = _CC[c]
    return ex


def shot(cam, t, spr, full=True, d27=0.0, d28=0.0, land=False, **kw):
    dyn = [S.door(S.D27, d27), S.door(S.D28, d28)] if land else [S.rug_dyn(0.0), S.feast(full)]
    return POST.shot(ROOM, cam, t, spr, look=kw.pop('look', 'day'), dyn=dyn, sat=1.17, **kw)


# ------------------------------------------------------------------ shots
def r_hook(t, u):
    """«Проспали!» — Valera bolts upright on the sofa, panic, push in over the untouched feast"""
    tg = (VS[0], 1.2, VS[2])
    cam = cine([KV(0.0, (VS[0] + 0.12, 1.3, VS[2] + 1.75), tg, 1.35), KV(1.25, (VS[0] + 0.05, 1.28, VS[2] + 1.45), tg, 1.12)], u, hand=0.014, seed=1)
    P = dict(F.VPOSE['sit']); P['n'] = (8.6, 23.6); P['f'] = (-6.0, 24.4); P['bn'] = 1; P['bf'] = -1             # hands to the head
    v = valera(t, VS, P)
    return shot(cam, t, [v], whip=V.whip_in(u, 0.08))


def r_feast(t, u):
    """«Новый год проспали!» — crane back: the banner, the fir, the laid table, the cat; the calendar hangs in plain sight"""
    cam = cine([KV(0.0, (1.3, 1.45, 1.0), (0.85, 1.15, -1.6), 2.3), KV(1.37, (0.35, 1.7, 1.7), (0.3, 1.1, -1.6), 2.75)], u, hand=0.008, seed=2)
    return shot(cam, t, [valera(t, VS, dict(F.VPOSE['sit'], n=(5.8, 25.2))), cat(t)], whip=V.whip_in(u, 0.12))


def r_cat(t, u):
    """«Прилёг на пять минут. В девять вечера.» — the cat on its chair, deadpan"""
    tg = (CATC[0] + 0.02, 0.64, CATC[2])
    cam = cine([KV(0.0, (CATC[0] - 0.25, 0.85, CATC[2] + 1.45), tg, 0.76), KV(2.7, (CATC[0] - 0.02, 0.8, CATC[2] + 1.2), tg, 0.66)], u, hand=0.004, seed=3)
    return shot(cam, t, [cat(t)], focus=V.dist(cam, tg), dof=0.5, whip=V.whip_in(u, 0.1))


def r_full(t, u):
    """«Ничего не съедено!» — glide low along the untouched feast, Valera's horrified face over it"""
    cam = cine([KV(0.0, (0.35, 1.05, 0.25), (0.75, 0.95, -1.2), 1.5), KV(1.45, (1.5, 1.0, 0.2), (1.05, 1.0, -1.3), 1.5)], u, hand=0.006, seed=4)
    return shot(cam, t, [valera(t, VP, 'shrug')], whip=V.whip_in(u, 0.12))


def r_pot(t, u):
    """«Подъём!» — the pot and the ladle, clang at the lens"""
    p = (1.1, 0.0, -0.1)
    tg = (p[0] + 0.26, 1.35, p[2])
    cam = cine([KV(0.0, (p[0] + 0.55, 1.35, p[2] + 2.1), tg, 1.4), KV(0.75, (p[0] + 0.45, 1.35, p[2] + 1.8), tg, 1.2)], u, hand=0.02, seed=5)
    return shot(cam, t, [vbang(t, p)], whip=V.whip_in(u, 0.1))


def r_landing(t, u):
    """«С Новым годом!» — the landing, Valera marches past the doors 27 and 28 banging"""
    x = 10.95 + 0.75 * u
    tg = (x + 0.45, 1.15, -1.5)
    cam = cine([KV(0.0, (12.9, 1.0, 1.25), (11.7, 1.15, -1.5), 2.2), KV(1.68, (12.5, 1.25, 1.05), (12.3, 1.2, -1.6), 2.1)], u, hand=0.014, seed=6)
    return shot(cam, t, [vbang(t, (x, 0.0, -1.15))], land=True, whip=V.whip_in(u, 0.12))


def r_zina(t, u):
    """«Батюшки! И я проспала!» — the door 27 swings open: Zina, hands up; Valera and the pot at the right edge"""
    tg = (11.8, 1.2, -2.7)
    cam = cine([KV(0.0, (11.25, 1.4, -0.15), tg, 1.75), KV(2.18, (11.45, 1.4, -0.5), tg, 1.55)], u, hand=0.01, seed=7)
    ang = -86 * min(1.0, u / 0.2)
    sp = zina(t, S.ZD, 'shock', hand_n=F.H(4.2, 19.5 + 0.6 * math.sin(t * 16)))
    return shot(cam, t, [sp, vbang(t, (12.72, 0.0, -1.8), flip=True)], land=True, d27=ang, whip=V.whip_in(u, 0.1))


def r_gena(t, u):
    """«Николаич, и я!» — the door 28: Gena in his vest, half awake"""
    tg = (S.GD[0], 1.3, S.GD[2])
    cam = cine([KV(0.0, (13.75, 1.45, -0.55), tg, 1.6), KV(1.76, (13.45, 1.42, -0.85), tg, 1.35)], u, hand=0.01, seed=8)
    ang = -86 * min(1.0, u / 0.18)
    return shot(cam, t, [gena(t, S.GD, 'shock' if u < 1.0 else 'shout', 'shrug')], land=True, d27=-86, d28=ang, whip=V.whip_in(u, 0.1))


def r_count(t, u):
    """«Догоняем! Три! Два! Один!» — three behind the table, glasses up, the camera swings along the feast"""
    tg = (1.1, 1.1, -1.35)
    cam = cine([KV(0.0, (0.1, 1.4, 1.1), tg, 2.05), KV(2.55, (1.15, 1.3, 0.85), tg, 1.8)], u, hand=0.008, seed=9)
    return shot(cam, t, [zina(t, ZP, 'joy', 'glass'), vfeast(t), gena(t, GP, 'joy', what='glass', flip=True)], whip=V.whip_in(u, 0.12))


def r_hooray(t, u):
    """«Ура-а!» — the cork, confetti, everybody jumps"""
    j = 0.07 * abs(math.sin(u * 9))
    tg = (1.1, 1.25, -1.35)
    cam = cine([KV(0.0, (1.1, 0.95, 0.75), tg, 1.85), KV(1.22, (0.95, 1.2, 1.15), tg, 2.15)], u, hand=0.016, seed=10)
    fl = max(0.0, 1 - u / 0.14) * 0.6
    spr = [zina(t, (ZP[0], j, ZP[2]), 'joy', 'glass'), valera(t, (VP[0], j * 1.3, VP[2]), 'shout'), gena(t, (GP[0], j * 0.8, GP[2]), 'joy', 'shout', flip=True)]
    return shot(cam, t, spr, flash=fl, extra=confetti(u))


def r_eat(t, u):
    """the feast is swept off the table in a second: spoons at full speed"""
    tg = (1.05, 0.95, -1.3)
    cam = cine([KV(0.0, (0.65, 1.3, 0.45), tg, 1.75), KV(0.9, (1.15, 1.2, 0.25), tg, 1.6)], u, hand=0.016, seed=11)
    fl = max(0.0, 1 - abs(u - 0.5) / 0.07) * 0.45
    spr = [zina(t, ZP, 'joy', 'spoon'), vfeast(t, 'spoon'), gena(t, GP, 'joy', what='spoon', flip=True)]
    return shot(cam, t, spr, full=u < 0.5, flash=fl, whip=V.whip_in(u, 0.1), extra=confetti(1.22 + u, 0.6))


def r_twist(t, u):
    """«Сегодня…» — the cat, unmoved, under the calendar"""
    tg = (CATC[0], 0.8, CATC[2])
    cam = cine([KV(0.0, (CATC[0] - 0.1, 0.85, CATC[2] + 1.4), tg, 0.72), KV(1.22, (CATC[0] - 0.05, 0.85, CATC[2] + 1.25), (CATC[0], 1.02, CATC[2]), 0.72)], u,
               hand=0.004, seed=12)
    return shot(cam, t, [cat(t)], full=False, focus=V.dist(cam, tg), dof=0.35, whip=V.whip_in(u, 0.1))


def r_cal(t, u):
    """«…тридцатое.» TWIST — crash up to the page «30 ДЕКАБРЯ»"""
    x, y, z = S.CAL
    k = min(1.0, u / 0.16)
    tg = (x, y - 0.02, z)
    cam = cine([KV(0.0, (x - 0.05, y - 0.1, z + 1.2), (x, y - 0.22, z), 0.62), KV(0.18, (x + 0.03, y, z + 0.8), tg, 0.4), KV(1.3, (x + 0.01, y, z + 0.7), tg, 0.34)],
               u, hand=0.003 + (0.02 if u < 0.3 else 0.0), seed=13)
    return shot(cam, t, [cat(t)], full=False, flash=max(0.0, 1 - abs(u - 0.06) / 0.1) * 0.6)


def r_stun(t, u):
    """silence: three frozen faces, spoons in the air, the last confetti"""
    tg = (1.1, 1.2, -1.35)
    cam = cine([KV(0.0, (1.05, 1.3, 0.55), tg, 1.75), KV(0.5, (1.08, 1.3, 0.35), tg, 1.6)], u, hand=0.003, seed=14)
    t2 = T0['stun']
    spr = [zina(t2, ZP, 'shock', 'spoon0'), vfeast(t2, 'spoon0', expr='stunned'), gena(t2, GP, 'shock', what='spoon0', flip=True)]
    return shot(cam, t, spr, full=False, extra=confetti(1.9 + u, 0.3))


def r_how(t, u):
    """«Как тридцатое?!» — Zina, close"""
    tg = (ZP[0] + 0.05, 1.3, ZP[2])
    cam = cine([KV(0.0, (ZP[0] + 0.55, 1.3, ZP[2] + 1.7), tg, 1.15), KV(1.3, (ZP[0] + 0.45, 1.32, ZP[2] + 1.45), tg, 0.98)], u, hand=0.008, seed=15)
    return shot(cam, t, [zina(t, ZP, 'shock', 'spoon0'), vfeast(t, 'spoon0', expr='stunned')], full=False, focus=V.dist(cam, tg), dof=0.25,
                whip=V.whip_in(u, 0.1))


def r_empty(t, u):
    """«Мы же всё съели!» — fly over the battlefield: the empty bowl, the peels, the bottles on their side"""
    cam = cine([KV(0.0, (0.55, 1.5, 0.05), (0.8, 0.66, -0.92), 0.82), KV(1.45, (1.7, 1.42, 0.0), (1.38, 0.66, -0.92), 0.82)], u, hand=0.005, seed=16)
    return shot(cam, t, [], full=False, whip=V.whip_in(u, 0.12))


def r_calm(t, u):
    """«Отставить панику!» — Valera, the officer's finger up, low angle"""
    p = (1.1, 0.0, -S.ROW)
    tg = (p[0] + 0.1, 1.4, p[2])
    cam = cine([KV(0.0, (p[0] - 0.5, 0.95, p[2] + 1.85), tg, 1.35), KV(1.55, (p[0] - 0.35, 1.0, p[2] + 1.6), tg, 1.15)], u, hand=0.008, seed=17)
    return shot(cam, t, [valera(t, p, dict(F.VPOSE['stand'], n=(6.8, 22.6 + 0.5 * math.sin(t * 12))))], full=False, focus=V.dist(cam, tg), dof=0.25, whip=V.whip_in(u, 0.1))


def r_drill(t, u):
    """«Это была репетиция!» — Valera takes the credit, Gena salutes with the spoon, Zina does not buy it"""
    tg = (1.1, 1.15, -1.35)
    cam = cine([KV(0.0, (1.9, 1.4, 0.95), tg, 1.95), KV(2.06, (0.75, 1.3, 0.85), tg, 1.75)], u, hand=0.007, seed=18)
    spr = [zina(t, ZP, 'angry'), valera(t, VP, 'proud'), gena(t, GP, 'happy', 'salute', flip=True)]
    return shot(cam, t, spr, full=False, whip=V.whip_in(u, 0.12))


CB = (1.4, Y, -0.86)


def r_button(t, u):
    """«Салат репетицию не пережил.» — the cat on the table by the empty bowl, to camera; three culprits behind"""
    tg = (1.18, Y + 0.33, -0.88)
    cam = cine([KV(0.0, (0.95, 1.15, 0.95), tg, 1.22), KV(2.75, (1.12, 1.05, 0.7), tg, 1.02)], u, hand=0.004, seed=19)
    spr = [cat(t, CB), zina(t, ZP, 'sad'), valera(t, (VP[0], 0.0, -1.5), 'stand', expr='defeated'), gena(t, GP, 'sad', flip=True)]
    return shot(cam, t, spr, full=False, focus=V.dist(cam, tg), dof=0.25, whip=V.whip_in(u, 0.12))


SHOT = {n: globals()['r_' + n] for n in T0}


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 1, ['ПРОСПАЛИ?!'], hook_t=(0.06, 2.55), hook_y=150,
              stickers=[(O.sticker('НЕТРОНУТО', fg=(255, 220, 90), size=64), T0['full'] + 0.25, T0['pot'], 540, 380),
                        (O.sticker('00:00!', fg=(140, 240, 140), size=80), T0['hooray'] + 0.1, T0['eat'], 540, 380),
                        (O.sticker('ВСЁ ПО ПЛАНУ', fg=(140, 210, 255), size=60), T0['drill'] + 0.5, T0['button'], 540, 380)],
              flashes=[T0['cal'] + 0.02], mosaics=[T0['landing'], T0['count']], cap_y={'cal': 1640}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
