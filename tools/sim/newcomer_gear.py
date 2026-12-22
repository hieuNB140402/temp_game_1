"""usage: python3 tools/sim/newcomer_gear.py [--runs 200] [--gates 0,0.7,1]
What a player really has when he first enters each campaign stage, on the economy model of economy_sim.py (its shop, chests, upgrades): the runs played so far, the set
of R level that gives his power, the hero's ATK / HP / DEF, and which tree skills he has bought. gate 0 = always goes forward, 1 = grinds until the reference gear."""
import argparse, json, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import economy_sim as E
ap = argparse.ArgumentParser(); ap.add_argument('--runs', type=int, default=200); ap.add_argument('--gates', default='0,0.7,1'); a = ap.parse_args()
R = [next(t['id'] for t in E.EQ.values() if t['slot'] == s and t['rank'] == 'R') for s in E.SLOTS]
def level_of(power):
    return next((L for L in range(0, 31) if E.Player.power_of([(r, L) for r in R] if L else []) >= power - 0.5), 30)
class P(E.Player):
    def run_stage(self, si, double=False):
        if si >= self.stage and si not in self.seen: self.seen[si] = (self.log['runs'], self.power(), self.stats([tuple(i) for i in self.worn.values() if i]), [n for h, n in self.nodes_bought if h == 'hero_aldric_veyr'], self.day)
        super().run_stage(si, double)
for gate in a.gates.split(','):
    S = dict(E.DEFAULT_S); S.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'economy_final.json')))); S.update(minutes=60, ads=0, gate=float(gate))
    for k, m in (('mode_mult', 'goldMult'), ('mode_stone_mult', 'stonesMult'), ('mode_gems_mult', 'gemsMult')): S[k] = E.ECON['modeRewards'][m]
    ps = []
    for i in range(a.runs):
        p = P(S, random.Random(1000 + i)); p.seen = {}
        while p.stage < 20 and p.day < 40: p.play_day()
        ps.append(p.seen)
    print('gate', gate, ' stage  runs day | power ~R level (reference) | HP ATK DEF | tree skills (share of players that have them)')
    for si in range(20):
        v = [s[si] for s in ps if si in s]
        if not v: continue
        own = {}
        for x in v:
            for n in x[3]: own[n] = own.get(n, 0) + 1
        m = lambda f: st.median(f(x) for x in v)
        print('  %-5s %4d %3d | %5d  L%-2d (L%-2d) | %4d %3d %3d | %s' % ('%d-%d' % (E.STAGES[si]['chapter'], E.STAGES[si]['stage']), m(lambda x: x[0]), m(lambda x: x[4]), m(lambda x: x[1]), level_of(m(lambda x: x[1])), E.BAL['gearLevels'][si], m(lambda x: x[2][0]), m(lambda x: x[2][1]), m(lambda x: x[2][2]),
              ' '.join('%s %d%%' % (n[2:], 100 * c / len(v)) for n, c in sorted(own.items(), key=lambda t: -t[1]) if n not in ('n_rend', 'n_ram', 'n_bulwark'))))
