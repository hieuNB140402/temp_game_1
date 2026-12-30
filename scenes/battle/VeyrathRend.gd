class_name VeyrathRend
extends RefCounted
## Veyrath's Tử Trảo & Vĩ Gai (attack atk_veyrath_rend) on the hero, out of EnemyPassives. Read off each hit in data/enemies.json, so any
## enemy's hit may carry them; each needs the hit to land (damage left after the hero's shields > 0):
##   "bleed": {"atk", "turns"}       Xuất Huyết: a hero status {"type": "BLEED", "src": "rend"} of atk x the enemy's attack a turn for `turns`
##                                   ticks (statuses tick as the hero's turn starts). PassiveHud counts it in the Bleed row (bleeds()).
##   "daze": {"ap", "turns"}         Lao Đảo: {"type": "DAZE", "apLoss"}. As the enemy's turn ends (the hero's next one starts) the hero loses
##                                   `ap` AP, what he has of it (like Hexing); the status stays through that turn for the HUD, then ticks off.
##   "detonate": "BLEED"             every Bleed on the hero bursts first: the damage it still had to deal (damagePerTurn x ticks left) lands now.
##   "armorBreak": {"dmgTaken", "turns"}  Phá Giáp: {"type": "ARMOR_BREAK", "dmgTaken"}. The hero takes `dmgTaken` more damage from every
##                                   enemy hit (shape_hit scales the hit's damageMultiplier) through the enemy's next `turns` turns.
## Daze and Armor Break are renewed, not stacked. The HUD side is VeyrathRendHud (EventBus.enemy_passive "rend_bleed", "rend_daze",
## "rend_daze_drain", "rend_burst", "rend_armor").

const SRC: String = "rend"


## Bleed statuses this move left on the hero.
static func bleeds(statuses: Array) -> int:
	var n: int = 0
	for st: Variant in statuses:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == "BLEED" and str((st as Dictionary).get("src", "")) == SRC: n += 1
	return n


## The first hero status of that type, {} when none.
static func find(statuses: Array, st_type: String) -> Dictionary:
	for st: Variant in statuses:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == st_type: return st as Dictionary
	return {}


## Enemy turns of Armor Break still to come (counting the current one), 0 when none.
static func armor_turns(fsm: BattleFSM) -> int:
	var st: Dictionary = find(fsm._statuses["player"] as Array, "ARMOR_BREAK")
	if st.is_empty(): return 0
	return maxi(1, int(st.get("duration", 1)) - (1 if int(st.get("duration", 1)) > int(st.get("turns", 2)) else 0))


## An enemy hit about to land: under Armor Break the hero takes more damage from it.
static func shape_hit(fsm: BattleFSM, hit: Dictionary) -> Dictionary:
	var st: Dictionary = find(fsm._statuses["player"] as Array, "ARMOR_BREAK")
	if st.is_empty(): return hit
	var out: Dictionary = hit.duplicate()
	out["damageMultiplier"] = float(hit.get("damageMultiplier", 1.0)) * (1.0 + taken(st))
	return out


## The extra damage share an Armor Break status gives (0.15 = +15%).
static func taken(st: Dictionary) -> float:
	return clampf(float(st.get("dmgTaken", 0.15)), 0.0, 2.0)


static func _drop(fsm: BattleFSM, st_type: String) -> void:
	var list: Array = fsm._statuses["player"]
	for i: int in range(list.size() - 1, -1, -1):
		if typeof(list[i]) == TYPE_DICTIONARY and str((list[i] as Dictionary).get("type", "")) == st_type: list.remove_at(i)


## An enemy hit landed on the hero (after the hero's own shields): its burst first, then the statuses it leaves.
static func on_hit_landed(fsm: BattleFSM, hit: Dictionary, damage: int) -> void:
	if damage <= 0 or fsm.player_hp <= 0: return
	if not (hit.has("bleed") or hit.has("daze") or hit.has("detonate") or hit.has("armorBreak")): return
	var bus: Node = fsm._autoload("EventBus")
	var atk: float = float((fsm.enemy_data.get("baseStats", {}) as Dictionary).get("attack", 20)) * maxf(0.1, fsm.enemy_atk_scale)
	if hit.has("detonate"):
		var res: Dictionary = CombatFormula.consume_status_burst(fsm._statuses["player"] as Array, str(hit["detonate"]), 1.0)
		var burst: int = int(res["burst"])
		if burst > 0:
			fsm._statuses["player"] = res["remaining"]
			fsm.player_hp = maxi(0, fsm.player_hp - burst)
			bus.emit_signal("enemy_passive", "rend_burst", burst)   # BattleFSM sends unit_hp_changed right after this
	var list: Array = fsm._statuses["player"]
	if hit.has("bleed"):
		var b: Dictionary = hit["bleed"] as Dictionary
		var dpt: int = maxi(1, roundi(atk * float(b.get("atk", 0.14))))
		list.append({"type": "BLEED", "src": SRC, "damagePerTurn": dpt, "duration": maxi(1, int(b.get("turns", 2)))})
		bus.emit_signal("enemy_passive", "rend_bleed", dpt)
	if hit.has("daze"):
		var d: Dictionary = hit["daze"] as Dictionary
		_drop(fsm, "DAZE")
		list = fsm._statuses["player"]
		list.append({"type": "DAZE", "apLoss": maxi(1, int(d.get("ap", 1))), "damagePerTurn": 0, "duration": maxi(1, int(d.get("turns", 1))) + 1})
		bus.emit_signal("enemy_passive", "rend_daze", maxi(1, int(d.get("ap", 1))))
	if hit.has("armorBreak"):
		var a: Dictionary = hit["armorBreak"] as Dictionary
		var turns: int = maxi(1, int(a.get("turns", 2)))
		_drop(fsm, "ARMOR_BREAK")
		list = fsm._statuses["player"]
		var st: Dictionary = {"type": "ARMOR_BREAK", "src": SRC, "dmgTaken": float(a.get("dmgTaken", 0.15)), "turns": turns, "damagePerTurn": 0, "duration": turns + 1}
		list.append(st)
		bus.emit_signal("enemy_passive", "rend_armor", roundi(100.0 * taken(st)))


## The enemy's turn ended (the hero's is next): a pending Daze takes its AP.
static func on_enemy_turn_end(fsm: BattleFSM) -> void:
	var st: Dictionary = find(fsm._statuses["player"] as Array, "DAZE")
	if st.is_empty() or bool(st.get("spent", false)) or fsm.player_hp <= 0: return
	var n: int = mini(int(st.get("apLoss", 1)), fsm.player_ap)
	st["spent"] = true
	st["drained"] = n
	if n > 0: fsm.toll.debuff(fsm, "DAZE", n, 0, func() -> void: fsm._set_player_ap(fsm.player_ap - n))
	fsm._autoload("EventBus").emit_signal("enemy_passive", "rend_daze_drain", n)
