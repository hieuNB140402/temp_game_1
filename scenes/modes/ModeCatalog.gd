class_name ModeCatalog
extends RefCounted
## What every game mode shares (data/modes.json): when a mode opens, and the Curse library (Endless Abyss milestones, Cursed
## Expedition, Boss Rush's Cursed variant). A Curse is a run effect (RunEffects) plus `rewardPct`; one that names a `mutator`
## takes that mutator's rule (data/expedition.json) under its own name. Spec: docs/ai_specs/09_modes.md.


static func _dm() -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node("DataManager")
static func _sm() -> Node: return (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager")
static func cfg() -> Dictionary: return _dm().call("get_modes_config") as Dictionary


## A mode is open once its unlock stage is cleared (no entry: open).
static func is_open(mode: String) -> bool:
	var u: Dictionary = (cfg().get("unlocks", {}) as Dictionary).get(mode, {}) as Dictionary
	if u.is_empty(): return true
	var cleared: Dictionary = ((_sm().get("data") as Dictionary).get("progression", {}) as Dictionary).get("clearedStages", {}) as Dictionary
	return bool(cleared.get(str(u.get("stage", "")), false))


static func lock_label(mode: String) -> String:
	return str(((cfg().get("unlocks", {}) as Dictionary).get(mode, {}) as Dictionary).get("label", "LOCKED"))


static func curses() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for c: Variant in cfg().get("curses", []) as Array:
		if typeof(c) == TYPE_DICTIONARY: out.append(resolved(c as Dictionary))
	return out


static func curse(id: String) -> Dictionary:
	for c: Dictionary in curses():
		if str(c.get("id", "")) == id: return c
	return {}


## A library entry with the rule of the mutator it names folded in (its own name, desc and icon kept).
static func resolved(c: Dictionary) -> Dictionary:
	var out: Dictionary = c.duplicate(true)
	var mid: String = str(c.get("mutator", ""))
	if not mid.is_empty():
		var m: Dictionary = _dm().call("get_mutator", mid) as Dictionary
		for k: Variant in m:
			if not out.has(k) and not str(k) in ["id", "name", "desc"]: out[k] = (m[k] as Variant)
	return out


## A one-line label that keeps its text whole: in every language but English (Vietnamese and German are about a quarter longer) its font steps down, never below 20, until the text fits its width.
static func fit_line(l: Label) -> void:
	if not Loc.is_en(): l.resized.connect(_shrink.bind(l))


static func _shrink(l: Label) -> void:
	if not l.has_meta("fit_base"): l.set_meta("fit_base", l.get_theme_font_size("font_size"))   # the size the caller chose; it comes back when the width allows
	var base: int = int(l.get_meta("fit_base"))
	var fit: int = base
	var f: Font = l.get_theme_font("font")
	if l.size.x > 0.0: fit = UiKit.near_px(f, l.atr(l.text), l.size.x, base, 20)
	while l.size.x > 0.0 and fit > 20 and f.get_string_size(l.atr(l.text), HORIZONTAL_ALIGNMENT_LEFT, -1, fit).x > l.size.x: fit -= 1
	if fit != l.get_theme_font_size("font_size") and l.size.x > 0.0: l.add_theme_font_size_override("font_size", fit)


## A Curse as a card for RewardSheet: the reward it adds is shown where a Blessing shows its rarity.
static func card(c: Dictionary) -> Dictionary:
	return {"id": str(c.get("id", "")), "name": str(c.get("name", "")), "rarity": "CURSE",
		"big": "+%d%%" % roundi(float(c.get("rewardPct", 0.0)) * 100.0), "sub": Loc.t("Loot"), "desc": str(c.get("desc", "")), "icon": str(c.get("icon", "skull"))}
