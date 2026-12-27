"""T3D-2 «Рота, подъём!» (toy 3D, engine/toy: kit + flat).  python3 t3d02.py sheet [shots…] | still <shot> <0..1> out.png | frames [worker n]"""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[3] / 'engine'), str(HERE)]
import numpy as np
import timeline as TL
from toy.kit import *
from toy.core import *
from toy import cast as C, flat, room as R, kit

KB, VK, CK = (.34, -.3, .013), (-.34, -.12), (.98, -.12)                                                        # the kitchen: bowl, Valera, cat
def lying(x, y, z, a=0): a = math.radians(a); return Matrix(((1, 0, 0, x), (0, sin(a), cos(a), y), (0, -cos(a), sin(a), z), (0, 0, 0, 1)))     # on the back, head to the wall, raised by a degrees
VL, CL = lying(0, -.1, .74), lying(-.02, .62, .62, 28)
SIDE = dict(palm=((1, 0, 0), (-1, 0, 0)))


class Film(kit.Film):
    WHIP = {'wake': 1, 'four': 1, 'problems': -1, 'full': 1, 'where': -1, 'like': 1, 'shake': -1, 'nope': 1, 'rage': -1, 'warm': 1}

    def build(s):
        s.vo = Voices(s.TL); s.v, s.c, s.b, s.k, s.w = C.Valera(), C.Cat(), flat.Bedroom(), flat.Kitchen(), flat.Bowl(); steel = mat('steel', '#c8ced6', .25, metal=.9); red = mat('lid', '#e0182c', .18, coat=1)
        s.lid = empty('lid'); flat.lathe('lidd', [(0, .19), (.012, .195), (.03, .17), (.05, .1), (.06, .02), (.06, 0)], red, s.lid); obj('lidk', *ball((.035, .035, .025), (0, 0, .085)), mat('blk', '#15151a', .3), s.lid); flat.lathe('lidi', [(-.002, 0), (-.002, .19)], steel, s.lid)
        s.kick = point((.30, -.95, .42), 0, '#ffe0b0', .15); s.spoon = empty('spoon'); V, F, _ = sweep(curve([(0, -.05, 0), (0, .1, .004), (0, .24, .0), (0, .3, -.012)], 14), .013, 10, flat=.7); obj('sph', V, F, steel, s.spoon); obj('spb', *ball((.052, .06, .034), (0, .35, -.02)), steel, s.spoon)

    def pose(s, name, u, n, t, i):
        q = u / n; L = s.vo.loud; T_ = s.vo.talk; eV, eC = L('valera', t), L('cat', t); bl = blink; bed = name in ('hook', 'wake', 'empty', 'clock', 'four', 'problems', 'warm', 'off'); kb = KB; cover = None; hold = ptr = None; kick = 0; fly = None; heap = t < TL.SHAKE[1]; sett = s.b if bed else s.k; mood = 0.; lamp = True; bowl = not bed
        v = dict(x=9, lid=max(.4, bl(t)), mouth=T_('valera', t, 1), bob=.005 * sin(t * 6) - .01 * eV); c = dict(x=9, yaw=0, lid=max(.44, bl(t, .4)), mouth=T_('cat', t, 1), tail=1.1 * sin(t * 2.6), tw=.8 * sin(t * 1.9), bob=.004 * sin(t * 4), head=(0, 2 + 3 * eC, 2 * sin(t * 2.3)))
        yv, yc = yaw_to(VK, KB), yaw_to(CK, KB)
        if name in ('hook', 'wake'):
            h = max(math.exp(-max(0, u - x) * 9) * (u >= x) for x in TL.HITS) if name == 'hook' else 0; a = 1 - h; cover = 'lie'; v.update(M=VL, lid=1. if u < .3 else .85 - .3 * h, mouth=2, head=(6 * h * sin(u * 60), 6, 5 * h), hr=(-.42, -.05, .42), hl=(.42, -.05, .42), brow=.3 + .5 * h)
            c.update(x=.0, y=.47, z=1.085, yaw=180, lean=-2, bob=.02 * h, head=(4 * sin(u * 9), 6 + 6 * eC, 5 * sin(u * 7)), brow=.8, angry=.7, lid=.12, wide=.3, pupil=.4, mouth=max(2, T_('cat', t, 2)), pl=(.14, -.2, .36), pr=(-.24 + .05 * h, -.19, .40 + .06 * a), tail=1.5); hold = (a, h)
            cam = ((.26 - .10 * q, 1.80, 1.66 - .02 * q), (.01, .55, 1.37 + .02 * q), 60 - 4 * q, -4 + 5 * q)
            if name == 'wake': k = pop(0, .16, u); c['x'] = 9; hold = None; v.update(lid=1 - k, wide=1.2 * k, brow=.2 + 1.0 * k, angry=-.6, look=(14 * sin(u * 13), -8), mouth=max(3, T_('valera', t, 3)), head=(14 * sin(u * 13), 4 - 16 * k, 4 * sin(u * 20)), hr=(-.34, -.36 * k, .80), hl=(.34, -.36 * k, .80), palm=((0, -1, 0), (0, -1, 0)), wdir=((-.1, -1, .3), (.1, -1, .3))); cam = ((.03, .24 + .1 * q, 2.06 - .1 * q), (0, .95, .90), 52 - 3 * q, 5 * sin(u * 22) * math.exp(-u * 4))
        elif name == 'empty':                                # the messenger of doom
            cover = 'lie'; v.update(M=VL, lid=.2, mouth=1); c.update(x=.0, y=.47, z=1.085, yaw=176, head=(0, 0 + 3 * eC, 0), lid=.5, low=.25, brow=-.1, pupil=.5, mouth=T_('cat', t, 0), pl=(.1, -.13, .2), pr=(-.1, -.13, .2), tail=.2, tw=0); cam = ((.12, 1.62 - .1 * q, 1.62), (.0, .47, 1.68), 41 - 3 * q, 0)
        elif name == 'clock': cam = ((.34 - .12 * q, -1.55 - .25 * q, 1.96), (.04, -2.66, 2.05), 40, -6 + 4 * q); cover = 'sit'
        elif name == 'four':
            k = s01(.0, .3, u); cover = 'sit'; v.update(x=0, y=.66, z=.52, bob=-.26 - .01 * eV, lean=10 - 16 * k, feet=((-.13, -.66, .05, 0), (.13, -.66, .05, 0)), head=(-8 + 10 * sin(u * 2), -6 + 8 * eV, -7 + 3 * sin(u * 5)), lid=(.50, .72 - .4 * s01(.7, 1.0, u)), low=.4, angry=.5, brow=(.1, .5), look=(8, -8), hr=(-.31, -.18, .34), hl=(.40, -.30, .50 + .10 * eV), hands=('open', 'open'), wdir=(None, (0, -.5, .9)), palm=((0, 0, -1), (0, 1, 0)))
            cam = ((.32 - .08 * q, -1.12 + .12 * q, 1.36), (.05, .62, 1.20), 50 - 3 * q, 3 - 4 * q)
        elif name == 'problems':
            cover = 'sit'; c.update(x=.10, y=-.12, z=.60, yaw=162, head=(8 - 14 * q, 5 + 3 * eC, 9 * q), lid=.56, low=.3, brow=(-.1, .6), pupil=.45, look=(8, 0), mouth=T_('cat', t, 1), pr=(-.1, -.13, .2), pl=(.13, -.18, .37 + .03 * sin(t * 7)), tail=1.2); cam = ((.36, 1.0 - .08 * q, 1.12), (.10, -.12, 1.17), 40, -4 + 3 * q)
        elif name == 'full':
            v.update(x=VK[0], y=VK[1] + .22, yaw=28, lean=12 + 5 * eV, head=(-4, -6 + 9 * eV, 4 * sin(u * 9)), angry=1., brow=.3, wide=.6, lid=.12, look=(0, -14), hl=(.24, -.42, .52 + .03 * sin(u * 16)), hr=(-.36, -.2, .75), hands=('open', 'point'), wdir=((-.5, -.5, .6), (.05, -.8, -.6)), palm=((0, 0, 1), (0, 0, -1)), mouth=max(2, T_('valera', t, 2)))
            c.update(x=.92, y=.02, yaw=yaw_to((.92, .02), KB), head=(-14, 0, 4), lid=.5, mouth=0); cam = ((.24 - .04 * q, -1.80 + .14 * q, .46), (.10, .1, .64), 57, -3 + 3 * q)
        elif name == 'bottom':                               # the insert everybody with a cat knows
            k = s01(.15, .5, u); cp = (1.02, -.30, 0); c.update(x=cp[0], y=cp[1], yaw=-86, lean=6, pr=(-.05, -.27, .32), mouth=T_('cat', t, 1)); ptr = lerp((.62, -.30, .42), (KB[0] + .07, KB[1] - .05 + .02 * sin(u * 10) * k, .23), k); z = s01(.5, n, u); cam = ((.33 - .02 * z, -.80 + .10 * z, .98 - .20 * z), (.31, -.355 - .015 * z, .10), 41 - 7 * z, -6 + 6 * q)
        elif name == 'where':                                # from inside the bowl
            kick = 1; v.update(x=.17, y=.31, yaw=3, lean=54 + 4 * q, bob=.02, head=(8 * sin(u * 7), -14 + 8 * eV, -10 + 8 * q), lid=(.02, .60), wide=.9, brow=(1., -.4), angry=.3, look=(5 * sin(u * 10), -4), hr=(-.36, -.34, .30), hl=(.36, -.30, .30), mouth=max(2, T_('valera', t, 2)))
            c.update(x=.93, y=-.12, yaw=-74, lean=20, head=(4, -20, 8), lid=.46, look=(0, -8), mouth=0, pr=(-.12, -.2, .3)); cam = ((KB[0] - .045, KB[1] - .085, .035), (KB[0] - .06, KB[1] + .12, .80), 88 - 6 * q, -8 + 10 * q)
        elif name == 'point':
            cp = (.92, -.22, 0); yy = yaw_to(cp, KB); ptr = (KB[0] + .03, KB[1] - .07, .24 + .04 * abs(sin(u * 12))); c.update(x=cp[0], y=cp[1], yaw=yy, lean=8, pr=(-.10, -.25, .36), pl=(.1, -.14, .2), head=(-6 + 20 * q, 2 + 3 * eC, -4), lid=.5, look=(-6, -8), mouth=T_('cat', t, 1), brow=(.5, .5))
            v.update(x=-.30, y=-.16, yaw=78, lean=36, head=(-6, -14, 6 * sin(u * 3)), lid=.2, wide=.4, brow=(.7, .1), look=(4, -16), hr=(-.32, -.1, .34), hl=(.32, -.2, .34), mouth=1); cam = ((.32 + .05 * q, -2.4 + .1 * q, .60), (.32, -.2, .53), 47, 3 - 3 * q)
        elif name == 'like':                                 # the slow turn: «прям как ты, Валер»
            k = s01(.35, .85, u); c.update(x=.80, y=-.22, yaw=-62, head=(20 - 36 * k, -10 + 13 * k + 2 * eC, 5 * k), look=(-4 - 12 * k, 0), lid=.52 + .06 * k, low=.3, pupil=.55, mouth=T_('cat', t, 1 if u > .4 else 0), brow=(.7 * k, .1), pr=(-.1, -.14, .2), tail=.3); cam = front((.80, -.22), -62, -14 + 6 * q, 1.28 - .2 * s01(0, n, u), .66, .64, 42, -3 + 3 * q)
        elif name == 'stare':                                # a grown man thinks about his life
            tw = 1 if .30 < u < .36 or .44 < u < .50 else 0; v.update(x=-.3, y=.05, yaw=30, lean=0, bob=0, head=(-3, -3, -5 * s01(0, n, u)), lid=(.50 + .3 * tw, .50), low=.3, brow=(-.1, .12 + .2 * tw), angry=0., look=(6, -2), mouth=1, hr=(-.33, -.06, .40), hl=(.33, -.06, .40)); cam = front((-.3, .05), 30, -6, 1.42 - .14 * q, 1.12, 1.10, 40, 0)
        elif name == 'shake':
            a = s01(TL.SHAKE[0] - .08, TL.SHAKE[0] + .06, t) * (1 - s01(TL.SHAKE[1] - .05, TL.SHAKE[1] + .12, t)); sx = .035 * a * sin(t * 2 * pi * 9.3); sz = .03 * a * abs(sin(t * 2 * pi * 9.3)); p = np.array((-.1, .1, 0)); y0 = 10; v.update(x=p[0], y=p[1], yaw=y0, lean=6, head=(-2 + 3 * sx * 30, -10 + 7 * eV, 5 + 40 * sx), lid=.50, low=.3, brow=(.0, .4), angry=.35, look=(6, 4 if u > .6 else -16), hr=(-.27 + sx, -.40, .58 + sz), hl=(.27 + sx, -.40, .58 + sz), wdir=((.15, -1, .1), (-.15, -1, .1)), hands=('grip', 'grip'), palm=((1, 0, 0), (-1, 0, 0)), mouth=T_('valera', t, 1)); w = math.radians(y0)
            b = np.array((sx, -.52, .53 + sz)); kb = (p[0] + b[0] * cos(w) - b[1] * sin(w), p[1] + b[0] * sin(w) + b[1] * cos(w), b[2]); fly = t if a > .3 else None; c.update(x=.66, y=-.30, yaw=-52, head=(4, 16, 4), look=(0, 10), mouth=0); cam = ((.36 - .06 * q, -2.02 + .12 * q, .82), (.10, .0, .84), 50, 4 - 4 * q)
        elif name == 'sniff':
            v.update(x=-.42, y=.3, yaw=20, head=(8, -14, 0), lid=.42, look=(8, -12), hr=(-.3, -.05, .42), hl=(.3, -.05, .42), mouth=1, brow=.6); c.update(x=.78, y=-.24, yaw=yaw_to((.78, -.24), KB), lean=30, head=(-4, -8 + 5 * sin(u * 26), 3 * sin(u * 9)), lid=.62, brow=(.9, .6), look=(0, -8), mouth=0, pr=(-.12, -.2, .22), pl=(.12, -.2, .22)); cam = ((-.12 + .05 * q, -1.32 + .06 * q, .42), (.46, -.28, .36), 44, -4)
        elif name == 'yawn':
            k = s01(.12, .4, u) * (1 - s01(.8, 1.05, u)); c.update(x=.70, y=-.26, yaw=-24, head=(4, 4 + 16 * k, 8 * k), lid=.5 + .5 * k, low=.2 + .4 * k, mouth=4 if k > .5 else 2 if k > .12 else T_('cat', t, 0), brow=.8 * k, angry=-.5 * k, pr=lerp((-.1, -.14, .2), (-.12, -.24, .42), k)); cam = front((.70, -.26), -24, 8 - 6 * q, 1.32 - .1 * q, .62, .62, 42, 3)
        elif name == 'nope':                                 # leaves; behind him the man with the empty eyes
            st = max(0, u - .45) * 13; wk = s01(.4, .7, u); x = .62 + max(0, u - .45) * .55; c.update(x=x, y=-.95, yaw=26 + 52 * wk, head=(-20 - 30 * wk, 4 + 2 * eC, 5), look=(-6, 0), lid=.55, low=.2, brow=(.2, .7), mouth=T_('cat', t, 1), feet=((-.07, -.03 + .09 * wk * cos(st), .06 * wk * max(0, sin(st))), (.07, -.03 - .09 * wk * cos(st), .06 * wk * max(0, -sin(st)))), bob=.02 * wk * abs(sin(st)), tail=1.5, pr=(-.1, -.16 - .05 * sin(st) * wk, .2), pl=(.1, -.16 + .05 * sin(st) * wk, .2))
            v.update(x=-.24, y=.16, yaw=24, head=(6 * s01(.5, 1., u), -4, -4), lid=.18, wide=.5, brow=.3 + .4 * q, look=(14 * q, -4), hr=(-.3, -.08, .42), hl=(.3, -.08, .42), mouth=1); cam = ((.36 + .08 * q, -2.45, .72), (.26 + .1 * q, -.2, .74), 48, -2 + 2 * q)
        elif name == 'rage':
            k = pop(0, .18, u); sh = .012 * sin(u * 70); y0 = 8; v.update(x=0, y=.1, yaw=y0, lean=-4 + 8 * k, head=(5 * sin(u * 24), 6 + 10 * eV, 5 * sin(u * 19)), angry=1.15, brow=-.1, wide=1., lid=.0, look=(0, -4), hr=(-.27 + sh, -.16, 1.12), hl=(.27 + sh, -.16, 1.12), wdir=((.1, -.1, 1), (-.1, -.1, 1)), palm=((0, 1, 0), (0, 1, 0)), hands=('open', 'open'), mouth=5 if eV > .55 else 4 if eV > .15 else 3)
            fly = t * 1.2; kb = (.0 + .02 * sin(u * 3), -.42, .56); bowl = False; s.rain = True; cam = front((0, .1), y0, -10 + 6 * q, 1.75 - .35 * q, .80, 1.10, 50, -8 + 5 * q + 1.5 * sin(u * 50))
        elif name == 'warm':
            k = pop(.05, .4, u); cover = 'cat'; c.update(M=CL, head=(6 - 4 * q, -30 + 4 * eC, 8), lid=.62, low=.35, brow=(.3, .7), pupil=.8, look=(-4, 2), mouth=T_('cat', t, 1), pr=(-.14, -.21, .30), pl=(.14, -.21, .30), tail=0, tw=0); cam = ((.24 - .1 * q, .06, 1.62), (-.02, 1.02, 1.0), 44 - 3 * q, 5 - 5 * q)
        else:                                                # «Рота… отбой»: click
            o = t >= TL.OFF; cover = 'cat'; lamp = not o; mood = .86 if o else 0.; c.update(M=CL, head=(4, -26, 4), lid=.60 if not o else .78, low=.3, brow=.4, pupil=.8, mouth=T_('cat', t, 1), pr=(-.14, -.21, .30), pl=(.14, -.21, .30), tail=0, tw=0)
            v.update(x=1.00, y=.50, yaw=-14, head=(-14 + 14 * o, -4, -4), lid=(.40, .46) if not o else (0., 0.), wide=.4 if o else 0, brow=.1 + .5 * o, look=(-10, -4), mouth=1, hr=(-.24, -.30, .52), hl=(.24, -.30, .52), wdir=((.15, -1, .1), (-.15, -1, .1)), hands=('grip', 'grip'), **SIDE); bowl = True; w = math.radians(-14); kb = (1.00 - (-.42) * sin(w), .50 + (-.42) * cos(w), .47); cam = ((.52 - .02 * q, -2.1 + .1 * q, 1.55), (.51, .8, .95), 51, 0)
        s.kick.data.energy = 7. * kick; s.kick.hide_render = not kick; s.b.show(bed); s.k.show(not bed); sett.mood(mood); sett.lights(t, .25 if mood else 1.); sett.snow(t); s.b.lamp(lamp)
        if bed: s.b.cover(cover or 'lie')
        s.v.set(**v); s.c.set(**c); s.w.root.location = kb; s.w.show(bowl); s.w.heap(heap); s.w.fly(fly)
        if fly is None or name == 'rage':
            if name == 'rage': [setattr(o, 'hide_render', False) for o, *_ in s.w.free]
        if hold:                                             # the lid in the left paw, the ladle beats it
            W_ = s.c.root.matrix_world; a, h = hold; s.lid.matrix_world = W_ @ T(.20, -.24, .38) @ Rz(.35) @ Ry(-1.2 - .12 * h * sin(u * 70)) @ Sc(.95); g = .35 + 1.05 * a; s.spoon.matrix_world = W_ @ frame(np.array(c['pr']) + (0, -.035, .0), (cos(g), -.32, sin(g)), (0, -1, .2)) @ Sc(.78)
        elif ptr: w0 = np.array(s.c.root.matrix_world @ Vector(c['pr'])); s.spoon.matrix_world = frame(w0, np.array(ptr) - w0, (0, 0, 1)) @ Sc(1.0); s.lid.matrix_world = T(0, 0, -5)
        else: s.lid.matrix_world = s.spoon.matrix_world = T(0, 0, -5)
        return dict(cam=cam)


if __name__ == '__main__': kit.cli(Film, TL, sys.argv[1:])
