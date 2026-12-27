class_name BastionHud
extends Node
## The battle screen's side of BastionCombat (Aldric Veyr's statuses), polled every frame from fsm.mech.hero: the lights on his shield and blade while Shield and
## Atk Up last, a cold blade of air when Counter slashes back, and in the Shield's colour what it takes of a hit. The statuses themselves are icons (StatusStrip).
## Attached by PassiveHud; shows nothing for a hero without the mechanic. A second attach only rebinds the FSM.

const RUN_EVERY: float = 2.4
const DIR: String = "res://assets/sprites/vfx/hero_aldric/"
const COLS: Dictionary = {"ARMOR_BREAK": Color("fa9a4a"), "BLEED": Color("e0444c"), "WEAK": Color("b6a4d8"), "SHIELD": Color("a8d4ff"),
	"ATK_UP": Color("ffd36b"), "COUNTER": Color("e8eeff")}

var hud: BattleHUD
var fsm: BattleFSM
var _counters: int = 0
var _shield: int = 0
var _run_in: float = 0.0    # seconds to the next light round his shield
var _fire_in: float = 0.0   # seconds to the next lick of fire on his blade


static func attach(h: BattleHUD, f: BattleFSM) -> BastionHud:
	var old: BastionHud = h.get_node_or_null("BastionHud") as BastionHud
	if old != null:
		old.fsm = f
		return old
	var v := BastionHud.new()
	v.name = "BastionHud"
	v.hud = h
	v.fsm = f
	h.add_child(v)
	return v


func _exit_tree() -> void:
	FxCtx.now = {}


func _process(delta: float) -> void:
	var b: BastionCombat = fsm.mech.hero if fsm != null and fsm.mech != null else null
	if b == null: return
	b.applied.clear()
	b.weak_cut = 0
	if not (b is WardenCombat): FxCtx.now = {"bleed": b.bleed_stacks(fsm) > 0, "shield": b.shield, "armorBreak": b.has("ARMOR_BREAK"), "weak": b.has("WEAK"), "atkUp": b.atk_up > 0.0, "parried": b.parried_last, "unparried": not b.parried_last, "dark": b is CrimsonCombat and (b as CrimsonCombat).dark}   # what his layers ask about (FxLayers "needs")
	if b.counters != _counters:
		_counters = b.counters
		if b is WardenCombat: WardenHud.answer(hud)   # the mirror's beam
		else:   # a blade of air off his shield, at once and to where the hit throws the enemy back
			FxLayers.play(hud.hero_actor.get_parent().get_node("BattleJuiceController"), "vfx_aldric_counter_hit", {"hero": hud.hero_actor.global_position,
				"enemy": hud.enemy_actor.global_position - hud.enemy_actor.position + hud.enemy_actor.get("_home_pos"), "hero_node": hud.hero_actor, "enemy_node": hud.enemy_actor})
	if b.shield < _shield and b.shield >= 0 and fsm.current_state == BattleFSM.State.ENEMY_HIT_RESOLVE:
		hud._spawn_floating_text("-%d" % (_shield - b.shield), hud.hero_actor.position + Vector2(0.0, -330.0), COLS["SHIELD"], 32)
	_own_lights(b, delta)
	_shield = b.shield


## While Aldric has a Shield a light runs once round the rim of his shield every RUN_EVERY s, while he has Atk Up a lick of fire down his blade:
## sheets on the rig's own pictures; with both they take turns.
func _own_lights(b: BastionCombat, delta: float) -> void:
	if b is WardenCombat or b is CrimsonCombat: return
	_run_in = maxf(0.0, _run_in - delta) if b.shield > 0 else 0.75   # the first comes when the wall has gone into the shield
	_fire_in = maxf(0.0, _fire_in - delta) if b.atk_up > 0.0 else 1.7
	var hero: UnitActor = hud.hero_actor
	if b.shield > 0 and _run_in <= 0.0:
		_run_in = RUN_EVERY
		for side: String in ["front", "back"]: HeroStateFx.on_part(hero, "shield_" + side, DIR + "shield_run_" + side)
	if b.atk_up > 0.0 and _fire_in <= 0.0:
		_fire_in = RUN_EVERY
		HeroStateFx.on_part(hero, "blade", DIR + "blade_run")
