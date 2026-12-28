class_name ContractTaunt
extends ColorRect
## The skull of the altar mocks a player who keeps turning the Blood Contract down (expedition.json `taunts`): from the third refusal in a row on, now and then, never twice
## running and never with the line it used last. SIGN goes back to the contracts; the other button, the X, a tap outside and the phone's Back fight on without one.
## What is counted lies in the save (`contractRefusals`), for a stage offers a contract only twice; a signed contract wipes it.

const W: float = 860.0
const PX: float = 4.0
const ROWS: float = 84.0      # the rows of the picture that are lit
const EYES: Array[Vector2] = [Vector2(77.0, 29.0), Vector2(89.0, 29.0)]     # its sockets, in the picture's pixels
const EMBER: Array[Color] = [Color("ffd27a"), Color("ff5a34"), Color("a51d1d")]

static var rng := RandomNumberGenerator.new()

var _card: PanelContainer
var _close: Button
var _eyes: Control
var _go: Callable
var _again: Callable
var _t: float = 0.0
var _beat: int = -1


static func cfg() -> Dictionary: return (_root("DataManager").get("_expedition_raw") as Dictionary).get("taunts", {}) as Dictionary
static func _root(n: String) -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node(n)


static func book() -> Dictionary:
	var d: Dictionary = _root("SaveManager").get("data") as Dictionary
	if not d.get("contractRefusals") is Dictionary: d["contractRefusals"] = {"n": 0, "last": "", "quiet": false}
	return d["contractRefusals"] as Dictionary


static func signed() -> void: book()["n"] = 0; book()["quiet"] = false


## One more refusal: the line it is mocked with, or {} when the skull keeps quiet.
static func refused() -> Dictionary:
	var b: Dictionary = book(); var c: Dictionary = cfg()
	b["n"] = int(b.get("n", 0)) + 1
	if bool(b.get("quiet", false)) or int(b["n"]) < int(c.get("afterRefusals", 3)) or rng.randf() >= float(c.get("chance", 0.0)): b["quiet"] = false; return {}
	var lines: Array = (c.get("lines", []) as Array).filter(func(l: Dictionary) -> bool: return str(l["id"]) != str(b.get("last", "")))
	if lines.is_empty(): return {}
	var line: Dictionary = lines[rng.randi() % lines.size()] as Dictionary
	b["quiet"] = true; b["last"] = str(line["id"])
	return line


static func show_line(hud: CanvasLayer, text: String, go: Callable, again: Callable) -> void:
	var t := ContractTaunt.new()
	t.name = "ContractTaunt"; t._go = go; t._again = again
	t._build(text)
	hud.add_child(t)
	t._fit()


## Fight on without a contract.
func close() -> void: _leave(_go)


func _leave(then: Callable) -> void:
	if is_queued_for_deletion(): return
	name = "ContractTauntGone"
	visible = false; queue_free()
	then.call()


func _build(text: String) -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	color = Color(0.02, 0.02, 0.04, 0.78)
	z_index = 40
	_card = PanelContainer.new()
	_card.name = "Card"
	_card.add_theme_stylebox_override("panel", UiKit.frame_box("panel"))
	_card.modulate.a = 0.0
	add_child(_card)
	var m := MarginContainer.new()
	for side: String in ["left", "right", "top", "bottom"]: m.add_theme_constant_override("margin_" + side, 44)
	_card.add_child(m)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 30)
	m.add_child(vb)
	var frame := Control.new()   # the picture, cut under its lit rows
	frame.custom_minimum_size = Vector2(PickCard.CELL.x, ROWS) * PX
	frame.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	frame.clip_contents = true
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(frame)
	var pic: ModePoster = ModePoster.new().cut(PickCard.SHEET, PickCard.CELL, 4, PickCard.SCENES.find("altar"), ROWS)
	pic.size = frame.custom_minimum_size
	frame.add_child(pic)
	_eyes = Control.new()
	_eyes.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_eyes.draw.connect(_draw_eyes)
	frame.add_child(_eyes)
	var l := Label.new()
	l.name = "Line"
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.y = 128.0
	UiKit.style_label(l, 46, UiTokens.BLOOD_LIGHT.lerp(UiKit.CREAM, 0.72), 6)
	vb.add_child(l)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	vb.add_child(row)
	row.add_child(_button(&"RefuseBtn", "JUST FIGHT", "secondary", close))
	row.add_child(_button(&"SignBtn", "LOOK AGAIN", "primary", func() -> void: _leave(_again)))
	_close = Button.new()
	_close.name = "CloseBtn"
	_close.text = "X"
	_close.focus_mode = Control.FOCUS_NONE
	_close.add_theme_font_size_override("font_size", 34)
	ButtonKit.assign(_close, "danger")
	_close.pressed.connect(close)
	_close.modulate.a = 0.0
	add_child(_close)


func _button(id: StringName, words: String, role: String, act: Callable) -> SlateButton:
	var b: SlateButton = SlateButton.new().setup(words, "", role, 30)
	b.name = id
	b.custom_minimum_size = Vector2(0.0, 116.0)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.size_flags_stretch_ratio = 1.0
	b.pressed.connect(act)
	return b


func _fit() -> void:
	var vp: Vector2 = get_viewport_rect().size
	var w: float = minf(vp.x - 80.0, W)
	_card.custom_minimum_size.x = w
	for id: StringName in [&"RefuseBtn", &"SignBtn"]: UiKit.fit_font((_card.find_child(str(id), true, false) as SlateButton).label, (w - 88.0 - 18.0) * 0.5 - 56.0, 30, 20)
	for i: int in 2: await get_tree().process_frame   # the words need them to wrap
	if not is_inside_tree(): return
	_card.reset_size()
	_card.position = ((vp - _card.size) * 0.5).round()
	_close.size = Vector2(UiTokens.TOUCH, UiTokens.TOUCH)
	_close.position = _card.position + Vector2(_card.size.x - UiTokens.TOUCH - 14.0, 14.0)
	UiTap.view(self); UiMotion.pop_in(_card); UiMotion.pop_in(_close)


## Two embers in its sockets, which it narrows now and then.
func _process(delta: float) -> void:
	_t += delta
	var b: int = int(_t * 8.0)
	if b != _beat: _beat = b; _eyes.queue_redraw()


func _draw_eyes() -> void:
	var shut: bool = _beat % 23 in [17, 18]
	for i: int in 2:
		var at: Vector2 = EYES[i]
		var up: int = 0 if shut else 1 + (_beat * (i + 2) + i) % 3
		_eyes.draw_rect(Rect2(at * PX, Vector2(3.0, 1.0) * PX), EMBER[1] if shut else EMBER[2])
		if shut: continue
		_eyes.draw_rect(Rect2((at + Vector2(0.0, -1.0)) * PX, Vector2(3.0, 1.0) * PX), EMBER[1])
		_eyes.draw_rect(Rect2((at + Vector2(1.0, -1.0)) * PX, Vector2(1.0, 1.0) * PX), EMBER[0])
		_eyes.draw_rect(Rect2((at + Vector2(1.0, -1.0 - float(up))) * PX, Vector2(1.0, float(up)) * PX), EMBER[1] if up < 3 else EMBER[2])


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and (event as InputEventMouseButton).pressed and not _card.get_global_rect().has_point((event as InputEventMouseButton).global_position):
		accept_event(); close()
