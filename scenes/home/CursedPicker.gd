class_name CursedPicker
extends Control
## The Cursed Expedition sheet for one cleared stage (CursedRun): all Curses of the library, tap to take or drop one, up to
## CursedRun.max_curses(); the total extra loot and START at the bottom. It opens with the last pick. Built in code, like RelicPopup.

signal started(ids: Array)
signal closed

const VIOLET: Color = CursedOverlay.VIOLET

var chapter: int = 1
var stage: int = 1
var picked: Array[String] = []
var _list: VBoxContainer
var _total: Label
var _start: Button


func open_for(ch: int, st: int) -> void:
	chapter = ch; stage = st
	picked = CursedRun.last_pick()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build_shell()
	_refresh()
	UiMotion.fade_in(self)


func _build_shell() -> void:
	var dim := ColorRect.new()
	dim.color = Color(0.03, 0.0, 0.06, 0.82)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var column := SafeFrame.new()
	column.pad = Vector4(24.0, 24.0, 24.0, 24.0)
	add_child(column)
	var panel := PanelContainer.new()
	var frame: PixelBox = PixelBox.make("panel"); PixelKinds.margins(frame, 0, 0); frame.trim = Color("5b2c8a"); frame.corner_col = VIOLET
	panel.add_theme_stylebox_override("panel", frame)
	column.add_child(panel)
	var margin := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]: margin.add_theme_constant_override("margin_" + side, 18)
	panel.add_child(margin)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	margin.add_child(vb)
	var head := HBoxContainer.new()
	vb.add_child(head)
	var title := Label.new()
	title.text = "CURSED EXPEDITION"
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiTokens.style(title, "heading", VIOLET.lightened(0.25))
	head.add_child(title)
	var close_btn := Button.new()
	close_btn.text = "X"; close_btn.custom_minimum_size = Vector2(96, 96)
	close_btn.add_theme_font_size_override("font_size", 28); ButtonKit.assign(close_btn, "danger"); close_btn.focus_mode = Control.FOCUS_NONE
	close_btn.pressed.connect(_on_close)
	head.add_child(close_btn)
	var stage_d: Dictionary = get_tree().root.get_node("DataManager").call("get_stage", chapter, stage) as Dictionary
	var info := Label.new()
	var mark: int = CursedRun.mark(chapter, stage)
	var gems: int = CursedRun.mark_gems(stage_d, CursedRun.full_mark())
	info.text = Loc.t("%d-%d  %s   ·   pick up to %d Curses\n%s%s") % [chapter, stage, Loc.t(str(stage_d.get("name", ""))), CursedRun.max_curses(),
		(Loc.t("Best here: CURSED x%d") % mark) if mark > 0 else Loc.t("Not cleared with Curses yet"), (Loc.t("   ·   first clear with %d: +%d Gems") % [CursedRun.full_mark(), gems]) if gems > 0 else ""]
	info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(info, "small", UiTokens.TEXT)
	vb.add_child(info)
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 10)
	scroll.add_child(_list)
	_total = Label.new()
	_total.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; _total.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(_total, "body", UiTokens.GOLD_LIGHT)
	vb.add_child(_total)
	_start = Button.new()
	_start.name = "CursedStartBtn"
	_start.custom_minimum_size = Vector2(0, 120)
	ButtonKit.assign(_start, "special"); _start.focus_mode = Control.FOCUS_NONE
	_start.add_theme_font_size_override("font_size", 34)
	_start.pressed.connect(func() -> void: if not picked.is_empty(): started.emit(picked.duplicate()))
	vb.add_child(_start)


func _refresh() -> void:
	for c: Node in _list.get_children(): _list.remove_child(c); c.queue_free()   # out at once, so the new rows keep their names
	for c: Dictionary in ModeCatalog.curses(): _list.add_child(_row(c))
	var pct: int = roundi(CursedRun.reward_pct(CursedRun.picks(picked)) * 100.0)
	_total.text = Loc.t("CURSED x%d   ·   +%d%% GOLD, STONES, HELL EMBER") % [picked.size(), pct] if not picked.is_empty() else Loc.t("Tap Curses to take them")
	_start.text = Loc.t("START  +%d%% LOOT") % pct if not picked.is_empty() else Loc.t("PICK A CURSE")
	_start.disabled = picked.is_empty()


func _row(c: Dictionary) -> Button:
	var id: String = str(c.get("id", ""))
	var on: bool = picked.has(id)
	var full: bool = picked.size() >= CursedRun.max_curses() and not on
	var b := Button.new()
	b.name = "Curse_" + id
	ButtonKit.card(b, "a Curse row: picked = violet edge and a check, full = dimmed")
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, 128)
	b.disabled = full
	for st: String in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		b.add_theme_stylebox_override(st, PixelKinds.tinted(Color("2a1442") if on else UiTokens.STONE_900, VIOLET if on else UiTokens.IRON, 3 if on else 2))
	if full: b.modulate = Color(1, 1, 1, 0.45)
	b.pressed.connect(func() -> void:
		if on: picked.erase(id)
		elif picked.size() < CursedRun.max_curses(): picked.append(id)
		_refresh())
	var hb := HBoxContainer.new()
	hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 18.0; hb.offset_right = -18.0
	hb.add_theme_constant_override("separation", 16)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(hb)
	var ic: TextureRect = UiKit.icon_rect("check" if on else str(c.get("icon", "skull")), 72)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ic.modulate = VIOLET.lightened(0.3) if on else Color(0.85, 0.8, 0.9)
	hb.add_child(ic)
	var body := VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.alignment = BoxContainer.ALIGNMENT_CENTER
	body.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(body)
	for t: Array in [[str(c.get("name", "")), "body", VIOLET.lightened(0.35) if on else UiTokens.TEXT], [str(c.get("desc", "")), "small", UiTokens.TEXT_MUTED]]:
		var l := Label.new()
		l.text = str(t[0]); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiTokens.style(l, str(t[1]), t[2] as Color)
		body.add_child(l)
	var pct := Label.new()
	pct.text = "+%d%%" % roundi(float(c.get("rewardPct", 0.0)) * 100.0)
	pct.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	pct.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(pct, "number", UiTokens.GOLD_LIGHT if on else UiTokens.GOLD)
	hb.add_child(pct)
	return b


func _on_close() -> void:
	closed.emit()
	queue_free()
