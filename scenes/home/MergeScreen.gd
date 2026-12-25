class_name MergeScreen
extends GearSheet
## The merge screen (MERGE on the HERO screen). Above, the altar (MergeAltar): the three pieces that would be spent and the result, one rank up at
## level 1, of the kind of the one of the three that is tapped (`keep_id`). Below, a tab for every group of three or more pieces of one slot and rank
## (GearInfo.merge_groups), the pieces of the open one (a tap puts one in or takes it out) and MERGE under the thumb. A group starts with the three
## not worn and lowest in level. A long screen gives its room to the pieces.

const WALL: String = "res://assets/sprites/backgrounds/bg_home.png"
const COLUMNS: int = 6
const FIRST_CELLS: int = 24   # made at once; the rest a few a frame
const NEXT_CELLS: int = 6
const FOOT_MIN: float = 700.0 # the lower card on a short screen: the altar shrinks for it
const EDGE: float = 24.0
const TAB: Vector2 = Vector2(245.0, 108.0)

var group_key: String = ""
var keep_id: String = ""
var merge_btn: SlateButton
var picked: Array[String] = []   # up to three instance ids of the group on show
var altar: MergeAltar

var _page: Control
var _head: Control
var _foot: Panel
var _col: VBoxContainer
var _tab_scroll: ScrollContainer
var _tabs: HBoxContainer
var _hint: Label
var _list: ScrollContainer
var _grid: GridContainer
var _none: Label
var _go: SlateButton
var _groups: Dictionary = {}     # key -> group
var _worn: Dictionary = {}
var _cells: Dictionary = {}      # instance id -> its GearCell in the list
var _todo: Array = []            # pieces still to get their cell
var _hush: Control               # over everything while the pieces burn: a tap ends it


func open() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var wall := TextureRect.new()
	wall.texture = load(WALL) as Texture2D
	wall.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wall.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	wall.modulate = Color(0.6, 0.6, 0.62)
	wall.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	wall.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(wall)
	var frame := SafeFrame.new()
	frame.pad = Vector4(8.0, 8.0, 8.0, 8.0)
	add_child(frame)
	_page = Control.new()
	_page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(_page)
	altar = MergeAltar.new()
	altar.keep_pressed.connect(func(iid: String) -> void:
		if altar.rite != null: return
		keep_id = iid
		_show_pick())
	_page.add_child(altar)
	_head = TabHeader.with_back("MERGE GEAR", close)
	_page.add_child(_head)
	_build_foot()
	_page.resized.connect(_place)
	_place()
	_refresh()
	UiMotion.fade_in(self, 0.15)


func _build_foot() -> void:
	_foot = Panel.new()
	_foot.name = "Card"
	_foot.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	_page.add_child(_foot)
	_col = VBoxContainer.new()
	_col.add_theme_constant_override("separation", 12)
	_foot.add_child(_col)
	_tab_scroll = ScrollContainer.new()   # more than four groups: swiped sideways
	_tab_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_tab_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	_col.add_child(_tab_scroll)
	_tabs = HBoxContainer.new()
	_tabs.add_theme_constant_override("separation", 12)
	_tab_scroll.add_child(_tabs)
	_hint = ArchiveArt.text("", 25, UiTokens.TEXT_MUTED)
	_col.add_child(_hint)
	_list = ScrollContainer.new()
	_list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_list.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_col.add_child(_list)
	var room := MarginContainer.new()   # the glow of a picked piece stays inside the list
	room.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for side: String in ["left", "top", "bottom"]: room.add_theme_constant_override("margin_" + side, 10)
	_list.add_child(room)
	_grid = GridContainer.new()
	_grid.columns = COLUMNS
	_grid.add_theme_constant_override("h_separation", 16)
	_grid.add_theme_constant_override("v_separation", 16)
	room.add_child(_grid)
	_none = ArchiveArt.text("Nothing to merge yet.\nCollect three items of one slot and rank.", 30, UiTokens.TEXT_MUTED)
	_none.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_col.add_child(_none)
	_go = _button("MERGE", "play", 116.0, "star")
	_go.name = "MergeBtn"
	_go.pressed.connect(_on_merge)
	_col.add_child(_go)


func _place() -> void:
	var s: Vector2 = _page.size
	if s.x < 300.0: return
	_head.position = Vector2(8.0, 14.0); _head.size = Vector2(s.x - 16.0, 130.0)
	var top: float = minf(MergeAltar.TALL, s.y - FOOT_MIN)
	altar.position = Vector2.ZERO; altar.size = Vector2(s.x, top)
	_foot.position = Vector2(0.0, top); _foot.size = Vector2(s.x, s.y - top)
	_col.position = Vector2(EDGE, 22.0); _col.size = _foot.size - Vector2(EDGE * 2.0, 44.0)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_inside_tree(): close()   # the phone's Back


func _clear(box: Control) -> void:
	for c: Node in box.get_children():
		box.remove_child(c)
		c.queue_free()


## The bag changed: the groups again, and the three on offer (the same group when it still has three).
func _refresh() -> void:
	_worn = GearInfo.worn()
	_groups.clear()
	var first: String = ""
	for g: Dictionary in GearInfo.merge_groups():
		_groups[str(g["key"])] = g
		if first.is_empty(): first = str(g["key"])
	var any: bool = not _groups.is_empty()
	for c: Control in [_tab_scroll, _list, _go]: c.visible = any
	_none.visible = not any
	merge_btn = _go if any else null
	if any: show_group(group_key if _groups.has(group_key) else first)
	else:
		picked.clear(); keep_id = ""
		_clear(_grid); _cells.clear(); _todo.clear()
		_show_pick()


## Opens a group's tab: its pieces, the first three of them on the altar.
func show_group(key: String) -> void:
	if altar.rite != null: return   # the pieces are burning: nothing can be picked until the new one is there
	_offer(key)
	_make_tabs()
	_clear(_grid)
	_cells.clear()
	_todo = ((_groups[key] as Dictionary)["items"] as Array).duplicate()
	_make_cells(FIRST_CELLS)
	_list.scroll_vertical = 0
	_show_pick()


## Takes the first three of a group, `with_id` among them when given.
func _offer(key: String, with_id: String = "") -> void:
	group_key = key
	picked.clear()
	if not with_id.is_empty(): picked.append(with_id)
	for it: Variant in (_groups[key] as Dictionary)["items"] as Array:
		var iid: String = str((it as Dictionary)["instanceId"])
		if picked.size() < 3 and not picked.has(iid): picked.append(iid)
	keep_id = picked[0]


func _make_tabs() -> void:
	_clear(_tabs)
	for key: String in _groups:
		var tab: Button = _tab(_groups[key] as Dictionary)
		_tabs.add_child(tab)
		if key == group_key: _tab_scroll.ensure_control_visible.call_deferred(tab)


## A group's tab: the slot's picture, the rank step and how many pieces it has.
func _tab(g: Dictionary) -> Button:
	var key: String = str(g["key"])
	var b := Button.new()
	b.name = "Group_%s" % key.replace("|", "_")
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = TAB if _groups.size() <= 4 else TAB - Vector2(20.0, 0.0)   # the fifth shows its edge
	ButtonKit.set_faces(b, "nav_active" if key == group_key else "slate")
	b.pressed.connect(func() -> void: if key != group_key: show_group(key))
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.offset_left = 22.0; row.offset_right = -18.0
	row.add_theme_constant_override("separation", 10)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(row)
	var pic: TextureRect = UiKit.icon_rect(str(GearInfo.SLOT_ICONS[g["slot"]]), 64)
	pic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(pic)
	var words := VBoxContainer.new()
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	words.add_theme_constant_override("separation", -4)
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(words)
	var up: String = RankStyle.GEAR_ORDER[RankStyle.gear_index(str(g["rank"])) + 1]
	words.add_child(ArchiveArt.text("%s > %s" % [g["rank"], up], 25, (GearInfo.RANK_COL.get(g["rank"], UiKit.CREAM) as Color).lightened(0.3), false))
	words.add_child(ArchiveArt.text("x%d" % (g["items"] as Array).size(), 25, UiKit.CREAM, false))
	return b


func _make_cells(budget: int) -> void:
	var side: float = floorf((_page.size.x - EDGE * 2.0 - 28.0 - 16.0 * float(COLUMNS - 1)) / float(COLUMNS))
	while budget > 0 and not _todo.is_empty():
		budget -= 1
		var item: Dictionary = _todo.pop_front() as Dictionary
		var iid: String = str(item["instanceId"])
		var c := GearCell.new()
		c.name = "Pick_%s" % iid
		c.custom_minimum_size = Vector2(side, side)
		c.set_item(item, _worn.has(iid))
		c.set_selected(picked.has(iid))
		c.pressed.connect(_on_pick.bind(iid, group_key))
		_grid.add_child(c)
		_cells[iid] = c
	set_process(not _todo.is_empty())


func _process(_delta: float) -> void: _make_cells(NEXT_CELLS)


func _on_pick(iid: String, key: String) -> void:
	if altar.rite != null: return
	if key != group_key:
		show_group(key)
		_offer(key, iid)
	elif picked.has(iid):
		picked.erase(iid)
	else:
		if picked.size() >= 3:   # full: it takes the place of the last one that is not the one to keep
			picked.remove_at(2 if picked[2] != keep_id else 1)
		picked.append(iid)
	if not picked.has(keep_id): keep_id = picked[0] if not picked.is_empty() else ""
	_show_pick()


## The altar for what is picked now, the marks in the list and the button.
func _show_pick() -> void:
	for iid: String in _cells: (_cells[iid] as GearCell).set_selected(picked.has(iid))
	var im: Node = get_tree().root.get_node("InventoryManager")
	var items: Array[Dictionary] = []
	for iid: String in picked: items.append(im.call("get_item_instance", iid) as Dictionary)
	var out: Dictionary = {}
	if not keep_id.is_empty():
		out = {"instanceId": "", "templateId": GearInfo.merges_into(str((im.call("get_item_instance", keep_id) as Dictionary)["templateId"])), "level": 1}
	altar.show_pick(items, _worn, keep_id, out, group_key.get_slice("|", 0) if not _groups.is_empty() else "")
	var any_worn: bool = picked.any(func(iid: String) -> bool: return _worn.has(iid))
	_hint.visible = not _groups.is_empty()
	_hint.text = "A worn item is used here: it comes off when you merge." if any_worn else "Tap one of the three above to keep its kind."
	_hint.add_theme_color_override("font_color", UiKit.CYAN if any_worn else UiTokens.TEXT_MUTED)
	var ready_: bool = picked.size() == 3
	_go.disabled = not ready_
	_go.label.text = "MERGE" if ready_ else "PICK 3 ITEMS"


func _on_merge() -> void:
	if altar.rite != null or not bool((get_tree().root.get_node("InventoryManager").call("merge_items", picked, keep_id) as Dictionary).get("merged", false)): return
	for iid: String in picked:
		if _cells.has(iid): (_cells[iid] as GearCell).modulate.a = 0.25   # spent
	_go.disabled = true
	_hush = Control.new()
	_hush.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_hush.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed: altar.skip())
	add_child(_hush)
	altar.burn(func() -> void:
		_hush.queue_free()
		_refresh())
