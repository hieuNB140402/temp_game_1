"""Writes Bloodmail's block into <project>/data/enemies.json (added at the end, or put in place of the old one) without touching any other enemy.
Usage: python -I wire.py <project>"""
import json
import sys
from pathlib import Path

ID, V = "enemy_bloodmail", "res://assets/sprites/vfx/enemy_bloodmail/"
sys.path.insert(0, str(Path(__file__).parent)); from attacks import A as ATTACKS  # noqa: E402
E = {"id": ID, "name": "Bloodmail", "tier": "NORMAL", "rank": "B", "baseStats": {"maxHp": 230, "attack": 38, "defense": 12, "maxBreakGauge": 90}, "phase2ThresholdHpRatio": 0.0, "attacks": ATTACKS}


def main() -> None:
    p = Path(sys.argv[1]) / "data/enemies.json"; s = p.read_text(); mark = '{\n      "id": "%s"' % ID
    if mark in s:
        a = s.index(mark); depth, i, text = 0, a, False
        while True:
            c = s[i]
            if c == '"' and s[i - 1] != "\\": text = not text
            elif not text: depth += (c == "{") - (c == "}")
            i += 1
            if depth == 0: break
        s = s[:a].rstrip()[:-1] + s[i:]   # with the comma before it
    end = s.rstrip().rindex("]"); body = json.dumps(E, ensure_ascii=False, indent=2).split("\n")
    hits = "\n".join(["    " + body[0]] + ["    " + b for b in body[1:]]); s = s[:end].rstrip() + ",\n" + hits + "\n  " + s[end:]; json.loads(s); p.write_text(s); print("wired", ID, "attacks", len(ATTACKS))


if __name__ == "__main__": main()
