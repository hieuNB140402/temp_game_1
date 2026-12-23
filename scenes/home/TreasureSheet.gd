class_name TreasureSheet
extends Control
## Treasure Hunt's tier picker, opened from its Modes card (TreasureRun): the three vaults from the chapters opened (a locked one shows
## what opens it), each with how hard its foes hit and how rich its chests are; START HUNT uses one of today's maps.

signal started(tier: int)
signal closed

const AMBER := Color("ffcf6b")
const ROW_H: float = 150.0

var _tier: int = 1
var _rows: VBoxContainer
var _start: Button
var _info: Label


func open() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_tier = TreasureRun.top_tier()
	var dim := ColorRect.new()
	dim.color = Color(0.03, 0.02, 0.01, 0.84); dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var column := SafeFrame.new()
	column.pad = Vector4(24.0, 220.0, 24.0, 220.0)
	add_child(column)
	var panel := PanelContainer.new()
	var frame: PixelBox = PixelBox.make("panel"); PixelKinds.margins(frame, 0, 0); frame.trim = UiTokens.GOLD_DARK; frame.corner_col = AMBER
	panel.add_theme_stylebox_override("panel", frame)
	column.add_child(panel)
	var margin := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]: margin.add_theme_constant_override("margin_" + side, 56)
	panel.add_child(margin)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	margin.add_child(vb)
	var head := HBoxContainer.new()
	vb.add_child(head)
	var title := Label.new()
	title.text = "TREASURE HUNT"; title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiTokens.style(title, "heading", UiTokens.GOLD_LIGHT)
	head.add_child(title)
	var close_btn := Button.new()
	close_btn.text = "X"; close_btn.custom_minimum_size = Vector2(96, 96); close_btn.add_theme_font_size_override("font_size", 28)
	ButtonKit.assign(close_btn, "danger"); close_btn.focus_mode = Control.FOCUS_NONE
	close_btn.pressed.connect(func() -> void: closed.emit(); queue_free())
	head.add_child(close_btn)
	_info = Label.new(); _info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiTokens.style(_info, "small", UiTokens.TEXT)
	_info.text = Loc.t("Choose a vault. Battles, traps, chests, a merchant and an altar lie between you and its keeper; his chest is the richest. A fall keeps half the bag.\nMaps left today: %d") % TreasureRun.maps_left()
	vb.add_child(_info)
	_rows = VBoxContainer.new(); _rows.add_theme_constant_override("separation", 10)
	_rows.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(_rows)
	_start = Button.new()
	_start.name = "TreasureStart"; _start.text = "START HUNT"; _start.custom_minimum_size = Vector2(0, 110)
	ButtonKit.assign(_start, "primary"); _start.focus_mode = Control.FOCUS_NONE; _start.add_theme_font_size_override("font_size", 32)
	_start.pressed.connect(func() -> void:
		if not TreasureRun.can_start(_tier): return
		started.emit(_tier); queue_free())
	vb.add_child(_start)
	_refresh()
	UiMotion.fade_in(self)


func _refresh() -> void:
	for c: Node in _rows.get_children(): _rows.remove_child(c); c.queue_free()
	for d: Variant in TreasureRun.cfg().get("tiers", []) as Array:
		_rows.add_child(_row(d as Dictionary))
	_start.disabled = not TreasureRun.can_start(_tier)


## One vault: picked (gold edge), open, or locked with what opens it.
func _row(d: Dictionary) -> Button:
	var t: int = int(d["id"])
	var open_t: bool = TreasureRun.tier_open(t)
	var picked: bool = t == _tier
	var b := Button.new()
	ButtonKit.card(b, "a vault tier row: picked = amber edge, locked = disabled")
	b.name = "TreasureTier_%d" % t; b.custom_minimum_size = Vector2(0, ROW_H); b.focus_mode = Control.FOCUS_NONE
	b.disabled = not open_t
	var box: StyleBox = PixelKinds.tinted(Color("2a1c12") if picked else UiTokens.STONE_900, AMBER if picked else (UiTokens.GOLD_DARK if open_t else UiTokens.IRON), 3 if picked else 2)
	for st: String in ["normal", "hover", "pressed", "disabled", "focus"]: b.add_theme_stylebox_override(st, box)
	b.pressed.connect(func() -> void: _tier = t; _refresh())
	var hb := HBoxContainer.new(); hb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); hb.offset_left = 28.0; hb.offset_right = -28.0
	hb.add_theme_constant_override("separation", 18); hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(hb)
	var ic: TextureRect = UiKit.icon_rect("chest_gold" if t >= 3 else "chest", 84)
	ic.modulate = Color.WHITE if open_t else Color(0.5, 0.5, 0.55); ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(ic)
	var col := VBoxContainer.new(); col.size_flags_horizontal = Control.SIZE_EXPAND_FILL; col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_child(col)
	var name_l := Label.new(); name_l.text = Loc.t("TIER %d  •  %s") % [t, Loc.up(str(d.get("name", "")))]
	UiTokens.style(name_l, "heading" if picked else "body", AMBER if picked else (UiTokens.TEXT if open_t else UiTokens.TEXT_DIM))
	col.add_child(name_l)
	var sub := Label.new()
	var stage_txt: String = str(d.get("refStage", d.get("stage", ""))).replace(":", "-")   # the campaign stage its foes are as strong as
	sub.text = (Loc.t("Foes as strong as stage %s  •  Loot x%.1f") % [stage_txt, float(d.get("loot", 1.0))]) if open_t else str(d.get("label", "LOCKED"))
	UiTokens.style(sub, "small", UiTokens.TEXT_MUTED if open_t else UiTokens.BLOOD_LIGHT)
	col.add_child(sub)
	for l: Node in col.get_children(): (l as Label).mouse_filter = Control.MOUSE_FILTER_IGNORE; (l as Label).clip_text = true
	if not open_t:
		var lock: TextureRect = UiKit.icon_rect("lock", 56); lock.size_flags_vertical = Control.SIZE_SHRINK_CENTER; lock.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hb.add_child(lock)
	return b
