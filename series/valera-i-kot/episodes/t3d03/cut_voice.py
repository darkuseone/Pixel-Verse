"""take A -> voice/t3d03_t/<key>.mp3"""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
from toy.kit import cut_voice
MOUSE = 'asetrate=44100*1.28,aresample=44100,atempo=0.86'; ROBOT = 'highpass=f=260,lowpass=f=4300,aecho=0.8:0.7:9:0.55,tremolo=f=48:d=0.45,volume=1.25'
cut_voice('valera-i-kot', 't3d03', 'A', keep={'v4': .35, 'c2': .12, 'c1': .1}, tempo=1.1, gap0=.07, even=.95, fx={'m1': MOUSE, 'm2': MOUSE})
