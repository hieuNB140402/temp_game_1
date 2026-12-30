class_name StageToll
extends RefCounted
## What is taken from the hero as his turn begins, apart from the enemy's attack that has just ended: first what the enemy left on him (debuff: Bleed takes HP, Daze and Fear take AP), then
## what the rules of the place take (owe: the Poison Miasma, the black flames). It waits until both fighters are home and YOUR TURN glides in, a breath later each shows itself (StageTollHud),
## the HP or AP goes at HIT_MS of that, and only then the turn opens. A rule never kills, it stops at 1 HP; a debuff may. The turn's own effects (heals, the rules) come after the debuffs, as
## they always did (BattleFSM._turn_effects). Without a screen (`watched` false: sims, tests of the FSM alone) all is paid at once.

signal called            # something is owed, the hero's turn has come
signal shows(id: String, n: int)   # this rule or debuff begins to show itself; n: how strong a rule is, how much a debuff takes

const BREATH_MS: int = 400   # quiet first, so that the enemy's last blow and the toll are two things
const HIT_MS: int = 620     # into its picture: the breath is drawn, the fire bites
const END_MS: int = 250     # from the last one's HP to the open turn
const NEXT_MS: int = 450    # a second rule comes this long after the first
const DEBUFF_MS: int = 1050  # and what follows a debuff this long after it: its number is read under its own name first

var watched: bool = false
var due: Array[Dictionary] = []   # {id, pct, n, shown}; a debuff has {hp, take} instead of pct
var paying: String = ""   # the rule whose HP goes just now: no blow of the enemy (BattleHUD)
var _from: int = -1   # the state's ms as the first began to show itself
var _held: bool = false   # the turn's own effects wait for the debuffs


## The rule `id` (a mutator) takes `pct` of Max HP; `n`: how strong it is now (the black flames). Returns what that is.
func owe(fsm: BattleFSM, id: String, pct: float, n: int = 1) -> int:
	var hp: int = cost(fsm, pct)
	if hp <= 0: return 0
	due.append({"id": id, "pct": pct, "n": n, "shown": false})
	if not watched: _pay(fsm)
	return hp


## A debuff of the enemy's takes its share: `hp`, or whatever `take` does (AP).
func debuff(fsm: BattleFSM, id: String, n: int, hp: int, take: Callable = Callable()) -> void:
	if n <= 0: return
	due.append({"id": id, "n": n, "hp": hp, "take": take, "shown": false})
	if not watched: _pay(fsm)


## The turn's own effects wait: a debuff shows itself first.
func holds() -> bool:
	_held = false
	if due.is_empty(): return false
	begins(); _held = true
	return true


static func cost(fsm: BattleFSM, pct: float) -> int:
	return maxi(0, mini(fsm.player_hp - 1, maxi(1, roundi(float(fsm.player_max_hp) * pct)))) if pct > 0.0 else 0


## HP once everything owed is paid.
func left(fsm: BattleFSM) -> int:
	var hp: int = fsm.player_hp
	for d: Dictionary in due: hp = hp - int(d["hp"]) if d.has("hp") else maxi(1, hp - maxi(1, roundi(float(fsm.player_max_hp) * float(d["pct"]))))
	return hp


func clear() -> void: due.clear(); _from = -1; _held = false


## The hero's turn has come: true while it has to wait for the toll.
func begins() -> bool:
	if _from >= 0: return true   # the debuffs are being paid: the rules follow them
	_from = -1
	if due.is_empty(): return false
	called.emit()
	return true


## The fighters are home: the rules may show themselves.
func start(fsm: BattleFSM) -> void:
	if _from < 0 and not due.is_empty(): _from = fsm._state_elapsed_ms + BREATH_MS


func step(fsm: BattleFSM) -> void:
	if _from < 0 or not fsm.is_player_turn: return
	var at: int = fsm._state_elapsed_ms - _from
	if at < 0: return
	if due.is_empty():
		if at >= END_MS: _from = -1; fsm.open_turn()
		return
	var d: Dictionary = due[0]
	if not bool(d["shown"]): d["shown"] = true; shows.emit(str(d["id"]), int(d["n"]))
	var gap: int = DEBUFF_MS if d.has("hp") else NEXT_MS
	if due.size() > 1 and at >= gap and not bool(due[1]["shown"]): due[1]["shown"] = true; shows.emit(str(due[1]["id"]), int(due[1]["n"]))
	if at < HIT_MS: return
	_pay(fsm)
	if fsm.player_hp <= 0: clear(); fsm._enter_post_action_check(); return
	if _held and not due.any(func(x: Dictionary) -> bool: return x.has("hp")):
		_held = false; fsm._turn_effects()   # heals, and the rules owe theirs
		if _from < 0 or fsm.current_state != BattleFSM.State.TURN_START: return
	_from += HIT_MS if due.is_empty() else gap


func _pay(fsm: BattleFSM) -> void:
	var d: Dictionary = due.pop_front()
	var hp: int = mini(int(d["hp"]), fsm.player_hp) if d.has("hp") else cost(fsm, float(d["pct"]))
	if (d.get("take", Callable()) as Callable).is_valid(): (d["take"] as Callable).call()
	if hp <= 0: return
	fsm.player_hp -= hp; paying = str(d["id"])
	fsm._autoload("EventBus").emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)
	paying = ""
