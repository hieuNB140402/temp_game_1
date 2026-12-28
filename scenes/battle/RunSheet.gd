class_name RunSheet
extends ColorRect
## A stone sheet to read in the middle of a fight, which waits meanwhile (the tree is paused): the rules of the run (the scroll beside the Perfect bar's "?", RunBook)
## or what the Perfect counter gives (a tap on it). X, a tap outside or Android's back closes it.

const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const W: float = 940.0
const BODY_FS: int = 28

var _card: PanelContainer
var _close: Button
var _list: VBoxContainer
var _scroll: ScrollContainer


static func open_rules(hud: BattleHUD, em: Node) -> void:
	var s: RunSheet = _open(hud, RunBook.title(em))
	if s == null: return
	if not RunBook.aim(em).is_empty(): s._list.add_child(SkillText.label(RunBook.aim(em), BODY_FS))
	if str(em.get("mode")) in ["ABYSS", "SURVIVAL"]: s._list.add_child(SkillText.label("[b]%s[/b]" % ExpeditionOverlay.Builder.format_strip_text(em), BODY_FS))   # the next milestone, the record
	for sec: Dictionary in RunBook.sections(em):
		s._head(str(sec["head"]))
		for r: Dictionary in sec["rows"] as Array: s._row(UiKit.icon(str(r["art"])), str(r["name"]), str(r["desc"]), r["col"] as Color)


static func open_perfect(hud: BattleHUD) -> void:
	var s: RunSheet = _open(hud, "PERFECT CHAIN")
	if s == null: return
	s._list.add_child(SkillText.label(Loc.t("Press PARRY or DODGE at the very last moment for a Perfect: each one adds 1. A plain parry or dodge keeps the count. A hit taken, or a press that misses, sets it back to 0. It goes on from turn to turn and from fight to fight."), BODY_FS))
	s._head("REWARDS")
	var now: int = hud.fsm.mech.chain
	for m: Variant in CombatMech.cfg().get("perfectChain", {}).get("milestones", []) as Array:
		var d: Dictionary = m as Dictionary; var at: int = int(d["at"])
		var name_txt: String = Loc.t("%d in a row") % at + ("  •  " + Loc.t("%d more") % (at - now) if at > now else "")
		if d.has("nextHitDamagePct"): s._row(StatusBook.icon("atk_up"), name_txt, Loc.t("The next hit lands %d%% harder: the first blow of your next skill.") % roundi(float(d["nextHitDamagePct"]) * 100.0), UiTokens.GOLD_LIGHT)
		if d.has("gainAp"): s._row(StatusBook.icon("energy"), name_txt, Loc.t("You gain %d AP at once.") % int(d["gainAp"]), UiTokens.GOLD_LIGHT)
		if d.has("breakDamage"): s._row(StatusBook.icon("break"), name_txt, Loc.t("The enemy takes %d Break damage, then the count starts again.") % int(d["breakDamage"]), UiTokens.GOLD_LIGHT)


static func _open(hud: BattleHUD, title: String) -> RunSheet:
	if hud.get_node_or_null("RunSheet") != null or hud.get_tree().paused: return null
	var s := RunSheet.new()
	s.name = "RunSheet"
	s._build(title)
	hud.add_child(s)
	hud.get_tree().paused = true
	s._fit()
	return s


func close() -> void:
	if is_queued_for_deletion(): return
	get_tree().paused = false
	name = "RunSheetGone"
	queue_free()


func _build(title: String) -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	color = Color(0.02, 0.02, 0.04, 0.78)
	z_index = 40
	_card = PanelContainer.new()
	_card.add_theme_stylebox_override("panel", UiKit.frame_box("panel"))
	_card.modulate.a = 0.0
	add_child(_card)
	var m := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]: m.add_theme_constant_override("margin_" + side, 40)
	_card.add_child(m)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 22)
	m.add_child(vb)
	var t := Label.new()
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(t, "title", UiTokens.GOLD_LIGHT); UiLive.plaque(t)
	ThemeHelper.fit_title(t, title, ExpeditionOverlay.TITLE_W)
	vb.add_child(t)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 20)
	_scroll = StoneScroll.make(_list)
	vb.add_child(_scroll)
	_close = Button.new()   # in the corner of the frame, as on the other boards (_fit places it)
	_close.name = "CloseBtn"
	_close.text = "X"
	_close.focus_mode = Control.FOCUS_NONE
	_close.add_theme_font_size_override("font_size", 34)
	ButtonKit.assign(_close, "danger")
	_close.pressed.connect(close)
	_close.modulate.a = 0.0
	add_child(_close)


func _head(txt: String) -> void:
	var l := Label.new()
	l.text = txt
	UiTokens.style(l, "heading", UiTokens.GOLD)
	_list.add_child(l)


func _row(tex: Texture2D, name_txt: String, desc: String, col: Color) -> void:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 20)
	_list.add_child(hb)
	var ic := TextureRect.new()
	ic.texture = tex; ic.texture_filter = UiKit.ICON_FILTER
	ic.custom_minimum_size = Vector2(72.0, 72.0); ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ic.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	hb.add_child(ic)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 0)
	hb.add_child(v)
	var nm := Label.new()
	nm.text = name_txt
	UiKit.style_label(nm, 32, col, 4)
	v.add_child(nm)
	v.add_child(SkillText.label(desc, BODY_FS))


## As tall as its words, up to two thirds of the screen: past that the list scrolls. The words need two frames to wrap.
func _fit() -> void:
	var vp: Vector2 = get_viewport_rect().size
	var w: float = minf(vp.x - 80.0, W)
	_scroll.custom_minimum_size = Vector2(w - 80.0, 200.0)
	_card.custom_minimum_size.x = w
	for i: int in 3: await get_tree().process_frame
	if not is_inside_tree(): return
	_scroll.custom_minimum_size.y = minf(_list.get_combined_minimum_size().y + 4.0, vp.y * 0.62)
	await get_tree().process_frame
	if not is_inside_tree(): return
	_card.reset_size()
	_card.position = ((vp - _card.size) * 0.5).round()
	_close.size = Vector2(UiTokens.TOUCH, UiTokens.TOUCH)
	_close.position = _card.position + Vector2(_card.size.x - UiTokens.TOUCH - 14.0, 14.0)
	UiTap.view(self); UiMotion.pop_in(_card)
	UiMotion.pop_in(_close)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and (event as InputEventMouseButton).pressed and not _card.get_global_rect().has_point((event as InputEventMouseButton).global_position):
		accept_event(); close()
