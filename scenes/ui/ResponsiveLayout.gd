class_name ResponsiveLayout
extends RefCounted
## Portrait-only device-adaptive viewport, safe-area, and arena metric helpers.


static func get_viewport_size(node: Node) -> Vector2:
	if node != null and node.is_inside_tree():
		var vp: Viewport = node.get_viewport()
		if vp != null:
			var sz: Vector2 = vp.get_visible_rect().size
			if sz.x > 0.0 and sz.y > 0.0:
				return sz
	return Vector2(1080.0, 1920.0)


## The safe-area insets in viewport units, from the SafeArea autoload (window-relative, re-read on resume).
static func get_safe_insets(node: Node) -> Dictionary:
	var zero: Dictionary = {"top": 0.0, "bottom": 0.0, "left": 0.0, "right": 0.0}
	if node == null or not node.is_inside_tree():
		return zero
	var sa: Node = node.get_tree().root.get_node_or_null("SafeArea")
	return (sa.get("insets") as Dictionary).duplicate() if sa != null else zero


## What a full-screen layout leaves on each side: the safe insets top and bottom, and left / right so the content
## stays in the centred column of at most SafeArea.MAX_W (see SafeArea.content_rect).
static func get_column_margins(node: Node) -> Dictionary:
	var vp: Vector2 = get_viewport_size(node)
	var sa: Node = node.get_tree().root.get_node_or_null("SafeArea") if node != null and node.is_inside_tree() else null
	if sa == null:
		var side: float = maxf(0.0, (vp.x - 1080.0) * 0.5)
		return {"left": side, "top": 0.0, "right": side, "bottom": 0.0}
	return sa.call("margins", vp) as Dictionary


## Re-run layout when the safe area changes (resume from background, rotation, a simulated notch in tests).
static func on_safe_area_changed(node: Node, callback: Callable) -> void:
	var sa: Node = node.get_tree().root.get_node_or_null("SafeArea") if node.is_inside_tree() else null
	if sa != null and not sa.is_connected("changed", callback):
		sa.connect("changed", callback)


static func compute_arena_metrics(vp_size: Vector2, safe_top: float = 0.0) -> Dictionary:
	var arena_bottom_y: float = vp_size.y * 0.55
	var ground_y: float = arena_bottom_y - clampf(vp_size.y * 0.052, 68.0, 125.0)
	var half_span: float = minf(vp_size.x * 0.26, 280.8)   # the same distance between the fighters on every screen, a phone's
	var center_x: float = vp_size.x * 0.5
	var brazier_offset: float = minf(vp_size.x * 0.445, 520.0)
	var brazier_y: float = arena_bottom_y - clampf(vp_size.y * 0.072, 95.0, 160.0)
	return {
		"vp": vp_size,
		"arena_bottom_y": arena_bottom_y,
		"ground_y": ground_y,
		"center_x": center_x,
		"hero_x": center_x - half_span,
		"enemy_x": center_x + half_span,
		"brazier_left_x": center_x - brazier_offset,
		"brazier_right_x": center_x + brazier_offset,
		"brazier_y": brazier_y,
		"hud_top": 24.0 + safe_top,
	}


## Centres a modal card. With fit, its height is its content's (it grows both ways from the centre), so short
## content leaves no empty band; height_ratio / max_h then only apply when it is not a Container.
static func center_modal(card: Control, vp_size: Vector2, width_ratio: float, max_w: float, height_ratio: float, max_h: float,
		fit: bool = false) -> void:
	if card == null:
		return
	var w: float = minf(vp_size.x * width_ratio, max_w)
	var h: float = 0.0 if fit and card is Container else minf(vp_size.y * height_ratio, max_h)
	card.grow_horizontal = Control.GROW_DIRECTION_BOTH
	card.grow_vertical = Control.GROW_DIRECTION_BOTH
	card.anchor_left = 0.5
	card.anchor_top = 0.5
	card.anchor_right = 0.5
	card.anchor_bottom = 0.5
	card.offset_left = -w * 0.5
	card.offset_top = -h * 0.5
	card.offset_right = w * 0.5
	card.offset_bottom = h * 0.5


static func apply_battle_scene_layout(scene_root: Node, hud: CanvasLayer, hero_actor: Node2D, enemy_actor: Node2D) -> void:
	var vp: Vector2 = get_viewport_size(hud)
	var insets: Dictionary = get_safe_insets(hud)
	var safe_top: float = float(insets["top"])
	var safe_bottom: float = float(insets["bottom"])
	var safe_left: float = float(insets["left"])
	var safe_right: float = float(insets["right"])
	var m: Dictionary = compute_arena_metrics(vp, safe_top)
	var arena_bottom: float = float(m["arena_bottom_y"])
	var ground_y: float = float(m["ground_y"])

	if scene_root != null:
		var bg: Control = scene_root.get_node_or_null("Background") as Control
		if bg != null:
			bg.position = Vector2(-40.0, -40.0); bg.size = vp + Vector2(80.0, 80.0)
		var backdrop: Control = scene_root.get_node_or_null("ArenaBackdrop") as Control
		if backdrop != null:
			backdrop.position = Vector2(-40.0, -40.0); backdrop.size = Vector2(vp.x + 80.0, arena_bottom + 40.0)
		var bg_tex: Control = scene_root.get_node_or_null("BgTexture") as Control
		if bg_tex != null:
			bg_tex.position = Vector2(-40.0, -40.0); bg_tex.size = vp + Vector2(80.0, 80.0)
		var floor_poly: Polygon2D = scene_root.get_node_or_null("ArenaFloor") as Polygon2D
		if floor_poly != null:
			floor_poly.polygon = PackedVector2Array([Vector2(0.0, ground_y - 100.0), Vector2(vp.x, ground_y - 100.0), Vector2(vp.x, arena_bottom), Vector2(0.0, arena_bottom)])
		var cam: Camera2D = scene_root.get_node_or_null("Camera2D") as Camera2D
		if cam != null:
			cam.position = vp * 0.5
			cam.set_meta(&"home", vp * 0.5)   # where camera effects (the clash zoom punch) must bring it back

	if hero_actor != null:
		hero_actor.call("update_home_position", Vector2(float(m["hero_x"]), ground_y))
	if enemy_actor != null:
		enemy_actor.call("update_home_position", Vector2(float(m["enemy_x"]), ground_y))

	HudLayout.apply(hud, vp, insets)   # cards, pause button, banner and the bottom panel, symmetric about the centre line
	for card: String in ["ReviveCard", "VictoryCard", "DefeatCard"]:
		center_modal(hud.get_node_or_null("ModalOverlay/" + card) as Control, vp, 0.82, 820.0, 0.0, 0.0, true)
