class_name HeroStage
extends Control
## The HERO screen's hall (PLAN Task 20.85): the hero large on the dais under the CHANGE HERO button (the list of heroes, HeroPicker), what he wears
## down the left side, the three Relics and his story down the right, his name and level under him, and lowest STATS and SKILLS (HomeSlab).
## A tap on a slot is `slot_pressed`; the tab decides what it means.

signal slot_pressed(slot: String)
signal stats_pressed
signal skills_pressed
signal story_pressed
signal change_pressed

const ACTOR_SCENE: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const EDGE: float = 18.0
const GAP: float = 16.0
const CELL: Vector2 = Vector2(112.0, 158.0)   # the side slots: smallest and largest
const HEAD_H: float = 40.0                    # GEAR and RELICS over the columns
const CHANGE: Vector2 = Vector2(440.0, 100.0)
const NAME_H: float = 152.0                   # the name, the archetype and the level bar
const SLAB_H: float = 130.0

var preview: UnitActor
var art: HeroArt
var gear: Dictionary = {}   # slot -> GearCell
var gear_dots: Dictionary = {}   # slot -> its red dot: free, and a piece in the bag fits
var relics: RelicSlots
var stats_btn: HomeSlab
var skills_btn: HomeSlab
var story_btn: HomeIconButton
var change_btn: SlateButton

var _back: HomeScenery
var _front: HomeScenery
var _anchor: Node2D
var _name_lbl: Label
var _role_lbl: Label
var _gear_lbl: Label
var _relic_lbl: Label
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
	art = HeroArt.attach(self, [_anchor, _front, _back] as Array[CanvasItem])
	for slot: String in GearInfo.SLOTS:
		var cell := GearCell.new()
		cell.name = "Slot_%s" % slot
		cell.pressed.connect(func() -> void: slot_pressed.emit(slot))
		cell.set_empty(slot)
		add_child(cell)
		gear[slot] = cell
		gear_dots[slot] = RedDot.on(cell, false)
	relics = RelicSlots.new()
	relics.add_theme_constant_override("separation", int(GAP))
	add_child(relics)
	_build_words()
	resized.connect(_relayout)
	_relayout()
	_rest_unseen()


## The screen is built with Home and stays hidden until it is opened: its hero does not move meanwhile.
func _notification(what: int) -> void:
	if what == NOTIFICATION_VISIBILITY_CHANGED: _rest_unseen()


func _rest_unseen() -> void:
	if preview != null: preview.process_mode = Node.PROCESS_MODE_INHERIT if is_visible_in_tree() else Node.PROCESS_MODE_DISABLED


func _build_words() -> void:
	_name_lbl = _text("", 54, UiTokens.GOLD_LIGHT)
	UiTokens.style(_name_lbl, "title", UiTokens.GOLD_LIGHT)
	_name_lbl.name = "HeroNameLbl"
	_role_lbl = _text("", 28, UiKit.CYAN)
	_level_bar = LevelBar.make(24, 20.0)
	_gear_lbl = _text("GEAR", 24, UiKit.GOLD)
	_relic_lbl = _text("RELICS", 24, UiKit.GOLD)
	for c: Control in [_name_lbl, _role_lbl, _level_bar, _gear_lbl, _relic_lbl]: add_child(c)
	stats_btn = _slab("StatsBtn", "stats_up", "STATS", stats_pressed)
	skills_btn = _slab("SkillsBtn", "skills_up", "SKILLS", skills_pressed)
	story_btn = HomeIconButton.new()
	story_btn.name = "StoryBtn"
	story_btn.icon_name = "story"
	story_btn.caption = "STORY"
	story_btn.icon_px = 96
	story_btn.font_size = 18
	story_btn.frame_name = "slate"
	story_btn.pressed.connect(story_pressed.emit)
	add_child(story_btn)
	change_btn = SlateButton.new().setup("CHANGE HERO", "helmet", "play", 30)
	change_btn.name = "ChangeHeroBtn"
	change_btn.pressed.connect(change_pressed.emit)
	add_child(change_btn)


func _slab(node_name: String, icon: String, caption: String, sig: Signal) -> HomeSlab:
	var b := HomeSlab.new(node_name, icon, caption)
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


## The hero on show: his picture on the dais (`locked`: only on trial, so no level shows), his name and archetype, and what STATS and SKILLS hold.
func set_hero(hero: Dictionary, locked: bool, stats: Dictionary = {}, skills: int = 0, slots: int = 0) -> void:
	var hid: String = str(hero.get("id", ""))
	if hid != _hero_id:
		_hero_id = hid
		preview.setup_unit(hid, true, false)
		art.show_hero(hid)
	_hero_scale = float(hero.get("showcaseScale", 1.05))   # heroes.json: a taller hero is drawn smaller
	_name_lbl.text = Loc.up(str(hero.get("name", "")))
	_role_lbl.text = str(hero.get("archetype", ""))
	story_btn.visible = hero.has("story")
	_level_bar.visible = not locked
	var points: int = 0 if locked else HeroLevels.free_points(hid)
	stats_btn.dot.visible = points > 0
	stats_btn.set_ready(points > 0)
	stats_btn.sub_label.text = Loc.t("Points to spend: %d") % points if points > 0 else "HP %s  ATK %s" % [UiKit.fmt_int(int(stats.get("maxHp", 0))), UiKit.fmt_int(int(stats.get("attack", 0)))]
	skills_btn.sub_label.text = "%d / %d" % [skills, slots]
	skills_btn.dot.visible = not locked and HeroWaits.skill(hid)
	if not locked: _level_bar.show_xp(HeroLevels.progress(hid))
	_relayout()


## `items` maps a slot to the item in it ({} when free); `bag` is everything the player owns.
func set_gear(items: Dictionary, bag: Array = []) -> void:
	var fits: Dictionary = {}
	for it: Dictionary in bag: fits[GearInfo.slot_of(it)] = true
	for slot: String in GearInfo.SLOTS:
		var cell: GearCell = gear[slot] as GearCell
		var item: Dictionary = items.get(slot, {}) as Dictionary
		(gear_dots[slot] as Control).visible = item.is_empty() and fits.has(slot)
		if item.is_empty():
			cell.set_empty(slot)
		else:
			cell.set_item(item)


## The side slots take the height there is; the hero stands between them, his dais just over his name.
func _relayout() -> void:
	if change_btn == null:
		return
	var w: float = size.x
	var cx: float = w * 0.5
	var slab_y: float = size.y - SLAB_H
	var slab_w: float = (w - EDGE * 2.0 - GAP) * 0.5
	stats_btn.position = Vector2(EDGE, slab_y); stats_btn.size = Vector2(slab_w, SLAB_H)
	skills_btn.position = Vector2(EDGE + slab_w + GAP, slab_y); skills_btn.size = Vector2(slab_w, SLAB_H)
	var name_y: float = slab_y - NAME_H - 6.0
	_name_lbl.position = Vector2(cx - 340.0, name_y); _name_lbl.size = Vector2(680.0, 66.0)
	UiKit.fit_font(_name_lbl, 660.0, 54, 34)
	_role_lbl.position = Vector2(cx - 300.0, name_y + 66.0); _role_lbl.size = Vector2(600.0, 38.0)
	_level_bar.position = Vector2(cx - 250.0, name_y + 106.0); _level_bar.size = Vector2(500.0, 36.0)
	var cell: float = roundf(clampf((name_y + 60.0 - HEAD_H - GAP * 3.0) / 4.0, CELL.x, CELL.y))
	var right: float = w - EDGE - cell
	_gear_lbl.position = Vector2(EDGE - 10.0, 0.0); _gear_lbl.size = Vector2(cell + 20.0, HEAD_H - 4.0)
	_relic_lbl.position = Vector2(right - 10.0, 0.0); _relic_lbl.size = Vector2(cell + 20.0, HEAD_H - 4.0)
	var i: int = 0
	for slot: GearCell in gear.values():
		slot.position = Vector2(EDGE, HEAD_H + float(i) * (cell + GAP)); slot.size = Vector2(cell, cell)
		i += 1
	relics.position = Vector2(right, HEAD_H); relics.size = Vector2(cell, cell * 3.0 + GAP * 2.0)
	story_btn.position = Vector2(right, HEAD_H + 3.0 * (cell + GAP)); story_btn.size = Vector2(cell, cell)
	change_btn.position = Vector2(cx - CHANGE.x * 0.5, 0.0); change_btn.size = CHANGE
	var placed: bool = name_y > 300.0 and w > 300.0   # before the tab has its size there is no stage to draw the dais on
	if not HeroArt.painted():
		_back.visible = placed
		_front.visible = placed
	art.place(Rect2(0.0, CHANGE.y - 26.0, w, name_y + 78.0 - CHANGE.y), 220.0, Vector2(cx + CHANGE.x * 0.5 + 18.0, 0.0))
	var base: float = clampf((name_y - CHANGE.y - 20.0) / 420.0, 0.7, 1.4)
	var feet: float = name_y - 78.0 * base
	var hs: float = base * _hero_scale * 1.2
	_anchor.position = Vector2(cx, feet - 4.0)
	_anchor.scale = Vector2(hs, hs)
	var no_torches: Array[Vector2] = []
	_back.place(Vector2(cx, feet + 6.0), base * 1.2, no_torches)
	_front.place(Vector2(cx, feet + 6.0), base * 1.2, no_torches)
