class_name RewardSheet
extends Control
## The choices between two fights, dealt where the skill cards lie: the battle stays in view over them and a tap picks one (one pick a fight). Three stand
## in a row, four lie two by two (PickCard; PickBook says what is on them). Blessings can be rolled again for an ad; a choice with an `act` of its own (the
## Crossroads, a Blood Contract) runs that instead of `picked`.
## ExpeditionOverlay owns it: `open` / `deal` show (or refresh) the cards, `picked` fires after the tap's pop, `dismiss` slides the panel away.

signal picked(blessing_id: String)
signal ad_requested(placement: String)

const RARITY_COLORS: Dictionary = {"COMMON": Color("a9b0bd"), "RARE": Color("5fc4ff"), "EPIC": Color("ffc94a"), "CURSE": Color("e0484a"), "REST": Color("6fd38a"), "SPOILS": Color("e8b04a")}   # CURSE: an Abyss Curse card (ModeCatalog.card); REST, SPOILS: Boss Rush
const GAP: float = 12.0
const SIDE: float = 18.0
const HEAD_H: float = 96.0     # the title and what stands beside it
const TOP: float = 12.0
const DIM_A: float = 0.22
## The icon a card shows, from the first stat bonus or trigger action it has.
const ICONS: Dictionary = {"atkPct": "sword", "defPct": "shield", "maxHpPct": "heart", "parryWindowMs": "hourglass", "breakMult": "bolt",
	"lifestealRatio": "drop", "critRate": "star", "critDamage": "star", "healMaxHpPct": "heart", "gainAp": "gem", "goldPct": "coin"}

var field: Control             # the battle's bottom panel, which the cards cover

var _dim: ColorRect
var _panel: ColorRect
var _title: Label
var _head: HBoxContainer
var _ads: HBoxContainer        # beside the title: the reroll or the way back, or what the hero has (AP, Gold)
var _row: HBoxContainer
var _row2: HBoxContainer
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
	_panel = ColorRect.new()
	_panel.color = Color("141618")
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_panel)
	var edge := ColorRect.new()
	edge.color = Color("4a4a49")
	edge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(edge)
	edge.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	edge.offset_bottom = 4.0
	_head = _hbox(16)
	_panel.add_child(_head)
	_title = Label.new()
	_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_title.clip_text = true
	UiTokens.style(_title, "title", UiTokens.GOLD_LIGHT)
	_head.add_child(_title)
	_ads = _hbox(12)
	_head.add_child(_ads)
	_row = _hbox(int(GAP))
	_row2 = _hbox(int(GAP))
	_panel.add_child(_row)
	_panel.add_child(_row2)
	var sa: Node = get_tree().root.get_node_or_null("SafeArea")
	if sa != null:
		sa.connect("changed", _layout)
	get_viewport().size_changed.connect(_layout)


## The Blessing, Curse or mode choices (PickBook.card). `fresh` = the panel comes up; otherwise the cards just refresh in place (reroll).
## `back`: a way out instead of the reroll (the Abyss's Curse cards), labelled `back_label`.
## `bare`: the cards alone, no reroll nor back button (Boss Rush's pick: its cards are not Blessings to reroll).
func open(title: String, choices: Array[Dictionary], can_reroll: bool, online: bool, fresh: bool, back_label: String = "", back: Callable = Callable(), bare: bool = false) -> void:
	var cards: Array[Dictionary] = []
	for c: Dictionary in choices: cards.append(PickBook.card(c))
	var side: Array[Control] = []
	if bare: pass
	elif back.is_valid():
		side.append(_side_btn(back_label, "", "secondary", back))
	else:
		var reroll: SlateButton = _side_btn("REROLL", "ad", "reward", func() -> void: ad_requested.emit("blessing_reroll"))
		reroll.name = "Reroll"
		reroll.disabled = not can_reroll or not online
		side.append(reroll)
	deal(title, cards, side, fresh)


## Any cards (PickCard) under a title, with `side` at its right.
func deal(title: String, cards: Array[Dictionary], side: Array[Control], fresh: bool) -> void:
	_busy = false
	visible = true
	_dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_title.text = title
	for c: Node in _row.get_children() + _row2.get_children() + _ads.get_children():
		c.get_parent().remove_child(c)
		c.queue_free()
	for s: Control in side: _ads.add_child(s)
	var two: bool = cards.size() > 3
	for i: int in range(cards.size()):
		var card: PickCard = PickCard.new().setup(cards[i], two)
		card.pressed.connect(_on_card.bind(card))
		if bool(cards[i].get("glint", false)) and not card.disabled: UiLive.glints(card)
		(_row2 if two and i >= 2 else _row).add_child(card)
	_layout()
	_animate_in(fresh)


## What the hero has, for `side`: his AP and his Gold.
static func purse(ap: int, max_ap: int, gold: int) -> Array[Control]:
	var chip := PanelContainer.new()
	chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	chip.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	chip.add_theme_stylebox_override("panel", HudChrome.make("topchip"))
	var hb: HBoxContainer = _hbox(8)
	chip.add_child(hb)
	var l := Label.new()
	l.text = "%d/%d" % [ap, max_ap]
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiKit.style_label(l, 32, UiKit.CREAM, 4)
	hb.add_child(l)
	hb.add_child(EnergyIcon.make())
	return [chip, CostChip.new().setup("gold", gold)] as Array[Control]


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


## While an ad plays the cards do not take a tap.
func hold(on: bool) -> void:
	_busy = on


func is_open() -> bool:
	return visible and not _busy


func _side_btn(words: String, icon: String, role: String, cb: Callable) -> SlateButton:
	var b: SlateButton = SlateButton.new().setup(words, icon, role, 28)
	b.custom_minimum_size = Vector2(maxf(250.0, b.label.get_combined_minimum_size().x + (110.0 if not icon.is_empty() else 52.0)), HEAD_H)
	b.pressed.connect(func() -> void: if not _busy: cb.call())
	return b


func _column() -> Rect2:
	var vp: Vector2 = get_viewport_rect().size
	var sa: Node = get_tree().root.get_node_or_null("SafeArea")
	return sa.call("content_rect", vp) if sa != null else Rect2(Vector2.ZERO, vp)


## The top of the battle's bottom panel.
func _top() -> float:
	return field.get_global_rect().position.y if field != null and is_instance_valid(field) else get_viewport_rect().size.y * 0.55


func _layout() -> void:
	if not is_inside_tree():
		return
	var col: Rect2 = _column()
	var vp: Vector2 = get_viewport_rect().size
	_panel.position = Vector2(0.0, _top())
	_panel.size = Vector2(vp.x, vp.y - _panel.position.y)
	var x: float = col.position.x + SIDE
	var w: float = col.size.x - SIDE * 2.0
	_head.position = Vector2(x, TOP)
	_head.size = Vector2(w, HEAD_H)
	UiKit.fit_font(_title, w - _ads.get_combined_minimum_size().x - 24.0, 48, 26)
	var y: float = TOP + HEAD_H + GAP
	var room: float = col.end.y - SIDE - _panel.position.y - y
	var two: bool = _row2.get_child_count() > 0
	var h: float = floorf((room - GAP) * 0.5) if two else room
	_row.position = Vector2(x, y)
	_row.size = Vector2(w, h)
	_row2.position = Vector2(x, y + h + GAP)
	_row2.size = Vector2(w, h)


func _animate_in(fresh: bool) -> void:
	_kill()
	_tw = create_tween().set_parallel()
	var cards: Array[Node] = _row.get_children() + _row2.get_children()
	if fresh:
		_dim.color.a = 0.0
		var y: float = _panel.position.y
		_panel.position.y = get_viewport_rect().size.y + 40.0
		_tw.tween_property(_dim, "color:a", DIM_A, 0.22)
		_tw.tween_property(_panel, "position:y", y, 0.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	else:
		_dim.color.a = DIM_A
	for i: int in range(cards.size()):
		var c: Control = cards[i] as Control
		var full: float = c.modulate.a
		c.modulate.a = 0.0
		_tw.tween_property(c, "modulate:a", full, 0.18).set_delay((0.12 if fresh else 0.0) + 0.07 * float(i))


func _on_card(card: PickCard) -> void:
	if _busy:
		return
	var act: Callable = card.info.get("act", Callable()) as Callable
	if (card.info.get("cost", {}) as Dictionary).has("ad"):   # the ad may come to nothing: the cards stay as they are
		act.call()
		return
	_busy = true
	_kill()
	_tw = create_tween().set_parallel()
	for c: Node in _row.get_children() + _row2.get_children():
		if c != card:
			_tw.tween_property(c, "modulate:a", 0.25, 0.14)
	card.pivot_offset = card.size * 0.5
	card.z_index = 1
	_tw.tween_property(card, "scale", Vector2(1.04, 1.04), 0.1).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_tw.tween_property(card, "modulate", Color(1.6, 1.45, 1.1, 1.0), 0.08)
	_tw.chain().tween_property(card, "modulate", Color.WHITE, 0.12)
	_tw.chain().tween_callback(func() -> void:
		if act.is_valid(): act.call()
		else: picked.emit(str(card.info.get("id", ""))))


func _kill() -> void:
	if _tw != null and _tw.is_valid():
		_tw.kill()


static func _hbox(gap: int) -> HBoxContainer:
	var hb := HBoxContainer.new()
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_theme_constant_override("separation", gap)
	return hb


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
