class_name VeyrathWings
extends Node2D
## The night of Đêm Tàn Cánh Rách (VeyrathNightfallHud): his own wings, grown to 2.6 times their size and gone violet, behind both fighters. They are drawn with the
## joints of his rig, so they beat exactly as his own would, in a small viewport whose pixel is the hero's (4.96 pt). His own are hidden meanwhile; when it ends
## these shrink back into them. Pictures: rig/great_<part>.png (art_src/enemy_veyrath/fx/great.py).

const PX: float = 4.96
const SIZE: Vector2i = Vector2i(248, 210)
const BACK: Vector2 = Vector2(124.0, 124.0)   # his back in the viewport
const SMALL: float = 0.39   # as large as his own
const SHADER: Shader = preload("res://assets/shaders/great_wing.gdshader")
const PICTURE: String = "res://assets/sprites/units/enemy_veyrath/rig/great_%s.png"
const OWN: Array[String] = ["wing_back", "wing_front_outer", "wing_front_inner"]

enum Step { GROW, STAND, HOLD, SHRINK }

var step: Step = Step.GROW
var _t: float = 0.0
var _hold: float = 0.0
var _rv: RigView
var _view: Sprite2D
var _mat: ShaderMaterial
var _parts: Array[Array] = []   # node, part


## Reads the pictures and makes the shader ready while the fight opens: grown on the spot they cost 36 ms on the phone. Whoever calls keeps what comes back.
static func warm() -> Array[Resource]:
	var out: Array[Resource] = []
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	out.append(mat)
	for part: String in OWN: out.append(load(PICTURE % part) as Texture2D)
	if DisplayServer.get_name() != "headless": FxFlip._show_speck(out[1] as Texture2D, Rect2(0.0, 0.0, 2.0, 2.0), mat)
	return out


static func rise(world: Node, rv: RigView, before: Node) -> VeyrathWings:
	var n := VeyrathWings.new()
	n._rv = rv
	world.add_child(n)
	world.move_child(n, before.get_index())   # over the arena, behind both fighters
	if rv != null: n._build()
	return n


func _build() -> void:
	var vp := SubViewport.new()
	vp.size = SIZE
	vp.transparent_bg = true
	vp.disable_3d = true
	vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	_mat = ShaderMaterial.new()
	_mat.shader = SHADER
	var rest: Dictionary = {}
	for p: Variant in _rv.rig.meta.get("parts", []) as Array: rest[str((p as Dictionary)["name"])] = p
	var back := Node2D.new()
	back.position = BACK
	vp.add_child(back)
	for part: String in OWN:   # the far wing first
		var joint := Node2D.new()
		back.add_child(joint)
		var d: Dictionary = rest[part] as Dictionary
		var spr := Sprite2D.new()
		spr.texture = load(PICTURE % part) as Texture2D
		spr.region_enabled = true
		spr.region_rect = Rect2(Vector2.ZERO, spr.texture.get_size() * Vector2(0.5, 1.0))
		spr.centered = false
		spr.offset = (_v2(d["origin"]) - _v2(d["pivot"])) * 0.5   # 4 rig px are one pixel of his, two of these
		spr.material = _mat
		joint.add_child(spr)
		_parts.append([joint, part])
	_view = Sprite2D.new()
	_view.texture = vp.get_texture()
	_view.centered = false
	_view.offset = -BACK
	_view.scale = Vector2(PX, PX)
	_view.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(_view)
	_own(0.0)
	_place()


func _v2(a: Variant) -> Vector2: return Vector2(float((a as Array)[0]), float((a as Array)[1]))


## It is over. `spent`: the finisher has shaken the dead out of them, they stand a moment longer.
func go(spent: bool) -> void:
	_hold = 0.2 if spent else 0.0
	step = Step.HOLD
	_t = 0.0


func _own(a: float) -> void:
	if not is_instance_valid(_rv): return
	for p: String in OWN: _rv.rig.sprite(p).self_modulate.a = a


func _exit_tree() -> void: _own(1.0)


func _process(delta: float) -> void:
	_t += delta
	if step == Step.GROW and _t >= 0.5: step = Step.STAND
	elif step == Step.HOLD and _t >= _hold:
		step = Step.SHRINK
		_t = 0.0
	elif step == Step.SHRINK and _t >= 0.4:
		queue_free()
		return
	if _view != null and is_instance_valid(_rv): _place()


## How far they have grown: 0 as his own, 1 in full.
func grown() -> float:
	match step:
		Step.GROW:
			var u: float = clampf((_t - 0.06) / 0.4, 0.0, 1.0) - 1.0
			return 1.0 + 2.2 * u * u * u + 1.2 * u * u   # thrown open a little past the full, and back
		Step.SHRINK:
			var v: float = clampf(_t / 0.38, 0.0, 1.0)
			return 1.0 - v * v
	return 1.0


func _place() -> void:
	var g: float = grown()
	var k: float = lerpf(SMALL, 1.0, g)
	_mat.set_shader_parameter("turn", clampf(g * 1.6, 0.0, 1.0))
	var root: Vector2 = _rv.rig.joint("wing_front_inner").global_position
	global_position = _rv.view.to_global(root + _rv.view.offset).snapped(Vector2(PX, PX))
	for e: Array in _parts:
		var j: Transform2D = _rv.rig.joint(str(e[1])).global_transform
		(e[0] as Node2D).transform = Transform2D(j.x * k, j.y * k, (j.origin - root) * 0.5 * k)
