"""S03E03 «Откуда они знают?!» — the decorated entrance on a December evening. Zina: «Валера, а духи-то ей понравятся?» Valera hides a
gift bag (the cat peeks out of it). Flashback «10 минут назад»: Valera sneaks past in a Дед Мороз costume — moustache poking out of the
cotton beard — Lyuba, not even looking: «Здравствуй, Валера.» Zina knows the perfume («Красная Шмосква», 390, по скидке), Lyuba knows the
card («любимой» — с ошибкой). «Да откуда вы всё знаете?!» TWIST: pull back — Nina Petrovna herself sits between them in a mink hat with
a thermos cup: «Мне уже рассказали, Валерий Николаевич.» He turns tomato-red: «Это… не вам. Это коту!» Cat: «Так точно. Я «Шмоскву»
ношу.» Nina takes the bag like an application: «Принято. Ошибку исправите — рассмотрю.» CUT.
  python3 s3e03.py test … | frames … | all [4] | shots <i>…      then  python3 mix.py <noaudio.mp4> final.mp4"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import math
import numpy as np
import stage as ST
from stage import Chars, Light
from scene import Layer, sm, lerp
import overlays as O
import paths as PATHS
from episode import Episode
from props import folk as F
from props import vikit as K
from props import decals as D
from props import rusigns as R
from props import mimic as M
from props import bytfx as B
from props import vikfest as VF
from props import vik3 as V
import timeline as TL

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: КТО УРОНИЛ ЁЛКУ?'))
T0 = TL.T0
BG = PATHS.series(TL.SLUG) / 'bg'
BF = ST.ai_world(BG / 'bench_fest.png')

INK, RED, BLUE, PAPER = (34, 30, 30), (186, 30, 34), (40, 60, 150), (244, 238, 220)
D.attach(BF, [
    (R.plate(104, 80, ['ОБЪЯВЛЕНИЕ', 'НОВОСТИ ПОДЪЕЗДА', '— У ЗИНЫ.', 'ОПЛАТА СЕМЕЧКАМИ'], bg=PAPER, colors=[RED, INK, INK, BLUE],
             weights=[1, 0.6, 0.6, 0.5], border=(120, 90, 60), pad=3), 414, 364),
    (R.plate(60, 16, ['С НОВЫМ ГОДОМ!'], bg=(200, 30, 50), colors=[(255, 226, 110)], border=(110, 20, 30), pad=1.2), 240, 340),
    (R.plate(34, 22, ['ДОМОФОН', 'НЕ РАБОТАЕТ'], bg=(236, 236, 226), colors=[INK, RED], border=(120, 110, 100), pad=1.3, tilt=-3), 372, 452),
    (R.plate(40, 16, ['НЕ КОРМИТЬ', 'ГОЛУБЕЙ'], bg=(220, 236, 250), colors=[BLUE, INK], border=(120, 130, 150), pad=1.2), 1090, 560),
    (R.plate(34, 12, ['ЁЛКА', 'ОБЩАЯ'], bg=(255, 236, 90), colors=[RED, INK], border=INK, pad=1.0), 946, 596),
])

FACES = {'valera': [(0.0, 0, 'stunned'), ('v_hide', 0, 'panic'), ('flash_dm', 0, 'whisper'), ('flash_dm', 2.0, 'smug'),
                    ('flash_lyuba', 0, 'stunned'), ('zina', 0, 'stunned'), ('v_desp', 0, 'panic'), ('reveal', 0, 'shock'),
                    ('v_blush', 0, 'tender'), ('cat_bag', 0, 'tender'), ('nina_take', 0, 'joy')]}


def light(v):
    lx, ly = v.opt(282.0, 288.0); wx, wy = v.opt(680.0, 370.0)
    return Light(amb=(0.96, 0.95, 1.08), keys=[(lx, ly, 700, (255, 210, 150), 0.6), (wx, wy, 900, (255, 200, 130), 0.35)],
                 rim=(1, -0.5, (255, 170, 200), 0.4), grad=(1.04, 0.94))


K3 = V.Kit(EPI, T0, BF, BG / 'bench_fest.png', light, faces=FACES)

UN_B = 7.6                                   # grannies on the bench (seat line y≈572)
ZX, NX, LX, SEAT = 625.0, 718.0, 808.0, 572.0
VAL = (410.0, 668.0, 8.8)                    # Valera by the door, facing right (towards the bench)


def babka(t, who, x, expr, look=0.0):
    def fn(CH, v):
        F.babushka(CH, v.cam(x, SEAT, UN_B), t, who, 'sit', mouth=K3.mouth(who, t, 2.0), expr=expr, look=look,
                   hand_n=F.H(3.4, 9.6) if who == 'zina' else None,
                   prop_n=(lambda L, h: F.ell(L, h, 0.7, 0.5, (40, 34, 30))) if who == 'zina' else None)
    return V.Act(fn, x, SEAT, 0.62)


def nina_act(t, bag=False):
    m = K3.mouth('nina', t)

    def fn(CH, v):
        L = Layer(v.wcam())                                                   # the coat skirt over the seat + legs and boots
        u = UN_B
        F.ell(L, (NX + 0.4 * u, SEAT + 1.0 * u), 4.2 * u, 3.2 * u, (110, 112, 120), 0, (140, 142, 150), (80, 82, 90))
        for dx in (-1.2, 1.6):
            F.cap(L, (NX + dx * u, SEAT + 2 * u), (NX + dx * u + 0.6 * u, SEAT + 6.4 * u), 0.9 * u, 0.9 * u, (60, 40, 36))
        F.outline(L); CH.add(L)
        kw = dict(hand_n=F.H(4.6, 9.0), prop_n=lambda L_, h: VF.gift_bag(L_, h, 1.0)) if bag else {}
        F.nina(CH, v.cam(NX, SEAT + 0.6 * u, u * 0.88), t, m, 'smug', bath=False, outfit='coat', look=-0.6, **kw)
        H2 = Layer(v.cam(NX, SEAT + 0.6 * u, u * 0.88))
        VF.fur_hat(H2, F.H(1.0, 14.6), 1.0)
        F.outline(H2); CH.add(H2)
    return V.Act(fn, NX, SEAT, 0.62)


def bench_acts(t, nina=True, zexpr='sly', lexpr='normal', bag=False):
    a = [babka(t, 'zina', ZX, zexpr, 0.5), babka(t, 'lyuba', LX, lexpr, -0.4)]
    if nina: a.insert(1, nina_act(t, bag))
    return a


def sepia(big, k=1.0):
    f = big.astype(np.float32)
    y = f @ np.array([0.299, 0.587, 0.114], np.float32)
    s = np.stack([y * 1.07 + 18, y * 0.92 + 8, y * 0.72], -1)
    big[:] = np.clip(f * (1 - k) + s * k, 0, 255).astype(np.uint8)
    big[::6] = (big[::6] * 0.86).astype(np.uint8)                             # VHS scanlines


# ================================================================ shots
def r_hook(t, u):
    """«Валера, а духи-то ей понравятся?» — Zina close in front (sunflower seeds, the sly squint); behind her Valera froze by the door
    with a pink gift bag behind his back"""
    acts = bench_acts(t, nina=False) + [K3.valera(520.0, 640.0, 8.2, t, 'stand', flip=False, base=(0.8, 0.0),
                                                  hand_f=F.H(-4.4, 9.6), prop_f=lambda L, h: VF.gift_bag(L, h, 1.0), hat='ushanka')]
    return K3.frame(acts, 585 - 6 * u, 492, 1.95, t, par=(-10 + 8 * u, 0), dof_k=26, focus=0.62, hits=[(0.05, 0.8)])


def r_v_cu(t, u, pose='stand', base=(0.8, 0.0), Z=1.4, hx=170, hy=270, un=20.0, bag='behind', extra=None, hits=()):
    cx, cy = 430, 480
    x, y = V.place(cx, cy, Z, hx, hy, un, flip=False)
    kw = dict(hand_f=F.H(-4.6, 9.4), prop_f=lambda L, h: VF.gift_bag(L, h, 1.0)) if bag == 'behind' else \
        dict(hand_n=F.H(7.0, 13.0), prop_n=lambda L, h: VF.gift_bag(L, h, 1.0)) if bag == 'front' else {}
    acts = [K3.valera(x, y, un, t, pose, flip=False, near=0.98, base=base, hat='ushanka', **kw)]
    return K3.frame(acts, cx, cy, Z, t, par=(8 - 10 * u, 0), dof_k=40, focus=0.98, extra=extra, hits=hits)


def r_v_hide(t, u): return r_v_cu(t, u, 'stand', base=(0.9, 0.0), hits=[(t - u + 0.05, 0.7)])


def r_cat_peek(t, u):
    """the cat's head pops out of the gift bag (boing)"""
    up = sm(u / 0.2)

    def fn(CH, v):
        L = Layer(v.wcam())
        bx, by, k = 560.0, 700.0, 22.0
        VF.gift_bag(L, (bx, by - 9 * k), k)
        F.outline(L); CH.add(L)
        C = Layer(v.wcam())
        Q = F.cat_head(C, (bx, by - 9 * k + (2.2 - 3.2 * up) * k), 3.2 * k * 0.42 * 2.2, lid=0.5, look=(-0.2, 0.0))
        F.cat_whiskers(C, Q, k * 0.9)
        F.outline(C, F.KC['ol']); CH.add(C)
    return K3.frame([V.Act(fn, 560, 700, 0.97)], 560, 470, 1.4, t, dof_k=40, focus=0.97, hits=[(t - u + 0.06, 0.8)])


def r_flash_dm(t, u):
    """FLASHBACK «10 минут назад»: Valera in a Дед Мороз costume tiptoes along the wall to the door, very pleased with himself"""
    x = lerp(620, 430, u / 3.4)
    un = 8.6
    pose = F.vwalk(t, 5.0, 0.25)

    def fn(CH, v):
        F.valera(CH, v.cam(x, 668, un, flip=True), pose, t, K3.mouth('valera', t), K3.vface(t, (-0.6, 0.0))[0], 'home',
                 look=(-0.6, 0.0), body='s3', hand_n=F.H(6.6, 11.0), prop_n=lambda L, h: VF.gift_bag(L, h, 1.0))
        VF.dedmoroz(CH, v.cam(x, 668, un, flip=True), t)
    big = K3.frame([V.Act(fn, x, 668)], x - 20, 500, 1.7, t, par=(-6, 0), dof_k=26, pre=V.shadows((x, 668, 50)))
    sepia(big, 0.75)
    return big


def r_flash_lyuba(t, u):
    big = r_lyuba(t, u, 'normal', look=0.6)
    sepia(big, 0.75)
    return big


def r_zina(t, u, expr='sly'):
    return K3.frame(bench_acts(t, nina=False, zexpr=expr), 600 + 4 * u, 488, 3.3, t, par=(-6 + 4 * u, 0), dof_k=36, focus=0.62)


def r_lyuba(t, u, expr='normal', look=-0.4):
    return K3.frame([babka(t, 'lyuba', LX, expr, look)], 834 - 4 * u, 492, 3.4, t, par=(6 - 4 * u, 0), dof_k=36, focus=0.62)


def r_v_desp(t, u):
    return r_v_cu(t, u, 'shrug', base=(0.9, -0.1), bag=None, Z=1.3, un=17.0, hy=280)


def r_reveal(t, u):
    """TWIST: pull back from Zina — Nina Petrovna sits between the grannies in a mink hat with a thermos cup"""
    k = sm(u / 1.1)
    cx, cy, Z = lerp(600, 716, k), lerp(488, 470, k), lerp(3.3, 1.85, k)
    return K3.frame(bench_acts(t, nina=True, zexpr='smug', lexpr='smug'), cx, cy, Z, t, par=(lerp(-10, 10, k), 0), dof_k=lerp(36, 20, k),
                    focus=0.62, hits=[(TL.TWIST, 1.0)])


def r_v_blush(t, u):
    """«Это… не вам. Это коту!» — tomato-red, steam from the ears"""
    def ex(big, v):
        x, y = V.place(430, 480, 1.4, 170, 270, 20.0, flip=False); hx, hy = V.head_px(x, y, 20.0, v, flip=False)
        r = 3.4 * 20.0 * 1.4 * 3 / 3
        M.blush(big, hx + 40, hy + 30, r * 2.2, a=0.95, px=9)
        for s in (-1, 1): B.steam(big, v, t, x + s * 0.5 * 20 + (-1.0 * 20), y - 22 * 20, t - u, n=5, rise=120, size=40, a=0.6, seed=2 + s)
    return r_v_cu(t, u, 'proud', base=(0.4, 0.2), bag='front', extra=ex)


def r_cat_bag(t, u):
    def fn(CH, v):
        L = Layer(v.wcam())
        bx, by, k = 560.0, 700.0, 22.0
        VF.gift_bag(L, (bx, by - 9 * k), k)
        F.outline(L); CH.add(L)
        C = Layer(v.wcam())
        lid, m = K3.cat_lid(t, 0.6)
        Q = F.cat_head(C, (bx, by - 10.2 * k), 3.2 * k * 0.42 * 2.2, lid=lid, mouth=m, look=(0.0, 0.0), expr='smug')
        F.cat_whiskers(C, Q, k * 0.9)
        F.outline(C, F.KC['ol']); CH.add(C)
    return K3.frame([V.Act(fn, 560, 700, 0.97)], 560, 470, 1.4, t, par=(4 - 6 * u, 0), dof_k=40, focus=0.97)


def r_nina_take(t, u):
    """«Принято. Ошибку исправите — рассмотрю.» — Nina holds the gift bag like an incoming application"""
    return K3.frame([nina_act(t, bag=True)], 724 + 3 * u, 470, 3.0, t, par=(-6 + 6 * u, 0), dof_k=36, focus=0.62)


SHOT = dict(hook=r_hook, v_hide=r_v_hide, cat_peek=r_cat_peek, flash_dm=r_flash_dm, flash_lyuba=r_flash_lyuba,
            zina=lambda t, u: r_zina(t, u, 'sly'), lyuba=lambda t, u: r_lyuba(t, u, 'normal'), v_desp=r_v_desp, reveal=r_reveal,
            v_blush=r_v_blush, cat_bag=r_cat_bag, nina_take=r_nina_take, end=lambda t, u: r_nina_take(t, u + 3.0))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


CARD = R.plate(64, 30, ['ЛЮБИМАЙ', 'НИНЕ П.'], bg=(255, 236, 240), colors=[RED, INK], border=(200, 60, 90), pad=2.5, tilt=-6)
SHOW = K.Show(EPI, 3, ['ОТКУДА ОНИ ЗНАЮТ?!'], hook_t=(0.06, 2.8), hook_y=150,
              stickers=[(O.sticker('10 МИНУТ НАЗАД', fg=(255, 236, 160), size=56), T0['flash_dm'] + 0.05, T0['zina'], 540, 420),
                        (O.sticker('390 ₽ ПО СКИДКЕ', fg=(255, 236, 120), size=60), T0['zina'] + 1.6, T0['lyuba'], 540, 420),
                        (O.sticker('НИНА ТУТ', fg=(255, 130, 150), size=82), TL.TWIST + 0.3, T0['v_blush'] + 0.4, 540, 420)],
              flashes=[TL.TWIST, T0['flash_dm'] - 0.02, T0['zina'] - 0.02], mosaics=[T0['flash_dm'], T0['zina']],
              cap_y={'hook': 1520, 'v_hide': 1540, 'v_desp': 1540, 'v_blush': 1540, 'zina': 1500, 'lyuba': 1500, 'flash_lyuba': 1500,
                     'nina_take': 1720, 'end': 1720, 'reveal': 1700, 'cat_bag': 1540}, cap_default=1440)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • СЕЗОН 3')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = SHOT[s['name']](t, t - s['t0'])
    if s['name'] == 'lyuba' and t - s['t0'] > 2.2:                            # the card with the spelling mistake
        O.overlay(big, np.array(O.scale_img(CARD, 3) if hasattr(O, 'scale_img') else _card_img()), 330, 300, 1.0)
    SHOW.apply(big, t, s['name'])
    return big


_CI = {}


def _card_img():
    if 'c' not in _CI:
        from PIL import Image
        im = Image.fromarray(CARD)
        _CI['c'] = np.array(im.resize((im.size[0] * 2 // 3 * 2, im.size[1] * 2 // 3 * 2), Image.NEAREST))
    return _CI['c']


if __name__ == '__main__':
    EPI.main(render, __file__)
