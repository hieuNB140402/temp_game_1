class_name TutorialTell
extends Label
## A step of the teaching fight with `tell`: nothing to press, the enemy's Break bar fills before the player's eyes, over and over, until he taps. This is the small line
## under the words that says so.

const READ_SECS: float = 0.7      # no tap counts before that: the finger of the last lesson may still be there
const FILL_SECS: float = 1.7      # how often the bar shows how it fills

var coach: TutorialCoach
var up: float = 0.0               # how long it has been there


func _init() -> void:
	name = "GoOn"; text = "Tap to go on"; visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UiTokens.style(self, "body", UiTokens.GOLD_LIGHT)
	add_theme_font_size_override("font_size", 34); add_theme_constant_override("outline_size", 8)


func step(real: float, line: Control, width: float) -> void:
	var hud: BattleHUD = coach._hud
	var full: float = float(coach.fsm.enemy_max_break)
	if up == 0.0 or int(up / FILL_SECS) != int((up + real) / FILL_SECS):
		HudFx.set_bar(hud._break_fx, 0.0, full); HudFx.set_bar(hud._break_fx, full, full)
	up += real
	visible = up >= READ_SECS
	modulate.a = 0.65 + 0.35 * sin(up * 4.0)
	size = Vector2(width, 44.0); position = Vector2(0.0, line.position.y + line.size.y + 12.0)


## A tap: the bar shows again what is really in it and the lesson goes on.
func tap() -> void:
	if up < READ_SECS: return
	up = 0.0; visible = false
	coach._emit("enemy_break_changed", [coach.fsm.enemy_break, coach.fsm.enemy_max_break])
	coach._next(); TutorialNeeds.meet(coach, coach.step())
