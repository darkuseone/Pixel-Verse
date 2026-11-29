"""xAI backgrounds for «Валера и кот» season 3 «До Нового года» (16:9 1280x720, ~$0.06 each). Skips existing files.
  python3 series/valera-i-kot/gen_bg3.py [names...]
No people, no text, no cars (snow-buried cars, heroes, signs, light and particles are drawn in code on top)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'engine'))
import xai

OUT = pathlib.Path(__file__).resolve().parent / 'bg'
STYLE = ('Detailed HD pixel art game background, modern indie pixel-art adventure game look, crisp visible pixels, rich environmental detail, '
         'shabby post-Soviet nine-storey panel apartment block, deep winter, December, wide 16:9 scene, front view, eye level. No characters, '
         'no people, no animals, no cars, no vehicles, no text, no letters, no numbers, no symbols; any signs and papers are completely blank. ')
BG = {
    'yard_snow': 'A Soviet apartment courtyard right after a huge overnight snowfall, early winter morning blue hour with pale pink sky: '
                 'the grey panel building fills the background with rows of windows, a few warm yellow lit windows; on the far left an '
                 'entrance porch (podъезд) with a small concrete canopy covered in a thick snow cap, a metal door with a lamp above it and a '
                 'wooden bench beside it buried in snow; in front of the building a wide flat snow-covered parking strip that is completely '
                 'empty and smooth, deep untouched snow; in the foreground a strip of snowy road with tyre ruts; a bare birch tree and a '
                 'street lamp on the right, icicles on the canopy, snow on window sills, soft cold light, gentle snowfall.',
}


def main(names):
    for n in names or BG:
        out = OUT / f'{n}.png'
        if out.exists(): print('skip', out); continue
        xai.generate(STYLE + BG[n], [str(out)])
        print(out)


if __name__ == '__main__':
    main(sys.argv[1:])
