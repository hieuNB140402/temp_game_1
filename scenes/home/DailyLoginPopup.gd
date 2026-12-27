extends Control
## The Daily Login calendar as a page: the days claimed ever with the gift they bring next, all 28 days at once (a row a week, the week's great gift at its
## right, DayCell), and CLAIM with the ad that doubles it; once today's gift was taken, the time until the next one. A long phone has room for today's gift
## on the plinth over the calendar (`_set_stage`). Day 28 lets the player choose (DailyPickDialog). Every number is data/economy.json dailyLogin; RetentionSystem pays.

const WALL: String = "res://assets/sprites/backgrounds/bg_home.png"
const WEEK: int = 7
const GAP: float = 14.0
const INNER: float = 6.0
const TOTAL_H: float = 124.0
const FOOT_H: float = 146.0
const WEEK_H: float = 352.0      # on a long phone; a short one gives the weeks what there is
const STAGE_H: float = 330.0     # the least room today's gift needs to stand on the plinth

var claim_btn: SlateButton
var double_btn: SlateButton
var status_lbl: Label            # what the last claim gave, when it is a thing with a name
var time_lbl: Label

var _waiting_ad: bool = false
var _got: String = ""
var _rs: Node
var _page: Control
var _head: Control
var _total: Control
var _cells: Array[DayCell] = []
var _foot: HBoxContainer
var _later: Panel
var _back: HomeScenery
var _front: HomeScenery
var _today: TextureRect
var _today_lbl: Label


func _ready() -> void:
	_rs = get_tree().root.get_node("RetentionSystem")
	mouse_filter = Control.MOUSE_FILTER_STOP
	var wall := TextureRect.new()
	wall.texture = load(WALL) as Texture2D
	wall.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wall.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	wall.modulate = Color(0.55, 0.55, 0.58)
	wall.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(wall)
	wall.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var frame := SafeFrame.new()
	frame.pad = Vector4(8.0, 8.0, 8.0, 8.0)
	add_child(frame)
	_page = Control.new()
	_page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(_page)
	_make_stage()
	_head = TabHeader.with_back("DAILY GIFTS", close)
	_page.add_child(_head)
	_foot = HBoxContainer.new()
	_foot.add_theme_constant_override("separation", 14)
	_page.add_child(_foot)
	claim_btn = SlateButton.new().setup("CLAIM", "", "primary", 42)   # the owner (2026-12-21): CLAIM is the main button, the x2 ad is a reward
	double_btn = SlateButton.new().setup("x2", "ad", "reward", 40)
	for b: SlateButton in [claim_btn, double_btn]:
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_foot.add_child(b)
	claim_btn.size_flags_stretch_ratio = 1.55
	UiLive.shine(claim_btn)
	claim_btn.pressed.connect(_on_claim.bind(false))
	double_btn.pressed.connect(_on_claim.bind(true))
	_make_later()
	visibility_changed.connect(func() -> void: if not visible: _got = "")
	var clock := Timer.new()   # the time left, and the new day
	clock.wait_time = 20.0
	clock.autostart = true
	clock.timeout.connect(func() -> void: if is_visible_in_tree(): refresh())
	add_child(clock)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)
	_page.resized.connect(_place)
	refresh()


func _make_stage() -> void:
	_back = HomeScenery.new()
	_page.add_child(_back)
	_today = TextureRect.new()
	_today.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_today.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_today.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.crisp(_today)
	_page.add_child(_today)
	_front = HomeScenery.new()
	_front.front = true
	_page.add_child(_front)
	_today_lbl = ArchiveArt.text("", 56, UiKit.CREAM, false)
	UiTokens.style(_today_lbl, "title", UiKit.CREAM)
	_today_lbl.add_theme_font_override("font", UiTokens.bold_font())   # the K of 1.5K like its digits
	_today_lbl.add_theme_font_size_override("font_size", 60)
	_page.add_child(_today_lbl)


## The foot once today's gift was taken.
func _make_later() -> void:
	_later = Panel.new()
	_later.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	_page.add_child(_later)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 2)
	_later.add_child(v)
	v.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	status_lbl = ArchiveArt.text("", 28, UiTokens.GOLD_LIGHT)
	v.add_child(status_lbl)
	var line := HBoxContainer.new()
	line.alignment = BoxContainer.ALIGNMENT_CENTER
	line.add_theme_constant_override("separation", 14)
	v.add_child(line)
	line.add_child(UiKit.icon_rect("hourglass", 60))
	time_lbl = ArchiveArt.text("", 40, UiKit.CREAM)
	line.add_child(time_lbl)


func close() -> void:
	visible = false


func _notification(what: int) -> void:
	if what != NOTIFICATION_WM_GO_BACK_REQUEST or not is_inside_tree() or not is_visible_in_tree(): return
	for c: Node in get_children():
		if c is DailyPickDialog: c.queue_free(); return
	close()   # the phone's Back


func refresh() -> void:
	var info: Dictionary = _rs.call("get_daily_login_status")
	var table: Array = info["table"]
	var cur_day: int = int(info["currentDay"])
	var can_claim: bool = bool(info["canClaim"])
	for c: DayCell in _cells:
		_page.remove_child(c)
		c.queue_free()
	_cells.clear()
	for entry: Dictionary in table:   # right after day 28 the save already stands on day 1 of the next calendar: its page opens
		var d: int = int(entry["day"])
		var c: DayCell = DayCell.new().setup(entry, DayCell.PAST if d < cur_day else (DayCell.AHEAD if d > cur_day else (DayCell.TODAY if can_claim else DayCell.NEXT)))
		_page.add_child(c)
		_cells.append(c)
	if _total != null:
		_page.remove_child(_total)
		_total.queue_free()
	_total = LoginTotal.make(info, _on_milestone)
	_page.add_child(_total)

	var entry: Dictionary = table[cur_day - 1]
	var is_pick: bool = bool(entry.get("pick", false))
	_today.texture = UiKit.big_icon("gift" if is_pick else str(UiKit.CURRENCY_ICONS.get(str(entry["currency"]), "coin")))
	_today_lbl.text = "" if is_pick else UiKit.fmt_short(int(entry["amount"]))
	for c: CanvasItem in [_today, _today_lbl]: c.modulate = Color.WHITE if can_claim else Color(0.5, 0.5, 0.56)
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	var is_online: bool = true if mon == null else bool(mon.call("is_online"))
	claim_btn.disabled = not can_claim
	claim_btn.label.text = "CHOOSE A GIFT" if is_pick and can_claim else "CLAIM"
	double_btn.visible = not (is_pick and can_claim)   # a chosen gift is not doubled
	double_btn.disabled = not can_claim or not is_online
	double_btn.label.text = "x%d" % Economy.daily_login_multiplier() if is_online else Loc.t("OFFLINE")   # data/economy.json dailyLogin.adMultiplier
	double_btn.label.add_theme_font_size_override("font_size", 40 if is_online else 26)
	_foot.visible = can_claim
	_later.visible = not can_claim
	status_lbl.visible = not _got.is_empty()
	status_lbl.text = Loc.t("You received: %s") % _got
	time_lbl.text = TreasureRun.new_day_text()
	_place()


func _place() -> void:
	var s: Vector2 = _page.size
	if s.x < 300.0 or _cells.is_empty(): return
	_head.position = Vector2(8.0, 14.0); _head.size = Vector2(s.x - 16.0, 130.0)
	var y: float = 158.0
	_total.position = Vector2(0.0, y); _total.size = Vector2(s.x, TOTAL_H)
	y += TOTAL_H + GAP
	var foot := Rect2(0.0, s.y - FOOT_H, s.x, FOOT_H)
	for c: Control in [_foot, _later]: c.position = foot.position; c.size = foot.size
	var weeks: int = ceili(float(_cells.size()) / float(WEEK))
	var room: float = foot.position.y - GAP - y
	var h: float = floorf((room - GAP * float(weeks - 1)) / float(weeks))
	var stage: float = room - (WEEK_H + GAP) * float(weeks)
	var tall: bool = stage >= STAGE_H
	for c: CanvasItem in [_back, _today, _front, _today_lbl]: c.visible = tall
	if tall:
		h = WEEK_H
		_set_stage(Rect2(0.0, y, s.x, stage))
		y += stage + GAP
	var great: float = floorf(s.x * 0.3)
	var cell := Vector2(floorf((s.x - great - INNER * 3.0) / 3.0), floorf((h - INNER) * 0.5))
	for i: int in range(_cells.size()):
		var k: int = i % WEEK
		var top: float = y + floorf(float(i) / float(WEEK)) * (h + GAP)
		var c: DayCell = _cells[i]
		if k == WEEK - 1:
			c.position = Vector2(s.x - great, top); c.size = Vector2(great, h)
		else:
			c.position = Vector2(float(k % 3) * (cell.x + INNER), top + floorf(float(k) / 3.0) * (cell.y + INNER)); c.size = cell


## Today's gift over the candles, its amount beside it.
func _set_stage(r: Rect2) -> void:
	var none: Array[Vector2] = []
	var feet := Vector2(r.get_center().x, r.end.y - 96.0)
	for sc: HomeScenery in [_back, _front]:
		sc.position = Vector2.ZERO; sc.size = _page.size
		sc.place(feet, 1.05, none)
	var px: float = minf(230.0, r.size.y - 130.0)
	_today.size = Vector2(px, px)
	_today.position = Vector2(feet.x - px * 0.5, feet.y - px - 6.0)
	_today_lbl.size = Vector2(260.0, 80.0)
	_today_lbl.position = Vector2(feet.x + px * 0.5 + 26.0, feet.y - px * 0.5 - 46.0)


func _item_name(res: Dictionary) -> String:
	if res.has("relic"): return Loc.t(str(RelicVault.def(str(res["relic"])).get("name", "")))
	if not res.has("item") or (res["item"] as Dictionary).is_empty(): return ""
	var dm: Node = get_tree().root.get_node("DataManager")
	var t: Dictionary = dm.call("get_equipment", str((res["item"] as Dictionary)["templateId"]))
	return "%s (%s)" % [Loc.t(str(t.get("name", ""))), str(get_tree().root.get_node("InventoryManager").call("rank_of", res["item"]))]


func _on_milestone() -> void:
	var was: Dictionary = Harvest.purse()
	var from: Rect2 = Harvest.rect_of(_total)
	var res: Dictionary = _rs.call("claim_login_milestone")
	_got = _item_name(res)
	refresh()
	UiMotion.pulse(_total, 0.04)
	Harvest.play(self, from, was, {}, _things(res))


## The gear or the Relic of a gift, for Harvest.
func _things(res: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if res.has("relic"): out.append({"relic": res["relic"]})
	elif not (res.get("item", {}) as Dictionary).is_empty(): out.append({"item": res["item"]})
	return out


func _claim(double: bool, pick: String = "") -> void:
	var was: Dictionary = Harvest.purse()
	var today: int = int((_rs.call("get_daily_login_status") as Dictionary)["currentDay"]) - 1
	var from: Rect2 = Harvest.rect_of(_today if _today.visible else _cells[today] as Control)
	var res: Dictionary = _rs.call("claim_daily_login", double, -1, pick)
	_got = _item_name(res)
	refresh()
	Harvest.play(self, from, was, {}, _things(res))
	var d: int = int(res.get("claimedDay", 0))
	if d > 0 and d < _cells.size(): UiMotion.pulse(_cells[d - 1], 0.1)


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
