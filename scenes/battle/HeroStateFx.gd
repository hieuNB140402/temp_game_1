class_name HeroStateFx
extends RefCounted
## The effects a hero's own state clips carry (hurt, parry_dodge, parry, defeated): the layers "state_<unit id>_<clip>" of data/karma_fx.json,
## and the counter of a hero who fights from his place (rig.json "ranged": true). Heroes without such layers are left as they are.


## UnitActor calls this whenever a hero's rig starts a clip.
static func clip(actor: UnitActor, clip_name: String) -> void:
	var rv: RigView = actor.rig_view()
	if rv == null: return
	if rv.rig.meta.has("ash"):   # nothing is left to throw a shadow
		var sh: CanvasItem = actor.get_node_or_null("VisualRoot/Shadow") as CanvasItem
		if sh != null:
			sh.modulate.a = 1.0
			if clip_name == "defeated": actor.create_tween().tween_property(sh, "modulate:a", 0.0, rv.rig.duration(clip_name))
	if rv.rig.meta.has("counter_front") and clip_name == "idle": actor.z_index = 0   # only the counter goes over the enemy (Aldric)
	if rv.rig.meta.has("parry_front") and clip_name in ["parry", "idle"]: actor.z_index = 1 if clip_name == "parry" else 0   # his blade is seen across the enemy's
	var id: String = "state_%s_%s" % [actor.unit_id, clip_name]
	var host: Node = actor.get_parent().get_node_or_null("BattleJuiceController") if actor.get_parent() != null else null
	if host != null and not FxLayers.layers(id).is_empty():
		FxLayers.play(host, id, {"hero": actor.global_position, "hero_node": actor})


## How long the defeat card waits for a hero whose death is worth seeing (rig.json "ash" or "death_shown"); 0 for the others.
static func death_secs(actor: UnitActor) -> float:
	var rv: RigView = actor.rig_view()
	return rv.rig.duration("defeated") + 0.1 if rv != null and (rv.rig.meta.has("ash") or rv.rig.meta.has("death_shown")) else 0.0


## What is left of a fallen fighter's death clip (s); 0 when it is over, cut short or he has none.
static func dying_secs(actor: UnitActor) -> float:
	var rv: RigView = actor.rig_view() if actor != null else null
	if rv == null or not actor.is_visible_in_tree() or rv.rig.current != "defeated" or not rv.rig.playing: return 0.0
	return maxf(0.0, rv.rig.duration("defeated") - rv.rig.time) + 0.03


## The counter of a hero who stays where he is: the "counter" clip on the spot, its layers sent across to the enemy.
static func counter(actor: UnitActor, enemy: UnitActor) -> bool:
	var rv: RigView = actor.rig_view()
	if rv == null or not bool(rv.rig.meta.get("ranged", false)): return false
	actor.set_pose("counter")
	counter_layers(actor, enemy)
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(rv.rig.duration("counter"))
	tw.tween_callback(actor.return_to_home.bind(0.1))
	return true


## The layers "counter_<unit id>" of a hero's counter ("counter_air_<unit id>" from the air), from where both stand as it starts.
static func counter_layers(actor: UnitActor, enemy: UnitActor, kind: String = "counter_") -> void:
	var host: Node = actor.get_parent().get_node_or_null("BattleJuiceController")
	if host != null:
		FxLayers.play(host, kind + actor.unit_id, {"hero": actor.global_position, "enemy": enemy.global_position, "hero_node": actor, "enemy_node": enemy})


## A blow that drives the enemy back over the stones and lets it step home (skills.json "push": [[s, screen px], ...], ending at 0 before its
## turn); "sink": the same downwards, a blow that beats it into the floor.
static func push_enemy(enemy: UnitActor, skill: Dictionary) -> void:
	var road: Array = skill.get("push", []) as Array
	if road.size() < 2: return
	EnemyBow.open(enemy, skill)
	var home: float = enemy._home_pos.x
	var secs: float = float((road[-1] as Array)[0])
	UnitStance.slide(enemy, func(t: float) -> void: enemy.position.x = home + SkillMotion._along(road, t) + EnemyBow.shift(enemy).x, secs)
	var sink: Array = skill.get("sink", []) as Array
	if sink.size() < 2: return
	var floor_y: float = enemy._home_pos.y
	var last: float = float((sink[-1] as Array)[0])
	UnitStance.slide(enemy, func(t: float) -> void: enemy.position.y = floor_y + SkillMotion._along(sink, t) + EnemyBow.shift(enemy).y, last)


## A sheet drawn on one of the rig's own pictures ("part": blade, shield_front, shield_back), on its art pixels: it turns and moves with that part.
static func on_part(actor: UnitActor, part: String, id: String, delay: float = 0.0) -> void:
	var rv: RigView = actor.rig_view() if is_instance_valid(actor) else null
	var pic: Sprite2D = rv.rig.sprite(part) if rv != null else null
	if pic == null or not FxFlip.available(id): return
	var spr: AnimatedSprite2D = FxFlip.play(pic, id, Vector2.ZERO, {"px": 6.0, "z": 0, "delay": delay})
	if spr != null: spr.position = pic.offset; spr.rotation = 0.0


## Not to be seen from ... to ... of the clip (skills.json "gone": Five-Point Gale, she is only wind and afterimages then). On its own tween: whatever stops the action, she is seen again.
## "front": [from, to] = over the split picture of the arena (WorldCut) and the light of the cut: he who cuts the world in two is not cut (The Last Heartbeat).
static func unseen(actor: UnitActor, skill: Dictionary) -> void:
	var front: Array = skill.get("front", []) as Array
	if front.size() == 2:
		var up: Tween = actor.create_tween()
		up.tween_interval(float(front[0]))
		up.tween_callback(actor.set.bind("z_index", 39))
		up.tween_interval(float(front[1]) - float(front[0]))
		up.tween_callback(actor.set.bind("z_index", 1))
	var span: Array = skill.get("gone", []) as Array
	if span.size() < 2: return
	var tw: Tween = actor.create_tween()
	tw.tween_interval(float(span[0]))
	tw.tween_callback(actor.visual_root.set_indexed.bind("modulate:a", 0.0))
	tw.tween_interval(float(span[1]) - float(span[0]))
	tw.tween_callback(actor.visual_root.set_indexed.bind("modulate:a", 1.0))


## Gone from there, back at home `secs` later (Hellrend: the skill's "pierce" {"blink": secs}); the flare on both spots is in the skill's layers.
static func blink_home(actor: UnitActor, tw: Tween, secs: float, gone_at: float) -> void:
	tw.tween_callback(func() -> void:
		actor.visual_root.modulate.a = 0.0
		var seen: Tween = actor.create_tween()   # its own tween: whatever stops the action, he is seen again
		seen.tween_interval(secs)
		seen.tween_callback(actor.visual_root.set_indexed.bind("modulate:a", 1.0)))
	tw.tween_interval(secs * 0.5)
	tw.tween_callback(func() -> void:
		actor.position.x = actor._home_pos.x
		actor.z_index = 0)
	tw.tween_interval(maxf(0.01, actor.rig_view().rig.duration(actor.current_pose) - gone_at - secs * 0.5))
	tw.tween_callback(actor.set_pose.bind("idle"))


## Home through the gate of hell (Hellrend: "pierce" {"gate": secs}): the pit opens and the hands take hold `leadOut` before he goes down (at the end of
## `hold`), he comes up out of the pit at home `gate` seconds after he began to sink, the sword still out, and sheathes it there (`home_pose`). The gate is Netherworld Step's ("shadowStep"), with the fields of `other` instead (Soulsever's burns blue).
static func gate_home(actor: UnitActor, tw: Tween, hold: float, up_after: float, home_pose: String, other: Dictionary = {}) -> void:
	var st: Dictionary = StepFx.cfg("shadowStep").merged(other, true)
	var secs: float = float(st.get("secs", 0.06))
	var early: float = minf(hold, float(st.get("leadOut", 0.13)))
	var wait: float = maxf(0.0, float(st.get("wake", 0.0)) - secs)
	tw.tween_interval(hold - early)
	tw.tween_callback(func() -> void: StepFx.shadow(actor, actor.global_position, st, true))
	tw.tween_interval(early)
	tw.tween_callback(func() -> void:
		StepFx.dissolve(actor, true, secs, st)
		StepFx.shadow(actor, Vector2(actor.global_position.x - actor.position.x + actor._home_pos.x, actor.global_position.y), st)
		var seen: Tween = actor.create_tween()   # its own tween: whatever stops the action, he is seen again
		seen.tween_interval(up_after)
		seen.tween_callback(StepFx.dissolve.bind(actor, false, secs, st)))
	tw.tween_interval(secs)
	tw.tween_callback(func() -> void:
		actor.position.x = actor._home_pos.x
		actor.z_index = 0
		if wait == 0.0: actor.set_pose(home_pose))
	if wait > 0.0:   # "wake" (s from the sinking): a slow gate, he comes up still low and his clip at home starts only when he is out of the pit
		tw.tween_interval(wait)
		tw.tween_callback(func() -> void: actor.set_pose(home_pose))
	tw.tween_interval(actor.rig_view().rig.duration(home_pose))
	tw.tween_callback(actor.set_pose.bind("idle"))
