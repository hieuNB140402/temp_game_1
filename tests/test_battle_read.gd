extends SceneTree
## Headless tests for what the battle screen tells the player (2026-12-23): the damage on the hold card is exactly what the skill does without a critical hit
## (every skill of the 3 heroes, bare and with statuses on both sides) and reading it changes nothing; every buff and debuff comes from StatusBook with an
## icon, a name and a text; every enemy attack has a name; every skill and basic attack has its picture, and its effects their icons.
##   godot --headless --path . -s tests/test_battle_read.gd        (prints READTEST pass=N fail=M)
const HEROES: Array[String] = ["hero_aldric_veyr", "hero_hellfire_samurai", "hero_althea_cineris", "hero_valeria_veyr"]
var ok: int = 0
var bad: int = 0
var fsm: BattleFSM


func chk(name: String, cond: bool) -> void:
	if cond: ok += 1
	else:
		bad += 1
		print("FAIL ", name)


func fresh(hero: String, enemy: String) -> void:
	if fsm != null: fsm.queue_free()
	fsm = BattleFSM.new()
	fsm.auto_process = false
	root.add_child(fsm)
	fsm.start_expedition_node(hero, root.get_node("DataManager").call("get_stage", 1, 1), {"enemyId": enemy, "role": "NORMAL"}, RunEffects.build([], {}, "NONE"))
	fsm.force_crit_override = 0
	fsm.hero_data["skillIds"] = (root.get_node("DataManager").call("get_hero", hero).get("skillIds", []) as Array).duplicate()
	fsm.enemy_max_hp = 100000; fsm.enemy_hp = 80000
	to_decision()


func to_decision() -> void:
	var g: int = 0
	while fsm.current_state != BattleFSM.State.PLAYER_DECISION and g < 800:
		fsm.step_combat(20); g += 1


## Every kind of modifier the formula knows, on both sides.
func dress() -> void:
	fsm.mech.hit_bonus = 0.25
	(fsm._statuses["player"] as Array).append({"type": "WEAKEN", "dmgMult": 0.8, "duration": 4})
	fsm.enemy_shield = 1
	var k: KarmaCombat = fsm.karma
	if k != null:
		k.stance = KarmaCombat.Stance.INFERNO; k.stacks = 5; k.mark_turns = 2; k.brittle_turns = 2
	var b: BastionCombat = fsm.mech.hero
	if b is CrimsonCombat:
		(b as CrimsonCombat).add_marks(fsm, 4); (b as CrimsonCombat).dark = true; (b as CrimsonCombat).dealt = 0.2
	elif b is WardenCombat:
		(b as WardenCombat).moonwick = 3; b.debuffs = {"MOONMARK": 2, "FRACTURE": 2}; b.atk_up = 0.2; b.atk_turns = 2
	elif b != null:
		b.debuffs = {"ARMOR_BREAK": 2, "WEAK": 2}; b.atk_up = 0.2; b.atk_turns = 2; b.shield = 50; b.shield_turns = 2


func _initialize() -> void:
	await process_frame
	var sm: Node = root.get_node("SaveManager")
	sm.save_path = "user://test_battle_read.dat"
	sm.reset_save()
	every_effect_has_its_icon()
	_estimates()
	_book()
	_names()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(sm.save_path))
	print("READTEST pass=%d fail=%d" % [ok, bad])
	quit(0 if bad == 0 else 1)


func _estimates() -> void:
	for hero: String in HEROES:
		var data: Dictionary = root.get_node("DataManager").call("get_hero", hero)
		var ids: Array = [data["basicAttackId"]] + (data["skillIds"] as Array)
		if hero == "hero_valeria_veyr": ids = [data["basicAttackId"]] + ((root.get_node("DataManager").call("get_skill_tree", hero) as Dictionary)["nodes"] as Array).map(func(n: Dictionary) -> String: return str(n["skillId"])).filter(func(x: String) -> bool: return x != "sk_valeria_awaken")
		for dressed: bool in [false, true]:
			for sid: String in ids:
				fresh(hero, "enemy_gargoyle")
				if dressed: dress()
				if hero == "hero_valeria_veyr": fsm.hero_data["skillIds"] = ids
				fsm._set_player_ap(fsm.player_max_ap)
				var sk: Dictionary = SkillLevels.of(hero, sid)
				var est: Dictionary = SkillFacts.estimate(fsm, sk)
				chk("%s: reading twice says the same" % sid, est == SkillFacts.estimate(fsm, sk))
				var own: int = fsm.mech.hero.extra_damage(fsm, sk) if fsm.mech.hero != null else 0
				var told: Array[int] = [-1]
				var hear: Callable = func(_n: String, dmg: int, _c: bool) -> void: told[0] = maxi(told[0], dmg)
				var whole: Callable = func(_d: int, _c: bool, _i: int, _n: int, total: int) -> void: told[0] = maxi(told[0], total)
				root.get_node("EventBus").connect("player_action_impact", hear); root.get_node("EventBus").connect("player_hit_landed", whole)
				if not fsm.submit_player_action(sid):
					chk("%s accepted" % sid, false)
				var g: int = 0
				while fsm.current_state == BattleFSM.State.PLAYER_ACTION and g < 500:
					fsm.step_combat(20); g += 1
				root.get_node("EventBus").disconnect("player_action_impact", hear); root.get_node("EventBus").disconnect("player_hit_landed", whole)
				if fsm.mech.hero != null and told[0] >= 0 and own > 0: told[0] += own   # the Bleed set off and the Shield given up strike by themselves
				chk("%s (%s): the card says %d, the hit does %d" % [sid, "dressed" if dressed else "bare", int(est.get("total", 0)), told[0]], int(est.get("total", 0)) == maxi(0, told[0]))
				chk("%s: art and small art" % sid, SkillTreeArt.picture(sid, false) != null and SkillTreeArt.picture(sid, true) != null)
				if sid == "sk_aldric_ram": chk("Shield Ram's AP wears the energy icon", SkillFacts.badges(sk) == (["energy"] as Array[String]))
				for e: Array in SkillFacts.effects(sk):
					for kind: String in e[0] as Array: chk("%s: icon %s" % [sid, kind], StatusBook.icon(kind) != null)
				if sid != str(data["basicAttackId"]): chk("%s: at least one effect or a hit count" % sid, not SkillFacts.effects(sk).is_empty() or not est.is_empty())


## Every effect in a skill's data has its icon in "icons" (what it brings) or "iconsWith" (what makes it stronger or what it spends), nothing else is there, and
## the lines of its info name the same ones: field of the data -> [icons it brings, icons it feeds on].
const FIELDS: Dictionary = {
	"engrave": ["karma_fire"], "blast": ["", "karma_fire"], "perStackMult": ["", "karma_fire"], "stackMult": ["", "karma_fire"], "absorb": ["heal", "karma_fire"], "body": ["flame_body karma_fire"], "shield": ["fire_shield parry_up"],
	"mark@KARMA": ["mark"], "realm": ["realm"], "brittle": ["armor_break"], "refundAp": ["energy"], "apGain": ["energy"], "cleanse": ["cleanse"], "forceCrit": ["crit", "counter"], "extraAction": ["extra"], "autoMark": ["mark"], "ignoreDef": ["pierce"],
	"armorBreak": ["armor_break"], "bleed": ["bleed"], "bleedIfArmorBreak": ["bleed", "armor_break"], "refreshBleed": ["break", "bleed"], "breakIfBleed": ["break", "bleed"], "breakIfWeak": ["break", "weaken"], "breakPctIfDebuffs": ["break"], "weak": ["weaken"],
	"weakIfShield": ["weaken", "shield"], "atkUp": ["atk_up"], "atkUpMult": ["", "atk_up"], "counter": ["counter"], "shieldPct": ["shield"], "shieldPctIfParried": ["shield"], "shieldToDamage": ["", "shield"], "detonateBleed": ["", "bleed"], "dmgIfArmorBreak": ["", "armor_break"],
	"dmgIfAtkUp": ["", "atk_up"], "dmgIfBleed": ["", "bleed"], "ignoreDefIfArmorBreak": ["", "armor_break"], "apIfDebuffed": ["energy", "armor_break weaken"], "apIfWeak": ["energy", "weaken"], "apOnBreak": ["energy"], "apOnHit": ["energy"], "apPerDefBuff": ["energy", "shield counter"],
	"mark@CRIMSON": ["crimson_mark"], "markIfParried": ["crimson_mark"], "breakIfParried": ["break"], "breakIfMarks": ["break", "crimson_mark"], "breakPctIfMarks": ["break", "crimson_mark"], "dmgPerMark": ["", "crimson_mark"], "apIfMarked": ["energy", "crimson_mark"],
	"spendIgnoreDef": ["pierce break", "crimson_mark"], "spendMarks": ["heal", "crimson_mark"], "awaken": ["corrupted atk_up heal"], "hexburn": ["hexburn"], "refreshHexburn": ["hexburn"], "detonateHexburn": ["", "hexburn"], "dmgIfHexburn": ["hexburn"], "moonwick": ["moonwick"],
	"spendMoonwick": ["", "moonwick"], "moonmark": ["moonmark"], "enfeeble": ["enfeeble"], "fracture": ["fracture"], "renewCurses": ["enfeeble fracture"], "ward": ["ward"], "ironVeil": ["iron_veil"], "mirror": ["spellmirror"], "astralMight": ["astral_might"]}
const PLAIN: Array[String] = ["dmgPerDebuff", "lostHpMult", "healPctPerAbsorb", "shieldTurns", "apGainIn", "when", "mult", "costTo", "ignoreShield", "awakenK", "blastK", "markK", "bodyK"]   # numbers of an effect named above, or plain damage


func every_effect_has_its_icon() -> void:
	for h: String in HEROES:
		var list: Array = ((root.get_node("SkillTreeManager").call("get_tree_def", h) as Dictionary)["nodes"] as Array).map(func(n: Dictionary) -> String: return str(n["skillId"]))
		var hd: Dictionary = root.get_node("DataManager").call("get_hero", h)
		list.append_array([str(hd["basicAttackId"]), str((hd.get("mechanicConfig", {}) as Dictionary).get("executionId", hd.get("executionId", "")))])
		for sid: String in list:
			var sk: Dictionary = root.get_node("DataManager").call("get_skill", sid)
			chk("%s is a skill" % sid, not sk.is_empty())
			var want: Array = [[], []]
			for mech: String in ["karma", "bastion", "warden", "crimson"]:
				var d: Dictionary = (sk.get(mech, {}) as Dictionary).duplicate()
				for b: Variant in d.get("bonus", []) as Array: d.merge(b as Dictionary)
				d.erase("bonus")
				if d.has("stanceTo"): want[0].append(str(d["stanceTo"]).to_lower()); d.erase("stanceTo")
				if d.has("detonateMark"):
					var dm: Array = d["detonateMark"] as Array
					want[1].append("moonmark"); want[0].append("break"); d.erase("detonateMark")
					if int(dm[2]) > 0: want[0].append("energy")
				if d.has("spendAll"):
					want[1].append("crimson_mark")
					if int((d["spendAll"] as Array)[1]) > 0: want[0].append("break")
					d.erase("spendAll")
				if d.has("heal"):
					want[0].append("heal")
					if int((d["heal"] as Array)[2]) > 0: want[1].append("moonwick"); want[0].append("ward")
					d.erase("heal")
				for k: String in d:
					var f: String = k if not k == "mark" else "mark@" + mech.to_upper()
					if PLAIN.has(f): continue
					chk("%s: the test knows %s" % [sid, f], FIELDS.has(f))
					var row: Array = FIELDS.get(f, [""]) as Array
					for side: int in row.size():
						for kind: String in str(row[side]).split(" ", false): want[side].append(kind)
			if sk.has("lifestealRatio"): want[0].append("lifesteal")
			if sid == "sk_valeria_breaker": want[0].append("break")   # its whole point, a plain number in the data
			var brings: Array[String] = SkillFacts.badges(sk)
			var feeds: Array[String] = SkillFacts.badges(sk, true)
			for kind: String in want[0]: chk("%s brings %s: its icon is there" % [sid, kind], brings.has(kind))
			for kind: String in want[1]: chk("%s lives on %s: its icon is there" % [sid, kind], brings.has(kind) or feeds.has(kind))
			for kind: String in brings + feeds:
				chk("%s: %s is in its data" % [sid, kind], (want[0] as Array).has(kind) or (want[1] as Array).has(kind)); chk("%s: picture %s" % [sid, kind], StatusBook.icon(kind) != null)
			for kind: String in feeds: chk("%s: %s once only" % [sid, kind], not brings.has(kind))
			chk("%s: four icons a row at most" % sid, brings.size() <= 4 and feeds.size() <= 4)
			var told: Array[String] = []
			for e: Array in SkillFacts.effects(sk): told.append_array(e[0] as Array)
			for kind: String in brings + feeds: chk("%s: a line of its card tells of %s" % [sid, kind], told.has(kind))


func _kinds(rows: Array[Dictionary]) -> Array: return rows.map(func(r: Dictionary) -> String: return str(r["kind"]))


func _book() -> void:
	for kind: String in StatusBook.TEXTS: chk("icon of %s" % kind, StatusBook.icon(kind) != null)
	fresh("hero_aldric_veyr", "enemy_malvok")
	chk("a fresh fight: no status on Aldric or on the enemy (%s %s)" % [_kinds(StatusBook.hero(fsm)), _kinds(StatusBook.enemy(fsm))], StatusBook.hero(fsm).is_empty() and StatusBook.enemy(fsm).is_empty())
	dress()
	(fsm._statuses["player"] as Array).append_array([{"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 4, "duration": 3}, {"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 4, "duration": 3}, {"type": "MIASMA", "stacks": 3, "damagePerTurn": 0, "duration": 4}])
	var h: Array = _kinds(StatusBook.hero(fsm))
	for kind: String in ["shield", "atk_up", "bleed", "miasma", "weaken"]: chk("Aldric carries %s" % kind, h.count(kind) == 1)
	for r: Dictionary in StatusBook.hero(fsm):
		if r["kind"] == "bleed": chk("two Bleeds are one icon with a 2", int(r["n"]) == 2 and not bool(r["good"]))
		chk("%s has a name and a full text" % r["kind"], not str(r["name"]).is_empty() and not str(r["desc"]).contains("%s"))
	var en: Array = _kinds(StatusBook.enemy(fsm))
	for kind: String in ["layers", "armor_break", "weaken"]: chk("the enemy carries %s" % kind, en.count(kind) == 1)
	fresh("hero_hellfire_samurai", "enemy_malvok")
	chk("the Samurai always shows his stance", _kinds(StatusBook.hero(fsm)) == ["ash"])
	dress()
	chk("his marks sit on the enemy", ["karma_fire", "mark", "armor_break"].all(func(x: String) -> bool: return _kinds(StatusBook.enemy(fsm)).has(x)))
	fresh("hero_althea_cineris", "enemy_malvok")
	dress()
	chk("Althea: Moonwick and Astral Might on her", ["moonwick", "astral_might"].all(func(x: String) -> bool: return _kinds(StatusBook.hero(fsm)).has(x)))
	chk("Althea: Moonmark and Fracture on the enemy", ["moonmark", "fracture"].all(func(x: String) -> bool: return _kinds(StatusBook.enemy(fsm)).has(x)))


func _names() -> void:
	var f: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/enemies.json")) as Dictionary
	var n: int = 0
	for e: Dictionary in f["enemies"]:
		for a: Dictionary in _attacks(e):
			n += 1
			chk("%s has a name" % a["id"], not str(a.get("name", "")).is_empty())
	chk("the attacks were found (%d)" % n, n >= 20)


func _attacks(v: Variant) -> Array:
	var out: Array = []
	if v is Dictionary:
		if (v as Dictionary).has("hits") and str((v as Dictionary).get("id", "")).begins_with("atk_"): out.append(v)
		for k: Variant in v: out.append_array(_attacks(v[k]))
	elif v is Array:
		for x: Variant in v: out.append_array(_attacks(x))
	return out
