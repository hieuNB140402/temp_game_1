class_name Splash
extends Control
## The first screen of the game: the Black Eclipse over the ruins, its fire running round as far as the loading is. It reads all that the menus share (pictures, icons,
## sounds), the hero in use and the two scenes; what a single fight needs is read by the LoadingScreen before it. Picture: art_src/ui_splash/make_splash.py.

const STORY: String = "res://scenes/tutorial/Story.tscn"   # a new player begins there (TutorialFlow)
const STORY_STEPS: Array[String] = ["LANG", "NIGHT", "FIGHT", "LEGION", "GATE"]
const HOME: String = "res://scenes/home/MainHome.tscn"
const BATTLE: String = "res://scenes/battle/BattleScene.tscn"
const PICTURE: String = "res://assets/sprites/ui/splash.png"
const GROUND: String = "res://assets/sprites/backgrounds/bg_home.png"
const ART: Vector2 = Vector2(270.0, 600.0)
const SUN: Vector2 = Vector2(135.0, 212.0)   # on that picture; and the radius of its disc
const DISC: float = 58.0
const SHARED: Array[String] = ["res://assets/sprites/ui/", "res://assets/sprites/items/"]
const CODE_MS: float = 2600.0   # about how the code of the game comes in on the Pixel 3 (5 s)
const LEAST_SEC: float = 1.4     # it stands at least that long, so it is not a flash

var _picture: TextureRect
var _ring: EclipseRing
var _title: Label
var _sub: Label
var _bar: ProgressBar
var _pct: Label
var _shown: float = 0.0


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var ground := ColorRect.new()
	ground.color = LoadBar.DARK
	ground.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(ground)
	_picture = TextureRect.new()
	_picture.texture = load(PICTURE) as Texture2D
	_picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	add_child(_picture)
	_ring = EclipseRing.new(DISC)
	add_child(_ring)
	_title = Label.new()
	_title.text = "Sunless Duel"
	_title.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(_title, "display", Color("f6dfae"))
	_title.add_theme_font_size_override("font_size", 188)
	_title.add_theme_color_override("font_outline_color", Color("0a0508"))
	_title.add_theme_constant_override("outline_size", 26)
	_title.add_theme_color_override("font_shadow_color", Color("7a2410"))
	_title.add_theme_constant_override("shadow_offset_y", 7)
	_title.add_theme_constant_override("shadow_outline_size", 26)
	add_child(_title)
	_sub = _title.duplicate() as Label   # the full name is "Sunless Duel: Parry RPG"
	_sub.text = "Parry RPG"
	_sub.add_theme_font_size_override("font_size", 84)
	_sub.add_theme_color_override("font_color", Color("e0a052"))
	_sub.add_theme_constant_override("outline_size", 18)
	_sub.add_theme_constant_override("shadow_outline_size", 14)
	_sub.add_theme_constant_override("shadow_offset_y", 4)
	add_child(_sub)
	_bar = LoadBar.bar()
	add_child(_bar)
	_pct = LoadBar.percent()
	add_child(_pct)
	_place()
	resized.connect(_place)
	if is_inside_tree() and get_tree().current_scene == self: _load()


func _place() -> void:
	var k: float = maxf(4.0, maxf(size.x / ART.x, size.y / ART.y if size.x > 1100.0 else 4.0))
	_picture.size = ART * k
	_picture.position = Vector2((size.x - _picture.size.x) * 0.5, minf(0.0, (size.y - _picture.size.y) * 0.5) if _picture.size.y >= size.y else size.y - _picture.size.y)
	_ring.scale = Vector2.ONE * k / EclipseRing.PX
	_ring.position = _picture.position + SUN * k - _ring.size * _ring.scale * 0.5
	_title.size = Vector2(size.x, 200.0)
	_title.position = Vector2(0.0, _picture.position.y + (SUN.y + DISC) * k + 84.0)
	_sub.size = Vector2(size.x, 100.0)
	_sub.position = _title.position + Vector2(0.0, 202.0)
	LoadBar.place(self, _bar, _pct)


func show_part(v: float) -> void:
	_ring.part = v
	LoadBar.show(_bar, _pct, v)


func _root(node_name: String) -> Node: return get_tree().root.get_node(node_name)


## The big skill pictures (the SKILLS screen) take 28 MB for all heroes: only those of the hero in use.
static func _wanted(path: String, tree: String) -> bool:
	if not path.contains("/ui/skills/") or path.ends_with("_s.png"): return path != PICTURE
	return tree.contains("\"%s\"" % path.get_file().get_basename())


func _load() -> void:
	var t0: int = Time.get_ticks_msec()
	print_verbose("Splash: up %d ms after the start" % t0)
	await get_tree().process_frame   # the picture first
	await get_tree().process_frame
	var job := AssetLoad.new(AssetLoad.kept)
	var hero: String = str(((_root("SaveManager").get("data") as Dictionary).get("roster", {}) as Dictionary).get("selectedHeroId", SaveMigration.DEFAULT_HERO))
	var tree: String = str(_root("DataManager").call("get_skill_tree", hero))
	for d: String in SHARED: job.add(AssetLoad.pictures(d).filter(func(p: String) -> bool: return _wanted(p, tree)))
	job.add(_root("AudioManager").call("sound_files") as Array[String])
	job.add([BATTLE] as Array[String])   # with its code, the longest of all: beside the pictures
	var own := AssetLoad.new(AssetLoad.run)   # until Home shows him
	own.add(AssetLoad.unit(hero))
	var ready_all: bool = false
	var least: float = 1.0 if DisplayServer.get_name() == "headless" else LEAST_SEC * 1000.0
	while not ready_all or _shown < 0.9:
		var mine: bool = own.step()
		ready_all = job.step() and mine
		var t: float = float(Time.get_ticks_msec() - t0)
		var code: float = 1.0 if AssetLoad.kept.has(BATTLE) else 1.0 - exp(-t / CODE_MS)   # one file, most of the time: nobody can say how far it is
		_shown = move_toward(_shown, 0.9 * minf(0.3 * job.part() + 0.7 * code, t / least), get_process_delta_time() * 1.6)
		show_part(_shown)
		await get_tree().process_frame
	print_verbose("Splash: files read, %d ms" % (Time.get_ticks_msec() - t0))
	_root("AudioManager").call("load_sounds")
	print_verbose("Splash: sounds, %d ms" % (Time.get_ticks_msec() - t0))
	AssetLoad.run[GROUND] = load(GROUND)   # Home's own picture, 8 MB: only until Home holds it
	for p: String in [BATTLE, HOME]:   # one after the other: their scripts name each other
		var one := AssetLoad.new(AssetLoad.kept)
		one.add([p] as Array[String])
		while not one.step(): await get_tree().process_frame
		_shown += 0.05
		show_part(_shown)
	print_verbose("Splash: %d files in %d ms" % [job.total, Time.get_ticks_msec() - t0])
	show_part(1.0)
	var tw: Tween = create_tween()
	tw.tween_property(_ring, "flare", 1.0, 0.16).set_ease(Tween.EASE_OUT)
	tw.tween_property(_ring, "flare", 0.25, 0.22)
	await tw.finished
	_root("UiRouter").call("go", STORY if STORY_STEPS.has(str(((_root("SaveManager").get("data") as Dictionary).get("tutorial", {}) as Dictionary).get("step", "DONE"))) else HOME)
