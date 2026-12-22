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
	var id: String = "state_%s_%s" % [actor.unit_id, clip_name]
	var host: Node = actor.get_parent().get_node_or_null("BattleJuiceController") if actor.get_parent() != null else null
	if host != null and not FxLayers.layers(id).is_empty():
		FxLayers.play(host, id, {"hero": actor.global_position, "hero_node": actor})


## How long the defeat card waits for a hero whose death is worth seeing (rig.json "ash"); 0 for the others.
static func death_secs(actor: UnitActor) -> float:
	var rv: RigView = actor.rig_view()
	return rv.rig.duration("defeated") + 0.1 if rv != null and rv.rig.meta.has("ash") else 0.0


## The counter of a hero who stays where he is: the "counter" clip on the spot, its layers sent across to the enemy.
static func counter(actor: UnitActor, enemy: UnitActor) -> bool:
	var rv: RigView = actor.rig_view()
	if rv == null or not bool(rv.rig.meta.get("ranged", false)): return false
	actor.set_pose("counter")
	var host: Node = actor.get_parent().get_node_or_null("BattleJuiceController")
	if host != null:
		FxLayers.play(host, "counter_" + actor.unit_id, {"hero": actor.global_position, "enemy": enemy.global_position, "hero_node": actor, "enemy_node": enemy})
	var tw: Tween = actor.create_tween()
	actor.adopt_action_tween(tw)
	tw.tween_interval(rv.rig.duration("counter"))
	tw.tween_callback(actor.return_to_home.bind(0.1))
	return true
