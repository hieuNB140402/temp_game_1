class_name EnemyMoves
extends RefCounted
## How an enemy picks and shapes its attacks, out of BattleFSM (one instance per fight, reset per wave). From data/enemies.json:
##   enemy  "frenzy": {"phase": 2, "speed": 1.25}   from that phase on every hit comes sooner and the clips play faster
##   enemy  "change": {"clip", "ms"}   the scene in which he takes his second form (Syzareth): once, after the blow that brings phase 2 and before the "ENEMY TURN"
##          plate. It is no attack: nothing to answer, no turn used up; a staggered enemy changes when he has a turn again
##   attack "phase" / "maxPhase"   the phases it is rolled in (weighted by "weight")
##          "opener": <phase>      not rolled: used once, as the next attack after the enemy enters that phase (Malvok's Roar)
##          "reactTo": [skill ids] not rolled: an EXTRA attack right after the hero uses one of these skills, before the turn
##                                 passes (Malvok's Thrown Lock after U Minh Bộ); the enemy's own turn still follows
##          "holdMs"               the telegraph hold before its hits (default BattleFSM.ENEMY_TELEGRAPH_HOLD_MS)
## The HUD side (clips, approach, the hero kept behind) is EnemyMoveDirector.

const PACE: float = 0.9     # every enemy strikes at this share of the speed its data and clips are written at: wind-ups and gaps last 1 / PACE as long
const REST_MS: int = 900   # between the hero's turn and the enemy's: the "ENEMY TURN" plate (TurnPlate) glides by
const DRILL_REST_MS: int = 250   # in practice, where nobody takes turns
const CHANGE_BEAT_MS: int = 350   # the hero gets home before the enemy changes his form

var pending: Dictionary = {}    # a phase opener waiting for the enemy's next turn
var change: Dictionary = {}     # the change of form still to come, or going on
var reaction: Dictionary = {}   # the reaction the hero's current skill will draw
var reacting: bool = false
var _saved: Dictionary = {}     # the attack the enemy had lined up before the reaction
var turns: int = 0              # the enemy's own turns so far against this hero (RunRules: an eruption every N)


## The attack the enemy lines up for its next turn: a waiting opener first, else a weighted roll.
func next(fsm: BattleFSM) -> Dictionary:
	if not pending.is_empty():
		var p: Dictionary = pending
		pending = {}
		return p
	return RunRules.vary(fsm, shaped(fsm, CombatFormula.roll_weighted_attack(fsm.enemy_data.get("attacks", []), fsm.enemy_phase)), turns + 1)


func on_phase_change(fsm: BattleFSM) -> void:
	pending = {}
	change = (fsm.enemy_data.get("change", {}) as Dictionary).duplicate()
	for atk: Variant in fsm.enemy_data.get("attacks", []):
		if typeof(atk) == TYPE_DICTIONARY and int((atk as Dictionary).get("opener", 0)) == fsm.enemy_phase:
			pending = shaped(fsm, atk as Dictionary)
	fsm.active_attack = pending if not pending.is_empty() else next(fsm)
	fsm._autoload("EventBus").emit_signal("enemy_phase_changed", fsm.enemy_phase)


## The enemy's turn begins with its lined-up attack: an opener in it is used up.
func on_enemy_turn(fsm: BattleFSM) -> void:
	turns += 1
	if not pending.is_empty() and str(pending.get("id", "")) == str(fsm.active_attack.get("id", "")):
		pending = {}


## Frenzy and a run's tempo (RunRules): every cue, feint and impact time divided by the speed; "speed" tells the HUD how fast to play
## the clips. An opener is never hurried.
func shaped(fsm: BattleFSM, atk: Dictionary) -> Dictionary:
	if atk.is_empty() or atk.has("speed"): return atk   # shaped already
	var fr: Dictionary = fsm.enemy_data.get("frenzy", {}) as Dictionary
	var spd: float = PACE * (1.0 if atk.has("opener") else RunRules.tempo(fsm))
	if not atk.has("opener") and not fr.is_empty() and fsm.enemy_phase >= int(fr.get("phase", 2)): spd *= maxf(0.1, float(fr.get("speed", 1.0)))
	if is_equal_approx(spd, 1.0):
		return atk
	var out: Dictionary = atk.duplicate(true)
	out["speed"] = spd
	for hit: Variant in out.get("hits", []):
		for key: String in ["telegraphCueMs", "impactTimeMs", "feintOffsetMs"]:
			if (hit as Dictionary).has(key): (hit as Dictionary)[key] = roundi(float((hit as Dictionary)[key]) / spd)
	if out.has("holdMs"): out["holdMs"] = roundi(float(out["holdMs"]) / spd)
	return out


func hold_ms(fsm: BattleFSM) -> int:
	var atk: Dictionary = fsm.active_attack
	if atk.has("holdMs"): return int(atk["holdMs"])
	return roundi(float(BattleFSM.ENEMY_TELEGRAPH_HOLD_MS) / maxf(0.1, float(atk.get("speed", 1.0))))


## Called when the hero commits a skill: remembers the reaction it draws (the HUD keeps U Minh Bộ's hero behind the enemy for it).
func on_hero_skill(fsm: BattleFSM, skill: Dictionary) -> void:
	reaction = {}
	var sid: String = str(skill.get("id", ""))
	for atk: Variant in fsm.enemy_data.get("attacks", []):
		if typeof(atk) == TYPE_DICTIONARY and ((atk as Dictionary).get("reactTo", []) as Array).has(sid):
			reaction = shaped(fsm, (atk as Dictionary).duplicate(true))


## The hero's turn is over: REST_MS for the plate, then the enemy strikes.
func rest_over(fsm: BattleFSM) -> void:
	if not bool(fsm._flags.get("rest", false)) or _changes(fsm) or fsm._state_elapsed_ms < (REST_MS if fsm.enemy_hp_floor <= 0 else DRILL_REST_MS): return
	fsm._flags["rest"] = false
	fsm.affixes.on_enemy_turn(fsm); on_enemy_turn(fsm); fsm.change_state(BattleFSM.State.ENEMY_TELEGRAPH)   # Regenerating mends as its turn starts


## True while he takes his second form; the rest before his turn begins when he has.
func _changes(fsm: BattleFSM) -> bool:
	if change.is_empty(): return false
	if fsm._state_elapsed_ms >= CHANGE_BEAT_MS and not change.has("on"):
		change["on"] = true
		fsm._autoload("EventBus").emit_signal("enemy_form_changing", str(change["clip"]))
	if fsm._state_elapsed_ms < CHANGE_BEAT_MS + int(change["ms"]): return true
	FxWarm.changed(str(fsm.enemy_data.get("id", "")), str(change["clip"]))
	change = {}
	fsm._state_elapsed_ms = 0
	return true


## At the end of the hero's action: start the reaction (true: the FSM is now in ENEMY_TELEGRAPH for it). Not on a dead or staggered enemy.
func react(fsm: BattleFSM) -> bool:
	if reaction.is_empty() or not fsm.is_player_turn:
		reaction = {}
		return false
	var atk: Dictionary = reaction
	reaction = {}
	if fsm.enemy_hp <= 0 or fsm.player_hp <= 0 or bool(fsm._stunned["enemy"]):
		_end(fsm, str(atk.get("id", "")))
		return false
	_saved = fsm.active_attack
	fsm.active_attack = atk
	reacting = true
	fsm.hit_index = 0
	fsm.all_hits_parried = true
	for key: String in ["anyParry", "hitCue", "feintCue", "strikeCue"]: fsm._flags[key] = false
	fsm._autoload("EventBus").emit_signal("enemy_reaction", true, str(atk.get("id", "")))
	fsm.change_state(BattleFSM.State.ENEMY_TELEGRAPH)
	return true


## Back from the reaction's hits (first thing in the post-action check): the lined-up attack is restored and the hero's turn goes on.
## A trap gauntlet (Treasure Hunt) ends here too: once its traps are past with the hero standing, it is beaten.
func finish(fsm: BattleFSM) -> void:
	if bool(fsm.enemy_data.get("trap", false)) and not fsm.is_player_turn and fsm.player_hp > 0: fsm.enemy_hp = 0   # the gauntlet is past: the node is won
	if not reacting: return
	reacting = false
	var rid: String = str(fsm.active_attack.get("id", ""))
	fsm.active_attack = _saved
	_saved = {}
	_end(fsm, rid)


func _end(fsm: BattleFSM, attack_id: String) -> void:
	fsm._autoload("EventBus").emit_signal("enemy_reaction", false, attack_id)
