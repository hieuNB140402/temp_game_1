class_name SkyRule
extends RefCounted
## The sky of the last two chapters (data/expedition.json mutators, their `sky` block), one per fight, held by RunEffects.
##   moon  the Hollow Eclipse (chapter 4): the moon goes through `cycle`, one phase a round (the hero's turn and the enemy's after it): it wanes, it is
##         out (`foeDmgPct`: the enemy hits harder), it is back and bright (`heroDmgPct`: the hero hits harder).
##   fire  the Black Eclipse (chapter 5): an enemy turn leaves a black flame on the hero (at most `max`), each burns `burnPct` of his Max HP as his
##         turn starts, never below 1 HP. A Perfect Parry or Dodge puts them all out, and that turn leaves none.

var cfg: Dictionary = {}
var kind: String = ""
var round_no: int = -1     # moon: rounds begun, from 0
var flames: int = 0
var burned: int = 0        # HP the flames took as this turn started (SkyHud shows it)
var _foe_acted: bool = false
var _clean: bool = false   # a Perfect in the enemy's last turn


static func create(block: Dictionary) -> SkyRule:
	if block.is_empty(): return null
	var s := SkyRule.new()
	s.cfg = block; s.kind = str(block.get("kind", ""))
	return s


func _cycle() -> Array: return cfg.get("cycle", ["wane"]) as Array


## "wane", "dark" or "bright"; "" under another sky.
func phase() -> String: return str(_cycle()[maxi(0, round_no) % _cycle().size()]) if kind == "moon" else ""


## The phase's place in the cycle, from 0.
func step() -> int: return maxi(0, round_no) % _cycle().size()


## Rounds until the moon is next in `p` (0: now).
func until(p: String) -> int:
	for i: int in range(_cycle().size()):
		if str(_cycle()[(step() + i) % _cycle().size()]) == p: return i
	return -1


func foe_mult() -> float: return 1.0 + float(cfg.get("foeDmgPct", 0.0)) if phase() == "dark" else 1.0


func hero_mult() -> float: return 1.0 + float(cfg.get("heroDmgPct", 0.0)) if phase() == "bright" else 1.0


func on_turn_start(fsm: BattleFSM, player: bool) -> void:
	if kind == "moon":
		if player: round_no += 1
		return
	if not player:
		_foe_acted = not bool(fsm._stunned["enemy"]); _clean = false   # a staggered enemy leaves no flame
		return
	burned = 0
	if _foe_acted and not _clean: flames = mini(int(cfg.get("max", 3)), flames + 1)
	_foe_acted = false
	if flames <= 0 or fsm.player_hp <= 1: return
	burned = mini(fsm.player_hp - 1, maxi(1, roundi(float(fsm.player_max_hp) * float(cfg.get("burnPct", 0.0)) * float(flames))))
	fsm.player_hp -= burned
	fsm._autoload("EventBus").emit_signal("unit_hp_changed", true, fsm.player_hp, fsm.player_max_hp)


func on_defense(outcome: String) -> void:
	if kind == "fire" and outcome in ["PERFECT_PARRY", "PERFECT_DODGE"]: flames = 0; _clean = true
