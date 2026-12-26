"""T3D-6 «Служебный транспорт»: the cat on a robot vacuum."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[3] / "engine"), str(HERE)]
import numpy as np
import timeline as TL
from toy.kit import *
from toy.core import *
from toy import cast as C, flat, room as R, kit
from toy.more import *

SO, VF = (-1.90, -.35, .53), (-.62, -.30)                                                                           # Valera on the sofa / on the floor


class Film(kit.Film):
    def build(s):
        s.vo = Voices(s.TL); s.v, s.c, s.r, s.o = C.Valera(), C.Cat(), R.Room(), Robot(); s.r.light(); s.r.sign.location = (0, 0, -5); s.cap = Pilotka(s.c.head); s.fl = Fluff(s.v); s.pf = Puff(); s.old = [o for o in bpy.data.objects if o.name.startswith('c_ruff')]
        st = mat('steel', '#c8ced6', .25, metal=.9); s.spoon = empty('spoon'); V, F, _ = sweep(curve([(0, -.05, 0), (0, .1, .004), (0, .24, .0), (0, .3, -.012)], 14), .013, 10, flat=.7); obj('sph', V, F, st, s.spoon); obj('spb', *ball((.052, .06, .034), (0, .35, -.02)), st, s.spoon)

    def pose(s, name, u, n, t, i):
        q = u / n; v, c, eV, eC = s.actors(t); talk = s.vo.talk; face = 'ok'; dirty = False; ptr = None; pu = -1; ride = True; rx, ry, ra = 0., -.9, 0.; rz = .02; RM = None; spin = 1
        c.update(lid=.36, low=.15, brow=(.3, .7), feet=((-.10, -.03, 0), (.10, -.03, 0)), tail=1.4); v.update(x=VF[0], y=VF[1], yaw=30)
        if name == 'hook':                                   # full speed at the camera
            k = u / n; rx, ry, ra = .02 + .10 * sin(u * 3), .10 - 1.05 * k, 8 * sin(u * 4); c.update(lean=6, bob=.008 * sin(u * 40), head=(0, 4 + 8 * eC, 5 * sin(u * 6)), lid=.12, wide=.5, angry=.6, look=(0, 2), mouth=max(2, talk('cat', t, 2)), pl=(.12, -.20, .30)); ptr = (-.75, -.45, .65)
            v.update(x=-.78, y=.42, yaw=36, head=(10, -14, 6 * sin(u * 8)), lid=.0, wide=1., brow=1., look=(6, -14), mouth=2, hr=(-.34, -.28, .72), hl=(.30, -.30, .72), palm=((0, -1, 0), (0, -1, 0)), wdir=((-.1, -.4, 1), (.1, -.4, 1))); cam = ((.0, -2.45, .62), (-.12, -.2, .66), 56, 0)
        elif name == 'off':                                  # circles around the angry man
            a = -2.6 + 1.9 * u; rx, ry = VF[0] + .72 * cos(a), VF[1] + .62 * sin(a); ra = math.degrees(math.atan2(-sin(a), -cos(a) * .86)) ; ra = yaw_to((0, 0), (-sin(a) * .72, cos(a) * .62)); c.update(head=(-10, 5, 0), brow=(.2, .8), look=(-6, 4), lean=4)
            v.update(yaw=20, lean=8, head=(-16 + 40 * q, -14 + 8 * eV, 4 * sin(u * 9)), angry=1., brow=.1, wide=.6, lid=.06, look=(-8 + 16 * q, -14), hr=(-.33, -.10, .48), hl=(.26, -.42, .62 + .03 * sin(u * 18)), hands=('open', 'point'), wdir=(None, (.05, -1, -.3)), mouth=max(2, talk('valera', t, 2))); cam = ((-.20, -2.62, 1.12), (-.42, -.35, .76), 56, 0)
        elif name == 'proud':                                # the limousine shot
            rx, ry, ra = -.05 + .65 * q, -.62, 62; v.update(x=-.95, y=.05, yaw=50, angry=.8, look=(6, -8)); c.update(yaw=0, head=(-44, 6 + 6 * eC, 4 * sin(u * 5)), lid=.34, brow=(.9, .4), angry=.3, look=(-6, 6), mouth=max(1, talk('cat', t, 1)), pr=(-.05, -.20, .27), pl=(.10, -.19, .28)); cam = ((rx + .18, -2.02, .88), (rx + .02, -.62, .68), 43, 0)
        elif name in ('toe', 'toe2'):                        # floor level: the little toe
            two = name == 'toe2'; h = .22 if not two else .18; k = min(u / h, 1); b = .07 * max(0, 1 - (u - h) / .12) * (u > h); sd = 1; rx, ry, ra = .55 - (.74) * k ** 1.3 + .08 + b, -.44, -90; c.update(yaw=0, head=(0, -10, 0), look=(0, -10), lean=8 * (u > h)); hit = u > h; sw = .05 * hit * math.exp(-(u - h) * 5) * (1 + sin(u * 70)) if hit else 0
            v.update(x=-.62, y=-.32, yaw=0, feet=((-.13, 0, 0, -12), (.13 + .0, 0, sw, 12 - 26 * min(1, sw * 20))), hr=(-.36, -.05, .80), hl=(.36, -.05, .80)); cam = ((-.40, -1.86, .30 + .01 * hit * sin(u * 90)), (-.40, -.4, .20), 44, 2 * hit * sin(u * 80) * math.exp(-(u - h) * 8) if hit else 0)
        elif name == 'hop':
            j = .10 * abs(sin(u * 8.5)); v.update(x=-.56 + .03 * sin(u * 8), y=-.25, yaw=16, z=j, side=5 * sin(u * 8), lean=14, head=(4 * sin(u * 17), 4 + 9 * eV, 6 * sin(u * 13)), feet=((-.08, 0, 0, -6), (.10, -.34, .42, 0, -50)), hr=(-.02, -.40, .50), hl=(.22, -.36, .50), hands=('grip', 'grip'), lid=.02, wide=1., brow=1.1, angry=-1., look=(0, 6), mouth=5 if eV > .45 else 4 if eV > .12 else 3); rx, ry, ra = .30, -.10, -50; c.update(head=(0, 8, 8), look=(-6, 8), lid=.5, low=.35, mouth=1); cam = ((-.12, -2.35, 1.02), (-.28, -.2, .84), 54, 0)
        elif name == 'left':
            rx, ry, ra = .22, -.30, -52 - 22 * s01(.5, 1.1, u); c.update(yaw=0, lean=8, head=(26, 4 + 8 * eC, 5 * sin(u * 8)), lid=.10, wide=.5, brow=(.3, .9), angry=.7, look=(4, 0), mouth=max(2, talk('cat', t, 2))); ptr = (-.55, -.55 + .06 * sin(u * 12), .22); cam = ((-.02, -1.92, .92), (.12, -.32, .66), 44, 0)
        elif name == 'sofa':                                 # up he goes
            k = min(max((u - .18) / .48, 0), 1); p = lerp((-.66, -.32, 0), SO, k); ld = max(0, 1 - max(0, u - .66) / .3) * (u > .66); v.update(x=p[0], y=p[1], z=p[2] + .5 * 4 * k * (1 - k) * .75 - .05 * ld, yaw=30 + 25 * k, bob=-.06 * ld, lean=6, head=(6 * sin(u * 18), 8 + 8 * eV, 6 * sin(u * 14)), lid=.0, wide=1.1, brow=1.1, angry=-.5, mouth=5 if eV > .4 else 4, hr=(-.36, -.10, .98), hl=(.36, -.10, .98), wdir=((-.3, 0, 1), (.3, 0, 1)), palm=((0, -1, 0), (0, -1, 0)), feet=((-.15, 0, .12 * sin(k * pi), -12), (.15, -.1 * sin(k * pi), .18 * sin(k * pi), 12)))
            rx, ry, ra = -.10 - .45 * q, -.42, -88; c.update(yaw=0, head=(40, 8, 0), look=(4, 8), lid=.4, low=.3, mouth=1); cam = ((-.35, -2.45, 1.20), (-1.24, -.30, 1.0), 64, 0)
        elif name == 'trash':                                # the machine has an opinion
            face = 'bad'; rx, ry, ra = -1.02, -.42, -22; c.update(yaw=0, head=(-16, 8, 4), look=(0, 8), lid=.5, low=.3, mouth=1, brow=(.2, .8)); cam = ((-1.18, -1.90 + .1 * q, .70), (-1.04, -.45, .50), 49, 0)
        elif name == 'who':
            face = 'bad'; rx, ry, ra = -1.02, -.42, -80; v.update(x=SO[0], y=SO[1], z=SO[2], yaw=52, lean=12, head=(6, -12 + 9 * eV, 5 * sin(u * 10)), lid=.05, wide=.8, brow=(.9, .2), angry=.7, look=(4, -14), hr=(-.34, -.10, .46), hl=(.34, -.26, .60), palm=((0, 0, -1), (0, 0, 1)), mouth=max(2, talk('valera', t, 2))); cam = ((-.78, -1.62, 1.42), (-1.80, -.32, 1.52), 47, 0)
        elif name == 'tech':
            face = 'bad'; rx, ry, ra = -1.02, -.42, -52; w = abs(sin(u * 12)) * (u < .75); c.update(yaw=0, bob=.015 * w, head=(-2, 6 + 7 * w, 8), lid=.5, low=.45, brow=(.3, 1.), look=(-4, 6), mouth=max(5 if u < .75 else 1, talk('cat', t, 1)), pr=(-.14, -.17, .32), pl=(.09, -.18, .24)); cam = ((-1.36, -1.98, .88), (-1.08, -.42, .70), 43, 0)
        else:                                                # picks it up — a mistake
            ride = False; y0 = 22; vp = (-.80, -.25); dirty = t >= TL.PUFF + .10; dn = name == 'done'; pu = t - TL.PUFF if name in ('puff', 'done') else -1; w = .02 * sin(u * 19) * (name == 'window'); e = t > TL.DUR - .75; tw = 1 if TL.DUR - .55 < t < TL.DUR - .49 or TL.DUR - .41 < t < TL.DUR - .35 else 0
            v.update(x=vp[0], y=vp[1], yaw=y0, lean=4, hr=(-.32, -.36, .60 + w), hl=(.32, -.36, .60 - w), hands=('grip', 'grip'), wdir=((.15, -1, .1), (-.15, -1, .1)), palm=((1, 0, 0), (-1, 0, 0)), head=(4 * sin(u * 9), -10 + 9 * eV, 4 * sin(u * 11)), angry=1.1, wide=.7, lid=.06, brow=.0, look=(0, -12), mouth=max(2, talk('valera', t, 2)))
            RM = s_ = T(*vp, 0) @ Rz(y0 * D) @ T(0, -.50, .57 + w * .3) @ Rx(-.30); face = 'bad' if name == 'window' else 'ok'; c.update(x=.12, y=-.42, z=.02, yaw=-34, head=(-6, 10, 5), look=(-6, 10), lid=.4, brow=(.3, .9), mouth=talk('cat', t, 1), pr=(-.1, -.14, .2), pl=(.1, -.14, .2)); cam = ((-.18, -2.36, 1.10), (-.42, -.35, .84), 54, 0)
            if name == 'drop': v.update(head=(0, -16, 6 * q), brow=(.9, .4), angry=.0, lid=.1, mouth=1); cam = ((-.40, -1.98 + .06 * q, .98), (-.52, -.35, .84), 47, 0)
            if name == 'puff': v.update(head=(0, 6, 0), lid=.95, brow=.9, mouth=0, lean=-6); cam = ((-.18, -2.36 + .05 * sin(u * 60) * math.exp(-u * 6), 1.10), (-.42, -.35, .88), 54, 0)
            if dn: v.update(lean=0, bob=0, head=(-2, -4, -5 * s01(0, 4, u)), lid=(.40 + .35 * tw, .42) if u > .5 else 1., wide=0, angry=0, low=.3, brow=(.0, .2 + .2 * tw), look=(0, 0), mouth=1); k = s01(1.3, 1.9, u); c.update(head=(-10 + 20 * k, 10 - 6 * k + 3 * eC, 5), lid=.5 if u < 1.4 else .62, low=.35, look=(-6 + 8 * k, 6 - 4 * k), brow=(.6, .9), pr=lerp((-.1, -.14, .2), (-.07, -.17, .27), k), pl=lerp((.1, -.14, .2), (.07, -.17, .27), k)); cam = ((-.18, -2.34 + .22 * s01(0, 5, u), 1.08), (-.40, -.35, .80), 53, 0)
        if ride: RM = T(rx, ry, rz) @ Rz(ra * D); y1 = c.get('yaw', 0); c.update(x=rx, y=ry, z=rz + .118, yaw=ra + y1)
        s.o.put(RM); s.o.face(face); s.o.spin(t); s.r.mood(0); s.r.lights(t); s.r.snow(t)
        if ptr: c['pr'] = (-.14, -.22, .40)
        s.v.set(**v); s.c.set(**c); s.fl.show(dirty); w0 = np.array(s.c.root.matrix_world @ Vector(c.get('pr', (0, 0, 0)))); s.spoon.matrix_world = frame(w0, (np.array(s.c.root.matrix_world.to_3x3() @ Vector(ptr)) if name == 'hook' else np.array(ptr) - w0), (0, 0, 1)) @ Sc(1.0) if ptr else T(0, 0, -5)
        s.pf.at(pu, np.array(RM @ Vector((0, 0, .15))) if not ride else (0, 0, -5), (.05, .45, .9)); return dict(cam=cam)


if __name__ == "__main__": kit.cli(Film, TL, sys.argv[1:])
