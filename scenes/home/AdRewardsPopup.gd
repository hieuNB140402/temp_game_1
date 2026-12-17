extends Control
## Free Ad Rewards & Weekly Ad Milestone Chests (3 / 5 / 10 ads).

@onready var offers_box: VBoxContainer = $Card/VBox/OffersBox
@onready var weekly_lbl: Label = $Card/VBox/WeeklyLbl
@onready var weekly_bar: ProgressBar = $Card/VBox/WeeklyBar
@onready var tier_box: HBoxContainer = $Card/VBox/TierBox

var _pending_offer: String = ""


func _ready() -> void:
	UiKit.setup_popup($Card, $Card/VBox/Title as Label)
	$Card/VBox/CloseBtn.pressed.connect(func() -> void: visible = false)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)
	refresh()


func refresh() -> void:
	for c: Node in offers_box.get_children():
		c.queue_free()
	for c: Node in tier_box.get_children():
		c.queue_free()

	var rs: Node = get_tree().root.get_node("RetentionSystem")
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	var online: bool = true if mon == null else bool(mon.call("is_online"))

	var offer_defs: Array = [
		["ad_daily_gold", "350", "gold"],
		["ad_daily_gems", "30", "gems"],
		["ad_daily_stones", "8", "upgradeStones"],
	]
	for entry: Array in offer_defs:
		var oid: String = str(entry[0])
		var rem: int = int(rs.call("get_daily_ad_offer_remaining", oid))
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(0, UiTokens.TOUCH)
		btn.theme_type_variation = "BtnPrimary"
		btn.disabled = rem <= 0 or not online
		btn.pressed.connect(_request_offer_ad.bind(oid))
		var h := HBoxContainer.new()
		h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		h.alignment = BoxContainer.ALIGNMENT_CENTER
		h.add_theme_constant_override("separation", 12)
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		btn.add_child(h)
		h.add_child(UiKit.icon_rect("ad", 48))
		h.add_child(UiKit.currency_icon(str(entry[2]), 48))
		var l := Label.new()
		l.text = ("+%s   OFFLINE" % str(entry[1])) if not online else ("+%s   %d left" % [str(entry[1]), rem])
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiKit.style_label(l, 30, UiKit.CREAM, 6)
		h.add_child(l)
		h.modulate = Color.WHITE if not btn.disabled else Color(1.0, 1.0, 1.0, 0.45)
		offers_box.add_child(btn)

	var milestones: Dictionary = get_tree().root.get_node("SaveManager").get("data").get("adMilestones", {})
	var watched: int = int(milestones.get("weeklyAdsWatched", 0))
	var claimed: Array = milestones.get("claimedWeeklyTiers", [])
	weekly_lbl.text = "Weekly Ads Watched: %d / 10" % watched
	weekly_bar.max_value = 10
	weekly_bar.value = mini(10, watched)

	for tier: int in [3, 5, 10]:
		var b := Button.new()
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, UiTokens.TOUCH)
		b.add_theme_font_size_override("font_size", 22)
		var is_claimed: bool = claimed.has(tier)
		b.text = "%d ads\nclaimed" % tier if is_claimed else "%d ads\nclaim" % tier
		if not is_claimed and watched >= tier:
			b.theme_type_variation = "BtnGold"
		b.disabled = is_claimed or watched < tier
		b.pressed.connect(func() -> void:
			rs.call("claim_weekly_ad_milestone", tier)
			refresh()
		)
		tier_box.add_child(b)


func _request_offer_ad(offer_id: String) -> void:
	_pending_offer = offer_id
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", offer_id)
	else:
		get_tree().root.get_node("RetentionSystem").call("claim_daily_ad_offer", offer_id)
		_pending_offer = ""
		refresh()


func _on_ad_rewarded(placement_id: String) -> void:
	if placement_id == _pending_offer and not _pending_offer.is_empty():
		var oid: String = _pending_offer
		_pending_offer = ""
		get_tree().root.get_node("RetentionSystem").call("claim_daily_ad_offer", oid)
		refresh()


func _on_ad_failed(placement_id: String) -> void:
	if placement_id == _pending_offer:
		_pending_offer = ""
