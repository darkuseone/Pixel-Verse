"""S01E03 «$847 FOR LIGHTS?!» (≈40 s, twist at 58 %: the villain is one of ours — Chad's 39,000 lights run on Ron's outlet).
Main question: who is eating Ron's power bill? Souvenir number: «$847 / 40,000 vs 39,000 lights».
  python3 ep03.py test 1 5 | frames 1 5 | all      then  python3 mix.py <noaudio.mp4> final.mp4"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import math
import numpy as np
import overlays as O
from stage import OUT_W, OUT_H
from scene import sm, lerp
from cam25 import glide, kick
from episode import Episode
from props import ddcast as C, ddkit as K
from timeline import DUR, FPS, VOICE, SLUG, CUTS, NAMES, TWIST, T, E

EPI = Episode('ep03', VOICE, DUR, FPS, colors=K.COL, slug=SLUG, endcard=dict(style='dd', lang='us', promise='TOMORROW: DELIVERED?!'))
FACE = CM.Faces(EPI, dict(
    ron=[(0.0, 'shout'), (T['r2'], 'furious'), (T['r3'], 'system'), (T['t2'], 'smug'), (T['r4'], 'squint'), (T['r5'], 'furious'),
         (T['c1'], 'stunned'), (T['l2'], 'hurt'), (T['r6'], 'scheme'), (T['c2'], 'dead')],
    linda=[(0.0, 'bored'), (T['l2'], 'deadpan')],
    tinsel=[(0.0, 'noir')],
    chad=[(0.0, 'bro')]))
MAILBOX = (408.0, 487.0)
RON = (300.0, 640.0)
CHAD = (900.0, 610.0)
LIN_K = (840.0, 714.0)
SANTA = (700.0, 566.0)
RON_HOUSE = (20.0, 110.0, 540.0, 490.0)
CHAD_HOUSE = (600.0, 60.0, 1280.0, 560.0)
CORD = [(150.0, 452.0), (178.0, 520.0), (300.0, 560.0), (470.0, 566.0), (610.0, 548.0), (720.0, 515.0), (790.0, 468.0)]
CORD2 = [(880.0, 470.0), (990.0, 530.0), (1100.0, 570.0), (1280.0, 585.0)]
BILL = lambda sp, h: C.paper(sp, h, ('JE&G', '$847.00'), col=(250, 250, 244), w=9.0, hgt=7.0)
TIMER = lambda sp, h: C.paper(sp, h, ('TIMER', '12:00'), col=(230, 236, 246), w=6.0, hgt=5.0)


def house_off(big, v, rect, k):
    if k <= 0: return
    x0, y0 = v.opt(rect[0], rect[1]); x1, y1 = v.opt(rect[2], rect[3])
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(OUT_W, int(x1)), min(OUT_H, int(y1))
    if x0 >= x1 or y0 >= y1: return
    reg = big[y0:y1, x0:x1].astype(np.float32)
    dim = (reg * 0.35 + reg.mean(2, keepdims=True) * 0.65) * 0.45 * np.array((0.80, 0.88, 1.20))
    big[y0:y1, x0:x1] = np.clip(reg * (1 - k) + dim * k, 0, 255).astype(np.uint8)


def cord(big, v, pts, t, glow_=0.0):
    P = [v.opt(x, y) for x, y in pts]
    w = max(4, int(1.6 * 3 * v.Z))
    from PIL import Image, ImageDraw
    im = Image.fromarray(big); d = ImageDraw.Draw(im)
    d.line(P, fill=(40, 20, 10), width=w + 4, joint='curve')
    d.line(P, fill=(255, 120, 20), width=w, joint='curve')
    d.line([(x, y - w // 3) for x, y in P], fill=(255, 190, 110), width=max(1, w // 3))
    big[:] = np.array(im)
    if glow_:
        x, y = P[0]
        CM.glow(big, x, y, 120, (255, 160, 60), 0.5 * glow_)


def santa(big, v, deflate, t):
    """Chad's inflatable Santa (2.5 m), output px; deflate 0..1 squashes it onto the lawn"""
    x, y = v.opt(*SANTA)
    s = 3 * v.Z
    h = 130 * s * (1 - 0.82 * deflate); w = 44 * s * (1 + 0.5 * deflate)
    sway = math.sin(t * 2.2) * 6 * (1 - deflate) + deflate * 30
    from PIL import Image, ImageDraw
    im = Image.fromarray(big); d = ImageDraw.Draw(im)
    cx = x + sway
    d.ellipse([cx - w, y - h * 0.62, cx + w, y], fill=(214, 34, 48), outline=(60, 10, 20), width=6)
    d.rectangle([cx - w * 0.9, y - h * 0.34, cx + w * 0.9, y - h * 0.26], fill=(30, 26, 30))
    hr = w * 0.62
    d.ellipse([cx - hr, y - h * 0.62 - hr * 1.6, cx + hr, y - h * 0.62 + hr * 0.2], fill=(250, 210, 180), outline=(60, 10, 20), width=6)
    d.ellipse([cx - hr * 0.95, y - h * 0.62 - hr * 0.6, cx + hr * 0.95, y - h * 0.62 + hr * 0.6], fill=(252, 252, 250))
    d.polygon([(cx - hr, y - h * 0.62 - hr * 1.2), (cx + hr, y - h * 0.62 - hr * 1.2), (cx + hr * 1.4 + sway, y - h * 0.62 - hr * 2.4)],
              fill=(214, 34, 48), outline=(60, 10, 20))
    for ex in (-0.35, 0.35):
        d.ellipse([cx + ex * hr - 6, y - h * 0.62 - hr * 1.0 - 6, cx + ex * hr + 6, y - h * 0.62 - hr * 1.0 + 6], fill=(20, 20, 30))
    big[:] = np.array(im)


def yard(t, cx, cy, Z, acts=(), off_ron=0.0, off_chad=0.0, cords=(), defl=0.0, par=(0, 0), santa_=True, dof_k=10, fx2=None):
    v = K.V('yard', cx, cy, Z)
    def pre(big, _):
        house_off(big, v, RON_HOUSE, off_ron); house_off(big, v, CHAD_HOUSE, off_chad)
        if santa_: santa(big, v, defl, t)
        for pts in cords: cord(big, v, pts, t)
    return K.shot('yard', None, cx, cy, Z, acts=list(acts), pre=pre, fx_=fx2, t=t, dof_k=dof_k, bokeh_=True, par=par), v


def cu(who, fn, t, head, s, base=(0.8, 0.0), name='yard', cx=400.0, cy=330.0, Z=1.4, kick_=(0, 0), flip=False, off_ron=0.0, **kw):
    k, dy = FACE(who, t, base, **kw)
    big, a, v = CM.cu(name, None, fn, t, cx, cy, Z, (head[0], head[1] + dy * 10), s, k, kick=kick_, flip=flip)
    return big


def tinsel_box(t, u, Z=3.4):
    cx, cy = MAILBOX[0] + 10, MAILBOX[1] - 55 + 4 * u
    zz = Z * (1 + 0.012 * u)
    v = K.V('yard', cx, cy, zz)
    k, dy = FACE('tinsel', t, (0.95, 0.0), pad=True, snow_cap=True)
    a = K.A(C.tinsel, MAILBOX[0], MAILBOX[1], K.tinsel_s(v, 'yard') * 2.2, t=t, **k)
    a.near = 0.8
    return K.shot('yard', None, cx, cy, zz, acts=[a], t=t, dof_k=18, bokeh_=True)


# ================================================================== shots
def r_hook(t, u):
    return cu('ron', C.ron, t, (500, 930), 15.5 * (1 + 0.012 * u), (0.9, 0.3), name='kitchen', cx=560, cy=300, prop_n=BILL,
              hand_n=(19.0, 48.0), sweat=2.0, kick_=kick(t, [(0.1, 1.2), (1.6, 0.8)]))


def r_linda(t, u):
    Z = 1.55
    cx = lerp(850.0, 830.0, u / 3.8)
    v = K.V('kitchen', cx, 430.0, Z)
    k, dy = FACE('linda', t, (-0.9, 0.0), hand_n=(9.0, 56.0 + 4 * sm((math.sin(t * 1.3) + 1) / 2)))
    a = K.A(C.linda, LIN_K[0], LIN_K[1] + dy, K.S_of(v, 'kitchen') * 1.05, t=t, flip=True, **k)
    big = K.shot('kitchen', None, cx, 430.0, Z, acts=[a], t=t, dof_k=10, bokeh_=True)
    O.draw_sticker(big, ST_40K, t, T['l1'] + 1.6, CUTS[2], 540, 1290)
    return big


def r_chad39(t, u):
    cx = lerp(300.0, 860.0, glide(u / 2.7))
    k, dy = FACE('ron', t, (0.9, -0.2), hand_n=(30.0, 60.0))
    v = K.V('yard', cx, 380.0, 1.0)
    a = K.A(C.ron, RON[0], RON[1] + dy, K.S_of(v, 'yard') * 1.1, t=t, **k)
    big, v = yard(t, cx, 380.0, 1.0, acts=[a], par=(4 - 8 * u / 2.7, 0))
    O.draw_sticker(big, ST_39K, t, T['r2'] + 1.0, CUTS[3], 540, 1290)
    return big


def r_war(t, u):
    big = tinsel_box(t, u)
    O.draw_sticker(big, ST_WAR, t, T['t1'] + 1.2, CUTS[4], 540, 330)
    return big


def r_timers(t, u):
    big = cu('ron', C.ron, t, (520, 940), 16.5, (0.9, -0.2), cx=320, cy=360, prop_n=TIMER, hand_n=(18.0, 46.0))
    off = sm((t - (E['r3'] - 0.2)) / 0.3)
    if off > 0: K.darken(big, 0.3 * off)
    O.draw_sticker(big, ST_MIDNIGHT, t, T['r3'] + 2.4, CUTS[5], 540, 330)
    return big


def r_oneam(t, u):
    cx = lerp(380.0, 820.0, glide(u / 2.7))
    big, v = yard(t, cx, 380.0, 1.0, off_ron=1.0, par=(4 - 8 * u / 2.7, 0))
    O.draw_sticker(big, ST_ONEAM, t, T['t2'] + 0.2, CUTS[6], 540, 330)
    return big


def r_still(t, u):
    return cu('ron', C.ron, t, (520, 960), 18.0, (0.95, 0.2), cx=700, cy=330, hand_n=(18.0, 40.0), off_ron=1.0)


def outlet(big, v, plugged=1.0):
    x, y = v.opt(*CORD[0])
    s = 3 * v.Z
    big[int(y - 7 * s):int(y + 7 * s), int(x - 5 * s):int(x + 5 * s)] = (236, 232, 220)
    big[int(y - 7 * s):int(y - 6 * s), int(x - 5 * s):int(x + 5 * s)] = (120, 110, 100)
    for dy in (-3.5, 2.5):
        big[int(y + (dy - 1) * s):int(y + (dy + 1) * s), int(x - 2 * s):int(x - 1 * s)] = (40, 40, 40)
        big[int(y + (dy - 1) * s):int(y + (dy + 1) * s), int(x + 1 * s):int(x + 2 * s)] = (40, 40, 40)
    if plugged:
        big[int(y - 6 * s):int(y), int(x - 3 * s):int(x + 3 * s)] = (255, 130, 30)


def r_twist(t, u):
    zz = lerp(1.2, 2.3, glide(min(1.0, u / 1.4)))
    cx = lerp(700.0, 190.0, glide(min(1.0, u / 1.4)))
    cy = lerp(430.0, 480.0, glide(min(1.0, u / 1.4)))
    k, dy = FACE('ron', t, (-0.9, -0.3), hand_n=(18.0, 34.0))
    v = K.V('yard', cx, cy, zz)
    a = K.A(C.ron, 236.0, 560.0 + dy, K.S_of(v, 'yard') * 1.05, t=t, flip=True, **k)
    big, v = yard(t, cx, cy, zz, acts=[a] if u > 1.0 else [], off_ron=1.0, cords=[CORD], par=(6 - 10 * min(1, u / 1.4), 0),
                  fx2=lambda b_, _: outlet(b_, v))
    x, y = v.opt(*CORD[0])
    CM.glow(big, x, y, 160, (255, 170, 70), 0.55 * sm((u - 1.3) / 0.3))
    O.draw_sticker(big, ST_OUTLET, t, T['r5'] + 0.2, CUTS[8], 540, 330)
    return big


def r_share(t, u):
    Z = 1.6
    v = K.V('yard', CHAD[0] - 40, 470.0, Z)
    k, dy = FACE('chad', t, (-0.9, 0.0), wave=True)
    a = K.A(C.chad, CHAD[0], CHAD[1] + dy, K.S_of(v, 'yard') * 1.05, t=t, flip=True, **k)
    big, v = yard(t, CHAD[0] - 40, 470.0, Z, acts=[a], off_ron=1.0, cords=[CORD])
    return big


def r_both(t, u):
    big = cu('linda', C.linda, t, (560, 960), 16.0 * (1 + 0.02 * u), (-0.9, 0.0), cx=300, cy=320, flip=True, hand_n=(9.0, 56.0))
    O.draw_sticker(big, ST_BOTH, t, T['l2'] + 1.0, CUTS[10], 540, 330)
    return big


def r_unplug(t, u):
    pull = sm((t - (T['r6'] + 0.35)) / 0.25)
    if t < T['r6'] + 0.75:
        zz = 2.3
        k, dy = FACE('ron', t, (-0.9, -0.3), hand_n=(lerp(18.0, 26.0, pull), lerp(34.0, 50.0, pull)))
        v = K.V('yard', 190.0, 480.0, zz)
        a = K.A(C.ron, 236.0, 560.0 + dy, K.S_of(v, 'yard') * 1.05, t=t, flip=True, **k)
        pts = CORD if pull < 0.5 else [(p[0] + 40, p[1] + 14) for p in CORD[1:]]
        big, v = yard(t, 190.0, 480.0, zz, acts=[a], off_ron=1.0, cords=[pts], fx2=lambda b_, _: outlet(b_, v, 1 - pull))
        return big
    zz = 1.3
    v = K.V('yard', 760.0, 420.0, zz)
    big, v = yard(t, 760.0, 420.0, zz, off_ron=1.0, off_chad=1.0, defl=sm((t - (T['r6'] + 0.8)) / 1.4))
    O.draw_sticker(big, ST_BUDGET, t, E['r6'] + 0.3, CUTS[11], 540, 330)
    return big


def r_send(t, u):
    big = tinsel_box(t, u, Z=3.8)
    O.draw_sticker(big, ST_SEND, t, T['t3'] + 0.4, CUTS[12], 540, 330)
    return big


def r_hendersons(t, u):
    Z = 1.0
    cx = lerp(820.0, 930.0, u / 3.5)
    v = K.V('yard', cx, 400.0, Z)
    k, dy = FACE('chad', t, (0.9, 0.0), wave=True)
    a = K.A(C.chad, 960.0, 600.0 + dy, K.S_of(v, 'yard') * 1.05, t=t, **k)
    big, v = yard(t, cx, 400.0, Z, acts=[a], off_ron=1.0, off_chad=0.0, cords=[CORD2], defl=0.0)
    return big


ST_40K = K.st('40,000 LIGHTS', fg=(255, 214, 80), size=62)
ST_39K = K.st('CHAD: 39,000', fg=(255, 170, 60), size=62)
ST_WAR = K.st('JE&G: WINNING', fg=(150, 214, 255), size=58)
ST_MIDNIGHT = K.st('OFF AT 12:00', fg=(150, 214, 255), size=60)
ST_ONEAM = K.st('1:00 AM', fg=(255, 214, 80), size=70)
ST_OUTLET = K.st("RON'S OUTLET", fg=(255, 140, 60), size=64)
ST_BOTH = K.st('PAID FOR 2 HOUSES', fg=(255, 150, 190), size=54)
ST_BUDGET = K.st('XMAS BUDGET: -$355', fg=(255, 110, 130), size=54)
ST_SEND = K.st('SEND TO THE CORD GUY', fg=(150, 214, 255), size=50)
R = [r_hook, r_linda, r_chad39, r_war, r_timers, r_oneam, r_still, r_twist, r_share, r_both, r_unplug, r_send, r_hendersons]
assert len(R) == len(CUTS) - 1 == len(NAMES)

SHOW = K.Show(EPI, ['$847 FOR', 'LIGHTS?!'], hook_t=(0.10, 2.6), hook_y=250, hook_size=84, flashes=[TWIST + 1.4, T['r6'] + 0.4],
              mosaics=[TWIST], cap_y={i: 1480 for i in range(len(R))})


def render(t):
    i = max(0, min(len(R) - 1, int(np.searchsorted(CUTS, t, side='right')) - 1))
    big = R[i](t, t - CUTS[i])
    return SHOW.apply(big, t, i)


if __name__ == '__main__':
    EPI.main(render, __file__)
