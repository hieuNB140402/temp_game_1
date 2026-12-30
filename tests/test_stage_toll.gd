extends SceneTree
## The HP a rule of the place takes (StageToll, StageTollHud): on screen it goes on the hero's own turn, after the enemy is home and the rule has shown itself, by the amounts of the
## data, before the skills come; without a screen at once.
##   godot --headless --fixed-fps 60 --path . -s tests/test_stage_toll.gd        (prints TOLLTEST pass=N fail=M)

const HERO: String = "hero_aldric_veyr"
var ok: int = 0
var bad: int = 0
var _sc: Node
var _hud: BattleHUD
var _fsm: BattleFSM
var _f: int = 0
var _log: Array[Dictionary] = []   # {at, what, hp, lost, home}
var _was: int = 0


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", name)


func _initialize() -> void:
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://test_toll_tmp.dat"
	sm.reset_save()
	for s: Dictionary in root.get_node("DataManager").call("get_all_stages"): sm.data["progression"]["clearedStages"]["%d:%d" % [int(s["chapter"]), int(s["stage"])]] = true
	root.get_node("EventBus").connect("unit_hp_changed", _on_hp)
	root.get_node("EventBus").connect("battle_state_changed", func(s: int) -> void: _note("state:%s" % BattleFSM.State.keys()[s]))
	await _order(2, "POISON_MIASMA", 0.02)
	await _order(5, "BLACK_FLAME", 0.01)
	await _corners()
	await _debuffs()
	await _valeria()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_toll_tmp.dat"))
	print("TOLLTEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _on_hp(me: bool, hp: int, _m: int) -> void:
	if me and hp < _was: _note("rule:" + _fsm.toll.paying if not _fsm.toll.paying.is_empty() else "hp", _was - hp)
	if me: _was = hp


func _note(what: String, lost: int = 0) -> void:
	_log.append({"at": _f, "what": what, "lost": lost, "hero": _fsm != null and _fsm.is_player_turn, "home": _hud != null and _hud.enemy_actor != null and _hud._turn_plate._all_home()})


func _find(what: String, from: int = 0) -> int:
	for i: int in range(from, _log.size()):
		if str(_log[i]["what"]) == what: return i
	return -1


func _open(ch: int, hero: String = HERO) -> void:
	if _sc != null: _sc.queue_free(); await process_frame
	(root.get_node("SaveManager").data["roster"] as Dictionary)["selectedHeroId"] = hero
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", ch, 1)
	var node: Dictionary = (em.get("nodes") as Array)[0] as Dictionary
	node["hpScale"] = 80.0; node["atkScale"] = 0.05
	_fsm = null; _hud = null; _log.clear(); _was = 0
	_sc = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(_sc); current_scene = _sc
	_fsm = _sc.find_children("*", "BattleFSM", true, false)[0]; _hud = _sc.find_children("*", "BattleHUD", true, false)[0]
	_fsm.force_crit_override = 0; _was = _fsm.player_hp


func _ready_turn(limit: int = 900) -> bool:   # until his skills are there
	for i: int in range(limit):
		if _hud.decision_box.visible and _fsm.current_state == BattleFSM.State.PLAYER_DECISION: return true
		await process_frame
		_f += 1
	return false


## One whole round, from SKIP to the next skills.
func _round() -> void:
	_log.clear(); _fsm.skip_turn()
	await process_frame
	chk("the skills come back", await _ready_turn())


func _order(ch: int, id: String, pct: float) -> void:
	await _open(ch)
	chk("%s: the first turn opens" % id, await _ready_turn())
	if id == "POISON_MIASMA": chk("the miasma takes its share on the first turn too", _fsm.player_max_hp - _fsm.player_hp == roundi(float(_fsm.player_max_hp) * pct))
	for n: int in [1, 2]:
		await _round()
		var share: int = maxi(1, roundi(float(_fsm.player_max_hp) * pct * float(n if ch == 5 else 1)))
		var turn: int = -1
		for i: int in _log.size(): if str(_log[i]["what"]) == "state:TURN_START" and bool(_log[i]["hero"]): turn = i
		var paid: int = _find("rule:" + id)
		var open: int = _find("state:PLAYER_DECISION")
		chk("%s %d: turn, HP, skills in that order (%d %d %d)" % [id, n, turn, paid, open], turn >= 0 and turn < paid and paid < open)
		if paid < 0 or turn < 0 or open < 0: continue
		chk("%s %d: the enemy is home as it goes" % [id, n], bool(_log[paid]["home"]))
		chk("%s %d: well after his last blow (%d frames)" % [id, n, int(_log[paid]["at"]) - int(_log[turn]["at"])], int(_log[paid]["at"]) - int(_log[turn]["at"]) >= 60)
		chk("%s %d: takes %d of %d" % [id, n, int(_log[paid]["lost"]), share], int(_log[paid]["lost"]) == share)
		chk("%s %d: the wait stays short (%d frames)" % [id, n, _f - int(_log[turn]["at"])], _f - int(_log[turn]["at"]) <= 130)
		chk("%s %d: once a turn" % [id, n], _log.filter(func(e: Dictionary) -> bool: return str(e["what"]).begins_with("rule:")).size() == 1)
	await process_frame
	chk("%s: no tint is left on him" % id, _hud.hero_actor.visual_root.modulate.is_equal_approx(Color.WHITE))


func _corners() -> void:
	await _open(5)
	await _ready_turn()
	_fsm.run_fx.sky.flames = 3
	# two rules in one turn
	var poison: Dictionary = (root.get_node("DataManager").call("get_mutator", "POISON_MIASMA") as Dictionary).duplicate(true)
	poison["mutator"] = "POISON_MIASMA"; poison["source"] = "MUTATOR"
	_fsm.run_fx.effects.append(poison)
	await _round()
	var a: int = _find("rule:BLACK_FLAME"); var b: int = _find("rule:POISON_MIASMA"); var open: int = _find("state:PLAYER_DECISION")
	chk("two rules take theirs one after the other", mini(a, b) >= 0 and maxi(a, b) < open and absi(int(_log[a]["at"]) - int(_log[b]["at"])) >= 20)
	# a burn of the enemy's: its own number, before the rules
	(_fsm._statuses["player"] as Array).append({"type": "BURN", "damagePerTurn": 7, "duration": 1})
	await _round()
	var burn: int = -1
	for i: int in _log.size(): if str(_log[i]["what"]) == "rule:BURN" and int(_log[i]["lost"]) == 7: burn = i
	chk("a burn goes apart from the rules", burn >= 0 and int(_log[burn]["at"]) + 30 <= int(_log[_find("rule:BLACK_FLAME")]["at"]))
	# the end of his HP
	_fsm.player_hp = 1; _was = 1
	var spare: float = _fsm.enemy_atk_scale
	_fsm._stunned["enemy"] = true
	await _round()
	chk("at 1 HP the rules take nothing and the turn opens (%d)" % _fsm.player_hp, _fsm.player_hp == 1 and _find("rule:POISON_MIASMA") < 0)
	_fsm.enemy_atk_scale = spare
	# a staggered enemy loses his turn: the rule still comes on the hero's
	_fsm.player_hp = _fsm.player_max_hp; _was = _fsm.player_hp
	_fsm._stunned["enemy"] = true
	await _round()
	chk("a staggered enemy: the miasma still takes its share", _find("rule:POISON_MIASMA") >= 0)
	_fsm._stunned["enemy"] = false
	# a stunned hero loses his turn after the toll, and nothing hangs
	_log.clear(); _fsm.skip_turn()
	while _fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: await process_frame
	_fsm._stunned["player"] = true
	await _ready_turn(1800)
	var first: int = _find("rule:POISON_MIASMA")
	chk("a stunned hero pays, loses the turn, and the fight goes on", first >= 0 and _find("state:ENEMY_TELEGRAPH", first) > first and _find("state:PLAYER_DECISION") > first)
	# the pause menu holds it
	_log.clear(); _fsm.skip_turn()
	while _fsm.toll.due.is_empty() or _fsm.toll._from < 0 or _fsm._state_elapsed_ms < _fsm.toll._from: await process_frame
	var hp: int = _fsm.player_hp
	paused = true
	for i: int in range(90): await process_frame
	chk("the pause menu holds the toll", _fsm.player_hp == hp)
	paused = false
	chk("and it goes on after it", await _ready_turn() and _fsm.player_hp < hp)
	# no screen
	var bare := BattleFSM.new()
	bare.auto_process = false
	root.add_child(bare)
	bare.start_expedition_node(HERO, {"chapter": 2, "stage": 1, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": "enemy_gargoyle", "hpScale": 5.0, "atkScale": 0.2, "shieldLayers": 0}, RunEffects.build([], {}, "POISON_MIASMA"), {}, 1.0)
	chk("without a screen it is taken at once", bare.current_state == BattleFSM.State.PLAYER_DECISION and bare.player_hp == bare.player_max_hp - roundi(float(bare.player_max_hp) * 0.02))
	bare.queue_free()


func _leave(f: BattleFSM, kinds: Array) -> void:
	var l: Array = f._statuses["player"] as Array
	if "BLEED" in kinds: l.append({"type": "BLEED", "damagePerTurn": 9, "duration": 2}); l.append({"type": "BLEED", "damagePerTurn": 4, "duration": 1})
	if "DAZE" in kinds: l.append({"type": "DAZE", "apLoss": 1, "damagePerTurn": 0, "duration": 2})
	if "FEAR" in kinds: l.append({"type": VeyrathNightfall.FEAR, "src": str(f.enemy_data["id"]), "vuln": 0.0, "ap": 2, "apDue": true, "damagePerTurn": 0, "duration": 3})


## What the enemy left on him: each by itself, before the rules, on his own turn, by the same amounts as ever.
func _debuffs() -> void:
	await _open(2)
	await _ready_turn()
	var drops: Array[Array] = []   # [frame, AP]
	var seen: Array[Array] = []
	_fsm.toll.shows.connect(func(id: String, _n: int) -> void: seen.append([_f, id]))
	root.get_node("EventBus").connect("player_ap_changed", func(ap: int, _m: int) -> void: drops.append([_f, ap]))
	_fsm._set_player_ap(5)
	_log.clear(); _fsm.skip_turn()
	while _fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: await process_frame; _f += 1
	_leave(_fsm, ["BLEED", "DAZE", "FEAR"])
	var ap: int = _fsm.player_ap
	drops.clear(); seen.clear()
	while _fsm.current_state != BattleFSM.State.TURN_START: await process_frame; _f += 1
	var began: int = _f
	chk("nothing is taken as the enemy's turn ends", _fsm.player_ap == ap and _find("rule:BLEED") < 0)
	chk("the skills come back", await _ready_turn())
	var bleed: int = _find("rule:BLEED"); var poison: int = _find("rule:POISON_MIASMA"); var open: int = _find("state:PLAYER_DECISION")
	chk("Daze, Fear, Bleed, then the rule, each shown once %s" % [seen], seen.map(func(x: Array) -> String: return x[1]) == ["DAZE", "FEAR", "BLEED", "POISON_MIASMA"])
	chk("Bleed: both cuts in one number, before the rule and the skills", bleed >= 0 and int(_log[bleed]["lost"]) == 13 and bleed < poison and poison < open)
	chk("he and the enemy are home", bleed >= 0 and bool(_log[bleed]["home"]))
	chk("the AP goes in two steps %s from %d" % [drops, ap], drops.size() == 2 and int(drops[0][1]) == ap - 1 and int(drops[1][1]) == ap - 3 and int(drops[1][0]) - int(drops[0][0]) >= 30)
	for i: int in range(3): chk("%s is seen %d frames before the next" % [seen[i][1], int(seen[i + 1][0]) - int(seen[i][0])], int(seen[i + 1][0]) - int(seen[i][0]) >= 50)
	chk("well after his last blow, and it stays short (%d, %d frames)" % [int(seen[0][0]) - began, _f - began], int(seen[0][0]) - began >= 24 and _f - began <= 310)
	_log.clear(); seen.clear(); await _round()
	chk("next turn: the cut that is left, nothing else of theirs %s" % [seen], seen.map(func(x: Array) -> String: return x[1]) == ["BLEED", "POISON_MIASMA"] and int(_log[_find("rule:BLEED")]["lost"]) == 9)
	# no AP to take
	_log.clear(); seen.clear(); _fsm.skip_turn()
	while _fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: await process_frame; _f += 1
	_leave(_fsm, ["DAZE"]); _fsm._set_player_ap(0)
	await _ready_turn()
	chk("without AP a Daze shows nothing", not seen.any(func(x: Array) -> bool: return x[1] == "DAZE"))
	# a Bleed may kill, and the fight goes to the revive at once
	_log.clear(); _fsm.skip_turn()
	while _fsm.current_state != BattleFSM.State.ENEMY_HIT_RESOLVE: await process_frame; _f += 1
	(_fsm._statuses["player"] as Array).clear(); (_fsm._statuses["player"] as Array).append({"type": "BLEED", "damagePerTurn": 9999, "duration": 2})
	for i: int in range(900):
		if _fsm.current_state in [BattleFSM.State.REVIVE_PROMPT, BattleFSM.State.BATTLE_DEFEAT]: break
		await process_frame; _f += 1
	chk("a Bleed that kills: the revive, and no rule after it", _fsm.current_state == BattleFSM.State.REVIVE_PROMPT and _find("rule:BLEED") >= 0 and _find("rule:POISON_MIASMA") < 0 and _fsm.toll.due.is_empty())
	# the same amounts with and without a screen
	var got: Array = []
	for screen: bool in [false, true]:
		seed(5); var f := BattleFSM.new()
		f.auto_process = false; root.add_child(f)
		f.start_expedition_node(HERO, {"chapter": 2, "stage": 1, "rewards": {}}, {"type": "BATTLE", "role": "NORMAL", "enemyId": "enemy_gargoyle", "hpScale": 5.0, "atkScale": 0.2, "shieldLayers": 0}, RunEffects.new())
		f.toll.watched = screen; f.force_crit_override = 0
		f._set_player_ap(5); f.skip_turn()
		var left: bool = false
		for i: int in range(4000):
			if not left and f.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE: left = true; _leave(f, ["BLEED", "DAZE", "FEAR"])
			if screen and not f.toll.due.is_empty() and f.is_player_turn: f.toll.start(f)
			if left and f.current_state == BattleFSM.State.PLAYER_DECISION: break
			f.step_combat(10)
		got.append([f.player_hp, f.player_ap])
		f.queue_free()
	chk("with and without a screen alike %s" % [got], got[0] == got[1])


## The miasma takes her under half her HP: she changes by herself, then acts.
func _valeria() -> void:
	await _open(2, "hero_valeria_veyr")
	await _ready_turn()
	_fsm.player_hp = roundi(float(_fsm.player_max_hp) * 0.505); _was = _fsm.player_hp
	_fsm._stunned["enemy"] = true
	_log.clear(); _fsm.skip_turn()
	await process_frame
	await _ready_turn(1500)
	var paid: int = _find("rule:POISON_MIASMA")
	chk("Valeria: the toll first, then her change", paid >= 0 and _find("state:PLAYER_ACTION") > paid and (_fsm.mech.hero as CrimsonCombat).dark)
