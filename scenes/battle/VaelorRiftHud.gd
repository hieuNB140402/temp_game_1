class_name VaelorRiftHud
extends Node
## The battle screen's side of Sóng Hư Không (Vaelor's skill 3, data/enemies.json "atk_vaelor_rift"). The entries of its hits' "fx"
## that have a "rift" key are played here (EnemyMoveDirector ignores them), timed like EnemyMoveDirector's (t s from the hit's impact,
## divided by the attack's speed). They all happen on the hero's spot (his home position), so a hero already leaping clear does not
## carry the tell or the column with him:
##   {"rift": "crack", "t", "travel"}   the kit's fissure runs from the blade's bite on the floor (rig point "sword_tip") to the hero's
##       spot, its front reaching him `travel` s later (VaelorRiftFx.crack sets its size and speed), on the floor behind both fighters.
##   {"rift": "tell", "t", "life", "big"}   the floor under him heaves up and glows for `life` s, until it breaks (the dodge cue). Its edge
##       is the edge of what the rocks will hit.
##   {"rift": "rocks", "t", "big", "shake": [px, s]}   the floor breaks and short rocks close round his feet; the tall rocks wait for the
##       game's verdict (defense_resolved, up to a dodge window after the impact) and strike in that very frame: through him on a HIT, into
##       the empty place on a dodge (an early dodge brings them at once). So nothing passes through a hero who is not hurt yet.
## The dodge is VeyrathGraveHud's hit field "graveDodge": "clear" (a long leap back, out of the glowing floor; he returns when the rocks crumble).
## Attached by PassiveHud for every fight; it shows nothing unless the enemy's attacks use it. A second attach only rebinds the FSM.

const UNDER: Vector2 = Vector2(0.0, 4.0)   # the middle of his soles

var hud: BattleHUD
var fsm: BattleFSM
var _serial: int = 0
var _rocks: Dictionary = {}   # hit index -> its rocks waiting for the verdict


static func attach(h: BattleHUD, f: BattleFSM) -> VaelorRiftHud:
	var old: VaelorRiftHud = h.get_node_or_null("VaelorRiftHud") as VaelorRiftHud
	if old != null:
		old.fsm = f
		return old
	var m := VaelorRiftHud.new()
	m.name = "VaelorRiftHud"
	m.hud = h
	m.fsm = f
	h.add_child(m)
	var bus: Node = h.get_tree().root.get_node("EventBus")
	bus.connect("battle_state_changed", m._on_state)
	bus.connect("defense_resolved", m._on_defense)
	return m


func _world() -> Node2D:
	return hud.hero_actor.get_parent() as Node2D


func _on_state(state: int) -> void:
	if fsm == null: return
	if state == BattleFSM.State.ENEMY_TELEGRAPH: _schedule()
	elif state == BattleFSM.State.BATTLE_INIT: _serial += 1


## The active attack's own effects, each at its hit's impact + t (the FSM's telegraph hold, then the hit's impactTimeMs).
func _schedule() -> void:
	_serial += 1
	_rocks.clear()
	var atk: Dictionary = fsm.active_attack
	var spd: float = float(atk.get("speed", 1.0))
	var hold: float = float(fsm.moves.hold_ms(fsm))
	var hits: Array = atk.get("hits", []) as Array
	for i: int in range(hits.size()):
		var hit: Dictionary = hits[i] as Dictionary
		for fx: Variant in hit.get("fx", []):
			var d: Dictionary = fx as Dictionary
			if not d.has("rift"): continue
			var at: float = (hold + float(hit.get("impactTimeMs", 0))) / 1000.0 + float(d.get("t", 0.0)) / spd
			VfxKit.later(self, maxf(0.01, at), _fx.bind(_serial, i, d, spd), false)


func _fx(serial: int, idx: int, d: Dictionary, spd: float) -> void:
	if serial != _serial or fsm.hit_index > idx or not fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]:
		return   # the attack ended (a stagger cut it short, the hero fell) or a new one began
	var hero: UnitActor = hud.hero_actor
	var world: Node2D = _world()
	var spot: Vector2 = world.to_global(hero._home_pos)
	var big: bool = bool(d.get("big", false))
	match str(d["rift"]):
		"crack":
			var rv: RigView = hud.enemy_actor.rig_view()
			var tip: Vector2 = rv.point_world("sword_tip") if rv != null else hud.enemy_actor.global_position + Vector2(-250.0, 0.0)
			VaelorRiftFx.crack(world, hero, Vector2(tip.x - 6.0, spot.y + 2.0), spot.x, float(d.get("travel", 0.35)) / spd)
		"tell":
			VaelorRiftFx.tell(world, hero, spot + Vector2(0.0, 2.0), float(d.get("life", 0.45)) / spd, big)
		"rocks":
			_rocks[idx] = VaelorRiftFx.rocks(world, hero, spot + UNDER, big)


func _on_defense(_result: String, _dmg: int) -> void:
	if fsm == null: return
	var idx: int = fsm.hit_index
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	if idx >= hits.size(): return
	for fx: Variant in (hits[idx] as Dictionary).get("fx", []):
		var d: Dictionary = fx as Dictionary
		if str(d.get("rift", "")) != "rocks": continue
		var world: Node2D = _world()
		var spot: Vector2 = world.to_global(hud.hero_actor._home_pos)
		var big: bool = bool(d.get("big", false))
		if not _rocks.has(idx): _rocks[idx] = VaelorRiftFx.rocks(world, hud.hero_actor, spot + UNDER, big)   # dodged before the impact
		VaelorRiftFx.strike(world, _rocks[idx] as Array, spot, big)
		var sh: Array = d.get("shake", [8, 0.2]) as Array
		get_tree().root.get_node("EventBus").emit_signal("camera_shake_requested", float(sh[0]), float(sh[1]))
