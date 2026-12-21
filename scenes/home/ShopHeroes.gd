class_name ShopHeroes
extends VBoxContainer
## The store's HEROES block: one card per hero in heroes.json order (his picture in a frame in his rank colour with the letter badge, as on
## the Hero tab's avatars, and his name). An owned hero reads OWNED; a hero sold for Gems shows his price on a BUY button (greyed with
## too few Gems); a coming-soon hero is a dimmed card. BUY is HeroUnlock.unlock: the same purchase as the Hero tab's UNLOCK.

signal buy_requested(hero_id: String)

const ART_DIR: String = "res://assets/sprites/ui/avatars/%s.png"
const PIC: float = 150.0

var _grid: GridContainer


func _init() -> void:
	name = "HeroesBlock"
	add_theme_constant_override("separation", 14)
	add_child(ShopStyle.block_title("helmet", "HEROES", "HeroesTitle"))
	_grid = GridContainer.new()
	_grid.name = "HeroGrid"
	_grid.columns = 3
	_grid.add_theme_constant_override("h_separation", 14)
	_grid.add_theme_constant_override("v_separation", 14)
	add_child(_grid)


func refresh() -> void:
	for c: Node in _grid.get_children():
		_grid.remove_child(c)
		c.queue_free()
	var dm: Node = (Engine.get_main_loop() as SceneTree).root.get_node("DataManager")
	for h: Dictionary in dm.call("get_all_heroes") as Array:
		_grid.add_child(_card(h, false))
	for h: Variant in dm.call("get_coming_soon_heroes") as Array:
		_grid.add_child(_card(h as Dictionary, true))


func _card(hero: Dictionary, soon: bool) -> PanelContainer:
	var hid: String = str(hero.get("id", ""))
	var open: bool = not soon and HeroUnlock.is_open(hero)
	var rank: String = str(hero.get("rank", ""))
	var card: PanelContainer = ShopStyle.card("slate")
	card.name = "HeroCard_%s" % hid
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.custom_minimum_size = Vector2(0.0, 0.0)
	var box: ChamferBox = card.get_theme_stylebox("panel") as ChamferBox
	box.content_margin_left = 16.0; box.content_margin_right = 16.0
	if soon:
		card.modulate = Color(1.0, 1.0, 1.0, 0.6)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 10)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	card.add_child(vb)
	var pic_row := CenterContainer.new()
	pic_row.add_child(_picture(hid, open, rank))
	vb.add_child(pic_row)
	var nm := Label.new()
	nm.name = "HeroName"
	nm.text = Loc.up(str(hero.get("name", ""))) if soon else str(hero.get("name", ""))
	nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	nm.custom_minimum_size = Vector2(0.0, 64.0)
	nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiKit.style_label(nm, 28, UiKit.CREAM if not soon else Color(0.78, 0.78, 0.84), 5)
	vb.add_child(nm)
	vb.add_child(_status(hero, hid, open, soon))
	return card


## OWNED, a BUY button with the price, or COMING SOON (every one 104 high, so the cards line up).
func _status(hero: Dictionary, hid: String, open: bool, soon: bool) -> Control:
	if open or soon or not HeroUnlock.for_sale(hero):
		var plate := PanelContainer.new()
		plate.name = "Status_%s" % hid
		plate.custom_minimum_size = Vector2(0.0, UiTokens.TOUCH)
		plate.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
		var hb := HBoxContainer.new()
		hb.alignment = BoxContainer.ALIGNMENT_CENTER
		hb.add_theme_constant_override("separation", 10)
		plate.add_child(hb)
		if open:
			hb.add_child(UiKit.icon_rect("check", 44))
		var l := Label.new()
		l.text = "OWNED" if open else ("COMING SOON" if soon else "NOT FOR SALE")
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		UiKit.style_label(l, 30, UiKit.GOLD if open else Color(0.72, 0.72, 0.8), 5)
		hb.add_child(l)
		return plate
	var b: ShopButton = ShopButton.new().setup("BUY", "gem", UiKit.fmt_int(HeroUnlock.cost(hero)), "play")
	b.name = "BuyBtn_%s" % hid
	b.disabled = not HeroUnlock.can_buy(hero)
	b.pressed.connect(func() -> void: buy_requested.emit(hid))
	return b


func _picture(hero_id: String, open: bool, rank: String) -> Control:
	var frame := Panel.new()
	frame.name = "Picture"
	frame.custom_minimum_size = Vector2(PIC, PIC)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tone: Color = RankStyle.unit_color(rank)
	frame.add_theme_stylebox_override("panel", RankStyle.frame(tone if open else tone.darkened(0.2)))
	var art := TextureRect.new()
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.offset_left = 10.0; art.offset_right = -10.0; art.offset_top = 10.0; art.offset_bottom = -10.0
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var path: String = ART_DIR % hero_id   # the owner's avatar art when it exists, the helmet icon until then
	if ResourceLoader.exists(path):
		art.texture = load(path) as Texture2D
		art.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	else:
		art.texture = UiKit.icon("helmet")
		art.texture_filter = UiKit.ICON_FILTER
	art.modulate = Color.WHITE if open else Color(0.62, 0.62, 0.7)
	frame.add_child(art)
	if not rank.is_empty():
		var badge: PanelContainer = RankStyle.badge(rank, false, 42.0)
		badge.position = Vector2(-8.0, -8.0)
		frame.add_child(badge)
	return frame
