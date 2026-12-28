"""The owner's paintings of the heroes, cut for the game: the avatar and the band with the eyes that is seen in the slash as the ultimate begins (scenes/battle/UltimateCut.gd).
  <venv python> -I art_src/hero_pictures/make.py art_src/hero_pictures/source <project>
Per picture: what stands in the middle of the slash (x, y), the avatar's square (x, y, side) and the two eyes. Writes assets/sprites/ui/avatars/<hero>.png and
assets/sprites/cutin/<picture>.png (only what the slash can show), assets/sprites/paint/<hero>.png (the whole of it), assets/sprites/ui/heroes/<hero>.png (CARDS: the list of heroes, the ARCHIVE, the unlock) and prints the FACE and EYES tables of UltimateCut.gd."""
import sys, os
from PIL import Image

LEFT, RIGHT, HIGH = 720, 760, 270   # source pixels kept round the face
SIDE = 320
LIFT = {'hero_hellfire_samurai': 0.74, 'hero_valeria_veyr': 0.74, 'hero_aldric_veyr': 0.92, 'hero_althea_cineris': 0.92}   # gamma of the avatars: small, the dark ones sank into their frames
CARDS = {   # x, y, width, height: a low wide card shows all of the width, a high one all of the height round its middle (HeroCard.painting)
    'hero_aldric_veyr': (415, 0, 760, 900),
    'hero_hellfire_samurai': (640, 0, 760, 900),
    'hero_althea_cineris': (388, 0, 523, 620),
    'hero_valeria_veyr': (425, 0, 760, 900),
}
CARD = (608, 720)
CARD_LIFT = {'hero_hellfire_samurai': 0.76, 'hero_valeria_veyr': 0.7, 'hero_aldric_veyr': 0.95, 'hero_althea_cineris': 0.95}
PICS = {
    'hero_aldric_veyr': ((815, 224), (560, 15, 440), ((788, 204), (846, 222))),
    'hero_hellfire_samurai': ((1040, 356), (775, 5, 490), ((1011, 335), (1078, 352))),
    'hero_althea_cineris': ((643, 151), (485, 20, 280), ((625, 137), (661, 155))),
    'hero_valeria_veyr': ((823, 297), (590, 30, 420), ((792, 280), (859, 287))),
    'hero_valeria_veyr_dark': ((801, 299), None, ((770, 285), (836, 290))),
}

HEADS = {   # the pixel figure's head for the button that changes between the two looks (HeroArt): file beside hero_pictures, x, y; 24 cells
    'hero_aldric_veyr': ('hero_aldric/source/original_64x64.png', 20, 1),
    'hero_hellfire_samurai': ('hero_samurai64/source/source/samurai_original.png', 27, 1),
    'hero_althea_cineris': ('hero_althea/source/gown/althea_gown_80x80.png', 29, 4),
    'hero_valeria_veyr': ('hero_valeria/source/mortal.png', 15, 2),
}
WIDE = (1152, 768)   # the whole painting, behind Home and the HERO screen
src, proj = sys.argv[1], sys.argv[2]
eyes = ''
for name, ((fx, fy), face, (a, b)) in PICS.items():
    f = next(p for p in (os.path.join(src, name + e) for e in ('.png', '.jpg')) if os.path.exists(p))
    im = Image.open(f).convert('RGB')
    x0, y0, x1, y1 = max(0, fx - LEFT), max(0, fy - HIGH), min(im.width, fx + RIGHT), min(im.height, fy + HIGH)
    im.crop((x0, y0, x1, y1)).save(os.path.join(proj, 'assets/sprites/cutin', name + '.png'), optimize=True)
    if face:
        x, y, s = face
        im.crop((x, y, x + s, y + s)).resize((SIDE, SIDE), Image.LANCZOS).point([round(255 * (v / 255) ** LIFT[name]) for v in range(256)] * 3).save(
            os.path.join(proj, 'assets/sprites/ui/avatars', name + '.png'), optimize=True)
    if name in CARDS:
        f, hx, hy = HEADS[name]
        Image.open(os.path.join(src, '../..', f)).convert('RGBA').crop((hx, hy, hx + 24, hy + 24)).save(os.path.join(proj, 'assets/sprites/ui/heroes', name + '_px.png'), optimize=True)
        im.resize(WIDE, Image.LANCZOS).point([round(255 * (v / 255) ** CARD_LIFT[name]) for v in range(256)] * 3).save(os.path.join(proj, 'assets/sprites/paint', name + '.png'), optimize=True)
        x, y, w, h = CARDS[name]
        im.crop((x, y, x + w, y + h)).resize(CARD, Image.LANCZOS).point([round(255 * (v / 255) ** CARD_LIFT[name]) for v in range(256)] * 3).save(
            os.path.join(proj, 'assets/sprites/ui/heroes', name + '.png'), optimize=True)
    print('\t"%s": Vector2(%d, %d),' % (name, fx - x0, fy - y0))
    eyes += '\t"%s": [Vector2(%d, %d), Vector2(%d, %d)],\n' % (name, a[0] - x0, a[1] - y0, b[0] - x0, b[1] - y0)
print('----')
print(eyes, end='')
