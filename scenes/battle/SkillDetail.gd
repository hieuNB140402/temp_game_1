class_name SkillDetail
extends PanelContainer
## The hold-to-inspect card of a skill: its name on a plaque, the AP it costs, what it does (damage, hits, break,
## pierce, statuses, the hero mechanic's tags) and the skill tree's description. One card per HUD layer, shown above
## the skill area while a skill button is held and closed on release.

const MAX_W: float = 900.0

var _title: Label
var _cost: Label
var _body: VBoxContainer


static func _card_for(btn: Control) -> SkillDetail:
	var layer: CanvasLayer = btn.get_canvas_layer_node()
	var host: Node = layer if layer != null else btn.get_tree().current_scene
	var card: SkillDetail = host.get_node_or_null("SkillDetail") as SkillDetail
	if card == null:
		card = SkillDetail.new()
		card.name = "SkillDetail"
		card.visible = false
		host.add_child(card)
	return card


static func show_for(btn: Control, sk: Dictionary, cost: int, stats: Dictionary, desc: String) -> void:
	_card_for(btn).open(btn, sk, cost, stats, desc)


static func hide_from(btn: Control) -> void:
	var layer: CanvasLayer = btn.get_canvas_layer_node()
	var host: Node = layer if layer != null else btn.get_tree().current_scene
	var card: SkillDetail = host.get_node_or_null("SkillDetail") as SkillDetail
	if card != null and card.visible:
		UiMotion.pop_out(card)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 40
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(vb)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 14)
	vb.add_child(head)
	_title = Label.new()
	_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(_title)
	_cost = Label.new()
	_cost.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(_cost)
	vb.add_child(HSeparator.new())
	_body = VBoxContainer.new()
	_body.add_theme_constant_override("separation", 8)
	vb.add_child(_body)
	var hint := Label.new()
	hint.text = "Release to close"
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	UiTokens.style(hint, "caption", UiTokens.TEXT_DIM)
	vb.add_child(hint)


func open(btn: Control, sk: Dictionary, cost: int, stats: Dictionary, desc: String) -> void:
	_title.text = Loc.up(str(sk.get("name", ""))) + (("  " + Loc.t("Lv.%d") % int(sk["level"])) if sk.has("level") else "")
	UiTokens.style(_title, "heading", UiTokens.GOLD_LIGHT)
	_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_cost.text = SkillInfo.cost_text(sk, cost)
	UiTokens.style(_cost, "number", UiTokens.JADE_LIGHT if cost == 0 else UiTokens.EMBER_LIGHT)
	_cost.add_theme_font_size_override("font_size", 48)
	for c: Node in _body.get_children():
		c.queue_free()
	var first: bool = true
	for line: String in SkillInfo.lines(sk, stats, desc):
		var l := Label.new()
		l.text = line
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		UiTokens.style(l, "body" if first else "small", UiTokens.TEXT if first else UiTokens.TEXT_MUTED)
		_body.add_child(l)
		first = false
	var vp: Vector2 = btn.get_viewport().get_visible_rect().size
	var w: float = minf(vp.x - 48.0, MAX_W)
	custom_minimum_size = Vector2(w, 0.0)
	size = Vector2(w, 0.0)
	visible = true
	await get_tree().process_frame   # let the wrapped text take the card's width, then shrink the card to fit it
	if not is_inside_tree():
		return
	reset_size()
	await get_tree().process_frame
	if not is_inside_tree():
		return
	var area_top: float = btn.get_global_rect().position.y   # above the whole skill area (its header included)
	var n: Node = btn
	while n != null and n.name != &"PlayerDecisionBox":
		n = n.get_parent()
	if n is Control:
		area_top = (n as Control).get_global_rect().position.y
	position = Vector2((vp.x - size.x) * 0.5, maxf(24.0, area_top - size.y - 28.0))
	UiMotion.pop_in(self)
