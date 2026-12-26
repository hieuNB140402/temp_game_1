class_name KingDawn
extends Node
## King Auremont has lost, and with him the night: the end of the campaign. A tap ends the scene. Its art: art_src/enemy_auremont/fx/dawn.py.
## He goes down with both hands shut over the sun (his clip "defeated"); it gets out between his fingers (LEAK), has them open (FREE) and flies home to its place in the sky, behind the
## black disc (HOME). The moon goes off it (PART) and it dawns, for good. His armour goes to ash from the hem up (ASH) and an old man is left on his knees: he looks up, feels it warm, shuts
## his eyes and sleeps. The day stays over the field behind the result.

const WHO: String = "enemy_auremont"
const FX: String = "res://assets/sprites/vfx/enemy_auremont/"
const DAY: Shader = preload("res://assets/shaders/dawn_light.gdshader")
const LEAK: float = 0.82
const FREE: float = 1.56
const HOME: float = 2.42
const PART: float = 2.52
const ASH: float = 2.62
const END: float = 7.5
const PX: float = 4.963
const KING_PX: float = 3.2625     # his own pixel: 4 of the rig x 1.16 x display
const FIELD: Rect2 = Rect2(-650.0, -350.0, 2382.24, 1588.16)
const LEVEL: float = 0.92         # of the day, once it is there

var _hud: BattleHUD
var _t: float = 0.0
var _step: int = 0
var _sun: AnimatedSprite2D
var _moon: AnimatedSprite2D
var _old: AnimatedSprite2D
var _day: ColorRect
var _from: Vector2
var _sky: Vector2
var _gone: Array[CanvasItem] = []   # the black sun and its flames


## True while the scene has the end of the fight: BattleHUD hears of the victory once more when it is over.
static func holds(hud: BattleHUD) -> bool:
	if str(hud.fsm.enemy_data.get("id", "")) != WHO or hud.has_node("KingDawn"): return false
	var k := KingDawn.new()
	k.name = "KingDawn"
	k._hud = hud
	hud.add_child(k)
	return true


func _ready() -> void:
	_hud.enemy_actor.play_defeated()
	var sky: Node = _arena().find_child("SkyHud", true, false)
	_sky = SkyHud.AT
	if sky == null or not is_instance_valid(sky.get("_disc")): return
	_sky = (sky.get("_disc") as Node2D).global_position
	_gone.append(sky.get("_disc") as CanvasItem)
	for f: Variant in sky.get("_fire") as Array: _gone.append(f as CanvasItem)


func _input(ev: InputEvent) -> void:
	if _t < 0.6 or _step >= 6 or not (ev is InputEventMouseButton) or not (ev as InputEventMouseButton).pressed: return
	get_viewport().set_input_as_handled()
	get_tree().root.get_node("AudioManager/EnemySfx").call("drop")
	for n: Variant in [_sun, _moon, _old]: if is_instance_valid(n): (n as Node).queue_free()
	_hud.enemy_actor.visual_root.modulate.a = 0.0
	if not is_instance_valid(_day): _dawn()
	_t = maxf(_t, END)
	_shine()
	_real_sun()
	_end()


func _arena() -> Node: return _hud.enemy_actor.get_parent()
func _fx(id: String, at: Vector2, px: float, z: int, loop: bool = false) -> AnimatedSprite2D: return FxFlip.play(_arena(), FX + id, at, {"px": px, "z": z, "loop": loop})


func _process(delta: float) -> void:
	_t += delta
	if _step == 0 and _t >= LEAK: _step = 1; _fx("end_leak", _hud.enemy_actor.rig_view().point_world("core"), PX, 5)
	if _step == 1 and _t >= FREE: _step = 2; _loose()
	if _step in [2, 3] and is_instance_valid(_sun): _fly()
	if _step == 2 and _t >= HOME: _step = 3; _dawn(); _real_sun()
	if _step == 3 and _t >= PART: _step = 4; _moon.play("default")
	if _step == 4 and _t >= ASH: _step = 5; _turn_to_ash()
	if is_instance_valid(_day): _shine()
	if _step == 5 and _t >= END: _end()


## His hands are thrown open: it is out, and in front of the black disc a black moon waits for it.
func _loose() -> void:
	_from = _hud.enemy_actor.rig_view().point_world("core")
	_moon = _fx("day_moon", _sky, PX, 4)
	_moon.stop()
	_sun = _fx("end_sun", _from, PX, 3)
	VfxKit.shake(_hud.enemy_actor, 10.0, 0.26)


## Up in an arc, fast at first, slower as it comes home; it goes in behind the black disc.
func _fly() -> void:
	var u: float = clampf((_t - FREE) / (HOME - FREE), 0.0, 1.0)
	u = u * u * (3.0 - 2.0 * u)
	_sun.global_position = _from.lerp(_sky, u) + Vector2(26.0, -34.0) * sin(u * PI)
	if u >= 1.0: _sun.queue_free()


func _real_sun() -> void:
	for c: CanvasItem in _gone: if is_instance_valid(c): c.modulate.a = 0.0
	var s: AnimatedSprite2D = _fx("day_sun", _sky, PX, 0, true)
	_arena().move_child(s, _day.get_index() + 1)   # in the sky, behind the two of them


func _dawn() -> void:
	_day = ColorRect.new()
	_day.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_day.position = FIELD.position; _day.size = FIELD.size
	var m := ShaderMaterial.new()
	m.shader = DAY
	_day.material = m
	_arena().add_child(_day)
	_arena().move_child(_day, mini(_hud.hero_actor.get_index(), _hud.enemy_actor.get_index()))


func _shine() -> void:
	var m: ShaderMaterial = _day.material as ShaderMaterial
	m.set_shader_parameter("t", _t)
	m.set_shader_parameter("level", LEVEL * smoothstep(PART + 0.1, PART + 1.9, _t))
	m.set_shader_parameter("sun", (_sky - _day.global_position) / PX)


func _turn_to_ash() -> void:
	_old = _fx("end_sleep", _hud.enemy_actor.global_position + StandLine.drop(_hud.enemy_actor.unit_id, 1.16), KING_PX, 2)
	_hud.enemy_actor.visual_root.modulate.a = 0.0


## The light goes on moving behind the result.
func _end() -> void:
	_step = 6
	_hud._on_battle_state_changed(BattleFSM.State.BATTLE_VICTORY)
