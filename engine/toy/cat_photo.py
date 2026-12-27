"""The cat's official photo for signs and frames -> library/toy/cat_photo.png"""
import pathlib, sys; R = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / 'engine')]
from toy.core import *; from toy import cast as C; from toy.room import box
setup(560, 560, 24, 1); c = C.Cat(); c.set(yaw=0, head=(6, 2, 5), lid=.3, low=.3, pupil=.75, brow=.8, mouth=1, look=(0, 4)); box('bg', (0, .9, .9), (4, .02, 4), mat('bgp', '#58c8f0', .9), 0); area((-.8, -1.6, 1.8), (0, 0, .7), 1.2, 60, '#fff0dc'); area((1.2, -1.2, 1.2), (0, 0, .7), .8, 20, '#c0d8ff'); camera((.0, -1.75, .84), (0, 0, .74), 27); render(str(R / 'library/toy/cat_photo.png'))
