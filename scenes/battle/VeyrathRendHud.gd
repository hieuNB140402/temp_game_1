class_name VeyrathRendHud
extends Node
## The battle screen's side of VeyrathRend (Tử Trảo & Vĩ Gai). Its Bleed shows in PassiveHud's Bleed row (VeyrathRend.bleeds). Here:
##   on the hit: Bleed, a spurt off the chest and "BLEEDING -n A TURN"; Daze, gold stars circling the head and "DAZED"; the Bleed burst,
##   a blood spray, a cross flare, a shake and "BLEED BURST -n"; Armor Break, steel shards off the chest, a flare and "ARMOR BROKEN: DMG TAKEN +15%".
##   as the hero's next turn starts (a beat after the last hit's calls): the stars again and "DAZED: -1 AP" ("DAZED: NO AP" when he had none).
##   a chip row under the hero's feet (below the Bleed and Miasma rows): "DAZED -1 AP" from the hit through the turn it costs, and
##   "ARMOR +15% n" (enemy turns left) while Armor Break lasts.
## Attached by PassiveHud (it shows nothing until a hit carries these); a second attach only rebinds the FSM.

const BLOOD: Color = Color("d8323c")
const ARMOR_COL: Color = Color("b8c6d8")
const ARMOR_DARK: Color = Color("4a5466")
const CHEST: Vector2 = Vector2(0.0, -190.0)
const HEAD: Vector2 = Vector2(0.0, -330.0)
const PX: float = 6.0          # world px per art pixel of the hero's rig

var hud: BattleHUD
var fsm: BattleFSM
var _stars: _Stars
var _spurt: CPUParticles2D
var _spray: CPUParticles2D
var _shards: CPUParticles2D


## Gold four-point stars circling over the head for a moment (drawn in square pixels, PX each).
class _Stars extends Node2D:
	const STAR: Array[String] = ["..#..", ".###.", "#####", ".###.", "..#.."]
	const COL: Color = Color("ffd36b")
	var left: float = 0.0
	var spin: float = 0.0

	func pop(secs: float) -> void:
		left = secs
		visible = true

	func _process(delta: float) -> void:
		if left <= 0.0: return
		left -= delta
		spin += delta * 5.0
		visible = left > 0.0
		queue_redraw()

	func _draw() -> void:
		if left <= 0.0: return
		var a: float = clampf(left / 0.35, 0.0, 1.0)
		for i: int in range(3):
			var ang: float = spin + TAU * float(i) / 3.0
			var c: Vector2 = Vector2(cos(ang) * 70.0, sin(ang) * 18.0)   # a flat ellipse round the head
			var col: Color = Color(COL, a * (0.55 + 0.45 * (0.5 + 0.5 * sin(ang))))
			for y: int in range(5):
				for x: int in range(5):
					if STAR[y][x] != "#": continue
					var r := Rect2(c + Vector2(float(x) - 2.5, float(y) - 2.5) * 5.0, Vector2(5.0, 5.0))
					draw_rect(r.grow(2.0), Color(UiTokens.INK, a))
					draw_rect(r, Color.WHITE if x == 2 and y == 2 else col)


static func attach(h: BattleHUD, f: BattleFSM) -> VeyrathRendHud:
	var old: VeyrathRendHud = h.get_node_or_null("VeyrathRendHud") as VeyrathRendHud
	if old != null:
		old.fsm = f
		return old
	var v := VeyrathRendHud.new()
	v.name = "VeyrathRendHud"
	v.hud = h
	v.fsm = f
	h.add_child(v)
	v._build()
	return v


func _build() -> void:
	get_tree().root.get_node("EventBus").connect("enemy_passive", _on_passive)
	_build_fx.call_deferred()   # the battle world may still be adding its children when the HUD attaches


func _build_fx() -> void:
	var world: Node = hud.hero_actor.get_parent()
	var px: ImageTexture = EnemyFxKit.pixel()
	_spurt = _emitter(world, px, 30, 0.6, Vector2(0, 1100), Vector2(-1.0, -0.5), 40.0, 240.0, 520.0, EnemyFxKit.fade([Color("ff8a8a"), BLOOD, UiTokens.BLOOD, Color(UiTokens.BLOOD, 0.0)]))
	_spray = _emitter(world, px, 56, 0.9, Vector2(0, 980), Vector2(0.0, -1.0), 120.0, 240.0, 680.0, EnemyFxKit.steps([Color("ff8a8a"), BLOOD, UiTokens.BLOOD, Color(UiTokens.BLOOD_DARK, 0.0)]))
	_shards = _emitter(world, EnemyFxKit.pixel(2, 1), 34, 0.8, Vector2(0, 1300), Vector2(-0.6, -1.0), 70.0, 260.0, 620.0, EnemyFxKit.steps([Color.WHITE, ARMOR_COL, ARMOR_DARK, Color(ARMOR_DARK, 0.0)]))
	_shards.angle_min = -180.0
	_shards.angle_max = 180.0
	_stars = _Stars.new()
	_stars.visible = false
	_stars.z_as_relative = false
	_stars.z_index = 41
	world.add_child(_stars)


func _emitter(parent: Node, tex: Texture2D, amount: int, life: float, grav: Vector2, dir: Vector2, spread: float, vmin: float, vmax: float, ramp: Gradient) -> CPUParticles2D:
	var e: CPUParticles2D = EnemyFxKit.emitter(parent, tex, amount, life, grav, dir, spread, vmin, vmax, PX, PX * 1.6, ramp)
	e.z_as_relative = false
	e.z_index = 40
	return e


func _chest() -> Vector2:
	return hud.hero_actor.to_global(CHEST)


func _flare(col: Color, size: float, slant: float) -> void:
	var host: Node = hud.get_parent().get_node_or_null("BattleJuiceController")
	if host != null: VfxKit.flare(host, _chest(), col, size, 0.5, slant)


func _on_passive(kind: String, value: int) -> void:
	if fsm == null or not kind.begins_with("rend_"): return
	match kind:
		"rend_bleed":
			if _spurt != null: EnemyFxKit.fire(_spurt, _chest())
		"rend_daze":
			if _stars != null: _stars.pop(1.4)
		"rend_daze_drain":   # a beat later: the last hit's own calls (the burst, Armor Break) read first
			VfxKit.later(hud, 0.7, _drain_call.bind(value))
		"rend_burst":
			if _spray != null: EnemyFxKit.fire(_spray, _chest())
			_flare(BLOOD, 170.0, 0.4)
			hud.get_tree().root.get_node("EventBus").emit_signal("camera_shake_requested", 8.0, 0.16)
		"rend_armor":
			if _shards != null: EnemyFxKit.fire(_shards, _chest())
			_flare(ARMOR_COL, 150.0, -0.3)


func _drain_call(value: int) -> void:
	if _stars != null: _stars.pop(1.2)


func _process(delta: float) -> void:
	if hud == null or fsm == null: return
	if _stars != null: _stars.global_position = hud.hero_actor.to_global(HEAD)
