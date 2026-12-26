"""3D-скетч 9 «ПОСЛЕДНИЙ МАЙОНЕЗ!» (Валера и кот 3D, неделя 2, серия 4, 12.12.2026). Universam «КОПЕЕЧКА», two days to New Year.
Valera and Zina grab the last jar of «ПРОВАНСАЛЬ» at once: «Отпусти! Это последний!» — «Я тут с восьми утра!» — «А я — двадцать лет в
армии!» — «Вот и ешь кашу!» — the tug knocks over the mandarin pyramid — «Зина! Горошек по акции!» — she turns, he snatches the jar —
the cat on the mandarin crate: «Горошек. Святое.» — at the till: «Пробивайте! Трофей!» TWIST: Tamara the cashier leans over and
whispers: «Мужчина… продайте мне. У меня оливье стоит.» — «Тамара! У вас — целый магазин!» — «Магазин — мой. Майонез — ваш.» —
Zina rolls up a cart heaped with mayonnaise, the cat on top: «Валера. Я с восьми утра.» CUT."""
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
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: ДЕД МОРОЗ ПРИШЁЛ!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'shout'), ('valera', 0, 'proud'), ('tug', 0, 'angry'),
                                         ('trick', 0, 'smug'), ('snatch', 0, 'joy'), ('till', 0, 'proud'), ('twist', 0, 'stunned'),
                                         ('outrage', 0, 'shout'), ('tamara', 0, 'shock'), ('button', 0, 'defeated')]})
SHOP = S.build()
MZ = S.MAYO_Z
VP = (-0.1, 0.0, MZ)                     # Valera in the aisle, facing the shelf (+x)
ZP = (0.82, 0.0, MZ)                     # Zina at the shelf, facing him (−x)
JAR = (0.36, 1.08, MZ + 0.05)            # the jar held between them
TILLV = (0.78, 0.0, 1.3)                 # Valera at the till
BELT = (0.12, 0.875, 1.15)               # the jar on the belt
TP = S.TAMARA
CRATE_CAT = (S.PYR[0] - 0.2, 0.35, S.PYR[1] + 0.05)


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


def jar2d(L_, h):
    """the «ПРОВАНСАЛЬ» jar in a hand (unit coords, +y down)"""
    hx, hy = h
    F.poly(L_, [(hx - 1.1, hy - 2.9), (hx + 1.1, hy - 2.9), (hx + 1.15, hy + 0.3), (hx - 1.15, hy + 0.3)], (246, 244, 236))
    F.poly(L_, [(hx - 1.2, hy - 3.5), (hx + 1.2, hy - 3.5), (hx + 1.2, hy - 2.8), (hx - 1.2, hy - 2.8)], (40, 90, 200))
    F.poly(L_, [(hx - 1.15, hy - 2.1), (hx + 1.15, hy - 2.1), (hx + 1.15, hy - 0.6), (hx - 1.15, hy - 0.6)], (250, 214, 60))
    F.cap(L_, (hx - 0.6, hy - 1.35), (hx + 0.6, hy - 1.35), 0.12, 0.12, (214, 44, 50))


# ------------------------------------------------------------------ heroes
def valera(t, pos, pose='stand', flip=False, **kw):
    return KIT.valera(t, pos, pose, flip=flip, base=(0.6, 0.0), outfit='street', **kw)


def zina(t, pos=ZP, expr='angry', look=-0.6, flip=True, **kw):
    return KIT.zina(t, pos, expr, look=look, flip=flip, pose='stand', **kw)


def tamara(t, expr='bored', **kw):
    return KIT.tamara(t, TP, expr, flip=False, **kw)


def cat(t, pos=CRATE_CAT):
    return KIT.cat(t, pos, pose='sit')


def tug(t, amp=0.06):
    """the tug-of-war sway: + = towards Zina"""
    return amp * math.sin(t * 7.5) + 0.4 * amp * math.sin(t * 13.1)


def tug_pair(t, c2, jar_pt, v_expr=None, z_expr='angry'):
    """Valera and Zina both pulling the jar at jar_pt (their hands IK'd onto it through c2)"""
    s = tug(t)
    vp = (VP[0] + s * 0.6, 0, VP[2]); zp = (ZP[0] + s * 0.6, 0, ZP[2])
    P = V.hand_to(c2, vp, jar_pt, 'strain', 'n'); P = V.hand_to(c2, vp, (jar_pt[0] - 0.02, jar_pt[1] - 0.04, jar_pt[2]), P, 'f')
    v = valera(t, vp, P, expr=v_expr)
    dx, dy = R.aim(c2, dict(pos=zp, ppm=V.PPM, mid=V.MID), (jar_pt[0] + 0.05, jar_pt[1] - 0.02, jar_pt[2]))
    z = zina(t, zp, z_expr, hand_n=F.H(-dx, dy))
    return [v, z]


# ------------------------------------------------------------------ frame
def shot(cam, t, spr, dyn=(), **kw):
    return KIT.shot(SHOP, cam, t, spr, dyn=[S.pyramid(pyr_k(t))] + list(dyn), warm=0.05, sat=1.3, dust=False, **kw)


def pyr_k(t):
    return min(1.0, max(0.0, (t - T0['tug'] - 0.25) / 0.6))




# ------------------------------------------------------------------ shots
def r_hook(t, u):
    """«Отпусти! Это последний!» — two hands on one jar, the empty shelf, both faces"""
    tg = (0.36, 1.3, MZ)
    keys = [KV(0.0, (0.3, 1.4, MZ + 1.6), tg, 2.9), KV(2.4, (0.32, 1.38, MZ + 1.35), tg, 2.5)]
    cam = R.cine(keys, u, hand=0.01, seed=1)
    jp = (JAR[0] + tug(t) * 0.6, JAR[1], JAR[2])
    return shot(cam, t, lambda c2: tug_pair(t, c2, jp), dyn=[S.dyn_jar((jp[0], jp[1] - 0.06, jp[2]))], focus=V.dist(cam, tg), dof=0.3)


def r_zina(t, u):
    """«Я тут с восьми утра!» — Zina close, yanking"""
    tg = (ZP[0], 1.42, ZP[2])
    keys = [KV(0.0, (0.25, 1.45, MZ + 1.0), tg, 1.9), KV(2.2, (0.28, 1.45, MZ + 0.9), tg, 1.7)]
    cam = R.cine(keys, u, hand=0.008, seed=2)
    jp = (JAR[0] + tug(t) * 0.6, JAR[1], JAR[2])
    return shot(cam, t, lambda c2: tug_pair(t, c2, jp), dyn=[S.dyn_jar((jp[0], jp[1] - 0.06, jp[2]))], focus=V.dist(cam, tg), dof=0.35)


def r_valera(t, u):
    """«А я — двадцать лет в армии!» — Valera close, chest out, pulling"""
    tg = (VP[0], 1.5, VP[2])
    keys = [KV(0.0, (0.45, 1.5, MZ + 1.0), tg, 1.9), KV(2.6, (0.42, 1.5, MZ + 0.9), tg, 1.7)]
    cam = R.cine(keys, u, hand=0.008, seed=3)
    jp = (JAR[0] + tug(t) * 0.6, JAR[1], JAR[2])
    return shot(cam, t, lambda c2: tug_pair(t, c2, jp), dyn=[S.dyn_jar((jp[0], jp[1] - 0.06, jp[2]))], focus=V.dist(cam, tg), dof=0.35)


def r_zina2(t, u):
    """«Вот и ешь кашу!» — punch-in on Zina"""
    tg = (ZP[0], 1.42, ZP[2])
    keys = [KV(0.0, (0.3, 1.45, MZ + 0.95), tg, 1.6), KV(1.7, (0.32, 1.45, MZ + 0.85), tg, 1.35)]
    cam = R.cine(keys, u, hand=0.008, seed=4)
    jp = (JAR[0] + tug(t, 0.09) * 0.6, JAR[1], JAR[2])
    return shot(cam, t, lambda c2: tug_pair(t, c2, jp), dyn=[S.dyn_jar((jp[0], jp[1] - 0.06, jp[2]))], focus=V.dist(cam, tg), dof=0.35)


def r_tug(t, u):
    """the big yank — both stagger, the mandarin pyramid at the aisle mouth collapses"""
    tg = (0.5, 0.9, -1.4)
    keys = [KV(0.0, (-0.7, 1.5, 0.9), tg, 4.4), KV(0.8, (-0.75, 1.45, 1.0), tg, 4.6)]
    cam = R.cine(keys, u, hand=0.03, seed=5)
    jp = (JAR[0] + tug(t, 0.12) * 0.6, JAR[1], JAR[2])
    return shot(cam, t, lambda c2: tug_pair(t, c2, jp, z_expr='shock'), dyn=[S.dyn_jar((jp[0], jp[1] - 0.06, jp[2]))])


def r_trick(t, u):
    """«Зина! Горошек по акции!» — Valera points across the aisle at the peas"""
    tg = (VP[0] - 0.1, 1.45, VP[2])
    keys = [KV(0.0, (0.55, 1.45, MZ + 1.1), tg, 2.0), KV(2.3, (0.5, 1.45, MZ + 1.0), tg, 1.8)]
    cam = R.cine(keys, u, hand=0.008, seed=6)

    def spr(c2):
        P = V.hand_to(c2, VP, (JAR[0] - 0.02, JAR[1] - 0.04, JAR[2]), 'point', 'f')
        P['f'] = (-2.5, 28.5); P['n'] = V.hand_to(c2, VP, (JAR[0] - 0.02, JAR[1] - 0.04, JAR[2]), 'point', 'n')['n']   # finger up, other hand on the jar
        dx, dy = R.aim(c2, dict(pos=ZP, ppm=V.PPM, mid=V.MID), (JAR[0] + 0.05, JAR[1] - 0.02, JAR[2]))
        return [valera(t, VP, P), zina(t, ZP, 'normal', look=-1.0 if u < 1.2 else 1.0, hand_n=F.H(-dx, dy))]
    return shot(cam, t, spr, dyn=[S.dyn_jar((JAR[0], JAR[1] - 0.06, JAR[2]))], focus=V.dist(cam, tg), dof=0.3)


def r_snatch(t, u):
    """Zina turns to the peas — Valera yanks the jar to his chest"""
    tg = (0.3, 1.2, MZ)
    cam = R.cine([KV(0.0, (0.3, 1.4, MZ + 1.7), tg, 3.0)], 0.0, hand=0.02, seed=7)
    k = sm(u / 0.3)
    jp = (lerp(JAR[0], VP[0] + 0.5, k), lerp(JAR[1], 1.8, k), JAR[2] + 0.05)

    def spr(c2):
        P = V.hand_to(c2, VP, (jp[0], jp[1] - 0.03, jp[2]), 'overhead', 'n')
        return [valera(t, VP, P), zina(t, (ZP[0] + 0.1, 0, ZP[2] - 0.1), 'joy', look=1.0, flip=False)]
    return shot(cam, t, spr, dyn=[S.dyn_jar((jp[0], jp[1] - 0.06, jp[2]))], whip=0.3 * (1 - u / 0.5))


def r_cat(t, u):
    """«Горошек. Святое.» — the cat on the mandarin crate among the rolled mandarins"""
    tg = (CRATE_CAT[0], 0.75, CRATE_CAT[2])
    keys = [KV(0.0, (CRATE_CAT[0] - 0.35, 0.95, CRATE_CAT[2] + 1.0), tg, 1.5), KV(2.2, (CRATE_CAT[0] - 0.32, 0.92, CRATE_CAT[2] + 0.9), tg, 1.35)]
    cam = R.cine(keys, u, hand=0.004, seed=8)
    return shot(cam, t, [cat(t)], focus=V.dist(cam, tg), dof=0.5)


def r_till(t, u):
    """«Пробивайте! Трофей!» — Valera slams the jar on the belt; Tamara at the register, chewing"""
    tg = (0.0, 1.2, 1.5)
    keys = [KV(0.0, (0.25, 1.55, 3.9), tg, 3.9), KV(2.2, (0.25, 1.5, 3.6), tg, 3.5)]
    cam = R.cine(keys, u, hand=0.008, seed=9)
    k = sm(u / 0.25)
    jp = (lerp(TILLV[0] - 0.2, BELT[0], k), lerp(1.3, BELT[1], k), lerp(TILLV[2], BELT[2], k))

    def spr(c2):
        P = V.hand_to(c2, TILLV, (jp[0], jp[1] + 0.1, jp[2]), 'proud', 'n')
        return [valera(t, TILLV, P, flip=True), tamara(t, 'bored', gum=0.3 + 0.3 * math.sin(t * 2))]
    return shot(cam, t, spr, dyn=[S.dyn_jar(jp)], focus=V.dist(cam, tg), dof=0.25)


def r_twist(t, u):
    """TWIST: Tamara leans over the till and whispers: «Мужчина… продайте мне. У меня оливье стоит.»"""
    tg = (TP[0] + 0.1, 1.5, TP[2])
    keys = [KV(0.0, (0.35, 1.5, 2.75), tg, 2.2), KV(3.7, (0.28, 1.5, 2.55), tg, 1.6)]
    cam = R.cine(keys, u, hand=0.006, seed=10)
    return shot(cam, t, [tamara(t, 'smug', chew=False)], dyn=[S.dyn_jar(BELT)], focus=V.dist(cam, tg), dof=0.4)


def r_outrage(t, u):
    """«Тамара! У вас — целый магазин!» — Valera, arms wide"""
    tg = (TILLV[0], 1.5, TILLV[2])
    keys = [KV(0.0, (0.05, 1.5, 2.6), tg, 2.2), KV(2.4, (0.1, 1.5, 2.45), tg, 1.9)]
    cam = R.cine(keys, u, hand=0.01, seed=11)
    return shot(cam, t, [valera(t, TILLV, 'shrug', flip=True)], dyn=[S.dyn_jar(BELT)], focus=V.dist(cam, tg), dof=0.35)


def r_tamara(t, u):
    """«Магазин — мой. Майонез — ваш.» — Tamara takes the jar, bored; the gum bubble grows and pops"""
    tg = (TP[0] + 0.15, 1.4, TP[2])
    keys = [KV(0.0, (0.55, 1.5, 3.0), tg, 2.4), KV(3.2, (0.5, 1.48, 2.8), tg, 2.0)]
    cam = R.cine(keys, u, hand=0.006, seed=12)
    gum = min(1.0, max(0.0, (u - 1.6) / 1.4))
    return shot(cam, t, [tamara(t, 'bored', gum=gum, prop_n=jar2d, hand_n=F.H(4.2, 13.5)), valera(t, TILLV, 'stand', flip=True)],
                focus=V.dist(cam, tg), dof=0.3)


def r_button(t, u):
    """«Валера. Я с восьми утра.» — Zina rolls up a cart heaped with mayonnaise, the cat enthroned on top"""
    cz = lerp(-1.0, 0.35, sm(u / 1.3))
    cx = 1.65
    tg = (1.65, 1.0, -0.05)
    keys = [KV(0.0, (1.1, 1.75, 2.5), tg, 3.3), KV(3.3, (1.15, 1.7, 2.2), tg, 2.8)]
    cam = R.cine(keys, u, hand=0.006, seed=13)
    zp = (cx - 0.22, 0, cz - 0.8)
    spr = [zina(t, zp, 'smug', look=0.6, flip=True, hand_n=F.H(6.0, 11.0)), cat(t, (cx + 0.14, 1.08, cz + 0.22))]
    return shot(cam, t, spr, dyn=[S.cart(cx, cz)], focus=V.dist(cam, tg), dof=0.2)


SHOT = dict(hook=r_hook, zina=r_zina, valera=r_valera, zina2=r_zina2, tug=r_tug, trick=r_trick, snatch=r_snatch, cat=r_cat,
            till=r_till, twist=r_twist, outrage=r_outrage, tamara=r_tamara, button=r_button)


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 4, ['ПОСЛЕДНИЙ', 'МАЙОНЕЗ!'], hook_t=(0.06, 2.0), hook_y=150,
              stickers=[(O.sticker('С 8 УТРА', fg=(255, 236, 120), size=80), T0['zina'] + 0.5, T0['valera'], 540, 380),
                        (O.sticker('ГОРОШЕК?!', fg=(140, 230, 140), size=84), T0['snatch'], T0['cat'], 540, 380),
                        (O.sticker('ПРОДАЙТЕ МНЕ', fg=(255, 120, 120), size=80), T0['twist'] + 1.2, T0['outrage'], 540, 380)],
              flashes=[TL.TWIST + 0.4], mosaics=[T0['tug'], T0['till']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
