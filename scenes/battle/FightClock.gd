class_name FightClock
extends RefCounted
## What an enemy's attack has on its way (clips, effects, waves), on the fight's own clock: stepped by a node of the battle, it stops with the pause menu and with a
## critical blow's hold. A SceneTree timer would run on through both, and the clips would leave the FSM's blows behind.

var now: float = 0.0   # battle time, s
var _due: Array = []   # [when, what]


func after(secs: float, what: Callable) -> void: _due.append([now + secs, what])


func step(delta: float) -> void:
	now += delta
	var ready: Array = _due.filter(func(d: Array) -> bool: return float(d[0]) <= now)
	if ready.is_empty(): return
	_due = _due.filter(func(d: Array) -> bool: return float(d[0]) > now)
	for d: Array in ready: (d[1] as Callable).call()
