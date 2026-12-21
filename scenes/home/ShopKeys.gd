class_name ShopKeys
extends VBoxContainer
## The store's KEYS block: a card for the normal key (paid in Gold, opens the A chest) and one for the special key (paid in Gems, opens the
## S chest, violet). Each shows the keys held (the top bar has no keys chip), and one button per offer of data/shop.json: a single key and
## the bundles, each bundle saying how much it saves. A button the wallet cannot pay is disabled and greyed. `buy_requested(block, count)`.

signal buy_requested(block: String, count: int)

const TEXTS: Dictionary = {"normalKey": "Opens the A chest. Bought with Gold.", "specialKey": "Opens the S chest. Bought with Gems."}

var _held: Dictionary = {}
var _buttons: Dictionary = {}


func _init() -> void:
	name = "KeysBlock"
	add_theme_constant_override("separation", 14)
	add_child(ShopStyle.block_title("key", "KEYS", "KeysTitle"))
	for block: String in ShopData.blocks():
		add_child(_block(block))


func _block(block: String) -> PanelContainer:
	var special: bool = block == "specialKey"
	var card: PanelContainer = ShopStyle.card("violet" if special else "slate")
	card.name = "KeyBlock_%s" % block
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	card.add_child(vb)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 18)
	vb.add_child(head)
	var ic: Control = UiKit.currency_icon(ShopData.item(block), 88)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(ic)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.add_theme_constant_override("separation", 0)
	head.add_child(info)
	var title := Label.new()
	title.text = str(ShopData.KEY_TITLES.get(block, block))
	UiKit.style_label(title, 36, ShopStyle.VIOLET_LIGHT if special else UiKit.GOLD, 7)
	info.add_child(title)
	var note := Label.new()
	note.text = str(TEXTS.get(block, ""))
	UiKit.style_label(note, 22, UiTokens.TEXT_MUTED, 4)
	info.add_child(note)
	var held := Label.new()   # "HELD 3": the keys the player has
	held.name = "Held_%s" % block
	held.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	UiKit.style_label(held, 34, UiKit.CREAM, 6)
	head.add_child(held)
	_held[block] = held
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	vb.add_child(row)
	for o: Dictionary in ShopData.offers(block):
		var count: int = int(o["count"])
		var save: int = ShopData.saving_pct(block, count)
		var cap: String = Loc.t("1 KEY") if count == 1 else Loc.t("%d KEYS   SAVE %d%%") % [count, save]
		var b: ShopButton = ShopButton.new().setup(cap, "", UiKit.fmt_int(int(o["price"])), "violet" if special else "play", 32)
		b.name = "KeyBuy_%s_%d" % [block, count]
		b.set_currency_icon(ShopData.currency(block))
		b.pressed.connect(func() -> void: buy_requested.emit(block, count))
		row.add_child(b)
		_buttons["%s:%d" % [block, count]] = b
	return card


## The keys held, and which offers the wallet can pay.
func refresh() -> void:
	var sm: Node = (Engine.get_main_loop() as SceneTree).root.get_node("SaveManager")
	for block: String in ShopData.blocks():
		(_held[block] as Label).text = Loc.t("HELD  %s") % UiKit.fmt_int(int(sm.call("get_currency", ShopData.item(block))))
		for o: Dictionary in ShopData.offers(block):
			(_buttons["%s:%d" % [block, int(o["count"])]] as ShopButton).disabled = not ShopData.can_afford(block, int(o["count"]))
