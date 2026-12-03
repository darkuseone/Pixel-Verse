"""«Валера и кот» S03 «До Нового года» — winter props in the S01 folk-rig style (scene layers, unit coords H(x, h) = (1000+x, 1000-h),
anchor = ground point, +x = facing). Real scale (CLAUDE.md §5, 12.11.2026): Valera is 25 units tall, so
  zhiguli  ~60 u long, ~20.5 u tall (a «копейка» is 4.1 m x 1.44 m next to a 1.75 m man);
  grader   ~118 u long, ~44 u tall (8.3 m x 3.1 m);
  snow mound over a car ~66 u x 26 u.
Functions draw onto stage.Chars (CH) through a cam (view.cam(wx, wy, unit, flip))."""
import math
import numpy as np
from scene import Layer
from props.folk import H, cap, ell, dot, poly, outline

SNOW = ((238, 244, 255), (255, 255, 255), (186, 204, 236))
GLASS = ((88, 118, 150), (150, 184, 210), (60, 84, 112))
CHROME = ((196, 200, 208), (240, 242, 246), (130, 136, 148))
TYRE = (34, 32, 34)
HAT = ((250, 128, 30), (255, 170, 70), (200, 90, 20))           # Gena's orange hard hat (folkgena GP)


def _tones(c, k_hi=1.18, k_sh=0.72):
    return c, tuple(min(255, int(v * k_hi)) for v in c), tuple(int(v * k_sh) for v in c)


def wheel(L, cx, cy, r, spin=0.0, snow=0.0):
    ell(L, (cx, cy), r, r, TYRE)
    ell(L, (cx, cy), r * 0.56, r * 0.56, CHROME[0], 0, CHROME[1], CHROME[2])
    for k in range(4):
        a = spin + k * math.pi / 2
        cap(L, (cx, cy), (cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.5), 0.18, 0.18, CHROME[2])
    dot(L, (cx, cy), (60, 60, 66), r * 0.16)
    if snow > 0:
        ell(L, (cx, cy - r * 0.55), r * 1.05, r * 0.35 * snow, SNOW[0], 0, SNOW[1], None)


def zhiguli(CH, cam, col=(70, 150, 96), t=0.0, spin=0.0, helmet=False, driver=None, roof_snow=0.0, wheel_snow=0.0, bounce=0.0,
            lights=False):
    """boxy Soviet «копейка», side view facing +x. driver: None | callable(L, head_center) drawn behind the side glass.
    helmet: Gena's orange hard hat on the rear parcel shelf (the clue in E01)."""
    L = Layer(cam)
    c, hi, sh = _tones(col)
    b = bounce * math.sin(t * 30) * 0.25
    def P(x, h): return H(x, h + b)
    # body lower box
    body = [P(-30, 4.0), P(30.5, 4.0), P(31.5, 7.5), P(31.0, 10.6), P(19.0, 11.4), P(-25.0, 11.6), P(-30.6, 10.8), P(-31.4, 6.8)]
    poly(L, body, c)
    poly(L, [P(-30, 9.0), P(31, 9.0), P(31, 10.6), P(19, 11.4), P(-25, 11.6), P(-30.6, 10.8)], hi)     # top highlight band
    poly(L, [P(-30, 4.0), P(30.5, 4.0), P(31.2, 6.0), P(-31.2, 6.0)], sh)                             # sill shadow
    # cabin + glass
    poly(L, [P(-19.0, 11.4), P(13.0, 11.4), P(6.0, 19.6), P(-14.0, 19.6)], c)
    cap(L, P(-14.0, 19.6), P(6.0, 19.6), 0.6, 0.6, hi)
    win_r = [P(-17.2, 12.2), P(-5.2, 12.2), P(-5.2, 18.6), P(-13.4, 18.6)]
    win_f = [P(-3.6, 12.2), P(10.4, 12.2), P(5.4, 18.6), P(-3.6, 18.6)]
    for w in (win_r, win_f): poly(L, w, GLASS[0])
    for k in range(3):                                                                                 # glass glints
        cap(L, P(-14.5 + k * 1.4, 13.0), P(-12.5 + k * 1.4, 17.5), 0.18, 0.18, GLASS[1])
        cap(L, P(1.0 + k * 1.4, 13.0), P(3.0 + k * 1.4, 17.5), 0.18, 0.18, GLASS[1])
    if helmet:                                                                                          # hard hat on the parcel shelf
        ell(L, P(-15.2, 13.7), 2.2, 1.6, HAT[0], 0, HAT[1], HAT[2])
        cap(L, P(-17.8, 12.6), P(-12.6, 12.6), 0.5, 0.5, HAT[0])
    if driver: driver(L, P(2.0, 16.2))
    # trim, doors, handles, lights, bumpers
    cap(L, P(-30.0, 8.4), P(31.0, 8.4), 0.22, 0.22, CHROME[0])
    for x in (-4.4, 11.6): cap(L, P(x, 4.6), P(x, 11.3), 0.16, 0.16, sh)
    for x in (-8.0, 7.8): cap(L, P(x, 10.0), P(x + 1.8, 10.0), 0.22, 0.22, CHROME[1])
    cap(L, P(30.2, 4.6), P(33.0, 4.6), 0.9, 0.9, CHROME[0], CHROME[1], CHROME[2])
    cap(L, P(-31.8, 4.6), P(-29.4, 4.6), 0.9, 0.9, CHROME[0], CHROME[1], CHROME[2])
    ell(L, P(31.0, 9.0), 0.9, 1.1, (255, 246, 200) if lights else (230, 226, 200))
    poly(L, [P(-31.2, 7.4), P(-30.0, 7.4), P(-30.0, 10.2), P(-31.0, 10.2)], (210, 40, 40))
    # wheels in arches
    for x in (-18.5, 19.5):
        ell(L, P(x, 5.4), 4.6, 4.0, sh)
        wheel(L, P(x, 3.6)[0], P(x, 3.6)[1], 3.6, spin, wheel_snow)
    if roof_snow > 0:
        ell(L, P(-4.0, 19.9), 10.5, 1.3 * roof_snow, SNOW[0], 0, SNOW[1], SNOW[2])
        ell(L, P(24.0, 11.6), 6.5, 0.9 * roof_snow, SNOW[0], 0, SNOW[1], None)
        ell(L, P(-27.0, 11.8), 3.5, 0.8 * roof_snow, SNOW[0], 0, SNOW[1], None)
    outline(L)
    CH.add(L)


def mound(CH, cam, dig=0.0, seed=1, peek=None, tint=None):
    """a car buried under snow: a long soft dune. dig 0..1 — dug out from the rear (left, -x) towards the front;
    at dig=1 only the drifts around the wheels are left (draw the car BEFORE the mound). peek: (col) a patch of bare paint
    brushed off at the top front (the cat's spot: blue under its paws)."""
    L = Layer(cam)
    s0, s1, s2 = SNOW if tint is None else tuple(tuple(int(v * m) for v, m in zip(c, tint)) for c in SNOW)
    rng = np.random.default_rng(seed)
    k = 1.0 - dig
    cut = -34.0 + 72.0 * dig                                                                           # snow left only at x > cut
    bumps = [(-25, 7.5, 9, 5.5), (-7, 14.5, 12, 6.5), (7, 14.5, 10, 6.5), (24, 7.5, 9, 5.5), (0, 5.5, 33, 6.5)]
    for i, (x, h, rx, ry) in enumerate(bumps):
        x += rng.uniform(-1.5, 1.5)
        if x + rx < cut: continue
        lo = max(x - rx, cut); hi_ = x + rx
        cx = (lo + hi_) / 2; r = (hi_ - lo) / 2
        if r < 1.0: continue
        ell(L, H(cx, h * (0.35 + 0.65 * k) if x + rx > cut + 6 else h * 0.5), r, ry * (0.4 + 0.6 * k), s0, 0, s1, s2)
    for x in (-18.5, 19.5):                                                                           # drifts at the wheels stay
        ell(L, H(x, 1.6), 7.5, 3.0, s0, 0, s1, s2)
    ell(L, H(0, 0.8), 36, 2.4, s0, 0, s1, None)
    if peek is not None and dig < 0.2:
        c, hi, sh = _tones(peek)
        ell(L, H(2, 20.6), 6.0, 1.4, c, 0, hi, sh)
    outline(L, (120, 134, 170))
    CH.add(L)


def heart_spade(L, hand, ang=-1.2, k=1.0):
    """a child's pink plastic spade with a heart-shaped blade (Valera's «сапёрная»)"""
    hx, hy = hand
    dx, dy = math.cos(ang), math.sin(ang)
    tip = (hx + dx * 6.5 * k, hy + dy * 6.5 * k)
    cap(L, (hx - dx * 1.2, hy - dy * 1.2), tip, 0.42 * k, 0.38 * k, (250, 130, 190), (255, 180, 220), (210, 90, 150))
    nx, ny = -dy, dx
    c = (tip[0] + dx * 1.6 * k, tip[1] + dy * 1.6 * k)
    for s in (-1, 1):
        ell(L, (c[0] + nx * s * 1.05 * k - dx * 0.4 * k, c[1] + ny * s * 1.05 * k - dy * 0.4 * k), 1.35 * k, 1.35 * k,
            (255, 110, 170), 0, (255, 170, 210), (210, 70, 130))
    poly(L, [(c[0] + nx * 2.3 * k - dx * 0.2 * k, c[1] + ny * 2.3 * k - dy * 0.2 * k),
             (c[0] - nx * 2.3 * k - dx * 0.2 * k, c[1] - ny * 2.3 * k - dy * 0.2 * k),
             (c[0] + dx * 2.6 * k, c[1] + dy * 2.6 * k)], (255, 110, 170))
    dot(L, (c[0] + nx * 0.9 * k - dx * 0.6 * k, c[1] + ny * 0.9 * k - dy * 0.6 * k), (255, 230, 240), 0.35 * k)


def grader(CH, cam, t=0.0, spin=0.0, blade_snow=1.0, beacon=True):
    """yellow road grader, side view facing +x: long frame, cab at the rear, front blade-plough with a snow wave"""
    L = Layer(cam)
    Y = ((244, 186, 36), (255, 220, 90), (196, 136, 20))
    D = ((60, 58, 62), (90, 88, 94), (40, 38, 42))
    for x in (-46, -30, 44):                                                                           # 6 big tyres (3 visible)
        ell(L, H(x, 6.5), 7.0, 7.0, TYRE)
        ell(L, H(x, 6.5), 3.6, 3.6, Y[2], 0, Y[1], None)
        for k in range(5):
            a = spin + k * 1.2566
            cap(L, H(x + math.cos(a) * 5.4, 6.5 + math.sin(a) * 5.4), H(x + math.cos(a) * 6.8, 6.5 + math.sin(a) * 6.8), 0.6, 0.6, (60, 58, 60))
    poly(L, [H(-56, 10), H(-20, 10), H(-20, 22), H(-56, 22)], Y[0])                                    # engine block
    cap(L, H(-56, 21.5), H(-20, 21.5), 0.8, 0.8, Y[1])
    for k in range(5): cap(L, H(-53 + k * 6, 13), H(-53 + k * 6, 19), 0.3, 0.3, Y[2])
    poly(L, [H(-22, 22), H(-4, 22), H(-4, 42), H(-22, 42)], Y[0])                                     # cab
    poly(L, [H(-19.5, 26), H(-6.5, 26), H(-6.5, 39.5), H(-19.5, 39.5)], GLASS[0])
    cap(L, H(-17, 28), H(-14, 38), 0.35, 0.35, GLASS[1])
    ell(L, H(-11.5, 31), 2.1, 2.3, (236, 186, 150), 0, None, (200, 140, 110))                          # driver: just a head in a hat
    ell(L, H(-11.5, 33.2), 2.3, 1.2, (60, 60, 70))
    cap(L, H(-23, 42.6), H(-3, 42.6), 0.9, 0.9, Y[2])
    if beacon:
        on = int(t * 5) % 2 == 0
        ell(L, H(-13, 44.4), 1.6, 1.2, (255, 150, 30) if on else (180, 90, 20), 0, (255, 220, 120) if on else None, None)
    poly(L, [H(-4, 18), H(50, 18), H(50, 22), H(-4, 22)], Y[0])                                       # long arched frame
    cap(L, H(-4, 21.6), H(50, 21.6), 0.6, 0.6, Y[1])
    poly(L, [H(40, 10), H(52, 10), H(52, 20), H(40, 20)], Y[0])                                       # front axle housing
    cap(L, H(14, 18), H(16, 6), 0.7, 0.7, D[0])                                                       # blade arms
    poly(L, [H(4, 0.4), H(24, 0.4), H(26, 9.5), H(6, 9.5)], D[0])                                     # blade (mouldboard)
    cap(L, H(5, 9.5), H(26, 9.5), 0.5, 0.5, D[1])
    poly(L, [H(52, 2), H(62, 2), H(64, 14), H(54, 14)], D[0])                                         # front plough
    cap(L, H(62, 2), H(64, 14), 0.5, 0.5, D[1])
    if blade_snow > 0:                                                                                 # snow wave rolling ahead
        for i, (x, h, r) in enumerate(((66, 6, 5.5), (72, 4, 4), (60, 15, 4), (24, 8, 6), (30, 5, 4.5))):
            j = 0.6 * math.sin(t * 12 + i)
            ell(L, H(x + j, h), r * blade_snow, r * 0.8 * blade_snow, SNOW[0], 0, SNOW[1], SNOW[2])
    outline(L)
    CH.add(L)


def snow_wall(CH, cam, h=1.0, w=78.0, seed=3):
    """the berm the grader leaves: a rough wall of packed snow, h 0..1 of ~44 u (two Valeras)"""
    L = Layer(cam)
    rng = np.random.default_rng(seed)
    top = 44.0 * h
    poly(L, [H(-w / 2, 0), H(w / 2, 0), H(w / 2 - 6, top * 0.8), H(w / 4, top), H(-w / 4, top * 0.95), H(-w / 2 + 5, top * 0.75)], SNOW[0])
    for i in range(14):
        x = rng.uniform(-w / 2 + 4, w / 2 - 4); y = rng.uniform(4, max(5, top - 3))
        ell(L, H(x, y), rng.uniform(4, 9), rng.uniform(3, 6), SNOW[0], 0, SNOW[1], SNOW[2])
    for i in range(6):
        x = rng.uniform(-w / 2 + 6, w / 2 - 6)
        ell(L, H(x, top * rng.uniform(0.85, 1.0)), rng.uniform(5, 9), 3.0, SNOW[1], 0, (255, 255, 255), None)
    for i in range(10):                                                                                # grey road grit in the berm
        dot(L, H(rng.uniform(-w / 2 + 3, w / 2 - 3), rng.uniform(2, max(2.5, top * 0.6))), (150, 150, 160), 0.5)
    outline(L, (120, 134, 170))
    CH.add(L)


def snow_cap(L, c, rx, ry=None):
    """a snow cap on a head / bench (unit coords centre)"""
    ell(L, c, rx, ry or rx * 0.45, SNOW[0], 0, SNOW[1], SNOW[2])


def spray(big, v, t, src, t0, n=26, power=1.0, seed=5, dirx=1.0):
    """snow thrown up by a spade / wheels: white pixel clumps flying in arcs from src (world px), in frame px"""
    rng = np.random.default_rng(seed + int(t * 8))
    from props import bytfx as B
    for i in range(n):
        ph = ((t - t0) * 1.6 + i / n) % 1.0
        vx = (rng.uniform(0.4, 1.0) * dirx) * 90 * power; vy = -rng.uniform(80, 160) * power
        wx = src[0] + vx * ph; wy = src[1] + vy * ph + 220 * ph * ph * power
        ox, oy = v.opt(wx, wy)
        s = int(max(3, (8 + 10 * (1 - ph)) * v.Z))
        x0, y0 = int(ox), int(oy)
        if 0 <= x0 < big.shape[1] - s and 0 <= y0 < big.shape[0] - s:
            reg = big[y0:y0 + s, x0:x0 + s]
            reg[:] = (reg * 0.15 + np.array((250, 252, 255)) * 0.85).astype(np.uint8)
