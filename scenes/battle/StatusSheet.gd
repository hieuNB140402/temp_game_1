class_name StatusSheet
extends Control
## What the icons of a status strip mean: a stone panel under the HP bars with each status's icon, name and effect. A tap anywhere closes it, and so
## does the enemy's turn, so it never covers a cue.

const ROW_FS: int = 27

var _panel: PanelContainer


static func open(hud: BattleHUD, on_enemy: bool) -> void:
	var old: Node = hud.get_node_or_null("StatusSheet")
	if old != null: old.free()
	if hud.fsm.current_state in [BattleFSM.State.ENEMY_TELEGRAPH, BattleFSM.State.ENEMY_HIT_RESOLVE]: return
	var s := StatusSheet.new()
	s.name = "StatusSheet"
	hud.add_child(s)
	s._fill(hud, on_enemy)
	hud.get_tree().root.get_node("EventBus").connect("battle_state_changed", s._on_state)


func _on_state(state: int) -> void:
	if state != BattleFSM.State.PLAYER_DECISION: queue_free()


func _fill(hud: BattleHUD, on_enemy: bool) -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	z_index = 39
	_panel = PanelContainer.new()
	_panel.add_theme_stylebox_override("panel", StoneFrame.make("panel").pad(34.0, 28.0, 28.0))
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	_panel.add_child(vb)
	for it: Dictionary in (StatusBook.enemy(hud.fsm) if on_enemy else StatusBook.hero(hud.fsm)):
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 18)
		vb.add_child(hb)
		var ic := TextureRect.new()
		ic.texture = StatusBook.picture(it); ic.self_modulate = it.get("tint", Color.WHITE) as Color; ic.texture_filter = UiKit.ICON_FILTER
		ic.custom_minimum_size = Vector2(64.0, 64.0); ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		hb.add_child(ic)
		var col := VBoxContainer.new()
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.add_theme_constant_override("separation", -2)
		hb.add_child(col)
		var nm := Label.new()
		nm.text = str(it["name"])
		UiKit.style_label(nm, 30, StatusStrip.rim(it).lightened(0.25), 4)
		col.add_child(nm)
		col.add_child(SkillText.label(str(it["desc"]), ROW_FS))
	var w: float = minf(size.x - 72.0, 900.0)
	_panel.custom_minimum_size = Vector2(w, 0.0)
	_panel.modulate.a = 0.0
	await get_tree().process_frame
	await get_tree().process_frame
	_panel.reset_size()
	_panel.position = Vector2((size.x - _panel.size.x) * 0.5, hud.enemy_card.get_global_rect().end.y + 12.0)
	UiTap.view(self); UiMotion.pop_in(_panel)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and (event as InputEventMouseButton).pressed:
		accept_event(); queue_free()
