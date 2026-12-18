class_name UnitGhost
extends RefCounted
## Afterimages of a unit (out of UnitActor): copies of the frame on screen left behind it, fading in a quarter second.
## Nothing for a unit drawn as the placeholder polygon (its snapshot has no texture).


static func trail(actor: UnitActor, count: int, interval_sec: float, tint: Color) -> void:
	if actor.get_parent() == null:
		return
	for i: int in range(count):
		if i > 0:
			if not actor.is_inside_tree(): return
			await actor.get_tree().create_timer(interval_sec).timeout
		if not is_instance_valid(actor) or not actor.is_inside_tree(): return
		var snap: Dictionary = actor.frame_snapshot()
		var tex: Texture2D = snap.get("tex") as Texture2D
		if tex == null: return
		var ghost := Sprite2D.new()
		ghost.texture = tex
		ghost.centered = bool(snap.get("centered", true))
		ghost.offset = snap.get("offset", Vector2.ZERO)
		ghost.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		ghost.global_position = snap.get("pos", actor.global_position)
		ghost.scale = actor.visual_root.scale * (snap.get("scale", Vector2.ONE) as Vector2)
		ghost.modulate = tint
		ghost.z_index = actor.z_index - 1
		actor.get_parent().add_child(ghost)
		var tw: Tween = ghost.create_tween()
		tw.tween_property(ghost, "modulate:a", 0.0, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_callback(ghost.queue_free)
