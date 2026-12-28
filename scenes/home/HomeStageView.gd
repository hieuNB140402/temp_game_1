class_name HomeStageView
extends Control
## The Home screen (rebuilt around posters on 2026-12-25). The next goal between DAILY and QUESTS; the chosen hero (changed on the HERO screen only) on a
## runed dais between two torches (HomeScenery), the name between the AFK chest and SKILLS (HomeSlab); under it the four screens as posters (HomeTile), and
## lowest, by the thumb, one card with the stage, its place on the road (StageRoad), PLAY and, on a cleared stage, the CURSED button.

signal daily_pressed
signal quests_pressed
signal afk_pressed
signal tab_pressed(tab_name: String)
signal skills_pressed
signal stage_step(dir: int)
signal play_pressed
signal cursed_pressed

const ACTOR_SCENE: PackedScene = preload("res://scenes/battle/UnitActor.tscn")
const EDGE: float = 18.0          # everything keeps this from the sides
const GAP: float = 14.0
const SIDE: Vector2 = Vector2(186.0, 168.0)   # DAILY and QUESTS
const PLATE_H: float = 116.0
const SLAB_W: float = 312.0       # AFK and SKILLS, on both sides of the name
const TILE_H: Vector2 = Vector2(210.0, 228.0)   # a short screen has lower posters
const CARD_H: float = 408.0
const FOOT: float = 28.0
const BANNER_H: float = 106.0
const PLAY_H: float = 146.0
const HERO_SIZE: float = 0.62     # the hero and his dais against the room there is (the owner wants them small)
const HERO_TALL: float = 374.0    # his height with the dais, at scale 1
const TAGS: Dictionary = {"POISON_MIASMA": ["drop", "POISON", Color("80f28c")], "BLIND_FOG": ["fog", "FOG", UiKit.CYAN],   # a stage's rule: icon, word
	"HOLLOW_MOON": ["st_moon_dark", "MOON", Color("b9a4f0")], "BLACK_FLAME": ["st_black_fire", "BLACK SUN", Color("ff8a5c")]}
const TORCHES: Array[Vector2] = [Vector2(176.0, 800.0), Vector2(962.0, 780.0)]   # on the pillars of bg_home.png (1080 x 1920)

var hero_preview: UnitActor
var trial: HeroTrialBtn      # under DAILY: a hero to try for an ad
var art: HeroArt             # the hero as a painting, when the player likes him so
var hero_name_lbl: Label
var hero_role_lbl: Label
var stage_lbl: Label
var daily_btn: HomeIconButton
var tabs: Dictionary = {}   # screen -> its button
var next_goal: NextGoalBar
var quests_btn: HomeIconButton
var bg: TextureRect          # the picture behind everything (MainHome)
var _back: HomeScenery
var _front: HomeScenery
var _hero_anchor: Node2D
var _plate: PanelContainer
var _skills_btn: HomeSlab
var _afk_tab: HomeSlab
var _banner: PanelContainer
var _tags: HBoxContainer
var _card: Panel              # behind the stage, PLAY and CURSED
var road: StageRoad
var _play: Button
var _cursed: CursedButton   # beside PLAY on a cleared stage (Cursed Expedition)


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
	art = HeroArt.attach(self, [_hero_anchor, _front, _back] as Array[CanvasItem])
	daily_btn = _side_button("DailyBtn", "daily", "DAILY", daily_pressed)
	quests_btn = _side_button("QuestsBtn", "quests", "QUESTS", quests_pressed)
	next_goal = NextGoalBar.new()
	add_child(next_goal)
	trial = HeroTrialBtn.new()
	add_child(trial)
	for id: String in HomeTile.ORDER:
		var tile := HomeTile.new(id)
		tile.pressed.connect(func() -> void: tab_pressed.emit(id))
		add_child(tile)
		tabs[id] = tile
	_build_plate()
	_build_banner()
	_build_play()
	resized.connect(_relayout)
	_relayout()


func _side_button(node_name: String, icon: String, text: String, sig: Signal) -> HomeIconButton:
	var b := HomeIconButton.new()
	b.name = node_name
	b.icon_name = icon
	b.caption = text
	b.icon_px = 98
	b.font_size = 21
	b.caption_foot = 22.0
	b.frame_name = "slate"
	b.pressed.connect(func() -> void: sig.emit())
	add_child(b)
	return b


## A reward or a point to spend waits on that screen.
func lock_skills(on: bool) -> void: _skills_btn.disabled = on   # a hero on trial, as on the HERO screen
func set_dot(id: String, on: bool) -> void: (_skills_btn.dot if id == "SKILLS" else (tabs[id] as HomeTile).dot).visible = on


## What the modes that renew still have today, on the MODES poster.
func set_left(n: int) -> void: (tabs["MODES"] as HomeTile).set_note(Loc.t("TODAY: %d LEFT") % n if n > 0 else "")


func _build_plate() -> void:
	_plate = PanelContainer.new()
	_plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_plate.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", -4)
	_plate.add_child(vb)
	hero_name_lbl = _text("", 43, UiKit.GOLD)
	hero_name_lbl.name = "HeroTitleLbl"
	vb.add_child(hero_name_lbl)
	hero_role_lbl = _text("", 28, UiKit.CYAN)
	vb.add_child(hero_role_lbl)
	add_child(_plate)
	_afk_tab = _slab("AfkTabBtn", "chest", "AFK CHEST", afk_pressed)
	_skills_btn = _slab("SkillsBtn", "skills_up", "SKILLS", skills_pressed)


func _slab(node_name: String, icon: String, text: String, sig: Signal) -> HomeSlab:
	var b := HomeSlab.new(node_name, icon, text)
	b.pressed.connect(func() -> void: sig.emit())
	add_child(b)
	return b


## The hero's name between the two buttons, and how many of the skill slots are filled.
func set_hero(title: String, role: String, skills: int, slots: int) -> void:
	hero_name_lbl.text = title
	hero_role_lbl.text = role
	UiKit.fit_font(hero_name_lbl, _plate.size.x, 42, 28)
	UiKit.fit_font(hero_role_lbl, _plate.size.x, 28)
	_skills_btn.sub_label.text = "%d / %d" % [skills, slots]


func _text(txt: String, size: int, col: Color) -> Label:
	var l := Label.new()
	l.text = txt
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, size, col, 6)
	return l


func _build_banner() -> void:
	_card = Panel.new()
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	add_child(_card)
	_cursed = CursedButton.new()
	_cursed.visible = false
	_cursed.pressed.connect(func() -> void: cursed_pressed.emit())
	add_child(_cursed)
	_banner = PanelContainer.new()
	_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_banner.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 14)
	_banner.add_child(hb)
	var mid := VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	mid.add_theme_constant_override("separation", 0)
	stage_lbl = _text("", 36, UiKit.CREAM)
	stage_lbl.name = "StageLabel"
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
	for c: Control in [hb, mid, _tags]: c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_banner)


func _build_play() -> void:
	road = StageRoad.new()
	add_child(road)
	_play = HomePlay.new()
	_play.pressed.connect(func() -> void: play_pressed.emit())
	add_child(_play)


## The stage banner; `curse_mark` (best Curse count, 0-3) adds violet skulls; `cursed` shows the CURSED button beside PLAY.
func set_stage(title: String, boss: bool, mutator: String, curse_mark: int = 0, cursed: bool = false) -> void:
	stage_lbl.text = title
	UiKit.fit_font(stage_lbl, 740.0, 36)   # a long Vietnamese name gets a smaller size
	for c: Node in _tags.get_children(): c.queue_free()
	if boss: _add_tag("skull", "BOSS", UiKit.EMBER)
	if TAGS.has(mutator):
		var tag: Array = TAGS[mutator]
		_add_tag(str(tag[0]), str(tag[1]), tag[2] as Color)
	CursedButton.add_marks(_tags, curse_mark)
	_tags.visible = _tags.get_child_count() > 0
	_cursed.visible = cursed
	_place_play()


## The AFK chest's waiting gold, dim while there is none.
func set_afk(gold: int) -> void:
	_afk_tab.sub_label.text = "+%s" % UiKit.fmt_short(gold)
	_afk_tab.sub_label.modulate = Color.WHITE if gold > 0 else Color(0.62, 0.62, 0.68)


## What calls the player: each its red dot, but one gold face at a time, or none of them says where to begin (a finished quest on the goal bar, then the
## daily gift, then a chest that has filled for a while).
func set_calls(daily: bool, afk: bool) -> void:
	var quest: bool = next_goal.visible and str(next_goal.goal.get("kind", "")) == "QUEST"
	var gift: bool = daily and not quest
	daily_btn.dot.visible = daily
	daily_btn.set_ready(gift)
	daily_btn.self_modulate = Color(0.74, 0.66, 0.56) if gift else Color.WHITE   # its light held low like a candle
	_afk_tab.dot.visible = afk
	_afk_tab.set_ready(afk and not daily and not quest)


func _add_tag(icon: String, text: String, col: Color) -> void:
	_tags.add_child(UiKit.icon_rect(icon, 44))
	_tags.add_child(_text(text, 25, col))


func _relayout() -> void:
	var w: float = size.x
	daily_btn.position = Vector2(EDGE, 14.0); daily_btn.size = SIDE; trial.position = Vector2(EDGE, 14.0 + SIDE.y + 14.0)
	quests_btn.position = Vector2(w - EDGE - SIDE.x, 14.0); quests_btn.size = SIDE
	next_goal.position = Vector2(EDGE + SIDE.x + 8.0, 28.0)
	next_goal.size = Vector2(w - 2.0 * next_goal.position.x, SIDE.y - 28.0)
	var card_top: float = size.y - FOOT - CARD_H
	var tile := Vector2((w - EDGE * 2.0 - GAP) * 0.5, roundf(clampf(TILE_H.x + (size.y - 1780.0) * 0.16, TILE_H.x, TILE_H.y)))
	var tiles_top: float = card_top - (tile.y + GAP) * 2.0
	for i: int in range(tabs.size()):
		var b: HomeTile = tabs.values()[i]
		b.position = Vector2(EDGE + float(i % 2) * (tile.x + GAP), tiles_top + float(floori(i / 2.0)) * (tile.y + GAP)); b.size = tile
	var plate_top: float = tiles_top - 6.0 - PLATE_H
	_plate.position = Vector2(EDGE + SLAB_W + 8.0, plate_top)
	_plate.size = Vector2(w - 2.0 * _plate.position.x, PLATE_H)
	var slab_y: float = tiles_top - GAP - PLATE_H
	_afk_tab.position = Vector2(EDGE, slab_y); _afk_tab.size = Vector2(SLAB_W, PLATE_H)
	_skills_btn.position = Vector2(w - EDGE - SLAB_W, slab_y); _skills_btn.size = Vector2(SLAB_W, PLATE_H)
	var hs: float = clampf((plate_top - 16.0 - SIDE.y) / HERO_TALL * HERO_SIZE, 0.6, 1.5)
	var feet_y: float = plate_top - 88.0 * hs   # the dais stands just over the name
	_hero_anchor.position = Vector2(w * 0.5, feet_y - 4.0)
	_hero_anchor.scale = Vector2(hs, hs)
	_place_scenery(Vector2(w * 0.5, feet_y + 6.0), hs)
	art.place(Rect2(0.0, SIDE.y - 24.0, w, plate_top + 60.0 - SIDE.y), 200.0, Vector2(w - EDGE - SIDE.x * 0.5 - HeroArt.SWITCH * 0.5, 14.0 + SIDE.y + 14.0), true)
	_card.position = Vector2(EDGE, card_top); _card.size = Vector2(w - EDGE * 2.0, CARD_H)
	_banner.position = _card.position + Vector2(16.0, 10.0); _banner.size = Vector2(_card.size.x - 32.0, BANNER_H)
	road.position = Vector2(_card.position.x + 56.0, _banner.position.y + BANNER_H); road.size = Vector2(_card.size.x - 112.0, StageRoad.TALL)
	_place_play()


## PLAY fills the foot of the card; on a cleared stage it makes room for CURSED.
func _place_play() -> void:
	var at: Vector2 = _card.position + Vector2(22.0, CARD_H - PLAY_H - 18.0)
	var room: float = _card.size.x - 44.0
	_cursed.position = Vector2(at.x + room - CursedButton.WIDTH, at.y)
	_cursed.size = Vector2(CursedButton.WIDTH, PLAY_H)
	_play.position = at
	_play.size = Vector2(room - (CursedButton.WIDTH + 14.0 if _cursed.visible else 0.0), PLAY_H)


## The dais under the hero, and the torches on the background's pillars: the art covers the screen (keep-aspect), so its
## pillars are found through the same scale; a torch that would fall off screen is pulled back to the edge.
func _place_scenery(feet: Vector2, hs: float) -> void:
	var vp: Vector2 = get_viewport_rect().size
	var wall: Rect2 = HomeScenery.wall_for(vp, global_position.y + next_goal.position.y + next_goal.size.y)
	var s: float = wall.size.x / 1080.0
	var pts: Array[Vector2] = []
	for t: Vector2 in TORCHES:
		var on_screen: Vector2 = wall.position + t * s
		on_screen.x = clampf(on_screen.x, 92.0 * s, vp.x - 92.0 * s)   # room for its iron
		pts.append(on_screen - global_position)
	if bg != null: bg.set_anchors_preset(Control.PRESET_TOP_LEFT); bg.position = wall.position; bg.size = wall.size
	_back.wall = load(HomeScenery.WALL) as Texture2D
	_back.wall_rect = Rect2(wall.position - global_position, wall.size)
	_back.place(feet, hs, pts)
	_front.place(feet, hs, pts)
