class_name VeyrathFrenzyHud
extends Node
## The battle screen's side of Loạn Trảm Oan Hồn (VeyrathFrenzy): Lá Chắn Hồn Cốt and Xé Giáp.
##   the shield rises   "SOUL BONE SHIELD n" over Veyrath, a pale flash and bone shards, then the kit's soul_bone_shield sheet loops on his
##                      body while it holds (more transparent as it wears down) and a "BONE SHIELD n" chip under his feet
##   no hit landed      "SOUL BONE SHIELD 0" in grey (the hero's defence denied it)
##   a hero hit on it   the shell flares, "ABSORBED n"; emptied: "BONE SHIELD BROKEN", the shell bursts into shards and goes
##   Xé Giáp            "ARMOR TORN" over the hero, a violet flare on his chest
## Attached by PassiveHud; a second attach only rebinds the FSM. Shows nothing for an enemy whose attacks have no "boneShield".

const BONE: Color = Color("bfe6ff")
const BONE_DARK: Color = Color("3c5a78")
const REND: Color = Color("d440ff")
const SHEET: String = "res://assets/sprites/vfx/enemy_veyrath/soul_bone_shield"
const BODY: Vector2 = Vector2(10.0, -180.0)   # the shell's centre from Veyrath's feet
const SHELL_PX: float = 5.2
const ROW_Y: float = 60.0
const RISE_DELAY: float = 0.3

var hud: BattleHUD
var fsm: BattleFSM
var _shell: AnimatedSprite2D
var _chip: _Chip
var _poll: float = 0.0


class _Chip extends Control:
	const FS: int = 28
	var amount: int = 0
	var turns: int = 0

	func _draw() -> void:
		if amount <= 0: return
		var f: Font = UiTokens.bold_font()
		var txt: String = Loc.t("BONE SHIELD %d") % amount
		var w: float = f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x
		var x: float = -w * 0.5
		draw_string_outline(f, Vector2(x, 0.0), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, FS, 8, UiTokens.INK)
		draw_string(f, Vector2(x, 0.0), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, FS, BONE)
		for i: int in range(turns):   # one pip per enemy turn it still lasts into
			var r := Rect2(Vector2(w * 0.5 + 10.0 + float(i) * 16.0, -20.0), Vector2(10.0, 14.0))
			draw_rect(r.grow(3.0), UiTokens.INK)
			draw_rect(r, BONE)


static func attach(h: BattleHUD, f: BattleFSM) -> VeyrathFrenzyHud:
	var old: VeyrathFrenzyHud = h.get_node_or_null("VeyrathFrenzyHud") as VeyrathFrenzyHud
	if old != null:
		old.fsm = f
		old._poll = 0.0
		return old
	var m := VeyrathFrenzyHud.new()
	m.name = "VeyrathFrenzyHud"
	m.hud = h
	m.fsm = f
	h.add_child(m)
	m._chip = _Chip.new()
	m._chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.floating_layer.add_child(m._chip)
	h.get_tree().root.get_node("EventBus").connect("enemy_passive", m._on_passive)
	return m


func _world() -> Node2D:
	return hud.enemy_actor.get_parent() as Node2D


func _body() -> Vector2:
	return hud.enemy_actor.global_position + BODY


func _on_passive(kind: String, value: int) -> void:
	if fsm == null or not kind.begins_with("frenzy_"): return
	var en: Vector2 = hud.enemy_actor.position
	match kind:
		"frenzy_shield":   # a beat after the last blow (its own calls read first): the shell snaps shut around him and loops
			VfxKit.later(hud, RISE_DELAY, func() -> void: _rise(value))
		"frenzy_denied":
			hud._spawn_floating_text("SOUL BONE SHIELD 0", en + Vector2(-230.0, -300.0), Color(0.62, 0.64, 0.7), 38)
			_stop_shell(true)
		"frenzy_absorb":
			hud._spawn_floating_text(Loc.t("ABSORBED %d") % value, en + Vector2(-190.0, -260.0), BONE, 40)
			VfxKit.flare(_world(), _body() + Vector2(-70.0, 0.0), BONE, 120.0, 0.3, 0.6)
			if _shell != null and is_instance_valid(_shell):
				_shell.modulate = Color(2.2, 2.2, 2.4, 1.0)
				var tw: Tween = _shell.create_tween()
				tw.tween_property(_shell, "modulate", Color(1, 1, 1, maxf(0.45, _alpha())), 0.3)
			_shards(8, 0.5)
		"frenzy_break":
			hud._spawn_floating_text("BONE SHIELD BROKEN", en + Vector2(-230.0, -330.0), BONE, 42)
			_shards(26, 1.1)
			_stop_shell(false)
		"frenzy_rend":
			hud._spawn_floating_text("ARMOR TORN", hud.hero_actor.position + Vector2(-80.0, -350.0), REND, 40)
			VfxKit.flare(hud.hero_actor.get_parent(), hud.hero_actor.global_position + Vector2(0.0, -190.0), REND, 150.0, 0.4, 0.4)
	_poll = 0.0


func _rise(amount: int) -> void:
	if fsm == null or VeyrathFrenzy.shield(fsm) <= 0: return
	hud._spawn_floating_text(Loc.t("SOUL BONE SHIELD %d") % amount, hud.enemy_actor.position + Vector2(-260.0, -330.0), BONE, 44)
	VfxKit.flare(_world(), _body(), BONE, 200.0, 0.45, 0.3)
	_shards(20, 0.9)
	_stop_shell(true)
	_shell = FxFlip.play(_world(), SHEET, _body(), {"px": SHELL_PX, "z": 36, "loop": true, "additive": true})
	if _shell == null: return
	var full: Vector2 = _shell.scale
	_shell.scale = full * 1.5
	_shell.modulate = Color(2.4, 2.4, 2.6, 1.0)
	var tw: Tween = _shell.create_tween().set_parallel(true)
	tw.tween_property(_shell, "scale", full, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(_shell, "modulate", Color.WHITE, 0.35)


func _stop_shell(quiet: bool) -> void:
	if _shell == null or not is_instance_valid(_shell):
		_shell = null
		return
	var s: AnimatedSprite2D = _shell
	_shell = null
	var tw: Tween = s.create_tween().set_parallel(true)
	tw.tween_property(s, "modulate:a", 0.0, 0.35 if quiet else 0.18)
	if not quiet: tw.tween_property(s, "scale", s.scale * 1.25, 0.18)
	tw.chain().tween_callback(s.queue_free)


## The shell grows fainter as the shield wears down (never below 0.45 while it holds).
func _alpha() -> float:
	var st: Dictionary = VeyrathFrenzy._status(fsm)
	if st.is_empty(): return 0.0
	return 0.45 + 0.55 * clampf(float(st.get("amount", 0)) / float(maxi(1, int(st.get("max", 1)))), 0.0, 1.0)


func _shards(n: int, speed: float) -> void:
	var e: CPUParticles2D = EnemyFxKit.emitter(_world(), EnemyFxKit.pixel(), n, 0.8, Vector2(0, 520), Vector2.UP, 75.0, 160.0 * speed, 420.0 * speed,
			5.0, 9.0, EnemyFxKit.fade([Color.WHITE, BONE, BONE_DARK, Color(BONE_DARK, 0.0)]))
	e.z_as_relative = false
	e.z_index = 40
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(90.0, 120.0)
	EnemyFxKit.fire(e, _body())
	VfxKit.expire(_world(), e, 1.4)


func _process(delta: float) -> void:
	if hud == null or fsm == null or _chip == null: return
	_chip.position = hud.enemy_actor.position + Vector2(0.0, ROW_Y)
	if _shell != null and is_instance_valid(_shell): _shell.global_position = _body()
	_poll -= delta
	if _poll > 0.0: return
	_poll = 0.1
	var amt: int = VeyrathFrenzy.shield(fsm)
	if amt != _chip.amount or VeyrathFrenzy.shield_turns(fsm) != _chip.turns:
		_chip.amount = amt
		_chip.turns = VeyrathFrenzy.shield_turns(fsm)
		_chip.queue_redraw()
	if amt <= 0 and _shell != null: _stop_shell(true)   # it wore off (ticked away on his turn)
	elif amt > 0 and _shell != null and is_instance_valid(_shell) and _shell.modulate.r <= 1.01: _shell.modulate.a = _alpha()
