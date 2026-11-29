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
    'tree_market': 'A small Christmas tree market (ёлочный базар) on a snowy evening next to a Soviet corner grocery store: a fenced lot '
                   'with a low wooden picket fence, dozens of fresh fir trees in netting leaning against the fence and stacked on the '
                   'ground, a simple wooden sales counter booth with a little snowy roof on the left half of the scene (the counter top '
                   'is clear and empty), a big empty shop window glowing warm yellow behind, strings of colorful light bulbs zigzagging '
                   'over the lot on wires, a lamp post, deep fresh snow, falling snowflakes, deep blue evening sky, cosy festive mood, '
                   'rich saturated colors.',
    'bench_fest': 'The entrance of a Soviet panel apartment block on a December evening, decorated for New Year: a metal entrance door '
                  'on the left third under a small concrete canopy with a warm lamp, a string of colourful light bulbs and silver tinsel '
                  'along the canopy edge, a long empty wooden bench covered with a thin layer of snow in the centre-right of the scene '
                  '(room for three people to sit), a small fir tree in a bucket decorated with old glass baubles next to the bench, '
                  'paper snowflake cut-outs stuck on the ground-floor windows, warm yellow windows above, a blank notice board on the '
                  'wall, a rubbish bin with a snow cap, deep snow, falling snowflakes, purple-pink twilight sky, cosy festive mood, '
                  'rich saturated colors.',
    'living_room': 'A cosy Soviet panel-flat living room on a December evening, front view: a big red-and-brown oriental carpet hanging '
                   'on the back wall, a lacquered wall unit (сервант) with crystal glasses and a little china on the left, an old CRT '
                   'television on a stand with a lace doily, a worn brown armchair in the middle left, a tall dark wooden wardrobe on '
                   'the far right, a crystal chandelier hanging from the ceiling, a window with frost patterns and a string of colourful '
                   'light bulbs along the curtain, parquet floor with a rug; the floor area in the right-centre in front of the wardrobe is '
                   'completely empty (room for a Christmas tree), warm lamp light mixed with blue light from the window, cosy festive '
                   'mood, rich saturated colors.',
}


def main(names):
    for n in names or BG:
        out = OUT / f'{n}.png'
        if out.exists(): print('skip', out); continue
        xai.generate(STYLE + BG[n], [str(out)])
        print(out)


if __name__ == '__main__':
    main(sys.argv[1:])
