"""usage: python3 tools/sim/stage_foes.py [--check]   writes who stands at every battle of the campaign into data/stages.json (fixed, nothing is drawn) and checks the owner's rules.
The rules (2026-12-26): no enemy twice in a stage; two stages in a row share no enemy at all; Malvok and Vaelor (rank A) take turns, one a stage.
An ordinary stage's elite is a rank B enemy made stronger: as much HP and as hard a blow as the rank A elite who stood there, times HP_X and ATK_X (by chapter, from stage_run_sim).
The rank A numbers stay in the node as `guard`: the modes read them (ModeScale), so nothing changes there. The five boss stages keep a rank A elite (EASE: one of them with less HP).
hpScale and shieldLayers of a normal node belong to the place; atkScale too, but the Black Tide Caller keeps his own in chapter 4 (TIDE_ATK, approved).
It can be run again: it starts from `guard` and from the numbers in the file."""
import json, os, re, sys
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')) + '/'
ID = {'V': 'gravelayer', 'G': 'gargoyle', 'S': 'spearman', 'K': 'kobold_mage', 'Q': 'skullbeak', 'W': 'lantern_warlock', 'T': 'eclipse_cantor', 'P': 'pyre_eater', 'U': 'welltaster',
      'N': 'eclipsed_knight', 'R': 'sunpiercer', 'B': 'bloodmail', 'H': 'half_given', 'm': 'malvok', 'v': 'vaelor', 'Y': 'veyrath', 'A': 'azkarn', 'X': 'syzareth'}
# normal enemies + elite, finale (the order of the normal ones is the order they are met; the third normal of a stage comes after the elite)
TABLE = {'1:1': 'V+Kv', '1:2': 'G+Sm', '1:3': 'VQ+Wv', '1:4': 'SB+Gm', '1:5': 'QKV+Tv', '1:6': 'GW+Sm', '1:7': 'VB+Kv', '1:8': 'TS+Wm', '1:9': 'GQ+Bv', '1:10': 'VWK+mY',
         '2:1': 'UB+Tv', '2:2': 'GS+Vm', '2:3': 'QP+Wv', '2:4': 'UB+Sm', '2:5': 'VPT+vY',
         '3:1': 'KS+Qm', '3:2': 'GW+Uv', '3:3': 'VQ+Bm', '3:4': 'SP+Gv', '3:5': 'VUK+mY',
         '4:1': 'TW+Sv', '4:2': 'KB+Pm', '4:3': 'TQ+Uv', '4:4': 'VP+Wm', '4:5': 'TBG+vA',
         '5:1': 'RH+Km', '5:2': 'NQ+Sv', '5:3': 'KW+Bm', '5:4': 'HV+Gv', '5:5': 'NRB+mX'}
TIDE_ATK = {'4:1': 7.25, '4:2': 7.95, '4:3': 8.65, '4:4': 9.3, '4:5': 9.9}
REST_ATK = {'4:1': 6.15, '4:2': 6.91, '4:3': 7.31, '4:4': 7.86, '4:5': 8.41}   # what the others hit with in chapter 4
HP_X = {1: 1.6, 2: 1.4, 3: 1.6, 4: 1.7, 5: 1.6}
ATK_X = {1: 1.05, 2: 1.25, 3: 1.2, 4: 1.25, 5: 1.22}
SOFT = 0.72   # the first five stages hit softer (Task 20.189): their normals and finales hold it in the file, `guard` does not, so the modes keep their elites
if os.environ.get('HPX'): HP_X = {c: float(os.environ['HPX']) for c in HP_X}
if os.environ.get('ATKX'): ATK_X = {c: float(os.environ['ATKX']) for c in ATK_X}
EASE = {'2:5': (0.6, 0.85), '4:5': (0.6, 0.85)}   # Vaelor before the boss cost more than the drawn elite did: his HP and his blows there
RANK_A = {'hp': 340, 'atk': 44}


def cast(key):
    """(normal enemies, elite, finale) as letters"""
    normal, rest = TABLE[key].split('+')
    return normal, rest[0], rest[1]


def check():
    before = ''
    for i, key in enumerate(TABLE):
        now = TABLE[key].replace('+', '')
        assert len(set(now)) == len(now), (key, 'twice in a stage')
        assert not set(now) & set(before), (key, 'met in the stage before', set(now) & set(before))
        assert ('v' if i % 2 == 0 else 'm') in now, (key, 'Malvok and Vaelor take turns')
        before = now


def main():
    check()
    if '--check' in sys.argv: return
    base = {e['id']: e['baseStats'] if 'baseStats' in e else e['stats'] for e in json.load(open(W + 'data/enemies.json'))['enemies']}
    s = open(W + 'data/stages.json').read()
    s = re.sub(r'\n\s*"enemyPool": \[[^\]]*\],?', '', s)
    stages = json.loads(s)['stages']
    out = []
    parts = re.split(r'(?=\n        \{\n          "type": "BATTLE")', s)
    out.append(parts[0]); i = 1
    for st in stages:
        key = '%d:%d' % (st['chapter'], st['stage'])
        normal, elite, last = cast(key)
        left = list(normal)
        fights = [n for n in st['nodes'] if n['type'] == 'BATTLE']
        for k, n in enumerate(fights):
            c = last if k == len(fights) - 1 else elite if n['role'] == 'ELITE' else left.pop(0)
            p = parts[i]; i += 1
            p = re.sub(r'"enemyId": "[a-z_]+"', '"enemyId": "enemy_%s"' % ID[c], p, count=1)
            hp, atk = n['hpScale'], n['atkScale']
            if n['role'] == 'NORMAL' and key in TIDE_ATK: atk = TIDE_ATK[key] if c == 'T' else REST_ATK[key]
            if n['role'] == 'ELITE' and c.isupper():
                g = n.get('guard') or {'statScale': n['statScale'], 'hpScale': hp, 'atkScale': atk}
                b = base['enemy_' + ID[c]]
                hp = round(g['hpScale'] * RANK_A['hp'] / b['maxHp'] * HP_X[st['chapter']], 2)
                atk = round(g['atkScale'] * RANK_A['atk'] / b['attack'] * ATK_X[st['chapter']] * (SOFT if st['chapter'] == 1 and st['stage'] <= 5 else 1.0), 2)
                p = re.sub(r'\n\s*"guard": \{[^}]*\},', '', p, count=1)
                p = p.replace('"role": "ELITE",', '"role": "ELITE",\n          "guard": %s,' % json.dumps(g), 1)
            if key in EASE and n['role'] == 'ELITE':
                g = n.get('guard') or {'statScale': n['statScale'], 'hpScale': hp, 'atkScale': atk}
                hp, atk = round(g['hpScale'] * EASE[key][0], 2), round(g['atkScale'] * EASE[key][1], 2)
                p = re.sub(r'\n\s*"guard": \{[^}]*\},', '', p, count=1)
                p = p.replace('"role": "ELITE",', '"role": "ELITE",\n          "guard": %s,' % json.dumps(g), 1)
            if (hp, atk) != (n['hpScale'], n['atkScale']):
                at = p.index('"enemyId"'); h, q = p[:at], p[at:]
                for name, v in (('statScale', round((hp * atk) ** 0.5, 2)), ('hpScale', hp), ('atkScale', atk)): q = re.sub(r'"%s": [\d.]+' % name, '"%s": %s' % (name, v), q, count=1)
                p = h + q
            out.append(p)
        assert not left, key
    assert i == len(parts), (i, len(parts))
    s = ''.join(out)
    for key in TABLE:   # waves: the normal enemies
        c, n = key.split(':')
        at = s.index('"waves"', re.search(r'"chapter": %s,\s*"stage": %s,' % (c, n), s).start())
        s = s[:at] + '"waves": [\n' + ',\n'.join('        "enemy_%s"' % ID[x] for x in cast(key)[0]) + '\n      ' + s[s.index(']', at):]
    json.loads(s)
    open(W + 'data/stages.json', 'w').write(s)


if __name__ == '__main__': main()
