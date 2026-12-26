class_name BattleJuiceController
extends Node
## Drives hit-stop, Camera2D shake, telegraph shaders, pixel slash arcs, and GPUParticles2D bursts via EventBus.

const Responsive = preload("res://scenes/ui/ResponsiveLayout.gd")

@export var camera: Camera2D
@export var hero_actor: UnitActor
@export var enemy_actor: UnitActor

var _parry_sparks: GPUParticles2D
var _break_shards: GPUParticles2D
var _counter_burst: GPUParticles2D
var _stone_shatter: GPUParticles2D
var _shake_intensity: float = 0.0
var _shake_decay: float = 0.0
var _hit_stop_token: int = 0
var _last_break_triggered: bool = false
var _is_counter_active: bool = false
var _last_telegraph_can_parry: bool = true
var _prev_shield_layers: int = 0

func _ready() -> void:
	_setup_unit_materials()
	_setup_particles()
	var bus: Node = _bus()
	if bus != null:
		bus.connect("hit_stop_requested", _on_hit_stop_requested)
		bus.connect("camera_shake_requested", _on_camera_shake_requested)
		bus.connect("player_action_started", _on_player_action_started)
		bus.connect("player_action_impact", _on_player_action_impact)
		bus.connect("enemy_telegraph_cue", _on_enemy_telegraph_cue)
		bus.connect("enemy_feint_cue", _on_enemy_feint_cue)
		bus.connect("enemy_strike_frame_started", _on_enemy_strike_frame_started)
		bus.connect("defense_resolved", _on_defense_resolved)
		bus.connect("enemy_break_changed", _on_enemy_break_changed)
		bus.connect("enemy_shield_changed", _on_enemy_shield_changed)
		bus.connect("counterattack_triggered", _on_counterattack_triggered)
		bus.connect("skill_vfx_requested", _on_skill_vfx_requested)
		bus.connect("unit_healed", _on_unit_healed)
		bus.connect("status_detonated", _on_status_detonated)

func _exit_tree() -> void:
	Engine.time_scale = 1.0

func _process(delta: float) -> void:
	if camera == null: return
	if _shake_intensity > 0.05:
		camera.offset = Vector2(randf_range(-_shake_intensity, _shake_intensity), randf_range(-_shake_intensity, _shake_intensity))
		_shake_intensity = maxf(0.0, _shake_intensity - _shake_decay * delta)
	elif camera.offset != Vector2.ZERO:
		camera.offset = Vector2.ZERO

func trigger_hit_stop(duration_sec: float = 0.06, time_scale: float = 0.05) -> void:
	_hit_stop_token += 1
	var my_token: int = _hit_stop_token
	Engine.time_scale = clampf(time_scale, 0.01, 1.0)
	await get_tree().create_timer(duration_sec, true, false, true).timeout
	if my_token == _hit_stop_token: Engine.time_scale = 1.0

func request_shake(intensity: float, duration_sec: float) -> void:
	_shake_intensity = maxf(_shake_intensity, intensity)
	_shake_decay = _shake_intensity / maxf(duration_sec, 0.01)

func _setup_unit_materials() -> void:
	var shader_res: Shader = load("res://assets/shaders/telegraph_glow.gdshader")
	if shader_res == null: return
	for actor: UnitActor in [hero_actor, enemy_actor]:
		if actor != null:
			var mat := ShaderMaterial.new(); mat.shader = shader_res; actor.set_active_material(mat)

func _setup_particles() -> void:
	var spark_tex: ImageTexture = _make_pixel_tex(8, true); var shard_tex: ImageTexture = _make_pixel_tex(12, true); var stone_tex: ImageTexture = _make_pixel_tex(10, false)
	_parry_sparks = _create_burst_particles(32, 0.30, Color(1.0, 0.94, 0.56), Color(0.95, 0.42, 0.10, 0.0), 540.0, spark_tex, 680.0)
	_break_shards = _create_burst_particles(34, 0.48, Color(0.45, 0.96, 1.0), Color(0.15, 0.35, 0.72, 0.0), 580.0, shard_tex, 540.0)
	_counter_burst = _create_burst_particles(28, 0.34, Color(1.0, 0.80, 0.32), Color(0.90, 0.12, 0.22, 0.0), 540.0, spark_tex, 520.0)
	_stone_shatter = _create_burst_particles(24, 0.42, Color(0.68, 0.75, 0.80), Color(0.20, 0.24, 0.28, 0.0), 420.0, stone_tex, 960.0)
	for p: GPUParticles2D in [_parry_sparks, _break_shards, _counter_burst, _stone_shatter]: add_child(p)

func _create_burst_particles(amount: int, lifetime: float, c_start: Color, c_end: Color, speed: float, tex: Texture2D, grav_y: float) -> GPUParticles2D:
	var p := GPUParticles2D.new()
	p.emitting = false; p.one_shot = true; p.amount = amount; p.lifetime = lifetime; p.explosiveness = 0.94
	p.texture = tex; p.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var pm := ParticleProcessMaterial.new()
	pm.direction = Vector3(0, -1, 0); pm.spread = 170.0
	pm.initial_velocity_min = speed * 0.45; pm.initial_velocity_max = speed; pm.gravity = Vector3(0, grav_y, 0)
	pm.angular_velocity_min = -320.0; pm.angular_velocity_max = 320.0; pm.scale_min = 0.8; pm.scale_max = 1.6
	var grad := Gradient.new(); grad.set_color(0, c_start); grad.set_color(1, c_end)
	var grad_tex := GradientTexture1D.new(); grad_tex.gradient = grad; pm.color_ramp = grad_tex; p.process_material = pm
	return p

func _fire_burst_at(particles: GPUParticles2D, pos: Vector2) -> void:
	if particles == null: return
	particles.global_position = pos; particles.restart(); particles.emitting = true

func _on_hit_stop_requested(duration_sec: float, time_scale: float) -> void:
	trigger_hit_stop(duration_sec, time_scale)

func _on_camera_shake_requested(intensity: float, duration_sec: float) -> void:
	request_shake(intensity, duration_sec)

func _on_player_action_started(_skill_name: String, is_counter: bool) -> void:
	_is_counter_active = is_counter

func _fallback_pos(is_hero: bool) -> Vector2:
	var m: Dictionary = Responsive.compute_arena_metrics(Responsive.get_viewport_size(self), 0.0)
	return Vector2(float(m["hero_x" if is_hero else "enemy_x"]), float(m["ground_y"]))

func _on_player_action_impact(_skill_name: String, _dmg: int, is_crit: bool) -> void:
	var pos: Vector2 = (enemy_actor.global_position if enemy_actor != null else _fallback_pos(false)) + Vector2(-45, -135)
	_spawn_slash_arc(pos, _is_counter_active)
	if _is_counter_active: _fire_burst_at(_counter_burst, pos)   # the counter's freeze / shake / zoom belong to ClashFx
	elif not is_crit: trigger_hit_stop(0.035, 0.12); request_shake(6.0, 0.10)
	_is_counter_active = false

func _on_enemy_telegraph_cue(can_parry: bool, _time_to_impact_ms: int) -> void:
	_last_telegraph_can_parry = can_parry
	if enemy_actor != null and not _hazard(): enemy_actor.set_pose("telegraph"); enemy_actor.set_telegraph_glow(true, can_parry, _fog())

func _on_enemy_feint_cue(_time_to_impact_ms: int) -> void:
	var pos: Vector2 = (enemy_actor.global_position if enemy_actor != null else _fallback_pos(false)) + Vector2(-24, -145)
	ClashVfx.streaks(self, pos, 10, 40.0, 110.0, 150.0, Color(1.0, 0.72, 0.4), 0.25)
	if enemy_actor != null:
		enemy_actor.trigger_hit_flash()
		var tw: Tween = enemy_actor.visual_root.create_tween()
		tw.tween_property(enemy_actor.visual_root, "position:x", -22.0, 0.05)
		tw.tween_property(enemy_actor.visual_root, "position:x", 0.0, 0.09)

func _on_enemy_strike_frame_started(can_parry: bool, _active_window_ms: int) -> void:
	_last_telegraph_can_parry = can_parry
	if enemy_actor != null and not _hazard(): enemy_actor.set_telegraph_glow(true, can_parry, _fog()); enemy_actor.trigger_hit_flash()

func _fog() -> bool: var f: BattleFSM = get_parent().get_node_or_null("BattleFSM") as BattleFSM; return f != null and f.mech.hides_cue_type()
func _hazard() -> bool: var f: BattleFSM = get_parent().get_node_or_null("BattleFSM") as BattleFSM; return f != null and HazardFx.is_hazard(f)   # the ground erupts: the enemy is not the one striking

func _on_defense_resolved(result: String, _damage_taken: int) -> void:
	if enemy_actor != null: enemy_actor.set_telegraph_glow(false, true)
	if result == "PARRY" or result == "PERFECT_PARRY":
		pass   # sparks, flash, freeze, shake, zoom and slow-mo are ClashFx's (it calls back into _fire_burst_at / _spawn_* here)
	elif not _last_telegraph_can_parry:
		var slam_pos: Vector2 = (hero_actor.global_position if hero_actor != null else _fallback_pos(true)) + Vector2(45, 22)
		_fire_burst_at(_stone_shatter, slam_pos); _spawn_ground_cracks(slam_pos); request_shake(11.0, 0.16)

func _on_enemy_shield_changed(current_layers: int, _max_layers: int) -> void:
	if _prev_shield_layers > current_layers and _prev_shield_layers > 0:
		var pos: Vector2 = (enemy_actor.global_position if enemy_actor != null else _fallback_pos(false)) + Vector2(-15, -145)
		_fire_burst_at(_break_shards, pos); _break_fx(pos, 18)
	_prev_shield_layers = current_layers

func _on_enemy_break_changed(current_break: int, max_break: int) -> void:
	var is_broken: bool = max_break > 0 and current_break >= max_break
	if is_broken and not _last_break_triggered:
		_last_break_triggered = true
		var pos: Vector2 = (enemy_actor.global_position if enemy_actor != null else _fallback_pos(false)) + Vector2(0, -140)
		_fire_burst_at(_break_shards, pos); _break_fx(pos, 24)
		trigger_hit_stop(0.08, 0.04); request_shake(16.0, 0.18)
	elif current_break < max_break:
		_last_break_triggered = false


func _on_counterattack_triggered() -> void:
	var e_base: Vector2 = enemy_actor.global_position if enemy_actor != null else _fallback_pos(false)
	_fire_burst_at(_counter_burst, e_base + Vector2(-40, -140))

func _on_skill_vfx_requested(vfx_id: String, from_player: bool) -> void:
	var e_ground: Vector2 = enemy_actor.global_position if enemy_actor != null else _fallback_pos(false)
	var h_ground: Vector2 = hero_actor.global_position if hero_actor != null else _fallback_pos(true)
	var e_pos: Vector2 = e_ground + (Vector2(0, 8) if vfx_id == "vfx_hellfire_eruption" else Vector2(-20, -145))
	var h_pos: Vector2 = h_ground + Vector2(20, -145)
	if SkillVfx.has_vfx(vfx_id): SkillVfx.play(self, vfx_id, e_ground, h_ground); return
	var base_dir: String = "res://assets/sprites/vfx/%s/" % vfx_id
	var sf_path: String = base_dir + "%s.tres" % vfx_id
	if ResourceLoader.exists(sf_path):
		var sf: SpriteFrames = load(sf_path) as SpriteFrames
		if sf != null and sf.has_animation(&"burst"):
			var fx := AnimatedSprite2D.new()
			fx.sprite_frames = sf; fx.centered = false; fx.offset = _load_vfx_offset(base_dir)
			fx.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			fx.global_position = e_pos if from_player else h_pos
			fx.scale = Vector2(1.15, 1.15) if vfx_id == "vfx_hellfire_eruption" else Vector2(1.45, 1.45)
			fx.z_index = 28; add_child(fx); fx.play(&"burst")
			fx.animation_finished.connect(fx.queue_free)
	if vfx_id == "vfx_soul_drain":
		_spawn_soul_siphon_orbs(e_pos, h_pos); trigger_hit_stop(0.07, 0.05); request_shake(14.0, 0.16)
	elif vfx_id == "vfx_hellfire_eruption":
		_fire_burst_at(_stone_shatter, e_ground + Vector2(0, 12)); _spawn_ground_cracks(e_ground + Vector2(0, 14))
		trigger_hit_stop(0.08, 0.04); request_shake(16.0, 0.18)

func _load_vfx_offset(base_dir: String) -> Vector2:
	var meta_path: String = base_dir + "engine-export.json"
	if FileAccess.file_exists(meta_path):
		var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(meta_path))
		if typeof(raw) == TYPE_DICTIONARY:
			var off: Array = (raw as Dictionary).get("mapping", {}).get("godot_animated_sprite_2d_uncentered", {}).get("offset", [])
			if off.size() == 2: return Vector2(float(off[0]), float(off[1]))
	return Vector2(-128.0, -128.0)

func _on_status_detonated(_status_type: String, _burst_damage: int) -> void:
	var pos: Vector2 = (enemy_actor.global_position if enemy_actor != null else _fallback_pos(false)) + Vector2(0, -135)
	_fire_burst_at(_counter_burst, pos)
	ClashVfx.streaks(self, pos, 16, 60.0, 170.0, 260.0, Color(1.0, 0.55, 0.18), 0.32)
	VfxKit.flare(self, pos, Color(1.0, 0.7, 0.3), 150.0, 0.26)

func _on_unit_healed(is_player: bool, _heal_amount: int) -> void:
	var actor: UnitActor = hero_actor if is_player else enemy_actor
	var pos: Vector2 = (actor.global_position if actor != null else _fallback_pos(is_player)) + Vector2(0, -135)
	var own: bool = is_player and KarmaVfxEx.own_heal   # the skill draws its own heal (Phệ Hỏa Hồi Nguyên's gold fire): no motes over it
	KarmaVfxEx.own_heal = false
	if not own:
		var motes: Node2D = VfxKit.root(self, pos, 1.0, 31)   # a heal is soft green motes rising, not a ring
		VfxKit.embers(motes, Vector2.ZERO, 16, Color(0.75, 1.0, 0.88), Color(0.2, 0.8, 0.5), Vector2(25.0, 90.0), 55.0, Vector2(0, -1), -40.0, 0.8, Vector2(1.2, 2.4))
	if actor != null:
		var tw: Tween = actor.visual_root.create_tween()
		tw.tween_property(actor.visual_root, "modulate", Color(0.70, 1.35, 1.15), 0.10)
		tw.tween_property(actor.visual_root, "modulate", Color.WHITE, 0.22)

func _spawn_soul_siphon_orbs(start_pos: Vector2, end_pos: Vector2) -> void:
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	for i: int in range(5):
		var orb := Polygon2D.new()
		orb.polygon = PackedVector2Array([0, -12, 12, 0, 0, 12, -12, 0])
		orb.color = Color(0.95, 0.22, 0.45, 0.95) if i % 2 == 0 else Color(0.35, 0.92, 1.0, 0.95)
		orb.material = mat; orb.z_index = 29
		var offset := Vector2(randf_range(-40, 40), randf_range(-45, 35))
		orb.global_position = start_pos + offset
		add_child(orb)
		var tw: Tween = orb.create_tween()
		tw.tween_interval(float(i) * 0.04)
		tw.tween_property(orb, "global_position", end_pos, 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(orb, "scale", Vector2(0.4, 0.4), 0.28)
		tw.tween_callback(orb.queue_free)

func _spawn_slash_arc(pos: Vector2, is_crimson_cleave: bool) -> void:
	var root := Node2D.new()
	root.global_position = pos; root.z_index = 25; root.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var s: float = 1.75 if is_crimson_cleave else 1.05
	root.scale = Vector2(s * 0.7, s * 0.7); root.rotation = -0.35 if is_crimson_cleave else -0.22
	var outer := Polygon2D.new()
	outer.color = Color(0.95, 0.18, 0.22, 0.96) if is_crimson_cleave else Color(1.0, 0.56, 0.14, 0.96)
	outer.polygon = PackedVector2Array([-110, -90, -20, -68, 52, 0, -10, 74, -95, 96, 12, 54, 18, 0, 8, -52])
	var core := Polygon2D.new()
	core.color = Color(1.0, 0.90, 0.45, 1.0) if is_crimson_cleave else Color(1.0, 0.96, 0.78, 1.0)
	core.polygon = PackedVector2Array([-70, -76, -8, -56, 40, 0, -4, 60, -65, 78, 2, 46, 10, 0, 0, -44])
	var mat := CanvasItemMaterial.new(); mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	outer.material = mat; core.material = mat
	root.add_child(outer); root.add_child(core); add_child(root)
	var tw: Tween = root.create_tween().set_parallel(true)
	tw.tween_property(root, "scale", Vector2(s * 1.25, s * 1.25), 0.14).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_property(root, "rotation", 0.26, 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(root, "modulate:a", 0.0, 0.16).set_delay(0.06)
	tw.chain().tween_callback(root.queue_free)

func _spawn_parry_flash(pos: Vector2) -> void:
	var star := Polygon2D.new()
	star.global_position = pos; star.z_index = 26; star.color = Color(1.0, 0.94, 0.62, 1.0)
	star.polygon = PackedVector2Array([0, -86, 14, -14, 86, 0, 14, 14, 0, 86, -14, 14, -86, 0, -14, -14])
	var mat := CanvasItemMaterial.new(); mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	star.material = mat; add_child(star)
	var tw: Tween = star.create_tween().set_parallel(true)
	tw.tween_property(star, "scale", Vector2(1.45, 1.45), 0.12).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_property(star, "rotation", 0.45, 0.15)
	tw.tween_property(star, "modulate:a", 0.0, 0.16).set_delay(0.05)
	tw.chain().tween_callback(star.queue_free)

func _spawn_ground_cracks(pos: Vector2) -> void:
	var crack := Polygon2D.new()
	crack.global_position = pos; crack.z_index = 6; crack.color = Color(0.08, 0.09, 0.12, 0.92)
	crack.polygon = PackedVector2Array([-72, -4, -26, -10, 0, -2, 34, -12, 78, -2, 38, 12, -4, 18, -42, 10])
	add_child(crack)
	var tw: Tween = crack.create_tween()
	tw.tween_interval(0.95); tw.tween_property(crack, "modulate:a", 0.0, 0.45); tw.tween_callback(crack.queue_free)

## Guard / shield break: cyan shards (the burst) plus cyan streaks and a cold flare.
func _break_fx(pos: Vector2, streak_count: int) -> void:
	ClashVfx.streaks(self, pos, streak_count, 70.0, 190.0, 300.0, Color(0.6, 0.96, 1.0), 0.34)
	VfxKit.flare(self, pos, Color(0.7, 0.97, 1.0), 170.0, 0.26)


func _make_pixel_tex(sz: int, diamond: bool) -> ImageTexture:
	var img: Image = Image.create(sz, sz, false, Image.FORMAT_RGBA8)
	if not diamond:
		img.fill(Color.WHITE)
	else:
		var mid: float = float(sz - 1) * 0.5
		for y: int in range(sz):
			for x: int in range(sz):
				if absf(float(x) - mid) + absf(float(y) - mid) <= mid + 0.2:
					img.set_pixel(x, y, Color.WHITE)
	return ImageTexture.create_from_image(img)

func _bus() -> Node:
	var loop: MainLoop = Engine.get_main_loop()
	return (loop as SceneTree).root.get_node_or_null("EventBus") if loop is SceneTree else null
