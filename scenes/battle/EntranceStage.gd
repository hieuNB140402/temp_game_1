class_name EntranceStage
extends TextureRect
## A place outside a fight where a hero makes his entrance (UnitEntrance), larger than in a fight: an arena of its own with a background, lamps, the
## hero and a camera that shakes. It is a picture of its own (SubViewport) laid out in the units of a fight, so the layers and paths of the entrance fit
## as they are, and drawn at the size of the screen, so its pixels stay sharp.

const ZOOM: float = 1.6
const FLOOR: float = 955.0   # where the fighters stand on the backgrounds
const ART: Vector2 = Vector2(1080.0, 1920.0)
const DARK: float = 0.14
const NEAR: float = 1.3       # the camera goes this much closer once he stands; what lies far behind him grows less, so the moon stays in view
const FAR: float = 1.05


class Juice:
	extends Node
	## What the layers of an entrance ask of the fight's BattleJuiceController.
	var camera: Camera2D
	var _px: float = 0.0
	var _fall: float = 0.0

	func request_shake(px: float, secs: float) -> void:
		_px = maxf(_px, px); _fall = _px / maxf(secs, 0.01)

	func trigger_hit_stop(_secs: float, _speed: float) -> void: pass

	func _process(delta: float) -> void:
		camera.offset = Vector2(randf_range(-_px, _px), randf_range(-_px, _px)) if _px > 0.05 else Vector2.ZERO
		_px = maxf(0.0, _px - _fall * delta)


var hero: UnitActor
var _view: SubViewport
var _world: Node2D
var _bg: TextureRect
var _lamps: BattleAtmosphere
var _camera: Camera2D
var _light: Tween
var _near: float = 1.0: set = _set_near
var _feet: Vector2
var _mid: Vector2


## Once it is in the tree.
func setup(hero_id: String, place: String) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_view = SubViewport.new()
	_view.size_2d_override_stretch = true
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_view)
	_world = Node2D.new()
	_view.add_child(_world)
	_bg = TextureRect.new()
	_bg.name = "BgTexture"
	_bg.texture = load(BattleBackdrop.DIR + place + ".png") as Texture2D
	_bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bg.set_meta(&"place", place)
	_bg.modulate = Color(DARK, DARK, DARK)
	_world.add_child(_bg)
	_lamps = BattleAtmosphere.new()
	_lamps.name = "BattleAtmosphere"
	_lamps.modulate.a = 0.0
	_world.add_child(_lamps)
	_camera = Camera2D.new()
	_world.add_child(_camera)
	hero = (load("res://scenes/battle/UnitActor.tscn") as PackedScene).instantiate() as UnitActor
	_world.add_child(hero)
	var juice := Juice.new()
	juice.name = "BattleJuiceController"
	juice.camera = _camera
	_world.add_child(juice)
	hero.setup_unit(hero_id, true)
	hero.visual_root.modulate.a = 0.0
	texture = _view.get_texture()


## `ground`: how far down the hero stands, in px of this control.
func lay(area: Vector2, ground: float) -> void:
	size = area
	var field: Vector2 = area / ZOOM
	_view.size = Vector2i(area)
	_view.size_2d_override = Vector2i(field)
	var feet: float = ground / ZOOM
	var k: float = maxf(maxf(1.0, feet / (FLOOR - 24.0)), (field.x + 60.0) / ART.x)   # the picture reaches over the edges, also in a shake
	_bg.size = ART * k
	_bg.position = Vector2((field.x - _bg.size.x) * 0.5, feet - FLOOR * k)
	BattleBackdrop.place_lamps(_world)
	_feet = Vector2(field.x * 0.5, feet)
	_mid = field * 0.5
	_near = _near
	if UnitEntrance.of(hero) == null: hero.set_home_position(Vector2(field.x * 0.5, feet))


## The hero comes in and the light with him; true while his rig has such an entrance.
func come() -> bool:
	light(1.0, hero.rig_view().rig.duration(UnitEntrance.CLIP) if hero.rig_view().rig.has_anim(UnitEntrance.CLIP) else 0.6)
	if UnitEntrance.come(hero): return true
	stand()
	return false


## Firelight on the place while it is still dark.
func glow(col: Color, much: float) -> void:
	_bg.modulate = Color(DARK + col.r * much, DARK + col.g * much, DARK + col.b * much)


## The camera draws near, his feet stay where they are on the screen.
func close_in(secs: float) -> void: create_tween().tween_property(self, "_near", NEAR, secs).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)


func _set_near(v: float) -> void:
	_near = v
	if _camera == null: return
	_camera.zoom = Vector2(v, v)
	_camera.position = _feet + (_mid - _feet) / v
	var k: float = lerpf(1.0, FAR, (v - 1.0) / (NEAR - 1.0)) / v
	_bg.pivot_offset = _feet - _bg.position
	_bg.scale = Vector2(k, k)
	_lamps.scale = _bg.scale
	_lamps.position = _feet * (1.0 - k)


func busy() -> bool: return UnitEntrance.of(hero) != null


## He stands there at once.
func stand() -> void:
	if busy():
		UnitEntrance.of(hero).finish()
		for c: Node in _world.get_children() + _world.get_node("BattleJuiceController").get_children():   # a dark or a shake that came as a layer (Althea)
			if c is Polygon2D or c is Timer: c.queue_free()
	hero.visual_root.modulate.a = 1.0
	light(1.0, 0.2)


func light(to: float, secs: float) -> void:
	if _light != null: _light.kill()
	_light = create_tween().set_parallel(true)
	_light.tween_property(_bg, "modulate", Color(to, to, to), secs).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_light.tween_property(_lamps, "modulate:a", 1.0, secs)
