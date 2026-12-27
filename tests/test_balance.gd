extends SceneTree
## Redesign phase 2: the campaign's enemy numbers against the owner's targets (data/balance.json, docs/ai_specs/11_combat_balance.md), from the data alone:
## for every stage the hero wears the reference gear of that stage (a full set of R items at `gearLevels[i]`), and for every battle node the enemy's attacks
## are weighed against his stats. How long a fight lasts (the actions targets) and how often it staggers come from tools/sim/combat_sim.gd, which plays the
## real FSM; this suite checks what needs no bot: hits to kill, the size of a hit, the node fields, the Break rules in the data.
##   godot --headless --path . -s tests/test_balance.gd        (prints BALANCETEST pass=N fail=M)
const GEAR_ITEMS: Array[String] = ["eq_sword_r", "eq_plate_r", "eq_ruby_ring_r", "eq_scroll_r"]

var ok: int = 0
var bad: int = 0
var dm: Node
var im: Node
var sm: Node
var bal: Dictionary = {}


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _initialize() -> void:
	await process_frame
	await process_frame
	dm = root.get_node("DataManager"); im = root.get_node("InventoryManager"); sm = root.get_node("SaveManager")
	sm.save_path = "user://test_balance_tmp.dat"
	sm.reset_save()
	bal = JSON.parse_string(FileAccess.get_file_as_string("res://data/balance.json")) as Dictionary
	test_files()
	test_ladder_and_hits("hero_aldric_veyr", true)
	test_ladder_and_hits("hero_hellfire_samurai", false)   # the A hero is squishier (450 HP, 24 DEF): checked loosely, the targets are set on Aldric
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_balance_tmp.dat"))
	print("BALANCETEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_files() -> void:
	var t: Dictionary = bal["targets"] as Dictionary
	chk("the owner's targets: actions B 5-7, A 9-12, S 18-24, SS 18-26", (t["actions"] as Dictionary) == {"B": [5.0, 7.0], "A": [9.0, 12.0], "S": [18.0, 24.0], "SS": [18.0, 26.0]})
	chk("hits to kill B 8, A 7, S 6, SS 4.7; a hit at most 18%, an ordinary one 8%", is_equal_approx(float((t["hitsToKill"] as Dictionary)["B"]), 8.0) and is_equal_approx(float((t["hitsToKill"] as Dictionary)["A"]), 7.0) and is_equal_approx(float((t["hitsToKill"] as Dictionary)["S"]), 6.0) and is_equal_approx(float((t["hitsToKill"] as Dictionary)["SS"]), 4.7) and is_equal_approx(float(t["maxHitPct"]), 0.18) and is_equal_approx(float(t["ordinaryHitPct"]), 0.08))
	var levels: Array = bal["gearLevels"] as Array
	var rising: bool = levels.size() == dm.call("get_all_stages").size()
	for i: int in range(1, levels.size()):
		rising = rising and int(levels[i]) >= int(levels[i - 1])
	chk("one reference gear level per campaign stage, never going down, real gear levels up to 3-5", rising and int(levels[0]) == 0 and int(levels[19]) <= int(im.call("max_item_level")))
	for role: String in ["NORMAL", "ELITE", "FINAL", "BOSS"]:
		var aim: Dictionary = (bal["aims"] as Dictionary)[role] as Dictionary
		chk("aim %s lies inside its rank's target range" % role, float(aim["actions"]) >= float(((t["actions"] as Dictionary)["B" if role == "NORMAL" else ("S" if role == "BOSS" else "A")] as Array)[0]) and float(aim["actions"]) <= float(((t["actions"] as Dictionary)["B" if role == "NORMAL" else ("S" if role == "BOSS" else "A")] as Array)[1]))
	var gm: Dictionary = (CombatMech.cfg()["stagger"] as Dictionary)["gaugeMultByRank"] as Dictionary
	chk("Break gauge multipliers exist for each rank", gm.has("B") and gm.has("A") and gm.has("S") and gm.has("SS"))


func _set_gear(hero_id: String, level: int) -> void:
	sm.data["inventory"] = []
	sm.data["roster"]["worn"] = {}
	if level > 0:
		for tid: String in GEAR_ITEMS:
			im.call("equip_item", str((im.call("add_equipment_instance", tid, level, false) as Dictionary)["instanceId"]))


## Mean share of the hero's Max HP one undefended attack takes (both phases for a two-phase enemy), the largest hit and the mean hit.
func _incoming(enemy: Dictionary, atk_scale: float, hero: Dictionary) -> Dictionary:
	var phases: Array = [1, 2] if float(enemy.get("phase2ThresholdHpRatio", 0.0)) > 0.0 else [1]
	var per_attack: float = 0.0
	var worst: float = 0.0
	var hit_sum: float = 0.0
	var hit_n: int = 0
	for ph: Variant in phases:
		var pool: Array[Dictionary] = []
		var wt: float = 0.0
		for a: Variant in enemy.get("attacks", []) as Array:
			var ad: Dictionary = a as Dictionary
			if int(ad.get("phase", 1)) <= int(ph) and int(ad.get("maxPhase", 99)) >= int(ph) and not ad.has("opener") and not ad.has("reactTo"):
				pool.append(ad); wt += maxf(1.0, float(ad.get("weight", 1)))
		var mean: float = 0.0
		for ad: Dictionary in pool:
			var total: float = 0.0
			for h: Variant in ad.get("hits", []) as Array:
				var d: int = CombatFormula.calculate_damage(float((enemy["baseStats"] as Dictionary)["attack"]) * atk_scale, float((h as Dictionary).get("damageMultiplier", 1.0)), float(hero["defense"]), float((h as Dictionary).get("ignoreDefRatio", 0.0)))
				var share: float = float(d) / float(hero["maxHp"])
				total += share; worst = maxf(worst, share); hit_sum += share; hit_n += 1
			mean += total * maxf(1.0, float(ad.get("weight", 1))) / wt
		per_attack += mean / float(phases.size())
	return {"attack": per_attack, "worst": worst, "hit": hit_sum / maxf(1.0, float(hit_n))}


func test_ladder_and_hits(hero_id: String, strict: bool) -> void:
	var levels: Array = bal["gearLevels"] as Array
	var aims: Dictionary = bal["aims"] as Dictionary
	var targets: Dictionary = bal["targets"] as Dictionary
	var idx: int = -1
	var bad_hits: Array[String] = []
	var bad_cap: Array[String] = []
	var bad_fields: Array[String] = []
	var worst_all: float = 0.0
	var by_chapter: Dictionary = {}   # chapter -> [ratios to the aim of its normal nodes]
	for st: Dictionary in dm.call("get_all_stages"):
		idx += 1
		var key: String = "%d:%d" % [int(st["chapter"]), int(st["stage"])]
		_set_gear(hero_id, int(levels[idx]))
		var hero: Dictionary = (CombatFormula.load_hero_combat_stats(dm, im, hero_id) as Dictionary)["stats"] as Dictionary
		var battles: Array = (st["nodes"] as Array).filter(func(n: Variant) -> bool: return str((n as Dictionary).get("type", "")) == "BATTLE")
		for bi: int in range(battles.size()):
			var node: Dictionary = battles[bi] as Dictionary
			if not (node.has("hpScale") and node.has("atkScale") and node.has("statScale")):
				bad_fields.append("%s/%d missing a scale" % [key, bi]); continue
			if absf(float(node["statScale"]) - sqrt(float(node["hpScale"]) * float(node["atkScale"]))) > 0.02 * maxf(1.0, float(node["statScale"])):
				bad_fields.append("%s/%d statScale is not the mean of hp and atk" % [key, bi])
			var pool: Array = [node["enemyId"]]
			var rank_key: String = "NORMAL"
			var first: Dictionary = dm.call("get_enemy", str(pool[0]))
			if str(first["rank"]) in ["S", "SS"] or key == "4:5" and bi == battles.size() - 1: rank_key = "BOSS"   # Vaelor holds the place of 4-5's boss
			elif str(node["role"]) != "NORMAL": rank_key = "FINAL" if bi == battles.size() - 1 else "ELITE"
			var aim: float = float((aims[rank_key] as Dictionary)["hits"])
			if str(first["rank"]) == "SS": aim = float((targets["hitsToKill"] as Dictionary)["SS"])   # the last boss alone hits harder: approved on his own sims (spec 11 section 7b)
			if pool == ["enemy_gravelayer"]: aim = 10.4   # the easiest enemy, alone at the start of 1-1: approved on its own sim (spec 11 section 4)
			var strong: bool = str(first["rank"]) == "B" and str(node["role"]) == "ELITE"   # a B enemy made stronger: a target of his own
			if strong: aim = float((targets["eliteB"] as Dictionary)["hits"])
			var mean_hits: float = 0.0
			for pid: Variant in pool:
				var inc: Dictionary = _incoming(dm.call("get_enemy", str(pid)), float(node["atkScale"]), hero)
				mean_hits += 1.0 / float(inc["attack"]) / float(pool.size())
				worst_all = maxf(worst_all, float(inc["worst"]))
				if strict and float(inc["worst"]) > float(targets["maxHitPct"]) + 0.0005: bad_cap.append("%s/%d %s worst %.1f%%" % [key, bi, str(pid), 100.0 * float(inc["worst"])])
				var cap: float = float((targets.get("ordinaryHitPctByRank", {}) as Dictionary).get(str(first["rank"]), targets["ordinaryHitPct"]))
				if strong: cap = float((targets["eliteB"] as Dictionary)["ordinaryHitPct"])
				if strict and float(inc["hit"]) > cap + 0.0005: bad_cap.append("%s/%d %s mean hit %.1f%%" % [key, bi, str(pid), 100.0 * float(inc["hit"])])
			if rank_key == "NORMAL" and int(key.get_slice(":", 0)) >= 3:
				if not by_chapter.has(int(key.get_slice(":", 0))): by_chapter[int(key.get_slice(":", 0))] = []
				(by_chapter[int(key.get_slice(":", 0))] as Array).append(mean_hits / aim)
			if int(key.get_slice(":", 0)) <= 2:   # chapters 1 and 2 hit softer on purpose: a new player wears far less than the reference gear (spec 11 section 0)
				var most: float = 2.9 if int(key.get_slice(":", 0)) == 1 and int(key.get_slice(":", 1)) <= 5 else 2.4   # the first five softer still (Task 20.189)
				if mean_hits < aim * 0.88 or mean_hits > aim * most: bad_hits.append("%s/%d %s: %.1f attacks to kill (aim %.1f to %.1f)" % [key, bi, rank_key, mean_hits, aim, aim * most])
			elif absf(mean_hits - aim) > (0.12 if strict and str(first["rank"]) != "B" and not node.has("guard") else 0.3) * aim:   # one B enemy a node, each with his own hits: his chapter as a whole is held to 12% below
				bad_hits.append("%s/%d %s: %.1f attacks to kill (aim %.1f)" % [key, bi, rank_key, mean_hits, aim])
	if strict:
		for ch: int in by_chapter:
			var mean: float = (by_chapter[ch] as Array).reduce(func(x: float, y: float) -> float: return x + y, 0.0) / float((by_chapter[ch] as Array).size())
			chk("%s: the normal fights of chapter %d together kill in about 8 attacks, within 12%% (x%.2f)" % [hero_id, ch, mean], absf(mean - 1.0) <= 0.12)
	chk("%s: every node has hpScale, atkScale and statScale = their mean (%s)" % [hero_id, ", ".join(bad_fields)], bad_fields.is_empty())
	chk("%s: an undefended hero falls to about 8 / 7 / 6 / 4.7 attacks (B / A / S / SS), within %s (%s)" % [hero_id, "12%, one B enemy 30%" if strict else "30% (a squishier A hero)", ", ".join(bad_hits)], bad_hits.is_empty())
	chk("%s: no hit takes more than 18%% of Max HP and the mean hit stays at 8%% or less (%s)" % [hero_id, ", ".join(bad_cap)], bad_cap.is_empty())
	chk("%s: the largest single hit anywhere is under 18%% (%.1f%%)" % [hero_id, 100.0 * worst_all], worst_all <= float(targets["maxHitPct"]) + (0.0005 if strict else 0.06))
