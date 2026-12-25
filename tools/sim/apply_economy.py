#!/usr/bin/env python3
"""Applies the economy numbers of redesign phase 3 (docs/ai_specs/12_economy.md) to the data files. Idempotent: every scaled value is computed from the
pristine copy BASE (a project snapshot taken before this phase), never from the file being edited; the explicit numbers are plain assignments.

  python3 tools/sim/apply_economy.py <project dir> <base project dir>

The numbers come from tools/sim/economy_sim.py (scenario tools/sim/economy_final.json); the sheet that goes to the owner lists each before -> after.
"""
import json, os, re, sys

PROJ = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
BASE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else PROJ
sys.path.insert(0, os.path.join(PROJ, 'tools', 'sim'))
from stages_emit import emit

# ---------------------------------------------------------------- the numbers
STAGE_GOLD_MULT = 0.75          # x of the old gold of each stage, rounded to 10
STAGE_STONE_MULT = 0.12         # x of the old stones, at least 1
DROP_CHANCE_MULT = 0.5          # x of a stage's equipmentDropChance below 1.0 (a sure drop stays sure)
REPEAT_GEMS = 0                 # the repeating `gems` of the four isBoss stages (the first-clear gems stay)
EMBER_DROPS = {"stageClear": 1, "bossClear": 3, "eliteNode": 2}
TREE_EMBER_MULT = 5.5           # rounded to 5, a paid node at least 15
TREE_GOLD_MULT = 3
RELIC_DROP_MULT = 0.5
A_CHEST_GOLD, S_CHEST_GEMS = 1500, 200
SAMURAI_GEMS = 2400
QUEST_REWARDS = {"q_clear_1": 1500, "q_clear_3": 15, "q_clear_5": 100}
LOGIN = [("gold", 1500), ("upgradeStones", 20), ("gems", 60), ("standardKeys", 2), ("gold", 3000), ("gems", 100), ("goldenKeys", 1)]
AD_OFFERS = [("ad_daily_gold", "gold", 1000, 3), ("ad_daily_gems", "gems", 20, 3), ("ad_daily_key", "goldenKeys", 1, 1)]
AFK = {"goldPerMinBase": 0.3, "goldPerMinPerStage": 0.11, "stonesPerMinBase": 0.01, "stonesPerMinPerStage": 0.003}
UPGRADE_GOLD_PER_LEVEL = 110
RELIEF_MAX_GOLD = 500
ELITE_STONES = 1
MODE_REWARDS = {"goldMult": 0.5, "stonesMult": 0.1, "gemsMult": 0.4}
KEY_SHOP = {"normalKey": (A_CHEST_GOLD, [(5, 6750), (10, 12000)]), "specialKey": (S_CHEST_GEMS, [(5, 900), (10, 1600)])}


def rd(root, name): return json.load(open(os.path.join(root, 'data', name), encoding='utf-8'))
def wr(name, d, style='indent'):
    txt = (emit(d) if style == 'emit' else json.dumps(d, indent=2, ensure_ascii=False)) + '\n'
    open(os.path.join(PROJ, 'data', name), 'w', encoding='utf-8').write(txt)
def text(name): return open(os.path.join(PROJ, 'data', name), encoding='utf-8').read()
def put(name, t): open(os.path.join(PROJ, 'data', name), 'w', encoding='utf-8').write(t)
def r10(x): return int(round(x / 10.0)) * 10
def r5(x): return int(round(x / 5.0)) * 5


def stages():
    d = rd(BASE, 'stages.json')
    for st in d['stages']:
        r = st['rewards']
        r['gold'] = r10(r['gold'] * STAGE_GOLD_MULT)
        r['upgradeStones'] = max(1, round(r['upgradeStones'] * STAGE_STONE_MULT))
        if r.get('gems', 0) > 0: r['gems'] = REPEAT_GEMS
        ch = r.get('equipmentDropChance')
        if ch is not None and ch < 1.0: r['equipmentDropChance'] = round(ch * DROP_CHANCE_MULT, 2)
    wr('stages.json', d, 'emit')


STARTERS = {'n_chain', 'n_guard', 'n_mark', 'n_ram', 'n_combo', 'n_quake', 'n_ac_spark', 'n_ac_moonmark', 'n_ac_aegis'}   # the first skill of the first 3 branches is free (owner, 2026-12-22); Aldric: the whole branch of Tempo Ram (2026-12-25)


def tree():
    d = rd(BASE, 'skill_tree.json')
    for hid, tr in d['trees'].items():
        for n in tr['nodes']:
            c = n['cost']
            if c['hellEmber'] > 0: c['hellEmber'] = max(15, r5(c['hellEmber'] * TREE_EMBER_MULT))
            c['gold'] = r10(c['gold'] * TREE_GOLD_MULT)
            if n['id'] in STARTERS: c['hellEmber'] = 0; c['gold'] = 0
    d['emberDrops'].update(EMBER_DROPS)
    if 'levels' in rd(PROJ, 'skill_tree.json'): d['levels'] = rd(PROJ, 'skill_tree.json')['levels']   # skill levels came after BASE: kept as they are
    wr('skill_tree.json', d)


def relics():
    t = text('relics.json'); b = rd(BASE, 'relics.json')['drops']
    for k, v in b.items():
        new = round(v['chance'] * RELIC_DROP_MULT, 4)
        t, n = re.subn(r'("%s": \{"chance": )[0-9.]+' % k, r'\g<1>%s' % ('%g' % new), t)
        assert n == 1, k
    put('relics.json', t)


def boxes_heroes_quests():
    d = rd(PROJ, 'lootboxes.json')
    for b in d['lootboxes']:
        b['fallbackCost']['amount'] = A_CHEST_GOLD if b['id'] == 'box_standard' else S_CHEST_GEMS
    d['_doc'] = d['_doc'].replace(' Prices (cost, fallbackCost) and the daily ad limit are TEMPORARY: Phase 3 (economy) sets them from the sim.', ' Prices (fallbackCost) come from the economy sim (docs/ai_specs/12_economy.md); a key bought alone in the Shop costs the same (data/shop.json).')
    wr('lootboxes.json', d)
    h = rd(PROJ, 'heroes.json')
    for x in h['heroes']:
        if x['id'] == 'hero_hellfire_samurai':
            x['unlockCost'] = SAMURAI_GEMS; x.pop('unlockCostTemp', None)
    h['_doc'] = h['_doc'].replace(' (unlockCost Gems; TEMPORARY until Phase 3)', ' (unlockCost Gems, from the economy sim)')
    wr('heroes.json', h)
    q = rd(PROJ, 'quests.json')
    for x in q['quests']:
        if x['id'] in QUEST_REWARDS: x['amount'] = QUEST_REWARDS[x['id']]
    wr('quests.json', q)


def economy():
    t = text('economy.json')
    def sub(pat, repl, cnt=1, opt=False):
        nonlocal t
        t, n = re.subn(pat, repl, t, flags=re.S)
        assert n == cnt or (opt and n == 0), pat
    sub(r'    "fastForwardSeconds": 7200,\n    "fastForwardPerDay": 3,\n', '    "fastForwardOfferId": "ad_daily_gold",\n', opt=True)
    for k, v in AFK.items(): sub(r'("%s": )[0-9.]+' % k, r'\g<1>%s' % v)
    sub(r'(The ad Fast Forward pays )[^"]*?(\.)"', 'The AFK screen Fast Forward button is the ad offer fastForwardOfferId: the same amount and the same daily limit as the Home plus chip and the free rewards in the Shop."', opt=True)
    days = ',\n'.join('      {"day": %d, "currency": "%s", "amount": %d}' % (i + 1, c, a) for i, (c, a) in enumerate(LOGIN))
    sub(r'("days": \[\n).*?(\n    \])', r'\g<1>' + days.replace('\\', '\\\\') + r'\g<2>')
    offers = ',\n'.join('    {"id": "%s", "currency": "%s", "amount": %d, "limitPerDay": %d}' % o for o in AD_OFFERS)
    sub(r'("dailyAdOffers": \[\n).*?(\n  \],)', r'\g<1>' + offers + r'\g<2>')
    sub(r'("goldPerLevel": )\d+', r'\g<1>%d' % UPGRADE_GOLD_PER_LEVEL)
    sub(r'("maxMissingGold": )\d+', r'\g<1>%d' % RELIEF_MAX_GOLD)
    sub(r'("eliteStones": )\d+', r'\g<1>%d' % ELITE_STONES)
    if '"modeRewards"' not in t:
        mr = '  "modeRewards": {"_doc": "What the seven endgame modes pay in Gold, Upgrade Stones and Gems is the mode table times these (keys, Hell Ember, Relics and gear are untouched); scenes/modes/ModePay.gd applies it where a mode builds the amount it shows and pays.", "goldMult": %g, "stonesMult": %g, "gemsMult": %g},\n' % (MODE_REWARDS['goldMult'], MODE_REWARDS['stonesMult'], MODE_REWARDS['gemsMult'])
        sub(r'(  "heroTrialSeconds")', mr.replace('\\', '\\\\') + r'\g<1>')
    put('economy.json', t)
    json.loads(t)


def shop():
    if not os.path.exists(os.path.join(PROJ, 'data', 'shop.json')): return
    d = rd(PROJ, 'shop.json')
    for k, (single, bundles) in KEY_SHOP.items():
        d[k]['single'] = single
        d[k]['bundles'] = [{"count": c, "price": p} for c, p in bundles]
    d['_doc'] = d['_doc'].replace(' PLACEHOLDER numbers: the economy sim retunes them.', ' Prices from the economy sim: a bundle of 5 is 10% and a bundle of 10 is 20% cheaper per key.')
    t = json.dumps(d, indent=2, ensure_ascii=False)
    t = re.sub(r'\{\s*"count": (\d+),\s*"price": (\d+)\s*\}', r'{"count": \1, "price": \2}', t)
    put('shop.json', t + '\n')


if __name__ == '__main__':
    stages(); tree(); relics(); boxes_heroes_quests(); economy(); shop()
    print('economy numbers applied to', PROJ)
