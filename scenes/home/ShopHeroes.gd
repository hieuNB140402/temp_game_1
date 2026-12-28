class_name ShopHeroes
extends VBoxContainer
## The Shop's HEROES page: one card per hero in heroes.json order (his picture in a frame in his rank colour with the letter badge, as on
## the Hero tab's avatars, and his name). An owned hero carries a tick; a hero sold for Gems shows his price on a button (greyed with
## too few Gems); a coming-soon hero is a dimmed card. BUY is HeroUnlock.unlock: the same purchase as the Hero tab's UNLOCK.

signal buy_requested(hero_id: String)

const ART_DIR: String = "res://assets/sprites/ui/avatars/%s.png"
const PIC: float = 300.0

var _grid: GridContainer


func _init() -> void:
	name = "HeroesBlock"
	add_theme_constant_override("separation", 14)
	_grid = GridContainer.new()
	_grid.name = "HeroGrid"
	_grid.columns = 2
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
	if soon:
		card.modulate = Color(1.0, 1.0, 1.0, 0.6)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 10)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	card.add_child(vb)
	var pic_row := CenterContainer.new()
	pic_row.add_child(picture(hid, open, rank))
	vb.add_child(pic_row)
	var nm := Label.new()
	nm.name = "HeroName"
	nm.text = Loc.up(str(hero.get("name", ""))) if soon else str(hero.get("name", ""))
	nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	nm.custom_minimum_size = Vector2(0.0, 64.0)
	nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	UiKit.style_label(nm, 36, UiKit.CREAM if not soon else Color(0.78, 0.78, 0.84), 5)
	vb.add_child(nm)
	vb.add_child(_status(hero, hid, open, soon))
	return card


## A tick, a button with the price, or COMING SOON (all one height, so the cards line up).
func _status(hero: Dictionary, hid: String, open: bool, soon: bool) -> Control:
	if open or soon or not HeroUnlock.for_sale(hero):
		var plate := PanelContainer.new()
		plate.name = "Status_%s" % hid
		plate.custom_minimum_size = Vector2(0.0, 116.0)
		plate.add_theme_stylebox_override("panel", HomeChrome.make("chip"))
		var hb := HBoxContainer.new()
		hb.alignment = BoxContainer.ALIGNMENT_CENTER
		hb.add_theme_constant_override("separation", 10)
		plate.add_child(hb)
		if open:
			hb.add_child(UiKit.icon_rect("check", 60))   # owned: the tick says it
			return plate
		var l := Label.new()
		l.text = "COMING SOON" if soon else "NOT FOR SALE"
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		UiKit.style_label(l, 30, Color(0.72, 0.72, 0.8), 5)
		hb.add_child(l)
		return plate
	var b: ShopButton = ShopButton.new().setup("", "gem", UiKit.fmt_short(HeroUnlock.cost(hero), true), "play", 38)
	b.custom_minimum_size.y = 116.0
	b.name = "BuyBtn_%s" % hid
	b.disabled = not HeroUnlock.can_buy(hero)
	b.pressed.connect(func() -> void: buy_requested.emit(hid))
	return b


static func picture(hero_id: String, open: bool, rank: String, side: float = PIC, badge_px: float = 56.0) -> Control:
	var frame := Panel.new()
	frame.name = "Picture"
	frame.custom_minimum_size = Vector2(side, side)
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
		art.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS   # a painting, no pixel picture
	else:
		art.texture = UiKit.icon("helmet")
		art.texture_filter = UiKit.ICON_FILTER
	art.modulate = Color.WHITE if open else Color(0.62, 0.62, 0.7)
	frame.add_child(art)
	if badge_px > 0.0 and not rank.is_empty():
		var badge: PanelContainer = RankStyle.badge(rank, false, badge_px)
		badge.position = Vector2(16.0, 16.0)   # inside the frame
		frame.add_child(badge)
	return frame
