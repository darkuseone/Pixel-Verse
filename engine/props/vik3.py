"""«Валера и кот» S03 — shared episode kit (E02+): acts for depth25.shot25, placement of close-ups, live faces, Valera with the
sculpted S03 body, snowfall, and the festive final grade (owner 29.11.2026: brighter, more colour, atmosphere, detail).
Usage in an episode:
    import vik3 as V
    KIT = V.Kit(EPI, TL.T0, world, bg_path, light_fn, faces={'valera': [(t, 'panic'), ...]})
    big = KIT.frame([acts], cx, cy, Z, t, par=(…), …)"""
import math
import numpy as np
import stage as ST
from stage import Chars, Light
import depth25 as D25
from cam25 import kick
from props import folk as F
from props import mimic as M
from props import bytfx as B
from props import vikfest as VF

ST.px_for_zoom = lambda Z: 1                  # hero pixel = 3 screen px at any zoom


class Act:
    def __init__(s, fn, wx, wy, near=None):
        s.fn, s.wx, s.wy = fn, wx, wy
        if near is not None: s.near = near

    def __call__(s, CH, v): s.fn(CH, v)


def place(cx, cy, Z, hx, hy, un, flip=True, h=21.3):
    """feet (world) so that the head lands at logical (hx, hy) of view_at(world, cx, cy, Z, 180, 320)"""
    wx, wy = cx + (hx - 180) / Z, cy + (hy - 320) / Z
    return wx + (1.6 * un if flip else -1.6 * un), wy + h * un


def head_px(x, y, un, v, flip=True, h=21.3):
    return v.opt(x - (1.6 * un if flip else -1.6 * un), y - h * un)


class Kit:
    def __init__(s, epi, T0, world, bg_path, light, faces=None, twinkle=True, snow=True, festive=True):
        s.epi, s.T0, s.W, s.light = epi, T0, world, light
        s.DEP = D25.of(world, bg_path)
        s.faces = {k: M.Face([(T0[n] + dt if isinstance(n, str) else n, e) for n, dt, e in tr], (F.VX,), seed=i + 2)
                   for i, (k, tr) in enumerate((faces or {}).items())}
        s.tw, s.snow, s.fest = twinkle, snow, festive

    # ------------------------------------------------------------ voices / faces
    def mouth(s, who, t, k=1.7): return M.mouth(s.epi.talk, who, t, k)

    def vface(s, t, base=(-0.4, 0.0), who='valera'):
        m = s.mouth(who, t)
        FC = s.faces[who]
        E = FC.speak(t, m); E['blink'] = 1.0 if FC.blink(t) else 0.0
        return E, m, FC.look(t, base)

    def cat_lid(s, t, base=0.55):
        m = s.mouth('cat', t, 2.0)
        return (1.0 if (t % 4.3) < 0.1 else max(0.25, base - 0.25 * m)), m

    # ------------------------------------------------------------ acts
    def valera(s, x, y, un, t, pose='stand', flip=True, base=(-0.4, 0.0), near=None, outfit='home', **kw):
        E, m, lk = s.vface(t, base)
        kw.setdefault('cold', 0.0)
        y_ = y + M.bob(t, m) * un * 0.06
        P = F.VPOSE[pose] if isinstance(pose, str) else pose

        def fn(CH, v):
            F.valera(CH, v.cam(x, y_, un, flip=flip), P, t, m, E, outfit, look=lk, body='s3', **kw)
        return Act(fn, x, y, near)

    def cat(s, x, y, un, t, pose='loaf', base=0.55, look=(0.0, 0.0), near=None, tint=None, expr='deadpan'):
        lid, m = s.cat_lid(t, base)

        def fn(CH, v):
            F.cat(CH, v.cam(x, y, un), t=t, pose=pose, mouth=m, lid=lid, look=look, tint=tint, expr=expr)
        return Act(fn, x, y, near)

    def draw(s, fn, x, y, near=None): return Act(fn, x, y, near)

    # ------------------------------------------------------------ frame
    def fx_snow(s, t, dens=70, extra=None, box=(0, 0, 1280, 720)):
        def fx_(big, v):
            if s.snow and dens:
                FX = Chars(); B.falling_snow(FX, v, t, *box, n=dens, speed=34); FX.comp(big)
            if extra: extra(big, v)
        return fx_

    def frame(s, acts, cx, cy, Z, t, par=(0.0, 0.0), dof_k=34.0, pre=None, extra=None, hits=(), focus=None, back=(), dens=70,
              eps=0.045, bokeh=10, haze=((196, 210, 236), 0.22), rays=None, warm=0.12, sat=1.28):
        def pre_(big, v):
            if s.tw: VF.twinkle(big, v, s.W, t)
            if pre: pre(big, v)
        big = D25.shot25(s.W, s.light, cx, cy, Z, s.DEP, acts=acts, back=back, par=par, dof_k=dof_k, focus=focus, pre=pre_, eps=eps,
                         haze_=haze, rays_=rays, fx_=s.fx_snow(t, dens, extra), sx=180, sy=320, t=t, kick=kick(t, list(hits)))
        if s.fest: VF.festive(big, t, bokeh=bokeh, warm=warm, sat=sat)
        return big


def shadows(*items, a=0.32):
    def pre(big, v):
        for (x, y, rx) in items: ST.shadow(big, v, x, y, rx, rx * 0.16, a)
    return pre
