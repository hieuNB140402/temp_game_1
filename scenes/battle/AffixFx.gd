class_name AffixFx
extends RefCounted
## The auras of a Survival enemy's affixes, in the battle world (AffixHud places them on the enemy each frame): green motes rising off
## the body (Regenerating; thin once it has mended), blue glints flashing over it (Guarded, until its Break), orange flame tongues off
## the shoulders (Furious), violet streaks sliding down its sides (Hexing), pale echoes of its frame slipping off its back with wind
## streaks (Swift; the frame on screen is shown again, never read back from the GPU). Bursts: green motes when it mends, blue shards
## when the Guard breaks, a few glints when it soaks a hit, a violet spit on the hero when a hex lands. No rings or domes.

const PX: float = 5.0
const COL: Dictionary = {"REGEN": Color("6fd38a"), "GUARD": Color("7fb0ff"), "FURY": Color("ff8a5c"), "HEX": Color("c48cff"), "SWIFT": Color("e8e2a0")}
const BODY_H: Dictionary = {"enemy_malvok": 352.0}   # at scale 1, foot to crown; any other enemy (Vaelor, Veyrath) takes the 360 default (AffixHud)
const ECHO_SEC: float = 0.7
const Z: int = 30

var auras: Dictionary = {}    # id -> a steady emitter
var bursts: Dictionary = {}   # "REGEN" | "GUARD" | "GLINT" | "HEX" -> a one-shot emitter
var echoes: Array[Sprite2D] = []
static var _sil_shader: Shader
var swift: bool = false
var body_h: float = 360.0
var _t: float = 0.0


func build(world: Node) -> void:
	var px: ImageTexture = EnemyFxKit.pixel()
	var glint: ImageTexture = _plus()
	auras["REGEN"] = _stream(world, px, 12, 1.6, Vector2(0, -50), Vector2.UP, 20.0, 15.0, 45.0, _ramp("REGEN"))
	auras["GUARD"] = _stream(world, glint, 7, 0.4, Vector2.ZERO, Vector2.UP, 180.0, 0.0, 4.0, EnemyFxKit.fade([Color.WHITE, COL["GUARD"], Color(COL["GUARD"], 0.0)]))
	auras["FURY"] = _stream(world, EnemyFxKit.pixel(1, 3), 18, 0.55, Vector2(0, -300), Vector2.UP, 10.0, 30.0, 80.0,
		EnemyFxKit.fade([Color(1.0, 0.92, 0.55), COL["FURY"], Color("c0392b"), Color(0.45, 0.08, 0.04, 0.0)]))
	auras["HEX"] = _stream(world, EnemyFxKit.pixel(1, 4), 9, 1.1, Vector2(0, 40), Vector2(0.25, 1.0), 15.0, 20.0, 45.0, _ramp("HEX"))
	auras["SWIFT"] = _stream(world, EnemyFxKit.pixel(6, 1), 7, 0.4, Vector2.ZERO, Vector2.RIGHT, 3.0, 220.0, 360.0,
		EnemyFxKit.fade([Color(COL["SWIFT"], 0.0), Color(COL["SWIFT"], 0.75), Color(COL["SWIFT"], 0.0)]))
	(auras["HEX"] as CPUParticles2D).particle_flag_align_y = true
	bursts["REGEN"] = _one(world, px, 30, 0.9, Vector2(0, -160), Vector2.UP, 50.0, 60.0, 180.0, _ramp("REGEN"))
	bursts["GLINT"] = _one(world, glint, 6, 0.3, Vector2.ZERO, Vector2.UP, 180.0, 0.0, 10.0, EnemyFxKit.fade([Color.WHITE, COL["GUARD"], Color(COL["GUARD"], 0.0)]))
	bursts["GUARD"] = _one(world, EnemyFxKit.pixel(2, 1), 34, 0.7, Vector2(0, 900), Vector2.UP, 160.0, 200.0, 520.0,
		EnemyFxKit.steps([Color.WHITE, COL["GUARD"], Color("3d5f9e"), Color(0.2, 0.3, 0.5, 0.0)]))
	bursts["HEX"] = _one(world, EnemyFxKit.pixel(1, 3), 18, 0.6, Vector2(0, 300), Vector2(-1.0, -0.4), 40.0, 120.0, 300.0, _ramp("HEX"))
	var sil := ShaderMaterial.new()   # Swift's echoes: its outline filled pale, so they read on the dark stone (a tint alone stays dark)
	if _sil_shader == null:   # made once a session, not once a fight
		_sil_shader = Shader.new()
		_sil_shader.code = "shader_type canvas_item;\nuniform vec4 tint : source_color;\nvoid fragment() { COLOR = vec4(tint.rgb, COLOR.a); }\n"
	sil.shader = _sil_shader
	sil.set_shader_parameter("tint", COL["SWIFT"])
	for k: int in 2:
		var s := Sprite2D.new()
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.material = sil
		s.visible = false
		world.add_child(s)
		echoes.append(s)


## Which auras run: the enemy's affixes, while it stands; a spent Regenerating thins, a broken Guard stops.
func show(ids: Array[String], regen_spent: bool, guard_up: bool, alive: bool) -> void:
	for id: String in auras:
		var e: CPUParticles2D = auras[id]
		var want: bool = alive and ids.has(id) and (id != "GUARD" or guard_up)
		if e.emitting != want: e.emitting = want
	var r: CPUParticles2D = auras["REGEN"]
	var n: int = 4 if regen_spent else 12
	if r.amount != n: r.amount = n
	swift = alive and ids.has("SWIFT")
	for s: Sprite2D in echoes: s.visible = swift


## Every frame: the auras on the enemy's body (its height from BODY_H, by the actor's scale) and Swift's echoes off its back.
func place(actor: UnitActor, delta: float) -> void:
	var h: float = body_h * absf(actor.scale.y)
	var foot: Vector2 = actor.global_position
	var mid: Vector2 = foot + Vector2(-20.0, -0.45 * h)
	_put("REGEN", mid, Vector2(80.0, 0.38 * h))
	_put("GUARD", mid, Vector2(95.0, 0.42 * h))
	_put("FURY", foot + Vector2(-20.0, -0.8 * h), Vector2(70.0, 14.0))
	_put("HEX", mid, Vector2(110.0, 0.36 * h))
	_put("SWIFT", foot + Vector2(70.0, -0.45 * h), Vector2(30.0, 0.36 * h))
	if not swift: return
	_t += delta
	var f: Dictionary = frame(actor)
	for k: int in echoes.size():
		var s: Sprite2D = echoes[k]
		var ph: float = fposmod(_t / ECHO_SEC + 0.5 * float(k), 1.0)   # each echo slides back and fades, then starts again; the two half a cycle apart
		s.texture = f.get("tex") as Texture2D
		s.centered = bool(f.get("centered", true))
		s.offset = f.get("offset", Vector2.ZERO) as Vector2
		s.scale = actor.visual_root.scale * (f.get("scale", Vector2.ONE) as Vector2)
		s.global_position = (f.get("pos", foot) as Vector2) + Vector2(16.0 + 56.0 * ph, 0.0)
		s.modulate = Color(1.0, 1.0, 1.0, 0.36 * (1.0 - ph))
		s.z_index = actor.z_index   # behind the enemy by draw order, not by z: a lower z would put it under the backdrop
		if s.get_parent() == actor.get_parent() and s.get_index() > actor.get_index(): s.get_parent().move_child(s, actor.get_index())


## The frame on screen without a GPU read: the rig's live view, or the sprite's frame.
static func frame(actor: UnitActor) -> Dictionary:
	var rv: RigView = actor.rig_view()
	if rv != null and rv.view != null and rv.view.visible:
		return {"tex": rv.view.texture, "centered": rv.view.centered, "offset": rv.view.offset, "pos": rv.view.global_position, "scale": rv.view.scale}
	return actor.frame_snapshot()


func fire(id: String, at: Vector2, ext: Vector2 = Vector2(60.0, 80.0)) -> void:
	var e: CPUParticles2D = bursts.get(id) as CPUParticles2D
	if e == null: return
	e.emission_rect_extents = ext
	EnemyFxKit.fire(e, at)


func _put(id: String, at: Vector2, ext: Vector2) -> void:
	var e: CPUParticles2D = auras[id]
	e.global_position = at
	e.emission_rect_extents = ext


func _stream(world: Node, tex: Texture2D, amount: int, life: float, grav: Vector2, dir: Vector2, spread: float, vmin: float, vmax: float, ramp: Gradient) -> CPUParticles2D:
	var e: CPUParticles2D = EnemyFxKit.stream(_one(world, tex, amount, life, grav, dir, spread, vmin, vmax, ramp))
	e.emitting = false
	return e


func _one(world: Node, tex: Texture2D, amount: int, life: float, grav: Vector2, dir: Vector2, spread: float, vmin: float, vmax: float, ramp: Gradient) -> CPUParticles2D:
	var e: CPUParticles2D = EnemyFxKit.emitter(world, tex, amount, life, grav, dir, spread, vmin, vmax, PX, PX * 1.6, ramp)
	EnemyFxKit.place(e, Z)
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(60.0, 80.0)
	return e


func _ramp(id: String) -> Gradient:
	var c: Color = COL[id]
	return EnemyFxKit.fade([c.lightened(0.4), c, c.darkened(0.35), Color(c.darkened(0.5), 0.0)])


## A small plus: a glint's four points.
static func _plus() -> ImageTexture:
	var img := Image.create(3, 3, false, Image.FORMAT_RGBA8)
	for p: Vector2i in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(2, 1), Vector2i(1, 2)]: img.set_pixelv(p, Color.WHITE)
	return ImageTexture.create_from_image(img)
