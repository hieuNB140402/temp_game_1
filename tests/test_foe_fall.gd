extends SceneTree
## A beaten enemy's death is seen to its end before the next enemy comes in: after a quick pick, in the modes that go on by themselves, whatever
## killed him, the same enemy twice in a row, and while the fight is paused; and nothing waits once he is gone. Needs --fixed-fps 60.
##   PART=<case,...> runs only these (see CASES)

const CASES: Array[String] = ["pick", "burn", "counter", "twins", "slow", "paused", "abyss", "survival", "bossrush", "treasure"]

var fails: int = 0
var checks: int = 0
var em: Node
var sc: Node
var hud: BattleHUD
var fsm: BattleFSM
var ov: ExpeditionOverlay


func chk(what: String, cond: bool) -> void:
	checks += 1
	if not cond: fails += 1
	print("%s %s" % ["ok  " if cond else "FAIL", what])


func _until(cond: Callable, most: int = 1500) -> int:
	var g: int = 0
	while not cond.call() and g < most: await process_frame; g += 1
	return g


func _my_turn() -> void: await _until(func() -> bool: return hud.decision_box.visible and UnitEntrance.of(hud.enemy_actor) == null)


func _open() -> void:
	sc = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(8): await process_frame
	hud = sc.get_node("HUD") as BattleHUD; fsm = hud.fsm; ov = hud._exp_overlay


func _close() -> void:
	em.set("active_run", false)
	sc.queue_free()
	for i: int in range(4): await process_frame


## The campaign, its first two nodes fights against these two.
func _stage(first: String, second: String) -> void:
	em.call("start_stage_expedition", 2, 2)
	var nodes: Array = em.get("nodes") as Array
	for i: int in range(2):
		var n: Dictionary = (nodes[0] as Dictionary).duplicate(true)
		n["enemyId"] = [first, second][i]
		nodes[i] = n
	await _open()
	await _my_turn()


func _kill() -> void:
	fsm.player_hp = fsm.player_max_hp; fsm.enemy_shield = 0; fsm.enemy_hp = 1
	fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
	await _until(func() -> bool: return fsm.current_state == BattleFSM.State.BATTLE_VICTORY)


## Follows the fallen one until he makes room: how much of his death was not seen (s), and how long his place stayed empty after it. `tick` runs once a frame.
func _fall(tick: Callable = Callable()) -> Dictionary:
	var rig: CutoutRig = hud.enemy_actor.rig_view().rig
	var secs: float = rig.duration("defeated")
	var seen: float = 0.0
	var late: int = 0
	var g: int = 0
	while g < 1500 and is_instance_valid(rig) and not rig.is_queued_for_deletion() and rig.current == "defeated" and hud.enemy_actor.visible:
		seen = rig.time if rig.playing else secs
		if not rig.playing: late += 1
		if tick.is_valid(): tick.call()
		await process_frame
		g += 1
	return {"cut": secs - seen, "late": float(late) / 60.0, "came": g < 1500}


## The next one is not seen for a moment before his own entrance begins (the owner saw him stand there, vanish and come in).
func _comes(what: String) -> void:
	var a: UnitActor = hud.enemy_actor
	await _until(func() -> bool: return UnitEntrance.of(a) != null, 300)
	var e: UnitEntrance = UnitEntrance.of(a)
	var early: int = 0
	var frames: int = 0
	var astray: float = 0.0
	while e != null and is_instance_valid(e) and not e.is_queued_for_deletion():
		var begun: bool = a.current_pose == UnitEntrance.CLIP
		if (not begun or e._t < e._hidden) and a.visible and a.modulate.a * a.visual_root.modulate.a > 0.01: early += 1
		if begun: astray = maxf(astray, a.position.distance_to(a._home_pos + UnitEntrance._along(e._path, e._t)))
		frames += 1
		await process_frame
	chk("%s: %s is not seen before he comes in (%d frames, entrance %d)" % [what, a.unit_id, early, frames], early == 0 and frames > 10)
	chk("... and comes along his own path only (%.0f px off), whole at the end" % astray, astray < 1.0 and a.modulate.a * a.visual_root.modulate.a > 0.99 and a.position.distance_to(a._home_pos) < 1.0)


func _judge(what: String, f: Dictionary, empty_most: float = 0.3) -> void:
	chk("%s: his death is seen to its end (%.2f s cut)" % [what, f["cut"]], bool(f["came"]) and float(f["cut"]) < 0.05)
	if empty_most > 0.0: chk("%s: then the next one comes at once (%.2f s)" % [what, f["late"]], float(f["late"]) < empty_most)


## A tap on the first card the moment it is there.
func _pick_fast() -> void:
	if ov._sheet.is_open() and not ov._blessing_choices.is_empty(): ov._on_pick_blessing(str(ov._blessing_choices[0]["id"])); ov._blessing_choices = []


func _initialize() -> void:
	await process_frame; await process_frame
	em = root.get_node("ExpeditionManager")
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://foe_fall_%d.dat" % OS.get_process_id(); sm.reset_save()
	root.size = Vector2i(1080, 1920)
	var want: PackedStringArray = OS.get_environment("PART").split(",", false)
	for c: String in CASES:
		if want.is_empty() or want.has(c): await call("_case_" + c)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(str(sm.save_path)))
	print("FALLTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)


func _case_pick() -> void:
	for id: String in ["enemy_gargoyle", "enemy_malvok", "enemy_vaelor", "enemy_veyrath", "enemy_azkarn", "enemy_sunpiercer"]:
		await _stage(id, "enemy_spearman")
		await _kill()
		_judge("a quick pick after %s" % id, await _fall(_pick_fast))
		await _my_turn()
		chk("... and the next fight goes on", fsm.current_state == BattleFSM.State.PLAYER_DECISION and str(fsm.enemy_data["id"]) == "enemy_spearman" and hud.enemy_actor.visible and hud.enemy_actor.modulate.a > 0.99)
		await _close()


func _case_burn() -> void:
	await _stage("enemy_vaelor", "enemy_spearman")
	fsm.enemy_shield = 0; fsm.enemy_hp = 1
	(fsm._statuses["enemy"] as Array).append({"type": "BURN", "damagePerTurn": 60, "duration": 3})
	fsm.skip_turn()
	await _until(func() -> bool: return fsm.current_state == BattleFSM.State.BATTLE_VICTORY)
	_judge("killed by a burn", await _fall(_pick_fast))
	await _close()


func _case_counter() -> void:
	await _stage("enemy_malvok", "enemy_spearman")
	fsm.skip_turn()
	await _until(func() -> bool: return fsm.current_state == BattleFSM.State.ENEMY_TELEGRAPH)
	fsm.enemy_shield = 0; fsm.enemy_hp = 1
	fsm.change_state(BattleFSM.State.PLAYER_COUNTERATTACK)
	await _until(func() -> bool: return fsm.current_state == BattleFSM.State.BATTLE_VICTORY)
	_judge("killed by a counter", await _fall(_pick_fast))
	await _close()


func _case_twins() -> void:
	await _stage("enemy_gargoyle", "enemy_gargoyle")
	await _kill()
	_judge("the same enemy twice", await _fall(_pick_fast))
	await _comes("the campaign")
	await _my_turn()
	chk("... stands there whole", hud.enemy_actor.current_pose == "idle" and hud.enemy_actor.visual_root.modulate.a > 0.99)
	await _close()


## Whoever takes his time over the cards waits for nothing.
func _case_slow() -> void:
	await _stage("enemy_gargoyle", "enemy_spearman")
	await _kill()
	for i: int in range(300): await process_frame
	ov._on_pick_blessing(str(ov._blessing_choices[0]["id"]))
	chk("a slow pick: the next fight begins with the tap", fsm.current_state != BattleFSM.State.BATTLE_VICTORY and str(fsm.enemy_data["id"]) == "enemy_spearman")
	await _close()


func _case_paused() -> void:
	await _stage("enemy_veyrath", "enemy_spearman")
	await _kill()
	await _until(func() -> bool: return ov._sheet.is_open())
	_pick_fast()
	for i: int in range(10): await process_frame
	paused = true
	for i: int in range(300): await process_frame
	chk("a pause holds his death and the next one", str(fsm.enemy_data["id"]) == "enemy_veyrath")
	paused = false
	_judge("after a pause", await _fall())
	await _close()


func _case_abyss() -> void:
	em.call("start_abyss", 7)
	await _open(); await _my_turn()
	for i: int in range(5):   # the fifth floor ends in the milestone's board, which stands in his place
		await _kill()
		var early: Array[bool] = [false]
		_judge("Abyss floor %d" % (i + 1), await _fall(func() -> void:
			if ov._board.is_open():
				if hud.enemy_actor.rig_view().rig.playing: early[0] = true
				ov._board.dismiss(); ov._step_to_next_node()), 0.0)
		chk("... no board over a dying enemy", not early[0])
		await _comes("Abyss floor %d" % (i + 2))
		await _my_turn()
	await _close()


func _case_survival() -> void:
	em.call("start_survival", 41)
	await _open(); await _my_turn()
	await _kill()
	_judge("Survival", await _fall())
	await _comes("Survival")
	await _close()


func _case_bossrush() -> void:
	em.call("start_bossrush", "NORMAL", 3)
	await _open(); await _my_turn()
	await _kill()
	_judge("Boss Rush, spoils taken at once", await _fall(func() -> void: if ov._sheet.is_open(): ov._on_pick_blessing("br_rest")), 0.0)
	await _comes("Boss Rush")
	await _close()


func _case_treasure() -> void:
	em.call("start_treasure", 1, 7)
	var tr: TreasureRun = em.get("treasure") as TreasureRun
	await _open()
	tr.goto(str(tr.choices()[0]))
	TreasureOverlay.enter(ov, str(tr.choices()[0]) if tr.pending().is_empty() else tr.pending())
	(ov.get_node("TreasureMap") as CanvasItem).visible = false
	await _my_turn()
	await _kill()
	_judge("Treasure, the next room at once", await _fall(func() -> void:
		var m: CanvasItem = ov.get_node("TreasureMap") as CanvasItem
		if m.visible and tr.pending().is_empty(): m.visible = false; tr.goto(str(tr.choices()[0])); TreasureOverlay.enter(ov, tr.pending())), 0.0)
	await _close()
