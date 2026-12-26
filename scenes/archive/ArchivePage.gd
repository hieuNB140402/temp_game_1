class_name ArchivePage
extends GearSheet
## The shell of the ARCHIVE's inner pages: the wall of the archive, dimmed, BACK level with the title (TabHeader.with_back) and under it `body`, a column
## that fills the rest of the screen; a page puts its scroll or its own layout there. BACK and the phone's Back close the page that lies on top.

const WALL: String = "res://assets/sprites/backgrounds/bg_home.png"
const SHADE: Color = Color(0.34, 0.34, 0.4)
const SIDE: float = 28.0


func _build_page(title: String, backdrop: String = "", shade: Color = SHADE) -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var wall := TextureRect.new()
	wall.name = "Backdrop"
	wall.texture = load(WALL if backdrop.is_empty() else backdrop) as Texture2D
	wall.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	wall.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wall.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	wall.modulate = shade
	wall.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wall.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(wall)
	var frame := SafeFrame.new()   # clear of the notch and the bars, centred, at most 1080 wide
	frame.pad = Vector4(SIDE, 24.0, SIDE, 16.0)
	add_child(frame)
	body = VBoxContainer.new()
	body.name = "Page"
	body.add_theme_constant_override("separation", 14)
	frame.add_child(body)
	var head: Control = TabHeader.with_back(title, close)
	title_lbl = head.find_children("*", "Label", true, false)[0] as Label
	body.add_child(head)
	UiMotion.fade_in(self, 0.15)


## No page of the ARCHIVE lies over this one.
func _is_top() -> bool:
	return get_children().all(func(c: Node) -> bool: return not (c is GearSheet or c is Ending) or c.is_queued_for_deletion())


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and is_inside_tree() and not is_queued_for_deletion() and _is_top(): close()
