class_name DashTrail
extends RefCounted
## What a pixel rig leaves along a dash (SkillMotion pierce): flat afterimages and fire on the stones, dropped by distance as he moves, so they
## stay under him however fast the dash is. Both come from the skill (data/skills.json): "dashGhost" {every, body, rim, life} and
## "dashFire" {fx (an id or a list), every, dy, px, z}; a ghost's life runs from life[0] (where he set off) to life[1] (where he stops) (an FxFlip sheet, art_src/hero_samurai64/fx/make_rush_fx.py).

var _actor: UnitActor
var _enemy: Node
var _host: Node
var _ghost: Dictionary
var _fire: Dictionary
var _next_ghost: float
var _next_fire: float
var _grid: float = 1.0
var _flip: bool = false
var _from: float
var _to: float


func _init(actor: UnitActor, skill: Dictionary, enemy: Node = null, to_x: float = 0.0) -> void:
	_actor = actor
	_from = actor.position.x
	_to = to_x
	_enemy = enemy
	_ghost = skill.get("dashGhost", {}) as Dictionary
	_fire = skill.get("dashFire", {}) as Dictionary
	_host = actor.get_parent().get_node_or_null("BattleJuiceController") if actor.get_parent() != null else null
	_next_ghost = actor.position.x + float(_ghost.get("every", 60.0)) * 0.5
	_next_fire = actor.position.x + float(_fire.get("every", 80.0)) * 0.5
	var rv: RigView = actor.rig_view()
	if rv != null:
		_grid = float(rv.rig.meta.get("grid", 1))


## Tween step: puts him at x and drops what he has passed since the last frame.
func move(x: float) -> void:
	if not is_instance_valid(_actor):
		return
	_actor.position.x = x
	var off: float = _actor.global_position.x - x   # local -> global
	if not _ghost.is_empty() and x >= _next_ghost:
		var snap: Dictionary = _actor.frame_snapshot()   # one copy of the frame for all the ghosts of this frame
		while x >= _next_ghost:
			var along: float = clampf((_next_ghost - _from) / maxf(1.0, _to - _from), 0.0, 1.0)   # the far ones go first: the trail shrinks back into him
			var life: Vector2 = _vec(_ghost.get("life", [0.06, 0.24]))
			UnitGhost.crisp(_actor, snap, _next_ghost + off, _col(_ghost.get("body", [0.48, 0.05, 0.09, 0.7])),
				_col(_ghost.get("rim", [0.96, 0.38, 0.15, 0.9])), _grid, lerpf(life.x, life.y, along), _enemy)
			_next_ghost += float(_ghost.get("every", 60.0))
	if not _fire.is_empty() and _host != null:
		while x >= _next_fire:
			var ids: Variant = _fire.get("fx", "")   # one sheet, or a list to pick from at random
			var fx_id: String = str((ids as Array).pick_random()) if ids is Array else str(ids)
			FxFlip.play(_host, fx_id, Vector2(_next_fire + off, _actor.global_position.y + float(_fire.get("dy", 0.0))),
				{"px": _fire.get("px", 4.0), "z": _fire.get("z", 33), "flip_x": _flip, "speed": randf_range(0.85, 1.15)})   # no two patches burn alike
			_flip = not _flip
			_next_fire += float(_fire.get("every", 80.0))


static func _vec(a: Variant) -> Vector2:
	if a is Array:
		return Vector2(float((a as Array)[0]), float((a as Array)[1]))
	return Vector2(float(a), float(a))


static func _col(a: Variant) -> Color:
	var v: Array = a as Array
	return Color(float(v[0]), float(v[1]), float(v[2]), float(v[3]) if v.size() > 3 else 1.0)
