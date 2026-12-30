class_name StageTollHud
extends Node
## Shows why the hero loses HP or AP as his turn begins (StageToll): YOUR TURN glides in below, and over it the name and picture of the cause stand on a tag while it is seen at work.
## Debuffs of the enemy first: Bleed (the cuts open again and pour), Daze (stars, his energy cracks and flies apart), Fear (strips of darkness clench round him and break his energy). Then the
## rules of the place: the miasma about him is drawn into his mouth, the black flames at his feet shoot up along him. The HP or AP goes in the beat where that ends.
## Art: art_src/rules/tolls.py and debuffs.py; the sheets are read with the battle that needs them.

const DIR: String = "res://assets/sprites/vfx/rules/"
const PX: float = 4.96
const SHEETS: Dictionary = {"POISON_MIASMA": ["miasma_back", "miasma_front"], "BLACK_FLAME": ["flame_lick"], "BLEED": ["bleed_wound"], "DAZE": ["energy_leak"], "FEAR": ["fear_back", "fear_front", "energy_leak"]}
const DEBUFFS: Dictionary = {"BLEED": "bleed", "BURN": "burn", "DAZE": "daze", "FEAR": "fear"}   # what an enemy leaves on him: its row in StatusBook
const SOUNDS: Dictionary = {"POISON_MIASMA": ["rule_miasma_breath", "rule_miasma_bite"], "BLACK_FLAME": ["rule_flame_rise", "rule_flame_bite"],
	"BLEED": ["debuff_bleed_open", "debuff_bleed_burst"], "BURN": ["rule_flame_rise", "rule_flame_bite"], "DAZE": ["debuff_daze", "debuff_energy_break"], "FEAR": ["debuff_fear", "debuff_energy_break"]}   # as it begins, as it bites
const TINTS: Dictionary = {"POISON_MIASMA": Color(0.62, 0.95, 0.5), "BLACK_FLAME": Color(1.3, 0.5, 0.4), "BLEED": Color(1.35, 0.5, 0.5), "BURN": Color(1.3, 0.6, 0.4)}   # over him as it bites
const MOUTH: float = 45.0 * PX   # where the sheet's mouth is, over his feet
const MOUTHS: Dictionary = {"hero_althea_cineris": 246.0, "hero_valeria_veyr": 236.0}   # a hero whose own is elsewhere
const HOME_MAX_SECS: float = 1.5

var hud: BattleHUD


static func attach(h: BattleHUD) -> StageTollHud:
	var n := StageTollHud.new()
	n.name = "StageTollHud"; n.hud = h
	h.add_child(n)
	h.fsm.toll.watched = true
	h.fsm.toll.called.connect(n._on_called); h.fsm.toll.shows.connect(n._on_shows)
	h._turn_plate.glides.connect(func() -> void: h.fsm.toll.start(h.fsm))
	return n


## The sheets of the fight's own rules, and of what this enemy can leave on the hero.
static func warm(fx: RunEffects, fsm: BattleFSM = null) -> void:
	var ids: Array[String] = []
	if fsm != null:
		for k: String in left_by(fsm): for s: String in SHEETS.get(k, []) as Array: ids.append(DIR + s)
	for e: Dictionary in fx.effects:
		for s: String in SHEETS.get(_id(e), []) as Array: ids.append(DIR + s)
	FxFlip.warm(ids)


static func left_by(fsm: BattleFSM) -> Array[String]:
	var out: Array[String] = []
	var atks: Array = fsm.enemy_data.get("attacks", []) as Array
	var hits: Callable = func(key: String) -> bool: return atks.any(func(a: Dictionary) -> bool: return (a.get("hits", []) as Array).any(func(h: Dictionary) -> bool: return h.has(key)))
	if not fsm.passives.rust.is_empty() or fsm.affixes.has("HEX") or hits.call("bleed"): out.append("BLEED")
	if hits.call("daze") or atks.any(func(a: Dictionary) -> bool: return a.has("roarDaze")): out.append("DAZE")
	if hits.call("fear"): out.append("FEAR")
	return out


static func _id(e: Dictionary) -> String: return str(e.get("mutator", e.get("id", "")))


## His turn has come. When he will not get to act at once (stunned, or Valeria changes by herself first) there is no plate to wait for.
func _on_called() -> void:
	var fsm: BattleFSM = hud.fsm
	BattleHUD.ThemeHelper.set_banner(hud.state_banner_bg, hud.state_banner, "", Color.WHITE, Color.WHITE, false)   # the name of the enemy's move goes: this is not his doing
	hud.enemy_actor.return_to_home(0.28)   # as when the turn opens (BattleHUD): he goes back first
	var she: CrimsonCombat = fsm.mech.hero as CrimsonCombat
	var hp: int = fsm.toll.left(fsm)
	if hp > 0 and not bool(fsm._stunned["player"]) and not (she != null and she.wakes(fsm, hp)) and hud._turn_plate.turn_first(): return
	var waited: float = 0.0
	await get_tree().process_frame
	while is_inside_tree() and (UnitEntrance.busy(hud) or not hud._turn_plate._all_home() and waited < HOME_MAX_SECS):
		await get_tree().process_frame
		waited += get_process_delta_time()
	if is_inside_tree(): fsm.toll.start(fsm)


func _on_shows(id: String, n: int) -> void:
	if DEBUFFS.has(id): ActTag.debuff(hud, str(DEBUFFS[id]))
	for e: Dictionary in hud.fsm.run_fx.effects:
		if _id(e) == id: ActTag.rule(hud, id, str(e.get("name", ""))); break
	var am: Node = get_tree().root.get_node("AudioManager")
	var cue: Array = SOUNDS.get(id, []) as Array
	if not cue.is_empty():
		am.call("play_key", str(cue[0]))
		VfxKit.later(self, float(StageToll.HIT_MS) / 1000.0, func() -> void: am.call("play_key", str(cue[1])), false)
	var hero: UnitActor = hud.hero_actor
	var world: Node = hero.get_parent()
	if id == "POISON_MIASMA":
		var at: Vector2 = hero._home_pos + Vector2(0.0, MOUTH - float(MOUTHS.get(hero.unit_id, MOUTH)))
		FxFlip.play(world, DIR + "miasma_back", at, {"px": PX, "z": 0, "behind": hero})
		FxFlip.play(world, DIR + "miasma_front", at, {"px": PX, "z": 22})
	elif id == "BLACK_FLAME":
		var sky: SkyHud = world.get_node_or_null("SkyHud") as SkyHud
		if sky != null: sky.surge(n)
	elif DEBUFFS.has(id):
		for s: String in SHEETS.get(id, []) as Array:
			var back: bool = s.ends_with("_back")
			FxFlip.play(world, DIR + s, hero._home_pos, {"px": PX, "z": 0, "behind": hero} if back else {"px": PX, "z": 22})
		if id == "DAZE": VeyrathRendHud.stars(hud)
		if id in ["DAZE", "FEAR"]: VfxKit.later(self, float(StageToll.HIT_MS) / 1000.0, func() -> void: EnergyGain.lose(hud, n), false)
