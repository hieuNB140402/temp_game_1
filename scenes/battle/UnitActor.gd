class_name UnitActor
extends Node2D
## Reusable 2D combat actor supporting 6 key-poses, procedural Tweens, and placeholder fallback.

const CLASH_LEAD_SEC: float = 0.085  # how long the hero's parry raise takes before the blades meet (see ClashFx)
const POSES: Array[String] = ["idle", "telegraph", "strike", "parry_dodge", "hurt", "defeated"]

@onready var visual_root: Node2D = $VisualRoot
@onready var sprite: Sprite2D = $VisualRoot/Sprite
@onready var anim_sprite: AnimatedSprite2D = $VisualRoot/AnimatedSprite
@onready var placeholder_body: Node2D = $VisualRoot/PlaceholderBody
@onready var torso_poly: Polygon2D = $VisualRoot/PlaceholderBody/Torso
@onready var weapon_poly: Polygon2D = $VisualRoot/PlaceholderBody/Weapon

var unit_id: String = ""
var is_player: bool = true
var current_pose: String = "idle"
var rest_pose: String = "idle"   # what "idle" plays: a staggered rig's "stunned" loop (set_staggered)

var _home_pos: Vector2 = Vector2.ZERO
var _pose_textures: Dictionary = {}
var _breath_tween: Tween
var _action_tween: Tween
var _flash_tween: Tween
var _rig: RigView = null   # cut-out rig (60 fps, runtime-animated); clips it lacks fall back to the SpriteFrames
var _using_textures: bool = false
var _using_sprite_frames: bool = false
var _base_tint: Color = Color(0.75, 0.78, 0.86, 1.0)


func _ready() -> void:
	_home_pos = position
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	anim_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	start_idle_breathing()

func set_home_position(pos: Vector2) -> void:
	_home_pos = pos; position = pos

func place_home() -> void: _kill_action_tween(); UnitStance.land(self, true); position = _home_pos   # a new fight: on the spot the layout gave, never where the last one ended

func update_home_position(pos: Vector2) -> void:
	_home_pos = pos
	if _action_tween == null or not _action_tween.is_valid():
		position = pos

func setup_unit(new_unit_id: String, is_player_unit: bool, is_boss: bool = false) -> void:
	unit_id = new_unit_id
	rest_pose = "idle"   # a new unit is on its feet (the last one may have died stunned)
	is_player = is_player_unit
	_pose_textures.clear()
	_using_textures = false
	_using_sprite_frames = false
	var base_dir: String = "res://assets/sprites/units/%s/" % unit_id
	var tex_scale: float = 1.16 if is_boss else 1.0
	var rigged: bool = FileAccess.file_exists(base_dir + "rig/rig.json")   # its sheets would only be hidden: never load them beside a rig
	var frames_path: String = "" if rigged else UnitAssets.sprite_frames_path(base_dir, new_unit_id)
	var sf: SpriteFrames = (load(frames_path) as SpriteFrames) if not frames_path.is_empty() else null
	anim_sprite.visible = sf != null
	anim_sprite.sprite_frames = sf
	if sf != null:
		_using_sprite_frames = true
		_using_textures = true
		anim_sprite.centered = false
		anim_sprite.offset = UnitAssets.sprite_frames_offset(base_dir)
		anim_sprite.flip_h = false
		sprite.visible = false
		placeholder_body.visible = false
		visual_root.scale = Vector2(tex_scale, tex_scale)
	else:
		var loaded_all: bool = true
		for pose: String in POSES:
			var path: String = base_dir + pose + ".png"
			if not rigged and ResourceLoader.exists(path):
				_pose_textures[pose] = load(path)
			else:
				loaded_all = false
		_using_textures = loaded_all
		sprite.visible = loaded_all
		placeholder_body.visible = not loaded_all
		if loaded_all:
			sprite.flip_h = false
			visual_root.scale = Vector2(tex_scale, tex_scale)
		else:
			_base_tint = Color(0.78, 0.82, 0.90) if is_player else (Color(0.68, 0.25, 0.36) if is_boss else Color(0.48, 0.34, 0.65))
			var us: float = 1.24 if is_boss else 1.0
			visual_root.scale = Vector2(us if is_player else -us, us)
	if _rig != null: _rig.queue_free()
	_rig = RigView.attach(visual_root, base_dir + "rig/rig.json")
	if _rig != null: _rig.view.material = anim_sprite.material; StandLine.place(_rig, unit_id)
	if _rig != null and not _using_textures:   # a rig-only unit (its own skeleton, no sprites); "display" sizes a rig cut 1:1 from its art
		placeholder_body.visible = false
		_using_textures = true
		visual_root.scale = Vector2.ONE * tex_scale * float(_rig.rig.meta.get("display", 1.0))
	set_pose("idle")
	start_idle_breathing()

func set_pose(pose_name: String) -> void:
	if rest_pose != "idle" and _rig != null and pose_name in ["idle", "telegraph", "hurt"]:   # staggered: the stagger clip plays out, then the stunned loop; a hit flinches it
		if _rig.rig.current == "stagger" and _rig.rig.playing: return
		if pose_name == "hurt" and _rig.rig.has_anim("hurt_stunned"): pose_name = "hurt_stunned"
		elif pose_name != "hurt": pose_name = rest_pose
	if _rig != null and _rig.rig.has_anim(pose_name):
		current_pose = pose_name; _rig.view.visible = true; anim_sprite.visible = false; _rig.rig.play(pose_name); _clip_started(pose_name, 1.0); return
	if _using_sprite_frames and anim_sprite.sprite_frames != null:
		var anim_name: StringName = StringName(pose_name)
		if anim_sprite.sprite_frames.has_animation(anim_name):
			current_pose = pose_name; anim_sprite.visible = true; anim_sprite.frame = 0; anim_sprite.play(anim_name)
			if _rig != null: _rig.view.visible = false
			return
	current_pose = pose_name if POSES.has(pose_name) else "idle"
	if _using_textures and _pose_textures.has(current_pose):
		var tex: Texture2D = _pose_textures[current_pose]
		sprite.texture = tex
		sprite.offset = Vector2(0.0, -float(tex.get_height()) * 0.5 + 24.0)
	else:
		UnitPlaceholder.apply(placeholder_body, torso_poly, weapon_poly, _base_tint, current_pose)

func play_clip(clip: String, speed: float = 1.0) -> bool:   # an enemy attack clip with its own windup and strike (CutoutRig.play_held)
	if _rig == null or clip.is_empty() or not _rig.rig.has_anim(clip):
		return false
	current_pose = clip
	_rig.view.visible = true
	anim_sprite.visible = false
	_rig.rig.play_held(clip, speed)
	_clip_started(clip, speed)
	return true

func _clip_started(clip: String, speed: float) -> void:   # an enemy's rig clip: EnemySfx plays its sounds (data/audio.json "enemies")
	if is_player and is_inside_tree(): HeroStateFx.clip(self, clip)
	if not is_player and is_inside_tree(): get_tree().root.get_node("EventBus").emit_signal("enemy_clip_started", unit_id, clip, speed)

func start_idle_breathing() -> void:
	if _breath_tween != null and _breath_tween.is_valid():
		_breath_tween.kill()
	if current_pose == "defeated" or _using_sprite_frames or (_rig != null and sprite.texture == null):   # a rig breathes in its own idle clip
		visual_root.scale.y = absf(visual_root.scale.x)
		return
	var base_y: float = absf(visual_root.scale.y)
	_breath_tween = create_tween().set_loops()
	_breath_tween.tween_property(visual_root, "scale:y", base_y * 1.03, 1.35).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_breath_tween.tween_property(visual_root, "scale:y", base_y, 1.35).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)

func play_attack_dash(target_x: float, is_counter: bool = false, strike_pose: String = "strike") -> void:
	_kill_action_tween()
	set_pose("telegraph")
	var dir: float = 1.0 if is_player else -1.0
	var is_drain: bool = strike_pose == "skill_drain"
	var is_erupt: bool = strike_pose == "skill_eruption"
	var is_sig: bool = is_drain or is_erupt
	var ghost_col: Color = Color(0.95, 0.24, 0.36, 0.75) if is_drain else (Color(1.0, 0.38, 0.08, 0.80) if is_erupt else (Color(1.0, 0.32, 0.18, 0.78) if is_counter else Color(1.0, 0.72, 0.28, 0.48)))
	var rim_col: Color = Color(0.95, 0.25, 0.45, 1.0) if is_drain else Color(1.0, 0.42, 0.14, 1.0)
	_set_rim_tint(is_counter or is_sig, rim_col)
	z_index = 1   # the attacker is drawn in front while its blade is across the other one
	_action_tween = create_tween()
	_action_tween.tween_interval(0.06 if is_counter else 0.14)
	_action_tween.tween_callback(spawn_afterimage_trail.bind(3 if (is_counter or is_sig) else 2, 0.035, ghost_col))
	_action_tween.tween_property(self, "position:x", target_x - dir * (float(_rig.rig.meta.get("strike_reach", 135.0)) if _rig != null else 135.0), 0.13 if is_counter else 0.20).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_action_tween.tween_callback(set_pose.bind(strike_pose))
	_action_tween.tween_interval(0.36 if is_sig else 0.24)
	_action_tween.tween_callback(_set_rim_tint.bind(false, Color.WHITE))
	_action_tween.tween_property(self, "position:x", _home_pos.x, 0.22 if is_counter else 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_action_tween.tween_callback(set_pose.bind("idle"))
	_action_tween.tween_callback(set.bind("z_index", 0))

func play_telegraph_approach(target_x: float, approach_sec: float) -> void:
	_kill_action_tween()
	set_pose("telegraph")
	var dir: float = 1.0 if is_player else -1.0
	_action_tween = create_tween()
	var reach: float = float(_rig.rig.meta.get("reach", 145.0)) if _rig != null else 145.0   # a big rig stops further off
	_action_tween.tween_property(self, "position:x", target_x - dir * reach, clampf(approach_sec, 0.08, 1.2)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)

func play_strike_lunge() -> void:
	_kill_action_tween()
	set_pose("strike")
	var dir: float = 1.0 if is_player else -1.0
	var base_x: float = position.x
	_action_tween = create_tween()
	_action_tween.tween_property(self, "position:x", base_x + dir * 28.0, 0.06).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_action_tween.tween_property(self, "position:x", base_x, 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)

func play_clash_recoil(then_home: bool = false) -> void:   # then_home: the enemy's turn is already over, nobody else will send it back
	_kill_action_tween()
	set_pose("hurt")
	trigger_hit_flash()
	if get_meta(&"blink", false): position.x = _home_pos.x
	var recoil_x: float = clampf(position.x + (-135.0 if is_player else 135.0), minf(_home_pos.x, position.x), maxf(_home_pos.x, position.x))
	_action_tween = create_tween()
	_action_tween.tween_property(self, "position:x", recoil_x, 0.12).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_action_tween.tween_interval(0.12)
	_action_tween.tween_callback(return_to_home if then_home else set_pose.bind("telegraph"))

func return_to_home(duration_sec: float = 0.28, reset_pose: bool = true) -> void:
	if get_meta(&"blink", false) and _action_tween != null and _action_tween.is_running(): _action_tween.finished.connect(return_to_home.bind(duration_sec, reset_pose), CONNECT_ONE_SHOT); return   # his path ends at home
	_kill_action_tween(); set_telegraph_glow(false, true)
	if current_pose == "defeated":
		return
	if absf(position.x - _home_pos.x) < 2.0:
		position.x = _home_pos.x
		if reset_pose: set_pose("idle")
		return
	_action_tween = create_tween()
	if _rig != null and _rig.rig.efx != null: _action_tween.tween_interval(maxf(0.01, _rig.rig.efx.blow_left()))   # a held blow lands where it was aimed first
	_action_tween.tween_property(self, "position:x", _home_pos.x, clampf(duration_sec, 0.08, 0.6)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	if reset_pose: _action_tween.tween_callback(set_pose.bind("idle"))

func set_staggered(on: bool) -> void:   # a rig with "stagger" / "stunned" / "recover" clips reels, sways dazed, then gets back up
	if _rig == null or not _rig.rig.has_anim("stunned") or (rest_pose == "stunned") == on or current_pose == "defeated": return
	rest_pose = "stunned" if on else "idle"
	_kill_action_tween(); set_pose("stagger" if on else "recover")

func play_parry_dodge(is_parry: bool, is_perfect_dodge: bool = false, stay_sec: float = 0.20) -> void:   # stay_sec: an early dodge waits until the blow is past
	_kill_action_tween()
	var rig_parry: bool = is_parry and _rig != null and _rig.rig.has_anim("parry")   # the rig has a dedicated clash pose
	set_pose("parry" if rig_parry else "parry_dodge")
	var dir: float = 1.0 if is_player else -1.0
	var shift_x: float = (26.0 if rig_parry else (24.0 if is_parry else -78.0)) * dir   # the rig parry steps into the enemy's weapon
	if not is_parry:
		var ghost_tint: Color = Color(0.38, 0.94, 1.0, 0.78) if is_perfect_dodge else Color(0.58, 0.86, 0.96, 0.50)
		if _rig != null and _rig.rig.meta.has("ghost"): ghost_tint = Color(str(_rig.rig.meta["ghost"]))   # her own colour of afterimage
		spawn_afterimage_trail(3 if is_perfect_dodge else 2, 0.03, ghost_tint)
	_action_tween = create_tween()
	_action_tween.tween_property(self, "position:x", _home_pos.x + shift_x, CLASH_LEAD_SEC if rig_parry else 0.11).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_action_tween.tween_interval(stay_sec)
	_action_tween.tween_property(self, "position:x", _home_pos.x, 0.20).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	_action_tween.tween_callback(set_pose.bind("idle"))

func spawn_afterimage_trail(count: int, interval_sec: float, tint: Color) -> void: UnitGhost.trail(self, count, interval_sec, tint)

func rig_view() -> RigView: return _rig   # the cut-out rig, or null (EnemyMoveDirector times the enemy's attack clips from it)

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
	if _rig == null or not (_rig.rig.has_fx("defeated", "fade") or _rig.rig.meta.has("death_shown")):   # a death worth seeing keeps full alpha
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
	_flash_tween.tween_method(func(val: float) -> void: mat.set_shader_parameter("flash_amount", val), 1.0, 0.0, 0.08)

func set_telegraph_glow(enabled: bool, can_parry: bool, fog: bool = false) -> void:   # fog: one pale glow for every hit (Blind Fog hides the kind)
	var mat: ShaderMaterial = _get_active_shader_material()
	if mat != null:
		mat.set_shader_parameter("outline_color", Color(0.80, 0.84, 0.92, 1.0) if fog else (Color(1.0, 0.91, 0.54, 1.0) if can_parry else Color(1.0, 0.16, 0.23, 1.0)))
		mat.set_shader_parameter("outline_width", 5.0 if enabled else 0.0)
	elif not _using_textures:
		torso_poly.color = (Color(1.0, 0.91, 0.54) if can_parry else Color(1.0, 0.16, 0.23)) if enabled else _base_tint

func set_buff_look(look: String) -> void:
	if _rig != null: _rig.rig.set_look(look)

func set_active_material(mat: ShaderMaterial) -> void:
	anim_sprite.material = mat; sprite.material = mat; torso_poly.material = mat; weapon_poly.material = mat
	if _rig != null: _rig.view.material = mat

func _get_active_shader_material() -> ShaderMaterial:
	return (anim_sprite if _using_sprite_frames else (sprite if _using_textures else torso_poly)).material as ShaderMaterial

func frame_snapshot() -> Dictionary:   # the frame on screen as one texture (afterimages, UnitGhost)
	if _rig != null and _rig.view.visible: return _rig.snapshot()
	if _using_sprite_frames and anim_sprite.sprite_frames != null:
		var anim_name: StringName = anim_sprite.animation
		if anim_sprite.sprite_frames.has_animation(anim_name):
			var idx: int = clampi(anim_sprite.frame, 0, maxi(0, anim_sprite.sprite_frames.get_frame_count(anim_name) - 1))
			return {"tex": anim_sprite.sprite_frames.get_frame_texture(anim_name, idx), "centered": anim_sprite.centered, "offset": anim_sprite.offset, "pos": anim_sprite.global_position}
	return {"tex": sprite.texture, "centered": sprite.centered, "offset": sprite.offset, "pos": sprite.global_position}

func adopt_action_tween(tw: Tween) -> void: _kill_action_tween(); UnitStance.land(self, true); _action_tween = tw   # an outside sequencer (ThemeHelper) owns the action tween, so the usual cancel rules apply

func _kill_action_tween() -> void:
	if _action_tween != null and _action_tween.is_valid():
		_action_tween.kill(); UnitStance.land(self)   # cut short in the air: he drops to the floor
