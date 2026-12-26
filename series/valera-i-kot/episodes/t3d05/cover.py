"""python3 cover.py [draft]"""
import pathlib
H = pathlib.Path(__file__).resolve().parent
import t3d05 as E, timeline as T
from toy.cover import make
if __name__ == '__main__': make(E, T, H, ('check', 0.62), ((0.24, -2.62, 1.0), (0.04, -0.66, 0.9), 59), [('КАКОЙ', '#ffffff', 180), ('ЧЕК?', '#ffe11a', 200)])
