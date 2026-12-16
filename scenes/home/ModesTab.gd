class_name ModesTab
extends Control
## Modes tab: Greed Dungeon and the Daily Boss as two feature cards.

signal greed_pressed
signal daily_boss_pressed


func _ready() -> void:
	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.offset_left = 28.0
	vb.offset_right = -28.0
	vb.offset_top = 24.0
	vb.offset_bottom = -24.0
	vb.add_theme_constant_override("separation", 20)
	add_child(vb)
	vb.add_child(TabHeader.make("swords", "TRIAL MODES"))
	var greed: InfoCard = InfoCard.new().setup("chest_gold", "GREED DUNGEON", "Push your luck floor after floor. The loot pot grows with every kill: retreat to bank it, or fall and lose half.", "ENTER", "sword")
	greed.button.pressed.connect(func() -> void: greed_pressed.emit())
	vb.add_child(greed)
	var boss: InfoCard = InfoCard.new().setup("skull", "DAILY BOSS", "Face the Chapter 1 final boss again in a full expedition (Stage 1-10). A clean duel, a Boss-sized reward.", "FIGHT", "sword")
	boss.button.pressed.connect(func() -> void: daily_boss_pressed.emit())
	vb.add_child(boss)
