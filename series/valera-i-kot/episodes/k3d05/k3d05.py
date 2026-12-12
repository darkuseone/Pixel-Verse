"""3D-скетч 5 «Гаражный консилиум» (Валера и кот 3D, 11.12.2026). Valera at the open hood of his red «копейка»: «Не заводится!
Двадцать лет в армии — сам починю!» — Gena: «Николаич, а карбюратор продувал?» — Semenych: «Валерий, позвольте: это свечи.
Классика.» — Zina: «Валера, а ключ-то повернул?» — «3 ЧАСА СПУСТЯ», evening, the whole co-op around the car: «Три часа консилиум!
Что делать-то?!» TWIST: the cat on the roof: «Бензин залить.» — the gauge at zero. Gena: «Николаич… а бензин есть?» — «Так точно…
был. В прошлом году.» — «Отставить! Дотолкаем!» — the car rolls out and down the driveway by itself, the engine catches; at the
wheel — the cat: «Поехали.» CUT."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import math
import numpy as np
from PIL import Image, ImageDraw
import stage as ST
import r3d as R
import overlays as O
import atmos as A
from scene import sm, lerp
from episode import Episode
from props import folk as F
from props import vikit as K
from props import vik3d as V
import set as S
import timeline as TL

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='СКОРО: НОВЫЕ СКЕТЧИ'))
T0 = TL.T0
CUTS, NAMES = TL.CUTS + [TL.DUR], TL.NAMES
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'proud'), ('gena', 0, 'annoyed'), ('semenych', 0, 'annoyed'), ('zina', 0, 'angry'),
                                         ('crowd', 0, 'panic'), ('twist', 0, 'stunned'), ('was', 0, 'defeated'), ('push', 0, 'command'),
                                         ('roll', 0, 'shock')]})
DAY, EVE = S.build(False), S.build(True)
VP = (1.2, 0, -1.25)                                # Valera at the right fender
GP = (-1.2, 0, -1.1)                                # Gena at the left fender
SP = (0.95, 0, 0.55)                                # Semenych in the gate
ZP = (-0.7, 0, 1.0)                                 # Zina just outside
CP = (0.0, 1.42, -2.85)                             # the cat on the roof
ENG = (0.35, 0.98, -1.35)                           # where Valera's hands are, in the engine


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


def head(p, h=1.5):
    return (p[0], h, p[2])


def valera_hood(t, c2, pos=VP, expr=None):
    P = V.hand_to(c2, pos, ENG, 'hold', 'n')
    P = V.hand_to(c2, pos, (ENG[0] + 0.15, ENG[1], ENG[2] - 0.25), P, 'f')
    return KIT.valera(t, pos, P, base=(-0.8, 0.0), expr=expr)


def crowd(t, look=0.0):
    return [KIT.semenych(t, SP, F.VPOSE['hips'], expr='smug'), KIT.zina(t, ZP, 'smug', look=0.5, pose='stand'),
            KIT.kolyan(t, (1.7, 0, 1.35), F.VPOSE['hips'], expr='squint'), KIT.lyuba(t, (-1.6, 0, 1.5), 'normal', look=0.6, pose='stand')]


def shot(scene, cam, t, spr, **kw):
    return KIT.shot(scene, cam, t, spr, **kw)


def r_hook(t, u):
    """«Не заводится! Двадцать лет в армии — сам починю!» — push in from the driveway to Valera bent over the engine"""
    keys = [KV(0.0, (0.2, 1.55, 3.8), head(VP, 1.3), 3.0), KV(4.7, (0.75, 1.55, 2.2), head(VP, 1.4), 1.9)]
    cam = R.cine(keys, u, hand=0.012, seed=1)
    spr = lambda c2: [valera_hood(t, c2), KIT.cat(t, CP)]
    return shot(DAY, cam, t, spr, dyn=S.car(0, 60), focus=V.dist(cam, head(VP)), dof=0.25)


def r_gena(t, u):
    """«Николаич, а карбюратор продувал?» — Gena appears at the other fender; two-shot over the open hood"""
    keys = [KV(0.0, (-0.5, 1.8, 3.6), (0.0, 1.2, -1.2), 4.4), KV(2.8, (-0.3, 1.75, 3.3), (0.0, 1.2, -1.2), 4.1)]
    cam = R.cine(keys, u, hand=0.01, seed=2)
    P = dict(F.VPOSE['point'])
    spr = lambda c2: [valera_hood(t, c2), KIT.gena(t, GP, V.hand_to(c2, GP, (-0.2, 1.0, -1.3), P, 'n'), expr='normal'), KIT.cat(t, CP)]
    return shot(DAY, cam, t, spr, dyn=S.car(0, 60), focus=V.dist(cam, (0, 1.4, -1.2)), dof=0.2)


def r_semenych(t, u):
    """«Валерий, позвольте: это свечи. Классика.» — Semenych in the gate, the car and Valera behind him"""
    keys = [KV(0.0, (-0.5, 1.55, 3.1), head(SP, 1.35), 2.0), KV(4.5, (-0.3, 1.55, 2.8), head(SP, 1.4), 1.8)]
    cam = R.cine(keys, u, hand=0.01, seed=3)
    spr = lambda c2: [KIT.valera(t, VP, 'hips', base=(-0.8, 0.0)), KIT.semenych(t, SP, F.VPOSE['proud'] if u > 1.8 else F.VPOSE['hips'], flip=True, expr='smug'),
                      KIT.gena(t, GP, F.VPOSE['hips'], expr='normal'), KIT.cat(t, CP)]
    return shot(DAY, cam, t, spr, dyn=S.car(0, 60), focus=V.dist(cam, head(SP)), dof=0.25)


def r_zina(t, u):
    """«Валера, а ключ-то повернул?» — Zina leans in from the driveway with a shopping bag"""
    keys = [KV(0.0, (0.7, 1.35, 3.1), head(ZP, 1.25), 1.8), KV(2.7, (0.55, 1.35, 2.9), head(ZP, 1.3), 1.6)]
    cam = R.cine(keys, u, hand=0.01, seed=4)
    spr = [KIT.zina(t, ZP, 'smug', look=-0.6, pose='stand'), KIT.semenych(t, SP, F.VPOSE['hips'], expr='smug')]
    return shot(DAY, cam, t, spr, dyn=S.car(0, 60), focus=V.dist(cam, head(ZP, 1.3)), dof=0.3)


def r_later(t, u):
    """«3 ЧАСА СПУСТЯ» — evening, wide from the driveway: the whole co-op round the car"""
    keys = [KV(0.0, (0.0, 2.3, 7.0), (0.0, 1.0, -1.2), 4.8), KV(1.1, (0.0, 2.1, 6.0), (0.0, 1.0, -1.2), 4.4)]
    cam = R.cine(keys, u, hand=0.006, seed=5)
    spr = lambda c2: [valera_hood(t, c2, expr='tired'), KIT.gena(t, GP, F.VPOSE['hips'], expr='normal'), KIT.cat(t, CP)] + crowd(t)
    return shot(EVE, cam, t, spr, dyn=S.car(0, 60), warm=0.12)


def r_crowd(t, u):
    """«Три часа консилиум! Что делать-то?!» — Valera steps out to the crowd, arms up; orbit"""
    vp = (0.55, 0, 0.35)
    keys = [KV(0.0, (1.2, 1.6, 3.6), (0.3, 1.35, 0.0), 3.4), KV(3.4, (-0.6, 1.6, 3.4), (0.3, 1.35, 0.0), 3.1)]
    cam = R.cine(keys, u, hand=0.012, seed=6)
    spr = [KIT.valera(t, vp, 'shout', base=(0.0, 0.0)), KIT.gena(t, GP, F.VPOSE['shrug'], expr='normal'), KIT.cat(t, CP)] + crowd(t)
    return shot(EVE, cam, t, spr, dyn=S.car(0, 60), focus=V.dist(cam, head(vp)), dof=0.2, warm=0.12)


def r_twist(t, u):
    """«Бензин залить.» — the cat on the roof; dolly-zoom in"""
    keys = [KV(0.0, (1.55, 2.05, -1.2), (CP[0], 1.75, CP[2]), 1.9), KV(1.7, (1.45, 1.95, -2.0), (CP[0], 1.7, CP[2]), 1.15)]
    cam = R.cine(keys, u, hand=0.006, seed=7)
    spr = [KIT.cat(t, CP), KIT.valera(t, (0.55, 0, 0.35), 'shout', base=(0.0, -0.3), expr='stunned')]
    return shot(EVE, cam, t, spr, dyn=S.car(0, 60), focus=V.dist(cam, (CP[0], 1.7, CP[2])), dof=0.6, warm=0.12)


def gauge(t, u):
    """insert: the dashboard fuel gauge at zero, the low-fuel lamp blinking"""
    W, Hh = 180, 320
    im = Image.new('RGB', (W, Hh), (46, 34, 30)); d = ImageDraw.Draw(im)
    for y in range(0, Hh, 6): d.line([(0, y), (W, y)], fill=(52, 40, 34))
    cx, cy, r = 90, 150, 70
    d.ellipse([cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6], fill=(170, 170, 176))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 22, 26))
    for i in range(9):
        a = math.radians(210 - i * 30)
        x0, y0 = cx + (r - 8) * math.cos(a), cy - (r - 8) * math.sin(a)
        x1, y1 = cx + (r - 18 if i % 2 == 0 else r - 13) * math.cos(a), cy - (r - 18 if i % 2 == 0 else r - 13) * math.sin(a)
        d.line([(x0, y0), (x1, y1)], fill=(240, 240, 240) if i else (240, 60, 50), width=2)
    for txt, a in (('0', 210), ('1/2', 90), ('1', -30)):
        ar = math.radians(a)
        d.text((cx + (r - 32) * math.cos(ar) - 6, cy - (r - 32) * math.sin(ar) - 6), txt, fill=(240, 240, 240))
    d.rectangle([cx - 22, cy + 26, cx + 22, cy + 34], fill=(250, 210, 80))
    wob = math.sin(t * 40) * 1.5
    a = math.radians(212 + wob)
    d.line([(cx, cy), (cx + (r - 12) * math.cos(a), cy - (r - 12) * math.sin(a))], fill=(250, 80, 40), width=4)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(200, 200, 200))
    on = int(t * 4) % 2 == 0
    d.ellipse([cx - 14, cy + r + 22, cx + 14, cy + r + 50], fill=(250, 60, 40) if on else (90, 30, 24))
    z = 1.0 + 0.08 * u
    big = np.array(im.resize((int(1080 * z), int(1920 * z)), Image.NEAREST))
    oy, ox = (big.shape[0] - 1920) // 2, (big.shape[1] - 1080) // 2
    return np.ascontiguousarray(big[oy:oy + 1920, ox:ox + 1080])


def r_gena2(t, u):
    """«Николаич… а бензин есть?» — Gena, slowly, suspicious"""
    keys = [KV(0.0, (-0.3, 1.5, 1.3), head(GP, 1.45), 1.7), KV(2.8, (-0.4, 1.5, 1.1), head(GP, 1.5), 1.45)]
    cam = R.cine(keys, u, hand=0.008, seed=8)
    spr = [KIT.gena(t, GP, F.VPOSE['hips'], expr='squint'), KIT.cat(t, CP)]
    return shot(EVE, cam, t, spr, dyn=S.car(0, 60), focus=V.dist(cam, head(GP)), dof=0.4, warm=0.12)


def r_was(t, u):
    """«Так точно… был. В прошлом году.» — Valera, the red canister with «БЕНЗИН 2025» in his hand"""
    vp = (0.55, 0, 0.35)
    keys = [KV(0.0, (0.9, 1.55, 2.2), head(vp, 1.45), 1.8), KV(3.6, (0.8, 1.55, 1.9), head(vp, 1.5), 1.55)]
    cam = R.cine(keys, u, hand=0.008, seed=9)
    pose = 'salute' if u > 2.2 else 'stand'
    spr = [KIT.valera(t, vp, pose, base=(0.0, 0.0)), KIT.gena(t, GP, F.VPOSE['hips'], expr='shock')]
    return shot(EVE, cam, t, spr, dyn=S.car(0, 60), focus=V.dist(cam, head(vp)), dof=0.35, warm=0.12)


def r_push(t, u):
    """«Отставить! Дотолкаем!» — hood slammed, everybody leans on the car, it creeps to the gate"""
    dz = 0.5 * sm(u / 1.9)
    keys = [KV(0.0, (0.3, 1.9, 4.6), (0.0, 1.0, -1.8), 3.6), KV(1.9, (0.2, 1.85, 4.8), (0.0, 1.0, -1.4), 3.8)]
    cam = R.cine(keys, u, hand=0.02, seed=10)

    def spr(c2):
        vp = (1.05, 0, -2.4 + dz); gp = (-1.05, 0, -2.6 + dz)
        return [KIT.valera(t, vp, V.hand_to(c2, vp, (0.8, 0.9, -2.3 + dz), 'strain', 'n'), base=(-0.8, 0.0)),
                KIT.gena(t, gp, V.hand_to(c2, gp, (-0.8, 0.9, -2.5 + dz), F.VPOSE['strain'], 'n'), expr='shout'),
                KIT.semenych(t, (1.05, 0, -3.5 + dz), F.VPOSE['strain'], expr='shout'), KIT.cat(t, (CP[0], CP[1], CP[2] + dz))]
    return shot(EVE, cam, t, spr, dyn=S.car(dz, 0), focus=V.dist(cam, (0.5, 1.2, -2.0)), dof=0.15, warm=0.12)


def roll_dz(u):
    return 0.5 + 6.0 * (u / 1.6) ** 1.6


def r_roll(t, u):
    """the car rolls out by itself, down the driveway; the crowd stays in the gate"""
    dz = roll_dz(u)
    zc = S.FRONT + dz - 2.0
    keys = [KV(0.0, (4.2, 1.4, 3.0), (0.0, 0.8, 0.0), 4.4), KV(1.6, (4.0, 1.3, 4.2), (0.0, 0.5, 3.8), 4.6)]
    cam = R.cine(keys, u, hand=0.02, seed=11)
    spr = [KIT.valera(t, (0.4, 0, 0.5), 'point', base=(0.6, 0.0)), KIT.gena(t, (-0.5, 0, 0.4), F.VPOSE['shout'], expr='shock'),
           KIT.semenych(t, (1.1, 0, -0.2), F.VPOSE['hips'], expr='shock'), KIT.zina(t, ZP, 'shock', look=0.6, pose='stand')]

    def ex(big, zb, c2):
        x, y = V.project(c2, (0.0, 0.1, zc + 2.0))
        A.sparks(big, x, y, t, t - (t % 0.3), n=10, col=(240, 244, 250), seed=int(t / 0.3), life=0.3, speed=220.0, px=6)
    return shot(EVE, cam, t, spr, dyn=S.car(dz, 0), focus=V.dist(cam, (0.0, 0.8, zc)), dof=0.0, warm=0.12, extra=ex)


def r_drive(t, u):
    """«Поехали.» — close on the driver's window as it rolls past: the cat at the wheel"""
    dz = roll_dz(1.6) + 1.2 * u
    cat_p = (0.38, 0.9, -2.7 + dz)
    keys = [KV(0.0, (2.2, 1.2, cat_p[2] + 0.5), (cat_p[0], 1.15, cat_p[2]), 1.5), KV(1.5, (2.1, 1.2, cat_p[2] + 0.4), (cat_p[0], 1.15, cat_p[2]), 1.3)]
    cam = R.cine(keys, u, hand=0.012, seed=12)
    spr = [KIT.cat(t, cat_p, pose='sit', lid=0.45)]
    return shot(EVE, cam, t, spr, dyn=S.car(dz, 0), focus=V.dist(cam, (cat_p[0], 1.15, cat_p[2])), dof=0.5, warm=0.12)


SHOT = dict(hook=r_hook, gena=r_gena, semenych=r_semenych, zina=r_zina, later=r_later, crowd=r_crowd, twist=r_twist, gauge=gauge,
            gena2=r_gena2, was=r_was, push=r_push, roll=r_roll, drive=r_drive, end=lambda t, u: r_drive(t, u + 1.13))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 5, ['НЕ ЗАВОДИТСЯ!'], hook_t=(0.06, 2.6), hook_y=150,
              stickers=[(O.sticker('3 ЧАСА СПУСТЯ', fg=(255, 236, 120), size=72), T0['later'] + 0.05, T0['crowd'] + 0.4, 540, 560),
                        (O.sticker('0 ЛИТРОВ', fg=(255, 120, 120), size=86), T0['gauge'] + 0.15, T0['gena2'], 540, 360),
                        (O.sticker('БЕНЗИН 2025', fg=(255, 236, 120), size=70), T0['was'] + 0.8, T0['push'], 540, 420)],
              flashes=[TL.TWIST, T0['gauge']], mosaics=[T0['later'], T0['roll']], cap_y={'gauge': 1640}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
