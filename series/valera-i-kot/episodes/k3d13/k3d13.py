"""3D-скетч 13 «ВАС ЗАТОПИЛИ!» (Валера и кот 3D, неделя 3 «Новые тарифы», серия 2, 20.12.2026). Three.js world, v2 post chain.
Morning. A drop hits Valera's nose: «Капает! С потолка! Зина опять топит!» — up the stairs, fist on Zina's padded door: «Зина!
Открывай! У меня потоп!» — the door opens on a hall of 3-litre jars: «Валерочка, с первого января вода дорожает! Запасаюсь!» — «Это не
вода, Валерочка. Это вклад.» — the cat among the basins: «Бабка с водохранилищем.» — TWIST: in the brimming bath Nina Petrovna rises
out of the water, dressed, with the УК folder: «Протечку зафиксировали. Нижняя квартира — штраф пятьсот.» — «Меня топят — и я же
плачу?!» — «Вода-то у вас. Значит, ваша.» — Zina hands him a jar: «Возьми, Валерочка. Сто рублей. По старой цене.» CUT."""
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
from w3kit import KV
import set as S
import timeline as TL

V.MID = 0.85
V.comic()
R.SPRITE_Z = True

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ДАЛЬШЕ: КТО ПОЁТ В 3 НОЧИ?!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'panic'), ('ceiling', 0, 'shout'), ('stairs', 0, 'angry'), ('knock', 0, 'shout'),
                                         ('opens', 0, 'shock'), ('valera', 0, 'stunned'), ('twist', 0, 'stunned'), ('valera2', 0, 'shout'),
                                         ('button', 0, 'defeated')]})
ROOM = S.build()
POST = W.Post(KIT)
cine = POST.cine


def folder2d(L_, h):
    hx, hy = h
    F.cap(L_, (hx - 1.1, hy - 0.4), (hx + 1.1, hy - 0.4), 0.9, 0.9, (190, 40, 40))
    F.cap(L_, (hx - 0.9, hy - 0.5), (hx + 0.9, hy - 0.5), 0.6, 0.6, (250, 246, 236))


def jar_hand(L_, h): W.jar2d(L_, h)


def valera(t, pos, pose='stand', **kw):
    sp = KIT.valera(t, pos, pose, base=(0.6, 0.0), outfit='home', wet=kw.pop('wet', 0.6), **kw)
    sp['tint'] = (0.95, 0.94, 0.94); sp['side'] = None
    return sp


def zina(t, pos, expr='smug', jar=False, flip=False, **kw):
    if jar: kw.update(hand_n=F.H(3.2, 14.0), prop_n=jar_hand)
    sp = KIT.zina(t, pos, expr=expr, pose='stand', flip=flip, **kw)
    sp['tint'] = (1.0, 0.96, 0.9); sp['side'] = None
    return sp


def nina(t, c2, pos, expr='smug', paper=None, **kw):
    if paper is not None:
        dx, dy = R.aim(c2, dict(pos=pos, ppm=V.PPM, mid=V.MID), paper)
        kw['hand_n'] = F.H(dx, dy)
    sp = KIT.nina(t, pos, expr=expr, **kw)
    sp['tint'] = (0.95, 0.97, 1.0); sp['side'] = None; sp['ppm'] = sp['ppm'] * 1.22; sp['eps'] = 0.05
    return sp


def cat(t, pos=S.CATH, pose='sit', **kw):
    sp = KIT.cat(t, pos, pose=pose, **kw)
    sp['tint'] = (1.0, 0.96, 0.9); sp['side'] = None
    return sp


PAPER = (12.36, S.WATER_Y + 0.14, -6.78)       # the act Nina holds up (a 3D sheet: readable in the insert)


def shot(cam, t, spr, door=0.0, paper=False, **kw):
    dyn = list(S.drops(t)) + [S.door(door)] + ([S.act()] if paper else [])
    return POST.shot(ROOM, cam, t, spr, look=kw.pop('look', 'day'), dyn=dyn, **kw)


# ------------------------------------------------------------------ shots
VB = (S.BASIN[0] - 0.05, 0.0, S.BASIN[1] - 0.12)   # Valera standing IN the basin, the drops fall just in front of his nose


def r_hook(t, u):
    """«Капает!» — his face from below, a drop splashing on his nose, the leak above"""
    tg = (VB[0], 1.6, VB[2])
    cam = cine([KV(0.0, (0.95, 1.3, 0.35), tg, 1.35), KV(1.5, (0.85, 1.32, 0.0), tg, 1.05)], u, hand=0.012, seed=1)
    sp = valera(t, VB, 'shout', wet=1.0); sp['eps'] = 0.05
    return shot(cam, t, [sp], glow_k=0.4, focus=V.dist(cam, tg), dof=0.25, whip=V.whip_in(u, 0.1))


def r_ceiling(t, u):
    """«С потолка! Зина опять топит!» — crane up past him to the brown leak and «ЗИНА!!! ЭТО ТЫ?»; drops falling"""
    tg0, tg1 = (VB[0], 1.5, VB[2]), (0.1, 2.3, -0.75)
    cam = cine([KV(0.0, (1.5, 1.25, 1.2), tg0, 2.3), KV(2.0, (1.45, 1.4, 1.05), tg1, 2.6)], u, hand=0.008, seed=2)
    return shot(cam, t, [valera(t, VB, 'point', wet=1.0)], whip=V.whip_in(u, 0.12))


def _run_pos(u):
    """Valera off the top step and across the landing to Zina's door"""
    return (13.45 - 1.1 * u, 0.0, 0.05 - 1.95 * u)


def r_stairs(t, u):
    """«Зина! Открывай!» — the camera chases him up the stairs and across the landing; the water seeping from under the door «27»"""
    p = _run_pos(min(1.0, u * 1.05))
    cam = cine([KV(0.0, (13.5, 0.55, 2.4), (13.2, 0.9, -0.6), 2.8), KV(1.55, (13.4, 1.1, 1.3), (12.2, 0.95, -2.3), 2.7)], u,
               hand=0.012, seed=3)
    return shot(cam, t, [valera(t, p, 'fist', wet=0.8)], whip=V.whip_in(u, 0.12))


def r_knock(t, u):
    """«У меня потоп!» — his fist on the padded door, the puddle under it"""
    pos = (12.35, 0.0, -1.95)
    tg = (12.25, 1.15, -2.15)
    cam = cine([KV(0.0, (11.2, 1.45, -0.15), tg, 2.6), KV(1.76, (11.4, 1.42, -0.4), tg, 2.3)], u, hand=0.014, seed=4)
    bang = abs(math.sin(t * 11.0))
    hit = (12.05, 1.3, -2.36 + 0.1 * bang)
    return shot(cam, t, lambda c2: [valera(t, pos, V.hand_to(c2, pos, hit, 'fist'), wet=0.8)])


def r_opens(t, u):
    """«Валерочка, с первого января…» — the door swings in: Zina beaming, the hall of jars glowing behind her; Valera at the right edge"""
    tg = (11.95, 1.25, -3.0)
    cam = cine([KV(0.0, (11.0, 1.5, -0.35), tg, 2.2), KV(2.2, (11.25, 1.48, -0.7), tg, 1.9)], u, hand=0.008, seed=5)
    ang = -85 * min(1.0, u / 0.25)
    return shot(cam, t, [valera(t, (12.75, 0.0, -1.75), 'stand', flip=True, wet=0.8), zina(t, S.ZD, 'joy')], door=ang,
                whip=V.whip_in(u, 0.1))


def r_jars(t, u):
    """«…вода дорожает! Запасаюсь!» — a fly-through down her hall: jars to the ceiling, «ВОДА 2026 (ПО СТАРОЙ ЦЕНЕ)», the bath at the end"""
    cam = cine([KV(0.0, (12.45, 1.6, -3.0), (11.2, 1.35, -4.3), 2.0), KV(1.4, (11.75, 1.4, -3.95), (12.85, 1.1, -4.9), 1.9),
                KV(2.49, (12.0, 1.2, -4.7), (12.0, 0.65, -6.9), 1.8)], u, hand=0.006, seed=6)
    return shot(cam, t, [cat(t)], door=-85, whip=V.whip_in(u, 0.12))


def r_zina(t, u):
    """«Это не вода, Валерочка. Это вклад.» — Zina pats a jar like a bank book"""
    tg = (S.ZD[0], 1.45, S.ZD[2])
    cam = cine([KV(0.0, (11.95, 1.5, -1.65), tg, 1.35), KV(1.7, (11.9, 1.48, -1.85), tg, 1.15)], u, hand=0.006, seed=7)
    return shot(cam, t, [zina(t, S.ZD, 'smug', jar=True)], door=-85, focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


def r_valera(t, u):
    """(…вклад.) — his face: wet, speechless"""
    pos = (12.55, 0.0, -1.85)
    tg = (pos[0], 1.55, pos[2])
    cam = cine([KV(0.0, (11.75, 1.5, -1.0), tg, 1.1), KV(1.53, (11.85, 1.5, -1.15), tg, 0.95)], u, hand=0.006, seed=8)
    return shot(cam, t, [valera(t, pos, 'stand', wet=0.8)], door=-85, focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


def r_cat(t, u):
    """«Бабка с водохранилищем.» — the cat among her basins, deadpan"""
    tg = (S.CATH[0], 0.35, S.CATH[2])
    cam = cine([KV(0.0, (11.95, 0.6, -3.1), tg, 1.0), KV(2.03, (12.05, 0.55, -3.3), tg, 0.82)], u, hand=0.004, seed=9)
    return shot(cam, t, [cat(t)], door=-85, focus=V.dist(cam, tg), dof=0.45, whip=V.whip_in(u, 0.12))


NP = (S.NINA[0] - 0.05, S.WATER_Y - 0.12, S.NINA[1])


def nina_rise(u):
    return (NP[0], NP[1] - 1.05 * (1 - min(1.0, max(0.0, (u - 0.15) / 0.4))) ** 2, NP[2])


def r_twist(t, u):
    """TWIST: whip into the bathroom — out of the brimming bath rises Nina Petrovna, dressed, with the folder"""
    tg = (12.0, 0.95, -6.95)
    cam = cine([KV(0.0, (12.0, 1.55, -4.6), tg, 2.2), KV(0.9, (12.05, 1.3, -5.55), tg, 1.9)], u,
               hand=0.008 + (0.02 if 0.3 < u < 0.6 else 0.0), seed=10)
    fl = max(0.0, 1 - abs(u - 0.4) / 0.12) * 0.75
    return shot(cam, t, lambda c2: [nina(t, c2, nina_rise(u), 'stern', paper=PAPER if u > 0.5 else None)], door=-85,
                paper=u > 0.5, flash=fl, whip=V.whip_in(u, 0.14))


def r_nina(t, u):
    """«Протечку зафиксировали.» — Nina in the bath, slow orbit, water still running over the rim"""
    tg = (12.0, 1.05, -6.95)
    cam = cine([KV(0.0, (12.75, 1.3, -5.7), tg, 1.6), KV(1.9, (12.45, 1.25, -5.55), tg, 1.35)], u, hand=0.006, seed=11)
    return shot(cam, t, lambda c2: [nina(t, c2, NP, 'smug', paper=PAPER)], door=-85, paper=True, whip=V.whip_in(u, 0.12))


def r_act(t, u):
    """«Нижняя квартира — штраф пятьсот.» — insert on the act in her hand"""
    tg = PAPER
    cam = cine([KV(0.0, (12.25, PAPER[1] + 0.05, -6.2), tg, 0.62), KV(1.85, (12.18, PAPER[1] + 0.03, -6.32), tg, 0.55)], u, hand=0.004, seed=12)
    return shot(cam, t, lambda c2: [nina(t, c2, NP, 'smug', paper=PAPER)], door=-85, paper=True, focus=V.dist(cam, tg), dof=0.35,
                whip=V.whip_in(u, 0.12))


def r_valera2(t, u):
    """«Меня топят — и я же плачу?!» — Valera in the bathroom doorway, the jar hall behind him"""
    tg = (S.VBATH[0], 1.5, S.VBATH[2])
    cam = cine([KV(0.0, (11.25, 1.4, -7.25), tg, 2.2), KV(2.81, (11.35, 1.4, -7.1), tg, 1.9)], u, hand=0.01, seed=13)
    return shot(cam, t, [valera(t, S.VBATH, 'shrug', wet=0.8), zina(t, S.ZBATH, 'normal')], door=-85, whip=V.whip_in(u, 0.12))


def r_nina2(t, u):
    """«Вода-то у вас. Значит, ваша.» — Nina close, smug, the tap still pouring"""
    tg = (12.0, 1.0, -6.95)
    cam = cine([KV(0.0, (12.55, 1.1, -6.05), tg, 1.05), KV(2.6, (12.45, 1.08, -6.15), tg, 0.9)], u, hand=0.005, seed=14)
    return shot(cam, t, lambda c2: [nina(t, c2, NP, 'smug', paper=PAPER)], door=-85, paper=True, focus=V.dist(cam, tg), dof=0.3,
                whip=V.whip_in(u, 0.12))


def r_button(t, u):
    """«Возьми, Валерочка. Сто рублей. По старой цене.» — in the hall Zina hands him a jar; slow push in"""
    zp, vp = (11.6, 0.0, -4.35), (12.35, 0.0, -4.45)
    tg = (12.0, 1.3, -4.4)
    cam = cine([KV(0.0, (11.95, 1.45, -2.65), tg, 2.3), KV(3.65, (11.95, 1.42, -3.05), tg, 1.9)], u, hand=0.005, seed=15)
    return shot(cam, t, [zina(t, zp, 'joy', jar=True), valera(t, vp, 'stand', flip=True, expr=None, wet=0.7)], door=-85,
                whip=V.whip_in(u, 0.12))


SHOT = dict(hook=r_hook, ceiling=r_ceiling, stairs=r_stairs, knock=r_knock, opens=r_opens, jars=r_jars, zina=r_zina, valera=r_valera,
            cat=r_cat, twist=r_twist, nina=r_nina, act=r_act, valera2=r_valera2, nina2=r_nina2, button=r_button)


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 1, ['КАПАЕТ!'], hook_t=(0.06, 2.0), hook_y=150,
              stickers=[(O.sticker('ВКЛАД «ВОДЯНОЙ»', fg=(140, 210, 255), size=58), T0['jars'] + 0.5, T0['zina'] + 1.2, 540, 380),
                        (O.sticker('ПРОВЕРКА УК!', fg=(255, 120, 100), size=66), TL.TWIST + 0.35, T0['act'], 540, 380),
                        (O.sticker('ШТРАФ 500 РУБ.', fg=(255, 220, 90), size=62), T0['act'] + 0.6, T0['valera2'] + 0.8, 540, 380)],
              flashes=[TL.TWIST + 0.35], mosaics=[T0['stairs'], T0['nina']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
