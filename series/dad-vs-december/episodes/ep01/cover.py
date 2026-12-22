"""Cover S01E01 «FORGOT THE ELF?!»: Ron in the dark with the phone flashlight, the elf on the shelf behind (code frame) + knit plate +
candy-cane title."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import stage as ST
import ep01 as E
from props import ddkit as K
ST.T_NOW[0] = 2.2
big = E.ron_cu(2.2, (470, 1060), 15.5, (0.95, 0.2), sweat=1.0)
K.cover_make(big, ['FORGOT', 'THE ELF?!'], out=str(pathlib.Path(__file__).parent / 'cover.png'), title_size=96)
print('cover.png')
