class_name VfxKit
extends RefCounted
## Shared procedural-VFX building blocks: additive material, pixel particles, rings, tapered slashes, screen flash, shake.

const SPEED_MUL: float = 2.3
const SIZE_MUL: float = 1.5

static var _pixel: ImageTexture
static var _add_mat: CanvasItemMaterial


static func additive() -> CanvasItemMaterial:
	if _add_mat == null:
		_add_mat = CanvasItemMaterial.new()
		_add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return _add_mat


static func pixel_tex() -> ImageTexture:
	if _pixel == null:
		var img: Image = Image.create(4, 4, false, Image.FORMAT_RGBA8)
		img.fill(Color.WHITE)
		_pixel = ImageTexture.create_from_image(img)
	return _pixel


## Builds a polygon from a flat [x0, y0, x1, y1, ...] list (PackedVector2Array([1, 2, ...]) with plain numbers is invalid).
static func poly(flat: Array) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i: int in range(0, flat.size() - 1, 2):
		pts.append(Vector2(float(flat[i]), float(flat[i + 1])))
	return pts


static func circle(radius: float, steps: int) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i: int in range(steps):
		var a: float = float(i) * TAU / float(steps)
		pts.append(Vector2(cos(a), sin(a)) * radius)
	return pts


static func expire(host: Node, node: Node, life: float) -> void:
	later(host, life, func() -> void: if is_instance_valid(node): node.queue_free())


static func later(host: Node, secs: float, action: Callable) -> void:
	host.get_tree().create_timer(secs, true, false, true).timeout.connect(action)


static func root(host: Node, pos: Vector2, life: float, z: int = 30) -> Node2D:
	var n := Node2D.new()
	n.z_index = z; n.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	host.add_child(n)
	n.global_position = pos
	expire(host, n, life)
	return n


static func embers(parent: Node2D, pos: Vector2, count: int, col_a: Color, col_b: Color, speed: Vector2, spread: float, dir: Vector2, gravity: float, life: float, size: Vector2) -> void:
	var holder := Node2D.new()
	holder.position = pos
	parent.add_child(holder)
	var bits: Array[Polygon2D] = []
	var vels: Array[Vector2] = []
	var half: float = deg_to_rad(spread)
	for i: int in range(count):
		var b := Polygon2D.new()
		var h: float = randf_range(size.x, size.y) * 2.0 * SIZE_MUL
		b.polygon = PackedVector2Array([Vector2(-h, -h), Vector2(h, -h), Vector2(h, h), Vector2(-h, h)])
		b.material = additive()
		holder.add_child(b)
		bits.append(b)
		vels.append(Vector2.from_angle(dir.angle() + randf_range(-half, half)) * randf_range(speed.x, speed.y) * SPEED_MUL)
	var tw: Tween = holder.create_tween()
	tw.tween_method(func(t: float) -> void:
		var sec: float = t * life
		var c: Color = col_a.lerp(col_b, clampf(t * 1.6, 0.0, 1.0))
		c.a = clampf(1.6 * (1.0 - t), 0.0, 1.0)
		for k: int in range(bits.size()):
			bits[k].position = vels[k] * sec + Vector2(0.0, 0.5 * gravity * SPEED_MUL * sec * sec)
			bits[k].color = c, 0.0, 1.0, life)
	tw.tween_callback(holder.queue_free)


static func ring(parent: Node2D, pos: Vector2, col: Color, radius: float, secs: float, squash: float = 1.0, width: float = 6.0) -> void:
	var r := Line2D.new()
	r.position = pos; r.width = width; r.default_color = col; r.closed = true; r.material = additive(); r.points = circle(18.0, 20)
	r.scale = Vector2(0.3, 0.3 * squash)
	parent.add_child(r)
	var s: float = radius / 18.0
	var tw: Tween = r.create_tween().set_parallel(true)
	tw.tween_property(r, "scale", Vector2(s, s * squash), secs).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_property(r, "modulate:a", 0.0, secs)


static func fade_scale(node: CanvasItem, from_s: Vector2, to_s: Vector2, grow_secs: float, fade_secs: float) -> void:
	node.set("scale", from_s)
	var tw: Tween = node.create_tween().set_parallel(true)
	tw.tween_property(node, "scale", to_s, grow_secs).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(node, "modulate:a", 0.0, fade_secs).set_delay(grow_secs)


static func slash(parent: Node2D, a: Vector2, b: Vector2, col: Color, width: float, secs: float, delay: float = 0.0) -> void:
	var blade := Polygon2D.new()
	blade.color = col; blade.material = additive(); blade.visible = false
	blade.polygon = PackedVector2Array([a, a + Vector2(2, 0), a + Vector2(0, 2)])
	parent.add_child(blade)
	var axis: Vector2 = (b - a).normalized().rotated(PI * 0.5)
	var tw: Tween = blade.create_tween()
	tw.tween_interval(delay)
	tw.tween_callback(blade.set_visible.bind(true))
	tw.tween_method(func(t: float) -> void:
		var tip: Vector2 = a.lerp(b, t)
		var mid: Vector2 = a.lerp(tip, 0.55)
		var off: Vector2 = axis * width * 0.5 * minf(1.0, t * 2.5)
		blade.polygon = PackedVector2Array([a, mid + off, tip, mid - off]), 0.06, 1.0, secs * 0.35)
	tw.tween_property(blade, "modulate:a", 0.0, secs * 0.65)


static func flash(host: Node, col: Color, secs: float) -> void:
	var layer := CanvasLayer.new()
	layer.layer = 60
	host.add_child(layer)
	var rect := ColorRect.new()
	rect.color = col; rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(rect)
	rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var tw: Tween = rect.create_tween()
	tw.tween_property(rect, "modulate:a", 0.0, secs)
	tw.tween_callback(layer.queue_free)


static func shake(host: Node, intensity: float, secs: float) -> void:
	host.call("request_shake", intensity, secs)


static func hit_stop(host: Node, secs: float, time_scale: float) -> void:
	host.call("trigger_hit_stop", secs, time_scale)
