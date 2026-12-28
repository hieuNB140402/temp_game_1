class_name UnitStance
extends RefCounted
## Keeps a fighter on its feet and in its place when one motion cuts another short (UnitActor, EnemyMoveDirector, ClashFx, BattleHUD).
## land: a leap or hop that is cut (a second press, a hit) lets the hero drop to the floor of his place instead of leaving him in the air.
## own_blow / wounded: an enemy hurt while it is attacking (a reflected blow) flashes and keeps its step; it is not thrown home in the middle of a combo.
## knock: a parry inside a combo rocks the enemy back a little and lets it step in again, so the next blow comes from its proper distance.
## slide / stop_slide: a blow that drives the enemy back (HeroStateFx.push_enemy) gives way when the enemy starts its own walk.

const KNOCK_PX: float = 60.0
const KNOCK_OUT_SEC: float = 0.08
const KNOCK_BACK_SEC: float = 0.16
const FALL_PX_SEC: float = 1100.0


## The motion that lifted the actor has ended: down to the floor at once (`snap`: the next motion sets the height itself), or in a short fall.
static func land(actor: UnitActor, snap: bool = false) -> void:
	if not actor.is_player: return   # an enemy's height is only ever moved by a sliding blow
	_drop(actor, &"fall")
	var up: float = absf(actor.position.y - actor._home_pos.y)
	if up < 0.5: return
	var sh: Node2D = actor.get_node_or_null("VisualRoot/Shadow") as Node2D
	if sh != null and actor.has_meta(&"shadow_rest"):   # a leap keeps the shadow on the floor (SkillMotion._leap)
		var rest: Array = actor.get_meta(&"shadow_rest") as Array
		sh.position = rest[0]; sh.scale = rest[1]
	if snap or not actor.is_inside_tree():
		actor.position.y = actor._home_pos.y
		return
	var tw: Tween = actor.create_tween()
	tw.tween_property(actor, "position:y", actor._home_pos.y, clampf(up / FALL_PX_SEC, 0.04, 0.16)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	actor.set_meta(&"fall", tw)


## An enemy loses HP: thrown back as usual, but in its own attack it only flashes.
static func wounded(enemy: UnitActor, state: int) -> void:
	if state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE] and enemy.rig_view() != null: enemy.trigger_hit_flash()
	else: enemy.play_hurt()


## HP that no blow took (a rule of the place, StageToll): he winces where he stands, in the rule's colour, without the burst and sparks of a hit.
static func ache(who: UnitActor, tint: Color) -> void:
	who._kill_action_tween()
	var rig: CutoutRig = who.rig_view().rig if who.rig_view() != null else null
	if rig != null and who.rest_pose == "idle" and rig.has_anim("hurt"): who.current_pose = "hurt"; rig.play("hurt")
	else: who.set_pose("hurt")
	who.visual_root.modulate = tint
	who.create_tween().tween_property(who.visual_root, "modulate", Color.WHITE, 0.26)   # by itself: another move may cut the wince short
	who._action_tween = who.create_tween()
	who._action_tween.tween_callback(who.set_pose.bind("idle")).set_delay(0.24)


## A parry with more blows to come. `met`: the clip whose blow was parried; when the next blow's clip already plays, only the body is rocked.
static func knock(enemy: UnitActor, met: String) -> void:
	if enemy.has_meta(&"regain"):   # a flyer on a written path (EnemyMoveDirector "path") is rocked and finds its line again
		enemy.trigger_hit_flash()
		(enemy.get_meta(&"regain") as Callable).call()
		return
	var rig: CutoutRig = enemy.rig_view().rig if enemy.rig_view() != null else null
	var from: float = enemy.position.x
	var back: float = minf(from, float(enemy.get_meta(&"goal", from)))   # parried while still walking in: he ends where the walk led
	var tw: Tween = enemy.create_tween()
	enemy.adopt_action_tween(tw)
	if rig == null or rig.hold.is_empty() or not rig.playing or rig.current == met: enemy.set_pose("hurt")
	enemy.trigger_hit_flash()
	tw.tween_property(enemy, "position:x", minf(from + KNOCK_PX, maxf(from, enemy._home_pos.x)), KNOCK_OUT_SEC).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_property(enemy, "position:x", back, KNOCK_BACK_SEC).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(enemy.set_pose.bind("telegraph"))


static func slide(enemy: UnitActor, move: Callable, secs: float) -> void:
	var tw: Tween = enemy.create_tween()
	tw.tween_method(move, 0.0, secs, secs)
	var all: Array = enemy.get_meta(&"slides", []) as Array
	all = all.filter(func(t: Tween) -> bool: return t.is_valid())
	all.append(tw)
	enemy.set_meta(&"slides", all)


static func stop_slide(enemy: UnitActor) -> void:
	for tw: Tween in enemy.get_meta(&"slides", []) as Array:
		if tw.is_valid(): tw.kill()
	enemy.remove_meta(&"slides")
	enemy.position.y = enemy._home_pos.y


static func _drop(actor: UnitActor, key: StringName) -> void:
	if not actor.has_meta(key): return
	var tw: Tween = actor.get_meta(key) as Tween
	if tw != null and tw.is_valid(): tw.kill()
	actor.remove_meta(key)


## The next fight of a run: the hero who stands there already is not built anew (it took half of the picture in which the next enemy comes in). False: he must be.
static func stand_again(who: UnitActor, id: String, form: String) -> bool:
	var rv: RigView = who.rig_view()
	if rv == null or who.unit_id != id or who.current_pose == "defeated" or RigForm.worn(rv.rig) != form: return false
	who.rest_pose = "idle"; who.visual_root.scale = Vector2.ONE * float(rv.rig.meta.get("display", 1.0))
	who.set_pose("idle"); who.start_idle_breathing()
	return true
