class_name HeroPicker
extends Control
## The list of heroes (the HERO screen's CHANGE HERO button), a page over that screen: BACK beside the title and a card for each hero, two in a row
## (HeroCard). A tap on an open hero (or the one on trial) makes him the active one. A locked hero cannot be picked: his card has UNLOCK with its
## price in Gems and FREE TRIAL for an ad. Gear and Relics belong to nobody, so whoever is picked wears them. Heroes still to come (heroes.json
## `comingSoon`) end the list. The cards share the height of the screen; with too little of it, or too many heroes, the page scrolls.

signal picked(hero_id: String)
signal unlock_pressed(hero_id: String)
signal trial_pressed(hero_id: String)
signal closed

const MARGIN: float = 18.0
const GAP: float = 14.0
const CARD_MIN: float = 680.0
const CARD_MAX: float = 1000.0   # the pictures are 200 art pixels of 5 px high

var _scroll: ScrollContainer
var _page: Control
var _cards: Array[HeroCard] = []
var _heroes: Array = []
var _soon: Array = []
var _active: String = ""
var _dirty: bool = false


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var column := VBoxContainer.new()
	column.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	column.offset_top = 24.0   # as on every screen opened from Home
	column.add_theme_constant_override("separation", 14)
	add_child(column)
	var head := MarginContainer.new()
	head.add_theme_constant_override("margin_left", 28)
	head.add_theme_constant_override("margin_right", 28)
	head.add_child(TabHeader.with_back("CHOOSE A HERO", close))
	column.add_child(head)
	column.add_child(ArchiveArt.text("Your gear and Relics stay on: any hero can wear them.", 26, UiTokens.TEXT_MUTED, true, true))
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	column.add_child(_scroll)
	_page = Control.new()
	_page.name = "Page"
	_page.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_page)
	_scroll.resized.connect(_place)


## `active` is the hero the next run uses, `soon` the heroes to come.
func open_for(heroes: Array, active: String, soon: Array = []) -> void:
	_heroes = heroes
	_active = active
	_soon = soon
	_fill()
	get_tree().root.get_node("EventBus").connect("currencies_updated", _on_wallet)
	UiMotion.fade_in(self, 0.15)


func _fill() -> void:
	_dirty = false
	if is_queued_for_deletion(): return
	for c: HeroCard in _cards: c.queue_free(); _page.remove_child(c)
	_cards.clear()
	for h: Dictionary in _heroes + _soon:
		var hid: String = str(h["id"])
		var card: HeroCard = HeroCard.new().setup(h, hid == _active, _soon.has(h))
		card.picked.connect(func() -> void:
			picked.emit(hid)
			close())
		card.unlock_pressed.connect(func() -> void: unlock_pressed.emit(hid))
		card.trial_pressed.connect(func() -> void: trial_pressed.emit(hid))
		_page.add_child(card)
		_cards.append(card)
	_place()


## The "+" of the band works over the list: with more Gems a hero may be in reach.
func _on_wallet(_c: Dictionary) -> void:
	if _dirty or is_queued_for_deletion(): return
	_dirty = true
	_fill.call_deferred()


func _place() -> void:
	if _cards.is_empty() or _scroll.size.x < 300.0: return
	var rows: int = ceili(float(_cards.size()) / 2.0)
	var w: float = floorf((_scroll.size.x - MARGIN * 2.0 - GAP) * 0.5)
	var h: float = clampf(floorf((_scroll.size.y - MARGIN - GAP * float(rows - 1)) / float(rows)), CARD_MIN, CARD_MAX)
	for i: int in range(_cards.size()):
		_cards[i].position = Vector2(MARGIN + float(i % 2) * (w + GAP), floorf(float(i) / 2.0) * (h + GAP))
		_cards[i].size = Vector2(w, h)
	_page.custom_minimum_size = Vector2(0.0, (h + GAP) * float(rows) - GAP)


func close() -> void:
	if is_queued_for_deletion(): return
	closed.emit()
	queue_free()
