class_name ModeScale
extends RefCounted
## What a mode's enemy numbers come from: the campaign (redesign phase 3, docs/ai_specs/11_combat_balance.md "Modes"). A mode enemy is the
## campaign node of the same role (and the same enemy) at a reference stage, times the mode's multiplier; the battle reads the node's
## `hpScale` and `atkScale` (`statScale` is their geometric mean, for display). One lookup for Bounty Hunt, Boss Rush, Survival Arena
## (best_node: the strongest the enemy has been up to the player's stage) and the Trial Tower, the Endless Abyss and Treasure Hunt
## (node_at: a fixed reference stage per floor / tier). No number lives here: the references and multipliers are in data/modes.json.

const NONE: Dictionary = {"role": "BOSS", "stage": "", "statScale": 1.0, "hpScale": 1.0, "atkScale": 1.0, "shieldLayers": 2}


static func _stages() -> Array: return ModeCatalog._dm().call("get_all_stages") as Array
static func key_of(st: Dictionary) -> String: return "%d:%d" % [int(st.get("chapter", 0)), int(st.get("stage", 0))]


## The place of a stage in stages.json's list ("1:10" is 9, "3:5" is 19); -1 when the key is not a stage.
static func stage_index(key: String) -> int:
	var all: Array = _stages()
	for i: int in all.size():
		if key_of(all[i] as Dictionary) == key: return i
	return -1


static func battle_nodes(st: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for v: Variant in st.get("nodes", []) as Array:
		if typeof(v) == TYPE_DICTIONARY and str((v as Dictionary).get("type", "")) == "BATTLE": out.append(v as Dictionary)
	return out


## The node of `role` on a stage: NORMAL is its first normal battle, ELITE its elite, BOSS its last battle (the finale).
static func role_node(st: Dictionary, role: String) -> Dictionary:
	var nodes: Array[Dictionary] = battle_nodes(st)
	if nodes.is_empty(): return {}
	if role == "BOSS": return nodes[nodes.size() - 1]
	for n: Dictionary in nodes: if str(n.get("role", "")) == role: return n
	return nodes[0]


## An elite node of the campaign fields a rank B enemy made stronger; `guard` in it holds the numbers of the rank A elite of that place, which is what the modes read.
## The numbers of a campaign node as a mode reads them: {role, stage, statScale, hpScale, atkScale, shieldLayers}; hpScale and atkScale
## default to statScale (a node without them), and an empty node is neutral.
static func pack(n: Dictionary, stage_key: String = "") -> Dictionary:
	if n.is_empty(): return NONE.duplicate()
	if n.has("guard"): n = n.merged(n["guard"] as Dictionary, true)
	var sc: float = float(n.get("statScale", 1.0))
	return {"role": str(n.get("role", "BOSS")), "stage": stage_key, "statScale": sc, "hpScale": float(n.get("hpScale", sc)), "atkScale": float(n.get("atkScale", sc)), "shieldLayers": int(n.get("shieldLayers", 2))}


## `pack`'s scales times `mult`, to the hundredth: {statScale, hpScale, atkScale}.
static func times(tn: Dictionary, mult: float) -> Dictionary:
	return {"statScale": snappedf(float(tn["statScale"]) * mult, 0.01), "hpScale": snappedf(float(tn["hpScale"]) * mult, 0.01), "atkScale": snappedf(float(tn["atkScale"]) * mult, 0.01)}


## True when the modes may take `eid`'s numbers from this node: his own, and for Malvok or Vaelor (rank A, the same strength) any node of either and every elite place (`guard`).
static func fields(n: Dictionary, eid: String) -> bool:
	if n.has("guard"): return _rank(eid) == "A"
	return str(n.get("enemyId", "")) == eid or (_rank(eid) == "A" and _rank(str(n.get("enemyId", ""))) == "A")


static func _rank(eid: String) -> String: return str((ModeCatalog._dm().call("get_enemy", eid) as Dictionary).get("rank", "")) if not eid.is_empty() else ""


## The node an enemy `enemy_id` of `role` stands as at campaign stage `ref` (its place in stages.json): the stage's own node of that role,
## except a BOSS whose enemy the stage's finale does not field (Veyrath, who ends only 1-10, 2-5 and 3-5): the nearest stage at or before
## `ref` whose finale fields him, and the finale of `ref` itself when there is none. An empty `enemy_id` takes the stage's own node.
static func node_at(role: String, enemy_id: String, ref: int) -> Dictionary:
	var all: Array = _stages()
	if all.is_empty(): return NONE.duplicate()
	var at: int = clampi(ref, 0, all.size() - 1)
	var own: Dictionary = role_node(all[at] as Dictionary, role)
	if role != "BOSS" or enemy_id.is_empty() or fields(own, enemy_id): return pack(own, key_of(all[at] as Dictionary))
	for i: int in range(at - 1, -1, -1):
		var fin: Dictionary = role_node(all[i] as Dictionary, "BOSS")
		if fields(fin, enemy_id): return pack(fin, key_of(all[i] as Dictionary))
	return pack(own, key_of(all[at] as Dictionary))


## The strongest node `eid` has been as an Elite or a Boss up to stage `lv` (a stage dictionary); an enemy not met yet takes its first
## appearance. This is what Bounty Hunt, Boss Rush and Survival Arena follow as the player clears stages.
static func best_node(eid: String, lv: Dictionary) -> Dictionary:
	var best: Dictionary = {}
	var first: Dictionary = {}
	var best_key: String = ""
	var first_key: String = ""
	var passed: bool = false
	for v: Variant in _stages():
		var st: Dictionary = v as Dictionary
		for nv: Variant in st.get("nodes", []) as Array:
			var n: Dictionary = nv as Dictionary
			if not fields(n, eid) or not str(n.get("role", "")) in ["ELITE", "BOSS"]: continue
			if first.is_empty(): first = n; first_key = key_of(st)
			if not passed and (best.is_empty() or float(pack(n)["statScale"]) > float(pack(best)["statScale"])): best = n; best_key = key_of(st)
		if int(st.get("chapter", 0)) == int(lv.get("chapter", -1)) and int(st.get("stage", 0)) == int(lv.get("stage", -1)): passed = true
	return pack(best, best_key) if not best.is_empty() else pack(first, first_key)
