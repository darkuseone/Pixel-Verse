"""3D-скетч 16 «СОБРАНИЕ ЖИЛЬЦОВ» (Валера и кот 3D, неделя 3 «Новые тарифы», серия 5, 20.12.2026). Three.js world, v2 post chain.
Day, the yard at «ПОДЪЕЗД 3». Nina Petrovna at the red table: «С первого января — содержание жилья плюс сорок процентов.» — Valera jumps on
his chair: «Не платим! Кто со мной?!» — «Хорошо. Тогда выберем председателя совета дома.» — «Двадцать лет в армии! Наведу порядок!» — the
cat: «Сам напросился.» — TWIST: every hand goes up — «Единогласно. Валерий Николаевич, ваша папка. Тарифы подписываете вы.» — the stamp —
Zina: «Валера! Это ты нам коммуналку поднял?!» — Gena with a dripping tap: «Николаич, у меня кран течёт!» — the cat: «Был народ. Стал
власть. За шесть секунд.» CUT."""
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
from props import set3d_lib as L
import w3kit as W
import set as S
import timeline as TL

ZOOM = 1.5


def KV(t, p, g, v, z=None): return W.KV(t, p, g, v * (ZOOM if z is None else z))


V.MID = 0.85
V.comic()
R.SPRITE_Z = True

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ДАЛЬШЕ: ВАЙ-ФАЙ ПОДОРОЖАЛ!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'shock'), ('stand', 0, 'shout'), ('hero', 0, 'proud'), ('twist', 0, 'shock'),
                                         ('folder', 0, 'stunned'), ('grannies', 0, 'panic'), ('button', 0, 'defeated')]})
ROOM = S.build()
POST = W.Post(KIT)
cine = POST.cine
SEAT_Y = 0.07


# ------------------------------------------------------------------ props
def folder2d(L_, h):
    hx, hy = h
    F.cap(L_, (hx - 1.8, hy - 0.8), (hx + 1.8, hy - 0.8), 1.4, 1.4, (190, 40, 40))
    F.cap(L_, (hx - 1.5, hy - 0.4), (hx + 1.5, hy - 0.4), 0.25, 0.25, (250, 246, 236))
    F.cap(L_, (hx - 0.9, hy - 1.2), (hx + 0.9, hy - 1.2), 0.3, 0.3, (250, 220, 90))


def tap2d(L_, h, t=0.0):
    hx, hy = h
    F.cap(L_, (hx - 1.2, hy - 0.4), (hx + 0.9, hy - 0.4), 0.45, 0.45, (200, 204, 210))
    F.cap(L_, (hx + 0.9, hy - 0.4), (hx + 0.9, hy + 0.6), 0.35, 0.35, (200, 204, 210))
    F.cap(L_, (hx - 0.3, hy - 1.1), (hx - 0.3, hy - 0.6), 0.25, 0.25, (220, 60, 60))
    d = (t * 3.0) % 1.0
    F.cap(L_, (hx + 0.9, hy + 1.0 + d * 2.5), (hx + 0.9, hy + 1.2 + d * 2.5), 0.2, 0.2, (150, 200, 250))


def valera(t, pos, pose='stand', **kw):
    kw.setdefault('base', (0.6, 0.0))
    sp = KIT.valera(t, pos, pose, outfit='home', **kw)
    sp['tint'] = (1.0, 0.98, 0.96); sp['side'] = None
    return sp


def granny(who, t, pos, expr='smug', pose='sit', up=False, flip=False, **kw):
    if up: kw.update(hand_n=F.H(3.0, 27.0))
    sp = getattr(KIT, who)(t, pos, expr=expr, pose=pose, flip=flip, **kw)
    sp['tint'] = (1.0, 0.98, 0.95); sp['side'] = None
    return sp


def gena(t, pos, pose='sit', expr='normal', up=False, tap=False, flip=False):
    kw = {}
    if up: kw.update(hand_n=F.H(3.0, 27.0))
    if tap: kw.update(hand_n=F.H(3.4, 14.0), prop_n=lambda L_, h: tap2d(L_, h, t))
    sp = KIT.gena(t, pos, F.VPOSE[pose], flip=flip, expr=expr, hat=False, **kw)
    sp['tint'] = (1.0, 0.98, 0.95); sp['side'] = None
    return sp


def nina(t, c2, expr='smug', folder=None):
    kw = {}
    if folder is not None:
        dx, dy = R.aim(c2, dict(pos=S.NINA, ppm=V.PPM, mid=V.MID), folder)
        kw.update(hand_n=F.H(dx, dy), prop_n=folder2d)
    sp = KIT.nina(t, S.NINA, expr=expr, **kw)
    sp['tint'] = (1.0, 0.98, 0.96); sp['side'] = None; sp['ppm'] = sp['ppm'] * 1.22; sp['eps'] = 0.05
    return sp


def cat(t, pos=None, **kw):
    x, z = S.SEATS['cat']
    sp = KIT.cat(t, pos or (x, 0.47, z), pose='sit', **kw)
    sp['tint'] = (1.0, 0.97, 0.92); sp['side'] = None
    return sp


def seat(who): x, z = S.SEATS[who]; return (x, SEAT_Y, z)


def crowd(t, up=False, angry=False, skip=()):
    out = []
    if 'zina' not in skip: out.append(granny('zina', t, seat('zina'), 'angry' if angry else 'smug', up=up))
    if 'lyuba' not in skip: out.append(granny('lyuba', t, seat('lyuba'), 'angry' if angry else 'normal', up=up, flip=True))
    if 'raisa' not in skip: out.append(granny('raisa', t, seat('raisa'), 'angry' if angry else 'smug', up=up))
    if 'gena' not in skip: out.append(gena(t, seat('gena'), 'sit', 'happy' if up else 'normal', up=up))
    return out


VCH = (S.SEATS['valera'][0], 0.47, S.SEATS['valera'][1])       # Valera standing ON his chair


_SHEET = {}


def sheet(stamped):
    """the order on the table: «ТАРИФ +40% / УТВЕРЖДАЮ: ____ В.Н.» (+ the red stamp «ПРЕДСЕДАТЕЛЬ»)"""
    if stamped not in _SHEET:
        from props import rusigns as RS
        k = 4
        im = Image.new('RGBA', (42 * k, 56 * k), (250, 250, 244, 255)); d = ImageDraw.Draw(im)
        f, f2 = RS._font(14), RS._font(10)
        for i, (s, c, ff) in enumerate((('ПРИКАЗ', (30, 30, 34), f), ('ТАРИФ', (30, 30, 34), f2), ('+40%', (200, 30, 30), f),
                                        ('С 01.01', (30, 30, 34), f2), ('УТВЕРЖДАЮ:', (30, 30, 34), f2))):
            d.text((21 * k - ff.getlength(s) / 2, 12 + i * 34), s, font=ff, fill=c)
        d.line([(30, 200), (140, 200)], fill=(30, 30, 34), width=2)
        if stamped:
            d.text((40, 178), 'Вал.Н.', font=f2, fill=(30, 50, 160))
            d.ellipse([70, 120, 160, 210], outline=(210, 40, 60), width=5)
            d.text((115 - f2.getlength('ПРЕД.') / 2, 152), 'ПРЕД.', font=f2, fill=(210, 40, 60))
            d.text((115 - f2.getlength('СОВЕТА') / 2, 170), 'СОВЕТА', font=f2, fill=(210, 40, 60))
        sc = R.Scene()
        x0, x1, z0, z1, ty = S.TABLE
        R.decal(sc, (-5.75, ty + 0.004, z1 - 0.22), (0, 1, 0), 0.3, 0.4, np.array(im), up=(0, 0, -1), off=0.0)
        _SHEET[stamped] = L.merge(None, sc)
    return (_SHEET[stamped], (0.0, 0.0, 0.0))


def shot(cam, t, spr, stamped=None, **kw):
    dyn = [sheet(stamped)] if stamped is not None else []
    return POST.shot(ROOM, cam, t, spr, look=kw.pop('look', 'day'), dyn=dyn, sat=1.15, **kw)


# ------------------------------------------------------------------ shots
def r_hook(t, u):
    """«С первого января — плюс сорок процентов.» — Nina at the red table, the chart «+40%» behind her shoulder"""
    tg = (-5.3, 1.3, -7.3)
    cam = cine([KV(0.0, (-5.0, 1.3, -5.6), tg, 1.25), KV(2.0, (-5.05, 1.3, -5.8), tg, 1.1)], u, hand=0.006, seed=1)
    return shot(cam, t, lambda c2: [nina(t, c2, 'smug')], whip=V.whip_in(u, 0.1))


def r_chart(t, u):
    """(…процентов.) — the chart: the red 2026 bar, the arrow; then pull back over the crowd sitting stunned"""
    cx, cz = S.CHART
    cam = cine([KV(0.0, (cx - 0.2, 1.45, cz + 1.3), (cx, 1.45, cz), 1.75, 1), KV(2.56, (cx + 0.9, 2.3, cz + 0.6), (cx - 2.0, 0.8, cz + 2.4), 3.6)],
               u, hand=0.006, seed=2)
    return shot(cam, t, lambda c2: [nina(t, c2, 'smug'), valera(t, seat('valera'), 'sit')] + crowd(t) + [cat(t)], whip=V.whip_in(u, 0.1))


def r_stand(t, u):
    """«Не платим! Кто со мной?!» — Valera leaps onto his chair, fist up; the grannies look up at him"""
    tg = (VCH[0], 1.6, VCH[2])
    cam = cine([KV(0.0, (VCH[0] + 1.2, 1.0, VCH[2] - 1.9), tg, 2.5), KV(2.6, (VCH[0] + 1.0, 1.0, VCH[2] - 1.7), tg, 2.3)], u, hand=0.01, seed=3)
    up = min(1.0, u / 0.35)
    v = valera(t, (VCH[0], SEAT_Y + (VCH[1] - SEAT_Y) * up, VCH[2]), 'fist' if u > 0.3 else 'sit')
    return shot(cam, t, [v] + crowd(t), whip=V.whip_in(u, 0.1))


def r_nina(t, u):
    """«Хорошо. Тогда выберем председателя совета дома.» — Nina, unbothered, folds her hands"""
    tg = (-5.55, 1.2, -7.3)
    cam = cine([KV(0.0, (-5.7, 2.05, -5.45), tg, 1.35), KV(2.0, (-5.66, 2.0, -5.65), tg, 1.2)], u, hand=0.005, seed=4)
    return shot(cam, t, lambda c2: [nina(t, c2, 'smug')], focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


def r_crowd(t, u):
    """(…совета дома.) — reverse over Nina's shoulder: the rows of chairs, Valera still up on his"""
    tg = (-5.7, 0.9, -4.85)
    cam = cine([KV(0.0, (-8.2, 1.7, -7.2), tg, 2.6), KV(1.94, (-8.0, 1.75, -7.4), tg, 2.8)], u, hand=0.006, seed=5)
    return shot(cam, t, [valera(t, VCH, 'stand')] + crowd(t) + [cat(t)], whip=V.whip_in(u, 0.12))


def r_hero(t, u):
    """«Двадцать лет в армии! Наведу порядок!» — low angle, the hero on the chair against the panel block and the sky"""
    tg = (VCH[0], 1.75, VCH[2])
    cam = cine([KV(0.0, (VCH[0] - 2.3, 0.5, VCH[2] - 0.9), tg, 2.3), KV(3.5, (VCH[0] - 2.0, 0.45, VCH[2] - 0.8), tg, 2.05)], u, hand=0.006,
               seed=6)
    return shot(cam, t, [valera(t, VCH, 'proud')], whip=V.whip_in(u, 0.12))


def r_cat(t, u):
    """«Сам напросился.» — the cat on its chair, deadpan"""
    x, z = S.SEATS['cat']
    tg = (x, 0.85, z)
    cam = cine([KV(0.0, (x + 0.15, 1.3, z - 0.95), tg, 0.95), KV(1.53, (x + 0.12, 1.28, z - 0.85), tg, 0.85)], u, hand=0.004, seed=7)
    return shot(cam, t, [cat(t)], focus=V.dist(cam, tg), dof=0.4, whip=V.whip_in(u, 0.12))


def r_twist(t, u):
    """TWIST: whip wide — every hand goes up at once. Flash. «ЕДИНОГЛАСНО!»"""
    tg = (-5.6, 1.1, -4.9)
    cam = cine([KV(0.0, (-5.5, 2.3, -8.3), tg, 3.5), KV(0.75, (-5.55, 2.4, -8.5), tg, 3.8)], u,
               hand=0.008 + (0.02 if 0.2 < u < 0.5 else 0.0), seed=8)
    fl = max(0.0, 1 - abs(u - 0.3) / 0.1) * 0.7
    return shot(cam, t, [valera(t, VCH, 'stand')] + crowd(t, up=u > 0.2) + [cat(t)], flash=fl, whip=V.whip_in(u, 0.14))


VT = (-5.85, 0.0, -6.35)                                      # Valera at the table


def r_folder(t, u):
    """«Единогласно. Валерий Николаевич, ваша папка.» — Nina pushes the fat red folder «ТАРИФЫ 2026» at him"""
    tg = (-5.7, 1.25, -6.9)
    cam = cine([KV(0.0, (-4.2, 1.4, -5.6), tg, 1.8), KV(2.6, (-4.35, 1.38, -5.8), tg, 1.6)], u, hand=0.006, seed=9)
    give = (-5.75, 1.05, -6.85)
    return shot(cam, t, lambda c2: [nina(t, c2, 'smug', folder=give), valera(t, VT, 'stand', flip=True)], stamped=False,
                whip=V.whip_in(u, 0.12))


def r_stamp(t, u):
    """«Тарифы подписываете вы.» — insert: the order «ТАРИФ +40%», the stamp slams down «ПРЕДСЕДАТЕЛЬ СОВЕТА»"""
    x0, x1, z0, z1, ty = S.TABLE
    tg = (-5.75, ty, z1 - 0.22)
    cam = cine([KV(0.0, (-5.6, ty + 0.75, z1 + 0.25), tg, 0.6, 1), KV(2.67, (-5.65, ty + 0.65, z1 + 0.15), tg, 0.5, 1)], u, hand=0.004,
               seed=10)
    hit = u > 1.4
    return shot(cam, t, [], stamped=hit, flash=0.35 if 1.4 < u < 1.5 else 0.0, focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


def r_grannies(t, u):
    """«Валера! Это ты нам коммуналку поднял?!» — the grannies are up and closing in on him and his folder"""
    tg = (-5.85, 1.2, -6.0)
    cam = cine([KV(0.0, (-3.9, 1.4, -6.5), tg, 2.0), KV(2.79, (-4.05, 1.4, -6.35), tg, 1.8)], u, hand=0.01, seed=11)
    k = min(1.0, u / 2.0)
    spr = [valera(t, VT, 'stand', flip=True, hand_n=F.H(3.4, 14.0), prop_n=folder2d),
           granny('zina', t, (-6.6 + 0.25 * k, 0.0, -5.4), 'angry', pose='stand'),
           granny('lyuba', t, (-5.0 - 0.2 * k, 0.0, -5.3), 'angry', pose='stand', flip=True),
           granny('raisa', t, (-6.0, 0.0, -4.9 - 0.2 * k), 'angry', pose='stand')]
    return shot(cam, t, spr, whip=V.whip_in(u, 0.12))


def r_gena(t, u):
    """«Николаич, у меня кран течёт!» — Gena pushes through with a dripping tap"""
    gp = (-5.2, 0.0, -5.2)
    tg = (gp[0], 1.35, gp[2])
    cam = cine([KV(0.0, (-4.5, 1.35, -6.6), tg, 1.7), KV(2.47, (-4.55, 1.35, -6.45), tg, 1.55)], u, hand=0.008, seed=12)
    return shot(cam, t, [gena(t, gp, 'stand', 'sad', tap=True, flip=True)], focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


def r_button(t, u):
    """«Был народ. Стал власть. За шесть секунд.» — the cat on the red table by the urn; behind, Valera with the folder swamped by grannies"""
    x0, x1, z0, z1, ty = S.TABLE
    cp = (x1 - 0.25, ty, z1 - 0.12)
    tg = (-5.4, 1.0, -6.0)
    cam = cine([KV(0.0, (-4.35, 1.25, -8.1), tg, 2.0), KV(3.89, (-4.45, 1.2, -7.95), tg, 1.85)], u, hand=0.005, seed=13)
    spr = [cat(t, cp), valera(t, VT, 'shrug', flip=True), granny('zina', t, (-6.4, 0.0, -5.6), 'angry', pose='stand'),
           granny('lyuba', t, (-5.2, 0.0, -5.65), 'angry', pose='stand', flip=True), gena(t, (-5.75, 0.0, -5.1), 'stand', 'sad', tap=True)]
    return shot(cam, t, spr, whip=V.whip_in(u, 0.12))


SHOT = dict(hook=r_hook, chart=r_chart, stand=r_stand, nina=r_nina, crowd=r_crowd, hero=r_hero, cat=r_cat, twist=r_twist, folder=r_folder,
            stamp=r_stamp, grannies=r_grannies, gena=r_gena, button=r_button)


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 1, ['+40%?!'], hook_t=(0.06, 2.0), hook_y=150,
              stickers=[(O.sticker('НЕ ПЛАТИМ!', fg=(255, 220, 90), size=64), T0['stand'] + 0.6, T0['nina'], 540, 380),
                        (O.sticker('ЕДИНОГЛАСНО!', fg=(255, 120, 100), size=66), TL.TWIST + 0.25, T0['stamp'], 540, 380),
                        (O.sticker('ВЛАСТЬ', fg=(140, 210, 255), size=72), T0['button'] + 1.0, T0['button'] + 2.4, 540, 380)],
              flashes=[TL.TWIST + 0.25], mosaics=[T0['crowd'], T0['grannies']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
