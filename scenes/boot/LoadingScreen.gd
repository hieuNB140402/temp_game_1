class_name LoadingScreen
extends Control
## The screen between Home and a fight (UiRouter): the place he is going to, the hero in front of it and, far off in the mist, the shadow of the last enemy of the run.
## Meanwhile it reads the first enemy of the run, his effects and the hero's, and builds them (FxWarm, FxFlip), so nothing is left to read in the first fight.

const BATTLE: String = "res://scenes/battle/BattleScene.tscn"
const ACTOR: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")
const LEAST_SEC: float = 1.3
const GROUND: float = 0.545       # the front edge of the floor in every place's picture, of its height
const TIPS: Array[String] = [
	"Parry on the flash of gold: a perfect one gives AP.",
	"A dodge is the easy answer. A parry pays more.",
	"Fill the Break bar and the enemy is stunned.",
	"Do not press early: a miss leaves you open for a moment.",
	"Hold a skill to read what it does to this enemy.",
	"Three pieces of one slot and rank merge into a better one.",
	"Gear and Relics serve every hero at once.",
	"Practice in the ARCHIVE costs nothing and teaches every attack.",
	"Hell Ember opens new skills. Gold makes them stronger.",
	"Tap the icons under a life bar to see what they mean.",
]
const HAZE: String = """
shader_type canvas_item;
uniform vec3 ink : source_color = vec3(0.02, 0.02, 0.03);
uniform float amount = 0.0;
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float up = clamp(1.0 - UV.y, 0.0, 1.0);
	COLOR = vec4(ink, step(0.5, c.a) * amount * smoothstep(0.02, 0.34, up));
}
"""

var _bg: TextureRect
var _far: Node2D
var _foe: UnitActor
var _hero: UnitActor
var _node: Label
var _name: Label
var _tip: Label
var _bar: ProgressBar
var _pct: Label
var _shown: float = 0.0
var _last: String = ""         # the enemy whose shadow stands there


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	process_mode = Node.PROCESS_MODE_ALWAYS


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var em: Node = _root("ExpeditionManager")
	_bg = TextureRect.new()
	_bg.texture = load(BattleBackdrop.DIR + BattleBackdrop.name_for(em) + ".png") as Texture2D
	_bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bg.modulate = Color(0.50, 0.48, 0.54)
	add_child(_bg)
	_far = Node2D.new()
	add_child(_far)
	add_child(_shade())
	_hero = ACTOR.instantiate() as UnitActor
	add_child(_hero)
	_hero.setup_unit(_hero_id(), true, false)
	_node = _label(64, UiTokens.GOLD_LIGHT, 10)
	_name = _label(76, UiTokens.TEXT, 14)
	_name.add_theme_font_override("font", UiTokens.title_font())
	var floor_txt: String = ExpeditionModalBuilder.format_floor(em) if str(em.get("mode")) != "TREASURE" else ""   # no row of the map yet
	_node.text = floor_txt if not floor_txt.is_empty() else ("%d-%d" % [int(em.get("chapter")), int(em.get("stage"))] if str(em.get("mode")) == "STAGE" else "")
	_name.text = Loc.t(str((em.get("stage_data") as Dictionary).get("name", "")))
	_tip = _label(32, UiTokens.TEXT_MUTED, 8)
	_tip.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_bar = LoadBar.bar()
	add_child(_bar)
	_pct = LoadBar.percent()
	add_child(_pct)
	_place()
	_tip.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # once it has its width: wrapped at no width it would be a screen high
	_tip.text = Loc.t(TIPS[randi() % TIPS.size()])
	resized.connect(_place)


func _label(px: int, col: Color, outline: int) -> Label:
	var l := Label.new()
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	UiKit.style_label(l, px, col, outline)
	add_child(l)
	return l


## Dark at the head and the foot of the screen, where the words are.
func _shade() -> TextureRect:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.24, 0.66, 0.80, 1.0])
	var c: Color = LoadBar.DARK
	g.colors = PackedColorArray([Color(c, 0.92), Color(c, 0.0), Color(c, 0.0), Color(c, 0.86), Color(c, 1.0)])
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill_to = Vector2(0.0, 1.0)
	t.width = 4
	t.height = 256
	var r := TextureRect.new()
	r.texture = t
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


func _place() -> void:
	var top: float = float(Responsive.get_column_margins(self)["top"])
	var w: float = minf(size.x, 1080.0) - 120.0
	var x: float = (size.x - w) * 0.5
	_node.position = Vector2(x, top + 90.0); _node.size = Vector2(w, 80.0)
	_name.position = Vector2(x, top + 160.0); _name.size = Vector2(w, 110.0)
	UiKit.fit_font(_name, w, 76, 44)
	LoadBar.place(self, _bar, _pct)
	_tip.size = Vector2(w, 130.0)
	_tip.position = Vector2(x, _pct.position.y - 150.0)
	var ground: float = size.y * 0.70
	var k: float = maxf(1.3, maxf(ground / (GROUND * 1920.0), size.x / 1080.0))   # the place seen from nearer than in the fight, its floor lower
	_bg.size = Vector2(1080.0, 1920.0) * k
	_bg.position = Vector2((size.x - _bg.size.x) * 0.5, ground - GROUND * _bg.size.y)
	_far.position = Vector2(size.x * 0.5 + 130.0, ground - 0.045 * _bg.size.y)
	_hero.position = Vector2(size.x * 0.5 - 190.0, ground - 12.0)
	_hero.scale = Vector2.ONE * 1.45


func _root(node_name: String) -> Node: return get_tree().root.get_node(node_name)


func _hero_id() -> String:
	if TutorialCoach.on(): return str(TutorialCoach.cfg()["hero"])
	return str(((_root("SaveManager").get("data") as Dictionary).get("roster", {}) as Dictionary).get("selectedHeroId", SaveMigration.DEFAULT_HERO))


## The enemies of the run, in the order he meets them (only those already drawn: the Abyss and the Arena go on without end).
func foes() -> Array[String]:
	var out: Array[String] = []
	for v: Variant in _root("ExpeditionManager").get("nodes") as Array:
		var id: String = str((v as Dictionary).get("enemyId", "")) if v is Dictionary else ""
		if not id.is_empty() and not id in out: out.append(id)
	return out


## Reads everything for the run; done when the bar is full.
func fill() -> void:
	var t0: int = Time.get_ticks_msec()
	var least: float = 0.0 if DisplayServer.get_name() == "headless" else LEAST_SEC * 1000.0
	await get_tree().process_frame
	await get_tree().process_frame
	var ids: Array[String] = foes()
	_last = "" if ids.is_empty() else ids[-1]
	var first := AssetLoad.new({})   # his shadow first; it goes with this screen
	if not _last.is_empty(): first.add(AssetLoad.unit(_last))
	while not first.step(): await get_tree().process_frame
	_raise_shadow()
	first = null
	var units := AssetLoad.new(AssetLoad.run)
	var all_foes: Array[String] = RunFoes.ahead(_root("ExpeditionManager"))   # every one of them: from fight to fight nothing is left to read
	for id: String in all_foes: units.add(AssetLoad.unit(id) + AssetLoad.sounds(id))
	units.add(AssetLoad.unit(_hero_id()) + AssetLoad.sounds(_hero_id()) + UltimateCut.files(_hero_id()))
	FxFlip.hurry = true
	FxWarm.hero(SkillEffects.hero_with_loadout(_root("DataManager").call("get_hero", _hero_id()) as Dictionary, _hero_id()))
	FxWarm.run(all_foes)
	var fx: int = maxi(1, FxFlip.left())
	var all: bool = false
	while not all or _shown < 0.94:
		var read_all: bool = units.step()
		all = read_all and FxFlip.left() == 0
		var real: float = 0.94 * (0.3 * units.part() + 0.7 * (1.0 - float(FxFlip.left()) / float(fx)))
		var aim: float = real if least <= 0.0 else minf(real, 0.94 * float(Time.get_ticks_msec() - t0) / least)
		_shown = aim if least <= 0.0 else move_toward(_shown, aim, get_process_delta_time() * 1.8)
		LoadBar.show(_bar, _pct, _shown)
		await get_tree().process_frame
	for id: String in all_foes: RigForm.hold(FxWarm._rig(id))   # Syzareth: his second state
	await _rehearse(all_foes)
	FxFlip.hurry = false
	print_verbose("LoadingScreen: %d files, %d effects in %d ms" % [units.total, fx, Time.get_ticks_msec() - t0])


## Every enemy stands behind the picture for a moment, as good as clear: what is made at a fighter's first showing (shaders, his loops, his picture; up to 70 ms on a PC)
## is made here and not as he walks into the fight.
func _rehearse(ids: Array[String]) -> void:
	for id: String in ids:
		var a: UnitActor = ACTOR.instantiate() as UnitActor
		a.modulate.a = 0.01
		_far.add_child(a)
		a.setup_unit(id, false, false)
		for i: int in range(2): await get_tree().process_frame
		a.queue_free()


## The last enemy, black in the mist, coming out of it.
func _raise_shadow() -> void:
	if _last.is_empty(): return
	_foe = ACTOR.instantiate() as UnitActor
	_far.add_child(_foe)
	_foe.setup_unit(_last, false, false)
	_foe.scale = Vector2.ONE * 2.5 * float(ArchiveBook.monster(_last).get("show", 1.0))
	if _foe.rig_view() == null: return
	for c: Node in _foe.rig_view().get_children():   # what burns around him has no place in a shadow (Syzareth)
		if c is CanvasItem and c != _foe.rig_view().view: (c as CanvasItem).visible = false
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = HAZE
	_foe.rig_view().view.material = mat
	create_tween().tween_method(func(a: float) -> void: mat.set_shader_parameter("amount", a), 0.0, 0.86, 0.7)


## The fight stands behind it: the bar fills up and the screen fades from it.
func leave() -> void:
	LoadBar.show(_bar, _pct, 1.0)
	var tw: Tween = create_tween()
	tw.tween_property(self, "modulate:a", 0.0, 0.26).set_ease(Tween.EASE_OUT)
	await tw.finished
	queue_free()
