class_name KarmaHud
extends Node
## HUD for "Vô Vỏ Chi Kiếm" (see KarmaCombat): the stance and buffs in the hero's status row, and in the enemy's its marks and
## Nghiệp Hỏa (a flame with the stack count).
## Built in code and driven by EventBus.karma_changed; heroes without the mechanic never see it.

const STANCE_TEXT: Array[String] = ["ASH STANCE", "INFERNO STANCE", "PURGATORY STANCE", "ASURA REALM"]   # English keys: shown through Loc.t
const STANCE_COLOR: Array[String] = ["#cdbd9d", "#ff7a2b", "#6fb7ff", "#d97bff"]

var fsm: BattleFSM
var _hero_lbl: RichTextLabel
var _enemy_lbl: RichTextLabel
var _fire: Control
var _row: HBoxContainer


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
		enemy_box.move_child(_row, 0)
		_enemy_lbl = _label(_row)
		_fire = HudChrome.status(EmberIcon.new(), 54.0, UiTokens.EMBER_LIGHT)
		enemy_box.add_child(_fire)
	for n: Control in [_hero_lbl, _row, _fire]:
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
	l.add_theme_font_override("normal_font", UiTokens.body_font())
	l.add_theme_font_override("bold_font", UiTokens.bold_font())
	l.add_theme_font_size_override("normal_font_size", 23)
	l.add_theme_font_size_override("bold_font_size", 23)
	l.add_theme_color_override("font_outline_color", UiTokens.INK)
	l.add_theme_constant_override("outline_size", 4)
	box.add_child(l)
	return l


func _on_changed(s: Dictionary) -> void:
	if _hero_lbl == null or not is_instance_valid(_hero_lbl) or fsm == null or fsm.karma == null:
		return
	var st: int = int(s["stance"])
	var hero: String = "[color=%s][b]%s[/b][/color]" % [STANCE_COLOR[st], Loc.t(STANCE_TEXT[st])]
	if int(s["realm_turns"]) > 0:
		hero += "  [color=%s]%s[/color]" % [STANCE_COLOR[3], Loc.n("%d turn", "%d turns", int(s["realm_turns"]))]
	if int(s["shield"]) > 0:
		hero += "  [color=#9fd0ff]" + Loc.t("SHIELD x%d") % int(s["shield"]) + "[/color]"
	if int(s["body_turns"]) > 0:
		hero += "  [color=#ff9a55]" + Loc.t("FLAME BODY %d") % int(s["body_turns"]) + "[/color]"
	if bool(s["counter_last"]):
		hero += "  [color=#ffe27a]" + Loc.t("REVERSE SCALE!") + "[/color]"
	_hero_lbl.text = hero
	(_fire.get_node("N") as Label).text = str(int(s["stacks"]))
	_fire.modulate = Color(1, 1, 1, 1.0 if int(s["stacks"]) > 0 else 0.5)
	var foe: String = ""
	if int(s["mark_turns"]) > 0:
		foe += "[color=#ffe27a]" + Loc.t("MARK %d") % int(s["mark_turns"]) + "[/color]  "
	if int(s["brittle_turns"]) > 0:
		foe += "[color=#ff6a6a]" + Loc.tc("karma", "ARMOR BREAK %d") % int(s["brittle_turns"]) + "[/color]"
	_enemy_lbl.text = foe.strip_edges()
