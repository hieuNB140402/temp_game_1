class_name VeyrathFrenzyHud
extends Node
## The battle screen's side of Loạn Trảm Oan Hồn (VeyrathFrenzy): Lá Chắn Hồn Cốt and Xé Giáp.
##   the shield rises   "SOUL BONE SHIELD n" over Veyrath, a pale flash and bone shards, then ribs and skulls circle him in black smoke while it
##                      holds (bone_ward_front, its far half _back behind him; fainter as it wears down) and a "BONE SHIELD n" chip under his feet
##   no hit landed      "SOUL BONE SHIELD 0" in grey (the hero's defence denied it)
##   a hero hit on it   the shell flares, "ABSORBED n"; emptied: "BONE SHIELD BROKEN", the shell bursts into shards and goes
##   Xé Giáp            "ARMOR TORN" over the hero, a violet flare on his chest
## Attached by PassiveHud; a second attach only rebinds the FSM. Shows nothing for an enemy whose attacks have no "boneShield".

const BONE: Color = Color("beaacc")
const BONE_DARK: Color = Color("482662")
const REND: Color = Color("d440ff")
const SHEET: String = "res://assets/sprites/vfx/enemy_veyrath/bone_ward"
const BODY: Vector2 = Vector2(10.0, -180.0)   # the shell's centre from Veyrath's feet
const SHELL_PX: float = 3.84   # his own pixel
const RISE_DELAY: float = 0.3

var hud: BattleHUD
var fsm: BattleFSM
var _shell: AnimatedSprite2D
var _near: AnimatedSprite2D  # the last near half, also while it fades
var _far: AnimatedSprite2D   # the half behind him: follows the near one in everything
var _poll: float = 0.0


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
			_stop_shell(true)
		"frenzy_absorb":
			hud._spawn_floating_text("-%d" % value, en + Vector2(-190.0, -260.0), BONE, 40)
			VfxKit.flare(_world(), _body() + Vector2(-70.0, 0.0), BONE, 120.0, 0.3, 0.6)
			if _shell != null and is_instance_valid(_shell):
				_shell.modulate = Color(2.2, 2.2, 2.4, 1.0)
				var tw: Tween = _shell.create_tween()
				tw.tween_property(_shell, "modulate", Color(1, 1, 1, maxf(0.45, _alpha())), 0.3)
			_shards(8, 0.5)
		"frenzy_break":
			_shards(26, 1.1)
			_stop_shell(false)
		"frenzy_rend":
			VfxKit.flare(hud.hero_actor.get_parent(), hud.hero_actor.global_position + Vector2(0.0, -190.0), REND, 150.0, 0.4, 0.4)
	_poll = 0.0


func _rise(amount: int) -> void:
	if fsm == null or VeyrathFrenzy.shield(fsm) <= 0: return
	VfxKit.flare(_world(), _body(), BONE, 200.0, 0.45, 0.3)
	_shards(20, 0.9)
	_stop_shell(true)
	_shell = FxFlip.play(_world(), SHEET + "_front", _body(), {"px": SHELL_PX, "z": 36, "loop": true})
	if _shell == null: return
	_near = _shell
	if _far != null and is_instance_valid(_far): _far.queue_free()
	_far = FxFlip.play(_world(), SHEET + "_back", _body(), {"px": SHELL_PX, "z": 0, "loop": true, "behind": hud.enemy_actor})
	var full: Vector2 = _shell.scale
	_shell.scale = full * 1.5
	_shell.modulate = Color(1.8, 1.7, 2.0, 1.0)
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
	if hud == null or fsm == null: return
	if _shell != null and is_instance_valid(_shell): _shell.global_position = _body()
	if _far != null and is_instance_valid(_far): _follow()
	_poll -= delta
	if _poll > 0.0: return
	_poll = 0.1
	var amt: int = VeyrathFrenzy.shield(fsm)
	if amt <= 0 and _shell != null: _stop_shell(true)   # it wore off (ticked away on his turn)
	elif amt > 0 and _shell != null and is_instance_valid(_shell) and _shell.modulate.r <= 1.01: _shell.modulate.a = _alpha()


## The far half wears what the near one wears; it goes when that is gone.
func _follow() -> void:
	var n: AnimatedSprite2D = _near
	if n == null or not is_instance_valid(n):
		_far.queue_free()
		_far = null
		return
	_far.global_position = _body()
	_far.scale = n.scale
	_far.modulate = n.modulate
	_far.set_frame_and_progress(n.frame, n.frame_progress)
