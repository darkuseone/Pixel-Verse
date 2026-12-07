"""Model sheet «DAD vs DECEMBER» from the real sprites (props/ddcast.py, manner props/ddpix.py).  python3 cast_sheet.py -> cast_sheet.png"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import overlays as O
from props import ddpix as DP, ddcast as C
from props.dibspix import blit

W, H = 2400, 1500
big = np.zeros((H, W, 3), np.uint8)
yy = np.linspace(0, 1, H)[:, None, None]
big[:] = (np.array((30, 70, 50)) * (1 - yy) + np.array((200, 40, 50)) * yy).astype(np.uint8)
def put(fn, x, y, s, flip=False, **kw):
    sp = DP.draw(fn, s, flip=flip, **kw); blit(big, sp, x, y, s, None, flip); return sp
put(C.ron, 240, 980, 8.0, expr='system')
put(C.ron, 560, 980, 8.0, expr='triumph', santa=True)
put(C.linda, 860, 980, 8.0, expr='bored')
put(C.kay, 1120, 980, 8.0, expr='bored', ring=True)
put(C.chad, 1420, 980, 8.0, expr='bro')
put(C.fenwick, 1720, 980, 8.0, expr='beaming', prop_n=C.mic, hand_n=(9.0, 40.0))
put(C.tinsel, 2060, 980, 8.0 * 3.2 * C.TINSEL_K, expr='noir', pad=True)
for i, e in enumerate(['system', 'smug', 'furious', 'stunned', 'scheme', 'hurt', 'dead', 'triumph']):
    sp = DP.draw(C.ron, 12.0, expr=e, legs=False)
    hx, hy = sp.anchors['head']
    blit(big, sp, 160 + i * 290 - hx * 12, 1420 + hy * 12, 12.0, None)
im = Image.fromarray(big); d = ImageDraw.Draw(im); d.fontmode = '1'
d.text((60, 40), 'DAD vs DECEMBER — CAST', font=O.pfont(48), fill=(255, 255, 255))
for x, n in [(170, 'RON'), (470, 'RON (SANTA)'), (800, 'LINDA'), (1060, 'KAYLEIGH'), (1380, 'CHAD'), (1650, 'FENWICK'), (2010, 'TINSEL')]:
    d.text((x, 1010), n, font=O.pfont(26), fill=(255, 240, 200))
im.save(pathlib.Path(__file__).with_name('cast_sheet.png')); print('ok')
