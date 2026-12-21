extends RefCounted
## Layout checks for one screen state, used by tests/test_layout.gd. Every visible control under `scope` is checked:
##   outside_safe : a button, slider or scroll area reaches into the notch / system bars (or off screen)
##   small_target : a button smaller than MIN_TOUCH on its short side
##   overflow     : a label or button sticks out of the card (PanelContainer) it sits in
##   clipped      : a single-line label whose text is wider than the label (cut or trimmed)
##   overlap      : two buttons cover each other
## Parts of a ScrollContainer scrolled out of view are skipped; what shows is clipped to the scroll area first.

const MIN_TOUCH: float = 96.0
const TOL: float = 2.0


static func run(scope: Node, safe: Rect2, where: String) -> PackedStringArray:
	var out: PackedStringArray = []
	var buttons: Array[Control] = []
	var rects: Array[Rect2] = []
	for n: Node in [scope] + scope.find_children("*", "Control", true, false):
		var c: Control = n as Control
		if c == null or not c.is_visible_in_tree() or c.size.x < 1.0 or c.size.y < 1.0:
			continue
		var r: Rect2 = _visible_rect(c)
		if r.size.x < 1.0 or r.size.y < 1.0:
			continue
		var interactive: bool = c is BaseButton or c is Slider or c is ScrollContainer
		if interactive and not safe.grow(TOL).encloses(r):
			out.append("%s outside_safe %s %s (safe %s)" % [where, _path(scope, c), _r(r), _r(safe)])
		if c is BaseButton and not c.is_in_group(&"layout_small_ok"):
			buttons.append(c)
			rects.append(r)
			if minf(c.size.x, c.size.y) < MIN_TOUCH - TOL:
				out.append("%s small_target %s %s" % [where, _path(scope, c), _r(r)])
		if c is Label or c is Button:
			var card: Control = _card_of(c)
			if card != null and not card.get_global_rect().grow(TOL).encloses(c.get_global_rect()):
				out.append("%s overflow %s %s in %s" % [where, _path(scope, c), _r(c.get_global_rect()), _r(card.get_global_rect())])
		if c is Label:
			var why: String = _label_clipped(c as Label)
			if not why.is_empty():
				out.append("%s clipped %s %s" % [where, _path(scope, c), why])
	for i: int in buttons.size():
		for j: int in range(i + 1, buttons.size()):
			if buttons[i].is_ancestor_of(buttons[j]) or buttons[j].is_ancestor_of(buttons[i]):
				continue
			var x: Rect2 = rects[i].intersection(rects[j])
			if x.size.x > TOL and x.size.y > TOL:
				out.append("%s overlap %s / %s" % [where, _path(scope, buttons[i]), _path(scope, buttons[j])])
	return out


## The part of the control that can show: clipped to every ScrollContainer it sits in.
static func _visible_rect(c: Control) -> Rect2:
	var r: Rect2 = c.get_global_rect()
	var p: Node = c.get_parent()
	while p != null:
		if p is ScrollContainer:
			r = r.intersection((p as Control).get_global_rect())
		p = p.get_parent()
	return r


## The nearest card around a control, if the control is laid out by containers up to it (absolutely placed
## controls may sit anywhere).
static func _card_of(c: Control) -> Control:
	var p: Node = c.get_parent()
	while p is Container:
		if p is ScrollContainer:
			return null
		if p is PanelContainer:
			return p as Control
		p = p.get_parent()
	return null


static func _label_clipped(l: Label) -> String:
	if l.text.is_empty() or l.autowrap_mode != TextServer.AUTOWRAP_OFF:
		return ""
	var font: Font = l.get_theme_font(&"font")
	var fs: int = l.get_theme_font_size(&"font_size")
	var shown: String = l.atr(l.text)   # what the label draws: a plain English key is translated by the engine in Vietnamese
	var widest: float = 0.0
	for line: String in shown.split("\n"):
		widest = maxf(widest, font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x)
	var room: float = l.size.x
	var sb: StyleBox = l.get_theme_stylebox(&"normal")
	if sb != null:
		room -= sb.get_margin(SIDE_LEFT) + sb.get_margin(SIDE_RIGHT)
	if widest > room + TOL:
		return "text %.0f wide in %.0f: \"%s\"" % [widest, room, shown.left(40)]
	return ""


static func _path(scope: Node, c: Node) -> String:
	return str(scope.get_path_to(c)) if scope != c else str(c.name)


static func _r(r: Rect2) -> String:
	return "(%.0f,%.0f %.0fx%.0f)" % [r.position.x, r.position.y, r.size.x, r.size.y]
