class_name HeroShowcase
extends PanelContainer
## Hero tab header: the hero idling on a small podium (left) and a stat grid with pixel icons (right).

const ACTOR_SCENE: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const STATS: Array[Dictionary] = [
	{"key": "maxHp", "icon": "heart", "label": "HP"},
	{"key": "attack", "icon": "sword", "label": "ATK"},
	{"key": "defense", "icon": "shield", "label": "DEF"},
	{"key": "critRate", "icon": "star", "label": "CRIT"},
	{"key": "parryWindowMs", "icon": "swords", "label": "PARRY"},
	{"key": "dodgeWindowMs", "icon": "bolt", "label": "DODGE"},
]

var preview: UnitActor
var _hero_scale: float = 1.05
var name_lbl: Label
var role_lbl: Label
var state_lbl: Label

var _stage: Control
var _anchor: Node2D
var _values: Dictionary = {}
var _hero_id: String = ""
var _clock: float = 0.0


func _ready() -> void:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 16)
	add_child(hb)
	_stage = Control.new()
	_stage.custom_minimum_size = Vector2(330.0, 340.0)
	_stage.clip_contents = true
	_stage.draw.connect(_draw_podium)
	hb.add_child(_stage)
	_anchor = Node2D.new()
	_stage.add_child(_anchor)
	preview = ACTOR_SCENE.instantiate() as UnitActor
	_anchor.add_child(preview)
	_stage.resized.connect(_place_hero)
	_place_hero()
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 6)
	hb.add_child(vb)
	name_lbl = Label.new()
	UiKit.style_label(name_lbl, 38, UiKit.GOLD, 8)
	vb.add_child(name_lbl)
	role_lbl = Label.new()
	UiKit.style_label(role_lbl, 24, UiKit.CYAN, 5)
	vb.add_child(role_lbl)
	state_lbl = Label.new()
	UiKit.style_label(state_lbl, 22, UiKit.EMBER, 5)
	vb.add_child(state_lbl)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 24)
	grid.add_theme_constant_override("v_separation", 4)
	vb.add_child(grid)
	for s: Dictionary in STATS:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		row.add_child(UiKit.icon_rect(str(s["icon"]), 48))
		var l := Label.new()
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		UiKit.style_label(l, 28, UiKit.CREAM, 5)
		row.add_child(l)
		grid.add_child(row)
		_values[str(s["key"])] = l


func _process(delta: float) -> void:
	if is_visible_in_tree():
		_clock += delta
		_stage.queue_redraw()


func set_hero(hero: Dictionary, stats: Dictionary, locked: bool) -> void:
	var hid: String = str(hero.get("id", ""))
	if hid != _hero_id:
		_hero_id = hid
		preview.setup_unit(hid, true, false)
	_hero_scale = float(hero.get("showcaseScale", 1.05))   # heroes.json: a taller hero is drawn smaller so his head stays on the card
	_place_hero()
	preview.modulate = Color(0.35, 0.35, 0.42) if locked else Color.WHITE
	name_lbl.text = str(hero.get("name", "")).to_upper()
	role_lbl.text = str(hero.get("archetype", ""))
	state_lbl.text = "LOCKED" if locked else ""
	for s: Dictionary in STATS:
		var key: String = str(s["key"])
		var raw: float = float(stats.get(key, 0))
		var txt: String = "%.0f%%" % (raw * 100.0) if key == "critRate" else ("%dms" % int(raw) if key.ends_with("Ms") else str(int(raw)))
		(_values[key] as Label).text = "%s %s" % [str(s["label"]), txt]


func _place_hero() -> void:
	_anchor.position = Vector2(_stage.size.x * 0.5, _stage.size.y - 60.0)
	_anchor.scale = Vector2(_hero_scale, _hero_scale)


func _draw_podium() -> void:
	var c := Vector2(_stage.size.x * 0.5, _stage.size.y - 50.0)
	var pulse: float = 0.55 + 0.45 * sin(_clock * 2.2)
	_stage.draw_set_transform(c, 0.0, Vector2(1.0, 0.30))
	_stage.draw_circle(Vector2(0.0, 22.0), 150.0, Color(0.0, 0.0, 0.0, 0.40))
	_stage.draw_circle(Vector2(0.0, 14.0), 140.0, Color(0.07, 0.06, 0.09))
	_stage.draw_circle(Vector2.ZERO, 134.0, Color(0.22, 0.20, 0.25))
	_stage.draw_circle(Vector2.ZERO, 122.0, Color(0.12, 0.11, 0.15))
	_stage.draw_arc(Vector2.ZERO, 112.0, 0.0, TAU, 56, Color(1.0, 0.42, 0.10, 0.35 + 0.45 * pulse), 6.0)
	_stage.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
