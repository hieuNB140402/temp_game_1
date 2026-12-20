class_name VeyrathGale
extends RefCounted
## Vũ Dực Hắc Phong (Veyrath's skill 3, data/enemies.json "atk_veyrath_gale"): the mechanics of its hits, out of BattleFSM.
##   hit "blind": {"cueLeadMult", "turns"}   Mù Mờ: a hit that lands (damage left after the hero's shields > 0) leaves the hero status
##       {"type": "BLIND", "src": enemy id, "cueLeadMult"}. Through the enemy's next turn (it lasts until that turn is over) its strike
##       cues come late and colourless, like Chapter 3's Blind Fog (CombatMech.blind, HudCues): only the cue sounds tell parry from
##       dodge. A second blinding hit renews it; it does nothing against another enemy (an expedition carries statuses to the next node).
##   hit "tearBuff": n   a hit that lands (not parried or dodged; a fire shield that soaks it all is torn too) takes n of the hero's buffs
##       from his own skills away, the strongest first: the A Tu La realm,
##       Bất Diệt Hỏa Thân, the fire shield, then a skill's self buff (Thế Thủ Luyện Ngục's wider parry window).
## Hooks: EnemyPassives.on_hit_landed and on_turn_end. The HUD side is VeyrathGaleHud (EventBus.enemy_passive "blind" / "buff_torn").

const TYPE: String = "BLIND"
const TORN: Array[String] = ["realm", "body", "shield", "buff"]   # the "buff_torn" event's value indexes this


## Mù Mờ on the hero from the current enemy (null when none).
static func blind_status(fsm: BattleFSM) -> Dictionary:
	for st: Variant in fsm._statuses["player"]:
		if typeof(st) == TYPE_DICTIONARY and str((st as Dictionary).get("type", "")) == TYPE and str((st as Dictionary).get("src", "")) == str(fsm.enemy_data.get("id", "")):
			return st as Dictionary
	return {}


static func on_hit_landed(fsm: BattleFSM, hit: Dictionary, damage: int) -> void:
	if damage > 0 and typeof(hit.get("blind", null)) == TYPE_DICTIONARY: _blind(fsm, hit["blind"] as Dictionary)
	for i: int in range(int(hit.get("tearBuff", 0))):
		if not tear(fsm): break


## A turn ended: the hero's turn hands over to an enemy turn that is blinded when Mù Mờ is on him; the enemy's own turn ending lifts it.
static func on_turn_end(fsm: BattleFSM, was_player: bool) -> void:
	var st: Dictionary = blind_status(fsm) if was_player else {}
	fsm.mech.blind = float(st.get("cueLeadMult", 0.6)) if not st.is_empty() else 1.0


static func _blind(fsm: BattleFSM, cfg: Dictionary) -> void:
	var list: Array = fsm._statuses["player"]
	for i: int in range(list.size() - 1, -1, -1):   # renewed, never stacked
		if typeof(list[i]) == TYPE_DICTIONARY and str((list[i] as Dictionary).get("type", "")) == TYPE: list.remove_at(i)
	# statuses tick as the hero's turn starts: "turns" enemy turns + the hero turn in between, gone when the hero's turn after them begins
	list.append({"type": TYPE, "src": str(fsm.enemy_data.get("id", "")), "cueLeadMult": float(cfg.get("cueLeadMult", 0.6)), "damagePerTurn": 0, "duration": int(cfg.get("turns", 1)) + 1})
	fsm._autoload("EventBus").emit_signal("enemy_passive", "blind", 1)


## Takes the hero's strongest buff away. False when he has none.
static func tear(fsm: BattleFSM) -> bool:
	var k: KarmaCombat = fsm.karma
	var kind: int = -1
	if k != null and k.realm_turns > 0:
		k.realm_turns = 0
		k.stance = KarmaCombat.Stance.ASH
		kind = 0
	elif k != null and k.body_turns > 0:
		k.body_turns = 0
		kind = 1
	elif k != null and k.shield > 0:
		k.shield = 0
		k.shield_turns = 0
		kind = 2
	elif not fsm._buffs.is_empty():
		SkillEffects.remove_buff(str((fsm._buffs[fsm._buffs.size() - 1] as Dictionary).get("id", "")), fsm.player_stats, fsm._buffs)
		kind = 3
	if kind < 0: return false
	if k != null: k.notify()
	fsm._autoload("EventBus").emit_signal("enemy_passive", "buff_torn", kind)
	return true
