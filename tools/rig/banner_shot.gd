extends "res://tools/rig/battle_read_shot.gd"
## The enemy's move named under the buffs: no status, one line, two lines.  -- <out dir> [name]

func _groups() -> Array[String]: return ["name"]


func g_name() -> void:
	var hud: BattleHUD = await _fight("hero_aldric_veyr", "enemy_malvok")
	hud.fsm.set_process(false)
	hud.fsm.active_attack = (hud.fsm.enemy_data["attacks"] as Array)[0]
	HudCues.name_attack(hud)
	await _wait(10)
	snap(1, "none")
	var b: BastionCombat = hud.fsm.mech.hero
	b.debuffs = {"ARMOR_BREAK": 2, "WEAK": 1}; b.shield = 120; b.shield_max = 120; b.shield_turns = 2; b.atk_up = 0.2; b.atk_turns = 2; b.counter_turns = 2
	(hud.fsm._statuses["enemy"] as Array).append({"type": "BLEED", "src": "bastion", "damagePerTurn": 5, "duration": 3})
	await _wait(24)
	snap(2, "one_line")
	(hud.fsm._statuses["player"] as Array).append_array([{"type": "BLEED", "src": EnemyPassives.SRC, "damagePerTurn": 4, "duration": 3}, {"type": "MIASMA", "stacks": 3, "damagePerTurn": 0, "duration": 4}, {"type": "RUST", "damagePerTurn": 0, "healMult": 0.5, "duration": 3}, {"type": "WEAKEN", "dmgMult": 0.8, "duration": 3}, {"type": "BURN", "damagePerTurn": 4, "duration": 3}])
	await _wait(24)
	snap(3, "two_lines")
	print("BANNER ", hud.state_banner_bg.offset_top, " lines ", (hud.hero_card.get_node("VBox/StatusRow/Strip") as StatusStrip).items.size())
