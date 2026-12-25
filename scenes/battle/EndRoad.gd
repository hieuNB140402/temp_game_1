class_name EndRoad
extends HBoxContainer
## The road of the run, for a long phone's spare height: a portrait for every enemy (a skull over the beaten ones, the one who won in his colours), a
## star for a crossroads, a flame for a rest; the last one stands larger.

const H: float = 176.0
const SIDE: float = 128.0


static func fits(em: Node) -> bool:
	var n: int = (em.get("nodes") as Array).size() if em != null and bool(em.get("active_run")) else 0
	return n >= 3 and n <= 7 and str(em.get("mode")) in ["STAGE", "BOSSRUSH"]


static func make(em: Node, won: bool) -> EndRoad:
	var r := EndRoad.new()
	r.name = "Road"
	r.alignment = BoxContainer.ALIGNMENT_CENTER
	r.add_theme_constant_override("separation", 0)
	r.custom_minimum_size.y = H
	var nodes: Array = em.get("nodes") as Array
	var at: int = int(em.get("node_index"))
	for i: int in nodes.size():
		var side: float = H if i == nodes.size() - 1 else minf(SIDE, 760.0 / float(nodes.size()))
		if i > 0:
			var line := ColorRect.new()
			line.color = Color("8a6a38") if i <= at else Color("3a3d44")
			line.custom_minimum_size = Vector2(12.0, 8.0)
			line.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			r.add_child(line)
		r.add_child(_stop(nodes[i] as Dictionary, side, i < at or won, i <= at))
	return r


static func _stop(node: Dictionary, side: float, beaten: bool, met: bool) -> Control:
	var id: String = str(node.get("enemyId", ""))
	var mark: String = ""
	var cell: Control
	if str(node.get("type", "BATTLE")) in ["EVENT", "REST"] or ArchiveBook.unit("MONSTERS", id).is_empty():
		cell = Panel.new()
		cell.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
		mark = "star"
		side *= 0.72
	else:
		cell = ArchiveArt.portrait("MONSTERS", id, str(ArchiveBook.unit("MONSTERS", id).get("rank", "B")) if met else "", met)
		if beaten:
			(cell.get_node("Art") as CanvasItem).self_modulate = Color(0.42, 0.42, 0.48)
			mark = "skull"
	cell.custom_minimum_size = Vector2(side, side)
	cell.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if not mark.is_empty():
		var px: int = roundi(side * 0.56)
		var t: TextureRect = UiKit.icon_rect(mark, px)
		t.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		t.offset_left = -px * 0.5; t.offset_top = -px * 0.5; t.offset_right = px * 0.5; t.offset_bottom = px * 0.5
		t.modulate.a = 1.0 if met else 0.4
		cell.add_child(t)
	return cell
