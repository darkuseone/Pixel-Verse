"""Covers for the week-3 3D sketches (the k3d12 layout: the enamel plank at the top of the 3:4 grid zone, the title under it, the
code-rendered frame below; cover_grid.png = the profile-tile preview).  make(E, frame, title, ep, here)"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'engine'))
import numpy as np
from PIL import Image
import paths as P
import covergen2 as CG

PLANK = 'ВАЛЕРА И КОТ\n3D'


def cover(big, title):
    small = np.array(Image.fromarray(big).resize((CG.W, CG.H), Image.NEAREST))
    F = small.copy()
    yb = CG.enamel_plank(F, PLANK, 136, 24)
    CG.title(F, title, yb + 22, 60, max_w=524, gap=8)
    m = np.any(F != small, axis=2)
    m2 = np.repeat(np.repeat(m, 2, 0), 2, 1)
    F2 = np.repeat(np.repeat(F, 2, 0), 2, 1)
    out = big.astype(np.float32)
    shade = np.zeros((out.shape[0], 1, 1), np.float32)
    shade[:600] = 0.42
    shade[600:760, 0, 0] = np.linspace(0.42, 0.0, 160)
    out = (out * (1 - shade)).astype(np.uint8)
    out[m2] = F2[m2]
    return out


def make(frame_big, title, ep, here, slug='valera-i-kot'):
    here = pathlib.Path(here)
    img = Image.fromarray(cover(frame_big, title))
    dst = P.series(slug) / 'covers'; dst.mkdir(exist_ok=True)
    for o in (here / 'cover.png', dst / f'cover_{ep}.png'): img.save(o)
    w, h = img.size; h34 = int(w * 4 / 3); y0 = (h - h34) // 2
    img.crop((0, y0, w, y0 + h34)).resize((w // 4, h34 // 4), Image.LANCZOS).save(here / 'cover_grid.png')
    print(here / 'cover.png')
