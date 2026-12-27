class_name ShopRewards
extends VBoxContainer
## The Shop's FREE REWARDS page: one row per daily ad offer the ad economy lists (ShopAds.offers: a currency, an amount, a daily limit),
## each with the currency's icon, "+amount" and a button with the ad sign and "used/limit". It plays a rewarded ad
## (placement = the offer id) and on its reward claims the offer; it is disabled when the day's limit is reached, when offline, or while
## an ad plays. The Shop only lists what the data holds. At the end, the WEEKLY BONUS: this week's ad count and one button per weekly tier
## (Economy.weekly_ad_tiers), shut until the count reaches the tier, a tick once taken (RetentionSystem.claim_weekly_ad_milestone).

signal claimed(offer_id: String, got: Dictionary)

var _rows: VBoxContainer
var _weekly: VBoxContainer
var _pending: String = ""


func _init() -> void:
	name = "RewardsBlock"
	add_theme_constant_override("separation", 14)
	_rows = VBoxContainer.new()
	_rows.name = "AdRows"
	_rows.add_theme_constant_override("separation", 14)
	add_child(_rows)
	_weekly = VBoxContainer.new()
	_weekly.name = "WeeklyHost"
	add_child(_weekly)


func _ready() -> void:
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)


func refresh() -> void:
	if not is_inside_tree(): return
	for c: Node in _rows.get_children():
		_rows.remove_child(c)
		c.queue_free()
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	var online: bool = true if mon == null else bool(mon.call("is_online"))
	for o: Dictionary in ShopAds.offers():
		_rows.add_child(_row(o, online))
	_refresh_weekly()


func _row(o: Dictionary, online: bool) -> PanelContainer:
	var oid: String = str(o["id"])
	var cur: String = str(o["currency"])
	var left: int = int(o["left"])
	var card: PanelContainer = ShopStyle.card("violet" if cur == "goldenKeys" else "slate")
	card.name = "AdRow_%s" % oid
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 20)
	card.add_child(hb)
	var ic: Control = UiKit.currency_icon(cur, 80)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(ic)
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	vb.add_theme_constant_override("separation", 0)
	hb.add_child(vb)
	var amount := Label.new()
	amount.name = "Amount"
	amount.text = "+%s" % UiKit.fmt_short(int(o["amount"]))
	UiKit.style_label(amount, 38, ShopStyle.VIOLET_LIGHT if cur == "goldenKeys" else UiKit.GOLD, 7)
	vb.add_child(amount)
	var b: ShopButton = ShopButton.new().setup("", "ad", "%d/%d" % [int(o["used"]), int(o["limit"])] if online else "OFFLINE", "gold", 38)
	b.name = "WatchBtn_%s" % oid
	b.size_flags_horizontal = Control.SIZE_SHRINK_END
	b.custom_minimum_size = Vector2(320.0, UiTokens.TOUCH)
	b.disabled = left <= 0 or not online or not _pending.is_empty()
	if not b.disabled:
		UiLive.shine(b, 0.4)
	b.pressed.connect(_on_watch.bind(oid))
	hb.add_child(b)
	return card


## The WEEKLY BONUS card: "ADS WATCHED THIS WEEK n", a bar to the last tier, and a button per tier (the reward, or CLAIMED).
func _refresh_weekly() -> void:
	for c: Node in _weekly.get_children():
		_weekly.remove_child(c)
		c.queue_free()
	var w: Dictionary = ShopAds.weekly()
	var tiers: Array = w["tiers"] as Array
	if tiers.is_empty():
		return
	var watched: int = int(w["watched"])
	var top: int = int((tiers[tiers.size() - 1] as Dictionary)["ads"])
	var card: PanelContainer = ShopStyle.card("slate")
	card.name = "WeeklyBlock"
	_weekly.add_child(card)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 22)
	card.add_child(vb)
	var head := Label.new()
	head.text = "WEEKLY BONUS"
	UiKit.style_label(head, 34, UiKit.GOLD, 7)
	vb.add_child(head)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 16)
	vb.add_child(line)
	var bar: ProgressBar = ShopStyle.pity_bar(top, mini(top, watched), UiKit.GOLD)
	line.add_child(bar)
	var prog := Label.new()
	prog.name = "WeeklyProgress"
	prog.text = "%d/%d" % [watched, top]
	UiKit.style_label(prog, 30, UiKit.CREAM, 4)
	line.add_child(prog)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	vb.add_child(row)
	for t: Variant in tiers:
		row.add_child(_tier_button(t as Dictionary, watched, (w["claimed"] as Array).has(int((t as Dictionary)["ads"]))))


## A tier: the ad sign and 3 over its button, which shows the reward (its icon and x2), or a tick. Locked until reached, locked again once claimed.
func _tier_button(tier: Dictionary, watched: int, taken: bool) -> Control:
	var ads: int = int(tier["ads"])
	var b: ShopButton = ShopButton.new().setup("", "check" if taken else "", "" if taken else "×%d" % int(tier["amount"]), "gold", 34)
	b.name = "WeeklyBtn_%d" % ads
	if not taken: b.set_currency_icon(str(tier["currency"]))
	b.disabled = taken or watched < ads
	b.pressed.connect(func() -> void:
		var was: Dictionary = Harvest.purse()
		var from: Rect2 = Harvest.rect_of(b)
		ShopAds.claim_weekly(ads)
		refresh()
		Harvest.play(self, from, was, HomeTopBar.purse(self))
	)
	return ShopStyle.under("%d" % ads, b, "Tier_%d" % ads, UiKit.CREAM, "ad")


func _on_watch(offer_id: String) -> void:
	if not _pending.is_empty():
		return
	_pending = offer_id
	refresh()   # every WATCH AD greys while the ad plays
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", offer_id)
	else:
		_on_ad_rewarded(offer_id)


func _on_ad_rewarded(placement_id: String) -> void:
	if _pending.is_empty() or placement_id != _pending:
		return
	var oid: String = _pending
	_pending = ""
	var was: Dictionary = Harvest.purse()
	var row: Control = _rows.get_node("AdRow_%s" % oid) as Control
	var from := Rect2(Harvest.rect_of(row).position, Vector2(row.size.y, row.size.y))   # its icon, at the left
	var got: Dictionary = ShopAds.claim(oid)
	refresh()
	Harvest.play(self, from, was, HomeTopBar.purse(self))
	claimed.emit(oid, got)


func _on_ad_failed(placement_id: String) -> void:
	if not _pending.is_empty() and placement_id == _pending:
		_pending = ""
		refresh()
