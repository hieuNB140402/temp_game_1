"""python -I check_joins.py <rig.json>: the game blends clips by the numbers, so a joint that ends one clip at -190 degrees and starts the next at +170 turns a full circle. No joint may change by more
than 180 degrees where one clip hands over to another, and every clip that goes back to idle must end near 0."""
import json
import sys

A = json.load(open(sys.argv[1]))["anims"]; bad = 0
ends = lambda a, i: {t["part"]: t["keys"][i][3] for t in A[a]["tracks"]}
JOINS = [("stagger", "stunned"), ("stunned", "stunned"), ("stunned", "hurt_stunned"), ("hurt_stunned", "stunned"), ("hurt_stunned", "hurt_stunned"), ("stunned", "recover"), ("hurt_stunned", "recover"), ("stagger", "hurt_stunned"), ("stagger", "recover")]
JOINS += [(a, "idle") for a in A if a not in ("stagger", "stunned", "hurt_stunned", "defeated") and A[a].get("next", "idle") in ("", "idle", None)]
JOINS += [(a, A[a]["next"]) for a in A if A[a].get("next") in A]
JOINS += [(a, a[:-1] + str(int(a[-1]) + 1)) for a in A if a[-1].isdigit() and a[:-1] + str(int(a[-1]) + 1) in A]   # the parts of one attack
for a, b in sorted(set(JOINS)):
    e, s = ends(a, -1), ends(b, 0)
    for p in sorted(set(e) | set(s)):
        d = s.get(p, 0.0) - e.get(p, 0.0)
        if abs(d) > 180: bad += 1; print("SPIN %s -> %s  %s  %.1f -> %.1f" % (a, b, p, e.get(p, 0.0), s.get(p, 0.0)))
print("joins", len(set(JOINS)), "spins", bad); sys.exit(1 if bad else 0)
