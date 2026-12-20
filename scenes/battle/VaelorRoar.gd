class_name VaelorRoar
extends RefCounted
## Vaelor's Gầm Thét Long Tộc (data/enemies.json attack "atk_vaelor_roar"), out of EnemyPassives. Static hooks, no state of its own:
##   attack "roarDaze": {"rings", "ap", "turns"}   every hit of the attack is a sonic ring. Each ring that lands (damage left after the
##       hero's shields > 0) is counted; when `rings` of them have landed in one cast, the hero is Dazed: VeyrathRend's own Daze
##       ({"type": "DAZE"}), so its HUD (VeyrathRendHud: the stars, "DAZED", the DAZED -1 AP row) and its AP drain as the enemy's turn
##       ends (VeyrathRend.on_enemy_turn_end) are the same. A dodged ring breaks the count for that cast.
## The count lives in the FSM's meta "roar_landed" = [the enemy's turn number (EnemyMoves.turns), rings landed].
## Event: EventBus.enemy_passive "roar_ring" (value = rings landed so far this cast), for VaelorRoarHud and the ring's sound.

const META: String = "roar_landed"


## Rings of the current cast that have landed (0 when none, or when the count is from an older turn).
static func landed(fsm: BattleFSM) -> int:
	var c: Array = fsm.get_meta(META, [-1, 0]) as Array
	return int(c[1]) if int(c[0]) == fsm.moves.turns else 0


## How many rings must land for the Daze (0 when the attack is not a roar).
static func needed(atk: Dictionary) -> int:
	var cfg: Dictionary = atk.get("roarDaze", {}) as Dictionary
	return maxi(1, int(cfg.get("rings", (atk.get("hits", []) as Array).size()))) if not cfg.is_empty() else 0


## An enemy hit landed on the hero (EnemyPassives.on_hit_landed, after the hero's shields): one more ring; the last one Dazes him.
static func on_hit_landed(fsm: BattleFSM, _hit: Dictionary, damage: int) -> void:
	var cfg: Dictionary = fsm.active_attack.get("roarDaze", {}) as Dictionary
	if cfg.is_empty() or damage <= 0 or fsm.player_hp <= 0: return
	var n: int = landed(fsm) + 1
	fsm.set_meta(META, [fsm.moves.turns, n])
	fsm._autoload("EventBus").emit_signal("enemy_passive", "roar_ring", n)
	if n == needed(fsm.active_attack):
		VeyrathRend.on_hit_landed(fsm, {"daze": {"ap": int(cfg.get("ap", 1)), "turns": int(cfg.get("turns", 1))}}, damage)
