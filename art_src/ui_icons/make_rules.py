"""The rules button's icon: an open scroll, mirrored left to right.   python3 art_src/ui_icons/make_rules.py assets/sprites/ui/icon_rules.png"""
import sys
from PIL import Image
P = {'.': None, 'o': '#120d0b', 'k': '#5a3a1e', 'K': '#8a5c2e', 'p': '#e8d3a0', 'P': '#fbeec8', 's': '#c2a06a', 'd': '#94723f', 'i': '#5c4630', 'g': '#c98a2c', 'G': '#ffd56a'}
ROWS = ["ooo.ooooooo","oKooPPPPPPP","oKkoppppppp","oKkosssssss","okkoddddddd","ooooooooooo","..osppppppp","..osppppppG","..ospppppGg","..osppppppg","..osppppppp",
"..ospiiiiii","..osppppppp","..osppppppp","..osppiiiii","..osppppppp","..osppppppp","..ospiiiiii","..osppppppp","..osddddddd","ooooooooooo","oKooPPPPPPP","oKkoppppppp","oKkosssssss","okkoddddddd","ooo.ooooooo"]
S = 4
im = Image.new('RGBA', (22, len(ROWS)), (0, 0, 0, 0))
for y, r in enumerate(ROWS):
    assert len(r) == 11, (y, r)
    for x, c in enumerate(r):
        if P[c]:
            v = tuple(int(P[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
            im.putpixel((x, y), v); im.putpixel((21 - x, y), v)
out = Image.new('RGBA', (28, 28), (0, 0, 0, 0)); out.alpha_composite(im, (3, 1))
out.resize((28 * S, 28 * S), Image.NEAREST).save(sys.argv[1])
