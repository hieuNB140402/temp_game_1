class_name ShopShrine
extends VBoxContainer
## The Shop's first page (owner, 2026-12-25): one chest large on the candle plinth, arrows to the other one, and under it a plate with
## two buttons, OPEN x1 and OPEN x10. Each pays with keys when there are enough and with the chest's currency when there are not
## (`mode_for`); a button shows the key and how many, and
## the price only when the keys do not pay (owner, 2026-12-28). The S chest has its pity bar on the plate, the A chest its FREE ad button. Three doors
## at the foot lead to the store's pages (ShopDoor). The chest itself is the ShopStage.

signal open_requested(box_id: String, mode: String)
signal ten_requested(box_id: String, mode: String)
signal rates_requested(box_id: String)
signal door_pressed(page: String)

const PICTURES: Dictionary = {"box_standard": "chest", "box_golden": "chest_gold"}

var box_id: String = ""
var stage: ShopStage
var one_btn: ShopButton
var ten_btn: ShopButton
var ad_btn: ShopButton
var pity_bar: ProgressBar
var pity_lbl: Label
var doors: Dictionary = {}     # page -> ShopDoor

var _boxes: Array[Dictionary] = []
var _box: Dictionary = {}
var _plate: PanelContainer
var _pity: HBoxContainer
var _sure: HBoxContainer


func build(boxes: Array[Dictionary]) -> ShopShrine:
	name = "ShopShrine"
	_boxes = boxes
	add_theme_constant_override("separation", 18)
	stage = ShopStage.new()
	stage.turned.connect(turn)
	stage.rates_pressed.connect(func() -> void: rates_requested.emit(box_id))
	add_child(stage)
	_build_plate()
	var foot := HBoxContainer.new()
	foot.name = "Doors"
	foot.add_theme_constant_override("separation", 12)
	add_child(foot)
	for page: String in ["HEROES", "KEYS", "REWARDS"]:
		var d := ShopDoor.new(page)
		d.pressed.connect(func() -> void: door_pressed.emit(page))
		foot.add_child(d)
		doors[page] = d
	show_box(str(_boxes.back()["id"]))
	return self


func _build_plate() -> void:
	_plate = PanelContainer.new()
	_plate.name = "ChestPlate"
	add_child(_plate)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	_plate.add_child(vb)
	var top := MarginContainer.new()   # the pity bar or the free ad: the same room, so nothing jumps between the chests
	top.custom_minimum_size = Vector2(0.0, UiTokens.TOUCH)
	vb.add_child(top)
	_pity = HBoxContainer.new()
	_pity.name = "PityRow"
	_pity.add_theme_constant_override("separation", 22)
	top.add_child(_pity)
	pity_bar = ShopStyle.pity_bar(1, 0, RankStyle.gear_color("SSS"))
	_pity.add_child(pity_bar)
	pity_lbl = ArchiveArt.text("", 30, UiKit.CREAM, false)
	pity_lbl.name = "PityCount"
	pity_lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_pity.add_child(pity_lbl)
	_sure = HBoxContainer.new()   # the rank that the full bar gives
	_sure.name = "PityRank"
	_sure.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_pity.add_child(_sure)
	ad_btn = ShopButton.new().setup("", "ad", "FREE", "gold", 38)
	ad_btn.name = "ChestAdBtn"
	ad_btn.pressed.connect(func() -> void: open_requested.emit(box_id, "AD"))
	UiLive.shine(ad_btn, 0.8)
	top.add_child(ad_btn)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	vb.add_child(row)
	one_btn = _open_button(row, "OpenOneBtn", 1)
	one_btn.pressed.connect(func() -> void: open_requested.emit(box_id, mode_for(1)))
	ten_btn = _open_button(row, "OpenTenBtn", ChestTen.COUNT)
	ten_btn.pressed.connect(func() -> void: ten_requested.emit(box_id, mode_for(ChestTen.COUNT)))


func _open_button(row: HBoxContainer, node_name: String, count: int) -> ShopButton:
	var b: ShopButton = ShopButton.new().setup("", "", "", "slate", 40)
	b.name = node_name
	b.custom_minimum_size.y = 128.0
	b.set_meta(&"count", count)
	row.add_child(b)
	return b


func turn(dir: int) -> void:
	var at: int = 0
	for i: int in _boxes.size():
		if str(_boxes[i]["id"]) == box_id: at = i
	show_box(str(_boxes[posmod(at + dir, _boxes.size())]["id"]))


## Puts a chest on the plinth. The caller refreshes the numbers when it is not in the tree yet.
func show_box(id: String) -> void:
	if id == box_id: return
	for b: Dictionary in _boxes:
		if str(b["id"]) == id: _box = b
	box_id = id
	var special: bool = is_special()
	var ranks: Array = (_box["dropWeights"] as Dictionary).keys()
	ranks.sort_custom(func(a: String, b: String) -> bool: return RankStyle.gear_index(a) < RankStyle.gear_index(b))
	stage.show_chest(str(PICTURES.get(id, "chest")), Loc.up(str(_box.get("name", id))), ranks, special)
	_plate.add_theme_stylebox_override("panel", ShopStyle.card_box("violet" if special else "slate"))
	ShopStyle.states(one_btn, "violet" if special else "play")
	var pity: Dictionary = _box.get("pityConfig", {}) as Dictionary
	_pity.visible = int(pity.get("maxPulls", 0)) > 0
	if _pity.visible:
		pity_bar.max_value = float(int(pity["maxPulls"]))
		for c: Node in _sure.get_children(): c.queue_free()
		_sure.add_child(RankStyle.badge(str(pity["guaranteedRank"]), true, 48.0))
	var key: String = str(UiKit.CURRENCY_ICONS[str((_box["cost"] as Dictionary)["currency"])])
	for b: ShopButton in [one_btn, ten_btn]: b.set_lead(key, "×%d" % int(b.get_meta(&"count")))
	ad_btn.visible = int(_box.get("dailyAdFreeLimit", 0)) > 0
	if is_inside_tree(): refresh(_online())


## The chest the Shop opens on: one the player has a key for, else one the wallet can pay, the best chest first.
func show_best() -> void:
	for paid_by: String in ["PRIMARY", "FALLBACK"]:
		for i: int in range(_boxes.size() - 1, -1, -1):
			var cost: Dictionary = _boxes[i]["cost" if paid_by == "PRIMARY" else "fallbackCost"] as Dictionary
			if _have(str(cost["currency"])) < int(cost["amount"]): continue
			show_box(str(_boxes[i]["id"]))
			return
	show_box(str(_boxes.back()["id"]))


func picture() -> String: return str(PICTURES.get(box_id, "chest"))


func is_special() -> bool:
	return str((_box["cost"] as Dictionary)["currency"]) == "goldenKeys"


## How `count` openings are paid now: "PRIMARY" with keys when there are enough of them, else "FALLBACK" with the currency.
func mode_for(count: int) -> String:
	var key: Dictionary = _box["cost"] as Dictionary
	return "PRIMARY" if _have(str(key["currency"])) >= int(key["amount"]) * count else "FALLBACK"


func _price(count: int, mode: String) -> Dictionary:
	if count > 1: return ChestTen.cost(_box, mode)
	return (_box["cost"] if mode == "PRIMARY" else _box["fallbackCost"]) as Dictionary


func refresh(online: bool) -> void:
	var keys: String = str((_box["cost"] as Dictionary)["currency"])
	for pair: Array in [[one_btn, 1], [ten_btn, ChestTen.COUNT]]:
		var b: ShopButton = pair[0] as ShopButton
		var mode: String = mode_for(int(pair[1]))
		var c: Dictionary = _price(int(pair[1]), mode)
		b.set_price(str(c["currency"]), "" if mode == "PRIMARY" else UiKit.fmt_short(int(c["amount"]), true))
		b.disabled = _have(str(c["currency"])) < int(c["amount"])
	stage.show_keys(keys, _have(keys))
	if _pity.visible:
		var cfg: Dictionary = _box["pityConfig"] as Dictionary
		var pulls: int = int(_node("InventoryManager").call("get_pity_count", box_id))
		pity_bar.value = float(pulls)
		pity_lbl.text = "%d/%d" % [pulls, int(cfg["maxPulls"])]
	if ad_btn.visible: _refresh_ad(online)
	for i: int in 2:   # a free opening waits on the other chest
		stage.dots[i].visible = online and _boxes.any(func(b: Dictionary) -> bool: return str(b["id"]) != box_id and ShopAds.can_open_free_ad(str(b["id"])))


## The FREE button: ready, a countdown to the next ad, none left today, or offline.
func _refresh_ad(online: bool) -> void:
	var ready_in: int = ShopAds.free_ad_ready_in(box_id)
	var ready: bool = ShopAds.can_open_free_ad(box_id)
	if not online:
		ad_btn.set_content("", "ad", "OFFLINE")
	elif ready:
		ad_btn.set_content("", "ad", "FREE")
	elif ready_in > 0:
		ad_btn.set_content("", "hourglass", ShopAds.clock(ready_in))
	else:
		ad_btn.set_content("", "ad", "UNAVAILABLE")
	ad_btn.disabled = not online or not ready


## True while the free ad of the chest shown waits on a cooldown (the page then ticks the countdown each second).
func counting_down() -> bool:
	return ad_btn.visible and ShopAds.free_ad_ready_in(box_id) > 0


func _online() -> bool:
	return bool(_node("MonetizationManager").call("is_online"))


func _have(currency: String) -> int:
	return int(_node("SaveManager").call("get_currency", currency))


func _node(node_name: String) -> Node:
	return (Engine.get_main_loop() as SceneTree).root.get_node(node_name)
