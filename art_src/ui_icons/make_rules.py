"""The rules button's icon: a charred decree nailed up on iron, sealed with a black eclipse; the same left and right.   python3 -I art_src/ui_icons/make_rules.py assets/sprites/ui/icon_rules.png"""
import sys
from PIL import Image
P = {'.': None, 'o': '#0d0b10', 'i': '#2c2a33', 'I': '#56545f', 'L': '#8c8a92', 'W': '#cfc8ba', 'd': '#5a4230', 'p': '#a08460', 'P': '#c4a87c', 'H': '#dcc69c', 'k': '#33231c', 'b': '#23140f',
     'r': '#6e1216', 'R': '#ae2622', 'e': '#e0662a', 'E': '#ffb45a'}
# the left half of 28 cells
ROWS = ["...o..........", "..oLo.........", "..oIo......ooo", ".ooIoooooooIII", "oWLLLLLLLLLILL", "oIIIIIIIIIiIii", ".ooiooooooooii", "..oio.okkkkkoo", "...o.okdpPPPPP", "....okdpPHHHHH", "....okdpPHHHHH",
        "....okdpPkkkkk", "....okdpPHHHHH", "....okdpPPkkkk", "....okdpPPPPPP", "....okdpPPPPPP", "....okdpPPPPPP", "....okddpPPPPP", ".....okdpPPPPP", ".....okdppPPPP", "....okddppPPPP", "....okddppPPPP", "....obkddppPPP", ".....obkddppPP",
        ".....obbkdkddp", "......obobkbdd", ".......o.obbob", "..........o.oo"]
SEAL = ["...ooo", ".oorRR", ".orRRR", "orReEE", "oRReoo", "oReooo", "oReooo", "orReoo", "orRReE", ".orrRR", ".ooorr", "...ooo"]      # red wax, an eclipse pressed into it
for y, q in enumerate(SEAL):
    ROWS[15 + y] = ROWS[15 + y][:8] + "".join(b if a == "." else a for a, b in zip(q, ROWS[15 + y][8:]))
S = 4
im = Image.new('RGBA', (28, 28), (0, 0, 0, 0))
for y, r in enumerate(ROWS):
    assert len(r) == 14, (y, r, len(r))
    for x, c in enumerate(r):
        if P[c]:
            v = tuple(int(P[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
            im.putpixel((x, y), v); im.putpixel((27 - x, y), v)
im.resize((28 * S, 28 * S), Image.NEAREST).save(sys.argv[1])
