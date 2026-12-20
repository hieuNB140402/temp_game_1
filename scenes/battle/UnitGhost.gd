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


const CRISP_CODE: String = """shader_type canvas_item;
uniform vec4 body : source_color;
uniform vec4 rim : source_color;
uniform float grid = 1.0;
void fragment() {
	vec2 d = TEXTURE_PIXEL_SIZE * grid;
	float a = step(0.5, texture(TEXTURE, UV).a);
	float n = step(0.5, texture(TEXTURE, UV + vec2(d.x, 0.0)).a) * step(0.5, texture(TEXTURE, UV - vec2(d.x, 0.0)).a)
		* step(0.5, texture(TEXTURE, UV + vec2(0.0, d.y)).a) * step(0.5, texture(TEXTURE, UV - vec2(0.0, d.y)).a);
	COLOR = mix(rim, body, n) * vec4(1.0, 1.0, 1.0, a);
}"""
static var _crisp: Shader = null


## A pixel afterimage at global x: his silhouette in one flat colour with a one-art-pixel bright rim (binary alpha), fading in steps.
## SkillMotion's dash trail (DashTrail) for the pixel rigs; `snap` is actor.frame_snapshot(), shared by the ghosts dropped in one frame.
static func crisp(actor: UnitActor, snap: Dictionary, x: float, body: Color, rim: Color, grid: float, life: float, behind: Node = null) -> void:
	var tex: Texture2D = snap.get("tex") as Texture2D
	if tex == null or actor.get_parent() == null:
		return
	if _crisp == null:
		_crisp = Shader.new()
		_crisp.code = CRISP_CODE
	var ghost := Sprite2D.new()
	ghost.texture = tex
	ghost.centered = bool(snap.get("centered", true))
	ghost.offset = snap.get("offset", Vector2.ZERO)
	ghost.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var p: Vector2 = snap.get("pos", actor.global_position)
	ghost.global_position = Vector2(x + p.x - actor.global_position.x, p.y)
	ghost.scale = actor.visual_root.scale * (snap.get("scale", Vector2.ONE) as Vector2)
	var mat := ShaderMaterial.new()
	mat.shader = _crisp
	mat.set_shader_parameter("body", body)
	mat.set_shader_parameter("rim", rim)
	mat.set_shader_parameter("grid", grid)
	ghost.material = mat
	ghost.z_index = actor.z_index - 1
	actor.get_parent().add_child(ghost)
	if behind != null and behind.get_parent() == ghost.get_parent():   # drawn behind the enemy he runs through
		ghost.get_parent().move_child(ghost, behind.get_index())
	var tw: Tween = ghost.create_tween()
	for k: int in range(1, 4):
		tw.tween_interval(life / 4.0)
		tw.tween_callback(ghost.set.bind("modulate", Color(1, 1, 1, 1.0 - k / 4.0)))
	tw.tween_interval(life / 4.0)
	tw.tween_callback(ghost.queue_free)
