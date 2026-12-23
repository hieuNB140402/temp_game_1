class_name TrialSheet
extends Control
## The Trial Tower sheet (TrialRun), opened from its Modes card: this week's 10 floors from the top down, all rows the same height,
## each with its rules' names and its first-clear reward; holding a row shows the floor's card (TrialFloorCard: the rules in full,
## the reward). The next floor has FIGHT, a cleared one REPLAY (a share of its gold; a loss still costs a try), the rest wait locked. The header shows the reset countdown and the tries left, with one more try for an ad when none is left.

signal started(floor_num: int)
signal closed

const STEEL: Color = TrialOverlay.STEEL
const ROW_H: float = 164.0   # every floor's row

var _list: VBoxContainer
var _scroll: ScrollContainer
var _info: Label
var _ad: Button
var _card: TrialFloorCard
var _held: int = 0   # the floor whose row is held


func open() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_shell()
	_refresh()
	var bus: Node = get_tree().root.get_node_or_null("EventBus")
	if bus != null: bus.connect("ad_reward_granted", _on_ad)
	UiMotion.fade_in(self)


func _build_shell() -> void:
	var dim := ColorRect.new()
	dim.color = Color(0.01, 0.03, 0.05, 0.84)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var column := SafeFrame.new()
	column.pad = Vector4(24.0, 24.0, 24.0, 24.0)
	add_child(column)
	var panel := PanelContainer.new()
	var frame: PixelBox = PixelBox.make("panel"); PixelKinds.margins(frame, 0, 0); frame.trim = Color("2f5d6e"); frame.corner_col = STEEL
	panel.add_theme_stylebox_override("panel", frame)
	column.add_child(panel)
	var margin := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]: margin.add_theme_constant_override("margin_" + side, 56)
	panel.add_child(margin)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	margin.add_child(vb)
	var head := HBoxContainer.new()
	vb.add_child(head)
	var title := Label.new()
	title.text = "TRIAL TOWER"
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiTokens.style(title, "heading", STEEL.lightened(0.2))
	head.add_child(title)
	var close_btn := Button.new()
	close_btn.text = "X"; close_btn.custom_minimum_size = Vector2(96, 96)
	close_btn.add_theme_font_size_override("font_size", 28); ButtonKit.assign(close_btn, "danger"); close_btn.focus_mode = Control.FOCUS_NONE
	close_btn.pressed.connect(_on_close)
	head.add_child(close_btn)
	_info = Label.new()
	_info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(_info, "small", UiTokens.TEXT)
	vb.add_child(_info)
	_ad = Button.new()
	_ad.name = "TrialAdBtn"
	_ad.custom_minimum_size = Vector2(0, 96); ButtonKit.assign(_ad, "reward"); _ad.focus_mode = Control.FOCUS_NONE
	_ad.add_theme_font_size_override("font_size", 28)
	_ad.pressed.connect(func() -> void:
		var mon: Node = get_tree().root.get_node_or_null("MonetizationManager")
		if mon != null: mon.call("show_rewarded_ad", "trial_retry")
		else: _on_ad("trial_retry"))
	vb.add_child(_ad)
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(_scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 10)
	_scroll.add_child(_list)
	_scroll.get_v_scroll_bar().value_changed.connect(func(_v: float) -> void: if _held != 0: _release())   # a scroll is not a hold
	_card = TrialFloorCard.new()
	add_child(_card)


func _refresh() -> void:
	var s: Dictionary = TrialRun.store()
	var per: int = int(TrialRun.cfg().get("lossesPerWeek", 5))
	_info.text = Loc.t("A new tower in %s  •  best: %d/%d floors\nTries left: %d (%d a week)  •  a win gives the try back") % [
		TrialRun.reset_text(), int(s.get("best", 0)), TrialRun.floors(), maxi(0, TrialRun.tries_left()), per]
	_ad.visible = TrialRun.tries_left() <= 0
	_ad.disabled = not TrialRun.ad_available()
	_ad.text = Loc.t("+1 TRY [WATCH AD]  (%d left this week)") % TrialRun.ads_left() if TrialRun.ad_available() else Loc.t("No tries left: new tower in %s") % TrialRun.reset_text()
	for c: Node in _list.get_children(): _list.remove_child(c); c.queue_free()   # out at once, so the new rows keep their names
	var target: Control = null
	for f: int in range(TrialRun.floors(), 0, -1):
		var row: Control = _row(f)
		_list.add_child(row)
		if f == TrialRun.next_floor(): target = row
	if target != null: _scroll_to.call_deferred(target)


func _scroll_to(c: Control) -> void:
	if is_instance_valid(c): _scroll.ensure_control_visible(c)


## A floor's row, the same height for every floor: its number (and role), each rule's icon and name, what it pays, and FIGHT /
## REPLAY / a lock. Holding the row (not its button) for HOLD_SEC opens the floor's card (the rules in full, the reward).
func _row(f: int) -> Control:
	var d: Dictionary = TrialRun.floor_def(f)
	var cleared: bool = TrialRun.is_cleared(f)
	var nxt: bool = f == TrialRun.next_floor()
	var p := Button.new()
	p.name = "Floor_%d" % f
	ButtonKit.card(p, "a Trial floor row (its FIGHT / REPLAY is the role button)")
	p.custom_minimum_size = Vector2(0, ROW_H)
	p.focus_mode = Control.FOCUS_NONE
	p.mouse_filter = Control.MOUSE_FILTER_PASS   # a drag on a row still scrolls the list
	var box: StyleBox = PixelKinds.tinted(Color("12262e") if nxt else UiTokens.STONE_900, STEEL if nxt else (UiTokens.GOLD if cleared else UiTokens.IRON), 3 if nxt else 2)
	for st: String in ["normal", "hover", "pressed", "disabled", "focus", "hover_pressed"]: p.add_theme_stylebox_override(st, box)
	if not cleared and not nxt: p.modulate = Color(1, 1, 1, 0.62)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 18.0; hb.offset_right = -24.0; hb.offset_top = 8.0; hb.offset_bottom = -8.0
	hb.add_theme_constant_override("separation", 14)
	p.add_child(hb)
	var num := VBoxContainer.new()
	num.custom_minimum_size = Vector2(104, 0); num.alignment = BoxContainer.ALIGNMENT_CENTER
	num.add_theme_constant_override("separation", 0)
	hb.add_child(num)
	for t: Array in [["FLOOR", "caption", UiTokens.TEXT_MUTED], [str(f), "number", STEEL if nxt else UiTokens.GOLD_LIGHT], [str(d["role"]) if str(d["role"]) != "NORMAL" else "", "caption", UiTokens.BLOOD_LIGHT]]:
		if str(t[0]).is_empty(): continue
		num.add_child(_label(str(t[0]), str(t[1]), t[2] as Color, HORIZONTAL_ALIGNMENT_CENTER))
	var body := VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL; body.alignment = BoxContainer.ALIGNMENT_CENTER
	body.add_theme_constant_override("separation", 4)
	hb.add_child(body)
	for rv: Variant in d["rules"] as Array:
		var r: Dictionary = rv as Dictionary
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 8)
		var ic: TextureRect = UiKit.icon_rect(str(r.get("icon", "skull")), 38)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		line.add_child(ic)
		var nl: Label = _label(str(r.get("name", "")), "body", UiTokens.TEXT)
		nl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(nl)
		body.add_child(line)
	var rew: Dictionary = TrialRun.reward(f)
	var extra: String = ("  •  " + Loc.t("+%d GEMS") % int(rew["gems"]) if rew.has("gems") else "") + ("  •  " + Loc.t("RELIC") if rew.has("relic") else "")
	var pay: Label = _label("CLEARED  •  hold for details" if TrialRun.is_claimed(f) else Loc.t("%d GOLD  •  %d STONES%s") % [int(rew.get("gold", 0)), int(rew.get("upgradeStones", 0)), extra], "small", UiTokens.GOLD if cleared else UiTokens.GOLD_LIGHT)
	pay.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # the boss floor names a Relic too
	pay.clip_text = false; pay.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
	body.add_child(pay)
	var side := VBoxContainer.new()
	side.custom_minimum_size = Vector2(150, 0); side.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(side)
	_ignore(hb)
	if cleared or nxt:
		var b := Button.new()
		b.name = ("TrialFight_%d" if nxt else "TrialReplay_%d") % f
		b.text = "FIGHT" if nxt else "REPLAY"
		b.custom_minimum_size = Vector2(150, 96); b.focus_mode = Control.FOCUS_NONE
		ButtonKit.assign(b, "primary" if nxt else "secondary")   # REPLAY is the plain slate button
		b.add_theme_font_size_override("font_size", 30 if nxt else 26)
		b.disabled = not TrialRun.can_start(f)
		b.pressed.connect(func() -> void: started.emit(f))
		side.add_child(b)
	else:
		var lk: TextureRect = UiKit.icon_rect("lock", 60)
		lk.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		lk.mouse_filter = Control.MOUSE_FILTER_IGNORE
		side.add_child(lk)
	p.button_down.connect(func() -> void:
		_held = f
		SkillDeck._hold_strip(p, true)
		VfxKit.later(p, SkillDeck.HOLD_SEC, func() -> void: if _held == f: _card.open(p, f)))
	p.button_up.connect(func() -> void: _release(p))
	return p


func _label(text: String, role: String, col: Color, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text; l.horizontal_alignment = align
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS   # one line: every row keeps its height
	l.clip_text = true
	UiTokens.style(l, role, col)
	ModeCatalog.fit_line(l)
	return l


func _ignore(n: Node) -> void:
	if n is Control: (n as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c: Node in n.get_children(): _ignore(c)


## The hold ends (released, or the list scrolled): the card closes.
func _release(p: Control = null) -> void:
	_held = 0
	if p != null and is_instance_valid(p): SkillDeck._hold_strip(p as Button, false)
	_card.close()


func _on_ad(placement_id: String) -> void:
	if placement_id != "trial_retry" or not is_inside_tree(): return
	TrialRun.add_ad_retry()
	_refresh()


func _on_close() -> void:
	closed.emit()
	queue_free()
