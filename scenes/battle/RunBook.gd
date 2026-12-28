class_name RunBook
extends RefCounted
## What rules the fight on screen, as sections of rows for RunSheet: the mode's aim, its conditions and rules (the Abyss's ladder, a Trial floor, a
## bounty's trait and conditions, the Curses, a wave's affixes, a stage's mutator and pact), then the Blessings held.

const RULE := Color("ff9c7a")
const AIM := Color("ffd95e")
const MUTATOR_ICONS: Dictionary = {"POISON_MIASMA": "drop", "BLIND_FOG": "fog", "INFERNAL_GROUND": "bolt", "BLOOD_SACRIFICE": "heart", "FROZEN_SOUL": "gem", "VOID_CURSE": "fog", "HOLLOW_MOON": "st_moon_dark", "BLACK_FLAME": "st_black_fire"}
const TITLES: Dictionary = {"ABYSS": "ENDLESS ABYSS", "TRIAL": "TRIAL TOWER", "TREASURE": "TREASURE HUNT", "BOUNTY": "BOUNTY HUNT", "SURVIVAL": "SURVIVAL ARENA"}
const AIMS: Dictionary = {
	"ABYSS": "Go down as far as you can. Every 5 floors your loot is banked; a fall loses only what came after.",
	"TRIAL": "Clear the floor under its rules. A try is lost only when you fall.",
	"TREASURE": "Reach the keeper at the end of the map. A fall keeps half the bag.",
	"BOUNTY": "Kill the target and meet every condition. Break one and the hunt fails; tries are free.",
	"BOSSRUSH": "Beat the bosses one after another. Your HP carries from boss to boss.",
	"SURVIVAL": "Hold out wave after wave. Your HP carries on, and milestone waves pay each week."}


## [{head, rows: [{art, name, desc, col}]}]
static func sections(em: Node) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var mode: String = str(em.get("mode"))
	var rules: Array[Dictionary] = []
	if mode == "BOUNTY":
		var b: Dictionary = BountyRun.bounty(int(em.get("stage")))
		_section(out, "CONDITIONS", _rows(b["conditions"] as Array, AIM))
		rules = _rows([b["trait"]], RULE)
	else:
		if mode == "BOSSRUSH" and (em.get("rush") as BossRushRun).variant != "NORMAL": rules = _rows([BossRushRun.variant_def((em.get("rush") as BossRushRun).variant)], RULE)
		if mode == "SURVIVAL": _section(out, "THIS ENEMY", _rows((em.call("get_current_node") as Dictionary).get("affixes", []) as Array, Color("c9a2ff")))
		var seen: Array[String] = []
		for e: Dictionary in (em.call("run_effects") as RunEffects).effects:
			if str(e["source"]) in ["BLESSING", "RELIC", "CONTRACT"] or str(e.get("desc", "")).is_empty() or seen.has(str(e.get("name", ""))): continue
			seen.append(str(e.get("name", ""))); rules.append(_row(e, RULE))
		if not (em.get("active_contract") as Dictionary).is_empty(): rules.append(_row(em.get("active_contract") as Dictionary, RULE))
	_section(out, "RULES OF THIS FIGHT", rules)
	var held: Array[Dictionary] = []
	for bl: Variant in em.get("active_blessings") as Array:
		var d: Dictionary = bl as Dictionary
		held.append({"art": RewardSheet._icon_for(d), "name": Loc.t(str(d.get("name", ""))), "desc": Loc.t(str(d.get("desc", ""))), "col": RewardSheet.RARITY_COLORS.get(str(d.get("rarity", "COMMON")), Color.WHITE)})
	_section(out, "YOUR BLESSINGS", held)
	return out


## What rules the fight, in one line of names: another one means that there is something new to read. Empty: nothing
## rules it, and the button does not show (Blessings alone do not bring it).
static func key(em: Node) -> String:
	var names: PackedStringArray = []
	for s: Dictionary in sections(em):
		if str(s["head"]) != "YOUR BLESSINGS":
			for r: Dictionary in s["rows"] as Array: names.append(str(r["name"]))
	return "|".join(names)


static func title(em: Node) -> String:
	if str(em.get("mode")) == "BOSSRUSH": return BossRushOverlay.title_of((em.get("rush") as BossRushRun).variant)
	return Loc.t(str(TITLES.get(str(em.get("mode")), "THIS EXPEDITION")))


static func aim(em: Node) -> String: return Loc.t(str(AIMS.get(str(em.get("mode")), "")))


static func _section(out: Array[Dictionary], head: String, rows: Array[Dictionary]) -> void:
	if not rows.is_empty(): out.append({"head": head, "rows": rows})


static func _rows(list: Array, col: Color) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for v: Variant in list: out.append(_row(v as Dictionary, col))
	return out


static func _row(d: Dictionary, col: Color) -> Dictionary:
	var id: String = str(d.get("mutator", d.get("id", "")))
	return {"art": str(d.get("icon", MUTATOR_ICONS.get(id, "skull"))), "name": Loc.t(str(d.get("name", ""))), "desc": Loc.t(str(d.get("desc", ""))), "col": col}
