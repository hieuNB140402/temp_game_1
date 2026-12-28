class_name SkillLevels
extends RefCounted
## What a skill's level does (data/skill_tree.json `levels`): each level above 1 adds `effectPerLevel` of the skill's main effect. A blow: its
## damage. A heal or a guard: the heal, the Ward or the Shield. The Samurai's own: the blast of Netherworld Step, the bonus of the Mark, the
## counter-blast of Oni Possession, the wider Parry of Oni Guard (its fire shield is whole layers). AP, turns and stacks never change.

static var sim_level: int = 0                 # tools/sim: every skill at this level, whatever the save says


static func factor(level: int) -> float:
	return 1.0 + float(_cfg().get("effectPerLevel", 0.0)) * float(maxi(0, level - 1))


## The skill as `hero_id` has it now.
static func of(hero_id: String, skill_id: String) -> Dictionary:
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var sk: Dictionary = root.get_node("DataManager").call("get_skill", skill_id)
	return at(sk, sim_level if sim_level > 0 else int(root.get_node("SkillTreeManager").call("get_level", hero_id, skill_id)))


static func at(sk: Dictionary, level: int) -> Dictionary:
	if level <= 1 or sk.is_empty() or int(sk.get("apCost", 0)) <= 0: return sk
	var k: float = factor(level)
	var out: Dictionary = sk.duplicate(true)
	out["level"] = level
	var kf: Dictionary = out.get("karma", {}) as Dictionary
	var wd: Dictionary = out.get("warden", {}) as Dictionary
	var ba: Dictionary = out.get("bastion", {}) as Dictionary
	if float(sk.get("damageMultiplier", 0.0)) > 0.0:
		out["damageMultiplier"] = float(sk["damageMultiplier"]) * k
		for key: String in ["lostHpMult", "stackMult"]:   # Soulsever's growth is part of its damage
			if kf.has(key): kf[key] = float(kf[key]) * k
		for b: Variant in kf.get("bonus", []) as Array:
			if (b as Dictionary).has("mult"): (b as Dictionary)["mult"] = float((b as Dictionary)["mult"]) * k
	if kf.has("blast"): kf["blastK"] = k   # Netherworld Step cuts and sets the fire off: both grow
	if float(sk.get("damageMultiplier", 0.0)) <= 0.0:
		if kf.has("healPctPerAbsorb"): kf["healPctPerAbsorb"] = float(kf["healPctPerAbsorb"]) * k
		for key: String in ["mark", "body"]:
			if kf.has(key): kf[key + "K"] = k
		if wd.has("heal"):
			var hl: Array = wd["heal"] as Array
			for i: int in [0, 1, 3]: hl[i] = float(hl[i]) * k
		if bool((out.get("crimson", {}) as Dictionary).get("awaken", false)): (out["crimson"] as Dictionary)["awakenK"] = k   # the form's extra damage
		if wd.has("ward"): (wd["ward"] as Array)[0] = float((wd["ward"] as Array)[0]) * k
		if out.has("selfBuff"): (out["selfBuff"] as Dictionary)["parryWindowMs"] = roundi(float((out["selfBuff"] as Dictionary).get("parryWindowMs", 0)) * k)
	if sk.get("id", "") == "sk_aldric_bulwark":   # a guard that also strikes: both grow
		for key: String in ["shieldPct", "shieldPctIfParried"]: ba[key] = float(ba[key]) * k
	return out


## A skill's text (already translated) with the numbers that grow with its level brought up to date ("textNumbers").
static func text(txt: String, skill_id: String, level: int) -> String:
	if level <= 1: return txt
	for n: String in ((_cfg().get("textNumbers", {}) as Dictionary).get(skill_id, []) as Array):
		var v: float = n.trim_suffix("%").replace(",", ".").to_float() * factor(level)
		var now: String = ("%.2f" % v) if not n.ends_with("%") else (str(roundi(v)) if v >= 20.0 else "%.1f" % v)
		if n.contains(",") or Loc.comma_decimal(): now = now.replace(".", ",")
		txt = txt.replace(n, ("+" if n.begins_with("+") else "") + now + ("%" if n.ends_with("%") else ""))
	return txt


static func _cfg() -> Dictionary:
	return (Engine.get_main_loop() as SceneTree).root.get_node("DataManager").call("get_skill_levels") as Dictionary
