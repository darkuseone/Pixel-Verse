"""3D-скетч 2 «Здесь рыбы нет» (Валера и кот 3D, 08.12.2026). Night, ice, a lantern: «Двадцать лет в армии! Рыба от меня не уйдёт!» —
Gena: «Николаич, ну что, клюёт?» — «Сейчас! Лунку добурю — и пойдёт!» A voice from above: «Здесь рыбы нет.» — «Гена… это кто
сказал?» — «Это… сверху.» — «Небесная канцелярия?!» TWIST: «Нет. Это директор катка.» — floodlights bang on, the camera pulls back:
they sit in the middle of the city rink, people skate round them. Zina skates past: «Валера! Клюёт?» — «Отставить! Это подлёдная
разведка!» — Nina in the booth: «Штраф за лунку — две тысячи.» — the cat with a tiny rod pulls a fine ticket out of the hole:
«Поймал. Штраф.» CUT.
  python3 k3d02.py test … | frames … | all [4] | shots <i>…      then  python3 mix.py <noaudio.mp4> final.mp4"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import math
import numpy as np
import stage as ST
import r3d as R
import overlays as O
import atmos as A
from scene import sm, lerp
from episode import Episode
from props import folk as F
from props import vikit as K
from props import vik3d as V
from props import set3d_lib as L
import set as S
import timeline as TL

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: Я ТОЛЬКО СПРОСИТЬ'))
T0 = TL.T0
CUTS, NAMES = TL.CUTS + [TL.DUR], TL.NAMES          # per-shot render (python3 kNN.py shots <i|name>)
FL = TL.TWIST + 1.1                                # the floodlights bang on
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'proud'), ('drill', 0, 'strain' if 'strain' in F.VX else 'angry'), ('look_up', 0, 'stunned'),
                                         ('heaven', 0, 'tender'), ('twist', 0, 'stunned'), ('zina', 0, 'shock'), ('salute', 0, 'command')]})
LIT, DARK = S.build(True), S.build(False)
H = S.HOLE
VP = (0.05, 0, 0.2)                                # Valera at the auger
GP = (-0.95, 0, -0.35)                             # Gena with the thermos
CP = (1.0, 0, 0.75)                                # the cat by the hole
BX, BZ = S.BOOTH
NP = (BX, 1.02, BZ + 1.06)                         # Nina at the booth window (desk line)


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


def crank(spin, depth=0.0):
    a = spin * 2 * math.pi
    return (H[0] + 0.22 * math.cos(a), 1.08 - depth, H[2] + 0.22 * math.sin(a))


def dark(glow=True):
    return V.night(0.68, [(1.09, 0.25, 0.14)] if glow else None, glow_r=60.0, tint=(0.8, 0.88, 1.2))


def valera_drill(t, c2, spin, depth, **kw):
    return KIT.valera(t, VP, V.hand_to(c2, VP, crank(spin, depth), 'hold', 'n'), base=(0.7, 0.2), **kw)


def skaters(t, near=True):
    """three regulars circle the rink anticlockwise round the fishermen"""
    out = []
    for i, (who, ph) in enumerate((('kolyan', 0.0), ('lyuba', 2.1), ('semenych', 4.2))):
        a = ph + t * 0.32
        x, z = 6.5 * math.cos(a), -1.2 + 4.2 * math.sin(a)
        flip = -math.sin(a) < 0
        P = F.vwalk(t + i, 4.0, 0.25)
        if who == 'kolyan': out.append(KIT.kolyan(t, (x, 0, z), P, flip=flip))
        elif who == 'semenych': out.append(KIT.semenych(t, (x, 0, z), P, flip=flip))
        else: out.append(KIT.lyuba(t, (x, 0, z), 'smug', flip=flip))
    return out


def dyn(spin=0.0, depth=0.0, lamp=True):
    return [S.drill(spin, depth), S.lantern(lamp)]


def snow(big, t, n=40):
    A.motes(big, t, n=n, col=(240, 246, 255), seed=7, drift=(14.0, 70.0), px=5, a=0.8)


def r_hook(t, u):
    """«Двадцать лет в армии! Рыба от меня не уйдёт!» — low orbit round Valera cranking the auger in the lantern light"""
    spin = u * 1.3
    keys = [KV(0.0, (1.0, 1.3, 2.4), (VP[0] + 0.15, 1.35, VP[2]), 1.6), KV(3.6, (1.7, 1.0, 2.8), (0.3, 1.0, 0.2), 2.4)]
    cam = R.cine(keys, u, hand=0.012, seed=1)
    spr = lambda c2: [valera_drill(t, c2, spin, 0.05 * u), KIT.cat(t, CP, lid=0.4)]
    return KIT.shot(DARK, cam, t, spr, dyn=dyn(spin, 0.05 * u), focus=V.dist(cam, (VP[0], 1.4, VP[2])), dof=0.0, extra=dark(),
                    warm=0.0, bokeh=0)


def r_gena(t, u):
    """«Николаич, ну что, клюёт?» — Gena shivering with the thermos lid; Valera behind cranking"""
    spin = 1.3 + u * 1.2
    keys = [KV(0.0, (-0.1, 1.4, 2.6), (GP[0] + 0.3, 1.2, GP[2]), 2.2), KV(2.4, (0.1, 1.4, 2.4), (GP[0] + 0.3, 1.25, GP[2]), 2.0)]
    cam = R.cine(keys, u, hand=0.012, seed=2)
    spr = lambda c2: [KIT.gena(t, GP, dict(F.VPOSE['shiver']), flip=False, expr='sad'), valera_drill(t, c2, spin, 0.1)]
    return KIT.shot(DARK, cam, t, spr, dyn=dyn(spin, 0.1), focus=V.dist(cam, (GP[0], 1.4, GP[2])), dof=0.0, extra=dark(), warm=0.0, bokeh=0)


def r_drill(t, u):
    """«Сейчас! Лунку добурю — и пойдёт!» — ice level, the auger bites, chips fly"""
    spin = 2.5 + u * 3.0
    depth = 0.1 + 0.18 * sm(u / 3.5)
    keys = [KV(0.0, (1.7, 0.5, 2.0), (H[0], 0.75, H[2]), 1.8), KV(3.7, (1.4, 0.7, 2.1), (H[0] - 0.1, 1.15, H[2]), 2.5)]
    cam = R.cine(keys, u, hand=0.02, seed=3)

    def ex(big, zb, c2):
        dark()(big, zb, c2)
        x, y = V.project(c2, (H[0], 0.02, H[2]))
        A.sparks(big, x, y, t, t - (t % 0.45), n=12, col=(236, 246, 255), seed=int(t / 0.45), life=0.45, speed=360.0, px=6)
    spr = lambda c2: [valera_drill(t, c2, spin, depth), KIT.cat(t, CP, lid=0.5)]
    return KIT.shot(DARK, cam, t, spr, dyn=dyn(spin, depth), focus=V.dist(cam, H), dof=0.15, extra=ex, warm=0.0, bokeh=0)


def r_voice(t, u):
    """«Здесь рыбы нет.» — the voice from above: the camera cranes up from Valera into the black snowy sky"""
    keys = [KV(0.0, (0.9, 1.2, 2.4), (VP[0], 1.4, VP[2]), 2.2), KV(2.6, (0.8, 0.8, 2.8), (VP[0] - 0.2, 2.5, VP[2] - 0.6), 3.6)]
    cam = R.cine(keys, u, hand=0.01, seed=4)
    spr = lambda c2: [valera_drill(t, c2, 2.9, 0.28, expr='stunned')]

    def ex(big, zb, c2):
        dark()(big, zb, c2); snow(big, t, 60)
    return KIT.shot(DARK, cam, t, spr, dyn=dyn(2.9, 0.28), extra=ex, warm=0.0, bokeh=0, dust=False)


def r_look_up(t, u):
    """«Гена… это кто сказал?» — low angle from the ice up at Valera's face"""
    keys = [KV(0.0, (0.7, 0.6, 2.2), (VP[0], 1.4, VP[2]), 1.9), KV(2.2, (0.6, 0.55, 2.0), (VP[0], 1.45, VP[2]), 1.7)]
    cam = R.cine(keys, u, hand=0.01, seed=5)
    spr = [KIT.valera(t, VP, 'stand', base=(0.3, -0.9))]

    def ex(big, zb, c2):
        dark()(big, zb, c2); snow(big, t)
    return KIT.shot(DARK, cam, t, spr, dyn=dyn(2.9, 0.28), focus=V.dist(cam, (VP[0], 1.4, VP[2])), dof=0.0, extra=ex, warm=0.0, bokeh=0, dust=False)


def r_gena_up(t, u):
    keys = [KV(0.0, (-0.3, 0.8, 2.2), (GP[0], 1.3, GP[2]), 2.4), KV(1.6, (-0.35, 0.8, 2.1), (GP[0], 1.35, GP[2]), 2.2)]
    cam = R.cine(keys, u, hand=0.01, seed=6)
    spr = [KIT.gena(t, GP, dict(F.VPOSE['shiver']), expr='shock')]

    def ex(big, zb, c2):
        dark()(big, zb, c2); snow(big, t)
    return KIT.shot(DARK, cam, t, spr, dyn=dyn(2.9, 0.28), focus=V.dist(cam, (GP[0], 1.4, GP[2])), dof=0.0, extra=ex, warm=0.0, bokeh=0, dust=False)


def r_heaven(t, u):
    """«Небесная канцелярия?!» — a holy light shaft falls on Valera, he salutes the sky; slow push from below"""
    keys = [KV(0.0, (0.5, 0.9, 2.8), (VP[0], 1.3, VP[2]), 2.3), KV(2.6, (0.4, 0.85, 2.5), (VP[0], 1.35, VP[2]), 2.0)]
    cam = R.cine(keys, u, hand=0.008, seed=7)
    spr = [KIT.valera(t, VP, 'salute', base=(0.2, -0.9))]

    def ex(big, zb, c2):
        dark()(big, zb, c2)
        x, y = V.project(c2, (VP[0], 1.9, VP[2]))
        V.beam(big, x, y, t, a=min(1.0, u / 0.4) * 0.6)
        snow(big, t, 50)
    return KIT.shot(DARK, cam, t, spr, dyn=dyn(2.9, 0.28), focus=V.dist(cam, (VP[0], 1.4, VP[2])), dof=0.0, extra=ex, warm=0.0, bokeh=0, dust=False)


def r_twist(t, u):
    """TWIST «Нет. Это директор катка.» — at FL the floodlights bang on and the camera flies up and back: the city rink"""
    on = t >= FL
    v = max(0.0, t - FL)
    keys = [KV(0.0, (0.35, 1.3, 2.8), (-0.4, 1.25, 0.0), 2.4), KV(1.1, (0.4, 1.35, 2.9), (-0.4, 1.25, 0.0), 2.4),
            KV(3.1, (3.5, 6.5, 13.0), (-1.5, 0.6, -2.0), 9.5)]
    cam = R.cine(keys, u, hand=0.01, seed=8, ease=False)
    spr = [KIT.valera(t, VP, 'salute' if not on else 'shrug', base=(0.2, -0.9) if not on else (0.9, 0.0)),
           KIT.gena(t, GP, dict(F.VPOSE['shiver']), expr='shock'), KIT.cat(t, CP)] + (skaters(t) if on else [])
    if not on:
        def ex(big, zb, c2):
            dark()(big, zb, c2)
            x, y = V.project(c2, (VP[0], 1.9, VP[2])); V.beam(big, x, y, t, a=0.6); snow(big, t, 50)
        return KIT.shot(DARK, cam, t, spr, dyn=dyn(2.9, 0.28), extra=ex, warm=0.0, bokeh=0, dust=False)
    return KIT.shot(LIT, cam, t, spr, dyn=dyn(2.9, 0.28, False), bokeh=6, warm=0.04, dust=False,
                    extra=lambda big, zb, c2: snow(big, t, 30))


def r_zina(t, u):
    """«Валера! Клюёт?» — Zina skates past right in front of the lens; ice-level dolly"""
    zx = lerp(-2.6, 2.4, u / 2.1)
    keys = [KV(0.0, (0.2, 1.0, 4.2), (-0.1, 1.1, 0.6), 2.6), KV(2.1, (0.6, 1.0, 4.1), (0.2, 1.1, 0.6), 2.5)]
    cam = R.cine(keys, u, hand=0.012, seed=9)
    spr = [KIT.zina(t, (zx, 0, 1.6), 'smug', look=-0.8, flip=False), KIT.valera(t, VP, 'stand', base=(0.9, 0.0)),
           KIT.gena(t, GP, F.VPOSE['stand'], expr='shock'), KIT.cat(t, CP)] + skaters(t)
    return KIT.shot(LIT, cam, t, spr, dyn=dyn(2.9, 0.28, False), focus=V.dist(cam, (zx, 1.3, 1.6)), dof=0.2, warm=0.04,
                    extra=lambda big, zb, c2: snow(big, t, 30))


def r_salute(t, u):
    """«Отставить! Это подлёдная разведка!» — push-in on Valera saluting, skaters sweeping past behind"""
    keys = [KV(0.0, (1.0, 1.4, 3.3), (VP[0], 1.3, VP[2]), 2.6), KV(2.5, (0.7, 1.45, 2.9), (VP[0], 1.35, VP[2]), 2.0)]
    cam = R.cine(keys, u, hand=0.012, seed=10)
    spr = [KIT.valera(t, VP, 'point', base=(0.9, 0.0)), KIT.gena(t, GP, F.VPOSE['proud'], expr='normal'), KIT.cat(t, CP)] + skaters(t)
    return KIT.shot(LIT, cam, t, spr, dyn=dyn(2.9, 0.28, False), focus=V.dist(cam, (VP[0], 1.4, VP[2])), dof=0.0, warm=0.04,
                    extra=lambda big, zb, c2: snow(big, t, 30))


def r_booth(t, u):
    """«Штраф за лунку — две тысячи.» — Nina at the booth window with a microphone; long lens across the rink"""
    keys = [KV(0.0, (BX + 1.8, 1.4, BZ + 6.5), (BX, 1.3, BZ + 1.0), 1.7), KV(2.4, (BX + 1.4, 1.4, BZ + 5.5), (BX, 1.35, BZ + 1.0), 1.5)]
    cam = R.cine(keys, u, hand=0.01, seed=11)
    spr = [KIT.nina(t, NP, 'smug', look=0.3)] + skaters(t)
    return KIT.shot(LIT, cam, t, spr, focus=V.dist(cam, NP), dof=0.6, warm=0.04, extra=lambda big, zb, c2: snow(big, t, 25))


def r_cat(t, u):
    """«Поймал. Штраф.» — the cat's tiny rod pulls a fine ticket out of the hole; deadpan to the lens; CUT"""
    catch = sm((u - 0.3) / 0.6)
    keys = [KV(0.0, (1.5, 0.5, 2.1), (0.85, 0.4, 0.6), 0.95), KV(2.0, (1.4, 0.5, 2.0), (0.85, 0.42, 0.6), 0.85)]
    cam = R.cine(keys, u, hand=0.01, seed=12)

    def ex(big, zb, c2):
        x, y = V.project(c2, (H[0], 0.12 + 0.3 * catch, H[2]))
        tk = O.sticker('ШТРАФ 2000', fg=(255, 90, 90), size=46)
        h, w = tk.shape[:2]; x0, y0 = int(x - w / 2), int(y - h)
        if catch > 0.05 and 0 <= x0 and x0 + w < big.shape[1] and 0 <= y0:
            a = tk[..., 3:4] / 255.0
            big[y0:y0 + h, x0:x0 + w] = (big[y0:y0 + h, x0:x0 + w] * (1 - a) + tk[..., :3] * a).astype(np.uint8)
        snow(big, t, 25)
    spr = [KIT.cat(t, CP, lid=0.55), KIT.valera(t, VP, 'stand', base=(0.9, 0.3))]
    return KIT.shot(LIT, cam, t, spr, dyn=dyn(2.9, 0.28, False) + S.rod(t, catch), focus=V.dist(cam, CP), dof=0.8, warm=0.04, extra=ex)


SHOT = dict(hook=r_hook, gena=r_gena, drill=r_drill, voice=r_voice, look_up=r_look_up, gena_up=r_gena_up, heaven=r_heaven,
            twist=r_twist, zina=r_zina, salute=r_salute, booth=r_booth, cat=r_cat, end=lambda t, u: r_cat(t, u + 1.81))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 2, ['ЗДЕСЬ', 'РЫБЫ НЕТ!'], hook_t=(0.06, 2.6), hook_y=150,
              stickers=[(O.sticker('КЛЮЁТ?', fg=(120, 210, 255), size=72), T0['gena'] + 0.3, T0['drill'], 540, 420),
                        (O.sticker('ГОЛОС СВЫШЕ', fg=(255, 246, 200), size=64), T0['voice'] + 0.2, T0['look_up'], 540, 420),
                        (O.sticker('КАТОК «СНЕЖИНКА»', fg=(255, 140, 190), size=62), FL + 0.3, T0['zina'], 540, 420),
                        (O.sticker('2000 ₽', fg=(255, 236, 120), size=82), T0['booth'] + 1.2, T0['cat'], 540, 420)],
              flashes=[FL], mosaics=[T0['voice'], T0['zina']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
