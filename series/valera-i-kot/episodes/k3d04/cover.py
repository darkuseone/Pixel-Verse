"""3D sketch cover «ПЛАЦКАРТ!» — code only: Valera on the upper side bunk, Raisa offering an egg, Gena snoring;
blue enamel plank at the top of the 3:4 grid zone and the frosty title under it (covergen2.enamel_plank / title).
  python3 cover.py [Z sy dx]   ->  cover.png, covers/cover_k3d04.png, cover_grid.png"""
import sys, pathlib, math; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image
import paths as P
import covergen2 as CG
import overlays as O
import k3d04 as E
from props import folk as Fk

HERE = pathlib.Path(__file__).resolve().parent
TITLE = ['ПЛАЦКАРТ!']
PLANK = 'ВАЛЕРА И КОТ\n3D'


def frame(t=0.4):
    K = E.KIT
    cam = E.R.cine([E.KV(0.0, (0.0, 1.45, -1.4), (-0.2, 1.3, 0.9), 2.8)], 0.0)
    egg = lambda L_, h: E.VF.ornament(L_, h, 0.5, col=(250, 246, 236))
    spr = [K.valera(t, (0.05, 0, 0.85), 'shout', base=(0.0, 0.0), expr='shock'), E.tamara(t, -0.65, 'bored'),
           E.raisa(t, 'happy', hand_n=E.F.H(4.5, 17.0), prop_n=egg), K.cat(t, E.CP)]
    return E.shot(E.DAY, cam, t, spr, dark=False, dyn=[E.S.cart_at(-0.35, 0.55)], focus=E.V.dist(cam, (0.2, 1.5, 0.85)), dof=0.0)


def cover(big):
    """plank + title drawn on the 540x960 cover grid, pasted 2x over the full-res code frame (scene keeps its own pixel)"""
    small = np.array(Image.fromarray(big).resize((CG.W, CG.H), Image.NEAREST))
    F = small.copy()
    yb = CG.enamel_plank(F, PLANK, 136, 24)
    CG.title(F, TITLE, yb + 22, 64, max_w=524, gap=10)
    m = np.any(F != small, axis=2)
    m2 = np.repeat(np.repeat(m, 2, 0), 2, 1)
    F2 = np.repeat(np.repeat(F, 2, 0), 2, 1)
    out = big.astype(np.float32)
    shade = np.zeros((out.shape[0], 1, 1), np.float32)                    # dark band under plank + title, fading down
    shade[:560] = 0.42
    shade[560:720, 0, 0] = np.linspace(0.42, 0.0, 160)
    out = (out * (1 - shade)).astype(np.uint8)
    out[m2] = F2[m2]
    return out


def grid():
    """TikTok / Reels profile tile preview: the 3:4 centre crop at 1/4 size"""
    im = Image.open(HERE / 'cover.png')
    w, h = im.size; h34 = int(w * 4 / 3); y0 = (h - h34) // 2
    im.crop((0, y0, w, y0 + h34)).resize((w // 4, h34 // 4), Image.LANCZOS).save(HERE / 'cover_grid.png')
    print(HERE / 'cover_grid.png')


if __name__ == '__main__':
    a = [float(s) for s in sys.argv[1:]]
    img = Image.fromarray(cover(frame(*a)))
    dst = P.series(E.TL.SLUG) / 'covers'; dst.mkdir(exist_ok=True)
    for o in (HERE / 'cover.png', dst / 'cover_k3d04.png'): img.save(o)
    print(HERE / 'cover.png')
    grid()
