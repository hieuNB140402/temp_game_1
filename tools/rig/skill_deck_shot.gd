extends SceneTree
## The skill buttons in a fight, and the card of one held skill: -- <out dir> <hero id> <held skill id> <three more skill ids...>
func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	await process_frame
	await process_frame
	Loc.apply_env()
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://deck_%s.dat" % a[1]
	sm.call("reset_save")
	var r: Dictionary = sm.data["roster"]
	r["selectedHeroId"] = a[1]
	if not (r["unlockedHeroes"] as Array).has(a[1]): (r["unlockedHeroes"] as Array).append(a[1])
	SaveMigration.sync_roster(sm.data, root.get_node("DataManager"))
	var em: Node = root.get_node("ExpeditionManager")
	em.call("start_stage_expedition", 2, 1)
	em.set("contract_prompted_for_node", 0)
	var sc: Node = load("res://scenes/battle/BattleScene.tscn").instantiate()
	root.add_child(sc); current_scene = sc
	var fsm: BattleFSM = sc.get_node("BattleFSM") as BattleFSM
	fsm.hero_data["skillIds"] = Array(a.slice(2))
	for i: int in range(110): await process_frame
	fsm._set_player_ap(fsm.player_max_ap)
	for i: int in range(20): await process_frame
	root.get_viewport().get_texture().get_image().save_png("%s/%s_deck.png" % [a[0], a[1]])
	for b: Node in sc.find_children("*", "Button", true, false):
		if b.find_child("Tile", true, false) != null:
			(b as Button).button_down.emit()
			break
	for i: int in range(45): await process_frame
	root.get_viewport().get_texture().get_image().save_png("%s/%s_card.png" % [a[0], a[1]])
	quit()
