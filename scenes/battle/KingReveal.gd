class_name KingReveal
extends Node
## Syzareth has fallen and it dawns, for as long as it takes a hand to close: King Auremont comes out of him (SecondLife). A tap ends the scene. Its art: art_src/enemy_auremont/fx/reveal.py.
## The light in Syzareth's chest gets loose and throws him open (TORN, his clip "burn"); it burns him to coal where he stands (COAL) and leaves him as an eclipse (OUT). The moon goes off the sun
## (PART), it is day, and quiet. Then a fist breaks out of the dead chest (HAND), a straight arm after it, takes the sun and shuts: dark, and an ember that beats twice. LIGHT: the coal comes off the king.

const ID: String = "enemy_auremont"
const SHEETS: Array[String] = ["chest_burst", "burning", "blaze", "dawn_sun", "dawn_moon", "husk", "husk_break", "dawn_grip", "king_ember", "shell_fall"]
const KING: String = "res://assets/sprites/units/enemy_auremont/rig/rig.json"
const FX: String = "res://assets/sprites/vfx/enemy_auremont/"
const DAY: Shader = preload("res://assets/shaders/dawn_light.gdshader")
const CUT: Shader = preload("res://assets/shaders/rig_cut.gdshader")
const TORN: float = 0.84
const COAL: float = 1.0
const OUT: float = 1.5
const PART: float = 2.15
const HAND: float = 3.9
const GRIP: float = 0.46          # from here on in the time of the king's clip "unveil"
const CRUSH: float = 0.64
const SHUT: float = 1.1
const LIGHT: float = 2.44
const BEATS: Array[float] = [1.5, 1.9]
const END: float = 7.4
const KNOCKS: Array[float] = [-0.62, -0.28]   # he strikes at it from inside before he is through
const BITE: float = 13.0 * 4.963  # how far the sun's middle lies beyond his palm: the fingers go into it
const ARM: Array[String] = ["arm_l", "arm_l_out", "elbow_l", "forearm_l", "forearm_l_out", "wrist_l", "wrist_l_out", "hand_l", "hand_l_open", "hand_l_fist"]
const PX: float = 4.963
const COAL_PX: float = 3.838      # Syzareth's own pixel
const FIELD: Rect2 = Rect2(-650.0, -350.0, 2382.24, 1588.16)   # the day: 480 x 320 of the hero's pixels

var _hud: BattleHUD
var _t: float = -1.0
var _step: int = 0
var _king: RigView
var _arm: Node2D                  # what is out of the hole: he is drawn only on this side of it
var _along: Vector2               # from his shoulder to his hand, px
var _place: Vector2               # where he stands with his shoulder in the hole
var _sun: AnimatedSprite2D
var _moon: AnimatedSprite2D
var _ember: AnimatedSprite2D
var _coal: AnimatedSprite2D
var _day: ColorRect
var _night: Polygon2D
var _name: VBoxContainer
var _from: Vector2
var _up: Vector2
var _knocked: int = 0
var _shown: bool = false
var _sky: Array = []              # the black sun of the chapter: gone while it is day


static func attach(hud: BattleHUD) -> void:
	var k := KingReveal.new()
	k.name = "KingReveal"
	k._hud = hud
	hud.add_child(k)
	var bus: Node = hud.get_tree().root.get_node("EventBus")
	bus.connect("enemy_becoming", k._begin)
	bus.connect("enemy_phase_changed", k._near)


func _ready() -> void: set_process(false)


## Syzareth is at half his life: the king is read now, not when the light goes out.
func _near(_phase: int) -> void:
	if SecondLife.next(_hud.fsm).is_empty(): return
	var sheets: Array[String] = []
	for s: String in SHEETS: sheets.append(FX + s)
	FxWarm.inside(ID, sheets)


func _begin() -> void:
	_t = 0.0; _step = 0; _knocked = 0; _shown = false
	var a: UnitActor = _hud.enemy_actor
	a._kill_action_tween()
	a.set_telegraph_glow(false, true)
	a.play_clip("burn")   # not his "defeated": that one ends the fight
	a.rig_view().rig._queued = ""
	_sound("reveal")
	var sky: Node = _arena().find_child("SkyHud", true, false)
	_sky = [sky.get("_disc")] if sky != null and is_instance_valid(sky.get("_disc")) else []
	set_process(true)


func _input(ev: InputEvent) -> void:
	if _t < 1.0 or not (ev is InputEventMouseButton) or not (ev as InputEventMouseButton).pressed: return   # a finger still fighting does not end the scene
	if _hud._pause.button.get_global_rect().has_point((ev as InputEventMouseButton).position): return
	get_viewport().set_input_as_handled()
	_hud.get_tree().root.get_node("AudioManager/EnemySfx").call("drop")
	_show_king(LIGHT)
	_end()


## A timeline of data/audio.json "enemies" of the king that is no clip of his: EnemySfx takes it like one.
func _sound(what: String) -> void: _hud.get_tree().root.get_node("EventBus").emit_signal("enemy_clip_started", ID, what, 1.0)
func _arena() -> Node: return _hud.enemy_actor.get_parent()
func _fx(id: String, at: Vector2, px: float, z: int, loop: bool = false) -> AnimatedSprite2D: return FxFlip.play(_arena(), FX + id, at, {"px": px, "z": z, "loop": loop})


func _process(delta: float) -> void:
	_t += delta
	var c: float = _t - HAND
	if _step == 0 and _t >= TORN: _step = 1; _torn()
	if _step == 1 and _t >= COAL: _step = 2; _coal = _fx("burning", _hud.enemy_actor.global_position, COAL_PX, 2); _fx("blaze", _hud.enemy_actor.global_position, COAL_PX, 3)
	if _step == 2 and _t >= OUT: _step = 3; _rise()
	if _step >= 3 and is_instance_valid(_sun): _follow(c)
	if _step == 3 and _t >= COAL + 0.89: _step = 4; _stand()
	if _step == 4 and _t >= PART: _step = 5; _moon.play("default")
	if is_instance_valid(_day): _shine()
	if _step == 5: _knock(c)
	if _step == 5 and c >= 0.0: _step = 6; _reach()
	if _step in [6, 7]: _slide(c)
	if _step == 6 and c >= CRUSH: _step = 7; _crush()
	if _step == 7 and c >= SHUT: _step = 8; _dark()
	if _step == 8: _beat(c)
	if _step == 8 and c >= LIGHT: _show_king(c)
	if _t >= END: _end()


func _torn() -> void:
	_from = _hud.enemy_actor.rig_view().point_world("core")
	_fx("chest_burst", _from, PX, 5)
	VfxKit.shake(_hud.enemy_actor, 12.0, 0.3)


## An eclipse comes out of the light in his chest and climbs to where the hand will find it.
func _rise() -> void:
	_from = _hud.enemy_actor.rig_view().point_world("core")
	_arm = Node2D.new()
	_arm.z_index = 4
	_arena().add_child(_arm)
	_king = RigView.new()
	_arm.add_child(_king)
	_king.setup(KING)
	var a: UnitActor = _hud.enemy_actor
	_king.global_position = a.global_position
	_king.scale = Vector2.ONE * 1.16 * float(_king.rig.meta.get("display", 1.0))
	_king.rig.seek("unveil", GRIP)
	var sh: Vector2 = _king.point_world("shoulder_l")
	_along = _king.point_world("grasp") - sh
	_place = a.global_position + _from - sh
	_up = _from + _along + _along.normalized() * BITE
	var m := ShaderMaterial.new()
	m.shader = CUT
	m.set_shader_parameter("cells", float(_king.rig.meta.get("size", 1000)) / float(_king.rig.meta.get("grid", 4)))
	m.set_shader_parameter("at", _from)
	m.set_shader_parameter("out_dir", _along.normalized())
	_king.view.material = m
	_arm.visible = false
	_sun = _fx("dawn_sun", _from, PX, 3, true)   # the fingers close over it
	_moon = _fx("dawn_moon", _from, PX, 7)
	_moon.stop()


func _stand() -> void:
	_coal.queue_free()
	_coal = _fx("husk", _hud.enemy_actor.global_position, COAL_PX, 2, true)
	_hud.enemy_actor.visual_root.modulate.a = 0.0
	_day = ColorRect.new()
	_day.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_day.position = FIELD.position; _day.size = FIELD.size
	var m := ShaderMaterial.new()
	m.shader = DAY
	_day.material = m
	_arena().add_child(_day)
	_arena().move_child(_day, mini(_hud.hero_actor.get_index(), _hud.enemy_actor.get_index()))   # behind the two of them


func _shine() -> void:
	var m: ShaderMaterial = _day.material as ShaderMaterial
	var u: float = smoothstep(PART + 0.15, PART + 1.0, _t)
	m.set_shader_parameter("t", _t)
	m.set_shader_parameter("level", u)
	m.set_shader_parameter("sun", (_up - _day.global_position) / PX)
	for d: Variant in _sky: if is_instance_valid(d): (d as CanvasItem).modulate.a = 1.0 - u


func _follow(c: float) -> void:
	var u: float = clampf((_t - OUT) / (PART - OUT), 0.0, 1.0)
	_sun.global_position = _from.lerp(_up, u * u * (3.0 - 2.0 * u)) if c < GRIP else _king.point_world("grasp") + _along.normalized() * BITE
	_sun.position.y += 3.0 * sin(_t * 2.6) * smoothstep(PART, PART + 0.4, _t) * (1.0 - smoothstep(-0.2, 0.3, c))   # it hangs there, light
	if is_instance_valid(_moon): _moon.global_position = _sun.global_position


## The dead thing jolts.
func _knock(c: float) -> void:
	if _knocked < KNOCKS.size() and c >= KNOCKS[_knocked]:
		_knocked += 1
		VfxKit.shake(_hud.enemy_actor, 4.0 + 2.0 * float(_knocked), 0.1)
	var q: float = 0.0
	for i: int in range(_knocked): q += exp(-(c - KNOCKS[i]) * 16.0) * cos((c - KNOCKS[i]) * 60.0)
	_coal.global_position = _hud.enemy_actor.global_position + Vector2(-7.0 * q, -3.0 * absf(q))


func _reach() -> void:
	_king.rig.play("unveil", 0.0)
	for n: Variant in _king.rig._sprites: (_king.rig.sprite(str(n))).visible = str(n) in ARM   # the rest of him is inside
	_arm.visible = true
	_fx("husk_break", _from, COAL_PX, 3)
	VfxKit.shake(_hud.enemy_actor, 9.0, 0.16)


## The arm goes out of the hole along its own line: the fist at a blow, a beat, then all of it, each a little too far and back.
func _slide(c: float) -> void:
	var u: float = 0.40 * (1.0 - exp(-c * 38.0) * cos(c * 30.0))
	if c > 0.2: u = lerpf(0.40, 1.0, 1.0 - exp(-(c - 0.2) * 13.0) * cos((c - 0.2) * 9.0))
	var shiver: float = 0.0 if c < GRIP else minf(1.0, (c - GRIP) * 4.0) * 2.6   # it does not come willingly
	_king.global_position = _place - _along * (1.0 - u) + Vector2(sin(c * 71.0), cos(c * 57.0)) * shiver


func _crush() -> void:
	_sun.queue_free()
	_fx("dawn_grip", _king.point_world("grasp"), PX, 3)
	VfxKit.shake(_hud.enemy_actor, 7.0, 0.16)


func _dark() -> void:
	_night = Polygon2D.new()
	_night.polygon = PackedVector2Array([Vector2(-800, -800), Vector2(1900, -800), Vector2(1900, 2800), Vector2(-800, 2800)])
	_night.color = Color(0.012, 0.008, 0.014); _night.z_index = 60
	_arena().add_child(_night)
	FxWarm.enemy(ID)   # in the dark: Syzareth is let go, the king's moves are built
	_king.global_position = _hud.enemy_actor.global_position + StandLine.drop(ID, 1.16)   # unseen, he draws himself up in his own place
	for d: Variant in _sky: if is_instance_valid(d): (d as CanvasItem).modulate.a = 1.0
	_day.queue_free()
	_ember = _fx("king_ember", _king.point_world("core"), PX, 61)
	_ember.stop()


func _beat(c: float) -> void:
	_ember.global_position = _king.point_world("core")
	_ember.visible = c > 1.32   # not before his fist has brought it home
	var f: int = 0
	for b: float in BEATS:
		if c >= b and c < b + 0.24: f = 1 + mini(3, int((c - b) / 0.06))
	_ember.frame = f


func _show_king(at: float) -> void:
	if _shown: return
	_shown = true
	_step = 9
	for n: Variant in [_arm, _sun, _moon, _ember, _night, _day, _coal]: if is_instance_valid(n): (n as Node).queue_free()
	for d: Variant in _sky: if is_instance_valid(d): (d as CanvasItem).modulate.a = 1.0
	var a: UnitActor = _hud.enemy_actor
	SecondLife.swap(_hud.fsm)
	_hud._last_wave_idx = -1
	_hud._sync_enemy_header()
	a.visual_root.modulate.a = 1.0
	a.rig_view().rig.play("unveil", 0.0)
	a.rig_view().rig.time = at
	_sound("reveal_shell")
	_fx("shell_fall", a.global_position, COAL_PX, 40)
	VfxKit.shake(a, 10.0, 0.22)
	_card()


## His name, over the field, while the last plates fall.
func _card() -> void:
	_name = VBoxContainer.new()
	_name.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for row: Array in [["AUREMONT", 88, Color("ffd98a")], [str(_hud.fsm.enemy_data.get("title", "")), 42, Color("e9dcc4")]]:
		var l := Label.new()
		l.text = str(row[0])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_font_override("font", UiTokens.title_font())
		l.add_theme_font_size_override("font_size", int(row[1]))
		l.add_theme_color_override("font_color", row[2] as Color)
		l.add_theme_color_override("font_outline_color", Color("180806"))
		l.add_theme_constant_override("outline_size", 14)
		_name.add_child(l)
	_name.z_index = 50
	_hud.add_child(_name)
	_name.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_name.position.y = 262.0
	_name.add_theme_constant_override("separation", -8)
	_name.modulate.a = 0.0
	var tw: Tween = _name.create_tween()
	tw.tween_interval(0.22)
	tw.tween_property(_name, "modulate:a", 1.0, 0.16)
	tw.tween_interval(1.5)
	tw.tween_property(_name, "modulate:a", 0.0, 0.35)
	tw.tween_callback(_name.queue_free)


func _end() -> void:
	set_process(false)
	_t = -1.0
	SecondLife.go_on(_hud.fsm)
