class_name EnemyFxKit
extends RefCounted
## Builders shared by EnemyRigFx and EnemyRigBursts: square-pixel particle emitters, gradients, curves and lines. Everything is placed in the
## rig's own space (the SubViewport's canvas), so it takes the pixel look of the rig.

const DARK: Color = Color("231f20")
const BLOOD: Color = Color("6b1d26")
const BONE: Color = Color("e2cfa6")
const SAND: Color = Color("9e825e")
const EARTH: Color = Color("59453b")
const EMBER: Color = Color("e0552e")
const HOT: Color = Color(1.0, 0.85, 0.55)


static func place(n: CanvasItem, z: int) -> void:
	n.z_as_relative = false
	n.z_index = z


## A w x h white texture: 1 x 1 for pixel chips and sparks, wide and 1 high for streaks that stay level (wind, dust blown along the floor).
static func pixel(w: int = 1, h: int = 1) -> ImageTexture:
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	return ImageTexture.create_from_image(img)


static func line(parent: Node, width: float, col: Color, z: int) -> Line2D:
	var l := Line2D.new()
	l.top_level = true
	l.width = width
	l.default_color = col
	l.joint_mode = Line2D.LINE_JOINT_SHARP
	l.antialiased = false
	place(l, z)
	parent.add_child(l)
	return l


## A one-shot burst (restart it with fire): `initial` gives each particle one colour of `ramp` for life (stone chips), else the ramp runs over its life.
static func emitter(parent: Node, tex: Texture2D, amount: int, life: float, grav: Vector2, dir: Vector2, spread: float, vmin: float, vmax: float,
		smin: float, smax: float, ramp: Gradient, initial: bool = false) -> CPUParticles2D:
	var e := CPUParticles2D.new()
	e.texture = tex
	e.local_coords = false
	e.emitting = false
	e.one_shot = true
	e.explosiveness = 0.92
	e.amount = amount
	e.lifetime = life
	e.gravity = grav
	e.direction = dir.normalized()
	e.spread = spread
	e.initial_velocity_min = vmin
	e.initial_velocity_max = vmax
	e.scale_amount_min = smin
	e.scale_amount_max = smax
	if initial:
		e.color_initial_ramp = ramp
		e.color_ramp = fade([Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)])
	else:
		e.color_ramp = ramp
	place(e, 24)
	parent.add_child(e)
	return e


## The same emitter as a steady stream while `emitting` is on (sparks off a dragged blade, dust under running feet).
static func stream(e: CPUParticles2D) -> CPUParticles2D:
	e.one_shot = false
	e.explosiveness = 0.0
	return e


static func fire(e: CPUParticles2D, at: Vector2) -> void:
	e.global_position = at
	e.restart()


static func steps(cols: Array[Color]) -> Gradient:
	var g: Gradient = fade(cols)
	g.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	return g


static func fade(cols: Array[Color]) -> Gradient:
	var g := Gradient.new()
	var offs := PackedFloat32Array()
	for i: int in range(cols.size()):
		offs.append(float(i) / float(cols.size() - 1))
	g.offsets = offs
	g.colors = PackedColorArray(cols)
	return g


static func curve(a: float, b: float) -> Curve:
	var c := Curve.new()
	c.max_value = maxf(a, b)
	c.add_point(Vector2(0.0, a))
	c.add_point(Vector2(1.0, b))
	return c


static func v2(a: Variant) -> Vector2:
	var arr: Array = a as Array
	return Vector2(float(arr[0]), float(arr[1]))


static func shake(node: Node, amount: float, sec: float, stop: float = 0.0) -> void:
	var bus: Node = node.get_tree().root.get_node_or_null("EventBus")
	if bus == null: return
	bus.emit_signal("camera_shake_requested", amount, sec)
	if stop > 0.0: bus.emit_signal("hit_stop_requested", stop, 0.05)
