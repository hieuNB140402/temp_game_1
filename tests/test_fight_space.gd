extends SceneTree
## The space between the fighters (2026-12-24). In a real battle scene: every blow of a combo lands from the distance it lands from when the hero just stands there, with the
## enemy's own clip at its blow, whatever the hero does (parry, dodge, a reflected wound) and whatever skill he used just before; and a leap cut by a second press ends on the floor.
## Env SPACE=<enemy id,...> plays only those, HERO=<hero id> the skills of that hero (default Aldric). Needs --fixed-fps 60.

const PLANS: Array[String] = ["P", "D", "PH", "HP", "R", "J"]   # one letter a hit (the last repeats); R: a parry that also wounds the enemy, J: a dodge and a second press in the air
const NOT_AT_IT: int = -9999   # a distance under 0 is a blow from behind the hero (Azkarn's A Missed Beat)
var fails: int = 0
var checks: int = 0
var hud: BattleHUD
var fsm: BattleFSM


func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		if fails <= 30: print("FAIL ", what)


func _wound(n: int) -> void:
	fsm.enemy_hp -= n
	root.get_node("EventBus").emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)


## Plays `atk` (after the skill `sid`, if any): the distance at each blow, NOT_AT_IT when the enemy's clip was not at it.
func _turn(atk: Dictionary, plan: String, sid: String = "") -> Array[int]:
	fsm.player_hp = fsm.player_max_hp; fsm.enemy_max_hp = 9000000; fsm.enemy_hp = 9000000; fsm.enemy_max_break = 9000000; fsm.enemy_break = 0; fsm.player_ap = fsm.player_max_ap; fsm.enemy_phase = 1
	fsm.active_attack = atk.duplicate(true)
	if sid.is_empty(): fsm.skip_turn()
	elif not fsm.submit_player_action(sid): return []
	var out: Array[int] = []
	var done: int = -1
	var g: int = 0
	var seen: bool = false
	while g < 2400:
		await process_frame; g += 1
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION:
			if seen: break
			fsm.skip_turn()   # the skill earned another action
		if str(fsm.active_attack.get("id", "")) != str(atk["id"]): done = -1; continue   # a reaction (the Thrown Lock)
		if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE or fsm.hit_index == done or fsm.hit_index >= (atk["hits"] as Array).size(): continue
		var hit: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index] as Dictionary
		if fsm._state_elapsed_ms < int(hit["impactTimeMs"]): continue
		seen = true
		done = fsm.hit_index
		var rv: RigView = hud.enemy_actor.rig_view()
		var at_blow: bool = not hit.has("clip") or rv.rig.current == str(hit["clip"])
		if not at_blow and fsm.hit_index + 1 < (atk["hits"] as Array).size():   # the next blow's clip may take over right after this one (the Skullbeak's third dive, 20 ms)
			var nx: Dictionary = (fsm.active_attack["hits"] as Array)[fsm.hit_index + 1] as Dictionary
			at_blow = nx.has("clip") and rv.rig.current == str(nx["clip"]) and (str(atk.get("approach", "")) == "none" or absf(float(nx["impactTimeMs"]) - rv.hit_time(str(nx["clip"])) * 1000.0 - float(hit["impactTimeMs"])) <= 34.0)   # a caster whose wave is on its way may already swing for the next one (the Black Tide Caller)
		out.append(roundi(hud.enemy_actor.position.x - hud.hero_actor._home_pos.x - _since(hit)) if at_blow else NOT_AT_IT)
		var c: String = plan[mini(done, plan.length() - 1)]
		if c in ["P", "R"] and not bool(hit.get("canParry", true)): c = "D"
		match c:
			"P": hud._submit_defense("PARRY")
			"D": hud._submit_defense("DODGE")
			"R":
				hud._submit_defense("PARRY")
				if fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: _wound(50)
			"J":
				hud._submit_defense("DODGE")
				for i: int in range(6): await process_frame
				hud._submit_defense("PARRY")
				if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: hud.hero_actor.play_parry_dodge(true)   # the last blow: the press still moves him
	var calm: int = 0
	g = 0
	while calm < 75 and g < 9000:   # the longest hop home; and the clash's slow motion runs on real time, which a headless run outpaces
		await process_frame; g += 1
		calm = calm + 1 if Engine.time_scale >= 1.0 else 0
	return out


## How far a written way ("path") has carried him since the blow: a picture falls up to 17 ms after it, and the king moves 28 pt within 25 ms of the last blow of his grab.
func _since(hit: Dictionary) -> float:
	if not hit.has("path"): return 0.0
	var dir: EnemyMoveDirector = hud.find_children("*", "EnemyMoveDirector", true, false)[0]
	var at: Array[float] = [0.0, dir._clock.now - dir._path_t0]
	var x: Array[float] = []
	for t: float in at:
		var way: Array = hit["path"] as Array
		var i: int = 0
		while i < way.size() - 2 and float(way[i + 1][0]) <= t: i += 1
		x.append(lerpf(float(way[i][1]), float(way[i + 1][1]), clampf(inverse_lerp(float(way[i][0]), float(way[i + 1][0]), t), 0.0, 1.0)))
	return x[1] - x[0] if absf(at[1]) < 0.06 else 0.0


## Every hit dodged as early as it can be (TimingController.dodge_reach_ms): how far the hero is from his place as each blow comes through.
func _early(atk: Dictionary) -> Array[int]:
	fsm.player_hp = fsm.player_max_hp; fsm.enemy_max_hp = 9000000; fsm.enemy_hp = 9000000; fsm.enemy_max_break = 9000000; fsm.enemy_break = 0; fsm.enemy_phase = 1
	fsm.active_attack = atk.duplicate(true)
	fsm.skip_turn()
	var out: Array[int] = []
	var hits: Array = atk["hits"] as Array
	var home: Vector2 = hud.hero_actor._home_pos
	var g: int = 0
	while out.size() < hits.size() and g < 2400:
		await process_frame; g += 1
		if fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE or fsm.hit_index != out.size(): continue
		var i: int = fsm.hit_index
		var due: int = int((hits[i] as Dictionary)["impactTimeMs"])
		var lead: int = fsm.timing.dodge_reach_ms(due, int((hits[i - 1] as Dictionary)["impactTimeMs"]) if i > 0 else -1) - 17
		if fsm._state_elapsed_ms < due - lead: continue
		var left: int = roundi(float(due - fsm._state_elapsed_ms) * 0.06)
		hud._submit_defense("DODGE")
		for k: int in range(left): await process_frame
		out.append(roundi(hud.hero_actor.position.distance_to(home)))
	for k: int in range(150): await process_frame
	return out


func _same(a: Array[int], b: Array[int]) -> bool:
	if a.is_empty() or a.size() > b.size(): return false
	for i: int in range(a.size()):   # a perfect dodge may end a combo early (Veyrath's Soul Eye)
		if a[i] == NOT_AT_IT or absi(a[i] - b[i]) > 6: return false
	return true


func _skills(v: Variant, hid: String, on: bool, out: Array) -> void:
	if v is Dictionary:
		var here: bool = on or str((v as Dictionary).get("heroId", "")) == hid
		if here and (v as Dictionary).has("skillId") and not out.has(v["skillId"]): out.append(v["skillId"])
		for k: Variant in v: _skills(v[k], hid, here or str(k) == hid, out)
	elif v is Array:
		for x: Variant in v: _skills(x, hid, on, out)


func _initialize() -> void:
	await process_frame
	var hid: String = OS.get_environment("HERO") if not OS.get_environment("HERO").is_empty() else "hero_aldric_veyr"
	var only: PackedStringArray = OS.get_environment("SPACE").split(",", false)
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://space_tmp_%s.dat" % (hid + OS.get_environment("SPACE")).md5_text().left(6); sm.reset_save()
	root.size = Vector2i(1080, 2160)
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 1); em.set("node_index", 0); em.set("contract_prompted_for_node", 0)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(20): await process_frame
	hud = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	fsm = hud.fsm
	hud.hero_actor.setup_unit(hid, true)
	var hero: UnitActor = hud.hero_actor
	var tree: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/skill_tree.json"))
	for e: Dictionary in (JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary)["enemies"]:
		var eid: String = str(e["id"])
		if not only.is_empty() and not only.has(eid): continue
		fsm.start_expedition_node(hid, {"chapter": 0, "stage": 0, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": eid}, RunEffects.build([], {}, "NONE"), {})
		hud.sync_combat_actors()
		for i: int in range(100): await process_frame
		var walker: Dictionary = {}
		for atk: Dictionary in e["attacks"] as Array:
			if atk.has("reactTo"): continue
			var still: Array[int] = await _turn(atk, "H")
			if (walker.is_empty() or bool((atk["hits"][0] as Dictionary).get("early", false))) and str(atk.get("approach", "walk")) != "none": walker = atk
			var away: Array[int] = await _early(atk)
			ok(away.size() == (atk["hits"] as Array).size() and range(away.size()).all(func(i: int) -> bool: return away[i] >= mini(40, maxi(15, floori(float((atk["hits"][i] as Dictionary).get("push", atk.get("push", 80))) * 0.5) - 1))), "%s: dodged as early as can be, the hero is still away when each blow comes %s" % [atk["id"], away])
			ok(hero.position.distance_to(hero._home_pos) < 3.0, "%s: back home after the early dodges" % atk["id"])
			for plan: String in PLANS:
				if plan == "PH" and (atk["hits"] as Array).size() < 2 or plan == "HP" and (atk["hits"] as Array).size() < 2: continue
				var got: Array[int] = await _turn(atk, plan)
				if plan != "J": ok(_same(got, still), "%s %s: the blows land from %s, standing still %s" % [atk["id"], plan, got, still])
				ok(absf(hero.position.y - hero._home_pos.y) < 1.0 and absf(hero.visual_root.position.y) < 1.0, "%s %s: the hero stays %d px in the air" % [atk["id"], plan, roundi(hero._home_pos.y - hero.position.y)])
				ok(absf(hero.position.x - hero._home_pos.x) < 3.0, "%s %s: the hero is %d px off" % [atk["id"], plan, roundi(hero.position.x - hero._home_pos.x)])
		if walker.is_empty(): continue
		var ids: Array = [str(fsm.hero_data["basicAttackId"])]
		_skills(tree, hid, false, ids)
		fsm.hero_data["skillIds"] = ids
		var base: Array[int] = await _turn(walker, "H")
		for sid: String in ids:
			var after: Array[int] = await _turn(walker, "H", sid)
			if after.is_empty(): continue
			ok(_same(after, base), "%s after %s: the blows land from %s, otherwise %s" % [walker["id"], sid, after, base])
			ok(hero.position.distance_to(hero._home_pos) < 3.0, "after %s the hero is %s off" % [sid, hero.position - hero._home_pos])
	print("SPACETEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)
