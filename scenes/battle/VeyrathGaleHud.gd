class_name VeyrathGaleHud
extends Node
## The battle screen's side of Vũ Dực Hắc Phong (VeyrathGale, Veyrath's skill 3).
##   Mù Mờ: as it lands, ash over the hero's eyes and "BLINDED"; while it lasts a row under his feet ("BLINDED", a shut eye; below the
##   Bleed and Miasma rows when they show) and dark motes around his head; through the blinded enemy turn a violet haze over the field
##   (the Blind Fog shader, tinted), the glints and the cue go pale (EnemyMoveDirector, HudCues).
##   A torn buff: shards in its colour off his chest, a glint, "BUFF TORN" and the buff's name.
## Attached by PassiveHud for every fight; it shows nothing unless the enemy's attacks use it. A second attach only rebinds the FSM.

const FOG_SHADER: Shader = preload("res://assets/shaders/fog.gdshader")
const HAZE: Color = Color(0.36, 0.30, 0.46)
const HEAD: Vector2 = Vector2(0.0, -250.0)
const CHEST: Vector2 = Vector2(0.0, -190.0)
const TORN_COL: Array[String] = ["d97bff", "ff9a55", "9fd0ff", "cdbd9d"]

var hud: BattleHUD
var fsm: BattleFSM
var _motes: CPUParticles2D
var _haze: Node2D
var _poll: float = 0.0


static func attach(h: BattleHUD, f: BattleFSM) -> VeyrathGaleHud:
	var old: VeyrathGaleHud = h.get_node_or_null("VeyrathGaleHud") as VeyrathGaleHud
	if old != null:
		old.fsm = f
		old._poll = 0.0
		return old
	var m := VeyrathGaleHud.new()
	m.name = "VeyrathGaleHud"
	m.hud = h
	m.fsm = f
	h.add_child(m)
	m._build()
	return m


func _build() -> void:
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("enemy_passive", _on_passive)
	bus.connect("battle_state_changed", _on_state)
	_build_fx.call_deferred()


func _build_fx() -> void:
	var world: Node = hud.hero_actor.get_parent()
	_motes = EnemyFxKit.emitter(world, EnemyFxKit.pixel(), 10, 1.1, Vector2(0, -30), Vector2.LEFT, 180.0, 20.0, 50.0, 5.0, 7.0,
			EnemyFxKit.steps([VeyrathGaleFx.SOOT[0], VeyrathGaleFx.SOOT[1], Color(VeyrathGaleFx.SOOT[1], 0.0)]))
	_motes.z_as_relative = false
	_motes.z_index = 40
	_motes.one_shot = false
	_motes.explosiveness = 0.0
	_motes.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_motes.emission_rect_extents = Vector2(50.0, 24.0)


func _world() -> Node:
	return hud.hero_actor.get_parent()


func _on_passive(kind: String, value: int) -> void:
	if fsm == null: return
	if kind == "blind":
		VeyrathGaleFx.blind(_world(), hud.hero_actor.to_global(HEAD))
		_poll = 0.0
	elif kind == "buff_torn":
		var i: int = clampi(value, 0, TORN_COL.size() - 1)
		VeyrathGaleFx.torn(_world(), hud.hero_actor.to_global(CHEST), Color(TORN_COL[i]))


func _on_state(state: int) -> void:
	if fsm == null: return
	var blinded: bool = fsm.mech.blind < 1.0 and not fsm.mech.fog_on() and state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]
	_set_haze(blinded)


## Through the blinded enemy turn: the Blind Fog shader, tinted violet, fading in and out (drawn like CombatMechHud's fog).
func _set_haze(on: bool) -> void:
	if on == (_haze != null): return
	if not on:
		var old: Node2D = _haze
		_haze = null
		var tw: Tween = old.create_tween()
		tw.tween_property(old, "modulate:a", 0.0, 0.35)
		tw.tween_callback(old.queue_free)
		return
	var vis: Vector2 = get_viewport().get_visible_rect().size
	var cells := Vector2i(ceili(vis.x / 4.0), ceili(vis.y / 4.0))
	_haze = Node2D.new()
	_haze.name = "BlindHaze"
	_haze.z_index = 20
	var vp := SubViewport.new()
	vp.size = cells
	vp.transparent_bg = true
	vp.disable_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var rect := ColorRect.new()
	rect.size = Vector2(cells)
	var mat := ShaderMaterial.new()
	mat.shader = FOG_SHADER
	mat.set_shader_parameter("cells", Vector2(cells))
	mat.set_shader_parameter("tint", HAZE)
	mat.set_shader_parameter("density", 0.75)
	rect.material = mat
	vp.add_child(rect)
	_haze.add_child(vp)
	var spr := Sprite2D.new()
	spr.texture = vp.get_texture()
	spr.centered = false
	spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	spr.scale = Vector2(4.0, 4.0)
	var cam: Camera2D = hud.get_parent().get_node_or_null("Camera2D") as Camera2D
	spr.position = (cam.global_position if cam != null else vis * 0.5) - vis * 0.5
	_haze.add_child(spr)
	_haze.modulate.a = 0.0
	hud.get_parent().add_child(_haze)
	_haze.create_tween().tween_property(_haze, "modulate:a", 1.0, 0.4)


func _process(delta: float) -> void:
	if hud == null or fsm == null: return
	if _motes != null: _motes.global_position = hud.hero_actor.to_global(HEAD)
	_poll -= delta
	if _poll > 0.0: return
	_poll = 0.1
	var on: bool = not VeyrathGale.blind_status(fsm).is_empty() and fsm.player_hp > 0
	if _motes != null and _motes.emitting != on: _motes.emitting = on
