#!/usr/bin/env python3
"""Makes the game's text and number fonts out of Grenze (OFL, https://github.com/google/fonts/tree/main/ofl/grenze, file Grenze[wght].ttf), the roman sister of the
gothic titles (Grenze Gotisch):   <venv python with fontTools> tools/i18n/make_text_fonts.py "<Grenze[wght].ttf>" [project dir]
Grenze is a small letter on a tall line: here it is brought to the height that every size in the game was chosen for (small letters 0.53 of the size, a line of
1.265; the numbers a line of 1.0), so sizes and layouts stay. The digits are as tall as the capitals (Grenze's own are of the old kind, some low, some hanging), and those of the numbers all of one width, so that a count that runs does not shake."""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

SRC = sys.argv[1]
OUT = os.path.join(sys.argv[2] if len(sys.argv) > 2 else os.getcwd(), 'assets', 'fonts')
JOBS = [('Grenze-SemiBold.ttf', 600, 1.18, 1.0, 0.265, False), ('Grenze-Bold.ttf', 750, 1.18, 1.0, 0.265, False), ('Grenze-Number.ttf', 750, 0.91, 0.8, 0.2, True)]

for name, weight, size, up, down, even in JOBS:
    f = instancer.instantiateVariableFont(TTFont(SRC), {'wght': weight})
    g = f['GSUB'].table
    for tag in ['lnum', 'tnum'] if even else ['lnum']:   # these digits stand in the place of the plain ones
        for i in sorted({i for r in g.FeatureList.FeatureRecord if r.FeatureTag == tag for i in r.Feature.LookupListIndex}):
            for st in g.LookupList.Lookup[i].SubTable:
                m = getattr(getattr(st, 'ExtSubTable', st), 'mapping', {})
                for t in f['cmap'].tables:
                    for c in range(0x30, 0x3A):
                        if isinstance(m.get(t.cmap.get(c)), str): t.cmap[c] = m[t.cmap[c]]
    em = round(f['head'].unitsPerEm / size); f['head'].unitsPerEm = em   # the same outlines in a smaller em: larger letters
    a, d = round(up * em), round(down * em)
    h, o = f['hhea'], f['OS/2']
    h.ascent, h.descent, h.lineGap = a, -d, 0
    o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap, o.usWinAscent, o.usWinDescent = a, -d, 0, a, d
    f.save(os.path.join(OUT, name)); print(name, os.path.getsize(os.path.join(OUT, name)), 'bytes, em', em)
