class_name BossRushSheet
extends Control
## The Boss Rush board (BossRushRun), opened from its Modes card: the four variants as rows of the same height (they fill the board),
## each with its rules in a line, this week's reward (or CLAIMED), the first clear's extra and the record (fewest hits; FLAWLESS at
## none). CHALLENGE starts a run; a variant not open yet shows its lock and what opens it. Holding a row shows its card (BossRushCard:
## the bosses in order, the rules in full, the rewards).

signal started(variant: String)
signal closed

const EMBER: Color = BossRushOverlay.EMBER
const ROW_MIN: float = 230.0

var _list: VBoxContainer
var _scroll: ScrollContainer
var _info: Label
var _card: BossRushCard
var _held: String = ""   # the variant whose row is held


func open() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_shell()
	_refresh()
	UiMotion.fade_in(self)


func _build_shell() -> void:
	var dim := ColorRect.new()
	dim.color = Color(0.05, 0.02, 0.02, 0.84)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var column := SafeFrame.new()
	column.pad = Vector4(24.0, 24.0, 24.0, 24.0)
	add_child(column)
	var panel := PanelContainer.new()
	var frame: PixelBox = PixelBox.make("panel"); PixelKinds.margins(frame, 0, 0); frame.trim = Color("6e3a2a"); frame.corner_col = EMBER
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
	title.text = "BOSS RUSH"
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiTokens.style(title, "heading", EMBER.lightened(0.15))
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
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(_scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 12)
	_scroll.add_child(_list)
	_scroll.resized.connect(func() -> void: _list.custom_minimum_size.y = _scroll.size.y)   # the rows share the board's height
	_scroll.get_v_scroll_bar().value_changed.connect(func(_v: float) -> void: if not _held.is_empty(): _release())   # a scroll is not a hold
	_card = BossRushCard.new()
	add_child(_card)


func _refresh() -> void:
	var dm: Node = get_tree().root.get_node("DataManager")
	var names: Array[String] = []
	for id: String in BossRushRun.roster(): names.append(Loc.t(str((dm.call("get_enemy", id) as Dictionary).get("name", id))))
	_info.text = Loc.t("%s (finale)\nAs strong as at stage %s  •  each variant pays once a week\nNew week in %s") % [
		"  →  ".join(names), BountyRun.level_name(), BossRushRun.reset_text()]
	for c: Node in _list.get_children(): _list.remove_child(c); c.queue_free()   # out at once, so the new rows keep their names
	for v: Dictionary in BossRushRun.variants(): _list.add_child(_row(v))


## A variant's row: its icon and name, its rules, this week's reward or CLAIMED, the record, and CHALLENGE or a lock. Holding the row
## (not its button) for HOLD_SEC opens its card.
func _row(v: Dictionary) -> Control:
	var id: String = str(v.get("id", ""))
	var col: Color = Color(str(v.get("color", "#ffffff")))
	var open_v: bool = BossRushRun.is_unlocked(id)
	var claimed: bool = BossRushRun.is_claimed(id)
	var p := Button.new()
	p.name = "Rush_%s" % id
	ButtonKit.card(p, "a Boss Rush variant row (its CHALLENGE is the role button)")
	p.custom_minimum_size = Vector2(0, ROW_MIN)
	p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	p.focus_mode = Control.FOCUS_NONE
	p.mouse_filter = Control.MOUSE_FILTER_PASS   # a drag on a row still scrolls the list
	var box: StyleBox = PixelKinds.tinted(Color("2a1612") if open_v and not claimed else UiTokens.STONE_900, col if open_v else UiTokens.IRON, 3 if open_v and not claimed else 2)
	for st: String in ["normal", "hover", "pressed", "disabled", "focus", "hover_pressed"]: p.add_theme_stylebox_override(st, box)
	if not open_v: p.modulate = Color(1, 1, 1, 0.62)
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 26.0; hb.offset_right = -28.0; hb.offset_top = 10.0; hb.offset_bottom = -10.0
	hb.add_theme_constant_override("separation", 16)
	p.add_child(hb)
	var ic_box := VBoxContainer.new()
	ic_box.custom_minimum_size = Vector2(120, 0); ic_box.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(ic_box)
	var ic: TextureRect = UiKit.icon_rect(str(v.get("icon", "swords")), 88)
	ic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	ic.modulate = col.lightened(0.2)
	ic_box.add_child(ic)
	if BossRushRun.is_flawless(id): ic_box.add_child(_label("FLAWLESS", "caption", Color(0.55, 1.0, 0.95), HORIZONTAL_ALIGNMENT_CENTER))
	var body := VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL; body.alignment = BoxContainer.ALIGNMENT_CENTER
	body.add_theme_constant_override("separation", 6)
	hb.add_child(body)
	body.add_child(_label(BossRushOverlay.title_of(id), "heading", col.lightened(0.15)))
	body.add_child(_label(str(v.get("desc", "")), "small", UiTokens.TEXT, HORIZONTAL_ALIGNMENT_LEFT, true))
	var rew: Dictionary = BossRushRun.reward(id)
	body.add_child(_label(Loc.t("CLAIMED THIS WEEK  •  for the record") if claimed else Loc.t("THIS WEEK: %d GOLD  •  %d STONES  •  %d GEMS") % [int(rew["gold"]), int(rew["upgradeStones"]), int(rew["gems"])], "small", UiTokens.GOLD if claimed else UiTokens.GOLD_LIGHT, HORIZONTAL_ALIGNMENT_LEFT, true))
	var best: int = BossRushRun.best_hits(id)
	var rec: String = Loc.n("BEST: %d HIT", "BEST: %d HITS", best) if best >= 0 else (Loc.t("FIRST CLEAR: %s") % _first_text(id))
	body.add_child(_label(rec, "small", UiTokens.TEXT_MUTED))
	var side := VBoxContainer.new()
	side.custom_minimum_size = Vector2(200, 0); side.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(side)
	_ignore(hb)
	if open_v:
		var b := Button.new()
		b.name = "RushGo_%s" % id
		b.text = "CHALLENGE"
		b.custom_minimum_size = Vector2(200, 100); b.focus_mode = Control.FOCUS_NONE
		ButtonKit.assign(b, "secondary" if claimed else "primary")   # a claimed week keeps the plain slate button
		b.add_theme_font_size_override("font_size", 28)
		b.disabled = not BossRushRun.can_start(id)
		b.pressed.connect(func() -> void: started.emit(id))
		side.add_child(b)
	else:
		var lk: TextureRect = UiKit.icon_rect("lock", 60)
		lk.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		side.add_child(lk)
		side.add_child(_label("CLEAR BOSS RUSH FIRST", "caption", UiTokens.TEXT_MUTED, HORIZONTAL_ALIGNMENT_CENTER, true))
		_ignore(side)
	p.button_down.connect(func() -> void:
		_held = id
		SkillDeck._hold_strip(p, true)
		VfxKit.later(p, SkillDeck.HOLD_SEC, func() -> void: if _held == id: _card.open(p, id)))
	p.button_up.connect(func() -> void: _release(p))
	return p


static func _first_text(id: String) -> String:
	var fr: Dictionary = BossRushRun.first_reward(id)
	return Loc.t("A RELIC") if bool(fr.get("relic", false)) else BossRushRun.reward_text(fr)


func _label(text: String, role: String, col: Color, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT, wrap: bool = false) -> Label:
	var l := Label.new()
	l.text = text; l.horizontal_alignment = align
	if wrap: l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	else: l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; l.clip_text = true   # one line: every row keeps its height
	UiTokens.style(l, role, col)
	if not wrap: ModeCatalog.fit_line(l)
	return l


func _ignore(n: Node) -> void:
	if n is Control: (n as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c: Node in n.get_children(): _ignore(c)


## The hold ends (released, or the list scrolled): the card closes.
func _release(p: Control = null) -> void:
	_held = ""
	if p != null and is_instance_valid(p): SkillDeck._hold_strip(p as Button, false)
	_card.close()


func _on_close() -> void:
	closed.emit()
	queue_free()
