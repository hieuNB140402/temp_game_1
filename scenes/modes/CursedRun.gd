class_name CursedRun
extends RefCounted
## Cursed Expedition (17.3): a cleared campaign stage played again under up to 3 Curses from the shared library (ModeCatalog).
## Each Curse adds its `rewardPct` to the stage's gold, Upgrade Stones and Hell Ember (the stage reward and the bag); a defeat loses
## it all, as in any stage. A stage keeps its best Curse count (skulls on the Home banner); the first clear with the full count
## pays the stage's first-clear gems once more (`fullMarkGemsMult`). Save `cursed` {marks: {"ch:st": n}, last: [ids]}.
## Spec: docs/ai_specs/09_modes.md.


static func cfg() -> Dictionary: return ModeCatalog.cfg().get("cursed", {}) as Dictionary
static func max_curses() -> int: return maxi(1, int(cfg().get("maxCurses", 3)))
static func full_mark() -> int: return clampi(int(cfg().get("fullMark", 3)), 1, max_curses())
static func key(ch: int, st: int) -> String: return "%d:%d" % [ch, st]


static func store() -> Dictionary:
	var data: Dictionary = ModeCatalog._sm().get("data") as Dictionary
	if typeof(data.get("cursed")) != TYPE_DICTIONARY: data["cursed"] = {"marks": {}, "last": []}
	var s: Dictionary = data["cursed"] as Dictionary
	if typeof(s.get("marks")) != TYPE_DICTIONARY: s["marks"] = {}
	if typeof(s.get("last")) != TYPE_ARRAY: s["last"] = []
	return s


## CURSED is offered on a stage once the mode is open and that stage has been cleared.
static func available(ch: int, st: int) -> bool:
	if not ModeCatalog.is_open("CURSED"): return false
	var cleared: Dictionary = ((ModeCatalog._sm().get("data") as Dictionary).get("progression", {}) as Dictionary).get("clearedStages", {}) as Dictionary
	return bool(cleared.get(key(ch, st), false))


## The most Curses this stage was cleared with (0: never).
static func mark(ch: int, st: int) -> int: return int((store()["marks"] as Dictionary).get(key(ch, st), 0))


## Library Curses for these ids, in order, unknown ones and repeats dropped, at most max_curses(); each tagged source CURSE.
static func picks(ids: Array) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var seen: Array[String] = []
	for id: Variant in ids:
		var c: Dictionary = ModeCatalog.curse(str(id))
		if c.is_empty() or seen.has(str(id)) or out.size() >= max_curses(): continue
		c["source"] = "CURSE"
		seen.append(str(id)); out.append(c)
	return out


static func reward_pct(curses: Array) -> float:
	var t: float = 0.0
	for c: Variant in curses: t += float((c as Dictionary).get("rewardPct", 0.0))
	return t


## The last pick still valid in the library (the sheet opens with it).
static func last_pick() -> Array[String]:
	var out: Array[String] = []
	for c: Dictionary in picks(store()["last"] as Array): out.append(str(c.get("id", "")))
	return out


static func remember(ids: Array) -> void:
	var keep: Array = []
	for c: Dictionary in picks(ids): keep.append(str(c.get("id", "")))
	store()["last"] = keep


## Gems the first clear with the full count pays (times the modes' payout multiplier): 0 when the count is short or the stage already holds the full mark.
static func mark_gems(stage_data: Dictionary, count: int) -> int:
	if count < full_mark() or mark(int(stage_data.get("chapter", 1)), int(stage_data.get("stage", 1))) >= full_mark(): return 0
	return ModePay.amount("gems", float((stage_data.get("rewards", {}) as Dictionary).get("firstClearGems", 0)) * float(cfg().get("fullMarkGemsMult", 1.0)))   # a mode's gems: the payout multiplier


## A won Cursed stage is committed: the best count moves up. Returns true for a new best.
static func record(stage_key: String, count: int) -> bool:
	var marks: Dictionary = store()["marks"] as Dictionary
	if count <= int(marks.get(stage_key, 0)): return false
	marks[stage_key] = mini(count, max_curses())
	return true
