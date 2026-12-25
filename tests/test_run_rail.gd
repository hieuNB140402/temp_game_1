extends SceneTree
## The road of a run on the top band (RunRail), the step between two nodes (NodeStep) and the "ENEMY TURN" plate (TurnPlate). Needs --fixed-fps 60.

var fails: int = 0
var checks: int = 0


func chk(what: String, cond: bool) -> void:
	checks += 1
	if not cond: fails += 1
	print("%s %s" % ["ok  " if cond else "FAIL", what])


func _until(cond: Callable, most: int = 900) -> int:
	var g: int = 0
	while not cond.call() and g < most: await process_frame; g += 1
	return g


func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://rail_tmp.dat"; sm.reset_save()
	root.size = Vector2i(1080, 1920)
	var em: Node = root.get_node("ExpeditionManager"); em.call("start_stage_expedition", 1, 3)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate(); root.add_child(sc); current_scene = sc
	for i: int in range(10): await process_frame
	var hud: BattleHUD = sc.get_node("HUD") as BattleHUD
	var fsm: BattleFSM = hud.fsm
	var ov: ExpeditionOverlay = hud._exp_overlay
	var rail: RunRail = ov._rail
	var nodes: Array = em.get("nodes") as Array
	chk("a stage run shows its road, not the chip", rail.visible and not ov._chip.visible)
	chk("a plate for every node, each with its picture", rail.kinds.size() == nodes.size() and rail.kinds == nodes.map(func(n: Variant) -> String: return RunRail.kind_of(n as Dictionary)))
	chk("it starts at the first node", rail.at == 0 and not rail.won)
	chk("the road ends before the bag's chips", rail.get_global_rect().end.x <= (ov._bag["starChip"] as Control).get_global_rect().position.x)
	for st: int in range(1, 6):
		for s: int in [1, 5]:
			for n: Dictionary in (root.get_node("DataManager").call("get_stage", st, s) as Dictionary).get("nodes", []): chk("%d-%d: %s has a picture" % [st, s, n.get("role", n.get("type"))], RunRail.ICONS.has(str(n.get("role", n.get("type")))))
	# --- the plate between the hero's turn and the enemy's
	await _until(func() -> bool: return hud.decision_box.visible)
	hud.fsm.skip_turn()
	await process_frame; await process_frame
	var plate: TurnPlate = hud._turn_plate
	chk("after the hero's turn: the ENEMY TURN plate, no defence buttons yet", plate.visible and plate._word.text == "ENEMY TURN" and not hud.defense_box.visible and fsm.current_state == BattleFSM.State.TURN_START)
	var took: int = await _until(func() -> bool: return fsm.current_state == BattleFSM.State.ENEMY_TELEGRAPH)
	chk("it lasts 0.7 s (%d frames)" % took, took > 34 and took < 46)
	chk("then DODGE and PARRY, no plate", hud.defense_box.visible and not plate.visible)
	await _until(func() -> bool: return fsm.current_state == BattleFSM.State.PLAYER_DECISION, 2400)
	await process_frame; await process_frame; await process_frame
	await _until(func() -> bool: return plate._plate.visible)   # it waits for them to be back in their places
	chk("and YOUR TURN when he is done", plate.visible and plate._word.text == "YOUR TURN")
	await _until(func() -> bool: return hud.decision_box.visible)
	fsm._stunned["enemy"] = true
	fsm.skip_turn()
	await process_frame; await process_frame
	chk("a staggered enemy has no turn and no plate of his", not (plate.visible and plate._word.text == "ENEMY TURN") and fsm.is_player_turn)
	# --- a node won, the step to the next
	await _until(func() -> bool: return hud.decision_box.visible)
	fsm.enemy_hp = 1
	fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
	await _until(func() -> bool: return fsm.current_state == BattleFSM.State.BATTLE_VICTORY)
	chk("the node won is struck", rail.at == 0 and rail.won and rail._pop > 0.0)
	await _until(func() -> bool: return ov._sheet.is_open())
	ov._on_pick_blessing(str(ov._blessing_choices[0]["id"]))
	var step: NodeStep = ov.get_node_or_null("NodeStep") as NodeStep
	chk("the road comes up large, the small one waits", step != null and rail.held and rail.at == 0)
	chk("the next fight has begun under it", int(em.get("node_index")) == 1 and fsm.current_state != BattleFSM.State.BATTLE_VICTORY)
	took = await _until(func() -> bool: return ov.get_node_or_null("NodeStep") == null)
	chk("it is gone within a second and a half (%d frames)" % took, took < 96)
	chk("the small road stands on the next node", rail.at == 1 and not rail.won and not rail.held)
	await _until(func() -> bool: return not rail.is_processing())
	chk("and it stops redrawing", not rail.is_processing())
	print("RAILTEST pass=%d fail=%d" % [checks - fails, fails])
	quit(1 if fails > 0 else 0)
