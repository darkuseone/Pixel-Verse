"""3D-скетч 8 «ПЕРЕДАЙТЕ ЗА ПРОЕЗД!» (Валера и кот 3D, неделя 2, серия 3, 12.12.2026). Minibus «ГАЗЕЛЬ-ЛЮКС» №13, a blizzard
evening. Valera from the back bench holds up 500: «Передайте за проезд!» — the note travels Gena → Lyuba → Zina — «Пятьсот?!
С пятисот сдачи нет!» — «Тогда — на остановочке!» — silent Kolyan raises a card «ОСТАНОВКА — ПО ПИСЬМЕННОМУ ЗАЯВЛЕНИЮ» — Lyuba passes
back a form: «Остановка — по заявлению. В двух экземплярах.» — Valera scribbles on his knee — Zina: «Без печати — недействительно!» —
Kolyan stamps it «ОДОБРЕНО». TWIST: the brakes — everyone lurches — outside the depot full of identical yellow minibuses, Kolyan's card
«КОНЕЧНАЯ. ПАРК». Valera: «Конечная?! Двадцать лет в армии — я так не служил!» — Zina hands him a new form: «Теперь послужишь. Пиши
обратно.» — the cat on its seat with a ticket: «А сдачу — тоже заявлением.» CUT."""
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
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: ПОСЛЕДНИЙ МАЙОНЕЗ!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'shout'), ('stop', 0, 'command'), ('form', 0, 'annoyed'), ('write', 0, 'proud'),
                                         ('twist', 0, 'stunned'), ('shout', 0, 'shout'), ('back', 0, 'defeated')]})

BUS = S.build()
ST_ = S.SEATS
VSEAT = (0.05, S.SEAT_Y - 0.6, -4.2)                       # Valera on the middle of the back bench (seen down the aisle)
PINK = (236, 150, 170)


def FLOOR(p):
    """folk rigs (Valera, Gena, Kolyan) anchor at the feet: hips sit 0.6 above the anchor"""
    return (p[0], p[1] - 0.6, p[2])


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


def jolt(t):
    """the brake lurch at the twist: everyone goes +z (forward) and back"""
    u = t - TL.TWIST
    if u < 0 or u > 0.8: return 0.0
    return 0.16 * math.sin(math.pi * min(1.0, u / 0.35)) * (1.0 if u < 0.35 else max(0.0, 1 - (u - 0.35) / 0.45))


def moving(t):
    return t < TL.TWIST + 0.1


def travel(t):
    return min(t, TL.TWIST) * 8.0


def P_(p, t):
    j = jolt(t)
    return (p[0], p[1], p[2] + j)


# ------------------------------------------------------------------ props (unit coords, +y down)
def banknote(L_, h):
    hx, hy = h
    F.poly(L_, [(hx - 1.6, hy - 2.6), (hx + 1.8, hy - 2.9), (hx + 1.9, hy - 0.9), (hx - 1.5, hy - 0.6)], PINK)
    F.poly(L_, [(hx - 1.1, hy - 2.3), (hx + 1.3, hy - 2.5), (hx + 1.35, hy - 1.2), (hx - 1.05, hy - 1.0)], (220, 120, 146))
    F.ell(L_, (hx + 0.1, hy - 1.75), 0.45, 0.45, (250, 200, 210))


def paper(L_, h, stamp=False):
    hx, hy = h
    F.poly(L_, [(hx - 1.4, hy - 3.6), (hx + 1.6, hy - 3.7), (hx + 1.7, hy + 0.3), (hx - 1.3, hy + 0.4)], (250, 248, 240))
    for k in range(5): F.cap(L_, (hx - 0.9, hy - 3.0 + k * 0.6), (hx + 1.1, hy - 3.05 + k * 0.6), 0.07, 0.07, (90, 90, 110))
    if stamp: F.ell(L_, (hx + 0.6, hy - 0.6), 0.7, 0.7, (210, 40, 50))


def pen(L_, h):
    hx, hy = h
    F.cap(L_, (hx - 0.4, hy + 0.6), (hx + 1.2, hy - 1.4), 0.2, 0.15, (40, 80, 200))


def note_card(center, cam_pos, w=0.15, h=0.07, key='n500'):
    n = np.array(cam_pos, np.float32) - np.array(center, np.float32); n /= np.linalg.norm(n) + 1e-9
    return S.card(key, ['500'], center, w, h, normal=tuple(float(v) for v in n), bg=PINK, colors=[(120, 40, 70)], border=(180, 90, 120))


def sign_card(key, lines, center, cam_pos, w, h, colors=None, bg=(250, 248, 240)):
    n = np.array(cam_pos, np.float32) - np.array(center, np.float32); n[1] *= 0.3; n /= np.linalg.norm(n) + 1e-9
    return S.card(key, lines, center, w, h, normal=tuple(float(v) for v in n), bg=bg, colors=colors, border=(60, 50, 40))


def hold_sign(big, c2, p, img, w_px, tilt=0.0):
    """a hand-held card drawn over the frame at the projection of world point p (it is always in front of the holder)"""
    from PIL import Image
    x, y = V.project(c2, p)
    im = Image.fromarray(np.asarray(img)[..., :3] if np.asarray(img).ndim == 3 else np.asarray(img))
    h_px = int(w_px * im.height / im.width)
    im = im.resize((w_px, h_px), Image.NEAREST).convert('RGBA').rotate(tilt, expand=True, resample=Image.NEAREST)
    a = np.asarray(im)
    H_, W_ = big.shape[:2]
    x0, y0 = int(x - a.shape[1] / 2), int(y - a.shape[0] / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W_, x0 + a.shape[1]), min(H_, y0 + a.shape[0])
    if xb <= xa or yb <= ya: return
    sub = a[ya - y0:yb - y0, xa - x0:xb - x0]
    m = sub[..., 3:4] / 255.0
    big[ya:yb, xa:xb] = (big[ya:yb, xa:xb] * (1 - m) + sub[..., :3] * m).astype(np.uint8)


# ------------------------------------------------------------------ heroes
def vsit(t, n=None, f=None, expr=None, **kw):
    P = dict(F.VPOSE['sit'])
    if n: P['n'] = n
    if f: P['f'] = f
    return KIT.valera(t, P_(VSEAT, t), P, flip=False, base=(0.4, 0.0), outfit='street', expr=expr, **kw)


def zina(t, expr='smug', look=0.6, **kw):
    return KIT.zina(t, P_(ST_['zina'], t), expr, look=look, flip=True, pose='sit', **kw)


def lyuba(t, expr='normal', look=0.5, **kw):
    return KIT.lyuba(t, P_(ST_['lyuba'], t), expr, look=look, flip=True, pose='sit', **kw)


def gena(t, expr='normal', n=None, **kw):
    P = dict(F.VPOSE['sit'])
    if n: P['n'] = n
    return KIT.gena(t, P_(FLOOR(ST_['gena']), t), P, flip=False, expr=expr, **kw)


def kolyan(t, n=None, expr='normal', **kw):
    P = dict(F.VPOSE['sit']); P['n'] = n or (6.0, 14.5); P['f'] = (5.0, 14.8)
    return KIT.kolyan(t, P_(FLOOR(ST_['kolyan']), t), P, flip=True, expr=expr, **kw)


CATP = (0.6, 1.22, -2.85)                           # the cat sits on top of a seat back


def cat(t):
    return KIT.cat(t, P_(CATP, t), pose='sit')


def everyone(t, skip=()):
    out = []
    if 'zina' not in skip: out.append(zina(t))
    if 'lyuba' not in skip: out.append(lyuba(t))
    if 'gena' not in skip: out.append(gena(t))
    if 'valera' not in skip: out.append(vsit(t))
    if 'cat' not in skip: out.append(cat(t))
    if 'kolyan' not in skip: out.append(kolyan(t))
    return out


# ------------------------------------------------------------------ frame
def street_light(big, t):
    """passing street lamps sweep warm light through the cabin"""
    if not moving(t): return
    p = (t * 0.85) % 1.0
    k = math.exp(-((p - 0.5) / 0.12) ** 2) * 0.16
    if k > 0.01:
        f = big.astype(np.float32); f *= np.array((1 + k, 1 + k * 0.8, 1 + k * 0.4), np.float32)
        big[:] = np.clip(f, 0, 255).astype(np.uint8)


def shot(cam, t, spr, extra_dyn=(), **kw):
    dyn = [S.windows(travel(t), depot=not moving(t))] + list(extra_dyn)
    big = KIT.shot(BUS, cam, t, spr, dyn=dyn, warm=0.0, sat=1.28, dust=False, **kw)
    street_light(big, t)
    return big


def bump_cam(keys, u, seed, t, hand=0.01):
    cam = R.cine(keys, u, hand=hand, seed=seed)
    if moving(t):
        cam = R.cine([(k[0], (k[1][0], k[1][1] + 0.01 * math.sin(t * 23) + 0.006 * math.sin(t * 41), k[1][2]), k[2], k[3]) for k in keys], u,
                     hand=hand, seed=seed)
    return cam


# ------------------------------------------------------------------ shots
def r_hook(t, u):
    """«Передайте за проезд!» — Valera on the back bench, 500 held high, the aisle and the passengers' heads in front"""
    tg = (VSEAT[0], 1.3, VSEAT[2])
    keys = [KV(0.0, (0.2, 1.32, -3.0), tg, 2.0), KV(1.6, (0.2, 1.3, -3.15), tg, 1.75)]
    cam = bump_cam(keys, u, 1, t)
    spr = everyone(t, skip=('valera', 'zina', 'kolyan')) + [vsit(t, n=(4.0, 26.0 + 0.6 * math.sin(t * 9)), prop_n=banknote)]
    return shot(cam, t, spr, focus=V.dist(cam, tg), dof=0.25)


def r_pass(t, u):
    """the note goes forward hand to hand: Valera → Gena → Lyuba → Zina; the camera rushes up the aisle with it"""
    chain = [(VSEAT[0] + 0.15, 1.45, VSEAT[2] + 0.1), (ST_['gena'][0] + 0.3, 1.3, ST_['gena'][2] + 0.15),
             (ST_['lyuba'][0] + 0.3, 1.3, ST_['lyuba'][2] + 0.15), (ST_['zina'][0] + 0.3, 1.25, ST_['zina'][2] + 0.2)]
    k = min(2.999, u / 0.85 * 3.0); i = int(k); f = sm(k - i)
    p = [chain[i][j] + (chain[i + 1][j] - chain[i][j]) * f for j in range(3)]
    p[1] += 0.12 * math.sin(math.pi * f)
    cpos = (0.22, 1.42, -1.25)
    cam = R.cine([KV(0.0, cpos, (p[0] * 0.5, 1.12, p[2]), 1.9)], 0.0, hand=0.01, seed=2)
    spr = [zina(t, 'normal'), lyuba(t, 'joy'), gena(t, 'normal', n=(5.5, 19.0)), vsit(t), cat(t)]
    return shot(cam, t, spr, extra_dyn=[note_card(tuple(p), cpos)], whip=0.35 * (1 - abs(u / 0.85 - 0.5) * 2))


def r_zina(t, u):
    """«Пятьсот?! С пятисот сдачи нет!» — Zina in the front row turns round, the note in her fist"""
    tg = (ST_['zina'][0] + 0.05, 1.12, ST_['zina'][2] + 0.2)
    keys = [KV(0.0, (0.25, 1.25, -1.45), tg, 1.75), KV(2.6, (0.22, 1.22, -1.55), tg, 1.5)]
    cam = bump_cam(keys, u, 3, t, 0.008)
    P = dict(n=(7.5, 10.5 + 0.8 * math.sin(t * 10)))
    spr = [zina(t, 'angry', look=0.7, hand_n=F.H(*P['n']), prop_n=banknote), lyuba(t, 'shock')]
    return shot(cam, t, spr, focus=V.dist(cam, tg), dof=0.35)


def r_stop(t, u):
    """«Тогда — на остановочке!» — Valera points forward, commanding"""
    tg = (VSEAT[0] - 0.1, 1.3, VSEAT[2])
    keys = [KV(0.0, (0.22, 1.35, -3.1), tg, 1.8), KV(2.0, (0.2, 1.33, -3.25), tg, 1.55)]
    cam = bump_cam(keys, u, 4, t, 0.008)
    spr = [vsit(t, n=(9.0, 19.0)), gena(t, 'normal'), cat(t)]
    return shot(cam, t, spr, focus=V.dist(cam, tg), dof=0.35)


def r_sign(t, u):
    """Kolyan, silent, lifts a card over his shoulder: «ОСТАНОВКА — ПО ПИСЬМЕННОМУ ЗАЯВЛЕНИЮ»"""
    kp = ST_['kolyan']
    tg = (kp[0] + 0.15, 1.5, kp[2])
    cpos = (0.25, 1.3, -1.15)
    keys = [KV(0.0, cpos, tg, 1.9), KV(0.95, (0.25, 1.3, -1.1), tg, 1.7)]
    cam = R.cine(keys, u, hand=0.006, seed=5)
    up = sm(u / 0.35)
    c = (kp[0] + 0.05, 1.4 + 0.42 * up, kp[2] - 0.12)
    spr = [kolyan(t, n=(8.0, 18.0 + 5.0 * up), expr='squint')]
    img = S.L.plate(62, 44, ['ОСТАНОВКА —', 'ПО ПИСЬМЕННОМУ', 'ЗАЯВЛЕНИЮ'], bg=(250, 248, 240), colors=[L_INK, (186, 30, 34), L_INK],
                    border=(60, 50, 40), pad=1.2)

    def ex(big, zb, c2):
        hold_sign(big, c2, c, img, 520, tilt=-4 + 3 * math.sin(t * 7))
    return shot(cam, t, spr, extra=ex, focus=V.dist(cam, tg), dof=0.3)


L_INK = (34, 30, 30)


def r_form(t, u):
    """«Остановка — по заявлению. В двух экземплярах.» — Lyuba turns round and hands a form back over the seat"""
    tg = (ST_['lyuba'][0] + 0.1, 1.08, ST_['lyuba'][2] + 0.2)
    keys = [KV(0.0, (0.25, 1.25, -2.35), tg, 1.75), KV(2.9, (0.22, 1.22, -2.42), tg, 1.5)]
    cam = bump_cam(keys, u, 6, t, 0.008)
    spr = [lyuba(t, 'joy', look=0.8, hand_n=F.H(7.5, 11.0), prop_n=paper), gena(t, 'normal')]
    return shot(cam, t, spr, focus=V.dist(cam, tg), dof=0.35)


def r_write(t, u):
    """the form on Valera's knee, he scribbles «Прошу остановить на остановочке»"""
    c = (VSEAT[0] + 0.05, 0.72, VSEAT[2] + 0.35)
    cpos = (c[0] + 0.02, c[1] + 0.42, c[2] + 0.3)
    cam = R.cine([KV(0.0, cpos, c, 0.6), KV(0.75, (cpos[0], cpos[1] - 0.02, cpos[2] - 0.03), c, 0.54)], u, hand=0.004, seed=7)
    n = int(min(4, u / 0.75 * 5))
    lines = ['ЗАЯВЛЕНИЕ', 'прошу', 'остановить', 'на остановочке', 'ВАЛЕРА'][:max(1, n + 1)] + [' '] * (4 - n)
    form = S.card(f'wr{n}', lines, c, 0.3, 0.34, normal=(0, 0.75, 0.66), colors=[L_INK] + [(40, 60, 150)] * 4, border=(150, 140, 120))

    def ex(big, zb, c2):                                                     # the pen tip running along the last line
        x, y = V.project(c2, (c[0] - 0.1 + 0.2 * ((u * 3.0) % 1.0), c[1] + 0.03 - 0.05 * n, c[2] + 0.04 - 0.05 * n))
        x, y = int(x), int(y)
        big[max(0, y - 160):y, max(0, x - 6):x + 6] = (40, 80, 200)
        big[max(0, y - 20):y, max(0, x - 3):x + 3] = (30, 30, 34)
    return shot(cam, t, [], extra_dyn=[form], extra=ex)


def r_seal(t, u):
    """«Без печати — недействительно!» — Zina holds the form up to Kolyan's back, a finger on the empty corner"""
    tg = (ST_['zina'][0] + 0.1, 1.14, ST_['zina'][2] + 0.2)
    keys = [KV(0.0, (0.28, 1.25, -1.45), tg, 1.8), KV(2.5, (0.25, 1.22, -1.55), tg, 1.55)]
    cam = bump_cam(keys, u, 8, t, 0.008)
    spr = [zina(t, 'angry', look=-0.4, hand_n=F.H(7.5, 11.0), prop_n=paper), lyuba(t, 'normal')]
    return shot(cam, t, spr, focus=V.dist(cam, tg), dof=0.35)


def r_stamp(t, u):
    """Kolyan slams the stamp onto the form on the dashboard: «ОДОБРЕНО»"""
    c = (0.55, 0.962, -0.12)
    cpos = (0.6, 1.32, -0.52)
    cam = R.cine([KV(0.0, cpos, c, 0.62)], 0.0, hand=0.004, seed=9)
    down = 1.0 - min(1.0, abs(u - 0.18) / 0.18)
    sy = c[1] + 0.02 + 0.25 * (1 - down) if u < 0.18 else c[1] + 0.02 + 0.25 * min(1.0, (u - 0.18) / 0.2)
    sc = R.Scene()
    R.box(sc, c[0] - 0.05, sy, c[2] - 0.04, c[0] + 0.05, sy + 0.03, c[2] + 0.04, (60, 60, 66))
    R.box(sc, c[0] - 0.02, sy + 0.03, c[2] - 0.02, c[0] + 0.02, sy + 0.08, c[2] + 0.02, (150, 40, 40))
    R.box(sc, c[0] - 0.035, sy + 0.08, c[2] - 0.035, c[0] + 0.035, sy + 0.11, c[2] + 0.035, (190, 50, 50))
    stamp = (S.L.merge(None, sc), (0, 0, 0))
    form = S.card('formS', ['ЗАЯВЛЕНИЕ', 'прошу остановить', 'на остановочке', 'ВАЛЕРА'], (c[0], c[1], c[2]), 0.3, 0.22, normal=(0, 1, 0),
                  colors=[L_INK] + [(40, 60, 150)] * 3, border=(150, 140, 120), up=(0, 0, 1))
    dyn = [form, stamp]
    if u > 0.18:
        dyn.append(S.card('ok', ['ОДОБРЕНО'], (c[0] + 0.04, c[1] + 0.003, c[2] + 0.03), 0.15, 0.06, normal=(0, 1, 0), bg=(250, 248, 240),
                          colors=[(200, 30, 40)], border=(200, 30, 40), up=(0, 0, 1)))
    return shot(cam, t, [], extra_dyn=dyn)


def r_twist(t, u):
    """the brakes — everyone lurches forward — outside: the depot, rows of identical yellow «13»s; Kolyan's card «КОНЕЧНАЯ. ПАРК»"""
    tg = (0.0, 1.05, -3.4)
    cpos = (0.18, 1.55, -1.15)
    keys = [KV(0.0, cpos, tg, 2.4), KV(1.5, (0.18, 1.52, -1.3), tg, 2.2)]
    cam = R.cine(keys, u, hand=0.02 if u < 0.5 else 0.008, seed=10)
    up = sm((u - 0.4) / 0.3)
    kp = ST_['kolyan']
    c = (kp[0] + 0.25, 1.2 + 0.4 * up, kp[2] - 0.15)
    spr = everyone(t, skip=('kolyan',)) + [kolyan(t, n=(4.5, 16.0 + 9.0 * up), expr='blissful')]
    for s_ in spr: s_['eps'] = 0.15
    dyn = []
    return shot(cam, t, spr, extra_dyn=dyn, focus=V.dist(cam, tg), dof=0.15)


def r_shout(t, u):
    """«Конечная?! Двадцать лет в армии — я так не служил!» — Valera jumps up from the back bench"""
    vp = (VSEAT[0], 0.0, -3.78)
    tg = (vp[0], 1.35, vp[2])
    keys = [KV(0.0, (0.2, 1.42, -2.45), tg, 2.4), KV(3.8, (0.2, 1.42, -2.7), tg, 2.0)]
    cam = R.cine(keys, u, hand=0.01, seed=11)
    P = dict(F.VPOSE['shout']); P['n'] = (6.0, 24.5 + 0.8 * math.sin(t * 11))
    spr = [KIT.valera(t, vp, P, flip=False, base=(0.4, 0.0), outfit='street'), cat(t)]
    return shot(cam, t, spr, focus=V.dist(cam, tg), dof=0.3)


def r_back(t, u):
    """«Теперь послужишь. Пиши обратно.» — Zina hands back a NEW form «ЗАЯВЛЕНИЕ НА ОБРАТНЫЙ ПРОЕЗД»"""
    tg = (ST_['zina'][0] + 0.15, 1.14, ST_['zina'][2])
    cpos = (0.28, 1.22, -1.45)
    keys = [KV(0.0, cpos, tg, 1.8), KV(2.3, (0.25, 1.2, -1.55), tg, 1.55)]
    cam = R.cine(keys, u, hand=0.006, seed=12)
    c = (ST_['zina'][0] + 0.42, 1.12, ST_['zina'][2] + 0.12)
    spr = [zina(t, 'smug', look=0.6, hand_n=F.H(7.5, 15.5)), lyuba(t, 'joy')]
    return shot(cam, t, spr, extra_dyn=[sign_card('form2', ['ЗАЯВЛЕНИЕ', 'НА ОБРАТНЫЙ', 'ПРОЕЗД'], c, cpos, 0.26, 0.32,
                                                  colors=[L_INK, (186, 30, 34), (186, 30, 34)])], focus=V.dist(cam, tg), dof=0.35)


def r_button(t, u):
    """«А сдачу — тоже заявлением.» — the cat on its seat, a bus ticket stuck to its paw, to camera"""
    cp = CATP
    tg = (cp[0], cp[1] + 0.25, cp[2])
    cpos = (cp[0] - 0.35, cp[1] + 0.35, cp[2] + 0.75)
    keys = [KV(0.0, cpos, tg, 0.85), KV(2.7, (cpos[0], cpos[1] - 0.02, cpos[2] - 0.08), tg, 0.78)]
    cam = R.cine(keys, u, hand=0.004, seed=13)
    tk = S.card('ticket', ['БИЛЕТ', '№ 000013'], (cp[0] + 0.12, cp[1] + 0.1, cp[2] + 0.12), 0.12, 0.08, normal=(-0.2, 0.2, 1.0),
                bg=(250, 236, 160), colors=[L_INK, (186, 30, 34)], border=(150, 130, 90))
    return shot(cam, t, [cat(t)], extra_dyn=[tk], focus=V.dist(cam, tg), dof=0.6)


SHOT = dict(hook=r_hook, pass_=r_pass, zina=r_zina, stop=r_stop, sign=r_sign, form=r_form, write=r_write, seal=r_seal, stamp=r_stamp,
            twist=r_twist, shout=r_shout, back=r_back, button=r_button)
SHOT['pass'] = r_pass


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 3, ['ПЕРЕДАЙТЕ', 'ЗА ПРОЕЗД!'], hook_t=(0.06, 2.0), hook_y=150,
              stickers=[(O.sticker('СДАЧИ НЕТ', fg=(255, 120, 120), size=80), T0['zina'] + 1.0, T0['stop'], 540, 380),
                        (O.sticker('2 ЭКЗЕМПЛЯРА', fg=(255, 236, 120), size=64), T0['form'] + 1.6, T0['write'], 540, 380),
                        (O.sticker('КОНЕЧНАЯ', fg=(255, 120, 120), size=96), T0['twist'] + 0.55, T0['shout'] + 0.5, 540, 380)],
              flashes=[TL.TWIST + 0.5], mosaics=[T0['sign'], T0['write']], cap_y={'write': 1640, 'stamp': 1640}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
