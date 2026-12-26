class_name CutsceneStage
extends TextureRect
## The place a cutscene plays in (Cutscene): a picture of its own (SubViewport) in the units of a fight, with a background, the game's own fighters and
## effects, a sky, ash in the air and a camera. Everything that changes slowly is a number in `num`, which the cues of the scene move:
##   zoom, look (what x the camera looks at), feet (how far down the screen they stand), light (0 to 1), night (0 day, 1 the dead sun), cover (how much of the sun is gone), crown (its fire), ash,
##   fall (1 the ash falls, 0 it hangs still), dawn (0 to 1: the day that runs out from the sun, scenes with `morning`), moon (a pale one by day), glow (warm light on the men),
##   doors, bar, inside, seen, climb (the gate; climb: the morning goes up the wood), <prop>.x, <prop>.a, and for each fighter <name>.x, <name>.a (seen), <name>.grey (ash on him).

const ART: Vector2 = Vector2(1080.0, 1920.0)
const FLOOR: float = 955.0      # where the fighters stand on the backgrounds
const PX: float = 4.963
const NIGHT: Color = Color(0.36, 0.27, 0.4)
const MEN_NIGHT: Color = Color(0.7, 0.6, 0.76)
const MEN_DAY: Color = Color(1.12, 1.03, 0.9)
const DAY: Shader = preload("res://assets/shaders/dawn_light.gdshader")
const DAY_SUN: String = "res://assets/sprites/vfx/ending/soft_sun"
const PROPS: String = "res://assets/sprites/tutorial/%s.png"

var num: Dictionary = {}
var men: Dictionary = {}        # name -> UnitActor
var _dyes: Dictionary = {}      # name -> the colour he is kept in
var _sun_y: float = 0.0         # as the scene says; on a short wide screen it hangs lower
var _day: Color = Color.WHITE
var sky: CutsceneSky
var gate: CutsceneGate
var _view: SubViewport
var _world: Node2D
var _bg: TextureRect
var _front: Node2D
var _camera: Camera2D
var _juice: EntranceStage.Juice
var _holds: Dictionary = {}     # name -> the second of his clip he stays at
var _sheets: Dictionary = {}    # id -> [sprite, the frame it waits at]
var _props: Dictionary = {}     # name -> Sprite2D
var _dawn: ColorRect            # the day over the ground, as in the end of the fight (KingDawn)
var _sun: AnimatedSprite2D
var _sun_at: Vector2
var _moon: Sprite2D
var _t: float = 0.0


func setup(scene: Dictionary) -> void:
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
	_bg.texture = load(BattleBackdrop.DIR + str(scene["place"]) + ".png") as Texture2D
	_bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bg.size = ART
	_day = Color(str(scene.get("day", "ffffff"))) * float(scene.get("bright", 1.0))
	_world.add_child(_bg)
	sky = CutsceneSky.new()
	sky.sun_at = Vector2(float((scene.get("sun", [0, 0]) as Array)[0]), float((scene.get("sun", [0, 0]) as Array)[1]))
	_sun_y = sky.sun_at.y
	_world.add_child(sky)
	if scene.has("gate"):
		gate = CutsceneGate.new()
		gate.position = Vector2(float(scene["gate"]), FLOOR)
		_world.add_child(gate)
	if scene.has("morning"): _morning(scene["morning"] as Array, scene.get("moon", []) as Array)
	for d: Variant in scene.get("props", []) as Array: _prop(d as Dictionary)
	for m: Variant in scene.get("men", []) as Array: _man(m as Dictionary)
	_front = Node2D.new()
	_world.add_child(_front)
	_front.add_child(sky.air)
	_camera = Camera2D.new()
	_world.add_child(_camera)
	_juice = EntranceStage.Juice.new()
	_juice.camera = _camera
	_world.add_child(_juice)
	num.merge({"zoom": 1.25, "look": 540.0, "feet": 0.62, "light": 0.0, "night": 0.0, "cover": 0.0, "crown": 0.0, "ash": 0.0, "doors": 0.0, "bar": 0.0, "inside": 0.0, "seen": 0.0,
		"fall": 1.0, "dawn": 0.0, "climb": 0.0, "moon": 0.0, "glow": 0.0})
	num.merge(scene.get("start", {}) as Dictionary, true)
	texture = _view.get_texture()


## The sun at `at`, behind it the sky, before it the light it throws over everything but the fighters.
func _morning(at: Array, moon: Array) -> void:
	var here := Vector2(float(at[0]), float(at[1]))
	if not moon.is_empty():
		_moon = Sprite2D.new()
		_moon.texture = load(PROPS % "day_moon") as Texture2D
		_moon.position = Vector2(float(moon[0]), float(moon[1])); _moon.scale = Vector2(4.0, 4.0)
		_world.add_child(_moon)
	_sun_at = here
	_sun = FxFlip.play(_world, DAY_SUN, here, {"px": PX, "z": 0, "loop": true})
	_dawn = ColorRect.new()
	_dawn.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dawn.size = ART
	var m := ShaderMaterial.new()
	m.shader = DAY
	m.set_shader_parameter("cells", ART / PX); m.set_shader_parameter("sun", here / PX)
	_dawn.material = m
	_world.add_child(_dawn)


## {"name", "x", "down"}: a thing of assets/sprites/tutorial, its foot 8 px over the lower edge of its picture.
func _prop(d: Dictionary) -> void:
	var s := Sprite2D.new()
	s.texture = load(PROPS % str(d["name"])) as Texture2D
	s.scale = Vector2(4.0, 4.0)
	s.offset = Vector2(0.0, -float(s.texture.get_height()) * 0.5 + 8.0)
	s.position = Vector2(float(d["x"]), FLOOR + float(d.get("down", 0.0)))
	_world.add_child(s)
	_props[str(d["name"])] = s
	num[str(d["name"]) + ".x"] = float(d["x"]); num[str(d["name"]) + ".a"] = 1.0


func place(id: String) -> void: _bg.texture = load(BattleBackdrop.DIR + id + ".png") as Texture2D


## {"name", "unit", "x", "down": px nearer than the others, "back": he stands behind}
func _man(m: Dictionary) -> void:
	var u: UnitActor = (load("res://scenes/battle/UnitActor.tscn") as PackedScene).instantiate() as UnitActor
	_world.add_child(u)
	u.setup_unit(str(m["unit"]), true)
	u.set_home_position(Vector2(float(m["x"]), FLOOR + float(m.get("down", 0.0))))
	men[str(m["name"])] = u; _dyes[str(m["name"])] = Color(str(m.get("dye", "ffffff")))
	num[str(m["name"]) + ".x"] = float(m["x"]); num[str(m["name"]) + ".a"] = float(m.get("a", 1.0)); num[str(m["name"]) + ".grey"] = 0.0
	if u.rig_view() != null: u.rig_view().rig.seek("idle", 0.0); u.rig_view().rig.play("idle"); u.rig_view().rig.time = float(m.get("beat", 0.0))


## A clip of one of them, without the fight's own layers and sounds; `stay`: the second of it he stays at. `now`: he is there already.
func clip(who: String, name_: String, speed: float, stay: float, now: bool) -> void:
	var rig: CutoutRig = (men[who] as UnitActor).rig_view().rig
	_holds.erase(who)
	rig.hold = ""
	if name_ == "idle": rig.play("idle", 0.3); return
	if now and stay < 0.0 and rig.duration(name_) > 0.0 and name_ != "defeated": rig.play("idle"); return
	rig.play_held(name_, speed)
	if stay >= 0.0: _holds[who] = stay
	if now:
		rig.playing = false; rig.time = stay if stay >= 0.0 else rig.duration(name_); rig.evaluate(rig.time)


## A sheet of effects at x, `down` px under the floor line. `wait`: the frame it stops at until go(id).
func sheet(c: Dictionary, now: bool) -> void:
	var wait: int = int(c.get("wait", -1))
	if now and wait < 0: return
	var host: Node = _front if bool(c.get("front", false)) else _world
	var o: Dictionary = {"px": PX, "z": 0, "speed": float(c.get("speed", 1.0)), "flip_x": bool(c.get("flip", false))}
	if host == _world and not men.is_empty() and not bool(c.get("near", false)): o["behind"] = men[str(c["behind"])] if c.has("behind") else men.values()[0]
	var s: AnimatedSprite2D = FxFlip.play(host, "res://assets/sprites/vfx/" + str(c["fx"]), Vector2(float(c["x"]), FLOOR + float(c.get("down", 0.0))), o)
	if s == null: return
	if c.has("dye"): s.modulate = Color(str(c["dye"]))
	if wait >= 0:
		_sheets[str(c["id"])] = [s, wait]
		if now: s.frame = wait


func go(id: String, now: bool) -> void:
	var s: AnimatedSprite2D = (_sheets.get(id, [null]) as Array)[0] as AnimatedSprite2D
	_sheets.erase(id)
	if not is_instance_valid(s): return
	if now: s.queue_free()
	else: s.play()


func shake(px: float, secs: float) -> void: _juice.request_shake(px, secs)
## Lightning on the shield of one of them, or on the ground at [x, px below the floor line].
func bolt(at: Variant, size_: float, secs: float) -> void:
	sky.strike(Vector2(float(num[str(at) + ".x"]) + 62.0, FLOOR - 235.0) if at is String else Vector2(float((at as Array)[0]), FLOOR + float((at as Array)[1])), size_, secs)


## A clip that was held goes on.
func on(who: String) -> void: _holds.erase(who); (men[who] as UnitActor).rig_view().rig.playing = true


func _process(delta: float) -> void:
	_t += delta
	for who: String in _holds.keys():
		var rig: CutoutRig = (men[who] as UnitActor).rig_view().rig
		if rig.time >= float(_holds[who]): rig.playing = false; rig.time = float(_holds[who]); _holds.erase(who)
	for id: String in _sheets:
		var s: AnimatedSprite2D = (_sheets[id] as Array)[0] as AnimatedSprite2D
		if is_instance_valid(s) and s.is_playing() and s.frame >= int((_sheets[id] as Array)[1]): s.pause()
	_show()


func _show() -> void:
	size = (get_parent() as Control).size
	var lit: float = float(num["light"])
	var dark: float = float(num["night"])
	_bg.modulate = _day.lerp(NIGHT, dark) * Color(lit, lit, lit)
	for who: String in men:
		var u: UnitActor = men[who] as UnitActor
		u.position.x = float(num[who + ".x"])
		var col: Color = ((_dyes[who] as Color) * Color.WHITE.lerp(MEN_NIGHT, dark)).lerp(Color(0.4, 0.38, 0.44), float(num[who + ".grey"])) * Color.WHITE.lerp(MEN_DAY, float(num["glow"]))
		if float(num["inside"]) > 0.0: col = Color(0.09, 0.09, 0.12)      # against the light
		u.modulate = Color(col.r * lit, col.g * lit, col.b * lit, float(num[who + ".a"]))
	for p: String in _props:
		(_props[p] as Sprite2D).position.x = float(num[p + ".x"])
		(_props[p] as Sprite2D).modulate = Color(_bg.modulate, float(num[p + ".a"]))
	if _dawn != null:
		var day: ShaderMaterial = _dawn.material as ShaderMaterial
		day.set_shader_parameter("t", _t); day.set_shader_parameter("level", float(num["dawn"]) * lit)
		_sun.modulate = Color(lit, lit, lit, smoothstep(0.1, 0.7, float(num["dawn"])))     # it comes through the cloud, its light before it
	if _moon != null: _moon.modulate = Color(lit, lit, lit, float(num["moon"]))
	sky.show_as(num)
	if gate != null: gate.show_as(num)
	var z: float = maxf(float(num["zoom"]) * size.x / ART.x, maxf(size.x / (ART.x - 24.0), size.y / (ART.y - 24.0)))
	z = maxf(z, float(num["zoom"]) * minf(1.0, size.y / ART.y))
	var field: Vector2 = size / z
	if _view.size != Vector2i(size): _view.size = Vector2i(size)
	_view.size_2d_override = Vector2i(size)
	_camera.zoom = Vector2(z, z)
	_camera.position = Vector2(clampf(float(num["look"]), field.x * 0.5 + 8.0, ART.x - field.x * 0.5 - 8.0),
		clampf(FLOOR + (0.5 - float(num["feet"])) * field.y, field.y * 0.5 + 8.0, ART.y - field.y * 0.5 - 8.0))
	if _dawn != null:      # whole under the black edge on every screen
		_sun.position.y = maxf(_sun_at.y, _camera.position.y - field.y * (0.5 - Cutscene.BAR) + 142.0)
		(_dawn.material as ShaderMaterial).set_shader_parameter("sun", _sun.position / PX)
	if _sun_y > 0.0: sky.sun_at.y = maxf(_sun_y, _camera.position.y - field.y * (0.5 - Cutscene.BAR) + 122.0)


## How far down the screen the ground is.
func ground() -> float: return (FLOOR - _camera.position.y) * _camera.zoom.y + size.y * 0.5
