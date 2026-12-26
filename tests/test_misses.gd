extends SceneTree
## A string of blows defended badly (2026-12-25): parries pressed too early, too late, twice, or on a blow that can only be dodged. Whatever the hero presses, every blow of
## the enemy keeps its own clip and its distance, costs HP exactly once unless it was defended, as it touches him (TimingController.TOUCH_MS) and not before it, and the enemy ends at home.
## Env MISS=<enemy id,...> plays only those, TRIES=<n> random strings an attack. Needs --fixed-fps 60.

const NOT_AT_IT: int = -9999
var fails: int = 0
var checks: int = 0
var hud: BattleHUD
var fsm: BattleFSM
var hurts: Array[Dictionary] = []   # {i, at}: HP lost to blow i, `at` ms from its impact
var good: Array[int] = []
var pause_at: int = -1


func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		if fails <= 40: print("FAIL ", what)


func _on_defense(result: String, _d: int) -> void:
	var hits: Array = fsm.active_attack["hits"] as Array
	if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE or fsm.hit_index >= hits.size(): return
	if result == "HIT": hurts.append({"i": fsm.hit_index, "at": fsm._state_elapsed_ms - int((hits[fsm.hit_index] as Dictionary)["impactTimeMs"])})
	else: good.append(fsm.hit_index)


## `presses`: [[hit, ms from its impact, action], ...] in order. Returns the distance at each blow.
func _turn(atk: Dictionary, presses: Array) -> Array[int]:
	fsm.player_hp = 9000000; fsm.player_max_hp = 9000000; fsm.enemy_max_hp = 9000000; fsm.enemy_hp = 9000000; fsm.enemy_max_break = 9000000; fsm.enemy_break = 0; fsm.enemy_phase = 1
	fsm.active_attack = atk.duplicate(true)
	var hits: Array = atk["hits"] as Array
	var out: Array[int] = []
	hurts.clear(); good.clear()
	fsm.skip_turn()
	var g: int = 0
	var at_p: int = 0
	var seen: bool = false
	while g < 3000:
		await process_frame; g += 1
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION and seen: break
		if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		seen = true
		var t: int = fsm._state_elapsed_ms
		if pause_at >= 0 and t >= pause_at:   # the pause menu in the middle of the string
			pause_at = -1
			hud._pause.open()
			for i: int in range(70): await process_frame
			hud._pause.close()
		while out.size() < hits.size() and t >= int((hits[out.size()] as Dictionary)["impactTimeMs"]):
			var hit: Dictionary = hits[out.size()] as Dictionary
			var rig: CutoutRig = hud.enemy_actor.rig_view().rig
			var fine: bool = not hit.has("clip") or rig.current == str(hit["clip"])
			if not fine and out.size() + 1 < hits.size(): fine = rig.current == str((hits[out.size() + 1] as Dictionary).get("clip", "-"))
			out.append(roundi(hud.enemy_actor.position.x - hud.hero_actor._home_pos.x) if fine else NOT_AT_IT)
		while at_p < presses.size() and t >= int((hits[int(presses[at_p][0])] as Dictionary)["impactTimeMs"]) + int(presses[at_p][1]):
			hud._submit_defense(str(presses[at_p][2])); at_p += 1
			if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: break
	var calm: int = 0
	g = 0
	while calm < 75 and g < 9000:
		await process_frame; g += 1
		calm = calm + 1 if Engine.time_scale >= 1.0 else 0
	return out


func _initialize() -> void:
	await process_frame
	seed(7)
	var hid: String = OS.get_environment("HERO") if not OS.get_environment("HERO").is_empty() else "hero_aldric_veyr"
	var only: PackedStringArray = OS.get_environment("MISS").split(",", false)
	var tries: int = maxi(1, int(OS.get_environment("TRIES"))) if not OS.get_environment("TRIES").is_empty() else 5
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://miss_tmp_%s.dat" % (hid + OS.get_environment("MISS")).md5_text().left(6); sm.reset_save()
	root.size = Vector2i(1080, 2160)
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 1); em.set("node_index", 0); em.set("contract_prompted_for_node", 0)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(20): await process_frame
	hud = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	fsm = hud.fsm
	hud.hero_actor.setup_unit(hid, true)
	root.get_node("EventBus").connect("defense_resolved", _on_defense)
	var foe: UnitActor = hud.enemy_actor
	for e: Dictionary in (JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary)["enemies"]:
		var eid: String = str(e["id"])
		if not only.is_empty() and not only.has(eid): continue
		fsm.start_expedition_node(hid, {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": eid}, RunEffects.build([], {}, "NONE"), {})
		hud.sync_combat_actors()
		for i: int in range(100): await process_frame
		for atk: Dictionary in e["attacks"] as Array:
			if atk.has("reactTo"): continue
			var hits: Array = atk["hits"] as Array
			var still: Array[int] = await _turn(atk, [])
			pause_at = int((hits[0] as Dictionary)["impactTimeMs"]) - 250
			var after_pause: Array[int] = await _turn(atk, [])
			ok(after_pause == still or range(still.size()).all(func(i: int) -> bool: return absi(after_pause[i] - still[i]) <= 8), "%s after a pause: the blows land from %s, otherwise %s" % [atk["id"], after_pause, still])
			for n: int in range(tries + 3):
				var presses: Array = []
				for i: int in hits.size():
					if n == 0: presses.append([i, -400, "PARRY"])          # always too early
					elif n == 1: presses.append([i, -60, "PARRY"])         # well timed, the red ones too
					elif n == 2: presses.append([i, -215, "PARRY"])        # as early as a parry counts, while he still walks in
					elif randf() < 0.85:
						presses.append([i, randi_range(-520, 170), "PARRY" if randf() < 0.8 else "DODGE"])
						if randf() < 0.25: presses.append([i, int(presses[-1][1]) + randi_range(40, 200), "PARRY"])
				var got: Array[int] = await _turn(atk, presses)
				var early: Array = good.duplicate()   # a blow met before it lands rocks him back at once
				var tag: String = "%s %s" % [atk["id"], presses]
				ok(got.size() >= hits.size() - 1 or good.has(got.size()), "%s: only %d of %d blows came" % [tag, got.size(), hits.size()])
				for i: int in mini(got.size(), still.size()):
					ok(got[i] != NOT_AT_IT or i in early, "%s: blow %d without its clip" % [tag, i])
					ok(got[i] == NOT_AT_IT or i in early or absi(got[i] - still[i]) <= 8, "%s: blow %d from %d, standing still %d" % [tag, i, got[i], still[i]])
				for i: int in hits.size():
					var mine: Array = hurts.filter(func(h: Dictionary) -> bool: return int(h["i"]) == i)
					if i < got.size() or not good.has(hits.size()): ok(mine.size() + good.count(i) == 1 or i >= got.size(), "%s: blow %d settled %d times" % [tag, i, mine.size() + good.count(i)])
					var due: int = int((hits[i] as Dictionary).get("lateMs", TimingController.TOUCH_MS))
					for h: Dictionary in mine:
						ok(int(h["at"]) >= -17, "%s: blow %d costs HP %d ms before it lands" % [tag, i, -int(h["at"])])
						ok(int(h["at"]) <= due + 34, "%s: blow %d costs HP %d ms after it lands" % [tag, i, int(h["at"])])
				ok(absf(foe.position.x - foe._home_pos.x) < 3.0, "%s: the enemy ends %d px from home" % [tag, roundi(foe.position.x - foe._home_pos.x)])
	print("MISSTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)
