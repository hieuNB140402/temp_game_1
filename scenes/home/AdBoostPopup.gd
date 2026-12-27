class_name AdBoostPopup
extends PlinthBoard
## The board behind a "+" on the wallet: that currency on the candle plinth, what one ad pays, the ads left today as gems, WATCH AD. It spends the same daily ad
## offer as FREE ADS (data/economy.json dailyAdOffers, read through RetentionSystem.daily_ad_offers), so the two share one daily limit.
## One instance serves every currency (`open_for`).

const TITLES: Dictionary = {"gold": "MORE GOLD", "gems": "MORE GEMS"}
const TINTS: Dictionary = {"gold": Color(1.0, 0.88, 0.45), "gems": UiKit.CYAN}
const GLOWS: Dictionary = {"gold": Color(1.0, 0.55, 0.2, 0.32), "gems": Color(0.3, 0.55, 1.0, 0.3)}

var currency: String = "gold"
var pips: AdPips
var _offer: String = "ad_daily_gold"
var _waiting: bool = false
var _gain: Label
var _watch: Button
var _watch_lbl: Label


func _ready() -> void:
	_shell(860.0, 400.0)
	_gain = Label.new()
	_gain.name = "Gain"
	_gain.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(_gain, "title")
	_gain.add_theme_font_override("font", UiTokens.bold_font())   # the K of 1.5K like its digits
	_gain.add_theme_font_size_override("font_size", 100)
	body.add_child(_gain)
	pips = _pips()
	body.add_child(pips)
	_watch = Button.new()
	_watch.name = "WatchBtn"
	_watch.custom_minimum_size = Vector2(0.0, 140.0)
	ButtonKit.assign(_watch, "reward")
	_watch.focus_mode = Control.FOCUS_NONE
	_watch.pressed.connect(_on_watch)
	UiLive.shine(_watch)
	body.add_child(_watch)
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
	UiKit.style_label(_watch_lbl, 36, UiKit.CREAM, 6)
	hb.add_child(_watch_lbl)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)


func open_for(cur: String) -> void:
	currency = cur if TITLES.has(cur) and not _offer_for(cur).is_empty() else "gold"
	_offer = str(_offer_for(currency).get("id", ""))
	_waiting = false
	title.text = str(TITLES[currency])
	stage.show_picture(str(UiKit.CURRENCY_ICONS[currency]), GLOWS[currency] as Color)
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
	var online: bool = is_online(self)
	var offer: Dictionary = _offer_for(currency)
	var left: int = int(offer.get("left", 0))
	_gain.text = "+%s" % UiKit.fmt_short(int(offer.get("amount", 0)))
	_watch.disabled = left <= 0 or not online or _waiting
	_watch_lbl.text = "OFFLINE" if not online else ("WATCH AD" if left > 0 else "NO ADS LEFT")
	pips.show_left(left, int(offer.get("limit", 0)))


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
	var was: Dictionary = Harvest.purse()
	var got: Dictionary = get_tree().root.get_node("RetentionSystem").call("claim_daily_ad_offer", _offer)
	if bool(got.get("claimed", false)):
		UiMotion.pulse(_gain, 0.18)
	refresh()
	Harvest.play(self, Harvest.rect_of(stage), was, HomeTopBar.purse(self))


func _on_ad_failed(placement_id: String) -> void:
	if _waiting and placement_id == _offer:
		_waiting = false
		refresh()
