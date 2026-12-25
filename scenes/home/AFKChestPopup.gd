extends PlinthBoard
## The AFK chest: how long it has gathered (its cap is data/economy.json afk), what lies in it, CLAIM, and the Gold ad beside it (the same daily offer as
## the "+" on the wallet; the gems in it are the ads left today). The chest glows the more the fuller it is.

const GLOW: Color = Color(1.0, 0.55, 0.2)
const BTN_H: float = 164.0   # both buttons

var fill_bar: ProgressBar
var time_lbl: Label
var claim_btn: SlateButton
var ff_btn: Button
var gains: Dictionary = {}   # currency id -> its CostChip
var pips: AdPips

var _ff_chip: CostChip
var _ff_off: Label
var _waiting_ad: bool = false


func _ready() -> void:
	_shell(940.0)
	title.text = "AFK CHEST"
	fill_bar = ProgressBar.new()
	fill_bar.name = "FillBar"
	fill_bar.show_percentage = false
	fill_bar.custom_minimum_size = Vector2(0.0, 36.0)
	StoneBar.dress(fill_bar, UiTokens.EMBER_LIGHT, UiTokens.EMBER, 3.0)
	body.add_child(fill_bar)
	time_lbl = Label.new()
	time_lbl.name = "TimeLbl"
	time_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiKit.style_label(time_lbl, 32, UiTokens.TEXT_MUTED, 4)
	body.add_child(time_lbl)
	var held := HBoxContainer.new()
	held.name = "Gains"
	held.add_theme_constant_override("separation", 18)
	body.add_child(held)
	for cur: String in ["gold", "upgradeStones"]:
		var chip: CostChip = CostChip.new().setup(cur, 0, 40, false, true)
		chip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		held.add_child(chip)
		gains[cur] = chip
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	body.add_child(row)
	claim_btn = SlateButton.new().setup("CLAIM", "", "primary", 48)
	claim_btn.name = "ClaimBtn"
	UiTokens.style(claim_btn.label, "title", UiKit.CREAM)
	claim_btn.label.add_theme_font_size_override("font_size", 52)
	claim_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiLive.shine(claim_btn)
	claim_btn.pressed.connect(_on_claim)
	row.add_child(claim_btn)
	claim_btn.custom_minimum_size.y = BTN_H
	_build_ad_button(row)
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad_rewarded)
	bus.connect("ad_failed_or_closed", _on_ad_failed)
	refresh()


func _build_ad_button(host: Control) -> void:
	ff_btn = Button.new()
	ff_btn.name = "FastForwardBtn"
	ff_btn.focus_mode = Control.FOCUS_NONE
	ff_btn.custom_minimum_size = Vector2(0.0, BTN_H)
	ff_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ButtonKit.assign(ff_btn, "reward")
	ff_btn.pressed.connect(_on_fast_forward)
	host.add_child(ff_btn)
	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 6)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ff_btn.add_child(col)
	var hb := HBoxContainer.new()
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_theme_constant_override("separation", 14)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_child(hb)
	pips = _pips()
	pips.custom_minimum_size.y = 34.0
	col.add_child(pips)
	hb.add_child(UiKit.icon_rect("ad", 60))
	_ff_chip = CostChip.new().setup("gold", 0, 28, false, true)
	hb.add_child(_ff_chip)
	_ff_off = Label.new()
	_ff_off.text = "OFFLINE"
	_ff_off.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_ff_off.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(_ff_off, 24, UiKit.CREAM, 6)
	hb.add_child(_ff_off)


func refresh() -> void:
	var rs: Node = get_tree().root.get_node("RetentionSystem")
	var prev: Dictionary = rs.call("preview_afk_rewards")
	var elapsed: int = int(prev["elapsedSeconds"])
	var cap: int = Economy.afk_max_seconds()
	fill_bar.max_value = cap
	fill_bar.value = elapsed
	time_lbl.text = "%s / %s" % [_clock(elapsed), _clock(cap)]
	time_lbl.add_theme_color_override("font_color", UiTokens.GOLD_LIGHT if elapsed >= cap else UiTokens.TEXT_MUTED)
	stage.show_picture("chest_gold", Color(GLOW, lerpf(0.12, 0.42, clampf(float(elapsed) / float(maxi(1, cap)), 0.0, 1.0))))
	for cur: String in gains:
		(gains[cur] as CostChip).set_amount(int(prev[cur]))
	claim_btn.disabled = elapsed <= 0

	var offer: Dictionary = Economy.daily_ad_offer(Economy.fast_forward_offer_id())
	var rem: int = int(rs.call("get_fast_forward_remaining"))
	var online: bool = is_online(self)
	ff_btn.disabled = rem <= 0 or not online
	_ff_chip.visible = online
	_ff_chip.set_amount(int(offer.get("amount", 0)))
	_ff_off.visible = not online
	pips.show_left(rem, int(offer.get("limitPerDay", 0)))


## Hours and minutes: 5:07.
@warning_ignore("integer_division")
static func _clock(sec: int) -> String: return "%d:%02d" % [sec / 3600, sec / 60 % 60]


func _on_claim() -> void:
	var was: Dictionary = Harvest.purse()
	get_tree().root.get_node("RetentionSystem").call("claim_afk_rewards")
	stage.pulse()
	refresh()
	Harvest.play(self, Harvest.rect_of(stage), was, HomeTopBar.purse(self))


func _on_fast_forward() -> void:
	_waiting_ad = true
	var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
	if mon != null: mon.call("show_rewarded_ad", "afk_fast_forward")
	else: _on_ad_rewarded("afk_fast_forward")


func _on_ad_rewarded(placement_id: String) -> void:
	if _waiting_ad and placement_id == "afk_fast_forward":
		_waiting_ad = false
		var was: Dictionary = Harvest.purse()
		get_tree().root.get_node("RetentionSystem").call("claim_afk_fast_forward")
		UiMotion.pulse(_ff_chip, 0.18)
		refresh()
		Harvest.play(self, Harvest.rect_of(ff_btn), was, HomeTopBar.purse(self))


func _on_ad_failed(placement_id: String) -> void:
	if placement_id == "afk_fast_forward":
		_waiting_ad = false
