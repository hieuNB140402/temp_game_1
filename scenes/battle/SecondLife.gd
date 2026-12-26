class_name SecondLife
extends RefCounted
## An enemy who falls and is not the last: a battle node's "becomes" {"enemyId", "hpScale", "atkScale", "shieldLayers", "heal"} (data/stages.json; 5-5: King Auremont inside Syzareth).
## At 0 HP the fight is not won: the scene plays (KingReveal hears enemy_becoming), then the next one stands there with a full bar of his own, the hero gets "heal" (a share
## of his HP) back and has the turn. Without a scene (sims, tests) it happens at once.


static func begins(fsm: BattleFSM) -> bool:
	if next(fsm).is_empty(): return false
	var bus: Node = fsm._autoload("EventBus")
	if bus.get_signal_connection_list("enemy_becoming").is_empty():
		swap(fsm)
		go_on(fsm)
	else: bus.emit_signal("enemy_becoming")
	return true


static func next(fsm: BattleFSM) -> Dictionary:
	var w: Variant = fsm.waves[fsm.wave_index] if fsm.wave_index < fsm.waves.size() else null
	return (w as Dictionary).get("becomes", {}) as Dictionary if w is Dictionary else {}


## The one a fight begins with: a fight tried again needs him, not the one who came out of him.
static func first(fsm: BattleFSM) -> String:
	var w: Variant = fsm.waves[fsm.wave_index] if fsm.wave_index < fsm.waves.size() else null
	return str((w as Dictionary).get("was", (w as Dictionary).get("enemyId", ""))) if w is Dictionary else ""


## The new one takes the place. The run's own node is not touched: a fight tried again begins with the first.
static func swap(fsm: BattleFSM) -> void:
	var to: Dictionary = next(fsm)
	var w: Dictionary = (fsm.waves[fsm.wave_index] as Dictionary).duplicate(true)
	w.erase("becomes")
	w["was"] = str(w.get("enemyId", ""))
	w.merge(to, true)
	ArchiveBook.note_met(str(to["enemyId"]))
	fsm.enemy_atk_scale *= float(to.get("atkScale", 1.0)) / maxf(0.001, float((fsm.waves[fsm.wave_index] as Dictionary).get("atkScale", 1.0))) if to.has("atkScale") else 1.0
	fsm.waves = fsm.waves.duplicate()
	fsm.waves[fsm.wave_index] = w
	fsm._spawn_wave(fsm.wave_index)


static func go_on(fsm: BattleFSM) -> void:
	var share: float = float((fsm.waves[fsm.wave_index] as Dictionary).get("heal", 0.0))
	fsm.player_hp = maxi(1, fsm.player_hp)
	fsm._heal_player(roundi(float(fsm.player_max_hp) * share))
	fsm.is_player_turn = true
	fsm._enter_turn_start()
