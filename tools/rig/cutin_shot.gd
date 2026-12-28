extends "res://tools/rig/deck_shot.gd"
## The slash with the hero's face as the ultimate begins (UltimateCut), each hero: `a` Aldric, `s` the Samurai, `t` Althea, `v` Valeria, `d` her Corrupted form.
## With MOVIE=1 and --write-movie <file>.avi (--fixed-fps 60) it only plays, with sound; MOVIE gives its frames.
## Saves every second frame; the CUT line says which ones show it.
##   godot --path <copy> --resolution 540x960 --fixed-fps 30 -s tools/rig/cutin_shot.gd -- <out dir> [a s t v d]

const WHO: Dictionary = {"a": "hero_aldric_veyr", "s": "hero_hellfire_samurai", "t": "hero_althea_cineris", "v": "hero_valeria_veyr", "d": "hero_valeria_veyr"}

func _groups() -> Array[String]: return ["a", "s", "t", "v", "d"]
func g_a() -> void: await _show("a")
func g_s() -> void: await _show("s")
func g_t() -> void: await _show("t")
func g_v() -> void: await _show("v")
func g_d() -> void: await _show("d")


func _show(tag: String) -> void:
	var hud: BattleHUD = await _fight(str(WHO[tag]), 6, 5)
	var fsm: BattleFSM = hud.fsm
	for i: int in range(400):
		if fsm.current_state == BattleFSM.State.PLAYER_DECISION and hud.decision_box.visible and not UnitEntrance.busy(hud): break
		await process_frame
	fsm.enemy_max_hp = 60000; fsm.enemy_hp = 60000
	if tag == "d":
		(fsm.mech.hero as CrimsonCombat).dark = true
		RigForm.wear(hud.hero_actor.rig_view().rig, "dark")
	fsm.enemy_break = fsm.enemy_max_break
	fsm.mech.stagger(fsm); fsm.change_state(BattleFSM.State.PLAYER_DECISION)
	await _wait(40)
	var cut: UltimateCut = fsm.get_parent().get_node("UltimateCut") as UltimateCut
	var last: int = -1
	var a: int = Engine.get_process_frames()
	for i: int in range(330 if OS.has_environment("MOVIE") else 180):
		if i == 30: print("go ", fsm.mech.try_execute(fsm))
		await process_frame
		if cut.visible: last = i
		if i % 2 == 0 and not OS.has_environment("MOVIE"): root.get_viewport().get_texture().get_image().save_png("%s/%s_%03d.png" % [out, tag, i / 2])
	print("MOVIE %s %d %d" % [tag, a, Engine.get_process_frames()])
	print("CUT %s on until frame %d, state %d" % [tag, last, fsm.current_state])
