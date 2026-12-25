class_name CombatFormula
extends RefCounted
## Pure static combat formulas, hero stat aggregation, defense mitigation, and Break Gauge math.

const STUNNED_DAMAGE_MULTIPLIER: float = 1.30


## One piece of gear's stats at its level and its fixed passives. The rank belongs to the item (data/equipment.json); there is no
## drop-time multiplier any more.
static func compute_equipment_bonus(item_instance: Dictionary, template: Dictionary) -> Dictionary:
	if template.is_empty():
		return {"stats": {}, "passives": {}}
	var level: int = maxi(1, int(item_instance.get("level", 1)))
	var base_stats: Dictionary = template.get("baseStats", {})
	var growth: Dictionary = template.get("statGrowthPerLevel", {})
	var stats: Dictionary = {}
	for key: Variant in base_stats.keys():
		stats[key] = float(base_stats[key]) + float(growth.get(key, 0.0)) * float(level - 1)
	return {"stats": stats, "passives": template.get("passives", {})}


static func aggregate_hero_stats(hero_data: Dictionary, gear_bonuses: Array[Dictionary] = []) -> Dictionary:
	var base: Dictionary = hero_data.get("baseStats", {})
	var flat_hp: float = float(base.get("maxHp", 100))
	var flat_atk: float = float(base.get("attack", 10))
	var flat_def: float = float(base.get("defense", 0))
	var crit_rate: float = float(base.get("critRate", 0.0))
	var crit_damage: float = float(base.get("critDamage", 1.5))
	var start_ap: int = int(base.get("startAp", 3))
	var max_ap: int = int(base.get("maxAp", 9))
	var parry_window_ms: int = int(base.get("parryWindowMs", 120))
	var dodge_window_ms: int = int(base.get("dodgeWindowMs", 200))

	var hp_pct: float = 0.0
	var atk_pct: float = 0.0
	var def_pct: float = 0.0
	var break_bonus: float = float(base.get("breakDamageBonus", 0.0))   # a hero whose kit builds less Break than the others (heroes.json baseStats, redesign phase 2)

	for entry: Dictionary in gear_bonuses:
		var resolved: Dictionary = entry
		if entry.has("instance") and entry.has("template"):
			resolved = compute_equipment_bonus(entry["instance"], entry["template"])
		var stats: Dictionary = resolved.get("stats", {})
		var passives: Dictionary = resolved.get("passives", {})

		flat_hp += float(stats.get("maxHp", 0.0))
		flat_atk += float(stats.get("attack", 0.0))
		flat_def += float(stats.get("defense", 0.0))
		crit_rate += float(stats.get("critRate", 0.0))
		crit_damage += float(stats.get("critDamage", 0.0))

		hp_pct += float(passives.get("HP_PERCENT", 0.0))
		atk_pct += float(passives.get("ATK_PERCENT", 0.0))
		def_pct += float(passives.get("DEF_PERCENT", 0.0))
		crit_rate += float(passives.get("CRIT_RATE_BONUS", 0.0))
		crit_damage += float(passives.get("CRIT_DAMAGE_BONUS", 0.0))
		parry_window_ms += int(passives.get("PARRY_WINDOW_BONUS_MS", 0))
		dodge_window_ms += int(passives.get("DODGE_WINDOW_BONUS_MS", 0))
		start_ap += int(passives.get("START_AP_BONUS", 0))
		break_bonus += float(passives.get("BREAK_DAMAGE_BONUS", 0.0))

	return {
		"maxHp": maxi(1, roundi(flat_hp * (1.0 + hp_pct))),
		"attack": maxi(1, roundi(flat_atk * (1.0 + atk_pct))),
		"defense": maxi(0, roundi(flat_def * (1.0 + def_pct))),
		"critRate": clampf(crit_rate, 0.0, 1.0),
		"critDamage": maxf(1.0, crit_damage),
		"startAp": clampi(start_ap, 0, max_ap),
		"maxAp": max_ap,
		"parryWindowMs": maxi(10, parry_window_ms),
		"dodgeWindowMs": maxi(10, dodge_window_ms),
		"breakDamageMult": maxf(0.1, 1.0 + break_bonus),
		"lifestealBonus": 0.0,
	}


static func apply_blessing_modifiers(stats: Dictionary, mods: Dictionary) -> Dictionary:
	var out: Dictionary = stats.duplicate(true)
	if mods.is_empty():
		return out
	out["maxHp"] = maxi(1, roundi(float(stats["maxHp"]) * (1.0 + float(mods.get("maxHpPct", 0.0)))))
	out["attack"] = maxi(1, roundi(float(stats["attack"]) * (1.0 + float(mods.get("atkPct", 0.0)))))
	out["defense"] = maxi(0, roundi(float(stats["defense"]) * (1.0 + float(mods.get("defPct", 0.0)))))
	out["critRate"] = clampf(float(stats["critRate"]) + float(mods.get("critRate", 0.0)), 0.0, 1.0)
	out["critDamage"] = maxf(1.0, float(stats["critDamage"]) + float(mods.get("critDamage", 0.0)))
	out["parryWindowMs"] = maxi(25, int(stats["parryWindowMs"]) + int(mods.get("parryWindowMs", 0)))
	out["breakDamageMult"] = maxf(0.1, float(stats["breakDamageMult"]) + float(mods.get("breakMult", 0.0)))
	out["lifestealBonus"] = maxf(0.0, float(mods.get("lifestealRatio", 0.0)))
	for k: String in ["karmaBurnPct", "executeThreshold", "executeGoldPct"]: out[k] = float(mods.get(k, 0.0))   # Relics (data/relics.json)
	return out


static func calc_defense_mitigation(target_def: float, ignore_def_ratio: float = 0.0) -> float:
	var effective_def: float = maxf(0.0, target_def * (1.0 - clampf(ignore_def_ratio, 0.0, 1.0)))
	return 100.0 / (100.0 + effective_def)


static func roll_crit(crit_rate: float) -> bool:
	return randf() < clampf(crit_rate, 0.0, 1.0)


static func calculate_damage(
	attacker_atk: float,
	skill_mult: float,
	target_def: float,
	ignore_def_ratio: float = 0.0,
	is_crit: bool = false,
	attacker_crit_damage: float = 1.5,
	target_is_stunned: bool = false
) -> int:
	var mitigation: float = calc_defense_mitigation(target_def, ignore_def_ratio)
	var crit_mult: float = attacker_crit_damage if is_crit else 1.0
	var stun_mult: float = STUNNED_DAMAGE_MULTIPLIER if target_is_stunned else 1.0
	var raw_dmg: float = attacker_atk * skill_mult * mitigation * crit_mult * stun_mult
	return maxi(1, roundi(raw_dmg))


static func apply_break_damage(
	current_break: int,
	max_break: int,
	base_break_damage: int,
	break_mult: float = 1.0
) -> Dictionary:
	var added: int = maxi(0, roundi(float(base_break_damage) * maxf(0.0, break_mult)))
	var next_break: int = clampi(current_break + added, 0, maxi(1, max_break))
	return {
		"break": next_break,
		"added": added,
		"broken": max_break > 0 and next_break >= max_break,
	}


static func tick_status_list(statuses: Array[Dictionary]) -> Dictionary:
	var total_dot: int = 0
	var kept: Array[Dictionary] = []
	for eff: Dictionary in statuses:
		total_dot += maxi(0, int(eff.get("damagePerTurn", 0)))
		var dur: int = int(eff.get("duration", 1)) - 1
		if dur > 0:
			var next_eff: Dictionary = eff.duplicate()
			next_eff["duration"] = dur
			kept.append(next_eff)
	return {"dot": total_dot, "remaining": kept}


static func consume_status_burst(statuses: Array, st_type: String, mult: float) -> Dictionary:
	var kept: Array = []
	var total: int = 0
	for item: Variant in statuses:
		if typeof(item) == TYPE_DICTIONARY and str((item as Dictionary).get("type", "")) == st_type:
			total += int((item as Dictionary).get("damagePerTurn", 0)) * maxi(1, int((item as Dictionary).get("duration", 1)))
		else:
			kept.append(item)
	return {"burst": roundi(float(total) * mult) if total > 0 else 0, "remaining": kept}


static func roll_weighted_attack(attacks: Array, max_phase: int) -> Dictionary:
	var pool: Array[Dictionary] = []
	var total_w: float = 0.0
	for atk: Variant in attacks:
		if typeof(atk) == TYPE_DICTIONARY and int(atk.get("phase", 1)) <= max_phase and int(atk.get("maxPhase", 99)) >= max_phase \
				and not atk.has("opener") and not atk.has("reactTo"):   # an opener or a reaction is never rolled (EnemyMoves)
			pool.append(atk)
			total_w += maxf(1.0, float(atk.get("weight", 1)))
	if pool.is_empty():
		return {}
	var roll: float = randf() * total_w
	var acc: float = 0.0
	for atk: Dictionary in pool:
		acc += maxf(1.0, float(atk.get("weight", 1)))
		if roll <= acc:
			return atk
	return pool[0]


static func compute_victory_rewards(stage_data: Dictionary, cleared: Dictionary, double_loot: bool, bonus_loot: Dictionary = {}) -> Dictionary:
	var r: Dictionary = stage_data.get("rewards", {})
	var mult: int = 2 if double_loot else 1
	var ch: int = int(stage_data.get("chapter", 1))
	var st: int = int(stage_data.get("stage", 1))
	var key: String = "%d:%d" % [ch, st]
	var first_gems: int = int(r.get("firstClearGems", 0)) if not cleared.has(key) else 0
	var cp: float = 1.0 + float(bonus_loot.get("cursePct", 0.0))   # Cursed Expedition: the Curses' extra on gold, stones and Hell Ember
	return {
		"gold": roundi(float(int(r.get("gold", 0)) + int(bonus_loot.get("gold", 0))) * cp) * mult,
		"upgradeStones": roundi(float(int(r.get("upgradeStones", 0)) + int(bonus_loot.get("upgradeStones", 0))) * cp) * mult,
		"gems": int(r.get("gems", 0)) * mult + first_gems + int(bonus_loot.get("markGems", 0)),   # markGems: the first clear with 3 Curses
		"standardKeys": int(bonus_loot.get("standardKeys", 0)),
		"hellEmber": roundi(float(ember_drop(stage_data) + int(bonus_loot.get("hellEmber", 0))) * cp) * mult,
		"stageKey": key, "chapter": ch, "stage": st,
	}


## How many gear pieces a stage victory drops: the stage's rewards.equipmentDropChance (data/stages.json) rolled once, or stageRun.bossGearRolls
## times on an isBoss stage (data/economy.json), plus one sure roll with the double-loot ad. Each roll is a uniform pick from the stage's dropPool.
static func gear_roll_count(stage_data: Dictionary, double_loot: bool) -> int:
	var chance: float = Economy.gear_roll_chance(stage_data)
	var count: int = 1 if double_loot else 0
	for _i: int in range(Economy.gear_rolls(stage_data)):
		if randf() < chance:
			count += 1
	return count


## `count` pieces out of the stage's dropPool.
static func roll_drops(stage_data: Dictionary, count: int) -> Array[String]:
	var pool: Array = stage_data.get("rewards", {}).get("dropPool", [])
	var out: Array[String] = []
	for _i: int in range(count if not pool.is_empty() else 0): out.append(str(pool[randi() % pool.size()]))
	return out


static func ember_drop(stage_data: Dictionary) -> int:
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node_or_null("DataManager")
	if dm == null:
		return 0
	return int((dm.call("get_ember_drops") as Dictionary).get("bossClear" if bool(stage_data.get("isBoss", false)) else "stageClear", 0))


static func commit_victory_to_save(sm: Node, stage_data: Dictionary, double_loot: bool, bonus_loot: Dictionary = {}, im: Node = null, drops: Variant = null) -> Dictionary:
	var prog: Dictionary = sm.get("data").get("progression", {})
	var cleared: Dictionary = prog.get("clearedStages", {})
	var rew: Dictionary = compute_victory_rewards(stage_data, cleared, double_loot, bonus_loot)
	cleared[rew["stageKey"]] = true
	prog["clearedStages"] = cleared
	if int(bonus_loot.get("curseCount", 0)) > 0: rew["newCurseMark"] = CursedRun.record(str(rew["stageKey"]), int(bonus_loot["curseCount"]))
	var ch: int = int(rew["chapter"]); var st: int = int(rew["stage"])
	var dm: Node = sm.get_tree().root.get_node_or_null("DataManager") if sm.is_inside_tree() else null
	if ch > int(prog.get("highestChapter", 1)) or (ch == int(prog.get("highestChapter", 1)) and st >= int(prog.get("highestStage", 1))):
		if dm != null and not (dm.call("get_stage", ch, st + 1) as Dictionary).is_empty():
			prog["highestChapter"] = ch; prog["highestStage"] = st + 1
		elif dm != null and not (dm.call("get_stage", ch + 1, 1) as Dictionary).is_empty():
			prog["highestChapter"] = ch + 1; prog["highestStage"] = 1
		else:
			prog["highestChapter"] = ch; prog["highestStage"] = maxi(int(prog.get("highestStage", 1)), st)
	sm.get("data")["progression"] = prog
	for key: String in ["gold", "upgradeStones", "gems", "standardKeys", "hellEmber"]:
		if int(rew.get(key, 0)) > 0:
			sm.call("add_currency", key, int(rew[key]), false)
	var dropped: Array[String] = []
	if im != null:
		dropped.assign(drops as Array if drops != null else roll_drops(stage_data, gear_roll_count(stage_data, double_loot)))   # `drops`: rolled when the fight was won, to be shown
		for tid: String in dropped: im.call("add_equipment_instance", tid, 1, false)
	rew["droppedItems"] = dropped
	var won: Array = []   # Relics from the run's bag: new ones, or Hell Ember for a duplicate
	for rid: Variant in bonus_loot.get("relics", []): won.append(RelicVault.grant(str(rid), false))
	rew["relics"] = won
	sm.call("save_game")
	return rew


static func build_enemy_wave(enemy_data: Dictionary, stat_scale: float = 1.0, override_shields: int = -1, is_boss_role: bool = false) -> Dictionary:
	var bs: Dictionary = enemy_data.get("baseStats", {})
	var max_hp: int = maxi(1, roundi(float(bs.get("maxHp", 100)) * maxf(0.1, stat_scale)))
	var max_break: int = maxi(1, roundi(float(bs.get("maxBreakGauge", 100)) * CombatMech.gauge_mult(str(enemy_data.get("rank", "")))))   # data/mechanics.json stagger.gaugeMult / gaugeMultByRank
	var shields: int = override_shields if override_shields >= 0 else int(enemy_data.get("shieldLayers", 0))
	var p2: float = float(enemy_data.get("phase2ThresholdHpRatio", 0.0))
	if is_boss_role and p2 <= 0.0:
		p2 = 0.50
	return {
		"maxHp": max_hp, "hp": max_hp, "maxBreak": max_break, "break": 0,
		"phase": 1, "shieldLayers": maxi(0, shields), "p2Ratio": p2,
		"attack": roll_weighted_attack(enemy_data.get("attacks", []), 1),
	}


static func resolve_skill_hit(
	player_stats: Dictionary, skill: Dictionary, enemy_data: Dictionary,
	enemy_hp: int, enemy_max_hp: int, enemy_phase: int,
	enemy_stunned: bool, force_crit: int, shield_layers: int = 0, p2_override: float = -1.0
) -> Dictionary:
	var is_crit: bool = (force_crit == 1) if force_crit >= 0 else roll_crit(float(player_stats["critRate"]))
	var enemy_def: float = float(enemy_data.get("baseStats", {}).get("defense", 0))
	var dmg: int = calculate_damage(float(player_stats["attack"]), float(skill.get("damageMultiplier", 1.0)), enemy_def, float(skill.get("ignoreDefRatio", 0.0)), is_crit, float(player_stats["critDamage"]), enemy_stunned)
	if shield_layers > 0:
		var red: float = clampf(float(enemy_data.get("shieldDamageReduction", 0.80)), 0.0, 0.95)
		dmg = maxi(1, roundi(float(dmg) * (1.0 - red)))
	var next_hp: int = maxi(0, enemy_hp - dmg)
	var p2: float = p2_override if p2_override >= 0.0 else float(enemy_data.get("phase2ThresholdHpRatio", 0.0))
	var next_phase: int = 2 if (enemy_phase == 1 and p2 > 0.0 and next_hp > 0 and float(next_hp) / float(enemy_max_hp) <= p2) else enemy_phase
	return {"damage": dmg, "isCrit": is_crit, "hp": next_hp, "phase": next_phase, "phaseChanged": next_phase != enemy_phase}


static func resolve_enemy_hit(enemy_data: Dictionary, hit: Dictionary, player_stats: Dictionary, player_hp: int, atk_scale: float = 1.0) -> Dictionary:
	var dmg: int = calculate_damage(float(enemy_data.get("baseStats", {}).get("attack", 20)) * maxf(0.1, atk_scale), float(hit.get("damageMultiplier", 1.0)), float(player_stats["defense"]), float(hit.get("ignoreDefRatio", 0.0)))   # Veyrath: Đêm Tàn's finisher on a hero under 30%
	if hit.has("maxHpPct"): dmg = maxi(1, ceili(float(player_stats.get("maxHp", 100)) * float(hit["maxHpPct"])))   # a trap: a share of Max HP, armour or not
	var eff: Variant = hit.get("statusEffect", null)
	return {"damage": dmg, "hp": maxi(0, player_hp - dmg), "status": (eff as Dictionary).duplicate() if typeof(eff) == TYPE_DICTIONARY else {}}


static func load_hero_combat_stats(dm: Node, im: Node, hero_id: String) -> Dictionary:
	var hero_data: Dictionary = dm.call("get_hero", hero_id)
	var gear: Array[Dictionary] = []
	for item: Dictionary in im.call("get_equipped_items"):
		gear.append({"instance": item, "template": dm.call("get_equipment", str(item.get("templateId", "")))})
	return {"hero": hero_data, "stats": HeroLevels.apply(hero_id, aggregate_hero_stats(hero_data, gear))}   # the points of his levels on top
