"""«Валера и кот» S03 — festive atmosphere layer (owner 29.11.2026: «ярче, цветастее, больше деталей, атмосферы, красоты»).
  twinkle(big, v, world, t)   garland bulbs painted in the AI background blink one by one (mask found once per world)
  festive(big, t, ...)        final pass: colour bokeh of out-of-focus garlands at the frame edges, warm motes, juicy grade
  fir(L, base, h, w, ...)     a fir tree (tiers + snow), sawn pieces, bald «три ветки» tree
  saw(L, hand, ang, t)        a hand saw (ножовка)
  puffer(CH, cam, t, col)     Tamara's winter puffer + knitted hat with a pompom over F.tamara
All in the S01 folk-rig style (scene layers, unit coords H(x, h))."""
import math
import numpy as np
import atmos as A
from scene import Layer
from props.folk import H, cap, ell, dot, poly, outline

GARLAND = ((255, 70, 80), (70, 230, 120), (255, 210, 70), (90, 170, 255), (255, 120, 220))
_MASK = {}


def _bulbs(world):
    """bright saturated pixels of the background = garland bulbs (and lit signs); labelled into blobs"""
    k = id(world)
    if k in _MASK: return _MASK[k]
    f = world.astype(np.int32)
    mx, mn = f.max(2), f.min(2)
    m = (mx > 200) & (mx - mn > 110)
    ys, xs = np.nonzero(m)
    blobs = {}
    for y, x in zip(ys, xs):
        blobs.setdefault((y // 6, x // 6), []).append((y, x))
    _MASK[k] = list(blobs.values())
    return _MASK[k]


def twinkle(big, v, world, t, rate=2.2, dim=0.35):
    """every bulb-blob dims on its own phase (a chasing garland); drawn in frame px through the view"""
    for i, pts in enumerate(_bulbs(world)):
        ph = (t * rate + (i * 0.618) % 1.0) % 1.0
        if ph > 0.3: continue
        for (y, x) in pts[:12]:
            ox, oy = v.opt(x + 0.5, y + 0.5)
            s = max(1, int(v.Z * 3))
            x0, y0 = int(ox) - s // 2, int(oy) - s // 2
            if 0 <= x0 < big.shape[1] - s and 0 <= y0 < big.shape[0] - s:
                big[y0:y0 + s, x0:x0 + s] = (big[y0:y0 + s, x0:x0 + s] * dim).astype(np.uint8)


def festive(big, t, bokeh=10, motes=26, sat=1.28, con=1.08, warm=0.12, seed=3, box=None):
    """final festive pass: out-of-focus garland bokeh near the frame edges + warm floating motes + juicy grade"""
    if bokeh:
        h, w = big.shape[:2]
        A.bokeh(big, t, n=bokeh, cols=GARLAND, box=box or (0, int(h * 0.55), w, h), seed=seed, r=(22, 54), a=0.28)
    if motes: A.motes(big, t, n=motes, col=(255, 228, 170), seed=seed + 1, px=5, a=0.7)
    A.juice(big, sat=sat, con=con, warm=warm)
    return big


SPRUCE = ((40, 120, 70), (70, 160, 96), (24, 84, 52))
SNOW = ((238, 244, 255), (255, 255, 255), (186, 204, 236))
WOOD = ((150, 100, 60), (190, 140, 90), (110, 70, 40))


def fir(L, base, h=20.0, w=11.0, tiers=5, snow=1.0, cut_top=None, bald=False, seed=1, k=1.0):
    """a fir standing on `base` (unit coords of the trunk foot); cut_top: draw only the tiers above that height (sawn piece);
    bald: the sad «three branches» tree from the hook"""
    bx, by = base
    rng = np.random.default_rng(seed)
    cap(L, (bx, by), (bx, by - h * 0.25 * k), 0.7 * k, 0.6 * k, WOOD[0], WOOD[1], WOOD[2])
    if bald:
        cap(L, (bx, by - h * 0.2 * k), (bx, by - h * k), 0.45 * k, 0.2 * k, WOOD[0], WOOD[1], WOOD[2])
        for (hh, side, ln) in ((0.45, -1, 4.2), (0.62, 1, 3.4), (0.8, -1, 2.4)):
            y = by - h * hh * k
            cap(L, (bx, y), (bx + side * ln * k, y + 0.9 * k), 0.3 * k, 0.16 * k, WOOD[2])
            for j in range(5):
                x = bx + side * ln * k * (0.25 + 0.17 * j)
                cap(L, (x, y + 0.4 * k), (x - side * 0.4 * k, y + 1.4 * k), 0.22 * k, 0.1 * k, SPRUCE[j % 2])
        dot(L, (bx, by - h * k - 0.2 * k), SPRUCE[1], 0.5 * k)
        return
    for i in range(tiers):
        u0 = 0.2 + 0.8 * i / tiers
        u1 = 0.2 + 0.8 * (i + 1.35) / tiers
        if cut_top is not None and u1 < cut_top: continue
        yb = by - h * u0 * k; yt = by - min(1.0, u1) * h * k
        ww = w * (1 - u0 * 0.85) * k
        poly(L, [(bx - ww, yb), (bx + ww, yb), (bx + ww * 0.15, yt), (bx - ww * 0.15, yt)], SPRUCE[0])
        poly(L, [(bx - ww, yb), (bx - ww * 0.35, yb), (bx - ww * 0.05, yt), (bx - ww * 0.15, yt)], SPRUCE[2])
        for j in range(5):                                                       # needle tufts on the tier edge
            x = bx - ww + 2 * ww * (j + 0.5) / 5
            cap(L, (x, yb), (x + rng.uniform(-0.4, 0.4) * k, yb + 0.9 * k), 0.35 * k, 0.15 * k, SPRUCE[1])
        if snow > 0:
            ell(L, (bx + ww * 0.15, yb - 0.3 * k), ww * 0.55, 0.5 * k * snow, SNOW[0], 0, SNOW[1], None)
    if cut_top is not None:                                                      # fresh saw cut: a pale wood disc
        y = by - h * cut_top * k
        ell(L, (bx, y), 0.9 * k, 0.35 * k, (236, 210, 160))


def ornament(L, c, r=0.9, col=(230, 40, 60)):
    ell(L, c, r, r, col, 0, tuple(min(255, int(v * 1.3)) for v in col), tuple(int(v * 0.65) for v in col))
    dot(L, (c[0] - r * 0.35, c[1] - r * 0.35), (255, 255, 255), r * 0.25)
    cap(L, (c[0], c[1] - r), (c[0], c[1] - r - 0.35), 0.18, 0.18, (220, 190, 80))


def saw(L, hand, ang=-0.4, k=1.0):
    """ножовка: wooden handle in the hand, steel blade with teeth"""
    hx, hy = hand
    dx, dy = math.cos(ang), math.sin(ang)
    nx, ny = -dy, dx
    ell(L, (hx, hy), 1.0 * k, 0.8 * k, WOOD[0], ang, WOOD[1], WOOD[2])
    p0 = (hx + dx * 0.9 * k, hy + dy * 0.9 * k); p1 = (hx + dx * 8.0 * k, hy + dy * 8.0 * k)
    poly(L, [p0, p1, (p1[0] + nx * 1.0 * k, p1[1] + ny * 1.0 * k), (p0[0] + nx * 2.0 * k, p0[1] + ny * 2.0 * k)], (196, 202, 212))
    for j in range(10):
        u = j / 10
        x = p0[0] + (p1[0] - p0[0]) * u + nx * (2.0 - 1.0 * u) * k; y = p0[1] + (p1[1] - p0[1]) * u + ny * (2.0 - 1.0 * u) * k
        dot(L, (x, y), (120, 126, 136), 0.2 * k)


def puffer(CH, cam, t=0.0, col=(236, 90, 140), hat=(200, 40, 50), lean=0.0):
    """Tamara's winter outfit on top of F.tamara: quilted puffer (horizontal channels), fur-trim collar, knitted hat + pompom"""
    L = Layer(cam)
    br = 0.12 * math.sin(t * 1.9)
    c, hi, sh = col, tuple(min(255, int(v * 1.2)) for v in col), tuple(int(v * 0.72) for v in col)
    sil = [H(-3.6, 8.0), H(4.0, 8.0), H(4.6, 12.0), H(4.0, 16.4 + br), H(2.0, 17.6 + br), H(-1.6, 17.6 + br), H(-3.8, 16.2 + br), H(-4.4, 12.0)]
    poly(L, sil, c)
    poly(L, [H(-3.6, 8.0), H(-1.0, 8.0), H(-1.6, 17.4 + br), H(-3.8, 16.2 + br), H(-4.4, 12.0)], sh)
    for j in range(5):                                                           # quilted channels
        y = 9.0 + j * 1.75
        cap(L, H(-4.0, y + br * 0.5), H(4.2, y - 0.2 + br * 0.5), 0.12, 0.12, sh)
        ell(L, H(1.8, y + 0.85 + br * 0.5), 1.6, 0.35, hi)
    cap(L, H(0.6, 8.2), H(0.9, 17.0 + br), 0.12, 0.12, (240, 220, 120))                      # zip
    for x in (-1.6, -0.6, 0.6, 1.8, 2.8):                                                     # fur-trim collar
        ell(L, H(x, 17.6 + br), 0.9, 0.7, (236, 226, 210), 0, (255, 250, 240), (196, 184, 166))
    cap(L, H(1.8, 14.0 + br), H(3.2, 13.8 + br), 0.55, 0.55, (250, 240, 120))               # name badge «ЁЛКИ»
    ell(L, H(0.9, 23.2 + br), 2.9, 1.9, hat, 0, tuple(min(255, int(v * 1.25)) for v in hat), tuple(int(v * 0.7) for v in hat))
    for j in range(5): cap(L, H(-1.6 + j * 1.25, 22.0 + br), H(-1.4 + j * 1.25, 24.0 + br), 0.12, 0.12, tuple(int(v * 0.7) for v in hat))
    cap(L, H(-2.0, 21.8 + br), H(3.8, 21.8 + br), 0.6, 0.6, (240, 236, 226))               # knitted cuff
    ell(L, H(0.9, 25.4 + br), 1.2, 1.2, (250, 248, 240), 0, (255, 255, 255), (200, 196, 190))  # pompom
    outline(L)
    CH.add(L)


def garland(big, v, pts, t, n=18, sag=14.0, rate=2.0, r=2.2, seed=0):
    """a string of coloured bulbs hung in the world between pts (world px), sagging; blinks in a chase, each bulb glows"""
    segs = list(zip(pts, pts[1:]))
    k = 0
    for (a, b) in segs:
        for i in range(n):
            u = (i + 0.5) / n
            x = a[0] + (b[0] - a[0]) * u; y = a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u)
            ox, oy = v.opt(x, y)
            c = GARLAND[(k + seed) % len(GARLAND)]
            on = ((t * rate + k * 0.37) % 1.0) > 0.25
            rr = max(2, int(r * v.Z * 3))
            x0, y0 = int(ox), int(oy)
            if not (rr <= x0 < big.shape[1] - rr and rr <= y0 < big.shape[0] - rr): k += 1; continue
            if on:
                gr = rr * 4
                yy, xx = np.mgrid[-gr:gr + 1, -gr:gr + 1]
                g = np.clip(1 - np.sqrt(xx * xx + yy * yy) / gr, 0, 1) ** 2 * 0.55
                ys0, xs0 = max(0, y0 - gr), max(0, x0 - gr)
                ys1, xs1 = min(big.shape[0], y0 + gr + 1), min(big.shape[1], x0 + gr + 1)
                gg = g[ys0 - (y0 - gr):ys1 - (y0 - gr), xs0 - (x0 - gr):xs1 - (x0 - gr)][..., None]
                reg = big[ys0:ys1, xs0:xs1].astype(np.float32)
                big[ys0:ys1, xs0:xs1] = np.clip(reg + gg * np.array(c), 0, 255).astype(np.uint8)
            col = c if on else tuple(int(q * 0.45) for q in c)
            big[y0 - rr:y0 + rr, x0 - rr // 2:x0 + rr // 2 + 1] = col
            big[y0 - rr // 2:y0 + rr // 2 + 1, x0 - rr:x0 + rr] = col
            k += 1
        if True:                                                                   # the wire
            for i in range(40):
                u = i / 40
                x = a[0] + (b[0] - a[0]) * u; y = a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u)
                ox, oy = v.opt(x, y)
                if 0 <= int(oy) < big.shape[0] - 2 and 0 <= int(ox) < big.shape[1] - 2:
                    big[int(oy) - rr // 2 - 1:int(oy) - rr // 2 + 1, int(ox):int(ox) + 2] = (40, 50, 40)


def dedmoroz(CH, cam, t=0.0):
    """Valera's Дед Мороз disguise over F.valera (same cam): red robe with white fur trim, red hat, a cotton-wool beard that
    leaves the walrus moustache poking out (the whole point: everybody still recognises him)"""
    L = Layer(cam)
    R, RH, RS = (206, 30, 40), (236, 70, 76), (150, 18, 28)
    Wt, WH, WS = (246, 246, 250), (255, 255, 255), (206, 212, 226)
    br = 0.18 * math.sin(t * 2.2)
    robe = [H(0.9, 18.2 + br), H(4.4, 17.0 + br), H(7.2, 11.0), H(6.6, 3.0), H(-4.6, 3.0), H(-4.8, 11.0), H(-3.4, 17.0 + br)]
    poly(L, robe, R)
    poly(L, [H(-4.6, 3.0), H(-1.6, 3.0), H(-1.2, 17.6 + br), H(-3.4, 17.0 + br), H(-4.8, 11.0)], RS)
    ell(L, H(4.2, 11.0), 1.2, 3.0, RH)
    cap(L, H(-4.6, 3.4), H(6.6, 3.4), 0.9, 0.9, Wt, WH, WS)                                     # fur hem
    cap(L, H(1.2, 17.6 + br), H(2.2, 3.6), 0.8, 0.8, Wt, WH, WS)                                # fur placket
    for j in range(5): dot(L, H(1.6 + 0.6 * math.sin(j * 1.7), 15.0 - j * 2.4), (230, 200, 90), 0.35)  # snowflake buttons
    cap(L, H(-1.8, 8.2), H(5.6, 8.6), 0.45, 0.45, (236, 200, 80))                                # golden belt
    bh = 21.2 + br
    poly(L, [H(0.6, bh - 0.8), H(4.9, bh - 1.4), H(4.0, bh - 5.6), H(2.6, bh - 7.2), H(1.0, bh - 5.0)], Wt)   # beard
    for j in range(6): ell(L, H(1.4 + j * 0.6, bh - 2.4 - (j % 3) * 1.4), 0.9, 0.8, WH)
    ell(L, H(0.8, bh + 3.0), 3.6, 1.6, R, 0, RH, RS)                                             # hat
    cap(L, H(-2.6, bh + 2.1), H(4.2, bh + 2.1), 0.9, 0.9, Wt, WH, WS)
    ell(L, H(-2.8, bh + 3.8), 1.0, 1.0, Wt, 0, WH, WS)                                            # pompom
    outline(L)
    CH.add(L)


def gift_bag(L, hand, k=1.0, col=(236, 80, 150), bow=(255, 214, 70)):
    """a glossy gift bag with a bow and rope handles, held at the handles"""
    hx, hy = hand
    cap(L, (hx - 1.2 * k, hy), (hx - 1.6 * k, hy + 1.4 * k), 0.15 * k, 0.15 * k, (60, 40, 40))
    cap(L, (hx + 1.2 * k, hy), (hx + 1.6 * k, hy + 1.4 * k), 0.15 * k, 0.15 * k, (60, 40, 40))
    poly(L, [(hx - 2.8 * k, hy + 1.3 * k), (hx + 2.8 * k, hy + 1.3 * k), (hx + 2.6 * k, hy + 7.6 * k), (hx - 2.6 * k, hy + 7.6 * k)], col)
    poly(L, [(hx - 2.8 * k, hy + 1.3 * k), (hx - 1.4 * k, hy + 1.3 * k), (hx - 1.3 * k, hy + 7.6 * k), (hx - 2.6 * k, hy + 7.6 * k)],
         tuple(int(c * 0.72) for c in col))
    for s in (-1, 1): ell(L, (hx + s * 1.0 * k, hy + 1.5 * k), 1.0 * k, 0.6 * k, bow, 0, None, tuple(int(c * 0.75) for c in bow))
    dot(L, (hx, hy + 1.6 * k), bow, 0.45 * k)
    for j in range(4): dot(L, (hx - 1.6 * k + j * 1.0 * k, hy + 4.2 * k + (j % 2) * 1.2 * k), (255, 220, 240), 0.22 * k)


def fur_hat(L, c, k=1.0, col=(110, 76, 56)):
    """a mink hat («норковая шапка») — a tall fluffy cylinder"""
    cx, cy = c
    poly(L, [(cx - 3.0 * k, cy), (cx + 3.0 * k, cy), (cx + 2.7 * k, cy - 3.6 * k), (cx - 2.7 * k, cy - 3.6 * k)], col)
    for j in range(9):
        ell(L, (cx - 2.8 * k + j * 0.7 * k, cy - 0.3 * k - (j % 3) * 1.2 * k), 0.7 * k, 0.6 * k, tuple(min(255, int(v * 1.25)) for v in col))
    ell(L, (cx, cy - 3.6 * k), 2.7 * k, 0.8 * k, tuple(min(255, int(v * 1.15)) for v in col))


BALLS = ((230, 40, 60), (60, 120, 230), (240, 190, 50), (60, 180, 110), (220, 90, 200), (240, 240, 250))


def xmas_tree(L, base, h=20.0, w=10.0, k=1.0, rot=0.0, t=0.0, balls=12, broken=0, bandage=False, star=True, seed=7):
    """a decorated Christmas tree that can lie at an angle: rot (radians, + = falls to the right) around the trunk foot.
    Tiers of spruce, glass balls, a red star; broken: how many balls are missing (shards are drawn by the caller);
    bandage: a white bandage around the trunk («ранена при учениях»)."""
    bx, by = base
    ca, sa = math.cos(rot), math.sin(rot)

    def P(x, y):                                               # local: x right, y up (units), rotated around the base
        X, Y = x * k, -y * k
        return (bx + X * ca - Y * sa, by + X * sa + Y * ca)
    rng = np.random.default_rng(seed)
    cap(L, P(0, 0), P(0, h * 0.22), 0.8 * k, 0.7 * k, WOOD[0], WOOD[1], WOOD[2])
    poly(L, [P(-2.6, 0), P(2.6, 0), P(2.0, 1.4), P(-2.0, 1.4)], (190, 50, 50))                  # cross-stand / bucket
    tiers = 5
    for i in range(tiers):
        u0 = 0.18 + 0.8 * i / tiers; u1 = min(1.0, 0.18 + 0.8 * (i + 1.45) / tiers)
        ww = w * (1 - u0 * 0.86)
        poly(L, [P(-ww, h * u0), P(ww, h * u0), P(ww * 0.12, h * u1), P(-ww * 0.12, h * u1)], SPRUCE[0])
        poly(L, [P(-ww, h * u0), P(-ww * 0.3, h * u0), P(-ww * 0.03, h * u1), P(-ww * 0.12, h * u1)], SPRUCE[2])
        for j in range(6):
            x = -ww + 2 * ww * (j + 0.5) / 6
            cap(L, P(x, h * u0), P(x + rng.uniform(-0.3, 0.3), h * u0 - 0.9), 0.4 * k, 0.15 * k, SPRUCE[1])
    for j in range(3):                                         # tinsel swags
        y0 = h * (0.32 + 0.2 * j); ww = w * (1 - (0.32 + 0.2 * j) * 0.86) * 0.9
        pts = [P(-ww + 2 * ww * q / 8, y0 + 0.9 * math.sin(q / 8 * math.pi) * -1) for q in range(9)]
        for a, b in zip(pts, pts[1:]): cap(L, a, b, 0.22 * k, 0.22 * k, (220, 226, 236))
    pos = [(rng.uniform(-0.75, 0.75), rng.uniform(0.25, 0.85)) for _ in range(balls)]
    for i, (fx, fy) in enumerate(pos):
        if i < broken: continue
        ww = w * (1 - fy * 0.86)
        c = BALLS[i % len(BALLS)]
        cx, cy = P(fx * ww, h * fy)
        ell(L, (cx, cy), 0.9 * k, 0.9 * k, c, 0, tuple(min(255, int(v * 1.3)) for v in c), tuple(int(v * 0.65) for v in c))
        dot(L, (cx - 0.3 * k, cy - 0.3 * k), (255, 255, 255), 0.25 * k)
    if star:
        sx, sy = P(0, h * 1.02)
        pts = [(sx + math.cos(a * math.pi / 5 - math.pi / 2 + rot) * (1.8 if a % 2 == 0 else 0.8) * k,
                sy + math.sin(a * math.pi / 5 - math.pi / 2 + rot) * (1.8 if a % 2 == 0 else 0.8) * k) for a in range(10)]
        poly(L, pts, (236, 40, 40))
    if bandage:
        for j in range(3):
            cap(L, P(-1.4, h * 0.08 + j * 0.9), P(1.4, h * 0.1 + j * 0.9), 0.45 * k, 0.45 * k, (250, 250, 246))
        dot(L, P(0.4, h * 0.13), (220, 40, 40), 0.5 * k)


def shards(big, v, cx, cy, n=14, r=60, seed=3):
    """glass shards on the floor around (world) cx, cy: small bright coloured diamonds"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        ox, oy = v.opt(cx + rng.uniform(-r, r), cy + rng.uniform(-r * 0.2, r * 0.2))
        s = max(3, int(3 * v.Z))
        c = BALLS[i % len(BALLS)]
        if 0 <= ox < big.shape[1] - 2 * s and 0 <= oy < big.shape[0] - 2 * s:
            x0, y0 = int(ox), int(oy)
            big[y0:y0 + s, x0 + s // 2:x0 + s + s // 2] = c
            big[y0 + s // 2:y0 + s, x0:x0 + 2 * s] = c
            big[y0, x0 + s // 2] = (255, 255, 255)


def shovel(L, hand, ang=-1.2, k=1.0):
    """a snow shovel held like a rifle: wooden shaft + aluminium blade"""
    hx, hy = hand
    dx, dy = math.cos(ang), math.sin(ang)
    a = (hx - dx * 3.0 * k, hy - dy * 3.0 * k); b = (hx + dx * 7.0 * k, hy + dy * 7.0 * k)
    cap(L, a, b, 0.35 * k, 0.35 * k, WOOD[0], WOOD[1], WOOD[2])
    nx, ny = -dy, dx
    poly(L, [(b[0] + nx * 2.2 * k, b[1] + ny * 2.2 * k), (b[0] - nx * 2.2 * k, b[1] - ny * 2.2 * k),
             (b[0] - nx * 2.0 * k + dx * 3.6 * k, b[1] - ny * 2.0 * k + dy * 3.6 * k),
             (b[0] + nx * 2.0 * k + dx * 3.6 * k, b[1] + ny * 2.0 * k + dy * 3.6 * k)], (176, 186, 200))
    cap(L, (b[0] + nx * 2.2 * k, b[1] + ny * 2.2 * k), (b[0] - nx * 2.2 * k, b[1] - ny * 2.2 * k), 0.25 * k, 0.25 * k, (130, 140, 156))


def binoculars(L, hand, k=1.0):
    hx, hy = hand
    for s in (-1, 1):
        cap(L, (hx + s * 0.8 * k, hy - 0.4 * k), (hx + s * 0.8 * k + 1.6 * k, hy - 0.5 * k), 0.7 * k, 0.75 * k, (40, 44, 50), (80, 86, 96), (20, 22, 26))
        ell(L, (hx + s * 0.8 * k + 1.7 * k, hy - 0.5 * k), 0.55 * k, 0.6 * k, (120, 170, 220))


def bath_hat(L, c, k=1.0, col=(214, 196, 160)):
    """a felt sauna hat (банная шапка) — a cone with a wide brim"""
    cx, cy = c
    poly(L, [(cx - 2.4 * k, cy), (cx + 2.4 * k, cy), (cx + 0.6 * k, cy - 3.4 * k), (cx - 0.6 * k, cy - 3.4 * k)], col)
    cap(L, (cx - 3.2 * k, cy), (cx + 3.2 * k, cy), 0.6 * k, 0.6 * k, tuple(int(v * 0.85) for v in col))
    for j in range(3): dot(L, (cx - 1.0 * k + j * 1.0 * k, cy - 1.6 * k), tuple(int(v * 0.8) for v in col), 0.25 * k)


def towel(L, c, k=1.0, col=(250, 250, 246), stripe=(220, 60, 80)):
    """a bath towel wrapped around the shoulders"""
    cx, cy = c
    ell(L, (cx, cy), 5.0 * k, 3.6 * k, col, 0, (255, 255, 255), (210, 214, 224))
    cap(L, (cx - 4.6 * k, cy + 1.6 * k), (cx + 4.6 * k, cy + 1.6 * k), 0.35 * k, 0.35 * k, stripe)


def mitten(L, c, k=1.0, col=(255, 120, 180)):
    cx, cy = c
    ell(L, (cx, cy), 1.6 * k, 2.2 * k, col, 0.3, tuple(min(255, int(v * 1.2)) for v in col), tuple(int(v * 0.7) for v in col))
    ell(L, (cx + 1.4 * k, cy - 0.6 * k), 0.6 * k, 0.9 * k, col, 0.8)
    cap(L, (cx - 1.4 * k, cy + 1.8 * k), (cx + 1.2 * k, cy + 2.4 * k), 0.4 * k, 0.4 * k, (255, 255, 255))


def husks(big, v, cx, cy, n=22, r=40, seed=9):
    """sunflower seed husks scattered on the snow (Zina's signature)"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        ox, oy = v.opt(cx + rng.uniform(-r, r), cy + rng.uniform(-r * 0.35, r * 0.35))
        s = max(2, int(2 * v.Z))
        if 0 <= ox < big.shape[1] - 3 * s and 0 <= oy < big.shape[0] - 2 * s:
            x0, y0 = int(ox), int(oy)
            big[y0:y0 + s, x0:x0 + 2 * s] = (30, 28, 30)
            big[y0, x0 + s] = (220, 220, 210)
