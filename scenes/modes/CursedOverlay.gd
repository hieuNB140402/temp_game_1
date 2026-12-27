class_name CursedOverlay
extends RefCounted
## The battle side of a Cursed Expedition (CursedRun): the call at the start, the strip tag, the run and victory lines.

const VIOLET: Color = Color("b06cff")


static func _curses(em: Node) -> Array:
	if em == null or not bool(em.get("active_run")) or str(em.get("mode")) != "STAGE": return []
	return em.get("curses") as Array


## The first node of a Cursed run names its Curses and their extra loot.
static func announce(ov: ExpeditionOverlay) -> void:
	var cs: Array = _curses(ov._em())
	if cs.is_empty() or int(ov._em().get("node_index")) != 0 or int(ov._em().get("battles_cleared")) != 0: return
	var names: Array[String] = []
	for c: Variant in cs: names.append(Loc.t(str((c as Dictionary).get("name", ""))))
	AbyssOverlay.toast(ov, Loc.t("CURSED EXPEDITION  +%d%% LOOT") % roundi(CursedRun.reward_pct(cs) * 100.0), "  •  ".join(names), VIOLET)


## "  •  [CURSED x3 +60%]" for the strip; empty outside a Cursed run.
static func strip_tag(em: Node) -> String:
	var cs: Array = _curses(em)
	return "" if cs.is_empty() else Loc.t("  •  [CURSED x%d +%d%%]") % [cs.size(), roundi(CursedRun.reward_pct(cs) * 100.0)]


## The victory card's lines: the Curses' extra, and the first clear with the full count.
static func victory_lines(bonus: Dictionary) -> String:
	var n: int = int(bonus.get("curseCount", 0))
	if n <= 0: return ""
	var out: String = "\n" + Loc.t("Cursed x%d: +%d%% gold, stones, Hell Ember") % [n, roundi(float(bonus.get("cursePct", 0.0)) * 100.0)]
	if int(bonus.get("markGems", 0)) > 0: out += "\n" + Loc.t("FIRST CLEAR WITH %d CURSES: +%s Gems") % [n, UiKit.fmt_short(int(bonus["markGems"]))]
	return out
