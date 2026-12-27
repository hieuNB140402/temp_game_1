class_name StatsDialog
extends GearBoard
## The STATS button's board (GearBoard, PLAN Task 20.106): the hero's level and experience, the points his levels gave (HeroLevels) and the stats they go into, with gear and Relics in.
## Each stat is a row with a mark for every point in it (PipRail). A tap on + sets a point aside and shows the stat it would make in green; CONFIRM keeps it, closing lets go of it. The gifts of the
## milestone levels are in the ARCHIVE, on the hero's page.

signal changed

const FIXED: Array[Dictionary] = [
	{"key": "critDamage", "icon": "swords", "label": "CRIT DMG", "kind": "pct"}, {"key": "parryWindowMs", "icon": "st_parry_up", "label": "PARRY", "kind": "ms"},
	{"key": "dodgeWindowMs", "icon": "rl_phantom_feather", "label": "DODGE", "kind": "ms"},
]
const STEP_BTN: float = 96.0
const ROW_H: Vector2 = Vector2(158.0, 186.0)   # a stat, and on a long phone
const GREEN: Color = UiTokens.JADE_LIGHT
const REPEAT_WAIT: float = 0.4   # a held + or - goes on by itself after this long
const REPEAT_EVERY: float = 0.09

var _hero: Dictionary = {}
var _hid: String = ""
var _locked: bool = false
var _adds: Dictionary = {}   # points set aside, not confirmed
var _level_bar: LevelBar
var _points_lbl: Label
var _points_glow: TextureRect
var _rows: Dictionary = {}   # stat -> {"val", "next", "count", "rail", "minus", "plus"}
var _fixed: Dictionary = {}
var _confirm_btn: SlateButton
var _reset_btn: SlateButton
var _reset_cost: CostChip
var _held: int = 0   # grows with every press, so an old repeat stops


func open_for(hero: Dictionary, locked: bool = false) -> void:
	_hero = hero; _hid = str(hero.get("id", "")); _locked = locked
	_build_board()
	body.add_child(_head(Loc.up(str(hero.get("name", "")))))
	for p: Variant in HeroLevels.point_kinds(): body.add_child(_stat_row(p as Dictionary))
	body.add_child(_fixed_row())
	_confirm_btn = SlateButton.new().setup("CONFIRM", "", "play", 38)
	_confirm_btn.name = "ConfirmBtn"
	_confirm_btn.pressed.connect(_on_confirm)
	_reset_btn = SlateButton.new().setup("RESET", "", "slate", 30)
	_reset_btn.name = "ResetBtn"
	_reset_btn.pressed.connect(_on_reset)
	_reset_cost = CostChip.new().setup("gold", 0, 24).as_price()
	_reset_btn.label.get_parent().add_child(_reset_cost)
	var foot: HBoxContainer = _add_foot([_confirm_btn, _reset_btn] as Array[SlateButton])
	if locked: foot.alignment = BoxContainer.ALIGNMENT_END
	for b: SlateButton in [_confirm_btn, _reset_btn]:
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.visible = not locked
	_confirm_btn.size_flags_stretch_ratio = 1.25
	refresh()


## Name and level bar on the left; on the right the points left, large on their light.
func _head(hero_name: String) -> HBoxContainer:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 20)
	var who := VBoxContainer.new()
	who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	who.alignment = BoxContainer.ALIGNMENT_CENTER
	who.add_theme_constant_override("separation", 8)
	hb.add_child(who)
	var name_lbl: Label = ArchiveArt.text(hero_name, 48, UiTokens.GOLD_LIGHT, false)
	UiTokens.style(name_lbl, "title", UiTokens.GOLD_LIGHT)
	UiKit.fit_font(name_lbl, 640.0, 48, 32)
	who.add_child(name_lbl)
	_level_bar = LevelBar.make(30, 28.0, true)
	who.add_child(_level_bar)
	if _locked:
		who.add_child(ArchiveArt.text("UNLOCK THE HERO TO RAISE THE LEVEL", 28, UiTokens.TEXT_MUTED, false))
	var points := Control.new()
	points.custom_minimum_size = Vector2(236.0, 150.0)
	points.visible = not _locked
	hb.add_child(points)
	_points_glow = GearBoard.halo(UiKit.EMBER, Vector2.ZERO)
	points.add_child(_points_glow)
	_points_glow.position = Vector2(14.0, -4.0); _points_glow.size = Vector2(208.0, 144.0)
	_points_glow.self_modulate.a = 0.6
	_points_lbl = ArchiveArt.text("", 84, UiKit.GOLD)
	UiTokens.style(_points_lbl, "title", UiKit.GOLD)
	_points_lbl.add_theme_font_size_override("font_size", 92)
	_points_lbl.name = "PointsLbl"
	points.add_child(_points_lbl)
	_points_lbl.position = Vector2(0.0, -4.0); _points_lbl.size = Vector2(236.0, 104.0)
	var word: Label = ArchiveArt.text("POINTS", 26, UiKit.CREAM)
	points.add_child(word)
	word.position = Vector2(0.0, 108.0); word.size = Vector2(236.0, 38.0)
	return hb


## Icon, name, the value now and the one to come, over the rail of points; at the right - points +
func _stat_row(p: Dictionary) -> PanelContainer:
	var stat: String = str(p["stat"])
	var panel := PanelContainer.new()
	var face: ChamferBox = HomeChrome.make("chip")
	face.content_margin_left = 28.0; face.content_margin_right = 22.0; face.content_margin_top = 12.0; face.content_margin_bottom = 12.0
	panel.add_theme_stylebox_override("panel", face)
	panel.custom_minimum_size = Vector2(0.0, 112.0 if _locked else (ROW_H.y if tall else ROW_H.x))
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 12)
	panel.add_child(hb)
	var left := VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.alignment = BoxContainer.ALIGNMENT_CENTER
	left.add_theme_constant_override("separation", 14 if tall else 8)
	hb.add_child(left)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 14)
	left.add_child(line)
	line.add_child(UiKit.icon_rect(str(p["icon"]), 64))
	var title: Label = _label(str(p["label"]), 34, UiKit.CREAM)
	title.custom_minimum_size.x = 100.0
	line.add_child(title)
	var val: Label = _label("", 46, UiKit.GOLD)
	val.name = "Val_%s" % stat
	val.custom_minimum_size.x = 150.0
	line.add_child(val)
	var next: Label = _label("", 42, GREEN)
	next.name = "Next_%s" % stat
	line.add_child(next)
	var under := HBoxContainer.new()
	under.add_theme_constant_override("separation", 14)
	under.visible = not _locked
	left.add_child(under)
	var rail := PipRail.new(HeroLevels.max_level() - 1)
	rail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rail.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	under.add_child(rail)
	var each: Label = _label("+" + _pct(float(p.get("pct", p.get("add", 0.0)))), 24, UiTokens.TEXT_MUTED)   # what a point adds
	each.custom_minimum_size.x = 82.0
	under.add_child(each)
	var minus: SlateButton = _step_button("-", "Minus_%s" % stat, stat, -1)
	var count: Label = ArchiveArt.text("", 38, UiKit.CREAM)
	count.name = "Points_%s" % stat
	count.custom_minimum_size.x = 58.0
	var plus: SlateButton = _step_button("+", "Plus_%s" % stat, stat, 1)
	for c: Control in [minus, count, plus]:
		c.visible = not _locked
		c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		hb.add_child(c)
	_rows[stat] = {"val": val, "next": next, "count": count, "rail": rail, "minus": minus, "plus": plus}
	return panel


func _step_button(sign_txt: String, node_name: String, stat: String, dir: int) -> SlateButton:
	var b: SlateButton = SlateButton.new().setup(sign_txt, "", "gold" if dir > 0 else "slate", 44)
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


## What points cannot raise: icon, name and value, three side by side.
func _fixed_row() -> HBoxContainer:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 14)
	var words: String = ""
	for f: Dictionary in FIXED: words += tr(str(f["label"]))
	var px: int = UiKit.near_px(UiTokens.bold_font(), words, 300.0, 24, 16)   # one size for all three: long German words
	for f: Dictionary in FIXED:
		var chip := PanelContainer.new()
		chip.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
		chip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		chip.custom_minimum_size = Vector2(0.0, 92.0 if tall else 78.0)
		hb.add_child(chip)
		var line := HBoxContainer.new()
		line.alignment = BoxContainer.ALIGNMENT_CENTER
		line.add_theme_constant_override("separation", 10)
		chip.add_child(line)
		line.add_child(UiKit.icon_rect(str(f["icon"]), 48))
		line.add_child(_label(str(f["label"]), px, UiTokens.TEXT_MUTED))
		var l: Label = _label("", 32, UiKit.CREAM)
		l.name = "Val_%s" % str(f["key"])
		_fixed[str(f["key"])] = l
		line.add_child(l)
	return hb


## The hero's stats as a fight starts with them: gear, points (`more` = not confirmed yet), Relics.
func _stats(more: Dictionary) -> Dictionary:
	var gear: Array[Dictionary] = []
	for item: Dictionary in GearInfo._n("InventoryManager").call("get_equipped_items"): gear.append({"instance": item, "template": GearInfo.template(item)})
	var fx := RunEffects.new()
	RelicEffects.attach(fx)   # Cursed Crown
	return CombatFormula.apply_blessing_modifiers(HeroLevels.apply(_hid, CombatFormula.aggregate_hero_stats(_hero, gear), more), fx.mods())


func refresh() -> void:
	var now: Dictionary = _stats({})
	var next: Dictionary = _stats(_adds)
	var placed: Dictionary = HeroLevels.spent(_hid)
	var left: int = _left()
	_level_bar.show_xp(HeroLevels.progress(_hid))
	_points_lbl.text = str(left)
	_points_lbl.add_theme_color_override("font_color", UiKit.GOLD if left > 0 else UiTokens.TEXT_DIM)
	_points_glow.visible = left > 0
	for stat: String in _rows:
		var r: Dictionary = _rows[stat]
		var add: int = int(_adds.get(stat, 0))
		(r["val"] as Label).text = _show(stat, now)
		(r["next"] as Label).text = "> " + _show(stat, next)
		(r["next"] as Label).visible = add > 0
		(r["count"] as Label).text = str(int(placed.get(stat, 0)) + add)
		(r["count"] as Label).add_theme_color_override("font_color", GREEN if add > 0 else UiKit.CREAM)
		(r["rail"] as PipRail).show_points(int(placed.get(stat, 0)), add)
		(r["minus"] as SlateButton).disabled = add <= 0
		(r["plus"] as SlateButton).disabled = left <= 0
	for f: Dictionary in FIXED:
		(_fixed[str(f["key"])] as Label).text = GearInfo.fmt(str(f["kind"]), float(next[str(f["key"])]))
	_confirm_btn.disabled = left == HeroLevels.free_points(_hid)
	var cost: int = HeroLevels.reset_cost(_hid)
	_reset_cost.visible = cost > 0
	_reset_cost.set_amount(cost)
	_reset_btn.disabled = not HeroLevels.can_reset(_hid)
	ButtonKit.sync_lock_dim(_reset_btn)


func _show(stat: String, stats: Dictionary) -> String:
	return _pct(float(stats[stat])) if stat == "critRate" else GearInfo.fmt("n", float(stats[stat]))


static func _pct(v: float) -> String:
	var t: String = ("%.1f%%" if absf(v * 100.0 - roundf(v * 100.0)) > 0.01 else "%.0f%%") % (v * 100.0)
	return t.replace(".", ",") if Loc.comma_decimal() else t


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
