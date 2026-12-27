"""3D-скетч 12 «СВЕТ ПОДОРОЖАЛ!» (Валера и кот 3D, неделя 3 «Новые тарифы», пилот, 19.12.2026). Three.js world (gl3d), the camera
never parks (Rick's-Clips pace: a new view every ~2 s). Night, Valera's flat by candlelight.
«Свет подорожал?! Всё! Живём при свечах!» — «Холодильник — на балкон! Телевизор — в шкаф! Двадцать лет в армии!» — the cat:
«Пещерный прапорщик. Дёшево и сердито.» — at the meter: «Почему он крутится?! Всё же выключено!» — along the orange cable:
«Так… А это чей провод?» — TWIST: he yanks it, the wall rug drops: a hole into Gena's flat, blazing (heaters, welding, disco ball,
garlands, all on the octopus extension). Gena: «О, Николаич! Ты чего в темноте сидишь?» — «Гена! Это мой свет!» — «Был твой.
Хочешь — продам. По старому тарифу.» — the cat already on Gena's warm heater: «Я переехал. Тут светло.» CUT."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import math
import numpy as np
from PIL import Image, ImageFilter
import gl3d
gl3d.enable(hi=2)            # the world at full 1080×1920 with MSAA (v2, 20.12.2026: «чище»)
import stage as ST
import r3d as R
import post3d as P
import overlays as O
from episode import Episode
from props import folk as F
from props import vikit as K
from props import vik3d as V
import set as S
import timeline as TL

V.MID = 0.85
V.comic()
R.SPRITE_Z = True             # heroes write depth: the motion blur and the depth of field see them

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ДАЛЬШЕ: ВАС ЗАТОПИЛИ!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'shout'), ('room', 0, 'command'), ('salute', 0, 'proud'), ('cave', 0, 'tired'),
                                         ('meter', 0, 'shock'), ('meterv', 0, 'angry'), ('cable', 0, 'tired'), ('twist', 0, 'stunned'),
                                         ('valera2', 0, 'angry')]})
ROOM = S.build()
VP = (0.1, 0.0, -1.0)
VM = (-1.5, 0.0, -0.35)          # at the meter
VC = (-0.3, 0.0, -1.7)           # at the cable
VH = (1.1, 0.0, -1.5)            # in front of the hole
NIGHT = (0.72, 0.74, 0.9)        # billboard tint by candlelight
CATN = (0.74, 0.66, 0.58)         # the ginger cat in the dark
DAY = (0.9, 0.88, 0.85)           # heroes in Gena's blazing flat
WARM = (1.0, 0.82, 0.55)


PREV = [None]                    # the camera one frame earlier (post3d.motion_blur)


def cine(keys, u, **kw):
    PREV[0] = R.cine(keys, u - 1 / 30, **kw) if u >= 1 / 30 else None
    return R.cine(keys, u, **kw)


def mix_look(k):
    """the grade between the candle-lit night (k=0) and Gena's blazing flat (k=1)"""
    a, b = P.LOOKS['night'], P.LOOKS['day']
    lerp = lambda x, y: tuple(xa + (ya - xa) * k for xa, ya in zip(x, y))
    return dict(curve=[(xa, ya + (yb - ya) * k) for (xa, ya), (_, yb) in zip(a['curve'], b['curve'])], sat=lerp(a['sat'], b['sat']),
                tint_s=lerp(a['tint_s'], b['tint_s']), tint_m=lerp(a['tint_m'], b['tint_m']), tint_h=lerp(a['tint_h'], b['tint_h']),
                vig=lerp(a['vig'], b['vig']))


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


def flick(t, i):
    return 0.82 + 0.1 * math.sin(t * 13.0 + i * 1.7) + 0.08 * math.sin(t * 31.0 + i * 0.9)


# ------------------------------------------------------------------ props in hands
def candle2d(L_, h):
    """a candle in a saucer held in the near hand (unit coords, +y down)"""
    hx, hy = h
    F.ell(L_, (hx, hy + 0.3), 1.3, 0.38, (236, 232, 222))
    F.cap(L_, (hx, hy - 0.1), (hx, hy - 2.9), 0.42, 0.42, (246, 240, 226))
    F.cap(L_, (hx + 0.3, hy - 2.6), (hx + 0.3, hy - 1.9), 0.13, 0.13, (255, 252, 240))
    F.cap(L_, (hx, hy - 2.9), (hx, hy - 3.25), 0.07, 0.07, (30, 24, 20))
    F.ell(L_, (hx, hy - 3.75), 0.42, 0.75, (255, 170, 50))
    F.ell(L_, (hx, hy - 3.6), 0.2, 0.42, (255, 250, 210))


FLAME_UP = 0.23                  # metres from the hand to the flame


# ------------------------------------------------------------------ lights + grade
def set_lights(t, hand=None, gena=0.0, hand_k=1.0):
    pts = [dict(pos=list(hand) if hand else [0, -5, 0], intensity=1.7 * hand_k * flick(t, 0) if hand else 0.0)]
    pts += [0.9 * flick(t, i + 1) for i in range(len(S.CANDLES))]
    gk = gena
    pts += [i * gk * (1.0 if j != 3 else (0.4 + 0.6 * abs(math.sin(t * 23)))) for j, (p, c, i, d) in enumerate(S.GENA_PTS)]
    gl3d.LIGHTS.clear()
    gl3d.LIGHTS.update(points=pts, key=0.55 + 0.1 * gena, hemi=0.32 + 0.18 * gena)


def glow(big, c2, pts, r=40.0, col=(255, 190, 110), a=0.55):
    """warm halo around flames (screen space)"""
    H, W = big.shape[:2]
    f = big.astype(np.float32)
    yy, xx = np.ogrid[:H, :W]
    for p in pts:
        Pz = c2.view(np.array(p, np.float32))[2]
        if Pz <= 0.05: continue
        x, y = V.project(c2, p)
        if not (-200 < x < W + 200 and -200 < y < H + 200): continue
        rr = r * min(3.0, max(0.5, 1.6 / Pz))
        g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * rr ** 2))[..., None]
        f += g * a * np.array(col, np.float32)
    big[:] = np.clip(f, 0, 255).astype(np.uint8)


def bloom(big, thr=215, k=0.55, rad=22):
    a = big.astype(np.float32)
    lum = a.max(axis=2)
    m = np.clip((lum - thr) / (255 - thr), 0, 1)[..., None] * a
    small = Image.fromarray(m.astype(np.uint8)).resize((big.shape[1] // 4, big.shape[0] // 4), Image.BILINEAR)
    b = np.asarray(small.filter(ImageFilter.GaussianBlur(rad / 4)).resize((big.shape[1], big.shape[0]), Image.BILINEAR)).astype(np.float32)
    big[:] = np.clip(a + b * k, 0, 255).astype(np.uint8)


def vignette(big, k=0.35):
    H, W = big.shape[:2]
    yy, xx = np.ogrid[:H, :W]
    d = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
    big[:] = (big.astype(np.float32) * (1 - k * np.clip(d - 0.3, 0, 1))[..., None]).astype(np.uint8)


def flames_world(t):
    return [(x, y + 0.15 + 0.05 * (k % 3), z) for k, (x, y, z) in enumerate(S.CANDLES)]


# ------------------------------------------------------------------ heroes
def valera(t, c2, pos, pose='stand', cand=None, lit=None, **kw):
    """cand: world point the candle hand goes to (seen through c2); lit: (tint, side) for the billboard"""
    P = pose
    if cand is not None:
        P = V.hand_to(c2, pos, cand, pose, 'n')
        kw['prop_n'] = candle2d
    sp = KIT.valera(t, pos, P, base=(0.6, 0.0), outfit='home', **kw)
    tint, side = lit or (NIGHT, (-1, (0.35, 0.22, 0.08)))
    sp['tint'] = tint; sp['side'] = side
    return sp


def cat(t, pos=S.CATP, pose='sit', lit=None, **kw):
    sp = KIT.cat(t, pos, pose=pose, **kw)
    tint, side = lit or (CATN, None)
    sp['tint'] = tint; sp['side'] = side
    return sp


def gena(t, c2, pos, expr='happy', pose=None, aim_to=None, lit=None, **kw):
    if aim_to is not None:
        dx, dy = R.aim(c2, dict(pos=pos, ppm=V.PPM, mid=V.MID), aim_to)
        kw['hand_n'] = F.H(dx, dy)
    sp = KIT.gena(t, pos, pose=pose, expr=expr, **kw)
    tint, side = lit or (DAY, None)
    sp['tint'] = tint; sp['side'] = side
    return sp


# ------------------------------------------------------------------ frame
def shot(cam, t, spr, hand=None, gena_k=0.0, night=True, dyn=(), rug=0.0, meter=False, flash=0.0, whip=0.0, look=None, glow_k=1.0, **kw):
    """hand: world point of Valera's candle hand (the flame light follows it); gena_k: Gena's flat lights 0..1.
    Post-production (v2, 20.12.2026, engine/post3d.py): camera motion blur → flame glow → bloom → lens streaks → [festive] →
    grade (night / day / a blend) → faint chromatic aberration."""
    flame = (hand[0], hand[1] + FLAME_UP, hand[2] + 0.02) if hand else None
    set_lights(t, flame, gena_k)
    dl = [S.rug_dyn(rug)] + ([S.meter_dyn(t)] if meter else []) + list(dyn)
    prev = PREV[0]

    def ex(big, zb, c2):
        if prev is not None: P.motion_blur(big, zb, c2, R.scaled(prev))
        fl = flames_world(t) + ([flame] if flame else [])
        glow(big, c2, fl, r=34 * (0.8 if glow_k < 1 else 1.0), a=(0.5 if night else 0.25) * glow_k)
        bloom(big, thr=(215 if night else 238) + (20 if glow_k < 1 else 0), k=(0.6 if night else 0.5) * (0.6 if glow_k < 1 else 1.0))
        if night: P.streaks(big, thr=244, k=0.22, tint=(1.0, 0.78, 0.5), length=0.22)
        else: P.streaks(big, thr=240, k=0.3, tint=(0.7, 0.85, 1.0), length=0.35)
        if flash: big[:] = np.clip(big.astype(np.float32) + flash * (255 - big.astype(np.float32)), 0, 255).astype(np.uint8)

    big = KIT.shot(ROOM, cam, t, spr, dyn=dl, warm=0.1 if night else 0.05, sat=1.15, dust=not night, extra=ex, whip=whip, **kw)
    P.grade(big, look if look is not None else ('night' if night else 'day'))
    P.chroma(big, 1.6)
    return big


def hand_cam(cam, pos, right=0.3, up=1.1, toward=0.2):
    """a world point beside the hero as seen from cam: `right` m to screen-right, `toward` m towards the camera"""
    r = np.array(cam.R[0], np.float32); f = np.array(cam.R[2], np.float32); f[1] = 0; f /= np.linalg.norm(f) + 1e-9
    p = np.array((pos[0], up, pos[2]), np.float32) + r * right - f * toward
    return (float(p[0]), up, float(p[2]))


# ------------------------------------------------------------------ shots
def r_hook(t, u):
    """«Свет подорожал?!» — Valera's face lit from below by the candle, push-in"""
    tg = (VP[0], 1.5, VP[2])
    keys = [KV(0.0, (0.3, 1.42, 0.45), tg, 1.75), KV(1.55, (0.2, 1.46, 0.0), tg, 1.3)]
    cam = cine(keys, u, hand=0.012, seed=1)
    hp = hand_cam(cam, VP, 0.2, 1.2, 0.3)
    return shot(cam, t, lambda c2: [valera(t, c2, VP, 'hold', cand=hp, lit=((0.72, 0.68, 0.72), (1, (0.25, 0.16, 0.05))))],
                hand=hp, focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.1), glow_k=0.3)


def r_room(t, u):
    """«Всё! Живём при свечах!» — crane down + orbit over the candlelit room, Valera lifts the candle like a torch"""
    tg = (0.1, 0.95, -1.4)
    keys = [KV(0.0, (1.9, 2.35, 1.4), tg, 3.6), KV(1.97, (-1.0, 1.85, 1.6), tg, 3.3)]
    cam = cine(keys, u, hand=0.006, seed=2)
    hp = hand_cam(cam, VP, 0.42, 1.72, 0.1)
    return shot(cam, t, lambda c2: [valera(t, c2, VP, 'overhead', cand=hp), cat(t)], hand=hp, whip=V.whip_in(u, 0.12))


def r_fridge(t, u):
    """«Холодильник — на балкон!» — Valera points; the camera trucks to the balcony door: the fridge «ЗИЛ» out in the snow"""
    tg0, tg1 = (0.75, 1.15, -1.1), (2.75, 0.95, -1.45)
    keys = [KV(0.0, (0.45, 1.5, 0.55), tg0, 2.4), KV(1.9, (1.1, 1.35, -0.55), tg1, 2.6)]
    cam = cine(keys, u, hand=0.006, seed=3)
    hp = (VP[0] - 0.15, 1.25, VP[2] + 0.2)
    spr = (lambda c2: [valera(t, c2, VP, 'point', cand=None, expr=None)]) if u < 0.85 else []
    return shot(cam, t, spr, hand=hp, whip=V.whip_in(u, 0.12))


def r_tv(t, u):
    """«Телевизор — в шкаф!» — whip to the «стенка»: the TV locked in the open cupboard, «СПИТ ДО ВЕСНЫ»"""
    tg = (-0.75, 0.42, -2.2)
    keys = [KV(0.0, (-0.15, 1.05, -0.55), tg, 1.35), KV(1.25, (-0.5, 0.9, -0.95), tg, 1.0)]
    cam = cine(keys, u, hand=0.006, seed=4)
    return shot(cam, t, [], hand=(-0.55, 0.75, -1.75), whip=V.whip_in(u, 0.16), focus=V.dist(cam, tg), dof=0.25)


def r_salute(t, u):
    """«Двадцать лет в армии!» — low hero angle, slow orbit, candle at his chest"""
    tg = (VP[0], 1.35, VP[2])
    keys = [KV(0.0, (0.95, 0.55, 0.35), tg, 2.3), KV(1.57, (0.45, 0.5, 0.45), tg, 2.15)]
    cam = cine(keys, u, hand=0.006, seed=5)
    hp = hand_cam(cam, VP, 0.34, 1.0, 0.25)
    return shot(cam, t, lambda c2: [valera(t, c2, VP, 'hold', cand=hp)], hand=hp, whip=V.whip_in(u, 0.12))


def r_cat(t, u):
    """«Пещерный прапорщик.» — the cat on the sofa in a scarf, by the floor candle"""
    tg = (S.CATP[0], 0.72, S.CATP[2])
    keys = [KV(0.0, (1.35, 0.95, -0.95), tg, 1.25), KV(1.85, (0.75, 0.88, -1.05), tg, 1.0)]
    cam = cine(keys, u, hand=0.004, seed=6)
    return shot(cam, t, [cat(t, lit=(CATN, (1, (0.3, 0.18, 0.05))))], focus=V.dist(cam, tg), dof=0.45,
                whip=V.whip_in(u, 0.12))


def r_cave(t, u):
    """«Дёшево и сердито.» — over the cat's head: Valera shivering by his candle, like a caveman at a fire"""
    tg = (VP[0], 1.15, VP[2])
    keys = [KV(0.0, (1.3, 1.05, -2.0), tg, 2.2), KV(1.69, (1.15, 1.15, -1.75), tg, 2.0)]
    cam = cine(keys, u, hand=0.005, seed=7)
    hp = hand_cam(cam, VP, 0.22, 1.1, 0.2)
    return shot(cam, t, lambda c2: [valera(t, c2, VP, 'shiver', cand=hp), cat(t)], hand=hp, focus=V.dist(cam, tg), dof=0.25)


def r_meter(t, u):
    """«Почему он крутится?!» — macro on the meter: the disc whizzing, the counter rolling, candle light on it"""
    tg = (S.METER[0] + 0.13, S.METER[1], S.METER[2])
    keys = [KV(0.0, (-1.55, 1.82, 0.25), tg, 0.62), KV(1.2, (-1.72, 1.76, 0.05), tg, 0.42)]
    cam = cine(keys, u, hand=0.008, seed=8)
    hp = (VM[0] + 0.1, 1.45, VM[2] + 0.15)
    return shot(cam, t, [], hand=hp, meter=True, whip=V.whip_in(u, 0.14))


def r_meterv(t, u):
    """«Всё же выключено!» — Valera at the meter, candle up, outraged; the meter beside him whirring"""
    tg = (VM[0] - 0.2, 1.5, VM[2])
    keys = [KV(0.0, (-0.6, 1.55, -1.25), tg, 1.55), KV(1.59, (-0.75, 1.5, -0.95), tg, 1.3)]
    cam = cine(keys, u, hand=0.008, seed=9)
    hp = hand_cam(cam, VM, -0.34, 1.12, 0.2)
    return shot(cam, t, lambda c2: [valera(t, c2, VM, 'hold', cand=hp, lit=(NIGHT, (-1, (0.45, 0.3, 0.1))))], hand=hp, meter=True,
                focus=V.dist(cam, tg), dof=0.25)


def r_cable(t, u):
    """«Так… А это чей провод?» — an insert that follows the orange cable from the tee in the socket up the wall to where it slips
    under the rug; the camera rides in the gap between the «стенка» and the sofa, Valera's candle (off-screen right) lights it"""
    keys = [KV(0.0, (0.0, 0.3, -1.75), (-0.06, 0.24, -2.6), 0.75), KV(1.2, (-0.05, 0.85, -1.85), (0.1, 0.85, -2.6), 0.7),
            KV(2.39, (-0.18, 1.48, -1.62), (0.25, 1.37, -2.58), 1.05)]
    cam = cine(keys, u, hand=0.006, seed=10)
    r, up, f = (np.array(cam.R[i], np.float32) for i in range(3))
    hp = tuple(float(v) for v in np.array(cam.pos, np.float32) + r * 0.28 - up * 0.3 + f * 0.25 - np.array((0, FLAME_UP, 0), np.float32))
    return shot(cam, t, [], hand=hp, whip=V.whip_in(u, 0.12))


def r_twist(t, u):
    """TWIST: he yanks the cable — the rug drops — a hole in the wall, Gena's flat blazing behind it"""
    tg = (0.35, 1.2, -2.2)
    keys = [KV(0.0, (1.85, 1.5, 0.75), tg, 3.0), KV(1.1, (1.6, 1.45, 0.25), tg, 2.7)]
    cam = cine(keys, u, hand=0.01 + (0.02 if 0.15 < u < 0.5 else 0.0), seed=11)
    fall = max(0.0, (u - 0.12) / 0.35)
    gk = 0.0 if u < 0.3 else min(1.0, (u - 0.3) / 0.15) * (0.3 if 0.42 < u < 0.47 else 1.0)
    hp = (S.CABX - 0.05, 1.1, -2.2)
    P = 'strain' if u > 0.08 else 'stand'
    fl = max(0.0, 1 - abs(u - 0.4) / 0.12) * 0.8
    sp = lambda c2: [valera(t, c2, VC, P, lit=(NIGHT, (1, (0.6 * gk, 0.5 * gk, 0.3 * gk)))),
                     cat(t, lit=(tuple(0.72 + 0.3 * gk for _ in range(3)), None))]
    return shot(cam, t, sp, rug=fall, gena_k=gk, night=gk < 0.5, flash=fl, look=mix_look(gk))


def r_gena(t, u):
    """«О, Николаич! Ты чего в темноте сидишь?» — Gena framed by the hole, his flat blazing, push in"""
    tg = (S.GENA[0], 1.5, S.GENA[2])
    keys = [KV(0.0, (0.85, 1.5, 1.0), tg, 3.3), KV(1.55, (1.0, 1.52, 0.25), tg, 2.6)]
    cam = cine(keys, u, hand=0.006, seed=12)
    return shot(cam, t, lambda c2: [gena(t, c2, S.GENA, 'happy', pose=F.VPOSE['shrug']),
                                    cat(t, S.CATG, 'loaf', lit=(DAY, None))],
                rug=1.0, gena_k=1.0, night=False, whip=V.whip_in(u, 0.1))


def r_flat(t, u):
    """(…сидишь?) — wide from the corner of Gena's flat: disco ball, heaters, welding, the hole to Valera's dark flat"""
    tg = (1.0, 1.3, -3.2)
    keys = [KV(0.0, (3.1, 1.55, -5.95), tg, 3.1), KV(1.55, (2.2, 1.45, -6.0), tg, 2.8)]
    cam = cine(keys, u, hand=0.006, seed=13)
    return shot(cam, t, lambda c2: [gena(t, c2, S.GENA, 'happy', pose=F.VPOSE['hips']), cat(t, S.CATG, 'loaf', lit=(DAY, None))],
                rug=1.0, gena_k=1.0, night=False, whip=V.whip_in(u, 0.12))


def r_valera2(t, u):
    """«Гена! Это мой свет!» — reverse: from Gena's flat, over his shoulder, Valera's furious face in the hole"""
    tg = (VH[0], 1.5, VH[2])
    keys = [KV(0.0, (1.85, 1.72, -4.35), tg, 1.9), KV(2.0, (1.7, 1.65, -3.95), tg, 1.55)]
    cam = cine(keys, u, hand=0.008, seed=14)
    P = dict(F.VPOSE['point'])
    return shot(cam, t, lambda c2: [valera(t, c2, VH, P, lit=(DAY, None)), gena(t, c2, S.GENA, 'happy')],
                rug=1.0, gena_k=1.0, night=False, whip=V.whip_in(u, 0.12))


def r_gena2(t, u):
    """«Был твой.» — Gena close in his flat, smug"""
    tg = (S.GENA[0], 1.55, S.GENA[2])
    keys = [KV(0.0, (0.15, 1.55, -4.25), tg, 1.55), KV(1.3, (0.35, 1.55, -4.45), tg, 1.35)]
    cam = cine(keys, u, hand=0.006, seed=15)
    return shot(cam, t, lambda c2: [gena(t, c2, S.GENA, 'squint', pose=F.VPOSE['hips'])], rug=1.0, gena_k=1.0, night=False, focus=V.dist(cam, tg), dof=0.3,
                whip=V.whip_in(u, 0.12))


def r_pilot(t, u):
    """«Хочешь — продам. По старому тарифу.» — insert: the octopus «ПИЛОТ», Valera's orange cable feeding the lot"""
    tg = (1.0, 0.12, -3.0)
    keys = [KV(0.0, (1.75, 0.75, -3.8), tg, 1.0), KV(1.77, (1.5, 0.6, -3.55), tg, 0.8)]
    cam = cine(keys, u, hand=0.006, seed=16)
    return shot(cam, t, [], rug=1.0, gena_k=1.0, night=False, focus=V.dist(cam, tg), dof=0.35, whip=V.whip_in(u, 0.12))


def r_button(t, u):
    """«Я переехал. Тут светло.» — the cat sprawled on Gena's warm heater, to camera"""
    tg = (S.CATG[0], 0.82, S.CATG[2])
    keys = [KV(0.0, (1.85, 1.05, -3.35), tg, 1.0), KV(2.9, (2.15, 0.98, -3.45), tg, 0.82)]
    cam = cine(keys, u, hand=0.004, seed=17)
    return shot(cam, t, [cat(t, S.CATG, 'loaf', lit=(DAY, (-1, (0.2, 0.08, 0.0))))], rug=1.0, gena_k=1.0, night=False,
                focus=V.dist(cam, tg), dof=0.45, whip=V.whip_in(u, 0.12))


SHOT = dict(hook=r_hook, room=r_room, fridge=r_fridge, tv=r_tv, salute=r_salute, cat=r_cat, cave=r_cave, meter=r_meter, meterv=r_meterv,
            cable=r_cable, twist=r_twist, gena=r_gena, flat=r_flat, valera2=r_valera2, gena2=r_gena2, pilot=r_pilot, button=r_button)


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 1, ['СВЕТ', 'ПОДОРОЖАЛ!'], hook_t=(0.06, 2.0), hook_y=150,
              stickers=[(O.sticker('ЗИЛ НА МОРОЗЕ', fg=(160, 220, 255), size=60), T0['fridge'] + 0.7, T0['tv'], 540, 380),
                        (O.sticker('ВЫКЛЮЧЕНО?!', fg=(255, 120, 100), size=66), T0['meter'] + 0.3, T0['cable'], 540, 380),
                        (O.sticker('СТАРЫЙ ТАРИФ', fg=(255, 220, 90), size=62), T0['pilot'] + 0.4, T0['button'], 540, 380)],
              flashes=[TL.TWIST + 0.4], mosaics=[T0['meter'], T0['gena']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
