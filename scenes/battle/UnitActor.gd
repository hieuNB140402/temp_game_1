class_name UnitActor
extends Node2D
## Reusable 2D combat actor supporting 6 key-poses, procedural Tweens, and placeholder fallback.

const POSES: Array[String] = ["idle", "telegraph", "strike", "parry_dodge", "hurt", "defeated"]
const POSE_COLORS: Dictionary = {
	"idle": Color(0.84, 0.86, 0.90, 1.0),
	"telegraph": Color(1.0, 0.85, 0.42, 1.0),
	"strike": Color(1.0, 0.48, 0.28, 1.0),
	"parry_dodge": Color(0.35, 0.88, 0.96, 1.0),
	"hurt": Color(0.95, 0.25, 0.30, 1.0),
	"defeated": Color(0.32, 0.30, 0.36, 0.75),
}

@onready var visual_root: Node2D = $VisualRoot
@onready var sprite: Sprite2D = $VisualRoot/Sprite
@onready var placeholder_body: Node2D = $VisualRoot/PlaceholderBody
@onready var torso_poly: Polygon2D = $VisualRoot/PlaceholderBody/Torso
@onready var weapon_poly: Polygon2D = $VisualRoot/PlaceholderBody/Weapon

var unit_id: String = ""
var is_player: bool = true
var current_pose: String = "idle"

var _home_pos: Vector2 = Vector2.ZERO
var _pose_textures: Dictionary = {}
var _breath_tween: Tween
var _action_tween: Tween
var _flash_tween: Tween
var _using_textures: bool = false
var _base_tint: Color = Color(0.75, 0.78, 0.86, 1.0)


func _ready() -> void:
	_home_pos = position
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	start_idle_breathing()

func set_home_position(pos: Vector2) -> void:
	_home_pos = pos
	position = pos

func update_home_position(pos: Vector2) -> void:
	_home_pos = pos
	if _action_tween == null or not _action_tween.is_valid():
		position = pos

func setup_unit(new_unit_id: String, is_player_unit: bool, is_boss: bool = false) -> void:
	unit_id = new_unit_id
	is_player = is_player_unit
	_pose_textures.clear()
	_using_textures = false

	var base_dir: String = "res://assets/sprites/units/%s/" % unit_id
	var loaded_all: bool = true
	for pose: String in POSES:
		var path: String = base_dir + pose + ".png"
		if ResourceLoader.exists(path):
			_pose_textures[pose] = load(path)
		else:
			loaded_all = false

	if loaded_all:
		_using_textures = true
		sprite.visible = true
		placeholder_body.visible = false
		sprite.flip_h = false
		var tex_scale: float = 1.16 if is_boss else 1.0
		visual_root.scale = Vector2(tex_scale, tex_scale)
	else:
		sprite.visible = false
		placeholder_body.visible = true
		visual_root.scale.x = 1.0 if is_player else -1.0
		_base_tint = Color(0.78, 0.82, 0.90) if is_player else (Color(0.68, 0.25, 0.36) if is_boss else Color(0.48, 0.34, 0.65))
		var unit_scale: float = 1.24 if is_boss else 1.0
		visual_root.scale = Vector2(unit_scale if is_player else -unit_scale, unit_scale)

	set_pose("idle")
	start_idle_breathing()

func set_pose(pose_name: String) -> void:
	current_pose = pose_name if POSES.has(pose_name) else "idle"
	if _using_textures and _pose_textures.has(current_pose):
		var tex: Texture2D = _pose_textures[current_pose]
		sprite.texture = tex
		sprite.offset = Vector2(0.0, -float(tex.get_height()) * 0.5 + 24.0)
	else:
		_apply_placeholder_pose(current_pose)

func start_idle_breathing() -> void:
	if _breath_tween != null and _breath_tween.is_valid():
		_breath_tween.kill()
	if current_pose == "defeated":
		return
	var base_y: float = absf(visual_root.scale.y)
	_breath_tween = create_tween().set_loops()
	_breath_tween.tween_property(visual_root, "scale:y", base_y * 1.03, 1.35).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_breath_tween.tween_property(visual_root, "scale:y", base_y, 1.35).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func play_attack_dash(target_x: float, is_counter: bool = false) -> void:
	_kill_action_tween()
	set_pose("telegraph")
	var dir: float = 1.0 if is_player else -1.0
	var dash_x: float = target_x - dir * 135.0
	var windup_sec: float = 0.06 if is_counter else 0.14
	var dash_sec: float = 0.13 if is_counter else 0.20
	var return_sec: float = 0.22 if is_counter else 0.28
	var ghost_col: Color = Color(1.0, 0.32, 0.18, 0.78) if is_counter else Color(1.0, 0.72, 0.28, 0.48)
	_set_rim_tint(is_counter, Color(1.0, 0.42, 0.18, 1.0))
	_action_tween = create_tween()
	_action_tween.tween_interval(windup_sec)
	_action_tween.tween_callback(spawn_afterimage_trail.bind(3 if is_counter else 2, 0.035, ghost_col))
	_action_tween.tween_property(self, "position:x", dash_x, dash_sec).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_action_tween.tween_callback(set_pose.bind("strike"))
	_action_tween.tween_interval(0.24)
	_action_tween.tween_callback(_set_rim_tint.bind(false, Color.WHITE))
	_action_tween.tween_property(self, "position:x", _home_pos.x, return_sec).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_action_tween.tween_callback(set_pose.bind("idle"))


func play_telegraph_approach(target_x: float, approach_sec: float) -> void:
	_kill_action_tween()
	set_pose("telegraph")
	var dir: float = 1.0 if is_player else -1.0
	var melee_x: float = target_x - dir * 145.0
	_action_tween = create_tween()
	_action_tween.tween_property(self, "position:x", melee_x, clampf(approach_sec, 0.08, 1.2)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)


func play_strike_lunge() -> void:
	_kill_action_tween()
	set_pose("strike")
	var dir: float = 1.0 if is_player else -1.0
	var base_x: float = position.x
	_action_tween = create_tween()
	_action_tween.tween_property(self, "position:x", base_x + dir * 28.0, 0.06).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_action_tween.tween_property(self, "position:x", base_x, 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)


func play_clash_recoil() -> void:
	_kill_action_tween()
	set_pose("hurt")
	trigger_hit_flash()
	var dir: float = -1.0 if is_player else 1.0
	var recoil_x: float = clampf(position.x + dir * 135.0, minf(_home_pos.x, position.x), maxf(_home_pos.x, position.x))
	_action_tween = create_tween()
	_action_tween.tween_property(self, "position:x", recoil_x, 0.12).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_action_tween.tween_interval(0.12)
	_action_tween.tween_callback(set_pose.bind("telegraph"))


func return_to_home(duration_sec: float = 0.28) -> void:
	_kill_action_tween()
	set_telegraph_glow(false, true)
	if current_pose == "defeated":
		return
	if absf(position.x - _home_pos.x) < 2.0:
		position.x = _home_pos.x
		set_pose("idle")
		return
	_action_tween = create_tween()
	_action_tween.tween_property(self, "position:x", _home_pos.x, clampf(duration_sec, 0.08, 0.6)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_action_tween.tween_callback(set_pose.bind("idle"))


func play_parry_dodge(is_parry: bool, is_perfect_dodge: bool = false) -> void:
	_kill_action_tween()
	set_pose("parry_dodge")
	var dir: float = 1.0 if is_player else -1.0
	var shift_x: float = (24.0 if is_parry else -78.0) * dir
	if not is_parry:
		var ghost_tint: Color = Color(0.38, 0.94, 1.0, 0.78) if is_perfect_dodge else Color(0.58, 0.86, 0.96, 0.50)
		spawn_afterimage_trail(3 if is_perfect_dodge else 2, 0.03, ghost_tint)
	_action_tween = create_tween()
	_action_tween.tween_property(self, "position:x", _home_pos.x + shift_x, 0.11).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_action_tween.tween_interval(0.20)
	_action_tween.tween_property(self, "position:x", _home_pos.x, 0.20).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_action_tween.tween_callback(set_pose.bind("idle"))


func spawn_afterimage_trail(count: int, interval_sec: float, tint: Color) -> void:
	if not _using_textures or sprite.texture == null or get_parent() == null:
		return
	for i: int in range(count):
		if i > 0:
			await get_tree().create_timer(interval_sec).timeout
		if not is_inside_tree() or sprite.texture == null:
			return
		var ghost := Sprite2D.new()
		ghost.texture = sprite.texture
		ghost.offset = sprite.offset
		ghost.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		ghost.global_position = sprite.global_position
		ghost.scale = visual_root.scale
		ghost.modulate = tint
		ghost.z_index = z_index - 1
		get_parent().add_child(ghost)
		var tw: Tween = ghost.create_tween()
		tw.tween_property(ghost, "modulate:a", 0.0, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_callback(ghost.queue_free)


func _set_rim_tint(enabled: bool, col: Color) -> void:
	var mat: ShaderMaterial = _get_active_shader_material()
	if mat != null:
		mat.set_shader_parameter("rim_tint", col)
		mat.set_shader_parameter("rim_amount", 1.0 if enabled else 0.0)


func play_hurt() -> void:
	_kill_action_tween()
	set_pose("hurt")
	trigger_hit_flash()
	var dir: float = -1.0 if is_player else 1.0
	_action_tween = create_tween()
	_action_tween.tween_property(self, "position:x", _home_pos.x + dir * 26.0, 0.06).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_action_tween.tween_property(self, "position:x", _home_pos.x, 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_action_tween.tween_callback(set_pose.bind("idle"))


func play_defeated() -> void:
	_kill_action_tween()
	if _breath_tween != null and _breath_tween.is_valid():
		_breath_tween.kill()
	set_pose("defeated")
	set_telegraph_glow(false, true)
	_action_tween = create_tween()
	_action_tween.tween_property(visual_root, "modulate:a", 0.55, 0.25)


func trigger_hit_flash() -> void:
	var mat: ShaderMaterial = _get_active_shader_material()
	if mat == null:
		return
	if _flash_tween != null and _flash_tween.is_valid():
		_flash_tween.kill()
	mat.set_shader_parameter("flash_amount", 1.0)
	_flash_tween = create_tween()
	_flash_tween.tween_method(_set_flash_amount, 1.0, 0.0, 0.08)


func set_telegraph_glow(enabled: bool, can_parry: bool) -> void:
	var mat: ShaderMaterial = _get_active_shader_material()
	if mat != null:
		var glow_col: Color = Color(1.0, 0.91, 0.54, 1.0) if can_parry else Color(1.0, 0.16, 0.23, 1.0)
		mat.set_shader_parameter("outline_color", glow_col)
		mat.set_shader_parameter("outline_width", 5.0 if enabled else 0.0)
	elif not _using_textures:
		torso_poly.color = (Color(1.0, 0.91, 0.54) if can_parry else Color(1.0, 0.16, 0.23)) if enabled else _base_tint


func set_active_material(mat: ShaderMaterial) -> void:
	sprite.material = mat
	torso_poly.material = mat
	weapon_poly.material = mat


func _set_flash_amount(val: float) -> void:
	var mat: ShaderMaterial = _get_active_shader_material()
	if mat != null:
		mat.set_shader_parameter("flash_amount", val)


func _get_active_shader_material() -> ShaderMaterial:
	var target: CanvasItem = sprite if _using_textures else torso_poly
	return target.material as ShaderMaterial


func _apply_placeholder_pose(pose_name: String) -> void:
	var pose_tint: Color = POSE_COLORS.get(pose_name, Color.WHITE)
	torso_poly.color = _base_tint.lerp(pose_tint, 0.35)
	placeholder_body.position = Vector2.ZERO
	placeholder_body.rotation = 0.0
	weapon_poly.rotation = 0.0
	match pose_name:
		"telegraph":
			placeholder_body.rotation = -0.14
			weapon_poly.rotation = -0.75
		"strike":
			placeholder_body.rotation = 0.18
			weapon_poly.rotation = 1.05
		"parry_dodge":
			placeholder_body.rotation = -0.08
			weapon_poly.rotation = 0.45
		"hurt":
			placeholder_body.rotation = -0.22
		"defeated":
			placeholder_body.position = Vector2(0.0, 75.0)
			placeholder_body.rotation = -0.85


func _kill_action_tween() -> void:
	if _action_tween != null and _action_tween.is_valid():
		_action_tween.kill()
