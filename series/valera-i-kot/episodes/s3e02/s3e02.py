"""S03E02 «5 000 за ёлку?!» — the tree market by «Пятнюшка»: Tamara (puffer, knitted hat) sells a bald three-branch tree for 5 000.
Valera bargains «по-армейски»: 3 000 — «Три так три» (a saw whirs under the counter), 1 000 — «Ладно» (needles fly), 500 — «Договорились.
Пакет — девяносто.» TWIST: she sets a 20-cm treetop on the counter; behind her the tree lies sawn into priced pieces. «А где остальная
ёлка?!» — «На остальные деньги.» Home: the top in a jar on a stool, one ornament, the cat is bigger than the tree; «Сэкономил четыре
пятьсот!» — the twig snaps, the ball shatters. Cut. (No CTA tail: owner 29.11.2026.)
  python3 s3e02.py test … | frames … | all [4] | shots <i>…      then  python3 mix.py <noaudio.mp4> final.mp4"""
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
from props import panelka as PK
from props import vikfest as VF
from props import vikwinter as VW
from props import vik3 as V
import timeline as TL

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: ОНИ ЗНАЮТ ВСЁ'))
T0 = TL.T0
BG = PATHS.series(TL.SLUG) / 'bg'
TM = ST.ai_world(BG / 'tree_market.png')
KIT_W = PK.build()['kitchen']

INK, RED, GREEN_I, PAPER = (34, 30, 30), (186, 30, 34), (30, 110, 60), (244, 238, 220)
D.attach(TM, [
    (R.plate(52, 40, ['ЁЛКИ', 'НЕ ТРОГАТЬ —', 'ПЛАТИТЬ'], bg=(250, 246, 232), colors=[RED, INK, INK], weights=[1, 0.55, 0.55], border=(120, 80, 40),
             pad=2), 166, 447),
    (R.plate(58, 40, ['ПЯТНЮШКА', '24 ЧАСА'], bg=(255, 220, 70), colors=[RED, INK], weights=[1, 0.6], border=INK, pad=2), 901, 416),
    (R.plate(70, 16, ['ЁЛКА 2 М — 5 000'], bg=PAPER, colors=[INK], border=(120, 80, 40), pad=1.5, tilt=-2), 330, 590),
    (R.plate(24, 12, ['5 000'], bg=(255, 236, 90), colors=[RED], border=INK, pad=1.2), 815, 520),
    (R.plate(24, 12, ['4 999'], bg=(255, 236, 90), colors=[RED], border=INK, pad=1.2, tilt=5), 1010, 505),
    (R.plate(28, 12, ['6 500'], bg=(255, 236, 90), colors=[RED], border=INK, pad=1.2, tilt=-4), 520, 548),
    (R.plate(40, 12, ['БЕЗ СДАЧИ'], bg=(236, 70, 60), colors=[(255, 240, 200)], border=INK, pad=1.2), 70, 530),
    (R.plate(84, 14, ['С НОВЫМ ГОДОМ!'], bg=(200, 30, 50), colors=[(255, 226, 110)], border=(110, 20, 30), pad=1.2), 640, 300),
])
D.attach(KIT_W, [
    (R.plate(70, 120, ['ДЕКАБРЬ', '1', 'ДО НГ: 30'], bg=(250, 246, 236), colors=[RED, INK, (40, 60, 150)], weights=[0.5, 1, 0.4],
             border=(150, 130, 110), pad=3), 1180, 150),
])


def light_tm(v):
    lx, ly = v.opt(1148.0, 336.0); wx, wy = v.opt(790.0, 440.0)
    return Light(amb=(0.92, 0.96, 1.1), keys=[(lx, ly, 640, (255, 214, 140), 0.55), (wx, wy, 900, (255, 200, 120), 0.45)],
                 rim=(1, -0.5, (255, 190, 150), 0.4), grad=(1.04, 0.95))


def light_k(v):
    lx, ly = v.opt(*PK.LAMP_K)
    return Light(amb=(1.04, 0.98, 0.94), keys=[(lx, ly, 1200, (255, 196, 130), 0.8)], rim=(-1, -0.4, (186, 212, 255), 0.35), grad=(1.04, 0.92))


FACES = {'valera': [(0.0, 0, 'shock'), ('tam1', 0, 'stunned'), ('v_forest', 0, 'angry'), ('tam2', 0, 'annoyed'), ('slam', 0, 'command'),
                    ('saw1', 0, 'smug'), ('v_1000', 0, 'joy'), ('saw2', 0, 'smug'), ('v_500', 0, 'proud'), ('tam_deal', 0, 'joy'),
                    ('tam_deal', 0.5, 'stunned'), ('reveal', 0, 'shock'), ('v_where', 0, 'shock'), ('tam_rest', 0, 'defeated'),
                    ('home', 0, 'proud'), ('cat_home', 0, 'tender'), ('salute', 0, 'proud'), ('snap', 0.1, 'shock')]}
K3 = V.Kit(EPI, T0, TM, BG / 'tree_market.png', light_tm, faces=FACES)
KH = V.Kit(EPI, T0, KIT_W, BG / 'kitchen.png', light_k, faces=FACES, twinkle=False, snow=False)
KH.faces = K3.faces

TAM = (175.0, 566.0, 3.9)                    # Tamara behind the booth counter (counter top y≈510)
VAL = (330.0, 640.0, 4.6)                    # Valera in front of the counter, facing left
PIECES = (100.0, 512.0)                      # the sawn tree lies on the counter top, left of the treetop (seen on the pull-back)


def tamara_act(t, x=TAM[0], y=TAM[1], un=TAM[2], bend=0.0, hands=None, expr='bored', near=0.455, gum=0.0):
    m = K3.mouth('tamara', t)

    def fn(CH, v):
        yy = y + bend * 9 * un
        kw = dict(hand_n=hands[0], prop_n=hands[1]) if hands else {}
        F.tamara(CH, v.cam(x, yy, un), t, m, expr, gum, **kw)
        VF.puffer(CH, v.cam(x, yy, un), t)
    return V.Act(fn, x, y, near)


def saw_act(t, u, k=1.0):
    """under the counter: only the saw blade pokes up and strokes, needles fly"""
    def fn(CH, v):
        L = Layer(v.wcam())
        dx = 18 * math.sin(t * 22)
        VF.saw(L, (TAM[0] + 14 + dx, 506.0), ang=-1.1, k=3.6)
        F.outline(L); CH.add(L)
    return V.Act(fn, TAM[0], TAM[1], 0.455)


def needles(big, v, t, t0, n=36):
    rng = np.random.default_rng(int(t * 30))
    for i in range(n):
        ph = ((t - t0) * 1.4 + i / n) % 1.0
        x = TAM[0] + 30 + (i * 37 % 90 - 45) * ph * 1.6
        y = 505 - 140 * ph + 160 * ph * ph
        ox, oy = v.opt(x, y)
        s = max(2, int(3 * v.Z))
        ang = rng.uniform(0, math.pi)
        for j in range(4):
            px, py = int(ox + math.cos(ang) * j * s * 0.7), int(oy + math.sin(ang) * j * s * 0.7)
            if 0 <= px < big.shape[1] - s and 0 <= py < big.shape[0] - s: big[py:py + s, px:px + s] = (40 + 20 * (i % 3), 130, 70)


def bald_tree(scale=1.0):
    return lambda L, h: VF.fir(L, (h[0] + 0.3, h[1] + 1.0), h=11 * scale, bald=True, k=1.6)


def top_tree(x, y, k):
    """the 20-cm treetop standing on the counter (world px base)"""
    def fn(L):
        VF.fir(L, (x, y), h=9.0, w=4.6, tiers=3, k=k)
        VF.ornament(L, (x + 1.6 * k, y - 4.0 * k), 0.9 * k)
    return fn


def pieces_act(t, show=1.0):
    def fn(CH, v):
        L = Layer(v.wcam())
        un = 3.8
        VF.fir(L, (PIECES[0] - 34, PIECES[1]), h=8, w=11, tiers=2, cut_top=None, k=un * 0.8, snow=0.6)  # the bottom
        VF.fir(L, (PIECES[0] + 30, PIECES[1]), h=7, w=8, tiers=2, k=un * 0.8, snow=0.6, seed=4)          # the middle
        F.outline(L); CH.add(L)
    return V.Act(fn, PIECES[0], PIECES[1] + 5, 0.52)


TAGS = [R.plate(40, 13, ['НИЗ — 2 000'], bg=(255, 236, 90), colors=[RED], border=INK, pad=1.2),
        R.plate(52, 13, ['СЕРЕДИНА — 2 500'], bg=(255, 236, 90), colors=[RED], border=INK, pad=1.2),
        R.plate(46, 13, ['ВЕРХУШКА — 500'], bg=(120, 230, 140), colors=[INK], border=INK, pad=1.2)]


def tags(big, v, top=True):
    D.blit(big, v, TAGS[0], PIECES[0] - 56, PIECES[1] - 44)
    D.blit(big, v, TAGS[1], PIECES[0] + 4, PIECES[1] - 38)
    if top: D.blit(big, v, TAGS[2], 190, 478)


# ================================================================ shots (tree market)
def r_hook(t, u):
    """«Пять тысяч?! За эту лысую?!» — close-up: he holds a bald three-branch fir up to his face; price tag 5 000"""
    cx, cy, Z = 420 - 10 * sm(u / 2.5), 470, 1.35
    un = 20.0
    x, y = V.place(cx, cy, Z, 210, 280, un)
    acts = [tamara_act(t), K3.valera(x, y, un, t, dict(F.VPOSE['hold'], n=(6.4, 21.0), f=(5.4, 17.0)), flip=True, near=0.98,
                                     hand_n=F.H(6.4, 21.0), prop_n=bald_tree(), outfit='home', hat='ushanka')]
    return K3.frame(acts, cx, cy, Z, t, par=(-14 + 12 * u, 0), dof_k=40, focus=0.98, hits=[(0.05, 1.0)])


def r_tam(t, u, expr='bored', Z=2.7, gum=0.0):
    acts = [tamara_act(t, expr=expr, gum=gum)]
    return K3.frame(acts, 190 + 3 * u, 478, Z, t, par=(-8 + 6 * u, 0), dof_k=36, focus=0.46, eps=0.03)


def r_cat_bucket(t, u):
    """«Иголки — отдельно.» — the cat sits in a zinc bucket of fir branches by the fence"""
    un = 9.0
    x, y = 520.0, 700.0

    def bucket(CH, v):
        L = Layer(v.wcam())
        F.poly(L, [(x - 6 * un, y - 9 * un), (x + 6 * un, y - 9 * un), (x + 5 * un, y), (x - 5 * un, y)], (150, 160, 172))
        for j in range(3): F.cap(L, (x - 5.6 * un, y - (2 + 3 * j) * un), (x + 5.6 * un, y - (2 + 3 * j) * un), 0.2 * un, 0.2 * un, (110, 118, 130))
        for j in range(7):
            a = -1.4 + j * 0.47
            F.cap(L, (x + j * un - 3 * un, y - 9 * un), (x + math.cos(a) * 9 * un, y - 9 * un - abs(math.sin(a)) * 7 * un), 0.6 * un, 0.3 * un,
                  VF.SPRUCE[j % 2], VF.SPRUCE[1], VF.SPRUCE[2])
        F.outline(L); CH.add(L)
    acts = [V.Act(bucket, x, y, 0.97), K3.cat(x, y - 9.5 * un, un * 0.95, t, 'sit', base=0.55, near=0.98)]
    return K3.frame(acts, 520, 520, 1.4, t, par=(10 - 8 * u, 0), dof_k=40, focus=0.97)


def r_v_cu(t, u, pose='point', base=(-0.6, 0.0), Z=1.35, hx=200, hy=270, un=18.0, hits=(), extra=None):
    cx, cy = 400, 470
    x, y = V.place(cx, cy, Z, hx, hy, un)
    acts = [K3.valera(x, y, un, t, pose, flip=True, near=0.98, base=base, hat='ushanka')]
    return K3.frame(acts, cx, cy, Z, t, par=(8 - 10 * u, 0), dof_k=40, focus=0.98, hits=hits, extra=extra)


def r_v_forest(t, u):
    return r_v_cu(t, u, dict(F.VPOSE['point'], n=(10.5, 19.0)), base=(-1.0, -0.2), hx=230)


def r_slam(t, u):
    """«Двадцать лет в армии! Торговаться умею! Три тысячи!» — two-shot over the counter, fist bangs the counter top"""
    k = sm((u - 0.45) / 0.12)
    fist = (F.H(5.6, 25.2)[0] + (F.H(8.6, 12.6)[0] - F.H(5.6, 25.2)[0]) * k, F.H(5.6, 25.2)[1] + (F.H(8.6, 12.6)[1] - F.H(5.6, 25.2)[1]) * k)
    acts = [tamara_act(t, expr='bored'), K3.valera(VAL[0] - 40, VAL[1] - 20, 5.4, t, 'fist', flip=True, hand_n=fist, hat='ushanka')]
    return K3.frame(acts, 245, 500, 2.0, t, par=(-10 + 8 * u / 4, 0), dof_k=30, eps=0.03, hits=[(t - u + 0.57, 1.0)],
                    pre=V.shadows((VAL[0] - 40, VAL[1] - 20, 30)))


def r_saw(t, u, k=1.0):
    acts = [tamara_act(t, bend=0.75, expr='bored'), saw_act(t, u, k)]
    return K3.frame(acts, 200, 470, 2.2, t, par=(0, 0), dof_k=36, focus=0.46, eps=0.03,
                    extra=lambda b, v: needles(b, v, t, t - u, n=int(30 * k)))


def r_v_1000(t, u):
    def ex(b, v):
        x, y = V.place(400, 470, 1.35, 200, 270, 18.0); hx, hy = V.head_px(x, y, 18.0, v)
        for i in range(2): M.sparkle(b, hx - 80 + 160 * i, hy - 40, t + i * 0.2, px=7, col=(255, 230, 120))
    return r_v_cu(t, u, 'shrug', base=(-0.8, 0.0), extra=ex)


def r_v_500(t, u):
    return r_v_cu(t, u, dict(F.VPOSE['hips'], f=(-2.5, 27.5)), base=(-0.8, -0.1), hits=[(t - u + 0.1, 0.7)])


def r_tam_deal(t, u):
    """«Договорились. Пакет — девяносто.» — she rises with the 20-cm treetop and sets it on the counter; the camera pulls back:
    the rest of the tree lies sawn in the snow with price tags. TWIST."""
    rise = sm(u / 0.35)
    k = sm((u - 0.25) / 1.2)
    cx, cy, Z = lerp(196, 165, k), lerp(480, 520, k), lerp(3.2, 1.85, k)
    top_y = lerp(560, 512, rise)
    acts = [pieces_act(t), tamara_act(t, bend=0.75 * (1 - rise), expr='smug'),
            V.Act(lambda CH, v: (lambda L: (top_tree(205, top_y, 3.2)(L), F.outline(L), CH.add(L)))(Layer(v.wcam())), 205, 515, 0.5),
            K3.valera(VAL[0], VAL[1], VAL[2], t, 'shrug', flip=True, hat='ushanka')]
    return K3.frame(acts, cx, cy, Z, t, par=(lerp(-8, 10, k), 0), dof_k=lerp(36, 18, k), eps=0.03, hits=[(TL.TWIST, 1.0)],
                    extra=lambda b, v: tags(b, v, top=u > 0.4), pre=V.shadows((VAL[0], VAL[1], 30)))


def r_reveal(t, u): return r_tam_deal(t, u + (t - u - T0['tam_deal']))


def r_v_where(t, u):
    def ex(b, v):
        x, y = V.place(400, 470, 1.35, 200, 270, 18.0); hx, hy = V.head_px(x, y, 18.0, v)
        M.shock(b, hx, hy, 3.4 * 18 * 3 * 1.35 / 3 * 3, px=7)
        M.sweat(b, hx, hy, 3.4 * 18 * 1.35 * 3, t, side=1, px=7, t0=t - u)
    return r_v_cu(t, u, 'shrug', base=(-0.9, 0.0), extra=ex)


def r_tam_rest(t, u):
    return r_tam(t, u, 'smug', 4.5, gum=min(1.0, max(0.0, (u - 0.8) / 0.8)))


# ================================================================ shots (home kitchen)
STOOL = (760.0, 662.0)
KU = 16.5


def stool_tree(bend=0.0, snapped=False):
    def fn(CH, v):
        L = Layer(v.wcam())
        x, y = STOOL
        for dx in (-34, 34):
            F.cap(L, (x + dx, y), (x + dx * 0.8, y - 110), 4.5, 4.5, (150, 96, 56), (186, 130, 80), (110, 66, 36))
        F.ell(L, (x, y - 112), 52, 11, (176, 116, 66), 0, (206, 150, 96), (130, 80, 44))
        F.poly(L, [(x - 14, y - 118), (x + 14, y - 118), (x + 12, y - 160), (x - 12, y - 160)], (190, 220, 230))     # jar
        F.cap(L, (x - 13, y - 160), (x + 13, y - 160), 2.5, 2.5, (220, 236, 240))
        k = 6.0
        if not snapped:
            VF.fir(L, (x, y - 158), h=9.0, w=4.6, tiers=3, k=k)
            ox = x + 14 + 30 * bend; oy = y - 200 + 40 * bend
            F.cap(L, (x + 6, y - 196), (ox, oy), 1.2, 0.8, VF.SPRUCE[0])
            VF.ornament(L, (ox, oy + 7), 7.0)
        else:
            VF.fir(L, (x, y - 158), h=5.0, w=4.6, tiers=2, k=k, cut_top=None)
        F.outline(L); CH.add(L)
    return fn


def r_home(t, u):
    """home: the treetop in a jar on a stool; Valera hangs ONE ornament and the tree bends to the floor"""
    bend = sm((u - 0.2) / 0.4)
    acts = [V.Act(stool_tree(bend), STOOL[0], STOOL[1], 0.6),
            KH.valera(905.0, 668.0, KU, t, dict(F.VPOSE['point'], n=(8.4, 14.0)), flip=True, base=(-0.9, 0.3))]
    return KH.frame(acts, 830, 420, 1.0, t, par=(-6 + 6 * u, 0), dof_k=22, dens=0, bokeh=6, pre=V.shadows((905, 668, 90)))


def r_cat_home(t, u):
    """«Так точно. Зато я не уроню.» — the cat lies beside the stool: the cat is bigger than the tree"""
    acts = [V.Act(stool_tree(1.0), STOOL[0], STOOL[1], 0.6), KH.cat(655.0, 662.0, 7.2, t, 'loaf', base=0.55, near=0.7)]
    return KH.frame(acts, 700, 560, 1.75, t, par=(6 - 6 * u, 0), dof_k=30, dens=0, bokeh=6, focus=0.6)


def r_salute(t, u, snap=False):
    """«Сэкономил четыре пятьсот!» — salute to the tree… the twig snaps, the ball drops and shatters. CUT."""
    acts = [V.Act(stool_tree(1.0, snapped=snap and u > 0.08), STOOL[0], STOOL[1], 0.6),
            KH.valera(905.0, 668.0, KU, t, 'salute', flip=True, base=(-0.9, 0.3))]

    def ex(big, v):
        if snap and u > 0.08:
            k = sm((u - 0.08) / 0.25)
            for i in range(14):
                a = i * 0.45
                ox, oy = v.opt(STOOL[0] + 60 + math.cos(a) * 80 * k, 660 - abs(math.sin(a)) * 60 * k)
                s = 10
                if 0 <= ox < big.shape[1] - s and 0 <= oy < big.shape[0] - s: big[int(oy):int(oy) + s, int(ox):int(ox) + s] = (230, 60, 70) if i % 2 else (255, 255, 255)
    return KH.frame(acts, 840 if not snap else 790, 420 if not snap else 470, 1.05 if not snap else 1.35, t, par=(-4 + 4 * u, 0), dof_k=22,
                    dens=0, bokeh=6, extra=ex, hits=[(t - u + 0.08, 1.0)] if snap else ())


SHOT = dict(hook=r_hook, tam1=lambda t, u: r_tam(t, u, 'bored', 4.2, gum=0.0), cat_bucket=r_cat_bucket, v_forest=r_v_forest,
            tam2=lambda t, u: r_tam(t, u, 'annoyed', 4.4), slam=r_slam, saw1=lambda t, u: r_saw(t, u, 1.0), v_1000=r_v_1000,
            saw2=lambda t, u: r_saw(t, u, 1.6), v_500=r_v_500, tam_deal=r_tam_deal, reveal=r_reveal, v_where=r_v_where,
            tam_rest=r_tam_rest, home=r_home, cat_home=r_cat_home, salute=r_salute, snap=lambda t, u: r_salute(t, u, True))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 2, ['5 000 ЗА ЁЛКУ?!'], hook_t=(0.06, 2.4), hook_y=150,
              stickers=[(O.sticker('5 000 ₽', fg=(255, 236, 120), size=70), 0.15, T0['tam1'], 830, 1120),
                        (O.sticker('3 000', fg=(255, 236, 120), size=64), T0['slam'] + 3.0, T0['saw1'] + 1.0, 820, 420),
                        (O.sticker('1 000', fg=(255, 236, 120), size=64), T0['v_1000'] + 0.1, T0['saw2'] + 0.8, 820, 420),
                        (O.sticker('500!', fg=(120, 255, 150), size=72), T0['v_500'] + 0.4, T0['tam_deal'], 820, 420),
                        (O.sticker('ЁЛКА НА 500', fg=(120, 255, 150), size=76), TL.TWIST + 0.4, T0['v_where'], 540, 420),
                        (O.sticker('ЭКОНОМИЯ 4 500!', fg=(255, 236, 120), size=58), T0['salute'] + 0.7, T0['snap'], 540, 420)],
              flashes=[TL.TWIST, T0['snap'] + 0.08], mosaics=[T0['home']],
              cap_y={'hook': 1540, 'v_forest': 1540, 'v_1000': 1540, 'v_500': 1540, 'v_where': 1540, 'tam1': 1500, 'tam2': 1500,
                     'tam_rest': 1500, 'saw1': 1500, 'saw2': 1500, 'cat_bucket': 1520, 'cat_home': 1520}, cap_default=1420)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • СЕЗОН 3')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = SHOT[s['name']](t, t - s['t0'])
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
