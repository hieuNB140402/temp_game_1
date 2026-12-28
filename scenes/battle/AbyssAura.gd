class_name AbyssAura
extends Sprite2D
## The dark that rises off a hero in the corrupted form (Valeria Veyr), as long as she wears it: assets/shaders/abyss_aura.gdshader behind her rig's own
## picture, so it leaves the outline she and her blade have at that moment, in every clip, and streams back when she dashes. RigForm lights it with the
## form's pictures (rig.json "forms" "aura": 4 colours, the smoke first). It dies away as she falls and comes back if she is raised.

const SHADER: Shader = preload("res://assets/shaders/abyss_aura.gdshader")
const FADE_IN: float = 0.9
const FADE_OUT: float = 0.35
const WIND: float = -0.30          # cells back for each cell up, standing still
const DRAG: float = 0.00085        # ... and more for each pt/s she moves

var _rv: RigView
var _ink: ShaderMaterial
var _t: float = 0.0
var _power: float = 0.0
var _lean: float = WIND
var _was: float = 0.0


static func light(rig: CutoutRig, tones: Array) -> void:
	var rv: RigView = (rig.get_parent().get_parent() as RigView) if rig.get_parent() != null else null
	if rv == null or rv.view == null or rv.view.has_node("AbyssAura"): return
	var a := AbyssAura.new()
	a.name = "AbyssAura"
	a._start(rv, tones)


func _start(rv: RigView, tones: Array) -> void:
	_rv = rv
	centered = false
	var grid: float = float(rv.rig.meta.get("grid", 6))
	var cells: float = float(rv.rig.meta.get("size", 864)) / grid
	scale = Vector2(grid, grid)
	offset = rv.view.offset / grid
	show_behind_parent = true
	var m: ShaderMaterial = CellPaint.on(self, SHADER, Vector2(cells, cells), rv.view.texture).ink()
	m.set_shader_parameter("cells", cells)
	for i: int in tones.size(): m.set_shader_parameter("tone%d" % i, Color(str(tones[i])))
	_ink = m
	rv.view.add_child(self)
	_was = global_position.x
	_feed()


func _process(delta: float) -> void:
	_t += delta
	var falling: bool = _rv.rig.current == "defeated"
	_power = move_toward(_power, 0.0 if falling else 1.0, delta / (FADE_OUT if falling else FADE_IN))
	visible = _power > 0.0
	var speed: float = clampf((global_position.x - _was) / maxf(delta, 0.001), -1400.0, 1400.0)
	_was = global_position.x
	_lean = lerpf(_lean, WIND - speed * DRAG, 1.0 - exp(-delta * 14.0))
	_feed()


func _feed() -> void:
	var m: ShaderMaterial = _ink
	m.set_shader_parameter("t", _t)
	m.set_shader_parameter("power", _power)
	m.set_shader_parameter("lean", _lean)
	m.set_shader_parameter("heart", _rv.rig.joint("torso").global_position / float(_rv.rig.meta.get("grid", 6)))
