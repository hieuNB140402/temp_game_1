class_name HeroUnlockShow
extends Control
## A hero has been bought: his picture grows out of his card, burns away, and behind it he comes in on his own ground with the entrance of a fight
## (EntranceStage); then his rank, name and what to do next. The purchase was saved before (HeroUnlock.unlock), this only shows it. A tap or the phone's Back goes to
## the end of it at once. His sheets are read for this and let go of afterwards.

signal closed
signal skills_pressed

const PLACE: Dictionary = {   # the ground he belongs to, and the colours his picture burns in: core, rim, dying edge
	"hero_hellfire_samurai": ["bg_battle", "ffc878", "d8481a", "6e1408", "hs_pyre_torch"],
	"hero_althea_cineris": ["bg_ch4", "e6d6f6", "8656bc", "34195c", "ac_kindle"],
	"hero_valeria_veyr": ["bg_ch5", "f6b49a", "b62a2c", "500c16", "vv_heat"],
}
const GROW: float = 0.42
const LOOK: float = 0.95      # the picture is seen whole until then
const BURN: float = 2.35
const COME_AT: float = 0.5    # how much is burnt when the hero begins
const PLATE: float = 430.0
const TAP_REST: float = 0.4   # the second tap of a double tap must not press a button

var hero_id: String = ""
var stage: EntranceStage
var picture: BurningPicture
var plate: Panel
var continue_btn: SlateButton
var skills_btn: SlateButton
var _night: ColorRect
var _load: AssetLoad
var _t: float = 0.0
var _burnt: float = 0.0
var _came: bool = false
var _hurry: bool = false
var _done: bool = false
var _from: Rect2


func open_for(id: String, from: Rect2) -> void:
	hero_id = id
	_from = from
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var look: Array = PLACE.get(id, PLACE.values()[0]) as Array
	_night = ColorRect.new()
	_night.color = Color(0.02, 0.018, 0.028, 0.0)
	_night.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_night.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_night)
	picture = BurningPicture.new().setup(HeroCard.ORDER.find(id), [Color(str(look[1])), Color(str(look[2])), Color(str(look[3]))] as Array[Color])
	add_child(picture)
	_load = AssetLoad.new(AssetLoad.run)
	_load.add(_files())
	var sheets: Array[String] = []
	for l: Variant in FxLayers.layers("state_%s_enter" % id): sheets.append(str((l as Dictionary).get("fx", "")))
	FxFlip.warm(sheets)
	resized.connect(_lay)
	_lay()


func _files() -> Array[String]:
	var out: Array[String] = AssetLoad.unit(hero_id)
	out.append(BattleBackdrop.DIR + str((PLACE.get(hero_id, PLACE.values()[0]) as Array)[0]) + ".png")
	return out


func _hero() -> Dictionary: return get_tree().root.get_node("DataManager").call("get_hero", hero_id) as Dictionary


func _process(delta: float) -> void:
	if _done: return
	_t += delta
	if stage == null:
		_grow(clampf(_t / GROW, 0.0, 1.0))
		if _load.step() and _t >= GROW and FxFlip.left() == 0: _set_stage()
		return
	if _hurry:
		_finish()
		return
	if _t < LOOK: return
	if _burnt == 0.0: _sound()
	_burnt += delta / BURN
	picture.burn = minf(1.0, pow(_burnt, 1.35))
	if not _came: stage.glow(Color(str((PLACE.get(hero_id, PLACE.values()[0]) as Array)[2])), (0.34 + 0.07 * sin(_t * 23.0) + 0.05 * sin(_t * 41.0)) * smoothstep(0.0, 0.3, picture.burn))
	if picture.burn >= COME_AT and not _came:
		_came = true
		stage.come()
	if _came and _burnt >= 1.0 and not stage.busy(): _finish()


func _grow(u: float) -> void:
	var e: float = 1.0 - pow(1.0 - u, 3.0)
	_night.color.a = e
	var to: Rect2 = _picture_rect()
	picture.position = _from.position.lerp(to.position, e)
	picture.size = _from.size.lerp(to.size, e) if u < 1.0 else to.size


## As large as fits, in whole pixels of the picture.
func _picture_rect() -> Rect2:
	var px: float = maxf(3.0, floorf(minf(size.x * 0.84 / BurningPicture.CELL.x, size.y * 0.78 / BurningPicture.CELL.y)))
	var s: Vector2 = BurningPicture.CELL * px
	return Rect2(((size - s) * 0.5).floor(), s)


func _set_stage() -> void:
	stage = EntranceStage.new()
	add_child(stage)
	move_child(stage, picture.get_index())
	stage.setup(hero_id, str((PLACE.get(hero_id, PLACE.values()[0]) as Array)[0]))
	_t = maxf(_t, GROW)
	_lay()


func _sound() -> void:
	var am: Node = get_tree().root.get_node_or_null("AudioManager")
	if am != null: am.call("play_key", str((PLACE.get(hero_id, PLACE.values()[0]) as Array)[4]))


func _lay() -> void:
	if size.x < 300.0: return
	var m: Dictionary = ResponsiveLayout.get_column_margins(self)
	var foot: float = float(m["bottom"]) + 26.0
	if stage != null:
		stage.lay(size, size.y - foot - PLATE - 84.0)
		_grow(1.0)
	if plate != null:
		var w: float = size.x - float(m["left"]) - float(m["right"]) - 52.0
		plate.position = Vector2(float(m["left"]) + 26.0, size.y - foot - PLATE)
		plate.size = Vector2(w, PLATE)


## Everything is over, or a tap: he stands on his ground, his name comes up.
func _finish() -> void:
	_done = true
	stage.stand()
	stage.close_in(0.3 if _hurry else 1.1)
	if _hurry: picture.queue_free()
	else: VfxKit.free_later(self, 3.0, picture)   # the last flakes sink
	plate = Panel.new()
	plate.name = "Plate"
	plate.add_theme_stylebox_override("panel", HomeChrome.make("plate"))
	add_child(plate)
	var hero: Dictionary = _hero()
	var column := VBoxContainer.new()
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_left = 50.0; column.offset_right = -50.0; column.offset_top = 40.0; column.offset_bottom = -44.0
	column.add_theme_constant_override("separation", 8)
	plate.add_child(column)
	var badge: PanelContainer = RankStyle.badge(str(hero.get("rank", "")), false, 72.0)
	badge.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	column.add_child(badge)
	var title: Label = ArchiveArt.text(Loc.up(str(hero.get("name", ""))), 72, UiTokens.GOLD_LIGHT, true)
	UiTokens.style(title, "title", UiTokens.GOLD_LIGHT)
	UiKit.fit_font(title, 800.0, 72, 44)
	column.add_child(title)
	column.add_child(ArchiveArt.text(str(hero.get("archetype", "")), 32, UiKit.CYAN, true))
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(gap)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 22)
	column.add_child(row)
	skills_btn = _button(row, "SkillsBtn", "SKILLS", "secondary", 1.0)
	continue_btn = _button(row, "ContinueBtn", "CONTINUE", "primary", 1.35)
	skills_btn.pressed.connect(func() -> void: skills_pressed.emit(); _leave(false))
	continue_btn.pressed.connect(_leave.bind(true))
	_lay()
	UiMotion.slide_in(plate, 60.0, 0.32)
	row.modulate.a = 0.0
	for b: SlateButton in [skills_btn, continue_btn]: b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tw: Tween = row.create_tween()
	tw.tween_property(row, "modulate:a", 1.0, TAP_REST)
	tw.tween_callback(func() -> void: for b: SlateButton in [skills_btn, continue_btn]: b.mouse_filter = Control.MOUSE_FILTER_STOP)


func _button(row: HBoxContainer, id: String, text: String, role: String, part: float) -> SlateButton:
	var b: SlateButton = SlateButton.new().setup(text, "", role, 36)
	b.name = id
	b.custom_minimum_size = Vector2(0.0, 108.0)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.size_flags_stretch_ratio = part
	row.add_child(b)
	return b


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed: _hurry = true


func _notification(what: int) -> void:
	if what != NOTIFICATION_WM_GO_BACK_REQUEST or not is_inside_tree() or is_queued_for_deletion(): return
	if _done: _leave(true)
	else: _hurry = true


func _leave(tell: bool) -> void:
	if is_queued_for_deletion(): return
	var am: Node = get_tree().root.get_node_or_null("AudioManager")
	if am != null: am.call("leave_fight")
	FxFlip.release()
	for p: String in _files(): AssetLoad.run.erase(p)
	if tell: closed.emit()
	queue_free()
