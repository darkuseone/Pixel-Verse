"""Cover S01E06 «$79 FOR SANTA?!»: Ron in the Maple Glen Mall Santa village, outraged at the price (code frame) + plate + title."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import stage as ST
import ep06 as E
from props import ddkit as K
ST.T_NOW[0] = 0.8
big = E.cu('ron', E.C.ron, 0.8, (520, 1080), 15.5, (0.9, 0.2), cx=1000, cy=330, hand_n=(26.0, 58.0), sweat=2.0)
K.cover_make(big, ['$79 FOR', 'SANTA?!'], out=str(pathlib.Path(__file__).parent / 'cover.png'), title_size=92)
print('cover.png')
