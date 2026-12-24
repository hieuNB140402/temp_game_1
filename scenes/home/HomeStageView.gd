class_name HomeStageView
extends Control
## The Home screen (no bottom navigation since 2026-12-24). DAILY and QUESTS in the top corners with TODAY between them and the next goal under it, the chosen hero (changed on the HERO
## screen only) on a runed dais between two torches (HomeScenery), and under it one block with common edges (WIDE), the most used lowest,
## by the thumb: the name between the AFK chest and SKILLS, the four screens, the stage banner with the CURSED tab, and PLAY.

signal daily_pressed
signal quests_pressed
signal afk_pressed
signal tab_pressed(tab_name: String)
signal skills_pressed
signal stage_step(dir: int)
signal play_pressed
signal cursed_pressed

const ACTOR_SCENE: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const SIDE: Vector2 = Vector2(184.0, 176.0)
const TABS: Dictionary = {"SHOP": "nav_shop", "HERO": "nav_hero", "MODES": "nav_modes", "ARCHIVE": "nav_talents"}   # screen -> its icon
const WIDE: float = 900.0         # the common width of everything under the hero
const END: float = 146.0          # AFK and SKILLS, on the two ends of the name plate
const PLATE: Vector2 = Vector2(WIDE - END * 2.0 + 8.0, 136.0)
const HERO_SIZE: float = 0.8   # the hero and his dais against the room there is (owner, 2026-12-24: smaller)
const TAB_H: float = 172.0
const TAB_GAP: float = 12.0
const BANNER: Vector2 = Vector2(WIDE, 124.0)
const PLAY_H: float = 146.0
const TAB_TOUCH: float = 96.0      # a hanging tab is this tall to the finger; the part over the plate above is not drawn
const TORCHES: Array[Vector2] = [Vector2(176.0, 800.0), Vector2(962.0, 780.0)]   # on the pillars of bg_home.png (1080 x 1920)
const MOON: Vector2 = Vector2(668.0, 548.0)   # in the gap of its broken vault, clear of the strips above

var hero_preview: UnitActor
var hero_name_lbl: Label
var hero_role_lbl: Label
var stage_lbl: Label
var daily_btn: HomeIconButton

var tabs: Dictionary = {}   # screen -> its button
var today: TodayStrip
var next_goal: NextGoalBar
var quests_btn: HomeIconButton
var _back: HomeScenery
var _front: HomeScenery
var _hero_anchor: Node2D
var _plate: PanelContainer
var _skills_btn: HomeIconButton
var _afk_tab: HomeIconButton
var _banner: PanelContainer
var _tags: HBoxContainer
var _play: Button
var _cursed: CursedButton   # under the banner on a cleared stage (Cursed Expedition)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_back = HomeScenery.new()
	add_child(_back)
	_hero_anchor = Node2D.new()
	add_child(_hero_anchor)
	hero_preview = ACTOR_SCENE.instantiate() as UnitActor
	_hero_anchor.add_child(hero_preview)
	_front = HomeScenery.new()
	_front.front = true
	add_child(_front)
	daily_btn = _side_button(self, "DailyBtn", "daily", "DAILY", daily_pressed)
	quests_btn = _side_button(self, "QuestsBtn", "quests", "QUESTS", quests_pressed)
	today = TodayStrip.new()
	add_child(today)
	next_goal = NextGoalBar.new()
	add_child(next_goal)
	for id: String in TABS: _tab_button(self, id)
	_build_plate()
	_build_banner()
	_build_play()
	resized.connect(_relayout)
	_relayout()


func _side_button(parent: Control, node_name: String, icon: String, text: String, sig: Signal, px: int = 118) -> HomeIconButton:
	var b := HomeIconButton.new()
	b.name = node_name
	b.icon_name = icon
	b.caption = text
	b.icon_px = px
	b.font_size = 19
	b.frame_name = "slate"
	if not sig.is_null(): b.pressed.connect(func() -> void: sig.emit())
	parent.add_child(b)
	return b


func _tab_button(parent: Control, id: String) -> void:
	tabs[id] = _side_button(parent, "%sBtn" % id.capitalize(), str(TABS[id]), id, Signal())
	(tabs[id] as HomeIconButton).pressed.connect(func() -> void: tab_pressed.emit(id))


## A reward or a point to spend waits on that screen.
func set_dot(id: String, on: bool) -> void: (tabs[id] as HomeIconButton).dot.visible = on


func _build_plate() -> void:
	_plate = PanelContainer.new()
	_plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_plate.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", -4)
	_plate.add_child(vb)
	hero_name_lbl = _text("", 43, UiKit.GOLD)
	hero_name_lbl.name = "HeroTitleLbl"
	hero_name_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hero_name_lbl.clip_text = true
	vb.add_child(hero_name_lbl)
	hero_role_lbl = _text("", 28, UiKit.CYAN)
	hero_role_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	vb.add_child(hero_role_lbl)
	add_child(_plate)
	_afk_tab = _side_button(self, "AfkTabBtn", "chest", "", afk_pressed, 76)
	_skills_btn = _side_button(self, "SkillsBtn", "skills_up", "SKILLS", skills_pressed, 84)
	_afk_tab.icon_view.offset_top -= 14.0; _afk_tab.icon_view.offset_bottom -= 14.0   # the amount stands under the chest
	_afk_tab.sub_label.add_theme_font_size_override("font_size", 24)


func _text(txt: String, size: int, col: Color) -> Label:
	var l := Label.new()
	l.text = txt
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, size, col, 6)
	return l


func _build_banner() -> void:
	_cursed = CursedButton.new()   # under the banner in the tree, like the AFK tab under the plate
	_cursed.visible = false
	_cursed.pressed.connect(func() -> void: cursed_pressed.emit())
	add_child(_cursed)
	_banner = PanelContainer.new()
	_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_banner.add_theme_stylebox_override("panel", HomeChrome.make("banner"))
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 14)
	_banner.add_child(hb)
	var mid := VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	mid.add_theme_constant_override("separation", 0)
	stage_lbl = _text("", 33, UiKit.CREAM)
	stage_lbl.name = "StageLabel"
	stage_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stage_lbl.clip_text = true
	mid.add_child(stage_lbl)
	_tags = HBoxContainer.new()
	_tags.alignment = BoxContainer.ALIGNMENT_CENTER
	_tags.add_theme_constant_override("separation", 10)
	mid.add_child(_tags)
	for pair: Array in [[-1, "PrevStageBtn"], [0, ""], [1, "NextStageBtn"]]:
		if int(pair[0]) == 0:
			hb.add_child(mid)
			continue
		var b: Button = HomeChrome.arrow(int(pair[0]), str(pair[1]))
		b.custom_minimum_size = Vector2(96.0, 96.0)
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.pressed.connect(func() -> void: stage_step.emit(int(pair[0])))
		hb.add_child(b)
	for c: Control in [hb, mid, _tags]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_banner)


func _build_play() -> void:
	_play = Button.new()
	_play.name = "PlayBtn"
	_play.focus_mode = Control.FOCUS_NONE
	HomeChrome.states(_play, "play")
	UiLive.breathe(_play)
	UiLive.embers(_play)
	UiLive.shine(_play, 0.0, 20.0)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 20)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_play.add_child(hb)
	hb.add_child(UiKit.icon_rect("swords", 104))
	var lbl := Label.new()
	lbl.text = "PLAY"
	lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(lbl, "heading", Color("ffe08a"))
	lbl.add_theme_font_size_override("font_size", 92)
	lbl.add_theme_color_override("font_outline_color", Color("5a1c05"))
	lbl.add_theme_constant_override("outline_size", 14)
	lbl.add_theme_constant_override("shadow_offset_y", 6)
	hb.add_child(lbl)
	_play.pressed.connect(func() -> void: play_pressed.emit())
	add_child(_play)


## The stage banner; `curse_mark` (best Curse count, 0-3) adds violet skulls; `cursed` shows the CURSED tab under the banner.
func set_stage(title: String, boss: bool, mutator: String, curse_mark: int = 0, cursed: bool = false) -> void:
	stage_lbl.text = title
	UiKit.fit_font(stage_lbl, 620.0, 33)   # the banner holds 632 px: a long Vietnamese name gets a smaller size
	for c: Node in _tags.get_children():
		c.queue_free()
	if boss:
		_add_tag("skull", "BOSS", UiKit.EMBER)
	if mutator == "POISON_MIASMA":
		_add_tag("drop", "POISON", Color(0.5, 0.95, 0.55))
	elif mutator == "BLIND_FOG":
		_add_tag("fog", "FOG", UiKit.CYAN)
	elif mutator == "HOLLOW_MOON":
		_add_tag("st_moon_dark", "MOON", Color("b9a4f0"))
	elif mutator == "BLACK_FLAME":
		_add_tag("st_black_fire", "BLACK SUN", Color("ff8a5c"))
	CursedButton.add_marks(_tags, curse_mark)
	_tags.visible = _tags.get_child_count() > 0
	_cursed.visible = cursed


## A gift waits: the dot and the reward gold on DAILY, its light held low like a candle.
func set_daily(waits: bool) -> void:
	daily_btn.dot.visible = waits
	daily_btn.set_ready(waits)
	daily_btn.self_modulate = Color(0.74, 0.66, 0.56) if waits else Color.WHITE


## The AFK chest's waiting gold: the amount on the chest beside the name, dimmed while there is none.
func set_afk(gold: int) -> void:
	_afk_tab.set_sub_text("+%s" % UiKit.fmt_int(gold))
	_afk_tab.sub_label.modulate = Color.WHITE if gold > 0 else Color(0.62, 0.62, 0.68)


func _add_tag(icon: String, text: String, col: Color) -> void:
	_tags.add_child(UiKit.icon_rect(icon, 44))
	_tags.add_child(_text(text, 25, col))


func _relayout() -> void:
	var w: float = size.x
	var h: float = size.y
	var cx: float = w * 0.5
	daily_btn.position = Vector2(18.0, 22.0)
	quests_btn.position = Vector2(w - 18.0 - SIDE.x, 22.0)
	daily_btn.size = SIDE; quests_btn.size = SIDE
	today.position = Vector2(18.0 + SIDE.x + 12.0, 22.0)
	today.size = Vector2(w - 2.0 * today.position.x, SIDE.y)
	next_goal.position = Vector2(18.0, 22.0 + SIDE.y + 12.0)
	next_goal.size = Vector2(w - 36.0, 104.0)
	var play_top: float = h - PLAY_H - 44.0
	var banner_top: float = play_top - 10.0 - CursedButton.SHOWN - BANNER.y
	var tabs_top: float = banner_top - 16.0 - TAB_H
	var plate_top: float = tabs_top - 14.0 - PLATE.y
	var hs: float = clampf((plate_top - 252.0) / 330.0, 0.85, 1.75) * HERO_SIZE
	var feet_y: float = clampf(plate_top - 84.0 * hs, 380.0, h * 0.64)   # the dais stands just over the plate; on a very tall screen it stops rising at 64 %
	_hero_anchor.position = Vector2(cx, feet_y - 4.0)
	_hero_anchor.scale = Vector2(hs, hs)
	_place_scenery(Vector2(cx, feet_y + 6.0), hs)
	_plate.position = Vector2(cx - PLATE.x * 0.5, plate_top)
	_plate.size = PLATE
	_afk_tab.position = Vector2(cx - WIDE * 0.5, plate_top)
	_skills_btn.position = Vector2(cx + WIDE * 0.5 - END, plate_top)
	_afk_tab.size = Vector2(END, PLATE.y); _skills_btn.size = Vector2(END, PLATE.y)
	var tab_w: float = (WIDE - TAB_GAP * 3.0) / 4.0
	var x: float = cx - WIDE * 0.5
	for b: HomeIconButton in tabs.values():
		b.position = Vector2(x, tabs_top); b.size = Vector2(tab_w, TAB_H)
		x += tab_w + TAB_GAP
	_banner.position = Vector2(cx - BANNER.x * 0.5, banner_top)
	_banner.size = BANNER
	_cursed.position = Vector2(cx - CursedButton.WIDTH * 0.5, banner_top + BANNER.y - _cursed.hang - 4.0)
	_cursed.size = Vector2(CursedButton.WIDTH, TAB_TOUCH)
	_play.position = Vector2(cx - WIDE * 0.5, play_top)
	_play.size = Vector2(WIDE, PLAY_H)


## The dais under the hero, and the torches on the background's pillars: the art covers the screen (keep-aspect), so its
## pillars are found through the same scale; a torch that would fall off screen is pulled back to the edge.
func _place_scenery(feet: Vector2, hs: float) -> void:
	var vp: Vector2 = get_viewport_rect().size
	var s: float = maxf(vp.x / 1080.0, vp.y / 1920.0)
	var pts: Array[Vector2] = []
	for t: Vector2 in TORCHES:
		var on_screen: Vector2 = vp * 0.5 + (t - Vector2(540.0, 960.0)) * s
		on_screen.x = clampf(on_screen.x, 92.0 * s, vp.x - 92.0 * s)   # room for its iron
		pts.append(on_screen - global_position)
	_back.moon = vp * 0.5 + (MOON - Vector2(540.0, 960.0)) * s - global_position
	_back.moon_r = 66.0 * s
	_back.wall = load("res://assets/sprites/backgrounds/bg_home.png") as Texture2D
	_back.wall_rect = Rect2(vp * 0.5 - Vector2(540.0, 960.0) * s - global_position, Vector2(1080.0, 1920.0) * s)
	_back.place(feet, hs, pts)
	_front.place(feet, hs, pts)
