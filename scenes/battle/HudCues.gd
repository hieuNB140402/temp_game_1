class_name HudCues
extends RefCounted
## The strike cues on the battle HUD (out of BattleHUD): the warning banner when a hit is coming, the "NOW" banner, the button flash and the floating call when its strike
## frame starts, and the feint call. Under fog (CombatMech.hides_cue_type, Blind Fog) none of them tells a parry from a dodge, the enemy closes in at the same pace either
## way, and only the cue's sound does (AudioManager plays sfx_cue_parryable / sfx_cue_unblockable).

const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const FOG: Color = Color(0.80, 0.84, 0.92)


static func telegraph(hud: BattleHUD, can_parry: bool, time_to_impact_ms: int) -> void:
	var fog: bool = hud.fsm.mech.hides_cue_type()
	var stats: Dictionary = hud.fsm.player_stats
	var lead_ms: int = int(stats.get("parryWindowMs", 120)) if (can_parry or fog) else int(stats.get("dodgeWindowMs", 200))
	hud.moves.approach(float(maxi(100, time_to_impact_ms - lead_ms)) / 1000.0, float(time_to_impact_ms) / 1000.0)   # walk, dash or stay (EnemyMoveDirector)
	if fog:
		ThemeHelper.set_banner(hud.state_banner_bg, hud.state_banner, "IN THE FOG: LISTEN", FOG, FOG.darkened(0.35), false)
		return
	var col: Color = Color(1.0, 0.86, 0.44) if can_parry else Color(1.0, 0.30, 0.36)
	ThemeHelper.set_banner(hud.state_banner_bg, hud.state_banner, "TELEGRAPH: PREPARE PARRY" if can_parry else "UNBLOCKABLE: PREPARE DODGE", col, col.darkened(0.25), false)


static func feint(hud: BattleHUD) -> void:
	hud._spawn_floating_text("FEINT! HOLD...", hud.enemy_actor.position + Vector2(-40, -300), Color(1.0, 0.56, 0.24), 34)


static func strike(hud: BattleHUD, can_parry: bool) -> void:
	hud.moves.strike()
	var fog: bool = hud.fsm.mech.hides_cue_type()
	var col: Color = FOG if fog else (Color(1.0, 0.94, 0.36) if can_parry else Color(1.0, 0.22, 0.30))
	ThemeHelper.set_banner(hud.state_banner_bg, hud.state_banner, "NOW!" if fog else ("PARRY NOW!" if can_parry else "DODGE NOW!"), col, col, true)
	var btns: Array[Button] = [hud.parry_btn, hud.dodge_btn]
	if not fog: btns = [hud.parry_btn if can_parry else hud.dodge_btn]
	for btn: Button in btns:
		var tw: Tween = btn.create_tween(); tw.tween_property(btn, "modulate", Color(1.35, 1.35, 1.35), 0.06); tw.tween_property(btn, "modulate", Color.WHITE, 0.16)
	hud._spawn_floating_text("STRIKE!" if (can_parry or fog) else "UNBLOCKABLE!", hud.enemy_actor.position + Vector2(-30, -305), col, 34)
