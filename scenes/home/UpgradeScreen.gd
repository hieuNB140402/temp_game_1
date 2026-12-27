class_name UpgradeScreen
extends GearSheet
## The upgrade screen (UPGRADE on the HERO screen or in an item dialog; PLAN Task 20.87), a forge: the piece being upgraded on the dais between what is
## worn and what the next level brings (ForgeStage), its passive, UPGRADE with its cost, the watch-an-ad relief when the wallet falls short, and
## the bag as a picker (BagStrip, and BagDrawer for all of it). Costs and the level cap are data/economy.json `upgrade`, read by
## InventoryManager.get_upgrade_cost.

const EDGE: float = 18.0
const STAGE_H: float = 800.0   # the least the stage gets; the strip under it takes its rows out of the rest
const GAP: int = 14
const PASSIVE_H: float = 156.0   # a name and two lines: the same for every piece
const UPGRADE_H: float = 124.0

var instance_id: String = ""
var upgrade_btn: SlateButton
var relief_btn: SlateButton

var _wallet: Dictionary = {}   # currency id -> its CostChip
var _stage: ForgeStage
var _card: VBoxContainer       # the passive, UPGRADE and the relief: rebuilt for each piece
var _strip: BagStrip
var _drawer: BagDrawer
var _pending_relief: String = ""


func open_for(new_instance_id: String = "") -> void:
	_build_forge()
	instance_id = new_instance_id if not new_instance_id.is_empty() else _first_item()
	get_tree().root.get_node("EventBus").connect("ad_reward_granted", _on_ad_rewarded)
	_refresh()


func _build_forge() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var wall := TextureRect.new()
	wall.texture = load("res://assets/sprites/backgrounds/bg_home.png") as Texture2D
	wall.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	wall.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wall.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	wall.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wall.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(wall)
	_make_dim()
	dim.color.a = 0.62
	var frame := SafeFrame.new()   # clear of the notch and the bars, centred, at most 1080 wide
	frame.pad = Vector4(EDGE, 24.0, EDGE, 14.0)
	add_child(frame)
	body = VBoxContainer.new()
	body.add_theme_constant_override("separation", GAP)
	frame.add_child(body)
	body.add_child(TabHeader.with_back("UPGRADE GEAR", close))
	var purse := MarginContainer.new()
	for side: String in ["margin_left", "margin_right"]: purse.add_theme_constant_override(side, 170)
	purse.add_theme_constant_override("margin_top", 8)
	body.add_child(purse)
	_wallet = CostChip.wallet(purse, ["upgradeStones", "gold"])
	_stage = ForgeStage.new()
	_stage.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_stage.slot_pressed.connect(_on_slot)
	body.add_child(_stage)
	_card = VBoxContainer.new()
	_card.add_theme_constant_override("separation", GAP)
	body.add_child(_card)
	_strip = BagStrip.new()
	_strip.with_tools = false
	_strip.open_pressed.connect(_open_bag)
	_strip.item_pressed.connect(_select)
	body.add_child(_strip)
	var over := SafeFrame.new()
	add_child(over)
	var room := Control.new()   # the drawer slides: it needs a parent that does not lay it out
	room.mouse_filter = Control.MOUSE_FILTER_IGNORE
	over.add_child(room)
	_drawer = BagDrawer.new()
	_drawer.with_tools = false
	room.add_child(_drawer)
	_drawer.slot_pressed.connect(_on_slot)
	_drawer.bag.item_pressed.connect(_select)
	body.resized.connect(_share)
	UiMotion.fade_in(self, 0.15)


## Back on the phone puts the bag away, then leaves the screen.
func _notification(what: int) -> void:
	if what != NOTIFICATION_WM_GO_BACK_REQUEST or _drawer == null: return
	if _drawer.visible: _drawer.close()
	else: close()


## The strip gets the rows that go in under a stage of STAGE_H; the stage takes what is left. The relief button is taken from the stage, so
## the strip looks the same for every piece.
func _share() -> void:
	var used: float = STAGE_H + PASSIVE_H + UPGRADE_H + float(GAP * body.get_child_count())
	for i: int in range(2): used += (body.get_child(i) as Control).get_combined_minimum_size().y   # the title and the wallet
	_strip.custom_minimum_size.y = BagStrip.tall_for(body.size.y - used, false)


## The worn weapon, else any worn piece, else the best item in the bag.
func _first_item() -> String:
	var im: Node = get_tree().root.get_node("InventoryManager")
	var map: Dictionary = im.call("get_equipped_map")
	for slot: String in GearInfo.SLOTS:
		if not str(map.get(slot, "")).is_empty():
			return str(map[slot])
	var items: Array[Dictionary] = GearInfo.sorted(im.call("get_inventory"), {})
	return str(items[0]["instanceId"]) if not items.is_empty() else ""


## A piece from the stage, the strip or the whole bag comes on the dais.
func _select(iid: String) -> void:
	instance_id = iid
	_drawer.close()
	_refresh()


## A worn piece comes on the dais; a free slot pulls out the bag with that kind of gear.
func _on_slot(slot: String) -> void:
	var iid: String = str((get_tree().root.get_node("InventoryManager").call("get_equipped_map") as Dictionary).get(slot, ""))
	if iid.is_empty(): _open_bag(slot)
	else: _select(iid)


func _open_bag(slot: String = "") -> void:
	_drawer.open(slot)
	_fill_bag()


func _fill_bag() -> void:
	var im: Node = get_tree().root.get_node("InventoryManager")
	var items: Array = im.call("get_inventory")
	var on: Dictionary = GearInfo.worn()
	var map: Dictionary = im.call("get_equipped_map")
	var in_slots: Dictionary = {}
	for slot: String in GearInfo.SLOTS:
		in_slots[slot] = im.call("get_item_instance", str(map.get(slot, "")))
	_stage.set_worn(in_slots, instance_id)
	_strip.selected = instance_id
	_strip.set_items(items, on)
	if _drawer.visible:
		_drawer.set_items(items, on, in_slots)
		_drawer.bag.set_selected(instance_id)


func _refresh() -> void:
	var sm: Node = get_tree().root.get_node("SaveManager")
	var im: Node = get_tree().root.get_node("InventoryManager")
	for cur: String in _wallet: (_wallet[cur] as CostChip).set_amount(Harvest.shown(cur, int(sm.call("get_currency", cur))))
	_fill_bag()
	for c: Node in _card.get_children():
		_card.remove_child(c)
		c.queue_free()
	upgrade_btn = null
	relief_btn = null
	var item: Dictionary = im.call("get_item_instance", instance_id)
	_stage.set_piece(item)
	if not item.is_empty(): _fill_card(item, im.call("get_upgrade_cost", instance_id) as Dictionary)


func _fill_card(item: Dictionary, cost: Dictionary) -> void:
	var maxed: bool = bool(cost["maxed"])
	var sig: VBoxContainer = GearSignature.box(item)
	if sig != null:
		var plate := PanelContainer.new()
		plate.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
		plate.custom_minimum_size = Vector2(0.0, PASSIVE_H)
		_card.add_child(plate)
		sig.alignment = BoxContainer.ALIGNMENT_CENTER
		plate.add_child(sig)
	var relief: Dictionary = get_tree().root.get_node("RetentionSystem").call("evaluate_upgrade_relief", instance_id)
	var short_gold: bool = int(relief["missingGold"]) > 0
	var short_stones: bool = int(relief["missingStones"]) > 0
	upgrade_btn = _button("MAXED" if maxed else "UPGRADE", "gold", UPGRADE_H, "upgrade")
	upgrade_btn.name = "UpgradeBtn"
	upgrade_btn.disabled = maxed or short_gold or short_stones
	upgrade_btn.pressed.connect(_on_upgrade)
	_card.add_child(upgrade_btn)
	if not maxed:
		_chip(upgrade_btn, "upgradeStones", int(cost["upgradeStones"]), short_stones)
		_chip(upgrade_btn, "gold", int(cost["gold"]), short_gold)
	if bool(relief["eligible"]):
		var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
		var online: bool = true if mon == null else bool(mon.call("is_online"))
		relief_btn = _button("WATCH AD" if online else "Relief (offline)", "reward", 96, "ad")
		relief_btn.name = "ReliefBtn"
		relief_btn.disabled = not online
		relief_btn.pressed.connect(_on_relief)
		_card.add_child(relief_btn)
		if online:   # only what is missing: never "+0"
			if short_stones: _chip(relief_btn, "upgradeStones", int(relief["missingStones"]), false, true)
			if short_gold: _chip(relief_btn, "gold", int(relief["missingGold"]), false, true)


## A resource inside a button: a small frame with its icon and number, after the label.
func _chip(btn: SlateButton, currency: String, amount: int, short: bool, plus: bool = false) -> void:
	var chip: CostChip = CostChip.new().setup(currency, amount, 28, short, plus)
	btn.label.get_parent().add_child(chip if plus else chip.as_price())
	ButtonKit.sync_lock_dim(btn)


func _on_upgrade() -> void:
	if bool((get_tree().root.get_node("InventoryManager").call("upgrade_item", instance_id) as Dictionary).get("upgraded", false)):
		_refresh()
		_stage.flash()


func _on_relief() -> void:
	var rs: Node = get_tree().root.get_node("RetentionSystem")
	if not bool((rs.call("evaluate_upgrade_relief", instance_id) as Dictionary).get("eligible", false)):
		return
	_pending_relief = instance_id
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", "upgrade_relief_pack")
	else:
		_take_relief()


func _on_ad_rewarded(placement_id: String) -> void:
	if placement_id == "upgrade_relief_pack" and not _pending_relief.is_empty():
		_take_relief()


func _take_relief() -> void:
	var was: Dictionary = Harvest.purse()
	var from: Rect2 = Harvest.rect_of(relief_btn if is_instance_valid(relief_btn) else _stage as Control)
	get_tree().root.get_node("RetentionSystem").call("claim_upgrade_relief", _pending_relief)
	_pending_relief = ""
	_refresh()
	Harvest.play(self, from, was, _wallet)
