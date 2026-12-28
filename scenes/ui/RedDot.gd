class_name RedDot
extends TextureRect
## The one red dot of the game: something waits there to be taken or spent. A red stone that glitters, lying over the top right corner of the button or
## card it is on, the same size everywhere. Its glow and sparks are a shader (red_dot.gdshader), so it costs no code while it is shown.
## Its place reaches OVER past the corner: the parent must not clip its contents, and needs that much room round it.

const SIDE: float = 48.0
const OVER: float = 16.0
const GLOW: float = 24.0   # the glow reaches this far round the stone

static var _mat: ShaderMaterial


func _init(lit: bool = false) -> void:
	name = "Dot"
	texture = UiKit.dot_texture()
	texture_filter = UiKit.ICON_FILTER
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	self_modulate = Color(1.45, 1.25, 1.2)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = lit
	set_anchors_preset(Control.PRESET_TOP_RIGHT)
	offset_left = OVER - SIDE; offset_top = -OVER; offset_right = OVER; offset_bottom = SIDE - OVER
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = load("res://assets/shaders/red_dot.gdshader") as Shader
		_mat.set_shader_parameter("side", SIDE + GLOW * 2.0)
		_mat.set_shader_parameter("stone", SIDE * 0.5)
	var life := ColorRect.new()
	life.material = _mat
	life.mouse_filter = Control.MOUSE_FILTER_IGNORE
	life.position = Vector2(-GLOW, -GLOW); life.size = Vector2.ONE * (SIDE + GLOW * 2.0)
	add_child(life)


static func on(parent: Control, lit: bool) -> RedDot:
	var d := RedDot.new(lit)
	parent.add_child(d)
	return d


## It goes out and comes back, about once a second, where it must be seen in the middle of a fight. Its place and size stay.
func blink() -> void:
	var t: Tween = create_tween().set_loops()
	t.tween_property(self, "modulate:a", 0.1, 0.3).set_trans(Tween.TRANS_SINE).set_delay(0.4)
	t.tween_property(self, "modulate:a", 1.0, 0.25).set_trans(Tween.TRANS_SINE)


## A scroll cuts what leaves it: this holds one that is OVER larger at the top and the right, its page where it was, so that the dots show whole.
static func room(scroll: ScrollContainer) -> MarginContainer:
	var m := MarginContainer.new()
	m.size_flags_vertical = Control.SIZE_EXPAND_FILL
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_theme_constant_override("margin_right", -int(OVER))
	m.add_theme_constant_override("margin_top", -int(OVER))
	var pad := StyleBoxEmpty.new()
	pad.content_margin_right = OVER; pad.content_margin_top = OVER
	scroll.add_theme_stylebox_override("panel", pad)
	m.add_child(scroll)
	return m
