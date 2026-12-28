class_name ShopKeys
extends VBoxContainer
## The Shop's KEYS page: a card for the normal key (paid in Gold, opens the A chest) and one for the special key (paid in Gems, opens the
## S chest, violet). Each shows the keys held (the top bar has no keys chip), and one button per offer of data/shop.json: a single key and
## the bundles; over it the key with how many, and the coin or gem with how much less. A button the wallet cannot pay is disabled and greyed. `buy_requested(block, count)`.

signal buy_requested(block: String, count: int)

const OPENS: Dictionary = {"normalKey": "chest", "specialKey": "chest_gold"}

var _held: Dictionary = {}
var _buttons: Dictionary = {}


func _init() -> void:
	name = "KeysBlock"
	add_theme_constant_override("separation", 14)
	for block: String in ShopData.blocks():
		add_child(_block(block))


func _block(block: String) -> PanelContainer:
	var special: bool = block == "specialKey"
	var card: PanelContainer = ShopStyle.card("violet" if special else "slate")
	card.name = "KeyBlock_%s" % block
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 30)
	card.add_child(vb)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 18)
	vb.add_child(head)
	var ic: Control = UiKit.currency_icon(ShopData.item(block), 132)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(ic)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.add_theme_constant_override("separation", 0)
	head.add_child(info)
	var title := Label.new()
	title.text = str(ShopData.KEY_TITLES.get(block, block))
	UiKit.style_label(title, 42, ShopStyle.VIOLET_LIGHT if special else UiKit.GOLD, 7)
	info.add_child(title)
	var opens: TextureRect = UiKit.icon_rect(str(OPENS.get(block, "chest")), 72)   # the chest it opens
	opens.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	info.add_child(opens)
	var held := Label.new()   # "x3": the keys the player has
	held.name = "Held_%s" % block
	held.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	UiKit.style_label(held, 38, UiKit.CREAM, 6)
	var own := HBoxContainer.new()
	own.add_theme_constant_override("separation", 6)
	own.add_child(_small(ShopData.item(block), 52))
	own.add_child(held)
	head.add_child(own)
	_held[block] = held
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	vb.add_child(row)
	for o: Dictionary in ShopData.offers(block):
		var count: int = int(o["count"])
		var save: int = ShopData.saving_pct(block, count)
		var b: ShopButton = ShopButton.new().setup("", "", UiKit.fmt_short(int(o["price"]), true), "violet" if special else "play", 38)
		b.custom_minimum_size.y = 128.0
		b.name = "KeyBuy_%s_%d" % [block, count]
		b.set_currency_icon(ShopData.currency(block))
		b.pressed.connect(func() -> void: buy_requested.emit(block, count))
		var offer: VBoxContainer = ShopStyle.under("×%d" % count, b, "Offer_%s_%d" % [block, count])
		var cap: HBoxContainer = offer.get_child(0) as HBoxContainer   # the key and how many, then the coin and how much less
		cap.add_child(_small(ShopData.item(block), 44))
		cap.move_child(cap.get_child(-1), 0)
		if save > 0:
			var gap := Control.new()
			gap.custom_minimum_size.x = 6.0
			cap.add_child(gap)
			cap.add_child(_small(ShopData.currency(block), 40))
			cap.add_child(ArchiveArt.text("-%d%%" % save, 30, UiKit.CREAM, true))
		row.add_child(offer)
		_buttons["%s:%d" % [block, count]] = b
	return card


## The small picture of a currency beside its number.
static func _small(currency: String, px: int) -> Control:
	var ic: Control = UiKit.currency_icon(currency, px)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return ic


## What was bought goes from its button to the keys held (Harvest).
func harvest(block: String, count: int, was: Dictionary) -> void:
	Harvest.play(self, Harvest.rect_of(_buttons["%s:%d" % [block, count]] as Control), was, {ShopData.item(block): _held[block]})


## The keys held, and which offers the wallet can pay.
func refresh() -> void:
	var sm: Node = (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager")
	for block: String in ShopData.blocks():
		(_held[block] as Label).text = "×%s" % UiKit.fmt_short(Harvest.shown(ShopData.item(block), int(sm.call("get_currency", ShopData.item(block)))))
		for o: Dictionary in ShopData.offers(block):
			(_buttons["%s:%d" % [block, int(o["count"])]] as ShopButton).disabled = not ShopData.can_afford(block, int(o["count"]))
