class_name SkillMotion
extends RefCounted
## How the hero's body moves for skills that are not "dash to the enemy and strike": a pierce through the enemy (`motion: "pierce"`, Địa Ngục Xung Kích) and a shadow step to the
## enemy's back (`motion: "shadow_step"`, U Minh Bộ). Anything else (including no `motion`) is the usual dash and strike. One tween owned by the actor (adopt_action_tween), the pose comes
## from the skill's rig clip (`anim`). The FSM's impact lands 0.34 s into the action; both sequences put the blow there.

const IMPACT_SEC: float = 0.34
const SMOKE: Color = Color(0.20, 0.05, 0.07)


static func play(actor: UnitActor, enemy: UnitActor, skill: Dictionary, stay_behind: bool = false) -> void:
	KarmaVfxEx.start(actor, enemy, skill)   # the second half of the kit is timed from here (no-op for other skills)
	match str(skill.get("motion", "")):
		"stay": _stay(actor, str(skill.get("anim", "strike")))
		"lunge": _lunge(actor, enemy, str(skill.get("anim", "strike")))
		"pierce": _pierce(actor, enemy, str(skill.get("anim", "strike")))
		"shadow_step": _shadow_step(actor, enemy, str(skill.get("anim", "strike")), stay_behind)
		"execute": _execute(actor, enemy, str(skill.get("anim", "strike")))
		_: actor.play_attack_dash(enemy.position.x, false, str(skill.get("anim", "strike")))


## Plays the skill's clip on the spot (wave, pyre, absorb, mark, realm): no dash, the clip is the whole action (0.85 s) and ends back at the idle pose.
static func _stay(actor: UnitActor, clip: String) -> void:
	actor.set_pose(clip)
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(0.85)
	tw.tween_callback(actor.return_to_home.bind(0.05))


## Sink low with the katana drawn down behind him (the clip), spring to the enemy and stop in front of him as the cut rises (Nghịch Lân Phản Trảm); slide home afterwards.
static func _lunge(actor: UnitActor, enemy: UnitActor, clip: String) -> void:
	actor.set_pose(clip)
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(0.16)
	tw.tween_callback(actor.spawn_afterimage_trail.bind(4, 0.022, Color(1.0, 0.42, 0.12, 0.6)))
	tw.tween_property(actor, "position:x", enemy.position.x - 130.0, IMPACT_SEC - 0.20).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	tw.tween_interval(0.26)
	tw.tween_callback(actor.return_to_home.bind(0.3))


## Diêm La Trảm: the clip crouches and leaps; he flies at the staggered enemy and the falling chop lands in front of it (ExecutionVfx draws the cut); held, then home.
static func _execute(actor: UnitActor, enemy: UnitActor, clip: String) -> void:
	actor.set_pose(clip)
	ExecutionVfx.start(actor, enemy)
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(0.07)
	tw.tween_callback(actor.spawn_afterimage_trail.bind(5, 0.03, Color(0.95, 0.16, 0.20, 0.7)))
	tw.tween_property(actor, "position:x", enemy.position.x - 190.0, IMPACT_SEC - 0.07).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_interval(0.34)
	tw.tween_callback(actor.return_to_home.bind(0.3))


## Crouch with the katana drawn back (the clip), then burst through the enemy and stop behind it; slide back home afterwards.
static func _pierce(actor: UnitActor, enemy: UnitActor, clip: String) -> void:
	actor.set_pose(clip)
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(0.14)
	tw.tween_callback(actor.spawn_afterimage_trail.bind(5, 0.022, Color(1.0, 0.42, 0.12, 0.72)))
	tw.tween_property(actor, "position:x", enemy.position.x + 150.0, IMPACT_SEC - 0.14).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	tw.tween_interval(0.22)
	tw.tween_callback(actor.return_to_home.bind(0.3))


## Crouch, vanish in dark smoke, reappear behind the enemy facing it (the sprite is flipped), stab; vanish again and come back home.
## stay_behind: the enemy answers at once (EnemyMoves reaction), so he stays there; shadow_home takes him back when it is over.
static func _shadow_step(actor: UnitActor, enemy: UnitActor, clip: String, stay_behind: bool = false) -> void:
	actor.set_pose(clip)
	var home_x: float = actor.position.x
	var face: float = absf(actor.visual_root.scale.x)
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(0.12)
	tw.tween_callback(_smoke.bind(actor))
	tw.tween_property(actor.visual_root, "modulate:a", 0.0, 0.07)
	tw.tween_callback(func() -> void:
		actor.position.x = enemy.position.x + 150.0
		actor.visual_root.scale.x = -face)
	tw.tween_interval(0.06)
	tw.tween_callback(_smoke.bind(actor))
	tw.tween_property(actor.visual_root, "modulate:a", 1.0, 0.04)
	tw.tween_interval(IMPACT_SEC - 0.29 + 0.22)
	if stay_behind:
		tw.tween_callback(actor.set_pose.bind("idle"))
		actor.set_meta("shadow_home", [home_x, face])
		return
	tw.tween_property(actor.visual_root, "modulate:a", 0.0, 0.06)
	tw.tween_callback(func() -> void:
		actor.position.x = home_x
		actor.visual_root.scale.x = face
		actor.set_pose("idle"))
	tw.tween_property(actor.visual_root, "modulate:a", 1.0, 0.1)


## Back from behind the enemy after a reaction: vanish in smoke, reappear at home facing it again.
static func shadow_home(actor: UnitActor) -> void:
	if not actor.has_meta("shadow_home"):
		return
	var back: Array = actor.get_meta("shadow_home") as Array
	actor.remove_meta("shadow_home")
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_callback(_smoke.bind(actor))
	tw.tween_property(actor.visual_root, "modulate:a", 0.0, 0.06)
	tw.tween_callback(func() -> void:
		actor.position.x = float(back[0])
		actor.visual_root.scale.x = float(back[1])
		actor.set_pose("idle"))
	tw.tween_callback(_smoke.bind(actor))
	tw.tween_property(actor.visual_root, "modulate:a", 1.0, 0.1)


## He comes apart into dark smoke and red embers where he vanishes, and gathers out of the same where he appears.
static func _smoke(actor: UnitActor) -> void:
	if not is_instance_valid(actor):
		return
	var fx: Node2D = VfxKit.root(actor.get_parent(), actor.global_position, 0.9, 31)
	KarmaVfx.burst(fx, Vector2(0, -90), 28, Vector2(40.0, 190.0), 0.8, Vector2(5.0, 10.0), [Color(0.62, 0.1, 0.1), Color(0.3, 0.05, 0.07), Color(0.08, 0.02, 0.03, 0.0)], Vector2.UP, 150.0, Vector2(0.0, -30.0), Vector2(24.0, 70.0), 0.85)
	KarmaVfx.burst(fx, Vector2(0, -90), 12, Vector2(80.0, 260.0), 0.7, Vector2(3.0, 5.0), [Color(1.0, 0.7, 0.3), Color(1.0, 0.3, 0.1), Color(0.3, 0.03, 0.03, 0.0)], Vector2.UP, 150.0, Vector2(0.0, 40.0), Vector2(20.0, 60.0), 0.9)
	VfxKit.flare(fx, Vector2(0, -90), Color(0.9, 0.25, 0.2), 120.0, 0.24)
