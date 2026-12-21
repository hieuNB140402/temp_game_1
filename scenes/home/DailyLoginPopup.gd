extends Control
## Daily Login modal (the 7-day table and the ad multiplier are data/economy.json dailyLogin).

@onready var day_list: VBoxContainer = $Card/VBox/DayList
@onready var status_lbl: Label = $Card/VBox/StatusLbl
@onready var claim_btn: Button = $Card/VBox/Btns/ClaimBtn
@onready var double_btn: Button = $Card/VBox/Btns/DoubleBtn

var _waiting_ad: bool = false


func _ready() -> void:
	UiKit.setup_popup($Card, $Card/VBox/Title as Label)
	$Card/VBox/CloseBtn.pressed.connect(func() -> void: visible = false)
	ButtonKit.assign($Card/VBox/CloseBtn as Button, "secondary")
	ButtonKit.assign(claim_btn, "primary")   # the owner (2026-12-21): CLAIM is the main button, the x2 ad is a reward
	ButtonKit.assign(double_btn, "reward")
	UiLive.shine(claim_btn)
	claim_btn.pressed.connect(_on_claim.bind(false))
	double_btn.pressed.connect(_on_claim.bind(true))
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)
	refresh()


func refresh() -> void:
	for child: Node in day_list.get_children():
		child.queue_free()
	var rs: Node = get_tree().root.get_node("RetentionSystem")
	var info: Dictionary = rs.call("get_daily_login_status")
	var cur_day: int = int(info["currentDay"])
	var can_claim: bool = bool(info["canClaim"])
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	day_list.add_child(grid)
	for entry: Dictionary in info["table"]:
		grid.add_child(_day_tile(entry, cur_day, can_claim))

	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	var is_online: bool = true if mon == null else bool(mon.call("is_online"))
	claim_btn.disabled = not can_claim
	double_btn.disabled = not can_claim or not is_online
	var mult: int = Economy.daily_login_multiplier()   # data/economy.json dailyLogin.adMultiplier
	double_btn.text = Loc.t("x%d (OFFLINE)") % mult if not is_online else Loc.t("x%d REWARD (AD)") % mult
	status_lbl.text = Loc.t("Ready to Claim Day %d!") % cur_day if can_claim else "Today's gift is claimed. Come back tomorrow!"


func _day_tile(entry: Dictionary, cur_day: int, can_claim: bool) -> Control:
	var d: int = int(entry["day"])
	var tile := PanelContainer.new()
	tile.theme_type_variation = "Card"
	if d == cur_day:
		var hot: PixelBox = PixelBox.make("card")
		hot.band = UiTokens.GOLD; hot.band_light = UiTokens.GOLD_LIGHT; hot.band_dark = UiTokens.GOLD_DARK; hot.band_px = 2
		hot.fill_top = UiTokens.STONE_600
		tile.add_theme_stylebox_override("panel", hot)
		UiLive.twinkle(tile)
	tile.custom_minimum_size = Vector2(190.0, 210.0)
	tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 4)
	tile.add_child(vb)
	var day_lbl := Label.new()
	day_lbl.text = Loc.t("DAY %d") % d
	day_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(day_lbl, 24, UiKit.GOLD if d == cur_day else UiKit.CREAM, 5)
	vb.add_child(day_lbl)
	var ic: Control = UiKit.currency_icon(str(entry["currency"]), 72)
	ic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(ic)
	var amt := Label.new()
	amt.text = str(entry["label"])
	amt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	amt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiKit.style_label(amt, 22, UiKit.CREAM, 4)
	vb.add_child(amt)
	if d < cur_day:
		vb.modulate = Color(1.0, 1.0, 1.0, 0.45)
		tile.self_modulate = Color(0.6, 0.6, 0.65)
		var ck: TextureRect = UiKit.icon_rect("check", 48)
		ck.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		vb.add_child(ck)
	elif d == cur_day:
		tile.self_modulate = Color(1.0, 0.72, 0.35) if can_claim else Color(0.8, 0.8, 0.85)
	return tile


func _on_claim(double_ad: bool) -> void:
	if not double_ad:
		get_tree().root.get_node("RetentionSystem").call("claim_daily_login", false)
		refresh()
		return
	_waiting_ad = true
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", "daily_login_x2")
	else:
		get_tree().root.get_node("RetentionSystem").call("claim_daily_login", true)
		_waiting_ad = false
		refresh()


func _on_ad_rewarded(placement_id: String) -> void:
	if _waiting_ad and placement_id == "daily_login_x2":
		_waiting_ad = false
		get_tree().root.get_node("RetentionSystem").call("claim_daily_login", true)
		refresh()


func _on_ad_failed(placement_id: String) -> void:
	if placement_id == "daily_login_x2":
		_waiting_ad = false
