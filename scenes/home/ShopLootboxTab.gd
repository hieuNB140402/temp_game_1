class_name ShopLootboxTab
extends Control
## The Shop tab (owner, 2026-12-25), four pages under one head. CHESTS is the first (ShopShrine: one chest on the plinth, its two buttons, and
## the doors). Behind the doors, one at a time in the same scroll: HEROES (BUY for Gems, ShopHeroes), KEYS (singles and bundles from
## data/shop.json, ShopKeys), REWARDS (a rewarded ad per daily offer and the weekly bonus, ShopRewards). BACK goes to the chests first, then
## Home (`step_back`, the phone's Back key too). Spec: docs/ai_specs/02_economy_monetization.md section 1.

signal back_pressed

const TITLES: Dictionary = {"CHESTS": "RELIQUARY", "HEROES": "HEROES", "KEYS": "KEYS", "REWARDS": "FREE REWARDS"}
const BUY_REST: float = 0.4

var shrine: ShopShrine
var scroll: ScrollContainer
var strip: ShopResultStrip
var page: String = ""

var _title: Label
var _blocks: Dictionary = {}   # page -> its block
var _heroes: ShopHeroes
var _keys: ShopKeys
var _rewards: ShopRewards
var _pending_ad_box: String = ""
var _tick: float = 0.0
var _rest: float = 0.0        # seconds until the next purchase is taken
var _dirty: bool = false


func _ready() -> void:
	var column := VBoxContainer.new()   # the head stays, the page under it scrolls
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 28.0; column.offset_right = -28.0; column.offset_top = 24.0; column.offset_bottom = -8.0
	column.add_theme_constant_override("separation", 26)
	add_child(column)
	var head: Control = TabHeader.with_back("RELIQUARY", func() -> void:
		if not step_back(): back_pressed.emit()
	)
	_title = head.find_children("*", "Label", true, false)[0] as Label
	column.add_child(head)
	var boxes: Array[Dictionary] = []
	boxes.assign(_root("DataManager").call("get_all_lootboxes") as Array)
	shrine = ShopShrine.new().build(boxes)
	shrine.size_flags_vertical = Control.SIZE_EXPAND_FILL
	shrine.open_requested.connect(_on_open_requested)
	shrine.ten_requested.connect(_open_ten)
	shrine.rates_requested.connect(_show_rates)
	shrine.door_pressed.connect(open_page)
	column.add_child(shrine)
	strip = shrine.stage.strip
	scroll = ScrollContainer.new()
	scroll.name = "ShopScroll"
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	column.add_child(scroll)
	var pages := VBoxContainer.new()
	pages.name = "ShopPage"
	pages.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(pages)
	_heroes = ShopHeroes.new()
	_heroes.buy_requested.connect(_on_buy_hero)
	_keys = ShopKeys.new()
	_keys.buy_requested.connect(_on_buy_keys)
	_rewards = ShopRewards.new()
	_blocks = {"HEROES": _heroes, "KEYS": _keys, "REWARDS": _rewards}
	for b: Variant in _blocks.values(): pages.add_child(b as Control)
	open_page("CHESTS")
	var bus: Node = _root("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)
	bus.connect("currencies_updated", func(_c: Dictionary) -> void: _queue_refresh())
	visibility_changed.connect(func() -> void:
		if visible:
			open_page("CHESTS")
			shrine.show_best()
			refresh()
	)
	refresh()


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_tick += delta; _rest -= delta
	if _tick >= 1.0:   # the free ad's countdown
		_tick = 0.0
		if shrine.visible and shrine.counting_down(): shrine.refresh(_online())


## CHESTS, HEROES, KEYS or REWARDS: the head carries the page's name.
func open_page(id: String) -> void:
	page = id; UiTap.turn()
	_title.text = str(TITLES[id])
	shrine.visible = id == "CHESTS"
	scroll.visible = id != "CHESTS"
	scroll.scroll_vertical = 0
	for k: String in _blocks: (_blocks[k] as Control).visible = k == id


## Back inside the Shop: from a page to the chests. False when the chests already show (then the Shop itself closes).
func step_back() -> bool:
	if page == "CHESTS": return false
	open_page("CHESTS")
	return true


## Everything shown, brought up to date with the wallet, the keys, the pity counts, the heroes and today's ads.
func refresh() -> void:
	_dirty = false
	if not is_inside_tree(): return   # put off by a frame, and Home went meanwhile
	if _heroes == null:
		return
	var online: bool = _online()
	shrine.refresh(online)
	for d: Variant in shrine.doors.values(): (d as ShopDoor).refresh(online)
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


## A purchase was made a moment ago: a finger that taps on does not buy again (a playtest spent 16,000 Gems in a second).
func _too_soon() -> bool:
	if _rest > 0.0: return true
	_rest = BUY_REST
	return false


func _open_box(box_id: String, mode: String) -> void:
	if mode == "FALLBACK" and _too_soon(): return
	var was: Dictionary = Harvest.purse()
	var res: Dictionary = _root("InventoryManager").call("open_lootbox", box_id, mode)
	shrine.stage.show_result(res)
	refresh()
	if not bool(res.get("opened", false)): return
	_present([res], was)


## The opening as a scene of its own (ChestShow). The pieces are in the bag already; they fly there when it closes.
func _present(results: Array[Dictionary], was: Dictionary) -> void:
	var old: ChestShow = GearInfo.popup_host(self).get_node_or_null("ChestShow") as ChestShow
	if old != null:
		old.name = "ChestShowOld"
		old.close()
	var show := ChestShow.new()
	GearInfo.popup_host(self).add_child(show)
	show.open_for(results, shrine.picture(), shrine.stage.chest_rect())
	shrine.stage.hide_chest(true)
	show.closed.connect(func() -> void:
		shrine.stage.hide_chest(false)
		Harvest.play(self, shrine.stage.chest_rect(), was, HomeTopBar.purse(self), show.things()))


## Ten at once: the show has all ten, the strip keeps the best.
func _open_ten(box_id: String, mode: String) -> void:
	if mode == "FALLBACK" and _too_soon(): return
	var was: Dictionary = Harvest.purse()
	var res: Dictionary = ChestTen.open(box_id, mode)
	if bool(res["opened"]):
		var results: Array[Dictionary] = res["results"]
		var top: Dictionary = ChestTen.best(results).duplicate()
		top["opened"] = true
		shrine.stage.show_result(top)
		_present(results, was)
	else:
		shrine.stage.show_result(res)
	refresh()


func _show_rates(box_id: String) -> void:
	var dlg := ChestRatesDialog.new()
	GearInfo.popup_host(self).add_child(dlg)
	dlg.open_for(_root("DataManager").call("get_lootbox", box_id) as Dictionary)


func _on_buy_hero(hero_id: String) -> void:
	var pic: Control = _heroes.find_child("HeroCard_%s" % hero_id, true, false).find_child("Picture", true, false) as Control
	var at: Rect2 = pic.get_global_rect()
	if HeroUnlock.unlock(hero_id): HeroUnlock.present(self, hero_id, at, refresh)
	refresh()


func _on_buy_keys(block: String, count: int) -> void:
	if _too_soon(): return
	var was: Dictionary = Harvest.purse()
	ShopData.buy_keys(block, count)
	refresh()
	_keys.harvest(block, count, was)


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
