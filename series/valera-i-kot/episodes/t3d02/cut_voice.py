"""take A -> voice/t3d02_t/<key>.mp3"""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
from toy.kit import cut_voice
cut_voice('valera-i-kot', 't3d02', 'A', keep={'c4': .4, 'c5': .42, 'c8': .4, 'v2': .16, 'c7': .25}, level={'c1': .15, 'v7': .17, 'c5': .115}, tempo=1.12, gap0=.07, drop=('c6', 'v6'))   # «Другое дело» / «Ну жри» are out: the twist hits harder
