"""xAI textures for the 3D special (02.12.2026): flat front-on swatches, later pixelised and tiled in engine/r3d.py. ~$0.06 each.
  python3 series/valera-i-kot/gen_tex3d.py [names...]"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'engine'))
import xai

OUT = pathlib.Path(__file__).resolve().parent / 'tex'
STYLE = ('Flat front-on texture swatch filling the whole square image, no perspective, no objects in front, even lighting, '
         'detailed pixel-art game texture, crisp visible pixels, rich colors. No text, no letters, no numbers, no people. ')
TEX = {
    'wall_podezd': 'A Soviet apartment entrance hall wall: the lower 55 percent painted glossy green with chips and scratches, a thin '
                   'dark green stripe, the upper part whitewashed and slightly peeling, a few small cracks, scuff marks.',
    'floor_tiles': 'Old Soviet ceramic floor tiles: small square tiles in a brown, beige and terracotta checker pattern, worn, some '
                   'cracked, dirt in the grout.',
    'lift_wall': 'The inside wall of an old Soviet elevator cabin: brown wood-grain laminate panels with metal strips between them, '
                 'lots of scratches, scribbles of abstract doodles, a burnt mark, chewing-gum spots, warm brown tones.',
    'shaft_wall': 'The concrete wall of an elevator shaft: rough grey concrete blocks with dark stains, rust streaks from bolts, '
                  'cobwebs in the corners, dust.',
    'door_leather': 'A Soviet apartment front door upholstered in brown leatherette, quilted with rows of brass studs forming diamonds, '
                    'worn and scuffed, fills the whole image.',
    'clinic_wall': 'A Soviet polyclinic corridor wall: lower 60 percent glossy pale turquoise oil paint, a thin dark line, upper part '
                   'white paint, slightly scuffed, a few chips, clean institutional look.',
    'train_panel': 'The inside wall panel of an old Soviet sleeper train carriage: light grey-green plastic laminate with a fine '
                   'speckle pattern, aluminium trim strips, a few scratches.',
    'garage_brick': 'An old garage wall of dark red Soviet bricks with crumbling mortar, oil stains, soot and a few chips, slightly '
                    'uneven.',
    'snow_ice': 'Frozen lake ice seen from above: pale blue ice with white cracks, patches of blown snow, a few scratches from skates.',
}


def main(names):
    for n in names or TEX:
        out = OUT / f'{n}.png'
        if out.exists(): print('skip', out); continue
        xai.generate(STYLE + TEX[n], [str(out)], aspect='1:1')
        print(out)


if __name__ == '__main__':
    main(sys.argv[1:])
