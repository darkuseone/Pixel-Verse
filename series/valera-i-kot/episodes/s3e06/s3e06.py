"""S03E06 «Оливье за 3 000?!» — season finale, 31 December. The festive checkout: «Три тысячи?! За оливье?!» — Tamara: «Колбаса
подорожала. Майонез тоже. Пакет — девяносто.» The cat in a basket: «Шуба — в два раза дешевле.» (the clue). Kitchen: the basin of olivier
goes into the fridge, «НЕ ТРОГАТЬ ДО 00:00», Valera on guard with a ladle: «Пост номер один!» — cat licks its lips: «Так точно. Я
посторожу.» 23:55, alone, the doorbell. TWIST: Nina Petrovna with a mandarin: «…у нас свет отключили. Можно к вам?» and behind her the
whole entrance with empty plates — Gena: «И НАМ!» «Оливье — на всех! По уставу!» — the fridge: an empty basin with a round cat in
mayonnaise: «Пост сдал.» Nina: «Я шубу принесла.» The table, fireworks: «Двадцать лет в армии… и первый Новый год — не один.» Cat:
«Традиция.» CUT.
  python3 s3e06.py test … | frames … | all [4] | shots <i>…      then  python3 mix.py <noaudio.mp4> final.mp4"""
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
from props import folkgena as G
from props import vikit as K
from props import decals as D
from props import rusigns as R
from props import mimic as M
from props import bytfx as B
from props import vikfest as VF
from props import vik3 as V
import timeline as TL

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='С НОВЫМ ГОДОМ! СЕЗОН 4 — ЗИМОЙ'))
T0 = TL.T0
BG = PATHS.series(TL.SLUG) / 'bg'
KF = ST.ai_world(BG / 'kassa_fest.png')
HW = ST.ai_world(BG / 'hallway.png')
KP = ST.ai_world(BG / 'kitchen_party.png')

INK, RED, BLUE, PAPER = (34, 30, 30), (186, 30, 34), (40, 60, 150), (244, 238, 220)
D.attach(KF, [
    (R.plate(24, 10, ['189'], bg=(255, 236, 90), colors=[RED], border=INK, pad=0.8), 372, 466),
    (R.plate(24, 10, ['219'], bg=(255, 236, 90), colors=[RED], border=INK, pad=0.8), 548, 466),
    (R.plate(30, 10, ['1 090'], bg=(255, 236, 90), colors=[RED], border=INK, pad=0.8), 380, 352),
    (R.plate(24, 10, ['399'], bg=(255, 236, 90), colors=[RED], border=INK, pad=0.8), 548, 352),
    (R.plate(70, 18, ['ПЯТНЮШКА', 'С НОВЫМ ГОДОМ!'], bg=(200, 30, 50), colors=[(255, 230, 120), (255, 255, 255)], weights=[1, 0.6],
             border=(110, 20, 30), pad=1.2), 500, 6),
])
D.attach(KP, [
    (R.plate(130, 70, ['ГОЛУБОЙ', 'ОГОНЁК-ШМОНЁК'], bg=(60, 90, 170), colors=[(255, 236, 160), (255, 255, 255)], weights=[1, 0.7],
             border=(20, 30, 60), pad=3), 866, 168),
    (R.plate(54, 44, ['31', 'ДЕКАБРЯ'], bg=(250, 246, 236), colors=[RED, INK], weights=[1, 0.45], border=(150, 130, 110), pad=2), 660, 278),
])
FRIDGE_SIGN = R.plate(70, 40, ['НЕ ТРОГАТЬ', 'ДО 00:00'], bg=(255, 236, 90), colors=[RED, INK], weights=[1, 0.8], border=INK, pad=2)

FACES = {'valera': [(0.0, 0, 'shock'), ('tam', 0, 'stunned'), ('cat_basket', 0, 'annoyed'), ('guard', 0, 'command'), ('cat_lick', 0, 'proud'),
                    ('clock', 0, 'sad'), ('door', 0, 'stunned'), ('nina', 0, 'tender'), ('crowd', 0, 'shock'), ('v_all', 0, 'joy'),
                    ('fridge', 0, 'shock'), ('shuba', 0, 'tender'), ('table', 0, 'tender'), ('cat_end', 0, 'joy')]}


def light_k(v):
    lx, ly = v.opt(745.0, 40.0)
    return Light(amb=(1.04, 0.98, 0.94), keys=[(lx, ly, 900, (255, 214, 150), 0.6)], rim=(1, -0.4, (255, 190, 150), 0.4), grad=(1.04, 0.95))


def light_h(v):
    lx, ly = v.opt(640.0, 60.0); dx, dy = v.opt(1080.0, 300.0)
    return Light(amb=(1.02, 0.96, 0.9), keys=[(lx, ly, 900, (255, 210, 140), 0.6), (dx, dy, 600, (255, 230, 180), 0.5)],
                 rim=(1, -0.4, (255, 200, 150), 0.4), grad=(1.04, 0.95))


def light_p(v):
    cx, cy = v.opt(1020.0, 600.0); wx, wy = v.opt(400.0, 160.0)
    return Light(amb=(1.04, 0.97, 0.92), keys=[(cx, cy, 700, (255, 190, 110), 0.5), (wx, wy, 900, (170, 190, 255), 0.35)],
                 rim=(1, -0.4, (255, 180, 200), 0.45), grad=(1.04, 0.95))


KS = V.Kit(EPI, T0, KF, BG / 'kassa_fest.png', light_k, faces=FACES, snow=False)
KH = V.Kit(EPI, T0, HW, BG / 'hallway.png', light_h, faces=FACES, snow=False)
KT = V.Kit(EPI, T0, KP, BG / 'kitchen_party.png', light_p, faces=FACES, snow=False)
KH.faces = KT.faces = KS.faces

FRIDGE = (800.0, 300.0, 1080.0, 470.0)        # the ЗИЛ fridge under the TV in kitchen_party (world box)


def receipt(L, hand, k):
    """a receipt as long as a scarf, curling down from the hand"""
    hx, hy = hand
    pts = [(hx + 0.2 * k * math.sin(i * 0.9), hy + i * 1.4 * k) for i in range(16)]
    for a, b in zip(pts, pts[1:]): F.cap(L, a, b, 0.9 * k, 0.9 * k, (250, 250, 244), None, (214, 214, 206))
    for i in range(1, 15, 2): F.cap(L, (pts[i][0] - 0.5 * k, pts[i][1]), (pts[i][0] + 0.5 * k, pts[i][1]), 0.08 * k, 0.08 * k, (130, 130, 140))


def tamara_k(t):
    m = KS.mouth('tamara', t)

    def fn(CH, v):
        F.tamara(CH, v.cam(880, 860, 21.0), t, m, 'bored', 0.0)
    return V.Act(fn, 880, 860, 0.3)


def cat_basket(t):
    def fn(CH, v):
        L = Layer(v.wcam())
        x, y, k = 520.0, 548.0, 9.0
        F.poly(L, [(x - 7 * k, y - 6 * k), (x + 7 * k, y - 6 * k), (x + 6 * k, y), (x - 6 * k, y)], (40, 150, 90))
        for j in range(5): F.cap(L, (x - 6.5 * k + j * 3.2 * k, y - 5.6 * k), (x - 6.0 * k + j * 3.0 * k, y - 0.4 * k), 0.3 * k, 0.3 * k, (26, 110, 64))
        F.outline(L); CH.add(L)
        lid, m = KS.cat_lid(t, 0.55)
        F.cat(CH, v.cam(x, y - 5.0 * k, 9.0), t=t, pose='sit', mouth=m, lid=lid)
        L2 = Layer(v.wcam()); F.poly(L2, [(x - 7.2 * k, y - 6.2 * k), (x + 7.2 * k, y - 6.2 * k), (x + 7.0 * k, y - 3.2 * k), (x - 7.0 * k, y - 3.2 * k)], (40, 150, 90))
        F.outline(L2); CH.add(L2)
    return V.Act(fn, 520, 548, 0.55)


# ================================================================ kassa
def r_hook(t, u):
    """«Три тысячи?! За оливье?!» — close-up at the checkout, a receipt like a scarf"""
    cx, cy, Z = 560, 400, 1.15
    un = 24.0
    x, y = V.place(cx, cy, Z, 150, 280, un, flip=False)
    acts = [tamara_k(t), KS.valera(x, y, un, t, dict(F.VPOSE['hold'], n=(6.4, 17.0)), flip=False, near=0.98, base=(0.6, 0.0),
                                   hand_n=F.H(6.4, 17.0), prop_n=lambda L, h: receipt(L, h, 1.0), hat='ushanka')]
    return KS.frame(acts, cx, cy, Z, t, par=(-12 + 10 * u, 0), dof_k=32, focus=0.98, hits=[(0.05, 1.0)])


def r_tam(t, u):
    return KS.frame([tamara_k(t)], 900, 470, 1.45, t, par=(-6 + 6 * u, 0), dof_k=30, focus=0.3, eps=0.03)


def r_cat_basket(t, u):
    return KS.frame([cat_basket(t)], 520, 430, 2.2, t, par=(6 - 6 * u, 0), dof_k=34, focus=0.55)


# ================================================================ kitchen
def fridge_frame(t, open_=0.0, cat_in=False):
    def fn(CH, v):
        if open_ <= 0: return
        L = Layer(v.wcam())
        x0, y0, x1, y1 = FRIDGE
        F.poly(L, [(x0 + 10, y0), (x1 - 10, y0), (x1 - 10, y1), (x0 + 10, y1)], (226, 236, 246))            # lit inside
        for yy in (y0 + 60, y0 + 120): F.cap(L, (x0 + 14, yy), (x1 - 14, yy), 2, 2, (180, 196, 214))
        B.basin(L, ((x0 + x1) / 2, y0 + 150), fill=None, scale=7.0)
        if cat_in:
            F.ell(L, ((x0 + x1) / 2, y0 + 100), 70, 56, (232, 142, 60), 0, (248, 178, 98), (196, 108, 44))          # round full cat body
            Q = F.cat_head(L, ((x0 + x1) / 2 + 10, y0 + 70), 34, lid=0.95, mouth=KT.mouth('cat', t, 2.0))
            for i in range(5): F.dot(L, ((x0 + x1) / 2 - 30 + i * 15, y0 + 50 + (i % 2) * 20), (250, 246, 220), 6)  # mayo blobs
        w = (x1 - x0) * open_
        F.poly(L, [(x1, y0 - 4), (x1 + w * 0.35, y0 - 14), (x1 + w * 0.35, y1 + 14), (x1, y1 + 4)], (236, 236, 228))
        F.outline(L); CH.add(L)
    return V.Act(fn, 940, 470, 0.72)


def r_guard(t, u):
    """«Пост номер один! До полуночи — никому!» — the basin into the fridge, the sign, Valera on guard with a ladle"""
    un = 19.0
    acts = [fridge_frame(t), KT.valera(820.0, 760.0, un, t, dict(F.VPOSE['hold'], n=(6.0, 18.0), f=(5.0, 19.0)), flip=True, near=0.72,
                                         base=(-0.6, 0.0), hand_n=F.H(6.0, 18.0), prop_n=lambda L, h: B.ladle(L, h))]
    return KT.frame(acts, 820, 340, 1.15, t, par=(-6 + 6 * u, 0), dof_k=24, focus=0.72, eps=0.03,
                    extra=lambda b, v: D.blit(b, v, FRIDGE_SIGN, 905, 330))


def r_cat_lick(t, u):
    """«Так точно. Я посторожу.» — the cat on the table next to the olivier basin, licking its lips"""
    acts = [KT.cat(330.0, 520.0, 10.0, t, 'loaf', base=0.4, near=0.8, expr='smug')]
    return KT.frame(acts, 260, 470, 1.7, t, par=(4 - 6 * u, 0), dof_k=28, focus=0.8)


def r_clock(t, u):
    """23:55 — the clock, «Голубой огонёк-шмонёк», alone"""
    big = KT.frame([], 790, 160, 2.2, t, dof_k=0, bokeh=4)
    O.overlay(big, O.sticker('23:55', fg=(255, 236, 120), size=80), 380, 900, 1.0)
    return big


# ================================================================ hallway
def nina_at_door(t, plates=False):
    m = KH.mouth('nina', t)

    def fn(CH, v):
        if plates:                                                                         # the whole entrance behind her
            for i, (who, x, y, s) in enumerate((('gena', 1150, 640, 16.0), ('zina', 1010, 600, 14.0), ('lyuba', 1190, 610, 14.5))):
                if who == 'gena':
                    G.gena(CH, v.cam(x, y + 40, s, flip=True), dict(F.VPOSE['overhead']), t, KH.mouth('gena', t), 'happy')
                else:
                    F.babushka(CH, v.cam(x, y, s), t, who, 'stand', expr='smug', look=-0.5,
                               hand_n=F.H(4.0, 13.0), prop_n=lambda L_, h: F.ell(L_, h, 2.2, 0.7, (250, 250, 250), 0, None, (200, 200, 210)))
            F.tamara(CH, v.cam(1240, 660, 15.0, flip=True), t, 0.0, 'smug', 0.0, hand_n=F.H(4.0, 13.0),
                     prop_n=lambda L_, h: F.ell(L_, h, 2.2, 0.7, (250, 250, 250), 0, None, (200, 200, 210)))
        L = Layer(v.wcam())
        u = 17.0
        F.ell(L, (1080, 690 + 2 * u), 4.6 * u, 4.4 * u, (110, 112, 120), 0, (140, 142, 150), (80, 82, 90))
        F.outline(L); CH.add(L)
        F.nina(CH, v.cam(1080, 690 - 1.5 * u, u, flip=True), t, m, 'blissful' if not plates else 'smug', bath=False, outfit='coat', look=0.6,
               hand_n=F.H(4.6, 10.0), prop_n=lambda L_, h: F.ell(L_, h, 1.0, 0.95, (255, 150, 40), 0, (255, 190, 90), (210, 110, 20)))
        H2 = Layer(v.cam(1080, 690 - 1.5 * u, u, flip=True)); VF.fur_hat(H2, F.H(1.0, 14.6), 1.0); F.outline(H2); CH.add(H2)
    return V.Act(fn, 1080, 700, 0.7)


def r_door(t, u):
    """«Кто там в такое время?» — the hallway with garlands, Valera shuffles to the door"""
    acts = [KH.valera(lerp(760, 860, u / 1.8), 700.0, 19.0, t, F.vwalk(t, 5.0, 0.2), flip=False, base=(0.8, 0.0))]
    return KH.frame(acts, 860, 400, 1.0, t, par=(-6 + 6 * u, 0), dof_k=18, pre=V.shadows((820, 700, 90)))


def r_nina(t, u):
    acts = [nina_at_door(t), KH.valera(840.0, 710.0, 19.0, t, 'stand', flip=False, base=(0.9, 0.0))]
    return KH.frame(acts, 1010, 420, 1.55, t, par=(-6 + 6 * u, 0), dof_k=24, focus=0.7)


def r_crowd(t, u):
    """«И НАМ!» — pull back: the whole entrance with empty plates behind Nina"""
    k = sm(u / 0.5)
    acts = [nina_at_door(t, plates=True), KH.valera(840.0, 710.0, 19.0, t, 'shrug', flip=False, base=(0.9, 0.0))]
    return KH.frame(acts, lerp(1010, 1000, k), lerp(420, 400, k), lerp(1.55, 1.05, k), t, dof_k=14, focus=0.7, hits=[(t - u + 0.05, 1.0)])


def r_v_all(t, u):
    """«Оливье — на всех! По уставу!» — beaming, he grabs the fridge handle"""
    un = 19.0
    acts = [fridge_frame(t, open_=sm((u - 2.2) / 0.5)), KT.valera(760.0, 760.0, un, t, dict(F.VPOSE['point'], n=(9.0, 17.0)), flip=False,
                                                                    near=0.72, base=(0.6, -0.2))]
    return KT.frame(acts, 820, 340, 1.15, t, par=(-6 + 6 * u, 0), dof_k=24, focus=0.72, eps=0.03,
                    extra=lambda b, v: D.blit(b, v, FRIDGE_SIGN, 905, 330) if u < 2.3 else None)


def r_fridge(t, u):
    """«Пост сдал.» — the fridge open: an empty basin, the cat round as a ball, in mayonnaise"""
    return KT.frame([fridge_frame(t, open_=1.0, cat_in=True)], 940, 390, 2.2, t, par=(0, 0), dof_k=20, focus=0.4, hits=[(t - u + 0.05, 0.8)])


def r_shuba(t, u):
    """«Я шубу принесла.» — Nina holds up a glass dish of herring under a fur coat"""
    def fn(CH, v):
        u_ = 17.0
        F.nina(CH, v.cam(560, 620, u_), t, KT.mouth('nina', t), 'smug', bath=False, outfit='coat', look=0.4, hand_n=F.H(5.4, 13.0),
               prop_n=lambda L_, h: (F.ell(L_, (h[0] + 1.5, h[1] - 1.0), 3.0, 1.3, (230, 236, 246), 0, None, (190, 200, 216)),
                                     F.ell(L_, (h[0] + 1.5, h[1] - 1.6), 2.6, 0.8, (176, 60, 110)), F.ell(L_, (h[0] + 1.5, h[1] - 2.0), 2.2, 0.4, (250, 246, 220))))
        H2 = Layer(v.cam(560, 620, u_)); VF.fur_hat(H2, F.H(1.0, 14.6), 1.0); F.outline(H2); CH.add(H2)
    return KT.frame([V.Act(fn, 560, 720, 0.72)], 590, 380, 1.5, t, par=(-4 + 6 * u, 0), dof_k=24, focus=0.72, eps=0.03)


def r_table(t, u):
    """the table: everyone came; fireworks in the window; «Двадцать лет в армии… и первый Новый год — не один.»"""
    def guests(CH, v):
        F.babushka(CH, v.cam(470, 640, 12.5), t, 'zina', 'stand', expr='smug', look=0.6)
        F.babushka(CH, v.cam(870, 640, 12.5), t, 'lyuba', 'stand', expr='normal', look=-0.6)
        G.gena(CH, v.cam(805, 720, 13.5, flip=True), dict(F.VPOSE['overhead']), t, 0.0, 'happy')
        F.tamara(CH, v.cam(545, 700, 13.0), t, 0.0, 'smug', 0.0)
        F.nina(CH, v.cam(728, 600, 13.0, flip=True), t, 0.0, 'blissful', bath=False, outfit='coat', look=-0.6)
        H2 = Layer(v.cam(728, 600, 13.0, flip=True)); VF.fur_hat(H2, F.H(1.0, 14.6), 1.0); F.outline(H2); CH.add(H2)
    acts = [V.Act(guests, 640, 760, 0.72),
            KT.valera(650.0, 770.0, 15.5, t, dict(F.VPOSE['proud'], n=(3.0, 21.0)), flip=False, near=0.73, base=(0.6, -0.2),
                      hand_n=F.H(3.0, 21.0), prop_n=lambda L, h: F.poly(L, [(h[0] - 0.8, h[1] - 2.6), (h[0] + 0.8, h[1] - 2.6), (h[0] + 0.6, h[1]), (h[0] - 0.6, h[1])], (240, 200, 120)))]

    def ex(big, v):
        for i in range(3):
            ox, oy = v.opt(280 + 110 * i, 90 + 20 * (i % 2))
            if ((t * 1.3 + i * 0.37) % 1.0) < 0.5: M.sparkle(big, ox, oy, t, px=9, col=VF.GARLAND[i])
    return KT.frame(acts, 668, 400, 0.9, t, par=(-8 + 10 * u / 4.3, 0), dof_k=10, focus=0.72, eps=0.03, extra=ex, bokeh=14)


def r_cat_end(t, u):
    """«Традиция.» — the round cat on the table by the empty basin, sparkles; CUT"""
    acts = [KT.cat(330.0, 540.0, 12.0, t, 'loaf', base=0.75, near=0.8, expr='smug')]

    def ex(big, v):
        for i in range(4): M.sparkle(big, 200 + 220 * i, 500 + 60 * (i % 2), t + i * 0.2, px=8, col=VF.GARLAND[i])
    return KT.frame(acts, 330, 440, 2.0, t, dof_k=26, focus=0.8, extra=ex, bokeh=16)


SHOT = dict(hook=r_hook, tam=r_tam, cat_basket=r_cat_basket, guard=r_guard, cat_lick=r_cat_lick, clock=r_clock, door=r_door, nina=r_nina,
            crowd=r_crowd, v_all=r_v_all, fridge=r_fridge, shuba=r_shuba, table=r_table, cat_end=r_cat_end,
            end=lambda t, u: r_cat_end(t, u + 1.2))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 6, ['ОЛИВЬЕ ЗА 3 000?!'], hook_t=(0.06, 2.4), hook_y=150,
              stickers=[(O.sticker('3 000 ₽', fg=(255, 236, 120), size=72), 0.3, T0['tam'] + 1.5, 800, 1120),
                        (O.sticker('ШУБА В 2 РАЗА ДЕШЕВЛЕ', fg=(255, 170, 200), size=50), T0['cat_basket'] + 0.5, T0['guard'], 540, 420),
                        (O.sticker('ВСЕ К ВАЛЕРЕ', fg=(255, 236, 120), size=78), T0['crowd'] + 0.1, T0['v_all'] + 1.2, 540, 420),
                        (O.sticker('ПОСТ СДАЛ', fg=(255, 130, 150), size=76), T0['fridge'] + 0.4, T0['shuba'], 540, 420)],
              flashes=[TL.TWIST, T0['crowd'], T0['fridge']], mosaics=[T0['guard'], T0['door'], T0['table']],
              cap_y={'hook': 1540, 'tam': 1300, 'cat_basket': 1560, 'cat_lick': 1560, 'nina': 1620, 'crowd': 1620, 'fridge': 1620,
                     'shuba': 1620, 'table': 1680, 'cat_end': 1600}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • СЕЗОН 3')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = SHOT[s['name']](t, t - s['t0'])
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
