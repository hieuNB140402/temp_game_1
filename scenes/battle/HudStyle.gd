class_name HudStyle
extends RefCounted
## The battle HUD's sides as in the owner's mock-up (2026-12-21): no card frames, the name over a long bevelled HP bar with the
## number on it (the hero on the left, the enemy on the right, mirrored), a thin break bar under the enemy's, and a status row
## under each bar (every buff and debuff as icons with counts: StatusStrip; then the hero's Relics, the enemy's affixes). AP moves to the top of the bottom panel:
## "n/m" and nine points of energy; DODGE and PARRY get a picture and the gothic letters (DefenseFace).

const NAME_ROOM: float = 420.0   # the enemy's name beside its rank badge
const HP_H: float = 52.0
const BREAK_H: float = 12.0
const STATUS_H: float = 58.0
const GEM: Vector2 = EnergyIcon.POINT


static func apply(hud: Node) -> void:
	var hero_card: PanelContainer = hud.get("hero_card")
	var enemy_card: PanelContainer = hud.get("enemy_card")
	for card: PanelContainer in [hero_card, enemy_card]:
		card.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
		(card.get_node("VBox") as VBoxContainer).add_theme_constant_override("separation", 12)
	var hn: Label = hud.get("hero_name_lbl") as Label
	var en: Label = hud.get("enemy_name_lbl") as Label
	UiTokens.style(hn, "heading", UiTokens.GOLD_LIGHT)
	UiTokens.style(en, "heading", UiTokens.BLOOD_LIGHT)
	for l: Label in [hn, en]:
		l.add_theme_font_size_override("font_size", 38)
		l.add_theme_constant_override("outline_size", 8)
		l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	en.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	en.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiTokens.style(hud.get("wave_lbl") as Label, "caption", UiTokens.TEXT_MUTED)
	_bar(hud.get("hero_hp_bar") as ProgressBar, hud.get("hero_hp_lbl") as Label, HP_H, 6.0, false, UiTokens.JADE_LIGHT, UiTokens.JADE)
	_bar(hud.get("enemy_hp_bar") as ProgressBar, hud.get("enemy_hp_lbl") as Label, HP_H, 6.0, true, UiTokens.BLOOD_LIGHT, UiTokens.BLOOD)
	_bar(hud.get("enemy_break_bar") as ProgressBar, null, BREAK_H, 2.0, true, UiTokens.ICE_LIGHT, UiTokens.ICE)
	_rows(hud)
	for side: Array in [[hud.get("hero_hp_bar"), hero_card], [hud.get("enemy_hp_bar"), enemy_card]]:
		var lh := HudLive.LowHp.new()
		lh.bar = side[0] as ProgressBar
		lh.card = side[1] as Control
		lh.hero = side[1] == hero_card
		(side[1] as Node).add_child(lh)
	_ap_row(hud)
	(hud.get_node("BottomPanel/StoneInnerFrame") as Control).visible = false   # the cards reach the screen's sides
	DefenseFace.dress(hud.get("dodge_btn") as Button, "DODGE", "act_dodge")
	DefenseFace.dress(hud.get("parry_btn") as Button, "PARRY", "act_parry")
	(hud.get_node("BottomPanel") as ColorRect).color = Color("141618")
	(hud.get_node("BottomPanel/StoneLedgeTop") as ColorRect).color = Color("1e2123")
	(hud.get_node("BottomPanel/BrassTrim") as ColorRect).color = Color("4a4a49")


## Hero: name, bar, a spacer as tall as the enemy's break bar, the status row. Enemy: the same, mirrored, with the wave
## label and the shield layers in its status row.
static func _rows(hud: Node) -> void:
	var hvb: VBoxContainer = (hud.get("hero_card") as Node).get_node("VBox") as VBoxContainer
	if hvb.get_node_or_null("StatusRow") != null:
		return
	var hp_row: Control = hvb.get_node_or_null("HpRow") as Control   # empty (the bar carries its numbers): it would push the status row down
	if hp_row != null: hp_row.visible = false
	var gap := Control.new()
	gap.name = "BreakGap"
	gap.custom_minimum_size = Vector2(0.0, BREAK_H)
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hvb.add_child(gap)
	hvb.move_child(gap, (hud.get("hero_hp_bar") as Node).get_index() + 1)
	_status_row(hvb, BoxContainer.ALIGNMENT_BEGIN)
	var evb: VBoxContainer = (hud.get("enemy_card") as Node).get_node("VBox") as VBoxContainer
	var row: HBoxContainer = _status_row(evb, BoxContainer.ALIGNMENT_END)
	_break_row(hud.get("enemy_break_bar") as ProgressBar, evb)
	var wave: Label = hud.get("wave_lbl") as Label
	wave.reparent(row)
	wave.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var title := Label.new()   # the epithet: kept for the code that sets it, not shown in this layout
	title.name = "EnemyTitle"
	title.visible = false
	(hud.get("enemy_name_lbl") as Node).get_parent().add_child(title)


## The Break bar carries its name at its empty end; the row is no taller than the bar, so both sides stay level.
static func _break_row(bar: ProgressBar, vb: VBoxContainer) -> void:
	var row := HBoxContainer.new()
	row.name = "BreakRow"
	row.add_theme_constant_override("separation", 14)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(row)
	vb.move_child(row, bar.get_index())
	var name_lbl := Label.new()
	name_lbl.name = "BreakName"
	name_lbl.text = Loc.tc("bar", "BREAK"); name_lbl.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	UiTokens.style(name_lbl, "caption", UiTokens.ICE_LIGHT)
	name_lbl.add_theme_font_size_override("font_size", 24)
	name_lbl.add_theme_constant_override("outline_size", 6)
	var seat := Control.new()
	seat.mouse_filter = Control.MOUSE_FILTER_IGNORE
	seat.add_child(name_lbl)
	var need: Vector2 = name_lbl.get_theme_font("font").get_string_size(name_lbl.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 24)
	seat.custom_minimum_size = Vector2(ceilf(need.x) + 2.0, BREAK_H)
	name_lbl.position = Vector2(0.0, roundf((BREAK_H - need.y) * 0.5))
	row.add_child(seat)
	bar.reparent(row)
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL


static func _status_row(vb: VBoxContainer, align: BoxContainer.AlignmentMode) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.name = "StatusRow"
	row.alignment = align
	row.custom_minimum_size = Vector2(0.0, STATUS_H)
	row.add_theme_constant_override("separation", 12)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(row)
	return row


## The enemy's rank (B, A, S, SS) as a framed letter badge at the end of its name row; "" shows none.
static func enemy_rank(hud: Node, rank: String) -> void:
	UiKit.fit_font(hud.get("enemy_name_lbl") as Label, NAME_ROOM, 38, 30)   # a long name (the Black Tide Caller) gets a smaller face, never an ellipsis
	var row: Node = (hud.get("enemy_name_lbl") as Label).get_parent()
	var old: Node = row.get_node_or_null("RankBadge")
	if old != null:
		row.remove_child(old)
		old.queue_free()
	if rank.is_empty():
		return
	var badge: PanelContainer = RankStyle.badge(rank, false, 44.0)
	badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(badge)


static func enemy_title(hud: Node, text: String) -> void:
	var lbl: Label = (hud.get("enemy_name_lbl") as Label).get_parent().get_node_or_null("EnemyTitle") as Label
	if lbl != null:
		lbl.text = text


## "n/m" and the energy icons, out of the hero's card into the bottom panel (HudLayout places the row).
static func _ap_row(hud: Node) -> void:
	var ap: Label = hud.get("ap_lbl") as Label
	var row: HBoxContainer = hud.get("ap_orbs_row") as HBoxContainer
	var panel: Control = hud.get_node("BottomPanel") as Control
	if row.get_parent() != panel:
		row.reparent(panel)
	if ap.get_parent() != row:
		ap.reparent(row)
	row.move_child(ap, 0)
	row.name = "ApRow"
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE   # it is as wide as the panel and lies over SKIP TURN: it must let the taps through
	row.add_theme_constant_override("separation", 2)   # one point is 50 wide: nine of them end before SKIP TURN
	row.alignment = BoxContainer.ALIGNMENT_BEGIN
	ap.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	ap.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	ap.custom_minimum_size = Vector2(112.0, 0.0)
	UiTokens.style(ap, "number", UiTokens.TEXT)
	ap.add_theme_font_size_override("font_size", 52)
	if row.get_node_or_null("Shimmer") == null:
		var sh := HudLive.GemShimmer.new()
		sh.name = "Shimmer"
		sh.label = ap
		row.add_child(sh)


## A long framed bar (StoneBar), its fill `inset` inside it; its number (when given) moves onto the bar, centred, in pixel digits.
static func _bar(bar: ProgressBar, num: Label, h: float, inset: float, mirror: bool, top: Color, bottom: Color) -> void:
	bar.custom_minimum_size.y = h
	StoneBar.dress(bar, top, bottom, inset, mirror)
	for c: Node in bar.get_children():
		if c.has_method("reset"):
			c.set("ticks", 0)
			c.set("inset", inset)
	if num != null and num.get_parent() != bar:
		num.reparent(bar)
		num.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		num.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UiTokens.style(num, "number", UiTokens.TEXT)
		num.add_theme_font_size_override("font_size", 40)
		num.add_theme_constant_override("outline_size", 8)


## AP crystal styles (lit / empty) for ThemeHelper's orbs.
static func gem(lit: bool) -> StyleBox:
	return EnergyIcon.orb(lit)
