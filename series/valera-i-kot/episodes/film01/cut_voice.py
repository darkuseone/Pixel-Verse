"""takes film01_s1…s5 -> voice/film01_t/<key>.mp3 + the joined dialogue.json (one take per scene, 27.12.2026)"""
import json, pathlib, shutil, sys; R = pathlib.Path(__file__).resolve().parents[4]; sys.path.insert(0, str(R / 'engine'))
from toy.kit import cut_voice
V = R / 'series/valera-i-kot/voice'; MOUSE = 'asetrate=44100*1.28,aresample=44100,atempo=0.86'; (V / 'film01').mkdir(exist_ok=True); (V / 'film01_t').mkdir(exist_ok=True); D = []
KW = dict(gap0=.26, tempo=1.03, tail=20)                                                                        # a film breathes: longer pauses inside a line than in a short
for s, k in (('s1', {}), ('s2', dict(keep=dict(c16=.7, v11=.4, v16=.45))), ('s3', dict(keep=dict(v23=.55))), ('s4', dict(keep=dict(v25=.9), fx=dict(z01=MOUSE))), ('s5', {})):
    e = f'film01_{s}'; cut_voice('valera-i-kot', e, 'A', **KW, **k); D += json.load(open(V / e / 'dialogue.json'))
    for f in (V / f'{e}_t').glob('*.mp3'): shutil.move(f, V / 'film01_t' / f.name)
    (V / f'{e}_t').rmdir()
D = [[k, 'mouse' if k == 'z01' else w, x] for k, w, x in D]; json.dump(D, open(V / 'film01/dialogue.json', 'w'), ensure_ascii=False, indent=0); print(len(D), 'lines')
