"""python3 cover.py [draft]"""
import pathlib
H = pathlib.Path(__file__).resolve().parent
import t3d07 as E, timeline as T
from toy.cover import make
if __name__ == '__main__': make(E, T, H, ('call', 0.3), ((0.26, -1.70, 0.96), (0.24, 0.55, 0.86), 52), [('АЛЛО,', '#ffffff', 190), ('КЛИНИКА?', '#ffe11a', 160)])
