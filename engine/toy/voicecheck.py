"""python3 engine/toy/voicecheck.py <slug> <ep> [voice dir]     every cut line on its own: does it start and end in silence, is there a hole in it, what does a whisper hear?
Prints only what is off (and the number of lines that are fine).  Run it after cut_voice, before the render."""
import difflib, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from bounds import *
from bounds import _words
slug, ep = sys.argv[1:3]; V = pathlib.Path(__file__).resolve().parents[2] / 'series' / slug / 'voice'; D = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else V / f'{ep}_t'; ok = 0
L = json.load(open(V / ep / 'dialogue.json')); part = sys.argv[4] if len(sys.argv) > 4 else '0/1'; i, n = map(int, part.split('/'))
for k, who, txt in L[i::n]:
    f = D / f'{k}.mp3'
    if not f.exists(): print(k, 'no file'); continue
    x = load(f); e = level(x); body = np.where(e > QUIET)[0]; bad = []; pk = np.percentile(e, 95)
    a, b = e[body[0]:body[0] + 6].max() - pk, e[body[-1] - 5:body[-1] + 1].max() - pk                    # a cut through a voice starts or stops loud
    if body[0] * H / SR < .012 and a > -14: bad.append(f'starts loud {a:.0f} dB')
    if b > -14: bad.append(f'stops loud {b:.0f} dB')
    W = _words(f); heard = clean(' '.join(w[0] for w in W)); want = clean(txt); r = difflib.SequenceMatcher(None, want, heard, False).ratio()
    if r < .86: bad.append(f'heard {r:.2f}: ' + ' '.join(w[0].strip() for w in W) + ' | want: ' + re.sub(r'\[[^\]]*\]', '', txt).replace('\u0301', ''))
    if bad: print(k, '; '.join(bad), flush=True)
    else: ok += 1
print(ep, part, 'fine', ok, flush=True)
