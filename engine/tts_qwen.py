"""Free voices on our own CPU: Qwen3-TTS VoiceDesign (Apache 2.0, commercial use allowed). A voice is born from a description, nobody is cloned.
  venv: python3 -m venv --system-site-packages qv && qv/bin/pip install qwen-tts      weights (4.5 GB): huggingface.co or modelscope.cn, Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign
  qv/bin/python engine/tts_qwen.py <weights dir> jobs.json <out dir>      jobs = [[name, seed, description, text], …]      ~4 s of work per second of speech (float32; bfloat16 is far slower)"""
import json, sys, time
import soundfile as sf, torch
from qwen_tts import Qwen3TTSModel

if __name__ == '__main__':
    torch.set_num_threads(4); m = Qwen3TTSModel.from_pretrained(sys.argv[1], device_map='cpu', dtype=torch.float32)
    for name, seed, ins, text in json.load(open(sys.argv[2])):
        t = time.time(); torch.manual_seed(seed); w, sr = m.generate_voice_design(text=text, language='Russian', instruct=ins); sf.write(f'{sys.argv[3]}/{name}.wav', w[0], sr); print(name, round(len(w[0]) / sr, 1), 's audio in', round(time.time() - t), 's', flush=True)
