class_name HeroAvatarRow
extends HBoxContainer
## The Hero tab's row of heroes: one avatar card each (a square picture, the name, ACTIVE / LOCKED). A tap on an unlocked hero makes
## it the active hero at once; a locked one is only put on show (the tab then offers UNLOCK and FREE TRIAL). The picture is
## `assets/sprites/ui/avatars/<hero id>.png` when it exists; until the owner's art arrives, the helmet icon (a lock when closed).
## A hero's rank (B blue, A orange, S gold) is the colour of the picture's frame plus a letter badge on its corner (RankStyle). Heroes
## still to come (heroes.json `comingSoon`) end the row as locked cards that do nothing when tapped.

signal picked(hero_id: String)

const CARD: Vector2 = Vector2(250.0, 130.0)
const ART_DIR: String = "res://assets/sprites/ui/avatars/%s.png"


var _shows: int = 0   # what the row shows now (a hash): the same again costs nothing


func _init() -> void:
	alignment = BoxContainer.ALIGNMENT_CENTER
	add_theme_constant_override("separation", 14)


## `shown` is the hero on show, `active` the hero the next run uses; `open` lists the unlocked hero ids; `soon` the coming-soon heroes.
func set_heroes(heroes: Array, shown: String, active: String, open: Array, soon: Array = []) -> void:
	var levels: Array = open.map(func(id: Variant) -> int: return HeroLevels.level(str(id)))
	var key: int = [heroes, shown, active, open, soon, levels].hash()
	if key == _shows:
		return
	_shows = key
	for c: Node in get_children():
		remove_child(c)
		c.queue_free()
	for h: Dictionary in heroes:
		var hid: String = str(h["id"])
		add_child(_card(h, hid == shown, hid == active, open.has(hid)))
	for h: Dictionary in soon:
		add_child(_card(h, false, false, false, true))


func _card(hero: Dictionary, shown: bool, active: bool, open: bool, soon: bool = false) -> Button:
	var hid: String = str(hero["id"])
	var b := Button.new()
	b.name = "Avatar_%s" % hid
	b.custom_minimum_size = CARD
	b.focus_mode = Control.FOCUS_NONE
	b.disabled = soon   # a hero to come cannot be put on show
	HomeChrome.states(b, "nav_active" if shown else "slate")   # the hero on show wears the selected face (its LOCKED / ACTIVE word says the rest)
	b.pressed.connect(func() -> void: picked.emit(hid))
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 14.0; hb.offset_right = -28.0; hb.offset_top = 12.0; hb.offset_bottom = -12.0
	hb.add_theme_constant_override("separation", 10)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(hb)
	hb.add_child(_picture(hid, open, str(hero.get("rank", ""))))
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 2)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(vb)
	var name_lbl := Label.new()
	name_lbl.text = Loc.up(str(hero.get("name", ""))) if soon else str(hero.get("name", ""))
	name_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	name_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(name_lbl, 22, UiKit.CREAM if open else Color(0.7, 0.7, 0.76), 5)
	vb.add_child(name_lbl)
	var state := Label.new()
	state.text = "ACTIVE" if active and open else ("" if open else (Loc.t("RANK %s") % str(hero.get("rank", "")) if soon else "LOCKED"))
	state.visible = not state.text.is_empty()
	state.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(state, 20, UiKit.GOLD if open else Color(0.75, 0.75, 0.82), 4)
	UiKit.fit_font(state, 92.0, 20, 16)
	vb.add_child(state)
	return b


func _picture(hero_id: String, open: bool, rank: String) -> Control:
	var frame := Panel.new()
	frame.name = "Picture"
	frame.custom_minimum_size = Vector2(92.0, 92.0)
	frame.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tone: Color = RankStyle.unit_color(rank)
	frame.add_theme_stylebox_override("panel", RankStyle.frame(tone if open else tone.darkened(0.35)))
	var art := TextureRect.new()
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 6.0; art.offset_right = -6.0; art.offset_top = 6.0; art.offset_bottom = -6.0
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var path: String = ART_DIR % hero_id
	if ResourceLoader.exists(path):
		art.texture = load(path) as Texture2D
		art.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	else:
		art.texture = UiKit.icon("helmet")
		art.texture_filter = UiKit.ICON_FILTER
	art.modulate = Color.WHITE if open else Color(0.45, 0.45, 0.52)
	frame.add_child(art)
	if open:
		var lv: Label = ArchiveArt.text("Lv.%d" % HeroLevels.level(hero_id), 20, UiKit.CREAM)
		lv.name = "LevelLbl"
		lv.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		lv.offset_top = -30.0; lv.offset_bottom = -2.0
		frame.add_child(lv)
	if not open:
		var lock: TextureRect = UiKit.icon_rect("lock", 44)
		lock.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		lock.offset_left = -22.0; lock.offset_right = 22.0; lock.offset_top = -22.0; lock.offset_bottom = 22.0
		frame.add_child(lock)
	if not rank.is_empty():
		var badge: PanelContainer = RankStyle.badge(rank, false, 34.0)
		badge.position = Vector2(-6.0, -6.0)
		frame.add_child(badge)
	return frame
