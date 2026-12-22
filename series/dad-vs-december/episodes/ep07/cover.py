"""Cover S01 bonus «NO RECEIPT?!»: Ron at the returns counter, the scale with its bow still on, the giant box waiting behind him."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import stage as ST
import ep07 as E
from props import ddkit as K
ST.T_NOW[0] = 0.8
big = E.cu(E.C.ron, 'ron', 0.8, (655, 1030), 20.0, (0.9, 0.2), cx=620, cy=416, flip=True, hand_n=(17.5, 41.0), prop_n=E.C.scale_box, sweat=2.0)
K.cover_make(big, ['NO', 'RECEIPT?!'], out=str(pathlib.Path(__file__).parent / 'cover.png'), title_size=92, sub='BONUS • DECEMBER 26')
print('cover.png')
