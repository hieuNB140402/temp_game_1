class_name VeyrathGaleFx
extends RefCounted
## The world effects of Vũ Dực Hắc Phong (VeyrathGaleHud plays them on the enemy_passive events; the wind itself is sheets, data/enemies.json).
## Pixel art only: flat colours, hard edges (Line2D without antialiasing, square particles), stepped fades.
##   blind    dark ash thrown over the hero's eyes (Mù Mờ lands)
##   torn     the hero's buff shattered off him: shards in the buff's colour, a cross glint

const K = preload("res://scenes/battle/EnemyFxKit.gd")
const SOOT: Array[Color] = [Color("5a1f6e"), Color("2a1038"), Color("140a1c")]
const PX: float = 6.0   # one art pixel of the hero's rig, the size of every square bit here
const Z: int = 36


## Mù Mờ lands: dark ash thrown over the hero's eyes.
static func blind(host: Node, head: Vector2) -> void:
	var p: CPUParticles2D = _bits(host, 34, 0.7, Vector2(0.0, -40.0), Vector2(-1.0, -0.2), 180.0, 120.0, 340.0, SOOT + [Color(SOOT[2], 0.0)])
	p.damping_min = 380.0
	p.damping_max = 560.0
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(46.0, 26.0)
	K.fire(p, head)
	VfxKit.expire(host, p, 1.2)


## The hero's buff shattered off him: shards in its colour and a violet cross glint.
static func torn(host: Node, chest: Vector2, col: Color) -> void:
	var p: CPUParticles2D = _bits(host, 36, 0.7, Vector2(0.0, 900.0), Vector2.UP, 180.0, 380.0, 760.0, [col.lightened(0.4), col, col.darkened(0.45)], true)
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(40.0, 80.0)
	K.fire(p, chest)
	VfxKit.expire(host, p, 1.2)
	VfxKit.flare(host, chest, Color("d46bff"), 170.0, 0.45, 0.5)


static func _bits(host: Node, amount: int, life: float, grav: Vector2, dir: Vector2, spread: float, vmin: float, vmax: float, cols: Array, initial: bool = false) -> CPUParticles2D:
	var ramp: Array[Color] = []
	for c: Variant in cols: ramp.append(c as Color)
	var e: CPUParticles2D = K.emitter(host, K.pixel(), amount, life, grav, dir, spread, vmin, vmax, PX, PX * 1.5, K.steps(ramp), initial)
	e.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	e.z_as_relative = false
	e.z_index = Z
	return e
