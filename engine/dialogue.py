"""One live take of a whole scene (ElevenLabs text-to-dialogue): the voices answer each other, so it sounds like people, not lines.
  python3 engine/dialogue.py <slug> <ep> <out name> [seed] [char=voice_id …]
voice/<ep>/dialogue.json = [[key, who, text], …]  ->  voice/<ep>/<out>.mp3 + <out>.json (start / end of every line and its characters)
Key: ELEVENLABS_API_KEY (never printed)."""
import base64, json, os, sys, urllib.request
import paths as P


def main(slug, ep, out, *a):
    b = P.series(slug); V = {k: v['voice_id'] for k, v in json.load(open(b / 'voices.json'))['characters'].items()}
    seed = None
    for x in a:
        if '=' in x: k, v = x.split('='); V[k] = v
        else: seed = int(x)
    D = json.load(open(b / 'voice' / ep / 'dialogue.json'))
    body = dict(inputs=[dict(text=t, voice_id=V[w]) for _, w, t in D], model_id='eleven_v4', language_code='ru')
    if seed is not None: body['seed'] = seed
    r = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_128', json.dumps(body).encode(),
                               {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=300) as q: R = json.load(q); cost = q.headers.get('character-cost')
    except urllib.error.HTTPError as e: sys.exit(f'HTTP {e.code}: {e.read()[:500]!r}')
    d = b / 'voice' / ep; (d / f'{out}.mp3').write_bytes(base64.b64decode(R['audio_base64']))
    al = R.get('alignment') or R.get('normalized_alignment'); seg = []
    for s in R.get('voice_segments', []):
        i, j = s['character_start_index'], s['character_end_index']
        seg.append(dict(key=D[s['dialogue_input_index']][0], who=D[s['dialogue_input_index']][1], t0=s['start_time_seconds'], t1=s['end_time_seconds'],
                        ch=al['characters'][i:j], cs=al['character_start_times_seconds'][i:j], ce=al['character_end_times_seconds'][i:j]))
    json.dump(seg, open(d / f'{out}.json', 'w'), ensure_ascii=False)
    print(out, 'cost', cost, 'end', seg[-1]['t1'] if seg else None)
    for s in seg: print(f"  {s['key']:4} {s['t0']:6.2f} {s['t1']:6.2f}")


if __name__ == '__main__': main(*sys.argv[1:])
