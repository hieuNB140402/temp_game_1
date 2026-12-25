class_name VeyrathGraveHud
extends Node
## The battle screen's side of Mưa Khí Mộ Địa (VeyrathGrave, Veyrath's skill 6). The hits' own effects come from their "fx" entries
## (EnemyMoveDirector ignores these keys), timed like EnemyMoveDirector's (t s from the hit's impact, divided by the attack's speed):
##   {"mist": "roll", "t", "travel"}   mist pours off the blade and the grave mist (VeyrathGraveFx.Mist) rolls from under Veyrath to the
##       hero in `travel` s (it reaches him on the impact) and on across the floor; it stays until the attack is over, then dithers away.
##   {"phantom": 1, "t", "travel"}   the reaper (grave_reaper) leaves the blade level at the hero's chest
##       height, its scythe's point crosses him `travel` s later, and it flies on across the arena.
## The defence: a hit's "graveDodge" says how the hero gets clear of it when he dodges: "hop" (straight up, the mist's billow and the
## level sweep pass under him), "leap" (up and back, out of the spikes) or "clear" (farther back, and he waits there until the rocks
## crumble: Vaelor's Void Wave) or "fore" ("clear", but towards the enemy: the wave comes from behind) or "over" (high over a wall of water as it breaks). A parried phantom bursts on his blade. "grave_buffs" (VeyrathGrave): "BUFFS -1 TURN", each buff's turns, and a ring of its colour closing on him.
## Attached by PassiveHud for every fight; it shows nothing unless the enemy's attacks use it. A second attach only rebinds the FSM.

const PHANTOM: String = "res://assets/sprites/vfx/enemy_veyrath/grave_reaper"
const BREAK: String = "res://assets/sprites/vfx/enemy_veyrath/reaper_break"
const PX: float = 4.96   # the hero's pixel
const CHEST: Vector2 = Vector2(0.0, -190.0)

var hud: BattleHUD
var fsm: BattleFSM
var _serial: int = 0
var _mist: VeyrathGraveFx.Mist = null
var _phantoms: Array[AnimatedSprite2D] = []


static func attach(h: BattleHUD, f: BattleFSM) -> VeyrathGraveHud:
	var old: VeyrathGraveHud = h.get_node_or_null("VeyrathGraveHud") as VeyrathGraveHud
	if old != null:
		old.fsm = f
		return old
	var m := VeyrathGraveHud.new()
	m.name = "VeyrathGraveHud"
	m.hud = h
	m.fsm = f
	h.add_child(m)
	var bus: Node = h.get_tree().root.get_node("EventBus")
	bus.connect("battle_state_changed", m._on_state)
	bus.connect("enemy_passive", m._on_passive)
	bus.connect("defense_resolved", m._on_defense)
	return m


func _world() -> Node2D:
	return hud.hero_actor.get_parent() as Node2D


func _on_state(state: int) -> void:
	if fsm == null: return
	if state == BattleFSM.State.ENEMY_TELEGRAPH:
		_schedule()
	elif state == BattleFSM.State.BATTLE_INIT:
		_serial += 1
		if _mist != null and is_instance_valid(_mist): _mist.free_all()
		_mist = null
	elif state != BattleFSM.State.ENEMY_HIT_RESOLVE and _mist != null and is_instance_valid(_mist):
		_mist.clear(0.9)   # the attack is over: the mist dithers away while he settles
		_mist = null


## The active attack's own effects, each at its hit's impact + t (the FSM's telegraph hold, then the hit's impactTimeMs).
func _schedule() -> void:
	_serial += 1
	var atk: Dictionary = fsm.active_attack
	var spd: float = float(atk.get("speed", 1.0))
	var hold: float = float(fsm.moves.hold_ms(fsm))
	var hits: Array = atk.get("hits", []) as Array
	for i: int in range(hits.size()):
		var hit: Dictionary = hits[i] as Dictionary
		for fx: Variant in hit.get("fx", []):
			var d: Dictionary = fx as Dictionary
			if not (d.has("mist") or d.has("phantom")): continue
			var at: float = (hold + float(hit.get("impactTimeMs", 0))) / 1000.0 + float(d.get("t", 0.0)) / spd
			VfxKit.later(self, maxf(0.01, at), _fx.bind(_serial, i, d, spd), false)


func _fx(serial: int, idx: int, d: Dictionary, spd: float) -> void:
	if serial != _serial or fsm.hit_index > idx or not fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]:
		return   # the attack ended (a stagger cut it short, the hero fell) or a new one began
	var hero: UnitActor = hud.hero_actor
	var world: Node2D = _world()
	var rv: RigView = hud.enemy_actor.rig_view()
	if d.has("mist"):
		if rv != null: VeyrathGraveFx.pour(world, rv.point_world("scythe_tip"))
		if _mist == null or not is_instance_valid(_mist):
			_mist = VeyrathGraveFx.Mist.new()
			add_child(_mist)
			_mist.setup(world, hero)
		_mist.roll(hud.enemy_actor.global_position.x - 60.0, hero.global_position.x, float(d.get("travel", 0.24)) / spd)
	if d.has("phantom"):
		_phantom(world, hero, rv, float(d.get("travel", 0.1)) / spd)


## The phantom scythe: from the blade's tip, level at the hero's chest, across him `sec` later and on off the arena's left edge.
func _phantom(world: Node2D, hero: UnitActor, rv: RigView, sec: float) -> void:
	var y: float = hero.global_position.y + CHEST.y
	var x0: float = rv.point_world("scythe_tip").x if rv != null else hud.enemy_actor.global_position.x - 260.0
	var x1: float = -260.0 - 150.0 * PX   # its shroud is long
	var total: float = sec * (x0 - x1) / maxf(1.0, x0 - hero.global_position.x)   # its blade's tip meets the hero on the impact
	_phantoms.clear()
	var main: AnimatedSprite2D = FxFlip.play(world, PHANTOM, Vector2(x0, y), {"px": PX, "to": Vector2(x1, y), "travel": total, "z": 36, "loop": true, "life": total})
	if main != null: _phantoms.append(main)
	VfxKit.flare(world, Vector2(x0, y), Color("f4d6ff"), 90.0, 0.25, deg_to_rad(10.0))


func _hit() -> Dictionary:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	return hits[fsm.hit_index] as Dictionary if fsm.hit_index < hits.size() else {}


## Runs after BattleHUD's and EnemyMoveDirector's handlers, so a hop replaces the usual dodge step.
func _on_defense(result: String, _dmg: int) -> void:
	if fsm == null: return
	var hero: UnitActor = hud.hero_actor
	hero.remove_meta(AirCounter.FLAG)
	var hit: Dictionary = _hit()
	if hit.is_empty(): return
	var is_phantom: bool = false
	for fx: Variant in hit.get("fx", []):
		is_phantom = is_phantom or (fx as Dictionary).has("phantom")
	if result in ["PARRY", "PERFECT_PARRY"] and is_phantom:
		_shatter(hero)
	elif result in ["DODGE", "PERFECT_DODGE"] and hit.has("graveDodge"):
		_hop(hero, str(hit["graveDodge"])); hero.set_meta(AirCounter.FLAG, true)


func _hop(hero: UnitActor, kind: String) -> void:
	var home: Vector2 = hero._home_pos
	if kind == "over":
		var up: Tween = hero.create_tween()
		hero.adopt_action_tween(up)
		hero.position = home
		up.tween_property(hero, "position:y", home.y - 400.0, 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		up.tween_property(hero, "position:y", home.y - 425.0, 0.16).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		up.tween_property(hero, "position:y", home.y, 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		up.tween_callback(hero.set_pose.bind("idle"))
		return
	var leap: bool = kind != "hop"
	var clear: bool = kind in ["clear", "fore"]
	var side: float = 1.0 if kind == "fore" else -1.0
	var tw: Tween = hero.create_tween()
	hero.adopt_action_tween(tw)
	hero.position = home
	tw.set_parallel(true)
	tw.tween_property(hero, "position:y", home.y - (95.0 if leap else 125.0), 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(hero, "position:x", home.x + side * ((230.0 if side > 0.0 else 168.0) if clear else (130.0 if leap else 20.0)), 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	if not clear: tw.chain().tween_interval(maxf(0.01, float(fsm.timing.good_lead_ms) / 1000.0 - 0.18))   # pressed early, he stays up until the blow is past
	tw.chain().tween_property(hero, "position:y", home.y, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.chain().tween_interval(0.36 if clear else 0.12)
	tw.chain().tween_property(hero, "position:x", home.x, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	tw.chain().tween_callback(hero.set_pose.bind("idle"))


## A parried phantom breaks on the hero's blade: it is torn to rags of smoke there.
func _shatter(hero: UnitActor) -> void:
	var at: Vector2 = hero.global_position + CHEST + Vector2(70.0, 0.0)
	for p: AnimatedSprite2D in _phantoms:
		if is_instance_valid(p): p.queue_free()
	_phantoms.clear()
	FxFlip.play(_world(), BREAK, at, {"px": PX, "z": 37})
	VfxKit.flare(_world(), at, Color("f4d6ff"), 150.0, 0.3, deg_to_rad(18.0))


func _on_passive(kind: String, value: int) -> void:
	if fsm == null or kind != "grave_buffs" or value <= 0: return
	var hero: UnitActor = hud.hero_actor
	for e: Variant in VeyrathGrave.last:
		var d: Dictionary = e as Dictionary
		var col := Color(str(d["col"]))
		VeyrathGraveFx.drain(_world(), hero.global_position + CHEST, col)
