class_name AdBoostPopup
extends Control
## The dialog behind a "+" on the Home top bar: watch a rewarded ad for more of that currency. It spends the same daily ad
## offer as FREE ADS (data/economy.json dailyAdOffers, read through RetentionSystem.daily_ad_offers), so the two share one daily limit.
## Built in code, like RelicPopup; one instance serves every currency (`open_for`).

const TITLES: Dictionary = {"gold": "MORE GOLD", "gems": "MORE GEMS"}
const TINTS: Dictionary = {"gold": Color(1.0, 0.88, 0.45), "gems": UiKit.CYAN}

var currency: String = "gold"
var _offer: String = "ad_daily_gold"
var _waiting: bool = false
var _title: Label
var _icon_slot: CenterContainer
var _gain: Label
var _left: Label
var _watch: Button
var _watch_lbl: Label


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.name = "Dim"
	dim.color = Color(0.02, 0.02, 0.04, 0.78)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var card := PanelContainer.new()
	card.name = "Card"
	card.set_anchors_preset(Control.PRESET_CENTER)
	card.offset_left = -400.0; card.offset_right = 400.0
	card.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(card)
	var vb := VBoxContainer.new()
	vb.name = "VBox"
	vb.add_theme_constant_override("separation", 22)
	card.add_child(vb)
	_title = Label.new()
	vb.add_child(_title)
	_icon_slot = CenterContainer.new()
	_icon_slot.custom_minimum_size = Vector2(0.0, 150.0)
	vb.add_child(_icon_slot)
	_gain = Label.new()
	_gain.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(_gain, "number")
	_gain.add_theme_font_size_override("font_size", 84)
	vb.add_child(_gain)
	_left = Label.new()
	_left.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_left.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(_left, "body", UiTokens.TEXT_MUTED)
	vb.add_child(_left)
	_watch = Button.new()
	_watch.name = "WatchBtn"
	_watch.custom_minimum_size = Vector2(0.0, 116.0)
	ButtonKit.assign(_watch, "reward")   # WATCH AD
	_watch.focus_mode = Control.FOCUS_NONE
	_watch.pressed.connect(_on_watch)
	UiLive.shine(_watch)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 14)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_watch.add_child(hb)
	hb.add_child(UiKit.icon_rect("ad", 64))
	_watch_lbl = Label.new()
	_watch_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_watch_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(_watch_lbl, 34, UiKit.CREAM, 6)
	hb.add_child(_watch_lbl)
	vb.add_child(_watch)
	var close_btn := Button.new()
	close_btn.name = "CloseBtn"
	close_btn.text = "CLOSE"
	close_btn.custom_minimum_size = Vector2(0.0, 96.0)
	close_btn.add_theme_font_size_override("font_size", 26)
	close_btn.focus_mode = Control.FOCUS_NONE
	ButtonKit.assign(close_btn, "secondary")
	close_btn.pressed.connect(func() -> void: visible = false)
	vb.add_child(close_btn)
	UiKit.setup_popup(card, _title)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)


func open_for(cur: String) -> void:
	currency = cur if TITLES.has(cur) and not _offer_for(cur).is_empty() else "gold"
	_offer = str(_offer_for(currency).get("id", ""))
	_waiting = false
	_title.text = str(TITLES[currency])
	for c: Node in _icon_slot.get_children():
		c.queue_free()
	var ic: Control = UiKit.currency_icon(currency, 144)
	UiLive.twinkle(ic)
	_icon_slot.add_child(ic)
	_gain.add_theme_color_override("font_color", TINTS[currency] as Color)
	visible = true
	refresh()
	HomeModals.animate_popup(self)


## The first daily ad offer that pays `cur` (with what is left today), or {} when the data has none.
func _offer_for(cur: String) -> Dictionary:
	for offer: Dictionary in get_tree().root.get_node("RetentionSystem").call("daily_ad_offers"):
		if str(offer["currency"]) == cur:
			return offer
	return {}


func refresh() -> void:
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	var online: bool = true if mon == null else bool(mon.call("is_online"))
	var offer: Dictionary = _offer_for(currency)
	var left: int = int(offer.get("left", 0))
	_gain.text = "+%s" % UiKit.fmt_int(int(offer.get("amount", 0)))
	_watch.disabled = left <= 0 or not online or _waiting
	_watch_lbl.text = "OFFLINE" if not online else ("WATCH AD" if left > 0 else "NO ADS LEFT")
	_left.text = Loc.t("Watch a short ad to receive it.\n%d left today") % left if left > 0 else "All ads for today are used.\nCome back tomorrow."


func _on_watch() -> void:
	_waiting = true
	refresh()
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", _offer)
	else:
		_on_ad_rewarded(_offer)


func _on_ad_rewarded(placement_id: String) -> void:
	if not _waiting or placement_id != _offer:
		return
	_waiting = false
	var got: Dictionary = get_tree().root.get_node("RetentionSystem").call("claim_daily_ad_offer", _offer)
	if bool(got.get("claimed", false)):
		UiMotion.pulse(_gain, 0.18)
	refresh()


func _on_ad_failed(placement_id: String) -> void:
	if _waiting and placement_id == _offer:
		_waiting = false
		refresh()
