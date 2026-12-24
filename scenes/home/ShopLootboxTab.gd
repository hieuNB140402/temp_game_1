class_name ShopLootboxTab
extends Control
## The Shop tab (owner, 2026-12-21): ONE scrolling page of two parts.
##   THE CHESTS: the A chest card (box_standard, pale) and the S chest card (box_golden, violet), then the strip with what the last opening
##     gave (ShopChestCard, ShopResultStrip).
##   THE STORE: HEROES (BUY for Gems, ShopHeroes), KEYS (a normal and a special key, singles and bundles from data/shop.json, ShopKeys), FREE
##     REWARDS (a rewarded ad per daily ad offer, ShopRewards).
## The content sits in the tab's column; a short screen scrolls. Spec: docs/ai_specs/02_economy_monetization.md section 1.

signal back_pressed

var scroll: ScrollContainer
var strip: ShopResultStrip

var _page: VBoxContainer
var _cards: Dictionary = {}   # box id -> ShopChestCard
var _heroes: ShopHeroes
var _keys: ShopKeys
var _rewards: ShopRewards
var _pending_ad_box: String = ""
var _tick: float = 0.0
var _dirty: bool = false


func _ready() -> void:
	var column := VBoxContainer.new()   # the head stays, the page under it scrolls
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 28.0; column.offset_right = -28.0; column.offset_top = 24.0; column.offset_bottom = -8.0
	column.add_theme_constant_override("separation", 26)
	add_child(column)
	column.add_child(TabHeader.with_back("RELIQUARY", back_pressed.emit))
	scroll = ScrollContainer.new()
	scroll.name = "ShopScroll"
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	column.add_child(scroll)
	_page = VBoxContainer.new()
	_page.name = "ShopPage"
	_page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_page.add_theme_constant_override("separation", 22)
	scroll.add_child(_page)
	_page.add_child(ShopStyle.part_title("THE CHESTS", "PartChests"))
	for box: Dictionary in (_root("DataManager").call("get_all_lootboxes") as Array):
		var card: ShopChestCard = ShopChestCard.new().build(box)
		card.open_requested.connect(_on_open_requested)
		card.ten_requested.connect(_open_ten)
		card.rates_requested.connect(_show_rates)
		_cards[card.box_id] = card
		_page.add_child(card)
	strip = ShopResultStrip.new()
	_page.add_child(strip)
	_page.add_child(ShopStyle.part_title("THE STORE", "PartStore"))
	_heroes = ShopHeroes.new()
	_heroes.buy_requested.connect(_on_buy_hero)
	_page.add_child(_heroes)
	_keys = ShopKeys.new()
	_keys.buy_requested.connect(_on_buy_keys)
	_page.add_child(_keys)
	_rewards = ShopRewards.new()
	_page.add_child(_rewards)
	var tail := Control.new()   # a little air under the last block
	tail.custom_minimum_size = Vector2(0.0, 12.0)
	_page.add_child(tail)
	var bus: Node = _root("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)
	bus.connect("currencies_updated", func(_c: Dictionary) -> void: _queue_refresh())
	visibility_changed.connect(func() -> void:
		if visible:
			refresh()
	)
	refresh()


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_tick += delta
	if _tick >= 1.0:   # the free ad's countdown
		_tick = 0.0
		for v: Variant in _cards.values():
			var c: ShopChestCard = v as ShopChestCard
			if c.counting_down():
				c.refresh(_online())


## Everything shown, brought up to date with the wallet, the keys, the pity counts, the heroes and today's ads.
func refresh() -> void:
	_dirty = false
	if _heroes == null:
		return
	var online: bool = _online()
	for v: Variant in _cards.values():
		(v as ShopChestCard).refresh(online)
	_heroes.refresh()
	_keys.refresh()
	_rewards.refresh()


## A currency changed (a purchase, an ad, the AFK chest...): refresh once, after the change, and only while the tab shows.
func _queue_refresh() -> void:
	if _dirty or not is_visible_in_tree():
		return
	_dirty = true
	refresh.call_deferred()


func _on_open_requested(box_id: String, mode: String) -> void:
	if mode == "AD":
		_request_ad_box(box_id)
	else:
		_open_box(box_id, mode)


func _open_box(box_id: String, mode: String) -> void:
	var res: Dictionary = _root("InventoryManager").call("open_lootbox", box_id, mode)
	strip.show_result(res, str((_root("DataManager").call("get_lootbox", box_id) as Dictionary).get("name", "")))
	if bool(res.get("opened", false)):
		scroll.ensure_control_visible.call_deferred(strip)
	refresh()


## Ten at once: a dialog shows all ten, the strip keeps the best.
func _open_ten(box_id: String, mode: String) -> void:
	var res: Dictionary = ChestTen.open(box_id, mode)
	var box_name: String = str((_root("DataManager").call("get_lootbox", box_id) as Dictionary).get("name", ""))
	if bool(res["opened"]):
		var results: Array[Dictionary] = res["results"]
		var top: Dictionary = ChestTen.best(results).duplicate()
		top["opened"] = true
		strip.show_result(top, box_name, results.size())
		var dlg := ChestTenDialog.new()
		GearInfo.popup_host(self).add_child(dlg)
		dlg.open_for(results, box_name)
	else:
		strip.show_result(res, box_name)
	refresh()


func _show_rates(box_id: String) -> void:
	var dlg := ChestRatesDialog.new()
	GearInfo.popup_host(self).add_child(dlg)
	dlg.open_for(_root("DataManager").call("get_lootbox", box_id) as Dictionary)


func _on_buy_hero(hero_id: String) -> void:
	HeroUnlock.unlock(hero_id)
	refresh()


func _on_buy_keys(block: String, count: int) -> void:
	ShopData.buy_keys(block, count)
	refresh()


func _request_ad_box(box_id: String) -> void:
	if not ShopAds.can_open_free_ad(box_id):
		refresh()
		return
	_pending_ad_box = box_id
	var mon: Node = _root("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", "lootbox_ad")
	else:
		_on_ad_rewarded("lootbox_ad")


func _on_ad_rewarded(placement_id: String) -> void:
	if placement_id == "lootbox_ad" and not _pending_ad_box.is_empty():
		var bid: String = _pending_ad_box
		_pending_ad_box = ""
		_open_box(bid, "AD")


func _on_ad_failed(placement_id: String) -> void:
	if placement_id == "lootbox_ad":
		_pending_ad_box = ""


func _online() -> bool:
	var mon: Node = _root("MonetizationManager")
	return true if mon == null else bool(mon.call("is_online"))


func _root(node_name: String) -> Node:
	return get_tree().root.get_node_or_null(node_name)
