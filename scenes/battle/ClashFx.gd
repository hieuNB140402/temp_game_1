class_name ClashFx
extends Node
## The "clash" beats: a parry and the counter that follows it. Freeze frame, vibration, camera shake and zoom punch, screen flash, spark spokes, a slow-motion tail
## and, for the counter, a heavy slash with a shove on the enemy. Everything that runs while Engine.time_scale is low uses real time (ignore_time_scale).
## Wired in BattleScene.tscn (node_paths!). BattleFSM delays the counter by COUNTER_LEAD_MS so this beat is seen; BattleJuiceController keeps the particles.

@export var camera: Camera2D
@export var hero_actor: UnitActor
@export var enemy_actor: UnitActor
@export var juice: BattleJuiceController

var last_contact: Vector2 = Vector2.ZERO   # where the last parry's blades met (read by tests)
var _counter: bool = false
var _token: int = 0
var _state: int = 0   # the FSM's, and how many cues the enemy has given: the recoil comes a beat after the parry, when both may have moved on
var _cues: int = 0
var _vib_until: int = 0
var _vib_amp: float = 0.0
var _flash: ColorRect
var _zoom_tw: Tween


func _ready() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 30
	add_child(layer)
	_flash = ColorRect.new()
	_flash.color = Color(1, 1, 1, 0)
	_flash.visible = false   # a clear sheet costs the phone as much as a white one: it is there for the flash only
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	layer.add_child(_flash)
	var bus: Node = get_node_or_null("/root/EventBus")
	if bus != null:
		bus.connect("defense_resolved", _on_defense_resolved)
		bus.connect("player_action_started", _on_action_started)
		bus.connect("player_action_impact", _on_impact)
		bus.connect("battle_state_changed", func(s: int) -> void: _state = s)
		bus.connect("enemy_telegraph_cue", func(_p: bool, _ms: int) -> void: _cues += 1)


func _exit_tree() -> void:
	_token += 1   # a running time beat must not set a slow time scale again after the battle is gone
	Engine.time_scale = 1.0


func _process(_delta: float) -> void:
	if _vib_amp <= 0.0:
		return
	var live: bool = Time.get_ticks_msec() < _vib_until
	for a: UnitActor in [hero_actor, enemy_actor]:
		if a != null:
			a.visual_root.position.x = randf_range(-_vib_amp, _vib_amp) * (0.5 if a == hero_actor else 1.0) if live else 0.0
	if not live:
		_vib_amp = 0.0


func _on_defense_resolved(result: String, _damage: int) -> void:
	if result == "PERFECT_PARRY" or result == "PARRY":
		_parry(result == "PERFECT_PARRY")


func _on_action_started(_n: String, is_counter: bool) -> void:
	_counter = is_counter
	if is_counter and _rig_counter():
		_chop_smear(float(BattleFSM.COUNTER_LEAD_MS) / 1000.0 + BattleThemeHelper.COUNTER_CHOP_SEC + 0.015)


func _rig_counter() -> bool:
	var rig_view: Variant = hero_actor.get("_rig") if hero_actor != null else null
	return rig_view != null and (rig_view as RigView).rig.has_anim("counter")


## The smear that follows the blade over the top and down through the enemy: the path comes from the rig's `counter` clip (anims.counter.sweep, baked by tools/rig/sample_sweep.gd).
## It runs on the actor's own (time-scaled) timeline, so it lines up with the chop.
func _chop_smear(delay: float) -> void:
	await get_tree().create_timer(delay).timeout
	if not is_inside_tree():
		return
	var rv: RigView = hero_actor.get("_rig") as RigView if hero_actor != null else null
	if rv == null or enemy_actor == null or not _counter:
		return
	var data: Dictionary = (rv.rig.meta.get("anims", {}) as Dictionary).get("counter", {}).get("sweep", {})
	if data.is_empty():
		return
	var lunge: float = maxf(0.0, enemy_actor.global_position.x - BattleThemeHelper.COUNTER_REACH - hero_actor.global_position.x)
	ClashVfx.sweep(get_parent(), rv, data, float(data["dt"]) * float((data["tip"] as Array).size() - 1), lunge)


func _on_impact(_skill: String, _damage: int, _crit: bool) -> void:
	if _counter:
		_counter = false
		_counter_hit()


## Where the blades meet: on the katana (40% up from the hilt, where it crosses the enemy's weapon), once the parry stroke has put it there.
func _contact_point() -> Vector2:
	var rig_view: Variant = hero_actor.get("_rig")
	if rig_view != null and ((rig_view as RigView).rig.meta.get("fx_points", {}) as Dictionary).has("contact"): return (rig_view as RigView).point_world("contact")   # a staff has no blade
	if rig_view != null and (rig_view as RigView).rig.current == "parry":
		return (rig_view as RigView).blade_world(0.4)
	return hero_actor.global_position + Vector2(110.0, -175.0)


func _parry(perfect: bool) -> void:
	if hero_actor == null or enemy_actor == null:
		return
	var cues: int = _cues
	var met: String = _parried_clip()
	# The scoop plays at full speed first (UnitActor.CLASH_LEAD_SEC); the beat starts when the blades meet, so the frame that freezes shows the katana at the contact.
	await get_tree().create_timer(UnitActor.CLASH_LEAD_SEC, true, false, true).timeout
	if not is_inside_tree():
		return
	var p: Vector2 = _contact_point()
	last_contact = p
	var host: Node = get_parent()
	var gold := Color(1.0, 0.86, 0.45)
	if juice != null:
		juice._spawn_parry_flash(p)
		juice.request_shake(24.0 if perfect else 15.0, 0.30 if perfect else 0.2)
	ClashVfx.streaks(host, p, 30 if perfect else 18, 70.0, 210.0, 330.0 if perfect else 240.0, Color(1.0, 0.95, 0.7), 0.34)
	ClashVfx.streaks(host, p, 12 if perfect else 6, 40.0, 110.0, 170.0, gold, 0.28)
	VfxKit.flare(host, p, Color(1.0, 0.92, 0.62), 230.0 if perfect else 150.0, 0.22)
	if perfect:
		VfxKit.flare(host, p, Color(0.85, 0.97, 1.0), 150.0, 0.18, deg_to_rad(45.0))   # a second, diagonal flare makes it a star
	ClashVfx.embers(host, p, 26 if perfect else 14, Color(1.0, 0.93, 0.6))
	_flash_screen(Color(1.0, 0.95, 0.82), 0.26 if perfect else 0.16, 0.16)
	_zoom_punch(p, 1.085 if perfect else 1.04, 0.13 if perfect else 0.08, 0.5)
	enemy_actor.trigger_hit_flash()   # only the enemy whitens: the hero and his katana stay readable in the freeze
	_vibrate(0.18 if perfect else 0.12, 5.0 if perfect else 3.0)
	var freeze: float = 0.13 if perfect else 0.08
	_time_beat(freeze, 0.02, 0.30 if perfect else 0.45, 0.26 if perfect else 0.16)
	await get_tree().create_timer(freeze, true, false, true).timeout   # the enemy keeps its strike pose (weapon on the katana) through the freeze, then is thrown back
	if not is_inside_tree():
		return
	ClashVfx.streaks(host, p, 14, 50.0, 150.0, 220.0, Color(1.0, 0.78, 0.38), 0.4, -PI * 0.5, PI)   # the lingering wave: sparks thrown up as the weapon is knocked aside
	if enemy_actor == null or _steady() or enemy_actor.current_pose == "defeated" or _cues != cues: return   # already closing in for the next hit: that move stands
	if _state == BattleFSM.State.ENEMY_HIT_RESOLVE and enemy_actor.rig_view() != null: UnitStance.knock(enemy_actor, met); return   # the combo goes on
	enemy_actor.play_clash_recoil(not _state in [BattleFSM.State.ENEMY_HIT_RESOLVE, BattleFSM.State.PLAYER_COUNTERATTACK])


## The clip whose blow was parried: the hit's own, for a late parry finds the enemy already swinging the next one. A blow without one: what he plays.
func _parried_clip() -> String:
	var hud: BattleHUD = get_parent().get_node_or_null("HUD") as BattleHUD
	if hud == null or hud.fsm == null: return enemy_actor.current_pose
	var hits: Array = hud.fsm.active_attack.get("hits", []) as Array
	var i: int = hud.fsm.hit_index
	var clip: String = str((hits[i] as Dictionary).get("clip", hud.fsm.active_attack.get("clip", "") if i == 0 else "")) if i < hits.size() else ""
	return clip if not clip.is_empty() else enemy_actor.current_pose


## A caster in the middle of a volley (rig.json clip "steady": the Kobold Mage): only his fire met the blade, so he keeps casting.
func _steady() -> bool:
	var rv: RigView = enemy_actor.rig_view()
	return rv != null and rv.rig.is_steady()


func _counter_hit() -> void:
	if enemy_actor == null:
		return
	var p: Vector2 = enemy_actor.global_position + Vector2(-45.0, -150.0)
	if not _rig_counter():   # heroes without a rig clip keep the old diagonal slash
		_slash(p)
		_spokes(p, 16, 230.0, Color(1.0, 0.82, 0.5))
		VfxKit.flare(get_parent(), p, Color(1.0, 0.8, 0.5), 200.0, 0.24)
	else:
		_chop_impact(get_parent(), p)
	if juice != null:
		juice.request_shake(40.0, 0.5)
	_flash_screen(Color(1.0, 0.96, 0.88), 0.45, 0.07)
	_zoom_punch((p + hero_actor.global_position + Vector2(0.0, -150.0)) * 0.5, 1.1, 0.22, 0.65)
	enemy_actor.trigger_hit_flash()
	_shove(enemy_actor)
	_vibrate(0.24, 6.0)
	_time_beat(0.22, 0.02, 0.30, 0.38)


## The overhead chop lands: a burst thrown down and forward, ground sparks, dust and a crack, and the enemy is slammed down (squash).
func _chop_impact(host: Node, p: Vector2) -> void:
	var feet: Vector2 = enemy_actor.global_position + Vector2(-20.0, 6.0)
	ClashVfx.streaks(host, p, 34, 80.0, 260.0, 380.0, Color(1.0, 0.9, 0.55), 0.36, deg_to_rad(40.0), deg_to_rad(150.0))
	ClashVfx.streaks(host, p, 12, 60.0, 160.0, 230.0, Color(1.0, 0.5, 0.18), 0.3)
	VfxKit.flare(host, p, Color(1.0, 0.9, 0.6), 250.0, 0.26)
	ClashVfx.streaks(host, feet, 12, 70.0, 220.0, 400.0, Color(1.0, 0.78, 0.42), 0.32, 0.0, 0.35)   # sparks race along the ground, right ...
	ClashVfx.streaks(host, feet, 12, 70.0, 220.0, 400.0, Color(1.0, 0.78, 0.42), 0.32, PI, 0.35)   # ... and left
	ClashVfx.embers(host, p, 34, Color(1.0, 0.85, 0.45))
	ClashVfx.dust(host, feet, 22)
	if juice != null:
		juice._spawn_ground_cracks(feet)
	var tw: Tween = enemy_actor.visual_root.create_tween().set_ignore_time_scale(true)
	var base: Vector2 = enemy_actor.visual_root.scale   # squash relative to the unit's own size (a boss is 1.16x, a rig may carry a "display" size)
	tw.tween_property(enemy_actor.visual_root, "scale", base * Vector2(1.16, 0.82), 0.05).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_property(enemy_actor.visual_root, "scale", base, 0.45).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


## Freeze frame (real seconds, near-zero time scale) then a slow-motion tail that eases back to normal speed.
func _time_beat(freeze: float, freeze_scale: float, slow_scale: float, slow_secs: float) -> void:
	_token += 1
	var tok: int = _token
	Engine.time_scale = freeze_scale
	await get_tree().create_timer(freeze, true, false, true).timeout
	if tok != _token or not is_inside_tree():
		return
	var t0: int = Time.get_ticks_msec()
	while tok == _token:
		var k: float = float(Time.get_ticks_msec() - t0) / 1000.0 / slow_secs
		if k >= 1.0:
			break
		Engine.time_scale = lerpf(slow_scale, 1.0, k * k)
		await get_tree().process_frame
		if not is_inside_tree():
			return
	if tok == _token:
		Engine.time_scale = 1.0


func _vibrate(secs: float, amp: float) -> void:
	_vib_until = Time.get_ticks_msec() + int(secs * 1000.0)
	_vib_amp = amp


func _flash_screen(col: Color, alpha: float, secs: float) -> void:
	_flash.color = Color(col, alpha); _flash.visible = true
	var tw: Tween = create_tween().set_ignore_time_scale(true)
	tw.tween_property(_flash, "color:a", 0.0, secs).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func() -> void: _flash.visible = _flash.color.a > 0.0)


## Camera punches in towards the clash point, holds through the freeze, then eases back.
func _zoom_punch(p: Vector2, zoom: float, hold: float, out_secs: float) -> void:
	if camera == null:
		return
	# the home is where the responsive layout put the camera for this screen (1080x2160 on an 18:9 phone), read at the
	# moment of the punch: a value kept from _ready (before the layout ran) left the view shifted after every parry
	var home: Vector2 = camera.get_meta(&"home", camera.get_viewport_rect().size * 0.5) as Vector2
	if _zoom_tw != null and _zoom_tw.is_valid():
		_zoom_tw.kill()   # a counter punch right after a parry punch: one tween owns the camera
	var tw: Tween = create_tween().set_ignore_time_scale(true).set_parallel(true)
	_zoom_tw = tw
	tw.tween_property(camera, "zoom", Vector2(zoom, zoom), 0.05).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_property(camera, "position", home + (p - home) * 0.12, 0.05)
	tw.chain().tween_interval(hold)
	tw.chain().tween_property(camera, "zoom", Vector2.ONE, out_secs).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(camera, "position", home, out_secs).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


## Radial speed lines bursting from the clash point.
func _spokes(p: Vector2, count: int, length: float, col: Color) -> void:
	var root := Node2D.new()
	root.position = p
	root.z_index = 60
	get_parent().add_child(root)
	for i: int in range(count):
		var line := Line2D.new()
		var a: float = TAU * float(i) / float(count) + randf_range(-0.12, 0.12)
		var d := Vector2(cos(a), sin(a))
		var r0: float = randf_range(0.18, 0.32) * length
		line.points = PackedVector2Array([d * r0, d * length * randf_range(0.7, 1.0)])
		line.width = randf_range(3.0, 7.0)
		line.default_color = col
		root.add_child(line)
	root.scale = Vector2(0.45, 0.45)
	var tw: Tween = root.create_tween().set_ignore_time_scale(true).set_parallel(true)
	tw.tween_property(root, "scale", Vector2(1.25, 1.25), 0.22).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_property(root, "modulate:a", 0.0, 0.26).set_delay(0.06)
	tw.chain().tween_callback(root.queue_free)


## The counter's decisive slash: a bright lens-shaped streak across the enemy (glow + white core).
func _slash(p: Vector2) -> void:
	var root := Node2D.new()
	root.position = p
	root.rotation = deg_to_rad(-28.0)
	root.z_index = 61
	get_parent().add_child(root)
	for spec: Array in [[270.0, 40.0, Color(1.0, 0.55, 0.16, 0.7)], [240.0, 15.0, Color(1.0, 1.0, 0.95, 1.0)]]:
		var poly := Polygon2D.new()
		var l: float = float(spec[0])
		var w: float = float(spec[1])
		poly.polygon = PackedVector2Array([Vector2(-l, 0.0), Vector2(0.0, -w), Vector2(l, 0.0), Vector2(0.0, w)])
		poly.color = spec[2] as Color
		root.add_child(poly)
	root.scale = Vector2(0.15, 1.0)
	var tw: Tween = root.create_tween().set_ignore_time_scale(true)
	tw.tween_property(root, "scale", Vector2(1.0, 1.0), 0.05).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_property(root, "modulate:a", 0.0, 0.3).set_delay(0.08)
	tw.tween_callback(root.queue_free)


## The enemy is thrown back and tilts, then settles.
func _shove(actor: UnitActor) -> void:
	var tw: Tween = actor.visual_root.create_tween().set_ignore_time_scale(true).set_parallel(true)
	tw.tween_property(actor.visual_root, "rotation", 0.16, 0.06).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.chain().tween_property(actor.visual_root, "rotation", 0.0, 0.5).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
