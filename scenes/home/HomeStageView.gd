class_name HomeStageView
extends Control
## Home centre stage, laid out as the owner's mock-up (2026-12-21): side columns (Daily / Quests | AFK), the hero on a
## runed dais between two torches (HomeScenery), the name plate with SKILLS on its end and the AFK tab hanging under it, the
## stage banner with boss / mutator tags and the CURSED tab under it, and PLAY. All positions derive from the view size.

signal daily_pressed
signal quests_pressed
signal afk_pressed
signal hero_step(dir: int)
signal skills_pressed
signal stage_step(dir: int)
signal play_pressed
signal cursed_pressed

const ACTOR_SCENE: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const SIDE: Vector2 = Vector2(164.0, 160.0)
const PLATE: Vector2 = Vector2(620.0, 132.0)
const BANNER: Vector2 = Vector2(900.0, 124.0)
const PLAY_H: float = 146.0
const TAB_TOUCH: float = 96.0      # a hanging tab is this tall to the finger; the part over the plate above is not drawn
const AFK_SHOWN: float = 70.0
const TORCHES: Array[Vector2] = [Vector2(176.0, 800.0), Vector2(962.0, 780.0)]   # on the pillars of bg_home.png (1080 x 1920)
const MOON: Vector2 = Vector2(668.0, 470.0)   # in the gap of its broken vault

var hero_preview: UnitActor
var hero_name_lbl: Label
var hero_role_lbl: Label
var stage_lbl: Label
var daily_btn: HomeIconButton
var afk_btn: HomeIconButton

var _left: VBoxContainer
var _right: VBoxContainer
var _back: HomeScenery
var _front: HomeScenery
var _hero_anchor: Node2D
var _tap: Button
var _prev_hero: Button
var _next_hero: Button
var _plate: PanelContainer
var _skills_btn: HomeIconButton
var _afk_tab: HomeChrome.HangTab
var _afk_amount: Label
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
	_left = _column()
	daily_btn = _side_button(_left, "DailyBtn", "gift", "DAILY", daily_pressed)
	_side_button(_left, "QuestsBtn", "scroll", "QUESTS", quests_pressed)
	_right = _column()
	afk_btn = _side_button(_right, "AfkBtn", "chest", "AFK", afk_pressed)
	_tap = Button.new()
	_tap.name = "HeroTapBtn"
	_tap.flat = true
	ButtonKit.card(_tap, "an invisible tap target over the hero")
	_tap.focus_mode = Control.FOCUS_NONE
	_tap.pressed.connect(func() -> void: hero_step.emit(1))
	add_child(_tap)
	_prev_hero = HomeChrome.arrow(-1, "PrevHeroBtn")
	_next_hero = HomeChrome.arrow(1, "NextHeroBtn")
	for b: Button in [_prev_hero, _next_hero]:
		b.pressed.connect(func() -> void: hero_step.emit(-1 if b == _prev_hero else 1))
		add_child(b)
	var many: bool = (get_tree().root.get_node("DataManager").call("get_all_heroes") as Array).size() > 1   # one hero in the game: nothing to step through
	_prev_hero.visible = many; _next_hero.visible = many
	_build_plate()
	_build_banner()
	_build_play()
	resized.connect(_relayout)
	_relayout()


func _column() -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 24)
	add_child(v)
	return v


func _side_button(parent: Control, node_name: String, icon: String, text: String, sig: Signal) -> HomeIconButton:
	var b := HomeIconButton.new()
	b.name = node_name
	b.icon_name = icon
	b.caption = text
	b.icon_px = 84
	b.font_size = 24
	b.frame_name = "slate"
	b.custom_minimum_size = SIDE
	b.pressed.connect(func() -> void: sig.emit())
	parent.add_child(b)
	return b


func _build_plate() -> void:
	_afk_tab = HomeChrome.HangTab.new()   # under the plate in the tree: the plate's rim lies over the tab's top edge
	_afk_tab.name = "AfkTabBtn"
	_afk_tab.hang = TAB_TOUCH - AFK_SHOWN
	_afk_tab.row.add_child(UiKit.icon_rect("chest", 52))
	_afk_tab.row.add_child(_text("AFK  •", 30, UiKit.CREAM))
	_afk_amount = _text("+0", 30, UiKit.GOLD)
	_afk_tab.row.add_child(_afk_amount)
	_afk_tab.pressed.connect(func() -> void: afk_pressed.emit())
	add_child(_afk_tab)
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
	_skills_btn = HomeIconButton.new()
	_skills_btn.name = "SkillsBtn"
	_skills_btn.icon_name = "swords"
	_skills_btn.caption = "SKILLS"
	_skills_btn.icon_px = 64
	_skills_btn.font_size = 24
	_skills_btn.frame_name = "slate"
	_skills_btn.pressed.connect(func() -> void: skills_pressed.emit())
	add_child(_skills_btn)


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
	UiKit.fit_font(stage_lbl, 646.0, 33)   # the banner holds 648 px: a long Vietnamese name gets a smaller size
	for c: Node in _tags.get_children():
		c.queue_free()
	if boss:
		_add_tag("skull", "BOSS", UiKit.EMBER)
	if mutator == "POISON_MIASMA":
		_add_tag("drop", "POISON", Color(0.5, 0.95, 0.55))
	elif mutator == "BLIND_FOG":
		_add_tag("fog", "FOG", UiKit.CYAN)
	CursedButton.add_marks(_tags, curse_mark)
	_tags.visible = _tags.get_child_count() > 0
	_cursed.visible = cursed


## The AFK chest's waiting gold: the amount on the tab under the name plate, and a gold AFK button while there is any.
func set_afk(gold: int) -> void:
	_afk_amount.text = "+%s" % UiKit.fmt_int(gold)
	afk_btn.set_ready(gold > 0)


func _add_tag(icon: String, text: String, col: Color) -> void:
	_tags.add_child(UiKit.icon_rect(icon, 44))
	_tags.add_child(_text(text, 25, col))


func _relayout() -> void:
	var w: float = size.x
	var h: float = size.y
	var cx: float = w * 0.5
	_left.position = Vector2(18.0, 140.0)
	_right.position = Vector2(w - 18.0 - SIDE.x, 140.0)
	var play_top: float = h - PLAY_H - 18.0
	var banner_top: float = play_top - 10.0 - CursedButton.SHOWN - BANNER.y
	var plate_top: float = banner_top - 18.0 - AFK_SHOWN - PLATE.y
	var feet_y: float = clampf(plate_top - 122.0, 380.0, h * 0.64)   # the dais stands just over the plate; on a very tall screen it stops rising at 64 %
	var hs: float = clampf((feet_y - 130.0) / 330.0, 0.85, 1.5)
	_hero_anchor.position = Vector2(cx, feet_y - 4.0)
	_hero_anchor.scale = Vector2(hs, hs)
	_place_scenery(Vector2(cx, feet_y + 6.0), hs)
	_tap.position = Vector2(cx - 200.0, feet_y - 300.0 * hs)
	_tap.size = Vector2(400.0, 320.0 * hs)
	for pair: Array in [[_prev_hero, cx - 322.0], [_next_hero, cx + 322.0 - 96.0]]:
		var b: Button = pair[0] as Button
		b.position = Vector2(float(pair[1]), feet_y - 170.0 * hs * 0.8)
		b.size = Vector2(96.0, 124.0)
	_plate.position = Vector2(cx - PLATE.x * 0.5, plate_top)
	_plate.size = PLATE
	_skills_btn.position = Vector2(cx + PLATE.x * 0.5 - 4.0, plate_top + 2.0)
	_skills_btn.size = Vector2(136.0, PLATE.y - 4.0)
	_afk_tab.position = Vector2(cx - 180.0, plate_top + PLATE.y - _afk_tab.hang - 4.0)
	_afk_tab.size = Vector2(360.0, TAB_TOUCH)
	_banner.position = Vector2(cx - BANNER.x * 0.5, banner_top)
	_banner.size = BANNER
	_cursed.position = Vector2(cx - CursedButton.WIDTH * 0.5, banner_top + BANNER.y - _cursed.hang - 4.0)
	_cursed.size = Vector2(CursedButton.WIDTH, TAB_TOUCH)
	_play.position = Vector2(cx - PLATE.x * 0.5, play_top)
	_play.size = Vector2(PLATE.x, PLAY_H)


## The dais under the hero, and the torches on the background's pillars: the art covers the screen (keep-aspect), so its
## pillars are found through the same scale; a torch that would fall off screen is pulled back to the edge.
func _place_scenery(feet: Vector2, hs: float) -> void:
	var vp: Vector2 = get_viewport_rect().size
	var s: float = maxf(vp.x / 1080.0, vp.y / 1920.0)
	var pts: Array[Vector2] = []
	for t: Vector2 in TORCHES:
		var on_screen: Vector2 = vp * 0.5 + (t - Vector2(540.0, 960.0)) * s
		on_screen.x = clampf(on_screen.x, 70.0, vp.x - 70.0)
		pts.append(on_screen - global_position)
	_back.moon = vp * 0.5 + (MOON - Vector2(540.0, 960.0)) * s - global_position
	_back.moon_r = 66.0 * s
	_back.place(feet, hs, pts)
	_front.place(feet, hs, pts)
