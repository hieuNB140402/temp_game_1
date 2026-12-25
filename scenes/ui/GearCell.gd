class_name GearCell
extends Button
## One piece of gear as a square cell (the hero's four slots, the bag, the upgrade and merge screens): the item's icon in a frame whose
## rim is its rank colour (R white, SR blue, S orange, SS gold, SSS red) with the rank's letters in the top corner, its level in the corner, an E when it is worn. A free slot shows the slot's silhouette and name.

## The picture keeps this share of the cell free on all four sides, so it never touches the rank rim (owner, 2026-12-23).
const ICON_PAD: float = 0.205

var instance_id: String = ""
var rank: String = "EMPTY"

var inked: bool = false    # in a bag, GearInk writes the rank and the level
var _selected: bool = false
var _shows: String = "-"   # what the cell shows now: the same again costs nothing
var _icon: TextureRect
var _level: Label
var _caption: Label
var _badge: PanelContainer
var _mark: Label
var _rank_lbl: Label


func _init() -> void:
	focus_mode = Control.FOCUS_NONE
	ButtonKit.card(self, "a gear tile: its rim is the item rank")
	_icon = TextureRect.new()
	_icon.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_icon.anchor_left = ICON_PAD; _icon.anchor_right = 1.0 - ICON_PAD; _icon.anchor_top = ICON_PAD; _icon.anchor_bottom = 1.0 - ICON_PAD
	_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_icon.texture_filter = UiKit.ICON_FILTER
	_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_icon)
	_level = _text(24, UiKit.CREAM, HORIZONTAL_ALIGNMENT_RIGHT)
	_level.anchor_left = 1.0; _level.anchor_top = 1.0; _level.anchor_right = 1.0; _level.anchor_bottom = 1.0
	_level.offset_left = -110.0; _level.offset_top = -46.0; _level.offset_right = -20.0; _level.offset_bottom = -12.0
	add_child(_level)
	_caption = _text(20, UiKit.CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	_caption.anchor_top = 1.0; _caption.anchor_right = 1.0; _caption.anchor_bottom = 1.0
	_caption.offset_left = 4.0; _caption.offset_top = -34.0; _caption.offset_right = -4.0; _caption.offset_bottom = -4.0
	add_child(_caption)
	_badge = PanelContainer.new()
	_badge.position = Vector2(8.0, 8.0)
	_badge.custom_minimum_size = Vector2(34.0, 32.0)
	_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mark = _text(22, Color("fff3d0"), HORIZONTAL_ALIGNMENT_CENTER)
	_badge.add_child(_mark)
	_mark.text = "E"
	_badge.add_theme_stylebox_override("panel", HomeChrome.make("badge"))
	add_child(_badge)
	_rank_lbl = _text(20, UiKit.CREAM, HORIZONTAL_ALIGNMENT_RIGHT)
	_rank_lbl.name = "RankLbl"
	_rank_lbl.anchor_left = 1.0; _rank_lbl.anchor_right = 1.0
	_rank_lbl.offset_left = -70.0; _rank_lbl.offset_top = 14.0; _rank_lbl.offset_right = -18.0; _rank_lbl.offset_bottom = 42.0
	add_child(_rank_lbl)
	set_empty("")


func _text(size: int, col: Color, align: HorizontalAlignment) -> Label:
	var l := Label.new()
	l.horizontal_alignment = align
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, size, col, 5)
	return l


func set_item(item: Dictionary, worn: bool = false) -> void:
	var key: String = "%s|%s|%s|%s" % [item.get("instanceId", ""), item.get("templateId", ""), item.get("level", 1), worn]
	if key == _shows:
		return
	_shows = key
	instance_id = str(item.get("instanceId", ""))
	rank = GearInfo.rank(item)
	_rank_lbl.text = rank
	_rank_lbl.add_theme_color_override("font_color", rank_ink())
	_rank_lbl.visible = not inked
	var path: String = GearInfo.icon_path(item)
	_icon.texture = load(path) as Texture2D if ResourceLoader.exists(path) else UiKit.icon(str(GearInfo.SLOT_ICONS.get(GearInfo.slot_of(item), "sword")))
	_icon.modulate = Color.WHITE
	_level.text = "Lv.%d" % int(item.get("level", 1))
	_level.visible = not inked
	_caption.visible = false
	_badge.visible = worn
	_apply()


## A free slot: the silhouette of `slot` (WEAPON, ARMOR, RING, TALISMAN) and its name.
func set_empty(slot: String) -> void:
	if _shows == "empty|" + slot:
		return
	_shows = "empty|" + slot
	instance_id = ""
	rank = "EMPTY"
	_rank_lbl.visible = false
	var icon_name: String = str(GearInfo.SLOT_ICONS.get(slot, ""))
	_icon.texture = UiKit.icon(icon_name) if not icon_name.is_empty() else null
	_icon.modulate = Color(1.0, 1.0, 1.0, 0.3)
	_level.visible = false
	_caption.visible = not slot.is_empty()
	_caption.text = GearInfo.slot_label(slot)
	_badge.visible = false
	_apply()


func level_text() -> String:
	return _level.text


## The item's picture, where it lies in the parent, and hiding it while something else draws it (MergeRite).
func picture() -> Texture2D: return _icon.texture


func picture_rect() -> Rect2:
	var r: Rect2 = _icon.get_rect()
	var side: float = minf(r.size.x, r.size.y)
	return Rect2(position + r.get_center() - Vector2(side, side) * 0.5, Vector2(side, side))


func show_picture(on: bool) -> void: _icon.self_modulate.a = 1.0 if on else 0.0


func rank_ink() -> Color:
	return RankStyle.gear_color(rank).lightened(0.25)


func set_selected(on: bool) -> void:
	if on == _selected:
		return
	_selected = on
	_apply()


func _apply() -> void:
	HomeChrome.cell_states(self, rank, _selected)
