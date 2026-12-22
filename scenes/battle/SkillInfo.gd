class_name SkillInfo
extends RefCounted
## What a skill does, in short lines for the hold-to-inspect card: cost, damage and hits, break, pierce, drain, HP cost,
## status effects, the hero mechanic's own tags (Nghiệp Hỏa, stances) and, when the skill tree has one, its description.


static func cost_text(sk: Dictionary, cost: int) -> String:
	var gain: int = int(sk.get("apGain", 0))
	if cost == 0 and gain > 0:
		return "+%d AP" % gain
	return "%d AP" % cost


static func lines(sk: Dictionary, stats: Dictionary, desc: String) -> PackedStringArray:
	var out: PackedStringArray = []
	var hits: int = maxi(1, int(sk.get("hits", 1)))
	if not bool(sk.get("selfOnly", false)) and not bool(sk.get("noDamage", false)):
		out.append(Loc.t("Damage ×%.2f") % float(sk.get("damageMultiplier", 1.0)) + (("  ·  " + Loc.t("%d hits") % hits) if hits > 1 else ""))
	else:
		out.append("Self: no damage")
	var tags: PackedStringArray = []
	if int(sk.get("breakDamage", 0)) > 0:
		tags.append("Break %d" % int(sk.get("breakDamage", 0)))
	if float(sk.get("ignoreDefRatio", 0.0)) > 0.0:
		tags.append(Loc.t("Pierce %d%%") % roundi(float(sk.get("ignoreDefRatio", 0.0)) * 100.0))
	var drain: float = float(sk.get("lifestealRatio", 0.0)) + float(stats.get("lifestealBonus", 0.0))
	if drain > 0.0:
		tags.append(Loc.t("Drain %d%%") % roundi(drain * 100.0))
	if float(sk.get("hpCostPct", 0.0)) > 0.0:
		tags.append(Loc.t("HP cost %d%%") % roundi(float(sk.get("hpCostPct", 0.0)) * 100.0))
	if not tags.is_empty():
		out.append("  ·  ".join(tags))
	for st: Variant in (sk.get("statusEffects", []) as Array):
		if st is Dictionary:
			var d: Dictionary = st
			out.append("%s  ·  %s" % [Loc.t(str(d.get("type", d.get("id", "STATUS"))).capitalize()), Loc.n("%d turn", "%d turns", int(d.get("duration", d.get("turns", 1))))])
	if sk.has("info"):
		out.append(SkillLevels.text(Loc.t(str(sk["info"])), str(sk.get("id", "")), int(sk.get("level", 1))))
	if not desc.is_empty():
		out.append(SkillLevels.text(Loc.t(desc), str(sk.get("id", "")), int(sk.get("level", 1))))
	return out


## The skill tree's description of this skill for the hero (empty when the hero has no tree).
static func tree_desc(hero_id: String, skill_id: String, tree: SceneTree) -> String:
	var stm: Node = tree.root.get_node_or_null("SkillTreeManager") if tree != null else null
	if stm == null or not bool(stm.call("has_tree", hero_id)):
		return ""
	for nd: Dictionary in ((stm.call("get_tree_def", hero_id) as Dictionary).get("nodes", []) as Array):
		if str(nd.get("skillId", "")) == skill_id:
			return str(nd.get("desc", ""))
	return ""
