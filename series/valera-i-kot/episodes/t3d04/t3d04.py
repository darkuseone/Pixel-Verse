"""T3D-4 «Дверь»: open it — I am thinking."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[3] / "engine"), str(HERE)]
import numpy as np
import timeline as TL
from toy.kit import *
from toy.core import *
from toy import cast as C, flat, room as R, kit
from toy.acting import Jump, Walk, ride
from toy.more import *

CT, VD, CI = (.14, 1.56), (-.80, .60), (.38, 1.00)                                                                  # the cat on the threshold, Valera by the open leaf, the cat inside
W0_ = ((.32, -2.30, 1.20), (-.12, 1.0, .92), 55, 0)


class Film(kit.Film):
    def build(s): s.vo = Voices(s.TL); s.v, s.c, s.h = C.Valera(), C.Cat(), Hall(); s.fr = Frost(s.v); s.w1 = Walk((-1.75, .50, 70), (-.50, 1.05, 130), .95, step=.36); s.w2 = Walk((-.50, 1.05, 130), (-.80, .60, 55), .7, step=.30, hold=True); s.w3 = Walk((.30, 1.42, 170), (.14, 1.56, 170), .5, cat=True); s.w4 = Walk((-.80, .60, 26), (-.38, 1.15, 130), .8, step=.34); s.w5 = Walk((-.38, 1.15, 130), (-.38, 1.15, 20), .45); s.w6 = Walk((-.06, 1.36, 180), (-.14, 1.02, 180), .5, step=.17, hold=True); s.j = Jump((*CT, 0, 170), (*CI, 0, 20), .5, .10, True)

    def pose(s, name, u, n, t, i):
        q = u / n; v, c, eV, eC = s.actors(t); talk = s.vo.talk; fr = 0; blow = 0; leaf = 0; LM = None; cam = W0_; wind = sin(t * 17)
        v.update(x=VD[0], y=VD[1], yaw=26); c.update(x=CT[0], y=CT[1], yaw=170)
        if name == 'hook':                                   # both fists on the door
            f = lambda k: max([math.exp(-(u - x) * 11) for j, x in enumerate(TL.KNOCK) if x <= u and j % 2 == k] or [0]); a, b = f(0), f(1); c.update(x=.12, y=1.56, yaw=118, lean=4, bob=.02 * (a + b), head=(-52 + 6 * sin(u * 7), 8 + 8 * eC, 6 * sin(u * 9)), lid=.0, wide=.8, brow=1.0, angry=-.5, pupil=.75, look=(-6, 4), mouth=max(2, talk('cat', t, 2)), pl=(.13 + .10 * a, -.22, .44 + .05 * a), pr=(-.02, -.14 - .12 * b, .46 + .05 * b), tail=1.6); v['x'] = 9; cam = ((1.18 - .1 * q, .10 + .1 * q, .80), (.08, 1.56, .66), 47 - 3 * q, 0)
        elif name in ('run', 'open'):
            uu = t - TL.T0['run']; o = s01(TL.OPEN, TL.OPEN + .60, t); leaf = 100 * o; w = 1 - s01(.75, .95, uu); fr = 0; blow = s01(TL.OPEN + .1, TL.OPEN + .5, t)
            v.update(lean=9 * w, hr=(-.33, -.12, .5), hl=(.33, -.12, .5), brow=.2, angry=.6, head=(0, -2, 0), look=(4, -6))
            if o > 0: g = s01(TL.V0['v2'] - .1, TL.V0['v2'] + .2, t); v.update(head=(10 * g, -6 + 6 * eV, 0), hl=lerp((.33, -.2, .5), (.36, -.30, .62 + .05 * sin(t * 9)), g), hands=('open', 'open'), palm=((0, 0, -1), (0, 0, 1)), wide=.3)
            v = ride(v, s.w1.at(uu) if t < TL.OPEN - .2 else s.w2.at(t - TL.OPEN + .2))
            kc = s01(0, .3, uu) if name == 'run' else 1; c.update(yaw=170, head=(40 * (1 - kc) - 10 * kc, 6, 0), lid=.3, tail=.9); c = ride(c, s.w3.at(t - TL.OPEN - .3))
        elif name == 'think':                                # from the street
            leaf = 100; blow = 1; c.update(yaw=178, head=(-12 + 22 * s01(.5, 1.3, u), 6 + 3 * eC, 8 * s01(.7, 1.1, u)), lid=.52, low=.2, brow=(.1, .9), look=(6 * sin(u * 1.6), 9), pr=(-.05, -.20, .47), pl=(.10, -.15, .30), mouth=talk('cat', t, 1), tail=.8); v.update(x=-.40, y=.62, yaw=168, head=(-8, -4, 5), lid=.3, brow=.4, angry=.5, look=(-6, -10), hr=(-.2, -.26, .5), hl=(.2, -.26, .5)); cam = ((.30 - .06 * q, 3.42 - .12 * q, .92), (-.04, 1.4, .80), 45, 0)
        elif name == 'cold':
            leaf = 100; blow = 1; fr = 1; sh = .012 * sin(u * 75); v.update(x=-.60 + sh, y=.62, yaw=14, bob=sh, lean=-2, head=(6 + 60 * sh, -2 + 7 * eV, 3 * sin(u * 30)), hr=(.12, -.30, .62 + sh), hl=(-.10, -.33, .54 - sh), hands=('grip', 'grip'), angry=.9, brow=.2, wide=.7, lid=.08, look=(6, -8), mouth=max(2, talk('valera', t, 2))); c.update(yaw=170); cam = ((-.18, -.98 + .08 * q, 1.12), (-.42, .7, 1.02), 47, 0)
        elif name == 'press':
            leaf = 100; blow = 1; k = pop(0, .15, u); c.update(yaw=195, lean=5 * k, head=(18 + 5 * sin(u * 14), 8 + 7 * eC, -6), lid=.02, wide=.9, brow=(1., .3), angry=.8, pupil=.4, look=(10, 0), mouth=max(3, talk('cat', t, 3)), pr=(-.22, -.18, .40 + .03 * sin(u * 20)), pl=(.22, -.18, .40 - .03 * sin(u * 20))); v['x'] = 9; cam = ((.04, 3.10 - .06 * q, .84), (.14, 1.56, .70), 44, 0)
        elif name in ('slam', 'silent'):
            fr = 1; o = 1 - s01(TL.SLAM - .32, TL.SLAM, t); leaf = 100 * o; blow = o; k = 1 - o; g = s01(TL.SLAM + .12, TL.SLAM + .4, t); m = s01(.1, .45, t - TL.T0['slam']); shk = .02 * math.exp(-max(0, t - TL.SLAM) * 14) * (t > TL.SLAM) * sin(t * 90)
            v.update(lean=10 * k * (1 - g), head=(0, 0 + 7 * eV, 0), angry=.9 * (1 - g), brow=.1 + .5 * g, lid=.12 + .35 * g, mouth=talk('valera', t, 1) if g < .5 else 6, hr=lerp((-.25, -.40, .70), (-.30, -.1, .45), g), hl=lerp((.25, -.40, .70), (.30, -.1, .45), g), look=(4, -6 + 8 * g))
            v = ride(v, s.w4.at(t - TL.SLAM + .8) if t < TL.SLAM + .1 else s.w5.at(t - TL.SLAM - .1)); c = ride(c, s.j.at(t - TL.T0['slam'] - .05)); c.update(head=(0, 2, 0), lid=.35 if t < TL.SLAM + .3 else max(.35, blink(t * 2.3)), brow=.4, look=(-10 * g, 4)); cam = ((.32 + shk, -2.30 + .15 * q * (name == 'slam'), 1.20 + shk), (-.05, 1.0, .90), 55, 0)
        elif name == 'again':
            c.update(x=CI[0], y=CI[1], yaw=20, lean=3, head=(-14, 8 + 8 * eC, 5 * sin(u * 16)), lid=.0, wide=.9, brow=1.1, angry=-.6, pupil=.8, mouth=max(3, talk('cat', t, 3)), look=(-6, 6), pr=(-.24, -.03, .50 + .04 * sin(u * 22)), pl=(.12, -.18, .30)); fr = 1; v.update(x=-.38, y=1.15, yaw=24, head=(30, -10, 0), lid=.2, wide=.4, look=(14, -14), brow=.8, mouth=1, hr=(-.30, -.1, .45), hl=(.30, -.1, .45)); cam = ((.28, -.92, .98), (.08, 1.05, .84), 49, 0)
        elif name == 'what':
            fr = 1; sh = .012 * sin(u * 70); v.update(x=-.38, y=1.15, yaw=24, lean=8, head=(10 + 5 * sin(u * 22), -2 + 10 * eV, 5 * sin(u * 17)), angry=1.2, wide=1.1, lid=.0, brow=-.1, look=(8, -8), hr=(-.28 + sh, -.22, 1.02), hl=(.28 + sh, -.22, 1.02), wdir=((0, -.2, 1), (0, -.2, 1)), palm=((0, 1, 0), (0, 1, 0)), mouth=5 if eV > .5 else 4); c.update(x=CI[0], y=CI[1], yaw=-20, head=(0, 8, 0)); cam = ((-.12, -.62 + .1 * q, 1.06), (-.30, 1.15, 1.06), 46, 0)
        elif name == 'rip':                                  # hugs it and pulls
            fr = 1; k = s01(.62, .92, u); a = (1 - k) * min(1, u * 4); LM = T(-.5 - .10 * k, Y1 - .035 - .34 * k, .05 * k) @ Rz((-2.5 * abs(sin(u * 21)) * a - 6 * k) * D) @ Rx(.03 * sin(u * 30) * a); blow = k
            v.update(lean=-8 - 8 * k, bob=.02 * sin(u * 30) * a, head=(20 * sin(u * 11) * a, 6, 0), hr=(-.42, -.30, .72), hl=(.42, -.30, .78), hands=('grip', 'grip'), wdir=((.3, -.6, 0), (-.3, -.6, 0))); v = ride(v, s.w6.at(u - .55)); c.update(x=.72, y=.80, yaw=-38, head=(-14, 10, 6), look=(-8, 8), lid=.12, wide=.4, brow=.9, mouth=0); cam = ((.36, -2.0, 1.18), (.08, 1.15, .95), 53, 1.5 * sin(u * 40) * a)
        elif name in ('nodoor', 'end'):
            fr = 2; blow = 1; e = name == 'end'; k = pop(0, .22, u) if not e else 1; LM = T(-1.34, .98, .02 + .10 * (1 - k)) @ Rz(-5 * D) @ Ry(-4 * D); tw = 1 if e and (.30 < u < .36 or .46 < u < .52) else 0; sh = .008 * sin(u * 70)
            v.update(x=-.32 + sh, y=.62, yaw=14, lean=0 if e else 6, head=(8 if not e else -2, -2 + 8 * eV, 4 if not e else -4 * q), angry=.8 if not e else 0, wide=.8 if not e else 0, lid=.05 if not e else (.46 + .3 * tw, .48), low=.0 if not e else .3, brow=.3 if not e else (.0, .2 + .2 * tw), look=(8, -8) if not e else (0, 0), mouth=max(2, talk('valera', t, 2)) if not e else 1, hr=(-.46, .12, .88), hl=(.38, -.28, .70 + .05 * sin(u * 9)) if not e else (.32, -.10, .44), hands=('grip', 'open'), palm=((0, 0, -1), (0, 0, 1)))
            c.update(x=.46, y=1.10, yaw=-20 if not e else -34, head=(10 - 30 * q, 6, 0) if not e else (-12, 6, 4), lid=.3 if not e else .55, low=.2, brow=.5, mouth=talk('cat', t, 1), look=(-6, 8)); cam = ((.02, -2.50 + .16 * q, 1.18), (-.24, .95, .94), 59, 0) if not e else ((.02, -2.34 - .06 * q, 1.14), (-.22, .95, .94), 57, 0)
        else:                                                # «Фу… Дует. Закрой.»
            fr = 2; blow = 1; LM = T(-1.42, .98, .02) @ Rz(-5 * D) @ Ry(-4 * D); k = s01(2.05, 2.4, u); c.update(x=.22, y=1.22, yaw=150 * (1 - s01(.9, 1.3, u)) - 24 * s01(.9, 1.3, u) if False else 12, lean=0, head=(34 * (1 - s01(.7, 1.1, u)) - 26 * s01(.7, 1.1, u), 4 + 4 * eC, 6 * k), lid=.5 - .1 * k, low=.3, brow=(.8 - .7 * k, .8), angry=.6 * k, pupil=.45, look=(8 - 18 * s01(.7, 1.1, u), 6), mouth=talk('cat', t, 1), pr=lerp((-.10, -.14, .2), (-.20, -.17, .42), k), pl=(.07, -.16, .27)); v['x'] = 9; cam = ((.34 - .06 * q, -.34 + .1 * q, .82), (.16, 1.25, .76), 45, 0)
        s.h.mood(0); s.h.lights(t); s.h.snow(t, blow, cam[0]); s.h.leaf(leaf, LM); s.v.set(**v); s.c.set(**c); s.fr.level(fr if v['x'] < 5 else 0)
        return dict(cam=cam)


if __name__ == "__main__": kit.cli(Film, TL, sys.argv[1:])
