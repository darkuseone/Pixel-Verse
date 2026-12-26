"""Clay modelling for bpy: signed distance fields -> marching cubes (one seamless body, no glued parts), tubes, locks, materials.
Units: metres, z up, a character faces -y in its own space. Colours: '#rrggbb' or sRGB tuples 0..1, stored linear in the 'Col' attribute."""
import math, os, sys
import numpy as np
import bpy, addon_utils
from mathutils import Matrix, Vector
from skimage.measure import marching_cubes

pi = math.pi


# ---------------------------------------------------------------- numbers
def lin(c):
    if isinstance(c, str): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = np.asarray(c, 'f4'); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def mix(a, b, k): return a * (1 - k[..., None]) + b * k[..., None]
def v3(*a): return np.array(a, 'f4')
def nrm(v): v = np.asarray(v, 'f8'); return v / (np.linalg.norm(v) + 1e-12)


def noise(P, f, seed=0):
    """smooth value noise in 0..1 (cheap: sums of sines)"""
    r = np.random.RandomState(seed); s = 0
    for _ in range(5):
        d = nrm(r.normal(size=3)); s = s + np.sin(P @ (d * f * r.uniform(0.7, 1.5)).astype('f4') + r.uniform(0, 6.28))
    return np.clip(0.5 + s / 6.0, 0, 1)


# ---------------------------------------------------------------- signed distances, P = (N, 3)
def ell(P, c, r): q = P - np.asarray(c, 'f4'); r = np.asarray(r, 'f4'); a = np.linalg.norm(q / r, axis=1); b = np.linalg.norm(q / (r * r), axis=1) + 1e-9; return a * (a - 1) / b


def cone(P, a, b, ra, rb, flat=None):
    """a round cone a -> b; returns the distance (flat = (axis vector, k): thinner along the axis)"""
    a = np.asarray(a, 'f4'); b = np.asarray(b, 'f4'); d = b - a; q = P - a
    if flat is not None: n = nrm(flat[0]).astype('f4'); h = q @ n; q = q + np.outer(h * (1 / flat[1] - 1), n)
    t = np.clip(q @ d / (d @ d + 1e-9), 0, 1); return np.linalg.norm(q - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)


def rbox(P, c, h, r): q = np.abs(P - np.asarray(c, 'f4')) - (np.asarray(h, 'f4') - r); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r


def U(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def S(a, b, k): return -U(-a, b, k)                     # a minus b


def clay(f, lo, hi, h):
    lo = np.asarray(lo, 'f4'); n = np.ceil((np.asarray(hi) - lo) / h).astype(int) + 1
    g = [lo[i] + h * np.arange(n[i], dtype='f4') for i in range(3)]; P = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3)
    v, fc, _, _ = marching_cubes(f(P).reshape(n), 0.0); return (v * h + lo).astype('f4'), fc[:, ::-1].astype('i4')


# ---------------------------------------------------------------- meshes
def set_mesh(me, V, F, col=None, uv=None, smooth=True, mats=None):
    """F: (M, k) array or a list of arrays with their own k"""
    Fs = F if isinstance(F, list) else [F]; me.clear_geometry(); me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, 'f4').ravel())
    L = np.concatenate([f.ravel() for f in Fs]).astype('i4'); st = []; o = 0
    for f in Fs: st.append(o + np.arange(len(f)) * f.shape[1]); o += f.size
    st = np.concatenate(st).astype('i4'); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L); me.polygons.add(len(st)); me.polygons.foreach_set('loop_start', st)
    if mats is not None: me.polygons.foreach_set('material_index', np.asarray(mats, 'i4'))
    if uv is not None: u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.asarray(uv, 'f4')[L].ravel() if len(uv) == len(V) else np.asarray(uv, 'f4').ravel())
    if col is not None:
        c = np.ones((len(V), 4), 'f4'); c[:, :3] = col; a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.ravel())
    me.update(calc_edges=True); (me.shade_smooth if smooth else me.shade_flat)()
    return me


def obj(name, V=None, F=None, mat=None, parent=None, **kw):
    me = bpy.data.meshes.new(name)
    if V is not None: set_mesh(me, V, F, **kw)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]):
        if m: me.materials.append(m)
    if parent: o.parent = parent
    return o


def empty(name, parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def move(o, V): o.data.vertices.foreach_set('co', np.asarray(V, 'f4').ravel()); o.data.update()


def merge(parts):
    """[(V, F) | (V, F, col) | (V, F, col, uv)] -> one"""
    V, F, C, T, n = [], {}, [], [], 0
    for p in parts:
        V.append(p[0]); f = p[1]
        for q in (f if isinstance(f, list) else [f]): F.setdefault(q.shape[1], []).append(q + n)
        if len(p) > 2 and p[2] is not None: C.append(np.broadcast_to(p[2], p[0].shape))
        if len(p) > 3 and p[3] is not None: T.append(p[3])
        n += len(p[0])
    return np.concatenate(V), [np.concatenate(f) for f in F.values()], (np.concatenate(C) if C else None), (np.concatenate(T) if T else None)


def grid_faces(n, m, wrap=True):
    """n rings of m points"""
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m if wrap else m - 1), indexing='ij'); k = (j + 1) % m
    return np.stack([i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j], -1).reshape(-1, 4).astype('i4')


def ball(r=1.0, c=(0, 0, 0), n=20, m=28):
    th = np.linspace(0, pi, n); ph = np.linspace(0, 2 * pi, m, endpoint=False); T, H = np.meshgrid(th, ph, indexing='ij')
    V = np.stack([np.sin(T) * np.cos(H), np.sin(T) * np.sin(H), np.cos(T)], -1).reshape(-1, 3) * np.asarray(r) + np.asarray(c)
    return V.astype('f4'), grid_faces(n, m)[:, ::-1]


def sweep(C, R, m=16, up=(0, 0, 1), flat=1.0, cap=True):
    """a tube through the points C (n, 3) with radii R; returns V, F, uv (u around, v = length in metres)"""
    C = np.asarray(C, 'f8'); n = len(C); R = np.broadcast_to(np.asarray(R, 'f8'), (n,)); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    u = np.cross(np.cross(T[0], up), T[0]); u = nrm(u if np.linalg.norm(u) > 1e-6 else np.cross(T[0], (1, 0, 0.1))); ph = np.linspace(0, 2 * pi, m + 1); V, uv = [], []
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    for i in range(n):
        u = nrm(u - T[i] * (u @ T[i])); w = np.cross(T[i], u)
        V.append(C[i] + R[i] * (np.outer(np.sin(ph), w) + flat * np.outer(np.cos(ph), u))); uv.append(np.stack([ph / (2 * pi), np.full(m + 1, ln[i])], 1))
    V = np.concatenate(V); F = [grid_faces(n, m + 1, False)]
    if cap: k = (n - 1) * (m + 1); F += [np.arange(m)[None, ::-1].astype('i4'), (k + np.arange(m))[None].astype('i4')]
    return V.astype('f4'), F, np.concatenate(uv).astype('f4')


def curve(P, n=20):
    """Catmull-Rom through the points"""
    P = np.asarray(P, 'f8'); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []; k = len(P) - 1
    for t in np.linspace(0, k, n):
        i = min(int(t), k - 1); u = t - i; a, b, c, d = Q[i:i + 4]; out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


def lock(p, d, nr, L, w, curl=0.25, flat=0.55, n=7, m=8, fat=0.35):
    """a clay strand: starts at p along d, leaves the surface along nr and curls back"""
    d = nrm(d); nr = nrm(nr - d * (np.asarray(nr) @ d)); t = np.linspace(0, 1, n); C = np.asarray(p) + np.outer(t * L, d) + np.outer(L * curl * np.sin(t * pi * 0.85), nr)
    R = w * (np.sin(np.clip(t * (1 - fat) + fat, 0, 1) * pi) ** 0.7 + 0.04); R[-1] = w * 0.06
    V, F, _ = sweep(C, R, m, up=nr, flat=flat); return V, F


def rlathe(prof, m=40, cap=True):
    """prof = [(z, half x, half y front, half y back)] -> a body of superelliptic rings; uv in metres"""
    ph = np.linspace(0, 2 * pi, m + 1); V, uv = [], []; ln = 0; pz = None
    for z, a, f, b in prof:
        c, s = np.cos(ph), np.sin(ph); e = 0.86; x = a * np.sign(c) * np.abs(c) ** e; y = np.where(s < 0, f, b) * np.sign(s) * np.abs(s) ** e
        if pz is not None: ln += math.hypot(z - pz[0], a - pz[1])
        pz = (z, a); V.append(np.stack([x, y, np.full(m + 1, z)], 1)); uv.append(np.stack([ph / (2 * pi), np.full(m + 1, ln)], 1))
    n = len(prof); F = [grid_faces(n, m + 1, False)]
    if cap: k = (n - 1) * (m + 1); F += [np.arange(m)[None, ::-1].astype('i4'), (k + np.arange(m))[None].astype('i4')]
    return np.concatenate(V).astype('f4'), F, np.concatenate(uv).astype('f4')


def spline_prof(K, n):
    K = np.asarray(K, 'f8'); return curve(K, n)


# ---------------------------------------------------------------- materials
_IM = {}


def image(name, a, data=False):
    """numpy (h, w, 3) 0..1, row 0 = top"""
    if name in _IM: return _IM[name]
    a = np.asarray(a, 'f4'); a = np.repeat(a[..., None], 3, 2) if a.ndim == 2 else a; h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, float_buffer=data)
    im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; b = np.ones((h, w, 4), 'f4'); b[..., :3] = a[::-1]; im.pixels.foreach_set(b.ravel()); im.pack(); _IM[name] = im
    return im


def mat(name, col='#ffffff', rough=0.55, bump=None, img=None, himg=None, scale=(1, 1), sss=0.0, sheen=0.0, metal=0.0, coat=0.0, emit=0.0, alpha=1.0, trans=0.0, hstr=0.4, hdist=0.002):
    """col: a colour or 'Col' (vertex colours); img / himg: colour / height images on the UV; bump = (noise scale, strength, distance)"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); I = b.inputs
    if img is not None or himg is not None:
        uv = N.new('ShaderNodeUVMap'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (*scale, 1); K.new(uv.outputs[0], mp.inputs[0])
    if img is not None:
        t = N.new('ShaderNodeTexImage'); t.image = img; K.new(mp.outputs[0], t.inputs[0]); c = t.outputs[0]; K.new(c, I['Base Color'])
        if emit: K.new(c, I['Emission Color'])
    elif isinstance(col, str) and col == 'Col':
        t = N.new('ShaderNodeAttribute'); t.attribute_name = 'Col'; K.new(t.outputs[0], I['Base Color'])
        if emit: K.new(t.outputs[0], I['Emission Color'])
    else:
        I['Base Color'].default_value = (*lin(col), 1)
        if emit: I['Emission Color'].default_value = (*lin(col), 1)
    I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = 0.08
    I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = 0.5; I['Emission Strength'].default_value = emit; I['Alpha'].default_value = alpha; I['Transmission Weight'].default_value = trans
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (1, 0.35, 0.2); I['Subsurface Scale'].default_value = 0.02
    if emit: m.cycles.emission_sampling = 'NONE'                     # the lamps light the room, glowing things only glow (3x less noise)
    out = None
    if himg is not None:
        t = N.new('ShaderNodeTexImage'); t.image = himg; K.new(mp.outputs[0], t.inputs[0]); q = N.new('ShaderNodeBump'); q.inputs['Strength'].default_value = hstr; q.inputs['Distance'].default_value = hdist; K.new(t.outputs[0], q.inputs['Height']); out = q
    if bump:
        co = N.new('ShaderNodeTexCoord'); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bump[0]; t.inputs['Detail'].default_value = 3; K.new(co.outputs['Object'], t.inputs['Vector'])
        q = N.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump[1]; q.inputs['Distance'].default_value = bump[2] if len(bump) > 2 else 0.002; K.new(t.outputs[0], q.inputs['Height'])
        if out: K.new(out.outputs[0], q.inputs['Normal'])
        out = q
    if out: K.new(out.outputs[0], I['Normal'])
    return m


# ---------------------------------------------------------------- scene, light, camera
def setup(w, h, spp=16, threads=0, engine='CYCLES'):
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); s = bpy.context.scene; r = s.render; r.engine = engine
    if engine == 'CYCLES':
        c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False; c.use_light_tree = False; c.adaptive_threshold = 0.06; c.adaptive_min_samples = 6; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_quality = 'BALANCED'; c.denoising_prefilter = 'FAST'
        c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 4; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 1.0; r.use_persistent_data = True
    if threads: r.threads_mode = 'FIXED'; r.threads = threads
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 15
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = 0.0
    wd = bpy.data.worlds.new('W'); s.world = wd; wd.use_nodes = True; bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (*lin('#ffe2c4'), 1); bg.inputs[1].default_value = 0.35
    cd = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cd); s.collection.objects.link(co); s.camera = co; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_start = 0.02
    return s


def aim(p, t, roll=0.0):
    """camera / light matrix: at p, looking at t"""
    q = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); return Matrix.Translation(Vector(p)) @ q @ Matrix.Rotation(roll, 4, 'Z')


def camera(p, t, fov=38, focus=None, blur=0.0, roll=0.0):
    c = bpy.context.scene.camera; c.matrix_world = aim(p, t, roll); d = c.data; d.angle = math.radians(fov); d.dof.use_dof = blur > 0
    if blur: d.dof.focus_distance = float(focus if focus is not None else np.linalg.norm(np.subtract(p, t))); d.dof.aperture_fstop = 1.0 / blur


def area(p, t, size, power, col='#ffffff', sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.size = size; l.color = lin(col)
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('a', l); bpy.context.scene.collection.objects.link(o); o.matrix_world = aim(p, t); o.visible_camera = False; return o


def point(p, power, col='#ffb060', r=0.08):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = power; l.shadow_soft_size = r; l.color = lin(col); o = bpy.data.objects.new('p', l); bpy.context.scene.collection.objects.link(o); o.location = p; return o


def render(path): r = bpy.context.scene.render; r.filepath = str(path); bpy.ops.render.render(write_still=True)


def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def Rz(a): return Matrix.Rotation(a, 4, 'Z')
def Rx(a): return Matrix.Rotation(a, 4, 'X')
def Ry(a): return Matrix.Rotation(a, 4, 'Y')
def Sc(x, y=None, z=None): return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))


def frame(o, y, z):
    """matrix with origin o, local +y along y, local +z near z"""
    y = nrm(y); x = nrm(np.cross(y, z)); z = np.cross(x, y); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, o; return Matrix(M.tolist())


def ap(M, V): A = np.array(M); V = np.asarray(V); return V @ A[:3, :3].T + A[:3, 3]
