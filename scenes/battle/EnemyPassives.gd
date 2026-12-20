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
##   "deathMiasma": {"perStack", "max", "turns"}   (Veyrath's Tử Khí)
##       a hit with "miasma": n that lands adds n stacks (up to max) to one hero status {"type": "MIASMA", "stacks"}; while it lasts every
##       hit of this enemy deals perStack x stacks more. It fades after `turns` hero turns without a new stack.
## Veyrath's skills add their own per-hit fields (VeyrathRend, VeyrathGale, VeyrathSoulEye, VeyrathFrenzy, VeyrathGrave, VeyrathNightfall),
## called from the hooks here: shape_hit, on_hit_landed, on_turn_end, guard, heal_amount.
## Bleed and Rust are ordinary hero statuses, so they tick and carry across expedition nodes like any other; heal_amount reads
## any status with "healMult", whoever set it. The HUD side is PassiveHud (EventBus.enemy_passive).

const SRC: String = "rust"

var rust: Dictionary = {}
var carapace: Dictionary = {}
var miasma: Dictionary = {}
var braced: bool = false


func _init(enemy_data: Dictionary = {}) -> void:
	var p: Dictionary = enemy_data.get("passives", {}) as Dictionary
	rust = p.get("serratedRust", {}) as Dictionary
	carapace = p.get("spinedCarapace", {}) as Dictionary
	miasma = p.get("deathMiasma", {}) as Dictionary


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
	if not VeyrathSoulEye.heal_cut(fsm, amount - out): fsm._autoload("EventBus").emit_signal("enemy_passive", "rust_heal", amount - out)   # Cấm Hồi Phục says it itself
	return out


## Tử Khí stacks on the hero (0 when none).
static func miasma_stacks(statuses: Array) -> int:
	for st: Variant in statuses:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == "MIASMA": return int((st as Dictionary).get("stacks", 0))
	return 0


## An enemy hit about to land: Tử Khí makes it hit harder.
func shape_hit(fsm: BattleFSM, hit_in: Dictionary) -> Dictionary:
	var hit: Dictionary = VeyrathRend.shape_hit(fsm, VeyrathFrenzy.rend(fsm, hit_in))   # Armor Break; Xé Giáp (Loạn Trảm Oan Hồn)
	var n: int = miasma_stacks(fsm._statuses["player"]) if not miasma.is_empty() else 0
	if n <= 0 or hit.has("consumeMiasma"): return VeyrathNightfall.shape_hit(fsm, hit)   # Đêm Tàn Cánh Rách: Fear, the finisher eats the stacks
	var out: Dictionary = hit.duplicate()
	out["damageMultiplier"] = float(hit.get("damageMultiplier", 1.0)) * (1.0 + float(miasma.get("perStack", 0.08)) * float(n))
	return VeyrathNightfall.shape_hit(fsm, out)


func _add_miasma(fsm: BattleFSM, add: int) -> void:
	var list: Array = fsm._statuses["player"]
	var n: int = mini(int(miasma.get("max", 5)), miasma_stacks(list) + add)
	for i: int in range(list.size() - 1, -1, -1):
		if typeof(list[i]) == TYPE_DICTIONARY and str((list[i] as Dictionary).get("type", "")) == "MIASMA": list.remove_at(i)
	list.append({"type": "MIASMA", "stacks": n, "damagePerTurn": 0, "duration": int(miasma.get("turns", 4)) + 1})
	fsm._autoload("EventBus").emit_signal("enemy_passive", "miasma", n)


## An enemy hit landed on the hero (after the hero's own shields): Tử Khí stacks; a rend hit adds a Bleed stack, the last one bursts into Rust.
func on_hit_landed(fsm: BattleFSM, hit: Dictionary, damage: int) -> void:
	_drain(fsm, hit, damage)   # Hút Hồn (Nhãn Hồn Phệ Mệnh, Đêm Tàn Cánh Rách)
	VeyrathNightfall.on_hit_landed(fsm, hit, damage)   # the finisher's Tử Khí and Fear (before new stacks land)
	if not miasma.is_empty() and damage > 0 and int(hit.get("miasma", 0)) > 0: _add_miasma(fsm, int(hit["miasma"]))
	VeyrathRend.on_hit_landed(fsm, hit, damage)   # a hit's own Bleed, Daze, Bleed burst, Armor Break
	VeyrathGale.on_hit_landed(fsm, hit, damage)   # Mù Mờ, a torn buff (Vũ Dực Hắc Phong)
	VeyrathSoulEye.on_hit_landed(fsm, hit, damage)   # Nhãn Hồn Phệ Mệnh: Cấm Hồi Phục, Suy Yếu, the soul chain's bind, Hút Hồn
	VeyrathFrenzy.on_hit_landed(fsm, hit, damage)   # Loạn Trảm Oan Hồn counts its landed hits for Lá Chắn Hồn Cốt
	VeyrathGrave.on_hit_landed(fsm, hit, damage)   # every hero buff loses a turn (Mưa Khí Mộ Địa)
	VaelorRoar.on_hit_landed(fsm, hit, damage)   # Vaelor's Gầm Thét Long Tộc counts its landed rings: all three Daze the hero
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


## Hút Hồn (Veyrath): a hit with "drain": r that lands for damage heals the enemy r x that damage (at least 1, up to his max HP; nothing on a
## parry or a dodge). "drainEvent" names the enemy_passive kind it reports, so each skill shows (and sounds) its own drain.
func _drain(fsm: BattleFSM, hit: Dictionary, damage: int) -> void:
	var r: float = float(hit.get("drain", 0.0))
	if r <= 0.0 or damage <= 0 or fsm.enemy_hp <= 0 or fsm.enemy_hp >= fsm.enemy_max_hp: return
	var heal: int = mini(fsm.enemy_max_hp - fsm.enemy_hp, maxi(1, roundi(float(damage) * r)))
	fsm.enemy_hp += heal
	var bus: Node = fsm._autoload("EventBus")
	bus.emit_signal("unit_hp_changed", false, fsm.enemy_hp, fsm.enemy_max_hp)
	bus.emit_signal("unit_healed", false, heal)
	bus.emit_signal("enemy_passive", str(hit.get("drainEvent", "drain")), heal)


## A turn ended: the enemy braces after a heavy attack it was not staggered out of; the hero's turn ending drops the brace.
func on_turn_end(fsm: BattleFSM, was_player: bool) -> void:
	if not was_player: VeyrathRend.on_enemy_turn_end(fsm)   # a pending Daze takes its AP
	VeyrathGale.on_turn_end(fsm, was_player)   # the enemy turn after Mù Mờ is blinded
	VeyrathFrenzy.on_turn_end(fsm, was_player)   # Lá Chắn Hồn Cốt rises after Loạn Trảm Oan Hồn
	VeyrathNightfall.on_turn_end(fsm, was_player)   # Fear takes its AP as the hero's turn comes
	if carapace.is_empty():
		return
	var on: bool = not was_player and bool(fsm.active_attack.get("heavy", false)) and not bool(fsm._stunned["enemy"])
	if on != braced:
		braced = on
		fsm._autoload("EventBus").emit_signal("enemy_passive", "carapace", 1 if on else 0)


## A hero skill about to land on the enemy: a leap skill against a braced enemy loses `reduction` of its damage.
func guard(fsm: BattleFSM, skill_in: Dictionary) -> Dictionary:
	var skill: Dictionary = VeyrathSoulEye.weaken(fsm, skill_in)   # Suy Yếu (Nhãn Hồn Phệ Mệnh) cuts every hero skill
	if not braced or not bool(skill.get("leap", false)):
		return skill
	var cut: float = clampf(float(carapace.get("reduction", 0.3)), 0.0, 0.95)
	var out: Dictionary = skill.duplicate()
	out["damageMultiplier"] = float(skill.get("damageMultiplier", 1.0)) * (1.0 - cut)
	fsm._autoload("EventBus").emit_signal("enemy_passive", "carapace_hit", roundi(cut * 100.0))
	return out
