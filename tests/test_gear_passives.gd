extends SceneTree
## Headless tests for the passives of the worn gear of rank S and up (GearPassives, data/equipment.json `signature`): each of the 16 at its event, what the
## status row shows, that the damage written on a skill counts them, and the gear screens' text.
##   godot --headless --path . -s tests/test_gear_passives.gd        (prints GEARPASSTEST pass=N fail=M)
const HERO: String = "hero_hellfire_samurai"
const HIT: Dictionary = {"telegraphCueMs": 300, "impactTimeMs": 700, "damageMultiplier": 0.5, "canParry": true, "canDodge": true}
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
var sm: Node
var im: Node
var acted: Array[String] = []
var landed: Array[int] = [0]   # the damage of every action


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


## A fight in the asked gear (template ids), against a dummy that lasts.
func fresh(gear: Array = []) -> void:
	sm.reset_save()
	for id: Variant in gear: im.call("equip_item", str((im.call("add_equipment_instance", str(id), 1, false) as Dictionary)["instanceId"]))
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_battle(HERO, 1, 1)
	fsm.force_crit_override = 0
	fsm.enemy_max_hp = 100000; fsm.enemy_hp = 100000; fsm.enemy_max_break = 100000; fsm.enemy_break = 0; fsm.enemy_shield = 0; fsm.player_ap = 5
	acted.clear()


func act(skill: String = "") -> int:
	var before: int = fsm.enemy_hp
	fsm.submit_player_action(skill if not skill.is_empty() else str(fsm.hero_data["basicAttackId"]))
	var g: int = 0
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION and g < 200: fsm.step_combat(50); g += 1
	return before - fsm.enemy_hp


## One enemy attack of `n` hits answered with `how` ("PARRY", "DODGE", "" = nothing), then on to the hero's turn.
func enemy_turn(how: String, n: int = 1, early_ms: int = 5) -> void:
	if fsm.current_state == BattleFSM.State.PLAYER_DECISION: fsm.skip_turn()
	var list: Array = []
	for i: int in range(n): list.append((HIT.duplicate() as Dictionary).merged({"telegraphCueMs": 300 + 900 * i, "impactTimeMs": 700 + 900 * i}, true))
	fsm.active_attack = {"id": "atk_test", "hits": list}
	var g: int = 0
	while fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE and g < 400: fsm.step_combat(10); g += 1
	g = 0
	while fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and g < 2000:
		if how != "" and fsm.hit_index < n and fsm._state_elapsed_ms >= 700 + 900 * fsm.hit_index - early_ms: fsm.submit_defense_tap(how)
		else: fsm.step_combat(5)
		g += 1


func to_decision() -> void:
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 400: fsm.step_combat(50); g += 1


func mult() -> float: return fsm.relics.gear.dealt(fsm, false)
func near(a: float, b: float) -> bool: return absf(a - b) < 0.0005
func shown(id: String) -> int:
	for r: Dictionary in StatusBook.hero(fsm):
		if str(r["kind"]) == id: return int(r["n"])
	return -1


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager"); im = root.get_node("InventoryManager")
	sm.save_path = "user://test_gear_passives.dat"
	root.get_node("EventBus").connect("gear_triggered", func(id: String, _k: String, _w: String) -> void: acted.append(id))
	root.get_node("EventBus").connect("player_action_impact", func(_n: String, dmg: int, _c: bool) -> void: landed.append(dmg)); root.get_node("EventBus").connect("player_hit_landed", func(_d: int, _c: bool, i: int, n: int, total: int) -> void: if i == n - 1: landed.append(total))
	var spec: Dictionary = {}
	for id: String in (root.get_node("DataManager").get("_equipment") as Dictionary):
		var t: Dictionary = root.get_node("DataManager").call("get_equipment", id)
		chk(id + ": a passive from rank S up only", t.has("signature") == (str(t["rank"]) in ["S", "SS", "SSS"]))
		if t.has("signature"):
			spec[id] = float((t["signature"] as Dictionary)["value"])
			var words: String = GearPassives.describe(t["signature"] as Dictionary)
			chk(id + ": its text has its number", not words.contains("{v}") and words.contains(GearPassives.number(float(spec[id]))))
	chk("48 items have one", spec.size() == 48)
	fresh(["eq_sword_sr", "eq_plate_r"])
	chk("nothing under rank S", fsm.relics.gear.sig.is_empty() and near(mult(), 1.0))
	_dealt(spec)
	_answers(spec)
	_body(spec)
	_energy(spec)
	await _screens()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("GEARPASSTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


## The passives that make a hit harder.
func _dealt(v: Dictionary) -> void:
	fresh(["eq_spear_sss"])
	chk("Heartpiercer sleeps", near(mult(), 1.0) and shown("HEARTPIERCER") < 0)
	fsm._stunned["enemy"] = true
	chk("Heartpiercer on a Staggered enemy", near(mult(), 1.0 + float(v["eq_spear_sss"])) and shown("HEARTPIERCER") == 0)
	fresh(["eq_ruby_ring_ss"])
	chk("Bloodthirst sleeps", near(mult(), 1.0))
	fsm.player_hp = fsm.player_max_hp / 2 - 1
	chk("Bloodthirst under half HP", near(mult(), 1.0 + float(v["eq_ruby_ring_ss"])))
	fresh(["eq_pendant_s"])
	fsm.enemy_hp = 35000
	chk("Call of the Abyss not at 35%", near(mult(), 1.0))
	fsm.enemy_hp = 34900
	chk("Call of the Abyss under 35%", near(mult(), 1.0 + float(v["eq_pendant_s"])))
	fresh(["eq_seal_sss"])
	chk("Rising Fury starts with the first turn", near(mult(), 1.0 + float(v["eq_seal_sss"])) and shown("RISING_FURY") == 1)
	for i: int in range(6): enemy_turn("PARRY"); to_decision()
	chk("Rising Fury stops at 5", near(mult(), 1.0 + 5.0 * float(v["eq_seal_sss"])) and shown("RISING_FURY") == 5)
	fresh(["eq_sword_sss"])
	enemy_turn("PARRY")
	chk("Blood Oath after a Perfect Parry, not for the counter", near(mult(), 1.0 + float(v["eq_sword_sss"])) and near(fsm.relics.gear.dealt(fsm, true), 1.0) and shown("BLOOD_OATH") == 0)
	to_decision()
	chk("the counter does not spend it", near(mult(), 1.0 + float(v["eq_sword_sss"])))
	var sk: Dictionary = SkillLevels.of(HERO, str(fsm.hero_data["basicAttackId"]))
	var said: int = int(SkillFacts.estimate(fsm, sk)["total"])
	act()
	var did: int = landed[-1]
	chk("the number on the skill counts it (%d, %d)" % [said, did], absi(said - did) <= 1)
	chk("the next skill spends it", near(mult(), 1.0))
	fresh(["eq_katana_ss"])
	act()
	chk("no Moonwound without a crit", (fsm._statuses["enemy"] as Array).is_empty())
	fresh(["eq_katana_ss"])
	fsm.force_crit_override = 1
	act()
	var bleeds: Array = (fsm._statuses["enemy"] as Array).filter(func(s: Dictionary) -> bool: return str(s.get("src", "")) == "gear")
	chk("Moonwound on a crit", acted.has("MOONWOUND") and bleeds.size() == 1 and int((bleeds[0] as Dictionary)["damagePerTurn"]) == roundi(float(fsm.player_stats["attack"]) * float(v["eq_katana_ss"])))
	to_decision(); act()
	chk("a second crit renews it, one at most", (fsm._statuses["enemy"] as Array).filter(func(s: Dictionary) -> bool: return str(s.get("src", "")) == "gear").size() == 1)


## The passives of a parry or a dodge.
func _answers(v: Dictionary) -> void:
	fresh(["eq_sapphire_ring_sss"])
	enemy_turn("PARRY"); to_decision(); enemy_turn("DODGE"); to_decision()
	chk("Star Cluster counts Perfects", near(mult(), 1.0 + 2.0 * float(v["eq_sapphire_ring_sss"])) and shown("STAR_CLUSTER") == 2)
	enemy_turn(""); to_decision()
	chk("Star Cluster ends with a hit", near(mult(), 1.0) and shown("STAR_CLUSTER") < 0)
	for one: Array in [["eq_warplate_sss", "PARRY", "DEMON_THORNS", true], ["eq_bracelet_s", "DODGE", "VIOLET_THORNS", true], ["eq_warplate_sss", "DODGE", "DEMON_THORNS", false], ["eq_bracelet_s", "PARRY", "VIOLET_THORNS", false]]:
		fresh([one[0]])
		fsm.skip_turn()
		var hp: int = fsm.enemy_hp
		fsm.relics.gear.on_defense(fsm, "PERFECT_" + str(one[1]))
		var lost: int = hp - fsm.enemy_hp
		chk("%s on a Perfect %s" % [one[2], one[1]], (lost == roundi(float(fsm.player_stats["attack"]) * float(v[one[0]]) * CombatFormula.calc_defense_mitigation(float((fsm.enemy_data["baseStats"] as Dictionary)["defense"])))) if bool(one[3]) else lost == 0)
		chk("... it says so", acted.has(str(one[2])) == bool(one[3]))
	fresh(["eq_bracelet_s"])
	fsm.relics.gear.on_defense(fsm, "DODGE")
	chk("Violet Thorns want a Perfect", acted.is_empty())
	fresh(["eq_taiji_sss"])
	fsm.player_ap = 0
	for i: int in range(4): fsm.relics.gear.on_defense(fsm, "DODGE")
	chk("Yin and Yang counts", fsm.player_ap == 0 and shown("YIN_YANG") == 4)
	fsm.relics.gear.on_defense(fsm, "PARRY")
	chk("Yin and Yang gives 1 AP at %d" % int(v["eq_taiji_sss"]), fsm.player_ap == 1 and fsm.relics.gear.defended == 0)


## The armours.
func _body(v: Dictionary) -> void:
	fresh(["eq_cloak_sss"])
	enemy_turn(""); var plain: int = fsm.player_max_hp - fsm.player_hp
	fresh(["eq_cloak_sss"])
	fsm.relics.gear.on_defense(fsm, "PERFECT_DODGE")
	chk("Night Cover waits", shown("NIGHT_COVER") == 0)
	enemy_turn(""); var soft: int = fsm.player_max_hp - fsm.player_hp
	chk("Night Cover softens the next hit (%d, %d)" % [plain, soft], plain > 2 and absi(soft - roundi(float(plain) * (1.0 - float(v["eq_cloak_sss"])))) <= 1)
	chk("... once", not fsm.relics.gear._cover)
	fresh(["eq_vestment_sss"])
	fsm.player_hp = fsm.player_max_hp - 1000 if fsm.player_max_hp > 1100 else fsm.player_max_hp / 2
	var hurt: int = fsm.player_max_hp - fsm.player_hp
	fsm.relics.gear.on_turn_start(fsm, true)
	chk("Sanctum Grace heals part of what is lost", hurt - (fsm.player_max_hp - fsm.player_hp) == maxi(1, roundi(float(hurt) * float(v["eq_vestment_sss"]))))
	fresh(["eq_vestment_sss"])
	fsm.relics.gear.on_turn_start(fsm, true)
	chk("... nothing at full HP", acted.is_empty())
	fresh(["eq_plate_sss"])
	var mx: int = fsm.player_max_hp
	fsm.player_hp = roundi(float(mx) * 0.31)
	var res: Dictionary = fsm.relics.gear.incoming({"hp": roundi(float(mx) * 0.31) - roundi(float(mx) * 0.05), "damage": roundi(float(mx) * 0.05)}, fsm)
	chk("Blood Ward stands up under 30%", fsm.relics.gear.shield == roundi(float(mx) * float(v["eq_plate_sss"])) and shown("BLOOD_WARD") > 0)
	fsm.player_hp = int(res["hp"])
	var before: int = fsm.relics.gear.shield
	res = fsm.relics.gear.incoming({"hp": fsm.player_hp - 10, "damage": 10}, fsm)
	chk("Blood Ward takes the damage first", int(res["hp"]) == fsm.player_hp and int(res["damage"]) == 0 and fsm.relics.gear.shield == before - 10)
	res = fsm.relics.gear.incoming({"hp": 0, "damage": mx}, fsm)
	chk("a deadly hit is cut by the shield, not healed", int(res["damage"]) == mx - before + 10 and int(res["hp"]) == maxi(0, fsm.player_hp - int(res["damage"])) and fsm.relics.gear.shield == 0)
	chk("Blood Ward once a fight", int(fsm.relics.gear.incoming({"hp": fsm.player_hp - 5, "damage": 5}, fsm)["damage"]) == 5 and fsm.relics.gear.shield == 0)


## The passives that give AP, and the kill.
func _energy(v: Dictionary) -> void:
	fresh(["eq_grimoire_sss"])
	fsm.player_ap = 0
	fsm.relics.gear.on_cast(fsm, 3)
	chk("Lingering Flame: a cheap skill gives nothing", fsm.player_ap == 0)
	fsm.relics.gear.on_cast(fsm, 4); fsm.relics.gear.on_cast(fsm, 9)
	chk("Lingering Flame gives 1 AP, then rests", fsm.player_ap == 1)
	for i: int in range(int(v["eq_grimoire_sss"])): fsm.relics.gear.on_turn_start(fsm, true)
	fsm.relics.gear.on_cast(fsm, 4)
	chk("... and burns again", fsm.player_ap == 2)
	fresh(["eq_scroll_sss"])
	fsm.player_ap = 0
	fsm.mech.stagger(fsm); fsm.mech.stagger(fsm)
	chk("Broken Guard on the Stagger, once", fsm.player_ap == int(v["eq_scroll_sss"]))
	fresh(["eq_soulstone_sss"])
	fsm.player_hp = 100; fsm.player_ap = 2; fsm.enemy_hp = 1
	act()
	chk("Soul Drain heals and gives 1 AP on a kill", fsm.player_hp == 100 + roundi(float(fsm.player_max_hp) * float(v["eq_soulstone_sss"])) and acted.count("SOUL_DRAIN") == 1)


func _screens() -> void:
	sm.reset_save()
	for t: String in ["eq_plate_sss", "eq_plate_r"]:
		var d := ItemDialog.new()
		root.add_child(d)
		d.open_for(str((im.call("add_equipment_instance", t, 1, false) as Dictionary)["instanceId"]))
		await process_frame
		var sig: Node = d.find_child("Signature", true, false)
		chk(t + ": the dialog shows the passive", sig != null and (sig.get_node("Name") as Label).text.contains(Loc.t("Blood Ward")) and (sig.get_node("Name") as Label).text != Loc.t("Blood Ward") == (t == "eq_plate_r"))
		d.free()
	chk("16 rows in the dictionary", GearSignature.entries().size() == 16)
