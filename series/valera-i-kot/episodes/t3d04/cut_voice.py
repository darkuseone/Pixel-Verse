"""take A -> voice/t3d04_t/<key>.mp3"""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
from toy.kit import cut_voice
MOUSE = 'asetrate=44100*1.28,aresample=44100,atempo=0.86'; ROBOT = 'highpass=f=260,lowpass=f=4300,aecho=0.8:0.7:9:0.55,tremolo=f=48:d=0.45,volume=1.25'
cut_voice('valera-i-kot', 't3d04', 'A', swap={'c5': 'B'}, head={'c5': 20.24}, foot={'c5': 23.64}, level={'c5': .16}, fx={'c5': 'equalizer=f=2400:t=q:w=1:g=4'}, keep={'c1': .12, 'c2': .4, 'c5': .6}, tempo=1.06, gap0=.08)
