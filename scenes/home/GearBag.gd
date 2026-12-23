class_name GearBag
extends VBoxContainer
## The Hero tab's bag, the main area of the tab: a header (INVENTORY, the count, and with `with_tools` the UPGRADE and MERGE buttons),
## the filter chips (ALL, WEAPON, ARMOR, RING, TALISMAN) and a scrolling grid of gear cells, five to a row. The upgrade screen
## reuses it (without the tools) as its item picker.

signal item_pressed(instance_id: String)
signal upgrade_pressed
signal merge_pressed

const COLUMNS: int = 5
const CELL_H: float = 152.0
const CELL_GAP: int = 32
const SIDE_GAP: int = 28   # free space left and right of the grid
const FILTERS: Array[String] = ["ALL", "WEAPON", "ARMOR", "RING", "TALISMAN"]
const FIRST_CELLS: int = 25
const NEXT_CELLS: int = 6

var filter: String = "ALL"
var selected: String = ""
var upgrade_btn: SlateButton
var merge_btn: SlateButton

var _tools: bool
var _count: Label
var _chips: Dictionary = {}
var _scroll: ScrollContainer
var _grid: GridContainer
var _want: Array[Dictionary] = []   # what the filter shows, in order
var _more: bool = false              # the next frame makes more cells
var _ink: GearInk
var _empty: Label
var _items: Array = []
var _worn: Dictionary = {}
var _hero: String = ""


func _init(with_tools: bool = true, title: String = "INVENTORY") -> void:
	_tools = with_tools
	add_theme_constant_override("separation", 8)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	add_child(head)
	var t := Label.new()
	t.text = title
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiKit.style_label(t, 34, UiKit.GOLD, 6)
	head.add_child(t)
	_count = Label.new()
	_count.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_count.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiKit.style_label(_count, 28, UiTokens.TEXT_MUTED, 5)
	head.add_child(_count)
	if with_tools:
		upgrade_btn = _tool("UpgradeBtn", "UPGRADE", "bolt", upgrade_pressed, "reward")
		merge_btn = _tool("MergeBtn", "MERGE", "star", merge_pressed, "primary")
		head.add_child(upgrade_btn)
		head.add_child(merge_btn)
	else:
		var spacer := Control.new()
		spacer.custom_minimum_size = Vector2(0.0, 48.0)
		head.add_child(spacer)
	var chips := HBoxContainer.new()
	chips.add_theme_constant_override("separation", 8)
	add_child(chips)
	for f: String in FILTERS:
		var c: SlateButton = SlateButton.new().setup(GearInfo.slot_label(f), "", "slate", 22)
		c.name = "Chip_%s" % f
		c.custom_minimum_size = Vector2(0.0, 96.0)
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.pressed.connect(func() -> void: set_filter(f))
		chips.add_child(c)
		_chips[f] = c
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_scroll)
	var stack := VBoxContainer.new()
	stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(stack)
	_grid = GridContainer.new()
	_grid.columns = COLUMNS
	_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_grid.add_theme_constant_override("h_separation", CELL_GAP)
	_grid.add_theme_constant_override("v_separation", CELL_GAP)
	var page := MarginContainer.new()   # the grid and its words, one over the other
	for side: String in ["margin_left", "margin_right"]: page.add_theme_constant_override(side, SIDE_GAP)
	page.add_theme_constant_override("margin_top", 12)
	stack.add_child(page)
	page.add_child(_grid)
	_ink = GearInk.new(_grid)
	page.add_child(_ink)
	_empty = Label.new()
	_empty.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_empty.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_empty.custom_minimum_size = Vector2(0.0, 120.0)
	_empty.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiKit.style_label(_empty, 26, UiTokens.TEXT_MUTED, 4)
	stack.add_child(_empty)
	_paint_chips()


func _tool(node_name: String, text_: String, icon: String, sig: Signal, role: String) -> SlateButton:
	var b: SlateButton = SlateButton.new().setup(text_, icon, role, 26)
	b.name = node_name
	b.custom_minimum_size = Vector2(238.0, 96.0)
	b.pressed.connect(func() -> void: sig.emit())
	return b


## `items` is the whole bag, `worn` maps an instance id to the hero wearing it, `hero` is the hero on show.
func set_items(items: Array, worn: Dictionary, hero: String) -> void:
	_items = items
	_worn = worn
	_hero = hero
	_rebuild()


func set_filter(slot: String, to_top: bool = true) -> void:
	filter = slot
	_paint_chips()
	_rebuild(to_top)


func set_selected(instance_id: String) -> void:
	selected = instance_id
	for c: Node in _grid.get_children():
		(c as GearCell).set_selected((c as GearCell).instance_id == instance_id)


## The cell for an instance id, if it shows under the filter.
func cell_for(instance_id: String) -> GearCell:
	for c: Node in _grid.get_children():
		if c.visible and (c as GearCell).instance_id == instance_id:
			return c as GearCell
	return null


func _paint_chips() -> void:
	for f: String in FILTERS:
		(_chips[f] as SlateButton).set_family("nav_active" if f == filter else "slate")


func _new_cell() -> GearCell:
	var cell := GearCell.new()
	cell.inked = true
	cell.custom_minimum_size = Vector2(0.0, CELL_H)
	cell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cell.pressed.connect(func() -> void: item_pressed.emit(cell.instance_id))
	return cell


## The cells are kept: an item that stays keeps its cell, a cell without an item waits hidden at the end of the grid. A bag that needs
## many new ones makes the first screens' worth now and the rest a few a frame.
func _rebuild(to_top: bool = false) -> void:
	var keep: int = _scroll.scroll_vertical
	_want.clear()
	for item: Dictionary in GearInfo.sorted(_items, _worn, _hero):
		if filter == "ALL" or GearInfo.slot_of(item) == filter: _want.append(item)
	_fill(FIRST_CELLS)
	_count.text = "%d" % _items.size()
	_empty.visible = _want.is_empty()
	_empty.text = "Nothing here yet.\nOpen chests in the SHOP tab to find gear." if _items.is_empty() else Loc.t("No %s in the bag.") % Loc.t(GearInfo.slot_label(filter)).to_lower()
	_scroll.set_deferred("scroll_vertical", 0 if to_top else keep)


func _fill(budget: int) -> void:
	var have: Dictionary = {}
	var spare: Array[GearCell] = []
	for c: Node in _grid.get_children():
		if c.visible: have[(c as GearCell).instance_id] = c
		else: spare.append(c as GearCell)
	var kept: Dictionary = {}
	for item: Dictionary in _want: kept[str(item["instanceId"])] = true
	for iid: String in have:
		if not kept.has(iid): spare.append(have[iid] as GearCell)
	var done: int = 0
	for item: Dictionary in _want:
		var iid: String = str(item["instanceId"])
		var cell: GearCell = have.get(iid) as GearCell
		if cell == null and not spare.is_empty(): cell = spare.pop_back() as GearCell
		if cell == null:
			if budget <= 0: break
			budget -= 1
			cell = _new_cell()
			_grid.add_child(cell)
		cell.set_item(item, str(_worn.get(iid, "")), _hero)
		cell.set_selected(iid == selected)
		cell.name = "Item_%s" % iid
		cell.visible = true
		if cell.get_index() != done: _grid.move_child(cell, done)
		done += 1
	for c: GearCell in spare:
		c.visible = false
		c.name = "Spare"
	_ink.queue_redraw()
	if done < _want.size() and is_inside_tree() and not _more:
		_more = true
		get_tree().process_frame.connect(func() -> void:
			_more = false
			_fill(NEXT_CELLS), CONNECT_ONE_SHOT)
