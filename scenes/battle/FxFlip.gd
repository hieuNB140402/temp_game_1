class_name FxFlip
extends RefCounted
## Plays a pixel-art effect that was rendered to frames (pixelfx, see tools/fx/render_karma_fx.py): `assets/sprites/vfx/karma/<id>/sheet.png` + `sheet.json` (Aseprite-style, as pixelfx's
## render writes it). The frames are authored at low resolution, so they are drawn at `px` screen pixels per art pixel (4, like the characters) with nearest filtering. Frames are cached.
## `available(id)` is false until the effect has been rendered, so callers keep their procedural effect as the fallback.
## An id that is a full "res://" folder plays the sheet there (an enemy's own effects, e.g. res://assets/sprites/vfx/enemy_veyrath/slash_arc_pink).

## A sheet whose meta has a "palette" holds colour numbers, one byte a pixel (art_src/enemy_veyrath/fx/pack.py): ink() is the material that gives them their colours.

const PALETTE: Shader = preload("res://assets/shaders/fx_palette.gdshader")
const BEND: Shader = preload("res://assets/shaders/fx_bend.gdshader")   # meta "bend": the sheet pulls the arena's own picture out of place
const ROOT: String = "res://assets/sprites/vfx/karma/"
static var _cache: Dictionary = {}
static var _pivot: Dictionary = {}
static var _colours: Dictionary = {}   # id -> the palette of such a sheet, for its other tones
static var _ink: Dictionary = {}   # id -> the material of a sheet of colour numbers
static var _coming: Dictionary = {}   # sheet path -> true: being read on a worker thread (warm)
static var _asked: Array[String] = []   # warmed in the middle of a fight: opened one a picture, for opening thirty files at once stops the game for a moment
static var _todo: Array[String] = []   # warmed effects whose frames are still to be built (_settle)
static var _reading: Dictionary = {}   # id -> [task, sheet.json once parsed]: read on a worker thread as well
static var hurry: bool = false   # the Loading screen covers the game: _settle builds as many effects a picture as 8 ms allow, instead of one in three pictures
static var _taste: Array[RID] = []   # the specks _settle shows of the sheets it has just built
static var _first: Array = []   # what the very first speck is drawn with, kept while it shows


static func available(id: String) -> bool:
	return SheetBook.has(_dir(id))


static func _dir(id: String) -> String:
	return id + "/" if id.begins_with("res://") else ROOT + id + "/"


## Starts reading these effects' sheets on a worker thread; _settle() then builds their frames, one effect a picture, while the battle opens.
static func warm(ids: Array[String]) -> void:
	if DisplayServer.get_name() == "headless": return   # its dummy texture storage is not made for two threads
	for id: String in ids:
		if id.is_empty() or _cache.has(id) or _coming.has(_dir(id) + "sheet.png") or id in _asked or not available(id): continue
		if hurry: _open(id)
		else: _asked.append(id)
	var tree: SceneTree = Engine.get_main_loop() as SceneTree
	if left() == 0 or tree.process_frame.is_connected(_settle): return
	tree.process_frame.connect(_settle)
	if not _taste.is_empty(): return
	var one: ImageTexture = ImageTexture.create_from_image(Image.create_empty(2, 2, false, Image.FORMAT_R8))   # the palette shader is made ready in the picture that loads the battle, where nobody sees it take 0.1 s
	var mat := ShaderMaterial.new()
	mat.shader = PALETTE
	mat.set_shader_parameter("palette", one)
	_show_speck(one, Rect2(0.0, 0.0, 2.0, 2.0), mat)
	_first = [one, mat, _lens(WorldCut.sheet_material()), _lens(StarkFx.sheet_material())]


## How many warmed effects are still to be built.
static func left() -> int: return _todo.size() + _asked.size()


static func _open(id: String) -> void:
	var path: String = _dir(id) + "sheet.png"
	if _cache.has(id) or ResourceLoader.load_threaded_request(path) != OK: return
	_coming[path] = true
	_todo.append(id)
	var got: Array = [0, null]
	got[0] = WorkerThreadPool.add_task(_read.bind(_dir(id), got))
	_reading[id] = got


static func _show_speck(tex: Texture2D, region: Rect2, mat: Material) -> void:
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var speck: RID = RenderingServer.canvas_item_create()
	_taste.append(speck)
	RenderingServer.canvas_item_set_parent(speck, root.world_2d.canvas)
	RenderingServer.canvas_item_set_modulate(speck, Color(1.0, 1.0, 1.0, 0.01))
	if mat != null: RenderingServer.canvas_item_set_material(speck, mat.get_rid())
	RenderingServer.canvas_item_add_texture_rect_region(speck, Rect2(root.get_visible_rect().get_center(), Vector2(2.0, 2.0)), tex.get_rid(), region)


## The sheets that read the screen (a cut through the arena, an impact frame) are polygons, a drawing of another kind: made ready as one, for they come at the height of
## an ultimate and cost 100 to 250 ms there, once.
static func _lens(mat: ShaderMaterial) -> ShaderMaterial:
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var speck: RID = RenderingServer.canvas_item_create()
	_taste.append(speck)
	RenderingServer.canvas_item_set_parent(speck, root.world_2d.canvas)
	RenderingServer.canvas_item_set_material(speck, mat.get_rid())
	var c: Vector2 = root.get_visible_rect().get_center()
	RenderingServer.canvas_item_add_polygon(speck, PackedVector2Array([c, c + Vector2(2.0, 0.0), c + Vector2(2.0, 2.0), c + Vector2(0.0, 2.0)]), PackedColorArray([Color.WHITE]))
	return mat


static func _read(dir: String, got: Array) -> void: got[1] = SheetBook.read(dir)


## What sheet.json says, from the worker thread when it was warmed.
static func _meta(id: String) -> Variant:
	if not _reading.has(id): return SheetBook.read(_dir(id))
	var got: Array = _reading[id] as Array
	WorkerThreadPool.wait_for_task_completion(int(got[0]))
	_reading.erase(id)
	return got[1]


## Builds the frames of one warmed effect every third picture and shows a speck of it, almost clear, for a moment: its first real use then has nothing left to build
## (frames, colours, the shader's pipeline), which cost the first cast of a skill up to 100 ms on the phone.
static func _settle() -> void:
	if not _asked.is_empty(): _open(_asked.pop_front())
	if not hurry and Engine.get_process_frames() % 3 != 0: return
	for r: RID in _taste: RenderingServer.free_rid(r)
	_taste.clear(); _first.clear()
	if _todo.is_empty() and not _asked.is_empty(): return
	if _todo.is_empty(): (Engine.get_main_loop() as SceneTree).process_frame.disconnect(_settle); return
	for id: String in _todo:   # not while the threads still read: they need the cores
		if _reading.has(id) and not WorkerThreadPool.is_task_completed(int((_reading[id] as Array)[0])): return
		var path: String = _dir(id) + "sheet.png"
		if _coming.has(path) and ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return
	var t0: int = Time.get_ticks_usec()
	while not _todo.is_empty():
		_build(_todo.pop_front())
		if not hurry or Time.get_ticks_usec() - t0 > 8000: return


static func _build(next: String) -> void:
	var sf: SpriteFrames = frames(next)
	if sf == null: return
	var at: AtlasTexture = sf.get_frame_texture("default", 0) as AtlasTexture
	_show_speck(at.atlas, Rect2(at.region.position, Vector2(2.0, 2.0)), ink(next))


## Lets go of every sheet (Home shows none): what still plays keeps its own.
static func release() -> void:
	for path: String in _coming: ResourceLoader.load_threaded_get(path)
	_coming.clear()
	_todo.clear(); _asked.clear()
	for id: String in _reading.keys(): _meta(id)
	_cache.clear()
	_pivot.clear()
	_ink.clear()
	_colours.clear()
	RigShot.release()


## Lets go of the sheets in one folder (an enemy who is beaten): what still plays keeps its own.
static func drop(dir: String) -> void:
	_asked = _asked.filter(func(id: String) -> bool: return not id.begins_with(dir))
	for d: Dictionary in [_cache, _pivot, _ink, _colours] as Array[Dictionary]:
		for id: String in d.keys():
			if id.begins_with(dir): d.erase(id)


## Lets go of these sheets (an entrance that has been seen): asked for again, they are read again.
static func forget(ids: Array) -> void:
	for id: String in ids:
		for d: Dictionary in [_cache, _pivot, _ink, _colours] as Array[Dictionary]: d.erase(id)
		for key: String in _ink.keys(): if key.begins_with(id + "|"): _ink.erase(key)


static func _sheet(path: String) -> Texture2D:
	return (ResourceLoader.load_threaded_get(path) if _coming.erase(path) else load(path)) as Texture2D


## Builds (once) the SpriteFrames of an effect; null when it has not been rendered. The effect's pivot (meta.pivot, in frame px) is kept for play().
static func frames(id: String) -> SpriteFrames:
	if _cache.has(id):
		return _cache[id] as SpriteFrames
	if not available(id):
		return null
	var meta: Variant = _meta(id)
	var tex: Texture2D = _sheet(_dir(id) + "sheet.png")
	if meta == null or tex == null:
		return null
	var list: Array = []
	var fr: Variant = (meta as Dictionary).get("frames", [])
	if fr is Dictionary:
		for k: Variant in (fr as Dictionary).keys():
			list.append((fr as Dictionary)[k])
	else:
		list = fr as Array
	var info: Dictionary = (meta as Dictionary).get("meta", {}) as Dictionary
	var sf := SpriteFrames.new()
	sf.set_animation_loop("default", bool(info.get("loop", false)))
	for f: Variant in list:
		var r: Dictionary = (f as Dictionary)["frame"] as Dictionary
		var at := AtlasTexture.new()
		at.atlas = tex
		at.region = Rect2(float(r["x"]), float(r["y"]), float(r["w"]), float(r["h"]))
		var trim: Dictionary = (f as Dictionary).get("spriteSourceSize", {}) as Dictionary
		var full: Dictionary = (f as Dictionary).get("sourceSize", {}) as Dictionary
		if not trim.is_empty() and not full.is_empty():   # stored without its empty border: the margin puts it back
			at.margin = Rect2(float(trim["x"]), float(trim["y"]), float(full["w"]) - float(r["w"]), float(full["h"]) - float(r["h"]))
		sf.add_frame("default", at, maxf(1.0, float((f as Dictionary).get("duration", 100))) / 100.0)   # a frame of d ms lasts d / 100 units at 10 fps = d ms
	sf.set_animation_speed("default", 10.0)
	var first: Rect2 = Rect2(float(((list[0] as Dictionary)["frame"] as Dictionary)["x"]), 0.0, float(((list[0] as Dictionary)["frame"] as Dictionary)["w"]), float(((list[0] as Dictionary)["frame"] as Dictionary)["h"]))
	var pv: Array = info.get("pivot", []) as Array
	_pivot[id] = Vector2(float(pv[0]), float(pv[1])) if pv.size() == 2 else first.size * 0.5
	_cache[id] = sf
	var pal: Array = info.get("palette", []) as Array
	if not pal.is_empty():
		_colours[id] = pal
		_ink[id] = _dye(pal, {}, BEND if bool(info.get("bend", false)) else PALETTE)
	return sf


static func _dye(pal: Array, map: Dictionary, look: Shader = PALETTE) -> ShaderMaterial:
	var strip: Image = Image.create_empty(256, 1, false, Image.FORMAT_RGBA8)
	for i: int in range(pal.size()):
		var c: String = str(pal[i])
		strip.set_pixel(i, 0, Color(str(map.get(c.left(6), c.left(6))) + c.substr(6)))
	var mat := ShaderMaterial.new()
	mat.shader = look
	mat.set_shader_parameter("palette", ImageTexture.create_from_image(strip))
	return mat


## The sheet's colours; with a tone (data/karma_fx.json "tones": {name: {colour: the one instead}}) the same sheet in other colours.
static func ink(id: String, tone: String = "") -> ShaderMaterial:
	if tone.is_empty() or not _colours.has(id): return _ink.get(id) as ShaderMaterial
	var key: String = id + "|" + tone
	if not _ink.has(key): _ink[key] = _dye(_colours[id] as Array, FxLayers.tone(tone))
	return _ink[key] as ShaderMaterial


## Plays `id` with its pivot on `pos` (scene coordinates). opts: px (art pixel size, default 4), flip_x, rot (degrees), z, delay (s), additive, speed, to (Vector2) + travel (s) to carry it along a path ("arc": bent up that far in the middle),
## loop (keep it playing until the caller frees the returned sprite), abs_z (z_index is absolute), life (a looping effect is freed after that many seconds), behind (a sibling node of host: the effect is drawn just before it).
static func play(host: Node, id: String, pos: Vector2, opts: Dictionary = {}) -> AnimatedSprite2D:
	var sf: SpriteFrames = frames(id)
	if sf == null or not is_instance_valid(host):
		return null
	var spr := AnimatedSprite2D.new()
	spr.sprite_frames = sf
	spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	spr.z_index = int(opts.get("z", 34))
	spr.z_as_relative = not bool(opts.get("abs_z", false))   # abs_z: the z is the scene's, not relative to the host (to sit behind the hero)
	var px: float = float(opts.get("px", 4.0))
	spr.scale = Vector2(-px if bool(opts.get("flip_x", false)) else px, px)
	spr.scale.x *= float(opts.get("stretch", 1.0))   # a beam as long as the way it has to go
	spr.rotation_degrees = float(opts.get("rot", 0.0))
	spr.speed_scale = float(opts.get("speed", 1.0))
	spr.material = ink(id, str(opts.get("tone", "")))
	if bool(opts.get("additive", false)) and spr.material == null:
		spr.material = VfxKit.additive()
	var tex: Texture2D = sf.get_frame_texture("default", 0)
	spr.offset = Vector2(tex.get_width() * 0.5, tex.get_height() * 0.5) - (_pivot[id] as Vector2)   # puts the pivot on the node
	var looping: bool = bool(opts.get("loop", false))
	if looping:
		sf.set_animation_loop("default", true)
	host.add_child(spr)
	if opts.has("behind") and (opts["behind"] as Node).get_parent() == host:   # drawn just before that sibling (everything in the arena shares z 0, the tree order decides)
		host.move_child(spr, (opts["behind"] as Node).get_index())
	spr.global_position = pos
	spr.visible = false
	var go: Callable = func() -> void:
		if not is_instance_valid(spr):
			return
		spr.visible = true
		spr.play("default")
		if opts.has("to"):
			var a: Vector2 = spr.global_position
			var b: Vector2 = opts["to"] as Vector2
			var lift: float = float(opts.get("arc", 0.0))   # the path bends this far up in its middle (down when negative)
			spr.create_tween().tween_method(func(u: float) -> void: spr.global_position = a.lerp(b, u) - Vector2(0.0, lift * 4.0 * u * (1.0 - u)), 0.0, 1.0, float(opts.get("travel", 0.2)))
	var delay: float = float(opts.get("delay", 0.0))
	if delay > 0.0:
		VfxKit.later(spr, delay, go)   # on the sheet itself: freed before its time, it takes the call with it
	else:
		go.call()
	if not looping:
		spr.animation_finished.connect(spr.queue_free)
	elif opts.has("life"):   # a loop that should only last a while (the fire breath of the wave)
		VfxKit.free_later(host, delay + float(opts["life"]), spr)
	return spr
