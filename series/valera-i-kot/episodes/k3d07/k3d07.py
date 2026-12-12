"""3D-скетч 7 «ГДЕ МОЯ МАШИНА?!» (Валера и кот 3D, неделя 2, серия 2, 12.12.2026). The yard of a panel block after a snowfall,
every car is a snow mound. Valera waist-deep with a shovel: «Где моя машина?! Тут же стояла!» — the cat on a mound: «Под сугробом.
Как все.» — «Двадцать лет в армии! Окопы рыл — и тут откопаю!» (he digs out a red car and throws the snow over his left shoulder onto
the next mound) — Zina from her window: «Валера! Ты не ту копаешь!» — «Отставить! Красная — значит моя!» — «Есть! Откопал!»
TWIST: Semenych with the keys: «Валерий, благодарю! Выручили!» — he drives off. «А моя… где?» — the camera pulls back: Valera's own
«копейка» А 017 ВК is under the heap he threw himself, only the bumper sticks out. The cat: «Ты её закопал. Сам.» — the yard
tractor «КОММУНАЛЬЩИК» ploughs the path and pushes another wave onto the heap — the cat: «Весной откопаем.» CUT."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import math
import numpy as np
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
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: ПЕРЕДАЙТЕ ЗА ПРОЕЗД!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'panic'), ('dig', 0, 'proud'), ('order', 0, 'command'), ('done', 0, 'joy'),
                                         ('twist', 0, 'stunned'), ('drive', 0, 'stunned'), ('where', 0, 'sad'), ('dump', 0, 'panic'),
                                         ('button', 0, 'defeated')]})

DAY = S.build('day')
CF = S.CAR_F
VP = (-1.05, 0, CF + 0.8)                            # Valera digging, in front-left of Semenych's car
VP2 = (-1.3, 0, CF + 1.0)                           # stepped aside (twist / where)
VP3 = (0.35, 0, CF + 3.75)                           # jumped off the path (the tractor)
SP = (1.3, 0, CF + 0.55)                             # Semenych at the right front corner of his car
CAT = (S.XS['other'] + 0.05, S.car_cover(S.XS['other'] + 0.05, CF - 2.22, S.XS['other'], 2.0) - 0.02, CF - 2.22)
PILE_TOP = (S.XS['valera'] + 0.1, 2.45, CF - 1.9)
SNOW_C = (238, 242, 250)
WOOD = ((150, 100, 60), (190, 140, 90), (110, 70, 40))


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


def head(p, h=1.6):
    return (p[0], h, p[2])


# ------------------------------------------------------------------ progress of the work (time → dig / heap)
def dig_k(t):
    """how much of Semenych's car is dug out"""
    if t < T0['dig']: return 0.0
    if t < T0['order']: return 0.42 * (t - T0['dig']) / (T0['zina'] - T0['dig']) if t < T0['zina'] else 0.42
    if t < T0['done']: return 0.42 + 0.4 * sm((t - T0['order'] - 1.0) / (T0['done'] - T0['order'] - 1.0))
    return 1.0


def pile_k(t):
    """Valera's heap: grows with every throw; the tractor adds the last wave"""
    if t < T0['dig']: return 0.0
    if t < T0['dump']: return min(1.0, dig_k(t) * 1.05)
    return 1.0 + 0.35 * sm((t - T0['dump'] - 0.35) / 0.5)


def world(t, car=True, dz=0.0):
    out = [S.dyn_mound('semen', dig_k(t)), S.dyn_mound('valera', pile_k(t)), S.car('valera')]
    if car: out.append(S.car('semen', dz))
    return out


# ------------------------------------------------------------------ props in hand (unit coords, +y = down)
def shovel(ux, uy, back=10.5, front=4.0, snow=0.0):
    """a snow shovel along the unit direction (ux, uy) through the hand: the shaft goes `back` behind the hand, the aluminium blade
    starts `front` ahead of it; `snow` 0..1 = a lump on the blade"""
    def draw(L_, h):
        hx, hy = h
        a = (hx - ux * back, hy - uy * back); b = (hx + ux * front, hy + uy * front)
        F.cap(L_, a, b, 0.34, 0.34, *WOOD)
        nx, ny = -uy, ux
        F.cap(L_, (a[0] + nx * 0.9, a[1] + ny * 0.9), (a[0] - nx * 0.9, a[1] - ny * 0.9), 0.3, 0.3, (40, 40, 44))      # the T-grip
        q = [(b[0] + nx * 2.5, b[1] + ny * 2.5), (b[0] - nx * 2.5, b[1] - ny * 2.5),
             (b[0] - nx * 2.3 + ux * 4.2, b[1] - ny * 2.3 + uy * 4.2), (b[0] + nx * 2.3 + ux * 4.2, b[1] + ny * 2.3 + uy * 4.2)]
        F.poly(L_, q, (176, 186, 200))
        F.cap(L_, q[0], q[1], 0.28, 0.28, (130, 140, 156))
        F.cap(L_, q[2], q[3], 0.2, 0.2, (210, 216, 226))
        if snow > 0:
            F.ell(L_, (b[0] + ux * 2.3 - nx * 0.9 * 0, b[1] + uy * 2.3 - 1.0 * snow), 2.2, 1.3 * snow, SNOW_C, 0, (255, 255, 255), (200, 210, 230))
    return draw


def shovel_pose(P, snow=0.0):
    dx = P['n'][0] - P['f'][0]; dh = P['n'][1] - P['f'][1]
    l = math.hypot(dx, dh) + 1e-6
    return shovel(dx / l, -dh / l, snow=snow)


SCOOP = dict(n=(7.6, 7.2), f=(3.0, 11.6), bn=1, bf=1, nleg=(0.4, 0.0), fleg=(-0.35, 0.0))
LIFT = dict(n=(6.0, 15.0), f=(1.6, 16.4), bn=1, bf=1, nleg=(0.2, 0.0), fleg=(-0.2, 0.0))
THROW = dict(n=(-3.2, 21.0), f=(1.4, 16.0), bn=1, bf=-1, nleg=(0.1, 0.0), fleg=(-0.3, 0.0))
PERIOD = 1.35


def dig_pose(ph):
    if ph < 0.45: return F.vblend(THROW, SCOOP, sm(ph / 0.45))
    if ph < 0.7: return F.vblend(SCOOP, LIFT, sm((ph - 0.45) / 0.25))
    return F.vblend(LIFT, THROW, sm((ph - 0.7) / 0.3))


def valera_dig(t, pos, t_start, expr=None):
    ph = ((t - t_start) / PERIOD) % 1.0
    P = dig_pose(ph)
    snow = 1.0 if 0.42 < ph < 0.86 else 0.0
    return KIT.valera(t, pos, P, flip=False, base=(0.6, 0.0), outfit='street', prop_n=shovel_pose(P, snow), expr=expr)


def valera_shovel(t, pos, pose, flip=False, expr=None, hold='f', base=(0.6, 0.0)):
    """Valera holding the shovel upright in one hand (hold='f') or across both (hold='both')"""
    P = dict(F.VPOSE[pose]) if isinstance(pose, str) else dict(pose)
    if hold == 'both':
        return KIT.valera(t, pos, P, flip=flip, base=base, outfit='street', prop_n=shovel_pose(P), expr=expr)
    return KIT.valera(t, pos, P, flip=flip, base=base, outfit='street', prop_f=shovel(0.12, 0.99, back=9.0, front=7.0), expr=expr)


def keyring(L_, h):
    hx, hy = h
    F.ell(L_, (hx, hy + 0.9), 0.55, 0.55, (200, 200, 210))
    F.ell(L_, (hx, hy + 0.9), 0.3, 0.3, (60, 50, 50))
    sw = 0.4 * math.sin(ST.T_NOW[0] * 14)
    F.cap(L_, (hx + 0.2, hy + 1.3), (hx + 0.5 + sw, hy + 2.8), 0.22, 0.16, (220, 190, 90))
    F.cap(L_, (hx - 0.2, hy + 1.3), (hx - 0.6 + sw, hy + 2.5), 0.22, 0.16, (196, 200, 210))
    F.ell(L_, (hx - 0.8 + sw, hy + 3.0), 0.5, 0.7, (30, 30, 34))                       # the fob


# ------------------------------------------------------------------ screen-space effects
def snowfall(big, t, n=110, seed=11, speed=140.0, a=0.9):
    H_, W_ = big.shape[:2]
    rng = np.random.default_rng(seed)
    x0 = rng.uniform(0, W_, n); y0 = rng.uniform(0, H_, n); s = rng.choice([3, 4, 6, 8], n, p=[0.35, 0.3, 0.25, 0.1])
    sp = speed * (0.6 + s / 8.0)
    for i in range(n):
        y = (y0[i] + sp[i] * t) % H_
        x = (x0[i] + 25 * math.sin(t * 1.3 + i) + 30 * t) % W_
        r = int(s[i]); xi, yi = int(x), int(y)
        if r >= 6:
            big[max(0, yi - r // 2 - 2):yi + r // 2 + 2, max(0, xi - r // 2 - 2):xi + r // 2 + 2] = (34, 40, 60)
        big[max(0, yi - r // 2):yi + r // 2, max(0, xi - r // 2):xi + r // 2] = (250, 252, 255)


def clumps(big, c2, t, src, dst, t_throw, life=0.55, n=5, seed=0, size=0.13):
    """snow clumps flying in an arc from src to dst after the throw at t_throw; a whump-burst at dst"""
    u = (t - t_throw) / life
    if u < 0 or u > 1.35: return
    rng = np.random.default_rng(seed)
    for i in range(n):
        o = rng.normal(0, 0.18, 3)
        uu = min(1.0, u * (0.85 + 0.3 * rng.random()))
        p = [src[j] + (dst[j] + o[j] - src[j]) * uu for j in range(3)]
        p[1] += 1.1 * math.sin(math.pi * uu)
        if u > 1.0: p[1] -= 0.15 * (u - 1.0)
        x, y = V.project(c2, p)
        dd = max(0.3, math.dist((float(c2.pos[0]), float(c2.pos[1]), float(c2.pos[2])), p))
        r = max(4, int(c2.f / dd * size * (0.6 + 0.6 * rng.random()) * (1.0 if u < 1.0 else max(0.0, 1.35 - u) / 0.35)))
        H_, W_ = big.shape[:2]
        yy, xx = np.ogrid[max(0, int(y) - r - 5):min(H_, int(y) + r + 5), max(0, int(x) - r - 5):min(W_, int(x) + r + 5)]
        d2 = (xx - x) ** 2 + (yy - y) ** 2
        sl = big[max(0, int(y) - r - 5):min(H_, int(y) + r + 5), max(0, int(x) - r - 5):min(W_, int(x) + r + 5)]
        sl[d2 <= (r + 4) ** 2] = (30, 34, 50)
        sl[d2 <= r ** 2] = SNOW_C
        sl[(d2 <= (r * 0.5) ** 2) & (yy < y)] = (255, 255, 255)


def smoke(big, c2, t, p, t0, n=6):
    """exhaust puffs from p after t0"""
    for i in range(n):
        u = (t - t0 - i * 0.12)
        if u < 0 or u > 1.0: continue
        q = (p[0] + 0.3 * u, p[1] + 0.5 * u, p[2] - 0.6 * u)
        x, y = V.project(c2, q)
        dd = max(0.3, math.dist((float(c2.pos[0]), float(c2.pos[1]), float(c2.pos[2])), q))
        r = int(c2.f / dd * (0.1 + 0.35 * u))
        H_, W_ = big.shape[:2]
        y0, y1, x0, x1 = max(0, int(y) - r), min(H_, int(y) + r), max(0, int(x) - r), min(W_, int(x) + r)
        if y1 <= y0 or x1 <= x0: continue
        yy, xx = np.ogrid[y0:y1, x0:x1]
        m = (((xx - x) ** 2 + (yy - y) ** 2) <= r * r)[..., None] * (0.55 * (1 - u))
        sl = big[y0:y1, x0:x1].astype(np.float32)
        big[y0:y1, x0:x1] = (sl * (1 - m) + np.array((170, 172, 180), np.float32) * m).astype(np.uint8)


def shot(cam, t, spr, dyn, snow=True, **kw):
    big = KIT.shot(DAY, cam, t, spr, dyn=dyn, warm=0.02, sat=1.3, dust=False, **kw)
    if snow: snowfall(big, t)
    return big


def throws(t, t_start, t_end):
    """throw moments of the dig cycles started at t_start"""
    out, k = [], 0
    while True:
        tt = t_start + (k + 0.86) * PERIOD
        if tt > t_end: return out
        out.append(tt); k += 1


# ------------------------------------------------------------------ shots
def r_hook(t, u):
    """«Где моя машина?! Тут же стояла!» — Valera waist-deep in the drift with the shovel across, the yard of white humps behind"""
    sb = (VP[0] + 0.1, 1.15, VP[2])
    keys = [KV(0.0, (VP[0] + 0.5, 1.35, VP[2] + 3.1), sb, 2.7), KV(2.9, (VP[0] + 0.4, 1.3, VP[2] + 2.6), sb, 2.3)]
    cam = R.cine(keys, u, hand=0.012, seed=1)
    drift = S.heightfield(R.Scene(), VP[0] - 1.1, VP[0] + 1.1, VP[2] - 0.3, VP[2] + 1.1,
                          lambda x, z: 0.95 * S._bump(x, z, VP[0], VP[2] + 0.45, 1.1, 0.65) ** 0.45 + S._noise(x, z, 9) * 0.5)
    P = dict(F.VPOSE['shrug']); P['n'] = (6.4, 25.0 + 0.8 * math.sin(t * 9)); P['f'] = (-4.8, 25.0)
    spr = [valera_shovel(t, VP, P, hold='both')]
    return shot(cam, t, spr, world(t) + [(drift, (0, 0, 0))], focus=V.dist(cam, head(VP)), dof=0.25)


def r_cat(t, u):
    """«Под сугробом. Как все.» — the cat loafs on the roof of a buried car, Valera digging behind, out of focus"""
    cs = (CAT[0], CAT[1] + 0.25, CAT[2])                 # from the facade side: Valera digs far behind the cat
    keys = [KV(0.0, (CAT[0] + 1.3, CAT[1] + 0.5, CAT[2] - 1.05), cs, 1.35), KV(2.1, (CAT[0] + 1.15, CAT[1] + 0.48, CAT[2] - 0.95), cs, 1.2)]
    cam = R.cine(keys, u, hand=0.006, seed=2)
    spr = [KIT.cat(t, CAT, pose='sit'), valera_dig(t, VP, T0['cat'] - 0.3)]
    return shot(cam, t, spr, world(t), focus=V.dist(cam, CAT), dof=0.5)


def r_dig(t, u):
    """«Двадцать лет в армии! Окопы рыл — и тут откопаю!» — he digs like a machine, snow flies over his shoulder onto the next mound;
    the camera arcs round him"""
    c = (VP[0] + 0.2, 1.25, VP[2] - 0.4)

    def orb(tk):
        a = lerp(0.45, -0.6, tk / 4.1)
        return KV(tk, (c[0] + 3.4 * math.sin(a), 1.55 - 0.05 * tk, c[2] + 3.4 * math.cos(a)), c, 2.7)
    cam = R.cine([orb(k * 0.82) for k in range(6)], u, hand=0.014, seed=3, ease=False)

    def ex(big, zb, c2):
        for i, tt in enumerate(throws(t, T0['dig'], T0['zina'] + 0.6)):
            src = (VP[0] - 0.45, 2.05, VP[2])
            clumps(big, c2, t, src, (PILE_TOP[0] + 0.2 * (i % 3), PILE_TOP[1] * min(1.0, 0.5 + pile_k(tt)), PILE_TOP[2] - 0.3 * (i % 2)), tt,
                   seed=i)
    spr = [valera_dig(t, VP, T0['dig'] - PERIOD * 0.55), KIT.cat(t, CAT, pose='sit')]
    return shot(cam, t, spr, world(t), extra=ex, focus=V.dist(cam, head(VP, 1.3)), dof=0.2)


def r_zina(t, u):
    """«Валера! Ты не ту копаешь!» — Zina leans to the open fortochka of her ground-floor window"""
    zp = S.ZINA
    tg = (zp[0] - 0.05, 1.85, S.FZ)
    tg = (zp[0], 1.55, S.FZ)
    keys = [KV(0.0, (zp[0] - 0.7, 1.45, S.FZ + 3.8), tg, 3.0), KV(2.6, (zp[0] - 0.6, 1.5, S.FZ + 3.4), tg, 2.6)]
    cam = R.cine(keys, u, hand=0.008, seed=4)
    spr = [KIT.zina(t, zp, 'smug', look=-0.8, flip=True, pose='stand')]
    return shot(cam, t, spr, world(t), focus=V.dist(cam, (zp[0], 1.9, zp[2])), dof=0.3)


def r_order(t, u):
    """«Отставить! Красная — значит моя!» — he points the shovel at the red roof poking out of the snow, then digs on"""
    sb = (-0.55, 1.05, CF - 0.3)
    keys = [KV(0.0, (-0.2, 1.9, CF + 4.4), sb, 4.3), KV(2.95, (-0.3, 1.8, CF + 3.9), sb, 3.9)]
    cam = R.cine(keys, u, hand=0.01, seed=5)

    def spr(c2):
        if u < 1.25:
            P = V.hand_to(c2, VP, (-0.1, 1.45, CF - 1.8), 'point', 'n')
            return [KIT.valera(t, VP, P, flip=False, base=(0.6, 0.0), outfit='street', prop_f=shovel(0.12, 0.99, back=9.0, front=7.0)),
                    KIT.cat(t, CAT, pose='sit')]
        return [valera_dig(t, VP, T0['order'] + 1.25 - PERIOD * 0.45), KIT.cat(t, CAT, pose='sit')]

    def ex(big, zb, c2):
        for i, tt in enumerate(throws(t, T0['order'] + 1.25 - PERIOD * 0.45, T0['done'])):
            clumps(big, c2, t, (VP[0] - 0.45, 2.05, VP[2]), (PILE_TOP[0], PILE_TOP[1] * 0.95, PILE_TOP[2] - 0.2), tt, seed=20 + i)
    return shot(cam, t, spr, world(t), extra=ex, focus=V.dist(cam, head(VP, 1.2)), dof=0.15)


def r_done(t, u):
    """«Есть! Откопал!» — the red «копейка» is clean; Valera, low angle, shovel up like a banner, the heap towers behind"""
    sb = (VP[0] + 0.35, 1.4, VP[2] - 0.4)
    keys = [KV(0.0, (VP[0] + 0.9, 0.5, VP[2] + 2.7), sb, 3.3), KV(2.3, (VP[0] + 0.8, 0.5, VP[2] + 2.4), sb, 3.0)]
    cam = R.cine(keys, u, hand=0.008, seed=6)
    P = dict(F.VPOSE['fist']); P['n'] = (4.8, 26.0)
    spr = [KIT.valera(t, VP, P, flip=False, base=(0.6, 0.0), outfit='street', prop_n=shovel(0.08, -1.0, back=7.0, front=3.5))]
    return shot(cam, t, spr, world(t), focus=V.dist(cam, head(VP)), dof=0.15)


def semen_walk(t, u):
    a = sm(min(1.0, u / 1.0))
    return (lerp(3.2, SP[0], a), 0, lerp(CF + 1.25, SP[2], a))


def r_twist(t, u):
    """«Валерий, благодарю! Выручили!» — Semenych in his hat walks up jingling the keys: the red car is HIS"""
    sb = (0.0, 1.15, CF + 0.3)
    keys = [KV(0.0, (0.1, 1.9, CF + 8.6), sb, 6.4), KV(3.1, (0.0, 1.85, CF + 7.9), sb, 5.9)]
    cam = R.cine(keys, u, hand=0.01, seed=7)
    sp = semen_walk(t, u)

    def spr(c2):
        if u < 1.0:
            s_ = KIT.semenych(t, sp, F.vwalk(t, 6.0, 0.3), flip=True, expr='smug', prop_n=keyring)
        else:
            P = dict(F.VPOSE['stand']); P['n'] = (5.0, 20.0 + 0.4 * math.sin(t * 12))
            s_ = KIT.semenych(t, sp, P, flip=True, expr='blissful' if u > 2.2 else 'smug', prop_n=keyring)
        return [s_, valera_shovel(t, VP2, 'stand', flip=False), KIT.cat(t, CAT, pose='sit')]
    return shot(cam, t, spr, world(t), focus=V.dist(cam, (0, 1.2, CF)), dof=0.12)


def r_drive(t, u):
    """the engine coughs, the red car rolls out of its dug spot towards us and away; Semenych waves from behind the wheel"""
    dz = 0.0 if u < 0.45 else 3.2 * (u - 0.45) ** 2
    shake = 0.015 * math.sin(t * 60) if u < 0.6 else 0.0
    keys = [KV(0.0, (3.4, 1.5, CF + 4.6), (-0.4, 1.0, CF - 0.8), 4.8), KV(1.6, (3.5, 1.45, CF + 4.9), (-0.5, 1.0, CF + 0.2), 5.0)]
    cam = R.cine(keys, u, hand=0.01, seed=8)
    seat = (S.XS['semen'] - 0.32, -0.02 + shake, CF - 1.85 + dz)

    def spr(c2):
        P = dict(F.VPOSE['sit']); P['n'] = (4.5, 21.0 + 1.2 * math.sin(t * 10))
        sm_ = KIT.semenych(t, seat, P, flip=False, expr='blissful')
        sm_['eps'] = 0.05
        return [sm_, valera_shovel(t, VP2, 'stand', flip=False, expr='stunned')]

    def ex(big, zb, c2):
        smoke(big, c2, t, (S.XS['semen'] - 0.5, 0.35, CF - S.CAR_L - 0.1 + dz), T0['drive'] + 0.05)
        if u > 0.45:
            for i in range(3):
                clumps(big, c2, t, (S.XS['semen'] + (i - 1) * 0.6, 0.15, CF - 3.15 + dz), (S.XS['semen'] + (i - 1) * 0.9, 0.0, CF - 4.5 + dz),
                       T0['drive'] + 0.45 + i * 0.12, life=0.4, n=3, seed=40 + i, size=0.07)
    return shot(cam, t, spr, world(t, dz=dz) if True else [], extra=ex, focus=V.dist(cam, head(VP2)), dof=0.1)


def r_where(t, u):
    """«А моя… где?» — close on his face over the empty dry rectangle; then the camera pulls back and up: the heap next to him,
    the bumper with А 017 ВК sticking out of its snow wall"""
    keys = [KV(0.0, (VP2[0] + 0.9, 1.6, VP2[2] + 1.6), head(VP2, 1.55), 1.2), KV(1.4, (VP2[0] + 1.0, 1.7, VP2[2] + 1.9), head(VP2, 1.5), 1.35),
            KV(2.6, (1.0, 2.6, CF + 6.2), (-2.2, 1.2, CF - 1.2), 5.8)]
    cam = R.cine(keys, u, hand=0.008, seed=9)
    spr = [valera_shovel(t, VP2, 'shrug' if u < 1.4 else 'stand', flip=True if u > 0.9 else False), KIT.cat(t, CAT, pose='sit')]
    return shot(cam, t, spr, world(t, car=False), focus=V.dist(cam, head(VP2)), dof=0.15 if u < 1.4 else 0.05)


def r_cat2(t, u):
    """«Ты её закопал. Сам.» — the cat on its mound, in the foreground; behind: Valera and the heap with the bumper"""
    cs = (CAT[0] - 0.15, CAT[1] + 0.3, CAT[2] + 0.1)     # along the row: the heap and Valera behind the cat
    keys = [KV(0.0, (CAT[0] + 1.6, CAT[1] + 0.55, CAT[2] + 0.55), cs, 1.6), KV(2.1, (CAT[0] + 1.45, CAT[1] + 0.5, CAT[2] + 0.5), cs, 1.45)]
    cam = R.cine(keys, u, hand=0.006, seed=10)
    spr = [KIT.cat(t, CAT, pose='sit'), valera_shovel(t, VP2, 'stand', flip=True, expr='defeated')]
    return shot(cam, t, spr, world(t, car=False), focus=V.dist(cam, CAT), dof=0.4)


def tractor_x(t):
    return S.XS['valera'] - 7.0 * (t - (T0['dump'] + 0.5))


def r_dump(t, u):
    """the tractor «КОММУНАЛЬЩИК» roars along the path; its bucket pushes a wave of snow onto the heap. Valera jumps off the path"""
    sb = (-1.4, 1.3, CF + 0.6)
    keys = [KV(0.0, (0.2, 4.2, CF + 10.5), sb, 8.4), KV(1.25, (0.0, 4.1, CF + 10.0), sb, 8.0)]
    cam = R.cine(keys, u, hand=0.012, seed=11)
    tx = tractor_x(t)
    dyn = world(t, car=False) + [S.tractor(tx, CF + 1.5, lift=0.0, load=1.0)]

    def ex(big, zb, c2):
        if abs(tx - S.XS['valera']) < 2.5:
            for i in range(4):
                clumps(big, c2, t, (tx - 2.0, 0.6, CF + 1.2), (S.XS['valera'] + (i - 1.5) * 0.5, 2.2, CF - 1.0 - 0.4 * i),
                       T0['dump'] + 0.25 + i * 0.1, life=0.45, n=5, seed=60 + i)
    spr = [valera_shovel(t, VP3, 'shout', flip=True, expr='panic'), KIT.cat(t, CAT, pose='sit')]
    return shot(cam, t, spr, dyn, extra=ex, focus=V.dist(cam, (-1.0, 1.0, CF)), dof=0.05)


def r_button(t, u):
    """«Весной откопаем.» — the cat, close, to camera; behind it the heap is twice as big, the tractor rattles away"""
    keys = [KV(0.0, (CAT[0] - 0.25, CAT[1] + 0.35, CAT[2] + 1.25), (CAT[0] - 0.1, CAT[1] + 0.25, CAT[2]), 0.85),
            KV(1.9, (CAT[0] - 0.25, CAT[1] + 0.33, CAT[2] + 1.1), (CAT[0] - 0.1, CAT[1] + 0.25, CAT[2]), 0.78)]
    cam = R.cine(keys, u, hand=0.004, seed=12)
    tx = tractor_x(t)
    spr = [KIT.cat(t, CAT, pose='sit')]
    return shot(cam, t, spr, world(t, car=False) + [S.tractor(tx, CF + 1.5)], focus=V.dist(cam, CAT), dof=0.6)


SHOT = dict(hook=r_hook, cat=r_cat, dig=r_dig, zina=r_zina, order=r_order, done=r_done, twist=r_twist, drive=r_drive, where=r_where,
            cat2=r_cat2, dump=r_dump, button=r_button)


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 2, ['ГДЕ МОЯ', 'МАШИНА?!'], hook_t=(0.06, 2.3), hook_y=150,
              stickers=[(O.sticker('НЕ ЕГО!', fg=(255, 120, 120), size=96), T0['twist'] + 1.1, T0['drive'] + 0.4, 540, 420),
                        (O.sticker('А 017 ВК — ЕГО', fg=(255, 236, 120), size=64), T0['where'] + 2.0, T0['cat2'], 540, 600),
                        (O.sticker('ДО ВЕСНЫ', fg=(160, 210, 255), size=80), T0['dump'] + 0.7, T0['button'] + 0.6, 540, 420)],
              flashes=[TL.TWIST + 1.05], mosaics=[T0['twist']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
