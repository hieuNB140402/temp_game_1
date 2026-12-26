class_name VaelorRoarFx
extends Node2D
## The pieces of Vaelor's Gầm Thét Long Tộc in the battle world (VaelorRoarHud places them). Pixel art, hard edges, no blur:
##   ring(world, rig, sheet, hero chest, opts)   a bowed wall of air, dust and stones in two sheets, <sheet>_front (over the hero) and
##        <sheet>_back (drawn behind the "behind" node: he stands in the middle of it), with the furrow of dust it tears along the
##        floor under it (roar_wake, on the height "floor"). art_src/enemy_vaelor/fx/pull.py. It is born on the mouth and swells there ("grow" s,
##        stage 0 popping from half size: the launch), flies to the hero's chest over "travel" s (stages 1..4 of the sheet, it meets him at the hit).
##        Then it waits on him, creeping on, for the defence: burst() (the ring landed) breaks it up on him (stages 5..7); miss() (dodged)
##        lets it run on "past" px through where he stood as it breaks up. Neither within WAIT s: it breaks up anyway.
##   rune(world, rig, point, sec)   the chest rune blazes: a pixel diamond of ember light on that rig point, flickering, swelling on pulse().
##   glitch(hero, sec)   a ring that lands: the hero's rig view is drawn through a band-shift shader for `sec`: rows of whole art pixels
##        shifted left or right, a white frame first, red and violet fringes where the bands tear (the kit's Sonic Glitch, made hard-edged).

enum Kind { RING, RUNE }

const EMBER: Color = Color("ff6a2a")
const RED: Color = Color("ff3b2a")
const CORE: Color = Color("ffd0a0")
const DEEP: Color = Color("6a1410")
const WAKE: String = "res://assets/sprites/vfx/enemy_vaelor/roar_wake"
const PX: float = 3.31   # Vaelor's art pixel on screen (4 rig px x display 0.8271): the rune
const FX_PX: float = 4.96   # the hero's: his effects
const WAIT: float = 0.34   # a ring waits this long on the hero for the defence (it resolves up to a dodge window after the impact)
const CREEP: float = 26.0  # how far it creeps on while it waits (px)
const GLITCH: String = """shader_type canvas_item;
uniform float glitch = 0.0;
uniform float seed = 0.0;
uniform float cell = 6.0;
uniform float flash = 0.0;
uniform vec4 fringe_a : source_color = vec4(1.0, 0.23, 0.16, 1.0);
uniform vec4 fringe_b : source_color = vec4(0.78, 0.29, 1.0, 1.0);
float h(float n) { return fract(sin(n * 12.9898 + seed * 78.233) * 43758.5453); }
void fragment() {
	vec2 px = TEXTURE_PIXEL_SIZE * cell;
	float band = floor(UV.y / px.y / 3.0);
	float r = h(band);
	float shift = r < 0.4 ? 0.0 : floor((r - 0.4) / 0.6 * 7.0) - 3.0;
	shift = sign(shift) * floor(abs(shift) * glitch + 0.5);
	vec2 uv = vec2(UV.x + shift * px.x, UV.y);
	vec4 base = texture(TEXTURE, uv);
	vec4 o = vec4(mix(base.rgb, vec3(1.0, 0.96, 0.9), flash), step(0.5, base.a));
	if (o.a < 0.5 && glitch > 0.0 && abs(shift) > 0.5) {
		float right = step(0.5, texture(TEXTURE, uv + vec2(2.0 * px.x, 0.0)).a);
		float left = step(0.5, texture(TEXTURE, uv - vec2(2.0 * px.x, 0.0)).a);
		if (right > 0.5) o = vec4(fringe_a.rgb, 1.0);
		else if (left > 0.5) o = vec4(fringe_b.rgb, 1.0);
	}
	COLOR = o;
}
"""

static var _shader: Shader = null

var kind: Kind = Kind.RING
var life: float = 1.0
var _t: float = 0.0
var _rig: RigView
var _point: String = "mouth"
# ring
var _parts: Array[AnimatedSprite2D] = []   # its far limb and its near one
var _wake: AnimatedSprite2D
var _behind: Node
var _floor: float = 0.0
var _grow: float = 0.12
var _travel: float = 0.4
var _after: float = 0.24
var _end: float = -1.0       # when the break-up began (-1: not yet)
var _missed: bool = false
var _end_at: Vector2
var _px: float = 4.2
var _from: Vector2
var _to: Vector2
var _past: float = 90.0
# rune
var _swell: float = 0.0


static func ring(world: Node, rig: RigView, sheet: String, chest: Vector2, opts: Dictionary) -> VaelorRoarFx:
	if rig == null or not FxFlip.available(sheet + "_front"): return null
	var n := _make(world, Kind.RING, 36)
	n._rig = rig
	n._point = str(opts.get("from", "mouth"))
	n._grow = maxf(0.02, float(opts.get("grow", 0.12)))
	n._travel = maxf(0.05, float(opts.get("travel", 0.4)))
	n._px = float(opts.get("px", 4.2))
	n._past = float(opts.get("past", 90.0))
	n._to = chest
	n.life = n._grow + n._travel + WAIT + n._after + 0.1
	n._behind = opts.get("behind") as Node
	n._floor = float(opts.get("floor", chest.y + 190.0))
	n._from = rig.point_world(n._point)
	n.global_position = n._from
	n._parts = [FxFlip.play(world, sheet + "_back", n._from, {"px": n._px, "z": 0, "behind": n._behind}),
			FxFlip.play(world, sheet + "_front", n._from, {"px": n._px, "z": 36})]
	for p: AnimatedSprite2D in n._parts: p.pause()   # its stage follows its way (_place), not the clock
	n.tree_exiting.connect(n._drop)
	n._place()
	return n


static func rune(world: Node, rig: RigView, point: String, sec: float) -> VaelorRoarFx:
	if rig == null: return null
	var n := _make(world, Kind.RUNE, 37)
	n._rig = rig
	n._point = point
	n.life = sec
	n.global_position = rig.point_world(point)
	return n


static func glitch(host: Node, hero: UnitActor, sec: float) -> void:
	var rv: RigView = hero.rig_view()
	if rv == null or rv.view == null: return
	if _shader == null:
		_shader = Shader.new()
		_shader.code = GLITCH
	var old: Material = hero.anim_sprite.material   # the hero's own look (the rig view shares it)
	var mat := ShaderMaterial.new()
	mat.shader = _shader
	mat.set_shader_parameter("cell", float(rv.rig.meta.get("grid", 6)))   # the rig is drawn at rig px in its viewport: one art px = grid texels
	mat.set_shader_parameter("glitch", 1.0)
	mat.set_shader_parameter("flash", 1.0)
	mat.set_shader_parameter("seed", randf() * 100.0)
	rv.view.material = mat
	var steps: int = maxi(2, int(sec / 0.05))
	for i: int in range(1, steps):   # a new tear every 50 ms (hard steps, no smooth motion), weaker toward the end
		VfxKit.later(host, 0.05 * float(i), func() -> void:
			mat.set_shader_parameter("flash", 0.0)
			mat.set_shader_parameter("seed", randf() * 100.0)
			mat.set_shader_parameter("glitch", 1.0 if i < steps - 2 else 0.5))
	VfxKit.later(host, sec, func() -> void:
		if is_instance_valid(rv) and rv.view.material == mat: rv.view.material = old)   # unless the hero's look changed meanwhile


static func _make(world: Node, k: Kind, z: int) -> VaelorRoarFx:
	var n := VaelorRoarFx.new()
	n.kind = k
	n.z_index = z
	n.z_as_relative = false
	n.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world.add_child(n)
	return n


func _drop() -> void:
	for p: Variant in _parts:
		if is_instance_valid(p): (p as Node).queue_free()


func pulse() -> void:
	_swell = 1.0


## The ring landed: it breaks up on the hero now (or as it reaches him).
func burst() -> void:
	if _end < 0.0 and _t >= _grow + _travel: _begin_end(false)


## The ring was dodged: it runs on through where he stood.
func miss() -> void:
	_missed = true
	if _end < 0.0 and _t >= _grow + _travel: _begin_end(true)


func _begin_end(missed: bool) -> void:
	_missed = missed
	_end = _t
	_end_at = global_position


func _process(delta: float) -> void:
	_t += delta
	if _t >= life:
		queue_free()
		return
	if kind == Kind.RING: _place()
	elif is_instance_valid(_rig):
		global_position = _rig.point_world(_point)
		_swell = maxf(0.0, _swell - delta * 3.0)
		queue_redraw()


## The ring: swelling on the mouth, flying, waiting on the hero, then breaking up (on him, or running on through).
func _place() -> void:
	if _parts.is_empty(): return
	var fi: float = 0.0   # the stage of the sheet, 0..8 (8 stages, any number of frames in each)
	var s: float = _px
	var a: float = 1.0
	var arrive: float = _grow + _travel
	var dir: Vector2 = (_to - _from).normalized()
	if _t < _grow:
		if is_instance_valid(_rig): _from = _rig.point_world(_point)
		global_position = _from
		s = _px * (0.5 + 0.5 * _t / _grow)
		fi = _t / _grow
	elif _t < arrive:
		var v: float = (_t - _grow) / _travel
		global_position = _from.lerp(_to, v)
		if _wake == null: _wake = FxFlip.play(get_parent(), WAKE, Vector2(global_position.x, _floor), {"px": FX_PX, "z": 0, "behind": _behind})
		fi = 1.0 + v * 3.6
	elif _end < 0.0:
		if _missed or _t >= arrive + WAIT:
			_begin_end(_missed)
		else:
			global_position = _to + dir * CREEP * (_t - arrive) / WAIT
			fi = 4.6 + 0.35 * sin((_t - arrive) * 30.0)   # it trembles on him
	if _end >= 0.0:
		var w: float = clampf((_t - _end) / _after, 0.0, 1.0)
		var run: float = _past if _missed else CREEP * 0.6
		global_position = _end_at + dir * run * (1.0 - (1.0 - w) * (1.0 - w))
		fi = 5.0 + w * 3.0
		a = 1.0 - maxf(0.0, w - 0.6) / 0.4
		if w >= 1.0:
			queue_free()
			return
	for p: AnimatedSprite2D in _parts:
		var count: int = p.sprite_frames.get_frame_count("default")
		p.frame = clampi(int(fi * float(count) / 8.0), 0, count - 1)
		p.global_position = global_position
		p.scale = Vector2(s, s)
		p.modulate.a = a
	if is_instance_valid(_wake): _wake.global_position.x = global_position.x


func _block(p: Vector2, s: float, c: Color) -> void:
	draw_rect(Rect2((p / PX).floor() * PX, Vector2(s, s) * PX), c)


## The rune: a diamond of ember light, a hot core, a dark-red rim; it flickers and swells on each roar.
func _draw() -> void:
	if kind != Kind.RUNE: return
	var u: float = clampf(_t / 0.25, 0.0, 1.0) * clampf((life - _t) / 0.2, 0.0, 1.0)
	if u <= 0.0: return
	var r: int = 2 + int(2.0 * absf(sin(_t * 19.0)) * u) + int(round(3.0 * _swell))
	var o: Vector2 = -global_position.posmod(PX)   # on the screen's pixel grid
	for y: int in range(-r - 1, r + 2):
		for x: int in range(-r - 1, r + 2):
			var d: int = absi(x) + absi(y)
			if d > r + 1: continue
			var c: Color = CORE if d <= 1 else (EMBER if d <= r - 1 else (RED if d <= r else DEEP))
			if d == r + 1 and (x + y + int(_t * 30.0)) % 2 == 0: continue   # the rim crackles
			_block(o + Vector2(float(x), float(y)) * PX, 1.0, Color(c, u if d > 1 else 1.0))
