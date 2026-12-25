class_name GearPassives
extends RefCounted
## The passives of the worn gear of rank S and up: one of its own for each of the 16 kinds (data/equipment.json `signature` {id, name, desc, value, and what
## never changes with the rank}; tools/sim/gear_kinds.json is the source). RelicEffects holds this object and passes the fight's events on; each worn
## slot has another kind, so an id is there once. What a passive says about itself goes out as EventBus.gear_triggered (GearHud) and `rows` (StatusBook).

const BLEED_SRC: String = "gear"
const FLASH_MS: int = 1500   # how long the icon of a passive that acts at once stays on the status row

var sig: Dictionary = {}      # id -> its signature with "kind" (the item's picture)
var shield: int = 0           # Blood Ward: what is left of it
var stars: int = 0            # Star Cluster
var fury: int = 0             # Rising Fury
var defended: int = 0         # Yin and Yang
var _oath: bool = false       # Blood Oath: the next skill
var _cover: bool = false      # Night Cover: the next hit taken
var _ward_used: bool = false
var _flame_wait: int = 0      # Lingering Flame: hero turns until it can act again
var _killed_wave: int = -1
var _flash: Dictionary = {}   # id -> until (ticks msec)


## What the player wears now.
static func worn() -> GearPassives:
	var tree: SceneTree = Engine.get_main_loop() as SceneTree
	var list: Array[Dictionary] = []
	for item: Dictionary in tree.root.get_node("InventoryManager").call("get_equipped_items"):
		list.append(tree.root.get_node("DataManager").call("get_equipment", str(item.get("templateId", ""))) as Dictionary)
	return of(list)


static func of(templates: Array[Dictionary]) -> GearPassives:
	var g := GearPassives.new()
	for t: Dictionary in templates:
		var s: Dictionary = t.get("signature", {}) as Dictionary
		if s.is_empty(): continue
		var own: Dictionary = s.duplicate()
		own["kind"] = str(t.get("kind", ""))
		g.sig[str(s["id"])] = own
	return g


func has(id: String) -> bool: return sig.has(id)
func val(id: String, field: String = "value") -> float: return float((sig[id] as Dictionary).get(field, 0.0))


func _act(id: String, what: String = "") -> void:
	_flash[id] = Time.get_ticks_msec() + FLASH_MS
	(Engine.get_main_loop() as SceneTree).root.get_node("EventBus").emit_signal("gear_triggered", id, str((sig[id] as Dictionary)["kind"]), what)


func on_turn_start(fsm: BattleFSM, player_turn: bool) -> void:
	if not player_turn or sig.is_empty(): return
	_flame_wait = maxi(0, _flame_wait - 1)
	if has("RISING_FURY"): fury = mini(roundi(val("RISING_FURY", "most")), fury + 1)
	if has("SANCTUM_GRACE") and fsm.player_hp > 0 and fsm.player_hp < fsm.player_max_hp:
		fsm._heal_player(maxi(1, roundi(float(fsm.player_max_hp - fsm.player_hp) * val("SANCTUM_GRACE")))); _act("SANCTUM_GRACE")


## Every answer to a hit ("PERFECT_PARRY", "PARRY", "PERFECT_DODGE", "DODGE", "HIT").
func on_defense(fsm: BattleFSM, outcome: String) -> void:
	if sig.is_empty(): return
	if outcome == "HIT": stars = 0; return
	if not outcome in ["PERFECT_PARRY", "PARRY", "PERFECT_DODGE", "DODGE"]: return
	if has("STAR_CLUSTER") and outcome.begins_with("PERFECT"): stars = mini(roundi(val("STAR_CLUSTER", "most")), stars + 1)
	if has("BLOOD_OATH") and outcome == "PERFECT_PARRY": _oath = true
	if has("NIGHT_COVER") and outcome == "PERFECT_DODGE": _cover = true
	if has("DEMON_THORNS") and outcome.ends_with("PARRY"): _thorns(fsm, "DEMON_THORNS")
	if has("VIOLET_THORNS") and outcome == "PERFECT_DODGE": _thorns(fsm, "VIOLET_THORNS")
	if has("YIN_YANG"):
		defended += 1
		if defended >= roundi(val("YIN_YANG")): defended = 0; fsm._set_player_ap(fsm.player_ap + 1); _act("YIN_YANG")


func _thorns(fsm: BattleFSM, id: String) -> void:
	if fsm.enemy_hp <= 0: return
	fsm.relics._strike(fsm, val(id)); _act(id, "thorns")


## How much harder the hero's next hit is. It changes nothing, so the damage shown on a skill (SkillFacts.estimate) can ask too.
func dealt(fsm: BattleFSM, is_counter: bool) -> float:
	if sig.is_empty(): return 1.0
	var m: float = 1.0
	if _oath and not is_counter: m *= 1.0 + val("BLOOD_OATH")
	if stars > 0: m *= 1.0 + val("STAR_CLUSTER") * float(stars)
	if fury > 0: m *= 1.0 + val("RISING_FURY") * float(fury)
	if _pierces(fsm): m *= 1.0 + val("HEARTPIERCER")
	if _thirsts(fsm): m *= 1.0 + val("BLOODTHIRST")
	if _calls(fsm): m *= 1.0 + val("ABYSS_CALL")
	return m


func _pierces(fsm: BattleFSM) -> bool: return has("HEARTPIERCER") and bool(fsm._stunned["enemy"])
func _thirsts(fsm: BattleFSM) -> bool: return has("BLOODTHIRST") and float(fsm.player_hp) < float(fsm.player_max_hp) * val("BLOODTHIRST", "under")
func _calls(fsm: BattleFSM) -> bool: return has("ABYSS_CALL") and float(fsm.enemy_hp) < float(fsm.enemy_max_hp) * val("ABYSS_CALL", "under")


## A damaging action has landed.
func on_hit(fsm: BattleFSM, crit: bool, is_counter: bool) -> void:
	if _oath and not is_counter: _oath = false
	if not crit or not has("MOONWOUND") or fsm.enemy_hp <= 0: return
	var list: Array = fsm._statuses["enemy"]
	for i: int in range(list.size() - 1, -1, -1):
		if str((list[i] as Dictionary).get("src", "")) == BLEED_SRC: list.remove_at(i)
	list.append({"type": "BLEED", "src": BLEED_SRC, "damagePerTurn": maxi(1, roundi(float(fsm.player_stats.get("attack", 0)) * val("MOONWOUND"))), "duration": roundi(val("MOONWOUND", "turns"))})
	_act("MOONWOUND")


func on_cast(fsm: BattleFSM, cost: int) -> void:
	if not has("LINGERING_FLAME") or _flame_wait > 0 or cost < roundi(val("LINGERING_FLAME", "cost")): return
	_flame_wait = roundi(val("LINGERING_FLAME"))
	fsm._set_player_ap(fsm.player_ap + 1); _act("LINGERING_FLAME")


func on_stagger(fsm: BattleFSM) -> void:
	if has("BROKEN_GUARD"): fsm._set_player_ap(fsm.player_ap + roundi(val("BROKEN_GUARD"))); _act("BROKEN_GUARD")


## The enemy is down (once each wave). The AP goes with the hero to the next fight (RunCarry).
func on_check(fsm: BattleFSM) -> void:
	if not has("SOUL_DRAIN") or fsm.enemy_hp > 0 or fsm.player_hp <= 0 or _killed_wave == fsm.wave_index: return
	_killed_wave = fsm.wave_index
	fsm._heal_player(maxi(1, roundi(float(fsm.player_max_hp) * val("SOUL_DRAIN")))); fsm._set_player_ap(fsm.player_ap + 1); _act("SOUL_DRAIN")


## A hit gets through: `res` {hp, damage, ...} after the hero's own shields.
func incoming(res: Dictionary, fsm: BattleFSM) -> Dictionary:
	var full: int = int(res.get("damage", 0))
	if sig.is_empty() or full <= 0: return res
	var d: int = full
	if _cover: _cover = false; d = maxi(1, roundi(float(d) * (1.0 - val("NIGHT_COVER")))); _act("NIGHT_COVER")
	if shield > 0:
		var soaked: int = mini(shield, d)
		shield -= soaked; d -= soaked; _act("BLOOD_WARD", "soak")
	var out: Dictionary = res.duplicate()
	out["damage"] = d; out["hp"] = mini(fsm.player_hp, int(res["hp"]) + full - d)
	if int(res["hp"]) <= 0: out["hp"] = maxi(0, fsm.player_hp - d)   # a deadly hit was cut at 0
	if has("BLOOD_WARD") and not _ward_used and int(out["hp"]) > 0 and float(out["hp"]) < float(fsm.player_max_hp) * val("BLOOD_WARD", "under"):
		_ward_used = true; shield = maxi(1, roundi(float(fsm.player_max_hp) * val("BLOOD_WARD"))); _act("BLOOD_WARD", "shield")
	return out


## What the status row shows: the passives with something running, and for a moment those that have just acted.
func rows(fsm: BattleFSM) -> Array[Dictionary]:
	var n: Dictionary = {}
	if _oath: n["BLOOD_OATH"] = 0
	if _cover: n["NIGHT_COVER"] = 0
	if shield > 0: n["BLOOD_WARD"] = shield
	if stars > 0: n["STAR_CLUSTER"] = stars
	if fury > 0: n["RISING_FURY"] = fury
	if defended > 0: n["YIN_YANG"] = defended
	if fsm.enemy_hp > 0:
		if _pierces(fsm): n["HEARTPIERCER"] = 0
		if _thirsts(fsm): n["BLOODTHIRST"] = 0
		if _calls(fsm): n["ABYSS_CALL"] = 0
	var now: int = Time.get_ticks_msec()
	var out: Array[Dictionary] = []
	for id: String in sig:
		if not n.has(id) and int(_flash.get(id, 0)) <= now: continue
		var s: Dictionary = sig[id] as Dictionary
		out.append({"kind": id, "good": true, "kept": "relic", "n": int(n.get(id, 0)), "item": str(s["kind"]), "tint": Color.WHITE, "name": Loc.t(str(s["name"])), "desc": describe(s)})
	return out


## The passive's text with its number in it: a fraction as "15%", the rest whole.
static func describe(s: Dictionary) -> String:
	return Loc.t(str(s.get("desc", ""))).replace("{v}", number(float(s.get("value", 0.0))))


static func number(v: float) -> String:
	if v >= 1.0: return str(roundi(v))
	return ("%.1f%%" if absf(v * 100.0 - roundf(v * 100.0)) > 0.01 else "%.0f%%") % (v * 100.0)
