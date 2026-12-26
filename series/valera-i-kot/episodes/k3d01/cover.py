"""3D sketch cover «ТЁЩА НА ПОРОГЕ!» — code only: Gena in panic in the hallway, Raisa with bags and pies in the open door;
blue enamel plank at the top of the 3:4 grid zone and the frosty title under it (covergen2.enamel_plank / title).
  python3 cover.py [Z sy dx]   ->  cover.png, covers/cover_k3d01.png, cover_grid.png"""
import sys, pathlib, math; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image
import paths as P
import covergen2 as CG
import overlays as O
import k3d01 as E
from props import folk as Fk

HERE = pathlib.Path(__file__).resolve().parent
TITLE = ['ТЁЩА', 'НА ПОРОГЕ!']
PLANK = 'ВАЛЕРА И КОТ\n3D'


def frame(t=0.4):
    K, F_ = E.KIT, Fk
    cam = E.R.cine([E.KV(0.0, (-0.1, 1.4, 3.7), (0.0, 1.6, 0.2), 2.9)], 0.0)
    from props import vikfest as VF

    def spr(c2):
        return [K.gena(t, (0.45, 0, 0.75), F_.VPOSE['shout'], flip=True, expr='shock'),
                K.raisa(t, (-0.3, 0, -0.5), 'smug', look=0.6, hand_n=F_.H(5.6, 17.0),
                        prop_n=lambda L_, h: VF.gift_bag(L_, h, 1.0, col=(240, 236, 220), bow=(220, 120, 40))),
                K.cat(t, (-0.8, 0, 1.4), expr='deadpan')]
    return K.shot(E.LIT, cam, t, spr, dyn=E.S.door(88) + E.raisa_luggage(), focus=E.V.dist(cam, (0.3, 1.5, 0.5)), dof=0.4)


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
    for o in (HERE / 'cover.png', dst / 'cover_k3d01.png'): img.save(o)
    print(HERE / 'cover.png')
    grid()
