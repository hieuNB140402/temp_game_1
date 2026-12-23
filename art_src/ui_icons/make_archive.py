"""The pictures of the ARCHIVE cards, from the owner's 64 x 64 files in archive64/.
Usage: python -I make_archive.py <project>/assets/sprites/ui/archive
Saved at four times their size with whole pixels (mipmaps on in the .import), so a row can show them at any size without uneven pixels. Each is moved, whole pixels only, so that what is drawn sits in the middle of a 58 x 58 cell (faint glow and
sparks do not count), so the pictures stand in one line."""
import sys
from pathlib import Path
from PIL import Image

SRC = Path(__file__).resolve().parent / "archive64"
CARDS = {"quai_vat": "card_monsters", "nhan_vat": "card_heroes", "thanh_tuu": "card_feats", "luyen_tap": "card_practice",
         "tu_dien_hieu_ung": "card_lexicon", "ki_luc": "card_records"}

CELL = 58

for src, name in CARDS.items():
    im = Image.open(SRC / f"{src}.png").convert("RGBA")
    x0, y0, x1, y1 = im.getchannel("A").point(lambda a: 255 if a > 90 else 0).getbbox()
    cell = Image.new("RGBA", (CELL, CELL))
    cell.paste(im, ((CELL - x0 - x1) // 2, (CELL - y0 - y1) // 2))
    print(name, "drawn", x1 - x0, "x", y1 - y0)
    cell.resize((CELL * 4, CELL * 4), Image.NEAREST).save(Path(sys.argv[1]) / f"{name}.png", optimize=True)
