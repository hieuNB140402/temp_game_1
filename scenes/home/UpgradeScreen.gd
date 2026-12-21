class_name UpgradeScreen
extends GearSheet
## The upgrade screen (the bag's UPGRADE button, or UPGRADE in an item dialog): a card for the item being upgraded (each stat now and
## after the next level, the cost against the wallet, UPGRADE, and the watch-an-ad relief when the wallet falls short), over the bag
## as an item picker. Costs and the level cap are data/economy.json `upgrade`, read by InventoryManager.get_upgrade_cost.

var hero_id: String = ""
var instance_id: String = ""
var upgrade_btn: SlateButton
var relief_btn: SlateButton

var _wallet: Label
var _card: VBoxContainer
var _bag: GearBag
var _pending_relief: String = ""


func open_for(new_hero_id: String, new_instance_id: String = "") -> void:
	hero_id = new_hero_id
	_build_screen("UPGRADE GEAR")
	_wallet = _label("", 30, UiKit.CREAM)
	_wallet.name = "WalletLbl"
	body.add_child(_wallet)
	_card = VBoxContainer.new()
	_card.add_theme_constant_override("separation", 12)
	body.add_child(_card)
	_bag = GearBag.new(false, "YOUR GEAR")
	_bag.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_bag.item_pressed.connect(_select)
	body.add_child(_bag)
	instance_id = new_instance_id if not new_instance_id.is_empty() else _first_item()
	get_tree().root.get_node("EventBus").connect("ad_reward_granted", _on_ad_rewarded)
	_refresh()


## The weapon the hero wears, else any worn piece, else the best item in the bag.
func _first_item() -> String:
	var im: Node = get_tree().root.get_node("InventoryManager")
	var map: Dictionary = im.call("get_equipped_map", hero_id)
	for slot: String in GearInfo.SLOTS:
		if not str(map.get(slot, "")).is_empty():
			return str(map[slot])
	var items: Array[Dictionary] = GearInfo.sorted(im.call("get_inventory"), {}, "")
	return str(items[0]["instanceId"]) if not items.is_empty() else ""


func _select(iid: String) -> void:
	instance_id = iid
	_refresh()


func _refresh() -> void:
	var sm: Node = get_tree().root.get_node("SaveManager")
	var im: Node = get_tree().root.get_node("InventoryManager")
	_wallet.text = Loc.t("%s gold   ·   %d stones") % [UiKit.fmt_int(int(sm.call("get_currency", "gold"))), int(sm.call("get_currency", "upgradeStones"))]
	_bag.set_items(im.call("get_inventory"), GearInfo.worn_by(), hero_id)
	_bag.set_selected(instance_id)
	for c: Node in _card.get_children():
		_card.remove_child(c)
		c.queue_free()
	upgrade_btn = null
	relief_btn = null
	var item: Dictionary = im.call("get_item_instance", instance_id)
	if item.is_empty():
		_card.add_child(_label("No gear yet. Open chests in the SHOP tab.", 28, UiTokens.TEXT_MUTED))
		return
	var level: int = int(item["level"])
	var cost: Dictionary = im.call("get_upgrade_cost", instance_id)
	var maxed: bool = bool(cost["maxed"])
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 20)
	_card.add_child(head)
	var pic := GearCell.new()
	pic.custom_minimum_size = Vector2(150.0, 150.0)
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.set_item(item, str(GearInfo.worn_by().get(instance_id, "")), hero_id)
	head.add_child(pic)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.alignment = BoxContainer.ALIGNMENT_CENTER
	head.add_child(info)
	info.add_child(_label(GearInfo.item_name(item), 36, GearInfo.RANK_COL.get(GearInfo.rank(item), UiKit.CREAM) as Color))
	info.add_child(_label("%s  ·  Lv.%d%s" % [GearInfo.rank(item), level, Loc.t("  MAX") if maxed else "  >  Lv.%d" % (level + 1)], 28, UiKit.CREAM))
	var now: Array[Dictionary] = GearInfo.rows(item)
	var nxt: Dictionary = {}
	if not maxed:
		for r: Dictionary in GearInfo.rows(item, level + 1):
			nxt[str(r["id"])] = r
	for r: Dictionary in now:
		if bool(r["passive"]):
			continue
		var hb := HBoxContainer.new()
		var name_lbl: Label = _label(str(r["label"]), 30, UiKit.CREAM)
		name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hb.add_child(name_lbl)
		var kind: String = str(r["kind"])
		var v: float = float(r["value"])
		var after: float = float((nxt.get(str(r["id"]), r) as Dictionary)["value"])
		hb.add_child(_label(GearInfo.fmt(kind, v), 30, UiKit.GOLD))
		if not maxed:
			hb.add_child(_label("  >  ", 28, UiTokens.TEXT_MUTED))
			hb.add_child(_label(GearInfo.fmt(kind, after), 30, UiTokens.JADE_LIGHT))
		_card.add_child(hb)
	var relief: Dictionary = get_tree().root.get_node("RetentionSystem").call("evaluate_upgrade_relief", instance_id)
	var short_gold: bool = int(relief["missingGold"]) > 0
	var short_stones: bool = int(relief["missingStones"]) > 0
	var price := HBoxContainer.new()
	price.add_theme_constant_override("separation", 12)
	_card.add_child(price)
	if not maxed:
		price.add_child(UiKit.icon_rect("coin", 48))
		price.add_child(_label(UiKit.fmt_int(int(cost["gold"])), 32, UiTokens.BLOOD_LIGHT if short_gold else UiKit.GOLD))
		price.add_child(UiKit.icon_rect("stone", 48))
		price.add_child(_label(str(int(cost["upgradeStones"])), 32, UiTokens.BLOOD_LIGHT if short_stones else UiKit.CYAN))
	upgrade_btn = _button("MAXED" if maxed else "UPGRADE", "gold", 104, "bolt")
	upgrade_btn.name = "UpgradeBtn"
	upgrade_btn.disabled = maxed or short_gold or short_stones
	upgrade_btn.pressed.connect(_on_upgrade)
	price.add_child(upgrade_btn)
	if bool(relief["eligible"]):
		var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
		var online: bool = true if mon == null else bool(mon.call("is_online"))
		relief_btn = _button(_relief_text(int(relief["missingGold"]), int(relief["missingStones"])) if online else "Relief (offline)", "reward", 96, "ad")
		relief_btn.name = "ReliefBtn"
		relief_btn.disabled = not online
		relief_btn.pressed.connect(_on_relief)
		_card.add_child(relief_btn)


## The ad button names only what is missing: never "+0 gold".
func _relief_text(gold: int, stones: int) -> String:
	if gold > 0 and stones > 0:
		return Loc.t("Watch ad: +%d gold, +%d stones") % [gold, stones]
	return Loc.t("Watch ad: +%d gold") % gold if gold > 0 else Loc.t("Watch ad: +%d stones") % stones


func _on_upgrade() -> void:
	if bool((get_tree().root.get_node("InventoryManager").call("upgrade_item", instance_id) as Dictionary).get("upgraded", false)):
		_refresh()


func _on_relief() -> void:
	var rs: Node = get_tree().root.get_node("RetentionSystem")
	if not bool((rs.call("evaluate_upgrade_relief", instance_id) as Dictionary).get("eligible", false)):
		return
	_pending_relief = instance_id
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", "upgrade_relief_pack")
	else:
		rs.call("claim_upgrade_relief", _pending_relief)
		_pending_relief = ""
		_refresh()


func _on_ad_rewarded(placement_id: String) -> void:
	if placement_id == "upgrade_relief_pack" and not _pending_relief.is_empty():
		get_tree().root.get_node("RetentionSystem").call("claim_upgrade_relief", _pending_relief)
		_pending_relief = ""
		_refresh()
