class_name AirCounter
extends RefCounted
## The counter from the air (a rig with the clip "counter_air"): when the dodge that ends the enemy's combo took the hero off the ground (the
## hit's "graveDodge"), and the counter is earned as usual, he does not come down first. He goes on up, hangs, leaning at the enemy, and drops on
## it blade first; a hero who fights from her place (rig.json "counter_air" {"home"}) strikes from up there and sinks back. The FSM's clock is the plain
## counter's: the blow lands COUNTER_LEAD_MS + COUNTER_IMPACT_MS after the press, on the clip's own beats, and the sheets are the layers
## "counter_air_<unit id>" of data/karma_fx.json.

const FLAG: StringName = &"dodged_up"   # set by the leap of a dodge (VeyrathGraveHud), read once by the counter that follows it
const CLIP: String = "counter_air"
const UP_SEC: float = 0.20
const LAYERS_SEC: float = float(BattleFSM.COUNTER_LEAD_MS) / 1000.0
const DIVE_SEC: float = 0.475
const LAND_SEC: float = 0.54
const LEAVE_SEC: float = 0.84
const HEIGHT: float = 375.0   # rig.json "counter_air": {"height", "leave", "home" (s: she stays up there and sinks back between the two)}
const FLOAT_PX: float = 18.0


static func ready(actor: UnitActor) -> bool:
	var up: bool = actor.has_meta(FLAG)
	actor.remove_meta(FLAG)
	return up and actor.rig_view() != null and actor.rig_view().rig.has_anim(CLIP)


static func play(actor: UnitActor, enemy: UnitActor) -> void:
	var meta: Dictionary = actor.rig_view().rig.meta
	var home: Vector2 = actor._home_pos
	var a: Dictionary = meta.get("counter_air", {}) as Dictionary
	var high: float = float(a.get("height", HEIGHT))
	var top: Vector2 = home + Vector2(0.0, -high)
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	actor.position = home
	actor.set_pose(CLIP)
	VfxKit.later(actor, LAYERS_SEC, func() -> void:
		if is_instance_valid(enemy) and actor.current_pose == CLIP: HeroStateFx.counter_layers(actor, enemy, "counter_air_"), false)   # on the plain counter's beats
	var sh: Node2D = actor.get_node_or_null("VisualRoot/Shadow") as Node2D   # it stays on the floor, smaller the higher he is
	var rest: Array = [sh.position, sh.scale] if sh != null else []
	if sh != null: actor.set_meta(&"shadow_rest", rest)
	var move: Callable = _cast(actor, home, top, a) if a.has("home") else _strike(actor, enemy, home, top)
	var last: float = float(a.get("home", LAND_SEC))
	tw.tween_method(func(t: float) -> void:
		move.call(t)
		if sh != null:
			var up: float = home.y - actor.position.y
			sh.position = (rest[0] as Vector2) + Vector2(0.0, up / maxf(0.01, actor.visual_root.scale.y))
			sh.scale = (rest[1] as Vector2) * (1.0 - 0.45 * clampf(up / high, 0.0, 1.0)), 0.0, last, last)
	tw.tween_callback(func() -> void:
		move.call(last)
		if sh != null: sh.position = rest[0]; sh.scale = rest[1])
	if a.has("home"):
		tw.tween_interval(maxf(0.01, actor.rig_view().rig.duration(CLIP) - last))
		tw.tween_callback(actor.return_to_home.bind(0.1))
		return
	tw.tween_interval(LEAVE_SEC - LAND_SEC)
	if not meta.has("parry_front") and not meta.has("counter_front"): tw.tween_callback(actor.set.bind("z_index", 0))   # the others: HeroStateFx puts it back at idle
	tw.tween_callback(actor.return_to_home.bind(0.22))


## Up and hanging, drifting a little higher until he drops.
static func _hang(t: float, home: Vector2, top: Vector2) -> Vector2:
	var u: float = clampf(t / UP_SEC, 0.0, 1.0)
	return home.lerp(top, 1.0 - (1.0 - u) * (1.0 - u)) + Vector2(0.0, -FLOAT_PX * smoothstep(UP_SEC, DIVE_SEC, t))


static func _cast(actor: UnitActor, home: Vector2, top: Vector2, a: Dictionary) -> Callable:
	return func(t: float) -> void:
		actor.position = _hang(t, home, top).lerp(home, smoothstep(float(a["leave"]), float(a["home"]), t))


static func _strike(actor: UnitActor, enemy: UnitActor, home: Vector2, top: Vector2) -> Callable:
	var meta: Dictionary = actor.rig_view().rig.meta
	var reach: float = float((meta.get("counter_step", [0.0, 0.0, 196.0]) as Array)[2])
	var ghost: Dictionary = (meta.get("counter_trail", {}) as Dictionary).get("dashGhost", {}) as Dictionary
	var road: Dictionary = {"ghosts": 0}
	return func(t: float) -> void:
		if t < DIVE_SEC:
			actor.position = _hang(t, home, top)
			return
		if not road.has("to"):   # where the enemy is now
			road["to"] = Vector2(enemy.position.x - reach if is_instance_valid(enemy) else home.x, home.y); road["ghosts"] = 1; actor.z_index = 1
		_dive(actor, enemy, top + Vector2(0.0, -FLOAT_PX), road, minf(1.0, (t - DIVE_SEC) / (LAND_SEC - DIVE_SEC)), ghost)


## Down the slant, faster and faster, with the plain counter's afterimages left along the way he fell.
static func _dive(actor: UnitActor, enemy: UnitActor, from: Vector2, road: Dictionary, k: float, ghost: Dictionary) -> void:
	var to: Vector2 = road["to"]
	var at: Vector2 = from.lerp(to, k * k)
	if not ghost.is_empty() and is_instance_valid(enemy):
		var snap: Dictionary = actor.frame_snapshot()
		var here: Vector2 = actor.position
		var every: float = float(ghost.get("every", 58.0)) * 2.4
		while from.distance_to(at) >= every * float(road["ghosts"]):
			var spot: Vector2 = from.move_toward(to, every * float(road["ghosts"]))
			var s: Dictionary = snap.duplicate()
			s["pos"] = (snap.get("pos", actor.global_position) as Vector2) + spot - here
			UnitGhost.crisp(actor, s, actor.global_position.x, DashTrail._col(ghost.get("body", [0.48, 0.05, 0.09, 0.3])), DashTrail._col(ghost.get("rim", [0.96, 0.38, 0.15, 0.75])),
				float(actor.rig_view().rig.meta.get("grid", 1)), lerpf(0.04, 0.12, from.distance_to(spot) / from.distance_to(to)), enemy)
			road["ghosts"] = int(road["ghosts"]) + 1
	actor.position = at
