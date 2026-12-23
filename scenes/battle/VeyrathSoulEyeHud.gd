class_name VeyrathSoulEyeHud
extends Node
## The battle screen's side of Nhãn Hồn Phệ Mệnh (VeyrathSoulEye): its effects in the arena (VeyrathSoulEyeFx: the eye beams, the soul
## chain), timed from the hits like EnemyMoveDirector's and told the outcome of each defence; the calls ("HEAL BLOCKED", "WEAKENED",
## "BOUND: PARRY ONLY", "CHAIN BROKEN", "SOUL DRAIN"); and under the hero's feet, below the Bleed and Miasma rows, one chip per curse
## while it lasts (HEAL BLOCK n, WEAK n) and BOUND while the chain holds him. A perfectly dodged chain plays Veyrath's atk_souleye_break.
## A hit takes part through its "souleye" key: "beam", "chain" or "burst". Attached by PassiveHud; a second attach rebinds the FSM.

const HEAL_COL: Color = Color("57d98a")
const WEAK_COL: Color = Color("b98cff")
const BEAM_LEAD: float = 0.04   # the beam leaves the eyes this long before its impact
const TAUT_LEAD: float = 0.08   # the chain snaps taut this long before it bursts

var hud: BattleHUD
var fsm: BattleFSM
var fx: VeyrathSoulEyeFx
var _serial: int = 0
var _outcome: Dictionary = {}   # hit index -> its defence, when it came before the effect (an early dodge of the chain)


static func attach(h: BattleHUD, f: BattleFSM) -> VeyrathSoulEyeHud:
	var old: VeyrathSoulEyeHud = h.get_node_or_null("VeyrathSoulEyeHud") as VeyrathSoulEyeHud
	if old != null:
		old.fsm = f
		return old
	var v := VeyrathSoulEyeHud.new()
	v.name = "VeyrathSoulEyeHud"
	v.hud = h
	v.fsm = f
	h.add_child(v)
	v._build()
	return v


func _build() -> void:
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("enemy_passive", _on_passive)
	bus.connect("battle_state_changed", _on_state)
	bus.connect("defense_resolved", _on_defense)
	(func() -> void: fx = VeyrathSoulEyeFx.make(hud)).call_deferred()   # the battle world may still be adding its children


func _on_state(state: int) -> void:
	if fx == null: return
	if state != BattleFSM.State.ENEMY_TELEGRAPH:
		fx.clear()   # the attack ended with the chain still out (a stagger cut it short)
		return
	_serial += 1
	_outcome = {}
	var atk: Dictionary = fsm.active_attack
	var spd: float = maxf(0.1, float(atk.get("speed", 1.0)))
	var hold: float = float(fsm.moves.hold_ms(fsm)) / 1000.0
	var hits: Array = atk.get("hits", []) as Array
	for i: int in range(hits.size()):
		var hit: Dictionary = hits[i] as Dictionary
		var t_imp: float = hold + float(hit.get("impactTimeMs", 0)) / 1000.0
		match str(hit.get("souleye", "")):
			"beam": _at(t_imp - BEAM_LEAD / spd, i, fx.beam)
			"chain": _at(t_imp - VeyrathSoulEyeFx.FLY_SEC / spd, i, func() -> void: fx.throw(str(_outcome.get(i, ""))))
			"burst": _at(t_imp - TAUT_LEAD / spd, i, func() -> void: fx.taut = true)   # it bursts when the hit is settled (_on_defense)


func _at(t: float, idx: int, action: Callable) -> void:
	get_tree().create_timer(maxf(0.01, t)).timeout.connect(_fire.bind(_serial, idx, action))


## The hit's own effect plays even when the hero met it early (an early dodge, the last hit parried: the FSM has moved on), but never for
## a hit the attack no longer has (the chain perfectly dodged) or for an attack that is over.
func _fire(serial: int, idx: int, action: Callable) -> void:
	if serial != _serial or idx >= (fsm.active_attack.get("hits", []) as Array).size() or fsm.current_state in [BattleFSM.State.BATTLE_DEFEAT, BattleFSM.State.REVIVE_PROMPT, BattleFSM.State.BATTLE_VICTORY]: return
	action.call()


## The defence of a hit of this attack (the FSM still points at it).
func _on_defense(result: String, _dmg: int) -> void:
	var hits: Array = fsm.active_attack.get("hits", []) as Array
	if fx == null or fsm.hit_index >= hits.size(): return
	var kind: String = str((hits[fsm.hit_index] as Dictionary).get("souleye", ""))
	var parried: bool = result in ["PARRY", "PERFECT_PARRY"]
	match kind:
		"beam":
			if parried: VfxKit.later(hud, UnitActor.CLASH_LEAD_SEC, func() -> void: fx.deflect(_contact()))
		"chain":
			if fx.state == "" and result == "PERFECT_DODGE": fx.throw(result)   # the attack ends here: the chain still flies, into the air he left
			elif fx.state == "": _outcome[fsm.hit_index] = result   # met before it was thrown
			else: fx.outcome(result)
		"burst":
			fx.taut = false
			if parried:
				fx.cutting = true
				VfxKit.later(hud, UnitActor.CLASH_LEAD_SEC, func() -> void: fx.cut(_contact()))
			else: fx.burst()
			if result == "HIT": fx.drain()   # Hút Hồn


## Where the katana meets what comes at it (as ClashFx: 40% up the blade once the parry stroke has put it there).
func _contact() -> Vector2:
	var rv: Variant = hud.hero_actor.get("_rig")
	if rv != null and (rv as RigView).rig.current == "parry": return (rv as RigView).blade_world(0.4)
	return hud.hero_actor.global_position + Vector2(110.0, -175.0)


func _on_passive(kind: String, _value: int) -> void:
	if not kind.begins_with("souleye_") or fx == null: return
	var chest: Vector2 = hud.hero_actor.to_global(Vector2(0.0, -190.0))
	match kind:
		"souleye_heal_block":
			VfxKit.flare(fx.get_parent(), chest, HEAL_COL, 150.0, 0.3)
		"souleye_weaken":
			VfxKit.flare(fx.get_parent(), chest, WEAK_COL, 150.0, 0.3)
		"souleye_break":
			_serial += 1   # the attack ends here: nothing more of it plays
			VfxKit.later(hud, 0.1, func() -> void: hud.enemy_actor.play_clip("atk_souleye_break"))
