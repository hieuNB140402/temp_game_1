class_name BattleAtmosphere
extends Node2D
## Moonlit mist drifting across the arena, thinning out to nothing at its edges.
## On the backgrounds of chapters 2 to 5 (BattleBackdrop) the lamps painted in the picture glow and flicker instead, with sparks of their colour.

const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")

var _mist_bands: Array[Dictionary] = []
var _arena_width: float = 1080.0
var _time_acc: float = 0.0
var _lamps: Array[Sprite2D] = []
static var _glow: ImageTexture


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_build_mist_layers()
	update_layout()
	if get_viewport() != null:
		get_viewport().size_changed.connect(update_layout)


func update_layout() -> void:
	var vp: Vector2 = Responsive.get_viewport_size(self)
	var m: Dictionary = Responsive.compute_arena_metrics(vp, 0.0)
	_arena_width = vp.x
	var arena_bottom_y: float = float(m["arena_bottom_y"])
	for band: Dictionary in _mist_bands:
		var node: Polygon2D = band["node"] as Polygon2D
		node.position.y = arena_bottom_y * float(band["y_ratio"])


## The lamps of the picture behind the fight: a glow on each and no mist bands (the pictures have their own). None (the bridge): the mist drifts.
func set_lamps(points: Array, col: Color) -> void:
	for l: Sprite2D in _lamps: l.queue_free()
	_lamps.clear()
	for b: Dictionary in _mist_bands: (b["node"] as Node2D).visible = points.is_empty()
	for p: Variant in points:
		var s := Sprite2D.new()
		s.texture = _glow_tex(); s.scale = Vector2(8.0, 8.0); s.position = p as Vector2; s.modulate = Color(col, 0.4)
		var mat := CanvasItemMaterial.new()
		mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		s.material = mat
		add_child(s); _lamps.append(s)
		s.add_child(_sparks(col))


func _sparks(col: Color) -> CPUParticles2D:
	var e := CPUParticles2D.new()
	e.amount = 5; e.lifetime = 2.6; e.preprocess = 2.0; e.scale_amount_min = 0.5; e.scale_amount_max = 0.6
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE; e.emission_sphere_radius = 2.0
	e.direction = Vector2.UP; e.spread = 35.0; e.gravity = Vector2(0.0, -1.0); e.initial_velocity_min = 2.0; e.initial_velocity_max = 6.0
	var g := Gradient.new()
	g.set_color(0, Color(col.lightened(0.4), 1.0)); g.set_color(1, Color(col, 0.0))
	e.color_ramp = g
	return e


## A round glow in four flat steps, one texel a pixel of the picture's size.
static func _glow_tex() -> ImageTexture:
	if _glow != null: return _glow
	var img: Image = Image.create(25, 25, false, Image.FORMAT_RGBA8)
	for y: int in range(25):
		for x: int in range(25):
			var d: float = Vector2(x - 12, y - 12).length() / 12.5
			img.set_pixel(x, y, Color(1.0, 1.0, 1.0, maxf(0.0, ceilf((1.0 - d) * 4.0) / 4.0) * 0.55 if d < 1.0 else 0.0))
	_glow = ImageTexture.create_from_image(img)
	return _glow


func _process(delta: float) -> void:
	_time_acc += delta
	for i: int in range(_lamps.size()):
		var f: float = 0.5 + 0.22 * sin(_time_acc * 7.3 + float(i) * 2.4) + 0.16 * sin(_time_acc * 17.1 + float(i) * 1.3)
		_lamps[i].modulate.a = 0.34 + 0.2 * roundf(f * 4.0) / 4.0   # in steps, like the picture's flat tones
	for band: Dictionary in _mist_bands:
		var node: Polygon2D = band["node"] as Polygon2D
		var speed: float = float(band["speed"])
		var width_span: float = float(band["span"])
		node.position.x += speed * delta
		if node.position.x > _arena_width + width_span * 0.5:
			node.position.x = -width_span * 0.5


func _build_mist_layers() -> void:
	var configs: Array[Dictionary] = [
		{"y_ratio": 0.797, "h": 28.0, "w": 520.0, "x": 220.0, "speed": 14.0, "alpha": 0.12},
		{"y_ratio": 0.831, "h": 32.0, "w": 640.0, "x": 760.0, "speed": 20.0, "alpha": 0.10},
		{"y_ratio": 0.880, "h": 24.0, "w": 480.0, "x": 460.0, "speed": 26.0, "alpha": 0.08},
	]
	for cfg: Dictionary in configs:
		var w: float = float(cfg["w"])
		var h: float = float(cfg["h"])
		var mist := Polygon2D.new()
		var col := Color(0.68, 0.78, 0.86, float(cfg["alpha"]))
		var clear := Color(col, 0.0)
		mist.polygon = PackedVector2Array([Vector2(-w * 0.5, 0.0), Vector2(-w * 0.3, -h), Vector2(0.0, -h * 1.3), Vector2(w * 0.3, -h), Vector2(w * 0.5, 0.0), Vector2(w * 0.3, h), Vector2(0.0, h * 1.3), Vector2(-w * 0.3, h), Vector2.ZERO])
		mist.polygons = [PackedInt32Array([8, 0, 1]), PackedInt32Array([8, 1, 2]), PackedInt32Array([8, 2, 3]), PackedInt32Array([8, 3, 4]), PackedInt32Array([8, 4, 5]), PackedInt32Array([8, 5, 6]), PackedInt32Array([8, 6, 7]), PackedInt32Array([8, 7, 0])]
		mist.internal_vertex_count = 1
		mist.vertex_colors = PackedColorArray([clear, clear, clear, clear, clear, clear, clear, clear, col])   # it thins out to nothing at its edge
		mist.position = Vector2(float(cfg["x"]), 860.0)
		add_child(mist)
		_mist_bands.append({"node": mist, "speed": float(cfg["speed"]), "span": w, "y_ratio": float(cfg["y_ratio"])})
