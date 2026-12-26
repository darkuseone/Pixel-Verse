"""T3D-5 «Лежанка»: five thousand for a cardboard box."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[3] / "engine"), str(HERE)]
import numpy as np
import timeline as TL
from toy.kit import *
from toy.core import *
from toy import cast as C, flat, room as R, kit
from toy.more import *

VB, BD, CB = (-.52, .06), (-.10, -.62, .02), (.72, -.28, .02)                                                        # Valera behind the bed, the bed, the carton
WD = ((.12, -2.58, 1.22), (.08, -.30, .74), 60, 0)


class Film(kit.Film):
    def build(s):
        s.vo = Voices(s.TL); s.v, s.c, s.r, s.b, s.x, s.k = C.Valera(), C.Cat(), R.Room(), PetBed(), Carton(), Receipt(); s.r.light(); s.r.sign.location = (0, 0, -5); s.b.put(T(*BD)); s.x.put(T(*CB) @ Rz(.10))

    def pose(s, name, u, n, t, i):
        q = u / n; v, c, eV, eC = s.actors(t); talk = s.vo.talk; chk = False; cam = WD; B = Rz(.10)
        v.update(x=VB[0], y=VB[1], yaw=14); INB = dict(x=CB[0], y=CB[1] + .02, z=.03, yaw=4, pr=(-.20, -.22, .43), pl=(.20, -.22, .43)); c.update(**INB)
        if name == 'hook':                                   # ta-da
            k = pop(0, .25, u); w = .03 * sin(u * 8); v.update(x=-.40, y=.02, lean=8, head=(6 * sin(u * 3), 0 + 8 * eV, 5 * sin(u * 4)), lid=.05, wide=.7, brow=1.0, angry=-.3, look=(6, -8), mouth=max(s.vo.talk('valera', t, 1), 2) if eV > .12 else 6, hr=lerp((-.3, -.1, .5), (-.38, -.36, .62 + w), k), hl=lerp((.3, -.1, .5), (.38, -.38, .62 - w), k), palm=((0, 0, 1), (0, 0, 1)), wdir=((-.4, -1, .1), (.4, -1, .1)))
            c.update(x=.36, y=.10, z=.02, yaw=-6, pr=(-.1, -.14, .2), pl=(.1, -.14, .2), head=(-26, -4, 4), look=(-8, -8), lid=.42, brow=.2, mouth=0); cam = ((.12, -2.58 + .18 * q, 1.22), (.08, -.30, .76), 62 - 2 * q, 0)
        elif name == 'wow':
            k = pop(.05, .3, u); c.update(x=.36, y=.10, z=.02, yaw=4, bob=.02 * k, head=(-6 + 12 * q, 6 + 8 * eC, 8 * sin(u * 5)), lid=.35 - .35 * k, wide=1. * k, brow=1.2 * k, pupil=.45 + .5 * k, look=(4, -4), mouth=max(2, talk('cat', t, 2)), pr=lerp((-.1, -.14, .2), (-.12, -.20, .42), k), pl=lerp((.1, -.14, .2), (.12, -.20, .42), k)); cam = ((.30, -1.62 + .1 * q, .80), (.34, .10, .68), 40, 0)
        elif name == 'jump':                                 # past the bed, into the box
            a = t - TL.HOP; k = min(max(a / (TL.LAND - TL.HOP), 0), 1); sq = s01(0, .22, u) * (1 - s01(.26, .32, u)); ld = max(0, 1 - max(0, t - TL.LAND) / .25) * (t > TL.LAND); p = lerp((.36, .10, .02), INB_ := (CB[0], CB[1] + .02, .03), k); fly = 0 < k < 1
            c.update(x=p[0], y=p[1], z=p[2] + .62 * 4 * k * (1 - k) * .8, yaw=4 + 40 * sin(k * pi), pitch=0, lean=10 * fly, bob=-.05 * sq - .07 * ld, lid=.0, wide=.8, brow=1., pupil=.9, head=(0, 6, 0), mouth=max(3, talk('cat', t, 3)), pr=(-.24, -.10, .46) if fly else (-.20, -.22, .43) if k >= 1 else (-.12, -.16, .2), pl=(.24, -.10, .46) if fly else (.20, -.22, .43) if k >= 1 else (.12, -.16, .2), feet=((-.12, -.10, .02), (.12, .06, .02)) if fly else ((-.085, -.03, 0), (.085, -.03, 0)))
            v.update(x=-.40, y=.02, head=(10 + 22 * k, -4, 0), lid=.1, wide=.5, brow=.9 - .6 * k, look=(10 * k, -6), mouth=1 if k > .4 else 6, hr=(-.38, -.36, .62), hl=(.38, -.38, .62), palm=((0, 0, 1), (0, 0, 1))); cam = ((.16, -2.50, 1.16), (.16, -.25, .74), 60, 0)
        elif name == 'box':
            v.update(x=-.18, y=.10, yaw=34, lean=10, head=(10, -8 + 8 * eV, 4 * sin(u * 12)), angry=1., brow=.1, wide=.6, lid=.08, look=(8, -12), hl=loc((-.18, .10, 0), 34, (.36, -.22, .66)), hr=(-.34, -.1, .5), hands=('open', 'point'), wdir=(None, (.1, -1, -.15)), mouth=max(2, talk('valera', t, 2))); c.update(head=(-20, 4, 6), lid=.35, low=.4, brow=.8, mouth=1, look=(-8, 6), tail=1.5); cam = ((.30, -2.05, 1.10), (.24, -.05, .82), 51, 0)
        elif name == 'euro':
            w = sin(u * 3.2); c.update(yaw=6 * w, head=(26 * w, 8 + 5 * eC, 8 * w), lid=.42, low=.4, brow=.9, look=(6 * w, 6), mouth=max(1, talk('cat', t, 1)), pr=(-.27, -.12 - .08 * w, .40), pl=(.27, -.12 + .08 * w, .40)); cam = ((.70 - .12 * q, -1.72, .86), (.71, -.28, .58), 41, 0)
        elif name == 'warm':                                 # squats and pats it
            w = abs(sin(u * 9)); v.update(x=-.40, y=-.02, yaw=24, bob=-.10, lean=26, head=(14, -16 + 9 * eV, 4 * sin(u * 6)), lid=.1, wide=.5, brow=(1., 1.), angry=-.8, look=(10, -2), hr=(-.10, -.42, .22 + .07 * w), hl=(.34, -.34, .56 + .04 * sin(u * 8)), palm=((0, 0, -1), (0, 0, 1)), mouth=max(2, talk('valera', t, 2)), feet=((-.17, -.05, 0, -14), (.17, .05, 0, 14))); c.update(head=(-34, 2, 4), look=(-10, 2), lid=.55, low=.2, mouth=0); cam = ((.12, -2.28, .96), (.08, -.28, .64), 54, 0)
        elif name == 'laugh':
            w = abs(sin(u * 12)) * (u < .7); c.update(lean=8, bob=.015 * w, head=(-22, 6 + 8 * w + 2 * eC, 8), lid=.55, low=.45, brow=(.3, 1.), look=(-8, 2), mouth=max(5 if u < .7 else 1, talk('cat', t, 1)), pr=(-.24, -.26, .44), pl=(.06, -.28, .45)); cam = ((.52, -1.66 + .08 * q, .84), (.68, -.28, .60), 40, 0)
        elif name == 'stare':
            tw = 1 if .28 < u < .34 or .42 < u < .48 else 0; v.update(x=-.40, y=.02, yaw=16, bob=0, head=(0, -3, -5 * q), lid=(.48 + .3 * tw, .5), low=.3, brow=(-.1, .15 + .2 * tw), look=(0, -2), mouth=1); cam = front((-.40, .02), 16, 0, 1.44 - .1 * q, 1.12, 1.10, 40)
        elif name in ('push', 'help'):                       # into the bed by force; the cat is a starfish
            w = sin(u * 13); g = sin(u * 9); M = T(-.42, -.66, .33 + .02 * w) @ Rz(.06) @ Ry((78 + 4 * w) * D) @ Rz(.0); sc = name == 'help'
            c = dict(M=M, head=(6 * g, 6 + 6 * eC, -10 + 6 * w), lid=.0, wide=1., brow=1.1, angry=-.6, pupil=.8, look=(0, 6), mouth=max(3 if sc else 2, talk('cat', t, 3 if sc else 2)), pr=(-.25, -.05, .34 + .05 * g), pl=(.25, -.05, .34 - .05 * g), feet=((-.22, -.04, .0 + .05 * g), (.22, -.04, .0 - .05 * g)), tail=1.4, tw=w)
            v.update(x=-.20, y=-.08, yaw=8, bob=-.06, lean=30 + 3 * w, head=(6, 14 + 9 * eV, 5 * g), angry=1.1, brow=.0, lid=.25, look=(0, -10), hr=(-.17, -.52, .42 + .02 * w), hl=(.16, -.52, .44 - .02 * w), wdir=((0, -.7, -.7), (0, -.7, -.7)), palm=((0, .5, -1), (0, .5, -1)), mouth=max(2, talk('valera', t, 2)), feet=((-.17, .05, 0, -14), (.17, .05, 0, 14)))
            cam = ((.10, -2.36 + .1 * q, .98), (.02, -.45, .62), 53, 0) if not sc else ((.32, -2.06 + .1 * q, .82), (.20, -.62, .48), 47, -12 + 2 * w)
        elif name == 'rage':
            sh = .012 * sin(u * 66); v.update(x=-.40, y=.02, yaw=12, lean=2, head=(5 * sin(u * 15), 2 + 9 * eV, 5 * sin(u * 12)), angry=1.15, wide=1., lid=.0, brow=-.1, look=(0, -4), hr=(-.30 + sh, -.18, 1.04), hl=(.30 + sh, -.18, 1.04), wdir=((0, -.1, 1), (0, -.1, 1)), palm=((0, 1, 0), (0, 1, 0)), mouth=max(3, talk('valera', t, 3))) ; c['x'] = 9
            if u > 1.15: k = s01(1.15, 1.35, u); v.update(hr=lerp((-.30, -.18, 1.04), (-.36, -.32, .62), k), hl=lerp((.30, -.18, 1.04), (.36, -.32, .62), k), palm=((0, 0, 1), (0, 0, 1)), wdir=((-.4, -1, .1), (.4, -1, .1)), head=(24 * sin((u - 1.15) * 7), -8 + 8 * eV, 0), look=(8 * sin(u * 7), -10))
            cam = ((-.10, -2.30 + .2 * q, 1.16), (-.28, .0, .98), 52, 0)
        else:                                                # he sits on it
            chk = True; uu = t - TL.T0['check']; a = s01(.0, .25, uu); g = s01(1.9, 2.3, uu); e = t > TL.DUR - 1.; tw = 1 if TL.DUR - .72 < t < TL.DUR - .66 or TL.DUR - .56 < t < TL.DUR - .50 else 0
            c.update(x=.34, y=-.98, z=.045, yaw=2, bob=-.09, feet=((-.13, -.20, 0), (.13, -.20, 0)), pr=(-.16, -.16, .14), pl=(.16, -.16, .14), head=(12 * sin(uu * 2.2) * (1 - g), 4 + 4 * eC, 5 * a - 9 * g), lid=.10 + .45 * s01(.7, 1.1, uu) + .05 * g, low=.35 * g, brow=(1. - .7 * g, 1.), wide=.5 * (1 - s01(.7, 1., uu)), pupil=.8 - .3 * g, look=(6 * sin(uu * 3) * (1 - g), 4), mouth=max(1, talk('cat', t, 1)), tail=1.2)
            v.update(x=-.42, y=-.02, yaw=28, bob=0, head=(8, -18, -5 * e), lid=(.20 if not e else .46 + .3 * tw, .2 if not e else .5), wide=.4 * (not e), low=.25 * e, brow=(.4 if not e else -.1, .4 if not e else .15 + .2 * tw), angry=.4, look=(6, -14), mouth=1, hr=(-.33, -.08, .42), hl=(.33, -.08, .42)); z = s01(0, TL.T1['check'] - TL.T0['check'], uu); cam = ((.24, -2.62 + .10 * z, .96), (.06, -.66, .66), 57 - 3 * z, 0)
        s.k.show(chk); s.k.put(T(.34, -.92, .012) @ Rz(-.12)); s.r.mood(0); s.r.lights(t); s.r.snow(t); s.v.set(**v); s.c.set(**c)
        return dict(cam=cam)


if __name__ == "__main__": kit.cli(Film, TL, sys.argv[1:])
