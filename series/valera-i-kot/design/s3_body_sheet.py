"""Model sheet S03 (29.11.2026): Valera's sculpted torso (body='s3') next to the S01/S02 two-oval body, in several poses + live faces.
  python3 series/valera-i-kot/design/s3_body_sheet.py  ->  design/s3_body_sheet.png"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import stage as ST
from stage import view_at, Chars, Light
from props import folk as F
import overlays as O

OUT = pathlib.Path(__file__).resolve().parent / 's3_body_sheet.png'
W = np.zeros((720, 1280, 3), np.uint8)
for y in range(720):                                                    # warm-to-cold winter gradient backdrop
    k = y / 719
    W[y] = (int(250 - 120 * k), int(214 - 90 * k), int(160 + 40 * k))
CELLS = [('S01/S02', None, 'stand', 'normal'), ('S03', 's3', 'stand', 'proud'), ('S03', 's3', 'hips', 'annoyed'),
         ('S03', 's3', 'shrug', 'shock'), ('S03', 's3', 'fist', 'shout'), ('S03', 's3', 'hold', 'joy')]
tiles = []
for i, (lab, body, pose, emo) in enumerate(CELLS):
    v = view_at(W, 640, 360, 1.0, 180, 320); ST.set_px(1)
    CH = Chars(); big = v.bg()
    expr = emo if body is None else dict(F.VX[emo])
    F.valera(CH, v.cam(650, 560, 13.0, flip=i % 2 == 1), F.VPOSE[pose], 0.4, 0.0, expr, 'home', hat='ushanka' if i in (3, 4) else None, body=body)
    CH.comp(big, Light(amb=(1.02, 1.0, 0.98)))
    im = Image.fromarray(big).crop((0, 120, 1080, 1800)).resize((360, 560), Image.NEAREST)
    d = ImageDraw.Draw(im); f = O.pfont(14)
    d.rectangle([0, 0, 359, 26], fill=(20, 24, 52)); d.text((12, 6), f'{lab} · {pose} · {emo}', font=f, fill=(255, 236, 160))
    tiles.append(np.asarray(im))
Image.fromarray(np.concatenate([np.concatenate(tiles[:3], 1), np.concatenate(tiles[3:], 1)], 0)).save(OUT)
print(OUT)
