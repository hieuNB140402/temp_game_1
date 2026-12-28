class_name HeroTrialBoard
extends PlinthBoard
## The board of the hero trial on Home: the painting of a hero the player does not own (the arrows show the others), what he is, how long he may be played,
## WATCH AD. While he is on trial the time that is left, CHOOSE when another hero stands on Home, and UNLOCK with his price.

signal changed

const ART: Vector2 = Vector2(716.0, 640.0)

var watch: SlateButton
var choose: SlateButton
var buy: SlateButton
var clock: Label
var _art: TextureRect
var _name: Label
var _kind: Label
var _rank: Control = null
var _window: Control
var _arrows: Array[Button] = []
var _offers: Array[Dictionary] = []
var _at: int = 0
var _hero: Dictionary = {}
var _timed: bool = false
var _waiting: String = ""   # the hero the ad is for


func _ready() -> void:
	name = "HeroTrialBoard"
	_shell(860.0, 0.0)
	stage.visible = false
	title.text = "FREE TRIAL"
	_window = Control.new()
	_window.name = "Window"
	_window.custom_minimum_size = ART
	body.add_child(_window)
	_art = TextureRect.new()
	_art.name = "Picture"
	_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_art.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 8)
	_window.add_child(_art)
	var rim := Panel.new()
	rim.theme_type_variation = "Card"
	rim.show_behind_parent = true
	rim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_window.add_child(rim)
	for dir: int in [-1, 1]:
		var b: Button = HomeChrome.arrow(dir, "PrevHeroBtn" if dir < 0 else "NextHeroBtn")
		b.size = Vector2(96.0, 96.0)
		b.position = Vector2(20.0 if dir < 0 else ART.x - 116.0, (ART.y - 96.0) * 0.5)
		b.pressed.connect(_step.bind(dir))
		_window.add_child(b)
		_arrows.append(b)
	_name = ArchiveArt.text("", 46, UiTokens.GOLD_LIGHT)
	UiTokens.style(_name, "title", UiTokens.GOLD_LIGHT)
	_kind = ArchiveArt.text("", 30, UiKit.CYAN)
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", -2)
	words.add_child(_name); words.add_child(_kind)
	body.add_child(words)
	var time := HBoxContainer.new()
	time.alignment = BoxContainer.ALIGNMENT_CENTER
	time.add_theme_constant_override("separation", 12)
	time.add_child(UiKit.icon_rect("hourglass", 64))
	clock = ArchiveArt.text("", 44, UiKit.CREAM)
	clock.name = "Clock"
	time.add_child(clock)
	body.add_child(time)
	watch = _button("WatchBtn", "ad", "reward", _on_watch)
	UiLive.shine(watch)
	choose = _button("ChooseBtn", "", "primary", _on_choose)
	choose.label.text = "CHOOSE"
	buy = _button("UnlockBtn", "", "secondary", _on_buy)
	buy.label.text = "UNLOCK"
	var bus: Node = get_tree().root.get_node("EventBus")
	bus.connect("ad_reward_granted", _on_ad)
	bus.connect("ad_failed_or_closed", _on_no_ad)
	bus.connect("currencies_updated", func(_c: Dictionary) -> void: if visible: refresh())
	var beat := Timer.new()
	beat.wait_time = 0.5
	beat.autostart = true
	beat.timeout.connect(_beat)
	add_child(beat)


func _button(node_name: String, icon: String, role: String, done: Callable) -> SlateButton:
	var b: SlateButton = SlateButton.new().setup("", icon, role, 36)
	b.name = node_name
	b.custom_minimum_size.y = 130.0
	b.pressed.connect(done)
	body.add_child(b)
	return b


func open() -> void:
	_waiting = ""
	_at = 0
	visible = true; UiTap.view(self)
	refresh()
	HomeModals.animate_popup(self)


func refresh() -> void:
	_offers = HeroTrial.offers()
	var on: Dictionary = HeroTrial.running()
	_timed = not on.is_empty()
	if not _timed and _offers.is_empty(): visible = false; return   # the last one has been bought
	_at = 0 if _offers.is_empty() else posmod(_at, _offers.size())
	_show(on if _timed else _offers[_at])
	for b: Button in _arrows:
		b.visible = not _timed and _offers.size() > 1
		b.disabled = not _waiting.is_empty()
	clock.text = Torches.clock_text(HeroTrial.left() if _timed else Economy.hero_trial_seconds())
	clock.add_theme_color_override("font_color", UiKit.GOLD if _timed else UiKit.CREAM)
	var online: bool = is_online(self)
	watch.visible = not _timed
	watch.disabled = not online or not _waiting.is_empty()
	watch.label.text = "WATCH AD" if online else "OFFLINE"
	choose.visible = _timed and str(_roster().get("selectedHeroId", "")) != str(_hero["id"])
	buy.visible = _timed
	buy.disabled = not HeroUnlock.can_buy(_hero)
	var old: Node = buy.label.get_parent().get_node_or_null("Price")
	if old != null: old.name = "Gone"; old.queue_free()
	var price: Control = CostChip.new().setup("gems", HeroUnlock.cost(_hero), 34, buy.disabled).as_price()
	price.name = "Price"
	buy.label.get_parent().add_child(price)
	for b: SlateButton in [watch, buy]: ButtonKit.sync_lock_dim(b)


func _show(hero: Dictionary) -> void:
	var same: bool = str(_hero.get("id", "")) == str(hero["id"])
	_hero = hero
	if same: return
	_art.texture = HeroCard.painting(str(hero["id"]), ART - Vector2(16.0, 16.0))
	_name.text = Loc.up(str(hero.get("name", "")))
	UiKit.fit_font(_name, ART.x, 46, 30)
	_kind.text = str(hero.get("archetype", ""))
	if _rank != null: _rank.queue_free()
	_rank = RankStyle.badge(str(hero.get("rank", "B")), false, 64.0)
	_rank.position = Vector2(24.0, 24.0)
	_window.add_child(_rank)


func _step(dir: int) -> void:
	_at = posmod(_at + dir, _offers.size())
	refresh()
	UiMotion.fade_in(_art, 0.18)


func _beat() -> void:
	if not visible or not _timed: return
	if HeroTrial.running().is_empty(): refresh()   # Home itself ends the trial (HeroTrialBtn)
	else: clock.text = Torches.clock_text(HeroTrial.left())


func _on_watch() -> void:
	_waiting = str(_hero["id"])
	refresh()
	get_tree().root.get_node("MonetizationManager").call("show_rewarded_ad", HeroTrial.PLACEMENT)


func _on_ad(placement: String) -> void:
	if placement != HeroTrial.PLACEMENT or _waiting.is_empty(): return
	HeroTrial.start(_waiting)
	_waiting = ""
	visible = false
	changed.emit()


func _on_no_ad(placement: String) -> void:
	if placement != HeroTrial.PLACEMENT or _waiting.is_empty(): return
	_waiting = ""
	if visible: refresh()


func _on_choose() -> void:
	HeroUnlock.select(str(_hero["id"]))
	visible = false
	changed.emit()


func _on_buy() -> void:
	var at: Rect2 = _window.get_global_rect()
	var id: String = str(_hero["id"])
	if not HeroUnlock.unlock(id): return
	visible = false
	HeroUnlock.present(self, id, at, changed.emit)
	changed.emit()


func _roster() -> Dictionary: return (get_tree().root.get_node("SaveManager").get("data") as Dictionary).get("roster", {}) as Dictionary
