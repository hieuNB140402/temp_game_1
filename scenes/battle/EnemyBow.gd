class_name EnemyBow
extends Node
## An enemy taller than the hero's reach is hauled down by the neck: he bends at his waist until his neck is where the hand holds it (Valeria's Blood Harvest).
## skills.json "bow": {"grip": [x, height] of the hand, px from where he stands at home, "way": [[s, 0..1], ...] how far down he is}. The angle is worked out for each enemy from
## his own rig (the joints "torso" and "head"); one whose neck is already in reach stays as he is. One that hovers is dragged lower as well.
## The turn lies on top of whatever clip he plays, so it runs after the rig and takes itself off again.

const DEEPEST: float = 56.0   # degrees
const BELLY: float = 0.5
const NEAR: float = 14.0      # px: a neck that much too high still looks held
const HEADS: Array[String] = ["s_head", "head", "sun"]
const TRUNKS: Array[String] = ["s_torso", "torso"]
const HOVERS: Dictionary = {"enemy_azkarn": 64.0, "enemy_welltaster": 40.0, "enemy_eclipse_cantor": 30.0, "enemy_syzareth": 26.0}   # px he can be dragged down before he is on the floor
const HANGS: Array[String] = ["arm", "upper", "cape", "cast", "free", "shoulder", "scarf"]
const SETTLES: float = 12.0   # px anyone else gives in the knees

var _who: UnitActor
var _way: Array = []
var _grip := Vector2.ZERO
var _t: float = 0.0
var _trunk: Node2D
var _belly: Node2D            # under the trunk, for those made of two pieces: it takes half as much again
var _head: Node2D
var _hung: Array[Node2D] = []   # his arms and cloak: they hang straight down from the bent back
var _turn: float = 0.0        # radians, in the trunk's own space, once solved
var _shift := Vector2.ZERO
var _solved: bool = false
var _set: Dictionary = {}     # joint -> [its angle from the clip, the angle given to it]


static func open(enemy: UnitActor, skill: Dictionary) -> void:
	var d: Dictionary = skill.get("bow", {}) as Dictionary
	var rv: RigView = enemy.rig_view()
	if d.is_empty() or rv == null or rv.rig == null: return
	var n := EnemyBow.new()
	n._who = enemy
	n._way = d.get("way", []) as Array
	var g: Array = d.get("grip", [0, 0]) as Array
	n._grip = Vector2(float(g[0]), float(g[1]))
	n._trunk = _first(rv.rig, TRUNKS)
	n._head = _first(rv.rig, HEADS)
	n._belly = rv.rig.joint("belly")
	if n._way.size() < 2 or n._trunk == null or n._head == null:
		n.free()
		return
	for part: String in rv.rig._joints.keys():
		if rv.rig.joint(part).get_parent() != n._trunk or part.begins_with("wing"): continue
		for h: String in HANGS:
			if part.contains(h):
				n._hung.append(rv.rig.joint(part))
				break
	n.process_priority = 50
	enemy.add_child(n)


## What the bend adds to the enemy's place (HeroStateFx.push_enemy), so that his neck and not his feet stays by the hand.
static func shift(enemy: UnitActor) -> Vector2:
	return enemy.get_meta(&"bowed", Vector2.ZERO) as Vector2


static func _first(rig: CutoutRig, names: Array[String]) -> Node2D:
	for n: String in names:
		if rig.joint(n) != null: return rig.joint(n)
	return null


func _process(delta: float) -> void:
	_t += delta
	var u: float = SkillMotion._along(_way, _t)
	if u > 0.0 and not _solved: _solve()
	if _solved:
		_bend(_trunk, _turn * u)
		if _belly != null: _bend(_belly, _turn * BELLY * u)
		_bend(_head, -_turn * (0.45 if _belly == null else 0.8) * u)   # held by the throat, his face stays up towards hers
		for j: Node2D in _hung: _bend(j, -_turn * (0.85 if _belly == null else 1.3) * u)
		_who.set_meta(&"bowed", _shift * u)
	if _t >= float((_way[-1] as Array)[0]): queue_free()


func _exit_tree() -> void:
	for j: Node2D in _set.keys():
		if is_instance_valid(j) and is_equal_approx(j.rotation, (_set[j] as Array)[1]): j.rotation = (_set[j] as Array)[0]
	if is_instance_valid(_who): _who.remove_meta(&"bowed")


## The clip writes a joint only when it moves: an angle still as it was left is not the clip's.
func _bend(j: Node2D, by: float) -> void:
	var was: float = j.rotation
	if _set.has(j) and is_equal_approx(was, (_set[j] as Array)[1]): was = (_set[j] as Array)[0]
	j.rotation = was + by
	_set[j] = [was, j.rotation]


func _solve() -> void:
	_solved = true
	var home: Vector2 = _who._home_pos
	var here: Vector2 = _who.global_position - _who.position + home   # as he stands at home
	var view: Sprite2D = _who.rig_view().view   # the rig is drawn in a small picture of its own
	var away: Vector2 = here - _who.global_position
	var goal: Vector2 = here + Vector2(_grip.x, -_grip.y)
	if _neck(view).y + away.y > goal.y - NEAR:   # low enough already: only not with his head behind hers
		_shift.x = clampf(goal.x - 30.0 - _neck(view).x - away.x, 0.0, 90.0)
		return
	var rest: Array[float] = [_trunk.rotation, _belly.rotation if _belly != null else 0.0]
	var side: float = signf((_trunk.get_parent() as Node2D).global_transform.determinant() * view.global_transform.determinant())
	var deg: float = 0.0
	var neck: Vector2 = _neck(view)
	while deg < DEEPEST and neck.y + away.y < goal.y:
		deg += 1.0
		_turn = -deg_to_rad(deg) * side
		_trunk.rotation = rest[0] + _turn
		if _belly != null: _belly.rotation = rest[1] + _turn * BELLY
		neck = _neck(view)
	_trunk.rotation = rest[0]
	if _belly != null: _belly.rotation = rest[1]
	neck += away
	_shift = Vector2(clampf(goal.x - neck.x, -40.0, 140.0), clampf(goal.y - neck.y, 0.0, float(HOVERS.get(_who.unit_id, SETTLES))))


func _neck(view: Sprite2D) -> Vector2:
	return view.to_global(_head.global_position + view.offset)
