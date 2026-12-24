class_name HeroStage
extends Control
## The Hero tab's centre, laid out like Home (2026-12-21): the hero on the dais (HomeScenery, no torches or moon here) between his
## four gear slots (weapon and armor on the left, ring and talisman on the right), and under him the name plate with STATS on its
## left end and SKILLS on its right end; over him the CHANGE HERO button (the list of heroes, HeroPicker); a hero with a story has a small scroll button beside him. A tap on a slot is `slot_pressed`; the tab decides what it means.

signal slot_pressed(slot: String)
signal stats_pressed
signal skills_pressed
signal story_pressed
signal change_pressed

const ACTOR_SCENE: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const CELL: float = 156.0
const GAP: float = 22.0
const EDGE: float = 18.0
const PLATE: Vector2 = Vector2(560.0, 152.0)
const SIDE_W: float = 136.0
const STORY_BTN: float = 96.0
const CHANGE: Vector2 = Vector2(440.0, 104.0)
const PLATE_ROW: float = 166.0   # the plate, its two buttons and the gap above them
const LEFT: Array[String] = ["WEAPON", "ARMOR"]
const RIGHT: Array[String] = ["RING", "TALISMAN"]

var preview: UnitActor
var gear: Dictionary = {}   # slot -> GearCell
var stats_btn: HomeIconButton
var skills_btn: HomeIconButton
var story_btn: HomeIconButton
var change_btn: SlateButton

var _back: HomeScenery
var _front: HomeScenery
var _anchor: Node2D
var _plate: PanelContainer
var _name_lbl: Label
var _role_lbl: Label
var _level_bar: LevelBar   # under the archetype: the hero's level and how far he is to the next
var _hero_id: String = ""
var _hero_scale: float = 1.05


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_back = HomeScenery.new()
	add_child(_back)
	_anchor = Node2D.new()
	add_child(_anchor)
	preview = ACTOR_SCENE.instantiate() as UnitActor
	_anchor.add_child(preview)
	_front = HomeScenery.new()
	_front.front = true
	add_child(_front)
	for slot: String in GearInfo.SLOTS:
		var cell := GearCell.new()
		cell.name = "Slot_%s" % slot
		cell.custom_minimum_size = Vector2(CELL, CELL)
		cell.size = Vector2(CELL, CELL)
		cell.pressed.connect(func() -> void: slot_pressed.emit(slot))
		cell.set_empty(slot)
		add_child(cell)
		gear[slot] = cell
	_build_plate()
	resized.connect(_relayout)
	_relayout()


func _build_plate() -> void:
	_plate = PanelContainer.new()
	_plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_plate.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", -4)
	_plate.add_child(vb)
	_name_lbl = _text("", 40, UiKit.GOLD)
	_name_lbl.name = "HeroNameLbl"
	_name_lbl.clip_text = true
	vb.add_child(_name_lbl)
	_role_lbl = _text("", 26, UiKit.CYAN)
	_role_lbl.custom_minimum_size.y = 42.0   # room under the letters: the level bar follows
	vb.add_child(_role_lbl)
	_level_bar = LevelBar.make(24, 20.0)
	vb.add_child(_level_bar)
	add_child(_plate)
	stats_btn = _side_button("StatsBtn", "stats_up", "STATS", stats_pressed)
	skills_btn = _side_button("SkillsBtn", "skills_up", "SKILLS", skills_pressed)
	story_btn = _side_button("StoryBtn", "story", "", story_pressed)
	change_btn = SlateButton.new().setup("CHANGE HERO", "helmet", "play", 32)
	change_btn.name = "ChangeHeroBtn"
	change_btn.pressed.connect(change_pressed.emit)
	add_child(change_btn)


func _side_button(node_name: String, icon: String, caption: String, sig: Signal) -> HomeIconButton:
	var b := HomeIconButton.new()
	b.name = node_name
	b.icon_name = icon
	b.caption = caption
	b.icon_px = 80
	b.font_size = 17
	b.frame_name = "slate"
	b.pressed.connect(func() -> void: sig.emit())
	add_child(b)
	return b


func _text(txt: String, size: int, col: Color) -> Label:
	var l := Label.new()
	l.text = txt
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, size, col, 6)
	return l


## The hero on show: his picture on the dais (`locked`: only on trial, so no level shows), his name and archetype on the plate.
func set_hero(hero: Dictionary, locked: bool) -> void:
	var hid: String = str(hero.get("id", ""))
	if hid != _hero_id:
		_hero_id = hid
		preview.setup_unit(hid, true, false)
	_hero_scale = float(hero.get("showcaseScale", 1.05))   # heroes.json: a taller hero is drawn smaller
	_name_lbl.text = Loc.up(str(hero.get("name", "")))
	_role_lbl.text = str(hero.get("archetype", ""))
	story_btn.visible = hero.has("story")
	_level_bar.visible = not locked
	stats_btn.dot.visible = not locked and HeroLevels.free_points(hid) > 0
	if not locked: _level_bar.show_xp(HeroLevels.progress(hid))
	_relayout()


## `items` maps a slot to the item in it ({} when free).
func set_gear(items: Dictionary) -> void:
	for slot: String in GearInfo.SLOTS:
		var cell: GearCell = gear[slot] as GearCell
		var item: Dictionary = items.get(slot, {}) as Dictionary
		if item.is_empty():
			cell.set_empty(slot)
		else:
			cell.set_item(item, true)


func _relayout() -> void:
	if _plate == null:
		return
	var w: float = size.x
	var stage_h: float = maxf(0.0, size.y - PLATE_ROW)
	var cx: float = w * 0.5
	var col_h: float = CELL * 2.0 + GAP
	var top: float = maxf(0.0, (stage_h - col_h) * 0.5)
	change_btn.position = Vector2(cx - CHANGE.x * 0.5, 0.0)
	change_btn.size = CHANGE
	for i: int in range(2):
		var l: GearCell = gear[LEFT[i]] as GearCell
		var r: GearCell = gear[RIGHT[i]] as GearCell
		l.position = Vector2(EDGE, top + float(i) * (CELL + GAP))
		r.position = Vector2(w - EDGE - CELL, top + float(i) * (CELL + GAP))
		l.size = Vector2(CELL, CELL)
		r.size = Vector2(CELL, CELL)
	var placed: bool = stage_h > 300.0 and w > 300.0   # before the tab has its size there is no stage to draw the dais on
	_back.visible = placed
	_front.visible = placed
	var feet: float = stage_h - 52.0
	var base: float = clampf((feet - 40.0 - CHANGE.y) / 300.0, 0.7, 1.3)
	var hs: float = base * _hero_scale / 1.05
	_anchor.position = Vector2(cx, feet - 4.0)
	_anchor.scale = Vector2(hs, hs)
	var no_torches: Array[Vector2] = []
	_back.place(Vector2(cx, feet + 6.0), base * 1.25, no_torches)
	_front.place(Vector2(cx, feet + 6.0), base * 1.25, no_torches)
	_plate.position = Vector2(cx - PLATE.x * 0.5, stage_h + 8.0)
	_plate.size = PLATE
	stats_btn.position = Vector2(cx - PLATE.x * 0.5 - SIDE_W + 4.0, stage_h + 10.0)
	stats_btn.size = Vector2(SIDE_W, PLATE.y - 4.0)
	skills_btn.position = Vector2(cx + PLATE.x * 0.5 - 4.0, stage_h + 10.0)
	skills_btn.size = Vector2(SIDE_W, PLATE.y - 4.0)
	story_btn.position = Vector2(w - EDGE - CELL - GAP - STORY_BTN, top)
	story_btn.size = Vector2(STORY_BTN, STORY_BTN)
