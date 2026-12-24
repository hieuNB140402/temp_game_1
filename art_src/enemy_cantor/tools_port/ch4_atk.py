"""python ch4_atk.py <project>: the atkScale of the Cantor's own fights in chapter 4, solved so that an undefended hero falls to 8 of his attacks like to any normal enemy."""
import json, math, re, sys
from pathlib import Path
ATK = {1: 7.25, 2: 7.95, 3: 8.65, 4: 9.30, 5: 9.90}
p = Path(sys.argv[1]) / "data/stages.json"; s = p.read_text(); i = s.index('"chapter": 4,'); j = s.index('"chapter": 5,'); c = s[i:j]
for st, a in ATK.items():
    k = c.index('"stage": %d,' % st); e = c.find('"stage": %d,' % (st + 1)); e = len(c) if e < 0 else e
    def node(m):
        hp = float(re.search(r'"hpScale": ([\d.]+)', m.group(0))[1]); t = re.sub(r'"atkScale": [\d.]+', '"atkScale": %s' % a, m.group(0)); return re.sub(r'"statScale": [\d.]+', '"statScale": %s' % round(math.sqrt(hp * a), 2), t)
    c = c[:k] + re.sub(r'\{[^{}]*"enemyId": "enemy_eclipse_cantor"[^{}]*\}', node, c[k:e]) + c[e:]
s = s[:i] + c + s[j:]; json.loads(s); p.write_text(s)
