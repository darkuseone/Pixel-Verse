"""Shared kit for the week-3 3D sketches (k3d13–k3d17, «Новые тарифы», v2 style of k3d12, 20.12.2026).

Geometry (closed meshes, one surface id per wall, no coplanar faces — the k3d12 v2 rules):
    emit(sc, k)                     mark the last mesh self-lit (sc.gl['emissive'])
    graft(dst, src, off)            copy another set's scene into this one, moved by off (sids remapped)
    prism / frustum / oquad         closed beams, cones, outward quads
    wall(sc, axis, c, a0, a1, face, col, tex, tile, holes)   one flat wall face with rectangular holes, no T-junctions
    sign(sc, center, normal, w, h, lines, ...)               a crisp hi-res plate (text always inside, biggest font that fits)
Episode side (the k3d12 v2 post chain):
    POST = Post(KIT)               POST.cine(keys, u) / POST.shot(scene, cam, t, sprites, look=..., ...)
    KV(t, pos, tgt, vis)            a camera key whose fov shows `vis` metres at the target"""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import r3d as R
import gl3d
import post3d as P
from props import set3d_lib as L
from props import rusigns as RS

INK, RED, BLUE = (30, 24, 28), (200, 30, 40), (40, 70, 160)
PAPER = (250, 248, 240)


# ------------------------------------------------------------------ geometry
def emit(sc, k=1.0):
    g = sc.__dict__.setdefault('gl', {})
    em = g.setdefault('emissive', {})
    for s in set(sc.meshes[-1].sids): em[int(s)] = k


def graft(dst, src, off=(0.0, 0.0, 0.0)):
    """append every mesh of scene `src` to `dst`, translated by off; surface ids are shifted so they stay unique, src's emissive
    marks and its lights come along"""
    base = dst._next
    o = np.array(off, np.float64)
    for m in src.meshes:
        n = R.Mesh()
        n.tris = [tuple(tuple(float(v) for v in (np.array(p) + o)) for p in tr) for tr in m.tris]
        n.cols = list(m.cols); n.sids = [s + base for s in m.sids]; n.uvs = list(m.uvs); n.texs = list(m.texs)
        dst.add(n)
    dst._next = base + src._next + 1
    em = (getattr(src, 'gl', None) or {}).get('emissive', {})
    if em:
        d = dst.__dict__.setdefault('gl', {}).setdefault('emissive', {})
        for s, k in em.items(): d[int(s) + base] = k
    for (p, c, r, st) in src.lights: dst.lights.append((tuple(float(a + b) for a, b in zip(p, off)), c, r, st))


def oquad(m, q, centre, col, sid, tex=None, uv=((0, 1), (1, 1), (1, 0), (0, 0))):
    q = [np.asarray(p, np.float64) for p in q]
    n = np.cross(q[1] - q[0], q[2] - q[0])
    if np.dot(n, (q[0] + q[2]) / 2 - np.asarray(centre, np.float64)) < 0:
        q = [q[1], q[0], q[3], q[2]]; uv = (uv[1], uv[0], uv[3], uv[2])
    m.quad(*[tuple(float(v) for v in p) for p in q], col, sid, tex, uv)


def prism(sc, p0, p1, w, col, add=True):
    p0, p1 = np.asarray(p0, np.float64), np.asarray(p1, np.float64)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    a = np.cross(d, (0.0, 1.0, 0.0)) if abs(d[1]) < 0.9 else np.cross(d, (1.0, 0.0, 0.0)); a /= np.linalg.norm(a)
    b = np.cross(d, a)
    cs = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    r0 = [p0 + (a * u + b * v) * w / 2 for u, v in cs]; r1 = [p1 + (a * u + b * v) * w / 2 for u, v in cs]
    m = R.Mesh(); sid = sc.sid(); C = (p0 + p1) / 2
    for k in range(4): oquad(m, (r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]), C, col, sid)
    oquad(m, r0, p1, col, sid); oquad(m, r1, p0, col, sid)
    return sc.add(m) if add else m


def frustum(sc, cx, cz, y0, r0, y1, r1, col, n=10, add=True, sid=None, y_c=None):
    """a closed truncated cone: radius r0 at y0, r1 at y1 (jars, basins, pots, lamp shades)"""
    m = R.Mesh(); sid = sid or sc.sid(); C = (cx, (y0 + y1) / 2 if y_c is None else y_c, cz)
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        q = [(cx + r0 * math.cos(a0), y0, cz + r0 * math.sin(a0)), (cx + r0 * math.cos(a1), y0, cz + r0 * math.sin(a1)),
             (cx + r1 * math.cos(a1), y1, cz + r1 * math.sin(a1)), (cx + r1 * math.cos(a0), y1, cz + r1 * math.sin(a0))]
        oquad(m, q, C, col, sid)
        for (yy, rr, sg) in ((y0, r0, -1), (y1, r1, 1)):
            if rr < 1e-4: continue
            t = [(cx, yy, cz), (cx + rr * math.cos(a0), yy, cz + rr * math.sin(a0)), (cx + rr * math.cos(a1), yy, cz + rr * math.sin(a1))]
            nn = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
            if nn[1] * sg < 0: t = [t[0], t[2], t[1]]
            m.tri(*t, col, sid)
    return sc.add(m) if add else m


def wall(sc, axis, c, a0, a1, face, col, tex=None, tile=(0.9, 0.9), holes=(), y0=0.0, y1=2.6):
    """one flat wall face: axis 'z' = a wall in the plane z=c spanning x a0…a1 (face +1 looks to +z); axis 'x' = the plane x=c
    spanning z a0…a1 (face +1 looks to +x). holes: [(u0, u1, v0, v1)] in (x or z, y). Cells of one grid share vertices."""
    us = sorted({a0, a1, *[h[0] for h in holes], *[h[1] for h in holes]})
    vs = sorted({y0, y1, *[h[2] for h in holes], *[h[3] for h in holes]})
    m = R.Mesh(); sid = sc.sid(); tw, th = tile
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            a, b, lo, hi = us[i], us[i + 1], vs[j], vs[j + 1]
            mu, mv = (a + b) / 2, (lo + hi) / 2
            if any(h[0] <= mu <= h[1] and h[2] <= mv <= h[3] for h in holes): continue
            if axis == 'z':
                Pq = [(a, lo), (b, lo), (b, hi), (a, hi)] if face > 0 else [(b, lo), (a, lo), (a, hi), (b, hi)]
                pts = [(u, v, c) for u, v in Pq]
                uv = tuple((((u - a0) if face > 0 else (a1 - u)) / tw, (y1 - v) / th) for u, v in Pq)
            else:
                Pq = [(b, lo), (a, lo), (a, hi), (b, hi)] if face > 0 else [(a, lo), (b, lo), (b, hi), (a, hi)]
                pts = [(c, v, u) for u, v in Pq]
                uv = tuple((((a1 - u) if face > 0 else (u - a0)) / tw, (y1 - v) / th) for u, v in Pq)
            m.quad(*pts, col, sid, tex, uv)
    return sc.add(m)


def sign(sc, center, normal, w, h, lines, up=(0, 1, 0), off=0.006, k=2.0, **kw):
    """a plate at k× the usual texture resolution: readable in close-ups"""
    kw.setdefault('bg', PAPER); kw.setdefault('pad', 1)
    if 'colors' not in kw: kw['colors'] = [INK] * len(lines)
    pw, ph = max(8, int(round(w * 118 * k))), max(6, int(round(h * 118 * k)))
    R.decal(sc, center, normal, w, h, L.plate(pw, ph, lines, **kw), up=up, off=off)


def tiles(c1=(236, 240, 244), c2=(196, 214, 230), n=4, size=64, grout=(170, 176, 184)):
    im = Image.new('RGB', (size, size), grout); d = ImageDraw.Draw(im); s = size // n
    for i in range(n):
        for j in range(n): d.rectangle([i * s + 1, j * s + 1, i * s + s - 2, j * s + s - 2], fill=c1 if (i + j) % 3 else c2)
    return np.array(im)


def rug(c=(150, 34, 40), g=(236, 200, 90), d2=(40, 80, 70), w=96, h=64):
    im = Image.new('RGB', (w, h), c); d = ImageDraw.Draw(im)
    d.rectangle([3, 3, w - 4, h - 4], outline=g, width=3); d.rectangle([9, 9, w - 10, h - 10], outline=d2, width=2)
    for cx in (w // 4, w // 2, 3 * w // 4):
        cy = h // 2
        d.polygon([(cx, cy - 12), (cx + 10, cy), (cx, cy + 12), (cx - 10, cy)], fill=g, outline=d2)
        d.polygon([(cx, cy - 6), (cx + 5, cy), (cx, cy + 6), (cx - 5, cy)], fill=d2)
    for x in range(14, w - 12, 8): d.point([(x, 14), (x, h - 14)], fill=(236, 220, 190))
    return np.array(im)


def window_view(day=True, w=96, h=120, seed=1):
    """what a khrushchyovka window shows: the opposite block (lit windows at night), snowy roofs, sky"""
    rng = np.random.default_rng(seed)
    sky = (176, 206, 236) if day else (18, 26, 56)
    im = Image.new('RGB', (w, h), sky); d = ImageDraw.Draw(im)
    if day:
        for y in range(0, h // 2): d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * y / (h / 2)) for a, b in zip((150, 190, 236), sky)))
    bx0, by0 = 8, int(h * 0.35)
    d.rectangle([bx0, by0, w - 4, h], fill=(170, 164, 150) if day else (40, 40, 52))
    d.rectangle([bx0, by0 - 3, w - 4, by0], fill=(240, 244, 252))
    for r in range(6):
        for cidx in range(7):
            x, y = bx0 + 4 + cidx * 12, by0 + 6 + r * 13
            lit = rng.random() < (0.15 if day else 0.45)
            d.rectangle([x, y, x + 7, y + 8], fill=((250, 220, 130) if lit else (90, 110, 130)) if not day else ((120, 150, 180) if not lit else (220, 200, 150)))
    if not day:
        for _ in range(30): d.point([(int(rng.integers(0, w)), int(rng.integers(0, by0)))], fill=(230, 230, 255))
    return np.array(im)


def stain(w=160, h=110, seed=4):
    """a brown ceiling leak: a soft dirty blob with darker tide-mark rings, RGBA (no hard zigzags)"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ang = np.arctan2(yy - h / 2, xx - w / 2)
    wob = 1 + 0.14 * np.sin(ang * 3 + 1.0) + 0.07 * np.sin(ang * 5 + 2.0)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / wob
    body = np.clip((0.95 - r) / 0.08, 0, 1)
    rings = sum(np.exp(-((r - c) / 0.035) ** 2) for c in (0.9, 0.66, 0.42))
    a = np.zeros((h, w, 4), np.uint8)
    col = np.array((176, 140, 92), np.float32) * (1 - 0.25 * np.clip(rings, 0, 1))[..., None] + np.array((-20, -24, -26), np.float32) * (1 - r[..., None]).clip(0, 1)
    a[..., :3] = np.clip(col, 0, 255).astype(np.uint8)
    a[..., 3] = np.clip(body * 150 + rings * 70 * body, 0, 220).astype(np.uint8)
    return a


def jar2d(L_, h, water=(150, 200, 236), label='ВКЛАД'):
    """a 3-litre jar of water held in a hand (unit coords, +y down) — for the folk rigs' prop_n"""
    from props import folk as F
    hx, hy = h
    F.cap(L_, (hx, hy + 0.2), (hx, hy - 2.6), 1.05, 1.05, (196, 224, 240))
    F.cap(L_, (hx, hy + 0.1), (hx, hy - 2.2), 0.9, 0.9, water)
    F.cap(L_, (hx - 0.5, hy - 0.3), (hx - 0.5, hy - 2.0), 0.14, 0.14, (240, 250, 255))
    F.cap(L_, (hx, hy - 2.75), (hx, hy - 3.05), 0.75, 0.75, (90, 140, 200))
    F.cap(L_, (hx - 0.6, hy - 1.3), (hx + 0.6, hy - 1.3), 0.32, 0.32, (250, 248, 240))


# ------------------------------------------------------------------ the k3d12 v2 post chain
def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


_MIX = {}


def mix_look(k, a='night', b='day'):
    """a grade between two looks; memoised (post3d caches LUTs by id — a fresh dict per frame could reuse a freed id)"""
    key = (round(float(k), 3), a, b)
    if key not in _MIX: _MIX[key] = _mix(*key)
    return _MIX[key]


def _mix(k, a, b):
    A, B = P.LOOKS[a], P.LOOKS[b]
    lerp = lambda x, y: tuple(xa + (ya - xa) * k for xa, ya in zip(x, y))
    return dict(curve=[(xa, ya + (yb - ya) * k) for (xa, ya), (_, yb) in zip(A['curve'], B['curve'])], sat=lerp(A['sat'], B['sat']),
                tint_s=lerp(A['tint_s'], B['tint_s']), tint_m=lerp(A['tint_m'], B['tint_m']), tint_h=lerp(A['tint_h'], B['tint_h']),
                vig=lerp(A['vig'], B['vig']))


def glow(big, c2, pts, r=40.0, col=(255, 190, 110), a=0.55):
    from props import vik3d as V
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


class Post:
    """camera with a one-frame memory (for the motion blur) + the v2 post chain around Kit3D.shot"""
    def __init__(s, kit):
        s.kit, s.prev = kit, None

    def cine(s, keys, u, **kw):
        s.prev = R.cine(keys, u - 1 / 30, **kw) if u >= 1 / 30 else None
        return R.cine(keys, u, **kw)

    def shot(s, scene, cam, t, spr, look='day', night=False, dyn=(), glows=(), glow_col=(255, 200, 130), glow_k=1.0, flash=0.0,
             whip=0.0, sat=1.15, warm=0.06, dust=None, lights=None, blur=True, extra=None, **kw):
        prev = s.prev if blur else None
        gl3d.LIGHTS.clear()
        if lights: gl3d.LIGHTS.update(lights)

        def ex(big, zb, c2):
            if prev is not None: P.motion_blur(big, zb, c2, R.scaled(prev))
            if extra: extra(big, zb, c2)
            if glows: glow(big, c2, glows, r=30, col=glow_col, a=(0.45 if night else 0.22) * glow_k)
            bloom(big, thr=(215 if night else 236) + (18 if glow_k < 1 else 0), k=(0.55 if night else 0.42) * (0.6 if glow_k < 1 else 1.0))
            if night: P.streaks(big, thr=244, k=0.2, tint=(1.0, 0.8, 0.55), length=0.22)
            else: P.streaks(big, thr=242, k=0.22, tint=(0.75, 0.85, 1.0), length=0.3)
            if flash: big[:] = np.clip(big.astype(np.float32) + flash * (255 - big.astype(np.float32)), 0, 255).astype(np.uint8)

        big = s.kit.shot(scene, cam, t, spr, dyn=dyn, warm=warm, sat=sat, dust=(not night) if dust is None else dust, extra=ex,
                         whip=whip, **kw)
        P.grade(big, look)
        P.chroma(big, 1.6)
        return big


def hand_cam(cam, pos, right=0.3, up=1.1, toward=0.2):
    r = np.array(cam.R[0], np.float32); f = np.array(cam.R[2], np.float32); f[1] = 0; f /= np.linalg.norm(f) + 1e-9
    p = np.array((pos[0], up, pos[2]), np.float32) + r * right - f * toward
    return (float(p[0]), up, float(p[2]))
