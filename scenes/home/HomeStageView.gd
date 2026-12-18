class_name HomeStageView
extends Control
## Home centre stage: logo, side columns (Daily / Quests / Ads | Packs / AFK), hero on a runed podium, name plate,
## stage banner with boss/mutator tags and the PLAY button. All positions derive from the view size (portrait-adaptive).

signal daily_pressed
signal quests_pressed
signal ads_pressed
signal packs_pressed
signal afk_pressed
signal hero_step(dir: int)
signal skills_pressed
signal stage_step(dir: int)
signal play_pressed
signal cursed_pressed

const ACTOR_SCENE: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const SIDE_W: float = 184.0
const SIDE_H: float = 176.0

var hero_preview: UnitActor
var hero_name_lbl: Label
var hero_role_lbl: Label
var stage_lbl: Label
var daily_btn: HomeIconButton
var afk_btn: HomeIconButton

var _logo: Label
var _left: VBoxContainer
var _right: VBoxContainer
var _hero_anchor: Node2D
var _tap: Button
var _prev_hero: Button
var _next_hero: Button
var _plate: PanelContainer
var _skills_btn: HomeIconButton
var _banner: PanelContainer
var _tags: HBoxContainer
var _play: Button
var _cursed: CursedButton   # beside PLAY on a cleared stage (Cursed Expedition)
var _podium: Vector2 = Vector2(540.0, 600.0)
var _clock: float = 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_logo = Label.new()
	_logo.text = "BLADE PULSE"
	_logo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(_logo, "display", UiTokens.GOLD_LIGHT)
	_logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_logo)
	_left = _column()
	daily_btn = _side_button(_left, "DailyBtn", "gift", "DAILY")
	_side_button(_left, "QuestsBtn", "scroll", "QUESTS")
	_side_button(_left, "FreeAdsBtn", "ad", "FREE ADS")
	_right = _column()
	_side_button(_right, "IapBtn", "bag", "PACKS")
	afk_btn = _side_button(_right, "AfkBtn", "chest", "AFK")
	daily_btn.pressed.connect(func() -> void: daily_pressed.emit())
	(_left.get_node("QuestsBtn") as Button).pressed.connect(func() -> void: quests_pressed.emit())
	(_left.get_node("FreeAdsBtn") as Button).pressed.connect(func() -> void: ads_pressed.emit())
	(_right.get_node("IapBtn") as Button).pressed.connect(func() -> void: packs_pressed.emit())
	afk_btn.pressed.connect(func() -> void: afk_pressed.emit())
	_hero_anchor = Node2D.new()
	add_child(_hero_anchor)
	hero_preview = ACTOR_SCENE.instantiate() as UnitActor
	_hero_anchor.add_child(hero_preview)
	_tap = Button.new()
	_tap.name = "HeroTapBtn"
	_tap.flat = true
	_tap.focus_mode = Control.FOCUS_NONE
	_tap.pressed.connect(func() -> void: hero_step.emit(1))
	add_child(_tap)
	_prev_hero = _chevron_button(-1, "PrevHeroBtn")
	_next_hero = _chevron_button(1, "NextHeroBtn")
	_prev_hero.pressed.connect(func() -> void: hero_step.emit(-1))
	_next_hero.pressed.connect(func() -> void: hero_step.emit(1))
	var many: bool = (get_tree().root.get_node("DataManager").call("get_all_heroes") as Array).size() > 1   # one hero in the game: nothing to step through
	_prev_hero.visible = many; _next_hero.visible = many
	_build_plate()
	_build_banner()
	_build_play()
	resized.connect(_relayout)
	_relayout()


func _process(delta: float) -> void:
	if visible:
		_clock += delta
		queue_redraw()


func _column() -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 14)
	add_child(v)
	return v


func _side_button(parent: Control, node_name: String, icon: String, text: String) -> HomeIconButton:
	var b := HomeIconButton.new()
	b.name = node_name
	b.icon_name = icon
	b.caption = text
	b.icon_px = 72
	b.font_size = 22
	b.custom_minimum_size = Vector2(SIDE_W, SIDE_H)
	parent.add_child(b)
	return b


func _chevron_button(dir: int, node_name: String) -> Button:
	var b := Button.new()
	b.name = node_name
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_stylebox_override("normal", UiKit.frame_box("btn"))
	b.add_theme_stylebox_override("hover", UiKit.frame_box("btn"))
	b.add_theme_stylebox_override("pressed", UiKit.frame_box("btn_press"))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	var t := TextureRect.new()
	t.texture = UiKit.chevron(dir)
	t.texture_filter = UiKit.ICON_FILTER
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	t.offset_left = 18.0; t.offset_right = -18.0; t.offset_top = 16.0; t.offset_bottom = -16.0
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(t)
	add_child(b)
	return b


func _build_plate() -> void:
	_plate = PanelContainer.new()
	_plate.add_theme_stylebox_override("panel", UiKit.frame_box("panel"))
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	_plate.add_child(vb)
	hero_name_lbl = Label.new()
	hero_name_lbl.name = "HeroTitleLbl"
	hero_name_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(hero_name_lbl, 42, UiKit.GOLD, 8)
	vb.add_child(hero_name_lbl)
	hero_role_lbl = Label.new()
	hero_role_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(hero_role_lbl, 26, UiKit.CYAN, 5)
	vb.add_child(hero_role_lbl)
	add_child(_plate)
	_skills_btn = HomeIconButton.new()
	_skills_btn.name = "SkillsBtn"
	_skills_btn.icon_name = "star"
	_skills_btn.caption = "SKILLS"
	_skills_btn.icon_px = 48
	_skills_btn.font_size = 20
	_skills_btn.pressed.connect(func() -> void: skills_pressed.emit())
	add_child(_skills_btn)


func _build_banner() -> void:
	_banner = PanelContainer.new()
	_banner.add_theme_stylebox_override("panel", UiKit.frame_box("panel"))
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 14)
	_banner.add_child(hb)
	var prev: Button = _chevron_button(-1, "PrevStageBtn")
	remove_child(prev)
	prev.custom_minimum_size = Vector2(96.0, 96.0)
	prev.pressed.connect(func() -> void: stage_step.emit(-1))
	hb.add_child(prev)
	var mid := VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(mid)
	stage_lbl = Label.new()
	stage_lbl.name = "StageLabel"
	stage_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stage_lbl.clip_text = true
	UiKit.style_label(stage_lbl, 32, UiKit.CREAM, 6)
	mid.add_child(stage_lbl)
	_tags = HBoxContainer.new()
	_tags.alignment = BoxContainer.ALIGNMENT_CENTER
	_tags.add_theme_constant_override("separation", 10)
	mid.add_child(_tags)
	var nxt: Button = _chevron_button(1, "NextStageBtn")
	remove_child(nxt)
	nxt.custom_minimum_size = Vector2(96.0, 96.0)
	nxt.pressed.connect(func() -> void: stage_step.emit(1))
	hb.add_child(nxt)
	add_child(_banner)


func _build_play() -> void:
	_play = Button.new()
	_play.name = "PlayBtn"
	_play.focus_mode = Control.FOCUS_NONE
	_play.theme_type_variation = "BtnPrimary"
	UiLive.breathe(_play)
	UiLive.halo(_play)
	UiLive.embers(_play)
	UiLive.shine(_play)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 22)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_play.add_child(hb)
	hb.add_child(UiKit.icon_rect("sword", 96))
	var lbl := Label.new()
	lbl.text = "PLAY"
	lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(lbl, "display", UiTokens.TEXT)
	hb.add_child(lbl)
	_play.pressed.connect(func() -> void: play_pressed.emit())
	add_child(_play)
	_cursed = CursedButton.new()
	_cursed.visible = false
	_cursed.pressed.connect(func() -> void: cursed_pressed.emit())
	add_child(_cursed)


## The stage banner; `curse_mark` (best Curse count, 0-3) adds violet skulls; `cursed` shows the CURSED button beside PLAY.
func set_stage(title: String, boss: bool, mutator: String, curse_mark: int = 0, cursed: bool = false) -> void:
	stage_lbl.text = title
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
	if _cursed.visible != cursed: _cursed.visible = cursed; _relayout()


func _add_tag(icon: String, text: String, col: Color) -> void:
	_tags.add_child(UiKit.icon_rect(icon, 48))
	var l := Label.new()
	l.text = text
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiKit.style_label(l, 24, col, 5)
	_tags.add_child(l)


func _relayout() -> void:
	var w: float = size.x
	var h: float = size.y
	var cx: float = w * 0.5
	_logo.position = Vector2(0.0, 14.0)
	_logo.size = Vector2(w, 96.0)
	_left.position = Vector2(18.0, 132.0)
	_right.position = Vector2(w - 18.0 - SIDE_W, 132.0)
	var play_h: float = 150.0
	var play_top: float = h - play_h - 20.0
	var banner_top: float = play_top - 120.0 - 18.0
	var plate_top: float = banner_top - 128.0 - 16.0
	var feet_y: float = clampf(h * 0.55, 380.0, plate_top - 130.0)
	_podium = Vector2(cx, feet_y + 8.0)
	_hero_anchor.position = Vector2(cx, feet_y - 4.0)
	var hs: float = clampf((feet_y - 130.0) / 330.0, 0.85, 1.5)
	_hero_anchor.scale = Vector2(hs, hs)
	_tap.position = Vector2(cx - 200.0, feet_y - 300.0 * hs)
	_tap.size = Vector2(400.0, 320.0 * hs)
	for pair: Array in [[_prev_hero, cx - 322.0], [_next_hero, cx + 322.0 - 96.0]]:
		var b: Button = pair[0] as Button
		b.position = Vector2(float(pair[1]), feet_y - 170.0 * hs * 0.8)
		b.size = Vector2(96.0, 130.0)
	_plate.position = Vector2(cx - 330.0, plate_top)
	_plate.size = Vector2(660.0, 128.0)
	_skills_btn.position = Vector2(cx + 346.0, plate_top + 8.0)
	_skills_btn.size = Vector2(120.0, 112.0)
	_banner.position = Vector2(cx - 450.0, banner_top)
	_banner.size = Vector2(900.0, 120.0)
	var cw: float = (CursedButton.SIZE + 16.0) if _cursed.visible else 0.0   # PLAY gives up its right end to CURSED
	_play.position = Vector2(cx - 400.0, play_top)
	_play.size = Vector2(800.0 - cw, play_h)
	_cursed.position = Vector2(cx + 400.0 - CursedButton.SIZE, play_top)
	_cursed.size = Vector2(CursedButton.SIZE, play_h)
	queue_redraw()


func _draw() -> void:
	var pulse: float = 0.55 + 0.45 * sin(_clock * 2.2)
	draw_set_transform(_podium, 0.0, Vector2(1.0, 0.30))
	draw_circle(Vector2(0.0, 30.0), 280.0, Color(0.0, 0.0, 0.0, 0.40))
	draw_circle(Vector2(0.0, 20.0), 262.0, Color(0.07, 0.06, 0.09))
	draw_circle(Vector2.ZERO, 254.0, Color(0.22, 0.20, 0.25))
	draw_circle(Vector2.ZERO, 236.0, Color(0.12, 0.11, 0.15))
	draw_arc(Vector2.ZERO, 222.0, 0.0, TAU, 72, Color(1.0, 0.42, 0.10, 0.35 + 0.45 * pulse), 8.0)
	draw_arc(Vector2.ZERO, 170.0, 0.0, TAU, 64, Color(1.0, 0.72, 0.22, 0.20 * pulse + 0.1), 4.0)
	for i: int in range(12):
		var a: float = float(i) * TAU / 12.0 + _clock * 0.12
		draw_circle(Vector2(cos(a), sin(a)) * 196.0, 7.0, Color(1.0, 0.60, 0.15, 0.5 + 0.4 * pulse))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
