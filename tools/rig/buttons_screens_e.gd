extends "res://tools/rig/buttons_screens_base.gd"
## Phase 4A captures, part E: the Endless Abyss, Trial Tower and Bounty Hunt overlays inside the battle scene (81..89).
##   godot --path <copy> --resolution 1080x1920 --fixed-fps 30 -s tools/rig/buttons_screens_e.gd -- <out dir> [abyss trial bounty]
##   81 abyss_milestone (floor 5 won: the board with three tiles, RETREAT), 82 abyss_curses (the Curse cards), 83 abyss_fall (KEEP IT ALL [AD] / LEAVE),
##   84 abyss_summary (RETURN HOME), 85 trial_won (NEXT: FLOOR / RETURN HOME), 86 trial_fall (RETRY FLOOR), 87 trial_fall_no_tries (+1 TRY [AD]),
##   88 bounty_won (NEXT / RETURN HOME), 89 bounty_failed (RETRY / RETURN HOME)


func _tag() -> String: return "e"


func _groups() -> Array[String]: return ["abyss", "trial", "bounty"]


## The enemies of a mode are drawn from a seeded run; they are not forced here.
func _kill(fsm: BattleFSM) -> void:
	seed(11)   # rolls that use the global RNG (Blessing cards, loot) come out the same every run
	fsm.enemy_hp = 0
	fsm._enter_post_action_check()


func _fall(fsm: BattleFSM) -> void:
	fsm.player_hp = 0
	fsm._enter_post_action_check()
	await _wait(30)
	if fsm.current_state == BattleFSM.State.REVIVE_PROMPT: fsm.resolve_revive(false)


func _abyss_battle(floor_num: int) -> Node:
	rich_save()
	em.call("start_abyss", 7)
	var ab: AbyssRun = em.get("abyss") as AbyssRun
	for f: int in range(1, floor_num):
		ab.on_clear(ab.role_of(f))
		em.call("advance_to_next_node")
	return await make_battle(48)


func g_abyss() -> void:
	var sc: Node = await _abyss_battle(5)
	_kill(battle_fsm(sc))
	await _wait(130)
	snap(81, "abyss_milestone")
	(sc.find_child("EventTile_curse", true, false) as Button).pressed.emit()
	if not press(sc, "TAKE A CURSE"): missing("TAKE A CURSE")
	await _wait(44)
	snap(82, "abyss_curses")
	sc.queue_free()
	await _wait(6)
	sc = await _abyss_battle(8)
	await _fall(battle_fsm(sc))
	await _wait(60)
	snap(83, "abyss_fall")
	if not press(sc, "LEAVE"): missing("abyss LEAVE")
	await _wait(40)
	snap(84, "abyss_summary")


func _trial_battle(f: int) -> Node:
	rich_save()
	for k: int in range(1, f):
		TrialRun.begin(k)
		TrialRun.on_clear(k)
	em.call("start_trial", f)
	return await make_battle(48)


func g_trial() -> void:
	var sc: Node = await _trial_battle(2)
	_kill(battle_fsm(sc))
	await _wait(130)
	snap(85, "trial_won")
	sc.queue_free()
	await _wait(6)
	sc = await _trial_battle(4)
	await _fall(battle_fsm(sc))
	await _wait(60)
	snap(86, "trial_fall")
	sc.queue_free()
	await _wait(6)
	sc = await _trial_battle(4)
	for i: int in range(TrialRun.tries_left()): TrialRun.begin(4)   # the week's tries spent
	await _fall(battle_fsm(sc))
	await _wait(60)
	snap(87, "trial_fall_no_tries")


func _bounty_battle(i: int) -> Node:
	rich_save()
	BountyRun.on_clear(2)   # one of the three claimed already, so the board is not on its first poster
	em.call("start_bounty", i)
	return await make_battle(48)


func g_bounty() -> void:
	var sc: Node = await _bounty_battle(0)
	var w: BountyWatch = BountyOverlay.watch(overlay(sc))
	if w == null: missing("BountyWatch")
	else: w.conds.assign(w.conds.filter(func(c: Dictionary) -> bool: return not str(c["id"]) in ["execution", "perfects"]))   # a plain kill is enough
	_kill(battle_fsm(sc))
	await _wait(130)
	snap(88, "bounty_won")
	sc.queue_free()
	await _wait(6)
	sc = await _bounty_battle(1)
	await _fall(battle_fsm(sc))
	await _wait(80)
	snap(89, "bounty_failed")
