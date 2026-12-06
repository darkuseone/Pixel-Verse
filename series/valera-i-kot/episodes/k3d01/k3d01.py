"""3D-скетч 1 «Тёща на пороге» (Валера и кот 3D, 07.12.2026). Gena bursts into Valera's hallway: «Николаич, спрячь! Тёща приехала! На
месяц!» — «Операция "Нас нет дома". Свет выключить!» Darkness; the doorbell; Raisa Zakharovna through the door: «Гена! Я слышу, как ты
дышишь!» — «Не дыши. По уставу.» — cat: «Так точно. Я уже не дышу.» — «А я пирожков привезла. С мясом.» Gena flings the door open:
«Мама! Проходите!» TWIST: she walks past Gena straight to Valera: «А вы, мужчина, холостой?» — «Так точно…» — «А у меня младшая — не
замужем!» Gena: «Николаич! Теперь мы — родня!» Valera grabs the cat and runs: «Операция "Нас нет дома"!» — cat: «Поздно. Тебя уже
кормят.» (she pops a pie into his mouth) CUT.
  python3 k3d01.py test … | frames … | all [4] | shots <i>…      then  python3 mix.py <noaudio.mp4> final.mp4"""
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

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: ЗДЕСЬ РЫБЫ НЕТ'))
T0 = TL.T0
CUTS, NAMES = TL.CUTS + [TL.DUR], TL.NAMES          # per-shot render (python3 kNN.py shots <i|name>)
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'stunned'), ('lights', 0, 'command'), ('raisa_door', 0, 'shock'), ('dark', 0, 'whisper'),
                                         ('pies', 0, 'stunned'), ('open', 0, 'shock'), ('twist', 0, 'stunned'), ('v_yes', 0, 'tired'),
                                         ('daughter', 0, 'shock'), ('family', 0, 'defeated'), ('run', 0, 'panic'), ('fed', 0, 'joy')]})
LIT, DARK = S.build(True), S.build(False)

VP = (-0.5, 0, 1.25)                              # Valera in the hallway
GP = (0.45, 0, 1.0)                               # Gena next to him
CP = (-1.05, 0, 0.75)                             # the cat on the shoe… floor by the coats
RP = (0.15, 0, -0.75)                             # Raisa on the landing in front of the door


def KV(t, pos, tgt, vis):
    """a camera key with the frame height `vis` (metres at the target) instead of a fov"""
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


def bags(CH_pos=(0.75, 0, -0.6)):
    return []


def raisa_luggage(sc_dyn=True):
    """two checked «челночные» bags and a suitcase next to her (dynamic meshes)"""
    sc = R.Scene()
    R.box(sc, 0.55, 0, -1.05, 1.15, 0.55, -0.6, (60, 90, 170), cols={'T': (220, 60, 60)})
    R.box(sc, -0.75, 0, -1.1, -0.3, 0.45, -0.75, (200, 60, 60), cols={'T': (60, 90, 170)})
    R.box(sc, 0.62, 0.55, -0.95, 1.05, 0.95, -0.7, (110, 60, 40))
    from props import set3d_lib as L
    return [(L.merge(None, sc), (0, 0, 0))]


def night(k=0.42, peep=True):
    """lights out: the whole frame (heroes too) drops to a cold dim, a warm peephole spot glows on the door"""
    def ex(big, zb, c2):
        f = big.astype(np.float32) * np.array((k * 0.85, k * 0.9, k * 1.25), np.float32)
        if peep:
            x, y = V.project(c2, (0.0, 1.6, 0.06))
            H, W = big.shape[:2]; yy, xx = np.ogrid[:H, :W]
            g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * 26.0 ** 2))[..., None]
            f += g * np.array((255, 220, 150), np.float32)
        big[:] = np.clip(f, 0, 255).astype(np.uint8)
    return ex


def r_hook(t, u):
    """«Николаич, спрячь! Тёща приехала! На месяц!» — the camera follows Gena bursting in through the front door from the landing"""
    gz = lerp(-0.9, GP[2], sm(u / 1.6)); gx = lerp(0.0, GP[0], sm(u / 1.6))
    keys = [KV(0.0, (0.5, 1.55, 3.4), (gx, 1.5, gz), 1.5), KV(1.6, (0.6, 1.5, 3.4), (0.2, 1.3, 0.9), 2.1),
            KV(3.8, (1.0, 1.5, 3.4), (0.0, 1.2, 0.9), 2.4)]
    cam = R.cine(keys, u, hand=0.015, seed=1)
    spr = [KIT.gena(t, (gx, 0, gz), F.vwalk(t, 10.0, 0.5) if u < 1.6 else F.VPOSE['shout'], expr='shock'),
           KIT.valera(t, VP, 'stand', base=(0.8, 0.0)), KIT.cat(t, CP)]
    return KIT.shot(LIT, cam, t, spr, dyn=S.door(lerp(85, 0, sm((u - 1.9) / 0.5))), focus=V.dist(cam, (gx, 1.5, gz)), dof=0.4)


def r_lights(t, u):
    """«Без паники. Операция "Нас нет дома". Свет — выключить!» — slow push; at the end the light snaps off"""
    keys = [KV(0.0, (1.0, 1.5, 3.5), (-0.25, 1.3, VP[2]), 2.2), KV(4.4, (0.6, 1.5, 3.2), (-0.35, 1.4, VP[2]), 1.7)]
    cam = R.cine(keys, u, hand=0.012, seed=2)
    off = u > 3.9
    spr = [KIT.valera(t, VP, 'proud' if u < 3.4 else dict(F.VPOSE['point'], n=(9.0, 15.0)), base=(0.8, 0.0)),
           KIT.gena(t, GP, F.VPOSE['stand'], flip=True, expr='shock'), KIT.cat(t, CP)]
    return KIT.shot(DARK if off else LIT, cam, t, spr, dyn=S.door(0), focus=V.dist(cam, VP), dof=0.6, extra=night() if off else None)


def r_raisa_door(t, u):
    """the landing: Raisa with bags at the door, shouting at it; low dolly"""
    keys = [(0.0, (1.6, 0.6, -2.3), (RP[0], 1.3, RP[2]), 58), (3.9, (0.9, 0.9, -2.0), (RP[0], 1.4, RP[2]), 48)]
    cam = R.cine(keys, u, hand=0.012, seed=3)
    spr = [KIT.raisa(t, RP, 'angry', look=-0.6, flip=True, hand_n=F.H(4.6, 17.0))]
    return KIT.shot(LIT, cam, t, spr, dyn=S.door(0) + raisa_luggage(), focus=V.dist(cam, RP), dof=0.6)


def r_dark(t, u):
    """the dark hallway: Valera and Gena pressed to the wall, whispering; only the peephole glows"""
    keys = [KV(0.0, (0.5, 1.5, 3.1), (0.05, 1.3, 0.7), 2.0), KV(1.8, (0.3, 1.5, 2.9), (0.05, 1.35, 0.7), 1.7)]
    cam = R.cine(keys, u, hand=0.01, seed=4)
    spr = [KIT.valera(t, (-0.25, 0, 0.75), dict(F.VPOSE['point'], n=(7.5, 19.0)), base=(0.9, 0.0)),
           KIT.gena(t, (0.35, 0, 0.6), F.VPOSE['stand'], flip=True, expr='shock')]
    return KIT.shot(DARK, cam, t, spr, dyn=S.door(0), focus=V.dist(cam, (0, 1.4, 0.7)), dof=0.7, warm=-0.05, extra=night())


def r_cat_dark(t, u):
    keys = [(0.0, (-0.6, 0.6, 1.9), (CP[0], 0.4, CP[2]), 40), (2.3, (-0.75, 0.55, 1.7), (CP[0], 0.42, CP[2]), 34)]
    cam = R.cine(keys, u, hand=0.006, seed=5)
    return KIT.shot(DARK, cam, t, [KIT.cat(t, CP, lid=0.2)], dyn=S.door(0), focus=V.dist(cam, CP), dof=1.1, warm=-0.05, extra=night(0.5, False))


def r_pies(t, u):
    """«А я пирожков привезла. С мясом.» — she lifts a bag of pies to the peephole; push-in to the bag"""
    keys = [(0.0, (1.3, 1.2, -2.2), (RP[0], 1.35, RP[2]), 50), (3.6, (0.55, 1.35, -1.6), (RP[0] + 0.25, 1.2, RP[2]), 34)]
    cam = R.cine(keys, u, hand=0.01, seed=6)
    from props import vikfest as VF

    def spr(c2):
        return [KIT.raisa(t, RP, 'smug', look=-0.6, flip=True, hand_n=F.H(5.6, 15.0),
                          prop_n=lambda L_, h: VF.gift_bag(L_, h, 1.0, col=(240, 236, 220), bow=(220, 120, 40)))]
    return KIT.shot(LIT, cam, t, spr, dyn=S.door(0) + raisa_luggage(), focus=V.dist(cam, RP), dof=0.8)


def r_open(t, u):
    """«Мама! Проходите!» — Gena flings the door open, light floods into the dark hallway (whip)"""
    ang = 90 * sm(u / 0.35)
    keys = [KV(0.0, (1.0, 1.5, 3.4), (0.1, 1.3, 0.0), 2.7), KV(1.9, (0.8, 1.5, 3.2), (0.1, 1.3, -0.2), 2.4)]
    cam = R.cine(keys, u, hand=0.02, seed=7)
    spr = [KIT.gena(t, (0.55, 0, 0.45), F.VPOSE['overhead'], flip=True, expr='happy'), KIT.raisa(t, RP, 'smug', look=0.5),
           KIT.valera(t, (-0.6, 0, 1.0), 'stand', base=(0.6, 0.0))]
    return KIT.shot(LIT if u > 0.2 else DARK, cam, t, spr, dyn=S.door(ang) + raisa_luggage(), whip=V.whip_in(u), extra=night() if u < 0.2 else None)


def r_twist(t, u):
    """TWIST: «А вы, мужчина, холостой?» — she walks past Gena straight to Valera; dolly zoom on Valera"""
    rz = lerp(RP[2], 0.75, sm(u / 1.2)); rx = lerp(RP[0], -0.05, sm(u / 1.2))
    cam = R.dolly_zoom((VP[0], 1.45, VP[2]), (0.45, 0.05, 1.0), 26, 60, 4.2, min(1.0, u / 1.6))
    spr = [KIT.valera(t, VP, 'stand', base=(0.8, 0.0)), KIT.raisa(t, (rx, 0, rz), 'smug', look=-0.8, flip=True),
           KIT.gena(t, (0.8, 0, 0.6), F.VPOSE['stand'], flip=True, expr='shock')]
    return KIT.shot(LIT, cam, t, spr, dyn=S.door(90), focus=V.dist(cam, VP), dof=0.5)


def two_shot(t, u, seed, who_speaks='raisa', keys=None, vpose='stand', rexpr='smug'):
    keys = keys or [(0.0, (0.9, 1.5, 2.8), (-0.3, 1.45, 1.0), 44), (2.4, (0.5, 1.45, 2.6), (-0.3, 1.45, 1.0), 40)]
    cam = R.cine(keys, u, hand=0.012, seed=seed)
    spr = [KIT.valera(t, VP, vpose, base=(0.8, 0.0)), KIT.raisa(t, (-0.05, 0, 0.75), rexpr, look=-0.8, flip=True),
           KIT.gena(t, (0.8, 0, 0.6), F.VPOSE['stand'], flip=True, expr='happy')]
    focus = VP if who_speaks == 'valera' else (-0.05, 1.3, 0.75)
    return KIT.shot(LIT, cam, t, spr, dyn=S.door(90), focus=V.dist(cam, focus), dof=0.7)


def r_v_yes(t, u):
    return two_shot(t, u, 8, 'valera', [KV(0.0, (-0.2, 1.45, 3.4), (VP[0], 1.4, VP[2]), 1.6), KV(1.5, (-0.15, 1.45, 3.2), (VP[0], 1.42, VP[2]), 1.4)],
                    vpose='shrug')


def r_daughter(t, u):
    def ex(big, zb, c2):
        x, y = V.project(c2, (-0.05, 1.75, 0.75))
        for i in range(3): __import__('props.mimic', fromlist=['x']).sparkle(big, x - 80 + 80 * i, y - 120, t + i * 0.2, px=8, col=(255, 150, 200))
    keys = [KV(0.0, (1.2, 1.35, 3.1), (-0.05, 1.2, 0.75), 1.9), KV(2.5, (1.0, 1.35, 2.9), (-0.05, 1.25, 0.75), 1.6)]
    cam = R.cine(keys, u, hand=0.012, seed=9)
    spr = [KIT.raisa(t, (-0.05, 0, 0.75), 'smug', look=-0.8, flip=True, hand_n=F.H(5.0, 20.0)), KIT.valera(t, VP, 'shrug', base=(0.8, 0.0))]
    return KIT.shot(LIT, cam, t, spr, dyn=S.door(90), focus=V.dist(cam, (-0.05, 1.3, 0.75)), dof=0.8, extra=ex)


def r_family(t, u):
    """«Николаич! Теперь мы — родня!» — Gena hugs Valera; a slow orbit round the trio"""
    keys = [KV(0.0, (1.2, 1.5, 3.4), (-0.15, 1.25, 1.0), 2.3), KV(1.7, (0.2, 1.5, 3.6), (-0.15, 1.25, 1.0), 2.2), KV(3.4, (-0.9, 1.5, 3.4), (-0.15, 1.25, 1.0), 2.3)]
    cam = R.cine(keys, u, hand=0.012, seed=10)
    spr = [KIT.valera(t, VP, 'stand', base=(0.8, 0.0)), KIT.gena(t, (0.3, 0, 1.05), F.VPOSE['overhead'], flip=True, expr='happy'),
           KIT.raisa(t, (0.4, 0, 0.75), 'smug', look=-0.5, flip=True)]
    return KIT.shot(LIT, cam, t, spr, dyn=S.door(90), focus=V.dist(cam, (0, 1.4, 1.1)), dof=0.5)


def r_run(t, u):
    """«Операция "Нас нет дома"!» — Valera snatches the cat and bolts towards the lens (whip)"""
    vz = lerp(VP[2], 2.2, sm(u / 1.8)); vx = lerp(VP[0], 0.2, sm(u / 1.8))
    keys = [KV(0.0, (0.3, 1.3, 3.6), (vx, 1.25, vz), 2.0), KV(2.2, (0.4, 1.25, 3.8), (0.2, 1.25, 2.0), 1.8)]
    cam = R.cine(keys, u, hand=0.03, seed=11, roll=-7)
    from props import folk as Fk

    def spr(c2):
        return [KIT.valera(t, (vx, 0, vz), dict(F.vwalk(t, 12.0, 0.6), n=(5.0, 14.5), f=(4.0, 15.0)), base=(0.0, 0.0)),
                KIT.cat(t, (vx + 0.25, 0.95, vz + 0.05), lid=0.9), KIT.raisa(t, (-0.05, 0, 0.75), 'smug', look=0.6)]
    return KIT.shot(LIT, cam, t, spr, dyn=S.door(90), whip=V.whip_in(u))


def r_fed(t, u):
    """«Поздно. Тебя уже кормят.» — Raisa caught him: she pops a pie into his mouth; the cat in his arms says it to the lens; CUT"""
    keys = [KV(0.0, (0.4, 1.45, 3.6), (0.0, 1.3, 1.5), 1.8), KV(2.3, (0.35, 1.45, 3.4), (0.0, 1.32, 1.5), 1.6)]
    cam = R.cine(keys, u, hand=0.012, seed=12)
    from props import vikfest as VF
    pie = lambda L_, h: (VF.ornament(L_, h, 0.8, col=(220, 160, 80)))
    spr = [KIT.valera(t, (0.15, 0, 1.6), dict(F.VPOSE['hold'], n=(5.0, 14.5), f=(4.0, 15.0)), base=(0.6, 0.0), expr='joy'),
           KIT.cat(t, (0.4, 0.95, 1.65)), KIT.raisa(t, (-0.25, 0, 1.4), 'smug', look=0.8, hand_n=F.H(8.0, 19.0), prop_n=pie)]
    return KIT.shot(LIT, cam, t, spr, dyn=S.door(90), focus=V.dist(cam, (0.15, 1.4, 1.6)), dof=0.3)


SHOT = dict(hook=r_hook, lights=r_lights, raisa_door=r_raisa_door, dark=r_dark, cat_dark=r_cat_dark, pies=r_pies, open=r_open,
            twist=r_twist, v_yes=r_v_yes, daughter=r_daughter, family=r_family, run=r_run, fed=r_fed, end=lambda t, u: r_fed(t, u + 2.2))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 1, ['ТЁЩА', 'НА ПОРОГЕ!'], hook_t=(0.06, 2.6), hook_y=150,
              stickers=[(O.sticker('НА МЕСЯЦ', fg=(255, 236, 120), size=70), 2.7, T0['lights'] + 0.5, 540, 420),
                        (O.sticker('ПИРОЖКИ', fg=(255, 200, 120), size=70), T0['pies'] + 1.6, T0['open'], 540, 420),
                        (O.sticker('ЖЕНИХ?!', fg=(255, 130, 190), size=82), TL.TWIST + 0.4, T0['v_yes'] + 0.8, 540, 420),
                        (O.sticker('РОДНЯ', fg=(255, 236, 120), size=82), T0['family'] + 0.9, T0['run'], 540, 420)],
              flashes=[TL.TWIST], mosaics=[T0['raisa_door'], T0['dark']],
              cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
