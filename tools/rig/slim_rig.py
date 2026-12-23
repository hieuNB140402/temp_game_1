#!/usr/bin/env python3
"""Drops the keys of a rig.json that a straight line between their neighbours already gives, and writes the file compactly (a big rig.json
is a hitch when a fight loads). Only linear keys ("l") go; a pose moves by at most TOL (rig px or degrees; TOL_S for the scales).
  python -I slim_rig.py <rig.json>          in place; the builders of the reworked enemies call slim_file() themselves"""
import json
import sys
from pathlib import Path

TOL, TOL_S = 0.1, 0.002


def slim_keys(ks: list) -> list:
    """ks: [[t, dx, dy, rot, sx, sy, ease], ...]; the ease of a key is the way into it."""
    out, i = [ks[0]], 0
    while i < len(ks) - 1:
        best = i + 1
        for j in range(i + 2, len(ks)):
            if any(k[-1] != "l" for k in ks[i + 1:j + 1]): break
            a, b = ks[i], ks[j]
            ok = True
            for k in ks[i + 1:j]:
                u = (k[0] - a[0]) / max(1e-6, b[0] - a[0])
                if any(abs(a[c] + (b[c] - a[c]) * u - k[c]) > (TOL if c < 4 else TOL_S) for c in range(1, len(k) - 1)):
                    ok = False
                    break
            if not ok: break
            best = j
        out.append(ks[best])
        i = best
    return out


def slim_file(path: Path) -> None:
    rig = json.loads(path.read_text(encoding="utf-8"))
    before = after = 0
    for a in rig["anims"].values():
        for tr in a["tracks"]:
            if "keys" in tr:
                before += len(tr["keys"])
                tr["keys"] = slim_keys(tr["keys"])
                after += len(tr["keys"])
    d = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    head = ",\n".join('"%s":%s' % (k, d(v)) for k, v in rig.items() if k != "anims")
    clips = ",\n".join('"%s":{%s,\n"tracks":[\n%s]}' % (n, ",".join('"%s":%s' % (k, d(v)) for k, v in a.items() if k != "tracks"), ",\n".join(d(t) for t in a["tracks"]))
                       for n, a in rig["anims"].items())
    path.write_text('{%s,\n"anims":{\n%s}}\n' % (head, clips), encoding="utf-8")
    assert json.loads(path.read_text(encoding="utf-8")) == rig
    print("keys %d -> %d, %d kB" % (before, after, path.stat().st_size // 1024))


if __name__ == "__main__":
    slim_file(Path(sys.argv[1]))
