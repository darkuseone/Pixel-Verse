"""3D-скетч 10 «ДЕД МОРОЗ ПРИШЁЛ!» (Валера и кот 3D, неделя 2, серия 5, 12.12.2026). ДК «ОКТЯБРЬ», утренник «Кому за 70».
Valera in a Ded Moroz suit (beard on an elastic) on the stage: «Здравствуйте, детишки! Кто расскажет стишок?» — pull back: the
«детишки» are Zina (snowflake), Lyuba (bunny), Raisa (paper crown) in the front row. «Дедушка, а подарки?» — «Сначала — стишок! По
уставу!» — «Мы стишки в сорок девятом рассказывали.» — «Тогда — конкурс!» TWIST: Raisa puts a stool in front of the stage:
«Дедушка, теперь ты — стишок. А мы оценим.» — Valera on the stool: «Ёлочка… зелёная… колется…» — Zina raises a card «2» — Raisa:
«Двойка. Подарков не будет.» — the cat in Snegurochka's kokoshnik drags the sack off: «Снегурочка. По совместительству.» CUT."""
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
from props import set3d_lib as L
import set as S
import timeline as TL

V.MID = 0.85
V.comic()

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: ГИРЛЯНДА НЕ ГОРИТ!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'joy'), ('kids', 0, 'proud'), ('valera', 0, 'command'), ('lyuba', 0, 'stunned'),
                                         ('stare', 0, 'stunned'), ('contest', 0, 'shout'), ('twist', 0, 'shock'), ('stool', 0, 'defeated'),
                                         ('card', 0, 'sad'), ('verdict', 0, 'defeated')]})
HALL = S.build()
VP = (0.0, S.ST_Y, -2.9)                 # Valera on the stage
SACK = (0.55, S.ST_Y, -3.0)
KX = {k: v[0] for k, v in S.KIDS.items()}
SEAT = lambda who: (KX[who], S.SEAT_Y, S.ROW_Z)
RAISA_UP = (0.78, 0.0, -1.15)              # Raisa standing by the stool
STOOLV = (S.STOOL[0], 0.45, S.STOOL[1])  # Valera standing on the stool


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


def hold_sign(big, c2, p, img, w_px, tilt=0.0):
    """a hand-held card drawn over the frame at the projection of world point p"""
    from PIL import Image
    x, y = V.project(c2, p)
    im = Image.fromarray(np.asarray(img)[..., :3])
    h_px = int(w_px * im.height / im.width)
    a = np.asarray(im.resize((w_px, h_px), Image.NEAREST).convert('RGBA').rotate(tilt, expand=True, resample=Image.NEAREST))
    H_, W_ = big.shape[:2]
    x0, y0 = int(x - a.shape[1] / 2), int(y - a.shape[0] / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W_, x0 + a.shape[1]), min(H_, y0 + a.shape[0])
    if xb <= xa or yb <= ya: return
    sub = a[ya - y0:yb - y0, xa - x0:xb - x0]
    m = sub[..., 3:4] / 255.0
    big[ya:yb, xa:xb] = (big[ya:yb, xa:xb] * (1 - m) + sub[..., :3] * m).astype(np.uint8)


CARD2 = L.plate(40, 46, ['ОЦЕНКА', '2'], bg=(250, 248, 240), colors=[(30, 24, 28), (214, 30, 40)], border=(30, 24, 28), pad=1)


# ------------------------------------------------------------------ heroes
def valera(t, pos=VP, pose='stand', flip=False, **kw):
    return KIT.valera(t, pos, pose, flip=flip, base=(0.6, 0.0), outfit='dm', hat='dm', **kw)


def wave(t, amp=1.0):
    P = dict(F.VPOSE['proud'])
    P['f'] = (-6.5 + 1.2 * amp * math.sin(t * 9), 27.5)
    P['n'] = (5.2, 9.5)
    return P


LAP = F.H(4.6, 2.6)


def zina(t, expr='smug', look=0.3, **kw):
    kw.setdefault('hand_n', LAP)
    return KIT.zina(t, SEAT('zina'), expr, look=look, flip=False, pose='sit', costume='snowflake', **kw)


def lyuba(t, expr='normal', look=0.0, **kw):
    kw.setdefault('hand_n', LAP)
    return KIT.lyuba(t, SEAT('lyuba'), expr, look=look, flip=False, pose='sit', costume='bunny', **kw)


def raisa(t, expr='smug', look=-0.3, pos=None, pose='sit', flip=True, **kw):
    if pose == 'sit': kw.setdefault('hand_n', LAP)
    return KIT.raisa(t, pos or SEAT('raisa'), expr, look=look, flip=flip, pose=pose, costume='crown', **kw)


def kids(t, ze='smug', le='normal', re='smug', **kw):
    return [zina(t, ze), lyuba(t, le), raisa(t, re)]


def cat(t, pos, pose='sit', **kw):
    return KIT.cat(t, pos, pose=pose, kokoshnik=True, **kw)


# ------------------------------------------------------------------ frame
def shot(cam, t, spr, dyn=(), **kw):
    return KIT.shot(HALL, cam, t, spr, dyn=list(dyn), warm=0.1, sat=1.3, dust=False, **kw)


def sack_on_stage():
    return S.sack(*SACK)


# ------------------------------------------------------------------ shots
def r_hook(t, u):
    """«Здравствуйте, детишки! Кто расскажет стишок?» — Ded Moroz on the stage, waving, the sack at his feet"""
    tg = (0.15, 1.8, VP[2])
    keys = [KV(0.0, (0.35, 1.6, -0.75), tg, 3.7), KV(3.4, (0.3, 1.65, -0.95), tg, 3.1)]
    cam = R.cine(keys, u, hand=0.008, seed=1)
    return shot(cam, t, [valera(t, VP, wave(t))], dyn=[sack_on_stage()], focus=V.dist(cam, tg), dof=0.3)


def r_kids(t, u):
    """«Дедушка, а подарки?» — pull back from the stage: the «детишки» are three pensioners in matinee costumes"""
    tg = (0.0, 0.95, S.ROW_Z)
    keys = [KV(0.0, (0.0, 1.4, -1.75), tg, 2.6), KV(2.1, (0.0, 1.55, -2.1), tg, 3.6)]
    cam = R.cine(keys, u, hand=0.006, seed=2)
    return shot(cam, t, kids(t, 'joy'), focus=V.dist(cam, tg), dof=0.25)


def r_valera(t, u):
    """«Сначала — стишок! По уставу!» — finger up"""
    tg = (0.0, 1.8, VP[2])
    keys = [KV(0.0, (-0.5, 1.65, -1.0), tg, 3.3), KV(2.4, (-0.45, 1.65, -1.15), tg, 2.9)]
    cam = R.cine(keys, u, hand=0.008, seed=3)
    P = dict(F.VPOSE['point']); P['f'] = (-2.5, 28.5)
    return shot(cam, t, [valera(t, VP, P)], dyn=[sack_on_stage()], focus=V.dist(cam, tg), dof=0.3)


def r_lyuba(t, u):
    """«Мы стишки в сорок девятом рассказывали.» — Lyuba the bunny, unimpressed"""
    tg = (KX['lyuba'], 1.0, S.ROW_Z)
    keys = [KV(0.0, (0.2, 1.3, -1.75), tg, 2.5), KV(3.5, (0.18, 1.28, -1.6), tg, 2.1)]
    cam = R.cine(keys, u, hand=0.006, seed=4)
    return shot(cam, t, kids(t, 'smug', 'normal', 'smug'), focus=V.dist(cam, tg), dof=0.4)


def r_stare(t, u):
    """beat: Ded Moroz stunned — quick push-in, the beard slides on its elastic"""
    tg = (0.0, 2.05, VP[2])
    keys = [KV(0.0, (0.1, 1.95, -1.4), tg, 2.3), KV(0.6, (0.08, 2.0, -1.6), tg, 1.7)]
    cam = R.cine(keys, u, hand=0.004, seed=5)
    return shot(cam, t, [valera(t, VP, 'stand')], dyn=[sack_on_stage()], focus=V.dist(cam, tg), dof=0.35)


def r_contest(t, u):
    """«Тогда — конкурс!» — wide from the hall: arms up, the tree, the piano, the three heads in the front row"""
    tg = (0.0, 1.35, -2.3)
    keys = [KV(0.0, (1.55, 1.7, 1.0), tg, 4.4), KV(2.6, (1.4, 1.65, 0.75), tg, 4.0)]
    cam = R.cine(keys, u, hand=0.008, seed=6)
    return shot(cam, t, [valera(t, VP, 'shout')] + kids(t, 'normal', 'normal', 'smug'), dyn=[sack_on_stage()])


def r_twist(t, u):
    """TWIST: Raisa gets up and plants a stool in front of the stage: «Дедушка, теперь ты — стишок. А мы оценим.»"""
    tg = (0.45, 1.0, -1.3)
    keys = [KV(0.0, (-0.9, 1.45, -0.6), tg, 3.2), KV(3.8, (-0.8, 1.42, -0.7), tg, 2.7)]
    cam = R.cine(keys, u, hand=0.006, seed=7)
    k = sm(u / 0.5)
    sx = lerp(RAISA_UP[0] - 0.25, S.STOOL[0], k)
    spr = [raisa(t, 'smug', look=-0.6, pos=RAISA_UP, pose='stand', flip=True)]
    return shot(cam, t, spr, dyn=[S.stool(sx, S.STOOL[1], 0.25 * (1 - k))], focus=V.dist(cam, tg), dof=0.3)


def r_stool(t, u):
    """«Ёлочка… зелёная… колется…» — Ded Moroz on the stool like a first-grader, the jury in the front row"""
    tg = (0.4, 1.45, -1.35)
    keys = [KV(0.0, (-0.95, 1.55, -0.5), tg, 3.4), KV(3.3, (-0.85, 1.55, -0.6), tg, 3.0)]
    cam = R.cine(keys, u, hand=0.006, seed=8)
    P = dict(F.VPOSE['stand'])
    spr = [valera(t, STOOLV, P), raisa(t, 'smug', look=-0.8, pos=RAISA_UP, pose='stand', flip=True)]
    return shot(cam, t, spr, dyn=[S.stool(S.STOOL[0], S.STOOL[1]), sack_on_stage()], focus=V.dist(cam, tg), dof=0.25)


def r_card(t, u):
    """insert: Zina raises the card «2»"""
    tg = (KX['zina'], 1.15, S.ROW_Z)
    keys = [KV(0.0, (-0.3, 1.4, -1.75), tg, 2.5), KV(0.55, (-0.32, 1.38, -1.65), tg, 2.3)]
    cam = R.cine(keys, u, hand=0.004, seed=9)
    up = sm(u / 0.2)
    P = (KX['zina'] + 0.12, 1.15 + 0.42 * up, S.ROW_Z - 0.2)
    return shot(cam, t, [zina(t, 'smug', look=-0.2, hand_n=F.H(6.5, 18.0)), lyuba(t, 'normal')], focus=V.dist(cam, tg), dof=0.35,
                extra=lambda big, zb, c2: hold_sign(big, c2, P, CARD2, 320, -6))


def r_verdict(t, u):
    """«Двойка. Подарков не будет.» — Raisa the queen pronounces sentence"""
    tg = (RAISA_UP[0], 1.5, RAISA_UP[2])
    keys = [KV(0.0, (1.3, 1.55, -2.1), tg, 2.2), KV(2.1, (1.25, 1.55, -2.0), tg, 1.9)]
    cam = R.cine(keys, u, hand=0.004, seed=10)
    return shot(cam, t, [raisa(t, 'smug', look=-0.4, pos=RAISA_UP, pose='stand', flip=False)], focus=V.dist(cam, tg), dof=0.35)


def r_button(t, u):
    """«Снегурочка. По совместительству.» — the cat in a kokoshnik drags the sack across the stage, stops, to camera"""
    k = sm(min(1.0, u / 1.6))
    cx = lerp(-0.75, 0.05, k)
    cp = (cx, S.ST_Y, -2.85)
    tg = (0.0, 0.95, -2.85)
    keys = [KV(0.0, (0.15, 1.15, -1.3), tg, 1.5), KV(3.7, (0.12, 1.12, -1.45), tg, 1.25)]
    cam = R.cine(keys, u, hand=0.004, seed=11)
    pose = 'walk' if u < 1.6 else 'sit'
    return shot(cam, t, [cat(t, cp, pose)], dyn=[S.sack(cx - 0.42, S.ST_Y, -2.95, 0.8)], focus=V.dist(cam, tg), dof=0.35)


SHOT = dict(hook=r_hook, kids=r_kids, valera=r_valera, lyuba=r_lyuba, stare=r_stare, contest=r_contest, twist=r_twist, stool=r_stool,
            card=r_card, verdict=r_verdict, button=r_button)


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 5, ['ДЕД МОРОЗ', 'ПРИШЁЛ!'], hook_t=(0.06, 2.0), hook_y=150,
              stickers=[(O.sticker('ПО УСТАВУ', fg=(255, 236, 120), size=80), T0['valera'] + 0.6, T0['lyuba'], 540, 380),
                        (O.sticker('ТЫ — СТИШОК!', fg=(255, 120, 120), size=80), T0['twist'] + 1.0, T0['stool'], 540, 380),
                        (O.sticker('ДВОЙКА', fg=(255, 120, 120), size=84), T0['verdict'], T0['button'], 540, 380)],
              flashes=[TL.TWIST + 0.4], mosaics=[T0['kids'], T0['stool']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
