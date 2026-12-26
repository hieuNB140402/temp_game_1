class_name SkillFacts
extends RefCounted
## What the player needs to know of a skill in the middle of a fight: the damage it would do to THIS enemy right now (estimate) and its effects as
## short pieces with an icon (effects), for the hold card (SkillDetail) and the badges on the skill buttons (SkillDeck).

## The first word found in a piece of a skill's "info" (English) gives its icon.
const WORDS: Array = [["Crimson Mark", "crimson_mark"], ["Corrupted form", "corrupted"], ["Lifesteal", "lifesteal"], ["Counter", "counter"], ["Break:", "break"], ["Armor Break", "armor_break"], ["Enfeeble", "enfeeble"], ["Fracture", "fracture"], ["Bleed", "bleed"], ["Weak", "weaken"],
	["Shield", "shield"], ["Atk Up", "atk_up"], ["Hexburn", "hexburn"], ["Moonmark", "moonmark"], ["Moonwick", "moonwick"], ["Iron Veil", "iron_veil"], ["Ward", "ward"], ["Spellmirror", "spellmirror"],
	["Astral", "astral_might"], ["renews curses", "enfeeble"], ["Heal", "heal"], ["heal", "heal"], ["debuffs", "break"], ["Armor pierce", "armor_break"], ["Mark", "mark"], ["KF", "karma_fire"], ["Inferno", "inferno"],
	["Purgatory", "purgatory"], ["Asura", "realm"], ["Ash", "ash"], ["Break", "break"]]


## [[icon kind, text]] of the pieces of `sk`'s info line, without its hit count and its plain AP gain (the card shows those as numbers).
static func effects(sk: Dictionary) -> Array:
	var out: Array = []
	var src: PackedStringArray = str(sk.get("info", "")).split(" | ")
	var shown: PackedStringArray = SkillLevels.text(Loc.t(str(sk.get("info", ""))), str(sk.get("id", "")), int(sk.get("level", 1))).split(" | ")
	if shown.size() != src.size(): return out
	for i: int in range(src.size()):
		for w: Array in ([["AP", "energy"]] if _gives_ap(src[i]) else WORDS):
			if src[i].contains(str(w[0])):
				var t: String = (" " + shown[i] + " ").replace("KF", Loc.t("Karma Fire")).replace("NH", Loc.t("Karma Fire")).strip_edges()   # the short form is for the small rows
				out.append([str(w[1]), t.left(1).to_upper() + t.substr(1)])
				break
	return out


## A piece that is about AP won on a condition ("+1 AP (+2 if Weak)", "on Break: +1 AP"): the statuses it names are not what it does.
static func _gives_ap(piece: String) -> bool:
	return piece.begins_with("on Break: +") and piece.ends_with(" AP") or (piece.begins_with("+") and piece.contains(" AP "))


## The icons for a skill button: at most `most`, each once.
static func badges(sk: Dictionary, most: int = 2) -> Array[String]:
	var out: Array[String] = []
	for e: Array in effects(sk):
		if out.size() < most and not out.has(str(e[0])): out.append(str(e[0]))
	return out


## The damage `sk` would do to the enemy as both stand now, without a critical hit; {total, per_hit, hits, percent} or {} for a skill that does none. The
## same steps as PlayerActionResolver.resolve, none of its effects.
static func estimate(fsm: BattleFSM, sk: Dictionary) -> Dictionary:
	if fsm == null or fsm.enemy_hp <= 0 or fsm.player_stats.is_empty() or bool(sk.get("selfOnly", false)): return {}
	var c: Dictionary = PlayerActionResolver.ctx(fsm)
	var k: KarmaCombat = fsm.karma
	var plan: Dictionary = k.plan(sk, c) if k != null else {}
	var total: int = 0
	var each: Array[int] = []
	var s: Dictionary = sk
	if not bool(sk.get("noDamage", false)) and float(sk.get("damageMultiplier", 0.0)) > 0.0:
		s = SkillEffects.prepare(sk, fsm.player_hp, fsm.player_max_hp, fsm.enemy_hp, fsm.enemy_max_hp)
		if k != null: s = k.shape_skill(s, plan, c)
		var next_pct: float = fsm.relics._next_skill_pct   # shape() and boost() spend these: put back
		s = fsm.relics.shape(fsm, s, false)
		fsm.relics._next_skill_pct = next_pct
		var bonus: float = fsm.mech.hit_bonus
		s = fsm.mech.boost(s)
		fsm.mech.hit_bonus = bonus
		var m: float = 1.0   # what the enemy's curses and guards take off (their own functions also play effects)
		for st: Variant in fsm._statuses["player"]:
			if st is Dictionary and str((st as Dictionary).get("type", "")) == VeyrathSoulEye.WEAKEN: m *= float((st as Dictionary).get("dmgMult", 1.0))
		if fsm.passives.braced and bool(s.get("leap", false)): m *= 1.0 - clampf(float(fsm.passives.carapace.get("reduction", 0.3)), 0.0, 0.95)
		if fsm.affixes.guard_up: m *= 1.0 - clampf(fsm.affixes.num("GUARD", "cut", 0.6), 0.0, 0.95)
		s = RunRules.shape_skill(fsm, s, fsm.skill_cost(sk)).duplicate()
		var n: int = maxi(1, int(sk.get("hits", 1)))   # each blow is rounded by itself, as it lands (HitChain)
		s["damageMultiplier"] = float(s.get("damageMultiplier", 1.0)) * m
		var layers: int = 0 if bool(plan.get("ignoreShield", false)) else fsm.enemy_shield
		var a_blow: Callable = func(sk_: Dictionary) -> int: return int(CombatFormula.resolve_skill_hit(fsm.player_stats, sk_, fsm.enemy_data, 9999999, fsm.enemy_max_hp, 2, bool(fsm._stunned["enemy"]), 1 if bool(plan.get("forceCrit", false)) else 0, layers, 0.0)["damage"])
		for i: int in n:
			var one: Dictionary = s.duplicate(); one["damageMultiplier"] = float(s["damageMultiplier"]) * SkillEffects.part(sk, i) * (float(s.get("firstHit", 1.0)) if i == 0 else 1.0)
			each.append(int(a_blow.call(one))); total += each[i]
	if k != null and bool(plan.get("blast", false)):   # Netherworld Step sets every Karma Fire off
		total += roundi(float(k.stacks) * float(k.cfg.get("blastTrueDmgPerStackAtk", 0.6)) * float(plan.get("blastK", 1.0)) * float(fsm.player_stats["attack"]))
	if fsm.mech.hero != null: total += fsm.mech.hero.extra_damage(fsm, sk)
	if total <= 0: return {}
	var hits: int = maxi(1, int(sk.get("hits", 1)))
	return {"total": total, "hits": hits, "per_hit": roundi(float(total) / float(hits)), "each": each, "percent": roundi(100.0 * float(sk.get("damageMultiplier", 0.0)) * float(hits))}
