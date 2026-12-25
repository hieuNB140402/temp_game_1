class_name GearBoard
extends GearSheet
## The board of the HERO screen's dialogs (ItemDialog, StatsDialog; PLAN Task 20.106): it rises from the foot of the screen under the thumb and the hero stays in
## view above it. A tap above it, the X in its last row and the phone's Back close it. On a long phone (`tall`) what stands on it is larger.

const FOOT_H: float = 118.0
const TALL: float = 2100.0

static var _halo: GradientTexture2D

var tall: bool = false


func _build_board() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tall = get_viewport_rect().size.y >= TALL
	_make_dim()
	dim.color.a = 0.72
	dim.gui_input.connect(func(ev: InputEvent) -> void:
		if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed: close())
	var frame := SafeFrame.new()
	frame.pad = Vector4(14.0, 24.0, 14.0, 14.0)
	add_child(frame)
	var low := VBoxContainer.new()   # keeps the board at the foot
	low.mouse_filter = Control.MOUSE_FILTER_IGNORE
	low.alignment = BoxContainer.ALIGNMENT_END
	frame.add_child(low)
	var card := PanelContainer.new()
	card.name = "Card"
	card.mouse_filter = Control.MOUSE_FILTER_STOP
	var face: ChamferBox = HomeChrome.make("plate")
	face.content_margin_left = 32.0; face.content_margin_right = 32.0; face.content_margin_top = 30.0; face.content_margin_bottom = 30.0
	card.add_theme_stylebox_override("panel", face)
	low.add_child(card)
	body = VBoxContainer.new()
	body.add_theme_constant_override("separation", 18)
	card.add_child(body)
	UiMotion.fade_in(self, 0.15)


## The last row: `buttons`, then the X.
func _add_foot(buttons: Array[SlateButton]) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	var close_btn: SlateButton = SlateButton.new().setup("X", "", "danger", 34)
	close_btn.name = "CloseBtn"
	close_btn.pressed.connect(close)
	for b: SlateButton in buttons + [close_btn] as Array[SlateButton]:
		b.custom_minimum_size = Vector2(maxf(b.custom_minimum_size.x, FOOT_H), FOOT_H)
		row.add_child(b)
	body.add_child(row)
	return row


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_inside_tree(): close()   # the phone's Back


## A light in a few flat steps, in the game's pixels.
static func halo(col: Color, px: Vector2) -> TextureRect:
	if _halo == null:
		var g := Gradient.new()
		g.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
		g.offsets = PackedFloat32Array([0.0, 0.62, 0.74, 0.86, 0.97])
		g.colors = PackedColorArray([Color(1, 1, 1, 0.34), Color(1, 1, 1, 0.22), Color(1, 1, 1, 0.13), Color(1, 1, 1, 0.06), Color(1, 1, 1, 0.0)])
		_halo = GradientTexture2D.new()
		_halo.gradient = g
		_halo.width = 92; _halo.height = 64
		_halo.fill = GradientTexture2D.FILL_RADIAL
		_halo.fill_from = Vector2(0.5, 0.5); _halo.fill_to = Vector2(1.0, 0.5)
	var t := TextureRect.new()
	t.texture = _halo
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.modulate = col
	t.custom_minimum_size = px
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t
