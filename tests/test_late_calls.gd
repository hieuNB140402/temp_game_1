extends SceneTree
## Delayed calls must not outlive the node they hold: a lambda whose captured node is gone first makes the engine log "Lambda capture at index 0 was freed"
## (and a mode's result would be called on a battle that was left). Each case frees the node before the call comes and counts what the engine logs.
##   godot --headless --path . -s tests/test_late_calls.gd        (prints LATETEST pass=N fail=M)

class Ear extends Logger:
	var heard: int = 0
	func _log_error(_f: String, _file: String, _l: int, code: String, why: String, _n: bool, type: int, _b: Array[ScriptBacktrace]) -> void:
		if type != 1 and (type == 2 or (why + code).contains("Lambda capture")): heard += 1

var ok: int = 0
var bad: int = 0
var ear := Ear.new()


func chk(what: String, cond: bool) -> void:
	if cond: ok += 1
	else: bad += 1; print("FAIL ", what)


func wait(secs: float) -> void:
	await create_timer(secs).timeout


## Lets the time pass, then says how many errors the engine logged since the last call.
func quiet(what: String, secs: float) -> void:
	await wait(secs)
	chk("%s: %d errors" % [what, ear.heard], ear.heard == 0)
	ear.heard = 0


func _initialize() -> void:
	OS.add_logger(ear)
	await process_frame
	await process_frame
	var sm: Node = root.get_node("SaveManager"); sm.save_path = "user://late_tmp.dat"; sm.reset_save()
	await _effects()
	await _modes()
	OS.remove_logger(ear)
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://late_tmp.dat"))
	print("LATETEST pass=%d fail=%d" % [ok, bad])
	quit(1 if bad > 0 else 0)


func _effects() -> void:
	var world := Node2D.new(); root.add_child(world)
	var id: String = "res://assets/sprites/vfx/enemy_veyrath/night_burst_back"
	var spr: AnimatedSprite2D = FxFlip.play(world, id, Vector2.ZERO, {"delay": 0.2})
	spr.queue_free()
	await quiet("a delayed sheet freed before it starts", 0.5)
	spr = FxFlip.play(world, id, Vector2.ZERO, {"delay": 0.2})
	await wait(0.1)
	chk("a delayed sheet waits", is_instance_valid(spr) and not spr.visible)
	await wait(0.2)
	chk("a delayed sheet starts", is_instance_valid(spr) and spr.visible and spr.is_playing())
	await wait(1.0)
	var fighter := Node2D.new(); world.add_child(fighter)
	var wings: Array[VeyrathWings] = []
	for i: int in range(20): wings.append(VeyrathWings.rise(world, null, fighter))
	await quiet("the great wings grow", 1.0)
	chk("every pair of wings stands once it has grown", wings.all(func(w: VeyrathWings) -> bool: return w.step == VeyrathWings.Step.STAND and w.grown() == 1.0))
	for w: VeyrathWings in wings: w.go(true)
	await quiet("the great wings shrink", 1.2)
	chk("nothing is left of them", wings.all(func(w: Variant) -> bool: return not is_instance_valid(w)))
	var rv: RigView = RigView.attach(world, "res://assets/sprites/units/enemy_veyrath/rig/rig.json")
	var shown: Callable = func() -> int: return VeyrathWings.OWN.filter(func(p: String) -> bool: return rv.rig.sprite(p).self_modulate.a > 0.5).size()
	for how: String in ["over", "cut short"]:   # his own wings are away only while the great ones stand
		var great: VeyrathWings = VeyrathWings.rise(world, rv, fighter)
		await quiet("his great wings grow", 0.7)
		chk("his own wings are away", int(shown.call()) == 0 and great.grown() == 1.0)
		if how == "over": great.go(true)
		else: great.queue_free()
		await quiet("his great wings end (%s)" % how, 0.8)
		chk("his own wings are back (%s)" % how, int(shown.call()) == 3 and not is_instance_valid(great))
	world.queue_free()
	await process_frame


## A floor is won and the battle is left before the result comes (it used to be called on the freed screen).
func _modes() -> void:
	var em: Node = root.get_node("ExpeditionManager")
	for mode: String in ["ABYSS", "TRIAL"]:
		if mode == "ABYSS": em.call("start_abyss", 7)
		else: em.call("start_trial", 1)
		for stay: bool in [false, true]:
			var sc: Node = (load("res://scenes/battle/BattleScene.tscn") as PackedScene).instantiate()
			root.add_child(sc); current_scene = sc
			await wait(0.5)
			var ov: ExpeditionOverlay = sc.find_children("*", "ExpeditionOverlay", true, false)[0] as ExpeditionOverlay
			var eyes: UnitActor = (ov._hud as BattleHUD).hero_actor
			EyeFire.light(eyes, {"secs": 0.4, "cells": [[1, 1, 2]]})
			ear.heard = 0
			var was: int = int(em.get("node_index")) if "node_index" in em else 0
			ov.handle_battle_victory()
			if stay:
				await wait(1.6)
				var now: int = int(em.get("node_index")) if "node_index" in em else 0
				if mode == "TRIAL": chk("the Trial shows its result", (ov._hud as BattleHUD).end_screen.is_visible_in_tree() and (ov._hud as BattleHUD).end_screen.find_child("HomeBtn", true, false) != null)
				print("  %s stayed: node %d -> %d" % [mode, was, now])
			else:
				await wait(0.2)
			sc.queue_free()
			await quiet("%s, a floor won, the battle left %s" % [mode, "later" if stay else "at once"], 2.5)
