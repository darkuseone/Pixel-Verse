"""gl3d — render an r3d.Scene with three.js (headless Chromium, WebGL2/SwiftShader) instead of the numpy rasteriser (owner 19.12.2026:
«a proper 3D world: three.js, rich coloured textures, light; the camera never parks»).

    import r3d as R, gl3d
    gl3d.enable(light=dict(...))          # every r3d.render() now draws the world through three.js
    ... R.render_hi(scene, cam, sprites)  # unchanged: billboards (pixel heroes) are depth-tested against three.js depth

What three.js adds over r3d: per-pixel Lambert light, a key light with soft shadow maps (furniture shadows on the floor and walls),
point lights (lamps, garlands, TV), hemisphere ambient, ACES tone mapping, real fog, mip-mapped textures, blob shadows under the
billboards. By default the world stays chunky: it is rendered at 540×960 and upscaled ×2 (nearest), heroes are drawn at 1080×1920
on top. enable(hi=2) (20.12.2026): the world is rendered at 1080×1920 with MSAA, ink outlines are anti-aliased (r3d._post); the
pixel look then lives in the nearest-filtered textures and the heroes.

Scene options (scene.gl = dict(...), all optional):
  key=dict(type='sun'|'spot', pos=(x,y,z), target=(x,y,z), color=(r,g,b) 0..1, intensity=, size= (sun shadow box half-size),
           angle= penumbra= (spot)), hemi=((sky rgb), (ground rgb), intensity), amb=((rgb), intensity),
  fill=dict(pos=, color=, intensity=), points=[dict(pos=, color=, intensity=, distance=)], exposure=1.0, pbr=False,
  cast_max=4.0 (triangles larger than this, m², do not cast shadows: walls, floors, ceilings), emissive={sid: strength}
Setup: `cd engine/gl3d && npm install` (three@0.170.0); Chromium comes with the pre-installed Playwright."""
import base64
import io
import json
import math
import os
import struct
import subprocess
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DMAX = 80.0
_ON = None            # global options when enabled
_WORLDS = {}          # id(scene) -> GLWorld
HI = 1                # >1: the world itself is rendered at k× (1080×1920) with MSAA instead of 540×960 upscaled (owner 20.12.2026: «чище»)
LIGHTS = {}           # per-frame light overrides: points=[intensity|None...], key=, hemi=, spot=dict(pos, target, intensity, color, angle)


def _f32(a):
    return base64.b64encode(np.ascontiguousarray(a, np.float32).tobytes()).decode()


def _png(img):
    b = io.BytesIO(); Image.fromarray(np.ascontiguousarray(img)).save(b, 'PNG', compress_level=1)
    return base64.b64encode(b.getvalue()).decode()


def _lin(c):
    return np.power(np.clip(np.asarray(c, np.float32) / 255.0, 0, 1), 2.2)


def _jd(o):
    if isinstance(o, np.ndarray): return o.tolist()
    if isinstance(o, (np.floating, np.integer, np.bool_)): return o.item()
    raise TypeError(type(o))


class _Bridge:
    def __init__(s):
        s.p = subprocess.Popen(['node', os.path.join(HERE, 'gl3d', 'server.cjs')], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               cwd=os.path.join(HERE, 'gl3d'))
        s._read()                                                     # {ready: true}
        s.n = 0

    def _read(s):
        h = s.p.stdout.read(4)
        if len(h) < 4: raise RuntimeError('gl3d: renderer died')
        n = struct.unpack('<I', h)[0]
        buf = bytearray()
        while len(buf) < n:
            chunk = s.p.stdout.read(n - len(buf))
            if not chunk: raise RuntimeError('gl3d: short read')
            buf += chunk
        return bytes(buf)

    def call(s, op, arg, raw=False):
        s.n += 1
        s.p.stdin.write((json.dumps(dict(id=s.n, op=op, arg=arg), default=_jd) + '\n').encode()); s.p.stdin.flush()
        b = s._read()
        if raw: return b
        r = json.loads(b)
        if 'error' in r: raise RuntimeError('gl3d: ' + r['error'])
        return r.get('ok')

    def close(s):
        try:
            s.p.stdin.write(b'{"op":"quit"}\n'); s.p.stdin.flush(); s.p.wait(5)
        except Exception:
            s.p.kill()


def _groups(tris, cols, sids, uvs, texs, cast_max, texreg, emissive):
    """split triangles into draw groups by (texture, casts-shadow, emissive)"""
    T = np.asarray(tris, np.float32).reshape(-1, 3, 3)
    area = 0.5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    buckets = {}
    for k in range(len(T)):
        tex = texs[k]
        tk = id(tex) if tex is not None else 0
        if tex is not None and tk not in texreg:
            alpha = tex.shape[-1] == 4 and bool((tex[..., 3] < 128).any())
            img = tex if tex.shape[-1] == 4 else np.dstack([tex, np.full(tex.shape[:2], 255, np.uint8)])
            texreg[tk] = dict(png=_png(img.astype(np.uint8)), alpha=alpha)
        em = emissive.get(int(sids[k]), 0.0)
        key = (tk, bool(area[k] <= cast_max), em)
        buckets.setdefault(key, []).append(k)
    out = []
    for (tk, cast, em), ks in buckets.items():
        ks = np.array(ks)
        pos = T[ks].reshape(-1, 3)
        if tk:
            col = np.ones((len(ks) * 3, 3), np.float32)
        else:
            col = np.repeat(_lin(np.asarray(cols, np.float32)[ks]), 3, 0)
        uv = np.zeros((len(ks), 3, 2), np.float32)
        for j, k in enumerate(ks):
            if uvs[k] is not None: uv[j] = np.asarray(uvs[k], np.float32)
        sid = np.repeat(np.asarray(sids, np.float32)[ks], 3)
        g = dict(n=int(len(ks)), pos=_f32(pos), col=_f32(col), uv=_f32(uv.reshape(-1, 2)), sid=_f32(sid), cast=cast, emis=em)
        if tk:
            g['tex'] = str(tk); g['png'] = texreg[tk]['png']; g['alpha'] = texreg[tk]['alpha']
        out.append(g)
    return out


class GLWorld:
    def __init__(s, scene, W=540, H=960, opts=None):
        s.scene, s.W, s.H = scene, W, H
        o = dict(_ON or {}); o.update(getattr(scene, 'gl', None) or {}); o.update(opts or {})
        s.o = o
        s.br = _Bridge()
        s.texreg = {}                   # textures already sent (id → png); the page caches them by id as well
        s.sent = set()
        S = scene.compile()
        tris, cols, sids = S['T'], S['C'], S['I']
        lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
        s.center, s.extent = (lo + hi) / 2, float(np.max(hi - lo))
        groups = _groups(tris, cols, sids, S['UV'], S['TX'], o.get('cast_max', 4.0), s.texreg, o.get('emissive', {}))
        for g in groups:
            if 'tex' in g: s.sent.add(g['tex'])
        fog = None
        if scene.fog is not None and o.get('fog', True):
            fc, f0, f1 = scene.fog
            fog = [float(fc[0]), float(fc[1]), float(fc[2]), float(f0), float(f1)]
        spec = dict(W=W, H=H, sky=[int(c) for c in scene.sky], fog=fog, groups=groups, light=s._light(),
                    exposure=o.get('exposure', 1.0), pbr=o.get('pbr', False), aa=o.get('aa', False), tone=o.get('tone', 'aces'))
        s.info = s.br.call('scene', spec)

    def _light(s):
        o, sc = s.o, s.scene
        c = [float(x) for x in s.center]
        sun = np.asarray(sc.sun, np.float32)
        key = dict(type='sun', pos=[c[0] + sun[0] * 25, c[1] + sun[1] * 25, c[2] + sun[2] * 25], target=c, color=[1.0, 0.93, 0.82],
                   intensity=2.6 * sc.diff / 0.55, size=max(4.0, s.extent * 0.6), far=60)
        key.update(o.get('key', {}))
        L = dict(hemi=o.get('hemi', [[1.0, 0.96, 0.9], [0.42, 0.36, 0.3], 1.3 * sc.amb / 0.55]), key=key)
        if 'amb' in o: L['amb'] = o['amb']
        if 'fill' in o: L['fill'] = o['fill']
        pts = list(o.get('points', []))
        if o.get('auto_points', True):
            for (p, lc, rad, st) in sc.lights:
                pts.append(dict(pos=[float(x) for x in p], color=[float(x) for x in lc], intensity=float(st) * 6.0, distance=float(rad) * 1.6))
        for q in pts: q.setdefault('distance', 0); q.setdefault('intensity', 1.0)
        L['points'] = pts
        return L

    def _dyn_key(s, m):
        k = 'd%d' % id(m)
        if k not in s.sent:
            g = _groups(m.tris, m.cols, m.sids, m.uvs, m.texs, s.o.get('cast_max', 4.0), s.texreg, s.o.get('emissive', {}))
            s.br.call('dyn', dict(key=k, groups=g))
            s.sent.add(k)
        return k

    def render(s, cam, dyn=(), blobs=(), lights=None):
        """→ (colour float32 H×W×3 0..255, inverse depth H×W, surface id H×W) in the r3d conventions"""
        R_ = cam.R
        pos = [float(x) for x in cam.pos]
        fwd = R_[2]; up = R_[1]
        tgt = [pos[i] + float(fwd[i]) for i in range(3)]
        fov = math.degrees(2 * math.atan((cam.H / 2) / cam.f))
        dl = [dict(key=s._dyn_key(m), off=[float(x) for x in off]) for m, off in dyn if m.tris]
        f = dict(pos=pos, target=tgt, up=[float(x) for x in up], fov=fov, dyn=dl,
                 blobs=[[float(v) for v in b] for b in blobs][:16], L=lights if lights is not None else (LIGHTS or {}))
        raw = s.br.call('frame', f, raw=True)
        W, H = s.W, s.H
        a = np.frombuffer(raw, np.uint8)
        col = a[:W * H * 4].reshape(H, W, 4)[::-1, :, :3].astype(np.float32)
        inf = a[W * H * 4:].reshape(H, W, 4)[::-1].astype(np.int32)
        ib = inf[..., 0] * 256 + inf[..., 1]
        d = (inf[..., 2] * 256 + inf[..., 3]).astype(np.float32) / 65535.0 * DMAX
        zb = np.where(ib > 0, 1.0 / np.maximum(d, 1e-3), 0.0).astype(np.float32)
        return col, zb, ib

    def close(s):
        s.br.close()


def enable(hi=1, **opts):
    """route r3d.render through three.js; opts are defaults for every scene (overridden by scene.gl).
    hi=2: render the world at full 1080×1920 with 4× MSAA (no crawling thin lines, no flickering seams); ids/depth stay exact"""
    global _ON, HI
    HI = int(hi)
    if HI > 1: opts.setdefault('aa', True)
    _ON = opts
    import r3d
    r3d.GL = world


def disable():
    global _ON
    _ON = None
    import r3d
    r3d.GL = None


def world(scene, W, H):
    k = (id(scene), W, H)
    w = _WORLDS.get(k)
    if w is None:
        w = _WORLDS[k] = GLWorld(scene, W, H)
    return w


def blobs_for(sprites, r=0.3):
    """soft contact shadows under standing billboards: (x, y, z, rx, rz)"""
    out = []
    for sp in sprites:
        if not sp.get('shadow', 'ppm' in sp and 'mid' in sp): continue
        x, y, z = sp['pos']
        rr = sp.get('shadow_r', r)
        out.append((x, y, z, rr, rr * 0.75))
    return out
