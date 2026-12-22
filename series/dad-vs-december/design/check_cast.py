"""Rig check BEFORE a render: every hero of the series on a flat grey, large, with the props of the episode.
python3 series/dad-vs-december/design/check_cast.py out.png   → look for: torn / self-crossing shapes, details that slid off their
part (badge, buttons, pattern), text under fingers, light in the slits, holes. Add the new poses / props of an episode to W."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'engine'))
import numpy as np
from PIL import Image
from props import ddpix as DP, ddcast as C

W = [(C.fenwick, dict(prop_n=C.terminal, hand_n=(15.0, 46.0), mouth_=.6)), (C.fenwick, dict(hand_n=(17.0, 61.0), hand_f=(-17.0, 61.0), mouth_=.5)),
     (C.ron, dict(prop_n=C.scale_box, hand_n=(17.5, 41.0), expr='shout', mouth_=.8, sweat=2.0)),
     (C.ron, dict(prop_n=C.phone, hand_n=(17.5, 54.0), expr='beaming', mouth_=.5)),
     (C.linda_box, dict(up=1.0, flip=True)), (C.linda_box, dict(up=0.0, flip=True, mouth_=.5, expr='deadpan')),
     (C.linda, dict(flip=True, hand_n=(15.0, 50.0), prop_n=lambda sp, h: C.pretzel(sp, h, bite=True), mouth_=.4)),
     (C.tinsel, dict(pad=True, mouth_=.4)), (C.kay, dict(mouth_=.4)), (C.chad, dict(mouth_=.4))]


def one(fn, s=9.0, **k):
    at = (260, 640) if fn is C.tinsel else (260, 860)
    return DP.render(fn, s=s * (1.4 if fn is C.tinsel else 1), bg=(120, 128, 140), size=(520, 900), at=at, **k)


ims = [one(f, **k) for f, k in W]
n = (len(ims) + 1) // 2
Image.fromarray(np.concatenate([np.concatenate(ims[:n], 1), np.concatenate(ims[n:], 1)], 0)).save(sys.argv[1])
