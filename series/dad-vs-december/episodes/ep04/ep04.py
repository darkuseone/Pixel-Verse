"""S01E04 «DELIVERED?!» (≈44 s, twist at 50 %: bureaucratic recursion — to report a missing package you must upload a photo of
the missing package; Ron draws it, the bot accepts the drawing as proof of delivery). Clue: the box corner in the roof snow from
the first wide shot. Main question: where is the package the app calls «Delivered»? Souvenir number: «'REPRESENTATIVE' x7».
  python3 ep04.py test 1 5 | frames 1 5 | all      then  python3 mix.py <noaudio.mp4> final.mp4"""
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

EPI = Episode('ep04', VOICE, DUR, FPS, colors=K.COL, slug=SLUG, endcard=dict(style='dd', lang='us', promise='TOMORROW: $400 FOR A TOY'))
FACE = CM.Faces(EPI, dict(
    ron=[(0.0, 'shout'), (T['r2'], 'system'), (T['r3'], 'furious'), (T['h2'] + 0.6, 'stunned'), (T['r4'], 'desperate'),
         (T['r5'], 'determined'), (T['h4'] + 1.2, 'stunned'), (T['r6'], 'furious'), (T['r7'] - 0.5, 'dead'), (T['h5'] + 0.3, 'hurt')],
    linda=[(0.0, 'bored')],
    tinsel=[(0.0, 'noir')]))
RON = (450.0, 684.0)
LIN = (196.0, 592.0)
RAIL = (420.0, 402.0)                     # the elf sits on the porch rail, in the garland
ROOFBOX = (500.0, 58.0)                   # the clue: a box corner in the roof snow since morning
PHONE = lambda sp, h: C.phone(sp, h, face_out=True)
HAPPI_BAR = (255, 150, 30)


def roofbox(big, v, fall=None, head=None):
    """the Amazin' box: a corner in the roof snow; fall 0..1 = slides off and drops onto `head` (output px)"""
    s = 3 * v.Z
    bw, bh = 46 * s, 34 * s
    if fall is None or fall <= 0:
        x, y = v.opt(*ROOFBOX)
        x0, y0 = x - bw / 2, y - bh * 0.35
        vis = 0.45
    else:
        x1, y1 = v.opt(ROOFBOX[0], ROOFBOX[1])
        hx, hy = head
        k = min(1.0, fall)
        x0 = lerp(x1, hx, k) - bw / 2
        y0 = lerp(y1 - bh * 0.35, hy - bh * 0.85, k * k)
        vis = 1.0
    from PIL import Image, ImageDraw
    im = Image.fromarray(big); d = ImageDraw.Draw(im)
    h_ = bh * vis
    d.rectangle([x0, y0 + bh - h_, x0 + bw, y0 + bh], fill=(196, 150, 96), outline=(90, 60, 30), width=max(3, int(s)))
    d.rectangle([x0 + bw * 0.42, y0 + bh - h_, x0 + bw * 0.58, y0 + bh], fill=(220, 190, 130))
    if vis > 0.9:
        d.arc([x0 + bw * 0.2, y0 + bh * 0.55, x0 + bw * 0.8, y0 + bh * 0.85], 20, 160, fill=(30, 30, 40), width=max(3, int(s * 0.8)))
    d.rectangle([x0 - 4, y0 + bh - h_ - 6, x0 + bw + 4, y0 + bh - h_ + 4], fill=(245, 248, 252))      # snow cap on the box
    big[:] = np.array(im)


def cu(who, fn, t, head, s, base=(0.8, 0.0), cx=400.0, cy=330.0, Z=1.4, kick_=(0, 0), flip=False, **kw):
    k, dy = FACE(who, t, base, **kw)
    big, a, v = CM.cu('porch', None, fn, t, cx, cy, Z, (head[0], head[1] + dy * 10), s, k, kick=kick_, flip=flip)
    return big


def tinsel_rail(t, u, Z=3.0):
    cx, cy = RAIL[0] + 10, RAIL[1] - 60 + 4 * u
    zz = Z * (1 + 0.012 * u)
    v = K.V('porch', cx, cy, zz)
    k, dy = FACE('tinsel', t, (0.95, 0.0), pad=True, snow_cap=True)
    a = K.A(C.tinsel, RAIL[0], RAIL[1], K.tinsel_s(v, 'porch') * 1.5, t=t, **k)
    a.near = 0.8
    return K.shot('porch', None, cx, cy, zz, acts=[a], t=t, dof_k=18, bokeh_=True)


def ron_act(v, t, x=RON[0], s_k=1.0, flip=True, **kw):
    k, dy = FACE('ron', t, (-0.8, 0.0), **kw)
    return K.A(C.ron, x, RON[1] + dy, K.S_of(v, 'porch') * s_k, t=t, flip=flip, **k)


def elf_small(v, t):
    a = K.A(C.tinsel, RAIL[0], RAIL[1], K.tinsel_s(v, 'porch'), t=t, expr='noir', look=(0.6, 0.0))
    return a


def chat(t, rows, stamp=None, t_stamp=None, extra=None):
    img = K.app_screen(t, "AMAZIN'  •  HAPPI :)", rows, bar=HAPPI_BAR)
    if extra: extra(img)
    if stamp and t >= t_stamp:                     # the stamp lands ON the drawing
        from PIL import Image
        k = min(1.0, (t - t_stamp) / 0.12); sc = 1.0 + 0.6 * (1 - k)
        st_ = Image.fromarray(O.sticker(stamp, fg=(255, 70, 90), size=int(44 * sc))).rotate(-9, expand=True, resample=Image.NEAREST)
        base = Image.fromarray(img)
        if st_.width > base.width: st_ = st_.resize((base.width, int(st_.height * base.width / st_.width)), Image.NEAREST)
        base.alpha_composite(st_, ((base.width - st_.width) // 2, int(base.height * 0.73)))
        img = np.array(base)
    return img


# ================================================================== shots
def r_hook(t, u):
    return cu('ron', C.ron, t, (520, 960), 15.0 * (1 + 0.015 * u), (0.9, 0.3), cx=520, cy=330, prop_n=PHONE, hand_n=(19.0, 46.0),
              sweat=1.5, kick_=kick(t, [(0.1, 1.2), (1.7, 0.8)]))


def r_linda(t, u):
    Z = lerp(0.95, 1.0, glide(u / 3.2))
    cx = 335.0
    v = K.V('porch', cx, 345.0, Z)
    k, dy = FACE('linda', t, (0.9, 0.0), hand_n=(9.0, 50.0))
    lin = K.A(C.linda, LIN[0] + 25, LIN[1] + dy, K.S_of(v, 'porch') * 0.96, t=t, **k)
    ron = ron_act(v, t, x=445.0, prop_n=C.phone, hand_n=(18.0, 46.0))
    big = K.shot('porch', None, cx, 345.0, Z, acts=[lin, elf_small(v, t), ron], pre=lambda b, _: roofbox(b, v), t=t, dof_k=8, bokeh_=True)
    return big


def r_system(t, u):
    return cu('ron', C.ron, t, (560, 940), 16.0 * (1 + 0.015 * u), (0.7, 0.4), cx=560, cy=330, prop_n=C.phone, hand_n=(20.0, 44.0))


def r_happi(t, u):
    rows = [(CUTS[3] + 0.05, '< Hi! I\'m HAPPI :)', None, 13), (T['h1'] + 1.0, '< Your package was DELIVERED!', None, 13),
            (T['h1'] + 1.5, '#DELIVERED', (30, 170, 80), 30)]
    return K.insert('porch', chat(t, rows), t, u, y=300, k=0.9, cx=820, cy=300, Z=1.4, zoom=0.03)


def r_human(t, u):
    return cu('ron', C.ron, t, (540, 930), 17.0, (0.8, 0.5), cx=540, cy=330, prop_n=C.phone, hand_n=(22.0, 40.0), sweat=2.0,
              kick_=kick(t, [(T['r3'] + 1.0, 1.4)]))


def r_hueman(t, u):
    rows = [(CUTS[5], '> I WANT A HUMAN', None, 13),
            (T['h2'] + 0.1, '< I heard: "Hue-man."', None, 13), (T['h2'] + 1.3, '< Did you mean: BUY IT AGAIN?', None, 13),
            (T['h2'] + 1.8, '#BUY AGAIN $64.99', (230, 120, 20), 26)]
    big = K.insert('porch', chat(t, rows), t, u + 1.0, y=300, k=0.9, cx=820, cy=300, Z=1.4, zoom=0.03)
    return big


def r_noted(t, u):
    big = tinsel_rail(t, u)
    O.draw_sticker(big, ST_SEVEN, t, T['t1'] + 1.4, CUTS[7], 540, 1290)
    return big


def r_twist(t, u):
    rows = [(0.0, '> HUMAN. NOW!!!', None, 13),
            (TWIST + 0.1, '< To report a MISSING package,', None, 13), (T['h3'] + 1.2, '< upload a PHOTO of the package.', None, 13),
            (T['h3'] + 1.7, '#[ UPLOAD PHOTO ]', (40, 110, 230), 26)]
    big = K.insert('porch', chat(t, rows), t, u + 1.0, y=300, k=0.9, cx=820, cy=300, Z=1.4, zoom=0.04)
    O.draw_sticker(big, ST_WHAT, t, T['h3'] + 1.75, CUTS[8], 540, 1300)
    return big


def r_missing(t, u):
    return cu('ron', C.ron, t, (540, 960), 16.0 * (1 + 0.04 * u), (0.9, 0.2), cx=420, cy=330, prop_n=C.phone, hand_n=(20.0, 46.0),
              sweat=2.5, tears=0.4, kick_=kick(t, [(T['r4'] + 1.4, 1.0)]))


def r_draw(t, u):
    Z = 1.35
    cx, cy = 540.0, 500.0 + 6 * u
    v = K.V('porch', cx, cy, Z)
    snap = E['r5'] + 0.35
    ron = ron_act(v, t, x=470.0, crouch=1.0, prop_n=C.napkin if t < snap - 0.6 else C.phone, hand_n=(16.0, 40.0), flip=False)
    big = K.shot('porch', None, cx, cy, Z, acts=[ron], t=t, dof_k=10, bokeh_=True)
    if snap <= t < snap + 0.2:
        CM.glow(big, 600, 1000, 700, (255, 255, 255), 0.9 * (1 - (t - snap) / 0.2))
    O.draw_sticker(big, ST_ART, t, T['r5'] + 0.6, snap - 0.2, 540, 1290)
    return big


def drawing(img):
    """Ron's napkin drawing pasted into the chat as a photo"""
    from PIL import Image, ImageDraw
    h, w = img.shape[:2]
    if img[int(h * 0.7), w // 2, 3] == 0: return
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = w * 0.33, h * 0.66, w * 0.67, h * 0.88
    d.rectangle([x0, y0, x1, y1], fill=(252, 250, 242), outline=(180, 180, 170), width=6)
    bx = [(x0 + 50, y0 + 90), (x1 - 90, y0 + 84), (x1 - 86, y1 - 50), (x0 + 54, y1 - 44)]
    d.line(bx + [bx[0]], fill=(30, 40, 140), width=12)
    d.line([bx[0], (bx[0][0] + 44, bx[0][1] - 50), (bx[1][0] + 46, bx[1][1] - 54), bx[1]], fill=(30, 40, 140), width=12)
    d.line([(bx[1][0] + 46, bx[1][1] - 54), (bx[2][0] + 40, bx[2][1] - 60), bx[2]], fill=(30, 40, 140), width=12)
    d.arc([x0 + 90, y1 - 130, x1 - 130, y1 - 70], 20, 160, fill=(30, 40, 140), width=10)
    img[:] = np.array(im)


def r_found(t, u):
    rows = [(0.0, '> [photo]', None, 13), (T['h4'] + 0.05, '< Thanks! Package FOUND:', None, 13),
            (T['h4'] + 1.3, '< on your porch!', None, 13)]
    img = chat(t, rows, stamp='CASE CLOSED', t_stamp=T['h4'] + 2.2, extra=drawing)
    return K.insert('porch', img, t, u + 1.0, y=200, k=0.9, cx=820, cy=200, Z=1.4, zoom=0.04)


def r_drawing(t, u):
    return cu('ron', C.ron, t, (540, 930), 17.5, (0.9, 0.4), cx=520, cy=330, prop_n=C.phone, hand_n=(22.0, 42.0), sweat=2.0,
              kick_=kick(t, [(T['r6'] + 0.25, 1.6)]))


def r_send(t, u):
    big = tinsel_rail(t, u, Z=3.5)
    O.draw_sticker(big, ST_SCORE, t, T['t2'] + 0.5, CUTS[13], 540, 1290)
    return big


def r_box(t, u):
    Z = 1.05
    cx, cy = 430.0, 400.0
    v = K.V('porch', cx, cy, Z)
    t_fall = T['r7'] - 0.95
    ron = ron_act(v, t, x=440.0, prop_n=C.phone, hand_n=(18.0, 46.0))
    fall = (t - t_fall) / 0.45
    def fx(big, _):
        if fall > 0:
            hx, hy = K.aout(ron, v, 'head')
            roofbox(big, v, fall=fall, head=(hx, hy - 60))
            import atmos as AT
            AT.sparks(big, hx, hy - 120, t, t_fall + 0.45, n=22, col=(245, 248, 255))
        else:
            roofbox(big, v)
        if t > T['h5'] - 0.05:
            px, py = K.aout(ron, v, 'phone')
            CM.glow(big, px, py, 120, (255, 190, 90), 0.45)
    kk = kick(t, [(t_fall + 0.45, 1.6)])
    big = K.shot('porch', None, cx, cy, Z, acts=[elf_small(v, t), ron], fx_=fx, t=t, dof_k=8, bokeh_=True, kick=kk)
    O.draw_sticker(big, ST_BUDGET, t, T['h5'] + 0.3, DUR, 540, 330)
    return big


ST_SEVEN = K.st('"REPRESENTATIVE" x7', fg=(255, 214, 80), size=52)
ST_WHAT = K.st('PHOTO OF WHAT?!', fg=(255, 110, 130), size=62)
ST_ART = K.st('EXHIBIT A', fg=(150, 214, 255), size=60)
ST_SCORE = K.st('ROBOT 1 : DAD 0', fg=(255, 214, 80), size=58)
ST_BUDGET = K.st('XMAS BUDGET: -$415', fg=(255, 110, 130), size=54)
R = [r_hook, r_linda, r_system, r_happi, r_human, r_hueman, r_noted, r_twist, r_missing, r_draw, r_found, r_drawing, r_send, r_box]
assert len(R) == len(CUTS) - 1 == len(NAMES)

SHOW = K.Show(EPI, ['DELIVERED?!'], hook_t=(0.10, 2.6), hook_y=250, hook_size=80, flashes=[T['h3'] + 1.7], mosaics=[TWIST],
              cap_y={i: 1480 for i in range(len(R))})


def render(t):
    i = max(0, min(len(R) - 1, int(np.searchsorted(CUTS, t, side='right')) - 1))
    big = R[i](t, t - CUTS[i])
    return SHOW.apply(big, t, i)


if __name__ == '__main__':
    EPI.main(render, __file__)
