class_name KarmaHud
extends RefCounted
## "The Sheathless Blade" (KarmaCombat) on the battle screen: the aura on the fighters. Its stance, shield, buffs, marks and Karma Fire are icons in the
## status strips (StatusBook), like every other status.


static func attach(hud: Node, fsm_in: BattleFSM) -> void:
	KarmaAura.attach(hud.get_parent(), fsm_in)
