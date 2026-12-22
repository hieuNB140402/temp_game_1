extends "res://tools/modes/abyss_shot.gd"
## Survival Arena on screen, for review: godot --path <proj> --resolution 540x960 --fixed-fps 30 -s tools/modes/survival_shot.gd -- <out dir> [scene...]
## Every scene plays the real game on a temp save (3-5 cleared) and saves each frame to <out>/<scene>/f_###.png:
##   modes    the Modes tab before 3-5 (the Survival card locked), then open (ENTER, the week's milestones, the countdown)
##   field    ENTER: wave 1 walks in, Guarded (its call, the glints, the icon on its card), then the card held open
##   guard    Guarded and Swift: a basic attack soaked (GUARDED -60%), its quick turn parried (the echoes), then the Break: GUARD BROKEN
##   regen    Regenerating and Furious, just over half HP: a basic attack, its turn starts with REGENERATES, its fiery hits parried
##   hex      Hexing and Swift: its first hit lands (HEXED -1 AP, the Bleed), the rest parried
##   clear    it falls: WAVE 1 CLEARED, HP back, wave 2 walks in with its own affix
##   boss     wave 10: Veyrath with three affixes, the card held; it falls: the milestone flies in, then the pick
##   fall     the hero falls: the Second Wind declined, FALLEN AT WAVE n, again or Home

const SURV_SCENES: PackedStringArray = ["modes", "field", "guard", "regen", "hex", "clear", "boss", "fall"]


func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	out = args[0]
	var only: PackedStringArray = args.slice(1)
	await process_frame
	await process_frame
	sm = root.get_node("SaveManager")
	em = root.get_node("ExpeditionManager")
	sm.save_path = "user://survival_shot_tmp.dat"
	for s: String in (only if not only.is_empty() else SURV_SCENES):
		var dir: String = out + "/" + s
		DirAccess.make_dir_recursive_absolute(dir)
		print("SCENE ", s)
		await call("_sv_" + s, dir)
		if current_scene != null: current_scene.queue_free(); current_scene = null
		for i: int in range(5): await process_frame
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("ALL DONE")
	quit()


func _sv_save(ch: int = 3, st: int = 5) -> void:
	_save(false)
	for v: Variant in root.get_node("DataManager").call("get_all_stages") as Array:
		var s: Dictionary = v as Dictionary
		if int(s["chapter"]) < ch or (int(s["chapter"]) == ch and int(s["stage"]) <= st): sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true


## A run at wave `w` whose enemy has the affixes `ids`, in the battle scene.
func _sv_battle(w: int = 1, ids: Array = ["GUARD"]) -> void:
	em.call("start_survival", 41)
	var r: SurvivalRun = em.get("survival") as SurvivalRun
	r.wave = w
	var n: Dictionary = r.node()
	var list: Array = []
	for id: Variant in ids:
		for a: Variant in SurvivalRun.cfg()["affixes"] as Array:
			if str((a as Dictionary)["id"]) == str(id): list.append(a)
	n["affixes"] = list
	(em.get("nodes") as Array)[0] = n
	var scn: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(scn); current_scene = scn
	for k: int in range(3): await process_frame
	for nd: Node in scn.find_children("*", "BattleFSM", true, false): fsm = nd as BattleFSM
	print("  wave ", w, " ", fsm.enemy_data.get("name"), " scale ", n["statScale"], " hp ", fsm.enemy_hp, " affixes ", ids)


## The enemy's HP set by hand, and the card's bar with it.
func _enemy_hp(v: int) -> void:
	fsm.enemy_hp = v
	var hud: BattleHUD = _overlay()._hud as BattleHUD
	hud._enemy_fx.reset(v); hud._prev_enemy_hp = v
	root.get_node("EventBus").emit_signal("unit_hp_changed", false, v, fsm.enemy_max_hp)


func _sv_modes(dir: String) -> void:
	_sv_save(3, 4)
	var home: Node = load("res://scenes/home/MainHome.tscn").instantiate()
	root.add_child(home); current_scene = home
	for i: int in range(30): await process_frame
	home.call("switch_tab", "MODES")
	var modes: ModesTab = home.get("modes_view") as ModesTab
	for i: int in 3: await process_frame
	for s: Node in modes.find_children("*", "ScrollContainer", true, false): (s as ScrollContainer).scroll_vertical = 100000
	var f: int = await _frames(dir, 20, 0)
	_snap(dir + "/shut.png")
	_sv_save()
	modes.refresh()
	await process_frame
	for s: Node in modes.find_children("*", "ScrollContainer", true, false): (s as ScrollContainer).scroll_vertical = 100000
	f = await _frames(dir, 25, f)
	_snap(dir + "/open.png")


func _sv_field(dir: String) -> void:
	_sv_save()
	await _sv_battle(1, ["GUARD"])
	var f: int = await _frames(dir, 40, 0)
	_snap(dir + "/call.png")
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	f = await _frames(dir, 30, f)
	_snap(dir + "/field.png")
	StatusSheet.open(_overlay()._hud, true)
	f = await _frames(dir, 30, f)
	_snap(dir + "/hold.png")
	(_overlay()._hud.get_node("StatusSheet") as Node).queue_free()
	f = await _frames(dir, 10, f)


## The hero's basic attack, then whatever follows until the hero's next turn (the enemy's turn, or none when it is staggered); its hits
## parried, but the first `land` of them let through.
func _round(dir: String, start: int, land: int = 0) -> int:
	fsm.submit_player_action(str(fsm.hero_data.get("basicAttackId", "")))
	var f: int = start
	var tapped: Dictionary = {}
	var left: bool = false
	while f < start + 900:
		await process_frame
		_snap("%s/f_%03d.png" % [dir, f]); f += 1
		var st: int = fsm.current_state
		if st != BattleFSM.State.PLAYER_DECISION: left = true
		elif left: break
		if st in [BattleFSM.State.BATTLE_VICTORY, BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.REVIVE_PROMPT]: break
		if st != BattleFSM.State.ENEMY_HIT_RESOLVE: continue
		var hits: Array = fsm.active_attack.get("hits", [])
		var i: int = fsm.hit_index
		var key: String = "%s:%d" % [str(fsm.active_attack.get("id", "")), i]
		if i >= hits.size() or tapped.has(key): continue
		var h: Dictionary = hits[i] as Dictionary
		if fsm._state_elapsed_ms >= int(h.get("impactTimeMs", 0)) - 20:
			tapped[key] = true
			if tapped.size() <= land: continue
			var act: String = "PARRY" if bool(h.get("canParry", true)) else "DODGE"
			print("  hit ", i, " ", act, " -> ", fsm.submit_defense_tap(act).get("result"))
	return f


func _sv_guard(dir: String) -> void:
	_sv_save()
	await _sv_battle(2, ["GUARD", "SWIFT"])
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	var f: int = await _frames(dir, 30, 0)
	_snap(dir + "/idle.png")
	f = await _round(dir, f)
	_snap(dir + "/after_turn.png")
	fsm.enemy_break = fsm.enemy_max_break - 1
	root.get_node("EventBus").emit_signal("enemy_break_changed", fsm.enemy_break, fsm.enemy_max_break)
	f = await _round(dir, f)
	f = await _frames(dir, 20, f)
	_snap(dir + "/broken.png")


func _sv_regen(dir: String) -> void:
	_sv_save()
	await _sv_battle(3, ["REGEN", "FURY"])
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	_enemy_hp(roundi(float(fsm.enemy_max_hp) * 0.52))
	var f: int = await _frames(dir, 20, 0)
	_snap(dir + "/idle.png")
	f = await _round(dir, f)
	f = await _frames(dir, 10, f)
	_snap(dir + "/after.png")


func _sv_hex(dir: String) -> void:
	_sv_save()
	await _sv_battle(6, ["HEX", "SWIFT"])
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm._set_player_ap(4)
	var f: int = await _frames(dir, 16, 0)
	f = await _round(dir, f, 1)
	f = await _frames(dir, 20, f)
	_snap(dir + "/hexed.png")


func _sv_clear(dir: String) -> void:
	_sv_save()
	await _sv_battle(1, ["FURY"])
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.player_hp = roundi(float(fsm.player_max_hp) * 0.5); root.get_node("EventBus").emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)
	var f: int = await _frames(dir, 20, 0)
	_enemy_hp(1)
	f = await _round(dir, f)
	f = await _frames(dir, 30, f)
	_snap(dir + "/cleared.png")
	f = await _frames(dir, 45, f)
	_snap(dir + "/wave2.png")


func _sv_boss(dir: String) -> void:
	_sv_save()
	await _sv_battle(10, ["REGEN", "GUARD", "HEX"])
	var f: int = await _frames(dir, 40, 0)
	_snap(dir + "/boss_call.png")
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	f = await _frames(dir, 16, f)
	_snap(dir + "/boss_field.png")
	StatusSheet.open(_overlay()._hud, true)
	f = await _frames(dir, 24, f)
	_snap(dir + "/hold.png")
	(_overlay()._hud.get_node("StatusSheet") as Node).queue_free()
	_enemy_hp(1)
	f = await _round(dir, f)
	f = await _frames(dir, 30, f)
	_snap(dir + "/milestone.png")
	f = await _frames(dir, 40, f)
	_snap(dir + "/pick.png")


func _sv_fall(dir: String) -> void:
	_sv_save()
	await _sv_battle(3, ["FURY"])
	var r: SurvivalRun = em.get("survival") as SurvivalRun
	for w: int in [1, 2]: r.wave = w; r.on_clear()   # two waves behind: the record
	r.wave = 3
	await _wait_state(BattleFSM.State.PLAYER_DECISION)
	fsm.player_hp = 1
	var f: int = await _round(dir, 0, 9)
	f = await _frames(dir, 20, f)
	_snap(dir + "/second_wind.png")
	print("  give up ", _press("ACCEPT DEFEAT"))
	f = await _frames(dir, 40, f)
	_snap(dir + "/fallen.png")
