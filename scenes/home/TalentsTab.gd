class_name TalentsTab
extends Control
## Talents tab: the hero's Skill Tree entry (progress + Hell Ember) and the Gold-powered Temper Blade talent.

signal skill_tree_pressed
signal train_pressed

var _tree_card: InfoCard
var _temper_card: InfoCard
var _status: Label


func _ready() -> void:
	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.offset_left = 28.0
	vb.offset_right = -28.0
	vb.offset_top = 24.0
	vb.offset_bottom = -24.0
	vb.add_theme_constant_override("separation", 20)
	add_child(vb)
	vb.add_child(TabHeader.make("nav_talents", "TALENTS"))
	_tree_card = InfoCard.new().setup("skills_up", "SKILL TREE", "", "OPEN", "star")
	_tree_card.button.pressed.connect(func() -> void: skill_tree_pressed.emit())
	vb.add_child(_tree_card)
	_temper_card = InfoCard.new().setup("sword", "TEMPER BLADE", "Channel Gold into permanent Parry & Reflex focus.", "200", "coin", "primary")   # a spend, like BUY
	_temper_card.button.pressed.connect(func() -> void: train_pressed.emit())
	vb.add_child(_temper_card)
	_status = Label.new()
	_status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	UiKit.style_label(_status, 26, UiKit.CYAN, 5)
	vb.add_child(_status)
	visibility_changed.connect(func() -> void: if is_visible_in_tree(): refresh())
	refresh()


func set_status(txt: String) -> void:
	_status.text = txt


func refresh() -> void:
	var sm: Node = get_tree().root.get_node("SaveManager")
	var stm: Node = get_tree().root.get_node("SkillTreeManager")
	var dm: Node = get_tree().root.get_node("DataManager")
	var hero_id: String = str(sm.get("data").get("roster", {}).get("selectedHeroId", SaveMigration.DEFAULT_HERO))
	var hero_name: String = Loc.t(str(dm.call("get_hero", hero_id).get("name", "Hero")))
	if bool(stm.call("has_tree", hero_id)):
		var total: int = (stm.call("get_tree_def", hero_id).get("nodes", []) as Array).size()
		var got: int = (stm.call("get_unlocked_skill_ids", hero_id) as Array).size()
		_tree_card.desc_label.text = Loc.t("%s: %d / %d skills unlocked. Farm Hell Ember in expeditions, Elites and Bosses to unlock the rest.") % [hero_name, got, total]
		_tree_card.set_enabled(true)
	else:
		_tree_card.desc_label.text = Loc.t("%s has no skill tree yet.") % hero_name
		_tree_card.set_enabled(false)
	_temper_card.set_enabled(int(sm.call("get_currency", "gold")) >= 200)
