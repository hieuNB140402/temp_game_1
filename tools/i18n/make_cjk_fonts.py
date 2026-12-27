#!/usr/bin/env python3
"""Cuts the two Japanese / Korean fonts of the game out of Noto CJK (OFL; on Debian and Ubuntu the package fonts-noto-cjk), holding only the letters the texts use:
  <venv python with fontTools> tools/i18n/make_cjk_fonts.py [project dir]
Run it after changing data/i18n/ja_*.json or ko_*.json (tests/test_loc.gd says when a letter is missing). One pan-CJK face serves both: its Japanese form has the hangul too.
Its line is brought to the height of the font it stands behind, so that a line does not grow, and its letters a little down in size beside the Latin."""
import glob, json, os, sys
from fontTools import subset
from fontTools.ttLib import TTCollection
from fontTools.ttLib.scaleUpem import scale_upem

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
SRC = '/usr/share/fonts/opentype/noto/'
JOBS = [('NotoSansCJK-Bold.ttc', 'CjkSans-Bold.otf', 'BeVietnamPro-Bold.ttf', 0.96), ('NotoSerifCJK-Bold.ttc', 'CjkSerif-Bold.otf', 'GrenzeGotisch[wght].ttf', 0.9)]

chars = set('日本語한국어')
for f in glob.glob(os.path.join(ROOT, 'data', 'i18n', 'ja_*.json')) + glob.glob(os.path.join(ROOT, 'data', 'i18n', 'ko_*.json')):
    for k, v in json.load(open(f, encoding='utf-8')).items():
        if not k.startswith('_'): chars |= set(k) | set(v)   # the arrows and marks of the English too
chars |= {chr(c) for c in range(0x3041, 0x30FF)} | set('、。，．・：；！？「」『』（）［］【】〜ー―…‥々〇％＋－／×')
chars = {c for c in chars if ord(c) > 0x2000} - set('゘゗')
from fontTools.ttLib import TTFont
for ttc, out, beside, size in JOBS:
    faces = TTCollection(SRC + ttc).fonts
    face = next(f for f in faces if f['name'].getDebugName(1).endswith('CJK JP'))
    o = subset.Options(); o.layout_features = ['kern', 'palt', 'liga', 'ccmp', 'locl']; o.name_IDs = ['*']; o.notdef_outline = True; o.hinting = False; o.desubroutinize = True
    s = subset.Subsetter(o); s.populate(unicodes=[ord(c) for c in chars]); s.subset(face)
    scale_upem(face, 1000)
    lat = TTFont(os.path.join(ROOT, 'assets', 'fonts', beside)); k = 1000.0 / size / lat['head'].unitsPerEm
    up, down = round(lat['hhea'].ascent * k), round(lat['hhea'].descent * k)
    face['head'].unitsPerEm = round(1000 / size)          # the same outlines in a larger em: smaller letters
    if 'CFF ' in face:
        top = face['CFF '].cff.topDictIndex[0]; m = 1.0 / face['head'].unitsPerEm; top.FontMatrix = [m, 0, 0, m, 0, 0]
        for fd in getattr(top, 'FDArray', []): 
            if hasattr(fd, 'FontMatrix'): del fd.FontMatrix
    face['hhea'].ascent = face['OS/2'].sTypoAscender = up; face['hhea'].descent = face['OS/2'].sTypoDescender = down
    face['hhea'].lineGap = face['OS/2'].sTypoLineGap = 0; face['OS/2'].usWinAscent = up; face['OS/2'].usWinDescent = -down
    p = os.path.join(ROOT, 'assets', 'fonts', out); face.save(p)
    miss = [c for c in chars if ord(c) not in face.getBestCmap()]
    print('%s: %d letters, %d KB, not in the font: %s' % (out, len(chars), os.path.getsize(p) // 1024, ''.join(miss)))
