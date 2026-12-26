class_name VfxKit
extends RefCounted
## Shared procedural-VFX building blocks: additive material, pixel particles, flares, flame tongues, tapered slashes, screen flash, shake. No circles or rings (project rule).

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


static func expire(host: Node, node: Node, life: float) -> void:
	free_later(host, life, node)


## Frees `node` after `secs` (on a Timer under `host`) if it still exists. The lambda holds only a WeakRef: a lambda that captures the
## node itself prints "Lambda capture at index 0 was freed" when the node is gone first (a burst that freed itself, a parent freed).
static func free_later(host: Node, secs: float, node: Node) -> void:
	var wr: WeakRef = weakref(node)
	later(host, secs, func() -> void:
		var n: Node = wr.get_ref() as Node
		if n != null: n.queue_free())


## Runs `action` after `secs` on a Timer that is a child of `host`, so it dies with the host (a SceneTree timer would
## outlive a battle that is left and call into freed nodes). Real time by default (hit-stop must not stretch it).
static func later(host: Node, secs: float, action: Callable, ignore_time_scale: bool = true) -> void:
	if host == null or not host.is_inside_tree():
		return
	var tm := Timer.new()
	tm.one_shot = true
	tm.wait_time = maxf(0.001, secs)
	tm.ignore_time_scale = ignore_time_scale
	tm.timeout.connect(func() -> void:
		tm.queue_free()
		action.call())
	host.add_child(tm)
	tm.start()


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


## A lens-flare cross: two long slivers (horizontal and vertical, `slant` turns them) that flash and fade. The non-round way to say "something burst here".
static func flare(parent: Node, pos: Vector2, col: Color, length: float, secs: float, slant: float = 0.0) -> void:
	for turn: float in [0.0, PI * 0.5]:
		var s := Polygon2D.new()
		s.polygon = poly([-length, 0, 0, -length * 0.045, length, 0, 0, length * 0.045])
		s.color = col; s.material = additive(); s.z_index = 63
		s.scale = Vector2(0.15, 1.0)
		parent.add_child(s)
		s.global_position = pos
		s.rotation = turn + slant
		var tw: Tween = s.create_tween().set_ignore_time_scale(true).set_parallel(true)   # real time: it must not linger through a freeze / slow-motion
		tw.tween_property(s, "scale", Vector2.ONE, secs * 0.3).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
		tw.tween_property(s, "modulate:a", 0.0, secs).set_delay(secs * 0.15)
		tw.chain().tween_callback(s.queue_free)


## A row of flame tongues rising from `pos` (centred on it), `spacing` apart, up to `height` tall, staggered. Used for buffs and surges instead of rings.
static func tongues(parent: Node2D, pos: Vector2, col_a: Color, col_b: Color, count: int, spacing: float, height: float, secs: float, glow: bool = true) -> void:
	for i: int in range(count):
		var t := Polygon2D.new()
		t.polygon = poly([-11, 0, 11, 0, 0, -70])
		t.color = col_a if i % 2 == 0 else col_b
		if glow:
			t.material = additive()
		t.position = pos + Vector2((float(i) - float(count - 1) * 0.5) * spacing, 0.0)
		t.scale = Vector2(1.0, 0.15)
		parent.add_child(t)
		var tw: Tween = t.create_tween().set_parallel(true)
		tw.tween_property(t, "scale", Vector2(1.0, height / 70.0 * (1.0 + 0.2 * float(i % 3))), secs).set_delay(0.03 * float(i)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(t, "modulate:a", 0.0, secs * 0.9).set_delay(secs * 0.7)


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


## The battle's juice controller: `host` itself when it is one, else the scene's BattleJuiceController (null outside a
## battle). Effects drawn by other nodes (KarmaAura's reflect burst) can then ask for a shake too.
static func juice(host: Node) -> Node:
	if host == null or not host.is_inside_tree():
		return null
	if host.has_method("request_shake"):
		return host
	var near: Node = host.get_parent().get_node_or_null("BattleJuiceController")   # beside a fighter, also outside a fight (EntranceStage)
	if near != null: return near
	var sc: Node = host.get_tree().current_scene
	return sc.get_node_or_null("BattleJuiceController") if sc != null else null


static func shake(host: Node, intensity: float, secs: float) -> void:
	var j: Node = juice(host)
	if j != null:
		j.call("request_shake", intensity, secs)


static func hit_stop(host: Node, secs: float, time_scale: float) -> void:
	var j: Node = juice(host)
	if j != null:
		j.call("trigger_hit_stop", secs, time_scale)
