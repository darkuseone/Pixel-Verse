"""3D-скетч 15 «ОТКРОЙ! ЭТО Я!» (Валера и кот 3D, неделя 3 «Новые тарифы», серия 4, 20.12.2026). Three.js world, v2 post chain.
Night, −25. The steel door slams behind Valera — vest, trackpants, slippers: «Ключи! Дома!» — the intercom «КЛЮЧ-СИТИ»: «Сорок три… Кот
дома!» — the cat on a stool at the handset: «Кто там?» — «Я! Валера! Открывай!» — «Валера в тапках на мороз не ходит. Докажите.» — salute in
the snow: «Двадцать лет в армии!» — the keys hanging on the hook right above the cat: «Пароль неверный.» — «А какой пароль?!» — TWIST: «Колбаса.
Докторская. Ларёк — за углом.» — at the kiosk: «Докторскую! Кило! Это пароль!» — home, frosted, with the sausage: «Добро пожаловать
домой, Валера.» CUT."""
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
V.comic()
R.SPRITE_Z = True

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ДАЛЬШЕ: СОБРАНИЕ ЖИЛЬЦОВ!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'panic'), ('panel', 0, 'normal'), ('valera', 0, 'shout'), ('slippers', 0, 'sad'),
                                         ('salute', 0, 'proud'), ('valera2', 0, 'panic'), ('deal', 0, 'stunned'), ('kiosk', 0, 'shout'),
                                         ('button', 0, 'tired')]})
ROOM = S.build()
POST = W.Post(KIT)
cine = POST.cine
FROST = (0.84, 0.92, 1.1)


def sausage2d(L_, h):
    hx, hy = h
    F.cap(L_, (hx - 2.2, hy - 0.4), (hx + 2.2, hy - 0.4), 0.75, 0.75, (214, 130, 130))
    F.cap(L_, (hx - 1.6, hy - 0.6), (hx + 1.4, hy - 0.6), 0.18, 0.18, (236, 170, 170))
    for k in (-2.3, 2.3): F.cap(L_, (hx + k, hy - 0.4), (hx + k * 1.08, hy - 0.4), 0.3, 0.3, (200, 180, 120))


def valera(t, pos, pose='stand', frost=True, **kw):
    kw.setdefault('base', (0.6, 0.0))
    sp = KIT.valera(t, pos, pose, outfit='home', **kw)
    sp['tint'] = FROST if frost else (0.96, 0.95, 0.96); sp['side'] = None
    return sp


def cat(t, pos=S.CATS, pose='sit', **kw):
    sp = KIT.cat(t, pos, pose=pose, **kw)
    sp['tint'] = (1.0, 0.96, 0.9); sp['side'] = None
    return sp


def raisa(t, pos=S.RAISA, sausage=False):
    kw = dict(hand_n=F.H(3.6, 14.5), prop_n=sausage2d) if sausage else {}
    sp = KIT.raisa(t, pos, 'smug', look=0.5, pose='stand', **kw)
    sp['tint'] = (1.0, 0.98, 0.92); sp['side'] = None
    return sp


_FL = np.random.default_rng(5).random((170, 4)).astype(np.float32)


def snow(big, t, k=1.0):
    """falling flakes, three depth layers, the wind pushing them right"""
    H, Wd = big.shape[:2]
    for x0, y0, d, ph in _FL:
        sp = 0.35 + 0.9 * d
        y = ((y0 + t * 0.09 * sp) % 1.0) * H
        x = ((x0 + t * 0.03 * sp + 0.015 * math.sin(t * 1.7 + ph * 6)) % 1.0) * Wd
        r = 1.5 + 4.5 * d
        yy, xx = int(y), int(x)
        y0_, y1_, x0_, x1_ = max(0, yy - int(r)), min(H, yy + int(r) + 1), max(0, xx - int(r)), min(Wd, xx + int(r) + 1)
        if y1_ <= y0_ or x1_ <= x0_: continue
        a = (0.35 + 0.55 * d) * k
        big[y0_:y1_, x0_:x1_] = (big[y0_:y1_, x0_:x1_] * (1 - a) + np.array((240, 246, 255)) * a).astype(np.uint8)


def shot(cam, t, spr, out=True, **kw):
    ex = (lambda big, zb, c2: snow(big, t)) if out else None
    return POST.shot(ROOM, cam, t, spr, look=kw.pop('look', 'night'), night=True, extra=ex, sat=1.15, **kw)


# ------------------------------------------------------------------ shots
VP = S.VP


def r_hook(t, u):
    """«Ключи! Дома!» — the steel door slams, Valera in vest and slippers slaps his pockets; snow, the lamp over the door"""
    tg = (VP[0] - 0.3, 1.35, VP[2])
    cam = cine([KV(0.0, (VP[0] + 0.1, 1.25, VP[2] + 1.6), tg, 1.5), KV(1.72, (VP[0] - 0.05, 1.3, VP[2] + 1.35), tg, 1.3)], u,
               hand=0.012 + (0.03 if u < 0.25 else 0.0), seed=1)
    p = (VP[0] - 0.35, 0.0, VP[2] - 0.1)
    return shot(cam, t, [valera(t, p, 'shiver' if u > 0.9 else 'shrug')], whip=V.whip_in(u, 0.1))


def r_panel(t, u):
    """«Сорок три…» — insert: his finger on the keypad of «КЛЮЧ-СИТИ», the display «43»"""
    tg = (S.PANEL[0], S.PANEL[1] - 0.05, S.PANEL[2])
    cam = cine([KV(0.0, (S.PANEL[0] - 0.2, 1.45, S.PANEL[2] + 0.75), tg, 0.62, 1), KV(1.45, (S.PANEL[0] - 0.1, 1.4, S.PANEL[2] + 0.62), tg, 0.55, 1)],
               u, hand=0.004, seed=2)
    return shot(cam, t, [], focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.1))


def r_dial(t, u):
    """«…Кот дома!» — Valera at the panel, shivering, waiting, snow on his ushanka"""
    tg = (VP[0], 1.3, VP[2])
    cam = cine([KV(0.0, (VP[0] + 1.3, 1.35, VP[2] + 1.3), tg, 1.5), KV(1.42, (VP[0] + 1.15, 1.35, VP[2] + 1.15), tg, 1.35)], u,
               hand=0.008, seed=3)
    return shot(cam, t, [valera(t, VP, 'shiver', flip=True)], whip=V.whip_in(u, 0.12))


def r_cat(t, u):
    """«Кто там?» — the warm hallway: the cat on the stool next to the handset, deadpan"""
    tg = (S.CATS[0], 0.85, S.CATS[2])
    cam = cine([KV(0.0, (31.35, 0.95, 0.95), tg, 1.0), KV(0.83, (31.25, 0.92, 0.85), tg, 0.9)], u, hand=0.004, seed=4)
    return shot(cam, t, [cat(t)], out=False, look='night', focus=V.dist(cam, tg), dof=0.35, whip=V.whip_in(u, 0.12))


def r_valera(t, u):
    """«Я! Валера! Открывай!» — close at the grill, shouting, breath steam"""
    tg = (VP[0], 1.6, VP[2])
    cam = cine([KV(0.0, (VP[0] - 0.55, 1.55, VP[2] + 1.05), tg, 1.15), KV(2.37, (VP[0] - 0.45, 1.55, VP[2] + 0.9), tg, 1.0)], u,
               hand=0.008, seed=5)
    return shot(cam, t, [valera(t, VP, 'shout', flip=True)], focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


def r_cat2(t, u):
    """«Валера в тапках на мороз не ходит.» — the cat, chin up, the handset by its ear"""
    tg = (S.CATS[0], 0.95, S.CATS[2])
    cam = cine([KV(0.0, (30.9, 1.0, 0.55), tg, 0.85), KV(1.85, (30.95, 1.0, 0.45), tg, 0.75)], u, hand=0.004, seed=6)
    return shot(cam, t, [cat(t)], out=False, focus=V.dist(cam, tg), dof=0.35, whip=V.whip_in(u, 0.12))


def r_slippers(t, u):
    """«Докажите.» — insert: his slippers sinking in the snow, toes curling"""
    tg = (VP[0], 0.25, VP[2])
    cam = cine([KV(0.0, (VP[0] + 0.3, 0.45, VP[2] + 1.25), tg, 0.75, 1.9), KV(1.67, (VP[0] + 0.25, 0.45, VP[2] + 1.1), tg, 0.68, 1.9)], u,
               hand=0.004, seed=7)
    return shot(cam, t, [valera(t, VP, 'shiver', flip=True)], focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


def r_salute(t, u):
    """«Двадцать лет в армии!» — low angle, salute in the blizzard, the block and its windows towering behind"""
    tg = (VP[0], 1.5, VP[2])
    cam = cine([KV(0.0, (VP[0] + 0.15, 1.0, VP[2] + 1.9), tg, 1.9), KV(2.03, (VP[0] + 0.1, 1.05, VP[2] + 1.65), tg, 1.75)], u, hand=0.006,
               seed=8)
    return shot(cam, t, [valera(t, VP, 'proud')], whip=V.whip_in(u, 0.12))


def r_keys(t, u):
    """«Пароль неверный.» — the cat; slow tilt up: Valera's keys «ВАЛЕРА» hang on the hook right above its head"""
    tg0, tg1 = (S.CATS[0], 0.85, S.CATS[2]), (S.KEYS[0] + 0.1, 1.02, S.KEYS[2])
    cam = cine([KV(0.0, (31.2, 1.0, 0.6), tg0, 1.0), KV(1.59, (31.0, 1.15, 0.45), tg1, 0.95)], u, hand=0.004, seed=9)
    return shot(cam, t, [cat(t)], out=False, whip=V.whip_in(u, 0.12))


def r_valera2(t, u):
    """«А какой пароль?!» — Valera hugging himself, icicles on the canopy, steam"""
    tg = (VP[0], 1.45, VP[2])
    cam = cine([KV(0.0, (VP[0] + 0.9, 1.5, VP[2] + 1.1), tg, 1.3), KV(1.51, (VP[0] + 0.8, 1.5, VP[2] + 1.0), tg, 1.15)], u, hand=0.01,
               seed=10)
    return shot(cam, t, [valera(t, VP, 'shiver', flip=True)], focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


def r_twist(t, u):
    """TWIST: the cat leans to the handset, eyes half shut — «Колбаса.» Flash"""
    tg = (S.CATS[0], 0.9, S.CATS[2])
    cam = cine([KV(0.0, (31.0, 0.95, 0.65), tg, 1.1), KV(2.2, (30.85, 0.93, 0.25), tg, 0.75)], u,
               hand=0.006 + (0.02 if 0.45 < u < 0.75 else 0.0), seed=11)
    fl = max(0.0, 1 - abs(u - 0.6) / 0.12) * 0.7
    return shot(cam, t, [cat(t, lid=0.6)], out=False, flash=fl, whip=V.whip_in(u, 0.14))


def r_deal(t, u):
    """«Докторская.» — Valera at the panel, jaw dropped"""
    tg = (VP[0], 1.6, VP[2])
    cam = cine([KV(0.0, (VP[0] - 0.4, 1.6, VP[2] + 0.95), tg, 1.0), KV(1.3, (VP[0] - 0.35, 1.6, VP[2] + 0.85), tg, 0.9)], u, hand=0.006, seed=12)
    return shot(cam, t, [valera(t, VP, 'stand', flip=True)], focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


def r_corner(t, u):
    """«Ларёк — за углом.» — the camera swings off him round the corner: the kiosk «ПРОДУКТЫ 24 ЧАСА» glowing in the snow"""
    k = S.KIOSK
    cam = cine([KV(0.0, (-5.4, 1.6, -0.2), (VP[0], 1.3, VP[2]), 3.2), KV(0.5, (-5.4, 1.6, -0.2), (VP[0], 1.3, VP[2]), 3.2),
                KV(1.85, (-5.0, 1.65, -0.1), (k[0], 1.4, k[1] + 0.6), 2.6)], u, hand=0.01, seed=13)
    return shot(cam, t, [valera(t, VP, 'stand', flip=True), raisa(t)], whip=V.whip_in(u, 0.12))


def r_kiosk(t, u):
    """«Докторскую! Кило! Это пароль!» — at the window: Valera in slippers shouting, Raisa hands out the sausage, «2026 РУБ/КГ»"""
    tg = (S.KIOSK[0] + 0.05, 1.5, S.KIOSK[1] + 1.2)
    cam = cine([KV(0.0, (S.KIOSK[0] + 1.3, 1.55, S.KIOSK[1] + 4.4), tg, 2.7), KV(3.99, (S.KIOSK[0] + 1.15, 1.55, S.KIOSK[1] + 4.1), tg, 2.5)],
               u, hand=0.008, seed=14)
    return shot(cam, t, [valera(t, S.VK, 'shout', flip=True), raisa(t, sausage=u > 2.2)], whip=V.whip_in(u, 0.12))


def r_button(t, u):
    """«Добро пожаловать домой, Валера.» — the hallway: Valera frosted white with the sausage, the cat on the stool, the keys above it"""
    tg = (31.05, 1.0, -0.75)
    cam = cine([KV(0.0, (32.3, 1.3, 1.15), tg, 1.9), KV(3.42, (32.2, 1.28, 1.0), tg, 1.75)], u, hand=0.005, seed=15)
    v = valera(t, S.VH, 'stand', expr='tired', hand_n=F.H(3.6, 14.5), prop_n=sausage2d)
    v['tint'] = (0.78, 0.88, 1.15)
    return shot(cam, t, [v, cat(t)], out=False, whip=V.whip_in(u, 0.12))


SHOT = dict(hook=r_hook, panel=r_panel, dial=r_dial, cat=r_cat, valera=r_valera, cat2=r_cat2, slippers=r_slippers, salute=r_salute,
            keys=r_keys, valera2=r_valera2, twist=r_twist, deal=r_deal, corner=r_corner, kiosk=r_kiosk, button=r_button)


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 1, ['КЛЮЧИ ДОМА!'], hook_t=(0.06, 2.0), hook_y=150,
              stickers=[(O.sticker('-25°', fg=(140, 210, 255), size=84), T0['dial'] + 0.2, T0['cat'], 540, 380),
                        (O.sticker('КЛЮЧИ ВОТ ЖЕ!', fg=(255, 220, 90), size=60), T0['keys'] + 0.7, T0['valera2'], 540, 380),
                        (O.sticker('ПАРОЛЬ: КОЛБАСА', fg=(255, 120, 100), size=60), TL.TWIST + 0.35, T0['corner'], 540, 380)],
              flashes=[TL.TWIST + 0.6], mosaics=[T0['cat'], T0['kiosk']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
