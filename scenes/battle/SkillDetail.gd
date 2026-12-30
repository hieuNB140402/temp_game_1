class_name SkillDetail
extends Control
## The hold-to-inspect card of a skill, built like the lower panel of the skill screen (SkillTreeDetail): its picture, its name and level, three big numbers
## (the damage it would do to this enemy now, Break, AP), its effects one by one with their icons, and the coloured text. It is measured out of sight
## first, then shown, always in the same place above the skills. One card per HUD layer; it closes on release.

const MAX_W: float = 1000.0
const PIC: float = 268.0

var _panel: PanelContainer
var _serial: int = 0
var _of: Control   # the button it was opened from
var _pop: Tween


static func _card_for(btn: Control) -> SkillDetail:
	var layer: CanvasLayer = btn.get_canvas_layer_node()
	var host: Node = layer if layer != null else btn.get_tree().current_scene
	var card: SkillDetail = host.get_node_or_null("SkillDetail") as SkillDetail
	if card == null:
		card = SkillDetail.new()
		card.name = "SkillDetail"
		card.visible = false
		card.mouse_filter = Control.MOUSE_FILTER_IGNORE
		card.z_index = 40
		host.add_child(card)
	return card


static func show_for(btn: Control, sk: Dictionary, cost: int, fsm: BattleFSM, desc: String) -> void:
	_card_for(btn).open(btn, sk, cost, fsm, desc)


static func hide_from(btn: Control) -> void:
	var layer: CanvasLayer = btn.get_canvas_layer_node()
	var host: Node = layer if layer != null else btn.get_tree().current_scene
	var card: SkillDetail = host.get_node_or_null("SkillDetail") as SkillDetail
	if card != null and card._of == btn: card.close()


## Another skill is pressed (a second finger): whatever card is open goes.
static func hide_others(btn: Control) -> void:
	var layer: CanvasLayer = btn.get_canvas_layer_node()
	var card: SkillDetail = (layer if layer != null else btn.get_tree().current_scene).get_node_or_null("SkillDetail") as SkillDetail
	if card != null and card._of != btn: card.close()


func close() -> void:
	_serial += 1   # a card still being measured never shows
	_of = null
	if not visible: return
	if _pop != null: _pop.kill()
	_pop = create_tween().set_parallel(true)
	_pop.tween_property(self, "scale", Vector2(0.94, 0.94), 0.12).set_ease(Tween.EASE_IN)
	_pop.tween_property(self, "modulate:a", 0.0, 0.12)
	_pop.chain().tween_callback(hide)


## The skills went away under the finger (one was cast, the turn ended): no release will come to close it.
func _process(_delta: float) -> void:
	if _of != null and not (is_instance_valid(_of) and _of.is_visible_in_tree()): close()


func open(btn: Control, sk: Dictionary, cost: int, fsm: BattleFSM, desc: String) -> void:
	_serial += 1
	var mine: int = _serial
	_of = btn
	if _pop != null: _pop.kill()   # the last one still leaving must not hide this one
	if _panel != null: _panel.queue_free()
	var vp: Vector2 = btn.get_viewport().get_visible_rect().size
	var w: float = minf(vp.x - 40.0, MAX_W)
	_panel = PanelContainer.new()
	var fr: StoneFrame = StoneFrame.make("panel").pad(30.0, 28.0, 28.0)
	_panel.add_theme_stylebox_override("panel", fr)
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.custom_minimum_size = Vector2(w, 0.0)
	_panel.modulate.a = 0.0
	add_child(_panel)
	visible = true
	scale = Vector2.ONE; modulate.a = 1.0
	_fill(sk, cost, fsm, desc)
	for i: int in range(2): await get_tree().process_frame   # the wrapped texts take their width, then their height
	if mine != _serial or not is_inside_tree(): return
	_panel.reset_size()
	var top: float = btn.get_global_rect().position.y
	var n: Node = btn
	while n != null and n.name != &"PlayerDecisionBox": n = n.get_parent()
	if n is Control: top = (n as Control).get_global_rect().position.y
	size = _panel.size
	position = Vector2((vp.x - size.x) * 0.5, maxf(24.0, top - size.y - 24.0)).round()
	_panel.modulate.a = 1.0
	UiMotion.pop_in(self)


func _fill(sk: Dictionary, cost: int, fsm: BattleFSM, desc: String) -> void:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 24)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(hb)
	hb.add_child(_picture(str(sk.get("id", ""))))
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.add_theme_constant_override("separation", 12)
	hb.add_child(vb)
	var head := HBoxContainer.new()
	vb.add_child(head)
	var nm: Label = _text(Loc.up(str(sk.get("name", ""))), 36, UiTokens.GOLD_LIGHT)
	nm.name = "SkillName"
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	UiKit.fit_font(nm, 500.0, 38, 22)
	head.add_child(nm)
	if sk.has("level"): head.add_child(_text(Loc.t("Lv.%d") % int(sk["level"]), 26, UiTokens.TEXT_MUTED))
	vb.add_child(HudChrome.Rule.new())
	var nums := HBoxContainer.new()
	nums.add_theme_constant_override("separation", 18)
	vb.add_child(nums)
	_numbers(nums, sk, cost, fsm)
	for e: Array in SkillFacts.effects(sk):
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 14)
		vb.add_child(row)
		var pics := HBoxContainer.new()
		pics.add_theme_constant_override("separation", 6)
		pics.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(pics)
		for kind: String in e[0] as Array: pics.add_child(_icon(kind, 48.0 if (e[0] as Array).size() < 3 else 40.0))
		var t: RichTextLabel = SkillText.label(str(e[1]), 28, not (e[0] as Array).has("energy"))
		t.add_theme_color_override("default_color", UiTokens.TEXT)
		t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(t)
	if not desc.is_empty():
		vb.add_child(HudChrome.Rule.new())
		vb.add_child(SkillText.label(SkillLevels.text(Loc.t(desc), str(sk.get("id", "")), int(sk.get("level", 1))), 24))


## Damage on this enemy (or what the skill does instead), Break, AP.
func _numbers(row: HBoxContainer, sk: Dictionary, cost: int, fsm: BattleFSM) -> void:
	var est: Dictionary = SkillFacts.estimate(fsm, sk)
	if not est.is_empty():
		var hits: int = int(est["hits"])
		var sub: String = "%d%%" % int(est["percent"]) if int(est["percent"]) > 0 else ""
		if sk.has("hitShare"): sub = _blows(est["each"] as Array) + "  ·  " + sub   # blows of unlike weight, one by one
		elif hits > 1: sub = "%d x %d" % [hits, int(est["per_hit"])] + "  ·  " + sub
		row.add_child(_number("Damage", str(int(est["total"])), sub, Color("ff8a70"), 1.5, "DamageValue"))
	else:
		var main: Array = SkillTreeDetail.main_number(sk, fsm.hero_data.get("mechanicConfig", {}) as Dictionary if fsm != null else {})
		row.add_child(_number(str(main[0]), str(main[1]), "", UiTokens.JADE_LIGHT, 1.5, "MainValue"))
	if int(sk.get("breakDamage", 0)) > 0: row.add_child(_number("Break", str(int(sk["breakDamage"])), "", Color("ffd24a"), 0.8, "BreakValue"))
	var gain: bool = cost == 0 and int(sk.get("apGain", 0)) > 0
	row.add_child(_number("AP", ("+%d" % int(sk["apGain"])) if gain else str(cost), "", UiTokens.ICE_LIGHT, 0.7, "ApValue", EnergyIcon.make()))


func _number(caption: String, value: String, sub: String, col: Color, stretch: float, id: String, icon: Control = null) -> Control:
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.size_flags_stretch_ratio = stretch
	v.add_theme_constant_override("separation", -8)
	v.add_child(_text(Loc.t(caption), 22, UiTokens.TEXT_MUTED))
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 12)
	v.add_child(line)
	var big: Label = _text(value, 58, col)
	big.name = id
	line.add_child(big)
	if icon != null:   # the big digits stand low in their line
		var drop := MarginContainer.new()
		drop.add_theme_constant_override("margin_top", 16)
		drop.add_child(icon)
		line.add_child(drop)
	if not sub.is_empty():
		var s: Label = _text(sub, 23, UiTokens.TEXT_MUTED)
		s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		line.add_child(s)
	return v


func _picture(sid: String) -> Control:
	var p := Panel.new()
	p.custom_minimum_size = Vector2(PIC, PIC)
	p.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	p.add_theme_stylebox_override("panel", StoneFrame.make("card"))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tex: Texture2D = SkillTreeArt.picture(sid, false)
	if tex != null:
		var t: TextureRect = SkillTreeArt.picture_rect(tex)
		t.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
		p.add_child(t)
		p.add_child(SkillTreeArt.over("card"))
	return p


static func _icon(kind: String, px: float) -> TextureRect:
	var t := TextureRect.new()
	t.texture = StatusBook.icon(kind)
	t.texture_filter = UiKit.ICON_FILTER
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.custom_minimum_size = Vector2(px, px)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


func _text(txt: String, fs: int, col: Color) -> Label:
	var l := Label.new()
	l.text = txt
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UiKit.style_label(l, fs, col, 4)
	return l


## [20, 20, 20, 58] as "3 x 20 + 58".
static func _blows(each: Array) -> String:
	var out: PackedStringArray = []
	var i: int = 0
	while i < each.size():
		var n: int = 1
		while i + n < each.size() and int(each[i + n]) == int(each[i]): n += 1
		out.append(str(each[i]) if n == 1 else "%d x %d" % [n, int(each[i])])
		i += n
	return " + ".join(out)
