class_name BattleAtmosphere
extends Node2D
## Pixel-crisp dark fantasy atmosphere for the 55% gothic bridge arena:
## flickering amber braziers, rising embers, and drifting moonlit mist.

const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")

var _flames: Array[Dictionary] = []
var _mist_bands: Array[Dictionary] = []
var _braziers: Array[Node2D] = []
var _arena_width: float = 1080.0
var _time_acc: float = 0.0


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_build_mist_layers()
	_build_braziers()
	update_layout()
	if get_viewport() != null:
		get_viewport().size_changed.connect(update_layout)


func update_layout() -> void:
	var vp: Vector2 = Responsive.get_viewport_size(self)
	var m: Dictionary = Responsive.compute_arena_metrics(vp, 0.0)
	_arena_width = vp.x
	var arena_bottom_y: float = float(m["arena_bottom_y"])
	if _braziers.size() >= 2:
		_braziers[0].position = Vector2(float(m["brazier_left_x"]), float(m["brazier_y"]))
		_braziers[1].position = Vector2(float(m["brazier_right_x"]), float(m["brazier_y"]))
	for band: Dictionary in _mist_bands:
		var node: Polygon2D = band["node"] as Polygon2D
		node.position.y = arena_bottom_y * float(band["y_ratio"])


func _process(delta: float) -> void:
	_time_acc += delta
	for entry: Dictionary in _flames:
		var phase: float = float(entry["phase"])
		var outer: Polygon2D = entry["outer"] as Polygon2D
		var core: Polygon2D = entry["core"] as Polygon2D
		var halo: Polygon2D = entry["halo"] as Polygon2D
		var flicker: float = 0.88 + 0.14 * sin(_time_acc * 11.5 + phase) + 0.08 * cos(_time_acc * 19.0 + phase * 1.7)
		outer.scale = Vector2(1.0 + (flicker - 1.0) * 0.45, flicker)
		core.scale = Vector2(1.0, 0.85 + 0.25 * sin(_time_acc * 15.0 + phase))
		halo.modulate.a = clampf(0.14 + 0.07 * sin(_time_acc * 9.5 + phase), 0.08, 0.24)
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
		mist.polygon = PackedVector2Array([
			Vector2(-w * 0.5, 0.0),
			Vector2(-w * 0.35, -h),
			Vector2(w * 0.35, -h),
			Vector2(w * 0.5, 0.0),
		])
		mist.position = Vector2(float(cfg["x"]), 860.0)
		mist.color = Color(0.68, 0.78, 0.86, float(cfg["alpha"]))
		add_child(mist)
		_mist_bands.append({"node": mist, "speed": float(cfg["speed"]), "span": w, "y_ratio": float(cfg["y_ratio"])})


func _build_braziers() -> void:
	var pixel_tex: ImageTexture = _make_pixel_tex(6, 6)
	for i: int in range(2):
		var root := Node2D.new()
		add_child(root)
		_braziers.append(root)

		var bowl := Polygon2D.new()
		bowl.color = Color(0.14, 0.13, 0.17, 1.0)
		bowl.polygon = PackedVector2Array([-22, -16, 22, -16, 16, 0, -16, 0])
		root.add_child(bowl)

		var rim := Polygon2D.new()
		rim.color = Color(0.32, 0.26, 0.22, 1.0)
		rim.polygon = PackedVector2Array([-24, -20, 24, -20, 24, -14, -24, -14])
		root.add_child(rim)

		var halo := Polygon2D.new()
		halo.color = Color(1.0, 0.62, 0.18, 1.0)
		halo.modulate.a = 0.16
		halo.position = Vector2(0, -34)
		halo.polygon = _make_octagon(68.0)
		var add_mat := CanvasItemMaterial.new()
		add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		halo.material = add_mat
		root.add_child(halo)

		var outer := Polygon2D.new()
		outer.position = Vector2(0, -18)
		outer.color = Color(0.98, 0.45, 0.12, 0.92)
		outer.polygon = PackedVector2Array([-14, 0, -10, -22, 0, -40, 10, -22, 14, 0])
		root.add_child(outer)

		var core := Polygon2D.new()
		core.position = Vector2(0, -18)
		core.color = Color(1.0, 0.88, 0.46, 0.96)
		core.polygon = PackedVector2Array([-7, 0, -5, -14, 0, -26, 5, -14, 7, 0])
		root.add_child(core)

		var embers := GPUParticles2D.new()
		embers.position = Vector2(0, -28)
		embers.amount = 10
		embers.lifetime = 1.25
		embers.texture = pixel_tex
		embers.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		var pm := ParticleProcessMaterial.new()
		pm.direction = Vector3(0, -1, 0)
		pm.spread = 22.0
		pm.initial_velocity_min = 24.0
		pm.initial_velocity_max = 52.0
		pm.gravity = Vector3(0, -12.0, 0)
		pm.scale_min = 0.8
		pm.scale_max = 1.4
		var grad := Gradient.new()
		grad.set_color(0, Color(1.0, 0.86, 0.40, 0.95))
		grad.set_color(1, Color(0.95, 0.35, 0.10, 0.0))
		var grad_tex := GradientTexture1D.new()
		grad_tex.gradient = grad
		pm.color_ramp = grad_tex
		embers.process_material = pm
		root.add_child(embers)

		_flames.append({"outer": outer, "core": core, "halo": halo, "phase": float(i) * 2.1})


func _make_octagon(radius: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i: int in range(8):
		var a: float = float(i) * TAU / 8.0
		pts.append(Vector2(cos(a) * radius, sin(a) * radius))
	return pts


func _make_pixel_tex(w: int, h: int) -> ImageTexture:
	var img: Image = Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	return ImageTexture.create_from_image(img)
