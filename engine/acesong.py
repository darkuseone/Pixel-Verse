"""Original songs with Russian vocals on this machine, for free: ACE-Step 1.5 XL turbo (MIT licence), CPU, ~100 s for a 50 s song + one 11 GB download per session.
  pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu ; pip install diffusers transformers accelerate soundfile
  [SEC=50] python3 engine/acesong.py <songs.json> <outdir> key:seed [key:seed …]
songs.json = {key: {cap: english style prompt, lyr: '[Verse]\\n…[Chorus]\\n…', bpm, key: 'A minor'}} (see series/valera-i-kot/music/songs.json). Own lyrics only. Do not run it next to a Blender render."""
import json, os, sys, time


def main(src, out, *jobs):
    import torch, soundfile as sf
    from diffusers import AceStepPipeline
    from huggingface_hub import snapshot_download
    d = os.path.expanduser(os.environ.get('ACE_DIR', '~/.cache/ace15xl')); snapshot_download('ACE-Music/acestep-v15-xl-turbo-diffusers', local_dir=d); torch.set_num_threads(4); S = json.load(open(src)); os.makedirs(out, exist_ok=True)
    p = AceStepPipeline.from_pretrained(d, torch_dtype=torch.bfloat16); sec = float(os.environ.get('SEC', '50'))
    for j in jobs:
        k, seed = j.split(':'); s = S[k]; t = time.time()
        r = p(prompt=s['cap'], lyrics=s['lyr'], audio_duration=sec, vocal_language='ru', num_inference_steps=8, guidance_scale=1.0, bpm=s['bpm'], keyscale=s['key'], timesignature='4', generator=torch.Generator().manual_seed(int(seed)))
        sf.write(f'{out}/{k}_{seed}.wav', r.audios[0].float().cpu().numpy().T, 48000); print(k, seed, f'{time.time() - t:.0f} s', flush=True)


if __name__ == '__main__': main(*sys.argv[1:])
