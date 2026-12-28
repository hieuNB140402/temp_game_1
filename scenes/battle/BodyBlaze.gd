class_name BodyBlaze
extends Sprite2D
## The whole samurai on fire while Oni Possession lasts (BodyFire owns it): assets/shaders/body_blaze.gdshader over his rig's own picture, on its art
## pixels, so the flames leave the outline he has at that moment, in every clip. They lean back in the wind and against his speed, catch in FADE_IN s,
## die in FADE_OUT s, and flare up when a parry burns the attacker. The head has its own fire (OniHead). Colours: the bands of that fire.

const SHADER: Shader = preload("res://assets/shaders/body_blaze.gdshader")
const BANDS: Array[Color] = [Color8(108, 22, 25), Color8(167, 37, 35), Color8(204, 69, 36), Color8(227, 114, 40), Color8(237, 155, 57), Color8(243, 194, 91)]
const FADE_IN: float = 0.45
const FADE_OUT: float = 0.5
const WIND: float = -0.28          # cells back for each cell up, standing still
const DRAG: float = 0.00075        # ... and more for each pt/s he moves

var _rv: RigView
var _ink: ShaderMaterial
var _t: float = 0.0
var _power: float = 0.0
var _flare: float = 0.0
var _lean: float = WIND
var _was: float = 0.0
var _out: bool = false


static func light(hero: UnitActor) -> BodyBlaze:
	if hero.rig_view() == null: return null
	var b := BodyBlaze.new()
	b._start(hero.rig_view())
	return b


func _start(rv: RigView) -> void:
	_rv = rv
	centered = false
	var grid: float = float(rv.rig.meta.get("grid", 6))
	var cells: float = float(rv.rig.meta.get("size", 864)) / grid
	scale = Vector2(grid, grid)
	offset = rv.view.offset / grid
	var m: ShaderMaterial = CellPaint.on(self, SHADER, Vector2(cells, cells), rv.view.texture).ink()
	m.set_shader_parameter("cells", cells)
	for i: int in BANDS.size(): m.set_shader_parameter("band%d" % i, BANDS[i])
	_ink = m
	rv.view.add_child(self)
	_was = global_position.x
	_feed()


func die() -> void:
	_out = true


func flare() -> void:
	_flare = 1.0


func _process(delta: float) -> void:
	_t += delta
	_power = move_toward(_power, 0.0 if _out else 1.0, delta / (FADE_OUT if _out else FADE_IN))
	if _out and _power <= 0.0:
		queue_free()
		return
	_flare = move_toward(_flare, 0.0, delta / 0.45)
	var speed: float = clampf((global_position.x - _was) / maxf(delta, 0.001), -1400.0, 1400.0)
	_was = global_position.x
	_lean = lerpf(_lean, WIND - speed * DRAG, 1.0 - exp(-delta * 14.0))
	_feed()


func _feed() -> void:
	var m: ShaderMaterial = _ink
	var grid: float = float(_rv.rig.meta.get("grid", 6))
	m.set_shader_parameter("t", _t)
	m.set_shader_parameter("power", _power)
	m.set_shader_parameter("flare", _flare)
	m.set_shader_parameter("lean", _lean)
	m.set_shader_parameter("skull", _rv.rig.joint("head").to_global(OniHead.SKULL) / grid)
