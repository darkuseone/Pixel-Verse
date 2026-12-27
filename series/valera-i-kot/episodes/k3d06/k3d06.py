"""3D-скетч 6 «НЕ ЕШЬ! ЭТО НА НОВЫЙ ГОД!» (Валера и кот 3D, неделя 2, пилот, 11.12.2026). Gena's kitchen, Raisa visits «for a
month». Camera inside the fridge: Gena reaches for the olivier, Raisa slams the door: «Не ешь, зятёк! Это на Новый год!» — «Мама,
сегодня четырнадцатое!» — she chains the fridge to the heating pipe, padlock: «До тридцать первого — под замок!» — the cat on the
fridge: «Режим. Строгий.» — 03:00, Valera with a torch and a screwdriver: «Двадцать лет в армии. Замок — не преграда.» — he
unscrews the hinges, the door swings out on the chain side: «Николаич… ты гений.» TWIST: the fridge is empty — click — the lamp:
Raisa at the table with all the food: «Я… проверяла. Не испортилось ли.» — «И как?» — «Испортилось. Надо доедать.» — burp —
Gena sits down: «Ну… раз испортилось.» — the cat on the table: «Традиция.» CUT."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import math
import numpy as np
import stage as ST
import r3d as R
import overlays as O
import atmos as A
from scene import sm, lerp
from episode import Episode
from props import folk as F
from props import vikit as K
from props import vik3d as V
import set as S
import timeline as TL

V.MID = 0.85                                         # billboards scale by the body's middle (tilted cameras)
V.comic()                                            # comic ink: contours in the heroes, boiling ring, thick world silhouettes

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: ГДЕ МОЯ МАШИНА?!'))
T0 = TL.T0
CUTS, NAMES = TL.CUTS + [TL.DUR], TL.NAMES
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'whisper'), ('door', 0, 'proud'), ('twist', 0, 'stunned'), ('reveal', 0, 'stunned'),
                                         ('howis', 0, 'annoyed'), ('burp', 0, 'tired'), ('sit', 0, 'defeated')]})


def _with_light(sc, pos, col, rad, st):
    sc.lights.append((pos, col, rad, st)); return sc


FRIDGE_LIGHT = ((-0.9, 1.25, -2.15), (0.55, 0.6, 0.7), 1.6, 0.7)
DAY = S.build('day', 'fridge')
DAY_IN = _with_light(S.build('day', 'fridge'), *FRIDGE_LIGHT)
NIGHT = S.build('night', 'night')
NIGHT_OPEN = _with_light(S.build('night', 'night'), (-0.9, 1.2, -2.2), (0.6, 0.68, 0.8), 1.2, 0.45)
LIT = S.build('lit', 'table')

GP = (-1.2, 0, -0.55)                                # hook: Gena behind, spoon in hand (outside the door sweep)
RP = (-0.85, 0, -1.0)                                # hook: Raisa in front of the open fridge, facing us
VPN = (-0.25, 0, -1.78)                              # Valera right of the fridge, facing the hinge (night)
GPN = (-1.25, 0, -1.3)                               # Gena left of the fridge front, holding the torch (night)
RSEAT = S.RSEAT
CAT_TOP = (-0.9, 1.5, -2.25)
CAT_TABLE = (0.5, 0.745, -1.13)
GSEAT = (-0.22, 0.45, -1.35)                         # Gena sits at the left end of the table
VSEAT = (1.3, 0.45, -1.45)                           # Valera at the right end


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


def head(p, h=1.55):
    return (p[0], h, p[2])


def dim(sp, k=0.35, tint=(0.75, 0.85, 1.3)):
    """a billboard in the dark: billboards are unlit, so dim and cool them by hand"""
    sp = dict(sp); im = sp['img'].copy()
    im[..., :3] = np.clip(im[..., :3].astype(np.float32) * (np.array(tint, np.float32) * k), 0, 255).astype(np.uint8)
    sp['img'] = im
    return sp


# ------------------------------------------------------------------ hand props (unit coords of the folk rig, +y = down)
def spoon(L_, h, food=True):
    hx, hy = h
    F.cap(L_, (hx - 0.5, hy + 0.3), (hx + 1.5, hy - 0.5), 0.13, 0.11, (196, 200, 210))
    F.ell(L_, (hx + 1.85, hy - 0.62), 0.5, 0.32, (206, 210, 220), -0.35, (240, 242, 248), (150, 154, 164))
    if food: F.ell(L_, (hx + 1.85, hy - 0.8), 0.36, 0.2, (236, 216, 150), -0.35)


def screwdriver(L_, h):
    hx, hy = h
    F.cap(L_, (hx - 0.7, hy), (hx + 0.5, hy), 0.36, 0.32, (210, 40, 40), (250, 120, 110), (140, 20, 20))
    F.cap(L_, (hx + 0.5, hy), (hx + 2.1, hy), 0.1, 0.08, (180, 184, 194))


def torch(L_, h):
    hx, hy = h
    F.cap(L_, (hx - 0.6, hy + 0.1), (hx + 1.0, hy - 0.1), 0.34, 0.42, (46, 46, 54), (90, 90, 100), (20, 20, 24))
    F.ell(L_, (hx + 1.15, hy - 0.12), 0.22, 0.42, (255, 250, 210))


def torch_beam(big, c2, src, dst, t, a=0.5):
    """a soft cone of torch light from the lens (world src) to the spot (world dst) + a bright spot"""
    x0, y0 = V.project(c2, src); x1, y1 = V.project(c2, dst)
    Hh, Ww = big.shape[:2]
    yy, xx = np.mgrid[0:Hh:4, 0:Ww:4].astype(np.float32)
    dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy + 1e-3
    u = np.clip(((xx - x0) * dx + (yy - y0) * dy) / L2, 0, 1.15)
    px, py = x0 + u * dx, y0 + u * dy
    r = 18 + u * 160
    d = np.sqrt((xx - px) ** 2 + (yy - py) ** 2)
    m = np.exp(-(d / r) ** 2) * (0.25 + 0.75 * u) * a * (0.95 + 0.05 * math.sin(t * 30))
    m += np.exp(-((xx - x1) ** 2 + (yy - y1) ** 2) / (2 * 120.0 ** 2)) * 0.6 * a
    m = np.repeat(np.repeat(m, 4, 0), 4, 1)[:Hh, :Ww]
    f = big.astype(np.float32)
    f += m[..., None] * (np.array((255, 244, 200), np.float32) * 0.9 + f * 0.6)
    big[:] = np.clip(f, 0, 255).astype(np.uint8)


def gena(t, pos, pose='stand', expr='normal', **kw):
    P = F.VPOSE[pose] if isinstance(pose, str) else pose
    return KIT.gena(t, pos, P, expr=expr, **kw)


def raisa(t, pos, expr='angry', pose='stand', look=0.4, flip=False, **kw):
    return KIT.raisa(t, pos, expr, look=look, flip=flip, pose=pose, **kw)


def shot(scene, cam, t, spr, **kw):
    return KIT.shot(scene, cam, t, spr, **kw)


# ------------------------------------------------------------------ shots
def door_ang_hook(u):
    """open at the start, Raisa slams it at the end of her line"""
    if u < 1.72: return 100.0
    return 100.0 * (1 - sm((u - 1.72) / 0.36))


def r_hook(t, u):
    """«Не ешь, зятёк! Это на Новый год!» — the camera INSIDE the fridge behind the olivier: Gena leans in with a spoon,
    Raisa looms behind him and slams the door in our face"""
    keys = [KV(0.0, (-0.9, 0.98, -2.46), (-0.88, 1.15, -1.0), 2.25), KV(2.4, (-0.9, 0.98, -2.4), (-0.87, 1.16, -1.0), 2.0)]
    cam = R.cine(keys, u, hand=0.006, seed=1)
    ang = door_ang_hook(u)

    def spr(c2):
        P = dict(F.VPOSE['hold']); P['n'] = (4.2, 16.8)
        g = gena(t, GP, P, expr='joy' if u < 0.3 else 'shock', prop_n=spoon)
        if u < 1.45:
            r = raisa(t, RP, 'angry', look=0.0, flip=True, hand_n=F.H(6.8, 15.5))
        else:                                                      # her hand on the door edge, pushing it shut
            a = math.radians(max(ang, 20.0))
            edge = (-0.6 - 0.58 * math.cos(a), 1.05, -1.89 + 0.58 * math.sin(a))
            r = raisa(t, RP, 'angry', look=-0.3, flip=True, hand_n=_hand_unit(c2, RP, edge, flip=True))
        return [g, r]
    big = shot(DAY_IN, cam, t, spr, dyn=[(S.door(ang, chained=False, locked=False), (0, 0, 0))],
               dust=False)
    if ang < 4.0:                                                  # the door is shut: the fridge lamp goes out — darkness
        big[:] = (big.astype(np.float32) * 0.06).astype(np.uint8)
    return big


def r_gena(t, u):
    """«Мама, сегодня четырнадцатое!» — outside: Gena pleads, Raisa guards the fridge with the spoon"""
    keys = [KV(0.0, (0.9, 1.5, 1.2), (-0.6, 1.3, -1.35), 3.3), KV(2.7, (0.75, 1.5, 0.85), (-0.6, 1.3, -1.35), 3.0)]
    cam = R.cine(keys, u, hand=0.01, seed=2)
    spr = [gena(t, (-0.95, 0, -1.15), 'shrug', expr='sad'),
           raisa(t, (-0.3, 0, -1.4), 'angry', look=-0.6, flip=True, hand_n=F.H(5.4, 15.5), prop_n=spoon)]
    return shot(DAY, cam, t, spr, dyn=[(S.door(0, chained=False), (0, 0, 0))], focus=V.dist(cam, (-0.6, 1.4, -1.3)), dof=0.25)


def r_lock(t, u):
    """«Вот и потерпишь. До тридцать первого — под замок!» — wide from the table: she winds the chain from the handle to the
    heating pipe; then an insert: her hand snaps the padlock shut"""
    k = sm(u / 1.9)
    lock_open = 1.0 if u < 2.35 else max(0.0, 1 - (u - 2.35) / 0.08)
    rp = (-1.2, 0, -1.4)
    dyn = [(S.door(0, chain_k=k, locked=u > 1.9, lock_open=lock_open), (0, 0, 0))]
    if u < 2.0:
        keys = [KV(0.0, (0.2, 1.45, 0.25), (-1.0, 1.05, -1.65), 2.7), KV(2.0, (0.1, 1.42, 0.05), (-1.0, 1.03, -1.68), 2.45)]
        cam = R.cine(keys, u, hand=0.01, seed=3)

        def spr(c2):
            return [KIT.raisa(t, rp, 'angry', look=0.5, flip=False, pose='stand', hand_n=_hand_unit(c2, rp, S.HANDLE))]
        return shot(DAY, cam, t, spr, dyn=dyn, focus=V.dist(cam, (-1.0, 1.0, -1.85)), dof=0.25)
    v = u - 2.0
    lockp = (S.HANDLE[0], S.HANDLE[1] - 0.04, S.HANDLE[2] + 0.02)
    lt = (lockp[0] + 0.02, lockp[1] - 0.12, lockp[2])
    keys = [KV(0.0, (-0.78, 1.1, -1.25), lt, 0.55), KV(1.5, (-0.8, 1.08, -1.32), lt, 0.48)]
    cam = R.cine(keys, v, hand=0.004, seed=31)

    big = shot(DAY, cam, t, [], dyn=dyn, focus=V.dist(cam, lockp), dof=0.9)
    big[:] = (big.astype(np.float32) * 0.86).astype(np.uint8)
    return big


def _hand_unit(c2, pos, world, flip=False):
    """IK target (unit coords) for a granny's hand so that it lands on a world point as seen through c2"""
    dx, dy = R.aim(c2, dict(pos=pos, ppm=V.PPM, mid=V.MID), world)
    return F.H(-dx if flip else dx, dy)


def r_cat(t, u):
    """«Режим. Строгий.» — the cat on top of the fridge; the chain and the padlock below, low angle"""
    keys = [KV(0.0, (-0.35, 1.25, -0.75), (-0.9, 1.35, -2.1), 1.6), KV(1.9, (-0.45, 1.3, -0.85), (-0.9, 1.4, -2.1), 1.4)]
    cam = R.cine(keys, u, hand=0.006, seed=4)
    spr = [KIT.cat(t, CAT_TOP, pose='sit')]
    return shot(DAY, cam, t, spr, dyn=[(S.door(0), (0, 0, 0))], focus=V.dist(cam, (-0.9, 1.7, -2.25)), dof=0.4)


def valera_night(t, pos, c2, mode='walk', u=0.0, expr=None, edge=(-0.6, -1.88)):
    """Valera at night: 'walk' — tiptoes with the screwdriver raised; 'hinge' — the screwdriver on the upper hinge;
    'pull' — both hands on the door edge, lifting it off"""
    if mode == 'walk':
        P = dict(F.vwalk(t, 4.0, 0.16)); P['n'] = (7.0, 13.5)
        return KIT.valera(t, pos, P, flip=True, base=(-0.6, 0.0), prop_n=screwdriver, expr=expr, hat=None)
    if mode == 'hinge':
        wob = 0.25 * math.sin(t * 14)
        P = V.hand_to(c2, pos, (S.HINGE_PTS[1][0] + 0.13, S.HINGE_PTS[1][1] - 0.02 + 0.01 * wob, S.HINGE_PTS[1][2] + 0.03), 'hold', 'f', flip=True)
        P = dict(P); P['n'] = (3.0, 11.0)                                        # the free hand rests on the belly
        return KIT.valera(t, pos, P, flip=True, base=(-0.6, 0.0), prop_f=screwdriver, expr=expr, hat=None)
    P = V.hand_to(c2, pos, (edge[0] + 0.03, 1.02, edge[1] + 0.04), 'strain', 'n', flip=True)
    P = V.hand_to(c2, pos, (edge[0] + 0.02, 1.32, edge[1] + 0.03), P, 'f', flip=True)
    return KIT.valera(t, pos, P, flip=True, base=(-0.6, 0.0), expr=expr, hat=None)


def gena_torch(t, pos, c2, aim_at, expr='normal'):
    """Gena holds the torch for Valera, pointing it at `aim_at`"""
    P = dict(F.VPOSE['hold']); P['n'] = (6.2, 16.0)
    return gena(t, pos, P, expr=expr, prop_n=torch)


def _walk_path(u):
    """doorway → down the left side → step right to the hinge side (clear of the stool at (-0.25, -1.1))"""
    a = sm(min(1.0, u / 2.2)); b = sm(max(0.0, min(1.0, (u - 2.2) / 0.8)))
    x = lerp(-1.2, -0.78, a); z = lerp(0.8, -1.25, a)
    return (lerp(x, VPN[0], b), 0, lerp(z, VPN[2], b))


def r_night(t, u):
    """«Двадцать лет в армии. Замок — не преграда.» — 03:00. Valera sneaks in from the doorway, screwdriver raised; Gena follows
    with the torch. The camera by the stove pans with them to the chained fridge. (Raisa sits at the dark table — a silhouette.)"""
    vp = _walk_path(u)
    gp = (lerp(-1.3, GPN[0], sm(min(1.0, u / 3.2))), 0, lerp(1.25, GPN[2], sm(min(1.0, u / 3.2))))
    keys = [KV(0.0, (1.05, 1.5, 0.7), (-1.25, 1.1, 0.55), 3.4), KV(3.5, (1.0, 1.5, 0.45), (-0.65, 1.05, -1.6), 3.3)]
    cam = R.cine(keys, u, hand=0.01, seed=5)

    def spr(c2):
        return [dim(valera_night(t, vp, c2, 'walk', u, expr='whisper' if u < 2.0 else 'proud'), 0.5),
                dim(gena_torch(t, gp, c2, (-0.9, 1.0, -1.9), 'normal'), 0.42),
                dim(KIT.raisa(t, RSEAT, 'smug', look=0.0, pose='sit'), 0.16, (0.7, 0.8, 1.2))]

    def ex(big, zb, c2):
        lens = (gp[0] + 0.32, 1.12, gp[2] - 0.05)
        torch_beam(big, c2, lens, (vp[0] - 0.4, 1.0, vp[2] - 0.9), t, 0.4)
    return shot(NIGHT, cam, t, spr, dyn=[(S.door(0), (0, 0, 0))], dust=False, extra=ex, bokeh=0, warm=-0.05, sat=1.1)


def hand_insert(big, hx, hy, t, k=0.62, ppm=1500.0):
    """insert overlay (owner 12.12: «руки кривые» → a real fist): Valera's hand from the bottom-right corner — telnyashka sleeve,
    the back of the hand, four fingers curled round the red handle, the thumb along it; the screwdriver tip sits on the screen
    point (hx, hy). Thick ink contours like the rig. Sizes in millimetres × ppm/1000, dimmed for the night by k."""
    from PIL import Image, ImageDraw
    H_, W_ = big.shape[:2]
    ov = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ang = math.radians(24 + 3 * math.sin(t * 9))
    ux, uy = math.cos(ang), math.sin(ang)                                       # along the screwdriver, tip → hand
    nx, ny = -uy, ux                                                            # «below» the handle
    S_ = ppm / 1000.0
    A = lambda s_, n_=0.0: (hx + (ux * s_ + nx * n_) * S_, hy + (uy * s_ + ny * n_) * S_)
    INK = (26, 22, 30, 255); OW = max(4, int(3.2 * S_))
    SK, SK_HI, SK_SH = (236, 178, 142, 255), (250, 206, 176, 255), (198, 136, 108, 255)

    def capsule(a, b, r, col, ink=True):
        r = r * S_
        for (c, rr) in (((INK, r + OW),) if ink else ()) + ((col, r),):
            d.line([a, b], fill=c, width=int(2 * rr)); d.ellipse([a[0] - rr, a[1] - rr, a[0] + rr, a[1] + rr], fill=c)
            d.ellipse([b[0] - rr, b[1] - rr, b[0] + rr, b[1] + rr], fill=c)

    def blob(c, rx, ry, col):
        for (cc, e) in ((INK, OW), (col, 0)):
            d.ellipse([c[0] - rx * S_ - e, c[1] - ry * S_ - e, c[0] + rx * S_ + e, c[1] + ry * S_ + e], fill=cc)
    # the sleeve: a thick striped forearm from the wrist off the bottom-right corner
    w0 = A(232, 30); w1 = A(620, 250)
    capsule(w0, w1, 52, (244, 246, 250, 255))
    sx, sy = w1[0] - w0[0], w1[1] - w0[1]; sl = math.hypot(sx, sy); px_, py_ = -sy / sl, sx / sl
    for j in range(1, 8):
        q = j / 8.0
        cx, cy = w0[0] + sx * q, w0[1] + sy * q
        d.line([(cx - px_ * 50 * S_, cy - py_ * 50 * S_), (cx + px_ * 50 * S_, cy + py_ * 50 * S_)], fill=(40, 70, 180, 255), width=int(15 * S_))
    capsule(A(224, 4), A(236, 62), 11, (210, 214, 226, 255))                    # the cuff
    # the back of the hand behind the fingers, and the steel shaft + red handle
    blob(A(190, 26), 46, 40, SK)
    d.ellipse([A(176, 6)[0] - 22 * S_, A(176, 6)[1] - 14 * S_, A(176, 6)[0] + 22 * S_, A(176, 6)[1] + 14 * S_], fill=SK_HI)
    capsule(A(0), A(97), 3.5, (196, 200, 210, 255))
    d.line([A(3, -1.5), A(92, -1.5)], fill=(244, 246, 250, 255), width=max(2, int(1.4 * S_)))
    capsule(A(95), A(212), 15, (206, 40, 40, 255))
    for j in range(3):                                                          # the handle twists
        o = ((t * 3 + j / 3.0) % 1.0) * 100 + 104
        d.line([A(o, -15), A(o + 3, 15)], fill=(250, 130, 120, 255), width=max(2, int(4 * S_)))
    # four fingers curled round the handle (knuckles up), then the thumb lying along it towards the tip
    for j, s_ in enumerate((122, 143, 164, 185)):
        capsule(A(s_, -12), A(s_ + 2, 30), 10.5, SK)
        d.ellipse([A(s_, -14)[0] - 6 * S_, A(s_, -14)[1] - 5 * S_, A(s_, -14)[0] + 6 * S_, A(s_, -14)[1] + 5 * S_], fill=SK_HI)
        d.line([A(s_ - 6, 18), A(s_ + 7, 18)], fill=SK_SH, width=max(2, int(2.2 * S_)))     # the finger crease
    capsule(A(196, -16), A(118, -20), 11, SK)
    d.ellipse([A(122, -21)[0] - 8 * S_, A(122, -21)[1] - 6 * S_, A(122, -21)[0] + 8 * S_, A(122, -21)[1] + 6 * S_], fill=(250, 222, 200, 255))  # nail
    a = np.asarray(ov).astype(np.float32)
    m = a[..., 3:4] / 255.0
    col = a[..., :3] * np.array((0.8, 0.88, 1.2), np.float32) * k
    big[:] = np.clip(big.astype(np.float32) * (1 - m) + col * m, 0, 255).astype(np.uint8)


def r_door(t, u):
    """«Николаич… ты гений.» — (a) insert: Valera's hand with the screwdriver on the upper hinge in Gena's torch beam, a screw
    drops; (b) Gena's awed face, the door swings off on the chained handle side and the fridge light washes over him"""
    if u < 1.1:
        hin = (S.HINGE_PTS[1][0] - 0.023, S.HINGE_PTS[1][1] - 0.028, S.HINGE_PTS[1][2] + 0.02)     # the LOWER screw (it drops)
        tgt = (hin[0] + 0.1, hin[1] - 0.12, hin[2])                           # the hinge upper-left, the fist lower-right
        keys = [KV(0.0, (-0.86, 1.3, -1.12), tgt, 0.82), KV(1.1, (-0.85, 1.28, -1.2), tgt, 0.72)]
        cam = R.cine(keys, u, hand=0.004, seed=6)

        def ex(big, zb, c2):
            torch_beam(big, c2, (-1.05, 1.22, -1.3), hin, t, 0.5)
            if 0.5 < u < 1.1:                                                    # the screw falls past the hinge
                yy = hin[1] - 4.9 * (u - 0.5) ** 2
                if yy > 0.05:
                    x, y = V.project(c2, (hin[0], yy, hin[2] + 0.01))
                    big[int(y) - 7:int(y) + 7, int(x) - 3:int(x) + 3] = (215, 218, 226)
            hx, hy = V.project(c2, hin)
            ppm = c2.f / max(0.1, V.dist(cam, hin))
            if u > 0.5: hx += 0.012 * ppm * min(1.0, (u - 0.5) / 0.2)          # the screw is out: the tip slips off
            hand_insert(big, hx, hy, t, k=0.85, ppm=ppm)
        return shot(NIGHT, cam, t, [], dyn=[(S.door(0, screws=2 if u < 0.5 else 1), (0, 0, 0))], dust=False, extra=ex, bokeh=0,
                    warm=-0.05, sat=1.1, focus=V.dist(cam, hin), dof=0.7)
    v = u - 1.1
    ang = 42.0 * sm(v / 0.7)
    gh = (GPN[0] + 0.08, 1.6, GPN[2])
    keys = [KV(0.0, (-0.6, 1.55, -0.35), gh, 1.6), KV(1.1, (-0.62, 1.55, -0.45), gh, 1.45)]      # the shelf stays clear of his head
    cam = R.cine(keys, v, hand=0.006, seed=7)

    def spr(c2):
        k_ = 0.5 + 0.38 * sm(v / 0.5)
        return [dim(gena_torch(t, GPN, c2, S.HINGE_PTS[1], 'joy'), k_, (0.85, 0.92, 1.15))]
    return shot(NIGHT_OPEN if ang > 6 else NIGHT, cam, t, spr, dyn=[(S.door(ang, 'handle'), (0, 0, 0))], dust=False,
                bokeh=0, warm=-0.05, sat=1.1, focus=V.dist(cam, gh), dof=0.4)


def r_twist(t, u):
    """the fridge is EMPTY (one mustard jar) — Valera and Gena frozen in its glow — click — the lamp comes on"""
    keys = [KV(0.0, (-0.6, 1.4, -0.55), (-0.85, 1.0, -2.2), 1.75), KV(0.6, (-0.6, 1.38, -0.7), (-0.85, 1.0, -2.2), 1.6)]
    cam = R.cine(keys, u, hand=0.004, seed=8)
    on = u > 0.32
    return shot(LIT if on else NIGHT_OPEN, cam, t, [], dyn=[(S.door(42, 'handle'), (0, 0, 0))], dust=False, bokeh=0 if not on else 4,
                warm=-0.05 if not on else 0.1, sat=1.1 if not on else 1.25, focus=V.dist(cam, (-0.85, 1.0, -2.25)), dof=0.25)


def raisa_eats(t, u, expr='smug', look=-0.3):
    def f(c2):
        tgt = (0.5, 0.88, -1.62)
        return KIT.raisa(t, RSEAT, expr, look=look, pose='sit', hand_n=_hand_unit(c2, RSEAT, tgt), prop_n=spoon)
    return f


def r_reveal(t, u):
    """«Я… проверяла. Не испортилось ли.» — whip from the fridge to the table: Raisa with ALL the food, the spoon in the basin"""
    keys = [KV(0.0, (-0.25, 1.45, 0.45), (-0.55, 1.1, -1.9), 2.4), KV(0.35, (0.2, 1.45, 0.35), (0.45, 1.0, -1.8), 2.2),
            KV(2.8, (0.35, 1.3, -0.25), (0.52, 1.0, -1.85), 1.5)]
    cam = R.cine(keys, u, hand=0.008, seed=9)
    whip = max(0.0, 1 - abs(u - 0.18) / 0.18) * 0.8

    def spr(c2):
        return [raisa_eats(t, u, 'smug' if u > 0.6 else 'shock')(c2), KIT.valera(t, (-0.45, 0, -1.25), 'stand', flip=False, base=(0.8, 0.0), hat=None),
                gena(t, (-0.95, 0, -0.75), 'shrug', expr='shock')]
    return shot(LIT, cam, t, spr, dyn=[(S.door(42, 'handle'), (0, 0, 0))], whip=whip, focus=V.dist(cam, (0.55, 1.0, -2.05)), dof=0.25)


def r_howis(t, u):
    """«И как?» — Valera, flat, the torch still in his hand"""
    vp = (-0.45, 0, -1.25)
    hv = (vp[0] + 0.17, 1.5, vp[2])
    keys = [KV(0.0, (0.35, 1.55, -0.1), hv, 1.35), KV(1.0, (0.3, 1.55, -0.2), hv, 1.22)]
    cam = R.cine(keys, u, hand=0.006, seed=10)
    P = dict(F.VPOSE['stand']); P['n'] = (4.5, 13.0)
    spr = [KIT.valera(t, vp, P, flip=False, base=(0.8, 0.0), prop_n=screwdriver, hat=None)]
    return shot(LIT, cam, t, spr, dyn=[(S.door(42, 'handle'), (0, 0, 0))], focus=V.dist(cam, head(vp, 1.6)), dof=0.45)


def r_spoiled(t, u):
    """«Испортилось. Надо доедать.» — Raisa close, mouth full, pushes the kholodets towards them"""
    keys = [KV(0.0, (0.3, 1.25, -0.35), (0.55, 1.05, -2.0), 1.55), KV(2.5, (0.38, 1.22, -0.5), (0.55, 1.05, -2.0), 1.4)]
    cam = R.cine(keys, u, hand=0.006, seed=11)

    def spr(c2):
        tgt = (0.3, 0.84, -1.55) if u > 1.0 else (0.5, 0.88, -1.62)
        return [KIT.raisa(t, RSEAT, 'sad' if u < 1.0 else 'smug', look=0.0, pose='sit', hand_n=_hand_unit(c2, RSEAT, tgt),
                          prop_n=None if u > 1.0 else spoon)]
    return shot(LIT, cam, t, spr, focus=V.dist(cam, (0.55, 1.12, -2.05)), dof=0.4)


def r_burp(t, u):
    """burp — wide: Raisa, Valera and Gena exchange looks"""
    keys = [KV(0.0, (0.15, 1.6, 1.7), (0.1, 1.05, -1.5), 3.0), KV(0.8, (0.15, 1.58, 1.55), (0.1, 1.05, -1.5), 2.85)]
    cam = R.cine(keys, u, hand=0.006, seed=12)
    spr = [KIT.raisa(t, RSEAT, 'joy', look=0.0, pose='sit'), KIT.valera(t, (-0.45, 0, -1.25), 'hips', base=(0.8, 0.0), hat=None),
           gena(t, (-0.95, 0, -0.75), 'stand', expr='normal')]
    return shot(LIT, cam, t, spr, dyn=[(S.door(42, 'handle'), (0, 0, 0))], focus=V.dist(cam, (0.1, 1.1, -1.5)), dof=0.15)


def r_sit(t, u):
    """«Ну… раз испортилось.» — Gena steps up to the table corner and digs his spoon into the basin next to Raisa"""
    keys = [KV(0.0, (1.0, 1.5, 0.95), (0.15, 1.05, -1.5), 3.2), KV(2.5, (0.95, 1.45, 0.7), (0.15, 1.05, -1.5), 2.95)]
    cam = R.cine(keys, u, hand=0.008, seed=13)
    gp = (lerp(-0.35, 0.0, sm(u / 0.6)), 0, lerp(-0.6, -0.88, sm(u / 0.6)))

    def spr(c2):
        out = [raisa_eats(t, u, 'chew' if u > 0.8 else 'smug', 0.3)(c2)]
        if u < 0.6:
            out.append(gena(t, gp, F.vwalk(t, 4.0, 0.2), expr='normal'))
        else:
            dip = 0.04 * math.sin(max(0.0, u - 0.9) * 9)
            P = V.hand_to(c2, gp, (0.45, 0.9 + dip, -1.4), 'hold', 'n')
            out.append(gena(t, gp, P, expr='joy', prop_n=spoon))
        return out
    return shot(LIT, cam, t, spr, focus=V.dist(cam, (0.2, 1.0, -1.4)), dof=0.2)


def r_button(t, u):
    """«Традиция.» — the cat on the table among the food, to camera"""
    keys = [KV(0.0, (0.48, 1.0, -0.35), (0.5, 0.95, -1.2), 0.85), KV(1.5, (0.48, 0.98, -0.45), (0.5, 0.95, -1.2), 0.78)]
    cam = R.cine(keys, u, hand=0.005, seed=14)
    spr = [KIT.cat(t, CAT_TABLE, pose='sit'), KIT.raisa(t, RSEAT, 'smug', look=0.0, pose='sit')]
    return shot(LIT, cam, t, spr, focus=V.dist(cam, (0.5, 0.95, -1.13)), dof=0.5)


SHOT = dict(hook=r_hook, gena=r_gena, lock=r_lock, cat=r_cat, night=r_night, door=r_door, twist=r_twist, reveal=r_reveal,
            howis=r_howis, spoiled=r_spoiled, burp=r_burp, sit=r_sit, button=r_button)


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 6, ['НЕ ЕШЬ!', 'ЭТО НА НОВЫЙ ГОД!'], hook_t=(0.06, 2.3), hook_y=150,
              stickers=[(O.sticker('03:00', fg=(160, 200, 255), size=96), T0['night'] + 0.05, T0['night'] + 1.6, 540, 330),
                        (O.sticker('ДО НГ: 17 ДНЕЙ', fg=(255, 236, 120), size=64), T0['lock'] + 2.5, T0['cat'], 540, 1180),
                        (O.sticker('ПУСТО', fg=(255, 120, 120), size=96), T0['twist'] + 0.05, T0['reveal'] + 0.3, 540, 420)],
              flashes=[TL.TWIST + 0.32], mosaics=[T0['night']], cap_y={'twist': 1640}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
