class_name StatusBook
extends RefCounted
## Every buff and debuff of the fight, read from the FSM in one place for the status strips under the HP bars (StatusStrip) and their
## explanation (StatusSheet): {kind, good, n (the corner number, 0 = none), name, desc}; "show": what stands beside the icon instead of n, "full": it can grow no more. The icons are assets/sprites/ui/status/<kind>.png
## (the owner's 64 x 64 pictures, art_src/ui_icons/make_small.py). `good` is good for the fighter who carries it.

const DIR: String = "res://assets/sprites/ui/status/"
## kind -> [name, what it does] (English keys: read through Loc.t; "%s" is the number the row passes on)
const TEXTS: Dictionary = {
	"ash": ["Ash stance", "A parry gives 1 more AP."],
	"inferno": ["Inferno stance", "Deals 35% more damage and takes 20% more."],
	"purgatory": ["Purgatory stance", "Takes 30% less damage; a Counterattack doubles Karma Fire."],
	"realm": ["Asura Realm", "The strength of all three stances at once. Turns left: %s."],
	"fire_shield": ["Fire shield", "Each layer stops one whole hit. Layers: %s."],
	"flame_body": ["Undying Flame Body", "A parry burns the enemy back. Turns left: %s."],
	"reverse_scale": ["Reverse Scale", "The last action was a Counterattack: Reverse Scale costs less and always crits."],
	"parry_up": ["Wide guard", "The parry window is wider. Turns left: %s."],
	"shield": ["Shield", "Takes the damage before HP. Left: %s."],
	"atk_up": ["Atk Up", "Deals %s more damage."],
	"counter": ["Counter", "Strikes back at every hit he defends. Turns left: %s."],
	"moonwick": ["Moonwick", "Each one adds 4% damage; the great spells spend them. Stacks: %s."],
	"ward": ["Ward", "Takes the damage before HP. Left: %s."],
	"iron_veil": ["Iron Veil", "Takes 15% less damage. Turns left: %s."],
	"spellmirror": ["Spellmirror", "The next hits are answered with a beam. Left: %s."],
	"astral_might": ["Astral Might", "Deals %s more damage."],
	"bleed": ["Bleed", "Loses HP at the start of each turn. Stacks: %s."],
	"burn": ["Burn", "Loses HP at the start of each turn. Stacks: %s."],
	"rust": ["Rust", "Heals are halved. Turns left: %s."],
	"miasma": ["Miasma", "Each stack makes the enemy hit 8% harder. Stacks: %s."],
	"daze": ["Daze", "Loses %s AP this turn."],
	"armor_break": ["Armor Break", "Takes %s more damage."],
	"blind": ["Blinded", "The enemy gives its cues late and without colour: listen."],
	"heal_block": ["Heal Block", "Heals are cut. Turns left: %s."],
	"weaken": ["Weak", "Deals %s less damage."],
	"bind": ["Bound", "The soul chain holds you: dodge or parry the next hit to break free."],
	"fear": ["Fear", "Takes more damage and loses AP. Turns left: %s."],
	"roar": ["Dragon Roar", "Enough roars that land will daze. Landed: %s."],
	"karma_fire": ["Karma Fire", "Burns every turn and feeds the great skills. Stacks: %s."],
	"mark": ["Hellfire Mark", "The next hit lands much harder: the first blow of the next skill. Turns left: %s."],
	"hexburn": ["Hexburn", "Loses HP at the start of each turn. Stacks: %s."],
	"moonmark": ["Moonmark", "Rift Execution and Sovereign Crescent shatter it for more damage. Turns left: %s."],
	"crimson_mark": ["Crimson Mark", "Loses HP at the start of each turn. It never fades: the heavy skills spend it. Stacks: %s."],
	"corrupted": ["Corrupted form", "Deals %s more damage now. Healing above half HP becomes damage, {max} at most. Every attack heals, but more damage is taken and HP stays at half. Lasts to the end of the run."],
	"enfeeble": ["Enfeeble", "Deals 15% less damage. Turns left: %s."],
	"fracture": ["Fracture", "Takes 15% more damage. Turns left: %s."],
	"layers": ["Shield layers", "Each layer cuts most of a hit. Left: %s. A Perfect Parry breaks one."],
	"bone_shield": ["Soul Bone Shield", "Takes the damage before HP. Left: %s."],
	"braced": ["Spined Carapace", "Leaping skills deal 30% less damage this turn."],
	"moon_wane": ["Waning moon", "The moon is dying. It goes out in %s turns: keep a shield or a heal for then."],
	"moon_dark": ["Dead moon", "The moon is out: the enemy hits %s harder this turn."],
	"moon_bright": ["Moonlight", "The moon is back: you deal %s more damage this turn. Spend your energy now."],
	"black_fire": ["Black flame", "Each flame burns your HP at the start of your turn. A Perfect Parry or Dodge puts them all out. Flames: %s."],
	"break_proof": ["Break proof", "The Break bar does not fill. Turns left: %s."],
}
const SAME_ICON: Dictionary = {"burn": "karma_fire", "layers": "shield"}
const STANCES: Array[String] = ["ash", "inferno", "purgatory", "realm"]

static var _tex: Dictionary = {}


static func icon(kind: String) -> Texture2D:
	var k: String = str(SAME_ICON.get(kind, kind))
	if not _tex.has(k): _tex[k] = load(EnergyIcon.DIR + "badge.png" if k == "energy" else DIR + k + ".png") as Texture2D
	return _tex[k] as Texture2D


## The icon of a row: a status's own, or the HD icon of a Relic / an affix.
static func picture(it: Dictionary) -> Texture2D: 
	if it.has("item"):
		var id: String = "eq_" + str(it["item"])
		if not _tex.has(id): _tex[id] = load("res://assets/sprites/items/%s.png" % id) as Texture2D   # kept: a picture nobody holds is gone when the row is drawn
		return _tex[id] as Texture2D
	return UiKit.icon(str(it["art"])) if it.has("art") else icon(str(it["kind"]))


static func _row(out: Array[Dictionary], kind: String, good: bool, n: int = 0, shown: String = "") -> void:
	var t: Array = TEXTS[kind] as Array
	var desc: String = Loc.t(str(t[1]))
	if desc.contains("%s"): desc = desc.replace("%s", shown if not shown.is_empty() else str(n))
	out.append({"kind": kind, "good": good, "n": n, "name": Loc.t(str(t[0])), "desc": desc})


static func _count(statuses: Array, type: String) -> int:
	var n: int = 0
	for st: Variant in statuses:
		if st is Dictionary and str((st as Dictionary).get("type", "")) == type and not str((st as Dictionary).get("source", "")) in ["warden", "crimson"]: n += 1
	return n


static func _pct(v: float) -> String: return "%d%%" % roundi(v * 100.0)


## The hero's side: his mechanic's statuses, the curses on him, then his Relics.
static func hero(fsm: BattleFSM) -> Array[Dictionary]:
	if fsm == null or fsm.mech == null: return []
	var out: Array[Dictionary] = _hero(fsm)
	out.append_array(fsm.relics.gear.rows(fsm))
	for id: String in fsm.relics.ids:
		var d: Dictionary = RelicVault.def(id)
		out.append({"kind": id, "good": true, "kept": "relic", "n": 0, "art": str(d.get("icon", "star")), "tint": Color.WHITE, "name": Loc.t(str(d.get("name", ""))), "desc": RelicVault.describe(id, maxi(1, RelicVault.level(id)))})
	var em: Node = fsm.get_node_or_null("/root/ExpeditionManager")
	if em != null and bool(em.get("active_run")) and str(em.get("mode")) == "BOSSRUSH":   # the Curses drawn for a Cursed Rush
		for c: Dictionary in (em.get("rush") as BossRushRun).curses:
			out.append({"kind": str(c["id"]), "good": false, "n": 0, "art": str(c.get("icon", "skull")), "tint": Color.WHITE, "name": Loc.t(str(c.get("name", ""))), "desc": Loc.t(str(c.get("desc", "")))})
	return out


static func _hero(fsm: BattleFSM) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var sky: SkyRule = fsm.run_fx.sky
	if sky != null:
		if sky.phase() == "bright": _row(out, "moon_bright", true, 0, _pct(sky.hero_mult() - 1.0))
		if sky.phase() == "wane": _row(out, "moon_wane", false, sky.until("dark"))
		if sky.flames > 0: _row(out, "black_fire", false, sky.flames)
	var k: KarmaCombat = fsm.karma
	if k != null:
		_row(out, STANCES[int(k.stance)], true, k.realm_turns)
		if k.shield > 0: _row(out, "fire_shield", true, k.shield)
		if k.body_turns > 0: _row(out, "flame_body", true, k.body_turns)
		if k.counter_last: _row(out, "reverse_scale", true)
	var b: BastionCombat = fsm.mech.hero
	if b is WardenCombat:
		var w: WardenCombat = b as WardenCombat
		if w.moonwick > 0: _row(out, "moonwick", true, w.moonwick)
		if w.shield > 0: _row(out, "ward", true, w.shield)
		if w.veil_turns > 0: _row(out, "iron_veil", true, w.veil_turns)
		if w.mirror_left > 0: _row(out, "spellmirror", true, w.mirror_left)
		if w.atk_turns > 0: _row(out, "astral_might", true, w.atk_turns, _pct(w.atk_up))
	elif b is CrimsonCombat:
		var c: CrimsonCombat = b as CrimsonCombat
		if c.dark:   # how much more she deals just now stands on the icon; it grows with the healing she cannot use
			_row(out, "corrupted", true, roundi(c.dealt * 100.0), _pct(c.dealt))
			out[-1]["show"] = "+" + _pct(c.dealt); out[-1]["full"] = c.dealt >= c.form("dealtMax") - 0.001
			out[-1]["desc"] = str(out[-1]["desc"]).replace("{max}", _pct(c.form("dealtMax")))
	elif b != null:
		if b.shield > 0: _row(out, "shield", true, b.shield)
		if b.atk_turns > 0: _row(out, "atk_up", true, b.atk_turns, _pct(b.atk_up))
		if b.counter_turns > 0: _row(out, "counter", true, b.counter_turns)
	for bf: Variant in fsm._buffs:
		if int((bf as Dictionary).get("parryDelta", 0)) > 0: _row(out, "parry_up", true, int((bf as Dictionary).get("turns", 1)))
	if fsm.player_hp <= 0: return out
	var list: Array = fsm._statuses["player"] as Array
	if _count(list, "BLEED") > 0: _row(out, "bleed", false, _count(list, "BLEED"))
	if _count(list, "BURN") > 0: _row(out, "burn", false, _count(list, "BURN"))
	if EnemyPassives.rust_turns(fsm) > 0: _row(out, "rust", false, EnemyPassives.rust_turns(fsm))
	if EnemyPassives.miasma_stacks(list) > 0: _row(out, "miasma", false, EnemyPassives.miasma_stacks(list))
	var daze: Dictionary = VeyrathRend.find(list, "DAZE")
	if not daze.is_empty() and (fsm.is_player_turn or not bool(daze.get("spent", false))): _row(out, "daze", false, int(daze.get("drained", daze.get("apLoss", 1))))
	if VeyrathRend.armor_turns(fsm) > 0: _row(out, "armor_break", false, VeyrathRend.armor_turns(fsm), _pct(VeyrathRend.taken(VeyrathRend.find(list, "ARMOR_BREAK"))))
	if not VeyrathGale.blind_status(fsm).is_empty(): _row(out, "blind", false)
	var hb: int = VeyrathSoulEye.turns(fsm, VeyrathSoulEye.HEAL_BLOCK)
	if hb > 0: _row(out, "heal_block", false, hb)
	var wk: int = VeyrathSoulEye.turns(fsm, VeyrathSoulEye.WEAKEN)
	if wk > 0: _row(out, "weaken", false, wk, _pct(1.0 - float(VeyrathRend.find(list, VeyrathSoulEye.WEAKEN).get("dmgMult", 1.0))))
	if VeyrathSoulEye.bound(fsm): _row(out, "bind", false)
	if VeyrathNightfall.fear_turns(fsm) > 0: _row(out, "fear", false, VeyrathNightfall.fear_turns(fsm))
	var roar: Array = fsm.get_meta(VaelorRoar.META, []) as Array
	if roar.size() == 2 and int(roar[0]) == fsm.moves.turns and int(roar[1]) > 0 and not fsm.is_player_turn: _row(out, "roar", false, int(roar[1]))
	return out


static func enemy(fsm: BattleFSM) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if fsm == null or fsm.mech == null or fsm.enemy_hp <= 0: return out
	for id: String in fsm.affixes.ids:   # a Survival enemy: what it is, dimmed once spent
		var d: Dictionary = fsm.affixes.defs[id] as Dictionary
		var spent: bool = (id == "REGEN" and fsm.affixes.regen_used) or (id == "GUARD" and not fsm.affixes.guard_up)
		var tint: Color = Color(0.4, 0.4, 0.45, 0.8) if spent else Color.WHITE.lerp(Color(str(d.get("color", "#ffffff"))), 0.45)
		var word: String = "" if not spent else "  " + Loc.t("(SPENT)" if id == "REGEN" else "(BROKEN)")
		out.append({"kind": id, "good": true, "kept": "affix", "n": 0, "art": str(d.get("icon", "star")), "tint": tint, "name": Loc.t(str(d.get("name", ""))) + word, "desc": Loc.t(str(d.get("desc", "")))})
	if fsm.run_fx.sky != null and fsm.run_fx.sky.phase() == "dark": _row(out, "moon_dark", true, 0, _pct(fsm.run_fx.foe_mult() - 1.0))
	if fsm.enemy_shield > 0: _row(out, "layers", true, fsm.enemy_shield)
	if VeyrathFrenzy.shield(fsm) > 0: _row(out, "bone_shield", true, VeyrathFrenzy.shield(fsm))
	if fsm.passives.braced: _row(out, "braced", true)
	if fsm.mech.break_immune > 0: _row(out, "break_proof", true, fsm.mech.break_immune)
	var k: KarmaCombat = fsm.karma
	if k != null:
		if k.stacks > 0: _row(out, "karma_fire", false, k.stacks)
		if k.mark_turns > 0: _row(out, "mark", false, k.mark_turns)
		if k.brittle_turns > 0: _row(out, "armor_break", false, k.brittle_turns, _pct(float(k.cfg.get("brittleTaken", 1.25)) - 1.0))
	var b: BastionCombat = fsm.mech.hero
	if b is WardenCombat:
		if WardenCombat.hex_stacks(fsm) > 0: _row(out, "hexburn", false, WardenCombat.hex_stacks(fsm))
		for d: String in ["MOONMARK", "ENFEEBLE", "FRACTURE"]:
			if b.has(d): _row(out, d.to_lower(), false, int(b.debuffs[d]))
	elif b != null:
		if CrimsonCombat.mark_count(fsm) > 0: _row(out, "crimson_mark", false, CrimsonCombat.mark_count(fsm))
		if b.has("ARMOR_BREAK"): _row(out, "armor_break", false, int(b.debuffs["ARMOR_BREAK"]), _pct(float(b.cfg.get("armorBreakTaken", 0.2))))
		if b.has("WEAK"): _row(out, "weaken", false, int(b.debuffs["WEAK"]), _pct(float(b.cfg.get("weakDealt", 0.25))))
	var list: Array = fsm._statuses["enemy"] as Array
	if _count(list, "BLEED") > 0: _row(out, "bleed", false, _count(list, "BLEED"))
	if _count(list, "BURN") > 0: _row(out, "burn", false, _count(list, "BURN"))
	return out
