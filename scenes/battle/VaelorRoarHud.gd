class_name VaelorRoarHud
extends Node
## The battle screen's side of Vaelor's Gầm Thét Long Tộc (VaelorRoar; data/enemies.json atk_vaelor_roar). From the attack's data:
##   hit "ring": {"id", "born", "grow", "px", "past"}   a ring of dust rolls out from his feet (the stamp), the sonic ring is born on the mouth `born` s from the hit's impact (negative),
##        swells there for `grow` s (the launch), then flies to the hero's chest and meets it at the impact, and runs on `past` px through
##        him as it breaks up (VaelorRoarFx.ring). Each birth makes the chest rune swell.
##   attack "roarRune": {"from", "to"}   the chest rune blazes from the first hit's impact + from to the last one's + to (VaelorRoarFx.rune).
## On a ring that lands (defense_resolved HIT on a hit with "ring"): the hero glitches (VaelorRoarFx.glitch), black ash bursts off his
## chest (the kit's ash_ember_burst) and VaelorRoar's count shows over him: "ROAR 1/3", "ROAR 2/3"; the third Dazes him (VeyrathRendHud
## shows the stars, "DAZED" and the row, and "DAZED: -1 AP" as his turn starts).
## Attached by PassiveHud (it shows nothing for other attacks); a second attach only rebinds the FSM.

const CHEST: Vector2 = Vector2(0.0, -190.0)
const ASH: String = "res://assets/sprites/vfx/enemy_vaelor/ash_ember_burst"
const RING: String = "res://assets/sprites/vfx/enemy_vaelor/roar_ring_m"
const QUAKE: String = "res://assets/sprites/vfx/enemy_vaelor/roar_quake"
const GLITCH_SEC: float = 0.22

var hud: BattleHUD
var fsm: BattleFSM
var _serial: int = 0
var _rune: VaelorRoarFx
var _rings: Dictionary = {}   # hit index -> its ring (VaelorRoarFx), told how the defence went


static func attach(h: BattleHUD, f: BattleFSM) -> VaelorRoarHud:
	var old: VaelorRoarHud = h.get_node_or_null("VaelorRoarHud") as VaelorRoarHud
	if old != null:
		old.fsm = f
		return old
	var m := VaelorRoarHud.new()
	m.name = "VaelorRoarHud"
	m.hud = h
	m.fsm = f
	h.add_child(m)
	var bus: Node = h.get_tree().root.get_node("EventBus")
	bus.connect("battle_state_changed", m._on_state)
	bus.connect("defense_resolved", m._on_defense)
	return m


func _world() -> Node: return hud.enemy_actor.get_parent()


func _on_state(st: int) -> void:
	if st == BattleFSM.State.ENEMY_TELEGRAPH: _begin()
	elif not st in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE] and is_instance_valid(_rune):
		_rune.queue_free()   # the attack ended early (a stagger, the hero fell)


## The attack starts: every ring and the rune's blaze are timed from the hits' impacts, as EnemyMoveDirector times the clips.
func _begin() -> void:
	_serial += 1
	_rings.clear()
	var atk: Dictionary = fsm.active_attack
	if not atk.has("roarDaze"): return
	var hold: float = float(fsm.moves.hold_ms(fsm)) / 1000.0
	var spd: float = maxf(0.1, float(atk.get("speed", 1.0)))
	var hits: Array = atk.get("hits", []) as Array
	if hits.is_empty(): return
	var first: float = hold + float((hits[0] as Dictionary).get("impactTimeMs", 0)) / 1000.0
	var last: float = hold + float((hits[hits.size() - 1] as Dictionary).get("impactTimeMs", 0)) / 1000.0
	var rn: Dictionary = atk.get("roarRune", {}) as Dictionary
	if not rn.is_empty():
		var t0: float = first + float(rn.get("from", -0.9)) / spd
		_later(t0, 0, _blaze.bind(last + float(rn.get("to", 0.2)) / spd - t0))
	for i: int in range(hits.size()):
		var hit: Dictionary = hits[i] as Dictionary
		if not hit.has("ring"): continue
		var r: Dictionary = hit["ring"] as Dictionary
		var imp: float = hold + float(hit.get("impactTimeMs", 0)) / 1000.0
		var born: float = float(r.get("born", -0.52)) / spd
		var grow: float = minf(float(r.get("grow", 0.12)) / spd, -born * 0.5)
		_later(imp + born, i, _ring.bind(i, r, grow, -born - grow))


func _later(t: float, idx: int, action: Callable) -> void:
	var serial: int = _serial
	VfxKit.later(self, maxf(0.01, t), func() -> void:
		if serial == _serial and fsm.hit_index <= idx and fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]:
			action.call(), false)


func _blaze(sec: float) -> void:
	if is_instance_valid(_rune): _rune.queue_free()
	_rune = VaelorRoarFx.rune(_world(), hud.enemy_actor.rig_view(), "chest_rune", sec)


func _ring(idx: int, r: Dictionary, grow: float, travel: float) -> void:
	var opts: Dictionary = {"grow": grow, "travel": travel, "px": float(r.get("px", 4.2)), "past": float(r.get("past", 90.0)), "from": str(r.get("from", "mouth")),
			"behind": hud.hero_actor, "floor": hud.hero_actor.global_position.y + 4.0}
	var feet: Vector2 = Vector2(hud.enemy_actor.rig_view().point_world("base").x, hud.enemy_actor.global_position.y + 2.0)
	FxFlip.play(_world(), QUAKE + "_back", feet, {"px": VaelorRoarFx.FX_PX, "z": 0, "behind": hud.hero_actor})
	FxFlip.play(_world(), QUAKE + "_front", feet, {"px": VaelorRoarFx.FX_PX, "z": 34})
	_rings[idx] = VaelorRoarFx.ring(_world(), hud.enemy_actor.rig_view(), str(r.get("id", RING)), hud.hero_actor.to_global(CHEST), opts)
	if is_instance_valid(_rune): _rune.pulse()


## A ring that lands breaks up on the hero, tears his picture apart for a moment and bursts black ash off him; a dodged one runs on through.
func _on_defense(result: String, _dmg: int) -> void:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	if fsm.hit_index >= hits.size() or not (hits[fsm.hit_index] as Dictionary).has("ring"): return
	var got: Variant = _rings.get(fsm.hit_index)
	var ring: VaelorRoarFx = got as VaelorRoarFx if is_instance_valid(got) else null   # gone already: nothing to tell
	if result != "HIT":
		if ring != null: ring.miss()
		return
	if ring != null: ring.burst()
	VaelorRoarFx.glitch(hud, hud.hero_actor, GLITCH_SEC)
	FxFlip.play(_world(), ASH, hud.hero_actor.to_global(CHEST) + Vector2(-40.0, 0.0), {"px": VaelorRoarFx.FX_PX, "z": 40})
