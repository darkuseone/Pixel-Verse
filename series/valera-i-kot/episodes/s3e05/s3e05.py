"""S03E05 «Кто на моей даче?!» — closes the S02 hook «СЕЗОН 3: ДАЧА». Golden winter sunset, the dacha plot: smoke from HIS chimney.
Valera waist-deep in snow with binoculars, the cat in the backpack («Воры. Тёплые.»); he crawls past «СНТ "РАССВЕТ". ЗИМОЙ НЕ ЧИСТИМ»,
reads the tracks («Двое. В валенках. Профессионалы.») — next to them sunflower husks and a pink mitten (the clue: Zina). Shovel like a
rifle: «Всем лежать! Работает прапорщик!» TWIST: steam — Zina and Lyuba in sauna hats and towels by the stove, samovar, his jars
«ВАЛЕРА 2025»: «Дверь закрой. Тепло выпускаешь.» — «Мы тут с ноября. У тебя печка лучше.» — «Это моя дача!» — «А огурчики твои —
вкусные.» Cut: Valera in a towel between them, tea from a saucer: «…По уставу.» Cat on the stove: «Так точно. Дача — сдана.» CUT.
  python3 s3e05.py test … | frames … | all [4] | shots <i>…      then  python3 mix.py <noaudio.mp4> final.mp4"""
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
from props import jars as J
from props import vikfest as VF
from props import vik3 as V
import timeline as TL

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА ФИНАЛ: ОЛИВЬЕ ЗА 3 000'))
T0 = TL.T0
BG = PATHS.series(TL.SLUG) / 'bg'
OUT = ST.ai_world(BG / 'dacha_out.png')
IN = ST.ai_world(BG / 'dacha_in.png')

INK, RED, BLUE, PAPER = (34, 30, 30), (186, 30, 34), (40, 60, 150), (244, 238, 220)
D.attach(OUT, [
    (R.plate(100, 54, ['СНТ «РАССВЕТ»', 'ЗИМОЙ', 'НЕ ЧИСТИМ'], bg=(236, 220, 180), colors=[(30, 90, 60), INK, RED], weights=[0.8, 0.6, 0.8],
             border=(110, 80, 50), pad=2.5), 946, 538),
    (R.plate(40, 16, ['ВАЛЕРА', 'УЧ. 47'], bg=(250, 236, 200), colors=[INK, RED], border=(110, 80, 50), pad=1.2), 690, 380),
    (R.plate(46, 14, ['ОСТОРОЖНО, ЗЛОЙ КОТ'], bg=(255, 220, 70), colors=[INK], border=INK, pad=1.0, tilt=-4), 780, 470),
])
D.attach(IN, [
    (R.plate(40, 50, ['ДЕКАБРЬ', '28', 'ДО НГ: 3'], bg=(250, 246, 236), colors=[RED, INK, BLUE], weights=[0.5, 1, 0.45], border=(150, 130, 110),
             pad=2), 720, 265),
    (R.plate(60, 14, ['БАНЯ ОТКРЫТА!'], bg=(200, 40, 50), colors=[(255, 230, 140)], border=(110, 20, 30), pad=1.0, tilt=3), 1000, 260),
])

FACES = {'valera': [(0.0, 0, 'panic'), ('crawl', 0, 'command'), ('tracks', 0, 'whisper'), ('kick', 0, 'shout'), ('burst', 0, 'command'),
                    ('reveal', 0, 'shock'), ('zina', 0, 'stunned'), ('v_mine', 0, 'angry'), ('pickle', 0, 'annoyed'), ('bliss', 0, 'joy'),
                    ('cat_stove', 0, 'tender')]}


def light_out(v):
    sx, sy = v.opt(130.0, 280.0)
    return Light(amb=(1.04, 0.96, 1.02), keys=[(sx, sy, 800, (255, 190, 120), 0.45)], rim=(-1, -0.5, (255, 160, 120), 0.55), grad=(1.06, 0.92))


def light_in(v):
    fx_, fy_ = v.opt(1060.0, 600.0)
    return Light(amb=(1.06, 0.96, 0.88), keys=[(fx_, fy_, 1100, (255, 170, 90), 0.75)], rim=(1, -0.3, (255, 180, 110), 0.5), grad=(1.04, 0.95))


KO = V.Kit(EPI, T0, OUT, BG / 'dacha_out.png', light_out, faces=FACES)
KI = V.Kit(EPI, T0, IN, BG / 'dacha_in.png', light_in, faces=FACES, snow=False)
KI.faces = KO.faces

BENCH_Y, ZX, LX, VX_ = 668.0, 620.0, 860.0, 740.0
UB = 15.0                                    # grannies indoors
CHIMNEY = (372.0, 118.0)


def smoke(big, v, t):
    B.steam(big, v, t, CHIMNEY[0], CHIMNEY[1], -99, n=10, rise=220, size=70, a=0.6, seed=4)


def backpack_cat(CH, v, x, y, k, t, talk=True):
    """a green army backpack with the cat's head sticking out of the top, frost on the nose"""
    L = Layer(v.wcam())
    F.ell(L, (x, y), 5.2 * k, 6.2 * k, (80, 110, 70), 0, (110, 140, 90), (56, 80, 48))
    F.cap(L, (x - 4.6 * k, y - 2.0 * k), (x + 4.6 * k, y - 2.0 * k), 0.6 * k, 0.6 * k, (60, 86, 52))
    F.ell(L, (x, y + 2.4 * k), 2.6 * k, 1.8 * k, (70, 98, 62), 0, None, (50, 72, 44))
    F.outline(L); CH.add(L)
    C = Layer(v.wcam())
    lid, m = KO.cat_lid(t, 0.55) if talk else (0.6, 0.0)
    Q = F.cat_head(C, (x, y - 6.0 * k), 3.3 * k, lid=lid, mouth=m, look=(0.1, 0.0))
    F.cat_whiskers(C, Q, k)
    F.ell(C, Q(0, -0.6), 0.5 * k, 0.25 * k, (220, 240, 255))                     # frost on the nose
    F.outline(C, F.KC['ol']); CH.add(C)


def babki_in(t, towels=True, zina_pickle=False):
    def fn(CH, v):
        L0 = Layer(v.wcam())                                                       # the bench by the stove
        F.cap(L0, (ZX - 4 * UB, BENCH_Y), (LX + 5 * UB, BENCH_Y), 0.8 * UB, 0.8 * UB, (150, 100, 60), (186, 130, 80), (110, 70, 40))
        for x in (ZX - 3 * UB, LX + 4 * UB): F.cap(L0, (x, BENCH_Y), (x, BENCH_Y + 3.5 * UB), 0.5 * UB, 0.5 * UB, (120, 80, 48))
        F.outline(L0); CH.add(L0)
        for who, x, look in (('zina', ZX, 0.6), ('lyuba', LX, -0.6)):
            kw = dict(hand_n=F.H(4.2, 13.0), prop_n=lambda L_, h: F.cap(L_, (h[0], h[1] - 1.2), (h[0] + 0.4, h[1] + 1.2), 0.7, 0.6, (70, 150, 60), (110, 190, 90), (40, 100, 40))) \
                if (who == 'zina' and zina_pickle) else {}
            F.babushka(CH, v.cam(x, BENCH_Y, UB), t, who, 'sit', mouth=KI.mouth(who, t, 2.0), expr='smug' if who == 'zina' else 'normal',
                       look=look, **kw)
            Lh = Layer(v.cam(x, BENCH_Y, UB))
            if towels: VF.towel(Lh, F.H(0.4, 6.2), 0.55, stripe=(220, 60, 80) if who == 'zina' else (60, 130, 220))
            F.outline(Lh); CH.add(Lh)
    return V.Act(fn, (ZX + LX) / 2, BENCH_Y, 0.8)


def jars_act():
    def fn(CH, v):
        L = Layer(v.wcam())
        for i, kind in enumerate(('cuke', 'tomato', 'cuke')):
            J.jar(L, 250 + i * 46, 468, h=64, kind=kind, label=True)
        F.outline(L); CH.add(L)
    return V.Act(fn, 300, 470, 0.7)


LABEL = R.plate(30, 10, ['ВАЛЕРА 2025'], bg=(250, 246, 226), colors=[RED], border=INK, pad=0.8)


def steam_room(big, v, t, k=1.0):
    for i in range(3): B.steam(big, v, t, 400 + i * 260, 640, -99, n=6, rise=260, size=90, a=0.35 * k, seed=i)


# ================================================================ shots (outside)
def r_hook(t, u):
    """«Из моей трубы дым!» — close-up: waist-deep in snow, binoculars, the cottage with smoking chimney behind"""
    cx, cy, Z = 470, 400, 1.3
    un = 19.0
    x, y = V.place(cx, cy, Z, 230, 300, un, flip=True)
    acts = [KO.valera(x, y, un, t, dict(F.VPOSE['shout'], n=(5.0, 21.0), f=(4.0, 21.5)), flip=True, near=0.98, base=(-0.6, -0.3),
                      hand_n=F.H(5.0, 21.0), prop_n=lambda L, h: VF.binoculars(L, (h[0] - 0.4, h[1] + 0.6), 1.2), outfit='street', hat='ushanka')]

    def ex(big, v):
        smoke(big, v, t)
        L = Layer(v.wcam())                                                         # the snowdrift round his waist
        F.ell(L, (x, y - 9 * un), 13 * un, 5 * un, VF.SNOW[0], 0, VF.SNOW[1], VF.SNOW[2])
        F.outline(L, (120, 134, 170)); CH = Chars(); CH.add(L); CH.comp(big, light_out(v))
    return KO.frame(acts, cx, cy, Z, t, par=(-14 + 10 * u, 0), dof_k=32, focus=0.98, extra=ex, hits=[(0.05, 0.9)])


def r_cat_pack(t, u):
    def fn(CH, v): backpack_cat(CH, v, 520, 660, 14.0, t)
    return KO.frame([V.Act(fn, 520, 660, 0.97)], 520, 470, 1.4, t, par=(8 - 6 * u, 0), dof_k=40, focus=0.97, extra=lambda b, v: smoke(b, v, t))


def r_crawl(t, u):
    """«Двадцать лет в армии! Беру штурмом!» — he crawls on his belly through the snow past the СНТ sign, shovel on the back"""
    x = lerp(1000, 760, u / 2.9)
    un = 5.0

    def fn(CH, v):
        F.valera_prone(CH, v.cam(x, 660, un, flip=True), t, 1.0, KO.mouth('valera', t), 'whisper', -0.5)
    return KO.frame([V.Act(fn, x, 660, 0.8)], x - 40, 520, 1.6, t, par=(-10 + 8 * u, 0), dof_k=28, focus=0.8, extra=lambda b, v: smoke(b, v, t))


def r_tracks(t, u):
    """the insert: felt-boot prints, sunflower husks and a PINK MITTEN in the snow by the porch"""
    def fn(CH, v):
        L = Layer(v.wcam())
        VF.mitten(L, (505, 560), 6.0)
        F.outline(L); CH.add(L)
    return KO.frame([V.Act(fn, 505, 560, 0.85)], 495 + 4 * u, 545, 3.2, t, par=(6 - 6 * u, 0), dof_k=30, focus=0.82,
                    extra=lambda b, v: VF.husks(b, v, 470, 572, n=26, r=46))


def r_cat_pack2(t, u): return r_cat_pack(t, u + 1.0)


def r_kick(t, u):
    """«Всем лежать! Работает прапорщик!» — at the porch, the shovel like a rifle, kicking the door"""
    un = 7.6
    x, y = 640.0, 560.0
    acts = [KO.valera(x, y, un, t, dict(F.VPOSE['hold'], n=(6.0, 14.0), f=(5.0, 15.0)), flip=True, base=(-0.9, 0.0),
                      hand_n=F.H(6.0, 14.0), prop_n=lambda L, h: VF.shovel(L, h, -0.35, 1.0), outfit='street', hat='ushanka')]
    return KO.frame(acts, 590, 430, 1.9, t, par=(-8 + 6 * u, 0), dof_k=26, hits=[(t - u + 2.4, 1.0)], extra=lambda b, v: smoke(b, v, t))


# ================================================================ shots (inside)
def r_burst(t, u):
    """the door flies open: a white cloud of steam fills the room"""
    big = KI.frame([babki_in(t)], 740, 440, 1.0, t, dof_k=0, bokeh=0)
    k = 1 - sm((u - 0.15) / 0.5)
    f = big.astype(np.float32); big[:] = np.clip(f * (1 - 0.85 * k) + 245 * 0.85 * k, 0, 255).astype(np.uint8)
    return big


def r_reveal(t, u):
    """TWIST: the steam clears — Zina and Lyuba in sauna hats and towels by the stove, samovar, his jars «ВАЛЕРА 2025»"""
    k = sm(u / 0.6)

    def ex(big, v):
        steam_room(big, v, t, 1.0 - 0.5 * k)
        for i in range(3): D.blit(big, v, LABEL, 238 + i * 46, 488)
    acts = [babki_in(t), jars_act(), KI.valera(130.0, 700.0, 17.0, t, dict(F.VPOSE['hold'], n=(6.0, 14.0)), flip=False, base=(0.8, 0.0),
                                               hand_n=F.H(6.0, 14.0), prop_n=lambda L, h: VF.shovel(L, h, -0.35, 1.0), outfit='street', hat='ushanka')]
    return KI.frame(acts, lerp(700, 740, k), 450, lerp(1.25, 0.98, k), t, par=(lerp(-10, 6, k), 0), dof_k=12, extra=ex, hits=[(TL.TWIST, 1.0)])


def r_zina(t, u, pickle=False):
    def ex(big, v): steam_room(big, v, t, 0.5)
    return KI.frame([babki_in(t, zina_pickle=pickle)], ZX + 40 + 4 * u, 445, 1.6, t, par=(-6 + 6 * u, 0), dof_k=30, focus=0.8, extra=ex)


def r_v_mine(t, u):
    cx, cy, Z = 400, 430, 1.35
    un = 19.0
    x, y = V.place(cx, cy, Z, 140, 270, un, flip=False)
    acts = [KI.valera(x, y, un, t, 'hips', flip=False, near=0.98, base=(0.8, 0.0), outfit='street', hat='ushanka')]

    def ex(big, v):
        hx, hy = V.head_px(x, y, un, v, flip=False); M.vein(big, hx, hy, 3.4 * un * Z * 3, t, side=1, px=8)
    return KI.frame(acts, cx, cy, Z, t, par=(6 - 6 * u, 0), dof_k=34, focus=0.98, extra=ex, hits=[(t - u + 0.1, 0.7)])


def r_bliss(t, u):
    """«…По уставу.» — Valera in a towel and a sauna hat between the grannies, tea from a saucer"""
    def vfn(CH, v):
        E, m, lk = KI.vface(t, (0.2, 0.0))
        F.valera(CH, v.cam(VX_, BENCH_Y + 0.5 * UB, UB * 1.05), dict(F.VPOSE['sit'], n=(4.4, 18.6)), t, m, E, 'towel', look=lk,
                 hand_n=F.H(4.4, 18.6), prop_n=lambda L, h: F.ell(L, (h[0] + 0.8, h[1] - 0.2), 1.6, 0.5, (240, 240, 250), 0, None, (200, 200, 220)))
        Lh = Layer(v.cam(VX_, BENCH_Y + 0.5 * UB, UB * 1.05)); VF.bath_hat(Lh, F.H(0.9, 23.6), 1.1); F.outline(Lh); CH.add(Lh)
    acts = [babki_in(t), V.Act(vfn, VX_, BENCH_Y, 0.8)]

    def ex(big, v):
        steam_room(big, v, t, 0.6)
        x, y = VX_, BENCH_Y + 0.5 * UB
        ox, oy = v.opt(x + 1.0 * UB, y - 22 * UB)
        for i in range(3): M.sparkle(big, ox - 60 + 60 * i, oy - 30, t + 0.3 * i, px=6, col=(255, 230, 160))
    return KI.frame(acts, VX_ + 10, 470, 1.6, t, par=(-4 + 6 * u, 0), dof_k=24, focus=0.8, extra=ex)


def r_cat_stove(t, u):
    """«Так точно. Дача — сдана.» — the cat lies on the warm stove-bed, eyes half shut"""
    acts = [KI.cat(1010.0, 286.0, 8.0, t, 'loaf', base=0.7, near=0.6)]
    return KI.frame(acts, 1010, 240, 2.4, t, par=(4 - 6 * u, 0), dof_k=30, focus=0.6)


SHOT = dict(hook=r_hook, cat_pack=r_cat_pack, crawl=r_crawl, tracks=r_tracks, cat_pack2=r_cat_pack2, kick=r_kick, burst=r_burst,
            reveal=r_reveal, zina=r_zina, v_mine=r_v_mine, pickle=lambda t, u: r_zina(t, u, True), bliss=r_bliss, cat_stove=r_cat_stove,
            end=lambda t, u: r_cat_stove(t, u + 2.6))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 5, ['КТО НА МОЕЙ ДАЧЕ?!'], hook_t=(0.06, 3.0), hook_y=150,
              stickers=[(O.sticker('ДВОЕ. В ВАЛЕНКАХ', fg=(255, 236, 120), size=56), T0['tracks'] + 0.6, T0['cat_pack2'], 540, 420),
                        (O.sticker('БАБКИ?!', fg=(255, 130, 150), size=90), TL.TWIST + 0.45, T0['zina'] + 0.5, 540, 420),
                        (O.sticker('С НОЯБРЯ', fg=(255, 236, 120), size=64), T0['zina'] + 1.0, T0['v_mine'], 540, 420)],
              flashes=[TL.TWIST], mosaics=[T0['bliss']],
              cap_y={'hook': 1540, 'v_mine': 1540, 'cat_pack': 1720, 'cat_pack2': 1720, 'zina': 1680, 'pickle': 1680, 'reveal': 1680, 'cat_stove': 1460,
                     'bliss': 1560}, cap_default=1500)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • СЕЗОН 3')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = SHOT[s['name']](t, t - s['t0'])
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
