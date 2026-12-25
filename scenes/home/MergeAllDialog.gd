class_name MergeAllDialog
extends GearBoard
## QUICK MERGE on the merge screen: a tile a rank (tap to take it in or leave it out), under them exactly what will come out (GearMerge.plan), then
## MERGE ALL. The new pieces then come up one by one on the same board.

signal merged

const COLUMNS: int = 6
const CELL: float = 144.0
const ROWS: float = 2.0

var ranks: Array[String] = ["R", "SR"]   # the high ranks only when the player asks for them
var go_btn: SlateButton
var _title: Label
var _tiles: Dictionary = {}   # rank -> Button
var _tile_row: HBoxContainer
var _count: Label
var _grid: GridContainer
var _note: Label


func open() -> void:
	_build_board()
	_title = ArchiveArt.text("QUICK MERGE", 46, UiTokens.GOLD_LIGHT)
	UiTokens.style(_title, "title", UiTokens.GOLD_LIGHT)
	_title.add_theme_font_size_override("font_size", 46)
	body.add_child(_title)
	_tile_row = HBoxContainer.new()
	_tile_row.add_theme_constant_override("separation", 28)
	body.add_child(_tile_row)
	for r: String in GearMerge.RANKS: _tile_row.add_child(_tile(r))
	_count = ArchiveArt.text("", 34, UiKit.CREAM, true)
	body.add_child(_count)
	var list := ScrollContainer.new()
	list.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	list.custom_minimum_size.y = (CELL + 14.0) * (ROWS + (1.0 if tall else 0.0))
	body.add_child(list)
	var mid := CenterContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_child(mid)
	_grid = GridContainer.new()
	_grid.columns = COLUMNS
	_grid.add_theme_constant_override("h_separation", 14)
	_grid.add_theme_constant_override("v_separation", 14)
	mid.add_child(_grid)
	_note = ArchiveArt.text("Worn or upgraded items are never used.", 26, UiTokens.TEXT_MUTED)
	body.add_child(_note)
	go_btn = SlateButton.new().setup("MERGE ALL", "star", "play", 38)
	go_btn.name = "MergeAllGo"
	go_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	go_btn.pressed.connect(_on_go)
	_add_foot([go_btn] as Array[SlateButton])
	_show()


func _tile(rank: String) -> Button:
	var b := Button.new()
	b.name = "Rank_" + rank
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0.0, 128.0)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ButtonKit.card(b, "a tile of a choice: a rank taken in is lit")
	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", -4)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(col)
	col.add_child(ArchiveArt.text(rank, 42, (GearInfo.RANK_COL.get(rank, UiKit.CREAM) as Color).lightened(0.3)))
	col.add_child(ArchiveArt.text("x%d" % GearMerge.spare(rank).size(), 27, UiKit.CREAM))
	b.pressed.connect(func() -> void:
		if ranks.has(rank): ranks.erase(rank)
		else: ranks.append(rank)
		_show())
	_tiles[rank] = b
	return b


## What the chosen ranks give.
func _show() -> void:
	for r: String in _tiles:
		var b: Button = _tiles[r]
		var on: bool = ranks.has(r)
		b.set_meta(&"btn_selected", on)
		for state: String in ["normal", "hover", "pressed", "hover_pressed"]: b.add_theme_stylebox_override(state, StoneFrame.make("card_pick" if on else "slot"))
		(b.get_child(0) as Control).modulate = Color.WHITE if on else Color(0.58, 0.58, 0.64)
	var p: Dictionary = GearMerge.plan(ranks)
	var made: Array = p["made"]
	go_btn.disabled = made.is_empty()
	_count.text = Loc.t("%d items become %d") % [(p["spent"] as Array).size(), made.size()] if not made.is_empty() else Loc.t("Nothing to merge in these ranks.")
	var items: Array[Dictionary] = []
	for tid: String in made: items.append({"instanceId": "", "templateId": tid, "level": 1})
	_fill(items)


## A cell a kind, with how many of it.
func _fill(items: Array[Dictionary]) -> void:
	for c: Node in _grid.get_children():
		_grid.remove_child(c)
		c.queue_free()
	var n: Dictionary = {}
	for it: Dictionary in items: n[it["templateId"]] = int(n.get(it["templateId"], 0)) + 1
	for tid: String in n:
		var c := GearCell.new()
		c.custom_minimum_size = Vector2(CELL, CELL)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.set_item({"instanceId": "", "templateId": tid, "level": 1})
		c._level.text = "x%d" % int(n[tid])
		_grid.add_child(c)


func _on_go() -> void:
	var got: Array[Dictionary] = GearMerge.run(ranks)
	if got.is_empty(): return
	_tile_row.visible = false
	_note.visible = false
	_title.text = "MERGED"
	_count.text = Loc.t("%d new items") % got.size()
	_fill(got)
	for i: int in range(_grid.get_child_count()):   # they come up one after the other, hot, and cool
		var c: Control = _grid.get_child(i)
		c.modulate = Color(2.0, 1.3, 0.8, 0.0)
		var tw: Tween = c.create_tween()
		tw.tween_interval(0.05 * float(i))
		tw.tween_property(c, "modulate:a", 1.0, 0.1)
		tw.tween_property(c, "modulate", Color.WHITE, 0.35)
	go_btn.pressed.disconnect(_on_go)
	go_btn.label.text = "OK"
	go_btn._icon.visible = false
	go_btn.disabled = true   # a second tap of the same thumb does not close it
	var rest: Tween = create_tween()
	rest.tween_interval(0.5)
	rest.tween_callback(func() -> void: go_btn.disabled = false)
	go_btn.pressed.connect(close)
	merged.emit()
