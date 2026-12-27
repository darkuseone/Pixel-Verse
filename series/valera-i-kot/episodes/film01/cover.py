"""python3 cover.py [draft]      YouTube 16:9: the cat is caught at somebody else's table; the title of the video asks, the tag answers"""
import pathlib, sys
import bpy, numpy as np, cv2
from PIL import Image
import film01 as E, timeline as TL
from toy import post as Q; from toy.core import *; from toy.acting import alive
Q.size(1920, 1080); H = pathlib.Path(__file__).resolve().parent; D = pathlib.Path(Q.P.build(TL.EP, 'x')).parent

if __name__ == '__main__':
    dr = 'draft' in sys.argv; raw = str(D / 'cover_raw.png'); setup(*((640, 360, 6, 2) if dr else (1920, 1080, 48, 3))); F = E.Film(TL); q = next(s for s in TL.SHOTS if s['name'] == 't_freeze'); F.pose('t_freeze', .3, .6, q['f0'] / 24 + .3, q['f0'] + 7)
    for p in F.P: p.show(p in (F.tag, F.fork, F.tear))
    F.v.set(x=.44, y=.42, yaw=-22, lean=4, head=(-12, 2, -4), lid=0, wide=1.35, brow=1.1, angry=-.9, mouth=5, look=(-16, -8), hr=(-.40, -.30, .92), hl=(.34, -.26, 1.12), palm=((0, 0, 1), (0, 1, 0)), wdir=(None, (0, .2, 1)))
    F.c.set(x=-.37, y=.10, z=.42, yaw=8, head=(10, -2, 6), lid=.05, wide=.9, brow=1.1, angry=-.8, pupil=.5, mouth=2, look=(18, 6), pr=(-.24, -.22, .30), pl=(.21, -.23, .36), tail=1); F.t.set(x=9); F.c.medal.hide_render = True
    for n in ('pan', 'pancut'):
        for o in bpy.data.objects:
            if o.name.split('.')[0] == n: o.hide_render = True
    F.fork.put(F.c.root.matrix_world @ T(.225, -.27, .37) @ Ry(.42) @ Rx(1.45) @ Sc(1.0)); F.fork.bite(1); F.tear.at(.62); F.tag.root.matrix_local = T(0, -.03, -.02) @ Sc(1.6); key = area((-.9, -1.9, 1.9), (0, .3, 1.0), 1.4, 7, '#fff0dc')
    camera((.03, -1.36, 1.12), (.045, .4, 1.115), 39); render(raw); f = Q.grade(cv2.resize(cv2.cvtColor(cv2.imread(raw), cv2.COLOR_BGR2RGB), (Q.W, Q.HH), interpolation=cv2.INTER_LANCZOS4))
    g = cv2.GaussianBlur(f, (0, 0), 1); Q.paste(f, Q.words([('ВТОРАЯ СЕМЬЯ?!', '#ffe11a', 172)], 26), Q.W / 2, 112); im = Image.fromarray(np.clip(f, 0, 255).astype('u1')); im.save(D / 'cover_draft.png' if dr else H / 'cover.png')
    if not dr: im.save(H / 'cover_youtube.jpg', quality=92); im.resize((320, 180), Image.LANCZOS).save(H / 'cover_small.png')
