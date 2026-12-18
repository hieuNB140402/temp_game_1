class_name EnemyPassives
extends RefCounted
## An enemy's passives, out of BattleFSM (one instance per wave, like EnemyMoves). From data/enemies.json, enemy "passives":
##   "serratedRust": {"bleedAtk", "bleedTurns", "burstAt", "burstAtk", "rustTurns", "healMult"}
##       a hit marked "rend" that lands on the hero (damage left after shields > 0) adds one Bleed stack: a hero status
##       {"type": "BLEED", "src": "rust"} of bleedAtk x the enemy's attack per turn for bleedTurns ticks. At burstAt stacks they
##       burst (burstAtk x attack, past defence) and leave Rust: every heal on the hero x healMult through the hero's next rustTurns turns.
##   "spinedCarapace": {"reduction"}
##       after an attack marked "heavy" (and not staggered) the enemy stays braced through the hero's next turn: a skill marked
##       "leap" (skills.json) deals `reduction` less. EXECUTE still kills under its threshold (CombatMech).
## Bleed and Rust are ordinary hero statuses, so they tick and carry across expedition nodes like any other; heal_amount reads
## any status with "healMult", whoever set it. The HUD side is PassiveHud (EventBus.enemy_passive).

const SRC: String = "rust"

var rust: Dictionary = {}
var carapace: Dictionary = {}
var braced: bool = false


func _init(enemy_data: Dictionary = {}) -> void:
	var p: Dictionary = enemy_data.get("passives", {}) as Dictionary
	rust = p.get("serratedRust", {}) as Dictionary
	carapace = p.get("spinedCarapace", {}) as Dictionary


static func is_stack(st: Variant) -> bool:
	return typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == "BLEED" and str((st as Dictionary).get("src", "")) == SRC


static func stacks(statuses: Array) -> int:
	var n: int = 0
	for st: Variant in statuses:
		if is_stack(st): n += 1
	return n


## Turns of Rust left that the hero will still act in (a status ticks at the start of the hero's turn), 0 when none.
static func rust_turns(fsm: BattleFSM) -> int:
	for st: Variant in fsm._statuses["player"]:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == "RUST":
			return maxi(0, int((st as Dictionary).get("duration", 0)) - (0 if fsm.is_player_turn else 1))
	return 0


## A heal on the hero, cut by Rust (the product of every hero status's "healMult").
static func heal_amount(fsm: BattleFSM, amount: int) -> int:
	var m: float = 1.0
	for st: Variant in fsm._statuses["player"]:
		if typeof(st) == TYPE_DICTIONARY: m *= float((st as Dictionary).get("healMult", 1.0))
	if amount <= 0 or m >= 1.0:
		return amount
	var out: int = roundi(float(amount) * m)
	fsm._autoload("EventBus").emit_signal("enemy_passive", "rust_heal", amount - out)
	return out


## An enemy hit landed on the hero (after the hero's own shields): a rend hit adds a Bleed stack; the last one bursts into Rust.
func on_hit_landed(fsm: BattleFSM, hit: Dictionary, damage: int) -> void:
	if rust.is_empty() or damage <= 0 or not bool(hit.get("rend", false)):
		return
	var atk: float = float(fsm.enemy_data.get("baseStats", {}).get("attack", 20)) * maxf(0.1, fsm.enemy_atk_scale)
	var list: Array = fsm._statuses["player"]
	list.append({"type": "BLEED", "src": SRC, "damagePerTurn": maxi(1, roundi(atk * float(rust.get("bleedAtk", 0.14)))), "duration": int(rust.get("bleedTurns", 3))})
	var bus: Node = fsm._autoload("EventBus")
	var n: int = stacks(list)
	if n < int(rust.get("burstAt", 3)):
		bus.emit_signal("enemy_passive", "bleed", n)
		return
	var kept: Array = []
	for st: Variant in list:   # the stacks burst; a Rust still running is renewed
		if typeof(st) == TYPE_DICTIONARY and not is_stack(st) and str((st as Dictionary).get("type", "")) != "RUST": kept.append(st)
	kept.append({"type": "RUST", "damagePerTurn": 0, "healMult": float(rust.get("healMult", 0.5)), "duration": int(rust.get("rustTurns", 2)) + 1})
	fsm._statuses["player"] = kept
	var burst: int = maxi(1, roundi(atk * float(rust.get("burstAtk", 0.6))))
	fsm.player_hp = maxi(0, fsm.player_hp - burst)
	bus.emit_signal("enemy_passive", "rust", burst)
	bus.emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)


## A turn ended: the enemy braces after a heavy attack it was not staggered out of; the hero's turn ending drops the brace.
func on_turn_end(fsm: BattleFSM, was_player: bool) -> void:
	if carapace.is_empty():
		return
	var on: bool = not was_player and bool(fsm.active_attack.get("heavy", false)) and not bool(fsm._stunned["enemy"])
	if on != braced:
		braced = on
		fsm._autoload("EventBus").emit_signal("enemy_passive", "carapace", 1 if on else 0)


## A hero skill about to land on the enemy: a leap skill against a braced enemy loses `reduction` of its damage.
func guard(fsm: BattleFSM, skill: Dictionary) -> Dictionary:
	if not braced or not bool(skill.get("leap", false)):
		return skill
	var cut: float = clampf(float(carapace.get("reduction", 0.3)), 0.0, 0.95)
	var out: Dictionary = skill.duplicate()
	out["damageMultiplier"] = float(skill.get("damageMultiplier", 1.0)) * (1.0 - cut)
	fsm._autoload("EventBus").emit_signal("enemy_passive", "carapace_hit", roundi(cut * 100.0))
	return out
