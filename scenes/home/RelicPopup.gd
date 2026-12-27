class_name RelicPopup
extends GearSheet
## The Relic screen (a tap on a Relic slot of the HERO screen). Above, the altar (RelicAltar): the Relic on show and the three slots. Then what it does,
## the numbers its next level brings, EQUIP or TAKE OUT and UPGRADE with its price. Below, every Relic of data/relics.json, the owned ones first; one
## not found yet is a dark shape and says where Relics come from. EQUIP fills the slot that is lit: a tap on a slot lights it. Rules: RelicVault.

const WALL: String = "res://assets/sprites/backgrounds/bg_home.png"
const EDGE: float = 24.0
const GAP: float = 14.0
const TEXT_H: float = 214.0
const BUTTONS_H: float = 116.0
const TALL: float = 2150.0    # from this height on the Relics take three rows of larger cells

var slot: int = 0
var pick: String = ""
var altar: RelicAltar
var cells: Dictionary = {}     # relic id -> its RelicCell in the list
var equip_btn: SlateButton
var upgrade_btn: SlateButton

var _wallet: Dictionary = {}   # currency id -> its CostChip
var _page: Control
var _head: Control
var _purse: Control
var _text: Panel
var _words: VBoxContainer
var _buttons: HBoxContainer
var _foot: Panel
var _grid: GridContainer


func open_for(new_slot: int) -> void:
	slot = new_slot
	_build()
	pick = RelicVault.equipped()[slot]
	if pick.is_empty(): pick = _first_free()
	_refresh()
	UiMotion.fade_in(self, 0.15)


## The first Relic owned and not worn; else the first of the list.
func _first_free() -> String:
	var worn: Array[String] = RelicVault.equipped()
	for id: String in cells:
		if RelicVault.level(id) > 0 and not worn.has(id): return id
	return str(cells.keys()[0])


func _build() -> void:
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
	var frame := SafeFrame.new()   # clear of the notch and the bars, centred, at most 1080 wide
	frame.pad = Vector4(8.0, 8.0, 8.0, 8.0)
	add_child(frame)
	_page = Control.new()
	_page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(_page)
	altar = RelicAltar.new()
	altar.slot_pressed.connect(_on_slot)
	_page.add_child(altar)
	_head = TabHeader.with_back("RELICS", close)
	_page.add_child(_head)
	_purse = VBoxContainer.new()
	_page.add_child(_purse)
	_wallet = CostChip.wallet(_purse, ["upgradeStones", "gold"])
	_text = Panel.new()
	_text.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	_page.add_child(_text)
	_words = VBoxContainer.new()
	_words.alignment = BoxContainer.ALIGNMENT_CENTER
	_words.add_theme_constant_override("separation", 10)
	_text.add_child(_words)
	_words.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)   # anchored: it shrinks back once the text knows its width
	_words.offset_left = 44.0; _words.offset_right = -44.0; _words.offset_top = 24.0; _words.offset_bottom = -24.0
	_buttons = HBoxContainer.new()
	_buttons.add_theme_constant_override("separation", 14)
	_page.add_child(_buttons)
	_foot = Panel.new()
	_foot.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	_page.add_child(_foot)
	_grid = GridContainer.new()
	_foot.add_child(_grid)
	_fill_grid()
	_page.resized.connect(_place)
	_place()


func _fill_grid() -> void:
	var owned: Array[String] = []
	var missing: Array[String] = []
	for d: Dictionary in get_tree().root.get_node("DataManager").call("get_all_relics"):
		(owned if RelicVault.level(str(d["id"])) > 0 else missing).append(str(d["id"]))
	for id: String in owned + missing:
		var c := RelicCell.new()
		c.name = "Relic_%s" % id
		c.pressed.connect(_on_pick.bind(id))
		_grid.add_child(c)
		cells[id] = c


func _place() -> void:
	var s: Vector2 = _page.size
	if s.x < 300.0: return
	_head.position = Vector2(8.0, 14.0); _head.size = Vector2(s.x - 16.0, 130.0)
	_purse.position = Vector2(s.x * 0.5 - 340.0, 162.0); _purse.size = Vector2(680.0, 0.0)
	var columns: int = 4 if s.y >= TALL else 6
	var rows: int = ceili(float(cells.size()) / float(columns))
	var cell := Vector2.ONE * floorf((s.x - EDGE * 2.0 - GAP * float(columns - 1)) / float(columns))
	cell.y = minf(cell.y, 200.0)
	_grid.columns = columns
	for g: String in ["h_separation", "v_separation"]: _grid.add_theme_constant_override(g, int(GAP))
	for c: RelicCell in cells.values(): c.custom_minimum_size = cell
	var foot: float = float(rows) * (cell.y + GAP) - GAP + EDGE * 2.0
	var y: float = s.y - foot
	_foot.position = Vector2(0.0, y); _foot.size = Vector2(s.x, foot)
	_grid.position = Vector2(EDGE, EDGE); _grid.size = Vector2.ZERO
	y -= GAP + BUTTONS_H
	_buttons.position = Vector2(0.0, y); _buttons.size = Vector2(s.x, BUTTONS_H)
	y -= GAP + TEXT_H
	_text.position = Vector2(0.0, y); _text.size = Vector2(s.x, TEXT_H)
	altar.position = Vector2.ZERO; altar.size = Vector2(s.x, y - GAP)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_inside_tree(): close()   # the phone's Back


func _refresh() -> void:
	var sm: Node = get_tree().root.get_node("SaveManager")
	for cur: String in _wallet: (_wallet[cur] as CostChip).set_amount(int(sm.call("get_currency", cur)))
	var worn: Array[String] = RelicVault.equipped()
	for id: String in cells:
		var c: RelicCell = cells[id] as RelicCell
		c.set_relic(id, worn.find(id))
		c.set_selected(id == pick)
	altar.show_relic(pick, slot)
	_show_words()
	_show_buttons(worn)


func _clear(box: Control) -> void:
	for c: Node in box.get_children():
		box.remove_child(c)
		c.queue_free()


## What it does, and under it each number the next level changes.
func _show_words() -> void:
	_clear(_words)
	var lvl: int = RelicVault.level(pick)
	var what: RichTextLabel = SkillText.label(RelicVault.describe(pick, maxi(1, lvl)), 28)
	what.name = "What"
	what.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_words.add_child(what)
	var next: Array = RelicVault.next_numbers(pick, lvl) if lvl > 0 else []
	if next.is_empty(): return
	var row := HBoxContainer.new()
	row.name = "Next"
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 40)
	_words.add_child(row)
	for pair: Array in next:
		var one := HBoxContainer.new()
		one.add_theme_constant_override("separation", 10)
		row.add_child(one)
		one.add_child(ArchiveArt.text(str(pair[0]), 28, UiTokens.TEXT_MUTED))
		var to := TextureRect.new()
		to.texture = UiKit.chevron(1)
		to.modulate = UiTokens.JADE_LIGHT
		to.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		to.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		to.custom_minimum_size = Vector2(20.0, 26.0)
		one.add_child(to)
		one.add_child(ArchiveArt.text(str(pair[1]), 34, UiTokens.JADE_LIGHT))


func _show_buttons(worn: Array[String]) -> void:
	_clear(_buttons)
	equip_btn = null
	upgrade_btn = null
	if RelicVault.level(pick) <= 0:
		var from: Label = ArchiveArt.text("Found on Elites, Bosses and in the Abyss.", 28, UiTokens.TEXT_MUTED, true, true)
		from.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_buttons.add_child(from)
		return
	var at: int = worn.find(pick)
	equip_btn = _button("TAKE OUT" if at >= 0 else "EQUIP", "slate" if at >= 0 else "play", BUTTONS_H)
	equip_btn.name = "EquipBtn"
	equip_btn.pressed.connect(func() -> void:
		if at >= 0: RelicVault.unequip(at)
		else: RelicVault.equip(pick, slot)
		_refresh())
	_buttons.add_child(equip_btn)
	var cost: Dictionary = RelicVault.upgrade_cost(pick)
	var maxed: bool = bool(cost["maxed"])
	upgrade_btn = _button("MAXED" if maxed else "UPGRADE", "gold", BUTTONS_H)
	upgrade_btn.name = "UpgradeBtn"
	upgrade_btn.size_flags_stretch_ratio = 2.0
	upgrade_btn.disabled = maxed
	upgrade_btn.pressed.connect(_on_upgrade)
	_buttons.add_child(upgrade_btn)
	if maxed: return
	var sm: Node = get_tree().root.get_node("SaveManager")
	for cur: String in ["upgradeStones", "gold"]:
		var short: bool = int(sm.call("get_currency", cur)) < int(cost[cur])
		upgrade_btn.label.get_parent().add_child(CostChip.new().setup(cur, int(cost[cur]), 27, short).as_price())
		upgrade_btn.disabled = upgrade_btn.disabled or short
	ButtonKit.sync_lock_dim(upgrade_btn)


## A worn Relic lights the slot it is in.
func _on_pick(id: String) -> void:
	pick = id
	var at: int = RelicVault.equipped().find(id)
	if at >= 0: slot = at
	_refresh()


## The slot lights up, and what is in it comes on the plinth; an empty one keeps the Relic on show unless that is worn elsewhere.
func _on_slot(i: int) -> void:
	slot = i
	var worn: Array[String] = RelicVault.equipped()
	if not worn[i].is_empty(): pick = worn[i]
	elif worn.has(pick): pick = _first_free()
	_refresh()


func _on_upgrade() -> void:
	if not bool(RelicVault.upgrade(pick).get("upgraded", false)): return
	_refresh()
	altar.flash()
