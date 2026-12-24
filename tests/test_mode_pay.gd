extends SceneTree
## Phase 3: the modes' payout multiplier (data/economy.json `modeRewards`: goldMult, stonesMult, gemsMult; scenes/modes/ModePay.gd). Gold, Upgrade
## Stones and Gems a mode shows are the ones it pays, scaled once; keys, Hell Ember, Relics and gear are untouched; a missing key (or block) is 1.0.
## Each mode is checked at x2 and x0.5 (and with the block gone): Bounty Hunt, Trial Tower, Boss Rush, Survival Arena, Endless Abyss, Treasure Hunt
## (loot, bag and payout), the Cursed Expedition's mark gems.
##   godot --headless --path . -s tests/test_mode_pay.gd        (prints MODEPAYTEST pass=N fail=M)
var ok: int = 0
var bad: int = 0
var sm: Node
var dm: Node
var mults: Dictionary = {"gold": 1.0, "upgradeStones": 1.0, "gems": 1.0}   # what the test set, to work out the expected amounts apart from ModePay
var last_args: Array = [-1.0, -1.0, -1.0]
var saved_block: Variant = null
var had_block: bool = false


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func cur(key: String) -> int: return int(sm.call("get_currency", key))


## Sets the multipliers (a negative one leaves its key out; all negative removes the block).
func use(g: float, s: float, e: float) -> void:
	var eco: Dictionary = dm.call("get_economy") as Dictionary
	var blk: Dictionary = {}
	if g >= 0.0: blk["goldMult"] = g
	if s >= 0.0: blk["stonesMult"] = s
	if e >= 0.0: blk["gemsMult"] = e
	if blk.is_empty(): eco.erase("modeRewards")
	else: eco["modeRewards"] = blk
	mults = {"gold": g if g >= 0.0 else 1.0, "upgradeStones": s if s >= 0.0 else 1.0, "gems": e if e >= 0.0 else 1.0}
	last_args = [g, s, e]


## A table amount as it should be paid: times the multiplier, rounded, a positive one never below 1.
func ex(key: String, n: float) -> int: return 0 if n <= 0.0 else maxi(1, roundi(n * float(mults[key])))


func fresh_save(ch: int, st: int) -> void:
	sm.reset_save()
	BountyRun._cache_key = ""; TrialRun._cache_week = -100000
	for v: Variant in dm.call("get_all_stages") as Array:
		var s: Dictionary = v as Dictionary
		if int(s["chapter"]) < ch or (int(s["chapter"]) == ch and int(s["stage"]) <= st): sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager"); dm = root.get_node("DataManager")
	sm.save_path = "user://test_mode_pay_tmp.dat"
	GameClock.tz_override = 420
	var eco: Dictionary = dm.call("get_economy") as Dictionary
	had_block = eco.has("modeRewards"); saved_block = (eco["modeRewards"] as Dictionary).duplicate() if had_block else null
	test_unit()
	chk("economy.json carries modeRewards with its three multipliers (gold, stones, gems)", had_block and (saved_block as Dictionary).has("goldMult") and (saved_block as Dictionary).has("stonesMult") and (saved_block as Dictionary).has("gemsMult"))
	for m: Array in [[2.0, 2.0, 2.0], [0.5, 0.5, 0.5], [0.5, 0.1, 0.4], [-1.0, -1.0, -1.0]]:
		use(float(m[0]), float(m[1]), float(m[2]))
		var tag: String = "x%s/%s/%s" % [m[0], m[1], m[2]] if float(m[0]) >= 0.0 else "no block"
		test_bounty(tag); test_trial(tag); test_bossrush(tag); test_survival(tag); test_abyss(tag); test_treasure(tag); test_merchant(tag); test_cursed(tag)
	var eco2: Dictionary = dm.call("get_economy") as Dictionary
	if had_block: eco2["modeRewards"] = saved_block
	else: eco2.erase("modeRewards")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_mode_pay_tmp.dat"))
	print("MODEPAYTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_unit() -> void:
	use(2.0, 0.5, 0.25)
	var src: Dictionary = {"gold": 10, "upgradeStones": 6, "gems": 8, "goldenKeys": 1, "standardKeys": 2, "hellEmber": 4, "relic": true, "gear": "eq_x", "floor": 5}
	var out: Dictionary = ModePay.scale(src)
	chk("gold, stones and gems are scaled (x2, x0.5, x0.25)", int(out["gold"]) == 20 and int(out["upgradeStones"]) == 3 and int(out["gems"]) == 2)
	chk("keys, Hell Ember, Relic, gear and the rest are untouched", int(out["goldenKeys"]) == 1 and int(out["standardKeys"]) == 2 and int(out["hellEmber"]) == 4 and bool(out["relic"]) and str(out["gear"]) == "eq_x" and int(out["floor"]) == 5)
	chk("the reward given is not changed (a copy comes back)", int(src["gold"]) == 10 and int(src["gems"]) == 8)
	chk("a positive amount never falls below 1; zero stays zero", ModePay.amount("gems", 1.0) == 1 and ModePay.amount("upgradeStones", 0.4) == 1 and ModePay.amount("gold", 0.0) == 0 and int(ModePay.scale({"gems": 0})["gems"]) == 0)
	chk("amount() reads the same numbers: mult per currency, 1.0 for any other", is_equal_approx(ModePay.mult("gold"), 2.0) and is_equal_approx(ModePay.mult("upgradeStones"), 0.5) and is_equal_approx(ModePay.mult("gems"), 0.25) and is_equal_approx(ModePay.mult("standardKeys"), 1.0))
	use(2.0, -1.0, -1.0)
	chk("a key the block does not have is 1.0 (only goldMult set)", ModePay.amount("gold", 10.0) == 20 and ModePay.amount("upgradeStones", 7.0) == 7 and ModePay.amount("gems", 9.0) == 9)
	use(-1.0, -1.0, -1.0)
	chk("no block at all: every reward as it was", int(ModePay.scale(src)["gold"]) == 10 and int(ModePay.scale(src)["upgradeStones"]) == 6 and int(ModePay.scale(src)["gems"]) == 8)


# ------------------------------------------------------------------ Bounty Hunt

func test_bounty(tag: String) -> void:
	fresh_save(1, 10)
	var rw: Dictionary = BountyRun.level()["rewards"] as Dictionary
	var tiers: Array = BountyRun.cfg()["tiers"] as Array
	var g0: int = cur("gold"); var s0: int = cur("upgradeStones"); var e0: int = cur("gems"); var k0: int = cur("goldenKeys")
	var good: bool = true; var sums: Dictionary = {"gold": 0, "upgradeStones": 0, "gems": 0}
	var last: Dictionary = {}
	for i: int in 3:
		var t: Dictionary = tiers[i] as Dictionary
		var m: float = float(t["rewardMult"])
		var shown: Dictionary = BountyRun.bounty(i)["reward"] as Dictionary
		if int(shown["gold"]) != ex("gold", float(roundi(float(rw["gold"]) * m / 10.0) * 10)) or int(shown["upgradeStones"]) != ex("upgradeStones", float(roundi(float(rw["upgradeStones"]) * m))) or int(shown.get("gems", 0)) != ex("gems", float(t.get("gems", 0))): good = false
		last = BountyRun.on_clear(i)
		for k: String in sums: sums[k] = int(sums[k]) + int(shown.get(k, 0))
	var all_clear: Dictionary = BountyRun.cfg()["allClear"] as Dictionary
	var bonus: Dictionary = last["bonus"] as Dictionary
	chk("%s Bounty: each poster shows the table's amount times the multiplier" % tag, good)
	chk("%s Bounty: the all-three bonus gems are scaled, its Golden Key is not (and what the card shows is it)" % tag, int(bonus["gems"]) == ex("gems", float(all_clear["gems"])) and int(bonus["goldenKeys"]) == int(all_clear["goldenKeys"]) and bonus == BountyRun.all_clear())
	chk("%s Bounty: the wallet grew by what was shown, once" % tag, cur("gold") - g0 == int(sums["gold"]) and cur("upgradeStones") - s0 == int(sums["upgradeStones"]) and cur("gems") - e0 == int(sums["gems"]) + int(bonus["gems"]) and cur("goldenKeys") - k0 == int(all_clear["goldenKeys"]))


# ------------------------------------------------------------------ Trial Tower

func test_trial(tag: String) -> void:
	fresh_save(1, 10)
	var rw: Dictionary = TrialRun.cfg()["rewards"] as Dictionary
	var g0: int = cur("gold"); var s0: int = cur("upgradeStones"); var e0: int = cur("gems"); var k0: int = cur("goldenKeys")
	var good: bool = true; var paid_ok: bool = true; var sums: Dictionary = {"gold": 0, "upgradeStones": 0, "gems": 0, "goldenKeys": 0}
	for f: int in range(1, 11):
		var shown: Dictionary = TrialRun.reward(f)
		var gems_n: float = float((rw["gems"] as Dictionary).get(str(f), 0))
		if int(shown["gold"]) != ex("gold", float((rw["gold"] as Array)[f - 1])) or int(shown["upgradeStones"]) != ex("upgradeStones", float((rw["upgradeStones"] as Array)[f - 1])) or int(shown.get("gems", 0)) != ex("gems", gems_n): good = false
		TrialRun.begin(f)
		var res: Dictionary = TrialRun.on_clear(f)["reward"] as Dictionary
		for k: String in sums: sums[k] = int(sums[k]) + int(shown.get(k, 0)); paid_ok = paid_ok and int(res.get(k, 0)) == int(shown.get(k, 0))
	chk("%s Trial: every floor shows the table's gold, stones, gems times the multiplier; Golden Key as it is" % tag, good and int(sums["goldenKeys"]) == int((rw["goldenKeys"] as Dictionary)["10"]))
	chk("%s Trial: the claim reports and pays what the floor showed" % tag, paid_ok and cur("gold") - g0 == int(sums["gold"]) and cur("upgradeStones") - s0 == int(sums["upgradeStones"]) and cur("gems") - e0 == int(sums["gems"]) and cur("goldenKeys") - k0 == int(sums["goldenKeys"]))
	var g1: int = cur("gold")
	TrialRun.begin(1)
	var rep: Dictionary = TrialRun.on_clear(1)["reward"] as Dictionary
	var want: int = roundi(float(TrialRun.reward(1)["gold"]) * float(TrialRun.cfg()["replayGoldPct"]))
	chk("%s Trial: a replay pays its share of the scaled gold (scaled once)" % tag, int(rep["gold"]) == want and cur("gold") - g1 == want)


# ------------------------------------------------------------------ Boss Rush

func test_bossrush(tag: String) -> void:
	fresh_save(2, 5)
	var rw: Dictionary = BountyRun.level()["rewards"] as Dictionary
	var v: Dictionary = BossRushRun.variant_def("NORMAL")
	var shown: Dictionary = BossRushRun.reward("NORMAL")
	var m: float = float(v["rewardMult"])
	chk("%s Boss Rush: the week's reward is the stage's gold and stones x the variant's, and its gems, times the multiplier" % tag, int(shown["gold"]) == ex("gold", float(roundi(float(rw["gold"]) * m / 10.0) * 10)) and int(shown["upgradeStones"]) == ex("upgradeStones", float(roundi(float(rw["upgradeStones"]) * m))) and int(shown["gems"]) == ex("gems", float(v["gems"])))
	var r: BossRushRun = BossRushRun.new("NORMAL")
	var g0: int = cur("gold"); var s0: int = cur("upgradeStones"); var e0: int = cur("gems")
	var shares: int = 0
	var res: Dictionary = {}
	for i: int in r.count():
		shares += int(r.share(i)["gold"]); res = r.on_clear(i)
	chk("%s Boss Rush: the shares add up to the reward shown; a clear pays the pot and gems, no second scaling" % tag, shares == int(shown["gold"]) and cur("gold") - g0 == int(shown["gold"]) and cur("upgradeStones") - s0 == int(shown["upgradeStones"]) and cur("gems") - e0 == int(shown["gems"]) and int((res["paid"] as Dictionary)["gold"]) == int(shown["gold"]))
	var fc: Dictionary = v.get("firstClear", {}) as Dictionary
	v["firstClear"] = {"gems": 30, "gold": 100, "goldenKeys": 2, "relic": true}
	var fr: Dictionary = BossRushRun.first_reward("NORMAL")
	v["firstClear"] = fc
	chk("%s Boss Rush: a first-clear reward with gems and gold is scaled, its key and Relic are not" % tag, int(fr["gems"]) == ex("gems", 30.0) and int(fr["gold"]) == ex("gold", 100.0) and int(fr["goldenKeys"]) == 2 and bool(fr["relic"]))


# ------------------------------------------------------------------ Survival Arena

func test_survival(tag: String) -> void:
	fresh_save(3, 5)
	var r := SurvivalRun.new(5)
	var rw: Dictionary = r.lv["rewards"] as Dictionary
	var good: bool = true; var g0: int = cur("gold"); var s0: int = cur("upgradeStones"); var e0: int = cur("gems"); var k0: int = cur("goldenKeys")
	var sums: Dictionary = {"gold": 0, "upgradeStones": 0, "gems": 0, "goldenKeys": 0}
	for w: int in [5, 10, 15, 20]:
		var m: Dictionary = SurvivalRun.milestone_at(w)
		r.wave = w
		var lc: Dictionary = r.on_clear()
		var wk: Dictionary = lc["weekly"] as Dictionary
		var first: Dictionary = lc["first"] as Dictionary
		var k: float = float(m["rewardMult"])
		if int(wk["gold"]) != ex("gold", float(roundi(float(rw["gold"]) * k / 10.0) * 10)) or int(wk["upgradeStones"]) != ex("upgradeStones", float(roundi(float(rw["upgradeStones"]) * k))) or int(wk["gems"]) != ex("gems", float(m["gems"])): good = false
		if int(first.get("gems", 0)) != ex("gems", float((m["first"] as Dictionary).get("gems", 0))) or int(first.get("goldenKeys", 0)) != int((m["first"] as Dictionary).get("goldenKeys", 0)): good = false
		for key: String in sums: sums[key] = int(sums[key]) + int(wk.get(key, 0)) + int(first.get(key, 0))
	chk("%s Survival: every milestone and first-ever reward is the table's amount times the multiplier; keys as they are" % tag, good)
	chk("%s Survival: the wallet and the run's tally grew by those, once" % tag, cur("gold") - g0 == int(sums["gold"]) and cur("upgradeStones") - s0 == int(sums["upgradeStones"]) and cur("gems") - e0 == int(sums["gems"]) and cur("goldenKeys") - k0 == int(sums["goldenKeys"]) and int((r.bag())["gems"]) == int(sums["gems"]))


# ------------------------------------------------------------------ Endless Abyss

func test_abyss(tag: String) -> void:
	fresh_save(1, 10)
	var c: Dictionary = AbyssRun.cfg()
	var rw: Dictionary = c["rewards"] as Dictionary
	var ab := AbyssRun.new()
	ab.start(5)
	var good: bool = true; var gold: int = 0; var stones: int = 0; var gems: int = 0; var ember: int = 0
	var fc_gems: int = 0; var fc_keys: int = 0
	for f: int in range(1, 16):
		if f > 1: ab.next_floor()
		var role: String = AbyssRun.role_of(f)
		var rm: float = float((rw["roleMult"] as Dictionary)[role])
		var loot: Dictionary = ab.floor_loot(role)
		var rg: float = (float((rw["gold"] as Array)[0]) + float((rw["gold"] as Array)[1]) * float(f)) * rm
		var rs: float = (float((rw["upgradeStones"] as Array)[0]) + float((rw["upgradeStones"] as Array)[1]) * float(f)) * rm
		if int(loot["gold"]) != ex("gold", rg) or int(loot["upgradeStones"]) != ex("upgradeStones", rs) or int(loot["gems"]) != ex("gems", float((rw["gems"] as Dictionary).get(role, 0))) or int(loot["hellEmber"]) != int((rw["hellEmber"] as Dictionary).get(role, 0)): good = false
		var res: Dictionary = ab.on_clear(role)
		gold += int(loot["gold"]); stones += int(loot["upgradeStones"]); gems += int(loot["gems"]); ember += int(loot["hellEmber"])
		for e: Variant in res["firstClear"] as Array:
			var got: Dictionary = e as Dictionary
			var src: Dictionary = {}
			for d: Variant in c["firstClear"] as Array: if int((d as Dictionary)["floor"]) == f: src = d as Dictionary
			if int(got.get("gems", 0)) != ex("gems", float(src.get("gems", 0))) or int(got.get("goldenKeys", 0)) != int(src.get("goldenKeys", 0)): good = false
			fc_gems += int(got.get("gems", 0)); fc_keys += int(got.get("goldenKeys", 0))
	chk("%s Abyss: every floor's loot is the table's amount times the multiplier (Hell Ember untouched); first clears scaled, keys not" % tag, good and fc_gems > 0 and fc_keys == 1)
	var pot: Dictionary = ab.pot()
	chk("%s Abyss: the bag is the sum of the floors, not scaled again" % tag, int(pot["gold"]) == gold and int(pot["upgradeStones"]) == stones and int(pot["gems"]) == gems and int(pot["hellEmber"]) == ember)
	var g0: int = cur("gold"); var s0: int = cur("upgradeStones"); var e0: int = cur("gems"); var h0: int = cur("hellEmber")
	ab.stretch["relics"] = []; ab.banked["relics"] = []   # a random Relic he already owns would turn into Hell Ember
	ab.pay(true)
	chk("%s Abyss: the run's end pays the bag as shown" % tag, cur("gold") - g0 == gold and cur("upgradeStones") - s0 == stones and cur("gems") - e0 == gems and cur("hellEmber") - h0 == ember)


# ------------------------------------------------------------------ Treasure Hunt

func test_treasure(tag: String) -> void:
	fresh_save(1, 10)
	var tr: TreasureRun = TreasureRun.begin(1, 77)   # tier 1: loot x1, no Curses: the unscaled amounts are whole numbers
	var kinds: Array[String] = ["BATTLE", "ELITE", "BOSS", "CHEST", "TRAP_PERFECT"]
	var scaled: Dictionary = {}
	for kd: String in kinds: scaled[kd] = tr.roll_loot(kd, "2:0")
	var scaled_dbl: Dictionary = tr.roll_loot("CHEST", "2:0", 2.0)
	var args: Array = last_args.duplicate()
	use(-1.0, -1.0, -1.0)   # the same rolls without the multiplier
	var raw: Dictionary = {}
	for kd: String in kinds: raw[kd] = tr.roll_loot(kd, "2:0")
	var raw_dbl: Dictionary = tr.roll_loot("CHEST", "2:0", 2.0)
	use(float(args[0]), float(args[1]), float(args[2]))
	var good: bool = true
	for kd: String in kinds:
		var r: Dictionary = raw[kd] as Dictionary; var g: Dictionary = scaled[kd] as Dictionary
		for k: String in ["gold", "upgradeStones", "gems"]:
			if r.has(k) != g.has(k) or (r.has(k) and int(g[k]) != ex(k, float(r[k]))): good = false
		if int(r.get("standardKeys", 0)) != int(g.get("standardKeys", 0)) or r.has("gear") != g.has("gear"): good = false
	chk("%s Treasure: battle, elite, boss, chest and perfect-trap loot are the roll times the multiplier; keys and gear as rolled" % tag, good)
	chk("%s Treasure: a cursed chest's double goes through the multiplier once, its keys doubled plain" % tag, int(scaled_dbl["gold"]) == ex("gold", float(raw_dbl["gold"])) and int(scaled_dbl["upgradeStones"]) == ex("upgradeStones", float(raw_dbl["upgradeStones"])) and int(scaled_dbl.get("standardKeys", 0)) == int(raw_dbl.get("standardKeys", 0)))
	var bag: Dictionary = {"gold": 0, "upgradeStones": 0, "gems": 0, "standardKeys": 0}
	for kd: String in kinds:
		tr.take(scaled[kd] as Dictionary)
		for k: String in bag: bag[k] = int(bag[k]) + int((scaled[kd] as Dictionary).get(k, 0))
	var g0: int = cur("gold"); var s0: int = cur("upgradeStones"); var e0: int = cur("gems"); var k0: int = cur("standardKeys")
	var paid: Dictionary = tr.finish(true)["paid"] as Dictionary
	chk("%s Treasure: the bag is the loot's sum and the boss pays it whole, not scaled again" % tag, int(paid["gold"]) == int(bag["gold"]) and cur("gold") - g0 == int(bag["gold"]) and cur("upgradeStones") - s0 == int(bag["upgradeStones"]) and cur("gems") - e0 == int(bag["gems"]) and cur("standardKeys") - k0 == int(bag["standardKeys"]))
	var tr2: TreasureRun = TreasureRun.begin(1, 78)
	tr2.take({"gold": 301, "upgradeStones": 9})
	chk("%s Treasure: a fall keeps half of the bag as it is (rounded down)" % tag, int(tr2.finish(false)["paid"]["gold"]) == 150)
	TreasureRun.store()["run"] = {}


## The merchant spends the bag's gold, so its prices follow the gold multiplier: the price shown is the price paid, x2 doubles it, no block is the table's price.
func test_merchant(tag: String) -> void:
	fresh_save(1, 10)
	var wares: Array = TreasureRun.cfg()["merchant"] as Array
	var tr: TreasureRun = TreasureRun.begin(3, 91)
	var shown_ok: bool = true; var paid_ok: bool = true; var list: Array[String] = []
	var ov := ExpeditionOverlay.new(); root.add_child(ov)
	for tier: int in [1, 2, 3]:
		tr.run["tier"] = tier
		var loot: float = float(tr.tdef()["loot"])
		var stock: Array[Dictionary] = TreasureEvents.stock(tr)
		for it: Dictionary in stock:
			var base: float = 0.0
			for w: Variant in wares: if str((w as Dictionary)["id"]) == str(it["id"]): base = float((w as Dictionary)["price"])
			var want: int = maxi(1, roundi(base * loot * float(mults["gold"]) / 5.0) * 5)
			if int(it["cost"]) != want: shown_ok = false
			list.append("T%d %s %d" % [tier, str(it["id"]), int(it["cost"])])
		var first: Dictionary = stock[0]
		tr.bag()["gold"] = int(first["cost"]) + 7
		tr.run["done"] = []
		if not TreasureEvents.buy(ov, tr, "4:0", first) or int(tr.bag()["gold"]) != 7: paid_ok = false   # exactly the price shown leaves the bag
		tr.bag()["gold"] = int(first["cost"]) - 1
		if int(first["cost"]) > 1 and TreasureEvents.buy(ov, tr, "4:1", first): paid_ok = false   # one gold short buys nothing
	chk("%s Merchant: every ware's price is the table's times the tier's loot times the gold multiplier, in fives (%s)" % [tag, ", ".join(list)], shown_ok)
	chk("%s Merchant: the price shown is the price paid; one gold short buys nothing" % tag, paid_ok)
	tr.run["tier"] = 1   # loot x1.0: the price is the table's price times the multiplier alone
	var heal: Dictionary = TreasureEvents.stock(tr)[0]
	var data_price: int = int((wares[0] as Dictionary)["price"])
	chk("%s Merchant: tier 1's Healing Draught is the data price times the multiplier (x2 doubles it, no block is the data price)" % tag, int(heal["cost"]) == maxi(1, roundi(float(data_price) * float(mults["gold"]) / 5.0) * 5) and (float(mults["gold"]) != 2.0 or int(heal["cost"]) == data_price * 2) and (float(mults["gold"]) != 1.0 or int(heal["cost"]) == data_price))
	chk("%s Merchant: ModePay.price follows the gold multiplier and never falls below 1" % tag, ModePay.price(120.0) == maxi(1, roundi(120.0 * float(mults["gold"]) / 5.0) * 5) and ModePay.price(0.2) >= 1)
	ov.queue_free()
	TreasureRun.store()["run"] = {}


# ------------------------------------------------------------------ Cursed Expedition

func test_cursed(tag: String) -> void:
	fresh_save(1, 10)
	var s13: Dictionary = dm.call("get_stage", 1, 3)
	var raw: float = float((s13["rewards"] as Dictionary)["firstClearGems"]) * float(CursedRun.cfg()["fullMarkGemsMult"])
	chk("%s Cursed: the mark gems of the first clear with 3 Curses are the stage's first-clear gems times the multiplier" % tag, CursedRun.mark_gems(s13, 3) == ex("gems", raw) and CursedRun.mark_gems(s13, 2) == 0)
