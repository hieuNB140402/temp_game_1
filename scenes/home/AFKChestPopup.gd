extends Control
## AFK Chest popup showing 12h cap progress, claim, and 2h Fast Forward Ad.

@onready var info_lbl: Label = $Card/VBox/InfoLbl
@onready var fill_bar: ProgressBar = $Card/VBox/FillBar
@onready var claim_btn: Button = $Card/VBox/ClaimBtn
@onready var ff_btn: Button = $Card/VBox/FastForwardBtn

var _waiting_ad: bool = false


func _ready() -> void:
	UiKit.setup_popup($Card, $Card/VBox/Title as Label)
	var chest: TextureRect = UiKit.icon_rect("chest_gold", 144)
	chest.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	$Card/VBox.add_child(chest)
	$Card/VBox.move_child(chest, 1)
	$Card/VBox/CloseBtn.pressed.connect(func() -> void: visible = false)
	claim_btn.theme_type_variation = "BtnGold"
	ff_btn.theme_type_variation = "BtnPrimary"
	UiLive.shine(claim_btn)
	claim_btn.pressed.connect(_on_claim)
	ff_btn.pressed.connect(_on_fast_forward)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)
	refresh()


func refresh() -> void:
	var rs: Node = get_tree().root.get_node("RetentionSystem")
	var prev: Dictionary = rs.call("preview_afk_rewards")
	var elapsed: int = int(prev["elapsedSeconds"])
	var hrs: float = float(elapsed) / 3600.0
	fill_bar.max_value = 43200
	fill_bar.value = elapsed
	info_lbl.text = "Accumulated: %.1f / 12.0 hrs\nGold: +%d   |   Stones: +%d" % [hrs, int(prev["gold"]), int(prev["upgradeStones"])]
	claim_btn.disabled = elapsed <= 0

	var rem: int = int(rs.call("get_fast_forward_remaining"))
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	var online: bool = true if mon == null else bool(mon.call("is_online"))
	ff_btn.disabled = rem <= 0 or not online
	ff_btn.text = "Fast forward 2h (offline)" if not online else "Fast forward +2h  ·  watch ad (%d left)" % rem


func _on_claim() -> void:
	get_tree().root.get_node("RetentionSystem").call("claim_afk_rewards")
	refresh()


func _on_fast_forward() -> void:
	_waiting_ad = true
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null:
		mon.call("show_rewarded_ad", "afk_fast_forward")
	else:
		get_tree().root.get_node("RetentionSystem").call("claim_afk_fast_forward")
		_waiting_ad = false
		refresh()


func _on_ad_rewarded(placement_id: String) -> void:
	if _waiting_ad and placement_id == "afk_fast_forward":
		_waiting_ad = false
		get_tree().root.get_node("RetentionSystem").call("claim_afk_fast_forward")
		refresh()


func _on_ad_failed(placement_id: String) -> void:
	if placement_id == "afk_fast_forward":
		_waiting_ad = false
