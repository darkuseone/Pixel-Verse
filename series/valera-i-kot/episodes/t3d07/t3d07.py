"""T3D-7 «Переноска»: we are going to the dacha. In January."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[3] / "engine"), str(HERE)]
import numpy as np
import timeline as TL
from toy.kit import *
from toy.core import *
from toy import cast as C, flat, room as R, kit
from toy.more import *

VS, CS, CA = (-.40, .62), (.52, .30), (-.30, .92)                                                                   # Valera, the cat, the carrier behind his back


class Film(kit.Film):
    def build(s):
        s.vo = Voices(s.TL); s.v, s.c, s.h, s.k, s.ph, s.sc = C.Valera(), C.Cat(), Hall(), Carrier(), Phone(), Scissors(); s.lt = point((0, 0, -5), 0, '#ffe0b0', .12)

    def pose(s, name, u, n, t, i):
        q = u / n; v, c, eV, eC = s.actors(t); talk = s.vo.talk; KM = T(*CA, 0); gate = 0; phone = snip = False; lp, le = (0, 0, -5), 0.
        v.update(x=VS[0], y=VS[1], yaw=34, hr=(-.20, .22, .42), hl=(.20, .22, .42)); c.update(x=CS[0], y=CS[1], yaw=-42, lid=.55, low=.25)
        if name == 'sweet':                                  # hands behind the back, and what is behind the back is the size of a wardrobe
            v.update(lean=16, bob=.01 * abs(sin(u * 5)), head=(8, -10 + 7 * eV, 9 * sin(u * 3.2)), lid=.22, low=.35, brow=(1., 1.), angry=-.4, look=(8, -14), mouth=6 if eV < .3 else talk('valera', t, 1)); c.update(head=(-20, 6, 0), look=(-6, 8)); cam = ((.22, -2.32 + .16 * q, 1.10), (.02, .60, .74), 53 - 2 * q, 0)
        elif name == 'jan':
            k = s01(.5, .9, u); c.update(yaw=-30, head=(-10, 4 + 3 * eC, 7 * k), lid=(.72, .45), low=.35, brow=(-.1, .9 * k), look=(-8, 6), pupil=.35, mouth=talk('cat', t, 1), pr=(-.05, -.20, .27), pl=(.09, -.19, .28)); v['x'] = 9; cam = ((.26, -1.28 + .06 * q, .82), (.50, .30, .68), 42, 0)
        elif name == 'shash':
            d = sin(u * 5); v.update(yaw=22, lean=8, head=(-6 + 10 * d, -6 + 5 * eV, 5 * d), lid=.10, wide=.5, brow=(1.1, 1.1), angry=-1., look=(16 * d, 2), mouth=6 if eV < .12 else talk('valera', t, 1)); c['x'] = 9; cam = front(VS, 22, -4, 1.50 - .08 * q, 1.06, 1.02, 43)
        elif name == 'why':                                  # leans out and looks past him
            k = s01(.1, .5, u); c.update(x=.48, y=.10, yaw=-150 + 20 * k, side=-14 * k, head=(30 - 10 * k, 4 + 3 * eC, 10 * k), lid=.45, mouth=talk('cat', t, 1), brow=.6, look=(6, 0), pr=(-.10, -.16, .24), pl=(.20, -.18, .40 + .02 * sin(u * 14))); v.update(yaw=18, lean=4, head=(16, -12, 4), lid=.05, wide=.7, brow=1., angry=-.6, look=(8, -10), mouth=6); cam = ((.46 - .05 * q, -1.62, .92), (.02, .60, .66), 52, 0)
        elif name == 'what':                                 # shields it with his body
            w = sin(u * 9); v.update(x=-.30, y=.52, yaw=8, lean=0, side=4 * w, head=(-20, 10 + 4 * eV, 8), lid=.35, brow=(1.1, .4), look=(-14, 12), hr=(-.44, -.02, .50 + .04 * w), hl=(.44, -.02, .50 - .04 * w), palm=((0, -1, 0), (0, -1, 0)), wdir=((-1, 0, -.1), (1, 0, -.1)), mouth=max(1, talk('valera', t, 1))); c.update(yaw=-60, head=(-10, 8, 0)); cam = ((.14, -1.98 + .08 * q, 1.02), (-.10, .60, .78), 51, 0)
        elif name == 'panic':
            k = pop(.0, .2, u); sh = .01 * sin(u * 60); c.update(yaw=-22, x=.50 + sh, bob=.03 * k, head=(6 * sin(u * 20), 6 + 8 * eC, 6 * sin(u * 15)), lid=.0, wide=1.2 * k, brow=1.2, angry=-.8, pupil=.95, look=(-4, 4), mouth=max(3, talk('cat', t, 3)), pr=(-.16, -.16, .50), pl=(.16, -.16, .50), tail=1.8); v['x'] = 9; cam = ((.30, -1.14, .80), (.50, .30, .72), 45 - 3 * q, 0)
        elif name == 'hang':                                 # on the coat rack, for life
            w = sin(u * 16); c = dict(x=1.04, y=1.46, z=.92, yaw=-8 + 5 * w, side=5 * w, head=(6 * w, 10 + 7 * eC, 8 * w), lid=.0, wide=1.2, brow=1.2, angry=-.8, pupil=.95, look=(-6, -6), mouth=max(3, talk('cat', t, 3)), pr=(-.22, .02, .56), pl=(.22, .02, .56), feet=((-.16, -.02, .04 + .05 * w), (.16, -.02, .04 - .05 * w)), tail=1.6, tw=w)
            v.update(x=.55, y=1.0, yaw=128, lean=-4, head=(0, 14, 5 * w), angry=.8, lid=.2, hr=loc((.55, 1., 0), 128, (.90, 1.38, 1.02 + .03 * w)), hl=loc((.55, 1., 0), 128, (.86, 1.36, 1.20)), hands=('grip', 'grip'), mouth=3); cam = ((.50, -1.55, 1.36), (.82, 1.3, 1.24), 50, 1.5 * w)
        elif name in ('stuff', 'never'):                     # feet on the frame: a starfish does not go through a door
            ne = name == 'never'; w = sin(u * 15); KM = T(.24, .48, 0) @ Rz(-90 * D); gate = 112; X = .21 + .012 * w
            c = dict(M=T(X, .46, .42) @ Rx(-.10) @ Ry(-pi / 2), head=(-8 * w if not ne else 10, 8 + 7 * eC, 10 + 8 * w), lid=.0, wide=1.1, brow=1.1, angry=-.5 if not ne else .6, pupil=.8, look=(0, 6), mouth=max(3 if ne else 2, talk('cat', t, 3 if ne else 2)), pr=(-.25, -.12, .33 + .04 * w), pl=(.25, -.12, .33 - .04 * w), feet=((-.33, -.02, -.02), (.33, -.02, -.02)), tail=0, tw=0)
            v.update(x=-1.24 + .02 * w, y=.46, yaw=74, bob=-.08, lean=26 + 4 * w, head=(-22, -12 + 9 * eV, 5 * w), angry=1.1, lid=.22, brow=.0, look=(-6, -6), hr=(-.16, -.50, .42), hl=(.16, -.48, .52), hands=('open', 'open'), wdir=((0, -1, .3), (0, -1, .3)), palm=((0, -1, -.3), (0, -1, -.3)), mouth=max(2, talk('valera', t, 2)), feet=((-.15, .16, 0, -14), (.15, -.06, 0, 14))); cam = ((-.24, -2.42 + .08 * q, 1.0), (-.28, .46, .62), 58, 1.2 * w) if not ne else ((-.40, -1.46, .78), (-.40, .46, .54), 48, 8 + 2 * w)
        elif name == 'look':                                 # from inside: a head comes in
            KM = T(0, .60, 0); gate = 112; k = s01(.0, .7, u); lp, le = (.0, 1.15, .66), 5.; v = dict(M=Matrix(((-1, 0, 0, 0), (0, 0, 1, -.86 + .20 * k), (0, 1, 0, .36), (0, 0, 0, 1))), head=(10 * sin(u * 4), 78 + 5 * eV, 6 * sin(u * 3)), lid=.12, wide=.5, brow=1., angry=-.5, look=(12 * sin(u * 5), 4), mouth=max(1, talk('valera', t, 6)), hr=(-.34, -.30, .80), hl=(.34, -.30, .80), feet=((-.13, 0, -.1, 0), (.13, 0, -.1, 0))); c.update(x=.44, y=-.30, yaw=165, head=(0, 6, 0)); cam = ((.03, 1.50, .50), (0, .5, .42), 62, 0)
        elif name == 'kick':
            KM = T(.24, .48, 0) @ Rz(-90 * D); a = t - TL.KICK; gate = 112 * (1 - s01(TL.CLANG - .10, TL.CLANG, t)); k = s01(0, .20, a); wb = .02 * sin(u * 20) * (a < 0); w = pop(-.12, .0, a) * (1 - s01(.12, .3, a)); X = -.92 + 1.25 * k
            v = dict(M=Matrix(((0, 0, 1, X), (1, 0, 0, .48), (0, 1, 0, .36 + wb), (0, 0, 0, 1))), head=(0, 30, 0), hr=(-.3, -.28, .85), hl=(.3, -.28, .85), feet=((-.13, -.02 + .06 * sin(u * 16) * (a < 0), -.06, 0), (.13, -.02, -.06, 0))); s.hide_v = t > TL.CLANG - .06
            c.update(x=-1.18, y=.36, yaw=72, lean=-12 * w, bob=.02 * w, head=(-20, 4, 0), lid=.3, brow=(.2, .9), angry=.8, look=(-4, 4), mouth=5 if a > .1 else 1, feet=((-.085, .02, 0), (.085, -.03 - .24 * w, .04 + .30 * w)), pr=(-.2, .0, .34), pl=(.2, .02, .34)); cam = ((-.45 + .02 * math.exp(-max(0, a) * 8) * (a > 0) * sin(u * 80), -2.40, .95), (-.45, .46, .55), 62, 0)
        else:                                                # the call, the bars, the last word
            KM = T(-.20, .62, 0); v.update(x=-.20, y=1.04, z=-.74, yaw=6, hr=(-.26, -.40, .86), hl=(.26, -.40, .86), hands=('grip', 'grip'), wdir=((0, -.3, 1), (0, -.3, 1)), palm=((0, 1, 0), (0, 1, 0)), lid=.02, wide=1., brow=1.1, angry=-.8, look=(8, 2)); lp, le = (-.2, .40, .74), 2.2
            if name == 'call': phone = True; k = s01(1.3, 1.6, u); c.update(x=.50, y=.42, yaw=-14, lean=0, side=-5, head=(-6 - 14 * k, 4 + 3 * eC, 9), lid=.52, low=.3, brow=(.3, .8), look=(-6 * k, 4), mouth=talk('cat', t, 1), pl=(.21, -.12, .47), pr=(-.24, .02, .50)); v.update(head=(8 + 6 * sin(u * 3), -2, 5 * sin(u * 4)), mouth=1); cam = ((.22, -1.84 + .06 * q, .92), (.18, .55, .60), 51, 0)
            elif name == 'cut': c.update(x=.62, y=.42, yaw=-14); sh = .008 * sin(u * 50); v.update(y=.98, head=(6 * sin(u * 12), 2 + 8 * eV, 5 * sin(u * 9)), mouth=max(3, talk('valera', t, 3)), hr=(-.26 + sh, -.38, .88), hl=(.26 + sh, -.38, .88)); cam = ((-.10, -.98 + .08 * q, .62), (-.18, .62, .44), 43, 0)
            else:
                snip = True; k = s01(.05, .4, u); c.update(x=.58, y=.22, yaw=-20, lean=6 * k, head=(-34 * k + 34 * s01(.95, 1.2, u), 4, 8), lid=.60, low=.45, brow=(-.1, .8), angry=.5, look=(-8, 2), mouth=max(1, talk('cat', t, 5 if u > 1.0 else 1)), pr=(-.17, -.24, .44), pl=(.09, -.18, .24)); v.update(y=1.04 + .05 * k, head=(16, -4, 0), look=(12, 0), mouth=2, lid=0., wide=1.2); cam = ((.20, -1.80 + .06 * q, .88), (.16, .45, .60), 51, 0)
        s.k.lab.hide_render = name == 'look'; s.k.put(KM); s.k.gate(gate); s.h.mood(0); s.h.lights(t); s.h.snow(t, 0); s.h.leaf(0); s.lt.location = lp; s.lt.data.energy = le; s.v.set(**v); s.c.set(**c); s.v.root.matrix_world = s.v.root.matrix_world if not (name == 'kick' and s.hide_v) else s.v.root.matrix_world @ T(0, 0, 0)
        s.ph.show(phone); s.ph.put(s.c.root.matrix_world @ T(.225, -.10, .60) @ Rz(1.1) @ Ry(.25)) if phone else None; s.sc.show(snip)
        if snip: w = np.array(s.c.root.matrix_world @ Vector(c['pr'])); s.sc.put(T(*w) @ T(-.09, -.17, -.04) @ Ry(-.30) @ Rx(-pi / 2 + .15) @ Sc(1.5) @ T(0, -.10, 0)); a = min([abs(t - x) for x in TL.SNIP]); s.sc.cut(3 + 20 * min(1, a / .16))
        return dict(cam=cam)


if __name__ == "__main__": kit.cli(Film, TL, sys.argv[1:])
