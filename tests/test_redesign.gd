extends SceneTree
## Phase 1 of the redesign of 2026-12-21 (docs/ai_specs/10_redesign.md, PLAN Task 19.1): ranks on heroes, enemies and gear; the six removed
## enemies; the 20-item gear set and its fixed merge chain; the two chests (odds, pity); the save reset; no IAP.
##   godot --headless --path . -s tests/test_redesign.gd        (prints REDESIGNTEST pass=N fail=M)
const KEPT: Dictionary = {"enemy_gargoyle": "B", "enemy_kobold_mage": "B", "enemy_spearman": "B", "enemy_skullbeak": "B", "enemy_lantern_warlock": "B", "enemy_eclipse_cantor": "B", "enemy_eclipsed_knight": "B", "enemy_sunpiercer": "B", "enemy_bloodmail": "B", "enemy_malvok": "A", "enemy_vaelor": "A", "enemy_veyrath": "S", "enemy_azkarn": "S", "enemy_syzareth": "SS"}
const REMOVED: Array[String] = ["enemy_hollow_footman", "enemy_plague_acolyte", "enemy_crypt_hound", "enemy_iron_flagellant", "enemy_choir_inquisitor", "enemy_cathedral_warden"]
const VEYRATH_STAGES: Array[String] = ["1:10", "2:5", "3:5"]
const RANKS: Array[String] = ["R", "SR", "S", "SS", "SSS"]
const SLOTS: Array[String] = ["WEAPON", "ARMOR", "RING", "TALISMAN"]
const ALD: String = "hero_aldric_veyr"
const HELL: String = "hero_hellfire_samurai"

var ok: int = 0
var bad: int = 0
var sm: Node
var im: Node
var dm: Node


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _wait(n: int) -> void:
	for i: int in range(n): await process_frame


func _initialize() -> void:
	await _wait(2)
	sm = root.get_node("SaveManager"); im = root.get_node("InventoryManager"); dm = root.get_node("DataManager")
	sm.save_path = "user://test_redesign_tmp.dat"
	sm.reset_save()
	test_ranks_ui()
	test_heroes()
	test_enemies()
	test_stages()
	test_gear_data()
	test_merge()
	test_old_gear()
	test_chests()
	test_pity()
	test_save_reset()
	await test_no_iap()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_redesign_tmp.dat"))
	print("REDESIGNTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_ranks_ui() -> void:
	chk("hero and enemy ranks: B blue, A orange, S gold, SS (the last boss) its own colour", RankStyle.UNIT.size() == 4 and not [RankStyle.unit_color("B"), RankStyle.unit_color("A"), RankStyle.unit_color("S")].has(RankStyle.unit_color("SS")) and RankStyle.unit_color("B") != RankStyle.unit_color("A") and RankStyle.unit_color("A") != RankStyle.unit_color("S") and RankStyle.unit_color("B").b > RankStyle.unit_color("B").r and RankStyle.unit_color("A").r > RankStyle.unit_color("A").b)
	chk("gear ranks: five different colours, R white-ish, SSS red", RankStyle.GEAR.size() == 5 and RankStyle.GEAR.values().size() == 5 and RankStyle.gear_color("R").get_luminance() > 0.7 and RankStyle.gear_color("SSS").r > 0.9 and RankStyle.gear_color("SSS").g < 0.3)
	var colours: Dictionary = {}
	for r: String in RANKS: colours[RankStyle.gear_color(r)] = true
	chk("no two gear ranks share a colour", colours.size() == 5)
	var badge: PanelContainer = RankStyle.badge("SSS", true, 40.0)
	chk("a badge holds the rank's letters, SSS wider than B", (badge.get_child(0) as Label).text == "SSS" and badge.custom_minimum_size.x > RankStyle.badge("B", false, 40.0).custom_minimum_size.x)
	chk("gear order R < SR < S < SS < SSS", RankStyle.gear_index("R") == 0 and RankStyle.gear_index("SSS") == 4 and RankStyle.gear_index("B") == -1)
	for r: String in RANKS + ["EMPTY"]:
		chk("a cell tone exists for %s" % r, HomeChrome.CELL_TONES.has(r))


func test_heroes() -> void:
	var ald: Dictionary = dm.call("get_hero", ALD)
	var hell: Dictionary = dm.call("get_hero", HELL)
	chk("Aldric is rank B and free", str(ald["rank"]) == "B" and str(ald["unlockType"]) == "FREE")
	chk("the samurai is rank A, bought with Gems (a TEMPORARY price)", str(hell["rank"]) == "A" and str(hell["unlockType"]) == "GEMS" and int(hell["unlockCost"]) > 0)
	chk("Aldric comes first in the hero list", str((dm.call("get_all_heroes") as Array)[0]["id"]) == ALD)
	var alt: Dictionary = dm.call("get_hero", "hero_althea_cineris")
	chk("Althea is rank S, bought with more Gems than the samurai, and took the coming-soon place", str(alt["rank"]) == "S" and str(alt["unlockType"]) == "GEMS" and int(alt["unlockCost"]) > int(hell["unlockCost"]) and (dm.call("get_coming_soon_heroes") as Array).is_empty())
	var data: Dictionary = sm.data
	chk("a new save: Aldric is the only unlocked and the selected hero", str(data["roster"]["selectedHeroId"]) == ALD and (data["roster"]["unlockedHeroes"] as Array) == [ALD] and (data["roster"]["worn"] as Dictionary).values() == ["", "", "", ""])
	var stm: Node = root.get_node("SkillTreeManager")
	for hid: Variant in dm.call("get_skill_tree_hero_ids"):   # the start of the game: the first skill of the first 3 branches, left to right, open and equipped; Aldric has the whole second branch, the one of Tempo Ram
		var tree: Dictionary = dm.call("get_skill_tree", str(hid))
		var want: Array[String] = []
		for col: int in range(3):
			for n: Variant in tree["nodes"]:
				var at: Array = (n as Dictionary)["pos"]
				if (int(at[0]) == 1 and int(at[1]) == col) if str(hid) == ALD else (int(at[0]) == col and int(at[1]) == 0): want.append(str((n as Dictionary)["skillId"]))
		chk("a new save: %s starts with 3 skills, open and equipped" % hid, want.size() == 3 and stm.call("get_unlocked_skill_ids", hid) == want and stm.call("get_loadout", hid) == want)
	chk("no hero sells for IAP any more", not ald.has("iapProductId") and not hell.has("iapProductId"))


func test_enemies() -> void:
	for id: String in KEPT:
		var e: Dictionary = dm.call("get_enemy", id)
		chk("%s exists with rank %s" % [id, KEPT[id]], not e.is_empty() and str(e.get("rank", "")) == str(KEPT[id]))
	for id: String in REMOVED:
		chk("%s is gone from enemies.json" % id, (dm.call("get_enemy", id) as Dictionary).is_empty())
		chk("%s has no sprites left" % id, not DirAccess.dir_exists_absolute("res://assets/sprites/units/%s" % id))
	var left: Array[String] = []
	for f: String in ["audio", "enemies", "equipment", "expedition", "heroes", "karma_fx", "lootboxes", "mechanics", "modes", "quests", "relics", "skill_tree", "skills", "stages"]:
		var text: String = FileAccess.get_file_as_string("res://data/%s.json" % f)
		for id: String in REMOVED:
			if text.contains(id): left.append("%s in %s" % [id, f])
	chk("none of the six is named in any data file (%s)" % ", ".join(left), left.is_empty())


func test_stages() -> void:
	var veyrath_nodes: Array[String] = []
	var stages: Array[Dictionary] = dm.call("get_all_stages")
	chk("30 stages: the 20 of the redesign, then chapters 4 and 5", stages.size() == 30)
	for st: Dictionary in stages:
		var key: String = "%d:%d" % [int(st["chapter"]), int(st["stage"])]
		var battles: Array = (st["nodes"] as Array).filter(func(n: Variant) -> bool: return str((n as Dictionary).get("type", "")) == "BATTLE")
		var last: Dictionary = battles[battles.size() - 1] as Dictionary
		for n: Variant in battles:
			var nd: Dictionary = n as Dictionary
			var pool: Array = nd.get("enemyPool", [nd.get("enemyId", "")]) as Array
			var ranks: Dictionary = {}
			for eid: Variant in pool:
				ranks[str(KEPT.get(str(eid), "?"))] = true
			var role: String = str(nd["role"])
			if nd == last:
				if VEYRATH_STAGES.has(key):
					chk("%s ends with Veyrath" % key, str(nd["enemyId"]) == "enemy_veyrath")
					veyrath_nodes.append(key)
				elif key == "5:5":
					chk("5:5 ends with Syzareth, the last boss", role == "BOSS" and pool == ["enemy_syzareth"])
				elif key == "4:5":
					chk("4:5 ends with Azkarn", role == "BOSS" and pool == ["enemy_azkarn"])
				else:
					chk("%s ends with a stronger A elite (Malvok or Vaelor)" % key, role == "BOSS" and pool == ["enemy_malvok", "enemy_vaelor"])
			elif role == "ELITE":
				chk("%s elite node draws Malvok or Vaelor" % key, pool == ["enemy_malvok", "enemy_vaelor"])
			else:
				chk("%s normal node draws B enemies: the six up to 3-5, three after, or the lead of chapter 4 or 5 alone" % key, ranks.keys() == ["B"] and (pool.size() == (6 if int(st["chapter"]) <= 3 else 3) or (int(st["chapter"]) == 4 and pool == ["enemy_eclipse_cantor"]) or (int(st["chapter"]) == 5 and pool == ["enemy_eclipsed_knight", "enemy_sunpiercer", "enemy_bloodmail"])))
		var mid: float = 0.0
		for n2: Variant in battles:
			if str((n2 as Dictionary)["role"]) == "ELITE": mid = float((n2 as Dictionary)["statScale"])
		if not VEYRATH_STAGES.has(key):
			chk("%s: the final A elite is stronger than the mid elite" % key, float(last["statScale"]) > mid)
		for w: Variant in st.get("waves", []):
			chk("%s: the legacy wave list names only kept enemies (%s)" % [key, str(w)], KEPT.has(str(w)))
		for tid: Variant in (st["rewards"] as Dictionary).get("dropPool", []):
			var r: String = str((dm.call("get_equipment", str(tid)) as Dictionary).get("rank", ""))
			chk("%s: drop %s is R or SR (chests give the rest)" % [key, str(tid)], r == "R" or r == "SR")
	chk("Veyrath ends 1-10, 2-5 and 3-5 only", veyrath_nodes == VEYRATH_STAGES)
	var modes_text: String = FileAccess.get_file_as_string("res://data/modes.json")
	var found: Dictionary = {}
	var rx := RegEx.new()
	rx.compile("enemy_[a-z_]+")
	for m: RegExMatch in rx.search_all(modes_text):
		found[m.get_string()] = true
	chk("the mode pools name only the six kept enemies (%s)" % ", ".join(found.keys()), found.keys().all(func(k: Variant) -> bool: return KEPT.has(str(k))))
	chk("every kept enemy is in some mode", KEPT.keys().all(func(k: Variant) -> bool: return found.has(str(k))))


func test_gear_data() -> void:
	var all: Array[Dictionary] = dm.call("get_all_equipment")
	chk("80 items", all.size() == 80)
	var by_key: Dictionary = {}
	var kinds: Dictionary = {}
	var names: Dictionary = {}
	for e: Dictionary in all:
		by_key["%s|%s" % [e["kind"], e["rank"]]] = e
		kinds[str(e["kind"])] = str(e["slot"])
		names[str(e["name"])] = true
	chk("16 kinds, each in five ranks, each with its own name", kinds.size() == 16 and by_key.size() == 80 and names.size() == 16)
	for slot: String in SLOTS:
		chk("%s has four kinds" % slot, kinds.values().count(slot) == 4)
	for kind: String in kinds:
		chk("%s has its picture" % kind, ResourceLoader.exists("res://assets/sprites/items/eq_%s.png" % kind))
		var prev: Dictionary = {}
		for i: int in range(RANKS.size()):
			var e: Dictionary = by_key["%s|%s" % [kind, RANKS[i]]] as Dictionary
			var want: String = str((by_key["%s|%s" % [kind, RANKS[i + 1]]] as Dictionary)["id"]) if i + 1 < RANKS.size() else ""
			var grows: bool = (e["passives"] as Dictionary).is_empty() == (i == 0)
			for k: String in (prev.get("baseStats", {}) as Dictionary): grows = grows and float(e["baseStats"][k]) > float(prev["baseStats"][k])
			for k: String in (prev.get("passives", {}) as Dictionary): grows = grows and float((e["passives"] as Dictionary).get(k, 0.0)) >= float(prev["passives"][k])
			chk("%s %s: becomes %s, and is stronger than the rank below" % [RANKS[i], kind, want if not want.is_empty() else "nothing"], str(e["mergesInto"]) == want and im.call("merge_target", str(e["id"])) == want and grows)
			prev = e
	var sword: Dictionary = im.call("add_equipment_instance", "eq_sword_r", 1, false)
	chk("an instance is {instanceId, templateId, level}", sword.size() == 3 and sword["templateId"] == "eq_sword_r" and int(sword["level"]) == 1 and im.call("rank_of", sword) == "R")
	var ss: Dictionary = im.call("add_equipment_instance", "eq_sword_ss", 1, false)
	var sss: Dictionary = im.call("add_equipment_instance", "eq_sword_sss", 1, false)
	var s_r: float = float((im.call("compute_item_stats", sword) as Dictionary)["stats"]["attack"])
	chk("SS is 2.0 x R and SSS 2.5 x R at level 1", is_equal_approx(float((im.call("compute_item_stats", ss) as Dictionary)["stats"]["attack"]), s_r * 2.0) and is_equal_approx(float((im.call("compute_item_stats", sss) as Dictionary)["stats"]["attack"]), s_r * 2.5))
	chk("CombatFormula and InventoryManager agree on an item's stats", (CombatFormula.compute_equipment_bonus(ss, dm.call("get_equipment", "eq_sword_ss")) as Dictionary) == im.call("compute_item_stats", ss))
	var seen: Dictionary = {}
	for _i: int in range(600): seen[str(im.call("_pick_template_for_rank", "SR"))] = true
	chk("a chest's SR draw can be any of the 16 SR items", seen.size() == 16)
	sm.data["inventory"] = []


func _add(tid: String, level: int = 1) -> String:
	return str((im.call("add_equipment_instance", tid, level, false) as Dictionary)["instanceId"])


func test_merge() -> void:
	sm.data["inventory"] = []
	var a: String = _add("eq_sword_r", 5)
	var b: String = _add("eq_katana_r", 1)
	var c: String = _add("eq_katana_r", 2)
	var up: String = _add("eq_sword_sr")
	var ring: String = _add("eq_ruby_ring_r")
	chk("two items cannot merge", not im.call("can_merge_items", [a, b] as Array[String]))
	chk("another rank or another slot cannot join", not im.call("can_merge_items", [a, b, up] as Array[String]) and not im.call("can_merge_items", [a, b, ring] as Array[String]))
	chk("the same copy three times cannot merge", not im.call("can_merge_items", [a, a, a] as Array[String]))
	chk("three of one slot and rank can merge, whatever their kind", im.call("can_merge_items", [a, b, c] as Array[String]))
	var groups: Array[Dictionary] = GearInfo.merge_groups()
	chk("one group is offered: the R weapons", groups.size() == 1 and str(groups[0]["key"]) == "WEAPON|R" and (groups[0]["items"] as Array).size() == 3)
	im.call("equip_item", a)
	var res: Dictionary = im.call("merge_items", [b, a, c] as Array[String], a)
	var item: Dictionary = res.get("item", {}) as Dictionary
	chk("the sword is kept: one SR sword at level 1", bool(res.get("merged", false)) and str(item["templateId"]) == "eq_sword_sr" and int(item["level"]) == 1)
	chk("the three are spent and the worn one comes off", (im.call("get_inventory") as Array).size() == 3 and str((im.call("get_equipped_map") as Dictionary)["WEAPON"]).is_empty())
	var again: Array[String] = [_add("eq_cloak_s"), _add("eq_plate_s"), _add("eq_plate_s")]
	chk("a kept item that is not among the three: the first one's kind", str((im.call("merge_items", again, ring) as Dictionary)["item"]["templateId"]) == "eq_cloak_ss")
	var top: Array[String] = [_add("eq_sword_sss"), _add("eq_sword_sss"), _add("eq_katana_sss")]
	chk("SSS has nothing to merge into", im.call("merge_target", "eq_sword_sss") == "" and not im.call("can_merge_items", top) and not bool((im.call("merge_items", top) as Dictionary).get("merged", false)) and GearInfo.merge_groups().is_empty())
	sm.data["inventory"] = []


## A save from before the 16 kinds: its items become new ones of the same slot and rank; level, instance and wearer stay.
func test_old_gear() -> void:
	var ranks: Dictionary = {"eq_iron_katana": "WEAPON|R", "eq_crimson_reaper": "WEAPON|SS", "eq_penitent_shroud": "ARMOR|SR", "eq_dying_sun_band": "RING|SSS", "eq_void_bell": "TALISMAN|S"}
	chk("20 old items, each to an item that exists", SaveMigration.OLD_GEAR.size() == 20 and SaveMigration.OLD_GEAR.values().all(func(t: Variant) -> bool: return not (dm.call("get_equipment", str(t)) as Dictionary).is_empty()))
	for old: String in ranks:
		var t: Dictionary = dm.call("get_equipment", str(SaveMigration.OLD_GEAR[old]))
		chk("%s keeps its slot and rank" % old, "%s|%s" % [t["slot"], t["rank"]] == ranks[old])
	sm.reset_save()
	sm.data["inventory"] = [{"instanceId": "old_1", "templateId": "eq_iron_katana", "level": 7}]
	sm.data["inventory"] += [{"instanceId": "ring_r", "templateId": "eq_ruby_ring_r", "level": 9}, {"instanceId": "ring_s", "templateId": "eq_ruby_ring_s", "level": 1}, {"instanceId": "best", "templateId": "eq_sword_sss", "level": 30}]
	sm.data["roster"]["equipped"] = {ALD: {"WEAPON": "old_1"}, "hero_hellfire_samurai": {"WEAPON": "best", "RING": "ring_r"}, "hero_valeria_veyr": {"RING": "ring_s"}, "hero_gone": {"ARMOR": "x"}}   # until 2026-12-24: a map per hero
	sm.data["relics"] = {"owned": {"rl_broken_bell": 1, "rl_soul_mirror": 1}, "equipped": {"hero_hellfire_samurai": ["rl_soul_mirror", "rl_broken_bell", ""], ALD: ["rl_broken_bell", "", ""]}}
	sm.save_game()
	sm.load_game()
	var it: Dictionary = im.call("get_item_instance", "old_1")
	chk("an old save loads with the new item at its level, still worn", str(it.get("templateId", "")) == "eq_katana_r" and int(it.get("level", 0)) == 7 and str((im.call("get_equipped_map") as Dictionary)["WEAPON"]) == "old_1")
	var map: Dictionary = im.call("get_equipped_map")
	chk("one set for all: the active hero's gear stays, a slot he left free takes the best the others wore", str(map["WEAPON"]) == "old_1" and str(map["RING"]) == "ring_s" and str(map["ARMOR"]).is_empty() and not (sm.data["roster"] as Dictionary).has("equipped"))
	chk("the Relics likewise, no Relic twice", (sm.data["relics"]["worn"] as Array)[0] == "rl_broken_bell" and not "rl_broken_bell" in (sm.data["relics"]["worn"] as Array).slice(1) and not (sm.data["relics"] as Dictionary).has("equipped"))
	sm.reset_save()


func test_chests() -> void:
	var a_box: Dictionary = dm.call("get_lootbox", "box_standard")
	var s_box: Dictionary = dm.call("get_lootbox", "box_golden")
	chk("the A chest odds are R 80, SR 19.2, S 0.7, SS 0.1, no SSS, no pity", _same_odds(a_box["dropWeights"] as Dictionary, {"R": 80.0, "SR": 19.2, "S": 0.7, "SS": 0.1}) and (a_box["pityConfig"] as Dictionary).is_empty())
	chk("the S chest odds are SSS 3, SS 5, S 8, SR 54, R 30; SSS on the 50th pull", _same_odds(s_box["dropWeights"] as Dictionary, {"SSS": 3.0, "SS": 5.0, "S": 8.0, "SR": 54.0, "R": 30.0}) and str(s_box["pityConfig"]["guaranteedRank"]) == "SSS" and int(s_box["pityConfig"]["maxPulls"]) == 50)
	var wa: Dictionary = a_box["dropWeights"] as Dictionary
	chk("A chest by fixed rolls: 0 > R, 0.79 > R, 0.81 > SR, 0.995 > S, 0.9995 > SS", im.call("roll_rank", wa, 0.0) == "R" and im.call("roll_rank", wa, 0.79) == "R" and im.call("roll_rank", wa, 0.81) == "SR" and im.call("roll_rank", wa, 0.995) == "S" and im.call("roll_rank", wa, 0.9995) == "SS")
	var ws: Dictionary = s_box["dropWeights"] as Dictionary
	chk("S chest by fixed rolls: 0.1 > R, 0.5 > SR, 0.9 > S, 0.95 > SS, 0.99 > SSS", im.call("roll_rank", ws, 0.1) == "R" and im.call("roll_rank", ws, 0.5) == "SR" and im.call("roll_rank", ws, 0.9) == "S" and im.call("roll_rank", ws, 0.95) == "SS" and im.call("roll_rank", ws, 0.99) == "SSS")
	seed(20261221)
	for pair: Array in [[wa, 20000], [ws, 20000]]:
		var counts: Dictionary = {}
		for i: int in range(int(pair[1])):
			var r: String = str(im.call("roll_rank", pair[0]))
			counts[r] = int(counts.get(r, 0)) + 1
		var fine: bool = true
		for r: String in (pair[0] as Dictionary):
			var want: float = float((pair[0] as Dictionary)[r]) / 100.0
			var got: float = float(counts.get(r, 0)) / float(pair[1])
			fine = fine and absf(got - want) < maxf(0.006, want * 0.2)
		chk("20000 random rolls match the table within noise %s" % str(counts), fine and not (pair[0] == wa and counts.has("SSS")))
	sm.data["currencies"]["standardKeys"] = 3; sm.data["currencies"]["goldenKeys"] = 0; sm.data["currencies"]["gems"] = 0; sm.data["currencies"]["gold"] = 0
	sm.data["inventory"] = []
	chk("an S chest cannot be opened without a special key or Gems", not bool((im.call("open_lootbox", "box_golden", "PRIMARY") as Dictionary)["opened"]) and not bool((im.call("open_lootbox", "box_golden", "FALLBACK") as Dictionary)["opened"]))
	var r1: Dictionary = im.call("open_lootbox", "box_standard", "PRIMARY", -1, 0.0)
	chk("an A chest opened with a key gives an R item of a random slot; the key is spent", bool(r1["opened"]) and str(r1["rank"]) == "R" and im.call("rank_of", r1["item"]) == "R" and int(sm.call("get_currency", "standardKeys")) == 2 and (im.call("get_inventory") as Array).size() == 1)
	var slots: Dictionary = {}
	for i: int in range(60):
		sm.data["currencies"]["standardKeys"] = 1
		var r: Dictionary = im.call("open_lootbox", "box_standard", "PRIMARY", -1, 0.9995)   # SS
		slots[str(dm.call("get_equipment", str(r["item"]["templateId"]))["slot"])] = true
		if i < 2:
			chk("a fixed SS roll is an SS item", str(r["rank"]) == "SS" and im.call("rank_of", r["item"]) == "SS")
	chk("the four slots all come up", slots.size() == 4)
	chk("the A chest never counts pity", int(im.call("get_pity_count", "box_standard")) == 0)
	sm.data["inventory"] = []


func _same_odds(got: Dictionary, want: Dictionary) -> bool:
	if got.size() != want.size():
		return false
	for k: Variant in want:
		if not got.has(k) or not is_equal_approx(float(got[k]), float(want[k])):
			return false
	return true


func test_pity() -> void:
	sm.data["currencies"]["goldenKeys"] = 200
	sm.data["pityCounters"] = {"box_standard": 0, "box_golden": 0}
	var ranks: Array[String] = []
	for i: int in range(49):
		var r: Dictionary = im.call("open_lootbox", "box_golden", "PRIMARY", -1, 0.1)   # an R every time
		ranks.append(str(r["rank"]))
		if i in [0, 48]:
			chk("pull %d is not pity" % (i + 1), not bool(r["wasPity"]))
	chk("49 plain pulls: the count stands at 49 and no SSS came", int(im.call("get_pity_count", "box_golden")) == 49 and not ranks.has("SSS"))
	var fifty: Dictionary = im.call("open_lootbox", "box_golden", "PRIMARY", -1, 0.1)
	chk("the 50th pull is an SSS by pity and the count resets", str(fifty["rank"]) == "SSS" and bool(fifty["wasPity"]) and int(fifty["pityAfter"]) == 0 and int(im.call("get_pity_count", "box_golden")) == 0 and im.call("rank_of", fifty["item"]) == "SSS")
	for i: int in range(10):
		im.call("open_lootbox", "box_golden", "PRIMARY", -1, 0.1)
	var lucky: Dictionary = im.call("open_lootbox", "box_golden", "PRIMARY", -1, 0.99)
	chk("an SSS drawn by luck (pull 11) resets the count to 0, not by pity", str(lucky["rank"]) == "SSS" and not bool(lucky["wasPity"]) and int(im.call("get_pity_count", "box_golden")) == 0)
	for i: int in range(25):
		im.call("open_lootbox", "box_golden", "PRIMARY", -1, 0.9)   # S items do not reset it
	chk("an S draw does not reset the count", int(im.call("get_pity_count", "box_golden")) == 25)
	sm.data["inventory"] = []


func test_save_reset() -> void:
	sm.data["currencies"]["gold"] = 99999
	sm.data["schemaVersion"] = 1   # the save of the old game
	sm.save_game()
	chk("the current schema is 2", int(((sm.get_script() as Script).get_script_constant_map())["SCHEMA_VERSION"]) == 2)
	var loaded: bool = sm.load_game()
	chk("an old save is not migrated: it is replaced by a fresh one", not loaded and int(sm.call("get_currency", "gold")) == int(Economy.start_wallet()["gold"]) and int(sm.data["schemaVersion"]) == 2 and str(sm.data["roster"]["selectedHeroId"]) == ALD)
	sm.data["currencies"]["gold"] = 777
	sm.save_game()
	chk("a save of the current schema loads as it is", sm.load_game() and int(sm.call("get_currency", "gold")) == 777)
	chk("the new save has no IAP fields", not sm.data.has("monetization"))
	sm.reset_save()


func test_no_iap() -> void:
	var mon: Node = root.get_node("MonetizationManager")
	for m: String in ["purchase_iap", "restore_purchases", "has_no_ads", "has_vip_skip_ads", "can_show_interstitial", "try_show_interstitial"]:
		chk("MonetizationManager has no %s" % m, not mon.has_method(m))
	chk("rewarded ads stay", mon.has_method("show_rewarded_ad") and mon.has_method("is_online") and root.get_node("EventBus").has_signal("ad_reward_granted"))
	chk("the iap_purchase_succeeded signal is gone", not root.get_node("EventBus").has_signal("iap_purchase_succeeded"))
	mon.set("mock_ad_delay_sec", 0.01)
	var got: Array[String] = []
	root.get_node("EventBus").connect("ad_reward_granted", func(p: String) -> void: got.append(p))
	mon.call("show_rewarded_ad", "test_placement")
	await create_timer(0.2, true).timeout
	chk("a rewarded ad still pays in the editor mock", got == ["test_placement"])
	var home: MainHome = load("res://scenes/home/MainHome.tscn").instantiate() as MainHome
	root.add_child(home)
	await _wait(10)
	chk("the Home screen has no IAP dialog, no RESTORE PURCHASES and no PACKS button", home.get_node_or_null("IAPModal") == null and home.find_child("RestoreBtn", true, false) == null and home.find_child("IapBtn", true, false) == null)
	home.switch_tab("SHOP")
	await _wait(10)
	var shr: ShopShrine = (home.shop_tab_host.get_child(0) as ShopLootboxTab).shrine
	var shown: Dictionary = {}
	for i: int in 2:
		shown[shr.box_id] = [shr.find_child("RatesBtn", true, false) != null, shr.pity_bar.is_visible_in_tree(), int(shr.pity_bar.max_value)]
		shr.turn(1)
	chk("the Shop shows the A chest and the S chest each with a rates button, the S chest with a 50-pull pity bar", shown.size() == 2 and shown["box_standard"][0] and not shown["box_standard"][1] and shown["box_golden"] == [true, true, 50])
	home.queue_free()
	await _wait(3)
