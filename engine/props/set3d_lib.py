"""Reusable bits for the «Валера и кот 3D» sets (engine/r3d.py): textures, code-drawn signs, furniture built from boxes.
Metres, y up. Each episode's set module composes these."""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
import overlays as O
import paths as P
from props import rusigns as RS

TEX = P.series('valera-i-kot') / 'tex'
INK, RED, BLUE, PAPER = (34, 30, 30), (186, 30, 34), (40, 60, 150), (244, 238, 220)
_T = {}


def tex(name, size=96, colors=48, tint=None):
    k = (name, size, colors, tint)
    if k not in _T:
        f = TEX / f'{name}.png'
        if not f.exists():
            _T[k] = None; return None
        im = Image.open(f).convert('RGB').resize((size, size), Image.BOX)
        if colors: im = im.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
        a = np.array(im)
        if tint is not None: a = np.clip(a.astype(np.float32) * np.array(tint, np.float32), 0, 255).astype(np.uint8)
        _T[k] = a
    return _T[k]


def rgba(im):
    a = np.array(im)
    if a.ndim == 2: a = np.stack([a] * 3, -1)
    if a.shape[-1] == 3: a = np.concatenate([a, np.full(a.shape[:2] + (1,), 255, np.uint8)], -1)
    return a


def plate(w, h, lines, **kw):
    return RS.plate(w, h, lines, **kw)


def wallpaper(c1=(206, 176, 120), c2=(186, 150, 96), dot=(150, 70, 60), size=48):
    """Soviet striped wallpaper with little flowers"""
    im = Image.new('RGB', (size, size), c1); d = ImageDraw.Draw(im)
    for x in range(0, size, 12): d.rectangle([x, 0, x + 5, size], fill=c2)
    for y in range(6, size, 16):
        for x in (9, 33): d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=dot)
    return np.array(im)


def parquet(c1=(150, 96, 56), c2=(126, 78, 44), size=64):
    im = Image.new('RGB', (size, size), c1); d = ImageDraw.Draw(im)
    for i in range(0, size, 16):
        for j in range(0, size, 16):
            if ((i + j) // 16) % 2: d.rectangle([i, j, i + 15, j + 15], fill=c2)
            for k in range(3): d.line([(i, j + 4 + k * 5), (i + 15, j + 4 + k * 5)], fill=tuple(int(v * 0.9) for v in c1))
    return np.array(im)


def noise_tex(base, var=14, size=64, seed=1):
    rng = np.random.default_rng(seed)
    a = np.array(base, np.float32)[None, None] + rng.normal(0, var, (size, size, 1))
    return np.clip(a, 0, 255).astype(np.uint8)


def merge(dst, src_scene):
    """append all meshes of a throwaway scene into one dynamic mesh"""
    m = R.Mesh()
    for mm in src_scene.meshes:
        m.tris += mm.tris; m.cols += mm.cols; m.sids += mm.sids; m.uvs += mm.uvs; m.texs += mm.texs
    return m


def swing_door(x0, x1, z, h, ang, tex_=None, col=(110, 70, 50), hinge='left', y0=0.0, sid=950, thick=0.05):
    """a door leaf as a dynamic mesh: hinged at x0 (left) or x1 (right) at depth z; ang in degrees (+ opens towards +z)"""
    m = R.Mesh()
    w = x1 - x0
    a = math.radians(ang)
    hx = x0 if hinge == 'left' else x1
    sgn = 1 if hinge == 'left' else -1
    ex, ez = hx + sgn * w * math.cos(a), z + w * math.sin(a)
    p = [(hx, y0, z), (ex, y0, ez), (ex, y0 + h, ez), (hx, y0 + h, z)]
    if sgn < 0: p = [p[1], p[0], p[3], p[2]]
    m.quad(*p, col, sid, tex_)
    q = [p[1], p[0], p[3], p[2]]                                   # back side
    m.quad(*q, tuple(int(c * 0.8) for c in col), sid + 1, tex_)
    return m


def lamp_glow(sc, pos, col=(1.0, 0.85, 0.6), rad=6.0, st=1.0):
    sc.lights.append((pos, col, rad, st))


def chair(sc, x, z, col=(120, 80, 50), face=0.0):
    R.box(sc, x - 0.22, 0.42, z - 0.22, x + 0.22, 0.47, z + 0.22, col)
    for dx in (-0.19, 0.17):
        for dz in (-0.19, 0.17): R.box(sc, x + dx, 0, z + dz, x + dx + 0.03, 0.42, z + dz + 0.03, tuple(int(c * 0.7) for c in col))
    R.box(sc, x - 0.22, 0.47, z - 0.24, x + 0.22, 0.95, z - 0.2, col)
