"""model sheet of the drawn cast v3 → cast3_sheet.png"""
import os, sys
H0 = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H0 + '/../../..'); sys.path.insert(0, R + '/engine')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from props import vikcast as C, folk as F
X = dict(F.VX); X.update(C.EXTRA); E = lambda n: dict(X[n])
W, H = 2400, 3000; BG = (236, 226, 204); INK = (34, 28, 40); LINE = (206, 192, 164)
im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
f = lambda n, s: ImageFont.truetype(f'{R}/engine/fonts/{n}.ttf', s)
def rgba(sp, k=1):
    a = Image.fromarray(sp['img']); a = a.crop(a.getchannel('A').getbbox()); return a.resize((round(a.width * k), round(a.height * k)), Image.NEAREST)
def stand(sp, cx, y, k=1):
    a = rgba(sp, k); im.paste(a, (round(cx - a.width / 2), y - a.height), a); return a
def ctext(cx, y, s, fo, c=INK): d.text((cx - d.textlength(s, font=fo) / 2, y), s, font=fo, fill=c)
def bust(sp, cx, y, w, h, drop=40, dx=0):
    """a close-up in a window, 1 px of the drawing = 1 px of the sheet"""
    a = Image.fromarray(sp['img']); top = a.getchannel('A').getbbox()[1]
    c = Image.new('RGBA', (w, h), (0, 0, 0, 0)); c.paste(a, (round(w // 2 - sp['anchor'][0] + dx), drop - top), a)
    d.rectangle([cx - w // 2, y, cx + w // 2 - 1, y + h - 1], fill=(222, 208, 178)); im.paste(c, (cx - w // 2, y), c); d.rectangle([cx - w // 2, y, cx + w // 2 - 1, y + h - 1], outline=INK, width=6)
M = 120
d.text((M, 112), 'ВАЛЕРА И КОТ', font=f('PressStart', 72), fill=INK); d.text((M, 214), 'каст v3 / тело одной линией', font=f('JetBrainsMono-Regular', 34), fill=(120, 96, 84))
# the line-up on one floor, the height scale in decimetres
FL = 1230; U = 34
for i in range(0, 25, 5): d.line([(M, FL - i * U), (W - M, FL - i * U)], fill=LINE, width=3)
S = [(C.valera(.3, 'stand', E('normal'), 0, .4, u=U), 440, 'ВАЛЕРА'), (C.zina(.3, 'stand', E('normal'), 0, .4, u=U), 1010, 'ЗИНА'), (C.gena(.3, 'stand', E('joy'), 0, .4, u=U), 1580, 'ГЕНА')]
for sp, x, n in S: stand(sp, x, FL); ctext(x, FL + 34, n, f('PressStart', 34))
ct = C.cat(.4, m=0.0, u=U); k = 1.0 * C.CAT_M / (1.75 / 25); stand(ct, 2080, FL, k); ctext(2080, FL + 34, 'ДЕМБЕЛЬ', f('PressStart', 34))
d.line([(M, FL), (W - M, FL)], fill=INK, width=6)
# gestures
G = 2080; gx = (400, 930, 1450, 1980)
P = [C.valera(.4, 'head', E('panic'), .8, .4, u=26), C.valera(.5, 'point', E('command'), .6, .5, u=26), C.zina(.3, 'head', E('shock'), .8, .4, u=26), C.gena(.4, 'salute', E('joy'), .3, .4, u=26)]
for sp, x in zip(P, gx): stand(sp, x, G)
d.line([(M, G), (W - M, G)], fill=INK, width=6)
# faces
bw, bh, by = 510, 610, 2240; fx = [M + bw // 2 + i * (bw + 40) for i in range(4)]
Q = [(C.valera(.3, 'stand', E('sad'), 0, .3, u=54), -20), (C.zina(.3, 'stand', E('joy'), .5, .4, u=62), 0), (C.gena(.3, 'stand', E('shock'), .7, .4, u=56), -10), (C.cat(.4, m=.9, u=52), 0)]
for (sp, dx), x in zip(Q, fx): bust(sp, x, by, bw, bh, dx=dx)
im.save(H0 + '/cast3_sheet.png'); print(im.size)
