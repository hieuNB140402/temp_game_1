class_name PosterPage
extends Control
## A screen of posters (MODES, ARCHIVE): BACK level with the title, both still, and under them a page that scrolls: groups with a line of their own, each a row
## of tiles (ModeTile) as wide as one another. The tiles grow with the width of the screen, never with its height: a long phone only shows more of the page.

signal back_pressed

const GAP: int = 14
const WIDE: float = 1024.0   # the width of a row on a 1080 screen: zoom 1

var tiles: Dictionary = {}   # id -> its ModeTile

var _col: VBoxContainer


func _build_page(title: String, scroll_name: String) -> void:
	var page := VBoxContainer.new()
	page.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	page.offset_left = 28.0; page.offset_right = -28.0; page.offset_top = 24.0; page.offset_bottom = -16.0
	page.add_theme_constant_override("separation", 14)
	add_child(page)
	page.add_child(TabHeader.with_back(title, back_pressed.emit))
	var scroll := ScrollContainer.new()
	scroll.name = scroll_name
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER   # the cut poster at the edge shows there is more
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	page.add_child(RedDot.room(scroll))
	_col = VBoxContainer.new()
	_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_col.add_theme_constant_override("separation", 12)
	scroll.add_child(_col)
	_col.resized.connect(_zoom)


func _zoom() -> void:
	if _col.size.x < 300.0: return
	for tile: ModeTile in tiles.values(): tile.set_zoom(_col.size.x / WIDE)


## The line of a group: its title, and the time left (`timed`). Returns the time's label.
func _head(title: String, timed: bool = false) -> Label:
	var head := HBoxContainer.new()
	head.custom_minimum_size.y = 50.0
	_col.add_child(head)
	var l: Label = ArchiveArt.text(title, 40, UiKit.GOLD, false)
	UiTokens.style(l, "title", UiKit.GOLD)
	l.add_theme_font_size_override("font_size", 40)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(l)
	if not timed: return null
	var chip: Control = ModeTile.mark("hourglass", "", 58.0)
	chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(chip)
	return chip.find_children("*", "Label", true, false)[0] as Label


func _tiles(row_of: Array[ModeTile]) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", GAP)
	_col.add_child(row)
	for tile: ModeTile in row_of:
		tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(tile)
		tiles[tile.mode] = tile
