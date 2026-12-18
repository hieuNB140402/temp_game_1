extends SceneTree
## The Endless Abyss on screen, for review: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s tools/modes/abyss_shot.gd -- <out dir> [scene...]
## Every scene plays the real game on a temp save (1-10 cleared) and saves each frame to <out>/<scene>/f_###.png:
##   modes      the Modes tab, the Abyss card shut, then open with a record
##   deepens    floor 16: the strip and the call of the rule that joins there
##   eruption   Burning Floor (Infernal Ground): a strike parried, then the ground erupts and the hero dodges
##   echo       Void Whispers: a feint and an echo on one attack
##   milestone  floor 5 won: loot, the milestone choice, then the Curse cards
##   fall       floor 8 lost: the fall, then the run's summary

const SCENES: PackedStringArray = ["modes", "deepens", "eruption", "echo", "milestone", "fall"]

var sm: Node
var em: Node
var fsm: BattleFSM
var out: String


func _snap(path: String) -> void:
	root.get_viewport().get_texture().get_image().save_png(path)


func _frames(dir: String, n: int, start: int = 0) -> int:
	for k: int in range(n):
		await process_frame
		_snap("%s/f_%03d.png" % [dir, start + k])
	return start + n


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var only: PackedStringArray = args.slice(1)
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	em = root.get_node("ExpeditionManager")
	sm.save_path = "user://abyss_shot_tmp.dat"
	for s: String in SCENES:
		if not only.is_empty() and not only.has(s): continue
		var dir: String = out + "/" + s
		DirAccess.make_dir_recursive_absolute(dir)
		print("SCENE ", s)
		await call("_sc_" + s, dir)
		if current_scene != null: current_scene.queue_free(); current_scene = null
		for i: int in range(5): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()


func _save(cleared: bool) -> void:
	sm.reset_save()
	sm.data["roster"]["selectedHeroId"] = "hero_hellfire_samurai"
	if cleared: sm.data["progression"]["clearedStages"]["1:10"] = true


func _sc_modes(dir: String) -> void:
	_save(false)
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	home.call("switch_tab", "MODES")
	await _frames(dir, 20, 0)
	_snap(dir + "/shut.png")
	sm.data["progression"]["clearedStages"]["1:10"] = true
	AbyssRun.store()["bestFloor"] = 23
	home.call("switch_tab", "MODES")
	await _frames(dir, 20, 20)
	_snap(dir + "/open.png")


## An Abyss run on `floor` (the floors before it won for real: loot, records, milestones), with these Curses, in the battle scene.
func _abyss_battle(floor: int, curses: Array) -> void:
	_save(true)
	em.call("start_abyss", 7)
	var ab: AbyssRun = em.get("abyss") as AbyssRun
	for f: int in range(1, floor):
		ab.on_clear(ab.role_of(f))
		em.call("advance_to_next_node")
	for c: Variant in curses: ab.take_curse(str(c))
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	for i: int in range(45): await process_frame
	for n: Node in sc.find_children("*", "BattleFSM", true, false): fsm = n as BattleFSM
	print("  floor ", ab.floor_num, " enemy ", fsm.enemy_data.get("id"), " rules ", ab.rules.map(func(r: Dictionary) -> String: return str(r.get("id", ""))), " curses ", ab.curses.size())


func _overlay() -> ExpeditionOverlay:
	for n: Node in current_scene.find_children("*", "ExpeditionOverlay", true, false): return n as ExpeditionOverlay
	return null


func _wait_state(st: int, limit: int = 600) -> void:
	var g: int = 0
	while fsm.current_state != st and g < limit:
		await process_frame
		g += 1


func _first_attack() -> Dictionary:
	return ((fsm.enemy_data.get("attacks", []) as Array)[0] as Dictionary).duplicate(true)


## Plays the hero's basic attack and the enemy's answer, tapping each hit as `plan` says (by index, the last repeats): PARRY / DODGE / NONE.
func _turn(dir: String, plan: Array, start: int = 0, limit: int = 300) -> int:
	fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
	var f: int = start
	var tapped: Dictionary = {}
	var seen_enemy: bool = false
	while f < start + limit:
		await process_frame
		_snap("%s/f_%03d.png" % [dir, f]); f += 1
		var st: int = fsm.current_state
		if st in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]: seen_enemy = true
		if seen_enemy and st == BattleFSM.State.PLAYER_DECISION: break
		if st in [BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.REVIVE_PROMPT]: break
		if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var hits: Array = fsm.active_attack.get("hits", [])
		var i: int = fsm.hit_index
		if i >= hits.size() or tapped.has(i): continue
		var want: String = str(plan[mini(i, plan.size() - 1)])
		if fsm._state_elapsed_ms >= int((hits[i] as Dictionary).get("impactTimeMs", 0)) - 20:
			tapped[i] = true
			if want != "NONE": print("  hit ", i, " ", want, " -> ", fsm.submit_defense_tap(want).get("result"), " at ", f)
	return f


func _sc_deepens(dir: String) -> void:
	await _abyss_battle(16, [])
	AbyssOverlay.announce(_overlay())
	await _frames(dir, 75)


func _sc_eruption(dir: String) -> void:
	await _abyss_battle(12, ["cu_burning_floor"])
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = fsm.enemy_max_hp
	fsm.active_attack = RunRules._with_eruption(fsm.moves.shaped(fsm, _first_attack()), fsm.run_fx.first("hazard"))
	var f: int = await _turn(dir, _plan())
	await _frames(dir, 20, f)


func _sc_echo(dir: String) -> void:
	await _abyss_battle(12, ["cu_void"])
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = fsm.enemy_max_hp
	var rng := RandomNumberGenerator.new(); rng.seed = 3
	fsm.active_attack = RunRules._with_echo(RunRules._with_feint(fsm.moves.shaped(fsm, _first_attack()), rng))
	print("  hits ", (fsm.active_attack["hits"] as Array).map(func(h: Dictionary) -> String: return "%d%s%s" % [int(h.get("impactTimeMs", 0)), " feint" if h.has("feintOffsetMs") else "", " echo" if h.get("echo", false) else ""]))
	var f: int = await _turn(dir, _plan())
	await _frames(dir, 20, f)


## Parry what can be parried, dodge the rest.
func _plan() -> Array:
	var plan: Array = []
	for h: Variant in fsm.active_attack["hits"]: plan.append("PARRY" if bool((h as Dictionary).get("canParry", true)) else "DODGE")
	return plan


func _press(label_part: String) -> bool:
	for b: Node in current_scene.find_children("*", "Button", true, false):
		var btn: Button = b as Button
		var s: String = btn.text
		for l: Node in btn.find_children("*", "Label", true, false): s += " " + (l as Label).text
		if btn.is_visible_in_tree() and s.to_upper().contains(label_part):
			btn.pressed.emit()
			return true
	return false


func _sc_milestone(dir: String) -> void:
	await _abyss_battle(5, [])
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.enemy_hp = 1
	var f: int = await _turn(dir, ["PARRY"])
	f = await _frames(dir, 110, f)
	_snap(dir + "/choice.png")
	print("  curse button ", _press("TAKE A CURSE"))
	f = await _frames(dir, 40, f)
	_snap(dir + "/curses.png")
	print("  back ", _press("BACK"))
	f = await _frames(dir, 30, f)
	_snap(dir + "/back.png")
	print("  curse again ", _press("TAKE A CURSE"))
	f = await _frames(dir, 30, f)
	print("  pick ", _press("HASTENED") or _press("VOID") or _press("IRON") or _press("WRATH") or _press("BURNING") or _press("BRITTLE") or _press("WITHERED") or _press("RESPITE") or _press("FROZEN"))
	f = await _frames(dir, 80, f)


func _sc_fall(dir: String) -> void:
	await _abyss_battle(8, [])
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.player_hp = 1
	var f: int = await _turn(dir, ["NONE"])
	f = await _frames(dir, 30, f)
	_snap(dir + "/second_wind.png")
	print("  accept defeat ", _press("ACCEPT DEFEAT"))
	f = await _frames(dir, 60, f)
	_snap(dir + "/fallen.png")
	print("  leave button ", _press("LEAVE"))
	f = await _frames(dir, 30, f)
	_snap(dir + "/summary.png")
