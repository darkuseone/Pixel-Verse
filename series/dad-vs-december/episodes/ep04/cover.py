"""Cover S01E04 «DELIVERED?!»: Ron on the empty porch showing the phone (code frame) + knit plate + candy title."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import stage as ST
import ep04 as E
from props import ddkit as K
ST.T_NOW[0] = 0.8
big = E.cu('ron', E.C.ron, 0.8, (520, 1080), 15.0, (0.9, 0.3), cx=520, cy=330, prop_n=E.PHONE, hand_n=(19.0, 46.0), sweat=1.5)
K.cover_make(big, ['DELIVERED?!'], out=str(pathlib.Path(__file__).parent / 'cover.png'), title_size=84)
print('cover.png')
