class_name VeyrathGaleHud
extends Node
## The battle screen's side of Vũ Dực Hắc Phong (VeyrathGale, Veyrath's skill 3).
##   Mù Mờ: as it lands, ash over the hero's eyes and "BLINDED"; while it lasts a row under his feet ("BLINDED", a shut eye; below the
##   Bleed and Miasma rows when they show) and dark motes around his head; through the blinded enemy turn a violet haze over the field
##   (the Blind Fog shader, tinted), the glints and the cue go pale (EnemyMoveDirector, HudCues).
##   A torn buff: shards in its colour off his chest, a glint, "BUFF TORN" and the buff's name.
##   The hits' own effects, from their "fx" entries (EnemyMoveDirector ignores these keys), timed like EnemyMoveDirector's (t s from the
##   hit's impact): {"gust": "out" | "in", "t", "travel"} wind across the arena; {"vortex": sheet, "t", "life", "px", "dy", "additive"} the
##   kit's looping vortex at the hero's feet for `life` s, with bone ash spun up in it.
## Attached by PassiveHud for every fight; it shows nothing unless the enemy's attacks use it. A second attach only rebinds the FSM.

const FOG_SHADER: Shader = preload("res://assets/shaders/fog.gdshader")
const COL: Color = Color("b9a6d6")
const HAZE: Color = Color(0.36, 0.30, 0.46)
const HEAD: Vector2 = Vector2(0.0, -250.0)
const CHEST: Vector2 = Vector2(0.0, -190.0)
const TORN_COL: Array[String] = ["d97bff", "ff9a55", "9fd0ff", "cdbd9d"]
const TORN_NAME: Array[String] = ["ASURA REALM", "FLAME BODY", "SHIELD", "GUARD"]   # English keys (the floating Label translates them)

var hud: BattleHUD
var fsm: BattleFSM
var _row: _Row
var _motes: CPUParticles2D
var _haze: Node2D
var _serial: int = 0
var _poll: float = 0.0


## "BLINDED" and a shut eye, centred on the node's position (the text baseline).
class _Row extends Control:
	const EYE: Array[String] = ["..#####..", ".#.....#.", "#..###..#", ".#.....#.", "..#####.."]
	const FS: int = 28
	const PX: float = 5.0
	var on: bool = false
	var live: bool = false   # the blinded enemy turn is now

	func _draw() -> void:
		if not on: return
		var f: Font = UiTokens.bold_font()
		var word: String = Loc.t("BLINDED")
		var tw: float = f.get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, FS).x
		var w: float = tw + 12.0 + 9.0 * PX
		var x: float = -w * 0.5
		var col: Color = Color.WHITE.lerp(COL, 0.35) if live else COL
		draw_string_outline(f, Vector2(x, 0.0), word, HORIZONTAL_ALIGNMENT_LEFT, -1, FS, 8, UiTokens.INK)
		draw_string(f, Vector2(x, 0.0), word, HORIZONTAL_ALIGNMENT_LEFT, -1, FS, col)
		x += tw + 12.0
		for pass_i: int in range(2):   # ink outline, then the eye with a slash across it
			for y: int in range(EYE.size()):
				for c: int in range(9):
					if EYE[y][c] != "#": continue
					var r := Rect2(Vector2(x + float(c) * PX, -6.0 * PX + float(y) * PX), Vector2(PX, PX))
					draw_rect(r.grow(3.0) if pass_i == 0 else r, UiTokens.INK if pass_i == 0 else col)
		for i: int in range(8):
			draw_rect(Rect2(Vector2(x + float(i) * PX + 2.0, -6.5 * PX + float(7 - i) * PX * 0.7), Vector2(PX, PX)), Color("d8323c"))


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
	_row = _Row.new()
	_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.floating_layer.add_child(_row)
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
		hud._spawn_floating_text("BLINDED", hud.hero_actor.position + Vector2(0.0, -360.0), COL, 40)
		_poll = 0.0
	elif kind == "buff_torn":
		var i: int = clampi(value, 0, TORN_NAME.size() - 1)
		VeyrathGaleFx.torn(_world(), hud.hero_actor.to_global(CHEST), Color(TORN_COL[i]))
		hud._spawn_floating_text("BUFF TORN", hud.hero_actor.position + Vector2(0.0, -400.0), Color("d46bff"), 44)
		hud._spawn_floating_text(TORN_NAME[i], hud.hero_actor.position + Vector2(0.0, -350.0), Color(TORN_COL[i]), 30)


func _on_state(state: int) -> void:
	if fsm == null: return
	var blinded: bool = fsm.mech.blind < 1.0 and not fsm.mech.fog_on() and state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]
	_set_haze(blinded)
	if state == BattleFSM.State.ENEMY_TELEGRAPH: _schedule()


## The active attack's own effects, each at its hit's impact + t (the FSM's telegraph hold, then the hit's impactTimeMs).
func _schedule() -> void:
	_serial += 1
	var atk: Dictionary = fsm.active_attack
	var spd: float = float(atk.get("speed", 1.0))
	var hold: float = float(fsm.moves.hold_ms(fsm))
	var hits: Array = atk.get("hits", []) as Array
	for i: int in range(hits.size()):
		var hit: Dictionary = hits[i] as Dictionary
		for fx: Variant in hit.get("fx", []):
			var d: Dictionary = fx as Dictionary
			if not (d.has("gust") or d.has("vortex")): continue
			var at: float = (hold + float(hit.get("impactTimeMs", 0))) / 1000.0 + float(d.get("t", 0.0)) / spd
			VfxKit.later(self, maxf(0.01, at), _fx.bind(_serial, i, d, spd), false)


func _fx(serial: int, idx: int, d: Dictionary, spd: float) -> void:
	if serial != _serial or fsm.hit_index > idx or not fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]:
		return   # the attack ended (a stagger cut it short, the hero fell) or a new one began
	var hero: UnitActor = hud.hero_actor
	var foe: UnitActor = hud.enemy_actor
	var gy: float = hero.global_position.y
	if d.has("gust"):
		var sec: float = float(d.get("travel", 0.1)) / spd
		if str(d["gust"]) == "in":   # sucked back: from behind the hero to him
			VeyrathGaleFx.gust(_world(), hero.global_position.x - 260.0, foe.global_position.x - 140.0, gy, sec, 7)
		else:
			VeyrathGaleFx.gust(_world(), foe.global_position.x - 150.0, hero.global_position.x, gy, sec)
			VfxKit.later(self, sec, func() -> void: VeyrathGaleFx.puff(_world(), hero.to_global(CHEST), -1.0), false)
	if d.has("vortex"):
		var life: float = float(d.get("life", 0.8)) / spd
		var at: Vector2 = hero.global_position + Vector2(float(d.get("dx", 0.0)), float(d.get("dy", 0.0)))
		FxFlip.play(_world(), str(d["vortex"]), at, {"px": float(d.get("px", 4.2)), "loop": true, "life": life, "z": 34, "speed": spd,
				"additive": bool(d.get("additive", false))})
		VeyrathGaleFx.swirl(_world(), hero.global_position, foe.global_position.x, life * 0.9)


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
	if hud == null or fsm == null or _row == null: return
	_row.position = hud.hero_actor.position + Vector2(0.0, HeroRows.y(hud, "blind", _row.on))
	if _motes != null: _motes.global_position = hud.hero_actor.to_global(HEAD)
	_poll -= delta
	if _poll > 0.0: return
	_poll = 0.1
	var on: bool = not VeyrathGale.blind_status(fsm).is_empty() and fsm.player_hp > 0
	var live: bool = fsm.mech.blind < 1.0
	if on != _row.on or live != _row.live:
		_row.on = on
		_row.live = live
		_row.queue_redraw()
	if _motes != null and _motes.emitting != on: _motes.emitting = on
