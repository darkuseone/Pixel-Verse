"""Cover S01E02 «NO BONUS?!»: Ron with the «BONUS $0.00» slip at the Mattress Kingdom party (code frame) + knit plate + candy title."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import stage as ST
import ep02 as E
from props import ddkit as K
ST.T_NOW[0] = 0.8
big = E.cu('ron', E.C.ron, 0.8, (520, 1080), 16.0, (0.9, 0.2), cx=420, prop_n=E.BONUS, hand_n=(18.0, 46.0))
K.cover_make(big, ['NO BONUS?!'], out=str(pathlib.Path(__file__).parent / 'cover.png'), title_size=100)
print('cover.png')
