extends SceneTree
## The slash with the hero's face as the ultimate begins (UltimateCut): it shows for every hero and for Valeria's second form, only then, behind both fighters, stops with the
## pause menu, holds nothing up and closes when the fight moves on; and the avatars.
##   godot --headless --fixed-fps 60 --path . -s tests/test_ultimate_cut.gd

const HEROES: Array[String] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
var ok: int = 0
var bad: int = 0


func chk(what: String, good: bool) -> void:
	if good: ok += 1
	else: bad += 1; print("FAIL ", what)


func _initialize() -> void:
	await process_frame
	await process_frame
	root.get_node("SaveManager").set("save_path", "user://test_ultimate_cut.dat")
	for h: String in HEROES:
		chk("%s has an avatar" % h, ResourceLoader.exists(SkillTreeArt.AVATAR % h) and (load(SkillTreeArt.AVATAR % h) as Texture2D).get_width() >= 280)
		chk("%s has a painting" % h, UltimateCut.files(h).size() == (2 if h == "hero_valeria_veyr" else 1))
	for n: String in UltimateCut.FACE:
		var tex: Vector2 = (load(UltimateCut.DIR % n) as Texture2D).get_size()
		var face: Vector2 = UltimateCut.FACE[n] as Vector2
		for w: float in [1080.0, 1440.0, 1536.0, 1920.0]:
			var k: float = clampf(w / 1080.0, 0.8, 1.1)
			var want: float = float((UltimateCut.LOOK[n] as Array)[0]) * k
			var half: float = w * 0.53 / cos(UltimateCut.TILT)
			var at: float = w * UltimateCut.FACE_X
			var z: float = UltimateCut.zoom(tex, face, want, half, at)
			var tall: float = UltimateCut.HALF * k * 0.5 + absf(sin(UltimateCut.TILT)) * (half + at)   # at its start, where the upright picture reaches lowest
			chk("%s fills the slash on a screen %d wide" % [n, w], face.x * z >= half + at - 0.1 and (tex.x - face.x) * z >= half * 0.95 - at - 0.1 and (tex.y - face.y) * z >= tall and face.y * z >= UltimateCut.HALF * k * 1.3 and z < want * 1.6)
	for h: String in HEROES: await _one(h, false)
	await _one("hero_valeria_veyr", true)
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_ultimate_cut.dat"))
	print("RESULT pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _one(hero: String, dark: bool) -> void:
	var what: String = hero + (" dark" if dark else "")
	var sm: Node = root.get_node("SaveManager")
	var em: Node = root.get_node("ExpeditionManager")
	sm.call("reset_save")
	var roster: Dictionary = (sm.get("data") as Dictionary)["roster"] as Dictionary
	if not (roster["unlockedHeroes"] as Array).has(hero): (roster["unlockedHeroes"] as Array).append(hero)
	roster["selectedHeroId"] = hero
	SaveMigration.sync_roster(sm.get("data"), root.get_node("DataManager"))
	em.call("start_stage_expedition", 1, 1)
	(em.get("nodes") as Array)[0]["enemyId"] = "enemy_gargoyle"
	var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
	root.add_child(sc)
	current_scene = sc
	var fsm: BattleFSM = sc.find_children("*", "BattleFSM", true, false)[0] as BattleFSM
	var hud: BattleHUD = sc.find_children("*", "BattleHUD", true, false)[0] as BattleHUD
	await _decision(fsm, hud)
	var cut: UltimateCut = sc.get_node("UltimateCut") as UltimateCut
	fsm.enemy_max_hp = 900000; fsm.enemy_hp = 900000; fsm.player_max_hp = 900000; fsm.player_hp = 900000
	fsm.submit_player_action(str(fsm.hero_data["basicAttackId"]))
	var seen: bool = false
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION: await process_frame; seen = seen or cut.visible
	chk("%s: a basic attack shows no slash" % what, not seen)
	await _decision(fsm, hud)
	if dark: (fsm.mech.hero as CrimsonCombat).dark = true
	fsm.mech.stagger(fsm); fsm.change_state(BattleFSM.State.PLAYER_DECISION)
	for i: int in range(10): await process_frame
	chk("%s: EXECUTE works" % what, fsm.mech.try_execute(fsm))
	await process_frame
	chk("%s: the slash is there at once" % what, cut.visible and cut._name == hero + ("_dark" if dark else ""))
	chk("%s: it lies behind both fighters" % what, cut.get_index() < hud.hero_actor.get_index() and cut.get_index() < hud.enemy_actor.get_index() and cut.z_index == 0)
	var ms: int = fsm._state_elapsed_ms
	for i: int in range(22): await process_frame
	chk("%s: open after a third of a second" % what, cut.front > 0.99 and cut.wide > 0.99 and (cut.transform * cut._to).distance_to(hud.enemy_actor._home_pos + Vector2(0.0, -120.0)) < 1.0)
	chk("%s: the fight goes on meanwhile" % what, fsm._state_elapsed_ms > ms + 250)
	paused = true
	for i: int in range(100): await process_frame
	chk("%s: the pause holds it" % what, cut.visible and cut.wide > 0.99)
	paused = false
	var n: int = 0
	while cut.visible and n < 400: await process_frame; n += 1
	chk("%s: it closes by itself (%d frames)" % [what, n], n > 40 and n < 200 and cut.wide < 0.01 and cut.dart > 0.99)
	while fsm.current_state == BattleFSM.State.PLAYER_ACTION: await process_frame
	for i: int in range(12): await process_frame
	cut.play(hero, dark)
	for i: int in range(30): await process_frame
	cut.leave()
	for i: int in range(12): await process_frame
	chk("%s: gone as the fight moves on" % what, not cut.visible)
	sc.queue_free()
	await process_frame


func _decision(fsm: BattleFSM, hud: BattleHUD) -> void:
	for i: int in range(3000):
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION and not UnitEntrance.busy(hud): return
		if fsm.player_hp < fsm.player_max_hp / 2: fsm.player_hp = fsm.player_max_hp
		await process_frame
	chk("a turn of the hero came", false)
