class_name SkillEffects
extends RefCounted
## Pure helpers for data-driven skill mechanics: HP cost, self buffs, lost-HP scaling, execute bonus, multi-hit.


## Hero data with the player's equipped skill-tree loadout (heroes without a tree keep their default skillIds).
static func hero_with_loadout(base: Dictionary, hero_id: String) -> Dictionary:
	var hd: Dictionary = base.duplicate(true)
	var stm: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("SkillTreeManager")
	if stm != null and bool(stm.call("has_tree", hero_id)):
		hd["skillIds"] = stm.call("get_loadout", hero_id)
	if TutorialCoach.on(): hd["skillIds"] = (TutorialCoach.cfg()["skills"] as Array).duplicate()   # a replay, too, teaches his first three
	return hd


## Length (ms) of the in-place ritual clip played before the dash; shifts the impact and action timeline.
static func windup_ms(skill: Dictionary) -> int:
	return maxi(0, int(skill.get("windupMs", 0)))


## Extra ms the FSM adds to the action timeline. Self-only skills have no dash and strike, so their clip replaces most of the default action.
## "impactMs" moves a skill's blow later than the usual 340 ms (Huyết Viêm Thập Tự: the X lands at 720 ms); the whole action grows with it.
static func timeline_extra_ms(skill: Dictionary) -> int:
	var clip: int = windup_ms(skill)
	return maxi(0, clip - 600) if bool(skill.get("selfOnly", false)) else clip + maxi(0, int(skill.get("impactMs", 340)) - 340)


## When the action lands, ms from its start. A self-only skill's "landMs" puts it at a beat inside its clip (Ashen Awakening: she turns, and her HP falls, as the fire breaks out).
static func land_ms(skill: Dictionary, usual: int) -> int:
	return int(skill["landMs"]) if skill.has("landMs") else usual + timeline_extra_ms(skill)


## When each blow of a skill lands, ms from its start: "hitMs" in the data (one a blow, on the fight's own clock), else all of them at the impact.
static func hit_times(skill: Dictionary, impact_ms: int) -> Array[int]:
	var out: Array[int] = []
	var own: Array = skill.get("hitMs", []) as Array
	var n: int = maxi(1, int(skill.get("hits", 1)))
	for i: int in range(n): out.append(int(own[i]) if own.size() == n and n > 1 else impact_ms)
	return out


static func hp_cost(skill: Dictionary, hp: int) -> int:
	var pct: float = float(skill.get("hpCostPct", 0.0))
	if pct <= 0.0 or hp <= 1:
		return 0
	return clampi(roundi(float(hp) * pct), 1, hp - 1)


## Returns a copy of `skill` with damage multiplier and status list resolved for the current fight state.
static func prepare(skill: Dictionary, hp: int, max_hp: int, enemy_hp: int, enemy_max_hp: int) -> Dictionary:
	var out: Dictionary = skill.duplicate(true)
	var mult: float = float(skill.get("damageMultiplier", 1.0))
	var lost_ratio: float = 1.0 - clampf(float(hp) / float(maxi(1, max_hp)), 0.0, 1.0)
	mult += float(skill.get("scaleByLostHp", 0.0)) * lost_ratio
	var threshold: float = float(skill.get("executeThreshold", 0.0))
	if threshold > 0.0 and float(enemy_hp) / float(maxi(1, enemy_max_hp)) <= threshold:
		mult += float(skill.get("executeBonus", 0.0))
	var hits: int = maxi(1, int(skill.get("hits", 1)))
	out["damageMultiplier"] = mult * float(hits)
	if hits > 1:
		var repeated: Array = []
		for _i: int in range(hits):
			repeated.append_array((skill.get("statusEffects", []) as Array).duplicate(true))
		out["statusEffects"] = repeated
	return out


## Blow i's part (0 to 1) of what a skill is worth: even, or by its "hitShare" weights ([40, 100]: the second blow is the heavy one).
static func part(skill: Dictionary, i: int) -> float:
	var n: int = maxi(1, int(skill.get("hits", 1)))
	var w: Array = skill.get("hitShare", []) as Array
	if w.size() != n: return 1.0 / float(n)
	var sum: float = 0.0
	for v: Variant in w: sum += float(v)
	return float(w[i]) / sum


## Applies self buff and self statuses of a cast skill. Mutates `stats`, `buffs` and `player_statuses`.
static func on_cast(skill: Dictionary, stats: Dictionary, buffs: Array, player_statuses: Array) -> void:
	for st: Variant in skill.get("selfStatus", []):
		if typeof(st) == TYPE_DICTIONARY:
			player_statuses.append((st as Dictionary).duplicate())
	var cfg: Variant = skill.get("selfBuff", null)
	if typeof(cfg) != TYPE_DICTIONARY:
		return
	remove_buff(str(skill.get("id", "")), stats, buffs)
	var buff: Dictionary = {"id": str(skill.get("id", "")), "turns": int((cfg as Dictionary).get("turns", 1)), "reflectBurn": (cfg as Dictionary).get("reflectBurn", {})}
	var atk_delta: int = roundi(float(stats["attack"]) * float((cfg as Dictionary).get("atkPct", 0.0)))
	var parry_delta: int = int((cfg as Dictionary).get("parryWindowMs", 0))
	stats["attack"] = int(stats["attack"]) + atk_delta
	stats["parryWindowMs"] = int(stats["parryWindowMs"]) + parry_delta
	buff["atkDelta"] = atk_delta; buff["parryDelta"] = parry_delta
	buffs.append(buff)


static func remove_buff(buff_id: String, stats: Dictionary, buffs: Array) -> void:
	for i: int in range(buffs.size() - 1, -1, -1):
		var b: Dictionary = buffs[i]
		if str(b["id"]) == buff_id:
			stats["attack"] = maxi(1, int(stats["attack"]) - int(b["atkDelta"]))
			stats["parryWindowMs"] = maxi(10, int(stats["parryWindowMs"]) - int(b["parryDelta"]))
			buffs.remove_at(i)


## Call at the start of each player turn: counts buffs down and expires them.
static func tick_buffs(stats: Dictionary, buffs: Array) -> void:
	var expired: Array[String] = []
	for b: Variant in buffs:
		(b as Dictionary)["turns"] = int((b as Dictionary)["turns"]) - 1
		if int((b as Dictionary)["turns"]) <= 0:
			expired.append(str((b as Dictionary)["id"]))
	for bid: String in expired:
		remove_buff(bid, stats, buffs)


## Status to apply on the enemy when the player lands a Parry while a reflecting buff is active.
static func parry_reflect(buffs: Array) -> Dictionary:
	for b: Variant in buffs:
		var rb: Variant = (b as Dictionary).get("reflectBurn", {})
		if typeof(rb) == TYPE_DICTIONARY and not (rb as Dictionary).is_empty():
			return (rb as Dictionary).duplicate()
	return {}
