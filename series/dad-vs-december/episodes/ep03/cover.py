"""Cover S01E03 «$847 FOR LIGHTS?!»: Ron with the JE&G bill in the kitchen (code frame) + knit plate + candy title."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import stage as ST
import ep03 as E
from props import ddkit as K
ST.T_NOW[0] = 0.8
big = E.cu('ron', E.C.ron, 0.8, (500, 1080), 15.5, (0.9, 0.3), name='kitchen', cx=560, cy=300, prop_n=E.BILL, hand_n=(18.0, 46.0))
K.cover_make(big, ['$847 FOR', 'LIGHTS?!'], out=str(pathlib.Path(__file__).parent / 'cover.png'), title_size=92)
print('cover.png')
