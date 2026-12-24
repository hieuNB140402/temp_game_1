class_name StatsDialog
extends GearSheet
## The STATS button's screen: the hero's level and experience, the points his levels gave (HeroLevels) and the stats they go into, with gear and Relics in.
## A tap on + sets a point aside and shows the stat it would make in green; CONFIRM keeps it, closing lets go of it. The gifts of the
## milestone levels are in the ARCHIVE, on the hero's page.

signal changed

const FIXED: Array[Dictionary] = [
	{"key": "critDamage", "label": "CRIT DMG", "kind": "pct"}, {"key": "parryWindowMs", "label": "PARRY", "kind": "ms"}, {"key": "dodgeWindowMs", "label": "DODGE", "kind": "ms"},
]
const STEP_BTN: float = 96.0
const REPEAT_WAIT: float = 0.4   # a held + or - goes on by itself after this long
const REPEAT_EVERY: float = 0.09

var _hero: Dictionary = {}
var _hid: String = ""
var _locked: bool = false
var _adds: Dictionary = {}   # points set aside, not confirmed
var _level_bar: LevelBar
var _points_lbl: Label
var _rows: Dictionary = {}   # stat -> {"val", "note", "minus", "plus"}
var _fixed: Dictionary = {}
var _confirm_btn: SlateButton
var _reset_btn: SlateButton
var _held: int = 0   # grows with every press, so an old repeat stops


func open_for(hero: Dictionary, locked: bool = false) -> void:
	_hero = hero; _hid = str(hero.get("id", "")); _locked = locked
	_build_dialog(Loc.up(str(hero.get("name", ""))), 940.0)
	_level_bar = LevelBar.make(34, 30.0, true)
	body.add_child(_level_bar)
	_points_lbl = ArchiveArt.text("", 36, UiKit.GOLD)
	_points_lbl.name = "PointsLbl"
	body.add_child(_points_lbl)
	for p: Variant in HeroLevels.point_kinds(): body.add_child(_stat_row(p as Dictionary))
	body.add_child(_fixed_row())
	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 16)
	_reset_btn = _button("RESET", "slate", 100)
	_reset_btn.name = "ResetBtn"
	_reset_btn.pressed.connect(_on_reset)
	_confirm_btn = _button("CONFIRM", "play", 100)
	_confirm_btn.name = "ConfirmBtn"
	_confirm_btn.pressed.connect(_on_confirm)
	for b: SlateButton in [_reset_btn, _confirm_btn]: foot.add_child(b)
	foot.visible = not locked
	body.add_child(foot)
	var close_btn: SlateButton = _button("CLOSE", "slate", 96)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	body.add_child(close_btn)
	refresh()


## Icon, name and what a point adds | the value now and the one to come | - points +
func _stat_row(p: Dictionary) -> PanelContainer:
	var stat: String = str(p["stat"])
	var panel := PanelContainer.new()
	var face: ChamferBox = RankStyle.frame(Color("5a5560"))
	face.content_margin_left = 20.0; face.content_margin_right = 14.0; face.content_margin_top = 8.0; face.content_margin_bottom = 8.0
	panel.add_theme_stylebox_override("panel", face)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 14)
	panel.add_child(hb)
	hb.add_child(UiKit.icon_rect(str(p["icon"]), 60))
	var names := VBoxContainer.new()
	names.custom_minimum_size.x = 170.0
	names.alignment = BoxContainer.ALIGNMENT_CENTER
	names.add_theme_constant_override("separation", -4)
	names.add_child(_label(str(p["label"]), 34, UiKit.CREAM))
	names.add_child(_label(Loc.t("+%s a point") % _pct(float(p.get("pct", p.get("add", 0.0)))), 22, Color("a9a2b0")))
	hb.add_child(names)
	var val: Label = _label("", 36, UiKit.GOLD)
	val.name = "Val_%s" % stat
	val.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	val.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hb.add_child(val)
	var next: Label = _label("", 36, Color("7fe08a"))
	next.name = "Next_%s" % stat
	hb.add_child(next)
	var minus: SlateButton = _step_button("-", "Minus_%s" % stat, stat, -1)
	var count: Label = ArchiveArt.text("", 36, UiKit.CREAM)
	count.name = "Points_%s" % stat
	count.custom_minimum_size.x = 60.0
	var plus: SlateButton = _step_button("+", "Plus_%s" % stat, stat, 1)
	for c: Control in [minus, count, plus]:
		c.visible = not _locked
		hb.add_child(c)
	_rows[stat] = {"val": val, "next": next, "count": count, "minus": minus, "plus": plus}
	return panel


func _step_button(sign_txt: String, node_name: String, stat: String, dir: int) -> SlateButton:
	var b: SlateButton = SlateButton.new().setup(sign_txt, "", "slate", 44)
	b.name = node_name
	b.custom_minimum_size = Vector2(STEP_BTN, STEP_BTN)
	b.button_down.connect(func() -> void: _hold(b, stat, dir))
	b.button_up.connect(func() -> void: _held += 1)
	return b


## One step at once; held, it goes on by itself.
func _hold(b: SlateButton, stat: String, dir: int) -> void:
	_held += 1
	var mine: int = _held
	_move(stat, dir)
	await get_tree().create_timer(REPEAT_WAIT).timeout
	while is_instance_valid(b) and mine == _held and not b.disabled:
		_move(stat, dir)
		await get_tree().create_timer(REPEAT_EVERY).timeout


func _left() -> int:
	var n: int = HeroLevels.free_points(_hid)
	for k: String in _adds: n -= int(_adds[k])
	return n


func _move(stat: String, dir: int) -> void:
	var have: int = int(_adds.get(stat, 0))
	if (dir > 0 and _left() <= 0) or (dir < 0 and have <= 0): return
	_adds[stat] = have + dir
	refresh()


func _fixed_row() -> HBoxContainer:
	var hb := HBoxContainer.new()
	for f: Dictionary in FIXED:
		var l: Label = ArchiveArt.text("", 26, Color("c9c2cf"))
		l.name = "Val_%s" % str(f["key"])
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_fixed[str(f["key"])] = l
		hb.add_child(l)
	return hb


## The hero's stats as a fight starts with them: gear, points (`more` = not confirmed yet), Relics.
func _stats(more: Dictionary) -> Dictionary:
	var gear: Array[Dictionary] = []
	for item: Dictionary in GearInfo._n("InventoryManager").call("get_equipped_items", _hid): gear.append({"instance": item, "template": GearInfo.template(item)})
	var fx := RunEffects.new()
	RelicEffects.attach(_hid, fx)   # Cursed Crown
	return CombatFormula.apply_blessing_modifiers(HeroLevels.apply(_hid, CombatFormula.aggregate_hero_stats(_hero, gear), more), fx.mods())


func refresh() -> void:
	var now: Dictionary = _stats({})
	var next: Dictionary = _stats(_adds)
	var placed: Dictionary = HeroLevels.spent(_hid)
	var left: int = _left()
	_level_bar.show_xp(HeroLevels.progress(_hid))
	_points_lbl.text = Loc.t("UNLOCK THE HERO TO RAISE THE LEVEL") if _locked else Loc.t("POINTS LEFT: %d") % left
	_points_lbl.add_theme_color_override("font_color", UiKit.GOLD if left > 0 else Color("a9a2b0"))
	for stat: String in _rows:
		var r: Dictionary = _rows[stat]
		var add: int = int(_adds.get(stat, 0))
		(r["val"] as Label).text = _show(stat, now)
		(r["next"] as Label).text = "> " + _show(stat, next)
		(r["next"] as Label).visible = add > 0
		(r["count"] as Label).text = str(int(placed.get(stat, 0)) + add)
		(r["count"] as Label).add_theme_color_override("font_color", Color("7fe08a") if add > 0 else UiKit.CREAM)
		(r["minus"] as SlateButton).disabled = add <= 0
		(r["plus"] as SlateButton).disabled = left <= 0
	for f: Dictionary in FIXED:
		(_fixed[str(f["key"])] as Label).text = "%s  %s" % [Loc.t(str(f["label"])), GearInfo.fmt(str(f["kind"]), float(next[str(f["key"])]))]
	_confirm_btn.disabled = left == HeroLevels.free_points(_hid)
	var cost: int = HeroLevels.reset_cost(_hid)
	_reset_btn.label.text = Loc.t("RESET (FREE)") if cost == 0 else Loc.t("RESET (%s GOLD)") % UiKit.fmt_int(cost)
	_reset_btn.disabled = not HeroLevels.can_reset(_hid)


func _show(stat: String, stats: Dictionary) -> String:
	return _pct(float(stats[stat])) if stat == "critRate" else GearInfo.fmt("n", float(stats[stat]))


static func _pct(v: float) -> String:
	var t: String = ("%.1f%%" if absf(v * 100.0 - roundf(v * 100.0)) > 0.01 else "%.0f%%") % (v * 100.0)
	return t.replace(".", ",") if Loc.is_vi() else t


func _on_confirm() -> void:
	if not HeroLevels.spend(_hid, _adds): return
	_adds = {}
	refresh()
	changed.emit()


func _on_reset() -> void:
	if not HeroLevels.reset(_hid): return
	_adds = {}
	refresh()
	changed.emit()
