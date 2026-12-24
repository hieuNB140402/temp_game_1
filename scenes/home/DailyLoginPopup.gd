extends Control
## The Daily Login calendar: four weeks of seven gifts, one page a week, then the next calendar. Under the page stands the gift for the total of days claimed
## ever. Day 28 lets the player choose (DailyPickDialog). Every number is data/economy.json dailyLogin; RetentionSystem pays.

@onready var day_list: VBoxContainer = $Card/VBox/DayList
@onready var status_lbl: Label = $Card/VBox/StatusLbl
@onready var claim_btn: Button = $Card/VBox/Btns/ClaimBtn
@onready var double_btn: Button = $Card/VBox/Btns/DoubleBtn

const WEEK: int = 7

var _waiting_ad: bool = false
var _page: int = -1   # the week on show; -1: today's
var _got: String = ""   # what the last claim gave, when it is a thing with a name
var _rs: Node


func _ready() -> void:
	_rs = get_tree().root.get_node("RetentionSystem")
	UiKit.setup_popup($Card, $Card/VBox/Title as Label)
	$Card/VBox/CloseBtn.pressed.connect(func() -> void: visible = false)
	ButtonKit.assign($Card/VBox/CloseBtn as Button, "secondary")
	ButtonKit.assign(claim_btn, "primary")   # the owner (2026-12-21): CLAIM is the main button, the x2 ad is a reward
	ButtonKit.assign(double_btn, "reward")
	status_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiLive.shine(claim_btn)
	claim_btn.pressed.connect(_on_claim.bind(false))
	double_btn.pressed.connect(_on_claim.bind(true))
	visibility_changed.connect(func() -> void: if not visible: _page = -1; _got = "")
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)
	refresh()


func refresh() -> void:
	for child: Node in day_list.get_children():
		day_list.remove_child(child)
		child.queue_free()
	var info: Dictionary = _rs.call("get_daily_login_status")
	var table: Array = info["table"]
	var cur_day: int = int(info["currentDay"])
	var can_claim: bool = bool(info["canClaim"])
	var weeks: int = ceili(float(table.size()) / float(WEEK))
	# Right after day 28 the save already stands on day 1 of the next calendar: that page opens tomorrow's gift.
	var page: int = clampi(_page if _page >= 0 else floori(float(cur_day - 1) / float(WEEK)), 0, weeks - 1)
	day_list.add_child(_head(int(info["calendar"]), weeks, page))
	var row: HBoxContainer = null
	for i: int in range(page * WEEK, mini((page + 1) * WEEK, table.size())):
		if (i - page * WEEK) % 4 == 0:
			row = HBoxContainer.new()
			row.add_theme_constant_override("separation", 12)
			day_list.add_child(row)
		row.add_child(_day_tile(table[i] as Dictionary, cur_day, can_claim))
	day_list.add_child(_total_row(info))

	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	var is_online: bool = true if mon == null else bool(mon.call("is_online"))
	var is_pick: bool = bool((table[cur_day - 1] as Dictionary).get("pick", false))
	claim_btn.disabled = not can_claim
	claim_btn.text = "CHOOSE A GIFT" if is_pick and can_claim else "CLAIM"
	double_btn.visible = not (is_pick and can_claim)   # a chosen gift is not doubled
	double_btn.disabled = not can_claim or not is_online
	var mult: int = Economy.daily_login_multiplier()   # data/economy.json dailyLogin.adMultiplier
	double_btn.text = Loc.t("x%d (OFFLINE)") % mult if not is_online else Loc.t("x%d REWARD (AD)") % mult
	if not _got.is_empty(): status_lbl.text = Loc.t("You received: %s") % _got
	elif can_claim: status_lbl.text = Loc.t("Ready to Claim Day %d!") % cur_day
	else: status_lbl.text = Loc.t("Come back tomorrow for day %d. A missed day is never lost.") % cur_day


## "CALENDAR 2" over the four week buttons.
func _head(calendar: int, weeks: int, page: int) -> Control:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	var lbl := Label.new()
	lbl.text = Loc.t("CALENDAR %d") % calendar
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(lbl, 28, UiKit.CREAM, 5)
	vb.add_child(lbl)
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 10)
	vb.add_child(tabs)
	for w: int in range(weeks):
		var b := Button.new()
		b.text = Loc.t("WEEK %d") % (w + 1)
		b.custom_minimum_size = Vector2(0.0, UiTokens.TOUCH)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override("font_size", 24)
		b.focus_mode = Control.FOCUS_NONE
		ButtonKit.assign(b, "secondary", w == page)
		b.pressed.connect(func() -> void: _page = w; refresh())
		tabs.add_child(b)
	return vb


func _day_tile(entry: Dictionary, cur_day: int, can_claim: bool) -> Control:
	var d: int = int(entry["day"])
	var big: bool = bool(entry.get("big", false))
	var tile := PanelContainer.new()
	tile.theme_type_variation = "Card"
	if d == cur_day or big:
		var hot: PixelBox = PixelBox.make("card")
		hot.band = UiTokens.GOLD; hot.band_light = UiTokens.GOLD_LIGHT; hot.band_dark = UiTokens.GOLD_DARK; hot.band_px = 2
		hot.fill_top = UiTokens.STONE_600
		tile.add_theme_stylebox_override("panel", hot)
		if d == cur_day: UiLive.twinkle(tile)
	tile.custom_minimum_size = Vector2(180.0, 216.0)
	tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tile.size_flags_stretch_ratio = 2.0 if big else 1.0
	var vb := VBoxContainer.new()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 6)
	tile.add_child(vb)
	var day_lbl := Label.new()
	day_lbl.text = Loc.t("DAY %d") % d
	day_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(day_lbl, 24, UiKit.GOLD if d == cur_day or big else UiKit.CREAM, 5)
	vb.add_child(day_lbl)
	var gifts := HBoxContainer.new()
	gifts.alignment = BoxContainer.ALIGNMENT_CENTER
	var px: int = 72 if big or not entry.has("extra") else 56   # two gifts share a narrow tile
	gifts.add_theme_constant_override("separation", 26 if big else 10)
	vb.add_child(gifts)
	if bool(entry.get("pick", false)):
		gifts.add_child(_gift(UiKit.icon_rect("gift", 84), Loc.t("CHOOSE 1 OF 3")))
	else:
		gifts.add_child(_gift(UiKit.currency_icon(str(entry["currency"]), px), UiKit.fmt_int(int(entry["amount"]))))
		if entry.has("extra"):
			var x: Dictionary = entry["extra"]
			gifts.add_child(_gift(UiKit.currency_icon(str(x["currency"]), px), UiKit.fmt_int(int(x["amount"]))))
	if d < cur_day:
		vb.modulate = Color(1.0, 1.0, 1.0, 0.45)
		tile.self_modulate = Color(0.6, 0.6, 0.65)
		var ck: TextureRect = UiKit.icon_rect("check", 40)
		ck.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		vb.add_child(ck)
	elif d == cur_day:
		tile.self_modulate = Color(1.0, 0.72, 0.35) if can_claim else Color(0.8, 0.8, 0.85)
	return tile


func _gift(icon: Control, text: String) -> Control:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 2)
	icon.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(icon)
	var lbl := Label.new()
	lbl.text = text
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(lbl, 26, UiKit.CREAM, 4)
	vb.add_child(lbl)
	return vb


## The days claimed ever and the next gift for them.
func _total_row(info: Dictionary) -> Control:
	var m: Dictionary = info["milestone"]
	var card := PanelContainer.new()
	card.theme_type_variation = "Card"
	card.visible = not m.is_empty()
	if m.is_empty(): return card
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 18)
	card.add_child(hb)
	var mid := VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	mid.add_theme_constant_override("separation", 10)
	hb.add_child(mid)
	var lbl := Label.new()
	lbl.text = Loc.t("TOTAL DAYS: %d / %d") % [mini(int(info["total"]), int(m["days"])), int(m["days"])]
	UiKit.style_label(lbl, 26, UiKit.CREAM, 5)
	mid.add_child(lbl)
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.custom_minimum_size = Vector2(0.0, 18.0)
	bar.max_value = float(m["days"])
	bar.value = float(info["total"])
	StoneBar.dress(bar, UiTokens.EMBER_LIGHT, UiTokens.EMBER, 2.0)
	mid.add_child(bar)
	hb.add_child(CostChip.new().setup(str(m["currency"]), int(m["amount"]), 28, false, true))
	if m.has("gear"):
		var g := Label.new()
		g.text = Loc.t("+ %s GEAR") % str(m["gear"])
		g.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		UiKit.style_label(g, 26, RankStyle.gear_color(str(m["gear"])), 5)
		hb.add_child(g)
	if bool(info["milestoneReady"]):
		var b := Button.new()
		b.name = "MilestoneBtn"
		b.text = "CLAIM"
		b.custom_minimum_size = Vector2(190.0, UiTokens.TOUCH)
		ButtonKit.assign(b, "reward")
		UiLive.shine(b)
		b.pressed.connect(_on_milestone)
		hb.add_child(b)
	return card


func _item_name(res: Dictionary) -> String:
	if res.has("relic"): return Loc.t(str(RelicVault.def(str(res["relic"])).get("name", "")))
	if not res.has("item") or (res["item"] as Dictionary).is_empty(): return ""
	var dm: Node = get_tree().root.get_node("DataManager")
	var t: Dictionary = dm.call("get_equipment", str((res["item"] as Dictionary)["templateId"]))
	return "%s (%s)" % [Loc.t(str(t.get("name", ""))), str(get_tree().root.get_node("InventoryManager").call("rank_of", res["item"]))]


func _on_milestone() -> void:
	_got = _item_name(_rs.call("claim_login_milestone") as Dictionary)
	refresh()


func _claim(double: bool, pick: String = "") -> void:
	_page = -1
	_got = _item_name(_rs.call("claim_daily_login", double, -1, pick) as Dictionary)
	refresh()


func _on_claim(double_ad: bool) -> void:
	if not double_ad:
		var info: Dictionary = _rs.call("get_daily_login_status")
		var entry: Dictionary = (info["table"] as Array)[int(info["currentDay"]) - 1]
		if not bool(entry.get("pick", false)): _claim(false); return
		var dialog: DailyPickDialog = DailyPickDialog.make(entry, _rs.call("daily_picks") as Array)
		dialog.picked.connect(func(kind: String) -> void: _claim(false, kind))
		add_child(dialog)
		return
	_waiting_ad = true
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", "daily_login_x2")
	else:
		_waiting_ad = false
		_claim(true)


func _on_ad_rewarded(placement_id: String) -> void:
	if _waiting_ad and placement_id == "daily_login_x2":
		_waiting_ad = false
		_claim(true)


func _on_ad_failed(placement_id: String) -> void:
	if placement_id == "daily_login_x2":
		_waiting_ad = false
