class_name UltimateCut
extends Polygon2D
## As a hero's ultimate begins and he calls its name, a slash is cut across the sky from the left edge of the screen and his painted eyes look out of it, until it closes to a line that flies at the enemy.
## It lies over the stage and the darkness a skill lays on it, behind both fighters and every blow, so nothing waits for it. CombatMechHud owns it.
## Pictures: art_src/hero_pictures/make.py, read with the fight (files) and let go with it.

const DIR: String = "res://assets/sprites/cutin/%s.png"
## What of a picture stands in the middle of the face.
const FACE: Dictionary = {
	"hero_aldric_veyr": Vector2(720, 224),
	"hero_hellfire_samurai": Vector2(720, 270),
	"hero_althea_cineris": Vector2(643, 151),
	"hero_valeria_veyr": Vector2(720, 270),
	"hero_valeria_veyr_dark": Vector2(720, 270),
}
## His two eyes in the picture.
const EYES: Dictionary = {
	"hero_aldric_veyr": [Vector2(693, 204), Vector2(751, 222)],
	"hero_hellfire_samurai": [Vector2(691, 249), Vector2(758, 266)],
	"hero_althea_cineris": [Vector2(625, 137), Vector2(661, 155)],
	"hero_valeria_veyr": [Vector2(689, 253), Vector2(756, 260)],
	"hero_valeria_veyr_dark": [Vector2(689, 256), Vector2(755, 261)],
}
## Units a pixel of the picture takes, what the cut is torn out of (`kind` of the shader), how far the blade is bent, the light of its edge, what flies off it.
const LOOK: Dictionary = {
	"hero_aldric_veyr": [1.42, 0, 30.0, "b9a3d6", "7d6a93"], "hero_hellfire_samurai": [1.72, 1, 34.0, "e8501f", "f08a34"], "hero_althea_cineris": [2.2, 2, 74.0, "c3aef5", "dcd6f4"],
	"hero_valeria_veyr": [1.72, 3, 26.0, "cdb79a", "8f8782"], "hero_valeria_veyr_dark": [1.72, 4, 26.0, "e0263a", "7a1420"],
}
const TILT: float = -0.24        # it rises to the right
const HALF: float = 122.0        # its half width at the eyes on a screen of 1080
const EDGE: float = 125.0        # room for what hangs on its edge
const OVER_HEAD: float = 488.0   # its middle, above the hero's feet
const FACE_X: float = 0.10       # the eyes, right of its middle, in screen widths
const RUN: float = 0.08          # the cut runs across
const OPEN: float = 0.11         # and springs open
const GLINT: float = 0.10        # his eyes light up at once, and slowly go out
const STAY: float = 1.0
const CLOSE: float = 0.09
const GATHER: float = 0.07       # the line draws in to the eyes
const DART: float = 0.12         # and flies at the enemy

var front: float = 0.0: set = _set_front
var wide: float = 0.0: set = _set_wide
var drift: float = 0.0: set = _set_drift
var dart: float = 0.0: set = _set_dart
var _pics: Dictionary = {}       # name -> Texture2D
var _name: String = ""
var _hero: UnitActor
var _mat: ShaderMaterial = ShaderMaterial.new()
var _at: Vector2
var _to: Vector2                 # the enemy, in the slash's own space
var _rays: Array[Line2D] = []
var _tw: Tween
var _clock: Tween                # what goes on inside it meanwhile: the embers, the eyes


## The pictures of a hero: his own, and one for the form he may take.
static func files(hero_id: String) -> Array[String]:
	var out: Array[String] = []
	for n: String in [hero_id, hero_id + "_dark"]:
		if FACE.has(n): out.append(DIR % n)
	return out


static func attach(hero: UnitActor, hero_id: String) -> UltimateCut:
	var c := UltimateCut.new()
	c.name = "UltimateCut"
	c.visible = false
	c._hero = hero
	c._mat.shader = load("res://assets/shaders/cutin_slash.gdshader") as Shader
	c.material = c._mat
	for p: String in files(hero_id):
		if ResourceLoader.exists(p): c._pics[p.get_file().get_basename()] = load(p) as Texture2D
	c._enter.call_deferred()   # the arena is still being built while the HUD attaches it
	return c


func _enter() -> void:
	if not is_instance_valid(_hero) or not _hero.is_inside_tree(): queue_free(); return
	var arena: Node = _hero.get_parent()
	arena.add_child(self)
	var after: Node = arena.get_node_or_null("BattleAtmosphere")   # what a skill darkens the stage with goes between the two (FxLayers._dim)
	arena.move_child(self, after.get_index() + 1 if after != null else _hero.get_index())


func play(hero_id: String, dark: bool) -> void:
	_name = hero_id + "_dark" if dark and _pics.has(hero_id + "_dark") else hero_id
	if not _pics.has(_name) or not is_inside_tree(): return
	_stop()
	_lay()
	front = 0.0; wide = 0.0; drift = 0.0; dart = 0.0; modulate.a = 1.0; visible = true
	for u: StringName in [&"gather", &"glint", &"age"]: _put(0.0, u)
	_tw = create_tween().set_ignore_time_scale(true)   # real time, like the voice; the pause menu stops both
	_tw.tween_property(self, "front", 1.0, RUN)
	_tw.tween_property(self, "wide", 1.0, OPEN).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_tw.parallel().tween_property(self, "drift", 0.75, OPEN + 0.08).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_tw.tween_property(self, "drift", 1.0, STAY)
	_tw.tween_property(self, "wide", 0.0, CLOSE).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	_tw.tween_method(_put.bind(&"gather"), 0.0, 1.0, GATHER).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_tw.tween_callback(_put.bind(0.0, &"front"))
	_tw.tween_property(self, "dart", 1.0, DART * 2.0)
	_tw.tween_callback(_gone)
	_clock = create_tween().set_ignore_time_scale(true)
	_clock.tween_method(_put.bind(&"age"), 0.0, 3.0, 3.0)
	_clock.parallel().tween_method(_put.bind(&"glint"), 0.0, 1.0, GLINT).set_delay(RUN + OPEN + 0.10).set_trans(Tween.TRANS_SINE)
	_clock.parallel().tween_method(_put.bind(&"glint"), 1.0, 0.0, 0.55).set_delay(RUN + OPEN + 0.10 + GLINT).set_trans(Tween.TRANS_SINE)


func _put(v: float, what: StringName) -> void: _mat.set_shader_parameter(what, v)


func _stop() -> void:
	for t: Tween in [_tw, _clock]:
		if t != null: t.kill()


func _gone() -> void:
	_stop()
	visible = false


## The fight has moved on: it closes at once.
func leave() -> void:
	if not visible: return
	_stop()
	_tw = create_tween().set_ignore_time_scale(true)
	_tw.tween_property(self, "modulate:a", 0.0, 0.1)
	_tw.tween_callback(_gone)


## From the left edge of the screen nearly to the right one, over the hero's head.
func _lay() -> void:
	var view: Rect2 = get_canvas_transform().affine_inverse() * get_viewport_rect()
	var k: float = clampf(view.size.x / 1080.0, 0.8, 1.1)   # a tablet has no more room under the HP bars
	var half := Vector2(view.size.x * 0.53 / cos(TILT), HALF * k)
	var look: Array = LOOK[_name] as Array
	var bow: float = float(look[2]) * k
	var tex: Vector2 = (_pics[_name] as Texture2D).get_size()
	position = Vector2(view.position.x + view.size.x * 0.46, _hero._home_pos.y - OVER_HEAD)
	rotation = TILT
	var r := Rect2(-half.x, -half.y - EDGE - bow, half.x * 2.0, (half.y + EDGE + bow) * 2.0)
	polygon = PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])
	var x: float = view.size.x * FACE_X
	_at = Vector2(x, -bow * (0.5 - pow(x / half.x, 2.0)))   # on the bent middle of the blade
	var foe: UnitActor = _hero.get_parent().get_node_or_null("EnemyActor") as UnitActor
	_to = transform.affine_inverse() * (foe._home_pos + Vector2(0.0, -120.0)) if foe != null else _at
	var rim := Color(str(look[3]))
	var values: Dictionary = {&"pic": _pics[_name], &"pic_size": tex, &"face": FACE[_name], &"eye_a": (EYES[_name] as Array)[0], &"eye_b": (EYES[_name] as Array)[1],
		&"scale": zoom(tex, FACE[_name] as Vector2, float(look[0]) * k, half.x, _at.x), &"kind": int(look[1]), &"bow": bow, &"rim": rim, &"dust": Color(str(look[4])),
		&"half_size": half, &"turn": Vector2(cos(TILT), sin(TILT))}
	for u: StringName in values: _mat.set_shader_parameter(u, values[u])
	if _rays.is_empty(): _make_rays()
	_rays[0].default_color = Color(rim, 0.55)
	_rays[1].default_color = rim.lerp(Color(1.0, 0.98, 0.95), 0.75)


## The dart it closes into: a glow and a core, thin behind and full in front.
func _make_rays() -> void:
	var c := Curve.new()
	c.add_point(Vector2(0.0, 0.0)); c.add_point(Vector2(0.8, 1.0)); c.add_point(Vector2(1.0, 0.1))
	for w: float in [34.0, 13.0]:
		var l := Line2D.new()
		l.width = w; l.width_curve = c
		add_child(l)
		_rays.append(l)


## 0 to 0.5 its point flies from the eyes to the enemy, to 1 its tail follows.
func _set_dart(v: float) -> void:
	dart = v
	var head: Vector2 = _at.lerp(_to, pow(clampf(v * 2.0, 0.0, 1.0), 1.6))
	var tail: Vector2 = _at.lerp(_to, pow(clampf(v * 2.0 - 0.85, 0.0, 1.15) / 1.15, 1.4))
	for l: Line2D in _rays:
		l.visible = v > 0.0 and v < 1.0 and head.distance_to(tail) > 4.0
		l.points = PackedVector2Array([tail, tail.lerp(head, 0.3), tail.lerp(head, 0.6), tail.lerp(head, 0.8), head])


## A pixel's size, larger on a very wide screen if the picture would end inside the slash.
static func zoom(tex: Vector2, face: Vector2, want: float, half: float, at: float) -> float:
	return maxf(want, maxf((half + at) / face.x, (half * 0.95 - at) / (tex.x - face.x)))


func _set_front(v: float) -> void: front = v; _mat.set_shader_parameter(&"front", v)
func _set_wide(v: float) -> void: wide = v; _mat.set_shader_parameter(&"open", v)


## The face slides in from behind and then only drifts.
func _set_drift(v: float) -> void: drift = v; _mat.set_shader_parameter(&"face_at", _at + Vector2(-110.0 * (1.0 - v), 0.0))
