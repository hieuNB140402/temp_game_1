class_name ShopChestCard
extends PanelContainer
## One chest of the Shop: its picture, name, a small "more" button (the odds per gear rank in a dialog, ChestRatesDialog), the pity bar (only a chest with a pityConfig), and the ways to
## open it: with its key (the button reads held/cost, as the top bar has no keys chip), with the currency (the chest's fallbackCost),
## and, on a chest with a daily ad limit, a FREE ad button that shows its cooldown. A chest paid with the special key (goldenKeys) is
## the S chest: a violet card, violet buttons, a violet picture. `open_requested(box_id, mode)` carries "PRIMARY", "FALLBACK" or "AD";
## the second row opens ten at once (`ten_requested`, ChestTen) with ten keys or the currency.

signal open_requested(box_id: String, mode: String)
signal ten_requested(box_id: String, mode: String)
signal rates_requested(box_id: String)

const CHEST_ICONS: Dictionary = {"box_standard": "chest", "box_golden": "chest_gold"}

var box_id: String = ""
var special: bool = false

var _box: Dictionary = {}
var _pity_bar: ProgressBar
var _pity_lbl: Label
var _key_btn: ShopButton
var _cur_btn: ShopButton
var _ad_btn: ShopButton
var _ten: Dictionary = {}   # payment mode -> ShopButton


## `box` is one entry of lootboxes.json.
func build(box: Dictionary) -> ShopChestCard:
	_box = box
	box_id = str(box["id"])
	var cost: Dictionary = box.get("cost", {}) as Dictionary
	var fb: Dictionary = box.get("fallbackCost", {}) as Dictionary
	special = str(cost.get("currency", "")) == "goldenKeys"
	name = "ChestCard_%s" % box_id
	add_theme_stylebox_override("panel", ShopStyle.card_box("violet" if special else "slate"))
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 24)
	add_child(hb)
	hb.add_child(_picture())
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.add_theme_constant_override("separation", 10)
	hb.add_child(vb)
	var title := Label.new()
	title.name = "ChestName"
	title.text = Loc.up(str(box.get("name", box_id)))
	UiKit.style_label(title, 44, ShopStyle.VIOLET_LIGHT if special else Color(0.9, 0.92, 0.97), 8)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var head := HBoxContainer.new()
	head.add_child(title)
	head.add_child(_more_button())
	vb.add_child(head)
	var pity_cfg: Dictionary = box.get("pityConfig", {}) as Dictionary
	if int(pity_cfg.get("maxPulls", 0)) > 0:
		var row := HBoxContainer.new()
		row.name = "PityRow"
		row.add_theme_constant_override("separation", 14)
		var g_rank: String = str(pity_cfg.get("guaranteedRank", ""))
		_pity_bar = ShopStyle.pity_bar(int(pity_cfg["maxPulls"]), 0, RankStyle.gear_color(g_rank))
		row.add_child(_pity_bar)
		_pity_lbl = Label.new()
		UiKit.style_label(_pity_lbl, 26, RankStyle.gear_color(g_rank).lightened(0.2), 5)
		row.add_child(_pity_lbl)
		vb.add_child(row)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 14)
	var family: String = "violet" if special else "play"
	_key_btn = ShopButton.new().setup("OPEN", "", "", family)
	_key_btn.name = "Pay_%s" % str(cost.get("currency", ""))
	_key_btn.set_currency_icon(str(cost.get("currency", "")))
	_key_btn.pressed.connect(func() -> void: open_requested.emit(box_id, "PRIMARY"))
	buttons.add_child(_key_btn)
	_cur_btn = ShopButton.new().setup("OPEN", "", "", "slate")   # paying with the currency is the chest's fallback: secondary, the key is the main way
	_cur_btn.name = "Pay_%s" % str(fb.get("currency", ""))
	_cur_btn.set_currency_icon(str(fb.get("currency", "")))
	_cur_btn.pressed.connect(func() -> void: open_requested.emit(box_id, "FALLBACK"))
	buttons.add_child(_cur_btn)
	if int(box.get("dailyAdFreeLimit", 0)) > 0:
		_ad_btn = ShopButton.new().setup("OPEN", "ad", "FREE", "gold")
		_ad_btn.name = "ChestAdBtn"
		_ad_btn.pressed.connect(func() -> void: open_requested.emit(box_id, "AD"))
		UiLive.shine(_ad_btn, 0.8)
		buttons.add_child(_ad_btn)
	vb.add_child(buttons)
	var tens := HBoxContainer.new()
	tens.name = "TenRow"
	tens.add_theme_constant_override("separation", 14)
	for mode: String in ["PRIMARY", "FALLBACK"]:
		var c: Dictionary = ChestTen.cost(box, mode)
		if c.is_empty(): continue
		var b: ShopButton = ShopButton.new().setup("", "", "", "violet" if special and mode == "PRIMARY" else "slate")
		b.name = "Ten_%s" % str(c["currency"])
		b.set_currency_icon(str(c["currency"]))
		b.caption.text = Loc.t("OPEN ×%d") % ChestTen.COUNT
		b.caption.visible = true
		b.pressed.connect(func() -> void: ten_requested.emit(box_id, mode))
		tens.add_child(b)
		_ten[mode] = b
	vb.add_child(tens)
	return self


## The "more" button (the odds and the gear behind it): a small tile with three dots, in a touch area of the full size that reaches
## over the card's top margin.
func _more_button() -> Control:
	var holder := Control.new()
	holder.custom_minimum_size = Vector2(UiTokens.TOUCH, 60.0)
	var b := Button.new()
	b.name = "RatesBtn"
	b.focus_mode = Control.FOCUS_NONE
	b.size = Vector2(UiTokens.TOUCH, UiTokens.TOUCH)
	b.position.y = holder.custom_minimum_size.y + 4.0 - UiTokens.TOUCH
	ShopStyle.states(b, "slate")
	for state: String in ["normal", "hover", "pressed", "hover_pressed"]:
		var tile := MoreTile.new()
		tile.face = b.get_theme_stylebox(state)
		b.add_theme_stylebox_override(state, tile)
	b.pressed.connect(func() -> void: rates_requested.emit(box_id))
	holder.add_child(b)
	return holder


class MoreTile extends StyleBox:
	const SIDE: float = 48.0
	var face: StyleBox

	func _draw(ci: RID, rect: Rect2) -> void:
		var at := Rect2(rect.end.x - SIDE, rect.end.y - SIDE - 10.0, SIDE, SIDE)
		face.draw(ci, at)
		for i: int in [-1, 0, 1]:
			var dot := Rect2(at.get_center() + Vector2(9.0 * i - 3.0, -3.0), Vector2(6.0, 6.0))
			RenderingServer.canvas_item_add_rect(ci, dot.grow(1.0), UiTokens.INK)
			RenderingServer.canvas_item_add_rect(ci, dot, UiKit.CREAM)


func _picture() -> Control:
	var holder := CenterContainer.new()
	holder.custom_minimum_size = Vector2(176.0, 0.0)
	var pic := TextureRect.new()
	pic.name = "ChestPicture"
	pic.custom_minimum_size = Vector2(176.0, 176.0)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.texture_filter = UiKit.ICON_FILTER
	var icon_name: String = str(CHEST_ICONS.get(box_id, "chest_gold" if special else "chest"))
	pic.texture = UiKit.big_icon(icon_name)
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(pic)
	return holder


## Keys and wallet against the prices, the pity count, the free ad's state. `online` is false with no connection.
func refresh(online: bool) -> void:
	var sm: Node = _sm()
	var cost: Dictionary = _box.get("cost", {}) as Dictionary
	var fb: Dictionary = _box.get("fallbackCost", {}) as Dictionary
	var have_key: int = int(sm.call("get_currency", str(cost.get("currency", ""))))
	_key_btn.label.text = "%d/%d" % [have_key, int(cost.get("amount", 1))]
	_key_btn.disabled = have_key < int(cost.get("amount", 1))
	var have_cur: int = int(sm.call("get_currency", str(fb.get("currency", ""))))
	_cur_btn.label.text = UiKit.fmt_int(int(fb.get("amount", 0)))
	_cur_btn.disabled = have_cur < int(fb.get("amount", 0))
	for mode: String in _ten:
		var c: Dictionary = ChestTen.cost(_box, mode)
		var b: ShopButton = _ten[mode] as ShopButton
		b.label.text = "%d/%d" % [have_key, int(c["amount"])] if mode == "PRIMARY" else UiKit.fmt_int(int(c["amount"]))
		b.disabled = not ChestTen.can_pay(_box, mode)
	if _pity_bar != null:
		var pity: int = int(_im().call("get_pity_count", box_id))
		var cfg: Dictionary = _box.get("pityConfig", {}) as Dictionary
		_pity_bar.value = float(pity)
		_pity_lbl.text = Loc.t("PITY %d/%d > %s") % [pity, int(cfg["maxPulls"]), str(cfg.get("guaranteedRank", ""))]
	if _ad_btn != null:
		_refresh_ad(online)


## The FREE button: ready, a countdown to the next ad, none left today, or offline.
func _refresh_ad(online: bool) -> void:
	var ready_in: int = ShopAds.free_ad_ready_in(box_id)
	var ready: bool = ShopAds.can_open_free_ad(box_id)
	if not online:
		_ad_btn.set_content("OPEN", "ad", "OFFLINE")
	elif ready:
		_ad_btn.set_content("OPEN", "ad", "FREE")
	elif ready_in > 0:   # the cooldown, or the time to tomorrow once today's limit is used
		_ad_btn.set_content("NEXT FREE AD", "hourglass", ShopAds.clock(ready_in))
	else:
		_ad_btn.set_content("OPEN", "ad", "UNAVAILABLE")
	_ad_btn.disabled = not online or not ready


## True while the free ad waits on a cooldown (the page then ticks the countdown each second).
func counting_down() -> bool:
	return _ad_btn != null and ShopAds.free_ad_ready_in(box_id) > 0


func _sm() -> Node:
	return get_tree().root.get_node("SaveManager")


func _im() -> Node:
	return get_tree().root.get_node("InventoryManager")
