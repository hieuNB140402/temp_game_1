class_name HudCues
extends RefCounted
## The strike cues on the battle HUD (out of BattleHUD), told by colour instead of words: the enemy's move is named once in the banner; gold means it can be
## parried, red only dodged, on the banner's rim and on the enemy's weapon (BattleJuiceController). Every hit can be dodged, so DODGE is always lit; PARRY dims on a red one. Under
## fog (CombatMech.hides_cue_type, Blind Fog) neither button is told apart, the enemy closes in at the same pace either way, and only the cue's sound
## tells (AudioManager plays sfx_cue_parryable / sfx_cue_unblockable). Infernal Ground's eruption and the traps (HazardFx) show their own cracks under the hero.

const ThemeHelper = preload("res://scenes/battle/BattleThemeHelper.gd")
const FOG: Color = Color(0.80, 0.84, 0.92)
const PARRY: Color = Color(1.0, 0.86, 0.44)
const DODGE: Color = Color(1.0, 0.30, 0.36)
const DIM: Color = Color(0.5, 0.5, 0.54)


## The enemy's turn begins: its move's name.
static func name_attack(hud: BattleHUD) -> void:
	_banner(hud, str(hud.fsm.active_attack.get("name", "")), Color("d8c9a8"), false)


static func _banner(hud: BattleHUD, txt: String, col: Color, pop: bool) -> void:
	ThemeHelper.set_banner(hud.state_banner_bg, hud.state_banner, Loc.t(txt), Color(1.0, 0.95, 0.86).lerp(col, 0.35), col, pop)


## What answers the hit: "PARRY" (both buttons do), "DODGE" (PARRY dims); "" puts both back.
static func point(hud: BattleHUD, action: String) -> void:
	hud.dodge_btn.modulate = Color.WHITE
	hud.parry_btn.modulate = DIM if action == "DODGE" else Color.WHITE


static func telegraph(hud: BattleHUD, can_parry: bool, time_to_impact_ms: int) -> void:
	if HazardFx.is_hazard(hud.fsm):
		var k: String = HazardFx.kind(hud)   # a Treasure Hunt trap ("fire" / "blade") or Infernal Ground ("")
		HazardFx.warn(hud, float(time_to_impact_ms) / 1000.0)
		VfxKit.later(hud, float(time_to_impact_ms) / 1000.0, func() -> void: HazardFx.erupt(hud, k), false)   # on the fight's own clock: the teaching fight halts before the blow
		_banner(hud, {"blade": "BLADE TRAP!", "fire": "FIRE TRAP!"}.get(k, "THE GROUND BURNS!") as String, DODGE, false)
		point(hud, "DODGE")
		return
	var hits: Array = hud.fsm.active_attack.get("hits", []) as Array
	if hud.fsm.hit_index < hits.size() and bool((hits[hud.fsm.hit_index] as Dictionary).get("echo", false)):   # Void Curse: the last hit comes again
		HazardFx.echo_mark(hud)
	var fog: bool = hud.fsm.mech.hides_cue_type()
	var stats: Dictionary = hud.fsm.player_stats
	var lead_ms: int = int(stats.get("parryWindowMs", 120)) if (can_parry or fog) else int(stats.get("dodgeWindowMs", 200))
	hud.moves.approach(float(maxi(100, time_to_impact_ms - lead_ms)) / 1000.0, float(time_to_impact_ms) / 1000.0)   # walk, dash or stay (EnemyMoveDirector)
	_banner(hud, str(hud.fsm.active_attack.get("name", "")), FOG if fog else (PARRY if can_parry else DODGE), false)
	point(hud, "" if fog else ("PARRY" if can_parry else "DODGE"))


## A feint: the light on the button goes out for a moment (the enemy twitches, BattleJuiceController).
static func feint(hud: BattleHUD) -> void:
	for b: Button in [hud.parry_btn, hud.dodge_btn]:
		var back: Color = b.modulate
		var tw: Tween = b.create_tween()
		tw.tween_property(b, "modulate", DIM.darkened(0.3), 0.05); tw.tween_property(b, "modulate", back, 0.22)


static func strike(hud: BattleHUD, can_parry: bool) -> void:
	var hazard: bool = HazardFx.is_hazard(hud.fsm)
	if not hazard: hud.moves.strike()
	var fog: bool = hud.fsm.mech.hides_cue_type() and not hazard
	var btns: Array[Button] = [hud.parry_btn, hud.dodge_btn]
	if not fog and (hazard or not can_parry): btns = [hud.dodge_btn]
	for btn: Button in btns:
		if btn.disabled: continue   # a sealed defence (Trial Tower) never calls
		var tw: Tween = btn.create_tween(); tw.tween_property(btn, "modulate", Color(1.7, 1.7, 1.7), 0.05); tw.tween_property(btn, "modulate", Color(1.12, 1.12, 1.12), 0.2)
