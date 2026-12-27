"""3D-скетч 17 «ВАЙ-ФАЙ ПОДОРОЖАЛ» (Валера и кот 3D, неделя 3 «Новые тарифы», серия 6, 20.12.2026). Three.js world, v2 post chain.
Day, Valera's living room (k3d12). The bill «ИНТЕРНЕТ 1000 РУБ/МЕС»: «Интернет — тыща в месяц?! Отключаю! Буду на соседском.» — the phone:
GENA_TRAKTOR_5G, «Один-два-три-четыре-пять… Есть!» — the cat: «Гена качает. Гена всегда качает.» — «Тогда Зина! «Пирожки»… Не то!
«Внуки»… Не то!» — TWIST: every neighbour's network says «нет интернета», only VALERA_DOM: 23 devices. «Это… мой?» — the rug drops
(again): Gena's flat, the whole entrance on phones: «Николаич, спасибо за пароль! Весь подъезд сидит!» — the note under the router
«ПАРОЛЬ: ДВАДЦАТЬЛЕТВАРМИИ» — the cat: «Вот почему медленно. Двадцать лет в армии.» CUT."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import math
import numpy as np
from PIL import Image, ImageDraw
import gl3d
gl3d.enable(hi=2)
import stage as ST
import r3d as R
import overlays as O
from episode import Episode
from props import folk as F
from props import vikit as K
from props import vik3d as V
from props import rusigns as RS
import w3kit as W
import set as S
import timeline as TL

ZOOM = 1.5


def KV(t, p, g, v, z=None): return W.KV(t, p, g, v * (ZOOM if z is None else z))


V.MID = 0.85
V.comic()
R.SPRITE_Z = True

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ДАЛЬШЕ: НОВЫЙ ГОД!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'shout'), ('router', 0, 'command'), ('phone', 0, 'smug'), ('yes', 0, 'joy'),
                                         ('type', 0, 'angry'), ('twist', 0, 'stunned'), ('rug', 0, 'shock'), ('button', 0, 'defeated')]})
ROOM = S.build()
POST = W.Post(KIT)
cine = POST.cine
VS = S.VS
CATS = (0.45, S.SOFA_Y, -2.15)


# ------------------------------------------------------------------ props
def bill2d(L_, h):
    hx, hy = h
    F.cap(L_, (hx, hy - 3.6), (hx, hy - 0.6), 1.25, 1.25, (250, 250, 244))
    F.cap(L_, (hx - 0.7, hy - 3.7), (hx + 0.7, hy - 3.7), 0.16, 0.16, (40, 40, 44))
    F.cap(L_, (hx - 0.7, hy - 2.2), (hx + 0.7, hy - 2.2), 0.32, 0.32, (220, 40, 40))
    F.cap(L_, (hx - 0.7, hy - 1.2), (hx + 0.4, hy - 1.2), 0.13, 0.13, (60, 60, 64))


def phone2d(L_, h):
    hx, hy = h
    F.cap(L_, (hx, hy - 1.3), (hx, hy + 0.3), 0.75, 0.75, (30, 30, 34))
    F.cap(L_, (hx, hy - 1.15), (hx, hy + 0.15), 0.55, 0.55, (120, 200, 255))


def valera(t, pos, pose='stand', **kw):
    kw.setdefault('base', (0.6, 0.0))
    sp = KIT.valera(t, pos, pose, outfit='home', **kw)
    sp['tint'] = (1.0, 0.98, 0.96); sp['side'] = None
    return sp


def vsit(t, prop=None, **kw):
    """Valera on the sofa; prop 'bill' / 'phone' in the near hand"""
    if prop == 'bill': kw.update(hand_n=F.H(5.4, 19.0), prop_n=bill2d)
    if prop == 'phone': kw.update(hand_n=F.H(4.6, 15.0), prop_n=phone2d)
    return valera(t, VS, 'sit', **kw)


def cat(t, pos=CATS, **kw):
    sp = KIT.cat(t, pos, pose='sit', **kw)
    sp['tint'] = (1.0, 0.97, 0.92); sp['side'] = None
    return sp


def gena(t, pos=S.GENA, expr='joy', pose='hips', **kw):
    sp = KIT.gena(t, pos, F.VPOSE[pose], expr=expr, hat=False, **kw)
    sp['tint'] = (1.0, 0.98, 0.95); sp['side'] = None
    return sp


def granny(who, t, pos, expr='joy', **kw):
    kw.update(hand_n=F.H(3.6, 15.5), prop_n=phone2d)
    sp = getattr(KIT, who)(t, pos, expr=expr, **kw)
    sp['tint'] = (1.0, 0.98, 0.95); sp['side'] = None
    return sp


def shot(cam, t, spr, rug=0.0, gk=0.0, **kw):
    return POST.shot(ROOM, cam, t, spr, look=kw.pop('look', 'day'), dyn=[S.rug_dyn(rug)], sat=1.15,
                     lights=dict(points=S.gena_lights(gk)), **kw)


# ------------------------------------------------------------------ the phone (screen space)
_F = {}


def font(n):
    if n not in _F: _F[n] = RS._font(n)
    return _F[n]


NETS = ['ZINA_PIROZHKI', 'GENA_TRAKTOR_5G', 'UK_VSE_VIDIT', 'VALERA_DOM']


def phone_img(state, u):
    W_, H_ = 620, 1160
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W_ - 1, H_ - 1], 70, fill=(24, 24, 28), outline=(70, 70, 78), width=6)
    sx0, sy0, sx1, sy1 = 28, 70, W_ - 28, H_ - 70
    d.rounded_rectangle([sx0, sy0, sx1, sy1], 40, fill=(244, 246, 250))
    d.rounded_rectangle([W_ // 2 - 70, 26, W_ // 2 + 70, 46], 10, fill=(10, 10, 12))
    f1, f2, f3 = font(46), font(27), font(22)
    d.text((sx0 + 34, sy0 + 34), 'Wi-Fi', font=f1, fill=(20, 24, 34))
    d.rounded_rectangle([sx1 - 130, sy0 + 40, sx1 - 34, sy0 + 92], 26, fill=(60, 200, 100))
    d.ellipse([sx1 - 82, sy0 + 44, sx1 - 38, sy0 + 88], fill=(255, 255, 255))

    def row(i, name, sub=None, hi=None, sub_col=(120, 124, 136)):
        y = sy0 + 150 + i * 150
        if hi: d.rounded_rectangle([sx0 + 14, y - 14, sx1 - 14, y + 122], 24, fill=hi)
        d.text((sx0 + 40, y + 6), name, font=f2, fill=(20, 24, 34))
        if sub: d.text((sx0 + 40, y + 58), sub, font=f3, fill=sub_col)
        for k in range(4):                                                                   # signal bars
            bx = sx1 - 130 + k * 20; bh = 14 + k * 12
            d.rectangle([bx, y + 52 - bh, bx + 12, y + 52], fill=(30, 34, 44))
        d.rectangle([sx1 - 44, y + 22, sx1 - 24, y + 50], fill=(30, 34, 44))                  # the lock
        d.arc([sx1 - 44, y + 6, sx1 - 24, y + 34], 180, 360, fill=(30, 34, 44), width=4)

    def popup(title, text, bad=False, ok=False):
        y = sy0 + 520
        d.rounded_rectangle([sx0 + 24, y, sx1 - 24, y + 330], 30, fill=(255, 255, 255), outline=(190, 194, 204), width=3)
        d.text((sx0 + 54, y + 30), 'ПАРОЛЬ ДЛЯ', font=f3, fill=(110, 114, 126))
        d.text((sx0 + 54, y + 70), title, font=f2, fill=(20, 24, 34))
        d.rounded_rectangle([sx0 + 54, y + 140, sx1 - 54, y + 210], 16, fill=(236, 238, 244),
                            outline=(220, 50, 50) if bad else ((60, 200, 100) if ok else (90, 140, 230)), width=4)
        d.text((sx0 + 76, y + 152), text, font=f2, fill=(20, 24, 34))
        if bad: d.text((sx0 + 54, y + 240), 'НЕВЕРНЫЙ ПАРОЛЬ', font=f2, fill=(220, 40, 40))
        if ok: d.text((sx0 + 54, y + 240), 'ПОДКЛЮЧЕНО  ✓', font=f2, fill=(40, 170, 80))

    if state == 'list':
        for i, n in enumerate(NETS): row(i, n, hi=(214, 230, 255) if i == 1 else None)
        digits = '12345'
        k = int(max(0, min(5, (u - 0.25) / 0.28)))
        popup('GENA_TRAKTOR_5G', digits[:k] + ('|' if k < 5 and int(u * 4) % 2 == 0 else ''), ok=u > 1.75)
    elif state == 'pass':
        for i, n in enumerate(NETS): row(i, n, hi=(214, 230, 255) if i == 0 else None)
        if u < 0.95: popup('ZINA_PIROZHKI', 'ПИРОЖКИ', bad=True)
        else:
            w = 'ВНУКИ'; k = int(max(0, min(5, (u - 0.95) / 0.12)))
            popup('ZINA_PIROZHKI', w[:k], bad=u > 1.65)
    else:                                                                                    # twist
        for i, n in enumerate(NETS[:3]): row(i, n, 'нет интернета', sub_col=(200, 60, 60))
        row(3, 'VALERA_DOM', 'ПОДКЛЮЧЕНО: 23 УСТРОЙСТВА', hi=(255, 232, 120), sub_col=(30, 30, 34))
    return im


def thumb(L_, x, y, s):
    """a fat pixel thumb pressing the screen"""
    d = ImageDraw.Draw(L_)
    d.rounded_rectangle([x - 60 * s, y - 40 * s, x + 70 * s, y + 420 * s], int(70 * s), fill=(236, 176, 140), outline=(40, 26, 20), width=6)
    d.rounded_rectangle([x - 34 * s, y - 20 * s, x + 44 * s, y + 70 * s], int(26 * s), fill=(250, 214, 196), outline=(120, 80, 60), width=3)


def paste_phone(big, state, u, scale=1.0, cx=540, cy=1010, tilt=-4.0, tap=None):
    im = phone_img(state, u)
    if tap is not None:
        lay = Image.new('RGBA', (im.width + 300, im.height + 500), (0, 0, 0, 0)); lay.paste(im, (150, 0), im)
        thumb(lay, 150 + tap[0], tap[1], 1.0); im = lay
    w, h = int(im.width * scale), int(im.height * scale)
    im = im.resize((w, h), Image.LANCZOS).rotate(tilt, resample=Image.BICUBIC, expand=True)
    base = Image.fromarray(big); base.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)
    big[:] = np.array(base)


# ------------------------------------------------------------------ shots
def r_hook(t, u):
    """«Интернет — тыща в месяц?!» — Valera on the sofa shaking the bill at the camera, push in"""
    tg = (VS[0], 1.15, VS[2])
    cam = cine([KV(0.0, (VS[0] + 0.15, 1.15, VS[2] + 1.6), tg, 1.35), KV(1.7, (VS[0] + 0.1, 1.15, VS[2] + 1.3), tg, 1.15)], u, hand=0.01, seed=1)
    return shot(cam, t, [vsit(t, 'bill'), cat(t)], whip=V.whip_in(u, 0.08))


def r_router(t, u):
    """«Отключаю! Буду на соседском.» — whip to the router in the niche «ТУТ БЫЛ ТЕЛЕВИЗОР», blinking; Valera pointing at it"""
    x, y, z = S.ROUTER
    tg = (x + 0.75, 1.1, z + 0.45)
    cam = cine([KV(0.0, (x + 0.25, 1.3, z + 2.9), tg, 1.9), KV(2.47, (x + 0.35, 1.28, z + 2.65), tg, 1.75)], u, hand=0.008, seed=2)
    v = valera(t, (x + 1.25, 0.0, z + 0.8), 'point', flip=True)
    return shot(cam, t, [v], whip=V.whip_in(u, 0.12))


def r_phone(t, u):
    """«Один-два-три-четыре-пять…» — POV: the phone, GENA_TRAKTOR_5G, the thumb types 12345"""
    tg = (VS[0] - 0.3, 0.6, VS[2] - 0.4)
    cam = cine([KV(0.0, (VS[0] + 0.1, 1.35, VS[2] + 0.4), tg, 1.2, 1), KV(1.9, (VS[0] + 0.1, 1.33, VS[2] + 0.35), tg, 1.15, 1)], u, hand=0.006, seed=3)
    big = shot(cam, t, [], focus=0.3, dof=0.6, whip=V.whip_in(u, 0.1))
    k = int(max(0, min(4, (u - 0.25) / 0.28)))
    paste_phone(big, 'list', u, cy=1000, tap=(330 + (k % 3) * 60, 870 + (k // 3) * 40) if u < 1.7 else None)
    return big


def r_yes(t, u):
    """«Есть!» — Valera on the sofa, fist up, phone in the other hand"""
    tg = (VS[0], 1.2, VS[2])
    cam = cine([KV(0.0, (VS[0] - 0.9, 1.0, VS[2] + 1.5), tg, 1.6), KV(1.4, (VS[0] - 0.8, 1.0, VS[2] + 1.35), tg, 1.45)], u, hand=0.01, seed=4)
    P = dict(F.VPOSE['sit']); P['n'] = (5.6, 25.2); P['bn'] = 1
    return shot(cam, t, [valera(t, VS, P), cat(t)], whip=V.whip_in(u, 0.1))


def r_cat(t, u):
    """«Гена качает. Гена всегда качает.» — the cat on the sofa arm, deadpan; behind, Valera staring at a crawling download"""
    tg = (CATS[0], 0.75, CATS[2])
    cam = cine([KV(0.0, (CATS[0] - 0.25, 0.85, CATS[2] + 1.15), tg, 0.95), KV(3.23, (CATS[0] - 0.15, 0.85, CATS[2] + 1.0), tg, 0.85)], u,
               hand=0.004, seed=5)
    return shot(cam, t, [cat(t), vsit(t, 'phone', expr='annoyed')], focus=V.dist(cam, tg), dof=0.4, whip=V.whip_in(u, 0.1))


def r_type(t, u):
    """«Тогда Зина! «Пирожки»…» — Valera hunched over the phone, typing furiously, low angle"""
    tg = (VS[0], 1.05, VS[2])
    cam = cine([KV(0.0, (VS[0] + 0.35, 0.85, VS[2] + 1.75), tg, 1.7), KV(1.9, (VS[0] + 0.3, 0.85, VS[2] + 1.55), tg, 1.55)], u, hand=0.012, seed=6)
    return shot(cam, t, [vsit(t, 'phone')], whip=V.whip_in(u, 0.1))


def r_pass(t, u):
    """«Не то! «Внуки»… Не то!» — the phone: ZINA_PIROZHKI, wrong, wrong"""
    tg = (VS[0] - 0.3, 0.6, VS[2] - 0.4)
    cam = cine([KV(0.0, (VS[0] + 0.1, 1.35, VS[2] + 0.4), tg, 1.2, 1), KV(2.35, (VS[0] + 0.1, 1.33, VS[2] + 0.35), tg, 1.15, 1)], u, hand=0.01, seed=7)
    big = shot(cam, t, [], focus=0.3, dof=0.6, whip=V.whip_in(u, 0.1))
    sh = 14 * math.sin(u * 50) if (0.0 < u < 0.25 or 1.65 < u < 1.9) else 0.0                    # the wrong-password shake
    paste_phone(big, 'pass', u, cx=540 + sh, cy=1000, tap=(300 + int(u * 7) % 3 * 70, 880) if 0.95 < u < 1.6 else None)
    return big


def r_twist(t, u):
    """TWIST: the list again — every neighbour «нет интернета», only VALERA_DOM: 23 devices. Then his face: «Это… мой?»"""
    if u < 1.05:
        tg = (VS[0] - 0.3, 0.6, VS[2] - 0.4)
        cam = cine([KV(0.0, (VS[0] + 0.1, 1.35, VS[2] + 0.4), tg, 1.2, 1)], u, hand=0.004 + (0.02 if u < 0.3 else 0.0), seed=8)
        fl = max(0.0, 1 - abs(u - 0.12) / 0.1) * 0.75
        big = shot(cam, t, [], focus=0.3, dof=0.6, flash=fl)
        paste_phone(big, 'twist', u, scale=1.0 + 0.12 * min(1.0, u / 0.9), cy=1000 - 120 * min(1.0, u / 0.9))
        return big
    tg = (VS[0] + 0.05, 1.25, VS[2])
    cam = cine([KV(0.0, (VS[0] - 0.15, 1.3, VS[2] + 1.3), tg, 1.0), KV(1.0, (VS[0] - 0.12, 1.3, VS[2] + 1.15), tg, 0.88)], u - 1.05, hand=0.004, seed=9)
    return shot(cam, t, [vsit(t, 'phone')], focus=V.dist(cam, tg), dof=0.35)


def r_rug(t, u):
    """the rug drops (again): the hole, Gena's flat lit up, Gena at a laptop and the grannies on phones — «Николаич, спасибо за пароль!»"""
    tg = (1.05, 1.45, -3.2)
    cam = cine([KV(0.0, (1.9, 1.45, 0.4), tg, 2.3), KV(1.5, (1.5, 1.5, -0.2), tg, 1.9)], u, hand=0.01 + (0.02 if 0.1 < u < 0.5 else 0.0), seed=10)
    fall = max(0.0, u / 0.5)
    gk = min(1.0, max(0.0, (u - 0.2) / 0.2))
    fl = max(0.0, 1 - abs(u - 0.25) / 0.12) * 0.6
    spr = [gena(t, S.GENA, 'joy', 'shrug'), granny('zina', t, S.ZG2), granny('lyuba', t, S.LG2, flip=True)]
    return shot(cam, t, spr, rug=fall, gk=gk, flash=fl)


def r_gena(t, u):
    """«…Весь подъезд сидит!» — inside Gena's flat: Gena waving at the hole, Zina and Lyuba glued to their phones, «WI-FI ТУТ»"""
    tg = (1.1, 1.5, -3.5)
    cam = cine([KV(0.0, (1.2, 1.5, 0.5), tg, 1.9), KV(2.9, (1.15, 1.5, 0.1), tg, 1.75)], u, hand=0.006, seed=11)
    spr = [gena(t, (1.42, 0.0, -3.5), 'joy', 'shout'), granny('zina', t, (0.72, 0.0, -3.9), 'joy'), granny('lyuba', t, (1.05, 0.0, -4.7), 'joy', flip=True)]
    return shot(cam, t, spr, rug=1.0, gk=1.0, whip=V.whip_in(u, 0.12))


def r_note(t, u):
    """«Вот почему медленно.» — insert: the yellow note under the router «ПАРОЛЬ: ДВАДЦАТЬЛЕТВАРМИИ», push in"""
    nx, ny, nz = S.NOTE
    tg = (nx, ny, nz)
    cam = cine([KV(0.0, (nx + 0.04, ny + 0.03, nz + 0.9), tg, 0.95, 1), KV(1.5, (nx + 0.02, ny + 0.01, nz + 0.75), tg, 0.85, 1)], u,
               hand=0.004, seed=12)
    return shot(cam, t, [], rug=1.0, gk=1.0, focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


def r_button(t, u):
    """«Двадцать лет в армии.» — the cat on the sofa to camera; behind, Valera stunned by the hole, Gena waving through it"""
    tg = (0.9, 1.0, -2.3)
    cam = cine([KV(0.0, (CATS[0] + 0.3, 0.95, CATS[2] + 1.6), tg, 1.9), KV(3.2, (CATS[0] + 0.35, 0.95, CATS[2] + 1.4), tg, 1.75)], u,
               hand=0.005, seed=13)
    spr = [cat(t), valera(t, (1.75, 0.0, -1.55), 'stand', flip=True), gena(t, S.GENA, 'joy', 'shout')]
    return shot(cam, t, spr, rug=1.0, gk=1.0, whip=V.whip_in(u, 0.12))


SHOT = dict(hook=r_hook, router=r_router, phone=r_phone, yes=r_yes, cat=r_cat, type=r_type, twist=r_twist, rug=r_rug,
            gena=r_gena, note=r_note, button=r_button)
SHOT['pass'] = r_pass


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 1, ['ИНТЕРНЕТ', '1000?!'], hook_t=(0.06, 1.7), hook_y=150,
              stickers=[(O.sticker('ЕСТЬ!', fg=(140, 240, 140), size=72), T0['yes'] + 0.05, T0['cat'], 540, 380),
                        (O.sticker('23 УСТРОЙСТВА', fg=(255, 220, 90), size=62), TL.TWIST + 0.15, T0['rug'], 540, 300),
                        (O.sticker('ВЕСЬ ПОДЪЕЗД!', fg=(140, 210, 255), size=64), T0['gena'] + 0.4, T0['note'], 540, 380)],
              flashes=[TL.TWIST + 0.1], mosaics=[T0['phone'], T0['rug']], cap_y={'phone': 1640, 'pass': 1640, 'twist': 1640},
              cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
