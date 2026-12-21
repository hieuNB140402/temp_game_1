class_name GearBag
extends VBoxContainer
## The Hero tab's bag, the main area of the tab: a header (INVENTORY, the count, and with `with_tools` the UPGRADE and MERGE buttons),
## the filter chips (ALL, WEAPON, ARMOR, RING, TALISMAN) and a scrolling grid of gear cells, five to a row. The upgrade screen
## reuses it (without the tools) as its item picker.

signal item_pressed(instance_id: String)
signal upgrade_pressed
signal merge_pressed

const COLUMNS: int = 5
const CELL_H: float = 190.0
const FILTERS: Array[String] = ["ALL", "WEAPON", "ARMOR", "RING", "TALISMAN"]

var filter: String = "ALL"
var selected: String = ""
var upgrade_btn: SlateButton
var merge_btn: SlateButton

var _tools: bool
var _count: Label
var _chips: Dictionary = {}
var _scroll: ScrollContainer
var _grid: GridContainer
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
		var c: SlateButton = SlateButton.new().setup(f, "", "slate", 22)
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
	_grid.add_theme_constant_override("h_separation", 10)
	_grid.add_theme_constant_override("v_separation", 10)
	stack.add_child(_grid)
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
	b.custom_minimum_size = Vector2(212.0, 96.0)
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
		if (c as GearCell).instance_id == instance_id:
			return c as GearCell
	return null


func _paint_chips() -> void:
	for f: String in FILTERS:
		(_chips[f] as SlateButton).set_family("nav_active" if f == filter else "slate")


func _rebuild(to_top: bool = false) -> void:
	var keep: int = _scroll.scroll_vertical
	for c: Node in _grid.get_children():
		_grid.remove_child(c)
		c.queue_free()
	var shown: int = 0
	for item: Dictionary in GearInfo.sorted(_items, _worn, _hero):
		if filter != "ALL" and GearInfo.slot_of(item) != filter:
			continue
		var iid: String = str(item["instanceId"])
		var cell := GearCell.new()
		cell.name = "Item_%s" % iid
		cell.custom_minimum_size = Vector2(0.0, CELL_H)
		cell.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cell.set_item(item, str(_worn.get(iid, "")), _hero)
		cell.set_selected(iid == selected)
		cell.pressed.connect(func() -> void: item_pressed.emit(iid))
		_grid.add_child(cell)
		shown += 1
	_count.text = "%d" % _items.size()
	_empty.visible = shown == 0
	_empty.text = "Nothing here yet.\nOpen chests in the SHOP tab to find gear." if _items.is_empty() else Loc.t("No %s in the bag.") % Loc.t(filter).to_lower()
	_scroll.set_deferred("scroll_vertical", 0 if to_top else keep)
