#!/usr/bin/env python3
"""Economy sim (redesign phase 3, docs/ai_specs/12_economy.md): a player plays `minutes` a day for `days` days and the sim reports when "everything" is reached.
"Everything" (owner): both skill trees, every hero bought, ONE set of four SSS gear pieces at the level cap, all Relics at their top level.
It reads the game's own data (stages, equipment, chests, relics, skill tree, modes, heroes, quests, economy.json, shop.json) so the numbers it tunes are the game's.
The campaign is gated by the reference gear of data/balance.json (the combat phase): the player moves on when his gear power reaches the ladder's.

  python3 tools/sim/economy_sim.py [--runs 100] [--minutes 90] [--days 90] [--ads 0|8|15] [--scenario file.json] [--set key=value ...] [--curve out.json]

Behaviour is a policy, not a solver: runs are 7 minutes; modes pay their expected values (the tables of the inventory / 09_modes.md); gear is merged greedily (three
spare copies, never the worn one) and upgraded where it buys the most power; chests are opened with keys first, then with currency above a reserve.
"""
import argparse, json, math, os, random, statistics, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))


def load(name, default=None):
    p = os.path.join(ROOT, 'data', name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


STAGES = load('stages.json')['stages']
ARCHIVE = load('archive.json')
LEVELS = load('hero_levels.json')
ENEMY_RANK = {e['id']: e.get('rank', 'B') for e in load('enemies.json')['enemies']}
EQ = {e['id']: e for e in load('equipment.json')['equipmentTemplates']}
BOXES = {b['id']: b for b in load('lootboxes.json')['lootboxes']}
HEROES = {h['id']: h for h in load('heroes.json')['heroes']}
TREES = load('skill_tree.json')
RELICS = load('relics.json')
SKILLS = {s['id']: s for s in load('skills.json')['skills']}
MODES = load('modes.json')
QUESTS = load('quests.json')['quests']
BAL = load('balance.json')
if os.environ.get('GEAR'): BAL['gearLevels'] = [int(x) for x in os.environ['GEAR'].split(',')]   # try another ladder
SHOP = load('shop.json', {})
RANKS = ['R', 'SR', 'S', 'SS', 'SSS']
SLOTS = ['WEAPON', 'ARMOR', 'RING', 'TALISMAN']
BASE_HERO = HEROES['hero_aldric_veyr']['baseStats']

# today's numbers (data/economy.json overrides every key it has; see apply_economy)
ECON = {
    'startWallet': {'gold': 250, 'gems': 60, 'upgradeStones': 5, 'standardKeys': 1, 'goldenKeys': 0, 'hellEmber': 0},
    'afk': {'maxSeconds': 43200, 'fastForwardSeconds': 7200, 'fastForwardPerDay': 3, 'goldPerMinBase': 4.0, 'goldPerMinPerStage': 1.5, 'stonesPerMinBase': 0.25, 'stonesPerMinPerStage': 0.08},
    'dailyLogin': {'days': [{'currency': 'gold', 'amount': 300}, {'currency': 'upgradeStones', 'amount': 10}, {'currency': 'gems', 'amount': 50}, {'currency': 'standardKeys', 'amount': 2},
                            {'currency': 'gold', 'amount': 600}, {'currency': 'gems', 'amount': 100}, {'currency': 'goldenKeys', 'amount': 1}]},
    'dailyAdOffers': [{'id': 'gold', 'currency': 'gold', 'amount': 350, 'limitPerDay': 2}, {'id': 'gems', 'currency': 'gems', 'amount': 30, 'limitPerDay': 2},
                      {'id': 'stones', 'currency': 'upgradeStones', 'amount': 8, 'limitPerDay': 2}],
    'weeklyAdTiers': [{'ads': 3, 'currency': 'gems', 'amount': 60}, {'ads': 5, 'currency': 'standardKeys', 'amount': 2}, {'ads': 10, 'currency': 'goldenKeys', 'amount': 1}],
    'upgrade': {'goldPerLevel': 80, 'stonesBase': 2, 'stonesPerLevel': 1, 'maxLevel': 30},
    'stageRun': {'gearRollChance': 0.45, 'bossGearRolls': 1, 'eliteStones': 4, 'runMinutes': 7.0, 'useDataDropChance': False},
}


HERO0 = 'hero_aldric_veyr'


def level_xp(level): return sum(LEVELS['needBase'] + LEVELS['needStep'] * (l - 1) for l in range(1, level))


def level_of(xp): return max(l for l in range(1, LEVELS['maxLevel'] + 1) if xp >= level_xp(l))


def apply_economy():
    e = load('economy.json')
    if e:
        for k, v in e.items():
            if k in ECON and isinstance(ECON[k], dict) and isinstance(v, dict): ECON[k].update(v)
            elif not k.startswith('_'): ECON[k] = v


apply_economy()


class Player:
    def __init__(self, S, rng):
        self.xp = {}; self.level_day = {}; self.level_stage = {}
        self.S, self.rng = S, rng
        self.w = dict(ECON['startWallet'])
        self.day = 0
        self.stage = 0                 # index of the next stage to clear (len(STAGES) = all cleared)
        self.inv = []                  # [template id, level]
        self.worn = {s: None for s in SLOTS}
        self.nodes_bought = set()
        self.skill_lv = {}             # skill id -> level (data/skill_tree.json `levels`)
        self.relics = {}               # id -> level
        self.pity = 0
        self.owned_heroes = 1
        self.arch_rng = random.Random(rng.random()); self.arch_kills = {}; self.arch_wins = {}; self.arch_paid = {}
        self.heroes = {'hero_aldric_veyr'}   # the free hero; the others are bought in the order of their price
        self.claimed_quests = set()
        self.login_day = 0
        self.ads_week = 0
        self.week_tiers = set()
        self.done_day = {}             # component -> day it completed
        self.first_modes = set()
        self.abyss_floor = 0
        self.log = {'runs': 0, 'chests_a': 0, 'chests_s': 0, 'merges': 0, 'ads': 0, 'upgrade_gold': 0}
        self.tree = TREES['trees']
        self.ladder_cache = {}
        self.src = 'start'
        self.inc = {}
        self.sink = {}

    # ---------------------------------------------------------------- power
    @staticmethod
    def stats(items):
        hp, atk, df = float(BASE_HERO['maxHp']), float(BASE_HERO['attack']), float(BASE_HERO['defense'])
        hp_p = atk_p = def_p = 0.0
        for tid, lvl in items:
            t = EQ[tid]
            for k, v in t['baseStats'].items():
                tot = v + t['statGrowthPerLevel'].get(k, 0) * (lvl - 1)
                if k == 'maxHp': hp += tot
                elif k == 'attack': atk += tot
                elif k == 'defense': df += tot
            p = t.get('passives', {})
            hp_p += p.get('HP_PERCENT', 0); atk_p += p.get('ATK_PERCENT', 0); def_p += p.get('DEF_PERCENT', 0)
        return hp * (1 + hp_p), atk * (1 + atk_p), df * (1 + def_p)

    @staticmethod
    def power_of(items):
        hp, atk, df = Player.stats(items)
        return math.sqrt(atk * hp * (1 + df / 100.0))

    def ladder_power(self, si):
        L = BAL['gearLevels'][si]
        if L not in self.ladder_cache:
            items = [(i, L) for i in ('eq_sword_r', 'eq_plate_r', 'eq_ruby_ring_r', 'eq_scroll_r')] if L > 0 else []
            self.ladder_cache[L] = self.power_of(items)
        return self.ladder_cache[L]

    def power(self):
        return self.power_of([tuple(i) for i in self.worn.values() if i])

    def item_power(self, it):   # an item's own contribution, for choosing the better of two in a slot
        return self.power_of([tuple(it)])

    def rank_of(self, it): return RANKS.index(EQ[it[0]]['rank'])
    def slot_of(self, it): return EQ[it[0]]['slot']

    # ---------------------------------------------------------------- income helpers
    def add(self, cur, n):
        self.w[cur] = self.w.get(cur, 0) + n
        d = self.inc.setdefault(self.src, {}); d[cur] = d.get(cur, 0) + n

    def pay(self, cur, n, why):
        self.w[cur] -= n
        d = self.sink.setdefault(why, {}); d[cur] = d.get(cur, 0) + n

    def stage_pos(self): return min(len(STAGES) - 1, self.stage) + 1      # AFK position: the stage in the campaign list, from 1

    def afk_rates(self):
        a, m = ECON['afk'], self.S['afk_mult']
        pos = self.stage_pos()
        return m * (a['goldPerMinBase'] + a['goldPerMinPerStage'] * (pos - 1)), m * (a['stonesPerMinBase'] + a['stonesPerMinPerStage'] * (pos - 1))

    def cleared(self, ch, st):
        for i, s in enumerate(STAGES):
            if s['chapter'] == ch and s['stage'] == st: return self.stage > i
        return False

    def unlocked(self, mode):
        k = MODES['unlocks'][mode]['stage']; ch, st = [int(x) for x in k.split(':')]
        return self.cleared(ch, st)

    # ---------------------------------------------------------------- gear
    def drop(self, tid, lvl=1): self.inv.append([tid, lvl])

    def pick_rank(self, weights):
        tot = sum(weights.values()); r = self.rng.random() * tot; acc = 0
        for k in RANKS:
            acc += weights.get(k, 0)
            if r < acc: return k
        return 'R'

    def open_chest(self, box_id):
        b = BOXES[box_id]; pc = b.get('pityConfig', {})
        self.pity = self.pity + 1 if pc else 0
        if pc and self.pity >= pc['maxPulls']: rank = pc['guaranteedRank']
        else: rank = self.pick_rank(b['dropWeights'])
        if pc and RANKS.index(rank) >= RANKS.index(pc['guaranteedRank']): self.pity = 0
        slot = self.rng.choice(SLOTS)
        tid = self.rng.choice([t['id'] for t in EQ.values() if t['slot'] == slot and t['rank'] == rank])
        self.drop(tid)
        self.log['chests_s' if box_id == 'box_golden' else 'chests_a'] += 1

    def spare(self, slot, rank):   # items of this slot and rank that are not the worn one, lowest level first
        worn = self.worn.get(slot)
        out = [i for i in self.inv if EQ[i[0]]['slot'] == slot and EQ[i[0]]['rank'] == rank and i is not worn]
        return sorted(out, key=lambda i: i[1])

    def merge_all(self):   # any three of one slot and rank; the player keeps the kind worth most to him
        changed = True
        while changed:
            changed = False
            for slot in SLOTS:
                for rank in RANKS[:-1]:
                    sp = self.spare(slot, rank)
                    while len(sp) >= 3:
                        for it in sp[:3]: self.inv[:] = [x for x in self.inv if x is not it]
                        self.drop(max((EQ[it[0]]['mergesInto'] for it in sp[:3]), key=lambda t: self.item_power((t, 1)))); self.log['merges'] += 1
                        sp = self.spare(slot, rank); changed = True
            self.equip_best()

    def equip_best(self):
        for s in SLOTS:
            cands = [i for i in self.inv if self.slot_of(i) == s]
            if cands:
                best = max(cands, key=lambda i: self.item_power(i))
                cur = self.worn[s]
                if cur is None or self.item_power(best) > self.item_power(cur) * 1.001: self.worn[s] = best

    def up_cost(self, lvl):
        u = ECON['upgrade']
        return u['goldPerLevel'] * lvl * self.S['upgrade_gold_mult'], (u['stonesBase'] + u['stonesPerLevel'] * lvl) * self.S['upgrade_stone_mult']

    def max_level(self, it):
        u = ECON['upgrade']
        return u.get('maxLevelByRank', {}).get(EQ[it[0]]['rank'], u['maxLevel'])

    def upgrade_pass(self, blocked):
        """Spend Gold and Stones on the worn item that gains most power per Gold; when not blocked keep a reserve and only the top-rank item of a slot is levelled."""
        reserve_g = 0 if blocked else self.S['reserve_gold']
        while True:
            best, best_gain = None, 0.0
            for s in SLOTS:
                it = self.worn[s]
                if it is None or it[1] >= self.max_level(it): continue
                if not blocked and self.rank_of(it) < max(self.rank_of(i) for i in self.inv if self.slot_of(i) == s): continue
                g, st = self.up_cost(it[1])
                if self.w['gold'] - g < reserve_g or self.w['upgradeStones'] < st: continue
                gain = (self.power_of([tuple(it[0:1]) + (it[1] + 1,)]) - self.item_power(it)) / g
                if gain > best_gain: best, best_gain = it, gain
            if best is None: return
            g, st = self.up_cost(best[1]); self.pay('gold', g, 'gear_upgrade'); self.pay('upgradeStones', st, 'gear_upgrade'); best[1] += 1; self.log['upgrade_gold'] += g

    def top_rank_up(self):
        """The best-ranked item of a slot that is not worn yet is raised toward the worn one when it will overtake it (an SSS piece waiting for its levels)."""
        for s in SLOTS:
            cands = [i for i in self.inv if self.slot_of(i) == s]
            if not cands: continue
            top = max(cands, key=lambda i: (self.rank_of(i), i[1]))
            cur = self.worn[s]
            if top is cur or cur is None: continue
            # level it while the worn item is stronger, as long as it can pass it by the cap
            while top[1] < self.max_level(top) and self.item_power(top) < self.item_power(cur) * 1.02:
                g, st = self.up_cost(top[1])
                if self.w['gold'] - g < self.S['reserve_gold'] or self.w['upgradeStones'] < st: return
                self.pay('gold', g, 'gear_upgrade'); self.pay('upgradeStones', st, 'gear_upgrade'); top[1] += 1; self.log['upgrade_gold'] += g
            self.equip_best()

    # ---------------------------------------------------------------- relics
    def relic_roll(self, kind, forced_weights=None):
        d = RELICS['drops'][kind]
        if forced_weights is None:
            if self.rng.random() >= d['chance'] * self.S['relic_chance_mult']: return
            w = d['weights']
        else: w = forced_weights
        tot = sum(w.values()); r = self.rng.random() * tot; acc = 0; rar = 'COMMON'
        for k, v in w.items():
            acc += v
            if r < acc: rar = k; break
        pool = [x for x in RELICS['relics'] if x['rarity'] == rar]
        unowned = [x for x in pool if x['id'] not in self.relics]
        if not unowned and self.S['relic_smart']:      # bad-luck protection: a roll on a finished rarity falls to a Relic still missing
            unowned = [x for x in RELICS['relics'] if x['id'] not in self.relics]
            if unowned: rar = None
        if unowned: self.relics[self.rng.choice(unowned)['id']] = 1
        else: self.add('hellEmber', RELICS['duplicateEmber'][rar or 'COMMON'])

    def relic_upgrades(self):
        for r in sorted(self.relics, key=lambda x: next(y['rarity'] for y in RELICS['relics'] if y['id'] == x)):
            rar = next(y['rarity'] for y in RELICS['relics'] if y['id'] == r)
            while self.relics[r] < RELICS['maxLevel']:
                c = RELICS['upgradeCost'][rar][self.relics[r] - 1]
                g, st = c['gold'] * self.S['relic_cost_mult'], c['upgradeStones'] * self.S['relic_cost_mult']
                if self.w['gold'] - g < self.S['reserve_gold'] or self.w['upgradeStones'] < st: return
                self.pay('gold', g, 'relic_upgrade'); self.pay('upgradeStones', st, 'relic_upgrade'); self.relics[r] += 1

    # ---------------------------------------------------------------- skill tree
    def tree_buy(self):
        for hid in HEROES:
            if hid not in self.heroes: continue
            nodes = self.tree.get(hid, {}).get('nodes', [])
            progress = True
            while progress:
                progress = False
                for n in sorted(nodes, key=lambda n: n['cost']['hellEmber']):
                    key = (hid, n['id'])
                    if key in self.nodes_bought or any((hid, r) not in self.nodes_bought for r in n['requires']): continue
                    c = n['cost']; e, g = c['hellEmber'] * self.S['tree_ember_mult'], c['gold'] * self.S['tree_gold_mult']
                    if self.w['hellEmber'] >= e and self.w['gold'] - g >= self.S['reserve_gold'] * 0.5:
                        self.pay('hellEmber', e, 'skill_tree'); self.pay('gold', g, 'skill_tree'); self.nodes_bought.add(key); progress = True

    def skill_next(self):
        """The cheapest next level of an owned skill: (gold, skill id), or None. `skill_loadout_only`: only the six biggest skills of each hero."""
        L = TREES.get('levels')
        if not L: return None
        best = None
        for hid in self.heroes:
            nodes = self.tree.get(hid, {}).get('nodes', [])
            if self.S['skill_heroes'] == 1 and hid != 'hero_aldric_veyr': continue
            for n in nodes:
                if (hid, n['id']) not in self.nodes_bought: continue
                lv = self.skill_lv.get(n['skillId'], 1)
                if lv >= L['max']: continue
                g = (self.S['skill_gold'] or L['goldPerAp'])[lv - 1] * max(1, SKILLS[n['skillId']]['apCost'])
                if best is None or g < best[0]: best = (g, n['skillId'])
        return best

    def skill_levels(self):
        S = self.S
        while True:
            nx = self.skill_next()
            if nx is None: return
            reserve = S['reserve_gold'] if self.gear_done() else S['reserve_gold'] + nx[0] * S['skill_patience']   # before the gear is done only what is cheap next to the purse
            if self.w['gold'] - nx[0] < reserve: return
            self.pay('gold', nx[0], 'skill_levels'); self.skill_lv[nx[1]] = self.skill_lv.get(nx[1], 1) + 1

    def skills_done(self):
        L = TREES.get('levels')
        return not L or all(self.skill_lv.get(n['skillId'], 1) >= L['max'] for h in HEROES for n in self.tree.get(h, {}).get('nodes', []))

    def tree_total(self):
        n = 0
        for hid in HEROES:
            if hid not in self.heroes: continue
            n += len(self.tree.get(hid, {}).get('nodes', []))
        return n

    # ---------------------------------------------------------------- one run of a stage
    def run_stage(self, si, double=False):
        self.src = 'stages'
        st = STAGES[si]; r = st['rewards']; first = si >= self.stage
        self.log['first' if first else 'again'] = self.log.get('first' if first else 'again', 0) + 1
        fw = ECON['stageRun'].get('firstWin')     # the first win pays much, a win again only a little Gold (2026-12-26); without the block: the old rule
        m = 2 if double else 1
        if fw and not first:
            self.add('gold', r['gold'] * ECON['stageRun']['repeat']['goldPct'])
            self.log['runs'] += 1; self.archive_fights(st); self.level_fights(st, si, first)
            return
        gm, sm_, em_ = (fw['goldMult'], fw['stonesMult'], fw['emberMult']) if fw else (1, 1, 1)
        self.add('gold', r['gold'] * m * gm * self.S['stage_gold_mult'])
        self.add('upgradeStones', (r['upgradeStones'] + ECON['stageRun']['eliteStones']) * m * sm_ * self.S['stage_stone_mult'])
        ed = self.S.get('ember_drops') or [TREES['emberDrops']['stageClear'], TREES['emberDrops']['bossClear'], TREES['emberDrops']['eliteNode']]
        ember = (ed[1] if st.get('isBoss') else ed[0]) + ed[2]
        self.add('hellEmber', ember * m * em_ * self.S['ember_mult'])
        self.add('gems', r['gems'] * m * self.S['stage_gems_mult'] + (r['firstClearGems'] * self.S['first_clear_gems_mult'] if first else 0))
        sr = ECON['stageRun']
        ch = r.get('equipmentDropChance', sr.get('gearRollChance', 0.0))   # the old roll; since Task 20.181 a first win drops firstWin.gear pieces
        ch = 1.0 if ch >= 1.0 else min(1.0, ch * self.S['drop_mult'])      # the game rolls the data's chance; a sure drop (1.0) stays sure
        rolls = (fw['gear'] if fw else 1 if self.rng.random() < ch else 0) + (1 if double else 0)
        for _ in range(rolls):
            pool = r['dropPool']
            if pool: self.drop(self.rng.choice(pool))
        if self.cleared(1, 10) or si >= 9:
            self.relic_roll('ELITE')
            self.relic_roll('CHAPTER_BOSS' if st.get('isBoss') else 'BOSS', RELICS['drops']['CHAPTER_BOSS']['weights'] if fw and fw.get('bossRelic') and st.get('isBoss') and st['stage'] in (5, 10) else None)
        if first: self.stage = si + 1
        self.log['runs'] += 1
        self.archive_fights(st)
        self.level_fights(st, si, first)

    # The Endless Abyss, where a player goes once no stage pays any more: he takes his loot home at a milestone. Its fights count for the ARCHIVE and the hero's level.
    def run_abyss(self, n):
        src, self.src = self.src, 'abyss'
        A = MODES['abyss']; R = A['rewards']
        for f in range(1, n + 1):
            role = 'BOSS' if f % A['bossEvery'] == 0 else 'ELITE' if f % A['eliteEvery'] == 0 else 'NORMAL'
            k = R['roleMult'][role]
            self.add('gold', (R['gold'][0] + R['gold'][1] * f) * k * self.S['mode_mult']); self.add('upgradeStones', (R['upgradeStones'][0] + R['upgradeStones'][1] * f) * k * self.S['mode_stone_mult'])
            self.add('gems', R['gems'].get(role, 0) * self.S['mode_gems_mult']); self.add('hellEmber', R['hellEmber'].get(role, 0))
            if role in R['relicRoll']: self.relic_roll(R['relicRoll'][role])
        for fc in A['firstClear']:
            if self.abyss_floor < fc['floor'] <= n:
                self.add('gems', fc.get('gems', 0) * self.S['mode_gems_mult']); self.add('goldenKeys', fc.get('goldenKeys', 0))
                if fc.get('relic'): self.relic_roll('CHAPTER_BOSS', RELICS['drops']['CHAPTER_BOSS']['weights'])
        self.abyss_floor = max(self.abyss_floor, n); self.log['abyss'] = self.log.get('abyss', 0) + 1
        P = A['pools']
        for f in range(1, n + 1):
            role = 'BOSS' if f % A['bossEvery'] == 0 else 'ELITE' if f % A['eliteEvery'] == 0 else 'NORMAL'
            node = {'type': 'BATTLE', 'role': role, 'enemyId': self.arch_rng.choice(P[role])}
            self.archive_fights({'nodes': [node]}); self.level_fights({'nodes': [node]}, f, False)
        self.src = src

    def abyss_depth(self): return next(n for at, n in ((30, 20), (20, 15), (0, 10)) if self.stage >= at)

    # hero levels (data/hero_levels.json): campaign fights only, one hero after the other to the last level; the points' power is left out (combat_sim.gd measures it)
    def level_fights(self, st, si, first):
        if LEVELS is None or not self.S['levels']: return
        hero = next((h for h in HEROES if h in self.heroes and self.xp.get(h, 0) < level_xp(LEVELS['maxLevel'])), None)
        if hero is None: return
        old = level_of(self.xp.get(hero, 0))
        self.xp[hero] = self.xp.get(hero, 0) + sum(round(LEVELS['roleXp'][n['role']] * (1 + LEVELS['perStage'] * si)) for n in st['nodes'] if n.get('type') == 'BATTLE')
        new = level_of(self.xp[hero])
        for l in range(old + 1, new + 1): self.level_day[(hero, l)] = self.day
        if first: self.level_stage[si] = new if hero == HERO0 else self.level_stage.get(si - 1, 30)
        src, self.src = self.src, 'levels'
        for g in LEVELS['gifts']:
            if old < g['level'] <= new: self.add('gold', g['gold'] * self.S['level_gifts']); self.add('gems', g['gems'] * self.S['level_gifts'])
        self.src = src

    # ---------------------------------------------------------------- the ARCHIVE's milestones (data/archive.json); the modes' fights are left out, so the real player is a little faster
    def archive_fights(self, st):
        if ARCHIVE is None or not self.S['archive']: return
        hero = next((h for h in HEROES if h in self.heroes and self.arch_wins.get(h, 0) < max(g['need'] for g in ARCHIVE['heroGoals'] if g['type'] == 'wins')), 'hero_aldric_veyr')   # he plays the hero that still has a goal
        for n in st['nodes']:
            if n.get('type') != 'BATTLE': continue
            e = n['enemyId']
            self.arch_kills[e] = self.arch_kills.get(e, 0) + 1
            self.arch_wins[hero] = self.arch_wins.get(hero, 0) + 1
        self.archive_claim()

    def archive_claim(self):
        rows = [(m['id'], ARCHIVE['monsterGoals'][ENEMY_RANK[m['id']]], self.arch_kills.get(m['id'], 0)) for m in ARCHIVE['monsters']]
        rows += [(h, ARCHIVE['heroGoals'], None) for h in HEROES if h in self.heroes]
        fights = sum(self.arch_wins.values())   # the achievements: an average player's count per fight (a guess; `feat_skill` scales it)
        k = self.S['feat_skill']
        run_len = 5 if fights * k >= 30 else 0
        if fights * k >= 300: run_len = 12
        if fights * k >= 1200: run_len = 25
        stat = {'perfectParry': 1.5 * fights * k, 'perfectDodge': 0.7 * fights * k, 'bestChain': run_len, 'wins': fights, 'stagger': 0.35 * fights, 'execute': 0.25 * fights, 'flawless': 0.12 * fights * k,
                'flawlessElite': 0.04 * fights * k, 'stages': self.stage, 'abyss': self.abyss_floor}
        if self.S['feats']: rows += [(f['id'], f['goals'], stat[f['goals'][0]['type']]) for f in ARCHIVE.get('feats', [])]
        src, self.src = self.src, 'archive'
        for uid, goals, kills in rows:
            for i, g in enumerate(goals):
                if (uid, i) in self.arch_paid: continue
                have = kills if kills is not None else {'open': 1, 'wins': self.arch_wins.get(uid, 0), 'skills': sum(1 for k in self.nodes_bought if k[0] == uid)}[g['type']]
                if have < g['need']: continue
                self.arch_paid[(uid, i)] = self.day
                self.add('gold', g['gold']); self.add('gems', g['gems'])
        self.src = src

    # ---------------------------------------------------------------- the day
    def play_day(self):
        S = self.S; minutes = S['minutes']; ads = S['ads']
        self.day += 1
        wd = self.day % 7
        self.src = 'login'
        L = ECON['dailyLogin']; e = L['days'][self.login_day % len(L['days'])]; self.login_day += 1
        x2 = 2 if ads >= 1 and S['ads_login'] else 1
        if e.get('extra'): self.add(e['extra']['currency'], e['extra']['amount'] * x2)
        nc = L.get('newcomer', {})
        if self.login_day <= len(nc.get('amounts', [])): self.add(nc['currency'], nc['amounts'][self.login_day - 1] * x2)
        for m in L.get('milestones', []):
            if m['days'] == self.login_day: self.add(m['currency'], m['amount'])
        if 'dailyTasks' in ECON and S['tasks'] > 0:   # the share of the daily tasks' chests this player opens
            for c in ECON['dailyTasks']['chests']: self.add(c['currency'], c['amount'] * S['tasks'])
        ad_login = ads >= 1 and S['ads_login']
        self.add(e['currency'], e['amount'] * (2 if ad_login else 1) * (S['login_mult'] if e['currency'] in ('gold', 'gems', 'upgradeStones') else 1))
        used_ads = 1 if ad_login else 0
        week_ads = used_ads
        self.src = 'afk'
        g, s_ = self.afk_rates()
        for _ in range(S['afk_claims']):
            mins = min(ECON['afk']['maxSeconds'] / 60.0, 24 * 60 / S['afk_claims'])
            self.add('gold', g * mins); self.add('upgradeStones', s_ * mins)
        self.src = 'ads'
        budget = ads - used_ads
        for _ in range(min(ECON['afk']['fastForwardPerDay'], max(0, budget))):
            self.add('gold', g * ECON['afk']['fastForwardSeconds'] / 60.0); self.add('upgradeStones', s_ * ECON['afk']['fastForwardSeconds'] / 60.0); budget -= 1; week_ads += 1
        for o in ECON['dailyAdOffers']:
            for _ in range(o['limitPerDay']):
                if budget <= 0: break
                self.add(o['currency'], o['amount'] * S['offer_mult'] if o['currency'] in ('gold', 'gems') else o['amount']); budget -= 1; week_ads += 1
        free_chests = 0
        for _ in range(2):
            if budget > 0 and S['ads_chest']: free_chests += 1; budget -= 1; week_ads += 1
        doubles = max(0, budget)   # what is left doubles the loot of that many runs
        self.ads_week += week_ads
        self.log['ads'] += week_ads + doubles
        for t in ECON['weeklyAdTiers']:
            if self.ads_week >= t['ads'] and t['ads'] not in self.week_tiers: self.add(t['currency'], t['amount']); self.week_tiers.add(t['ads'])
        if self.day % 7 == 0: self.ads_week = 0; self.week_tiers = set()
        for _ in range(free_chests): self.open_chest('box_standard')
        self.src = 'modes'
        time_left = float(minutes)
        L = STAGES[max(0, self.stage - 1)]['rewards'] if self.stage > 0 else None
        if L is not None and S['modes']:
            if self.unlocked('BOUNTY') and time_left >= 9:
                self.add('gold', 4.5 * L['gold'] * S['mode_mult']); self.add('upgradeStones', 4.5 * L['upgradeStones'] * S['mode_stone_mult']); self.add('gems', 65 * S['mode_gems_mult']); self.add('goldenKeys', S['bounty_golden']); self.add('hellEmber', sum(t.get('hellEmber', 0) for t in MODES['bounty']['tiers'])); time_left -= 9
            if self.unlocked('TREASURE') and time_left >= 8:
                tier = 3 if self.cleared(2, 5) else (2 if self.cleared(1, 10) else 1)
                t = {1: (1220, 59, 42, 1.6, 1.2, 0.0), 2: (1860, 94, 65, 1.7, 1.4, 0.36), 3: (2800, 133, 95, 1.7, 1.2, 0.31)}[tier]
                self.add('gold', t[0] * S['mode_mult']); self.add('upgradeStones', t[1] * S['mode_stone_mult']); self.add('gems', t[2] * S['mode_gems_mult']); self.add('standardKeys', t[3])
                for _ in range(int(t[4]) + (1 if self.rng.random() < t[4] % 1 else 0)):
                    sl = self.rng.choice(SLOTS); self.drop(next(x['id'] for x in EQ.values() if x['slot'] == sl and x['rank'] == S['treasure_rank']))
                if self.rng.random() < t[5]: self.relic_roll('BOSS', RELICS['drops']['ELITE']['weights'])
                time_left -= 8
            if wd == 6:   # a weekly day: Trial, Boss Rush, Survival, Abyss as the time allows
                if self.unlocked('TRIAL') and time_left >= 30:
                    self.add('gold', 5860 * S['mode_mult']); self.add('upgradeStones', 266 * S['mode_stone_mult']); self.add('gems', 140 * S['mode_gems_mult']); self.add('goldenKeys', 1); self.relic_roll('BOSS', RELICS['drops']['BOSS']['weights']); time_left -= 30
                if self.unlocked('BOSS_RUSH') and time_left >= 32:
                    self.add('gold', 11 * L['gold'] * S['mode_mult']); self.add('upgradeStones', 11 * L['upgradeStones'] * S['mode_stone_mult']); self.add('gems', 280 * S['mode_gems_mult'])
                    if 'br' not in self.first_modes: self.first_modes.add('br'); self.add('goldenKeys', 2); self.relic_roll('BOSS', RELICS['drops']['BOSS']['weights']); self.relic_roll('BOSS', RELICS['drops']['BOSS']['weights'])
                    time_left -= 32
                if self.unlocked('SURVIVAL') and time_left >= 20:
                    self.add('gold', 7 * L['gold'] * S['mode_mult']); self.add('upgradeStones', 7 * L['upgradeStones'] * S['mode_stone_mult']); self.add('gems', 200 * S['mode_gems_mult']); self.add('goldenKeys', 1)
                    if 'sv' not in self.first_modes: self.first_modes.add('sv'); self.add('gems', 150 * S['mode_gems_mult']); self.add('goldenKeys', 1); self.relic_roll('BOSS', RELICS['drops']['BOSS']['weights'])
                    time_left -= 20
        self.src = 'quests'
        for q in QUESTS:
            if q['id'] in self.claimed_quests: continue
            ok = False
            if q['type'] == 'CLEAR_STAGE': ch, st = [int(x) for x in q['target'].split(':')]; ok = self.cleared(ch, st)
            elif q['type'] == 'OWN_GEAR': ok = len(self.inv) >= q['target']
            elif q['type'] == 'WATCH_ADS': ok = self.ads_week >= q['target']
            if ok: self.claimed_quests.add(q['id']); self.add(q['currency'], q['amount'])
        self.src = 'stages'
        run_min = ECON['stageRun']['runMinutes']
        if ECON['stageRun'].get('firstWin'): self.campaign(time_left, doubles); self.merge_all(); self.after_run(final=True); return
        while time_left >= run_min:
            self.merge_all(); self.equip_best()
            nxt = self.stage
            go = nxt < len(STAGES) and self.power() >= self.ladder_power(nxt) * S['gate']
            si = nxt if go else max(0, min(self.stage, len(STAGES)) - 1)
            self.run_stage(si, double=doubles > 0 and (doubles := doubles - 1) >= 0)
            time_left -= run_min
            self.after_run()
        self.merge_all(); self.after_run(final=True)

    def campaign(self, time_left, doubles):
        """The rule of 2026-12-26: a stage pays once, a try costs a torch (5 at most, one back every 30 minutes; the day's play is `afk_claims` sittings, each begun full)."""
        T, S = ECON['torches'], self.S; run_min = ECON['stageRun']['runMinutes']
        upto = T.get('freeUpTo', {}); free = sum((x['chapter'], x['stage']) <= (upto.get('chapter', 0), upto.get('stage', 0)) for x in STAGES)
        sit = S['afk_claims']; torches = sit * (T['max'] + int(S['minutes'] / sit / T['minutesEach'])); fills = min(T['adsPerDay'], S['ads'])
        while time_left >= run_min:
            self.merge_all(); self.equip_best()
            nxt = self.stage; go = nxt < len(STAGES) and self.power() >= self.ladder_power(nxt) * S['gate']
            if (go or not self.unlocked('ABYSS')) and (nxt if go else max(0, min(nxt, len(STAGES)) - 1)) >= free:   # the first stages cost none
                if torches <= 0 and fills > 0: fills -= 1; torches += T['max']; self.log['fills'] = self.log.get('fills', 0) + 1
                if torches <= 0:
                    self.log['dry'] = self.log.get('dry', 0) + 1
                    if not self.unlocked('ABYSS'): break
                    go = False
                else: torches -= 1; self.log['torches'] = self.log.get('torches', 0) + 1
            if go and self.rng.random() < S['loss']: time_left -= run_min; continue
            if go or not self.unlocked('ABYSS'):
                self.run_stage(nxt if go else max(0, min(nxt, len(STAGES)) - 1), double=go and doubles > 0 and (doubles := doubles - 1) >= 0); time_left -= run_min
            else:
                step = MODES['abyss']['milestoneEvery']; n = min(self.abyss_depth(), int(time_left / S['abyss_floor_min']) // step * step)   # as deep as he can, or as the time left allows
                if n <= 0: break
                self.run_abyss(n); time_left -= n * S['abyss_floor_min']
            self.after_run()

    def after_run(self, final=False):
        self.src = 'stages'
        self.merge_all(); self.equip_best()
        blocked = self.stage < len(STAGES) and self.power() < self.ladder_power(self.stage) * self.S['gate']
        self.top_rank_up()
        if final or blocked or self.w['gold'] > 3 * self.S['reserve_gold']:
            self.upgrade_pass(blocked)
        if self.S['skill_first']: self.tree_buy(); self.skill_levels()
        self.shop()
        self.tree_buy(); self.relic_upgrades(); self.skill_levels()

    def shop(self):
        S = self.S
        # hero first when affordable (the owner's list wants every hero)
        nxt = self.next_hero()
        if nxt and self.w['gems'] >= self.hero_price(nxt) + S['reserve_gems_hero']:
            self.pay('gems', self.hero_price(nxt), 'hero'); self.heroes.add(nxt); self.owned_heroes = len(self.heroes)
        a, s = BOXES['box_standard'], BOXES['box_golden']
        while self.w['standardKeys'] >= 1: self.w['standardKeys'] -= 1; self.open_chest('box_standard')
        while self.w['goldenKeys'] >= 1: self.w['goldenKeys'] -= 1; self.open_chest('box_golden')
        ga = a['fallbackCost']['amount'] * S['chest_gold_mult']
        n = 0
        while self.w['gold'] - ga >= S['reserve_gold'] * 1.5 and n < S['max_gold_chests'] and S['buy_a_chests'] and not self.gear_done(): self.pay('gold', ga, 'chest_gold'); self.open_chest('box_standard'); n += 1
        gs = s['fallbackCost']['amount'] * S['chest_gem_mult']
        nxt = self.next_hero()
        keep = self.hero_price(nxt) if nxt and (len(self.heroes) < 2 or S['save_for_third']) else 0   # the first hero comes before S chests; the next ones share the Gems with them
        n = 0
        while self.w['gems'] - gs >= keep and n < S['max_gem_chests'] and not self.gear_done(): self.pay('gems', gs, 'chest_gems'); self.open_chest('box_golden'); n += 1

    def hero_price(self, hid):
        return HEROES[hid]['unlockCost'] * self.S['hero_price_mult']

    def next_hero(self):
        left = sorted((h for h in HEROES if h not in self.heroes and h in self.S['heroes_wanted']), key=lambda h: HEROES[h]['unlockCost'])
        return left[0] if left else None

    def gear_done(self):
        return all(self.worn[s] and EQ[self.worn[s][0]]['rank'] == 'SSS' and self.worn[s][1] >= self.max_level(self.worn[s]) for s in SLOTS)

    def check_done(self):
        d = self.done_day
        if 'trees' not in d and not self.next_hero() and len(self.nodes_bought) >= self.tree_total(): d['trees'] = self.day
        if 'samurai' not in d and 'hero_hellfire_samurai' in self.heroes: d['samurai'] = self.day
        if 'hero' not in d and not self.next_hero(): d['hero'] = self.day
        if 'gear' not in d and self.gear_done(): d['gear'] = self.day
        if 'relics' not in d and len(self.relics) == len(RELICS['relics']) and all(v >= RELICS['maxLevel'] for v in self.relics.values()): d['relics'] = self.day
        if 'campaign' not in d and self.stage >= len(STAGES): d['campaign'] = self.day
        if 'aldric_lv5' not in d and all(self.skill_lv.get(n['skillId'], 1) >= TREES.get('levels', {}).get('max', 1) for n in self.tree['hero_aldric_veyr']['nodes']): d['aldric_lv5'] = self.day
        if 'lv3_all' not in d and sum(1 for v in self.skill_lv.values() if v >= 3) >= 6: d['lv3_all'] = self.day   # six skills at level 3: a loadout
        if 'skills' not in d and self.skills_done(): d['skills'] = self.day
        if 'everything' not in d and all(k in d for k in ('trees', 'hero', 'gear', 'relics')): d['everything'] = self.day
        if 'with_skills' not in d and 'everything' in d and 'skills' in d: d['with_skills'] = self.day


DEFAULT_S = {'loss': 0.0, 'abyss_floor_min': 1.1, 'levels': 1, 'level_gifts': 1.0, 'archive': 1, 'feats': 1, 'feat_skill': 1.0, 'heroes_wanted': ['hero_hellfire_samurai', 'hero_althea_cineris'], 'save_for_third': True, 'relic_smart': False, 'drop_mult': 1.0, 'mode_stone_mult': 1.0, 'bounty_golden': 1.0, 'ember_drops': None, 'minutes': 90, 'ads': 0, 'afk_claims': 2, 'gate': 0.92, 'afk_mult': 1.0, 'stage_gold_mult': 1.0, 'stage_stone_mult': 1.0, 'stage_gems_mult': 1.0, 'first_clear_gems_mult': 1.0,
             'ember_mult': 1.0, 'tree_ember_mult': 1.0, 'tree_gold_mult': 1.0, 'upgrade_gold_mult': 1.0, 'upgrade_stone_mult': 1.0, 'relic_cost_mult': 1.0, 'relic_chance_mult': 1.0,
             'mode_mult': 1.0, 'mode_gems_mult': 1.0, 'offer_mult': 1.0, 'login_mult': 1.0, 'tasks': 1.0, 'hero_price_mult': 1.0, 'chest_gold_mult': 1.0, 'chest_gem_mult': 1.0, 'reserve_gold': 1500,
             'reserve_gems_hero': 0, 'max_gold_chests': 4, 'max_gem_chests': 4, 'buy_a_chests': True, 'treasure_rank': 'S', 'modes': True, 'skill_gold': None, 'skill_patience': 3.0, 'skill_first': True, 'skill_heroes': 3, 'ads_login': True, 'ads_chest': True}


def simulate(S, seed, days):
    p = Player(S, random.Random(seed))
    curve = []
    for _ in range(days):
        p.play_day(); p.check_done()
        curve.append((p.day, p.stage, round(p.power()), round(p.ladder_power(min(p.stage, len(STAGES) - 1))), len(p.nodes_bought), len(p.relics), len(p.heroes), dict((k, round(v)) for k, v in p.w.items()),
                      {src: {c: round(v) for c, v in d.items()} for src, d in p.inc.items()}, {why: {c: round(v) for c, v in d.items()} for why, d in p.sink.items()}, sum(p.relics.values())))
        if 'with_skills' in p.done_day and p.day > p.done_day['with_skills'] + 2: break
    return p, curve


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', type=int, default=60); ap.add_argument('--days', type=int, default=120)
    ap.add_argument('--minutes', type=int, default=90); ap.add_argument('--ads', type=int, default=0)
    ap.add_argument('--report', type=int, default=0); ap.add_argument('--table', type=int, default=0); ap.add_argument('--scenario', default=''); ap.add_argument('--set', nargs='*', default=[]); ap.add_argument('--curve', default='')
    a = ap.parse_args()
    S = dict(DEFAULT_S); S['minutes'] = a.minutes; S['ads'] = a.ads
    if a.scenario: S.update(json.load(open(a.scenario)))
    sc_keys = set(json.load(open(a.scenario))) if a.scenario else set()
    if 'modeRewards' in ECON:      # the modes' payout multipliers are data (economy.json), a scenario may still override them
        for k, m in (('mode_mult', 'goldMult'), ('mode_stone_mult', 'stonesMult'), ('mode_gems_mult', 'gemsMult')):
            if k not in sc_keys: S[k] = ECON['modeRewards'][m]
    for k, v in S.pop('econ', {}).items():
        if isinstance(v, dict) and isinstance(ECON.get(k), dict): ECON[k].update(v)
        else: ECON[k] = v
    for hk, hv in S.pop('heroes', {}).items(): HEROES[hk].update(hv)
    for bk, bv in S.pop('boxes', {}).items(): BOXES[bk].update(bv)
    for kv in a.set:
        k, v = kv.split('='); S[k] = json.loads(v) if not isinstance(DEFAULT_S[k], str) else v
    res = {}
    last = None
    for i in range(a.runs):
        p, curve = simulate(S, 1000 + i, a.days)
        for k in ('trees', 'samurai', 'hero', 'gear', 'relics', 'campaign', 'everything', 'lv3_all', 'aldric_lv5', 'skills', 'with_skills'): res.setdefault(k, []).append(p.done_day.get(k, a.days + 1))
        last = (p, curve)
    print('minutes %d  ads %d  runs %d  (day each part is done: p10 / median / p90; %d = not within %d days)' % (a.minutes, a.ads, a.runs, a.days + 1, a.days))
    for k, v in res.items():
        v = sorted(v); print('  %-10s %3d / %3d / %3d' % (k, v[len(v) // 10], v[len(v) // 2], v[(9 * len(v)) // 10]))
    p = last[0]
    if p.level_day: print('  hero levels (day of 5/10/15/20/25/30): %s | level when a stage is first cleared: %s' % ('; '.join('%s %s' % (h.split('_')[1], ' '.join(str(p.level_day.get((h, l), '-')) for l in (5, 10, 15, 20, 25, 30))) for h in p.xp), [p.level_stage.get(i) for i in range(20)]))
    if p.arch_paid: print('  archive milestones paid %d (gold %d, gems %d), days: %s' % (len(p.arch_paid), p.inc['archive']['gold'], p.inc['archive']['gems'], ' '.join('%s.%d:%d' % (k[0].split('_', 1)[1], k[1] + 1, d) for k, d in sorted(p.arch_paid.items(), key=lambda kv: kv[1]))))
    print('  last run: campaign %s,' % {k: p.log.get(k, 0) for k in ('first', 'again', 'abyss', 'torches', 'fills', 'dry')}, 'runs %d, A chests %d, S chests %d, merges %d, ads %d, upgrade gold %d, wallet %s' % (p.log['runs'], p.log['chests_a'], p.log['chests_s'], p.log['merges'], p.log['ads'], p.log['upgrade_gold'], {k: round(v) for k, v in p.w.items()}))
    if a.report:
        print('  income per day (average of the first %d days of the last run), by source:' % a.report)
        D = max(1, min(a.report, p.day))
        tot = {}
        for src, d in p.inc.items():
            for c, v in d.items(): tot.setdefault(c, {})[src] = v
        for c in ('gold', 'upgradeStones', 'gems', 'hellEmber', 'standardKeys', 'goldenKeys'):
            if c in tot: print('    %-14s %s' % (c, '  '.join('%s %d' % (k, v / p.day) for k, v in sorted(tot[c].items(), key=lambda kv: -kv[1]))))
        print('  spent in total:')
        for why, d in sorted(p.sink.items()): print('    %-14s %s' % (why, '  '.join('%s %d' % (c, v) for c, v in d.items())))
    if a.table:
        print('  day stage power/ladder  tree relics heroes  wallet')
        for c in last[1][::a.table]: print('  %3d  %2d   %5d/%-5d  %3d  %2d  %s   %s' % (c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7]))
    if a.curve: json.dump(last[1], open(a.curve, 'w'))


if __name__ == '__main__':
    main()
