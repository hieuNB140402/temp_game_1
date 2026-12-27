extends Control
## Free Ad Rewards & Weekly Ad Milestone Chests. The offers and the weekly tiers are data/economy.json (RetentionSystem.daily_ad_offers, Economy.weekly_ad_tiers).

@onready var offers_box: VBoxContainer = $Card/VBox/OffersBox
@onready var weekly_lbl: Label = $Card/VBox/WeeklyLbl
@onready var weekly_bar: ProgressBar = $Card/VBox/WeeklyBar
@onready var tier_box: HBoxContainer = $Card/VBox/TierBox

var _pending_offer: String = ""


func _ready() -> void:
	UiKit.setup_popup($Card, $Card/VBox/Title as Label)
	$Card/VBox/CloseBtn.pressed.connect(func() -> void: visible = false)
	ButtonKit.assign($Card/VBox/CloseBtn as Button, "secondary")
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

	for offer: Dictionary in rs.call("daily_ad_offers"):
		var oid: String = str(offer["id"])
		var rem: int = int(offer["left"])
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(0, UiTokens.TOUCH)
		ButtonKit.assign(btn, "reward")
		btn.disabled = rem <= 0 or not online
		btn.pressed.connect(_request_offer_ad.bind(oid))
		var h := HBoxContainer.new()
		h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		h.alignment = BoxContainer.ALIGNMENT_CENTER
		h.add_theme_constant_override("separation", 12)
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		btn.add_child(h)
		h.add_child(UiKit.icon_rect("ad", 48))
		h.add_child(UiKit.currency_icon(str(offer["currency"]), 48))
		var l := Label.new()
		var gain: String = UiKit.fmt_short(int(offer["amount"]))
		l.text = (Loc.t("+%s   OFFLINE") % gain) if not online else (Loc.t("+%s   %d left") % [gain, rem])
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiKit.style_label(l, 30, UiKit.CREAM, 6)
		h.add_child(l)
		offers_box.add_child(btn)

	var milestones: Dictionary = get_tree().root.get_node("SaveManager").get("data").get("adMilestones", {})
	var watched: int = int(milestones.get("weeklyAdsWatched", 0))
	var claimed: Array = milestones.get("claimedWeeklyTiers", [])
	var tiers: Array[Dictionary] = Economy.weekly_ad_tiers()
	var top: int = int(tiers[tiers.size() - 1]["ads"]) if not tiers.is_empty() else 1   # the bar fills up to the last tier
	weekly_lbl.text = Loc.t("Weekly Ads Watched: %d / %d") % [watched, top]
	weekly_bar.max_value = top
	weekly_bar.value = mini(top, watched)

	for row: Dictionary in tiers:
		var tier: int = int(row["ads"])
		var b := Button.new()
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, UiTokens.TOUCH)
		b.add_theme_font_size_override("font_size", 22)
		var is_claimed: bool = claimed.has(tier)
		b.text = Loc.t("%d ads\nclaimed") % tier if is_claimed else Loc.t("%d ads\nclaim") % tier
		ButtonKit.assign(b, "reward")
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
