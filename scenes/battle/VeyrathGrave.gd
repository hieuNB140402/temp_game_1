class_name VeyrathGrave
extends RefCounted
## Mưa Khí Mộ Địa (Veyrath's skill 6, data/enemies.json "atk_veyrath_grave"): the mechanics of its hits, out of BattleFSM.
##   hit "miasma": n   Tử Khí as every Veyrath hit (EnemyPassives); the mist (Ăn Mòn, Cách A) is just one more stack.
##   hit "shortenBuffs": n   a hit that lands (not parried or dodged; a fire shield that soaks it counts) takes n turns off every buff the
##       hero has from his own skills: the A Tu La realm, Bất Diệt Hỏa Thân, the fire shield, a skill's self buff (Thế Thủ Luyện Ngục).
##       A buff that reaches 0 ends at once (the realm drops him back to Tàn Tro, the shield's layers go, the self buff's stats come off).
##       Every buff ticks at the start of the hero's turn as usual, so "2 turns left" becomes 1 here and 0 when his turn begins.
## Hook: EnemyPassives.on_hit_landed. The HUD side is VeyrathGraveHud (EventBus.enemy_passive "grave_buffs", value = buffs shortened;
## what changed is in `last`).

## [{"name", "before", "after", "col"}] of the latest shortening (the HUD reads it as the event fires).
static var last: Array = []


static func on_hit_landed(fsm: BattleFSM, hit: Dictionary, _damage: int) -> void:
	var n: int = int(hit.get("shortenBuffs", 0))
	if n > 0: shorten(fsm, n)


## Takes `turns` off every buff of the hero; returns how many buffs it touched (0: he had none, nothing is shown).
static func shorten(fsm: BattleFSM, turns: int) -> int:
	last = []
	var k: KarmaCombat = fsm.karma
	if k != null:
		if k.realm_turns > 0:
			last.append(_entry("A TU LA GIỚI", k.realm_turns, maxi(0, k.realm_turns - turns), "d97bff"))
			k.realm_turns = maxi(0, k.realm_turns - turns)
			if k.realm_turns == 0: k.stance = KarmaCombat.Stance.ASH
		if k.body_turns > 0:
			last.append(_entry("HỎA THÂN", k.body_turns, maxi(0, k.body_turns - turns), "ff9a55"))
			k.body_turns = maxi(0, k.body_turns - turns)
		if k.shield > 0 and k.shield_turns > 0:
			last.append(_entry("KHIÊN", k.shield_turns, maxi(0, k.shield_turns - turns), "9fd0ff"))
			k.shield_turns = maxi(0, k.shield_turns - turns)
			if k.shield_turns == 0: k.shield = 0
	var gone: Array[String] = []
	for b: Variant in fsm._buffs:
		var bd: Dictionary = b as Dictionary
		var skill: Dictionary = fsm._autoload("DataManager").call("get_skill", str(bd.get("id", "")))
		var after: int = maxi(0, int(bd.get("turns", 0)) - turns)
		last.append(_entry(str(skill.get("name", "BUFF")).to_upper(), int(bd.get("turns", 0)), after, "cdbd9d"))
		bd["turns"] = after
		if after == 0: gone.append(str(bd.get("id", "")))
	for id: String in gone: SkillEffects.remove_buff(id, fsm.player_stats, fsm._buffs)
	if last.is_empty(): return 0
	if k != null: k.notify()
	fsm._autoload("EventBus").emit_signal("enemy_passive", "grave_buffs", last.size())
	return last.size()


static func _entry(label: String, before: int, after: int, col: String) -> Dictionary:
	return {"name": label, "before": before, "after": after, "col": col}
