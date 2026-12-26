"""usage: python3 -I contact_table.py <enemies.json> <dir with the .bin of contact_probe.gd> [out.json]
For each hit: when the enemy's body / weapon or an effect first covers the hero's outline, and how deep it stands in him (share of his width, from the side it came) when his HP goes."""
import json, struct, sys, zlib, os
import numpy as np
N = 300 * 330; CELL = 6          # an art pixel is about 2.5 x 2.5 of the half size picture
FIRST = 5 * CELL                 # this many covered = it touches him
def frames(p):
    b = open(p, 'rb').read(); i = 0; out = []
    while i < len(b):
        t, lost, ex, hx = struct.unpack_from('<fiff', b, i); i += 16; m = []
        for _ in range(3):
            n, = struct.unpack_from('<I', b, i); i += 4
            if i + n > len(b): return out   # still being filmed
            m.append(np.frombuffer(zlib.decompress(b[i:i + n]), np.uint8).reshape(330, 300, 2)[:, :, 1] > 110); i += n
        out.append((t, lost, ex, hx, m))
    return out
def main():
    E = json.load(open(sys.argv[1]))['enemies']; res = []
    for e in E:
        for a in e['attacks']:
            p = os.path.join(sys.argv[2], a['id'] + '.bin')
            if not os.path.exists(p) or os.path.getsize(p) == 0: continue
            F = frames(p); prev = -9999
            for k, h in enumerate(a['hits']):
                imp = h['impactTimeMs']; nx = a['hits'][k + 1]['impactTimeMs'] if k + 1 < len(a['hits']) else 10 ** 9
                w = [f for f in F if max(imp - 450, prev + 230) <= f[0] < min(imp + 350, nx - 60)]
                prev = imp
                if len(w) < 5: continue
                paid = next((f[0] for f in w if f[1] > 0 and f[0] >= imp - 20), None)
                r = {'atk': a['id'], 'i': k, 'n': len(a['hits']), 'paid': None if paid is None else round(paid - imp)}
                for name, j in (('body', 1), ('fx', 2)):
                    c = [int((f[4][0] & f[4][j]).sum()) for f in w]
                    area = [int(f[4][0].sum()) or 1 for f in w]
                    base = min(c[:4])            # what already lies over him (a seal on the floor)
                    on = next((q for q in range(len(w)) if c[q] - base >= FIRST and c[min(q + 1, len(w) - 1)] - base >= FIRST), None)
                    r[name] = None if on is None else round(w[on][0] - imp)
                    r[name + '_pre'] = round(base / area[0], 2)
                    def at(tm):
                        q = min(range(len(w)), key=lambda z: abs(w[z][0] - tm)); H = w[q][4][0]; X = H & w[q][4][j]
                        if X.sum() < FIRST: return 0.0
                        xs = np.where(H.any(0))[0]; x0, x1 = xs[0], xs[-1]; cx = np.percentile(np.where(X)[1], 5)
                        return round(float((x1 - cx) / (x1 - x0 + 1)), 2)
                    r[name + '_deep0'] = at(imp); r[name + '_deep'] = at((paid or imp + 180) - 17)
                res.append(r)
    if len(sys.argv) > 3: json.dump(res, open(sys.argv[3], 'w'), indent=0)
    for r in res: print(f"{r['atk']:28s}{r['i']+1}/{r['n']} paid {r['paid']} | body {r['body']} deep {r['body_deep0']}>{r['body_deep']} | fx {r['fx']} pre {r['fx_pre']} deep {r['fx_deep0']}>{r['fx_deep']}")
main()
