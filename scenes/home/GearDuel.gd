class_name GearDuel
extends VBoxContainer
## Two pieces of gear face to face (ItemDialog, PLAN Task 20.106): what is worn on the left, the piece on show on the right, and a row for each stat and passive with
## both numbers; the right one is green where it is better and red where it is worse. With `solo` the piece stands alone (it is the one worn).

const ICONS: Dictionary = {
	"attack": "sword", "ATK_PERCENT": "sword", "maxHp": "heart", "HP_PERCENT": "heart", "defense": "shield", "DEF_PERCENT": "shield",
	"critRate": "star", "CRIT_RATE_BONUS": "star", "critDamage": "swords", "CRIT_DAMAGE_BONUS": "swords", "BREAK_DAMAGE_BONUS": "st_break",
	"PARRY_WINDOW_BONUS_MS": "st_parry_up", "DODGE_WINDOW_BONUS_MS": "rl_phantom_feather", "START_AP_BONUS": "energy",
}
const CELL: Vector2 = Vector2(210.0, 270.0)    # a piece, and on a long phone
const ROW_H: Vector2 = Vector2(70.0, 88.0)
const NAME_W: float = 450.0
const ROW_GAP: int = 8


var _side: float = CELL.x
var _row_h: float = ROW_H.x


func setup(item: Dictionary, other: Dictionary, solo: bool, tall: bool) -> GearDuel:
	_side = CELL.y if tall else CELL.x
	_row_h = ROW_H.y if tall else ROW_H.x
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation", ROW_GAP)
	var heads := HBoxContainer.new()
	heads.name = "Heads"
	heads.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(heads)
	if not solo:
		heads.add_child(_head(other, GearInfo.slot_of(item), false, true))
		var clash: TextureRect = UiKit.icon_rect("swords", 88)
		clash.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		heads.add_child(clash)
	heads.add_child(_head(item, GearInfo.slot_of(item), true, solo))
	for p: Dictionary in pairs(item, other): add_child(_row(p, solo))
	return self


## Every stat of the two pieces, then every passive: {row, mine, theirs}; a piece without it has 0.
static func pairs(item: Dictionary, other: Dictionary) -> Array[Dictionary]:
	var all: Array[Dictionary] = []
	var at: Dictionary = {}
	for r: Dictionary in GearInfo.rows(item):
		at[str(r["id"])] = all.size()
		all.append({"row": r, "mine": float(r["value"]), "theirs": 0.0})
	if not other.is_empty():
		for r: Dictionary in GearInfo.rows(other):
			if at.has(str(r["id"])): all[int(at[str(r["id"])])]["theirs"] = float(r["value"])
			else: all.append({"row": r, "mine": 0.0, "theirs": float(r["value"])})
	var out: Array[Dictionary] = []
	for passive: bool in [false, true]:
		for p: Dictionary in all:
			if bool((p["row"] as Dictionary)["passive"]) == passive: out.append(p)
	return out


## A piece and its name in the colour of its rank; a free slot shows its silhouette.
func _head(item: Dictionary, slot: String, shown: bool, worn: bool) -> VBoxContainer:
	var vb := VBoxContainer.new()
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.add_theme_constant_override("separation", 2)
	var room := CenterContainer.new()
	room.mouse_filter = Control.MOUSE_FILTER_IGNORE
	room.custom_minimum_size = Vector2(0.0, _side + 46.0)   # the light needs it; both pieces stand level
	vb.add_child(room)
	var cell := GearCell.new()
	cell.name = "ItemPic" if shown else "WornPic"
	cell.custom_minimum_size = Vector2(_side, _side)
	cell.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if item.is_empty(): cell.set_empty(slot)
	else: cell.set_item(item, worn)
	cell.set_selected(shown)
	var col: Color = GearInfo.RANK_COL.get(GearInfo.rank(item), UiKit.CREAM) as Color if not item.is_empty() else UiTokens.TEXT_DIM
	if shown: room.add_child(GearBoard.halo(col, Vector2(368.0, 256.0) if _side < CELL.y else Vector2(460.0, 320.0)))
	room.add_child(cell)
	var l: Label = ArchiveArt.text(Loc.up(GearInfo.item_name(item)) if not item.is_empty() else "", 42, col)
	UiTokens.style(l, "title", col)
	l.name = "PieceName"
	l.custom_minimum_size = Vector2(0.0, 62.0)
	UiKit.fit_font(l, NAME_W, 44, 28)
	vb.add_child(l)
	return vb


func _row(p: Dictionary, solo: bool) -> PanelContainer:
	var r: Dictionary = p["row"] as Dictionary
	var kind: String = str(r["kind"])
	var mine: float = float(p["mine"])
	var theirs: float = float(p["theirs"])
	var d: float = mine - theirs
	var plate := PanelContainer.new()
	plate.name = "Row_%s" % str(r["id"])
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
	plate.custom_minimum_size = Vector2(0.0, _row_h)
	var line := Control.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.add_child(line)
	var what := HBoxContainer.new()
	what.mouse_filter = Control.MOUSE_FILTER_IGNORE
	what.add_theme_constant_override("separation", 12)
	what.add_child(_icon(str(ICONS.get(str(r["id"]), "star"))))
	what.add_child(ArchiveArt.text(str(r["label"]), 28, UiKit.CREAM, false))
	_at(line, what, 0.04 if solo else 0.37, 0.7)
	if solo:
		_at(line, _number(_shown(r, mine), 40, UiKit.GOLD), 0.66, 0.98)
		return plate
	_at(line, _number(_shown(r, theirs), 36, UiTokens.TEXT_MUTED), 0.03, 0.31)
	var col: Color = UiKit.CREAM
	var step: String = GearInfo.delta_text(kind, d)
	if not step.is_empty(): col = UiTokens.JADE_LIGHT if d > 0.0 else UiTokens.BLOOD_LIGHT.lightened(0.15)
	var now: Label = _number(_shown(r, mine), 40, col)
	now.name = "Mine"
	_at(line, now, 0.66, 0.86)
	if mine != 0.0 and theirs != 0.0:
		var diff: Label = _number(step, 26, col)
		diff.name = "Delta"
		_at(line, diff, 0.84, 1.0)
	return plate


func _shown(r: Dictionary, v: float) -> String:
	return "-" if v == 0.0 else ("+" if bool(r["passive"]) else "") + GearInfo.fmt(str(r["kind"]), v)


func _number(txt: String, px: int, col: Color) -> Label:
	return ArchiveArt.text(txt, px, col)


func _icon(id: String) -> Control:
	var t: TextureRect
	if id == "energy":
		t = EnergyIcon.make("orb")
		t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	else: t = UiKit.icon_rect(id, 48)
	t.custom_minimum_size = Vector2(48.0, 48.0)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return t


func _at(line: Control, c: Control, from: float, to: float) -> void:
	line.add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.anchor_left = from; c.anchor_right = to
	c.offset_left = 0.0; c.offset_right = 0.0
