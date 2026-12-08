extends Control
## 7-Day Daily Login modal with optional x2 Rewarded Ad multiplier.

@onready var day_list: VBoxContainer = $Card/VBox/DayList
@onready var status_lbl: Label = $Card/VBox/StatusLbl
@onready var claim_btn: Button = $Card/VBox/Btns/ClaimBtn
@onready var double_btn: Button = $Card/VBox/Btns/DoubleBtn

var _waiting_ad: bool = false


func _ready() -> void:
	$Card/VBox/CloseBtn.pressed.connect(func() -> void: visible = false)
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
	for entry: Dictionary in info["table"]:
		var d: int = int(entry["day"])
		var lbl := Label.new()
		var mark: String = "  <-- TODAY" if d == cur_day else ""
		lbl.text = "Day %d: %s%s" % [d, str(entry["label"]), mark]
		lbl.add_theme_font_size_override("font_size", 24)
		if d == cur_day:
			lbl.add_theme_color_override("font_color", Color(1.0, 0.91, 0.54))
		day_list.add_child(lbl)

	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	var is_online: bool = true if mon == null else bool(mon.call("is_online"))
	claim_btn.disabled = not can_claim
	double_btn.disabled = not can_claim or not is_online
	double_btn.text = "x2 (OFFLINE)" if not is_online else "x2 REWARD (AD)"
	status_lbl.text = "Ready to Claim Day %d!" % cur_day if can_claim else "Already claimed today (or clock tampered)."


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
