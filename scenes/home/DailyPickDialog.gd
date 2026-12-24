class_name DailyPickDialog
extends Control
## The gift that closes a calendar: three cards, one to take. A Relic not owned yet (greyed once all are owned), gear of a rank, or the row's currency.

signal picked(kind: String)   # RELIC | GEAR | CURRENCY

var _entry: Dictionary
var _open: Array


static func make(entry: Dictionary, open_kinds: Array) -> DailyPickDialog:
	var d := DailyPickDialog.new()
	d._entry = entry; d._open = open_kinds
	return d


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = UiTokens.DIM
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var card := PanelContainer.new()
	card.name = "Card"
	card.set_anchors_preset(Control.PRESET_CENTER)
	card.offset_left = -440.0; card.offset_right = 440.0
	card.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(card)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 22)
	card.add_child(vb)
	var title := Label.new()
	title.text = "CHOOSE A GIFT"
	vb.add_child(title)
	UiKit.setup_popup(card, title)
	var rank: String = Economy.daily_pick_gear()
	_row(vb, "RELIC", UiKit.icon_rect("nav_talents", 88), Loc.t("A NEW RELIC"), Loc.t("One you do not own yet.") if _open.has("RELIC") else Loc.t("You own every Relic."), UiKit.CREAM)
	_row(vb, "GEAR", UiKit.icon_rect("sword", 88), Loc.t("%s GEAR") % rank, Loc.t("A random piece of rank %s.") % rank, RankStyle.gear_color(rank))
	_row(vb, "CURRENCY", UiKit.currency_icon(str(_entry["currency"]), 88), Economy.label(str(_entry["currency"]), int(_entry["amount"])), Loc.t("Yours to spend as you like."), UiKit.CYAN)
	var back := Button.new()
	back.text = "BACK"
	back.custom_minimum_size = Vector2(0.0, 96.0)
	ButtonKit.assign(back, "secondary")
	back.pressed.connect(queue_free)
	vb.add_child(back)
	UiMotion.pop_in(card)


func _row(parent: Control, kind: String, icon: Control, title: String, note: String, col: Color) -> void:
	var box := PanelContainer.new()
	box.theme_type_variation = "Card"
	parent.add_child(box)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 20)
	box.add_child(hb)
	icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(icon)
	var mid := VBoxContainer.new()
	mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mid.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.add_child(mid)
	for part: Array in [[title, 30, col], [note, 24, UiTokens.TEXT_MUTED]]:
		var l := Label.new()
		l.text = str(part[0])
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		UiKit.style_label(l, int(part[1]), part[2] as Color, 4)
		mid.add_child(l)
	var b := Button.new()
	b.name = kind
	b.text = "TAKE"
	b.custom_minimum_size = Vector2(190.0, UiTokens.TOUCH)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ButtonKit.assign(b, "reward")
	b.disabled = not _open.has(kind)
	b.pressed.connect(func() -> void: picked.emit(kind); queue_free())
	hb.add_child(b)
