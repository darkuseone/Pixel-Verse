"""xAI backgrounds for «DAD vs DECEMBER» (16:9, grok-imagine-image-2.0 medium 1k, ~$0.04-0.06 each, 2 variants). Skips existing.
  python3 series/dad-vs-december/gen_bg.py [names...]
Heroes, the elf, every sign / label text, string-light twinkle, snow and steam are drawn in code on top;
backgrounds have no people, no animals, no cars and no text."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'engine'))
import xai

OUT = pathlib.Path(__file__).resolve().parent / 'bg'
OUT.mkdir(exist_ok=True)
STYLE = ('Clean stylized 16-bit cartoon pixel art game background, bold readable shapes, big simple masses, crisp visible pixels, rich '
         'but uncluttered detail, cozy American suburban Christmas sitcom mood, warm tungsten and colorful string lights against cold '
         'blue snowy night or morning, cranberry red, pine green, warm gold, icy blue palette, like a modern indie pixel adventure game, '
         'wide 16:9 scene, eye-level camera, strong sense of depth with clear foreground, middle ground and far background. '
         'No characters, no people, no animals, no pets, no cars, no vehicles, no text, no letters, no numbers, no logos; every sign, '
         'poster, box label, banner and screen is completely blank. ')
BG = {
    'living': 'Interior of a cozy suburban New Jersey family living room at night, eye-level side view: on the left a tall decorated '
              'Christmas tree with colorful string lights and wrapped presents under it; in the middle a brick fireplace with a low glowing '
              'fire, stockings hanging from the mantel, and above the mantel a wide empty wooden wall shelf; a puffy beige couch with throw '
              'pillows in front; on the right a carpeted staircase going up to a dark upstairs hallway with a closed door and a thin line of '
              'blue light under it. Big window with snow falling outside and the neighbor house lights glowing. Warm lamp light, '
              'carpet floor across the lower third, empty.',
    'kitchen': 'Interior of a suburban family kitchen at night, eye-level side view: a long counter across the middle with a big stainless '
               'steel sink in the center under a dark window with frost and falling snow outside, a dish rack, a coffee maker; on the left '
               'a tall refrigerator covered with kids drawings and magnets (blank papers); on the right a stove with a small glowing clock '
               'display (blank), upper wooden cabinets with a little garland, a paper towel roll; one warm pendant light over the sink. '
               'Tiled floor across the lower third, empty.',
    'yard': 'Exterior wide eye-level view of two neighboring suburban houses in New Jersey at night in winter, seen from the street across '
            'the front lawns: on the left a modest two-story house with a covered front porch, a garage door, warm windows and '
            'moderate Christmas lights; on the right a bigger house absolutely covered in thousands of colorful Christmas lights on every '
            'edge, bushes and trees, glowing reindeer lawn decorations; snowy front lawns, a shoveled driveway, a mailbox on a post at '
            'the curb, a dark blue starry night sky, falling snow; across the lower third a snowy sidewalk and the curb. Empty.',
    'porch': 'Exterior of the front porch of a suburban house on a bright snowy winter morning, eye-level side view: white wooden porch '
             'railings with a pine garland and a big wreath, a red front door with a small window and a video doorbell next to it, a '
             'doormat, porch steps on the right going down to a snowy front yard, a sloped roof edge with snow above, icicles, a '
             'potted pine with lights; pale blue morning sky, snow-covered street and other houses in the distance. Empty porch floor '
             'across the lower third, no packages.',
    'office': 'Interior of a mattress store showroom decorated for an office holiday party, eye-level wide view: rows of display beds and '
              'mattresses with pillows, a long folding table on the right covered with a red tablecloth holding a pile of wrapped gifts '
              'and a big shiny gold gift box with a bow in the middle, a sad small artificial Christmas tree, tinsel garlands and paper '
              'snowflakes hanging from the ceiling, a tall metal shelf with pillows on the left, a karaoke speaker on a stand, a blank '
              'banner on the back wall, glass storefront doors on the far left looking into a mall corridor. Fluorescent light plus '
              'colorful string lights, carpet floor across the lower third, empty.',
    'lot': 'Exterior of a nearly empty big-box store parking lot at dawn in winter in New Jersey, eye-level wide view: a long low store '
           'building far behind with a blank glowing sign and closed glass doors, tall parking lot lamps still on, a row of shopping cart '
           'corrals, plowed snow piles, painted parking lines on wet asphalt across the lower third, a pink and orange sunrise sky with '
           'cold blue clouds, light snow falling. Empty, no cars.',
    'mall': 'Interior of a suburban shopping mall at Christmas, eye-level wide view of a Santa village: in the center a big red velvet '
            'throne chair on a small stage with fake snow, a white picket fence around it, giant candy canes, a decorated tree, a gingerbread '
            'house photo booth with a ring light and a camera on a tripod, a small counter with a blank price board and a card '
            'terminal, rope line posts in front; storefronts with blank glowing signs on two levels behind, skylights, hanging ornaments '
            'and garlands. Shiny tiled floor across the lower third, empty, no people.',
    'returns': 'Interior of a big-box store on the day after Christmas, eye-level wide view of the customer returns area: on the left a '
               'long chest-high customer service returns counter with a cash register, a barcode scanner and a small brass service bell on '
               'it; behind the counter tall metal shelves overflowing with a huge messy pile of returned opened gift boxes, crumpled '
               'wrapping paper, ribbons and small kitchen appliances; above the counter a big hanging blank rectangular sign; on the '
               'right a queue lane with rope posts leading back to the store entrance with glass doors and snowy grey morning light, '
               'shopping carts full of gift boxes parked along the wall, a half taken-down Christmas garland drooping from the ceiling. '
               'Fluorescent store light, shiny tiled floor across the lower third, empty, no people.',
}

if __name__ == '__main__':
    names = sys.argv[1:] or list(BG)
    for n in names:
        outs = [OUT / f'{n}.png', OUT / f'{n}_b.png']
        if outs[0].exists(): print('skip', n); continue
        xai.generate(STYLE + BG[n], [str(o) for o in outs])
