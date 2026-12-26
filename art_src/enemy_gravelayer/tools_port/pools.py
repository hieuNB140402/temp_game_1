"""The Gravelayer's places: always the first fight of 1-1, then one of the normal enemies of chapters 1 to 3 and of the modes. The files keep their own layout: only his name goes in.
Usage: python3 pools.py <project> (run twice, it changes nothing more)"""
import json
import re
import sys
from pathlib import Path

ME = '"enemy_gravelayer"'
D = Path(sys.argv[1]) / "data"
for name in ("stages", "modes"):
    p = D / f"{name}.json"; s = p.read_text()
    if ME in s: print(name, "has him already"); continue
    s, n = re.subn(r'("enemy_lantern_warlock"(,\s*)"enemy_eclipse_cantor")', r"\1\2" + ME, s)
    if name == "stages":
        a = s.index('"nodes"'); m = re.compile(r'"enemyId":\s*"enemy_gargoyle",\s*"enemyPool":\s*\[[^\]]*\]').search(s, a); s = s[:m.start()] + f'"enemyId": {ME}' + s[m.end():]
        w = re.compile(r'("waves":\s*\[\s*)"enemy_gargoyle"').search(s); s = s[:w.start()] + w.group(1) + ME + s[w.end():]
    json.loads(s); p.write_text(s); print(name, "pools", n)
