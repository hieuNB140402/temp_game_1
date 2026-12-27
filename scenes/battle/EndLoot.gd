class_name EndLoot
extends VBoxContainer
## What a run pays, without words: a tile for each currency with its amount under it, each piece of gear in its rank's frame, each Relic (NEW, or
## the Hell Ember a second one turns into). One row up to five tiles (larger when they are few), two rows above that, or
## one long row of smaller tiles where the screen is short; a tap on a piece or a Relic names it.

const ORDER: Array[String] = ["gold", "upgradeStones", "hellEmber", "gems", "standardKeys", "goldenKeys"]
const TILE: float = 160.0
const BIG: float = 200.0            # three or fewer
const SMALL: float = 124.0
const GAP: float = 30.0
const TIGHT: float = 10.0           # ... between them where the height is short
const UNDER: float = 48.0           # a tile's amount, with the gap over it
const NAME_H: float = 44.0          # the line that names a tapped piece, with its gap

var _name: Label


static func count(pay: Dictionary, items: Array) -> int:
	return items.size() + ORDER.filter(func(k: String) -> bool: return int(pay.get(k, 0)) > 0).size()


## `height`: what the whole of it may take.
static func make(pay: Dictionary, items: Array, width: float, height: float = INF) -> EndLoot:
	var box := EndLoot.new()
	box.name = "Loot"
	box.add_theme_constant_override("separation", 10)
	var n: int = count(pay, items)
	var per: int = n if n <= 5 else ceili(float(n) / 2.0)
	var gap: float = GAP
	var side: float = minf(BIG if n <= 3 else (TILE if n <= 5 else SMALL), (width - GAP * float(per - 1)) / float(per))
	if height < INF:   # as many rows as leave the largest tiles
		gap = TIGHT; side = 0.0
		for rows: int in [1, 2]:
			var across: int = ceili(float(n) / float(rows))
			var tall: float = (height - (0.0 if items.is_empty() else NAME_H) - 10.0 * float(rows - 1)) / float(rows) - UNDER
			var fit: float = floorf(minf(TILE, minf(tall, (width - gap * float(across - 1)) / float(across))))
			if fit > side: side = fit; per = across
	var tiles: Array[Control] = []
	for k: String in ORDER:
		if int(pay.get(k, 0)) > 0: tiles.append(_tile(UiKit.currency_icon(k, _art(side, 0.64)), "+" + UiKit.fmt_short(int(pay[k])), UiKit.CREAM, side, k))
	for it: Variant in items: tiles.append(box._item(it, side))
	var row: HBoxContainer = null
	for i: int in tiles.size():
		if i % per == 0:
			row = HBoxContainer.new()
			row.alignment = BoxContainer.ALIGNMENT_CENTER
			row.add_theme_constant_override("separation", int(gap))
			box.add_child(row)
		row.add_child(tiles[i])
	if not items.is_empty():
		box._name = ArchiveArt.text("", 26, UiKit.GOLD)
		box._name.custom_minimum_size.y = 34.0
		box.add_child(box._name)
	return box


## What a fall costs: a skull, then the amounts in red.
static func lost_row(lost: Dictionary) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.name = "Lost"
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 14)
	row.add_child(UiKit.icon_rect("skull", 56))
	for k: String in ORDER:
		if int(lost.get(k, 0)) <= 0: continue
		var chip: CostChip = CostChip.new().setup(k, int(lost[k]), 30, true)
		chip.value_label.text = "-" + UiKit.fmt_short(int(lost[k]))
		row.add_child(chip)
	return row


## The picture in a tile: a small one gives way to the stone rim.
static func _art(side: float, share: float) -> int:
	var rim: StyleBox = HomeChrome.make("chip")
	return floori(minf(side * share, side - rim.get_minimum_size().x))


static func _tile(icon: Control, under: String, col: Color, side: float, id: String) -> VBoxContainer:
	var vb := VBoxContainer.new()
	vb.name = "Loot_" + id
	vb.add_theme_constant_override("separation", 4)
	var cell := PanelContainer.new()
	cell.custom_minimum_size = Vector2(side, side)
	cell.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
	cell.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(cell)
	var mid := CenterContainer.new()
	cell.add_child(mid)
	mid.add_child(icon)
	var l: Label = ArchiveArt.text(under, 32, col)
	vb.add_child(l)
	UiKit.fit_font(l, side, 32, 20)   # a long amount does not widen a small tile
	for c: Node in vb.find_children("*", "Control", true, false): (c as Control).mouse_filter = Control.MOUSE_FILTER_IGNORE
	return vb


## `it`: a gear template id, or a Relic {"id", "ember": what a second one pays, 0 for a new one}.
func _item(it: Variant, side: float) -> Control:
	if it is Dictionary:
		var id: String = str((it as Dictionary)["id"])
		var d: Dictionary = RelicVault.def(id)
		var ember: int = int((it as Dictionary).get("ember", 0))
		var t: VBoxContainer = _tile(UiKit.icon_rect(str(d.get("icon", id)), _art(side, 0.7)), "NEW", UiKit.GOLD, side, id)
		if ember > 0:   # one more of it: an ember and its number instead of the word
			t.get_child(1).free()
			var row := HBoxContainer.new()
			row.alignment = BoxContainer.ALIGNMENT_CENTER
			row.add_child(UiKit.currency_icon("hellEmber", 34 if side >= SMALL else 26))
			row.add_child(ArchiveArt.text("+%s" % UiKit.fmt_short(ember), 32, UiKit.CREAM))
			t.add_child(row)
		t.mouse_filter = Control.MOUSE_FILTER_STOP
		t.gui_input.connect(func(e: InputEvent) -> void: if e is InputEventMouseButton and (e as InputEventMouseButton).pressed: _tell(str(d.get("name", ""))))
		return t
	var tid: String = str(it)
	var g := GearCell.new()
	g.name = "Loot_" + tid
	g.custom_minimum_size = Vector2(side, side)
	g.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	g.set_item({"instanceId": tid, "templateId": tid, "level": 1})
	g.pressed.connect(func() -> void: _tell(str(GearInfo.template({"templateId": tid}).get("name", ""))))
	return g


func _tell(item_name: String) -> void: _name.text = item_name
