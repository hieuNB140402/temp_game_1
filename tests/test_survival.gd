extends SceneTree
## Headless tests for Survival Arena (17.8): the waves (Malvok, boss waves in turn, the affix count 1 / 2 / 3, affixes drawn once a wave
## and never twice, strength and its cap, rules joining), the unlock, each affix in the fight (EnemyAffixes: Guarded until the Break,
## Furious, Swift, Regenerating at its turn's start and once, not while staggered, Hexing once an attack; an enemy without any), the
## weekly and first-ever milestones, the Blessing cap (the Abyss's too), the Modes card, and a run in the battle scene (the icons on the
## enemy card, the hold card, the call, a cleared wave with its heal, the pick, a fall).
##   godot --headless --path . -s tests/test_survival.gd        (prints SURVTEST pass=N fail=M)
var ok: int = 0; var bad: int = 0
var sm: Node; var dm: Node; var em: Node
var events: Array[String] = []
var fsm: BattleFSM


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func fresh_save(ch: int = 3, st: int = 5) -> void:
	sm.reset_save()
	for v: Variant in dm.call("get_all_stages") as Array:
		var s: Dictionary = v as Dictionary
		if int(s["chapter"]) < ch or (int(s["chapter"]) == ch and int(s["stage"]) <= st): sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true


func _initialize() -> void:
	await process_frame; await process_frame
	sm = root.get_node("SaveManager"); dm = root.get_node("DataManager"); em = root.get_node("ExpeditionManager")
	sm.save_path = "user://test_survival_tmp.dat"
	GameClock.tz_override = 420
	root.get_node("EventBus").connect("enemy_affix", func(k: String, v: int) -> void: events.append("%s:%d" % [k, v]))
	test_waves(); test_unlock(); test_guard_fury_swift(); test_regen(); test_hex(); test_milestones(); test_trim()
	await test_card(); await test_scene()
	if fsm != null: fsm.queue_free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_survival_tmp.dat"))
	print("SURVTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func affix(id: String) -> Dictionary:
	for a: Variant in SurvivalRun.cfg()["affixes"] as Array:
		if str((a as Dictionary)["id"]) == id: return a as Dictionary
	return {}


func ids_of(list: Array) -> Array[String]:
	var out: Array[String] = []
	for a: Variant in list: out.append(str((a as Dictionary)["id"]))
	return out


func test_waves() -> void:
	fresh_save()
	chk("boss waves every 5, and only Veyrath takes them (the 2026-12-21 redesign)", SurvivalRun.is_boss_wave(5) and not SurvivalRun.is_boss_wave(4) and [5, 10, 15, 20, 25].all(func(w: int) -> bool: return SurvivalRun.main_of(w) == "enemy_veyrath"))
	chk("... the arena's boss list is Veyrath alone", (SurvivalRun.cfg()["bosses"] as Array) == ["enemy_veyrath"])
	var picks: Dictionary = {}
	for s: int in range(1, 40): picks[SurvivalRun.main_of(7, s)] = true
	chk("Malvok or Vaelor on the other waves, the same for a run's seed", picks.keys().all(func(e: Variant) -> bool: return str(e) in ["enemy_malvok", "enemy_vaelor"])
			and picks.size() == 2 and SurvivalRun.main_of(1, 123) == SurvivalRun.main_of(1, 123))
	var g: Dictionary = SurvivalRun.cfg()["growth"] as Dictionary
	chk("strength grows per wave", is_equal_approx(SurvivalRun.growth(1), 1.0) and is_equal_approx(SurvivalRun.growth(11), 1.0 + 10.0 * float(g["perWave"])))
	chk("... with no ceiling at cap 0, up to one otherwise", SurvivalRun.growth(200) > SurvivalRun.growth(100) if float(g["cap"]) <= 0.0 else is_equal_approx(SurvivalRun.growth(200), float(g["cap"])))
	var r := SurvivalRun.new(77)
	var n: Dictionary = r.node()
	chk("a wave: one enemy, Malvok or Vaelor as an Elite", str(n["enemyId"]) == SurvivalRun.main_of(1, r.seed_base) and str(n["enemyId"]) in ["enemy_malvok", "enemy_vaelor"]
			and str(n["role"]) == "ELITE" and not n.has("squad"))
	chk("affixes: one from wave 1, two from 5, three from 10", SurvivalRun.affix_count(1) == 1 and SurvivalRun.affix_count(4) == 1 and SurvivalRun.affix_count(5) == 2 and SurvivalRun.affix_count(9) == 2 and SurvivalRun.affix_count(10) == 3 and SurvivalRun.affix_count(60) == 3)
	var a1: Array = n["affixes"] as Array
	chk("wave 1: one affix, in full", a1.size() == 1 and not affix(ids_of(a1)[0]).is_empty() and (a1[0] as Dictionary).has("desc"))
	var i10: Array[String] = ids_of(r.affixes_of(10))
	chk("wave 10: three, none twice", i10.size() == 3 and i10[0] != i10[1] and i10[1] != i10[2] and i10[0] != i10[2])
	chk("... the same each time it is asked", str(ids_of(r.affixes_of(10))) == str(i10))
	var sets: Dictionary = {}
	for w: int in range(10, 30): sets[str(ids_of(r.affixes_of(w)))] = true
	chk("... and they change from wave to wave", sets.size() >= 4)
	var lv: Dictionary = BountyRun.level()
	chk("as strong as at the highest stage, times the arena's scale", is_equal_approx(float(n["statScale"]), snappedf(float(BountyRun.target_node("enemy_malvok", lv)["statScale"]) * float(SurvivalRun.cfg()["statScale"]), 0.01)))
	r.wave = 4
	var n5: Dictionary = r.next_node()
	chk("wave 5: Veyrath as a boss, two affixes", int(n5["wave"]) == 5 and str(n5["role"]) == "BOSS" and str(n5["enemyId"]) == "enemy_veyrath" and (n5["affixes"] as Array).size() == 2)
	r.wave = 10; r.next_node()
	chk("wave 11: a rule of the Abyss's ladder joins", r.rules.size() == 1 and r.new_rules.size() == 1 and str(r.rules[0]["source"]) == "SURVIVAL")
	r.next_node()
	chk("... none on wave 12", r.rules.size() == 1 and r.new_rules.is_empty())


func test_unlock() -> void:
	fresh_save(3, 4)
	chk("locked before 3-5", not SurvivalRun.can_start())
	fresh_save(3, 5)
	chk("open after 3-5", SurvivalRun.can_start())


## A fight with Malvok under the affixes `ids`.
func affix_fight(ids: Array[String]) -> void:
	if fsm != null: fsm.queue_free()
	fresh_save()
	var list: Array = []
	for id: String in ids: list.append(affix(id))
	var node: Dictionary = {"type": "BATTLE", "role": "ELITE", "enemyId": "enemy_malvok", "statScale": 1.0, "shieldLayers": 0, "affixes": list}
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node("hero_hellfire_samurai", {"chapter": 0, "stage": 0, "rewards": {}}, node, RunEffects.build([], {}, "NONE", []), {}, true)
	fsm.force_crit_override = 0; events.clear()


func run_action() -> void:
	var g: int = 0
	while fsm.current_state in [BattleFSM.State.PLAYER_ACTION, BattleFSM.State.PLAYER_COUNTERATTACK] and g < 100:
		fsm.step_combat(50); g += 1


func to_decision() -> void:
	var g: int = 0
	while not fsm.current_state in [BattleFSM.State.PLAYER_DECISION, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.REVIVE_PROMPT] and g < 900:
		fsm.step_combat(100); g += 1


func hit_loss(f: BattleFSM) -> int:
	var hp0: int = f.player_hp
	f._apply_enemy_hit_to_player({"damageMultiplier": 1.0, "canParry": true, "canDodge": true, "statusEffect": null})
	return hp0 - f.player_hp


func test_guard_fury_swift() -> void:
	affix_fight([])
	var plain: int = hit_loss(fsm)
	chk("no affixes: nothing changes", fsm.affixes.ids.is_empty() and is_equal_approx(float(fsm.affixes.guard(fsm, {"damageMultiplier": 1.0})["damageMultiplier"]), 1.0) and is_equal_approx(RunRules.tempo(fsm), 1.0) and events.is_empty())
	affix_fight(["GUARD", "FURY", "SWIFT"])
	var cut_pct: float = float(affix("GUARD")["cut"])
	var sk: Dictionary = fsm.affixes.guard(fsm, {"damageMultiplier": 1.5, "breakDamage": 40})
	chk("Guarded: the hero's hit deals less, its Break does not", fsm.affixes.guard_up and is_equal_approx(float(sk["damageMultiplier"]), 1.5 * (1.0 - cut_pct)) and int(sk["breakDamage"]) == 40 and events.has("GUARD:%d" % roundi(cut_pct * 100.0)))
	var hp0: int = fsm.enemy_hp
	fsm.submit_player_action("sk_hellfire_basic"); run_action()
	var guarded: int = hp0 - fsm.enemy_hp
	fsm.mech.stagger(fsm)
	chk("the first Break breaks the Guard", not fsm.affixes.guard_up and events.has("GUARD_BROKEN:0") and is_equal_approx(float(fsm.affixes.guard(fsm, {"damageMultiplier": 1.0})["damageMultiplier"]), 1.0))
	affix_fight([])
	hp0 = fsm.enemy_hp
	fsm.submit_player_action("sk_hellfire_basic"); run_action()
	chk("... a guarded basic attack hurt less than a plain one", guarded > 0 and guarded < hp0 - fsm.enemy_hp)
	affix_fight(["FURY", "SWIFT"])
	chk("Furious: its hits deal more", is_equal_approx(fsm.affixes.atk_mult, float(affix("FURY")["atkMult"])) and hit_loss(fsm) > plain)
	chk("Swift: its attacks come sooner", is_equal_approx(RunRules.tempo(fsm), float(affix("SWIFT")["tempo"])))


func test_regen() -> void:
	affix_fight(["REGEN"])
	var mx: int = fsm.enemy_max_hp
	fsm.enemy_hp = roundi(float(mx) * 0.6)
	fsm.skip_turn(); to_decision()
	chk("Regenerating: nothing above half HP", fsm.enemy_hp == roundi(float(mx) * 0.6) and not fsm.affixes.regen_used)
	fsm.enemy_hp = roundi(float(mx) * 0.4)
	var low: int = fsm.enemy_hp
	fsm.skip_turn()
	chk("the enemy rests a moment after the hero's turn", fsm.current_state == BattleFSM.State.TURN_START and fsm.enemy_hp == low)
	fsm.step_combat(EnemyMoves.REST_MS - 10)
	chk("... not yet", fsm.current_state == BattleFSM.State.TURN_START)
	fsm.step_combat(20)
	chk("... then its turn starts", fsm.current_state == BattleFSM.State.ENEMY_TELEGRAPH)
	var back: int = roundi(float(mx) * float(affix("REGEN")["healPct"]))
	chk("... below half, its turn starts with 30% of Max HP back", fsm.enemy_hp == low + back and fsm.affixes.regen_used and events.has("REGEN:%d" % back))
	to_decision()
	fsm.enemy_hp = low
	fsm.skip_turn(); to_decision()
	chk("... once a wave", fsm.enemy_hp <= low)
	affix_fight(["REGEN"])
	fsm.enemy_hp = roundi(float(fsm.enemy_max_hp) * 0.4)
	low = fsm.enemy_hp
	fsm.mech.stagger(fsm)
	fsm.skip_turn()
	chk("... not while staggered: it loses that turn", fsm.enemy_hp == low and not fsm.affixes.regen_used)


func test_hex() -> void:
	affix_fight(["HEX"])
	fsm.player_ap = 3
	fsm.affixes.on_enemy_turn(fsm)
	hit_loss(fsm); hit_loss(fsm)
	var bleeds: int = (fsm._statuses["player"] as Array).filter(func(st: Variant) -> bool: return str((st as Dictionary).get("src", "")) == EnemyAffixes.BLEED_SRC).size()
	chk("Hexing: the first hit that lands makes you Bleed and drains an AP", bleeds == 1 and fsm.player_ap == 2 and events.has("HEX:1"))
	fsm.affixes.on_enemy_turn(fsm)
	hit_loss(fsm)
	chk("... once an attack: the next attack hexes again", fsm.player_ap == 1 and events.count("HEX:1") == 2)
	fsm.player_ap = 0
	fsm.affixes.on_enemy_turn(fsm)
	hit_loss(fsm)
	chk("... with no AP left it still makes you Bleed", events.has("HEX:0"))
	affix_fight([])
	fsm.enemy_hp = 1
	fsm.submit_player_action("sk_hellfire_basic"); run_action()
	chk("the enemy down: the wave is won", fsm.current_state == BattleFSM.State.BATTLE_VICTORY)


func test_milestones() -> void:
	fresh_save()
	var gold0: int = int(sm.call("get_currency", "gold"))
	var r := SurvivalRun.new(5)
	r.wave = 5
	var lc: Dictionary = r.on_clear()
	chk("wave 5 the first time this week: its reward, paid at once", not (lc["weekly"] as Dictionary).is_empty() and int(sm.call("get_currency", "gold")) > gold0 and SurvivalRun.is_claimed(5))
	var m5: Dictionary = SurvivalRun.milestone_at(5)
	chk("... and its first-ever extra (the table's 50 gems through the payout multiplier)", int((lc["first"] as Dictionary).get("gems", 0)) == ModePay.amount("gems", float((m5["first"] as Dictionary)["gems"])) and SurvivalRun.first_done(5))
	chk("... the weekly reward is the one the table shows (gold and stones at the stage's rate, gems), as paid", (lc["weekly"] as Dictionary) == SurvivalRun.reward(m5, r.lv) and int(SurvivalRun.reward(m5, r.lv)["gems"]) == ModePay.amount("gems", float(m5["gems"])))
	chk("... the spoils open, the pick comes up, the record", r.spoils_ready > 0 and bool(lc["pick"]) and bool(lc["record"]) and SurvivalRun.best_wave() == 5)
	var g1: int = int(sm.call("get_currency", "gold"))
	chk("spoils: gold now", r.take_spoils() > 0 and int(sm.call("get_currency", "gold")) > g1 and r.spoils_ready == 0)
	var r2 := SurvivalRun.new(6)
	r2.wave = 5
	var lc2: Dictionary = r2.on_clear()
	chk("again this week: no reward, no first, no spoils", (lc2["weekly"] as Dictionary).is_empty() and (lc2["first"] as Dictionary).is_empty() and r2.spoils_ready == 0 and not bool(lc2["record"]))
	r2.wave = 10
	var lc3: Dictionary = r2.on_clear()
	chk("wave 10 the first time ever: a Relic", (lc3["first"] as Dictionary).has("relicId") or bool((lc3["first"] as Dictionary).get("relic", false)))
	r2.wave = 20
	var keys0: int = int(sm.call("get_currency", "goldenKeys"))
	r2.on_clear()
	chk("wave 20: a Golden Key for the week and one for the first time", int(sm.call("get_currency", "goldenKeys")) == keys0 + 2)
	var nxt: int = int(Time.get_unix_time_from_system()) + 8 * 86400
	chk("a new week: the milestones pay again", not (SurvivalRun.store(nxt)["claimed"] as Array).has(5) and (SurvivalRun.store(nxt)["first"] as Array).has(5) and int(SurvivalRun.store(nxt)["best"]) == 20)
	chk("a fall keeps what was paid", int(r2.finish()["paid"].get("gold", 0)) > 0 and int(r2.finish()["wave"]) == 20)
	chk("the next milestone", SurvivalRun.next_milestone(0) == 5 and SurvivalRun.next_milestone(5) == 10 and SurvivalRun.next_milestone(20) == 0)


func test_trim() -> void:
	fresh_save()
	var ids: Array[String] = []
	for b: Variant in dm.call("get_all_blessings") as Array: ids.append(str((b as Dictionary)["id"]))
	for m: String in ["ABYSS", "SURVIVAL"]:
		if m == "ABYSS": em.call("start_abyss", 3)
		else: em.call("start_survival", 3)
		for i: int in 5: em.call("add_blessing", ids[i])
		chk("%s holds 4 Blessings: the oldest fades" % m, (em.get("active_blessings") as Array).size() == 4 and (em.get("last_faded") as Array).size() == 1 and str(((em.get("active_blessings") as Array)[0] as Dictionary)["id"]) == ids[1])
	em.call("start_stage_expedition", 1, 1)
	for i: int in 5: em.call("add_blessing", ids[i])
	chk("a stage run has no cap", (em.get("active_blessings") as Array).size() == 5 and (em.get("last_faded") as Array).is_empty())
	em.set("active_run", false)


func test_card() -> void:
	fresh_save(3, 4)
	var tab := ModesTab.new()
	tab.size = Vector2(1080, 1600)
	root.add_child(tab)
	await process_frame
	chk("the card is locked before 3-5", not tab.tiles["SURVIVAL"].can_start and tab.tiles["SURVIVAL"].lock_label.text == "CLEAR 3-5" and tab.tiles["SURVIVAL"].marks().is_empty())
	fresh_save()
	tab.refresh()
	chk("open after: its count and the time left on the group's line", tab.tiles["SURVIVAL"].can_start and tab.tiles["SURVIVAL"].marks() == ["0/4"] and tab.week_left.text == SurvivalRun.reset_text())
	tab.queue_free()


func _texts(n: Node) -> String:
	var t: String = ""
	for l: Node in n.find_children("*", "Label", true, false): t += (l as Label).text + "\n"
	for b: Node in n.find_children("*", "Button", true, false): t += (b as Button).text + "\n"
	return t


## A run in the battle scene: the icons on the enemy card, the hold card, the call, a cleared wave (its heal), the pick at wave 5, a fall.
func test_scene() -> void:
	fresh_save()
	em.call("start_survival", 11)
	var bs: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(bs)
	for i: int in 20: await process_frame
	var ov: ExpeditionOverlay = bs.find_children("*", "ExpeditionOverlay", true, false)[0] as ExpeditionOverlay
	var f: BattleFSM = ov._fsm
	var hud: BattleHUD = bs.get_node("HUD") as BattleHUD
	var ah: AffixHud = hud.get_node_or_null("AffixHud") as AffixHud
	var a1: Array[String] = f.affixes.ids
	var strip: StatusStrip = hud.enemy_card.get_node("VBox/StatusRow/Strip") as StatusStrip
	var on_card: Callable = func() -> Array: return strip.items.filter(func(it: Dictionary) -> bool: return str(it.get("kept", "")) == "affix").map(func(it: Dictionary) -> String: return str(it["kind"]))
	chk("the field: Malvok alone, its one affix as an icon in its status strip", ah != null and a1.size() == 1 and on_card.call() == [a1[0]] and hud.enemy_name_lbl.text == "Malvok")
	var nm: String = str((f.affixes.defs[a1[0]] as Dictionary)["name"]).to_upper()
	chk("the call names it", _texts(bs).contains(nm))
	chk("its aura runs", ah.fx.on.has(a1[0]) and (ah.fx.on[a1[0]] as Array).size() == (AffixFx.LOOPS[a1[0]] as Array).size())
	f.change_state(BattleFSM.State.PLAYER_DECISION)
	StatusSheet.open(hud, true)
	await process_frame; await process_frame
	var sheet: Node = hud.get_node_or_null("StatusSheet")
	chk("a tap on the strip: what the affix does", sheet != null and _texts(sheet).to_upper().contains(nm) and sheet.find_children("*", "RichTextLabel", true, false).any(func(r: RichTextLabel) -> bool: return r.get_parsed_text().contains(str((f.affixes.defs[a1[0]] as Dictionary)["desc"]))))
	if sheet != null: sheet.free()
	chk("the strip: WAVE 1", ov._floor_lbl.text == "WAVE 1" and ov._strip_lbl.text.begins_with("MILESTONE AT 5"))
	var r: SurvivalRun = em.get("survival") as SurvivalRun
	f.player_hp = f.player_max_hp / 2
	var hp_half: int = f.player_hp
	_win(f)
	await create_timer(1.4).timeout
	await _next_fight(f)
	chk("wave 1 cleared: 20% of Max HP back, wave 2 walks in", int(em.get("persistent_hp")) == mini(f.player_max_hp, hp_half + roundi(float(f.player_max_hp) * 0.2)) and r.wave == 2 and ov._floor_lbl.text == "WAVE 2")
	chk("... its enemy's affixes on the card", (on_card.call() as Array).size() == 1 and f.affixes.ids.size() == 1)
	r.wave = 5
	_win(f)
	await create_timer(2.0).timeout
	chk("wave 5: the pick (a Blessing, rest, spoils)", ov._sheet.find_child("Bless_sv_rest", true, false) != null and ov._sheet.find_child("Bless_sv_spoils", true, false) != null)
	var bl_ids: Array = (ov._sheet.find_children("Bless_*", "Button", true, false) as Array).map(func(c: Node) -> String: return str(c.name).trim_prefix("Bless_")).filter(func(id: String) -> bool: return not id.begins_with("sv_"))
	chk("... the Blessing card is one RARE Blessing that pays in the Arena (never Gilded Hand), one pick, no ad button", bl_ids.size() == 1 and str(dm.get_blessing(str(bl_ids[0])).get("rarity", "")) == "RARE" and str(bl_ids[0]) != "bl_gilded_hand" and (ov._sheet.get("_ads") as Node).get_child_count() == 0)
	ov._on_pick_blessing("sv_rest")
	await create_timer(1.3).timeout
	await _next_fight(f)
	chk("rest: on to wave 6", r.wave == 6)
	f.player_hp = 0
	f.change_state(BattleFSM.State.BATTLE_DEFEAT)
	await process_frame
	await create_timer(HeroStateFx.death_secs((ov._hud as BattleHUD).hero_actor) + 0.3).timeout   # the screen waits for his fall
	var es: EndScreen = (ov._hud as BattleHUD).end_screen
	chk("a fall: its card, the waves cleared, again or Home", es.title_lbl.text == "FALLEN AT WAVE 6" and _texts(es.find_child("Facts", true, false)).contains("WAVES CLEARED\n5") and es.find_child("AgainBtn", true, false) != null and es.find_child("HomeBtn", true, false) != null)
	em.set("active_run", false)
	bs.queue_free()
	for i: int in 3: await process_frame


func _win(f: BattleFSM) -> void:
	f.enemy_hp = 0
	f.change_state(BattleFSM.State.BATTLE_VICTORY)


## The next fight begins once the fallen enemy is gone.
func _next_fight(f: BattleFSM) -> void:
	for i: int in range(50):
		if f.current_state != BattleFSM.State.BATTLE_VICTORY: break
		await create_timer(0.1).timeout
	await process_frame; await process_frame   # the old marks on his card go with the frame
