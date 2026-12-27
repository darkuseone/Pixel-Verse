"""The cover in the same 3D.  <ep>/cover.py:  from toy.cover import make; make(E, T, H, ('shot', 0..1), camera_args, WORDS, tweak=None)
WORDS = [(text, colour, size), (text, colour, size)] at y 318 / 510; heads stay below y 620.  argv 'draft' -> build/<ep>/cover_draft.png"""
import pathlib, sys
import numpy as np, cv2
from PIL import Image
from . import post as Q
from .core import setup, render, camera
import paths as P


def make(E, T, H, at, cam, W, tweak=None, still=None):
    dr = 'draft' in sys.argv; D = pathlib.Path(P.build(T.EP, 'x')).parent; raw = str(D / 'cover_raw.png'); setup(*((360, 640, 4, 1) if dr else (1080, 1920, 24))); F = E.Film(T)
    q = next(s for s in T.SHOTS if s['name'] == at[0]); i = q['f0'] + int((q['f1'] - q['f0'] - 1) * at[1]); n = (q['f1'] - q['f0']) / T.FPS; F.pose(at[0], (i - q['f0']) / T.FPS, n, i / T.FPS, i)
    if tweak: tweak(F)
    camera(cam[0], cam[1], cam[2], roll=cam[3] * np.pi / 180 if len(cam) > 3 else 0); render(raw); f = Q.grade(cv2.resize(cv2.cvtColor(cv2.imread(raw), cv2.COLOR_BGR2RGB), (Q.W, Q.HH), interpolation=cv2.INTER_LANCZOS4))
    for w, y in zip(W, (318, 510)): Q.paste(f, Q.words([w], 22), Q.W / 2, y)
    im = Image.fromarray(np.clip(f, 0, 255).astype('u1')); im.save(D / 'cover_draft.png' if dr else H / 'cover.png')
    if not dr: im.crop((0, 240, 1080, 1680)).resize((405, 540)).save(H / 'cover_grid.png')
