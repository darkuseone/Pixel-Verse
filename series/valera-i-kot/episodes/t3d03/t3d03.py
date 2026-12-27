"""T3D-3 «Зина со мной»: a mouse eats at the table, the cat defends it."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[3] / "engine"), str(HERE)]
import numpy as np
import timeline as TL
from toy.kit import *
from toy.core import *
from toy import cast as C, flat, room as R, kit
from toy.more import *

ZP, CP, VP = (-1.47, -.20, .7465), (-1.88, .16, .7465), (-.74, -.12)                                              # on the table: Zina, the cat; Valera to the right of it
SIT = ((-.10, -.20, 0), (.10, -.20, 0))


class Film(kit.Film):
    def build(s):
        s.vo = Voices(s.TL); s.v, s.c, s.z, s.k = C.Valera(), C.Cat(), Mouse(), flat.Kitchen()
        for o in s.k.objs:
            if o.name.startswith(('mand', 'bowl2')): o.hide_render = True
        s.saus = Sausage(); s.saus.put(T(-1.80, -.22, .749) @ Rz(.25)); s.fork = empty('fork'); st = mat('steel', '#c8ced6', .25, metal=.9); obj('fk', *merge([sweep([(0, 0, 0), (0, .16, 0)], .006, 7)[:2]] + [sweep(curve([(0, .15, 0), (x, .18, 0), (x, .24, 0)], 6), .004, 6)[:2] for x in (-.016, 0, .016)])[:2], st, s.fork)
        s.j1, s.j2 = Mustard('ОСТРАЯ'), Mustard('ОБЫЧНАЯ', '#f2d040', '#1c8c3a'); V = np.array([[x, 0, z] for z in np.linspace(0, -.34, 12) for x in np.linspace(-.11, .11, 9)], 'f4'); V[:, 1] = .012 * np.sin(V[:, 0] * 60 + V[:, 2] * 8); s.tw = obj('towel', V, grid_faces(12, 9, False), mat('towel', '#ffffff', .9, sheen=.4)); md = s.tw.modifiers.new('t', 'SOLIDIFY'); md.thickness = .012

    def pose(s, name, u, n, t, i):
        q = u / n; v, c, eV, eC = s.actors(t); eM = s.vo.loud('tamara', t); chew = 1 if sin(t * 15) > .2 else 0; mm = {1: 0, 2: 1, 3: 2, 4: 3}[max(1, s.vo.talk('tamara', t, 1))] or (chew if name not in ('order', 'waiter') else 0); yz = 12; jars = towel = False; slc = True; fk = False
        z = dict(x=ZP[0], y=ZP[1], z=ZP[2], yaw=yz, mouth=mm, head=(-18, -4 + 3 * sin(t * 15), 3 * sin(t * 3)), look=(-10, -8), lid=.35, hr=(-.10, -.25, .23), hl=(.07, -.25, .22), tail=t)
        c.update(x=CP[0], y=CP[1], z=CP[2], yaw=24, bob=-.09, feet=SIT, pr=(-.17, -.10, .10), pl=(.16, -.12, .12), lid=.55, low=.2)
        v.update(x=VP[0], y=VP[1], yaw=-42, hr=(-.33, -.22, .45), hl=(.34, -.08, .44)); WIDE = ((-1.02, -2.52, 1.38), (-1.28, -.05, 1.08), 62, 0); cam = WIDE
        if name == 'hook':                                   # who is where: the cat, the mouse with the sausage, Valera
            k = pop(0, .2, u); j = .05 * abs(sin(u * 11)) * (u < 1.3); v.update(bob=j, yaw=-48, lean=6, head=(-6 + 5 * sin(u * 14), -8 + 9 * eV, 4 * sin(u * 9)), wide=1.0, lid=.0, brow=1.0, angry=-.3, look=(-6, -12), mouth=max(3, s.vo.talk('valera', t, 3)), hr=lerp((-.33, -.2, .45), loc((*VP, .0), -48, (-1.18, -.22, 1.06)), k), hl=(.30, -.10, 1.02 + .04 * sin(u * 20)), hands=('point', 'open'), wdir=((-.05, -1, -.15), (.3, 0, 1)), palm=((0, 0, -1), (0, -1, 0)))
            c.update(head=(-10, 2, 6), lid=.62, brow=-.1, look=(-10, 0)); cam = ((-1.02 - .04 * q, -2.52 + .16 * q, 1.38), (-1.28, -.05, 1.08), 62 - 3 * q, 0)
        elif name == 'lazy':                                 # looks everywhere but there; she chews right next to him
            k = s01(.1, .45, u) * (1 - s01(.75, 1.0, u)); a = s01(.9, 1.4, u); c.update(head=(-34 + 40 * a, 6 + 10 * k, 8 * k), lid=.55 + .4 * k, mouth=4 if k > .5 else s.vo.talk('cat', t, 1), brow=.7 * k + .4 * a, look=(-8 + 14 * a, 6), pr=lerp((-.17, -.10, .10), (-.12, -.22, .40), k)); cam = ((-1.42 - .05 * q, -1.62, 1.26), (-1.66, .0, 1.12), 45, 0)
        elif name == 'there':
            sh = .02 * sin(u * 26); v.update(x=-.62, y=-.10, yaw=-58, lean=20, head=(16 + 4 * sin(u * 8), -14 + 8 * eV, -6), angry=1., brow=.1, wide=.7, lid=.05, look=(-6, -10), hr=loc((-.62, -.10, 0), -58, (-1.14 + sh, -.36, .98)), hl=(.32, -.2, .55), hands=('point', 'open'), wdir=((.0, -1, .0), None), mouth=max(2, s.vo.talk('valera', t, 2)))
            z.update(head=(26, 0 + 3 * sin(t * 15), 0), look=(14, 6), lid=.45); c.update(head=(6, 0, 4), lid=.6, look=(6, -2)); cam = ((-1.08 - .03 * q, -2.02 + .06 * q, 1.16), (-1.10, -.15, 1.08), 51, 0)
        elif name == 'zina':                                 # a warm hug
            k = s01(.25, .6, u); c.update(x=-1.72, y=.02, yaw=14, lean=4, head=(8, 6 + 4 * eC, 12 * k), lid=.30, low=.35, brow=.9, look=(8, -6), mouth=max(s.vo.talk('cat', t, 1), 1), pl=lerp((.16, -.12, .12), (.26, -.10, .30), k), pr=(-.16, -.16, .30 + .05 * sin(u * 8))); z.update(x=-1.42, y=-.10, yaw=4, head=(-6, 2 + 3 * sin(t * 15), -10 * k), look=(0, 0), lid=.4); cam = ((-1.50, -1.62 + .1 * q, 1.18), (-1.58, .0, 1.06), 42, 0)
        elif name == 'eat':                                  # «Мужчина, не орите»
            z.update(yaw=34, head=(-6 + 6 * sin(u * 2), 8 + 2 * eM, 5), look=(6, 8), lid=.50, low=.25, hr=(-.13, -.20, .20), hl=(.12, -.22, .24 + .03 * sin(u * 7))); c.update(x=-1.80, y=.14); cam = ((-1.02 - .05 * q, -1.0, 1.06), (-1.46, -.18, .96), 34, 0)
        elif name == 'stare':
            tw = 1 if .32 < u < .38 or .48 < u < .54 else 0; v.update(bob=0, head=(-2, -2, -4 * q), lid=(.48 + .3 * tw, .5), low=.3, brow=(-.1, .15 + .2 * tw), look=(-4, -4), mouth=1); cam = front(VP, -42, 14, 1.45 - .12 * q, 1.14, 1.10, 40)
        elif name == 'must':
            sh = .03 * sin(u * 24); v.update(yaw=-46, lean=10, head=(-8 + 4 * sin(u * 16), 0 + 8 * eV, 5 * sin(u * 11)), angry=1.1, wide=.9, lid=.0, brow=.0, look=(-6, 0), hr=(-.26, -.42, .72 + sh), hl=(.30, -.40, .74 - sh), palm=((1, 0, 0), (-1, 0, 0)), wdir=((0, -1, .2), (0, -1, .2)), mouth=max(3, s.vo.talk('valera', t, 3))); c.update(head=(30, 0, 0), look=(12, 0), lid=.45); cam = ((-1.12, -2.12 + .1 * q, 1.32), (-1.10, -.08, 1.14), 52, 0)
        elif name == 'sick':                                 # insulted to the bottom of his soul
            k = pop(0, .18, u); c.update(yaw=34, lean=6 * k, head=(6 + 5 * sin(u * 13), 6 + 8 * eC, -5 * sin(u * 9)), lid=.05, wide=.9, brow=(1.1, .6), angry=.5, pupil=.35, look=(8, 2), mouth=max(3, s.vo.talk('cat', t, 3)), pr=(-.06, -.20, .27), pl=(.24, -.16, .40 + .04 * sin(u * 18))); z.update(yaw=20, head=(30, 4, 0), look=(10, 6), lid=.3, mouth=0); cam = ((-1.32, -1.50, 1.24), (-1.70, .02, 1.16), 43, 0)
        elif name == 'ask':
            fk = True; slc = False; h = .06 * max(0, sin(u * 14)); z.update(yaw=30, head=(4, 8, -4), look=(8, 10), lid=.55, low=.3, hl=(.17, -.16, .22 + h), hr=(-.13, -.16, .12)); cam = ((-1.08, -1.06, 1.05), (-1.46, -.18, .96), 35, 0)
        elif name == 'order':                                # two bosses, one soldier
            p = s01(1.0, 1.25, u); c.update(yaw=30, lean=8, head=(8, 4 + 8 * eC, 4 * sin(u * 8)), lid=.32, brow=(.2, .9), angry=.9, look=(10, 2), mouth=max(2, s.vo.talk('cat', t, 2)), pl=lerp((.10, -.20, .55), (.27, -.10, .36), p), pr=(-.17, -.10, .12)); z.update(yaw=30, head=(8, 6, 4), look=(10, 8), lid=.5, hr=(-.09, -.15, .20), hl=(.09, -.15, .20), mouth=0); slc = False
            v.update(yaw=-60, head=(6, -6, 0), brow=.6, lid=.25, look=(-6, -4), mouth=1); cam = ((-1.05, -2.36 + .1 * q, 1.34), (-1.26, -.05, 1.07), 58, 0)
        elif name == 'sad':
            v.update(yaw=-34, bob=-.03 * q, head=(-4, -14 * s01(.1, .7, u), -6), lid=.55, low=.35, brow=(.9, .9), angry=-.9, look=(-4, -10), mouth=s.vo.talk('valera', t, 1)); cam = front(VP, -34, 10, 1.42, 1.10, 1.08, 41); slc = False
        else:                                                # the waiter
            jars = towel = True; slc = False; b = 14 + 8 * s01(.1, .5, u); v.update(x=-.80, y=-.14, yaw=-22, lean=b * .55, head=(-14, 4 + 5 * eV, 6 * sin(u * 2.2)), lid=.32, low=.35, brow=(.9, .9), angry=-.8, look=(-8, -12), mouth=6 if eV < .12 and u > 2.6 else s.vo.talk('valera', t, 1), hr=(-.21, -.40, .60 + .08 * pop(.9, 1.2, u) * (1 - s01(1.7, 1.9, u))), hl=(.21, -.40, .60 + .08 * pop(1.9, 2.2, u)), hands=('grip', 'grip'), palm=((1, 0, 0), (-1, 0, 0)), wdir=((.1, -1, .05), (-.1, -1, .05)))
            z.update(yaw=52, head=(4 + (-12 if u < 1.6 else 8), 6, 4), look=(6, 12), lid=.45, hr=(-.09, -.15, .20), hl=(.13, -.20, .24 + .1 * s01(2.7, 3.0, u))); c.update(x=-1.84, head=(26, 2, 6), look=(10, 4), lid=.45, low=.3, mouth=1, brow=(.2, .8), pr=(-.10, -.18, .22), pl=(.08, -.19, .20)); cam = ((-1.06, -2.30 + .16 * q, 1.32), (-1.26, -.06, 1.05), 57, 0)
        s.k.mood(0); s.k.lights(t); s.k.snow(t); s.v.set(**v); s.c.set(**c); s.z.set(**z); W = s.z.root.matrix_world
        s.saus.slice.matrix_world = W @ T(-.02, -.31, (.19 if name == 'eat' else .24) + .012 * sin(t * 15)) @ Rx(1.25) @ Sc(1.15) if slc else T(0, 0, -5); s.fork.matrix_world = W @ T(*z['hl']) @ T(0, -.03, -.10) @ Rx(pi / 2) @ Sc(1.35) if fk else T(0, 0, -5)
        for j, k in ((s.j1, 0), (s.j2, 1)): j.show(jars); j.put(s.v.wr[k] @ T(0, .055, -.01) @ Matrix.Identity(4)) if False else j.put(s.v.root.matrix_world @ T((-.17, .17)[k], v['hr' if k == 0 else 'hl'][1] - .10, v['hr' if k == 0 else 'hl'][2] - .055)) if jars else None
        s.tw.hide_render = not towel; s.tw.matrix_world = s.v.root.matrix_world @ T(.37, -.20, .58) @ Rz(1.0)
        return dict(cam=cam)


if __name__ == "__main__": kit.cli(Film, TL, sys.argv[1:])
