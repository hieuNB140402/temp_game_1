extends SceneTree
## Headless tests for the Relics (data/relics.json): the save side (RelicVault: slots, equip, upgrade, drops, duplicates), the battle side
## (RelicEffects: every effect at its event, stat bonuses through RunEffects) and the Hero tab's slots and list.
##   godot --headless --path . -s tests/test_relics.gd        (prints RELICTEST pass=N fail=M)
const HERO: String = "hero_hellfire_samurai"
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM
var sm: Node
var said: Array[String] = []


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


## A fresh save with the asked Relics owned at their levels and equipped in order, slots opened up to `open` (0-3).
func setup(relics: Dictionary, open: int = 3) -> void:
	sm.reset_save()
	if open >= 1: sm.data["progression"]["clearedStages"]["1:10"] = true
	sm.data["abyss"] = {"bestFloor": 25 if open >= 3 else (10 if open == 2 else 0)}
	sm.data["relics"] = {"owned": relics.duplicate(), "worn": relics.keys()}


func fresh(relics: Dictionary = {}) -> void:
	setup(relics)
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_battle(HERO, 1, 1)
	fsm.force_crit_override = 0
	fsm.enemy_max_hp = 100000; fsm.enemy_hp = 100000; fsm.enemy_max_break = 1000; fsm.enemy_break = 0; fsm.player_ap = 5
	said.clear()


func run_action() -> void:
	var g: int = 0
	while fsm.current_state in [BattleFSM.State.PLAYER_ACTION, BattleFSM.State.PLAYER_COUNTERATTACK] and g < 100: fsm.step_combat(50); g += 1


## Into the enemy's attack (one parryable hit at 700 ms, one more at 1600 ms), stopped just before the first impact.
func enemy_attack() -> void:
	fsm.skip_turn()
	var list: Array = []
	for i: int in range(2): list.append({"telegraphCueMs": 300 + 900 * i, "impactTimeMs": 700 + 900 * i, "damageMultiplier": 0.5, "canParry": true, "canDodge": true})
	fsm.active_attack = {"id": "atk_test", "hits": list}
	var g: int = 0
	while fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE and g < 400: fsm.step_combat(10); g += 1


func tap_at_impact(action: String, early_ms: int = 5) -> String:
	var hit: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index]
	var g: int = 0
	while fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE and fsm._state_elapsed_ms < int(hit["impactTimeMs"]) - early_ms and g < 400: fsm.step_combat(5); g += 1
	return str(fsm.submit_defense_tap(action).get("result", ""))


func _initialize() -> void:
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	sm.save_path = "user://test_relics_tmp.dat"
	root.get_node("EventBus").connect("relic_triggered", func(id: String, t: String, _e: bool) -> void: said.append("%s|%s" % [id, t]))
	test_data(); test_slots_and_equip(); test_upgrade_and_grant(); test_drops(); test_stats()
	test_parry_relics(); test_dodge_relic(); test_shape(); test_bleed_relics(); test_reflect_burn_execute(); test_commit_and_run(); test_ui()
	if fsm != null: fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_relics_tmp.dat"))
	print("RELICTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func test_data() -> void:
	var all: Array[Dictionary] = root.get_node("DataManager").call("get_all_relics")
	chk("12 Relics in data", all.size() == 12)
	var rarities: Dictionary = {}
	for d: Dictionary in all:
		var id: String = str(d["id"])
		rarities[str(d["rarity"])] = int(rarities.get(str(d["rarity"]), 0)) + 1
		chk("%s: a picture of its own" % id, str(d.get("icon", "")) == id and ResourceLoader.exists(UiKit.RELIC_ICON % id))
		for lvl: int in range(1, RelicVault.max_level() + 1):
			chk("%s Lv.%d: every value of the text filled" % [id, lvl], not RelicVault.describe(id, lvl).contains("{"))
	chk("three rarities (4 / 5 / 3)", rarities == {"COMMON": 4, "RARE": 5, "EPIC": 3})
	chk("a level list resolves per level", is_equal_approx(float((RelicVault.resolved_effect("rl_broken_bell", 5)["perfectParryBreak"] as Dictionary)["break"]), 16.0))
	chk("Cursed Crown reads +18% ATK / -15% Max HP", RelicVault.describe("rl_cursed_crown", 1) == "+18% ATK, but -15% Max HP.")


func test_slots_and_equip() -> void:
	sm.reset_save()
	chk("a new save has the relics store", (sm.data.get("relics", {}) as Dictionary).has("owned"))
	chk("no slot before 1-10", RelicVault.slots_open() == 0)
	setup({"rl_broken_bell": 1, "rl_soul_mirror": 1}, 1)
	chk("slot 1 with 1-10 cleared", RelicVault.slots_open() == 1)
	chk("a Relic in a closed slot does not count", ",".join(RelicVault.equipped()) == "rl_broken_bell,,")
	chk("equip into a closed slot fails", not RelicVault.equip("rl_soul_mirror", 1))
	sm.data["abyss"] = {"bestFloor": 10}
	chk("slot 2 at Abyss floor 10", RelicVault.slots_open() == 2)
	sm.data["abyss"] = {"bestFloor": 25}
	chk("slot 3 at Abyss floor 25", RelicVault.slots_open() == 3)
	chk("equip an owned Relic", RelicVault.equip("rl_soul_mirror", 2) and RelicVault.equipped()[2] == "rl_soul_mirror")
	chk("moving it empties its old slot", RelicVault.equip("rl_soul_mirror", 0) and ",".join(RelicVault.equipped()) == "rl_soul_mirror,,")
	chk("a Relic not owned cannot be equipped", not RelicVault.equip("rl_cursed_crown", 1))
	RelicVault.unequip(0)
	chk("take out", ",".join(RelicVault.equipped()) == ",,")


func test_upgrade_and_grant() -> void:
	setup({"rl_broken_bell": 1})
	sm.data["currencies"]["upgradeStones"] = 2; sm.data["currencies"]["gold"] = 10000
	chk("Lv.1 -> 2 costs 3 stones, 150 gold", RelicVault.upgrade_cost("rl_broken_bell") == {"upgradeStones": 3, "gold": 150, "maxed": false})
	chk("too few stones: no upgrade", str(RelicVault.upgrade("rl_broken_bell").get("reason", "")) == "INSUFFICIENT_FUNDS" and RelicVault.level("rl_broken_bell") == 1)
	sm.data["currencies"]["upgradeStones"] = 100
	chk("upgrade spends and levels", bool(RelicVault.upgrade("rl_broken_bell")["upgraded"]) and RelicVault.level("rl_broken_bell") == 2 and int(sm.call("get_currency", "upgradeStones")) == 97 and int(sm.call("get_currency", "gold")) == 9850)
	for i: int in range(3): RelicVault.upgrade("rl_broken_bell")
	chk("Lv.5 is the top", RelicVault.level("rl_broken_bell") == 5 and bool(RelicVault.upgrade_cost("rl_broken_bell")["maxed"]) and not bool(RelicVault.upgrade("rl_broken_bell")["upgraded"]))
	var g: Dictionary = RelicVault.grant("rl_cursed_crown")
	chk("a new Relic arrives at Lv.1", bool(g["new"]) and RelicVault.level("rl_cursed_crown") == 1)
	var ember0: int = int(sm.call("get_currency", "hellEmber"))
	g = RelicVault.grant("rl_cursed_crown")
	chk("a duplicate EPIC pays 4 Hell Ember", not bool(g["new"]) and int(g["ember"]) == 4 and int(sm.call("get_currency", "hellEmber")) == ember0 + 4 and RelicVault.level("rl_cursed_crown") == 1)


func test_drops() -> void:
	setup({}, 0)
	var rng := RandomNumberGenerator.new(); rng.seed = 5
	var any: bool = false
	for i: int in range(200): any = any or not RelicVault.roll_drop("BOSS", rng).is_empty()
	chk("no drops before slot 1 opens", not any)
	chk("the 1-10 Boss gives the first Relic", RelicVault.roll_for_node("BOSS", {"chapter": 1, "stage": 10, "isBoss": true}) == "rl_serrated_tsuba")
	setup({"rl_broken_bell": 1})
	var misses: int = 0
	for i: int in range(60): misses += 1 if RelicVault.roll_for_node("BOSS", {"chapter": 1, "stage": 10, "isBoss": true}, rng).is_empty() else 0
	var boss_p: float = float(((RelicVault.cfg().get("drops", {}) as Dictionary)["CHAPTER_BOSS"] as Dictionary)["chance"])   # the chapter boss chance is data
	var exp_misses: float = 60.0 * (1.0 - boss_p)
	chk("... but not to a player who owns one: a %d%% roll (%d misses / 60)" % [roundi(boss_p * 100.0), misses], float(misses) > exp_misses - 15.0 and float(misses) < exp_misses + 15.0 + 1.0 and misses <= 60)
	var counts: Dictionary = {}
	rng.seed = 11
	for i: int in range(4000):
		var id: String = RelicVault.roll_drop("ELITE", rng)
		if not id.is_empty(): counts[id] = int(counts.get(id, 0)) + 1
	var total: int = 0
	for k: Variant in counts: total += int(counts[k])
	var elite_p: float = float(((RelicVault.cfg().get("drops", {}) as Dictionary)["ELITE"] as Dictionary)["chance"])
	chk("an Elite drops about %.1f%% (%d / 4000)" % [elite_p * 100.0, total], float(total) > 4000.0 * elite_p * 0.6 and float(total) < 4000.0 * elite_p * 1.4)
	chk("a Relic already owned is not rolled while others of its rarity are missing", not counts.has("rl_broken_bell"))
	chk("NORMAL nodes drop nothing", RelicVault.roll_drop("NORMAL", rng) == "")


func test_stats() -> void:
	fresh({"rl_cursed_crown": 1})
	chk("Cursed Crown: ATK 54 -> 64, Max HP 450 -> 383", int(fsm.player_stats["attack"]) == 64 and fsm.player_max_hp == 383)
	var fx := RunEffects.new()
	RelicEffects.attach(fx); RelicEffects.attach(fx)
	var n: int = 0
	for e: Dictionary in fx.effects: n += 1 if str(e.get("source", "")) == "RELIC" else 0
	chk("attaching twice never doubles the Relics", n == 1 and is_equal_approx(float(fx.mods()["atkPct"]), 0.18))


func test_parry_relics() -> void:
	fresh({"rl_broken_bell": 1, "rl_branding_iron": 1})
	enemy_attack()
	var b0: int = fsm.enemy_break; var hp0: int = fsm.enemy_hp; var st0: int = fsm.karma.stacks
	chk("a perfect parry", tap_at_impact("PARRY") == "PERFECT_PARRY")
	var bm: float = float(fsm.player_stats["breakDamageMult"])   # the samurai builds 1.8x Break (heroes.json breakDamageBonus)
	chk("Broken Bell: +8 Break over the perfect parry's 32 (both times the hero's Break multiplier)", fsm.enemy_break - b0 == roundi(float(BattleFSM.PERFECT_PARRY_BREAK_DAMAGE) * bm) + roundi(8.0 * bm))
	var dmg: int = hp0 - fsm.enemy_hp
	chk("Branding Iron strikes (%d) and engraves 1 Karma Fire" % dmg, dmg > 0 and fsm.karma.stacks == st0 + 1 and said.has("rl_branding_iron|BRAND -%d" % dmg))
	hp0 = fsm.enemy_hp
	chk("a second perfect parry", tap_at_impact("PARRY") == "PERFECT_PARRY")
	chk("Branding Iron only once per enemy turn", fsm.enemy_hp == hp0)
	fresh({"rl_broken_bell": 1})
	enemy_attack()
	b0 = fsm.enemy_break
	chk("a plain parry", tap_at_impact("PARRY", 100) == "PARRY")
	chk("Broken Bell needs a perfect one", fsm.enemy_break - b0 == roundi(float(BattleFSM.PARRY_BREAK_DAMAGE) * float(fsm.player_stats["breakDamageMult"])))


func test_dodge_relic() -> void:
	fresh({"rl_phantom_feather": 1})
	enemy_attack()
	var ap0: int = fsm.player_ap
	chk("a perfect dodge", tap_at_impact("DODGE") == "PERFECT_DODGE")
	chk("Phantom Feather: +1 AP over the dodge's own", fsm.player_ap == ap0 + 2)
	ap0 = fsm.player_ap
	tap_at_impact("DODGE")
	chk("its AP once per enemy turn", fsm.player_ap == ap0 + 1)
	var s: Dictionary = fsm.relics.shape(fsm, {"damageMultiplier": 1.0}, false)
	chk("the next skill +10%", is_equal_approx(float(s["damageMultiplier"]), 1.1))
	chk("... used up by it", is_equal_approx(float(fsm.relics.shape(fsm, {"damageMultiplier": 1.0}, false).get("damageMultiplier", 1.0)), 1.0))


func test_shape() -> void:
	fresh({"rl_oathkeeper_guard": 1, "rl_infernal_mask": 5})
	var c: Dictionary = fsm.relics.shape(fsm, {"damageMultiplier": 1.0, "breakDamage": 10}, true)
	chk("Oathkeeper's Guard: counter x1.15, +5 Break (Ash stance)", is_equal_approx(float(c["damageMultiplier"]), 1.15) and int(c["breakDamage"]) == 15)
	chk("... not on a skill", is_equal_approx(float(fsm.relics.shape(fsm, {"damageMultiplier": 1.0}, false).get("damageMultiplier", 1.0)), 1.0))
	for st: String in ["INFERNO", "REALM", "PURGATORY"]:
		fsm.karma.stance = KarmaCombat.NAMES.find(st) as KarmaCombat.Stance
		var m: float = float(fsm.relics.shape(fsm, {"damageMultiplier": 1.0}, false).get("damageMultiplier", 1.0))
		chk("Infernal Mask Lv.5 in %s" % st, is_equal_approx(m, 1.2 if st != "PURGATORY" else 1.0))
	var orig: Dictionary = {"damageMultiplier": 1.0}
	fsm.relics.shape(fsm, orig, false)
	chk("the skill's own data is never changed", is_equal_approx(float(orig["damageMultiplier"]), 1.0))


func test_bleed_relics() -> void:
	fresh({"rl_serrated_tsuba": 1, "rl_flaying_hook": 1, "rl_crimson_chalice": 1})
	fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
	run_action()
	var bleeds: Array = (fsm._statuses["enemy"] as Array).filter(func(st: Variant) -> bool: return str((st as Dictionary).get("type", "")) == "BLEED")
	chk("Serrated Tsuba: the basic attack makes the enemy Bleed 10% ATK for 2 turns (the first bit as its turn began)", bleeds.size() == 1 and int((bleeds[0] as Dictionary)["damagePerTurn"]) == 5 and int((bleeds[0] as Dictionary)["duration"]) == 1)
	fsm.relics.on_hit(fsm, fsm.get_active_skill())
	bleeds = (fsm._statuses["enemy"] as Array).filter(func(st: Variant) -> bool: return str((st as Dictionary).get("type", "")) == "BLEED")
	chk("another basic attack refreshes it (still one)", bleeds.size() == 1)
	fsm.relics.on_hit(fsm, root.get_node("DataManager").call("get_skill", "sk_karma_chain"))
	chk("another skill adds none", (fsm._statuses["enemy"] as Array).size() == 1)
	fsm.player_hp = 100
	var b0: int = fsm.enemy_break
	fsm.karma.stacks = 3
	var hp0: int = fsm.enemy_hp
	fsm.relics.on_enemy_tick(fsm, fsm._statuses["enemy"])
	chk("Flaying Hook: the tick takes 3 Break (times the hero's Break multiplier)", fsm.enemy_break - b0 == roundi(3.0 * float(fsm.player_stats["breakDamageMult"])))
	chk("Crimson Chalice: the tick heals 1% Max HP", fsm.player_hp == 100 + 5)
	chk("Bloodfire still counts Karma Fire (12)", fsm.mech.interactions(fsm, fsm._statuses["enemy"]) == 12 and fsm.enemy_hp == hp0)


func test_reflect_burn_execute() -> void:
	fresh({"rl_soul_mirror": 1, "rl_ashen_heart": 1, "rl_headsman_seal": 1})
	var hp0: int = fsm.enemy_hp
	fsm.relics.on_hit_taken(fsm, 40)
	chk("Soul Mirror: 60% of a 40 hit back", hp0 - fsm.enemy_hp == 24)
	fsm.karma.stacks = 2
	var per: int = roundi(float(fsm.karma.cfg.get("burnPctAtk", 0.15)) * 54.0 * 1.2)
	chk("Ashen Heart: burn 2 x round(burnPctAtk x 54 x 1.2) = %d" % (2 * per), fsm.karma.burn(fsm.player_stats) == 2 * per)
	fsm.mech.role = "BOSS"
	fsm.enemy_max_hp = 1000; fsm.enemy_hp = 185
	fsm.mech.finish_execution(fsm)
	chk("Headsman's Seal: a boss at 18.5%% dies to EXECUTE (15%% + 4%%)", fsm.enemy_hp == 0)
	fresh({})
	fsm.mech.role = "BOSS"; fsm.enemy_max_hp = 1000; fsm.enemy_hp = 185
	fsm.mech.finish_execution(fsm)
	chk("... and lives without it", fsm.enemy_hp == 185)
	setup({"rl_headsman_seal": 5})
	chk("its gold bonus for the expedition", is_equal_approx(RelicVault.bonus("executeGoldPct"), 0.3))


func test_commit_and_run() -> void:
	setup({"rl_broken_bell": 1}, 1)
	var ember0: int = int(sm.call("get_currency", "hellEmber"))
	var st: Dictionary = root.get_node("DataManager").call("get_stage", 1, 3)
	var rew: Dictionary = CombatFormula.commit_victory_to_save(sm, st, false, {"relics": ["rl_soul_mirror", "rl_broken_bell"]})
	chk("the run's Relics are paid: one new, one duplicate", (rew["relics"] as Array).size() == 2 and RelicVault.level("rl_soul_mirror") == 1 and int(sm.call("get_currency", "hellEmber")) >= ember0 + 1)
	setup({}, 0)
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 1, 10)
	var nodes: Array = em.get("nodes")
	for i: int in range(nodes.size()):
		if str((nodes[i] as Dictionary).get("role", "")) == "BOSS": em.set("node_index", i)
	em.call("record_battle_clear", 300, 3, {})
	chk("the 1-10 Boss puts the first Relic in the bag", ((em.get("bonus_loot") as Dictionary).get("relics", []) as Array) == ["rl_serrated_tsuba"])
	var pay: EndLoot = EndLoot.make({}, RunEnd.relics((em.get("bonus_loot") as Dictionary)["relics"] as Array), 900.0)
	chk("... and the victory screen shows it as new", pay.find_child("Loot_rl_serrated_tsuba", true, false) != null and pay.find_children("*", "Label", true, false).any(func(l: Label) -> bool: return l.text == "NEW"))
	pay.free()
	chk("two alike in one bag: the second is an ember", int((RunEnd.relics(["rl_serrated_tsuba", "rl_serrated_tsuba"])[1] as Dictionary)["ember"]) == RelicVault.duplicate_ember("rl_serrated_tsuba"))
	em.set("active_run", false)


func test_ui() -> void:
	setup({"rl_broken_bell": 2, "rl_cursed_crown": 1}, 2)
	RelicVault.unequip(1)
	var row := RelicSlots.new()
	root.add_child(row)
	row.refresh()
	chk("the HERO screen has 3 slots", row.get_child_count() == 3)
	chk("slot 3 is closed", (row.get_child(2) as Button).disabled)
	var lit: Callable = func(i: int) -> bool:
		var d: Control = row.get_child(i).find_child("Dot", true, false) as Control
		return d != null and d.is_visible_in_tree()
	chk("a red dot on the open empty slot only: not on the worn one, not on the closed one", not lit.call(0) and lit.call(1) and not lit.call(2))
	RelicVault.equip("rl_cursed_crown", 1); row.refresh()
	chk("... it goes when the slot is filled", not lit.call(1))
	RelicVault.unequip(1); row.refresh()
	chk("... and comes back when the Relic is taken off", lit.call(1))
	root.get_node("SaveManager").data["relics"]["owned"].erase("rl_cursed_crown"); row.refresh()
	chk("... and stays away when no other Relic is owned", not lit.call(1))
	root.get_node("SaveManager").data["relics"]["owned"]["rl_cursed_crown"] = 1; row.refresh()
	var popup := RelicPopup.new()
	root.add_child(popup)
	popup.open_for(1)
	chk("the screen shows every Relic (%d)" % popup.cells.size(), popup.cells.size() == 12)
	chk("an empty slot lights up, with an owned Relic that is not worn on the plinth", popup.slot == 1 and popup.pick == "rl_cursed_crown")
	chk("EQUIP and UPGRADE stand under it", popup.equip_btn.label.text == "EQUIP" and popup.upgrade_btn != null)
	popup.equip_btn.pressed.emit()
	chk("EQUIP puts the Relic in slot 2", RelicVault.equipped()[1] == "rl_cursed_crown")
	chk("... and the button takes it out now", popup.equip_btn.label.text == "TAKE OUT")
	(popup.cells["rl_broken_bell"] as Button).pressed.emit()
	chk("a worn Relic lights its own slot", popup.slot == 0 and popup.pick == "rl_broken_bell")
	popup.equip_btn.pressed.emit()
	chk("TAKE OUT empties that slot only", RelicVault.equipped()[0] == "" and RelicVault.equipped()[1] == "rl_cursed_crown")
	chk("the next level's numbers: Break 10, then 12", RelicVault.next_numbers("rl_broken_bell", 2) == [["10", "12"]] and RelicVault.next_numbers("rl_broken_bell", 5).is_empty())
	chk("a number that no level changes is not listed", RelicVault.next_numbers("rl_cursed_crown", 1) == [["+18%", "+21%"]])
	var sm: Node = root.get_node("SaveManager")
	sm.data["currencies"]["gold"] = 100000; sm.data["currencies"]["upgradeStones"] = 500
	popup._on_pick("rl_broken_bell")
	popup.upgrade_btn.pressed.emit()
	chk("UPGRADE raises the Relic on the plinth", RelicVault.level("rl_broken_bell") == 3)
	sm.data["currencies"]["gold"] = 0
	popup._on_pick("rl_broken_bell")
	chk("short of Gold: UPGRADE is locked", popup.upgrade_btn.disabled)
	popup._on_pick("rl_soul_mirror")
	chk("a Relic not found has no buttons", popup.equip_btn == null and popup.upgrade_btn == null)
	chk("a closed slot takes no tap", popup.altar.slots[2].disabled)
	popup.queue_free(); row.queue_free()
