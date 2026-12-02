"""r3d — a tiny software 3D renderer in numpy for the «flat 2D heroes in a 3D world» style (owner 02.12.2026, reference:
the viral stickman format — 2D cut-out characters with ink outlines living in a low-poly 3D set, the camera always moving).

  * world: low-poly meshes built from primitives (box, prism, cylinder, plane) with a flat colour or a texture per surface;
  * toon light: ambient + one sun + point lights (per-face), banded into 3 steps; distance fog;
  * ink outlines on every surface edge (id buffer) and on depth jumps;
  * billboards: RGBA cut-outs (heroes from the S01 folk rig, signs, particles) standing in the world, depth-tested;
  * rendered at W×H (default 540×960) and upscaled ×2 (nearest) → 1080×1920, so the image keeps a visible pixel.
Units: metres. Axes: x right, y up, z towards the viewer (right-handed); the camera looks along -z by default."""
import math
import numpy as np

INK = np.array((26, 20, 24), np.uint8)


# ======================================================================= meshes
class Mesh:
    """triangles + per-triangle colour / surface id / texture uv"""
    def __init__(s):
        s.tris, s.cols, s.sids, s.uvs, s.texs = [], [], [], [], []

    def tri(s, a, b, c, col, sid, uv=None, tex=None):
        s.tris.append((a, b, c)); s.cols.append(col); s.sids.append(sid); s.uvs.append(uv); s.texs.append(tex)

    def quad(s, a, b, c, d, col, sid, tex=None, uv=((0, 1), (1, 1), (1, 0), (0, 0))):
        """a b c d counter-clockwise seen from the front; uv: a=bottom-left, b=bottom-right, c=top-right, d=top-left"""
        s.tri(a, b, c, col, sid, (uv[0], uv[1], uv[2]), tex)
        s.tri(a, c, d, col, sid, (uv[0], uv[2], uv[3]), tex)


class Scene:
    def __init__(s, sky=(30, 34, 52)):
        s.meshes = []
        s.sky = np.array(sky, np.uint8)
        s.sun = np.array([-0.35, 0.8, 0.45]); s.sun /= np.linalg.norm(s.sun)
        s.amb, s.diff = 0.55, 0.55
        s.lights = []                                          # (pos, colour (r,g,b) 0..1, radius, strength)
        s.fog = (np.array((40, 44, 64), np.float32), 8.0, 40.0)    # colour, start, end (metres)
        s._next = 1
        s._cache = None

    def sid(s):
        s._next += 1
        return s._next

    def add(s, m):
        s.meshes.append(m); s._cache = None
        return m

    def frame_arrays(s, dyn=()):
        """static arrays + moving meshes: dyn = [(mesh, (dx, dy, dz)), ...] translated this frame"""
        S = s.compile()
        if not dyn: return S
        T, C, I, UV, TX = [S['T']], [S['C']], [S['I']], list(S['UV']), list(S['TX'])
        for m, off in dyn:
            if not m.tris: continue
            T.append(np.array(m.tris, np.float32).reshape(-1, 3, 3) + np.array(off, np.float32)); C.append(np.array(m.cols, np.float32))
            I.append(np.array(m.sids, np.int32)); UV += m.uvs; TX += m.texs
        T = np.concatenate(T); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        N = np.cross(e1, e2); N /= (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
        return dict(T=T, N=N, C=np.concatenate(C), I=np.concatenate(I), UV=UV, TX=TX, cen=T.mean(1))

    def compile(s):
        """flatten all meshes into arrays once (static world)"""
        if s._cache is not None: return s._cache
        T, C, I, UV, TX = [], [], [], [], []
        for m in s.meshes:
            T += m.tris; C += m.cols; I += m.sids; UV += m.uvs; TX += m.texs
        T = np.array(T, np.float32).reshape(-1, 3, 3)
        e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        N = np.cross(e1, e2); N /= (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
        s._cache = dict(T=T, N=N, C=np.array(C, np.float32), I=np.array(I, np.int32), UV=UV, TX=TX, cen=T.mean(1))
        return s._cache


def _shade(scene, N, cen, C):
    """toon light per face: ambient + banded sun + point lights → colour (n,3) float"""
    d = np.clip(N @ scene.sun, 0, 1)
    band = np.where(d > 0.65, 1.0, np.where(d > 0.25, 0.6, 0.25))
    k = scene.amb + scene.diff * band
    col = C * k[:, None]
    for (p, lc, rad, st) in scene.lights:
        v = np.array(p, np.float32) - cen
        dist = np.linalg.norm(v, axis=1) + 1e-6
        lam = np.clip(np.sum(N * v, 1) / dist, 0, 1) * 0.5 + 0.5
        f = np.clip(1 - dist / rad, 0, 1) ** 1.5 * st * lam
        f = np.where(f > 0.45, 0.6, np.where(f > 0.15, 0.3, np.where(f > 0.03, 0.12, 0.0))) * (st > 0)
        col = col + C * f[:, None] * np.array(lc, np.float32)[None] * 1.4
    return col


# ======================================================================= primitives
def box(scene, x0, y0, z0, x1, y1, z1, col, tex=None, faces='all', inside=False, cols=None, tile=None, add=True):
    """axis-aligned box; faces: 'all' or a string of letters among 'FBLRTD' (front +z, back -z, left -x, right +x, top, down);
    inside=True flips the faces so they are seen from inside (rooms, lift cabin); cols: dict face->colour; tex: dict face->RGBA image"""
    m = Mesh()
    P = lambda x, y, z: (x, y, z)
    fl = {
        'F': (P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)),
        'B': (P(x1, y0, z0), P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0)),
        'L': (P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0)),
        'R': (P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1)),
        'T': (P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0)),
        'D': (P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)),
    }
    for k, q in fl.items():
        if faces != 'all' and k not in faces: continue
        a, b, c, d = q
        if inside: a, b, c, d = b, a, d, c
        t = (tex or {}).get(k)
        uv = ((0, 1), (1, 1), (1, 0), (0, 0))
        if t is not None and tile is not None:                     # repeat the texture every tile=(w, h) metres
            tw_, th_ = tile.get(k, (None, None)) if isinstance(tile, dict) else tile
            A, B_, D_ = np.array(a), np.array(b), np.array(d)
            ru = np.linalg.norm(B_ - A) / tw_ if tw_ else 1.0; rv = np.linalg.norm(D_ - A) / th_ if th_ else 1.0
            uv = ((0, rv), (ru, rv), (ru, 0), (0, 0))
        m.quad(a, b, c, d, (cols or {}).get(k, col), scene.sid(), t, uv)
    return scene.add(m) if add else m


def plane_v(scene, a, b, h, col, tex=None, y0=0.0):
    """a vertical wall/plate from ground point a to b (x, z), height h, facing the side where (b-a) turns left (counter-clockwise)"""
    m = Mesh()
    (ax, az), (bx, bz) = a, b
    m.quad((ax, y0, az), (bx, y0, bz), (bx, y0 + h, bz), (ax, y0 + h, az), col, scene.sid(), tex)
    return scene.add(m)


def decal(scene, center, normal, w, h, tex, up=(0, 1, 0), off=0.01):
    """a textured rectangle (sign, poster, label) stuck on a surface: center (x,y,z), facing `normal`"""
    n = np.array(normal, np.float32); n /= np.linalg.norm(n)
    u = np.cross(np.array(up, np.float32), n); u /= np.linalg.norm(u) + 1e-9
    v = np.cross(n, u)
    c = np.array(center, np.float32) + n * off
    a = c - u * w / 2 - v * h / 2; b = c + u * w / 2 - v * h / 2; d = c - u * w / 2 + v * h / 2; e = c + u * w / 2 + v * h / 2
    m = Mesh()
    m.quad(tuple(a), tuple(b), tuple(e), tuple(d), (255, 255, 255), scene.sid(), tex)
    return scene.add(m)


def cylinder(scene, cx, cz, r, y0, y1, col, n=8, cap=True):
    m = Mesh()
    sid = scene.sid()
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p0 = (cx + r * math.cos(a0), cz + r * math.sin(a0)); p1 = (cx + r * math.cos(a1), cz + r * math.sin(a1))
        m.quad((p1[0], y0, p1[1]), (p0[0], y0, p0[1]), (p0[0], y1, p0[1]), (p1[0], y1, p1[1]), col, sid)
        if cap: m.tri((cx, y1, cz), (p1[0], y1, p1[1]), (p0[0], y1, p0[1]), col, sid + 0)
    return scene.add(m)


# ======================================================================= camera
class Cam:
    def __init__(s, pos, target, fov=55.0, W=540, H=960, roll=0.0):
        s.pos = np.array(pos, np.float32); s.W, s.H = W, H
        f = np.array(target, np.float32) - s.pos; f /= np.linalg.norm(f)
        r = np.cross(f, np.array((0, 1, 0), np.float32)); r /= np.linalg.norm(r) + 1e-9
        u = np.cross(r, f)
        if roll:
            c, sn = math.cos(roll), math.sin(roll)
            r, u = r * c + u * sn, -r * sn + u * c
        s.R = np.stack([r, u, f])                              # rows: right, up, forward
        s.f = (H / 2) / math.tan(math.radians(fov) / 2)        # focal in px (vertical fov)

    def view(s, P):
        """world (...,3) -> camera (x right, y up, z forward)"""
        return (np.asarray(P, np.float32) - s.pos) @ s.R.T

    def project(s, V):
        z = np.maximum(V[..., 2], 1e-4)
        return np.stack([s.W / 2 + s.f * V[..., 0] / z, s.H / 2 - s.f * V[..., 1] / z, z], -1)


NEAR = 0.05


def _clip_near(V, UV):
    """clip a camera-space triangle against z = NEAR → list of (verts, uvs) triangles"""
    inside = V[:, 2] > NEAR
    if inside.all(): return [(V, UV)]
    if not inside.any(): return []
    poly, puv = [], []
    for i in range(3):
        a, b = V[i], V[(i + 1) % 3]; ua, ub = UV[i], UV[(i + 1) % 3]
        ia, ib = a[2] > NEAR, b[2] > NEAR
        if ia: poly.append(a); puv.append(ua)
        if ia != ib:
            t = (NEAR - a[2]) / (b[2] - a[2])
            poly.append(a + (b - a) * t); puv.append(ua + (ub - ua) * t)
    out = []
    for i in range(1, len(poly) - 1):
        out.append((np.array([poly[0], poly[i], poly[i + 1]]), np.array([puv[0], puv[i], puv[i + 1]])))
    return out


# ======================================================================= render
def render(scene, cam, sprites=(), particles=None, outline=True, fog=True, extra=None, dyn=()):
    """→ (rgb uint8 H×W×3, inv-depth buffer, id buffer)"""
    W, H = cam.W, cam.H
    S = scene.frame_arrays(dyn)
    col = np.empty((H, W, 3), np.float32); col[:] = scene.sky
    zb = np.zeros((H, W), np.float32)                          # 1/z (0 = infinitely far)
    ib = np.zeros((H, W), np.int32)
    T, N, C, I = S['T'], S['N'], S['C'], S['I']
    V = cam.view(T.reshape(-1, 3)).reshape(-1, 3, 3)
    face = np.einsum('ij,ij->i', N, cam.pos[None] - S['cen']) > 0  # back-face culling (faces must point to the viewer)
    shaded = _shade(scene, N, S['cen'], C)
    vis = np.where(face & (V[:, :, 2].max(1) > NEAR))[0]
    for k in vis:
        uv = S['UV'][k]
        UVk = np.array(uv if uv is not None else ((0, 0), (0, 0), (0, 0)), np.float32)
        for Vt, Ut in _clip_near(V[k], UVk):
            Pp = cam.project(Vt)
            x0 = max(int(math.floor(Pp[:, 0].min())), 0); x1 = min(int(math.ceil(Pp[:, 0].max())), W - 1)
            y0 = max(int(math.floor(Pp[:, 1].min())), 0); y1 = min(int(math.ceil(Pp[:, 1].max())), H - 1)
            if x0 > x1 or y0 > y1: continue
            xs = np.arange(x0, x1 + 1, dtype=np.float32) + 0.5; ys = np.arange(y0, y1 + 1, dtype=np.float32) + 0.5
            X, Y = np.meshgrid(xs, ys)
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = Pp
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9: continue
            w0 = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / den
            w1 = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / den
            w2 = 1 - w0 - w1
            m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not m.any(): continue
            iz = w0 / az + w1 / bz + w2 / cz
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            m &= iz > sub
            if not m.any(): continue
            tex = S['TX'][k]
            if tex is not None:
                u = (w0 * Ut[0, 0] / az + w1 * Ut[1, 0] / bz + w2 * Ut[2, 0] / cz) / iz
                v = (w0 * Ut[0, 1] / az + w1 * Ut[1, 1] / bz + w2 * Ut[2, 1] / cz) / iz
                th, tw = tex.shape[:2]
                tu = np.mod(np.floor(u * tw).astype(np.int32), tw); tv = np.mod(np.floor(v * th).astype(np.int32), th)
                tc = tex[tv, tu]
                if tc.shape[-1] == 4:
                    m &= tc[..., 3] > 127
                    if not m.any(): continue
                lit = shaded[k] / (C[k] + 1e-3)                    # the face's light factor applied to the texture
                pix = tc[..., :3].astype(np.float32) * np.clip(lit, 0, 2)[None, None]
            else:
                pix = np.broadcast_to(shaded[k], m.shape + (3,))
            sub[m] = iz[m]
            col[y0:y1 + 1, x0:x1 + 1][m] = pix[m]
            ib[y0:y1 + 1, x0:x1 + 1][m] = I[k]
    if fog and scene.fog is not None:
        fc, f0, f1 = scene.fog
        z = np.where(zb > 0, 1 / np.maximum(zb, 1e-6), f1)
        a = np.clip((z - f0) / (f1 - f0), 0, 1)[..., None] * 0.85
        col = col * (1 - a) + fc[None, None] * a
    if outline:
        e = np.zeros((H, W), bool)
        e[:, 1:] |= ib[:, 1:] != ib[:, :-1]; e[1:, :] |= ib[1:, :] != ib[:-1, :]
        zz = np.where(zb > 0, 1 / np.maximum(zb, 1e-6), 1e3)
        e[:, 1:] |= np.abs(zz[:, 1:] - zz[:, :-1]) > 0.08 * zz[:, 1:]
        e[1:, :] |= np.abs(zz[1:, :] - zz[:-1, :]) > 0.08 * zz[1:, :]
        col[e] = col[e] * 0.25 + INK * 0.75
    out = np.clip(col, 0, 255).astype(np.uint8)
    for sp in sorted(sprites, key=lambda s: -cam.view(np.array(s['pos']))[2]):
        draw_sprite(out, zb, cam, sp)
    if particles is not None: particles(out, zb, cam)
    if extra: extra(out, zb, cam)
    return out, zb, ib


def draw_sprite(out, zb, cam, sp):
    """sp = dict(img=RGBA, pos=(x,y,z) world point of the anchor, anchor=(ax, ay) px in img, ppm=img px per metre,
    eps=depth tolerance (m)): a billboard facing the camera, depth-tested against the scene"""
    Vc = cam.view(np.array(sp['pos'], np.float32))
    z = float(Vc[2])
    if z <= NEAR: return
    img = sp['img']; ax, ay = sp['anchor']
    k = cam.f / z / sp['ppm']                                  # screen px per image px
    sx, sy = cam.W / 2 + cam.f * Vc[0] / z, cam.H / 2 - cam.f * Vc[1] / z
    h, w = img.shape[:2]
    X0, Y0 = sx - ax * k, sy - ay * k
    x0, x1 = max(int(X0), 0), min(int(X0 + w * k) + 1, out.shape[1])
    y0, y1 = max(int(Y0), 0), min(int(Y0 + h * k) + 1, out.shape[0])
    if x0 >= x1 or y0 >= y1: return
    xs = ((np.arange(x0, x1) + 0.5 - X0) / k).astype(np.int32); ys = ((np.arange(y0, y1) + 0.5 - Y0) / k).astype(np.int32)
    okx = (xs >= 0) & (xs < w); oky = (ys >= 0) & (ys < h)
    xs = np.clip(xs, 0, w - 1); ys = np.clip(ys, 0, h - 1)
    sub = img[ys[:, None], xs[None, :]]
    a = (sub[..., 3] > 127) & oky[:, None] & okx[None, :]
    if sp.get('cut_y') is not None:                               # hide everything below world height cut_y (climbing out of a hatch)
        ycut = ay - (sp['cut_y'] - sp['pos'][1]) * sp['ppm']
        a &= (ys < ycut)[:, None]
    iz = 1.0 / max(z - sp.get('eps', 0.25), 1e-3)
    a &= zb[y0:y1, x0:x1] < iz
    reg = out[y0:y1, x0:x1]
    reg[a] = sub[..., :3][a]


def upscale(img, k=2):
    return np.repeat(np.repeat(img, k, 0), k, 1)


def scaled(cam, k=2):
    """the same camera at k× resolution (for crisp billboards over a low-res world)"""
    c = Cam.__new__(Cam)
    c.pos, c.R, c.W, c.H, c.f = cam.pos, cam.R, cam.W * k, cam.H * k, cam.f * k
    return c


def render_hi(scene, cam, sprites=(), dyn=(), k=2, fog=True, extra_lo=None, extra_hi=None):
    """world at cam resolution (chunky pixels, ink outlines) → upscaled k×; heroes (billboards) drawn at k× resolution on top,
    depth-tested against the upscaled depth buffer. Returns (rgb k×, zb k×, cam k×)."""
    img, zb, ib = render(scene, cam, (), dyn=dyn, fog=fog, extra=extra_lo)
    big = upscale(img, k); zb2 = upscale(zb, k)
    c2 = scaled(cam, k)
    for sp in sorted(sprites, key=lambda s: -c2.view(np.array(s['pos']))[2]):
        draw_sprite(big, zb2, c2, sp)
    if extra_hi: extra_hi(big, zb2, c2)
    return big, zb2, c2


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (u * 6 - 15) + 10)


def cam_at(keys, t, W=540, H=960):
    """keys = [(t, pos, target, fov), ...] → Cam interpolated with smootherstep (constant camera motion between keys)"""
    if t <= keys[0][0]: k0 = k1 = keys[0]; u = 0.0
    elif t >= keys[-1][0]: k0 = k1 = keys[-1]; u = 0.0
    else:
        i = max(j for j in range(len(keys)) if keys[j][0] <= t)
        k0, k1 = keys[i], keys[i + 1]
        u = smooth((t - k0[0]) / max(1e-6, k1[0] - k0[0]))
    L = lambda a, b: tuple(x + (y - x) * u for x, y in zip(a, b))
    return Cam(L(k0[1], k1[1]), L(k0[2], k1[2]), k0[3] + (k1[3] - k0[3]) * u, W, H)
