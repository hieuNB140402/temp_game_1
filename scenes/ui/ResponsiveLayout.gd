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


static func get_safe_insets(node: Node) -> Dictionary:
	var result: Dictionary = {"top": 0.0, "bottom": 0.0, "left": 0.0, "right": 0.0}
	if node == null or not node.is_inside_tree():
		return result
	var vp_size: Vector2 = get_viewport_size(node)
	var win_size: Vector2i = DisplayServer.window_get_size()
	if win_size.x <= 0 or win_size.y <= 0:
		return result
	var safe: Rect2i = DisplayServer.get_display_safe_area()
	if safe.size.x <= 0 or safe.size.y <= 0:
		return result
	var sx: float = vp_size.x / float(win_size.x)
	var sy: float = vp_size.y / float(win_size.y)
	result["left"] = clampf(float(safe.position.x) * sx, 0.0, 120.0)
	result["top"] = clampf(float(safe.position.y) * sy, 0.0, 160.0)
	result["right"] = clampf(float(win_size.x - (safe.position.x + safe.size.x)) * sx, 0.0, 120.0)
	result["bottom"] = clampf(float(win_size.y - (safe.position.y + safe.size.y)) * sy, 0.0, 160.0)
	return result


static func compute_arena_metrics(vp_size: Vector2, safe_top: float = 0.0) -> Dictionary:
	var arena_bottom_y: float = vp_size.y * 0.55
	var ground_y: float = arena_bottom_y - clampf(vp_size.y * 0.052, 68.0, 125.0)
	var half_span: float = minf(vp_size.x * 0.26, 320.0)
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


static func center_modal(card: Control, vp_size: Vector2, width_ratio: float, max_w: float, height_ratio: float, max_h: float) -> void:
	if card == null:
		return
	var w: float = minf(vp_size.x * width_ratio, max_w)
	var h: float = minf(vp_size.y * height_ratio, max_h)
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

	if hero_actor != null:
		hero_actor.call("update_home_position", Vector2(float(m["hero_x"]), ground_y))
	if enemy_actor != null:
		enemy_actor.call("update_home_position", Vector2(float(m["enemy_x"]), ground_y))

	var top_bars: Control = hud.get_node_or_null("TopBars") as Control
	if top_bars != null:
		top_bars.offset_top = safe_top; top_bars.offset_bottom = 260.0 + safe_top
		top_bars.offset_left = safe_left; top_bars.offset_right = -safe_right
	var banner: Control = hud.get_node_or_null("StateBannerBg") as Control
	if banner != null:
		var bw: float = minf(vp.x * 0.78, 820.0)
		banner.offset_left = -bw * 0.5; banner.offset_right = bw * 0.5
		banner.offset_top = 256.0 + safe_top; banner.offset_bottom = 318.0 + safe_top
		banner.pivot_offset = Vector2(bw * 0.5, 31.0)
	var meter: Control = hud.get_node_or_null("StrikeMeter") as Control
	if meter != null:
		var mw: float = minf(vp.x * 0.58, 640.0)
		meter.offset_left = -mw * 0.5; meter.offset_right = mw * 0.5
		meter.offset_top = 330.0 + safe_top; meter.offset_bottom = 350.0 + safe_top
	var stone: Control = hud.get_node_or_null("BottomPanel/StoneInnerFrame") as Control
	if stone != null:
		stone.offset_bottom = -24.0 - safe_bottom
	var decision: Control = hud.get_node_or_null("BottomPanel/PlayerDecisionBox") as Control
	if decision != null:
		decision.offset_bottom = -44.0 - safe_bottom
	center_modal(hud.get_node_or_null("ModalOverlay/ReviveCard") as Control, vp, 0.82, 820.0, 0.36, 680.0)
	center_modal(hud.get_node_or_null("ModalOverlay/VictoryCard") as Control, vp, 0.82, 820.0, 0.42, 760.0)
	center_modal(hud.get_node_or_null("ModalOverlay/DefeatCard") as Control, vp, 0.82, 820.0, 0.38, 700.0)
