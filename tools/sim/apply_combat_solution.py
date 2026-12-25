"""usage: python3 tools/sim/apply_combat_solution.py <solve json> [--blend=0..1 (1: the smooth fit only, 0: the raw solve)] [--corr=ELITE:1.1]
The solve json is the output of `tools/sim/combat_sim.gd -- solve ...` (docs/ai_specs/11_combat_balance.md).
Writes hpScale / atkScale / statScale (their geometric mean) on every campaign battle node of work/data/stages.json from a combat_sim solve, and the Break gauge
multipliers per rank into work/data/mechanics.json. Normal, elite and final scales are smoothed over the stages (ln hp as a quadratic of the gear level, plus the
node's shield layers for elites and finals); the Veyrath nodes (three points) and the analytic atkScale stay as solved."""
import json, math, sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stages_emit import emit
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')) + '/'   # the project root
sol = json.load(open(sys.argv[1]))
blend = 1.0
corr = {}
for a in sys.argv:
    if a.startswith('--blend='): blend = float(a[8:])
    if a.startswith('--corr='):
        for part in a[7:].split(','): corr[part.split(':')[0]] = float(part.split(':')[1])   # e.g. --corr=ELITE:1.14,FINAL:1.05 (a measured miss of the smoothed fit)
stages = json.load(open(W + 'data/stages.json'))
bal = json.load(open(W + 'data/balance.json'))
levels = bal['gearLevels']

def lstsq(rows, ys):
    n = len(rows[0]); A = [[sum(r[i] * r[j] for r in rows) for j in range(n)] for i in range(n)]; b = [sum(r[i] * y for r, y in zip(rows, ys)) for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(A[k][i])); A[i], A[p] = A[p], A[i]; b[i], b[p] = b[p], b[i]
        for k in range(i + 1, n):
            f = A[k][i] / A[i][i]
            for j in range(i, n): A[k][j] -= f * A[i][j]
            b[k] -= f * b[i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1): x[i] = (b[i] - sum(A[i][j] * x[j] for j in range(i + 1, n))) / A[i][i]
    return x

# collect (stage index, role) -> solved hp, shields
pts = {}
for si, st in enumerate(stages['stages']):
    key = '%d:%d' % (st['chapter'], st['stage'])
    bat = [n for n in st['nodes'] if n['type'] == 'BATTLE']
    for bi, n in enumerate(bat):
        s = sol[key][str(bi)]
        pts.setdefault(s['role'], []).append((si, levels[si], n['shieldLayers'], s['hpScale'], s['atkScale']))
fit = {}
for role, rows in pts.items():
    if role == 'BOSS' or len(rows) < 8: continue
    seen = {}
    for r in rows: seen[(r[0])] = r   # one row per stage
    rows = list(seen.values())
    X = [[1, r[1] / 30.0, (r[1] / 30.0) ** 2] + ([r[2]] if role in ('ELITE', 'FINAL') else []) for r in rows]
    coef = lstsq(X, [math.log(r[3]) for r in rows])
    fit[role] = coef
def hp_for(role, level, shields, solved):
    if role not in fit: return solved
    c = fit[role]; x = [1, level / 30.0, (level / 30.0) ** 2] + ([shields] if role in ('ELITE', 'FINAL') else [])
    return math.exp(blend * sum(a * b for a, b in zip(c, x)) + (1.0 - blend) * math.log(solved))
def fmt(v): return round(v, 2) if v < 10 else round(v, 1)
for si, st in enumerate(stages['stages']):
    key = '%d:%d' % (st['chapter'], st['stage'])
    bi = -1
    for n in st['nodes']:
        if n['type'] != 'BATTLE': continue
        bi += 1
        s = sol[key][str(bi)]
        hp = fmt(hp_for(s['role'], levels[si], n['shieldLayers'], s['hpScale']) * corr.get(s['role'], 1.0)); atk = round(s['atkScale'], 2)
        n['hpScale'] = hp; n['atkScale'] = atk; n['statScale'] = round(math.sqrt(hp * atk), 2)
    elite = [n for n in st['nodes'] if n['type'] == 'BATTLE' and n['role'] == 'ELITE']
    last = [n for n in st['nodes'] if n['type'] == 'BATTLE'][-1]
    if elite and last['role'] == 'BOSS' and last['enemyId'] != 'enemy_veyrath' and last['hpScale'] < elite[0]['hpScale'] * 1.08:
        last['hpScale'] = fmt(elite[0]['hpScale'] * 1.08); last['statScale'] = round(math.sqrt(last['hpScale'] * last['atkScale']), 2)
open(W + 'data/stages.json', 'w').write(emit(stages) + '\n')
import re
mt = open(W + 'data/mechanics.json').read()
if '_gauge' not in sol:   # a refine run keeps the gauge
    print('applied', len(stages['stages']), 'stages (gauge untouched)'); sys.exit(0)
g = sol['_gauge']
line = '    "gaugeMultByRank": {"A": %s, "B": %s, "S": %s, "SS": %s},' % (g['A'], g['B'], g['S'], g.get('SS', g['S']))
if '"gaugeMultByRank"' in mt: mt = re.sub(r'    "gaugeMultByRank":[^\n]*', line, mt)
else: mt = mt.replace('    "gaugeMult": 2.3,', '    "gaugeMult": 2.3,\n' + line)
open(W + 'data/mechanics.json', 'w').write(mt)
print('applied', len(stages['stages']), 'stages; gauge', g)
