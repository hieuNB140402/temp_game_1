class_name SkillFacts
extends RefCounted
## What the player needs to know of a skill in the middle of a fight: the damage it would do to THIS enemy right now (estimate) and its effects as
## short pieces with an icon (effects), for the hold card (SkillDetail) and the badges on the skill buttons (SkillDeck).

## The words of a skill's "info" (English) that have an icon, the longer ones first: a word found is taken out before the next is looked for.
const WORDS: Array = [["Crimson Mark", "crimson_mark"], ["Corrupted form", "corrupted"], ["Lifesteal", "lifesteal"], ["Counter-blast", "flame_body"], ["Counter", "counter"], ["Armor Break", "armor_break"],
	["Armor pierce", "pierce"], ["ignores armor", "pierce"], ["Enfeeble", "enfeeble"], ["Fracture", "fracture"], ["Bleed", "bleed"], ["Weak", "weaken"], ["Fire shield", "fire_shield"], ["Wide guard", "parry_up"],
	["Shield", "shield"], ["Atk Up", "atk_up"], ["+35% damage", "atk_up"], ["takes 50% more damage", "armor_break"], ["Hexburn", "hexburn"], ["Moonmark", "moonmark"], ["Moonwick", "moonwick"], ["Iron Veil", "iron_veil"],
	["Ward", "ward"], ["Spellmirror", "spellmirror"], ["Astral", "astral_might"], ["renews curses", "enfeeble fracture"], ["cannot be healed", "heal_block"], ["Heal", "heal"], ["heal", "heal"], ["removes debuffs", "cleanse"],
	["always crits", "crit"], ["one more action", "extra"], ["Mark", "mark"], ["Karma Fire", "karma_fire"], ["KF", "karma_fire"], ["Inferno", "inferno"], ["Purgatory", "purgatory"], ["Asura", "realm"], ["Ash", "ash"], ["Break", "break"]]

static var _ap: RegEx


## [[icon kinds, text]] of the pieces of `sk`'s info line, without its hit count and its plain AP gain (the card shows those as numbers).
static func effects(sk: Dictionary) -> Array:
	var out: Array = []
	var src: PackedStringArray = str(sk.get("info", "")).split(" | ")
	var shown: PackedStringArray = SkillLevels.text(Loc.t(str(sk.get("info", ""))), str(sk.get("id", "")), int(sk.get("level", 1))).split(" | ")
	if shown.size() != src.size(): return out
	for i: int in range(src.size()):
		var kinds: Array[String] = kinds_of(src[i])
		if kinds.is_empty(): continue
		var t: String = (" " + shown[i] + " ").replace("KF", Loc.t("Karma Fire")).replace("NH", Loc.t("Karma Fire")).strip_edges()   # the short form is for the small rows
		out.append([kinds, t.left(1).to_upper() + t.substr(1)])
	return out


## Every icon a piece of an info line names, in the order of its words; none for a hit count or a plain "+1 AP".
static func kinds_of(piece: String) -> Array[String]:
	if _ap == null: _ap = RegEx.create_from_string("\\+\\d+ AP\\b")
	var at: Array = []   # [place, kind]
	var ap: RegExMatch = _ap.search(piece)
	if ap != null and ap.get_string() != piece: at.append([ap.get_start(), "energy"])
	for w: Array in WORDS:
		var word: String = str(w[0])
		while piece.contains(word):
			var p: int = piece.find(word)
			for kind: String in str(w[1]).split(" "): at.append([p, kind])
			piece = piece.substr(0, p) + "_".repeat(word.length()) + piece.substr(p + word.length())
	at.sort_custom(func(a: Array, b: Array) -> bool: return int(a[0]) < int(b[0]))
	var out: Array[String] = []
	for e: Array in at:
		if not out.has(str(e[1])): out.append(str(e[1]))
	return out


## What `sk` brings (its "icons" in skills.json), or with `with` what makes it stronger or what it spends ("iconsWith").
static func badges(sk: Dictionary, with: bool = false) -> Array[String]:
	var out: Array[String] = []
	out.assign(sk.get("iconsWith" if with else "icons", []) as Array)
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
