"""Cover S01E05 «$400 FOR A TOY?!»: Ron in the Big Buy Box lot at dawn, sweating over his card (code frame) + plate + candy title."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import stage as ST
import ep05 as E
from props import ddkit as K
ST.T_NOW[0] = 0.8
big = E.cu('ron', E.C.ron, 0.8, (520, 1080), 15.5, (0.9, 0.2), cx=600, cy=330, prop_n=E.GLOOMIE, hand_n=(19.0, 46.0), sweat=2.0)
K.cover_make(big, ['$400 FOR', 'A TOY?!'], out=str(pathlib.Path(__file__).parent / 'cover.png'), title_size=92)
print('cover.png')
