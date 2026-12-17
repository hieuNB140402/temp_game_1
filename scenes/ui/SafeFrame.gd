class_name SafeFrame
extends Container
## Lays its children out in the safe content column (SafeArea.content_rect): clear of the notch and the system bars,
## centred, at most SafeArea.MAX_W wide, plus pad. Give a full-screen layout one of these and put its content inside;
## keep full-bleed backgrounds and dims outside it.

var pad: Vector4 = Vector4.ZERO   # extra margin: left, top, right, bottom (viewport units)


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sa: Node = get_tree().root.get_node_or_null("SafeArea")
	if sa != null:
		sa.connect("changed", queue_sort)


func _notification(what: int) -> void:
	if what == NOTIFICATION_SORT_CHILDREN:
		var r: Rect2 = column_rect()
		for c: Node in get_children():
			if c is Control and (c as Control).visible:
				fit_child_in_rect(c as Control, r)


## The column in this node's own coordinates.
func column_rect() -> Rect2:
	var r := Rect2(Vector2.ZERO, size)
	var sa: Node = get_tree().root.get_node_or_null("SafeArea") if is_inside_tree() else null
	if sa != null:
		r = sa.call("content_rect", get_viewport_rect().size) as Rect2
		r.position -= get_global_rect().position
	return r.grow_individual(-pad.x, -pad.y, -pad.z, -pad.w)
