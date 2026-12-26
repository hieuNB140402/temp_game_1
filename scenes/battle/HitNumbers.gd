class_name HitNumbers
extends Node
## The damage numbers of a fight, both sides: every number stands over a fighter's head, each blow of a string a few pixels off the common place, the next one's bursts out
## over the one before, and each goes in its own time (the owner's model: Expedition 33). No sums. The hero's critical blow holds the whole fight still for a moment (hold). A blow of a skill with several comes by `player_hit_landed` (HitChain), every other loss of HP through `lost` (BattleHUD).

## How high each fighter's head (horns, hat, corona) stands over the floor, in points: read off their idle pictures (tools/rig/heads_shot.gd). A new or resized fighter needs his line.
const HEAD: Dictionary = {
	"hero_aldric_veyr": 296, "hero_hellfire_samurai": 292, "hero_althea_cineris": 319, "hero_valeria_veyr": 278,
	"enemy_malvok": 350, "enemy_vaelor": 344, "enemy_veyrath": 342, "enemy_syzareth": 376, "enemy_azkarn": 380, "enemy_auremont": 316,
	"enemy_gargoyle": 288, "enemy_spearman": 294, "enemy_kobold_mage": 290, "enemy_skullbeak": 304, "enemy_lantern_warlock": 284,
	"enemy_eclipsed_knight": 362, "enemy_eclipse_cantor": 318, "enemy_sunpiercer": 310, "enemy_bloodmail": 284, "enemy_gravelayer": 357, "enemy_pyre_eater": 356, "enemy_welltaster": 378,
	"enemy_half_given": 282,
}
const GAP: float = 24.0   # between the head and the foot of the number, the same for all
const HOPS: Array[Vector2] = [Vector2(0, 0), Vector2(4, -2), Vector2(-4, 1), Vector2(3, 2), Vector2(-3, -3), Vector2(5, 0), Vector2(-5, -1)]   # blow by blow, in the numbers' pixels
const HOLD_AT: float = 0.05   # after the blow counts: the blade is in him by then and his white flash is fading
const HOLDS: Array[float] = [0.1, 0.06, 0.04, 0.02]   # seconds a critical blow holds the fight, the first, second... of one skill: a string of them must not crawl

var struck: bool = false   # a blow of a string is landing: its number is out already, the HP change adds none
var hud: BattleHUD
var _now: Array = [null, null]   # the newest number over the enemy, over the hero
var _born: Array[int] = [-1, -1]
var _hop: Array[int] = [0, 0]
var _crits: int = 0   # of the skill that is landing
var _wait: float = 0.0   # until the hold begins, then what is left of it, in real seconds
var _held: float = 0.0


static func attach(to: BattleHUD) -> HitNumbers:
	var n := HitNumbers.new()
	n.name = "HitNumbers"; n.hud = to
	to.add_child(n)
	return n


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("player_hit_landed", _on_hit)


func _on_hit(damage: int, crit: bool, index: int, count: int, _total: int) -> void:
	struck = true
	if index == 0: _crits = 0
	# the first and the last blow throw him back, those between (and any on one already beaten) only make him flash
	if index == 0 or index == count - 1: UnitStance.wounded(hud.enemy_actor, hud.fsm.current_state)
	else: hud.enemy_actor.trigger_hit_flash()
	if damage > 0: _strike(damage, crit)   # 0: a shield ate it whole


## `damage` off the hero's or the enemy's HP.
func lost(hero: bool, damage: int, crit: bool = false) -> void:
	if crit and not hero:
		_crits = 0
		_strike(damage, true)
	else: _show(hero, damage, DamageNumber.Tone.TAKEN if hero else DamageNumber.Tone.BLOW)


func healed(hero: bool, amount: int) -> void: _show(hero, amount, DamageNumber.Tone.HEAL)


func _strike(damage: int, crit: bool) -> void:
	_show(false, damage, DamageNumber.Tone.CRIT if crit else DamageNumber.Tone.BLOW)
	if not crit: return
	hold(HOLDS[mini(_crits, HOLDS.size() - 1)])
	_crits += 1
	get_tree().root.get_node("EventBus").emit_signal("camera_shake_requested", 17.0, 0.2)   # it breaks loose as the hold ends


## Holds the whole fight still: its clock, clips, effects and their timers together, so nothing slips out of step (a time scale would leave the effects running). The numbers and the
## pause menu go on. Only the hero's critical blows do it, never an enemy's.
func hold(secs: float) -> void:
	if _held <= 0.0: _wait = HOLD_AT
	_held = maxf(_held, secs)


func _show(hero: bool, damage: int, kind: DamageNumber.Tone) -> void:
	var side: int = int(hero)
	var frame: int = Engine.get_process_frames()
	var before: DamageNumber = _now[side] as DamageNumber if is_instance_valid(_now[side]) else null
	var other: bool = before != null and (before.tone == DamageNumber.Tone.HEAL) != (kind == DamageNumber.Tone.HEAL)   # healed and hurt at once: one above the other
	if before != null and not other:
		if _born[side] == frame:
			before.add(damage, kind); return
		before.cover()
	_hop[side] = 0 if before == null else (_hop[side] + 1) % HOPS.size()
	var n := DamageNumber.new()
	hud.floating_layer.add_child(n)
	n.hero = hero
	n.off = Vector2(0, before.off.y - 115.0 if before.off.y > -100.0 else 0.0) if other else HOPS[_hop[side]] * DamageNumber.PX
	n.burst(damage, kind)
	n.position = _over(n)
	_now[side] = n; _born[side] = frame


## The one place for a side's numbers: over the head. It does not shake with him when he is hurt (the first 40 points off his place count for nothing), but goes with him when
## he strikes at close range and walks back.
func _over(n: DamageNumber) -> Vector2:
	var who: UnitActor = hud.hero_actor if n.hero else hud.enemy_actor
	var away: float = who.position.x - who._home_pos.x
	var x: float = who._home_pos.x + signf(away) * maxf(0.0, absf(away) - 40.0)
	var half: float = DamageNumber.width_of(n.value, n.tone) * 0.8 + 28.0   # room for the burst and the steps
	return Vector2(clampf(x, half, maxf(half, hud.get_viewport().get_visible_rect().size.x - half)), who._home_pos.y - float(HEAD.get(who.unit_id, 300)) - GAP).round() + n.off


## The fight and the sounds it still has to play stand still together.
func _still(field: Node, on: bool) -> void:
	field.process_mode = Node.PROCESS_MODE_DISABLED if on else Node.PROCESS_MODE_INHERIT
	get_tree().root.get_node("AudioManager").set("held", on)


func _process(delta: float) -> void:
	if _held > 0.0:
		var field: Node = hud.fsm.get_parent()
		if _wait > 0.0:
			_wait -= delta / maxf(0.01, Engine.time_scale)
			if _wait <= 0.0: _still(field, true)
		else:
			_held -= delta / maxf(0.01, Engine.time_scale)
			if _held <= 0.0: _still(field, false)
	for c: Node in hud.floating_layer.get_children():
		if c is DamageNumber: (c as DamageNumber).position = _over(c as DamageNumber)
