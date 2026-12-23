class_name ArchiveArt
extends RefCounted
## Pictures and small pieces the ARCHIVE screens share: the portrait of an enemy or a hero in its rank frame (a black shape while it is not open),
## a line of text, and the reward chips of a milestone.

const MONSTER: String = "res://assets/sprites/ui/archive/%s.png"


static func portrait_tex(section: String, id: String) -> Texture2D:
	var path: String = (MONSTER if section == "MONSTERS" else SkillTreeArt.AVATAR) % id
	return load(path) as Texture2D if ResourceLoader.exists(path) else UiKit.icon("skull")


## The picture of a section's card: one of the owner's pictures (ui/archive/card_*.png), or an icon of the kit.
static func card_tex(icon: String) -> Texture2D:
	var path: String = MONSTER % icon
	return load(path) as Texture2D if ResourceLoader.exists(path) else UiKit.big_icon(icon)


static func portrait(section: String, id: String, rank: String, open: bool) -> Panel:
	var tone: Color = RankStyle.unit_color(rank) if open else RankStyle.NONE
	var frame := Panel.new()
	frame.name = "Portrait"
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box: ChamferBox = RankStyle.frame(tone)
	if not open: box.fill_top = Color("4a505c"); box.fill_bottom = Color("2a2e36")
	frame.add_theme_stylebox_override("panel", box)
	var art := TextureRect.new()
	art.name = "Art"
	art.texture = portrait_tex(section, id)
	art.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if section == "MONSTERS" else UiKit.ICON_FILTER
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 10)
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if not open: art.self_modulate = Color(0.03, 0.03, 0.05) if section == "MONSTERS" else Color(0.32, 0.32, 0.38)   # a hero for sale is known, only dark
	frame.add_child(art)
	if open and not rank.is_empty():
		var badge: PanelContainer = RankStyle.badge(rank, false, 40.0)
		badge.position = Vector2(8.0, 8.0)
		frame.add_child(badge)
	return frame


static func text(txt: String, size: int, col: Color, centred: bool = true, wraps: bool = false) -> Label:
	var l := Label.new()
	l.text = txt
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if centred else HORIZONTAL_ALIGNMENT_LEFT
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wraps:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiKit.style_label(l, size, col, 5)
	return l


static func dot(parent: Control, on: bool) -> TextureRect:
	var d := TextureRect.new()
	d.name = "Dot"
	d.texture = UiKit.dot_texture()
	d.texture_filter = UiKit.ICON_FILTER
	d.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	d.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	d.offset_left = -50.0; d.offset_top = 10.0; d.offset_right = -10.0; d.offset_bottom = 50.0
	d.mouse_filter = Control.MOUSE_FILTER_IGNORE
	d.visible = on
	parent.add_child(d)
	return d


## Coin 500 over gem 20.
static func reward(goal: Dictionary, faded: bool) -> VBoxContainer:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 0)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c: String in ["gold", "gems"]:
		if int(goal.get(c, 0)) <= 0: continue
		var hb := HBoxContainer.new()
		hb.alignment = BoxContainer.ALIGNMENT_CENTER
		hb.add_theme_constant_override("separation", 6)
		hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hb.add_child(UiKit.currency_icon(c, 34))
		hb.add_child(text(UiKit.fmt_int(int(goal[c])), 24, UiKit.CREAM))
		vb.add_child(hb)
	if faded: vb.modulate = Color(0.55, 0.55, 0.6)
	return vb


## A story part that is still shut: a lock and what opens it.
static func locked(goal: Dictionary) -> HBoxContainer: return locked_line(Loc.t("Opens at: %s") % ArchiveBook.goal_text(goal))


static func locked_line(why: String) -> HBoxContainer:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 14)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(UiKit.icon_rect("lock", 48))
	hb.add_child(text(why, 28, Color(0.66, 0.66, 0.74), false, true))
	return hb


## A status's own icon (StatusBook), or one of the kit.
static func icon(kind: String, side: float) -> TextureRect:
	var t := TextureRect.new()
	t.texture = StatusBook.icon(kind) if StatusBook.TEXTS.has(kind) or kind in ["energy", "break"] else UiKit.icon(kind)
	t.texture_filter = UiKit.ICON_FILTER
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(side, side)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t
