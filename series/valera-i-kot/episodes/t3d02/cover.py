"""cover.png in the same 3D: the bowl with ДНО, Valera outraged, the cat points.  python3 cover.py [draft]"""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent
import t3d02 as E, timeline as T
import numpy as np, cv2
from PIL import Image
from toy import post as Q, kit
from toy.core import setup, render, camera, pi
import paths as P
DRAFT = 'draft' in sys.argv; D = pathlib.Path(P.build(T.EP, 'x')).parent; RAW = str(D / 'cover_raw.png'); KB = E.KB


class Cover(E.Film):
    def shot(s):
        s.pose('point', .5, 1., 11.6, 278); s.v.set(x=-.06, y=.18, yaw=4, lean=4, head=(4, 0, -7), angry=.9, brow=(1., -.1), lid=(.02, .3), wide=.6, look=(4, -4), mouth=4, hr=(-.29, -.40, .60), hl=(.29, -.40, .60), hands=('grip', 'grip'), wdir=((.15, -1, .1), (-.15, -1, .1)), palm=((1, 0, 0), (-1, 0, 0)))
        s.w.root.matrix_world = E.T(-.03, -.32, .55) @ E.Rx(1.0) @ E.Sc(1.12); hole = np.array(s.w.root.matrix_world @ E.Vector((.055, -.03, .17)))
        pw = (-.19, -.17, .42); s.c.set(x=.53, y=-.60, yaw=-12, head=(-8, 4, 7), lid=.46, low=.2, brow=(.9, .2), look=(-2, 2), mouth=1, pr=pw, pl=(.13, -.14, .2), tail=1.2)
        w0 = np.array(s.c.root.matrix_world @ E.Vector(pw)); s.spoon.matrix_world = E.frame(w0, hole + (.02, -.06, 0) - w0, (0, -1, 0)) @ E.Sc(.85); camera((.18, -2.46, 1.06), (.19, .0, .93), 50, roll=-2 * pi / 180)

if __name__ == '__main__':
    setup(*((360, 640, 4, 1) if DRAFT else (1080, 1920, 24))); F = Cover(T); F.shot(); render(RAW)
    a = cv2.resize(cv2.cvtColor(cv2.imread(RAW), cv2.COLOR_BGR2RGB), (Q.W, Q.HH), interpolation=cv2.INTER_LANCZOS4); f = Q.grade(a)
    Q.paste(f, Q.words([('ДНО', '#ffffff', 190)], 22), Q.W / 2, 318); Q.paste(f, Q.words([('ВИДНО!', '#ffe11a', 178)], 22), Q.W / 2, 510)
    im = Image.fromarray(np.clip(f, 0, 255).astype('u1')); im.save(D / 'cover_draft.png' if DRAFT else H / 'cover.png')
    if not DRAFT: im.crop((0, 240, 1080, 1680)).resize((405, 540)).save(H / 'cover_grid.png')
