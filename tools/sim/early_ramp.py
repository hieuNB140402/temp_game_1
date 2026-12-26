"""usage: python3 tools/sim/early_ramp.py [atk json ...]   writes the newcomer's ramp (stages 1-1 .. 2-5) into data/stages.json and data/balance.json.
Chapter 1 is fitted for a player with only the three free skills and the gear he really has there (newcomer_gear.py); chapter 2 bridges to chapter 3, which stays.
hpScale is the smoothed result of `combat_sim.gd -- refine` with BUILD=starter; atkScale is solved for GEAR (SOLVEATK=1) and read from the json files it wrote."""
import json, math, os, sys
if '--old' not in sys.argv:
    sys.exit('The numbers of 1-1 to 2-5 were fitted again on 2026-12-26 over whole stages (stage_run_sim.gd, spec 11 section 0). --old writes those of 2026-12-23 back.')
sys.argv.remove('--old')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stages_emit import emit
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')) + '/'
GEAR = [0, 1, 1, 1, 2, 4, 5, 6, 7, 8, 10, 12, 15, 18, 20]
NORMAL = [1.9, 2.8, 3.4, 3.8, 4.3, 5.0, 5.6, 6.3, 7.0, 7.6, 9.1, 10.9, 13.1, 15.7, 18.9]
ELITE = [(.75, 1), (1.4, 1), (1.7, 1), (1.8, 1), (2.0, 1), (2.6, 1), (2.7, 1), (2.9, 1), (3.1, 1), (3.3, 1), (4.5, 2), (5.6, 2), (7.2, 2), (9.0, 3), (11.5, 3)]
FINAL = [(1.1, 1), (2.0, 1), (2.2, 1), (2.4, 1), (2.7, 1), (2.8, 2), (2.95, 2), (3.15, 2), (3.5, 2), (7.6, 3), (5.4, 2), (6.8, 2), (8.8, 2), (11.4, 3), (17.0, 3)]
EASE = [.75, .75, .75, .75, .75, .85, .93]   # the owner asked for the first stages easier still (2026-12-23): HP x this, 1-6 and 1-7 taper back
for t in (NORMAL, ELITE, FINAL):
    for i, e in enumerate(EASE): t[i] = round(t[i] * e, 2) if t is NORMAL else (round(t[i][0] * e, 2), t[i][1])
atk = {}
for f in sys.argv[1:]:
    for k, v in json.load(open(f)).items():
        if ':' in k: atk[k] = {int(i): n['atkScale'] for i, n in v.items()}
d = json.load(open(W + 'data/stages.json'))
for i, st in enumerate(d['stages'][:len(GEAR)]):
    b = [n for n in st['nodes'] if n['type'] == 'BATTLE']
    for j, n in enumerate(b):
        if j == len(b) - 1: n['hpScale'], n['shieldLayers'] = FINAL[i]
        elif n['role'] != 'NORMAL': n['hpScale'], n['shieldLayers'] = ELITE[i]
        else: n['hpScale'] = NORMAL[i]
        k = '%d:%d' % (st['chapter'], st['stage'])
        if k in atk: n['atkScale'] = atk[k][j]
        n['statScale'] = round(math.sqrt(n['hpScale'] * n['atkScale']), 2)
open(W + 'data/stages.json', 'w').write(emit(d))
p = W + 'data/balance.json'; s = open(p).read(); old = json.dumps(json.loads(s)['gearLevels'])
assert old in s
open(p, 'w').write(s.replace(old, json.dumps(GEAR + json.loads(s)['gearLevels'][len(GEAR):])))
