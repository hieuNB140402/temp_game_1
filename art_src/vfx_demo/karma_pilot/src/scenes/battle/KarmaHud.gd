class_name KarmaHud
extends Node
## HUD for "Vô Vỏ Chi Kiếm" (see KarmaCombat): the stance and buffs under the hero's AP row, and the enemy's Nghiệp Hỏa pips and marks on its card.
## Built in code and driven by EventBus.karma_changed; heroes without the mechanic never see it.

const STANCE_TEXT: Array[String] = ["THẾ TÀN TRO", "THẾ HỎA NGỤC", "THẾ LUYỆN NGỤC", "A TU LA GIỚI"]
const STANCE_COLOR: Array[String] = ["#cdbd9d", "#ff7a2b", "#6fb7ff", "#d97bff"]

var fsm: BattleFSM
var _hero_lbl: RichTextLabel
var _enemy_lbl: RichTextLabel
var _pips: _Pips
var _row: HBoxContainer


## Nine small squares: the filled ones are Nghiệp Hỏa stacks.
class _Pips extends Control:
	var filled: int = 0
	var total: int = 9

	func _init() -> void:
		custom_minimum_size = Vector2(160, 18)

	func _draw() -> void:
		var size_px: float = 14.0
		var gap: float = 3.0
		for i: int in range(total):
			var r := Rect2(Vector2(float(i) * (size_px + gap), 2.0), Vector2(size_px, size_px))
			draw_rect(r, Color(1.0, 0.42 - 0.03 * float(i), 0.10) if i < filled else Color(0.16, 0.12, 0.12, 0.9))
			draw_rect(r, Color(0.05, 0.03, 0.03), false, 1.5)


static func attach(hud: Node, fsm_in: BattleFSM, hero_box: Control, enemy_box: Control) -> void:
	var node: KarmaHud = hud.get_node_or_null("KarmaHud") as KarmaHud
	if node == null:
		node = KarmaHud.new()
		node.name = "KarmaHud"
		hud.add_child(node)
		(hud.get_tree().root.get_node("EventBus") as Node).connect("karma_changed", node._on_changed)
	node.setup(fsm_in, hero_box, enemy_box)


func setup(fsm_in: BattleFSM, hero_box: Control, enemy_box: Control) -> void:
	fsm = fsm_in
	var on: bool = fsm.karma != null
	KarmaAura.attach(get_parent().get_parent(), fsm)
	if _hero_lbl == null or not is_instance_valid(_hero_lbl):
		_hero_lbl = _label(hero_box)
		_row = HBoxContainer.new()
		_row.add_theme_constant_override("separation", 10)
		enemy_box.add_child(_row)
		_pips = _Pips.new()
		_row.add_child(_pips)
		_enemy_lbl = _label(_row)
	for n: Control in [_hero_lbl, _row]:
		n.visible = on
	if on:
		_on_changed(fsm.karma.snapshot())


func _label(box: Control) -> RichTextLabel:
	var l := RichTextLabel.new()
	l.bbcode_enabled = true
	l.fit_content = true
	l.scroll_active = false
	l.autowrap_mode = TextServer.AUTOWRAP_OFF
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("normal_font_size", 17)
	l.add_theme_font_size_override("bold_font_size", 17)
	box.add_child(l)
	return l


func _on_changed(s: Dictionary) -> void:
	if _hero_lbl == null or not is_instance_valid(_hero_lbl) or fsm == null or fsm.karma == null:
		return
	var st: int = int(s["stance"])
	var hero: String = "[color=%s][b]%s[/b][/color]" % [STANCE_COLOR[st], STANCE_TEXT[st]]
	if int(s["realm_turns"]) > 0:
		hero += "  [color=%s]%d lượt[/color]" % [STANCE_COLOR[3], int(s["realm_turns"])]
	if int(s["shield"]) > 0:
		hero += "  [color=#9fd0ff]KHIÊN x%d[/color]" % int(s["shield"])
	if int(s["body_turns"]) > 0:
		hero += "  [color=#ff9a55]HỎA THÂN %d[/color]" % int(s["body_turns"])
	if bool(s["counter_last"]):
		hero += "  [color=#ffe27a]NGHỊCH LÂN![/color]"
	_hero_lbl.text = hero
	_pips.filled = int(s["stacks"])
	_pips.queue_redraw()
	var foe: String = "[color=#ff7a2b][b]NGHIỆP HỎA %d[/b][/color]" % int(s["stacks"])
	if int(s["mark_turns"]) > 0:
		foe += "  [color=#ffe27a]DẤU ẤN %d[/color]" % int(s["mark_turns"])
	if int(s["brittle_turns"]) > 0:
		foe += "  [color=#ff6a6a]VỠ GIÁP %d[/color]" % int(s["brittle_turns"])
	_enemy_lbl.text = foe
