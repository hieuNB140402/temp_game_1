class_name RewardSheet
extends Control
## The step after a won expedition node, in one quick beat: three Blessing cards slide up over the field (the battle stays
## in view behind a light dim); a tap picks one and the run goes on. Reroll and the elite "take two" stay as rewarded ads.
## ExpeditionOverlay owns it: `open` shows (or refreshes) the cards, `picked` fires after the tap's pop, `dismiss` slides it away.

const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")

signal picked(blessing_id: String)
signal ad_requested(placement: String)

const RARITY_COLORS: Dictionary = {"COMMON": Color("a9b0bd"), "RARE": Color("5fc4ff"), "EPIC": Color("ffc94a"), "CURSE": Color("e0484a"), "REST": Color("6fd38a"), "SPOILS": Color("e8b04a")}   # CURSE: an Abyss Curse card (ModeCatalog.card); REST, SPOILS: Boss Rush
const CARD_H: float = 440.0
const GAP: float = 16.0
const SIDE: float = 24.0
const DIM_A: float = 0.45
## The icon a card shows, from the first stat bonus or trigger action it has.
const ICONS: Dictionary = {"atkPct": "sword", "defPct": "shield", "maxHpPct": "heart", "parryWindowMs": "hourglass", "breakMult": "bolt",
	"lifestealRatio": "drop", "critRate": "star", "critDamage": "star", "healMaxHpPct": "heart", "gainAp": "gem"}

var _dim: ColorRect
var _panel: VBoxContainer
var _title: Label
var _row: HBoxContainer
var _ads: HBoxContainer
var _busy: bool = false
var _tw: Tween


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	_dim = ColorRect.new()
	_dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dim.color = Color(0.02, 0.02, 0.04, 0.0)
	_dim.mouse_filter = Control.MOUSE_FILTER_STOP   # the field behind cannot be tapped while the cards are up
	add_child(_dim)
	_panel = VBoxContainer.new()
	_panel.add_theme_constant_override("separation", 14)
	add_child(_panel)
	_title = Label.new()
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(_title, "title", UiTokens.GOLD_LIGHT)
	UiLive.plaque(_title)
	_panel.add_child(_title)
	_row = HBoxContainer.new()
	_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_row.add_theme_constant_override("separation", int(GAP))
	_panel.add_child(_row)
	_ads = HBoxContainer.new()
	_ads.add_theme_constant_override("separation", int(GAP))
	_panel.add_child(_ads)
	var sa: Node = get_tree().root.get_node_or_null("SafeArea")
	if sa != null:
		sa.connect("changed", _layout)
	get_viewport().size_changed.connect(_layout)


## Shows the choices. `fresh` = the sheet comes up (slide + stagger); otherwise the cards just refresh in place (reroll, second pick).
## `back`: a way out instead of the reroll (the Abyss's Curse cards), labelled `back_label`.
## `bare`: the cards alone, no reroll nor back button (Boss Rush's pick: its cards are not Blessings to reroll).
func open(title: String, choices: Array[Dictionary], picked_ids: Array[String], can_reroll: bool, can_take2: bool, online: bool, fresh: bool, back_label: String = "", back: Callable = Callable(), bare: bool = false) -> void:
	_busy = false
	visible = true
	_dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_title.text = title
	for c: Node in _row.get_children() + _ads.get_children():
		c.get_parent().remove_child(c)
		c.queue_free()
	var cw: float = _card_w()
	for bl: Dictionary in choices:
		_row.add_child(_card(bl, cw, picked_ids.has(str(bl.get("id", "")))))
	if bare: pass
	elif back.is_valid():
		var bb: Button = ThemeHelper.make_modal_button(back_label, Color(0.75, 0.70, 0.62), 96.0, 22)
		bb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bb.pressed.connect(func() -> void: if not _busy: back.call())
		_ads.add_child(bb)
	else:
		var reroll: Button = ThemeHelper.make_modal_button("REROLL [AD]" if online else "REROLL (OFFLINE)", Color(0.45, 0.88, 1.0), 96.0, 22)
		reroll.disabled = not can_reroll or not online
		reroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		reroll.pressed.connect(func() -> void: if not _busy: ad_requested.emit("blessing_reroll"))
		_ads.add_child(reroll)
	if can_take2:
		var take2: Button = ThemeHelper.make_modal_button("TAKE 2 [AD]" if online else "TAKE 2 (OFFLINE)", Color(1.0, 0.82, 0.30), 96.0, 22)
		take2.disabled = not online
		take2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		take2.pressed.connect(func() -> void: if not _busy: ad_requested.emit("blessing_take_two"))
		_ads.add_child(take2)
	_layout()
	_animate_in(fresh)


func dismiss() -> void:
	if not visible:
		return
	_busy = true
	_dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_kill()
	_tw = create_tween().set_parallel()
	_tw.tween_property(_dim, "color:a", 0.0, 0.2)
	_tw.tween_property(_panel, "position:y", get_viewport_rect().size.y + 40.0, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_tw.chain().tween_callback(func() -> void: visible = false)


## While a reroll / take-two ad plays the cards do not take a tap.
func hold(on: bool) -> void:
	_busy = on


func is_open() -> bool:
	return visible and not _busy


func _card_w() -> float:
	return floorf((_column().size.x - SIDE * 2.0 - GAP * 2.0) / 3.0)


func _column() -> Rect2:
	var vp: Vector2 = get_viewport_rect().size
	var sa: Node = get_tree().root.get_node_or_null("SafeArea")
	return sa.call("content_rect", vp) if sa != null else Rect2(Vector2.ZERO, vp)


func _layout() -> void:
	if not is_inside_tree():
		return
	var col: Rect2 = _column()
	var w: float = col.size.x - SIDE * 2.0
	for c: Node in _row.get_children():
		(c as Control).custom_minimum_size.x = _card_w()
	_panel.size = Vector2(w, 0.0)
	_panel.reset_size()
	_panel.position = Vector2(col.position.x + SIDE, col.end.y - SIDE - _panel.get_combined_minimum_size().y)


func _target_y() -> float:
	return _column().end.y - SIDE - _panel.get_combined_minimum_size().y


func _animate_in(fresh: bool) -> void:
	_kill()
	_tw = create_tween().set_parallel()
	var cards: Array[Node] = _row.get_children()
	if fresh:
		_dim.color.a = 0.0
		_panel.position.y = get_viewport_rect().size.y + 40.0
		_tw.tween_property(_dim, "color:a", DIM_A, 0.22)
		_tw.tween_property(_panel, "position:y", _target_y(), 0.34).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for i: int in range(cards.size()):
		var c: Control = cards[i] as Control
		c.pivot_offset = Vector2(c.custom_minimum_size.x * 0.5, CARD_H * 0.5)
		c.scale = Vector2(0.88, 0.88)
		c.modulate.a = 0.0
		var d: float = (0.12 if fresh else 0.0) + 0.07 * float(i)
		_tw.tween_property(c, "scale", Vector2.ONE, 0.26).set_delay(d).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		_tw.tween_property(c, "modulate:a", 1.0, 0.16).set_delay(d)


func _on_card(card: Button, bid: String) -> void:
	if _busy:
		return
	_busy = true
	_kill()
	_tw = create_tween().set_parallel()
	for c: Node in _row.get_children():
		if c != card:
			_tw.tween_property(c, "modulate:a", 0.25, 0.14)
	_tw.tween_property(card, "scale", Vector2(1.08, 1.08), 0.1).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_tw.tween_property(card, "modulate", Color(1.6, 1.45, 1.1, 1.0), 0.08)
	_tw.chain().tween_property(card, "modulate", Color.WHITE, 0.12)
	_tw.chain().tween_callback(func() -> void: picked.emit(bid))


func _kill() -> void:
	if _tw != null and _tw.is_valid():
		_tw.kill()


func _card(bl: Dictionary, w: float, taken: bool) -> Button:
	var rar: String = str(bl.get("rarity", "COMMON"))
	var col: Color = RARITY_COLORS.get(rar, Color.WHITE)
	var b := Button.new()
	b.name = "Bless_" + str(bl.get("id", ""))
	b.custom_minimum_size = Vector2(w, CARD_H)
	b.focus_mode = Control.FOCUS_NONE
	var locked: String = str(bl.get("locked", ""))   # a card shown but not to be taken (Boss Rush's spoils once the week is claimed)
	b.disabled = taken or not locked.is_empty()
	for st: Array in [["normal", 0.0], ["hover", 0.12], ["pressed", -0.08], ["disabled", -0.3]]:
		var box: PixelBox = PixelKinds.tinted(UiTokens.STONE_800.lightened(float(st[1])) if float(st[1]) >= 0.0 else UiTokens.STONE_900, col.darkened(0.15 if st[0] != "disabled" else 0.6), 4)
		if rar == "EPIC" and st[0] != "disabled":
			box.corners = "bracket"; box.corner_col = UiTokens.GOLD_LIGHT
		b.add_theme_stylebox_override(str(st[0]), box)
	var m := MarginContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for side: String in ["margin_left", "margin_right"]:
		m.add_theme_constant_override(side, 16)
	m.add_theme_constant_override("margin_top", 18)
	m.add_theme_constant_override("margin_bottom", 18)
	b.add_child(m)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 10)
	m.add_child(v)
	v.add_child(_label(str(bl.get("tag", rar)), "caption", col))
	var ic: TextureRect = UiKit.icon_rect(_icon_for(bl), 72)
	ic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(ic)
	var nm: Label = _label(str(bl.get("name", "")), "heading", UiTokens.GOLD_LIGHT if rar == "EPIC" else Color("efe6d2"))
	nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(nm)
	var ds: Label = _label("TAKEN" if taken else (locked if not locked.is_empty() else str(bl.get("desc", ""))), "small", Color("b9b0a2"))
	ds.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	ds.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(ds)
	if rar == "EPIC" and not taken:
		UiLive.glints(b)
	b.pressed.connect(func() -> void: _on_card(b, str(bl.get("id", ""))))
	return b


static func _label(txt: String, role: String, col: Color) -> Label:
	var l := Label.new()
	l.text = txt
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiTokens.style(l, role, col)
	return l


static func _icon_for(bl: Dictionary) -> String:
	if bl.has("icon"): return str(bl["icon"])
	for k: Variant in (bl.get("bonuses", {}) as Dictionary):
		if ICONS.has(str(k)):
			return str(ICONS[str(k)])
	for t: Variant in bl.get("triggers", []) as Array:
		for k: Variant in (t as Dictionary):
			if ICONS.has(str(k)):
				return str(ICONS[str(k)])
	return "star"
