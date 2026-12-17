extends RefCounted
## The autoplay report (errors with backtraces, broken invariants, node counts, coverage) as text, shared by the
## desktop runner (tests/autoplay/autoplay.gd) and the on-device runner (AutoplayRunner.gd).


static func text(log: Logger, bot: RefCounted, seed_v: int, budget: float, perf: RefCounted = null) -> String:
	var out: PackedStringArray = []
	out.append("AUTOPLAY seed=%d game_seconds=%.0f" % [seed_v, budget])
	var errs: Dictionary = log.call("snapshot")
	out.append("== errors: %d distinct" % errs.size())
	for k: String in errs:
		var e: Dictionary = errs[k]
		out.append("  x%d (first at %.1fs) %s" % [int(e["count"]), float(e["first_t"]), k])
		out.append("      after: " + str(e.get("ctx", "")).left(500))
		if not str(e["bt"]).is_empty():
			out.append(str(e["bt"]).indent("      ").left(1400))
	out.append("== violations: %d distinct" % bot.get("checks").violations.size())
	for k: String in bot.get("checks").violations:
		var v: Dictionary = bot.get("checks").violations[k]
		out.append("  x%d (first at %.1fs) %s: %s" % [int(v["count"]), float(v["first_t"]), k, str(v["info"]).left(600)])
	out.append("== node count at each return Home: %s" % str(bot.get("checks").node_marks))
	out.append("== orphan nodes: %d" % int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)))
	var keys: Array = bot.get("cover").keys()
	keys.sort()
	var groups: Dictionary = {}
	for k: String in keys:
		var g: String = k.get_slice(":", 0)
		groups[g] = int(groups.get(g, 0)) + 1
	out.append("== coverage groups: %s" % str(groups))
	for k: String in keys:
		if not k.begins_with("press:home:"):
			out.append("  %s = %d" % [k, int(bot.get("cover")[k])])
	if perf != null:
		out.append_array(perf.call("lines"))
	out.append("AUTOPLAY_DONE")
	return "\n".join(out)
