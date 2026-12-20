class_name HeroRows
extends RefCounted
## The rows of hero statuses under the hero's feet, stacked in one fixed order so they never overlap: Bleed / Rust (PassiveHud), Tử Khí
## (MiasmaHud), then Veyrath's chips: Daze and Armor Break (VeyrathRendHud), Mù Mờ (VeyrathGaleHud), the soul-eye curses
## (VeyrathSoulEyeHud), Fear (VeyrathNightfallHud), then Aldric's own buffs (BastionHud). Each HUD says every frame whether its row shows and gets its y back
## (actor space); a row only moves down for the rows above it that show (as last reported, at most a frame old).

const ORDER: Array[String] = ["bleed", "miasma", "rend", "blind", "souleye", "fear", "bastion"]
const TOP: float = 52.0
const GAP: float = 50.0


static func y(hud: Node, key: String, shown: bool) -> float:
	var m: Dictionary = hud.get_meta("hero_rows", {}) as Dictionary
	m[key] = shown
	hud.set_meta("hero_rows", m)
	var n: int = 0
	for k: String in ORDER:
		if k == key: break
		if bool(m.get(k, false)): n += 1
	return TOP + GAP * float(n)
